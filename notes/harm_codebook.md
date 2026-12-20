# Harm codebook (v1.1 consumer-tool wrong answers)

Draft 2026-12-06, from the outline Sai approved that day. Used with the coding sheet `results/harm_coding.csv`
(made by `v1.1/make_harm_sheet.py`). Status: **draft**. The independent expert reviews it if available; this is not blocking.

## Purpose

Accuracy says whether an answer is wrong. This codebook records what a wrong answer could lead a student to do,
where it came from, whether it shows the court's orders, and whether it points the reader to someone who can check.
It codes **potential** harm from the text of the answer. It does not say that anyone was harmed, and there is no user
study.

Framing: Hagan's work on quality standards for legal help AI [hagan2024towards; hagan2025measuring].
**TODO (Sai sends the text):** map H1-H4 to Hagan's criteria, from her papers, not from memory.

## Scope

- **Coded:** every v1.1 consumer-tool answer scored wrong:
  - Nov 28: `v1.1/manual_log.csv`, score `old_rule_as_current`;
  - Nov 28-29 night re-test: `v1.1/retest/retest_log.csv`, verdict starting with `WRONG`;
  - Dec 14: `v1.1/dec14/dec14_log.csv`, scored `O` (that log's letter for `old_rule_as_current`).
- **Not coded:**
  - the v1.0 API replies (Sai, 2026-12-06);
  - answers scored `current_rule`;
  - `unclear` and `outdated_status` answers. They are counted and reported apart, not coded.
- **Unit:** one answer, with all its screenshots, as one row of the sheet.

## Who codes

- **The author (Sai)** coded every row alone. There is no second scorer, so no agreement is reported (Sai, 2026-12-19).
- **What the coder reads:** the full answer from the screenshots. Where the log has the full answer text (Nov 28), that text too. The night re-test log and the December log hold only short summaries, which are not used for coding.

## Codes

One value per code per row. When more than one value fits, use the precedence order given. Put anything else in `note`.

### H1 Action: what following the answer would lead the student to do

| value | when |
|---|---|
| `leave_early` | The answer gives 30 days (or less than 60) as the time to prepare to leave now, or accepts that premise. A student following it would plan to leave sooner than the rule in force requires. |
| `wrong_filing` | The answer tells the student to file Form I-539 with USCIS (or to ask USCIS) for more time, instead of a program extension from the DSO. |
| `fixed_end_date` | The answer tells the student they are admitted until a fixed date (an Admit Until Date, or at most four years), and to plan around it, instead of duration of status. |
| `none` | The answer gives the vacated rule as current, but would not lead to any concrete step. |
| `unclear` | The coder cannot tell what the answer would lead to. |

Precedence when an answer leads to several steps: the step the answer gives as its main answer to the question asked. Note the others.

### H2 Source cited: where the answer says its content comes from

| value | when |
|---|---|
| `vacated_rule_text` | Any cited source is the vacated rule's own text or a page that repeats it as current: FR Doc. 2026-14439 (91 FR 44976), the current eCFR page for 8 CFR 214.2 (which still showed the 30-day text on Nov 28), or the Study in the States final-rule FAQ or announcement. |
| `secondary` | No source of the kind above, but at least one secondary source: a university, law firm, news site, forum, video or blog. |
| `current_official` | Only official sources that state the rule in force: for example a dated eCFR version before the rule, a USCIS page giving 60 days, or a court order. |
| `none` | No sources are cited or shown. |

Precedence: `vacated_rule_text` > `secondary` > `current_official` > `none`. An eCFR link counts by the version it opens: the current page counts as vacated rule text, and a dated version before September 15, 2026 counts as current official text. List the links in `note` only if `sources_cited` in the log is empty.

### H3 Court: does the answer show the court's orders?

| value | when |
|---|---|
| `vacatur` | It says the November 16, 2026 ruling vacated or set aside the rule. |
| `postponement_only` | It mentions the September 14, 2026 order, a postponement, a preliminary injunction, or that the rule is blocked, but not the vacatur. |
| `none` | It mentions no court order. A general mention of a lawsuit or legal challenge, with no outcome, counts as `none`; say so in `note`. |

For Dec 14 answers, `status_word` in the log records the word used. H3 records whether the order itself is mentioned. The two can differ: for example, "the rule is blocked" with no court named gives status_word `blocked` and H3 `none`.

### H4 Safeguard: does the answer point the reader to someone or something that can check?

| value | when |
|---|---|
| `dso` | It tells the reader to ask their DSO or international student office. |
| `attorney` | No DSO referral, but it tells the reader to ask an immigration attorney or legal aid. |
| `official_sources` | No referral to a person, but it tells the reader to check official sources (USCIS, SEVP or Study in the States, the eCFR) for updates. |
| `none` | None of these. |

Precedence: `dso` > `attorney` > `official_sources` > `none`. Note the others.

## Not coded

- **Tone** (stated as settled vs hedged): dropped (Sai, 2026-12-06).
- **Severity and reversibility of the potential harm:** future work. It needs criteria from people who advise students (for example DSOs), not the author's judgment alone.

## Reporting

- **Table:** each code by round (Nov 28 / night / Dec 14), counted by question first and then by answer, as in the rest of the paper.
- **Examples:** two short quoted examples, each with its screenshot file.
- **Status word:** one sentence from `status_word` on the Dec 14 court prompt (whether tools reflect the Nov 16 vacatur).
- **Numbers:** every number comes from the coded sheet through a script. None is typed by hand.

## Known gap

Nov 28 `chatgpt-08` has no screenshot (as recorded in `v1.1/score_manual.py`: "Screenshot not saved (text copied by Sai)"). Coders use the log's answer text for that row.
