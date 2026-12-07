module

public import SquarePacking.Fourier.Averaging
public import SquarePacking.Fourier.MixedDerivative
import Mathlib.Analysis.Real.Pi.Bounds

/-! # Fourier integration by parts on an integer rectangle

The primitive based at zero vanishes at every integer. In both coordinates
this removes the boundary terms, whatever values the weight takes on the
four edges. The estimates can therefore be applied on the original rectangle.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking.Fourier

def integerPrimitive (m : ℤ) (x : ℝ) : ℂ := ∫ t in (0 : ℝ)..x, mode m t

theorem hasDerivAt_integerPrimitive (m : ℤ) (x : ℝ) :
    HasDerivAt (integerPrimitive m) (mode m x) x :=
  intervalIntegral.integral_hasDerivAt_right ((continuous_mode m).intervalIntegrable ..)
    (continuous_mode m).aestronglyMeasurable.stronglyMeasurableAtFilter
      (continuous_mode m).continuousAt

theorem continuous_integerPrimitive (m : ℤ) : Continuous (integerPrimitive m) :=
  continuous_iff_continuousAt.mpr fun x => (hasDerivAt_integerPrimitive m x).continuousAt

@[simp] theorem integerPrimitive_int {m : ℤ} (hm : m ≠ 0) (j : ℤ) :
    integerPrimitive m (j : ℝ) = 0 := by
  rw [integerPrimitive, integral_mode_eq (by exact_mod_cast hm)]
  simp [mode, ← Int.cast_mul]

theorem norm_integerPrimitive_le {m : ℤ} (hm : m ≠ 0) (x : ℝ) :
    ‖integerPrimitive m x‖ ≤ 1 / |(m : ℝ)| := by
  have hm' : (m : ℝ) ≠ 0 := by exact_mod_cast hm
  exact (norm_integral_mode_le hm' 0 x).trans (by
    gcongr
    exact le_mul_of_one_le_left (abs_nonneg _) (by linarith [Real.pi_gt_three]))

private theorem ibp_y (a b : ℕ) {n : ℤ} (hn : n ≠ 0) {F G : Point → ℂ}
    (cf : Continuous F) (cg : Continuous G)
    (hd : ∀ x y, HasDerivAt (fun t => F (x, t)) (G (x, y)) y) :
    (∫ p in rect a b, F p * mode n p.2) =
      -(∫ p in rect a b, G p * integerPrimitive n p.2) := by
  have ci {f : Point → ℂ} (h : Continuous f) : IntegrableOn f (rect a b) :=
    h.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
  rw [Measure.volume_eq_prod, rect,
    setIntegral_prod (fun p : Point => F p * mode n p.2)
      (ci (cf.mul ((continuous_mode n).comp continuous_snd))),
    setIntegral_prod (fun p : Point => G p * integerPrimitive n p.2)
      (ci (cg.mul ((continuous_integerPrimitive n).comp continuous_snd))),
    ← integral_neg]
  apply integral_congr_ae
  filter_upwards with x
  rw [integral_Icc_eq_integral_Ioc, integral_Icc_eq_integral_Ioc,
    ← intervalIntegral.integral_of_le (by positivity : (0 : ℝ) ≤ b),
    ← intervalIntegral.integral_of_le (by positivity : (0 : ℝ) ≤ b)]
  have h := intervalIntegral.integral_mul_deriv_eq_deriv_mul (a := (0 : ℝ)) (b := (b : ℝ))
    (fun t _ => hd x t) (fun t _ => hasDerivAt_integerPrimitive n t)
    ((cg.comp (continuous_const.prodMk continuous_id)).intervalIntegrable ..)
    ((continuous_mode n).intervalIntegrable ..)
  simpa only [show integerPrimitive n (b : ℝ) = 0 from integerPrimitive_int hn (b : ℤ),
    show integerPrimitive n 0 = 0 by simp [integerPrimitive], mul_zero, sub_zero, zero_sub] using h

private theorem rect_swap (a b : ℕ) (f : Point → ℂ) :
    (∫ p in rect b a, f p.swap) = ∫ p in rect a b, f p := by
  rw [Measure.volume_eq_prod]
  exact setIntegral_prod_swap _ _ _

