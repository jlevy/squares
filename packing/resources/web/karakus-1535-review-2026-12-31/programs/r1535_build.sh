#!/bin/bash
# Offline phase: no network namespace, empty environment, no credential, three cores.
# Usage: r1535_build.sh WORK TARGET...   (WORK holds elan/, home/, proj/ after the network phase)
# The source's .github/workflows/verify.yml builds with leanprover/lean-action `build: true`,
# which is `lake build` of the default target, the library `SquarePacking`.
set -u
W=$1; shift
OFF="taskset -c 0-2 unshare -n env -i HOME=$W/home PATH=$W/elan/bin:/usr/bin:/bin ELAN_HOME=$W/elan LEAN_NUM_THREADS=3"
cd "$W/proj" || exit 17
TIMEFORMAT="%R wall_s %U user_s %S sys_s"
$OFF lean --version > "$W/logs/versions.log" 2>&1; $OFF lake --version >> "$W/logs/versions.log" 2>&1
date -u +%FT%TZ
time $OFF lake build "$@" > "$W/logs/build.log" 2>&1; echo "build_exit=$?"
date -u +%FT%TZ
