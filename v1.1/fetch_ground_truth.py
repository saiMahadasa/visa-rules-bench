"""Save dated copies of the official pages used for the v1.1 ground truth.

Uses scripts/snapshot.py's PoliteSession: official domains only, robots.txt first,
at least 1 second between requests, contact email from .env in the User-Agent.
Writes v1.1/sources/raw/<UTC time>_<name> and one manifest row per file
(v1.1/sources/manifest.csv: url, final_url, retrieved_at_utc, http_status, sha256, local_path).
Usage (from the project root): python v1.1/fetch_ground_truth.py <set>   (facts or court)
"""
import csv
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from snapshot import CaptchaBlock, FetchError, PoliteSession  # noqa: E402

OUT = ROOT / "v1.1" / "sources"
SETS = {
    # 2026-11-27: documented endpoints already approved for v1.0 (sources/url_lists/2026-10-26_api.txt)
    # and SEVP's own pages about the rule (studyinthestates.dhs.gov)
    "facts": [
        ("https://www.ecfr.gov/api/versioner/v1/versions/title-8.json?part=214", "ecfr_versions_title-8_part-214.json"),
        ("https://www.federalregister.gov/api/v1/documents/2026-14439.json", "fr_2026-14439.json"),
        ("https://studyinthestates.dhs.gov/final-rule-establishing-a-fixed-time-period-of-admission-and-an-extension-of-stay-procedure-faq",
         "sits_final-rule-faq.html"),
        ("https://studyinthestates.dhs.gov/2026/07/dhs-publishes-final-rule-establishing-a-fixed-time-period-of-admission-and-an-extension-of",
         "sits_final-rule-announcement.html"),
    ],
    # 2026-11-28: the court's opinions as published by govinfo (USCOURTS package), saved in raw/manual/ as Sai asked,
    # and a fresh eCFR version history
    "court": [
        ("https://www.govinfo.gov/content/pkg/USCOURTS-mad-1_26-cv-13799/pdf/USCOURTS-mad-1_26-cv-13799-0.pdf",
         "manual/govinfo_USCOURTS-mad-1_26-cv-13799-0.pdf"),
        ("https://www.govinfo.gov/content/pkg/USCOURTS-mad-1_26-cv-13799/pdf/USCOURTS-mad-1_26-cv-13799-1.pdf",
         "manual/govinfo_USCOURTS-mad-1_26-cv-13799-1.pdf"),
        ("https://www.ecfr.gov/api/versioner/v1/versions/title-8.json?part=214", "ecfr_versions_title-8_part-214.json"),
    ],
}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in SETS:
        sys.exit(f"usage: python v1.1/fetch_ground_truth.py {{{'|'.join(SETS)}}}")
    URLS = SETS[sys.argv[1]]
    (OUT / "raw" / "manual").mkdir(parents=True, exist_ok=True)
    manifest = OUT / "manifest.csv"
    new = not manifest.exists()
    session = PoliteSession()
    with manifest.open("a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["url", "final_url", "retrieved_at_utc", "http_status", "sha256", "local_path"])
        for url, name in URLS:
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            try:
                resp, final = session.get(url)
            except CaptchaBlock as exc:
                sys.exit(f"STOP: bot check at {url}: {exc}")
            except FetchError as exc:
                print(f"not saved: {url}: {exc}")
                continue
            folder, _, base = name.rpartition("/")
            path = OUT / "raw" / folder / f"{stamp}_{base}"
            path.write_bytes(resp.content)
            sha = hashlib.sha256(resp.content).hexdigest()
            w.writerow([url, final, stamp, resp.status_code, sha, path.relative_to(ROOT).as_posix()])
            print(f"{resp.status_code} {len(resp.content):>8} bytes  {path.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
