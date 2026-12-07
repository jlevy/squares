module

public import SquarePacking.Transport.JointFlow
import Mathlib.Analysis.Calculus.ParametricIntervalIntegral
import Mathlib.Analysis.Calculus.Deriv.Prod
import Mathlib.Analysis.Calculus.FDeriv.Partial

/-! # Differentiating the predicted phase along a flow

The rate is in section coordinates and can include the factor $-1/2$ in the
paper. The lift is the integral from the initial time to the endpoint, evaluated
on the trajectory through that endpoint. Its transverse derivative is the
label derivative of the integral divided by the section Jacobian.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory Filter Function
open scoped Topology ENNReal NNReal

namespace SquarePacking.TransverseFlow

variable {v : Point → ℝ} {t₀ : ℝ} (F : TransverseFlow v t₀)

def rateIntegral (g : Point → ℝ) (t l : ℝ) : ℝ := ∫ s in t₀..t, g (F.position s l, s)

def predictedLift (g : Point → ℝ) (p : Point) : ℝ := F.rateIntegral g p.2 (F.label p)

def rateLabelDerivative (g : Point → ℝ) (t l : ℝ) : ℝ :=
  ∫ s in t₀..t, transverseDerivative g (F.position s l, s) * F.jacobian s l

private theorem continuous_rateIntegrand {g : Point → ℝ} (hg : Continuous g) :
    Continuous (fun p : Point => g (F.position p.1 p.2, p.1)) :=
  hg.comp (F.continuous_position.prodMk continuous_fst)

private theorem continuous_rateDerivativeIntegrand {g : Point → ℝ} (hv : ContDiff ℝ 1 v)
    (hg : ContDiff ℝ 1 g) : Continuous (fun p : Point =>
      transverseDerivative g (F.position p.1 p.2, p.1) * F.jacobian p.1 p.2) :=
  (F.continuous_rateIntegrand (continuous_transverseDerivative hg)).mul (F.continuous_jacobian hv)

theorem continuous_rateLabelDerivative {g : Point → ℝ} (hv : ContDiff ℝ 1 v) (hg : ContDiff ℝ 1 g) :
    Continuous (uncurry (F.rateLabelDerivative g)) := by
  apply intervalIntegral.continuous_parametric_intervalIntegral_of_continuous
    (f := fun (p : Point) s => transverseDerivative g (F.position s p.2, s) * F.jacobian s p.2)
    (s := Prod.fst)
  · exact (F.continuous_rateDerivativeIntegrand hv hg).comp
      (continuous_snd.prodMk (continuous_snd.comp continuous_fst))
  · exact continuous_fst

