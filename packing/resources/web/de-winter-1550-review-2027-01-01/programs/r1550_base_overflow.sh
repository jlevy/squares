#!/bin/bash
# F5 on the program main retains: s58_proof/verify.cpp, unchanged, on a copy of data58.txt whose last line
# is changed to "1 274877906944 1" (n = 1, threshold 2^38). The statement "one unit square does not fit in
# a square of side below 8" is false; a sound checker refuses the copy.
# Arguments: 1 = the folder s58_proof at the pin, 2 = a build and scratch directory.
set -uo pipefail
src=$1; build=$2
sha256sum "$src/verify.cpp" | cut -d' ' -f1
g++ -O3 -march=native -std=c++17 "$src/verify.cpp" -o "$build/verify58" -lpthread || exit 1
sed '$d' "$src/data58.txt" > "$build/data58-overflow.txt"
echo "1 274877906944 1" >> "$build/data58-overflow.txt"
echo "last line of the original: $(tail -n 1 "$src/data58.txt")"
echo "last line of the copy:     $(tail -n 1 "$build/data58-overflow.txt")"
TIMEFORMAT='time: real %R user %U sys %S'
time unshare -n env -i PATH=/usr/bin:/bin "$build/verify58" "$build/data58-overflow.txt" "$src/tree58.bin" 1
echo "exit: $?"
