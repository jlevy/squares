#!/bin/sh
# Build `sqcheck`, `sqproj` and `sqhead`, the Lean checkers of packing-26-unit-squares, from a checkout at commit
# 62c2534d67872d16757482f12a92a4a87c42ed75.  Needs Lean 4.36.0 (elan) and no network.
#   ./build_sqcheck.sh /path/to/packing-26-unit-squares/lean [BUILD_DIR]
# Run the result with ELAN_TOOLCHAIN=leanprover/lean4:v4.36.0 set, as `sqcheck FILE.cert`.
set -e
UP=${1:?path to the lean directory of packing-26-unit-squares}
OUT=${2:-build}
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT/SqCheck"
cp "$UP/SqCheck.lean" "$UP/SqCli.lean" "$OUT/"
for f in Core Ref Fast Boards Tree LeafCore TreeCheck TreeFast; do cp "$UP/SqCheck/$f.lean" "$OUT/SqCheck/"; done
cp "$HERE/Main.lean" "$HERE/SqProj.lean" "$HERE/ProjMain.lean" "$HERE/SqHead.lean" "$HERE/HeadMain.lean" "$HERE"/SqLeaf27*.lean "$HERE/lakefile.toml" "$HERE/lean-toolchain" "$OUT/"
(cd "$OUT" && lake build sqcheck sqproj sqhead)
echo "built: $OUT/.lake/build/bin/sqcheck, sqproj and sqhead"
