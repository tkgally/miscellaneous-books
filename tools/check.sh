#!/bin/bash
# What must hold before a merge and can be checked in seconds: the regression tests (they include the queue's
# consistency and the guard on tracked files) and the guard on what a change touches (tools/guard.py pr).
# Run by the pull-request workflow (.github/workflows/checks.yml), by the Claude Code stop hook
# (.claude/hooks/on-stop.sh) and by hand before a pull request, by any agent.
# Usage: tools/check.sh [BASE]     BASE: the commit or branch the change starts from (default origin/main)
cd "$(dirname "$0")/.." || exit 1
base=${1:-origin/main}
failed=""
tools/run_tests.sh || failed="$failed tests"
if git rev-parse --verify --quiet "$base^{commit}" >/dev/null; then
  python3 tools/guard.py pr "$base" || failed="$failed guard-pr"
else
  echo "check.sh: no commit $base here; the guard on the change was not run (git fetch origin main)"
fi
if [ -n "$failed" ]; then echo "check.sh: FAILED:$failed"; exit 1; fi
echo "check.sh: OK"
