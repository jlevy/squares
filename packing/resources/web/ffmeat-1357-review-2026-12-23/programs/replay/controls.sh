#!/bin/bash
# Elaborate the lane's own Lean files against Mathlib alone and print one receipt:
# the reference statement, the bridge, the K5 controls, the K6 axiom control and the
# mutant control, which must fail three times. No module of the source is imported.
# Usage: controls.sh TOOLCHAIN_DIR MATHLIB_LEAN_PATH PROGRAMS_DIR WORK_DIR HOME_DIR
set -u
T=$1; LIBS=$2; PR=$3; W=$4; H=$5
mkdir -p "$W" && cp "$PR"/R1357Reference.lean "$PR"/R1357Bridge.lean "$PR"/R1357Controls.lean "$PR"/R1357AxiomControl.lean "$PR"/R1357Mutant.lean "$W"/ && cd "$W" || exit 1
L() { env -i HOME="$H" PATH="$T/bin:/usr/bin:/bin" LEAN_NUM_THREADS=1 LEAN_PATH="$W:$LIBS" unshare -n timeout 900 lean -j1 "$@" 2>&1; }
"$T/bin/lean" --version
for f in R1357Reference R1357Bridge R1357Controls; do
  echo "== $f.lean $(sha256sum < $f.lean | cut -c1-64)"
  L -DwarningAsError=true -o $f.olean $f.lean; echo "rc=$?"
done
echo "== R1357AxiomControl.lean $(sha256sum < R1357AxiomControl.lean | cut -c1-64)"
L R1357AxiomControl.lean; echo "rc=$?"
echo "== R1357Mutant.lean $(sha256sum < R1357Mutant.lean | cut -c1-64) (expected to fail)"
L R1357Mutant.lean | grep -E 'error' | cut -c1-80; echo "errors=$(L R1357Mutant.lean | grep -c ': error')"
