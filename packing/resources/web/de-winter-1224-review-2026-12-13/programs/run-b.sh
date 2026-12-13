#!/bin/bash
# Lane r1224, stage B: premises of all ten fields (D1), the reader control (K4), and the
# 161 and 188 identity (S2). One process at a time.
set -u
PY=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/.venv/bin/python3
G=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/resources/web/de-winter-1224-review-2026-12-13/programs
X=/tmp/claude-0/s/612915221956/scratchpad/r1224
F=$X/x1224/SquareMath-eight-lower-bounds
C=$X/checks
cd $C
field_of() { case $1 in 38main) echo $X/x1225/s38/field.json.gz ;; 38base) echo $X/x1225/s38/baseline/field.json.gz ;; *) echo $F/fields/$1.json.gz ;; esac; }
claims="53:53:76414514997/10000000000 55:55:7746855803/1000000000 56:56:78210940767/10000000000 57:57:78878343113/10000000000 58:58:7951799/1000000 161:161:128655784261/10000000000 188:188:346640057/25000000 217:217:743259/50000 38main:38:329/50 38base:38:131577/20000"
for c in $claims; do
  name=${c%%:*}; rest=${c#*:}; n=${rest%%:*}; side=${rest#*:}
  echo "=== B $name $(date -u +%FT%TZ)"
  TIMEFORMAT="premises-$name real %R user %U sys %S"; time $PY -I $G/r1224_sample.py premises $(field_of $name) --n $n --side $side --out $C/premises-$name.json
  $PY -I $G/r1224_controls.py k4 $(field_of $name) --out $C/k4-$name.json
done
echo "=== B rebuild $(date -u +%FT%TZ)"
TIMEFORMAT="rebuild-161 real %R user %U sys %S"; time $PY -I $G/r1224_rebuild.py $F/source/161.json.gz $F/fields/161.json.gz --central-gap 1/4000 --out $C/rebuild-161.json
TIMEFORMAT="rebuild-188 real %R user %U sys %S"; time $PY -I $G/r1224_rebuild.py $F/source/188.json.gz $F/fields/188.json.gz --central-gap 1/5000 --out $C/rebuild-188.json
echo "=== B done $(date -u +%FT%TZ)"
