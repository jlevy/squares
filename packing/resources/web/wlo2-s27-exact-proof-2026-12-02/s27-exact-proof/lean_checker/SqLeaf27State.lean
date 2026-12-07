/-
SqLeaf27State -- the leaf test of the projection trees on the state of a node (no Mathlib).

`leafOk27 ctx st` computes, for every tile, the box of the poses that are still live in the state
(`boxOfRow`: the bounds of the vertices of the polygons of all non-empty bins, and the range of
min(sin, cos) over the cones of these bins, in units of 1/100000, rounded outwards) and applies
`SqLeaf27.leafTest` to the boxes.  This is the computation that the patched `e1check` does for the
leaf `G` (`s27_opposite.patch`), written on the plain state of the tree walk of upstream.
-/
import SqCheck.Ref
import SqLeaf27

namespace SqLeaf27

open SqCheck

def K5 : Int := 100000

/-- Integer division rounding down (for a positive divisor). -/
def flo (n d : Int) : Int := n / d

/-- Integer division rounding up (for a positive divisor). -/
def cei (n d : Int) : Int := -((-n) / d)

def lmin (f : SqCheck.Pt → Int) (vs : List SqCheck.Pt) : Int :=
  vs.foldl (fun m p => min m (f p)) 1000000000

def lmax (f : SqCheck.Pt → Int) (vs : List SqCheck.Pt) : Int :=
  vs.foldl (fun m p => max m (f p)) (-1000000000)

/-- All vertices of the polygons of the bins `0, ..., K - 1` of one tile. -/
def rowVertices (K : Nat) (row : Array Poly) : List SqCheck.Pt :=
  (List.range K).flatMap fun a => row.getD a []

/-- The bins of a tile whose polygon is not empty. -/
def liveBins (K : Nat) (row : Array Poly) : List Nat :=
  (List.range K).filter fun a => !(row.getD a []).isEmpty

/-- A lower bound (in units of 1/100000) of min(sin, cos) on the cone of bin `a`: the sine at its
start and the cosine at its end. -/
def tiltLo (geo : Geo) (a : Nat) : Int :=
  min (flo (K5 * (geo.U.getD a (1, 0)).2) (geo.R.getD a 1))
      (flo (K5 * (geo.U.getD (a + 1) (1, 0)).1) (geo.R.getD (a + 1) 1))

/-- An upper bound of min(sin, cos) on the cone of bin `a`: the sine at its end and the cosine at its
start. -/
def tiltHi (geo : Geo) (a : Nat) : Int :=
  min (cei (K5 * (geo.U.getD (a + 1) (1, 0)).2) (geo.R.getD (a + 1) 1))
      (cei (K5 * (geo.U.getD a (1, 0)).1) (geo.R.getD a 1))

/-- The box of one tile: `none` if a vertex or a bin has a non-positive denominator, or the tile has
no vertex. -/
def boxOfRow (geo : Geo) (row : Array Poly) : Option Box :=
  let vs := rowVertices geo.K row
  let live := liveBins geo.K row
  if vs.isEmpty || !(vs.all fun p => decide (0 < p.d)) ||
      !(live.all fun a => decide (0 < geo.R.getD a 1) && decide (0 < geo.R.getD (a + 1) 1)) then none
  else some
    { xl := ((lmin (fun p => flo (K5 * p.x) p.d) vs : Int) : Rat) / (K5 : Rat)
      xu := ((lmax (fun p => cei (K5 * p.x) p.d) vs : Int) : Rat) / (K5 : Rat)
      yl := ((lmin (fun p => flo (K5 * p.y) p.d) vs : Int) : Rat) / (K5 : Rat)
      yu := ((lmax (fun p => cei (K5 * p.y) p.d) vs : Int) : Rat) / (K5 : Rat)
      tl := ((lmin' geo live : Int) : Rat) / (K5 : Rat)
      tu := ((lmax' geo live : Int) : Rat) / (K5 : Rat) }
where
  lmin' (geo : Geo) (live : List Nat) : Int := live.foldl (fun m a => min m (tiltLo geo a)) 1000000000
  lmax' (geo : Geo) (live : List Nat) : Int := live.foldl (fun m a => max m (tiltHi geo a)) (-1000000000)

/-- The boxes of the tiles `0, ..., n - 1` of a state. -/
def boxesOf (geo : Geo) (n : Nat) (st : State) : Array Box :=
  (Array.range n).map fun i => (boxOfRow geo (st.getD i #[])).getD default

def boxesOk (geo : Geo) (n : Nat) (st : State) : Bool :=
  (List.range n).all fun i => (boxOfRow geo (st.getD i #[])).isSome

/-- **The leaf test of a projection tree on the state of the node.** -/
def leafOk27 (ctx : Ctx) (st : State) : Bool :=
  boxesOk ctx.geo ctx.tiles.size st && leafTest (boxesOf ctx.geo ctx.tiles.size st)

end SqLeaf27
