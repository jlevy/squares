import SqPack.O1.SelectorMet
import SqPack.O1.SelectorRayReach
import SqPack.O1.SelectorRayCore

/-!
# The reach of a row with a second ray, by the kind of the coordinate, in real and in whole numbers

`SelectorRound` for the rows of a `Shelf2`.

* `Axis.row8_bi`    : the least of the eight sides lies above its chords in the turn and in the coordinate, so the corners of a box decide;
* `Axis.row8_gets`  : it is a reach (`Gets`: `Reach` for a row that bends once, `Reach2` for a row with a second ray);
* `Axis.rowZ2_le`   : the whole number of the program (`SelectorRayCore`) is at most `2^30` times as large;
* `gets_row`, `gets_column` : between two reaches the tile claims every element of the row (of the column).
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

noncomputable section

namespace SqPack.O1

/-- With equal values at the three rays the shift function bends once. -/
theorem hat_same {m : ℝ} (hm : 1 < m) (e : ℝ) {p r : ℝ} (hp : 0 ≤ p) (hr : 0 ≤ r) : hat m e e e p r = e * min p r := by
  have ne : m-1 ≠ 0 := by linarith
  have wide : r ≤ m*r := by nlinarith
  have wide' : p ≤ m*p := by nlinarith
  unfold hat
  split_ifs with one two three
  · rw [min_eq_right (by linarith)]
  · rw [min_eq_right two]; field_simp; ring
  · rw [min_eq_left (by linarith)]; field_simp; ring
  · rw [min_eq_left (by linarith)]

theorem bend2_same {m : ℝ} (hm : 1 < m) (e a b : ℝ) : bend2 m e e e a b = e * bend a b := by
  unfold bend2 bend
  split_ifs
  · exact hat_same hm e (abs_nonneg a) (abs_nonneg b)
  · rw [hat_same hm e (abs_nonneg a) (abs_nonneg b)]; ring

theorem ray_same {m : ℝ} (hm : 1 < m) (h e X : ℝ) : ray h m e e e X = row h e X := by
  funext v; unfold ray row; rw [bend2_same hm]

theorem rayColumn_same {m : ℝ} (hm : 1 < m) (h e Y : ℝ) : rayColumn h m e e e Y = column h e Y := by
  funext v; unfold rayColumn column; rw [bend2_same hm]

end SqPack.O1

namespace SqPack.O1.Tangent

/-! ### The shift function in ticks -/

structure BendR where
  e : ℝ
  f : ℝ
  q : ℝ

def BendR.neg (x : BendR) : BendR := ⟨-x.e, -x.f, -x.q⟩
def BendR.far (x : BendR) (k : ℝ) : ℝ := x.e + (k-1)*x.f
def BendR.high (x : BendR) (k : ℝ) : ℝ := x.e + (k-1)*x.q
def BendR.F0 (x : BendR) (low : Bool) : ℝ := if low then 0 else x.f
def BendR.F1 (x : BendR) (low : Bool) (k : ℝ) : ℝ := if low then x.far k else x.e - x.f
def BendR.Q0 (x : BendR) (low : Bool) : ℝ := if low then 0 else x.q
def BendR.Q1 (x : BendR) (low : Bool) (k : ℝ) : ℝ := if low then x.high k else x.e - x.q

/-- A row that bends once. -/
def BendR.once (x : BendR) : Prop := x.f = 0 ∧ x.q = 0

theorem BendR.far_neg (x : BendR) (k : ℝ) : x.neg.far k = -x.far k := by unfold BendR.neg BendR.far; ring
theorem BendR.high_neg (x : BendR) (k : ℝ) : x.neg.high k = -x.high k := by unfold BendR.neg BendR.high; ring
theorem BendR.once_neg (x : BendR) : x.neg.once ↔ x.once := by unfold BendR.neg BendR.once; simp

/-- The numbers of the program in ticks. -/
def Bend.real (x : Bend) : BendR := ⟨(x.e:ℝ)/1073741824, (x.f:ℝ)/1073741824, (x.q:ℝ)/1073741824⟩

theorem Bend.real_plus (x : Bend) : (x.times 1).real = x.real := by unfold Bend.times Bend.real; simp
theorem Bend.real_minus (x : Bend) : (x.times (-1)).real = x.real.neg := by
  unfold Bend.times Bend.real BendR.neg; simp [neg_div]

theorem Bend.far_real (x : Bend) (k : ℤ) : ((x.far k : ℤ):ℝ) = 1073741824*x.real.far k := by unfold Bend.far Bend.real BendR.far; push_cast; ring
theorem Bend.high_real (x : Bend) (k : ℤ) : ((x.high k : ℤ):ℝ) = 1073741824*x.real.high k := by unfold Bend.high Bend.real BendR.high; push_cast; ring
theorem Bend.F0_real (x : Bend) (low : Bool) : ((x.F0 low : ℤ):ℝ) = 1073741824*x.real.F0 low := by
  unfold Bend.F0 Bend.real BendR.F0; cases low <;> simp; ring
theorem Bend.Q0_real (x : Bend) (low : Bool) : ((x.Q0 low : ℤ):ℝ) = 1073741824*x.real.Q0 low := by
  unfold Bend.Q0 Bend.real BendR.Q0; cases low <;> simp; ring
theorem Bend.F1_real (x : Bend) (low : Bool) (k : ℤ) : ((x.F1 low k : ℤ):ℝ) = 1073741824*x.real.F1 low k := by
  unfold Bend.F1 BendR.F1
  cases low
  · simp only [Bool.false_eq_true, if_false]; unfold Bend.real; push_cast; ring
  · simp only [if_true]; exact x.far_real k
