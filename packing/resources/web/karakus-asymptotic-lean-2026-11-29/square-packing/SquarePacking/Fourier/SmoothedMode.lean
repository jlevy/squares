module

public import SquarePacking.Fourier.MixedConvolution

/-! # The mixed derivative of an individual smoothed Fourier mode -/

@[expose] public section
noncomputable section

open MeasureTheory
open scoped ENNReal ContDiff

namespace SquarePacking.Fourier

/-- The Fourier coefficient field before spatial smoothing. The horizontal
lift is evaluated in swapped coordinates because time is the second
coordinate in each flow. -/
def predictedMode {f : Point → ℝ} {s : TransportDirection → ℝ}
    (F : (d : TransportDirection) → TransverseFlow (d.sectionVelocity f) (s d))
    (H : Point → ℝ) (m n : ℝ) (p : Point) : ℂ :=
  let A := (F .horizontal).predictedLift (TransportDirection.horizontal.sectionRate H) p.swap
  let B := (F .vertical).predictedLift (TransportDirection.vertical.sectionRate H) p
  Complex.exp ((-(2 * Real.pi : ℝ) : ℂ) * Complex.I * ((m : ℂ) * A + (n : ℂ) * B))

private theorem coe_directional {u : Point → ℝ} (hu : Differentiable ℝ u) (v p : Point) :
    directional v (fun q => (u q : ℂ)) p = (fderiv ℝ u p v : ℂ) :=
  congrArg (fun A : Point →L[ℝ] ℂ => A v)
    ((Complex.ofRealCLM.hasFDerivAt.comp p (hu p).hasFDerivAt).fderiv)

