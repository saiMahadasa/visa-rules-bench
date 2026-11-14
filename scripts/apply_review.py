"""Apply Sai's decisions from items/review_decisions.csv to the candidates.

Run from the project root:

    python scripts/apply_review.py            # dry run: shows what would happen, writes nothing
    python scripts/apply_review.py --apply    # applies the decisions

Decision codes (column "decision", upper or lower case):
    A  accept as is
    S  accept with suggested_question
    E  accept with my_question
    R  reject (stays in candidates.csv with status "rejected")
    K  skip (stays pending); an empty decision also leaves the item pending

Accepting works like scripts/review.py: the row is copied into items/items.csv with
checked_by = "Sai" and review_action = "accepted" (question unchanged) or "edited"
(question replaced by S or E), and the candidate's status becomes "accepted". Before
accepting, the row is checked with the same rules as scripts/validate_items.py, including
that source_quote (and any trap or court-status quote) appears in the text version of its
snapshot and that the question does not contain the answer. A row that fails stays pending,
and the reason is printed. A non-empty "reason" is added to the item's notes.

After the decisions, twins are checked: if a rejected item's twin is still pending or
accepted, the twin is reported as needing a new twin (it is not changed).

review_decisions.csv itself is never changed, so the script can be re-run: items that are
no longer pending are reported and left alone. Files are written only with --apply
(items.csv first, then candidates.csv, each via a temp file).

Options (for testing on copies): --decisions PATH --candidates PATH --items PATH
"""

import argparse
import csv
import sys
from datetime import date
from pathlib import Path

from review import REVIEWER, item_from, read_rows, write_rows
from validate_items import CANDIDATE_COLUMNS, CANDIDATES, COLUMNS, ITEMS, ROOT, TextCache, check_file, check_row

DECISIONS = ROOT / "items" / "review_decisions.csv"
DECISION_COLUMNS = ["id", "precheck_flag", "suggested_question", "decision", "my_question", "reason"]
CODES = {"A", "S", "E", "R", "K", ""}


def read_decisions(path):
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Excel may add a BOM
            reader = csv.DictReader(f)
            if [c.strip() for c in reader.fieldnames or []] != DECISION_COLUMNS:
                sys.exit(f"{path}: header must be {','.join(DECISION_COLUMNS)}")
            return [{k.strip(): (v or "").strip() for k, v in r.items()} for r in reader]
    except UnicodeDecodeError:
        sys.exit(f"{path} is not UTF-8. In Excel, save it as \"CSV UTF-8 (Comma delimited)\".")


def add_note(notes, text):
    return f"{notes} {text}".strip() if notes else text


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--decisions", default=str(DECISIONS))
    parser.add_argument("--candidates", default=str(CANDIDATES))
    parser.add_argument("--items", default=str(ITEMS))
    parser.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    args = parser.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    decisions = read_decisions(Path(args.decisions))
    candidates = read_rows(Path(args.candidates), CANDIDATE_COLUMNS)
    items = read_rows(Path(args.items), COLUMNS)
    index = {r["id"]: i for i, r in enumerate(candidates)}
    item_ids = {r["id"] for r in items}
    texts = TextCache()
    today = date.today().isoformat()

    done = {"accepted": [], "edited": [], "rejected": [], "left pending": [], "failed": [], "not pending": []}
    errors = []
    seen = set()
    for d in decisions:
        cid, code = d["id"], d["decision"].upper()
        if not cid:
            continue
        if cid in seen:
            errors.append(f"{cid}: listed more than once in the decisions file; only the first row is used")
            continue
        seen.add(cid)
        if code not in CODES:
            errors.append(f"{cid}: unknown decision {d['decision']!r} (use A, S, E, R or K)")
            done["failed"].append(cid)
            continue
        if cid not in index:
            errors.append(f"{cid}: not an id in candidates.csv")
            done["failed"].append(cid)
            continue
        cand = candidates[index[cid]]
        if code in ("", "K"):
            if cand["status"] == "pending":
                done["left pending"].append(cid)
            continue
        if cand["status"] != "pending":
            done["not pending"].append(f"{cid} ({cand['status']})")
            continue
        note = f"Sai's review ({today}): {d['reason']}" if d["reason"] else ""

        if code == "R":
            candidates[index[cid]] = dict(cand, status="rejected", notes=add_note(cand["notes"], note) if note else cand["notes"])
            done["rejected"].append(cid)
            continue

        draft = dict(cand)
        if code in ("S", "E"):
            new_q = d["suggested_question"] if code == "S" else d["my_question"]
            if not new_q:
                errors.append(f"{cid}: decision {code} but {'suggested_question' if code == 'S' else 'my_question'} is empty")
                done["failed"].append(cid)
                continue
            draft["question"] = new_q
        if note:
            draft["notes"] = add_note(draft["notes"], note)
        action = "edited" if draft["question"] != cand["question"] else "accepted"
        item = item_from(draft, action)
        row_errors = check_row(item, set(item_ids), texts, candidates=False)
        if row_errors:
            errors.append(f"{cid}: not accepted (left pending):\n      - " + "\n      - ".join(row_errors))
            done["failed"].append(cid)
            continue
        items.append(item)
        item_ids.add(cid)
        candidates[index[cid]] = dict(draft, status="accepted", checked_by=REVIEWER, review_action=action)
        done[action].append(cid)

    # twins: a rejected item's twin is left without a pair
    by_id = {r["id"]: r for r in candidates}
    warnings = []
    for cid in done["rejected"]:
        twin = by_id[cid]["twin_id"]
        if twin and twin in by_id and by_id[twin]["status"] != "rejected":
            warnings.append(f"{twin} ({by_id[twin]['status']}) lost its twin {cid}: give it a new twin, or reject it too")
    for line, rid, errs in check_file([(0, r) for r in items], {r["id"] for r in candidates}):
        warnings += [f"items.csv {rid}: {e}" for e in errs]

    print(("APPLIED" if args.apply else "DRY RUN (nothing written; add --apply to apply)") + f": {len(decisions)} decision rows")
    for key, ids in done.items():
        if ids:
            print(f"  {key:13} {len(ids):3}  {', '.join(ids)}")
    for e in errors:
        print("ERROR   " + e)
    for w in warnings:
        print("WARNING " + w)
    if args.apply and (done["accepted"] or done["edited"] or done["rejected"]):
        write_rows(Path(args.items), COLUMNS, items)
        write_rows(Path(args.candidates), CANDIDATE_COLUMNS, candidates)
        print("Saved items.csv and candidates.csv. Run scripts/validate_items.py --candidates to check the whole file.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
