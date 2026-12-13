#!/bin/bash
# Lane r1224, added after K1 on the main field at 38 reached its 300-second cap at eight levels:
# the same mutated field and cell at two levels, capped at 120 s, as K2 was run.
set -u
PY=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/.venv/bin/python3
P=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/programs
X=/tmp/claude-0/s/612915221956/scratchpad/r1224
C=$X/checks
cd $C
echo "=== K1b 38main $(date -u +%FT%TZ)"
TIMEFORMAT="k1b-38main real %R user %U sys %S"; time timeout 120 $PY -I $P/r1185_decide.py $X/x1225/s38/field.json.gz --sigma none --levels 2 --mass-factor 249616832908431/250000000000000 --cells "5,2" --lowest 40 --workers 1 --workdir $C/wk1b-38main --out $C/k1b-r1185-38main.json > $C/k1b-r1185-38main.log 2>&1; echo "K1b r1185 38main exit $? $(head -c 300 $C/k1b-r1185-38main.log)"
echo "=== K1b done $(date -u +%FT%TZ)"
