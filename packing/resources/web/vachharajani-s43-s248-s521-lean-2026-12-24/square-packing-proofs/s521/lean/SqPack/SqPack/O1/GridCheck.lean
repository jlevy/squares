import SqPack.T5.Opus.NativeCore3

/-!
# A compiled checker of a turn band, for any integer table on a rectangle

Programs only.  The checker of team 5's Opus seat (`NativeCore3`) walks boxes of centres and turns over the painted board of side 23.
Its geometry (charts, rails, moving panels, their generators) does not know the board, so it is used here unchanged.  New are the parts
that do: the densities come from two arrays (`Board`), with separate numbers for vertical and for horizontal lines, and the tile is kept
inside `[0, w] × [0, B]` at all four walls.

`GridSound` proves that an accepted box is paid by the table.
-/

namespace SqPack.O1.GridCheck

open SqPack.T5.Opus.Native3

/-- A table in the units of the checker, `1/2^28`: the rail pieces at `65536 (vertical) + 256 line + piece`, the cells at
`256 column + row`. -/
structure Board where
  w : Nat
  B : Nat
  rails : Array Nat
  cells : Array Nat

@[inline] def Board.dens (b : Board) (c r : Nat) : Nat := b.cells.getD (256 * c + r) 0

@[inline] def start (axis : Bool) (normal : Nat) : Nat := (cond axis 65536 0) + 256 * normal

/-! ## The checks -/

def linesG (t : Array Nat) (en : EndN) (cx cy : Nat) : List LineN → Nat → Nat → Nat × Nat
  | [], pos, neg => (pos, neg)
  | l :: rest, pos, neg =>
    let ctr := ctrOf l.axis cx cy
    let off := offOf l.axis l.normal cx cy
    let out := segGo t (start l.axis l.normal) (upFace en ctr off) (dnFace en ctr off) l.cnt l.s0
      ((l.s0 + 256) * 309237645312) pos neg
    linesG t en cx cy rest out.1 out.2

/-- The lines come in increasing order, inside the table; the far wall is not used. -/
def chainG (w B : Nat) : Nat → List LineN → Bool
  | _, [] => true
  | b, l :: rest => decide (b ≤ lineCode l) && decide (l.normal < 10 * (cond l.axis w B)) &&
      decide (l.s0 + l.cnt ≤ 10 * (cond l.axis B w)) && chainG w B (lineCode l + l.cnt) rest

def siteG (t : Array Nat) (c : Chart) (x0 x1 y0 y1 base : Nat) (lines : List LineN) (items : List Item) (i : Fin 4) : Bool :=
  let cx := sx x0 x1 i
  let cy := sy y0 y1 i
  let cp := sumPlus i items
  let cm := sumMinus i items
  funded base cp cm (linesG t c.low cx cy lines 0 0) && funded base cp cm (linesG t c.high cx cy lines 0 0)

/-- The arithmetic test of a box, on lines, base density and keys that somebody proposes. -/
def paidG (b : Board) (c : Chart) (x0 x1 y0 y1 base : Nat) (win keys : List (Nat × Nat)) (lines : List LineN)
    (items : List Item) : Bool :=
  decide (x0 < x1) && decide (y0 < y1) &&
    win.all (fun k => decide (base ≤ b.dens k.1 k.2)) &&
    decide keys.Nodup && keys.all (fun k => decide (k.1 < b.w) && decide (k.2 < b.B)) &&
    chainG b.w b.B 1 lines && lines.all (lineFit x0 x1 y0 y1) &&
    sites (siteG b.rails c x0 x1 y0 y1 base lines items) && items.all (cellOK c x0 x1 y0 y1)

/-! ## The generator (untrusted) -/

/-- A line of `NativeCore3.genLines`, cut to the table. -/
def trim (w B : Nat) (l : LineN) (rest : List LineN) : List LineN :=
  let top := 10 * (cond l.axis B w)
  if l.normal < 10 * (cond l.axis w B) ∧ l.s0 < top then ⟨l.axis, l.normal, l.s0, min l.cnt (top - l.s0)⟩ :: rest else rest

def leastG (b : Board) (acc : Nat) : List (Nat × Nat) → Nat
  | [] => acc
  | k :: rest => leastG b (min acc (b.dens k.1 k.2)) rest

