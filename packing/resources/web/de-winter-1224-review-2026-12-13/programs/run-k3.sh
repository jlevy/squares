#!/bin/bash
# Lane r1224, control K3: every mass times n / (declared total), so the total is exactly n.
# r1185 must stop at its premises (PREMISES_FAIL) and this lane's reader must refuse.
set -u
PY=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/.venv/bin/python3
G=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/resources/web/de-winter-1224-review-2026-12-13/programs
P=/home/user/squares/.claude/worktrees/agent-a5e0648bf19d1fb8d/packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/programs
X=/tmp/claude-0/s/612915221956/scratchpad/r1224
F=$X/x1224/SquareMath-eight-lower-bounds
C=$X/checks
cd $C
field_of() { case $1 in 38main) echo $X/x1225/s38/field.json.gz ;; 38base) echo $X/x1225/s38/baseline/field.json.gz ;; *) echo $F/fields/$1.json.gz ;; esac; }
factors="53:530000000000/529999999999 55:550000000000/549999999999 56:560000000000/559999999999 57:570000000/569999999 58:5800000000/5799999999 38main:38000000000/37999999999 38base:38000000000/37999999999"
for c in $factors; do
  name=${c%%:*}; phi=${c#*:}
  echo "=== K3 $name factor $phi $(date -u +%FT%TZ)"
  $PY -I $P/r1185_decide.py $(field_of $name) --sigma none --levels 8 --mass-factor $phi --cells "0,0" --lowest 0 --workers 1 --workdir $C/wk3-$name --out $C/k3-r1185-$name.json; echo "r1185 exit $?"
  $PY -I $G/r1224_controls.py scale $(field_of $name) --factor $phi --out $C/k3-scaled-$name.json.gz
  $PY -I $G/r1224_sample.py premises $C/k3-scaled-$name.json.gz --out $C/k3-premises-$name.json; echo "premises exit $?"
done
echo "=== K3 done $(date -u +%FT%TZ)"
