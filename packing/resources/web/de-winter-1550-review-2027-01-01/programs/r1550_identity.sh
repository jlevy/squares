#!/bin/bash
# The identity of the source of issue 1550 at its pin, from a clone that is only read (no checkout, no hooks,
# nothing run from it). Arguments: 1 = the clone (a git directory), 2 = the pin. Prints to standard output.
set -uo pipefail
c=$1; pin=$2
g() { git -c core.hooksPath=/dev/null --git-dir="$c" "$@"; }
echo "head of origin when last fetched: $(g rev-parse refs/remotes/origin/HEAD 2>/dev/null || g rev-parse HEAD)"
echo "pin: $(g rev-parse "$pin^{commit}")"
echo "pin date, author and subject: $(g log -1 --format='%aI | %an | %s' "$pin")"
echo "tree: $(g rev-parse "$pin^{tree}")"
echo "commits to the pin: $(g rev-list --count "$pin")  files: $(g ls-tree -r --name-only "$pin" | wc -l)"
echo "commits after the pin at origin: $(g rev-list --count "$pin"..refs/remotes/origin/HEAD 2>/dev/null || echo unknown)"
echo "files the pin's commit adds or changes: $(g diff-tree --no-commit-id --name-only -r "$pin" | wc -l)"
g diff-tree --no-commit-id --name-status -r "$pin" | cut -f1 | sort | uniq -c | sed 's/^/  status /'
g diff-tree --no-commit-id --name-only -r "$pin" | cut -d/ -f1 | sort | uniq -c | sed 's/^/  /'
for d in lower_bounds_jan01 lower_bounds_jan01/tables lower_bounds_jan01/tests s58_proof s188_proof; do
  echo "tree $d: $(g rev-parse "$pin:$d")"
done
echo "blob lower_bounds_jan01/verify.cpp: $(g rev-parse "$pin:lower_bounds_jan01/verify.cpp")"
echo "blob s58_proof/verify.cpp: $(g rev-parse "$pin:s58_proof/verify.cpp")"
echo "blob LICENSE: $(g rev-parse "$pin:LICENSE")  blob lower_bounds_jan01/LICENSE: $(g rev-parse "$pin:lower_bounds_jan01/LICENSE")"
echo "s188_proof has a verify.cpp of its own: $(g cat-file -e "$pin:s188_proof/verify.cpp" 2>/dev/null && echo yes || echo no)"
echo "lines of s188_proof/README.md that name a program:"
g show "$pin:s188_proof/README.md" | grep -n "verify" | sed 's/^/  /'
echo "diff of s58_proof/verify.cpp against lower_bounds_jan01/verify.cpp: $(g diff --numstat "$pin:s58_proof/verify.cpp" "$pin:lower_bounds_jan01/verify.cpp" | cut -f1,2 | tr '\t' ' ') (lines added, removed)"
echo "files of lower_bounds_jan01 (bytes, SHA-256, path):"
g ls-tree -r -l "$pin" -- lower_bounds_jan01 | while read -r _mode _type blob size path; do
  echo "  $size $(g cat-file blob "$blob" | sha256sum | cut -d' ' -f1) $path"
done
