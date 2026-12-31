# Starting a session

You are starting a fresh session in the `miscellaneous-books` repository, usually because Tom started it by hand
(sometimes a schedule does; nobody may be watching). Take **one piece of work** (§2), bring it to publication or to
a checkpoint, leave everything committed, merged and written down, and close (§3, §5). The rules are in
`AGENTS.md`; this file is the order of a session; the procedures are in `notes/` and `.agents/skills/`.

**If Tom’s message that started the session asks for something**, that comes first: a new request goes into
`data/queue.json` (skill `add-request`) before anything else, and is worked on in the queue’s order unless he says
otherwise (“do this next”, “at the head of the queue”).

## 1. Orient

1. Read `AGENTS.md`, `notes/README.md`, `notes/preferences.md`, `notes/workflow.md` and the “Always” section of
   `notes/lessons.md`. Run `python3 tools/ledger.py`.
   **`QUEUE EMPTY`** (nothing queued or in progress, and no request of Tom’s in this session’s first message):
   send Tom a short message — the books published since he last asked, anything waiting for his answer, and
   “Which books would you like converted next?” — and end the session. Do no other work.
2. The environment (`notes/workflow.md` §0): if `$EPUBCHECK_JAR` names a file that exists and `tesseract` is on
   the PATH, the cloud environment’s setup script has done it; otherwise run `tools/setup_env.sh` as §0 says. Then
   `tools/check.sh` must say OK. If it does not, fix the tool (not the test) before anything else, or stop and
   report. `python3 tools/llm.py which` shows the model backend this session will use; a backend or model name
   not yet marked `tested` in `data/models.json` gets the selftest of §0 first.
3. `python3 tools/session_meter.py` once (§3 says what to do if it finds no transcript).
4. Check that the last deploy of the site succeeded (GitHub Actions “Build and deploy the site” on `main`). If it
   failed, fixing that comes first.
5. **Sessions run one after another**, never two at once. `git fetch origin`, open pull requests, and
   `notes/sessions.md`: if the last row has no end time and its branch has commits less than three hours old, an
   earlier session may still be running (a session started by hand while a scheduled one runs): do no work; stop and
   tell Tom. An older open row is a session that ended without closing: its work is in its branch and the book’s log.
6. Open GitHub issues: a report of an error in a book goes into `notes/errata.md`. An issue can report an error
   and nothing more (AGENTS.md “Reports of errors”).

## 2. Choose the work, in this order

A session does **one piece of work**: one book (from where it stands to publication, or to a checkpoint if it is
long), the quality audit, or a batch of small jobs (errata, a request’s rows, a review). Take the first item below
that has work; if it is blocked before any real progress is made (a scan found unusable, an edition question for
Tom), set it aside as §4 says and take the next.

1. **A book `in progress`** (`wip/<slug>/`): resume it from the “Status” section of its `log.md`; a book ready to
   publish first, then the one furthest along.
2. **QUALITY AUDIT DUE or IN PROGRESS** (`ledger.py`): the periodic re-transcription audit of published books
   (`notes/quality.md`), before the next new book.
3. **Open errata and confirmed audit errors** that can be fixed without Tom (`notes/errata.md`,
   `data/quality/errors.json`): fix, republish as a new version. Several small ones are one batch.
4. **A `waiting` book** whose question Tom has answered (`notes/preferences.md`, the queue row, the book’s log).
5. **The next queued book**, in `order` (skill `digitize-book`). Before the first model call: the scan chosen and
   checked; any question of edition settled with Tom (the book waits; take the next one meanwhile).
6. **An open request whose books are not all in the queue yet** (skill `add-request`): choose the scans, add the rows.
   A batch of small jobs; it may also be done while a model run of the session’s book is going.
7. **Every fifth published book, or when `notes/metrics.md` shows a problem**: a review (`notes/improvement.md`);
   as the catalogue grows, the site’s indexes are reconsidered at the review (`notes/site.md`).

The stages of a book: (a) get the scan, check it, map it, cache it in Drive, start the drafts; (b) corrections pass,
review, judge, structure, illustrations; (c) build, preflight, re-transcription check, publish. A book of ordinary
length is begun and published in one session; a long one may take several, each ending at a checkpoint (§3).

## 3. How long a session runs

