#!/bin/bash
# Runs for r1526_boxes.py: the unmodified verifier on the witness with a raised threshold, at low
# depth limits, so that it prints large boxes with its lower bound for each.
# Arguments: 1 = verifier binary, 2 = directory of the threshold witnesses (threshold-raised.json from
# r1526_mutate.py, threshold-51-50.json and threshold-6-5.json from r1526_boxes.py make), 3 = log directory.
set -uo pipefail
bin=$1; dir=$2; out=$3
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$out"
while read -r name depth; do
  timeout 1200 "$here/r1526_run.sh" "$bin" "$dir/$name.json" --max-depth "$depth" > "$out/$name-d$depth.log" 2>&1
  echo "$name depth $depth: $(grep -a -c 'UNCOVERED' "$out/$name-d$depth.log") lines, $(grep -a '^time:' "$out/$name-d$depth.log" | tail -1), $(grep -a '^exit:' "$out/$name-d$depth.log")"
done <<'LIST'
threshold-6-5 0
threshold-6-5 3
threshold-6-5 6
threshold-6-5 9
threshold-6-5 16
threshold-51-50 0
threshold-51-50 6
threshold-51-50 12
threshold-raised 6
threshold-raised 12
threshold-raised 20
LIST
