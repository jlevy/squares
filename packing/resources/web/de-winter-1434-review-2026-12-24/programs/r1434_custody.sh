#!/bin/bash
# Custody facts for the review of issue 1434, from Git objects and from the folder as
# written out of them. Reads; runs nothing of the source.
# usage: r1434_custody.sh SOURCE_CLONE FOLDER_WRITTEN_OUT_AT_THE_PIN > custody.txt
set -euo pipefail
clone=$1
folder=$2
pin=9547af042c557afe7f5e7bd24967bef62097a892
name=lower_bounds_dec16
head=$(git -C "$clone" rev-parse origin/HEAD)
echo "pin            $pin  $(git -C "$clone" show -s --format=%cI "$pin")"
echo "head           $head  $(git -C "$clone" show -s --format=%cI "$head")"
echo "tree at pin    $(git -C "$clone" rev-parse "$pin:$name")"
echo "tree at head   $(git -C "$clone" rev-parse "$head:$name")"
echo "commits touching the folder up to head: $(git -C "$clone" rev-list --count "$head" -- "$name")"
echo "files at pin   $(git -C "$clone" ls-tree -r --name-only "$pin" -- "$name" | wc -l)"
echo "files written  $(find "$folder" -type f | wc -l), $(find "$folder" -type f -printf '%s\n' | awk '{s+=$1} END {print s}') bytes"
echo "SHA256SUMS     $(wc -l < "$folder/SHA256SUMS") lines, $(cd "$folder" && sha256sum -c SHA256SUMS 2>/dev/null | grep -c ': OK$') equal to the files written out"
echo
echo "# SHA-256 and Git blob of the files this review names"
for f in SHA256SUMS best.csv proof-index.csv comparison.csv verify.py full_batch.py \
    accelerated/check.cpp accelerated/spatial.h accelerated/group.h smallhigh/speedup/split.cpp \
    micro/blocks.py micro/fullgrid.py smallhigh/extra_grid.py large/cert.py ref/gridverify.py \
    ref/replay.py large/PERIODIC.md large_end/JOIN.md micro/FULLGRID.md smallhigh/EXTRA.md \
    micro/grids/G44[2-6]_*.txt micro/grids/G48[56]_*.txt micro/grids/G57[78]_*.txt \
    micro/grids/G626_*.txt micro/grids/G677_*.txt micro/grids/G730_*.txt \
    micro/grids/G843_*.txt micro/grids/G96[23]_*.txt \
    large/fields/CQP370000000-7-12w0.022-11400-158-26.txt; do
  for path in "$folder"/$f; do
    rel=${path#"$folder"/}
    echo "$(sha256sum < "$path" | cut -d' ' -f1)  $(git -C "$clone" rev-parse "$pin:$name/$rel")  $rel"
  done
done
