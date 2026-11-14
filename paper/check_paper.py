"""Check the paper sources for anything unfinished.

Fails (exit 1) if any of these remain:
- a \\RESULT{name} with no \\defresult{name}{...} in paper/results_values.tex
  (it would print a red MISSING box);
- the words MISSING, TODO or PARTIAL (a result from incomplete runs, written by
  paper/make_results.py), or "??", anywhere in paper/*.tex, paper/tables/*.tex or
  paper/*.bib, comments included (arXiv publishes the source). A line ending in
  "% check_paper: allow" is skipped (the \\RESULT definition itself);
- a \\cite key that is not in paper/refs.bib;
- undefined references or citations in paper/main.log, if a compile log exists.

Usage: python paper/check_paper.py
"""
import re
import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parent
ALLOW = "% check_paper: allow"
BAD = re.compile(r"MISSING|TODO|PARTIAL|\?\?")


def strip_comment(line):
    """Drop a LaTeX comment (an unescaped %) from one line."""
    return re.split(r"(?<!\\)%", line, maxsplit=1)[0]


def main():
    problems = []
    tex_files = sorted(PAPER.glob("*.tex")) + sorted(PAPER.glob("tables/*.tex"))
    sources = tex_files + sorted(PAPER.glob("*.bib"))

    for path in sources:
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.rstrip().endswith(ALLOW):
                continue
            m = BAD.search(line)
            if m:
                problems.append(f"{path.relative_to(PAPER).as_posix()}:{n}: '{m.group(0)}' remains: {line.strip()[:160]}")

    values_file = PAPER / "results_values.tex"
    defined = set()
    if values_file.exists():
        defined = set(re.findall(r"\\defresult\{([^}]*)\}", values_file.read_text(encoding="utf-8")))

    bib = PAPER / "refs.bib"
    bib_keys = set()
    if bib.exists():
        bib_keys = set(re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", bib.read_text(encoding="utf-8")))

    for path in tex_files:
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            code = strip_comment(line)
            for name in re.findall(r"\\RESULT\{([^}]*)\}", code):
                if name != "#1" and name not in defined:
                    problems.append(f"{path.name}:{n}: MISSING result '{name}' (no \\defresult in results_values.tex)")
            for group in re.findall(r"\\(?:no)?cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}", code):
                for key in (k.strip() for k in group.split(",")):
                    if key and key != "*" and key not in bib_keys:
                        problems.append(f"{path.name}:{n}: citation key '{key}' not in refs.bib")

    log = PAPER / "main.log"
    if log.exists():
        text = log.read_text(encoding="utf-8", errors="replace")
        for pat in (r"Citation `[^']*' .*undefined", r"Reference `[^']*' .*undefined",
                    r"There were undefined (?:references|citations)"):
            for m in re.findall(pat, text):
                problems.append(f"main.log: {m}")

    if problems:
        print(f"check_paper: {len(problems)} problem(s)")
        for p in problems:
            print("  " + p)
        return 1
    print("check_paper: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
