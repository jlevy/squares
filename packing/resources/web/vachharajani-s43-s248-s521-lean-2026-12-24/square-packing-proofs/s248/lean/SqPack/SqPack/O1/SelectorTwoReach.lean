import SqPack.O1.SelectorRayReach
import SqPack.O1.SelectorTwo
import SqPack.O1.SelectorTwoFold

/-!
# The reach of a row with two shift functions

`Reach2` of `SelectorRayReach` with the values `A₁`, `A`, `B` on the first and `A₁'`, `A'`, `B'` on the second quadrant of directions.  Each side reads one function only: `flat`, `plus`, `east`, `north` the first,
`steep`, `minus`, `west`, `south` the second.

* `Reach3`, `reach_two`, `reach_two_column` : between two reaches the tile claims every element of the row (of the column);
* `twice_of`                                : a lower bound of the two diagonal sides that whole numbers can carry;
* `bend4_swap`, `bend4_odd`                 : a mirror exchanges the two functions, a half turn changes the sign;
* `Sown.ofTwo`, `Sown.ofTwo_twisted`        : the table of such rows and its symmetries.

Nothing is assumed.  Device: the directional selectors of Joost de Winter and Hakan Karakus.  Text made by `work/opus/r44/mk_two44.py` (long parts from the one-function modules with counted changes).
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1

/-! ### The shift function: mirror and half turn -/

theorem hat_zero (m A₁ A B p : ℝ) (hp : 0 ≤ p) : hat m A₁ A B p 0 = 0 := by rw [hat_low (by rw [mul_zero]; exact hp), mul_zero]

theorem hat_axis {m : ℝ} (hm : 1 < m) (A₁ A B r : ℝ) (hr : 0 ≤ r) : hat m A₁ A B 0 r = 0 := by rw [hat_high hm (by rw [mul_zero]; exact hr) le_rfl, mul_zero]

