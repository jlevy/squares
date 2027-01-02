#!/bin/bash
# Run this lane's coverage checker on the converted tables named in a queue file, one after another on one
# thread. The queue is read again before each run, so the order of what remains can be changed while it runs.
# Arguments: 1 = checker binary, 2 = directory of converted tables (N.json), 3 = output directory, 4 = queue file.
set -uo pipefail
bin=$1; dir=$2; out=$3; queue=$4
here=$(cd "$(dirname "$0")" && pwd)
while [ -s "$queue" ]; do
  n=$(head -n 1 "$queue"); sed -i 1d "$queue"
  [ -n "$n" ] || continue
  bash "$here/r1550_cover_run.sh" "$bin" "$dir/$n.json" > "$out/cover-$n.log" 2>&1
done
