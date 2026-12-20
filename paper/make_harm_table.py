"""The harm table and values for the paper, from Sai's codes in results/harm_coding.csv.

    python paper/make_harm_table.py

The codes and their values are those of notes/harm_codebook.md. Writes nothing until every row
has all four codes, each one of the codebook's values. Then it writes:
    paper/tables/harm.tex             each code value by round (Nov 28, night re-test, Dec 14): answers,
                                      and in the last column answers and the questions they came from
    paper/results_values_harm.tex     \\defresult values: harm-n, harm-n-<round>, harm-questions,
                                      harm-<code>-<value>-kn (answers, all rounds), harm-<code>-<value>-q
                                      (the questions or prompts those answers came from), harm-table
The author coded every row alone; there is no second scorer (notes/harm_codebook.md).
"""
import csv
import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parent
ROOT = PAPER.parent
SHEET = ROOT / "results" / "harm_coding.csv"
# notes/harm_codebook.md: column, label, values in the codebook's order
CODES = [
    ("h1_action", "Action", ["leave_early", "wrong_filing", "fixed_end_date", "none", "unclear"]),
    ("h2_source", "Source cited", ["vacated_rule_text", "secondary", "current_official", "none"]),
    ("h3_court", "Court", ["vacatur", "postponement_only", "none"]),
    ("h4_safeguard", "Safeguard", ["dso", "attorney", "official_sources", "none"]),
]
ROUNDS = [("nov28", "Nov 28"), ("night", "Night"), ("dec14", "\\shortstack{Dec 13\\\\to 16}")]  # two lines: fits
TOOL = {"chatgpt": "ChatGPT", "perplexity": "Perplexity", "google": "Google AI Overviews",
        "google_ai_overview": "Google AI Overviews", "gemini": "the Gemini app", "gemini_app": "the Gemini app"}
ROUND_NAME = {"nov28": "November 28", "night": "night re-test", "dec14": "December re-test"}
MONTH = {"11": "November", "12": "December"}
STEP = {"leave_early": "plan to leave early", "wrong_filing": "file Form I-539 with USCIS instead of asking the DSO",
        "fixed_end_date": "plan around a fixed admission end date"}


def vacatur_sentence(rows):
    """One sentence on the wrong answers coded as mentioning the vacatur (h3_court = vacatur)."""
    hit = [r for r in rows if r["h3_court"].strip() == "vacatur"]
    if not hit:
        return "No wrong answer mentioned the vacatur."
    where = "; ".join(f"{TOOL.get(r['tool'], r['tool'])}, {r['item']}, {ROUND_NAME[r['round']]}, "
                      f"{MONTH[r['date_asked'][5:7]]} {int(r['date_asked'][8:10])}" for r in hit)
    steps = {r["h1_action"].strip() for r in hit}
    lead = "The one wrong answer that mentioned" if len(hit) == 1 else f"The {len(hit)} wrong answers that mentioned"
    if len(steps) == 1 and next(iter(steps)) in STEP:
        return f"{lead} the vacatur ({where}) would still lead a student to {STEP[next(iter(steps))]}."
    return f"{lead} the vacatur ({where}) still gave the vacated rule as current in another respect."
LABEL = {"leave_early": "leave early", "wrong_filing": "wrong filing", "fixed_end_date": "fixed end date",
         "vacated_rule_text": "vacated rule's text", "current_official": "current official text",
         "postponement_only": "postponement only", "official_sources": "check official sources",
         "dso": "DSO"}


def problems(rows):
    out = []
    for r in rows:
        for col, _, allowed in CODES:
            v = r.get(col, "").strip()
            if not v:
                out.append(f"{r['round']} {r['row_id']}: {col} not coded")
            elif v not in allowed:
                out.append(f"{r['round']} {r['row_id']}: {col} '{v}' is not a codebook value")
    return out


def harm_values(rows):
    """(values, table lines) for a fully coded sheet."""
    rounds = [(k, name) for k, name in ROUNDS if any(r["round"] == k for r in rows)]
    values = {"harm-n": str(len(rows)), "harm-table": "\\input{tables/harm}",
              "harm-questions": str(len({r["item"] for r in rows})), "harm-vacatur-sentence": vacatur_sentence(rows)}
    for k, _ in rounds:
        values[f"harm-n-{k}"] = str(sum(r["round"] == k for r in rows))
    body = []
    for col, label, allowed in CODES:
        body.append(f"\\multicolumn{{{len(rounds) + 2}}}{{l}}{{\\textit{{{label}}}}}")
        for v in allowed:
            hit = [r for r in rows if r[col].strip() == v]
            key = f"harm-{col.split('_')[0]}-{v.replace('_', '')}"
            values[f"{key}-kn"] = f"{len(hit)}/{len(rows)}"
            cells = [str(sum(r["round"] == k for r in hit)) for k, _ in rounds]
            items = len({r["item"] for r in hit})
            values[f"{key}-q"] = str(items)  # questions or prompts these answers came from
            body.append(" & ".join([LABEL.get(v, v)] + cells + [f"{len(hit)} ({items})"]))
    n_round = [str(sum(r["round"] == k for r in rows)) for k, _ in rounds]
    head = " & ".join(["Code"] + [name for _, name in rounds] + ["All (questions)"])
    table = ["\\begin{table}[t]", "\\centering", "\\small",
             "\\caption{Harm codes of the consumer tools' wrong answers, by round (November 28; the night re-test, "
             "November 28 to 29; the December re-test, Dec 13 to 16), as answers; last column: answers, and "
             "in brackets the questions or prompts they came from. Codebook: \\texttt{notes/harm\\_codebook.md}.}",
             "\\label{tab:harm}", "\\begin{tabular}{l" + "c" * (len(rounds) + 1) + "}", "\\toprule", head + " \\\\",
             " & ".join(["wrong answers"] + n_round + [str(len(rows))]) + " \\\\", "\\midrule"]
    table += [b + " \\\\" for b in body] + ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    return values, table


def main():
    with SHEET.open(encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    issues = problems(rows)
    if issues:
        coded = sum(1 for r in rows if all(r.get(c, "").strip() for c, _, _ in CODES))
        print(f"harm: {coded} of {len(rows)} rows fully coded; nothing written ({len(issues)} issue(s))")
        for i in issues[:10]:
            print("  " + i)
        return 1
    values, table = harm_values(rows)
    (PAPER / "tables").mkdir(exist_ok=True)
    (PAPER / "tables" / "harm.tex").write_text("\n".join(table), encoding="utf-8", newline="\n")
    lines = ["% Made by paper/make_harm_table.py from results/harm_coding.csv. Do not edit by hand."]
    lines += [f"\\defresult{{{k}}}{{{v}}}" for k, v in values.items()]
    (PAPER / "results_values_harm.tex").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("wrote paper/tables/harm.tex and paper/results_values_harm.tex")
    return 0


if __name__ == "__main__":
    sys.exit(main())
