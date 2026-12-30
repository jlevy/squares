#!/bin/bash
# Offline phase: no network namespace, empty environment, no credential, two cores.
# Usage: r1506b_build.sh WORK   (WORK holds elan/, home/, proj/ after the network phase)
# The build command is the one the source's .github/workflows/lean.yml passes to
# leanprover/lean-action: `lake build --wfail SquarePacking SquarePacking.Axioms`.
set -u
W=$1
OFF="taskset -c 0,1 unshare -n env -i HOME=$W/home PATH=$W/elan/bin:/usr/bin:/bin ELAN_HOME=$W/elan"
cd "$W/proj" || exit 17
TIMEFORMAT="%R wall_s %U user_s %S sys_s"
$OFF lean --version > "$W/logs/versions.log" 2>&1; $OFF lake --version >> "$W/logs/versions.log" 2>&1
date -u +%FT%TZ
time $OFF lake build --wfail SquarePacking SquarePacking.Axioms > "$W/logs/build.log" 2>&1; echo "build_exit=$?"
date -u +%FT%TZ
