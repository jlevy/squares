#!/bin/bash
# Replay of the author's checker on the 15 tables of issue 1550, two threads, no network, empty environment.
# usage: r1550_replay.sh BINARY TABLES_DIR OUT_LOG
set -u
bin=$1; tables=$2; out=$3
: > "$out"
for n in 37 39 50 51 65 66 67 68 69 70 82 83 84 85 86; do
  TIMEFORMAT="n=$n wall=%R user=%U sys=%S"
  { time unshare -n env -i PATH=/usr/bin:/bin "$bin" "$tables/$n.dat" "$tables/$n.tree" 2 ; echo "n=$n exit=$?"; } >> "$out" 2>&1
done
