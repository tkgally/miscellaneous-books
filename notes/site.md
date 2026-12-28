# The site as it grows

What the pages are, how the catalogue grows with the books, and the technical details that a change to the site must
keep. The builder is `tools/build_site.py`; the tests are `SiteLists`, `SiteText`, `Carousel`, `Releases` and
`SerialCommas`. The site's design and
the Display settings were taken over at set-up (2026-12-17) from the earlier work this project grew from, where Tom
had shaped them; the dates before 2026-12-17 below are his decisions there. Change this file when the site shows it
is wrong.

Served at https://www.gally.net/miscellaneous-books/ by Cloudflare (Worker `miscellaneous-books`, `wrangler.jsonc`),
deployed by `.github/workflows/pages.yml` on every push to `main` (secrets `CLOUDFLARE_API_TOKEN` and
`CLOUDFLARE_ACCOUNT_ID`; the gally.net Worker passes the path on: `preferences.md`). Live since 2026-12-17. Limits: at most 100,000
files, none over 25 MiB (the workflow warns above 90,000 files and fails on a file over 25 MiB).
Every pull request runs `.github/workflows/checks.yml` (job `checks`, about a minute, no secrets): `tools/check.sh`,
a build of the site, and `tools/guard.py site` on the result. A pull request is merged only when it has passed
(`RESUME.md` §5); the deploy runs the same guard on what it built before it uploads.

The deploy also writes `sitemap.xml`, the list of every page for search engines (`tools/make_sitemap.py`, tests
`tests/test_make_sitemap.py`). The gally.net sitemap index, kept in `tkgally/gally-net`, points to it.

## Pages

| Page | What | Built from |
|---|---|---|
| `index.html` | what the site is: a row of covers (the carousel, below), three short paragraphs (what the books are; that they have no common theme, being books Tom wanted to read, and that volumes are given separately; links to the books, About and the quality page) | `build_index`, `data/carousel.json`, `site/carousel/` |
| `books.html` | the books and the queue ("Books" in the header of every page): up to 30 books (`HOME_FULL_LIST`) all of them, by author, with a line linking the other lists; above 30, the number of books, links to the lists, and the ten newest (`HOME_NEWEST`); then the queue (books queued or in progress, each with a link to its scan) | `build_books`, `books/*/book.json`, `data/queue.json`, `data/published.json` |
| `titles.html` | the books by title, under the first letter after “The”, “A”, “An” (always) | `build_lists` |
| `dates.html` | the books by the decade of publication of the edition transcribed (always) | `year` |
| `subjects.html` | the books by subject, a book under each of its `subjects` (once `SUBJECTS_FROM` = 2 books have subjects) | `subjects` |
| `authors.html` | the books by author, under letters: only when the Books page no longer lists every book (over 30) | `authors[0].sort` |
| `quality.html` | how accurate the texts are: the figures of the periodic audits (none yet), then `site/quality.md` | `data/quality/audits.jsonl`, `build_quality` |
| `about.html`, `json-format.html` | | `site/about.md`, `site/json-format.md` |
| `books/<id>/…` | a book's page, its chapters, its JSON | the book |
| GitHub Releases, tag `book-<id>` | the book's EPUB and ODT, named `<id>-v<N>.epub`/`.odt` (earlier versions kept); the book page links there. The deploy workflow uploads what changed and removes the files from the site (`tools/releases.py`, tests `Releases`). A file replaced under the same name is served old from the download address for about 40 s | the build |

`list_kinds` decides which lists exist; each list page says "Also listed by …" with links to the others, and has a
row of in-page links to its headings. The lists have no script: plain pages of links.

Every line for a book, in every list, is the same (`book_line`): short title (and "Volume N" for a volume), author,
year; under it, in small type, "Volume N of M" and the subjects.

