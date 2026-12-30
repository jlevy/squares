#!/bin/bash
# offline phase: no network namespace, empty environment, no credentials.
# Usage: r1144_build.sh WORK   (WORK holds elan/, home/, proj/ after the network phase)
set -u
W=$1
OFF="unshare -n env -i HOME=$W/home PATH=$W/elan/bin:/usr/bin:/bin ELAN_HOME=$W/elan"
cd $W/proj || exit 17
TIMEFORMAT="%R wall_s %U user_s %S sys_s"
t() { time "$@"; }
$OFF lean --version > $W/logs/versions.log 2>&1; $OFF lake --version >> $W/logs/versions.log 2>&1
date -u +%FT%TZ
t $OFF lake build > $W/logs/build.log 2>&1; echo "build_exit=$?"
t $OFF lake env lean verification/Axioms.lean > $W/logs/axioms-source.log 2>&1; echo "axioms_source_exit=$?"
t $OFF lake env lean $W/programs/r1144_axioms.lean > $W/logs/axioms-probe.log 2>&1; echo "axioms_probe_exit=$?"
t $OFF lake env bash verification/replay.sh > $W/logs/replay.log 2>&1; echo "replay_exit=$?"
date -u +%FT%TZ

# Typed after this script returned, with the same $OFF prefix and from $W/proj; their
# receipts are instances.log, control-sorry.log and control-replay-missing.log:
#   $OFF lake env lean $W/programs/r1144_instances.lean
#   $OFF lake env lean $W/programs/r1144_control_sorry.lean        # must exit 1
#   SQPACK_REPLAY_MODULE=SquarePacking.NoSuchModule, the heredoc of verification/replay.sh
#     piped to `lake env lean --stdin`                             # must exit 1
