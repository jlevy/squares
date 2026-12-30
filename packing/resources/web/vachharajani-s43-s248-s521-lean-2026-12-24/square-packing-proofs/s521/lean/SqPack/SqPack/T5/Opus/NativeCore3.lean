import SqPack.Draft.R50Board

/-!
Team 5, Opus seat, round 4 (third checker: ticks of 1/163840).  THE COMPILED CHECKER OF A TURN BAND OF THE PAINTED SIDE-23 BOARD (k^2 - 7 family).
This file holds programs only (no Mathlib import, so it compiles to native code by itself); `NativeSound3.lean` proves
that an accepted box is `Atlas51.Paid`.

No certificate is read.  `solve` walks boxes of centres and turn intervals; at a box `test` MAKES the leaf data (lines,
base density, moving panels of every richer pixel: `genLines`, `gen`, untrusted) and then CHECKS them in natural numbers
(`chain`, `lineFit`, `cellOK`, `siteTotal`, trusted through `NativeSound3`).  A failed test splits the box in four, or the
turn interval in two.

Units: centres and radii in ticks of 1/163840, panels in 1/41943040 (256 a tick), turns in 1/1048576, densities and rail
weights in 1/2^28, the moving faces of a rail in 1/1048576 of a tenth with bias 256 (`Fast51.End`).
-/

namespace SqPack.T5.Opus.Native3

/-! ## Data -/

/-- One end of a chart: the eight calibrated face constants of `Fast51.End` (den 1048576, bias 256). -/
structure EndN where
  w0 : Nat
  w1 : Nat
  e0 : Nat
  e1 : Nat
  p0 : Nat
  p1 : Nat
  q0 : Nat
  q1 : Nat

/-- A turn interval with its constants: both ends, the inner frame `a, b`, the outer radius `r`, the fit radius `f`. -/
structure Chart where
  lo : Nat
  hi : Nat
  low : EndN
  high : EndN
  a : Nat
  b : Nat
  r : Nat
  f : Nat

inductive CT where
  | tip (c : Chart)
  | fork (c : Chart) (l h : CT)

def CT.root : CT → Chart
  | .tip c => c
  | .fork c _ _ => c

/-- A line with a run of consecutive segments. -/
structure LineN where
  axis : Bool
  normal : Nat
  s0 : Nat
  cnt : Nat

/-- One corner's part of a panel: the ends of its lower and of its upper edge. -/
structure Side where
  l0 : Nat
  r0 : Nat
  l1 : Nat
  r1 : Nat

structure Pan where
  low : Nat
  high : Nat
  s0 : Side
  s1 : Side
  s2 : Side
  s3 : Side

/-- The panels of one pixel, with the four starting heights. -/
structure Cell where
  z0 : Nat
  z1 : Nat
  z2 : Nat
  z3 : Nat
  pans : List Pan

/-- A richer pixel: its address, its surplus over the base density, its panels. -/
structure Item where
  key : Nat × Nat
  ex : Nat
  z : Cell

@[inline] def Pan.side (p : Pan) : Fin 4 → Side
  | 0 => p.s0
  | 1 => p.s1
  | 2 => p.s2
  | 3 => p.s3

@[inline] def Cell.start (z : Cell) : Fin 4 → Nat
  | 0 => z.z0
  | 1 => z.z1
  | 2 => z.z2
  | 3 => z.z3

/-- The corners of a box of centres: west-south, east-south, west-north, east-north. -/
@[inline] def sx (x0 x1 : Nat) : Fin 4 → Nat
  | 0 => x0
  | 1 => x1
  | 2 => x0
  | 3 => x1

@[inline] def sy (y0 y1 : Nat) : Fin 4 → Nat
  | 0 => y0
  | 1 => y0
  | 2 => y1
  | 3 => y1

/-! ## The board in ticks -/

@[inline] def col (n : Nat) : Nat := if 10 ≤ n ∧ n ≤ 12 then 11 else n

@[inline] def rowOf (n ph : Nat) : Nat := if (n = 10 ∧ 1 ≤ ph) ∨ n = 11 ∨ n = 12 then 110 + ph else 10 * n + ph

def rateN (n s : Nat) : Nat := Board49.rail 23 (rowOf (n / 10) (n % 10)) (10 * col (s / 10) + s % 10)

def weightN (n s : Nat) : Nat := 268435456 * (10 * rateN n s) / Board49.unit

/-- The rail weights of the board, 230 segments a line. -/
def table : Array Nat := Array.ofFn (n := 52900) fun k => weightN (k.val / 230) (k.val % 230)

