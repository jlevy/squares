import SqPack.O1.SelectorRayCore

/-!
# Rows with two shift functions: the program

Whole numbers only, nothing is proved here.  A selector `q (v) = X v 0 + h v 1 + f (v)` only has to be odd, so `f` may take other values on the second quadrant of directions than on the first.  A `Shelf3` is a
`Shelf` whose rows have the function `bend i` on the first and `dneb i` on the second quadrant; all six values are free.  A tile turned to the left reads `bend` along its normal `(1, σ)` and at `(m, 1)`,
`(1, 1)`, `(1, m)`, and `dneb` along `(-σ, 1)` and at `(-m, 1)`, `(-1, 1)`, `(-1, m)`.  A column is the row with exchanged coordinates: there the two change places.

The test of a box, the search, the roots and the parts are those of `SelectorRayCore`.  Device: the directional selectors of Joost de Winter and Hakan Karakus.  Text made by `work/opus/r44/mk_two44.py` (long parts from the one-function modules with counted changes).
-/

namespace SqPack.O1.Tangent

deriving instance DecidableEq for Bend

/-- The four directions of the ray `k`: `(k, 1)` and `(1, k)` read `x`, `(-k, 1)` and `(-1, k)` read `y`. -/
def Axis.rayZ3 (A : Axis) (h c k : Int) (low : Bool) (m n side v : Int) (x y : Bend) : Int :=
  let out := shadeZ h c (if low then k+1 else k-1) (if low then 1-k else k+1) m
  let inn := shadeZ h c (k+1) (k-1) m
  min (min ((out + (A.offLowZ h m n side v - x.far k))/k) ((inn - (A.offHighZ h m n side v - y.far k))/k))
    (min (inn + k*A.offLowZ h m n side v - x.high k) (out - k*A.offHighZ h m n side v + y.high k))

/-- The two diagonals: `(1, 1)` reads `x`, `(-1, 1)` reads `y`. -/
def Axis.tiltZ (A : Axis) (h c m n side v : Int) (x y : Bend) : Int :=
  min (diagZ h c m + (A.offLowZ h m n side v - x.e)) (diagZ h c m - (A.offHighZ h m n side v - y.e))

