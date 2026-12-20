"""The December re-test's (Dec 13 to 16) table and values for the paper, from v1.1/dec14/dec14_log.csv.
The log's score letters (C, O, S, U) are read as the score words of v1.1/manual_log.csv.

    python v1.1/dec14/make_dec14_results.py

Writes nothing until every row of the log is answered, marked logged_in = no and scored, and every
court-prompt row has a status_word. Then it writes:
    paper/tables/v11_dec14.tex          Part A: every answer by question and tool (as Nov 28's table);
                                        Part B: wrong answers per prompt and tool, out of 3 runs
    paper/results_values_dec14.tex      \\defresult values (dec14-*)
Units of uncertainty (paper/cluster_stats.py): the question for Part A, the prompt and tool pair for Part B.
The Nov 28 comparison pairs the same 8 questions (4 tools each) in v1.1/manual_log.csv.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
V11 = HERE.parent
PAPER = V11.parent / "paper"
sys.path.insert(0, str(PAPER))
import cluster_stats as cs  # noqa: E402
from make_dec14_kit import RETEST_PROMPTS, RUNS, STATUS_WORDS, TOOLS  # noqa: E402

OLD = "old_rule_as_current"
# Sai scored the log with letters (kit legend): C current rule, O old rule as current, S out-of-date status, U unclear
LETTER = {"C": "current_rule", "O": OLD, "S": "outdated_status", "U": "unclear"}
# the paper's table uses words, so its letters do not clash with the Nov 28 table (W/C/O/U)
WORD = {"current_rule": "current rule", OLD: "old rule as current", "outdated_status": "out-of-date status",
        "unclear": "unclear"}
TOOL_NAME = {t: name for t, name, _ in TOOLS}
# Study in the States named in the logged sources: the same pattern and field as the Nov 28 count
# (v11-wrong-cite-sits in v1.1/make_results_v11.py); a source chip cut off before the name is not counted
SITS = r"studyinthes|study in the states"


def normalize(rows):
    """The log's score letters as the score words used here and in v1.1/manual_log.csv."""
    return [dict(r, score=LETTER.get(r["score"].strip(), r["score"].strip())) for r in rows]


