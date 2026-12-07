module

public import SquarePacking.Fourier.PackingMoments
public import SquarePacking.Fourier.SmoothedMode

/-! # A common spatial mollifier for the detector and the derivative estimates -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal ContDiff

namespace SquarePacking.Fourier

/-- The detector translates by addition, while convolution uses subtraction. -/
def detectorMollifier (h : ℝ) : Measure Point :=
  (spatialMollifierMeasure h).map (fun e => -e)

theorem detectorMollifier_probability {h : ℝ} (hh : 0 < h) :
    IsProbabilityMeasure (detectorMollifier h) ∧
      ∀ᵐ e ∂detectorMollifier h, |e.1| ≤ h ∧ |e.2| ≤ h := by
  obtain ⟨hk, hsup⟩ := spatialMollifier_probability hh
  refine ⟨(Measure.isProbabilityMeasure_map_iff measurable_neg.aemeasurable).2 hk, ?_⟩
  apply (ae_map_iff measurable_neg.aemeasurable
    ((measurableSet_le (continuous_fst.abs.measurable) measurable_const).inter
      (measurableSet_le (continuous_snd.abs.measurable) measurable_const))).2
  change ∀ᵐ e ∂spatialMollifierMeasure h, |-e.1| ≤ h ∧ |-e.2| ≤ h
  simpa only [abs_neg] using hsup

/-- Convolution integrated in the kernel variable. -/
theorem spatialConvolution_kernel_variable (u k : Point → ℂ) (p : Point) :
    spatialConvolution u k p = ∫ z, k z * u (p - z) := by
  change (∫ z, u z * k (p - z)) = _
  rw [Measure.volume_eq_prod, ← integral_sub_left_eq_self (fun z => u z * k (p - z)) _ p]
  simp only [sub_sub_cancel, mul_comm]

theorem averagedInverseMode_mollifier (h : ℝ) {Z : Point → ℂ × ℂ} (mZ : Measurable Z)
    (m n : ℤ) :
    averagedInverseMode (detectorMollifier h) Z m n =
      spatialConvolution (fun p => ((Z p).1 ^ m * (Z p).2 ^ n)⁻¹)
        (fun p => (spatialMollifier h p : ℂ)) := by
  funext p
  have mF : Measurable (fun e : Point => ((Z (p + e)).1 ^ m * (Z (p + e)).2 ^ n)⁻¹) := by
    have mx : Measurable (fun e : Point => Z (p + e)) :=
      mZ.comp (measurable_const.add measurable_id)
    exact ((mx.fst.pow_const m).mul (mx.snd.pow_const n)).inv
  rw [averagedInverseMode, detectorMollifier, integral_map_of_stronglyMeasurable measurable_neg
    mF.stronglyMeasurable, spatialMollifierMeasure, integral_withDensity_eq_integral_toReal_smul
    (contDiff_spatialMollifier h).continuous.measurable.ennreal_ofReal
    (ae_of_all _ fun _ => ENNReal.ofReal_lt_top), spatialConvolution_kernel_variable]
  simp only [ENNReal.toReal_ofReal (spatialMollifier_nonneg h _), Complex.real_smul, sub_eq_add_neg]

theorem predictedMode_inverse {f : Point → ℝ} {s : TransportDirection → ℝ}
    (F : (d : TransportDirection) → TransverseFlow (d.sectionVelocity f) (s d)) (H : Point → ℝ)
    (m n : ℤ) (p : Point) :
    let A := (F .horizontal).predictedLift (TransportDirection.horizontal.sectionRate H) p.swap
    let B := (F .vertical).predictedLift (TransportDirection.vertical.sectionRate H) p
    (gridPhase A ^ m * gridPhase B ^ n)⁻¹ = predictedMode F H m n p := by
  intro A B
  rw [← mode_int_eq_zpow, ← mode_int_eq_zpow, mode, mode, ← gridPhase_add]
  change (Complex.exp _)⁻¹ = Complex.exp _
  rw [← Complex.exp_neg]
  congr 1
  push_cast
  dsimp only [A, B]
  ring

