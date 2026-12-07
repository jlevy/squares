module

public import SquarePacking.Fourier.MixedDerivativeBounds
import Mathlib.Analysis.Calculus.ContDiff.Convolution
import Mathlib.Analysis.Calculus.LineDeriv.IntegrationByParts

/-! # Moving the divergence derivatives onto a spatial mollifier -/

@[expose] public section
noncomputable section

open MeasureTheory
open scoped ENNReal ContDiff

namespace SquarePacking.Fourier

local instance : Measure.IsAddHaarMeasure (volume : Measure Point) :=
  Measure.prod.instIsAddHaarMeasure (volume : Measure ℝ) (volume : Measure ℝ)

/-- Convolution of a complex field with a spatial test kernel. -/
def spatialConvolution (u k : Point → ℂ) : Point → ℂ :=
  convolution u k (ContinuousLinearMap.mul ℝ ℂ) volume

theorem continuous_directional (v : Point) {u : Point → ℂ} (cu : ContDiff ℝ 1 u) :
    Continuous (directional v u) := (cu.continuous_fderiv one_ne_zero).clm_apply continuous_const

theorem compact_directional (v : Point) {k : Point → ℂ} (sk : HasCompactSupport k) :
    HasCompactSupport (directional v k) :=
  (sk.fderiv ℝ).comp_left (g := fun A : Point →L[ℝ] ℂ => A v) (by simp)

theorem directional_convolve_kernel (v : Point) {u k : Point → ℂ}
    (cu : Continuous u) (ck : ContDiff ℝ 1 k) (sk : HasCompactSupport k) :
    directional v (spatialConvolution u k) = spatialConvolution u (directional v k) := by
  funext p
  unfold directional spatialConvolution
  rw [(sk.hasFDerivAt_convolution_right (ContinuousLinearMap.mul ℝ ℂ)
    cu.locallyIntegrable ck p).fderiv]
  exact convolution_precompR_apply _ cu.locallyIntegrable (sk.fderiv ℝ)
    (ck.continuous_fderiv one_ne_zero) p v

theorem transfer_convolution_derivative (v : Point) {u k : Point → ℂ}
    (cu : ContDiff ℝ 1 u) (ck : ContDiff ℝ 1 k) (sk : HasCompactSupport k) :
    spatialConvolution (directional v u) k = spatialConvolution u (directional v k) := by
  funext p
  let b (y : Point) := k (p - y)
  have cb : ContDiff ℝ 1 b := ck.comp (contDiff_const.sub contDiff_id)
  have sb : HasCompactSupport b := sk.comp_homeomorph (Homeomorph.subLeft p)
  have db (y : Point) : fderiv ℝ b y v = -directional v k (p - y) := by
    have hd := (ck.differentiable_one (p - y)).hasFDerivAt.comp y
      ((hasFDerivAt_const p y).sub (hasFDerivAt_id y))
    rw [show fderiv ℝ b y = _ from hd.fderiv]
    simp [directional]
  have ibp := integral_mul_fderiv_eq_neg_fderiv_mul_of_integrable
    (μ := volume) (f := u) (g := b) (v := v)
    (((continuous_directional v cu).mul cb.continuous).integrable_of_hasCompactSupport sb.mul_left)
    ((cu.continuous.mul (continuous_directional v cb)).integrable_of_hasCompactSupport
      (compact_directional v sb).mul_left)
    ((cu.continuous.mul cb.continuous).integrable_of_hasCompactSupport sb.mul_left)
    (fun y _ => cu.differentiable_one y) (fun y _ => cb.differentiable_one y)
  simp_rw [db, mul_neg, integral_neg, neg_inj] at ibp
  exact ibp.symm

