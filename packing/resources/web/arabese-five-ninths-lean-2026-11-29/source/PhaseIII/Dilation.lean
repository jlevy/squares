module

public import PhaseIII.Smoothing
public import Mathlib.MeasureTheory.Measure.Haar.NormedSpace
public import Mathlib.LinearAlgebra.Complex.FiniteDimensional

@[expose] public section

open Complex MeasureTheory

namespace PackingPhaseIII

noncomputable def dilate (η : ℝ) (K : ℂ → ℂ) (z : ℂ) := (η^2)⁻¹ • K (η⁻¹ • z)

/-- Normalized two-dimensional rescaling cancels the area Jacobian. -/
theorem dilate_L1 {η : ℝ} (hη : 0 < η) (K : ℂ → ℂ) :
    (∫ z, ‖dilate η K z‖) = ∫ z, ‖K z‖ := by
  simp only [dilate, norm_smul,Real.norm_eq_abs, abs_of_nonneg (inv_nonneg.mpr (sq_nonneg η)),
    integral_const_mul]
  rw [Measure.integral_comp_smul (volume : Measure ℂ) (fun z => ‖K z‖) η⁻¹,
    Complex.finrank_real_complex,smul_eq_mul]
  rw [inv_pow, inv_inv, abs_of_nonneg (sq_nonneg _)]
  field_simp

/-- The order-two error for the actual kernel at resolution η. -/
noncomputable def kernelRemainder (η : ℝ) (K : ℂ → ℂ) (A : ℂ → ℂ →L[ℝ] ℂ)
    (z h : ℂ) := dilate η K (z+h) - dilate η K z -
      (η^2)⁻¹ • (A (η⁻¹ • z) (η⁻¹ • h))

theorem kernel_remainder_L1 {η : ℝ} (hη : 0 < η) (K : ℂ → ℂ) (A : ℂ → ℂ →L[ℝ] ℂ)
    (B : ℂ → ℂ →L[ℝ] (ℂ →L[ℝ] ℂ))
    (hk : ∀ z, HasFDerivAt K (A z) z) (ha : ∀ z, HasFDerivAt A (B z) z)
    (cb : Continuous B) (ib : Integrable (fun z => ‖B z‖)) (h : ℂ) :
    (∫ z, ‖kernelRemainder η K A z h‖) ≤
      (‖h‖/η)^2 * ∫ z, ‖B z‖ := by
  let u := η⁻¹ • h
  let R := fun x : ℂ => K (x+u)-K x-A x u
  have eq (z : ℂ) : kernelRemainder η K A z h = dilate η R z := by
    simp only [kernelRemainder,dilate,R,u,smul_add,smul_sub]
  simp_rw [eq]
  rw [dilate_L1 hη R]
  have hnorm : ‖u‖ = ‖h‖/η := by
    simp only [u,norm_smul,Real.norm_eq_abs,abs_of_nonneg (inv_nonneg.mpr hη.le),div_eq_inv_mul]
  exact (translated_second K A B hk ha cb ib u).trans_eq (by rw [hnorm])

end PackingPhaseIII
