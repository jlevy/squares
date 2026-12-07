import Mathlib.Tactic.FinCases
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

/-! A local endpoint test for the 27-square packing. Coordinates in each row
are in the frame of its innermost square, with that square at the origin.
See s27_endpoint_guard.txt for the coordinate maps and the packing interface. -/
namespace S27Endpoint

structure Tile where
  x : ℝ
  y : ℝ
  c : ℝ
  s : ℝ

def Tile.closed (t : Tile) (x y : ℝ) : Prop :=
  |t.c * (x-t.x) + t.s * (y-t.y)| ≤ 1/2 ∧
  |-t.s * (x-t.x) + t.c * (y-t.y)| ≤ 1/2

def Tile.inside (t : Tile) (x y : ℝ) : Prop :=
  |t.c * (x-t.x) + t.s * (y-t.y)| < 1/2 ∧
  |-t.s * (x-t.x) + t.c * (y-t.y)| < 1/2

structure RowPose where
  X : ℝ
  Y : ℝ
  c : ℝ
  s : ℝ
  unit : c^2 + s^2 = 1
  cpos : 0 ≤ c
  stilt : |s| ≤ 1/32
  xloc : |X - 7/2| ≤ 1/32
  yloc : |Y - 1/2| ≤ 1/32
  t : Fin 4 → Tile
  anchor : t 0 = ⟨0,0,1,0⟩
  tunit : ∀ i, (t i).c^2 + (t i).s^2 = 1
  tc : ∀ i, 9/10 ≤ (t i).c
  ts : ∀ i, |(t i).s| ≤ 1/8
  tx : ∀ i, |(t i).x + (i.val : ℝ)| ≤ 1/6
  ty : ∀ i, |(t i).y| ≤ 1/5

structure Row extends RowPose where
  apart : ∀ i j, i ≠ j → ∀ x y, (t i).inside x y → ¬ (t j).inside x y
  wallX : ∀ i u v, (t i).closed u v → 0 ≤ X + c*u - s*v
  wallY : ∀ u v, (t 0).closed u v → 0 ≤ Y + s*u + c*v

noncomputable def Row.px (r : Row) := r.X + (r.c - r.s)/2
noncomputable def Row.py (r : Row) := r.Y + (r.s + r.c)/2

noncomputable def mid (t : Tile) := t.x + t.y * t.s / t.c

private theorem chord {t : Tile} (hu : t.c^2 + t.s^2 = 1) (hc : 9/10 ≤ t.c)
    (hs : |t.s| ≤ 1/8) (hy : |t.y| ≤ 1/5) {d : ℝ} (hd : |d| ≤ 1/2) :
    t.closed (mid t+d) 0 ∧ (|d| < 1/2 → t.inside (mid t+d) 0) := by
  have hp : 0 < t.c := by linarith
  have h1 : t.c ≤ 1 := by nlinarith [sq_nonneg t.s]
  have h2 : |t.y/t.c| ≤ 1/4 := by
    rw [abs_div, abs_of_pos hp, div_le_iff₀ hp]; linarith
  have h3 : |t.s*d| ≤ (1:ℝ)/8 * (1/2) := by
    rw [abs_mul]; exact mul_le_mul hs hd (abs_nonneg _) (by norm_num)
  have he : t.c * (mid t + d - t.x) + t.s*(0-t.y) = t.c*d := by
    unfold mid; field_simp; ring
  have hf : -t.s * (mid t + d - t.x) + t.c*(0-t.y) = -(t.y/t.c+t.s*d) := by
    unfold mid; field_simp; linear_combination -t.y * hu
  have hv : |t.y/t.c+t.s*d| < 1/2 := by linarith [abs_add_le (t.y/t.c) (t.s*d)]
  have hh : |t.c*d| ≤ |d| := by
    rw [abs_mul, abs_of_pos hp]; nlinarith [mul_nonneg (sub_nonneg.mpr h1) (abs_nonneg d)]
  simpa only [Tile.closed, Tile.inside, he, hf, abs_neg] using
    And.intro (And.intro (hh.trans hd) hv.le) (fun (hlt : |d| < 1/2) => And.intro (hh.trans_lt hlt) hv)

private theorem mid_loc (r : Row) (i : Fin 4) : |mid (r.t i) + (i.val : ℝ)| ≤ 1/4 := by
  let t := r.t i
  have hc : 9/10 ≤ t.c := r.tc i
  have hy : |t.y| ≤ 1/5 := r.ty i
  have hs : |t.s| ≤ 1/8 := r.ts i
  have h : |t.y*t.s/t.c| ≤ 1/24 := by
    rw [abs_div, abs_mul, abs_of_pos (by linarith : 0<t.c), div_le_iff₀ (by linarith)]
    have := mul_le_mul hy hs (abs_nonneg t.s) (by norm_num : (0:ℝ)≤1/5)
    linarith
  have hx := r.tx i
  change |t.x+(t.y*t.s/t.c)+(i.val:ℝ)| ≤ 1/4
  rw [add_right_comm]
  linarith [abs_add_le (t.x+(i.val:ℝ)) (t.y*t.s/t.c)]

private theorem mid_step (r : Row) (i j : Fin 4) (hij : j.val = i.val+1) :
    mid (r.t j) + 1 ≤ mid (r.t i) := by
  have hi := abs_le.mp (mid_loc r i)
  have hj := abs_le.mp (mid_loc r j)
  have hval : (j.val:ℝ) = (i.val:ℝ)+1 := by exact_mod_cast hij
  have hne : i ≠ j := by intro h; subst j; omega
  by_contra! bad
  let m := (mid (r.t i) + mid (r.t j))/2
  have mem (k : Fin 4) (h : |m-mid (r.t k)| < 1/2) : (r.t k).inside m 0 := by
    simpa using (chord (r.tunit k) (r.tc k) (r.ts k) (r.ty k) h.le).2 h
  apply r.apart i j hne m 0
  · apply mem; rw [abs_lt]; dsimp [m]; constructor <;> linarith
  · apply mem; rw [abs_lt]; dsimp [m]; constructor <;> linarith

private theorem tip_depth (r : Row) :
    4*r.c - r.s/2 ≤ r.px ∧ r.c ≤ r.py ∧ r.c+r.s ≤ r.py := by
  have h0 : mid (r.t 0) = 0 := by rw [r.anchor]; norm_num [mid]
  have h1 := mid_step r 0 1 rfl
  have h2 := mid_step r 1 2 rfl
  have h3 := mid_step r 2 3 rfl
  have far : mid (r.t 3) ≤ -3 := by linarith
  have h := (chord (r.tunit 3) (r.tc 3) (r.ts 3) (r.ty 3)
    (show |(-(1/2):ℝ)| ≤ 1/2 by norm_num)).1
  have w := r.wallX 3 _ _ h
  have bot (u : ℝ) (hu : |u| ≤ 1/2) : 0 ≤ r.Y + r.s*u + r.c*(-(1/2)) := by
    apply r.wallY; rw [r.anchor]; simpa [Tile.closed] using hu
  have b1 := bot (1/2) (by norm_num)
  have b2 := bot (-(1/2)) (by norm_num)
  unfold Row.px Row.py
  refine ⟨?_, by linarith, by linarith⟩
  nlinarith [mul_nonneg r.cpos (show 0 ≤ -3-mid (r.t 3) by linarith)]

private theorem cos_loss (r : Row) : 1-r.c ≤ |r.s|/32 := by
  have hc : r.c ≤ 1 := by nlinarith [r.unit, sq_nonneg r.s]
  have ha := mul_nonneg (abs_nonneg r.s) (sub_nonneg.mpr r.stilt)
  nlinarith [r.unit, sq_abs r.s, mul_nonneg r.cpos (sub_nonneg.mpr hc)]

