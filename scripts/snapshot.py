"""Save dated copies of official pages and record each one in sources/manifest.csv.

Run from the project root with .venv active:

    python scripts/snapshot.py fetch URL [URL ...]
    python scripts/snapshot.py fetch --list sources/urls.txt
    python scripts/snapshot.py fetch --dry-run URL     # fetch and report, save nothing
    python scripts/snapshot.py manual --file sources/raw/manual/NAME.html --url URL \
        [--requested-as-of YYYY-MM-DD] [--actual-as-of YYYY-MM-DD]

Rules this script enforces:
- only official domains (CLAUDE.md rule 5)
- robots.txt is read first; disallowed paths are refused; Crawl-delay is followed,
  never less than 1 second between requests (rule 6)
- a redirect to the CAPTCHA page (unblock.federalregister.gov) stops the run
- saved files are never overwritten
"""

import argparse
import csv
import hashlib
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "sources" / "raw"
MANUAL_DIR = RAW_DIR / "manual"
MANIFEST = ROOT / "sources" / "manifest.csv"
FAILURES = ROOT / "sources" / "failures.csv"

MANIFEST_COLUMNS = [
    "url", "retrieved_at_utc", "sha256", "page_last_updated", "http_status", "local_path",
    "requested_as_of", "actual_as_of", "final_url",
]
FAILURE_COLUMNS = ["url", "attempted_at_utc", "http_status", "reason"]

OFFICIAL_DOMAINS = [
    "ecfr.gov", "federalregister.gov", "govinfo.gov",
    "uscis.gov", "studyinthestates.dhs.gov", "travel.state.gov",
    # court status only (Sai's decision 2026-10-26, CLAUDE.md rule 5)
    "courtlistener.com", "ice.gov",
]
CAPTCHA_HOST = "unblock.federalregister.gov"
AGENT_TOKEN = "visa-rules-bench"
MIN_DELAY = 1.0
TIMEOUT = 60
MAX_REDIRECTS = 5

EXTENSIONS = {
    "application/json": ".json",
    "text/html": ".html",
    "application/xhtml+xml": ".html",
    "application/xml": ".xml",
    "text/xml": ".xml",
    "application/pdf": ".pdf",
    "text/plain": ".txt",
}

# The page's own "last updated" line, e.g. "Last Reviewed/Updated: 05/12/2025", or
# "Current as of October 23, 2026" (USCIS Policy Manual; Sai's decision 2026-10-26).
# Stored verbatim; only matched when a date follows the phrase.
LAST_UPDATED_RX = re.compile(
    r"(?:(?:page\s+)?last\s+(?:reviewed\s*/\s*)?(?:updated|modified|reviewed)\s*:?|current\s+as\s+of)\s*"
    r"(?:[A-Z][a-z]+\.?\s+\d{1,2},\s+\d{4}|\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2})",
    re.IGNORECASE,
)
DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class FetchError(Exception):
    def __init__(self, reason, status=""):
        super().__init__(reason)
        self.reason = reason
        self.status = status


class CaptchaBlock(FetchError):
    """A request was redirected to the CAPTCHA page. The whole run stops."""


def utc_now():
    return datetime.now(timezone.utc)


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def relpath(path):
    return path.resolve().relative_to(ROOT).as_posix()


ERROR_PAGE_RX = re.compile(r"^/(error|errors|404|not-?found)(/|$|\.)", re.IGNORECASE)


def is_error_page(url):
    """True for a redirect target that is a site's generic error page, e.g. https://www.govinfo.gov/error."""
    return bool(ERROR_PAGE_RX.match(urlsplit(url).path or "/"))


def check_host(url):
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    if host == CAPTCHA_HOST:
        raise CaptchaBlock(f"redirected to CAPTCHA page {url}")
    if parts.scheme != "https":
        raise FetchError(f"not an https URL: {url}")
    if not any(host == d or host.endswith("." + d) for d in OFFICIAL_DOMAINS):
        raise FetchError(f"not an official domain: {host}")
    return host


# ---------- robots.txt ----------

