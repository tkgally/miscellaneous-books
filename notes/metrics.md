# Metrics

Records of this project from its set-up (2026-12-17). Figures from the earlier work it grew from are quoted in
`workflow.md` and `quality.md` where they bear on the method; they are not repeated here.

## Published versions

One row per published version (`workflow.md` §8), newest first. Columns:

- **Book and version**: short title (author) and version; a volume of a series with its number.
- **Date**: the date of publication of this version.
- **Leaves**: leaves in the scan (and how many were drafted, if fewer).
- **Pipeline**: what was run, by role and model (reader `backend:model` draft → checker `backend:model` corrections →
  reader judge; scan check, crops, spot-reads, rendered look, Drive uploads, and who did each: session or subagent).
- **Spots judged**: the spots `review.py` sent to the judge.
- **Judge sided with draft / verifier / neither**.
- **Scan checks that overturned the judge**: how many, and what.
- **Cost $ (API-equivalent)**: the sum of `cost` in the runs' `log.jsonl` where the backend reports it; else "n/a".
- **OpenRouter $**: second opinions bought through `tools/ocr_openrouter.py`.
- **Preflight**: PASS and the number of waivers.
- **Check**: the re-transcription check before publishing: errors / pages / words (differences), and what the errors
  were.
- **Errors reported after publication**: from `errata.md` and the periodic audits, added when they come.

