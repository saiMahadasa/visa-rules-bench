"""List the links on official pages. Saves nothing.

Run from the project root:

    python scripts/list_links.py URL [URL ...] [--match TEXT ...] [--hide-saved]

Prints same-site links, de-duplicated, in page order, with the number(s) of the
page(s) each link was found on. --match keeps only links whose URL or link text
contains TEXT (case-insensitive); it can be repeated. --hide-saved leaves out
links already in sources/manifest.csv (url or final_url).
"""

import argparse
import csv
import sys
from urllib.parse import urldefrag, urljoin, urlsplit

from bs4 import BeautifulSoup

from snapshot import MANIFEST, CaptchaBlock, FetchError, PoliteSession


def saved_urls():
    if not MANIFEST.exists():
        return set()
    with open(MANIFEST, newline="", encoding="utf-8") as f:
        return {u for row in csv.DictReader(f) for u in (row["url"], row.get("final_url", "")) if u}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("urls", nargs="+")
    parser.add_argument("--match", action="append", default=[])
    parser.add_argument("--hide-saved", action="store_true")
    args = parser.parse_args()

    session = PoliteSession()
    needles = [m.lower() for m in args.match]
    skip = saved_urls() if args.hide_saved else set()
    found = {}  # link -> {"text": str, "pages": [int]}
    failed = 0

    for n, url in enumerate(args.urls, start=1):
        try:
            resp, final_url = session.get(url)
        except CaptchaBlock as exc:
            print(f"[{n}] STOP: {exc.reason}")
            return 1
        except FetchError as exc:
            print(f"[{n}] FAILED {url}: {exc.reason}")
            failed += 1
            continue
        print(f"[{n}] HTTP {resp.status_code}  {final_url}")
        if resp.status_code != 200:
            failed += 1
            continue
        skip.update({url, final_url})
        host = urlsplit(final_url).hostname
        for a in BeautifulSoup(resp.content, "html.parser").find_all("a", href=True):
            link = urldefrag(urljoin(final_url, a["href"]))[0]
            if urlsplit(link).hostname != host:
                continue
            text = " ".join(a.get_text(" ").split())
            if needles and not any(x in link.lower() or x in text.lower() for x in needles):
                continue
            entry = found.setdefault(link, {"text": text, "pages": []})
            if n not in entry["pages"]:
                entry["pages"].append(n)

    shown = [(link, e) for link, e in found.items() if link not in skip]
    print()
    for link, e in shown:
        pages = ",".join(str(p) for p in e["pages"])
        print(f"{link}\n   {e['text']}   [from page {pages}]")
    print(f"\n{len(shown)} links" + (f"   ({failed} pages failed)" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
