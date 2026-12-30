module

public import SquarePacking.Deficiency.SharpLimit.Bounds
public import SquarePacking.Deficiency.Thresholds.GapMean
public import Mathlib.Analysis.Asymptotics.AsymptoticEquivalent
import Mathlib.Tactic.NormNum

/-! # The limiting grid deficiency and the last exceptional grid

The lower bound comes from WallSequence.critical_le_liminf. The parameter
upper is the limsup inequality from Hosono's Theorem 2. The conversion
from the stated error estimate is grid_limsup_of_hosono.

The inverse threshold argument uses the last failure of a deletion count.
It needs no monotonicity of the packing deficiency.
-/

@[expose] public section
noncomputable section

open Filter Topology Asymptotics

namespace SquarePacking.Deficiency.SharpLimit

open Thresholds Wall

theorem grid_limit (upper : limsup gridRatio atTop ≤ critical) :
    Tendsto gridRatio atTop (𝓝 critical) :=
  tendsto_of_le_liminf_of_limsup_le grid_liminf upper grid_bdd grid_bdd_below

theorem threshold_limit (upper : limsup gridRatio atTop ≤ critical) :
    Tendsto normalized atTop (𝓝 (9 / 32768)) :=
  tendsto_of_le_liminf_of_limsup_le (hosono_liminf upper) threshold_limsup
    normalized_upper normalized_lower

theorem deficiency_limit (upper : limsup gridRatio atTop ≤ critical) :
    Tendsto Coefficients.normalized atTop (𝓝 critical) := by
  apply (tendsto_deficiency_iff critical_pos).mpr
  rw [critical, hosono_power]
  exact threshold_limit upper

theorem threshold_asymptotic (upper : limsup gridRatio atTop ≤ critical) :
    (fun j : ℕ => (deletionThreshold j : ℝ)) ~[atTop]
      (fun j => 9 / 32768 * (j : ℝ) ^ (8 / 3 : ℝ)) := by
  have b : (9 / 32768 : ℝ) ≠ 0 := by norm_num
  apply (isEquivalent_iff_tendsto_one ?_).mpr
  · have h := (threshold_limit upper).div_const (9 / 32768)
    rw [div_self b] at h
    simpa only [Pi.div_def, normalized, div_div, mul_comm (9 / 32768 : ℝ)] using h
  · filter_upwards [eventually_gt_atTop 0] with j hj
    exact ne_of_gt (by positivity)

theorem step_limit (upper : limsup gridRatio atTop ≤ critical) :
    Tendsto stepRatio atTop (𝓝 1) :=
  stepRatio_tendsto (by norm_num : (0 : ℝ) < 9 / 32768) (threshold_limit upper)

/-- This determines the Cesàro mean of the gaps scaled by j^(5/3).
Individual normalized gaps need not be controlled by this argument. -/
theorem gap_mean (upper : limsup gridRatio atTop ≤ critical) :
    Tendsto (fun n : ℕ => (∑ d ∈ Finset.range n, gapRatio (d + 1)) / (n : ℝ))
      atTop (𝓝 (3 / 4096)) := by
  rw [show (3 / 4096 : ℝ) = 8 / 3 * (9 / 32768) by norm_num]
  exact gapRatio_cesaro (threshold_limit upper)

/-- Fewer than the critical number of deletions eventually leave the
minimum side unchanged. Only the lower bound is used here. -/
theorem below {a : ℝ} (ha : 0 ≤ a) (small : a < critical) :
    ∀ᶠ k : ℕ in atTop, minimumSide (k ^ 2 - ⌊a * (k : ℝ) ^ (3 / 8 : ℝ)⌋₊) = k := by
  filter_upwards [eventually_lt_of_lt_liminf (small.trans_le grid_liminf) grid_bdd_below,
    eventually_gt_atTop 0] with k lt pk
  have pos : 0 < (k : ℝ) := by exact_mod_cast pk
  apply (minimumSide_iff pk).mpr
  have le := (lt_div_iff₀ (by positivity : 0 < (k : ℝ) ^ (3 / 8 : ℝ))).mp lt
  exact Nat.cast_le.mp ((Nat.floor_le (by positivity)).trans le.le)

/-- Above the critical coefficient strict compression eventually succeeds. -/
theorem above (upper : limsup gridRatio atTop ≤ critical) {a : ℝ} (large : critical < a) :
    ∀ᶠ k : ℕ in atTop, minimumSide (k ^ 2 - ⌊a * (k : ℝ) ^ (3 / 8 : ℝ)⌋₊) < k := by
  filter_upwards [(deficiency_limit upper).eventually (gt_mem_nhds large),
    eventually_gt_atTop 0] with k lt pk
  have pos : 0 < (k : ℝ) := by exact_mod_cast pk
  have enough := Nat.le_floor
    ((div_lt_iff₀ (by positivity : 0 < (k : ℝ) ^ (3 / 8 : ℝ))).mp lt).le
  unfold packingDeficiency at enough
  exact (minimumSide_mono (by omega)).trans_lt (minimumSide_strictPackingNumber pk)

theorem critical_between : 21 < critical ∧ critical < 22 := by
  rw [← pow_lt_pow_iff_left₀ (by norm_num : (0 : ℝ) ≤ 21) critical_pos.le
    (by decide : (8 : ℕ) ≠ 0),
    ← pow_lt_pow_iff_left₀ critical_pos.le (by norm_num : (0 : ℝ) ≤ 22)
      (by decide : (8 : ℕ) ≠ 0), critical_pow]
  norm_num

end SquarePacking.Deficiency.SharpLimit