/-- **The reach of a row with two shift functions**: the least of all sides; a row that bends once and in the same way on both sides is treated as before. -/
def Axis.rowZ3 (A : Axis) (h : Int) (t : Turn) (c k : Int) (low : Bool) (m m' n side v : Int) (x y : Bend) : Int :=
  if (x.f = 0 ∧ x.q = 0) ∧ (y.f = 0 ∧ y.q = 0) ∧ x.e = y.e then A.rowZ h t c m m' n side v x.e
  else min (A.shiftZ2 h t m m' n side v (x.F0 low) (x.F1 low k) (y.Q0 low) (y.Q1 low k))
    (min (min (sideZ h c m) (A.tiltZ h c m n side v x y)) (A.rayZ3 h c k low m n side v x y))

/-! ### The board and the test of a box -/

/-- A shelf whose rows carry a second ray `ray` and two shift functions: `(shift, fs, qs)` for the directions of the first quadrant, `(es, gs, rs)` for those of the second.  `mir i` = the row that the
mirror (left and right exchanged) makes of the row `i`: the same height, the two functions exchanged. -/
structure Shelf3 where
  S : Shelf
  ray : Nat
  fs : Array Int
  qs : Array Int
  es : Array Int
  gs : Array Int
  rs : Array Int
  mir : Array Nat

/-- The function of the first quadrant. -/
def Shelf3.bend (T : Shelf3) (i : Nat) : Bend := ⟨T.S.shift i, T.fs.getD i 0, T.qs.getD i 0⟩

/-- The function of the second quadrant. -/
def Shelf3.dneb (T : Shelf3) (i : Nat) : Bend := ⟨T.es.getD i 0, T.gs.getD i 0, T.rs.getD i 0⟩

/-- The mirror image of the row `i`. -/
def Shelf3.mirror (T : Shelf3) (i : Nat) : Nat := T.mir.getD i 0

/-- The row `i` seen from above. -/
def Shelf3.over (T : Shelf3) (i : Nat) : Nat := T.S.R.count-1-T.mirror i

def Shelf3.shape (T : Shelf3) : Bool := T.S.shape && decide (2 ≤ T.ray)

/-- On which side of `1/ray` the turns of a box lie. -/
def Shelf3.low (T : Shelf3) (t : Turn) : Bool := decide ((T.ray : Int)*t.m1 ≤ 268435456)

/-- The turns lie on one side of `1/ray`, and below it where a scaled coordinate is used. -/
def Shelf3.zone (T : Shelf3) (t : Turn) (A D : Axis) : Bool := T.low t || decide (268435456 ≤ (T.ray : Int)*t.m0 ∧ A.kind = .plain ∧ D.kind = .plain)

/-- The rows that can be used in a box: as before, and the values of both functions that the steep side can read at most `M`. -/
def Shelf3.use (T : Shelf3) (t : Turn) (c : Int) (A : Axis) (v0 v1 : Int) (i : Nat) : Bool := T.S.use t c A v0 v1 i &&
  decide ((-T.S.M ≤ (T.bend i).high T.ray ∧ (T.bend i).high T.ray ≤ T.S.M) ∧ (-T.S.M ≤ (T.dneb i).e ∧ (T.dneb i).e ≤ T.S.M) ∧ (-T.S.M ≤ (T.dneb i).high T.ray ∧ (T.dneb i).high T.ray ≤ T.S.M))

def Shelf3.list (T : Shelf3) (t : Turn) (c : Int) (A : Axis) (v0 v1 : Int) : List Nat :=
  (List.range' (T.S.span A v0 v1).1 (T.S.span A v0 v1).2).filter (T.use t c A v0 v1)

/-- As `pickOf`, for a shifted row with the function `x` on the first and `y` on the second quadrant. -/
def Shelf3.rowPick (T : Shelf3) (t : Turn) (c : Int) (A : Axis) (v0 v1 z side : Int) (x y : Bend) (i : Nat) : Pick :=
  let u00 := A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) side v0 (x.times (-side)) (y.times (-side))
  let u01 := A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) side v1 (x.times (-side)) (y.times (-side))
  let u10 := A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) side v0 (x.times (-side)) (y.times (-side))
  let u11 := A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) side v1 (x.times (-side)) (y.times (-side))
  let d00 := A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) (-side) v0 (x.times side) (y.times side)
  let d01 := A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) (-side) v1 (x.times side) (y.times side)
  let d10 := A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) (-side) v0 (x.times side) (y.times side)
  let d11 := A.rowZ3 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) (-side) v1 (x.times side) (y.times side)
  let u := u00+u01+u10+u11
  let d := d00+d01+d10+d11
  let a := ((z-d)/4294967296).toNat
  let b := min T.S.R.ticks (-((-(z+u))/4294967296)).toNat
  if 0 < u+d ∧ a < b then ⟨i, a, b, u00, u01, u10, u11, d00, d01, d10, d11⟩ else ⟨i, 0, 0, u00, u01, u10, u11, d00, d01, d10, d11⟩

/-- A column is the row with the two coordinates exchanged: there the two functions change places. -/
def Shelf3.colPick (T : Shelf3) (t : Turn) (c : Int) (A : Axis) (v0 v1 z : Int) (i : Nat) : Pick := T.rowPick t c A v0 v1 z 1 (T.dneb i) (T.bend i) i

def Shelf3.linePick (T : Shelf3) (t : Turn) (c : Int) (A : Axis) (v0 v1 z : Int) (i : Nat) : Pick := T.rowPick t c A v0 v1 z (-1) (T.bend i) (T.dneb i) i

