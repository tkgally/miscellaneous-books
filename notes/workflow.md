# Workflow (current method)

`$R` = repo root, `$S` = session scratchpad, `$W` = `$R/wip/<slug>`, `$B` = `$S/<slug>` (bulky files).
Set up on 2026-12-17 from the method of the earlier work this project grew from (begun 2026-11-19); the examples
cited with dates before 2026-12-17 are books of that work, not of this site.

**Models are named by role** (`data/models.json`, `tools/llm.py`): the **reader** model (the vendor's strongest
reader of scans: drafts, judging, re-transcription checks, spot-reads on crops), the **checker** model (a different
model: the corrections pass), the **light** model (work that reads no scan). Every tool takes `--model reader`,
`--model checker`, `--model light` or `backend:model`. The rule on which models may do what is AGENTS.md “Models”.
Where a step says "a subagent", use your agent's subagents; if your agent has none, do the same work with headless
`reader` calls through `tools/llm.py` (a prompt naming the crops by absolute path), and check what comes back the
same way.

## Choosing the pipeline

| Stage | Who | Why |
|---|---|---|
| Draft, every page | reader model, headless, `prompts/transcribe.md` | the most accurate single reader available |
| Corrections pass, every page | checker model, headless, `prompts/verify.md` (replies with a corrections list) | a differently biased second reading; cheaper; catches dropped lines and duplicated passages |
| Judge, every spot where the two differ in words or punctuation | reader model, fresh call, readings labelled A/B blind | settles most disputes without the session reading every page |
| Scan check of what the judge leaves open | the session or a subagent, on crops (`crop_spot.py`) | judges are wrong 1 time in 6–30 |
| Re-transcription check, `data/quality/config.json` `book_check_pages` random pages (20 at set-up) | reader model, fresh calls: a new reading of each page from the image alone, then a blind decision of every difference; the rest confirmed on crops | finds the errors the pipeline left, counted per 1,000 words (`quality.md`) |

Calibration on the earlier work (an 1880 printing, 6 pages, 2026-11-19; claude backend, with the reader and checker
that `data/models.json` gives it now): proofreading with planted errors, the reader found 30/30, the checker 27/30 (missed two dropped small words
and one punctuation mark); the corrections pass proposed no change to the draft, and the audit found no real error.
So on clean nineteenth-century printing the draft is nearly right and the later stages are a net, not a rewrite.
API-equivalent cost per page there (claude backend): draft ≈ $0.07, corrections ≈ $0.035; the re-transcription
check ≈ $0.11 per checked page (reader with halves) plus the decisions. Over many books about $0.11 a leaf in all.
Measure again on this project's own books and vendors, and write the figures in `metrics.md`.

Pages printed in two columns of small type (*Japan in Yezo*, 2026-12-03): page images at `--height 3000` and
`ocr_model.py --quarters` (the whole page plus each column's top and bottom halves). On four sample pages it differed
from a whole-page draft of the same 3000 px images in three words, and was right each time on the scan; cost about
twice a whole-page draft.

To try when a book is harder (older type, poor scan, heavy italics): two independent drafts (reader and checker)
with the reader judging every difference (the method used for eighteenth-century books before this project), or
`--halves` on the draft. Before changing who does what for all books, or adopting another vendor's model in a role:
12–16 pages, both pipelines, `tools/score.py`, result in `metrics.md`.

## Verification (why the steps are what they are)

| Mechanism | What it guards | Where |
|---|---|---|
| Tests — seconds, no model calls | the tools; every published book still compiles | `tools/run_tests.sh` |
| Preflight — one command, every mechanical check | the book: nothing lost between page files, JSON, HTML, EPUB and ODT; markup, spacing, quotes, notes, links, metadata, epubcheck, LibreOffice | `tools/preflight.py` |
| Re-transcription check of each book before publishing; the periodic audit of published pages (every `audit_every` books) | the errors left in the text: a new reading from the scan, compared word by word, every difference decided on the scan | `tools/quality_audit.py`, `notes/quality.md` |
| Source of truth in git | corrections and rebuilds need no model calls | `books/<slug>/pages/` |
| Records | the method itself, over time | `errata.md`, `metrics.md`, `lessons.md` |

Rules: (1) a check is not changed by the work it judges — see "When a check is wrong" below; (2) three
attempts at a cause, then the book goes to `waiting`; (3) new checks start in `observe` and
are promoted when `metrics.md` shows their alarms are mostly real; (4) every miss becomes a check, a test,
or a line in `lessons.md`, in that order of preference, in the session where it is found; (5) prune: lessons
a tool enforces are deleted; (6) tools change only with tests; (7) cheap checks first.

### When a check is wrong

Early books of the earlier work were held up by preflight items that were the check's mistake (a second mark for
one note; plates moved by the compiler). What to do, so that neither the book nor the session is stuck:

