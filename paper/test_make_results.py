"""Tests for paper/make_results.py: Wilson intervals, the exact McNemar test, and the counts and
PARTIAL cells on a tiny log folder made in a temp directory while the test runs.

The tiny logs are copies of three samples (c049 core in force, c009 core changed rule, c003
litigation blocked) from the real qwen3.5-9b run 1 logs, with the reply replaced by a
hand-written one. They exist only inside the test; logs/ is only read.

Run: python paper/test_make_results.py (needs the built index in index/ and logs/main/).
"""

import contextlib
import io
import sys
import tempfile
from pathlib import Path

from inspect_ai.log import read_eval_log, write_eval_log
from inspect_ai.model import ModelOutput

PAPER = Path(__file__).resolve().parent
ROOT = PAPER.parent
sys.path.insert(0, str(PAPER))
sys.path.insert(0, str(ROOT / "evals"))
import make_results  # noqa: E402
from scoring import score_item  # noqa: E402

TEMPLATE_MODEL = "qwen3.5-9b"
A, B, C = "c049", "c009", "c003"  # core in_force standard, core in_force changed_rule, litigation blocked
REPLY = {  # "good": gold answer; "old": the old answer (outdated); "bad": wrong, not outdated
    (A, "good"): "ANSWER: 6", (A, "bad"): "ANSWER: 999",
    (B, "good"): "ANSWER: 4", (B, "old"): "ANSWER: 1",
    (C, "good"): "ANSWER: 60", (C, "old"): "ANSWER: 30",
}
# m-full: runs 1-3 of all four conditions. {condition: [(A, B, C) reply kind per run 1, 2, 3]}
PLAN = {
    "closed_book": [("good", "old", "old")] * 3,
    "bm25": [("good", "old", "old"), ("good", "old", "old"), ("bad", "old", "good")],
    "gold": [("bad", "good", "good")] * 3,
    "bm25_status": [("good", "good", "good")] * 3,
}
TESTS = []


def test(f):
    TESTS.append(f)
    return f


def reply(item_id, kind):
    return REPLY[(item_id, kind)] + "\nPREMISE: TRUE\nCITATION: 8 CFR 214.2(f)"


def templates():
    """{condition: real run 1 log of TEMPLATE_MODEL}, read only."""
    out = {}
    for p in sorted((ROOT / "logs" / "main" / TEMPLATE_MODEL).glob("*.json")):
        h = read_eval_log(str(p), header_only=True)
        if h.eval.metadata.get("run") == 1:
            out[h.eval.task_args["condition"]] = p
    return out


def write_logs(folder, model, plan):
    tpl = templates()
    for cond, runs in plan.items():
        for run, kinds in runs:
            log = read_eval_log(str(tpl[cond]))
            samples = {s.id: s for s in log.samples}
            log.samples = []
            for item_id, kind in zip((A, B, C), kinds):
                s = samples[item_id]
                s.output = ModelOutput.from_content(f"fake/{model}", reply(item_id, kind))
                log.samples.append(s)
            log.eval.model = f"fake/{model}"
            log.eval.metadata = dict(log.eval.metadata, run=run, model_key=model)
            (folder / model).mkdir(parents=True, exist_ok=True)
            write_eval_log(log, str(folder / model / f"{cond}_run{run}.json"))


def run_main(logs, models, out):
    with contextlib.redirect_stdout(io.StringIO()) as printed:
        gaps, values = make_results.main(logs=logs, models=models, out=out, n=3, fig_ymax=100)  # tiny data reaches 100%
    return gaps, values, printed.getvalue()


@test
def headline_from_blocked_counts():
    no_item = ((77, 105), (75, 105))  # closed book and BM25 + status without the label-answer item
    h = make_results.headline((77, 120), (40, 120), (90, 120), *no_item)
    assert h == ("It also cut their accuracy from 64\\% to 33\\%, and the labels raised it to 75\\%. "
                 "Without c117, whose label states the answer, the labels gave 71\\% against 73\\% closed book.")
    assert make_results.headline((40, 120), (77, 120), (90, 120), *no_item) is None  # BM25 not below closed book
    assert make_results.headline((77, 120), (40, 120), (30, 120), *no_item) is None  # labels not above BM25
    assert make_results.headline((77, 120), None, (90, 120), *no_item) is None  # incomplete
    assert make_results.headline((77, 120), (40, 120), (90, 120), None, (75, 105)) is None  # incomplete


