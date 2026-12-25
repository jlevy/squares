import SqPack.O1.SelectorRayRound
import SqPack.O1.SelectorTwoReach
import SqPack.O1.SelectorTwoCore

/-!
# The reach of a row with two shift functions, in real and in whole numbers

`SelectorRayRound` for the rows of a `Shelf3`.

* `Axis.row10_bi`   : the least of all sides lies above its chords in the turn and in the coordinate, so the corners of a box decide;
* `Axis.row10_gets` : it is a reach (`Gets3`: `Reach` for a row that bends once and in the same way on both sides, `Reach3` for every other row);
* `Axis.rowZ3_le`   : the whole number of the program (`SelectorTwoCore`) is at most `2^30` times as large;
* `gets_two_row`, `gets_two_column` : between two reaches the tile claims every element of the row (of the column).

Device: the directional selectors of Joost de Winter and Hakan Karakus.  Text made by `work/opus/r44/mk_two44.py` (long parts from the one-function modules with counted changes).
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

noncomputable section

namespace SqPack.O1

/-- With six equal values the shift function bends once. -/
theorem bend4_same {m : ℝ} (hm : 1 < m) (e a b : ℝ) : bend4 m e e e e e e a b = e * bend a b := by
  unfold bend4 bend
  simp only [ite_self]
  split_ifs
  · exact hat_same hm e (abs_nonneg a) (abs_nonneg b)
  · rw [hat_same hm e (abs_nonneg a) (abs_nonneg b)]; ring

theorem two_same {m : ℝ} (hm : 1 < m) (h e X : ℝ) : two h m e e e e e e X = row h e X := by
  funext v; unfold two row; rw [bend4_same hm]

theorem twoColumn_same {m : ℝ} (hm : 1 < m) (h e Y : ℝ) : twoColumn h m e e e e e e Y = column h e Y := by
  funext v; unfold twoColumn column; rw [bend4_same hm]; unfold bend; rw [abs_neg]

end SqPack.O1

namespace SqPack.O1.Tangent

/-- A row that bends once and in the same way on both sides. -/
def Alike (x y : BendR) : Prop := x.once ∧ y.once ∧ x.e = y.e

theorem alike_neg {x y : BendR} : Alike x.neg y.neg ↔ Alike x y := by unfold Alike BendR.once BendR.neg; simp