1. Be sure it is the check: the page files say what the scan says, and the difference comes from something the
   tools do on purpose.
2. One item → a waiver in `book.json` (`check`, `match`, `why`) and publish; note it in `metrics.md`.
3. A kind of book (a waiver would be wide or would hide other items) → finish the book's other steps (check,
   rendered look as far as possible), write "ready to publish when check X is fixed" and the cause in its
   log, leave the queue row `in progress`. Then, in the same session if there is time:
   - write a test with invented text that shows the false alarm (it fails), and where possible one showing
     that the fault the check exists for is still caught;
   - change the check; `tools/run_tests.sh` OK; `preflight.py` on every book in `books/` gives the same
     verdict as its stored stamp;
   - commit the check and its test on their own, with a row in `metrics.md` §"Preflight checks".
4. The session that changed the check does not publish the book it was changed for. The next session runs
   preflight and publishes.

## 0. Environment (once per container)

A Claude Code cloud session gets this from its environment (claude.ai/code → the environment's settings), which
should hold, and which only Tom can change:

- setup script: `if [ -d miscellaneous-books ]; then miscellaneous-books/tools/setup_env.sh /opt/epubcheck; fi`
  (about ten seconds; its result is cached with the container image);
- variable: `EPUBCHECK_JAR=/opt/epubcheck/epubcheck-5.1.0/epubcheck.jar`;
- keys (OpenRouter, if used) as network secrets of their hosts, not as plain variables.

Anywhere else, or when `$EPUBCHECK_JAR` names no file or `tesseract` is missing:

```bash
$R/tools/setup_env.sh $S/epubcheck          # tesseract, epubcheck 5.1.0, Pillow
export EPUBCHECK_JAR=$S/epubcheck/epubcheck-5.1.0/epubcheck.jar
```
Then, in every session:

```bash
$R/tools/check.sh                           # the tests and the guard on the change; must say OK
python3 $R/tools/llm.py which               # the model backend in use and what each role resolves to
```
LibreOffice (`soffice`) is in the image; preflight needs it for the ODT check. The backend is the first of `claude`,
`gemini`, `codex` found on PATH, or `MB_BACKEND`. **A backend or model name not yet marked `tested` in
`data/models.json`** (a new vendor, or names that have changed): before any book,
`python3 $R/tools/llm.py selftest --model reader` and `--model checker` (each transcribes the invented sample page);
read the replies, fix the names in `data/models.json` if needed, set `tested`, and add a row to `metrics.md` §"Model
selftests". A role may name another vendor's model (`backend:model`) if that vendor's command line is installed.

**Exact model IDs, not aliases** (Tom, 2026-12-18): `data/models.json` names each claude role by its full ID
(`claude-opus-5-6`, not `opus`), because an alias can move to a new model that no selftest has seen. Every call's
record in `log.jsonl` has `model` (asked for), `effort` and `served` (the model that answered, from the command
line's own report). **`MODEL DIFFERS` on stderr, or `served_differs` in a log**, means a fallback or a moved name
answered instead: stop the run, selftest the model that served, and record it before going on. Each role's
`effort` (claude: `--effort`) is in `data/models.json`; a spec may override it for one run (`--model reader@low`),
for measurements only: the effort used for books is Tom's decision (`metrics.md` §"Effort calibration").

## 1. Start a book

1. Choose it (RESUME.md §2; `python3 tools/ledger.py`). Its scan is chosen and any question of edition settled
   (`selection.md`). Set its queue row to `in progress` with `"started": "<date>"`.
2. `mkdir -p $W`; write `$W/book.json` (keys: `book-json.md`; version 1; for a volume of a multivolume work,
   `series`) and `$W/log.md` from the template in `book-json.md`; `$W/source.json` = `{"ia_identifier": "…"}`.
3. Fetch once from IA, into a directory of its own, and make the working page images:
   ```bash
   python3 $R/tools/ia.py meta <identifier>
   python3 $R/tools/ia.py fetch <identifier> $B/src
   python3 $R/tools/prep_pages.py $B/src $B/pages           # pNNNN.jpg, 1800 px high, grey; leaves.json
   python3 $R/tools/contact_sheets.py $B/pages $B/sheets
   ```
   No `_jp2.zip`/`.tar` → another scan of the same edition (`selection.md`); none → ask Tom.
4. **Completeness and quality check — before anything is spent.** Run
   `python3 $R/tools/text_widths.py $B/pages --leaves <text range>` and look at every leaf it lists whole (a text
   block the scanner cropped and padded with white: *Across America and Asia*, 2026-12-16, five leaves the scan check
   passed). Look at ALL the contact sheets, and at full size at a dozen pages spread through the book plus anything
   that looks odd on the sheets. The scan fails if any page is missing (follow the printed page numbers through;
   `leaves.json` has IA's own numbering), duplicated in place of another, cut off, out of focus, hidden by a hand, a
   fold or a loose slip of paper (IA's page numbers count straight through such a leaf: a book rejected for it on
   2026-11-20), or if a folding plate or map was not opened. A failed scan → try another IA scan of the same
   edition; none → queue row `waiting` with the reason and a question for Tom. A missing picture alone does not
   fail the scan (published without it, said in `notes_on_text`). A few leaves missing or damaged (a missing first
   page, a plate cut off at the edge) can be taken from another scan of the same edition, page by page, without
   fetching its whole archive: `https://archive.org/download/<id>/page/n<N>.jpg` (n = the viewer's page index); name
   the leaf after the one it follows with a letter (`p2029a`), record it in `book.json` `source.extra_leaves`, and
   say so in `notes_on_text`. Write the page map in the log: leaf ranges for cover, front matter, contents, each
   chapter start if easy, plates, appendices, index, advertisements, blanks; printed-page offset.
5. **Cache in Drive** (needs a Google Drive connector): create the folder `<slug>` in "Miscellaneous Books"
   (id `19ex9CG95Cs3Zoe33ASl1-i8jPqntTNGW`), put its id in `source.json` as `drive_folder_id`, then
   ```bash
   python3 $R/tools/drive_cache.py pack $B/pages $B/parts --source $W/source.json --extra $B/src/*_djvu.txt
   # leaves added later (a page from another scan): the same with --append (new parts only)
   ```
   (leave out `--extra` if IA's OCR text is over 3 MB) and upload each listed part with the connector
   (`create_file`: `title` = part name, `parentId` = the folder, `contentMimeType: application/zip`,
   `disableConversionToGoogleType: true`, `base64Content` = the `sha256:…:path` string printed), recording
   each returned id: `drive_cache.py setid $W/source.json pages-003.zip <id>`. About 20 uploads for a 300-page
   book. **Give the uploads to a subagent** (a light model is enough: the `todo` list, the folder id, the `setid`
   command) — give it the exact command `drive_cache.py todo $W/source.json $B/parts`: run with another directory, `todo` prints references to files that do not exist, and the connector refuses them (2026-12-21; the session then did the 24 uploads itself, eight at a time in parallel, about 1% of its context): each upload costs the session about 700 tokens of context, and 83 uploads done in a session took 15%
   of its window (2026-12-03). **A session with no Drive connector** leaves `drive_folder_id` unset, says so in the
   log's Status ("Drive cache: not uploaded, no connector"), and goes on; the next session that has a connector
   uploads (`drive_cache.py todo`). Keep `$B/src` until the full-size leaves for illustrations are extracted (step 6).
   Later sessions: `python3 $R/tools/drive_cache.py fetch $W/source.json $B/pages`. Never delete or change another
   book's folder.
6. Full-size leaves for every page with an illustration, and for the cover:
   `python3 $R/tools/prep_pages.py $B/src $B/pages --full p0001,p0007,…` → crop now (stage 5 below) so that IA
   need not be asked again. If plates are found later that were missed, fetching from IA a second time is
   allowed; note it in the log.
7. Commit and push `$W` (book.json, source.json, log.md).

## 2. Draft

```bash
python3 $R/tools/ocr_model.py --model reader --prompt $R/prompts/transcribe.md --images $B/pages --out $W/draft --workers 6
python3 $R/tools/normalize.py $W/draft
```
Leave out leaves that are not part of the book (colour card, covers without text, blank endpapers) with
`--pages a-b` (leaf numbers, `7-355`); transcribe everything else, including contents, index and advertisements
(they go in the JSON). After the run: `log.jsonl` has no `error`; every page has a `.txt`; commit and push. The run
is resumable (finished pages are skipped), so a session that is cut off loses little.

**Pages refused by the output filter** (the run says how many; about 1 page in 100 on the claude backend, in runs of
consecutive leaves; another vendor's filter may refuse far more: try a selftest and a few real pages first): do not
retry and do not type them in the session (AGENTS.md). Before `normalize.py`:
```bash
python3 $R/tools/ocr_fallback.py --images $B/pages --draft $W/draft     # the refused pages, from draft/log.jsonl
```
Tesseract reads each page and the reader model corrects that reading against the image (a corrections list is not
refused). The page then goes through stage 3 like the others. These drafts start without italics, small
capitals, `[[cont]]` or note markup except what the corrector added, so: name the pages in the log
(`draft/fallback.json`), look at the corrections pass's changes on them with particular care, check their joins,
and proofread them against the scan: `audit_sample.py --no-seeds --pages … --model reader` (a proofreading call, not
refused; every difference it lists is checked on a crop). The re-transcription check cannot read them (the filter
refuses a re-reading too) and leaves them out. Say in `notes_on_text` which printed pages were first read by OCR
(`site/about.md` promises it). Tested 2026-11-19 on five refused pages (*Flying Leaves*): both models refused to
draft them; both corrected the tesseract reading without a refusal. A page refused here too stays without a file
(preflight `leaves`) and the book goes to `waiting`.

## 3. Corrections pass, review, judge

```bash
python3 $R/tools/ocr_model.py --model checker --prompt $R/prompts/verify.md --images $B/pages --out $W/verify \
        --corrections --context-text $W/draft --workers 6
python3 $R/tools/normalize.py $W/verify
python3 $R/tools/review.py $W/draft $W/verify --out $W/spots.json
python3 $R/tools/judge.py --spots $W/spots.json --verified $W/verify --images $B/pages --out $W/judge --model reader
python3 $R/tools/normalize.py $W/judge
mkdir -p $W/pages && cp $W/judge/p*.txt $W/pages/
python3 $R/tools/move_pictures.py $W/pages          # pictures typed mid-paragraph → after the paragraph
```
- `review.py`: look at every correction that was not applied, every length outlier, every page with an error,
  and every `[[cont]]` change the verifier proposed. A correction that only adds or removes `[[cont]]` is not
  applied (the verifier was wrong in 13 of 15 such changes in the earlier work): the draft's join stands, and
  review.py lists the proposal; the indent on the scan settles it. A `[[cont]]` change mixed with other changes is
  still applied and listed apart.
- `judge/report.txt`: every "neither", every spot not marked sure, every case where the judge sided with the
  draft, and every change towards a more modern or more usual spelling is looked at on a crop
  (`crop_spot.py $B/pages/pNNNN.jpg 'three words there' $S/c.png`) and the page file in `$W/pages` edited.
  A subagent (reader model) can do a batch of these; it gets the crops, not the conclusion.
- Straight after `pages/` is made: compare each page's length in `draft/` and `pages/` by script, and count
  `[[image:` lines per page against `draft/` (`lessons.md` "Always").
- From here `$W/pages/` is the text. Commit and push.

## 4. Structure pass (the session, in page order)

- Headings: one `#` per main division, matched against the printed contents; chapter summaries as
  `[[subtitle]]`; running heads gone. Models choose heading levels page by page: make them consistent.
- `book.json` `divisions`: front matter, title page, contents, list of illustrations, index, advertisements
  (kinds and which are left out of the reading editions: `style.md`). **The title page is the first page of the
  editions**: give it kind `titlepage` (its verso goes with it), check its page file against the
  scan line by line (every printed line or phrase a `[[center]]` paragraph, capitals as printed; `[[right]]` where
  set right), and give every `#` heading before the first chapter its kind (preface, introduction …), since the
  picture on the book's page links to the first `chapter` (`book-json.md`). Look at `01.html` in the build.
- **Contents** (`preferences.md`): decided book by book, the same in the web pages, EPUB and
  ODT. Follow the printed contents; deviate where a reader of the digital edition is better served. Compile and
  print the entries (`python3 -c "import json,sys; sys.path.insert(0,'$R/tools'); import compile_book,
  render_html as rh; b,_=compile_book.compile_book('$W'); [print(n[0], len(n[3])) for n in rh.toc_tree(b)]"`)
  and look at them as a reader would:
  - alike within the book: every chapter with its summary or none (`"toc": {"subtitles": "all"}` when the
    printed contents gives them in full; a long summary otherwise drops from the entry);
  - neither too many nor too few: a long text with one entry (a diary, a run of letters, one long chapter) gets
    entries of the editor's, about one per 5–10 printed pages, at natural breaks: spans of dates, places, topics
    (`toc_entries`); sections the printed contents lists (appendices) get its titles (`"editor": false`);
  - a long division with such entries (over 50,000 characters) is **split**: each entry is a page of its own in the
    web pages and the EPUB and starts a page in the ODT, under its title (`style.md` §Editions).
    Choose the entries as pages: each of a comfortable length (about 5–15 printed pages), beginning at a paragraph
    where a reader could start, with a title that says what it covers. Look at two of the pages in the build;
  - parts nest their chapters; a part title with only a subtitle is still a part.
  Say in `notes_on_text` what the contents add to the print, and in the log what was decided and why.
- Page joins: preflight's `joins` and `hyphen-joins` lists; `keep_hyphens` for real compounds.
- Notes: marks pair up; a note continued over the page is `[[fn cont]]`.
- Printer's errors: `[[corr printed|corrected]]` only for the unmistakable (`style.md`).
- **Pages of marked pronunciations or many accents** (a glossary, a pronunciation key, a vocabulary): a subagent
  (reader model) reads every mark on 3x crops of the full-resolution leaves (`prep_pages.py --full`), not on the
  1800 px pages; the judge sides with the more usual mark (about 120 marks changed in one glossary of the earlier work).
- **A printed errata list**: apply it right after the judge, by a subagent (reader model) with crops, each entry's
  printed word checked on the scan (insertions and deletions attached to a neighbouring word: `[[corr sold|sold to
  them]]`). An errata word that the file already has in its corrected form is a silent correction by the models, not
  a sign that the print is right: one book had 23 (the drafts read the owner's ink and the sense), and the spot-read
  before had found only 2.
- **Publishers' catalogues and advertisements** (the largest class of errors left in published books, in the
  earlier work): a subagent (reader model) proofreads every such page on crops, word for word and mark for mark
  (figures upright inside italic lines, run-over title lines in small capitals, display lines kept apart), before
  the check.
- Spot-read against the scan every page with a table, verse, a letter, an inscription, or anything unusual, and the
  front matter and every page with a footnote: a subagent (reader model) with the page files and images, reporting
  differences only (most printer's errors and misread accents are found here).
  The same subagent (or a second one, for a long book) settles every item of preflight's `misprints`, `rare-forms`,
  `italic-figures`, `missing-stop`, `accents`, `after-block` and `closed-compounds` lists on crops (for
  `closed-compounds`: hyphenated only where the print splits the word at a line end and the book prints it hyphenated
  in mid-line), and every item of `tools/tess_compare.py`'s list (run by the session first:
  `--pages-dir $W/pages --images $B/pages --out $W/tess.txt`, about a minute for 300 pages): words tesseract reads
  as a non-word where the file has a common word (`print?`) or the reverse (`misread?`), and pages whose line pitch
  says small type with no `<blockquote>` in the file, or a run of five or more lines set closer than the body (a part
  page of quotation one size smaller). Contents, index and appendix pages in small type are listed by design: read
  past them, or give `--leaves` the chapters' range. Give the subagent the lessons of the book's triggers, above all
  “quotations set in the text type”: a letter in body type set off only by space is plain paragraphs, not
  `<blockquote>`.
- `misprints` and `rare-forms` use the published books as their dictionary; while this site has few books they
  list less (and miss more): look harder at the tesseract list meanwhile.

## 5. Illustrations and cover

For each `[[image: …]]`: crop from the full-size leaf (`crop_image.py`, box in fractions of the leaf worked out
on the small image), save as `$W/images/pNNNN-k.jpg`, and look at every crop. Engravings and line drawings:
`--gray`. Longest side at most 1000 px, JPEG quality 75 (enforced by `crop_image.py` and test `ImageLimits`), so a
book with 100 plates stays under ~12 MB: every picture is in the site three times (web, EPUB, ODT), and Cloudflare
takes no file over 25 MiB. A large map is therefore not readable in the editions; its page links to the scan.
Decorative head-pieces and tail-pieces (ornamental cuts at chapter openings and ends) are cropped too (`--max 600`)
and listed in `book.json` `ornaments`: the editions show them small. `images/cover.jpg`: the front cover **if the
title is clearly readable on it**, otherwise the title page; if neither has a readable title, the first page of the
first chapter or a similar representative page. It is the picture on the book's page, the cover of the EPUB and,
from the next review, the book's picture in the carousel of the home page (`site.md` §"The carousel"). Alt text =
the `[[image: …]]` description: say what is shown, in a few plain words.

## 6. Metadata

Fill `book.json` (`book-json.md`): bibliographic fields from the title page (not from IA's catalogue record,
which is often wrong about dates and editions), author dates from a reliable source, `subjects` (required: a few
plain terms, using those other books already have where they fit: `site.md`), the summary (`style.md` §Site text),
`omitted_from_reading`, `notes_on_text`, `history`. A volume of a multivolume work: `series` (`book-json.md`), and
the summary says which part of the work the volume holds. A book published after 1930: `public_domain_note` with
Tom's confirmation (preflight requires it).

## 7. Build and verify

```bash
python3 $R/tools/preflight.py $W --report $W/preflight.txt
python3 $R/tools/build_site.py --out $S/site --bookdir $W        # then look at it in the browser build
C=$W/check
python3 $R/tools/quality_audit.py sample $C --book $W                    # pages from data/quality/config.json
python3 $R/tools/quality_audit.py read $C --images $B/pages > $S/check.log 2>&1   # background
python3 $R/tools/quality_audit.py compare $C
python3 $R/tools/quality_audit.py decide $C --images $B/pages --model reader
python3 $R/tools/quality_audit.py todo $C --images $B/pages --crops $B/check-crops
python3 $R/tools/quality_audit.py report $C --final                   # once every spot is confirmed
```
- **Preflight must end PASS.** Fix causes in the page files; waive only what the scan justifies. Read every
  `look` list once: a real item there is fixed like any other. `leaves` is enforced: a refused draft page is never
  published. Leaves IA hides (`source.hidden_leaves`) do not count; any other leaf left out on purpose (an IA
  card) gets a waiver in `book.json` saying what it is, and a line in the log's page map.
- **Rendered look** (skill `verify`; `tools/look.py $S/site <slug> --out $S/look` takes the screenshots in the
  container's Chromium and lists pictures not loaded, failed requests and pages wider than the window): the book page, the first chapter, one with
  illustrations and notes, a late one; narrow and wide. For a volume of a series, built with the other volume
  (`--bookdir` once for each, or after the first is published), check the "Volumes" row links. Open the EPUB's
  chapters the same way if anything in the web pages looked wrong. Layout only: screenshots prove nothing about the
  text.
- **Re-transcription check** (`notes/quality.md`): start `read` as soon as the judge's results are in the page
  files (it needs no build), and do other work meanwhile. Confirm every spot in `todo.tsv` on its crop (subagents on
  the reader model; the session records each with `quality_audit.py confirm`, and looks itself at names, accents
  and any spot a subagent doubts). Fix every error of the text in the page files (small edits). `report --final`
  prints the record for `book.json`, e.g. `"audit": {"method": "retranscription", "version": 1, "date": "…",
  "pages": 20, "words": 5100, "differences": 12, "errors": 1, "fixed": 1, "seed": "…"}` (set `fixed` when they are
  fixed: preflight requires `fixed` = `errors`). Errors that show a pattern (the same kind twice) → `lessons.md` or
  a prompt line, as for any miss. Five or more errors → check 20 more pages (a second run directory:
  `sample $W/check2 --book $W --pages 20 --seed "<id> v<n> more"`; leave out pages already checked) and look for the
  cause before publishing.
- Re-run preflight after any edit.

## 8. Publish

1. `python3 $R/tools/publish.py <slug>` (runs preflight again; moves `wip/<slug>` → `books/<slug>`; queue row; for
   version 1, the time in `data/published.json`, which orders the Books page's Newest — commit it). The request is
   set `done` when all its books are published or rejected.
2. `log.md`: versions row with the preflight stamp and the check result; waivers and reasons; known issues.
   `notes/metrics.md`: one row.
3. What was learned, written down now: a test or a check where a script can catch it, otherwise a line in
   `lessons.md`; the skill, prompt or tool it affects fixed (a tool edit with its test). A change to a check
   itself (`tools/preflight.py` and the others AGENTS.md “Checks are not edited by the work they judge” lists) is
   noted in the book's log and made after this book is merged, in a pull request of its own: `tools/guard.py pr`
   fails a pull request that changes a check and publishes a book.
4. Merge as RESUME.md §5 “Merging” says. When the deploy finishes, open the live book page once.
5. `git fetch origin main && git merge --no-edit origin/main`, write the context measure in the session’s row, and
   close the session: one piece of work per session (RESUME.md §3). Final message as RESUME.md §5.

## New version of a published book

Edit `books/<slug>/pages/` (or images, metadata); `version` + 1, new `date`, a `history` entry saying what
changed; preflight; an audit record for the new version (a new re-transcription check only if the text was
transcribed again — otherwise copy the record with the new version number and
`"note": "text unchanged except listed fixes"`); `publish.py <slug>`; log, metrics, errata status. No model calls
needed for corrections.
A book redone from another edition or scan: after the judge, compare the new pages with the old version's word by
word (map the leaves by printed page; strip markup; `difflib` on tokens) and have subagents (reader model) check every
difference on the new scan. In the earlier work, of 389 such differences most were the author's revisions, but 33
were faults of the new text the pipeline had passed (straight apostrophes, a misread stop, a stray accent, italics)
and 7 printed misprints came to light. Carry the old version's `[[corr]]` marks over where the new edition prints the
same error, and compare the markup per page (notes, blockquotes, verse, centred lines) the same way.
Reasons to redo a whole book: a cleaner scan is found; the workflow has improved enough that a new pass would correct
a significant number of errors; the style rules have changed enough that the book visibly differs from newer ones.

## Not yet solved

- Folding maps and large plates scanned in sections; two-page spreads. A large map is shown at the column width,
  where its names cannot be read, and the editions do not link a picture to its full-size file.
- Eighteenth-century printing (long s, catchwords): the prompts say "long s → s, omit catchwords". Run the two-draft
  method on a sample first (a reader model drafting alone was found to modernize old spellings).
- **Volumes of a multivolume work are separate books** (Tom, 2026-12-17): each its own slug, scan, queue row and
  `series`; the site links them. Not yet met in practice: the first such books are the two volumes of *Life and
  Letters of Bayard Taylor*. Open questions to settle on them: an index printed only in the last volume (it is
  transcribed with that volume; its page references point to the other volume's pages, which `<pref>` cannot link);
  a contents or list of illustrations for the whole work printed in volume 1. One volume split across two IA items
  (rare) can still use `source.items` (`book-json.md`).
- Endnotes printed at the end of the book rather than at the foot of the page: a “Notes” division, the numerals kept
  as `<sup>`, not linked.
- A second stream of small type running along the foot of many pages under the main text (not footnotes):
  `[[stream]]` (`page-markup.md`; test `SecondStream`). It goes after all the other divisions; a stream that should
  stand elsewhere (after its own chapter, in the middle of a book) is not yet supported.
- A paragraph that runs on after a centred display line (a shop sign quoted in capitals): `[[cont]]` is accepted only
  at a page top or after a block, so such paragraphs are set as new ones; a candidate for the compiler (with a test).
  Catchwords in small capitals printed as centred lines inside running sentences were typed inline in `<sc>`
  (assumed), so the editions do not centre them; a markup for a centred phrase inside a paragraph would show them as
  printed.
- Greek, Arabic or other scripts quoted in the text: transcribe in the script. Tried on a few words of Arabic
  (2026-11-20): the reader drafted them letter for letter, Maghrebi letters included (ڢ, گ, ک), and a spot-read on
  crops checked them; digits are stored in reading order. Rendering checked in the browser and the EPUB; a book with
  long passages is still untested. Open: the renderers do not tag such text with `lang`/`dir` (screen readers may
  pick the wrong voice): for a later session, with a test. Chinese script (about 400 characters in one book,
  2026-11-22) went through draft, corrections, judge and the builders; spans tagged `lang` (test
  `test_han_script_tagged`); see `lessons.md` "Chinese or Japanese script". Japanese script: a few pages (a
  syllabary, a hymn, a boxed page of katakana) were drafted in reading order on full-size crops and checked by a
  second model; furigana not typed (no ruby markup: a candidate); renders with `lang="ja"` in the browser build.
  Before the first book with more than a few characters of a script, try a sample page through draft, corrections
  and the three builders (does the EPUB reader's font have the characters? does LibreOffice's?), and write the result
  here.
