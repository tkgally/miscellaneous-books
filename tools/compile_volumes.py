#!/usr/bin/env python3
"""Make one book out of the page files of several published volumes (first used for *Boxiana*, notes/boxiana.md).

  compile_volumes.py DIR        DIR = wip/<slug> or books/<slug>, holding compile.json and book.json

No text is transcribed or changed here: a correction is made in the volume's own page files and this is run again. The
pages written by hand for the one-volume edition (its title page, its editorial note) are in DIR/own/pNNNN.txt, with
numbers below the first volume's; everything else in DIR/pages and DIR/images is made anew on every run.

compile.json: {"image_max": 800,                       longest side of the pictures (default 1000)
  "parts": [{"book": "boxiana-egan-2",                 the volume: books/<book>, or wip/<book> if it is not there
             "offset": 2000,                           its leaf p0020 becomes p2020
             "pages": "II",                            its printed page 187 becomes page II.187, in [[page]] and <pref>
             "leaves": "p0020-p0612",                  what is taken
             "drop": ["p0008-p0011", "p0517"],         leaves inside that range left out
             "title": "Volume II", "subtitle": "First published in 1818",      the part's heading, on a leaf of its own
             "cuts": [{"from": ["p0145", "“Soon after peep"],    a passage given elsewhere in the book: from the first
                       "to": ["p0152", "was 50 minutes."],       of these words on that leaf to the last of the others
                       "line": "[<i>… page <pref to=\\"NS1426\\">426</pref>.</i>]"}],   and what stands in its place
             "divisions": {"p0601": {"title": "…"},    changes to the volume's own "divisions" entry at that leaf;
                           "p0007": null}}]}           null leaves the entry out, so its pages go on from the part's heading

A cut is made in the one book only, never in the volume. The words of "from" and "to" are as the page file has them and
stand once on their leaf. Notes go with the references that are cut; pictures and their captions stay, after the line;
a page with nothing left is left out. A cut may not take a "#" heading or a whole division.

Written into DIR/book.json: "divisions" (the volumes', renumbered; entries of the hand-written pages are kept),
"keep_hyphens", "ornaments", "toc_entries", and "source.items" (the leaves of each volume: an item without an
"ia_identifier" is a scan that is not at the Archive)."""
import argparse, glob, json, os, re, shutil, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEAF = re.compile(r"p(\d+)([a-z]?)")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def renumber(leaf, offset):
    """p0226a, 5000 -> p5226a; also in a longer name (p0030-2)."""
    m = LEAF.match(leaf)
    return f"p{int(m.group(1)) + offset:04d}{m.group(2)}" + leaf[m.end():]


def key(leaf):
    m = LEAF.match(leaf)
    return int(m.group(1)), m.group(2)


def span(leaves):
    """"p0008-p0011" or "p0517" -> (first, last), as keys."""
    a, _, b = leaves.partition("-")
    return key(a), key(b or a)


def convert(text, label):
    """One page file's text with its page number, and the page numbers it refers to, marked as the volume's:
    [[page 187]] -> [[page II.187]], <pref>187</pref> -> <pref to="II187">187</pref>."""
    text = re.sub(r"\A\[\[page (?!\?)([^\]]+)\]\]", lambda m: f"[[page {label}.{m.group(1)}]]", text)

    def ref(m):
        to = m.group(1) or re.sub(r"<[^>]+>", "", m.group(2))
        to = re.match(r"\w*", to).group(0)
        return f'<pref to="{label}{to}">{m.group(2)}</pref>' if to else m.group(0)
    return re.sub(r'<pref(?: to="(\w+)")?>(.*?)</pref>', ref, text)


NOTE = re.compile(r"\[\[fn ([^\[\]]+)\]\]")
FNREF = re.compile(r"\[\[fnref ([^\[\]]+)\]\]")
PICTURE = ("[[image:", "[[caption]]")


def split_page(text):
    """(page line, body, note lines) of one page file."""
    head, _, rest = text.partition("\n")
    lines = rest.strip("\n").split("\n")
    notes = [x for x in lines if x.startswith("[[fn ")]
    body = "\n".join(x for x in lines if not x.startswith("[[fn ")).strip("\n")
    return head, body, notes


def position(body, words, leaf, book):
    if body.count(words) != 1:
        sys.exit(f"{book} {leaf}: a cut's words {words!r} stand {body.count(words)} times on the leaf, not once")
    return body.index(words)


