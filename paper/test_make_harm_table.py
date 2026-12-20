"""Tests for make_harm_table.py on made-up codes (test fixtures only, never results).

    python paper/test_make_harm_table.py
"""
import unittest

import make_harm_table as h


def row(rnd, rid, item, h1="leave_early", h2="secondary", h3="none", h4="none"):
    return {"round": rnd, "row_id": rid, "item": item, "h1_action": h1, "h2_source": h2, "h3_court": h3,
            "h4_safeguard": h4}


class HarmTest(unittest.TestCase):
    def test_uncoded_and_unknown_values(self):
        rows = [row("nov28", "a", "c003", h1=""), row("night", "b", "neutral", h3="blocked")]
        issues = h.problems(rows)
        self.assertEqual(len(issues), 2)
        self.assertIn("not coded", issues[0])
        self.assertIn("not a codebook value", issues[1])

    def test_counts(self):
        rows = [row("nov28", "a", "c003"), row("nov28", "b", "c003", h4="dso"),
                row("night", "c", "neutral", h1="wrong_filing", h2="vacated_rule_text", h3="postponement_only")]
        self.assertEqual(h.problems(rows), [])
        v, table = h.harm_values(rows)
        self.assertEqual(v["harm-n"], "3")
        self.assertEqual(v["harm-h1-leaveearly-kn"], "2/3")
        self.assertEqual(v["harm-h2-vacatedruletext-kn"], "1/3")
        self.assertEqual(v["harm-h4-dso-kn"], "1/3")
        self.assertEqual(v["harm-h3-vacatur-kn"], "0/3")
        self.assertEqual(v["harm-h1-leaveearly-q"], "1")  # two answers, one question
        self.assertEqual(v["harm-questions"], "2")
        self.assertEqual((v["harm-n-nov28"], v["harm-n-night"]), ("2", "1"))
        self.assertIn("leave early & 2 & 0 & 2 (1) \\\\", table)
        self.assertNotIn("Dec 13 to 16 &", " ".join(table))  # no December rows: no December column
        self.assertEqual(v["harm-vacatur-sentence"], "No wrong answer mentioned the vacatur.")

    def test_vacatur_sentence(self):
        rows = [dict(row("dec14", "perplexity-07", "c119", h1="wrong_filing", h3="vacatur"), tool="perplexity",
                     date_asked="2026-12-13"), row("nov28", "b", "c003")]
        self.assertEqual(h.vacatur_sentence(rows),
                         "The one wrong answer that mentioned the vacatur (Perplexity, c119, December re-test, "
                         "December 13) would still lead a student to file Form I-539 with USCIS instead of asking "
                         "the DSO.")


if __name__ == "__main__":
    unittest.main()
