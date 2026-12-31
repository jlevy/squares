#!/bin/bash
# Custody for the review of issue 1526. Clones Manishearth/agentic-math without checkout into
# FRESH_DIR (which must not exist), checks out the pin, and prints what identifies the material:
# commit, trees, file list with sizes, SHA-256 of every file the claim uses, the result of the
# source's own SHA256SUMS, line ends of the witness, and Git's view of the working tree.
# Runs nothing from the clone. Usage: r1526_fetch.sh FRESH_DIR
set -euo pipefail
dir=$1
pin=28c6d3c7f0f28f16fb181078a300288c382da24d
[ ! -e "$dir" ] || { echo "$dir exists" >&2; exit 2; }
git clone -q --no-checkout https://github.com/Manishearth/agentic-math.git "$dir"
cd "$dir"
echo "head of origin when cloned: $(git rev-parse origin/HEAD)"
git -c advice.detachedHead=false checkout -q "$pin"
echo "pin: $(git rev-parse HEAD)"
echo "pin date and subject: $(git log -1 --format='%cI %s')"
echo "tree: $(git rev-parse 'HEAD^{tree}')"
echo "commits to the pin: $(git rev-list --count HEAD)  files: $(git ls-tree -r --name-only HEAD | wc -l)"
echo "commits after the pin at origin: $(git rev-list --count HEAD..origin/HEAD)"
echo "files of the claim changed after the pin:"
git diff --name-only HEAD origin/HEAD -- squares/lower/n57 squares/rust/selector-verify squares/lean/Squares/Geometry.lean squares/lean/Squares/Lower/Selector.lean squares/lean/lakefile.toml squares/lean/lake-manifest.json squares/lean/lean-toolchain LICENSE | sed 's/^/  /'
echo "(end of list)"
for t in squares/lower/n57 squares/rust/selector-verify squares/lean; do echo "tree $t: $(git rev-parse "HEAD:$t")"; done
echo "changed since 03263ff (the commit of the stated verifier CI run):"; git diff --name-only 03263ff HEAD | sed 's/^/  /'
echo "changed under squares/lean since 9fb8002 (the commit of the stated Lean CI run):"; git diff --name-only 9fb8002 HEAD -- squares/lean | sed 's/^/  /'; echo "(end of list)"
echo "files, bytes:"
git ls-tree -r -l HEAD squares/lower/n57 squares/rust/selector-verify squares/lean/Squares/Geometry.lean squares/lean/Squares/Lower/Selector.lean squares/lean/lakefile.toml squares/lean/lake-manifest.json squares/lean/lean-toolchain LICENSE ATTRIBUTIONS.md | awk '{print "  " $4 "  " $5}'
echo "sha256:"
sha256sum squares/lower/n57/* squares/rust/selector-verify/Cargo.* squares/rust/selector-verify/src/*.rs squares/lean/Squares/Geometry.lean squares/lean/Squares/Lower/Selector.lean squares/lean/lakefile.toml squares/lean/lake-manifest.json squares/lean/lean-toolchain LICENSE ATTRIBUTIONS.md | sed 's/^/  /'
echo "lines:"; wc -l squares/lower/n57/PROOF.md squares/rust/selector-verify/src/*.rs squares/lean/Squares/Geometry.lean squares/lean/Squares/Lower/Selector.lean | sed 's/^/  /'
echo "the source's SHA256SUMS, from the repository's root:"; sha256sum -c squares/lower/n57/SHA256SUMS | sed 's/^/  /'
echo "witness: CR bytes $(tr -cd '\r' < squares/lower/n57/witness.json | wc -c), LF bytes $(tr -cd '\n' < squares/lower/n57/witness.json | wc -c); blob $(git rev-parse HEAD:squares/lower/n57/witness.json); working file hashes to blob $(git hash-object --no-filters squares/lower/n57/witness.json)"
echo ".gitattributes:"; sed 's/^/  /' .gitattributes
echo "git status --short:"; git status --short | sed 's/^/  /'; echo "(end of list)"
echo "unsafe in the crate: $(grep -c 'unsafe' squares/rust/selector-verify/src/*.rs | tr '\n' ' ')"
echo "f64 or f32 by file: $(grep -c -E '\bf(64|32)\b' squares/rust/selector-verify/src/*.rs | tr '\n' ' ')"
echo "authors: $(git log --format='%an' | sort -u | tr '\n' ';')"
