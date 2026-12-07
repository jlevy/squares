/-
SqLeaf27 -- the leaf test of the projection trees of the s(27) lower bound (no Mathlib).

At a leaf `G` the walk of a projection tree has, for every tile, a box of positions and the range of
min(sin, cos) of the side angle (`Box`, units of the board, exact rationals).  `leafTest` is the
rational corner test of `s27_opposite.py` (`find_corner`, `check_corner`): for each of the four
corners of the board it takes the square nearest to the corner (the "middle" square, about
(B-1.43, B-1.43) from the corner) and two rows of four squares along the two walls, and tests the
inequalities on the boxes that the geometry of `S27Endpoint.lean` needs.  The roles are selected
here, by the nearest centre; nothing about the selection has to be proved, only the inequalities.

The soundness of the test (`leafTest bs = true` gives `5 + sqrt 2 / 2 <= s` for every family of
squares in the boxes that lies in a container of side `s`) is proved in `lean27/Sq27/Leaf*.lean`.
-/

namespace SqLeaf27

/-- The pose box of one tile: `x`, `y` of the centre, and the range of `min |sin|, |cos|` of the
side angle. -/
structure Box where
  xl : Rat
  xu : Rat
  yl : Rat
  yu : Rat
  tl : Rat
  tu : Rat

instance : Inhabited Box := ⟨⟨0, 0, 0, 0, 0, 0⟩⟩

/-- An interval of rationals. -/
structure Iv where
  lo : Rat
  hi : Rat

def qmin (a b : Rat) : Rat := if a ≤ b then a else b
def qmax (a b : Rat) : Rat := if a ≤ b then b else a

def Iv.pt (q : Rat) : Iv := ⟨q, q⟩
def Iv.add (a b : Iv) : Iv := ⟨a.lo + b.lo, a.hi + b.hi⟩
def Iv.sub (a b : Iv) : Iv := ⟨a.lo - b.hi, a.hi - b.lo⟩
def Iv.mul (a b : Iv) : Iv :=
  ⟨qmin (qmin (a.lo * b.lo) (a.lo * b.hi)) (qmin (a.hi * b.lo) (a.hi * b.hi)),
   qmax (qmax (a.lo * b.lo) (a.lo * b.hi)) (qmax (a.hi * b.lo) (a.hi * b.hi))⟩
/-- `max |z|` over the interval. -/
def Iv.absMax (a : Iv) : Rat := qmax (-a.lo) a.hi

/-- The board side of the rack, `71339/12500 = 5.70712`. -/
def B : Rat := 71339 / 12500

/-- The heights of the chords that are tried, `1/4`, `8/25`, `7/20` and `j/1000` for
`251 <= j <= 349`. -/
def heights : List Rat :=
  [1/4, 8/25, 7/20] ++ (List.range 99).map fun j => ((251 + j : Nat) : Rat) / 1000

/-- What the test needs of one other tile `i` of a row, relative to the anchor: the bounds of its
offsets `tx`, `ty` in the frame of the anchor, and bounds `rs`, `rc` of the sine and the cosine of
its angle relative to the anchor. -/
structure Cons where
  i : Nat
  tx : Iv
  ty : Iv
  rs : Rat
  rc : Rat

/-- `dx`, `dy` are the offsets of tile `i` from the anchor, `tmax` bounds its tilt, `smax` the tilt
of the anchor, `sine` the interval of the sine of the anchor, `c` that of its cosine. -/
def consOf (c sine : Iv) (smax : Rat) (i : Nat) (dx dy : Iv) (tmax : Rat) : Cons :=
  { i := i
    tx := (c.mul dx).add (sine.mul dy)
    ty := (c.mul dy).sub (sine.mul dx)
    rs := smax + tmax
    rc := c.lo * (1 - tmax * tmax) - smax * tmax }

/-- The chord at height `h` passes for the tile `k` of the row. -/
def kOk (h : Rat) (k : Cons) : Bool :=
  let off := k.ty.sub (Iv.pt h)
  let m := k.tx.add (off.mul ⟨-(k.rs / k.rc), k.rs / k.rc⟩)
  decide ((99:Rat)/100 ≤ k.rc) && decide (0 < k.rc) &&
  decide (off.absMax / k.rc + k.rs / 2 < 1/2) &&
  decide (-(1/4) ≤ m.lo + (k.i : Rat)) && decide (m.hi + (k.i : Rat) ≤ 1/4)

/-- The chord at height `h` passes for every tile of the row. -/
def heightOk (smax : Rat) (cs : List Cons) (h : Rat) : Bool :=
  decide (smax ≤ 12/25 * (59/100) * (1/2 - h)) && cs.all (kOk h)

/-- Some tried height works. -/
def heightSearch (smax : Rat) (cs : List Cons) : Bool := heights.any (heightOk smax cs)

/-- One row.  `U`, `V` are the coordinates of its tiles in the frame of the row (`U` along the row
from the far wall, `V` from the wall that the row lies along), as intervals; the first entry is the
anchor, the tile of the row nearest the middle; the entries are `(U, V, tmax)`. -/
structure Corner where
  U : Iv
  V : Iv
  tmax : Rat

