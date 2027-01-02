"""Regression tests for the tools. A few seconds, no model calls, no network. Invented text only.

Run: tools/run_tests.sh        Rules (CLAUDE.md): run before trusting the tools in a session and after any
edit under tools/; every tool bug fixed gets a test here in the same commit; a test is never loosened to
get a book published.
"""
import copy, json, os, re, shutil, subprocess, sys, tempfile, unittest, zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MB_BACKEND", "claude")   # the tests that mock model calls mock the claude command line (CI has none)
sys.path.insert(0, os.path.join(REPO, "tools"))
import text_widths  # noqa: E402
import build_site, carousel, compile_book, compile_volumes, releases, ledger, running_quotes, corrections, crop_image, drive_cache, inline, judge, normalize, preflight, repeated_passages, render_epub, render_odt, review, session_meter  # noqa: E402
import render_html as rh  # noqa: E402
import guard  # noqa: E402

SAMPLE = os.path.join(REPO, "tests", "sample")
CFG = {"id": "t", "version": 1, "date": "2026-01-01", "title": "T", "authors": [{"name": "A", "sort": "A"}]}


def comp(pages, **cfg):
    c = dict(CFG, **cfg)
    return compile_book.compile_pages(c, [(f"p{i:04d}", t) for i, t in enumerate(pages, 1)])


def texts(book):
    return [s for d in book["divisions"] for b in d["blocks"] for s in rh.strings(b)]


class NoteOverChapterPage(unittest.TestCase):
    """A note carried on to the next chapter's first page must not take that page's anchor: the links to the page
    point at the chapter (*History of British India* vol. I, 2026-12-23). Invented text."""

    def test_anchor_in_the_text(self):
        book, _ = comp(["[[page 1]]\n\n# Chapter I.\n\nAlpha.[[fnref 1]] See p. <pref>2</pref>.\n\n[[fn 1]] A long note that",
                     "[[page 2]]\n\n# Chapter II.\n\nBeta.\n\n[[fn cont]] runs on."])
        for ext, flavor in ((".html", "web"), (".xhtml", "epub")):
            names = rh.file_names(book, ext)
            ctx = rh.Ctx(book, flavor, names)
            pages = {names[d["id"]]: ctx.blocks(d) for d in rh.reading_divisions(book)}
            holds = [f for f, s in pages.items() if 'id="pg-2"' in s]
            self.assertEqual(holds, [ctx.targets["2"].split("#")[0]], flavor)


class Quotes(unittest.TestCase):
    def test_curly(self):
        self.assertEqual(inline.smart_quotes('"Yes," he said, \'tis so; don\'t.'), "“Yes,” he said, ’tis so; don’t.")
        self.assertEqual(inline.smart_quotes("called 'a little damp.'"), "called ‘a little damp.’")
        self.assertEqual(inline.smart_quotes("<i>Paul</i>'s"), "<i>Paul</i>’s")

    def test_more_elisions(self):
        # a straight apostrophe before 'fraid, 'stead, 'cello is an elision, not an opening quote (Dance, 2026-12-12)
        self.assertEqual(inline.smart_quotes("but I 'fraid you; 'Stead of that; viola, and 'cello."),
                         "but I ’fraid you; ’Stead of that; viola, and ’cello.")
        self.assertEqual(inline.smart_quotes("he said 'frail things' and 'steady.'"), "he said ‘frail things’ and ‘steady.’")

    def test_markup_untouched(self):
        self.assertEqual(inline.smart_quotes('[[fnref *]] "a"'), "[[fnref *]] “a”")


class Inline(unittest.TestCase):
    def test_convert(self):
        w = []
        s = inline.convert('A & B <i>c</i> [[corr teh|the]] p. <pref>34</pref>[[fnref *]]', w.append)
        self.assertEqual(s, 'A &amp; B <i>c</i> <corr orig="teh">the</corr> p. <pageref n="34">34</pageref><noteref mark="*"/>')
        self.assertEqual(w, [])

    def test_unbalanced_stripped(self):
        w = []
        self.assertEqual(inline.convert("a <i>b", w.append), "a b")
        self.assertEqual(len(w), 1)

    def test_plain(self):
        s = 'x <corr orig="teh">the</corr> <pb n="2" leaf="p0002"/>y<noteref to="d1-n1">*</noteref>'
        self.assertEqual(inline.plain(s), "x the y")
        self.assertEqual(inline.plain(s, corrected=False), "x teh y")


class Compile(unittest.TestCase):
    def test_join_and_hyphen(self):
        book, w = comp(["[[page 1]]\n# ONE\n\nThe road was with-", "[[page 2]]\n[[cont]]out end, and long", "[[page 3]]\n[[cont]]as well."])
        t = texts(book)
        self.assertEqual(t[1], 'The road was with<pb n="2" leaf="p0002"/>out end, and long <pb n="3" leaf="p0003"/>as well.')
        self.assertEqual(len([x for x in w if x.startswith("hyphen join")]), 1)

    def test_keep_hyphen(self):
        book, w = comp(["[[page 1]]\n# ONE\n\nat the water-", "[[page 2]]\n[[cont]]side."], keep_hyphens=["p0002"])
        self.assertIn('water-<pb n="2" leaf="p0002"/>side.', texts(book)[1])
        self.assertEqual(w, [])

    def test_dash_join_has_no_space(self):
        book, _ = comp(["[[page 1]]\n# ONE\n\nHe stopped—", "[[page 2]]\n[[cont]]then went on."])
        self.assertIn('stopped—<pb n="2" leaf="p0002"/>then', texts(book)[1])

    def test_cont_skips_notes_and_images(self):
        book, w = comp(["[[page 1]]\n# ONE\n\nIt began[[fnref *]] and\n\n[[fn *]] A note.", "[[page ?]]\n[[image: a map]]",
                        "[[page 3]]\n[[cont]]went on."])
        self.assertIn("and <pb", texts(book)[1])
        self.assertTrue(texts(book)[1].endswith("went on."))
        self.assertEqual(w, [])

    def test_notes_pair_by_occurrence(self):
        book, w = comp(["[[page 1]]\n# ONE\n\nA[[fnref *]] b.\n\n[[fn *]] First.", "[[page 2]]\nC[[fnref *]] d.\n\n[[fn *]] Second."])
        d = book["divisions"][0]
        self.assertEqual([n["id"] for n in d["notes"]], ["d001-n1", "d001-n2"])
        self.assertIn('to="d001-n1"', texts(book)[1])
        self.assertIn('to="d001-n2"', texts(book)[2])
        self.assertEqual(w, [])

    def test_note_referenced_twice(self):
        # [[fnref * again]]: a second printed reference to the note already referenced with that mark
        book, w = comp(["[[page 1]]\n# ONE\n\nA[[fnref *]] b[[fnref * again]] c.\n\n[[fn *]] One note."])
        self.assertEqual(w, [])
        d = book["divisions"][0]
        self.assertEqual(len(d["notes"]), 1)
        t = texts(book)[1]
        self.assertEqual(t.count('to="d001-n1"'), 2)
        html = rh.Ctx(book, "web", {d["id"]: "d001.html" for d in book["divisions"]}).inline(t)
        self.assertEqual(html.count('id="r-d001-n1"'), 1)      # ids stay unique
        self.assertEqual(html.count('href="#d001-n1"'), 2)
        self.assertEqual(html.count('aria-label="Note 1"'), 2)  # a screen reader says "Note 1", not "star"
        o = render_odt.Odt(book, None)
        o.notes = {n["id"]: n for n in d["notes"]}
        x = o.inline(t)
        self.assertEqual(x.count("<text:note "), 1)  # the note is placed once
        self.assertEqual(x.count('text:ref-name="d001-n1">*</text:note-ref>'), 1)

    def test_arabic_script_tagged(self):
        """Arabic script in the text is tagged with lang and dir (review 2026-11-21). Invented text."""
        h = rh.tag_scripts("he wrote بسم الله, then left")
        self.assertEqual(h, 'he wrote <span lang="ar" dir="rtl">بسم الله</span>, then left')
        self.assertEqual(rh.tag_scripts("Kairwan, 1894"), "Kairwan, 1894")

    def test_han_script_tagged(self):
        """Chinese characters get lang="zh", a run with kana lang="ja", no dir (A Yankee on the Yangtze, 2026-11-22).
        Invented text."""
        h = rh.tag_scripts("天下無難事 there is, said he")
        self.assertEqual(h, '<span lang="zh">天下無難事</span> there is, said he')
        self.assertEqual(rh.tag_scripts("the sign 東京 ふじ"), 'the sign <span lang="ja">東京 ふじ</span>')
        self.assertEqual(rh.tag_scripts("Tokio (no script)"), "Tokio (no script)")

    def test_editor_role(self):
        b = {"authors": [{"name": "A. Writer"}, {"name": "E. Ditor", "role": "editor"}]}
        self.assertEqual(rh.authors_text(b), "A. Writer; edited by E. Ditor")
        self.assertEqual(rh.authors_text({"authors": []}), "Anonymous")
        # editors only: a compilation of letters (Life and Letters of Bayard Taylor, 2026-12-17)
        b = {"authors": [{"name": "M. One", "role": "editor"}, {"name": "H. Two", "role": "editor"}]}
        self.assertEqual(rh.authors_text(b), "Edited by M. One and H. Two")
        # the EPUB names the editors as dc:creator (Apple Books showed "Unknown Author", 2026-12-17)
        import render_epub
        opf = render_epub.epub_creators(b["authors"])
        self.assertIn('<dc:creator id="au1">M. One</dc:creator>', opf)
        self.assertIn('<meta refines="#au2" property="role" scheme="marc:relators">edt</meta>', opf)
        self.assertNotIn("dc:contributor", opf)
        mixed = render_epub.epub_creators([{"name": "A. Writer"}, {"name": "E. Ditor", "role": "editor"}])
        self.assertIn('<dc:creator id="au1">A. Writer</dc:creator>', mixed)
        self.assertIn('<dc:contributor id="au2">E. Ditor</dc:contributor>', mixed)

    def test_volume_in_title(self):
        b = {"title": "Life", "series": {"id": "life", "volume": 2, "volumes": 2, "title": "Life"}}
        self.assertEqual(rh.full_title(b), "Life, Volume 2")
        self.assertEqual(rh.full_title({"title": "Life"}), "Life")
        import render_epub
        self.assertIn('property="group-position">2<', render_epub.epub_series(b))
        self.assertEqual(render_epub.epub_series({"title": "Life"}), "")

    def test_frontispiece(self):
        pages = ["[[page ?]]\n[[image: a portrait]]", "[[page ?]]\nTITLE", "[[page 1]]\n# ONE\n\nText."]
        book, w = comp(pages, frontispiece="p0001-1")
        self.assertEqual(w, [])
        one = [d for d in book["divisions"] if d["reading"]][0]
        self.assertEqual((one["blocks"][0]["type"], one["blocks"][0]["src"]), ("image", "images/p0001-1.jpg"))
        self.assertFalse(any(b["type"] == "image" for d in book["divisions"] if not d["reading"] for b in d["blocks"]))
        _, w = comp(pages, frontispiece="p0009-1")
        self.assertTrue(any("frontispiece" in x for x in w))

    def test_frontispiece_of_each_volume(self):
        """Two volumes, each with its frontispiece in its front matter (Staunton's Embassy, 2026-11-20): each goes to
        the first reading division after it, not both to the first of the book."""
        pages = ["[[page ?]]\n[[image: portrait one]]", "[[page 1]]\n# ONE\n\nText.",
                 "[[page ?]]\n[[image: portrait two]]", "[[page ?]]\nTITLE TWO", "[[page 1]]\n# TWO\n\nMore."]
        divs = [{"at": "p0003", "kind": "front"}]
        book, w = comp(pages, frontispiece=["p0001-1", "p0003-1"], divisions=divs)
        self.assertEqual(w, [])
        one, two = [d for d in book["divisions"] if d["reading"]]
        self.assertEqual(one["blocks"][0]["src"], "images/p0001-1.jpg")
        self.assertEqual(two["blocks"][0]["src"], "images/p0003-1.jpg")
        self.assertFalse(any(b["type"] == "image" for d in book["divisions"] if not d["reading"] for b in d["blocks"]))

    def test_note_problems_reported(self):
        _, w = comp(["[[page 1]]\n# ONE\n\nA[[fnref *]] b.\n\n[[fn †]] Orphan."])
        self.assertEqual(len(w), 2)

    def test_note_continued(self):
        book, _ = comp(["[[page 1]]\n# ONE\n\nA[[fnref *]] b.\n\n[[fn *]] It runs", "[[page 2]]\nC.\n\n[[fn cont]] over."])
        self.assertEqual(inline.plain(book["divisions"][0]["notes"][0]["text"]), "It runs over.")

    def test_divisions(self):
        book, w = comp(["[[page ?]]\nTITLE", "[[page ?]]\nCONTENTS\n\nOne, 1", "[[page 1]]\n# PART I.", "[[page 2]]\n# CHAPTER I.\n\n[[subtitle]] The Start\n\nText.",
                        "[[page 3]]\n# INDEX\n\nA, 1"],
                       divisions=[{"at": "p0002", "kind": "contents"}, {"at": "p0005", "kind": "index"}])
        got = [(d["kind"], d["reading"], d["title"]) for d in book["divisions"]]
        self.assertEqual(got, [("front", False, "Front matter"), ("contents", False, "Contents"), ("part", True, "PART I"),
                               ("chapter", True, "CHAPTER I. The Start"), ("index", False, "INDEX")])
        self.assertEqual(w, [])
        self.assertEqual([d["title"] for d, kids in rh.nav_tree(book)], ["PART I"])

    def test_unused_division_override_reported(self):
        _, w = comp(["[[page 1]]\n# ONE\n\nText."], divisions=[{"at": "p0009", "kind": "index"}])
        self.assertEqual(len(w), 1)

    def test_verse_and_quote_continue(self):
        book, _ = comp(["[[page 1]]\n# ONE\n\n<verse>\nLine one,\nLine two;\n\nLine three,\n</verse>", "[[page 2]]\n<verse>\n[[cont]]Line four.\n</verse>\n\n<blockquote>\nA letter that runs\n</blockquote>",
                        "[[page 3]]\n<blockquote>\n[[cont]]over the page.\n[[right]]J. D.\n</blockquote>"])
        b = book["divisions"][0]["blocks"]
        self.assertEqual(b[1]["stanzas"], [["Line one,", "Line two;"], ["Line three,", '<pb n="2" leaf="p0002"/>Line four.']])
        self.assertEqual(b[2]["paragraphs"], [{"text": 'A letter that runs <pb n="3" leaf="p0003"/>over the page.'}, {"text": "J. D.", "align": "right"}])

    def test_plate_between_verse_pages_follows_its_stanza(self):
        pages = ["[[page 1]]\n# ONE\n\n<verse>\nA first line,\n</verse>", "[[page ?]]\n\n[[image: a plate]]",
                 "[[page 2]]\n<verse>\n[[cont]]that ends here.\n\nA second stanza\n</verse>", "[[page 3]]\n<verse>\n[[cont]]goes on.\n</verse>"]
        book, w = comp(pages)
        b = [x for x in book["divisions"][0]["blocks"] if x["type"] != "heading"]
        self.assertEqual([x["type"] for x in b], ["verse", "image", "verse"])
        self.assertEqual(b[0]["stanzas"], [["A first line,", '<pb n="2" leaf="p0003"/>that ends here.']])
        self.assertEqual(b[2]["stanzas"], [["A second stanza", '<pb n="3" leaf="p0004"/>goes on.']])
        self.assertEqual(w, [])

    def test_corrections_listed_with_leaf(self):
        book, _ = comp(["[[page 1]]\n# ONE\n\nA long", "[[page 2]]\n[[cont]]line with [[corr teh|the]] error."])
        self.assertEqual(book["corrections"], [{"leaf": "p0002", "division": "d001", "printed": "teh", "corrected": "the"}])

    def test_caption_and_table(self):
        book, w = comp(["[[page 1]]\n# ONE\n\n[[image: a cart]]\n[[caption]] THE CART.\n\n| a | b |\n| c | d |"], )
        b = book["divisions"][0]["blocks"]
        self.assertEqual(b[1]["caption"], "THE CART.")
        self.assertEqual(b[2]["rows"], [["a", "b"], ["c", "d"]])