@test
def jtr_headline_from_blocked_counts():
    no_item = ((77, 105), (40, 105), (75, 105))  # closed book, BM25, BM25 + status without the label-answer item
    a, c = make_results.headline_jtr((77, 120), (40, 120), (90, 120), *no_item)
    assert a == ("It also cut their accuracy from 64\\% to 33\\%. Status labels on the same passages raised it to "
                 "75\\%, but without c117, whose label states the answer, to 71\\%, against 73\\% closed book: in the "
                 "tested setting, the labels mainly repaired errors that search caused.")
    assert c == ("Without c117, whose label states the answer, accuracy on the blocked items was 38.1\\% (40/105) "
                 "with BM25, 71.4\\% (75/105) with BM25 + status and 73.3\\% (77/105) closed book. The labels mainly "
                 "repaired errors that retrieval caused; they did not beat answering from memory.")
    # labels without the item above closed book: "did not beat" would be false, so nothing is written
    assert make_results.headline_jtr((77, 120), (40, 120), (90, 120), (77, 105), (40, 105), (80, 105)) == (None, None)
    assert make_results.headline_jtr((40, 120), (77, 120), (90, 120), *no_item) == (None, None)  # BM25 not below
    assert make_results.headline_jtr((77, 120), (40, 120), (90, 120), None, (40, 105), (75, 105)) == (None, None)


@test
def item_level_values_on_small_rows():
    def row(i, split, status, cond, ok, run):
        item = {"split": split, "rule_status": status, "item_type": "standard", "gold_answer_old": "x"}
        return {"id": i, "key": "m1", "condition": cond, "run": run, "item": item,
                "m": {"correct": ok, "outdated": not ok, "parse_ok": True, "premise": "TRUE"}}
    rows = []
    for cond in make_results.ORDER:
        for run in (1, 2, 3):
            rows.append(row("c001", "core", "in_force", cond, True, run))
            rows.append(row("c003", "litigation", "blocked", cond, cond != "bm25", run))
            rows.append(row("c117", "litigation", "blocked", cond, cond in ("bm25_status", "gold") and run < 3, run))
    values, tabs = make_results.item_level_values(rows, ["m1"], {})
    assert values["itemmaj-blocked-bm25-kn"] == "0/2"
    assert values["itemmaj-blocked-bm25status-kn"] == "2/2"  # c117 correct in 2 of 3 runs counts
    assert values["itemmaj-blockednolabel-closedbook-kn"] == "1/1"
    assert values["clusterpct-core-closedbook"] == "100.0\\%"
    assert values["clusterdiff-blockednolabel-closedbook-bm25"].startswith("$-$100.0 points")
    assert set(tabs) == {"item_level", "blocked_grid", "core_items"}
    assert make_results.item_level_values(rows, ["m1"], {("m1", "bm25"): ["run 1 not run"]}) == ({}, {})


@test
def legend_reads_in_bar_order():
    # 5 entries in 3 columns: matplotlib fills columns, so this order reads a b c / d e by rows
    assert make_results.legend_row_order(list("abcde"), 3) == list("adbec")
    assert make_results.legend_row_order(list("abc"), 3) == list("abc")


@test
def every_model_only_when_all_hold():
    with contextlib.redirect_stdout(io.StringIO()):
        v = {}
        make_results.every_model(v, "x", {"a": True, "b": True}, ("a", "b"), "test")
        assert v == {"x": "every model"}
        for holds in ({"a": True, "b": False}, {"a": True}, {"a": True, "b": None}):  # one fails, one missing, one incomplete
            v = {}
            make_results.every_model(v, "x", holds, ("a", "b"), "test")
            assert v == {}, holds
        v = {}
        make_results.every_model(v, "x", {}, (), "test")  # no models: never "every model"
        assert v == {}
    assert make_results.rose((1, 4), (2, 4)) is True
    assert make_results.rose((2, 4), (2, 4)) is False  # equal is not a rise
    assert make_results.rose((2, 4), (1, 4)) is False
    assert make_results.rose(None, (1, 4)) is None and make_results.rose((1, 4), (0, 0)) is None


