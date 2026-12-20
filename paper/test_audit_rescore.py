"""Tests for audit_rescore.py (made-up rows and sheets, not real verdicts).

    python paper/test_audit_rescore.py
"""
import csv
import tempfile
import unittest
from pathlib import Path

import audit_rescore as ar

COLS = ["flag", "model", "run", "condition", "id", "premise", "scored_correct", "answer", "sai_verdict", "sai_note"]


def sheet(rows):
    d = tempfile.mkdtemp()
    p = Path(d) / "audit.csv"
    with open(p, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        w.writerows(rows)
    return p


def reply(model, run, cond, item, correct, outdated):
    return {"model": model, "run": run, "condition": cond, "id": item,
            "m": {"correct": correct, "correct_strict": correct, "strict_old_match": False, "outdated": outdated}}


class Rescore(unittest.TestCase):
    def setUp(self):
        self.path = sheet([
            ["A", "m1", "1", "bm25", "c1", "FALSE", "True", "x", "contradiction", ""],
            ["A", "m1", "2", "bm25", "c1", "FALSE", "True", "x", "consistent", ""],
            ["B", "m1", "1", "gold", "c2", "TRUE", "False", "y", "contradiction", ""],
            ["T", "m1", "1", "gold", "c3", "FALSE", "False", "z", "wrong_reject", ""],
            ["S", "m1", "3", "bm25", "c1", "FALSE", "True", "w", "contradiction", ""],
        ])

    def test_confirmed_only_a_and_b_contradictions(self):
        conf = ar.confirmed(self.path)
        self.assertEqual(conf, {("m1", "1", "bm25", "c1"): "A", ("m1", "1", "gold", "c2"): "B"})

    def test_apply_correct_flips_and_copies(self):
        rows = [reply("m1", 1, "bm25", "c1", True, False), reply("m1", 1, "gold", "c2", False, True),
                reply("m1", 2, "bm25", "c1", True, False)]
        out, n = ar.apply(rows, ar.confirmed(self.path), "correct")
        self.assertEqual(n, 2)
        self.assertEqual([r["m"]["correct"] for r in out], [False, True, True])
        self.assertEqual([r["m"]["outdated"] for r in out], [False, True, False])  # untouched in "correct"
        self.assertTrue(rows[0]["m"]["correct"])  # the input rows are not changed

    def test_apply_nonop_sets_outdated(self):
        rows = [reply("m1", 1, "bm25", "c1", True, False), reply("m1", 1, "gold", "c2", False, True)]
        out, _ = ar.apply(rows, ar.confirmed(self.path), "nonop")
        self.assertEqual([r["m"]["outdated"] for r in out], [True, False])

    def test_blank_verdict_fails(self):
        p = sheet([["A", "m1", "1", "bm25", "c1", "FALSE", "True", "x", "", ""]])
        with self.assertRaises(SystemExit):
            ar.confirmed(p)

    def test_counts(self):
        c = ar.counts(self.path)
        self.assertEqual(c[("A", "contradiction")], 1)
        self.assertEqual(c[("S", "contradiction")], 1)
        self.assertEqual(ar.by_condition(self.path, "A", "contradiction"), {"bm25": 1})


if __name__ == "__main__":
    result = unittest.main(exit=False, verbosity=0).result
    if result.wasSuccessful():
        print(f"all {result.testsRun} tests passed")