/-- All eight corners of a box pay at least the mass 1, lines and shifted rows together. -/
def Shelf3.bound (T : Shelf3) (t : Turn) (c : Int) (A D : Axis) (x0 x1 y0 y1 : Int) : Bool :=
  let h := T.S.b.half
  let zy := D.lowZ h t.m0 y0 + D.lowZ h t.m0 y1 + D.lowZ h t.m1 y0 + D.lowZ h t.m1 y1
  let zx := A.lowZ h t.m0 x0 + A.lowZ h t.m0 x1 + A.lowZ h t.m1 x0 + A.lowZ h t.m1 x1
  let pv := picksOf (A.span T.S.b.V h x0 x1) (pickOf T.S.b.V h t A x0 x1 zy 1)
  let ph := picksOf (D.span T.S.b.H h y0 y1) (pickOf T.S.b.H h t D y0 y1 zx (-1))
  let qv := (T.list t c A x0 x1).map (T.colPick t c A x0 x1 zy)
  let qh := (T.list t c D y0 y1).map (T.linePick t c D y0 y1 zx)
  let need : Int := T.S.b.one*1073741824
  let col := fun (y m : Int) (u d : Pick → Int) => let z0 := D.lowZ h m y; let z1 := D.highZ h m y
    lineSum T.S.b.V (fun q => z0 + u q) (fun q => z1 - d q) pv + lineSum T.S.R (fun q => z0 + u q) (fun q => z1 - d q) qv
  let row := fun (x m : Int) (u d : Pick → Int) => let z0 := A.lowZ h m x; let z1 := A.highZ h m x
    lineSum T.S.b.H (fun q => z0 + u q) (fun q => z1 - d q) ph + lineSum T.S.R (fun q => z0 + u q) (fun q => z1 - d q) qh
  ((t.ok && decide (0 ≤ c)) && decide (A.kind = .plain ∨ D.kind = .plain → 0 < t.m0)) && T.zone t A D && (picksOk T.S.b.V A h pv && picksOk T.S.b.H D h ph) &&
  ((decide (need ≤ col y0 t.m0 Pick.u00 Pick.d00 + row x0 t.m0 Pick.u00 Pick.d00) && decide (need ≤ col y1 t.m0 Pick.u00 Pick.d00 + row x0 t.m0 Pick.u01 Pick.d01)) &&
   (decide (need ≤ col y0 t.m0 Pick.u01 Pick.d01 + row x1 t.m0 Pick.u00 Pick.d00) && decide (need ≤ col y1 t.m0 Pick.u01 Pick.d01 + row x1 t.m0 Pick.u01 Pick.d01)) &&
   ((decide (need ≤ col y0 t.m1 Pick.u10 Pick.d10 + row x0 t.m1 Pick.u10 Pick.d10) && decide (need ≤ col y1 t.m1 Pick.u10 Pick.d10 + row x0 t.m1 Pick.u11 Pick.d11)) &&
    (decide (need ≤ col y0 t.m1 Pick.u11 Pick.d11 + row x1 t.m1 Pick.u10 Pick.d10) && decide (need ≤ col y1 t.m1 Pick.u11 Pick.d11 + row x1 t.m1 Pick.u11 Pick.d11))))

/-! ### The search and the roots: one quarter of the centres of a square board -/

