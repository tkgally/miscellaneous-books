# New Series of Boxiana (vol. 4 of Boxiana) — Pierce Egan (1828)

IA: boxiana-vol-4-1828 (National Sporting Library & Museum; 714 images). Scan named by Tom.
Request: r004. Volume 4 of 4 (series boxiana-egan).

## Status
In progress (2026-12-29, request r005): text drafted from two scans together (701 pages, none refused), corrected by
the second reader, judged, and in `pages/`; the pictures and the cover are cropped in `images/`. **Next: the structure pass** (`notes/workflow.md` §4), then summary and notes, preflight, `verify`, the re-transcription check.
- Fight reports are ordinary paragraphs, not `<blockquote>` (Tom, for vol. II); one contents entry per chapter; kinds: p0007 front (or
  frontispiece), p0008 titlepage, p0010 dedication, p0654 appendix, p0696 index.
- Captions of the plates: complete them from the table “Plates” below. p0349 has no caption (it faces “John Langan”).
- `notes_on_text`: the two scans; the pages missing after p. vi in both; the Hudson portrait and the cup bound the other way
  round than the directions on p. 664 say; five crops with the lettering beside the drawing painted out.
- Page images for the later steps: `drive_cache.py` with this `source.json`.

The page images: the Archive leaves under
their own numbers, with the images of printed pp. 9–622 replaced by the LA84 scan’s (Tom’s PDF `Boxiana_vol_4_LA84.pdf`,
Drive file 1Mt34HAHxQ9rV9s9_liTsvpWgkoylLvoA, `pdftoppm -gray -jpeg -scale-to 1800`; PDF page = printed page − 7 to p. 31,
− 5 to 132, − 3 to 480, − 1 to 514, + 1 to 582, + 3 after), pp. 214–215 added as p0226a and p0226b, and the second shots
179–180 left out. Lacking in both scans: the pages after p. vi of the preliminaries.
Drive cache of these page images: folder 17WQR-xEvd5tE8xwQW4XfHLyHqIRA-As7, all 38 parts uploaded (ids in `source.json`).
(The Archive leaves alone: folder 167Z_3dL3wB1hhClTUllppAKC2MvYdV6M; not needed.)

## Page map (leaf = pNNNN; the upload's 002.jpg is p0000)
0 cover · 1 bookplate · 2–6 endpaper, blanks · 7 frontispiece (Fuller) · 8 title (1828) · 9 verso · 10–13 dedication
(pp. iii–vi) · 14 blank · 15 plate (Alec Reed) · 16–653 = pp. 9–622 · 654–695 appendix (pp. 623–664; plate
directions p. 664) · 696–707 index (pp. 665–676) · 708–713 blanks, cover.
Leaf minus printed page: 16–79: 7; 82–141: 9; 144–178: 11; 179–226: 13; 227–241: 11; 244–347: 13; 350–421: 15;
424–465: 17; 468–499: 19; 502–535: 21; 538–581: 23; 584–599: 25; 602–609: 27; 612–619: 29; 622–707: 31.
Plates/blank sides: 7/6, 15/14, 80/81, 142/143, 242/243, 349/348, 422/423, 466/467, 501/500, 536/537, 583/582,
600/601, 610/611, 621/620. Small cut: leaf 479. Money tables and bills: leaves 30, 77, 82–84, 93, 99.

## Scan check 2026-12-29: FAIL
- Missing: the preliminaries after the dedication (p. vi) up to p. 9 — the index cites pp. vii, x, and xv, so a
  preface is lacking; and pp. 214–215 (between leaves 226 and 227). Missing from IA's own zip too.
- pp. 166–167 are scanned twice (leaves 179–180 repeat 177–178): drop one pair. Misnumbered in print: 175 as 47,
  268 as 286, 611 as 511.
- Text lost in the binding (left edge of odd pages, right of even). Heavy, by printed page: 203, 207, 223, 257, 281,
  282, 287, 289, 291, 351, 359, 367, 369, 371, 375, 377, 379, 385, 401, 403, 405, 427, 433, 435. Some letters:
  191, 195, 211, 237, 255, 288, 290, 292, 293, 329, 343, 361, 368, 381, 383, 387, 391, 393, 395, 407, 409, 425,
  447, 449, 451, 457, 465, 475. Read from one strip per leaf: not exhaustive.
- Plate caption cut on leaf 7; no caption visible on the plate at leaf 349.
- No other scan of this volume found at IA (searched by title, creator, and date) and none confirmed on the web.

## Plates (caption as printed; crops checked by eye 2026-12-29)
p0007 Painted by C. Ingham / Eng<sup>d</sup>. by Rogers / WILLIAM FULLER. / From the original Painting in Possession of the Gymnasium of New York
(first line and ends from LA84's page 1) · p0015 ALIC REED. / THE / Chelsea Snob · p0080 Thomas Belcher (faces p. 72) · p0142 Dick
Curtis (132) · p0242 Aby Belasco (230) · p0349 no caption, faces the opening of “John Langan” (335) · p0422 the John Bull
Fighter's silver cup (406) · p0466 Josh. Hudson (448) · p0479 cut in the text, a medal with “Tenis Court” so spelled (460) ·
p0501 Thomas Gaynor (481) · p0536 Jem Ward (514) · p0583 Tom Cannon (559) · p0600 Ned Baldwin (574) · p0610 Young Dutch Sam
(582) · p0621 Harry Jones (591). Painted out beside the drawing before cropping (engraver's names, the cup's arched title): p0080,
p0142, p0242, p0422, p0466. No other pictures in the book.

## Decisions
- 2026-12-29: 39 printer's errors marked after a word list was set against the other volumes and each was seen on a crop. Left as
  printed: rascab-legs (p0474), Lour Locker (p0439), “a Nunter” (p0427), ogier (p0430), and the misspelled letter on p0294.
- Compared with the LA84 text layer, 614 pages: no line or phrase is missing from ours.
- Not transcribed with the gaps: Tom's word on vol. I (publish with what is missing noted) is read as for that
  volume only (assumed).

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|
| draft | 2026-12-29 | reader, claude:claude-opus-5-6 | 701 | 48.0 (run total) | none refused |
| corrections | 2026-12-29 | checker, claude:claude-sonnet-5-6 | 701 | 22.83 | 40 changes |
| judge | 2026-12-29 | reader | 19 | 0.70 | 22 spots; the doubtful ones looked at on crops |

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|

## Known issues
