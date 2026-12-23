# The Dawn of British Trade to the East Indies — Henry Stevens (ed.) (1886)

IA: dawnofbritishtra00eastrich (University of California Libraries; 366 images).
Request: r003 (Tom's bookmarks, rated High). Edition: the only one (1886).

## Status
Published 2026-12-23 (v1). Nothing left to do.
Drive cache: folder 15Sq1oXp9jAF4ygQi-ow8Yzzdsa7q5DlE, all 30 parts uploaded. Context used: 31% at publishing.

## Page map
p0000–p0004 covers, bookplate, endpapers · p0004a half title (from the Toronto scan) · p0005 title, p0006 imprint ·
p0007–p0010 preface (pp. v–viii, Henry N. Stevens) · p0011–p0026 introduction (ix–xxiv, Birdwood) · p0027–p0290 court
records (printed = leaf − 26, pp. 1–264) · p0291–p0309 letters (265–283) · p0310 ornament · p0311–p0357 index
(285–331, two columns) · p0358 printer's device · p0359 blank · p0360–p0367 library slips and covers.
Scan check (subagent, 2026-12-23): PASS; only the half title is wanting; no plates or maps; merchant's mark on p0133.

## Decisions
- Contraction signs typed as printed (assumed): combining tilde for the marks and flourishes over letters, U+0360 for
  a long mark over two, ƀ đ ħ ł for a mark through an ascender, ꝑ (straight stroke) and ꝓ (looped stroke) for the two
  crossed p sorts, by shape and not by sense, p̃, ꝭ for the looped es sign, raised letters as `<sup>`. A sample of
  4 pages was drafted and built first. The book-specific prompts were prompts/transcribe.md and verify.md with a
  “This book” section saying so (in git history under wip/).
- Side-notes holding the manuscript's [ ] are typed with full-width ［ ］, because `[[side: …]]` cannot hold square
  brackets (assumed; JSON only). Change back if the markup learns to.
- Index columns headed “X, continued.” on a line of its own: the header left out (9 pages), so that the entry joins.
- Contents: editor's entries by date, years by present reckoning. Name lists as tables without borders (css_extra).
- Side-notes (year, date, subject) in the JSON only, as the standing rule; small flourishes between entries are
  breaks; decorated initials typed as letters.

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|
| Draft | 2026-12-23 | reader, claude:claude-opus-5-6 | 355 (+4 sample) | 34.54 | none refused |
| Corrections | 2026-12-23 | checker, claude:claude-sonnet-5-6 | 355 | 15.14 | |
| Judge | 2026-12-23 | reader | 28 spots | 0.90 | |
| Spot-read | 2026-12-23 | subagent (Opus) | judge spots, signs over all pages, 25 pages | — | about 300 places changed, mostly the signs' codepoints |
| Check | 2026-12-23 | reader | 31 | 5.95 | 265 differences (most the reading's way of typing raised letters), 4 errors |

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|
| 1 | 2026-12-23 | PASS, 0 waived, tools@7976c88 | 4 errors in 11,937 words (31 pages), fixed | |

## Known issues
- The two crossed p sorts are much alike; the check found 2 wrong (both fixed) among its 31 pages, so a few more are
  likely elsewhere. A sweep by crops of every ꝑ and ꝓ (about 420) would settle them.
- Meeting headings vary in whether the date side-note stands in the heading line (p0249 among them).
- p0084: a court opening printed as an indented paragraph, left as one. p0297: a broken letter as `[[supplied e]]`.

