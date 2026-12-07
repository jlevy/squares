module

public import SquarePacking.WastedSpace.BoundaryCost
public import SquarePacking.Fourier.RealRigidity

/-! # Waste bounds on real rectangles and fixed fractional parts -/

@[expose] public section
noncomputable section

namespace SquarePacking

/-- Every individual packing satisfies the boundary-defect estimate in the
uniform waste theorem, including packings of zero waste. -/
theorem rectangleBoundaryDefect_five_thirds :
    ∃ B > (0 : ℝ), ∀ {a b : ℝ} {n : ℕ}, 0 < a → 0 < b → ∀ P : Packing (Fin n) a b,
      rectangleBoundaryDefect a b ≤ B * (P.waste + P.waste ^ (5 / 3 : ℝ)) := by
  obtain ⟨A, _, rigid⟩ := exists_realRectangleRigidity
  obtain ⟨C, K, δ, hC, hK, hδ, cost⟩ := exists_boundaryPhaseCost
  exact rectangleBoundaryDefect_of_rigidity hC hK hδ cost rigid

/-- Quantitative uniformity away from integers. The constant and the onset
are explicit in the lower bound on the distance to the nearest integer. -/
theorem minimumWaste_away_from_integers :
    ∃ c > (0 : ℝ), ∀ {δ x : ℝ}, 0 < δ → 1 / δ ≤ x → δ ≤ integerDistance x →
      c * δ ^ (3 / 5 : ℝ) * x ^ (3 / 5 : ℝ) ≤ minimumWaste x := by
  obtain ⟨A, _, rigid⟩ := exists_realRectangleRigidity
  obtain ⟨c, hc, _, bound⟩ := uniformWaste_of_rigidity rigid
  refine ⟨c, hc, ?_⟩
  intro δ x hδ hx hd
  have xpos := (one_div_pos.mpr hδ).trans_le hx
  have hprod := (div_le_iff₀ hδ).mp hx
  have h₁ : 1 ≤ x * integerDistance x := hprod.trans (mul_le_mul_of_nonneg_left hd xpos.le)
  have h := bound x xpos
  rw [min_eq_right (Real.rpow_le_self_of_one_le h₁ (by norm_num))] at h
  apply le_trans _ h
  rw [mul_assoc, ← Real.mul_rpow hδ.le xpos.le, mul_comm δ x]
  exact mul_le_mul_of_nonneg_left (Real.rpow_le_rpow (mul_nonneg xpos.le hδ.le)
    (mul_le_mul_of_nonneg_left hd xpos.le) (by norm_num)) hc.le

/-- The fixed-fraction bound holds as soon as the integer part reaches the reciprocal
of the distance of the fractional part to the nearest integer. -/
theorem minimumWaste_fixed_fraction_of_one_div_le {r : ℝ} (hr : 0 < r) (hr' : r < 1) :
    ∃ c > (0 : ℝ), ∀ k : ℕ, 1 / integerDistance r ≤ (k : ℝ) →
      c * (k : ℝ) ^ (3 / 5 : ℝ) ≤ minimumWaste ((k : ℝ) + r) := by
  obtain ⟨c, hc, bound⟩ := minimumWaste_away_from_integers
  have hd : 0 < integerDistance r := by
    apply abs_pos.mpr
    intro h
    have e := sub_eq_zero.mp h
    have lo : (0 : ℝ) < (round r : ℤ) := e ▸ hr
    have hi : ((round r : ℤ) : ℝ) < 1 := e ▸ hr'
    have h₀ : (0 : ℤ) < round r := by exact_mod_cast lo
    have h₁ : round r < (1 : ℤ) := by exact_mod_cast hi
    omega
  refine ⟨c * integerDistance r ^ (3 / 5 : ℝ), by positivity, ?_⟩
  intro k hk
  have hdist : integerDistance ((k : ℝ) + r) = integerDistance r := by
    simp only [integerDistance, round_natCast_add, Int.cast_add, Int.cast_natCast]
    congr 1
    ring
  have h := bound hd (x := (k : ℝ) + r) (by linarith) hdist.ge
  exact (mul_le_mul_of_nonneg_left (Real.rpow_le_rpow (Nat.cast_nonneg _)
    (le_add_of_nonneg_right hr.le) (by norm_num)) (by positivity)).trans h

end SquarePacking
