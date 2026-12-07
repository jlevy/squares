module

public import SquarePacking.Transport.FlowDerivativeBounds
public import SquarePacking.Fourier.MixedDerivative
public import SquarePacking.Transport.SmoothPrediction

/-! # Integral estimates for the terms of the mixed phase derivative

All integrals are on the macroscopic plane. The transverse derivatives of a
predicted lift are measured on lines before they are paired with the velocity
or the secant field.
-/

@[expose] public section
noncomputable section

open MeasureTheory
open scoped ENNReal

namespace SquarePacking

/-- A sectionwise bound for a weight can be paired with a uniform line integral. -/
theorem TransportDirection.section_product_le (d : TransportDirection) {w q : Point → ℝ≥0∞}
    {m : ℝ → ℝ≥0∞} {Q : ℝ≥0∞} (hm : Measurable m) (hq : Measurable q)
    (hw : ∀ p : Point, w (d.physical p) ≤ m p.2)
    (hQ : ∀ y, (∫⁻ x : ℝ, q (d.physical (x, y))) ≤ Q) :
    (∫⁻ p, w p * q p) ≤ (∫⁻ y, m y) * Q := by
  rw [← d.lintegral_physical (fun p => w p * q p)]
  apply (lintegral_mono fun p => mul_le_mul_left (hw p) _).trans
  rw [Measure.volume_eq_prod, lintegral_prod_symm
    (fun p : Point => m p.2 * q (d.physical p))
    ((hm.comp measurable_snd).mul (hq.comp d.physical.continuous.measurable)).aemeasurable,
    ← lintegral_mul_const _ hm]
  refine lintegral_mono fun y => ?_
  rw [lintegral_const_mul (m y) (f := fun x : ℝ => q (d.physical (x, y)))
    ((hq.comp d.physical.continuous.measurable).comp
    (measurable_id.prodMk measurable_const))]
  exact mul_le_mul_right (hQ y) _

/-- The actual transverse derivative at a point in physical coordinate order. -/
def TransportDirection.transverseLift (d : TransportDirection) {f : Point → ℝ} {s : ℝ}
    (F : TransverseFlow (d.sectionVelocity f) s) (H : Point → ℝ) (p : Point) : ℝ :=
  transverseDerivative (F.predictedLift (d.sectionRate H)) (d.physical.symm p)

theorem TransportDirection.continuous_transverseLift (d : TransportDirection) {f H : Point → ℝ}
    {s : ℝ} (F : TransverseFlow (d.sectionVelocity f) s)
    (cf : ContDiff ℝ 1 f) (cH : ContDiff ℝ 1 H) : Continuous (d.transverseLift F H) := by
  have hv : ContDiff ℝ 1 (d.sectionVelocity f) := by
    cases d with
    | vertical => exact cf.neg
    | horizontal => exact cf.comp (ContinuousLinearEquiv.prodComm ℝ ℝ ℝ).contDiff
  exact (F.continuous_transverse_predictedLift hv
    ((cH.comp d.physical.toContinuousLinearEquiv.contDiff).neg.div_const 2)).comp
      d.physical.symm.continuous

