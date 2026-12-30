module

public import SquarePacking.Deficiency.Coefficients.Join
public import Mathlib.Topology.Order.LiminfLimsup
import Mathlib.Analysis.SpecialFunctions.Pow.Asymptotics
import Mathlib.Tactic.Linarith

/-! # Limit points of normalized square deficiency -/

@[expose] public section
noncomputable section

open Set

namespace SquarePacking.Deficiency.Coefficients

open Filter Topology

/-- The value at zero is immaterial. -/
def normalized (k : ℕ) : ℝ := packingDeficiency k / (k : ℝ) ^ (3 / 8 : ℝ)

private theorem small_steps {ε : ℝ} (hε : 0 < ε) :
    ∀ᶠ k in atTop, normalized (k + 1) < normalized k + ε := by
  have growth : Tendsto (fun k : ℕ => (k : ℝ) ^ (3 / 8 : ℝ)) atTop atTop :=
    (tendsto_rpow_atTop (by norm_num)).comp tendsto_natCast_atTop_atTop
  have vanishes : Tendsto (fun k : ℕ => 2 / (k : ℝ) ^ (3 / 8 : ℝ)) atTop (𝓝 0) :=
    tendsto_const_nhds.div_atTop growth
  filter_upwards [eventually_ge_atTop 1, vanishes.eventually (gt_mem_nhds hε)] with k hk he
  have pos : 0 < (k : ℝ) ^ (3 / 8 : ℝ) :=
    Real.rpow_pos_of_pos (by exact_mod_cast (show 0 < k by omega)) _
  have mon : (k : ℝ) ^ (3 / 8 : ℝ) ≤ ((k + 1 : ℕ) : ℝ) ^ (3 / 8 : ℝ) :=
    Real.rpow_le_rpow (Nat.cast_nonneg _) (Nat.cast_le.mpr (by omega)) (by norm_num)
  have step : packingDeficiency (k + 1) ≤ packingDeficiency k + 2 := by
    have : packingDeficiency 1 ≤ 1 := by unfold packingDeficiency; omega
    have := join hk (show 1 ≤ 1 from le_rfl)
    omega
  unfold normalized
  calc
    _ ≤ ((packingDeficiency k : ℝ) + 2) / (k : ℝ) ^ (3 / 8 : ℝ) :=
      div_le_div₀ (by positivity) (by exact_mod_cast step) pos mon
    _ < _ := by rw [add_div]; exact add_lt_add_right he _

/-- Every interior value is approached at first upward crossings.
Only eventual boundedness above is needed from the construction. -/
theorem limit_points (upper : IsBoundedUnder (· ≤ ·) atTop normalized) :
    {b | MapClusterPt b atTop normalized} =
      Icc (liminf normalized atTop) (limsup normalized atTop) := by
  have lower : IsBoundedUnder (· ≥ ·) atTop normalized :=
    isBoundedUnder_of_eventually_ge (a := (0 : ℝ))
      (Eventually.of_forall fun k => by unfold normalized; positivity)
  ext b
  change MapClusterPt b atTop normalized ↔ _ ∧ _
  refine ⟨fun h => ⟨h.liminf_le lower, h.le_limsup upper⟩, ?_⟩
  rintro ⟨hl, hu⟩
  rcases hl.eq_or_lt with rfl | hl
  · exact MapClusterPt.liminf upper.isCoboundedUnder_ge lower
  rcases hu.eq_or_lt with rfl | hu
  · exact MapClusterPt.limsup lower.isCoboundedUnder_le upper
  have lo := frequently_lt_of_liminf_lt upper.isCoboundedUnder_ge hl
  have hi := frequently_lt_of_lt_limsup lower.isCoboundedUnder_le hu
  rw [Metric.nhds_basis_ball.mapClusterPt_iff_frequently]
  intro ε hε
  rw [frequently_atTop]
  intro N
  obtain ⟨K, hK⟩ := eventually_atTop.1 (small_steps hε)
  obtain ⟨i, hiK, low⟩ := frequently_atTop.1 lo (max K N)
  have exists_above : ∃ j : ℕ, i ≤ j ∧ b < normalized j := frequently_atTop.1 hi i
  have spec := Nat.find_spec exists_above
  have hlt : i < Nat.find exists_above :=
    lt_of_le_of_ne spec.1 fun eq => by rw [← eq] at spec; exact (low.asymm spec.2)
  let j := Nat.find exists_above - 1
  have prev : normalized j ≤ b := le_of_not_gt fun h =>
    Nat.find_min exists_above (m := j) (by unfold j; omega) ⟨by unfold j; omega, h⟩
  have next := hK j (by unfold j; omega)
  rw [show j + 1 = Nat.find exists_above by unfold j; omega] at next
  refine ⟨Nat.find exists_above, by omega, ?_⟩
  rw [Metric.mem_ball, Real.dist_eq, abs_of_pos (sub_pos.mpr spec.2)]
  linarith

end SquarePacking.Deficiency.Coefficients
