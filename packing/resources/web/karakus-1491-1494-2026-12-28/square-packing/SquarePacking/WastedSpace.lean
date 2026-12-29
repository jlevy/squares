module

public import SquarePacking.WastedSpace.HalfInteger
public import SquarePacking.WastedSpace.Orientations
public import SquarePacking.WastedSpace.RealSides
public import SquarePacking.WastedSpace.SharpWaste
public import SquarePacking.WastedSpace.Slicing
public import SquarePacking.Transport.PhaseEdgeFlux
public import Mathlib.Analysis.Asymptotics.Defs

/-! # Minimum wasted area in square packings

`minimumWaste x` allows arbitrary rotations. The paper writes `integerDistance x` as `‖x‖`.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.WastedSpace

/-- One absolute constant gives the lower bound for every positive real rectangle and square. -/
theorem uniformWaste_three_fifths :
    ∃ c > (0 : ℝ),
      (∀ a b : ℝ, 0 < a → 0 < b →
        let p := rectangleBoundaryDefect a b
        c * min p (p ^ (3 / 5 : ℝ)) ≤ minimumRectWaste a b) ∧
      ∀ x : ℝ, 0 < x →
        let p := x * integerDistance x
        c * min p (p ^ (3 / 5 : ℝ)) ≤ minimumWaste x := by
  obtain ⟨B, hB, bound⟩ := rectangleBoundaryDefect_five_thirds
  simpa only [show (5 / 3 : ℝ)⁻¹ = 3 / 5 by norm_num] using
    uniformWaste_of_defect_bound hB (by norm_num : (1 : ℝ) ≤ 5 / 3) bound

/-- At half-integer sides the distance in the rectangle theorem is exactly one half. -/
theorem halfInteger_three_fifths :
    ∃ c > (0 : ℝ), ∀ k : ℕ,
      c * (k : ℝ) ^ (3 / 5 : ℝ) ≤ minimumWaste ((k : ℝ) + 1 / 2) := by
  obtain ⟨c, hc, _, lower⟩ := uniformWaste_three_fifths
  refine ⟨c / 2, half_pos hc, fun k => ?_⟩
  let x := (k : ℝ) + 1 / 2
  have hx : 0 < x := halfSide_pos k
  have dist : integerDistance x = 1 / 2 := by
    rw [integerDistance, show x = (k : ℝ) + 2⁻¹ by simp [x, one_div], round_natCast_add,
      round_two_inv, Int.cast_add, Int.cast_natCast, Int.cast_one]
    rw [show (k : ℝ) + 2⁻¹ - (k + 1) = -(1 / 2) by ring, abs_neg, abs_of_pos (by norm_num)]
  have hk : (k : ℝ) ^ (3 / 5 : ℝ) ≤ k := by
    cases k with
    | zero => norm_num
    | succ n =>
      apply Real.rpow_le_self_of_one_le
      · exact_mod_cast Nat.succ_le_succ (Nat.zero_le n)
      · norm_num
  have hpow : (k : ℝ) ^ (3 / 5 : ℝ) / 2 ≤ (x * (1 / 2)) ^ (3 / 5 : ℝ) := by
    rw [Real.mul_rpow hx.le (by norm_num), div_eq_mul_inv]
    apply mul_le_mul
    · exact Real.rpow_le_rpow (Nat.cast_nonneg k) (by dsimp [x]; linarith) (by norm_num)
    · simpa only [one_div] using (Real.self_le_rpow_of_le_one (by norm_num : (0 : ℝ) ≤ 1 / 2)
        (by norm_num) (by norm_num : (3 / 5 : ℝ) ≤ 1))
    · positivity
    · positivity
  have h := lower x hx
  rw [dist] at h
  apply le_trans _ h
  rw [show c / 2 * (k : ℝ) ^ (3 / 5 : ℝ) = c * ((k : ℝ) ^ (3 / 5 : ℝ) / 2) by ring]
  exact mul_le_mul_of_nonneg_left (le_min (by dsimp [x]; linarith) hpow) hc.le

