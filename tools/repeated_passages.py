#!/usr/bin/env python3
"""The passages that several volumes of a work have in common, word for word or nearly (first used for *Boxiana*, where the
fourth volume and Egan's New Series print many of the same fight reports: notes/boxiana.md).

  repeated_passages.py BOOK BOOK [BOOK …] [--min 40] [--tsv]     slugs in books/ or wip/ (their pages/)

For each pair of volumes: the runs of 7 or more words that both have, gathered into passages (runs that follow one another
within two leaves in both volumes), with the leaves in each volume, the number of words shared, and the first words. A
passage with some words changed between the volumes still comes out as one line; one retold in other words does not."""
import argparse, collections, glob, itertools, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compile_volumes  # noqa: E402

RUN = 7


def words(text):
    """The words of a page file as read: corrections applied, markup and page lines out."""
    text = re.sub(r"\[\[corr [^|\]]*\|([^\]]*)\]\]", r"\1", text)
    text = re.sub(r"\[\[supplied ([^\]]*)\]\]", r"\1", text)
    text = re.sub(r"\[\[[^\]]*\]\]|<[^>]+>", "", text)
    return re.findall(r"[^\W_]+", text.lower().replace("’", ""))


def load(book, repo=compile_volumes.REPO):
    out = []
    for f in sorted(glob.glob(os.path.join(compile_volumes.volume_dir(book, repo), "pages", "p*.txt"))):
        leaf = os.path.basename(f)[:-4]
        out += [(w, leaf) for w in words(compile_volumes.read(f))]
    return out


def number(leaf):
    return compile_volumes.key(leaf)[0]


def passages(a, b, least=40):
    """[(first leaf, last leaf in a, first, last in b, words shared, the first words)] for two lists of (word, leaf)."""
    where = collections.defaultdict(list)
    for j in range(len(b) - RUN + 1):
        where[tuple(w for w, _ in b[j:j + RUN])].append(j)
    out, i = [], 0
    while i <= len(a) - RUN:
        best = (0, 0)
        for j in where.get(tuple(w for w, _ in a[i:i + RUN]), []):
            n = RUN
            while i + n < len(a) and j + n < len(b) and a[i + n][0] == b[j + n][0]:
                n += 1
            best = max(best, (n, -j))
        n, j = best[0], -best[1]
        if not n:
            i += 1
            continue
        la, lb, last = a[i][1], b[j][1], out[-1] if out else None
        ea, eb = a[i + n - 1][1], b[j + n - 1][1]
        if last and number(la) - number(last[1]) <= 2 and abs(number(lb) - number(last[3])) <= 2:
            last[1], last[4] = ea, last[4] + n
            last[2], last[3] = min(last[2], lb, key=number), max(last[3], eb, key=number)
        else:
            out.append([la, ea, lb, eb, n, " ".join(w for w, _ in a[i:i + 9])])
        i += n
    return [tuple(x) for x in out if x[4] >= least]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("books", nargs="+")
    ap.add_argument("--min", type=int, default=40, help="leave out passages with fewer shared words")
    ap.add_argument("--tsv", action="store_true")
    a = ap.parse_args()
    if len(a.books) < 2:
        ap.error("two books at least")
    vols = {b: load(b) for b in a.books}
    for x, y in itertools.combinations(a.books, 2):
        found = passages(vols[x], vols[y], a.min)
        if not a.tsv:
            print(f"\n{x} ({len(vols[x])} words) and {y} ({len(vols[y])} words): {len(found)} passages, {sum(p[4] for p in found)} words shared")
        for p in found:
            print("\t".join([x, y] + [str(v) for v in p]) if a.tsv else f"  {p[0]}–{p[1]} = {p[2]}–{p[3]}  {p[4]:5d}  {p[5]}")


if __name__ == "__main__":
    main()
