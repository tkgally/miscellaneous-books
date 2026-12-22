# A New and Accurate History and Survey of London, Volume 1 — John Entick (1766)

IA: bim_eighteenth-century_a-new-and-accurate-histo_entick-john_1766_1 (microfilm, 520 leaves, 800 ppi, grey). Other scans
looked at (search subagent, 2026-12-18): Google scans only (anewandaccurate00entigoog … 05entigoog; tif, no jp2).
Request: r003 (Tom's IA bookmarks, rated High; volume 1 of a multivolume work). Edition: the first (London, Dilly, 1766, four volumes).

## Status
Stage reached: page files made and structured; four subagents proofreading (2026-12-22). Next step: apply their proposals, summary, preflight,
confirm the check's spots (check/todo.tsv), rendered look, publish. Drive cache: folder 1K6zDRhtDYXw4pEsrlXefgTB_4PqbkbJd, all 48 parts uploaded.

## Page map
p0000 = p0001 (the same image twice): frontispiece portrait of Entick · p0002 title page · p0003 blank verso (library stamp) · p0004 dedication ·
p0005 blank · p0006–p0069 = pp. 1–64 (offset 5) · p0070–p0071 black film frames · p0072–p0103 = pp. 65–96 (offset 7) ·
p0104–p0105 black frames · p0106–p0299 = pp. 97–290 (offset 9) · p0300 blank side of the plate · p0301 plate, Sir William
Walworth (faces p. 291) · p0302–p0468 = pp. 291–457 (offset 11) · p0469–p0470 = pp. 456–457 shot again · p0471–p0509 = pp. 458–496
(offset 13) · p0510–p0511 black frames · p0512–p0519 = pp. 497–504 (offset 15).
Misprinted folios: p0515 "498" for 500, p0516 "499" for 501, p0519 "500" for 504.
Chapters: Introduction p0006 · I p0008 · II p0030 (mid-page) · III p0083 · IV p0128 (summary runs on to p0129) · V p0193 (text p0194) ·
VI p0235 (text p0236) · VII p0294 (text p0295) · VIII p0341 (text p0342) · IX p0387 · X p0443 (summary runs on to p0444).
Lists of mayors: p0144–5, p0191–3, p0211–2, p0234–5, p0293–4, p0340–1, p0349–50, p0356–7, p0385–6, p0426–7, p0443, p0461, p0518–9.
Tables: p0216, p0252, p0254–5, p0260. Verse: p0039, p0303, p0404. Inscription p0020. Latin p0028–9, p0080.
Ornaments: p0006 head-piece, p0008 band. Notes over a page: p0008, p0028, p0069→p0072, p0082–4, p0094, p0121, p0222, p0237, p0441.
Blots: p0309 "fixt" and p0341 "defence", "Oldcastle" (fixt read in the second copy). Show-through heavy on p0069, p0129,
p0137–8, p0153, p0348, p0355, p0360, p0363, p0436, p0440, p0443, p0478, p0482, p0485, p0489–90, p0493.
Scan check (three subagents, a third each, every folio on header crops, every page on strips; the session looked at sheets 1–3 and the
odd leaves), 2026-12-22: PASS.
Second copy: anewandaccurate02entigoog (Google, vol. 1, bilevel; PDF page = printed page + 10 to p. 290): it has no leaf at the
places of the black frames, so no plate is missing there; its only plates are the portrait and Walworth. Its p. 155 has no
side-note where our p0164 shows a smudge in the margin (an ink offset, not text).
Draft: leaves 1–69, 72–103, 106–468, 471–509, 512–519.

## Decisions
- Six-page sample draft (p0008, p0157, p0191, p0258, p0400, p0519), 2026-12-22: long s, side-notes, and lettered notes read
  as printed, the film's black borders and the slice of the facing page ignored. The standard pipeline is used, as for
  *The World Displayed* vol. 1.
- `text_widths.py` is no use on this film (the black borders count as ink): the scan check looked at the edges by eye.

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|
| sample draft | 2026-12-22 | reader, claude:claude-opus-5-5 (medium) | 6 | 0.52 | scratch only |
| draft | 2026-12-22 | reader, claude:claude-opus-5-5 (medium) | 511 | 38.73 | no errors, no refusals, one 〓 (p0309, a blot) |
| corrections | 2026-12-22 | checker, claude:claude-sonnet-5-5 (medium) | 511 | 19.12 | 215 changes (130 words, most of them side-note positions); no outliers |
| judge | 2026-12-22 | reader, claude:claude-opus-5-5 | 137 spots / 85 pages | 3.98 | 67 draft, 68 verified, 2 by hand |

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|

## Known issues
