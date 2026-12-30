import SqPack.O1.SelectorTwoFastCore

/-!
# Rows with two shift functions: the test of a box in machine words

Nothing is proved here.  `Shelf3.boundF` counts in `2^-30` ticks with `Int`; almost every number is beyond `2^31`, where Lean keeps an `Int` as a big number on the heap.  This is the same test in `Int64`:

* positions, reaches and shifts are counted in `2^-26` ticks, every reach is rounded DOWN (so it is at most a sixteenth of the exact number), every upper end likewise and every lower end UP;
* the payments are sums and products only, computed modulo `2^64`; the masses of all windows are added up exactly in `Nat` (`Acc.mass`), and with the two cuts of the window in `Acc.add` (no end of a corner lies
  more than two ticks inside the window) this sum bounds every payment, so the numbers modulo `2^64` are the true ones;
* the constants of a turn are computed in `Int` and tested before they become words.

The windows need not be those of `Shelf3.boundF`: any window is allowed.  `SelectorFair` proves that fair numbers are enough, `SelectorWord` that these numbers are fair.

Device: the directional selectors of Joost de Winter and Hakan Karakus.
-/

namespace SqPack.O1.Tangent

/-- At most `2^33` in absolute value. -/
@[inline] def small (x : Int) : Bool := decide (-8589934592 ≤ x ∧ x ≤ 8589934592)

/-- At most `2^40` in absolute value. -/
@[inline] def large (x : Int) : Bool := decide (-1099511627776 ≤ x ∧ x ≤ 1099511627776)

/-- The constants of one end `m` of the turn interval (the other end is `m'`), in `2^-26` ticks; `dn`, `up` are the two slopes of the steep side times `2^s`; `q1`, `q2` belong to the square of the turn. -/
structure TurnW where
  m : Int64
  C : Int64
  S : Int64
  dn : Int64
  up : Int64
  s : Int64
  q1 : Int64
  q2 : Int64
  lam : Int64
  side : Int64
  diag : Int64
  out : Int64
  inn : Int64
  ok : Bool