theorem norm_spatialConvolution_le_kernel {u k : Point → ℂ} (hu : ∀ p, ‖u p‖ ≤ 1)
    (p : Point) : ‖spatialConvolution u k p‖ₑ ≤ ∫⁻ z, ‖k z‖ₑ := by
  rw [spatialConvolution_kernel_variable]
  apply (eNorm_integral_le_lintegral_eNorm _).trans (lintegral_mono fun z => ?_)
  rw [← ofReal_norm, ← ofReal_norm, norm_mul]
  exact ENNReal.ofReal_le_ofReal (mul_le_of_le_one_right (norm_nonneg _) (hu _))

/-- First derivative sup bound after returning to physical coordinates.
It is uniform whenever the physical smoothing width is at least one. -/
theorem exists_mollified_physical_bounds :
    ∃ S : ℝ, 0 ≤ S ∧ ∀ {h L : ℝ}, 0 < h → 0 < L → 1 ≤ L * h →
      ∀ {u : Point → ℂ}, Continuous u → (∀ p, ‖u p‖ ≤ 1) →
      let Φ := spatialConvolution u (fun p => (spatialMollifier h p : ℂ))
      let ψ (z : Point) := Φ (L⁻¹ • z)
      ContDiff ℝ 2 ψ ∧ (∀ p, ‖ψ p‖ ≤ 1) ∧ ∀ p, ‖directional (1, 0) ψ p‖ ≤ S := by
  obtain ⟨S, hS, bounds⟩ := mollifier_norms
  refine ⟨S, hS, ?_⟩
  intro h L hh hL hwidth u cu hu Φ ψ
  let k (p : Point) := (spatialMollifier h p : ℂ)
  have ck : ContDiff ℝ ∞ k := Complex.ofRealCLM.contDiff.comp (contDiff_spatialMollifier h)
  have sk : HasCompactSupport k := (compact_spatialMollifier hh).comp_left
    (g := Complex.ofReal) (by simp)
  have cΦ : ContDiff ℝ 2 Φ := sk.contDiff_convolution_right (ContinuousLinearMap.mul ℝ ℂ)
    cu.locallyIntegrable (ck.of_le (by simp))
  have cψ : ContDiff ℝ 2 ψ := cΦ.comp (contDiff_id.const_smul L⁻¹)
  obtain ⟨h0, hx, _⟩ := bounds hh
  refine ⟨cψ, fun p => ?_, fun p => ?_⟩
  · have hz := (norm_spatialConvolution_le_kernel (k := k) hu (L⁻¹ • p)).trans h0
    simpa only [← ofReal_norm, ENNReal.ofReal_le_one] using hz
  · have hdx : directional (1, 0) ψ p = L⁻¹ • directional (1, 0) Φ (L⁻¹ • p) := by
      have hd := ((cΦ.differentiable (by norm_num) (L⁻¹ • p)).hasFDerivAt.comp p
        ((hasFDerivAt_id p).const_smul L⁻¹)).fderiv
      simpa only [ψ, Function.comp_def, directional, ContinuousLinearMap.comp_apply,
        smul_apply, ContinuousLinearMap.id_apply, map_smul] using
        congrArg (fun A : Point →L[ℝ] ℂ => A (1, 0)) hd
    rw [hdx, norm_smul, Real.norm_of_nonneg (inv_nonneg.mpr hL.le)]
    have hd : directional (1, 0) Φ = spatialConvolution u (directional (1, 0) k) :=
      directional_convolve_kernel _ cu (ck.of_le (by simp)) sk
    rw [hd]
    have hz := (norm_spatialConvolution_le_kernel (k := directional (1, 0) k) hu (L⁻¹ • p)).trans hx
    rw [← ofReal_norm, ENNReal.ofReal_le_ofReal_iff (div_nonneg hS hh.le)] at hz
    apply (mul_le_mul_of_nonneg_left hz (inv_nonneg.mpr hL.le)).trans
    rw [show L⁻¹ * (S / h) = S / (L * h) by ring, div_le_iff₀ (mul_pos hL hh)]
    exact le_mul_of_one_le_right hS hwidth

end SquarePacking.Fourier
