"""Make the appendix's prompt text and model settings table from the evaluation code.

    python paper/make_appendix.py

Reads only evals/visa_bench.py (SYSTEM_PROMPT, user_message), evals/corpus.py (format_passage,
through user_message), evals/models.py (MODELS), the local models' Modelfiles and
evals/run_main.py (MAIN_SET). Writes:

    paper/tables/prompts.tex   the system prompt and the user message of each condition, verbatim
    paper/tables/models.tex    model, provider, reasoning setting, sampling sent, max tokens

The user messages are made by calling user_message() itself, with angle-bracket placeholders in
place of a real question and passage, so the layout is exactly what the models saw. The
bm25_status example uses the proposed-rule tag, so its label line is one of the real labels.
"""

import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parent
ROOT = PAPER.parent
sys.path.insert(0, str(ROOT / "evals"))
import visa_bench  # noqa: E402
from models import MODELS  # noqa: E402
from run_main import MAIN_SET  # noqa: E402

ITEM = {"question": "<question>"}
PASSAGE = {"display_title": "<source name>", "locator": "<paragraph or page>", "date_shown": "<date shown>",
           "text": "<passage text>", "doc_kind": "placeholder", "tags": ["proposed_rule"]}
PROVIDER = {"ollama": "Ollama (local)", "openai-api/groq": "Groq (free plan)", "openai": "OpenAI API"}


def tex(s):
    special = {"\\": "\\textbackslash{}", "&": "\\&", "%": "\\%", "$": "\\$", "#": "\\#", "_": "\\_",
               "{": "\\{", "}": "\\}", "~": "\\textasciitilde{}", "^": "\\textasciicircum{}",
               "<": "\\textless{}", ">": "\\textgreater{}"}
    return "".join(special.get(ch, ch) for ch in s)


def verbatim_block(title, text):
    """A heading and the text in typewriter font; each line of the text is one line here."""
    lines = [tex(line) if line else "" for line in text.split("\n")]
    # "{}" stops a line that starts with "[" from being read as the option of the "\\" before it
    body = "\\\\\n".join(("{}" + line if line.startswith("[") else line) if line else "\\mbox{}" for line in lines)
    # A plain italic title line, not a run-in \paragraph: the run-in heading's italic reached the
    # typewriter text, which has no italic shape (LaTeX: "T1/zi4/m/it undefined"). \addvspace, not
    # \smallskip or \medskip: acmart adds a warning to every \vspace.
    return (f"\\par\\addvspace{{\\smallskipamount}}\\noindent\\textit{{{title}}}\\par\\nopagebreak\n"
            f"{{\\normalfont\\small\\ttfamily\\raggedright\\noindent\n{body}\\par}}\n")


def prompts():
    msgs = [("System prompt (all conditions)", visa_bench.SYSTEM_PROMPT),
            ("User message, closed\\_book", visa_bench.user_message(ITEM, [])),
            ("User message, bm25 and gold", visa_bench.user_message(ITEM, [PASSAGE])),
            ("User message, bm25\\_status", visa_bench.user_message(ITEM, [PASSAGE], labels=True))]
    note = ("% Made by paper/make_appendix.py from evals/visa_bench.py. Do not edit by hand.\n"
            "% Placeholders in angle brackets; bm25 shows five passages, numbered [1] to [5].\n")
    return note + "\n".join(verbatim_block(t, m) for t, m in msgs)


def provider(model):
    parts = model.split("/")
    return PROVIDER["/".join(parts[:2]) if parts[0] == "openai-api" else parts[0]]


def reasoning(config):
    effort = config.get("reasoning_effort") or (config.get("extra_body") or {}).get("reasoning_effort")
    return "none (thinking off)" if effort == "none" else str(effort)


def sampling(key, model, config):
    """LaTeX for the sampling column; each "name value" pair is kept on one line (\\mbox), so a
    name like presence_penalty never breaks across lines."""
    def pairs(items):
        return ", ".join(f"\\mbox{{{tex(str(k))} {tex(str(v))}}}" for k, v in items)
    if model.startswith("ollama/"):
        modelfile = ROOT / "evals" / f"Modelfile.{key}"
        params = [line.split()[1:3] for line in modelfile.read_text(encoding="utf-8").splitlines()
                  if line.startswith("PARAMETER ") and line.split()[1] != "num_ctx"]
        return pairs(params) + " (Modelfile)"
    sent = [(k, config[k]) for k in ("temperature", "top_p", "top_k", "presence_penalty") if k in config]
    return pairs(sent) if sent else "none"


def models_table():
    rows = []
    for key in MAIN_SET:
        m = MODELS[key]
        cfg = m["config"]
        rows.append(" & ".join([tex(key), tex(provider(m["model"])), tex(reasoning(cfg)),
                                # ragged right, so the wrapped sampling cell is not justified with stretched gaps
                                "\\raggedright " + sampling(key, m["model"], cfg), tex(f"{cfg['max_tokens']:,}")]) + " \\\\")
    return "\n".join([
        "% Made by paper/make_appendix.py from evals/models.py and the Modelfiles. Do not edit by hand.",
        "\\begin{table*}[t]", "\\centering", "\\small",
        "\\caption{Model settings in the main run. Sampling: the values sent with each request, or set in the "
        "local model's Ollama Modelfile; ``none'' means the provider's defaults.}",
        "\\label{tab:models}",
        "\\begin{tabular}{lllp{0.38\\textwidth}r}", "\\toprule",
        "Model & Provider & Reasoning & Sampling & Max tokens \\\\", "\\midrule",
        *rows, "\\bottomrule", "\\end{tabular}", "\\end{table*}", ""])


def main():
    out = PAPER / "tables"
    (out / "prompts.tex").write_text(prompts(), encoding="utf-8", newline="\n")
    (out / "models.tex").write_text(models_table(), encoding="utf-8", newline="\n")
    print(f"wrote {out / 'prompts.tex'}\nwrote {out / 'models.tex'}")


if __name__ == "__main__":
    main()
