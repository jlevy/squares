#!/bin/bash
# one count through the frozen pipeline: root, geometry, proposer, first-order checker
n=$1
PY=/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/.venv/bin/python3
P=/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/resources/web/de-winter-1223-review-2026-12-13/programs
R=/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/resources/web/de-winter-1223-review-2026-12-13/receipts
X=/tmp/claude-0/s/612915221956/scratchpad/r1223/x/main/algebraic
cd /tmp/claude-0/s/612915221956/scratchpad/r1223/run
EL=""; Q=""
if [ "$n" = 175 ]; then EL="--eliminate 97 --eliminate 142"; Q="--qalpha $R/qalpha-175.json"; fi
{
  s=$(date +%s)
  timeout 1200 nice $PY -I -B $P/r1223_root.py $X/n$n.json --out $R/root/n$n.json > /dev/null; echo "root exit $?"
  timeout 1200 nice $PY -I -B $P/r1223_geometry.py $X/n$n.json --out $R/geometry/n$n.json > /dev/null; echo "geometry exit $?"
  timeout 2400 nice $PY -I -B $P/r1223_propose.py stress $X/n$n.json $R/hints/n$n.json $EL; echo "propose exit $?"
  timeout 2400 nice $PY -I -B $P/r1223_foc.py $X/n$n.json $R/hints/n$n.json $EL $Q --out $R/foc/n$n.json > /dev/null; echo "foc exit $?"
  echo "wall seconds $(( $(date +%s) - s ))"
} > $R/logs/n$n.log 2>&1
