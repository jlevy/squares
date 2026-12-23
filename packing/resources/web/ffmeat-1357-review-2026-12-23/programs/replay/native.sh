#!/bin/bash
# Compile the C that Lean emitted in this replay for the source's six computational
# modules into one shared library, with the flags of the source's lean/finite.py
# (`leanc -O3 -DLEAN_EXPORTING -fPIC -c`, then `leanc -shared`). The compiler is the one
# bundled with the pinned Lean toolchain. Nothing of the source is executed.
# Usage: native.sh TOOLCHAIN_DIR BUILD_DIR HOME_DIR
set -euo pipefail
T=$1; B=$2; H=$3
objects=()
for m in Integer Fixed Clip Cap Propagate Search; do
  test -s "$B/Sq28.$m.c"
  env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" unshare -n leanc -O3 -DLEAN_EXPORTING -fPIC -c "$B/Sq28.$m.c" -o "$B/Sq28.$m.o"
  objects+=("$B/Sq28.$m.o")
done
env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" unshare -n leanc -shared -o "$B/libSq28.so" "${objects[@]}"
sha256sum "$B"/Sq28.*.c "$B/libSq28.so" | sed "s#$B/##"
