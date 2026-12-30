#!/usr/bin/env bash
# Replay of the author's check of issue 1513 (control E0), lane-r1513.
#
# The folder is copied to a fresh directory and run there with an empty environment
# (env -i), in a network namespace with no interface but loopback down (unshare -n),
# with assertions on and the interpreter isolated (-IB), pinned to two cores.
#
# Usage: r1513_run.sh FOLDER PYTHON RUNDIR OUTDIR
set -euo pipefail
src=$1; py=$2; run=$3; out=$4
mkdir -p "$run" "$out"
rm -rf "$run/folder" "$run/tmp" "$run/home"
cp -r "$src" "$run/folder"
mkdir -p "$run/tmp" "$run/home"
box() { # box LABEL CORES ARGS...
  local label=$1 cores=$2; shift 2
  local t0; t0=$(date +%s)
  set +e
  ( cd "$run/folder" && env -i PATH=/usr/bin:/bin HOME="$run/home" TMPDIR="$run/tmp" LC_ALL=C \
      /usr/bin/bash -c 'TIMEFORMAT="wall %R s, user %U s, sys %S s"; log=$1; clock=$2; shift 2
        { time "$@" > "$log" 2>&1; } 2> "$clock"' _ "$out/$label.log" "$out/$label.time" \
      unshare -n taskset -c "$cores" "$py" -IB "$@" )
  local rc=$?
  set -e
  echo "$label exit $rc, $(cat "$out/$label.time" | tail -1), started $(date -u -d @"$t0" +%FT%TZ)" | tee -a "$out/e0-summary.txt"
}
: > "$out/e0-summary.txt"
{ echo "python: $("$py" -IB -c 'import sys; print(sys.version)')"; echo "g++: $(g++ --version | head -1)";
  echo "kernel: $(uname -sr), cores visible $(nproc)"; echo "network inside the box (/proc/net/dev): $(unshare -n sh -c "tail -n +3 /proc/net/dev | cut -d: -f1 | tr -d \" \" | tr \"\\n\" \" \"")"; } >> "$out/e0-summary.txt"
box e0-audit 0,1 check.py
box e0-tests 0,1 tests.py
box e0-capacity-audit 0,1 capacity.py --audit
box e0-update 0,1 check.py --mode update --threads 2 --trap
box e0-capacity 0,1 capacity.py --threads 2 --trap
( cd "$run/folder" && sha256sum -c SHA256SUMS --quiet && echo "folder unchanged after the run: SHA256SUMS holds" ) >> "$out/e0-summary.txt" 2>&1
