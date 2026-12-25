import SqPack.O1.SelectorData

/-!
# Rows with a second ray: the program

Whole numbers only, nothing is proved here.  Units as in `SelectorCore`.  A `Shelf2` is a `Shelf` (lines and shifted rows) whose rows may carry a second ray `m`: the shift function has the value `e` at
`(1, 1)`, `e + (m-1) f` at `(m, 1)` and `e + (m-1) q` at `(1, m)`; rows with `f = q = 0` bend once and are treated as before (`Axis.rowZ`).  On turns up to `1/m` (`low`) and from `1/m` on the
shift along the two edge normals is affine in the turn, with whole coefficients (`Bend.F0`, `F1`, `Q0`, `Q1`); a box must lie on one side of `1/m`.

The test of a box, the search, the roots and the parts are those of `SelectorCore` and `SelectorData` (text made by `work/opus/r41/mk_raycore.py` with counted changes).
-/

namespace SqPack.O1.Tangent

/-- The shift function of a row, in `2^-30` ticks. -/
structure Bend where
  e : Int
  f : Int
  q : Int

/-- The same function with a factor (`1` or `-1`: the side on which one looks). -/
def Bend.times (x : Bend) (k : Int) : Bend := ⟨k*x.e, k*x.f, k*x.q⟩

/-- The value at `(m, 1)`. -/
def Bend.far (x : Bend) (m : Int) : Int := x.e + (m-1)*x.f

/-- The value at `(1, m)`. -/
def Bend.high (x : Bend) (m : Int) : Int := x.e + (m-1)*x.q

/-- Along the normal `(1, σ)` the shift is `F0 + F1 σ`. -/
def Bend.F0 (x : Bend) (low : Bool) : Int := if low then 0 else x.f
def Bend.F1 (x : Bend) (low : Bool) (m : Int) : Int := if low then x.far m else x.e - x.f

/-- Along the normal `(σ, 1)` the shift is `Q0 + Q1 σ`. -/
def Bend.Q0 (x : Bend) (low : Bool) : Int := if low then 0 else x.q
def Bend.Q1 (x : Bend) (low : Bool) (m : Int) : Int := if low then x.high m else x.e - x.q

/-- The shadow `h (a + b σ) / √(1 + σ²)`. -/
def shadeZ (h c a b m : Int) : Int := h*invZ c m*(a*268435456+b*m)/268435456