def Shelf3.solve (T : Shelf3) (edge : Int) (A D : Axis) : Nat → Int → Int → Int × Int → Int × Int → Bool
  | 0, _, _, _, _ => false
  | fuel+1, m0, m1, x, y =>
    let u := A.cut T.S.b.half edge ((T.S.b.P*T.S.b.w : Nat) : Int) m0 m1 x
    let v := D.cut T.S.b.half edge ((T.S.b.P*T.S.b.w : Nat) : Int) m0 m1 y
    if u.2 < u.1 ∨ v.2 < v.1 then true
    else if T.bound (turnOf m0 m1) (midC m0 m1) A D u.1 u.2 v.1 v.2 = true then true
    else match pick T.S.b.P A D m0 m1 u v with
      | 0 => T.solve edge A D fuel m0 ((m0+m1)/2) u v && T.solve edge A D fuel ((m0+m1)/2) m1 u v
      | 1 => T.solve edge A D fuel m0 m1 (u.1, (u.1+u.2)/2) v && T.solve edge A D fuel m0 m1 ((u.1+u.2)/2, u.2) v
      | 2 => T.solve edge A D fuel m0 m1 u (v.1, (v.1+v.2)/2) && T.solve edge A D fuel m0 m1 u ((v.1+v.2)/2, v.2)
      | _ => false

/-- All roots of the band `k` whose first coordinate is the axis number `i`. -/
def Shelf3.task (T : Shelf3) (p : Plan) (k i : Nat) : Bool :=
  match (T.S.halfAxes p k)[i]? with
  | none => true
  | some A => (T.S.halfAxes p k).all fun D =>
      T.solve p.edge A D p.fuel ((k*1048576 : Nat) : Int) (((k+1)*1048576 : Nat) : Int) (A.start p.edge) (D.start p.edge)

/-- The part `r` of `R` parts of all roots. -/
def Shelf3.part (T : Shelf3) (p : Plan) (R r : Nat) : Bool := (List.range (256*(T.S.b.P*T.S.b.w+1)/R+1)).all fun q =>
  decide (256 ≤ (q*R+r)/(T.S.b.P*T.S.b.w+1)) || T.task p ((q*R+r)/(T.S.b.P*T.S.b.w+1)) ((q*R+r)%(T.S.b.P*T.S.b.w+1))

/-- The root of the band `k` whose axes have the numbers `i` and `j`; `true` if there is no such pair of axes. -/
def Shelf3.single (T : Shelf3) (p : Plan) (k i j : Nat) : Bool :=
  match (T.S.halfAxes p k)[i]? with
  | none => true
  | some A => match (T.S.halfAxes p k)[j]? with
    | none => true
    | some D => T.solve p.edge A D p.fuel ((k*1048576 : Nat) : Int) (((k+1)*1048576 : Nat) : Int) (A.start p.edge) (D.start p.edge)

/-- The part `r` of `R` parts of the roots, numbered band by band and column by column. -/
def Shelf3.partQ (T : Shelf3) (p : Plan) (R r : Nat) : Bool := (List.range (256*((T.S.b.P*T.S.b.w+1)*(T.S.b.P*T.S.b.w+1))/R+1)).all fun q =>
  decide (256 ≤ (q*R+r)/(T.S.b.P*T.S.b.w+1)/(T.S.b.P*T.S.b.w+1)) ||
    T.single p ((q*R+r)/(T.S.b.P*T.S.b.w+1)/(T.S.b.P*T.S.b.w+1)) ((q*R+r)/(T.S.b.P*T.S.b.w+1)%(T.S.b.P*T.S.b.w+1)) ((q*R+r)%(T.S.b.P*T.S.b.w+1))

/-! ### The tests that need no search -/

/-- The row `mirror i` is the mirror image of the row `i` (the same height, the two functions exchanged, the ticks reversed); the row `over i` is the row `i` seen from above (both functions exchanged and negated,
the same ticks). -/
def Shelf3.evenRow (T : Shelf3) (i : Nat) : Bool :=
  decide ((T.mirror i < T.S.R.count ∧ T.mirror (T.mirror i) = i) ∧ (T.over i < T.S.R.count ∧ T.over (T.over i) = i)) &&
  (decide ((T.S.height (T.mirror i) = T.S.height i ∧ T.bend (T.mirror i) = T.dneb i ∧ T.dneb (T.mirror i) = T.bend i) ∧
    (T.S.height (T.over i) = ((T.S.b.P*T.S.b.w : Nat) : Int) - T.S.height i ∧ T.bend (T.over i) = (T.dneb i).times (-1) ∧ T.dneb (T.over i) = (T.bend i).times (-1))) &&
  (List.range (T.S.b.P*T.S.b.w)).all fun t => decide (T.S.R.mass (T.over i) t = T.S.R.mass i t ∧ T.S.R.mass (T.mirror i) (T.S.b.P*T.S.b.w-1-t) = T.S.R.mass i t))

