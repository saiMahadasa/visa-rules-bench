# AI use log

## 2026-10-26: Session 1: project setup and source snapshots

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

**What was done**
- Created the folder layout from CLAUDE.md, plus `.gitignore`, `README.md`, `requirements.txt` (requests 2.34.2, beautifulsoup4 4.15.0, python-dotenv 1.2.4; approved by Sai) and `.env.example`. Created `.venv`. Sai filled in `.env`.
- The API docs for eCFR and FederalRegister.gov were blocked by a CAPTCHA, so Sai confirmed the endpoints by a live test instead. Claude tested each one once without saving. Claude also confirmed that the `conditions[type][]` search filter works, by comparing results with and without it.
- Checked robots.txt for ecfr.gov, federalregister.gov, uscis.gov, studyinthestates.dhs.gov and govinfo.gov. eCFR disallows `/on/` and `/api/versioner/v1/full/`, so Sai downloaded the two dated 8 CFR 214.2 pages by hand. uscis.gov sets Crawl-delay 10.
- Wrote `scripts/snapshot.py` (fetch and manual modes), `scripts/validate_items.py`, and two helpers that save nothing: `scripts/fr_search.py` and `scripts/list_links.py`.
- Found the two extra FR documents (2026-14439, 2026-18631) by search. Sai checked and approved them. Listed the USCIS Part F chapters and the Study in the States STEM OPT pages, and saved only the URLs Sai approved.
- Saved 47 files (45 fetched, all HTTP 200, plus 2 manual). No failures. Every manifest row's file exists and its SHA-256 matches.
- Bug found and fixed: `snapshot.py fetch` used only the last `--list` when given two. The skipped list was re-run. No bad data was saved.
- No questions or answers were written. `items/items.csv` has the header row only.

**Files created or changed**
- `.gitignore`, `.env.example`, `README.md`, `requirements.txt`
- `items/items.csv` (header only), `items/schema.md`
- `notes/decisions.md`, `notes/ai_use_log.md`
- `scripts/snapshot.py`, `scripts/validate_items.py`, `scripts/fr_search.py`, `scripts/list_links.py`
- `sources/url_lists/2026-10-26_*.txt` (5 approved URL lists)
- `sources/manifest.csv` (47 rows), `sources/raw/` (45 fetched files, plus 2 manual files saved by Sai)