class CompileVolumes(unittest.TestCase):
    """compile_volumes.py: one book from the page files of several published volumes (*Boxiana*, 2026-12-29)."""

    def setUp(self):
        self.repo = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.repo)
        for vol, ia in (("v1", None), ("v2", "scan-two")):
            self.write(f"books/{vol}/pages/p0001.txt", "[[page ?]]\n\n[[image: A man]]\n[[caption]] A Man\n")
            self.write(f"books/{vol}/pages/p0002.txt", "[[page ?]]\n\n[[center]] TITLE\n")
            self.write(f"books/{vol}/pages/p0003.txt", f"[[page 1]]\n\n# First of {vol}\n\nSee page <pref>2</pref>, and so-\n")
            self.write(f"books/{vol}/pages/p0004.txt", "[[page 2]]\n\n[[cont]] called <pref to=\"1\">above</pref>.\n\n# Second\n\nText.\n")
            self.write(f"books/{vol}/pages/p0005.txt", "[[page 3]]\n\n# Index\n")
            from PIL import Image
            os.makedirs(os.path.join(self.repo, f"books/{vol}/images"))
            Image.new("L", (100, 50)).save(os.path.join(self.repo, f"books/{vol}/images/p0001-1.jpg"))
            self.write(f"books/{vol}/book.json", json.dumps({
                "source": {"ia_identifier": ia} if ia else {}, "keep_hyphens": ["p0003"],
                "divisions": [{"at": "p0001", "kind": "front"}, {"at": "p0005", "kind": "index"},
                              {"at": "p0003", "kind": "chapter", "title": "First"}, {"at": "p0004", "kind": "chapter", "title": "Second"}]}))
        part = {"leaves": "p0001-p0004", "drop": ["p0002"], "divisions": {"p0001": None, "p0004": {"title": "Changed"}}}
        self.out = os.path.join(self.repo, "wip", "all")
        self.write("wip/all/own/p0001.txt", "[[page ?]]\n\n# Note\n\nA note.\n")
        self.write("wip/all/book.json", json.dumps({"id": "all", "version": 1, "date": "2026-12-29", "title": "All", "authors": [], "divisions": [{"at": "p0001", "kind": "preface"}]}))
        self.write("wip/all/compile.json", json.dumps({"image_max": 40, "parts": [
            dict(part, book="v1", offset=1000, pages="I", title="Volume I", subtitle="First published in 1812"),
            dict(part, book="v2", offset=2000, pages="II", title="Volume II")]}))
        self.write("wip/all/pages/p7777.txt", "left from an earlier run")

    def write(self, path, text):
        path = os.path.join(self.repo, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_pages_divisions_and_pictures_are_renumbered(self):
        for _ in range(2):                                   # a second run gives the same book
            self.assertEqual(compile_volumes.build(self.out, self.repo), {"v1": 3, "v2": 3})
            self.assertEqual(sorted(os.listdir(os.path.join(self.out, "pages"))),
                             [f"p{n}.txt" for n in ("0001", "1000", "1001", "1003", "1004", "2000", "2001", "2003", "2004")])
            cfg = json.loads(compile_volumes.read(os.path.join(self.out, "book.json")))
            self.assertEqual([(d["at"], d["kind"], d.get("title")) for d in cfg["divisions"]],
                             [("p0001", "preface", None), ("p1000", "part", "Volume I"), ("p1003", "chapter", "First"), ("p1004", "chapter", "Changed"),
                              ("p2000", "part", "Volume II"), ("p2003", "chapter", "First"), ("p2004", "chapter", "Changed")])
            self.assertEqual(cfg["keep_hyphens"], ["p1003", "p2003"])
        from PIL import Image
        with Image.open(os.path.join(self.out, "images", "p2001-1.jpg")) as im:
            self.assertEqual(im.size, (40, 20))

    def test_a_page_number_leads_to_the_page_of_its_own_volume(self):
        compile_volumes.build(self.out, self.repo)
        cfg = json.loads(compile_volumes.read(os.path.join(self.out, "book.json")))
        pages = [(f[:-4], compile_volumes.read(os.path.join(self.out, "pages", f)))
                 for f in sorted(os.listdir(os.path.join(self.out, "pages")))]
        book, _ = compile_book.compile_pages(cfg, pages, {})
        names = {d["id"]: d["id"] for d in book["divisions"]}
        targets = rh.page_targets(book, names)
        self.assertEqual({k: v.split("#")[1] for k, v in targets.items()},
                         {"I.1": "pg-I1", "I.2": "pg-I2", "II.1": "pg-II1", "II.2": "pg-II2"})
        html = "".join(rh.Ctx(book, "web", names).blocks(d) for d in book["divisions"] if d["id"] in ("d006", "d007"))
        self.assertIn('#pg-II2"', html)
        self.assertIn('#pg-II1"', html)
        self.assertNotIn("&lt;pref", html)
        self.assertIsNone(rh.Ctx(book, "web", names).scan_url("p1003"))
        self.assertIn("scan-two/page/n3/", rh.Ctx(book, "web", names).scan_url("p2003"))


    def test_a_passage_given_elsewhere_is_cut_from_the_one_book(self):
        self.write("books/v1/pages/p0003.txt", "[[page 1]]\n\n# First of v1\n\nOurs.[[fnref *]] The report begins[[fnref *]] here\n\n[[fn *]] Kept note.\n\n[[fn *]] Lost note.\n")
        self.write("books/v1/pages/p0004.txt", "[[page 2]]\n\n[[cont]]and runs\n\n[[image: A ring]]\n\non.\n")
        self.write("books/v1/pages/p0005.txt", "[[page 3]]\n\n## Its second head\n\n<blockquote>\nThe end of it.\n</blockquote>\n\nOurs again.\n")
        spec = json.loads(compile_volumes.read(os.path.join(self.out, "compile.json")))
        spec["parts"][0].update(leaves="p0001-p0005", divisions={"p0001": None, "p0005": None}, cuts=[
            {"from": ["p0003", "The report begins"], "to": ["p0005", "The end of it."], "line": '[See page <pref to="II2">2</pref>.]'}])
        v1 = json.loads(compile_volumes.read(os.path.join(self.repo, "books/v1/book.json")))
        v1["divisions"] = [d for d in v1["divisions"] if d["at"] not in ("p0004", "p0005")]
        self.write("books/v1/book.json", json.dumps(v1))
        self.write("wip/all/compile.json", json.dumps(spec))
        compile_volumes.build(self.out, self.repo)
        page = lambda n: compile_volumes.read(os.path.join(self.out, "pages", n + ".txt"))
        self.assertEqual(page("p1003"), '[[page I.1]]\n\n# First of v1\n\nOurs.[[fnref *]]\n\n[See page <pref to="II2">2</pref>.]\n\n[[fn *]] Kept note.\n')
        self.assertEqual(page("p1004"), "[[page I.2]]\n\n[[image: A ring]]\n")
        self.assertEqual(page("p1005"), "[[page I.3]]\n\nOurs again.\n")
        self.assertIn("The report begins", compile_volumes.read(os.path.join(self.repo, "books/v1/pages/p0003.txt")))
        spec["parts"][0]["cuts"][0]["from"] = ["p0003", "# First"]
        self.write("wip/all/compile.json", json.dumps(spec))
        with self.assertRaises(SystemExit):
            compile_volumes.build(self.out, self.repo)


class RepeatedPassages(unittest.TestCase):
    """repeated_passages.py: a report printed in two volumes, with a word changed and over a page (*Boxiana* IV, 2026-12-30)."""

    def test_a_report_with_a_changed_word_is_one_passage(self):
        def vol(*pages):
            return [(w, f"p{i:04d}") for i, t in enumerate(pages, 1) for w in repeated_passages.words(t)]
        report = "The men set to with great <i>caution</i> and for a minute nothing was [[corr dnoe|done]] by either of them"
        a = vol("Quite another matter altogether at the start of this.", report, "until Neat went down in a manner that surprised everybody present")
        b = vol(report.replace("a minute", "two minutes") + " until Neat went down in a manner", "that surprised everybody present. An end of its own.")
        found = repeated_passages.passages(a, b, least=20)
        self.assertEqual([p[:4] for p in found], [("p0002", "p0003", "p0001", "p0002")])
        self.assertTrue(found[0][5].startswith("the men set to with great caution and"), found)
        self.assertEqual(repeated_passages.passages(a, vol("Nothing here is the same as in the other volume at all."), least=1), [])


class LongItalics(unittest.TestCase):
    """Tom, 2026-11-19: italics stay in the JSON; the built versions set long italic passages in roman."""
    LONG = "<i>" + "word " * 39 + "end.</i>"

    def div(self, *pages):
        book, _ = comp(list(pages))
        return book, book["divisions"][0]

    def test_json_keeps_italics_and_reading_drops_them(self):
        book, d = self.div("[[page 1]]\n# One\n\n" + self.LONG + "\n\nHe sailed in the <i>Coronet</i> that year.")
        self.assertIn("<i>word", d["blocks"][1]["text"])
        r = rh.roman_long_italics(d)
        self.assertNotIn("<i>", r["blocks"][1]["text"])
        self.assertIn("<i>Coronet</i>", r["blocks"][2]["text"])           # short italics stay
        self.assertIn("<i>word", d["blocks"][1]["text"])                    # the JSON division is not changed
        self.assertEqual(inline.plain(r["blocks"][1]["text"]), inline.plain(d["blocks"][1]["text"]))

    def test_roman_words_inside_become_italic(self):
        s = "<i>" + "word " * 30 + "</i>Coronet<i>, " + "word " * 10 + "end.</i>[[fnref *]]"
        _, d = self.div("[[page 1]]\n# One\n\n" + s + "\n\n[[fn *]] Note.")
        t = rh.roman_long_italics(d)["blocks"][1]["text"]
        self.assertEqual(t.count("<i>"), 1)
        self.assertIn("<i>Coronet</i>,", t)
        self.assertIn("<noteref", t)

    def test_short_italic_paragraph_stays(self):
        _, d = self.div("[[page 1]]\n# One\n\n<i>A short motto in italic.</i>")
        self.assertIn("<i>", rh.roman_long_italics(d)["blocks"][1]["text"])

    def test_summary_verse_and_table(self):
        _, d = self.div("[[page 1]]\n# One\n\n[[subtitle]] <i>The Start—The River</i>\n\n<verse>\n<i>One,</i>\n<i>Two,</i>\n<i>Three,</i>\n<i>Four.</i>\n</verse>\n\n"
                        "<verse>\n<i>One,</i>\n<i>Two.</i>\n</verse>\n\n| <i>Cairo</i> | <i>Egypt</i> |\n| <i>Smyrna</i> | <i>Asia</i> |")
        b = rh.roman_long_italics(d)["blocks"]
        self.assertNotIn("<i>", b[1]["text"])
        self.assertNotIn("<i>", str(b[2]["stanzas"]))
        self.assertIn("<i>", str(b[3]["stanzas"]))                          # two lines: stays italic
        self.assertNotIn("<i>", str(b[4]["rows"]))


class Sample(unittest.TestCase):
    """The sample book in tests/sample goes through every builder and every check."""
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.dir = os.path.join(cls.tmp, "sample-journey-doe")
        shutil.copytree(SAMPLE, cls.dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_preflight_clean(self):
        verdict, report, res = preflight.run(self.dir, skip_epubcheck=True, skip_odt=True)
        enforce = {k: v for k, v in res.items() if preflight.CHECKS[k][0] == "enforce" and v}
        self.assertEqual(enforce, {}, report)
        self.assertEqual(verdict, "INCOMPLETE")       # a run with skipped checks can never say PASS

    def test_deterministic(self):
        book, _ = compile_book.compile_book(self.dir)
        idir = os.path.join(self.dir, "images")
        self.assertEqual(render_epub.render(book, idir), render_epub.render(copy.deepcopy(book), idir))
        self.assertEqual(render_odt.render(book, idir), render_odt.render(copy.deepcopy(book), idir))

    def test_reading_editions_leave_out_index(self):
        out = os.path.join(self.tmp, "site")
        book, _ = build_site.build_book(out, self.dir)
        bdir = os.path.join(out, "books", book["id"])
        self.assertEqual(sorted(f for f in os.listdir(bdir) if f[0].isdigit()), ["01.html", "02.html", "03.html", "04.html", "05.html", "06.html"])   # title page, preface, chapter I in three, chapter II
        j = json.load(open(os.path.join(bdir, book["id"] + ".json"), encoding="utf-8"))
        self.assertIn("index", [d["kind"] for d in j["divisions"]])
        z = zipfile.ZipFile(os.path.join(bdir, book["id"] + ".epub"))
        self.assertNotIn("INDEX", "".join(z.read(n).decode() for n in z.namelist() if n.endswith(".xhtml")))
        page = open(os.path.join(bdir, "04.html"), encoding="utf-8").read()
        self.assertIn('href="05.html#pg-4"', page)                      # "see p. 4" links to where page 4 starts
        self.assertIn("archive.org/details/samplejourney00doe/page/n4/", page)   # leaf 5, one hidden leaf before it

    def planted(self, leaf, old, new):
        d = os.path.join(self.tmp, "planted", "sample-journey-doe")
        shutil.rmtree(os.path.dirname(d), ignore_errors=True)
        shutil.copytree(SAMPLE, d)
        p = os.path.join(d, "pages", leaf + ".txt")
        t = open(p, encoding="utf-8").read()
        self.assertIn(old, t)
        open(p, "w", encoding="utf-8").write(t.replace(old, new))
        _, _, res = preflight.run(d, skip_epubcheck=True, skip_odt=True)
        return res

    def test_catches_unknown_marker(self):
        self.assertTrue(self.planted("p0009", "So we paid", "[[contd]] So we paid")["markup"])

    def test_catches_spacing(self):
        self.assertTrue(self.planted("p0009", "and slept,", "and slept ;")["spacing"])

    def test_catches_capital_small_caps(self):
        self.assertTrue(self.planted("p0009", "<sc>The Landlord.</sc>", "<sc>THE LANDLORD.</sc>")["sc-caps"])

    def test_catches_heading_in_capitals(self):
        self.assertTrue(self.planted("p0007", "# Chapter II.", "# CHAPTER II.")["heading-caps"])
        self.assertTrue(self.planted("p0007", "[[caption]] The Carrier's Cart.", "[[caption]] THE CARRIER'S CART.")["heading-caps"])
        self.assertEqual(preflight.check_heading_caps([("p1", "# Chapter XIV.\n\n## II.\n\n[[subtitle]] A Day at Sea")]), [])

    def test_catches_orphan_note(self):
        self.assertTrue(self.planted("p0004", "[[fnref *]]", "")["compile"])

    def test_catches_illegible(self):
        self.assertTrue(self.planted("p0009", "slept", "sl〓pt")["markup"])

    def test_catches_missing_image(self):
        d = os.path.join(self.tmp, "noimg", "sample-journey-doe")
        shutil.copytree(SAMPLE, d)
        os.remove(os.path.join(d, "images", "p0007-1.jpg"))
        _, _, res = preflight.run(d, skip_epubcheck=True, skip_odt=True)
        self.assertTrue(res["compile"])

    def test_join_check_sees_missing_cont(self):
        # (until the review of 2026-11-20 this planted "[[cont]] after a closed sentence"; that half was dropped)
        res = self.planted("p0005", "[[cont]] The road", "the road")
        self.assertTrue(res["joins"])

    def test_waiver(self):
        d = os.path.join(self.tmp, "waived", "sample-journey-doe")
        shutil.copytree(SAMPLE, d)
        p = os.path.join(d, "pages", "p0009.txt")
        t = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write(t.replace("and slept,", "and slept ;"))
        c = json.load(open(os.path.join(d, "book.json"), encoding="utf-8"))
        c["waivers"] = [{"check": "spacing", "match": "p0009", "why": "test"}]
        json.dump(c, open(os.path.join(d, "book.json"), "w", encoding="utf-8"))
        _, report, res = preflight.run(d, skip_epubcheck=True, skip_odt=True)
        self.assertEqual(res["spacing"], [])
        self.assertIn("1 waived", report)


    def test_odt_note_ref_is_not_text(self):
        # a second printed mark for one note ([[fnref * again]]) is a text:note-ref in the ODT: not body text
        import io
        x = ('<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
             'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"><office:body><office:text>'
             '<text:p>One<text:note text:id="n1"><text:note-citation>*</text:note-citation><text:note-body>'
             '<text:p>The note.</text:p></text:note-body></text:note> and two'
             '<text:note-ref text:note-class="footnote" text:ref-name="n1">*</text:note-ref> marks.</text:p>'
             '</office:text></office:body></office:document-content>')
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("content.xml", x)
        buf.seek(0)
        main, notes = preflight.odt_streams(buf)
        self.assertEqual(main, "One and two marks.")
        self.assertEqual(notes, "The note.")

    def test_odt_contents_list_is_not_text(self):
        # the generated contents list after the title page (2026-11-19) is not book text; ordinary paragraphs
        # inserted next to it still count, so an inserted line is still caught
        import io
        x = ('<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
             'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"><office:body><office:text>'
             '<text:p text:style-name="Contents_20_Heading">Contents</text:p>'
             '<text:p text:style-name="Contents_20_1"><text:a>Chapter I. The Ford</text:a></text:p>'
             '<text:p text:style-name="Contents_20_2"><text:a>3-9 May: Leeds</text:a></text:p>'
             '<text:p text:style-name="Text_20_body">An inserted line.</text:p>'
             '<text:h text:style-name="Heading_20_1">Chapter I.</text:h>'
             '</office:text></office:body></office:document-content>')
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("content.xml", x)
        buf.seek(0)
        main, _ = preflight.odt_streams(buf)
        self.assertEqual(main, "An inserted line. Chapter I.")


class Normalize(unittest.TestCase):
    def test_spacing(self):
        self.assertEqual(normalize.norm_page("[[page 3]]\n\n\n“ Well ! ” said he ; “ I do n't know .”  Then -- nothing."),
                         "[[page 3]]\n\n“Well!” said he; “I don’t know.” Then—nothing.\n")

    def test_small_caps_lowered_and_tags_merged(self):
        self.assertEqual(normalize.norm_text("T<sc>HE MORNING</sc> was <i>very</i> <i>fine</i>"), "T<sc>he morning</sc> was <i>very fine</i>")
        self.assertEqual(normalize.norm_text("<sc>Cairo</sc>"), "<sc>Cairo</sc>")

    def test_space_before_note_reference(self):
        self.assertEqual(normalize.norm_text("covered with thorns [[fnref *]] and flowers. 52,000. [[fnref †]]"),
                         "covered with thorns[[fnref *]] and flowers. 52,000.[[fnref †]]")

    def test_apostrophe_between_letters_curled(self):
        """*Rambles in Ceylon* and *Letters from the West Indies* (2026-11-30): drafts typed straight apostrophes."""
        self.assertEqual(normalize.norm_text("Adam's Peak, I don't know, o'er"), "Adam’s Peak, I don’t know, o’er")
        self.assertEqual(normalize.norm_text("the planters' cause, 'Tis so, '86"), "the planters' cause, 'Tis so, '86")

    def test_letters_never_change(self):
        s = "He shewed us the waggon to-day, . . . and Mr. B——'s connexion."
        self.assertEqual(normalize.norm_text(s), s)

    def test_markers_untouched(self):
        self.assertEqual(normalize.norm_page("[[page 3]]\n[[image: a man ; a cart]]\n| a | b |"), "[[page 3]]\n[[image: a man ; a cart]]\n| a | b |\n")


class Corrections(unittest.TestCase):
    def test_apply(self):
        out, n, sk = corrections.apply("the cat sat on the mat", '{"find": "cat sat", "replace": "cat sits"}\n{"find": "the", "replace": "a"}\nNONE')
        self.assertEqual((out, n, len(sk)), ("the cat sits on the mat", 1, 1))

    def test_review_cont_changes(self):
        """The corrections pass dropped two page-top [[cont]] marks as a 'markup' change, applied without a spot and
        never listed (*The Nile without a Dragoman* p0038, p0064, 2026-11-21). Invented text."""
        d = "[[page 4]]\n\n[[cont]]and so we went on.\n\nThen we stopped."
        self.assertEqual(review.cont_change(d, d.replace("[[cont]]", "")), "removed")
        self.assertEqual(review.cont_change(d.replace("[[cont]]", ""), d), "added")
        self.assertIsNone(review.cont_change(d, d.replace("Then", "So")))

    def test_corrections_keep_draft_cont(self):
        """The corrections pass's page-top [[cont]] changes were wrong 13 times in 15 (review after 110 books):
        a correction that only adds or removes [[cont]] is not applied; one with a real change still is. Invented text."""
        d = "[[page 4]]\n\n[[cont]]and so we went on.\n\nThen we stopped."
        out, n, sk = corrections.apply(d, '{"find": "[[cont]]and so we", "replace": "and so we"}')
        self.assertEqual((out, n), (d, 0))
        self.assertTrue(sk and "[[cont]]" in sk[0])
        d2 = d.replace("[[cont]]", "")
        out, n, _ = corrections.apply(d2, '{"find": "and so we", "replace": "[[cont]]and so we"}')
        self.assertEqual((out, n), (d2, 0))
        out, n, _ = corrections.apply(d, '{"find": "[[cont]]and so we", "replace": "and so they"}')
        self.assertEqual(n, 1)
        self.assertIn("and so they", out)
        self.assertTrue(corrections.cont_only("x [[cont]]and", "x and"))
        self.assertFalse(corrections.cont_only("we shew", "we show"))

    def test_review_lists_unapplied_cont(self):
        with tempfile.TemporaryDirectory() as t:
            dd, vd = os.path.join(t, "d"), os.path.join(t, "v")
            os.makedirs(dd); os.makedirs(vd)
            d = "[[page 4]]\n\n[[cont]]and so we went on.\n\nThen we stopped."
            open(os.path.join(dd, "p0004.txt"), "w").write(d)
            open(os.path.join(vd, "p0004.txt"), "w").write(d)
            open(os.path.join(vd, "p0004.corr"), "w").write('{"find": "[[cont]]and so we", "replace": "and so we"}')
            out = subprocess.run([sys.executable, os.path.join(REPO, "tools", "review.py"), dd, vd],
                                 capture_output=True, text=True).stdout
            self.assertIn("p0004: [[cont]] removed at 'and so we'", out)

    def test_corrections_keep_blank(self):
        """*Our Neighbourhood*: the corrections pass filled 12 blank plate versos with pictures seen through the leaf."""
        d = "[[page ?]]\n[[blank]]\n"
        out, n, sk = corrections.apply(d, '{"find": "[[blank]]", "replace": "[[image: a street with figures]]"}')
        self.assertEqual((out, n), (d, 0))
        self.assertTrue(corrections.blank_filled("[[blank]]", "[[image: x]]"))
        self.assertFalse(corrections.blank_filled("we shew", "we show"))

    def test_review_kinds(self):
        self.assertEqual(review.kind_of("shew", "show"), "words")
        self.assertEqual(review.kind_of("so, then", "so; then"), "punctuation")
        self.assertEqual(review.kind_of("a <i>b</i>", "a b"), "markup")

    def test_judge_heading_spot_always_reported(self):
        s = {"n": 1, "find": "# Tenth Letter\n\n", "replace": "", "draft": "# Tenth Letter\n\n", "verified": ""}
        self.assertTrue(judge.must_look("verified", "high", s))
        plain = {"n": 2, "find": "THAT", "replace": "T<sc>hat</sc>", "draft": "THAT", "verified": "T<sc>hat</sc>"}
        self.assertFalse(judge.must_look("verified", "high", plain))
        self.assertTrue(judge.must_look("draft", "high", plain))
        self.assertTrue(judge.must_look("verified", "medium", plain))

    def test_judge_ae_oe_spot_always_reported(self):
        s = {"n": 1, "find": "Phædrus", "replace": "Phœdrus", "draft": "Phædrus", "verified": "Phœdrus"}
        self.assertTrue(judge.must_look("verified", "high", s))
        same = {"n": 2, "find": "Cæsar said", "replace": "Cæsar said,", "draft": "said", "verified": "said,"}
        self.assertFalse(judge.must_look("verified", "high", same))

    def test_judge_apply(self):
        spots = [{"n": 1, "find": "we shew", "replace": "we show", "draft": "shew", "verified": "show"},
                 {"n": 2, "find": "so, then", "replace": "so; then", "draft": "so, t", "verified": "so; t"}]
        a1 = "A" if judge.labels("p0001", 1) else "B"          # the label of the draft's reading at spot 1
        v2 = "B" if judge.labels("p0001", 2) else "A"          # the label of the verifier's reading at spot 2
        text, rows = judge.apply("Here we show it; so; then on.", spots, {1: {"is": a1}, 2: {"is": v2}}, "p0001")
        self.assertEqual(text, "Here we shew it; so; then on.")
        self.assertEqual([r[0] for r in rows], ["draft", "verified"])

    def test_judge_move_judged_both_ways_keeps_text(self):
        """The verifier moved a paragraph from before a picture to after its caption: two spots. The judge took
        the verifier's side at one and the draft's at the other, and the paragraph was lost (Rambles p0092,
        2026-11-20). Invented text."""
        moved = "went on to the next town, twenty miles away, and was paid for his trouble"
        draft = f"He drew me until he had {moved}\n\n[[image: a cart]]\n[[caption]] <sc>a cart.</sc>"
        verified = f"He drew me until he had\n\n[[image: a cart]]\n[[caption]] A Cart.\n\n[[cont]]{moved}"
        spots = [{"n": 1, "find": f"had {moved}", "replace": "had", "draft": moved, "verified": ""},
                 {"n": 2, "find": "[[caption]] <sc>a cart.</sc>", "replace": f"[[caption]] A Cart.\n\n[[cont]]{moved}",
                  "draft": "<sc>a cart.</sc>", "verified": f"A Cart. {moved}"}]
        self.assertEqual(judge.moves(spots), [(1, 2)])
        lab = lambda n, who: ("A" if judge.labels("p0001", n) else "B") if who == "draft" else ("B" if judge.labels("p0001", n) else "A")
        text, rows = judge.apply(verified, spots, {1: {"is": lab(1, "verified")}, 2: {"is": lab(2, "draft")}}, "p0001")
        self.assertEqual(text.count(moved), 1)
        self.assertTrue(all(r[0].startswith("move judged both ways") for r in rows))
        text, rows = judge.apply(verified, spots, {1: {"is": lab(1, "draft")}, 2: {"is": lab(2, "draft")}}, "p0001")
        self.assertEqual(text, draft)                          # judged the same way at both ends: applied as before

    def test_judge_never_drops_a_picture(self):
        """The verifier left out a picture line and the judge agreed (Zephyrus p0171, 2026-11-20). Invented text."""
        img = "[[image: two ostriches by a fence]]\n[[caption]] Ostriches."
        draft = f"We rode on.\n\n{img}\n\nAt noon we halted."
        verified = "We rode on.\n\nAt noon we halted."
        spots = [{"n": 1, "find": f"on.\n\n{img}\n\nAt", "replace": "on.\n\nAt", "draft": img, "verified": ""}]
        ver = "B" if judge.labels("p0001", 1) else "A"
        text, rows = judge.apply(verified, spots, {1: {"is": ver, "sure": "high"}}, "p0001")
        self.assertEqual(text, draft)
        self.assertTrue(rows[0][0].startswith("draft kept"))
        self.assertTrue(judge.must_look("verified", "high", spots[0]))
        # a picture the verifier moved (taken out here, put in at another spot) is not doubled
        spots2 = spots + [{"n": 2, "find": "halted.", "replace": f"halted.\n\n{img}", "draft": "", "verified": img}]
        self.assertEqual(judge.dropped_images(spots2[0], spots2), [])



class JudgeKeepsCaptions(unittest.TestCase):
    """The verifier left out a plate's caption line and the judge agreed, "sure: medium" (*Western Wanderings*
    p0312, 2026-11-22). Invented text."""

    def test_caption_kept(self):
        img = "[[image: a river with a railway]]"
        draft = f"{img}\n[[caption]] View on the River.\n\nWe went on."
        verified = f"{img}\n\nWe went on."
        spots = [{"n": 1, "find": f"{img}\n[[caption]] View on the River.\n\nWe", "replace": f"{img}\n\nWe",
                  "draft": "[[caption]] View on the River.", "verified": ""}]
        self.assertEqual(judge.dropped_images(spots[0], spots), ["[[caption]] View on the River."])
        ver = "B" if judge.labels("p0001", 1) else "A"
        text, rows = judge.apply(verified, spots, {1: {"is": ver, "sure": "medium"}}, "p0001")
        self.assertEqual(text, draft)
        # a caption the verifier only reworded is not "dropped" when the other spot puts it in
        spots2 = [{"n": 1, "find": "[[caption]] View on the River.", "replace": "", "draft": "", "verified": ""},
                  {"n": 2, "find": "x", "replace": "x\n[[caption]] View on the River.", "draft": "", "verified": ""}]
        self.assertEqual(judge.dropped_images(spots2[0], spots2), [])


class CaptionOrder(unittest.TestCase):
    """Captions are compared as a sorted list; sorting before squashing put a caption with a straight apostrophe
    or a leading tag elsewhere, so equal lists gave items (Alaska, 2026-11-20). Invented captions."""

    def test_equal_lists_with_quotes_and_tags(self):
        pc = ["The Captain's House", "The Captains Mule", "A Mule"]
        jc = ["The Captain’s House", "The Captains Mule", "A Mule"]
        self.assertNotEqual(preflight.compare(" ".join(sorted(pc)), " ".join(sorted(jc)), "c"), [])   # the old way
        k = preflight.caption_key
        self.assertEqual(preflight.compare(" ".join(sorted(pc, key=k)), " ".join(sorted(jc, key=k)), "c"), [])
        self.assertNotEqual(preflight.compare(" ".join(sorted(pc, key=k)), " ".join(sorted(jc[:2], key=k)), "c"), [])



class VerseJoins(unittest.TestCase):
    """A verse block at a page top that begins with [[cont]] is listed with the stanza lengths on both sides
    (Twelve Years in Canterbury: stanzas ending at the page foot were joined). Invented verse."""

    def test_listed_with_stanza_lengths(self):
        p1 = "Prose.\n\n<verse>\nOne line\nTwo line\n\nThree line\nFour line\n</verse>"
        p2 = "[[page 9]]\n<verse>\n[[cont]]Five line\nSix line\n</verse>\n\nMore prose."
        items = preflight.check_verse_joins([("p0001", p1), ("p0002", p2)])
        self.assertEqual(len(items), 1)
        self.assertIn("[2, 2] | here [2]", items[0])
        self.assertEqual(preflight.check_verse_joins([("p0001", p1), ("p0002", p2.replace("[[cont]]", ""))]), [])


class Ornaments(unittest.TestCase):
    """Decorative head-pieces and tail-pieces (Tom, 2026-11-20: include them, small). book.json "ornaments" lists
    their image ids; a head-piece printed above a chapter heading opens that chapter. Invented text."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.dir = os.path.join(self.tmp, "sample-journey-doe")
        shutil.copytree(SAMPLE, self.dir)
        pages = os.path.join(self.dir, "pages")
        p = os.path.join(pages, "p0004.txt")
        t = open(p, encoding="utf-8").read()
        self.assertTrue(t.startswith("[[page 1]]\n# Chapter I."))
        open(p, "w", encoding="utf-8").write(t.replace("[[page 1]]\n", "[[page 1]]\n[[image: head-piece: a bird among leaves]]\n\n", 1))
        p = os.path.join(pages, "p0003.txt")
        open(p, "a", encoding="utf-8").write("\n[[image: tail-piece: a spray of flowers]]\n")
        for f in ("p0004-1.jpg", "p0003-1.jpg"):
            shutil.copy(os.path.join(self.dir, "images", "p0007-1.jpg"), os.path.join(self.dir, "images", f))
        bj = os.path.join(self.dir, "book.json")
        cfg = json.load(open(bj, encoding="utf-8"))
        cfg["ornaments"] = ["p0004-1", "p0003-1"]
        json.dump(cfg, open(bj, "w", encoding="utf-8"))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_head_piece_opens_the_chapter_and_both_are_small(self):
        book, w = compile_book.compile_book(self.dir)
        self.assertEqual([x for x in w if "image" in x], [])
        ch1 = next(d for d in book["divisions"] if d["first_leaf"] == "p0004")
        self.assertEqual(ch1["blocks"][0]["type"], "image")
        self.assertTrue(ch1["blocks"][0].get("ornament"))
        self.assertEqual(ch1["blocks"][1]["type"], "heading")
        self.assertTrue(ch1["title"].startswith("Chapter I"))
        tail = [b for d in book["divisions"] for b in d["blocks"] if b.get("src") == "images/p0003-1.jpg"]
        self.assertEqual(len(tail), 1)
        self.assertTrue(tail[0].get("ornament"))
        plain = [b for d in book["divisions"] for b in d["blocks"] if b.get("src") == "images/p0007-1.jpg"]
        self.assertFalse(plain[0].get("ornament"))            # an ordinary illustration is not one
        html = rh.Ctx(book, "web", rh.file_names(book, ".html")).blocks(ch1)
        self.assertIn('<figure class="ornament">', html)
        odt = render_odt.render(book, os.path.join(self.dir, "images"))
        x = zipfile.ZipFile(__import__("io").BytesIO(odt)).read("content.xml").decode()
        frames = re.findall(r'svg:width="([\d.]+)cm"[^>]*>\s*<draw:image xlink:href="Pictures/([^"]+)"', x)
        size = {f: float(w) for w, f in frames}
        self.assertLessEqual(size["p0004-1.jpg"], 5.0)
        self.assertGreater(size["p0007-1.jpg"], 5.0)
        _, report, res = preflight.run(self.dir, skip_epubcheck=True, skip_odt=True)
        self.assertEqual(res["conservation"], [], report)
        self.assertEqual(res["images"], [], report)


class TableAcrossPages(unittest.TestCase):
    """A table that runs over a page: `[[cont]]` before the first row on the next page continues it (*Five Months in
    Labrador* pp. 87–88, 2026-11-27: the last row was a table of its own). Invented text."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.dir = os.path.join(self.tmp, "sample-journey-doe")
        shutil.copytree(SAMPLE, self.dir)
        p = os.path.join(self.dir, "pages", "p0010.txt")
        t = open(p, encoding="utf-8").read()
        first, rest = t.split("\n", 1)
        open(p, "w", encoding="utf-8").write(first + "\n[[cont]]| Third | 15 |\n\n" + rest)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_one_table(self):
        book, w = compile_book.compile_book(self.dir)
        self.assertEqual([x for x in w if "[[cont]]" in x], [])
        tables = [b for d in book["divisions"] for b in d["blocks"] if b["type"] == "table" and b["leaf"] != "p0003"]
        self.assertEqual(len(tables), 1, tables)
        self.assertIn("Third", tables[0]["rows"][-1][0])
        self.assertIn("Second", tables[0]["rows"][-2][0])
        _, report, res = preflight.run(self.dir, skip_epubcheck=True, skip_odt=True)
        self.assertEqual(res["conservation"], [], report)


class FlushLongPoems(unittest.TestCase):
    """Long poems are set without indentation at the starts of lines; excerpts keep it (Tom, 2026-12-22). Invented."""

    def flags(self, *blocks):
        div = {"blocks": list(blocks)}
        return [bool(b.get("flush")) for b in rh.flush_long_poems(div)["blocks"] if b["type"] == "verse"]

    def verse(self, n):
        return {"type": "verse", "stanzas": [["a line of the song"] * n]}

    def test_poem_division_all_flush(self):
        self.assertEqual(self.flags(self.verse(50), {"type": "image"}, self.verse(12)), [True, True])

    def test_excerpt_in_prose_stays_indented(self):
        prose = {"type": "paragraph", "text": "word " * 900}
        self.assertEqual(self.flags(prose, self.verse(12)), [False])
        self.assertEqual(self.flags(prose, self.verse(30), prose, self.verse(31)), [False, False])

    def test_long_poem_inside_prose(self):
        prose = {"type": "paragraph", "text": "word " * 900}
        self.assertEqual(self.flags(prose, self.verse(60), self.verse(8)), [True, False])


class RunOnAfterVerse(unittest.TestCase):
    """A sentence that goes on after a quoted verse or quotation, flush left in print: `[[cont]]` on the paragraph after
    the block marks it `continues` in the JSON (22 published books had it as a known issue: the markup could not say it;
    review after 115 books, 2026-11-27). Invented text."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.dir = os.path.join(self.tmp, "sample-journey-doe")
        shutil.copytree(SAMPLE, self.dir)
        self.p7 = os.path.join(self.dir, "pages", "p0007.txt")
        self.t7 = open(self.p7, encoding="utf-8").read()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def blocks(self):
        book, w = compile_book.compile_book(self.dir)
        return [b for d in book["divisions"] for b in d["blocks"]], w

    def test_mid_page(self):
        old = "</verse>\n\n[[image:"
        self.assertIn(old, self.t7)
        open(self.p7, "w", encoding="utf-8").write(self.t7.replace(old, "</verse>\n\n[[cont]]sang he, and we went on.\n\n[[image:", 1))
        bl, w = self.blocks()
        self.assertEqual([x for x in w if "[[cont]]" in x], [])
        b = next(b for b in bl if b.get("text", "").startswith("sang he"))
        self.assertTrue(b.get("continues"))
        self.assertFalse(any(x.get("continues") for x in bl if x is not b))
        _, report, res = preflight.run(self.dir, skip_epubcheck=True, skip_odt=True)
        self.assertEqual(res["conservation"], [], report)

    def test_page_top(self):
        old = "<verse>\n[[cont]]And never shall again.\n</verse>"
        self.assertIn(old, self.t7)
        open(self.p7, "w", encoding="utf-8").write(self.t7.replace(old, "[[cont]]he sang, and we went on.", 1))
        bl, w = self.blocks()
        self.assertEqual([x for x in w if "[[cont]]" in x], [])
        b = next(b for b in bl if b.get("text", "").startswith("he sang"))
        self.assertTrue(b.get("continues"))
        self.assertEqual(b["pb"][0]["leaf"], "p0007")

    def test_after_paragraph_mid_page_still_warned(self):
        old = "[[subtitle]] The River\n\n"
        self.assertIn(old, self.t7)
        open(self.p7, "w", encoding="utf-8").write(self.t7.replace(old, old + "A line.\n\n[[cont]]", 1))
        bl, w = self.blocks()
        self.assertTrue(any("not at the top of a page" in x for x in w), w)
        self.assertFalse(any(x.get("continues") for x in bl))


class ImageInParagraph(unittest.TestCase):
    """A picture in the middle of a page that interrupts a paragraph: `[[cont]]` after it joins the paragraph again
    (the compiler dropped it and split the paragraph; South by West, 2026-11-19). Invented text."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.dir = os.path.join(self.tmp, "sample-journey-doe")
        shutil.copytree(SAMPLE, self.dir)
        p = os.path.join(self.dir, "pages", "p0005.txt")
        t = open(p, encoding="utf-8").read()
        old = "<pref>4</pref>, and by noon"
        self.assertIn(old, t)
        open(p, "w", encoding="utf-8").write(t.replace(old, "<pref>4</pref>, and by\n\n[[image: a mill by a river]]\n"
                                                         "[[caption]] The Mill.\n\n[[cont]]noon", 1))
        shutil.copy(os.path.join(self.dir, "images", "p0007-1.jpg"), os.path.join(self.dir, "images", "p0005-1.jpg"))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_joined_and_picture_after_paragraph(self):
        book, w = compile_book.compile_book(self.dir)
        self.assertEqual([x for x in w if "[[cont]]" in x], [])
        blocks = [b for d in book["divisions"] for b in d["blocks"]]
        i = next(k for k, b in enumerate(blocks) if "and by noon we had made" in b.get("text", ""))
        self.assertIn("out a halt", blocks[i]["text"])               # and still joined over the page
        self.assertEqual(blocks[i + 1].get("caption"), "The Mill.")
        _, report, res = preflight.run(self.dir, skip_epubcheck=True, skip_odt=True)
        self.assertEqual(res["conservation"], [], report)

    def test_cont_mid_page_without_picture_still_warned(self):
        p = os.path.join(self.dir, "pages", "p0005.txt")
        t = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write(t.replace("[[image: a mill by a river]]\n[[caption]] The Mill.\n\n", "", 1))
        _, w = compile_book.compile_book(self.dir)
        self.assertTrue(any("not at the top of a page" in x for x in w), w)

    def test_publish_refuses_compile_warnings(self):
        import publish
        self.assertEqual(publish.deploy_blockers(self.dir), [])
        p = os.path.join(self.dir, "pages", "p0005.txt")
        t = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write(t.replace("[[image: a mill by a river]]\n[[caption]] The Mill.\n\n", "", 1))
        self.assertTrue(any("not at the top of a page" in x for x in publish.deploy_blockers(self.dir)))


class Drive(unittest.TestCase):
    def test_pack_parts_are_independent_and_small(self):
        tmp = tempfile.mkdtemp()
        try:
            pages = os.path.join(tmp, "pages")
            os.makedirs(pages)
            for i in range(7):
                open(os.path.join(pages, f"p{i:04d}.jpg"), "wb").write(os.urandom(1000))
            src = os.path.join(tmp, "source.json")
            json.dump({"ia_identifier": "x"}, open(src, "w"))
            drive_cache.pack(pages, os.path.join(tmp, "parts"), src, limit=3500)
            s = json.load(open(src))
            self.assertEqual(s["ia_identifier"], "x")
            self.assertEqual(sum(len(p["files"]) for p in s["parts"]), 7)
            self.assertTrue(all(p["bytes"] <= 3500 for p in s["parts"]))
            drive_cache.setid(src, "pages-001.zip", "ID1")
            drive_cache.pack(pages, os.path.join(tmp, "parts"), src, limit=3500)      # repacking keeps the ids of unchanged parts
            self.assertEqual(json.load(open(src))["parts"][0].get("drive_id"), "ID1")
            before = json.load(open(src))["parts"]
            open(os.path.join(pages, "p0003a.jpg"), "wb").write(os.urandom(1000))     # a leaf added later
            drive_cache.pack(pages, os.path.join(tmp, "parts"), src, limit=3500, append=True)
            after = json.load(open(src))["parts"]
            self.assertEqual(after[:len(before)], before)                            # old parts untouched
            self.assertEqual([p["files"] for p in after[len(before):]], [["p0003a.jpg"]])
            self.assertEqual(after[-1]["name"], f"pages-{len(before) + 1:03d}.zip")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class DrivePages(unittest.TestCase):
    """fetch --pages: a comma list was read as one name and fetched the wrong parts (2026-11-19)."""
    def test_list_and_ranges(self):
        keep = drive_cache.page_filter("p0036,p0111, p0150-p0152")
        got = [f for f in ["p0035.jpg", "p0036.jpg", "p0111.jpg", "p0150.jpg", "p0152.jpg", "p0153.jpg", "leaves.json"] if keep(f)]
        self.assertEqual(got, ["p0036.jpg", "p0111.jpg", "p0150.jpg", "p0152.jpg", "leaves.json"])
        self.assertIsNone(drive_cache.page_filter(None))

    def test_bad_item_stops(self):
        with self.assertRaises(SystemExit):
            drive_cache.page_filter("116-118")

    def test_leaves_with_a_letter(self):
        names = ["p2028.jpg", "p2029.jpg", "p2029a.jpg", "p2029b.jpg", "p2030.jpg"]
        self.assertEqual([f for f in names if drive_cache.page_filter("p2029b")(f)], ["p2029b.jpg"])
        self.assertEqual([f for f in names if drive_cache.page_filter("p2029")(f)], ["p2029.jpg", "p2029a.jpg", "p2029b.jpg"])
        self.assertEqual([f for f in names if drive_cache.page_filter("p2028-p2029")(f)], names[:4])


class SetupEnv(unittest.TestCase):
    """setup_env.sh must turn the Ubuntu apt mirrors to https (plain http hangs behind the proxy); the first
    version's sed used | as delimiter with \\| inside, matched nothing, and apt hung for 20 minutes (2026-11-19)."""
    def test_apt_mirrors_become_https(self):
        tmp = tempfile.mkdtemp()
        try:
            os.makedirs(os.path.join(tmp, "sources.list.d"))
            f = os.path.join(tmp, "sources.list.d", "ubuntu.sources")
            open(f, "w").write("URIs: http://archive.ubuntu.com/ubuntu/\nURIs: http://security.ubuntu.com/ubuntu/\n"
                               "URIs: http://example.org/other/\n")
            subprocess.run(["bash", os.path.join(REPO, "tools", "setup_env.sh"), "--apt-https-only", tmp], check=True)
            self.assertEqual(open(f).read(), "URIs: https://archive.ubuntu.com/ubuntu/\nURIs: https://security.ubuntu.com/ubuntu/\n"
                                             "URIs: http://example.org/other/\n")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class CropImage(unittest.TestCase):
    def test_rotate_turns_sideways_plate_upright(self):
        from PIL import Image
        im = Image.new("RGB", (400, 200), "white")
        im.paste((0, 0, 0), (0, 0, 20, 200))          # dark band along the left edge of a wide picture
        out = crop_image.crop(im, (0, 0, 1, 1), rotate=90, longest=1600)
        self.assertEqual(out.size, (200, 400))
        self.assertLess(out.getpixel((100, 395)), (60, 60, 60))   # left edge turned counter-clockwise -> bottom
        self.assertGreater(out.getpixel((100, 5)), (200, 200, 200))

    def test_box_and_size(self):
        from PIL import Image
        out = crop_image.crop(Image.new("RGB", (1000, 2000), "white"), (0.1, 0.1, 0.6, 0.6), longest=500)
        self.assertEqual(out.size, (250, 500))

    def test_default_size_is_the_limit(self):
        from PIL import Image
        out = crop_image.crop(Image.new("RGB", (3000, 4000), "white"), (0, 0, 1, 1))
        self.assertEqual(max(out.size), crop_image.MAX)

    def test_shrink_brings_a_large_picture_within_limits(self):
        from PIL import Image
        tmp = tempfile.mkdtemp()
        try:
            for mode, size in (("RGB", (1600, 1200)), ("L", (800, 1500)), ("L", (600, 400))):
                p = os.path.join(tmp, f"{mode}{size[0]}.jpg")
                im = Image.effect_noise(size, 40).convert(mode)
                im.save(p, "JPEG", quality=90)
                self.assertIsNotNone(crop_image.within_limits(p))      # too large, or quality 90
                before, after = crop_image.shrink(p)
                self.assertLess(after, before)
                self.assertIsNone(crop_image.within_limits(p))
                out = Image.open(p)
                self.assertEqual(out.mode, mode)
                self.assertEqual(max(out.size), min(max(size), crop_image.MAX))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_within_limits_names_the_fault(self):
        from PIL import Image
        tmp = tempfile.mkdtemp()
        try:
            big, fine = os.path.join(tmp, "big.jpg"), os.path.join(tmp, "fine.jpg")
            Image.new("RGB", (crop_image.MAX + 1, 10)).save(big, "JPEG", quality=crop_image.QUALITY)
            self.assertIn("longest side", crop_image.within_limits(big))
            Image.new("RGB", (100, 10)).save(fine, "JPEG", quality=crop_image.QUALITY + 10)
            self.assertIn("quality", crop_image.within_limits(fine))
            Image.new("RGB", (100, 10)).save(fine, "JPEG", quality=crop_image.QUALITY)
            self.assertIsNone(crop_image.within_limits(fine))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class FakeGitHub:
    """Stands in for releases.GitHub: keeps releases in memory and counts the calls that change them."""
    def __init__(self):
        self.rels, self.calls, self.next = [], [], 1

    def _id(self):
        self.next += 1
        return self.next

    def list_releases(self):
        return json.loads(json.dumps(self.rels))

    def create_release(self, tag, name, body):
        self.calls.append(("create", tag))
        r = {"id": self._id(), "tag_name": tag, "name": name, "body": body, "assets": [],
             "upload_url": "https://uploads.example/x{?name,label}"}
        self.rels.append(r)
        return json.loads(json.dumps(r))

    def _rel(self, rid):
        return next(r for r in self.rels if r["id"] == rid)

    def update_release(self, rid, body):
        self.calls.append(("update", rid))
        self._rel(rid)["body"] = body

    def delete_asset(self, aid):
        self.calls.append(("delete", aid))
        for r in self.rels:
            r["assets"] = [a for a in r["assets"] if a["id"] != aid]

    def upload_asset(self, rel, name, path, ctype):
        self.calls.append(("upload", name, ctype))
        self._rel(rel["id"])["assets"].append({"id": self._id(), "name": name, "state": "uploaded",
                                               "data": open(path, "rb").read().decode("latin-1")})


class Releases(unittest.TestCase):
    """Tom, 2026-11-23: the EPUB and ODT are GitHub Release files (one release per book); the site keeps under 1 GB."""
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.site = os.path.join(self.tmp, "site")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def put(self, slug, version, epub=b"E", odt=b"O"):
        d = os.path.join(self.site, "books", slug)
        os.makedirs(d, exist_ok=True)
        json.dump({"id": slug, "version": version, "short_title": slug.title()}, open(os.path.join(d, slug + ".json"), "w"))
        open(os.path.join(d, slug + ".epub"), "wb").write(epub)
        open(os.path.join(d, slug + ".odt"), "wb").write(odt)

    def test_first_upload_then_nothing_when_unchanged(self):
        self.put("a-book", 2)
        self.put("b-book", 1)
        gh = FakeGitHub()
        self.assertEqual(releases.sync(self.site, gh, log=lambda *_: None), 4)
        self.assertEqual(sorted(r["tag_name"] for r in gh.rels), ["book-a-book", "book-b-book"])
        a = next(r for r in gh.rels if r["tag_name"] == "book-a-book")
        self.assertEqual(sorted(x["name"] for x in a["assets"]), ["a-book-v2.epub", "a-book-v2.odt"])
        self.assertEqual(sorted(releases.recorded(a["body"])), ["a-book-v2.epub", "a-book-v2.odt"])
        self.assertIn(("upload", "a-book-v2.epub", "application/epub+zip"), gh.calls)
        gh.calls = []
        self.assertEqual(releases.sync(self.site, gh, log=lambda *_: None), 0)
        self.assertEqual(gh.calls, [])

    def test_changed_bytes_replace_the_file_and_a_new_version_keeps_the_old(self):
        self.put("a-book", 1)
        gh = FakeGitHub()
        releases.sync(self.site, gh, log=lambda *_: None)
        self.put("a-book", 1, epub=b"E2")                   # the renderer changed: same version, new bytes
        gh.calls = []
        self.assertEqual(releases.sync(self.site, gh, log=lambda *_: None), 1)
        self.assertEqual([c[0] for c in gh.calls], ["delete", "upload", "update"])
        self.assertEqual(next(x for x in gh.rels[0]["assets"] if x["name"] == "a-book-v1.epub")["data"], "E2")
        self.put("a-book", 2, epub=b"E3", odt=b"O3")
        releases.sync(self.site, gh, log=lambda *_: None)
        self.assertEqual(sorted(x["name"] for x in gh.rels[0]["assets"]),
                         ["a-book-v1.epub", "a-book-v1.odt", "a-book-v2.epub", "a-book-v2.odt"])
        self.assertEqual(len(releases.recorded(gh.rels[0]["body"])), 4)

    def test_a_failed_upload_is_done_again(self):
        self.put("a-book", 1)
        gh = FakeGitHub()
        releases.sync(self.site, gh, log=lambda *_: None)
        gh.rels[0]["assets"][0]["state"] = "starter"        # GitHub's state for an upload that did not finish
        gh.calls = []
        self.assertEqual(releases.sync(self.site, gh, log=lambda *_: None), 1)
        self.assertEqual(gh.calls[0][0], "delete")

    def test_dry_run_and_remove(self):
        self.put("a-book", 1)
        gh = FakeGitHub()
        self.assertEqual(releases.sync(self.site, gh, upload=False, log=lambda *_: None), 2)
        self.assertEqual(gh.calls, [])
        self.assertEqual(releases.remove(self.site), 2)
        self.assertEqual(sorted(os.listdir(os.path.join(self.site, "books", "a-book"))), ["a-book.json"])

    def test_book_page_links_to_the_release_files(self):
        d = os.path.join(self.tmp, "sample-journey-doe")
        shutil.copytree(SAMPLE, d)
        book, _ = build_site.build_book(self.site, d)
        h = open(os.path.join(self.site, "books", book["id"], "index.html"), encoding="utf-8").read()
        for ext in (".epub", ".odt"):
            url = (f"https://github.com/tkgally/miscellaneous-books/releases/download/book-{book['id']}/"
                   f"{book['id']}-v{book['version']}{ext}")
            self.assertIn(f'href="{url}"', h)
            self.assertEqual(build_site.download_url(book, ext), url)
            self.assertTrue(os.path.exists(os.path.join(self.site, "books", book["id"], book["id"] + ext)))  # for preflight
        self.assertNotIn('.epub" download', h)

    def test_refuses_to_delete_the_real_releases(self):
        env = dict(os.environ, GITHUB_TOKEN="x", GITHUB_REPOSITORY="o/r")
        r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "releases.py"), "--delete-prefix", "book-"],
                           capture_output=True, text=True, env=env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("refusing", r.stderr)


