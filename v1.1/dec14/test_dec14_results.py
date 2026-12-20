"""Tests for make_dec14_results.py on made-up scores (test fixtures only, never results).

    python v1.1/dec14/test_dec14_results.py
"""
import csv
import unittest
from pathlib import Path

import make_dec14_results as m
from make_dec14_kit import log_rows

HERE = Path(__file__).resolve().parent


def filled(score_of):
    """The kit's 68 rows, answered logged out, scored by score_of(row); court rows say 'vacated'."""
    rows = []
    for r in log_rows():
        r = {k: str(v) for k, v in r.items()}
        r.update(answer_text="x", sources_cited="", logged_in="no", score=score_of(r),
                 status_word="vacated" if r["group"] == "re-test court" else "")
        rows.append(r)
    return rows


def nov28(score_of):
    with (HERE.parent / "manual_log.csv").open(encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    return [dict(r, score=score_of(r)) for r in rows]


class Dec14Test(unittest.TestCase):
    def test_blank_kit_is_not_ready(self):
        with (HERE / "dec14_log.csv").open(encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        if any(r["answer_text"].strip() for r in rows):
            self.skipTest("the real log has answers now")
        self.assertEqual(len(m.problems(rows)), 68)

    def test_missing_status_word_and_login(self):
        rows = filled(lambda r: "current_rule")
        court = next(r for r in rows if r["group"] == "re-test court")
        court["status_word"] = ""
        rows[0]["logged_in"] = "yes"
        issues = m.problems(rows)
        self.assertEqual(len(issues), 2)

    def test_counts(self):
        # c118 wrong in every tool, everything else correct; leading prompt wrong in run 1 only
        score = lambda r: m.OLD if r["v1_id"] == "c118" or r["row_id"].endswith("leading-r1") else "current_rule"
        rows = filled(score)
        self.assertEqual(m.problems(rows), [])
        v, table = m.dec14_values(rows, nov28(lambda r: "current_rule"))
        self.assertEqual(v["dec14-vacated-wrong-of"], "4 of 32")
        self.assertEqual(v["dec14-vacated-qanywrong-kn"], "1/8")
        self.assertEqual(v["dec14-vacated-qmostwrong-kn"], "1/8")
        self.assertEqual(v["dec14-retest-wrong-of"], "4 of 36")
        self.assertEqual(v["dec14-retest-mixed-kn"], "4/12")
        self.assertEqual(v["dec14-court-vacated-kn"], "12/12")
        self.assertEqual(v["dec14-court-status-words"], "vacated 12")
        self.assertTrue(v["dec14-vs-nov28"].startswith("+12.5 points"))
        self.assertIn("\\label{tab:v11dec14}", table)

    def test_sits_count(self):
        # Study in the States counted in the wrong answers' logged sources only, as for Nov 28; a chip cut off
        # before the name ("Study in the...") is not counted
        rows = filled(lambda r: m.OLD if r["v1_id"] == "c118" else "current_rule")
        wrong = [r for r in rows if r["v1_id"] == "c118"]
        wrong[0]["sources_cited"] = "studyinthestates.dhs +2; purdue"
        wrong[1]["sources_cited"] = "Study in the States (.gov) +1"
        wrong[2]["sources_cited"] = "Govinfo +1; Study in the... +1"
        rows[-1]["sources_cited"] = "studyinthestates.dhs"  # a correct answer: not counted
        v, _ = m.dec14_values(rows, nov28(lambda r: "current_rule"))
        self.assertEqual(v["dec14-wrong-cite-sits-of"], "2 of the 4")

    def test_letters_and_words(self):
        # the log is scored with letters; the table shows words, not letters
        rows = filled(lambda r: "O" if r["v1_id"] == "c119" else "U" if r["row_id"].endswith("court-r1") else "C")
        self.assertEqual(len(m.problems(rows)), 68)  # letters are not read as scores until normalized
        rows = m.normalize(rows)
        self.assertEqual(m.problems(rows), [])
        v, table = m.dec14_values(rows, nov28(lambda r: "current_rule"))
        self.assertEqual(v["dec14-vacated-wrong-of"], "4 of 32")
        self.assertEqual(v["dec14-court-current-kn"], "8/12")
        self.assertEqual(v["dec14-court-wrong-kn"], "0/12")
        self.assertEqual(v["dec14-unclear-of"], "4 of 68")
        text = "\n".join(table)
        self.assertIn("old rule as current", text)
        self.assertIn("current rule", text)
        self.assertNotIn(" & W", text)

    def test_same_as_nov28_is_inconclusive(self):
        score = lambda r: m.OLD if r["v1_id"] == "c119" else "current_rule"
        v, _ = m.dec14_values(filled(score), nov28(score))
        self.assertTrue(v["dec14-vs-nov28"].startswith("+0.0 points"))
        self.assertEqual(v["dec14-vs-nov28-reading"], "inconclusive")


if __name__ == "__main__":
    unittest.main()
