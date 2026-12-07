module

public import SquarePacking.Fourier.DetectorSmoothing

/-! # Combining the Fourier detector estimates to prove rigidity

The upper estimate uses a spatial probability kernel with the prescribed
radius. The proved lower estimate works for every such kernel and for
the two packing flows chosen with incoming sections in the exterior grid.
Their common detector integral supplies the endpoint argument.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

/-- The analytic upper bound of §6 for the actual smoothed packing detector. -/
def Packing.FourierDetectorUpperFor {ι κ : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (tile : κ → UnitSquare) (K C δ : ℝ) : Prop :=
  let E := P.waste
  ∀ (T R : ℝ) (M : ℕ) (Λ h : ℝ), 1 ≤ T → 1 ≤ R → 2 ≤ M → R / E ≤ δ →
    M * Λ ≤ δ → T / E ≤ Λ → 1 / E ^ 2 ≤ h → h ≤ 1 →
    let r := K * (R / E)
    ∀ (s : TransportDirection → ℝ)
      (F : (d : TransportDirection) → TransverseFlow (d.velocity tile r) (s d)),
      (∀ d : TransportDirection, d.ExteriorSection tile (s d)) →
      let Z := fun p => ((F .horizontal).scaledPackingPhase .horizontal tile r (E ^ 2) p,
        (F .vertical).scaledPackingPhase .vertical tile r (E ^ 2) p)
      ∃ κ : Measure Point, IsProbabilityMeasure κ ∧ (∀ᵐ e ∂κ, |e.1| ≤ h ∧ |e.2| ≤ h) ∧
        (∫⁻ q, Fourier.smoothedPhaseDetector κ M Z q ∂P.cutoffPhaseMeasure Λ) ≤
          ENNReal.ofReal (C * detectorUpperError E R M Λ h)

def Packing.FourierDetectorUpper {ι : Type*} [Fintype ι] {a b : ℕ}
    (P : Packing ι a b) (K C δ : ℝ) : Prop :=
  P.FourierDetectorUpperFor P.gridCompletion K C δ

/-- Use the same flows and smoothing kernel in the two inequalities. -/
theorem Packing.detectorEstimates_of_bounds {ι κ : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (tile : κ → UnitSquare) {B K η U δ : ℝ}
    (h₁ : 1 ≤ P.waste) (hB : 0 ≤ B) (hU : 0 ≤ U)
    (lower : ∀ T R : ℝ, 0 ≤ T → 0 < R → R / P.waste ≤ η → T / P.waste ≤ slopeCutoffAngle →
      P.SmoothedDetectorLower tile B K T R) (upper : P.FourierDetectorUpperFor tile K U δ) :
    P.DetectorEstimates (max B U) (min δ (min η slopeCutoffAngle)) := by
  let γ := min δ (min η slopeCutoffAngle)
  let E := P.waste
  have hE : 0 < E := zero_lt_one.trans_le h₁
  intro T R M Λ h hT hR hM hRγ hMγ hTΛ hres hh
  have hT' : 0 < T := zero_lt_one.trans_le hT
  have hR' : 0 < R := zero_lt_one.trans_le hR
  have hm : 0 < M := by omega
  have hΛ : 0 < Λ := (div_pos hT' hE).trans_le hTΛ
  have hh' : 0 < h := (one_div_pos.mpr (sq_pos_of_pos hE)).trans_le hres
  have hΛγ : Λ ≤ γ := (le_mul_of_one_le_left hΛ.le
    (show (1 : ℝ) ≤ M by exact_mod_cast (show 1 ≤ M by omega))).trans hMγ
  have hγδ : γ ≤ δ := min_le_left ..
  have hγη : γ ≤ η := (min_le_right ..).trans (min_le_left ..)
  have hcut : T / E ≤ slopeCutoffAngle :=
    hTΛ.trans (hΛγ.trans ((min_le_right ..).trans (min_le_right ..)))
  obtain ⟨s, F, hext, hl⟩ := lower T R hT'.le hR' (hRγ.trans hγη) hcut
  obtain ⟨κ, hκ, hsup, hu⟩ := upper T R M Λ h hT hR hM
    (hRγ.trans hγδ) (hMγ.trans hγδ) hTΛ hres hh s F hext
  let : IsProbabilityMeasure κ := hκ
  have hlow := hl M Λ h hm hΛ hTΛ hh'.le κ hsup
  let I := ∫⁻ q, Fourier.smoothedPhaseDetector κ M (fun p =>
    ((F .horizontal).scaledPackingPhase .horizontal tile (K * (R / E)) (E ^ 2) p,
     (F .vertical).scaledPackingPhase .vertical tile (K * (R / E)) (E ^ 2) p)) q
      ∂P.cutoffPhaseMeasure Λ
  have hi : I ≠ ⊤ := ne_top_of_le_ne_top ENNReal.ofReal_ne_top hu
  have heu : 0 ≤ detectorUpperError E R M Λ h := by unfold detectorUpperError; positivity
  have hel : 0 ≤ detectorLowerError E T R M h := by unfold detectorLowerError; positivity
  refine ⟨I.toReal, ?_, ?_⟩
  · have hreal := ENNReal.toReal_mono ENNReal.ofReal_ne_top hu
    rw [ENNReal.toReal_ofReal (mul_nonneg hU heu)] at hreal
    exact hreal.trans (mul_le_mul_of_nonneg_right (le_max_right ..) heu)
  · have hreal := ENNReal.toReal_mono (ENNReal.add_ne_top.mpr ⟨hi, ENNReal.ofReal_ne_top⟩) hlow
    rw [ENNReal.toReal_ofReal (div_nonneg (P.smallAngleEnergy_nonneg _) (sq_nonneg _)),
      ENNReal.toReal_add hi ENNReal.ofReal_ne_top,
      ENNReal.toReal_ofReal (mul_nonneg hB hel)] at hreal
    exact hreal.trans (add_le_add_right (mul_le_mul_of_nonneg_right (le_max_left ..) hel) _)

/-- For the cap multiplier from the packing-flow construction, the Fourier upper
estimate alone suffices for the sharp integer small-angle energy inequality. -/
theorem smallAngleRigidity_of_fourier_upper :
    ∃ K > (0 : ℝ), ∀ {U δ : ℝ}, 0 ≤ U → 0 < δ →
      (∀ {a b n : ℕ} (P : Packing (Fin n) a b), 1 ≤ P.waste → P.FourierDetectorUpper K U δ) →
      ∃ A > (0 : ℝ), SmallAngleRigidity A := by
  obtain ⟨B, K, η, hB, hK, hη, lower⟩ := exists_smoothed_detector_lower.{0}
  refine ⟨K, hK, ?_⟩
  intro U δ hU hδ upper
  let γ := min δ (min η slopeCutoffAngle)
  have hγ : 0 < γ := lt_min hδ (lt_min hη (by unfold slopeCutoffAngle; positivity))
  let C := max B U
  apply smallAngleRigidity_of_detector (C := C) (δ := γ) (hB.le.trans (le_max_left ..)) hγ
  intro a b n P h₁
  exact P.detectorEstimates_of_bounds P.gridCompletion h₁ hB.le hU
    (fun T R => lower (Fin n) P T R (zero_lt_one.trans_le h₁)) (upper P h₁)

end SquarePacking
