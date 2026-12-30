/-!
# The programs of the tangent checker

No import: this module can be compiled to native code without Mathlib.  What the programs prove is in `TanReach`, `TanCheck` and `TanCover`; nothing is claimed here.
Units: a turn is `σ = tan θ` in `2^-28`; coordinates of a box in `2^-16` ticks; all other lengths in `2^-30` ticks; masses as in the table.
-/

namespace SqPack.O1.Tangent

/-! ### Kinds of coordinates and the constants of a turn interval -/

inductive Kind where
  | plain
  | near
  | regular
deriving DecidableEq, Repr

structure Axis where
  kind : Kind
  base : Int

/-- The constants of a turn interval `[m0, m1]`: `(C, S)` in the unit disc and `lam`, in units of `2^-30`. -/
structure Turn where
  m0 : Int
  m1 : Int
  C : Int
  S : Int
  lam : Int

/-- The tests of the constants. -/
def Turn.ok (t : Turn) : Bool := decide (0 ≤ t.m0 ∧ t.m0 ≤ t.m1 ∧ 0 < t.m1 ∧ t.m1 ≤ 268435456 ∧ t.C*t.C + t.S*t.S ≤ 1073741824*1073741824 ∧
  2*1073741824*(268435456*268435456)*t.lam + t.lam*t.lam*(t.m1*t.m1) ≤ 1073741824*1073741824*(268435456*268435456))

/-- The lines whose reach the kind knows. -/
def Axis.sees (A : Axis) (h n : Int) : Bool := match A.kind with
  | .plain => true
  | .near => decide (A.base ≤ n ∧ n ≤ A.base + 2*h)
  | .regular => decide (A.base + 1 ≤ n ∧ n ≤ A.base + 2*h)

/-! ### Reach and coordinate in whole numbers -/

/-- The flat side; `o` in units of `2^-30` ticks. -/
def flatZ (h : Int) (t : Turn) (m o : Int) : Int := h*t.C + (h*t.S+o)*m/268435456