/-- Plane integrals of the six products occurring in the mixed derivative.
The last two estimates hold separately in both directions. -/
theorem mixed_lift_product_integrals {C E R : ℝ} {G f H : Point → ℝ}
    (bounds : RescaledFieldBounds C E R G f H) (hC : 0 ≤ C) (hE : 0 < E) (hR : 0 ≤ R)
    (hsmall : 2 * R / E ≤ 1 / 2) (cG : Continuous G) (kG : HasCompactSupport G)
    (cf : ContDiff ℝ 1 f) (kf : HasCompactSupport f) (cH : ContDiff ℝ 1 H)
    (kH : HasCompactSupport H) (s : TransportDirection → ℝ)
    (F : (d : TransportDirection) → TransverseFlow (d.sectionVelocity f) (s d)) :
    let U := fun d : TransportDirection => d.transverseLift (F d) H
    (∫⁻ p, ENNReal.ofReal (H p ^ 2)) ≤ ENNReal.ofReal (8 * R ^ 2 * C) ∧
    (∫⁻ p, ENNReal.ofReal |U .vertical p| * ENNReal.ofReal |U .horizontal p|) ≤
      ENNReal.ofReal ((C * R) ^ 2) ∧
    ∀ d, (∫⁻ p, ENNReal.ofReal (H p) * ENNReal.ofReal |U d p|) ≤
      ENNReal.ofReal ((4 * R * C) * (C * R)) ∧
      (∫⁻ p, ENNReal.ofReal |f p| * ENNReal.ofReal |U d p|) ≤
        ENNReal.ofReal ((C / E) * (C * R)) := by
  intro U
  obtain ⟨hline, _, hprod⟩ :=
    predictedLift_derivative_bounds bounds hC hE hR hsmall cf kf cH kH s F
  have hn (p : Point) := (bounds.secant_cap p).1
  refine ⟨?_, hprod, ?_⟩
  · calc
      _ ≤ ∫⁻ p, ENNReal.ofReal (8 * R ^ 2) * ENNReal.ofReal (H p) := by
        apply lintegral_mono fun p => ?_
        rw [← ENNReal.ofReal_mul (by positivity), sq]
        exact ENNReal.ofReal_le_ofReal
          (mul_le_mul_of_nonneg_right (bounds.secant_cap p).2.1 (hn p))
      _ ≤ _ := by
        rw [lintegral_const_mul _ cH.continuous.measurable.ennreal_ofReal,
          ← ofReal_integral_eq_lintegral_ofReal (cH.continuous.integrable_of_hasCompactSupport kH)
            (ae_of_all _ hn), ENNReal.ofReal_mul (show 0 ≤ 8 * R ^ 2 by positivity)]
        exact mul_le_mul_right (ENNReal.ofReal_le_ofReal bounds.secant_mass) _
  · intro d
    have hq := (d.continuous_transverseLift (F d) cf cH).abs.measurable.ennreal_ofReal
    have hQ (y : ℝ) : (∫⁻ x : ℝ, ENNReal.ofReal |U d (d.physical (x, y))|) ≤
        ENNReal.ofReal (C * R) := by
      simpa only [U, TransportDirection.transverseLift, d.physical.symm_apply_apply] using hline d y
    obtain ⟨iG, bG, iv, bv⟩ := bounds.projection d
    have hmG := d.sectionSup_properties cG kG
    have hmf := d.sectionSup_properties cf.continuous kf
    constructor
    · let m (y : ℝ) := ENNReal.ofReal (4 * R * d.sectionSup G y)
      have hm : Measurable m := (measurable_const.mul hmG.1).ennreal_ofReal
      have hp (p : Point) : ENNReal.ofReal (H (d.physical p)) ≤ m p.2 := by
        apply ENNReal.ofReal_le_ofReal
        exact (bounds.secant_cap _).2.2.trans (mul_le_mul_of_nonneg_left
          ((le_abs_self _).trans (hmG.2.1 p)) (by positivity))
      apply (d.section_product_le hm hq hp hQ).trans
      rw [← ofReal_integral_eq_lintegral_ofReal (iG.const_mul (4 * R))
        (ae_of_all _ fun y => mul_nonneg (by positivity) (hmG.2.2 y)), integral_const_mul,
        ENNReal.ofReal_mul (mul_nonneg (by positivity) hC)]
      exact mul_le_mul_left (ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_left bG
        (by positivity))) _
    · apply (d.section_product_le hmf.1.ennreal_ofReal hq
        (fun p => ENNReal.ofReal_le_ofReal (hmf.2.1 p)) hQ).trans
      rw [← ofReal_integral_eq_lintegral_ofReal iv (ae_of_all _ hmf.2.2),
        ENNReal.ofReal_mul (div_nonneg hC hE.le)]
      exact mul_le_mul_left (ENNReal.ofReal_le_ofReal bv) _

