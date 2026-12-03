"""Check v1.1/manual_log.csv after a manual session. Changes nothing.

Reports, per tool: rows done, rows missing an answer or date, screenshots named in the log
that are missing from v1.1/screenshots/, screenshots in the folder that no row names, and
any question text that no longer matches v1.1/questions.csv, and answers that cite the
benchmark's own public repo.
Usage (from the project root): python v1.1/check_manual_log.py
"""
import csv
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def main():
    with (ROOT / "questions.csv").open(encoding="utf-8") as fh:
        questions = {r["v1_id"]: r["question"] for r in csv.DictReader(fh)}
    with (ROOT / "manual_log.csv").open(encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    done, problems, named = Counter(), [], set()
    for r in rows:
        rid = r["row_id"]
        if r["question"] != questions.get(r["v1_id"]):
            problems.append(f"{rid}: question text differs from questions.csv")
        if not r["answer_text"].strip():
            continue
        done[r["tool"]] += 1
        if not DATE.match(r["date_asked"].strip()):
            problems.append(f"{rid}: date_asked missing or not YYYY-MM-DD")
        if "visa-rules-bench" in (r["sources_cited"] + r["answer_text"]).lower():
            problems.append(f"{rid}: cites the benchmark's own repo (the answer may come from our gold answers)")
        # the listed name uses the planned run day; a row asked on another day may use its date_asked instead
        listed = r["screenshot_file"]
        dated = re.sub(r"screenshots/\d{4}-\d{2}-\d{2}_", f"screenshots/{r['date_asked'].strip()}_", listed)
        found = [s for s in dict.fromkeys([listed, dated]) if (ROOT / s).exists()]
        named.update(Path(s).name for s in (found or [dated]))
        if not found:
            problems.append(f"{rid}: screenshot not found: {dated}")
    on_disk = {p.name for p in (ROOT / "screenshots").glob("*") if p.name != ".gitkeep"}
    stems = {Path(n).stem for n in named}
    # extra pages of one answer are named <stem>_b.png, <stem>_c.png, ...
    extras = {n for n in on_disk - named if re.sub(r"_[b-z]$", "", Path(n).stem) not in stems}
    for extra in sorted(extras):
        problems.append(f"screenshot not named by any answered row: screenshots/{extra}")
    total = Counter(r["tool"] for r in rows)
    for tool in total:
        print(f"{tool}: {done[tool]} of {total[tool]} answered")
    print("problems:" if problems else "problems: none")
    for p in problems:
        print("  " + p)


if __name__ == "__main__":
    main()