private theorem ibp_x (a b : ℕ) {m : ℤ} (hm : m ≠ 0) {F G : Point → ℂ}
    (cf : Continuous F) (cg : Continuous G)
    (hd : ∀ x y, HasDerivAt (fun t => F (t, y)) (G (x, y)) x) :
    (∫ p in rect a b, F p * mode m p.1) =
      -(∫ p in rect a b, G p * integerPrimitive m p.1) := by
  rw [← rect_swap a b (fun p => F p * mode m p.1),
    ← rect_swap a b (fun p => G p * integerPrimitive m p.1)]
  exact ibp_y b a hm (cf.comp continuous_swap) (cg.comp continuous_swap) fun x y => hd y x

theorem hasDerivAt_first {F : Point → ℂ} (h : Differentiable ℝ F) (x y : ℝ) :
    HasDerivAt (fun t => F (t, y)) (directional (1, 0) F (x, y)) x :=
  (h (x, y)).hasFDerivAt.comp_hasDerivAt x ((hasDerivAt_id x).prodMk (hasDerivAt_const x y))

theorem hasDerivAt_second {F : Point → ℂ} (h : Differentiable ℝ F) (x y : ℝ) :
    HasDerivAt (fun t => F (x, t)) (directional (0, 1) F (x, y)) y :=
  (h (x, y)).hasFDerivAt.comp_hasDerivAt y ((hasDerivAt_const y x).prodMk (hasDerivAt_id y))

/-- The three area terms of the background comparison. Neither derivative in
the mixed term falls on the cutoff. -/
theorem rectangle_background_identity (a b : ℕ) {m n : ℤ} (hm : m ≠ 0) (hn : n ≠ 0)
    {C ψ : Point → ℂ} (hc : ContDiff ℝ 1 C) (hs : ContDiff ℝ 2 ψ) :
    let X := directional (1, 0)
    let Y := directional (0, 1)
    let P := fun p : Point => integerPrimitive m p.1
    let Q := fun p : Point => integerPrimitive n p.2
    (∫ p in rect a b, C p * ψ p * mode n p.2 * mode m p.1) =
      (∫ p in rect a b, P p * Q p * C p * Y (X ψ) p) +
      (∫ p in rect a b, P p * Q p * Y C p * X ψ p) -
      (∫ p in rect a b, P p * X C p * ψ p * mode n p.2) := by
  intro X Y P Q
  have cP : Continuous P := (continuous_integerPrimitive m).comp continuous_fst
  have cQ : Continuous Q := (continuous_integerPrimitive n).comp continuous_snd
  have cn := (continuous_mode n).comp (continuous_snd (X := ℝ))
  have cx : ContDiff ℝ 1 (X ψ) := (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have cxy : Continuous (Y (X ψ)) := (cx.continuous_fderiv one_ne_zero).clm_apply continuous_const
  have ccx : Continuous (X C) := (hc.continuous_fderiv one_ne_zero).clm_apply continuous_const
  have ccy : Continuous (Y C) := (hc.continuous_fderiv one_ne_zero).clm_apply continuous_const
  have h₁ := ibp_x a b hm (F := fun p => C p * ψ p * mode n p.2)
    (G := fun p => (X C p * ψ p + C p * X ψ p) * mode n p.2)
    ((hc.continuous.mul hs.continuous).mul cn)
    (((ccx.mul hs.continuous).add (hc.continuous.mul cx.continuous)).mul cn)
    (fun x y => ((hasDerivAt_first hc.differentiable_one x y).mul
      (hasDerivAt_first (hs.differentiable (by norm_num)) x y)).mul_const (mode n y))
  have h₂ := ibp_y a b hn (F := fun p => P p * C p * X ψ p)
    (G := fun p => P p * (Y C p * X ψ p + C p * Y (X ψ) p))
    ((cP.mul hc.continuous).mul cx.continuous)
    (cP.mul ((ccy.mul cx.continuous).add (hc.continuous.mul cxy)))
    (fun x y => by
      have h := ((hasDerivAt_second hc.differentiable_one x y).mul
        (hasDerivAt_second cx.differentiable_one x y)).const_mul (P (x, y))
      simpa only [P, Pi.mul_apply, mul_assoc] using h)
  let I (F : Point → ℂ) := ∫ p in rect a b, F p
  have add {F G : Point → ℂ} (f : Continuous F) (g : Continuous G) :
      I (fun p => F p + G p) = I F + I G := integral_add
    (f.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc))
    (g.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc))
  let A := fun p => P p * X C p * ψ p * mode n p.2
  let B := fun p => P p * C p * X ψ p * mode n p.2
  let D := fun p => P p * Q p * C p * Y (X ψ) p
  let G := fun p => P p * Q p * Y C p * X ψ p
  have h₃ : I (fun p => (X C p * ψ p + C p * X ψ p) * mode n p.2 * P p) = I A + I B := by
    rw [← add (F := A) (G := B) (((cP.mul ccx).mul hs.continuous).mul cn)
      (((cP.mul hc.continuous).mul cx.continuous).mul cn)]
    apply congrArg I
    funext p
    dsimp only [A, B]
    ring
  have h₄ : I (fun p => P p * (Y C p * X ψ p + C p * Y (X ψ) p) * Q p) = I D + I G := by
    rw [← add (F := D) (G := G) (((cP.mul cQ).mul hc.continuous).mul cxy)
      (((cP.mul cQ).mul ccy).mul cx.continuous)]
    apply congrArg I
    funext p
    dsimp only [D, G]
    ring
  change I (fun p => C p * ψ p * mode n p.2 * mode m p.1) =
    -I (fun p => (X C p * ψ p + C p * X ψ p) * mode n p.2 * P p) at h₁
  change I B = -I (fun p => P p * (Y C p * X ψ p + C p * Y (X ψ) p) * Q p) at h₂
  rw [h₃] at h₁
  rw [h₄] at h₂
  change I (fun p => C p * ψ p * mode n p.2 * mode m p.1) = I D + I G - I A
  rw [h₁, h₂]
  ring

