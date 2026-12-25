/-! # The search for n = 43 as a program on natural numbers (no imports), with the cut that keeps a corner on the border

This is `T2/Opus/Prog43.lean` in the namespace `N43` with ONE change, the cut (section 1): `Prog43.carve` gives a whole cut up when the last corner of the run is inside
by a rounding unit only (18 % of the cuts of class (0, 1)); `trim` keeps such a corner and tries again.

A state = one convex polygon of centres (list of corners, units of 1/1000000) for each of the 45 marks and each of the 64 bins of turns. The state changes only
by the step functions `pairT`, `marksT`, `stripT`, `splitLow`, `splitHigh`; `Ref` = the derivations made of these steps. `Sound43.lean` proves that a
derivation is a proof. The search itself (section 9: which pair, which line, which split) carries a term of `Ref` with it, so nothing about its choices has to be
proved. The search is in `Search43.lean`. -/

set_option linter.unusedVariables false

namespace SqPack.T2.Opus.N43.Prog43

abbrev Pt := Nat × Nat
abbrev Poly := List Pt
abbrev Tile := Array Poly
abbrev State := Array Tile

def S : Nat := 7000000
def BIG : Nat := 1152921504606846976

/-! ## 1. The cut: a polygon minus an open convex region -/

/-- `pos a b p - neg a b p` = twice the signed area of `a b p`. -/
@[inline] def pos (a b p : Pt) : Nat := a.1 * b.2 + b.1 * p.2 + p.1 * a.2
@[inline] def neg (a b p : Pt) : Nat := a.2 * b.1 + b.2 * p.1 + p.2 * a.1

def goodS (clo : Pt → Bool) (out kept : Poly) (s : Pt) : Bool :=
  clo s && out.all fun v => kept.all fun k => Nat.ble (neg v k s) (pos v k s)

def goodT (clo : Pt → Bool) (out kept : Poly) (t : Pt) : Bool :=
  clo t && out.all fun v => kept.all fun k => Nat.ble (pos v k t) (neg v k t)

def sides (s t : Pt) (out kept : Poly) : Bool :=
  (out.all fun v => Nat.blt (pos s t v) (neg s t v)) && kept.all fun k => Nat.ble (neg s t k) (pos s t k)

def pick (good : Pt → Bool) (cand : Nat → Pt) : Nat → Nat → Option Pt
  | 0, _ => none
  | n + 1, r => let q := cand r; if good q then some q else pick good cand n (if r = 0 then 1 else 2 * r)

/-- An integer point next to `i + t/2^24 (o - i)`, on the right hand side of the edge (`entry`: the edge runs from `o` to `i`). -/
def near (i o : Pt) (t : Nat) (entry : Bool) : Pt :=
  let X := if i.1 ≤ o.1 then i.1 * 16777216 + t * (o.1 - i.1) else i.1 * 16777216 - t * (i.1 - o.1)
  let Y := if i.2 ≤ o.2 then i.2 * 16777216 + t * (o.2 - i.2) else i.2 * 16777216 - t * (i.2 - o.2)
  let upX := if i.2 = o.2 then decide (o.1 < i.1) else (decide (o.2 < i.2) == entry)
  let upY := if i.1 = o.1 then decide (o.2 < i.2) else !(decide (o.1 < i.1) == entry)
  ((if upX then (X + 16777215) / 16777216 else X / 16777216), (if upY then (Y + 16777215) / 16777216 else Y / 16777216))

@[inline] def gap (a b : Pt) : Nat := max (max (a.1 - b.1) (b.1 - a.1)) (max (a.2 - b.2) (b.2 - a.2))

/-- Is `v` strictly beyond the edge `s t`? -/
@[inline] def beyond (s t v : Pt) : Bool := Nat.blt (pos s t v) (neg s t v)

/-- The result of a cut: the corners that stay and the ends of the new edge that are not among them already. -/
def joinEnds (kept : Poly) (a b s t : Pt) : Poly := kept ++ ((if s = a then [] else [s]) ++ (if t = b then [] else [t]))

