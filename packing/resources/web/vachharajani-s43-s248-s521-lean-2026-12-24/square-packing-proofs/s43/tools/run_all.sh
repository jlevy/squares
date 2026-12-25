#!/bin/bash
# The whole check on one machine: from this folder to the last line `done: CHECK PASS`.
# usage: bash tools/run_all.sh          (BUILD.md: what the machine must have, and what the run costs)
#   1  the machine and its tools; elan if it is not installed; the compiled library (Mathlib), fetched by `lake exe cache get`
#   2  `lake build Geometry N43Program`: the geometry, the calculus, the proof that the program is sound, and the theorem without evaluations (19 modules); Lake also compiles the program to machine code
#   3  the 269 evaluations, in the seven batches of tools/lists, one batch after another
#   4  the theorem and its audit
#   5  tools/check.py: the closing check
# A stage that fails ends the run. Start the script again to continue: Lake builds only what is missing.
# From the environment: SKIP_SETUP=1 (toolchain and library are there: leave out the installation in stage 1); BATCHES="1 4" (stage 3 for these batches only, then stop: to spread the
# work over several days); MIN_DISK_GB (15, or 5 when the packages are there); MIN_MEM_GB (40); LAKE (lake)
# Logs: logs/build_<stage>.out and logs/run_all.txt
set -uo pipefail
export LC_ALL=C HOME=${HOME:-/root}
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd) || exit 1
cd "$ROOT" || exit 1
mkdir -p logs; T0=$(date +%s); read -r -a LAKE <<< "${LAKE:-lake}"
say() { echo "$(date -u +%FT%TZ) [$(( $(date +%s) - T0 )) s] $*" | tee -a "$ROOT/logs/run_all.txt"; }
stop() { say "STOPPED: $*"; exit 1; }

# 1. the machine
for p in git curl python3 sha256sum awk tar gzip; do command -v "$p" > /dev/null || stop "missing on this machine: $p"; done
sha256sum --strict --quiet -c SOURCES.sha256 > logs/sources.txt 2>&1 || stop "a Lean source is not the listed one: logs/sources.txt"
disk=$(df -Pk . | awk 'NR == 2 {print int($4 / 1048576)}'); want=${MIN_DISK_GB:-15}; [ ! -e lean/SqPack/.lake/packages/mathlib/.lake/build/lib/lean/Mathlib.olean ] || want=${MIN_DISK_GB:-5}   # a second start: the packages are there
[ "$disk" -ge "$want" ] || stop "$disk GB of disk free, $want wanted"
mem=$(awk '/^MemAvailable/ {print int($2 / 1048576)}' /proc/meminfo); [ "$mem" -ge "${MIN_MEM_GB:-40}" ] || stop "$mem GB of memory free, ${MIN_MEM_GB:-40} wanted"
say "machine: $(getconf _NPROCESSORS_ONLN) processors, $mem GB of memory free, $disk GB of disk free; the Lean sources are the listed ones"
if [ -z "${SKIP_SETUP:-}" ]; then bash tools/setup.sh > logs/setup.out 2>&1 || stop "tools/setup.sh failed: logs/setup.out"; say "toolchain and library ready"; fi
export PATH=${ELAN_HOME:-$HOME/.elan}/bin:$PATH
cd lean/SqPack || exit 1

build() {   # build STAGE TARGET..
  local stage=$1 r; shift; say "$stage: ${#} targets"
  "${LAKE[@]}" build "$@" > "$ROOT/logs/build_$stage.out" 2>&1; r=$?
  [ "$r" = 0 ] || stop "$stage: lake build ended with status $r; logs/build_$stage.out"
  ! grep -a -q "sorryAx\|declaration uses .sorry." "$ROOT/logs/build_$stage.out" || stop "$stage: a log names sorry; logs/build_$stage.out"
  say "$stage: built"
}
# 2. the geometry, the calculus, the soundness of the program, and the program itself
build geometry Geometry N43Program || exit 1
# 3. the evaluations
for b in ${BATCHES:-1 2 3 4 5 6 7}; do
  mapfile -t classes < "$ROOT/tools/lists/batch_$b.txt" && [ "${#classes[@]}" -gt 0 ] || stop "no list tools/lists/batch_$b.txt"
  build "batch_$b" "${classes[@]}" || exit 1
done
if [ -n "${BATCHES:-}" ]; then say "batches $BATCHES built; without BATCHES the script goes on to the theorem"; exit 0; fi
# 4. the theorem and its audit
build theorem N43Join.Final N43Join.Audit || exit 1
# 5. the closing check
cd "$ROOT" || exit 1
LAKE="${LAKE[*]}" python3 -I tools/check.py > logs/check.out 2>&1; r=$?
cat logs/check.out
[ "$r" = 0 ] && [ "$(tail -n 1 logs/check.out)" = "CHECK PASS" ] || stop "tools/check.py ended with status $r; logs/check.out"
say "done: CHECK PASS"
