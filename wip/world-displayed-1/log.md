# The World Displayed, Volume 1 — Smart, Goldsmith, and Johnson (1795)

IA: worlddisplayedor01smar (Boston Public Library, John Adams Library: John Adams's own copy; 534 leaves, 400 ppi).
Other scans looked at (by the search subagent, 2026-12-18): the London first edition (1759–61, 20 small volumes) only as
Google scans (…smargoog, …unkngoog); a 1814–15 edition (Google). Request: r003 (Tom's IA bookmarks, rated High).
Edition: the first American edition, “corrected & enlarged, in eight volumes” (Philadelphia, Dobelbower, Key, and
Simpson, 1795), as Tom's bookmark; vol. I runs from Johnson's introduction to the conquest of Peru.

## Status
Stage reached: (a) scan check PASS; reader draft running (leaves 4–522).   Next step: when the draft ends, check log.jsonl for errors, `ocr_fallback.py` for refused pages, `normalize.py`, commit; then the corrections pass (workflow §3).
Drive cache: folder 1zt46j019759eXYgD5O7pJApIpf5WcUIA, upload running (67 parts).   Context used: 8% at start.

## Page map
p0000 hidden (IA) · p0001 front cover · p0002 bookplate (John Adams Library, BPL) · p0003 blank flyleaf · p0004 frontispiece (Columbus describing the countries he had discovered; Thackara sc.) · p0005 engraved title page (W. Harrison sen. sculp.; library mark "3608/2" by hand) · p0006 verso (shelf mark by hand) · p0007 Contents · p0008 Directions for placing the plates · p0009–p0042 Introduction pp. 1–34 (offset 8) · p0043 blank, p0044 plate (St. Salvadore, faces p. 35) · p0045–p0088 pp. 35–78 (offset 10) · p0089 blank, p0090 plate (200 foot, 20 horse, faces p. 79) · p0091–p0200 pp. 79–188 (offset 12) · p0201 plate (Tabasco), p0202 blank · p0203–p0300 pp. 189–286 (offset 14) · p0301 plate (Montezuma in irons), p0302 blank · p0303–p0424 pp. 287–408 (offset 16; p. 400 = p0416 blank) · p0425 blank, p0426 plate (Cacique Quarequa, faces p. 409) · p0427–p0522 pp. 409–504 (offset 18; ends "End of the first volume", printer's imprint) · p0523–p0527 blank endleaves · p0528 back cover · p0529–p0533 hidden (IA).
Sections: Introduction p0009 (1) · First Voyage p0033 (25) · Second, Third Voyages (57, 87, from the contents) · Fourth Voyage p0123 (115) · Digression (contents 105?) · Discoveries … to Cortes's Expedition p0161 (153; contents says 149) · Conquest of Mexico p0192 (180) · Golden Castile p0417 (401) · Conquest of Peru p0443 (425).
Misprinted folio: p0471 prints "423" for 453. Weak type on p. 435 (p0453). No marginalia by Adams seen; library marks only.
Scan check (subagent, all 14 sheets, every folio read on header crops, 18 joins, ~70 leaves full size or in strips), 2026-12-20: PASS.
Draft: leaves 4–522.

## Decisions
- Eighteenth-century type (long s, catchwords, signatures). `workflow.md` "Not yet solved" asks for a two-draft sample
  first. Done in small: a reader draft of five pages (pp. 1–2, 27, and two of the Mexico section) kept the old
  spellings (“untill”, “expence”, “Mean while”) and long s → s throughout. Assumed: the standard pipeline (reader draft,
  checker corrections pass, reader judge); the re-transcription check measures the result (five or more errors → 20 more
  pages and a look for the cause). Two full independent drafts would need review.py to compare full texts (a tool change).
- Authors as on the engraved title page: “Smart, Goldsmith, & Johnson” (the attributions are the publishers'; Johnson's
  share is the introduction).

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|
| sample draft | 2026-12-20 | reader, claude:claude-opus-5-5 | 5 | 0.36 | pp. 1–2, 27, p0250–p0251; scratch only |

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|

## Known issues