namespace Fourier

private structure NormBound (F : Point → ℂ) (a : ℝ) : Prop where
  measurable : Measurable F
  nonneg : 0 ≤ a
  mass : (∫⁻ p, ‖F p‖ₑ) ≤ ENNReal.ofReal a

private theorem NormBound.add {F G : Point → ℂ} {a b : ℝ}
    (hF : NormBound F a) (hG : NormBound G b) :
    NormBound (fun p => F p + G p) (a + b) := by
  refine ⟨hF.measurable.add hG.measurable, add_nonneg hF.nonneg hG.nonneg,
    (lintegral_mono fun p => eNorm_add_le (F p) (G p)).trans ?_⟩
  rw [lintegral_add_left hF.measurable.eNorm, ENNReal.ofReal_add hF.nonneg hG.nonneg]
  exact add_le_add hF.mass hG.mass

private theorem NormBound.weight {F w : Point → ℂ} {a b : ℝ}
    (hF : NormBound F a) (hw : Measurable w) (hb : 0 ≤ b) (hle : ∀ p, ‖w p‖ ≤ b) :
    NormBound (fun p => w p * F p) (b * a) := by
  refine ⟨hw.mul hF.measurable, mul_nonneg hb hF.nonneg,
    (lintegral_mono (g := fun p => ENNReal.ofReal b * ‖F p‖ₑ) fun p => ?_).trans ?_⟩
  · rw [← ofReal_norm, norm_mul, ENNReal.ofReal_mul (norm_nonneg _), ofReal_norm (F p)]
    exact mul_le_mul_left (ENNReal.ofReal_le_ofReal (hle p)) _
  · rw [lintegral_const_mul _ hF.measurable.eNorm, ENNReal.ofReal_mul hb]
    exact mul_le_mul_right hF.mass _

private theorem NormBound.scale {F : Point → ℂ} {a : ℝ} (hF : NormBound F a) (z : ℂ) :
    NormBound (fun p => z * F p) (‖z‖ * a) :=
  hF.weight measurable_const (norm_nonneg z) (fun _ => le_rfl)

private theorem NormBound.phase {F e : Point → ℂ} {a : ℝ} (hF : NormBound F a)
    (he : Measurable e) (hunit : ∀ p, ‖e p‖ ≤ 1) : NormBound (fun p => e p * F p) a := by
  simpa only [one_mul] using hF.weight he zero_le_one hunit

private theorem product_norm_bound {u v a b : Point → ℝ} {K : ℝ}
    (cu : Continuous u) (cv : Continuous v) (hK : 0 ≤ K)
    (hu : ∀ p, |u p| ≤ a p) (hv : ∀ p, |v p| ≤ b p)
    (h : (∫⁻ p, ENNReal.ofReal (a p) * ENNReal.ofReal (b p)) ≤ ENNReal.ofReal K) :
    NormBound (fun p => (u p : ℂ) * (v p : ℂ)) K := by
  refine ⟨(Complex.continuous_ofReal.comp cu).measurable.mul
    (Complex.continuous_ofReal.comp cv).measurable, hK, (lintegral_mono fun p => ?_).trans h⟩
  simp only [← ofReal_norm, norm_mul, Complex.norm_real, Real.norm_eq_abs,
    ENNReal.ofReal_mul (abs_nonneg _)]
  exact mul_le_mul (ENNReal.ofReal_le_ofReal (hu p)) (ENNReal.ofReal_le_ofReal (hv p)) bot_le bot_le