theorem Bend.Q1_real (x : Bend) (low : Bool) (k : ℤ) : ((x.Q1 low k : ℤ):ℝ) = 1073741824*x.real.Q1 low k := by
  unfold Bend.Q1 BendR.Q1
  cases low
  · simp only [Bool.false_eq_true, if_false]; unfold Bend.real; push_cast; ring
  · simp only [if_true]; exact x.high_real k

theorem Bend.once_real (x : Bend) : (x.f = 0 ∧ x.q = 0) ↔ x.real.once := by
  unfold Bend.real BendR.once
  simp

/-! ### The eight sides in real numbers -/

variable {a b : ℝ}

/-- Flat side with the shift `F0 + F1 σ`, steep side with the shift `Q0 + Q1 σ`. -/
def Axis.shift2 (A : Axis) (h : ℤ) (t : Turn) (n side : ℤ) (F0 F1 Q0 Q1 s v : ℝ) : ℝ := match A.kind with
  | .plain => Min.min ((h:ℝ)*t.rC + (h*t.rS + (side*(n-v)-F1))*s - F0)
      (h*t.rS + Min.min ((h*t.rC - (side*(n-v)-Q0))/s) ((h*t.rC - (side*(n-v)-Q0))*(2*t.rho-t.rho^2*s)) + Q1)
  | .near => if side*(n-A.base-h) = h then
        Min.min ((h:ℝ)*t.rC + (h*t.rS + (h-F1))*s + Min.min ((-side*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2))) (h*t.rlam*s - (-side*v) + Q1)
      else (h:ℝ)*t.rC + (h*t.rS + (side*(n-A.base-h)-F1))*s + Min.min ((-side*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2))
  | .regular => (h:ℝ)*t.rC + (h*t.rS + (side*(n-A.base-h-v)-F1))*s

def outA (low : Bool) (k : ℝ) : ℝ := if low then k+1 else k-1
def outB (low : Bool) (k : ℝ) : ℝ := if low then 1-k else k+1

/-- The four directions of the ray `k`. -/
def Axis.ray4 (A : Axis) (h : ℤ) (c k : ℝ) (low : Bool) (n side : ℤ) (x : BendR) (s v : ℝ) : ℝ :=
  Min.min (Min.min (1/k*(h*(outA low k+outB low k*s)*(c*(3-c^2*(1+s^2))/2)) + (1/k*(side*(n - A.coord h s v)) + -(x.far k)/k))
      (1/k*(h*(k+1+(k-1)*s)*(c*(3-c^2*(1+s^2))/2)) + (-(1/k)*(side*(n - A.coord h s v)) + x.far k/k)))
    (Min.min (h*(k+1+(k-1)*s)*(c*(3-c^2*(1+s^2))/2) + (k*(side*(n - A.coord h s v)) + -x.high k))
      (h*(outA low k+outB low k*s)*(c*(3-c^2*(1+s^2))/2) + (-k*(side*(n - A.coord h s v)) + x.high k)))

open Classical in
/-- The least of the eight sides; a row that bends once has four. -/
def Axis.row8 (A : Axis) (h : ℤ) (t : Turn) (c k : ℝ) (low : Bool) (n side : ℤ) (x : BendR) (s v : ℝ) : ℝ :=
  if x.once then A.row4 h t c n side x.e s v
  else Min.min (A.shift2 h t n side (x.F0 low) (x.F1 low k) (x.Q0 low) (x.Q1 low k) s v)
    (Min.min (Min.min (h*(1+s)*(c*(3-c^2*(1+s^2))/2)) (h*(c*(3-c^2*(1+s^2))) - |side*(n - A.coord h s v) - x.e|)) (A.ray4 h c k low n side x s v))

/-! ### Above the chords -/