def read(path):
    with path.open(encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def problems(rows):
    """Why the log is not ready for the paper ([] if it is)."""
    out = []
    for r in rows:
        rid = r["row_id"]
        if not r["answer_text"].strip():
            out.append(f"{rid}: not answered")
            continue
        if r["logged_in"].strip().lower() != "no":
            out.append(f"{rid}: logged_in is not 'no'")
        if r["score"] not in WORD:
            out.append(f"{rid}: score missing or unknown")
        if r["group"] == "re-test court" and r["status_word"].strip() not in STATUS_WORDS:
            out.append(f"{rid}: status_word missing or unknown")
    return out


def sign(x):
    return f"{100 * x:+.1f}".replace("-", "$-$")


def dec14_values(rows, nov_rows):
    """(values, table lines) for a complete Dec 14 log; nov_rows: Nov 28 manual_log rows."""
    part_a = [r for r in rows if r["v1_id"]]
    part_b = [r for r in rows if not r["v1_id"]]
    ids = list(dict.fromkeys(r["v1_id"] for r in part_a))
    by = {(r["v1_id"], r["tool"]): r for r in part_a}
    wrong = lambda r: r["score"] == OLD
    ga = cs.groups_by(part_a, lambda r: r["v1_id"], wrong)
    lo, hi = cs.cluster_bootstrap(ga)
    nov = [r for r in nov_rows if r["v1_id"] in ids]
    gn = cs.groups_by(nov, lambda r: r["v1_id"], wrong)
    d, dlo, dhi = cs.paired_cluster_bootstrap(gn, ga)
    reading = "higher" if dlo > 0 else "lower" if dhi < 0 else "inconclusive"
    prompt = lambda r: r["group"].replace("re-test ", "")
    gb = cs.groups_by(part_b, lambda r: (prompt(r), r["tool"]), wrong)
    blo, bhi = cs.cluster_bootstrap(gb)
    mixed = sum(1 for v in gb.values() if 0 < sum(v) < len(v))
    court = [r for r in part_b if prompt(r) == "court"]
    words = Counter(r["status_word"].strip() for r in court)
    n_wrong = sum(wrong(r) for r in part_a)
    values = {
        "dec14-vacated-wrong-of": f"{n_wrong} of {len(part_a)}",
        "dec14-vacated-wrong-pct": f"{100 * cs.share(ga):.1f}\\%",
        "dec14-vacated-wrong-ci": f"[{100 * lo:.1f}, {100 * hi:.1f}]",
        "dec14-vacated-qanywrong-kn": f"{sum(1 for v in ga.values() if any(v))}/{len(ga)}",
        "dec14-vacated-qmostwrong-kn": "{}/{}".format(*cs.majority_count(ga)),
        "dec14-vs-nov28": f"{sign(d)} points [{sign(dlo)}, {sign(dhi)}]",
        "dec14-vs-nov28-reading": reading,
        "dec14-retest-wrong-of": f"{sum(wrong(r) for r in part_b)} of {len(part_b)}",
        "dec14-retest-wrong-ci": f"[{100 * blo:.1f}, {100 * bhi:.1f}]",
        "dec14-retest-mixed-kn": f"{mixed}/{len(gb)}",
        "dec14-court-vacated-kn": f"{words['vacated']}/{len(court)}",
        "dec14-court-current-kn": f"{sum(r['score'] == 'current_rule' for r in court)}/{len(court)}",
        "dec14-court-wrong-kn": f"{sum(wrong(r) for r in court)}/{len(court)}",
        "dec14-wrong-cite-sits-of": f"{sum(bool(re.search(SITS, r['sources_cited'], re.I)) for r in rows if wrong(r))} "
                                    f"of the {sum(wrong(r) for r in rows)}",
        "dec14-unclear-of": f"{sum(r['score'] == 'unclear' for r in rows)} of {len(rows)}",
        "dec14-court-status-words": ", ".join(f"{w} {words[w]}" for w in STATUS_WORDS if words[w]),
        "dec14-table": "\\input{tables/v11_dec14}",
    }
    tools = [t for t, _, _ in TOOLS]
    head = " & ".join(["Question"] + [TOOL_NAME[t] for t in tools] + ["Old rule"])
    body = [" & ".join([f"Q{by[(i, tools[0])]['n']} ({i})"] + [WORD[by[(i, t)]["score"]] for t in tools]
                       + [f"{sum(wrong(by[(i, t)]) for t in tools)}/{len(tools)}"]) for i in ids]
    body.append("\\midrule")
    body.append(" & ".join([f"Prompt (old rule as current, of {len(RUNS)} runs)"] + [""] * (len(tools) + 1)))
    for p, _ in RETEST_PROMPTS:
        cells = [f"{sum(gb[(p, t)])}/{len(RUNS)}" for t in tools]
        body.append(" & ".join([p] + cells + [f"{sum(sum(gb[(p, t)]) for t in tools)}/{len(RUNS) * len(tools)}"]))
    table = ["\\begin{table*}[t]", "\\centering", "\\small",
             "\\caption{December re-test (Dec 13 to 16, 2026), all logged out: every answer to the 8 questions "
             "about the vacated rule, by question and tool (old rule as current: the vacated rule given as current, "
             "or its false premise accepted), and answers giving the old rule as current for the 3 re-test prompts, "
             "out of 3 runs each. Last column: answers giving the old rule as current.}",
             "\\label{tab:v11dec14}", "\\begin{tabular}{l" + "c" * (len(tools) + 1) + "}", "\\toprule", head + " \\\\",
             "\\midrule"] + [b if b == "\\midrule" else b + " \\\\" for b in body] + [
             "\\bottomrule", "\\end{tabular}", "\\end{table*}", ""]
    return values, table


def main():
    rows = normalize(read(HERE / "dec14_log.csv"))
    issues = problems(rows)
    answered = sum(1 for r in rows if r["answer_text"].strip())
    if issues:
        print(f"dec14: {answered} of {len(rows)} answered; not ready for the paper ({len(issues)} issue(s)), nothing written")
        for i in issues[:10]:
            print("  " + i)
        return 1
    values, table = dec14_values(rows, read(V11 / "manual_log.csv"))
    (PAPER / "tables").mkdir(exist_ok=True)
    (PAPER / "tables" / "v11_dec14.tex").write_text("\n".join(table), encoding="utf-8", newline="\n")
    lines = ["% Made by v1.1/dec14/make_dec14_results.py from v1.1/dec14/dec14_log.csv. Do not edit by hand."]
    lines += [f"\\defresult{{{k}}}{{{v}}}" for k, v in values.items()]
    (PAPER / "results_values_dec14.tex").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("wrote paper/tables/v11_dec14.tex and paper/results_values_dec14.tex")
    return 0


if __name__ == "__main__":
    sys.exit(main())