| Book and version | Date | Leaves | Pipeline | Spots judged | Judge sided with draft / verifier / neither | Scan checks that overturned the judge | Cost $ (API-equivalent) | OpenRouter $ | Preflight | Check (errors / pages / words) | Errors reported after publication |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Trivia (Gay, 1922) v1 | 2026-12-22 | 167 (146 drafted) | reader claude:claude-opus-5-6 draft → checker claude:claude-sonnet-5-6 corrections → reader judge; scan check, Drive uploads, crops and rendered look by the session; one spot-read subagent on the reader model | 7 | 3 / 4 / 0 | 0 | about 20 (draft 10.91, corrections 5.28, judge 0.13, check 3.68 and decisions) | 0 | PASS, 0 waived | 0 / 31 / 11,828 (104) | |
| Doctor Syntax through London v1 | 2026-12-22 | 380 (362 drafted) | reader claude:claude-opus-5-6 draft → checker claude:claude-sonnet-5-6 corrections → reader judge; scan check and plate crops by the session; proofreading of the notes and flagged words by a subagent; Drive uploads by a light subagent; captions from a second copy (Naples, Google) | 8 | 4 / 4 / 0 | 1 (a colon at p. 298; a folio at p. 79) | about 38 (draft 23.33, corrections 11.64, judge 0.31, check about 3) | 0 | PASS, 1 waiver (a misprinted folio) | 0 / 31 / 5,879 (4) | |
| A New and Accurate History and Survey of London, vol. 1 (Entick, 1766) v1 | 2026-12-22 | 520 (511 drafted: all but the second portrait, six black film frames, and a second shot of pp. 456–457) | reader claude:claude-opus-5-5 draft (14 workers, 324 s) → checker claude:claude-sonnet-5-5 corrections (14 workers; begun on the first half while the draft ran) → reader judge (14 workers); scan check by three subagents, Drive uploads by two, four proofreading subagents (each proposing changes in a file, read and applied by the session); comparison with the OCR of two copies by a scratch script; rendered look by the session | 137 | 67 / 68 / 1 (+1 could not undo) | 109 proposals of the proofreaders (107 applied); 23 catchwords by script | about 68.2 (sample 0.52, draft 38.73, corrections 19.12, judge 3.98, check 5.82) | — | PASS, 8 waived (leaves: black frames, second shots) | 2 / 40 / 10722 | |
| Homes of the London Poor (Hill, 1875) v1 | 2026-12-22 | 84 (77 drafted: p0004–p0079 and one leaf from another copy) | reader claude:claude-opus-5-5 draft (12 workers) → checker claude:claude-sonnet-5-5 corrections → reader judge; scan check, Drive uploads, preflight lists and rendered look by the session; one spot-read subagent on the session model | 1 | 1 / 0 / 0 | 2 (“npon” → upon, “awating” → awaiting) | about 10.6 (draft 5.59, corrections 2.69, judge 0.04, check 2.27) | — | PASS, 0 waived | 1 / 20 / 7193 (3 differences) | |
| Industrial Explorings in and around London (Andom, 1895) v1 | 2026-12-22 | 328 (314 drafted: p0007–p0320) | reader claude:claude-opus-5-5 draft (8 workers) → checker claude:claude-sonnet-5-5 corrections → reader judge; scan check, Drive uploads and rendered look by the session; crops (79 drawings) and one spot-read subagent on the session model | 25 | 5 / 20 / 0 | 2 (broken letters typed as set: “cn” → on, “neighbocrhood” → neighbourhood) | about 34.1 (draft 20.73, corrections 10.56, judge 0.77, check 2.04) | — | PASS, 0 waived | 0 / 20 / 3934 (0 differences) | |
| Views A-foot (Taylor) v1 | 2026-12-17 | 534 (516 drafted, p0007–p0522) | reader claude:opus draft (12 workers) → checker claude:sonnet corrections → reader judge; scan check, three spot-read batches (judge/preflight items; tesseract list in two halves with front matter, verse and the last chapter) and Drive uploads by subagents; rendered look by the session | 21 | 15 / 6 / 0 | 1 (p0030 “Anothel”: a broken r, not an l); plus p0074 [[cont]] removed (review item) | 57.66 (draft 36.55, corrections 17.95, judge 0.93, check 2.23) | 0 | PASS, 0 waivers | 0 / 20 / 5,719 (1 difference: a page-end hyphen at the leaf edge) | 1 (audit 2026-12-22; fixed in v2) |
| life-and-letters-of-bayard-taylor-1 v1 | 2026-12-17 | 446 files | draft claude:opus → corrections claude:sonnet → judge claude:opus | 5 | 2 / 3 / 0 | 2 (p0012 small capitals: neither reading; p0336 æ, not œ) | 48.52 | — | PASS, 0 waived | 0 / 20 / 7134 | |
| life-and-letters-of-bayard-taylor-2 v1 | 2026-12-17 | 404 files | draft claude:opus → corrections claude:sonnet → judge claude:opus | 3 | 2 / 1 / 0 | 1 (p0017: the "1" is a signature mark, not a folio) | 44.61 | — | PASS, 0 waived | 0 / 20 / 7590 | 3 (audit 2026-12-22; fixed in v2) |
| America as I Saw It (Alec-Tweedie) v1 | 2026-12-18 | 472 (455 drafted, p0007–p0465 less two tissue guards) | reader claude:claude-opus-5-5 draft (12 workers) → checker claude:claude-sonnet-5-5 corrections → reader judge; scan check, crops, spot-read (front matter, blocks, notes, index, preflight and tesseract lists) and Drive uploads by subagents; rendered look by the session | 49 | 30 / 16 / 1 (+2 undone by hand) | 0 (session checks: p0039 judge's folio, 13 plate folios, two old-style folios) | 50.83 (draft 31.95, corrections 15.52, judge 1.18, check 2.18) | 0 | PASS, 4 waivers (tissue guards) | 0 / 20 / 5,851 (1 difference: a line layout) | |
| The World Displayed vol. 1 (Smart, Goldsmith, Johnson, 1795) v1 | 2026-12-20 | 534 (519 drafted, p0004–p0522) | reader claude:claude-opus-5-5 draft (6 workers) → checker claude:claude-sonnet-5-5 corrections → reader judge; scan check, crops, spot-read of 62 look-items and Drive uploads by subagents; rendered look by the session | 40 | 30 / 9 / 0 (+1 by hand) | 13 (p0226: 12 long-s-as-f spots where the judge kept the draft; p0325 “receceived”) | about 58.5 (draft 35.36, sample 0.36, corrections 17.57, judge 1.16, check 4.05 + decide) | 0 | PASS, 0 waivers | 7 / 40 / 12,242 (5 of the session’s own heading/opening edits; 2 silently corrected misprints) | |
| Bohemia in London (Ransome, 1907) v1 | 2026-12-21 | 358 (339 drafted, p0009–p0347) | reader claude:claude-opus-5-5 draft (6 workers) → checker claude:claude-sonnet-5-5 corrections → reader judge; scan check, crops, spot-read (front matter, verse and quotation pages, preflight and tesseract lists) and Drive uploads by subagents; rendered look by the session | 25 | 6 / 11 / 2 (+4 could not undo: repeated headings, left out) | 0 (session checks: p0282 nine dots, p0014 perforation) | about 37.9 (draft 23.12, corrections 11.69, judge 0.82, check 2.30) | — | PASS, 0 waived | 0 / 20 / 4556 | |
| The Early History of Coffee Houses in England (Robinson, 1893) v1 | 2026-12-21 | 368 (349 drafted: p0008, p0011–p0130, p0133–p0360) | reader claude:claude-opus-5-5 draft (6 workers; two-column appendix and index again at 3000 px with --quarters) → checker claude:claude-sonnet-5-5 corrections → reader judge; scan check, crops, four spot-read/proofreading subagents (front matter and chs. I–V; chs. VI–VIII and back matter; catalogue in two halves) on the session model; Drive uploads and rendered look by the session | 13 | 9 / 3 / 1 | 0 (dots counted on the scan) | about 43.8 (draft 26.32, quarters 2.00, corrections 12.58, judge 0.33, check 2.57) | — | PASS, 2 waived (tipped-in clipping) | 0 / 20 / 5021 (58 differences, all the re-reading's: italic figures in the catalogue) | |
| life-and-letters-of-bayard-taylor-2 v2 and Views A-foot v2 | 2026-12-22 | — | audit errors applied by the session on crops; no model calls | — | — | — | 0 | — | PASS, 0 waived (both) | v1 records copied (text unchanged except listed fixes) | |

## Calibrations

Benchmarks before changing a model in a role or the pipeline (`workflow.md` §"Choosing the pipeline"): date, scan and
pages, what was compared, result.

| Date | Scan | What | Result |
|---|---|---|---|
| 2026-12-18 | 16 pages of the three published books, from their Drive caches: *Life and Letters* I p0060, p0104, p0250, p0375, p0393; II p0041, p0132, p0172, p0308, p0373; *Views A-foot* p0176, p0218, p0235, p0344, p0425, p0439 (seeded random choice among body pages over 1,200 characters: per book one with a footnote, two with italics, the rest plain) | **Effort calibration** (Tom, 2026-12-18, part A): the reader's draft (`ocr_model.py`, `prompts/transcribe.md`, whole page) at today's effort `medium` and one level lower, `low` (`--model reader@low`), both `claude-opus-5-5`, scored with `score.py score` against the published page files (27,037 characters after normalization) | **No reading error at either effort.** CER 0.018% each, all of it small-capital markup on dateline addresses (counted as a case difference): medium left out `<sc>` that the published text has on 2 pages (p0172, p0439); low added `<sc>` that it has not on 1 (p0308); italics recall and precision 100% for both. Cost per page $0.068 (medium) and $0.042 (low, 39% less); seconds per call 7.0 and 6.0; output tokens 12,400 and 10,913. Served model = asked for on all 32 calls. These are clean nineteenth-century pages on which even medium makes no error, so the sample cannot show a difference in accuracy; it shows only the saving. Total cost of the calibration $1.76 |

## Model selftests

`python3 tools/llm.py selftest --model <role>` the first time a backend or a model name is used (`workflow.md` §0).

| Date | Backend | Roles | Result |
|---|---|---|---|
| 2026-12-17 | claude | reader = opus, checker = sonnet | selftest OK (checker run seen: transcribed the invented test page correctly) |
| 2026-12-18 | claude (CLI 2.1.352) | reader = claude-opus-5-5, checker = claude-sonnet-5-5, light = claude-haiku-5-5, each at effort medium | the aliases opus, sonnet and haiku resolved to these IDs (the CLI's `modelUsage`); with `--setting-sources ""` and no `--effort` the headless calls ran at medium (`$CLAUDE_EFFORT` read inside a call). Selftest of all three roles OK: the invented test page transcribed correctly, `served` equal to the model asked for. IDs and effort pinned in `data/models.json` |
| 2026-12-22 | claude (CLI 2.1.354) | reader = claude-opus-5-6, checker = claude-sonnet-5-6, light = claude-haiku-5-5 (unchanged), each at effort medium | Tom's instruction, the two new models being released. Selftest of all three roles OK: the invented test page's words transcribed correctly, `served` equal to the model asked for. Not yet measured on book pages; effort unchanged |

## Preflight checks: false alarms and promotions

| Date | Check | What happened |
|---|---|---|
| 2026-12-22 | `doubled-words` (observe) | *History of London* vol. 1 had 23 catchwords typed as the last word of a page; the check listed one, because its join test stopped at a side-note after `[[cont]]`, at notes at the page foot, at italics, and at the beginning of a word before a hyphen. The join is now compared past all of these: 21 of the 23 on the pages as the judge left them (the others: a page without its `[[cont]]`, and “had / had”); one false alarm in the ten published books (3,930 pages: “Bar-/barossa”). Stays in observe. Changed after the book was published, in a pull request of its own. |
