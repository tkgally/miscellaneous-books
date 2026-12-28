#!/usr/bin/env python3
"""Guards for three rules of AGENTS.md that used to be prose only. Seconds, no model calls, standard library.

  guard.py files          every tracked file: no scans, archives or built editions; nothing over 2 MiB; pictures
                          only where a book's crops, the site's assets and the tests' sample live
                          ("Scans never enter the repo")
  guard.py site DIR       a built site (build_site.py --out DIR): nothing that a page loads by itself comes from
                          another host, except the Internet Archive's page viewer ("The site has no external
                          dependencies"). Links a reader follows are not loads and are not looked at.
  guard.py pr BASE        the changes between the commit BASE and HEAD: a check is not changed together with a
                          book it judges ("Checks are not edited by the work they judge"). It sees one pull
                          request, not a session: the session that changed a check still leaves the book to the
                          next one (notes/workflow.md §"When a check is wrong").

`files` is also run by the tests (class RepoFiles); tools/check.sh runs `pr`; the workflows run `site` on the
built site. Each prints what is wrong, one line an item, and exits 1; or prints "ok" and exits 0.
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

# --- files ------------------------------------------------------------------------------------------------

MAX_BYTES = 2 * 1024 * 1024       # the largest tracked file at set-up was 0.2 MiB; an illustration crop is at most 1000 px
SCAN_EXT = {".pdf", ".jp2", ".jpx", ".j2k", ".djvu", ".tif", ".tiff", ".zip", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".7z",
            ".epub", ".odt"}
PICTURE_EXT = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".ico"}
PICTURE_HOMES = re.compile(r"^(?:(?:books|wip)/[^/]+/images/|site/|tests/sample/)")


def tracked(repo=REPO):
    """-> [(path, bytes)] for every file git tracks (deleted but not yet committed files are left out)."""
    out = subprocess.run(["git", "-C", repo, "ls-files", "-z"], capture_output=True, text=True, check=True).stdout
    files = []
    for p in out.split("\0"):
        full = os.path.join(repo, p)
        if p and os.path.isfile(full):
            files.append((p, os.path.getsize(full)))
    return files


def file_problems(files):
    """files: [(path, bytes)] -> list of problems."""
    bad = []
    for path, size in files:
        ext = os.path.splitext(path)[1].lower()
        if ext in SCAN_EXT:
            bad.append(f"{path}: a scan, an archive or a built edition (*{ext}) does not belong in the repository")
        elif ext in PICTURE_EXT and not PICTURE_HOMES.match(path):
            bad.append(f"{path}: a picture outside books/<slug>/images/, wip/<slug>/images/, site/ and tests/sample/ "
                       "(page images stay in the session scratchpad)")
        if size > MAX_BYTES:
            bad.append(f"{path}: {size / 1048576:.1f} MiB, over the limit of {MAX_BYTES // 1048576} MiB for a tracked file")
    return bad


# --- site -------------------------------------------------------------------------------------------------

OUTSIDE = re.compile(r"^\s*(?:https?:)?//", re.I)
TAG = re.compile(r"<(script|img|source|video|audio|track|embed|object|input|iframe|link|base)\b([^>]*)>", re.I | re.S)
ATTR = re.compile(r"""([a-zA-Z-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')""")
LOADING_ATTRS = {"script": ("src",), "img": ("src", "srcset"), "source": ("src", "srcset"), "video": ("src", "poster"),
                 "audio": ("src",), "track": ("src",), "embed": ("src",), "object": ("data",), "input": ("src",),
                 "iframe": ("src",), "base": ("href",)}
LOADING_RELS = {"stylesheet", "icon", "preload", "modulepreload", "prefetch", "prerender", "preconnect", "dns-prefetch",
                "manifest", "apple-touch-icon"}
VIEWER = re.compile(r"^https://archive\.org/embed/", re.I)      # the page viewer, inside <details>, loading="lazy"
CSS_LOAD = re.compile(r"""@import\s+(?:url\()?\s*["']?([^"')\s;]+)|url\(\s*["']?([^"')\s]+)""", re.I)
ANY_URL = re.compile(r"""(?:https?:)?//([A-Za-z0-9.-]+\.[A-Za-z]{2,})[^\s"'`)<>]*""")
SCRIPT_MAY_NAME = {"archive.org", "www.w3.org"}                 # the viewer; XML namespaces (names, never fetched)


def html_problems(text):
    bad = []
    for tag, rest in TAG.findall(text):
        tag = tag.lower()
        attrs = {k.lower(): (a or b) for k, a, b in ATTR.findall(rest)}
        if tag == "link":
            if set(attrs.get("rel", "").lower().split()) & LOADING_RELS and OUTSIDE.match(attrs.get("href", "")):
                bad.append(f'<link rel="{attrs.get("rel")}"> loads {attrs["href"]}')
            continue
        for name in LOADING_ATTRS[tag]:
            for value in (attrs.get(name, "").split(",") if name == "srcset" else [attrs.get(name, "")]):
                value = value.strip()
                if OUTSIDE.match(value) and not (tag == "iframe" and VIEWER.match(value)):
                    bad.append(f"<{tag} {name}> loads {value.split()[0]}")
    for block in re.findall(r"<style\b[^>]*>(.*?)</style>", text, re.I | re.S) + re.findall(r"""style\s*=\s*"([^"]*)\"""", text, re.I):
        bad += css_problems(block)
    for block in re.findall(r"<script\b[^>]*>(.*?)</script>", text, re.I | re.S):
        bad += script_problems(block)
    return bad


def css_problems(text):
    return [f"a stylesheet loads {a or b}" for a, b in CSS_LOAD.findall(text) if OUTSIDE.match(a or b)]


def script_problems(text):
    return [f"a script names the outside address {m.group(0)}" for m in ANY_URL.finditer(text)
            if m.group(1).lower() not in SCRIPT_MAY_NAME]


def site_problems(root):
    bad = []
    for d, _, names in os.walk(root):
        for n in sorted(names):
            ext = os.path.splitext(n)[1].lower()
            check = {".html": html_problems, ".htm": html_problems, ".css": css_problems, ".js": script_problems}.get(ext)
            if check:
                p = os.path.join(d, n)
                with open(p, encoding="utf-8", errors="replace") as f:
                    bad += [f"{os.path.relpath(p, root)}: {x}" for x in check(f.read())]
    return bad


# --- pr ---------------------------------------------------------------------------------------------------

CHECK_FILES = {"tools/preflight.py", "tools/quality_audit.py", "tools/publish.py", "tools/guard.py", "tools/check.sh",
               "tools/run_tests.sh", "data/quality/config.json"}
CHECK_DIRS = (".github/workflows/", ".claude/")
AUDIT_SETTINGS = "data/quality/config.json"
AUDIT_LOG = "data/quality/audits.jsonl"
AUDIT_KEYS = {"book_check_pages", "book_check_why"}   # all that `quality_audit.py report --final` writes there
BOOK_JSON = re.compile(r"^books/([^/]+)/book\.json$")


def audits_own_fixes(changes, checks, version_at, settings_at):
    """The one exception (Tom, 2026-12-29: “an audit session may publish its own fixes”): the only check file touched
    is the quality settings, only in the keys the audit's report writes, the change logs an audit run, and every book
    it publishes is a new version of a published one, never a new book."""
    if checks != [AUDIT_SETTINGS] or settings_at is None:
        return False
    if not any(p == AUDIT_LOG and added and not deleted for p, added, deleted in changes):
        return False
    before, after = settings_at("base"), settings_at("head")
    if before is None or after is None:
        return False
    if any(before.get(k) != after.get(k) for k in set(before) | set(after) if k not in AUDIT_KEYS):
        return False
    return all(version_at(p, "base") is not None for p, _, _ in changes
               if BOOK_JSON.match(p) and version_at(p, "head") is not None)


def pr_problems(changes, version_at, settings_at=None):
    """changes: [(path, added lines, deleted lines)] between the base and the head; version_at(path, "base"|"head")
    -> the book.json's version there, or None if there is no such file; settings_at("base"|"head") -> the quality
    settings there, or None. -> list of problems.

    A check counts as changed when one of the files that judge a book is touched, or when lines are taken out of
    the tests (a tool fix adds its test without removing lines, and that happens beside most books). A book counts
    as published when books/<slug>/book.json is new or its version has changed."""
    checks = sorted(p for p, added, deleted in changes
                    if p in CHECK_FILES or p.startswith(CHECK_DIRS) or (p.startswith("tests/") and deleted))
    books = []
    for p, _, _ in changes:
        m = BOOK_JSON.match(p)
        if m:
            before, after = version_at(p, "base"), version_at(p, "head")
            if after is not None and before != after:
                books.append(f"{m.group(1)} (version {after}" + (f", was {before})" if before is not None else ", new)"))
    if checks and books and not audits_own_fixes(changes, checks, version_at, settings_at):
        return ["this change alters a check and publishes a book it judges: " + ", ".join(books)
                + "; checks changed: " + ", ".join(checks)
                + ". Publish the book in a later pull request, from another session (AGENTS.md “Checks are not edited "
                "by the work they judge”; notes/workflow.md §“When a check is wrong”)."]
    return []


def git_changes(base, repo=REPO):
    """-> ([(path, added, deleted)], version_at, settings_at) for the changes from the merge base of `base` and HEAD to HEAD."""
    def git(*a):
        return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)
    mb = git("merge-base", base, "HEAD").stdout.strip() or base
    changes = []
    for line in git("diff", "--numstat", "--no-renames", mb, "HEAD").stdout.splitlines():
        added, deleted, path = line.split("\t", 2)
        changes.append((path, 0 if added == "-" else int(added), 0 if deleted == "-" else int(deleted)))

    def version_at(path, where):
        r = git("show", f"{mb if where == 'base' else 'HEAD'}:{path}")
        try:
            return json.loads(r.stdout).get("version") if r.returncode == 0 else None
        except ValueError:
            return "unreadable"

    def settings_at(where):
        r = git("show", f"{mb if where == 'base' else 'HEAD'}:{AUDIT_SETTINGS}")
        try:
            return json.loads(r.stdout) if r.returncode == 0 else None
        except ValueError:
            return None
    return changes, version_at, settings_at


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if a[:1] == ["files"] and len(a) == 1:
        bad = file_problems(tracked())
    elif a[:1] == ["site"] and len(a) == 2:
        if not os.path.isdir(a[1]):
            sys.exit(f"guard.py site: no directory {a[1]}")
        bad = site_problems(a[1])
    elif a[:1] == ["pr"] and len(a) == 2:
        bad = pr_problems(*git_changes(a[1]))
    else:
        sys.exit(__doc__)
    print("\n".join(bad) if bad else f"guard {a[0]}: ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
