#!/bin/bash
# Run both checkers on every damaged witness of r1537_mutate.py: the reporter's unmodified verifier, and
# this lane's r1537_cover with --first --max-fail 1 (the whole decision, stopped at the first range of slope
# that fails). Arguments: 1 = verifier binary, 2 = r1537_cover binary, 3 = directory of the damaged
# witnesses, 4 = directory for the logs. Further arguments, if any, name the controls to run.
# A checker given as "-" is left out, so that one checker can be run again alone.
# One log per control and checker (its output, exit code, wall and CPU seconds), and two summaries.
set -uo pipefail
ver=$1; cov=$2; dir=$3; out=$4
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$out"
order="malformed-negative-weight malformed-empty-interval malformed-fractional-height malformed-missing-field malformed-zero-denominator mass-above mass-equal threshold-raised threshold-sharp row-removed chirality shift-altered end-shortened interval-moved height-moved side-raised-256 side-raised-128 slab-1 slab-2 slab-3 slab-4 slab-5 slab-6 slab-7 slab-0 tightest rows-reversed unknown-field threshold-probe threshold-probe-20000 threshold-probe-100007"
if [ $# -gt 4 ]; then shift 4; order="$*"; fi
for name in $order; do
  [ -f "$dir/$name.json" ] || continue
  if [ "$ver" != "-" ]; then
    timeout 3000 "$here/r1537_run.sh" "$ver" "$dir/$name.json" > "$out/$name.verifier.log" 2>&1
    code=$(grep -a '^exit:' "$out/$name.verifier.log" | tail -1 | cut -d' ' -f2)
    verdict=$(grep -a -m1 -E '^VERDICT|^LOAD FAILED|^VERIFICATION FAILED|panicked|^Error|^error' "$out/$name.verifier.log" | cut -c1-110)
    slabs=$(grep -a '^  \[FAIL\]' "$out/$name.verifier.log" | sort -u | sed 's/ *|.*//; s/^ *\[FAIL\] //' | tr '\n' ';')
    tm=$(grep -a '^time:' "$out/$name.verifier.log" | tail -1)
    echo "$name | exit ${code:-timeout} | $verdict | failing slabs: $slabs | $tm" >> "$out/summary-verifier.txt"
  fi
  if [ "$cov" != "-" ]; then
    timeout 3000 "$here/r1537_cover_run.sh" "$cov" "$dir/$name.json" --first --max-fail 1 > "$out/$name.cover.log" 2>&1
    code=$(grep -a '^exit:' "$out/$name.cover.log" | tail -1 | cut -d' ' -f2)
    verdict=$(grep -a -m1 -E '^VERDICT|^REFUSED|^json|^missing key|^key ' "$out/$name.cover.log" | cut -c1-140)
    slabs=$(grep -a '^  \[FAIL\]' "$out/$name.cover.log" | sed 's/ *|.*//; s/^ *\[FAIL\] range //' | tr '\n' ';')
    tm=$(grep -a '^time:' "$out/$name.cover.log" | tail -1)
    echo "$name | exit ${code:-timeout} | $verdict | first failing range: $slabs | $tm" >> "$out/summary-cover.txt"
  fi
done
[ "$cov" = "-" ] || echo done >> "$out/summary-cover.txt"
