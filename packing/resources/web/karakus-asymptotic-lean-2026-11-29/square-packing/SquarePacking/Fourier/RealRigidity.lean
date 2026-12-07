module

public import SquarePacking.Fourier.UpperBound
public import SquarePacking.Fourier.RealDetectorLower

/-! # Sharp angular rigidity in real rectangles -/

@[expose] public section
noncomputable section

namespace SquarePacking

/-- The real-rectangle extension of the sharp small-angle energy bound in §8. -/
theorem exists_realRectangleRigidity : ∃ A > (0 : ℝ), RealRectangleRigidity A := by
  obtain ⟨B, K, η, hB, hK, hη, lower⟩ := exists_real_smoothed_detector_lower.{0}
  obtain ⟨U, hU, δ, hδ, upper⟩ := exists_fourierDetectorUpper_of_completion K hK
  obtain ⟨N, hN, coarse⟩ := exists_realPacking_angularEnergy_bound.{0}
  obtain ⟨A, hA, short⟩ := exists_realRigidity_of_short_side.{0}
  let γ := min δ (min η slopeCutoffAngle)
  have hγ : 0 < γ := lt_min hδ (lt_min hη slopeCutoffAngle_pos)
  let C := max B U
  let V := max (N * max 2 (1 / γ)) (19 * C)
  refine ⟨max A V, hA.trans_le (le_max_left ..), ?_⟩
  intro a b n ha hb P hE
  have hpow : 0 ≤ P.waste ^ (5 / 3 : ℝ) := Real.rpow_nonneg (zero_le_one.trans hE) _
  by_cases hshort : min a b ≤ P.waste ^ (4 / 3 : ℝ)
  · exact (short (Fin n) P ha.le hb.le hE hshort).trans
      (mul_le_mul_of_nonneg_right (le_max_left ..) hpow)
  have side : 1 ≤ min a b := (Real.one_le_rpow hE (by norm_num : (0 : ℝ) ≤ 4 / 3)).trans
    (le_of_not_ge hshort)
  let Q := P.realCompletion ha.le hb.le
  have detector := P.detectorEstimates_of_bounds Q.tiles hE hB.le hU.le
    (fun T R => lower (Fin n) P ha.le hb.le T R (zero_lt_one.trans_le hE))
    (upper P Q (side.trans (min_le_left ..)) (side.trans (min_le_right ..)) hE)
  exact (P.smallAngleEnergy_le_of_detector (hB.le.trans (le_max_left ..)) hγ hE
    (coarse (Fin n) P ha.le hb.le) detector).trans
      (mul_le_mul_of_nonneg_right (le_max_right A V) hpow)

end SquarePacking