/-- **The cut, tried again and again.** `out` = one run of corners that are to go, in order, `kept` = the others, from the corner after `out` to the corner before it.
If no end of the new edge is found at one end of `out`, or corners at an end of `out` are not strictly beyond the new edge, then these end corners stay (they are
inside by a rounding unit only) and the cut is tried again without them. `none` = nothing is cut. Every answer has passed `goodS`, `goodT`, `sides`. -/
def trim (clo deep : Pt → Bool) (ext : Pt → Pt → Nat) : Nat → Poly → Poly → Option Poly
  | 0, _, _ => none
  | _ + 1, [], _ => none
  | n + 1, v1 :: vs, kept =>
    if !((v1 :: vs).any deep) then none else
    let out := v1 :: vs
    let vm := out.getLastD v1
    let a := kept.getLastD v1
    let b := kept.headD v1
    let ts := ext v1 a
    let tt := ext vm b
    let ds := 16777216 / gap v1 a
    let dt := 16777216 / gap vm b
    match pick (goodS clo out kept) (fun r => near v1 a (ts - r * ds) true) 14 0,
        pick (goodT clo out kept) (fun r => near vm b (tt - r * dt) false) 14 0 with
    | some s, some t =>
      if sides s t out kept then some (joinEnds kept a b s t)
      else
        let A := out.takeWhile (fun v => !beyond s t v)
        let R := (out.dropWhile (fun v => !beyond s t v)).reverse
        let B := (R.takeWhile (fun v => !beyond s t v)).reverse
        let M := (R.dropWhile (fun v => !beyond s t v)).reverse
        if A.isEmpty && B.isEmpty then none else trim clo deep ext n M (B ++ (kept ++ A))
    | none, some _ => trim clo deep ext n vs (kept ++ [v1])
    | some _, none => trim clo deep ext n out.dropLast (vm :: kept)
    | none, none => if vs.isEmpty then none else trim clo deep ext n vs.dropLast (vm :: (kept ++ [v1]))

/-- `inn` = tests that put a point into the open region, `clo` = into its closure; `deep`, `ext` only choose. -/
def carve (inn clo deep : Pt → Bool) (ext : Pt → Pt → Nat) (p : Poly) : Poly :=
  let f := p.map fun z => (z, inn z)
  match f.dropWhile (fun q => q.2) with
  | [] => []
  | q0 :: R =>
    let r := (q0 :: R) ++ f.takeWhile (fun q => q.2)
    let K := r.takeWhile (fun q => !q.2)
    let r1 := r.dropWhile (fun q => !q.2)
    let O := r1.takeWhile (fun q => q.2)
    let Z := r1.dropWhile (fun q => q.2)
    match O with
    | [] => p
    | _ :: _ => match trim clo deep ext (O.length + 1) (O.map (fun q => q.1)) ((Z ++ K).map (fun q => q.1)) with
      | none => p
      | some res => res

/-! ## 2. Regions -/

/-- For one direction `(c, s)` of the first quadrant and its quarter turns: `U = c x + s y`, `V = c y - s x + k`; `lu ≤ U < hu`, `lv ≤ V < hv`. -/
structure Band where
  c : Nat
  s : Nat
  k : Nat
  lu : Nat
  hu : Nat
  lv : Nat
  hv : Nat

@[inline] def Band.inn (b : Band) (z : Pt) : Bool :=
  let U := b.c * z.1 + b.s * z.2
  let A := b.c * z.2 + b.k
  let B := b.s * z.1
  Nat.blt U b.hu && Nat.ble b.lu U && Nat.blt A (b.hv + B) && Nat.ble (b.lv + B) A

@[inline] def Band.clo (b : Band) (z : Pt) : Bool :=
  let U := b.c * z.1 + b.s * z.2
  let A := b.c * z.2 + b.k
  let B := b.s * z.1
  Nat.ble U b.hu && Nat.ble b.lu (U + 1) && Nat.ble A (b.hv + B) && Nat.ble (b.lv + B) (A + 1)