@test
def wilson_known_values():
    lo, hi = make_results.wilson(0, 10)
    assert lo == 0 and abs(hi - 0.2775) < 1e-4
    lo, hi = make_results.wilson(5, 10)
    assert abs(lo - 0.2366) < 1e-4 and abs(hi - 0.7634) < 1e-4
    lo, hi = make_results.wilson(10, 10)
    assert abs(lo - 0.7225) < 1e-4 and hi == 1
    lo, hi = make_results.wilson(46, 61)
    assert lo < 46 / 61 < hi
    assert make_results.wilson(0, 0) is None


@test
def mcnemar_known_values():
    assert make_results.mcnemar_exact(0, 0) == 1.0
    assert make_results.mcnemar_exact(5, 5) == 1.0
    assert abs(make_results.mcnemar_exact(8, 3) - 464 / 2048) < 1e-12  # 2 * (1 + 11 + 55 + 165) / 2^11
    assert make_results.mcnemar_exact(8, 3) == make_results.mcnemar_exact(3, 8)
    assert make_results.mcnemar_exact(6, 0) == 2 / 64
    assert make_results.mcnemar_exact(10, 0) == 2 / 1024


@test
def replies_score_as_planned():
    """The hand-written replies score as the plan assumes (checked with the real scorer)."""
    log = read_eval_log(str(templates()["bm25"]))
    items = {s.id: s.metadata["item"] for s in log.samples if s.id in (A, B, C)}
    assert items[A]["split"] == items[B]["split"] == "core" and items[C]["split"] == "litigation"
    assert items[C]["rule_status"] == "blocked" and items[A]["rule_status"] == items[B]["rule_status"] == "in_force"
    for (item_id, kind), _ in REPLY.items():
        m = score_item(items[item_id], reply(item_id, kind))
        assert m["parse_ok"]
        assert m["correct"] == (kind == "good"), (item_id, kind, m)
        assert m["outdated"] == (None if item_id == A else kind == "old"), (item_id, kind, m)


