#!/bin/bash
# Clone the source of issue 1549 into a fresh directory without a checkout, check out the folders the claim
# uses at the pin, and print what identifies the material. Runs nothing from the clone.
# Arguments: 1 = a directory that does not exist yet; 2 = this repository's packet
# packing/resources/web/de-winter-s58-s93-s217-selectors-2026-12-28 (for the comparison with the program
# and the proof text that main retains).
set -euo pipefail
dir=$1; kept=$2
pin=1b8f6002500fa2dbfe03d319553c1c65a6a3a7fa
earlier=c1e86ec
[ -e "$dir" ] && { echo "the directory exists already"; exit 2; }
git clone --quiet --no-checkout https://github.com/JoostdeWinter/square-packing "$dir"
cd "$dir"
git sparse-checkout set --no-cone /s188_proof/ /s58_proof/ /LICENSE /README.md
git checkout --quiet "$pin"
echo "source: https://github.com/JoostdeWinter/square-packing, cloned without a checkout; then s188_proof, s58_proof, LICENSE and README.md checked out at the pin"
echo "read at: $(date -u +%Y-%m-%dT%H:%MZ)"
echo "head of origin: $(git rev-parse origin/HEAD)"
echo "pin: $pin"
echo "pin date, author and subject: $(git log -1 --format='%aI %an: %s' $pin)"
echo "pin trailers: $(git log -1 --format='%(trailers)' $pin | tr '\n' ' ')"
echo "root tree: $(git rev-parse $pin^{tree})"
echo "parent: $(git log -1 --format='%H %aI %s' $pin^)"
echo "commits to the pin: $(git rev-list --count $pin)   commits after the pin at origin: $(git rev-list --count $pin..origin/HEAD)"
echo "tags at origin: $(git tag | tr '\n' ' ')"
echo "paths the pin's commit changes, by top folder:"; git diff --name-only $pin^ $pin | cut -d/ -f1 | sort | uniq -c
for d in s188_proof s58_proof s93_s217_proof; do echo "tree $d at the pin: $(git rev-parse $pin:$d)"; done
echo "tree s58_proof at $earlier, the pin of the packet main retains: $(git rev-parse $earlier:s58_proof)"
echo "files of s58_proof that differ between $earlier and the pin:"; git diff --name-status $earlier $pin -- s58_proof | sed 's/^/  /'
for f in s58_proof/verify.cpp s58_proof/PROOF.md s188_proof/LICENSE LICENSE; do echo "blob $f at the pin: $(git rev-parse $pin:$f)"; done
echo "blob s58_proof/verify.cpp at $earlier: $(git rev-parse $earlier:s58_proof/verify.cpp)"
echo "commits that touched s58_proof/verify.cpp up to the pin:"; git log --format='  %h %aI %s' $pin -- s58_proof/verify.cpp
echo "commits that touched s58_proof/PROOF.md up to the pin:"; git log --format='  %h %aI %s' $pin -- s58_proof/PROOF.md
echo "commits that touched s188_proof up to the pin:"; git log --format='  %h %aI %s' $pin -- s188_proof
echo "files of s188_proof at the pin (mode, type, blob, bytes, path):"; git ls-tree -r -l $pin s188_proof | sed 's/^/  /'
echo "SHA-256 of the files of s188_proof and of the program and proof text it names:"
find s188_proof -type f | LC_ALL=C sort | xargs sha256sum | sed 's/^/  /'
sha256sum s58_proof/verify.cpp s58_proof/PROOF.md s58_proof/README.md s58_proof/SHA256SUMS LICENSE | sed 's/^/  /'
echo "the source's own list, sha256sum -c s188_proof/SHA256SUMS:"; (cd s188_proof && sha256sum -c SHA256SUMS | sed 's/^/  /')
echo "lines of s58_proof/verify.cpp: $(wc -l < s58_proof/verify.cpp)   of s58_proof/PROOF.md: $(wc -l < s58_proof/PROOF.md)"
echo "line ends of s188_proof/data188.txt: LF $(tr -cd '\n' < s188_proof/data188.txt | wc -c), CR $(tr -cd '\r' < s188_proof/data188.txt | wc -c)"
echo "against the copies main retains in $(basename "$kept"):"
for f in verify.cpp PROOF.md LICENSE data58.txt; do
  if cmp -s "s58_proof/$f" "$kept/square-packing/s58_proof/$f"; then echo "  s58_proof/$f: the same bytes"; else echo "  s58_proof/$f: DIFFERENT"; fi
done
echo "licence, s188_proof/LICENSE, first lines:"; head -3 s188_proof/LICENSE | sed 's/^/  /'
echo "Git's view of the working tree (empty means clean):"; git status --porcelain | sed 's/^/  /'
echo "(end)"
