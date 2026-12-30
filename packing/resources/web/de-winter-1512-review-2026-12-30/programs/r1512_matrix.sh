#!/bin/bash
# The unchanged checker and every mutated copy on one corpus of r1512_diff.py, in one
# arithmetic path. Written after the source was read.
# Usage: PY=python3 SPOT=DIR r1512_matrix.sh SHIMS BUILD CORPUS.json TABLE OUT
#   SHIMS holds shim-BUILD.so and shim-BUILD-M01.so ..., each built from r1512_shim.c
#   against the unchanged verify.c or one copy of r1512_mutate.py; BUILD is "vector" or
#   "scalar"; SPOT is the directory of the 1424 packet's exact evaluator.
# Writes OUT/run-NAME-BUILD.json and OUT/run-NAME-BUILD-MNN.json, NAME being the corpus
# file's name without "corpus-" and ".json". A copy that ends the process (a trap of the
# overflow checks, or the loader's or the search's own stop) leaves
# OUT/run-NAME-BUILD-MNN.exit with the exit status instead. r1512_tally.py tabulates them.
set -u
shims=$1
build=$2
corpus=$3
table=$4
out=$5
here=$(cd "$(dirname "$0")" && pwd)
name=$(basename "$corpus" .json)
name=${name#corpus-}
mkdir -p "$out"
for shim in "$shims"/shim-"$build".so "$shims"/shim-"$build"-M*.so; do
  [ -e "$shim" ] || continue
  copy=$(basename "$shim" .so)
  copy=${copy#shim-"$build"}
  target="$out/run-$name-$build$copy"
  "${PY:-python3}" -I "$here/r1512_diff.py" "$SPOT" run "$corpus" "$shim" "$table" \
    "$target.json" > /dev/null 2> "$target.err"
  status=$?
  if [ "$status" -ne 0 ]; then
    echo "$status" > "$target.exit"
  fi
  [ -s "$target.err" ] || rm -f "$target.err"
done