def dens (c r : Nat) : Nat := 268435456 * (100 * Board49.pixel 23 (col r) (col c)) / Board49.unit

/-! ## The checks -/

/-- The bills of the segments of one line at one corner and one end: what is paid and what is owed. -/
def segGo (t : Array Nat) (row up dn : Nat) : Nat → Nat → Nat → Nat → Nat → Nat × Nat
  | 0, _, _, pos, neg => (pos, neg)
  | k + 1, s, edge, pos, neg =>
    let w := t.getD (row + s) 0
    let hi := min (edge + 309237645312) up
    let lo := max edge dn
    if lo ≤ hi then segGo t row up dn k (s + 1) (edge + 309237645312) (pos + w * (hi - lo)) neg
    else segGo t row up dn k (s + 1) (edge + 309237645312) pos (neg + w * (lo - hi))

@[inline] def lin (ctr off l r : Nat) : Nat := 18 * 1048576 * ctr + (18 * 16384 - off) * l + off * r

@[inline] def upFace (en : EndN) (ctr off : Nat) : Nat := min (lin ctr off en.w0 en.e0) (lin ctr off en.w1 en.e1)

@[inline] def dnFace (en : EndN) (ctr off : Nat) : Nat := max (lin ctr off en.p0 en.q0) (lin ctr off en.p1 en.q1)

@[inline] def ctrOf (axis : Bool) (cx cy : Nat) : Nat := if axis then cy else cx

@[inline] def offOf (axis : Bool) (normal cx cy : Nat) : Nat :=
  if axis then cx + 9 * 16384 - normal * 16384 else normal * 16384 + 9 * 16384 - cy

def linesGo (t : Array Nat) (en : EndN) (cx cy : Nat) : List LineN → Nat → Nat → Nat × Nat
  | [], pos, neg => (pos, neg)
  | l :: rest, pos, neg =>
    let ctr := ctrOf l.axis cx cy
    let off := offOf l.axis l.normal cx cy
    let out := segGo t (230 * l.normal) (upFace en ctr off) (dnFace en ctr off) l.cnt l.s0 ((l.s0 + 256) * 309237645312) pos neg
    linesGo t en cx cy rest out.1 out.2

@[inline] def lineCode (l : LineN) : Nat := (cond l.axis 65536 0) + 256 * l.normal + l.s0

/-- The lines come in increasing order, inside the board. -/
def chain : Nat → List LineN → Bool
  | _, [] => true
  | b, l :: rest => decide (b ≤ lineCode l) && decide (l.normal < 230) && decide (l.s0 + l.cnt ≤ 230) &&
      chain (lineCode l + l.cnt) rest

def lineFit (x0 x1 y0 y1 : Nat) (l : LineN) : Bool :=
  if l.axis then decide (l.normal * 16384 ≤ x0 + 9 * 16384) && decide (x0 + 9 * 16384 ≤ l.normal * 16384 + 18 * 16384) &&
      decide (l.normal * 16384 ≤ x1 + 9 * 16384) && decide (x1 + 9 * 16384 ≤ l.normal * 16384 + 18 * 16384)
  else decide (y0 ≤ l.normal * 16384 + 9 * 16384) && decide (l.normal * 16384 + 9 * 16384 ≤ y0 + 18 * 16384) &&
      decide (y1 ≤ l.normal * 16384 + 9 * 16384) && decide (l.normal * 16384 + 9 * 16384 ≤ y1 + 18 * 16384)

/-- A point of a panel lies in the closed pixel and in the inner square of the corner. -/
@[inline] def ptOK (a b q w0 w1 h0 h1 u v w x y : Nat) : Bool :=
  decide (w0 ≤ x) && decide (x ≤ w1) && decide (h0 ≤ y) && decide (y ≤ h1) &&
    (let s := a * x + b * y
     decide (s ≤ q + u) && decide (u ≤ q + s)) &&
    (let m := a * y
     let k := b * x
     decide (m + w ≤ q + v + k) && decide (v + k ≤ q + m + w))

def siteOK (a b q w0 w1 h0 h1 u v w st : Nat) (i : Fin 4) : List Pan → Bool
  | [] => true
  | p :: rest =>
    (let s := p.side i
     ptOK a b q w0 w1 h0 h1 u v w s.l0 (st + p.low) && ptOK a b q w0 w1 h0 h1 u v w s.r0 (st + p.low) &&
       ptOK a b q w0 w1 h0 h1 u v w s.l1 (st + p.high) && ptOK a b q w0 w1 h0 h1 u v w s.r1 (st + p.high)) &&
      siteOK a b q w0 w1 h0 h1 u v w st i rest