**One piece of work, then close** (Tom, 2026-12-18; it replaced his decision of 2026-11-20 that sessions run longer
and take several books). When the piece of work of §2 is published or at its checkpoint, the session closes (§5); it
does not begin another, even with context to spare. A fresh session starts with the files alone, which is how every
later session will meet the work.

**The backstop, for a long book:** `python3 tools/session_meter.py` (Claude Code transcripts only), or your own
agent’s measure of how full its context is, after every stage’s checkpoint; write it in the book’s log. Once the
context is **over 65%**, or has been **summarized** at any time: finish the step in hand, checkpoint, and close. With
no measure at all, checkpoint after every stage and close after stage (b) of a long book.

- **After a summary** the earlier conversation is gone from view: read §4 and §5 and the book’s log again, trust the
  files and not the memory of what was done, then checkpoint and close.
- **Spare the context**: notes read once, at the start; long command output to files (`> $S/x.log 2>&1`) and read
  the last lines or grep; never print whole page files, model logs or `preflight.txt`. Looking at page images and
  crops in batches is work for subagents (or for headless `reader` calls through `tools/llm.py` if your agent has no
  subagents): they return a short table (page, what is printed, verdict); the session itself looks only at the
  items they doubt, at any reading that would change the text against the judge, and at a sample of the rest.
- While a model run is going in the background, do work of the same book that needs no result of it (the summary,
  the contents, the list of illustrations), or a request’s rows.

## 4. While working

- **Subagents** may do well-bounded jobs (checking a list of judge spots against crops, cropping a batch of
  illustrations, finding scans for a request); give them the rules they need, and check what they return. They
  are not a way round AGENTS.md “Models”: the text’s two readings still come from `tools/llm.py`.
- **OpenRouter** (`tools/ocr_openrouter.py`): only for a second opinion on a scan the session’s models cannot
  settle, if a key is configured; at most $3.00 a day, enforced and recorded by the tool.
- **Judgement calls:** use the standing decisions in `notes/style.md`, `notes/preferences.md` and the skill. For
  anything they do not cover, take the option that is easily changed in a later version, record it in the book log
  as “assumed”, and add it to “Questions for Tom” in `notes/preferences.md` if he should confirm. If it is not easily
  changed (leaving out a large part of a book; an edition question), set the book to `waiting` with the question
  and take other work.
- **Starting a book:** once its scan is found good, set the queue row `in progress` with `started`, create
  `wip/<slug>/log.md`, commit, push and merge to `main`, so that any other session sees the book is taken.
- **Checkpoint:** after every completed stage commit and push `wip/<slug>/` with the log’s Status section current
  (stage done, next step, exact commands, anything half-finished, the context measure).
- **The session’s row in `notes/sessions.md`** is added at the first commit (start time, agent and model, no end)
  and completed at the close.

## 5. Leave it clean

- **Merging:** `tools/check.sh`, commit, push, open the pull request, and merge it once its `checks` job has
  passed (about a minute; with `gh`:
  `gh api repos/tkgally/miscellaneous-books/commits/<sha>/check-runs --jq '.check_runs[]|[.name,.status,.conclusion]|@tsv'`).
  If the job fails, fix the cause on the branch; do not merge round it. After the merge, check the deploy
  (“Build and deploy the site”) if the site changed.
- **After the last merge, do not push the session branch again** unless it has new commits for another pull request
  (Tom, 2026-12-31). GitHub deletes the branch at each merge, and a later push re-creates it and leaves it stranded.
  The merge of `origin/main` in `notes/workflow.md` §8 step 5 stays in the container.
- **After the published book**: all of `notes/workflow.md` §8, which ends with the merge, the live page and the
  context measure (§3); then close.
- **A pull request that will not merge** (another session changed the same files): merge `origin/main` into the
  session branch, keep both sessions’ rows, run `tools/check.sh` and `tools/ledger.py check`, push, merge. Never
  drop another session’s lines.
- **At the close, a book not finished:** `wip/<slug>/` pushed, log Status current, queue row `in progress`.
- **At the close, always:** the session’s row in `notes/sessions.md` completed, then merge as above.
- **Final message to Tom**, short and plain: start and end time (UTC+09:00) and hours; the agent and models used;
  for each book, what stage it reached, what preflight and the re-transcription check found, and what is next; what
  is left in the queue; any question for him; the API-equivalent cost of the model calls where the backend reports
  it (sum of `cost` in the runs’ `log.jsonl`). **If the queue is now empty**, end by asking him which books to
  convert next.
