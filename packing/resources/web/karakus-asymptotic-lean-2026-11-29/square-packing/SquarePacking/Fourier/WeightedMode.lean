module

public import SquarePacking.Fourier.MollifiedPhases

/-! # Inclination-weighted derivatives of the actual smoothed phase mode -/

@[expose] public section
noncomputable section

open MeasureTheory
open scoped ENNReal ContDiff

namespace SquarePacking.Fourier

private theorem weighted_convolution_majorant {u k : Point → ℂ} {w a b : Point → ℝ≥0∞}
    (mk : Measurable k) (mw : Measurable w) (ma : Measurable a) (mb : Measurable b)
    (A B : ℝ≥0∞) (hA : A ≠ ⊤) (hB : B ≠ ⊤)
    (hu : ∀ p, ‖u p‖ₑ ≤ A * a p + B * b p) :
    (∫⁻ p, w p * ‖spatialConvolution u k p‖ₑ) ≤
      A * (∫⁻ p, w p * lconvolution (fun z => ‖k z‖ₑ) a volume p) +
      B * (∫⁻ p, w p * lconvolution (fun z => ‖k z‖ₑ) b volume p) := by
  let K := fun z => ‖k z‖ₑ
  have ca := measurable_lconvolution volume mk.eNorm ma
  have cb := measurable_lconvolution volume mk.eNorm mb
  have pointwise (p : Point) : ‖spatialConvolution u k p‖ₑ ≤
      A * lconvolution K a volume p + B * lconvolution K b volume p := by
    rw [spatialConvolution_kernel_variable]
    apply (eNorm_integral_le_lintegral_eNorm _).trans
    calc
      _ ≤ ∫⁻ z, A * (K z * a (-z + p)) + B * (K z * b (-z + p)) := by
        apply lintegral_mono fun z => ?_
        rw [eNorm_mul]
        apply (mul_le_mul_right (hu (p - z)) (K z)).trans_eq
        rw [sub_eq_neg_add, mul_add, mul_left_comm (K z) A, mul_left_comm (K z) B]
      _ = _ := by
        rw [lintegral_add_left (f := fun z => A * (K z * a (-z + p)))
          (measurable_const.mul (mk.eNorm.mul (ma.comp (measurable_neg.add_const p)))),
          lintegral_const_mul' A _ hA, lintegral_const_mul' B _ hB]
        rfl
  calc
    _ ≤ ∫⁻ p, A * (w p * lconvolution K a volume p) +
        B * (w p * lconvolution K b volume p) := lintegral_mono fun p =>
      (mul_le_mul_right (pointwise p) (w p)).trans_eq (by ring)
    _ = _ := by
      rw [lintegral_add_left (f := fun p => A * (w p * lconvolution K a volume p))
        (measurable_const.mul (mw.mul ca)), lintegral_const_mul' A _ hA,
        lintegral_const_mul' B _ hB]

variable {f : Point → ℝ} {s : TransportDirection → ℝ}

private theorem smooth_lift (F : (d : TransportDirection) →
    TransverseFlow (d.sectionVelocity f) (s d))
    {H : Point → ℝ} (cf : ContDiff ℝ ∞ f) (cH : ContDiff ℝ ∞ H) (d : TransportDirection) :
    ContDiff ℝ ∞ ((F d).predictedLift (d.sectionRate H)) := by
  apply (F d).contDiff_predictedLift
  · cases d with
    | vertical => exact cf.neg
    | horizontal => exact cf.comp (ContinuousLinearEquiv.prodComm ℝ ℝ ℝ).contDiff
  · exact (cH.comp d.physical.toContinuousLinearEquiv.contDiff).neg.div_const 2

theorem predictedMode_smooth (F : (d : TransportDirection) →
    TransverseFlow (d.sectionVelocity f) (s d))
    {H : Point → ℝ} (cf : ContDiff ℝ ∞ f) (cH : ContDiff ℝ ∞ H) (m n : ℝ) :
    ContDiff ℝ ∞ (predictedMode F H m n) := by
  have ha := Complex.ofRealCLM.contDiff.comp ((smooth_lift F cf cH .horizontal).comp
    (ContinuousLinearEquiv.prodComm ℝ ℝ ℝ).contDiff)
  have hb := Complex.ofRealCLM.contDiff.comp (smooth_lift F cf cH .vertical)
  exact (contDiff_const.mul ((contDiff_const.mul ha).add (contDiff_const.mul hb))).cexp

private def liftDerivative (F : (d : TransportDirection) →
    TransverseFlow (d.sectionVelocity f) (s d))
    (H : Point → ℝ) (d : TransportDirection) (v p : Point) : ℝ :=
  fderiv ℝ ((F d).predictedLift (d.sectionRate H)) (d.physical.symm p) (d.physical.symm v)

private theorem predictedMode_derivative (F : (d : TransportDirection) →
    TransverseFlow (d.sectionVelocity f) (s d)) {H : Point → ℝ}
    (cf : ContDiff ℝ ∞ f) (cH : ContDiff ℝ ∞ H) (m n : ℝ) (v p : Point) :
    ‖directional v (predictedMode F H m n) p‖ ≤
      (2 * Real.pi * |m|) * |liftDerivative F H .horizontal v p| +
      (2 * Real.pi * |n|) * |liftDerivative F H .vertical v p| := by
  let c := ((-(2 * Real.pi : ℝ) : ℂ) * Complex.I)
  have h (d : TransportDirection) := Complex.ofRealCLM.hasFDerivAt.comp p
    (((smooth_lift F cf cH d).differentiable (by simp) (d.physical.symm p)).hasFDerivAt.comp p
      d.physical.symm.toContinuousLinearEquiv.toContinuousLinearMap.hasFDerivAt)
  have he : directional v (predictedMode F H m n) p = predictedMode F H m n p *
      (c * ((m : ℂ) * (liftDerivative F H .horizontal v p : ℂ) +
        (n : ℂ) * (liftDerivative F H .vertical v p : ℂ))) := by
    have hd := ((((h .horizontal).const_mul (m : ℂ)).add
      ((h .vertical).const_mul (n : ℂ))).const_mul c).cexp.fderiv
    exact congrArg (fun l : Point →L[ℝ] ℂ => l v) hd
  have hu : ‖predictedMode F H m n p‖ = 1 := by
    simp [predictedMode, Complex.norm_exp, Complex.mul_re, Complex.mul_im]
  have hc : ‖c‖ = 2 * Real.pi := by simp [c, Real.norm_eq_abs, abs_of_pos Real.pi_pos]
  rw [he, norm_mul, hu, one_mul, norm_mul, hc]
  apply (mul_le_mul_of_nonneg_left (norm_add_le ..) (by positivity : 0 ≤ 2 * Real.pi)).trans_eq
  simp only [norm_mul, Complex.norm_real, Real.norm_eq_abs]
  ring

/-- Kernel form of the two weighted first-derivative estimates. Choosing
the derivative of the mollifier as the kernel also bounds the pure second
derivatives, with the same directional frequency weights. -/
theorem exists_weighted_mode_derivative_bounds {C : ℝ} (hC : 0 ≤ C) :
    ∃ D > (0 : ℝ), ∀ {ι : Type*} (tile : ι → UnitSquare),
    (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
    ∀ {E R Λ : ℝ}, 0 < E → 0 ≤ R → 0 ≤ Λ → 2 * R / E ≤ 1 / 2 →
    let G := rescaleField E (E ^ 2) (averagedInclination tile)
    ∀ {f H : Point → ℝ}, RescaledFieldBounds C E R G f H → HasCompactSupport G →
    ContDiff ℝ ∞ f → HasCompactSupport f → ContDiff ℝ ∞ H → HasCompactSupport H →
    ∀ (s : TransportDirection → ℝ) (F : (d : TransportDirection) →
      TransverseFlow (d.sectionVelocity f) (s d)) (m n : ℝ) {k : Point → ℂ}, Measurable k →
    let u := predictedMode F H m n
    let W (v : Point) := ∫⁻ p, ENNReal.ofReal (truncatedInclination tile E Λ p) *
      ‖spatialConvolution (directional v u) k p‖ₑ
    let I := ∫⁻ z, ‖k z‖ₑ
    W (1, 0) ≤ ENNReal.ofReal (D * (|m| * Λ + |n| * (R / E))) * I ∧
      W (0, 1) ≤ ENNReal.ofReal (D * (|n| * Λ + |m| * (R / E))) * I := by
  obtain ⟨c, hc, grad⟩ := exists_weighted_gradient_bounds
  let L := 2 * (C + C ^ 2) + C ^ 2 / c
  let D := 1 + 2 * Real.pi * L
  have h₁ : 2 * (C + C ^ 2) ≤ L := le_add_of_nonneg_right (by positivity)
  have h₂ : C ^ 2 / c ≤ L := le_add_of_nonneg_left (by positivity)
  have hL : 0 ≤ L := (by positivity : 0 ≤ 2 * (C + C ^ 2)).trans h₁
  have hD : 2 * Real.pi * L ≤ D := le_add_of_nonneg_left zero_le_one
  refine ⟨D, by dsimp [D]; positivity, ?_⟩
  intro ι tile htile E R Λ hE hR hΛ hsmall G f H bounds kG cf kf cH kH s F m n k mk u W I
  let K := fun p => ‖k p‖ₑ
  let w (p : Point) := ENNReal.ofReal (truncatedInclination tile E Λ p)
  let q (d : TransportDirection) (v p : Point) :=
    ENNReal.ofReal |liftDerivative F H d v p|
  have mw : Measurable w := ((measurable_tileField tile htile _).comp
    (continuous_id.const_smul (E ^ 2)).measurable).ennreal_ofReal
  have mq (d : TransportDirection) (v : Point) : Measurable (q d v) :=
    ((((smooth_lift F cf cH d).continuous_fderiv (by simp)).clm_apply
      (continuous_const (y := d.physical.symm v))).comp d.physical.symm.continuous
      ).abs.measurable.ennreal_ofReal
  let J (d : TransportDirection) (v : Point) := ∫⁻ p, w p * lconvolution K (q d v) volume p
  have both (v : Point) : W v ≤ ENNReal.ofReal (2 * Real.pi * |m|) * J .horizontal v +
      ENNReal.ofReal (2 * Real.pi * |n|) * J .vertical v := by
    apply weighted_convolution_majorant mk mw (mq _ _) (mq _ _) _ _ ENNReal.ofReal_ne_top
      ENNReal.ofReal_ne_top
    intro p
    have bd := ENNReal.ofReal_le_ofReal (predictedMode_derivative F cf cH m n v p)
    simpa only [u, q, ofReal_norm, ENNReal.ofReal_add (by positivity : 0 ≤
      (2 * Real.pi * |m|) * |liftDerivative F H .horizontal v p|) (by positivity : 0 ≤
      (2 * Real.pi * |n|) * |liftDerivative F H .vertical v p|), ENNReal.ofReal_mul
      (by positivity : 0 ≤ 2 * Real.pi * |m|), ENNReal.ofReal_mul
      (by positivity : 0 ≤ 2 * Real.pi * |n|)] using bd
  have estimates := grad ι tile htile hE hR hC hΛ hsmall bounds kG cf kf cH kH s F K mk.eNorm
  have own : 2 * Λ * (C + C / E * (C * R)) ≤ L * Λ := by
    have hRE : R / E ≤ 1 := by rw [mul_div_assoc] at hsmall; linarith
    calc
      _ = 2 * (C + C ^ 2 * (R / E)) * Λ := by ring
      _ ≤ 2 * (C + C ^ 2) * Λ := by
        gcongr
        exact mul_le_of_le_one_right (sq_nonneg _) hRE
      _ ≤ _ := mul_le_mul_of_nonneg_right h₁ hΛ
  have transverse : C ^ 2 * R / (c * E) ≤ L * (R / E) := by
    rw [show C ^ 2 * R / (c * E) = C ^ 2 / c * (R / E) by ring]
    exact mul_le_mul_of_nonneg_right h₂ (div_nonneg hR hE.le)
  have close {a b x y : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) (hx : 0 ≤ x) (hy : 0 ≤ y)
      {A B : ℝ≥0∞} (hA : A ≤ ENNReal.ofReal (L * x) * I)
      (hB : B ≤ ENNReal.ofReal (L * y) * I) :
      ENNReal.ofReal (2 * Real.pi * a) * A + ENNReal.ofReal (2 * Real.pi * b) * B ≤
        ENNReal.ofReal (D * (a * x + b * y)) * I := by
    apply (add_le_add (mul_le_mul_right hA _) (mul_le_mul_right hB _)).trans
    rw [← mul_assoc, ← mul_assoc, ← add_mul, ← ENNReal.ofReal_mul (by positivity),
      ← ENNReal.ofReal_mul (by positivity), ← ENNReal.ofReal_add (by positivity) (by positivity)]
    apply mul_le_mul_left (ENNReal.ofReal_le_ofReal _) _
    calc
      _ = (2 * Real.pi * L) * (a * x + b * y) := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_right hD (by positivity)
  have improve {J : ℝ≥0∞} {A B : ℝ} (hj : J ≤ ENNReal.ofReal A * I) (hAB : A ≤ B) :
      J ≤ ENNReal.ofReal B * I := hj.trans (mul_le_mul_left (ENNReal.ofReal_le_ofReal hAB) _)
  constructor
  · exact (both _).trans (close (abs_nonneg _) (abs_nonneg _) hΛ (div_nonneg hR hE.le)
      (improve (estimates .horizontal).1 own) (improve (estimates .vertical).2 transverse))
  · rw [add_comm (|n| * Λ)]
    exact (both _).trans (close (abs_nonneg _) (abs_nonneg _) (div_nonneg hR hE.le) hΛ
      (improve (estimates .horizontal).2 transverse) (improve (estimates .vertical).1 own))

end SquarePacking.Fourier