private theorem mode_mixed_bound {C E R K h : ℝ} {G f H : Point → ℝ}
    (bounds : RescaledFieldBounds C E R G f H) (hC : 0 ≤ C) (hE : 0 < E) (hR : 0 ≤ R)
    (hsmall : 2 * R / E ≤ 1 / 2) (cG : Continuous G) (kG : HasCompactSupport G)
    (cf : ContDiff ℝ ∞ f) (kf : HasCompactSupport f) (cH : ContDiff ℝ ∞ H)
    (kH : HasCompactSupport H) (s : TransportDirection → ℝ)
    (F : (d : TransportDirection) → TransverseFlow (d.sectionVelocity f) (s d))
    (m n : ℝ) {k : Point → ℂ} (ck : ContDiff ℝ 1 k) (sk : HasCompactSupport k)
    (hK : 0 ≤ K) (hh : 0 < h) (hk : (∫⁻ p, ‖k p‖ₑ) ≤ 1)
    (hkx : (∫⁻ p, ‖directional (1, 0) k p‖ₑ) ≤ ENNReal.ofReal (K / h))
    (hky : (∫⁻ p, ‖directional (0, 1) k p‖ₑ) ≤ ENNReal.ofReal (K / h)) :
    (∫⁻ p, ‖directional (0, 1) (directional (1, 0)
      (spatialConvolution (predictedMode F H m n) k)) p‖ₑ) ≤ ENNReal.ofReal
      (2 * Real.pi * (|m| + |n|) * C * R + (2 * Real.pi) ^ 2 * R ^ 2 *
        ((8 * C + 2 * C ^ 2) * |m| * |n| + 4 * C ^ 2 * (|m| ^ 2 + |n| ^ 2)) +
        2 * Real.pi * (|m| + |n|) * C ^ 2 * R / E * (K / h)) := by
  let u (d : TransportDirection) := (F d).predictedLift (d.sectionRate H)
  let A (p : Point) := (u .horizontal p.swap : ℂ)
  let B (p : Point) := (u .vertical p : ℂ)
  let r (p : Point) := -H p / 2
  let U := TransportDirection.horizontal.transverseLift (F .horizontal) H
  let V := TransportDirection.vertical.transverseLift (F .vertical) H
  let c := ((-(2 * Real.pi : ℝ) : ℂ) * Complex.I)
  let e := predictedMode F H m n
  let L (p : Point) := mixedPhaseRemainder c m n (e p) (r p) (f p) (U p) (V p)
    (fderiv ℝ r p (1, 0)) (fderiv ℝ r p (0, 1))
  let Dx (p : Point) := c * n * ((f p : ℂ) * V p * e p)
  let Dy (p : Point) := (-c * m) * ((f p : ℂ) * U p * e p)
  have cv (d : TransportDirection) : ContDiff ℝ ∞ (d.sectionVelocity f) := by
    cases d with
    | vertical => exact cf.neg
    | horizontal => exact cf.comp (ContinuousLinearEquiv.prodComm ℝ ℝ ℝ).contDiff
  have cg (d : TransportDirection) : ContDiff ℝ ∞ (d.sectionRate H) :=
    (cH.comp d.physical.toContinuousLinearEquiv.contDiff).neg.div_const 2
  have cu (d : TransportDirection) : ContDiff ℝ ∞ (u d) :=
    (F d).contDiff_predictedLift (cv d) (cg d)
  have ca : ContDiff ℝ ∞ A :=
    Complex.ofRealCLM.contDiff.comp
      ((cu .horizontal).comp (ContinuousLinearEquiv.prodComm ℝ ℝ ℝ).contDiff)
  have cb : ContDiff ℝ ∞ B := Complex.ofRealCLM.contDiff.comp (cu .vertical)
  have cr : ContDiff ℝ ∞ r := cH.neg.div_const 2
  have ce : ContDiff ℝ ∞ e := ((contDiff_const.mul ((contDiff_const.mul ca).add
    (contDiff_const.mul cb)))).cexp
  have e_eq : e = fun p => Complex.exp (c * ((m : ℂ) * A p + (n : ℂ) * B p)) := rfl
  have unit (p : Point) : ‖e p‖ ≤ 1 := by
    simp [e, predictedMode, Complex.norm_exp, Complex.mul_re, Complex.mul_im]
  have nc : ‖c‖ = 2 * Real.pi := by simp [c, Real.norm_eq_abs, abs_of_pos Real.pi_pos]
  have da (w p : Point) : directional w A p = (fderiv ℝ (u .horizontal) p.swap w.swap : ℂ) := by
    have hd := ((cu .horizontal).differentiable (by simp) p.swap).hasFDerivAt.comp p
      (ContinuousLinearEquiv.prodComm ℝ ℝ ℝ).toContinuousLinearMap.hasFDerivAt
    exact congrArg (fun l : Point →L[ℝ] ℂ => l w) (Complex.ofRealCLM.hasFDerivAt.comp p hd).fderiv
  have db (w p : Point) : directional w B p = (fderiv ℝ (u .vertical) p w : ℂ) :=
    coe_directional ((cu .vertical).differentiable (by simp)) w p
  have aY (p : Point) : directional (0, 1) A p = (U p : ℂ) := da _ _
  have bX (p : Point) : directional (1, 0) B p = (V p : ℂ) := db _ _
  have hdir (d : TransportDirection) (p : Point) := ((F d).predictedLift_partials
    ((cv d).of_le (by simp)) ((cg d).of_le (by simp)) p).2
  have atp (p : Point) : directional (1, 0) A p = (r p : ℂ) - f p * directional (0, 1) A p := by
    rw [da, aY, ← Complex.ofReal_mul, ← Complex.ofReal_sub]
    apply congrArg Complex.ofReal
    apply eq_sub_of_add_eq
    simpa [u, U, r, TransportDirection.sectionVelocity, TransportDirection.transverseLift,
      TransportDirection.sectionRate, TransportDirection.physical] using hdir .horizontal p.swap
  have btp (p : Point) : directional (0, 1) B p = (r p : ℂ) + f p * directional (1, 0) B p := by
    rw [db, bX, ← Complex.ofReal_mul, ← Complex.ofReal_add]
    apply congrArg Complex.ofReal
    have h' : fderiv ℝ (u .vertical) p (0, 1) + (-f p) * V p = r p := hdir .vertical p
    linarith
  have hd (p : Point) : directional (0, 1) (directional (1, 0) e) p =
      L p + directional (1, 0) Dx p + directional (0, 1) Dy p := by
    have eqn := mixed_phase_decomposition (1, 0) (0, 1) c m n (r := fun p => (r p : ℂ))
      (f := fun p => (f p : ℂ))
      (ca.of_le (by simp)) (cb.of_le (by simp))
      ((Complex.ofRealCLM.contDiff.comp cr).differentiable (by simp))
      ((Complex.ofRealCLM.contDiff.comp cf).differentiable (by simp)) atp btp p
    dsimp only at eqn
    simp only [aY, bX, coe_directional (cr.differentiable (by simp))] at eqn
    simpa only [L, Dx, Dy, e_eq] using eqn
  have cU : ContDiff ℝ 1 (fun p => (U p : ℂ)) := by
    rw [← funext aY]
    exact (ca.fderiv_right (m := 1) (by simp)).clm_apply contDiff_const
  have cV : ContDiff ℝ 1 (fun p => (V p : ℂ)) := by
    rw [← funext bX]
    exact (cb.fderiv_right (m := 1) (by simp)).clm_apply contDiff_const
  have cfr := Complex.ofRealCLM.contDiff.comp cf
  have crr := Complex.ofRealCLM.contDiff.comp cr
  have cdr (v : Point) : Continuous (fun p => (fderiv ℝ r p v : ℂ)) :=
    Complex.continuous_ofReal.comp ((cr.continuous_fderiv (by simp)).clm_apply continuous_const)
  have cL : Continuous L := by
    have he' := ce.continuous
    have hr' := cr.continuous
    have hf' := cf.continuous
    have hu' := TransportDirection.horizontal.continuous_transverseLift (F .horizontal)
      (cf.of_le (by simp)) (cH.of_le (by simp))
    have hv' := TransportDirection.vertical.continuous_transverseLift (F .vertical)
      (cf.of_le (by simp)) (cH.of_le (by simp))
    change Continuous U at hu'
    change Continuous V at hv'
    dsimp only [L, mixedPhaseRemainder]
    fun_prop (disch := assumption)
  have cx : ContDiff ℝ 1 Dx := contDiff_const.mul
    (((cfr.of_le (by simp)).mul cV).mul (ce.of_le (by simp)))
  have cy : ContDiff ℝ 1 Dy := contDiff_const.mul
    (((cfr.of_le (by simp)).mul cU).mul (ce.of_le (by simp)))
  obtain ⟨hL, hD⟩ := mixed_phase_coefficient_bounds bounds hC hE hR hsmall cG kG
    (cf.of_le (by simp)) kf (cH.of_le (by simp)) kH s F c m n ce.continuous.measurable unit
  apply (convolution_mixed_mass_le (1, 0) (0, 1) (ce.of_le (by simp)) cL cx cy ck sk hd).trans
  calc
    _ ≤ (∫⁻ p, ‖L p‖ₑ) * 1 + (∫⁻ p, ‖Dx p‖ₑ) * ENNReal.ofReal (K / h) +
          (∫⁻ p, ‖Dy p‖ₑ) * ENNReal.ofReal (K / h) := by gcongr
    _ = (∫⁻ p, ‖L p‖ₑ) + ((∫⁻ p, ‖Dx p‖ₑ) + (∫⁻ p, ‖Dy p‖ₑ)) * ENNReal.ofReal (K / h) := by
      rw [mul_one, add_mul, add_assoc]
    _ ≤ _ := (add_le_add hL (mul_le_mul_left hD _)).trans_eq (by
      simp only [nc, Complex.norm_real, Real.norm_eq_abs]
      rw [← ENNReal.ofReal_mul (by positivity),
        ← ENNReal.ofReal_add (by positivity) (by positivity)])

