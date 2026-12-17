---
name: digitize-book
description: Transcribe a public-domain book (or one volume of a multivolume work) from its Internet Archive scan and publish it on the Miscellaneous Books site (HTML, EPUB, ODT, JSON). Use when starting, resuming or revising a book in wip/ or books/.
---

# Digitize a book

Follow `notes/workflow.md` stage by stage (commands are there); this skill is the order of thought and the
places where books actually go wrong. Rules: `AGENTS.md`. Text decisions: `notes/style.md`. Written for any agent:
where it says "a subagent", use your agent's own, or headless `reader` calls through `tools/llm.py` if it has none.

## Before spending anything

0. `python3 tools/llm.py which`: the backend and the models the roles resolve to. A backend or model name not yet
   `tested` in `data/models.json`: selftest first (`notes/workflow.md` §0).
1. The book's queue row is ready (`notes/selection.md` §"Before starting"): scan chosen, no question of edition
   open. Set it `in progress` with `"started": "<date>"`, create `wip/<slug>/log.md`, commit, push and merge, so that
   any other session sees the book is taken. A volume of a multivolume work: `series` in `book.json`; read the log
   of the other volumes, if begun, for the decisions already made (contents style, subjects, cover kind).
2. Fetch once from IA, make page images, **look at every contact sheet** and a dozen pages at full size. A
   missing, cut-off or blurred page, or an unopened folding plate, stops the book here (try another scan).
3. Write the page map in `wip/<slug>/log.md`; cache the page images in Drive (needs a Drive connector; without
   one, say so in the log and go on); extract full-size leaves for the plates and the book's picture
   (`images/cover.jpg`: the cover if the title is clearly readable on it, otherwise the title page —
   `notes/workflow.md` §5); commit.
4. Read `notes/lessons.md` "Always" and the triggers this book has. If the book has something in
   `notes/workflow.md` §"Not yet solved", either add the support first (tool + test + markup doc), or do the book
   with the nearest markup and say what is not yet right in its log and `notes_on_text`; if it cannot be done
   acceptably, the book waits and Tom is told why.

## Transcribe

Reader-model draft (`ocr_model.py --model reader`) → `normalize.py` → checker-model corrections
(`--model checker`, a different model) → `normalize.py` → `review.py` → `judge.py` (reader) → scan checks.
Never a single-model text; never Claude Fable. Commit after each run. While runs go, do the page map, crops and
metadata. Draft pages refused by the output filter: `tools/ocr_fallback.py` straight after the draft run; never retry
them and never type them yourself (in at least one agent it ended the session). Name them in the log and proofread
them against the scan (workflow §2).

## Where these books go wrong (check each)

- **Proper names and foreign words**: models write the familiar form. Any judge spot or re-transcription spot on a
  name gets a crop.
- **Italics**: transcribe them as printed, always. The renderers turn long italic passages roman in the built versions (`notes/style.md` §Editions); never remove italics from page files for that reason.
- **Old spellings** (`shew`, `chuse`, `to-day`, `connexion`, `Hindoo`): must survive; a change towards the
  modern form is suspect.
- **Page joins**: every `[[cont]]`; hyphen joins (`keep_hyphens` for real compounds; preflight already
  leaves out the joins the book settles by printing the whole word elsewhere, and marks "keep_hyphens?" where it
  prints the hyphenated form).
- **Headings**: in upper and lower case (preflight `heading-caps`); one `#` per division, as the printed contents has them; chapter summaries `[[subtitle]]`;
  no running heads; parts before chapters.
- **Contents** (decided book by book, Tom 2026-11-19): follow the printed contents, deviate where a digital reader
  benefits; entries alike within the book, neither too many nor too few (`toc`, `toc_entries`: `notes/workflow.md`
  stage 4 "Contents"). Print the compiled entries and read them before the build; record the decision in the log.
- **Front and back matter**: `divisions` in `book.json`; what is left out of the reading editions and said so. The **title page** (kind `titlepage`, with its verso) is the first page of the editions: read it against the scan, every line `[[center]]` with capitals as printed; what stands before it is left out. Every `#` heading before the first chapter gets its kind (preface, introduction), because the picture on the book's page links to the first `chapter`.
- **A long text without chapters** (diary, letters): `toc_entries` of the editor's, chosen as pages (5–15 printed pages each, a title saying what it covers); the compiler splits the division at them (`notes/workflow.md` stage 4).
- **Notes**: marks pair; continued notes; notes on plates.
- **Verse, letters, inscriptions, tables, front matter, footnote pages, catalogues and advertisements**: spot-read against the scan (a subagent on the reader model), with preflight's lists and `tools/tess_compare.py`'s list to settle on crops.
- **Illustrations**: every `[[image:]]` has a crop that was looked at; every preflight `caption-tail` item settled (a cross-reference goes into the caption line); captions; alt text says what is shown. A frontispiece in the front matter: set `frontispiece` in book.json.
- **Errata list printed in the book**: applied right after the judge, every entry checked on a crop (`notes/workflow.md` stage 4); an errata word already “right” in the file is a silent correction to undo.
- **Printer's errors**: few, certain, each `[[corr printed|corrected]]`. A turned or wrong letter is printed faithfully by every stage and never marked unless looked for: crop every item of preflight `misprints` and `rare-forms`.

## Metadata and summary

From the title page. `subjects` (required): a few plain terms, reusing those of other books where they fit
(`notes/site.md`). Summary: 60–150 plain words (`notes/style.md` §Site text) — who the author was, what kind of book
it is and what is in it, for a volume which part of the work, what a reader should know. No praise. Serial commas
(“A, B, and C”) and curly quotation marks in everything written for the site (preflight `serial-commas` lists
candidates: read them). Published after 1930: `public_domain_note` with Tom's confirmation.

## Verify and publish

`preflight.py` PASS → browser look at the built pages → the re-transcription check (`quality_audit.py`, workflow §7:
start its `read` early, in the background), every spot confirmed on a crop, every error fixed, record in `book.json` → `publish.py` → log, metrics → tests, commit, PR, merge → open the live page. The queue row is `published`; the request is `done` when all its books are published or rejected.
A preflight item that is the check's mistake, not the book's: `notes/workflow.md` §"When a check is wrong"
(waive one item; for a kind of book, leave the book ready, fix the check with a test, and the next session
publishes). Three failed attempts at a cause in the book: the book waits.

## New version of a published book

Edit `books/<slug>/pages/`; bump `version`, `date`, `history`; preflight; audit record (copied with a `note` unless the text was transcribed again); `publish.py`; errata
follow-through (`notes/errata.md`).
