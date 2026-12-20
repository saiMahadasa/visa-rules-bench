"""Tests for check_paper.py's reference rule (made-up tables, not real checks).

    python paper/test_check_paper.py
"""
import unittest

import check_paper as cp

TABLE = """# Reference check

| key | status | checked on | venue used |
|---|---|---|---|
| old2020 | VERIFIED | https://example.org | journal |

## Sai's checks for the JTR version

| key | checked by | date | what was checked |
|---|---|---|---|
| good2024 | Sai | 2026-12-20 | PDF: authors, title, venue, year, claim |
| early2024 | Sai | 2026-12-05 | too early |
| claude2024 | Claude | 2026-12-20 | not Sai |
| nodate2024 | Sai | Dec 20 | not a date |

## Later section

| late2024 | Sai | 2026-12-20 | outside the table |
"""


class RefRuleTest(unittest.TestCase):
    def test_sai_checked(self):
        self.assertEqual(cp.sai_checked(TABLE), {"good2024"})

    def test_no_table(self):
        self.assertEqual(cp.sai_checked("# Reference check\n"), set())

    def test_cited_keys(self):
        tex = "a~\\citep{good2024,early2024} b \\cite{x} % \\cite{commented}\n\\citet[p.~2]{y}"
        self.assertEqual(cp.cited_keys(tex), {"good2024", "early2024", "x", "y"})


if __name__ == "__main__":
    unittest.main()
