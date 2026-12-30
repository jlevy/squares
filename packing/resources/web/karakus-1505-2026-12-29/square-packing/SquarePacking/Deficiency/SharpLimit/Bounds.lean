module

public import SquarePacking.Deficiency.WallSequence
public import SquarePacking.Deficiency.Thresholds.Numerical
import Mathlib.Topology.Algebra.Order.LiminfLimsup
import Mathlib.Tactic.NormNum

/-! # One-sided bounds for the grid deficiency and the deletion thresholds

The wall argument gives the lower endpoint for cStar and the upper
endpoint for K. The last theorem isolates the estimate on cStar
supplied by Hosono's construction.
-/

@[expose] public section
noncomputable section

open Filter Topology

namespace SquarePacking.Deficiency.SharpLimit

open Thresholds Wall

/-- The one deletion separating the two definitions disappears after scaling. -/
theorem grid_liminf : critical ≤ liminf gridRatio atTop := by
  have h := reciprocal_power (p := 3 / 8) (by norm_num)
  have comparison := liminf_add_le h.isBoundedUnder_ge h.isBoundedUnder_le grid_bdd_below
    grid_bdd.isCoboundedUnder_ge
  have eq : Coefficients.normalized =ᶠ[atTop]
      (fun k : ℕ => 1 / (k : ℝ) ^ (3 / 8 : ℝ)) + gridRatio := by
    filter_upwards [eventually_ge_atTop 1] with k hk
    rw [Coefficients.normalized, packingDeficiency_eq_cStar_add_one hk,
      Nat.cast_add_one, add_div, Pi.add_apply, gridRatio, add_comm]
  rw [← liminf_congr eq, h.limsup_eq, zero_add] at comparison
  exact WallSequence.critical_le_liminf.trans comparison

/-- The sharp upper endpoint bound for K needs only the Lean lower bound. -/
theorem threshold_limsup : limsup normalized atTop ≤ 9 / 32768 := by
  rw [normalized_limsup, ← hosono_power]
  exact Real.rpow_le_rpow_of_nonpos critical_pos grid_liminf (by norm_num)

theorem hosono_coefficient : 64 * (Real.sqrt 2 / 6) ^ (3 / 4 : ℝ) = critical := by
  have square : (Real.sqrt 2 / 6) ^ 2 = (18 : ℝ)⁻¹ := by
    rw [div_pow, Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 2)]
    norm_num
  rw [show (3 / 4 : ℝ) = ↑(2 : ℕ) * (3 / 8 : ℝ) by norm_num,
    Real.rpow_natCast_mul (by positivity), square, Real.inv_rpow (by norm_num : (0 : ℝ) ≤ 18),
    critical, div_eq_mul_inv (64 : ℝ)]

/-- Hosono, Theorem 2, in one-sided big-O form. Its relative error is
O(k^(-1/40)), so only the leading coefficient survives normalization. -/
theorem grid_limsup_of_hosono {C : ℝ}
    (upper : ∀ᶠ k : ℕ in atTop, (cStar k : ℝ) ≤
      64 * (Real.sqrt 2 / 6) ^ (3 / 4 : ℝ) * (k : ℝ) ^ (3 / 8 : ℝ) +
        C * (k : ℝ) ^ (7 / 20 : ℝ)) :
    limsup gridRatio atTop ≤ critical := by
  have err := (reciprocal_power (p := 1 / 40) (by norm_num)).const_mul C
  have lim := err.const_add critical
  rw [mul_zero, add_zero] at lim
  refine (limsup_le_limsup ?_ grid_bdd_below.isCoboundedUnder_le
    lim.isBoundedUnder_le).trans_eq lim.limsup_eq
  filter_upwards [upper, eventually_gt_atTop 0] with k bound pos
  have pk : 0 < (k : ℝ) := by exact_mod_cast pos
  rw [hosono_coefficient, show (7 / 20 : ℝ) = 3 / 8 - 1 / 40 by norm_num,
    Real.rpow_sub pk] at bound
  rw [gridRatio, div_le_iff₀ (by positivity)]
  exact bound.trans_eq (by ring)

end SquarePacking.Deficiency.SharpLimit