**Header and way home.** The logo and "Miscellaneous Books" in the header are the link to the home page from every
page; beside them "Books" (`books.html`), "About" and the settings button. The breadcrumb line exists only on chapter
pages and is the book's title (→ its page) › the chapter; no other page has one (`crumbs` of `build_site.page`). The
footer of every page: the CC0 statement and "Found an error? Report it on GitHub" (this repository's issues).

**Links:** every link to another site opens in a new tab or window (`target="_blank" rel="noopener"`, added to every
page by `outside_links` in `build_site.page`); links within the site do not. The EPUB and ODT are not touched.

## How the catalogue grows (Tom, 2026-12-17)

The site has no theme, so the catalogue should grow with what is on it: **at each review** (`improvement.md`), look
at the books published and queued and ask which ways of finding a book would now help a reader, and add them when
they would (with a test and a line here). Candidates, roughly in the order they are likely to be useful:

| When | What | How |
|---|---|---|
| now | Books page by author; titles, dates, subjects | built (above) |
| over 30 books | `authors.html`; the Books page shows the newest | automatic (`HOME_FULL_LIST`) |
| two or more multivolume works | a list of the works in several volumes, each with its volumes | a `series.html` from `series` |
| several authors with three or more books | author pages, or author headings with dates and a line on who they were | from `authors` (dates are in book.json) |
| a subject with more than about 15 books, or subjects that fall into groups | sub-headings, or groups of subjects (for example "Biography and letters", "Fiction", "Travel") | a fixed list of terms in a data file, so that the same subject is not spelled two ways |
| books in other languages | a list by language | `language` |
| a run of a periodical | the issues under the periodical, by date | `series` with `volume` as the issue |
| more than about 25 queued rows | the queue on a page of its own (`queue.html`, one line on the Books page) | `build_books` |
| several hundred books | a search box, only if Tom asks: it needs a script and an index file, and the rule is "scripts only where needed" | — |

Not planned until a reader or Tom asks: feeds; covers in the lists (the home page has a row of them; in the lists
they would make the pages heavy and harder to scan).

`subjects`: use the terms already in use where they fit (list them: `grep -h -A3 '"subjects"' books/*/book.json`),
in the singular or plural as the others have them, capitalized; a new term only for a new kind of book. A test may
later fix the list in a data file, as the catalogue needs.

## The home page

The header, the carousel, three paragraphs, the footer. No visible heading: the name is in the header (the `<h1>` is
in the page for screen readers and outlines, class `visually-hidden`). The first paragraph ends with the number of
books built ("There are now N books."), the same list the Books page counts, so the two cannot differ
(`build_site.build_index`; tests `SerialCommas`, `SiteLists`).

## A book's own page

`book_page`: title (with "Volume N of M"), author and year; the picture (`images/cover.jpg`), which links to the
start of the narrative (`render_html.body_start`: the first division of kind `chapter`), with the chapter's heading at
the top of the window (`#start`), and “Click to read” beside it in small italics with the same link; the summary;
"Read" (on this site, from the title page; EPUB; ODT; JSON; the scan at IA) and the optional IA viewer (an iframe in a
`<details>`, loaded only when opened); the contents (the sections of a split division nested under its title); a
table "The book" (authors with dates, editors, title, published, edition transcribed, **Volumes** with links to the
other volumes of the series on the site, subjects, the public-domain note, the scan); "The text" (how it was
transcribed, `omitted_from_reading`, `notes_on_text`, the printer's errors corrected, the versions).
Safari on the Mac and the iPad left the heading half under the bar (the browser goes to `#start` before `site.js` has
made the bar and set `scroll-padding-top`), so `site.js` places the heading just below the bar itself, at once and
again after `load`, unless the reader has moved.

## The carousel of covers on the home page

- **One picture for each book: `books/<slug>/images/cover.jpg`.** It is the picture on the book's page, the cover of
  the EPUB, and the thumbnail is made from it, so the two cannot differ. **The rule:** the cover if the title is
  clearly readable on it; otherwise the title page; if neither has a readable title, the first page of the first
  chapter or a similar representative page. The rule is applied when the book is made (`workflow.md` §5); a title
  page comes from the full-size leaf like any other crop. Two volumes with identical covers: the title page of each
  (it names the volume) is better.
- **The record and the thumbnails:** someone looks at the picture and runs `tools/carousel.py add SLUG --kind
  cover|title|page [--note …]`, which makes `site/carousel/<slug>.jpg` (at most 300 × 450, about 20 KB; the only
  pictures in the repo outside a book's `images/`) and writes `data/carousel.json` (what the picture is, its size,
  the sha256 of the `cover.jpg` it was made from). The kind words the alt text on the book's page ("Cover of the
  book", "Title page of the book", "A page of the book"; "Cover of the book" until the book is in the record).
  `carousel.py check` lists published books not yet in the record and thumbnails whose `cover.jpg` has changed.
- **Brought up to date in the review session** (`improvement.md`). A new book is therefore not in the row until the
  next review. The build shows only books that are published, recorded and have a thumbnail, so nothing breaks in
  between; with no such book there is no carousel.
- **The page:** `<nav class="carousel" aria-label="Some of the books">` between the header and `<main>` (so "Skip to
  the text" passes it), a list of links to the books' pages; each link is the picture, whose alt text ("Title,
  Volume N of M, by Author") is the only text. In the page the books are in the order of their ids (the build stays
  deterministic); `site.js` shuffles them on every load.
- **Motion:** the row is an ordinary scrolling list with `scroll-snap-type: x mandatory`; three, four or five books
  are in view (`--n`, by the width of the window: under 26em, under 36em, wider) and the first book of each group
  has `scroll-snap-stop: always`, so a swipe moves one group and stops, by the browser alone. An arrow moves the
  row by one group in 650 ms with a slow–fast–slow curve (the script; at once if the device asks for reduced
  motion). Nothing moves by itself.
- **No end:** each time the row comes to rest the script moves whole groups of books from the far end of the list to
  the other and shifts the row by the same distance in the same moment (`centre`), so the group in view is always in
  the middle and after the last book comes the first. No book is in the page twice (a screen reader and the Tab key
  meet each link once). It is not done while a link in the row has keyboard focus, so that Tab comes to the end of
  the list and leaves it; nor while a finger is on the row. It needs at least four groups of books: with fewer the
  row simply has two ends.
- **Arrows only where there is a mouse** (`@media (hover: hover) and (pointer: fine)`; on phones and tablets readers
  swipe). Their disks are the page's colour at 62% (`color-mix`; solid on hover and in a browser without
  `color-mix`).
- **Without scripts:** the same row in the order of the page, with its scroll bar, its two ends and no arrows.
- Checked in Chromium (clicks, the Tab key, touch swipes on a phone-sized screen) and, in the earlier work, by Tom in
  Chrome, Firefox and Safari. Not checked: real screen readers.

## The logo

A stack of three books. `site/assets/logo.svg` is the favicon (`<link rel="icon">` in `build_site._page`), with its
own light and dark colours; the same drawing is inline in the header (`build_site.LOGO`, coloured by `.logo-*` in
`site.css` so that it follows the reader's light, sepia or dark setting). Change the two together (no test compares
them).

## Rules for the lists

- **Newest** is ordered by `data/published.json` (slug → UTC time of version 1), written by `publish.py`; a new
  version does not move a book. `ledger.py check` reports a published book without a time.
- Volumes of a series sort together, in volume order, in every list (`sort_key`, `title_key`).
- `year` must be the year of the edition transcribed (the list by date).

## Display settings

How they are built (the panel and the bar were designed with Tom in the earlier work, 2026-11-20 to 2026-11-23):

- **One script, `site/assets/site.js`, in the head of every page, not deferred**, so that the colours are set before
  the page is drawn. It keeps one object in `localStorage` (`tb-display`, only the values that differ from the
  defaults) and the reader's places in another (`tb-place`: per book, the chapter file and the number of the block
  at the top of the window; the newest 100 books). Values read back are accepted only if they are in the script's
  own lists. (`localStorage` is shared by every site on www.gally.net: other sites there may use the same names.)
