import SqPack.O1.SelectorFastCore
import SqPack.O1.SelectorTwoCore

/-!
# Rows with two shift functions: the program with the shadows computed once a box

`SelectorFastCore` for the rows of a `Shelf3` (`SelectorTwoCore`): `shadeOf` gives the tile's shadows once for each of the two turns of a box, every row reads them.  Nothing else is changed and nothing is proved here;
`SelectorTwoFast` proves that the answers are the same (`Shelf3.partF_eq`).

Device: the directional selectors of Joost de Winter and Hakan Karakus.
-/

namespace SqPack.O1.Tangent

/-- `Axis.rowZ3` with the shadows given. -/
def Axis.rowF3 (A : Axis) (h : Int) (t : Turn) (k : Int) (low : Bool) (w : Shades) (m m' n side v : Int) (x y : Bend) : Int :=
  if (x.f = 0 ∧ x.q = 0) ∧ (y.f = 0 ∧ y.q = 0) ∧ x.e = y.e then min (A.shiftZ h t m m' n side v x.e) (min w.side (w.diag - A.farZ h m n side v x.e))
  else
    let lo := A.offLowZ h m n side v
    let hi := A.offHighZ h m n side v
    min (A.shiftZ2 h t m m' n side v (x.F0 low) (x.F1 low k) (y.Q0 low) (y.Q1 low k))
      (min (min w.side (min (w.diag + (lo - x.e)) (w.diag - (hi - y.e))))
        (min (min ((w.out + (lo - x.far k))/k) ((w.inn - (hi - y.far k))/k)) (min (w.inn + k*lo - x.high k) (w.out - k*hi + y.high k))))

/-- `Shelf3.use` with the shadows on the axis at the two turns given. -/
def Shelf3.useF (T : Shelf3) (t : Turn) (A : Axis) (v0 v1 s0 s1 : Int) (i : Nat) : Bool :=
  ((decide (i < T.S.R.count ∧ -T.S.M ≤ T.S.shift i ∧ T.S.shift i ≤ T.S.M) && A.sees T.S.b.half (T.S.height i)) &&
    ((A.metF T.S.b.half t.m1 (T.S.height i) 1 v0 s0 && A.metF T.S.b.half t.m1 (T.S.height i) 1 v1 s0) &&
     (A.metF T.S.b.half t.m1 (T.S.height i) 1 v0 s1 && A.metF T.S.b.half t.m1 (T.S.height i) 1 v1 s1))) &&
  decide ((-T.S.M ≤ (T.bend i).high T.ray ∧ (T.bend i).high T.ray ≤ T.S.M) ∧ (-T.S.M ≤ (T.dneb i).e ∧ (T.dneb i).e ≤ T.S.M) ∧ (-T.S.M ≤ (T.dneb i).high T.ray ∧ (T.dneb i).high T.ray ≤ T.S.M))

def Shelf3.listF (T : Shelf3) (t : Turn) (A : Axis) (v0 v1 s0 s1 : Int) : List Nat :=
  (List.range' (T.S.span A v0 v1).1 (T.S.span A v0 v1).2).filter (T.useF t A v0 v1 s0 s1)

/-- `Shelf3.rowPick` with the shadows at the two turns given. -/
def Shelf3.rowPickF (T : Shelf3) (t : Turn) (A : Axis) (v0 v1 z side : Int) (low : Bool) (w0 w1 : Shades) (x y : Bend) (i : Nat) : Pick :=
  let n := T.S.height i
  let x0 := x.times (-side)
  let y0 := y.times (-side)
  let x1 := x.times side
  let y1 := y.times side
  let u00 := A.rowF3 T.S.b.half t T.ray low w0 t.m0 t.m1 n side v0 x0 y0
  let u01 := A.rowF3 T.S.b.half t T.ray low w0 t.m0 t.m1 n side v1 x0 y0
  let u10 := A.rowF3 T.S.b.half t T.ray low w1 t.m1 t.m0 n side v0 x0 y0
  let u11 := A.rowF3 T.S.b.half t T.ray low w1 t.m1 t.m0 n side v1 x0 y0
  let d00 := A.rowF3 T.S.b.half t T.ray low w0 t.m0 t.m1 n (-side) v0 x1 y1
  let d01 := A.rowF3 T.S.b.half t T.ray low w0 t.m0 t.m1 n (-side) v1 x1 y1
  let d10 := A.rowF3 T.S.b.half t T.ray low w1 t.m1 t.m0 n (-side) v0 x1 y1
  let d11 := A.rowF3 T.S.b.half t T.ray low w1 t.m1 t.m0 n (-side) v1 x1 y1
  let u := u00+u01+u10+u11
  let d := d00+d01+d10+d11
  let a := ((z-d)/4294967296).toNat
  let b := min T.S.R.ticks (-((-(z+u))/4294967296)).toNat
  if 0 < u+d ∧ a < b then ⟨i, a, b, u00, u01, u10, u11, d00, d01, d10, d11⟩ else ⟨i, 0, 0, u00, u01, u10, u11, d00, d01, d10, d11⟩

def Shelf3.colPickF (T : Shelf3) (t : Turn) (A : Axis) (v0 v1 z : Int) (low : Bool) (w0 w1 : Shades) (i : Nat) : Pick := T.rowPickF t A v0 v1 z 1 low w0 w1 (T.dneb i) (T.bend i) i

def Shelf3.linePickF (T : Shelf3) (t : Turn) (A : Axis) (v0 v1 z : Int) (low : Bool) (w0 w1 : Shades) (i : Nat) : Pick := T.rowPickF t A v0 v1 z (-1) low w0 w1 (T.bend i) (T.dneb i) i

/-- `Shelf3.bound` with the shadows computed once for each of the two turns. -/
def Shelf3.boundF (T : Shelf3) (t : Turn) (c : Int) (A D : Axis) (x0 x1 y0 y1 : Int) : Bool :=
  let h := T.S.b.half
  let low := T.low t
  let w0 := shadeOf h c T.ray low t.m0
  let w1 := shadeOf h c T.ray low t.m1
  let zy := D.lowZ h t.m0 y0 + D.lowZ h t.m0 y1 + D.lowZ h t.m1 y0 + D.lowZ h t.m1 y1
  let zx := A.lowZ h t.m0 x0 + A.lowZ h t.m0 x1 + A.lowZ h t.m1 x0 + A.lowZ h t.m1 x1
  let pv := picksOf (A.span T.S.b.V h x0 x1) (pickOf T.S.b.V h t A x0 x1 zy 1)
  let ph := picksOf (D.span T.S.b.H h y0 y1) (pickOf T.S.b.H h t D y0 y1 zx (-1))
  let qv := (T.listF t A x0 x1 w0.side w1.side).map (T.colPickF t A x0 x1 zy low w0 w1)
  let qh := (T.listF t D y0 y1 w0.side w1.side).map (T.linePickF t D y0 y1 zx low w0 w1)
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

def Shelf3.solveF (T : Shelf3) (edge : Int) (A D : Axis) : Nat → Int → Int → Int × Int → Int × Int → Bool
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

def Shelf3.singleF (T : Shelf3) (p : Plan) (k i j : Nat) : Bool :=
  match (T.S.halfAxes p k)[i]? with
  | none => true
  | some A => match (T.S.halfAxes p k)[j]? with
    | none => true
    | some D => T.solveF p.edge A D p.fuel ((k*1048576 : Nat) : Int) (((k+1)*1048576 : Nat) : Int) (A.start p.edge) (D.start p.edge)

/-- The part `r` of `R` parts of the roots, numbered as in `Shelf3.partQ`. -/
def Shelf3.partF (T : Shelf3) (p : Plan) (R r : Nat) : Bool := (List.range (256*((T.S.b.P*T.S.b.w+1)*(T.S.b.P*T.S.b.w+1))/R+1)).all fun q =>
  decide (256 ≤ (q*R+r)/(T.S.b.P*T.S.b.w+1)/(T.S.b.P*T.S.b.w+1)) ||
    T.singleF p ((q*R+r)/(T.S.b.P*T.S.b.w+1)/(T.S.b.P*T.S.b.w+1)) ((q*R+r)/(T.S.b.P*T.S.b.w+1)%(T.S.b.P*T.S.b.w+1)) ((q*R+r)%(T.S.b.P*T.S.b.w+1))

end SqPack.O1.Tangent