/-- The fixed smooth unit-mass bump dilated to the disk of radius `h`. -/
def spatialMollifier (h : ℝ) : Point → ℝ :=
  rescaleField ((3 / h) ^ 2) (3 / h) orientationKernel

theorem contDiff_spatialMollifier (h : ℝ) : ContDiff ℝ ∞ (spatialMollifier h) :=
  contDiff_const.mul (contDiff_orientationKernel.comp (contDiff_id.const_smul _))

theorem compact_spatialMollifier {h : ℝ} (hh : 0 < h) : HasCompactSupport (spatialMollifier h) :=
  hasCompactSupport_rescaleField _ (div_pos (by norm_num) hh) hasCompactSupport_orientationKernel

theorem spatialMollifier_nonneg (h : ℝ) (p : Point) : 0 ≤ spatialMollifier h p :=
  mul_nonneg (sq_nonneg _) (orientationKernel_nonneg _)

theorem integral_spatialMollifier {h : ℝ} (hh : 0 < h) : ∫ p, spatialMollifier h p = 1 := by
  rw [spatialMollifier, integral_rescaleField _ (div_pos (by norm_num) hh),
    integral_orientationKernel, div_self (by positivity), mul_one]

/-- The probability measure used for spatial smoothing of the detector. -/
def spatialMollifierMeasure (h : ℝ) : Measure Point :=
  volume.withDensity fun p => ENNReal.ofReal (spatialMollifier h p)

