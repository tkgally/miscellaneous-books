# Boxiana, vol. IV — John Badcock (“The Editor”; “Jon Bee”), 1824

Request: r005; Tom, 2026-12-30: the next book to be made (`notes/preferences.md`). What the volume is: `notes/boxiana.md`.

## Status
**Scan checked 2026-12-30, ready to transcribe. Nothing has been read by a model yet.** Next, `notes/workflow.md` §1 from the page images on:

1. Three PDFs of Tom's in the Drive folder “boxiana-la84-scans”, all shared by link. The connector refuses files over 10 MB; this works
   (seconds each): `curl -L -o f.pdf "https://drive.usercontent.google.com/download?id=<id>&export=download&confirm=t"`
   | File | Drive id | Use |
   |---|---|---|
   | `hvd-hwsqbh-1798595216_reduced.pdf` (25 MB) | 1dbtP92mKn5bJM-GEP_KaMiO2VUMEOYhb | **the text**: all pages but the two below |
   | `hvd-hwsqbh-1798595216.pdf` (265 MB) | 1emt_jxjPFQBSUJOUUwx5hMmKZk09KYXX | **the pictures only** (grey; the reduced file is pure black and white, which spoils the engravings) and the title page for the cover |
   | `Boxiana_Or_Sketches_of_Ancient_and_Moder.pdf` (33 MB) | 1Z-GBoam7EnkV_6YP7DkgVjFWXAjVwa-m | **printed pp. 229–230 only** (its PDF pages 252–253): Harvard's leaf has a torn corner |
2. Page images: `pdftoppm -gray -jpeg -scale-to 1800` of the reduced PDF, PDF page N = `pNNNN.jpg`, pages 11–705; then p0252 and p0253 from the
   Google PDF's pages 252 and 253 in the same way. Cache them in Drive, in a folder of their own.
3. Draft, corrections, judge, and the rest as usual. `book.json` is begun (sources, the two leaves from the other copy, divisions
   other than chapters).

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

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|

## Known issues
