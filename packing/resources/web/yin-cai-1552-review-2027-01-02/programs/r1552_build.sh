#!/bin/bash
# Offline phase: no network namespace, empty environment, no credential, two cores.
# Usage: r1552_build.sh WORK PACKAGE   (PACKAGE is lean or lean-asymptotic; WORK holds elan/,
# home/ and src/ after the network phase). Runs the source's own build command, as its
# README and .github/workflows/verify.yml give it: `lake --wfail build` of the default target.
# The source's audit.sh is not run; its checks are done by r1552_probe.sh.
set -u
W=$1; P=$2
OFF="taskset -c 1,2 unshare -n env -i HOME=$W/home PATH=$W/elan/bin:/usr/bin:/bin ELAN_HOME=$W/elan LEAN_NUM_THREADS=2"
cd "$W/src/$P" || exit 17
TIMEFORMAT="%R wall_s %U user_s %S sys_s"
$OFF lean --version; $OFF lake --version
date -u +%FT%TZ
time $OFF lake --wfail build > "$W/logs/build-$P.log" 2>&1; echo "build_exit=$?"
date -u +%FT%TZ
