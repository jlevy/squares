#!/bin/bash
# one count through the amended pipeline at root radius 10^-E and section offsets 1/D
n=$1; E=$2; D=$3; tag=$4
PY=/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/.venv/bin/python3
P=/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/resources/web/de-winter-1223-review-2026-12-13/programs
R=/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/resources/web/de-winter-1223-review-2026-12-13/receipts
X=/tmp/claude-0/s/612915221956/scratchpad/r1223/x/main/algebraic
cd /tmp/claude-0/s/612915221956/scratchpad/r1223/run
{
  s=$(date +%s)
  echo "root radius 10^-$E, section offsets 1/$D"
  timeout 1200 nice $PY -I -B $P/r1223_root.py $X/n$n.json --radius-exp $E --out $R/root/n$n-$tag.json > /dev/null; echo "root exit $?"
  timeout 1200 nice $PY -I -B $P/r1223_geometry.py $X/n$n.json --radius-exp $E --out $R/geometry/n$n-$tag.json > /dev/null; echo "geometry exit $?"
  timeout 2400 nice $PY -I -B $P/r1223_propose.py stress $X/n$n.json $R/hints/n$n-$tag.json --offset-den $D --radius-exp $E; echo "propose exit $?"
  timeout 2400 nice $PY -I -B $P/r1223_foc.py $X/n$n.json $R/hints/n$n-$tag.json --offset-den $D --radius-exp $E --out $R/foc/n$n-$tag.json > /dev/null; echo "foc exit $?"
  echo "wall seconds $(( $(date +%s) - s ))"
} > $R/logs/n$n-$tag.log 2>&1
