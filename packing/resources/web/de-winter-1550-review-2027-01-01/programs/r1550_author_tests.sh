#!/bin/bash
# The author's two tests of the folder lower_bounds_jan01, read first, run as his README describes them:
# tests/boxes.cpp on the tables for 37 and 86, tests/random_tiles.py on every table (250 squares for 37,
# 25 for the others). Offline, empty environment, one thread.
# Arguments: 1 = the folder lower_bounds_jan01 at the pin, 2 = a build directory, 3 = python with numpy.
set -uo pipefail
src=$1; build=$2; py=$3
g++ -O2 -std=c++17 "$src/tests/boxes.cpp" -o "$build/dw_boxes" -lpthread || exit 1
for n in 37 86; do
  echo "== tests/boxes.cpp on tables/$n.dat"
  ( TIMEFORMAT='time: real %R user %U sys %S'; time unshare -n env -i PATH=/usr/bin:/bin "$build/dw_boxes" "$src/tables/$n.dat" ) 2>&1
  echo "exit: $?"
done
for n in 37 39 50 51 65 66 67 68 69 70 82 83 84 85 86; do
  k=25; [ "$n" = 37 ] && k=250
  echo "== tests/random_tiles.py on tables/$n.dat with $k squares"
  ( TIMEFORMAT='time: real %R user %U sys %S'; time unshare -n env -i PATH=/usr/bin:/bin "$py" -I "$src/tests/random_tiles.py" "$src/tables/$n.dat" "$k" ) 2>&1
  echo "exit: $?"
done
