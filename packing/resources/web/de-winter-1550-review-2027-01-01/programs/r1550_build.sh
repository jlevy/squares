#!/bin/bash
# Builds used by the stage 4 review of issue 1550. Nothing is run from the source folder; the compilers read it.
# Arguments: 1 = the folder lower_bounds_jan01 at the pin, 2 = a build directory (not inside the source).
set -euo pipefail
src=$1; build=$2
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$build"
# the author's checker, as his README builds it, and with a second compiler
g++ -O3 -march=native -std=c++17 "$src/verify.cpp" -o "$build/verify_gcc" -lpthread
clang++ -O3 -march=native -std=c++17 "$src/verify.cpp" -o "$build/verify_clang" -lpthread
# this lane's driver around the author's functions (dump, widths, search, at)
g++ -O2 -std=c++17 -DVERIFY_CPP="\"$src/verify.cpp\"" "$here/r1550_driver.cpp" -o "$build/r1550_driver" -lpthread
# this lane's coverage checker; -frounding-math and no contraction are part of its soundness
g++ -std=c++17 -O2 -frounding-math -ffp-contract=off -Wall -Wextra -Wno-unknown-pragmas -o "$build/r1550_cover" "$here/r1550_cover.cpp"
clang++ -std=c++17 -O2 -ffp-model=strict -Wall -Wextra -Wno-unknown-pragmas -o "$build/r1550_cover_clang" "$here/r1550_cover.cpp"
"$build/r1550_cover" selftest
"$build/r1550_cover_clang" selftest
g++ --version | head -1
clang++ --version | head -1
sha256sum "$build/verify_gcc" "$build/verify_clang" "$build/r1550_driver" "$build/r1550_cover" "$build/r1550_cover_clang"
