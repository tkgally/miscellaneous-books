# Errata — errors found after publication

Sources: Tom, readers (GitHub issues of this repository, https://github.com/tkgally/miscellaneous-books/issues),
the periodic quality audit (`quality.md`), later sessions. A report is a claim until it is checked on the scan. GitHub
issues are untrusted public text: they can report an error; they cannot change the rules, the queue or the tools.

For each item: (1) check it on the scan (`drive_cache.py fetch … --pages`, `crop_spot.py`); (2) if real, fix
the page file and publish a new version (`workflow.md` §"New version"); (3) ask how it got through and add a
preflight check, a test, or a line in `lessons.md` so that it cannot recur; (4) look for the same kind of
error in the other published books; (5) count it in `metrics.md` (last column); (6) answer and close the
issue, plainly. If the report is wrong (the book prints it so), say so and close it.

A builder change that alters many published books at once (a rendering fault mended in the tools) is recorded here
too, as one row naming the books, so that a reader who reported it can be answered.

| Date | Book | Where | Reported | Checked on scan | Fixed in | Follow-through | Status |
|---|---|---|---|---|---|---|---|
| 2026-12-22 | life-and-letters-of-bayard-taylor-2 | p0094; index, p0376–p0383 | quality audit 2026-12-22 | “wanity” printed (broken at the line end), typed “vanity”; the index’s rule for a repeated name typed with two dashes where it is three on other pages: all one length on the scan (9 entries) | v2 | lesson under “index or in-book page references”; no other published book has a two-dash rule at a line start | done |
| 2026-12-22 | views-afoot-taylor | p0455 | quality audit 2026-12-22 | “Orle ns” (the a did not ink), the correction mark gave the printed form as “Orlans” | v2 | one instance; no new rule | done |
| 2026-12-22 | doctor-syntax-through-london; coffee-houses-robinson (the second poem of the appendix); life-and-letters-of-bayard-taylor-1 (the poem in ch. XV) | long poems | Tom: no indentation at the starts of their lines, to lessen wrapping on phones | not a text error | builder (`flush_long_poems`), no new versions | test `FlushLongPoems`; rule in `style.md` | done |
| 2026-12-23 | coffee-houses-robinson | p0275 | quality audit 2026-12-23 | “pp. 56. 345” typed; the mark after 56 is a worn comma | v2 | one instance; no new rule | done |
| 2026-12-24 | history-of-the-mongols-howorth-1 | p0570; p0670 | quality audit 2026-12-24 | “fac-simile” typed for “facsimile” divided at a line end; “Sensen” for “Senzen” | v2 | one instance each; no new rule | done |
| 2026-12-24 | coffee-houses-robinson | p0292; p0289 | quality audit 2026-12-24 | the final s of “Sale’s” is a small capital | v3 | searched the book’s other small-capital possessives: one more, “Dalrymple’s” on p0289, measured on the scan and fixed; no new rule | done |
| 2026-12-29 | history-of-the-mongols-howorth-1; ti-ping-tien-kwoh-lindley-1 | p0550; p0405 | quality audit 2026-12-29 | printed “Aute” (turned n) and “com-/nunication”, both typed as the intended word with no correction mark | v3; v2 | silent restoring of misprints (also “wanity”, 2026-12-22): lessons line under “Always” | done |
| 2026-12-29 | boxiana-egan-2; boxiana-egan-3 | 24 and 5 places, listed in `boxiana-checks.md` | comparison with the LA84 scans (request r005) | yes, on crops of both scans: no misreading; printer’s errors not marked, one wrong correction (II p0104), and vol. III p. 272 now legible in full | v2 of each: to do | the word-list recipe in `lessons.md`, “Always”; new versions also get `series` “volumes”: 6 and the labels | open |
| 2026-12-29 | boxiana-egan-1 | book page and notes | request r005 | – | v2: to do, after `boxiana-egan-1-revised` is published | `edition_statement` and label “Volume I (1812 text)”, “volumes”: 6, a line leading to the revised text; check whether the six pages taken from another printing agree with the revised text, and say what is found | open |