theorem spatialMollifier_probability {h : ℝ} (hh : 0 < h) :
    IsProbabilityMeasure (spatialMollifierMeasure h) ∧
    ∀ᵐ p ∂spatialMollifierMeasure h, |p.1| ≤ h ∧ |p.2| ≤ h := by
  have cm := (contDiff_spatialMollifier h).continuous
  constructor
  · constructor
    rw [spatialMollifierMeasure, withDensity_apply _ MeasurableSet.univ, setLIntegral_univ,
      ← ofReal_integral_eq_lintegral_ofReal (cm.integrable_of_hasCompactSupport
        (compact_spatialMollifier hh)) (ae_of_all _ (spatialMollifier_nonneg h)),
      integral_spatialMollifier hh, ENNReal.ofReal_one]
  · apply (ae_withDensity_iff cm.measurable.ennreal_ofReal).mpr
    apply ae_of_all
    intro p hp
    have hne : orientationKernel ((3 / h) • p) ≠ 0 := by
      intro hzero
      apply hp
      simp [spatialMollifier, rescaleField, hzero]
    have hball : Complex.measurableEquivRealProd.symm ((3 / h) • p) ∈
        Metric.ball (0 : ℂ) orientationBump.rOut := by
      rw [← orientationBump.support_normed_eq (μ := volume)]
      exact hne
    have hb : ‖Complex.equivRealProdCLM.symm ((3 / h) • p)‖ < 3 := by
      simpa only [Metric.mem_ball, dist_zero_right, orientationBump,
        Complex.measurableEquivRealProd, Homeomorph.toMeasurableEquiv_symm_coe,
        ContinuousLinearEquiv.coe_symm_toHomeomorph] using hball
    rw [map_smul, norm_smul, Real.norm_of_nonneg (by positivity), div_mul_eq_mul_div,
      div_lt_iff₀ hh] at hb
    have hl : ‖Complex.equivRealProdCLM.symm p‖ ≤ h := by linarith
    exact ⟨(Complex.abs_re_le_norm _).trans hl, (Complex.abs_im_le_norm _).trans hl⟩

