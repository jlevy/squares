#!/bin/bash
# Custody facts for the review of issue 1421, read from Git objects only (no checkout).
# usage: r1421_custody.sh SOURCE_CLONE ASA_CLONE
set -euo pipefail
SRC=$1; ASA=$2
C=2236f8f613735057a82aeb81a700e8d48ab3f61f
A=c393827610a703c1f017c534c4a9905e49971070
F=seven_lower_bounds_dec24
echo "source commit:   $(git -C "$SRC" rev-parse "$C^{commit}")  $(git -C "$SRC" show -s --format='%cI' "$C")"
echo "commit tree:     $(git -C "$SRC" rev-parse "$C^{tree}")"
echo "folder tree:     $(git -C "$SRC" rev-parse "$C:$F")"
echo "files in folder: $(git -C "$SRC" ls-tree -r --name-only "$C" "$F" | wc -l)"
echo "trailers:        $(git -C "$SRC" show -s --format='%(trailers:only,separator=%x20|%x20)' "$C")"
ok=0; bad=0
while read -r h f; do
  f=${f#\*}
  g=$(git -C "$SRC" cat-file blob "$C:$F/$f" | sha256sum | cut -d' ' -f1)
  if [ "$g" = "$h" ]; then ok=$((ok+1)); else bad=$((bad+1)); echo "MISMATCH $f"; fi
done < <(git -C "$SRC" cat-file blob "$C:$F/SHA256SUMS")
echo "SHA256SUMS:      $ok lines match, $bad do not; the file itself is $(git -C "$SRC" cat-file blob "$C:$F/SHA256SUMS" | sha256sum | cut -d' ' -f1)"
for f in strip/Strip-Contraction.pdf strip/Strip-Contraction.tex strip/cases.tsv certificates/cover_c8.txt \
         strip/check.py strip/tests.py strip/example.py strip/turn.py strip/projection.py strip/leaf_audit.py \
         second_check/run.py second_check/turning.c second_check/tiles.c; do
  echo "$(git -C "$SRC" cat-file blob "$C:$F/$f" | sha256sum | cut -d' ' -f1)  $(git -C "$SRC" rev-parse "$C:$F/$f")  $f"
done
for pair in "certificates/cover_c8.txt k26_and_up/cover_c8.txt" "certificates/PROOF.md PROOF.md" \
            "certificates/verify_exact.c exact/verify_exact.c" "certificates/LICENSE LICENSE"; do
  set -- $pair
  s=$(git -C "$SRC" rev-parse "$C:$F/$1"); a=$(git -C "$ASA" rev-parse "$A:$2")
  if [ "$s" = "$a" ]; then echo "same blob as asa.jp's $2 at $A: $1 ($s)"; else echo "DIFFERENT from asa.jp's $2: $1"; fi
done