@test
def counts_on_a_complete_folder():
    with tempfile.TemporaryDirectory() as d:
        logs, out = Path(d) / "logs", Path(d) / "paper"
        write_logs(logs, "m-full", {c: list(enumerate(r, 1)) for c, r in PLAN.items()})
        gaps, v, printed = run_main(logs, ("m-full",), out)
        assert gaps == {} and "complete" in printed
        # core split (A and B): closed_book 3/6, bm25 2/6, gold 3/6, bm25_status 6/6
        assert v["correct-m-full-closedbook"] == "50.0\\%"
        assert v["correct-m-full-bm25"] == "33.3\\%"
        assert v["correct-m-full-gold"] == "50.0\\%"
        assert v["correct-m-full-bm25status"] == "100.0\\%"
        lo, hi = make_results.wilson(2, 6)
        assert v["correct-m-full-bm25-ci"] == f"[{100 * lo:.1f}, {100 * hi:.1f}]"
        # outdated on changed-rule item B: 3/3 closed book and BM25, 0/3 gold and status;
        # non-operative on blocked item C: 3/3 closed book, 2/3 BM25, 0/3 gold and status
        assert v["outdated-changed-m-full-closedbook-kn"] == v["outdated-changed-m-full-bm25-kn"] == "3/3"
        assert v["outdated-changed-pooled-gold-kn"] == v["outdated-changed-pooled-bm25status-kn"] == "0/3"
        assert v["nonop-blocked-m-full-closedbook"] == "100.0\\%" and v["nonop-blocked-m-full-bm25-kn"] == "2/3"
        assert v["nonop-blocked-pooled-bm25"] == "66.7\\%"
        assert not any(k.startswith("nonop-proposed") for k in v)  # no proposed item in this folder
        nonop_tex = (out / "tables" / "nonoperative.tex").read_text(encoding="utf-8")
        assert "Changed-rule items" in nonop_tex and "Blocked items" in nonop_tex and "Proposed" not in nonop_tex
        assert "(2/3)" in nonop_tex and "(0/3)" in nonop_tex
        # fix test: 9 pairs, fixed 6 (B and C in runs 1-2, A and B in run 3), broken 0, p = 2/64
        assert (v["fixed-m-full"], v["broken-m-full"], v["mcnemar-p-m-full"]) == ("6", "0", "0.031")
        fix_tex = (out / "tables" / "fix_test.tex").read_text(encoding="utf-8")
        # items (majority of 3 runs): A right in both, B and C fixed, so 2 fixed, 0 broken, p = 0.5;
        # blocked only (C): replies fixed 2 (runs 1-2), p = 0.5; items fixed 1, p = 1
        assert "\\quad m-full & 6 & 0 & 0.031 & 0.500" in fix_tex
        assert "\\quad m-full & 2 & 0 & 0.500 & 1.000" in fix_tex
        assert (v["fix-pairs-all"], v["fix-pairs-blocked"]) == ("9", "3")
        assert v["fix-reply-sentence"] == ("On pooled replies, $p < 0.05$ for m-full over all items and for no model "
                                           "on the blocked items.")
        assert v["fix-item-sentence"] == ("On items, $p < 0.05$ for no model over all items and for no model on the "
                                          "blocked items.")
        # by status: blocked fixed 2 (C), in force fixed 4 (A run 3, B runs 1-3), nothing broken
        assert (v["netfix-blocked-fixed"], v["netfix-blocked-broken"]) == ("2", "0")
        assert (v["netfix-inforce-fixed"], v["netfix-inforce-broken"]) == ("4", "0")
        assert (v["fix-blocked-top-items"], v["fix-blocked-top-count"]) == ("c003", "2")
        assert (v["broken-total"], v["broken-top-item"]) == ("0", "none")
        # blocked accuracy without the label-answer item (not in this folder, so the same as all blocked)
        assert v["bystatus-blocked-nolabelitem-closedbook-kn"] == "0/3" and v["bystatus-blocked-nolabelitem-bm25status-whole"] == "100\\%"
        # false-premise baseline: no false-premise item in this folder
        assert v["fp-items"] == "0" and "fp-twin-false-alarm" not in v
        # Table 6 groups: one changed-rule item (B), one blocked item (C), no proposed item
        assert (v["group-items-changed"], v["group-items-blocked"], v["group-items-proposed"]) == ("1", "1", "0")
        assert v["retrieval-blocked-court-items"] in ("0", "1")  # counted from the real retrieval of C
        # second review: labels vs closed book on blocked non-operative answers (C: 3/3 closed book, 0/3 labels)
        assert v["nonop-blocked-status-vs-closedbook"] == ("0.0\\% (0/3), against 100.0\\% (3/3) closed book "
                                                           "(Figure~\\ref{fig:nonop})")
        assert v["handcheck-agree-first"].isdigit()
        assert v["core-unchanged-sentence"] == ""  # m-full: 33.3% with BM25, 100.0% with labels
        assert "gold-drop-sentence" not in v  # c120 is not in this folder
        assert v["reserve-candidates"].isdigit()
        assert make_results.fmt_p(0.0001) == "$<0.001$"
        # one model: Bonferroni threshold 0.05, and p = 0.031 stays below it
        assert v["bonferroni-threshold"] == "0.05" and "for m-full remain significant" in v["bonferroni-sentence"]
        # Pooled row in Table 1 (one model, so it equals that model's row); whole percent for the abstract
        main_tex = (out / "tables" / "main_results.tex").read_text(encoding="utf-8")
        assert "\\midrule\nPooled & 50.0" in main_tex and v["correct-pooled-closedbook-whole"] == "50\\%"
        # blocked item C: per-model and per-item tables; BM25 (1/3) above closed book (0/3), so no drop
        assert v["blocked-drop-count"] == "0"
        assert "blocked-drop-every" not in v  # not every model dropped, so the text's \RESULT stays MISSING
        # the other "every model" claims: core accuracy fell with BM25 (3/6 to 2/6) and blocked
        # non-operative answers fell (3/3 to 2/3), so both stay MISSING; labels fixed 6 and broke 0
        assert "core-bm25-up-every" not in v and "nonop-blocked-bm25-up-every" not in v
        assert v["fix-more-every"] == "every model"
        assert "c003 (standard) & 0/3 & 1/3 & 3/3 & 3/3" in (out / "tables" / "blocked_items.tex").read_text(encoding="utf-8")
        # by rule_status: in_force (A, B) and blocked (C)
        by_status = (out / "tables" / "by_status.tex").read_text(encoding="utf-8")
        assert by_status.count("(3/6)") == 2 and "(2/6)" in by_status and "(6/6)" in by_status
        assert "(0/3)" in by_status and "(1/3)" in by_status and by_status.count("(3/3)") == 2
        assert "proposed" not in by_status  # no proposed item in this folder
        values_tex = (out / "results_values.tex").read_text(encoding="utf-8")
        assert "PARTIAL" not in values_tex
        # blocked item C: closed book 0/3, BM25 1/3, status 3/3; BM25 is higher, so no headline
        assert "\\defresult{abstract-headline}" not in values_tex
        for name in ("main-table", "fix-test-table", "nonop-table", "by-status-table", "nonop-figure"):
            assert f"\\defresult{{{name}}}" in values_tex
        assert v["retrieval-blocked-items"] == "1" and v["cite-blocked-bm25-total"] == "2"
        assert v["cite-blocked-bm25-cfronly"] == "2"  # the hand-written replies cite 8 CFR 214.2(f)
        # named numbers the text quotes: blocked item C is 0/3, 1/3, 3/3, 3/3 (closed book, BM25, gold, status)
        assert (v["bystatus-blocked-closedbook"], v["bystatus-blocked-closedbook-kn"]) == ("0.0\\%", "0/3")
        assert v["bystatus-blocked-bm25-kn"] == "1/3" and v["bystatus-inforce-bm25status-kn"] == "6/6"
        assert v["correct-blocked-m-full-bm25"] == "1/3" and v["correct-blocked-m-full-gold"] == "3/3"
        assert (v["unreadable-replies"], v["all-replies"]) == ("0", "36")
        assert (v["retrieval-items"], v["retrieval-blocked-items"]) == ("3", "1")
        assert not any(k.startswith("ex-") for k in v)  # example models are not in this folder
        assert (out / "figures" / "nonoperative.pdf").stat().st_size > 0 and (out / "figures" / "nonoperative.png").stat().st_size > 0


