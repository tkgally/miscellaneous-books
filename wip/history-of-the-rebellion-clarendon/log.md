# The History of the Rebellion and Civil Wars in England; also his Life — Clarendon (1843)

IA: 10225089bsb (Bavarian State Library; 1379 images). Other scans looked at: in.ernet.dli.2015.72239 (same
edition; rejected as the main scan: foreign pages (another book's index), an upside-down page, truncated and faded
leaves; used for p. 646 only).
Request: r003 (High). Edition: Oxford, 1843, one volume (the queue row's; History, Life and Continuation).

## Status
Stage reached: (a) scan checked, page map, Drive cache; draft running.
Next step: python3 tools/ocr_model.py --model reader --prompt prompts/transcribe.md --images $B/dimg --out wip/history-of-the-rebellion-clarendon/draft --workers 10
  ($B/dimg = symlinks to the page images of the leaves 7, 9, 11-655, 655a, 657-1374; fetch with drive_cache.py)
Drive cache: folder 1c5p2xAhByMefa_rWss2YtEKNdtzUXBdX, all 189 parts uploaded.      Context used: 17% after the scan check.

## Page map
Offset: leaf = printed page + 10, from p. 1 (p0011) to p. 1364 (p1374). No contents, no roman-numbered front matter.
p0000 library cover sheet; p0001-p0006 binding and blanks; p0007 title; p0008 blank; p0009 Advertisement; p0010 blank.
p0011-p0920 History (pp. 1-910). p0921 Life title; p0922 blank; p0923-p0924 Preface (pp. 913-914, one column);
p0925-p1001 Life, Parts I-VI; p1002-p1292 Continuation; p1293-p1358 Index to the History; p1359-p1374 Index to the
Life (three columns); p1375-p1378 blanks and binding.
Book starts: I p0011, II p0052, III p0078, IV p0125, V p0194, VI p0299, VII p0386, VIII p0486, IX p0550, X p0603,
XI p0651, XII p0714, XIII p0756, XIV p0801, XV p0841, XVI p0874 (several start partway down a page).
Life parts: I p0925, II p0948, III p0968, IV p0983, V p0985, VI p0993.
Scan check 2026-12-25 (subagent, all sheets and running heads): p. 646 missing (taken from the DLI copy as p0655a;
p0656, a duplicate of p. 648, left out); nothing else missing or out of order. Right column of versos squeezed
into the gutter (worst p1248-p1286), readable. Pencil underlining by an owner, heavy in Books I-IV. Running-head
misprints: p. 562 headed 652, p. 676 headed 667, p. 673 dated 1684.

## Decisions
- Whole-page drafts of the 2140 px page: a two-page test against --quarters differed only in apostrophes.

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |
|---|---|---|---|---|---|

## Versions
| Version | Date | Preflight stamp | Audit | Notes |
|---|---|---|---|---|

## Known issues
