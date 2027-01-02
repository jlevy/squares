#!/bin/bash
# Offline phase, after r1552_build.sh: this review's probes and controls against the two
# built packages. Same isolation as the build: no network namespace, empty environment,
# two cores. Nothing of the source is run but its Lean files, inside `lean`.
# Usage: r1552_probe.sh WORK PROGRAMS OUT STEP...
#   STEP: axioms statements instances control-sorry control-witness replay core
set -u
W=$1; P=$2; O=$3; shift 3
OFF="taskset -c 1,2 unshare -n env -i HOME=$W/home PATH=$W/elan/bin:/usr/bin:/bin ELAN_HOME=$W/elan LEAN_NUM_THREADS=2"
TIMEFORMAT="%R wall_s %U user_s %S sys_s"
mkdir -p "$O"
A="$W/src/lean-asymptotic"; C="$W/src/lean"
block() { # block LETTER [SIDE]: the header of the control file and one block of it
  sed -n '1,/^open /p' "$P/r1552_control_witness.lean"
  sed -n "/^-- BLOCK $1:/,/^-- END/p" "$P/r1552_control_witness.lean" | sed "s/SIDE/${2:-0}/"
}
for step in "$@"; do
  cd "$A" || exit 17
  case $step in
    axioms)
      time $OFF lake env lean "$P/r1552_axioms.lean" > "$O/axioms.txt" 2>&1; echo "axioms_exit=$?"
      time $OFF lake env lean "$P/r1552_all_axioms.lean" > "$O/all-axioms.txt" 2>&1; echo "all_axioms_exit=$?" ;;
    statements)
      time $OFF lake env lean "$P/r1552_statements.lean" > "$O/statements.txt" 2>&1; echo "statements_exit=$?" ;;
    instances)
      time $OFF lake env lean "$P/r1552_instances.lean" > "$O/instances.txt" 2>&1; echo "instances_exit=$?" ;;
    control-sorry)
      $OFF lake env lean "$P/r1552_control_sorry.lean" > "$O/control-sorry.txt" 2>&1
      echo "control_sorry_exit=$? (a sorry warning; the print must name sorryAx)" ;;
    control-witness)
      T=$(mktemp -d -p "$W")
      for b in P A B C D; do
        block $b > "$T/ctl$b.lean"
        ( time $OFF lake env lean "$T/ctl$b.lean" ) > "$O/control-witness-$b.txt" 2>&1
        echo "control_witness_${b}_exit=$? (expected $([ $b = P ] && echo 0 || echo 1))"
      done
      # Block E: bisection for the least side the source's checker accepts for its 72 tiles.
      lo=89994628636000; hi=89995628636000   # lo refused (block A), hi accepted (block P)
      while [ $((hi - lo)) -gt 1 ]; do
        mid=$(( (lo + hi) / 2 ))
        block E $mid > "$T/ctlE.lean"
        if $OFF lake env lean "$T/ctlE.lean" > /dev/null 2>&1; then hi=$mid; else lo=$mid; fi
      done
      echo "least_side_accepted_for_r72=$hi refused=$lo" | tee "$O/control-witness-E.txt"
      rm -rf "$T" ;;
    replay)
      : > "$O/replay.txt"
      for m in $(cd "$A" && find SquarePackingAsymptotic.lean SquarePackingAsymptotic -name '*.lean' | sed 's/\.lean$//; s|/|.|g' | sort); do
        s=$(date +%s.%N)
        $OFF lake env leanchecker --verbose "$m" > "$O/replay-one.txt" 2>&1; e=$?
        echo "$m exit=$e seconds=$(echo "$(date +%s.%N) - $s" | bc) $(tr '\n' ' ' < "$O/replay-one.txt" | cut -c1-200)" >> "$O/replay.txt"
      done
      rm -f "$O/replay-one.txt"
      echo "replay_modules=$(grep -c . "$O/replay.txt") replay_ok=$(grep -c 'exit=0 ' "$O/replay.txt")" ;;
    core)
      cd "$C" || exit 17
      time $OFF lake env lean "$P/r1552_all_axioms_core.lean" > "$O/all-axioms-core.txt" 2>&1; echo "all_axioms_core_exit=$?"
      : > "$O/replay-core.txt"
      for m in $(find SquarePacking.lean SquarePacking -name '*.lean' | sed 's/\.lean$//; s|/|.|g' | sort); do
        s=$(date +%s.%N)
        $OFF lake env leanchecker --verbose "$m" > "$O/replay-one.txt" 2>&1; e=$?
        echo "$m exit=$e seconds=$(echo "$(date +%s.%N) - $s" | bc) $(tr '\n' ' ' < "$O/replay-one.txt" | cut -c1-200)" >> "$O/replay-core.txt"
      done
      rm -f "$O/replay-one.txt"
      echo "replay_core_modules=$(grep -c . "$O/replay-core.txt") replay_core_ok=$(grep -c 'exit=0 ' "$O/replay-core.txt")" ;;
  esac
done
