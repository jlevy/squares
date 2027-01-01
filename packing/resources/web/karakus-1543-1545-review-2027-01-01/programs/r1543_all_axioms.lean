import SquarePacking.WastedSpace.TwoSided
import SquarePacking.HypercubePacking
import SquarePacking.Piercing.Planar
import SquarePacking.Deficiency.Rectangle
import SquarePacking.Deficiency.Rectangle.Daniel

/-!
Every constant of every project module in the import closures of the five entry modules of
issues 1543, 1544 and 1545 at da42491, private ones included: the union of their axioms, and
the counts by top directory. The source's `verification/Axioms.lean` guards named theorems;
this asks the same question of all of them and of every lemma beneath them.

  lake env lean r1543_all_axioms.lean
-/

open Lean in
#eval show CoreM Unit from do
  let env ← getEnv
  let mut union : NameSet := {}
  let mut mods : NameSet := {}
  let mut constants := 0
  let mut theorems := 0
  let mut byTop : Std.HashMap String (Nat × Nat) := {}
  let project (m : Name) : Bool :=
    (`SquarePacking).isPrefixOf m || (`AboveInt).isPrefixOf m || (`Sqpack).isPrefixOf m ||
      (`CenteredMaximal).isPrefixOf m
  for (c, info) in env.constants.map₁.toList do
    if let some idx := env.getModuleIdxFor? c then
      let m := env.header.moduleNames[idx.toNat]!
      if project m then
        constants := constants + 1
        let isThm := info matches .thmInfo _
        if isThm then theorems := theorems + 1
        let top := ".".intercalate ((m.components.take 2).map toString)
        let (a, b) := byTop.getD top (0, 0)
        byTop := byTop.insert top (a + 1, if isThm then b + 1 else b)
        mods := mods.insert m
        for a in ← collectAxioms c do
          union := union.insert a
  let projectModules := env.header.moduleNames.filter project
  IO.println s!"modules imported, Mathlib and the toolchain included: {env.header.moduleNames.size}"
  IO.println s!"project modules imported: {projectModules.size}"
  IO.println s!"project modules with a constant: {mods.size}"
  IO.println s!"constants: {constants}, of which theorems: {theorems}"
  for (k, (a, b)) in byTop.toList.mergeSort (fun x y => x.1 ≤ y.1) do
    IO.println s!"  {k}: {a} constants, {b} theorems"
  IO.println s!"axioms used by any of them: {union.toList}"
