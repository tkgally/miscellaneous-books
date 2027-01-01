# Lessons — a checklist keyed to what the book has

Read **Always**, then only the sections whose trigger matches the book. Every line is something that went wrong
once. **Lessons dated up to 2026-12-16 were learned on the earlier work this project grew from (and on the project
before that); their examples are books not on this site.** They are kept because they apply to transcribing any
printed book. Models are named by role (`data/models.json`): the reader, the checker. Rules for this file: a
lesson a script can check goes into `tools/preflight.py` or a test instead, and is listed in `checks.md`;
otherwise one or two lines under the right trigger; when a section passes ~12 items, merge or delete.

## Always

- A Digital Library of India scan can be unusable in ways its item page does not show (*History of the Rebellion*, 2026-12-25: another book’s index inside it, an upside-down page, truncated and faded leaves): sample leaves and look for short text blocks before adopting one.
- A book with no table of contents and very long divisions: the running heads (tesseract on the top strip) with the paragraph openings give a subagent enough to title contents entries every 10–12 pages (*History of the Rebellion*: 111 entries).
- A table that runs on over pages: the drafts and the judge put no `[[cont]]` before the first row of the next page, so each page became a table of its own (*The Mongols*, 2026-12-23: 10 pages, found by the proofreading). After the judge, list the pages that begin with a pipe row where the page before ends with one.
- A Toronto (Robarts) scan can lack a leaf and leave a folding map unopened (*The Mongols*, Curtin, 2026-12-23: foreword pp. xiii–xiv; the map shows only its back): another library’s scan of the printing (here North Carolina) had both. Follow the roman folios, and look at every fold-out leaf.
- A scan fetched from IA is cached in Drive at once, even if the book then goes to `waiting` or is rejected: *Niphon* was fetched twice (2026-11-23 and 2026-11-25).
- A worn-type book has commas that show only a dot: the drafts read a comma, the checker a full stop, and the judge sides with the checker (*Terrorism and Communism*, 2026-12-26: all four judged stops were worn commas; a fifth, very faint, was found only by the re-transcription check). Crop every judged stop in mid-sentence.
- Page images put together from two scans by a page-offset table (*New Series of Boxiana*, 2026-12-29): a plate that only the second scan had was taken for printed p. 32, which was never transcribed. Preflight `folios` passed (one unnumbered leaf between 31 and 33) and so did a word comparison with the second scan’s OCR. After the draft of a composite, list every step of more than one in the `[[page]]` numbers and look at each, above all where a picture stands between them.
- Worn type can leave the hyphen at the foot of a page unprinted; the halves then stand as two words (“impor” / “tance”), and preflight `joins` passes (*At Home and Abroad* II, 2027-01-01: nine pages, found by the spot-read). Have the spot-read look at page joins; a script that joins each page’s last word with the next page’s first and looks it up in the published books finds the rest.
- The drafts can type a printed contents' numeral and title as two paragraphs (*Colorado*, 2027-01-02: 22 check errors on one page): look at the contents page file after the judge, one entry to a paragraph.
- **Never publish a single-model transcription.** Drafts run away, truncate, drop first lines, duplicate
  passages. Two differently biased readings, differences judged.
