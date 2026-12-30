#!/usr/bin/env bash
# The tables of the folder that the author's update mode does not run, by lane-r1513:
# the 62 periodic tables of issue 1461 that the folder carries (check.py --mode
# historical, which includes the 15 base tables of the counts 1001 to 1015) and the three
# area tables of issue 1501 that capacity.py does not run. Same box as r1513_run.sh:
# a fresh copy, env -i, no network, assertions on, two cores.
#
# Usage: r1513_more.sh FOLDER PYTHON RUNDIR OUTDIR PROGRAMS
set -euo pipefail
src=$1; py=$2; run=$3; out=$4; programs=$5
mkdir -p "$run" "$out"
rm -rf "$run/folder" "$run/tmp" "$run/home" "$run/work"
cp -r "$src" "$run/folder"
mkdir -p "$run/tmp" "$run/home"
box() { # box LABEL CORES SCRIPT ARGS...
  local label=$1 cores=$2; shift 2
  local t0; t0=$(date +%s)
  set +e
  ( cd "$run/folder" && env -i PATH=/usr/bin:/bin HOME="$run/home" TMPDIR="$run/tmp" LC_ALL=C \
      /usr/bin/bash -c 'TIMEFORMAT="wall %R s, user %U s, sys %S s"; log=$1; clock=$2; shift 2
        { time "$@" > "$log" 2>&1; } 2> "$clock"' _ "$out/$label.log" "$out/$label.time" \
      unshare -n taskset -c "$cores" "$py" -IB "$@" )
  local rc=$?
  set -e
  echo "$label exit $rc, $(cat "$out/$label.time" | tail -1), started $(date -u -d @"$t0" +%FT%TZ)" | tee -a "$out/more-summary.txt"
}
: > "$out/more-summary.txt"
box more-area-1501 0,1 "$programs/r1513_rest.py" "$run/folder" "$run/work" 2 A-578-24.1559.txt A-786-28.1337.txt A-843-29.1292.txt
box more-historical 0,1 check.py --mode historical --threads 2 --trap
( cd "$run/folder" && sha256sum -c SHA256SUMS --quiet && echo "folder unchanged after the run: SHA256SUMS holds" ) >> "$out/more-summary.txt" 2>&1
