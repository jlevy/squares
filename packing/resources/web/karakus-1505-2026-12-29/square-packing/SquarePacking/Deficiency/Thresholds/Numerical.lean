module

public import SquarePacking.Deficiency.Thresholds.Gaps
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

/-! # Numerical consequences of the endpoint identities

The inputs to each sharper estimate are explicit. In particular the
middle-angle estimate is independent of the finite threshold arguments.
-/

@[expose] public section
noncomputable section

open Filter

namespace SquarePacking.Deficiency.Thresholds

/-- Any eventual upper coefficient on cStar bounds the lower endpoint for K.
Only the pointwise inequality between the tail and grid ratios is needed. -/
theorem liminf_of_grid_upper {b : ℝ} (h : limsup gridRatio atTop ≤ b) :
    b ^ (-(8 / 3) : ℝ) ≤ liminf normalized atTop := by
  have le := limsup_le_limsup (Eventually.of_forall tail_le_grid)
    tail_lower.isCoboundedUnder_le (isBoundedUnder_of_eventually_le grid_upper)
  rw [normalized_liminf]
  exact Real.rpow_le_rpow_of_nonpos tail_limsup_pos (le.trans h) (by norm_num)

/-- The reciprocal power used in both endpoint bounds for K. -/
theorem hosono_power : (64 / (18 : ℝ) ^ (3 / 8 : ℝ)) ^ (-(8 / 3) : ℝ) = 9 / 32768 := by
  have swap := power_swap 18 64
  push_cast at swap
  have power : (64 : ℝ) ^ (8 / 3 : ℝ) = 65536 := by
    rw [show (64 : ℝ) = 4 ^ 3 by norm_num,
      ← Real.rpow_natCast_mul (by norm_num : (0 : ℝ) ≤ 4)]
    norm_num
  rw [swap, power]
  norm_num

/-- Hosono's Theorem 2 supplies this hypothesis with an error of order k^(7/20). -/
theorem hosono_liminf (h : limsup gridRatio atTop ≤ 64 / (18 : ℝ) ^ (3 / 8 : ℝ)) :
    9 / 32768 ≤ liminf normalized atTop := hosono_power.ge.trans (liminf_of_grid_upper h)

theorem hosono_gaps
    (h : limsup gridRatio atTop ≤ 64 / (18 : ℝ) ^ (3 / 8 : ℝ))
    {a : ℝ} (ha : a < 3 / 4096) :
    ∃ᶠ d in atTop, a < gapRatio d := by
  have le := (hosono_liminf h).trans (liminf_le_limsup normalized_upper normalized_lower)
  exact large_gaps (by linarith)

/-- A lower bound given as an eighth root converts to a reciprocal cube root.
This form allows exact checks of outward rounding by cubing rationals. -/
theorem limsup_of_eighth_root {r : ℝ} (hr : 0 < r)
    (h : r ^ (1 / 8 : ℝ) ≤ liminf gridRatio atTop) :
    (limsup normalized atTop) ^ 3 ≤ 1 / r := by
  have le := Real.rpow_le_rpow_of_nonpos (Real.rpow_pos_of_pos hr _) h
    (by norm_num : -(8 / 3 : ℝ) ≤ 0)
  rw [normalized_limsup]
  apply (pow_le_pow_left₀ (Real.rpow_nonneg grid_liminf_pos.le _) le 3).trans
  rw [← Real.rpow_mul hr.le, ← Real.rpow_mul_natCast hr.le,
    show (1 / 8 : ℝ) * -(8 / 3) * ↑(3 : ℕ) = -1 by norm_num, Real.rpow_neg_one, one_div]

private theorem rounded_upper {r b : ℝ} (hr : 0 < r) (hb : 0 < b)
    (h : r ^ (1 / 8 : ℝ) ≤ liminf gridRatio atTop) (test : 1 / r < b ^ 3) :
    limsup normalized atTop < b := by
  by_contra! le
  exact test.not_ge ((pow_le_pow_left₀ hb.le le 3).trans (limsup_of_eighth_root hr h))

/-- Conditional on the lower coefficient from the separated directions manuscript. -/
theorem separated_upper
    (h : (54975581388800000 / 2644666443 : ℝ) ^ (1 / 8 : ℝ) ≤ liminf gridRatio atTop) :
    limsup normalized atTop < 0.003636920 :=
  rounded_upper (by norm_num) (by norm_num) h (by norm_num)

/-- Conditional on the proposed joint estimate in the middle-angle addendum. -/
theorem middle_upper
    (h : (439804651110400000 / 2644666443 : ℝ) ^ (1 / 8 : ℝ) ≤ liminf gridRatio atTop) :
    limsup normalized atTop < 0.001818460 :=
  rounded_upper (by norm_num) (by norm_num) h (by norm_num)

end SquarePacking.Deficiency.Thresholds