/-- Each fixed fractional part strictly between zero and one gives the same exponent. -/
theorem minimumWaste_fixed_fraction_three_fifths {r : ℝ} (hr : 0 < r) (hr' : r < 1) :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in Filter.atTop,
      c * (k : ℝ) ^ (3 / 5 : ℝ) ≤ minimumWaste ((k : ℝ) + r) := by
  obtain ⟨c, hc, lower⟩ := minimumWaste_fixed_fraction_of_one_div_le hr hr'
  obtain ⟨k₀, hk₀⟩ := exists_nat_ge (1 / integerDistance r)
  refine ⟨c, hc, ?_⟩
  filter_upwards [Filter.eventually_ge_atTop k₀] with k hk
  exact lower k (hk₀.trans (by exact_mod_cast hk))

open Asymptotics Filter

/-- The phase lower bound and the three-orientation construction give the
sharp order of the minimum wasted area at half-integer sides. -/
theorem halfInteger_three_fifths_theta :
    (fun k : ℕ => minimumWaste ((k : ℝ) + 1 / 2)) =Θ[atTop]
      (fun k => (k : ℝ) ^ (3 / 5 : ℝ)) := by
  obtain ⟨c, hc, lower⟩ := halfInteger_three_fifths
  have norm_waste (k : ℕ) :
      ‖minimumWaste ((k : ℝ) + 1 / 2)‖ = minimumWaste ((k : ℝ) + 1 / 2) :=
    Real.norm_of_nonneg ((mul_nonneg hc.le (by positivity)).trans (lower k))
  constructor
  · apply IsBigO.of_bound (1800 * (2 : ℝ) ^ (3 / 5 : ℝ))
    filter_upwards [eventually_ge_atTop (2000 ^ 5)] with k hk
    have hk' : (2000 : ℝ) ^ 5 ≤ k := by exact_mod_cast hk
    rw [norm_waste, Real.norm_of_nonneg (by positivity), mul_assoc, ← Real.mul_rpow
      (by norm_num : (0 : ℝ) ≤ 2) (Nat.cast_nonneg k)]
    apply (minimumWaste_three_fifths_upper (L := (k : ℝ) + 1 / 2) (by linarith)).trans
    exact mul_le_mul_of_nonneg_left
      (Real.rpow_le_rpow (by positivity) (by linarith) (by norm_num)) (by norm_num)
  · refine isBigO_iff''.mpr ⟨c, hc, Eventually.of_forall fun k => ?_⟩
    rw [norm_waste, Real.norm_of_nonneg (by positivity)]
    exact lower k

open FourAngles SharpWaste.Spans

/-- At every fixed interior fractional part, four orientations attain
the unrestricted leading coefficient. -/
theorem minimumWaste_fixed_fraction_asymptotic {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    (fun k : ℕ => minimumWaste (k + r)) ~[atTop]
        (fun k => coefficientAt r * (k : ℝ) ^ (3 / 5 : ℝ)) ∧
    (fun k : ℕ => orientationWaste 4 (k + r)) ~[atTop]
        (fun k => coefficientAt r * (k : ℝ) ^ (3 / 5 : ℝ)) :=
  (matched_tests hr hu).asymptotic hr hu

private theorem coefficient_limit {r : ℝ} {f : ℕ → ℝ} (hu : r < 1)
    (eq : f ~[atTop] (fun k => coefficientAt r * (k : ℝ) ^ (3 / 5 : ℝ))) :
    Tendsto (fun k => f k / (k : ℝ) ^ (3 / 5 : ℝ)) atTop (nhds (coefficientAt r)) := by
  have p : 0 < coefficientAt r := mul_pos (by norm_num) (optimizer_pos hu)
  have nz : ∀ᶠ k : ℕ in atTop, coefficientAt r * (k : ℝ) ^ (3 / 5 : ℝ) ≠ 0 := by
    filter_upwards [eventually_gt_atTop 0] with k hk
    positivity
  have h := ((isEquivalent_iff_tendsto_one nz).mp eq).mul_const (coefficientAt r)
  rw [one_mul] at h
  apply h.congr'
  filter_upwards [eventually_gt_atTop 0] with k hk
  simp only [Pi.div_apply]
  field_simp

/-- The two ratios have the same limit, normalized by the integer part. -/
theorem fixed_fraction_waste_limits {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    Tendsto (fun k : ℕ => minimumWaste (k + r) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (coefficientAt r)) ∧
    Tendsto (fun k : ℕ => orientationWaste 4 (k + r) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (coefficientAt r)) :=
  let h := minimumWaste_fixed_fraction_asymptotic hr hu
  ⟨coefficient_limit hu h.1,coefficient_limit hu h.2⟩

/-- The limiting cost of enlarging an integer grid by half a unit. -/
theorem halfInteger_waste_limit :
    Tendsto (fun k : ℕ => minimumWaste ((k : ℝ) + 1 / 2) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (10 / 3 * (6 * Real.sqrt 2) ^ (2 / 5 : ℝ))) := by
  have eq : coefficientAt (1 / 2) = 10 / 3 * (6 * Real.sqrt 2) ^ (2 / 5 : ℝ) := by
    unfold coefficientAt scaleFactor
    rw [show 12 * Real.sqrt 2 * (1 - 1 / 2) = 6 * Real.sqrt 2 by ring]
  rw [← eq]
  exact (fixed_fraction_waste_limits (by norm_num) (by norm_num)).1

end SquarePacking.WastedSpace
