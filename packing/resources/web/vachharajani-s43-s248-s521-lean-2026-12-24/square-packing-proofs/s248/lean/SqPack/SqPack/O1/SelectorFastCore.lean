import SqPack.O1.SelectorRayCore

/-!
# Rows with a second ray: the same program with the shadows computed once a box

Whole numbers only, nothing is proved here.  In `SelectorRayCore` every row of a box computes the lengths of the tile's shadows (`sideZ`, `diagZ`, `shadeZ`) at all its eight corners, and the test "is the row met"
four times more; they contain `invZ`, a product of numbers of about 97 bits, and depend on the two turns of the box only.  Here `shadeOf` computes them once for each turn and every row reads them.  Nothing else is
changed: `SelectorFast` proves that the answers are the same (`Shelf2.partF_eq`), so every theorem about `Shelf2.partQ` holds for `Shelf2.partF`.

Device: the directional selectors of Joost de Winter and Hakan Karakus.
-/

namespace SqPack.O1.Tangent

/-- The shadows of the tile at one turn: on the axis, on the diagonal, and on the two kinds of directions of the ray. -/
structure Shades where
  side : Int
  diag : Int
  out : Int
  inn : Int

def shadeOf (h c k : Int) (low : Bool) (m : Int) : Shades :=
  ⟨sideZ h c m, diagZ h c m, shadeZ h c (if low then k+1 else k-1) (if low then 1-k else k+1) m, shadeZ h c (k+1) (k-1) m⟩