/-- The flat side with the shift `F0 + F1 σ` and the steep side with the shift `Q0 + Q1 σ`; the scaled kinds need `F0 = Q0 = 0`. -/
def Axis.shiftZ2 (A : Axis) (h : Int) (t : Turn) (m m' n side v F0 F1 Q0 Q1 : Int) : Int := match A.kind with
  | .plain => min (flatZ h t m (side*(n*1073741824 - v*16384) - F1) - F0) (steepZ h t m m' (side*(n*1073741824 - v*16384) - Q0) + Q1)
  | .near => if side*(n-A.base-h) = h then min (flatZ h t m (side*(n-A.base-h)*1073741824 - F1) + bendZ m m' (-side*v)) (h*t.lam*m/268435456 - (-side*v)*16384 + Q1)
      else flatZ h t m (side*(n-A.base-h)*1073741824 - F1) + bendZ m m' (-side*v)
  | .regular => flatZ h t m (side*((n-A.base-h)*1073741824 - v*16384) - F1)

/-- A lower bound of the distance of the centre from the row, with its sign. -/
def Axis.offLowZ (A : Axis) (h m n side v : Int) : Int := match A.kind with
  | .plain => side*(n*1073741824 - v*16384)
  | .near => side*(n-A.base-h)*1073741824 + (-side*v*m)/16384
  | .regular => side*((n-A.base-h)*1073741824 - v*16384)

/-- An upper bound of it. -/
def Axis.offHighZ (A : Axis) (h m n side v : Int) : Int := match A.kind with
  | .plain => side*(n*1073741824 - v*16384)
  | .near => side*(n-A.base-h)*1073741824 - (-(-side*v*m))/16384
  | .regular => side*((n-A.base-h)*1073741824 - v*16384)

/-- The four directions of the ray `k`; `low` = the turn is at most `1/k`. -/
def Axis.rayZ (A : Axis) (h c k : Int) (low : Bool) (m n side v : Int) (x : Bend) : Int :=
  let out := shadeZ h c (if low then k+1 else k-1) (if low then 1-k else k+1) m
  let inn := shadeZ h c (k+1) (k-1) m
  min (min ((out + (A.offLowZ h m n side v - x.far k))/k) ((inn - (A.offHighZ h m n side v - x.far k))/k))
    (min (inn + k*A.offLowZ h m n side v - x.high k) (out - k*A.offHighZ h m n side v + x.high k))

/-- **The reach of a row with a second ray**: the least of the eight sides. -/
def Axis.rowZ2 (A : Axis) (h : Int) (t : Turn) (c k : Int) (low : Bool) (m m' n side v : Int) (x : Bend) : Int :=
  if x.f = 0 ∧ x.q = 0 then A.rowZ h t c m m' n side v x.e
  else min (A.shiftZ2 h t m m' n side v (x.F0 low) (x.F1 low k) (x.Q0 low) (x.Q1 low k))
    (min (min (sideZ h c m) (diagZ h c m - A.farZ h m n side v x.e)) (A.rayZ h c k low m n side v x))

/-! ### The board and the test of a box -/

/-- A shelf whose rows carry a second ray `ray`. -/
structure Shelf2 where
  S : Shelf
  ray : Nat
  fs : Array Int
  qs : Array Int

def Shelf2.bend (T : Shelf2) (i : Nat) : Bend := ⟨T.S.shift i, T.fs.getD i 0, T.qs.getD i 0⟩

def Shelf2.shape (T : Shelf2) : Bool := T.S.shape && decide (2 ≤ T.ray)

/-- On which side of `1/ray` the turns of a box lie. -/
def Shelf2.low (T : Shelf2) (t : Turn) : Bool := decide ((T.ray : Int)*t.m1 ≤ 268435456)

/-- The turns lie on one side of `1/ray`, and below it where a scaled coordinate is used. -/
def Shelf2.zone (T : Shelf2) (t : Turn) (A D : Axis) : Bool := T.low t || decide (268435456 ≤ (T.ray : Int)*t.m0 ∧ A.kind = .plain ∧ D.kind = .plain)

/-- The rows that can be used in a box: as before, and all values of the shift function at most `M`. -/
def Shelf2.use (T : Shelf2) (t : Turn) (c : Int) (A : Axis) (v0 v1 : Int) (i : Nat) : Bool := T.S.use t c A v0 v1 i &&
  decide ((-T.S.M ≤ (T.bend i).far T.ray ∧ (T.bend i).far T.ray ≤ T.S.M) ∧ (-T.S.M ≤ (T.bend i).high T.ray ∧ (T.bend i).high T.ray ≤ T.S.M))

def Shelf2.list (T : Shelf2) (t : Turn) (c : Int) (A : Axis) (v0 v1 : Int) : List Nat :=
  (List.range' (T.S.span A v0 v1).1 (T.S.span A v0 v1).2).filter (T.use t c A v0 v1)

/-- As `pickOf`, for a shifted row. -/
def Shelf2.rowPick (T : Shelf2) (t : Turn) (c : Int) (A : Axis) (v0 v1 z side : Int) (i : Nat) : Pick :=
  let u00 := A.rowZ2 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) side v0 ((T.bend i).times (-side))
  let u01 := A.rowZ2 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) side v1 ((T.bend i).times (-side))
  let u10 := A.rowZ2 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) side v0 ((T.bend i).times (-side))
  let u11 := A.rowZ2 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) side v1 ((T.bend i).times (-side))
  let d00 := A.rowZ2 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) (-side) v0 ((T.bend i).times side)
  let d01 := A.rowZ2 T.S.b.half t c T.ray (T.low t) t.m0 t.m1 (T.S.height i) (-side) v1 ((T.bend i).times side)
  let d10 := A.rowZ2 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) (-side) v0 ((T.bend i).times side)
  let d11 := A.rowZ2 T.S.b.half t c T.ray (T.low t) t.m1 t.m0 (T.S.height i) (-side) v1 ((T.bend i).times side)
  let u := u00+u01+u10+u11
  let d := d00+d01+d10+d11
  let a := ((z-d)/4294967296).toNat
  let b := min T.S.R.ticks (-((-(z+u))/4294967296)).toNat
  if 0 < u+d ∧ a < b then ⟨i, a, b, u00, u01, u10, u11, d00, d01, d10, d11⟩ else ⟨i, 0, 0, u00, u01, u10, u11, d00, d01, d10, d11⟩

