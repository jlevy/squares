module

public import SquarePacking.Fourier.Rectangle

/-! # Fourier integration by parts at fractional boundary endpoints

Subtracting the mean character on each side gives a primitive vanishing at
both ends. The uncentered character contributes explicit area terms.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory

namespace SquarePacking.Fourier

def sideMean (m : ℤ) (a : ℝ) : ℂ := integerPrimitive m a / (a : ℂ)

def sidePrimitive (m : ℤ) (a x : ℝ) : ℂ := integerPrimitive m x - (x : ℂ) * sideMean m a

@[simp] theorem sideMean_natCast {m : ℤ} (hm : m ≠ 0) (a : ℕ) : sideMean m a = 0 := by
  rw [sideMean, show integerPrimitive m (a : ℝ) = 0 from integerPrimitive_int hm (a : ℤ), zero_div]

theorem norm_sideMean_le {m : ℤ} (hm : m ≠ 0) {a : ℝ} (ha : 0 < a) :
    ‖sideMean m a‖ ≤ 1 / (|(m : ℝ)| * a) := by
  rw [sideMean, norm_div, Complex.norm_real, Real.norm_of_nonneg ha.le, ← div_div]
  exact div_le_div_of_nonneg_right (norm_integerPrimitive_le hm _) ha.le

theorem hasDerivAt_sidePrimitive (m : ℤ) (a x : ℝ) :
    HasDerivAt (sidePrimitive m a) (mode m x - sideMean m a) x := by
  change HasDerivAt (fun t : ℝ => integerPrimitive m t - (t : ℂ) * sideMean m a) _ x
  simpa only [Pi.sub_def, Complex.ofRealCLM_apply, Complex.ofReal_one, one_mul] using
    (hasDerivAt_integerPrimitive m x).sub
    ((Complex.ofRealCLM.hasDerivAt (x := x)).mul_const (sideMean m a))

theorem continuous_sidePrimitive (m : ℤ) (a : ℝ) : Continuous (sidePrimitive m a) :=
  continuous_iff_continuousAt.mpr fun x => (hasDerivAt_sidePrimitive m a x).continuousAt

@[simp] theorem sidePrimitive_zero (m : ℤ) (a : ℝ) : sidePrimitive m a 0 = 0 := by
  simp [sidePrimitive, integerPrimitive]

