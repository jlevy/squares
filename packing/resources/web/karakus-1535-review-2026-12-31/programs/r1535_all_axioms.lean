import SquarePacking.SquareCovering

/-!
Every constant of every project module in the import closure of `SquarePacking.SquareCovering`
at 098ae00, private ones included: the union of their axioms. The source's
`verification/Axioms.lean` guards 299 named covering theorems; this asks the same question of
all of them and of every lemma beneath them.

  lake env lean r1535_all_axioms.lean
-/

open Lean in
#eval show CoreM Unit from do
  let env ← getEnv
  let mut union : NameSet := {}
  let mut mods : NameSet := {}
  let mut constants := 0
  let mut theorems := 0
  let mut covering := 0
  let mut coveringTheorems := 0
  for (c, info) in env.constants.map₁.toList do
    if let some idx := env.getModuleIdxFor? c then
      let m := env.header.moduleNames[idx.toNat]!
      if (`SquarePacking).isPrefixOf m || (`AboveInt).isPrefixOf m then
        constants := constants + 1
        if info matches .thmInfo _ then theorems := theorems + 1
        if (`SquarePacking.SquareCovering).isPrefixOf m then
          covering := covering + 1
          if info matches .thmInfo _ then coveringTheorems := coveringTheorems + 1
        mods := mods.insert m
        for a in ← collectAxioms c do
          union := union.insert a
  IO.println s!"modules imported, Mathlib and the toolchain included: {env.header.moduleNames.size}"
  IO.println s!"project modules with a constant: {mods.size}"
  IO.println s!"constants: {constants}, of which theorems: {theorems}"
  IO.println s!"in SquarePacking.SquareCovering modules: {covering}, of which theorems: {coveringTheorems}"
  IO.println s!"axioms used by any of them: {union.toList}"