class CropSpotTimeout(unittest.TestCase):
    """crop_spot.py gives up on a tesseract run that hangs (2026-12-08: full-size leaves of a cream-coloured scan)."""
    def test_timeout_returns_no_words(self):
        import crop_spot
        real = crop_spot.subprocess.run
        def hang(*a, **k):
            self.assertIn("timeout", k)
            raise subprocess.TimeoutExpired(a[0], k["timeout"])
        crop_spot.subprocess.run = hang
        try:
            self.assertEqual(crop_spot.words("x.jpg", timeout=1), [])
        finally:
            crop_spot.subprocess.run = real


class CropSpotThreads(unittest.TestCase):
    """crop_spot.py runs tesseract on one thread (2026-12-10: subagents' crops stalled at a load of 26 while model runs went)."""
    def test_one_thread(self):
        import crop_spot
        real = crop_spot.subprocess.run
        seen = {}
        def fake(*a, **k):
            seen.update(k.get("env") or {})
            return subprocess.CompletedProcess(a[0], 0, stdout="", stderr="")
        crop_spot.subprocess.run = fake
        try:
            crop_spot.words("x.jpg", timeout=1)
        finally:
            crop_spot.subprocess.run = real
        self.assertEqual(seen.get("OMP_THREAD_LIMIT"), "1")


class NormalizeNoteMarkSpace(unittest.TestCase):
    """A space before a note mark is closed up, also after a closing tag (2026-12-10: four books in a day kept “</i> [[fnref *]]”)."""
    def test_space_before_fnref(self):
        import normalize
        out = normalize.norm_page("[[page 1]]\nThe shojees</i> [[fnref *]] (sliding doors) and wreaths [[fnref 1]] slowly.\n")
        self.assertIn("shojees</i>[[fnref *]] (sliding", out)
        self.assertIn("wreaths[[fnref 1]] slowly", out)


class TextWidths(unittest.TestCase):
    """A leaf whose text block the scanner cropped (white padding round it) is listed; whole pages are not."""
    def test_cropped_leaf_listed(self):
        from PIL import Image, ImageDraw
        d = tempfile.mkdtemp()
        try:
            for n in range(1, 8):
                im = Image.new("L", (600, 900), 255)
                dr = ImageDraw.Draw(im)
                right = 420 if n == 4 else 500          # leaf 4: lines cut 80 px short, white beyond
                for y in range(150, 760, 20):
                    dr.rectangle((100, y, right, y + 8), fill=0)
                im.save(os.path.join(d, "p%04d.jpg" % n))
            out = text_widths.narrow(d)
            self.assertEqual([r[0] for r in out], ["p0004"])
        finally:
            shutil.rmtree(d)


class BookCheckRecord(unittest.TestCase):
    """A report re-run after a decision is corrected replaces the book's line in book_checks.jsonl (2026-12-16)."""
    def test_rerun_replaces_line(self):
        import quality_audit
        d = tempfile.mkdtemp()
        try:
            p = os.path.join(d, "book_checks.jsonl")
            quality_audit.record_book_check(p, {"book": "other", "version": 1, "errors": 2})
            quality_audit.record_book_check(p, {"book": "a-book", "version": 1, "errors": 1})
            quality_audit.record_book_check(p, {"book": "a-book", "version": 1, "errors": 0})
            rows = quality_audit.audits(p)
            self.assertEqual([(r["book"], r["errors"]) for r in rows], [("other", 2), ("a-book", 0)])
        finally:
            shutil.rmtree(d)


class ImageLimits(unittest.TestCase):
    """Every picture in books/ and wip/ is within crop_image's limits (Tom, 2026-11-23: the site and repository stay small)."""
    def test_pictures_in_the_repository(self):
        import glob
        bad = []
        for p in sorted(glob.glob(os.path.join(REPO, "books", "*", "images", "*")) +
                        glob.glob(os.path.join(REPO, "wip", "*", "images", "*"))):
            why = crop_image.within_limits(p)
            if why:
                bad.append(f"{os.path.relpath(p, REPO)}: {why}")
        self.assertEqual(bad, [], "pictures over the limits (tools/crop_image.py --shrink FILE ...):\n" + "\n".join(bad[:20]))


class Books(unittest.TestCase):
    """Every published book still compiles without warnings other than hyphen joins (a builder change must not break one)."""
    def test_published_books_compile(self):
        bdir = os.path.join(REPO, "books")
        for slug in sorted(os.listdir(bdir)) if os.path.isdir(bdir) else []:
            if os.path.exists(os.path.join(bdir, slug, "book.json")):
                _, w = compile_book.compile_book(os.path.join(bdir, slug))
                self.assertEqual([x for x in w if not x.startswith("hyphen join")], [], slug)


def shelf_book(i, **kw):
    """An invented book as the site lists see it (the fields of the book JSON that the lists use)."""
    return dict({"id": f"book-{i:02d}", "title": f"Journey {i}", "year": 1850 + i, "authors": [{"name": f"Author {i}", "sort": f"{chr(65 + i % 26)}uthor, {i}"}],
                 "date": f"2026-12-{i + 1:02d}",
                 "history": [{"version": 1, "date": f"2026-12-{i + 1:02d}", "note": "First publication."}]}, **kw)


class SiteLists(unittest.TestCase):
    """The home page and the lists of books as the shelf grows (notes/site.md)."""

    def test_settings_are_stored_under_this_sites_own_keys(self):
        """Every site on www.gally.net shares one localStorage: this site's keys must be its own (2026-12-17)."""
        js = open(os.path.join(REPO, "site", "assets", "site.js"), encoding="utf-8").read()
        self.assertIn("var KEY = 'mb-display', PLACES = 'mb-place'", js)

    def setUp(self):
        self.out = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.out, True)

    def read(self, name):
        return open(os.path.join(self.out, name), encoding="utf-8").read()

    def test_home_lists_every_book_while_they_are_few(self):
        books = [shelf_book(1), shelf_book(2, subjects=["Travel"])]
        queue = [{"title": "Queued One", "author": "Q", "year": 1880, "status": "queued", "ia": "queuedone00q", "volume": 2},
                 {"title": "Queued Two", "author": "R", "year": 1881, "status": "queued", "ia": "queuedtwo00r"},
                 {"title": "Rejected", "author": "S", "year": 1882, "status": "rejected", "ia": "x"}]
        build_site.build_index(self.out)
        build_site.build_books(self.out, books, queue)
        home = self.read("index.html")
        self.assertIn("they are ones that Tom Gally, who runs this site, wanted to read.", home)
        main = home[home.index("<main"):home.index("</main>")]
        self.assertEqual((main.count("<h1"), main.count("<h2"), main.count("<li")), (1, 0, 0))
        self.assertNotIn("There are now", home)          # no books given: no count
        self.assertIn("The transcriptions on this site are in the public domain", home)
        h = self.read("books.html")
        self.assertIn("<h1>Books</h1>", h)
        self.assertIn('<h2 id="queue">In the queue</h2>', h)
        for page in (home, h):
            self.assertIn('<li><a href="books.html">Books</a></li>', page)     # "Books" in the header of every page
            self.assertNotIn('class="crumbs"', page)
        self.assertIn("Journey 1", h)
        self.assertIn("Journey 2", h)
        self.assertNotIn("authors.html", h)
        self.assertIn('by <a href="titles.html">title</a>', h)
        self.assertNotIn("subjects.html", h)              # one book with subjects: no list by subject yet
        self.assertIn("<cite>Queued One</cite> (Volume 2)", h)
        self.assertIn("Queued Two", h)
        self.assertNotIn("Rejected", h)
        import publish
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d)
        f = os.path.join(d, "published.json")
        publish.record_first_publication(f, "a-book", 1, "2026-12-01T10:00:00Z")
        publish.record_first_publication(f, "a-book", 2, "2026-12-05T10:00:00Z")    # a new version: unchanged
        publish.record_first_publication(f, "b-book", 1, "2026-12-02T10:00:00Z")
        self.assertEqual(json.load(open(f)), {"a-book": "2026-12-01T10:00:00Z", "b-book": "2026-12-02T10:00:00Z"})

    def test_lists_by_title_date_and_subject(self):
        books = [shelf_book(1, title="The Zebra", subjects=["Natural history"]), shelf_book(2, title="An Apple", subjects=["Travel", "Natural history"]),
                 shelf_book(3, title="Middle")]
        build_site.build_lists(self.out, books)
        t = self.read("titles.html")
        self.assertLess(t.index('id="t-a"'), t.index('id="t-m"'))
        self.assertLess(t.index('id="t-m"'), t.index('id="t-z"'))                     # "The Zebra" under Z
        d = self.read("dates.html")
        for dec in ("d1850",):
            self.assertIn(f'id="{dec}"', d)
        sj = self.read("subjects.html")                                                # two books with subjects: the list exists
        self.assertEqual(sj.count("Journey 2</cite>"), 0)                               # short_title absent: the title is shown
        self.assertEqual(sj.count("An Apple</cite>"), 2)                                # under each of its subjects
        self.assertLess(sj.index('id="s-natural-history"'), sj.index('id="s-other"'))   # "Other" last
        self.assertFalse(os.path.exists(os.path.join(self.out, "authors.html")))

    def test_authors_page_when_many(self):
        build_site.build_lists(self.out, [shelf_book(i) for i in range(build_site.HOME_FULL_LIST + 1)])
        a = self.read("authors.html")
        self.assertEqual(a.count('<li><a href="books/'), build_site.HOME_FULL_LIST + 1)

    def test_volumes_of_a_set_link_to_each_other(self):
        """Tom, 2026-12-17: the volumes of a work are separate books, linked on the site."""
        ser = {"id": "life-and-letters", "volumes": 2}
        b1, _ = comp(["[[page 1]]\n# ONE\n\nText."], series=dict(ser, volume=1))
        build_site.SERIES.clear()
        build_site.SERIES["life-and-letters"] = [{"id": "ll-1", "series": dict(ser, volume=1)}, {"id": "ll-2", "series": dict(ser, volume=2)}]
        b1["id"] = "ll-1"
        h = build_site.book_page(b1, rh.file_names(b1, ".html"))
        self.assertIn("This is volume 1 of 2.", h)
        self.assertIn('<a href="../ll-2/index.html">Volume 2</a>', h)
        self.assertIn('<span class="vol">Volume 1 of 2</span>', h)
        self.assertIn("<title>T, Volume 1 of 2 – Miscellaneous Books</title>", h)
        build_site.SERIES.clear()
        line = build_site.book_line(dict(shelf_book(1), series=dict(ser, volume=2)), "x")
        self.assertIn("Journey 1</cite></a> (Volume 2)", line)

    def test_series_label_names_a_volume(self):
        """Two editions of one volume, or a "new series", cannot be told apart by "Volume N" (Boxiana, 2026-12-29)."""
        ser = {"id": "s", "volumes": 6}
        a, b = dict(ser, volume=1, label="Volume I (1812)"), dict(ser, volume=1, label="Volume I (revised text)")
        b1, _ = comp(["[[page 1]]\n# ONE\n\nText."], series=a)
        b1["id"] = "s-1"
        build_site.SERIES.clear()
        build_site.SERIES["s"] = [{"id": "s-1", "series": a}, {"id": "s-1-revised", "series": b}, {"id": "s-2", "series": dict(ser, volume=2)}]
        h = build_site.book_page(b1, rh.file_names(b1, ".html"))
        build_site.SERIES.clear()
        self.assertIn("This is: Volume I (1812).", h)
        self.assertIn('<a href="../s-1-revised/index.html">Volume I (revised text)</a>', h)
        self.assertIn('<a href="../s-2/index.html">Volume 2</a>', h)
        self.assertIn("(Volume I (revised text))", build_site.book_line(dict(shelf_book(1), series=b), "x"))

    def test_scans_kept_outside_the_archive(self):
        """book.json `source.scans`: linked on the book's page and named in the EPUB and the ODT, with or without an
        Archive item (Boxiana, 2026-12-29: scans at the LA84 Digital Library)."""
        there = {"name": "the LA84 Digital Library", "url": "https://digital.example.org/id/289?a=1&b=2", "label": "pages 9–622"}
        for src, n in ({"scans": [there]}, 1), ({"ia_identifier": "x1", "scans": [there]}, 2):
            b, _ = comp(["[[page 1]]\n# ONE\n\nText."], source=src)
            h = build_site.book_page(b, rh.file_names(b, ".html"))
            self.assertIn('<a href="https://digital.example.org/id/289?a=1&amp;b=2" target="_blank" rel="noopener">the LA84 Digital Library</a>', h)
            self.assertIn('The scan of pages 9–622 at the LA84 Digital Library</a>', h)
            self.assertIn(f'<th scope="row">Scan{"s" if n > 1 else ""}</th>', h)
            self.assertEqual("archive.org" in h, n == 2)
            self.assertIn("https://digital.example.org/id/289?a=1&amp;b=2", render_epub.title_page(b))
            self.assertIn("the LA84 Digital Library (pages 9–622)", render_odt.Odt(b, None).title_page())


class Ledger(unittest.TestCase):
    """data/queue.json: Tom's requests, the books they become, and the consistency check."""
    REQ = [{"id": "r1", "date": "2026-12-17", "words": "a book", "status": "open"}]

    def q(self, *rows, requests=None):
        return {"requests": self.REQ if requests is None else requests,
                "books": [dict({"slug": f"s{i}", "title": "T", "author": "A", "year": 1900, "request": "r1", "ia": "i"}, **r)
                          for i, r in enumerate(rows)]}

    def test_empty_queue_says_stop_and_ask_tom(self):
        """Tom, 2026-12-17: a session that finds nothing queued or in progress stops and asks him for books."""
        self.assertIn("QUEUE EMPTY", ledger.report(self.q({"status": "published"})))
        self.assertNotIn("QUEUE EMPTY", ledger.report(self.q({"status": "queued"})))
        self.assertNotIn("QUEUE EMPTY", ledger.report(self.q({"status": "in progress"})))

    def test_check_finds_what_is_wrong(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        os.makedirs(os.path.join(tmp, "books", "s0"))
        json.dump({"id": "s0"}, open(os.path.join(tmp, "books", "s0", "book.json"), "w"))
        os.makedirs(os.path.join(tmp, "wip", "stray"))
        json.dump({"id": "stray"}, open(os.path.join(tmp, "wip", "stray", "book.json"), "w"))
        q = self.q({"status": "published"},
                   {"status": "queued", "request": "r9"},                    # no such request
                   {"status": "done"},                                       # not a status
                   {"status": "published"},                                  # published, no book
                   {"status": "queued", "request": ""})                      # no request
        got = "\n".join(ledger.check(q, tmp))
        for want in ("request 'r9' is not in `requests`", "status 'done'", "book.json is missing", "wip/stray: no row",
                     "s0: published but has no time in data/published.json", "s4: no `request`"):
            self.assertIn(want, got)
        bad = self.q(requests=[{"id": "r1", "date": "2026-12-17", "words": "x", "status": "maybe"}])
        self.assertIn("status 'maybe'", "\n".join(ledger.check(bad, tmp)))
        good = self.q({"status": "published"})
        shutil.rmtree(os.path.join(tmp, "wip"))
        os.makedirs(os.path.join(tmp, "data"))
        json.dump({"s0": "2026-12-01T10:00:00Z"}, open(os.path.join(tmp, "data", "published.json"), "w"))
        self.assertEqual(ledger.check(good, tmp), [])

    def test_a_scan_outside_the_archive_is_a_scan(self):
        """`scan`: the address of a scan that is not at the Archive (Boxiana, 2026-12-29)."""
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        self.assertIn("no `ia`", "\n".join(ledger.check(self.q({"status": "queued", "ia": ""}), tmp)))
        row = {"status": "queued", "ia": "", "scan": "https://digital.example.org/1", "order": 1.5}
        self.assertEqual(ledger.check(self.q(row), tmp), [])
        self.assertIn('href="https://digital.example.org/1"', build_site.queue_line(dict(self.q(row)["books"][0], volume=1)))

    def test_queue_lists_show_the_volume_of_a_series_row(self):
        """Tom, 2027-01-02: two volumes looked like one book listed twice; the number was in `series`, which was not read."""
        row = dict(self.q({"status": "queued"})["books"][0], series={"id": "w", "volume": 2, "volumes": 3})
        self.assertIn("(Volume 2)", build_site.queue_line(row))
        self.assertIn("(1900), vol. 2", ledger.report(self.q(row)))

    def test_waiting_book_may_keep_its_wip_folder(self):
        """A book set to `waiting` mid-way keeps wip/<slug>/ and its log."""
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        os.makedirs(os.path.join(tmp, "wip", "s0"))
        json.dump({"id": "s0"}, open(os.path.join(tmp, "wip", "s0", "book.json"), "w"))
        self.assertEqual(ledger.check(self.q({"status": "waiting"}), tmp), [])
        os.makedirs(os.path.join(tmp, "books", "s0"))
        json.dump({"id": "s0"}, open(os.path.join(tmp, "books", "s0", "book.json"), "w"))
        self.assertIn("is in books/", "\n".join(ledger.check(self.q({"status": "waiting"}), tmp)))

    def test_the_real_ledger_is_consistent(self):
        q = ledger.load()
        self.assertEqual(ledger.check(q), [])
        self.assertIn("Open requests from Tom", ledger.report(q))


class SessionMeter(unittest.TestCase):
    """tools/session_meter.py: the context in use and the time elapsed, from an invented transcript."""

    def lines(self, *rows):
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d)
        p = os.path.join(d, "t.jsonl")
        with open(p, "w") as f:
            for r in rows:
                f.write((r if isinstance(r, str) else json.dumps(r)) + "\n")
        return p

    def reply(self, ts, inp, cache=0, out=0, side=False):
        return {"type": "assistant", "isSidechain": side, "timestamp": ts,
                "message": {"usage": {"input_tokens": inp, "cache_read_input_tokens": cache, "cache_creation_input_tokens": 0, "output_tokens": out}}}

    def test_context_is_the_last_main_reply(self):
        p = self.lines({"type": "user", "timestamp": "2026-01-01T10:00:00.000Z"},
                       self.reply("2026-01-01T10:01:00.000Z", 10, 30000, 500),
                       self.reply("2026-01-01T10:30:00.000Z", 5, 900000, 100, side=True),     # a subagent: not counted
                       self.reply("2026-01-01T11:00:00.000Z", 20, 59000, 980),
                       '{"type": "assistant", "message": {"usa')                               # a line being written
        m = session_meter.read(p)
        self.assertEqual((m["tokens"], m["peak"], m["compactions"]), (60000, 60000, 0))
        import datetime
        r = session_meter.report(m, 200000, now=datetime.datetime(2026, 1, 1, 12, 30, tzinfo=datetime.timezone.utc))
        self.assertEqual((r["percent"], r["hours"], r["start"]), (30, 2.5, "2026-01-01 10:00"))

    def test_a_summarized_conversation_is_counted(self):
        p = self.lines(self.reply("2026-01-01T10:00:00.000Z", 0, 150000), self.reply("2026-01-01T10:05:00.000Z", 0, 40000),
                       self.reply("2026-01-01T10:06:00.000Z", 0, 45000))
        self.assertEqual(session_meter.read(p)["compactions"], 1)
        p = self.lines(self.reply("2026-01-01T10:00:00.000Z", 0, 150000), {"type": "system", "subtype": "compact_boundary"},
                       {"type": "user", "isCompactSummary": True}, self.reply("2026-01-01T10:05:00.000Z", 0, 140000))
        self.assertGreaterEqual(session_meter.read(p)["compactions"], 1)

    def test_finds_the_session_and_says_when_it_cannot(self):
        home = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, home)
        self.assertIsNone(session_meter.find_transcript(home, "abc"))
        d = os.path.join(home, ".claude", "projects", "x"); os.makedirs(d)
        for n in ("abc", "other"):
            open(os.path.join(d, n + ".jsonl"), "w").close()
        self.assertTrue(session_meter.find_transcript(home, "abc").endswith("abc.jsonl"))
        self.assertEqual(session_meter.main(["--transcript", os.path.join(home, "none.jsonl")]), 2)
        self.assertEqual(session_meter.window("1000000"), 1000000)
        self.assertEqual(session_meter.window("x"), session_meter.WINDOW)


if __name__ == "__main__":
    unittest.main()