- **The script only sets attributes and custom properties on `<html>`** (`data-theme`, `data-font`, `data-align`,
  `data-para`, `data-corr`, `data-links`, `--tb-size`, `--tb-lh`, `--tb-width`, `--tb-ls`, `--tb-ws`, class
  `showpb`); the rules are at the end of `site.css` ("Display settings"). The text of the page is not changed, so
  a screen reader reads the same document. **`book.css` is not touched: it is shared with the EPUB.**
- **Without scripts** nothing of this exists: the "Display" button and "Continue reading" (book page) are made by
  the script, the chapter pages keep the page-number checkbox (the script removes it and offers the same in the
  panel), and the dark colours still follow the device (`prefers-color-scheme`, `:root:not([data-theme])`).
- **Scope:** the button is on every page, to the right of "About". Colours, size, typeface, line, letter and word
  spacing, column width and link underlining apply to every page; justification, paragraph style and correction
  marks only to `article.book`.
- **Size:** `--tb-size` multiplies the root font size, so everything in `rem` grows with it (the column width too:
  the number of letters in a line stays about the same). **The header, the breadcrumbs and the panel follow it only
  up to 1.4, the sixth of the nine sizes** (`--tb-hs`; their font size is `1rem * hs / size`, and the panel's
  measures are in `em` for that reason). The side padding of the page does not grow. New rules for the site pages
  should use `rem` or `em`, not `px`, or they will not follow the setting.
