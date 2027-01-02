#!/bin/bash
# The search for a tile of least claim (r1550_scan.py) on each converted table named, one worker, one after
# another. Arguments: 1 = python, 2 = directory of converted tables with the exact threshold, 3 = output
# directory, 4 = tiles, 5 = descents, then the counts.
set -uo pipefail
py=$1; dir=$2; out=$3; tiles=$4; desc=$5; shift 5
here=$(cd "$(dirname "$0")" && pwd)
for n in "$@"; do
  s=$(date +%s.%N)
  env -i PATH=/usr/bin:/bin "$py" -I "$here/r1550_scan.py" "$dir/$n.json" "$tiles" "$desc" "$n" "$out/scan-$n.json" 1 > "$out/scan-$n.txt" 2>&1
  echo "exit: $?  wall seconds: $(echo "$(date +%s.%N) - $s" | bc)" >> "$out/scan-$n.txt"
done