class MovedImages(unittest.TestCase):
    """The compiler moves some images; conservation must follow them (it failed a finished book, 2026-11-19)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.dir = os.path.join(self.tmp, "sample-journey-doe")
        shutil.copytree(SAMPLE, self.dir)
        img = os.path.join(self.dir, "images", "p0007-1.jpg")
        for leaf, old, new in (
                # a plate at the foot of a page whose paragraph runs on to the next page
                ("p0004", "for an hour, while\n", "for an hour, while\n\n[[image: a cart in a ford]]\n[[caption]] The Cart at the Ford.\n"),
                # a captioned frontispiece in the front matter
                ("p0001", "1861\n", "1861\n\n[[image: portrait of a woman]]\n[[caption]] The Author.\n")):
            p = os.path.join(self.dir, "pages", leaf + ".txt")
            t = open(p, encoding="utf-8").read()
            self.assertIn(old, t)
            open(p, "w", encoding="utf-8").write(t.replace(old, new, 1))
            shutil.copy(img, os.path.join(self.dir, "images", leaf + "-1.jpg"))
        c = json.load(open(os.path.join(self.dir, "book.json"), encoding="utf-8"))
        c["frontispiece"] = "p0001-1"
        json.dump(c, open(os.path.join(self.dir, "book.json"), "w", encoding="utf-8"))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_plate_in_paragraph_and_captioned_frontispiece_pass(self):
        book, _ = compile_book.compile_book(self.dir)
        first = next(d for d in book["divisions"] if d["reading"])
        self.assertEqual(first["kind"], "titlepage")       # the picture is on the title page, which is in the editions
        self.assertIn("The Author.", [b.get("caption") for b in first["blocks"]])
        _, report, res = preflight.run(self.dir, skip_epubcheck=True, skip_odt=True)
        self.assertEqual(res["conservation"], [], report)
        self.assertEqual(res["compile"], [], report)

    def test_caption_lost_is_still_caught(self):
        pages = [("p0001", "[[page 1]]\nText.\n[[image: x]]\n[[caption]] A Caption.")]
        book = {"divisions": [{"reading": True, "notes": [], "blocks": [
            {"type": "paragraph", "text": "Text."}, {"type": "image", "caption": "Another Caption."}]}]}
        pc, jc = [], []
        self.assertEqual(preflight.page_streams(pages, captions=pc)[0], preflight.json_streams(book, captions=jc)[0])
        self.assertTrue(preflight.compare(" ".join(sorted(pc)), " ".join(sorted(jc)), "captions"))

    def test_caption_not_after_an_image_stays_in_the_text(self):
        pc = []
        main, _ = preflight.page_streams([("p0001", "[[page 1]]\nText.\n[[caption]] Stray.")], captions=pc)
        self.assertEqual((main.split(), pc), (["Text.", "Stray."], []))

    def test_long_texts_list_each_difference(self):
        a = "".join(f"word{i} " for i in range(12000))
        b = a.replace("word50 ", "", 1).replace("word9000 ", "wurd9000 ", 1)
        items = preflight.compare(a, b, "t")
        self.assertEqual(len(items), 1)                       # two far apart: the first, as before
        items = preflight.compare(a, a.replace("word9000 ", "", 1).replace("word9005 ", "wurd9005 ", 1), "t")
        self.assertEqual(len(items), 2, items)                # close together: each is listed, so a waiver can name one
        self.assertEqual(preflight.compare(a, a, "t"), [])


class SideNotes(unittest.TestCase):
    """Marginal notes (Staunton's Embassy, 2026-11-20): kept in the JSON, left out of the reading editions."""

    def test_convert_plain_and_drop(self):
        s = inline.convert('at [[side: Occasion of the "Embassy."]] the Embassy was')
        self.assertEqual(s, 'at <side>Occasion of the “Embassy.”</side>the Embassy was')
        self.assertEqual(inline.plain(s), "at the Embassy was")
        self.assertEqual(inline.drop_sides(s), "at the Embassy was")
        self.assertEqual(inline.sides(s), ["Occasion of the “Embassy.”"])
        end = inline.convert("He sailed. [[side: <i>Lion</i> sails.]]")
        self.assertEqual((end, inline.drop_sides(end)), ("He sailed.<side><i>Lion</i> sails.</side>", "He sailed."))

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.dir = os.path.join(self.tmp, "sample-journey-doe")
        shutil.copytree(SAMPLE, self.dir)
        p = os.path.join(self.dir, "pages", "p0004.txt")
        t = open(p, encoding="utf-8").read()
        old = "The carrier had promised nothing;"
        self.assertIn(old, t)
        t = t.replace("W<sc>e</sc> left", "[[side: Leaving the town.]] W<sc>e</sc> left", 1)
        open(p, "w", encoding="utf-8").write(t.replace(old, "The [[side: The carrier.]] carrier had promised nothing;", 1))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_json_keeps_editions_drop(self):
        book, _ = compile_book.compile_book(self.dir)
        js = [x for d in book["divisions"] for b in d["blocks"] for s in rh.strings(b) for x in inline.sides(s)]
        self.assertEqual(js, ["Leaving the town.", "The carrier."])
        _, report, res = preflight.run(self.dir, skip_epubcheck=True, skip_odt=True)
        for k in ("conservation", "markup", "stray-markup", "compile"):
            self.assertEqual(res.get(k, []), [], report)
        out = os.path.join(self.tmp, "site")
        build_site.build_book(out, self.dir)
        bdir = os.path.join(out, "books", book["id"])
        html = "".join(open(os.path.join(bdir, f), encoding="utf-8").read() for f in os.listdir(bdir) if f.endswith(".html"))
        self.assertNotIn("Leaving the town", html)
        self.assertIn("The carrier had promised nothing", html)
        odt = zipfile.ZipFile(os.path.join(bdir, book["id"] + ".odt")).read("content.xml").decode("utf-8")
        self.assertNotIn("Leaving the town", odt)
        epub = zipfile.ZipFile(os.path.join(bdir, book["id"] + ".epub"))
        self.assertFalse(any("Leaving the town" in epub.read(n).decode("utf-8", "replace") for n in epub.namelist() if n.endswith(".xhtml")))

    def test_hyphen_join_over_a_side_note(self):
        book, w = comp(["[[page 1]]\n# One\n\nHe was accompa-", "[[page 2]]\n[[cont]][[side: Teneriffe.]] nied by two."])
        self.assertEqual(inline.plain(texts(book)[1]), "He was accompanied by two.")
        self.assertIn("accompa-|nied by two", w[0])               # the word after the join, not the side-note
        tri = preflight.triage_hyphen_joins(w, [("p0001", "x accompanied y")])
        self.assertEqual(tri, ["(and 1 joins giving a word the book prints whole elsewhere: not listed)"])

    def test_lost_side_note_is_caught(self):
        pages = [("p0001", "[[page 1]]\n[[side: A note.]] Text.")]
        ps, js = [], []
        book = {"divisions": [{"reading": True, "notes": [], "blocks": [{"type": "paragraph", "text": "Text."}]}]}
        self.assertEqual(preflight.page_streams(pages, sides=ps)[0].split(), preflight.json_streams(book, sides=js)[0].split())
        self.assertEqual(ps, ["A note."])
        self.assertTrue(preflight.compare(" ".join(ps), " ".join(js), "side-notes"))


class DatingSideNotes(unittest.TestCase):
    """Side-notes giving only the place and date of an entry (Tom, 2026-12-14, Letters from Southern India):
    [[side date: …]] is kept in the JSON as <side kind="date"> and shown by the editions as a line before the entry."""

    def test_convert(self):
        s = inline.convert("[[side date: Poona, 8th Dec.]] We returned [[side: Kali Caves.]] to this place.")
        self.assertEqual(s, '<side kind="date">Poona, 8th Dec.</side>We returned <side>Kali Caves.</side>to this place.')
        self.assertEqual(inline.sides(s), ["Poona, 8th Dec.", "Kali Caves."])
        self.assertEqual(inline.plain(s), "We returned to this place.")
        self.assertEqual(inline.datelines(s), (["Poona, 8th Dec."], "We returned <side>Kali Caves.</side>to this place."))
        self.assertEqual(inline.datelines("Plain."), ([], "Plain."))

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.dir = os.path.join(self.tmp, "sample-journey-doe")
        shutil.copytree(SAMPLE, self.dir)
        p = os.path.join(self.dir, "pages", "p0004.txt")
        t = open(p, encoding="utf-8").read()
        self.assertIn("W<sc>e</sc> left", t)
        open(p, "w", encoding="utf-8").write(t.replace("W<sc>e</sc> left", "[[side date: Quillan, Monday.]] W<sc>e</sc> left", 1))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_editions_show_datelines(self):
        book, _ = compile_book.compile_book(self.dir)
        _, report, res = preflight.run(self.dir, skip_epubcheck=True)
        for k in ("conservation", "markup", "stray-markup", "compile"):
            self.assertEqual(res.get(k, []), [], report)
        out = os.path.join(self.tmp, "site")
        build_site.build_book(out, self.dir)
        bdir = os.path.join(out, "books", book["id"])
        html = "".join(open(os.path.join(bdir, f), encoding="utf-8").read() for f in os.listdir(bdir) if f.endswith(".html"))
        self.assertIn('<p class="dateline">Quillan, Monday.</p>', html)
        odt = zipfile.ZipFile(os.path.join(bdir, book["id"] + ".odt")).read("content.xml").decode("utf-8")
        self.assertIn('text:style-name="Dateline">Quillan, Monday.</text:p>', odt)
        epub = zipfile.ZipFile(os.path.join(bdir, book["id"] + ".epub"))
        self.assertTrue(any('<p class="dateline">Quillan, Monday.</p>' in epub.read(n).decode("utf-8") for n in epub.namelist() if n.endswith(".xhtml")))

    def test_lost_dateline_is_caught(self):
        book = {"divisions": [{"reading": True, "kind": "chapter", "notes": [], "blocks": [
            {"type": "paragraph", "text": '<side kind="date">Monday.</side>Text.'}]}]}
        self.assertEqual(preflight.json_datelines(book), ["Monday."])
        self.assertEqual(preflight.html_datelines('<p class="dateline">Monday.</p><p>Text.</p>'), ["Monday."])
        self.assertEqual(preflight.html_text('<p class="dateline">Monday.</p><p>Text.</p>').split(), ["Text."])
        self.assertTrue(preflight.compare("Monday.", "", "datelines"))

    def test_mid_paragraph_dateline_listed(self):
        items = preflight.check_markup([("p0001", "[[page 1]]\nText [[side date: Monday.]] more.")])
        self.assertTrue(any("not at the start" in i for i in items), items)
        self.assertEqual(preflight.check_markup([("p0001", "[[page 1]]\n[[side date: Monday.]] Text.")]), [])


class LostText(unittest.TestCase):
    """Text lost in the scan (Tom, 2026-11-20): letters inferred from the context are marked in the JSON only
    ([[supplied …]] → <supplied>, plain in the editions); a loss that cannot be inferred is [[gap]] → […] everywhere."""

    def test_convert_and_plain(self):
        s = inline.convert("from the anchorag[[supplied e of]] the Hindostan and [[gap]] by sea")
        self.assertEqual(s, "from the anchorag<supplied>e of</supplied> the Hindostan and <gap>[…]</gap> by sea")
        self.assertEqual(inline.plain(s), "from the anchorage of the Hindostan and […] by sea")

    def test_editions_and_preflight(self):
        tmp = tempfile.mkdtemp()
        try:
            d = os.path.join(tmp, "sample-journey-doe")
            shutil.copytree(SAMPLE, d)
            p = os.path.join(d, "pages", "p0004.txt")
            t = open(p, encoding="utf-8").read()
            old = "The carrier had promised nothing;"
            self.assertIn(old, t)
            open(p, "w", encoding="utf-8").write(t.replace(old, "The car[[supplied rier]] had promised [[gap]] nothing;", 1))
            book, _ = compile_book.compile_book(d)
            js = " ".join(s for dv in book["divisions"] for b in dv["blocks"] for s in rh.strings(b))
            self.assertIn("car<supplied>rier</supplied> had promised <gap>[…]</gap> nothing", js)
            _, report, res = preflight.run(d, skip_epubcheck=True, skip_odt=True)
            for k in ("conservation", "markup", "stray-markup", "compile"):
                self.assertEqual(res.get(k, []), [], report)
            out = os.path.join(tmp, "site")
            build_site.build_book(out, d)
            bdir = os.path.join(out, "books", book["id"])
            html = "".join(open(os.path.join(bdir, f), encoding="utf-8").read() for f in os.listdir(bdir) if f.endswith(".html"))
            self.assertIn("The carrier had promised […] nothing", html)
            self.assertNotIn("supplied", html)
            odt = zipfile.ZipFile(os.path.join(bdir, book["id"] + ".odt")).read("content.xml").decode("utf-8")
            self.assertIn("The carrier had promised […] nothing", odt)
            epub = zipfile.ZipFile(os.path.join(bdir, book["id"] + ".epub"))
            x = "".join(epub.read(n).decode("utf-8") for n in epub.namelist() if n.endswith(".xhtml"))
            self.assertIn("The carrier had promised […] nothing", x)
            self.assertNotIn("supplied", x)
        finally:
            shutil.rmtree(tmp)


class Volumes(unittest.TestCase):
    """A work in several IA items, and leaves bound out of order (Staunton's Embassy, 2026-11-20)."""
    SRC = {"ia_identifier": "vol1", "items": [
        {"ia_identifier": "vol1", "first_leaf": "p1000", "hidden_leaves": [0, 7]},
        {"ia_identifier": "vol2", "first_leaf": "p2000", "hidden_leaves": [0, 24, 25]}]}

    def test_scan_links_per_item(self):
        ctx = rh.Ctx({"source": self.SRC, "pages": [], "divisions": []}, "web", {})
        self.assertEqual(ctx.scan_url("p1068"), "https://archive.org/details/vol1/page/n66/mode/1up")
        self.assertEqual(ctx.scan_url("p2030"), "https://archive.org/details/vol2/page/n27/mode/1up")
        one = rh.Ctx({"source": {"ia_identifier": "x", "hidden_leaves": [0]}, "pages": [], "divisions": []}, "web", {})
        self.assertEqual(one.scan_url("p0005"), "https://archive.org/details/x/page/n4/mode/1up")

    def test_leaf_from_another_copy(self):
        src = dict(self.SRC, extra_leaves={"p2029b": {"ia_identifier": "getty2", "n": 30}})
        ctx = rh.Ctx({"source": src, "pages": [], "divisions": []}, "web", {})
        self.assertEqual(ctx.scan_url("p2029b"), "https://archive.org/details/getty2/page/n30/mode/1up")
        self.assertEqual(ctx.scan_url("p2030"), "https://archive.org/details/vol2/page/n27/mode/1up")
        self.assertEqual(compile_book.page_files_sorted(["p2030.txt", "p2029b.txt", "p2029.txt", "p2029a.txt"]),
                         ["p2029.txt", "p2029a.txt", "p2029b.txt", "p2030.txt"])

    def test_leaf_from_a_copy_that_is_not_at_the_archive(self):
        """Boxiana vol. I (2026-12-29): missing pages from a PDF Tom sent. No scan to link to."""
        ctx = rh.Ctx({"source": dict(self.SRC, extra_leaves={"p2029b": {"what": "another copy"}}), "pages": [], "divisions": []}, "web", {})
        self.assertIsNone(ctx.scan_url("p2029b"))

    def test_leaves_checked_per_item(self):
        items = compile_book.scan_items(self.SRC)
        pages = [(f"p{n:04d}", "") for n in list(range(1001, 1007)) + list(range(1008, 1011)) + list(range(2001, 2024)) + [2026, 2028]]
        self.assertEqual(preflight.check_leaves(pages, items=items), ["p2027: no page file"])

    def test_book_page_lists_every_item(self):
        src = copy.deepcopy(self.SRC)
        src["items"][0]["label"], src["items"][1]["label"] = "Volume I", "Volume II"
        book = {"id": "t", "title": "T", "version": 1, "date": "d", "source": src, "pages": [], "divisions": []}
        x = build_site.book_page(book, {})
        self.assertEqual(x.count("<iframe"), 2)
        self.assertIn("The scan of Volume II at the Internet Archive", x)
        self.assertIn('archive.org/embed/vol2', x)

    def test_leaf_order(self):
        pages = [(f"p{n}", n) for n in (1466, 1467, 1468, 1469, 1470, 1471)]
        out = compile_book.apply_leaf_order(pages, [["p1469", "p1470", "p1467", "p1468"]])
        self.assertEqual([x for x, _ in out], ["p1466", "p1469", "p1470", "p1467", "p1468", "p1471"])
        with self.assertRaises(ValueError):
            compile_book.apply_leaf_order(pages, [["p1469", "p9999"]])


class RunningQuotes(unittest.TestCase):
    """Opening marks repeated at each printed line of a quotation (1797 printing, 2026-11-20)."""

    def test_repeats_removed_and_carried_over_the_page(self):
        pages = [("p0001", '[[page 1]]\nHe wrote, “that the “bar was “crossed,” and that ‘one’ called it “a little damp.”\n\n“In the ab“sence of wind'),
                 ("p0002", "[[page 2]]\n[[cont]][[side: Rio.]] “we lay still.”\n\n“A new paragraph.”")]
        out, ch = running_quotes.process(pages)
        self.assertEqual(out[0][1].split("\n")[1], "He wrote, “that the bar was crossed,” and that ‘one’ called it “a little damp.”")
        self.assertEqual(out[0][1].split("\n")[3], "“In the absence of wind")
        self.assertEqual(out[1][1], "[[page 2]]\n[[cont]][[side: Rio.]] we lay still.”\n\n“A new paragraph.”")
        self.assertEqual(len(ch), 4)

    def test_notes_and_new_paragraphs_untouched(self):
        pages = [("p0001", "[[page 1]]\n“Open quote\n\n[[fn *]] “A note “with marks.")]
        out, ch = running_quotes.process(pages)
        self.assertEqual((out, ch), (pages, []))


class Fallback(unittest.TestCase):
    """Pages the output filter refuses get a machine-OCR draft that a model corrects (tools/ocr_fallback.py)."""

    def test_to_markup(self):
        import ocr_fallback
        raw = "106 A HEAD.\n\nThe first para-\ngraph runs on to twenty-\nThird Street\nhere.\n\n  \nSecond one.\n"
        self.assertEqual(ocr_fallback.to_markup(raw),
                         "[[page ?]]\n\n106 A HEAD.\n\nThe first paragraph runs on to twenty-Third Street here.\n\nSecond one.\n")

    def test_refused_pages_from_the_log(self):
        import ocr_fallback
        d = tempfile.mkdtemp()
        try:
            refusal = "RuntimeError('API Error: Output blocked by content filtering policy')"
            recs = [{"page": "p0001", "cost": 0.1}, {"page": "p0002", "error": refusal}, {"page": "p0003", "error": "timeout"},
                    {"page": "p0004", "error": refusal}, {"page": "p0004", "cost": 0.1}, {"page": "p0005", "error": refusal}]
            open(os.path.join(d, "log.jsonl"), "w").write("\n".join(json.dumps(r) for r in recs) + "\n")
            open(os.path.join(d, "p0005.txt"), "w").write("x")          # already has a draft
            self.assertEqual(ocr_fallback.refused_pages(d), ["p0002"])
        finally:
            shutil.rmtree(d)

    def test_page_lists(self):
        import ocr_model, ocr_fallback
        self.assertEqual(ocr_model.page_numbers("20-22"), [20, 21, 22])
        self.assertEqual(ocr_model.page_numbers("116-118,128"), [116, 117, 118, 128])
        self.assertEqual(ocr_fallback.parse_pages("p0116-p0118,128"), [116, 117, 118, 128])


class Refusal(unittest.TestCase):
    """The output filter's refusal is never retried; corrections mode makes no call for a page with no draft."""

    def setUp(self):
        import ocr_model, judge as jd, audit_sample  # noqa: F401
        self.mods = (ocr_model, jd, audit_sample)
        self.tmp = tempfile.mkdtemp()
        self.calls = 0

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def fake_run(self, *a, **k):
        self.calls += 1
        class R:
            stdout = json.dumps({"is_error": True, "result": "API Error: Output blocked by content filtering policy"})
        return R()

    def patched(self, mod):
        from unittest import mock
        return mock.patch.multiple(mod, time=mock.DEFAULT), mock.patch.object(mod.subprocess, "run", self.fake_run)

    def test_is_refusal(self):
        from refusal import is_refusal
        self.assertTrue(is_refusal("RuntimeError('API Error: Output blocked by content filtering policy')"))
        self.assertFalse(is_refusal("RuntimeError('timeout')"))
        self.assertFalse(is_refusal(None))

    def test_ocr_not_retried(self):
        from types import SimpleNamespace
        ocr = self.mods[0]
        args = SimpleNamespace(out=self.tmp, context_text=None, halves=False, corrections=False, model="opus")
        a, b = self.patched(ocr)
        with a, b:
            rec = ocr.do_page(args, "prompt", os.path.join(self.tmp, "p0001.jpg"))
        self.assertEqual(self.calls, 1)
        self.assertIn("content filtering", rec["error"])

    def test_judge_and_audit_not_retried(self):
        for mod in self.mods[1:]:
            self.calls = 0
            a, b = self.patched(mod)
            with a, b:
                res, info = mod.call("prompt", "opus", self.tmp)
            self.assertIsNone(res)
            self.assertEqual(self.calls, 1, mod.__name__)

    def test_corrections_without_draft_makes_no_call(self):
        from types import SimpleNamespace
        ocr = self.mods[0]
        ctx = os.path.join(self.tmp, "draft"); os.makedirs(ctx)
        args = SimpleNamespace(out=self.tmp, context_text=ctx, halves=False, corrections=True, model="sonnet")
        a, b = self.patched(ocr)
        with a, b:
            rec = ocr.do_page(args, "prompt", os.path.join(self.tmp, "p0002.jpg"))
        self.assertEqual(self.calls, 0)
        self.assertIn("no draft", rec["error"])


class Quarters(unittest.TestCase):
    """A two-column page is sent as the whole page plus each column's two halves, in reading order."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_quarters_geometry_and_prompt(self):
        from PIL import Image
        from types import SimpleNamespace
        from unittest import mock
        import ocr_model
        img = os.path.join(self.tmp, "p0040.jpg")
        Image.new("L", (1000, 2000), 255).save(img)
        q = ocr_model.make_quarters(img, os.path.join(self.tmp, "q"), "p0040")
        self.assertEqual([os.path.basename(x) for x in q], ["p0040-lt.png", "p0040-lb.png", "p0040-rt.png", "p0040-rb.png"])
        sizes = [Image.open(x).size for x in q]
        self.assertEqual(sizes[0], (530, 1120))      # left column with a strip past the middle; top half with overlap
        self.assertEqual(sizes[3], (530, 1120))
        seen = {}

        def fake_run(cmd, **k):
            seen["prompt"] = cmd[2]
            class R:
                stdout = json.dumps({"is_error": False, "result": "[[page 27]]\n\nText.", "usage": {}})
            return R()
        args = SimpleNamespace(out=self.tmp, context_text=None, halves=False, quarters=True, corrections=False, model="opus")
        with mock.patch.object(ocr_model.subprocess, "run", fake_run):
            rec = ocr_model.do_page(args, "prompt", img)
        self.assertNotIn("error", rec)
        p = seen["prompt"]
        self.assertTrue(p.index("p0040-lt.png") < p.index("p0040-lb.png") < p.index("p0040-rt.png") < p.index("p0040-rb.png"))
        self.assertIn("left column to its foot", p)


class Leaves(unittest.TestCase):
    """A leaf with no page file inside the run (a refused draft) is listed; folios alone cannot see it."""

    def test_gap(self):
        pages = [("p0010", "[[page 1]]"), ("p0011", "[[page 2]]"), ("p0014", "[[page 5]]")]
        self.assertEqual(preflight.check_leaves(pages), ["p0012: no page file", "p0013: no page file"])
        self.assertEqual(preflight.check_folios(pages), [])

    def test_none(self):
        self.assertEqual(preflight.check_leaves([("p0001", ""), ("p0002", "")]), [])
        self.assertEqual(preflight.check_leaves([]), [])

    def test_hidden_not_missing(self):
        pages = [("p0006", ""), ("p0009", ""), ("p0011", "")]
        self.assertEqual(preflight.check_leaves(pages, [0, 7, 8, 450]), ["p0010: no page file"])

    def test_enforced(self):
        self.assertEqual(preflight.CHECKS["leaves"][0], "enforce")


class Joins(unittest.TestCase):
    """Review 2026-11-20 (ten books): the "[[cont]] after a closed sentence" half gave 65 alarms, 0 real (pages that
    start flush left go on with the paragraph), so it was dropped; the "missing [[cont]]" half found real ones."""

    def test_cont_after_closed_sentence_not_listed(self):
        pages = [("p0010", "He went home."), ("p0011", "[[cont]] The next day it rained.")]
        self.assertEqual(preflight.check_joins(pages), [])

    def test_missing_cont_still_listed(self):
        pages = [("p0010", "He went home and"), ("p0011", "slept till noon.")]
        self.assertEqual(len(preflight.check_joins(pages)), 1)
        pages = [("p0010", "a hyphen-"), ("p0011", "ated word.")]
        self.assertEqual(len(preflight.check_joins(pages)), 1)


class ImageSplits(unittest.TestCase):
    """Review 2026-11-20: four paragraphs of *South by West* v1 were split in two by an engraving in mid-sentence (no
    `[[cont]]` after the caption); the compiler cannot know, so preflight lists them."""

    def book(self, *blocks):
        return {"divisions": [{"reading": True, "blocks": [dict(b, leaf="p0001") for b in blocks]}]}

    def test_split_listed(self):
        b = self.book({"type": "paragraph", "text": "four cups, but no"}, {"type": "image", "src": "x"},
                      {"type": "paragraph", "text": "saucers; and we"})
        self.assertEqual(len(preflight.check_image_splits(b)), 1)

    def test_title_page_not_listed(self):
        # 2026-11-22: the title page is in the reading editions; a device between "1898" and "copyright, 1898" is no split
        b = self.book({"type": "paragraph", "text": "1898"}, {"type": "image", "src": "x"}, {"type": "paragraph", "text": "copyright, by a. b."})
        self.assertEqual(len(preflight.check_image_splits(b)), 1)
        b["divisions"][0]["kind"] = "titlepage"
        self.assertEqual(preflight.check_image_splits(b), [])

    def test_closed_or_capital_or_verse_not_listed(self):
        b = self.book({"type": "paragraph", "text": "He went home."}, {"type": "image", "src": "x"},
                      {"type": "paragraph", "text": "and then"},
                      {"type": "paragraph", "text": "the song goes"}, {"type": "verse", "lines": []},
                      {"type": "paragraph", "text": "and so on"},
                      {"type": "paragraph", "text": "so far as"}, {"type": "image", "src": "x"},
                      {"type": "paragraph", "text": "The next day"})
        self.assertEqual(preflight.check_image_splits(b), [])

    def test_enforced(self):
        # review after fifteen books (2026-11-20): 10 alarms in three books, 10 real
        self.assertEqual(preflight.CHECKS["image-splits"][0], "enforce")


class CorrectionPage(unittest.TestCase):
    """A correction on an unnumbered page was listed on the book page by its leaf name ("p0013"), which means
    nothing to a reader (*Cruise*, *West Coast*, *From West Africa to Palestine*; open since the review of 2026-11-19)."""

    def test_unnumbered_page_named_by_division(self):
        book = {"divisions": [{"id": "d005", "title": "Contents."}]}
        c = {"leaf": "p0013", "division": "d005", "printed": "Maderia", "corrected": "Madeira"}
        self.assertEqual(build_site.correction_page(book, c, {"p0013": ""}), "Contents, unnumbered page")

    def test_abbreviation_kept(self):
        book = {"divisions": [{"id": "d020", "title": "Publications of J. Griffin & Co.,"}]}
        c = {"leaf": "p0400", "division": "d020", "printed": "x", "corrected": "y"}
        self.assertEqual(build_site.correction_page(book, c, {}), "Publications of J. Griffin & Co., unnumbered page")

    def test_numbered_page_keeps_number(self):
        c = {"leaf": "p0042", "division": "d009", "printed": "a", "corrected": "b"}
        self.assertEqual(build_site.correction_page({"divisions": []}, c, {"p0042": "36"}), "36")


class NoteTail(unittest.TestCase):
    """*My Life in Mongolia and Siberia* (2026-11-20): a footnote with a table and a second paragraph typed on lines
    of their own after `[[fn 1]]`; the compiler set them as body text (caught only by the rendered look)."""

    def test_table_after_note_listed(self):
        pages = [("p0011", "[[page viii]]\nText.[[fnref 1]]\n\n[[fn 1]] Figures for the years.\n| a | 1 |\nMore of the note.\n")]
        items = preflight.check_note_tail(pages)
        self.assertEqual(len(items), 1)
        self.assertIn("p0011", items[0])

    def test_notes_only_pass(self):
        pages = [("p0012", "[[page ix]]\nText.[[fnref *]] More.[[fnref †]]\n\n[[fn *]] One.\n\n[[fn †]] Two.\n"),
                 ("p0013", "[[page x]]\n[[fn cont]] the rest of a note.\n")]
        self.assertEqual(preflight.check_note_tail(pages), [])

    def test_paragraph_opening_with_reference_is_not_a_note(self):
        # *Through Luzon* p0170 (2026-11-28): a quoted letter whose paragraph begins with the note mark.
        pages = [("p0170", "[[page 160]]\n[[fnref *]]“Senores, a letter in Spanish.”\n\nThe text goes on.\n\n[[fn *]] The letter in English.\n")]
        self.assertEqual(preflight.check_note_tail(pages), [])

    def test_body_after_note_still_listed_when_a_paragraph_opens_with_a_reference(self):
        pages = [("p0171", "[[page 161]]\n[[fnref *]]A paragraph.\n\n[[fn *]] The note.\n\nA stray line of the note.\n")]
        self.assertEqual(len(preflight.check_note_tail(pages)), 1)

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["note-tail"][0], "observe")


class OmittedEdges(unittest.TestCase):
    """Review after 125 books: lines above the heading of a division left out of the editions ended the reading
    page before it (*Letters from Jamaica*: a catalogue's address and date after the Appendix), and catalogue
    headings with no divisions entry became reading chapters (*In the Canaries with a Camera*)."""

    DIVS = [{"at": "p0010", "kind": "titlepage"}, {"at": "p0189", "kind": "advertisements"}]

    def test_lines_above_left_out_heading_listed(self):
        pages = [("p0186", "[[page 182]]\n\n# Appendix.\n\nLast proverb.\n"),
                 ("p0189", "[[page ?]]\n\n[[right]] 88 Princes Street,\n\n# Edmonston & Douglas\u2019 List.\n\nA book.\n")]
        items = preflight.check_omitted_edges(pages, self.DIVS)
        self.assertEqual([i.split(":")[0] for i in items], ["p0189"])

    def test_heading_first_not_listed_and_after_left_out_not_listed(self):
        pages = [("p0186", "[[page 182]]\n\n# Appendix.\n\nLast proverb.\n"),
                 ("p0189", "[[page ?]]\n\n# Edmonston & Douglas\u2019 List.\n\n[[right]] 88 Princes Street,\n")]
        self.assertEqual(preflight.check_omitted_edges(pages, self.DIVS), [])
        # a contents page after a left-out half-title: nothing reading is ended
        divs = [{"at": "p0005", "kind": "front"}, {"at": "p0007", "kind": "contents"}]
        pages = [("p0005", "[[page ?]]\n\n# Half-title\n"), ("p0007", "[[page ?]]\n[[image: band]]\n# Contents.\n")]
        self.assertEqual(preflight.check_omitted_edges(pages, divs), [])

    def test_ornament_above_heading_not_listed(self):
        pages = [("p0186", "[[page 182]]\n\n# Appendix.\n\nLast proverb.\n"),
                 ("p0189", "[[page ?]]\n[[image: a head-piece]]\n\n# List of Works.\n\nA book.\n")]
        self.assertEqual(preflight.check_omitted_edges(pages, self.DIVS, {"p0189-1"}), [])
        self.assertEqual(len(preflight.check_omitted_edges(pages, self.DIVS)), 1)

    def test_unlisted_heading_in_catalogue_listed(self):
        pages = [("p0189", "[[page ?]]\n\n# List of Works.\n\nA book.\n"),
                 ("p0200", "[[page 12]]\n\n# Part II.\u2014Fiction.\n\nA novel.\n")]
        items = preflight.check_omitted_edges(pages, self.DIVS)
        self.assertEqual([i.split(":")[0] for i in items], ["p0200"])
        divs = self.DIVS + [{"at": "p0200", "kind": "advertisements"}]
        self.assertEqual(preflight.check_omitted_edges(pages, divs), [])

    def test_picture_in_head_title_after_title_page_listed(self):
        # *Untrodden Paths in Roumania* (2026-11-29): a head-piece drawing under the book's title printed above
        # Chapter I (kind front, left out) was lost from every edition; only the rendered look saw it.
        divs = [{"at": "p0009", "kind": "titlepage"}, {"at": "p0023", "kind": "front", "n": 1}]
        pages = [("p0009", "[[page ?]]\n\n[[center]] A Title\n"),
                 ("p0023", "[[page ?]]\n\n# A Title.\n\n[[image: huts by a river]]\n[[caption]] Huts\n\n# Chapter I.\n\nText.\n")]
        items = preflight.check_omitted_edges(pages, divs)
        self.assertEqual(len(items), 1)
        self.assertTrue(items[0].startswith("p0023") and "picture" in items[0])
        # after the chapter heading it is read: not listed
        pages[1] = ("p0023", "[[page ?]]\n\n# A Title.\n\n# Chapter I.\n\n[[image: huts by a river]]\n\nText.\n")
        self.assertEqual(preflight.check_omitted_edges(pages, divs), [])
        # an ornament there opens the chapter (compile_book): not listed
        pages[1] = ("p0023", "[[page ?]]\n\n# A Title.\n\n[[image: a band of leaves]]\n\n# Chapter I.\n\nText.\n")
        self.assertEqual(preflight.check_omitted_edges(pages, divs, {"p0023-1"}), [])

    def test_plate_after_half_title_in_body_listed_once(self):
        # *Polar Gleams* (2026-12-02): a half-title before a late chapter (kind front, left out) with the chapter's
        # portrait bound two leaves later: preflight crashed (IndexError on the later leaf, which has no heading).
        # The plate is in no edition: listed once, as a plate inside a left-out division; `frontispiece` brings it in.
        divs = [{"at": "p0009", "kind": "titlepage"}, {"at": "p0241", "kind": "front", "title": "Half-title"}]
        pages = [("p0009", "[[page ?]]\n\n[[center]] A Title\n"),
                 ("p0240", "[[page 182]]\n\nText.\n"),
                 ("p0241", "[[page ?]]\n\n# A Letter.\n"),
                 ("p0244", "[[page ?]]\n[[image: a portrait]]\n[[caption]] F. G. Jackson.\n"),
                 ("p0245", "[[page 185]]\n# Chapter XII\n\nText.\n")]
        items = preflight.check_omitted_edges(pages, divs)
        self.assertEqual([i.split(":")[0] for i in items], ["p0244"])
        self.assertEqual(preflight.check_omitted_edges(pages, divs, frontispiece=["p0244-1"]), [])

    def test_plate_bound_after_the_index_listed(self):
        # *A Summer Ride through Western Tibet* (2026-12-16): the folding map, a leaf of pictures only bound after
        # the index (kind index, left out), was in no edition; the check passed over pictures in an index.
        divs = [{"at": "p0012", "kind": "titlepage"}, {"at": "p0443", "kind": "index"}]
        pages = [("p0012", "[[page ?]]\n\n[[center]] A Title\n"),
                 ("p0443", "[[page 338]]\n\n# Index\n\nAbruguma, 152\n"),
                 ("p0446", "[[page 341]]\n\nZoji La, 15\n"),
                 ("p0448", "[[page ?]]\n[[image: a folding map]]\n[[caption]] Map.\n")]
        items = preflight.check_omitted_edges(pages, divs)
        self.assertEqual([i.split(":")[0] for i in items], ["p0448"])
        divs.append({"at": "p0448", "kind": "back", "title": "Map", "reading": True})
        self.assertEqual(preflight.check_omitted_edges(pages, divs), [])
        # a map bound before Chapter I inside the contents, read after the chapter's first page by `leaf_order`
        # (*Across America and Asia*): listed in binding order, not in reading order
        divs = [{"at": "p0010", "kind": "titlepage"}, {"at": "p0020", "kind": "contents"}]
        pages2 = [("p0010", "[[page ?]]\n\n[[center]] A Title\n"), ("p0020", "[[page ?]]\n# Contents.\n\nChapter I, 1\n"),
                  ("p0028", "[[page ?]]\n[[image: a map]]\n[[caption]] Map.\n"), ("p0031", "[[page 1]]\n# Chapter I.\n\nText.\n")]
        self.assertEqual(len(preflight.check_omitted_edges(pages2, divs)), 1)
        self.assertEqual(preflight.check_omitted_edges(compile_book.apply_leaf_order(pages2, [["p0031", "p0028"]]), divs), [])
        # a picture inside the publishers' advertisements is left out with them: not listed
        divs = [{"at": "p0012", "kind": "titlepage"}, {"at": "p0450", "kind": "advertisements"}]
        pages = [pages[0], ("p0450", "[[page ?]]\n\n# New Works.\n\nA book.\n"),
                 ("p0451", "[[page ?]]\n[[image: a publisher's sample plate]]\n[[caption]] From a new book.\n")]
        self.assertEqual(preflight.check_omitted_edges(pages, divs), [])

    def test_plate_leaf_inside_left_out_list_listed(self):
        # *Wanderings in a Wild Country* (2026-11-29), *Clark* and *Whittingham* before it: a folding map bound after
        # the list of illustrations falls into that division and is in no edition; only the rendered looks saw it.
        divs = [{"at": "p0009", "kind": "titlepage"}, {"at": "p0016", "kind": "illustrations"}]
        pages = [("p0009", "[[page ?]]\n\n[[center]] A Title\n"),
                 ("p0016", "[[page ?]]\n# List of Illustrations.\n\nA Hut <pref>9</pref>\n"),
                 ("p0019", "[[page ?]]\n\n[[image: folding map of an island]]\n"),
                 ("p0021", "[[page 1]]\n\n# Chapter I.\n\n[[image: a canoe]]\n[[caption]] A Canoe.\n\nText.\n")]
        items = preflight.check_omitted_edges(pages, divs)
        self.assertEqual([i.split(":")[0] for i in items], ["p0019"])
        # a reading division of its own, or the frontispiece list, brings it in: not listed
        self.assertEqual(preflight.check_omitted_edges(pages, divs + [{"at": "p0019", "kind": "front", "title": "Map", "reading": True}]), [])
        self.assertEqual(preflight.check_omitted_edges(pages, divs, frontispiece=["p0019-1"]), [])
        # a picture printed on a later page of the list, among its entries, is the known case (said in
        # omitted_from_reading: *Present-Day Japan*): not listed
        pages[2] = ("p0019", "[[page xii]]\nA Castle <pref>305</pref>\n\n[[image: a helmet]]\n[[caption]] A Helmet.\n")
        self.assertEqual(preflight.check_omitted_edges(pages, divs), [])
        # a picture alone on a leaf of the advertisements or the index (a back cover, an ornament) is not listed
        tail = [{"at": "p0009", "kind": "titlepage"}, {"at": "p0300", "kind": "advertisements"}]
        self.assertEqual(preflight.check_omitted_edges([("p0009", "[[page ?]]\n[[center]] A Title\n"),
            ("p0300", "[[page ?]]\n# List of Books.\n\nA book.\n"), ("p0310", "[[page ?]]\n[[image: back cover]]\n")], tail), [])
        # a picture printed on the list's own page is the known case (said in omitted_from_reading): not listed
        pages[1] = ("p0016", "[[page ?]]\n# List of Illustrations.\n\n[[image: a band]]\n\nA Hut <pref>9</pref>\n")
        pages[2] = ("p0019", "[[page ?]]\n[[blank]]\n")
        self.assertEqual(preflight.check_omitted_edges(pages, divs), [])

    def test_picture_in_front_matter_before_title_page_not_listed(self):
        # a frontispiece or a picture on a half-title before the title page is the usual case: not listed
        divs = [{"at": "p0005", "kind": "front"}, {"at": "p0009", "kind": "titlepage"}]
        pages = [("p0005", "[[page ?]]\n\n# Half-title\n\n[[image: a palace]]\n"), ("p0009", "[[page ?]]\n\n[[center]] A Title\n")]
        self.assertEqual(preflight.check_omitted_edges(pages, divs), [])

    def test_front_advertisements_do_not_reach_the_chapters(self):
        divs = [{"at": "p0013", "kind": "advertisements"}, {"at": "p0021", "kind": "contents"}]
        pages = [("p0013", "[[page ?]]\n# Books.\n"), ("p0021", "[[page ?]]\n# Contents\n"), ("p0027", "[[page 1]]\n# I\n\nText.\n")]
        self.assertEqual(preflight.check_omitted_edges(pages, divs), [])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["omitted-edges"][0], "observe")


class RunningHeads(unittest.TestCase):
    """*Fair Lusitania* (2026-11-27): the contents' running head typed as "# Contents." on its later pages."""

    def test_running_head_listed(self):
        pages = [("p0009", "[[page v]]\n\n# Contents.\n\n# Chapter I.\n\nA Start . . . 1\n"),
                 ("p0010", "[[page vi]]\n\n# Contents.\n\nThe Road . . . 40\n"),
                 ("p0011", "[[page 1]]\n\n# Chapter I.\n\nText.\n")]
        items = preflight.check_running_heads(pages, [{"at": "p0009", "kind": "contents"}])
        self.assertEqual(len(items), 1)
        self.assertTrue(items[0].startswith("p0010:"))

    def test_same_title_mid_page_and_ads_not_listed(self):
        pages = [("p0292", "[[page 288]]\n\n[[cont]]text.\n\n## Addressed to my Sister.\n\nDear Miss.\n"),
                 ("p0293", "[[page 289]]\n\n[[cont]]text.\n\n## Addressed to my Sister.\n\nMany thanks.\n"),
                 ("p0300", "[[page 1]]\n\n## Cheap Popular Novels.\n\nBy Walter Besant.\n"),
                 ("p0301", "[[page 2]]\n\n## Cheap Popular Novels.\n\nBy Hall Caine.\n")]
        self.assertEqual(preflight.check_running_heads(pages, [{"at": "p0300", "kind": "advertisements"}]), [])


class ImageBeforeHeading(unittest.TestCase):
    """*Present-Day Japan* (2026-11-22): a picture printed above "CHAPTER I" fell into the division before."""

    def test_picture_above_heading_listed(self):
        pages = [("p0025", "[[page 1]]\n[[image: a junk]]\n[[caption]] A Junk.\n\n# Chapter I\n\nOUR first glimpse.\n"),
                 ("p0026", "[[page 2]]\n# Chapter II\n\n[[image: a boat]]\n[[caption]] A Boat.\n\nText.\n"),
                 ("p0027", "[[page 3]]\n[[image: a band of leaves]]\n# Chapter III\n\nText.\n")]
        items = preflight.check_image_before_heading(pages, {"p0027-1"})
        self.assertEqual([i.split(":")[0] for i in items], ["p0025"])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["image-before-heading"][0], "observe")


class CaptionTail(unittest.TestCase):
    """*Uganda for a Holiday* (2026-11-21): a plate's cross-reference ("[See page 107.") typed as a `[[right]]` line
    after the caption became a paragraph that the next page's `[[cont]]` joined, so text was right-aligned under the
    picture; *Argentine Plains* the same with "To face p. N" lines. Only the rendered look saw it."""

    def test_line_after_caption_listed(self):
        pages = [("p0118", "[[page ?]]\n[[image: men]]\n[[caption]] Kikuyu Station.\n\n[[right]] [<i>See</i> page <pref>107</pref>.\n"),
                 ("p0119", "[[page 79]]\n[[cont]]zebras in thousands.\n"),
                 ("p0120", "[[page ?]]\n[[image: a lake]]\n[[caption]] The Lake.\nTo face p. 80.\n")]
        items = preflight.check_caption_tail(pages)
        self.assertEqual([i.split(":")[0] for i in items], ["p0118", "p0120"])

    def test_caption_then_picture_or_text_pass(self):
        pages = [("p0140", "[[page ?]]\n[[image: a street]]\n[[caption]] Nairobi.\n[[image: a lake]]\n[[caption]] Lake Naivasha. [<i>See</i> page <pref>115</pref>.\n"),
                 ("p0141", "[[page 9]]\n[[image: a hut]]\n[[caption]] A hut.\n\nThe road went on for many miles through the long grass, and we saw no one.\n")]
        self.assertEqual(preflight.check_caption_tail(pages), [])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["caption-tail"][0], "observe")


