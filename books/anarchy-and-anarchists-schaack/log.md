# Anarchy and Anarchists — Michael J. Schaack (1889)

IA: anarchyanarchist00schailli (University of Illinois Urbana-Champaign; 710 images).
Request: r003 (High). Edition: Chicago, F. J. Schulte, 1889; no edition question.

## Status
Published, v1 (2026-12-26). Nothing left to do.
Drive cache: folder 1SUTLJSNyAZbkNIulweBKoK1MdzulXZrr, all 80 parts uploaded.

## Page map
p0001 cover · p0002–p0005 bookplate, slips, blank · p0006 frontispiece · p0007 title (i) · p0008 copyright · p0009 dedication ·
p0010 blank · p0011–p0012 preface · p0013–p0021 contents · p0022 plate (p. 16; no p. 1) · p0023 ch. I (p. 17) ·
p0023–p0694 text, ch. I–XXXVIII (printed = leaf − 6; pp. 689–690 do not exist) · p0695–p0698 Appendix A (leaf − 4) ·
p0699–p0702 list of illustrations · p0703 on blank and back cover. No index or advertisements.
Full-page plates (counted in the numbering): p0022 p0041 p0045 p0057 p0063 p0069 p0075 p0084 p0091 p0097 p0115 p0120
p0146 p0148 p0245 p0275 p0295 p0342 p0349 p0354 p0371 p0387 p0416 p0459 p0517 p0601 p0639 p0651 p0665 p0675 (some
sideways). About 180 pages with pictures. Scan check: subagent, all sheets and a sample at full size: good.

## Decisions
- The cover image is the title page (the title on the embossed front cover is hard to read).
- The contents give each chapter a short title of the editor’s (proposed by a Sonnet subagent from the printed
  summaries); each chapter opens with the printed summary (assumed).
- The quotations printed in smaller type (testimony, speeches, documents, lists) are block quotations. The drafts
  marked only some of them: every paragraph was classified by the baseline spacing in tesseract’s hOCR (27–28 px
  small, 32–33 px body at 1800 px; lines of one word left out) and the pages rewrapped by a script.
- The plate facing p. 17 (p0022, numbered p. 16) and the frontispiece are placed with `frontispiece`.
- The list of meeting places in Appendix A is set as verse lines; the names on pp. 692–694 as a three-column table.
- Publisher’s device on the title page: an ornament.

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|
| draft | 2026-12-26 | reader, claude:claude-opus-5-6 | 697 | 53.36 | no refusals |
| corrections | 2026-12-26 | checker, claude:claude-sonnet-5-6 | 696 | 24.37 | p0638 refused by the model’s safeguards; not retried |
| judge | 2026-12-26 | reader, claude:claude-opus-5-6 | 9 spots | 0.36 | |
| check | 2026-12-26 | reader, claude:claude-opus-5-6 | 40 | 4.55 | no differences |

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|
| 1 | 2026-12-26 | PASS, 0 waived, tools@b6b91be9 2026-12-25 | 40 pages, 21,176 words: 0 differences, 0 errors (rate 0.00 per 1,000 words) | first publication |

## Spot-read
Subagent on the reader model: title page to preface, verse, tables, footnote pages, appendix, preflight’s lists and
tesseract’s word items, about 25 pages for the block quotations. 39 edits (18 printer’s errors marked `[[corr]]`).
Context used: 24% at the build.

## Known issues
- p0638 has one reading (the reader’s draft) and a tesseract comparison of its words: the corrections pass refused
  it. Its joins with the pages before and after were not looked at by the spot-read.
- Left as printed, doubtful: “Bélz” (p0144; “Belz” elsewhere), “Primose Hill” (p0048), a few names in the lists of
  Appendix A and the list of illustrations that end with a comma or no stop.
- Plates with numbered keys inside the picture (p0075, p0097, p0115) also have the keys as caption text.
