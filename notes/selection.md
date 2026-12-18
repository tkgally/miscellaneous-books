# Choosing books: from Tom's request to queue rows

**Tom chooses every book** (`preferences.md`, 2026-12-17). The site has no theme; there is no search for
candidates and no judgement of whether a book is worth doing. The session's part is to find what he asked for,
choose the best scan of it, notice when editions differ, and queue it. The procedure is the skill `add-request`
(`.agents/skills/add-request/SKILL.md`); this file is the policy behind it.

## A request

Tom may name one book (title and author, or an IA link), a set (“the novels of X”, “all of Y's essays”), the volumes
of a work, a run of issues of a periodical (“1880 to 1885”), and so on. Each request is recorded **in his own
words** in `data/queue.json` `requests` (`id` r001, r002 …, `date`, `words`, `status` `open`), committed and pushed
before anything is done about it. It stays `open` until every book it became is published or rejected; then `done`.
What he says about order (“first”, “at the head of the queue”) decides `order`; otherwise new rows go after the
existing ones.

Resolving a request into books:

- **A set** (“other books by X”): list the works it covers from a reliable bibliography (a library catalogue, a
  biography's list of works, the author's Wikipedia list checked against IA), then keep those the request's words
  cover. Where the words leave a kind of work in doubt (a translation, a collaboration, a book of verse when he asked
  for prose), ask Tom rather than guess; queue the rest meanwhile. Write the list and what was left out, and why, in
  the request's rows' `note` or in a line of the final message.
- **A multivolume work**: one row per volume (below).
- **A periodical**: one row per issue or per bound volume, as the scans come; ask Tom which if both exist.
- **Nothing findable** (no scan at IA, or the words fit no book): ask Tom; the request stays `open` with no rows.
- A request may name a book already published or queued: say so to Tom; do not queue it twice.

## Choosing the scan

IA often has several scans of a book. Choose, per volume, by these in order:

1. **Complete**: every page of text and every plate there and readable (the scan check, `workflow.md` §1.4, makes
   sure before anything is spent; at this stage look at IA's page count against the printed page count, and at the
   OCR text's folios and running heads for gaps or another book bound in).
2. **Page images present**: the item has a `_jp2.zip` (or `.tar`) (`python3 tools/ia.py meta <id>`). No page images,
   no use.
3. **A good library scan**: grey or colour, 300–400 ppi, from a library's own scanning (University of Toronto,
   California, Library of Congress, Boston Public Library, Smithsonian, Getty and the like). **Avoid Google scans**
   (`…goog` identifiers) when another exists: they are often bilevel (pictures blank), small, with folded plates
   unopened and now and then a hand over the text. Microfilm or very dark scans are a last resort.
4. **The edition**: the first edition, or the earliest good printing of the publisher's standard edition; a later
   printing of the same setting is as good. A revised or enlarged edition is a different text: see below.
5. Clean copy: few library stamps over the text, no owner's annotations or inked corrections (the models type the
   ink: `lessons.md` “a carelessly printed book”).

Record the chosen identifier in the row's `ia`, and the alternatives looked at, with one word on why not, in its
`note` (a second scan of the same edition is where missing or damaged leaves come from later).

## Editions that differ

When IA has editions whose **text** differs substantially (revised or enlarged, different contents, an abridgement,
a different translation, British and American editions with different matter), **ask Tom which he prefers**: the row
is `waiting` with `waiting_for` saying the question in a line (the editions, their dates, what differs, which the
session would choose and why), and the question goes in `preferences.md` “Questions for Tom” and the session's
final message. No work on that book until he answers; take the next book meanwhile. Differences of printing only
(a new title page, corrected misprints, a different binding or set of advertisements) are not substantial: choose
by the scan.

An existing free digital edition (Project Gutenberg, Wikisource, Faded Page …) **does not** keep a book out (Tom,
2026-12-17); the book's `notes_on_text` may name it. It is not searched for.

## Public domain

A book is published here only if it is in the public domain in the United States: **published before 1931** (as of
2026; the year moves on each January: 95 years). A later book only if Tom confirms (a work not renewed, for
instance): `book.json` `public_domain_note` says why, and preflight requires it for any year after the cut-off.
Authors', illustrators' and photographers' dates are not a condition; dates found on the way are recorded in
`book.json` `authors`. Note in the row if a volume of a work falls on both sides of the cut-off.

## Volumes of a multivolume work

Each volume is **a book of its own** (Tom, 2026-12-17): its own row, scan, slug, page, EPUB and ODT. The rows share
`series` (the work's slug) and have `volume` and `volumes`; `book.json` repeats them as
`"series": {"id": …, "volume": …, "volumes": …}`, and the site links the volumes to one another. Choose the scans of
all volumes together, from the same edition and preferably the same library set. Volumes are queued in order
(volume 1 first) unless Tom says otherwise.

## Slugs

Lower case, words joined by hyphens: the main words of the short title, then the author's surname when the title
alone could be another book's (`poems-taylor`); a volume adds `-1`, `-2` …
(`life-and-letters-of-bayard-taylor-1`). Keep them short enough to type; never change a slug once the book is
published (it is the URL and the Drive folder's name).

## A queue row

`data/queue.json` `books`, checked by `python3 tools/ledger.py check` (also run by the tests):

| Key | What |
|---|---|
| `order` | the order of work (Tom's priority; otherwise after the existing rows) |
| `request` | the id of the request it came from |
| `priority` | `high` or `medium`, where Tom gave one (request r003 and after); `order` already follows it |
| `ia` | the chosen IA identifier (required unless `waiting` or `rejected`) |
| `slug` | as above; becomes `wip/<slug>/`, `books/<slug>/` and the Drive folder |
| `series`, `volume`, `volumes` | for a volume of a multivolume work |
| `title`, `author`, `year`, `place`, `publisher` | as on the title page (IA's record is often wrong about dates and editions: check the title-page leaf) |
| `images` | IA's image count (`ia.py meta`) |
| `status` | `queued`, `in progress` (with `started`), `published`, `waiting` (with `waiting_for`), `rejected` (with the reason in `note`) |
| `checked` | the date the scan was chosen |
| `note` | the scan (library, ppi, jp2, anything odd), the alternatives, anything the transcriber should know |
| `waiting_for` | when `waiting`: what Tom has to answer, in a line |

## Before starting a queued book

Look at the row again: the scan still at IA; no question of edition left open; then the scan check of
`workflow.md` §1.4. Then the row goes `in progress`.