class ImageTitles(unittest.TestCase):
    """*To the Golden East* (2026-11-29): nine pen sketches whose hand-lettered titles the draft put in the picture's
    description, with no `[[caption]]`; the crops left the titles out, so they were in no edition. Invented text."""

    def test_lettered_title_without_caption_listed(self):
        pages = [("p0454", "[[page ?]]\n[[image: pen drawing of a man with a staff, hand-lettered beneath “A Pilgrim”]]\n"),
                 ("p0386", "[[page ?]]\n\n[[image: Pen drawing of a boat, with the title “A River Boat.”]]\n\nThe text goes on.\n")]
        items = preflight.check_image_titles(pages)
        self.assertEqual([i.split(":")[0] for i in items], ["p0454", "p0386"])

    def test_captioned_or_plain_pictures_pass(self):
        pages = [("p0072", "[[page ?]]\n[[image: Pen drawing of a porter, hand-lettered title below]]\n[[caption]] A Porter\n"),
                 ("p0090", "[[page ?]]\n[[image: a photograph of a street with shops]]\n")]
        self.assertEqual(preflight.check_image_titles(pages), [])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["image-titles"][0], "observe")


class LineBreaks(unittest.TestCase):
    """*Five Months in Labrador* p0029 (2026-11-27): “had a glimpse of two or” / “three half naked beings” on two lines
    with no blank line between, so the compiler made two paragraphs; only the rendered look saw it. Invented text."""

    def test_stray_break_listed(self):
        pages = [("p0029", "[[page 25]]\n[[cont]]the captain had a glimpse of two or\nthree men rushing from the cabin.\n\nNext day we sailed.\n")]
        items = preflight.check_line_breaks(pages)
        self.assertEqual(len(items), 1, items)
        self.assertIn("p0029", items[0])

    def test_verse_tables_and_sentences_pass(self):
        pages = [("p0030", "[[page 26]]\n<verse>\nThe sea is wide\nand deep and blue\n</verse>\n\n| Salt | hhds. |\n| oil | 50 |\n\nWe sailed.\nthen came the storm.\n\n[[center]] By\n[[center]] the author\n")]
        self.assertEqual(preflight.check_line_breaks(pages), [])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["line-breaks"][0], "observe")


class SiteText(unittest.TestCase):
    """*West Coast of Africa* (2026-11-20): contents titles written by hand in book.json kept straight apostrophes,
    which reached the site and the EPUB nav; the text checks read only the page files."""

    def test_straight_quotes_in_book_json_listed(self):
        cfg = {"title": "A Book", "summary": ["He said \"no\"."], "notes_on_text": ["The book's title"],
               "divisions": [{"at": "p0015", "toc_title": "Chapter I. A Missionary's Funeral"}],
               "toc_entries": [{"at": "p0020", "title": "May 1872: Lagos"}]}
        items = preflight.check_site_text(cfg)
        self.assertEqual(len(items), 4)  # both marks of "no" count
        self.assertTrue(any("p0015" in i for i in items))

    def test_every_quote_in_a_field_listed(self):
        self.assertEqual(len(preflight.check_site_text({"summary": "The Sun's and the Rajah's"})), 2)

    def test_tags_in_book_json_listed(self):
        """*From Saranac to the Marquesas* (2026-11-30): `<i>Casco</i>` in the summary showed its tags on the book page."""
        cfg = {"title": "A Book", "summary": "On the yacht <i>Casco</i> in 1888.",
               "toc_entries": [{"at": "p0020", "title": "Notes [[corr a|b]]"}]}
        items = preflight.check_site_tags(cfg)
        self.assertEqual(len(items), 3)
        self.assertEqual(preflight.check_site_tags({"summary": "A yacht, 3 < 4 > 2, and “Casco”."}), [])

    def test_curly_quotes_pass(self):
        cfg = {"title": "A Book", "summary": "The book’s “title”.", "omitted_from_reading": "All in the JSON."}
        self.assertEqual(preflight.check_site_text(cfg), [])

    def test_enforced(self):
        # review after twenty books (2026-11-20): 7 alarms in three books, 7 real; the other books none
        self.assertEqual(preflight.CHECKS["site-text"][0], "enforce")


class Accents(unittest.TestCase):
    """*Land of the North Wind* (2026-11-20): 23 words spelled with different accents in different places, 35 pages
    misread; found only by a hand-made list. Review after twenty books: preflight lists such groups."""

    def test_variant_groups_listed(self):
        pages = [("p0010", "The village of Kuhrúd lay *below* the pass."), ("p0011", "We left Kuhrud at dawn; the café."),
                 ("p0012", "[[corr Tehrán|Tehran]] and Tehran."), ("p0013", "A colossál statue, a colossal one.")]
        items = preflight.check_accents(pages)
        self.assertEqual(len(items), 2)
        self.assertTrue(items[0].startswith("colossal: colossal (p0013); colossál (p0013)"))
        self.assertIn("kuhrud (p0011); kuhrúd (p0010)", items[1])

    def test_consistent_or_unaccented_not_listed(self):
        pages = [("p0001", "The café and the café; a cafe-chantant."), ("p0002", "Plain words only, Words.")]
        # "cafe" (from the hyphened compound) against "café" is a real variant group
        self.assertEqual(len(preflight.check_accents(pages)), 1)
        self.assertEqual(preflight.check_accents([("p0001", "Saké and saké. Words and WORDS.")]), [])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["accents"][0], "observe")
        self.assertEqual(preflight.CHECKS["cover"][0], "enforce")


class Misprints(unittest.TestCase):
    """*Trans-Caspia* “we ean not” (a reader, issue #100, 2026-11-21): a printed turned letter copied faithfully by
    every stage and never marked. Preflight lists such forms of common words."""

    def test_listed(self):
        pages = [("p0001", "We ean not go; tbe road is shut, aud it rains."), ("p0002", "All is well <i>iu</i> here.")]
        items = preflight.check_misprints(pages)
        self.assertEqual([i.split(":")[0] for i in items], ["p0001", "p0001", "p0001", "p0002"])
        self.assertIn("“ean”", items[0])

    def test_marked_or_real_words_not_listed(self):
        pages = [("p0001", "We [[corr ean|can]] not; the tide; Kiushiu and Tean; audible; [[page 12]] and."),
                 ("p0002", "[[image: tbe house]] The house of Aud; M<sc>c</sc>L<sc>ean</sc>.")]
        self.assertEqual(preflight.check_misprints(pages), [])

    def test_bridal_forms(self):
        """*The Bridal and the Bridle* (2026-11-22): “iustead”, “wc”, “ofl ive” printed, found only by the spot-read."""
        pages = [("p0101", "far when, iustead of his overtaking us, wc met him"), ("p0224", "a brazier ofl ive coals")]
        self.assertEqual(len(preflight.check_misprints(pages)), 3)

    def test_th_for_the(self):
        """*Cordillera and Pampa* “depôt of th Pacific” (a reader, issue #169) and *The Bridal and the Bridle* “was th
        response”: a letter dropped at a line end. “4<sup>th</sup>” and “th’” (dialect) are not listed."""
        pages = [("p0017", "the depôt of th Pacific coast"), ("p0097", "was th response"),
                 ("p0041", "on the 4<sup>th</sup> of May, the 21th day; 5 th. Wi’ th’ lads")]
        self.assertEqual([i.split(":")[0] for i in preflight.check_misprints(pages)], ["p0017", "p0097"])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["misprints"][0], "observe")


class TableCorr(unittest.TestCase):
    """*Argentine Plains* p0028 (2026-11-21): a printer's error marked [[corr a|b]] in a table cell (the list of
    illustrations) was split at the | of the mark, so the markup showed in the editions."""

    def test_corr_inside_a_cell_stays_whole(self):
        _, _, blocks = compile_book.parse_page("| [[corr Entensibilty|Extensibility]] of a Body | <pref>18</pref> |\n| Plain | 2 |", "p0001")
        rows = [b for b in blocks if b["t"] == "table"][0]["rows"]
        self.assertEqual(rows[0], ["[[corr Entensibilty|Extensibility]] of a Body", "<pref>18</pref>"])
        self.assertEqual(rows[1], ["Plain", "2"])


class MissingStop(unittest.TestCase):
    """*The Golden Dagon* p. 7 “hard work and privation His orders” (a reader, issue #117, 2026-11-21): a full stop
    left out in print, copied faithfully by every stage and never marked. Preflight lists a sentence-opening word
    after a lower-case word with no stop between."""

    def test_listed(self):
        pages = [("p0001", "A season of privation His orders were plain.\n\nWe sat till midnight It was late."),
                 ("p0002", "[[cont]]all day There we stayed.")]
        items = preflight.check_missing_stop(pages)
        self.assertEqual([i.split(":")[0] for i in items], ["p0001", "p0001", "p0002"])
        self.assertIn("privation His", items[0])

    def test_marked_or_set_apart_not_listed(self):
        pages = [("p0001", "of [[corr privation|privation.]] His orders; <i>sur la mer The</i> x; the story. It was; thank God that He has given; the veil of His protection."),
                 ("p0002", "<verse>\nO for a lodge in some vast wilderness\nThe boundless contiguity of shade\n</verse>"),
                 ("p0003", "| a field | The house |\n# Chapter the First The end\n[[image: a field The house]]")]
        self.assertEqual(preflight.check_missing_stop(pages), [])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["missing-stop"][0], "observe")


class InvisibleCharacters(unittest.TestCase):
    """*The Antipodes and Round the World* v2 (2026-12-05): a judge returned “Mac\u00adDonnell” with a soft hyphen,
    invisible in the editions; preflight lists such characters (review after 188 books, 2026-12-07). Invented text."""

    def test_listed(self):
        pages = [("p0001", "[[page 1]]\nMr. Mac\u00adDonnell came.\n\nA\u200bB and \ufeffC; x\u00a0y")]
        items = preflight.check_invisible(pages)
        self.assertEqual(len(items), 4)
        self.assertIn("SOFT HYPHEN", items[0])

    def test_not_listed(self):
        pages = [("p0001", "[[page 1]]\nPlain text, with\ttab and “quotes” — and é, ā, ſ.\n")]
        self.assertEqual(preflight.check_invisible(pages), [])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["invisible"][0], "observe")


class AfterBlock(unittest.TestCase):
    """Spot-reads of *Travels in the Sandwich and Society Islands*, *Our Journey Around the World* and *The Footpath
    and Highway* found 8, 10 and 25 paragraphs running on after a verse without `[[cont]]`; preflight lists a paragraph
    after a block that starts in lower case (review after 188 books, 2026-12-07). Invented text."""

    def test_listed(self):
        pages = [("p0001", "[[page 1]]\nHe sang:\n\n<verse>\nCome away\n</verse>\n\nand we went.\n\n<blockquote>\nA note.\n</blockquote>"),
                 ("p0002", "[[page 2]]\n\nwhich he wrote.")]
        items = preflight.check_after_block(pages)
        self.assertEqual([i.split(":")[0] for i in items], ["p0001", "p0002"])

    def test_not_listed(self):
        pages = [("p0001", "[[page 1]]\n<verse>\nCome away\n</verse>\n\n[[cont]]and we went.\n\n<verse>\nGo\n</verse>\n\nThen we rode.\n\nand a plain line.")]
        self.assertEqual(preflight.check_after_block(pages), [])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["after-block"][0], "observe")


class ClosedCompounds(unittest.TestCase):
    """*From Hong-Kong to the Himalayas* (2026-12-07): three compounds split at a line end were typed closed up
    (“sightseeing”) where the book prints them hyphenated in mid-line. Invented text."""

    def test_listed(self):
        pages = [("p0001", "[[page 1]]\nWe went sight-seeing at noon.\n\nNo sightseeing in the heat."),
                 ("p0002", "[[page 2]]\nA sightseeing party; a by-gone age; Sightseeing in capitals; more sight-seeing.")]
        items = preflight.check_closed_compounds(pages)
        self.assertEqual([i.split(":")[0] for i in items], ["p0001", "p0002"])

    def test_not_listed(self):
        pages = [("p0001", "[[page 1]]\nWe went sight-seeing.\n\n[[image: a sightseeing party]]\n\nA [[corr sight-seing|sight-seeing]] day; bygone days.")]
        self.assertEqual(preflight.check_closed_compounds(pages), [])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["closed-compounds"][0], "observe")


class DoubledWords(unittest.TestCase):
    """*A Journey to Marocco* (2026-11-28): seven words repeated across a line end (“of | of”), copied by every stage
    and listed by no check; a spot-read's regex sweep found them. Preflight lists a word repeated with nothing
    between, on a page or across a page join (review after 135 books)."""

    def test_listed(self):
        pages = [("p0001", "We went to the the town.\n\nIt was of\nof no use, and we left"),
                 ("p0002", "[[cont]]left at once, as In in the morning.")]
        items = preflight.check_doubled_words(pages)
        self.assertEqual([i.split(":")[0] for i in items], ["p0001", "p0001", "p0002", "p0002"])
        self.assertIn("“the the”", items[0])

    def test_not_listed(self):
        pages = [("p0001", "He had had enough; that that was so; [[corr of of|of]] it; <i>bon bon</i> and a lamp. Lamp"),
                 ("p0002", "<verse>\nCome, come away\n</verse>\n\n| a | a |\n[[image: a a picture]] [[fnref *]] [[fnref * again]]"),
                 ("p0003", "Kow-tow, tow-path; [[page 12]] 12 men"),
                 ("p0004", "[[cont]]a new page")]
        self.assertEqual(preflight.check_doubled_words(pages), [])

    def test_catchwords_at_page_joins(self):
        """*History of London* vol. 1 (1766 printing, 2026-12-22): 23 catchwords typed as the page's last word, of which the
        check listed one: a side-note after [[cont]], notes at the page foot, and italics hid the rest."""
        pages = [("p0001", "[[page 1]]\n\nhis harbour[[fnref a]], which, it appears from\n\n[[fn a]] Various names."),
                 ("p0002", "[[page 2]]\n\n[[cont]][[side: A. D. 49.]] from <i>Tacitus</i>, and shall have and may peace-"),
                 ("p0003", "[[page 3]]\n\n[[cont]][[side: Tolls.]] peaceably hold them, by a mis-"),
                 ("p0004", "[[page 4]]\n\n[[cont]] a mistimed seizure. <i>Liberties confirmed</i>"),
                 ("p0005", "[[page 5]]\n\n[[cont]]<i>confirmed in parliament.</i> To all his subjects, &c. greeting."),
                 ("p0006", "[[page 6]]\n\n[[cont]][[side: A. D. 1197.]] greeting. Know ye all")]
        items = preflight.check_doubled_words(pages)
        self.assertEqual([i.split(":")[0] for i in items], ["p0002", "p0003", "p0004", "p0005", "p0006"])

    def test_page_joins_not_listed(self):
        pages = [("p0001", "[[page 1]]\n\nthe ways of gov-\n\n[[fn a]] A note of the"),
                 ("p0002", "[[page 2]]\n\n[[cont]]ernment were the best he had"),
                 ("p0003", "[[page 3]]\n\n[[cont]][[side: Had.]] had there.\n\n| the last | row |"),
                 ("p0004", "[[page 4]]\n\n[[cont]]row on, and then"),
                 ("p0005", "[[page 5]]\n\nThen a new paragraph.")]
        self.assertEqual(preflight.check_doubled_words(pages), [])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["doubled-words"][0], "observe")


class ItalicFigures(unittest.TestCase):
    """Review after 215 books: ordinals typed wholly in italics where the print has upright figures (“<i>26th</i>” for
    26<i>th</i>; *Letters from Egypt and Syria*, 3 errors of its re-transcription check). Preflight lists them."""

    def test_listed(self):
        pages = [("p0001", "on the <i>26th</i>, and the <i>8vo</i> edition"), ("p0002", "the 27<i>th</i> and <i>27th of May</i>")]
        items = preflight.check_italic_figures(pages)
        self.assertEqual([i.split(":")[0] for i in items], ["p0001", "p0001"])
        self.assertIn("“26th”", items[0])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["italic-figures"][0], "observe")


class RareForms(unittest.TestCase):
    """Review after forty books: 15 printed misprints in 11 books (“hnndred”, “numher”, “entranee”), none marked;
    the collection itself serves as the dictionary."""

    def test_listed_against_corpus(self):
        import collections
        corpus = collections.Counter({"hundred": 50, "number": 45, "the": 900, "fell": 3})
        pages = [("p0001", "Five hnndred men and a large numher of boats."),
                 ("p0002", "[[cont]][[side: A note.]] numher fell; <i>hnndred</i> and [[corr numher|number]] and the hnn-")]
        items = preflight.check_rare_forms(pages, corpus)
        self.assertEqual([i.split(":")[0] for i in items], ["p0001", "p0001"])
        self.assertIn("“hnndred” — “hundred”", items[0])

    def test_common_or_far_words_not_listed(self):
        import collections
        corpus = collections.Counter({"hundred": 50, "hnndred": 5, "tea": 100})
        self.assertEqual(preflight.check_rare_forms([("p0001", "A hnndred cups; a zebra.")], corpus), [])
        self.assertEqual(preflight.CHECKS["rare-forms"][0], "observe")

    def test_dropped_or_transposed_letter_listed(self):
        """Review after fifty-five books: *Scouting for Stanley* printed “vegtables”, “Christain”, “themsleves”."""
        import collections
        corpus = collections.Counter({"vegetables": 60, "themselves": 80, "garden": 70, "gardn": 0})
        pages = [("p0010", "Fresh vegtables for themsleves; a fine garden."),
                 ("p0011", "Then Kiwanjo came, and the cat.")]
        items = preflight.check_rare_forms(pages, corpus)
        self.assertEqual([i.split(":")[0] for i in items], ["p0010", "p0010"])
        self.assertIn("“vegtables” — “vegetables”", items[0])
        self.assertIn("transposed", items[1])

    def test_edit_needs_a_rare_long_word(self):
        import collections
        corpus = collections.Counter({"vegetables": 60, "vegtables": 3, "cats": 100})
        self.assertEqual(preflight.check_rare_forms([("p0001", "Vegtables and cts here.")], corpus), [])


