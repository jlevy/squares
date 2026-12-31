#!/bin/bash
# Run the built, unmodified verifier on every damaged witness of r1526_mutate.py.
# Arguments: 1 = verifier binary, 2 = directory of the damaged witnesses, 3 = directory for the logs.
# Further arguments, if any, name the controls to run, and their lines are added to summary.txt.
# One log per control (the verifier's output, its exit code, wall and CPU seconds), and summary.txt.
set -uo pipefail
bin=$1; dir=$2; out=$3
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$out"
order="malformed-negative-weight malformed-empty-interval malformed-fractional-height malformed-missing-field malformed-zero-denominator mass-above threshold-sharp threshold-raised slab-0 slab-1 slab-2 slab-3 slab-4 slab-5 slab-6 slab-7 row-removed shift-altered side-raised-512 side-raised-256 chirality unknown-field tightest"
if [ $# -gt 3 ]; then shift 3; order="$*"; sed -i '/^done$/d' "$out/summary.txt"; else : > "$out/summary.txt"; fi
for name in $order; do
  [ -f "$dir/$name.json" ] || continue
  timeout 3000 "$here/r1526_run.sh" "$bin" "$dir/$name.json" > "$out/$name.log" 2>&1
  code=$(grep -a '^exit:' "$out/$name.log" | tail -1 | cut -d' ' -f2)
  verdict=$(grep -a -m1 -E '^VERDICT|^LOAD FAILED|^VERIFICATION FAILED|panicked' "$out/$name.log" | cut -c1-110)
  slabs=$(grep -a '^  \[FAIL\]' "$out/$name.log" | sort -u | sed 's/ *|.*//; s/^ *\[FAIL\] //' | tr '\n' ';')
  tm=$(grep -a '^time:' "$out/$name.log" | tail -1)
  echo "$name | exit ${code:-timeout} | $verdict | failing slabs: $slabs | $tm" >> "$out/summary.txt"
done
echo done >> "$out/summary.txt"
