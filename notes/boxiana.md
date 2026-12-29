# *Boxiana*: the volumes, the scans, and the plan (request r005)

Written 2026-12-29. Tom’s words are in `data/queue.json` (r004, r005) and `preferences.md`.

## What *Boxiana* is

Six different volumes, by two authors (J. C. Reid, *Bucks and Bruisers*, 1971, bibliography, in Tom’s Drive folder;
D. Snowdon, *Writing the Prizefight*, gives the same list; both checked against the scans below):

| Volume | First published | Author | On this site |
|---|---|---|---|
| I | G. Smeeton, title page 1812, finished 1813; reissued by Sherwood from 1818 | Pierce Egan (“One of the Fancy”) | `boxiana-egan-1` (1812 text); `boxiana-egan-1-revised` (text revised to October 1821) |
| II | Sherwood, 1818 | Egan | `boxiana-egan-2` (1824 reissue) |
| III | Sherwood, 1821 | Egan | `boxiana-egan-3` |
| IV | Sherwood, 1824 (part I, 1823) | John Badcock (“Jon Bee”), for the publisher, after the break with Egan | **no scan in hand** |
| New Series, I | G. Virtue, 1828 (signed “Vol. IV”) | Egan | `boxiana-egan-4` |
| New Series, II | G. Virtue, 1829 (bound as “vol. V” in sets) | Egan | **no scan in hand** |

- The dispute: in July 1823 the Court of Chancery let Egan go on if his title said “New Series”. Sets “in five volumes” are
  I–III and the New Series, without Badcock’s volume.
- Reid says that Badcock revised Sherwood’s reissues of I–III from 1824 on, so that Egan’s own text is only in earlier ones.
  Nothing found online confirms or denies it.
- The volumes overlap in subject: the same fighter is taken up again in later volumes, and Badcock’s IV and the New Series
  both report fights of 1821–1823.

## The scans compared (2026-12-29)

LA84 = LA84 Digital Library, collection p17103coll21; PDFs in Drive folder `15cTuyPIPsmaLlzophhXub7b_NYkB1SB9`. The connector
refuses files over 10 MB; the folder is shared by link, so
`curl -L "https://drive.usercontent.google.com/download?id=<file id>&export=download&confirm=t"` works. File ids: vol. 1
`1GrXignHu_-Z2a4T5Plf4kEoh0Dm-nVxO`, 2 `1-yb7RyVyEdmFsScO1FvfvD2fu7m_rlTi`, 3 `1Q4al-n0qovWp1wwOieYS8bE-UzCH90uK`, 4
`1Mt34HAHxQ9rV9s9_liTsvpWgkoylLvoA`. Page images: `pdftoppm -gray -jpeg -scale-to 1800`. Every volume’s embedded OCR was
aligned word by word with our text or the Archive’s OCR.

- **I: a different edition.** Title page 1812, but the text is a revised one: about 2,000 places reworded, cut, or added to
  (about 3% of the words), dates to October 1821 (“now living, October, 1821”), a printed contents list, an index of 14
  pages in place of 2, plates of 1821. Complete, pp. 1–497, but without the dedication its contents list names.
- **II: the same text**, small differences of printing only. LA84 lacks the front matter.
- **III: the same text**; LA84 ends at p. 576 (“End of Vol. III”) without the appendix and index. It shows the line ends of
  p. 272 that our copy’s binding hides.
- **New Series I: the same text, pp. 9–622**, with pp. 214–215 and all the line ends the Archive copy lacks. LA84 has no
  front matter and ends with an earlier, shorter index (pp. 623–632); the Archive copy has the title, the dedication, the
  appendix (pp. 623–664), and a longer index (pp. 665–676). **In neither:** the pages after p. vi of the preliminaries
  (the index cites pp. vii, x, and xv).

## Plan

One pull request each, in this order. A session that begins one finishes it or leaves it at a checkpoint as usual
(`RESUME.md`). The queue rows are at the head of the queue, so the scheduled routine takes them.

1. Tools: scans kept outside the Archive (`source.scans`), labels for volumes (`series.label`).
2. `boxiana-egan-4` (New Series I) from both scans. **Done, published 2026-12-29.**
3. `boxiana-egan-1-revised` from LA84. **Done, published 2026-12-29.**
4. New versions of `boxiana-egan-1` (notes, label), `-2`, and `-3` (p. 272; errors the comparison finds).
5. `boxiana`: the single-volume reading edition, compiled from the published page files, not transcribed again. Text of
   vol. I: the revised one (Egan’s last). Decisions below.
6. When Tom supplies Badcock’s IV or New Series II: each a book of its own, then a new version of `boxiana` with it.

## The single-volume edition: decisions

- “For reading, not scholarship”: one version of anything that has several. An editorial note at the beginning, brief, in
  plain language, saying that Claude wrote it.
- **Made by `tools/compile_volumes.py wip/boxiana`** from the volumes' own page files (nothing is transcribed again): the spec is
  `wip/boxiana/compile.json`, the hand-written first pages are in `wip/boxiana/own/`. Run again after any change to a volume, and
  when a missing volume arrives. Tried on 2026-12-29 with the three published volumes: every preflight check of the text passed.
- **Order and choice:** a part for each volume, in the order of publication: I in the revised text (Egan's last), II, III, New
  Series I; Badcock's IV and New Series II take their places (offsets 4000 and 6000) when we have them. Left out: the volumes'
  title pages, printed contents and indexes. Kept: dedications, plates, appendices, songs.
- **Nothing needs to be cut as a duplicate** beyond the first volume's two texts. All 12-word runs that come twice in the four
  volumes were listed (2026-12-29; 714,000 words): no essay or fight report is given twice. What comes twice is short and has its
  place in both: a few songs in the text and again among the “chaunts” (II pp. 88/568, 222/563; III pp. 156/609, 171/606), a letter
  of Reynolds's in New Series I, a verse quoted in two volumes. A boxer has a chapter in several volumes, but each is a new account,
  carrying on from the last: all are kept, and the note says so.
- **Page numbers** are the volumes' own with the volume before them (`II.187`; New Series I: `NS1.187`), so that a reference in
  the text leads to the page of its own volume.
- Pictures at 800 pixels, so that the EPUB stays small.
- Preflight will want: `source.json`, `audit`, a cover (`images/cover.jpg`, kept by the tool), and waivers for `meta` “source.ia_identifier
  missing” (several scans) and `leaves` (the title pages and contents left out). The re-transcription check: the
  volumes' page images, linked under this book's leaf names (leaf + offset), in one directory for `quality_audit.py`.