private theorem rate_partial_bound {H : Point → ℝ} {B : ℝ} (cH : ContDiff ℝ 1 H)
    (kH : HasCompactSupport H) (hB : 0 ≤ B) (hV : (∫ p, ‖physicalGradient H p‖) ≤ B)
    (v : Point) (hv : ∀ p, |fderiv ℝ H p v| ≤ ‖physicalGradient H p‖) :
    let r (p : Point) := -H p / 2
    NormBound (fun p => (fderiv ℝ r p v : ℂ)) B := by
  intro r
  have cr : ContDiff ℝ 1 r := cH.neg.div_const 2
  have cm := cr.continuous_fderiv (by simp)
  refine ⟨(Complex.continuous_ofReal.comp (cm.clm_apply continuous_const)).measurable, hB,
    (lintegral_mono (g := fun p => ENNReal.ofReal ‖physicalGradient H p‖) fun p => ?_).trans ?_⟩
  · rw [← ofReal_norm, Complex.norm_real, Real.norm_eq_abs]
    apply ENNReal.ofReal_le_ofReal
    have hr : r = fun p => -(1 / 2 : ℝ) * H p := by funext p; dsimp only [r]; ring
    rw [hr, ((cH.differentiable_one p).hasFDerivAt.const_mul _).fderiv]
    change |-(1 / 2 : ℝ) * fderiv ℝ H p v| ≤ _
    rw [abs_mul, abs_neg, abs_of_pos (by norm_num : 0 < (1 / 2 : ℝ))]
    linarith [hv p, abs_nonneg (fderiv ℝ H p v)]
  · rw [← ofReal_integral_eq_lintegral_ofReal (integrable_gradient cH kH)
      (ae_of_all _ fun _ => norm_nonneg _)]
    exact ENNReal.ofReal_le_ofReal hV