theorem row_support (r : Row) {a b : ℝ} (ha : a ∈ Set.Icc (3/5:ℝ) (4/5))
    (hb : b ∈ Set.Icc (3/5:ℝ) (4/5)) : 4*a+b ≤ a*r.px+b*r.py := by
  obtain ⟨a0,a1⟩ := ha; obtain ⟨b0,b1⟩ := hb
  obtain ⟨hx,hy,hys⟩ := tip_depth r
  have loss := cos_loss r
  have hc : r.c ≤ 1 := by nlinarith [r.unit, sq_nonneg r.s]
  have hL : (4*a+b)*(1-r.c) ≤ |r.s|/8 := by
    nlinarith [mul_nonneg (show 0 ≤ 4-(4*a+b) by linarith) (sub_nonneg.mpr hc)]
  have X := mul_le_mul_of_nonneg_left hx (by linarith : 0≤a)
  rcases le_total 0 r.s with h | h
  · rw [abs_of_nonneg h] at hL
    nlinarith [mul_le_mul_of_nonneg_left hys (by linarith : 0≤b),
      mul_nonneg (show 0 ≤ b-a/2-1/8 by linarith) h]
  · rw [abs_of_nonpos h] at hL
    nlinarith [mul_le_mul_of_nonneg_left hy (by linarith : 0≤b),
      mul_nonneg (show 0 ≤ a/2-1/8 by linarith) (neg_nonneg.mpr h)]

private theorem tip_box (r : Row) :
    r.px ∈ Set.Icc (4-1/20:ℝ) (4+1/20) ∧ r.py ∈ Set.Icc (1-1/20:ℝ) (1+1/20) := by
  have hx := abs_le.mp r.xloc; have hy := abs_le.mp r.yloc
  have hs := abs_le.mp r.stilt
  have cl := cos_loss r; have st := r.stilt
  have hc : r.c ≤ 1 := by nlinarith [r.unit, sq_nonneg r.s]
  unfold Row.px Row.py
  constructor <;> constructor <;> linarith

/-- The middle square has unit normal (a,-b) and tangent (b,a).
The two row tips are outside its open interior. -/
def Outside (a b dx dy : ℝ) : Prop := ¬ (|a*dx-b*dy| < 1/2 ∧ |b*dx+a*dy| < 1/2)

private theorem face {a b x y : ℝ} (ha : a ∈ Set.Icc (59/100:ℝ) (81/100))
    (hb : b ∈ Set.Icc (59/100:ℝ) (81/100))
    (hx : x ∈ Set.Icc (0:ℝ) (61/100)) (hy : y ∈ Set.Icc (0:ℝ) (61/100))
    (hout : Outside a b x (-y)) : 1/2 ≤ a*x+b*y := by
  obtain ⟨a0,a1⟩ := ha; obtain ⟨b0,b1⟩ := hb
  obtain ⟨x0,x1⟩ := hx; obtain ⟨y0,y1⟩ := hy
  have ax := mul_nonneg (by linarith : 0≤a) x0
  have by' := mul_nonneg (by linarith : 0≤b) y0
  have bx := mul_nonneg (by linarith : 0≤b) x0
  have ay := mul_nonneg (by linarith : 0≤a) y0
  have B := mul_le_mul b1 x1 x0 (by norm_num : (0:ℝ)≤81/100)
  have A := mul_le_mul a1 y1 y0 (by norm_num : (0:ℝ)≤81/100)
  by_contra! bad
  apply hout
  constructor <;> rw [abs_lt] <;> constructor <;> nlinarith

theorem weighted_span_with_margins {rx ry qx qy a b L x y m n : ℝ}
    (r1 : L-rx-x ∈ Set.Icc (0:ℝ) (61/100)) (r2 : y-ry ∈ Set.Icc (0:ℝ) (61/100))
    (q1 : L-qx-y ∈ Set.Icc (0:ℝ) (61/100)) (q2 : x-qy ∈ Set.Icc (0:ℝ) (61/100))
    (R : 4*a+b+m ≤ a*rx+b*ry) (Q : 4*b+a+n ≤ b*qx+a*qy)
    (ha : a ∈ Set.Icc (59/100:ℝ) (81/100)) (hb : b ∈ Set.Icc (59/100:ℝ) (81/100))
    (hp : Outside a b (L-rx-x) (ry-y))
    (hq : Outside a b (qy-x) (L-qx-y)) : 1+m+n ≤ (a+b)*(L-5) := by
  have F := face ha hb (x:=L-rx-x) (y:=y-ry) r1 r2 (by simpa only [neg_sub] using hp)
  have rev : Outside b a (L-qx-y) (-(x-qy)) := by
    unfold Outside at hq ⊢
    intro ⟨hn, ht⟩
    apply hq
    constructor
    · rwa [show a*(qy-x)-b*(L-qx-y) = -(b*(L-qx-y)-a*(-(x-qy))) by ring, abs_neg]
    · rwa [show b*(qy-x)+a*(L-qx-y) = a*(L-qx-y)+b*(-(x-qy)) by ring]
  have G := face hb ha (x:=L-qx-y) (y:=x-qy) q1 q2 rev
  nlinarith

theorem weighted_span_from_offsets {rx ry qx qy a b L x y : ℝ}
    (r1 : L-rx-x ∈ Set.Icc (0:ℝ) (61/100)) (r2 : y-ry ∈ Set.Icc (0:ℝ) (61/100))
    (q1 : L-qx-y ∈ Set.Icc (0:ℝ) (61/100)) (q2 : x-qy ∈ Set.Icc (0:ℝ) (61/100))
    (R : 4*a+b ≤ a*rx+b*ry) (Q : 4*b+a ≤ b*qx+a*qy)
    (ha : a ∈ Set.Icc (59/100:ℝ) (81/100)) (hb : b ∈ Set.Icc (59/100:ℝ) (81/100))
    (hp : Outside a b (L-rx-x) (ry-y))
    (hq : Outside a b (qy-x) (L-qx-y)) : 1 ≤ (a+b)*(L-5) := by
  simpa using weighted_span_with_margins (m:=0) (n:=0) r1 r2 q1 q2
    (by simpa using R) (by simpa using Q) ha hb hp hq

theorem endpoint_from_offsets {rx ry qx qy a b L x y : ℝ}
    (r1 : L-rx-x ∈ Set.Icc (0:ℝ) (61/100)) (r2 : y-ry ∈ Set.Icc (0:ℝ) (61/100))
    (q1 : L-qx-y ∈ Set.Icc (0:ℝ) (61/100)) (q2 : x-qy ∈ Set.Icc (0:ℝ) (61/100))
    (R : 4*a+b ≤ a*rx+b*ry) (Q : 4*b+a ≤ b*qx+a*qy)
    (hL : 5 ≤ L)
    (hab : a^2+b^2 = 1) (ha : a ∈ Set.Icc (59/100:ℝ) (81/100)) (hb : b ∈ Set.Icc (59/100:ℝ) (81/100))
    (hp : Outside a b (L-rx-x) (ry-y))
    (hq : Outside a b (qy-x) (L-qx-y)) : 5 + Real.sqrt 2/2 ≤ L := by
  have one := weighted_span_from_offsets r1 r2 q1 q2 R Q ha hb hp hq
  have sq := Real.sq_sqrt (show (0:ℝ)≤2 by norm_num)
  have rt := Real.sqrt_nonneg (2:ℝ)
  have upper : a+b ≤ Real.sqrt 2 := by nlinarith [sq_nonneg (a-b)]
  have bound := mul_le_mul_of_nonneg_right upper (show 0≤L-5 by linarith)
  nlinarith [mul_nonneg rt (sub_nonneg.mpr (one.trans bound)), sq]

/-- At Göbel's side the weighted span forces both components to be equal. -/
theorem bisector_at_endpoint {a b : ℝ} (unit : a^2+b^2=1)
    (span : 1 ≤ (a+b)*(Real.sqrt 2/2)) :
    a = Real.sqrt 2/2 ∧ b = Real.sqrt 2/2 := by
  have sq := Real.sq_sqrt (show (0:ℝ)≤2 by norm_num)
  have rt : 0 < Real.sqrt (2:ℝ) := Real.sqrt_pos.2 (by norm_num)
  have sum : Real.sqrt 2 ≤ a+b := by
    by_contra! h
    have := mul_pos rt (sub_pos.mpr h)
    nlinarith
  have sum_pos : 0 ≤ a+b := le_of_lt (rt.trans_le sum)
  have sum_sq := mul_le_mul sum sum (le_of_lt rt) sum_pos
  have equal : a=b := by nlinarith [sq_nonneg (a-b)]
  have sum_eq : a+b = Real.sqrt 2 := by
    by_contra! h
    have lo := lt_of_le_of_ne sum (Ne.symm h)
    have := mul_pos (sub_pos.mpr lo) (show 0<a+b+Real.sqrt 2 by linarith)
    nlinarith
  constructor <;> linarith

