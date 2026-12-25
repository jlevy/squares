import SqPack.O1.TanCore

/-!
# The reach of a shifted row: the program

Whole numbers only, nothing is proved here.  Units as in `TanCore`: turns `m` in `2^-28`, coordinates `v` in `2^-16` ticks, reaches, offsets and shifts `e` in `2^-30` ticks;
the constant `c` in `2^-20`.  The shift comes with the sign of the side on which one looks (`-side` times the shift of the row).  `SelectorRound` proves that every number is on
the right side of the real one.
-/

namespace SqPack.O1.Tangent

/-- A lower bound of `1 / √(1 + σ²)` at the turn `m`, for any `c ≥ 0`. -/
def invZ (c m : Int) : Int := c*((237684487542793012780631851008 - c*c*(72057594037927936+m*m))/73786976294838206464)/2097152

/-- The shadow on the axis, `h (1 + σ) / √(1 + σ²)`. -/
def sideZ (h c m : Int) : Int := h*invZ c m*(268435456+m)/268435456

/-- The shadow on the diagonal, `2 h / √(1 + σ²)`. -/
def diagZ (h c m : Int) : Int := 2*h*invZ c m

/-- The steep side at the end `m` of the turn interval; `m'` is the other end. -/
def steepZ (h : Int) (t : Turn) (m m' o : Int) : Int :=
  let d := h*t.C - o
  h*t.S + (if d ≤ 0 then d*268435456/m else d*1073741824*m'/((m+m')*(m+m')))

/-- The flat and the steep side of the row `n` with the shift `e`. -/
def Axis.shiftZ (A : Axis) (h : Int) (t : Turn) (m m' n side v e : Int) : Int := match A.kind with
  | .plain => min (flatZ h t m (side*(n*1073741824 - v*16384) - e)) (steepZ h t m m' (side*(n*1073741824 - v*16384)) + e)
  | .near => if side*(n-A.base-h) = h then min (flatZ h t m (side*(n-A.base-h)*1073741824 - e) + bendZ m m' (-side*v)) (h*t.lam*m/268435456 - (-side*v)*16384 + e)
      else flatZ h t m (side*(n-A.base-h)*1073741824 - e) + bendZ m m' (-side*v)
  | .regular => flatZ h t m (side*((n-A.base-h)*1073741824 - v*16384) - e)

/-- An upper bound of the distance of the centre from the row, less the shift. -/
def Axis.farZ (A : Axis) (h m n side v e : Int) : Int := match A.kind with
  | .plain => max (side*(n*1073741824 - v*16384) - e) (-(side*(n*1073741824 - v*16384) - e))
  | .near => max (side*(n-A.base-h)*1073741824 - e - (-(-side*v*m))/16384) (-(side*(n-A.base-h)*1073741824 - e + (-side*v*m)/16384))
  | .regular => max (side*((n-A.base-h)*1073741824 - v*16384) - e) (-(side*((n-A.base-h)*1073741824 - v*16384) - e))

/-- The reach of a shifted row: the least of the four sides. -/
def Axis.rowZ (A : Axis) (h : Int) (t : Turn) (c m m' n side v e : Int) : Int :=
  min (A.shiftZ h t m m' n side v e) (min (sideZ h c m) (diagZ h c m - A.farZ h m n side v e))

/-- Is the row `n` met at all, for the corner `(m, v)` of a box whose turns end at `m1`?  Plain: the offset against the shadow on the axis; near: the outermost rows need a
centre that is far enough inside; regular: always. -/
def Axis.metZ (A : Axis) (h c m1 n side m v : Int) : Bool := match A.kind with
  | .plain => decide (max (side*(n*1073741824 - v*16384)) (-(side*(n*1073741824 - v*16384))) ≤ sideZ h c m)
  | .near => decide ((side*(n-A.base-h) = h → -side*v ≤ gapZ h m1) ∧ (side*(n-A.base-h) = -h → side*v ≤ gapZ h m1))
  | .regular => true

/-! ### The board and the test of a box -/

/-- The lines of `b` and, for columns and rows alike, the shifted rows `R` with their heights (ticks) and shifts (`2^-30` ticks, at most `M`); `J` rows at each height. -/
structure Shelf where
  b : Board
  R : Lines
  J : Nat
  M : Int
  hts : Array Int
  shs : Array Int

def Shelf.height (S : Shelf) (i : Nat) : Int := S.hts.getD i 0

def Shelf.shift (S : Shelf) (i : Nat) : Int := S.shs.getD i 0

def Shelf.shape (S : Shelf) : Bool := S.b.shape && (S.R.good && decide (S.R.ticks = S.b.P*S.b.B ∧ S.R.ticks = S.b.P*S.b.w ∧ 0 ≤ S.M))

/-- The rows that are looked at.  Any answer is allowed. -/
def Shelf.span (S : Shelf) (A : Axis) (v0 v1 : Int) : Nat × Nat :=
  let p := A.span S.b.V S.b.half v0 v1
  let u := p.1/S.b.P
  (S.J*(u-1), S.J*((p.1+p.2)/S.b.P+2-u))

/-- The rows that can be used in a box: known to the kind, and met at the four corners. -/
def Shelf.use (S : Shelf) (t : Turn) (c : Int) (A : Axis) (v0 v1 : Int) (i : Nat) : Bool :=
  (decide (i < S.R.count ∧ -S.M ≤ S.shift i ∧ S.shift i ≤ S.M) && A.sees S.b.half (S.height i)) &&
  ((A.metZ S.b.half c t.m1 (S.height i) 1 t.m0 v0 && A.metZ S.b.half c t.m1 (S.height i) 1 t.m0 v1) &&
   (A.metZ S.b.half c t.m1 (S.height i) 1 t.m1 v0 && A.metZ S.b.half c t.m1 (S.height i) 1 t.m1 v1))

def Shelf.list (S : Shelf) (t : Turn) (c : Int) (A : Axis) (v0 v1 : Int) : List Nat :=
  (List.range' (S.span A v0 v1).1 (S.span A v0 v1).2).filter (S.use t c A v0 v1)

/-- As `pickOf`, for a shifted row. -/
def Shelf.rowPick (S : Shelf) (t : Turn) (c : Int) (A : Axis) (v0 v1 z side : Int) (i : Nat) : Pick :=
  let u00 := A.rowZ S.b.half t c t.m0 t.m1 (S.height i) side v0 (-side*S.shift i)
  let u01 := A.rowZ S.b.half t c t.m0 t.m1 (S.height i) side v1 (-side*S.shift i)
  let u10 := A.rowZ S.b.half t c t.m1 t.m0 (S.height i) side v0 (-side*S.shift i)
  let u11 := A.rowZ S.b.half t c t.m1 t.m0 (S.height i) side v1 (-side*S.shift i)
  let d00 := A.rowZ S.b.half t c t.m0 t.m1 (S.height i) (-side) v0 (side*S.shift i)
  let d01 := A.rowZ S.b.half t c t.m0 t.m1 (S.height i) (-side) v1 (side*S.shift i)
  let d10 := A.rowZ S.b.half t c t.m1 t.m0 (S.height i) (-side) v0 (side*S.shift i)
  let d11 := A.rowZ S.b.half t c t.m1 t.m0 (S.height i) (-side) v1 (side*S.shift i)
  let u := u00+u01+u10+u11
  let d := d00+d01+d10+d11
  let a := ((z-d)/4294967296).toNat
  let b := min S.R.ticks (-((-(z+u))/4294967296)).toNat
  if 0 < u+d ∧ a < b then ⟨i, a, b, u00, u01, u10, u11, d00, d01, d10, d11⟩ else ⟨i, 0, 0, u00, u01, u10, u11, d00, d01, d10, d11⟩

/-- All eight corners of a box pay at least the mass 1, lines and shifted rows together. -/
def Shelf.bound (S : Shelf) (t : Turn) (c : Int) (A D : Axis) (x0 x1 y0 y1 : Int) : Bool :=
  let h := S.b.half
  let zy := D.lowZ h t.m0 y0 + D.lowZ h t.m0 y1 + D.lowZ h t.m1 y0 + D.lowZ h t.m1 y1
  let zx := A.lowZ h t.m0 x0 + A.lowZ h t.m0 x1 + A.lowZ h t.m1 x0 + A.lowZ h t.m1 x1
  let pv := picksOf (A.span S.b.V h x0 x1) (pickOf S.b.V h t A x0 x1 zy 1)
  let ph := picksOf (D.span S.b.H h y0 y1) (pickOf S.b.H h t D y0 y1 zx (-1))
  let qv := (S.list t c A x0 x1).map (S.rowPick t c A x0 x1 zy 1)
  let qh := (S.list t c D y0 y1).map (S.rowPick t c D y0 y1 zx (-1))
  let need : Int := S.b.one*1073741824
  let col := fun (y m : Int) (u d : Pick → Int) => let z0 := D.lowZ h m y; let z1 := D.highZ h m y
    lineSum S.b.V (fun q => z0 + u q) (fun q => z1 - d q) pv + lineSum S.R (fun q => z0 + u q) (fun q => z1 - d q) qv
  let row := fun (x m : Int) (u d : Pick → Int) => let z0 := A.lowZ h m x; let z1 := A.highZ h m x
    lineSum S.b.H (fun q => z0 + u q) (fun q => z1 - d q) ph + lineSum S.R (fun q => z0 + u q) (fun q => z1 - d q) qh
  ((t.ok && decide (0 ≤ c)) && decide (A.kind = .plain ∨ D.kind = .plain → 0 < t.m0)) && (picksOk S.b.V A h pv && picksOk S.b.H D h ph) &&
  ((decide (need ≤ col y0 t.m0 Pick.u00 Pick.d00 + row x0 t.m0 Pick.u00 Pick.d00) && decide (need ≤ col y1 t.m0 Pick.u00 Pick.d00 + row x0 t.m0 Pick.u01 Pick.d01)) &&
   (decide (need ≤ col y0 t.m0 Pick.u01 Pick.d01 + row x1 t.m0 Pick.u00 Pick.d00) && decide (need ≤ col y1 t.m0 Pick.u01 Pick.d01 + row x1 t.m0 Pick.u01 Pick.d01)) &&
   ((decide (need ≤ col y0 t.m1 Pick.u10 Pick.d10 + row x0 t.m1 Pick.u10 Pick.d10) && decide (need ≤ col y1 t.m1 Pick.u10 Pick.d10 + row x0 t.m1 Pick.u11 Pick.d11)) &&
    (decide (need ≤ col y0 t.m1 Pick.u11 Pick.d11 + row x1 t.m1 Pick.u10 Pick.d10) && decide (need ≤ col y1 t.m1 Pick.u11 Pick.d11 + row x1 t.m1 Pick.u11 Pick.d11))))

/-! ### The search and the roots: one quarter of the centres of a square board -/

/-- A good constant for `invZ` on the turns from `m0` to `m1`.  Nothing is proved about it: any number from 0 on is allowed. -/
def midC (m0 m1 : Int) : Int := ((562949953421312/(root (288230376151711744+(m0+m1).toNat*(m0+m1).toNat)+1) : Nat) : Int)

def Shelf.solve (S : Shelf) (edge : Int) (A D : Axis) : Nat → Int → Int → Int × Int → Int × Int → Bool
  | 0, _, _, _, _ => false
  | fuel+1, m0, m1, x, y =>
    let u := A.cut S.b.half edge ((S.b.P*S.b.w : Nat) : Int) m0 m1 x
    let v := D.cut S.b.half edge ((S.b.P*S.b.w : Nat) : Int) m0 m1 y
    if u.2 < u.1 ∨ v.2 < v.1 then true
    else if S.bound (turnOf m0 m1) (midC m0 m1) A D u.1 u.2 v.1 v.2 = true then true
    else match pick S.b.P A D m0 m1 u v with
      | 0 => S.solve edge A D fuel m0 ((m0+m1)/2) u v && S.solve edge A D fuel ((m0+m1)/2) m1 u v
      | 1 => S.solve edge A D fuel m0 m1 (u.1, (u.1+u.2)/2) v && S.solve edge A D fuel m0 m1 ((u.1+u.2)/2, u.2) v
      | 2 => S.solve edge A D fuel m0 m1 u (v.1, (v.1+v.2)/2) && S.solve edge A D fuel m0 m1 u ((v.1+v.2)/2, v.2)
      | _ => false

/-- The axes of one coordinate from 0 to the middle of the board. -/
def Shelf.halfAxes (S : Shelf) (p : Plan) (k : Nat) : List Axis := axes (decide (k < p.scaled)) (S.b.P/2*S.b.w) (S.b.P/2*S.b.w-S.b.P/2)

/-- All roots of the band `k` whose first coordinate is the axis number `i`. -/
def Shelf.task (S : Shelf) (p : Plan) (k i : Nat) : Bool :=
  match (S.halfAxes p k)[i]? with
  | none => true
  | some A => (S.halfAxes p k).all fun D =>
      S.solve p.edge A D p.fuel ((k*1048576 : Nat) : Int) (((k+1)*1048576 : Nat) : Int) (A.start p.edge) (D.start p.edge)

/-- The part `r` of `R` parts of all roots. -/
def Shelf.part (S : Shelf) (p : Plan) (R r : Nat) : Bool := (List.range (256*(S.b.P*S.b.w+1)/R+1)).all fun q =>
  decide (256 ≤ (q*R+r)/(S.b.P*S.b.w+1)) || S.task p ((q*R+r)/(S.b.P*S.b.w+1)) ((q*R+r)%(S.b.P*S.b.w+1))

/-! ### The tests that need no search -/

/-- The board is unchanged by the symmetries of the square; the shifted row `i` seen from above is the row `count - 1 - i`. -/
def Shelf.even (S : Shelf) : Bool := decide (S.b.w = S.b.B) &&
  (((List.range (S.b.P*S.b.w+1)).all fun i => (List.range (S.b.P*S.b.w)).all fun t =>
    decide (S.b.V.mass i t = S.b.H.mass i t ∧ S.b.H.mass (S.b.P*S.b.w-i) t = S.b.H.mass i t ∧ S.b.H.mass i (S.b.P*S.b.w-1-t) = S.b.H.mass i t)) &&
  ((List.range S.R.count).all fun i =>
    decide (S.height (S.R.count-1-i) = ((S.b.P*S.b.w : Nat) : Int) - S.height i ∧ S.shift (S.R.count-1-i) = -S.shift i) &&
    (List.range (S.b.P*S.b.w)).all fun t => decide (S.R.mass (S.R.count-1-i) t = S.R.mass i t ∧ S.R.mass i (S.b.P*S.b.w-1-t) = S.R.mass i t)))

/-- The board weighs less than `w² - d` unit squares. -/
def Shelf.light (S : Shelf) (d : Nat) : Bool := decide (
  (total (fun i => total (fun t => S.b.V.mass i t) (S.b.P*S.b.B)) S.b.V.count + total (fun i => total (fun t => S.R.mass i t) (S.b.P*S.b.B)) S.R.count) +
  (total (fun j => total (fun t => S.b.H.mass j t) (S.b.P*S.b.w)) S.b.H.count + total (fun j => total (fun t => S.R.mass j t) (S.b.P*S.b.w)) S.R.count) <
  (S.b.w*S.b.w-d)*S.b.one)

/-- The near strips are wide enough for all shifts and do not meet. -/
def Shelf.fits (S : Shelf) (p : Plan) : Bool := decide (1 ≤ p.scaled ∧ 0 ≤ p.edge ∧ S.b.half*1073741824 + S.b.half*p.scaled*4194304 + S.M ≤ p.edge*16384 ∧
  p.scaled*(p.edge*16384 + (S.b.half*1073741824 + S.b.half*p.scaled*4194304 + S.M)) ≤ 274877906944)

def Shelf.ready (S : Shelf) (p : Plan) (d : Nat) : Bool := (S.shape && S.even) && (S.light d && S.fits p)

end SqPack.O1.Tangent
