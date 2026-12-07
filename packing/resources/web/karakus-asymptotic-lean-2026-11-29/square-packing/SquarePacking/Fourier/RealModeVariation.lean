module

public import SquarePacking.Fourier.RealRectangle

/-! # Real-endpoint corrections controlled by the global mixed derivative -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking.Fourier

private theorem variation_from_zero {f g : ℝ → ℂ} (cg : Continuous g)
    (df : ∀ x, HasDerivAt f (g x) x) {c : ℝ} (h₀ : f c = 0) (x : ℝ) :
    ‖f x‖ₑ ≤ ∫⁻ t, ‖g t‖ₑ := by
  have h := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := c) (b := x)
    (fun t _ => df t) (cg.intervalIntegrable c x)
  rw [h₀, sub_zero] at h
  rw [← h, ← ofReal_norm, intervalIntegral.norm_integral_eq_norm_integral_uIoc, ofReal_norm]
  exact (eNorm_integral_le_lintegral_eNorm _).trans (setLIntegral_le_lintegral ..)

/-- The mean first derivative across each side costs one global mixed
derivative when the test is constant on two incoming half-planes. -/
theorem rectangle_first_variations (a b : ℝ)
    {ψ : Point → ℂ} (hs : ContDiff ℝ 2 ψ) {c : ℝ} (hc : ∀ p : Point, p.1 ≤ c ∨ p.2 ≤ c → ψ p = 1) :
    let X := directional (1, 0)
    let Y := directional (0, 1)
    let H := ∫⁻ p, ‖Y (X ψ) p‖ₑ
    (∫⁻ p in rect a b, ‖X ψ p‖ₑ) ≤ ENNReal.ofReal b * H ∧
      (∫⁻ p in rect a b, ‖Y ψ p‖ₑ) ≤ ENNReal.ofReal a * H := by
  intro X Y H
  have dx : ContDiff ℝ 1 (X ψ) :=
    (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have dy : ContDiff ℝ 1 (Y ψ) :=
    (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have dxy : Continuous (Y (X ψ)) := (dx.continuous_fderiv one_ne_zero).clm_apply continuous_const
  have hx (x y : ℝ) : ‖X ψ (x, y)‖ₑ ≤ ∫⁻ t, ‖Y (X ψ) (x, t)‖ₑ := by
    have hzero : X ψ (x, c) = 0 := by
      have h := hasDerivAt_first (hs.differentiable (by norm_num)) x c
      rw [show (fun z => ψ (z, c)) = fun _ => 1 from funext fun z => hc _ (Or.inr le_rfl)] at h
      exact h.unique (hasDerivAt_const x 1)
    exact variation_from_zero (dxy.comp (continuous_const.prodMk continuous_id))
      (hasDerivAt_second dx.differentiable_one x) hzero y
  have hy (x y : ℝ) : ‖Y ψ (x, y)‖ₑ ≤ ∫⁻ t, ‖Y (X ψ) (t, y)‖ₑ := by
    have hzero : Y ψ (c, y) = 0 := by
      have h := hasDerivAt_second (hs.differentiable (by norm_num)) c y
      rw [show (fun z => ψ (c, z)) = fun _ => 1 from funext fun z => hc _ (Or.inl le_rfl)] at h
      exact h.unique (hasDerivAt_const y 1)
    apply variation_from_zero (f := fun t => Y ψ (t, y)) (g := fun t => Y (X ψ) (t, y))
      (dxy.comp (continuous_id.prodMk continuous_const)) _ hzero x
    intro t
    change HasDerivAt _ (directional (0, 1) (directional (1, 0) ψ) (t, y)) t
    rw [directional_comm _ _ hs]
    exact hasDerivAt_first dy.differentiable_one t y
  have integrate {s v : ℝ} (f g : ℝ → ℝ → ℝ≥0∞) (h : ∀ x y, f x y ≤ ∫⁻ t, g x t) :
      (∫⁻ x in Icc 0 s, ∫⁻ y in Icc 0 v, f x y) ≤ ENNReal.ofReal v * ∫⁻ x, ∫⁻ t, g x t := by
    apply (setLIntegral_le_lintegral _ _).trans
    rw [← lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
    apply lintegral_mono fun x => (lintegral_mono (h x)).trans_eq ?_
    simp [Real.volume_Icc, mul_comm]
  dsimp only [H]
  rw [rect, Measure.volume_eq_prod]
  constructor
  · rw [setLIntegral_prod _ dx.continuous.measurable.eNorm.aemeasurable,
      lintegral_prod _ dxy.measurable.eNorm.aemeasurable]
    exact integrate _ _ hx
  · rw [setLIntegral_prod_symm _ dy.continuous.measurable.eNorm.aemeasurable,
      lintegral_prod_symm _ dxy.measurable.eNorm.aemeasurable]
    exact integrate _ _ (fun y x => hy x y)

/-- A dimension-independent background bound for a test constant sufficiently
far to the left and below. Only the cutoff variation and mixed derivative enter. -/
theorem real_background_of_incoming {a b : ℝ} (ha : 1 ≤ a) (hb : 1 ≤ b) {m n : ℤ}
    (hm : m ≠ 0) (hn : n ≠ 0) {C : Point → ℝ} {ψ : Point → ℂ}
    (hc : ContDiff ℝ 1 C) (hs : ContDiff ℝ 2 ψ) (hC : ∀ p, |C p| ≤ 1) (hψ : ∀ p, ‖ψ p‖ ≤ 1)
    {S : ℝ} (hS : 0 ≤ S) (hx : ∀ p, ‖directional (1, 0) ψ p‖ ≤ S)
    {c : ℝ} (inc : ∀ p : Point, p.1 ≤ c ∨ p.2 ≤ c → ψ p = 1)
    (ig : Integrable (fun p => ‖physicalGradient C p‖)) :
    ‖∫ p in rect a b, (C p : ℂ) * ψ p * mode n p.2 * mode m p.1‖ₑ ≤
      ENNReal.ofReal (8 / (|(m : ℝ)| * |(n : ℝ)|)) *
        (∫⁻ p, ‖directional (0, 1) (directional (1, 0) ψ) p‖ₑ) +
      ENNReal.ofReal (4 * (1 + S)) * (∫⁻ p, ENNReal.ofReal ‖physicalGradient C p‖) + 1 := by
  let D (p : Point) := (C p : ℂ)
  let X := directional (1, 0)
  let Y := directional (0, 1)
  let G (p : Point) := ‖physicalGradient C p‖
  let H (p : Point) := ‖Y (X ψ) p‖
  let I (f : Point → ℝ) := ∫ p in rect a b, f p
  let B := ∫ p, G p
  let V := ∫ p, H p
  let u := 1 / |(m : ℝ)|
  let v := 1 / |(n : ℝ)|
  have hap := zero_lt_one.trans_le ha
  have hbp := zero_lt_one.trans_le hb
  have one {j : ℤ} (h : j ≠ 0) : 0 < 1 / |(j : ℝ)| ∧ 1 / |(j : ℝ)| ≤ 1 := by
    have h' : (1 : ℝ) ≤ |(j : ℝ)| := by exact_mod_cast Int.one_le_abs h
    exact ⟨one_div_pos.mpr (zero_lt_one.trans_le h'), (div_le_one (zero_lt_one.trans_le h')).mpr h'⟩
  obtain ⟨hu, hu'⟩ := one hm
  obtain ⟨hv, hv'⟩ := one hn
  have huv : u * v ≤ 1 := (mul_le_of_le_one_right hu.le hv').trans hu'
  have hd : ContDiff ℝ 1 D := Complex.ofRealCLM.contDiff.comp hc
  have hD (p : Point) : ‖D p‖ ≤ 1 := by simpa [D, Real.norm_eq_abs] using hC p
  have dd (w p : Point) : directional w D p = (fderiv ℝ C p w : ℂ) :=
    congrArg (fun A : Point →L[ℝ] ℂ => A w) (Complex.ofRealCLM.hasFDerivAt.comp p
      (hc.differentiable_one p).hasFDerivAt).fderiv
  have base := real_rectangle_background_bound hap hbp hm hn hd hs hD hψ hS hx
  have dx : ContDiff ℝ 1 (X ψ) :=
    (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have dy : ContDiff ℝ 1 (Y ψ) :=
    (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have dxy : Continuous (Y (X ψ)) := (dx.continuous_fderiv one_ne_zero).clm_apply continuous_const
  by_cases hi : Integrable H
  · have compact {f : Point → ℝ} (cf : Continuous f) : IntegrableOn f (rect a b) :=
      cf.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
    have cX : Continuous (X D) := (hd.continuous_fderiv one_ne_zero).clm_apply continuous_const
    have cY : Continuous (Y D) := (hd.continuous_fderiv one_ne_zero).clm_apply continuous_const
    have bound (f : Point → ℝ) (cf : Continuous f) (hf : ∀ p, f p ≤ G p) : I f ≤ B :=
      (integral_mono (compact cf) ig.integrableOn hf).trans
        (setIntegral_le_integral ig (ae_of_all _ fun _ => norm_nonneg _))
    have bx : I (fun p => ‖X D p‖) ≤ B := bound _ cX.norm fun p => by
      rw [show X D p = _ from dd (1, 0) p, Complex.norm_real, Real.norm_eq_abs]
      exact Complex.abs_re_le_norm (physicalGradient C p)
    have by' : I (fun p => ‖Y D p‖) ≤ B := bound _ cY.norm fun p => by
      rw [show Y D p = _ from dd (0, 1) p, Complex.norm_real, Real.norm_eq_abs]
      exact Complex.abs_im_le_norm (physicalGradient C p)
    have bH : I H ≤ V := setIntegral_le_integral hi (ae_of_all _ fun p => norm_nonneg _)
    have g₀ : 0 ≤ B := integral_nonneg fun _ => norm_nonneg _
    have v₀ : 0 ≤ V := integral_nonneg fun _ => norm_nonneg _
    have hH : ENNReal.ofReal V = ∫⁻ p, ‖Y (X ψ) p‖ₑ := by
      simpa only [V, H, ofReal_norm] using ofReal_integral_eq_lintegral_ofReal hi
        (ae_of_all _ (fun p => norm_nonneg (Y (X ψ) p)))
    have first := rectangle_first_variations a b hs inc
    have mean {f : Point → ℂ} (cf : Continuous f) {w : ℝ} (hw : 0 ≤ w)
        (hf : (∫⁻ p in rect a b, ‖f p‖ₑ) ≤ ENNReal.ofReal w * ∫⁻ p, ‖Y (X ψ) p‖ₑ) :
        I (fun p => ‖f p‖) ≤ w * V := by
      rw [← hH, ← ENNReal.ofReal_mul hw] at hf
      apply (ENNReal.ofReal_le_ofReal_iff (mul_nonneg hw v₀)).mp
      change ENNReal.ofReal (∫ p in rect a b, ‖f p‖) ≤ _
      rw [ofReal_integral_eq_lintegral_ofReal (compact cf.norm)
        (ae_of_all _ fun p => norm_nonneg (f p))]
      simpa only [ofReal_norm] using hf
    have vx := mean dx.continuous hbp.le first.1
    have vy := mean dy.continuous hap.le first.2
    change ‖_‖ ≤ 4 * u * v * I (fun p => ‖Y D p‖ * S + H p) + 2 * u * I (fun p => ‖X D p‖) +
      2 * u * v / b * I (fun p => ‖X ψ p‖) + u * v + 2 * u * v / a *
        I (fun p => ‖Y D p‖ + ‖Y ψ p‖) at base
    have b₁ : I (fun p => ‖Y D p‖ * S + H p) ≤ B * S + V := by
      change (∫ p in rect a b, ‖Y D p‖ * S + H p) ≤ _
      rw [integral_add (compact (cY.norm.mul_const S)) hi.integrableOn, integral_mul_const]
      exact add_le_add (mul_le_mul_of_nonneg_right by' hS) bH
    have b₂ : I (fun p => ‖Y D p‖ + ‖Y ψ p‖) ≤ B + a * V := by
      change (∫ p in rect a b, ‖Y D p‖ + ‖Y ψ p‖) ≤ _
      rw [integral_add (compact cY.norm) (compact dy.continuous.norm)]
      exact add_le_add by' vy
    have hG : (∫⁻ p, ENNReal.ofReal ‖physicalGradient C p‖) = ENNReal.ofReal B :=
      (ofReal_integral_eq_lintegral_ofReal ig (ae_of_all _ fun _ => norm_nonneg _)).symm
    rw [← ofReal_norm, ← hH, hG,
      ← ENNReal.ofReal_mul (by positivity : 0 ≤ 8 / (|(m : ℝ)| * |(n : ℝ)|)),
      ← ENNReal.ofReal_mul (by positivity : 0 ≤ 4 * (1 + S)),
      ← ENNReal.ofReal_add (by positivity) (by positivity), ← ENNReal.ofReal_one,
      ← ENNReal.ofReal_add (by positivity) zero_le_one]
    apply ENNReal.ofReal_le_ofReal (base.trans ?_)
    have hz : 2 * u * v / a ≤ 2 := (div_le_iff₀ hap).mpr (by linarith)
    calc
      _ ≤ 4 * u * v * (B * S + V) + 2 * u * B + 2 * u * v / b * (b * V) +
          u * v + 2 * u * v / a * (B + a * V) := by gcongr
      _ = (4 * (u * v) * S + 2 * u + 2 * u * v / a) * B + 8 * u * v * V + u * v := by
        field_simp; ring
      _ ≤ (4 * 1 * S + 2 * 1 + 2) * B + 8 * u * v * V + 1 := by gcongr
      _ = _ := by dsimp only [u, v]; ring
  · have htop : (∫⁻ p, ‖Y (X ψ) p‖ₑ) = ⊤ := by
      by_contra hfin
      apply hi
      have h : Integrable (Y (X ψ)) := ⟨dxy.aestronglyMeasurable, lt_top_iff_ne_top.mpr hfin⟩
      exact h.norm
    rw [htop, ENNReal.mul_top (ENNReal.ofReal_pos.mpr (div_pos (by norm_num)
      (mul_pos (abs_pos.mpr (by exact_mod_cast hm)) (abs_pos.mpr (by exact_mod_cast hn))))).ne',
      top_add, top_add]
    exact le_top

end SquarePacking.Fourier
