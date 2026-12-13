#!/bin/bash
# Lane r1224, stage C: the float search for small unit-square captures, its minima and
# random poses evaluated exactly (S1). Starts: the replay's exact unit-square list where
# there is a replay, and a 60 x 60 x 9 grid over the reduced pose space everywhere.
set -u
PY=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/.venv/bin/python3
G=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/resources/web/de-winter-1224-review-2026-12-13/programs
X=/tmp/claude-0/s/612915221956/scratchpad/r1224
F=$X/x1224/SquareMath-eight-lower-bounds
C=$X/checks
cd $C
field_of() { case $1 in 38main) echo $X/x1225/s38/field.json.gz ;; 38base) echo $X/x1225/s38/baseline/field.json.gz ;; *) echo $F/fields/$1.json.gz ;; esac; }
for name in ${NAMES:-55 57 56 53 38main 58 38base 161 188 217}; do
  echo "=== C $name $(date -u +%FT%TZ)"
  starts=""
  if [ -f $X/replay/decide-$name.json ]; then
    $PY -I $G/r1224_receipts.py poses $X/replay/decide-$name.json --kind unit --out $C/starts-$name.json
    starts="--starts $C/starts-$name.json"
  fi
  TIMEFORMAT="search-$name real %R user %U sys %S"; time $PY -I $G/r1224_sample.py search $(field_of $name) $starts --maxevals ${MAXEVALS:-4000} --workers 2 --workdir $C/ws-$name --out $C/search-$name.json
done
echo "=== C done $(date -u +%FT%TZ)"
