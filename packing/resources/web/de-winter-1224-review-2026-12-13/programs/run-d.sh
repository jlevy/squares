#!/bin/bash
# Lane r1224, controls K1 (8 levels, capped at 300 s wall) and K2 (2 levels, capped at 120 s), one process each, and
# K7, added after the checker freeze: 38main with every mass times 1 - 10^-9, all cells.
set -u
PY=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/.venv/bin/python3
G=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/resources/web/de-winter-1224-review-2026-12-13/programs
P=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/programs
X=/tmp/claude-0/s/612915221956/scratchpad/r1224
F=$X/x1224/SquareMath-eight-lower-bounds
C=$X/checks
cd $C
field_of() { case $1 in 38main) echo $X/x1225/s38/field.json.gz ;; 38base) echo $X/x1225/s38/baseline/field.json.gz ;; *) echo $F/fields/$1.json.gz ;; esac; }
jget() { $PY -I -c "import json,sys; d=json.load(open(sys.argv[1])); v=d
for k in sys.argv[2].split('.'): v=v[k]
print(v)" "$1" "$2"; }
for name in ${NAMES:-55 57 56 53 38main 58 38base}; do
  f=$(field_of $name)
  echo "=== D $name $(date -u +%FT%TZ)"
  $PY -I $G/r1224_controls.py plan $f --exact $C/exact-$name.json $C/search-$name.json $C/search2-$name.json $C/corner-exact-$name.json --pad 1/1000 --out $C/plan-$name.json
  phi=$(jget $C/plan-$name.json phi); cell=$(jget $C/plan-$name.json least.cell); wcell=$(jget $C/plan-$name.json least_wall.padded_cell)
  TIMEFORMAT="k1-$name real %R user %U sys %S"; time timeout 300 $PY -I $P/r1185_decide.py $f --sigma none --levels 8 --mass-factor $phi --cells "$cell" --lowest 40 --workers 1 --workdir $C/wk1-$name --out $C/k1-r1185-$name.json > $C/k1-r1185-$name.log 2>&1; echo "K1 r1185 $name exit $? $(head -c 300 $C/k1-r1185-$name.log)"
  $PY -I $G/r1224_controls.py scale $f --factor $phi --out $C/k1-scaled-$name.json.gz
  $PY -I $G/r1224_sample.py exact $C/k1-scaled-$name.json.gz --poses $C/plan-$name-k1-pose.json --out $C/k1-exact-$name.json
  TIMEFORMAT="k2-$name real %R user %U sys %S"; time timeout 120 $PY -I $P/r1185_decide.py $f --sigma none --levels 2 --pad 1/1000 --cells "$wcell" --lowest 40 --workers 1 --workdir $C/wk2-$name --out $C/k2-r1185-$name.json > $C/k2-r1185-$name.log 2>&1; echo "K2 r1185 $name exit $? $(head -c 300 $C/k2-r1185-$name.log)"
  $PY -I $G/r1224_controls.py pad $f --pad 1/1000 --out $C/k2-padded-$name.json.gz
  $PY -I $G/r1224_sample.py exact $C/k2-padded-$name.json.gz --poses $C/plan-$name-k2-pose.json --out $C/k2-exact-$name.json
done
echo "=== K7 38main $(date -u +%FT%TZ)"
TIMEFORMAT="k7-38main real %R user %U sys %S"; time $PY -I $P/r1185_decide.py $(field_of 38main) --sigma none --levels 8 --mass-factor 999999999/1000000000 --lowest 0 --workers 2 --workdir $C/wk7-38main --out $C/k7-r1185-38main.json > $C/k7-r1185-38main.log 2>&1; echo "K7 r1185 38main exit $? $(head -c 400 $C/k7-r1185-38main.log)"
echo "=== D done $(date -u +%FT%TZ)"
