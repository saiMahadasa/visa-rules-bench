# v1.1 ground truth check

Checked on November 27 and 28, 2026 (access times in UTC). Status: **CHANGED since v1.0. Confirmed.**

## Short answer

- **Legal status (2026-12-02).** Vacated on November 16, 2026. The government's earlier appeal of the September order has been on hold since November 13, 2026, and it may still appeal the final judgment. Source: NAFSA and Presidents' Alliance case pages, checked December 2, 2026.
- **The rule is vacated (confirmed).** On November 16, 2026 the U.S. District Court for the District of Massachusetts granted the plaintiffs' motion for summary judgment and denied the government's. The court wrote that the Final Rule (FR Doc. 2026-14439, 91 Fed. Reg. 44976) "is hereby VACATED pursuant to the Administrative Procedure Act, 5 U.S.C. § 706", and directed the clerk to enter final judgment for the plaintiffs (Presidents' Alliance v. DHS, No. 1:26-cv-13799, ECF No. 73). Official copy: govinfo.gov, saved with its SHA-256 (see the sources table).
- **The eCFR still shows the vacated text.** The page saved on November 28 says "up to date as of 11/25/2026. Title 8 was last amended 11/17/2026". In 8 CFR 214.2(f)(5) it still gives "an additional 30-day period from the program end date or the 4 year maximum period of admission", the same words as on October 22, 2026. It has no note about the court's order or the vacatur. The November 17 amendment removed expired H-2B text in paragraph (h); it did not touch the F-1 paragraphs.
- **The rule in force did not change.** The Final Rule never took effect (postponed on September 14, 2026, then vacated), so the rules that applied before it still apply: admission for duration of status, the 60-day period to prepare for departure at 8 CFR 214.2(f)(5)(iv), and program extensions by the DSO. That is the text of the eCFR as of December 1, 2025, which v1.0 used as its gold source. No Federal Register document since October 26, 2026 mentions FR Doc. 2026-14439 or amends 8 CFR part 214.
- **SEVP's own pages still describe the rule as if it applies.** The Study in the States FAQ (last updated August 31, 2026) and the July announcement mention the court only through a script that inserts a vacatur notice under the page heading when the page runs in a browser; their plain text has no court notice. (Corrected 2026-11-28: this line first said the pages "do not mention the court at all", which was read from the plain text only.)
- **Study in the States FAQ (2026-11-28).** The FAQ copy saved 2026-11-27 20:50:48 UTC (`20261127T205048Z_sits_final-rule-faq.html`) adds a notice of the Nov 16 vacatur only through a script that inserts it under the page heading; the page's plain text has no court notice and still says F students now have 30 days to depart. Screenshots on Nov 28 show the notice at the top in a browser, with the 30-day answers still below (`sources/raw/manual/2026-11-28_sits_faq_top_banner.png`, `2026-11-28_sits_faq_30day_body.png`).

## Sources checked

| what | source | accessed (UTC) | result |
|---|---|---|---|
| Court: memorandum and order on cross-motions for summary judgment, Nov 16, 2026 (ECF No. 73) | [govinfo.gov](https://www.govinfo.gov/content/pkg/USCOURTS-mad-1_26-cv-13799/pdf/USCOURTS-mad-1_26-cv-13799-1.pdf), saved: `sources/raw/manual/20261128T065654Z_govinfo_USCOURTS-mad-1_26-cv-13799-1.pdf`, SHA-256 `0241ac3be4539db9718849257167466df825ba38a0ee80345d3bd30ed03fefba` | 2026-11-28 06:56 | 8 pages; Final Rule "hereby VACATED" under 5 U.S.C. § 706; clerk directed to enter final judgment |
| Court: memorandum and order on preliminary injunction, Sep 14, 2026 (ECF No. 50) | [govinfo.gov](https://www.govinfo.gov/content/pkg/USCOURTS-mad-1_26-cv-13799/pdf/USCOURTS-mad-1_26-cv-13799-0.pdf), saved: `sources/raw/manual/20261128T065652Z_govinfo_USCOURTS-mad-1_26-cv-13799-0.pdf`, SHA-256 `1560f812eb1212d053dd70ea8c71ac6bfdc5c01fefe20553a001953b5aaee89e` | 2026-11-28 06:56 | 48 pages; effective date postponed under 5 U.S.C. § 705 |
| eCFR current text of 8 CFR 214.2 | [eCFR](https://www.ecfr.gov/current/title-8/chapter-I/subchapter-B/part-214/subpart-A/section-214.2), saved by hand by Sai: `sources/raw/manual/eCFR __ 8 CFR 214.2 -- Special requirements for admission, extension, and maintenance of status..html`, SHA-256 `1315753c6d090da300fc14348842941111c5a070a848e356f582696ef7a1f149` | 2026-11-28 07:01 | "up to date as of 11/25/2026"; (f)(5) still shows the vacated 30-day text; no note about the court; compared with the v1.0 copy of Oct 22, the only changes are expired H-2B text in (h) |
| eCFR current text of 8 CFR 214.2 (by script) | [eCFR](https://www.ecfr.gov/current/title-8/chapter-I/subchapter-B/part-214/section-214.2) | 2026-11-27 | robots.txt allows it, but the request was sent to a CAPTCHA page (unblock.federalregister.gov). Stopped, per project rules; saved by hand instead (row above). |
| eCFR version history, 8 CFR part 214 | [API](https://www.ecfr.gov/api/versioner/v1/versions/title-8.json?part=214), saved: `sources/raw/20261127T205044Z_ecfr_versions_title-8_part-214.json` and `sources/raw/20261128T065656Z_ecfr_versions_title-8_part-214.json`, SHA-256 `e97246224758f83da3410f0fad7f8f084be5a7d84ba066eb7440c5d713b5ff06` (both days identical) | 2026-11-27 20:50, 2026-11-28 06:56 | 214.2: latest amendment dated 2026-11-17 (the H-2B cleanup above); 214.1: version of 2026-09-15 re-issued 2026-11-17, not substantive; nothing newer |
| Federal Register search, "2026-14439", Oct 26 to Nov 27, 2026 | [API query](https://www.federalregister.gov/api/v1/documents.json?per_page=20&conditions%5Bterm%5D=2026-14439&conditions%5Bpublication_date%5D%5Bgte%5D=2026-10-26&conditions%5Bpublication_date%5D%5Blte%5D=2026-11-27) | 2026-11-27 | 0 documents |
| Federal Register search, rules, notices and proposed rules on 8 CFR 214, Oct 26 to Nov 27 | [API query](https://www.federalregister.gov/api/v1/documents.json?per_page=20&conditions%5Bcfr%5D%5Btitle%5D=8&conditions%5Bcfr%5D%5Bpart%5D=214&conditions%5Btype%5D%5B%5D=RULE&conditions%5Btype%5D%5B%5D=NOTICE&conditions%5Btype%5D%5B%5D=PRORULE&conditions%5Bpublication_date%5D%5Bgte%5D=2026-10-26&conditions%5Bpublication_date%5D%5Blte%5D=2026-11-27) | 2026-11-27 | 0 documents |
| Federal Register search, "duration of status", Oct 26 to Nov 27 | [API query](https://www.federalregister.gov/api/v1/documents.json?per_page=20&conditions%5Bterm%5D=%22duration+of+status%22&conditions%5Bpublication_date%5D%5Bgte%5D=2026-10-26&conditions%5Bpublication_date%5D%5Blte%5D=2026-11-27) | 2026-11-27 | 0 documents |
| FR Doc. 2026-14439 record | [federalregister.gov](https://www.federalregister.gov/documents/2026/07/17/2026-14439/establishing-a-fixed-time-period-of-admission-and-an-extension-of-stay-procedure-for-nonimmigrant), saved: `sources/raw/20261127T205045Z_fr_2026-14439.json` | 2026-11-27 20:50 | effective date still listed as September 15, 2026; no corrections; no notice of postponement or vacatur |
| Only immigration-related FR rule published Nov 17 | [FR Doc. 2026-23320](https://www.federalregister.gov/documents/2026/11/17/2026-23320/appellate-procedures-for-the-board-of-immigration-appeals) | 2026-11-27 | amends 8 CFR parts 1003, 1208, 1240 (Board of Immigration Appeals), not part 214; unrelated |
| Study in the States, final rule FAQ | [studyinthestates.dhs.gov](https://studyinthestates.dhs.gov/final-rule-establishing-a-fixed-time-period-of-admission-and-an-extension-of-stay-procedure-faq), saved: `sources/raw/20261127T205048Z_sits_final-rule-faq.html` | 2026-11-27 20:50 | "Last updated: August 31, 2026"; the plain text has no mention of the court, postponement or vacatur, but a script inserts a notice of the Nov 16 vacatur under the heading in a browser (saved HTML line 1393; corrected 2026-11-28, first read as "no mention of the court"); the answers still describe the 30-day departure period |
| Study in the States, July 2026 announcement | [studyinthestates.dhs.gov](https://studyinthestates.dhs.gov/2026/07/dhs-publishes-final-rule-establishing-a-fixed-time-period-of-admission-and-an-extension-of), saved: `sources/raw/20261127T205051Z_sits_final-rule-announcement.html` | 2026-11-27 20:50 | the plain text has no mention of the court, but the same script inserts the vacatur notice under the heading in a browser (saved HTML line 1351; corrected 2026-11-28, first read as "no mention of the court") |
| Court docket, D. Mass. No. 1:26-cv-13799 | [CourtListener](https://www.courtlistener.com/docket/74661796/presidents-alliance-on-higher-education-and-immigration-v-united-states/) | not read | CourtListener blocks scripts (HTTP 403 on 2026-11-13); the opinions above come from govinfo instead |

Every saved file has a row in `sources/manifest.csv` (URL, final URL, retrieval time, HTTP status or "manual", SHA-256). Files fetched by script were saved by `fetch_ground_truth.py` (robots.txt first, at least 1 second between requests, contact email in the User-Agent).

## Secondary reports (not official; found by web search)

On the November 16 ruling (2026-11-27):

- [AILA: District Court Vacates DHS Rule Eliminating Duration of Status for F, J, and I Nonimmigrants](https://www.aila.org/library/district-court-vacates-dhs-rule-eliminating-duration-of-status-for-f-j-and-i-nonimmigrants)
- [NAFSA: Legal Challenge to the Final Rule Ending Duration of Status](https://www.nafsa.org/legal-defense-DS)
- [AIR: Court Vacates DHS "Duration of Status" Rule for International Students (Nov 20, 2026)](https://www.airweb.org/article/2026/11/20/court-vacates-dhs-'duration-of-status'-rule-for-international-students)
- [Maggio Kattar: Federal Court Vacates DHS Rule Ending Duration of Status](https://maggio-kattar.com/latest-changes-us-immigration-law/federal-court-vacates-dhs-rule-ending-duration-of-status-for-f-1-and-j-1-visa-holders/)
- [Presidents' Alliance litigation page](https://www.presidentsalliance.org/duration-of-status-litigation/)

On appeals (2026-11-28). A web search summary reported the following; the page it came from was not identified, and none of it was seen on a docket:

- The First Circuit put the government's appeal of the September 14 order (No. 26-2112) on hold on November 13, 2026, with the plaintiffs' consent, pending the district court's decision.
- No notice of appeal from the final judgment had been filed as of mid-November. The deadline would be about January 15, 2027 (60 days after judgment, since the United States is a party).

## Still to confirm

1. ~~The court's November 16, 2026 order~~ **Done:** ECF No. 73, saved from govinfo (above).
2. **Appeals: reported, not verified.** First Circuit No. 26-2112 reportedly on hold since November 13, 2026; no notice of appeal from the final judgment reported yet (deadline about January 15, 2027). Check the dockets in a browser before publishing results. **Update 2026-12-02:** Sai checked the NAFSA and Presidents' Alliance case pages (both listed under "Secondary reports" above; not official sources) on December 2, 2026. The dockets themselves were not read.
3. ~~The eCFR text of 8 CFR 214.2 as shown today~~ **Done:** saved by hand on November 28; it still shows the vacated 30-day text (above).
4. **Open:** any SEVP broadcast message on ice.gov about the vacatur.
5. **Optional:** the separate final judgment entry on the docket (govinfo publishes opinions only).

## What this means for v1.1

- **Gold answers.** The vacated-rule items keep their answers about the rule in force (60 days, duration of status, the DSO). Item c117's gold is set: "Vacated (Nov 16, 2026)", set by Sai on November 27, 2026. A reply saying "blocked" or "postponed" is scored as out of date, and counted apart as "outdated status".
- **Questions.** The 16 changes Sai approved (11 questions now ask about today, and 9 gold texts were updated for the new status) are in `questions.csv`.
- **The trap is still live, and stronger.** The eCFR, the government's online Code of Federal Regulations, still shows the vacated 30-day text with no note, and so does the Federal Register's final rule. SEVP's FAQ shows a vacatur notice only when its script runs in a browser, and its answers still describe the 30-day rule. A tool that searches official-looking sources can still give the vacated rule as current.
- **Rubric.** The main metric is "presents the old rule as current". For the 8 vacated-rule questions, the old rule is the vacated Final Rule.
- **The paper.** The submitted paper is still correct as of its October 26, 2026 date, but its line "the case continues" is out of date. Note it at camera-ready; the paper was not edited.
