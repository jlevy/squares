module

public import SquarePacking.Deficiency.Thresholds.Basic
public import SquarePacking.Deficiency.Asymptotics
import Mathlib.Analysis.SpecialFunctions.Pow.Asymptotics

/-! # Growth of the fixed-deletion threshold

Compare K(d) with the first successful side and its predecessor. The
two-sided order of cStar suffices, without any numerical or geometric inputs.
-/

@[expose] public section
noncomputable section

open Filter Asymptotics Topology

namespace SquarePacking.Deficiency.Thresholds

def gridRatio (k : ℕ) : ℝ := cStar k / (k : ℝ) ^ (3 / 8 : ℝ)

def tailRatio (k : ℕ) : ℝ := tailMinimum k / (k : ℝ) ^ (3 / 8 : ℝ)

def normalized (d : ℕ) : ℝ := deletionThreshold d / (d : ℝ) ^ (8 / 3 : ℝ)

theorem tendsto_threshold : Tendsto deletionThreshold atTop atTop := by
  refine tendsto_atTop.mpr fun k => ?_
  filter_upwards [eventually_ge_atTop (k ^ 2)] with d hd
  by_contra! h
  exact (valid (d := d) h.le).not_ge hd

theorem tendsto_last : Tendsto (fun d => deletionThreshold d - 1) atTop atTop := by
  refine tendsto_atTop.mpr fun k => ?_
  filter_upwards [tendsto_threshold.eventually (eventually_ge_atTop (k + 1))] with d h
  exact Nat.le_sub_one_of_lt h

theorem tendsto_tail : Tendsto tailMinimum atTop atTop := by
  refine tendsto_atTop.mpr fun d => ?_
  filter_upwards [eventually_ge_atTop (deletionThreshold d)] with k hk
  exact (inverse ((spec d).1.trans hk)).mp hk

theorem reciprocal_power {p : ℝ} (hp : 0 < p) :
    Tendsto (fun n : ℕ => 1 / (n : ℝ) ^ p) atTop (𝓝 0) :=
  tendsto_const_nhds.div_atTop ((tendsto_rpow_atTop hp).comp tendsto_natCast_atTop_atTop)

theorem tail_le_grid (k : ℕ) : tailRatio k ≤ gridRatio k :=
  div_le_div_of_nonneg_right (Nat.cast_le.mpr (tailMinimum_le le_rfl)) (by positivity)

theorem grid_upper : ∀ᶠ k in atTop, gridRatio k ≤ 18000 := by
  filter_upwards [Coefficients.normalized_eventually_le, eventually_ge_atTop 1] with k h hk
  apply le_trans _ h
  unfold gridRatio Coefficients.normalized
  rw [packingDeficiency_eq_cStar_add_one hk]
  exact div_le_div_of_nonneg_right (Nat.cast_le.mpr (by omega)) (by positivity)

/-- A lower estimate at every later grid holds at the tail minimum as well. -/
theorem tail_lower_of_grid {a : ℝ} (ha : ∀ᶠ k in atTop, a ≤ gridRatio k) :
    ∀ᶠ k in atTop, a ≤ tailRatio k := by
  obtain ⟨N, hN⟩ := eventually_atTop.mp ha
  filter_upwards [eventually_ge_atTop N, eventually_ge_atTop 1] with k h hk
  obtain ⟨n, hn, eq⟩ := attained k
  apply (hN n (h.trans hn)).trans
  unfold tailRatio gridRatio
  rw [eq]
  have pos : 0 < (k : ℝ) := by exact_mod_cast hk
  exact div_le_div_of_nonneg_left (by positivity) (by positivity)
    (Real.rpow_le_rpow pos.le (Nat.cast_le.mpr hn) (by norm_num))

theorem grid_lower : ∃ a > (0 : ℝ), ∀ᶠ k in atTop, a ≤ gridRatio k := by
  obtain ⟨a, ha, h⟩ := cStar_three_eighths
  refine ⟨a, ha, ?_⟩
  filter_upwards [h, eventually_ge_atTop 1] with k hk pos
  have : 0 < (k : ℝ) := by exact_mod_cast pos
  exact (le_div_iff₀ (by positivity)).mpr hk

theorem tail_pos : ∀ᶠ k in atTop, 0 < tailRatio k := by
  obtain ⟨a, ha, h⟩ := grid_lower
  exact (tail_lower_of_grid h).mono fun _ hk => ha.trans_le hk

/-- Change from a normalized deletion count to a normalized side. -/
theorem power_swap (k d : ℕ) :
    ((d : ℝ) / (k : ℝ) ^ (3 / 8 : ℝ)) ^ (-(8 / 3) : ℝ) =
      (k : ℝ) / (d : ℝ) ^ (8 / 3 : ℝ) := by
  rw [Real.rpow_neg (by positivity), Real.div_rpow (by positivity) (by positivity),
    ← Real.rpow_mul (Nat.cast_nonneg _), inv_div]
  norm_num