def _rule_regex(pattern):
    anchored = pattern.endswith("$")
    if anchored:
        pattern = pattern[:-1]
    rx = ".*".join(re.escape(part) for part in pattern.split("*"))
    return re.compile(rx + ("$" if anchored else ""))


class Robots:
    """Small robots.txt reader (RFC 9309): user-agent groups, Allow/Disallow with
    * and $, longest match wins, ties go to Allow. Blank lines do not end a group.
    Also reads Crawl-delay (not in the RFC, but sites like uscis.gov set it)."""

    def __init__(self, text):
        groups = []
        current = None
        last_was_agent = False
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].strip()
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            key, value = key.strip().lower(), value.strip()
            if key == "user-agent":
                if current is None or not last_was_agent:
                    current = {"agents": [], "rules": [], "delay": None}
                    groups.append(current)
                current["agents"].append(value.lower())
                last_was_agent = True
                continue
            last_was_agent = False
            if current is None:
                continue  # e.g. a Sitemap line before any group
            if key in ("allow", "disallow") and value:
                current["rules"].append((key == "allow", value, _rule_regex(value)))
            elif key == "crawl-delay":
                try:
                    current["delay"] = float(value)
                except ValueError:
                    pass

        mine = [g for g in groups if AGENT_TOKEN in g["agents"]]
        chosen = mine or [g for g in groups if "*" in g["agents"]]
        self.rules = [r for g in chosen for r in g["rules"]]
        delays = [g["delay"] for g in chosen if g["delay"] is not None]
        self.crawl_delay = max(delays) if delays else None

    @property
    def delay(self):
        return max(MIN_DELAY, self.crawl_delay or 0)

    def allowed(self, path):
        best_len, best_allow = -1, True
        for allow, pattern, rx in self.rules:
            if rx.match(path):
                length = len(pattern)
                if length > best_len or (length == best_len and allow):
                    best_len, best_allow = length, allow
        return best_allow


def robots_path(url):
    parts = urlsplit(url)
    return (parts.path or "/") + (f"?{parts.query}" if parts.query else "")


# ---------- polite HTTP ----------

def load_contact_email():
    load_dotenv(ROOT / ".env")
    email = os.getenv("CONTACT_EMAIL", "").strip()
    if "@" not in email:
        sys.exit("CONTACT_EMAIL is missing in .env. Copy .env.example to .env and fill it in.")
    return email


class PoliteSession:
    def __init__(self):
        email = load_contact_email()
        self.session = requests.Session()
        self.session.headers["User-Agent"] = (
            f"{AGENT_TOKEN}/0.1 (personal non-commercial research; contact: {email})"
        )
        self.robots = {}        # "https://host" -> Robots or FetchError
        self.last_by_host = {}  # host -> time.monotonic() of last request
        self.last_any = None

    def get(self, url):
        """GET url following redirects by hand, checking host and robots.txt at every hop.
        Returns (response, final_url)."""
        return self._follow(url, use_robots=True)

    def robots_for(self, url):
        parts = urlsplit(url)
        key = f"{parts.scheme}://{parts.netloc}"
        if key not in self.robots:
            try:
                resp, _ = self._follow(key + "/robots.txt", use_robots=False)
                if resp.status_code == 200:
                    self.robots[key] = Robots(resp.text)
                elif resp.status_code in (401, 403):
                    # The site refuses us (e.g. a CDN block). Stricter than RFC 9309 on purpose:
                    # treat as "disallow all" rather than trying page requests (Sai's decision 2026-10-26).
                    raise FetchError(f"robots.txt returned HTTP {resp.status_code}; treated as disallow all",
                                     resp.status_code)
                elif 400 <= resp.status_code < 500:
                    self.robots[key] = Robots("")  # no robots.txt (e.g. 404): no rules
                else:
                    raise FetchError(
                        f"could not read robots.txt (HTTP {resp.status_code})", resp.status_code
                    )
            except CaptchaBlock:
                raise
            except FetchError as exc:
                self.robots[key] = exc
        if isinstance(self.robots[key], FetchError):
            raise self.robots[key]
        return self.robots[key]

    def _follow(self, url, use_robots):
        for _ in range(MAX_REDIRECTS + 1):
            check_host(url)
            delay = MIN_DELAY
            if use_robots:
                robots = self.robots_for(url)
                if not robots.allowed(robots_path(url)):
                    raise FetchError(f"robots.txt disallows {robots_path(url)}")
                delay = robots.delay
            resp = self._request(url, delay)
            if resp.is_redirect:
                url = urljoin(url, resp.headers["Location"])
                if is_error_page(url):
                    # e.g. govinfo.gov answers a missing file with a redirect to /error (HTTP 200)
                    raise FetchError(f"redirected to an error page: {url}", resp.status_code)
                continue
            return resp, url
        raise FetchError("too many redirects")

    def _request(self, url, delay):
        host = urlsplit(url).hostname
        now = time.monotonic()
        waits = []
        if self.last_any is not None:
            waits.append(MIN_DELAY - (now - self.last_any))
        if host in self.last_by_host:
            waits.append(delay - (now - self.last_by_host[host]))
        pause = max(waits, default=0)
        if pause > 0:
            time.sleep(pause)
        try:
            return self.session.get(url, timeout=TIMEOUT, allow_redirects=False)
        except requests.RequestException as exc:
            raise FetchError(f"network error: {type(exc).__name__}: {exc}")
        finally:
            self.last_any = self.last_by_host[host] = time.monotonic()


