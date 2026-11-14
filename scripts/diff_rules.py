"""Compare the old and current 8 CFR 214.2 text files paragraph by paragraph.

Run from the project root:

    python scripts/diff_rules.py

Reads (made by scripts/extract_text.py):
    sources/text/manual/ecfr_214-2_on_2025-12-01.html.txt
    sources/text/manual/ecfr_214-2_current_2026-10-26.html.txt
Writes:
    results/rule_changes.md

Paragraphs are matched by their [214.2(...)] label. A paragraph that was renumbered
shows up as removed under the old label and added under the new one. Lines without a
label (headings, tables, notes) are compared as a sequence in a separate section.
"""

import difflib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD = ROOT / "sources" / "text" / "manual" / "ecfr_214-2_on_2025-12-01.html.txt"
NEW = ROOT / "sources" / "text" / "manual" / "ecfr_214-2_current_2026-10-26.html.txt"
REPORT = ROOT / "results" / "rule_changes.md"
LABEL_RX = re.compile(r"^\[(214\.2\([^\]]*)\] (.*)$")


def load(path):
    content = path.read_text(encoding="utf-8")
    header, sep, body = content.partition("\n---\n")
    if not sep:
        sys.exit(f"{path} has no header separator")
    fields = dict(line.split(": ", 1) for line in header.splitlines() if ": " in line)
    labeled, order, unlabeled, repeated = {}, [], [], []
    seen = {}
    for line in body.splitlines():
        m = LABEL_RX.match(line)
        if m:
            label, text = m.groups()
            # The source itself can repeat a label (e.g. two "(j)(1)(iv)" in eCFR 2026-10-22).
            # Keep both, as published: the later one is keyed "label (occurrence N)".
            seen[label] = seen.get(label, 0) + 1
            if seen[label] > 1:
                repeated.append(label)
                label = f"{label} (occurrence {seen[label]})"
            labeled[label] = text
            order.append(label)
        elif line.strip():
            unlabeled.append(line)
    return fields, labeled, order, unlabeled, repeated


def cell(text):
    return text.replace("|", "\\|")


def word_diff(old, new):
    a, b = old.split(), new.split()
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            out.append(" ".join(a[i1:i2]))
        if op in ("delete", "replace"):
            out.append("~~" + " ".join(a[i1:i2]) + "~~")
        if op in ("insert", "replace"):
            out.append("**" + " ".join(b[j1:j2]) + "**")
    return " ".join(out)


def main():
    old_fields, old, old_order, old_unl, old_rep = load(OLD)
    new_fields, new, new_order, new_unl, new_rep = load(NEW)
    old_date = old_fields.get("actual_as_of", "?")
    new_date = new_fields.get("actual_as_of", "?")

    changed = [l for l in new_order if l in old and old[l] != new[l]]
    added = [l for l in new_order if l not in old]
    removed = [l for l in old_order if l not in new]
    unchanged = sum(1 for l in new_order if l in old and old[l] == new[l])

    md = [
        "# Changes in 8 CFR 214.2",
        "",
        f"Old: eCFR as of **{old_date}**, `{old_fields.get('raw_file')}` (sha256 `{old_fields.get('raw_sha256')}`)  ",
        f"New: eCFR as of **{new_date}**, `{new_fields.get('raw_file')}` (sha256 `{new_fields.get('raw_sha256')}`)",
        "",
        "Made by `scripts/diff_rules.py` from the text files in `sources/text/manual/`. "
        "Paragraphs are matched by label; a renumbered paragraph appears as removed + added.",
        "",
        "| | Paragraphs |",
        "|---|---|",
        f"| Changed | {len(changed)} |",
        f"| Added | {len(added)} |",
        f"| Removed | {len(removed)} |",
        f"| Unchanged | {unchanged} |",
        f"| Total old / new | {len(old)} / {len(new)} |",
        "",
    ]
    for name, reps in (("old", old_rep), ("new", new_rep)):
        for label in reps:
            md.append(f"> **Note:** the {name} source itself uses the label `{label}` more than once. "
                      "Both paragraphs are kept as published; the later one is listed as \"(occurrence 2)\".")
            md.append("")
    md += [
        "## Changed paragraphs",
        "",
    ]
    for label in changed:
        md += [
            f"### {label}",
            "",
            f"| Old ({old_date}) | New ({new_date}) |",
            "|---|---|",
            f"| {cell(old[label])} | {cell(new[label])} |",
            "",
            f"Word diff (~~removed~~ **added**): {word_diff(old[label], new[label])}",
            "",
        ]
    md += ["## Added paragraphs", ""]
    for label in added:
        md += [f"### {label}", "", f"| Old ({old_date}) | New ({new_date}) |", "|---|---|",
               f"| *(not present)* | {cell(new[label])} |", ""]
    md += ["## Removed paragraphs", ""]
    for label in removed:
        md += [f"### {label}", "", f"| Old ({old_date}) | New ({new_date}) |", "|---|---|",
               f"| {cell(old[label])} | *(not present)* |", ""]

    md += ["## Lines without a label (headings, tables, notes)", ""]
    diff_lines = [
        line for line in difflib.unified_diff(old_unl, new_unl, lineterm="", n=0)
        if not line.startswith(("---", "+++", "@@"))
    ]
    if diff_lines:
        md += ["```diff", *diff_lines, "```", ""]
    else:
        md += ["No differences.", ""]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(f"Changed: {len(changed)}  Added: {len(added)}  Removed: {len(removed)}  Unchanged: {unchanged}")
    print(f"Unlabeled lines differing: {len(diff_lines)}")
    for label in old_rep + new_rep:
        print(f"NOTE: label {label} appears more than once in a source (kept as published)")
    print(f"Wrote {REPORT.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
