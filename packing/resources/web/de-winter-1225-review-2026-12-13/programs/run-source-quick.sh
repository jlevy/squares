#!/bin/bash
# The 1225 package's own quick checks, offline, in a copy; post-freeze.
S=/tmp/claude-0/s/612915221956/scratchpad/r1224/srcrun
P=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/.venv/bin/python3
cd $S/pkg1225 || exit 1
for cmd in "rebuild.py" "baseline/rebuild.py" "verify.py --saved" "verify.py --baseline --saved" "spot_check.py" "test_area.py"; do
  echo "### $cmd"
  TIMEFORMAT="### $cmd real %R user %U sys %S"
  time { env -i PATH=/usr/bin:/bin HOME=$S/home1225 TMPDIR=$S/tmp1225 timeout 900 $P -IBu $cmd 2>&1; echo "exit $?"; }
done