/-- The global remainder and divergence coefficient bounds of §5 for the two
actual integral lifts. The phase multiplier can be any measurable function of
modulus at most one, in particular the unit complex exponential of the lifts. -/
theorem mixed_phase_coefficient_bounds {C E R : ℝ} {G f H : Point → ℝ}
    (bounds : RescaledFieldBounds C E R G f H) (hC : 0 ≤ C) (hE : 0 < E) (hR : 0 ≤ R)
    (hsmall : 2 * R / E ≤ 1 / 2) (cG : Continuous G) (kG : HasCompactSupport G)
    (cf : ContDiff ℝ 1 f) (kf : HasCompactSupport f) (cH : ContDiff ℝ 1 H)
    (kH : HasCompactSupport H) (s : TransportDirection → ℝ)
    (F : (d : TransportDirection) → TransverseFlow (d.sectionVelocity f) (s d))
    (c m n : ℂ) {e : Point → ℂ} (he : Measurable e) (hunit : ∀ p, ‖e p‖ ≤ 1) :
    let U := TransportDirection.horizontal.transverseLift (F .horizontal) H
    let V := TransportDirection.vertical.transverseLift (F .vertical) H
    let r (p : Point) := -H p / 2
    let L (p : Point) := mixedPhaseRemainder c m n (e p) (r p) (f p) (U p) (V p)
      (fderiv ℝ r p (1, 0)) (fderiv ℝ r p (0, 1))
    let Dx (p : Point) := c * n * ((f p : ℂ) * V p * e p)
    let Dy (p : Point) := (-c * m) * ((f p : ℂ) * U p * e p)
    (∫⁻ p, ‖L p‖ₑ) ≤ ENNReal.ofReal
      (‖c‖ * (‖m‖ + ‖n‖) * C * R + ‖c‖ ^ 2 * R ^ 2 *
        ((8 * C + 2 * C ^ 2) * ‖m‖ * ‖n‖ + 4 * C ^ 2 * (‖m‖ ^ 2 + ‖n‖ ^ 2))) ∧
    (∫⁻ p, ‖Dx p‖ₑ) + (∫⁻ p, ‖Dy p‖ₑ) ≤
      ENNReal.ofReal (‖c‖ * (‖m‖ + ‖n‖) * C ^ 2 * R / E) := by
  intro U V r L Dx Dy
  obtain ⟨hHsq, hUV, hdir⟩ := mixed_lift_product_integrals bounds hC hE hR hsmall
    cG kG cf kf cH kH s F
  let W (d : TransportDirection) := d.transverseLift (F d) H
  have cw (d : TransportDirection) : Continuous (W d) := d.continuous_transverseLift (F d) cf cH
  have hn (p : Point) := (bounds.secant_cap p).1
  have hr (p : Point) : |r p| ≤ H p := by
    simp only [r, abs_div, abs_neg, abs_of_nonneg (hn p)]
    linarith [hn p]
  have cr : Continuous r := cH.continuous.neg.div_const 2
  have hrr := product_norm_bound cr cr (show 0 ≤ 8 * R ^ 2 * C by positivity) hr hr (by
    simpa only [← ENNReal.ofReal_mul (hn _), ← sq] using hHsq)
  have hrw (d : TransportDirection) := product_norm_bound cr (cw d)
    (show 0 ≤ (4 * R * C) * (C * R) by positivity) hr (fun _ => le_rfl) (hdir d).1
  have hfw (d : TransportDirection) := product_norm_bound cf.continuous (cw d)
    (show 0 ≤ (C / E) * (C * R) by positivity) (fun _ => le_rfl) (fun _ => le_rfl) (hdir d).2
  have hvu := product_norm_bound (cw .vertical) (cw .horizontal)
    (show 0 ≤ (C * R) ^ 2 by positivity) (fun _ => le_rfl) (fun _ => le_rfl) hUV
  have rx := rate_partial_bound cH kH (mul_nonneg hC hR) bounds.secant_variation (1, 0)
    (fun p => Complex.abs_re_le_norm (physicalGradient H p))
  have ry := rate_partial_bound cH kH (mul_nonneg hC hR) bounds.secant_variation (0, 1)
    (fun p => Complex.abs_im_le_norm (physicalGradient H p))
  let a (p : Point) := 1 + (f p : ℂ) ^ 2
  have ha : Measurable a :=
    measurable_const.add ((Complex.continuous_ofReal.comp cf.continuous).measurable.pow_const 2)
  have ha₂ (p : Point) : ‖a p‖ ≤ 2 := by
    calc
      _ ≤ ‖(1 : ℂ)‖ + ‖(f p : ℂ) ^ 2‖ := norm_add_le _ _
      _ = 1 + |f p| ^ 2 := by simp [Real.norm_eq_abs]
      _ ≤ 1 + (1 : ℝ) ^ 2 := by
        gcongr
        linarith [(bounds.velocity_cap p).trans hsmall]
      _ = _ := by norm_num
  have hlin := (ry.scale m).add (rx.scale n)
  have hquad := (((hrr.scale (m * n)).add ((hrw .horizontal).scale (m ^ 2))).add
    ((hrw .vertical).scale (n ^ 2))).add ((hvu.weight ha (by norm_num) ha₂).scale (m * n))
  have hL := (((hlin.scale c).add (hquad.scale (c ^ 2))).phase he hunit).mass
  have hx := (((hfw .vertical).scale (c * n)).phase he hunit)
  have hy := (((hfw .horizontal).scale (-c * m)).phase he hunit)
  constructor
  · apply le_trans (b := (∫⁻ p, _)) _ (hL.trans_eq ?_)
    · exact le_of_eq (lintegral_congr fun p => by
        congr 1
        dsimp only [L, U, V, W, a, r, mixedPhaseRemainder]
        ring)
    · congr 1
      simp only [norm_mul, norm_pow]
      ring
  · apply le_trans _ ((add_le_add hx.mass hy.mass).trans_eq ?_)
    · exact add_le_add (le_of_eq (lintegral_congr fun p => by
        congr 1
        dsimp only [Dx, V, W]
        ring)) (le_of_eq (lintegral_congr fun p => by
        congr 1
        dsimp only [Dy, U, W]
        ring))
    · rw [← ENNReal.ofReal_add hx.nonneg hy.nonneg]
      congr 1
      simp only [norm_mul, norm_neg]
      ring

end Fourier

end SquarePacking