/-- At the starting side at least d deletions are harmless. -/
theorem lower_at_start {d : ℕ} (hd : 1 ≤ d) :
    tailRatio (deletionThreshold d) ^ (-(8 / 3) : ℝ) ≤ normalized d := by
  unfold tailRatio normalized
  rw [power_swap]
  have pos : 0 < (d : ℝ) := by exact_mod_cast hd
  exact div_le_div_of_nonneg_left (by positivity) (by positivity)
    (Real.rpow_le_rpow pos.le (Nat.cast_le.mpr ((inverse (spec d).1).mp le_rfl)) (by norm_num))

/-- The price of replacing the last failure by the next side is exactly 1/d^(8/3). -/
theorem upper_at_last {d : ℕ} (hd : 1 ≤ d) (hp : 0 < gridRatio (deletionThreshold d - 1)) :
    normalized d ≤ gridRatio (deletionThreshold d - 1) ^ (-(8 / 3) : ℝ) +
      1 / (d : ℝ) ^ (8 / 3 : ℝ) := by
  obtain ⟨pos, fail⟩ := (last_failure hd).1
  rw [packingDeficiency_eq_cStar_add_one pos] at fail
  have small : (cStar (deletionThreshold d - 1) : ℝ) ≤ d := Nat.cast_le.mpr (by omega)
  have bound := Real.rpow_le_rpow_of_nonpos hp
    (div_le_div_of_nonneg_right small (by positivity)) (by norm_num : -(8 / 3 : ℝ) ≤ 0)
  rw [power_swap] at bound
  have eq : (deletionThreshold d : ℝ) = ↑(deletionThreshold d - 1) + (1 : ℝ) := by
    exact_mod_cast (Nat.sub_add_cancel (spec d).1).symm
  unfold normalized
  rw [eq, add_div]
  exact add_le_add_left bound _

theorem normalized_bounds :
    ∃ a b : ℝ, 0 < a ∧ 0 < b ∧ ∀ᶠ d in atTop, a ≤ normalized d ∧ normalized d ≤ b := by
  obtain ⟨c, hc, h⟩ := grid_lower
  refine ⟨18000 ^ (-(8 / 3) : ℝ), c ^ (-(8 / 3) : ℝ) + 1, by positivity, by positivity, ?_⟩
  filter_upwards [eventually_ge_atTop 1, tendsto_threshold.eventually grid_upper,
    tendsto_last.eventually h, tendsto_threshold.eventually tail_pos,
    (reciprocal_power (p := 8 / 3) (by norm_num)).eventually (ge_mem_nhds zero_lt_one)]
    with d hd up lo pos err
  constructor
  · exact (Real.rpow_le_rpow_of_nonpos pos ((tail_le_grid _).trans up) (by norm_num)).trans
      (lower_at_start hd)
  · exact (upper_at_last hd (hc.trans_le lo)).trans
      (add_le_add (Real.rpow_le_rpow_of_nonpos hc lo (by norm_num)) err)

theorem deletionThreshold_theta :
    (fun d : ℕ => (deletionThreshold d : ℝ)) =Θ[atTop] (fun d => (d : ℝ) ^ (8 / 3 : ℝ)) := by
  obtain ⟨a, b, ha, _, bounds⟩ := normalized_bounds
  constructor
  · apply IsBigO.of_bound b
    filter_upwards [bounds, eventually_ge_atTop 1] with d h hd
    have : 0 < (d : ℝ) := by exact_mod_cast hd
    rw [Real.norm_of_nonneg (by positivity), Real.norm_of_nonneg (by positivity)]
    exact (div_le_iff₀ (by positivity)).mp h.2
  · refine isBigO_iff''.mpr ⟨a, ha, ?_⟩
    filter_upwards [bounds, eventually_ge_atTop 1] with d h hd
    have : 0 < (d : ℝ) := by exact_mod_cast hd
    rw [Real.norm_of_nonneg (by positivity), Real.norm_of_nonneg (by positivity)]
    exact (le_div_iff₀ (by positivity)).mp h.1

theorem tailMinimum_theta :
    (fun k : ℕ => (tailMinimum k : ℝ)) =Θ[atTop] (fun k => (k : ℝ) ^ (3 / 8 : ℝ)) := by
  obtain ⟨a, ha, lower⟩ := grid_lower
  constructor
  · apply IsBigO.of_bound 18000
    filter_upwards [grid_upper, eventually_ge_atTop 1] with k hk pos
    have : 0 < (k : ℝ) := by exact_mod_cast pos
    rw [Real.norm_of_nonneg (by positivity), Real.norm_of_nonneg (by positivity)]
    exact (div_le_iff₀ (by positivity)).mp ((tail_le_grid k).trans hk)
  · refine isBigO_iff''.mpr ⟨a, ha, ?_⟩
    filter_upwards [tail_lower_of_grid lower, eventually_ge_atTop 1] with k hk pos
    have : 0 < (k : ℝ) := by exact_mod_cast pos
    rw [Real.norm_of_nonneg (by positivity), Real.norm_of_nonneg (by positivity)]
    exact (le_div_iff₀ (by positivity)).mp hk

end SquarePacking.Deficiency.Thresholds
