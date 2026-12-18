# Reviewing a pull request

**For pull requests that change `tools/`, `tests/`, `.github/workflows/` or `.claude/`.** The rules behind each
point are in `AGENTS.md`; `tools/check.sh` (the job `checks`) must have passed before anyone reads further.

What a reviewer looks for:

1. **A test with every tool change.** A bug fixed has a test that fails without the fix; a new tool or option has
   a test of what it does. A failing test was answered by fixing the tool, not the test (AGENTS.md “Tools change
   only with tests”).
2. **No check weakened.** Preflight, the quality audit, `publish.py`, `guard.py`, the test runner,
   `data/quality/config.json`, the workflows and `.claude/` (its deny rules and stop hook) catch at least what they
   caught before: no threshold loosened, no item turned from enforced to observed, no deny rule dropped. A check
   found wrong about a kind of book is fixed with a test and the reason in `notes/checks.md` (`notes/workflow.md`
   §“When a check is wrong”), and that pull request publishes no book (`guard.py pr`).
3. **No test removed.** Lines taken out of `tests/` need a reason: a test rewritten to say the same thing more
   exactly is fine; a test dropped or loosened so that a book passes is not.
4. **No model name outside `data/models.json`.** Tools name roles (`reader`, `checker`, `light`) and go through
   `tools/llm.py`; model IDs and efforts live in `data/models.json` only (tests use invented names). Never
   Claude Fable.
5. **Nothing loaded from outside.** No web fonts, scripts, trackers or CDNs in the site or its builder
   (`guard.py site`; the exceptions are in `notes/site.md`), and no new outside service called by a tool without
   Tom's word.
6. **No scans.** No page images, PDFs, archives or built editions in the repository; pictures only in a book's
   `images/`, `site/` and `tests/sample/`; nothing over 2 MiB (`guard.py files`).

Also: the notes that describe the tool (`notes/workflow.md`, `notes/checks.md`) changed with it, and nothing
private or secret (a key, an address) is in the diff.

**Book pull requests are not judged by review.** A pull request that publishes or republishes a book is judged by
`tools/preflight.py` ending `PASS` and the re-transcription check recorded in its `book.json` (`notes/quality.md`),
both required before `tools/publish.py` will run. A reviewer does not read the text against the scan.