/-- All eight corners of a box pay at least the mass 1, lines and shifted rows together. -/
def Shelf2.bound (T : Shelf2) (t : Turn) (c : Int) (A D : Axis) (x0 x1 y0 y1 : Int) : Bool :=
  let h := T.S.b.half
  let zy := D.lowZ h t.m0 y0 + D.lowZ h t.m0 y1 + D.lowZ h t.m1 y0 + D.lowZ h t.m1 y1
  let zx := A.lowZ h t.m0 x0 + A.lowZ h t.m0 x1 + A.lowZ h t.m1 x0 + A.lowZ h t.m1 x1
  let pv := picksOf (A.span T.S.b.V h x0 x1) (pickOf T.S.b.V h t A x0 x1 zy 1)
  let ph := picksOf (D.span T.S.b.H h y0 y1) (pickOf T.S.b.H h t D y0 y1 zx (-1))
  let qv := (T.list t c A x0 x1).map (T.rowPick t c A x0 x1 zy 1)
  let qh := (T.list t c D y0 y1).map (T.rowPick t c D y0 y1 zx (-1))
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

def Shelf2.solve (T : Shelf2) (edge : Int) (A D : Axis) : Nat → Int → Int → Int × Int → Int × Int → Bool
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
def Shelf2.task (T : Shelf2) (p : Plan) (k i : Nat) : Bool :=
  match (T.S.halfAxes p k)[i]? with
  | none => true
  | some A => (T.S.halfAxes p k).all fun D =>
      T.solve p.edge A D p.fuel ((k*1048576 : Nat) : Int) (((k+1)*1048576 : Nat) : Int) (A.start p.edge) (D.start p.edge)

/-- The part `r` of `R` parts of all roots. -/
def Shelf2.part (T : Shelf2) (p : Plan) (R r : Nat) : Bool := (List.range (256*(T.S.b.P*T.S.b.w+1)/R+1)).all fun q =>
  decide (256 ≤ (q*R+r)/(T.S.b.P*T.S.b.w+1)) || T.task p ((q*R+r)/(T.S.b.P*T.S.b.w+1)) ((q*R+r)%(T.S.b.P*T.S.b.w+1))

/-- The root of the band `k` whose axes have the numbers `i` and `j`; `true` if there is no such pair of axes. -/
def Shelf2.single (T : Shelf2) (p : Plan) (k i j : Nat) : Bool :=
  match (T.S.halfAxes p k)[i]? with
  | none => true
  | some A => match (T.S.halfAxes p k)[j]? with
    | none => true
    | some D => T.solve p.edge A D p.fuel ((k*1048576 : Nat) : Int) (((k+1)*1048576 : Nat) : Int) (A.start p.edge) (D.start p.edge)

/-- The part `r` of `R` parts of the roots, numbered band by band and column by column. -/
def Shelf2.partQ (T : Shelf2) (p : Plan) (R r : Nat) : Bool := (List.range (256*((T.S.b.P*T.S.b.w+1)*(T.S.b.P*T.S.b.w+1))/R+1)).all fun q =>
  decide (256 ≤ (q*R+r)/(T.S.b.P*T.S.b.w+1)/(T.S.b.P*T.S.b.w+1)) ||
    T.single p ((q*R+r)/(T.S.b.P*T.S.b.w+1)/(T.S.b.P*T.S.b.w+1)) ((q*R+r)/(T.S.b.P*T.S.b.w+1)%(T.S.b.P*T.S.b.w+1)) ((q*R+r)%(T.S.b.P*T.S.b.w+1))

/-! ### The tests that need no search -/

/-- The board is unchanged by the symmetries of the square. -/
def Shelf2.even (T : Shelf2) : Bool := T.S.even && (List.range T.S.R.count).all fun i =>
  decide ((T.bend (T.S.R.count-1-i)).f = -(T.bend i).f ∧ (T.bend (T.S.R.count-1-i)).q = -(T.bend i).q)

def Shelf2.ready (T : Shelf2) (p : Plan) (d : Nat) : Bool := (T.shape && T.even) && (T.S.light d && T.S.fits p)

/-- A board that equals its mirror images from one number, as `Shelf.ofRaw`; `steps` = the shift functions `(e, f, q)` at each height, in such an order that the entry `J - 1 - j` is the entry `j` with all
signs changed. -/
def Shelf2.ofRaw (P w one ray : Nat) (M : Int) (steps : Array (Int × Int × Int)) (raw : Nat) : Shelf2 :=
  let J := steps.size
  let n := J*(w-1)
  ⟨Shelf.ofRaw P w one M (steps.map fun s => s.1) raw, ray, ((List.range n).map fun i => (steps.getD (i%J) (0, 0, 0)).2.1).toArray, ((List.range n).map fun i => (steps.getD (i%J) (0, 0, 0)).2.2).toArray⟩

end SqPack.O1.Tangent