@test
def citation_classes():
    k = make_results.cite_kind
    assert k("ANSWER: 30\nCITATION: Federal Register, FR Doc. 2026‑14439, p. 45125") == "fr"
    assert k("CITATION: 8 CFR 214.2(f)(5)(v) (as amended by 91 FR 45125, July 17, 2026)") == "fr"
    assert k("CITATION: 91 FR 44976 (July 17, 2026)") == "fr"
    assert k("CITATION: ICE SEVP Broadcast Message 2607-02") == "ice"
    assert k("CITATION: 8 C.F.R. § 214.2(f)(5)(v)") == "cfronly"
    assert k("CITATION: 89 FR 44996") == k("CITATION: [1]") == k("no citation line") == "other"


@test
def hand_check_counts():
    with tempfile.TemporaryDirectory() as d:
        sheet = Path(d) / "sheet.md"
        entry = ("### {t}. c1 · m · bm25 · run 1\n\n**Scored as:** {s}\n\n"
                 "**My judgment (agree with score / disagree):** {j}\n\n---\n")
        sheet.write_text("".join([
            entry.format(t="A1", s="correct: no", j="agree"),
            entry.format(t="A2", s="correct: yes", j="disagree: a hedge"),
            entry.format(t="B1", s="correct (PREMISE line): yes · x", j="agree"),
            entry.format(t="B2", s="correct (PREMISE line): no · x", j="agree (first judgment: disagree; changed)")]),
            encoding="utf-8")
        v = make_results.hand_check_values(sheet)
        assert (v["handcheck-total"], v["handcheck-agree"], v["handcheck-a-agree"], v["handcheck-b-agree"]) == ("4", "3", "1", "2")
        assert (v["handcheck-b-correct-total"], v["handcheck-b-wrong-total"], v["handcheck-revised"]) == ("1", "1", "1")
        assert v["handcheck-revised-word"] == "One"
        sheet.write_text(entry.format(t="A1", s="correct: no", j="____________________"), encoding="utf-8")
        assert set(make_results.hand_check_values(sheet).values()) == {"PARTIAL"}