@[simp] theorem sidePrimitive_end (m : ℤ) {a : ℝ} (ha : 0 < a) : sidePrimitive m a a = 0 := by
  unfold sidePrimitive sideMean
  field_simp [Complex.ofReal_ne_zero.mpr ha.ne']
  simp

theorem norm_sidePrimitive_le {m : ℤ} (hm : m ≠ 0) {a x : ℝ} (ha : 0 < a)
    (hx : x ∈ Icc 0 a) : ‖sidePrimitive m a x‖ ≤ 2 / |(m : ℝ)| := by
  apply (norm_sub_le ..).trans
  rw [norm_mul, Complex.norm_real, Real.norm_of_nonneg hx.1]
  calc
    _ ≤ 1 / |(m : ℝ)| + a * (1 / (|(m : ℝ)| * a)) := add_le_add (norm_integerPrimitive_le hm _)
      (mul_le_mul hx.2 (norm_sideMean_le hm ha) (norm_nonneg _) ha.le)
    _ = _ := by field_simp; norm_num

private theorem real_ibp_y (a : ℝ) {b : ℝ} (hb : 0 < b) (n : ℤ) {F G : Point → ℂ}
    (cf : Continuous F) (cg : Continuous G)
    (hd : ∀ x y, HasDerivAt (fun t => F (x, t)) (G (x, y)) y) :
    (∫ p in rect a b, F p * mode n p.2) =
      sideMean n b * (∫ p in rect a b, F p) -
        ∫ p in rect a b, G p * sidePrimitive n b p.2 := by
  let Q := sidePrimitive n b
  let c := sideMean n b
  have cQ := continuous_sidePrimitive n b
  have ci {f : Point → ℂ} (h : Continuous f) : IntegrableOn f (rect a b) :=
    h.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
  have ibp : (∫ p in rect a b, F p * (mode n p.2 - c)) =
      -(∫ p in rect a b, G p * Q p.2) := by
    rw [Measure.volume_eq_prod, rect,
      setIntegral_prod (fun p : Point => F p * (mode n p.2 - c)) (ci (cf.mul
      (((continuous_mode n).comp continuous_snd).sub continuous_const))),
      setIntegral_prod (fun p : Point => G p * Q p.2) (ci (cg.mul (cQ.comp continuous_snd))),
      ← integral_neg]
    apply integral_congr_ae (ae_of_all _ fun x => ?_)
    rw [integral_Icc_eq_integral_Ioc, integral_Icc_eq_integral_Ioc,
      ← intervalIntegral.integral_of_le hb.le, ← intervalIntegral.integral_of_le hb.le]
    have h := intervalIntegral.integral_mul_deriv_eq_deriv_mul (a := 0) (b := b)
      (fun t _ => hd x t) (fun t _ => hasDerivAt_sidePrimitive n b t)
      ((cg.comp (continuous_const.prodMk continuous_id)).intervalIntegrable ..)
      (((continuous_mode n).sub continuous_const).intervalIntegrable ..)
    simpa only [Q, c, sidePrimitive_end n hb, sidePrimitive_zero, mul_zero, sub_zero, zero_sub]
      using h
  simp only [mul_sub] at ibp
  rw [integral_sub (f := fun p : Point => F p * mode n p.2)
    (ci (cf.mul ((continuous_mode n).comp continuous_snd))) (ci (cf.mul_const c)),
    integral_mul_const] at ibp
  change _ = c * (∫ p in rect a b, F p) - ∫ p in rect a b, G p * Q p.2
  linear_combination ibp

private theorem real_ibp_x {a : ℝ} (ha : 0 < a) (b : ℝ) (m : ℤ) {F G : Point → ℂ}
    (cf : Continuous F) (cg : Continuous G)
    (hd : ∀ x y, HasDerivAt (fun t => F (t, y)) (G (x, y)) x) :
    (∫ p in rect a b, F p * mode m p.1) =
      sideMean m a * (∫ p in rect a b, F p) -
        ∫ p in rect a b, G p * sidePrimitive m a p.1 := by
  have swap (g : Point → ℂ) : (∫ p in rect b a, g p.swap) = ∫ p in rect a b, g p := by
    rw [Measure.volume_eq_prod]; exact setIntegral_prod_swap _ _ _
  rw [← swap (fun p => F p * mode m p.1), ← swap F,
    ← swap (fun p => G p * sidePrimitive m a p.1)]
  exact real_ibp_y b ha m (cf.comp continuous_swap) (cg.comp continuous_swap) fun x y => hd y x

/-- The background on the original real rectangle has only area terms. The
two side means exhibit the exact additional terms at fractional endpoints. -/
theorem real_rectangle_background_identity {a b : ℝ} (ha : 0 < a) (hb : 0 < b) (m n : ℤ)
    {C ψ : Point → ℂ} (hc : ContDiff ℝ 1 C) (hs : ContDiff ℝ 2 ψ) :
    let X := directional (1, 0)
    let Y := directional (0, 1)
    let P (p : Point) := sidePrimitive m a p.1
    let Q (p : Point) := sidePrimitive n b p.2
    let I (g : Point → ℂ) := ∫ p in rect a b, g p
    I (fun p => C p * ψ p * mode n p.2 * mode m p.1) =
      I (fun p => P p * (Y C p * X ψ p + C p * Y (X ψ) p) * Q p) -
      I (fun p => X C p * ψ p * mode n p.2 * P p) -
      sideMean n b * I (fun p => P p * C p * X ψ p) +
      sideMean m a * (sideMean n b * I (fun p => C p * ψ p) -
        I (fun p => (Y C p * ψ p + C p * Y ψ p) * Q p)) := by
  intro X Y P Q I
  have cP : Continuous P := (continuous_sidePrimitive m a).comp continuous_fst
  have cn := (continuous_mode n).comp (continuous_snd (X := ℝ))
  have cx : ContDiff ℝ 1 (X ψ) :=
    (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have cy : ContDiff ℝ 1 (Y ψ) :=
    (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have cxy : Continuous (Y (X ψ)) := (cx.continuous_fderiv one_ne_zero).clm_apply continuous_const
  have ccx : Continuous (X C) := (hc.continuous_fderiv one_ne_zero).clm_apply continuous_const
  have ccy : Continuous (Y C) := (hc.continuous_fderiv one_ne_zero).clm_apply continuous_const
  have h₁ := real_ibp_x ha b m (F := fun p => C p * ψ p * mode n p.2)
    (G := fun p => (X C p * ψ p + C p * X ψ p) * mode n p.2)
    ((hc.continuous.mul hs.continuous).mul cn)
    (((ccx.mul hs.continuous).add (hc.continuous.mul cx.continuous)).mul cn)
    (fun x y => ((hasDerivAt_first hc.differentiable_one x y).mul
      (hasDerivAt_first (hs.differentiable (by norm_num)) x y)).mul_const (mode n y))
  have h₂ := real_ibp_y a hb n (F := fun p => P p * C p * X ψ p)
    (G := fun p => P p * (Y C p * X ψ p + C p * Y (X ψ) p))
    ((cP.mul hc.continuous).mul cx.continuous)
    (cP.mul ((ccy.mul cx.continuous).add (hc.continuous.mul cxy)))
    (fun x y => by
      have h := ((hasDerivAt_second hc.differentiable_one x y).mul
        (hasDerivAt_second cx.differentiable_one x y)).const_mul (P (x, y))
      simpa only [P, Pi.mul_apply, mul_assoc] using h)
  have h₃ := real_ibp_y a hb n (F := fun p => C p * ψ p)
    (G := fun p => Y C p * ψ p + C p * Y ψ p) (hc.continuous.mul hs.continuous)
    ((ccy.mul hs.continuous).add (hc.continuous.mul cy.continuous))
    (fun x y => (hasDerivAt_second hc.differentiable_one x y).mul
      (hasDerivAt_second (hs.differentiable (by norm_num)) x y))
  let A (p : Point) := X C p * ψ p * mode n p.2 * P p
  let B (p : Point) := P p * C p * X ψ p * mode n p.2
  have add : I (fun p => (X C p * ψ p + C p * X ψ p) * mode n p.2 * P p) = I A + I B := by
    have h (p : Point) : (X C p * ψ p + C p * X ψ p) * mode n p.2 * P p = A p + B p := by
      dsimp only [A, B]; ring
    simp_rw [h]
    exact integral_add ((((ccx.mul hs.continuous).mul cn).mul cP).continuousOn.integrableOn_compact
      (isCompact_Icc.prod isCompact_Icc)) ((((cP.mul hc.continuous).mul cx.continuous).mul cn
        ).continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc))
  change I (fun p => C p * ψ p * mode n p.2 * mode m p.1) = sideMean m a *
    I (fun p => C p * ψ p * mode n p.2) - I (fun p =>
      (X C p * ψ p + C p * X ψ p) * mode n p.2 * P p) at h₁
  change I B = sideMean n b * I (fun p => P p * C p * X ψ p) -
    I (fun p => P p * (Y C p * X ψ p + C p * Y (X ψ) p) * Q p) at h₂
  change I (fun p => C p * ψ p * mode n p.2) = sideMean n b * I (fun p => C p * ψ p) -
    I (fun p => (Y C p * ψ p + C p * Y ψ p) * Q p) at h₃
  rw [h₁, add, h₂, h₃]
  dsimp only [A]
  ring

/-- Quantitative control of the additional area terms at fractional endpoints.
Only the average of each first derivative across the perpendicular side appears.
All integrals on the right are on the finite packing rectangle. -/
theorem real_rectangle_background_bound {a b : ℝ} (ha : 0 < a) (hb : 0 < b) {m n : ℤ}
    (hm : m ≠ 0) (hn : n ≠ 0) {C ψ : Point → ℂ} (hc : ContDiff ℝ 1 C) (hs : ContDiff ℝ 2 ψ)
    (hC : ∀ p, ‖C p‖ ≤ 1) (hψ : ∀ p, ‖ψ p‖ ≤ 1) {S : ℝ} (hS : 0 ≤ S)
    (hx : ∀ p, ‖directional (1, 0) ψ p‖ ≤ S) :
    let I (f : Point → ℝ) := ∫ p in rect a b, f p
    let X := directional (1, 0)
    let Y := directional (0, 1)
    let u := 1 / |(m : ℝ)|
    let v := 1 / |(n : ℝ)|
    ‖∫ p in rect a b, C p * ψ p * mode n p.2 * mode m p.1‖ ≤
      4 * u * v * I (fun p => ‖Y C p‖ * S + ‖Y (X ψ) p‖) + 2 * u * I (fun p => ‖X C p‖) +
      2 * u * v / b * I (fun p => ‖X ψ p‖) + u * v +
      2 * u * v / a * I (fun p => ‖Y C p‖ + ‖Y ψ p‖) := by
  intro I X Y u v
  let J (f : Point → ℂ) := ∫ p in rect a b, f p
  let P (p : Point) := sidePrimitive m a p.1
  let Q (p : Point) := sidePrimitive n b p.2
  have hu : 0 ≤ u := by dsimp [u]; positivity
  have hv : 0 ≤ v := by dsimp [v]; positivity
  have hP (p : Point) (hp : p ∈ rect a b) : ‖P p‖ ≤ 2 * u :=
    (norm_sidePrimitive_le hm ha hp.1).trans_eq (by dsimp [u]; ring)
  have hQ (p : Point) (hp : p ∈ rect a b) : ‖Q p‖ ≤ 2 * v :=
    (norm_sidePrimitive_le hn hb hp.2).trans_eq (by dsimp [v]; ring)
  have cp : Continuous P := (continuous_sidePrimitive m a).comp continuous_fst
  have cq : Continuous Q := (continuous_sidePrimitive n b).comp continuous_snd
  have dx : ContDiff ℝ 1 (X ψ) :=
    (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have dy : ContDiff ℝ 1 (Y ψ) :=
    (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have dxy : Continuous (Y (X ψ)) := (dx.continuous_fderiv one_ne_zero).clm_apply continuous_const
  have cx : Continuous (X C) := (hc.continuous_fderiv one_ne_zero).clm_apply continuous_const
  have cy : Continuous (Y C) := (hc.continuous_fderiv one_ne_zero).clm_apply continuous_const
  have dom {F : Point → ℂ} {g : Point → ℝ} {c : ℝ} (cf : Continuous F) (cg : Continuous g)
      (h : ∀ p ∈ rect a b, ‖F p‖ ≤ c * g p) : ‖J F‖ ≤ c * I g := by
    change ‖∫ p in rect a b, F p‖ ≤ c * ∫ p in rect a b, g p
    rw [← integral_const_mul]
    exact (norm_integral_le_integral_norm _).trans (setIntegral_mono_on
      (cf.norm.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc))
      ((cg.const_mul c).continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc))
      (measurableSet_Icc.prod measurableSet_Icc) h)
  have hfirst : ‖J (fun p => P p * (Y C p * X ψ p + C p * Y (X ψ) p) * Q p)‖ ≤
      4 * u * v * I (fun p => ‖Y C p‖ * S + ‖Y (X ψ) p‖) := by
    apply dom ((cp.mul ((cy.mul dx.continuous).add (hc.continuous.mul dxy))).mul cq)
      ((cy.norm.mul_const S).add dxy.norm)
    intro p hp
    simp only [Pi.mul_apply, Pi.add_apply, norm_mul]
    have hd : ‖Y C p * X ψ p + C p * Y (X ψ) p‖ ≤ ‖Y C p‖ * S + ‖Y (X ψ) p‖ :=
      (norm_add_le (Y C p * X ψ p) (C p * Y (X ψ) p)).trans (by
      rw [norm_mul, norm_mul]
      exact add_le_add (mul_le_mul_of_nonneg_left (hx p) (norm_nonneg _))
        (mul_le_of_le_one_left (norm_nonneg _) (hC p)))
    calc
      _ ≤ (2 * u) * (‖Y C p‖ * S + ‖Y (X ψ) p‖) * (2 * v) :=
        mul_le_mul (mul_le_mul (hP p hp) hd (norm_nonneg _) (by positivity)) (hQ p hp)
          (norm_nonneg _) (by positivity)
      _ = _ := by ring
  have hsecond : ‖J (fun p => X C p * ψ p * mode n p.2 * P p)‖ ≤
      2 * u * I (fun p => ‖X C p‖) := by
    apply dom (((cx.mul hs.continuous).mul ((continuous_mode _).comp continuous_snd)).mul cp)
      cx.norm
    intro p hp
    simp only [Pi.mul_apply, Function.comp_apply, norm_mul, norm_mode, mul_one]
    rw [mul_comm (2 * u)]
    exact mul_le_mul (mul_le_of_le_one_right (norm_nonneg _) (hψ p)) (hP p hp)
      (norm_nonneg _) (norm_nonneg _)
  have hthird : ‖J (fun p => P p * C p * X ψ p)‖ ≤ 2 * u * I (fun p => ‖X ψ p‖) := by
    apply dom ((cp.mul hc.continuous).mul dx.continuous) dx.continuous.norm
    intro p hp
    simp only [Pi.mul_apply, norm_mul]
    exact mul_le_mul_of_nonneg_right ((mul_le_of_le_one_right (norm_nonneg _) (hC p)).trans
      (hP p hp)) (norm_nonneg _)
  have hfourth : ‖J (fun p => (Y C p * ψ p + C p * Y ψ p) * Q p)‖ ≤
      2 * v * I (fun p => ‖Y C p‖ + ‖Y ψ p‖) := by
    apply dom (((cy.mul hs.continuous).add (hc.continuous.mul dy.continuous)).mul cq)
      (cy.norm.add dy.continuous.norm)
    intro p hp
    simp only [Pi.mul_apply, Pi.add_apply]
    rw [norm_mul, mul_comm (2 * v)]
    apply mul_le_mul ((norm_add_le ..).trans ?_) (hQ p hp) (norm_nonneg _) (by positivity)
    rw [norm_mul, norm_mul]
    exact add_le_add (mul_le_of_le_one_right (norm_nonneg _) (hψ p))
      (mul_le_of_le_one_left (norm_nonneg _) (hC p))
  have hmass : ‖J (fun p => C p * ψ p)‖ ≤ a * b := by
    have h := norm_setIntegral_le_of_norm_le_const_ae (μ := volume) (s := rect a b)
      (f := fun p => C p * ψ p) (C := 1)
      (by rw [Packing.volume_rect ha.le]; exact ENNReal.ofReal_lt_top)
      (ae_of_all _ fun p => by rw [norm_mul]; exact (mul_le_of_le_one_right
        (norm_nonneg _) (hψ p)).trans (hC p))
    simpa only [one_mul, Measure.real_def, Packing.volume_rect ha.le,
      ENNReal.toReal_ofReal (mul_nonneg ha.le hb.le)] using h
  have hm' : ‖sideMean m a‖ ≤ u / a := (norm_sideMean_le hm ha).trans_eq (by dsimp [u]; ring)
  have hn' : ‖sideMean n b‖ ≤ v / b := (norm_sideMean_le hn hb).trans_eq (by dsimp [v]; ring)
  have iden := real_rectangle_background_identity ha hb m n hc hs
  dsimp only at iden
  rw [iden]
  apply (norm_add_le ..).trans
  apply (add_le_add (norm_sub_le ..) le_rfl).trans
  apply (add_le_add (add_le_add (norm_sub_le ..) le_rfl) le_rfl).trans
  simp only [norm_mul]
  have hm0 : ‖sideMean n b * J (fun p => C p * ψ p)‖ ≤ v / b * (a * b) := by
    rw [norm_mul]
    exact mul_le_mul hn' hmass (norm_nonneg _) (by positivity)
  apply (add_le_add (add_le_add (add_le_add hfirst hsecond)
    (mul_le_mul hn' hthird (norm_nonneg _) (by positivity)))
    (mul_le_mul hm' ((norm_sub_le ..).trans (add_le_add hm0 hfourth))
      (norm_nonneg _) (by positivity))).trans_eq
  generalize I (fun p => ‖Y C p‖ * S + ‖Y (X ψ) p‖) = c
  field_simp [ha.ne', hb.ne']
  ring

end SquarePacking.Fourier
