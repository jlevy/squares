import SquarePackingAsymptotic

/-!
Lane r1552 (think-ffk2), issue 1552 at 4dac0f86: every constant of every project module of
lean-asymptotic, private ones included. Prints the union of their axioms, the counts by
module as the source's audit.sh counts them (theorem constants of the module's own data),
and every constant that is an axiom, opaque, unsafe or partial.

  lake env lean r1552_all_axioms.lean     (in lean-asymptotic/, after the build)
-/

open Lean in
#eval show CoreM Unit from do
  let env ← getEnv
  let project (m : Name) : Bool :=
    (`SquarePackingAsymptotic).isPrefixOf m
  let mut union : NameSet := {}
  let mut constants := 0
  let mut theorems := 0
  let mut flagged : Array String := #[]
  let mut rows : Array String := #[]
  let mut mods := 0
  for modName in env.header.moduleNames, data in env.header.moduleData do
    if project modName then
      mods := mods + 1
      let mut c := 0
      let mut t := 0
      for info in data.constants do
        c := c + 1
        match info with
        | .thmInfo _ => t := t + 1
        | .axiomInfo _ => flagged := flagged.push s!"axiom {info.name}"
        | .opaqueInfo _ => flagged := flagged.push s!"opaque {info.name}"
        | _ => pure ()
        if info.isUnsafe then flagged := flagged.push s!"unsafe {info.name}"
        if info.isPartial then flagged := flagged.push s!"partial {info.name}"
        for a in ← collectAxioms info.name do
          union := union.insert a
      constants := constants + c
      theorems := theorems + t
      rows := rows.push s!"  {modName}: {c} constants, {t} theorems"
  IO.println s!"modules imported, Mathlib and the toolchain included: {env.header.moduleNames.size}"
  IO.println s!"project modules: {mods}"
  IO.println s!"constants: {constants}, of which theorems: {theorems}"
  for r in rows do IO.println r
  IO.println s!"axiom, opaque, unsafe or partial constants: {flagged.size}"
  for f in flagged do IO.println s!"  {f}"
  IO.println s!"axioms used by any constant: {union.toList}"
