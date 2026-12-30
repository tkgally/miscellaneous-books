# Quality: sampled re-transcription

The measure of the texts' accuracy: pages are **transcribed again from the image by a fresh model call that never
sees the text**, compared word by word, every difference decided on the scan, and the text's confirmed errors
counted per 1,000 words. One tool does it all: `tools/quality_audit.py` (its docstring has every command).

Why this and not a proofreading audit with planted errors (`tools/audit_sample.py`, retired for this use in the
earlier work, 2026-12-06): a planted-error audit measures how many planted errors a proofreader catches, not how
many real errors are left. There it reported 26/27 to 30/30 and "0 real errors in 6 pages" for 180 books, while one
book redone and compared word by word with its first version showed 33 faults in 184,000 words (about 0.18 per 1,000
words; half of them apostrophes, italics and small capitals, which that audit did not compare). Six pages are about
1,500 words: at such a rate the expected find was 0.3 errors, so "0" said nothing.

| Use | When | Pages | Run directory | Result |
|---|---|---|---|---|
| Check of a book before publishing | every book, `workflow.md` §7 | `data/quality/config.json` `book_check_pages` (20 at set-up) | `wip/<slug>/check/` | `book.json` `audit` (preflight enforces), `data/quality/book_checks.jsonl` |
| Periodic audit of published books | when `audit_every` (10) books have been published since the last audit began (`ledger.py` says **QUALITY AUDIT DUE**) | `config.json` `weekly_pages` (60 at set-up; the key keeps an old name) | `data/quality/runs/<date>/` | `data/quality/audits.jsonl`, `errors.json`, the site's `quality.html` |

## The check of a book before publishing

`workflow.md` §7. On the book's own pages: `sample $W/check --book $W` (seed `<id> v<version>`, pages as
`config.json` says), `read`, `compare`, `decide`, `todo`, the confirming (below), `report --final`, which prints the
`book.json` `audit` record. Fix every error in the page files, set `"fixed"` to their number (preflight `audit`
requires `fixed` = `errors`), re-run preflight. Five or more errors: 20 more pages and a look for the cause
(`workflow.md` §7). The book check's errors are fixed before publication, so they are not in the audit's rate;
`book_checks.jsonl` keeps them, for the reviews (what the pipeline leaves).

## The periodic audit

A book compiled from other published books (`tools/compile_volumes.py`; it has a `compile.json`) is left out of the
audit: it has no scans of its own, and its text is checked in the books it is made from.

When `ledger.py` says **QUALITY AUDIT DUE** or **QUALITY AUDIT IN PROGRESS**, the audit is the next piece of work,
before any new book (RESUME.md §2). It is ordinary work, not a session of its own: a book in progress may be finished
first, and other small work may share the session. It may stop at any step and commit; the next session continues
(an unfinished run directory makes `ledger.py` say IN PROGRESS).

```bash
R=<repo>; S=<scratch>; D=$(date +%F); RUN=$R/data/quality/runs/$D; IMG=$S/qa/img
python3 $R/tools/quality_audit.py scans --images $S/qa          # scan kind of books published since the last run (Drive, one page each)
python3 $R/tools/quality_audit.py sample $RUN                   # strata, seed, pages -> sample.json: COMMIT AND PUSH NOW
python3 $R/tools/quality_audit.py fetch $RUN --images $IMG      # Drive cache parts holding the pages (scratch only)
python3 $R/tools/quality_audit.py read $RUN --images $IMG > $S/qa/read.log 2>&1   # background; readers as sample.json says
python3 $R/tools/quality_audit.py compare $RUN
python3 $R/tools/quality_audit.py decide $RUN --images $IMG --model reader   # one blind call per page with spots
python3 $R/tools/quality_audit.py todo $RUN --images $IMG --crops $S/qa/crops
# confirm every row of todo.tsv on the scan (below), then:
python3 $R/tools/quality_audit.py report $RUN --final
```
- **Sample.** Pages with at least 100 words of every published book; strata = the period in which the book's text was
  made (the books cut into three runs of about equal words by the date of their check) × the scan kind
  (`data/quality/scans.json`: `grey`, `black-white` (pure white paper: bilevel or very high-contrast scans), `dark`
  (microfilm, browned paper)), measured from one text page's histogram; proportional to words, with a floor per
  stratum. Seed `weekly <date>` unless given (the tool's name for it); sample.json holds the seed, its integer, the
  strata and the pages. A sample is drawn once: never draw again to get another result. With few books and 60
  pages, strata are small: read the per-stratum figures as rough. When many strata meet a small sample the floor is lowered so that the floors fit (`allocate`; tested).
- **Pages without a cached image** cannot be sampled (`sample.json` `not_cached` counts them). A book never uploaded
  to Drive (a session without a connector) is uploaded first (`drive_cache.py todo`); otherwise it is left out and
  named in the report.
- **Re-reading.** `ocr_model.py --halves` with `prompts/transcribe.md` (the whole page plus its halves enlarged: the
  published drafts were mostly made from the whole page, so the new reading is less likely to repeat a misreading),
  then `normalize.py`. The re-readings are committed under `read/<reader>/` (text only; images and halves stay in
  scratch). A page refused by the output filter is not retried and not typed: it is left out and named in the report.
  A page whose re-reading is less than 80% like the text (another page read, notes in another order) is left out too.
- **What is compared** (and what not): the tool's docstring. The comparison is of the printed form (`[[corr]]` →
  the printed reading); quotes are curled as the compiler does.
