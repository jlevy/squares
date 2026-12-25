#!/bin/bash
# One of the 269 evaluations alone. usage: bash tools/one_class.sh A B      (A < B, two vacant marks of tools/lists/CLASSES.tsv, for example 0 1)
# It installs elan if there is no lake, compiles the program and evaluates one class; Mathlib is downloaded as source by Lake and not compiled. The class 0 1 takes about a quarter of an hour of processor time on two threads, the largest ones many hours.
set -uo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd) || exit 1
[ $# = 2 ] && [ -f "$ROOT/lean/SqPack/N43Run/c$1_$2.lean" ] || { echo "usage: bash tools/one_class.sh A B, a pair of tools/lists/CLASSES.tsv"; exit 2; }
export HOME=${HOME:-/root}; export PATH=${ELAN_HOME:-$HOME/.elan}/bin:$PATH; read -r -a LAKE <<< "${LAKE:-lake}"; mkdir -p "$ROOT/logs"
(cd "$ROOT" && sha256sum --strict --quiet -c SOURCES.sha256) || { echo "NOT STARTED: a Lean source is not the listed one"; exit 2; }
command -v "${LAKE[0]}" > /dev/null || bash "$ROOT/tools/setup.sh" elan || { echo "NOT STARTED: there is no lake, and elan could not be installed"; exit 2; }
log=$ROOT/logs/class_$1_$2.out
cd "$ROOT/lean/SqPack" || exit 1
"${LAKE[@]}" build "N43Run.c$1_$2" > "$log" 2>&1; r=$?
report=$(tr '\n' ' ' < "$log" | tr -s ' ' | grep -a -o "'SqPack.T2.Opus.N43.Run.c$1_$2' depends on axioms: \[[^]]*\]" | head -n 1)
want="'SqPack.T2.Opus.N43.Run.c$1_$2' depends on axioms: [propext, Classical.choice, Quot.sound, SqPack.T2.Opus.N43.Run.c$1_$2._native.native_decide.ax_1_1]"
sed -n '/^theorem/p' "N43Run/c$1_$2.lean"; echo "$report"
if [ "$r" = 0 ] && [ "$report" = "$want" ]; then echo "CLASS $1 $2: the evaluation gave true"; else echo "CLASS $1 $2: NOT confirmed (lake build ended with status $r): $log"; exit 1; fi