theorem Axis.shift2_bi (A : Axis) (h : ℤ) (t : Turn) (n side : ℤ) (F0 F1 Q0 Q1 : ℝ) (order : a ≤ b) (away : A.kind = .plain → 0 < a) :
    Bi a b (A.shift2 h t n side F0 F1 Q0 Q1) := by
  obtain ⟨kind, base⟩ := A
  cases kind
  · have pos : 0 < a := away rfl
    have one : Bi a b (fun s v => (h:ℝ)*t.rC + (h*t.rS + (side*(n-v)-F1))*s - F0) := Bi.affine (h*t.rC-F0) (h*t.rS+side*n-F1) 0 (-side) fun s v => by ring
    have two : Bi a b (fun s v => (h:ℝ)*t.rS + Min.min ((h*t.rC - (side*(n-v)-Q0))/s) ((h*t.rC - (side*(n-v)-Q0))*(2*t.rho-t.rho^2*s)) + Q1) := by
      have three := ((Bi.affine (a := a) (b := b) ((h:ℝ)*t.rS) 0 0 0 (f := fun _ _ => (h:ℝ)*t.rS) fun s v => by ring).add
        (bi_steep pos order ((h:ℝ)*t.rC - side*n + Q0) (side:ℝ) t.rho)).add (Bi.affine (a := a) (b := b) Q1 0 0 0 (f := fun _ _ => Q1) fun s v => by ring)
      have same : (fun s v : ℝ => (h:ℝ)*t.rS + Min.min (((h:ℝ)*t.rC - side*n + Q0 + side*v)/s) (((h:ℝ)*t.rC - side*n + Q0 + side*v)*(2*t.rho-t.rho^2*s)) + Q1) =
          fun s v => (h:ℝ)*t.rS + Min.min ((h*t.rC - (side*(n-v)-Q0))/s) ((h*t.rC - (side*(n-v)-Q0))*(2*t.rho-t.rho^2*s)) + Q1 := by
        funext s v
        rw [show (h:ℝ)*t.rC - side*n + Q0 + side*v = h*t.rC - (side*(n-v)-Q0) by ring]
      rw [← same]
      exact three
    exact one.min two
  · have square := bi_square (a := a) (b := b) order (-(side:ℝ)) t.eta
    by_cases outer : side*(n-base-h) = h
    · have same : Axis.shift2 ⟨.near, base⟩ h t n side F0 F1 Q0 Q1 = fun s v : ℝ => Min.min ((h:ℝ)*t.rC + (h*t.rS + (h-F1))*s + Min.min ((-side*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2)))
          (h*t.rlam*s - (-side*v) + Q1) := by
        funext s v
        simp only [Axis.shift2]
        rw [if_pos outer]
      rw [same]
      have one : Bi a b (fun s _ => (h:ℝ)*t.rC + (h*t.rS + (h-F1))*s) := Bi.affine (h*t.rC) (h*t.rS+(h-F1)) 0 0 fun s v => by ring
      have two : Bi a b (fun s v => (h:ℝ)*t.rlam*s - (-side*v) + Q1) := Bi.affine Q1 (h*t.rlam) side 0 fun s v => by ring
      exact (one.add square).min two
    · have same : Axis.shift2 ⟨.near, base⟩ h t n side F0 F1 Q0 Q1 = fun s v : ℝ =>
          (h:ℝ)*t.rC + (h*t.rS + (side*(n-base-h)-F1))*s + Min.min ((-side*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2)) := by
        funext s v
        simp only [Axis.shift2]
        rw [if_neg outer]
      rw [same]
      have one : Bi a b (fun s _ => (h:ℝ)*t.rC + (h*t.rS + (side*(n-base-h)-F1))*s) := Bi.affine (h*t.rC) (h*t.rS+(side*(n-base-h)-F1)) 0 0 fun s v => by ring
      exact one.add square
  · exact Bi.affine (h*t.rC) (h*t.rS+side*(n-base-h)-F1) 0 (-side) fun s v => by simp only [Axis.shift2]; ring

/-- A multiple of the offset and a constant. -/
theorem Axis.scaled_bi (A : Axis) (h n side : ℤ) (g x : ℝ) : Bi a b (fun s v => g*(side*(n - A.coord h s v)) + x) := by
  obtain ⟨kind, base⟩ := A
  cases kind
  · exact Bi.affine (g*side*n+x) 0 (-g*side) 0 fun s v => by simp only [Axis.coord]; ring
  · exact Bi.affine (g*side*(n-base-h)+x) 0 0 (-g*side) fun s v => by simp only [Axis.coord]; ring
  · exact Bi.affine (g*side*(n-base-h)+x) 0 (-g*side) 0 fun s v => by simp only [Axis.coord]; ring

/-- The turns from `a` to `b` lie on the side `low` of `1/k`. -/
def Zone (k : ℝ) (low : Bool) (a b : ℝ) : Prop := if low then k*b ≤ 1 else 1 ≤ k*a