def balanced(body, leaf, book):
    for tag in ("blockquote", "verse", "i", "b", "sc", "sup", "sub"):
        if len(re.findall(f"<{tag}>", body)) != len(re.findall(f"</{tag}>", body)):
            sys.exit(f"{book} {leaf}: the cut leaves <{tag}> unbalanced: begin or end it outside the {tag}")


def cut(pages, spec, book, mark):
    """Make one cut in pages ({leaf: text}, in leaf order). `mark` stands where the line goes. A page with nothing
    left becomes None."""
    (a, first), (z, last) = spec["from"], spec["to"]
    leaves = list(pages)
    if a not in pages or z not in pages or leaves.index(z) < leaves.index(a):
        sys.exit(f"{book}: a cut from {a} to {z} is not within the pages taken (or overlaps another cut)")
    run = leaves[leaves.index(a):leaves.index(z) + 1]
    for leaf in run:
        if pages[leaf] is None:
            sys.exit(f"{book} {leaf}: two cuts overlap")
        head, body, notes = split_page(pages[leaf])
        i = position(body, first, leaf, book) if leaf == a else 0
        j = position(body, last, leaf, book) + len(last) if leaf == z else len(body)
        if j < i:
            sys.exit(f"{book} {leaf}: the cut ends before it begins")
        before, gone, after = body[:i].rstrip(), body[i:j], body[j:].lstrip(" ")
        if re.search(r"(?m)^(\[\[cont\]\])?# ", gone):
            sys.exit(f"{book} {leaf}: the cut takes a main heading")
        # an opening tag just before the words, whose end they hold, goes with them; so does a closing one just after
        while True:
            m = re.search(r"<(blockquote|verse|i|sc|b)>\s*\Z", before)
            if not (m and gone.count(f"</{m.group(1)}>") > gone.count(f"<{m.group(1)}>")):
                break
            before = before[:m.start()].rstrip()
        while True:
            n = re.match(r"\s*</(blockquote|verse|i|sc|b)>", after)
            if not (n and gone.count(f"<{n.group(1)}>") > gone.count(f"</{n.group(1)}>")):
                break
            after = after[n.end():]
        pictures = [x for x in gone.split("\n") if x.startswith(PICTURE)]
        kept = [before]
        if leaf == a:
            kept.append(mark)
        kept.append("\n".join(pictures))
        kept.append(after.strip("\n"))
        new = "\n\n".join(x for x in kept if x.strip())
        balanced(new, leaf, book)
        # the k-th note with a mark belongs to the k-th reference with it: keep the notes whose references stay
        seen, stays, out = {}, {}, []
        for where, part in (("before", body[:i]), ("gone", gone), ("after", body[j:])):
            for m in FNREF.findall(part):
                k = seen[m] = seen.get(m, 0) + 1
                stays[(m, k)] = where != "gone"
        count, keeping = {}, True
        for x in notes:
            m = NOTE.match(x).group(1)
            if m not in ("cont", "para"):
                count[m] = count.get(m, 0) + 1
                keeping = stays.get((m, count[m]), True)
            if keeping:
                out.append(x)
        new = "\n\n".join(x for x in [new] + out if x)
        pages[leaf] = f"{head}\n\n{new}\n" if new else None
    nxt = leaves[leaves.index(z) + 1] if leaves.index(z) + 1 < len(leaves) else None
    if nxt and pages[nxt] and split_page(pages[nxt])[1].startswith("[[cont]]") and not split_page(pages[z] or "\n")[1].strip():
        sys.exit(f"{book} {nxt}: it goes on from text that the cut took away")


def volume_dir(book, repo=REPO):
    for d in ("books", "wip"):
        p = os.path.join(repo, d, book)
        if os.path.exists(os.path.join(p, "book.json")) and os.path.isdir(os.path.join(p, "pages")):
            return p
    sys.exit(f"{book}: no pages in books/ or wip/")


def save_image(src, dest, longest):
    from PIL import Image
    im = Image.open(src)
    if max(im.size) <= longest:
        shutil.copyfile(src, dest)
    else:
        im.thumbnail((longest, longest), Image.LANCZOS)
        im.save(dest, quality=75, optimize=True)


