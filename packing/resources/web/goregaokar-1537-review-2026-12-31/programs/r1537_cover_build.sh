#!/bin/bash
# Build this lane's coverage checker. Argument: 1 = output path of the binary.
# -frounding-math keeps the compiler from assuming round-to-nearest; -ffp-contract=off forbids fused multiply-add.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
g++ -std=c++17 -O2 -frounding-math -ffp-contract=off -Wall -Wextra -Wno-unknown-pragmas -o "$1" "$here/r1537_cover.cpp"
g++ --version | head -1
"$1" selftest