theorem Axis.ray4_bi (A : Axis) {h : ℤ} (hh : 0 ≤ h) {c k : ℝ} (hc : 0 ≤ c) (hk : 1 < k) {low : Bool} (n side : ℤ) (x : BendR) (zero : 0 ≤ a) (order : a ≤ b) (zone : Zone k low a b) :
    Bi a b (A.ray4 h c k low n side x) := by
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  have part : 0 ≤ 1/k := by positivity
  have out : Chord (fun s => h*(outA low k+outB low k*s)*(c*(3-c^2*(1+s^2))/2)) a b := by
    cases low
    · have pa : 0 ≤ (k+1)*a := mul_nonneg (by linarith) zero
      have pb : 0 ≤ (k+1)*b := mul_nonneg (by linarith) (zero.trans order)
      exact chord_shade hr hc (show 0 ≤ (k-1)+3*(k+1)*a by linarith) (show 0 ≤ (k-1)+3*(k+1)*b by linarith)
    · have zone' : k*b ≤ 1 := by simpa [Zone] using zone
      have zone'' : k*a ≤ 1 := (mul_le_mul_of_nonneg_left order (by linarith)).trans zone'
      exact chord_shade hr hc (show 0 ≤ (k+1)+3*(1-k)*a from outer_low hk zone'') (show 0 ≤ (k+1)+3*(1-k)*b from outer_low hk zone')
  have inn : Chord (fun s => h*(k+1+(k-1)*s)*(c*(3-c^2*(1+s^2))/2)) a b := by
    have pa : 0 ≤ (k-1)*a := mul_nonneg (by linarith) zero
    have pb : 0 ≤ (k-1)*b := mul_nonneg (by linarith) (zero.trans order)
    exact chord_shade hr hc (show 0 ≤ (k+1)+3*(k-1)*a by linarith) (show 0 ≤ (k+1)+3*(k-1)*b by linarith)
  exact (((Bi.ofTurn (out.mul part)).add (A.scaled_bi h n side (1/k) (-(x.far k)/k))).min ((Bi.ofTurn (inn.mul part)).add (A.scaled_bi h n side (-(1/k)) (x.far k/k)))).min
    (((Bi.ofTurn inn).add (A.scaled_bi h n side k (-x.high k))).min ((Bi.ofTurn out).add (A.scaled_bi h n side (-k) (x.high k))))

theorem Axis.row8_bi (A : Axis) {h : ℤ} (hh : 0 ≤ h) (t : Turn) {c k : ℝ} (hc : 0 ≤ c) (hk : 1 < k) {low : Bool} (n side : ℤ) (x : BendR) (zero : 0 ≤ a) (order : a ≤ b)
    (away : A.kind = .plain → 0 < a) (zone : Zone k low a b) : Bi a b (A.row8 h t c k low n side x) := by
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  by_cases once : x.once
  · have same : A.row8 h t c k low n side x = A.row4 h t c n side x.e := by funext s v; unfold Axis.row8; rw [if_pos once]
    rw [same]
    exact A.row4_bi hh t hc n side x.e zero order away
  · have same : A.row8 h t c k low n side x = fun s v => Min.min (A.shift2 h t n side (x.F0 low) (x.F1 low k) (x.Q0 low) (x.Q1 low k) s v)
        (Min.min (Min.min (h*(1+s)*(c*(3-c^2*(1+s^2))/2)) (h*(c*(3-c^2*(1+s^2))) - |side*(n - A.coord h s v) - x.e|)) (A.ray4 h c k low n side x s v)) := by
      funext s v; unfold Axis.row8; rw [if_neg once]
    rw [same]
    exact (A.shift2_bi h t n side _ _ _ _ order away).min
      (((Bi.ofTurn (chord_side hr hc zero order)).min (bi_diag hr hc (A.offset_bi h n side x.e) (A.neg_offset_bi h n side x.e))).min (A.ray4_bi hh hc hk n side x zero order zone))

/-! ### It is a reach -/

/-- What the reach of a row gives. -/
def Gets (h κ σ k o : ℝ) (x : BendR) (r : ℝ) : Prop := (x.once → Reach h κ σ o x.e r) ∧ (¬x.once → Reach2 h κ σ k o x.e (x.far k) (x.high k) r)

/-- The shift along the two normals, in both zones. -/
theorem BendR.along {k σ : ℝ} (x : BendR) (hk : 1 < k) (hσ : 0 ≤ σ) (hσ1 : σ ≤ 1) {low : Bool} (zone : Zone k low σ σ) :
    hat k x.e (x.far k) (x.high k) 1 σ = x.F0 low + x.F1 low k*σ ∧ hat k x.e (x.far k) (x.high k) σ 1 = x.Q0 low + x.Q1 low k*σ ∧
      k+σ+|k*σ-1| = outA low k + outB low k*σ := by
  have ne : k-1 ≠ 0 := by linarith
  cases low
  · have zone' : 1 ≤ k*σ := by simpa [Zone] using zone
    obtain ⟨one, two, three⟩ := zone_high (A₁ := x.e) (A := x.far k) (B := x.high k) hk hσ1 zone'
    refine ⟨one.trans ?_, two.trans ?_, three⟩
    · show (x.far k-x.e)/(k-1) + (k*x.e-x.far k)/(k-1)*σ = x.f + (x.e-x.f)*σ
      unfold BendR.far; field_simp; ring
    · show (x.high k-x.e)/(k-1) + (k*x.e-x.high k)/(k-1)*σ = x.q + (x.e-x.q)*σ
      unfold BendR.high; field_simp; ring
  · have zone' : k*σ ≤ 1 := by simpa [Zone] using zone
    exact zone_low hk hσ zone'

theorem Axis.row8_gets (A : Axis) {h : ℤ} (hh : 0 ≤ h) (t : Turn) {n side : ℤ} (hside : side = 1 ∨ side = -1) {E M c κ k s v : ℝ} {x : BendR} {low : Bool} (hk : 1 < k) (hs : 0 ≤ s) (hs1 : s ≤ 1)
    (hκ : 0 < κ) (hc : 0 ≤ c) (sq : κ^2 = 1+s^2) (tan : t.rC + t.rS*s ≤ κ) (root : 1 + t.rlam*s^2 ≤ κ) (small : |x.e| ≤ M) (small' : |x.high k| ≤ M) (valid : A.Holds4 h E M s v)
    (sees : A.sees h n = true) (zone : Zone k low s s) (scaled : A.kind ≠ .plain → low = true) :
    Gets h κ s k (side*(n - A.coord h s v)) x (A.row8 h t c k low n side x s v) := by
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  have big : 1 ≤ κ := le_of_squares hκ.le (by rw [sq]; linarith [sq_nonneg s])
  refine ⟨fun once => ?_, fun twice => ?_⟩
  · unfold Axis.row8
    rw [if_pos once]
    exact A.row4_reach hh t hside hs hκ hc sq tan root small valid sees
  · have pk : 0 < k := by linarith
    obtain ⟨hF, hQ, hN⟩ := x.along hk hs hs1 zone
    have cut : A.row8 h t c k low n side x s v = Min.min (A.shift2 h t n side (x.F0 low) (x.F1 low k) (x.Q0 low) (x.Q1 low k) s v)
        (Min.min (Min.min (h*(1+s)*(c*(3-c^2*(1+s^2))/2)) (h*(c*(3-c^2*(1+s^2))) - |side*(n - A.coord h s v) - x.e|)) (A.ray4 h c k low n side x s v)) := by
      unfold Axis.row8; rw [if_neg twice]
    have pair : A.row8 h t c k low n side x s v ≤ A.shift2 h t n side (x.F0 low) (x.F1 low k) (x.Q0 low) (x.Q1 low k) s v := cut.le.trans (min_le_left _ _)
    have third : A.row8 h t c k low n side x s v ≤ h*(1+s)*(c*(3-c^2*(1+s^2))/2) := cut.le.trans ((min_le_right _ _).trans ((min_le_left _ _).trans (min_le_left _ _)))
    have fourth : A.row8 h t c k low n side x s v ≤ h*(c*(3-c^2*(1+s^2))) - |side*(n - A.coord h s v) - x.e| :=
      cut.le.trans ((min_le_right _ _).trans ((min_le_left _ _).trans (min_le_right _ _)))
    have rays : A.row8 h t c k low n side x s v ≤ A.ray4 h c k low n side x s v := cut.le.trans ((min_le_right _ _).trans (min_le_right _ _))
    have five := rays.trans ((min_le_left _ _).trans (min_le_left _ _))
    have six := rays.trans ((min_le_left _ _).trans (min_le_right _ _))
    have seven := rays.trans ((min_le_right _ _).trans (min_le_left _ _))
    have eight := rays.trans ((min_le_right _ _).trans (min_le_right _ _))
    have shadow := side_of hr hs hκ.le hc sq third
    have tilt := diag_of hr hκ.le hc sq fourth
    have out : 0 ≤ outA low k+outB low k*s := by rw [← hN]; exact add_nonneg (by linarith) (abs_nonneg _)
    have inn : 0 ≤ k+1+(k-1)*s := add_nonneg (by linarith) (mul_nonneg (by linarith) hs)
    generalize A.row8 h t c k low n side x s v = r at pair five six seven eight shadow tilt ⊢
    clear cut third fourth rays
    -- the four directions of the ray
    have east : (k*r-(side*(n - A.coord h s v)-x.far k))*κ ≤ h*(k+s+|k*s-1|) := by
      rw [hN]
      refine shade_of hr hκ.le hc sq out ?_
      have up := mul_le_mul_of_nonneg_left five pk.le
      have same : k*(1/k*(h*(outA low k+outB low k*s)*(c*(3-c^2*(1+s^2))/2)) + (1/k*(side*(n - A.coord h s v)) + -(x.far k)/k)) =
          h*(outA low k+outB low k*s)*(c*(3-c^2*(1+s^2))/2) + (side*(n - A.coord h s v) - x.far k) := by field_simp; ring
      rw [same] at up
      linarith
    have west : (k*r+(side*(n - A.coord h s v)-x.far k))*κ ≤ h*(k+1+(k-1)*s) := by
      refine shade_of hr hκ.le hc sq inn ?_
      have up := mul_le_mul_of_nonneg_left six pk.le
      have same : k*(1/k*(h*(k+1+(k-1)*s)*(c*(3-c^2*(1+s^2))/2)) + (-(1/k)*(side*(n - A.coord h s v)) + x.far k/k)) =
          h*(k+1+(k-1)*s)*(c*(3-c^2*(1+s^2))/2) - (side*(n - A.coord h s v) - x.far k) := by field_simp; ring
      rw [same] at up
      linarith
    have north : (r-k*(side*(n - A.coord h s v))+x.high k)*κ ≤ h*(k+1+(k-1)*s) := shade_of hr hκ.le hc sq inn (by linarith)
    have south : (r+k*(side*(n - A.coord h s v))-x.high k)*κ ≤ h*(k+s+|k*s-1|) := by
      rw [hN]; exact shade_of hr hκ.le hc sq out (by linarith)
    clear five six seven eight
    -- the two edge normals
    suffices both : r ≤ h*κ + side*(n - A.coord h s v)*s - (x.F0 low + x.F1 low k*s) ∧ r*s ≤ h*κ - side*(n - A.coord h s v) + (x.Q0 low + x.Q1 low k*s) from
      ⟨by rw [hF]; exact both.1, by rw [hQ]; exact both.2, shadow, tilt, east, west, north, south⟩
    clear east west north south hF hQ hN
    obtain ⟨kind, base⟩ := A
    cases kind
    · have pos : 0 < s := valid
      simp only [Axis.coord, Axis.shift2] at pair tilt ⊢
      have one := pair.trans (min_le_left _ _)
      have two : r ≤ h*t.rS + (h*t.rC-(side*(n-v)-x.Q0 low))/s + x.Q1 low k :=
        pair.trans ((min_le_right _ _).trans (by linarith [min_le_left (((h:ℝ)*t.rC - (side*(n-v)-x.Q0 low))/s) ((h*t.rC - (side*(n-v)-x.Q0 low))*(2*t.rho-t.rho^2*s))]))
      have grow := mul_le_mul_of_nonneg_left tan hr
      have steep := steep_of (e := x.Q1 low k) (o := side*(n-v)-x.Q0 low) hr pos tan two
      exact ⟨by linarith, by linarith⟩
    · have low' : low = true := scaled (by simp)
      subst low'
      have f0 : x.F0 true = 0 := rfl
      have q0 : x.Q0 true = 0 := rfl
      have q1 : x.Q1 true k = x.high k := rfl
      rw [f0, q0, q1]
      rw [f0, q0, q1] at pair
      obtain ⟨e1, e2⟩ := abs_le.mp small'
      obtain ⟨inside, room⟩ := valid
      have range : base ≤ n ∧ n ≤ base + 2*h := of_decide_eq_true sees
      obtain ⟨v1, v2⟩ := abs_le.mp inside
      simp only [Axis.coord, Axis.shift2] at pair tilt ⊢
      have cut := min_le_left ((-(side:ℝ)*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2))
      have grow := mul_le_mul_of_nonneg_left tan hr
      by_cases outer : side*(n-base-h) = h
      · rw [if_pos outer] at pair
        have cast : (side:ℝ)*(n-base-h) = h := by exact_mod_cast outer
        have place : (side:ℝ)*(n - (base + h + s*v)) = h + s*(-side*v) := by linear_combination cast
        rw [place] at tilt ⊢
        refine ⟨?_, ?_⟩
        · have one := pair.trans (min_le_left _ _)
          linarith
        · have two := mul_le_mul_of_nonneg_right (show r - x.high k ≤ h*t.rlam*s - (-side*v) by linarith [pair.trans (min_le_right _ _)]) hs
          have more := mul_le_mul_of_nonneg_left root hr
          linarith
      · rw [if_neg outer] at pair
        have place : (side:ℝ)*(n - (base + h + s*v)) = side*(n-base-h) + s*(-side*v) := by ring
        rw [place] at tilt ⊢
        have less : side*(n-base-h) ≤ h - 1 := by
          rcases hside with one | one <;> subst one <;> omega
        have less' : (side:ℝ)*(n-base-h) ≤ h - 1 := by exact_mod_cast less
        have turn : s*(-side*v) ≤ s*E := by
          refine mul_le_mul_of_nonneg_left ?_ hs
          rcases hside with one | one <;> subst one <;> push_cast <;> linarith
        refine ⟨by linarith, ?_⟩
        have near := mul_le_mul_of_nonneg_left (show -x.high k ≤ M by linarith) hs
        have wide := mul_le_mul_of_nonneg_left big hr
        have free := steep_free (e := x.high k) (o := side*(n-base-h) + s*(-side*v)) hr hs big shadow (by linarith)
        linarith
    · have low' : low = true := scaled (by simp)
      subst low'
      have f0 : x.F0 true = 0 := rfl
      have q0 : x.Q0 true = 0 := rfl
      have q1 : x.Q1 true k = x.high k := rfl
      rw [f0, q0, q1]
      rw [f0, q0, q1] at pair
      obtain ⟨e1, e2⟩ := abs_le.mp small'
      obtain ⟨v1, v2, wide⟩ := valid
      have range : base + 1 ≤ n ∧ n ≤ base + 2*h := of_decide_eq_true sees
      simp only [Axis.coord, Axis.shift2] at pair tilt ⊢
      have grow := mul_le_mul_of_nonneg_left tan hr
      have place : (side:ℝ)*(n - (base + h + v)) = side*(n-base-h-v) := by ring
      rw [place] at tilt ⊢
      have low : (base:ℝ) + 1 ≤ n := by exact_mod_cast range.1
      have high : (n:ℝ) ≤ base + 2*h := by exact_mod_cast range.2
      have enough := mul_le_mul_of_nonneg_right (show h*(1+s) - x.high k ≤ E by linarith) hs
      have more := mul_le_mul_of_nonneg_left big hr
      have free := steep_free (e := x.high k) (o := side*(n-base-h-v)) hr hs big shadow (by rcases hside with one | one <;> subst one <;> push_cast <;> linarith)
      exact ⟨by linarith, by linarith⟩

/-! ### The elements of the row -/

section tiles

variable {tile : USq} {σ κ P h X Y : ℝ}

theorem gets_row (hP : 0 < P) (half : 2*h = P) (hσ : 0 ≤ σ) (hσ1 : σ ≤ 1) (pos : 0 < Real.cos tile.angle) (hc : κ * Real.cos tile.angle = 1)
    (hs : Real.sin tile.angle = σ * Real.cos tile.angle) (hX : X = P*tile.x) (hY : Y = P*tile.y) {k n r r' z : ℝ} {x : BendR} (hk : 1 < k)
    (met : |Y-n| * κ ≤ h*(1+σ)) (right : Gets h κ σ k (Y-n) x r) (left : Gets h κ σ k (n-Y) x.neg r') (low : X - r' ≤ z) (high : z ≤ X + r) :
    Claims tile (ray (n/P) k (x.e/P) (x.far k/P) (x.high k/P) (z/P)) := by
  by_cases once : x.once
  · have e1 : x.far k = x.e := by unfold BendR.far; rw [once.1]; ring
    have e2 : x.high k = x.e := by unfold BendR.high; rw [once.2]; ring
    rw [e1, e2, ray_same hk]
    exact reach_row hP half hσ hσ1 pos hc hs hX hY met (right.1 once) (left.1 (x.once_neg.mpr once)) low high
  · have left' := left.2 fun again => once (x.once_neg.mp again)
    rw [x.far_neg, x.high_neg] at left'
    exact reach_ray hP half hσ hσ1 pos hc hs hX hY hk met (right.2 once) left' low high

theorem gets_column (hP : 0 < P) (half : 2*h = P) (hσ : 0 ≤ σ) (hσ1 : σ ≤ 1) (pos : 0 < Real.cos tile.angle) (hc : κ * Real.cos tile.angle = 1)
    (hs : Real.sin tile.angle = σ * Real.cos tile.angle) (hX : X = P*tile.x) (hY : Y = P*tile.y) {k n r r' z : ℝ} {x : BendR} (hk : 1 < k)
    (met : |X-n| * κ ≤ h*(1+σ)) (down : Gets h κ σ k (X-n) x r) (up : Gets h κ σ k (n-X) x.neg r') (low : Y - r ≤ z) (high : z ≤ Y + r') :
    Claims tile (rayColumn (n/P) k (x.e/P) (x.far k/P) (x.high k/P) (z/P)) := by
  by_cases once : x.once
  · have e1 : x.far k = x.e := by unfold BendR.far; rw [once.1]; ring
    have e2 : x.high k = x.e := by unfold BendR.high; rw [once.2]; ring
    rw [e1, e2, rayColumn_same hk]
    exact reach_column hP half hσ hσ1 pos hc hs hX hY met (down.1 once) (up.1 (x.once_neg.mpr once)) low high
  · have up' := up.2 fun again => once (x.once_neg.mp again)
    rw [x.far_neg, x.high_neg] at up'
    exact reach_ray_column hP half hσ hσ1 pos hc hs hX hY hk met (down.2 once) up' low high

end tiles

/-! ### Whole numbers -/

theorem shadeZ_le {h c g d m : ℤ} (hh : 0 ≤ h) (hc : 0 ≤ c) (plus : 0 ≤ g*268435456+d*m) :
    ((shadeZ h c g d m : ℤ):ℝ) ≤ 1073741824*((h:ℝ)*(g+d*((m:ℝ)/268435456))*(((c:ℝ)/1048576)*(3-((c:ℝ)/1048576)^2*(1+((m:ℝ)/268435456)^2))/2)) := by
  have cut := div_low (h*invZ c m*(g*268435456+d*m)) 268435456 (by norm_num)
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  have pr : (0:ℝ) ≤ (g:ℝ)*268435456+d*m := by exact_mod_cast plus
  have one := mul_le_mul_of_nonneg_left (invZ_le (m := m) hc) (mul_nonneg hr pr)
  refine (show ((shadeZ h c g d m : ℤ):ℝ) ≤ _ from cut).trans ?_
  rw [div_le_iff₀ (by norm_num)]
  push_cast
  linarith

theorem Axis.shiftZ2_le (A : Axis) (h : ℤ) (t : Turn) {m m' : ℤ} (pos : A.kind = .plain → 0 < m ∧ 0 < m') (sum : (m:ℝ)+m' = t.m0+t.m1) (n side v : ℤ) {F0 F1 Q0 Q1 : ℤ} {f0 f1 q0 q1 : ℝ}
    (hf0 : (F0:ℝ) = 1073741824*f0) (hf1 : (F1:ℝ) = 1073741824*f1) (hq0 : (Q0:ℝ) = 1073741824*q0) (hq1 : (Q1:ℝ) = 1073741824*q1) :
    ((A.shiftZ2 h t m m' n side v F0 F1 Q0 Q1 : ℤ):ℝ) ≤ 1073741824*A.shift2 h t n side f0 f1 q0 q1 ((m:ℝ)/268435456) ((v:ℝ)/65536) := by
  obtain ⟨kind, base⟩ := A
  cases kind
  · simp only [Axis.shiftZ2, Axis.shift2]
    have flat := flatZ_le h t m (side*(n*1073741824 - v*16384) - F1) (o' := side*(n-(v:ℝ)/65536)-f1) (by push_cast; rw [hf1]; ring)
    have steep := steepZ_le h t (pos rfl).1 (pos rfl).2 sum (o := side*(n*1073741824 - v*16384) - Q0) (o' := side*(n-(v:ℝ)/65536)-q0) (by push_cast; rw [hq0]; ring)
    rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), Int.cast_min]
    refine min_le_min ?_ ?_
    · rw [Int.cast_sub, hf0]
      linarith
    · rw [Int.cast_add, hq1]
      linarith
  · simp only [Axis.shiftZ2, Axis.shift2]
    have bend := bendZ_le t sum (-side*v) (ψ := -side*((v:ℝ)/65536)) (by push_cast; ring)
    have flat := flatZ_le h t m (side*(n-base-h)*1073741824 - F1) (o' := side*(n-base-h)-f1) (by push_cast; rw [hf1]; ring)
    by_cases outer : side*(n-base-h) = h
    · rw [if_pos outer, if_pos outer]
      have cast : (side:ℝ)*(n-base-h) = h := by exact_mod_cast outer
      rw [cast] at flat
      have cut := div_low (h*t.lam*m) 268435456 (by norm_num)
      rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), Int.cast_min]
      refine min_le_min ?_ ?_
      · rw [Int.cast_add]
        linarith
      · have lam : (h:ℝ)*t.lam*m/268435456 = 1073741824*(h*t.rlam*((m:ℝ)/268435456)) := by unfold Turn.rlam; ring
        push_cast at cut ⊢
        rw [lam] at cut
        rw [hq1]
        linarith
    · rw [if_neg outer, if_neg outer, Int.cast_add]
      linarith
  · simp only [Axis.shiftZ2, Axis.shift2]
    exact flatZ_le h t m _ (by push_cast; rw [hf1]; ring)

theorem Axis.offLowZ_le (A : Axis) (h m n side v : ℤ) : ((A.offLowZ h m n side v : ℤ):ℝ) ≤ 1073741824*(side*(n - A.coord h ((m:ℝ)/268435456) ((v:ℝ)/65536))) := by
  obtain ⟨kind, base⟩ := A
  cases kind <;> simp only [Axis.offLowZ, Axis.coord]
  · exact le_of_eq (by push_cast; ring)
  · have two := div_low (-side*v*m) 16384 (by norm_num)
    push_cast at two ⊢
    linarith
  · exact le_of_eq (by push_cast; ring)

theorem Axis.le_offHighZ (A : Axis) (h m n side v : ℤ) : 1073741824*(side*(n - A.coord h ((m:ℝ)/268435456) ((v:ℝ)/65536))) ≤ ((A.offHighZ h m n side v : ℤ):ℝ) := by
  obtain ⟨kind, base⟩ := A
  cases kind <;> simp only [Axis.offHighZ, Axis.coord]
  · exact le_of_eq (by push_cast; ring)
  · have one := div_low (-(-side*v*m)) 16384 (by norm_num)
    push_cast at one ⊢
    linarith
  · exact le_of_eq (by push_cast; ring)

theorem Axis.rayZ_le (A : Axis) {h : ℤ} (hh : 0 ≤ h) {c k m : ℤ} (hc : 0 ≤ c) (hk : 1 < k) (hm : 0 ≤ m) {low : Bool} (zone : low = true → k*m ≤ 268435456) (n side v : ℤ) (x : Bend) :
    ((A.rayZ h c k low m n side v x : ℤ):ℝ) ≤ 1073741824*A.ray4 h ((c:ℝ)/1048576) k low n side x.real ((m:ℝ)/268435456) ((v:ℝ)/65536) := by
  have kr : (1:ℝ) < k := by exact_mod_cast hk
  have kp : (0:ℝ) < k := by linarith
  have out : ((shadeZ h c (if low then k+1 else k-1) (if low then 1-k else k+1) m : ℤ):ℝ) ≤
      1073741824*((h:ℝ)*(outA low k+outB low k*((m:ℝ)/268435456))*(((c:ℝ)/1048576)*(3-((c:ℝ)/1048576)^2*(1+((m:ℝ)/268435456)^2))/2)) := by
    cases low
    · have one := shadeZ_le (g := k-1) (d := k+1) (m := m) hh hc (add_nonneg (mul_nonneg (by omega) (by norm_num)) (mul_nonneg (by omega) hm))
      push_cast at one
      simpa [outA, outB] using one
    · have one := shadeZ_le (g := k+1) (d := 1-k) (m := m) hh hc (by nlinarith [zone rfl])
      push_cast at one
      simpa [outA, outB] using one
  have inn := shadeZ_le (g := k+1) (d := k-1) (m := m) hh hc (add_nonneg (mul_nonneg (by omega) (by norm_num)) (mul_nonneg (by omega) hm))
  push_cast at inn
  have lowO := A.offLowZ_le h m n side v
  have highO := A.le_offHighZ h m n side v
  have far := x.far_real k
  have high := x.high_real k
  unfold Axis.rayZ Axis.ray4
  dsimp only
  generalize shadeZ h c (if low then k+1 else k-1) (if low then 1-k else k+1) m = O at out ⊢
  generalize shadeZ h c (k+1) (k-1) m = I at inn ⊢
  generalize (h:ℝ)*(outA low k+outB low k*((m:ℝ)/268435456))*(((c:ℝ)/1048576)*(3-((c:ℝ)/1048576)^2*(1+((m:ℝ)/268435456)^2))/2) = O' at out ⊢
  generalize (h:ℝ)*(k+1+(k-1)*((m:ℝ)/268435456))*(((c:ℝ)/1048576)*(3-((c:ℝ)/1048576)^2*(1+((m:ℝ)/268435456)^2))/2) = I' at inn ⊢
  generalize (side:ℝ)*(n - A.coord h ((m:ℝ)/268435456) ((v:ℝ)/65536)) = o at lowO highO ⊢
  generalize A.offLowZ h m n side v = o1 at lowO ⊢
  generalize A.offHighZ h m n side v = o2 at highO ⊢
  have scaleLow := mul_le_mul_of_nonneg_left lowO kp.le
  have scaleHigh := mul_le_mul_of_nonneg_left highO kp.le
  rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824),
    Int.cast_min, Int.cast_min, Int.cast_min]
  refine min_le_min (min_le_min ?_ ?_) (min_le_min ?_ ?_)
  · refine (div_low _ k (by omega)).trans ?_
    rw [div_le_iff₀ kp]
    push_cast
    rw [far]
    have same : 1073741824*(1/(k:ℝ)*O' + (1/k*o + -(x.real.far k)/k))*k = 1073741824*O' + (1073741824*o - 1073741824*x.real.far k) := by field_simp; ring
    rw [same]
    linarith
  · refine (div_low _ k (by omega)).trans ?_
    rw [div_le_iff₀ kp]
    push_cast
    rw [far]
    have same : 1073741824*(1/(k:ℝ)*I' + (-(1/k)*o + x.real.far k/k))*k = 1073741824*I' - (1073741824*o - 1073741824*x.real.far k) := by field_simp; ring
    rw [same]
    linarith
  · push_cast
    rw [high]
    linarith
  · push_cast
    rw [high]
    linarith

/-- **The whole number of the program is on the right side of the reach.** -/
theorem Axis.rowZ2_le (A : Axis) {h : ℤ} (hh : 0 ≤ h) (t : Turn) {c k m m' : ℤ} (hc : 0 ≤ c) (hk : 1 < k) (hm : 0 ≤ m) (pos : A.kind = .plain → 0 < m ∧ 0 < m') (sum : (m:ℝ)+m' = t.m0+t.m1)
    {low : Bool} (zone : low = true → k*m ≤ 268435456) (n side v : ℤ) (x : Bend) :
    ((A.rowZ2 h t c k low m m' n side v x : ℤ):ℝ) ≤ 1073741824*A.row8 h t ((c:ℝ)/1048576) k low n side x.real ((m:ℝ)/268435456) ((v:ℝ)/65536) := by
  have he : (x.e:ℝ) = 1073741824*x.real.e := by unfold Bend.real; ring
  unfold Axis.rowZ2 Axis.row8
  by_cases once : x.f = 0 ∧ x.q = 0
  · rw [if_pos once, if_pos (x.once_real.mp once)]
    exact A.rowZ_le hh t hc hm pos sum n side v he
  · rw [if_neg once, if_neg (fun again => once (x.once_real.mpr again))]
    have far := A.le_farZ h m n side v he
    have fourth := diagZ_le (m := m) hh hc
    rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824),
      Int.cast_min, Int.cast_min, Int.cast_min]
    refine min_le_min (A.shiftZ2_le h t pos sum n side v (x.F0_real low) (x.F1_real low k) (x.Q0_real low) (x.Q1_real low k))
      (min_le_min (min_le_min (sideZ_le hh hc hm) ?_) (A.rayZ_le hh hc hk hm zone n side v x))
    rw [Int.cast_sub]
    linarith

#print axioms Axis.row8_bi
#print axioms Axis.row8_gets
#print axioms Axis.rowZ2_le
#print axioms gets_row
#print axioms gets_column

end SqPack.O1.Tangent