class Contents(unittest.TestCase):
    """Contents decided book by book (Tom, 2026-11-19): full summaries, entries inside a division, parts."""
    LONG = "The Start—" + "A Very Long Morning on the Road—" * 3 + "The Inn"

    def test_subtitles_all(self):
        pages = [f"# Chapter I.\n\n[[subtitle]] {self.LONG}\n\nText one.", "# Chapter II.\n\n[[subtitle]] The River\n\nText two."]
        book, w = comp(pages)
        self.assertEqual([d["title"] for d in book["divisions"]], ["Chapter I", "Chapter II. The River"])
        self.assertNotIn("toc_title", book["divisions"][0])
        book, w = comp(pages, toc={"subtitles": "all"})
        d1, d2 = book["divisions"]
        self.assertEqual(d1["title"], "Chapter I")                     # pager and page title stay short
        self.assertEqual(d1["toc_title"], "Chapter I. " + self.LONG)
        self.assertEqual(d2["title"], "Chapter II")                    # short summaries too: titles alike (2026-11-21)
        self.assertEqual(d2["toc_title"], "Chapter II. The River")
        self.assertEqual([n[0] for n in rh.toc_tree(book)], ["Chapter I. " + self.LONG, "Chapter II. The River"])

    def test_question_heading_with_subtitle(self):
        # “Are the Japanese Topsy-Turvy?. Two Comic Incidents” (*Lotos-Time in Japan*, 2026-11-30: rendered look)
        pages = ["# Are They Topsy-Turvy?\n\n[[subtitle]] Two Comic Incidents\n\nText.", "# Chapter II.\n\n[[subtitle]] The River\n\nMore."]
        book, _ = comp(pages, toc={"subtitles": "all"})
        self.assertEqual([n[0] for n in rh.toc_tree(book)], ["Are They Topsy-Turvy? Two Comic Incidents", "Chapter II. The River"])
        book, _ = comp(pages)
        self.assertEqual(book["divisions"][0]["title"], "Are They Topsy-Turvy? Two Comic Incidents")

    def test_toc_title_in_divisions(self):
        book, _ = comp(["# Diary.\n\nText."], divisions=[{"at": "p0001", "kind": "chapter", "toc_title": "The Diary"}])
        self.assertEqual(book["divisions"][0]["title"], "Diary")
        self.assertEqual(rh.toc_tree(book)[0][0], "The Diary")

    def test_part_with_subtitle(self):
        book, _ = comp(["# Flying Leaves.\n\n[[subtitle]] From the East.", "# Leaf I.\n\nText.", "# Leaf II.\n\nMore."])
        self.assertEqual([d["kind"] for d in book["divisions"]], ["part", "chapter", "chapter"])
        tree = rh.toc_tree(book)
        self.assertEqual(len(tree), 1)
        self.assertEqual([k[0] for k in tree[0][3]], ["Leaf I", "Leaf II"])

    def test_part_with_epigraph(self):
        # a part page with a verse or quoted epigraph under its title is still a part (*The Burden of the Balkans*,
        # 2026-11-29: three part pages compiled as chapters and the contents were flat); a chapter that is only a
        # poem, with no chapter after it, stays a chapter
        pages = ["# Part I\n\n[[subtitle]] The Story of the People\n\n<verse>\nFor thrones and peoples\nare but waifs\n</verse>",
                 "# Chapter I\n\nText.", "# Part II\n\n[[subtitle]] In the Lands\n\n<blockquote>\nA saying.\n</blockquote>",
                 "# Chapter II\n\nMore.", "# Envoi\n\n[[subtitle]] A Last Word\n\n<verse>\nFarewell\n</verse>"]
        book, _ = comp(pages)
        self.assertEqual([d["kind"] for d in book["divisions"]], ["part", "chapter", "part", "chapter", "chapter"])
        tree = rh.toc_tree(book)
        self.assertEqual([n[0] for n in tree][:2], ["Part I. The Story of the People", "Part II. In the Lands"])
        self.assertEqual([k[0] for k in tree[0][3]], ["Chapter I"])
        # without a subtitle, a heading and a verse is a chapter (a short poem)
        book, _ = comp(["# A Song\n\n<verse>\nLa la\n</verse>", "# Chapter I\n\nText."])
        self.assertEqual([d["kind"] for d in book["divisions"]], ["chapter", "chapter"])

    def test_entries(self):
        pages = ["# Diary.\n\n<i>Sunday</i>, June 12<i>th</i>.—Paris.\n\n13<i>th</i>.—Calais.",
                 "[[page 2]]\n\n1<i>st</i> July.—London.\n\nIn the evening, the theatre."]
        entries = [{"at": "p0001", "starts": "Sunday, June 12th", "title": "12–13 June: Paris and Calais"},
                   {"at": "p0002", "starts": "1st July", "title": "July: London"},
                   {"at": "p0002", "starts": "No such day", "title": "x"}]
        book, w = comp(pages, toc_entries=entries)
        d = book["divisions"][0]
        self.assertEqual(d["sections"], [{"title": "12–13 June: Paris and Calais", "block": 1, "editor": True},
                                         {"title": "July: London", "block": 3, "editor": True}])
        self.assertEqual(w, ["toc_entries: no block on p0002 starts with 'No such day'"])
        names = rh.file_names(book, ".xhtml")
        nav = rh.nav_list(book, names)
        self.assertIn('<li><a href="01.xhtml">Diary</a><ol><li><a href="01.xhtml#sec-1">12–13 June: Paris and Calais</a></li>', nav)
        html = rh.Ctx(book, "web", names).blocks(d)
        self.assertIn('<p id="sec-1" class="first">', html)
        self.assertIn('<p id="sec-2">', html)
        # the ODT's contents list links to bookmarks that exist
        odt = render_odt.render(book, None)
        content = zipfile.ZipFile(__import__("io").BytesIO(odt)).read("content.xml").decode()
        links = re.findall(r'xlink:href="#([^"]+)"', content)
        marks = set(re.findall(r'text:bookmark text:name="([^"]+)"', content))
        self.assertEqual(links, ["div-d001", "div-d001-sec-1", "div-d001-sec-2"])
        self.assertTrue(set(links) <= marks, (links, marks))

    def test_sample_with_entries_preflight_clean(self):
        tmp = tempfile.mkdtemp()
        try:
            d = os.path.join(tmp, "sample-journey-doe")
            shutil.copytree(SAMPLE, d)
            cfg = json.load(open(os.path.join(d, "book.json")))
            cfg["toc"] = {"subtitles": "all"}
            cfg["toc_entries"] = [{"at": "p0006", "starts": "The road is long", "title": "The carrier’s song"}]
            json.dump(cfg, open(os.path.join(d, "book.json"), "w"))
            verdict, report, res = preflight.run(d, skip_epubcheck=True, skip_odt=True)
            enforce = {k: v for k, v in res.items() if preflight.CHECKS[k][0] == "enforce" and v}
            self.assertEqual(enforce, {}, report)
            book, _ = compile_book.compile_book(d)
            self.assertEqual(sum(len(x.get("sections", [])) for x in book["divisions"]), 1)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class HyphenJoins(unittest.TestCase):
    """Review 2026-11-19: the look list drops joins the book itself settles (the whole word printed elsewhere)
    and marks those whose hyphenated form it prints elsewhere."""

    def warn(self, leaf, a, b):
        return f"hyphen join at {leaf}: …{a}|{b}… (hyphen removed; check)"

    def test_triage(self):
        pages = [("p0001", "In the afternoon we took the stepping-stones and a snow-plough."),
                 ("p0002", "We walked in the after-"), ("p0003", "[[cont]]noon; then the stepping-"),
                 ("p0004", "[[cont]]stones, the snow-"), ("p0005", "[[cont]]fences and a rare dis-"),
                 ("p0006", "[[cont]]cussion of <i>ship-</i>"), ("p0007", "[[cont]]<i>wreck</i>.")]
        items = [self.warn("p0003", "lked in the after-", "noon; then the "),
                 self.warn("p0004", " then the stepping-", "stones, the sno"),
                 self.warn("p0005", "ones, the snow-", "fences and a ra"),
                 self.warn("p0006", " and a rare dis-", "cussion of <i>s"),
                 self.warn("p0007", "of <i>ship-</i>", "<i>wreck</i>.")]
        out = preflight.triage_hyphen_joins(items, pages)
        self.assertEqual(len(out), 5)
        self.assertIn("“stepping-stones” elsewhere", out[0])
        self.assertIn("other “snow-” words", out[1])
        self.assertEqual(out[2:4], items[3:5])                  # not settled by the book (italics too): as before
        self.assertEqual(out[4], "(and 1 joins giving a word the book prints whole elsewhere: not listed)")

    def test_unparsed_item_listed(self):
        it = "hyphen join around an image at p0009: …is responsi-|[[image: x]]… (hyphen removed; check)"
        self.assertEqual(preflight.triage_hyphen_joins([it], []), [it])


class ShortSubtitle(unittest.TestCase):
    """Review 2026-11-19: a short chapter title under the heading is centred (it looked like a stray indented
    paragraph); a long list of topics stays a left-aligned summary. HTML/EPUB class and ODT style."""

    def test_classes_and_styles(self):
        long_ = "Topic—" * 20 + "End."
        book, _ = comp(["# Chapter VIII\n\n[[subtitle]] A Hawaiian Journey\n\n[[subtitle]] " + long_ + "\n\nText."])
        d = book["divisions"][0]
        html = "".join(rh.Ctx(book, "web", {x["id"]: "d.html" for x in book["divisions"]}).blocks(d))
        self.assertIn('<p class="subtitle short">A Hawaiian Journey</p>', html)
        self.assertIn('<p class="subtitle">Topic', html)
        odt = zipfile.ZipFile(__import__("io").BytesIO(render_odt.render(book, None))).read("content.xml").decode()
        self.assertIn('text:style-name="Chapter_20_Title">A Hawaiian Journey', odt)
        self.assertIn('text:style-name="Chapter_20_Summary">Topic', odt)


class NoteParagraphs(unittest.TestCase):
    """A footnote printed in more than one paragraph (*Journey through the Caucasus*, *A Journey from Merut*, *Ten Weeks in
    Japan*, *A Scandinavian Summer*; markup added at the review after 205 books): `[[fn para]]` starts a new paragraph of
    the last note, on the same page or the next; the JSON separates the paragraphs by "\n"; HTML and ODT set each apart."""

    def setUp(self):
        self.book, self.w = comp(["[[page 1]]\n# ONE\n\nA[[fnref *]] b.\n\n[[fn *]] First paragraph.\n\n[[fn para]] <i>Second</i> one",
                                  "[[page 2]]\nC.\n\n[[fn cont]] runs over.\n\n[[fn para]] Third."])

    def test_json(self):
        self.assertEqual(self.w, [])
        n = self.book["divisions"][0]["notes"]
        self.assertEqual(len(n), 1)
        self.assertEqual([inline.plain(t) for t in n[0]["text"].split("\n")], ["First paragraph.", "Second one runs over.", "Third."])

    def test_html_and_odt(self):
        d = self.book["divisions"][0]
        html = "".join(rh.Ctx(self.book, "web", {x["id"]: "d.html" for x in self.book["divisions"]}).blocks(d))
        aside = re.search(r'<aside class="note".*?</aside>', html, re.S).group(0)
        self.assertEqual(aside.count("<p>"), 3)
        self.assertEqual(aside.count('class="noteback"'), 1)
        self.assertNotIn("\n", aside)
        odt = zipfile.ZipFile(__import__("io").BytesIO(render_odt.render(self.book, None))).read("content.xml").decode()
        body = re.search(r"<text:note-body>(.*?)</text:note-body>", odt, re.S).group(1)
        self.assertEqual(body.count('<text:p text:style-name="Footnote">'), 3)

    def test_para_without_note_warns(self):
        _, w = comp(["[[page 1]]\n# ONE\n\nText.\n\n[[fn para]] Stray."])
        self.assertTrue(any("[[fn para]] with no earlier note" in x for x in w))


class ItalicHyphenJoin(unittest.TestCase):
    """A word split at a page break inside italics (<i>Sun-</i> | <i>day</i>) is joined like any other (review after 231 books)."""

    def test_joined(self):
        book, w = comp(["[[page 1]]\n# One\n\nThe <i>boule-</i>", "[[page 2]]\n[[cont]]<i>versement</i> was complete."])
        self.assertEqual(inline.plain(texts(book)[1]), "The bouleversement was complete.")
        self.assertTrue(any("boule" in x for x in w), w)

    def test_kept_compound(self):
        book, _ = comp(["[[page 1]]\n# One\n\nThe <i>anting-</i>", "[[page 2]]\n[[cont]]<i>anting</i> is old."], keep_hyphens=["p0002"])
        self.assertEqual(inline.plain(texts(book)[1]), "The anting-anting is old.")

    def test_small_capitals(self):
        book, _ = comp(["[[page 1]]\n# One\n\n<sc>fireflies—new-</sc>", "[[page 2]]\n[[cont]]<sc>castle</sc> road."])
        self.assertEqual(inline.plain(texts(book)[1]), "fireflies—newcastle road.")


class CorrectionOrder(unittest.TestCase):
    """The book page lists printer's errors in page order: a correction in a footnote on an early page comes before
    one in the text of a later page of the same division (*A Visit to My Father-Land*, 2026-12-11). Invented text."""

    def test_page_order(self):
        book, w = comp(["[[page 1]]\n# ONE\n\nA[[fnref *]] b.\n\n[[fn *]] Has lately [[corr be|been]] made.",
                        "[[page 2]]\nThe [[corr gound|ground]] was dry."])
        self.assertEqual([c["corrected"] for c in book["corrections"]], ["been", "ground"])


class CaptionLines(unittest.TestCase):
    """A caption printed in more than one line (a title and a line of small type under it, *Going Down from Jerusalem*
    p. 156; a name printed under a photograph above the plate title, *Persia: The Awakening East*, review after 210
    books): consecutive `[[caption]]` lines after a picture; the JSON separates the lines by "\n"; HTML and EPUB break
    the line, ODT too; preflight's conservation of captions takes the lines as one caption. Invented captions."""

    PAGES = ["[[page 1]]\n# ONE\n\nText before.\n\n[[image: a man]]\n[[caption]] The Atabek\n[[caption]] <i>An Old</i> Statesman\n\nMore text.\n\n"
             "[[image: a mule]]\n[[caption]] A Mule"]

    def setUp(self):
        self.book, self.w = comp(self.PAGES)

    def test_json(self):
        self.assertEqual(self.w, [])
        imgs = [b for d in self.book["divisions"] for b in d["blocks"] if b["type"] == "image"]
        self.assertEqual([inline.plain(x) for x in imgs[0]["caption"].split("\n")], ["The Atabek", "An Old Statesman"])
        self.assertNotIn("\n", imgs[1]["caption"])

    def test_html_and_odt(self):
        d = self.book["divisions"][0]
        html = "".join(rh.Ctx(self.book, "web", {x["id"]: "d.html" for x in self.book["divisions"]}).blocks(d))
        cap = re.search(r"<figcaption>(.*?)</figcaption>", html, re.S).group(1)
        self.assertEqual(cap, "The Atabek<br/><i>An Old</i> Statesman")
        odt = zipfile.ZipFile(__import__("io").BytesIO(render_odt.render(self.book, None))).read("content.xml").decode()
        self.assertIn("The Atabek<text:line-break/>", odt)

    def test_conservation(self):
        pc, jc = [], []
        preflight.page_streams([("p0001", self.PAGES[0])], captions=pc)
        preflight.json_streams(self.book, captions=jc)
        k = preflight.caption_key
        self.assertEqual(len(pc), 2)
        self.assertEqual(preflight.compare(" ".join(sorted(pc, key=k)), " ".join(sorted(jc, key=k)), "c"), [])
        # two plates on one leaf: the second picture's caption is a caption of its own
        two = "[[page 1]]\n[[image: a]]\n[[caption]] Zebra Hill\n[[image: b]]\n[[caption]] Apple Tree"
        pc = []
        preflight.page_streams([("p0001", two)], captions=pc)
        self.assertEqual([x.strip() for x in pc], ["Zebra Hill", "Apple Tree"])


class Carousel(unittest.TestCase):
    """The carousel of covers on the home page (Tom, 2026-11-21): the record and thumbnails (tools/carousel.py), the
    row of links in the page, and the styles and script that make a swipe or a click move one group of books."""

    def setUp(self):
        self.repo = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.repo, True)
        from PIL import Image
        for slug in ("book-01", "book-02", "book-03"):
            d = os.path.join(self.repo, "books", slug, "images")
            os.makedirs(d)
            open(os.path.join(self.repo, "books", slug, "book.json"), "w").write("{}")
            Image.new("RGB", (800, 1400), "#234").save(os.path.join(d, "cover.jpg"))

    def test_record_thumbnails_and_check(self):
        self.assertEqual(len(carousel.check(self.repo)), 3)                    # nothing decided yet
        w, h = carousel.add("book-01", "cover", repo=self.repo)
        self.assertTrue(w <= carousel.BOX[0] and h <= carousel.BOX[1] and h == carousel.BOX[1])
        carousel.add("book-02", "title", "the cover has no title", repo=self.repo)
        carousel.add("book-03", "page", repo=self.repo)        # no readable title anywhere: a page of the text (Tom, 2026-11-21)
        d = carousel.load(self.repo)["books"]
        cover = os.path.join(self.repo, "books", "book-01", "images", "cover.jpg")
        self.assertEqual(d["book-01"], {"image": "cover", "width": w, "height": h, "sha256": carousel.sha(cover)})
        self.assertEqual((d["book-02"]["image"], d["book-02"]["note"], d["book-03"]["image"]), ("title page", "the cover has no title", "page of the text"))
        self.assertEqual(carousel.check(self.repo), [])
        self.assertEqual(sorted(os.listdir(os.path.join(self.repo, "site", "carousel"))), ["book-01.jpg", "book-02.jpg", "book-03.jpg"])
        # the book's picture replaced (the thumbnail must be the same picture as on the book's page), a thumbnail
        # lost, a book unpublished: each reported
        from PIL import Image
        Image.new("RGB", (700, 1100), "#eee").save(cover)
        os.remove(os.path.join(self.repo, "site", "carousel", "book-02.jpg"))
        shutil.rmtree(os.path.join(self.repo, "books", "book-03"))
        self.assertEqual(carousel.check(self.repo), [
            "in the record but not a published book: book-03",
            "thumbnail missing: site/carousel/book-02.jpg",
            "the picture has changed since the thumbnail was made: books/book-01/images/cover.jpg (look at it; carousel.py add)"])
        carousel.add("book-01", "title", repo=self.repo)
        self.assertEqual(len(carousel.check(self.repo)), 2)
        with self.assertRaises(SystemExit):
            carousel.add("book-09", "cover", repo=self.repo)

    def test_the_picture_on_the_book_page_is_named_for_what_it_is(self):
        d = os.path.join(self.repo, "sample-journey-doe")
        shutil.copytree(SAMPLE, d)
        book, _ = compile_book.compile_book(d)
        names = rh.file_names(book, ".html")
        for kind, alt in ((None, "Cover of the book"), ("cover", "Cover of the book"), ("title page", "Title page of the book"),
                          ("page of the text", "A page of the book")):
            self.assertIn(f'<img class="cover" src="images/cover.jpg" alt="{alt}"/>', build_site.book_page(book, names, True, kind))

    def test_home_page_has_the_row_above_the_title_outside_main(self):
        books = [shelf_book(2, title='A "Quoted" Journey'), shelf_book(1), shelf_book(3), shelf_book(4)]
        record = {f"book-{i:02d}": {"image": "cover", "width": 300, "height": 450} for i in (1, 2, 3)}     # 4: not in the record
        html_ = build_site.carousel_html(books, record, {"book-01.jpg", "book-02.jpg"})                    # 3: no thumbnail
        self.assertEqual(re.findall(r'<li><a href="books/(book-\d\d)/index.html">', html_), ["book-01", "book-02"])
        self.assertIn('<img src="carousel/book-01.jpg" alt="Journey 1, by Author 1" width="300" height="450" loading="lazy"', html_)
        self.assertIn('alt="A &quot;Quoted&quot; Journey, by Author 2"', html_)
        self.assertEqual(re.sub(r"<[^>]+>|\s", "", html_), "")              # no visible text: the titles are alt text only
        self.assertEqual(build_site.carousel_html(books, {}, set()), "")
        build_site.build_index(self.repo, html_)
        home = open(os.path.join(self.repo, "index.html"), encoding="utf-8").read()
        self.assertLess(home.index("</header>"), home.index('<nav class="carousel" aria-label="Some of the books">'))
        self.assertLess(home.index('<nav class="carousel"'), home.index('<main id="main">'))
        self.assertLess(home.index("</ul></nav>"), home.index('<h1 class="visually-hidden">Miscellaneous Books</h1>'))
        build_site.build_index(self.repo)
        self.assertNotIn("carousel", open(os.path.join(self.repo, "index.html"), encoding="utf-8").read())

    def test_every_recorded_book_is_published_and_has_its_thumbnail(self):
        """The repository itself: nothing in the record without a book and a thumbnail of the recorded size, no
        stray thumbnails. (A published book not yet decided is not an error: the review session decides it.)"""
        self.assertEqual([x for x in carousel.check() if not x.startswith("not decided")], [])
        from PIL import Image
        for slug, r in carousel.load()["books"].items():
            im = Image.open(os.path.join(REPO, "site", "carousel", slug + ".jpg"))
            self.assertEqual(im.size, (r["width"], r["height"]), slug)
            self.assertTrue(im.size[0] <= carousel.BOX[0] and im.size[1] <= carousel.BOX[1], slug)

    def test_styles_and_script(self):
        css = open(os.path.join(REPO, "site", "assets", "site.css"), encoding="utf-8").read()
        js = open(os.path.join(REPO, "site", "assets", "site.js"), encoding="utf-8").read()
        # a control's tip goes above it when there is no room below inside the panel (the panel in the bar scrolls,
        # and Safari and Firefox cut off a tip past its foot: the reset button, Tom 2026-11-23)
        tipfn = js[js.index("function showTip("):js.index("panel.addEventListener('mouseover'")]
        self.assertIn("r.top - p.top + panel.scrollTop - tip.offsetHeight - 4", tipfn)
        self.assertIn("> p.bottom", tipfn)
        # three, four or five in view, and a stop at the first book of each group, so that a swipe moves one group
        self.assertEqual(re.findall(r"\.carousel \{ --n: (\d); \}", css), ["4", "5"])
        self.assertIn(".carousel { --n: 3;", css)
        for n in (3, 4, 5):
            self.assertIn(f".carousel li:nth-child({n}n+1) {{ scroll-snap-align: start; scroll-snap-stop: always; }}", css)
        self.assertIn("scroll-snap-type: x mandatory", css)
        rules = css[css.index("/* The carousel of covers"):css.index("@media print")]
        self.assertNotIn("border:", rules.replace("border: 0", ""))            # no borders (Tom)
        self.assertIn("box-shadow", rules)
        self.assertIn(".carousel { display: none; }", css[css.index("@media print"):])
        # a new order on every load; the arrows have names for screen readers; slow-fast-slow, and no motion if not wanted
        fn = js[js.index("function carousel()"):]
        for piece in ("Math.random()", "'aria-label': 'More books'", "'aria-label': 'Earlier books in the row'",
                      "prefers-reduced-motion", "p < 0.5 ? 4 * p * p * p"):
            self.assertIn(piece, fn)
        # the row has no end: whole groups go from one end of the list to the other (no book twice in the page),
        # but not under a reader who is going through the links with the Tab key
        for piece in ("list.insertBefore(list.lastElementChild, list.firstElementChild)", "list.appendChild(list.firstElementChild)",
                      "* n;", "f.matches(':focus-visible')) return;"):
            self.assertIn(piece, fn)
        self.assertNotIn("cloneNode", fn)
        self.assertNotIn("disabled", fn)
        # arrows only where there is a mouse (Tom: on phones and tablets readers swipe); their disks let the page show through
        self.assertRegex(rules, r"\.carousel button \{[^}]*display: none;")
        self.assertIn("@media (hover: hover) and (pointer: fine) { .carousel button { display: block; } }", rules)
        self.assertIn("color-mix(in srgb, var(--bg) 62%, transparent)", rules)


class TitlePageFirst(unittest.TestCase):
    """Tom, 2026-11-22: the title page is transcribed in the reading editions, as their first page; what stands
    before it stays out; the picture on the book's page leads to the first chapter. Invented text."""
    PAGES = ["[[page ?]]\n[[center]] A JOURNEY\n\n[[image: portrait]]\n[[caption]] The Author.",
             "[[page ?]]\n[[center]] A JOURNEY\n\nBY A. TRAVELLER\n\n[[right]] <i>Motto</i>\n\n[[center]] LONDON: 1861",
             "[[page ?]]\n[[center]] PRINTED BY B. AND CO.",
             "[[page v]]\n# Preface.\n\nA word.",
             "[[page 1]]\n# Chapter I.\n\nWe set out.\n\n[[image: a cart]]\n\nThe cart was slow.\n\n[[image: a ford]]\n\n[[cont]] and we walked."]
    DIVS = [{"at": "p0001", "kind": "front", "reading": True}, {"at": "p0002", "kind": "titlepage"}, {"at": "p0004", "kind": "preface"}]

    def setUp(self):
        self.book, self.w = comp(self.PAGES, divisions=self.DIVS, frontispiece="p0001-1")

    def test_title_page_opens_the_editions_and_the_half_title_stays_out(self):
        rd = rh.reading_divisions(self.book)
        self.assertEqual([(d["kind"], d["title"]) for d in rd], [("titlepage", "Title Page"), ("preface", "Preface"), ("chapter", "Chapter I")])
        self.assertTrue(any("before the title page" in x for x in self.w))
        self.assertFalse(self.book["divisions"][0]["reading"])

    def test_frontispiece_follows_the_title_page_and_precedes_its_verso(self):
        tp = rh.reading_divisions(self.book)[0]
        self.assertEqual([(b["leaf"], b["type"]) for b in tp["blocks"]][-2:], [("p0001", "image"), ("p0003", "paragraph")])

    def test_lines_are_centred_and_the_verso_set_apart(self):
        names = rh.file_names(self.book, ".html")
        html_ = rh.Ctx(self.book, "web", names).blocks(rh.reading_divisions(self.book)[0])
        self.assertTrue(html_.startswith('<div class="titlepage">'))
        self.assertIn('<p class="right">', html_)
        self.assertEqual(html_.count('<div class="tp-verso"></div>'), 1)
        x = zipfile.ZipFile(__import__("io").BytesIO(render_odt.render(self.book, None))).read("content.xml").decode()
        self.assertIn('<text:p text:style-name="Centered">BY A. TRAVELLER</text:p>', x)     # unmarked line: centred
        self.assertLess(x.index("PRINTED BY B. AND CO."), x.index("Miscellaneous Books edition"))  # then the note, the contents
        self.assertNotIn('text:style-name="Title"', x)                                      # no title page made from the metadata
        z = zipfile.ZipFile(__import__("io").BytesIO(render_epub.render(self.book, "")))
        opf = z.read("OEBPS/content.opf").decode()
        self.assertLess(opf.index('<itemref idref="c01"/>'), opf.index('<itemref idref="title"/>'))
        self.assertIn('epub:type="titlepage"', z.read("OEBPS/text/01.xhtml").decode())

    def test_body_start_is_the_first_chapter(self):
        self.assertEqual(rh.body_start(self.book)["title"], "Chapter I")
        b2, _ = comp(self.PAGES, divisions=self.DIVS[1:2])                  # "# Preface." left as a chapter: named in book.json
        self.assertEqual(rh.body_start(b2)["title"], "Preface")
        b3, _ = comp(self.PAGES, divisions=self.DIVS[1:2], body_start="p0005")
        self.assertEqual(rh.body_start(b3)["title"], "Chapter I")

    def test_title_page_has_a_hidden_heading_outside_the_text(self):
        """Review after eighty-one books: the title page had no heading element for screen readers."""
        d = tempfile.mkdtemp()
        try:
            shutil.copytree(SAMPLE, os.path.join(d, "sample-journey-doe"))
            book, _ = build_site.build_book(os.path.join(d, "site"), os.path.join(d, "sample-journey-doe"))
            h = open(os.path.join(d, "site", "books", book["id"], "01.html"), encoding="utf-8").read()
            self.assertIn('<h1 class="visually-hidden">Title Page</h1>', h)
            self.assertLess(h.index("Title Page</h1>"), h.index('<article class="book">'))
            for f in os.listdir(os.path.join(d, "site", "books", book["id"])):      # every page of the text has one h1
                if re.fullmatch(r"\d+\.html", f):
                    x = open(os.path.join(d, "site", "books", book["id"], f), encoding="utf-8").read()
                    self.assertEqual(len(re.findall(r"<h1[ >]", x)), 1, f)
        finally:
            shutil.rmtree(d)

    def test_wide_table_box_takes_focus(self):
        b, _ = comp(["[[page 1]]\n# Chapter I.\n\n| a | b |\n| c | d |\n"])
        html_ = rh.Ctx(b, "web", rh.file_names(b, ".html")).blocks(rh.reading_divisions(b)[-1])
        self.assertIn('<div class="tablewrap" tabindex="0" role="region" aria-label="Table">', html_)

    def test_paragraph_after_a_picture_is_indented(self):
        """*Zephyrus*: "In the Banda Oriental…" stood flush left after a picture; the scan indents it."""
        ch = rh.reading_divisions(self.book)[-1]
        html_ = rh.Ctx(self.book, "web", rh.file_names(self.book, ".html")).blocks(ch)
        self.assertIn('<p class="first">We set out.</p>', html_)
        self.assertIn("<p>The cart was slow. and we walked.</p>", html_)
        x = zipfile.ZipFile(__import__("io").BytesIO(render_odt.render(self.book, None))).read("content.xml").decode()
        self.assertIn('<text:p text:style-name="Text_20_body">The cart was slow.', x)

    def test_preflight_lists_a_book_without_its_title_page(self):
        self.assertEqual(preflight.check_title_page(self.book), [])
        b2, _ = comp(self.PAGES[3:])
        self.assertEqual(len(preflight.check_title_page(b2)), 1)
        self.assertEqual(preflight.CHECKS["title-page"][0], "observe")


