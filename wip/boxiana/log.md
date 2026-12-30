# Boxiana, the single-volume edition

Request: r005, part 3. Decisions and what preflight will want: `notes/boxiana.md` §The single-volume edition.

## Status
Prepared 2026-12-29, Vol. IV added 2026-12-30: `compile.json` (the five volumes we hold), `own/` (title page and a first draft of the editorial note),
and a bare `book.json`. **The last of the *Boxiana* pieces: each before it is a session's work of its own** (one
pull request each). A session that finds the next of these undone does that instead of this book:
(i) `boxiana-egan-4` published (done, 2026-12-29); (ii) `boxiana-egan-1-revised` published (done, 2026-12-29); 
(iii) `boxiana-badcock-4`, Vol. IV (done, 2026-12-30); (iv) version 2 of `boxiana-egan-1`, `-2` and `-3` (done, 2026-12-30).
**Session of 2026-12-30 04:14:** `cuts` is in `compile_volumes.py` (tested). Metadata, cover, and editorial note are done.
Two subagents are choosing the cuts (scratchpad `cuts/part-a.json`, `part-b.json`): put them into `compile.json` (if the files
are lost, run that step again from `tools/repeated_passages.py`). Then compile, preflight (waivers), `verify`, the check, publish
(`git mv` compile.json and own/ to `books/boxiana/`: publish.py does not move them). After the merge, in a pull request of its
own: `quality_audit.py` must leave compiled books (with compile.json) out of the periodic audit.

**Next: this book itself:**
0. The reports that Vol. IV and New Series I both print: `cuts` in `compile_volumes.py`, as `notes/boxiana.md` says.
1. `python3 tools/compile_volumes.py wip/boxiana`; look at the leaf ranges against the finished volumes' divisions.
2. Go over the editorial note against `notes/boxiana.md` (the dates, which volumes are in it, that nothing else exists in two versions).
3. Cover, summary, notes_on_text, scans, `source.json`, waivers; preflight; `verify`; the re-transcription check; publish.

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|

## Known issues