def turnW (h : Int) (t : Turn) (m m' : Int) (w : Shades) : TurnW :=
  let s := Nat.log2 m.toNat - 1
  let C := h*t.C/16
  let S := h*t.S/16
  let dn := -(-((2^(28+s) : Nat) : Int)/m)
  let up := ((2^(30+s) : Nat) : Int)*m'/((m+m')*(m+m'))
  let q1 := (4*(m*m) - (m-m')*(m-m'))/4194304
  let q2 := -(-(4*(m*m))/4194304)
  let lam := h*t.lam*m/268435456/16
  let side := w.side/16
  let diag := w.diag/16
  let out := w.out/16
  let inn := w.inn/16
  ⟨Int64.ofInt m, Int64.ofInt C, Int64.ofInt S, Int64.ofInt dn, Int64.ofInt up, Int64.ofNat s, Int64.ofInt q1, Int64.ofInt q2, Int64.ofInt lam, Int64.ofInt side, Int64.ofInt diag, Int64.ofInt out, Int64.ofInt inn,
    decide (s < 64) && (small C && small S && small lam && small side && small diag && large out && large inn) &&
      decide (0 ≤ m ∧ m ≤ 268435456 ∧ 0 ≤ dn ∧ dn ≤ 268435456 ∧ 0 ≤ up ∧ up ≤ 268435456 ∧ -68719476736 ≤ q1 ∧ q1 ≤ 68719476736 ∧ 0 ≤ q2 ∧ q2 ≤ 68719476736)⟩

/-- One end `v` of a coordinate at one end of the turn, seen from one side: `K0`, `K1` for the flat side, `Kd` for the steep side of the plain kind, `N0` for that of the near kind (it counts on the line `star` only),
`L0`, `H0` for the distance of the centre from below and from above. -/
structure EndW where
  K0 : Int64
  K1 : Int64
  Kd : Int64
  N0 : Int64
  star : Int64
  L0 : Int64
  H0 : Int64

/-- `mid` = the number of the middle line of a scaled kind. -/
def endW (kind : Kind) (half mid : Int64) (t : TurnW) (s v : Int64) : EndW := match kind with
  | .plain => ⟨t.C, t.S - s*(v*1024), t.C + s*(v*1024), 0, 0, -(s*(v*1024)), -(s*(v*1024))⟩
  | .near =>
    let psi := -(s*v)
    let c := s*(mid*67108864)
    ⟨t.C + (if 0 < psi then (psi*t.q1) >>> 26 else (psi*t.q2) >>> 26), t.S - c, 0, t.lam - psi*1024, mid + s*half, -c + ((psi*t.m) >>> 18), -c - ((-(psi*t.m)) >>> 18)⟩
  | .regular =>
    let c := s*(mid*67108864 + v*1024)
    ⟨t.C, t.S - c, 0, 0, 0, -c, -c⟩

/-- A shifted row: its height `n` in ticks, and sums of the height with the values of its shift functions. -/
structure RowW where
  n : Int64
  A1 : Int64
  F0 : Int64
  B0 : Int64
  Q1 : Int64
  Ex : Int64
  Ey : Int64
  Gx : Int64
  Gy : Int64
  Jx : Int64
  Jy : Int64
  bent : Bool
  good : Bool
  start : Nat
deriving Inhabited

/-- The row `i` for turns below (`low`) or above `1/ray`, as a column (`col`) or as a row. -/
def Shelf3.rowW (T : Shelf3) (low col : Bool) (i : Nat) : RowW :=
  let n := T.S.height i
  let x := if col then T.dneb i else T.bend i
  let y := if col then T.bend i else T.dneb i
  let k : Int := T.ray
  let N := n*1073741824
  let z := fun (v : Int) => Int64.ofInt (v/16)
  ⟨Int64.ofInt n, z (N + x.F1 low k), z (x.F0 low), z (N + y.Q0 low), z (y.Q1 low k), z (N + x.e), z (N + y.e), z (N + x.far k), z (N + y.far k), z (k*N + x.high k), z (k*N + y.high k),
    !decide ((x.f = 0 ∧ x.q = 0) ∧ (y.f = 0 ∧ y.q = 0) ∧ x.e = y.e),
    decide ((i < T.S.R.count ∧ 0 ≤ n ∧ n ≤ 1023) ∧ (-T.S.M ≤ (T.bend i).e ∧ (T.bend i).e ≤ T.S.M) ∧ (-T.S.M ≤ (T.bend i).high k ∧ (T.bend i).high k ≤ T.S.M) ∧ (-T.S.M ≤ (T.dneb i).e ∧ (T.dneb i).e ≤ T.S.M) ∧
      (-T.S.M ≤ (T.dneb i).high k ∧ (T.dneb i).high k ≤ T.S.M)) &&
    decide ((x.e % 16 = 0 ∧ x.f % 16 = 0 ∧ x.q % 16 = 0) ∧ (y.e % 16 = 0 ∧ y.f % 16 = 0 ∧ y.q % 16 = 0) ∧ (-17179869184 ≤ x.f ∧ x.f ≤ 17179869184) ∧ (-17179869184 ≤ y.q ∧ y.q ≤ 17179869184) ∧
      (-17179869184 ≤ x.far k ∧ x.far k ≤ 17179869184) ∧ (-17179869184 ≤ y.far k ∧ y.far k ≤ 17179869184)),
    i*(T.S.R.ticks+1)⟩

/-- The rows in the four forms, and the tests that do not depend on a box. -/
structure Words where
  good : Bool
  ks : Int64
  k : Int64
  colLow : Array RowW
  colHigh : Array RowW
  rowLow : Array RowW
  rowHigh : Array RowW

def Shelf3.words (T : Shelf3) : Words :=
  let tab := fun (low col : Bool) => ((List.range T.S.R.count).map (T.rowW low col)).toArray
  ⟨decide ((1 ≤ T.S.b.half ∧ T.S.b.half ≤ 32) ∧ (T.ray = 2^Nat.log2 T.ray ∧ 2 ≤ T.ray ∧ T.ray ≤ 64) ∧ (0 ≤ T.S.M ∧ T.S.M ≤ 17179869184) ∧ T.S.b.P*T.S.b.w ≤ 1022 ∧ T.S.b.one ≤ 34359738368),
    Int64.ofNat (Nat.log2 T.ray), Int64.ofNat T.ray, tab true true, tab false true, tab true false, tab false false⟩

/-- One direction of a box: the ends for the reach upwards (`u`, first figure: the turn, second: the coordinate) and downwards (`d`), and the two ends of the other coordinate (`l` from below, `g` from above; first
figure: the turn). -/
structure FamW where
  kind : Kind
  t0 : TurnW
  t1 : TurnW
  u00 : EndW
  u01 : EndW
  u10 : EndW
  u11 : EndW
  d00 : EndW
  d01 : EndW
  d10 : EndW
  d11 : EndW
  su : Int64
  sd : Int64
  l00 : Int64
  l01 : Int64
  l10 : Int64
  l11 : Int64
  g00 : Int64
  g01 : Int64
  g10 : Int64
  g11 : Int64
  lm0 : Int64
  lm1 : Int64
  gm0 : Int64
  gm1 : Int64
  zt : Int64
  ticks : Int64
  /-- The heights of the shifted rows that are met. -/
  lo : Int64
  hi : Int64
  /-- The lines that are looked at. -/
  lo' : Int64
  hi' : Int64
  ks : Int64
  k : Int64
  ok : Bool

/-- The heights that `Shelf.use` allows on an axis, and the lines whose reach the kind knows. -/
def Axis.heights (A : Axis) (h : Int) (m1 : Int) (v0 v1 s0 s1 : Int) : (Int × Int) × (Int × Int) := match A.kind with
  | .plain => ((-((-(max v0 v1*1024 - min (s0/16) (s1/16)))/67108864), (min v0 v1*1024 + min (s0/16) (s1/16))/67108864), (-((-(max v0 v1*1024 - 2147483648))/67108864), (min v0 v1*1024 + 2147483648)/67108864))
  | .near => ((if v0 ≤ gapZ h m1 ∧ v1 ≤ gapZ h m1 then A.base else A.base+1, if -v0 ≤ gapZ h m1 ∧ -v1 ≤ gapZ h m1 then A.base+2*h else A.base+2*h-1), (A.base, A.base+2*h))
  | .regular => ((A.base+1, A.base+2*h), (A.base+1, A.base+2*h))

/-- The ends `v0`, `v1` are in the range of the kind. -/
def Axis.near2 (A : Axis) (v0 v1 : Int) : Bool := decide (0 ≤ A.base ∧ A.base ≤ 1023) && match A.kind with
  | .plain => decide ((-134217728 ≤ v0 ∧ v0 ≤ 134217728) ∧ (-134217728 ≤ v1 ∧ v1 ≤ 134217728))
  | _ => decide ((-4194304 ≤ v0 ∧ v0 ≤ 4194304) ∧ (-4194304 ≤ v1 ∧ v1 ≤ 4194304))

def famW (h : Int) (t : Turn) (t0 t1 : TurnW) (s0 s1 : Int) (W : Words) (ticks : Nat) (A : Axis) (v0 v1 : Int) (D : Axis) (y0 y1 : Int) (side : Int64) : FamW :=
  let half := Int64.ofInt h
  let mid := Int64.ofInt (A.base+h)
  let a0 := Int64.ofInt v0
  let a1 := Int64.ofInt v1
  let l00 := D.lowZ h t.m0 y0/16
  let l01 := D.lowZ h t.m0 y1/16
  let l10 := D.lowZ h t.m1 y0/16
  let l11 := D.lowZ h t.m1 y1/16
  let g00 := -(-D.highZ h t.m0 y0/16)
  let g01 := -(-D.highZ h t.m0 y1/16)
  let g10 := -(-D.highZ h t.m1 y0/16)
  let g11 := -(-D.highZ h t.m1 y1/16)
  let z := A.heights h t.m1 v0 v1 s0 s1
  let big := fun (x : Int) => decide (-137438953472 ≤ x ∧ x ≤ 137438953472)
  let L00 := Int64.ofInt l00
  let L01 := Int64.ofInt l01
  let L10 := Int64.ofInt l10
  let L11 := Int64.ofInt l11
  let G00 := Int64.ofInt g00
  let G01 := Int64.ofInt g01
  let G10 := Int64.ofInt g10
  let G11 := Int64.ofInt g11
  ⟨A.kind, t0, t1, endW A.kind half mid t0 side a0, endW A.kind half mid t0 side a1, endW A.kind half mid t1 side a0, endW A.kind half mid t1 side a1,
    endW A.kind half mid t0 (-side) a0, endW A.kind half mid t0 (-side) a1, endW A.kind half mid t1 (-side) a0, endW A.kind half mid t1 (-side) a1, side, -side,
    L00, L01, L10, L11, G00, G01, G10, G11, min L00 L01, min L10 L11, max G00 G01, max G10 G11, L00 + L01 + (L10 + L11), Int64.ofNat ticks,
    Int64.ofInt z.1.1, Int64.ofInt z.1.2, Int64.ofInt z.2.1, Int64.ofInt z.2.2, W.ks, W.k,
    A.near2 v0 v1 && (big l00 && big l01 && big l10 && big l11) && (big g00 && big g01 && big g10 && big g11) && (big z.1.1 && big z.1.2 && big z.2.1 && big z.2.2) && decide (ticks ≤ 1023)⟩

/-! ### The reach of a row -/

/-- The steep side of the plain kind. -/
@[inline] def TurnW.steep (t : TurnW) (d : Int64) : Int64 := if d ≤ 0 then (d*t.dn) >>> t.s else (d*t.up) >>> t.s

/-- The flat and the steep side of a row at the height `n`. -/
@[inline] def shiftW (kind : Kind) (t : TurnW) (e : EndW) (s n A1 F0 B0 Q1 : Int64) : Int64 := match kind with
  | .plain => min (e.K0 + s*F0 + (((s*A1 + e.K1)*t.m) >>> 28)) (t.S + t.steep (e.Kd - s*B0) - s*Q1)
  | .near => if n = e.star then min (e.K0 + s*F0 + (((s*A1 + e.K1)*t.m) >>> 28)) (e.N0 - s*Q1) else e.K0 + s*F0 + (((s*A1 + e.K1)*t.m) >>> 28)
  | .regular => e.K0 + s*F0 + (((s*A1 + e.K1)*t.m) >>> 28)

/-- **The reach of a shifted row**: the least of its sides. -/
def reachW (kind : Kind) (t : TurnW) (e : EndW) (ks k s : Int64) (r : RowW) : Int64 :=
  let a := min (shiftW kind t e s r.n r.A1 r.F0 r.B0 r.Q1) (min t.side (min (t.diag + e.L0 + s*r.Ex) (t.diag - e.H0 - s*r.Ey)))
  if r.bent then min a (min (min ((t.out + e.L0 + s*r.Gx) >>> ks) ((t.inn - e.H0 - s*r.Gy) >>> ks)) (min (t.inn + k*e.L0 + s*r.Jx) (t.out - k*e.H0 - s*r.Jy))) else a

/-- The reach of a line. -/
def reachL (kind : Kind) (t : TurnW) (e : EndW) (s n : Int64) : Int64 := shiftW kind t e s n (n*67108864) 0 (n*67108864) 0

/-! ### What the ticks of a window pay -/

@[inline] def clampW (a b x : Int64) : Int64 := if x ≤ a then a else if b ≤ x then b else x

/-- An entry of a table of sums. -/
@[inline] def readW (s : Array Nat) (o : Nat) (x : Int64) : Int64 := Int64.ofNat (s.getD (o + x.toUInt64.toNat) 0)

/-- What the ticks from `a` to `b` pay between `dn` and `up` (`2^-26` ticks), modulo `2^64`; `a0`, `b0`, `c1` are read before. -/
def payW (s0 s1 : Array Nat) (o : Nat) (a b a0 b0 c1 up dn : Int64) : Int64 :=
  let r := clampW a b (up >>> 26)
  let q := clampW a b (-((-dn) >>> 26))
  let ar := readW s0 o r
  (readW s1 o r + ar + readW s1 o q - c1)*67108864 + up*(b0 - ar) - dn*(readW s0 o q - a0)

/-- The payments at the eight corners of a box (first figure: the turn, second: the coordinate of the direction, third: the other coordinate), and the mass of all windows. -/
structure Acc where
  p000 : Int64
  p001 : Int64
  p010 : Int64
  p011 : Int64
  p100 : Int64
  p101 : Int64
  p110 : Int64
  p111 : Int64
  mass : Nat

/-- One more row, with its reaches at the four ends. -/
def Acc.add (c : Acc) (F : FamW) (s0 s1 : Array Nat) (o : Nat) (u00 u01 u10 u11 d00 d01 d10 d11 : Int64) : Acc :=
  let su : Int64 := u00 + u01 + (u10 + u11)
  let sd : Int64 := d00 + d01 + (d10 + d11)
  let low : Int64 := min (F.lm0 + min u00 u01) (F.lm1 + min u10 u11)
  let top : Int64 := max (F.gm0 - min d00 d01) (F.gm1 - min d10 d11)
  let a : Int64 := max 0 (max ((F.zt - sd) >>> 28) (-((-top) >>> 26) - 2))
  let b : Int64 := min F.ticks (min (-((-(F.zt + su)) >>> 28)) ((low >>> 26) + 2))
  if 0 < su + sd then
    if a < b then
      let a0 := readW s0 o a
      let b0 := readW s0 o b
      let c1 := readW s1 o a + a0 + readW s1 o b
      ⟨c.p000 + payW s0 s1 o a b a0 b0 c1 (F.l00 + u00) (F.g00 - d00), c.p001 + payW s0 s1 o a b a0 b0 c1 (F.l01 + u00) (F.g01 - d00),
       c.p010 + payW s0 s1 o a b a0 b0 c1 (F.l00 + u01) (F.g00 - d01), c.p011 + payW s0 s1 o a b a0 b0 c1 (F.l01 + u01) (F.g01 - d01),
       c.p100 + payW s0 s1 o a b a0 b0 c1 (F.l10 + u10) (F.g10 - d10), c.p101 + payW s0 s1 o a b a0 b0 c1 (F.l11 + u10) (F.g11 - d10),
       c.p110 + payW s0 s1 o a b a0 b0 c1 (F.l10 + u11) (F.g10 - d11), c.p111 + payW s0 s1 o a b a0 b0 c1 (F.l11 + u11) (F.g11 - d11),
       c.mass + (s0.getD (o + b.toUInt64.toNat) 0 - s0.getD (o + a.toUInt64.toNat) 0)⟩
    else c
  else c

/-- The line `n`. -/
def FamW.line (F : FamW) (L : Lines) (n : Nat) (c : Acc) : Acc :=
  let z := Int64.ofNat n
  if F.lo' ≤ z then if z ≤ F.hi' then if n < L.count then
    c.add F L.s0 L.s1 (n*(L.ticks+1)) (reachL F.kind F.t0 F.u00 F.su z) (reachL F.kind F.t0 F.u01 F.su z) (reachL F.kind F.t1 F.u10 F.su z) (reachL F.kind F.t1 F.u11 F.su z)
      (reachL F.kind F.t0 F.d00 F.sd z) (reachL F.kind F.t0 F.d01 F.sd z) (reachL F.kind F.t1 F.d10 F.sd z) (reachL F.kind F.t1 F.d11 F.sd z)
  else c else c else c

/-- The shifted row `r`. -/
def FamW.row (F : FamW) (L : Lines) (r : RowW) (c : Acc) : Acc :=
  if F.lo ≤ r.n then if r.n ≤ F.hi then if r.good then
    c.add F L.s0 L.s1 r.start (reachW F.kind F.t0 F.u00 F.ks F.k F.su r) (reachW F.kind F.t0 F.u01 F.ks F.k F.su r) (reachW F.kind F.t1 F.u10 F.ks F.k F.su r) (reachW F.kind F.t1 F.u11 F.ks F.k F.su r)
      (reachW F.kind F.t0 F.d00 F.ks F.k F.sd r) (reachW F.kind F.t0 F.d01 F.ks F.k F.sd r) (reachW F.kind F.t1 F.d10 F.ks F.k F.sd r) (reachW F.kind F.t1 F.d11 F.ks F.k F.sd r)
  else c else c else c

def FamW.lines (F : FamW) (L : Lines) : Nat → Nat → Acc → Acc
  | 0, _, c => c
  | j+1, n, c => F.lines L j (n+1) (F.line L n c)

def FamW.rows (F : FamW) (L : Lines) (tab : Array RowW) : Nat → Nat → Acc → Acc
  | 0, _, c => c
  | j+1, i, c => F.rows L tab j (i+1) (F.row L (tab.getD i default) c)

/-- The two coordinates change places. -/
def Acc.swap (c : Acc) : Acc := ⟨c.p000, c.p010, c.p001, c.p011, c.p100, c.p110, c.p101, c.p111, c.mass⟩

/-- Every corner is paid `need`, and no payment has left the range. -/
def Acc.paid (c : Acc) (need : Int64) : Bool := decide (c.mass < 34359738368) && (decide (need ≤ c.p000) && decide (need ≤ c.p001) && (decide (need ≤ c.p010) && decide (need ≤ c.p011)) &&
  (decide (need ≤ c.p100) && decide (need ≤ c.p101) && (decide (need ≤ c.p110) && decide (need ≤ c.p111))))

/-- **All eight corners of a box pay at least the mass 1**: the test in words. -/
def Shelf3.boundW (T : Shelf3) (W : Words) (t : Turn) (c : Int) (A D : Axis) (x0 x1 y0 y1 : Int) : Bool :=
  let h := T.S.b.half
  let low := T.low t
  let w0 := shadeOf h c T.ray low t.m0
  let w1 := shadeOf h c T.ray low t.m1
  let t0 := turnW h t t.m0 t.m1 w0
  let t1 := turnW h t t.m1 t.m0 w1
  let V := famW h t t0 t1 w0.side w1.side W (T.S.b.P*T.S.b.w) A x0 x1 D y0 y1 1
  let H := famW h t t0 t1 w0.side w1.side W (T.S.b.P*T.S.b.w) D y0 y1 A x0 x1 (-1)
  if (((t.ok && decide (0 ≤ c)) && decide (A.kind = .plain ∨ D.kind = .plain → 1048576 ≤ t.m0)) && T.zone t A D) && ((t0.ok && t1.ok) && (V.ok && H.ok)) then
    let sv := A.span T.S.b.V h x0 x1
    let sh := D.span T.S.b.H h y0 y1
    let rv := T.S.span A x0 x1
    let rh := T.S.span D y0 y1
    if sv.1+sv.2 ≤ T.S.b.V.count ∧ sh.1+sh.2 ≤ T.S.b.H.count then
    let p := V.rows T.S.R (if low then W.colLow else W.colHigh) rv.2 rv.1 (V.lines T.S.b.V sv.2 sv.1 ⟨0, 0, 0, 0, 0, 0, 0, 0, 0⟩)
    (H.rows T.S.R (if low then W.rowLow else W.rowHigh) rh.2 rh.1 (H.lines T.S.b.H sh.2 sh.1 p.swap)).paid (Int64.ofNat (T.S.b.one*67108864))
    else false
  else false

/-! ### The search -/

def Shelf3.solveW (T : Shelf3) (W : Words) (edge : Int) (A D : Axis) : Nat → Int → Int → Int × Int → Int × Int → Bool
  | 0, _, _, _, _ => false
  | fuel+1, m0, m1, x, y =>
    let u := A.cut T.S.b.half edge ((T.S.b.P*T.S.b.w : Nat) : Int) m0 m1 x
    let v := D.cut T.S.b.half edge ((T.S.b.P*T.S.b.w : Nat) : Int) m0 m1 y
    if u.2 < u.1 ∨ v.2 < v.1 then true
    else if T.boundW W (turnOf m0 m1) (midC m0 m1) A D u.1 u.2 v.1 v.2 = true then true
    else match pick T.S.b.P A D m0 m1 u v with
      | 0 => T.solveW W edge A D fuel m0 ((m0+m1)/2) u v && T.solveW W edge A D fuel ((m0+m1)/2) m1 u v
      | 1 => T.solveW W edge A D fuel m0 m1 (u.1, (u.1+u.2)/2) v && T.solveW W edge A D fuel m0 m1 ((u.1+u.2)/2, u.2) v
      | 2 => T.solveW W edge A D fuel m0 m1 u (v.1, (v.1+v.2)/2) && T.solveW W edge A D fuel m0 m1 u ((v.1+v.2)/2, v.2)
      | _ => false

def Shelf3.singleW (T : Shelf3) (W : Words) (p : Plan) (k i j : Nat) : Bool :=
  match (T.S.halfAxes p k)[i]? with
  | none => true
  | some A => match (T.S.halfAxes p k)[j]? with
    | none => true
    | some D => T.solveW W p.edge A D p.fuel ((k*1048576 : Nat) : Int) (((k+1)*1048576 : Nat) : Int) (A.start p.edge) (D.start p.edge)

/-- The part `r` of `R` parts of the roots, numbered as in `Shelf3.partQ`, with the words `W`. -/
def Shelf3.sweepW (T : Shelf3) (W : Words) (p : Plan) (R r : Nat) : Bool := W.good && (List.range (256*((T.S.b.P*T.S.b.w+1)*(T.S.b.P*T.S.b.w+1))/R+1)).all fun q =>
  decide (256 ≤ (q*R+r)/(T.S.b.P*T.S.b.w+1)/(T.S.b.P*T.S.b.w+1)) ||
    T.singleW W p ((q*R+r)/(T.S.b.P*T.S.b.w+1)/(T.S.b.P*T.S.b.w+1)) ((q*R+r)/(T.S.b.P*T.S.b.w+1)%(T.S.b.P*T.S.b.w+1)) ((q*R+r)%(T.S.b.P*T.S.b.w+1))

def Shelf3.partW (T : Shelf3) (p : Plan) (R r : Nat) : Bool := T.sweepW T.words p R r

end SqPack.O1.Tangent