def build(outdir, repo=REPO):
    spec = json.loads(read(os.path.join(outdir, "compile.json")))
    cfg = json.loads(read(os.path.join(outdir, "book.json")))
    own = sorted(glob.glob(os.path.join(outdir, "own", "p*.txt")))
    first = min(p["offset"] for p in spec["parts"])
    for d in ("pages", "images"):
        p = os.path.join(outdir, d)
        os.makedirs(p, exist_ok=True)
        for f in os.listdir(p):
            if LEAF.match(f):
                os.remove(os.path.join(p, f))
    for f in own:
        if key(os.path.basename(f))[0] >= first:
            sys.exit(f"{f}: a hand-written page must come before leaf {first}")
        shutil.copyfile(f, os.path.join(outdir, "pages", os.path.basename(f)))
    divisions = [d for d in cfg.get("divisions", []) if key(d["at"])[0] < first]
    keep, ornaments, entries, items, count = [], [], [], [], {}
    for part in spec["parts"]:
        off, src = part["offset"], volume_dir(part["book"], repo)
        vol = json.loads(read(os.path.join(src, "book.json")))
        a, b = span(part["leaves"])
        drop = [span(x) for x in part.get("drop", [])]

        def taken(leaf):
            return a <= key(leaf) <= b and not any(x <= key(leaf) <= y for x, y in drop)
        leaves = [f[:-4] for f in sorted(os.listdir(os.path.join(src, "pages"))) if LEAF.match(f) and taken(f[:-4])]
        if not leaves:
            sys.exit(f"{part['book']}: no page files in {part['leaves']}")
        head = f"p{a[0] + off - 1:04d}"
        with open(os.path.join(outdir, "pages", head + ".txt"), "w", encoding="utf-8") as f:
            f.write(f"[[page ?]]\n\n# {part['title']}\n" + (f"[[subtitle]] {part['subtitle']}\n" if part.get("subtitle") else ""))
        divisions.append({"at": head, "kind": "part", "title": part["title"]})
        pages = {leaf: read(os.path.join(src, "pages", leaf + ".txt")) for leaf in leaves}
        lines = {}
        for n, spec_cut in enumerate(part.get("cuts", [])):
            mark = f"\x00{n}\x00"
            lines[mark] = spec_cut["line"]
            cut(pages, spec_cut, part["book"], mark)
        for leaf, t in pages.items():
            if t is None:
                continue
            t = convert(t, part["pages"])
            for mark, line in lines.items():          # after convert: the line's reference is to another volume
                t = t.replace(mark, line)
            with open(os.path.join(outdir, "pages", renumber(leaf, off) + ".txt"), "w", encoding="utf-8") as f:
                f.write(t)
        emptied = {leaf for leaf, t in pages.items() if t is None}
        for d in vol.get("divisions", []):
            if d["at"] in emptied:
                sys.exit(f"{part['book']} {d['at']}: a cut empties the page where a division begins")
        for f in sorted(os.listdir(os.path.join(src, "images"))) if os.path.isdir(os.path.join(src, "images")) else []:
            if LEAF.match(f) and taken(f):
                save_image(os.path.join(src, "images", f), os.path.join(outdir, "images", renumber(f, off)), spec.get("image_max", 1000))
        change = part.get("divisions", {})
        for d in vol.get("divisions", []):
            if taken(d["at"]) and change.get(d["at"], {}) is not None:
                divisions.append(dict(d, **change.get(d["at"], {}), at=renumber(d["at"], off)))
        keep += [renumber(x, off) for x in vol.get("keep_hyphens", []) if taken(x) and x not in emptied]
        orn = vol.get("ornaments") or []
        ornaments += [renumber(x, off) for x in ([orn] if isinstance(orn, str) else orn) if taken(x)]
        entries += [dict(e, at=renumber(e["at"], off)) for e in vol.get("toc_entries") or [] if taken(e["at"]) and e["at"] not in emptied]
        s = vol.get("source", {})
        it = {"first_leaf": f"p{off:04d}", "hidden_leaves": s.get("hidden_leaves", []), "label": part["title"]}
        if s.get("ia_identifier"):
            it["ia_identifier"] = s["ia_identifier"]
        items.append(it)
        count[part["book"]] = len(leaves) - len(emptied)
    cfg["divisions"] = divisions
    cfg.setdefault("source", {})["items"] = items
    for k, v in (("keep_hyphens", keep), ("ornaments", ornaments), ("toc_entries", entries)):
        cfg.pop(k, None)
        if v:
            cfg[k] = v
    with open(os.path.join(outdir, "book.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n")
    return count


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir")
    for book, n in build(ap.parse_args().dir).items():
        print(f"{book}: {n} leaves")


if __name__ == "__main__":
    main()
