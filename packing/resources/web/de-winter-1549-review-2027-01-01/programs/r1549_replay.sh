#!/bin/bash
# Build the source's verify.cpp as its README says, with the compiler named, and run it on one table and
# one list of boxes with one thread, no network interface and an empty environment.
# Arguments: 1 = compiler (g++ or clang++), 2 = path of verify.cpp, 3 = table, 4 = list of boxes (tree),
# 5 = directory for the binary, 6 = the runstat binary of r1549_runstat.c.
# Prints the compiler, the digests of what is built and run, the program's output, and its exit status,
# wall time, CPU time and peak resident memory.
set -uo pipefail
cxx=$1; src=$2; table=$3; tree=$4; bin=$5; runstat=$6
mkdir -p "$bin"
echo "compiler: $($cxx --version | head -1)"
echo "source: $(sha256sum "$src" | cut -d' ' -f1)  $(basename "$src")"
echo "table:  $(sha256sum "$table" | cut -d' ' -f1)  $(basename "$table")"
echo "tree:   $(sha256sum "$tree" | cut -d' ' -f1)  $(basename "$tree")"
out="$bin/verify-$(basename "$cxx")"
echo "build: $cxx -O3 -march=native -std=c++17 verify.cpp -o verify -lpthread"
"$cxx" -O3 -march=native -std=c++17 "$src" -o "$out" -lpthread || { echo "build failed"; exit 9; }
echo "binary: $(sha256sum "$out" | cut -d' ' -f1)"
echo "run: unshare -n env -i PATH=/usr/bin:/bin verify TABLE TREE 1"
"$runstat" unshare -n env -i PATH=/usr/bin:/bin "$out" "$table" "$tree" 1 2>&1
echo "exit: $?"
