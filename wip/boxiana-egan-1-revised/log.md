# Boxiana, vol. I, revised text — Pierce Egan (title page 1812, text to October 1821)

Scan: LA84 Digital Library, collection p17103coll21, id 289; Tom’s PDF `Boxiana_vol_1_LA84.pdf` (Drive file
1GrXignHu_-Z2a4T5Plf4kEoh0Dm-nVxO; 532 pages). Request: r005; the comparison is in `notes/boxiana.md`.

## Status
In progress (2026-12-29): text drafted (532 pages, none refused), corrected by the second reader, judged, and in `pages/`. **Next: the structure pass** (`notes/workflow.md` §4), then summary and notes, preflight, `verify`, the re-transcription check.
- `book.json` “divisions” can follow `books/boxiana-egan-1/book.json` (same chapters, other leaves): kinds p0001 front (Cribb), p0004
  titlepage, p0006 contents, p0518 index; the songs begin at p0509.
- **Pictures** (none cropped yet): the plates are the 1812 edition's; copy ours from `books/boxiana-egan-1/images` after comparing by
  eye: p0001←p0007-1, p0028←p0030-1/-2, p0066←p0032-1, p0107←p0121-1, p0114←the p0129 pair, p0161←the p0174 pair, p0248←the p0259 pair,
  p0303←p0310-1, p0342←the p0078 pair, p0346←the p0353 pair, p0445←p0464-1, p0463←the p0467 pair, p0489←the p0517 pair; p0214 (George
  Nichols)←`books/boxiana-egan-3/images/p0558-1`. p0134 (George Taylor and James Belcher) is only in this scan: crop it from the PDF
  with the library's mark left in, and say so.
- `notes_on_text`: how this text differs from the 1812 one (`notes/boxiana.md`), no dedication in this copy, a folded corner (pp. 337–338)
  whose lost words are supplied from the 1812 text; and a line in the summary that leads to the other edition.

Drive cache of the page
images: folder 1sTo6uwUcxbD89TgblOUeakeAxfSM9J68, all 29 parts uploaded (ids in `source.json`). Page images: `pdftoppm -gray -jpeg -scale-to 1800` of the PDF, page N = pNNNN.

Before the structure pass: list every step of more than one in the `[[page]]` numbers and see that each is a real plate, not a page lost to one (New Series I lost p. 32 that way).

## Page map
p0001 frontispiece (Cribb) · p0002–3 blank · p0004 title · p0005 blank · p0006–7 contents (pp. vii–viii) · p0008 = printed 1 ·
offsets (leaf minus page): 8–27: 7; 30–65: 9; 67–106: 10; 108–113: 11; 116–133: 13; 136–159: 15; 162–213: 17; 216–247: 19;
250–301: 21; 304–341: 23; 344–345: 25; 348–443: 27; 446–461: 29; 464–487: 31; 490–516: 33; 519–532: 35 · p0509–516 songs
(pp. 476–483) · p0518–0532 index (pp. 483–497).
Plates (and blank sides): 1, 28, 66, 107, 114, 134, 161, 214, 248, 303, 342, 346, 445, 463, 489.
Every folio 1–497 present. The dedication (contents: p. iii) is not in this copy.

## Decisions
- 2026-12-29: about 45 printer's errors marked after a word list was set against the 1812 text and vols. II–III and each was seen
  on a crop. Left as printed: caster oil, predominent, Tredaway.
- Compared with the PDF's own text layer, 516 pages: no line or phrase is missing from ours.

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|
| draft | 2026-12-29 | reader, claude:claude-opus-5-6 | 532 | 36.02 | none refused |
| corrections | 2026-12-29 | checker, claude:claude-sonnet-5-6 | 532 | 17.28 | 28 changes |
| judge | 2026-12-29 | reader | 19 | 0.72 | 22 spots; the doubtful ones looked at on crops |

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|

## Known issues