/-- `Axis.rowZ2` with the shadows given. -/
def Axis.rowF (A : Axis) (h : Int) (t : Turn) (k : Int) (low : Bool) (w : Shades) (m m' n side v : Int) (x : Bend) : Int :=
  if x.f = 0 ∧ x.q = 0 then min (A.shiftZ h t m m' n side v x.e) (min w.side (w.diag - A.farZ h m n side v x.e))
  else
    let lo := A.offLowZ h m n side v
    let hi := A.offHighZ h m n side v
    min (A.shiftZ2 h t m m' n side v (x.F0 low) (x.F1 low k) (x.Q0 low) (x.Q1 low k))
      (min (min w.side (w.diag - A.farZ h m n side v x.e))
        (min (min ((w.out + (lo - x.far k))/k) ((w.inn - (hi - x.far k))/k)) (min (w.inn + k*lo - x.high k) (w.out - k*hi + x.high k))))

/-- `Axis.metZ` with the shadow on the axis given. -/
def Axis.metF (A : Axis) (h m1 n side v s : Int) : Bool := match A.kind with
  | .plain => decide (max (side*(n*1073741824 - v*16384)) (-(side*(n*1073741824 - v*16384))) ≤ s)
  | .near => decide ((side*(n-A.base-h) = h → -side*v ≤ gapZ h m1) ∧ (side*(n-A.base-h) = -h → side*v ≤ gapZ h m1))
  | .regular => true

/-- `Shelf2.use` with the shadows on the axis at the two turns given. -/
def Shelf2.useF (T : Shelf2) (t : Turn) (A : Axis) (v0 v1 s0 s1 : Int) (i : Nat) : Bool :=
  ((decide (i < T.S.R.count ∧ -T.S.M ≤ T.S.shift i ∧ T.S.shift i ≤ T.S.M) && A.sees T.S.b.half (T.S.height i)) &&
    ((A.metF T.S.b.half t.m1 (T.S.height i) 1 v0 s0 && A.metF T.S.b.half t.m1 (T.S.height i) 1 v1 s0) &&
     (A.metF T.S.b.half t.m1 (T.S.height i) 1 v0 s1 && A.metF T.S.b.half t.m1 (T.S.height i) 1 v1 s1))) &&
  decide ((-T.S.M ≤ (T.bend i).far T.ray ∧ (T.bend i).far T.ray ≤ T.S.M) ∧ (-T.S.M ≤ (T.bend i).high T.ray ∧ (T.bend i).high T.ray ≤ T.S.M))

def Shelf2.listF (T : Shelf2) (t : Turn) (A : Axis) (v0 v1 s0 s1 : Int) : List Nat :=
  (List.range' (T.S.span A v0 v1).1 (T.S.span A v0 v1).2).filter (T.useF t A v0 v1 s0 s1)

/-- `Shelf2.rowPick` with the shadows at the two turns given. -/
def Shelf2.rowPickF (T : Shelf2) (t : Turn) (A : Axis) (v0 v1 z side : Int) (low : Bool) (w0 w1 : Shades) (i : Nat) : Pick :=
  let n := T.S.height i
  let x := (T.bend i).times (-side)
  let y := (T.bend i).times side
  let u00 := A.rowF T.S.b.half t T.ray low w0 t.m0 t.m1 n side v0 x
  let u01 := A.rowF T.S.b.half t T.ray low w0 t.m0 t.m1 n side v1 x
  let u10 := A.rowF T.S.b.half t T.ray low w1 t.m1 t.m0 n side v0 x
  let u11 := A.rowF T.S.b.half t T.ray low w1 t.m1 t.m0 n side v1 x
  let d00 := A.rowF T.S.b.half t T.ray low w0 t.m0 t.m1 n (-side) v0 y
  let d01 := A.rowF T.S.b.half t T.ray low w0 t.m0 t.m1 n (-side) v1 y
  let d10 := A.rowF T.S.b.half t T.ray low w1 t.m1 t.m0 n (-side) v0 y
  let d11 := A.rowF T.S.b.half t T.ray low w1 t.m1 t.m0 n (-side) v1 y
  let u := u00+u01+u10+u11
  let d := d00+d01+d10+d11
  let a := ((z-d)/4294967296).toNat
  let b := min T.S.R.ticks (-((-(z+u))/4294967296)).toNat
  if 0 < u+d ∧ a < b then ⟨i, a, b, u00, u01, u10, u11, d00, d01, d10, d11⟩ else ⟨i, 0, 0, u00, u01, u10, u11, d00, d01, d10, d11⟩

/-- `Shelf2.bound` with the shadows computed once for each of the two turns. -/
def Shelf2.boundF (T : Shelf2) (t : Turn) (c : Int) (A D : Axis) (x0 x1 y0 y1 : Int) : Bool :=
  let h := T.S.b.half
  let low := T.low t
  let w0 := shadeOf h c T.ray low t.m0
  let w1 := shadeOf h c T.ray low t.m1
  let zy := D.lowZ h t.m0 y0 + D.lowZ h t.m0 y1 + D.lowZ h t.m1 y0 + D.lowZ h t.m1 y1
  let zx := A.lowZ h t.m0 x0 + A.lowZ h t.m0 x1 + A.lowZ h t.m1 x0 + A.lowZ h t.m1 x1
  let pv := picksOf (A.span T.S.b.V h x0 x1) (pickOf T.S.b.V h t A x0 x1 zy 1)
  let ph := picksOf (D.span T.S.b.H h y0 y1) (pickOf T.S.b.H h t D y0 y1 zx (-1))
  let qv := (T.listF t A x0 x1 w0.side w1.side).map (T.rowPickF t A x0 x1 zy 1 low w0 w1)
  let qh := (T.listF t D y0 y1 w0.side w1.side).map (T.rowPickF t D y0 y1 zx (-1) low w0 w1)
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

def Shelf2.solveF (T : Shelf2) (edge : Int) (A D : Axis) : Nat → Int → Int → Int × Int → Int × Int → Bool
  | 0, _, _, _, _ => false
  | fuel+1, m0, m1, x, y =>
    let u := A.cut T.S.b.half edge ((T.S.b.P*T.S.b.w : Nat) : Int) m0 m1 x
    let v := D.cut T.S.b.half edge ((T.S.b.P*T.S.b.w : Nat) : Int) m0 m1 y
    if u.2 < u.1 ∨ v.2 < v.1 then true
    else if T.boundF (turnOf m0 m1) (midC m0 m1) A D u.1 u.2 v.1 v.2 = true then true
    else match pick T.S.b.P A D m0 m1 u v with
      | 0 => T.solveF edge A D fuel m0 ((m0+m1)/2) u v && T.solveF edge A D fuel ((m0+m1)/2) m1 u v
      | 1 => T.solveF edge A D fuel m0 m1 (u.1, (u.1+u.2)/2) v && T.solveF edge A D fuel m0 m1 ((u.1+u.2)/2, u.2) v
      | 2 => T.solveF edge A D fuel m0 m1 u (v.1, (v.1+v.2)/2) && T.solveF edge A D fuel m0 m1 u ((v.1+v.2)/2, v.2)
      | _ => false

def Shelf2.singleF (T : Shelf2) (p : Plan) (k i j : Nat) : Bool :=
  match (T.S.halfAxes p k)[i]? with
  | none => true
  | some A => match (T.S.halfAxes p k)[j]? with
    | none => true
    | some D => T.solveF p.edge A D p.fuel ((k*1048576 : Nat) : Int) (((k+1)*1048576 : Nat) : Int) (A.start p.edge) (D.start p.edge)

/-- The part `r` of `R` parts of the roots, numbered as in `Shelf2.partQ`. -/
def Shelf2.partF (T : Shelf2) (p : Plan) (R r : Nat) : Bool := (List.range (256*((T.S.b.P*T.S.b.w+1)*(T.S.b.P*T.S.b.w+1))/R+1)).all fun q =>
  decide (256 ≤ (q*R+r)/(T.S.b.P*T.S.b.w+1)/(T.S.b.P*T.S.b.w+1)) ||
    T.singleF p ((q*R+r)/(T.S.b.P*T.S.b.w+1)/(T.S.b.P*T.S.b.w+1)) ((q*R+r)/(T.S.b.P*T.S.b.w+1)%(T.S.b.P*T.S.b.w+1)) ((q*R+r)%(T.S.b.P*T.S.b.w+1))

end SqPack.O1.Tangent
