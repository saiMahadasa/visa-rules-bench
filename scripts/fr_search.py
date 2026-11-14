"""Search the Federal Register API and print matches. Saves nothing.

Run from the project root:

    python scripts/fr_search.py --term "duration of status" --type RULE --from 2026-07-01 --to 2026-07-31
    python scripts/fr_search.py --cfr 8:214 --type RULE --from 2025-06-01

Endpoint (confirmed by live test 2026-10-26, see notes/decisions.md):
    https://www.federalregister.gov/api/v1/documents.json

The --type and date filters are sent as conditions[type][] and
conditions[publication_date][gte|lte]. The script checks each result's type and
publication date against the filters, so a filter the API ignored shows up as a warning.
--cfr TITLE:PART is sent as conditions[cfr][title] and conditions[cfr][part]. The search
results do not list CFR references, so check each hit with its single-document record
(api/v1/documents/{number}.json, field cfr_references). --term is optional when --cfr is given.
"""

import argparse
import sys
from urllib.parse import urlencode

from snapshot import CaptchaBlock, FetchError, PoliteSession

ENDPOINT = "https://www.federalregister.gov/api/v1/documents.json"
TYPE_LABELS = {"RULE": "Rule", "PRORULE": "Proposed Rule", "NOTICE": "Notice", "PRESDOCU": "Presidential Document"}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--term")
    parser.add_argument("--cfr", help="TITLE:PART, e.g. 8:214")
    parser.add_argument("--type", action="append", choices=sorted(TYPE_LABELS), help="repeatable")
    parser.add_argument("--from", dest="date_from", help="publication date on or after, YYYY-MM-DD")
    parser.add_argument("--to", dest="date_to", help="publication date on or before, YYYY-MM-DD")
    parser.add_argument("--per-page", type=int, default=20)
    args = parser.parse_args()
    if not args.term and not args.cfr:
        parser.error("give --term or --cfr")

    params = [("per_page", str(args.per_page))]
    if args.term:
        params.append(("conditions[term]", args.term))
    if args.cfr:
        title, part = args.cfr.split(":")
        params += [("conditions[cfr][title]", title), ("conditions[cfr][part]", part)]
    for t in args.type or []:
        params.append(("conditions[type][]", t))
    if args.date_from:
        params.append(("conditions[publication_date][gte]", args.date_from))
    if args.date_to:
        params.append(("conditions[publication_date][lte]", args.date_to))
    url = f"{ENDPOINT}?{urlencode(params)}"
    print(f"GET {url}\n")

    try:
        resp, _ = PoliteSession().get(url)
    except (CaptchaBlock, FetchError) as exc:
        print(f"FAILED: {exc.reason}")
        return 1
    print(f"HTTP {resp.status_code}")
    if resp.status_code != 200:
        print(resp.text[:500])
        return 1

    data = resp.json()
    results = data.get("results") or []
    print(f"count reported by API: {data.get('count')}   shown: {len(results)}\n")
    wanted_types = {TYPE_LABELS[t] for t in args.type or []}
    for doc in results:
        number = doc.get("document_number")
        doc_type = doc.get("type")
        pub = doc.get("publication_date") or ""
        print(f"{number} | {doc_type} | {pub}")
        print(f"   {doc.get('title')}")
        print(f"   {doc.get('html_url')}")
        if wanted_types and doc_type not in wanted_types:
            print(f"   WARNING: type {doc_type!r} not in filter")
        if (args.date_from and pub < args.date_from) or (args.date_to and pub > args.date_to):
            print("   WARNING: publication date outside filter")
    return 0


if __name__ == "__main__":
    sys.exit(main())
