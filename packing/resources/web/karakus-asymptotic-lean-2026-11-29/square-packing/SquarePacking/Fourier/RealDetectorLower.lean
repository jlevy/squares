module

public import SquarePacking.Transport.RealPrediction
public import SquarePacking.Fourier.DetectorSmoothing
import Mathlib.Analysis.Real.Pi.Bounds

/-! # The smoothed detector lower bound for arbitrary real rectangles -/

@[expose] public section
noncomputable section

namespace SquarePacking

universe u

/-- The flows, the exceptional set, and the error constants are uniform over
both real dimensions. Every supported probability kernel is admissible. -/
theorem exists_real_smoothed_detector_lower :
    ∃ C K δ : ℝ, 0 < C ∧ 0 < K ∧ 0 < δ ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℝ}
      (P : Packing ι a b), 0 ≤ a → 0 ≤ b → ∀ (T R : ℝ), 0 < P.waste → 0 ≤ T → 0 < R →
      R / P.waste ≤ δ → T / P.waste ≤ slopeCutoffAngle →
      P.SmoothedDetectorLower P.pinwheelCompletion C K T R := by
  obtain ⟨U, K, δ, hU, hK, hδ, predict⟩ := exists_pinwheel_simultaneous_prediction.{u}
  obtain ⟨A, hA, translation⟩ := exists_packing_phase_translation_of_completion.{u} K hK
  obtain ⟨N, hN, coarse⟩ := exists_realPacking_angularEnergy_bound.{u}
  refine ⟨5 * U + 8 * Real.pi * N + 4 * A, K, min δ (1 / (2 * K)), by positivity, hK,
    lt_min hδ (by positivity), ?_⟩
  intro ι _ a b P ha hb T R hE hT hR hδR hcut
  let Q := P.realCompletion ha hb
  have h := (le_div_iff₀ (show 0 < 2 * K by positivity)).mp (hδR.trans (min_le_right ..))
  have hs : 2 * (K * (R / P.waste)) ≤ 1 := by linarith
  apply P.smoothedDetectorLower_of_translation Q (by positivity) hA hK hE hT hR hs
  · exact P.unsmoothedDetectorLower_of_prediction Q hU hK hN hE hT hR
      (by linarith [Real.pi_gt_three]) hcut (coarse ι P ha hb)
      (predict ι P ha hb T R hE hT hR (hδR.trans (min_le_left ..)))
  · exact translation ι P Q T R hE hT hR hs

end SquarePacking
