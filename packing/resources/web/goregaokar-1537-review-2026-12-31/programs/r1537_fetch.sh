#!/bin/bash
# Custody for the review of issue 1537. Clones Manishearth/agentic-math without checkout into
# FRESH_DIR (which must not exist), checks out the pin, and prints what identifies the material:
# commit, trees, file list with sizes, SHA-256 of every file the claim uses, the result of the
# source's own SHA256SUMS, line ends of the witness, Git's view of the working tree, and what
# changed between the pin of issue 1526 and this pin.
# Runs nothing from the clone. Usage: r1537_fetch.sh FRESH_DIR
set -euo pipefail
dir=$1
pin=67ac3f55697211c403ba742934e9b0cd943397a3
old=28c6d3c7f0f28f16fb181078a300288c382da24d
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
echo "paths changed after the pin at origin, by top folder:"; git diff --name-only HEAD origin/HEAD | cut -d/ -f1 | sort | uniq -c | sed 's/^/  /'
echo "files of the claim changed after the pin:"
git diff --name-only HEAD origin/HEAD -- squares/lower/n55 squares/lower/n57 squares/rust/selector-verify squares/lean LICENSE | sed 's/^/  /'
echo "(end of list)"
for t in squares/lower/n55 squares/lower/n57 squares/rust/selector-verify squares/lean squares/lean/Squares/Lower; do
  echo "tree $t: at the pin $(git rev-parse "HEAD:$t"), at the pin of issue 1526 $(git rev-parse "$old:$t" 2>/dev/null || echo absent)"
done
for f in LICENSE squares/lower/n57/PROOF.md squares/lean/Squares/Lower/Selector.lean squares/lean/Squares/Geometry.lean squares/lean/lakefile.toml squares/lean/lake-manifest.json squares/lean/lean-toolchain; do
  echo "blob $f: at the pin $(git rev-parse "HEAD:$f"), at the pin of issue 1526 $(git rev-parse "$old:$f")"
done
echo "changed between the pin of issue 1526 and this pin:"; git diff --stat "$old" HEAD | tail -1; git diff --name-status "$old" HEAD | sed 's/^/  /'
echo "changed under squares/lean since 620d747 (the commit of the stated Lean CI run):"; git diff --name-only 620d747 HEAD -- squares/lean | sed 's/^/  /'; echo "(end of list)"
echo "files, bytes:"
git ls-tree -r -l HEAD squares/lower/n55 squares/lower/n57/PROOF.md squares/rust/selector-verify squares/lean/Squares/Lower/Selector.lean LICENSE ATTRIBUTIONS.md | awk '{print "  " $4 "  " $5}'
echo "sha256:"
sha256sum squares/lower/n55/* squares/lower/n57/PROOF.md squares/rust/selector-verify/Cargo.* squares/rust/selector-verify/src/*.rs squares/lean/Squares/Geometry.lean squares/lean/Squares/Lower/Selector.lean LICENSE ATTRIBUTIONS.md | sed 's/^/  /'
echo "the source's SHA256SUMS, from the repository's root:"; sha256sum -c squares/lower/n55/SHA256SUMS | sed 's/^/  /'
echo "witness: CR bytes $(tr -cd '\r' < squares/lower/n55/witness.json | wc -c), LF bytes $(tr -cd '\n' < squares/lower/n55/witness.json | wc -c); blob $(git rev-parse HEAD:squares/lower/n55/witness.json); working file hashes to blob $(git hash-object --no-filters squares/lower/n55/witness.json)"
echo "licence stated in the crate: $(grep -n '^license' squares/rust/selector-verify/Cargo.toml)"
echo "licence file, first line with a name: $(grep -m1 -n 'Apache License' LICENSE)"
echo "git status --short:"; git status --short | sed 's/^/  /'; echo "(end of list)"
echo "authors: $(git log --format='%an' | sort -u | tr '\n' ';')"
echo "other material at the pin, by folder (files):"; git ls-tree -r --name-only HEAD | awk -F/ '{print (NF>2 ? $1"/"$2 : $1)}' | sort | uniq -c | sed 's/^/  /'
echo "Lean files at the pin:"; git ls-tree -r --name-only HEAD squares/lean | grep '\.lean$' | sed 's/^/  /'
echo "commits after the pin:"; git log --format='  %h %cI %s' HEAD..origin/HEAD
