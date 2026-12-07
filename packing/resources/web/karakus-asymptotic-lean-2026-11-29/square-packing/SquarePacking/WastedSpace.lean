module

public import SquarePacking.WastedSpace.HalfInteger
public import SquarePacking.WastedSpace.RealSides

/-! # Minimum wasted area in square packings

`minimumWaste x` is the minimum area left uncovered by unit squares of arbitrary
orientations inside a square of side `x`. In the paper, `integerDistance x` is written `‖x‖`.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.WastedSpace

/-- An absolute constant works for every half-integer side length. -/
theorem halfInteger_three_fifths :
    ∃ c > (0 : ℝ), ∀ k : ℕ,
      c * (k : ℝ) ^ (3 / 5 : ℝ) ≤ minimumWaste ((k : ℝ) + 1 / 2) := by
  obtain ⟨C, hC, lower⟩ := halfInteger_three_fifths_scaled
  refine ⟨C⁻¹, inv_pos.mpr hC, fun k => ?_⟩
  have hk : (k : ℝ) ≤ ((2 * k + 1 : ℕ) : ℝ) := by
    exact_mod_cast (show k ≤ 2 * k + 1 by omega)
  rw [inv_mul_eq_div, div_le_iff₀ hC, mul_comm (minimumWaste _) C]
  exact (Real.rpow_le_rpow (Nat.cast_nonneg k) hk (by norm_num : (0 : ℝ) ≤ 3 / 5)).trans (lower k)

/-- One absolute constant gives the lower bound for every positive real rectangle and square. -/
theorem uniformWaste_three_fifths :
    ∃ c > (0 : ℝ),
      (∀ a b : ℝ, 0 < a → 0 < b →
        let p := rectangleBoundaryDefect a b
        c * min p (p ^ (3 / 5 : ℝ)) ≤ minimumRectWaste a b) ∧
      ∀ x : ℝ, 0 < x →
        let p := x * integerDistance x
        c * min p (p ^ (3 / 5 : ℝ)) ≤ minimumWaste x := by
  obtain ⟨A, _, rigid⟩ := exists_realRectangleRigidity
  exact uniformWaste_of_rigidity rigid

/-- Each fixed fractional part strictly between zero and one gives the same exponent. -/
theorem minimumWaste_fixed_fraction_three_fifths {r : ℝ} (hr : 0 < r) (hr' : r < 1) :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in Filter.atTop,
      c * (k : ℝ) ^ (3 / 5 : ℝ) ≤ minimumWaste ((k : ℝ) + r) := by
  obtain ⟨c, hc, lower⟩ := minimumWaste_fixed_fraction_of_one_div_le hr hr'
  obtain ⟨k₀, hk₀⟩ := exists_nat_ge (1 / integerDistance r)
  refine ⟨c, hc, ?_⟩
  filter_upwards [Filter.eventually_ge_atTop k₀] with k hk
  exact lower k (hk₀.trans (by exact_mod_cast hk))

end SquarePacking.WastedSpace