/-- A mirror exchanges the two functions. -/
theorem bend4_swap {m : ℝ} (hm : 1 < m) (A₁ A B A₁' A' B' a b : ℝ) : bend4 m A₁' A' B' A₁ A B (-a) b = bend4 m A₁ A B A₁' A' B' a b := by
  unfold bend4
  rw [abs_neg]
  rcases lt_trichotomy a 0 with neg | zero | pos
  · rw [if_pos (show 0 ≤ -a by linarith), if_neg (show ¬0 ≤ a by linarith), if_neg (show ¬-a ≤ 0 by linarith), if_pos (show a ≤ 0 by linarith)]
  · subst zero
    simp only [neg_zero, le_refl, if_true, abs_zero, hat_axis hm _ _ _ _ (abs_nonneg b)]
  · rw [if_neg (show ¬0 ≤ -a by linarith), if_pos (show 0 ≤ a by linarith), if_pos (show -a ≤ 0 by linarith), if_neg (show ¬a ≤ 0 by linarith)]

/-- A half turn changes the sign. -/
theorem bend4_odd (m A₁ A B A₁' A' B' a b : ℝ) : bend4 m A₁ A B A₁' A' B' (-a) (-b) = -bend4 m A₁ A B A₁' A' B' a b := by
  unfold bend4
  rw [abs_neg, abs_neg]
  have left : (0 ≤ -a) = (a ≤ 0) := propext neg_nonneg
  have right : (-a ≤ 0) = (0 ≤ a) := propext neg_nonpos
  simp only [left, right]
  rcases lt_trichotomy b 0 with neg | zero | pos
  · rw [if_pos (show 0 ≤ -b by linarith), if_neg (show ¬0 ≤ b by linarith), neg_neg]
  · subst zero
    simp only [neg_zero, le_refl, if_true, abs_zero, hat_zero _ _ _ _ _ (abs_nonneg a), ite_self]
  · rw [if_neg (show ¬0 ≤ -b by linarith), if_pos (show 0 ≤ b by linarith)]

theorem bend4_neg (m A₁ A B A₁' A' B' a b : ℝ) : bend4 m (-A₁) (-A) (-B) (-A₁') (-A') (-B') a b = -bend4 m A₁ A B A₁' A' B' a b := by
  unfold bend4
  rw [hat_neg, hat_neg]
  split_ifs <;> ring

/-! ### Tables of such rows -/

/-- The table whose row `j` is `two (at j) m (A₁ j) (A j) (B j) (A₁' j) (A' j) (B' j)`; the column `i` is the row `i` with the two coordinates exchanged, that is the row turned by a quarter with its two functions
exchanged. -/
noncomputable def Sown.ofTwo (P k one n : ℕ) (m : ℝ) (at_ A₁ A B A₁' A' B' : ℕ → ℝ) (h : ℕ → ℕ → ℕ) : Sown where
  P := P
  w := k
  B := k
  one := one
  m := n
  n := n
  col := fun i => twoColumn (at_ i) m (A₁' i) (A' i) (B' i) (A₁ i) (A i) (B i)
  row := fun i => two (at_ i) m (A₁ i) (A i) (B i) (A₁' i) (A' i) (B' i)
  v := h
  h := h

/-- **A table of rows with two functions has the symmetries of the square** as soon as the row `μ i` stands at the same height with the two functions exchanged and the ticks reversed, and the row `ρ i` at `k - at i` with
both functions exchanged and negated and the same ticks. -/
theorem Sown.ofTwo_twisted {P k one n : ℕ} {m : ℝ} (hm : 1 < m) {at_ A₁ A B A₁' A' B' : ℕ → ℝ} {h : ℕ → ℕ → ℕ} {ρ μ : ℕ → ℕ} (back : ∀ i < n, ρ i < n ∧ ρ (ρ i) = i) (turn : ∀ i < n, μ i < n ∧ μ (μ i) = i)
    (far : ∀ i < n, at_ (ρ i) = k - at_ i ∧ (A₁ (ρ i) = -A₁' i ∧ A (ρ i) = -A' i ∧ B (ρ i) = -B' i) ∧ (A₁' (ρ i) = -A₁ i ∧ A' (ρ i) = -A i ∧ B' (ρ i) = -B i))
    (same : ∀ i < n, at_ (μ i) = at_ i ∧ (A₁ (μ i) = A₁' i ∧ A (μ i) = A' i ∧ B (μ i) = B' i) ∧ (A₁' (μ i) = A₁ i ∧ A' (μ i) = A i ∧ B' (μ i) = B i))
    (twin : ∀ i < n, ∀ t < P*k, h (ρ i) t = h i t) (even : ∀ i < n, ∀ t < P*k, h (μ i) (P*k-1-t) = h i t) : (Sown.ofTwo P k one n m at_ A₁ A B A₁' A' B' h).Twisted k ρ μ where
  w := rfl
  B := rfl
  lines := rfl
  both := fun _ _ _ _ => rfl
  back := back
  turn := turn
  flipCol := by
    intro i less z v
    obtain ⟨e0, ⟨e1, e2, e3⟩, e4, e5, e6⟩ := far i less
    show at_ i * v 0 + z * v 1 + bend4 m (A₁' i) (A' i) (B' i) (A₁ i) (A i) (B i) (-v 1) (v 0) =
      at_ (ρ i) * -v 0 + z * v 1 + bend4 m (A₁' (ρ i)) (A' (ρ i)) (B' (ρ i)) (A₁ (ρ i)) (A (ρ i)) (B (ρ i)) (-v 1) (-v 0) + k * v 0
    rw [e0, e1, e2, e3, e4, e5, e6, bend4_neg, bend4_odd, neg_neg, bend4_swap hm (A₁ i) (A i) (B i) (A₁' i) (A' i) (B' i) (v 1) (v 0)]; ring
  flipRow := by
    intro i less z v
    obtain ⟨e0, ⟨e1, e2, e3⟩, e4, e5, e6⟩ := same i less
    show z * v 0 + at_ i * v 1 + bend4 m (A₁ i) (A i) (B i) (A₁' i) (A' i) (B' i) (v 0) (v 1) =
      (k - z) * -v 0 + at_ (μ i) * v 1 + bend4 m (A₁ (μ i)) (A (μ i)) (B (μ i)) (A₁' (μ i)) (A' (μ i)) (B' (μ i)) (-v 0) (v 1) + k * v 0
    rw [e0, e1, e2, e3, e4, e5, e6, bend4_swap hm]; ring
  turnCol := by
    intro i less z v
    obtain ⟨e0, ⟨e1, e2, e3⟩, e4, e5, e6⟩ := same i less
    show at_ i * v 0 + z * v 1 + bend4 m (A₁' i) (A' i) (B' i) (A₁ i) (A i) (B i) (-v 1) (v 0) =
      (k - z) * -v 1 + at_ (μ i) * v 0 + bend4 m (A₁ (μ i)) (A (μ i)) (B (μ i)) (A₁' (μ i)) (A' (μ i)) (B' (μ i)) (-v 1) (v 0) + k * v 1
    rw [e0, e1, e2, e3, e4, e5, e6]; ring
  turnRow := by
    intro i less z v
    obtain ⟨e0, ⟨e1, e2, e3⟩, e4, e5, e6⟩ := far i less
    show z * v 0 + at_ i * v 1 + bend4 m (A₁ i) (A i) (B i) (A₁' i) (A' i) (B' i) (v 0) (v 1) =
      at_ (ρ i) * -v 1 + z * v 0 + bend4 m (A₁' (ρ i)) (A' (ρ i)) (B' (ρ i)) (A₁ (ρ i)) (A (ρ i)) (B (ρ i)) (-v 0) (-v 1) + k * v 1
    rw [e0, e1, e2, e3, e4, e5, e6, bend4_neg, bend4_odd, neg_neg]; ring
  twin := twin
  even := even

end SqPack.O1

namespace SqPack.O1.Tangent

/-! ### What a tile claims -/

/-- `r` ticks from the foot of the centre the tile still claims the row: the two edge normals, the axis, the two diagonals, the four directions of the ray `m`; `A₁`, `A`, `B` on the first quadrant, `A₁'`, `A'`, `B'` on
the second. -/
structure Reach3 (h κ σ m o A₁ A B A₁' A' B' r : ℝ) : Prop where
  flat : r ≤ h*κ + o*σ - hat m A₁ A B 1 σ
  steep : r*σ ≤ h*κ - o + hat m A₁' A' B' σ 1
  side : r*κ ≤ h*(1+σ)
  plus : (r-(o-A₁))*κ ≤ 2*h
  minus : (r+(o-A₁'))*κ ≤ 2*h
  east : (m*r-(o-A))*κ ≤ h*(m+σ+|m*σ-1|)
  west : (m*r+(o-A'))*κ ≤ h*(m+1+(m-1)*σ)
  north : (r-m*o+B)*κ ≤ h*(m+1+(m-1)*σ)
  south : (r+m*o-B')*κ ≤ h*(m+σ+|m*σ-1|)

/-- **Between two reaches all tests hold.** -/
theorem onBoth_of_reach {C S κ σ h P m o A₁ A B A₁' A' B' r r' U : ℝ} (hP : 0 < P) (half : 2*h = P) (hm : 0 ≤ m) (hσ : 0 ≤ σ) (pos : 0 < C) (hc : κ*C = 1) (hs : S = σ*C)
    (met : |o| * κ ≤ h*(1+σ)) (right : Reach3 h κ σ m o A₁ A B A₁' A' B' r) (left : Reach3 h κ σ m (-o) (-A₁) (-A) (-B) (-A₁') (-A') (-B') r') (low : -r' ≤ U) (high : U ≤ r) :
    OnBoth C S m (A₁/P) (A/P) (B/P) (A₁'/P) (A'/P) (B'/P) (U/P) (o/P) := by
  have pull : ∀ {x y : ℝ}, x*κ ≤ y → x ≤ y*C := by
    intro x y le
    have one := mul_le_mul_of_nonneg_right le pos.le
    rwa [mul_assoc, hc, mul_one] at one
  have push : ∀ {x y : ℝ}, x ≤ y*κ → x*C ≤ y := by
    intro x y le
    have one := mul_le_mul_of_nonneg_right le pos.le
    rwa [mul_assoc, hc, mul_one] at one
  have wide : (C+S)/2*P = h*(1+σ)*C := by rw [hs, ← half]; ring
  have corner : |m*S-C| = |m*σ-1| * C := by rw [hs, show m*(σ*C)-C = (m*σ-1)*C by ring, abs_mul, abs_of_pos pos]
  have outer : (m*C+S+|m*S-C|)/2*P = h*(m+σ+|m*σ-1|)*C := by rw [corner, hs, ← half]; ring
  have inner : ((m+1)*C+(m-1)*S)/2*P = h*(m+1+(m-1)*σ)*C := by rw [hs, ← half]; ring
  have more : m*U ≤ m*r := mul_le_mul_of_nonneg_left high hm
  have less : m*(-U) ≤ m*r' := mul_le_mul_of_nonneg_left (by linarith) hm
  have along : hat m (A₁/P) (A/P) (B/P) C S = C * hat m A₁ A B 1 σ / P := by
    rw [hat_div, show hat m A₁ A B C S = hat m A₁ A B (C*1) (C*σ) by rw [mul_one, hs, mul_comm σ C], hat_scale pos]
  have across : hat m (A₁'/P) (A'/P) (B'/P) S C = C * hat m A₁' A' B' σ 1 / P := by
    rw [hat_div, show hat m A₁' A' B' S C = hat m A₁' A' B' (C*σ) (C*1) by rw [mul_one, hs, mul_comm σ C], hat_scale pos]
  have flat' := left.flat
  have steep' := left.steep
  rw [hat_neg] at flat' steep'
  have full : C*P = 2*h*C := by rw [half]; ring
  have side : |U/P| ≤ (C+S)/2 := by
    rw [abs_div, abs_of_pos hP, div_le_iff₀ hP, wide]
    have one := pull right.side
    have two := pull left.side
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  have tall : |o/P| ≤ (C+S)/2 := by
    rw [abs_div, abs_of_pos hP, div_le_iff₀ hP, wide]
    exact pull met
  have plus : |U/P - o/P + A₁/P| ≤ C := by
    rw [show U/P - o/P + A₁/P = (U-(o-A₁))/P by ring, abs_div, abs_of_pos hP, div_le_iff₀ hP, full]
    have one := pull right.plus
    have two := pull left.plus
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  have minus : |-(U/P) - o/P + A₁'/P| ≤ C := by
    rw [show -(U/P) - o/P + A₁'/P = -(U+(o-A₁'))/P by ring, abs_div, abs_of_pos hP, div_le_iff₀ hP, full, abs_neg]
    have one := pull right.minus
    have two := pull left.minus
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  refine ⟨⟨side, tall, plus, ?_, ?_, ?_⟩, ⟨side, tall, minus, ?_, ?_, ?_⟩⟩
  · rw [show m*(U/P) - o/P + A/P = (m*U-(o-A))/P by ring, abs_div, abs_of_pos hP, div_le_iff₀ hP, outer]
    have one := pull right.east
    have two := pull left.east
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  · rw [show U/P - m*(o/P) + B/P = (U-m*o+B)/P by ring, abs_div, abs_of_pos hP, div_le_iff₀ hP, inner]
    have one := pull right.north
    have two := pull left.north
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  · rw [along, show U/P*C - o/P*S + C * hat m A₁ A B 1 σ / P = (U-o*σ+hat m A₁ A B 1 σ)*C/P by rw [hs]; ring, abs_div, abs_of_pos hP, div_le_iff₀ hP,
      show (1:ℝ)/2*P = h by linarith]
    have one := push (x := U-o*σ+hat m A₁ A B 1 σ) (y := h) (by linarith [right.flat])
    have two := push (x := -(U-o*σ+hat m A₁ A B 1 σ)) (y := h) (by linarith)
    exact abs_le.mpr ⟨by linarith, one⟩
  · rw [show -(m*(U/P)) - o/P + A'/P = -(m*U+(o-A'))/P by ring, abs_div, abs_of_pos hP, div_le_iff₀ hP, inner, abs_neg]
    have one := pull right.west
    have two := pull left.west
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  · rw [show -(U/P) - m*(o/P) + B'/P = -(U+m*o-B')/P by ring, abs_div, abs_of_pos hP, div_le_iff₀ hP, outer, abs_neg]
    have one := pull right.south
    have two := pull left.south
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  · rw [across, show -(U/P*S) - o/P*C + C * hat m A₁' A' B' σ 1 / P = -((U*σ+o-hat m A₁' A' B' σ 1)*C)/P by rw [hs]; ring, abs_div, abs_of_pos hP, div_le_iff₀ hP,
      show (1:ℝ)/2*P = h by linarith, abs_neg]
    have rise := mul_le_mul_of_nonneg_right high hσ
    have fall := mul_le_mul_of_nonneg_right (show -U ≤ r' by linarith) hσ
    have one := push (x := U*σ+o-hat m A₁' A' B' σ 1) (y := h) (by linarith [right.steep])
    have two := push (x := -(U*σ+o-hat m A₁' A' B' σ 1)) (y := h) (by linarith)
    exact abs_le.mpr ⟨by linarith, one⟩

section tiles

variable {tile : USq} {σ κ P h X Y : ℝ}

/-- **The elements of a row with two functions between two reaches are claimed.** -/
theorem reach_two (hP : 0 < P) (half : 2*h = P) (hσ : 0 ≤ σ) (hσ1 : σ ≤ 1) (pos : 0 < Real.cos tile.angle) (hc : κ * Real.cos tile.angle = 1)
    (hs : Real.sin tile.angle = σ * Real.cos tile.angle) (hX : X = P*tile.x) (hY : Y = P*tile.y) {m n A₁ A B A₁' A' B' r r' z : ℝ} (hm : 1 < m)
    (met : |Y-n| * κ ≤ h*(1+σ)) (right : Reach3 h κ σ m (Y-n) A₁ A B A₁' A' B' r) (left : Reach3 h κ σ m (n-Y) (-A₁) (-A) (-B) (-A₁') (-A') (-B') r') (low : X - r' ≤ z) (high : z ≤ X + r) :
    Claims tile (two (n/P) m (A₁/P) (A/P) (B/P) (A₁'/P) (A'/P) (B'/P) (z/P)) := by
  have zero : 0 ≤ Real.sin tile.angle := by rw [hs]; exact mul_nonneg hσ pos.le
  have less : Real.sin tile.angle ≤ Real.cos tile.angle := by
    rw [hs]
    have one := mul_le_mul_of_nonneg_right hσ1 pos.le
    linarith
  refine claims_two hm zero less ?_
  have on := onBoth_of_reach (U := z-X) hP half (by linarith) hσ pos hc hs met right (by rwa [neg_sub]) (by linarith) (by linarith)
  have first : z/P - tile.x = (z-X)/P := by rw [hX, sub_div, mul_div_cancel_left₀ _ hP.ne']
  have second : tile.y - n/P = (Y-n)/P := by rw [hY, sub_div, mul_div_cancel_left₀ _ hP.ne']
  rw [first, second]
  exact on

/-- **The same for a column**; here the first reach goes down. -/
theorem reach_two_column (hP : 0 < P) (half : 2*h = P) (hσ : 0 ≤ σ) (hσ1 : σ ≤ 1) (pos : 0 < Real.cos tile.angle) (hc : κ * Real.cos tile.angle = 1)
    (hs : Real.sin tile.angle = σ * Real.cos tile.angle) (hX : X = P*tile.x) (hY : Y = P*tile.y) {m n A₁ A B A₁' A' B' r r' z : ℝ} (hm : 1 < m)
    (met : |X-n| * κ ≤ h*(1+σ)) (down : Reach3 h κ σ m (X-n) A₁ A B A₁' A' B' r) (up : Reach3 h κ σ m (n-X) (-A₁) (-A) (-B) (-A₁') (-A') (-B') r') (low : Y - r ≤ z) (high : z ≤ Y + r') :
    Claims tile (twoColumn (n/P) m (A₁/P) (A/P) (B/P) (A₁'/P) (A'/P) (B'/P) (z/P)) := by
  have zero : 0 ≤ Real.sin tile.angle := by rw [hs]; exact mul_nonneg hσ pos.le
  have less : Real.sin tile.angle ≤ Real.cos tile.angle := by
    rw [hs]
    have one := mul_le_mul_of_nonneg_right hσ1 pos.le
    linarith
  refine claims_two_column hm zero less ?_
  have on := onBoth_of_reach (U := Y-z) hP half (by linarith) hσ pos hc hs met down (by rwa [neg_sub]) (by linarith) (by linarith)
  have first : tile.y - z/P = (Y-z)/P := by rw [hY, sub_div, mul_div_cancel_left₀ _ hP.ne']
  have second : tile.x - n/P = (X-n)/P := by rw [hX, sub_div, mul_div_cancel_left₀ _ hP.ne']
  rw [first, second]
  exact on

end tiles

/-- A lower bound of the diagonal shadow. -/
theorem twice_of {h κ σ c x : ℝ} (hh : 0 ≤ h) (hκ : 0 ≤ κ) (hc : 0 ≤ c) (sq : κ^2 = 1+σ^2) (low : x ≤ h*(c*(3-c^2*(1+σ^2)))) : x*κ ≤ 2*h := by
  have one := mul_le_mul_of_nonneg_right low hκ
  have two := mul_le_mul_of_nonneg_left (inv_root_low hκ hc) hh
  rw [sq] at two
  linarith [show h*(c*(3-c^2*(1+σ^2))/2*κ)*2 = h*(c*(3-c^2*(1+σ^2)))*κ by ring]

#print axioms reach_two
#print axioms reach_two_column
#print axioms SqPack.O1.Sown.ofTwo_twisted

end SqPack.O1.Tangent