/-- The board is unchanged by the symmetries of the square. -/
def Shelf3.even (T : Shelf3) : Bool := decide (T.S.b.w = T.S.b.B) &&
  (((List.range (T.S.b.P*T.S.b.w+1)).all fun i => (List.range (T.S.b.P*T.S.b.w)).all fun t =>
    decide (T.S.b.V.mass i t = T.S.b.H.mass i t ∧ T.S.b.H.mass (T.S.b.P*T.S.b.w-i) t = T.S.b.H.mass i t ∧ T.S.b.H.mass i (T.S.b.P*T.S.b.w-1-t) = T.S.b.H.mass i t)) &&
  (List.range T.S.R.count).all T.evenRow)

def Shelf3.ready (T : Shelf3) (p : Plan) (d : Nat) : Bool := (T.shape && T.even) && (T.S.light d && T.S.fits p)

/-- The shifted rows from one number: 32 bits an entry, the entries from `skip` on, ALL ticks of the rows `0 ≤ i ≤ (count-1)/2`; the row `count-1-i` is the row `i` read backwards.  Nothing is proved about it: the
tests ask the lines that come out. -/
def Lines.ofHalf (raw skip count ticks : Nat) : Lines := Id.run do
  let rows := (count+1)/2
  let mut all : Array Nat := Array.mkEmpty (rows*ticks)
  for i in [0:rows] do
    let mut row := (raw >>> (32*(skip+i*ticks))) % 2^(32*ticks)
    for _ in [0:ticks] do
      all := all.push (row % 4294967296)
      row := row >>> 32
  let mut s0 : Array Nat := Array.mkEmpty (count*(ticks+1))
  let mut s1 : Array Nat := Array.mkEmpty (count*(ticks+1))
  for n in [0:count] do
    let mut a := 0
    let mut c := 0
    s0 := s0.push 0
    s1 := s1.push 0
    for k in [0:ticks] do
      let w := if n < rows then all.getD (n*ticks+k) 0 else all.getD ((count-1-n)*ticks+(ticks-1-k)) 0
      a := a + w
      c := c + k*w
      s0 := s0.push a
      s1 := s1.push c
  return ⟨count, ticks, s0, s1⟩

/-- A board from one number.  `steps` = the pairs of functions `((e, f, q), (e', f', q'))` at each height, the entry `J - 1 - j` with all signs changed; `swap j` = the number of the entry with the two functions
exchanged. -/
def Shelf3.ofRaw (P w one ray : Nat) (M : Int) (steps : Array ((Int × Int × Int) × (Int × Int × Int))) (swap : Array Nat) (raw : Nat) : Shelf3 :=
  let J := steps.size
  let n := J*(w-1)
  let S := Shelf.ofRaw P w one M (steps.map fun s => s.1.1) raw
  let get := fun (i : Nat) => steps.getD (i%J) ((0, 0, 0), (0, 0, 0))
  let list := fun (g : Nat → Int) => ((List.range n).map g).toArray
  ⟨{ S with R := Lines.ofHalf raw ((P*w+2)/2*((P*w+1)/2)) n (P*w) }, ray, list fun i => (get i).1.2.1, list fun i => (get i).1.2.2, list fun i => (get i).2.1, list fun i => (get i).2.2.1, list fun i => (get i).2.2.2,
    ((List.range n).map fun i => i/J*J+swap.getD (i%J) 0).toArray⟩

end SqPack.O1.Tangent
