#!/bin/bash
# The three modules of the source that import the evaluations: `Sq28.Results`,
# `Sq28.Solution` and the root `Sq28`, whose last line is
# `#print axioms Sq28.squares_in_squares_28`. It runs only when all 27 evaluation modules
# and the 86 kernel-only modules are compiled in WORK/build; the driver stops a process at
# 6 GiB resident.
# Usage: top.sh WORK PACKET TOOLCHAIN PYTHON CAP_SECONDS
set -u
W=$1; P=$2; T=$3; PY=$4; CAP=$5
n=$(ls "$W"/build/Sq28/Replay*.olean | wc -l)
[ "$n" -eq 27 ] || { echo "only $n of 27 evaluation modules are compiled"; exit 2; }
"$PY" -I "$P/programs/replay/replay.py" --toolchain "$T" --libs "$(cat "$W/leanpath.txt")" --src "$W/src/lean" \
  --out "$W/build" --home "$W/home" --cpu-cap "$CAP" --lean-memory-mb 5800 --dynlib "$W/build/libSq28.so" \
  --log "$W/logs/top.jsonl" Sq28
