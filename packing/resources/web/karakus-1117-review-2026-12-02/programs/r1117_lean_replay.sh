#!/bin/bash
# r1117: the Lean replay of issue 1117, as one script. It ran on 2 December 2026 as
# three scripts with these commands (setup, build, the source's checks) and the probe
# and control commands typed after them; this file is their consolidation, with the
# scratch directory as a parameter, and was not re-run as a whole.
#
# Usage: r1117_lean_replay.sh WORK PACKET
#   WORK    an empty scratch directory outside any repository (about 11 GB)
#   PACKET  packing/resources/web/karakus-1117-review-2026-12-02 of this repository
# Needs network access to github.com, releases.lean-lang.org and cache.mathlib.org.
set -u
WORK=$1
PACKET=$2
PIN=258736fca644fadeb8b562fccb0b3fea76d844e6
CPUS=${CPUS:-2,3}
export ELAN_HOME=$WORK/elan
export PATH=$ELAN_HOME/bin:$PATH

# 1. The source at the pin, exported without its Git directory.
git clone -q https://github.com/Hakkush-07/square-packing.git "$WORK/repo" || exit 10
git -C "$WORK/repo" archive --format=tar --prefix=proj/ $PIN | tar xf - -C "$WORK" || exit 11
(cd "$WORK/proj" && find . -type f | LC_ALL=C sort | xargs sha256sum) \
  | diff - "$PACKET/programs/source-files.sha256" || exit 12

# 2. Elan and the pinned toolchain (lean-toolchain: leanprover/lean4:v4.36.0).
cd "$WORK" || exit 13
curl -sSfL -m 300 \
  https://github.com/leanprover/elan/releases/latest/download/elan-x86_64-unknown-linux-gnu.tar.gz \
  -o elan.tar.gz || exit 14
tar xzf elan.tar.gz && ./elan-init -y --no-modify-path --default-toolchain none || exit 15
elan toolchain install leanprover/lean4:v4.36.0 || exit 16

# 3. Packages at the manifest's revisions, Mathlib's prebuilt cache, then the build.
cd "$WORK/proj" || exit 17
lean --version && lake --version
time taskset -c "$CPUS" lake exe cache get || exit 18
time taskset -c "$CPUS" lake build || exit 19

# 4. The review's probes, bridge and controls. A control must exit non-zero, except
#    ControlSorry, which must exit zero and print sorryAx.
for f in Probe Bridge ProbeTilted ControlTwin ControlAExponent ControlASide \
         ControlBExponent ControlBQuantity ControlSorry; do
  taskset -c "$CPUS" lake env lean "$PACKET/programs/lean/$f.lean" > "$WORK/$f.out" 2>&1
  echo "$f exit=$?"
done

# 5. The source's own axiom audit and kernel replay, as published.
time taskset -c "$CPUS" lake env lean verification/Axioms.lean; echo "axioms_exit=$?"
time taskset -c "$CPUS" lake env bash verification/replay.sh; echo "replay_exit=$?"
