# Boxiana, vol. I, revised text — Pierce Egan (title page 1812, text to October 1821)

Scan: LA84 Digital Library, collection p17103coll21, id 289; Tom’s PDF `Boxiana_vol_1_LA84.pdf` (Drive file
1GrXignHu_-Z2a4T5Plf4kEoh0Dm-nVxO; 532 pages). Request: r005; the comparison is in `notes/boxiana.md`.

## Status
Published, version 1 (2026-12-29).
Drive cache: folder 1sTo6uwUcxbD89TgblOUeakeAxfSM9J68, all 29 parts (ids in `source.json`). Page images: `pdftoppm -gray -jpeg -scale-to 1800`
of the PDF, page N = pNNNN.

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

- 2026-12-29, structure pass: quotation markup set to the 1812 book’s choices by aligning the two texts (62 pages of fight
  reports unwrapped, 6 pages of quoted matter set off); contents and divisions as in the 1812 book; 22 pictures copied from it
  after comparison by eye, the two portraits of p. 134 and the cover cropped from this scan.
- Spot-read by a subagent: one misreading (p. with leaf p0017) and 12 printer’s errors marked; left as printed: “darling
  quality” (p0437), “intrimescence”, “Mr Broughton”, strippling, preceeding, unforseen, predominent.
- p0397 prints folio 70 for 370. `keep_hyphens` p0081.

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|
| draft | 2026-12-29 | reader, claude:claude-opus-5-6 | 532 | 36.02 | none refused |
| corrections | 2026-12-29 | checker, claude:claude-sonnet-5-6 | 532 | 17.28 | 28 changes |
| judge | 2026-12-29 | reader | 19 | 0.72 | 22 spots; the doubtful ones looked at on crops |
| re-transcription check | 2026-12-29 | reader | 40 | about 4.1 | 1 error in 11,707 words, fixed |

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|
| 1 | 2026-12-29 | tools@48f865a6 | 1 error in 11,707 words, 40 pages; fixed | first publication; waiver: meta `source.ia_identifier missing` (the scan is at LA84) |

## Known issues
- No dedication in this copy; folded corner pp. 337–338 (words supplied from the 1812 text).
