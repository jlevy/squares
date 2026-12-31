#!/bin/bash
# The record of what was done, by hand and in this order, between build passes 2 and 4.
# One module, SquarePacking.Finite.FineGrid.Certificate, needs more memory to compile than
# this container had left: Mathlib's unpacked build sat on a memory file system (see
# r1535_setup.sh), and that counts against the session's memory limit. So the Mathlib build
# files that the module does not import were moved into a compressed archive on disk, the
# module was built alone, and the files were put back before the last pass.
# No file of the project and no file inside the module's import closure is touched.
# Usage: r1535_low_memory.sh WORK RAMDIR PROGRAMS MODULE
set -u
W=$1; R=$2; P=$3; M=$4
L=$R/mathlib-build/lib/lean
python3 -I "$P/r1535_set_aside.py" "$W/proj" "$L" "$M" > "$W/logs/set-aside.txt" || exit 21
taskset -c 0-2 bash -c "tar -C '$L' -cf - -T '$W/logs/set-aside.txt' | xz -1 -T3 > '$W/aside.tar.xz'" || exit 22
n=$(taskset -c 0-2 xz -dc -T3 "$W/aside.tar.xz" | tar -tf - | wc -l)
echo "entries=$n expected=$(wc -l < "$W/logs/set-aside.txt") archive_bytes=$(stat -c %s "$W/aside.tar.xz")"
[ "$n" = "$(wc -l < "$W/logs/set-aside.txt")" ] || exit 23
( cd "$L" && xargs -d '\n' rm -f < "$W/logs/set-aside.txt" )
bash "$P/r1535_build.sh" "$W" "$M"
taskset -c 0-2 bash -c "xz -dc -T3 '$W/aside.tar.xz' | tar -C '$L' -xpf -"; echo "restore_exit=$?"
echo "files_after_restore=$(find "$L" -type f | wc -l)"
rm -f "$W/aside.tar.xz"