theorem mollifier_norms : ∃ K : ℝ, 0 ≤ K ∧ ∀ {h : ℝ}, 0 < h →
    let k := fun p => (spatialMollifier h p : ℂ)
    (∫⁻ p, ‖k p‖ₑ) ≤ 1 ∧
      (∫⁻ p, ‖directional (1, 0) k p‖ₑ) ≤ ENNReal.ofReal (K / h) ∧
      (∫⁻ p, ‖directional (0, 1) k p‖ₑ) ≤ ENNReal.ofReal (K / h) := by
  let J := ∫ p, ‖physicalGradient orientationKernel p‖
  have hJ : 0 ≤ J := integral_nonneg fun _ => norm_nonneg _
  refine ⟨3 * J, by positivity, ?_⟩
  intro h hh k
  let w := spatialMollifier h
  have cw : ContDiff ℝ 1 w := (contDiff_spatialMollifier h).of_le (by simp)
  have sw : HasCompactSupport w := compact_spatialMollifier hh
  have ig : (∫ p, ‖physicalGradient w p‖) = 3 * J / h := by
    rw [show w = rescaleField ((3 / h) ^ 2) (3 / h) orientationKernel from rfl,
      integral_gradient_rescaleField (sq_nonneg _) (div_pos (by norm_num) hh)
        (contDiff_orientationKernel.differentiable (by simp))]
    dsimp only [J]
    field_simp
  have hd (v : Point) (hv : ∀ p, |fderiv ℝ w p v| ≤ ‖physicalGradient w p‖) :
      (∫⁻ p, ‖directional v k p‖ₑ) ≤ ENNReal.ofReal (3 * J / h) := by
    refine (lintegral_mono (g := fun p => ENNReal.ofReal ‖physicalGradient w p‖)
      fun p => ?_).trans ?_
    · rw [show directional v k p = _ from coe_directional cw.differentiable_one v p,
        ← ofReal_norm, Complex.norm_real, Real.norm_eq_abs]
      exact ENNReal.ofReal_le_ofReal (hv p)
    · rw [← ofReal_integral_eq_lintegral_ofReal (integrable_gradient cw sw)
        (ae_of_all _ fun _ => norm_nonneg _), ig]
  refine ⟨?_, hd _ (fun p => Complex.abs_re_le_norm (physicalGradient w p)),
    hd _ (fun p => Complex.abs_im_le_norm (physicalGradient w p))⟩
  simp only [k, ← ofReal_norm, Complex.norm_real, Real.norm_eq_abs,
    abs_of_nonneg (spatialMollifier_nonneg h _)]
  rw [← ofReal_integral_eq_lintegral_ofReal (cw.continuous.integrable_of_hasCompactSupport sw)
    (ae_of_all _ (spatialMollifier_nonneg h)), integral_spatialMollifier hh, ENNReal.ofReal_one]

