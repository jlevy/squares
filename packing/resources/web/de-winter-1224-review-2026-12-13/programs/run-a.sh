#!/bin/bash
# Lane r1224, stage A: receipts, leaves, exact cross-checks (K5, K6) and premises (D1).
# X: the scratch root holding replay/ and the unzipped packages; G: this lane's programs.
set -u
PY=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/.venv/bin/python3
G=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/resources/web/de-winter-1224-review-2026-12-13/programs
X=/tmp/claude-0/s/612915221956/scratchpad/r1224
F=$X/x1224/SquareMath-eight-lower-bounds
C=$X/checks
cd $C
field_of() { case $1 in 38main) echo $X/x1225/s38/field.json.gz ;; 38base) echo $X/x1225/s38/baseline/field.json.gz ;; *) echo $F/fields/$1.json.gz ;; esac; }
author_of() { case $1 in 38main) echo $X/x1225/s38/record.json ;; 38base) echo $X/x1225/s38/baseline/record.json ;; *) echo $F/checks/direct-$1.json.gz ;; esac; }
for name in ${NAMES:-55 57 56 53 38main 58 38base}; do
  echo "=== A $name $(date -u +%FT%TZ)"
  $PY -I $G/r1224_receipts.py compare $X/replay/decide-$name.json $(author_of $name) --out $C/compare-$name.json
  $PY -I $G/r1224_receipts.py leaves $X/replay/decide-$name.json $X/replay/w$name --out $C/leaves-$name.json
  $PY -I $G/r1224_receipts.py poses $X/replay/decide-$name.json --out $C/poses-$name.json
  TIMEFORMAT="exact-$name real %R user %U sys %S"; time $PY -I $G/r1224_sample.py exact $(field_of $name) --poses $C/poses-$name.json --out $C/exact-$name.json --workers 2
  $PY -I $G/r1224_receipts.py check $C/exact-$name.json --out $C/check-$name.json
  TIMEFORMAT="cover-$name real %R user %U sys %S"; time $PY -I $G/r1224_cover.py $X/replay/decide-$name.json $X/replay/w$name --out $C/cover-$name.json
done
echo "=== A done $(date -u +%FT%TZ)"
