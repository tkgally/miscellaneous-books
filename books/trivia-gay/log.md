# Trivia; or, the Art of Walking the Streets of London — John Gay (1922 edition, W. H. Williams)

IA: triviaorartofwal00gayjrich (University of California Libraries; 167 leaves). Other scans: see the queue row.
Request: r003 (Tom's IA bookmarks, High). Edition: the 1922 O'Connor edition as bookmarked (it reprints the first
edition's text, with introduction and notes).

## Status
Published as version 1 on 2026-12-22. Nothing half-finished.
Drive cache: folder 1PkALBX4jMXD3Ve7g340pTxsFVvfQPEqG, all 11 parts uploaded.     Context used: 29% at publication.

## Page map
p0001 cover · p0007 half-title · p0010 frontispiece · p0011–p0012 the same leaves through the tissue guard (leave out) ·
p0013 title · p0014 verso · p0015 facsimile of the 1716 title · p0017 contents · p0019 list of illustrations ·
p0021 half-title · p0023–p0032 introduction (xiii–xxii) · p0033 bibliography · p0034 note on the text ·
p0035 advertisement (p. 1) · p0039–p0053 Book I · p0057–p0086 Book II · p0089–p0112 Book III ·
p0113–p0121 index · p0123–p0152 notes (59–88) · p0153–p0155 index to notes · p0156 printer's device ·
p0157 on: blanks, covers, colour cards. Plates are unnumbered, most printed sideways.
Scan check: the contact sheets looked at by the session 2026-12-22; folios run through, nothing cut off.

## Decisions
- The poem's line numbers (every fifth line, in the margin; the advertisement's too) are typed `[[side: N]]`: kept
  in the JSON, left out of the reading editions, as marginal notes are. (assumed; asked of Tom)

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|
| Draft | 2026-12-22 | reader, claude:claude-opus-5-6 | 146 | 10.91 | no refusals; book prompts `prompt-*.md` added line numbers, turnover lines, ct |
| Corrections | 2026-12-22 | checker, claude:claude-sonnet-5-6 | 146 | 5.28 | |
| Judge | 2026-12-22 | reader | 3 | 0.13 | 7 spots |
| Spot-read | 2026-12-22 | subagent, reader model | verse, front matter, footnotes, flagged words, 7 pages of notes | — | 4 small fixes |
| Check | 2026-12-22 | reader | 31 | 3.68 and decisions | 104 differences, 0 errors (88 are line numbers the re-reading typed as text) |

## Text decisions
- The book's own errata list (reprinted from 1716, in the Advertisement) is applied, three `[[corr]]`: the 1922
  text keeps the first readings (checked on crops).
- The display line “Trivia” above each book's number is left out; the head-piece stands under the heading.
- Plates are where the leaf is, so a plate facing a book's first page ends the division before it.

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|
| 1 | 2026-12-22 | PASS, tools@13e427a, 0 waived | 0 errors in 31 pages, 11,828 words | first publication |

## Known issues
- Line numbers are not shown in the editions, though the editor's notes refer to them.
