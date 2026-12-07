/-
SqProj -- `sqproj`, the Lean checker for the projection trees of the s(27) lower bound.

`sqproj MASK file.cert` runs `SqLeaf27.projRun27` (`SqLeaf27Check.lean`) on the certificate in `file.cert`
for the support `MASK` (the bit mask of the marks of the rack that are occupied): the header must be the
rack of 27 squares with every assigned mark in the support, and the cached tree walk of
packing-26-unit-squares (`SqCheck.TreeFast.treeRunFastG`, commit 62c2534d67872d16757482f12a92a4a87c42ed75,
used unchanged for cuts, splits and `E` leaves) must accept the tree with the leaf test `leafOk27`
(`SqLeaf27State.lean`) at every projection leaf `G`.  This file only parses the certificate file: the
header lines, and the proof lines `C`, `S`, `E`, `G` (the leaf `P` is not accepted; `RHALF` and `RBINS`
lines are unknown header keys).  `lean27/Sq27/Proj.lean` proves in Lean that an accepted run gives
`SideGEH` for the class of the support (`Sq27.projRun27_sound`).
-/
import SqCheck
import SqCli
import SqLeaf27Check

open SqCheck Parse Sq26.Tree

namespace SqProj

def ofStep : Step → TStep
  | .cut i a A B C r => .cut i a A B C r
  | .split i k v => .split i k v
  | .leaf i => .leaf i

def parsePStep (b : ByteArray) (toks : Array (Nat × Nat)) : Except String TStep :=
  if tokIs b toks[0]! "G" then
    if toks.size == 1 then .ok .hleaf else .error "bad projection leaf"
  else if tokIs b toks[0]! "P" then .error "the leaf P is not supported"
  else (parseStep b toks).map ofStep

/-- Parse a whole certificate.  An error carries the 1-based proof step number (0 for the header). -/
def parseProjCert (b : ByteArray) : Except (Nat × String) (Cert × List TStep) := do
  let n := b.size
  let mut pos := 0
  let mut L : Option Frac := none
  let mut rho : Option Frac := none
  let mut marks : Array (Frac × Frac) := #[]
  let mut grid : Array (Int × Int) := #[]
  let mut tiles : Option (Array Int) := none
  let mut assigned : Option (Array Int) := none
  let mut inProof := false
  -- header
  while pos < n && !inProof do
    let (toks, next, _) := lineTokens b pos
    pos := next
    if toks.size == 0 then continue
    let key := toks[0]!
    if tokIs b key "L" || tokIs b key "RHO" then
      if h : 1 < toks.size then
        match parseFrac? b toks[1] with
        | some f => if tokIs b key "L" then L := some f else rho := some f
        | none => throw (0, "header fraction")
      else throw (0, "header fraction")
    else if tokIs b key "MARKS" || tokIs b key "GRID" then
      let isMarks := tokIs b key "MARKS"
      let cnt ← (if h : 1 < toks.size then
          match parseInt? b toks[1] with
          | some c => pure c.toNat
          | none => throw (0, "header count")
        else throw (0, "header count") : Except (Nat × String) Nat)
      for _ in [0:cnt] do
        if pos >= n then throw (0, "header ends inside a list")
        let (lt, next, _) := lineTokens b pos
        pos := next
        if lt.size != 2 then throw (0, "list line must have two entries")
        if isMarks then
          match parseFrac? b lt[0]!, parseFrac? b lt[1]! with
          | some x, some y => marks := marks.push (x, y)
          | _, _ => throw (0, "mark line")
        else
          match parseInt? b lt[0]!, parseInt? b lt[1]! with
          | some p, some q => grid := grid.push (p, q)
          | _, _ => throw (0, "grid line")
    else if tokIs b key "TILES" || tokIs b key "ASSIGNED" then
      let cnt ← (if h : 1 < toks.size then
          match parseInt? b toks[1] with
          | some c => if c < 0 then throw (0, "header count") else pure c.toNat
          | none => throw (0, "header count")
        else throw (0, "header count") : Except (Nat × String) Nat)
      let take := min cnt (toks.size - 2)
      match ints? b toks 2 take with
      | some w => if tokIs b key "TILES" then tiles := some w else assigned := some w
      | none => throw (0, "index list")
    else if tokIs b key "PROOF" then
      inProof := true
    else throw (0, "unknown header key")
  if !inProof then throw (0, "no PROOF line")
  -- proof
  let mut steps : Array TStep := #[]
  while pos < n do
    let (toks, next, nonEmpty) := lineTokens b pos
    pos := next
    if toks.size == 0 then
      if nonEmpty then throw (steps.size + 1, "blank proof line")
      continue
    match parsePStep b toks with
    | .ok s => steps := steps.push s
    | .error e => throw (steps.size + 1, e)
  match L, rho, tiles, assigned with
  | some vL, some vRho, some vTiles, some vAssigned =>
    return ({ L := vL, rho := vRho, marks := marks.toList, grid := grid.toList,
              tiles := vTiles.toList, assigned := vAssigned.toList, steps := [] }, steps.toList)
  | _, _, _, _ => throw (0, "missing header key")


/-- Counts of cuts, pair cuts, splits, `E` leaves and `G` leaves. -/
def countP (steps : List TStep) : Nat × Nat × Nat × Nat × Nat :=
  steps.foldl (fun (c, p, s, e, g) st =>
    match st with
    | .cut _ _ _ _ _ (.pair _) => (c + 1, p + 1, s, e, g)
    | .cut .. => (c + 1, p, s, e, g)
    | .split .. => (c, p, s + 1, e, g)
    | .leaf .. => (c, p, s, e + 1, g)
    | .hleaf => (c, p, s, e, g + 1)) (0, 0, 0, 0, 0)

def processProj (m : Nat) (path : String) : IO Bool := do
  let t0 ← IO.monoMsNow
  let bytes ← IO.FS.readBinFile path
  match parseProjCert bytes with
  | .error (step, msg) =>
    IO.println s!"REJECT {path} step {step}: {msg} (parse)"
    return false
  | .ok (cert, steps) =>
    let total := steps.length
    let (cuts, pairs, splits, leaves, gleaves) := countP steps
    let t1 ← IO.monoMsNow
    if !(seedRuleOk cert.rho) then
      IO.println s!"REJECT {path} header: seed rule rho + 2^-22 <= 1/2"
      return false
    match SqLeaf27.projRun27 m cert steps with
    | .error (rem, msg) =>
      let t2 ← IO.monoMsNow
      if rem > total then IO.println s!"REJECT {path} header: {msg}"
      else IO.println s!"REJECT {path} step {total - rem}: {msg} [steps={total}] fast_ms={t2 - t1}"
      return false
    | .ok () =>
      let t2 ← IO.monoMsNow
      IO.println s!"ACCEPT PROJECTION {path} support={m} steps={total} cuts={cuts} pair={pairs} leaves={leaves} gleaves={gleaves} splits={splits} tiles={joinInt cert.tiles} parse_ms={t1 - t0} fast_ms={t2 - t1}"
      return true

def projMain (args : List String) : IO UInt32 := do
  match args with
  | [mask, file] =>
    match mask.toNat? with
    | none =>
      IO.println s!"the support must be a natural number: {mask}"
      return 2
    | some m =>
      let ok ← processProj m file
      (← IO.getStdout).flush
      return (if ok then 0 else 1)
  | _ =>
    IO.println "usage: sqproj SUPPORT file.cert   (SUPPORT: bit mask of the occupied marks)"
    return 2

end SqProj