/-- Flat and steep side at the end `m` of the turn interval; `m'` is the other end. -/
def plainZ (h : Int) (t : Turn) (m m' o : Int) : Int :=
  let d := h*t.C - o
  min (flatZ h t m o) (h*t.S + (if d ≤ 0 then d*268435456/m else d*1073741824*m'/((m+m')*(m+m'))))

/-- The square of the turn; `psi` in units of `2^-16`. -/
def bendZ (m m' psi : Int) : Int := (4*psi*(m*m) - (if 0 < psi then psi*((m-m')*(m-m')) else 0))/17592186044416

/-- The offset `q + σ psi`. -/
def nearZ (h : Int) (t : Turn) (m m' q psi : Int) : Int :=
  let f := flatZ h t m (q*1073741824) + bendZ m m' psi
  if q = h then min f (h*t.lam*m/268435456 - psi*16384) else f

def Axis.lowZ (A : Axis) (h m v : Int) : Int := match A.kind with
  | .plain => v*16384
  | .near => (A.base+h)*1073741824 + v*m/16384
  | .regular => (A.base+h)*1073741824 + v*16384

def Axis.highZ (A : Axis) (h m v : Int) : Int := match A.kind with
  | .plain => v*16384
  | .near => (A.base+h)*1073741824 - (-(v*m))/16384
  | .regular => (A.base+h)*1073741824 + v*16384

def Axis.reachZ (A : Axis) (h : Int) (t : Turn) (m m' n side v : Int) : Int := match A.kind with
  | .plain => plainZ h t m m' (side*(n*1073741824 - v*16384))
  | .near => nearZ h t m m' (side*(n-A.base-h)) (-side*v)
  | .regular => flatZ h t m (side*((n-A.base-h)*1073741824 - v*16384))

/-! ### Lines with sums before each tick -/

/-- All lines of one direction: `ticks + 1` numbers a line, the sums of the masses `w_k` (`s0`) and of `k w_k` (`s1`) before a tick. -/
structure Lines where
  count : Nat
  ticks : Nat
  s0 : Array Nat
  s1 : Array Nat

def Lines.at0 (L : Lines) (n k : Nat) : Nat := L.s0.getD (n*(L.ticks+1)+k) 0

def Lines.at1 (L : Lines) (n k : Nat) : Nat := L.s1.getD (n*(L.ticks+1)+k) 0

/-- The mass of the tick `k` of the line `n`. -/
def Lines.mass (L : Lines) (n k : Nat) : Nat := L.at0 n (k+1) - L.at0 n k

def Lines.good (L : Lines) : Bool := (List.range L.count).all fun n => (List.range L.ticks).all fun k =>
  decide (L.at0 n k ≤ L.at0 n (k+1) ∧ L.at1 n (k+1) = L.at1 n k + k * L.mass n k)

/-- What the ticks `a ≤ k < b` of the line `n` pay between `dn` and `up` (units of `2^-30` ticks). -/
def Lines.payZ (L : Lines) (n a b : Nat) (up dn : Int) : Int :=
  let r := (max (a:Int) (min (b:Int) (up/1073741824))).toNat
  let q := (max (a:Int) (min (b:Int) (-((-dn)/1073741824)))).toNat
  let ar := L.at0 n r
  let aa := L.at0 n a
  (((L.at1 n r + ar + L.at1 n q : Nat) : Int) - ((L.at1 n a + aa + L.at1 n b : Nat) : Int))*1073741824 + up*((L.at0 n b : Int) - (ar : Int)) -
    dn*((L.at0 n q : Int) - (aa : Int))

/-! ### The board and the test of a box -/

structure Board where
  P : Nat
  w : Nat
  B : Nat
  one : Nat
  V : Lines
  H : Lines

/-- Half a side in ticks. -/
def Board.half (b : Board) : Int := ((b.P/2 : Nat) : Int)

def Board.shape (b : Board) : Bool := decide (b.P = 2*(b.P/2) ∧ 1 ≤ b.P/2 ∧ 2 ≤ b.w ∧ 2 ≤ b.B ∧ 0 < b.one ∧ b.V.count = b.P*b.w+1 ∧ b.V.ticks = b.P*b.B ∧
  b.H.count = b.P*b.B+1 ∧ b.H.ticks = b.P*b.w) && (b.V.good && b.H.good)

/-- The lines that are looked at: the first one and how many. -/
def Axis.span (A : Axis) (L : Lines) (h v0 v1 : Int) : Nat × Nat := match A.kind with
  | .plain => let c := (v0+v1)/131072; let r := h*92682/65536; let lo := (c-r).toNat; (lo, min L.count (c+2+r).toNat - lo)
  | .near => (A.base.toNat, (2*h+1).toNat)
  | .regular => ((A.base+1).toNat, (2*h).toNat)

/-- A line, the ticks that are paid on it, and its reach at the four ends: the first figure is the end of the turn interval, the second that of the coordinate. -/
structure Pick where
  n : Nat
  a : Nat
  b : Nat
  u00 : Int
  u01 : Int
  u10 : Int
  u11 : Int
  d00 : Int
  d01 : Int
  d10 : Int
  d11 : Int

/-- The line `n`; the ticks are those between the average ends over the corners (`z`: four times the average of the other coordinate). -/
def pickOf (L : Lines) (h : Int) (t : Turn) (A : Axis) (v0 v1 z side : Int) (n : Nat) : Pick :=
  let u00 := A.reachZ h t t.m0 t.m1 n side v0
  let u01 := A.reachZ h t t.m0 t.m1 n side v1
  let u10 := A.reachZ h t t.m1 t.m0 n side v0
  let u11 := A.reachZ h t t.m1 t.m0 n side v1
  let d00 := A.reachZ h t t.m0 t.m1 n (-side) v0
  let d01 := A.reachZ h t t.m0 t.m1 n (-side) v1
  let d10 := A.reachZ h t t.m1 t.m0 n (-side) v0
  let d11 := A.reachZ h t t.m1 t.m0 n (-side) v1
  let u := u00+u01+u10+u11
  let d := d00+d01+d10+d11
  let a := ((z-d)/4294967296).toNat
  let b := min L.ticks (-((-(z+u))/4294967296)).toNat
  if 0 < u+d ∧ a < b then ⟨n, a, b, u00, u01, u10, u11, d00, d01, d10, d11⟩ else ⟨n, 0, 0, u00, u01, u10, u11, d00, d01, d10, d11⟩

def picksOf (s : Nat × Nat) (f : Nat → Pick) : List Pick := (List.range' s.1 s.2).map f

def picksOk (L : Lines) (A : Axis) (h : Int) (p : List Pick) : Bool :=
  p.all fun q => decide (q.n < L.count ∧ q.a ≤ q.b ∧ q.b ≤ L.ticks) && A.sees h q.n

/-- What the chosen lines pay; `f`, `g` give the ends. -/
def lineSum (L : Lines) (f g : Pick → Int) : List Pick → Int
  | [] => 0
  | q :: p => L.payZ q.n q.a q.b (f q) (g q) + lineSum L f g p

/-- All eight corners of a box pay at least the mass 1. -/
def Board.bound (b : Board) (t : Turn) (A D : Axis) (x0 x1 y0 y1 : Int) : Bool :=
  let h := b.half
  let pv := picksOf (A.span b.V h x0 x1) (pickOf b.V h t A x0 x1 (D.lowZ h t.m0 y0 + D.lowZ h t.m0 y1 + D.lowZ h t.m1 y0 + D.lowZ h t.m1 y1) 1)
  let ph := picksOf (D.span b.H h y0 y1) (pickOf b.H h t D y0 y1 (A.lowZ h t.m0 x0 + A.lowZ h t.m0 x1 + A.lowZ h t.m1 x0 + A.lowZ h t.m1 x1) (-1))
  let need : Int := b.one*1073741824
  let col := fun (y m : Int) (u d : Pick → Int) => let z0 := D.lowZ h m y; let z1 := D.highZ h m y; lineSum b.V (fun q => z0 + u q) (fun q => z1 - d q) pv
  let row := fun (x m : Int) (u d : Pick → Int) => let z0 := A.lowZ h m x; let z1 := A.highZ h m x; lineSum b.H (fun q => z0 + u q) (fun q => z1 - d q) ph
  (t.ok && decide (A.kind = .plain ∨ D.kind = .plain → 0 < t.m0)) && (picksOk b.V A h pv && picksOk b.H D h ph) &&
  ((decide (need ≤ col y0 t.m0 Pick.u00 Pick.d00 + row x0 t.m0 Pick.u00 Pick.d00) && decide (need ≤ col y1 t.m0 Pick.u00 Pick.d00 + row x0 t.m0 Pick.u01 Pick.d01)) &&
   (decide (need ≤ col y0 t.m0 Pick.u01 Pick.d01 + row x1 t.m0 Pick.u00 Pick.d00) && decide (need ≤ col y1 t.m0 Pick.u01 Pick.d01 + row x1 t.m0 Pick.u01 Pick.d01)) &&
   ((decide (need ≤ col y0 t.m1 Pick.u10 Pick.d10 + row x0 t.m1 Pick.u10 Pick.d10) && decide (need ≤ col y1 t.m1 Pick.u10 Pick.d10 + row x0 t.m1 Pick.u11 Pick.d11)) &&
    (decide (need ≤ col y0 t.m1 Pick.u11 Pick.d11 + row x1 t.m1 Pick.u10 Pick.d10) && decide (need ≤ col y1 t.m1 Pick.u11 Pick.d11 + row x1 t.m1 Pick.u11 Pick.d11))))

/-! ### The search -/

/-- The square root rounded down (Newton from above).  Nothing is proved about it; its users are tested. -/
def rootStep : Nat → Nat → Nat → Nat
  | 0, _, g => g
  | fuel+1, n, g => let next := (g + n/g)/2; if next < g then rootStep fuel n next else g

def root (n : Nat) : Nat := rootStep 100 n (2^(Nat.log2 n/2+1))

/-- Constants for `Turn.ok`.  Nothing is proved about them; the test of a box asks `Turn.ok`. -/
def turnOf (m0 m1 : Int) : Turn :=
  let s := (m0+m1).toNat
  let k := root (288230376151711744+s*s)+1
  let k1 := root (72057594037927936+m1.toNat*m1.toNat)+1
  ⟨m0, m1, ((576460752303423488/k : Nat) : Int), ((s*1073741824/k : Nat) : Int), ((288230376151711744/(k1+268435456) : Nat) : Int)⟩

/-- The least distance of the centre from a wall at turns from `m` on, in units of `2^-16` ticks. -/
def wallZ (h m : Int) : Int :=
  let q := h*65536*(268435456+m)
  let f := q/((root (72057594037927936+m.toNat*m.toNat) + 1 : Nat) : Int)
  if 0 ≤ f ∧ f*f*(72057594037927936+m*m) ≤ q*q then f else 0

/-- The least `ω` of a near coordinate at a wall, for turns up to `m`. -/
def gapZ (h m : Int) : Int := h*65536*(144115188075855872-268435456*m-m*m)/144115188075855872

/-- Cuts away centres for which the square does not fit, or which belong to another box. -/
def Axis.cut (A : Axis) (h edge size m0 m1 : Int) (v : Int × Int) : Int × Int := match A.kind with
  | .plain => let f := wallZ h m0; (max v.1 f, min v.2 (size*65536-f))
  | .near => (if A.base = 0 then max v.1 (gapZ h m1) else v.1, if A.base = size-2*h then min v.2 (-gapZ h m1) else v.2)
  | .regular => let f := edge*m0/268435456; (max v.1 f, min v.2 (65536-f))

/-- Which side to halve: 0 the turn, 1 `x`, 2 `y`, 3 none.  Any answer is allowed. -/
def pick (P : Int) (A D : Axis) (m0 m1 : Int) (x y : Int × Int) : Nat :=
  let size := fun (A : Axis) (d : Int) => match A.kind with
    | .plain => 4*P*d*268435456
    | .near => d*(268435456+(P+1)*m1)
    | .regular => 2*P*d*268435456
  let q := 72057594037927936+m0*m0
  let w := (m1-m0)*2361183241434822606848/q
  let turn := match A.kind with
    | .plain => 4*P*P*(w+w*((m1-m0)*38685626227668133590597632)/(q*(m0*m0+1)))
    | _ => 3*P*P*w
  let a := if x.2-x.1 < 2 then -1 else size A (x.2-x.1)
  let c := if y.2-y.1 < 2 then -1 else size D (y.2-y.1)
  let t := if m1-m0 < 2 then -1 else turn
  if a < 0 ∧ c < 0 ∧ t < 0 then 3 else if a ≤ t ∧ c ≤ t then 0 else if c ≤ a then 1 else 2

def Board.solve (b : Board) (edge : Int) (A D : Axis) : Nat → Int → Int → Int × Int → Int × Int → Bool
  | 0, _, _, _, _ => false
  | fuel+1, m0, m1, x, y =>
    let u := A.cut b.half edge ((b.P*b.w : Nat) : Int) m0 m1 x
    let v := D.cut b.half edge ((b.P*b.B : Nat) : Int) m0 m1 y
    if u.2 < u.1 ∨ v.2 < v.1 then true
    else if b.bound (turnOf m0 m1) A D u.1 u.2 v.1 v.2 = true then true
    else match pick b.P A D m0 m1 u v with
      | 0 => b.solve edge A D fuel m0 ((m0+m1)/2) u v && b.solve edge A D fuel ((m0+m1)/2) m1 u v
      | 1 => b.solve edge A D fuel m0 m1 (u.1, (u.1+u.2)/2) v && b.solve edge A D fuel m0 m1 ((u.1+u.2)/2, u.2) v
      | 2 => b.solve edge A D fuel m0 m1 u (v.1, (v.1+v.2)/2) && b.solve edge A D fuel m0 m1 u ((v.1+v.2)/2, v.2)
      | _ => false

/-! ### The roots -/

/-- The axes of a band: a near strip about each line `0 ≤ i ≤ last` and a regular cell after each line `i < last`, or cells of one tick. -/
def axes (scaled : Bool) (cells last : Nat) : List Axis :=
  if scaled then (List.range (last+1)).map (fun i : Nat => (⟨.near, (i:Int)⟩ : Axis)) ++ (List.range last).map (fun i : Nat => (⟨.regular, (i:Int)⟩ : Axis))
  else (List.range cells).map fun i : Nat => (⟨.plain, (i:Int)⟩ : Axis)

def Axis.start (A : Axis) (edge : Int) : Int × Int := match A.kind with
  | .plain => (A.base*65536, A.base*65536+65536)
  | .near => (-edge, edge)
  | .regular => (0, 65536)

/-- The width `edge` of the near strips (units of `2^-16`), the number of scaled bands, and the depth of the search. -/
structure Plan where
  edge : Int
  scaled : Nat
  fuel : Nat

/-- All roots of the band `k` whose first coordinate is the axis number `i`. -/
def Board.task (b : Board) (p : Plan) (k i : Nat) : Bool :=
  match (axes (decide (k < p.scaled)) (b.P/2*b.w) (b.P/2*b.w-b.P/2))[i]? with
  | none => true
  | some A => (axes (decide (k < p.scaled)) (b.P*b.B) (b.P*b.B-b.P)).all fun D =>
      b.solve p.edge A D p.fuel ((k*1048576 : Nat) : Int) (((k+1)*1048576 : Nat) : Int) (A.start p.edge) (D.start p.edge)

/-- The part `r` of `R` parts of all roots. -/
def Board.part (b : Board) (p : Plan) (R r : Nat) : Bool := (List.range (256*(b.P*b.w+1)/R+1)).all fun q =>
  decide (256 ≤ (q*R+r)/(b.P*b.w+1)) || b.task p ((q*R+r)/(b.P*b.w+1)) ((q*R+r)%(b.P*b.w+1))

/-! ### The tests that need no search -/

/-- `f 0 + .. + f (n-1)`. -/
def total (f : Nat → Nat) : Nat → Nat
  | 0 => 0
  | n+1 => total f n + f n

/-- The table equals its mirror images. -/
def Board.mirrored (b : Board) : Bool :=
  ((List.range (b.P*b.w+1)).all fun i => (List.range (b.P*b.B)).all fun k =>
    decide (b.V.mass (b.P*b.w-i) k = b.V.mass i k ∧ b.V.mass i (b.P*b.B-1-k) = b.V.mass i k)) &&
  ((List.range (b.P*b.B+1)).all fun j => (List.range (b.P*b.w)).all fun k =>
    decide (b.H.mass j (b.P*b.w-1-k) = b.H.mass j k ∧ b.H.mass (b.P*b.B-j) k = b.H.mass j k))

/-- The table weighs less than `w B - d` unit squares. -/
def Board.light (b : Board) (d : Nat) : Bool := decide (total (fun i => total (fun k => b.V.mass i k) (b.P*b.B)) (b.P*b.w+1) +
  total (fun j => total (fun k => b.H.mass j k) (b.P*b.w)) (b.P*b.B+1) < (b.w*b.B-d)*b.one)

/-- The strips are wide enough and do not meet. -/
def Plan.fits (p : Plan) (h : Int) : Bool := decide (1 ≤ p.scaled ∧ 128*h*(512+p.scaled) ≤ p.edge ∧
  2*p.edge*p.scaled + 131072*h*p.scaled + 256*h*(p.scaled*p.scaled) ≤ 33554432)

def Board.ready (b : Board) (p : Plan) (d : Nat) : Bool := (b.shape && b.mirrored) && (b.light d && p.fits b.half)

/-! ### Tables from one number -/

/-- All lines of one direction from a quarter: 32 bits an entry, the entries from `skip` on, lines `0 ≤ i ≤ (count-1)/2`, ticks `0 ≤ k < (ticks+1)/2`.
Nothing is proved about it: the tests ask the lines that come out. -/
def Lines.ofRaw (raw skip count ticks : Nat) : Lines := Id.run do
  let half := (ticks+1)/2
  let rows := (count+1)/2
  let mut quarter : Array Nat := Array.mkEmpty (rows*half)
  for i in [0:rows] do
    let mut row := (raw >>> (32*(skip+i*half))) % 2^(32*half)
    for _ in [0:half] do
      quarter := quarter.push (row % 4294967296)
      row := row >>> 32
  let mut s0 : Array Nat := Array.mkEmpty (count*(ticks+1))
  let mut s1 : Array Nat := Array.mkEmpty (count*(ticks+1))
  for n in [0:count] do
    let i := min n (count-1-n)
    let mut a := 0
    let mut c := 0
    s0 := s0.push 0
    s1 := s1.push 0
    for k in [0:ticks] do
      let w := quarter.getD (i*half + min k (ticks-1-k)) 0
      a := a + w
      c := c + k*w
      s0 := s0.push a
      s1 := s1.push c
  return ⟨count, ticks, s0, s1⟩

/-- The board of a table at pitch `1/P`: densities in units of `10^-7` per unit of length, so the mass 1 is `P 10^7`. -/
def Board.ofRaw (P w B raw : Nat) : Board :=
  ⟨P, w, B, P*10000000, Lines.ofRaw raw 0 (P*w+1) (P*B), Lines.ofRaw raw ((P*w+2)/2*((P*B+1)/2)) (P*B+1) (P*w)⟩

/-- The plan with the least width of the strips that `Plan.fits` allows for `scaled` bands. -/
def Plan.of (P scaled fuel : Nat) : Plan := ⟨((128*(P/2)*(512+scaled) : Nat) : Int), scaled, fuel⟩

end SqPack.O1.Tangent