def innB : List Band → Pt → Bool
  | [], _ => true
  | b :: bs, z => b.inn z && innB bs z

def cloB : List Band → Pt → Bool
  | [], _ => true
  | b :: bs, z => b.clo z && cloB bs z

@[inline] def tau (num den acc : Nat) : Nat := let t := num * 16777216 / den; if t < acc then t else acc

/-- First exit on the way from `i` (inside) to `o` (outside), in 2^-24 of the way. -/
def extB : List Band → Pt → Pt → Nat → Nat
  | [], _, _, acc => acc
  | b :: bs, i, o, acc =>
    let Ui := b.c * i.1 + b.s * i.2
    let Uo := b.c * o.1 + b.s * o.2
    let Vi := b.c * i.2 + b.k - b.s * i.1
    let Vo := b.c * o.2 + b.k - b.s * o.1
    let acc := if b.hu ≤ Uo then tau (b.hu - Ui) (Uo - Ui) acc else if Uo < b.lu then tau (Ui + 1 - b.lu) (Ui - Uo) acc else acc
    let acc := if b.hv ≤ Vo then tau (b.hv - Vi) (Vo - Vi) acc else if Vo < b.lv then tau (Vi + 1 - b.lv) (Vi - Vo) acc else acc
    extB bs i o acc

def depB : List Band → Pt → Nat → Nat
  | [], _, acc => acc
  | b :: bs, z, acc =>
    let U := b.c * z.1 + b.s * z.2
    let V := b.c * z.2 + b.k - b.s * z.1
    depB bs z (min (min (min acc (b.hu - U)) (min (U + 1 - b.lu) (b.hv - V))) (V + 1 - b.lv))

/-- One half-plane `a x + b y + c < a' x + b' y + c'`. -/
structure HP where
  a : Nat
  b : Nat
  c : Nat
  a' : Nat
  b' : Nat
  c' : Nat

