#!/bin/bash
# The unchanged verifier and every mutated copy on one corpus of r1424_diff.py.
# Usage: PY=python3 r1424_matrix.sh SHIMS CORPUS.json TABLE SIDE OUT
#   SHIMS holds shim_kSIDE.so and shim_kSIDE_M01.so ... shim_kSIDE_M13.so, each built
#   from r1424_shim.c against the unchanged cover.h or one copy of r1424_mutate.py.
# Writes OUT/run-NAME.json and OUT/run-NAME-MNN.json, NAME being the corpus file's name
# without ".json". r1424_tally.py tabulates them. Written after the source was read.
set -eu
shims=$1
corpus=$2
table=$3
side=$4
out=$5
here=$(cd "$(dirname "$0")" && pwd)
name=$(basename "$corpus" .json)
name=${name#corpus-}
mkdir -p "$out"
"${PY:-python3}" -I "$here/r1424_diff.py" run "$corpus" "$shims/shim_k$side.so" "$table" \
  "$out/run-$name.json" > /dev/null
for m in 01 02 03 04 05 06 07 08 09 10 11 12 13; do
  "${PY:-python3}" -I "$here/r1424_diff.py" run "$corpus" "$shims/shim_k${side}_M$m.so" \
    "$table" "$out/run-$name-M$m.json" > /dev/null
done
