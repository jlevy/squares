#!/bin/bash
# Build r1549_cover twice and run its rounding self-test: the plain build, and the build used for the long
# runs, which adds -O3 -march=native and keeps -frounding-math -ffp-contract=off.
# Arguments: 1 = directory for the binaries.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
out=$1
mkdir -p "$out"
echo "compiler: $(g++ --version | head -1)"
echo "source: $(sha256sum "$here/r1549_cover.cpp" | cut -d' ' -f1)  r1549_cover.cpp"
g++ -std=c++17 -O2 -frounding-math -ffp-contract=off -o "$out/r1549_cover" "$here/r1549_cover.cpp"
g++ -std=c++17 -O3 -march=native -frounding-math -ffp-contract=off -o "$out/r1549_cover_o3" "$here/r1549_cover.cpp"
for b in r1549_cover r1549_cover_o3; do
  echo "$b: $(sha256sum "$out/$b" | cut -d' ' -f1)"
  "$out/$b" selftest
done
