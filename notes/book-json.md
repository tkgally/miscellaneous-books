# book.json, source.json, log.md

## book.json (in `wip/<slug>/` then `books/<slug>/`)

```
{
 "id": "life-and-letters-of-bayard-taylor-1",   directory name: short title words (+ author surname where needed), lower case,
                                        hyphens; a volume of a multivolume work ends -1, -2 … (`selection.md` §Slugs)
 "version": 1,                          +1 for every published change
 "date": "2026-12-20",                  date of this version (also the EPUB's modification date)
 "title": "…", "subtitle": "…",         as on the title page, capitals reduced to title case
 "short_title": "…",                    for lists and breadcrumbs
 "authors": [{"name": "Marie Hansen-Taylor", "sort": "Hansen-Taylor, Marie", "born": 1829, "died": 1925}, …],
                                        an editor whose work is in the book: same keys + "role": "editor" (shown as "edited by")
 "place": "Boston", "publisher": "Houghton, Mifflin and Company", "year": 1885,
 "edition_statement": "First edition. Volume I",  what was transcribed (edition, printing, volume)
 "series": {"id": "life-and-letters-of-bayard-taylor", "volume": 1, "volumes": 2},
                                        only for a volume of a multivolume work (Tom, 2026-12-17: each volume a book of its
                                        own): id = the work's slug, shared by its volumes; the site links the volumes and
                                        shows "Volume 1 of 2" (preflight checks the three keys)
 "subjects": ["Biography", "Letters"],  REQUIRED (preflight): a few plain terms; reuse those other books have where they
                                        fit (the site's list by subject, `site.md`)
 "language": "…",                       optional: a book not in English (copied into the JSON; the renderers do not use it yet)
 "public_domain_note": "…",             only for a book published after 1930 (preflight requires it then): why it is in
                                        the public domain in the US, with Tom's confirmation and its date (`selection.md`)
 "summary": "…",                        60–150 words, style.md §Site text (a string or a list of paragraphs)
 "source": {"ia_identifier": "…", "contributor": "University of California Libraries",
            "hidden_leaves": [0, 321]}, from prep_pages.py's leaves.json: leaves IA's viewer does not show
            rarely, one volume split across two IA items adds "items": [{"ia_identifier": "…", "first_leaf": "p1000",
            "hidden_leaves": […], "label": "Part 1"}, …]: that item's IA leaf k is page file p1000+k (scan links,
            preflight leaves; the book page links and embeds every item, by its label). Not for the volumes of a
            work: each volume is a book of its own, with `series`. In a one-volume edition made from the page files of
            several books (`tools/compile_volumes.py`, which writes the items) an item without an identifier is a scan
            kept elsewhere: its page numbers link nowhere
 "source.scans": [{"name": "the LA84 Digital Library", "url": "https://…", "label": "pages 9–622"}],
                                        scans kept elsewhere than at the Archive: linked on the book's page, in the EPUB, and
                                        in the ODT after the Archive's item, if there is one. `label` (what part it gave) is
                                        optional. A book with no Archive item at all needs a waiver of preflight `meta`
                                        (match "source.ia_identifier missing"); its page numbers link nowhere
 "source.extra_leaves": {"p2029b": {"ia_identifier": "…", "n": 30, "what": "…"}},  a leaf missing from the scan,
                                        taken from another scan of the same edition (IA page nN): file p2029b sorts after p2029
                                        (a leaf from a copy that is not at the Archive has only "what": its page number links nowhere)
 "leaf_order": [["p0469", "p0470", "p0467", "p0468"]],  leaves bound out of order in the scanned copy, read in this order
 "omitted_from_reading": "The half-title, printed contents, index and advertisements are in the JSON only.",
 "notes_on_text": ["…"],                anything a reader of the text should know (errata slip applied, a damaged page …)
 "history": [{"version": 1, "date": "2026-12-20", "note": "First publication."}],
 "audit": {"method": "retranscription", "version": 1, "date": "…", "pages": 20, "words": 5100, "differences": 12, "errors": 1, "fixed": 1, "seed": "…"},
                                        the re-transcription check (quality_audit.py report --final; preflight: fixed = errors).
 "divisions": [ … ],                    exceptions to "each # heading is a chapter in the reading editions"
 "toc": {"subtitles": "all"},           contents entries with every chapter summary in full (default: only those of 80 characters or fewer)
 "toc_entries": [{"at": "p0043", "starts": "15th.—", "title": "15–30 June: London; Oxford and Windsor"}],
                                        entries inside a division: the block starting on page `at` whose plain text
                                        starts with `starts`; "editor": false for a title taken from the printed contents that is also printed as a heading in the text (the page shows no title of its own then: a title printed only in the contents keeps the default)
 "frontispiece": "p0010-1",               image moved from the front matter (before the title page) to the title page,
                                        after the text of its first leaf (or to the first reading division after it); a list when there are several
                                        (several on the title page come out last-listed first: list them in reverse)
 "stream_kind": "appendix",            the kind of the first division made from `[[stream]]` lines (page-markup.md)
 "editor_images": [{"file": "editor-p0019", "leaf": "p0019", "alt": "…", "caption": "…"}],
                                        pictures of the editor's, not the book's (a page shown as printed, with the border
                                        the text leaves out; Tom, 2026-11-22): `images/<file>.jpg`; kept apart
                                        from the divisions in the JSON; shown before the narrative (body_start), outside the
                                        book's text; the caption says "(Picture added for this edition.)"
 "ornaments": ["p0021-1", "p0039-1"],   decorative head-pieces and tail-pieces (the [[image:]] ids): cropped like any
                                        picture (`images/pNNNN-k.jpg`), shown small in the editions; a head-piece
                                        printed above a `#` heading on the same page opens that division (Tom, 2026-11-20)
 "keep_hyphens": ["p0034"],             pages whose join with the previous page keeps the hyphen
 "waivers": [{"check": "…", "match": "…", "why": "…"}],
 "css_extra": ""                        rarely
}
```
`divisions` entries: `{"at": "p0013", "kind": "contents"}`; optional `title`, `toc_title` (the contents entry, when
it should differ from the title), `reading` (true/false), `n` (the n-th division starting on that page), `split`
(true/false: whether the reading editions give each of the division's `toc_entries` a page of its own; default: when
the division has two or more entries and over 50,000 characters, `compile_book.SPLIT_CHARS`). Kinds: front, titlepage, dedication, preface, contents, illustrations,
introduction, part, chapter, appendix, notes, glossary, index, errata, advertisements, back. Left out of the
reading editions by default: front, contents, illustrations, index, errata, advertisements, back. **Every book has a
`titlepage` entry** (the title page and its verso; title "Title Page"): it is the first page of the editions, and any
division before it is left out whatever its `reading` says (preflight `title-page`). A `#` heading that is not a chapter
(an editor's Introduction, a Preface typed as `#`) needs its kind here, because **the picture on the book's page links to
the first division of kind `chapter`** (`"body_start": "p0041"` at the top level names another page of the editions by
its first leaf, if ever needed).
A `#` division with headings only (and a `[[subtitle]]`) becomes a `part` and the chapters after it nest under it.
How the contents are decided for a book: `workflow.md` stage 4 "Contents".

## source.json

`{"ia_identifier", "drive_folder_id", "prep": {"height": 1800, "quality": 72}, "parts": [{"name", "sha256",
"bytes", "files", "drive_id"}]}` — written by `tools/drive_cache.py`; `ia_identifier` and `drive_folder_id` by hand.

## log.md template

```
# <Title> — <Author> (<year>)

IA: <identifier> (<contributor>; <n> leaves). Other scans looked at: …
Request: <id> (<Tom's words, short>). Edition: … (why this one; any question to Tom and his answer)

## Status
Stage reached: …            Next step (exact command): …           Half-finished: …
Drive cache: folder <id>, all parts uploaded / not uploaded (no connector)      Context used: …

## Page map
p0000 colour card · p0001 cover · p0005 title · p0009–p0012 contents · p0013 = printed 1 (offset 12) · …
Plates: p0004 (frontispiece), … Scan check: all sheets looked at <date>; full size: p…, p…; problems: none / …

## Decisions
- … (mark "assumed" what Tom has not confirmed)

## Runs
| Stage | Date | Model (role, backend:model) | Pages | Cost $ | Notes |

## Versions
| Version | Date | Preflight stamp | Audit | Notes |

## Known issues
```