# ---------- saving ----------

def content_type_of(resp):
    return resp.headers.get("Content-Type", "").split(";")[0].strip().lower()


def find_last_updated(data, is_html):
    if not is_html:
        return ""
    text = " ".join(BeautifulSoup(data, "html.parser").get_text(" ").split())
    match = LAST_UPDATED_RX.search(text)
    return match.group(0) if match else ""


def file_name_for(url, content_type, stamp):
    parts = urlsplit(url)
    ext = EXTENSIONS.get(content_type, ".bin")
    name = parts.path.strip("/") + (f"_{parts.query}" if parts.query else "")
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("_.") or "index"
    if slug.lower().endswith(ext):
        slug = slug[: -len(ext)]
    return f"{stamp}_{slug[:120]}{ext}"


def write_new_file(path, data):
    """Write data to path without ever replacing an existing file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    candidate, n = path, 1
    while True:
        try:
            with open(candidate, "xb") as f:
                f.write(data)
            return candidate
        except FileExistsError:
            n += 1
            candidate = path.with_name(f"{path.stem}_{n}{path.suffix}")


def append_row(csv_path, columns, row):
    new = not csv_path.exists()
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        if new:
            writer.writeheader()
        writer.writerow(row)


def manifest_paths():
    if not MANIFEST.exists():
        return set()
    with open(MANIFEST, newline="", encoding="utf-8") as f:
        return {row["local_path"] for row in csv.DictReader(f)}


def record_failure(url, status, reason):
    append_row(FAILURES, FAILURE_COLUMNS, {
        "url": url, "attempted_at_utc": iso(utc_now()), "http_status": status, "reason": reason,
    })


# ---------- modes ----------

def read_url_list(path):
    urls = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            urls.append(line)
    return urls


def fetch_mode(urls, dry_run):
    session = PoliteSession()
    saved, failed = [], []
    for url in urls:
        print(f"\n-> {url}")
        try:
            resp, final_url = session.get(url)
            retrieved_at = utc_now()
        except CaptchaBlock as exc:
            print(f"   STOP: {exc.reason}")
            if not dry_run:
                record_failure(url, exc.status, exc.reason)
            failed.append((url, exc.reason))
            print("\nStopped: a request was redirected to the CAPTCHA page.")
            break
        except FetchError as exc:
            print(f"   FAILED: {exc.reason}")
            if not dry_run:
                record_failure(url, exc.status, exc.reason)
            failed.append((url, exc.reason))
            continue

        ctype = content_type_of(resp)
        print(f"   HTTP {resp.status_code}  {ctype}  {len(resp.content)} bytes")
        if final_url != url:
            print(f"   redirected to {final_url}")
        if resp.status_code != 200:
            reason = f"HTTP {resp.status_code}"
            if not dry_run:
                record_failure(url, resp.status_code, reason)
            failed.append((url, reason))
            continue
        if dry_run:
            preview = resp.content[:400].decode("utf-8", errors="replace")
            print("   preview: " + " ".join(preview.split()))
            continue

        stamp = retrieved_at.strftime("%Y%m%dT%H%M%SZ")
        host = urlsplit(final_url).hostname
        path = write_new_file(RAW_DIR / host / file_name_for(final_url, ctype, stamp), resp.content)
        row = {
            "url": url,
            "retrieved_at_utc": iso(retrieved_at),
            "sha256": hashlib.sha256(resp.content).hexdigest(),
            "page_last_updated": find_last_updated(resp.content, ctype in ("text/html", "application/xhtml+xml")),
            "http_status": resp.status_code,
            "local_path": relpath(path),
            "requested_as_of": "",
            "actual_as_of": "",
            "final_url": final_url if final_url != url else "",
        }
        append_row(MANIFEST, MANIFEST_COLUMNS, row)
        saved.append(row["local_path"])
        print(f"   saved {row['local_path']}")

    print(f"\nSaved: {len(saved)}   Failed: {len(failed)}" + ("   (dry run, nothing saved)" if dry_run else ""))
    for url, reason in failed:
        print(f"  FAILED {url}: {reason}")
    return 1 if failed else 0


def manual_mode(file, url, requested_as_of, actual_as_of):
    path = Path(file).resolve()
    if MANUAL_DIR.resolve() not in path.parents:
        sys.exit(f"File must be inside {relpath(MANUAL_DIR)}/: {file}")
    if not path.is_file():
        sys.exit(f"File not found: {file}")
    for label, value in (("--requested-as-of", requested_as_of), ("--actual-as-of", actual_as_of)):
        if value and not DATE_RX.match(value):
            sys.exit(f"{label} must be YYYY-MM-DD, got {value!r}")
    try:
        check_host(url)
    except FetchError as exc:
        sys.exit(f"Bad --url: {exc.reason}")
    local = relpath(path)
    if local in manifest_paths():
        sys.exit(f"Already in manifest: {local}")

    data = path.read_bytes()
    row = {
        "url": url,
        "retrieved_at_utc": iso(datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)),
        "sha256": hashlib.sha256(data).hexdigest(),
        "page_last_updated": find_last_updated(data, path.suffix.lower() in (".html", ".htm")),
        "http_status": "manual",
        "local_path": local,
        "requested_as_of": requested_as_of or "",
        "actual_as_of": actual_as_of or "",
        "final_url": "",
    }
    append_row(MANIFEST, MANIFEST_COLUMNS, row)
    print("Registered:")
    for key in MANIFEST_COLUMNS:
        print(f"  {key}: {row[key]}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)

    p_fetch = sub.add_parser("fetch", help="download URLs and record them")
    p_fetch.add_argument("urls", nargs="*")
    p_fetch.add_argument("--list", action="append", default=[],
                         help="text file with one URL per line (# for comments); repeatable")
    p_fetch.add_argument("--dry-run", action="store_true", help="fetch and report, save nothing")

    p_manual = sub.add_parser("manual", help="register a file downloaded by hand")
    p_manual.add_argument("--file", required=True)
    p_manual.add_argument("--url", required=True)
    p_manual.add_argument("--requested-as-of", default="")
    p_manual.add_argument("--actual-as-of", default="")

    args = parser.parse_args()
    if args.mode == "fetch":
        urls = list(args.urls) + [u for path in args.list for u in read_url_list(path)]
        if not urls:
            parser.error("give at least one URL or --list")
        return fetch_mode(urls, args.dry_run)
    return manual_mode(args.file, args.url, args.requested_as_of, args.actual_as_of)


if __name__ == "__main__":
    sys.exit(main())
