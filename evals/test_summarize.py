"""Tests for evals/summarize.py helpers. Run: python evals/test_summarize.py.

Builds rows in memory; reads no logs and calls no model.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from summarize import FP_SAMPLE_SEED, false_premise_table, fix_test, fp_sample, select_logs  # noqa: E402

TESTS = []


def test(f):
    TESTS.append(f)
    return f


def row(iid, cond, correct, run=None, item_type="standard", strict=None, model="m", strict_old_match=None):
    m = {"correct": correct, "correct_strict": correct if strict is None else strict, "outdated": None,
         "passage_tags": [], "strict_old_match": strict_old_match}
    return {"id": iid, "condition": cond, "run": run, "model": model, "m": m, "item": {"item_type": item_type}}


@test
def fix_test_has_no_run_none():
    rows = [row("c1", "bm25", False), row("c1", "bm25_status", True), row("c2", "bm25", True), row("c2", "bm25_status", False)]
    text = "\n".join(fix_test(rows))
    assert "run None" not in text and "Fixed: c1. Broken: c2." in text, text
    rows = [row("c1", "bm25", False, run=2), row("c1", "bm25_status", True, run=2)]
    assert "Fixed: c1 (run 2)." in "\n".join(fix_test(rows))


@test
def fp_sample_fixed_seed_and_only_false_premise():
    rows = [row(f"c{i}", c, True, run=r, item_type="false_premise") for i in range(12) for c in ("bm25", "gold") for r in (1, 2, 3)]
    rows += [row(f"s{i}", "bm25", True, run=1) for i in range(30)]  # not false premise: never sampled
    a = fp_sample(rows)
    b = fp_sample(list(reversed(rows)))  # input order does not matter
    assert len(a) == 40 and all(r["item"]["item_type"] == "false_premise" for r in a)
    assert [(r["id"], r["run"], r["condition"]) for r in a] == [(r["id"], r["run"], r["condition"]) for r in b]
    assert FP_SAMPLE_SEED == 20261101
    assert len(fp_sample(rows[:10])) == 10  # fewer than 40: all of them


@test
def false_premise_table_shows_both_scores():
    rows = [row("c1", "bm25", True, item_type="false_premise", strict=False, strict_old_match=True),
            row("c2", "bm25", True, item_type="false_premise"), row("c3", "bm25", True)]
    text = "\n".join(false_premise_table(rows))
    assert "| bm25 | 2 | 2/2 (100%) | 1/2 (50%) | 1 of 2 |" in text, text
    assert false_premise_table([row("c3", "bm25", True)]) == []


@test
def only_finished_logs_and_no_duplicates():
    entries = [("a.json", "success", "m", 1, "bm25"), ("b.json", "started", "m", 2, "bm25"),
               ("c.json", "success", "m", 2, "bm25"), ("d.json", "cancelled", "m", 2, "gold")]
    kept, skipped = select_logs(entries)
    assert kept == ["a.json", "c.json"] and skipped == [("b.json", "started"), ("d.json", "cancelled")]
    try:
        select_logs(entries + [("e.json", "success", "m", 2, "bm25")])  # a second finished log for run 2 bm25
    except SystemExit as e:
        assert "two finished logs" in str(e) and "c.json" in str(e) and "e.json" in str(e)
    else:
        raise AssertionError("duplicate finished logs were accepted")
    assert select_logs(entries + [("f.json", "success", "other", 2, "bm25")])[0][-1] == "f.json"  # other model: fine


if __name__ == "__main__":
    for t in TESTS:
        t()
    print(f"all {len(TESTS)} tests passed")