theorem hasDerivAt_rateIntegral_label {g : Point → ℝ} (hv : ContDiff ℝ 1 v) (hg : ContDiff ℝ 1 g)
    (t l : ℝ) : HasDerivAt (F.rateIntegral g t) (F.rateLabelDerivative g t l) l := by
  let h (l s : ℝ) := g (F.position s l, s)
  let k (l s : ℝ) := transverseDerivative g (F.position s l, s) * F.jacobian s l
  have hc : Continuous (uncurry h) :=
    (F.continuous_rateIntegrand hg.continuous).comp continuous_swap
  have hd : Continuous (uncurry k) := (F.continuous_rateDerivativeIntegrand hv hg).comp
    continuous_swap
  let J := Icc (l - 1) (l + 1)
  obtain ⟨B, hB⟩ := (isCompact_Icc (a := l - 1) (b := l + 1)).prod
    (isCompact_uIcc (a := t₀) (b := t)) |>.bddAbove_image hd.norm.continuousOn
  apply (intervalIntegral.hasDerivAt_integral_of_dominated_loc_of_deriv_le (F := h) (F' := k)
    (bound := fun _ => B) (Icc_mem_nhds (by linarith : l - 1 < l) (by linarith : l < l + 1))
    (.of_forall fun a => (hc.comp (continuous_const.prodMk continuous_id)).aestronglyMeasurable)
    ((hc.comp (continuous_const.prodMk continuous_id)).intervalIntegrable ..)
    ((hd.comp (continuous_const.prodMk continuous_id)).aestronglyMeasurable)
    (.of_forall fun s hs a ha => hB (mem_image_of_mem _ (show (a, s) ∈ J ×ˢ uIcc t₀ t from
      ⟨ha, uIoc_subset_uIcc hs⟩))) intervalIntegrable_const ?_).2
  refine .of_forall fun s _ a _ => ?_
  have hpath : HasDerivAt (fun x => (F.position s x, s)) (F.jacobian s a, 0) a :=
    HasDerivAt.prodMk (F.hasDerivAt_position hv s a) (hasDerivAt_const a s)
  have h' := (hg.differentiable one_ne_zero (F.position s a, s)).hasFDerivAt.comp_hasDerivAt a hpath
  have he : (F.jacobian s a, (0 : ℝ)) = F.jacobian s a • ((1, 0) : Point) := by simp
  rw [he, map_smul, smul_eq_mul, mul_comm] at h'
  exact h'

theorem hasDerivAt_rateIntegral_time {g : Point → ℝ} (hg : Continuous g) (t l : ℝ) :
    HasDerivAt (fun s => F.rateIntegral g s l) (g (F.position t l, t)) t := by
  have hc : Continuous (fun s => g (F.position s l, s)) :=
    hg.comp ((F.continuous_trajectory l).prodMk continuous_id)
  exact intervalIntegral.integral_hasDerivAt_right (hc.intervalIntegrable ..)
    hc.aestronglyMeasurable.stronglyMeasurableAtFilter hc.continuousAt

/-- Differential of the lift. Its two summands are the endpoint time and the incoming label. -/
theorem hasFDerivAt_predictedLift {g : Point → ℝ} (hv : ContDiff ℝ 1 v) (hg : ContDiff ℝ 1 g)
    (p : Point) : HasFDerivAt (F.predictedLift g)
      ((ContinuousLinearMap.toSpanSingleton ℝ (g p)).comp (ContinuousLinearMap.snd ℝ ℝ ℝ) +
       (ContinuousLinearMap.toSpanSingleton ℝ (F.rateLabelDerivative g p.2 (F.label p))).comp
         (inverseLabelDifferential (-v p) (F.jacobian p.2 (F.label p)))) p := by
  let u := (p.2, F.label p)
  have hD := hasStrictFDerivAt_uncurry_coprod (u := u) (f := F.rateIntegral g)
    (f₁ := fun t l => ContinuousLinearMap.toSpanSingleton ℝ (g (F.position t l, t)))
    (f₂ := fun t l => ContinuousLinearMap.toSpanSingleton ℝ (F.rateLabelDerivative g t l))
    (.of_forall fun z => (F.hasDerivAt_rateIntegral_time hg.continuous z.1 z.2).hasFDerivAt)
    (.of_forall fun z => (F.hasDerivAt_rateIntegral_label hv hg z.1 z.2).hasFDerivAt)
    ((ContinuousLinearMap.toSpanSingletonCLE.continuous.comp
      (F.continuous_rateIntegrand hg.continuous)).continuousAt)
    ((ContinuousLinearMap.toSpanSingletonCLE.continuous.comp
      (F.continuous_rateLabelDerivative hv hg)).continuousAt)
  have h := hD.hasFDerivAt.comp p (hasFDerivAt_snd.prodMk (F.hasFDerivAt_label hv p))
  convert h using 1
  · rfl
  · apply ContinuousLinearMap.ext
    intro z
    change z.2 * g p + _ = z.2 * g (F.position p.2 (F.label p), p.2) + _
    rw [F.position_label]
    rfl

/-- The physical transport equation and the transverse derivative formula of §4. -/
theorem predictedLift_partials {g : Point → ℝ} (hv : ContDiff ℝ 1 v) (hg : ContDiff ℝ 1 g)
    (p : Point) :
    transverseDerivative (F.predictedLift g) p =
      F.rateLabelDerivative g p.2 (F.label p) / F.jacobian p.2 (F.label p) ∧
    fderiv ℝ (F.predictedLift g) p (0, 1) + v p * transverseDerivative (F.predictedLift g) p =
      g p := by
  simp [transverseDerivative, (F.hasFDerivAt_predictedLift hv hg p).fderiv,
    inverseLabelDifferential, div_eq_mul_inv, mul_comm]
  ring

theorem weighted_transverse_derivative_le {g : Point → ℝ} (hv : ContDiff ℝ 1 v)
    (hg : ContDiff ℝ 1 g) (t l : ℝ) :
    ENNReal.ofReal (F.jacobian t l) *
        ENNReal.ofReal |transverseDerivative (F.predictedLift g) (F.position t l, t)| ≤
      F.weightedCost (fun p => ENNReal.ofReal |transverseDerivative g p|) l := by
  rw [(F.predictedLift_partials hv hg _).1, F.label_position, ← ENNReal.ofReal_mul
    (F.jacobian_pos ..).le, abs_div, abs_of_pos (F.jacobian_pos ..)]
  change ENNReal.ofReal (F.jacobian t l * (|F.rateLabelDerivative g t l| / F.jacobian t l)) ≤ _
  rw [show F.jacobian t l * (|F.rateLabelDerivative g t l| / F.jacobian t l) =
    |F.rateLabelDerivative g t l| by field_simp [(F.jacobian_pos t l).ne']]
  rw [rateLabelDerivative, ← Real.norm_eq_abs, intervalIntegral.norm_integral_eq_norm_integral_uIoc,
    ofReal_norm]
  apply (eNorm_integral_le_lintegral_eNorm _).trans ((lintegral_mono_set (subset_univ _)).trans ?_)
  rw [Measure.restrict_univ]
  apply lintegral_mono fun s => ?_
  rw [Real.eNorm_eq_ofReal_abs, abs_mul, abs_of_pos (F.jacobian_pos s l),
    ENNReal.ofReal_mul (abs_nonneg _), mul_comm]

/-- The transverse variation on each section is bounded by that of the rate on the plane. -/
theorem lintegral_transverse_predictedLift_le {g : Point → ℝ} (hv : ContDiff ℝ 1 v)
    (hg : ContDiff ℝ 1 g) (t : ℝ) :
    ∫⁻ x, ENNReal.ofReal |transverseDerivative (F.predictedLift g) (x, t)| ≤
      ∫⁻ p, ENNReal.ofReal |transverseDerivative g p| := by
  rw [← F.lintegral_section hv t (fun x => ENNReal.ofReal
    |transverseDerivative (F.predictedLift g) (x, t)|)]
  exact (lintegral_mono (F.weighted_transverse_derivative_le hv hg t)).trans_eq
    (F.lintegral_weightedCost hv (continuous_transverseDerivative hg).abs.measurable.ennreal_ofReal)

theorem continuous_transverse_predictedLift {g : Point → ℝ} (hv : ContDiff ℝ 1 v)
    (hg : ContDiff ℝ 1 g) : Continuous (transverseDerivative (F.predictedLift g)) := by
  have hl := continuous_iff_continuousAt.mpr fun p => (F.hasFDerivAt_label hv p).continuousAt
  exact (((F.continuous_rateLabelDerivative hv hg).comp (continuous_snd.prodMk hl)).div
    ((F.continuous_jacobian hv).comp (continuous_snd.prodMk hl))
      fun p => (F.jacobian_pos ..).ne').congr fun p => (F.predictedLift_partials hv hg p).1.symm

/-- The time derivative is integrable in terms of the rate and a sectionwise velocity envelope. -/
theorem lintegral_time_predictedLift_le {g : Point → ℝ} (hv : ContDiff ℝ 1 v) (hg : ContDiff ℝ 1 g)
    {M : ℝ → ℝ≥0∞} (hM : Measurable M) (hb : ∀ p, ENNReal.ofReal |v p| ≤ M p.2) :
    ∫⁻ p, ENNReal.ofReal |fderiv ℝ (F.predictedLift g) p (0, 1)| ≤
      (∫⁻ p, ENNReal.ofReal |g p|) +
        (∫⁻ s, M s) * ∫⁻ p, ENNReal.ofReal |transverseDerivative g p| := by
  let X (p : Point) := ENNReal.ofReal |transverseDerivative (F.predictedLift g) p|
  have hmX : Measurable X :=
    (F.continuous_transverse_predictedLift hv hg).abs.measurable.ennreal_ofReal
  calc
    _ ≤ ∫⁻ p, ENNReal.ofReal |g p| + M p.2 * X p := by
      apply lintegral_mono fun p => ?_
      have hp := (F.predictedLift_partials hv hg p).2
      rw [eq_sub_iff_add_eq.mpr hp]
      refine (ENNReal.ofReal_le_ofReal (abs_sub _ _)).trans ?_
      rw [ENNReal.ofReal_add (abs_nonneg _) (abs_nonneg _), abs_mul,
        ENNReal.ofReal_mul (abs_nonneg _)]
      exact add_le_add le_rfl (mul_le_mul_left (hb p) _)
    _ = (∫⁻ p, ENNReal.ofReal |g p|) + ∫⁻ s, M s * ∫⁻ x, X (x, s) := by
      rw [lintegral_add_left (f := fun p => ENNReal.ofReal |g p|)
        hg.continuous.abs.measurable.ennreal_ofReal]
      congr 1
      rw [Measure.volume_eq_prod, lintegral_prod_symm (fun p : Point => M p.2 * X p)
        ((hM.comp measurable_snd).mul hmX).aemeasurable]
      exact lintegral_congr fun s => lintegral_const_mul (M s) (f := fun x => X (x, s))
        (hmX.comp (measurable_id.prodMk measurable_const))
    _ ≤ _ := by
      rw [← lintegral_mul_const _ hM]
      exact add_le_add le_rfl (lintegral_mono fun s =>
        mul_le_mul_right (F.lintegral_transverse_predictedLift_le hv hg s) _)

/-- Global product estimate for the actual transverse derivatives of the two integral lifts. -/
theorem lintegral_transverse_predictedLift_product {f gv gh : Point → ℝ} {tv th : ℝ}
    (V : TransverseFlow (fun p => -f p) tv) (H : TransverseFlow (fun p => f p.swap) th)
    (hf : ContDiff ℝ 1 f) (hgv : ContDiff ℝ 1 gv) (hgh : ContDiff ℝ 1 gh)
    {k : ℝ≥0} (hk : k < 1) (hb : ∀ p, ‖f p‖ ≤ k) :
    (∫⁻ p, ENNReal.ofReal |transverseDerivative (V.predictedLift gv) p| *
      ENNReal.ofReal |transverseDerivative (H.predictedLift gh) p.swap|) ≤
    (∫⁻ p, ENNReal.ofReal |transverseDerivative gv p|) *
      ∫⁻ p, ENNReal.ofReal |transverseDerivative gh p| := by
  have hh : ContDiff ℝ 1 (fun p : Point => f p.swap) :=
    hf.comp (ContinuousLinearEquiv.prodComm ℝ ℝ ℝ).contDiff
  have mv := (continuous_transverseDerivative hgv).abs.measurable.ennreal_ofReal
  have mh := (continuous_transverseDerivative hgh).abs.measurable.ennreal_ofReal
  rw [← V.lintegral_weightedCost hf.neg mv, ← H.lintegral_weightedCost hh mh]
  apply V.lintegral_weighted_product_le H hf hk hb (V.measurable_weightedCost hf.neg mv)
    (H.measurable_weightedCost hh mh)
  · intro p
    simpa only [V.position_label] using
      V.weighted_transverse_derivative_le hf.neg hgv p.2 (V.label p)
  · rintro ⟨x, y⟩
    have he : H.position x (H.label (y, x)) = y := H.position_label (y, x)
    change ENNReal.ofReal (H.jacobian x (H.label (y, x))) *
      ENNReal.ofReal |transverseDerivative (H.predictedLift gh) (y, x)| ≤
      H.weightedCost (fun p => ENNReal.ofReal |transverseDerivative gh p|) (H.label (y, x))
    simpa only [he] using H.weighted_transverse_derivative_le hh hgh x (H.label (y, x))

end SquarePacking.TransverseFlow