def orderOK : List Pan → Bool
  | [] => true
  | p :: rest => decide (p.low < p.high) && rest.all (fun q => decide (p.high ≤ q.low)) && orderOK rest

@[inline] def sites (f : Fin 4 → Bool) : Bool := f 0 && f 1 && f 2 && f 3

def cellOK (c : Chart) (x0 x1 y0 y1 : Nat) (it : Item) : Bool :=
  orderOK it.z.pans && sites fun i =>
    let cx := sx x0 x1 i * 256
    let cy := sy y0 y1 i * 256
    siteOK c.a c.b (c.a * c.a + c.b * c.b) (it.key.1 * 41943040) ((it.key.1 + 1) * 41943040) (it.key.2 * 41943040)
      ((it.key.2 + 1) * 41943040) (c.a * cx + c.b * cy) (c.a * cy) (c.b * cx) (it.z.start i) i it.z.pans

def plus (i : Fin 4) : List Pan → Nat
  | [] => 0
  | p :: rest => (p.high - p.low) * ((p.side i).r0 + (p.side i).r1) + plus i rest

def minus (i : Fin 4) : List Pan → Nat
  | [] => 0
  | p :: rest => (p.high - p.low) * ((p.side i).l0 + (p.side i).l1) + minus i rest

def sumPlus (i : Fin 4) : List Item → Nat
  | [] => 0
  | it :: rest => it.ex * plus i it.z.pans + sumPlus i rest

def sumMinus (i : Fin 4) : List Item → Nat
  | [] => 0
  | it :: rest => it.ex * minus i it.z.pans + sumMinus i rest

/-- One corner at one end of the chart: base density + pixels + rails reach one (common denominator divided out). -/
@[inline] def funded (base cp cm : Nat) (bill : Nat × Nat) : Bool :=
  decide (8500259669165361384652800 + cm * 9 + bill.2 * 10240 ≤ base * 31665934879948800 + cp * 9 + bill.1 * 10240)

def siteTotal (t : Array Nat) (c : Chart) (x0 x1 y0 y1 base : Nat) (lines : List LineN) (items : List Item) (i : Fin 4) : Bool :=
  let cx := sx x0 x1 i
  let cy := sy y0 y1 i
  let cp := sumPlus i items
  let cm := sumMinus i items
  funded base cp cm (linesGo t c.low cx cy lines 0 0) && funded base cp cm (linesGo t c.high cx cy lines 0 0)

/-! ## The generator (untrusted) -/

@[inline] def cdiv (a b : Nat) : Nat := (a + b - 1) / b

/-- The two faces of a line in the middle of the box pick its run of segments. -/
def genLine (c : Chart) (axis : Bool) (mx my normal : Nat) (rest : List LineN) : List LineN :=
  let ctr := ctrOf axis mx my
  let off := offOf axis normal mx my
  let up := (upFace c.low ctr off + upFace c.high ctr off) / 2
  let dn := (dnFace c.low ctr off + dnFace c.high ctr off) / 2
  if up ≤ dn then rest
  else
    let s0 := dn / 309237645312 - 256
    let s1 := up / 309237645312 - 256
    ⟨axis, normal, s0, s1 + 1 - s0⟩ :: rest

def genAxis (c : Chart) (axis : Bool) (mx my low : Nat) : Nat → List LineN → List LineN
  | 0, rest => rest
  | k + 1, rest => genAxis c axis mx my low k (genLine c axis mx my (low + k) rest)

def genLines (c : Chart) (x0 x1 y0 y1 : Nat) : List LineN :=
  let mx := (x0 + x1) / 2
  let my := (y0 + y1) / 2
  let vl := (mx - c.r) / 16384 + 1
  let vh := (mx + c.r) / 16384
  let hl := (my - c.r) / 16384 + 1
  let hh := (my + c.r) / 16384
  genAxis c false mx my hl (hh + 1 - hl) (genAxis c true mx my vl (vh + 1 - vl) [])

/-- The inner square of one corner: its four edges `a x + b y = k1, k2`, `a y - b x = +-`, and its range over the pixel. -/
structure Sq where
  k1 : Nat
  k2 : Nat
  m1 : Nat
  m2 : Nat
  cy : Nat
  bot : Nat
  top : Nat
  hits : List Nat

