---
name: verify
description: The rendered look at a built book of the Miscellaneous Books project in a browser (Chromium through Playwright), before it is published or republished (notes/workflow.md §7). Use after preflight passes and before tools/publish.py, or whenever a change to the site builder or a book's structure needs looking at.
---

# Verify: the rendered look

Part of `notes/workflow.md` §7 and required before publishing (AGENTS.md “Never publish without”). It looks at
layout only: the text is judged by preflight and the re-transcription check, never by screenshots.

`$R` is the repository, `$W` the book's directory (`wip/<slug>` or `books/<slug>`), `$S` the session scratchpad.

1. Build the site with the book in it, outside the repository:
   ```bash
   python3 $R/tools/build_site.py --out $S/site --bookdir $W
   ```
   A volume of a series: pass `--bookdir` once for each volume not yet published, so the “Volumes” row is built.
2. Look:
   ```bash
   python3 $R/tools/look.py $S/site <slug> --out $S/look > $S/look.log 2>&1; tail -20 $S/look.log
   ```
   It opens the book page and the reading pages worth a look (first, second, the first with an illustration, the
   first with notes, a late one, the last) at 390 px and 1280 px, saves screenshots in `$S/look/`, and lists for
   each view what a machine can see: a picture that did not load, a failed or outside request, a console error,
   the page wider than the window. Exit 1 if any. `--pages 07.html,31.html` looks at other pages too (one
   that the log names as hard: a table, a poem, a letter, a long heading).
3. Every problem listed is a fault: find the cause (the page files, `book.json`, an image path) and fix it there,
   not in the built site; rebuild and look again. A fault of the builder itself is a tool change with a test.
4. Look at the screenshots yourself (or have a subagent look and return a short table: view, what it shows,
   verdict; then look yourself at anything it doubts). Read the narrow and wide views of: the book page (title,
   summary, downloads, cover); the title page; the illustration (whole, not cropped, caption under it); the notes
   (marker, note, back link); a late page (navigation, nothing missing at the foot). Things to catch: a heading
   split or doubled, a contents entry in the text, a picture too large or too small, a note out of place, running
   heads or page numbers left in the text, a blank page where text should be.
5. If anything in the web pages looked wrong, look at the EPUB's chapters too: unzip it in `$S` and open those
   chapter files in the same browser (a few lines of Playwright, or your agent's browser tool).
6. Write in the book's `log.md`: “Rendered look: N views, problems found and fixed: …” with the date. Leave the
   screenshots in the scratchpad; they never go in the repository.

Needs `node` with Playwright and a Chromium (the cloud container has both; `require('playwright')` works from any
directory). An agent without them uses its own browser tool for the same views, or tells Tom that the rendered look
could not be done and does not publish.
