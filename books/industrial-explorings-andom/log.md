# Industrial Explorings in and around London — R. Andom (1895)

IA: industrialexplor00andoiala (University of California Libraries, UCLA copy; 328 leaves, 500 ppi). Other scans: none
looked at beyond the search subagent's choice (2026-12-18). Request: r003 (Tom's IA bookmarks, rated High).
Edition: London, James Clarke & Co., 1895 (the title page is dated 1895; the preface is signed Woodford, August 1895). One edition known.

## Status
Published, version 1, 2026-12-22. Drive cache: folder 1xJrVmirW6C6WuRxswqBHqWiu84CIZ8-J, all 24 parts. Context at publication: 27%.

## Page map
p0001 front cover (pictorial, title readable) · p0002 UCLA bookplate · p0003–p0006 blank · p0007 half-title · p0008 blank ·
p0009 title page · p0010 blank · p0011 dedication (to himself, centred) · p0012 blank · p0013–p0015 Preface pp. v–vii (drawings p0013, p0014) ·
p0016 blank · p0017 Contents (p. ix) · p0018 blank · p0019–p0023 Prologue pp. xi–xv (drawings p0019, p0022) · p0024 blank ·
text p0025 = p. 1 (offset 24) to p0319 = p. 295 (“Finis” drawing) · p0320 printer's imprint · p0321–p0329 endpapers, date slip, back board, colour cards.
Chapters (leaf = page): Piano-Land p0025=1 · Rope-Land p0047=23 · Tram-Land p0069=45 · Candle-Land p0087=63 · Gas-Land p0113=89 ·
Paper-Land p0135=111 · Soap-Land p0158=134 · Pottery-Land p0184=160 · Match-Land p0209=185 · Rubber-Land p0235=211 · Wire-Land p0260=236 · Sweet-Land p0288=264.
Each chapter opens with a pictorial initial letter (a drawing holding the first letter). About 100 drawings by T. M. R. Whitwell in the text, most with a caption in small capitals.
Scan check (session, 2026-12-22): all 9 sheets looked at; folios followed (p0040=16, p0080=56, p0120=96, p0160=136, p0200=176, p0240=216, p0280=256, p0319=295), offset 24 throughout;
p0170 at full size: clean, large type. text_widths: 30 leaves, all pages with drawings or chapter openings, complete. No damage, no advertisements. PASS.
Draft: leaves 7–320.

## Decisions
- Spot-read (subagent, on crops; its [[corr]] marks looked at by the session): `[[corr bis|his]]` p0027 and `[[corr aud|and]]` p0101 (wrong letters in print); p0030 bonâ as on p0045; p0022 a paragraph broken by a picture joined (`[[cont]]`); ten captions put in the same capitals as the others (captions are printed in capitals). keep_hyphens: rolling-stock, half-hours, engine-house, show-rooms, travel-stained. No opening quotation mark is printed at the openings of Paper-Land and Wire-Land (left as printed). Crops: type beside seven drawings painted out in the paper tone; show-through lightened.
- Pictorial initials (12 chapter openings): the drawing is an `[[image:]]` listed in `ornaments` (shown small), and the letter is also typed in the text (assumed; easily changed).
- The book's title printed above “In Piano-Land” (p0025) left out, as a running title (the verifier dropped it, the judge agreed); said in `notes_on_text`.
- Prologue: kind introduction; the Preface's and Prologue's slightly smaller type is the division's own type, not a quotation.
- Contents: the printed contents (twelve chapters plus the Prologue), no entries of the editor's: each chapter is about 22 pages.
- Judge spots on crops: p0128 “cn” and p0194 “neighbocrhood” are broken letters (o, u), typed as set (“on”, “neighbourhood”); p0080 “why” lower case as printed (the verifier's capital not applied).
- p0013: the draft dropped a line beside the picture (“what earthly use … understand.”); the corrections pass restored it.
- 14 pages had `[[page N]]` and a picture on consecutive lines, so `move_pictures.py` left the picture before the continued paragraph (preflight `compile`: [[cont]] not at the page top); split by hand, then the tool moved them. The tool now does this itself (test `MovePictures`).

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|
| draft | 2026-12-22 | reader, claude:claude-opus-5-5 | 314 | 20.73 | no refusals, no errors |
| corrections | 2026-12-22 | checker, claude:claude-sonnet-5-5 | 314 | 10.56 | 40 changes; 1 not applied |
| judge | 2026-12-22 | reader, claude:claude-opus-5-5 | 25 spots | 0.77 | 20 verified, 5 draft |
| check (read) | 2026-12-22 | reader, claude:claude-opus-5-5 | 20 | 2.04 | 3,934 words, 0 differences |

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|
| 1 | 2026-12-22 | tools@31b0ff5 2026-12-21 | re-transcription check: 20 pages, 3,934 words, 0 differences, 0 errors | First version. No waivers. |

## Known issues
- Captions are printed in capitals; their upper and lower case within compounds is not uniform (“Engine-room”, “Car-Building”).
- The title page sets “Industrial” to the left and “Explorings” to the right; the markup has no left alignment, so the first is centred.
- Author's death date not found; left out.
