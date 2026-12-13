#!/bin/bash
# the controls K1 to K8 of controls-plan.json on the final programs (K9 and K10 ran after the freeze)
PY=/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/.venv/bin/python3
P=/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/resources/web/de-winter-1223-review-2026-12-13/programs
R=/home/user/squares/.claude/worktrees/agent-a34ec724f39c0d18b/packing/resources/web/de-winter-1223-review-2026-12-13/receipts
C=$R/controls
X=/tmp/claude-0/s/612915221956/scratchpad/r1223/x/main/algebraic
cd /tmp/claude-0/s/612915221956/scratchpad/r1223/run
run() { local name=$1; shift; timeout 1200 nice $PY -I -B "$@" > $C/$name.out 2>&1; echo "$name exit $?"; }
{
  s=$(date +%s)
  run K1-n206 $P/r1223_root.py $X/n206.json --control K1 --out $C/K1-n206.json
  run K2-n206 $P/r1223_root.py $X/n206.json --control K2 --out $C/K2-n206.json
  run K3-n206 $P/r1223_geometry.py $X/n206.json --control K3 --out $C/K3-n206.json
  run K4-n175 $P/r1223_qalpha.py $X/n175.json $P/data/q175.json --middle 97 --middle 142 --control K4 --out $C/K4-n175.json
  run K5-n206-propose $P/r1223_propose.py stress $X/n206.json $C/K5-n206-hint.json --control K5
  run K5-n206-check $P/r1223_foc.py $X/n206.json $R/hints/n206.json --control K5 --out $C/K5-n206.json
  run K6-n206 $P/r1223_foc.py $X/n206.json $R/hints/n206.json --control K6 --out $C/K6-n206.json
  run K7-n175-propose $P/r1223_propose.py stress $X/n175.json $C/K7-n175-hint.json
  run K7-n175-check $P/r1223_foc.py $X/n175.json $C/K7-n175-hint.json --out $C/K7-n175.json
  run K8-n206-propose $P/r1223_propose.py stress $X/n206.json $C/K8-n206-hint.json --offset-den 32
  run K8-n206-check $P/r1223_foc.py $X/n206.json $C/K8-n206-hint.json --offset-den 32 --out $C/K8-n206.json
  echo "wall seconds $(( $(date +%s) - s ))"
} > $C/controls-K1-K8.log 2>&1