- A turned letter or a small misprint in an ordinary word (“Aute” for “Ante”, “comnunication”, “wanity”) is typed as the intended word with no `[[corr]]` by both readers (three audit errors, 2026-12-22 to 2026-12-29). No script can find them; the spot-read and the check are the net, and each one found gets a `[[corr]]` mark, not a silent fix.
- **Models silently restore what they think the text should be**: modern spellings, familiar place-names,
  regular grammar. A familiar title too: “Ta-ra-ra-ra-boom-de-ay” typed with three “ra” by every stage (*A Woman Alone*, 2026-11-22; found by the spot-read's tesseract comparison). The check is a second reading with a different bias, never the same model again.
- A spot-reader's own `[[corr]]` marks are read by the session before they stand: in *West African Islands* (2026-12-03) it marked a comma after the year on the
  title page, a comma in the contents and a colon in the catalogue, none unmistakable; taken out (`style.md`: only unmistakable errors).
- **Readers and judges are wrong about 1 time in 6–30** on the changes they propose. A proposed change
  to a letter is looked at on a crop before it is accepted, above all one towards the more usual form.
- A page whose two readings differ in length by more than 5% needs a look (`review.py`): crop it before `pages/` is made. *Vacation Days* p0058: the checker pass dropped two lines after a picture, the judge sided with it, and only the rendered look caught it (2026-11-22). Before publishing, compare each page's length in `draft/` and `pages/` by script. Do it also straight after `pages/` is made from the judge: *A Hoosier in Honduras* p0051 (2026-12-09) lost the end of a paragraph that wrapped round a picture (the verifier moved the text below the picture; the judge took the verifier's empty reading at one end and the draft's at the other); the subagent settling the judge spots found it.
- A picture the verifier moved into mid-paragraph can come out of the judge twice (its spot keeps the draft's picture, another takes the verifier's): *My Trip in the John Williams* p0058 and p0147 (2026-12-10). After `move_pictures.py`, count `[[image:` lines per page in `pages/` against `draft/`.
- A short word that begins a line after a line ending in a look-alike word is dropped by every stage (“Russian was | as limited”, *The Real Siberia* p0347, 2026-12-12: found only by the re-transcription check). Not checkable by a script without the line breaks; the re-transcription check is the net.
- `review.py`'s "not applied" corrections are unjudged and can be real: a dropped word (*Gentle Jehu* p0089 “are”) and a
  misread word (*Nile* p0206 “outang”). Crop every one.
- A judge spot that adds a hyphen at a line end (“sign-” | “setting forth”) is read with the next line: the verifier and the judge took a speck for a hyphen twice in *The Footpath and Highway* (2026-11-30), which would have joined two words.
- **Preflight's lists miss misprints that are not words** (“capenter”, “aligators”, “susually”: *Twelve Years a Slave*, 2026-12-23, over a dozen in a carelessly set book): have the spot-read list the words that no published book has, and crop them.
- **A word list set against sister volumes finds them before the check** (*Boxiana* I revised and New Series I, 2026-12-29: about 85
  marked in two books): words used once in the book and never in the other volumes; for a book without sisters, those one letter
  away from a word common in `books/*/pages`. The list (150–400 items) is read by eye, and each likely one is seen on a crop.
- More reasoning effort is not better OCR; text-only clean-up without the image is not worth doing.
- Take the bibliographic facts from the title page, not from IA's record.
- Start the model runs first and do page-map work while they run — but only after the scan check has come back (a missing or damaged page found after the draft wastes it).
- Screenshots are for layout only; preflight and the audit are for the text.
- A split division whose `#` heading is followed by a line before the first entry's block (a centred note under a part title): put the first `toc_entries` entry at that line, or the division's first page is its heading alone (*From Saranac to the Marquesas*, Part II, 2026-11-30: caught by the rendered look).
- A second line of a chapter’s heading (“Part I.—…”) that the drafts type as `##` does not reach the contents, so chapters look alike there: make it a second `[[subtitle]]` and give the divisions a `toc_title` (*At Home and Abroad*, 2027-01-01).
- Read the generated contents as a reader would before publishing: the first three books went out with
  chapter entries unlike one another (long summaries dropped) and a 90-page diary as one entry; Tom asked for
  contents decided book by book (`workflow.md` stage 4 "Contents") [2026-11-19].
- Centred italic subheadings inside chapters: the checker pass dropped five as if running heads, and the judge's “could not undo” left them out of `judge/`; when `report.txt` says so, start `pages/` from the draft and re-apply the other spots by hand (*A Woman Alone*, 2026-11-22).
- Running heads that repeat the chapter title: the checker pass dropped 26 chapter headings as running heads, the judge restored 17 and “could not undo” 9 (*Japan for a Week*, 2026-11-22); same remedy: `pages/` from the draft. A running head kept as a heading at a page top is listed by preflight `running-heads` (since 2026-11-28; *Fair Lusitania*’s “# Contents.”).
- List every `#` and `##` line after the judge: drafts type an odd running head (a chapter title on one page, "Index" on
  index pages, "List of Illustrations" on its second page) as a heading (*Path of the Conquistadores*: 4, 2026-11-20).
- A plate or map bound after the contents (after the title page): `frontispiece` puts it at the top of the first chapter, above its heading, not after the title page (*Travels in the Sandwich and Society Islands*, *On Trek in the Transvaal*, 2026-12-06: both maps; said so in `notes_on_text`). A candidate for the compiler: place such a picture after the title page.
- **Publishers’ catalogues and advertisements** hold most of the errors the checks find (*On Trek in the Transvaal* 5 of 6, *Through Norway with a Knapsack* 17 of 17 and 33 more on a proofreading, an audit of 2026-12-13 31 of 36: figures inside italics, run-over title lines in small capitals typed as capitals, initials in small capitals, quotation marks). Every book with such pages: a reader-model proofreading of them on PIL crops (tesseract hangs on them) before the check (`workflow.md` §4). The proofreader keeps each printed display line (title, author, edition) a paragraph of its own: *Voyage to Japan*'s proofreading ran them together and the check counted 6 errors (2026-12-14).
- The corrections pass (checker) moves upright figures into the italics on catalogue pages (`8<i>vo</i>` → `<i>8vo</i>`, `10<i>s.</i> 6<i>d.</i>` → `<i>10s. 6d.</i>`), and `review.py` applies such markup changes unjudged: *Coffee Houses in England* (2026-12-21) had about 500 in an 80-page catalogue, put back by the proofreading subagents on crops; the re-transcription reader reads them italic too (53 of its 58 differences). On these pages the figure is upright: look at one on a full-size crop and give the proofreaders the answer.
- A head-piece printed above a running title that is left out (“the book's title above Chapter I”, kind `front`) is lost with it: put the `[[image:]]` after the title, above `# Chapter I` (*Across Central America*, 2026-11-28: caught by the rendered look). That works only for an ornament (listed in `ornaments`); a drawing or photograph there is still lost: put it after Chapter I's heading and `[[subtitle]]` lines (*Untrodden Paths in Roumania*, 2026-11-29: caught by the rendered look).
- `omitted_from_reading` names only what a division really leaves out: a printer's imprint after “The End” stays in the
  last chapter (*Kothari*, 2026-11-20: caught by the rendered look).
- The scan check follows the roman folios of the front matter too, and reads the join of every pair of front-matter pages: *To the Andes* (2026-12-10) lacked the leaf of preface pp. viii–ix (p. vii, the heading page, has no folio), and a subagent check that followed pp. 1–174 passed it; the spot-read saw that the preface did not run on. Taken from the Toronto copy.
- A copy can lack a leaf of unnumbered front matter with nothing to show it but the count: in *Homes of the London Poor* (2026-12-22) the title leaf was followed by p. 5; pp. 3–4 (a prefatory note) were in another copy. Count the leaves before the first folio, and where another scan of the edition exists compare its front matter (its `_djvu.txt` is enough).
- A Kirtas scan with the outer edge of a leaf lost in a tight binding (the last letters of every line: *Sunny Lands and Seas* p. 2, 2026-11-26) passed a scan check that looked at the feet of the leaves; the draft's 〓 marks showed it. Ask the scan check to look at the outer edge of every leaf as well.
- A blank page with heavy show-through: the reader's draft typed the reversed text of the next page as a page of its own (150 words, *Letters from the West Indies* p0292, 2026-11-30), and the verifier kept it; preflight `folios` listed it by its odd page number and the spot-read set it `[[blank]]`. Look at every leaf the scan check calls blank against its page file. *A Russian Journey* (2026-12-15): the draft typed the show-through of two chapter half-titles on their blank versos as `#` headings, the verifier said `[[blank]]`, and the judge sided with the draft; a book with half-titles: grep the versos for headings after the judge.
- A Kirtas scan can crop a leaf's text block and pad it with white, so the margins look normal (*Across America and Asia*, 2026-12-16: five leaves; the draft marked 〓 on two and guessed the lost letters on three). `tools/text_widths.py` lists leaves narrower than the book's measure; the scan-check prompt now asks for it.
- A page whose line beginnings are hidden in the gutter (*Through Norway with a Knapsack* p. 169, 2026-12-07) passed the scan check, and the draft gave no 〓: it guessed three words (“such” for “all such”, “flies” for “falls”). The tesseract comparison showed it (cut words at the line starts: “gland”, “ish”); read every `tess_compare.py` item that is a word cut at the start of a line as a sign of a damaged leaf.
- A folded page corner (the right ends of the last four lines lost) passed the scan check by a subagent; the draft's 〓 marks showed it (*China and Japan*, p. 105, 2026-11-22). After the draft, `grep -l 〓 draft/*.txt` and look at each page at once: a damaged leaf is taken from another copy while the scan is at hand.
- Tables and multi-line letters inside quotations or footnotes: the markup has neither (a table in `<blockquote>` shows its pipes; lines after a `[[fn]]` become body text). Close the quotation round a table; join a letter in a note into the note line (*Venezuela*, 2026-11-22: preflight `conservation` and `note-tail` caught both).
- A leaf IA stores as an empty jp2 (a few hundred bytes, all black): the reader's draft wrote a note to the user instead of a page (*Japan, the Amoor, and the Pacific* p0155, 2026-12-15; preflight `stray-markup` caught it). `unzip -l` the jp2 zip for files under 5 KB at the scan check: blank versos, or missing pages to take from another copy.
- A leaf fetched from IA's `page/n<N>.jpg` can be one leaf off from our `pNNNN` (*In Bamboo Lands*, 2026-12-16: n385 was p0386); confirm each by its folio before reading it.
- A scan bound with another book (*Bush Life in Australia*, 2026-12-04, with *Western Barbary*): move the other book's page images out of the pages directory before `drive_cache.py pack`, and give the runs `--pages` (leaf numbers, `7-174`, not `p0007`); preflight `leaves` counts only leaves between the first and the last page file.
- A script of the structure pass that restyles headings (stripping `<i>` from section headings set in italic) removes
  the print's italics: *The Literature of Roguery* I (2026-12-28), 29 headings, caught by the re-transcription check
  (6 of its pages). Headings keep the italics the print has; change heading lines only in level and place.
- A book whose author sets plot summaries or other passages in smaller type: the drafts make some of them
  `<blockquote>` and not others (*Literature of Roguery* I: about 75 pages wrapped, 7 missed). Have one subagent check
  every page's line pitch against the files; all such passages are set off.
- The National Sporting Library uploads (`_images.zip`, pages numbered `_001`): vol. I of *Boxiana* skipped three
  openings, so follow every folio from montages of the running heads before anything is spent (2026-12-29).
  Vol. III had the ends of one page’s lines hidden in the binding, which that check passed (the draft’s one 〓 showed it):
  have the gutter side of every leaf checked in montage too. In these books the drafts also wrap many of the small-type
  fight reports in `<blockquote>` (82 pages in vol. III); they are ordinary paragraphs.
- A heading printed with a closing comma and a `[[subtitle]]` under it compiles to a title like “Tom Duggan,. The
  Little Paddy” in the pager and contents (*Boxiana* II): give the division a `title` in book.json. A candidate for
  the compiler, with a test.
- A verse section that fills many pages: the drafts put `[[cont]]` at the top of nearly every page, though a new
  stanza begins there (*Boxiana* II, seven pages; found by the spot-read).
- Pages taken from a different printing to fill gaps (*Boxiana* I, a PDF from Tom): take one page more on each side,
  match the joins word for word, and transcribe them in a run of their own (`--images` of their own directory).
- Unwrapping small-type passages by script leaves `[[cont]]` faults and half-wrapped letters: read preflight
  `compile` and look at the pages before and after each block (*Boxiana* I).
- A late printing from worn plates loses full stops by the score (*Eldorado*, 1859: 106; preflight `missing-stop`
  listed 32): have the spot-read follow line ends, page joins, and wide gaps, with a second copy of the same plates to
  show which were set.
- The queue's scan can be found short only at the scan check, and the next one too: *Eldorado* took three (a torn leaf;
  “Missing Page” placeholders in a Cornell copy). Look in the OCR text for “Missing Page” before fetching a whole copy.
- A pure black-and-white scan (*Boxiana* IV): the drafts read it well (no page refused, 0 errors in the check), but the judge took a broken
  “3” for an “8”. Settle doubtful figures and letters on a grey rendering of the page. Page images cached as 4-level PNG take a quarter of the space.

## Trigger: plates (tipped-in leaves) and a frontispiece
- A title page that says “With a Map”: look for it at the scan check; where the scan has none, another copy’s `scandata.xml` shows which leaf is its `Foldout` (*A Journey to Central Africa*, 2026-12-29: taken from the 1859 printing). With `frontispiece`, list two pictures in the reverse of the order wanted.
- Engraved lettering cut by IA's crop or lost in a fold (*Travels in China*, 2026-12-25) is taken from another copy of the edition, a page at a time; a scan of the same edition can lack the coloured plates altogether, so look first.

- A folding plate or chart bound after the contents can have a page of its own where it is bound: a `divisions` entry `{"at": …, "kind": "front", "title": …, "reading": true}`. With `frontispiece`, two such pictures landed at the head of the Introduction in reverse order (*Claims of Japan* vol. 1, 2026-12-23).
- A copy can bind a second copy of one plate where another belongs, and a folding map can be torn along its foot with the other three edges whole: ask the scan check to follow the plate numbers and to look for the map’s frame on all four sides (*North American Indians* I, 2026-12-22: plate 64 and the map taken from another copy).
- Plate leaves cut out of the IA copy (*Motoring in the Balkans*, 2026-12-10: frontispiece and three leaves) can come from a Google scan of the same edition, but its page JPEGs (`/page/nN.jpg`) are bilevel and show photographs blank: take the plate from the item's PDF, which has a colour layer at 300 ppi.
- A leaf taken from another scan (`extra_leaves`): look at that one leaf alone before using it. A strip of several leaves sorted wrongly put the title verso in place of the dedication (*From Saranac to the Marquesas*, 2026-11-30); the draft's `[[blank]]` showed it.
- A picture's id is its leaf (`pNNNN-k`): it cannot be moved to the next page file to stand after a verse there; leave it at the page end (*Journal of a Lady’s Travels*, 2026-11-29: preflight caught the missing image).
- A map bound after the list of illustrations falls into that division and is left out of the reading editions: give it to `frontispiece` (it then opens the first chapter) (*Clark*, 2026-11-27: caught by the rendered look). Since 2026-11-29 preflight `omitted-edges` lists such a plate (*Wanderings in a Wild Country*: a reading division “Map” of its own).
- A map or plate bound after the index falls into the index division and is left out of the reading editions: give it a division of its own (`{"kind": "back", "title": "Map", "reading": true}`) (*A Summer Ride through Western Tibet*, 2026-12-16: caught by the rendered look).
- A folding chart bound before the title page falls into the front matter and is left out of the reading editions: list it in `frontispiece` (two halves: the right half first, as each goes to the same place) (*Whittingham*, 2026-11-27: caught by the rendered look).
- Pictures printed on the contents or list-of-illustrations pages go wherever those pages go (left out of the reading editions): say so in `omitted_from_reading` (*Present-Day Japan*, 2026-11-22). Not yet said in *The Burden of the Balkans* (Skenderbeg’s Helmet, p. xii) and *Via Rhodesia* (p. xiii): at their next versions.
- A half-title before a late chapter (a contributed letter) with the chapter's portrait two leaves later: as `front` it takes the portrait out of every edition; make it a reading `part` (the chapter nests under it) with a short `title` (*Polar Gleams*, 2026-12-02: preflight crashed on it, fixed). A section half-title with nothing after it (“Appendices”) is better left out (`front`) than a page with only its heading.
- A plate's numbered key (1. … 2. …) typed as paragraphs after the caption would take the next page's `[[cont]]` and split the text: put the key in the `[[caption]]` line (*Jungle Trails*, 2026-11-30: three plates; with the two-line captions joined by script).
- `ocr_model.py --pages` takes leaf numbers (`7-355`), not names.
- A plate whose picture is missing (blank in the scan) with only its caption as text: the caption lines on the plate leaf take in the paragraph continued on the next page (`[[cont]]` joins to the last block before it). Move them after that paragraph on the next text page and leave the plate leaf empty (*Winter Wanderings*, 2026-12-06: 18 plates; caught by the rendered look).
- Tissue guards: the draft transcribes what shows through them (the whole title page; the frontispiece as an `[[image:]]` with its caption), so the text appears twice (*Sunny Australia*, 2026-11-23: seen as a length change on p0010). Empty those leaves to `[[page ?]]` and say so in `notes_on_text`; better, leave them out of `--pages` when the scan check names them.
- Plates with a bracketed folio of the page they face at the foot (“336]”, *America as I Saw It*, 2026-12-18): the verifier and the judge typed it as `[[page 336]]` on four plates and the draft on ten; preflight `folios` lists them as repeats. Set every plate leaf `[[page ?]]` after the judge.
- Captions printed in small capitals: drafts type some as `<sc>…</sc>` in lower case and the rest in upper and lower
  case; grep `[[caption]] <sc>` and make all upper and lower case (12 of 148 in *Via Rhodesia*).

- A picture printed beside or above the `#` heading of a division left out of the reading editions (advertisements,
  title page) belongs after that heading in the page file; before it, it ends the previous chapter (*West Coast of
  Africa*: the royal arms of the advertisements showed at the end of the last chapter).
- A plate bound in the middle of a sentence that goes on after a verse on the next page (the compiler cannot join prose across the verse) splits the sentence: `leaf_order` reads the page after the plate first (*The Antipodes and Round the World*, p0218, 2026-12-04: caught by the rendered look).
- A plate bound just before the page it faces, where a letter or section begins, ends the division before; `leaf_order` reads it after that page (*A Trip to Mexico*: 3 plates; caught by the rendered look).
- Tissue guards over plates show the plate or the facing text through: leave them out of the draft (they invite ghost text) and waive each in `leaves`.
- A picture printed above a chapter's `#` heading (a head-piece photograph) ends the previous chapter unless it is an ornament: put its `[[image:]]` after the heading (*Trans-Caspia* p0166: caught by the rendered look); and after the `[[subtitle]]` line, or the chapter's title drops out of the contents (*An Artist in the Himalayas*: 8 chapters, caught by reading the compiled contents).
- A `toc_title` written by hand is plain text: its italics are lost.
- A book with a head-piece over every chapter: the draft left out two of 33 and the crop subagents, working from the draft's image lines, did not see it; the spot-read did (*China and Japan*, 2026-12-02). Count the head-pieces against the chapters by script (`grep -B3 '^# '`).
- Decorative chapter head-pieces and tail-pieces: drafts mark each as `[[image:]]`; keep them, crop them, list them
  in `book.json` `ornaments` (shown small; Tom, 2026-11-20).
- A picture can split a sentence before a capitalized word ("chief of the | Easterlings", *By Fell and Fjord* p0224):
  preflight `image-splits` looks only for lower case after the picture; read the text before each picture (for the review).
- A frontispiece printed sideways has no caption to show which way: crop it, look at both turns.
- A photograph printed sideways can be described as some other picture by the draft (*Lands of Summer* p0020: “a river with a moored boat” for a road below Etna; caught by the rendered look). Ask the crop subagent to compare each `[[image:]]` description with its upright crop.
- A sideways plate with two pictures, turned upright, puts the picture printed lower on the leaf on the left: the joined caption follows the upright picture left to right. One of eight was typed the other way (*A Circuit of the Globe* p0434, 2026-11-30: caught by the rendered look); ask the crop subagent which picture is on the left and compare. Pictures put together outside `crop_image.py` (two photographs stacked in PIL) were saved above quality 75: run `crop_image.py --shrink` on the images folder after such crops (test `ImageLimits` caught ten).
- A plate number printed apart from the caption (“PLATE IV.” at the top, the caption below): the drafts type it as a `[[right]]`, `[[center]]` or separate `[[caption]]` line, varying plate by plate; a paragraph line on a plate leaf breaks the `[[cont]]` join of the text across it (preflight `joins`) and scrambles `conservation`'s caption order. Put it in the caption line: `[[caption]] Plate IV. …` (*Impressions of America*, 42 plates, by script, 2026-12-10).
- Plates printed sideways: `crop_image.py --rotate 270` when the caption reads bottom to top along the right edge.
- A footnote that is itself music (“Sometimes sung thus” and two bars, its mark inside the music above: *A Girl’s Winter in India* p. 185): make the bars an `[[image:]]` with the note as its `[[caption]]` (mark ¹ kept), not `[[fn]]`, which has no reference in the text.
- Printed music (*Aloha!*, a line and a full page): a picture (`[[image:]]`, crop with the words under the notes); the description gives the words as printed, and is checked on the scan like text.
- “To face p. N” under a plate: not transcribed (the earlier books never kept it; the prompt says so since 2026-11-21). *Argentine Plains* kept 26, and the paragraph a plate interrupts was joined to that line, right-aligned (caught by the rendered look).
- Pen sketches with hand-lettered titles: the draft put the title in the `[[image:]]` description, not a `[[caption]]`, and the crop left it out, so the title was in no edition (*To the Golden East*, 9 of 32 sketches, 2026-11-29: caught by the rendered look). Ask the crop subagent whether each title is inside the crop, and give every titled picture a `[[caption]]`; preflight `image-titles` lists such pictures (since the review after 140 books).
- Two drawings printed overlapping under one caption (*A Collector’s Rambles* p. 113): two crops (the overlap painted out) showed as a captioned picture with a white notch and an unrelated uncaptioned one. Crop them as one picture, as printed, painting out only the text beside them (caught by the rendered look).
- A plate with two or three pictures and one printed caption: the draft made one `[[image:]]` for all of them and typed a title shared by two captioned pictures as a `[[center]]` line (preflight `conservation`, captions, caught it). One `[[image:]]` per crop; a shared title joins the last caption after a full stop (*The Newest Way Round the World*, 2026-11-29).
- A small figure drawn inside a line of text (a zigzag in “by a sharp ⁄ the engine”, *Along the Andes* p. 63): the markup has no inline picture, and the draft's `[[image:]]` mid-sentence shows as markup (preflight `stray-markup`). Split the paragraph there with `[[cont]]`, let `move_pictures.py` put the picture after the paragraph, and say so in `notes_on_text`; check that the paragraph after a picture that ends a sentence with “thus:—” keeps its `[[cont]]` (caught by the rendered look).
- Leaves IA hides that are second shots of text pages (*Notes on Colombia* p0218–p0219, pp. 198–199 again) are drafted when `--pages` spans them: delete their page files (preflight `folios` shows the repeat) or leave them out of `--pages`.
- Tissue guards shot as extra leaves: IA usually hides them; copy `hidden_leaves` from `leaves.json` into `book.json` `source` before preflight instead of waiving each leaf (*Along the Andes*: 50).
- Set `frontispiece` in book.json, with or without a caption (preflight follows moved images since 2026-11-19).
- A plate with a label or sub-captions run on in one printed line: one `[[caption]]`, parts separated by full stops;
  only lines printed one under another are separate `[[caption]]` lines (`page-markup.md`; test `CaptionLines`).
- A folding map shot in two halves: crop each half; try joining them only if the shots overlap (they did not in
  *Corona and Coronet*: a strip at the fold was missing, said in `notes_on_text`).

- A cut at the top of a page with the paragraph from the page before running on under it: the verifier types `[[image]]`, caption, then `[[cont]]` text, which the compiler drops (“[[cont]] not at the top of a page”; *Camps in the Caribbees*: ten pages). Move the picture after the continued paragraph, which is where the editions would put it.

- A plate caption printed as a title and a descriptive sentence in one run is one `[[caption]]` line; drafts type two (*A British Officer in the Balkans*, 2026-11-23: 26 plates). Lines printed one under another are separate `[[caption]]` lines (test `CaptionLines`).
- A plan's key printed on a leaf bound inside a paragraph (*Meeting the Sun*, 2026-11-30: two plans) splits that paragraph and the next page join: move the key's text into the page file after the end of the interrupted paragraph (`leaf_order` only moves the fault to the next join). Caught by the rendered look.
- Leaves scanned all black (blank pages masked by the scanner, Digital Library of India): the draft writes a note to the user instead of `[[blank]]`; review.py lists them as length outliers; set them `[[blank]]` after the scan check confirms they fall where blanks belong (*A Residence at Nagasaki*, 2026-11-23); by script where the leaf's mean brightness is 0 (*Meeting the Sun*, 67 leaves, 2026-11-30).

- A plate the list of illustrations places in the text may be bound as the frontispiece in every copy: check a second
  scan before moving it (*On Short Leave to Japan*).
- A leaf cut at the edge in the chosen scan, replaced by the other scan's leaf as `pNNNNa` (`source.extra_leaves`):
  preflight `leaves` then counts the cut leaf as done, so no waiver. Dense small type on a large page: `--halves` on
  the draft (*Cruise in the Mississippi*).
- A book of letters with a photograph bound before each letter (*Summer Greetings from Japan*): the plate would end the
  previous letter; move the letter's `#` heading onto the plate leaf and say so in `notes_on_text`. Compare the `#`
  lines of draft and judge (`grep -c '^#'`) after the judge: the verifier dropped two letter headings.
- Marginal decorations on every page (a bamboo frame and figure sketches, *Surface Japan*): the draft marks each as
  `[[image:]]` (158 in 157 pages), inconsistently; remove them after the judge with a script that keeps the plates by
  leaf, and say so in `notes_on_text` (ask Tom whether to show them).

- Chapters opened by a half-title leaf with a drawing, the title repeated on the first text page: one `#` division from the half-title, the repeat left out (said in `notes_on_text`); the re-transcription check then lists the repeat as a difference: record it as not an error. Small vignettes of objects (title page, half-titles) render at the full column width unless listed in `ornaments` (*Bohemia in London*, 2026-12-21: caught by the rendered look).

## Trigger: eighteenth-century printing

- **Margin notes beside footnote text** (*History of England*, Macaulay, 1769, 2026-12-25): drafts type them as
  `[[side:]]` inside the `[[fn]]` line, and the compiler drops them (preflight `conservation`). Those keyed * † ‡ are
  sub-notes of the footnote (`<sup>` and `[[fn para]]`); move the others beside the `[[fnref]]` in the text and say so.
  Keeping them in place is a candidate for the compiler (with a test).
- Quotations with “ repeated at every line start: models keep the repeats, which then stand mid-sentence once lines
  are joined; `tools/running_quotes.py` after the judge, its list looked at (*Embassy*, 2026-11-20). A listed mark
  just after `[[cont]]` at a page top, inside a quotation still open, is a repeat: *Journal of a Residence* v1 kept two
  as "real opening marks" (fixed in v2, review 2026-11-20). In a book without the convention the list is of real marks
  (*South by West*'s six, checked on the scan at the review).
- Drafts set a page-top continuation of a running-quoted passage as `<blockquote>` (21 pages of *Embassy*); the book
  sets no quotation off, so the compiler found "[[cont]] with nothing to continue". Running marks also stand at the
  start of each row of a quoted table; `running_quotes.py` does not look in tables (*Embassy*, 2026-11-20).
- A leaf taken from another scan (`/page/nN.jpg`): open it at full size before using it. *Western Wanderings* took the plate's blank verso (n141 for n140, from a misread contact sheet), drafted and cached it; the crop subagent found it.
- Scans of old multi-volume sets: the scan check found a missing first page of text and a missing frontispiece
  (UC copy) that IA's own page numbers did not show; another library's scan supplied them page by page.

- Long s in a 1795 printing (*The World Displayed* vol. 1, 2026-12-20): the reader draft typed one page's ſ as f throughout
  (p0226: “fhould”, “himfelf”), the corrections pass fixed it, and the judge sided with the draft on all 12 spots. After
  the judge, grep the pages for common long-s words (`fhould|fome|himfelf|thofe|thefe|firft|moft|alfo|feveral`).
- `tess_compare.py` on long-s type lists nearly every s (13,710 items for 508 pages). Filtered by script to letters
  dropped, added or transposed (not s, f, l, i) it gave 21 items, all tesseract's. A long-s mode for the tool is a candidate.
- Chapter openings with a large initial: look at the size of the letters after it before making them alike. The
  session made all of them `<sc>`; they are full capitals, and the re-transcription check counted 5 errors of the
  session's own making (with the headings' italic “Chapter” it had removed).

- **Catchwords typed as text** (*History of London* vol. 1, 1766, 2026-12-22: 23 of 511 pages): kept by every stage and typed again by
  the re-transcription reader, so the check never lists them. Preflight `doubled-words` lists them at page joins since then: run it
  straight after `pages/` is made (a page that lost its `[[cont]]` is not compared), and look at each foot on the scan.
- Letters as note marks (ᵃ, ᶦ, ˡ, ᵒ, ˢ, ˣ): typed as `1`, `*`, or `°` on 10 of 92 pages. List the marks in order: a gap or a mark outside
  the alphabet's run is looked at on the scan (*History of London* vol. 1).
- Side-notes beside a line that begins inside a broken word come out in the middle of the word (“invi- [[side: …]] tation”, 49): move them
  before the whole word by script. The checker proposes other side-note positions by the dozen; they differ by less than a line.
- A second copy of the edition, even a bilevel Google PDF (24 MB, one request), settles blots, specks read as accents or stops, and
  whether a film's black frames hide a plate. Its OCR text and our copy's, both differing from the page file in the same
  way (s/f/l/i folded), make a list of about 90 places for 157,000 words in a second (4 were real).
- Microfilm scans: `text_widths.py` counts the black borders as ink and is no use; look at the edges on strips of whole pages.

## Trigger: a carelessly printed book
- List the lower-case words of the book that no published book has and that occur once or twice (a short script over
  `books/*/pages`), and give the list to the spot-read with its crops: *The History of India* vol. 1 (Marshman,
  2026-12-23) had over 50 misprints that both readings typed as printed (“seige” ten times, missing full stops),
  most of them not on preflight's lists.
- Models silently correct printed misprints: in *The World Displayed* vol. 1 (2026-12-20; about 35 misprints marked) the re-transcription check found “Charlcs” and “promissing” typed correctly by every stage, after the spot-read had settled every preflight and tesseract item. No list catches these; the check is the only net. Expect about one in 6,000 words in such a book.
- A figure “1” printed for the pronoun “I” (wrong sort) is typed faithfully by every stage and listed by no check (*A Nile Journal*, three times, 2026-12-14: found by the rendered look). In the spot-read, look at every “ 1 ” between words.
- A syllable printed twice across a line-end hyphen (“abso-|solutely”, *Voyage to Japan* p0082, 2026-12-14) is joined by every stage into a non-word that no list caught; the rendered look's reader saw it. A candidate for preflight (a word of the form X+Y where Y is a common word starting with the end of X).
- Words run together by tight setting (“atstated”, “andjudicial”, “fall,and”) are copied by every stage and missed by the spot-read; the rendered look found them (*Travels and Experiences in Canada*, 2026-12-11). Grep the page files for `[a-z][,;][a-z]` and for common words joined (`\b(and|at|the|of|to)[a-z]{4,}\b` not in the collection) before the build.
- A spot-reader given `rare-forms` in such a book marks every misspelling (*A Hoosier in Honduras*, 2026-12-09: 75 marks, 41 of them spellings that could be the author's: stiring, intelect, marraige, govenor twice, burrying twice). Tell it the rule of `style.md` (turned, wrong or dropped letters, doubled words: marked; consonant doubling, ie/ei and other spellings: as printed), and read its list before it stands.
- *Round the World in 1870* (2026-11-29, about 30 printed misprints): two spot-readers at once, one on `tess_compare.py`'s list and one on everything else, each told to edit only its own items, finished in ten minutes; they overlapped on two pages and differed once (p0416), so grep for a doubled `[[corr` and crop any page both touched.
- A copy whose owner inked in the errata: the corrections pass typed the ink, not the print (*Round the World*, p0308, p0337, 2026-11-28; the spot-read undid it). Name the inked pages in the scan check and give them to the spot-read; the errata go in as `[[corr]]`.
  Applying the errata showed 23 more places where draft, corrections pass and judge had typed the owner's ink (“Dual” for printed “Duel”, “in olden” for “iden”, “pots” for “peats”): in an inked copy, apply the errata early, with each entry's printed word checked on a crop, and treat every errata word already “right” in the file as a misreading.

- *Scouting for Stanley* (1890): 14 printed misprints, 11 of them transposed or dropped letters (“themsleves”, “argeed”, “vegtables”) that neither `misprints` nor `rare-forms` lists; the spot-read's tesseract comparison of every page found them. When preflight lists two or more misprints, ask the spot-read for a full-page tesseract comparison (and a check for such words is a candidate for the next review).
- The tesseract comparison is `tools/tess_compare.py` since the review after ninety-five books (it lists; the spot-read settles on crops).
- An italic word hyphenated across a page break (`<i>Bagh-</i>` | `<i>dad,</i>`) is not joined: put the hyphen outside the closing tag.

- A misprint split by a line-end hyphen (“disre-|pect”) is silently corrected by the draft, the verifier and the judge alike (*Surface Japan* p. 29); only the spot-read's tesseract comparison found it. “Tranquilty” on the same page was listed by no check (no “tranquility” in the collection to compare with).

- A book set with many turned n (“geueral”, “minntes”, “uot”: *Japan in Yezo*, about 20): a turned n shows the u's spur at the top right; a worn n does not. Look at doubtful ones on the full-resolution leaf (`prep_pages.py --full`).

- Misspellings in such a book (Tom, 2026-12-09, *A Hoosier in Honduras* v2): list the book's words found in no other published book (the collection as a dictionary, plus a grep for common misspellings), pair each with its usual form, count both in the book; a misspelling the book uses consistently (twice or more, the usual form never or rarely: “occured” 19×) is the author's and stays, every other one is `[[corr]]` once its print is confirmed on a crop. 214 occurrences, all as printed; about 20 were plain turned or wrong letters (“tnree”, “ccffins”) that v1's spot-read had missed.

- A plate’s lower caption line can lie in the binding, so that only the first line shows (*Doctor Syntax through London*, 2026-12-22: 17 of 18). Another copy of the edition supplies it (a Google copy’s PDF is small and shows the captions; `pdftoppm` renders its pages); failing that, the printed list of plates, as `[[supplied …]]`. The readers type such a half-hidden line as 〓.
- A book all in verse: check that a page’s `[[cont]]` matches the indent of its first line (a short script on the line starts found all 275 consistent in *Doctor Syntax*); preflight `verse-joins` lists every page.

## Trigger: broken type
- A letter that did not print at all (“W” for “We”, *The Lands of the Saracen*, 2026-12-30) is supplied by both readers without a mark: it wants a `[[corr]]` like a missing stop. Only the re-transcription check saw it.
- Plates worn so that comma tails and whole letters fail to print (Draper, 2026-12-25): both readers type the stop, and the judge never sees it. grep `[a-z]\. [a-z]` after the judge, and compare another printing of the same setting by its IA `_djvu.txt` (a script alignment found no omissions and settled the doubtful commas).
- Worn type (an 1892 printing from 1855 plates, *Views A-foot*, 2026-12-17): the draft read seven folios with a broken 7 as 1 (21 for 27), and preflight `folios` listed them; where the scan check has confirmed one offset for the whole text, set the folios by script and look at a few. Letters that did not print came out as 〓 (four: `[[corr]]`, below) and full stops that did not print as `missing-stop` items (ten: eight absent, `[[corr]]`; two faint).
- Letters that failed to print are a printer's error (`An [[corr ly|early]] start`); a letter hidden by a reader's ink blot is `[[supplied]]`, settled where possible by another copy's OCR text (no image download needed: `<id>_djvu.txt`) (*A Family Tour*, 2026-12-04).
- A ligature dropped out of the type (“twenty-|ve” for “twenty-five”, *Whittingham* p0143): every stage typed the fragment; only the rendered look saw it. grep `-ve\b`, ` ve `, `-nd\b` for fragments of fi, fl, ff.
- A printer who scattered stray accents over English words (“globé”, “thé”, *From Europe to Paraguay*, 1877: 56): the drafts copy some and drop most; tesseract misses them. A page-by-page pass for marks over x-height letters (connected components, then the JP2 at 5–8x) found half of them; a second copy of the edition settles whether a mark is printed or a speck.

- A torn lower corner (eight line ends lost, *A Collector’s Rambles* p. 202, 2026-12-02) passed a scan check told to look at every leaf's edges, and the draft typed the words whole with no 〓; `tess_compare.py`'s word items bunched on that one page showed it to the spot-read. A page with several word items is looked at whole; the letters came from another IA scan's `/page/nN.jpg`.
- A damaged corner or edge (*Around the World through Japan* p. 95): draft, verifier, judge and a spot-read all filled the lost words with plausible ones (“away” for *free*, “little” for *shade*); only the two letters typed 〓 showed it. Read such lines from another scan or edition of the same setting (IA OCR text is enough to find the page); otherwise `[[supplied]]`/`[[gap]]`.
- A comma whose tail did not print looks like a full stop; both readers and the judge took "refreshing. and" as printed
  (*Journal of a Residence* p0271); a full stop before a lower-case word is worth a crop (grep `[a-z]\. [a-z]`).
- A letter dropped out of the type leaves a gap at the line start (*Short Leave* p0214 " anguage"): mark it `[[corr]]`
  even inside a quotation of broken English; the gap is the evidence.
- A worn or broken letter (an *n* whose stroke has gone, so it looks like *r*) is read by judges as the letter it looks like (*Asia Minor* p0119 "rame"). Look for the same break elsewhere on the page before calling it a misprint; a broken letter is transcribed as the letter set, not marked `[[corr]]`.

- An opening quotation mark left out in print (a reply set as “guns, They’re dreaming, Sir,”): preflight `quote-balance` lists it; look on the scan and mark `[[corr They’re|“They’re]]` (*Letters from China & Japan*, 2 places).

## Trigger: accented names and foreign words (many diacritics)
- The judge sided with the verifier's small capitals at seven chapter openings printed as a drop capital and full capitals (*Motoring in the Balkans*, 2026-12-10); preflight `openings` listed them and the spot-read settled them. It also took ž for a printed ź and č for ć (Croatian names): every diacritic group on crops.
- Grave and acute read as circumflex: in *A Journey to Guatemala* (2026-12-08) the reader's draft typed “â Kempis”, “rêveille”, “Bogotâ” where the 1839 print has à, é, à; the checker pass had them right and the judge sided with the draft all three times; the same day “Khayyâm” for Khayyám in *Adventures beyond the Zambesi*. Every judge spot on an accent is read on a full-size crop (`prep_pages.py --full`), not the 1800 px page.
- A mark over a consonant or vowel is read by its shape on a crop, not by habit: in *Camping among Cannibals* (2026-12-05) the draft and the judge typed “Sağapolu” (breve) where the scan has a flat macron (ḡ, 17 times), and “faă” where it has a diaeresis; the session's own brief to the spot-reader (“the printing uses breves”) had passed the error on. Do not tell a checker what to expect.

- Preflight `accents` lists every word spelled with different accents (or with and without); send the groups to a
  subagent (reader model) with crops (one leaf of each rarer form): in *Land of the North Wind* 23 groups, 35 pages wrong. A wide circumflex printed over two
  letters ("oû") was read as an acute, grave or breve on one of them; the checker pass and the judge did not settle it.
- Not only foreign words: a speck or blot over a letter of an ordinary word was taken for an accent in four published
  books (“potatoës”, “Dŭrbar”, “gaïshas”); the `accents` list shows them beside the plain form. Read it for every book.

- A printer may set an unusual accented letter throughout (o with a ring, o̊, for ö in Swedish names: *A Summer Tour in Finland*, about 60 places): drafts and judges type ö, ô or õ by turns. Crop every member of the `accents` groups enlarged; type the letter as printed (combining U+030A) and say so in `notes_on_text`.

- The page images, and the Drive cache made from them, are grey. Plates printed in colour are cropped from the full-size leaves (`prep_pages.py --full`, which keeps colour), taken while the IA download is still there (*A Wanderer in London*, 2026-12-22).

## Trigger: drop capitals at chapter openings
- A chapter opening whose first word has two letters (“As”, “To”, “No”) is typed plain by every stage where the print sets a capital and a small capital (A<sc>s</sc>): *Travels of a Naturalist*, 2 of 22 (2026-12-07); preflight `openings` lists such openings since then.
- The drafts and the corrections pass type the capitals after a drop initial half as full capitals and half as small capitals, page by page (*A New Ride to Khiva*, 2026-11-29: 16 of 31 openings in small capitals, the print full capitals throughout): look at one opening on the scan and make them all alike by script after the judge.

- Pictorial initials: the draft marked 6 of 11 as `[[image:]]` and typed the rest as plain capitals (*A Girl in the Karpathians*, 2026-11-27); the crop subagent found the others by looking at every chapter opening. Ask it to every time.
- Pictures with the text wrapped round them: a rectangle takes in the wrapped lines; the crop subagent painted them out in paper grey before cropping (23 of 37 in *A Girl in the Karpathians*) and said where a few strokes were lost. Look at each such crop.

- Drafts type the capitals after a drop capital as small capitals (`T<sc>he</sc>`) on some chapters and as capitals
  on others; in both books so far the print had full capitals. Look at two openings on the scan and make all agree.

## Trigger: a printed contents with chapter summaries
- Preflight `contents` lists a printed summary with no matching `[[subtitle]]`: read each such item against the chapter opening, not as noise. *Highways and Homes of Japan* (2026-12-11): the draft had lost half of Ch. V’s synopsis (and left it without `[[subtitle]]`); the list showed it, the spot-read found it.
- A contents set in columns (numeral, title, leaders, page) was drafted with each numeral as a centred line of its own (*The Japs at Home*: 22 of the re-transcription check’s 23 errors). Look at the contents page file against the scan in the spot-read: one paragraph per printed entry.
- A chapter with two `[[subtitle]]` lines (a short place title and the summary): the contents entry takes the first; set the division's `toc_title` to the summary the printed contents gives (*Wanderings in a Wild Country*, ch. IV, 2026-11-29: caught by the rendered look).

- A chapter summary printed after an epigraph (heading, verse, then summary) is not taken as the chapter's `[[subtitle]]` by the compiler: give that chapter a `toc_title` from the printed contents (*Peters*, Chapter I, 2026-11-28).
- Headnotes set in small capitals: drafts type proper names inside `<sc>` in lower case (“british sportsmen”, “mr. burrows”), which the editions' contents then show in lower case; two spot-reads passed them. Compare the capitals of each headnote with the printed contents (*A Summer in Norway*, 2026-11-25: five names, found by the rendered look).
- `[[corr]]` inside a `[[subtitle]]` line is not rendered: the editions showed the markup (*A Land of Mosques*, “Amiranté”, preflight `stray-markup`). Leave a heading as printed, or fix the compiler with a test.
- Drafts type such contents page by page differently (again in *Japan As We Saw It* and *Around the World through Japan*, three layouts in eight pages; the prompt asks for one layout since the review after fifty books: check that it holds): `##` headings and `[[subtitle]]`s on some pages, tables on
  others; and `[[cont]]` lands mid-page after a heading. Make it plain lines as printed (`[[center]]` number and
  title, the topics as a paragraph ending in `<pref>`), drop "PAGE" heads and dot leaders [*South by West*, 2026-11-19].
- A page that starts flush left after a closed sentence is still a continuation (`joins` lists it): look at the indent.

- A head-piece printed above such a half-title goes after the half-title's `#` line, just above the chapter's: before it, it falls into the omitted division and the chapter opens without it (*A Summer in Prairie-Land*: caught by the rendered look).
- A half-title printed above Chapter I on the same leaf: two `#` divisions at one `at`; `n` counts from 1, so the chapter is `"n": 2`. Without it the chapter's `toc_title` went to the half-title, which became a part with every chapter under it (*From West Africa to Palestine*, caught by the rendered look).

- Chapters opened by a divisional leaf (number, title, summary) and then a page repeating number and title above an epigraph: the divisional leaf is the heading, the repeat is left out as a head-title (*A Sportswoman in India*, 2026-11-27); a drafted summary can come out as body text on one leaf (p0247): list the `[[subtitle]]` lines per leaf.
- Sections numbered by a roman numeral set into their first lines, titled only in the contents (*This Goodly Frame the Earth*, 2026-11-27): the draft typed the numerals four ways (`## I.`, `[[side: I.]]`, run-in “I.”, `[[center]]`); make them one form by script and check that each chapter's run has no gap. The printed section titles become `toc_entries` (`"editor": false`); where a chapter numeral “I.” stands just above section “I.”, point the entry at the first words of the paragraph, or it lands on the chapter heading.

- Chapters with no title but a long printed summary (*Around the World via Siberia*, 2026-12-03): `toc.subtitles: all` makes entries of 5–8 lines at 1280 px for the longest
  (the rendered look called the contents too long); kept as printed in v1. A later version may give short `toc_title`s of the editor's (places), said in `notes_on_text`.

- A book whose chapters print only long summaries may still have short chapter titles in its printed contents (*Two Years in Three Continents*, 2026-12-03: a log planned editor's titles before anyone read the contents page): give each chapter that title as `toc_title` (“Chapter N. Title”), by script from the contents table.

## Trigger: no printed contents, chapters without titles

- Numbered sections without titles made pages by `toc_entries`: anchor each entry on the numeral heading (`"starts": "IV"`), not on the first words of the text, or each numeral is left at the end of the page before (*Sunny Australia*, 2026-11-23: caught by the rendered look).

- Contents entries of the editor's: places and dates per chapter, proposed by a subagent (a cheaper model) reading the draft text
  (no scans), checked at each chapter opening, said in `notes_on_text` (*Autumn Tour in Western Persia*, 2026-11-20).

## Trigger: long quotations in smaller type (trial testimony, speeches, documents)
- Drafts may mark only the first and last pages of a quotation running over twenty (*History of Trade Unionism*, pp. 445–463): preflight is silent. Look at the line pitch of every page between a `<blockquote>` that does not close and the next one.
- Drafts wrap such quotations in `<blockquote>` page by page, so a quotation running over dozens of pages is set both ways and preflight `compile` shows “[[cont]] with nothing to continue” (*Anarchy and Anarchists*, 2026-12-26: about 600 paragraphs unmarked on 150 pages). Classify every paragraph by the baseline spacing of tesseract’s hOCR lines that hold its words (two sizes show as two clear peaks), leaving out lines of one word (specks, signature numbers gave false small type), and rewrap by script; look at a sample on the scan. A `[[cont]]` paragraph follows the class of the page before. A candidate for a tool.
- An `[[image:]]` line inside a `<blockquote>` shows as markup (preflight `stray-markup`): close the quotation round the picture.
- The checker model’s safeguards can refuse a page in the corrections pass (p0638 there). Do not retry: the draft stands, `tess_compare.py` is its second reading, and the log says so.

## Trigger: quotations set in the text type
- A list of short lines (a menu, a list of flats) typed inside `<blockquote>` as one paragraph a line renders with the first line flush and the rest indented: type it as `<verse>` (*A Year on the Irrawaddy*, 2026-11-28: caught by the rendered look). The same for such a list typed as plain paragraphs (an appendix's own contents, names printed in two columns): the editions justify and indent them (*Our Home in Cyprus*, 2026-11-29: caught by the rendered look; a candidate for a preflight list at the review).
- Speeches or letters printed full width in italic are italic paragraphs, not `<blockquote>`: the drafts wrap some pages' parts and not others (*Our Journey to Japan*, 2026-11-23: caught by the rendered look). Check the indent on the scan before keeping a blockquote.
- A life-and-letters book whose letters are printed full width in a smaller type, with narrative in the text type: the letters are plain paragraphs under `## To …` headings, not `<blockquote>`. The drafts wrapped the letters on 60 of 446 pages, so `[[cont]]` failed at 70 page joins (preflight `compile`). Unwrap all of them on the scan's evidence; keep a block only for chapter epigraphs (*Life and Letters of Bayard Taylor*, 2026-12-17).

- The spot-read itself can make the mistake: it wrapped a Spanish newspaper extract in body type at full width in `<blockquote>`, while reporting that it was printed full width (*Along the Andes*, 2026-11-29). Read its edits that add or remove a blockquote against the scan.
- Letters, reports and newspaper extracts printed in the text type with a little space round them: drafts make some of
  them `<blockquote>` and not others, and a `[[cont]]` at the top of the next page then has nothing to continue (compile
  warning). Look at the scan: same type and measure → plain paragraphs throughout (*Via Rhodesia*, 2026-11-20).

- Quotations in smaller type mixed with dialogue in the text type (yarns told in a smoking room, *Brown Men and Women* ch. II): drafts
  set about a fifth of them as `<blockquote>`. Line pitch tells the sizes apart where the eye cannot on a thumbnail: tesseract
  hOCR of every page (`OMP_THREAD_LIMIT=1`, 6 at a time: 300 pages in ~10 min), the y-step between lines (here 37 px text,
  30 px quotations, 24 px notes at 1800 px), each paragraph matched to its lines by word trigrams. Look at the pages it flags
  on the scan: a whole section set small for space (Reeves ch. X) is the author's text, not a quotation.

- A whole page of a smaller-type quotation (no line of body type on it) is typed as body text by draft and verifier alike: preflight's compile warning “[[cont]] with nothing to continue” on the next page is the sign; `tess_compare.py` lists such pages by line pitch (*Round about Armenia* 3 pages, *From Japan to Jerusalem* 2, 2026-11-26). It misses type only slightly smaller (*Islam Lands*: 42 px against 45, 34 lines a page against 32; five pages found by the spot-read measuring by hand): a candidate for a lines-per-page test at the next review.
- Plate numbers printed under photographs (roman numerals): drafts type them as folios, caption prefixes or lines of their own, inconsistently; strip them by script after the judge (*Yankee on the Yangtze*: 82 plate pages).
- A leaf of text bound inside a paragraph (an unnumbered insert, the Sacred Edict in *Yankee on the Yangtze*): the next page's `[[cont]]` joins the insert's last line. Move the insert's text after the end of the interrupted paragraph and say so in the log (caught by the rendered look).
- `move_pictures.py` moves a picture only where the text after it has `[[cont]]`: when the corrections pass put a cut mid-sentence without one, the paragraph stays split (*West India Pickles* p0056, p0151: one found by preflight `image-splits`, one only by the rendered look, the continuation beginning “they came”). After the tool, read the line after every caption that starts in lower case.
- Pictures set into the text column (halftones, wood engravings, sketches): the checker pass moves them to the exact line with `[[cont]]` after the caption, mid-sentence, and the judge agrees (*Vacation Days* 34, *Sunny Lands and Seas* 13, *Norway Nights* 4, *The Land of the Muskeg* 24); drafts sometimes leave them mid-paragraph too (*Muskeg* 7). Run `tools/move_pictures.py $W/pages` after `pages/` is made: it joins the halves and puts each picture after its paragraph (on *Muskeg* it gave the draft's pages exactly). Preflight `image-splits` misses a continuation that opens with a quotation mark (‘string,’ — *Muskeg* p0102, found by the rendered look; the tool handles it): a candidate for the check at the next review.

## Trigger: footnotes
- A margin note with a footnote number in it (“… and fyne,(4)”): `[[side:]]` cannot hold `[[fnref]]`, nor square brackets. Type the number plainly in the side note (brackets as ［ ］), put the `[[fnref]]` in the text beside it, and say so in `notes_on_text` (*Memorials of the Empire of Japon*, 2026-12-23).
- A book with a margin heading beside every page (“Book I. Chap. 1.”: *History of British India*) and book-specific
  prompts: the re-transcription reader, which does not get them, types the heading on most pages (30 of 33
  differences, 2026-12-23): confirm each `reread`. Wilson’s edition also misnumbers a few note marks; preflight
  `compile` names the division, and a per-page count of `[[fnref]]` against `[[fn]]` finds the page.
- Verse inside a footnote is typed as a `<verse>` block after the `[[fn]]` line and shows as body text; `<verse>` and `[[break]]` inside `<blockquote>` show as markup. Join verse into the note as `[[fn para]]` lines; close the blockquote round the others. Numbered notes to a note: `<sup>`, not `[[fnref]]` (*Echoes from Old Calcutta*, 2026-12-23: preflight `note-tail`, `stray-markup`, `compile`).
- Endnote numbers in the text (`<sup>N</sup>`): list them by script for a gap or a repeat. In *From Saranac to the Marquesas* (2026-11-30) the gap was a misread (37 typed 87), and one repeat was printed (88 twice): settle each on the scan.

- A chapter that ends on a page where the next one begins (two-column books, *Japan in Yezo*: 7 pages): its notes, typed at the page end, fall into the next chapter and nothing pairs. Put such a `[[fn]]` line just before the next chapter's `#` heading on that page (the compiler accepts it there).
- A table inside a footnote (a ship's log) ends the page as a body block, so the next page's `[[cont]]` has nothing to
  continue: set the table as one line of the note, entries separated by semicolons, and say so (*W.S.W.*, 2026-11-20).

- A note continued over the page arrives as a note with a new mark and no reference: make it `[[fn cont]]`.
- A long note that fills the foot of the next pages in small type (no rule above it) was set as `<blockquote>` by the verifier and kept by the judge (*A Journey from Merut* p0233, 2026-11-29; the draft had `[[fn cont]]`): a judge spot that turns `[[fn cont]]` into a blockquote is looked at on the scan.
- A signature under a note goes inside the note.
- A summary of 80 characters or less goes into the chapter's title (pager, breadcrumb, page title) while longer ones stay
  in `toc_title`, so titles differ in length; with `"toc": {"subtitles": "all"}` the compiler keeps every title short (since 2026-11-21).
- A sub-note referenced inside a footnote (“(a)” in the note, “(a) Dr. Holland’s MS. Journal” under it: *A Visit to Iceland*, three): the compiler links only marks in the text. Type the reference as `<sup>(a)</sup>` inside the note and the sub-note as `[[fn para]] <sup>(a)</sup> …` of the same note.
- Two marks in the text for one printed note: the second is `[[fnref * again]]` (the compiler warns "has no note" otherwise).


## Trigger: appendices, documents, quoted articles
- Text, notes and tables printed across facing pages (a spread read line by line over the gutter: *History of Trade Unionism*, Appendix VI): every stage reads it page by page and the result is nonsense that no check flags. The scan check names such spreads; put them in reading order by script, moving words between the two page files.
- Lettered notes or appendices under one `#` heading: the draft typed two of eleven as `#` (*The Southern World*, Notes F and G, 2026-12-03), which made them divisions of their own and hid the notes after them from the contents; preflight passed, the rendered look caught it. `grep '^# ' ` the back matter and compare with the printed contents; give each its `toc_entries` line.
- A table running over several pages with its column heads printed again at each page top: drop the repeated head row and start the next page's rows with `[[cont]]`, or the editions show one table per page with different widths (*Notes on Colombia*, departments, caught by the rendered look).

- A two-column table whose last cell runs on full width over the page (*Ti-ping Tien-kwoh* I, 2026-12-24): a `[[cont]]` row makes a new row in mid-sentence; move the run-over text into the cell on the first page.
- Each appendix as `## I. Title` in one Appendix division: `[[subtitle]]` after `##` renders as a plain paragraph.
- Drafts type running heads ("APPENDIX.") as `#` headings on every page: list all `#` lines and delete them.
- Ditto marks in tables: type them as printed (low „ or turned “) in their own cell or place; preflight `spacing` reads a
  “ ditto as a quotation mark (waive the page, after looking), „ passes (*Journal of a Residence*, 2026-11-20).
- Spot-read every table and verse page against the scan: a subagent (reader model) given the page files and images, reporting
  differences only, did 38 pages in ten minutes and found a printer's error and a wrong join the pipeline had passed.
- Wide tables with blank cells (no dash) among dashed ones: drafts shift whole columns up or down a row (*Embassy* p2658,
  21 columns). Sum each column against the printed total by script, and read the blanks and dashes on a rotated crop.
- Tables printed sideways (*Through Fanteeland*, 11 pages of route tables, 2026-11-29): make upright copies of those leaves in the scratchpad and give them to the draft, the corrections pass (`--images` that folder, `--pages` those leaves) and the judge (a folder of links to all leaves with the upright ones in their place); the drafts were then clean. Ditto marks came out as ” and ,, — set them as „ (preflight `spacing` lists the ” forms).
- Inscriptions in capitals without word spaces (Greek, *Across Persia*, 2026-11-27) overflow a 390 px screen: type them as `<verse>` (one printed line a line) and give the book `css_extra` `.book .verse .line { overflow-wrap: anywhere; }`; the rendered look measures `scrollWidth`.

- A glossary of pronunciations in dictionary marks (macron, breve, circumflex, primes; *A Flight for Life*, 35 pages): the draft and the corrections pass differed on breve against macron in 20 spots, and the judge took the macron by habit. A subagent (reader model) reading every mark on 3x crops of the full-resolution leaves changed about 120 marks in all directions (and 61 stress marks typed as ' or ’). Give such pages that pass every time; the 1800 px leaves are not enough.

## Trigger: quotations in another language

- Upright figures inside an italic quotation (a year in a Spanish inscription, *The Man Who Likes Mexico* p. 252, 2026-12-07) were typed inside the italics by every stage, the kind of error the first audit of published books found 18 times: the re-transcription check caught it. Look at the figures of every italic passage on the spot-read.

- Drafts close up the printed space after an elided Italian article ("l’ affare" → "l’affare") in some places and keep it
  in others (*Journey through the Caucasus*, 3 of about 20): a spot-read on the scan finds them; make them all as printed.

## Trigger: verse and quotations over page breaks
- Small numbers printed above single words (a Chinese poem matched word for word with its translation, *Travels in China*, 2026-12-25): drafts type them as number lines of their own, which read as verse. Type each as `<sup>N</sup>` before its word.
- Margin line numbers of a poem: a book prompt (the standard prompt plus a paragraph) had the draft type them `[[side: N]]`, every one on the right line (*Trivia*, 2026-12-22). The re-transcription reader, on the standard prompt, types them as text: confirm those spots `reread` by script after matching each number against the page’s side-notes.
- A spot-reader told to look at `after-block` items may add `[[cont]]` before every flush paragraph after verse, new sentences with a capital included (*A Nile Journal*, three of five, 2026-12-09): `[[cont]]` only where the sentence runs on; the editions set a paragraph after a block flush anyway.

- A stanza that ends at a page foot: drafts put `[[cont]]` on the next page's first stanza, so the editions run two stanzas together (*Twelve Years in Canterbury*): preflight `verse-joins` lists each such join with the stanza lengths; look at every item on the scan. Again in *Bohemia in London* (2026-12-21): 4 of 7 verse joins wrong, settled by the spot-read on crops.
- `[[cont]]` goes on the first line inside the second block, not before `<blockquote>`.
- A sentence that runs on after verse in the middle of a page (next line set flush): no draft marks it `[[cont]]` (*Travels in the Sandwich and Society Islands*, 2026-12-06: 8 such lines, all found by the spot-read). Give the spot-read every verse page and ask for the indent of the line after each block.
- Again in *Our Journey Around the World* (2026-12-06): 10 run-ons after verse, none marked by draft, corrections or judge. A candidate for preflight: list every paragraph after `</verse>` mid-page that starts in lower case or with a conjunction, for a look on the scan.
- A sentence that resumes after a set-off block at a page top must not get `[[cont]]`: it would be joined to
  the paragraph before the block.

## Trigger: index or in-book page references
- A long rule for a repeated name (“——— letters from”) comes out two dashes on some pages and three on others: compare the lengths on one sheet of crops and type them alike (*Life and Letters* II, audit of 2026-12-22: 9 entries).

- The long rule that stands for a repeated name in an index is one length through the book, but the pages get typed with two dashes here and three there (*Life and Letters of Bayard Taylor*, vol. 2: found by the first audit, 2026-12-22). Count the dash lengths over all the index pages after the judge and settle one from the scan.

- Drafts already tag some numbers: a blanket regex double-wraps them. Do not tag years.
- Set `[[page N]]` to the true number where the folio is misprinted, and say so in the log.

## Trigger: manuscript contraction signs printed in type (record editions)

- Decide the codepoint of every sign from a sample of pages before the draft and say so in a book-specific copy of
  `prompts/transcribe.md` and `verify.md` (*Dawn of British Trade*, 2026-12-23: marks over letters, marks through
  ascenders ƀ đ ħ ł, two crossed p sorts ꝑ and ꝓ that the sense does not tell apart). The checker changed almost
  nothing (28 spots in 355 pages): a subagent's sweep of the signs on crops did the second reading's work.
- Square brackets inside `[[side: …]]` do not parse: full-width ［ ］ were used. A candidate for the compiler and
  preflight (with a test): single brackets inside a side-note.
- The re-transcription check reads with the general prompt, so raised letters and signs come back typed other ways
  (258 of 265 differences); compare the `<sup>` runs of page and reading by script before confirming.

## Trigger: romanized words (Japanese, Chinese, Indian names and the like)

- Romanized words (Kioto, Ko-ya-san, jinrikisha, *saké*) are kept as printed; crop every judge spot and check spot
  on such a word (*saké* against *sakè*: the verifier had it right on the crop).
- A book that prints two marks for the long vowel (ō and a tilde-like õ, even in the same word): the draft made most õ
  into ō (*Land of the Tatami*: 8, and the check found a ninth). Send the `accents` groups and every õ/ō word to a
  subagent with enlarged crops.
- Preflight `misprints` lists “iu”: in a Japanese phrase it is a real word (*Gentle Japs* p. 117).
- Romanized compounds hyphenated in print (“Ara-mi-tama”) are closed up by every stage where the hyphen falls at a
  line end, and preflight `closed-compounds` lists only words in lower case (*Behind the Screens*, the
  re-transcription check, 2026-12-10): in the spot-read, look on the scan at every line-end join of a capitalized
  romanized word the book hyphenates elsewhere.

## Trigger: Chinese or Japanese script in the text

- Chinese printed right to left (proverbs at chapter heads, *A Yankee on the Yangtze*, 2026-11-22): stored in reading order. The draft reversed most, the verifier "corrected" some back, and the judge sided both ways: 6 of 24 were left in printed order. Have the spot-read check every line's characters and direction on enlarged crops (it also found 天 typed 大, and a printed 宗 for 崇 to mark `[[corr]]`); say the rule in `notes_on_text`.
- The renderers tag Han and kana runs with `lang` (zh, or ja with kana); the site and EPUB show them with the readers' system fonts (checked in Chromium, 2026-11-22).

## Trigger: Google scan (`…goog` identifiers)
- White patches over part of a text block (*History of the Mongols* I, 2026-12-23: three leaves; the scan check, told to look for masked corners, saw none). After the draft, look at every 〓 page whole; then search the leaves for runs of lines that stop short (a row-profile script found the two large ones). The missing text comes from another scan (`source.extra_leaves`).
- A handwritten owner's inscription (a couplet on the half-title versos of both volumes of *East by West*, 2026-11-28) was typed by the draft as printed verse and passed the corrections pass; the scan check had called it an inscription. Look at any text on a front-matter verso at full size: handwriting is left out (`[[blank]]`) and named in the log.

- Bitonal: halftones and many engravings come out blank. Good for supplying a missing leaf's text, not its picture
  (*Rambles* p. 114, 2026-11-20). Its page images are small (767 px wide): upscale to the working height.
- Masked corners: the scanner blanked the bottom-right corner of some leaves, losing the ends of the last lines (*Unprotected Females in Sicily*, 2026-11-26: 6 leaves; the scan check called the scan good; the draft’s 〓 showed it). Ask the scan check to look at the foot of every leaf, and after the draft have a subagent compare the damaged areas with the draft (the drafts may fill lost words silently).
- Often bilevel, with folded maps unopened and occasional pages with a hand over the text: the scan check
  must look at every sheet at a size where that would show.

## Trigger: output filter

- "Output blocked by content filtering policy" on a draft page: the refusal follows the page, not the model or
  the time (*South by West* 3 of 413; *Flying Leaves* 5 of 304, refused by the reader twice and by the checker). The
  pages are ordinary prose. `tools/ocr_fallback.py` is the route (workflow §2); the tools never retry.
- A session that set out to type such a page itself was ended by the same filter, and every later turn of
  that session failed at once (2026-11-19). Never do it, whoever asks; say why and use the fallback.
- *A Woman’s Trip to Alaska* (2026-11-20): 55 of 224 pages refused (a quarter of the book: ordinary prose about the
  journey, the Tlingit villages and the ship), the most so far; the fallback did all 55 at $0.07 a page and the audit of all
  55 found 273/275 planted errors. A book with many refusals is not a reason to stop: audit every fallback page.
- The corrections pass, the judge and the audit were not refused on those pages.
- *Our Ride through Asia Minor* (2026-11-20): 2 of 418 (p0347–p0348, ruins of Koniah, ordinary prose); the fallback and a 10/10 audit, no other trouble.
- These figures are for the claude backend. Another vendor's platform refused 340 of 366 pages of a 1909 book by a
  recitation filter (`improvement.md` §"Tried and set aside"): on a backend not yet used for a whole book, draft a few
  dozen pages first and look at the refusal count before running the rest.

## Trigger: OpenRouter

- Check every `log.jsonl` for `finish` other than `stop` (some models' filters truncate silently).
- Model names change monthly: read `/api/v1/models` first.

## Environment

- Set shell variables (`slug=…`) in their own command, not in an `a && b && cmd &` chain: the trailing `&` runs the whole chain in a subshell, the variables are lost, and `wip/$slug` became `wip/` (2026-11-22).
- Several tesseract processes at once (subagents' `crop_spot.py`, `ocr_fallback.py`, a bulk run) each take four threads
  and slowed one page to 15 minutes (2026-11-20): `OMP_THREAD_LIMIT=1` and at most four at a time. `crop_spot.py` and `tess_compare.py` set it themselves (2026-12-10, test `CropSpotThreads`); put it in every
  subagent brief that runs tesseract any other way: without it two spot-reads and the session's own crops stalled while three model runs went (2026-11-27).
- A subagent's reading of a single accent is a claim, not a check: the scan check said “chargè” was printed with a grave, and
  the session wrote it down as printed; a later spot-read found an acute (*Sheepshanks* p0141). Crop every `accents` group yourself or send it with crops.
- A subagent's page map can be one leaf off (*The Eastern Seas*: frontispiece, title and Chapter I each given one leaf late, so the frontispiece was not drafted): open the images of the frontispiece, title page and Chapter I yourself before setting the draft's `--pages`.
- A subagent's report of lost text is checked with `grep` on the page file before anything is re-run (*Land of the
  North Wind* p0317: "11 lines missing" were there; its view of the line was cut).

- A subagent that found its tesseract calls slow ran `pkill tesseract`, killing another subagent's crops (2026-12-14, Herbert and Taylor spot-reads at once); that one re-ran them. Put “never kill processes you did not start” in every brief that runs tesseract alongside another agent.
- Never `git stash` while a subagent is writing a file in the repo (Drive `setid`, a spot-read): the stash took four part ids and the subagent's later writes went to the reverted file; merged by hand (2026-12-03). Commit with `git add` instead.
- CI (`pages.yml` and `checks.yml`) installs only Pillow before the tests: a test that needs another package must add it to both (a test importing `crop_image` broke the deploy on 2026-11-19).
- `sleep` in a foreground command is blocked: run long commands in the background and do other work meanwhile.
- `publish.py` runs preflight again: `export EPUBCHECK_JAR=…` in the same command, or it fails on epubcheck.
- `tools/setup_env.sh` first (it switches apt to https mirrors: plain-http mirrors hang behind the session proxy). It
  takes a few minutes; preflight and the tests need only epubcheck and Pillow, so run it in the background. Headless model calls all go through `tools/llm.py` (on the claude backend: `claude -p` with only the Read tool).
- Drive: uploads from a session are refused above about 3 MB per call (tested 2026-11-19: 2.86 MB went
  through; 9.9 MB and 40 MB did not). Downloads by `curl` with the file id work for any size because the
  folder is shared by link. The connector lists a folder a few files at a time: follow `nextPageToken`.
- www.gutenberg.org answers 503 to scripts; use the catalogue file. The Wikisource API rate-limits.
- IA: one download at a time; a 126 MB page-image zip took 14 seconds.
- `ocr_model.py --workers 12` on the claude backend: 516 pages drafted in about 5 minutes, the corrections pass in under 3, no errors (2026-12-17); the default 6 was about half as fast.
- `prep_pages.py` on 270 leaves: about a minute on 4 cores; 52 MB at the default size (19 Drive parts).
