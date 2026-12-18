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
| Views A-foot (Taylor) v1 | 2026-12-17 | 534 (516 drafted, p0007–p0522) | reader claude:opus draft (12 workers) → checker claude:sonnet corrections → reader judge; scan check, three spot-read batches (judge/preflight items; tesseract list in two halves with front matter, verse and the last chapter) and Drive uploads by subagents; rendered look by the session | 21 | 15 / 6 / 0 | 1 (p0030 “Anothel”: a broken r, not an l); plus p0074 [[cont]] removed (review item) | 57.66 (draft 36.55, corrections 17.95, judge 0.93, check 2.23) | 0 | PASS, 0 waivers | 0 / 20 / 5,719 (1 difference: a page-end hyphen at the leaf edge) | |
| life-and-letters-of-bayard-taylor-1 v1 | 2026-12-17 | 446 files | draft claude:opus → corrections claude:sonnet → judge claude:opus | 5 | 2 / 3 / 0 | 2 (p0012 small capitals: neither reading; p0336 æ, not œ) | 48.52 | — | PASS, 0 waived | 0 / 20 / 7134 | |
| life-and-letters-of-bayard-taylor-2 v1 | 2026-12-17 | 404 files | draft claude:opus → corrections claude:sonnet → judge claude:opus | 3 | 2 / 1 / 0 | 1 (p0017: the "1" is a signature mark, not a folio) | 44.61 | — | PASS, 0 waived | 0 / 20 / 7590 | |

## Calibrations

Benchmarks before changing a model in a role or the pipeline (`workflow.md` §"Choosing the pipeline"): date, scan and
pages, what was compared, result.

| Date | Scan | What | Result |
|---|---|---|---|

## Model selftests

`python3 tools/llm.py selftest --model <role>` the first time a backend or a model name is used (`workflow.md` §0).

| Date | Backend | Roles | Result |
|---|---|---|---|
| 2026-12-17 | claude | reader = opus, checker = sonnet | selftest OK (checker run seen: transcribed the invented test page correctly) |
| 2026-12-18 | claude (CLI 2.1.352) | reader = claude-opus-5-5, checker = claude-sonnet-5-5, light = claude-haiku-5-5, each at effort medium | the aliases opus, sonnet and haiku resolved to these IDs (the CLI's `modelUsage`); with `--setting-sources ""` and no `--effort` the headless calls ran at medium (`$CLAUDE_EFFORT` read inside a call). Selftest of all three roles OK: the invented test page transcribed correctly, `served` equal to the model asked for. IDs and effort pinned in `data/models.json` |

## Preflight checks: false alarms and promotions

| Date | Check | What happened |
|---|---|---|
