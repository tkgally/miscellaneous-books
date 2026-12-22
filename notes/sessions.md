# Sessions

One row per session, added at the session's first commit (start time, end empty) and completed at its close
(`RESUME.md` §4 and §5). `python3 tools/session_meter.py --row` prints the first five cells (Claude Code transcripts only;
other agents give their own measure). Times are UTC. Columns:

- **Start**, **End**, **Hours**.
- **Context at the close**: tokens in the context window at the close and their share of the window, or the agent's
  own measure (say which).
- **Sum.**: how many times the conversation was summarized (compacted).
- **Agent/model**: the agent that ran the session and the model it ran on, as the agent reports them (for example
  "Claude Code, <model>", "Gemini CLI, <model>", "Codex CLI, <model>"), and who started it (Tom by hand, or a
  schedule).
- **Model backend**: the backend and roles `tools/llm.py which` reported for the headless calls, if any were made.
- **Work**: what was done, with the context share after each piece, so that the cost of a book in context can be
  read off.
- **Cost, API-equivalent**: the sum of the headless runs' `cost`, where the backend reports it.

Reviews (`improvement.md`) set the table in `RESUME.md` §3 from the context figures.

| Start | End | Hours | Context at the close | Sum. | Agent/model | Model backend | Work (context share after each piece) | Cost, API-equivalent |
|---|---|---|---|---|---|---|---|---|
| 2026-12-17 | 2026-12-17 | | | | Claude Code | claude (reader = opus, checker = sonnet) | Project set-up from Tom's brief (pipeline adapted, vendor-neutral llm.py, request-driven queue, docs); test run: both volumes of Life and Letters of Bayard Taylor published | about $93 (drafts $60.26, corrections $28.39, judge $0.32, checks $4.16) |
| 2026-12-17 17:32 UTC | 2026-12-17 18:10 UTC | 0.6 | 25% | 0 | Claude Code (scheduled) | claude (reader = opus, checker = sonnet; subagents opus, uploads haiku) | Views A-foot published (one book, as the schedule asks) (25%) | about $58 (draft $36.55, corrections $17.95, judge $0.93, check $2.23) |
| 2026-12-18 03:00 UTC | 2026-12-18 05:10 UTC | 2.2 | not measured | 0 | Claude Code (Tom by hand) | none (five search subagents) | Request r003 from Tom's IA bookmarks: rating page; 130 queue rows (37 high, 93 medium) with scans chosen by subagents and checked for page images; seven edition questions answered by Tom | none |
| 2026-12-18 13:39 UTC | 2026-12-18 14:15 UTC | 0.6 | 19% | 2 | Claude Code (Tom by hand) | none (no model calls) | No book. At Tom's request, an assessment of the project against Claude Code's current recommended practice, then the four changes he approved (`preferences.md`, 2026-12-18): checks on every pull request (`tools/guard.py`, `tools/check.sh`, workflow `Checks`); Claude Code deny rules and a stop hook (`.claude/`); `AGENTS.md` and `RESUME.md` shortened to one home per rule; the checked-by-tools table moved from `lessons.md` to `checks.md`; what the cloud environment should hold written in `workflow.md` §0 | none |
| 2026-12-18 14:21 UTC | 2026-12-18 14:38 UTC | 0.3 | 215,089 (22%) | 0 | Claude Code (Tom by hand) | claude (reader = claude-opus-5-5 at medium and at low for the calibration; selftests of all three roles) | No book. The four changes Tom approved on 2026-12-18, each its own pull request: (A) claude roles pinned to exact IDs, an effort per role, the served model recorded; effort calibration on 16 published pages; `score.py` fixed to normalize page-file gold (17%); (B) one piece of work per session (18%); (C) skills linked under `.claude/skills/`, new skill `verify` with `tools/look.py` (21%); (D) `REVIEW.md` (22%) | about $1.90 (calibration drafts $1.76, selftests $0.08, probes of the command line about $0.06) |
| 2026-12-18 17:32 UTC | 2026-12-18 18:30 UTC | 1.0 | 234,445 (23%) | 0 | Claude Code (scheduled) | claude (reader = claude-opus-5-5, checker = claude-sonnet-5-5; subagents: scan check, crops, spot-read on the session model, Drive uploads haiku) | America as I Saw It (Alec-Tweedie) published (one book, as the schedule asks) (23%) | about $51 (draft $31.95, corrections $15.52, judge $1.18, check $2.18) |
| 2026-12-19 17:32 UTC | 2026-12-19 18:25 UTC | 0.9 | 24% | 0 | Claude Code (scheduled) | claude (reader = claude-opus-5-5, checker = claude-sonnet-5-5; subagents: scan check, crops, spot-read on the session model, Drive uploads haiku) | The World Displayed, vol. 1 published (one book, as the schedule asks) (24%) | about $58.5 (draft $35.36, sample $0.36, corrections $17.57, judge $1.16, check $4.05) |
| 2026-12-20 17:32 UTC | 2026-12-20 18:10 UTC | 0.6 | 24% | 0 | Claude Code (scheduled) | claude (reader = claude-opus-5-5, checker = claude-sonnet-5-5; subagents: scan check, crops, spot-read on the session model, Drive uploads haiku) | Bohemia in London (Ransome) published (one book, as the schedule asks) (24%) | about $37.9 (draft $23.12, corrections $11.69, judge $0.82, check $2.30) |
| 2026-12-21 05:25 UTC | 2026-12-21 06:10 UTC | 0.75 | 290,000 (29%) | 0 | Claude Code (scheduled) | claude (reader = claude-opus-5-5, checker = claude-sonnet-5-5; subagents on the session model: scan check, crops, four spot-read/proofreading batches) | The Early History of Coffee Houses in England (Robinson) published (one book, as the schedule asks) (29%) | about $43.8 (draft $26.32, quarters $2.00, corrections $12.58, judge $0.33, check $2.57) |
| 2026-12-21 17:32 UTC | 2026-12-21 18:05 UTC | 0.55 | 270,000 (27%) | 0 | Claude Code (scheduled) | claude (reader = claude-opus-5-5, checker = claude-sonnet-5-5; subagents on the session model: crops, spot-read) | Homes of the London Poor set waiting (edition question for Tom); Industrial Explorings in and around London (Andom) published (one book, as the schedule asks); move_pictures fix with test (27%) | about $34.1 (draft $20.73, corrections $10.56, judge $0.77, check $2.04) |
| 2026-12-21 23:36 UTC | 2026-12-21 23:50 UTC | 0.2 | 220,000 (22%) | 0 | Claude Code (scheduled) | claude (reader = claude-opus-5-5, checker = claude-sonnet-5-5; one spot-read subagent on the session model) | Homes of the London Poor (Hill) published (one book, as the schedule asks) (22%) | about $10.6 (draft $5.59, corrections $2.69, judge $0.04, check $2.27) |
| 2026-12-22 01:42 UTC | 2026-12-22 02:35 UTC | 0.9 | 495,000 (50%) | 0 | Claude Code (scheduled) | claude (reader = claude-opus-5-5, checker = claude-sonnet-5-5; subagents on the session model: scan check in three parts, four proofreaders; Drive uploads haiku, contents proposal sonnet) | A New and Accurate History and Survey of London, vol. 1 (Entick) published (one book, as the schedule asks) (50%); preflight `doubled-words` fix in a pull request of its own | about $68.2 (draft $39.25, corrections $19.12, judge $3.98, check $5.82) |
| 2026-12-22 04:23 UTC | | | | | Claude Code (scheduled, run by hand) | claude (reader = claude-opus-5-5, checker = claude-sonnet-5-5) | First periodic quality audit (60 pages, two readers) | |