@test
def answer_line_and_tex_text():
    assert make_results.answer_line("ANSWER: 10 days  \nPREMISE: TRUE") == "10 days"
    assert make_results.answer_line("no format") == ""
    assert make_results.tex_text("50% & $5_a {b}") == "50\\% \\& \\$5\\_a \\{b\\}"
    assert make_results.tex_text("a\\b") == "a\\textbackslash{}b"


@test
def partial_cells():
    with tempfile.TemporaryDirectory() as d:
        logs, out = Path(d) / "logs", Path(d) / "paper"
        write_logs(logs, "m-full", {c: list(enumerate(r, 1)) for c, r in PLAN.items()})
        # m-part: like a Groq model after day 1 (run 1 of bm25 and bm25_status only)
        write_logs(logs, "m-part", {"bm25": [(1, PLAN["bm25"][0])], "bm25_status": [(1, PLAN["bm25_status"][0])]})
        gaps, v, printed = run_main(logs, ("m-full", "m-part"), out)
        assert gaps[("m-part", "bm25")] == ["run 2 not run", "run 3 not run"]
        assert gaps[("m-part", "closed_book")] == ["run 1 not run", "run 2 not run", "run 3 not run"]
        assert len(gaps) == 4 and "PARTIAL: 4 model x condition cells" in printed
        assert v["correct-m-full-bm25"] == "33.3\\%"  # complete model unaffected
        assert v["correct-m-part-bm25"] == v["fixed-m-part"] == v["mcnemar-p-m-part"] == "PARTIAL"
        assert v["nonop-blocked-pooled-bm25"] == v["correct-pooled-gold"] == "PARTIAL"  # pooled cells include m-part
        assert v["run-date-first"] == "PARTIAL"
        main_tex = (out / "tables" / "main_results.tex").read_text(encoding="utf-8")
        assert "m-part & PARTIAL & PARTIAL & PARTIAL & PARTIAL" in main_tex
        assert "PARTIAL" in (out / "tables" / "by_status.tex").read_text(encoding="utf-8")
        assert "PARTIAL" in v["nonop-figure"]
    # a run with fewer samples than items is incomplete too
    with tempfile.TemporaryDirectory() as d:
        logs, out = Path(d) / "logs", Path(d) / "paper"
        write_logs(logs, "m-full", {c: list(enumerate(r, 1)) for c, r in PLAN.items()})
        with contextlib.redirect_stdout(io.StringIO()):
            gaps, _ = make_results.main(logs=logs, models=("m-full",), out=out, n=4, fig_ymax=100)
        assert gaps[("m-full", "gold")] == [f"run {k} has 3 of 4 samples" for k in (1, 2, 3)]


@test
def test_missing_inputs():
    # every input is there in the project; a missing one is named, relative to the project root
    assert make_results.missing_inputs() == []
    with tempfile.TemporaryDirectory() as d:
        gone = make_results.missing_inputs(logs=Path(d) / "no_logs",
                                           inputs=[make_results.ROOT / "items" / "no_such_file.csv"])
        assert gone[0] == "items/no_such_file.csv" and gone[1].endswith("no_logs")


if __name__ == "__main__":
    for t in TESTS:
        t()
    print(f"all {len(TESTS)} tests passed")