/-- The mixed mode estimate of §5. After division by `|m n|`, its three
terms are `R`, `M R²`, and `R / (E h)`. The kernel is the explicit positive
unit-mass spatial mollifier above. -/
theorem exists_smoothed_mixed_mode_bound {C : ℝ} (hC : 0 ≤ C) :
    ∃ B : ℝ, 0 < B ∧ ∀ {E R h : ℝ} {G f H : Point → ℝ},
      RescaledFieldBounds C E R G f H → 0 < E → 0 ≤ R → 0 < h → 2 * R / E ≤ 1 / 2 →
      Continuous G → HasCompactSupport G → ContDiff ℝ ∞ f → HasCompactSupport f →
      ContDiff ℝ ∞ H → HasCompactSupport H → ∀ (s : TransportDirection → ℝ)
      (F : (d : TransportDirection) → TransverseFlow (d.sectionVelocity f) (s d))
      (m n M : ℝ), 1 ≤ |m| → 1 ≤ |n| → |m| ≤ M → |n| ≤ M →
      let Ψ := spatialConvolution (predictedMode F H m n) (fun p => (spatialMollifier h p : ℂ))
      (∫⁻ p, ‖directional (0, 1) (directional (1, 0) Ψ) p‖ₑ) ≤
        ENNReal.ofReal (|m| * |n| * (B * (R + M * R ^ 2 + R / (E * h)))) := by
  obtain ⟨K, hK, kernel⟩ := mollifier_norms
  let γ := 2 * Real.pi
  let b₁ := 2 * γ * C
  let b₂ := γ ^ 2 * (8 * C + 10 * C ^ 2)
  let b₃ := 2 * γ * C ^ 2 * K
  let B := 1 + b₁ + b₂ + b₃
  have hg : 0 ≤ γ := by dsimp [γ]; positivity
  have h₁ : 0 ≤ b₁ := by dsimp [b₁]; positivity
  have h₂ : 0 ≤ b₂ := by dsimp [b₂]; positivity
  have h₃ : 0 ≤ b₃ := by dsimp [b₃]; positivity
  refine ⟨B, by dsimp [B]; positivity, ?_⟩
  intro E R h G f H fields hE hR hh hsmall cG kG cf kf cH kH s F m n M hm hn hmM hnM Ψ
  let k (p : Point) := (spatialMollifier h p : ℂ)
  have ck : ContDiff ℝ 1 k := Complex.ofRealCLM.contDiff.comp ((contDiff_spatialMollifier h).of_le
    (by simp))
  have sk : HasCompactSupport k := (compact_spatialMollifier hh).comp_left
    (g := Complex.ofReal) (by simp)
  obtain ⟨hk, hx, hy⟩ := kernel hh
  apply (mode_mixed_bound fields hC hE hR hsmall cG kG cf kf cH kH s F m n
    ck sk hK hh hk hx hy).trans
  apply ENNReal.ofReal_le_ofReal
  let W := |m| * |n|
  have hW : 0 ≤ W := mul_nonneg (abs_nonneg _) (abs_nonneg _)
  have hM : 1 ≤ M := hm.trans hmM
  have hMW : W ≤ M * W := le_mul_of_one_le_left hW hM
  have hmW : |m| ≤ W := le_mul_of_one_le_right (abs_nonneg _) hn
  have hnW : |n| ≤ W := le_mul_of_one_le_left (abs_nonneg _) hm
  have hsum : |m| + |n| ≤ 2 * W := by linarith
  have hs : |m| ^ 2 + |n| ^ 2 ≤ 2 * (M * W) := by
    rw [sq, sq, two_mul]
    exact add_le_add (mul_le_mul hmM hmW (abs_nonneg _) (by linarith))
      (mul_le_mul hnM hnW (abs_nonneg _) (by linarith))
  have hq : (8 * C + 2 * C ^ 2) * |m| * |n| + 4 * C ^ 2 * (|m| ^ 2 + |n| ^ 2) ≤
      (8 * C + 10 * C ^ 2) * (M * W) := by
    rw [mul_assoc _ |m| |n|]
    calc
      _ ≤ (8 * C + 2 * C ^ 2) * (M * W) + 4 * C ^ 2 * (2 * (M * W)) :=
        add_le_add (mul_le_mul_of_nonneg_left hMW (by positivity))
          (mul_le_mul_of_nonneg_left hs (by positivity))
      _ = _ := by ring
  calc
    _ ≤ γ * (2 * W) * C * R + γ ^ 2 * R ^ 2 * ((8 * C + 10 * C ^ 2) * (M * W)) +
        γ * (2 * W) * C ^ 2 * R / E * (K / h) := by gcongr
    _ = W * (b₁ * R + b₂ * (M * R ^ 2) + b₃ * (R / (E * h))) := by
      dsimp only [b₁, b₂, b₃]
      simp only [div_eq_mul_inv, mul_inv_rev]
      ring
    _ ≤ W * (B * R + B * (M * R ^ 2) + B * (R / (E * h))) := by
      have hb₁ : b₁ ≤ B := by dsimp only [B]; linarith
      have hb₂ : b₂ ≤ B := by dsimp only [B]; linarith
      have hb₃ : b₃ ≤ B := by dsimp only [B]; linarith
      gcongr
    _ = _ := by dsimp [W]; ring

end SquarePacking.Fourier
