import Lean.Elab.ParseImportsFast

/-! Check the project import graph directly from source, before any project build. -/

open Lean

abbrev Imports := Std.HashMap Name (Array Name)

def readImports : IO Imports := do
  let root : System.FilePath := "SquarePacking"
  let files := (← root.walkDir).push (root.withExtension "lean")
  let mut graph : Imports := {}
  for file in files do
    if file.extension != some "lean" then continue
    let mod := (String.intercalate "." (file.withExtension "").components).toName
    let header ← parseImports' (← IO.FS.readFile file) file.toString
    let deps := header.imports.map (·.module) |>.filter (Name.isPrefixOf `SquarePacking)
    graph := graph.insert mod deps
  return graph

def reachable (graph : Imports) (root : Name) : IO (Std.HashSet Name) := do
  let mut seen := ({} : Std.HashSet Name)
  let mut todo := [root]
  repeat
    let mod :: rest := todo | break
    todo := rest
    if seen.contains mod then continue
    let some deps := graph[mod]?
      | throw <| IO.userError s!"No source for {mod} while checking {root}"
    seen := seen.insert mod
    todo := deps.toList ++ todo
  return seen

def main : IO Unit := do
  let graph ← readImports
  let all ← reachable graph `SquarePacking
  for mod in graph.keys do
    unless all.contains mod do
      throw <| IO.userError s!"{mod} is unreachable from SquarePacking.lean"
  -- The earlier order bounds and the four-orientation construction can be
  -- checked before the sharp lower bound and its consequences. Include
  -- submodules, since importing a single lemma also creates a dependency.
  let sharp := [`SquarePacking.WastedSpace.SharpWaste, `SquarePacking.WastedSpace.Transition,
    `SquarePacking.WastedSpace.Row, `SquarePacking.WastedSpace.BelowInteger]
  for entry in [`HalfInteger, `RealSides, `GridThreshold, `Orientations,
      `OrientationThreshold, `AboveGridWaste, `FourAngles] do
    let deps ← reachable graph (`SquarePacking.WastedSpace ++ entry)
    for dep in deps do
      -- BelowInteger.lean itself is the earlier half-unit estimate.
      if dep != `SquarePacking.WastedSpace.BelowInteger && sharp.any (·.isPrefixOf dep) then
        throw <| IO.userError s!"WastedSpace.{entry} unexpectedly depends on {dep}"
  -- A certificate uses arithmetic alone. The two finite transfer proofs are
  -- independent of each other and of the planar asymptotic lower bound.
  let geometry := [`CubePacking.Basic, `HypercubePacking.Basic]
  let extraSideThree := [`CubePacking.SideThree.Patch.Triangle.Certificate,
    `CubePacking.SideThree.Patch.Oblique.Check, `CubePacking.SideThree.Transverse.Certificate,
    `CubePacking.Seventeen.FaceTest.Certificate, `CubePacking.Seventeen.EdgeSegments.Certificate]
  let orientation := `CubePacking.SideThree.Orientation.Certificate
  let checks := orientation :: extraSideThree
  let constraints := [
      -- The side bounds take the waste inequality as input. The obstruction
      -- takes the two test estimates as inputs and can be checked without their proofs.
      (`WastedSpace.GridThreshold.SideBounds, [`WastedSpace.GridThreshold.Cells,
        `WastedSpace.GridThreshold.PhaseCount, `WastedSpace.GridThreshold.StrictSign]),
      (`WastedSpace.GridThreshold.Obstruction, [`WastedSpace.GridThreshold.StrictSign,
        `WastedSpace.GridThreshold.CutoffFourier, `WastedSpace.GridThreshold.SmoothedDerivatives]),
      -- SharpLimit reaches the wall argument and its local estimates. They may
      -- reuse the scalar budget lemma, but require none of the earlier
      -- path, middle-angle or signed-block arguments.
      (`Deficiency.SharpLimit, [`Deficiency.Coefficients.Paths, `Deficiency.Coefficients.Charging,
        `Deficiency.Coefficients.Middle, `Deficiency.Coefficients.Blocks]),
      (`Finite.Goebel, [`Finite.Measure, `WastedSpace]),
      (`Finite.Grid, [`Finite.HalfIntegers, `Finite.Goebel, `WastedSpace]),
      (`Finite.HalfIntegers, [`Finite.Endpoints, `Finite.Goebel, `WastedSpace]),
      (`Finite.SixDeletions, [`Finite.Grid, `Finite.HalfIntegers, `CubePacking.SixFace, `WastedSpace]),
      (`Finite.SevenDeletions, [`Finite.Grid, `Finite.HalfIntegers, `Finite.SixDeletions,
        `CubePacking.SixFace, `WastedSpace]),
      (`Finite.EightDeletions, [`CubePacking.SixFace]),
      (`CubePacking.SixFace.Certificate, geometry),
      (`CubePacking.Dichotomy.Grid, geometry),
      (`CubePacking.SquareSections, [`CubePacking.GridCover, `CubePacking.SixFace, `CubePacking.Sixteen]),
      (`CubePacking.TwentyTwo, `CubePacking.Sixteen :: checks),
      (`CubePacking.Nineteen, `CubePacking.Sixteen :: extraSideThree),
      (`CubePacking.Seventeen, [`CubePacking.Sixteen]),
      (`Piercing.SideThree.FractionalLower, `CubePacking.SideThree.Classification :: checks),
      (`Piercing.SideThree.Twenty, [`Piercing.SideThree.FractionalLower, `CubePacking.TwentyTwo,
        `CubePacking.SideThree.Classification, `CubePacking.Sixteen]),
      (`CubePacking.Transfer, [`Deficiency, `CubePacking.SixFace]),
      (`CubePacking.SixFace, [`Deficiency, `CubePacking.Transfer, `Finite.SixDeletions,
        `Finite.SevenDeletions, `Finite.EightDeletions]),
      (`CubePacking.NineDeletions, [`CubePacking.SevenDeletions, `Finite.EightDeletions,
        `CubePacking.GridCover]),
      (`CubePacking.TenDeletions, [`CubePacking.SevenDeletions, `CubePacking.GridCover]),
      (`CubePacking.ElevenDeletions, [`Finite.SevenDeletions, `Finite.EightDeletions,
        `CubePacking.SevenDeletions, `CubePacking.GridCover]),
      -- The cubic lower bound uses the planar wall argument without a two-sided limit.
      (`CubePacking.Asymptotics.DeletionLower, [`Deficiency.SharpLimit,
        `CubePacking.Asymptotics.DeletionUpper, `CubePacking.Asymptotics.Staircase]),
      -- Each cubic upper bound should build with its own planar construction.
      (`CubePacking.Asymptotics.DeletionUpper, [`CubePacking.Asymptotics.Staircase]),
      (`CubePacking.Asymptotics.Staircase, [`Deficiency.Asymptotics]),
      (`HypercubePacking, [`CubePacking.SixFace, `CubePacking.Finite, `CubePacking.TwentyTwo])]
  for (entry, forbidden) in constraints ++ checks.map (·, geometry) do
    let deps ← reachable graph (`SquarePacking ++ entry)
    for dep in forbidden do
      unless graph.contains (`SquarePacking ++ dep) do
        throw <| IO.userError s!"Update the import check for {dep}"
      if deps.contains (`SquarePacking ++ dep) then
        throw <| IO.userError s!"{entry} unexpectedly depends on {dep}"
  IO.println s!"Checked {all.size} project modules."
