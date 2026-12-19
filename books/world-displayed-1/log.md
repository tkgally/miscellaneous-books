# The World Displayed, Volume 1 — Smart, Goldsmith, and Johnson (1795)

IA: worlddisplayedor01smar (Boston Public Library, John Adams Library: John Adams's own copy; 534 leaves, 400 ppi).
Other scans looked at (by the search subagent, 2026-12-18): the London first edition (1759–61, 20 small volumes) only as
Google scans (…smargoog, …unkngoog); a 1814–15 edition (Google). Request: r003 (Tom's IA bookmarks, rated High).
Edition: the first American edition, “corrected & enlarged, in eight volumes” (Philadelphia, Dobelbower, Key, and
Simpson, 1795), as Tom's bookmark; vol. I runs from Johnson's introduction to the conquest of Peru.

## Status
Published, version 1, 2026-12-20. Drive cache: folder 1zt46j019759eXYgD5O7pJApIpf5WcUIA, all 67 parts. Context at publication: 24%.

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

- Judge spots (all looked at on crops, 2026-12-20): p0226 was drafted with long s typed as f (12 spots; the judge sided with
  the draft each time): the page taken from the corrections pass, which has none; no other page has such words (grep of
  common long-s words). Printer's errors marked: Portuguse (p0022), Colombus (p0087), perfidous (p0296), receceived
  (p0325, a line-end “re-” then “ceceived”), ventered (p0509), the heading “Chaper XVIII” for Chapter XVII (p0390). Kept as
  printed (period or variant spellings): vengence, lightening, endevouring, “30 south latitude” (p0448).
- Chapter openings are a large initial and small capitals: all made `X<sc>…</sc>` by script (the stages varied);
  p0371 “A Ship” is printed in lower case after the initial and kept so.
- The corrections pass centred every line of the printed contents (p0007): the draft's page kept.
- Plate captions printed over two lines (“COLUMBUS / describing …”) are one caption line.

- Spot-read (subagent, crops): every preflight look-item (62) and the front matter. Fixed: p0106 “succesful” (printed
  ſuccefsful), p0442 “goverment” (a line-end join), p0477 an accent the print lacks (Balancazar). Printer's errors marked
  `[[corr]]` (about 35 in all): aud ×2, suceeeded, couse, discoverd, aequainted, fieet, solders, recived, divded, particulary,
  caried, appearace, inhabitans, vilages, ofter (after), generaly, forccs, hvaing, confidenc, opon, covincing, marhed,
  Charlcs, promissing, six doubled words (the the, in in, was was, passable passable, of of, own own), and two syllables
  wrong across page joins (In-|pians, ad-|admiration). Kept: lading, pease, hook (real words), “30 south latitude”.
  p0354 “van-|guard” made van-guard (the book prints it so in mid-line).
- Contents: the printed contents lists the sections only; the editions give each section as a part with its chapters
  (“Chapter I.” etc.; the long chapter summaries are not in the entries); the Digression is “Chapter IV. A Digression”.
- Re-transcription check: 20 pages, 6 errors: 5 of the session's own making (it had set chapter openings in small
  capitals and removed the italics of “Chapter” in headings; both put back as printed in every chapter) and “Charlcs”
  printed, silently corrected. 20 more pages (seed “… more”): 1 error, “promissing” silently corrected. All fixed.
  The cause of the pipeline's own errors: models correct misprints (`lessons.md`, carelessly printed book).

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|
| draft | 2026-12-20 | reader, claude:claude-opus-5-5 (medium) | 519 (leaves 4–522) | 35.36 | no errors, no refusals, no 〓 |
| corrections | 2026-12-20 | checker, claude:claude-sonnet-5-5 (medium) | 519 | 17.57 | 52 changes (38 words); no outliers |
| judge | 2026-12-20 | reader, claude:claude-opus-5-5 | 40 spots / 28 pages | 1.16 | 30 draft, 9 verified, 1 by hand |
| re-transcription check | 2026-12-20 | reader, claude:claude-opus-5-5 | 20 + 20 | 4.05 + decide | 8 differences, 7 errors (all fixed) |
| sample draft | 2026-12-20 | reader, claude:claude-opus-5-5 | 5 | 0.36 | pp. 1–2, 27, p0250–p0251; scratch only |

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|
| 1 | 2026-12-20 | tools@d987860 2026-12-19 | re-transcription check: 40 pages, 12,242 words, 8 differences, 7 errors, 7 fixed | First version. 0 waivers |

## Known issues

## Illustrations (crop subagent, 2026-12-20; crops looked at)
| Image | Caption as printed | Alt |
|---|---|---|
| p0004-1 | (above: Frontispiece.) Columbus describing the Countries he had discovered. (Thackara Sc.) | Columbus and companions seated at a table over a map |
| p0044-1 | Columbus taking possession of S<sup>t</sup>. Salvadore in America. (Thackara Sc.) | Armoured Spaniards with a cross banner land among kneeling men on a shore |
| p0090-1 | (above: Vol. I.) Columbus with 200 Foot, 20 Horse, & 20 Wolf Dogs, assisted by a body of the Islanders defeats 100,000 Indians. (Scot & Allardice sc.) | Mounted Spaniards and dogs charging and routing feather-clad Indians |
| p0201-1 | (above: Vol. I.) The Engagement between the Spaniards and People of Tabasco & their manner of fortifying themselves. | Armoured Spaniards fighting Indians in a marsh, palisaded village behind |
| p0301-1 | Cortes orders Montezuma to be put in Irons (no stop) | Montezuma slumped in a chair before Cortes and soldiers with halberds |
| p0426-1 | The Cacique Quarequa & his Indians fall upon Nunez and his Spaniards but are defeated and great numbers torn to pieces by Dogs (no stop) | Spanish soldiers and dogs attacking Indians, bodies lying before houses |
| cover | the engraved title page p0005 (the cloth cover has no title) | |