/-- The weighted span leaves no slack at Göbel's side. -/
theorem margins_at_endpoint {a b m n : ℝ} (unit : a^2+b^2=1)
    (span : 1+m+n ≤ (a+b)*(Real.sqrt 2/2)) (hm : 0≤m) (hn : 0≤n) :
    m=0 ∧ n=0 := by
  obtain ⟨ha,hb⟩ := bisector_at_endpoint unit (by linarith)
  rw [ha,hb] at span
  have sq := Real.sq_sqrt (show (0:ℝ)≤2 by norm_num)
  constructor <;> nlinarith

/-- The extra row support at a nonzero anchor tilt is incompatible with
equality at Göbel's side. Use the two squared tilt margins in
`weighted_span_with_margins`. -/
theorem anchor_tilts_at_endpoint {a b s t : ℝ} (unit : a^2+b^2=1)
    (span : 1 + s^2/100 + t^2/100 ≤ (a+b)*(Real.sqrt 2/2)) :
    s = 0 ∧ t = 0 := by
  have margins := margins_at_endpoint unit span (by positivity) (by positivity)
  exact ⟨sq_eq_zero_iff.mp (by linarith [margins.1]),
    sq_eq_zero_iff.mp (by linarith [margins.2])⟩

/-- At tight support the wall and chord depth fix the aligned anchor's centre. -/
theorem anchor_position_of_tight_support {X Y a b : ℝ} (ha : 0<a) (hb : 0<b)
    (hx : 7/2≤X) (hy : 1/2≤Y) (tight : a*(X+1/2)+b*(Y+1/2)=4*a+b) :
    X=7/2 ∧ Y=1/2 := by
  have xgap : 0≤a*(X-7/2) := mul_nonneg ha.le (sub_nonneg.mpr hx)
  have ygap : 0≤b*(Y-1/2) := mul_nonneg hb.le (sub_nonneg.mpr hy)
  have both : a*(X-7/2)+b*(Y-1/2)=0 := by linarith only [tight]
  have xzero : a*(X-7/2)=0 := by linarith
  have yzero : b*(Y-1/2)=0 := by linarith
  exact ⟨sub_eq_zero.mp ((mul_eq_zero.mp xzero).resolve_left ha.ne'),
    sub_eq_zero.mp ((mul_eq_zero.mp yzero).resolve_left hb.ne')⟩

theorem endpoint_support {rx ry qx qy a b L x y : ℝ}
    (rbox : rx ∈ Set.Icc (4-1/20:ℝ) (4+1/20) ∧ ry ∈ Set.Icc (1-1/20:ℝ) (1+1/20))
    (qbox : qx ∈ Set.Icc (4-1/20:ℝ) (4+1/20) ∧ qy ∈ Set.Icc (1-1/20:ℝ) (1+1/20))
    (R : 4*a+b ≤ a*rx+b*ry) (Q : 4*b+a ≤ b*qx+a*qy)
    (hL : L ∈ Set.Icc (565/100:ℝ) (5708/1000))
    (hx : x ∈ Set.Icc (13/10:ℝ) (156/100)) (hy : y ∈ Set.Icc (13/10:ℝ) (156/100))
    (hab : a^2+b^2 = 1) (ha : a ∈ Set.Icc (59/100:ℝ) (81/100)) (hb : b ∈ Set.Icc (59/100:ℝ) (81/100))
    (hp : Outside a b (L-rx-x) (ry-y))
    (hq : Outside a b (qy-x) (L-qx-y)) : 5 + Real.sqrt 2/2 ≤ L := by
  obtain ⟨L0,L1⟩ := hL; obtain ⟨x0,x1⟩ := hx; obtain ⟨y0,y1⟩ := hy
  obtain ⟨⟨rx0,rx1⟩,⟨ry0,ry1⟩⟩ := rbox
  obtain ⟨⟨qx0,qx1⟩,⟨qy0,qy1⟩⟩ := qbox
  exact endpoint_from_offsets ⟨by linarith, by linarith⟩ ⟨by linarith, by linarith⟩
    ⟨by linarith, by linarith⟩ ⟨by linarith, by linarith⟩ R Q (by linarith) hab ha hb hp hq

/-- Local side bound from two rows and one middle tile. The two actual tips in
global coordinates are (L-r.px,r.py) and (q.py,L-q.px). -/
theorem endpoint (r q : Row) {a b L x y : ℝ}
    (hL : L ∈ Set.Icc (565/100:ℝ) (5708/1000))
    (hx : x ∈ Set.Icc (13/10:ℝ) (156/100)) (hy : y ∈ Set.Icc (13/10:ℝ) (156/100))
    (hab : a^2+b^2 = 1) (ha : a ∈ Set.Icc (3/5:ℝ) (4/5)) (hb : b ∈ Set.Icc (3/5:ℝ) (4/5))
    (hp : Outside a b (L-r.px-x) (r.py-y))
    (hq : Outside a b (q.py-x) (L-q.px-y)) : 5 + Real.sqrt 2/2 ≤ L := by
  exact endpoint_support (tip_box r) (tip_box q) (row_support r ha hb) (row_support q hb ha)
    hL hx hy hab ⟨by linarith [ha.1],by linarith [ha.2]⟩
      ⟨by linarith [hb.1],by linarith [hb.2]⟩ hp hq

/-! A packing interface. Each row's coordinates (u,v) are measured along
the two axes of its tip tile. The SE corner frame is (L-x,y), the NW frame
is (L-y,x). The board is always the true board of the packing. -/
inductive Role where
  | row (se : Bool) (i : Fin 4)
  | middle
  deriving DecidableEq

def cornerX (p : RowPose) (u v : ℝ) := p.X+p.c*u-p.s*v
def cornerY (p : RowPose) (u v : ℝ) := p.Y+p.s*u+p.c*v

def world (L : ℝ) (se : Bool) (p : RowPose) (u v : ℝ) : ℝ × ℝ :=
  if se then (L-cornerX p u v, cornerY p u v) else (cornerY p u v, L-cornerX p u v)

def footprint (strict : Bool) (L a b x y : ℝ) (rows : Bool → RowPose)
    (role : Role) (z : ℝ × ℝ) : Prop :=
  match role with
  | .row se i => ∃ u v, world L se (rows se) u v = z ∧
      (if strict then ((rows se).t i).inside u v else ((rows se).t i).closed u v)
  | .middle => if strict then ¬ Outside a b (z.1-x) (z.2-y)
      else |a*(z.1-x)-b*(z.2-y)| ≤ 1/2 ∧ |b*(z.1-x)+a*(z.2-y)| ≤ 1/2

private theorem interior_closed {t : Tile} {x y : ℝ} (h : t.inside x y) : t.closed x y :=
  ⟨h.1.le,h.2.le⟩

/-- A nine-square packing satisfying the row pose-box hypotheses forces the
exact lower bound. Wall containment and exclusion of another tile's interior
from a closed tile permit contact along edges and at vertices. -/
theorem nine_square_bound {L a b x y : ℝ} (rows : Bool → RowPose)
    (hL : L ∈ Set.Icc (565/100:ℝ) (5708/1000))
    (hx : x ∈ Set.Icc (13/10:ℝ) (156/100)) (hy : y ∈ Set.Icc (13/10:ℝ) (156/100))
    (unit : a^2+b^2 = 1) (ha : a ∈ Set.Icc (3/5:ℝ) (4/5)) (hb : b ∈ Set.Icc (3/5:ℝ) (4/5))
    (walls : ∀ k z, footprint false L a b x y rows k z →
      z.1 ∈ Set.Icc 0 L ∧ z.2 ∈ Set.Icc 0 L)
    (separation : ∀ k j, k ≠ j → ∀ z, footprint false L a b x y rows k z →
      ¬ footprint true L a b x y rows j z) :
    5 + Real.sqrt 2/2 ≤ L := by
  let r (se : Bool) : Row := {
    toRowPose := rows se
    apart := by
      intro i j hne u v hi hj
      apply separation (.row se i) (.row se j) (by simpa using hne) (world L se (rows se) u v)
      · exact ⟨u,v,rfl,interior_closed hi⟩
      · exact ⟨u,v,rfl,hj⟩
    wallX := by
      intro i u v ht
      have h := walls (.row se i) (world L se (rows se) u v) ⟨u,v,rfl,ht⟩
      cases se <;> simp only [world, Bool.false_eq_true, ite_false, ite_true, cornerX] at h ⊢
      · linarith [h.2.2]
      · linarith [h.1.2]
    wallY := by
      intro u v ht
      have h := walls (.row se 0) (world L se (rows se) u v) ⟨u,v,rfl,ht⟩
      cases se
      · exact h.1.1
      · exact h.2.1 }
  have atip (se : Bool) :
      footprint false L a b x y rows (.row se 0) (world L se (rows se) (1/2) (1/2)) := by
    refine ⟨_,_,rfl,?_⟩
    simp only [Bool.false_eq_true, ite_false, (rows se).anchor, Tile.closed]
    norm_num
  have noTip (se : Bool) := separation (.row se 0) .middle (by decide +revert)
    _ (atip se)
  apply endpoint (r true) (r false) hL hx hy unit ha hb
  · have h := noTip true
    simp [footprint,world,cornerX,cornerY] at h
    unfold Row.px Row.py
    dsimp [r]
    convert h using 1 <;> ring
  · have h := noTip false
    simp [footprint,world,cornerX,cornerY] at h
    unfold Row.px Row.py
    dsimp [r]
    convert h using 1 <;> ring

/-- An easier sufficient box test in the frame of the *container* corner.
At the reference pose centres are (3.5-i,0.5), and angles are zero. -/
structure CapturedRow where
  tile : Fin 4 → Tile
  unit : ∀ i, (tile i).c^2+(tile i).s^2=1
  cpos : ∀ i, 0 ≤ (tile i).c
  tilt : ∀ i, |(tile i).s| ≤ 1/32
  xbox : ∀ i, |(tile i).x-(7/2-(i.val:ℝ))| ≤ 1/32
  ybox : ∀ i, |(tile i).y-1/2| ≤ 1/32

private theorem cos_box {c s : ℝ} (hu : c^2+s^2=1) (hc : 0≤c) (hs : |s|≤1/32) :
    1023/1024 ≤ c ∧ c ≤ 1 := by
  have h : c≤1 := by nlinarith [sq_nonneg s]
  have := mul_self_le_mul_self (abs_nonneg s) hs
  rw [← sq, sq_abs] at this
  exact ⟨by nlinarith [mul_nonneg hc (sub_nonneg.mpr h)],h⟩

def relative (t p : Tile) : Tile :=
  ⟨p.c*(t.x-p.x)+p.s*(t.y-p.y), -p.s*(t.x-p.x)+p.c*(t.y-p.y),
   p.c*t.c+p.s*t.s, p.c*t.s-p.s*t.c⟩

def CapturedRow.pose (r : CapturedRow) : RowPose := by
  let p := r.tile 0
  have cp := cos_box (r.unit 0) (r.cpos 0) (r.tilt 0)
  have sp := r.tilt 0
  have cov (i : Fin 4) :
      |(relative (r.tile i) p).x+(i.val:ℝ)| ≤ 1/6 ∧
      |(relative (r.tile i) p).y| ≤ 1/5 := by
    let t := r.tile i
    let k : ℝ := i.val
    let ex := t.x-p.x+k
    let ey := t.y-p.y
    have hk : 0 ≤ k := by dsimp [k]; positivity
    have hk3 : k ≤ 3 := by dsimp [k]; exact_mod_cast (show i.val ≤ 3 by omega)
    have h0 := abs_le.mp (r.xbox 0); norm_num at h0
    have h1 := abs_le.mp (r.xbox i)
    have h2 := abs_le.mp (r.ybox 0); have h3 := abs_le.mp (r.ybox i)
    have hEx : |ex| ≤ 1/16 := by rw [abs_le]; dsimp [ex,t,p,k]; constructor <;> linarith
    have hEy : |ey| ≤ 1/16 := by rw [abs_le]; dsimp [ey,t,p]; constructor <;> linarith
    have pc : |p.c| ≤ 1 := by rw [abs_of_nonneg (r.cpos 0)]; exact cp.2
    have prod {a b A B : ℝ} (ha : |a|≤A) (hb : |b|≤B) : |a*b|≤A*B := by
      rw [abs_mul]; exact mul_le_mul ha hb (abs_nonneg _) ((abs_nonneg _).trans ha)
    have x1 := prod pc hEx; have x2 := prod sp hEy
    have y1 := prod pc hEy; have y2 := prod sp hEx
    have a : |k*(1-p.c)|≤3*(1/1024:ℝ) := by
      apply prod <;> rw [abs_of_nonneg (by first | exact hk | exact sub_nonneg.mpr cp.2)]
      · exact hk3
      · dsimp [p]; linarith [cp.1]
    have b := prod (show |k| ≤ 3 by rwa [abs_of_nonneg hk]) sp
    have xx : (relative t p).x+k = p.c*ex+p.s*ey+k*(1-p.c) := by dsimp [relative,ex,ey]; ring
    have yy : (relative t p).y = k*p.s-p.s*ex+p.c*ey := by dsimp [relative,ex,ey]; ring
    change |(relative t p).x+k| ≤ 1/6 ∧ |(relative t p).y| ≤ 1/5
    rw [xx,yy]
    constructor
    · linarith [abs_add_le (p.c*ex+p.s*ey) (k*(1-p.c)), abs_add_le (p.c*ex) (p.s*ey)]
    · linarith [abs_add_le (k*p.s-p.s*ex) (p.c*ey), show |k*p.s-p.s*ex| ≤ |k*p.s|+|p.s*ex| by simpa using abs_sub_le (k*p.s) 0 (p.s*ex)]
  refine { X := p.x, Y := p.y, c := p.c, s := p.s, unit := r.unit 0,
           cpos := r.cpos 0, stilt := sp, xloc := ?_, yloc := r.ybox 0,
           t := fun i => relative (r.tile i) p, anchor := ?_, tunit := ?_, tc := ?_, ts := ?_,
           tx := fun i => (cov i).1, ty := fun i => (cov i).2 }
  · simpa using r.xbox 0
  · change relative p p = _
    simp only [relative,sub_self,mul_zero,add_zero,mul_comm p.s p.c]
    congr 1
    nlinarith [r.unit 0]
  · intro i
    dsimp [relative,p]
    linear_combination ((r.tile i).c^2+(r.tile i).s^2)*(r.unit 0) + r.unit i
  · intro i
    have ci := cos_box (r.unit i) (r.cpos i) (r.tilt i)
    have h := mul_le_mul cp.1 ci.1 (by norm_num : (0:ℝ) ≤ 1023/1024) (r.cpos 0)
    have b := mul_le_mul sp (r.tilt i) (abs_nonneg _) (by norm_num : (0:ℝ)≤1/32)
    rw [← abs_mul, abs_le] at b
    dsimp [relative,p]; linarith
  · intro i
    have ci := cos_box (r.unit i) (r.cpos i) (r.tilt i)
    have b1 := mul_le_mul cp.2 (r.tilt i) (abs_nonneg _) (by norm_num : (0:ℝ)≤1)
    have b2 := mul_le_mul sp ci.2 (r.cpos i) (by norm_num : (0:ℝ)≤1/32)
    dsimp [relative,p]
    have h := abs_sub_le ((r.tile 0).c*(r.tile i).s) 0 ((r.tile 0).s*(r.tile i).c)
    simp only [sub_zero,zero_sub,abs_neg,abs_mul,abs_of_nonneg (r.cpos 0),abs_of_nonneg (r.cpos i)] at h
    linarith


private theorem relative_mem (strict : Bool) (t p : Tile) (hu : p.c^2+p.s^2=1) (u v : ℝ) :
    (if strict then (relative t p).inside u v else (relative t p).closed u v) →
    (if strict then t.inside (p.x+p.c*u-p.s*v) (p.y+p.s*u+p.c*v)
     else t.closed (p.x+p.c*u-p.s*v) (p.y+p.s*u+p.c*v)) := by
  let q := relative t p
  have h1 : q.c*(u-q.x)+q.s*(v-q.y) =
      t.c*(p.x+p.c*u-p.s*v-t.x)+t.s*(p.y+p.s*u+p.c*v-t.y) := by
    dsimp [q,relative]; linear_combination (t.c*(p.x-t.x)+t.s*(p.y-t.y))*hu
  have h2 : -q.s*(u-q.x)+q.c*(v-q.y) =
      -t.s*(p.x+p.c*u-p.s*v-t.x)+t.c*(p.y+p.s*u+p.c*v-t.y) := by
    dsimp [q,relative]; linear_combination (-t.s*(p.x-t.x)+t.c*(p.y-t.y))*hu
  change (if strict then q.inside u v else q.closed u v) → _
  cases strict <;> simp only [Bool.false_eq_true, ite_false, ite_true, Tile.closed, Tile.inside, h1, h2] <;> exact id

/-- Board-coordinate membership for the nine specified squares. Row data are
supplied in the SE and NW corner frames, independent of the innermost tile. -/
def boardFootprint (strict : Bool) (L a b x y : ℝ) (rows : Bool → CapturedRow)
    (role : Role) (z : ℝ × ℝ) : Prop :=
  match role with
  | .row se i =>
    let u := if se then L-z.1 else L-z.2
    let v := if se then z.2 else z.1
    if strict then ((rows se).tile i).inside u v else ((rows se).tile i).closed u v
  | .middle => if strict then ¬ Outside a b (z.1-x) (z.2-y)
      else |a*(z.1-x)-b*(z.2-y)| ≤ 1/2 ∧ |b*(z.1-x)+a*(z.2-y)| ≤ 1/2

private theorem board_mem (strict : Bool) (L a b x y : ℝ) (rows : Bool → CapturedRow)
    (role : Role) (z : ℝ × ℝ) :
    footprint strict L a b x y (fun se => (rows se).pose) role z →
    boardFootprint strict L a b x y rows role z := by
  cases role with
  | middle => exact id
  | row se i =>
    rintro ⟨u,v,rfl,h⟩
    have m := relative_mem strict ((rows se).tile i) ((rows se).tile 0) ((rows se).unit 0) u v h
    cases se <;>
      simpa only [boardFootprint, world, Bool.false_eq_true, ite_false, ite_true,
        sub_sub_cancel, cornerX, cornerY, CapturedRow.pose] using m

/-- A sufficient condition stated entirely using physical tile poses, wall
containment and pairwise separation. The other 18 tiles can be arbitrary. -/
theorem captured_boxes_bound {L a b x y : ℝ} (rows : Bool → CapturedRow)
    (hL : L ∈ Set.Icc (565/100:ℝ) (5708/1000))
    (hx : x ∈ Set.Icc (13/10:ℝ) (156/100)) (hy : y ∈ Set.Icc (13/10:ℝ) (156/100))
    (unit : a^2+b^2 = 1) (ha : a ∈ Set.Icc (3/5:ℝ) (4/5)) (hb : b ∈ Set.Icc (3/5:ℝ) (4/5))
    (walls : ∀ k z, boardFootprint false L a b x y rows k z →
      z.1 ∈ Set.Icc 0 L ∧ z.2 ∈ Set.Icc 0 L)
    (separation : ∀ k j, k ≠ j → ∀ z, boardFootprint false L a b x y rows k z →
      ¬ boardFootprint true L a b x y rows j z) : 5 + Real.sqrt 2/2 ≤ L := by
  apply nine_square_bound (fun se => (rows se).pose) hL hx hy unit ha hb
  · exact fun k z h => walls k z (board_mem false _ _ _ _ _ _ _ _ h)
  · exact fun k j ne z hk hj => separation k j ne z (board_mem false _ _ _ _ _ _ _ _ hk)
      (board_mem true _ _ _ _ _ _ _ _ hj)

#print axioms captured_boxes_bound

/-- On a line of constant height the indicated unit segment lies in the tile. -/
private theorem chord_with_local_offset (v : ℝ) (t : Tile) (hu : t.c^2+t.s^2=1) (hc : 99/100 ≤ t.c)
    (clear : |(t.y-v)/t.c| + |t.s|/2 < 1/2) {d : ℝ} (hd : |d|≤1/2) :
    let u := t.x+(t.y-v)*t.s/t.c+d
    t.closed u v ∧ (|t.c*d|<1/2 → t.inside u v) := by
  dsimp only
  have hp : 0<t.c := by linarith
  have hc1 : t.c≤1 := by nlinarith [sq_nonneg t.s]
  have hv : |(t.y-v)/t.c+t.s*d| < 1/2 := by
    have hs := mul_le_mul_of_nonneg_left hd (abs_nonneg t.s)
    rw [← abs_mul] at hs
    linarith [abs_add_le ((t.y-v)/t.c) (t.s*d)]
  let u := t.x+(t.y-v)*t.s/t.c+d
  have A : t.c*(u-t.x)+t.s*(v-t.y) = t.c*d := by dsimp [u]; field_simp; ring
  have B : -t.s*(u-t.x)+t.c*(v-t.y) = -((t.y-v)/t.c+t.s*d) := by
    dsimp [u]; field_simp; linear_combination (v-t.y)*hu
  have hh : |t.c*d| ≤ |d| := by
    rw [abs_mul, abs_of_pos hp]; nlinarith [mul_nonneg (sub_nonneg.mpr hc1) (abs_nonneg d)]
  change t.closed u _ ∧ (_ → t.inside u _)
  simpa only [Tile.closed,Tile.inside,A,B,abs_neg] using
    And.intro (And.intro (hh.trans hd) hv.le) (fun (h : |t.c*d|<1/2) => And.intro h hv)

theorem chord_from_clearance (v : ℝ) (t : Tile) (hu : t.c^2+t.s^2=1) (hc : 99/100 ≤ t.c)
    (clear : |(t.y-v)/t.c| + |t.s|/2 < 1/2) {d : ℝ} (hd : |d|≤1/2) :
    let u := t.x+(t.y-v)*t.s/t.c+d
    t.closed u v ∧ (|d|<1/2 → t.inside u v) := by
  dsimp only
  have hp : 0<t.c := by linarith
  have hc1 : t.c≤1 := by nlinarith [sq_nonneg t.s]
  obtain ⟨closed, inside⟩ := chord_with_local_offset v t hu hc clear hd
  refine ⟨closed, fun h => inside ?_⟩
  rw [abs_mul, abs_of_pos hp]
  exact (mul_le_of_le_one_left (abs_nonneg d) hc1).trans_lt h

theorem chord_at_height (v : ℝ) (t : Tile) (hu : t.c^2+t.s^2=1) (hc : 99/100 ≤ t.c)
    (hs : |t.s| ≤ 2/25) (hy : |t.y-v| ≤ 9/20) {d : ℝ} (hd : |d|≤1/2) :
    let u := t.x+(t.y-v)*t.s/t.c+d
    t.closed u v ∧ (|d|<1/2 → t.inside u v) := by
  apply chord_from_clearance v t hu hc _ hd
  have h : |(t.y-v)/t.c| ≤ 5/11 := by
    rw [abs_div, abs_of_pos (by linarith : 0<t.c), div_le_iff₀ (by linarith)]; linarith
  linarith

theorem offset_chord (t : Tile) (hu : t.c^2+t.s^2=1) (hc : 99/100 ≤ t.c)
    (hs : |t.s| ≤ 2/25) (hy : |t.y-1/4| ≤ 9/20) {d : ℝ} (hd : |d|≤1/2) :
    let u := t.x+(t.y-1/4)*t.s/t.c+d
    t.closed u (1/4) ∧ (|d|<1/2 → t.inside u (1/4)) := by
  exact chord_at_height (1/4) t hu hc hs hy hd

/-- The common line is a quarter unit toward the interior from the anchor
centre. The far wall at its fourth chord gives the first depth bound. -/
theorem offset_support {c s px py a b : ℝ}
    (hu : c^2+s^2=1) (hc : 0≤c) (hs : |s|≤1/32)
    (hx : 4*c-s/4≤px) (hy : c≤py) (hy' : c+s≤py)
    (ha : a ∈ Set.Icc (3/5:ℝ) (4/5)) (hb : b ∈ Set.Icc (3/5:ℝ) (4/5)) :
    4*a+b ≤ a*px+b*py := by
  obtain ⟨a0,a1⟩ := ha; obtain ⟨b0,b1⟩ := hb
  have hc1 : c≤1 := by nlinarith [sq_nonneg s]
  have loss : 1-c ≤ |s|/32 := by
    nlinarith [sq_abs s, mul_nonneg hc (sub_nonneg.mpr hc1),
      mul_nonneg (abs_nonneg s) (sub_nonneg.mpr hs)]
  have bound : (4*a+b)*(1-c) ≤ |s|/8 := by
    nlinarith [mul_nonneg (show 0≤4-(4*a+b) by linarith) (sub_nonneg.mpr hc1)]
  have X := mul_le_mul_of_nonneg_left hx (by linarith : 0≤a)
  rcases le_total 0 s with h|h
  · rw [abs_of_nonneg h] at bound
    nlinarith [mul_le_mul_of_nonneg_left hy' (by linarith : 0≤b),
      mul_nonneg (show 0≤b-a/4-1/8 by linarith) h]
  · rw [abs_of_nonpos h] at bound
    nlinarith [mul_le_mul_of_nonneg_left hy (by linarith : 0≤b),
      mul_nonneg (show 0≤a/4-1/8 by linarith) (neg_nonneg.mpr h)]

/-- w is the distance from the selected chord line to the parallel
side through the anchor tip. The usable chord heights are 1/4 through 7/20. -/
theorem variable_support_margin {w c s px py a b : ℝ} (hw : w ∈ Set.Icc (3/20:ℝ) (1/4))
    (hu : c^2+s^2=1) (hc : 0≤c) (hs : |s|≤7/100) (hsw : |s|≤(12/25)*(59/100)*w)
    (hx : 4*c-w*s≤px) (hy : c≤py) (hy' : c+s≤py)
    (ha : a ∈ Set.Icc (59/100:ℝ) (81/100)) (hb : b ∈ Set.Icc (59/100:ℝ) (81/100)) :
    4*a+b+s^2/100 ≤ a*px+b*py := by
  obtain ⟨a0,a1⟩ := ha; obtain ⟨b0,b1⟩ := hb; obtain ⟨w0,w1⟩ := hw
  have hc1 : c≤1 := by nlinarith [sq_nonneg s]
  have small := mul_nonneg (abs_nonneg s) (sub_nonneg.mpr hs)
  have cl : 49/50 ≤ c := by nlinarith [sq_abs s, mul_nonneg hc (sub_nonneg.mpr hc1)]
  have loss : (49/25)*(1-c) ≤ |s|^2 := by
    nlinarith [sq_abs s, mul_nonneg (sub_nonneg.mpr cl) (sub_nonneg.mpr hc1)]
  have coeff := mul_nonneg (show 0≤81/20-(4*a+b) by linarith) (sub_nonneg.mpr hc1)
  have loss' : (4*a+b)*(1-c)+s^2/100 ≤ (25/12)*|s|^2 := by nlinarith [sq_abs s, sq_nonneg s]
  have negBound : (4*a+b)*(1-c)+s^2/100 ≤ ((59/100)*w)*|s| := by
    nlinarith [mul_nonneg (abs_nonneg s) (sub_nonneg.mpr hsw)]
  have posBound : (4*a+b)*(1-c)+s^2/100 ≤ (7/48)*|s| := by nlinarith
  have aw0 := mul_le_mul_of_nonneg_right a0 (by linarith : 0≤w)
  have aw1 := mul_le_mul a1 w1 (by linarith : 0≤w) (by norm_num : (0:ℝ)≤81/100)
  have X := mul_le_mul_of_nonneg_left hx (by linarith : 0≤a)
  rcases le_total 0 s with h|h
  · rw [abs_of_nonneg h] at posBound
    nlinarith [mul_le_mul_of_nonneg_left hy' (by linarith : 0≤b),
      mul_nonneg (show 0≤b-a*w-7/48 by linarith) h]
  · rw [abs_of_nonpos h] at negBound
    nlinarith [mul_le_mul_of_nonneg_left hy (by linarith : 0≤b),
      mul_nonneg (show 0≤a*w-(59/100)*w by linarith) (neg_nonneg.mpr h)]

theorem variable_support {w c s px py a b : ℝ} (hw : w ∈ Set.Icc (3/20:ℝ) (1/4))
    (hu : c^2+s^2=1) (hc : 0≤c) (hs : |s|≤7/100) (hsw : |s|≤(12/25)*(59/100)*w)
    (hx : 4*c-w*s≤px) (hy : c≤py) (hy' : c+s≤py)
    (ha : a ∈ Set.Icc (59/100:ℝ) (81/100)) (hb : b ∈ Set.Icc (59/100:ℝ) (81/100)) :
    4*a+b ≤ a*px+b*py := by
  have bound := variable_support_margin hw hu hc hs hsw hx hy hy' ha hb
  nlinarith [sq_nonneg s]

private theorem ordered_chord_step {m : Fin 4 → ℝ}
    (loc : ∀ i, |m i+(i.val:ℝ)| ≤ 1/4)
    (apart : ∀ i j, i ≠ j → ∀ z : ℝ,
      |z-m i| < 1/2 → ¬ |z-m j| < 1/2)
    (i j : Fin 4) (hij : j.val=i.val+1) : m j+1≤m i := by
  have hi := abs_le.mp (loc i); have hj := abs_le.mp (loc j)
  have hv : (j.val:ℝ)=(i.val:ℝ)+1 := by exact_mod_cast hij
  by_contra! h
  apply apart i j (by intro he; subst j; omega) ((m i+m j)/2)
  · rw [abs_lt]; constructor <;> linarith
  · rw [abs_lt]; constructor <;> linarith

/-- Four disjoint chords with ordered centres. The far endpoint is
at least 7/2 from the centre of the first chord in the negative direction. -/
theorem fourth_chord {m : Fin 4 → ℝ} (h0 : m 0=0)
    (loc : ∀ i, |m i+(i.val:ℝ)| ≤ 1/4)
    (apart : ∀ i j : Fin 4, i ≠ j → ∀ z : ℝ,
      |z-m i| < 1/2 → ¬ |z-m j| < 1/2) : m 3-1/2 ≤ -(7/2) := by
  have step := ordered_chord_step loc apart
  linarith [step 0 1 rfl,step 1 2 rfl,step 2 3 rfl]

theorem offset_depth {X Y c s f : ℝ} (hc : 0≤c) (hf : f≤ -(7/2))
    (wall : 0≤X+c*f-s/4) (bottom1 : 0≤Y+(s-c)/2) (bottom2 : 0≤Y-(s+c)/2) :
    4*c-s/4≤X+(c-s)/2 ∧ c≤Y+(s+c)/2 ∧ c+s≤Y+(s+c)/2 := by
  have := mul_le_mul_of_nonneg_left hf hc
  constructor
  · linarith
  · constructor <;> linarith

#print axioms weighted_span_with_margins
#print axioms weighted_span_from_offsets
#print axioms anchor_tilts_at_endpoint
#print axioms margins_at_endpoint
#print axioms anchor_position_of_tight_support
#print axioms bisector_at_endpoint
#print axioms endpoint_from_offsets
#print axioms endpoint_support
#print axioms fourth_chord
theorem variable_depth {X c s f v : ℝ} (hc : 0≤c) (hf : f≤ -(7/2))
    (wall : 0≤X+c*f-s*v) : 4*c-(1/2-v)*s≤X+(c-s)/2 := by
  nlinarith [mul_le_mul_of_nonneg_left hf hc]

/-- Row-to-tip bridge for the interval projection check. All locations are
in the anchor frame except X,Y and the resulting weighted tip coordinates,
which are measured from the container corner. -/
theorem projected_row_support_margin (t : Fin 4 → Tile) {X Y c s v a b : ℝ}
    (anchor : t 0 = ⟨0,0,1,0⟩) (unit : ∀ i, (t i).c^2+(t i).s^2=1)
    (cosine : ∀ i, 99/100 ≤ (t i).c)
    (clear : ∀ i, |((t i).y-v)/(t i).c|+|(t i).s|/2 < 1/2)
    (loc : ∀ i, |(t i).x+((t i).y-v)*(t i).s/(t i).c + (i.val:ℝ)| ≤ 1/4)
    (apart : ∀ i j, i ≠ j → ∀ x y, (t i).inside x y → ¬ (t j).inside x y)
    (wall : ∀ u, (t 3).closed u v → 0≤X+c*u-s*v)
    (bottom1 : 0≤Y+(s-c)/2) (bottom2 : 0≤Y-(s+c)/2)
    (hu : c^2+s^2=1) (hc : 0≤c) (hs : |s|≤7/100)
    (hsw : |s|≤(12/25)*(59/100)*(1/2-v))
    (hv : 1/2-v ∈ Set.Icc (3/20:ℝ) (1/4))
    (ha : a ∈ Set.Icc (59/100:ℝ) (81/100)) (hb : b ∈ Set.Icc (59/100:ℝ) (81/100)) :
    4*a+b+s^2/100 ≤ a*(X+(c-s)/2)+b*(Y+(s+c)/2) := by
  let m (i : Fin 4) := (t i).x+((t i).y-v)*(t i).s/(t i).c
  have seg (i : Fin 4) {d : ℝ} (hd : |d|≤1/2) :
      (t i).closed (m i+d) v ∧ (|d|<1/2 → (t i).inside (m i+d) v) :=
    chord_from_clearance v (t i) (unit i) (cosine i) (clear i) hd
  have interior (i : Fin 4) (z : ℝ) (h : |z-m i|<1/2) : (t i).inside z v := by
    simpa only [add_sub_cancel] using (seg i h.le).2 h
  have h0 : m 0=0 := by simp [m,anchor]
  have far := fourth_chord h0 loc (fun i j ne z hi hj =>
    apart i j ne z v (interior i z hi) (interior j z hj))
  have tip := (seg 3 (show |(-(1/2):ℝ)|≤1/2 by norm_num)).1
  have fw : 0≤X+c*(m 3-1/2)-s*v := wall _ (by simpa only [sub_eq_add_neg] using tip)
  apply variable_support_margin hv hu hc hs hsw (variable_depth hc far fw) <;> first | exact ha | exact hb | linarith

theorem projected_row_support (t : Fin 4 → Tile) {X Y c s v a b : ℝ}
    (anchor : t 0 = ⟨0,0,1,0⟩) (unit : ∀ i, (t i).c^2+(t i).s^2=1)
    (cosine : ∀ i, 99/100 ≤ (t i).c)
    (clear : ∀ i, |((t i).y-v)/(t i).c|+|(t i).s|/2 < 1/2)
    (loc : ∀ i, |(t i).x+((t i).y-v)*(t i).s/(t i).c + (i.val:ℝ)| ≤ 1/4)
    (apart : ∀ i j, i ≠ j → ∀ x y, (t i).inside x y → ¬ (t j).inside x y)
    (wall : ∀ u, (t 3).closed u v → 0≤X+c*u-s*v)
    (bottom1 : 0≤Y+(s-c)/2) (bottom2 : 0≤Y-(s+c)/2)
    (hu : c^2+s^2=1) (hc : 0≤c) (hs : |s|≤7/100)
    (hsw : |s|≤(12/25)*(59/100)*(1/2-v))
    (hv : 1/2-v ∈ Set.Icc (3/20:ℝ) (1/4))
    (ha : a ∈ Set.Icc (59/100:ℝ) (81/100)) (hb : b ∈ Set.Icc (59/100:ℝ) (81/100)) :
    4*a+b ≤ a*(X+(c-s)/2)+b*(Y+(s+c)/2) := by
  have bound := projected_row_support_margin t anchor unit cosine clear loc apart wall
    bottom1 bottom2 hu hc hs hsw hv ha hb
  nlinarith [sq_nonneg s]

/-- Once an axis-aligned anchor reaches the wall at exactly the
four-chord depth, every tile in the projected row is axis-aligned and
its longitudinal centre is fixed. -/
theorem row_alignment_at_equality (t : Fin 4 → Tile) {v : ℝ}
    (anchor : t 0 = ⟨0,0,1,0⟩) (unit : ∀ i, (t i).c^2+(t i).s^2=1)
    (cosine : ∀ i, 99/100 ≤ (t i).c)
    (clear : ∀ i, |((t i).y-v)/(t i).c|+|(t i).s|/2 < 1/2)
    (loc : ∀ i, |(t i).x+((t i).y-v)*(t i).s/(t i).c + (i.val:ℝ)| ≤ 1/4)
    (apart : ∀ i j, i ≠ j → ∀ u, (t i).closed u v → ¬ (t j).inside u v)
    (wall : ∀ u, (t 3).closed u v → -(7/2)≤u) :
    ∀ i, (t i).s=0 ∧ (t i).x = -(i.val:ℝ) := by
  let m (i : Fin 4) := (t i).x+((t i).y-v)*(t i).s/(t i).c
  have segment (i : Fin 4) {d : ℝ} (hd : |d|≤1/2) :
      (t i).closed (m i+d) v ∧ (|(t i).c*d|<1/2 → (t i).inside (m i+d) v) :=
    chord_with_local_offset v (t i) (unit i) (cosine i) (clear i) hd
  have interior (i : Fin 4) (z : ℝ) (hz : |z-m i|<1/2) : (t i).inside z v := by
    have hc : 0 < (t i).c := by linarith [cosine i]
    have hc1 : (t i).c≤1 := by nlinarith [unit i, sq_nonneg (t i).s]
    have h := (segment i hz.le).2 (show |(t i).c*(z-m i)|<1/2 by
      rw [abs_mul, abs_of_pos hc]
      exact (mul_le_of_le_one_left (abs_nonneg _) hc1).trans_lt hz)
    simpa only [add_sub_cancel] using h
  have step := ordered_chord_step (m:=m) loc (fun i j ne z hi hj =>
    apart i j ne z (interior_closed (interior i z hi)) (interior j z hj))
  have start : m 0=0 := by simp [m,anchor]
  have finish : -(7/2) ≤ m 3 + (-(1/2)) :=
    wall _ (segment 3 (show |(-(1/2):ℝ)|≤1/2 by norm_num)).1
  have pos (i : Fin 4) : m i= -(i.val:ℝ) := by
    have a := step 0 1 rfl
    have b := step 1 2 rfl
    have c := step 2 3 rfl
    fin_cases i <;> norm_num at * <;> linarith
  have aligned (i j : Fin 4) (ne : i ≠ j) (touch : m i + (-(1/2)) = m j + 1/2) :
      (t j).s=0 := by
    by_contra hn
    have hc : 0 < (t j).c := by linarith [cosine j]
    have hc1 : (t j).c<1 := by
      nlinarith [unit j, sq_pos_of_ne_zero hn]
    have inside := (segment j (show |(1/2:ℝ)|≤1/2 by norm_num)).2 (show
        |(t j).c*(1/2)|<1/2 by rw [abs_of_pos (by positivity)]; linarith)
    rw [← touch] at inside
    exact apart i j ne _ (segment i (show |(-(1/2):ℝ)|≤1/2 by norm_num)).1 inside
  have orient (i : Fin 4) : (t i).s=0 := by
    fin_cases i
    · simp [anchor]
    · exact aligned 0 1 (by decide) (by rw [pos 0, pos 1]; norm_num)
    · exact aligned 1 2 (by decide) (by rw [pos 1, pos 2]; norm_num)
    · exact aligned 2 3 (by decide) (by rw [pos 2, pos 3]; norm_num)
  intro i
  exact ⟨orient i, by simpa [m, orient i] using pos i⟩

/-- The closed corners of the two axis-aligned tiles face the diamond in
opposite quadrants. Its diagonal width adds to their combined unit offsets. -/
theorem diagonal_gap_between_axis_corners {x y loX loY hiX hiY : ℝ}
    (llx : loX+1/2 ≤ x) (lly : loY+1/2 ≤ y)
    (urx : x ≤ hiX-1/2) (ury : y ≤ hiY-1/2)
    (apartLo : ¬ (⟨x,y,Real.sqrt 2/2,Real.sqrt 2/2⟩ : Tile).inside (loX+1/2) (loY+1/2))
    (apartHi : ¬ (⟨x,y,Real.sqrt 2/2,Real.sqrt 2/2⟩ : Tile).inside (hiX-1/2) (hiY-1/2)) :
    2+Real.sqrt 2 ≤ hiX+hiY-loX-loY := by
  let d : ℝ := Real.sqrt 2/2
  have pos : 0<d := by dsimp [d]; positivity
  have unit : d*d=1/2 := by dsimp [d]; nlinarith [Real.sq_sqrt (show (0:ℝ)≤2 by norm_num)]
  have outside {u v : ℝ} (notInside : ¬ (⟨x,y,d,d⟩ : Tile).inside (x+u) (y+v)) :
      d ≤ |u|+|v| := by
    by_contra! h
    have length : d*(|u|+|v|)<1/2 := by nlinarith [mul_lt_mul_of_pos_left h pos]
    have direction (z : ℝ) (hz : |z|≤|u|+|v|) : |d*z|<1/2 := by
      rw [abs_mul, abs_of_pos pos]
      exact (mul_le_mul_of_nonneg_left hz pos.le).trans_lt length
    apply notInside
    change |d*(x+u-x)+d*(y+v-y)|<1/2 ∧ |-d*(x+u-x)+d*(y+v-y)|<1/2
    constructor
    · convert direction (u+v) (abs_add_le u v) using 1; ring
    · convert direction (-u+v) (by simpa only [abs_neg] using abs_add_le (-u) v) using 1; ring
  have A := outside (u:=loX+1/2-x) (v:=loY+1/2-y) (by
    rw [show x+(loX+1/2-x)=loX+1/2 by ring,show y+(loY+1/2-y)=loY+1/2 by ring]
    exact apartLo)
  have B := outside (u:=hiX-1/2-x) (v:=hiY-1/2-y) (by
    rw [show x+(hiX-1/2-x)=hiX-1/2 by ring,show y+(hiY-1/2-y)=hiY-1/2 by ring]
    exact apartHi)
  rw [abs_of_nonpos (by linarith : loX+1/2-x≤0), abs_of_nonpos (by linarith : loY+1/2-y≤0)] at A
  rw [abs_of_nonneg (by linarith : 0≤hiX-1/2-x), abs_of_nonneg (by linarith : 0≤hiY-1/2-y)] at B
  dsimp [d] at A B
  linarith

/-- A sine bound gives a rational lower bound on the nonnegative cosine. -/
theorem cosine_lower_of_sine_bound {c s eps : ℝ}
    (unit : c^2+s^2=1) (cosine : 0≤c) (sine : |s|≤eps) (small : eps<1) :
    1-eps^2/(2-eps^2) ≤ c := by
  have enonneg : 0≤eps := (abs_nonneg s).trans sine
  have sq : s^2≤eps^2 := by nlinarith [sq_abs s,mul_nonneg (sub_nonneg.mpr sine) (add_nonneg enonneg (abs_nonneg s))]
  have cle : c≤1 := by nlinarith [sq_nonneg s]
  have first : 1-eps^2≤c := by nlinarith [mul_nonneg cosine (sub_nonneg.mpr cle)]
  have ep : 0<2-eps^2 := by nlinarith [mul_nonneg enonneg (sub_nonneg.mpr small.le)]
  have loss : (1-c)*(2-eps^2)≤eps^2 := by
    nlinarith [mul_le_mul_of_nonneg_left (show 2-eps^2≤1+c by linarith) (sub_nonneg.mpr cle)]
  have bound := (le_div_iff₀ ep).2 loss
  linarith

/-- Near a diamond orientation, a corner outside the square must meet
the long face when the other square-frame component is strictly short. -/
theorem tilted_diamond_face {C S u v : ℝ}
    (positive : 0 ≤ C*(u+v)+S*(v-u))
    (short : |C*(v-u)-S*(u+v)| < Real.sqrt 2/2)
    (apart : ¬ (⟨0,0,(Real.sqrt 2/2)*(C-S),(Real.sqrt 2/2)*(C+S)⟩ : Tile).inside u v) :
    Real.sqrt 2/2 ≤ C*(u+v)+S*(v-u) := by
  let q : ℝ := Real.sqrt 2/2
  have hq : 0<q := by dsimp [q]; positivity
  have square : q*q=1/2 := by dsimp [q]; nlinarith [Real.sq_sqrt (show (0:ℝ)≤2 by norm_num)]
  by_contra! h
  have first : |q*(C*(u+v)+S*(v-u))|<1/2 := by
    rw [abs_mul,abs_of_pos hq,abs_of_nonneg positive]
    exact (mul_lt_mul_of_pos_left h hq).trans_eq square
  have second : |q*(C*(v-u)-S*(u+v))|<1/2 := by
    rw [abs_mul,abs_of_pos hq]
    exact (mul_lt_mul_of_pos_left short hq).trans_eq square
  apply apart
  change |q*(C-S)*(u-0)+q*(C+S)*(v-0)|<1/2 ∧
    |- (q*(C+S))*(u-0)+q*(C-S)*(v-0)|<1/2
  rw [show q*(C-S)*(u-0)+q*(C+S)*(v-0) = q*(C*(u+v)+S*(v-u)) by ring,
      show -(q*(C+S))*(u-0)+q*(C-S)*(v-0) = q*(C*(v-u)-S*(u+v)) by ring]
  exact ⟨first,second⟩

/-- Adding the two long-face inequalities keeps the same signed tilt
coefficient in both terms. -/
theorem sum_tilted_diamond_faces {C S eps u v w z : ℝ}
    (cosine : C≤1) (sine : |S|≤eps) (gaps : 0≤u+v+w+z)
    (lo : Real.sqrt 2/2 ≤ C*(u+v)+S*(v-u))
    (hi : Real.sqrt 2/2 ≤ C*(w+z)+S*(z-w)) :
    Real.sqrt 2 ≤ u+v+w+z+eps*|v-u+z-w| := by
  have cos_loss := mul_nonneg (sub_nonneg.mpr cosine) gaps
  have sin_bound : S*(v-u+z-w) ≤ eps*|v-u+z-w| :=
    (le_abs_self _).trans (by rw [abs_mul]; exact mul_le_mul_of_nonneg_right sine (abs_nonneg _))
  nlinarith only [lo,hi,cos_loss,sin_bound]

#print axioms cosine_lower_of_sine_bound
#print axioms tilted_diamond_face
#print axioms sum_tilted_diamond_faces
#print axioms diagonal_gap_between_axis_corners
#print axioms row_alignment_at_equality
#print axioms projected_row_support
#print axioms projected_row_support_margin

#print axioms variable_depth
#print axioms variable_support
#print axioms variable_support_margin
#print axioms chord_from_clearance
#print axioms offset_depth
#print axioms offset_chord
#print axioms offset_support
end S27Endpoint