- **The panel:** basic (colours, size, typeface, line spacing) and, behind "More settings", advanced (width,
  justified/ragged, paragraph style, letter and word spacing, four on/off buttons, reset). Controls are pictures;
  each has an `aria-label`, and the same words appear as a tip under it for a mouse (`hover: hover`) or keyboard
  focus — above it when there is no room below inside the panel (the panel in the reading bar scrolls, and Safari and
  Firefox cut off a tip past its foot). Radio groups are real radio buttons; steppers announce the new value in a
  `role="status"` element.
- **A new theme** needs its six colours in `site.css` (`:root[data-theme="…"]`), a swatch (`.tb-sw-…`) and its name
  in `CHOICES.theme` in the script; the dark colours are written twice (device and choice): keep the two the same
  (no test does). Print always uses black on white.
- **The reading bar at the top of a chapter:** `nav.tb-bar`, made by the script on pages that have `article.book`
  and `nav.pager`, placed after the header, `position: fixed`. Four pictures, no words (each with an `aria-label` and
  a `title`): a compass that opens a menu (below), previous, next (their addresses are read from the page's pager; at
  the first or last chapter the arrow is a dimmed `span`), and a button that opens the same Display panel, which is
  moved into the bar while opened from there. In view (`tb-on`) when the header is out of view and the flag `bar` is
  on (default; `data-bar="off"` otherwise), and as long as the panel or the menu is open in it — so switching the bar
  off from the bar does not take the panel away. `scroll-padding-top` on `<html>` keeps anchors and keyboard focus
  from landing under it. Index pages have no bar.
  An arrow of the bar leaves the file name it goes to in `sessionStorage` (`tb-bar-nav`); the chapter that finds its
  own name there opens at the reader's place in it or, with none, just above its title, with the bar in view at once
  (`tb-now`: no sliding in), so the controls do not move. The pager's own links do not do this.
- **The menu of the bar:** `#tb-menu`, three links made from what the page already has: the logo and name (copied
  from the header's `.sitename a`) → home; an open book and the book's title (the first link of the breadcrumbs) →
  the book's page; the three-line picture and "Contents" → the pager's contents link. It is as wide as its longest
  line, at most the column; a title that does not fit is cut and its last 3em fade out (`tb-cut`, set when the menu
  opens, a CSS mask). Escape or a click elsewhere closes it; it and the panel are never open together.
- **The settings button is in the same place in the header and in the bar** (it should seem fixed). The header's
  (`.tb-btn`, the two-sliders picture, no word) is positioned from the top right corner of the header, the bar's by
  the bar's grid: both 2.4em square, the same distance from the top and 0.5em
  beyond the column's right edge, with the same font size. If the header, the bar or either button is restyled,
  measure both pictures in a browser at the top of a chapter and scrolled down: they must have the same rectangle.
  The header has `padding-right` for it (only with the script).
- **The place in each chapter:** `tb-place` holds for each book `f`, `b`, `t` and `c`: chapter file → [block at the
  top of the reading area, the part of it (0–0.99) above the top]. Saved on scroll (every 400 ms) and on `pagehide`;
  a chapter opened by a link goes to its own saved place. A change in the panel keeps the same words at the top of
  the window (`spot`, `toSpot`).
- **Not built, by Tom's decision:** hosted fonts (so no named fonts or weights), free choice of colours,
  pagination, scrolling settings.
- **Checked in Chromium** (desktop and phone widths, scripts off, dark device); Safari and Firefox were checked by
  Tom in the earlier work. Not checked: real screen readers (VoiceOver, NVDA, TalkBack).

## No external dependencies

No web fonts, scripts, trackers, cookies or CDNs. The only outside content is links to IA, the optional IA page
viewer (an iframe that loads when the reader opens it), and the EPUB and ODT downloads, which are GitHub Release
files of this repository.
