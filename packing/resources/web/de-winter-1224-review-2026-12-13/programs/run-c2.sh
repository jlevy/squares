#!/bin/bash
# Lane r1224, stage C2 (a parameter change of the frozen search, decided after stage C
# found lower minima than r1185's list at 58 and at both fields at 38): the exact corner
# square of every field, and a denser search, 120 x 120 x 17 grid, 300 kept, 6000
# evaluations a start, 40 minima and 100 random poses evaluated exactly.
set -u
PY=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/.venv/bin/python3
G=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/resources/web/de-winter-1224-review-2026-12-13/programs
X=/tmp/claude-0/s/612915221956/scratchpad/r1224
F=$X/x1224/SquareMath-eight-lower-bounds
C=$X/checks
cd $C
field_of() { case $1 in 38main) echo $X/x1225/s38/field.json.gz ;; 38base) echo $X/x1225/s38/baseline/field.json.gz ;; *) echo $F/fields/$1.json.gz ;; esac; }
for name in ${NAMES:-55 57 56 53 38main 58 38base 161 188 217}; do
  echo "=== C2 $name $(date -u +%FT%TZ)"
  $PY -I $G/r1224_controls.py corner $(field_of $name) --out $C/corner-poses-$name.json
  $PY -I $G/r1224_sample.py exact $(field_of $name) --poses $C/corner-poses-$name.json --out $C/corner-exact-$name.json
  starts=""
  [ -f $C/starts-$name.json ] && starts="--starts $C/starts-$name.json"
  TIMEFORMAT="search2-$name real %R user %U sys %S"; time $PY -I $G/r1224_sample.py search $(field_of $name) $starts --grid 120,17 --keep 300 --maxevals 6000 --exact 40 --random 100 --seed 12242 --workers 2 --workdir $C/ws2-$name --out $C/search2-$name.json
done
echo "=== C2 done $(date -u +%FT%TZ)"