theorem alike_real (x y : Bend) : ((x.f = 0 ∧ x.q = 0) ∧ (y.f = 0 ∧ y.q = 0) ∧ x.e = y.e) ↔ Alike x.real y.real := by
  have same : x.e = y.e ↔ x.real.e = y.real.e := by
    show x.e = y.e ↔ (x.e:ℝ)/1073741824 = (y.e:ℝ)/1073741824
    rw [div_left_inj' (by norm_num : (1073741824:ℝ) ≠ 0), Int.cast_inj]
  unfold Alike
  rw [x.once_real, y.once_real, same]

/-! ### The sides in real numbers -/

variable {a b : ℝ}

/-- The four directions of the ray `k`: the first and the third read `x`, the second and the fourth `y`. -/
def Axis.rays (A : Axis) (h : ℤ) (c k : ℝ) (low : Bool) (n side : ℤ) (x y : BendR) (s v : ℝ) : ℝ :=
  Min.min (Min.min (1/k*(h*(outA low k+outB low k*s)*(c*(3-c^2*(1+s^2))/2)) + (1/k*(side*(n - A.coord h s v)) + -(x.far k)/k))
      (1/k*(h*(k+1+(k-1)*s)*(c*(3-c^2*(1+s^2))/2)) + (-(1/k)*(side*(n - A.coord h s v)) + y.far k/k)))
    (Min.min (h*(k+1+(k-1)*s)*(c*(3-c^2*(1+s^2))/2) + (k*(side*(n - A.coord h s v)) + -x.high k))
      (h*(outA low k+outB low k*s)*(c*(3-c^2*(1+s^2))/2) + (-k*(side*(n - A.coord h s v)) + y.high k)))

/-- The two diagonals: `(1, 1)` reads `x`, `(-1, 1)` reads `y`. -/
def Axis.tilt (A : Axis) (h : ℤ) (c : ℝ) (n side : ℤ) (x y : BendR) (s v : ℝ) : ℝ :=
  Min.min (h*(c*(3-c^2*(1+s^2))) + (1*(side*(n - A.coord h s v)) + -x.e)) (h*(c*(3-c^2*(1+s^2))) + (-1*(side*(n - A.coord h s v)) + y.e))

open Classical in
/-- The least of all sides; a row that bends once and in the same way on both sides has four. -/
def Axis.row10 (A : Axis) (h : ℤ) (t : Turn) (c k : ℝ) (low : Bool) (n side : ℤ) (x y : BendR) (s v : ℝ) : ℝ :=
  if Alike x y then A.row4 h t c n side x.e s v
  else Min.min (A.shift2 h t n side (x.F0 low) (x.F1 low k) (y.Q0 low) (y.Q1 low k) s v)
    (Min.min (Min.min (h*(1+s)*(c*(3-c^2*(1+s^2))/2)) (A.tilt h c n side x y s v)) (A.rays h c k low n side x y s v))

/-! ### Above the chords -/

theorem Axis.tilt_bi (A : Axis) {h : ℤ} (hh : 0 ≤ h) {c : ℝ} (hc : 0 ≤ c) (n side : ℤ) (x y : BendR) : Bi a b (A.tilt h c n side x y) := by
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  exact ((Bi.ofTurn (chord_diag hr hc)).add (A.scaled_bi h n side 1 (-x.e))).min ((Bi.ofTurn (chord_diag hr hc)).add (A.scaled_bi h n side (-1) y.e))

theorem Axis.rays_bi (A : Axis) {h : ℤ} (hh : 0 ≤ h) {c k : ℝ} (hc : 0 ≤ c) (hk : 1 < k) {low : Bool} (n side : ℤ) (x y : BendR) (zero : 0 ≤ a) (order : a ≤ b) (zone : Zone k low a b) :
    Bi a b (A.rays h c k low n side x y) := by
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
  exact (((Bi.ofTurn (out.mul part)).add (A.scaled_bi h n side (1/k) (-(x.far k)/k))).min ((Bi.ofTurn (inn.mul part)).add (A.scaled_bi h n side (-(1/k)) (y.far k/k)))).min
    (((Bi.ofTurn inn).add (A.scaled_bi h n side k (-x.high k))).min ((Bi.ofTurn out).add (A.scaled_bi h n side (-k) (y.high k))))

theorem Axis.row10_bi (A : Axis) {h : ℤ} (hh : 0 ≤ h) (t : Turn) {c k : ℝ} (hc : 0 ≤ c) (hk : 1 < k) {low : Bool} (n side : ℤ) (x y : BendR) (zero : 0 ≤ a) (order : a ≤ b)
    (away : A.kind = .plain → 0 < a) (zone : Zone k low a b) : Bi a b (A.row10 h t c k low n side x y) := by
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  by_cases once : Alike x y
  · have same : A.row10 h t c k low n side x y = A.row4 h t c n side x.e := by funext s v; unfold Axis.row10; rw [if_pos once]
    rw [same]
    exact A.row4_bi hh t hc n side x.e zero order away
  · have same : A.row10 h t c k low n side x y = fun s v => Min.min (A.shift2 h t n side (x.F0 low) (x.F1 low k) (y.Q0 low) (y.Q1 low k) s v)
        (Min.min (Min.min (h*(1+s)*(c*(3-c^2*(1+s^2))/2)) (A.tilt h c n side x y s v)) (A.rays h c k low n side x y s v)) := by
      funext s v; unfold Axis.row10; rw [if_neg once]
    rw [same]
    exact (A.shift2_bi h t n side _ _ _ _ order away).min
      (((Bi.ofTurn (chord_side hr hc zero order)).min (A.tilt_bi hh hc n side x y)).min (A.rays_bi hh hc hk n side x y zero order zone))

/-! ### It is a reach -/

/-- What the reach of a row gives. -/
def Gets3 (h κ σ k o : ℝ) (x y : BendR) (r : ℝ) : Prop :=
  (Alike x y → Reach h κ σ o x.e r) ∧ (¬Alike x y → Reach3 h κ σ k o x.e (x.far k) (x.high k) y.e (y.far k) (y.high k) r)

theorem Axis.row10_gets (A : Axis) {h : ℤ} (hh : 0 ≤ h) (t : Turn) {n side : ℤ} (hside : side = 1 ∨ side = -1) {E M c κ k s v : ℝ} {x y : BendR} {low : Bool} (hk : 1 < k) (hs : 0 ≤ s) (hs1 : s ≤ 1)
    (hκ : 0 < κ) (hc : 0 ≤ c) (sq : κ^2 = 1+s^2) (tan : t.rC + t.rS*s ≤ κ) (root : 1 + t.rlam*s^2 ≤ κ) (small : |x.e| ≤ M) (small' : |y.high k| ≤ M) (valid : A.Holds4 h E M s v)
    (sees : A.sees h n = true) (zone : Zone k low s s) (scaled : A.kind ≠ .plain → low = true) :
    Gets3 h κ s k (side*(n - A.coord h s v)) x y (A.row10 h t c k low n side x y s v) := by
  have hr : (0:ℝ) ≤ h := by exact_mod_cast hh
  have big : 1 ≤ κ := le_of_squares hκ.le (by rw [sq]; linarith [sq_nonneg s])
  refine ⟨fun once => ?_, fun twice => ?_⟩
  · unfold Axis.row10
    rw [if_pos once]
    exact A.row4_reach hh t hside hs hκ hc sq tan root small valid sees
  · have pk : 0 < k := by linarith
    obtain ⟨hF, -, hN⟩ := x.along hk hs hs1 zone
    obtain ⟨-, hQ, -⟩ := y.along hk hs hs1 zone
    have cut : A.row10 h t c k low n side x y s v = Min.min (A.shift2 h t n side (x.F0 low) (x.F1 low k) (y.Q0 low) (y.Q1 low k) s v)
        (Min.min (Min.min (h*(1+s)*(c*(3-c^2*(1+s^2))/2)) (A.tilt h c n side x y s v)) (A.rays h c k low n side x y s v)) := by
      unfold Axis.row10; rw [if_neg twice]
    have pair : A.row10 h t c k low n side x y s v ≤ A.shift2 h t n side (x.F0 low) (x.F1 low k) (y.Q0 low) (y.Q1 low k) s v := cut.le.trans (min_le_left _ _)
    have third : A.row10 h t c k low n side x y s v ≤ h*(1+s)*(c*(3-c^2*(1+s^2))/2) := cut.le.trans ((min_le_right _ _).trans ((min_le_left _ _).trans (min_le_left _ _)))
    have fourth : A.row10 h t c k low n side x y s v ≤ A.tilt h c n side x y s v :=
      cut.le.trans ((min_le_right _ _).trans ((min_le_left _ _).trans (min_le_right _ _)))
    have rays : A.row10 h t c k low n side x y s v ≤ A.rays h c k low n side x y s v := cut.le.trans ((min_le_right _ _).trans (min_le_right _ _))
    have five := rays.trans ((min_le_left _ _).trans (min_le_left _ _))
    have six := rays.trans ((min_le_left _ _).trans (min_le_right _ _))
    have seven := rays.trans ((min_le_right _ _).trans (min_le_left _ _))
    have eight := rays.trans ((min_le_right _ _).trans (min_le_right _ _))
    have shadow := side_of hr hs hκ.le hc sq third
    have tilt1 := fourth.trans (min_le_left _ _)
    have tilt2 := fourth.trans (min_le_right _ _)
    have plus := twice_of (x := A.row10 h t c k low n side x y s v - (side*(n - A.coord h s v) - x.e)) hr hκ.le hc sq (by linarith)
    have minus := twice_of (x := A.row10 h t c k low n side x y s v + (side*(n - A.coord h s v) - y.e)) hr hκ.le hc sq (by linarith)
    have out : 0 ≤ outA low k+outB low k*s := by rw [← hN]; exact add_nonneg (by linarith) (abs_nonneg _)
    have inn : 0 ≤ k+1+(k-1)*s := add_nonneg (by linarith) (mul_nonneg (by linarith) hs)
    generalize A.row10 h t c k low n side x y s v = r at pair five six seven eight shadow plus minus ⊢
    clear cut third fourth rays tilt1 tilt2
    -- the four directions of the ray
    have east : (k*r-(side*(n - A.coord h s v)-x.far k))*κ ≤ h*(k+s+|k*s-1|) := by
      rw [hN]
      refine shade_of hr hκ.le hc sq out ?_
      have up := mul_le_mul_of_nonneg_left five pk.le
      have same : k*(1/k*(h*(outA low k+outB low k*s)*(c*(3-c^2*(1+s^2))/2)) + (1/k*(side*(n - A.coord h s v)) + -(x.far k)/k)) =
          h*(outA low k+outB low k*s)*(c*(3-c^2*(1+s^2))/2) + (side*(n - A.coord h s v) - x.far k) := by field_simp; ring
      rw [same] at up
      linarith
    have west : (k*r+(side*(n - A.coord h s v)-y.far k))*κ ≤ h*(k+1+(k-1)*s) := by
      refine shade_of hr hκ.le hc sq inn ?_
      have up := mul_le_mul_of_nonneg_left six pk.le
      have same : k*(1/k*(h*(k+1+(k-1)*s)*(c*(3-c^2*(1+s^2))/2)) + (-(1/k)*(side*(n - A.coord h s v)) + y.far k/k)) =
          h*(k+1+(k-1)*s)*(c*(3-c^2*(1+s^2))/2) - (side*(n - A.coord h s v) - y.far k) := by field_simp; ring
      rw [same] at up
      linarith
    have north : (r-k*(side*(n - A.coord h s v))+x.high k)*κ ≤ h*(k+1+(k-1)*s) := shade_of hr hκ.le hc sq inn (by linarith)
    have south : (r+k*(side*(n - A.coord h s v))-y.high k)*κ ≤ h*(k+s+|k*s-1|) := by
      rw [hN]; exact shade_of hr hκ.le hc sq out (by linarith)
    clear five six seven eight
    -- the two edge normals
    suffices both : r ≤ h*κ + side*(n - A.coord h s v)*s - (x.F0 low + x.F1 low k*s) ∧ r*s ≤ h*κ - side*(n - A.coord h s v) + (y.Q0 low + y.Q1 low k*s) from
      ⟨by rw [hF]; exact both.1, by rw [hQ]; exact both.2, shadow, plus, minus, east, west, north, south⟩
    clear east west north south hF hQ hN plus minus
    obtain ⟨kind, base⟩ := A
    cases kind
    · have pos : 0 < s := valid
      simp only [Axis.coord, Axis.shift2] at pair ⊢
      have one := pair.trans (min_le_left _ _)
      have two : r ≤ h*t.rS + (h*t.rC-(side*(n-v)-y.Q0 low))/s + y.Q1 low k :=
        pair.trans ((min_le_right _ _).trans (by linarith [min_le_left (((h:ℝ)*t.rC - (side*(n-v)-y.Q0 low))/s) ((h*t.rC - (side*(n-v)-y.Q0 low))*(2*t.rho-t.rho^2*s))]))
      have grow := mul_le_mul_of_nonneg_left tan hr
      have steep := steep_of (e := y.Q1 low k) (o := side*(n-v)-y.Q0 low) hr pos tan two
      exact ⟨by linarith, by linarith⟩
    · have low' : low = true := scaled (by simp)
      subst low'
      have f0 : x.F0 true = 0 := rfl
      have q0 : y.Q0 true = 0 := rfl
      have q1 : y.Q1 true k = y.high k := rfl
      rw [f0, q0, q1]
      rw [f0, q0, q1] at pair
      obtain ⟨e1, e2⟩ := abs_le.mp small'
      obtain ⟨inside, room⟩ := valid
      have range : base ≤ n ∧ n ≤ base + 2*h := of_decide_eq_true sees
      obtain ⟨v1, v2⟩ := abs_le.mp inside
      simp only [Axis.coord, Axis.shift2] at pair ⊢
      have cut := min_le_left ((-(side:ℝ)*v)*s^2) ((-side*v)*(2*t.eta*s-t.eta^2))
      have grow := mul_le_mul_of_nonneg_left tan hr
      by_cases outer : side*(n-base-h) = h
      · rw [if_pos outer] at pair
        have cast : (side:ℝ)*(n-base-h) = h := by exact_mod_cast outer
        have place : (side:ℝ)*(n - (base + h + s*v)) = h + s*(-side*v) := by linear_combination cast
        rw [place]
        refine ⟨?_, ?_⟩
        · have one := pair.trans (min_le_left _ _)
          linarith
        · have two := mul_le_mul_of_nonneg_right (show r - y.high k ≤ h*t.rlam*s - (-side*v) by linarith [pair.trans (min_le_right _ _)]) hs
          have more := mul_le_mul_of_nonneg_left root hr
          linarith
      · rw [if_neg outer] at pair
        have place : (side:ℝ)*(n - (base + h + s*v)) = side*(n-base-h) + s*(-side*v) := by ring
        rw [place]
        have less : side*(n-base-h) ≤ h - 1 := by
          rcases hside with one | one <;> subst one <;> omega
        have less' : (side:ℝ)*(n-base-h) ≤ h - 1 := by exact_mod_cast less
        have turn : s*(-side*v) ≤ s*E := by
          refine mul_le_mul_of_nonneg_left ?_ hs
          rcases hside with one | one <;> subst one <;> push_cast <;> linarith
        refine ⟨by linarith, ?_⟩
        have near := mul_le_mul_of_nonneg_left (show -y.high k ≤ M by linarith) hs
        have wide := mul_le_mul_of_nonneg_left big hr
        have free := steep_free (e := y.high k) (o := side*(n-base-h) + s*(-side*v)) hr hs big shadow (by linarith)
        linarith
    · have low' : low = true := scaled (by simp)
      subst low'
      have f0 : x.F0 true = 0 := rfl
      have q0 : y.Q0 true = 0 := rfl
      have q1 : y.Q1 true k = y.high k := rfl
      rw [f0, q0, q1]
      rw [f0, q0, q1] at pair
      obtain ⟨e1, e2⟩ := abs_le.mp small'
      obtain ⟨v1, v2, wide⟩ := valid
      have range : base + 1 ≤ n ∧ n ≤ base + 2*h := of_decide_eq_true sees
      simp only [Axis.coord, Axis.shift2] at pair ⊢
      have grow := mul_le_mul_of_nonneg_left tan hr
      have place : (side:ℝ)*(n - (base + h + v)) = side*(n-base-h-v) := by ring
      rw [place]
      have low : (base:ℝ) + 1 ≤ n := by exact_mod_cast range.1
      have high : (n:ℝ) ≤ base + 2*h := by exact_mod_cast range.2
      have enough := mul_le_mul_of_nonneg_right (show h*(1+s) - y.high k ≤ E by linarith) hs
      have more := mul_le_mul_of_nonneg_left big hr
      have free := steep_free (e := y.high k) (o := side*(n-base-h-v)) hr hs big shadow (by rcases hside with one | one <;> subst one <;> push_cast <;> linarith)
      exact ⟨by linarith, by linarith⟩

/-! ### The elements of the row -/

section tiles

variable {tile : USq} {σ κ P h X Y : ℝ}

theorem gets_two_row (hP : 0 < P) (half : 2*h = P) (hσ : 0 ≤ σ) (hσ1 : σ ≤ 1) (pos : 0 < Real.cos tile.angle) (hc : κ * Real.cos tile.angle = 1)
    (hs : Real.sin tile.angle = σ * Real.cos tile.angle) (hX : X = P*tile.x) (hY : Y = P*tile.y) {k n r r' z : ℝ} {x y : BendR} (hk : 1 < k)
    (met : |Y-n| * κ ≤ h*(1+σ)) (right : Gets3 h κ σ k (Y-n) x y r) (left : Gets3 h κ σ k (n-Y) x.neg y.neg r') (low : X - r' ≤ z) (high : z ≤ X + r) :
    Claims tile (two (n/P) k (x.e/P) (x.far k/P) (x.high k/P) (y.e/P) (y.far k/P) (y.high k/P) (z/P)) := by
  by_cases once : Alike x y
  · have e1 : x.far k = x.e := by unfold BendR.far; rw [once.1.1]; ring
    have e2 : x.high k = x.e := by unfold BendR.high; rw [once.1.2]; ring
    have e3 : y.far k = x.e := by unfold BendR.far; rw [once.2.1.1, once.2.2]; ring
    have e4 : y.high k = x.e := by unfold BendR.high; rw [once.2.1.2, once.2.2]; ring
    rw [e1, e2, e3, e4, ← once.2.2, two_same hk]
    exact reach_row hP half hσ hσ1 pos hc hs hX hY met (right.1 once) (left.1 (alike_neg.mpr once)) low high
  · have left' := left.2 fun again => once (alike_neg.mp again)
    rw [x.far_neg, x.high_neg, y.far_neg, y.high_neg] at left'
    exact reach_two hP half hσ hσ1 pos hc hs hX hY hk met (right.2 once) left' low high

theorem gets_two_column (hP : 0 < P) (half : 2*h = P) (hσ : 0 ≤ σ) (hσ1 : σ ≤ 1) (pos : 0 < Real.cos tile.angle) (hc : κ * Real.cos tile.angle = 1)
    (hs : Real.sin tile.angle = σ * Real.cos tile.angle) (hX : X = P*tile.x) (hY : Y = P*tile.y) {k n r r' z : ℝ} {x y : BendR} (hk : 1 < k)
    (met : |X-n| * κ ≤ h*(1+σ)) (down : Gets3 h κ σ k (X-n) x y r) (up : Gets3 h κ σ k (n-X) x.neg y.neg r') (low : Y - r ≤ z) (high : z ≤ Y + r') :
    Claims tile (twoColumn (n/P) k (x.e/P) (x.far k/P) (x.high k/P) (y.e/P) (y.far k/P) (y.high k/P) (z/P)) := by
  by_cases once : Alike x y
  · have e1 : x.far k = x.e := by unfold BendR.far; rw [once.1.1]; ring
    have e2 : x.high k = x.e := by unfold BendR.high; rw [once.1.2]; ring
    have e3 : y.far k = x.e := by unfold BendR.far; rw [once.2.1.1, once.2.2]; ring
    have e4 : y.high k = x.e := by unfold BendR.high; rw [once.2.1.2, once.2.2]; ring
    rw [e1, e2, e3, e4, ← once.2.2, twoColumn_same hk]
    exact reach_column hP half hσ hσ1 pos hc hs hX hY met (down.1 once) (up.1 (alike_neg.mpr once)) low high
  · have up' := up.2 fun again => once (alike_neg.mp again)
    rw [x.far_neg, x.high_neg, y.far_neg, y.high_neg] at up'
    exact reach_two_column hP half hσ hσ1 pos hc hs hX hY hk met (down.2 once) up' low high

end tiles

/-! ### Whole numbers -/

theorem Axis.tiltZ_le (A : Axis) {h : ℤ} (hh : 0 ≤ h) {c m : ℤ} (hc : 0 ≤ c) (n side v : ℤ) (x y : Bend) :
    ((A.tiltZ h c m n side v x y : ℤ):ℝ) ≤ 1073741824*A.tilt h ((c:ℝ)/1048576) n side x.real y.real ((m:ℝ)/268435456) ((v:ℝ)/65536) := by
  have ex : (x.e:ℝ) = 1073741824*x.real.e := by unfold Bend.real; ring
  have ey : (y.e:ℝ) = 1073741824*y.real.e := by unfold Bend.real; ring
  have turn := diagZ_le (m := m) hh hc
  have lowO := A.offLowZ_le h m n side v
  have highO := A.le_offHighZ h m n side v
  unfold Axis.tiltZ Axis.tilt
  rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), Int.cast_min]
  refine min_le_min ?_ ?_
  · push_cast
    rw [ex]
    linarith
  · push_cast
    rw [ey]
    linarith

theorem Axis.rayZ3_le (A : Axis) {h : ℤ} (hh : 0 ≤ h) {c k m : ℤ} (hc : 0 ≤ c) (hk : 1 < k) (hm : 0 ≤ m) {low : Bool} (zone : low = true → k*m ≤ 268435456) (n side v : ℤ) (x y : Bend) :
    ((A.rayZ3 h c k low m n side v x y : ℤ):ℝ) ≤ 1073741824*A.rays h ((c:ℝ)/1048576) k low n side x.real y.real ((m:ℝ)/268435456) ((v:ℝ)/65536) := by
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
  have far' := y.far_real k
  have high' := y.high_real k
  unfold Axis.rayZ3 Axis.rays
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
    rw [far']
    have same : 1073741824*(1/(k:ℝ)*I' + (-(1/k)*o + y.real.far k/k))*k = 1073741824*I' - (1073741824*o - 1073741824*y.real.far k) := by field_simp; ring
    rw [same]
    linarith
  · push_cast
    rw [high]
    linarith
  · push_cast
    rw [high']
    linarith

/-- **The whole number of the program is on the right side of the reach.** -/
theorem Axis.rowZ3_le (A : Axis) {h : ℤ} (hh : 0 ≤ h) (t : Turn) {c k m m' : ℤ} (hc : 0 ≤ c) (hk : 1 < k) (hm : 0 ≤ m) (pos : A.kind = .plain → 0 < m ∧ 0 < m') (sum : (m:ℝ)+m' = t.m0+t.m1)
    {low : Bool} (zone : low = true → k*m ≤ 268435456) (n side v : ℤ) (x y : Bend) :
    ((A.rowZ3 h t c k low m m' n side v x y : ℤ):ℝ) ≤ 1073741824*A.row10 h t ((c:ℝ)/1048576) k low n side x.real y.real ((m:ℝ)/268435456) ((v:ℝ)/65536) := by
  have he : (x.e:ℝ) = 1073741824*x.real.e := by unfold Bend.real; ring
  unfold Axis.rowZ3 Axis.row10
  by_cases once : (x.f = 0 ∧ x.q = 0) ∧ (y.f = 0 ∧ y.q = 0) ∧ x.e = y.e
  · rw [if_pos once, if_pos ((alike_real x y).mp once)]
    exact A.rowZ_le hh t hc hm pos sum n side v he
  · rw [if_neg once, if_neg (fun again => once ((alike_real x y).mpr again))]
    rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824), mul_min_of_nonneg _ _ (by norm_num : (0:ℝ) ≤ 1073741824),
      Int.cast_min, Int.cast_min, Int.cast_min]
    exact min_le_min (A.shiftZ2_le h t pos sum n side v (x.F0_real low) (x.F1_real low k) (y.Q0_real low) (y.Q1_real low k))
      (min_le_min (min_le_min (sideZ_le hh hc hm) (A.tiltZ_le hh hc n side v x y)) (A.rayZ3_le hh hc hk hm zone n side v x y))

#print axioms Axis.row10_bi
#print axioms Axis.row10_gets
#print axioms Axis.rowZ3_le
#print axioms gets_two_row
#print axioms gets_two_column

end SqPack.O1.Tangent