/-- A pointwise majorant controls the integral on every measurable region
by the mass of that majorant on the whole plane. -/
theorem eNorm_setIntegral_le_majorant (s : Set Point) {F : Point → ℂ} {g : Point → ℝ} {K : ℝ}
    (hK : 0 ≤ K) (hF : ∀ p, ‖F p‖ ≤ K * g p) :
    ‖∫ p in s, F p‖ₑ ≤ ENNReal.ofReal K * ∫⁻ p, ENNReal.ofReal (g p) := by
  apply (eNorm_integral_le_lintegral_eNorm F).trans ((setLIntegral_le_lintegral ..).trans ?_)
  rw [← lintegral_const_mul' (ENNReal.ofReal K) _ ENNReal.ofReal_ne_top]
  apply lintegral_mono fun p => ?_
  rw [← ofReal_norm, ← ENNReal.ofReal_mul hK]
  exact ENNReal.ofReal_le_ofReal (hF p)

/-- Only first variation of the cutoff and one global mixed derivative of
the weight are needed. The constant is independent of both side lengths. -/
theorem rectangle_background_bound (a b : ℕ) {m n : ℤ} (hm : m ≠ 0) (hn : n ≠ 0)
    {C : Point → ℝ} {ψ : Point → ℂ} (hc : ContDiff ℝ 1 C) (hs : ContDiff ℝ 2 ψ)
    (hC : ∀ p, |C p| ≤ 1) (hψ : ∀ p, ‖ψ p‖ ≤ 1) {S : ℝ} (hS : 0 ≤ S)
    (hx : ∀ p, ‖directional (1, 0) ψ p‖ ≤ S) :
    ‖∫ p in rect a b, (C p : ℂ) * ψ p * mode n p.2 * mode m p.1‖ₑ ≤
      ENNReal.ofReal (1 / (|(m : ℝ)| * |(n : ℝ)|)) *
        (∫⁻ p, ‖directional (0, 1) (directional (1, 0) ψ) p‖ₑ) +
      ENNReal.ofReal (S + 1) * (∫⁻ p, ENNReal.ofReal ‖physicalGradient C p‖) := by
  let D (p : Point) := (C p : ℂ)
  have cd : ContDiff ℝ 1 D := Complex.ofRealCLM.contDiff.comp hc
  rw [show (fun p : Point => (C p : ℂ) * ψ p * mode n p.2 * mode m p.1) =
      (fun p => D p * ψ p * mode n p.2 * mode m p.1) from rfl,
    rectangle_background_identity a b hm hn cd hs]
  let X := directional (1, 0)
  let Y := directional (0, 1)
  let P := fun p : Point => integerPrimitive m p.1
  let Q := fun p : Point => integerPrimitive n p.2
  have hdom (p : Point) : ‖D p‖ ≤ 1 := by simpa [D, Real.norm_eq_abs] using hC p
  have hd (v p : Point) : directional v D p = (fderiv ℝ C p v : ℂ) :=
    congrArg (fun A : Point →L[ℝ] ℂ => A v) (Complex.ofRealCLM.hasFDerivAt.comp p
      (hc.differentiable_one p).hasFDerivAt).fderiv
  have dx (p : Point) : ‖X D p‖ ≤ ‖physicalGradient C p‖ := by
    rw [show X D p = _ from hd (1, 0) p, Complex.norm_real, Real.norm_eq_abs]
    exact Complex.abs_re_le_norm (physicalGradient C p)
  have dy (p : Point) : ‖Y D p‖ ≤ ‖physicalGradient C p‖ := by
    rw [show Y D p = _ from hd (0, 1) p, Complex.norm_real, Real.norm_eq_abs]
    exact Complex.abs_im_le_norm (physicalGradient C p)
  have one {j : ℤ} (hj : j ≠ 0) (t : ℝ) : ‖integerPrimitive j t‖ ≤ 1 := by
    have hj' : 1 ≤ |(j : ℝ)| := by exact_mod_cast (Int.one_le_abs hj)
    exact (norm_integerPrimitive_le hj t).trans ((div_le_one (by linarith)).mpr hj')
  let G := fun p => ‖physicalGradient C p‖
  let B := 1 / (|(m : ℝ)| * |(n : ℝ)|)
  have h₁ := eNorm_setIntegral_le_majorant (rect a b) (g := fun p => ‖Y (X ψ) p‖)
    (F := fun p => P p * Q p * D p * Y (X ψ) p) (K := B) (by dsimp [B]; positivity) (fun p => by
      rw [show B = (1 / |(m : ℝ)|) * (1 / |(n : ℝ)|) * 1 by dsimp [B]; ring]
      simp only [norm_mul]
      gcongr
      · exact norm_integerPrimitive_le hm _
      · exact norm_integerPrimitive_le hn _
      · exact hdom p)
  have h₂ := eNorm_setIntegral_le_majorant (rect a b) (g := G)
    (F := fun p => P p * Q p * Y D p * X ψ p) hS (fun p => by
      simp only [norm_mul]
      calc
        _ ≤ 1 * 1 * G p * S := by
          gcongr <;> first | exact one hm _ | exact one hn _ | exact dy p | exact hx p
        _ = _ := by ring)
  have h₃ := eNorm_setIntegral_le_majorant (rect a b) (g := G)
    (F := fun p => P p * X D p * ψ p * mode n p.2) zero_le_one (fun p => by
      simp only [norm_mul, norm_mode, mul_one]
      calc
        _ ≤ 1 * G p * 1 := by
          gcongr <;> first | exact one hm _ | exact dx p | exact hψ p
        _ = _ := by ring)
  simp only [ofReal_norm] at h₁
  have tri (u v w : ℂ) : ‖u + v - w‖ₑ ≤ ‖u‖ₑ + ‖v‖ₑ + ‖w‖ₑ := by
    simpa only [sub_eq_add_neg, eNorm_neg] using
      (eNorm_add_le (u + v) (-w)).trans (add_le_add_left (eNorm_add_le u v) _)
  exact (tri ..).trans ((add_le_add (add_le_add h₁ h₂) h₃).trans_eq (by
    rw [add_assoc, ← add_mul, ← ENNReal.ofReal_add hS zero_le_one]))

end SquarePacking.Fourier
