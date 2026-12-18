#!/usr/bin/env python3
"""The rendered look at a built book (notes/workflow.md §7 "Rendered look"; skill `verify`).

  look.py SITE_DIR BOOK_ID --out OUT_DIR [--pages 01.html,22.html]

SITE_DIR is a site built by `build_site.py --out SITE_DIR --bookdir wip/<slug>`. The pages looked at are, unless
--pages names others: the book page (index.html), the first and second reading pages, the first with an
illustration, the first with notes, one about three quarters through, and the last. Each is opened in Chromium
(the Playwright already in the container: `node` with require('playwright')) at a narrow width (390 px, a phone)
and a wide one (1280 px), and saved as OUT_DIR/<page>-<width>.png (the top of the page; for the pages chosen for an
illustration or notes, also that part of the page: <page>-<width>-img.png, -notes.png).

What a machine can see is listed for each page and width, in OUT_DIR/look.json and on stdout:
  - a picture that did not load; a request that failed; a request to another host (there should be none);
  - an error in the page's console;
  - the page wider than the window (text or a picture running off the side at that width).
It exits 1 if any of these is found, else 0. The screenshots are for the session (or a subagent) to LOOK at:
layout only (headings, spacing, pictures, notes, the reading bar, the Display settings); they prove nothing about
the text. OUT_DIR belongs in the session scratchpad, never in the repository.
"""
import argparse, json, os, re, shutil, subprocess, sys

WIDTHS = ((390, 844), (1280, 900))

NODE = r"""
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), url = require('url');
(async () => {
  const a = JSON.parse(process.argv[1]);
  const browser = await chromium.launch();
  const out = [];
  for (const [w, h] of a.widths) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h } });
    for (const pg of a.pages) {
      const page = await ctx.newPage();
      const rec = { page: pg.file, why: pg.why, width: w, problems: [] };
      page.on('console', m => { if (m.type() === 'error') rec.problems.push('console: ' + m.text().slice(0, 200)); });
      page.on('requestfailed', r => rec.problems.push('request failed: ' + r.url().slice(0, 200)));
      page.on('request', r => { const u = r.url(); if (/^https?:/i.test(u)) rec.problems.push('outside request: ' + u.slice(0, 200)); });
      await page.goto(url.pathToFileURL(path.join(a.dir, pg.file)).href, { waitUntil: 'load' });
      const info = await page.evaluate(() => ({
        overflow: document.documentElement.scrollWidth - window.innerWidth,
        broken: [...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src')),
      }));
      if (info.overflow > 1) rec.problems.push(`wider than the window by ${info.overflow} px`);
      for (const s of info.broken) rec.problems.push('picture not loaded: ' + s);
      const stem = pg.file.replace(/\.html$/, '') + '-' + w;
      await page.screenshot({ path: path.join(a.out, stem + '.png') });
      rec.shots = [stem + '.png'];
      for (const [tag, sel] of [['img', 'figure img, main img'], ['notes', '.notes']]) {
        if (pg.why.indexOf(tag === 'img' ? 'illustration' : 'notes') < 0) continue;
        const el = await page.$(sel);
        if (!el) continue;
        await el.scrollIntoViewIfNeeded();
        await page.screenshot({ path: path.join(a.out, stem + '-' + tag + '.png') });
        rec.shots.push(stem + '-' + tag + '.png');
      }
      out.push(rec);
      await page.close();
    }
    await ctx.close();
  }
  await browser.close();
  process.stdout.write(JSON.stringify(out));
})().catch(e => { console.error(String(e)); process.exit(2); });
"""


def reading_pages(bookdir):
    return sorted(f for f in os.listdir(bookdir) if re.fullmatch(r"\d+\.html", f))


def choose_pages(bookdir):
    """-> [{"file", "why"}]: the book page and the reading pages worth a look, each once, in reading order."""
    pages = reading_pages(bookdir)
    text = lambda f: open(os.path.join(bookdir, f), encoding="utf-8", errors="replace").read()
    picks = {}

    def add(f, why):
        if f:
            picks.setdefault(f, []).append(why)
    add("index.html", "book page")
    if pages:
        add(pages[0], "first")
        if len(pages) > 1:
            add(pages[1], "second")
        add(next((f for f in pages if "<img" in text(f)), None), "illustration")
        add(next((f for f in pages if 'class="notes"' in text(f)), None), "notes")
        add(pages[(len(pages) * 3) // 4], "late")
        add(pages[-1], "last")
    order = ["index.html"] + pages
    return [{"file": f, "why": ", ".join(picks[f])} for f in order if f in picks]


def look(site, book, out, pages=None):
    bookdir = os.path.join(site, "books", book)
    if not os.path.isdir(bookdir):
        sys.exit(f"{bookdir}: no such built book (build_site.py --out {site} --bookdir wip/{book})")
    if not shutil.which("node"):
        sys.exit("look.py: node is not installed; the rendered look needs Node with Playwright (notes/workflow.md §7)")
    chosen = ([{"file": p.strip(), "why": "asked"} for p in pages.split(",")] if pages else choose_pages(bookdir))
    os.makedirs(out, exist_ok=True)
    arg = json.dumps({"dir": os.path.abspath(bookdir), "out": os.path.abspath(out), "pages": chosen,
                      "widths": [list(w) for w in WIDTHS]})
    r = subprocess.run(["node", "-e", NODE, arg], capture_output=True, text=True, timeout=600)
    if r.returncode:
        sys.exit("look.py: the browser run failed: " + (r.stderr or r.stdout)[-500:])
    recs = json.loads(r.stdout)
    with open(os.path.join(out, "look.json"), "w", encoding="utf-8") as f:
        json.dump(recs, f, indent=1, ensure_ascii=False)
    return recs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site"); ap.add_argument("book"); ap.add_argument("--out", required=True)
    ap.add_argument("--pages", help="comma list of the book's page files to look at instead of the usual choice")
    a = ap.parse_args(argv)
    recs = look(a.site, a.book, a.out, a.pages)
    bad = 0
    for r in recs:
        print(f"{r['page']:12} {r['width']:5}  {r['why']:28}  " + ("; ".join(r["problems"]) or "ok")
              + "   " + " ".join(r["shots"]))
        bad += bool(r["problems"])
    print(f"look.py: {len(recs)} views, {bad} with problems; screenshots in {a.out}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
