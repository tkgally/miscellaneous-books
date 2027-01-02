#!/usr/bin/env python3
"""The ledger of books (data/queue.json): a short report and a consistency check.

  ledger.py            Tom's requests, and what is published, in progress, waiting and queued; what is due
  ledger.py check      problems only (exit 1 if any); also run by the tests on the real data

Books are added at Tom's request only (notes/preferences.md, 2026-12-17). Every request of his is a row of
queue.json `requests` (id, date, his words, status open/done); every book row names its request in `request`.
When nothing is queued or in progress, the report starts with QUEUE EMPTY: the session stops and asks Tom
for books (RESUME.md §2).
The periodic quality audit (notes/quality.md): due when `audit_every` books (data/quality/config.json) have
been published since the last audit run began, or a run is unfinished (then the session finishes it first).
Standard library only.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
STATUSES = ("queued", "in progress", "published", "waiting", "rejected")
NEED = ("slug", "title", "author", "year", "status", "request")
REQUEST_STATUSES = ("open", "done")


def load(repo=REPO):
    return json.load(open(os.path.join(repo, "data", "queue.json"), encoding="utf-8"))


def check(q, repo=REPO):
    """A list of problems in queue.json and between it and books/, wip/."""
    out, seen = [], set()
    reqs = {}
    for r in q.get("requests", []):
        if not r.get("id") or not r.get("date") or not r.get("words"):
            out.append(f"request {r.get('id')!r}: needs id, date and words")
        if r.get("id") in reqs:
            out.append(f"request {r.get('id')}: id used twice")
        if r.get("status") not in REQUEST_STATUSES:
            out.append(f"request {r.get('id')}: status {r.get('status')!r} is not one of {', '.join(REQUEST_STATUSES)}")
        reqs[r.get("id")] = r
    for r in q["books"]:
        name = r.get("slug") or r.get("title") or "?"
        for k in NEED:
            if r.get(k) in (None, ""):
                out.append(f"{name}: no `{k}`")
        if r.get("request") and r.get("request") not in reqs:
            out.append(f"{name}: request {r.get('request')!r} is not in `requests`")
        if r.get("status") not in STATUSES:
            out.append(f"{name}: status {r.get('status')!r} is not one of {', '.join(STATUSES)}")
        if r.get("slug") in seen:
            out.append(f"{name}: slug used twice")
        seen.add(r.get("slug"))
        if not (r.get("ia") or r.get("scan") or r.get("status") in ("rejected", "waiting")):
            out.append(f"{name}: no `ia` identifier")
        where = {"published": "books", "in progress": "wip", "waiting": "wip"}.get(r.get("status"))
        cfg = None
        for d in ("books", "wip"):
            f = os.path.join(repo, d, r.get("slug") or "?", "book.json")
            if os.path.exists(f):
                cfg = json.load(open(f, encoding="utf-8"))
                if d != where:
                    out.append(f"{name}: is in {d}/ but its status is {r.get('status')!r}")
        if r.get("status") == "published" and cfg is None:
            out.append(f"{name}: published but books/{r.get('slug')}/book.json is missing")
    pf = os.path.join(repo, "data", "published.json")
    times = json.load(open(pf, encoding="utf-8")) if os.path.exists(pf) else {}
    for r in q["books"]:
        if r.get("status") == "published" and r.get("slug") not in times:
            out.append(f"{r.get('slug')}: published but has no time in data/published.json (publish.py writes it)")
    for d in ("books", "wip"):
        dd = os.path.join(repo, d)
        for slug in sorted(os.listdir(dd)) if os.path.isdir(dd) else []:
            if os.path.exists(os.path.join(dd, slug, "book.json")) and slug not in seen:
                out.append(f"{d}/{slug}: no row in data/queue.json")
    return out


def volume_of(row):
    """The volume number of a queue row, or None: `series.volume` (or `volume`, in a row that has no series object)."""
    s = row.get("series")
    return row.get("volume") or (s.get("volume") if isinstance(s, dict) else None)


def report(q, repo=REPO):
    rows = q["books"]
    by = {s: [r for r in rows if r.get("status") == s] for s in STATUSES}
    lines = []
    if not by["queued"] and not by["in progress"]:
        lines += ["QUEUE EMPTY: no book queued or in progress. Stop the session and send Tom a message asking for "
                  "books to convert (RESUME.md §2).", ""]
    openreq = [r for r in q.get("requests", []) if r.get("status") == "open"]
    lines.append(f"Open requests from Tom ({len(openreq)})")
    for r in openreq:
        n = sum(1 for b in rows if b.get("request") == r["id"] and b.get("status") in ("queued", "in progress", "waiting"))
        lines.append(f"  {r['id']} ({r['date']}): {r['words'][:110]} — {n} book(s) not yet published")

    def show(title, rs, extra=lambda r: ""):
        lines.append(f"{title} ({len(rs)})")
        for r in rs:
            vol = f", vol. {volume_of(r)}" if volume_of(r) else ""
            lines.append(f"  {r.get('slug')} — {r.get('author')} ({r.get('year')}){vol}{extra(r)}")
    show("Published", by["published"], lambda r: f"  v{r.get('version', '?')} {r.get('published', '')}")
    show("In progress", by["in progress"])
    show("Waiting", by["waiting"], lambda r: f"  — {r.get('waiting_for', '')}"[:140])
    show("Queued, in order", sorted(by["queued"], key=lambda r: r.get("order", 1e9)),
         lambda r: f"  {r.get('images', '?')} images" + ("" if r.get("ia") or r.get("scan") else "  (scan not chosen yet)"))
    lines.append(f"Rejected: {len(by['rejected'])}")
    npub = len(by["published"])
    if npub and npub % 5 == 0:
        lines.append(f"{npub} books published: a review is due if the last review covered fewer (notes/improvement.md)")
    return "\n".join(lines)


def quality_lines(repo=REPO, q=None):
    """What the periodic re-transcription audit asks of this session."""
    qd = os.path.join(repo, "data", "quality")
    log = os.path.join(qd, "audits.jsonl")
    done = [json.loads(ln) for ln in open(log, encoding="utf-8") if ln.strip()] if os.path.exists(log) else []
    runs = os.path.join(qd, "runs")
    finished = {d["run"] for d in done}
    open_runs = sorted(r for r in os.listdir(runs) if os.path.isdir(os.path.join(runs, r)) and r not in finished) if os.path.isdir(runs) else []
    cfgf = os.path.join(qd, "config.json")
    every = (json.load(open(cfgf, encoding="utf-8")) if os.path.exists(cfgf) else {}).get("audit_every", 10)
    pf = os.path.join(repo, "data", "published.json")
    times = json.load(open(pf, encoding="utf-8")) if os.path.exists(pf) else {}
    out = []
    if open_runs:
        out.append(f"QUALITY AUDIT IN PROGRESS: data/quality/runs/{open_runs[-1]} — finish it before a new book (notes/quality.md)")
    else:
        last = max((d["date"] for d in done), default="")
        since = sum(1 for t in times.values() if t[:10] >= last) if last else len(times)
        if since >= every:
            out.append(f"QUALITY AUDIT DUE: {since} books published since the last audit ({last or 'never'}); "
                       "run it before the next new book (notes/quality.md)")
        else:
            out.append(f"Quality audit: last {last or 'never'}; {since} of {every} books published since")
    ef = os.path.join(qd, "errors.json")
    todo = [e for e in json.load(open(ef, encoding="utf-8")) if e.get("status") == "to apply"] if os.path.exists(ef) else []
    if todo:
        out.append(f"{len(todo)} confirmed errors in {len({e['book'] for e in todo})} published book(s) to apply (data/quality/errors.json; RESUME.md §2)")
    return out


def main():
    q = load()
    problems = check(q)
    if sys.argv[1:] == ["check"]:
        print("\n".join(problems) or "ledger: no problems")
        sys.exit(1 if problems else 0)
    print(report(q))
    print("\n".join([""] + quality_lines(q=q)))
    if problems:
        print("\nPROBLEMS\n" + "\n".join("  " + p for p in problems))


if __name__ == "__main__":
    main()