/-- The cells within reach of the box, inside the table. -/
def windowG (b : Board) (c : Chart) (x0 x1 y0 y1 : Nat) : List (Nat × Nat) :=
  window ((x0 - c.r) / 163840) (min ((x1 + c.r) / 163840 + 1) b.w) ((y0 - c.r) / 163840) (min ((y1 + c.r) / 163840 + 1) b.B)

def ordinaryG (b : Board) (c : Chart) (x0 x1 y0 y1 : Nat) : Bool :=
  let win := windowG b c x0 x1 y0 y1
  let base := leastG b 268435456 win
  let keys := win.filter fun k => decide (base < b.dens k.1 k.2)
  paidG b c x0 x1 y0 y1 base win keys ((genLines c x0 x1 y0 y1).foldr (trim b.w b.B) [])
    (keys.map fun k => ⟨k, b.dens k.1 k.2 - base, gen c x0 x1 y0 y1 k.1 k.2⟩)

/-! ## The test of a box and the walk -/

/-- The tile cannot fit at one of the four walls / the arithmetic test of the part where it can. -/
def testG (b : Board) (c : Chart) (x0 x1 y0 y1 : Nat) : Bool :=
  (decide (x1 ≤ c.f) || decide (y1 ≤ c.f) || decide (b.w * 163840 ≤ x0 + c.f) || decide (b.B * 163840 ≤ y0 + c.f)) ||
  ordinaryG b c (max x0 c.f) (min x1 (b.w * 163840 - c.f)) (max y0 c.f) (min y1 (b.B * 163840 - c.f))

def solveG (b : Board) : Nat → CT → Nat → Nat → Nat → Nat → Bool
  | 0, _, _, _, _, _ => false
  | k + 1, .tip c, x0, x1, y0, y1 =>
    testG b c x0 x1 y0 y1 ||
      (solveG b k (.tip c) x0 ((x0 + x1) / 2) y0 ((y0 + y1) / 2) && solveG b k (.tip c) ((x0 + x1) / 2) x1 y0 ((y0 + y1) / 2) &&
        solveG b k (.tip c) x0 ((x0 + x1) / 2) ((y0 + y1) / 2) y1 && solveG b k (.tip c) ((x0 + x1) / 2) x1 ((y0 + y1) / 2) y1)
  | k + 1, .fork c l h, x0, x1, y0, y1 =>
    testG b c x0 x1 y0 y1 ||
      if decide ((x1 - x0) * 4 ≤ c.hi - c.lo) then solveG b k l x0 x1 y0 y1 && solveG b k h x0 x1 y0 y1
      else solveG b k (.fork c l h) x0 ((x0 + x1) / 2) y0 ((y0 + y1) / 2) &&
        solveG b k (.fork c l h) ((x0 + x1) / 2) x1 y0 ((y0 + y1) / 2) &&
        solveG b k (.fork c l h) x0 ((x0 + x1) / 2) ((y0 + y1) / 2) y1 &&
        solveG b k (.fork c l h) ((x0 + x1) / 2) x1 ((y0 + y1) / 2) y1

/-- A chart of `NativeCore3.mkChart` with the side `a` of its frame two units shorter: `mkChart` rounds both sides down, and then one chart
test can fail by a unit. -/
def chartG (lo hi : Nat) : Chart :=
  let c := mkChart lo hi
  ⟨lo, hi, c.low, c.high, c.a - 2, c.b, c.r, c.f⟩

/-- The binary tree of charts between two turns. -/
def treeG : Nat → Nat → Nat → CT
  | 0, lo, hi => .tip (chartG lo hi)
  | k + 1, lo, hi => .fork (chartG lo hi) (treeG k lo ((lo + hi) / 2)) (treeG k ((lo + hi) / 2) hi)

/-- The addresses of `count` columns of centres from the column `east` on, all heights. -/
def rowsG (b : Board) (depth left right east count : Nat) : Bool :=
  let ct := treeG depth left right
  (List.range' east count).all fun e => (List.range' 0 (10 * b.B)).all fun n =>
    solveG b 40 ct (e * 16384) ((e + 1) * 16384) (n * 16384) ((n + 1) * 16384)

end SqPack.O1.GridCheck