- **Decision.** For each page with differences, one reader-model call sees the page and its enlarged halves and, for
  each spot, the readings labelled A/B(/C) in a shuffled order (which is the text's is not told). A spot where it
  picks the text's reading with high or medium certainty is the re-reading's error. **Every other spot is confirmed
  on the scan.**
- **Confirming** (`todo.tsv`: the readings, the decision, the image and a crop made by `crop_spot.py`): subagents
  (reader model), about 25 spots each (all the spots of one page in the same batch: two subagents given halves of one
  page once disagreed on whether its figures were italic), look at each crop (and the page where the crop missed) and
  return spot, verdict (`text` = the published text is wrong, `reread`, `ambiguous` = the print cannot settle it), the
  printed reading for `text`, and the kind. The session records each with
  `quality_audit.py confirm RUN SPOT VERDICT --printed … --kind … --by subagent`, and itself looks at every `text`
  verdict that would change a proper name, a foreign word or an accent, at every spot a subagent doubts, and at a few
  others per batch (RESUME.md §3 "Spare the context"). As with judge spots: the printed reading wins, a misprint in the
  print is not an error of the text (it may need a `[[corr]]` mark: say so in `--note`). Never type out more of a page
  than the few words of a spot.
- **Report.** `report.md` in the run: the rate per 1,000 words weighted by the strata's share of the words, with a 95%
  interval (the wider of a bootstrap over pages within strata, since errors cluster, and the exact Poisson interval on
  the count); by stratum, by book, by kind (an error found by either reader is counted: Tom, 2026-12-22; the
  first reader's figure alone is given beside it); the re-readings' own errors by kind; with two readers the
  capture–recapture estimate. `--final` refuses while any spot is unconfirmed; then it appends the run to
  `audits.jsonl`, the errors to `errors.json` (`"status": "to apply"`), and sets `config.json` `book_check_pages` from
  the last four runs (two errors expected per book check, 10 to 40 pages).
- **After the report:** a row in the log below; every kind of error that came up more than once in this run or the
  last ones goes into the transcription or proofreading instructions (`prompts/_rules.md`, `_verify-task.md`,
  `tools/make_prompts.sh`), a preflight check (observe), or `lessons.md`, as `improvement.md` says; tests, commit, PR,
  merge, check the deploy (the site's quality page changes) and open `quality.html` once.
- **Two readers on the first run.** While no audit is logged, `sample` sets the readers to `reader` and `checker`, so
  that the first run measures what one reader misses (each reader's finds and the Chapman estimate of the total). The
  checker stays in later runs (`config.json` `readers`) only if it finds a fifth or more of the confirmed errors on its
  own, or the estimate says one reader misses more than a quarter of them. Write the decision and the numbers here.
  (In the earlier work's first run, the second reader found nothing the first had missed.)
- **Cost** (claude backend, earlier work): about $0.11 a page per reader for the reading, a few dollars for the
  decisions; the confirming by subagents takes most of the time. Write this project's real figures in the log.

## Confirmed errors: applying them (later sessions)

The audit session may publish the fixes itself, in the same pull request as the audit's results (Tom, 2026-12-29):
`tools/guard.py pr` allows the rewritten `data/quality/config.json` beside new versions of published books when the
run is logged in `audits.jsonl` and only the pages per book check changed. Fixes it does not reach are applied later.

`data/quality/errors.json` holds each confirmed error: book, leaf, the text's reading, the printed reading, the words
before and after, kind, run. A session (the audit's own, or a later one: RESUME.md §2) applies those of a book together as a new version: a small
edit of each page file (find the words before and after; check each against the page file, and the crop if the page
file differs from what the entry says), `version` + 1, a `history` entry ("N errors found by the quality audit
corrected"), the audit record copied with the new version and a `"note"`, preflight, `publish.py`; then each entry's
`status` set to `applied` with `"version"`. An entry that turns out wrong: `status` `not applied` with the reason.
Where an error is of a kind that may recur elsewhere in the same book (a publisher's catalogue, a run of tables),
look at the book's other such pages at the same time.

## Log

| Run | Pages (books) | Words | Readers | Spots | Errors of the text | Rate per 1,000 words (95%) | Kinds | Cost $ | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-22 | 60 (10 books) | 19,164 | reader, checker | 195 | 4 (1 by the reader) | 0.40 (0.00–1.01); the reader's finds alone 0.10 | misread letters 2, punctuation 2 (long index rules) | 11.01 | First run. The checker found 3 errors the reader missed and the reader none of its own that the checker missed (capture–recapture about 4 in the sample): **the checker stays** (`config.json` `readers`). 127 of the re-readings' own errors are hyphenation. Recomputed the same day to count either reader's errors (Tom): `book_check_pages` 31 (40 from the reader's figure). Subagents settled 66 spots in under 2 minutes; the whole run took about 20 minutes. |
| 2026-12-23 | 60 (18 books) | 18,385 | reader, checker | 119 | 1 (by both) | 0.08 (0.00–0.46) | punctuation 1 (a worn comma typed as a full stop) | 10.85 | 27 of the re-readings' own errors are hyphenation. No kind of error recurs. Both readers found the one error, so the checker found none alone this run; it stays (first run). `book_check_pages` 40. Two subagents settled 65 spots in under 2 minutes. Seen in passing, not counted: *Dawn of British Trade* types the looped hook mark as a tilde (the book’s convention, `log.md`), and its `notes_on_text` mentions only the tilde. |
| 2026-12-24 | 60 (21 books) | 20,828 | reader, checker | 50 | 3 (all by the reader; 2 by the checker too) | 0.10 (0.00–0.29) | hyphenation 1, misread letters 1, small capitals 1 | 10.74 | No kind recurs. The checker found none alone for the second run running; over three runs it found 3 of 8 alone, so it stays. `book_check_pages` 40. 17 of the spots are one page of *Dawn of British Trade* where the readers type raised letters otherwise than the book (no errors). A straight bar there is typed as a tilde, which is the book’s convention (`log.md`), and counted so. |
| 2026-12-26 | 60 (21 books) | 27,602 | reader, checker | 53 | 0 | 0.00 (0.00–0.13) | none (1 spot ambiguous: a line-end break with no hyphen printed) | 10.86 | 36 spots are one page of *Dawn of British Trade*, raised letters typed by the readers as characters (yᵉ) against `<sup>` in the text; `compare` now treats the two alike (tested). The checker found none alone for the third run running; over four runs it found 3 of 8 alone, so it stays. `book_check_pages` 40. The session settled all 46 spots itself on the page and crops. |
| 2026-12-29 | 60 (27 books) | 26,206 | reader, checker | 30 | 2 (both by the reader; 1 by the checker too) | 0.06 (0.00–0.22) | misread letters 2 (misprints silently restored) | 11.06 | Both errors are printer’s misprints (a turned n, “comnunication”) typed as the intended word without `[[corr]]`; fixed in this session (Howorth v3, Lindley v2). The checker found none alone for the fourth run running; over five runs it found 3 of 10 alone, so it stays. `book_check_pages` 40. The session settled all 18 spots itself on the page and crops. |
| 2026-12-30 | 60 (30 books) | 26,227 | reader, checker | 17 | 0 | 0.00 (0.00–0.14) | none (2 spots ambiguous: an inked-over n or u, a very faint full stop) | 10.45 | 10 of the spots are one page of *Boxiana* Vol. IV where both readers typed a song inside a footnote as body verse (the text is right). The checker found none alone for the fifth run running; over six runs it found 3 of 10 alone, so it stays. `book_check_pages` 40. The session settled all 14 spots itself on the page and crops. The one-volume *Boxiana* is compiled and not sampled. |
