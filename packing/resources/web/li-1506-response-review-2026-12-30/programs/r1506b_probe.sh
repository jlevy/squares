#!/bin/bash
# Offline phase, after r1506b_build.sh: the axiom probe and the controls, against the built
# library. Same isolation as the build: no network namespace, empty environment, two cores.
# Usage: r1506b_probe.sh WORK PROGRAMS OUT
#   WORK      holds elan/, home/, proj/ (the built project)
#   PROGRAMS  this directory
#   OUT       where the outputs are written
set -u
W=$1; P=$2; O=$3
OFF="taskset -c 0,1 unshare -n env -i HOME=$W/home PATH=$W/elan/bin:/usr/bin:/bin ELAN_HOME=$W/elan"
T=$(mktemp -d -p "$W")
mkdir -p "$O" "$T/R1506bCtl" "$T/mut/R1506bCtl"
cd "$W/proj" || exit 17

# 1. The probe: axioms, statements and definitions; three bridge examples must elaborate.
$OFF lake env lean "$P/r1506b_axioms.lean" > "$O/axioms.txt" 2>&1
echo "probe_exit=$?"

# 2. Control, plain file: a false statement by sorry under the source's guard form.
$OFF lake env lean "$P/r1506b_control_sorry.lean" > "$O/control-sorry.txt" 2>&1
echo "control_sorry_exit=$? (expected 1)"

# 3. Control, module form: the same across a `public import` between two `module` files.
{
  $OFF lake env /bin/sh -c "lean --root=$P/modctl -o $T/R1506bCtl/A.olean $P/modctl/R1506bCtl/A.lean"
  echo "module_A_exit=$? (expected 0, with a sorry warning)"
  $OFF lake env /bin/sh -c "LEAN_PATH=$T:\$LEAN_PATH lean --root=$P/modctl $P/modctl/R1506bCtl/B.lean"
  echo "module_B_exit=$? (expected 1)"
  $OFF lake env /bin/sh -c "LEAN_PATH=$T:\$LEAN_PATH lean --root=$P/modctl $P/modctl/R1506bCtl/C.lean"
  echo "module_C_exit=$? (expected 0)"
} > "$O/control-module.txt" 2>&1
grep -h "_exit=" "$O/control-module.txt"

# 4. Control on the source's own file: SquarePacking/Axioms.lean with `Quot.sound` struck from
#    its first expected message (line 13, not the module docstring's mention on line 10) must
#    fail, and the unchanged file must pass. The copies are made in a temporary directory and
#    are not kept.
cp SquarePacking/Axioms.lean "$T/mut/R1506bCtl/AxiomsSame.lean"
sed '0,/depends on axioms: \[propext, Classical.choice, Quot.sound\]/s//depends on axioms: [propext, Classical.choice]/' \
  SquarePacking/Axioms.lean > "$T/mut/R1506bCtl/AxiomsMutant.lean"
{
  diff SquarePacking/Axioms.lean "$T/mut/R1506bCtl/AxiomsMutant.lean" | grep -c "^>" | sed 's/^/mutant_changed_lines=/'
  diff SquarePacking/Axioms.lean "$T/mut/R1506bCtl/AxiomsMutant.lean" | grep "^[0-9]" | sed 's/^/mutant_changed_at=/' 
  $OFF lake env lean --root="$T/mut" "$T/mut/R1506bCtl/AxiomsSame.lean"
  echo "axioms_same_exit=$? (expected 0)"
  $OFF lake env lean --root="$T/mut" "$T/mut/R1506bCtl/AxiomsMutant.lean"
  echo "axioms_mutant_exit=$? (expected 1)"
} > "$O/control-axioms-file.txt" 2>&1
grep -h "_exit=\|mutant_changed" "$O/control-axioms-file.txt"
rm -rf "$T"
