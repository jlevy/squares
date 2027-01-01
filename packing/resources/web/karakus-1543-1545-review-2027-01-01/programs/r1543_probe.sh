#!/bin/bash
# Offline phase, after r1543_build.sh: the source's own checks, then this review's probes
# and controls, against the built library. Same isolation as the build: no network
# namespace, empty environment, three cores.
# Usage: r1543_probe.sh WORK PROGRAMS OUT STEP...
#   WORK      holds elan/, home/, proj/ (the built project)
#   PROGRAMS  this directory
#   OUT       where the outputs are written
#   STEP      any of: source split axioms statements instances control replay replay-some
#   `split` needs OUT/split/ prepared by r1543_split_imports.py; `replay` is the source's replay.sh;
#   `replay-some` replays the modules named in the file REPLAY_LIST, one per line, with
#   REPLAY_JOBS workers (default 3), into OUT/REPLAY_NAME.jsonl (default replay).
set -u
W=$1; P=$2; O=$3; shift 3
OFF="taskset -c 0-2 unshare -n env -i HOME=$W/home PATH=$W/elan/bin:/usr/bin:/bin ELAN_HOME=$W/elan LEAN_NUM_THREADS=3"
TIMEFORMAT="%R wall_s %U user_s %S sys_s"
mkdir -p "$O"
cd "$W/proj" || exit 17
for step in "$@"; do
  case $step in
    source)
      # verify.yml: "Check module coverage and proof dependencies", "Check theorem axioms",
      # "Check public theorem statements and hypotheses".
      time $OFF lake env lean --run verification/Imports.lean > "$O/source-imports.txt" 2>&1
      echo "source_imports_exit=$?"
      time $OFF lake env lean verification/Axioms.lean > "$O/source-axioms.txt" 2>&1
      echo "source_axioms_exit=$?"
      time $OFF lake env lean verification/Signatures.lean > "$O/source-signatures.txt" 2>&1
      echo "source_signatures_exit=$?" ;;
    split)
      for g in "$O"/split/*.lean; do
        f=$(basename "$g" .lean)
        # Lean stops at 100 errors by default; every missing name is one, so the cap is lifted.
        time $OFF lake env lean -DmaxErrors=1000000 "$g" > "$O/split/$f.txt" 2>&1
        echo "split_${f}_exit=$?"
      done ;;
    replay)
      # verify.yml: "Replay Lean proofs in the kernel", with three workers instead of its four.
      time $OFF lake env bash verification/replay.sh --jobs 3 > "$O/source-replay.txt" 2>&1
      echo "source_replay_exit=$?" ;;
    replay-some)
      # The same check, not stopping at a failure (r1543_replay.py), on the listed modules.
      N=${REPLAY_NAME:-replay}
      time $OFF lake env python3 -I "$P/r1543_replay.py" "$W/proj" "${REPLAY_JOBS:-3}" "$O/$N.jsonl" $(cat "$REPLAY_LIST") > "$O/$N-summary.json" 2>&1
      echo "replay_${N}_exit=$?" ;;
    axioms)
      time $OFF lake env lean "$P/r1543_axioms.lean" > "$O/axioms.txt" 2>&1
      echo "axioms_exit=$?"
      time $OFF lake env lean "$P/r1543_all_axioms.lean" > "$O/all-axioms.txt" 2>&1
      echo "all_axioms_exit=$?" ;;
    statements)
      time $OFF lake env lean "$P/r1543_statements.lean" > "$O/statements.txt" 2>&1
      echo "statements_exit=$?" ;;
    instances)
      for n in 1543 1544 1545; do
        time $OFF lake env lean "$P/r1543_instances_$n.lean" > "$O/instances-$n.txt" 2>&1
        echo "instances_${n}_exit=$?"
      done ;;
    control)
      time $OFF lake env lean "$P/r1543_control_sorry.lean" > "$O/control-sorry.txt" 2>&1
      echo "control_sorry_exit=$? (expected 1)"
      # The source's own guard for strict_rectangle_sum (Q-009), unchanged and with one axiom
      # struck from the expected message. The four lines are found by the theorem's name.
      n=$(grep -n '^#print axioms SquarePacking.WastedSpace.strict_rectangle_sum$' verification/Axioms.lean | cut -d: -f1)
      echo "guard_lines=$((n-3))-$n"
      { echo "import SquarePacking.WastedSpace.TwoSided"; sed -n "$((n-3)),${n}p" verification/Axioms.lean; } > "$O/control-guard-same.lean"
      { echo "import SquarePacking.WastedSpace.TwoSided"; sed -n "$((n-3)),${n}p" verification/Axioms.lean | sed 's/, Quot.sound//'; } > "$O/control-guard-mutant.lean"
      $OFF lake env lean "$O/control-guard-same.lean" > "$O/control-guard-same.txt" 2>&1
      echo "control_guard_same_exit=$? (expected 0)"
      $OFF lake env lean "$O/control-guard-mutant.lean" > "$O/control-guard-mutant.txt" 2>&1
      echo "control_guard_mutant_exit=$? (expected 1)"
      # The same across an import: a `module` file with a sorry, compiled, then guarded and
      # printed from plain files, which is how verification/Axioms.lean reaches the library.
      T=$(mktemp -d -p "$W"); mkdir -p "$T/R1543Ctl"
      {
        $OFF lake env /bin/sh -c "lean --root=$P/modctl -o $T/R1543Ctl/A.olean -i $T/R1543Ctl/A.ilean $P/modctl/R1543Ctl/A.lean"
        echo "module_A_exit=$? (expected 0, with a sorry warning)"
        ls "$T/R1543Ctl" | sed 's/^/module_A_wrote=/'
        $OFF lake env /bin/sh -c "LEAN_PATH=$T:\$LEAN_PATH lean $P/modctl/R1543Ctl/B.lean"
        echo "module_B_exit=$? (expected 1)"
        $OFF lake env /bin/sh -c "LEAN_PATH=$T:\$LEAN_PATH lean $P/modctl/R1543Ctl/C.lean"
        echo "module_C_exit=$? (expected 0)"
      } > "$O/control-module.txt" 2>&1
      grep -h "_exit=" "$O/control-module.txt"
      rm -rf "$T" ;;
  esac
done
