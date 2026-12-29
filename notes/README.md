# Notes — index

The project's memory. `RESUME.md` §1 says which of these are read at the start of every session; the others are
read when the work needs them.

| File | What |
|---|---|
| `preferences.md` | what Tom has decided, newest at the foot of each section; questions waiting for him |
| `workflow.md` | the pipeline, stage by stage, with commands; §Verification; §"Choosing the pipeline"; §0 Environment |
| `selection.md` | how a request of Tom's becomes queue rows: choosing the scan, editions, public domain, slugs, the row's keys |
| `style.md` | the text policy, editorial decisions, what goes in the reading editions, site text |
| `page-markup.md` | the markup of the page files |
| `book-json.md` | keys of `book.json` and `source.json`; the book-log template |
| `lessons.md` | checklist of things that went wrong, keyed to what a book has: “Always”, then the sections whose trigger matches the book |
| `checks.md` | what went wrong once and a tool, a preflight check or a test now catches; read when a check's message needs explaining |
| `quality.md` | how accurate the texts are: the check of each book before publishing, the periodic re-transcription audit, applying confirmed errors, the log |
| `site.md` | the pages of the site, how the catalogue grows with the books, the carousel, Display settings, the reading bar |
| `improvement.md` | how the method itself is reviewed and changed (a review every fifth published book) |
| `metrics.md` | one row per published version; model selftests; preflight check history |
| `sessions.md` | one row per session: start, end, hours, agent and model, context used, what was done, cost |
| `boxiana.md` | *Boxiana* (requests r004, r005): its six volumes, the scans compared, the plan, the single-volume edition |
| `boxiana-checks.md` | the corrections waiting for version 2 of *Boxiana* II and III |
| `errata.md` | errors reported after publication and what was done |

Outside `notes/`: `data/models.json` says which model does each job (the roles `reader`, `checker`, `light`) for
each vendor's backend, used through `tools/llm.py`; `data/queue.json` holds Tom's requests and the book rows
(`tools/ledger.py`); `data/quality/config.json` the sizes of the quality checks.

The public descriptions are `site/about.md`, `site/quality.md` and `site/json-format.md`; keep them in step with these
notes.
