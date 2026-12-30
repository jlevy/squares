#!/usr/bin/env bash
# Identity of the source of issue 1513 and of its engines against their ancestors, by
# lane-r1513. Reads a clone of JoostdeWinter/square-packing; runs git and sha256sum only.
#
# Usage: r1513_identity.sh CLONE > identity.txt
set -euo pipefail
cd "$1"
pin=7577cdc91669bc8c8fbb7403019f7b5c915b40e2
f=five_and_a_half_dec30
echo "commit: $(git rev-parse "$pin")"
echo "commit date: $(git show -s --format='%aI %an: %s' "$pin")"
echo "tree: $(git rev-parse "$pin^{tree}")"
echo "folder $f tree: $(git rev-parse "$pin:$f")"
echo "files in the folder: $(git ls-tree -r --name-only "$pin:$f" | wc -l)"
echo "bytes in the folder: $(git ls-tree -r -l "$pin:$f" | awk '{s+=$4} END {print s}')"
echo "checkout equals the pin: $(git status --porcelain | wc -l) changed paths, HEAD $(git rev-parse HEAD)"
echo
echo "SHA-256 of the files the claim rests on:"
for p in PROOF.md README.md SHA256SUMS check.py proofcheck.py capacity.py check50.py ledger.py compare.py tests.py \
  taper_check.py improvements.csv update-files.csv update-counts.csv family.csv prices.csv above1000.csv \
  engine/accelerated/check.cpp engine/accelerated/spatial.h engine/accelerated/group.h \
  engine/smallhigh/speedup/split.cpp engine/ref/quick.cpp engine/ref/upstream/geometry.py \
  engine/periodic/src/check.cpp engine/periodic/verify.py engine/periodic/PROOF.md engine/periodic/INTEGER.md; do
  echo "  $(sha256sum "$f/$p" | cut -d' ' -f1)  $p  ($(wc -l < "$f/$p") lines)"
done
echo
echo "The 21 new tables (update-files.csv):"
tail -n +2 "$f/update-files.csv" | cut -d, -f1 | while read -r t; do
  echo "  $(sha256sum "$f/$t" | cut -d' ' -f1)  $t  ($(wc -c < "$f/$t") bytes)"
done
echo
echo "Ancestors: commits of the same repository that earlier issues pinned."
for c in 9547af042c557afe7f5e7bd24967bef62097a892:lower_bounds_dec16 c94cd7679ba1e71d93152e3f64fc8ed097516d4b:five_units_dec29 \
  d195a287:lower_bounds_dec26_walls; do
  echo "  $c -> $(git rev-parse "$c" 2>/dev/null || echo missing)"
done
echo
echo "== The area engine against issue 1501's folder (c94cd767:five_units_dec29/engine), which the triage of 1501"
echo "== found byte-identical to issue 1290's (9547af04:lower_bounds_dec16). Periodic sources excluded here."
git diff --stat c94cd7679ba1e71d93152e3f64fc8ed097516d4b:five_units_dec29/engine "$pin:$f/engine" -- . ':(exclude)periodic' || true
git diff c94cd7679ba1e71d93152e3f64fc8ed097516d4b:five_units_dec29/engine "$pin:$f/engine" -- accelerated smallhigh ref/quick.cpp ref/upstream/geometry.py || true
echo
echo "== The same engine files against issue 1290's folder directly, where they exist there:"
for p in accelerated/check.cpp accelerated/spatial.h accelerated/group.h smallhigh/speedup/split.cpp ref/quick.cpp ref/upstream/geometry.py; do
  for base in 9547af042c557afe7f5e7bd24967bef62097a892:lower_bounds_dec16; do
    if git cat-file -e "$base/$p" 2>/dev/null; then
      echo "  $p: $(git diff --numstat "$base/$p" "$pin:$f/engine/$p" | awk '{print $1" added, "$2" removed"}')$(git diff --quiet "$base/$p" "$pin:$f/engine/$p" && echo identical)"
    else
      echo "  $p: not at $base/$p"
    fi
  done
done
echo
echo "== The periodic checker against issue 1461's (d195a287:lower_bounds_dec26_walls/src/check.cpp):"
git diff --stat d195a287:lower_bounds_dec26_walls/src/check.cpp "$pin:$f/engine/periodic/src/check.cpp" || true
echo "   verify.py: $(git diff --numstat d195a287:lower_bounds_dec26_walls/verify.py "$pin:$f/engine/periodic/verify.py" 2>/dev/null | awk '{print $1" added, "$2" removed"}')$(git diff --quiet d195a287:lower_bounds_dec26_walls/verify.py "$pin:$f/engine/periodic/verify.py" 2>/dev/null && echo identical)"
echo
echo "== The drivers against issue 1501's folder:"
for p in check.py proofcheck.py ledger.py compare.py tests.py capacity.py; do
  if git cat-file -e "c94cd7679ba1e71d93152e3f64fc8ed097516d4b:five_units_dec29/$p" 2>/dev/null; then
    echo "  $p: $(git diff --numstat "c94cd7679ba1e71d93152e3f64fc8ed097516d4b:five_units_dec29/$p" "$pin:$f/$p" | awk '{print $1" added, "$2" removed"}')"
  else
    echo "  $p: new in this folder"
  fi
done
echo
echo "== The 62 historical tables against issue 1461's folder (d195a287:lower_bounds_dec26_walls):"
same=0; differ=0; absent=0
for t in $(git ls-tree --name-only "$pin:$f/historical/"); do
  hit=$(git ls-tree -r d195a287:lower_bounds_dec26_walls | grep -F "$(git rev-parse "$pin:$f/historical/$t")" | head -1 || true)
  if [ -n "$hit" ]; then same=$((same+1)); else absent=$((absent+1)); fi
done
echo "  byte-identical to a file of that folder: $same; not found there: $absent"
echo
echo "== The 11 area tables of issue 1501 against its folder:"
for t in $(git ls-tree --name-only "$pin:$f/area/"); do
  if git cat-file -e "c94cd7679ba1e71d93152e3f64fc8ed097516d4b:five_units_dec29/area/$t" 2>/dev/null; then
    git diff --quiet "c94cd7679ba1e71d93152e3f64fc8ed097516d4b:five_units_dec29/area/$t" "$pin:$f/area/$t" && echo "  $t: identical" || echo "  $t: DIFFERS"
  fi
done
