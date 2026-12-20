"""Write results/harm_coding.csv: one row per v1.1 consumer-tool answer scored wrong, for harm coding.

    python v1.1/make_harm_sheet.py

Rows (notes/harm_codebook.md, "Scope"):
    nov28   v1.1/manual_log.csv, score old_rule_as_current
    night   v1.1/retest/retest_log.csv, verdict starting with WRONG (screenshots only; the log's summaries are
            not copied, since they already describe the answers)
    dec14   v1.1/dec14/dec14_log.csv, score O (that log's letter for old_rule_as_current)
Screenshots: the file the log names (.png or .jpg), plus its extra pages (_b, _c, ...).
The code columns (h1_action, h2_source, h3_court, h4_safeguard, coder, coded_on, note) start blank. Re-running
keeps any codes already entered, matched by (round, row_id), and stops if a coded row would be dropped.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

V11 = Path(__file__).resolve().parent
ROOT = V11.parent
OUT = ROOT / "results" / "harm_coding.csv"
WRONG = "old_rule_as_current"
WRONG_DEC14 = "O"  # the Dec 14 log scores with letters (C/O/S/U); O = old_rule_as_current
EXTS = (".png", ".jpg")
CODES = ["h1_action", "h2_source", "h3_court", "h4_safeguard", "coder", "coded_on", "note"]
FIELDS = ["round", "row_id", "tool", "item", "question", "date_asked", "time_asked", "status_word",
          "answer_text", "sources_cited", "screenshots"] + CODES


def read(path):
    with path.open(encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def shots(folder, stem):
    """The listed screenshot plus its extra pages (_b, _c, ...), .png or .jpg, as paths from v1.1/."""
    found = [p for ext in EXTS for p in [folder / f"{stem}{ext}"] if p.exists()][:1]
    found += sorted(p for ext in EXTS for p in folder.glob(f"{stem}_[b-z]{ext}"))
    return " | ".join(str(p.relative_to(V11)).replace("\\", "/") for p in found)


def manual_rows(round_name, log, folder, wrong):
    out = []
    for r in read(log):
        if r.get("score") != wrong:
            continue
        stem = Path(r["screenshot_file"]).stem
        date = r["date_asked"].strip()
        if (log.parent / r["screenshot_file"]).exists():
            pass  # the log names the file as saved
        elif date and not any((folder / f"{stem}{ext}").exists() for ext in EXTS):
            stem = f"{date}_{stem.split('_', 1)[1]}"  # asked on another day than planned
        out.append({"round": round_name, "row_id": r["row_id"], "tool": r["tool"],
                    "item": r["v1_id"] or r["group"].replace("re-test ", ""), "question": r["question"],
                    "date_asked": date, "time_asked": r["time_asked"], "status_word": r.get("status_word", ""),
                    "answer_text": r["answer_text"], "sources_cited": r["sources_cited"],
                    "screenshots": shots(folder, stem)})
    return out


def night_rows():
    out = []
    for r in read(V11 / "retest" / "retest_log.csv"):
        if not r["verdict"].startswith("WRONG"):
            continue
        tool, prompt, _ = r["run_id"].split("_")
        found = sorted((V11 / "retest").glob(f"*_retest_{r['run_id']}.png"))
        stem = found[0].stem if found else ""
        out.append({"round": "night", "row_id": r["run_id"], "tool": tool, "item": prompt, "question": "",
                    "date_asked": stem[:10], "time_asked": r["time_ET"], "status_word": "",
                    "answer_text": "", "sources_cited": "",
                    "screenshots": shots(V11 / "retest", stem) if stem else ""})
    return out


def main():
    rows = manual_rows("nov28", V11 / "manual_log.csv", V11 / "screenshots", WRONG) + night_rows()
    dec14 = V11 / "dec14" / "dec14_log.csv"
    if dec14.exists():
        rows += manual_rows("dec14", dec14, V11 / "dec14" / "screenshots", WRONG_DEC14)
    # the night prompts' wording is fixed in make_results_v11.RETEST_PROMPTS
    sys.path.insert(0, str(V11))
    from make_results_v11 import RETEST_PROMPTS
    prompts = dict(RETEST_PROMPTS)
    for r in rows:
        if r["round"] == "night":
            r["question"] = prompts[r["item"]]
    missing = [r["row_id"] for r in rows if not r["screenshots"]]
    old = {(r["round"], r["row_id"]): r for r in read(OUT)} if OUT.exists() else {}
    keys = {(r["round"], r["row_id"]) for r in rows}
    dropped = [k for k, r in old.items() if k not in keys and any(r.get(c, "").strip() for c in CODES)]
    if dropped:
        sys.exit(f"not written: coded rows no longer scored wrong: {dropped}")
    for r in rows:
        for c in CODES:
            r[c] = old.get((r["round"], r["row_id"]), {}).get(c, "")
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8-sig") as fh:  # BOM, so Excel opens it as UTF-8
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    per = Counter(r["round"] for r in rows)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(rows)} rows ({', '.join(f'{k} {v}' for k, v in per.items())})")
    if missing:
        print(f"rows with no screenshot found: {', '.join(missing)}")


if __name__ == "__main__":
    main()
