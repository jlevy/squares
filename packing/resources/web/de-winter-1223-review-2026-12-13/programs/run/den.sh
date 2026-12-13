#!/bin/bash
# one count's proposer and first-order checker at a given section-offset denominator (frozen programs, unchanged)
n=$1; den=$2; tag=$3; shift 3
PY=/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/.venv/bin/python3
P=/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/resources/web/de-winter-1223-review-2026-12-13/programs
R=/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/resources/web/de-winter-1223-review-2026-12-13/receipts
X=/tmp/claude-0/s/612915221956/scratchpad/r1223/x/main/algebraic
cd /tmp/claude-0/s/612915221956/scratchpad/r1223/run
{
  s=$(date +%s)
  echo "offset denominator $den; extra arguments: $*"
  timeout 2400 nice $PY -I -B $P/r1223_propose.py stress $X/n$n.json $R/hints/n$n-$tag.json --offset-den $den "$@"; echo "propose exit $?"
  timeout 2400 nice $PY -I -B $P/r1223_foc.py $X/n$n.json $R/hints/n$n-$tag.json --offset-den $den "$@" --out $R/foc/n$n-$tag.json > /dev/null; echo "foc exit $?"
  echo "wall seconds $(( $(date +%s) - s ))"
} > $R/logs/n$n-$tag.log 2>&1
