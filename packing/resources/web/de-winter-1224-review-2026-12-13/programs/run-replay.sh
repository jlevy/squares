#!/bin/bash
# Lane r1224: replays of this repository's r1185 checker on the whole-board fields (decides nothing by itself; the receipts do).
PY=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/.venv/bin/python3
P=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/programs
X=/tmp/claude-0/s/612915221956/scratchpad/r1224
W=$X/replay
F=$X/x1224/SquareMath-eight-lower-bounds/fields
cd $W
for item in 55:$F/55.json.gz 57:$F/57.json.gz 56:$F/56.json.gz 53:$F/53.json.gz 38main:$X/x1225/s38/field.json.gz 58:$F/58.json.gz 38base:$X/x1225/s38/baseline/field.json.gz; do
  name=${item%%:*}; field=${item#*:}
  echo "=== $name start $(date -u +%FT%TZ)"
  TIMEFORMAT="real %R user %U sys %S"; { time $PY -I $P/r1185_decide.py $field --sigma none --levels 8 --lowest 40 --workers 2 --workdir $W/w$name --out $W/decide-$name.json > $W/decide-$name.log 2> $W/decide-$name.err ; } 2> $W/decide-$name.time
  echo "=== $name exit $? $(date -u +%FT%TZ)"
done
echo ALLDONE
