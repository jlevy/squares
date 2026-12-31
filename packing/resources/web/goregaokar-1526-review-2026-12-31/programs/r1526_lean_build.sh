#!/bin/bash
# Build Squares.Lower.Selector (and its one local import) in a staged copy of the source's Lean
# project, then print the axioms: no network, empty environment, two cores.
# Arguments: 1 = staged project (lakefile.toml, lake-manifest.json, lean-toolchain, Squares/Geometry.lean,
# Squares/Lower/Selector.lean, with Mathlib's cache already fetched), 2 = ELAN_HOME, 3 = axioms file.
set -uo pipefail
proj=$1; elan=$2; ax=$3
cd "$proj"
run() { unshare -n env -i PATH="$elan/bin:/usr/bin:/bin" HOME=/root ELAN_HOME="$elan" LAKE_NO_CACHE=1 taskset -c 0,1 "$@"; }
TIMEFORMAT='time: real %R user %U sys %S'
time run lake build Squares.Lower.Selector
echo "build exit: $?"
time run lake env lean "$ax"
echo "axioms exit: $?"
time run lake env leanchecker Squares.Lower.Selector
echo "leanchecker exit: $?"
