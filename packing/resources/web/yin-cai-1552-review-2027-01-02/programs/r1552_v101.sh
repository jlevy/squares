#!/bin/bash
# The one Lean file that differs between the pin and 00a0cf44 (tag v1.0.1), built in place.
# Usage: r1552_v101.sh WORK CLONE PROGRAMS OUT    (CLONE is a clone holding both commits)
# Replaces Layer1_FanObstruction.lean by the later commit's, rebuilds offline with the
# source's command, prints the statements, replays the two rebuilt modules, then restores
# the pin's file and rebuilds again, so that WORK ends as it began.
set -u
W=$1; G=$2; P=$3; O=$4
F=SquarePackingAsymptotic/TwelveAndAHalf/Layer1_FanObstruction.lean
OFF="taskset -c 1,2 unshare -n env -i HOME=$W/home PATH=$W/elan/bin:/usr/bin:/bin ELAN_HOME=$W/elan LEAN_NUM_THREADS=2"
TIMEFORMAT="%R wall_s %U user_s %S sys_s"
cd "$W/src/lean-asymptotic" || exit 17
git -C "$G" diff --stat 4dac0f862c094fe36a9da6ce227bb060007c2956 00a0cf44a210dfdc50a3e62af7d01a21b3e70642 -- lean lean-asymptotic ':!*.md' ':!*/audit.sh'
git -C "$G" show 00a0cf44a210dfdc50a3e62af7d01a21b3e70642:lean-asymptotic/$F > "$F" || exit 18
sha256sum "$F"
time $OFF lake --wfail build > "$O/v101-build.log" 2>&1; echo "v101_build_exit=$?"
grep -c "Built SquarePackingAsymptotic" "$O/v101-build.log"
$OFF lake env lean "$P/r1552_v101.lean" > "$O/v101-statements.txt" 2>&1; echo "v101_statements_exit=$?"
for m in SquarePackingAsymptotic.TwelveAndAHalf.Layer1_FanObstruction SquarePackingAsymptotic.TwelveAndAHalf.Layer16_TwelveAndAHalf; do
  $OFF lake env leanchecker --verbose "$m"; echo "v101_replay $m exit=$?"
done
git -C "$G" show 4dac0f862c094fe36a9da6ce227bb060007c2956:lean-asymptotic/$F > "$F" || exit 19
sha256sum "$F"
time $OFF lake --wfail build > "$O/v101-restore-build.log" 2>&1; echo "restore_build_exit=$?"
