module

public import SquarePacking.WastedSpace.ThreeAngles.Limit
import SquarePacking.WastedSpace.SharpWaste.Spans.AllSpans

/-! # Three orientations compared with unrestricted square packing

The construction in `ThreeAngles.Upper` is independent of the sharp lower
bound. Combining the two gives a comparison of the actual wastes on the
same board at every fixed interior fractional part.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.WastedSpace

open Filter Real SharpWaste.Spans

/-- Any factor strictly above the ratio of the two leading coefficients
works for all sufficiently large boards of the given fractional part. -/
theorem three_orientation_comparison {r : ℝ} (hr : 0 < r) (hu : r < 1)
    {c : ℝ} (hc : (32 / 27 : ℝ) ^ (1 / 5 : ℝ) < c) :
    ∀ᶠ k : ℕ in atTop, orientationWaste 3 (k + r) < c * minimumWaste (k + r) := by
  obtain ⟨g,upper,bound⟩ := ThreeAngles.majorant hr hu
  have tests := (((matched_tests hr hu).supply hr hu).families hr).tests hr
  have lower := tests.limit hr hu minimumWaste (fun _ _ => le_rfl)
    (fun _ p => minimumWaste_le_orientationWaste 4 p.le)
  have lt : ThreeAngles.coefficientAt r < c * FourAngles.coefficientAt r := by
    rw [ThreeAngles.coefficient_eq hu]
    exact mul_lt_mul_of_pos_right hc (mul_pos (by norm_num) (optimizer_pos hu))
  filter_upwards [bound, upper.eventually_lt (lower.const_mul c) lt] with k hk b
  apply (div_lt_div_iff_of_pos_right (by positivity : 0 < ((k : ℝ) + r) ^ (3 / 5 : ℝ))).mp
  rw [mul_div_assoc]
  exact hk.trans_lt b

/-- Three orientations give less than 3.46% excess waste eventually. -/
theorem three_orientation_excess_bound {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    ∀ᶠ k : ℕ in atTop, orientationWaste 3 (k + r) < 1.0346 * minimumWaste (k + r) :=
  three_orientation_comparison hr hu (ThreeAngles.factor_bounds.2.trans (by norm_num))

end SquarePacking.WastedSpace
