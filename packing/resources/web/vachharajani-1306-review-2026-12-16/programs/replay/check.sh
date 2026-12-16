#!/bin/bash
# Elaborate one of this lane's Lean files against the modules built from the source.
# No network, an empty environment. The file is copied to S/r1306/lean and elaborated
# there; its .olean stays there, and that directory is on LEAN_PATH so that a later file
# of this lane can import it. Usage: check.sh FILE.lean
set -u
S=${S:?scratch directory}
T=$S/lean-home/.elan/toolchains/leanprover--lean4---v4.36.0
B=$S/r1306/build/SqPack
name=$(basename "$1" .lean)
cp "$1" "$S/r1306/lean/$name.lean"
start=$(date +%s)
unshare -n env -i HOME="$S/r1306/home" PATH="$T/bin:/usr/bin:/bin" LEAN_NUM_THREADS=1 \
  taskset -c 2 timeout 1800 bash -c 'cd "$1" && p=$(lake env printenv LEAN_PATH) && cd "$2" && LEAN_PATH="$p:$2" lean -o "$3.olean" "$3.lean"' _ "$B" "$S/r1306/lean" "$name" \
  > "$S/r1306/lean/$name.out" 2>&1
rc=$?
echo "rc=$rc seconds=$(( $(date +%s) - start ))" >> "$S/r1306/lean/$name.out"
cat "$S/r1306/lean/$name.out"
exit $rc
