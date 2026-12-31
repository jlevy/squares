#!/bin/bash
# Offline phase, after r1535_build.sh: the source's own checks, then this review's probes
# and control, against the built library. Same isolation as the build: no network
# namespace, empty environment, three cores.
# Usage: r1535_probe.sh WORK PROGRAMS OUT STEP...
#   WORK      holds elan/, home/, proj/ (the built project)
#   PROGRAMS  this directory
#   OUT       where the outputs are written
#   STEP      any of: source two axioms statements instances control replay replay-all replay-again
#   `two` needs OUT/two/ prepared by r1535_two_imports.py; `replay` is the source's replay.sh.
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
    two)
      for f in Axioms.A Axioms.B Signatures.A Signatures.B; do
        # Lean stops at 100 errors by default; every missing name is one, so the cap is lifted.
        time $OFF lake env lean -DmaxErrors=1000000 "$O/two/$f.lean" > "$O/two/$f.txt" 2>&1
        echo "two_${f}_exit=$?"
      done ;;
    replay)
      # verify.yml: "Replay Lean proofs in the kernel", with three workers instead of its four.
      time $OFF lake env bash verification/replay.sh --jobs 3 > "$O/source-replay.txt" 2>&1
      echo "source_replay_exit=$?" ;;
    replay-all)
      # The same check on every module, not stopping at a failure (r1535_replay.py).
      time $OFF lake env python3 -I "$P/r1535_replay.py" "$W/proj" 3 "$O/replay.jsonl" > "$O/replay-summary.json" 2>&1
      echo "replay_all_exit=$?" ;;
    replay-again)
      # Modules that were killed beside others, one at a time. REPLAY_AGAIN holds their names.
      time $OFF lake env python3 -I "$P/r1535_replay.py" "$W/proj" 1 "$O/replay-again.jsonl" $REPLAY_AGAIN > "$O/replay-again-summary.json" 2>&1
      echo "replay_again_exit=$?" ;;
    axioms)
      time $OFF lake env lean "$P/r1535_axioms.lean" > "$O/axioms.txt" 2>&1
      echo "axioms_exit=$?"
      time $OFF lake env lean "$P/r1535_all_axioms.lean" > "$O/all-axioms.txt" 2>&1
      echo "all_axioms_exit=$?" ;;
    statements)
      time $OFF lake env lean "$P/r1535_statements.lean" > "$O/statements.txt" 2>&1
      echo "statements_exit=$?" ;;
    instances)
      time $OFF lake env lean "$P/r1535_instances.lean" > "$O/instances.txt" 2>&1
      echo "instances_exit=$?" ;;
    control)
      time $OFF lake env lean "$P/r1535_control_sorry.lean" > "$O/control-sorry.txt" 2>&1
      echo "control_sorry_exit=$? (expected 1)"
      # The source's own guard for extra_not_sqrt, unchanged and with one axiom struck from
      # the expected message.
      { echo "import SquarePacking.SquareCovering"; sed -n '14547,14550p' verification/Axioms.lean; } > "$O/control-guard-same.lean"
      { echo "import SquarePacking.SquareCovering"; sed -n '14547,14550p' verification/Axioms.lean | sed 's/, Quot.sound//'; } > "$O/control-guard-mutant.lean"
      $OFF lake env lean "$O/control-guard-same.lean" > "$O/control-guard-same.txt" 2>&1
      echo "control_guard_same_exit=$? (expected 0)"
      $OFF lake env lean "$O/control-guard-mutant.lean" > "$O/control-guard-mutant.txt" 2>&1
      echo "control_guard_mutant_exit=$? (expected 1)"
      # The same across an import: a `module` file with a sorry, compiled, then guarded and
      # printed from plain files, which is how verification/Axioms.lean reaches the library.
      T=$(mktemp -d -p "$W"); mkdir -p "$T/R1535Ctl"
      {
        $OFF lake env /bin/sh -c "lean --root=$P/modctl -o $T/R1535Ctl/A.olean -i $T/R1535Ctl/A.ilean $P/modctl/R1535Ctl/A.lean"
        echo "module_A_exit=$? (expected 0, with a sorry warning)"
        ls "$T/R1535Ctl" | sed 's/^/module_A_wrote=/'
        $OFF lake env /bin/sh -c "LEAN_PATH=$T:\$LEAN_PATH lean $P/modctl/R1535Ctl/B.lean"
        echo "module_B_exit=$? (expected 1)"
        $OFF lake env /bin/sh -c "LEAN_PATH=$T:\$LEAN_PATH lean $P/modctl/R1535Ctl/C.lean"
        echo "module_C_exit=$? (expected 0)"
      } > "$O/control-module.txt" 2>&1
      grep -h "_exit=" "$O/control-module.txt"
      rm -rf "$T" ;;
  esac
done