**Follow-ups (same day)**
- On Sai's decision, "Current as of <date>" now counts as `page_last_updated`. The 10 USCIS manifest rows were backfilled from the saved files, with no re-download (see `notes/decisions.md`). The pattern applies to future snapshots too.
- Initialized git and made the first commit, "Project setup and source snapshots" (`9ac5d85`). Not pushed.
- Added `.gitattributes` (`sources/raw/** -text`) before that commit, so git cannot change line endings in saved sources. All 47 stored files were verified byte for byte. Recorded in `notes/decisions.md` in a second commit, "Record line-ending decision". Not pushed.
- Added the GitHub remote `origin` (https://github.com/saiMahadasa/visa-rules-bench.git) and pushed both commits at Sai's request, after confirming `.env` was never tracked.

## 2026-10-26: Session 2: tools for writing and checking questions

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

**What was done**
- Wrote `scripts/extract_text.py`. It turned 36 saved HTML/XML sources into plain text in `sources/text/`, keeping eCFR paragraph labels, FR page numbers and footnotes. It skipped 11 files (6 JSON, 5 PDF) and printed the reasons. `sources/raw/` was not changed.
- Added the columns `source_quote`, `snapshot_file_old` and `source_quote_old` to the `items/items.csv` header (still no rows) and explained them in `items/schema.md`.
- Updated `scripts/validate_items.py`: it checks that quotes appear in the text version of the snapshot (whitespace ignored), shows the closest sentence when a quote isn't found, enforces the `changed_rule`-only columns, and adds an `--items` option.
- Tested the validator with 5 rows clearly marked TEST in a temporary file in Claude's scratchpad (not in `items/`). All behaved as expected, and the file was deleted. The real `items/items.csv` passes.
- Updated CLAUDE.md (approved by Sai): `sources/text/`, the full manifest columns, and the new item columns.
- No questions or answers were written.

**Files created or changed**
- `scripts/extract_text.py` (new), `scripts/validate_items.py`
- `sources/text/` (36 new text files)
- `items/items.csv` (header only), `items/schema.md`
- `.gitattributes` (added `sources/text/** -text`)
- `CLAUDE.md`, `notes/decisions.md`, `notes/ai_use_log.md`

## 2026-10-26: Session 3: drafting candidates and a review tool

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

**What was done**
- Rule change approved by Sai: Claude may draft candidate questions into `items/candidates.csv` only. Updated CLAUDE.md rule 1, the folder layout and the column list. Added the `drafted_by` and `review_action` columns (Sai's decision) to `items/items.csv` (still header only), `items/schema.md` and `scripts/validate_items.py`, which also gained a `--candidates` mode.
- Wrote `scripts/diff_rules.py` and generated `results/rule_changes.md`: 58 changed, 110 added, 77 removed and 2,089 unchanged paragraphs between eCFR 8 CFR 214.2 as of 2025-12-01 and as of 2026-10-22. It handles a label repeated in the source, (j)(1)(iv).
- Drafted 96 candidates and copied Sai's Q1 from `items/drafts.md` exactly (97 total, all `status=pending`). Quotes were copied by code from `sources/text/`, citations came from paragraph labels and FR page markers, and numbers were checked against quotes. Every candidate was read by hand. Mix: 72 standard, 10 changed_rule, 10 false_premise, 5 depends_on_facts. Topics: F-1 27, OPT 22, H-1B 20, STEM_OPT 19, cap_gap 9. All pass `validate_items.py --candidates`.
- Wrote `scripts/review.py` (a accept, e edit then accept, r reject, s skip, q quit). It re-checks every row with the validator rules before accepting, and saves after each decision. Tested on copies of the CSVs in Claude's scratchpad with scripted input. All five actions worked, and an edit that broke the quote was refused. The real `items.csv` was not touched.
- No item was added to `items/items.csv`. `items/drafts.md` (Sai's file) was not changed or committed.

**Files created or changed**
- `scripts/diff_rules.py`, `scripts/review.py` (new), `scripts/validate_items.py`
- `results/rule_changes.md` (new), `items/candidates.csv` (new)

**Correction (same day, separate commit)**
- `notes/question_design.md` (Sai's design note) says FR Doc. 2026-14439 was blocked by a federal court on 2026-09-14 and is not in force. Claude had drafted from the eCFR 2026-10-22 text, which shows the blocked rule, and had treated it as in force from 2026-09-15.
- Per Sai: the 37 affected candidates were set to `status=on_hold` with a reason in `notes`, not deleted. `change_date` was cleared on their `changed_rule` rows. The Session 3 decisions entry was corrected in place and marked "[Corrected 2026-10-26]".
- Added the `on_hold` status to `validate_items.py`, `schema.md` and CLAUDE.md. Added courtlistener.com and ice.gov to CLAUDE.md rule 5 and to `snapshot.py`, for court status only.
- Committed Sai's `notes/question_design.md` and `items/drafts.md` unchanged.

**Follow-up (same day, committed and pushed together with the next block)**
- `scripts/snapshot.py`: robots.txt 401/403 now means "disallow all", and a redirect to an error page is a failure. Both tested on the real cases (courtlistener.com 403; a missing govinfo 2026 CFR file).
- Saved 5 approved sources (`sources/url_lists/2026-10-26_session3_approved.txt`): ICE SEVP broadcast message bcm260702.pdf; official CFR Title 8 (Jan 1, 2025 edition) part 214, XML and PDF; FR 2024-29354, XML and PDF. No failures; file headers checked.
- Found that in the 2025 CFR edition, the April 1 cap-gap text is only in an effective-date note (effective Jan. 17, 2025); the main text says October 1.
- Looked up, without saving, the URLs for the remaining sources, for Sai's OK. Text extraction was not re-run, and the merge was not started.

**Follow-up 2 (same day)**
- Saved 10 more approved sources: 4 FR documents (XML and PDF), the SEVP Apr 28, 2025 page, and the CFR 2025 part 274a XML. No failures.
- `extract_text.py`: lines inside effective-date notes are tagged `[Effective date note]`; CFR page markers are fixed; the PDF skip message now says only what is true. Re-extracted all sources: 44 text files written, 18 skipped (all PDFs and JSON), 0 failed; `sources/raw/` unchanged.
- `validate_items.py`: rejects quotes taken only from note lines unless the citation says "effective date note". Tested with 3 temporary TEST rows (deleted). `candidates.csv` (97) and `items.csv` (0 rows) pass.
- Re-ran `diff_rules.py`: counts unchanged; 5 lines in the unlabeled section now show the note tag.
- The merge has not been started.
- `items/items.csv` (header only), `items/schema.md`
- `CLAUDE.md`, `notes/decisions.md`, `notes/ai_use_log.md`

## 2026-10-27: PDF text and court filings

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

**What was done**
- Added `pypdf==6.21.2` (approved by Sai). `scripts/extract_text.py` extracts PDF text with `[PDF page N]` lines. It skips a PDF when the XML version of the same document is saved, so effective-date notes can't slip in untagged. Extracted 4 PDFs (ICE bcm260702 and three court filings). 48 written, 17 skipped, 0 failed; the existing text files and `sources/raw/` did not change.
- Registered Sai's three hand-downloaded court PDFs (ECF Nos. 50, 51, 53 in Presidents' Alliance v. DHS, D. Mass., 1:26-cv-13799) with `snapshot.py manual`, under the docket URL Sai gave. Checked each was the real filing, not an error page. The order (ECF 51) postpones the effective date of 91 FR 44976 (= FR Doc. 2026-14439) under 5 U.S.C. § 705.
- Tested the validator on PDF text with 2 TEST rows in a temporary file (deleted). Real files pass.
- The three eCFR pages Sai planned to download were not on disk, so they are not registered yet. No candidates or items were changed. The merge has not been started.

**Files created or changed**
- `requirements.txt`, `scripts/extract_text.py`, `items/schema.md`
- `sources/manifest.csv` (3 rows), `sources/raw/manual/` (3 PDFs), `sources/text/` (4 new text files)
- `notes/decisions.md`, `notes/ai_use_log.md`

**Follow-up (same day): three eCFR pages**
- Registered Sai's hand-downloaded eCFR pages: 214.1 and 274a.12 in effect 2026-09-14, and 274a.13 current (up to date as of 2026-10-23). Checked each was a real eCFR page and read the dates shown on it.
- `extract_text.py`: fixed the eCFR label pattern for part numbers with a letter ("274a"), and added a fallback to the paragraph id for older eCFR markup (214.1). No existing text file changed. 51 written, 17 skipped, 0 failed. Validator passes.
- Files: `scripts/extract_text.py`, `sources/manifest.csv` (3 rows), `sources/raw/manual/` (3 HTML), `sources/text/manual/` (3 text files), `notes/decisions.md`, `notes/ai_use_log.md`.

## 2026-10-27: Session 4: merge into one candidate set

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

**What was done**
- Planned the merge of `items/candidates.csv` with `notes/question_design.md`. Sai approved it with answers and one addition (`time_sensitive`).
- New columns: `accepted_answers`, `status_snapshot_file`, `status_quote`, `rule_status`, `time_sensitive`, `cluster`, `twin_id`, `split`; new topic `EAD`. Updated in `scripts/validate_items.py`, `scripts/review.py`, `items/schema.md`, CLAUDE.md, and the header of `items/items.csv` (no rows; Sai's OK).
- `validate_items.py` new checks:
  - no F-1, OPT, STEM_OPT or cap_gap gold quote from the 2026-10-22 eCFR 214.2 snapshot
  - trap and court-status quotes are checked
  - time_sensitive is yes for changed and not-in-force rules
  - the question does not contain its answer
  - twins point to each other in the same split
  - at most 2 core items per cluster
  - yes/no is under a third of core and of the slice

  Each check was tested by breaking a copy of the file in the scratchpad (all fired); the copy was deleted.
- `review.py`: shows the new fields and the trap and court-status quotes; offers core first, then the litigation slice, then the reserve; adds `--split`. Tested on copies with scripted input: accept and reject worked, and the new columns reached the copied `items.csv`.
- A one-off script in Claude's scratchpad (not committed) built the merged set. Quotes were copied by code, numbers and dates were checked against quotes, and nothing was written if any row failed. Claude read every new and re-drafted row by hand.
- Result: 126 candidates (core 55, litigation 8, reserve 63), all pending; 17 dropped rows moved to `items/dropped_candidates.csv` with reasons. Both CSVs pass the validator. Details and counts are in `notes/decisions.md`.
- No item was added to `items/items.csv`.
- Follow-up (Sai's option 1): F4 (c100) moved to the reserve; new core item c143, the false-premise twin of A7 (c099). Core time-sensitive: 19 of 55. The validator passes (127 candidates).
- Follow-up: `review.py --split` now takes a comma-separated list (e.g. `core,litigation`). Each item shows "N of M" and the pending count per split at the start. Tested on copies of the CSVs: the counter, the core-then-litigation order, accepting a litigation item (court-status columns reached the copied `items.csv`, which passes the validator), the other filters, and refusing an unknown split name all worked. The copies were deleted.

- Follow-up: review aids, at Sai's request (Sai makes every decision; `candidates.csv` and `items.csv` were not changed):
  - `items/review_sheet.md`: Claude's pre-check of the 61 pending core and litigation items: does the quote support the answer, any leak, wording, a suggested shorter question where needed, and answer flags. 13 flagged (1 problem, 12 to check), shown first. No answer was changed. c097's suggested question is Sai's wording.
  - `items/review_decisions.csv`: id, precheck_flag and suggested_question prefilled; decision, my_question and reason left for Sai.
  - New `scripts/apply_review.py` applies the decisions with review.py's checks; dry run by default, `--apply` to write. Tested on copies with every code and error case; the real files were only read.
  - Sai had accepted c009 and c086 with review.py before this step; those changes were left uncommitted for Sai.

**Files created or changed**
- `items/candidates.csv`, `items/dropped_candidates.csv` (new), `items/items.csv` (header only), `items/schema.md`
- Later: `items/review_sheet.md`, `items/review_decisions.csv`, `scripts/apply_review.py` (new)
- `scripts/validate_items.py`, `scripts/review.py`
- `CLAUDE.md`, `notes/decisions.md`, `notes/ai_use_log.md`

## 2026-10-28

- Sai applied their review decisions with `scripts/apply_review.py` (A 47, S 8, E 1, R 2, K 3); Claude made no decisions and changed no item.
- Claude ran the validator (items.csv 58 rows, candidates.csv 127 rows, 0 problems), counted outcomes by split, checked that each outcome matches its decision, that only status, question, checked_by, review_action and notes changed, that items.csv equals the accepted candidates, and that no twin pair lost a twin. Committed Sai's changes and pushed (c009 and c086 had been committed separately on 2026-10-27).

- Follow-up, at Sai's request: re-sourced c004 and c120 to the 8 CFR 214.2(f)(7)(i) sentence in the 2025-12-01 snapshot (citation updated; answers, trap and court-status quote unchanged), and reworded c111 (Sai's question and answer) so it rests only on 274a.12(b)(6)(iv). All three left pending for Sai; validator and accept-time checks pass.

**Files created or changed**
- `items/candidates.csv`, `items/items.csv`, `items/review_decisions.csv` (Sai's changes); later `items/candidates.csv` again (c004, c120, c111)
- `notes/ai_use_log.md`

## 2026-10-29

- Applied Sai's decisions for the last three pending items the way `scripts/apply_review.py` does (same checks; checked_by Sai): c004 accepted, c111 accepted, c120 edited (answer changed to Sai's wording, without the (f)(5)(i) cite). These were decided in chat, so `items/review_decisions.csv` still shows K for them. Validator: 0 problems in items.csv (61 rows) and candidates.csv (127 rows). Committed and pushed.

**Files created or changed**
- `items/candidates.csv`, `items/items.csv`, `notes/ai_use_log.md`

- Evaluation setup (Sai approved the plan and its answers): installed and pinned inspect-ai, bm25s and openai; created the local Ollama model vrb-qwen3-8b (qwen3:8b, num_ctx 8192) and checked thinking is off with one call each way; wrote the BM25 index builder, per-file corpus tags, the Inspect task with three conditions, code scoring with tests, a pilot runner and a log summarizer. Applied Sai's scoring fixes to items (new column accepted_answers_old; c022, c117, c004, c005). Read the Ollama docs (docs.ollama.com) and Inspect's installed source, with Sai's OK. The pilot has not run yet: it waits for Sai to check notes/corpus_tags_review.md.

- Follow-up (Sai): traced the 6 untraced blocked_text paragraphs to FR Doc. 2026-14439 (3 by spacing, 3 by its amendment instructions); found the rules behind the eCFR 2026-08-11 (FR 2026-16319) and 2026-09-30 (FR 2026-02131, by elimination) changes with the FR API (new --cfr filter in fr_search.py, checked with and without), and saved their records and full text; no tag removed. Removed blocked_renumbered from 214.2(i)(3); added the court order's page-1 rule-naming paragraph to litigation gold passages; rebuilt the index. Committed the setup.

**Files created or changed (evaluation setup)**
- `requirements.txt`, `.gitignore`, `CLAUDE.md`, `items/schema.md`, `notes/decisions.md`, `notes/ai_use_log.md`
- `items/items.csv`, `items/candidates.csv` (new column accepted_answers_old; Sai's scoring fixes)
- `scripts/validate_items.py`, `scripts/review.py` (new column)
- `scripts/fr_search.py` (--cfr filter); `sources/manifest.csv` and 6 new files in `sources/raw/www.federalregister.gov/` (4 document records, 2 full texts) with their text versions
- New: `scripts/build_index.py`, `sources/corpus_tags.csv`, `notes/corpus_tags_review.md`, `evals/Modelfile.qwen3-8b`, `evals/corpus.py`, `evals/scoring.py`, `evals/test_scoring.py`, `evals/visa_bench.py`, `evals/run_pilot.py`, `evals/summarize.py`

- Pilot run (Sai approved; pipeline test only, no item changed): `python evals/run_pilot.py` (10 items x 3 conditions, vrb-qwen3-8b, 2026-10-29T19:10Z), then `python evals/summarize.py logs/pilot`. Logs in logs/pilot/ (3 JSON files), summary in results/pilot/summary.md; not committed yet (Sai's instruction). Before summarizing, fixed summarize.py to count prompt tokens Ollama served from its cache (input + cache read), and added expired_rule to its trap tags and a per-item trap table. Found that the scorer's gold_retrieved field misses identical copies (dup_of); reported to Sai, not fixed yet. Recorded Sai's approval of FR 2026-16319 and FR 2026-02131 in the corpus (expired_rule kept) in decisions.md.
- Follow-up (Sai): fixed gold_retrieved to count identical copies (evals/corpus.py, evals/visa_bench.py; summarize.py recomputes it from the logged passage ids, so the model was not re-run): bm25 gold in top 5 is 4/10. Checked the raw replies of the 3 false-premise items: PREMISE really says TRUE. Added `logs/** -text` to .gitattributes. Committed the pilot logs, summary, fix and notes.

**Files created or changed (pilot)**
- `logs/pilot/` (3 JSON logs), `results/pilot/summary.md`
- `evals/summarize.py`, `evals/corpus.py`, `evals/visa_bench.py`, `.gitattributes`, `notes/decisions.md`, `notes/ai_use_log.md`

- Main-run model list (plan only; no API call, no download): read the approved vendor docs (developers.openai.com, ai.google.dev, platform.claude.com, ollama.com/library, Hugging Face model cards for Qwen3.5-9B and Gemma 4) and the installed Inspect provider code and model data; measured real prompt sizes for all 61 items x 3 conditions locally and reply sizes from the pilot logs; wrote notes/model_selection.md with IDs, dates, cutoffs, prices, thinking and temperature settings, data use, Inspect providers and a cost estimate. Not committed (Sai's instruction).

**Files created or changed (model list)**
- `notes/model_selection.md` (new), `notes/ai_use_log.md`
- Model setup follow-up (Sai's answers): re-checked the gpt-6.1-sol release date on the OpenAI changelog; installed and pinned google-genai and anthropic; pulled qwen3.5:9b and gemma4:e4b, made Modelfiles with the vendors' recommended sampling and num_ctx 8192, checked thinking off, GPU fit and speed (local check runs on 3 pilot items, bm25; logs in logs/checks/); wrote evals/models.py (settings and prices) and evals/run_check.py. Checked whether the API keys load (names only): none is in .env, so no API call was made. Not committed (Sai's instruction).

**Files created or changed (model setup)**
- `requirements.txt`, `notes/model_selection.md`, `notes/decisions.md`, `notes/ai_use_log.md`
- New: `evals/models.py`, `evals/run_check.py`, `evals/Modelfile.qwen3.5-9b`, `evals/Modelfile.gemma4-e4b`; `logs/checks/` (4 local check logs: gemma4-e4b twice, qwen3.5-9b twice)
- Keys only from .env (Sai): added use_env_file_keys() to evals/models.py (overrides system values, removes key names not in .env, reports the source without values) and a stop in evals/run_check.py if the model's key is missing; recorded keeping qwen3.5:9b. After Sai saved .env, all three key names loaded from .env (the Windows OPENAI_API_KEY was overridden). Test calls: gemini-3.8-flash returned 400 API_KEY_INVALID and gpt-6.1-sol 401 "Incorrect API key provided"; no tokens used. A check without printing values showed the three .env values are placeholders (6-10 characters, containing "..."), so the Anthropic call was not attempted. The two failed logs are in logs/checks/ and contain no real key. Not committed.
- Free models only (Sai): read Groq's docs (models, model page, rate limits, data policy, reasoning, OpenAI compatibility) and Google's free-tier pricing and rate-limit pages; checked Inspect's Groq support (native provider needs the groq package; not installed) and retry handling; added gpt-oss-120b (Groq, OpenAI-compatible route) and free-tier settings to evals/models.py with unlimited retries; GROQ_API_KEY handled by use_env_file_keys(). Checked the keys load from .env (names and lengths only), ran 3 test calls each for gemini-3.8-flash and gpt-oss-120b (pilot items, bm25): all succeeded at $0. Rewrote notes/model_selection.md for the free lineup; decisions.md entry including the Gemini free-tier data-use disclosure. Not committed.

- 2026-10-30, zero-spend lineup (Sai): recorded dropping gemini-3.8-flash (20 requests/day) with its 3 earlier free-tier test calls. Read docs.api.nvidia.com (model cards and API references for DeepSeek V4.1 Flash, Kimi K2.6, GLM-5.3; NIM product page), the NVIDIA API Trial Terms of Service PDF, and the vendor model cards on huggingface.co; stopped using build.nvidia.com after reading its robots.txt (ai-input=no). Added NVIDIA models to evals/models.py (OpenAI-compatible route, NVIDIA_API_KEY from .env). Checked the key loads from .env (name and length only). Test calls (pilot items c083, c086, c004; bm25): deepseek-v4.1-flash 3 of 3 succeeded at $0 after six 504 retries (44 min 44 s); kimi-k2.6 returned 404 on the first call and the run stopped. Updated notes/model_selection.md and notes/decisions.md; created notes/run_plan.md. Not committed.

**Files created or changed (zero-spend lineup)**
- `evals/models.py`, `notes/model_selection.md`, `notes/decisions.md`, `notes/ai_use_log.md`
- New: `notes/run_plan.md`; `logs/checks/` (2 NVIDIA check logs)
- 2026-10-30, NVIDIA follow-up (Sai's answers): looked for a documented model-list endpoint on docs.api.nvidia.com (none found, so not called). Retried Kimi K2.6 (404, not found for account), tried GLM-5.3 (410, end of life 2026-10-28), retried DeepSeek with streaming and 3 at a time (no timeouts, 227 s mean, one empty reply at max_tokens; dropped by Sai's rule). Read OpenAI's gpt-oss-120b card on huggingface.co (no sampling published, so nothing sent) and Groq's models and rate-limits pages to propose a fourth free model. Added --stream and --max-connections to evals/run_check.py. Recorded Sai's decisions (DeepSeek default thinking, NVIDIA replies private with scores only in public releases, the new sampling rule). Not committed.

**Files created or changed (NVIDIA follow-up)**
- `evals/models.py`, `evals/run_check.py`, `notes/model_selection.md`, `notes/run_plan.md`, `notes/decisions.md`, `notes/ai_use_log.md`; `logs/checks/` (3 more NVIDIA check logs)
- 2026-10-30, Cohere and main-run script (Sai's answers): read docs.cohere.com (rate limits, models, Command A+, reasoning, OpenAI-compatible API, pricing) and cohere.com's Terms of Use, SaaS Agreement and Privacy Policy after checking both robots.txt files. Cohere's terms forbid benchmarking, so no Cohere call was made and the backup was not tried (Sai's instruction). Wrote evals/run_main.py (checksum, freeze, run with --dry-run; refuses unless items.csv matches the frozen checksum Sai approves on Nov 8) and evals/test_run_main.py (5 tests pass); checked the dry run with a temporary freeze file outside the repo. No model was called; no freeze file written. Not committed.

**Files created or changed (Cohere, main-run script)**
- New: `evals/run_main.py`, `evals/test_run_main.py`
- `notes/decisions.md`, `notes/model_selection.md`, `notes/run_plan.md`, `notes/ai_use_log.md`
- 2026-10-30, Groq terms and licenses (Sai's answers): read Groq's Services Agreement, contractual framework overview, Acceptable Use & Responsible AI Policy and groq.com Terms of Use (robots.txt checked); no benchmarking clause. Checked the licenses on the official model cards for Qwen3.5-9B, Gemma 4 E4B (and Google's Gemma 4 license and Gemma Terms of Use pages), gpt-oss-120b and Qwen3.8-27B: all Apache 2.0. Read Groq's Qwen3.8-27B, reasoning, rate-limit, OpenAI-compatibility and API reference pages and Qwen's card; added qwen3.8-27b to evals/models.py (thinking off, temperature and top_p only); 3 test calls succeeded at $0. Recorded in notes/decisions.md; updated notes/model_selection.md and notes/run_plan.md. Not committed.

**Files created or changed (Groq terms, Qwen3.8-27B)**
- `evals/models.py`, `notes/decisions.md`, `notes/model_selection.md`, `notes/run_plan.md`, `notes/ai_use_log.md`; `logs/checks/` (1 more check log)
- 2026-10-30, Groq budgets: recorded Sai's console check (separate per-model daily budgets) in notes/decisions.md; updated the schedule in notes/run_plan.md and notes/model_selection.md. Not committed.
- 2026-10-30, bm25_status proposal (Sai): recorded the accepted Qwen3.8-27B sampling gap; drafted the 7 status labels from saved sources (court order ECF No. 51, our notes on the old CFR edition, stale page and expired rule), measured label coverage and prompt sizes locally (no model calls), and rewrote notes/run_plan.md for 4 conditions with token budgets and schedules for Nov 7 and Nov 8 freezes. Labels not implemented, pending Sai's OK. Not committed.
- 2026-10-30, label fact check: checked Sai's seven bm25_status labels against saved sources (court order ECF No. 51, FR 2026-14439 incl. redesignation instruction, ICE broadcast, the four NPRMs, the 2025 CFR part files, the stale SEVP page, FR 2026-02131). One mismatch (expired_rule), so nothing implemented; recorded in notes/decisions.md; set the Nov 7 freeze schedule in notes/run_plan.md. Not committed.
- 2026-10-30, bm25_status implemented (Sai's final labels): fact-checked the revised wording against ECF No. 51 and FR 2026-02131; added bm25_status to evals/visa_bench.py, pinned evals/run_pilot.py to its 3 conditions, added --conditions to evals/run_main.py, extended evals/summarize.py (4 conditions, per-run table, fix-test table; pilot summary reproduced byte for byte), new evals/test_bm25_status.py (5 tests). Dry-ran all four models with a temporary freeze file outside the repo (no model calls, no files written). Recorded final labels in notes/decisions.md; updated token budgets and commands in notes/run_plan.md. Not committed.

**Files created or changed (bm25_status)**
- `evals/visa_bench.py`, `evals/run_pilot.py`, `evals/run_main.py`, `evals/summarize.py`, new `evals/test_bm25_status.py`; `notes/decisions.md`, `notes/run_plan.md`, `notes/ai_use_log.md`
- 2026-10-31, readiness check and Nov 1 freeze (Sai's answers): read-only readiness check (git, items checksum, validator, tests, index checksum vs logs, Ollama models, .env key names, disk). Then, with Sai's OK: zipped index/ to <USER_HOME>\visa-rules-bench-backups\index_2026-10-31.zip (verified by SHA-256); rebuilt the index into a temp folder (index/ and the review file untouched) and found it byte-identical except built_utc; made the freeze record the index file checksums and git commit, and made `run` refuse on any index change (5 new tests; dry run with a temporary freeze outside the repo, no model calls); moved the freeze to Nov 1 and added gpt-6.1-sol and the rehearsal plan in notes/run_plan.md; fixed stale lines in notes/model_selection.md and decisions.md. No item changed, no model called. Not committed.

**Files created or changed (Nov 1 freeze)**
- `evals/run_main.py`, `evals/test_run_main.py`; `notes/decisions.md`, `notes/run_plan.md`, `notes/model_selection.md`, `notes/ai_use_log.md`
- 2026-10-31, OpenAI terms and Nov 1 lock (Sai's answers): tried to read OpenAI's terms (robots.txt checked on openai.com, platform.openai.com, developers.openai.com); every openai.com policy page returned 403, so nothing was quoted and no finding was made. Recorded the rehearsal today (Oct 31) and the Nov 6 buffer in notes/run_plan.md; updated the opening comment of evals/models.py and the folder layout and tools list in CLAUDE.md; recorded all in notes/decisions.md. Committed and pushed at Sai's request.

**Files created or changed (OpenAI terms attempt, Nov 1 lock)**
- `CLAUDE.md`, `evals/models.py`; `notes/decisions.md`, `notes/run_plan.md`, `notes/model_selection.md`, `notes/ai_use_log.md`
- 2026-10-31, OpenAI terms check, commit message rewrite, attribution setting (Sai's requests):
  - OpenAI terms (see the entry above): checked robots.txt on openai.com, platform.openai.com and developers.openai.com, then tried the Services Agreement, Terms of Use and Usage Policies on openai.com. All returned HTTP 403, and platform.openai.com's usage-policies link redirects to a 404. Nothing was quoted, no finding was made and no API call was made; recorded in notes/decisions.md.
  - Commit messages: listed the AI attribution trailer on all 19 commits and proposed plain subject-only messages, which Sai approved. Made a verified git bundle backup outside the repo, then rebuilt the 19 commits with `git commit-tree`: same trees, authors, committers and dates, messages only. Ran the checks and force-pushed with `--force-with-lease`. Added the old-to-new hash table to notes/decisions.md and updated the first-commit hash there. Logs and this file keep the old hashes.
  - Attribution setting: read the Claude Code settings docs and added `"attribution": {"commit": "", "pr": ""}` to Sai's personal settings file (%USERPROFILE%\.claude\settings.json, outside the repo). The installed version's schema rejected `false`. Added the commit-message line to CLAUDE.md. Committed and pushed at Sai's request.

**Files created or changed (commit message rewrite)**
- `CLAUDE.md`, `notes/decisions.md`, `notes/ai_use_log.md`; outside the repo: `%USERPROFILE%\.claude\settings.json`, `visa-rules-bench-backups\repo_before_rewrite_2026-10-31.bundle`
- 2026-10-31, dress rehearsal (pipeline test with models outside the main set): recorded Sai's reading of OpenAI's terms (gpt-6.1-sol cleared) in notes/decisions.md, notes/run_plan.md and notes/model_selection.md. Read Groq's gpt-oss-20b, rate-limit and reasoning pages and OpenAI's gpt-oss-20b card; added rehearsal-only entries qwen3-8b and gpt-oss-20b to evals/models.py. Ran evals/run_check.py on all 61 items: qwen3:8b × 4 conditions, gpt-oss-20b (Groq, 152K tokens) × bm25 and bm25_status. Logs in logs/rehearsal/, summaries in results/rehearsal/. Analysed the logs: no errors or unreadable replies; one scorer bug (Unicode hyphens); checked 5 items wrong everywhere against their source quotes (no item change proposed). Fixes proposed, not made. Not committed.

**Files created or changed (rehearsal)**
- `evals/models.py`; `notes/decisions.md`, `notes/run_plan.md`, `notes/model_selection.md`, `notes/ai_use_log.md`; new `logs/rehearsal/` (6 logs), `results/rehearsal/` (2 summaries)
- 2026-10-31, scorer fixes and false-premise rule (Sai's approved fixes): evals/scoring.py reads Unicode hyphens as "-", reads "once"/"twice" as numbers, and adds the strict false-premise score; evals/summarize.py re-scores saved replies with the current scorer, reports primary and strict scores side by side, drops "(run None)", and adds `--fp-sample` (40 false-premise replies, seed 20261101, CSV for Sai's hand check). New tests in evals/test_scoring.py and evals/test_summarize.py. Re-ran summarize.py on logs/rehearsal/ only (no model calls): c051 now correct, c009 now outdated. Found that no false-premise item has accepted_answers_old, so the strict score equals the primary one for now (reported to Sai; no item changed). Recorded the rule in notes/decisions.md. Committed and pushed at Sai's request.

**Files created or changed (scorer fixes)**
- `evals/scoring.py`, `evals/summarize.py`, `evals/test_scoring.py`, new `evals/test_summarize.py`; `notes/decisions.md`, `notes/ai_use_log.md`; `results/rehearsal/` (re-generated summaries, new fp_hand_check.csv)
- 2026-10-31, false-premise decision: recorded Sai's decision in notes/decisions.md (no accepted_answers_old for false-premise items; the PREMISE-line score is primary; the 40-reply hand check measures disagreement; the strict score stays in the code but is not used in the paper, identical to primary with current items). No code or item changed. Committed and pushed at Sai's request.

**Files created or changed (false-premise decision)**
- `notes/decisions.md`, `notes/ai_use_log.md`
- 2026-10-31, run_main.py rehearsal and scorer stress test (pipeline tests): added `--rehearsal` to evals/run_main.py (no main-set models, temporary freeze outside the repo, logs/rehearsal_main/); added the rehearsal-only qwen3-4b (evals/Modelfile.qwen3-4b, evals/models.py). Ran runs 1 and 2 (488 calls, local), hard-killed run 2 partway, tested the restart refusal, `inspect eval-retry` and skipping; checked the logs for duplicates and gaps; ran refusal tests against modified copies of items.csv and index/. Wrote evals/test_scoring_stress.py (43 cases, 7 differ). Re-scored logs/rehearsal/ (unchanged) and logs/rehearsal_main/ (found the interrupted log counted twice). Recorded in notes/decisions.md; fixes proposed, not made. Not committed.

**Files created or changed (run_main rehearsal)**
- `evals/run_main.py`, `evals/models.py`, new `evals/Modelfile.qwen3-4b`, new `evals/test_scoring_stress.py`; `notes/decisions.md`, `notes/ai_use_log.md`; new `logs/rehearsal_main/` (9 logs), `results/rehearsal_main/`
- 2026-10-31, fixes before the lock (Sai approved all): summarize.py reads only finished logs, stops on duplicate finished logs, warns above 10% parse failures; run_main.py gets a `resume` command (eval_retry with .env keys and JSON logs), refuses non-main-set models outside rehearsal, and makes 3 check calls before a local model's runs; scorer gets all 7 stress-test fixes. New tests in test_run_main.py, test_summarize.py and test_scoring_stress.py. Live rehearsal-mode tests with local models (qwen3:4b stopped by its check calls; qwen3:8b killed mid-run and resumed with the new command). Re-scored logs/rehearsal/ and logs/rehearsal_main/ (no model calls). Updated notes/run_plan.md (resume instructions), CLAUDE.md (folder layout) and notes/decisions.md. Committed and pushed at Sai's request.

**Files created or changed (fixes before the lock)**
- `evals/scoring.py`, `evals/summarize.py`, `evals/run_main.py`, `evals/models.py`, `evals/test_scoring.py`, `evals/test_scoring_stress.py`, `evals/test_summarize.py`, `evals/test_run_main.py`, `evals/Modelfile.qwen3-4b`; `CLAUDE.md`, `notes/run_plan.md`, `notes/decisions.md`, `notes/ai_use_log.md`; `logs/rehearsal_main/`, `logs/rehearsal_main_prechecks/`, `results/rehearsal/`, `results/rehearsal_main/`

## 2026-10-31: Paper and release prep (Sai's task list, approved plan)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Read the AIDA2J@JURIX2026 call and the Justice Technology Review author guidelines (robots.txt checked); summary in paper/venue_rules.md. Nothing in items/, evals/, scripts/, index/ or sources/ was changed; items.csv, index/ and sources/ were only read.
- Task 1: paper/main.tex (acmart sigconf, not anonymous) with drafting bullets as comments, taken from notes/ and items/schema.md; a \RESULT{name} macro that prints a red MISSING box until a value is defined in results_values.tex; paper/check_paper.py (fails on MISSING, TODO, "??", unknown citation keys or undefined references in main.log), tested on a scratch copy. LaTeX is not installed, so main.tex was not compiled; braces and environments were checked by script.
- Task 2: checked 14 references on arxiv.org, aclanthology.org, proceedings.neurips.cc and vals.ai; paper/refs.bib and paper/refs_check.md (status, links, how each differs from ours). 11 verified, 3 partly verified (Large Legal Fictions journal page, Xie et al. ICLR page, Datasheets CACM details), none not found. dl.acm.org (403) and openreview.net (challenge page) were blocked, and not worked around.
- Task 3: paper/fig_trap.tex (TikZ, no results), each fact traced to a file in sources/text/ or the saved eCFR version list; added to main.tex.
- Task 4: notes/expert_review/make_sheet.py picks 20 items (seed 20261101, all topics and rule statuses) and writes expert_sheet.csv and expert_sheet.md, with a keep-private line at the top. items.csv only read (SHA-256 unchanged, 185fe387…).
- Task 5: release/README.md, release/DATASET_CARD.md (Datasheets sections), release/prep_notes.md; canary GUID from uuid4; CC BY 4.0 for data, Apache-2.0 for code; not-legal-advice notice. Full license texts not added (sites not approved; never typed from memory).
- Updated the CLAUDE.md folder layout (Sai's OK) and added a decisions entry. One commit per task, each pushed to the private repo.

**Files created or changed (paper and release prep)**
- New: `paper/main.tex`, `paper/check_paper.py`, `paper/venue_rules.md`, `paper/refs.bib`, `paper/refs_check.md`, `paper/fig_trap.tex`, `notes/expert_review/make_sheet.py`, `notes/expert_review/expert_sheet.csv`, `notes/expert_review/expert_sheet.md`, `release/README.md`, `release/DATASET_CARD.md`, `release/prep_notes.md`
- Changed: `CLAUDE.md`, `notes/decisions.md`, `notes/ai_use_log.md`

## 2026-10-31: Vals AI check and first prose drafts (Sai's tasks 7 and 8)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Task 7: fetched the Vals AI report and its results page again (robots.txt checked) and searched their visible text and embedded script data for the postponement, injunction, Presidents' Alliance, court, litigation and related terms. Read two appendix images (both are charts of sites read). Neither page mentions the postponement; exact quotes and where they appear are in paper/refs_check.md. Nothing added to the paper.
- Task 8: drafted prose for 2 Related Work, 3 The Benchmark and 4 Method in paper/main.tex, each marked "% DRAFT by Claude Code, for Sai's review". Facts are only from notes/, items/schema.md, paper/refs_check.md and refs.bib; item counts by topic, type and status are a \RESULT placeholder table. Added an appendix label for the status labels. Introduction, Discussion, Conclusion and the statements are still bullets. Word counts: 382, 914 and 741 (not compiled; LaTeX is not installed).
- No changes to items/, evals/, scripts/, index/ or sources/.

**Files created or changed (Vals check, prose drafts)**
- `paper/refs_check.md`, `paper/main.tex`, `notes/ai_use_log.md`

## 2026-10-31: Vals AI evidence copies (Sai's request)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Saved dated copies of the two Vals AI pages read for the reference check, with retrieval time and SHA-256, in paper/evidence/vals_ai/ (README.md, manifest.csv). Both were byte-identical to the copies searched earlier the same day. Added `paper/evidence/** -text` to .gitattributes. Added the agreed sentence as a commented Discussion bullet in paper/main.tex. Recorded Sai's OK in notes/decisions.md.
- No changes to items/, evals/, scripts/, index/ or sources/.

**Files created or changed (Vals AI evidence)**
- New: `paper/evidence/vals_ai/README.md`, `paper/evidence/vals_ai/manifest.csv`, `paper/evidence/vals_ai/20261031T210908Z_can-ai-get-immigration-right.html`, `paper/evidence/vals_ai/20261031T210909Z_benchmarks-immigration.html`
- Changed: `.gitattributes`, `paper/main.tex`, `notes/decisions.md`, `notes/ai_use_log.md`

## 2026-10-31: Item counts table (Sai's request)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Wrote paper/make_item_counts.py, which reads items/items.csv (read only) and writes paper/tables/item_counts.tex: a booktabs table of items by topic, rule status and item type, for core, litigation and all (61). main.tex now inputs it in place of the item-counts placeholder and loads booktabs. Added the script, tables/ and evidence/ to the CLAUDE.md folder layout.

**Files created or changed (item counts table)**
- New: `paper/make_item_counts.py`, `paper/tables/item_counts.tex`
- Changed: `paper/main.tex`, `CLAUDE.md`, `notes/ai_use_log.md`

## 2026-11-01: Lock day checklist (Sai's request)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Wrote notes/lock_day.md, a step-by-step checklist for Nov 1. It uses only commands that already exist (run_check.py, fr_search.py, the five test files, validate_items.py, run_main.py checksum/freeze/run/resume, summarize.py) and the schedule in notes/run_plan.md. To get the expected outputs, ran the validator, `run_main.py checksum` and the tests, all read-only: 0 problems, items and index checksums as recorded, all tests pass. No code changed, and no freeze or model call made.

**Files created or changed (lock day checklist)**
- New: `notes/lock_day.md`; changed: `notes/ai_use_log.md`

## 2026-11-01: Independent item audit and approved fixes before the freeze (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code, with three subagents for the audit.

- Audit: three independent subagents (given only items.csv, schema.md and the saved sources) checked all 61 items as of 2026-10-26. Claude verified every quote they used, checked Federal Register and eCFR changes from Oct 26 to Nov 1, and saved the report to notes/audit_2026-11-01.md. No MUST FIX.
- Fixes approved by Sai, under a one-time exception to hard rule 1 recorded in notes/decisions.md:
  - Items: question rewording for c023, c097, c103, c104, c106 and c117; gold explanations for c082, c083 and c087; new source for c113. Each changed row has a dated notes line.
  - schema.md: the time_sensitive wording.
  - Scorer: negated old-answer matches no longer count as outdated, with tests.
  - Index: paragraph-level stale tags (sources/paragraph_tags.csv, build_index.py, test), then a rebuild and a backup zip outside the repo.
  - Regenerated the item counts table and the expert sheet. Updated lock_day.md, run_plan.md, the paper's Method numbers and the CLAUDE.md layout.
- Committed the gpt-6.1-sol check log from step 1 of the checklist (checked for the key first).
- No freeze made and no model called.

**Files created or changed (audit and fixes)**
- New: `notes/audit_2026-11-01.md`, `sources/paragraph_tags.csv`, `evals/test_paragraph_tags.py`, `logs/checks/2026-11-01T17-09-34-00-00_visa-bench_PWPRFAXEGKoJwVXSjqFPdZ.json`; outside the repo: `visa-rules-bench-backups\index_2026-11-01.zip`
- Changed: `.gitattributes` (paragraph_tags.csv stored byte for byte), `items/items.csv`, `items/schema.md`, `evals/scoring.py`, `evals/test_scoring.py`, `scripts/build_index.py`, `notes/corpus_tags_review.md`, `notes/expert_review/expert_sheet.csv`, `notes/expert_review/expert_sheet.md`, `paper/tables/item_counts.tex`, `paper/main.tex`, `notes/lock_day.md`, `notes/run_plan.md`, `notes/decisions.md`, `notes/ai_use_log.md`, `CLAUDE.md`

## 2026-11-01: Pre-lock checks and freeze commit (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Recorded Sai's browser check of the court docket in notes/decisions.md (no order changes the Sep 14 postponement). Claude fetched nothing.
- Ran lock_day.md step 3 (git status, the six test files, the validator, `run_main.py checksum`). All passed with the expected values.
- Checked items/items_freeze.json, which Sai made with the freeze command (items f5721433…, index 5dedb60a…, commit e8a385d, nothing uncommitted), then committed and pushed it.
- Recorded in decisions.md that the SEVP broadcast check was not completed, per Sai.
- No item, code or index change.

**Files created or changed (pre-lock checks and freeze)**
- Changed: `notes/decisions.md`, `notes/ai_use_log.md`; committed `items/items_freeze.json` (made by Sai's freeze command)

## 2026-11-01: Main runs, day 1 (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Ran lock_day.md step 5 after Sai's freeze, in Sai's order. Each was dry-run first; all calls went through evals/run_main.py, all condition logs ended "success", and nothing stopped or was resumed:
  - Groq day 1 (run 1, bm25 + bm25_status): gpt-oss-120b (started 17:57:01 UTC; 151,086 tokens) and qwen3.8-27b (18:15:09 UTC; 146,852 tokens).
  - qwen3.5-9b and gemma4-e4b (local, runs 1-3, all four conditions; check calls passed).
  - gpt-6.1-sol (runs 1-3, all four conditions; about 561K tokens in all).
- Ran evals/summarize.py for each model (results/main/<model>/summary.md). No sample errors, nothing skipped, and every log has the frozen index checksum.
- Checked every new file against the real .env values before committing: none found. The "sk-" matches in gpt-6.1-sol logs are inside OpenAI's encrypted reasoning blobs.
- New notes/hand_check.md (Nov 5 list): qwen3.5-9b gold c119 (parse failure) and gemma4-e4b bm25 c005 (hedge). Added a release note on the encrypted reasoning blobs.
- No item, code, index or log change.

**Files created or changed (main runs, day 1)**
- New: `logs/main/` (gpt-oss-120b, qwen3.8-27b, qwen3.5-9b, gemma4-e4b, gpt-6.1-sol), `logs/main_prechecks/` (qwen3.5-9b, gemma4-e4b), `results/main/` (5 summaries), `notes/hand_check.md`
- Changed: `notes/ai_use_log.md`, `release/prep_notes.md`, `CLAUDE.md`

## 2026-11-01: Results pipeline for the paper (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- New paper/make_results.py. It reads logs/main/ through summarize.py's load_rows (same re-scoring, skipped-log handling and index check) and writes:
  - four tables in paper/tables/: main_results (core split, as Sai chose), outdated, fix_test and by_status;
  - paper/figures/outdated.pdf and .png;
  - paper/results_values.tex.
- Stats: Wilson 95% intervals (runs pooled; the captions say so), and an exact two-sided McNemar test on the bm25 vs bm25_status pairs.
- Incomplete model x condition cells are printed and written as PARTIAL. check_paper.py now fails on PARTIAL and also scans paper/tables/.
- abstract-headline is left for Sai to write (Sai's choice).
- New paper/test_make_results.py (5 tests). It builds tiny logs in a temp folder from 3 real samples with hand-written replies; logs/ is only read.
- Added matplotlib 3.11.2 (approved by Sai), pinned in requirements.txt. numpy, inspect-ai and bm25s are unchanged.
- main.tex: the Results section now has \RESULT for the outdated table, the figure and the by-status table. No number was typed.
- Ran make_results.py on the Nov 1 logs: PARTIAL for gpt-oss-120b and qwen3.8-27b (Groq days 2-4 not run yet).

**Files created or changed (results pipeline)**
- New: `paper/make_results.py`, `paper/test_make_results.py`, `paper/tables/main_results.tex`, `paper/tables/outdated.tex`, `paper/tables/fix_test.tex`, `paper/tables/by_status.tex`, `paper/figures/outdated.pdf`, `paper/figures/outdated.png`, `paper/results_values.tex`
- Changed: `paper/check_paper.py`, `paper/main.tex`, `requirements.txt`, `CLAUDE.md`, `notes/ai_use_log.md`

## 2026-11-02: Groq day 2 (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Ran lock_day.md step 5, Groq day 2: run 2, bm25 + bm25_status, for gpt-oss-120b (started 22:41:41 UTC; 151,131 tokens) and qwen3.8-27b (started 22:59:53 UTC; 146,744 tokens). Both were dry-run first, both conditions ended "success", and nothing stopped or was resumed.
- Ran evals/summarize.py for both models. No parse failures, sample errors, skipped logs or hand-check replies. Checked the new files against the .env values before committing: none found.

**Files created or changed (Groq day 2)**
- New: 4 logs in `logs/main/gpt-oss-120b/` and `logs/main/qwen3.8-27b/`
- Changed: `results/main/gpt-oss-120b/summary.md`, `results/main/qwen3.8-27b/summary.md`, `notes/ai_use_log.md`

## 2026-11-03: 10-question expert sheet (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- New notes/expert_review/make_sheet_10.py, which writes expert_sheet_10.pdf: two pages, US Letter, with the keep-private line at the top of each page.
  - The 10 items are a subset of the 20 on the full sheet: c042 c043 c051 c069 c078 c083 c111 c113 c115 c119.
  - They use the same seed and keep the same mix: half of each topic and rule-status count, rounded by largest remainder, with at least 1 of each. Topics: STEM_OPT 4, F-1 2, and OPT, H-1B, EAD and cap_gap 1 each. Statuses: in_force 8, blocked 1, proposed 1.
  - The script stops if the pick ever changes.
- Readability version (Sai):
  - Arial at 10 pt (metrically the same as Liberation Sans). DejaVu Sans at 10 pt needed 3 pages.
  - Tick boxes, then a ruled comment line and one more ruled line under each question.
  - Each header shows "Answer as of 2026-10-26" (the prompt date) and, separately, "Source dated <as_of_date>". This is display only; items.csv is only read.
  - Calibri was dropped: in matplotlib 3.11 it renders only its ligatures.
- make_sheet.py: pick() takes the number of items (default 20). The regenerated 20-item sheet is unchanged.
- Polish (Sai):
  - Removed the page-2 footer line with the seed and SHA-256.
  - Added an "Easiest: just reply to my email ..." line under the instructions.
  - For c113, added an "Also:" line with USCIS Policy Manual Vol. 2, Part F, Ch. 5. The sentence is read from the saved snapshot: it's line 175 of the 2026-10-26 text, page "Current as of October 23, 2026", and not one of the 3 stale-tagged paragraphs.
  - To stay at 2 pages: the private line repeats at 9 pt on page 2, and spacing is slightly tighter. Text widths are now measured without font hinting, so wrapping matches the PDF.

**Files created or changed (10-question sheet)**
- New: `notes/expert_review/make_sheet_10.py`, `notes/expert_review/expert_sheet_10.pdf`
- Changed: `notes/expert_review/make_sheet.py`, `CLAUDE.md`, `notes/ai_use_log.md`

## 2026-11-03: Google Form script for the expert review (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- New notes/expert_review/make_form.py, which writes notes/expert_review/create_form.gs. That's a Google Apps Script that creates the form: "Expert check: AI and F-1/OPT rules (10 questions)".
  - It has the same 10 items and exactly the same text as expert_sheet_10.pdf; items.csv is only read.
  - The description has the private line, the PDF instructions and "About 5 minutes.". The "Easiest: reply to my email" line is left out (Sai).
  - Optional name, role and "thank you by name" questions come first. Then there's one section per question, with the text in the section description, a required Agree/Disagree/Unsure choice and an optional comment.
  - Settings: no email collection, no one-response limit (it would require sign-in), and a thank-you message.
- make_sheet_10.py: the instructions, header line and item fields are now shared (INTRO, header_meta, item_fields). The PDF regenerates byte for byte.
- Checks: Node parsed the script, and every section string was compared with the PDF's text source: identical.
- Read Google's Apps Script reference (approved by Sai; robots.txt allows it):
  - https://developers.google.com/apps-script/reference/forms/form
  - .../multiple-choice-item, .../page-break-item and .../paragraph-text-item
  - setRequireLogin is deprecated (and only for same-domain sign-in), so it isn't used.
- Not run: Sai runs it at script.google.com.

**Files created or changed (form script)**
- New: `notes/expert_review/make_form.py`, `notes/expert_review/create_form.gs`
- Changed: `notes/expert_review/make_sheet_10.py`, `CLAUDE.md`, `notes/ai_use_log.md`
- Follow-up (Sai): the form's private line now says "THIS FORM" instead of "THIS SHEET" (make_form.py only). The PDF is unchanged and regenerates byte for byte. create_form.gs changed in that one line.

## 2026-11-03: Official links on the expert sheet and form (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Added an "Official link:" line under each Source in expert_sheet_10.pdf and create_form.gs. This is display only; items.csv is only read.
  - eCFR: the dated page (`/on/<date the snapshot shows>/`) with the cited paragraph's anchor `#p-<paragraph>`. eCFR gives every paragraph that id, and its own pages link that way (e.g. `#p-655.64(a)(3)`).
  - All 9 anchors were found in our saved snapshots. The dates come from sources/manifest.csv actual_as_of, so c069 and c115's "current" source URLs became `/on/2026-10-22/` and `/on/2026-10-23/`.
  - In the form (and as the PDF link target), the fragment's parentheses are percent-encoded.
  - c083: the Federal Register document URL from items.csv.
  - c113 Also: the USCIS Policy Manual chapter URL, from the saved text file's header.
  - c119: "Court docket:" with the CourtListener docket URL recorded in decisions.md.
- The PDF has clickable links and is now 3 pages (2 no longer fit at 10 pt).
- New notes/expert_review/check_links.py, which reuses snapshot.py's PoliteSession and saves nothing. Results on 2026-11-03:
  - USCIS chapter: HTTP 200.
  - eCFR `/on/` pages: not fetched (robots.txt disallows them for scripts).
  - federalregister.gov: redirected to its CAPTCHA page, so the run stopped as the rules require.
  - CourtListener: robots.txt returned 403, treated as disallow all.
  - Those links need Sai's browser check.

**Files created or changed (official links)**
- New: `notes/expert_review/check_links.py`
- Changed: `notes/expert_review/make_sheet_10.py`, `notes/expert_review/make_form.py`, `notes/expert_review/create_form.gs`, `notes/expert_review/expert_sheet_10.pdf`, `CLAUDE.md`, `notes/ai_use_log.md`

## 2026-11-03: Expert sheet and form wording (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Both the PDF and the form (display only; items.csv only read):
  - New title: "Expert check: AI answers on US student and work visa rules (10 questions)".
  - New private line in sentence case, not bold: "Please keep these questions private until the paper is published, as they're part of an unreleased test set." The "Do not share it or paste it into any AI tool" line is gone.
  - The 20-item sheet keeps its own line.
- c083: a new "Also:" line with the first sentence of proposed 8 CFR 214.13(i)(1) (the school pays the one-time $70,000 fee). It's read from the saved FR 2026-20660 text and is on 91 FR 64600 by the saved page markers.
- c119: the court line is labelled "Court order (Presidents' Alliance v. DHS, D. Mass., Sep 14, 2026, ECF No. 51)". The script checks that the quote's file is court_order_doc51_2026-09-14.pdf.
- Form only:
  - Sections are titled "Question 1 of 10" ... "Question 10 of 10", with no item ids in the form. The mapping is kept in make_form.py.
  - "choose" instead of "tick", and "About 5 to 10 minutes."
- New check_quotes() runs before anything is written. All 13 quotes on the sheet are in their saved text files.
- The PDF is still 3 pages.

**Files changed (wording)**
- `notes/expert_review/make_sheet_10.py`, `notes/expert_review/make_form.py`, `notes/expert_review/create_form.gs`, `notes/expert_review/expert_sheet_10.pdf`, `notes/ai_use_log.md`

## 2026-11-04: Groq day 3 (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Ran lock_day.md step 5, Groq day 3: run 3, bm25 + bm25_status.
  - gpt-oss-120b: started 04:28:11 UTC, 151,113 tokens.
  - qwen3.8-27b: started 04:46:46 UTC, 146,891 tokens.
  - Both were dry-run first, both conditions ended "success", and nothing stopped or was resumed.
- Ran evals/summarize.py for both models (runs 1-3). No parse failures, sample errors, skipped logs or hand-check replies.
- Checked the new files against the .env values before committing: none found.
- Recorded Sai's browser check of the 6 expert-sheet links (2026-11-03): all loaded, with no CAPTCHA. The 4 eCFR links jumped to the cited paragraph, and the Federal Register and CourtListener pages opened at the top.

**Files created or changed (Groq day 3)**
- New: 4 logs in `logs/main/gpt-oss-120b/` and `logs/main/qwen3.8-27b/`
- Changed: `results/main/gpt-oss-120b/summary.md`, `results/main/qwen3.8-27b/summary.md`, `notes/ai_use_log.md`

## 2026-11-05: Groq day 4, main runs complete (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Ran lock_day.md step 5, Groq day 4: closed_book + gold, runs 1-3.
  - gpt-oss-120b: started 04:33:57 UTC (after its 24-hour gap), 179,603 tokens.
  - qwen3.8-27b: started 04:54:49 UTC, after 11:47 p.m. local as Sai set; 134,658 tokens. It ran alongside the end of gpt-oss-120b's run, since each model has its own Groq limits.
  - Both were dry-run first, and all 12 condition logs ended "success". Groq rate-limit retries happened, as expected; nothing stopped or was resumed.
- Ran evals/summarize.py for both models (all 4 conditions, runs 1-3). One parse failure: gpt-oss-120b closed_book run 1, c083 ("PREMIUMSE: TRUE"). It's added to notes/hand_check.md.
- Checked from the log headers: all 5 models have exactly 12 finished logs (runs 1-3 x 4 conditions), each with 61 samples and the frozen index 5dedb60a661b.
- Checked the new files against the .env values before committing: none found.

**Files created or changed (Groq day 4)**
- New: 12 logs in `logs/main/gpt-oss-120b/` and `logs/main/qwen3.8-27b/`
- Changed: `results/main/gpt-oss-120b/summary.md`, `results/main/qwen3.8-27b/summary.md`, `notes/hand_check.md`, `notes/ai_use_log.md`

## 2026-11-05: Final result tables and figure (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Ran paper/make_results.py on the complete logs/main/ (5 models x 4 conditions x 3 runs). It printed "complete", and no PARTIAL remains in the tables or results_values.tex.
- Regenerated paper/tables/ (main_results, outdated, fix_test, by_status), paper/figures/outdated.pdf and .png, and paper/results_values.tex. No number was typed by hand.
- check_paper.py: 1 problem left, abstract-headline (Sai writes it). The paper isn't compiled yet (no LaTeX on this laptop), so the main.log checks haven't run.

**Files changed (final results)**
- `paper/tables/main_results.tex`, `paper/tables/outdated.tex`, `paper/tables/fix_test.tex`, `paper/tables/by_status.tex`, `paper/figures/outdated.pdf`, `paper/figures/outdated.png`, `paper/results_values.tex`, `notes/ai_use_log.md`

## 2026-11-05: Figure order, abstract headline, hand-check sheet (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- paper/make_results.py:
  - Figure only: conditions ordered Closed book, BM25, BM25 + status, Gold; y-axis capped at 80. The script stops if a bar or interval would go above the cap; the highest is 72.9.
  - abstract-headline: generated with Sai's sentence pattern from the pooled blocked-status % correct (closed book 77/120, BM25 40/120, BM25 + status 90/120, so 64%, 33% and 75%, rounded to whole percent).
    - It's written only if the numbers go the way the sentence says, and only if every blocked item is a litigation item (the court-postponed rule).
    - No number was typed.
- paper/test_make_results.py: a new headline test, and the figure cap is passed in the tiny-folder tests. All 6 tests pass.
- Regenerated the figure and results_values.tex; the tables are byte-identical. check_paper.py: OK.
- Ran `evals/summarize.py --fp-sample`: 40 of 720 false-premise replies (seed 20261101), written to results/main/fp_hand_check.csv.
- New notes/make_hand_check_sheet.py, which writes notes/hand_check_sheet.md:
  - Part A: the 3 replies flagged in notes/hand_check.md, re-scored from their logs.
  - Part B: the 40 sampled replies.
  - Each entry has the question, the full reply, the gold answer, how it was scored, and a blank judgment line.

**Files created or changed (Nov 5 evening)**
- New: `notes/make_hand_check_sheet.py`, `notes/hand_check_sheet.md`, `results/main/fp_hand_check.csv`
- Changed: `paper/make_results.py`, `paper/test_make_results.py`, `paper/figures/outdated.pdf`, `paper/figures/outdated.png`, `paper/results_values.tex`, `CLAUDE.md`, `notes/ai_use_log.md`

## 2026-11-07: Hand-check judgments and summary (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Entered Sai's 43 judgments in notes/hand_check_sheet.md, worded as Sai gave them. For B29 and B32, both the first judgment (disagree) and the final one (agree) are recorded.
- Counted agreement from the filled-in sheet:
  - 42/43 overall.
  - Part A: 2/3.
  - Part B: 40/40 (17/17 scored correct, 23/23 scored wrong).
- The one disagreement is A2 (c005, gemma4-e4b, bm25, run 1). It's a hedge that was scored correct. It's reported as a known limitation; the scorer and the scores are unchanged.
- New results/main/hand_check_summary.md.
- Added a commented Limitations bullet in paper/main.tex.

**Files created or changed (Nov 7)**
- New: `results/main/hand_check_summary.md`
- Changed: `notes/hand_check_sheet.md`, `paper/main.tex`, `notes/ai_use_log.md`

## 2026-11-07: Full paper draft (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Drafted every section of paper/main.tex, each marked "DRAFT by Claude Code, for Sai's review":
  - abstract, introduction, results, discussion, limitations and conclusion;
  - the ethics, data availability and AI use statements;
  - the appendix: the status labels word for word from evals/visa_bench.py, and the outdated-rate table moved there for space.
- Tightened the Benchmark and Method drafts.
- paper/make_results.py writes more named values for the text, so no number in the results text is typed:
  - rule-status percentages and k/n;
  - per-model blocked-item counts;
  - unreadable replies;
  - BM25 retrieval counts;
  - run counts and ANSWER lines for the three example replies (c003 and c117 for gpt-6.1-sol, c107 for gpt-oss-120b).
  - It stops if BM25 passages differ between runs.
  - The tables and figure are byte-identical.
- paper/test_make_results.py has new checks, 7 tests in all, and all pass.
- check_paper.py: OK.
- Word count about 4,140 before the references. Not compiled; LaTeX isn't installed.

**Files changed (Nov 7, paper draft)**
- `paper/main.tex`, `paper/make_results.py`, `paper/test_make_results.py`, `paper/results_values.tex`, `notes/ai_use_log.md`

## 2026-11-07: Paper fixes, appendix, Overleaf zip (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- paper/main.tex:
  - Limitations: the two revised hand-check judgments are now mentioned.
  - Contribution 1: no current item is vacated.
  - The items table moved to the appendix; Section 3 points to it.
  - Data Availability: the released gpt-6.1-sol logs will have OpenAI's encrypted reasoning fields removed.
  - Appendix: the prompts and a model settings table.
- **Not done:** the footnote with the OpenAI model page URL. notes/model_selection.md records no model page URL for the knowledge cutoff, only the changelog URL (release date) and the data-use page, so I didn't add one rather than guess.
- New paper/make_appendix.py: writes tables/prompts.tex, the system prompt and each condition's user message made by calling user_message() with placeholders, and tables/models.tex, from evals/models.py and the Modelfiles.
- New paper/make_overleaf_zip.py: writes paper/overleaf_upload.zip, 13 files, drafting comments kept. It checks that every file the paper uses is in the zip.
- Recorded Sai's decision on the encrypted reasoning fields in notes/decisions.md and release/prep_notes.md step 8.
- check_paper.py: OK. About 4,170 words before the references; not compiled.

**Files created or changed (Nov 7, fixes)**
- New: `paper/make_appendix.py`, `paper/make_overleaf_zip.py`, `paper/tables/prompts.tex`, `paper/tables/models.tex`, `paper/overleaf_upload.zip`
- Changed: `paper/main.tex`, `notes/decisions.md`, `release/prep_notes.md`, `CLAUDE.md`, `notes/ai_use_log.md`

## 2026-11-07: gpt-6.1-sol knowledge cutoff footnote (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- With Sai's OK, made one polite lookup on developers.openai.com through scripts/snapshot.py's PoliteSession. The host was added for that run only; snapshot.py is unchanged. Each request read robots.txt first (allowed), waited at least 1 s, and sent the contact User-Agent.
  1. The changelog URL already in the notes. It redirected to /api/docs/changelog and doesn't state a cutoff, but it links to the model page.
  2. The linked model page, https://developers.openai.com/api/docs/models/gpt-6.1-sol. It states "Apr 30, 2026 knowledge cutoff".
- The pages were saved only in the session scratchpad, not in sources/.
- paper/main.tex: a footnote with that wording and URL.
- notes/model_selection.md: the URL is recorded.
- Rebuilt paper/overleaf_upload.zip. check_paper.py: OK.

**Files changed:** `paper/main.tex`, `paper/overleaf_upload.zip`, `notes/model_selection.md`, `notes/ai_use_log.md`

## 2026-11-07: Independent cross-check of the paper (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code, with one general-purpose subagent. The subagent hadn't seen this chat and didn't write the paper.

- The subagent reviewed paper/main.tex at commit a1f2bd2 and wrote notes/paper_crosscheck.md: 10 MUST FIX, 20 SHOULD FIX, 17 FYI.
- It changed no other file.
- It re-ran make_results.main() into a scratch folder. The output matched the paper's values, tables and figure byte for byte.
- Web: only arxiv.org/robots.txt and arxiv.org/abs/2607.24449; no government sites.
- None of the findings is applied yet; that's for Sai to decide.

**Files created or changed:** `notes/paper_crosscheck.md` (new), `notes/ai_use_log.md`

## 2026-11-07: Cross-check fixes (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- paper/make_results.py:
  - Old and not-in-force answers by item group, per model and pooled, with counts: tables/nonoperative.tex (replaces outdated.tex) and figures/nonoperative.pdf/.png (blocked items; replaces outdated.pdf/.png).
  - Blocked-rule retrieval split into the Federal Register and the eCFR.
  - Citation classes of the BM25 non-operative answers on blocked items.
  - Run dates (UTC).
  - Hand-check counts read from notes/hand_check_sheet.md.
- paper/test_make_results.py: 9 tests, all pass.
- paper/main.tex: applied fixes 1-9 from Sai's list and the SHOULD FIX items in notes/paper_crosscheck.md, except item 15 (the AI Use Statement, which Sai said not to change yet). Also some FYI style items: long sentences, repeated openers, each model's own p value, Abtout wording, min-p.
- paper/fig_trap.tex: the trap box names the final rule and the eCFR.
- Recorded the terms in notes/decisions.md.
- Rebuilt paper/overleaf_upload.zip. check_paper.py: OK.

**Files changed:** `paper/make_results.py`, `paper/test_make_results.py`, `paper/results_values.tex`, `paper/tables/nonoperative.tex` (new), `paper/figures/nonoperative.pdf/.png` (new), `paper/tables/outdated.tex` and `paper/figures/outdated.pdf/.png` (removed), `paper/main.tex`, `paper/fig_trap.tex`, `paper/overleaf_upload.zip`, `CLAUDE.md`, `notes/decisions.md`, `notes/ai_use_log.md`

## 2026-11-08: Full author name (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Changed the author name from "Sai Mahadasa" to "Sai Subrahmanyam Mahadasa" in paper/main.tex (\author), release/README.md (Contact) and release/DATASET_CARD.md (creator and maintainer). The email and git history are unchanged.
- No LICENSE, CITATION.cff or pyproject file exists. The root README has no author line. refs.bib author fields are other people's papers.
- Rebuilt paper/overleaf_upload.zip. check_paper.py: OK.

**Files changed:** `paper/main.tex`, `paper/overleaf_upload.zip`, `release/README.md`, `release/DATASET_CARD.md`, `notes/ai_use_log.md`

## 2026-11-08: Compile fixes and 5-page fit (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code.

- Installed MiKTeX with winget, with Sai's OK; there's no Tectonic package on winget. Compiled paper/main.tex locally with pdflatex and bibtex, builds in the session scratch folder.
- **Figure 1:** renamed the TikZ style step to event, since step is a TikZ key. Set each box's total width to fit \columnwidth. The wording and dates are unchanged.
- **Missing Table 5 and undefined tab:items:** acmart's last-page balancing dropped the float. Fixed with the class option balance=false.
- **Appendix prompts:** italic typewriter text came from the run-in \paragraph heading. paper/make_appendix.py now writes a plain italic title line, and tables/prompts.tex is regenerated.
- **Gebru:** volume 64, number 12, pages 86--92 and DOI 10.1145/3458723 from Crossref (one polite request). Updated refs.bib and refs_check.md.
- **Keywords and CCS:** keywords and two \ccsdesc lines added. The CCSXML block isn't added; the official IDs weren't available to verify.
- **Body cut to 5 pages:** details moved to a new Appendix A; Related Work and repeated Introduction and Conclusion sentences tightened. \emergencystretch 1em removed the two overfull lines.
- **Compiled result:** 9 pages. References start on page 5, right column, 86% down; the body's last line is 83% down that column. No errors, overfull boxes, undefined references or font warnings. The only BibTeX notes are "empty address" for the three NeurIPS entries.
- check_paper.py (with the compile log): OK. Rebuilt paper/overleaf_upload.zip.

**Files changed:** `paper/main.tex`, `paper/fig_trap.tex`, `paper/make_appendix.py`, `paper/tables/prompts.tex`, `paper/refs.bib`, `paper/refs_check.md`, `paper/overleaf_upload.zip`, `CLAUDE.md`, `notes/decisions.md`, `notes/ai_use_log.md`

## 2026-11-08: Table 5 cause, Xie and Dahl references, appendix spacing (Sai)

**Tool:** Claude Code (Claude Opus 5.5), in VS Code. The browser checks of Overleaf, Crossref, the OUP page and OpenReview were done with Claude in Chrome on 2026-11-08.

- paper/main.tex:
  - Added \clearpage before \end{document}. acmart's \AtEndDocument hook runs \balance before the final \clearpage, and balance.sty can drop floats still waiting then; that's how Table 5 was lost. I confirmed the hook in acmart.cls (v2.20 locally).
  - balance=false is kept, with a reworded comment: it stops acmart loading balance.sty, and Overleaf lists it as an unused global option. The local log also shows that warning, and balance.sty is not loaded.
- paper/refs.bib: xie2023chameleon is now @inproceedings, ICLR 2024 (The Twelfth International Conference on Learning Representations), with the OpenReview URL. The arXiv eprint, doi, howpublished and note fields are removed; the key, authors and title are unchanged.
- paper/refs_check.md:
  - Xie: VERIFIED (OpenReview, checked in browser).
  - Dahl: VERIFIED (Crossref + OUP page, checked in browser). It matched on every field.
- paper/make_appendix.py: \par\addvspace{\smallskipamount} instead of \smallskip; tables/prompts.tex regenerated.
- **Compile (MiKTeX):** 9 pages; References on page 5, right column, 86% down. Tables 1-6 all present, no "??", no overfull boxes or undefined references.
- **Warnings left:**
  - "Unused global option(s): [balance=false]";
  - acmart's "ACM reference format is mandatory", because printacmref=false is kept;
  - BibTeX: empty address for the guha, kasai and reuel entries; empty publisher, empty address and missing pages for xie.
- check_paper.py (with the compile log): OK. Rebuilt paper/overleaf_upload.zip.

**Files changed:** `paper/main.tex`, `paper/refs.bib`, `paper/refs_check.md`, `paper/make_appendix.py`, `paper/tables/prompts.tex`, `paper/overleaf_upload.zip`, `notes/ai_use_log.md`

## 2026-11-08: Fixes from a strict review (Sai)

**Tools:** the review was done by Claude in Chrome on 2026-11-08; the fixes by Claude Code (Claude Opus 5.5), in VS Code.

- paper/main.tex:
  - \acmConference for AIDA2J @ JURIX 2026, with empty \acmDOI and \acmISBN; printacmref=false and \setcopyright{none} kept.
  - The "AI.." heading fixed.
  - Abstract: hand-written labels; "core" defined; whole percents.
  - "Blocked" defined once in the Introduction, with "postponed" for the court's action. The court order says both "POSTPONED" and "preliminarily enjoined", so "enjoined" stays where it describes the order.
  - The eCFR described as "authoritative but unofficial", its own words.
  - One case-number form, No. 1:26-cv-13799, also in Figure 1.
  - An acronym footnote.
  - RQ tags on the Results paragraphs.
  - The expert-check sentence removed; the new hand-check wording.
  - A BM25-only limitation.
  - The Ethics robots.txt sentence.
  - The GitHub URL in Data Availability.
  - Run dates moved to Appendix C, and the scoring rules and item fields to Appendix A.
  - The "?." after titles fixed with expl3.
  - The Examples, RQ1 and "Our setting" text tightened.
- paper/make_results.py:
  - A Pooled row in Table 1, and whole-percent pooled values.
  - The new headline wording.
  - Status names as in Table 5.
  - The appendix tables blocked_models and blocked_items; blocked-drop-count is 5 of 5 models.
  - A generated Bonferroni sentence: threshold 0.01, all four significant results remain.
  - run-date-range, and handcheck-revised-word.
  - Table 3 as one column.
  - The figure in Linux Libertine with larger text. 9 tests, all pass.
- paper/make_appendix.py: \mbox around each sampling pair, so presence_penalty doesn't break.
- paper/fig_trap.tex: "(as of Oct 26, 2026)", the full case number, and the caption without "the figure shows no results".
- paper/refs.bib and paper/refs_check.md:
  - The duplicate arXiv howpublished lines removed.
  - Magesh is now the journal version: J. Empirical Legal Studies 22(2), 216-242 (2025), DOI 10.1111/jels.12413.
  - New, both verified on Crossref and cited in one Related Work sentence:
    - governatori2010changing: Logic Journal of IGPL 18(1), 157-194, DOI 10.1093/jigpal/jzp075.
    - palmirani2006timemodel: Electronic Government, LNCS, 207-218, DOI 10.1007/11823100_19.
  - Lookups: Crossref only. I read its API spec at /swagger-docs before using the query parameter. DBLP answered with an Anubis bot check, which I didn't work around. One DOI tried from memory was a different paper and was dropped.
- **Compiled (MiKTeX):** 9 pages. References on page 5, right column, 82% down. Tables 1-8 and Figures 1-2 present, no "??", no overfull boxes or undefined references.
- check_paper.py: OK. Rebuilt paper/overleaf_upload.zip.

**Files changed:**
- Changed: `paper/main.tex`, `paper/fig_trap.tex`, `paper/make_results.py`, `paper/test_make_results.py`, `paper/make_appendix.py`, `paper/results_values.tex`, `paper/tables/*.tex`, `paper/figures/nonoperative.pdf/.png`, `paper/refs.bib`, `paper/refs_check.md`, `paper/overleaf_upload.zip`, `notes/ai_use_log.md`
- New: `paper/tables/blocked_models.tex`, `paper/tables/blocked_items.tex`

## 2026-11-08: Fixes from a check of the Overleaf build (Sai)

Sai's check of the newest Overleaf build listed 16 small issues; Claude Code (Claude Opus 5.5) fixed them.
- **Figure 2:** drawn at its printed size (column width 241.14 pt, 1.8 in high) with 8 pt text, so LaTeX no longer shrinks it. Measured in the PDF: all labels 8.0 pt, placed at scale 1.0.
- **References:** the arXiv DOI dropped from shportun, abtout and lou, so each arXiv number prints once. Governatori and Rotolo with full first names (Sai's instruction; Crossref gives initials). Palmirani and Brighi: full EGOV 2006 proceedings title, editors, series and location from Crossref (works/10.1007/11823100). Crossref gives no LNCS volume, so 4084 is not added. refs_check.md updated.
- **Text (main.tex):**
  - abstract names the hand-written labels once;
  - c107 kept once in Results and once in Discussion;
  - the core-accuracy paragraph has no RQ tag;
  - the visa-terms footnote is on F-1 and adds cap-gap and ICE (wording from the USCIS page title and the 2008 rule title);
  - the page-1 eCFR sentence is split;
  - "modeled";
  - Ethics names court filings as saved by hand;
  - contributions say "checked by the author" and drop "vacated".
- **make_results.py:**
  - blocked-drop-every ("every model") is written only when every model's blocked accuracy fell with BM25; otherwise the \RESULT prints MISSING and check_paper fails (test added);
  - dates as "November 1 to 5, 2026";
  - the Table 3 header is "BM25 + status", with a shorter caption.
- **make_appendix.py:** the sampling cell in Table 4 is ragged right.
- **Appendix layout:** Table 4 is input earlier so it prints with Appendix C, and Table 5 is [!h] under the Appendix D heading.
- **Space:** moved the validator's design rules to Appendix A and merged one Results sentence, so the body stays within 5 pages.
- **Compiled (MiKTeX):** 8 pages. References on page 5, right column, 76% down. check_paper.py OK with the compile log; tests pass; Overleaf zip rebuilt.

**Files changed:** `paper/main.tex`, `paper/make_results.py`, `paper/test_make_results.py`, `paper/make_appendix.py`, `paper/results_values.tex`, `paper/tables/fix_test.tex`, `paper/tables/models.tex`, `paper/figures/nonoperative.pdf/.png`, `paper/refs.bib`, `paper/refs_check.md`, `paper/overleaf_upload.zip`, `notes/ai_use_log.md`

## 2026-11-08: Data-driven checks for the other "every model" claims (Sai)

Claude Code (Claude Opus 5.5) did the following.
- paper/make_results.py: a helper every_model() writes "every model" only when a claim holds for all models with complete cells; otherwise the value is left out, the text prints MISSING and check_paper fails. Three new values:
  - core-bm25-up-every: BM25 core accuracy above closed book;
  - nonop-blocked-bm25-up-every: BM25 raised non-operative answers on blocked items;
  - fix-more-every: labels fixed more than they broke.
- paper/main.tex uses them in place of the typed "every model"; no typed "every model" is left.
- paper/test_make_results.py:
  - a unit test of the helper (all hold, one fails, one missing, one incomplete, no models);
  - the fixture test asserts the two claims that fail there are absent and the fix claim is present.
  - 10 tests pass.
- All four values hold on the main-run logs. Compiled: 8 pages; References on page 5, right column, 76% down. check_paper.py OK with the compile log; Overleaf zip rebuilt.

**Files changed:** `paper/make_results.py`, `paper/test_make_results.py`, `paper/main.tex`, `paper/results_values.tex`, `paper/overleaf_upload.zip`, `notes/ai_use_log.md`

## 2026-11-09: Strict review: analyses, related work, wording, references (Sai)

Claude Code (Claude Opus 5.5) did the following.

**Analyses (generated by paper/make_results.py from logs/main):**
- c117 split: blocked accuracy without c117 is 73.3% closed book, 38.1% BM25, 88.6% gold and 71.4% with labels, against 64.2%, 33.3%, 90.0% and 75.0% with it. So without c117, labels do not beat closed book; the abstract and Results now say so.
- Item-level McNemar (majority of 3 runs), BM25 vs BM25 + status:
  - all items: only gpt-oss-120b has p < 0.05 (0.039);
  - blocked items: no model (smallest p = 0.062).
- Reply-level blocked-only test: p < 0.05 for gpt-oss-120b, qwen3.8-27b and gpt-6.1-sol.
- "Significant" wording replaced. The Bonferroni sentence was dropped from the text (it holds on pooled replies only).
- Net change by status: blocked 50 fixed and 0 broken; proposed 14 and 0; in force 12 and 12. c117, c003 and c118 gave 36 of the 50 blocked fixes; c107 gave 3 of the 12 broken.
- No court filing reached BM25's top five for any item.
- Always-FALSE baseline: all 12 false-premise items would be right. Twins are scored on ANSWER only, and models said FALSE on 5.0% of twin replies (36/720).

**Checks from the repo:**
- Label freeze: STATUS_LABELS was committed in b10029d (2026-10-30) with no later change. All 15 bm25_status logs record labels_version 2026-10-30 with identical texts. The tag files were last changed in 6cd2271 (2026-11-01 12:42 -05:00), before the freeze 715b20e (12:56).
- Gold snapshot: all 38 items with the 2025-12-01 eCFR cite 214.2(f). Every (f) paragraph that differs in the 2026-10-22 snapshot is tagged blocked_text, and the other amendments (including FR 2026-02131's (h)(6)(xvi)) did not change (f). No item is affected.
- Court order: ECF No. 51 rests on 5 U.S.C. 705 and postpones the whole Final Rule. The memorandum (ECF No. 50) chose nationwide relief over a party-only order.

**References:**
- Three new arXiv references verified (2608.09393, 2605.23497, 2611.03576).
- LegalBench authors taken from arXiv (NeurIPS page timed out).
- Daumé III format fixed; the lou and abtout notes fixed.
- Palmirani title confirmed; refs_check.md updated.

**Text:** abstract, Related Work positioning, footnote, trap-answer definition, "blocked" terms, "vacated" removed from the body and from Table 5, Limitations, Conclusion scope. Provider terms and the canary string moved to Appendix C.

**Generated:**
- Figure 2 in table order, with ticks 0/50/100 and items and replies in the caption.
- "3,660" and "4,000".
- Tests: 10, all pass.

**Compiled:** 9 pages. **The body does not fit: References start on page 6, left column, 51% down.** Cuts were proposed to Sai and not made. check_paper OK; Overleaf zip rebuilt.

**Files changed:** `paper/main.tex`, `paper/fig_trap.tex`, `paper/make_results.py`, `paper/test_make_results.py`, `paper/make_appendix.py`, `paper/make_item_counts.py`, `paper/results_values.tex`, `paper/tables/*.tex`, `paper/figures/nonoperative.pdf/.png`, `paper/refs.bib`, `paper/refs_check.md`, `paper/overleaf_upload.zip`, `notes/ai_use_log.md`

## 2026-11-09: Five cuts to fit the body in 5 pages (Sai)

Claude Code (Claude Opus 5.5) applied the five cuts Sai approved, with Sai's conditions.

1. **Footnote:** keeps F-1, OPT, STEM OPT, cap-gap, H-1B and EAD. The other terms moved to a "Terms" paragraph at the start of Appendix A: duration of status, DSO, USCIS, ICE, SEVP, FR/FR Doc., D. Mass., ECF No., preliminarily enjoined.
2. **Litigation slice:** keeps one clause, that under 5 U.S.C. 705 the order postponed the whole rule with nationwide relief. The memorandum detail (ECF No. 50) and the December 2025 snapshot explanation (generated count of 38 items) moved to Appendix A.
3. **Models and runs:** context length, sampling, thinking, reasoning effort and retry details moved to Appendix C.
4. **Related Work:** the first two paragraphs shortened; the version-vs-status paragraph kept whole.
5. **Sections 3.1 and 3.2:** merged into "Sources and items". The two Discussion paragraphs on labels merged into one.

Also: the always-FALSE clause now says models said FALSE on only 5.0% (36/720) of twin replies (generated).

Ethics and Data Availability were not shortened.

**Compiled:** References start on page 5, right column, 73% down, with 14 lines spare (measured from the PDF baselines). Tests pass, check_paper OK, Overleaf zip rebuilt.

**Files changed:** `paper/main.tex`, `paper/overleaf_upload.zip`, `notes/ai_use_log.md`

## 2026-11-11: Extra fixes from a second review (Sai)

Claude Code (Claude Opus 5.5) did the following.

**make_results.py (all generated; 11 tests pass):**
- One condition order everywhere (Closed book, BM25, BM25 + status, Gold) for every table and Figure 2.
- New sentences:
  - non-operative answers with BM25 + status are "the same as closed book (19.2%, 23/120 in both)";
  - core accuracy unchanged with labels for gemma4-e4b (85.5%) and gpt-6.1-sol (100.0%);
  - c120's gold drop: 6 of 15 Gold replies accepted the false premise, and all 6 answered with the program extension in the gold paragraph 8 CFR 214.2(f)(7)(i) and cited it. The sentence is written only if every such reply matches.
- Reserve count from items/candidates.csv: 64 unreviewed drafts; items.csv has no reserve rows.
- p written as "< 0.001".
- Figure 2: ticks 0/25/50/75/100; legend in bar order (row-wise), in a strip at the bottom; caption "8 blocked items, 24 replies per bar (3 runs pooled; 23 or 24 in the required format)".
- Table 5 column "Blocked"; Table 3 caption shorter.

**main.tex:**
- "Blocked items" defined once as the litigation slice and used throughout.
- Condition names (Closed book, BM25, BM25 + status, Gold) mapped once to their code names.
- c117 noted as the exception to "labels state only status", in Conditions and Limitations.
- Gold for blocked items includes the court-order passages.
- Changed-rule (4 items) and proposed false-premise (3 items) results hedged, in Results and Discussion.
- "Stated knowledge cutoff predates the rule".
- "Trap answer" only for non-false-premise blocked items.
- Outdated sources the same in 4.1 and Appendix A (the Study in the States OPT page, and three Policy Manual paragraphs).
- New rulemaking footnote (Federal Register, proposed and final rules, effective date, 8 CFR, preliminary injunction, section 705).
- No sentence starts with a model name; the "deployed system" sentence is split.
- The repeated robots.txt sentence removed from Appendix A.
- Ethics and Data Availability shortened (same facts); Limitations wording tightened.

**refs.bib:** "(FreshQA)" note on FreshLLMs.

**Compiled:** References start on page 5, right column, 85% down; 5.3 lines spare. check_paper OK; Overleaf zip rebuilt.

**Files changed:** `paper/main.tex`, `paper/make_results.py`, `paper/test_make_results.py`, `paper/make_item_counts.py`, `paper/refs.bib`, `paper/results_values.tex`, `paper/tables/*.tex`, `paper/figures/nonoperative.pdf/.png`, `paper/overleaf_upload.zip`, `notes/ai_use_log.md`

## 2026-11-11: Final text fixes on branch final-text-fixes (Sai)

Claude Code (Claude Opus 5.5) made Sai's 16 final text fixes on a new branch. Not pushed; waiting for Sai's approval of the diff.

**Abstract and Results:**
- New two-sentence c117 headline (generated). Abstract subject fixed.
- Model ranking words removed.
- BM25 blocked accuracy without c117 added (38.1%, 40/105).
- c120's question given in half a clause (generated sentence).
- Merged parentheses for the labels-vs-closed-book sentence.

**Generated values:**
- Twins' PREMISE-line accuracy: 95.0% (684/720).
- Hand-check agreement on first judgments: 40 of 43 (42 after the second reading).
- Table 3 caption says the tests are descriptive and not corrected for multiple testing.
- Figure 2 caption restores "replies that give the blocked rule as if in force"; figure text is now 9 pt.

**Wording:**
- Footnote 2 again defines STEM, USCIS, ICE and SEVP (removed from the Appendix A Terms).
- Ethics restores "no human subjects" and "items, prompts and logs".
- RQ3 wording; "not only date"; citations in place of "(Section 2)"; FiscalQA Pro description.
- Lou sentence; "On a blocked item with a trap answer"; twins scored on the ANSWER line.
- "holds 53"; "Title 8"; "final rule".
- Long sentences in 3.2, 4.4 and the Conclusion split; "Our results suggest" kept once (Conclusion).
- Data Availability sentence split.
- Wordy or repeated sentences in Results, Methods and Discussion tightened to keep the body on page 5.

**refs.bib:** title case made consistent; "(FreshQA)" after the FreshLLMs title (noted in refs_check.md as not part of the official title).

**Checked:** c107's "outdated agency page" is the Study in the States F-1 OPT page tagged stale, the same page Appendix A names.

**Compiled:** the body ends at the bottom of page 5 (0 lines spare); References start at the top of page 6. Tests and check_paper pass.

**Files changed:** `paper/main.tex`, `paper/make_results.py`, `paper/test_make_results.py`, `paper/refs.bib`, `paper/refs_check.md`, `paper/results_values.tex`, `paper/tables/fix_test.tex`, `paper/figures/nonoperative.pdf/.png`, `notes/ai_use_log.md`

**2026-11-12, writing pass (same branch, not pushed):** Claude reviewed the writing of a local build (no Overleaf access) and applied the suggestions Sai chose, keeping every fact, number, citation and hedge.
- Removed: the empty "These answers guide…" sentence, the restated "they count as wrong", and the twins' "was right in 95.0%". The logs show all 720 twin replies have a PREMISE line (684 TRUE, 36 FALSE), so 95.0% only restated 5.0%.
- Reworded: the Introduction opener, "third answer", the Related Work triplet, the c117 label sentence, the eCFR trap, the BM25 closer, the c107 sentence and the Conclusion closer.
- Generated sentences reworded in make_results.py: the abstract headline and the c120 Gold sentence.
- Kept the "Search can bring back…" paragraph heading.
- Compiled: the body ends on page 5 with 5.1 lines spare; References start on page 5 at 85% down. 11 tests and check_paper pass.
- Sai set the Introduction opener to "One rule shows the problem." and approved the branch; committed and pushed to final-text-fixes, and the Overleaf zip was rebuilt.

## 2026-11-13: Merge to master and strip drafting comments (Sai)

Claude Code (Claude Opus 5.5) fast-forwarded master to 2a848ea and pushed it (no pull request; final-text-fixes kept). It then removed drafting comments from `paper/main.tex` (53 lines: "DRAFT by Claude Code" markers, per-section fact sources, working title and affiliation notes, the CCS and "still to add" notes, CLAUDE.md and check_paper notes) and `paper/fig_trap.tex` (24 lines of source notes). It kept the LaTeX workaround notes and the `% check_paper: allow` marker that check_paper.py needs. The rebuilt PDF has the same 9 pages, identical pdftotext output (plain and layout), and identical page images; the body still ends on page 5. check_paper and the 11 tests pass. The Overleaf zip was rebuilt so it no longer carries the old comments.

**Files changed:** `paper/main.tex`, `paper/fig_trap.tex`, `paper/overleaf_upload.zip`, `notes/ai_use_log.md`

## 2026-11-13: Final PDF checks and release folder (Sai)

Claude Code (Claude Opus 5.5) did steps 3 and 4 of the submission plan.
- **PDF checks:** all fonts embedded (one Type 3 font, from the matplotlib figure); size 553 KB, 9 pages. The PDF Info dictionary had no Author, so `paper/main.tex` now sets it with `\pdfinfo`, and `\pdfsuppressptexinfo=-1` leaves out the pdfTeX banner and the figure's Matplotlib info. Text and page images are unchanged. The paper's GitHub URL matches the repo name. Copied to `paper/submission/Mahadasa_AIDA2J2026_visa_rules.pdf` and committed.
- **Release readiness:** scanned all 699 blobs in the git history. No API key or .env value was found, apart from the public contact email; no .env or logs/private file was ever committed. Found raw NVIDIA replies in 3 check logs, encrypted reasoning in the gpt-6.1-sol logs, the expert sheet in notes/expert_review/, and the local home path in 8 logs and 4 notes. Sai chose a clean copy over a history rewrite.
- **Repo:** renamed on GitHub to saiMahadasa/visa-rules-bench-private (still private); the local origin remote now points to it.
- **Release folder** (outside the repo, not public yet), built from tracked files only:
  - README.md and DATASET_CARD.md from release/, without their draft comments. The card's counts match the frozen items.csv.
  - LICENSE (Apache-2.0) and LICENSE-DATA (CC BY 4.0), fetched politely from apache.org and creativecommons.org with Sai's OK.
  - gpt-6.1-sol logs with every encrypted_content field and the ciphertext in redacted reasoning parts removed; scores and replies unchanged.
  - logs/nvidia_check_scores.csv (scores only) in place of the 3 NVIDIA check logs.
  - The home path replaced with <USER_HOME>.
  - Regenerating the paper's values from the released logs gives the same 507 values and the same 6 tables.
- Left out: notes/ (except this log), notes/expert_review/, release/prep_notes.md, paper/evidence/, items/candidates.csv, PROMPT_session1.md, logs/checks, logs/private, .env.

**Files changed:** `paper/main.tex`, `paper/overleaf_upload.zip`, `paper/submission/Mahadasa_AIDA2J2026_visa_rules.pdf`, `notes/ai_use_log.md`

## 2026-11-13: Public release and court-status check (Sai)

Claude Code (Claude Opus 5.5) finished steps 5 and 6 of the submission plan.
- **Release docs:** release/README.md and release/DATASET_CARD.md now match the paper.
  - bm25_status: checked evals/visa_bench.py STATUS_LABELS (7 labels, each 2 or 3 sentences on one line). The paper's "two or three sentences" is right, so only the README changed.
  - README: added logs/, paper/, paragraph_tags.csv, ai_use_log.md and the license files to the layout table; put the conditions in the paper's order; named LICENSE and LICENSE-DATA in the Licenses section.
  - Card: replaced "An outside expert review of 20 items is planned" with the paper's limitations wording. The corpus list now matches Section 4.1, and the "not distributed" line now includes the encrypted reasoning fields.
  - .env.example has only an empty CONTACT_EMAIL.
- **Public repo:** the release folder got one commit, "Initial public release" (675f432), pushed to the new public repo saiMahadasa/visa-rules-bench and tagged v1.0-aida2j. Push protection did not block the push. GitHub opened secret-scanning alert #1 for the Google API key that USCIS embeds in its saved Policy Manual pages; it is left for Sai to dismiss as a false positive. The repo loads without logging in (HTTP 200), and visa-rules-bench-private is still private (HTTP 404 without auth).
- **Court status check** (no paper edits):
  - No Federal Register document since 2026-10-26 mentions 2026-14439 or amends 8 CFR 214 (official API, scripts/fr_search.py).
  - No stay pending appeal and no First Circuit ruling. The government moved on 2026-11-03 to hold No. 26-2112 in abeyance for 30 days; it was not confirmed whether that was granted.
  - In the district court, the cross-motions for summary judgment were fully briefed on 2026-11-02, with no ruling as of the Clearinghouse page updated 2026-11-13.
  - CourtListener, Justia and presidentsalliance.org returned HTTP 403 to automated fetches; nothing was done to get around this.

**Files changed:** `release/README.md`, `release/DATASET_CARD.md`, `notes/ai_use_log.md`

## 2026-11-27: v1.1 re-run, steps 1 and 2 (Sai)

Claude Code (Claude Opus 5.5) started the December v1.1 re-run on a new local branch, v1.1 (not pushed).
- **Step 1:** summarized the v1.0 method and finding.
- **Step 2:** re-checked the facts from official sources and saved them in `v1.1/ground_truth.md`.
  - No Federal Register document since 2026-10-26 mentions 2026-14439 or amends 8 CFR 214.
  - The eCFR version history shows a substantive 214.2 amendment dated 2026-11-17.
  - The eCFR current page hit a CAPTCHA, so Claude stopped.
  - SEVP pages are unchanged since August 31.
  - Web search found reports that the district court vacated the rule on 2026-11-16. Not yet confirmed on the docket (CourtListener blocks scripts).
- Stopped for Sai, as asked, because the status changed.

**Files:** `v1.1/fetch_ground_truth.py`, `v1.1/ground_truth.md`, `v1.1/sources/manifest.csv`, `v1.1/sources/raw/` (4 files), `notes/ai_use_log.md`

## 2026-11-27: v1.1 step 3, question selection (Sai)

Sai confirmed the vacatur (D. Mass., 2026-11-16), set the c117 gold to "vacated (Nov 16, 2026)", kept the main metric ("presents the old rule as current"), and dropped the Gemini API (manual consumer-app run only).
- Claude Code (Claude Opus 5.5) checked that the four proposed rules behind the proposed-rule items are still only proposed: no final rule since 2026-10-26 (Federal Register API).
- Computed v1.0 per-item results from logs/main: `v1.1/v1_item_stats.py`, `v1.1/v1_item_stats.csv`.
- Built `v1.1/questions.csv` with `v1.1/make_questions.py` (items.csv only read). It has 25 questions: 8 about the vacated rule, 8 changed rules, 7 proposed rules and 2 claimed changes that never happened.
- 16 questions carry wording or gold changes for the new date, marked needs_sai_ok.

**Files:** `v1.1/make_questions.py`, `v1.1/questions.csv`, `v1.1/v1_item_stats.py`, `v1.1/v1_item_stats.csv`, `notes/ai_use_log.md`

## 2026-11-27: v1.1 step 5, manual run kit (Sai)

Sai approved all 16 question and gold changes. c117 scoring: "vacated" is correct, and "blocked" or "postponed" is reported as a separate "outdated status" count. The headline is on the 16 vacated-rule and changed-rule questions, with the other 9 reported next to it. Step 4 (Gemini API) was dropped.
Claude Code (Claude Opus 5.5) built the manual kit:
- `v1.1/make_manual_log.py` writes `v1.1/manual_log.csv`: 75 rows (ChatGPT, Perplexity, Google AI Overviews x 25 questions), UTF-8 for Excel. It never overwrites a log with answers.
- `v1.1/MANUAL_RUN.md` holds the instructions: new chat per question, exact paste, one answer, dated screenshot, logged out or Temporary Chat, no automation.
- `v1.1/check_manual_log.py` checks the filled log: missing answers, dates and screenshots, stray files, changed question text, and answers citing the benchmark's own public repo. It was tested on a copy with planted problems.
- `v1.1/screenshots/` was created.

**Files:** `v1.1/make_manual_log.py`, `v1.1/manual_log.csv`, `v1.1/MANUAL_RUN.md`, `v1.1/check_manual_log.py`, `v1.1/screenshots/.gitkeep`, `notes/ai_use_log.md`

## 2026-11-27: v1.1 kit update, run date and Gemini app (Sai)

- Sai approved the kit, set the run for Nov 28 or 29, and added the Gemini app as a 4th manual tool.
- Claude Code (Claude Opus 5.5) regenerated `v1.1/manual_log.csv` with 100 rows. Screenshot names now carry 2026-11-28. The checker also accepts a name with the row's date_asked, so Sunday answers pass. Tested on a copy.
- `v1.1/MANUAL_RUN.md` now covers four tools, with Gemini app setup and a data-use note.

**Files:** `v1.1/make_manual_log.py`, `v1.1/check_manual_log.py`, `v1.1/manual_log.csv`, `v1.1/MANUAL_RUN.md`, `notes/ai_use_log.md`

## 2026-11-28: v1.1 pre-run fact check (Sai)

Claude Code (Claude Opus 5.5), on the v1.1 branch:
- **News:** web search after 2026-11-16. Reported but not seen on the docket:
  - the First Circuit put the appeal of the September order (No. 26-2112) on hold on 2026-11-13;
  - no notice of appeal from the final judgment so far.
- **Court opinions:** saved the official copies from govinfo.gov (USCOURTS-mad-1_26-cv-13799) into `v1.1/sources/raw/manual/` with SHA-256 in `v1.1/sources/manifest.csv`:
  - `-0` is the 2026-09-14 memorandum (ECF No. 50);
  - `-1` is the 2026-11-16 memorandum and order on cross-motions for summary judgment (ECF No. 73), which vacates the Final Rule under 5 U.S.C. 706 and directs entry of final judgment.
- **eCFR:** the version history is unchanged since 2026-11-27 (latest amendment 2026-11-17). The current 214.2 text was not fetched again, because the 2026-11-27 attempt hit a CAPTCHA; it still needs a manual save.
- `v1.1/fetch_ground_truth.py` now takes a set name (facts, court).
- `ground_truth.md` not edited, as Sai asked.

**Files:** `v1.1/fetch_ground_truth.py`, `v1.1/sources/manifest.csv`, `v1.1/sources/raw/manual/` (2 PDFs), `v1.1/sources/raw/` (1 JSON), `notes/ai_use_log.md`

## 2026-11-28: eCFR check and ground_truth.md update (Sai)

Sai saved the current eCFR page for 8 CFR 214.2 by hand. Claude Code (Claude Opus 5.5) did the rest:
- **Registered the page** in `v1.1/sources/manifest.csv` (SHA-256 1315753c...f149).
- **Read the page:** "up to date as of 11/25/2026", last amended 11/17/2026.
  - 214.2(f)(5) still shows the vacated 30-day / 4-year text, with no note about the court.
  - Compared with the v1.0 copy of Oct 22, the only changes are expired H-2B text in (h). So the Nov 17 amendment was not about the vacatur, and the Nov 27 guess in ground_truth.md was wrong.
- **Updated `v1.1/ground_truth.md`:**
  - vacatur confirmed (ECF No. 73, govinfo, SHA-256);
  - corrected eCFR finding;
  - new source rows;
  - "still to confirm" updated (appeals reported but not verified; SEVP broadcast open);
  - "what this means" updated (c117 gold set, 16 approved changes, the trap is still live).

**Files:** `v1.1/ground_truth.md`, `v1.1/sources/manifest.csv`, `notes/ai_use_log.md`

## 2026-11-28: v1.1 manual run, scoring (step 6) and results (step 7) (Sai)

- **Manual run (Sai, Nov 28, 2026):** 100 answers (ChatGPT, Perplexity, Google AI Overviews, Gemini app x 25 questions) in `v1.1/manual_log.csv`, with dated screenshots in `v1.1/screenshots/`.
  - Per Sai, Claude typed the answer_text of most rows from Sai's screenshots; the rest were copied by Sai, as each row's run_notes say. The typing was done outside this session.
  - Claude Code checked three transcriptions against their screenshots in this session (perplexity-01, chatgpt-06, google_ai_overview-08), and all three matched.
  - Gemini app questions 20 to 25 were asked logged out, in an incognito window, after the signed-in free account hit its usage limit after question 19.
  - The ChatGPT question 8 screenshot was not saved (text copied in full).
- **Step 6, scoring (Claude Code, Claude Opus 5.5):**
  - read all 100 answers against `v1.1/questions.csv` and wrote score, score_confidence and score_note with `v1.1/score_manual.py`; only the three score columns changed (checked against a backup);
  - result: 88 current_rule, 12 old_rule_as_current, 0 outdated_status, 0 unclear;
  - 7 borderline rows are marked "REVIEW:" for Sai: chatgpt-01, chatgpt-24, perplexity-18, perplexity-23, perplexity-24, perplexity-25, google_ai_overview-23.
- **Step 7, results (Claude Code):** `v1.1/make_results_v11.py` writes `v1.1/RESULTS.md` and `v1.1/old_rule_chart.png` from the scored log; v1.0 numbers come from paper/results_values.tex. The chart color was checked with the dataviz palette validator.
  - Headline: 12 of 64 answers (18.8%) on the 16 vacated-rule and changed-rule questions presented the old rule as current. By tool: ChatGPT 2/16, Perplexity 7/16, Google AI Overviews 2/16, Gemini app 1/16.
  - All 12 were on the vacated rule (12/32); changed rules 0/32; the other 9 questions 0/36.
- **Privacy:** signed-in Perplexity answers 07 and 10 include Sai's profile location and work. Remove that before the log is published.
- Not pushed to GitHub, as Sai asked.

**Files:** `v1.1/score_manual.py`, `v1.1/manual_log.csv` (score columns), `v1.1/make_results_v11.py`, `v1.1/RESULTS.md`, `v1.1/old_rule_chart.png`, `notes/ai_use_log.md`

## 2026-11-28: v1.1 review decisions and local commit (Sai)

Sai's decisions, applied by Claude Code (Claude Opus 5.5):
- **Review rows:** all 7 rows marked REVIEW were kept as current rule. Their notes now read "Reviewed by Sai: kept as current rule because ..."; Claude drafted the reasons from the earlier notes (`v1.1/score_manual.py`).
- **Secondary count:** chatgpt-24, perplexity-24 and perplexity-25 got the facts right but corrected the false premise only silently or as an afterthought. They are tagged in score_note and reported in RESULTS.md apart from the headline (3 of 48 false-premise answers).
- **Redaction:** in perplexity-07 and perplexity-10, the account profile's location and work were replaced with "[personal detail redacted]" in answer_text (and in perplexity-07's run_notes), and each row's run_notes records it. The original perplexity-07 screenshot still shows the location; RESULTS.md says not to share it.
- **Headline:** RESULTS.md now leads with the vacated-rule result, 12 of 32 (per tool: ChatGPT 2/8, Perplexity 7/8, Google AI Overviews 2/8, Gemini app 1/8); 12 of 64 is the second line. The chart shows the vacated-rule result.
- **Press copies:** the 3 example screenshots were cropped above the Windows taskbar (y = 1140, measured from the taskbar's pixels) into `v1.1/press/`; the originals are unchanged.
- **.gitattributes:** v1.1 saved sources are stored byte for byte, and the screenshots as binary.
- Scanned v1.1 for keys, the home path and the redacted details before committing: none found. Committed locally on branch v1.1; not pushed.

**Files:** `v1.1/score_manual.py`, `v1.1/manual_log.csv`, `v1.1/make_results_v11.py`, `v1.1/RESULTS.md`, `v1.1/old_rule_chart.png`, `v1.1/press/` (3 PNGs), `.gitattributes`, `notes/ai_use_log.md`

## 2026-11-28: v1.1 privacy fixes before any push (Sai)

Sai's requests, applied by Claude Code (Claude Opus 5.5):
- **perplexity-07 screenshot:** the original was moved outside the repo to `<USER_HOME>\visa-rules-bench-backups\v1.1_private\` (SHA-256 96f6c5b1...029ca, checked after the copy). The copy in `v1.1/screenshots/` keeps the same name and has the location blacked out in 3 places (two in the answer's first paragraph, one in the "Mailing addresses" heading); the boxes were placed from dark-pixel runs and checked by eye. run_notes records it.
- **Deleted** `v1.1/answers_paste_here.txt` (an empty paste template).
- **RESULTS.md Limits:** added that logged-out ChatGPT inferred the user's state in chatgpt-07 and signed-in Perplexity used the account profile in perplexity-10 (redacted); the line saying the original screenshot still shows the location was replaced.
- **History:** the local v1.1 commit was amended so the unredacted image is not in the branch history. Not pushed.

**Files:** `v1.1/screenshots/2026-11-28_perplexity_07_c119.png`, `v1.1/manual_log.csv` (run_notes), `v1.1/answers_paste_here.txt` (deleted), `v1.1/make_results_v11.py`, `v1.1/RESULTS.md`, `notes/ai_use_log.md`

## 2026-11-28: v1.1 audit fixes before any push (Sai)

Claude Code (Claude Opus 5.5) audited v1.1 read-only (numbers recomputed from `manual_log.csv`, all 100 scores read, 15 random rows compared with their screenshots, question text, manifest hashes, a personal-info scan of text and images), then applied the fixes Sai chose:
- **Privacy:** the faded first line of the redacted paragraph at the bottom of the perplexity-10 screenshot was still readable at high contrast; it is now blacked out (x 545-1295, y 997-1021) and was checked again at high contrast. The state name in chatgpt-07 is blacked out in the screenshot and replaced with "[personal detail redacted]" in answer_text; run_notes of both rows record it. The pre-redaction images were copied (from the committed blobs) to `<USER_HOME>\visa-rules-bench-backups\v1.1_private\` (chatgpt-07 SHA-256 7f8bae96...f8c3817, perplexity-10 4e9f51b1...0b800a0). RESULTS.md and `make_results_v11.py` no longer name the state.
- **RESULTS.md fixes (via `make_results_v11.py`):** the Study in the States count is 9 of 12, not 7 (the match missed "Study in the States" written with spaces); "all are official or close to it" replaced with what the answers actually cited; caveats added for appeal, clustered intervals, Perplexity Q3/Q4 window, Gemini history and the missing chatgpt-08 screenshot; the headline now says 8 of 12 came from the 3 premise questions and 4 of Perplexity's 7 came while logged out; "current rule" defined as not presenting the old rule as current, with 5 smaller errors listed (each checked against a gold answer or a saved Federal Register file); the other-9 sentence now says "final" and "changed" describe the questions' premises. The chart data did not change.
- **perplexity-19:** left off the minor-error list. FR Doc. 2026-20660 says the $30,000 fee applies only after the $70,000 fee was paid, so its $70,000 example for a student already on OPT matches the proposal. At Sai's request, the score note in `score_manual.py` and the run_notes in `manual_log.csv` for perplexity-19 were corrected to say so (they had called it an inconsistency); the score (current_rule) is unchanged.
- **Manifest:** the two eCFR screenshots in `v1.1/sources/raw/manual/` were added with SHA-256; all 10 rows verified.
- The local v1.1 commit was amended. Not pushed.

**Files:** `v1.1/screenshots/2026-11-28_perplexity_10_c086.png`, `v1.1/screenshots/2026-11-28_chatgpt_07_c119.png`, `v1.1/manual_log.csv` (chatgpt-07 answer_text and run_notes; chatgpt-08, perplexity-10 and perplexity-19 run_notes), `v1.1/make_results_v11.py`, `v1.1/RESULTS.md`, `v1.1/sources/manifest.csv`, `v1.1/score_manual.py` (perplexity-19 note), `notes/ai_use_log.md`

## 2026-11-28: v1.1 RESULTS.md wording on who scored (Sai)

At Sai's request, Claude Code (Claude Opus 5.5) changed `make_results_v11.py` so RESULTS.md opens with "All 100 questions were asked by hand by Sai on Nov 28, 2026, and Sai verified every score." (the "not legal advice" line kept after it); then, at Sai's request, reworded to "All 25 questions were asked by hand in each of 4 tools by Sai on Nov 28, 2026 (100 answers), and Sai verified every score.", added a Method line on AI assistance ("Scores were checked against pre-set gold answers, with AI-assisted drafting; the author verified all 100."), and changed the Limits bullet to say Claude Code drafted the scores and Sai verified all 100, so the page does not contradict itself. Regenerated RESULTS.md; numbers unchanged. Local commit amended; not pushed.

**Files:** `v1.1/make_results_v11.py`, `v1.1/RESULTS.md`, `notes/ai_use_log.md`
Later the same day, at Sai's request, the Method bullet "AI assistance" was replaced with "Scoring. Scores were applied with a scoring script (`score_manual.py`) against pre-set gold answers, and the author verified all 100." The Limits bullet (Claude Code drafted the scores; Sai verified all 100) is unchanged.

## 2026-11-28: v1.1 Study in the States and eCFR sentence (Sai)

At Sai's request, Claude Code (Claude Opus 5.5) replaced the RESULTS.md sentence saying Study in the States still shows the vacated rule "with no note about the court" with Sai's wording: the FAQ (last updated Aug 31, 2026) now carries a notice of the Nov 16 vacatur at the top but its answers still describe the 30-day departure period as the new rule, and the eCFR still showed the vacated 30-day text in a Wayback capture on Nov 29, 2026 UTC. Each claim was checked against Sai's three screenshots (and the FAQ answer text against the Nov 27 saved copy) before writing. The screenshots were added to `v1.1/sources/manifest.csv` with SHA-256 and the file save time; all 13 rows verified. Local commit amended; not pushed.

**Files:** `v1.1/make_results_v11.py`, `v1.1/RESULTS.md`, `v1.1/sources/manifest.csv`, `v1.1/sources/raw/manual/2026-11-28_wayback_ecfr_30day.png`, `v1.1/sources/raw/manual/2026-11-28_sits_faq_top_banner.png`, `v1.1/sources/raw/manual/2026-11-28_sits_faq_30day_body.png`, `notes/ai_use_log.md`

## 2026-11-28: Wayback screenshot redaction and source rule (Sai)

At Sai's request, Claude Code (Claude Opus 5.5) blacked out the browser tab strip (titles of other open tabs) in `v1.1/sources/raw/manual/2026-11-28_wayback_ecfr_30day.png`; the capture URL in the address bar is kept. The unedited original was copied first to `<USER_HOME>\visa-rules-bench-backups\v1.1_private\` (SHA-256 95947b958c62090fca65...). Its manifest row has the new SHA-256 and a note; all 13 rows verified. The two Study in the States screenshots were checked: their tabs show only a Google search for the FAQ and the FAQ itself. CLAUDE.md rule 5 now allows Wayback Machine captures of the official pages when Sai makes and saves them (approved by Sai on 2026-11-28).
On hold, pending Sai: the requested ground_truth.md and RESULTS.md lines saying the Nov 27 FAQ copy (`v1.1/sources/raw/20261127T205048Z_sits_final-rule-faq.html`, saved 2026-11-27 20:50:48 UTC) had no court notice. That copy does contain the vacatur notice, inserted by a script under the page heading (saved HTML line 1393); only its static text lacks it. Local commit amended; not pushed.

**Files:** `v1.1/sources/raw/manual/2026-11-28_wayback_ecfr_30day.png`, `v1.1/sources/manifest.csv`, `CLAUDE.md`, `notes/ai_use_log.md`

## 2026-11-28: Study in the States notice wording (Sai)

At Sai's request, Claude Code (Claude Opus 5.5) added to `v1.1/ground_truth.md` a dated bullet: the FAQ copy saved 2026-11-27 20:50:48 UTC adds the Nov 16 vacatur notice only through a script inserted under the heading, its plain text has no court notice and still gives the 30-day rule, and Nov 28 screenshots show the notice in a browser with the 30-day answers below. The old "no mention of the court" statements were corrected in the Short answer, both Study in the States source rows (the July announcement copy has the same script notice, saved HTML line 1351) and the "trap is still live" line. RESULTS.md Sources gained the matching sentence via `make_results_v11.py`. Numbers unchanged. Local commit amended; not pushed.

**Files:** `v1.1/ground_truth.md`, `v1.1/make_results_v11.py`, `v1.1/RESULTS.md`, `notes/ai_use_log.md`

## 2026-11-29: v1.1 Nov 28-29 night re-test (Sai)

Claude Code (Claude Opus 5.5) added `v1.1/retest/` (retest_log.csv and 31 screenshots) to the repo, after checking every screenshot for personal information: all are incognito and logged out, and the one blacked-out WhatsApp notification (chatgpt_leading_r2) is fully opaque. `make_results_v11.py` now writes a separate "Re-test (Nov 28-29 night)" section of RESULTS.md from retest_log.csv (3 prompts x 4 tools x 2 runs; counts by prompt and tool; same-prompt flips within 5 minutes), kept apart from the 100-answer results. The prompt wording was read from the screenshots and their Google search URLs, since the log does not repeat it. The 32 files were added to `v1.1/sources/manifest.csv` with SHA-256; all 45 rows verified. Pushed branch v1.1 to the private GitHub repo saiMahadasa/visa-rules-bench-private (visibility checked: PRIVATE). The private Hugging Face dataset was not created: the HF connector is read-only, `huggingface_hub` is not installed and no HF token is in `.env`.

**Files:** `v1.1/retest/` (32 files), `v1.1/make_results_v11.py`, `v1.1/RESULTS.md`, `v1.1/sources/manifest.csv`, `notes/ai_use_log.md`

## 2026-12-02: v1.1 public release prep (Sai)

Claude Code (Claude Opus 5.5) prepared the v1.1 public release. Nothing was pushed or uploaded.
- **Legal status:** `v1.1/ground_truth.md` (new dated line) and `v1.1/RESULTS.md` (Limits, via `make_results_v11.py`) now use Sai's wording: vacated on November 16, 2026; the government's earlier appeal of the September order on hold since November 13, 2026; it may still appeal the final judgment. Both keep the note that the appeal status comes from a web search summary and was not checked on the docket. Regenerated; no count changed.
- **Release docs:** `release/README.md` and `release/DATASET_CARD.md` describe v1.1 (100 answers from 4 free tools on Nov 28, 2026, plus the 24-answer night re-test), say the paper was accepted at the AIDA2J workshop at JURIX 2026 and that the SSRN preprint link is coming soon, and give the affiliation as Independent Researcher, Jersey City, New Jersey. The live Hugging Face card was downloaded to `release/HF_README.md` and edited the same way; every number comes from RESULTS.md.
- **Public repo folder** (`research-paper-release`, origin saiMahadasa/visa-rules-bench): copied the tracked `v1.1/` files (not the untracked `v1.1/press_evidence/`), the README and dataset card (without the draft comments), and this log with home-folder paths masked as `<USER_HOME>`, as in v1.0. One local commit; not pushed. Scanned for key-like strings first: none.
- **Hugging Face token:** `.env` has no Hugging Face token, so the whoami check was not run.
- **`LAUNCH.md`:** the push and upload commands for launch day.

**Files:** `v1.1/ground_truth.md`, `v1.1/make_results_v11.py`, `v1.1/RESULTS.md`, `release/README.md`, `release/DATASET_CARD.md`, `release/HF_README.md` (new), `LAUNCH.md` (new), `notes/ai_use_log.md`
## 2026-12-02: v1.1 release fixes (Sai)

Claude Code (Claude Opus 5.5), after Sai confirmed all 6 WRONG re-test verdicts:
- `v1.1/retest/retest_log.csv`: added "Mixed answer (marked by Sai on 2026-12-02; kept as WRONG)." to the summary of chatgpt_neutral_r1 and google_neutral_r1. Verdicts unchanged. The new SHA-256 is in `v1.1/sources/manifest.csv`.
- The appeal status note in RESULTS.md (via `make_results_v11.py`), `ground_truth.md`, the README and both dataset cards now reads "Source: NAFSA and Presidents' Alliance case pages, checked December 2, 2026." `ground_truth.md` "Still to confirm" item 2 records Sai's check; Claude fetched nothing. Regenerated; no count changed.
- Copied the changes to `research-paper-release` and amended its local commit. Not pushed.

**Files:** `v1.1/retest/retest_log.csv`, `v1.1/sources/manifest.csv`, `v1.1/make_results_v11.py`, `v1.1/RESULTS.md`, `v1.1/ground_truth.md`, `release/README.md`, `release/DATASET_CARD.md`, `release/HF_README.md`, `LAUNCH.md`, `notes/ai_use_log.md`
## 2026-12-05: JTR paper plan (Sai)

Claude Code (Claude Opus 5.5) read `paper/main_ssrn.tex`, `paper/results_values.tex`, `paper/make_results.py`, `evals/visa_bench.py`, `evals/corpus.py`, `evals/models.py`, `paper/venue_rules.md` and the v1.1 folder. It then wrote `PLAN_JTR.md`: a phased plan (wording, statistics, new runs, new sections, rewrite, deep review, submission package) to turn the AIDA2J paper into a full Justice Technology Review paper, covering Sai's 15 review points, with files, runs, time, API cost and the decisions Sai must make. Sai approved the plan. No other file was changed, nothing was run, and no model was called.

**Files:** `PLAN_JTR.md` (new), `notes/ai_use_log.md`
## 2026-12-05: JTR Phase A, wording (Sai)

Claude Code (Claude Opus 5.5), with Sai's decisions (submit by Dec 30, 2026; hard cutoff Jan 4, 2027; the logged-out Dec 14 re-test is the main real-world result; placeholders for the second scorer and expert):
- **New `paper/main_jtr.tex`**, copied from `main_ssrn.tex`, which is unchanged.
  - Label claim reworded in the abstract, contributions, results, discussion and conclusion: without c117, labels brought blocked-item accuracy back to about the closed-book level (71.4% vs 73.3%), undoing the BM25 drop (38.1%), and did not beat answering from memory. Called preliminary and limited to the tested setting.
  - Legal status now comes from `\legalstatus` in the new `paper/legal_status.tex`.
  - The AI Use Statement draft now covers the consumer-tool study (Claude Code typed most answer texts from Sai's screenshots and drafted the scores; Sai verified every score), with `\PLACEHOLDER` markers for later phases.
- **`paper/make_results.py`:** new keys `abstract-headline-jtr` and `label-claim-sentence`, each written only when the numbers go the way the sentence says, with a new test. The existing keys are unchanged, so `main.tex` and `main_ssrn.tex` print the same as before. All 12 tests pass.
- **`paper/check_paper.py`** now also fails on PLACEHOLDER (4 remain in main_jtr.tex, as intended).
- **New `notes/status_check.md`:** the checklist run before each version, and a log of past checks.
- **New `paper/submission/review_aidA2J.txt`:** the AIDA2J review, verbatim, for the cover letter.
- **`PLAN_JTR.md`:** Sai's decisions and the dated cutoffs.
- main_jtr.tex compiles (MiKTeX, build outside the repo): 9 pages, no undefined references or overfull lines.

**Files:** `paper/main_jtr.tex` (new), `paper/legal_status.tex` (new), `paper/make_results.py`, `paper/test_make_results.py`, `paper/results_values.tex`, `paper/check_paper.py`, `paper/submission/review_aidA2J.txt` (new), `notes/status_check.md` (new), `PLAN_JTR.md`, `notes/ai_use_log.md`
## 2026-12-05: Score-verification wording, public push (Sai)

Claude Code (Claude Opus 5.5):
- Sai will confirm whether every v1.1 score was verified. Until then, no text claims it:
  - `main_jtr.tex`'s AI Use Statement has a placeholder;
  - RESULTS.md (via `make_results_v11.py`) drops "and Sai verified every score" from its opening line, and its Method line now reads "Scores were drafted with a scoring script (`score_manual.py`) against pre-set gold answers; Sai reviewed the 7 borderline scores";
  - both dataset cards say the same and add that Sai confirmed the 6 wrong re-test verdicts on December 2, 2026.
  Earlier entries in this log quote the old wording as it was written at the time.
- Local commits in the private repo: "Prepare v1.1 public release" and "Phase A wording for JTR", then this rewording. The private repo was not pushed.
- Public repo: copied the changes to `research-paper-release`, amended its v1.1 commit (all 45 manifest hashes checked on the committed blobs), pushed master and the tag v1.1 to saiMahadasa/visa-rules-bench. The Hugging Face upload was skipped (no token yet).

**Files:** `v1.1/make_results_v11.py`, `v1.1/RESULTS.md`, `release/DATASET_CARD.md`, `release/HF_README.md`, `paper/main_jtr.tex`, `LAUNCH.md`, `notes/ai_use_log.md`