def genSq (a b q w0 w1 h0 h1 cx cy : Nat) : Sq :=
  let s := a * cx + b * cy
  let k1 := s - q
  let k2 := s + q
  let m1 := a * cy + q      -- upper left edge: a y - b x = a cy - b cx + q
  let m2 := b * cx + q      -- lower right edge: b x - a y = b cx - a cy + q
  let lowAt (x : Nat) : Nat :=   -- lowest point of the square on the abscissa x
    if x + a ≤ cx + b then cdiv (k1 - a * x) b else cdiv (a * cy + b * x - m2) a
  let topAt (x : Nat) : Nat :=
    if x + b ≤ cx + a then (m1 + b * x - b * cx) / a else (k2 - a * x) / b
  let inside (x : Nat) : Bool := decide (cx < x + a + b) && decide (x < cx + a + b)
  let vb := cx + b - a
  let vt := cx + a - b
  let off := decide (w1 + a + b ≤ cx) || decide (cx + a + b ≤ w0)
  let bot := if vb < w0 then lowAt w0 else if w1 < vb then lowAt w1 else cy - a - b
  let top := if vt < w0 then topAt w0 else if w1 < vt then topAt w1 else cy + a + b
  let hits := (cy + b - a) :: (cy + a - b) :: (if inside w0 then [lowAt w0, topAt w0] else [])
  let hits := if inside w1 then lowAt w1 :: topAt w1 :: hits else hits
  if off then ⟨k1, k2, m1, m2, cy, 1, 0, []⟩ else ⟨k1, k2, m1, m2, cy, max bot h0, min top h1, hits⟩

@[inline] def leftAt (a b w0 : Nat) (s : Sq) (bcx y : Nat) : Nat :=
  max w0 (max (cdiv (s.k1 - b * y) a) (cdiv (a * y + bcx - s.m1) b))

@[inline] def rightAt (a b w1 : Nat) (s : Sq) (acy y : Nat) : Nat :=
  min w1 (min ((s.k2 - b * y) / a) ((a * y + s.m2 - acy) / b))

/-- Insertion into an increasing list; a value within `g` of a listed one is dropped. -/
def ins (g h : Nat) : List Nat → List Nat
  | [] => []
  | x :: rest => if h + g ≤ x then h :: x :: rest else if h < x + g then x :: rest else x :: ins g h rest

def insAll (g start height : Nat) : List Nat → List Nat → List Nat
  | [], acc => acc
  | y :: rest, acc => insAll g start height rest (if start < y && y < start + height then ins g (y - start) acc else acc)

structure RowR where
  h : Nat
  l0 : Nat
  r0 : Nat
  l1 : Nat
  r1 : Nat
  l2 : Nat
  r2 : Nat
  l3 : Nat
  r3 : Nat

def mkPans : RowR → List RowR → List Pan
  | _, [] => []
  | p, q :: rest => ⟨p.h, q.h, ⟨p.l0, p.r0, q.l0, q.r0⟩, ⟨p.l1, p.r1, q.l1, q.r1⟩, ⟨p.l2, p.r2, q.l2, q.r2⟩,
      ⟨p.l3, p.r3, q.l3, q.r3⟩⟩ :: mkPans q rest