class SplitSections(unittest.TestCase):
    """Tom, 2026-11-22: a body text without chapters (the *Rajah of Kolhapoor* diary) is read in sections, each a
    page with a title; the JSON keeps the division whole. Invented text."""
    PAGES = ["[[page 1]]\n# Diary.\n\n1st.—Left home.[[fnref *]]\n\n2nd.—Rain.\n\n[[fn *]] By coach.",
             "[[page 2]]\n3rd.—At sea.[[fnref *]]\n\n4th.—Landed.\n\n[[fn *]] A steamer.",
             "[[page 3]]\n5th.—In town.\n\n# Appendix.\n\nPapers."]
    TOC = [{"at": "p0001", "starts": "1st.", "title": "1–2 May: the road"}, {"at": "p0002", "starts": "3rd.", "title": "3–4 May: the sea"},
           {"at": "p0003", "starts": "5th.", "title": "5 May: the town"}]

    def test_short_division_is_not_split_and_a_long_one_is(self):
        book, w = comp(self.PAGES, toc_entries=self.TOC)
        self.assertNotIn("split", book["divisions"][0])
        self.assertEqual(len(rh.reading_divisions(book)), 2)
        long_ = [self.PAGES[0], self.PAGES[1], self.PAGES[2].replace("# Appendix", "\n\n".join(["Words and more words. " * 80] * 40) + "\n\n# Appendix")]
        book, w = comp(long_, toc_entries=self.TOC)
        self.assertTrue(book["divisions"][0]["split"])
        book, w = comp(long_, toc_entries=self.TOC, divisions=[{"at": "p0001", "split": False}])
        self.assertNotIn("split", book["divisions"][0])

    def test_sections_become_pages_with_their_notes_and_titles(self):
        book, w = comp(self.PAGES, toc_entries=self.TOC, divisions=[{"at": "p0001", "split": True}])
        self.assertEqual(w, [])
        self.assertEqual(len(book["divisions"][0]["blocks"]), 6)               # the JSON: one division, whole
        rd = rh.reading_divisions(book)
        self.assertEqual([(d["id"], d["title"], d.get("added")) for d in rd],
                         [("d001", "1–2 May: the road", None), ("d001-2", "3–4 May: the sea", "3–4 May: the sea"),
                          ("d001-3", "5 May: the town", "5 May: the town"), ("d002", "Appendix", None)])
        self.assertEqual([[n["text"] for n in d["notes"]] for d in rd[:3]], [["By coach."], ["A steamer."], []])
        names = rh.file_names(book, ".html")
        self.assertEqual(rh.toc_tree(book)[0], ("Diary", "d001", None, [("1–2 May: the road", "d001", None, []),
                         ("3–4 May: the sea", "d001-2", None, []), ("5 May: the town", "d001-3", None, [])]))
        ctx = rh.Ctx(book, "web", names)
        self.assertIn('<p class="first">1st.', ctx.blocks(rd[0]))
        second = ctx.blocks(rd[1])
        self.assertTrue(second.startswith("<p><"), second[:40])         # runs on: indented, with its page number
        self.assertNotIn("3–4 May", second)                                     # the added title is not in the book's text
        self.assertIn('href="#d001-n2"', second)
        x = zipfile.ZipFile(__import__("io").BytesIO(render_odt.render(book, None))).read("content.xml").decode()
        self.assertIn('<text:h text:style-name="Added_20_Heading" text:outline-level="2"><text:bookmark text:name="div-d001-2"/>3–4 May: the sea</text:h>', x)
        added = '<h2 class="added">3–4 May: the sea</h2>\n'                     # the web page's one h1 (review after 81 books)
        self.assertEqual(build_site.with_h1(second, rd[1], added), '<h1 class="added">3–4 May: the sea</h1>\n')
        self.assertEqual(build_site.with_h1(ctx.blocks(rd[0]), rd[0], ""), "")             # has the printed heading
        z = zipfile.ZipFile(__import__("io").BytesIO(render_epub.render(book, None)))
        self.assertIn('<h2 class="added">3–4 May: the sea</h2>\n<section epub:type="chapter">', z.read("OEBPS/text/02.xhtml").decode())

    def test_text_before_the_first_section_is_a_page_under_the_division_title(self):
        toc = self.TOC[1:]
        book, _ = comp(self.PAGES, toc_entries=toc, divisions=[{"at": "p0001", "split": True}])
        self.assertEqual([d["title"] for d in rh.reading_divisions(book)], ["Diary", "3–4 May: the sea", "5 May: the town", "Appendix"])


class EditorImages(unittest.TestCase):
    """Tom, 2026-11-22 (*Surface Japan*): a typical printed page, with the border the text leaves out, shown as the
    editor's picture before the narrative, with a caption written for this edition. Not the book's: kept out of the
    divisions in the JSON and out of the book's text in every edition. Invented text."""
    PAGES = ["[[page i]]\n# Preface.\n\nA word.", "[[page 1]]\n# Chapter I.\n\nThe start.", "[[page 2]]\n# Chapter II.\n\nMore."]
    ED = [{"file": "editor-p0002", "leaf": "p0002", "alt": "Page 1 as printed", "caption": "Page 1 as printed, with its \"border\"."}]

    def test_json_keeps_them_apart(self):
        book, w = comp(self.PAGES, editor_images=self.ED)
        self.assertEqual(w, [])
        self.assertEqual(book["editor_images"], [{"src": "images/editor-p0002.jpg", "leaf": "p0002", "alt": "Page 1 as printed",
                                                  "caption": "Page 1 as printed, with its “border”.", "editor": True}])
        self.assertNotIn("Page 1 as printed", json.dumps(book["divisions"], ensure_ascii=False))
        _, w = compile_book.compile_pages(dict(CFG, editor_images=self.ED), [(f"p{i:04d}", t) for i, t in enumerate(self.PAGES, 1)], {})
        self.assertTrue(any("editor_images" in x for x in w))
        self.assertNotIn("editor_images", comp(self.PAGES)[0])

    def test_shown_before_the_narrative_outside_the_text(self):
        book, _ = comp(self.PAGES, editor_images=self.ED, divisions=[{"at": "p0001", "kind": "preface"}])
        rd = rh.reading_divisions(book)
        self.assertEqual([bool(rh.editor_figures(book, d)) for d in rd], [False, True, False])
        x = zipfile.ZipFile(__import__("io").BytesIO(render_epub.render(book, None))).read("OEBPS/text/02.xhtml").decode()
        self.assertIn('<figure class="editor"><img src="../images/editor-p0002.jpg" alt="Page 1 as printed"/>'
                      '<figcaption>Page 1 as printed, with its “border”.</figcaption></figure>\n<section epub:type="chapter">', x)
        odt = render_odt.render(book, None)
        c = zipfile.ZipFile(__import__("io").BytesIO(odt)).read("content.xml").decode()
        self.assertIn('<text:p text:style-name="Editor_20_Figure">', c)
        self.assertLess(c.index("Page 1 as printed, with"), c.index("The start."))
        main, _ = preflight.odt_streams(__import__("io").BytesIO(odt))
        self.assertNotIn("border", main)                     # the caption is not counted as the book's text
        self.assertIn("The start.", main)


class SecondStream(unittest.TestCase):
    """Reeves, *Brown Men and Women*: documents printed in small type along the foot of many pages, under the main
    text and apart from it (not footnotes). `[[stream]]` lines become a division of their own after the others; the
    main text joins over the pages as if they were not there. Invented text."""
    PAGES = ["[[page 1]]\n# Chapter I.\n\nThe story begins and\n\n[[stream]] # Papers.\n\n[[stream]] (1) A first paper, which goes",
             "[[page 2]]\n[[cont]]goes on here.\n\nAn end.\n\n[[stream]] [[cont]]on over the page.\n\n[[stream]] (2) A second.",
             "[[page 3]]\n# Chapter II.\n\nMore."]

    def test_stream_is_a_division_after_the_others(self):
        book, w = comp(self.PAGES)
        self.assertEqual(w, [])
        self.assertEqual([(d["id"], d["title"], d["kind"], d.get("stream")) for d in book["divisions"]],
                         [("d001", "Chapter I", "chapter", None), ("d002", "Chapter II", "chapter", None), ("d003", "Papers", "appendix", True)])
        t = [inline.plain(b["text"]) for b in book["divisions"][0]["blocks"] if b["type"] == "paragraph"]
        self.assertEqual(t, ["The story begins and goes on here.", "An end."])
        st = book["divisions"][2]["blocks"]
        self.assertEqual(inline.plain(st[1]["text"]), "(1) A first paper, which goes on over the page.")
        self.assertIn('leaf="p0002"', st[1]["text"])                  # its page break, linked to the scan
        self.assertEqual([p["division"] for p in book["pages"]], ["d001", "d001", "d002"])

    def test_preflight_compares_the_stream_apart(self):
        pages = [(f"p{i:04d}", t) for i, t in enumerate(self.PAGES, 1)]
        book, _ = comp(self.PAGES)
        ps, js = [], []
        pm, _ = preflight.page_streams(pages, streams=ps)
        jm, _ = preflight.json_streams(book, streams=js)
        self.assertEqual(preflight.compare(pm, jm, "t"), [])
        self.assertEqual(preflight.compare(" ".join(ps), " ".join(js), "t"), [])
        self.assertIn("A second.", " ".join(js))
        self.assertEqual(preflight.check_markup(pages), [])
        self.assertTrue(preflight.check_markup([("p0001", "[[page 1]]\nSome text # Heading inside a line")]))
        bad = [(l, t.replace("(2) A second.", "(2) A secnd.")) for l, t in pages]
        ps = []
        preflight.page_streams(bad, streams=ps)
        self.assertNotEqual(preflight.compare(" ".join(ps), " ".join(js), "t"), [])


class SerialCommas(unittest.TestCase):
    """Tom, 2026-11-22: text written for the site has serial commas and curly quotation marks."""

    def test_candidates_listed(self):
        cfg = {"summary": "He saw Java, Singapore and Hong Kong. In 1870, he left.", "notes_on_text": ["Tea, silk, and rice."],
               "toc_entries": [{"at": "p1", "title": "London, Paris and Rome"}, {"at": "p2", "title": "A, B and C", "editor": False}]}
        items = preflight.check_serial_commas(cfg)
        self.assertEqual(len(items), 2)
        self.assertEqual(preflight.CHECKS["serial-commas"][0], "observe")

    def test_markdown_pages_curl_quotes_but_not_code(self):
        d = tempfile.mkdtemp()
        src = os.path.join(d, "x.md")
        open(src, "w", encoding="utf-8").write("# T\n\nThe book's \"title\" and `{\"a\": 'b'}`.\n\n```\n\"k\": 'v'\n```\n")
        build_site.md_page(d, "x.html", "T", src)
        h = open(os.path.join(d, "x.html"), encoding="utf-8").read()
        self.assertIn("The book’s “title” and <code>{\"a\": 'b'}</code>.", h)
        self.assertIn("<pre><code>\"k\": 'v'</code></pre>", h)
        shutil.rmtree(d)

    def test_home_page_counts_the_books_and_has_no_visible_title(self):
        d = tempfile.mkdtemp()
        build_site.build_index(d, "", 54)
        h = open(os.path.join(d, "index.html"), encoding="utf-8").read()
        self.assertIn("downloaded as EPUB, ODT, or JSON. There are now 54 books.</p>", h)
        self.assertIn('<a href="about.html">about the project</a> · <a href="quality.html">how accurate the texts are</a></p>', h)
        self.assertLess(h.index("wanted to read."), h.index("about the project<"))
        self.assertNotIn("<h1>", h)
        shutil.rmtree(d)


class GlossaryLayout(unittest.TestCase):
    """A vocabulary printed with headwords flush and phrases indented under them (Japan As We Saw It, 2026-11-26):
    the phrases are typed as <blockquote> runs, and a division of kind glossary is wrapped in div.glossary so that
    the stylesheet sets its entries flush with a hanging indent. Invented text."""
    PAGES = ["[[page 1]]\n# Chapter I.\n\nText of a chapter.",
             "[[page 2]]\n# Words.\n\nAfter, <i>ato.</i>\n\n<blockquote>\nall, <i>shosen.</i>\n</blockquote>\n\nAir, <i>kuki.</i>"]
    DIVS = [{"at": "p0002", "kind": "glossary"}]

    def test_glossary_wrapped_and_chapter_not(self):
        book, w = comp(self.PAGES, divisions=self.DIVS)
        self.assertEqual(w, [])
        names = rh.file_names(book, ".html")
        ctx = rh.Ctx(book, "web", names)
        ch, gl = rh.reading_divisions(book)
        self.assertEqual(gl["kind"], "glossary")
        g = ctx.blocks(gl)
        self.assertTrue(g.startswith('<div class="glossary">'))
        self.assertIn("<blockquote><p>all, <i>shosen.</i></p></blockquote>", g)
        self.assertNotIn("glossary", ctx.blocks(ch))

    def test_long_unbroken_lines_wrap(self):
        """*Across Persia* (2026-11-27): Greek inscriptions in capitals, typed as verse, scrolled sideways at 390 px
        until the book's css_extra let them wrap; since the review after 120 books the shared stylesheet does."""
        css = open(os.path.join(REPO, "site", "assets", "book.css"), encoding="utf-8").read()
        m = re.search(r"^\.book \{[^}]*\}", css, re.M)
        self.assertIn("overflow-wrap: break-word", m.group(0))

    def test_stylesheet_has_the_glossary_rules(self):
        css = open(os.path.join(REPO, "site", "assets", "book.css"), encoding="utf-8").read()
        self.assertIn(".book .glossary p", css)
        self.assertIn(".book .glossary blockquote", css)


class Openings(unittest.TestCase):
    """*Mexican Trails* and *Japan As We Saw It* (2026-11-26): 2 of 25 and 5 of 18 chapter openings typed as
    `T<sc>he</sc>` where the print has full capitals ("THE"), unnoticed by the judge, the spot-read and (once) the
    rendered look. The check lists the openings whose style differs from the book's majority. Invented text."""

    def test_minority_listed(self):
        pages = [("p0010", "[[page 1]]\n# Chapter I.\n\n[[subtitle]] The Start.\n\nTHE road was long.\n"),
                 ("p0020", "[[page 9]]\n# Chapter II.\n\nIT rained.\n"),
                 ("p0030", "[[page 19]]\n# Chapter III.\n\nA VISIT to the town.\n"),
                 ("p0040", "[[page 29]]\n# Chapter IV.\n\nT<sc>he</sc> inn was full.\n")]
        items = preflight.check_openings(pages)
        self.assertEqual([i.split(":")[0] for i in items], ["p0040"])

    def test_small_capitals_majority_and_single_style(self):
        sc = [("p0010", "[[page 1]]\n# Chapter I.\n\nI <sc>had</sc> been told.\n"),
              ("p0020", "[[page 9]]\n# Chapter II.\n\nM<sc>y</sc> host came.\n"),
              ("p0030", "[[page 19]]\n# Chapter III.\n\nTHE END came.\n")]
        self.assertEqual([i.split(":")[0] for i in preflight.check_openings(sc)], ["p0030"])
        self.assertEqual(preflight.check_openings(sc[:2]), [])

    def test_plain_opening_among_small_capitals(self):
        """*Travels of a Naturalist* (2026-12-07): “To one who” where the print has T<sc>o</sc>, 2 of 22."""
        pages = [("p0010", "[[page 1]]\n# Chapter I.\n\nE<sc>arly</sc> in the year.\n"),
                 ("p0020", "[[page 9]]\n# Chapter II.\n\nTo one who delights.\n"),
                 ("p0030", "[[page 19]]\n# Chapter III.\n\nW<sc>e</sc> sailed.\n")]
        self.assertEqual([i.split(":")[0] for i in preflight.check_openings(pages)], ["p0020"])
        plain = [("p0010", "[[page 1]]\n# Chapter I.\n\nEarly in the year.\n"),
                 ("p0020", "[[page 9]]\n# Chapter II.\n\nTo one who.\n"),
                 ("p0030", "[[page 19]]\n# Chapter III.\n\nW<sc>e</sc> sailed.\n")]
        self.assertEqual(preflight.check_openings(plain), [])

    def test_observe(self):
        self.assertEqual(preflight.CHECKS["openings"][0], "observe")


class TessCompare(unittest.TestCase):
    """Review after ninety-five books: the spot-reads' tesseract comparison and line-pitch test made a tool."""

    HOCR = ("<div class='ocr_page'>"
            + "".join(f"<span class='ocr_line' id='l{i}' title='bbox 100 {100 + 40 * i} 900 {130 + 40 * i}; baseline 0 0'>"
                      f"<span class='ocrx_word' title='bbox 1 1 2 2'>w{i}</span></span>" for i in range(8))
            + "</div>")

    def test_leaf_range_numbers(self):
        self.assertEqual(__import__("tess_compare").leaf_range("p0010-p0300"), ("p0010", "p0300"))
        self.assertEqual(__import__("tess_compare").leaf_range("9-393"), ("p0009", "p0393"))
        with self.assertRaises(SystemExit):
            __import__("tess_compare").leaf_range("p9-x")

    def test_parse_and_pitch(self):
        import tess_compare as tc
        lines, words = tc.parse_hocr(self.HOCR)
        self.assertEqual(len(lines), 8)
        self.assertEqual(words[:2], ["w0", "w1"])
        self.assertEqual(tc.line_pitch(lines), 40)
        self.assertIsNone(tc.line_pitch(lines[:3]))

    def test_word_items(self):
        import collections, tess_compare as tc
        counts = collections.Counter({"scientific": 50, "the": 900, "upon": 400, "uqon": 0, "men": 80, "if": 300})
        fw = tc.file_words("The <i>scientific</i> men [[corr tbe|the]] went uqon the [[cont]] Kars road. If")
        self.assertEqual(fw, ["The", "scientific", "men", "tbe", "went", "uqon", "the", "Kars", "road", "If"])
        tw = ["The", "scentific", "men", "tbe", "went", "upon", "the", "bars", "road.", "“Tf"]
        items = tc.word_items("p0001", fw, tw, counts)
        self.assertEqual(len(items), 2, items)
        self.assertIn("print?", items[0])
        self.assertIn("“scentific”", items[0])
        self.assertIn("misread?", items[1])
        self.assertIn("“uqon”", items[1])

    def test_pitch_items(self):
        import tess_compare as tc
        body = " ".join(["word"] * 50)
        pitches = {f"p{i:04d}": 40 for i in range(1, 9)}
        pitches["p0005"] = 32
        pitches["p0006"] = 31
        texts = {k: body for k in pitches}
        texts["p0006"] = "<blockquote>" + body + "</blockquote>"
        items = tc.pitch_items(pitches, texts)
        self.assertEqual([i.split(":")[0] for i in items], ["p0005"])

    def test_empty_items(self):
        """*Five Months in Labrador* p0016: a blank verso's show-through typed as a page of contents."""
        import tess_compare as tc
        fw = ["word"] * 60
        self.assertEqual(len(tc.empty_items("p0016", fw, ["~", "a", "rn", ".", "Ig"] * 2)), 1)
        self.assertEqual(tc.empty_items("p0017", fw, ["word"] * 55), [])
        self.assertEqual(tc.empty_items("p0018", ["word"] * 10, []), [])

    def test_run_items(self):
        """Review after a hundred books: part pages of quotation one size smaller (*Islam Lands*, pitch 42 against 45)."""
        import tess_compare as tc

        def page(gaps, top=200):
            ys, y = [], top
            for g in [None] + gaps:
                y += g or 0
                ys.append(y)
            return "".join(f"<span class='ocr_line' title='bbox 80 {b - 30} 900 {b + 8}; baseline 0 -8'></span>" for b in ys)

        body = " ".join(["word"] * 50)
        self.assertEqual(tc.baselines(page([45, 45])), [200, 245, 290])
        quote = page([45] * 8 + [42] * 6 + [45] * 8)            # a run of seven close lines from y 560
        bases = {f"p{i:04d}": tc.baselines(page([45] * 30)) for i in range(1, 7)}
        bases["p0007"] = tc.baselines(quote)
        bases["p0008"] = tc.baselines(quote)                      # the same, typed as a blockquote
        bases["p0009"] = tc.baselines(page([42] * 6 + [45] * 20))  # a chapter's synopsis at the top
        bases["p0010"] = tc.baselines(page([45] * 20 + [42] * 5, top=500))  # footnotes at the foot
        bases["p0011"] = tc.baselines(page([45] * 8 + [42] * 3 + [45] * 8))  # too short a run
        texts = {k: body for k in bases}
        texts["p0008"] = "<blockquote>" + body + "</blockquote>"
        texts["p0009"] = "# Chapter V\n[[subtitle]] Sousse\n" + body
        texts["p0010"] = body + "[[fn 1]] a note"
        items = tc.run_items(bases, texts)
        self.assertEqual([i.split(":")[0] for i in items], ["p0007"])
        self.assertIn("7 lines set closer from y 560", items[0])


class MovePictures(unittest.TestCase):
    """Pictures typed mid-paragraph (the corrections pass, cuts in the text column): moved after the paragraph."""

    def test_cont_and_lower_case_forms(self):
        import move_pictures as mp
        page = ("[[page 57]]\n[[cont]]and so the road went on, and we\n\n[[image: men and horses]]\n[[caption]] On the Road\n\n"
                "[[cont]]came to the river. Then we camped.\n\nAt night it rained, and the\n\n[[image: a tent]]\n[[caption]] Camp\n\n"
                "tent leaked.\n")
        new, n = mp.move(page)
        self.assertEqual(n, 2)
        self.assertEqual(mp.move("driven in a\n\n[[image: horses]]\n[[caption]] Laden\n\n‘string,’ as they say."),
                         ("driven in a ‘string,’ as they say.\n\n[[image: horses]]\n[[caption]] Laden", 1))  # *Muskeg* p0102
        self.assertEqual(new, "[[page 57]]\n[[cont]]and so the road went on, and we came to the river. Then we camped.\n\n"
                              "[[image: men and horses]]\n[[caption]] On the Road\n\nAt night it rained, and the tent leaked.\n\n"
                              "[[image: a tent]]\n[[caption]] Camp\n")

    def test_picture_at_page_top_before_cont(self):
        # *Life in Japan* (2026-11-29): a cut at the top of a page, typed before the paragraph that continues from
        # the page before: the [[cont]] was no longer at the page top and the join was dropped
        import move_pictures as mp
        page = ("[[page 6]]\n\n[[image: a street]]\n[[caption]] A Street\n\n[[image: a bay]]\n[[caption]] A Bay\n\n"
                "[[cont]]to go by train, for the sea was rough.\n\nThe trip was quiet.\n")
        self.assertEqual(mp.move(page), ("[[page 6]]\n\n[[cont]]to go by train, for the sea was rough.\n\n"
                                          "[[image: a street]]\n[[caption]] A Street\n\n[[image: a bay]]\n[[caption]] A Bay\n\n"
                                          "The trip was quiet.\n", 2))
        # *Industrial Explorings* (2026-12-22): the picture typed on the line right after the page marker
        page = "[[page 25]]\n[[image: a wheel]]\n[[caption]] Driving.\n\n[[cont]]yard to be received.\n\nIn olden days.\n"
        self.assertEqual(mp.move(page), ("[[page 25]]\n\n[[cont]]yard to be received.\n\n[[image: a wheel]]\n"
                                          "[[caption]] Driving.\n\nIn olden days.\n", 1))
        # a picture at the top before a new paragraph stays
        page = "[[page 6]]\n\n[[image: a street]]\n[[caption]] A Street\n\nThe trip was quiet.\n"
        self.assertEqual(mp.move(page), (page, 0))

    def test_left_alone(self):
        import move_pictures as mp
        for page in ("We camped.\n\n[[image: a tent]]\n[[caption]] Camp\n\nthe next day was fine.",   # closed sentence, no [[cont]]
                     "# Chapter I\n\n[[image: a tent]]\n\n[[cont]]text",                               # after a heading
                     "Text that runs on\n\n[[image: a tent]]\n[[caption]] Camp\n\nThe next paragraph."):  # capital: a new paragraph
            self.assertEqual(mp.move(page), (page, 0))


class StrayCaptionThenCont(unittest.TestCase):
    """*Islam Lands* (2026-11-26): a plate's credit line typed as a second [[caption]] before an image, then the next
    page's [[cont]]: the compiler crashed (KeyError 'leaf_end') instead of warning."""

    def test_no_crash(self):
        book, warnings = comp(["[[page 1]]\n# Chapter I\n\nThe road ran on\n\n[[caption]] From a photograph by A",
                               "[[page 2]]\n[[cont]]to the river."])
        self.assertTrue(any("not after an image" in w for w in warnings), warnings)