/-- The test of one row: the chord conditions at some height, for the whole sine interval of the
anchor or separately for `s <= 0` and `s >= 0`.  `a` is the anchor, `o1`, `o2`, `o3` the other
tiles of the row in order. -/
def rowChordsOk (a o1 o2 o3 : Corner) : Bool :=
  let smax := a.tmax
  let c : Iv := ⟨1 - smax * smax, 1⟩
  let cs (sine : Iv) : List Cons :=
    [consOf c sine smax 1 (o1.U.sub a.U) (o1.V.sub a.V) o1.tmax,
     consOf c sine smax 2 (o2.U.sub a.U) (o2.V.sub a.V) o2.tmax,
     consOf c sine smax 3 (o3.U.sub a.U) (o3.V.sub a.V) o3.tmax]
  heightSearch smax (cs ⟨-smax, smax⟩) ||
  (heightSearch smax (cs ⟨-smax, 0⟩) && heightSearch smax (cs ⟨0, smax⟩))

/-- The tip of the anchor lies within `.61` of the middle square, in both directions.  `along`,
`across` are the coordinates of the middle square along the row and across it, measured from the
corner. -/
def tipOk (a : Corner) (along across : Iv) : Bool :=
  let smax := a.tmax
  let c : Iv := ⟨1 - smax * smax, 1⟩
  let s : Iv := ⟨-smax, smax⟩
  let half := Iv.pt (1/2)
  let tipx := a.U.add (half.mul (c.sub s))
  let tipy := a.V.add (half.mul (c.add s))
  let r1 := (Iv.pt B).sub tipx |>.sub along
  let r2 := across.sub tipy
  decide (smax ≤ 7/100) &&
  decide (0 ≤ r1.lo) && decide (r1.hi ≤ 61/100) && decide (0 ≤ r2.lo) && decide (r2.hi ≤ 61/100)

/-- The coordinates of tile `i` in the frame of a row; `swap` for the row along the east wall. -/
def Box.corner (b : Box) (swap : Bool) : Corner :=
  let X : Iv := ⟨b.xl, b.xu⟩
  let Y : Iv := ⟨b.yl, b.yu⟩
  if swap then ⟨Y, (Iv.pt B).sub X, b.tu⟩ else ⟨X, (Iv.pt B).sub Y, b.tu⟩

/-- A row of four squares: the anchor is `a0`. -/
structure Row4 where
  a0 : Nat
  a1 : Nat
  a2 : Nat
  a3 : Nat

def Row4.list (r : Row4) : List Nat := [r.a0, r.a1, r.a2, r.a3]

/-- The corner test in the northeast frame: the middle square `mid` and the row along the north
wall (`rowN`, from the west) and the row along the east wall (`rowE`, from the south). -/
def cornerOk (bs : Array Box) (mid : Nat) (rowN rowE : Row4) : Bool :=
  let m := bs.getD mid default
  let mx : Iv := (Iv.pt B).sub ⟨m.xl, m.xu⟩
  let my : Iv := (Iv.pt B).sub ⟨m.yl, m.yu⟩
  let cn (i : Nat) : Corner := (bs.getD i default).corner false
  let ce (i : Nat) : Corner := (bs.getD i default).corner true
  (mid :: rowN.list ++ rowE.list).Nodup &&
  (mid :: rowN.list ++ rowE.list).all (fun i => decide (i < bs.size)) &&
  decide ((59:Rat)/100 ≤ m.tl) &&
  tipOk (cn rowN.a0) mx my && rowChordsOk (cn rowN.a0) (cn rowN.a1) (cn rowN.a2) (cn rowN.a3) &&
  tipOk (ce rowE.a0) my mx && rowChordsOk (ce rowE.a0) (ce rowE.a1) (ce rowE.a2) (ce rowE.a3)

/-- The reflection of a box in the lines `x = B / 2` (`fx`) and `y = B / 2` (`fy`). -/
def Box.flip (fx fy : Bool) (b : Box) : Box :=
  { xl := if fx then B - b.xu else b.xl, xu := if fx then B - b.xl else b.xu,
    yl := if fy then B - b.yu else b.yl, yu := if fy then B - b.yl else b.yu,
    tl := b.tl, tu := b.tu }

/-- The index of the box whose centre is nearest to `(px, py)`; the first one on a tie. -/
def nearest (bs : Array Box) (px py : Rat) : Nat :=
  let d (i : Nat) : Rat :=
    let b := bs.getD i default
    ((b.xl + b.xu) / 2 - px) * ((b.xl + b.xu) / 2 - px) +
      ((b.yl + b.yu) / 2 - py) * ((b.yl + b.yu) / 2 - py)
  (List.range bs.size).foldl (fun best i => if d i < d best then i else best) 0

/-- The test for one corner, given as the reflections that map it to the northeast. -/
def flipOk (fx fy : Bool) (bs : Array Box) : Bool :=
  let m := bs.map (Box.flip fx fy)
  let mid := nearest m (B - 143/100) (B - 143/100)
  let rowN : Row4 := ⟨nearest m (7/2) (B - 1/2), nearest m (5/2) (B - 1/2),
                      nearest m (3/2) (B - 1/2), nearest m (1/2) (B - 1/2)⟩
  let rowE : Row4 := ⟨nearest m (B - 1/2) (7/2), nearest m (B - 1/2) (5/2),
                      nearest m (B - 1/2) (3/2), nearest m (B - 1/2) (1/2)⟩
  cornerOk m mid rowN rowE

/-- **The leaf test**: some corner of the board passes. -/
def leafTest (bs : Array Box) : Bool :=
  flipOk false false bs || flipOk true true bs || flipOk true false bs || flipOk false true bs

end SqLeaf27