def gen (c : Chart) (x0 x1 y0 y1 cc rr : Nat) : Cell :=
  let a := c.a
  let b := c.b
  let q := a * a + b * b
  let w0 := cc * 41943040
  let w1 := (cc + 1) * 41943040
  let h0 := rr * 41943040
  let h1 := (rr + 1) * 41943040
  let xa := x0 * 256
  let xb := x1 * 256
  let ya := y0 * 256
  let yb := y1 * 256
  let s0 := genSq a b q w0 w1 h0 h1 xa ya
  let s1 := genSq a b q w0 w1 h0 h1 xb ya
  let s2 := genSq a b q w0 w1 h0 h1 xa yb
  let s3 := genSq a b q w0 w1 h0 h1 xb yb
  let height := min (min (s0.top - s0.bot) (s1.top - s1.bot)) (min (s2.top - s2.bot) (s3.top - s3.bot))
  if height < 256 then ⟨0, 0, 0, 0, []⟩
  else
    let aya := a * ya
    let ayb := a * yb
    let bxa := b * xa
    let bxb := b * xb
    let wb := rightAt a b w1 s0 aya s0.bot - leftAt a b w0 s0 bxa s0.bot
    let wt := rightAt a b w1 s0 aya s0.top - leftAt a b w0 s0 bxa s0.top
    let up := decide (wb < wt)
    let z0 := if up then s0.top - height else s0.bot
    let z1 := if up then s1.top - height else s1.bot
    let z2 := if up then s2.top - height else s2.bot
    let z3 := if up then s3.top - height else s3.bot
    let g := max 4 ((yb - ya) / 8)
    let cuts := insAll g z0 height s0.hits (insAll g z1 height s1.hits (insAll g z2 height s2.hits (insAll g z3 height s3.hits
      [0, height])))
    let rows := cuts.map fun h => (⟨h, leftAt a b w0 s0 bxa (z0 + h), rightAt a b w1 s0 aya (z0 + h),
      leftAt a b w0 s1 bxb (z1 + h), rightAt a b w1 s1 aya (z1 + h),
      leftAt a b w0 s2 bxa (z2 + h), rightAt a b w1 s2 ayb (z2 + h),
      leftAt a b w0 s3 bxb (z3 + h), rightAt a b w1 s3 ayb (z3 + h)⟩ : RowR)
    if rows.all (fun r => decide (r.l0 ≤ r.r0) && decide (r.l1 ≤ r.r1) && decide (r.l2 ≤ r.r2) && decide (r.l3 ≤ r.r3)) then
      match rows with
      | [] => ⟨0, 0, 0, 0, []⟩
      | first :: rest => ⟨z0, z1, z2, z3, mkPans first rest⟩
    else ⟨0, 0, 0, 0, []⟩

/-! ## The test of a box and the walk -/

def window (left right bottom top : Nat) : List (Nat × Nat) :=
  (List.range' left (right - left)).flatMap fun k => (List.range' bottom (top - bottom)).map fun n => (k, n)

def least (acc : Nat) : List (Nat × Nat) → Nat
  | [] => acc
  | k :: rest => least (min acc (dens k.1 k.2)) rest

def mkItem (c : Chart) (x0 x1 y0 y1 base : Nat) (k : Nat × Nat) : Item :=
  ⟨k, dens k.1 k.2 - base, gen c x0 x1 y0 y1 k.1 k.2⟩

/-- The arithmetic test of a box, on lines, base density and keys that somebody proposes. -/
def paidBy (t : Array Nat) (c : Chart) (x0 x1 y0 y1 base : Nat) (win keys : List (Nat × Nat)) (lines : List LineN)
    (items : List Item) : Bool :=
  decide (x0 < x1) && decide (y0 < y1) &&
    win.all (fun k => decide (k.1 < 23) && decide (k.2 < 23) && decide (base ≤ dens k.1 k.2)) &&
    decide keys.Nodup && keys.all (fun k => decide (k.1 < 23) && decide (k.2 < 23)) &&
    chain 1 lines && lines.all (lineFit x0 x1 y0 y1) &&
    sites (siteTotal t c x0 x1 y0 y1 base lines items) && items.all (cellOK c x0 x1 y0 y1)

def ordinary (t : Array Nat) (c : Chart) (x0 x1 y0 y1 : Nat) : Bool :=
  let win := window ((x0 - c.r) / 163840) ((x1 + c.r) / 163840 + 1) ((y0 - c.r) / 163840) ((y1 + c.r) / 163840 + 1)
  let base := least 268435456 win
  let keys := win.filter fun k => decide (base < dens k.1 k.2)
  paidBy t c x0 x1 y0 y1 base win keys (genLines c x0 x1 y0 y1) (keys.map (mkItem c x0 x1 y0 y1 base))

/-- The tile cannot fit in the board / its reach stays within a twentieth of the core / the arithmetic test. -/
def test (t : Array Nat) (c : Chart) (x0 x1 y0 y1 : Nat) : Bool :=
  (decide (x1 ≤ c.f) || decide (y1 ≤ c.f)) ||
  (decide (x0 < x1) && decide (y0 < y1) && decide (32604160 + 20 * c.r ≤ 20 * x0) && decide (32604160 + 20 * c.r ≤ 20 * y0) &&
    decide (x1 + c.r < 2129920) && decide (y1 + c.r < 2129920)) ||
  ordinary t c (max x0 c.f) x1 (max y0 c.f) y1

/-- Split the turn interval first (`true`) or the box (`false`)?  Untrusted; near the core's corner turns are split early. -/
@[inline] def turnFirst (c : Chart) (x0 x1 y0 : Nat) : Bool :=
  decide ((x1 - x0) * (if 1638400 ≤ x0 ∧ 1638400 ≤ y0 then 1 else 4) ≤ c.hi - c.lo)

