# Boxiana, vol. IV — John Badcock (“The Editor”; “Jon Bee”), 1824

Request: r005; Tom, 2026-12-30: the next book to be made (`notes/preferences.md`). What the volume is: `notes/boxiana.md`.

## Status
**Published as version 1 on 2026-12-30.** Nothing to do here but what `notes/boxiana.md` says of the single-volume edition (the passages
repeated in New Series I). Page images are cached in Drive (`source.json`; 4-level grey PNG: `tess_compare.py` and `text_widths.py` read
`.jpg` only, so convert after fetching). The grey PDF is needed again only for pictures.

## Page map (PDF page = leaf; the same in both HathiTrust files)
1 HathiTrust's cover sheet · 2–10 cover, bookplate, blanks · 11 frontispiece (George Head) · 12 title (Vol. IV, 1824) · 13 verso · 14–17
dedication (pp. iii–vi) · 18–19 Advertisement (pp. vii–viii) · 20 = printed 1 · 682 Appendix (p. 649, songs) · 694–705 index (pp. 661–672) ·
706–713 blanks, cover.
Leaf minus printed page: 20–71: 19; 74–133: 21; 136–291: 23; 294–369: 25; 372–445: 27; 448–505: 29; 508–593: 31; 596–705: 33.
Plates (blank side after each): 11 George Head · 72 Bill Neat · 134 Josh Hudson · 292 Peter Crawley · 370 Cy. Davis · 446 Jack Martin · 506 Dick
Curtis · 594 Jack Cooper. Cuts in the text: 105 (the Neat and Gas medal, p. 84), 683 (“The First Tokens of a Fight”, p. 650); look for others.
The British Library copy has a ninth plate, Ben Burns (its PDF page 550, before “Ben Burn”), but Google's image of it is spoiled: ours is
in `boxiana-egan-2`; say so in `notes_on_text`.

## Scan check 2026-12-30: PASS
- Every printed page 1–672 is there, in order. Harvard copy, G. Virtue's binding of 1829–30 to judge by the catalogue; the title page is Sherwood's of 1824.
- Each page of the reduced file was compared with the large one by script: no text lost, no black patches. Five pages (leaves 21, 99, 303,
  640, 695) were read by the reader model from both: the same words; only the place of an italic comma and the length of a dash differed.
- One torn leaf (229–230), complete in the Google copy, looked at. No other torn or dark place found by script; not every page was looked at.

## Decisions
- Slug `boxiana-badcock-4`: `boxiana-egan-4` is the New Series, vol. I.
- Author John Badcock on J. C. Reid's word (*Bucks and Bruisers*); the volume itself is signed “The Editor” (assumed; say so in the notes). No
  dates of birth or death given: they are not known.
- **About a quarter of the volume is printed again, nearly word for word, in the New Series, vol. I** (fight reports). This volume
  is still transcribed whole. The published New Series text is a good check on it afterwards: after `pages/` is made,
  `tools/repeated_passages.py boxiana-badcock-4 boxiana-egan-4`. Never carry a reading from one to the other without the scan.

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|
| scan check | 2026-12-30 | reader, claude:claude-opus-5-6 | 10 | 0.82 | five pages from each PDF, not kept |
| draft | 2026-12-30 | reader, claude:claude-opus-5-6 | 695 | 49.29 | 8 workers; no page refused |
| corrections | 2026-12-30 | checker, claude:claude-sonnet-5-6 | 695 | 23.71 | |
| judge | 2026-12-30 | reader | 10 | 0.40 | 11 spots |
| check | 2026-12-30 | reader | 40 | 4.23 | 11,992 words, 11 differences, 0 errors |

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|
| 1 | 2026-12-30 | PASS, 1 waived, tools@88d69b65 | 0 errors in 11,992 words (40 pages) | first publication |

## Known issues

- One figure of a page number in the index (leaf p0701, “4_7”) did not print in either copy: a gap.
- Left as printed, possible misprints: “buscuit” (p0057), “persuavies” (p0143), “dentical” (p0400), “bout fur or five pounds” (p0461),
  “connoiseur” (p0502), “tacitique” (p0556), “Belsaco” (p0580), “bring,.” (p0692), “(In Town.” (p0125).
- Line leaves: the scan has no words lost but faded last lines on several leaves (p0288, p0382, p0394, p0469, p0496, p0697).

## Spot-read and structure, 2026-12-30
Divisions: one per boxer, titles without the heading's closing comma. Contents: the headings, no editor's entries. The blockquotes of the drafts
on fight reports were removed (89; 105 quotations kept or restored). The spot-read added 28 [[corr]] marks, chiefly turned and wrong letters
and doubled words. Supplied from the British Library copy: “one” (p. 97), besides pp. 229–230. Judge overturned once on the scan (p0401, “13th”).
