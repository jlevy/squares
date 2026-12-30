module

public import SquarePacking.WastedSpace.CompressionAngles.Four
public import SquarePacking.Deficiency.Coefficients.Limits
public import Mathlib.Analysis.Asymptotics.Defs

/-! # The order of grid deficiency and its normalized limit points

A packing below side k with n tiles gives D(k) ≤ k² − n. Applying this to the
four-orientation construction bounds both the deletion threshold cStar k
and the normalized sequence D(k)/k^(3/8). The latter bound supplies the
hypothesis of `Coefficients.limit_points`.
-/

@[expose] public section
noncomputable section

open Filter Asymptotics

namespace SquarePacking.Deficiency

/-- The four-orientation construction gives a numerical upper bound for D(k). -/
theorem packingDeficiency_three_eighths_upper {k : ℕ} (hk : 10000 ^ 8 ≤ k) :
    (packingDeficiency k : ℝ) ≤ 18000 * (k : ℝ) ^ (3 / 8 : ℝ) := by
  obtain ⟨_, _, P, hL, hLk, -, loss, -⟩ :=
    WastedSpace.CompressionAngles.four_witness (k := k) (by exact_mod_cast hk)
  have hn := P.card_le_strictPackingNumber hL hLk
  rw [Fintype.card_fin] at hn
  rw [packingDeficiency_real]
  exact (sub_le_sub_left (Nat.cast_le.mpr hn) _).trans loss

/-- The deletion threshold has order k^(3/8). -/
theorem cStar_three_eighths_theta :
    (fun k : ℕ => (cStar k : ℝ)) =Θ[atTop] (fun k => (k : ℝ) ^ (3 / 8 : ℝ)) := by
  constructor
  · apply IsBigO.of_bound 18000
    filter_upwards [eventually_ge_atTop (10000 ^ 8)] with k hk
    rw [Real.norm_of_nonneg (Nat.cast_nonneg _), Real.norm_of_nonneg (by positivity)]
    have upper := packingDeficiency_three_eighths_upper hk
    rw [packingDeficiency_eq_cStar_add_one (show 0 < k by omega), Nat.cast_add_one] at upper
    exact (le_add_of_nonneg_right zero_le_one).trans upper
  · obtain ⟨c, hc, lower⟩ := cStar_three_eighths
    refine isBigO_iff''.mpr ⟨c, hc, ?_⟩
    filter_upwards [lower] with k hk
    rw [Real.norm_of_nonneg (Nat.cast_nonneg _), Real.norm_of_nonneg (by positivity)]
    exact hk

namespace Coefficients

/-- Normalized deficiency is eventually bounded by the construction constant. -/
theorem normalized_eventually_le : ∀ᶠ k in atTop, normalized k ≤ 18000 := by
  filter_upwards [eventually_ge_atTop (10000 ^ 8)] with k hk
  have hk₀ : 0 < k := by omega
  exact (div_le_iff₀ (by positivity : 0 < (k : ℝ) ^ (3 / 8 : ℝ))).mpr
    (packingDeficiency_three_eighths_upper hk)

/-- The limit points of D(k)/k^(3/8) fill the interval between its liminf and limsup. -/
theorem normalized_deficiency_limit_points :
    {b | MapClusterPt b atTop normalized} =
      Set.Icc (liminf normalized atTop) (limsup normalized atTop) :=
  limit_points (isBoundedUnder_of_eventually_le normalized_eventually_le)

end Coefficients
end SquarePacking.Deficiency