@[inline] def HP.lt (h : HP) (z : Pt) : Bool := Nat.blt (h.a * z.1 + h.b * z.2 + h.c) (h.a' * z.1 + h.b' * z.2 + h.c')
@[inline] def HP.le (h : HP) (z : Pt) : Bool := Nat.ble (h.a * z.1 + h.b * z.2 + h.c) (h.a' * z.1 + h.b' * z.2 + h.c')

def innH : List HP → Pt → Bool
  | [], _ => true
  | h :: hs, z => h.lt z && innH hs z

def cloH : List HP → Pt → Bool
  | [], _ => true
  | h :: hs, z => h.le z && cloH hs z

def extH : List HP → Pt → Pt → Nat → Nat
  | [], _, _, acc => acc
  | h :: hs, i, o, acc =>
    let li := h.a * i.1 + h.b * i.2 + h.c
    let ri := h.a' * i.1 + h.b' * i.2 + h.c'
    let lo := h.a * o.1 + h.b * o.2 + h.c
    let ro := h.a' * o.1 + h.b' * o.2 + h.c'
    extH hs i o (if ro ≤ lo then tau (ri - li) (ri - li + (lo - ro)) acc else acc)

def carveB (bs : List Band) (m : Nat) (p : Poly) : Poly :=
  carve (innB bs) (cloB bs) (fun z => Nat.ble m (depB bs z BIG)) (fun i o => extB bs i o 16777216) p

def carveH (hs : List HP) (p : Poly) : Poly :=
  carve (innH hs) (cloH hs) (fun _ => true) (fun i o => extH hs i o 16777216) p

/-! ## 3. Numbers of the grid: 64 bins, tangents `k/64` of the half turn -/

/-- End normal `j` (0 .. 64) and its length. -/
def nc (j : Nat) : Nat := 4096 - j * j
def ns (j : Nat) : Nat := if j = 64 then 4096 else 128 * j
def nl (j : Nat) : Nat := if j = 64 then 4096 else 4096 + j * j

/-- Half-extent, in direction `n_j`, of a tile with side normal `n_k`. -/
def half (k j : Nat) : Nat :=
  500000 * (nc k * nc j + ns k * ns j + ((nc k * ns j - ns k * nc j) + (ns k * nc j - nc k * ns j))) / nl k

def lamV (u j : Nat) : Nat := min (half u j) (half (u + 1) j)

/-- `n_j . mu_u / 2` with the unit normal `mu_u` in the middle of bin `u`. -/
def midV (u j : Nat) : Nat :=
  500000 * (nc j * (16384 - (2 * u + 1) * (2 * u + 1)) + ns j * (256 * (2 * u + 1))) / (16384 + (2 * u + 1) * (2 * u + 1))

def dep (j : Nat) : Nat :=
  1000000 * ((nc j + ns j) * nl j + nl j * nl j - (nc j + ns j) * (nc j + ns j)) / (2 * nl j * nl j)

/-- Half-width of the certain chord. -/
def hV (k : Nat) : Nat := if k = 26 then 207106 else min (dep k) (dep (k + 1))

def wallV (u : Nat) : Nat := lamV u 0 / 4096

def lamT : Array (Array Nat) := Array.ofFn (n := 64) fun u => Array.ofFn (n := 65) fun j => lamV u.val j.val
def farT : Array (Array Nat) := Array.ofFn (n := 65) fun j => Array.ofFn (n := 64) fun w =>
  if w.val = j.val ∨ w.val + 1 = j.val then BIG else lamV w.val j.val
def ownT : Array (Array Nat) := Array.ofFn (n := 65) fun j => Array.ofFn (n := 64) fun w =>
  if w.val = j.val ∨ w.val + 1 = j.val then midV w.val j.val else BIG
def hT : Array Nat := Array.ofFn (n := 64) fun k => hV k.val

/-! ## 4. A source tile -/

structure Lim where
  lu : Nat
  hu : Nat
  lv : Nat
  hv : Nat
deriving Inhabited

/-- A corner `(x, y)` of the polygon of bin `w`. -/
structure WP where
  w : Nat
  x : Nat
  y : Nat

/-- Bounds over a list of corners, each with the allowance `row[w]` of its bin. -/
def lims (c s k : Nat) (row : Array Nat) : List WP → Nat → Nat → Nat → Nat → Lim
  | [], lu, hu, lv, hv => ⟨lu, hu, lv, hv⟩
  | q :: qs, lu, hu, lv, hv =>
    let ad := row.getD q.w 0
    let U := c * q.x + s * q.y
    let V := c * q.y + k - s * q.x
    lims c s k row qs (max lu (U + 1 - ad)) (min hu (U + ad)) (max lv (V + 1 - ad)) (min hv (V + ad))

def limsOf (j : Nat) (row : Array Nat) (l : List WP) : Lim := lims (nc j) (ns j) (ns j * S) row l 0 BIG 0 BIG

structure Src where
  own : Array Lim
  far : Array Lim
  bp : Array (List WP)

def wps (w : Nat) (p : Poly) : List WP := p.map fun z => ⟨w, z.1, z.2⟩

def allOf (bp : Array (List WP)) : List WP := (List.range 64).flatMap fun w => bp.getD w []

def mkBp (t : Tile) : Array (List WP) := Array.ofFn (n := 64) fun w => wps w.val (t.getD w.val [])

def mkSrc (t : Tile) : Option Src :=
  let bp := mkBp t
  let all := allOf bp
  if all.all (fun q => Nat.ble q.x S) then
    some { own := Array.ofFn (n := 65) fun j => limsOf j.val (ownT.getD j.val #[]) (bp.getD (j.val - 1) [] ++ bp.getD j.val [])
           far := Array.ofFn (n := 65) fun j => limsOf j.val (farT.getD j.val #[]) all
           bp := bp }
  else none

/-! ## 5. The region that a source forbids to a target with its turn in bin `u` -/

def band (j : Nat) (l : Lim) (ex : Nat) : Band :=
  { c := nc j, s := ns j, k := ns j * S, lu := l.lu - ex, hu := l.hu + ex, lv := l.lv - ex, hv := l.hv + ex }

/-- The directions 0 .. 64, coarse to fine. -/
def order : List Nat :=
  [0, 32, 16, 48, 8, 24, 40, 56, 64, 4, 12, 20, 28, 36, 44, 52, 60, 2, 6, 10, 14, 18, 22, 26, 30, 34, 38, 42, 46, 50, 54, 58, 62, 1, 3, 5, 7, 9, 11, 13, 15,
    17, 19, 21, 23, 25, 27, 29, 31, 33, 35, 37, 39, 41, 43, 45, 47, 49, 51, 53, 55, 57, 59, 61, 63]

def one (r : Src) (j w ex : Nat) : Band := band j (limsOf j #[] (r.bp.getD w [])) ex

/-- Normals of the target: against all bins but the two that touch normal `j`; against its own bin; against the two neighbours. -/
def special (r : Src) (u : Nat) : List Band :=
  [band u (r.far.getD u default) (midV u u), band (u + 1) (r.far.getD (u + 1) default) (midV u (u + 1)),
    one r u u (2 * midV u u), one r (u + 1) u (2 * midV u (u + 1)),
    one r u (u - 1) (if u = 0 then BIG else midV (u - 1) u + lamV u u),
    one r u (u - 1) (if u = 0 then BIG else lamV (u - 1) u + midV u u),
    one r (u + 1) (u + 1) (midV (u + 1) (u + 1) + lamV u (u + 1)),
    one r (u + 1) (u + 1) (lamV (u + 1) (u + 1) + midV u (u + 1))]

/-- Normals of the source. -/
def plain (r : Src) (u : Nat) (L : Array Nat) : List Nat → List Band
  | [] => []
  | j :: js => if j = u ∨ j = u + 1 then plain r u L js else band j (r.own.getD j default) (L.getD j 0) :: plain r u L js

def region (r : Src) (u : Nat) : List Band := plain r u (lamT.getD u #[]) order ++ special r u

/-- Three coarse directions already keep every corner outside (then nothing is cut). -/
def quick (r : Src) (u : Nat) (p : Poly) : Bool :=
  let L := lamT.getD u #[]
  let b0 := band 0 (r.own.getD 0 default) (L.getD 0 0)
  let b1 := band 22 (r.own.getD 22 default) (L.getD 22 0)
  let b2 := band 43 (r.own.getD 43 default) (L.getD 43 0)
  p.all fun z => !(b0.inn z && b1.inn z && b2.inn z)

def pairT (r : Src) (m : Nat) (t : Tile) : Tile :=
  t.mapIdx fun u p => match p with
    | [] => []
    | z :: zs => if quick r u (z :: zs) then z :: zs else carveB (region r u) m (z :: zs)

/-! ## 6. Walls and marks -/

inductive Q4 | q0 | q1 | q2 | q3

def qs : List Q4 := [.q0, .q1, .q2, .q3]

def turnI : Q4 → Int × Int → Int × Int
  | .q0, d => d
  | .q1, d => (-d.2, d.1)
  | .q2, d => (-d.1, -d.2)
  | .q3, d => (d.2, -d.1)

def dotI (a b : Int × Int) : Int := a.1 * b.1 + a.2 * b.2

def nI (j : Nat) : Int × Int := ((nc j : Int), (ns j : Int))

/-- The half-plane `n . x < c`. -/
def hp (n : Int × Int) (c : Int) : HP :=
  { a := n.1.toNat, b := n.2.toNat, c := (-c).toNat, a' := (-n.1).toNat, b' := (-n.2).toNat, c' := c.toNat }

/-- Mark `i` (rows of 6 and 7). -/
def markN (i : Nat) : Nat × Nat :=
  if i % 13 < 6 then (1000000 * (i % 13) + 1000000, 1728000 * (i / 13) + 908000)
  else (1000000 * (i % 13) - 5500000, 1728000 * (i / 13) + 1772000)

def markI (i : Nat) : Int × Int := (((markN i).1 : Int), ((markN i).2 : Int))

def free (a b i : Nat) : Bool := decide (i < 45) && decide (i ≠ a) && decide (i ≠ b)

def close (r i z : Nat) : Bool :=
  let d := gap2 (markN i) (markN z)
  decide (d ≤ r * r)
where gap2 (p q : Nat × Nat) : Nat :=
  ((p.1 - q.1) + (q.1 - p.1)) * ((p.1 - q.1) + (q.1 - p.1)) + ((p.2 - q.2) + (q.2 - p.2)) * ((p.2 - q.2) + (q.2 - p.2))

def ownPlanes (i u : Nat) (q : Q4) : List HP :=
  [u, u + 1].map fun j => hp (turnI q (nI j)) (dotI (turnI q (nI j)) (markI i) - 500000 * (nl j : Int))

def foreignPlanes (z u : Nat) : List HP :=
  qs.flatMap fun q => [u, u + 1].map fun j => hp (turnI q (nI j)) (dotI (turnI q (nI j)) (markI z) + (midV u j : Int))

def nearestPlanes (i z u : Nat) (q : Q4) : List HP :=
  [u, u + 1].flatMap fun j => [Q4.q1, Q4.q2, Q4.q3].map fun b =>
    hp ((turnI b (turnI q (nI j))).1 - (turnI q (nI j)).1, (turnI b (turnI q (nI j))).2 - (turnI q (nI j)).2)
      (dotI (turnI b (turnI q (nI j))) (markI z) - dotI (turnI q (nI j)) (markI i))

def ahead (i z u : Nat) (q : Q4) : Bool :=
  decide (0 < dotI (turnI q (nI u)) (markI z) - dotI (turnI q (nI u)) (markI i)) &&
    decide (0 < dotI (turnI q (nI (u + 1))) (markI z) - dotI (turnI q (nI (u + 1))) (markI i))

/-- The regions that the marks forbid to the tile of mark `i` with its turn in bin `u`. -/
def rules (a b i u : Nat) : List (List HP) :=
  qs.map (ownPlanes i u) ++
  (((List.range 45).filter fun z => free a b z && decide (z ≠ i) && close 1500000 i z).map fun z => foreignPlanes z u) ++
  ((List.range 45).filter fun z => decide (z ≠ i) && close 1500000 i z).flatMap fun z => (qs.filter (ahead i z u)).map (nearestPlanes i z u)

def rulesOf (a b i : Nat) : Array (List (List HP)) := Array.ofFn (n := 64) fun u => rules a b i u.val

def marksT (R : Array (List (List HP))) (t : Tile) : Tile :=
  t.mapIdx fun u p => (R.getD u []).foldl (fun p r => carveH r p) p

/-! ## 7. Lines, strips, splits (`ax = false`: x, `ax = true`: y) -/

@[inline] def coord (ax : Bool) (z : Pt) : Nat := if ax then z.2 else z.1

def ltH (ax : Bool) (c : Nat) : HP := if ax then ⟨0, 1, 0, 0, 0, c⟩ else ⟨1, 0, 0, 0, 0, c⟩
/-- `c < coord + d`. -/
def gtH (ax : Bool) (c d : Nat) : HP := if ax then ⟨0, 0, c, 0, 1, d⟩ else ⟨0, 0, c, 1, 0, d⟩

/-- Whatever its bin and its centre, the tile has a certain chord on every line between `lo` and `up`. -/
def covers (ax : Bool) (lo up : Nat) (t : Tile) : Bool :=
  (List.range 64).all fun k => (t.getD k []).all fun z => Nat.ble (coord ax z) (lo + hT.getD k 0) && Nat.ble up (coord ax z + hT.getD k 0)

def get (s : State) (i : Nat) : Tile := s.getD i #[]
def put (s : State) (i : Nat) (t : Tile) : State := s.setIfInBounds i t

def nodupB : List Nat → Bool
  | [] => true
  | x :: xs => !(xs.elem x) && nodupB xs

def sevenOk (a b : Nat) (s : State) (ax : Bool) (v : Nat) (t : List Nat) : Bool :=
  Nat.beq t.length 7 && nodupB t && t.all fun i => free a b i && covers ax v v (get s i)

def stripOk (a b : Nat) (s : State) (ax : Bool) (i : Nat) (six : List Nat) (lo up : Nat) : Bool :=
  Nat.beq six.length 6 && nodupB (i :: six) && (i :: six).all (free a b) && Nat.ble lo up && six.all fun k => covers ax lo up (get s k)

def stripT (ax : Bool) (lo up : Nat) (t : Tile) : Tile :=
  t.mapIdx fun k p => carveH [ltH ax (up + hT.getD k 0), gtH ax lo (hT.getD k 0)] p

/-- The part with coordinate `≤ cut k`, and the part with coordinate `≥ cut k`. -/
def splitLow (ax : Bool) (cut : Nat → Nat) (t : Tile) : Tile := t.mapIdx fun k p => carveH [gtH ax (cut k) 0] p
def splitHigh (ax : Bool) (cut : Nat → Nat) (t : Tile) : Tile := t.mapIdx fun k p => carveH [ltH ax (cut k)] p

def dead (t : Tile) : Bool := t.all List.isEmpty

/-! ## 8. Derivations -/

inductive Ref (a b : Nat) : State → Prop
  | empty {s : State} (i : Nat) (hi : free a b i = true) (h : dead (get s i) = true) : Ref a b s
  | lines {s : State} (ax : Bool) (v : Nat) (t : List Nat) (h : sevenOk a b s ax v t = true) : Ref a b s
  | marks {s : State} (i : Nat) (hi : free a b i = true) (next : Ref a b (put s i (marksT (rulesOf a b i) (get s i)))) : Ref a b s
  | pair {s : State} (i j m : Nat) (r : Src) (hr : mkSrc (get s j) = some r) (hi : free a b i = true) (hj : free a b j = true) (ne : i ≠ j)
      (next : Ref a b (put s i (pairT r m (get s i)))) : Ref a b s
  | strip {s : State} (ax : Bool) (i : Nat) (six : List Nat) (lo up : Nat) (ok : stripOk a b s ax i six lo up = true)
      (next : Ref a b (put s i (stripT ax lo up (get s i)))) : Ref a b s
  | split {s : State} (i : Nat) (ax : Bool) (cut : Nat → Nat) (hi : free a b i = true) (low : Ref a b (put s i (splitLow ax cut (get s i))))
      (high : Ref a b (put s i (splitHigh ax cut (get s i)))) : Ref a b s

/-- All centres that the walls allow. -/
def boxP (w : Nat) : Poly := [(w, w), (S - w, w), (S - w, S - w), (w, S - w)]
def rootT : Tile := Array.ofFn (n := 64) fun u => boxP (wallV u.val)
def root : State := Array.ofFn (n := 45) fun _ => rootT

/-- The mirror image of mark `n` (`Cover43.mx`). -/
def mirN (n : Nat) : Nat := if n % 13 < 6 then 13 * (n / 13) + (5 - n % 13) else 13 * (n / 13) + (18 - n % 13)

/-- For a vacant pair that is its own mirror image: a mark on the axis whose tile may be taken with its centre in the left half. -/
def axisTile (a b : Nat) : Option Nat :=
  if (List.range 45).all fun i => free a b (mirN i) == free a b i then
    [22, 9, 35].find? fun o => free a b o && Nat.beq (mirN o) o
  else none

def rootOf (a b : Nat) : State := match axisTile a b with
  | none => root
  | some o => put root o (splitLow false (fun _ => 3500000) (get root o))

theorem get_put_ne (s : State) {i j : Nat} (t : Tile) (h : i ≠ j) : get (put s i t) j = get s j := by
  unfold get put
  simp [Array.getD_eq_getD_getElem?, Array.getElem?_setIfInBounds_ne h]

end SqPack.T2.Opus.N43.Prog43
