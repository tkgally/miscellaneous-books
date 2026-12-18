#!/bin/bash
# Claude Code runs this when a session is about to stop (.claude/settings.json). In a cloud session it holds the
# session to AGENTS.md "Unfinished work is committed and pushed": tools/check.sh passes, nothing is uncommitted,
# and the last commit is on the remote. Exit 0 = the session may stop; exit 2 = it goes on, and reads what this
# prints on stderr. After three refusals in a row it lets the session stop and says so, so that a check that cannot
# pass does not hold a session for ever: the pull request's checks are the gate that counts.
# Other agents have no such hook: they follow RESUME.md §5 by hand.
[ "$CLAUDE_CODE_REMOTE" = "true" ] || exit 0          # on a person's own computer: nothing (hooks run unsandboxed there)
cd "$CLAUDE_PROJECT_DIR" || exit 2
tries=/tmp/mb-stop-hook.tries
log=/tmp/mb-stop-hook.log

dirty=$(git status --porcelain 2>/dev/null | head -20)
if [ -z "$dirty" ] && git diff --quiet origin/main HEAD 2>/dev/null; then
  rm -f "$tries"; exit 0                              # nothing differs from main: a session that only read or answered
fi

problems=""
if ! bash tools/check.sh > "$log" 2>&1 < /dev/null; then
  problems="${problems}tools/check.sh failed; the end of its output:
$(tail -n 60 "$log" | tail -c 6000)
"
fi
if [ -n "$dirty" ]; then
  problems="${problems}Uncommitted changes (commit them: a session can end without warning):
$dirty
"
fi
if [ -z "$(git branch -r --contains HEAD 2>/dev/null)" ]; then
  problems="${problems}The last commit is not on the remote: push the session branch.
"
fi

if [ -z "$problems" ]; then rm -f "$tries"; exit 0; fi
echo try >> "$tries"
if [ "$(wc -l < "$tries")" -gt 3 ]; then
  rm -f "$tries"
  echo '{"systemMessage": "The stop hook let the session stop after three refusals: the work is not clean (see tools/check.sh and git status)."}'
  exit 0
fi
{
  echo "Before stopping (AGENTS.md, RESUME.md §5):"
  echo "$problems"
  echo "Fix the cause; do not change a check or a test to get past this. If Tom asked for the work to be left as it is, say so and stop again."
} >&2
echo "Checks failed"
exit 2
