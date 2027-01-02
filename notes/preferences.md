# Tom's decisions

Every instruction or preference of Tom's is written here the moment he states it, committed and pushed
before it is acted on. Newest at the bottom of each section; questions waiting for him at the end.

## 2026-12-17 (project set-up)

- **Purpose:** clean, readable EPUB and ODT (and HTML and JSON) versions of public-domain books that have scans
  at the Internet Archive (IA), for Tom's own reading. The site is public, at https://www.gally.net/miscellaneous-books/,
  but is not publicized much. No overall theme: the books follow Tom's personal interests.
- **Tom chooses the books, not the agent.** He names a book (title and author, or an IA URL), all books of a
  kind by an author, a run of issues of a periodical, and so on. The agent turns each request into rows of
  `data/queue.json`. When IA has several scans or editions, the agent chooses the scan; **if the editions differ
  substantially (text revised, contents different, a different translation), the agent asks Tom which he
  prefers** and does not start that book until he answers.
- **Sessions are mostly started by Tom by hand** (sometimes on a schedule). A session does as much as it can
  from the queue and leaves the rest for later sessions. **If a session starts with nothing in the queue (no
  book queued or in progress), it stops and sends Tom a message asking for books to convert.**
- **Volumes of a multivolume work are processed and published separately**, each as a book of its own (its own
  slug, page, EPUB and ODT), linked to one another on the site.
- **The catalogue grows with the books:** as the site grows, the agent adds indexes by author, title, date,
  subject and so on, as suit the books that are there.
- **Vendor-neutral:** sessions may be run by any frontier model (Claude, Gemini, GPT, …). Instructions, skills
  and tools are written so that any of them can follow them (`AGENTS.md`; `tools/llm.py` for model calls).
- **Independence:** the project was set up from the workflows of two earlier projects of Tom's, but runs on its
  own from now on. Sessions improve the workflow from what happens in this project, **never consult those
  projects again, and never make any change to them** (their repositories, Drive folders or sites).
- **Files:** IA files are fetched once and cached in Tom's Google Drive folder "Miscellaneous Books"
  (id `19ex9CG95Cs3Zoe33ASl1-i8jPqntTNGW`), one subfolder per book.
- **Licence:** CC0 for everything here (texts, JSON, site, tools, notes).
- **First test book:** *Life and Letters of Bayard Taylor*, by Marie Hansen-Taylor and Horace E. Scudder, both
  volumes (each a book of its own); then other books by Bayard Taylor, except *A Visit to India, China, and
  Japan* (already done elsewhere).

## 2026-12-17 (answers to the set-up questions)

- **An existing free digital edition (Project Gutenberg etc.) does not keep a book out.** Every book Tom asks for
  is transcribed afresh from the IA scan; the book's notes may mention the other edition.
- **Bayard Taylor's other books to queue:** his prose travel books, **novels and stories**, and **essays and
  compilations** (including works he edited). **Not** his poetry and verse drama, and **not** his translation of
  *Faust* (unless Tom asks later).
- **Models:** any frontier model of any vendor, **except Claude Fable**, unless Tom says so for a given occasion.
  Never a single-model text; never the same model as both writer and only checker of a text.
- **Deployment (set up by Tom, 2026-12-17):** the repository has the `CLOUDFLARE_API_TOKEN` and
  `CLOUDFLARE_ACCOUNT_ID` secrets, so every push to `main` deploys. The gally.net Worker (`gally-net`) sends
  `/miscellaneous-books/` to the Worker `miscellaneous-books` through the service binding `MISC_BOOKS` (one line in
  its `SUBSITES` table). The route lives in the repository
  `tkgally/gally-net`, never only in the Cloudflare dashboard: each deploy of that repository replaces the Worker, and
  on 2026-12-28 one erased the route, which had been added only in the dashboard. Sessions here never change it: if
  the site answers 404 at gally.net, tell Tom.

## 2026-12-17 (editions of Bayard Taylor's books)

- ***Views A-foot*: the revised edition** (the author's later Putnam text with the new preface and the added
  chapter), not the 1846 first edition.