class QualityAudit(unittest.TestCase):
    """tools/quality_audit.py: sampled re-transcription (Tom, 2026-12-06). No model calls: the replies are faked."""

    def setUp(self):
        import quality_audit as qa
        self.qa = qa
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_tokens_printed_form_styles_quotes(self):
        t = self.qa.tokens("[[page 3]]\nA [[corr teh|the]] <i>Nile</i> boat, 'tis said.[[fnref *]]\n\n[[fn *]] A note.")
        self.assertIn(("teh", ""), t)                      # the printed reading, as the re-reader types it
        self.assertIn(("Nile", "i"), t)
        self.assertIn(("’", ""), t)                        # straight quote curled as the compiler does
        self.assertEqual([x for x, _ in t].count("¶"), 1)
        self.assertIn(("[ref]", ""), t)
        self.assertIn(("[note]", ""), t)
        self.assertNotIn("3", [x for x, _ in t])           # the page line is not compared

    def test_one_error_found_by_two_readers_is_one_spot(self):
        text = "[[page 1]]\nHe went on the road and saw the man."
        sp = self.qa.page_spots(text, {"opus": "[[page 1]]\nHe went on the road and saw tho man.",
                                       "sonnet": "[[page 1]]\nHe went on the road and saw tho man."})
        self.assertEqual(len(sp), 1)
        self.assertEqual(sp[0]["by"], ["opus", "sonnet"])
        self.assertEqual(sp[0]["kind"], "misread letters")

    def test_kinds(self):
        text = "[[page 1]]\nThe <i>quick</i> fox, it is said, jump-ed over the the dog to-day."
        reread = "[[page 1]]\nThe quick fox; it is said, jumped over the dog to day."
        kinds = sorted(s["kind"] for s in self.qa.page_spots(text, {"opus": reread}))
        self.assertEqual(kinds, ["doubled word", "hyphenation", "hyphenation", "italics or small capitals", "punctuation"])
        self.assertEqual(self.qa.classify([("Café", "")], [("Cafe", "")]), "diacritics")
        # a table's separator row is markup: a re-reading without it has no difference there
        table = "[[page 1]]\n| Name | Height |\n|---|:---:|\n| Oak | 30 feet |"
        self.assertEqual(self.qa.page_spots(table, {"opus": "[[page 1]]\n| Name | Height |\n| Oak | 30 feet |"}), [])
        self.assertEqual(self.qa.classify([("’", "")], [("‘", "")]), "apostrophe or quotation mark")

    def test_every_planted_error_is_a_spot(self):
        """The old audit's planted errors, kept as a fixture: each one planted into a page must come out as a difference."""
        import random as _r, audit_sample
        plain = ("We left the harbour to-day at noon, and the wind, which had been against us since Monday, "
                 "came round to the west. The captain shewed us the chart of the coast, and these islands "
                 "lay in a long line before us; it was a sight of great beauty. Some of the passengers went "
                 "below, but the rest of us stayed on deck to watch the shore, where the people of the villages "
                 "were gathering in the evening light. Everyone said the voyage would be short, and in the end "
                 "it was, for we reached the island before the moon rose over the hills behind the town.")
        planted, seeds = audit_sample.plant(plain, _r.Random(4))
        self.assertGreaterEqual(len(seeds), 3)
        spots = self.qa.page_spots(plain, {"opus": planted})
        self.assertEqual(len(spots), len(seeds), [s["text"] + " / " + s["readings"]["opus"] for s in spots])

    def test_sample_is_stratified_and_repeatable(self):
        pool = [{"book": f"b{i % 9}", "leaf": f"p{i:04d}", "words": 250, "date": f"2026-11-{10 + i % 9:02d}",
                 "scan": ("grey", "black-white", "dark")[i % 3 if i % 9 else 2]} for i in range(900)]
        a, b = self.qa.draw(pool, 120, 7), self.qa.draw(pool, 120, 7)
        self.assertEqual(a, b)
        self.assertEqual(len(a["pages"]), 120)
        self.assertTrue(all(v["sampled"] >= min(15, v["pages"]) for v in a["strata"].values()))
        self.assertNotEqual([p["leaf"] for p in self.qa.draw(pool, 120, 8)["pages"]], [p["leaf"] for p in a["pages"]])

    def test_only_cached_pages_are_sampled(self):
        """A page whose image is not in the book's Drive cache cannot be checked (Plunket's cache holds 58 of 212 leaves)."""
        books = os.path.join(self.tmp, "books")
        b = os.path.join(books, "sample-journey-doe")
        shutil.copytree(SAMPLE, b)
        src = json.load(open(os.path.join(b, "source.json"), encoding="utf-8"))
        src["parts"] = [{"name": "pages-001.zip", "files": ["p0002.jpg", "p0003.jpg"], "drive_id": "x", "sha256": "0"}]
        json.dump(src, open(os.path.join(b, "source.json"), "w"))
        from unittest import mock
        skipped = {}
        with mock.patch.object(self.qa, "MIN_WORDS", 5):
            pool = self.qa.corpus(books, {}, skipped)
        self.assertTrue(pool)
        self.assertEqual({p["leaf"] for p in pool} - {"p0002", "p0003"}, set())
        self.assertGreater(skipped.get("sample-journey-doe", 0), 0)
        self.assertIn(self.qa.text_leaf(b), ("p0002", "p0003"))
        # a book compiled from other books has no scans of its own, and its text is checked in those
        open(os.path.join(b, "compile.json"), "w").write("{}")
        with mock.patch.object(self.qa, "MIN_WORDS", 5):
            self.assertEqual(self.qa.corpus(books, {}, {}), [])

    def test_estimate(self):
        lo, hi = self.qa.poisson_ci(0)
        self.assertAlmostEqual(hi, 3.689, places=2)
        lo, hi = self.qa.poisson_ci(10)
        self.assertAlmostEqual(lo, 4.795, places=2)
        self.assertAlmostEqual(hi, 18.39, places=1)
        e = self.qa.estimate([{"stratum": "a", "words": 1000, "errors": 1}] * 10)
        self.assertAlmostEqual(e["rate"], 1.0)
        self.assertLess(e["low"], 1.0)
        self.assertGreater(e["high"], 1.0)
        e0 = self.qa.estimate([{"stratum": "a", "words": 1000, "errors": 0}] * 10)
        self.assertEqual(e0["rate"], 0)
        self.assertAlmostEqual(e0["high"], 0.369, places=2)       # an upper bound even when nothing is found
        self.assertAlmostEqual(self.qa.chapman(10, 8, 6), 99 / 7 - 1)
        self.assertEqual(self.qa.book_pages_needed(0.2, 250), 40)
        self.assertEqual(self.qa.book_pages_needed(1.0, 250), 10)
        self.assertEqual(self.qa.book_pages_needed(0.5, 250), 16)

    def test_an_error_found_by_either_reader_is_counted(self):
        """Tom, 2026-12-22: the first audit logged 1 error where 4 were confirmed, 3 found by the second reader."""
        run = os.path.join(self.tmp, "run")
        os.makedirs(run)
        pages = [{"book": "b", "leaf": f"p000{i}", "words": 100, "stratum": "s"} for i in (1, 2)]
        json.dump({"kind": "weekly", "readers": ["reader", "checker"], "seed": "x", "pages": pages,
                   "strata": {"s": {"words": 1000}}}, open(os.path.join(run, "sample.json"), "w"))
        json.dump([{"book": "b", "leaf": "p0001"}, {"book": "b", "leaf": "p0002", "not_comparable": ["reader"]}],
                  open(os.path.join(run, "pages.json"), "w"))
        with open(os.path.join(run, "spots.jsonl"), "w") as f:
            for leaf in ("p0001", "p0002"):
                f.write(json.dumps({"id": f"b:{leaf}:1", "book": "b", "leaf": leaf, "text": "a", "kind": "wrong word",
                                    "before": "", "after": "", "by": ["checker"], "readings": {"checker": "o"}}) + "\n")
        with open(os.path.join(run, "confirm.jsonl"), "w") as f:
            for leaf in ("p0001", "p0002"):
                f.write(json.dumps({"spot": f"b:{leaf}:1", "verdict": "text", "printed": "o"}) + "\n")
        r = self.qa.summarize(run)
        self.assertEqual(r["overall"]["errors"], 2)
        self.assertEqual(r["overall"]["words"], 200)       # the page only the checker could compare is counted
        self.assertAlmostEqual(r["overall"]["rate"], 10.0)
        self.assertEqual(r["first"]["errors"], 0)
        self.assertIn("Found by reader alone", self.qa.report_md(r))

    def test_book_check_end_to_end(self):
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            self._book_check_end_to_end()

    def _book_check_end_to_end(self):
        from unittest import mock
        from types import SimpleNamespace as NS
        qa = self.qa
        book = os.path.join(self.tmp, "sample-journey-doe")
        shutil.copytree(SAMPLE, book)
        run = os.path.join(self.tmp, "check")
        with mock.patch.object(qa, "QDIR", os.path.join(self.tmp, "q")), mock.patch.object(qa, "MIN_WORDS", 20):
            qa.cmd_sample(NS(run=run, book=book, pages=3, seed=None, date=None, readers=None))
            s = json.load(open(os.path.join(run, "sample.json"), encoding="utf-8"))
            self.assertEqual(len(s["pages"]), 3)
            with self.assertRaises(SystemExit):           # drawn once
                qa.cmd_sample(NS(run=run, book=book, pages=3, seed=None, date=None, readers=None))
            # fake re-readings: the first page with one word changed, the others the same as the text
            for k, p in enumerate(s["pages"]):
                t = open(os.path.join(book, "pages", p["leaf"] + ".txt"), encoding="utf-8").read()
                if k == 0:
                    w = re.findall(r"\b[a-z]{5,}\b", t.split("\n", 1)[1])[2]
                    t = t.replace(w, w[:-1] + ("x" if w[-1] != "x" else "y"), 1)
                d = os.path.join(run, "read", "reader", p["book"])
                os.makedirs(d, exist_ok=True)
                open(os.path.join(d, p["leaf"] + ".txt"), "w", encoding="utf-8").write(t)
            qa.cmd_compare(NS(run=run))
            spots = qa.load_spots(run)
            self.assertEqual(len(spots), 1)
            sp = spots[0]
            # the blind decision picks the re-reading: still to be confirmed on the scan
            lab = [l for l, t, who in qa.labelled(sp, s["seed"]) if "reader" in who][0]
            os.makedirs(os.path.join(run, "decide"))
            open(os.path.join(run, "decide", f"{sp['book']}__{sp['leaf']}.txt"), "w").write(json.dumps({"spot": 1, "printed": lab, "sure": "high"}))
            self.assertEqual(qa.statuses(run)[sp["id"]]["state"], "to confirm")
            with self.assertRaises(SystemExit):
                qa.cmd_report(NS(run=run, final=True))
            with self.assertRaises(SystemExit):           # an error of the text needs the printed reading
                qa.cmd_confirm(NS(run=run, spot=sp["id"], verdict="text", printed=None, kind=None, by="t", note=None))
            qa.cmd_confirm(NS(run=run, spot=sp["id"], verdict="text", printed="", kind=None, by="t", note=None))   # nothing printed: allowed
            self.assertEqual(json.loads(open(os.path.join(run, "confirm.jsonl")).read().splitlines()[-1])["printed"], "")
            qa.cmd_confirm(NS(run=run, spot=sp["id"], verdict="text", printed=sp["readings"]["reader"], kind=None, by="t", note=None))
            r = qa.summarize(run)
            self.assertEqual(r["overall"]["errors"], 1)
            self.assertEqual(r["pending"], 0)
            qa.cmd_report(NS(run=run, final=True))
            self.assertFalse(os.path.exists(os.path.join(self.tmp, "q", "audits.jsonl")))   # a book check is not a weekly audit
            self.assertEqual(len(qa.audits(os.path.join(self.tmp, "q", "book_checks.jsonl"))), 1)
            qa.cmd_report(NS(run=run, final=True))
            self.assertEqual(len(qa.audits(os.path.join(self.tmp, "q", "book_checks.jsonl"))), 1)      # once per version

    def test_decision_for_the_text_settles_a_spot(self):
        from types import SimpleNamespace as NS
        qa = self.qa
        run = os.path.join(self.tmp, "r")
        os.makedirs(os.path.join(run, "decide"))
        sp = {"id": "b:p0001:1", "book": "b", "leaf": "p0001", "text": "the", "readings": {"reader": "tho"}, "by": ["reader"],
              "kind": "misread letters", "before": "", "after": "", "i1": 0, "i2": 1}
        open(os.path.join(run, "spots.jsonl"), "w").write(json.dumps(sp) + "\n")
        json.dump({"seed": "x"}, open(os.path.join(run, "sample.json"), "w"))
        lab = [l for l, t, who in qa.labelled(sp, "x") if "text" in who][0]
        for sure, state in (("low", "to confirm"), ("medium", "reread")):
            open(os.path.join(run, "decide", "b__p0001.txt"), "w").write(json.dumps({"spot": 1, "printed": lab, "sure": sure}))
            self.assertEqual(qa.statuses(run)[sp["id"]]["state"], state)

    def test_preflight_audit_record(self):
        old = {"version": 2, "date": "2026-12-05", "pages": 6, "recall": "30/30", "real_errors": 0, "fixed": 0}
        self.assertEqual(preflight.audit_problems({"version": 2, "audit": old}), [])
        self.assertTrue(preflight.audit_problems({"version": 2, "audit": dict(old, date="2026-12-10")}))
        self.assertEqual(preflight.audit_problems({"version": 2, "audit": dict(old, date="2026-12-10", note="text unchanged except listed fixes")}), [])
        new = {"method": "retranscription", "version": 1, "date": "2026-12-10", "pages": 20, "words": 5000, "differences": 9, "errors": 2, "fixed": 2}
        self.assertEqual(preflight.audit_problems({"version": 1, "audit": new}), [])
        self.assertTrue(preflight.audit_problems({"version": 1, "audit": dict(new, fixed=1)}))
        self.assertTrue(preflight.audit_problems({"version": 2, "audit": new}))
        self.assertTrue(preflight.audit_problems({"version": 1, "audit": {k: v for k, v in new.items() if k != "words"}}))

    def test_allocate_fits_many_strata_in_a_small_sample(self):
        """A periodic audit of 60 pages over more than four strata: the floors of 15 would sum past 60 (2026-12-17)."""
        sizes = {f"s{k}": (1000 * (k + 1), 50) for k in range(6)}
        alloc = self.qa.allocate(sizes, 60)
        self.assertEqual(sum(alloc.values()), 60)
        self.assertTrue(all(v >= 10 for v in alloc.values()))

    def test_ledger_quality_lines(self):
        """The audit is due every `audit_every` books published (data/quality/config.json; notes/quality.md)."""
        repo = self.tmp
        q = os.path.join(repo, "data", "quality")
        os.makedirs(q)
        json.dump({"audit_every": 3}, open(os.path.join(q, "config.json"), "w"))
        pub = os.path.join(repo, "data", "published.json")
        json.dump({"a": "2026-12-01T00:00:00Z", "b": "2026-12-02T00:00:00Z"}, open(pub, "w"))
        self.assertIn("2 of 3", ledger.quality_lines(repo)[0])
        json.dump({"a": "2026-12-01T00:00:00Z", "b": "2026-12-02T00:00:00Z", "c": "2026-12-03T00:00:00Z"}, open(pub, "w"))
        self.assertIn("QUALITY AUDIT DUE", ledger.quality_lines(repo)[0])
        os.makedirs(os.path.join(q, "runs", "2026-12-07"))
        self.assertIn("IN PROGRESS", ledger.quality_lines(repo)[0])
        with open(os.path.join(q, "audits.jsonl"), "w") as f:
            f.write(json.dumps({"run": "2026-12-07", "date": "2026-12-07"}) + "\n")
        json.dump([{"book": "b", "status": "to apply"}, {"book": "b", "status": "applied"}], open(os.path.join(q, "errors.json"), "w"))
        lines = ledger.quality_lines(repo)
        self.assertIn("0 of 3", lines[0])
        self.assertTrue(any(l.startswith("1 confirmed errors") for l in lines))

    def test_quality_page(self):
        out = self.tmp
        build_site.build_quality(out, [], "## How\n\nPlain text.")
        page = open(os.path.join(out, "quality.html"), encoding="utf-8").read()
        self.assertIn("has not yet been finished", page)
        es = [{"date": "2026-12-07", "pages": 240, "books": 120, "words": 61000, "errors": 12, "rate": 0.2, "low": 0.1, "high": 0.34,
               "kinds": {"punctuation": 5, "italics or small capitals": 7}},
              {"date": "2026-12-14", "pages": 240, "books": 118, "words": 60500, "errors": 9, "rate": 0.15, "low": 0.07, "high": 0.28, "kinds": {}}]
        build_site.build_quality(out, es, "## How\n\nPlain text.")
        page = open(os.path.join(out, "quality.html"), encoding="utf-8").read()
        self.assertIn("0.15 per 1,000 words", page)
        self.assertIn("<svg", page)
        self.assertIn('role="img"', page)
        self.assertIn("21 errors in 121,500 words", page)
        self.assertNotRegex(page, r'(src|href)="https?://(?!github\.com|creativecommons\.org)')
        self.assertNotIn("<script>", page)


class QualityRaisedLetters(unittest.TestCase):
    def test_raised_characters_match_sup_markup(self):
        import quality_audit as qa
        self.assertEqual(qa.tokens("y<sup>e</sup> M<sup>r</sup> W<sup>m</sup> xij<sup>d</sup>"),
                         qa.tokens("yᵉ Mʳ Wᵐ xijᵈ"))
        self.assertNotEqual(qa.tokens("y<sup>e</sup>"), qa.tokens("yᵗ"))


class Llm(unittest.TestCase):
    """tools/llm.py: vendor-neutral model calls (notes/preferences.md 2026-12-17)."""

    def setUp(self):
        import llm
        self.llm = llm

    def test_roles_resolve_per_backend(self):
        from unittest import mock
        roles = json.load(open(os.path.join(REPO, "data", "models.json")))["claude"]["roles"]
        with mock.patch.dict(os.environ, {"MB_BACKEND": "claude"}):
            self.assertEqual(self.llm.resolve("reader"), ("claude", roles["reader"]))
            self.assertEqual(self.llm.resolve("checker"), ("claude", roles["checker"]))
            self.assertEqual(self.llm.resolve("haiku"), ("claude", "haiku"))          # a bare model name
        with mock.patch.dict(os.environ, {"MB_BACKEND": "gemini"}):
            self.assertEqual(self.llm.resolve("reader")[0], "gemini")
            self.assertEqual(self.llm.resolve("codex:gpt-x"), ("codex", "gpt-x"))   # an explicit backend wins
        cfg = json.load(open(os.path.join(REPO, "data", "models.json")))
        for b, c in cfg.items():
            if isinstance(c, dict) and "roles" in c:
                self.assertNotEqual(c["roles"]["reader"], c["roles"]["checker"], f"{b}: reader and checker must differ")

    def test_fable_is_refused(self):
        with self.assertRaises(SystemExit):
            self.llm.resolve("claude:fable")
        with self.assertRaises(SystemExit):
            self.llm.resolve("claude:claude-fable-5-2")

    def test_images_named_in_the_prompt(self):
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d)
        a, b = os.path.join(d, "p0001.jpg"), os.path.join(d, "p0001-a.png")
        for f in (a, b):
            open(f, "wb").close()
        p = f"The page image is the file {a} — look at it. Halves: {b} and {b}. Missing: {d}/nothere.jpg."
        self.assertEqual(self.llm.images_in(p), [a, b])

    def test_gemini_and_codex_command_lines(self):
        """The two backends not yet used in a session: their command lines and reply parsing (mocked)."""
        from unittest import mock
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d)
        img = os.path.join(d, "p0001.jpg"); open(img, "wb").close()
        seen = {}

        def fake_run(cmd, **kw):
            seen["cmd"] = cmd
            if cmd[0] == "gemini":
                return subprocess.CompletedProcess(cmd, 0, json.dumps({"response": "[[page 1]]\nText.", "stats": {}}), "")
            out = cmd[cmd.index("--output-last-message") + 1]
            open(out, "w").write("[[page 1]]\nText.")
            return subprocess.CompletedProcess(cmd, 0, "", "")
        with mock.patch.object(self.llm.subprocess, "run", fake_run):
            t, rec = self.llm.run(f"Read {img}.", "gemini:gm-pro", cwd=d)
            self.assertEqual(t, "[[page 1]]\nText.")
            self.assertIn("@" + img, seen["cmd"][seen["cmd"].index("-p") + 1])
            t, rec = self.llm.run(f"Read {img}.", "codex:gpt-x", cwd=d)
            self.assertEqual(t, "[[page 1]]\nText.")
            self.assertEqual(seen["cmd"][seen["cmd"].index("-i") + 1], img)
            self.assertEqual(rec["model"], "codex:gpt-x")


def _has_playwright():
    if not shutil.which("node"):
        return False
    return subprocess.run(["node", "-e", "require('playwright')"], capture_output=True).returncode == 0


class Look(unittest.TestCase):
    """tools/look.py, the rendered look of notes/workflow.md §7 (skill `verify`, Tom 2026-12-18 part C)."""

    def _site(self, pages):
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d)
        b = os.path.join(d, "books", "bk"); os.makedirs(b)
        open(os.path.join(b, "index.html"), "w").write("<html><body><h1>Book</h1></body></html>")
        for name, body in pages.items():
            open(os.path.join(b, name), "w").write(f"<html><body>{body}</body></html>")
        return d, b

    def test_the_pages_chosen(self):
        import look
        pages = {f"{i:02d}.html": "<p>Text.</p>" for i in range(1, 13)}
        pages["05.html"] = '<p>Text.</p><figure><img src="images/x.jpg"></figure>'
        pages["07.html"] = '<p>Text.</p><section class="notes"><p>A note.</p></section>'
        d, b = self._site(pages)
        got = [(x["file"], x["why"]) for x in look.choose_pages(b)]
        self.assertEqual(got, [("index.html", "book page"), ("01.html", "first"), ("02.html", "second"),
                               ("05.html", "illustration"), ("07.html", "notes"), ("10.html", "late"),
                               ("12.html", "last")])
        d, b = self._site({"01.html": "<p>Only.</p>"})          # a short book: each page once
        self.assertEqual([x["file"] for x in look.choose_pages(b)], ["index.html", "01.html"])

    @unittest.skipUnless(_has_playwright(), "needs node with Playwright (the cloud container has both)")
    def test_problems_seen_in_the_browser(self):
        import look
        d, b = self._site({"01.html": "<p>Fine.</p>",
                           "02.html": '<figure><img src="images/missing.jpg"></figure><div style="width:3000px">wide</div>'})
        out = os.path.join(d, "out")
        recs = {(r["page"], r["width"]): r for r in look.look(d, "bk", out)}
        self.assertEqual(recs[("01.html", 390)]["problems"], [])
        narrow = " ".join(recs[("02.html", 390)]["problems"])
        self.assertIn("picture not loaded: images/missing.jpg", narrow)
        self.assertIn("wider than the window", narrow)
        self.assertTrue(os.path.exists(os.path.join(out, "02-1280.png")))
        self.assertTrue(os.path.exists(os.path.join(out, "look.json")))


class ScoreAgainstPublishedPages(unittest.TestCase):
    """tools/score.py score with a published book's page files as the gold (notes/improvement.md "Benchmarks"):
    until 2026-12-18 the gold was not normalized, and a draft identical in its words scored about 3.5% CER."""

    def test_page_files_as_gold(self):
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d)
        gold, run = os.path.join(d, "gold"), os.path.join(d, "runs", "r1")
        os.makedirs(gold); os.makedirs(run)
        open(os.path.join(gold, "p0001.txt"), "w").write(
            "[[page 12]]\n[[cont]]said <i>he</i>, \u201cin the [[corr tewn|town]]\u201d\n\nand so on.[[fnref 1]]\n\n[[fn 1]] A note.\n")
        open(os.path.join(run, "p0001.txt"), "w").write(
            "[[page 12]]\nsaid <i>he</i>, \"in the tewn\" and so on.[[fnref 1]]\n\n[[fn 1]] A note.\n")
        out = subprocess.run([sys.executable, os.path.join(REPO, "tools", "score.py"), "score", "--runs",
                              os.path.join(d, "runs"), "--gold", gold, "--lang", "en"],
                             capture_output=True, text=True, check=True).stdout
        row = next(l for l in out.splitlines() if l.startswith("r1"))
        cer, sub, ins, dele = row.split()[3:7]
        self.assertEqual((float(cer), sub, ins, dele), (0.0, "0", "0", "0"), out)
        self.assertIn("100.0% 100.0%", row)              # italics compared against the gold's own


class LlmPinnedAndServed(unittest.TestCase):
    """tools/llm.py and data/models.json (Tom, 2026-12-18, part A): claude roles pinned to exact IDs, an effort per
    role passed as --effort, and the model that actually served each call recorded and flagged when it differs."""

    def setUp(self):
        import llm
        self.llm = llm
        self.cfg = json.load(open(os.path.join(REPO, "data", "models.json")))["claude"]

    def test_claude_roles_pinned_with_an_effort_each(self):
        for role, model in self.cfg["roles"].items():
            self.assertRegex(model, r"^claude-[a-z]+-\d", f"{role}: an exact model ID, not an alias")
            self.assertIn(self.cfg["effort"][role], self.llm.EFFORTS, role)

    def test_effort_from_the_role_or_the_spec(self):
        from unittest import mock
        with mock.patch.dict(os.environ, {"MB_BACKEND": "claude"}), \
                mock.patch.object(self.llm, "config", lambda: {"claude": {
                    "roles": {"reader": "claude-x-1", "checker": "claude-y-1"},
                    "effort": {"reader": "medium", "checker": "high"}}}):
            self.assertEqual(self.llm.resolve_full("reader"), ("claude", "claude-x-1", "medium"))
            self.assertEqual(self.llm.resolve_full("checker"), ("claude", "claude-y-1", "high"))
            self.assertEqual(self.llm.resolve_full("reader@low"), ("claude", "claude-x-1", "low"))
            self.assertEqual(self.llm.resolve_full("claude:claude-x-1"), ("claude", "claude-x-1", "medium"))
            self.assertEqual(self.llm.resolve_full("claude-z-2"), ("claude", "claude-z-2", None))
            self.assertEqual(self.llm.resolve("reader@low"), ("claude", "claude-x-1"))
            self.assertEqual(self.llm.resolve_full("codex:gpt-x@high"), ("codex", "gpt-x", None))
            with self.assertRaises(SystemExit):
                self.llm.resolve_full("reader@extreme")

    def _fake_claude(self, served, seen):
        def fake_run(cmd, **kw):
            seen["cmd"] = cmd
            out = {"result": "[[page 1]]\nText.", "is_error": False, "total_cost_usd": 0.01, "num_turns": 2,
                   "usage": {"output_tokens": 9},
                   "modelUsage": {"claude-haiku-5-5": {"outputTokens": 3}, served: {"outputTokens": 40}}}
            return subprocess.CompletedProcess(cmd, 0, json.dumps(out), "")
        return fake_run

    def test_effort_on_the_command_line_and_the_model_served(self):
        import io
        from unittest import mock
        seen = {}
        with mock.patch.object(self.llm.subprocess, "run", self._fake_claude("claude-x-1[1m]", seen)), \
                mock.patch.object(sys, "stderr", io.StringIO()) as err:
            t, rec = self.llm.run("Read.", "claude:claude-x-1@low", cwd=tempfile.gettempdir())
        self.assertEqual(seen["cmd"][seen["cmd"].index("--effort") + 1], "low")
        self.assertEqual((rec["model"], rec["effort"], rec["served"]),
                         ("claude:claude-x-1", "low", "claude:claude-x-1[1m]"))
        self.assertNotIn("served_differs", rec)
        self.assertEqual(err.getvalue(), "")

    def test_a_different_model_served_is_said_plainly(self):
        import io
        from unittest import mock
        seen = {}
        with mock.patch.object(self.llm.subprocess, "run", self._fake_claude("claude-x-2", seen)), \
                mock.patch.object(sys, "stderr", io.StringIO()) as err:
            t, rec = self.llm.run("Read.", "claude:claude-x-1", cwd=tempfile.gettempdir())
        self.assertNotIn("--effort", seen["cmd"])            # no effort named: the command line's default
        self.assertTrue(rec["served_differs"])
        self.assertEqual(rec["served"], "claude:claude-x-2")
        self.assertIn("MODEL DIFFERS: asked for claude:claude-x-1, served by claude:claude-x-2", err.getvalue())


class Guard(unittest.TestCase):
    """tools/guard.py: three rules of AGENTS.md that were prose only until 2026-12-18 (Tom's go-ahead of that day):
    scans stay out of the repository, the site loads nothing from outside, a check is not changed with a book it judges."""

    def test_files(self):
        ok = [("books/a-book/images/p0012-1.jpg", 150_000), ("wip/a-book/images/cover.jpg", 90_000), ("site/assets/logo.svg", 500),
              ("tests/sample/selftest.png", 13_000), ("books/a-book/pages/p0012.txt", 2_000), ("data/queue.json", 140_000)]
        self.assertEqual(guard.file_problems(ok), [])
        bad = guard.file_problems([("wip/a-book/src/abook_jp2.zip", 1000), ("wip/a-book/draft/p0012.jpg", 200_000),
                                   ("books/a-book/a-book.epub", 1000), ("notes/scan.PDF", 1000),
                                   ("books/a-book/images/p0012-1.jpg", guard.MAX_BYTES + 1)])
        self.assertEqual(len(bad), 5)
        self.assertIn("page images stay in the session scratchpad", bad[1])
        self.assertIn("over the limit", bad[4])

    def test_site_loads(self):
        fine = """<link rel="stylesheet" href="../assets/site.css"><link rel="canonical" href="https://www.gally.net/miscellaneous-books/">
            <script src="../assets/site.js"></script><img src="images/cover.jpg" alt=""><img src="data:image/png;base64,AAAA" alt="">
            <a href="https://archive.org/details/abook">the scan</a> <a href="https://github.com/o/r/releases/download/a/a.epub">EPUB</a>
            <details><summary>Pages</summary><iframe src="https://archive.org/embed/abook" loading="lazy"></iframe></details>
            <svg xmlns="http://www.w3.org/2000/svg"></svg><p style="background: url(images/x.jpg)">x</p>"""
        self.assertEqual(guard.html_problems(fine), [])
        for bad in ['<script src="https://cdn.example.org/x.js"></script>', "<script src='//cdn.example.org/x.js'></script>",
                    '<link href="https://fonts.example.org/css?f=A" rel="stylesheet">', '<link rel="preconnect" href="https://fonts.example.org">',
                    '<img alt="" src="https://tracker.example.org/p.gif">', '<img alt="" srcset="a.jpg 1x, https://img.example.org/b.jpg 2x">',
                    '<iframe src="https://video.example.org/embed/1"></iframe>', '<style>@import url("https://fonts.example.org/a.css");</style>',
                    '<p style="background: url(https://img.example.org/a.png)">x</p>',
                    '<script>fetch("https://api.example.org/count")</script>']:
            self.assertEqual(len(guard.html_problems(bad)), 1, bad)
        self.assertEqual(guard.css_problems("a { background: url(../img/a.png) } @font-face { src: url('fonts/a.woff2') }"), [])
        self.assertEqual(len(guard.css_problems("@font-face { src: url(https://fonts.example.org/a.woff2) }")), 1)
        self.assertEqual(guard.script_problems('f.src = "https://archive.org/embed/" + id; // a/b, x//y'), [])

    def test_the_site_as_built(self):
        """The site's own assets, and the sample book built as a site."""
        self.assertEqual(guard.site_problems(os.path.join(REPO, "site")), [])
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        build_site.build_book(tmp, SAMPLE)
        self.assertTrue(any(n.endswith(".html") for _, _, names in os.walk(tmp) for n in names))
        self.assertEqual(guard.site_problems(tmp), [])
        open(os.path.join(tmp, "x.html"), "w").write('<script src="https://cdn.example.org/x.js"></script>')
        self.assertEqual(guard.site_problems(tmp), ["x.html: <script src> loads https://cdn.example.org/x.js"])

    def test_a_check_is_not_changed_with_a_book_it_judges(self):
        def versions(table):
            return lambda path, where: table.get((path, where))
        new = versions({("books/b/book.json", "head"): 1})
        bump = versions({("books/b/book.json", "base"): 1, ("books/b/book.json", "head"): 2})
        same = versions({("books/b/book.json", "base"): 1, ("books/b/book.json", "head"): 1})
        book, check, test_added, test_cut = ("books/b/book.json", 40, 0), ("tools/preflight.py", 3, 1), ("tests/test_tools.py", 12, 0), ("tests/test_tools.py", 12, 2)
        self.assertEqual(guard.pr_problems([book, ("tools/render_html.py", 5, 2), test_added], new), [])      # a tool fix with its test, and a book
        self.assertEqual(guard.pr_problems([check, test_cut], new), [])                                        # a check fixed on its own
        self.assertEqual(guard.pr_problems([book, check], same), [])                                           # the book is not published by this change
        for changes, v in (([book, check], new), ([book, test_cut], bump), ([book, (".github/workflows/pages.yml", 1, 1)], new),
                           ([book, (".claude/settings.json", 0, 3)], bump), ([book, ("data/quality/config.json", 1, 1)], new)):
            got = guard.pr_problems(changes, v)
            self.assertEqual(len(got), 1, changes)
            self.assertIn("b (version", got[0])

    def test_an_audit_publishes_its_own_fixes(self):
        """Tom, 2026-12-29. Only the audit's two keys of the settings, with a logged run, and only new versions."""
        bump = {("books/b/book.json", "base"): 1, ("books/b/book.json", "head"): 2}
        new = {("books/b/book.json", "head"): 1}
        old = {"weekly_pages": 60, "book_check_pages": 40, "book_check_why": "a"}
        audit = dict(old, book_check_pages=30, book_check_why="b")
        book, settings, log = ("books/b/book.json", 4, 1), ("data/quality/config.json", 2, 2), ("data/quality/audits.jsonl", 1, 0)

        def problems(changes, versions=bump, after=audit):
            return guard.pr_problems(changes, lambda p, w: versions.get((p, w)), {"base": old, "head": after}.get)
        self.assertEqual(problems([book, settings, log]), [])
        self.assertEqual(len(problems([book, settings])), 1)                                       # no audit logged
        self.assertEqual(len(problems([book, settings, log], versions=new)), 1)                    # a new book
        self.assertEqual(len(problems([book, settings, log], after=dict(audit, weekly_pages=5))), 1)  # another setting
        self.assertEqual(len(problems([book, settings, log, ("tools/preflight.py", 1, 1)])), 1)    # another check

    def test_changes_read_from_git(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)

        def git(*a):
            subprocess.run(["git", "-C", tmp, "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false", *a],
                           check=True, capture_output=True)

        def put(path, text):
            os.makedirs(os.path.dirname(os.path.join(tmp, path)), exist_ok=True)
            open(os.path.join(tmp, path), "w").write(text)
        git("init", "-q", "-b", "main")
        put("tools/preflight.py", "a = 1\nb = 2\n")
        put("books/old/book.json", '{"id": "old", "version": 1}')
        git("add", "-A"); git("commit", "-q", "-m", "base")
        git("checkout", "-q", "-b", "work")
        put("books/new/book.json", '{"id": "new", "version": 1}')
        put("books/old/book.json", '{"id": "old", "version": 1, "summary": "s"}')
        git("add", "-A"); git("commit", "-q", "-m", "a book")
        changes, version_at = guard.git_changes("main", tmp)[:2]
        self.assertEqual(sorted(p for p, _, _ in changes), ["books/new/book.json", "books/old/book.json"])
        self.assertEqual((version_at("books/new/book.json", "base"), version_at("books/new/book.json", "head")), (None, 1))
        self.assertEqual(guard.pr_problems(changes, version_at), [])
        put("tools/preflight.py", "a = 1\n")
        git("add", "-A"); git("commit", "-q", "-m", "and the check")
        got = guard.pr_problems(*guard.git_changes("main", tmp))
        self.assertEqual(len(got), 1)
        self.assertIn("new (version 1, new)", got[0])
        self.assertNotIn("old (", got[0])
        self.assertIn("tools/preflight.py", got[0])


class SkillLinks(unittest.TestCase):
    """The skills have one home, .agents/skills/ (any vendor's agent reads them); .claude/skills/ holds only links to
    them, because Claude Code loads skills from there (Tom, 2026-12-18, part C). A link left behind by a renamed
    skill, or a second copy that drifts, would go unnoticed: Claude Code says nothing about a skill it cannot load."""

    def test_every_skill_linked_once(self):
        home, links = os.path.join(REPO, ".agents", "skills"), os.path.join(REPO, ".claude", "skills")
        skills = sorted(n for n in os.listdir(home) if os.path.isfile(os.path.join(home, n, "SKILL.md")))
        self.assertIn("verify", skills)
        self.assertEqual(sorted(os.listdir(links)), skills)
        for n in skills:
            link = os.path.join(links, n)
            self.assertTrue(os.path.islink(link), f".claude/skills/{n}: a link, not a copy")
            self.assertEqual(os.readlink(link), f"../../.agents/skills/{n}")
            text = open(os.path.join(link, "SKILL.md"), encoding="utf-8").read()
            self.assertRegex(text, rf"^---\nname: {re.escape(n)}\ndescription: .+\n---\n")


class RepoFiles(unittest.TestCase):
    """AGENTS.md "Scans never enter the repo": every tracked file of this repository, as git lists them."""
    def test_this_repository(self):
        if not os.path.exists(os.path.join(REPO, ".git")):
            self.skipTest("not a git checkout")
        self.assertEqual(guard.file_problems(guard.tracked()), [])



class PrepPageNumbering(unittest.TestCase):
    """An uploader's images.zip numbers its pages from 001, not by four-digit leaf (Boxiana vol. I, 2026-12-29)."""
    def archive(self, names):
        import prep_pages
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        path = os.path.join(d, "x_images.zip")
        with zipfile.ZipFile(path, "w") as z:
            for n in names:
                z.writestr(n, b"")
        return prep_pages.members(path)

    def test_short_numbers_count_leaves_from_zero(self):
        got = self.archive(["x_002.jpg", "x_001.jpg", "x_003.jpg"])
        self.assertEqual([(k, n) for k, n, _ in got], [(0, "x_001.jpg"), (1, "x_002.jpg"), (2, "x_003.jpg")])

    def test_bare_numbers_count_leaves_from_zero(self):
        # Boxiana vol. IV (2026-12-29): 002.jpg to 715.jpg, no prefix, for leaves 0 to 713
        got = self.archive(["003.jpg", "002.jpg"])
        self.assertEqual([(k, n) for k, n, _ in got], [(0, "002.jpg"), (1, "003.jpg")])

    def test_four_digit_numbers_are_the_leaves(self):
        self.assertEqual([k for k, _, _ in self.archive(["x_0005.jp2", "x_0004.jp2"])], [4, 5])

    def test_a_gap_is_not_guessed(self):
        with self.assertRaises(SystemExit):
            self.archive(["x_001.jpg", "x_003.jpg"])