/-- A smooth field with a divergence decomposition has the corresponding
convolved mixed derivative, with only first derivatives on the kernel. -/
theorem convolution_mixed_decomposition (x y : Point) {e L Dx Dy k : Point → ℂ}
    (ce : ContDiff ℝ 2 e) (cL : Continuous L) (cx : ContDiff ℝ 1 Dx) (cy : ContDiff ℝ 1 Dy)
    (ck : ContDiff ℝ 1 k) (sk : HasCompactSupport k)
    (hd : ∀ p, directional y (directional x e) p = L p + directional x Dx p + directional y Dy p) :
    directional y (directional x (spatialConvolution e k)) = fun p =>
      spatialConvolution L k p + spatialConvolution Dx (directional x k) p +
        spatialConvolution Dy (directional y k) p := by
  have c₁ := ce.of_le (by norm_num : (1 : WithTop ℕ∞) ≤ 2)
  have c₂ : ContDiff ℝ 1 (directional x e) :=
    (ce.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  rw [directional_convolve_kernel x c₁.continuous ck sk,
    ← transfer_convolution_derivative x c₁ ck sk,
    directional_convolve_kernel y c₂.continuous ck sk, ← transfer_convolution_derivative y c₂ ck sk,
    ← transfer_convolution_derivative x cx ck sk, ← transfer_convolution_derivative y cy ck sk,
    funext hd]
  funext p
  let b (z : Point) := k (p - z)
  have cb : Continuous b := ck.continuous.comp (continuous_const.sub continuous_id)
  have sb : HasCompactSupport b := sk.comp_homeomorph (Homeomorph.subLeft p)
  have ib {g : Point → ℂ} (cg : Continuous g) : Integrable (fun z => g z * b z) :=
    (cg.mul cb).integrable_of_hasCompactSupport sb.mul_left
  change (∫ z, (L z + directional x Dx z + directional y Dy z) * b z) = _
  simp_rw [add_mul]
  rw [integral_add (f := fun z => L z * b z + directional x Dx z * b z)
      ((ib cL).add (ib (continuous_directional x cx))) (ib (continuous_directional y cy)),
    integral_add (ib cL) (ib (continuous_directional x cx))]
  rfl

/-- The plane integral of the modulus of a spatial convolution is bounded
by the product of the two modulus integrals. -/
theorem spatialConvolution_mass_le {u k : Point → ℂ} (hu : Measurable u) (hk : Measurable k) :
    (∫⁻ p, ‖spatialConvolution u k p‖ₑ) ≤ (∫⁻ p, ‖u p‖ₑ) * ∫⁻ p, ‖k p‖ₑ := by
  calc
    _ ≤ ∫⁻ p, ∫⁻ z, ‖u z‖ₑ * ‖k (p - z)‖ₑ := by
      apply lintegral_mono fun p => ?_
      apply (eNorm_integral_le_lintegral_eNorm (fun z => u z * k (p - z))).trans_eq
      exact lintegral_congr fun z => by simp
    _ = _ := by
      rw [lintegral_lintegral_swap]
      · rw [← lintegral_mul_const _ hu.eNorm]
        apply lintegral_congr fun z => ?_
        rw [lintegral_const_mul _ (f := fun p => ‖k (p - z)‖ₑ)
          (hk.eNorm.comp (measurable_id.sub_const z))]
        exact congrArg (fun b => ‖u z‖ₑ * b)
          (lintegral_add_right_eq_self (fun p => ‖k p‖ₑ) (-z))
      · exact ((hu.eNorm.comp measurable_snd).mul (hk.eNorm.comp
          (measurable_fst.sub measurable_snd))).aemeasurable

/-- Integral form of the mixed derivative estimate, with the exact three
kernel norms. It applies even when the phase itself has infinite integral. -/
theorem convolution_mixed_mass_le (x y : Point) {e L Dx Dy k : Point → ℂ}
    (ce : ContDiff ℝ 2 e) (cL : Continuous L) (cx : ContDiff ℝ 1 Dx) (cy : ContDiff ℝ 1 Dy)
    (ck : ContDiff ℝ 1 k) (sk : HasCompactSupport k)
    (hd : ∀ p, directional y (directional x e) p = L p + directional x Dx p + directional y Dy p) :
    (∫⁻ p, ‖directional y (directional x (spatialConvolution e k)) p‖ₑ) ≤
      (∫⁻ p, ‖L p‖ₑ) * (∫⁻ p, ‖k p‖ₑ) +
      (∫⁻ p, ‖Dx p‖ₑ) * (∫⁻ p, ‖directional x k p‖ₑ) +
      (∫⁻ p, ‖Dy p‖ₑ) * (∫⁻ p, ‖directional y k p‖ₑ) := by
  rw [convolution_mixed_decomposition x y ce cL cx cy ck sk hd]
  have cm {u b : Point → ℂ} (hu : Continuous u) (hb : Continuous b)
      (sb : HasCompactSupport b) : Measurable (fun p => ‖spatialConvolution u b p‖ₑ) :=
    (sb.continuous_convolution_right (ContinuousLinearMap.mul ℝ ℂ)
      hu.locallyIntegrable hb).measurable.eNorm
  have mL := cm cL ck.continuous sk
  have mx := cm cx.continuous (continuous_directional x ck) (compact_directional x sk)
  apply (lintegral_mono fun p => (eNorm_add_le _ _).trans
    (add_le_add_left (eNorm_add_le (spatialConvolution L k p)
      (spatialConvolution Dx (directional x k) p)) _)).trans
  rw [lintegral_add_left (f := fun p => ‖spatialConvolution L k p‖ₑ +
    ‖spatialConvolution Dx (directional x k) p‖ₑ) (mL.add mx), lintegral_add_left mL]
  exact add_le_add (add_le_add (spatialConvolution_mass_le cL.measurable ck.continuous.measurable)
    (spatialConvolution_mass_le cx.continuous.measurable (continuous_directional x ck).measurable))
    (spatialConvolution_mass_le cy.continuous.measurable (continuous_directional y ck).measurable)

end SquarePacking.Fourier
