# History of the Mongols, Part I — Henry H. Howorth (1876)

IA: historymongolsm01howogoog (Harvard University, Google scan; 789 images). Request: r003 (Tom's bookmarks).
Edition: the only usable scan of Part I (queue row).

## Status
Published 2026-12-23 (v1). Nothing left to do.
Drive cache: folder 1mYpvsWgjT7RAEwifhLRzePwVUE1J4k7I, all 85 parts uploaded.      Context used: about 30% at publishing.
The Drive parts hold the main scan's images of p0457, p0463, and p0647; the pages were read from the other scan (below).

## Page map
p0000 Google notice · p0001–p0006 blank · p0007 title · p0008 library stamp · p0009–p0012 contents (numbered 1–4) ·
p0013 dedication · p0014 blank · p0015–p0024 preface (v–xiv) · p0025–p0038 introduction (xv–xxviii) ·
p0039 = p. 1 (leaf = printed + 38) to p0730 = p. 692 · p0731–p0781 Notes, Corrections and Additions (pp. 693–743) ·
p0782–p0788 blank. Chapters I–XII: p0039, 0065, 0087, 0154, 0225, 0322, 0422, 0493, 0535, 0572, 0628, 0719.
No index, no advertisements. Genealogical tables: p0072–p0074, 0224, 0321, 0421, 0433, 0472, 0552, 0627, 0651, 0718
(and perhaps small ones). Transcribed: 7, 9–13, 15–781.
Scan check (subagent, 2026-12-23): all 20 sheets; no page missing, cut off or hidden; heavy bitonal inking, worst in
footnotes. The two folding maps by Ravenstein ("in pocket at end of volume") are not in the scan.

## Decisions
- p0457, p0463, p0647 (printed 419, 425, 609): white patches hide part of the text in the main scan (the scan check
  missed them; the draft's 〓 marks showed them). Read from india.history.resource.86744 (nn 453, 459, 643), same
  setting (`source.extra_leaves`).
- (assumed) Footnote marks the printer left out are supplied, without `[[corr]]` (it cannot hold one): p0274 ‡ (least
  sure), p0296 *, p0298 ‡, p0336 ‡, p0561 ¶, p0565 *, p0655 **, p0721 ‡.
- Two "tables" that are plain lists are typed: p0074 (two parallel columns), p0538. The other genealogies are pictures.
- Contents: every section heading, and Chapter I's run-in capital headings, are entries (`toc_entries`); Chapter I is
  not split into pages (about 30 short sections).
- p0081: a page number in a note is an ink blot, marked `[[gap]]`. p0576–p0577: opening quotation marks of inner
  paragraphs supplied (style.md). p0394 `keep_hyphens` (battle-field).
- Cover picture: the title page.
- (assumed) Published without the two maps, said in notes_on_text: a missing picture does not fail a scan (workflow §1).
- (assumed) Genealogical trees are pictures cropped from the page, not typed: the markup has no form for a tree.

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|
| Draft | 2026-12-23 | reader, claude:claude-opus-5-6 | 773 (+4 sample, 3 redone) | 65.98 | none refused |
| Corrections | 2026-12-23 | checker, claude:claude-sonnet-5-6 | 773 (+3) | 30.27 | 64 spots |
| Judge | 2026-12-23 | reader | 64 spots | 2.42 | draft 34 / verified 30 |
| Scan checks | 2026-12-23 | two subagents (Opus) | judge spots, preflight and tesseract lists, front matter, notes, headings | — | 21 judge readings changed; about 45 printer's errors marked |
| Check | 2026-12-23 | reader | 40 | 4.68 | 11 differences, 0 errors |

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|
| 1 | 2026-12-23 | PASS, 0 waived, tools@9c39d10 | 0 errors in 19,852 words (40 pages) | |
| 2 | 2026-12-24 | PASS, 0 waived, tools@7a00545 | copied from v1 (text unchanged except the listed fixes) | Two errors found by the quality audit of 2026-12-24 (p0570 “fac-simile” for “facsimile”, a line-end hyphen; p0670 “Sensen” for “Senzen”). Rendered look: 14 views and the two changed chapters, no problems (2026-12-24) |
| 3 | 2026-12-29 | PASS, 0 waived, tools@e4902db | copied (text unchanged except the listed fix) | Quality audit of 2026-12-29: p0550 the print has “Aute” (turned n), now marked `[[corr Aute|Ante]]`. Rendered look: 14 views, no fault. |

## Known issues
- The two maps are not in the scan.
- Footnote figures in the heavy inking are the weakest readings: a check of 240 notes found 3 wrong figures (fixed);
  some others probably remain.
- p0067, p0389, p0555: a closing quotation mark whose opening cannot be told (left as printed).
- Rendered look 2026-12-23: 14 views, no fault.
