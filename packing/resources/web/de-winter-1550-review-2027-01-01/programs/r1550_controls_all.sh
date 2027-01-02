#!/bin/bash
# Make the altered tables (r1550_mutate.py) and run every checker on them (r1550_controls.py), for each count
# named, one after another on one thread. Arguments: 1 = python, 2 = the author's tables directory, 3 = directory
# of converted tables, 4 = scans directory (scan-N.json), 5 = the author's verify binary, 6 = r1550_driver,
# 7 = r1550_cover, 8 = work directory for the altered tables, 9 = output directory, then the counts.
set -uo pipefail
py=$1; tables=$2; json=$3; scans=$4; verify=$5; driver=$6; cover=$7; work=$8; out=$9; shift 9
here=$(cd "$(dirname "$0")" && pwd)
for n in "$@"; do
  mkdir -p "$work/$n" "$out/controls-$n"
  if [ ! -f "$work/$n/controls.json" ]; then
    env -i PATH=/usr/bin:/bin "$py" -I "$here/r1550_mutate.py" "$tables/$n.dat" "$tables/$n.tree" "$scans/scan-$n.json" "$work/$n" > "$out/controls-$n/mutate.txt" 2>&1
  fi
  "$py" -I "$here/r1550_controls.py" "$work/$n" "$tables/$n.dat" "$json/$n.json" "$verify" "$driver" "$cover" "$py" "$out/controls-$n" 1 > "$out/controls-$n/run.txt" 2>&1
done
