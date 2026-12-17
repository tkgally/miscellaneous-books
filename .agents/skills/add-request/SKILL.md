---
name: add-request
description: Turn a request of Tom's (a book by title and author or IA link, all books of a kind by an author, the volumes of a work, a run of a periodical) into rows of data/queue.json for the Miscellaneous Books project, choosing an Internet Archive scan for each book or volume. Use when Tom asks for books, or when an open request has books not yet queued.
---

# Add a request

Policy: `notes/selection.md` (read it first). This is the procedure. Written for any agent: subagents may do the
searching (step 3); an agent without them does it itself.

1. **Record the request before acting on it.** Add it to `data/queue.json` `requests` in Tom's own words:
   `{"id": "r00N", "date": "<today>", "words": "…", "status": "open"}` (the next free id). Anything he said about
   order or preferences goes in `words` too, and a standing preference also in `notes/preferences.md`. Run
   `python3 tools/ledger.py check`, commit and push now.
2. **Resolve it into works and volumes.** One book → one work. A set (“the novels of X”) → list the works it covers
   from a reliable bibliography, and keep those Tom's words cover; a kind of work the words leave in doubt is a
   question for him (step 6), not a guess. A multivolume work → one row per volume. A periodical → one row per issue
   or bound volume. Leave out what is already published or queued (`data/queue.json`), and tell Tom so.
3. **Search IA** for each work: `python3 tools/ia.py search 'title:(…) AND creator:(…)'` (texts before 1931 are added
   by the tool), or the advanced-search API with curl
   (`https://archive.org/advancedsearch.php?q=…&fl[]=identifier,title,creator,date,publisher,imagecount,contributor&rows=50&output=json`),
   then `python3 tools/ia.py meta <id>` for the promising items. About one request a second to any host; no large
   downloads at this stage (the scan itself is fetched once, by `digitize-book`). Subagents given a list of works,
   the rules of `notes/selection.md` §"Choosing the scan" and §"Editions that differ" in full, and asked for a table
   (work, identifiers looked at, edition, contributor, images, jp2 present, ppi, choice and why, doubts) can do this
   in parallel; check a sample of what they return, and check every proposed row against the queue yourself.
4. **Choose a scan per volume** (`notes/selection.md` §"Choosing the scan"): complete, `_jp2.zip` present, a library
   scan rather than Google's `…goog`, the first edition or the earliest good printing of the publisher's standard
   edition; the volumes of one work from the same edition and if possible the same library. Look at the scan's page
   count against the printed pages, and skim the OCR text (`https://archive.org/download/<id>/<id>_djvu.txt`) for
   gaps in the folios or a running head that changes to another book. Take the title, place, publisher and year from
   the title-page leaf, not from IA's record.
5. **Public domain:** published before 1931 (as of 2026). A later book: ask Tom (step 6).
6. **Editions that differ substantially** (revised or enlarged text, different contents, an abridgement, another
   translation) → ask Tom which he prefers: add the row with `"status": "waiting"` and `"waiting_for": "<the question
   in a line>"`, put the question in `notes/preferences.md` §"Questions for Tom" and in the session's final message
   (or ask him at once if he is there). The same for a request whose words fit nothing findable (no row; the request
   stays `open`) and for a kind of work the words leave in doubt.
7. **Add the rows** to `data/queue.json` `books` (keys: `notes/selection.md` §"A queue row"): `order` as Tom asked,
   otherwise after the existing rows (renumber `order` if he put the new books first); `request`; `ia`; `slug`
   (`notes/selection.md` §Slugs; `-1`, `-2` for volumes, with `series`, `volume`, `volumes`); `title`, `author`,
   `year`, `place`, `publisher`; `images`; `status` `queued`; `checked` (today); `note` (the scan: library, ppi,
   jp2, anything odd; the alternatives looked at and why not; anything the transcriber should know).
8. `python3 tools/ledger.py check` (also run by the tests) must print no problems; then commit, push, and merge as
   `RESUME.md` says. When every book of a request is published or rejected, its `status` becomes `done`.