- ***Eldorado*: the revised one-volume edition** (44 chapters, without T. Butler King's report), not the 1850 two volumes.
- ***Boys of Other Countries*: the enlarged edition** (seven pieces), not the 1876 first edition.
- Asked whether to queue the Cyclopaedia of Modern Travel and the Hand-book of Literature, the Illustrated Library
  of Travel volumes Taylor compiled, *Picturesque Europe*, *A School History of Germany* and *The Echo Club*:
  **no answer (question skipped): not queued** until he says so.

## 2026-12-18 (request r003: books from Tom's IA bookmarks)

- **Priority levels.** Tom rated books from his IA bookmarks High, Medium or Do Not Add (`data/requests/r003.csv`
  holds the High and Medium ones with his comments). **Queue order: the High books first, ahead of the Bayard Taylor
  books; the queued Bayard Taylor books are Medium priority; then the Medium books of r003.** Rows carry
  `"priority": "high"` or `"medium"`.
- **Multivolume works he did not comment on: volume 1 of each series** (not necessarily the volume he bookmarked).
- **"Add only if all volumes are available"** (Mad, The Mysteries of the Court of London, Pilkington's Memoirs): all
  volumes are queued if IA has a usable scan of every one; otherwise none.
- **Use non-Google scans** where one exists (his words for The Literature of Roguery; already the rule in
  `selection.md`).

- **Editions chosen for r003 (Tom, 2026-12-18):** the Webbs' *History of Trade Unionism*, the 1920 revised edition;
  Barnum's *Struggles and Triumphs*, a later enlarged edition (the latest up to 1889), not the 1869 first; *The
  Mongols* (Loewe's chapter of the Cambridge Medieval History, vol. 4, 1923), the chapter alone as a short book;
  Milton's *History of Britain* alone, not the Ward Lock volume bound with More and Bacon; Howitt's *Rural Life of
  England*, the 1840 one-volume second edition; Myers's *History of Tammany Hall*, the 1917 revised edition;
  Baldwin's *Guide to Systematic Readings in the Encyclopaedia Britannica*, the 1902 edition revised by F. T. Jones.

## 2026-12-18 (how sessions are kept on the rails)

- **Tom's go-ahead (“Apply items 1 to 4”)** to four changes proposed after a reading of Anthropic's article
  “Rethinking Claude Code best practices” (2026-12-16) against this repository: (1) the tests and the repository's
  guards run on every pull request, so that Tom can require them before a merge; (2) the cloud environment is set up
  for this project (its own setup script; keys kept out of plain variables); (3) `.claude/settings.json` blocks the
  commands that cannot be undone and a hook checks the work before a Claude Code session stops; (4) the instructions
  are shortened, each rule stated once with its reason. Not approved yet (proposed only): one book per fresh session,
  pinning the model names and the effort of the model calls, skills under `.claude/skills/`, a `REVIEW.md`.

- **Tom's go-ahead (2026-12-18, second message) to the four changes above that were “not approved yet”**, in this
  order, each its own pull request: (A) the claude roles in `data/models.json` pinned to exact model IDs, selftested
  and recorded in `metrics.md`; `llm.py` records the model that served each call and says when it differs from the
  one asked for; an effort level per role, passed as `--effort`, default what runs today (the effort used for books
  is not changed: a calibration on 12–16 published pages, at most $10, is reported and Tom decides); (B) **one piece
  of work per fresh session** (one book, the audit, or a batch of small jobs), brought to publication or a
  checkpoint, then close; backstop for a long book: checkpoint and close past 65% context or after a summary.
  **This replaces his decision of 2026-11-20 that sessions run longer and take several books.** Sessions run one
  after another, not in parallel; no schedule is created or changed by the session; (C) the skills made available
  under `.claude/skills/` without a second copy, plus a skill `verify` for the rendered look (`workflow.md` §7);
  (D) a `REVIEW.md` under 40 lines for pull requests that change tools, tests, workflows or `.claude/`.
- **Effort of the model calls (Tom, 2026-12-18): keep `medium` for every role for now.** The calibration
  (`metrics.md` §"Calibrations", 2026-12-18) found no reading error at medium or low on 16 clean pages, so it could
  not show a difference in accuracy. Next step: a 12-page sample of a harder book (older or smaller type), reader
  drafts at medium and low scored the same way (about $1–2), reported to Tom; he decides again from that.

## 2026-12-22

- ***Homes of the London Poor* (Octavia Hill): the New York State Charities Aid Association pamphlet (No. 8, 1875)**
  will do (the Cornell scan `cu31924024861209`), not the London Macmillan book.

- **The accuracy figure counts the errors found by either reader** (Tom, 2026-12-22, answering the question of
  the same day about quality.html), not only those of the first.
- **Models: claude-opus-5-6 and claude-sonnet-5-6** have been released; wherever the model names are written into
  scripts or documentation, update them to the new ones (Tom, 2026-12-22).
- ***Doctor Syntax through London*: the author listing is fine as it is** (“Doctor Syntax” (pseudonym), with the
  catalogue’s attribution to Combe in the summary) (Tom, 2026-12-22).
- **Long poems are set without indentation at the starts of lines** (Tom, 2026-12-22): “For this book and any others
  that contain long poems, format the poems so that the starts of lines are not indented; this will reduce the number
  of lines that wrap in the middle on phones and other small screens. Indentation can remain on poem excerpts,
  poetic epigraphs, etc.”

- **Line numbers of poems stay left out of the editions** (Tom, 2026-12-22, answering the question about *Trivia*):
  “The line numbers can stay as the are. A reader of the digital version can use search to find those words.” They
  are kept in the JSON.
- ***A Wanderer in London* (E. V. Lucas): the 1906 first edition** (`wandererinlondon01luca`), not the revised 1923
  text (Tom, 2026-12-22): “Use the 1906 scan of Lucas”.

## 2026-12-28

- **Temple, *Essays* (Blackie, 1910): page 13 is taken from another edition** (Tom, 2026-12-28, answering the
  question of 2026-12-27): “Take that missing page of Temple's essays from another edition.” The book says so in its
  notes.
- **Tom, 2026-12-29 (in a message to the session, answering three questions):** “Yes, put Pierce Egan's four volumes at
  the head of the queue, margin notes that carry text should be included, and an audit session may publish its own
  fixes.” So: the four volumes of *Boxiana* of issue #109 go to the head of the queue; margin notes that carry text (not
  mere running topics) appear in the reading editions, in *Memorials of the Empire of Japon* and in any later book; and
  the session that runs a quality audit may publish the fixes it finds, although the audit rewrites a settings file
  that the guard counts as a check.
  (The session’s reading, to be changed if Tom says so: margin notes that are only running topics or dates stay as
  they were; `style.md` says how the others are set.)
- **Tom, 2026-12-29 (second message):** “Yes, add the second new series volume if you can find it”: the second volume
  of Egan’s *New Series of Boxiana*, with the other four at the head of the queue (request r004).

## 2026-12-29 (in the session that published Boxiana vol. II)

- ***Boxiana*, vol. I:** Tom sent a PDF (Google Books, a slightly different printing) with the missing pages: “Please
  process this, fit it in together with the text from your version, and finish processing Volume 1. If any text seems
  to be missing despite these additions, please note that but publish the book anyway.”
- **A pull request whose checks never start:** “can you cancel it and try again?” (of #116).
- ***Boxiana*, vol. II:** “yes, layout the fight reports as ordinary paragraphs.”
- **New Series of Boxiana:** he keeps looking for vol. II; “In the meantime, keep the current volumes in the queue so
  that they can be processed in due course.”
- **The PDF of the missing pages** (Tom, 2026-12-29): “I added the PDF of those pages to the Google Drive folder as
  Missing_Boxiana_1_pages.pdf. Please note that for future reference in case this book is proofed again in the
  future.” It is in volume I’s folder; `books/boxiana-egan-1/log.md` says which pages it holds.

## 2026-12-29 (Boxiana from the LA84 scans: request r005)

- **Tom has found four more scans of *Boxiana***, at the LA84 Digital Library, and put their PDFs in the Drive
  subfolder “boxiana-la84-scans” (id `15cTuyPIPsmaLlzophhXub7b_NYkB1SB9`), with the bibliography of J. C. Reid’s *Bucks
  and Bruisers*. His whole message is in the queue (r005). In short: (1) compare them with our scans; add what ours
  lack, as new versions; if the editions differ significantly, two versions of each volume, one for each edition; if
  only front matter, back matter, and minor errors differ, correct the current edition; (2) say how much of the whole
  series, by Egan or others, the scans hold; (3) make a **single-volume edition of the whole of *Boxiana***, by any
  authors, from the best scans: “for reading, not scholarship, so give only one version of any essay that has multiple
  versions”, with an editorial note at the beginning, brief and in plain language, that says it was written by Claude.
- **If it takes several sessions**, they are planned for the regular scheduled routine (he has turned it off for the
  time being); each session’s part is written down so that the routine picks it up.

## Standing decisions carried over at set-up (text and site)

These were settled in the earlier work this project grew from and are part of its method from the start; the
tools and `notes/style.md` enforce most of them. Tom may change any of them.

- **Text:** faithful to the printed text: the author's words, spelling, capitals and punctuation marks as printed;
  spacing around punctuation modern; line-end hyphenation resolved; only unmistakable printer's errors corrected,
  each marked `[[corr printed|corrected]]` and listed on the book's page.
- **Headings** in capitals are regularized to upper and lower case (CHAPTER IV. → Chapter IV.).
- **Italics** are kept in the JSON; long italic passages are rendered roman in the built editions.
- **Tables of contents** are decided book by book: follow the printed contents, deviating where a reader of the
  digital edition is better served; the same in the web pages, EPUB and ODT.
- **The reading editions begin with the book's title page**, transcribed as printed; what stands before it is left
  out (kept in the JSON). A long text without chapters is divided into titled sections.
- **Running quotation marks** repeated at the start of every line of a long quotation are dropped; text lost in the
  scan (a word or less) is supplied in brackets from another scan or edition when possible, else marked.
- **Illustrations** are included (crops at most 1000 px, JPEG quality 75); decorative head- and tail-pieces as small
  images; the cover image is the front cover if its title is readable, else the title page.
- **Marginal notes** are kept in the JSON and left out of the built versions.
- **Pages refused by a model's output filter** may be published from the OCR fallback (machine OCR corrected by a
  model), named in the book's notes.
- **Site:** no external dependencies (no web fonts, scripts, trackers or CDNs); EPUB and ODT downloads are GitHub
  Release files of this repository; Display settings (font size, line height, column width, …) and a reading bar on
  the text pages; plain site text (no praise or selling), serial commas, curly quotation marks; a logo and favicon
  of three stacked books.

- **Taylor extras (Tom, 2026-12-17: "Queue the extras"):** all eleven were queued after the main Taylor books (orders 22–32): *Cyclopaedia of Modern Travel*, *Hand-book of Literature and the Fine Arts*, the five Illustrated Library of Travel volumes, *Picturesque Europe* vols. I–II (a series of 3; vol. III is not on IA), *A School History of Germany*, *The Echo Club*.

## 2026-12-29 (after Boxiana vol. III was published)

- **One list for matters awaiting him** (Tom, 2026-12-29): “Add the page 272 issue and missing volume issue to a list
  of matters for me to respond to in the future. Moving forward, similarly problems should be recorded on the list and I
  will respond when I can.” The list is “Questions for Tom” below. A session that meets a problem of this kind (text a
  scan hides or lacks, a volume or scan not found, anything only he can settle or supply) adds it there, dated, goes on
  with what does not depend on it, and takes it off when he has answered (the answer goes above, in his words).

## 2026-12-30 (Boxiana Vol. IV found)

- **Tom has downloaded Vol. IV** from Google Books and from HathiTrust and put both in the Drive folder “boxiana-la84-scans”:
  `Boxiana_Or_Sketches_of_Ancient_and_Moder.pdf` (Google), `hvd-hwsqbh-1798595216.pdf` (HathiTrust, better but very large), and
  `hvd-hwsqbh-1798595216_reduced.pdf` (a lighter version he made of it). “Look at this last version first. If it seems adequate,
  please update the instructions to the routine so that, beginning with the next run, it will produce Volume 4 of the
  volume-by-volume series based on hvd-hwsqbh-1798595216_reduced.pdf and update the combined volume to include this.”
  Looked at the same day: adequate for the text, not for the engravings, which come from the large file; one torn leaf from the
  Google file. All set out in `wip/boxiana-badcock-4/log.md`, which the next run follows. The combined volume had not been made yet: it will be made
  with Vol. IV in it (`boxiana.md`, Plan).

## 2026-12-31 (answers on *Boxiana*)

- **The missing volume and pages: a scan request is with Yale** (Tom, 2026-12-31, with the correspondence): “I have
  contacted the Yale library about the possibility of having them scan the missing book and pages; the email
  correspondence so far is attached. Please note the status of this issue.” Status on that day: sent to the Beinecke
  Library on 2026-12-30, asking for all of New Series vol. II (1829) and the pages of vol. I after p. vi (probably pp.
  vii–xvi) from one of its two copies (NLn33 823ea; 1994 336), and about charges and the wait. Only an automatic reply so
  far: the library is closed for the winter recess through January 4; it says such queries are generally answered
  within two weeks. **Nothing to do until Tom sends the scans or a reply; do not ask him again.** When scans come:
  `boxiana.md`, Plan item 6, and a new version of `boxiana-egan-4` for the pages of vol. I.
- **The repeated passages in the one-volume edition** (same message): “your handling of the repeated passages in the
  one-volume edition was good and can apply in the future if we get that missing volume.”

## 2027-01-02 (two removals; later volumes)

- “Remove the following books from the queue for this project: One of the two instances of Picturesque Europe, Bayard Taylor
  (1875); Miscegenation […] (1864). For books for which only Volume 1 is listed, add any later volumes that you can find at
  the Internet Archive.” (r006.) This replaces “volume 1 only” of r003, including “for the time being” for Macaulay and
  Brougham. Miscegenation: its row is `rejected`. Picturesque Europe: told that the two rows are Vol. I and Vol. II, Tom answered: “Since those are two different
  volumes of Picturesque Europe, keep them both; indicate the volume number in the queue list.”

- **Order of the later volumes** (2027-01-02), asked whether they stay at the end of the queue or move up after each
  Volume 1: “Keep them at the end”.

## Questions for Tom

- **2027-01-02, later volumes (r006): one not found.** *Early Western Travels* vol. XXV, the atlas of plates to Maximilian
  (vols XXII–XXIV), issued separately in a large format: no scan at IA. The other 31 volumes of the set are queued or done.

- *(Waiting for Yale: see 2026-12-31 above; nothing to ask.)* ***Boxiana*, the one volume still missing: New Series, vol. II (1829), by Egan** (2026-12-29; `boxiana.md`). No free scan
  found. **Neither HathiTrust set of 1829 has it** (2026-12-30): https://catalog.hathitrust.org/Record/100221319 (Sherwood, Ohio State)
  lists only volumes 1 and 2, the ordinary I and II (its vol. 2 has the chapters of our II on the same pages), and Tom looked at
  https://catalog.hathitrust.org/Record/009723605 (Virtue): “No volume 5”. The one lead left is a paper reprint of the 1829 edition
  (Elibron Classics, 814 pages). The one-volume edition goes ahead without it. (Vol. IV came on 2026-12-30: above.)
- *(Waiting for Yale: see 2026-12-31 above; nothing to ask.)* ***New Series of Boxiana*, vol. I (your volume 4): the preliminaries** (2026-12-29): with the LA84 scan the volume is
  complete but for the pages after the dedication (after p. vi; its index cites pp. vii, x, and xv: how the author fared
  in Chancery). Neither scan has them, so the book is published without them, and says so. A scan or photograph of
  pp. vii–xvi from any other copy would complete it.