def solve (t : Array Nat) : Nat → CT → Nat → Nat → Nat → Nat → Bool
  | 0, _, _, _, _, _ => false
  | k + 1, .tip c, x0, x1, y0, y1 =>
    test t c x0 x1 y0 y1 ||
      (solve t k (.tip c) x0 ((x0 + x1) / 2) y0 ((y0 + y1) / 2) && solve t k (.tip c) ((x0 + x1) / 2) x1 y0 ((y0 + y1) / 2) &&
        solve t k (.tip c) x0 ((x0 + x1) / 2) ((y0 + y1) / 2) y1 && solve t k (.tip c) ((x0 + x1) / 2) x1 ((y0 + y1) / 2) y1)
  | k + 1, .fork c l h, x0, x1, y0, y1 =>
    test t c x0 x1 y0 y1 ||
      if turnFirst c x0 x1 y0 then solve t k l x0 x1 y0 y1 && solve t k h x0 x1 y0 y1
      else solve t k (.fork c l h) x0 ((x0 + x1) / 2) y0 ((y0 + y1) / 2) &&
        solve t k (.fork c l h) ((x0 + x1) / 2) x1 y0 ((y0 + y1) / 2) &&
        solve t k (.fork c l h) x0 ((x0 + x1) / 2) ((y0 + y1) / 2) y1 &&
        solve t k (.fork c l h) ((x0 + x1) / 2) x1 ((y0 + y1) / 2) y1

/-! ## Charts (untrusted; every chart is checked in `NativeSound3`) -/

def floorN (x : Rat) : Nat := x.floor.toNat

def ceilN (x : Rat) : Nat := x.ceil.toNat

def mkEnd (t fee1 fee2 : Rat) : EndN :=
  let sec (side off : Rat) : Rat := -side + (side - off) / (1 - t) + (side + off) / (1 + t)
  let csc (side off : Rat) : Rat := (side - off) * t / 2 + (side + off) / (2 * t)
  let up (x fee : Rat) : Nat := floorN (1048576 * (x - fee + 256))
  let dn (x fee : Rat) : Nat := ceilN (1048576 * (x + fee + 256))
  ⟨up (sec 5 (-9)) fee1, up (csc 5 (-9)) fee2, up (sec 5 9) fee1, up (csc 5 9) fee2,
    dn (sec (-5) (-9)) fee1, dn (csc (-5) (-9)) fee2, dn (sec (-5) 9) fee1, dn (csc (-5) 9) fee2⟩

def mkChart (lo hi : Nat) : Chart :=
  let l : Rat := mkRat lo 1048576
  let h : Rat := mkRat hi 1048576
  let gap := (h - l) * (h - l)
  let fee1 := 14 * (gap / (4 * ((1 - h) * (1 - h) * (1 - h))) + gap / (4 * ((1 + l) * (1 + l) * (1 + l))))
  let fee2 := 7 * (gap / (4 * (l * l * l)))
  let cosQ (t : Rat) : Rat := (1 - t * t) / (1 + t * t)
  let sinQ (t : Rat) : Rat := 2 * t / (1 + t * t)
  let c := cosQ ((l + h) / 2)
  let s := sinQ ((l + h) / 2)
  let reach (t : Rat) : Rat := max (cosQ t * (c - s) + sinQ t * (c + s)) (cosQ t * (c + s) + sinQ t * (s - c))
  let size := 41943039 / (2 * max (reach l) (reach h))
  ⟨lo, hi, mkEnd l fee1 fee2, mkEnd h fee1 fee2, floorN (size * c), floorN (size * s),
    floorN (81920 * (cosQ h + sinQ h)) + 1, floorN (81920 * (cosQ l + sinQ l) - 1 / 2)⟩

def mkTree : Nat → Nat → Nat → CT
  | 0, lo, hi => .tip (mkChart lo hi)
  | k + 1, lo, hi => .fork (mkChart lo hi) (mkTree k lo ((lo + hi) / 2)) (mkTree k ((lo + hi) / 2) hi)

/-- The addresses of `count` rows from `east` on, columns `start .. 114`. -/
def rowsOK (depth start left right east count : Nat) : Bool :=
  let ct := mkTree depth left right
  (List.range' east count).all fun e => (List.range' start (115 - start)).all fun n =>
    solve table 40 ct (e * 16384) ((e + 1) * 16384) (n * 16384) ((n + 1) * 16384)

end SqPack.T5.Opus.Native3
