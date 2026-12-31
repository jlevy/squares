#!/usr/bin/env bash
# Every run of lane-r1523's review of issues 1523 and 1524, in order, on at most two cores.
#
# Usage: r1523_all.sh DATA_DIR REPO WORK_DIR OUT_DIR
#   DATA_DIR  holds 53.txt, 54.txt and 54b.txt as r1523_fetch.sh wrote them
#   REPO      a checkout of jlevy/squares with packing/.venv built (uv sync)
#   WORK_DIR  scratch for binaries and damaged copies
#   OUT_DIR   where the receipts go
set -euo pipefail
data=$(realpath "$1"); repo=$(realpath "$2"); work=$(realpath -m "$3"); out=$(realpath -m "$4")
here=$(cd "$(dirname "$0")" && pwd)
py="$repo/packing/.venv/bin/python3"
mkdir -p "$work" "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd "$out"
"$py" -I "$here/r1523_arith.py" "$data" "$repo" arith.json > arith.txt
env -i unshare -n "$py" -I "$here/r1523_audit.py" "$data" "$repo" audit.json > audit.txt
"$py" -I "$here/r1523_replay.py" "$data" "$repo" "$work/build" replay.json > replay.txt
"$py" -I "$here/r1523_trapdiff.py" "$repo" "$work/trapdiff" "$data/54.txt" 377 trapdiff.json > trapdiff.txt
"$py" -I "$here/r1523_controls.py" "$data" "$work/build" "$work/controls" controls.json > controls.txt
"$py" -I "$here/r1523_controls.py" --baseline "$repo" "$work/build" "$work/baseline" baseline-sharp.json > baseline-sharp.txt
"$py" -I "$here/r1523_poses.py" "$data/53.txt" poses-53.json --seeds seeds-53.txt > poses-53.txt &
"$py" -I "$here/r1523_poses.py" "$data/54.txt" poses-54.json --seeds seeds-54.txt > poses-54.txt
wait
"$py" -I "$here/r1523_poses.py" "$data/54b.txt" poses-54b.json --seeds seeds-54b.txt > poses-54b.txt
