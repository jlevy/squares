module

public import SquarePacking.Transport.FlowJacobian
public import SquarePacking.Transport.Basic
import Mathlib.Analysis.Calculus.Deriv.Prod
import Mathlib.Analysis.Calculus.FDeriv.Partial
import Mathlib.Analysis.Calculus.InverseFunctionTheorem.FDeriv

/-! # Inverse labels and section distortion

The inverse label differential controls flux across a lateral edge. Integrating
the time derivative of the section Jacobian bounds the distortion of arbitrary
measurable label sets, including sets on which the trajectories have stopped.
-/

@[expose] public section
noncomputable section

open Function MeasureTheory Set Filter
open scoped ENNReal Topology Interval

namespace SquarePacking.TransverseFlow

private def sectionDifferential (J v : ℝ) (hJ : J ≠ 0) : Point ≃L[ℝ] Point where
  toFun q := (q.1 * J + q.2 * v, q.2)
  invFun p := (J⁻¹ * (p.1 - v * p.2), p.2)
  left_inv q := Prod.ext (by dsimp; field_simp; ring) rfl
  right_inv p := Prod.ext (by dsimp; field_simp; ring) rfl
  map_add' q r := Prod.ext (by dsimp; ring) rfl
  map_smul' c q := Prod.ext (by simp; ring) rfl
  continuous_toFun := by fun_prop
  continuous_invFun := by fun_prop

variable {b : Point → ℝ} {t₀ : ℝ} (F : TransverseFlow b t₀)

/-- In physical coordinates the inverse label has gradient $(1,-b)/J$. -/
theorem hasFDerivAt_label (hb : ContDiff ℝ 1 b) (p : Point) :
    HasFDerivAt F.label (inverseLabelDifferential (-b p) (F.jacobian p.2 (F.label p))) p := by
  let G (q : Point) : Point := (F.position q.2 q.1, q.2)
  let H (z : Point) : Point := (F.label z, z.2)
  let q := H p
  have hq : G q = p := Prod.ext (F.position_label p) rfl
  let J := F.jacobian q.2 q.1
  let A := sectionDifferential J (b (G q)) (F.jacobian_pos ..).ne'
  have hpos : Continuous (fun u : Point => F.position u.2 u.1) :=
    F.continuous_position.comp continuous_swap
  have hG : Continuous G := hpos.prodMk continuous_snd
  have hD := hasStrictFDerivAt_uncurry_coprod (u := q)
    (f := fun l t => F.position t l)
    (f₁ := fun l t => ContinuousLinearMap.toSpanSingleton ℝ (F.jacobian t l))
    (f₂ := fun l t => ContinuousLinearMap.toSpanSingleton ℝ (b (G (l, t))))
    (.of_forall fun u => (F.hasDerivAt_position hb u.2 u.1).hasFDerivAt)
    (.of_forall fun u => (F.velocity u.2 u.1).hasFDerivAt)
    ((ContinuousLinearMap.toSpanSingletonCLE.continuous.comp
      ((F.continuous_jacobian hb).comp continuous_swap)).continuousAt)
    ((ContinuousLinearMap.toSpanSingletonCLE.continuous.comp (hb.continuous.comp hG)).continuousAt)
  have hA : HasStrictFDerivAt G (A : Point →L[ℝ] Point) q :=
    hD.prodMk hasStrictFDerivAt_snd
  have hInv := hA.to_local_left_inverse (g := H)
    (.of_forall fun u => Prod.ext (F.label_position u.2 u.1) rfl)
  have hL := (hasFDerivAt_fst.comp (G q) hInv.hasFDerivAt)
  rw [hq] at hL
  change HasFDerivAt F.label _ p at hL
  convert hL using 1
  apply ContinuousLinearMap.ext
  intro z
  change (F.jacobian p.2 (F.label p))⁻¹ * (z.1 + -b p * z.2) = J⁻¹ * (z.1 - b (G q) * z.2)
  rw [hq, neg_mul, ← sub_eq_add_neg]

/-- The one-dimensional change of variables on a whole time section. -/
theorem lintegral_section (hb : ContDiff ℝ 1 b) (s : ℝ) (g : ℝ → ℝ≥0∞) :
    (∫⁻ l, ENNReal.ofReal (F.jacobian s l) * g (F.position s l)) = ∫⁻ x, g x := by
  have h := lintegral_image_eq_lintegral_abs_deriv_mul (f := F.position s)
    (f' := F.jacobian s) MeasurableSet.univ
    (fun l _ => (F.hasDerivAt_position hb s l).hasDerivWithinAt) (F.bijective s).injective.injOn g
  simpa only [image_univ, (F.bijective s).surjective.range_eq, Measure.restrict_univ,
    abs_of_pos (F.jacobian_pos s _)] using h.symm

/-- Cost over a whole trajectory, weighted by its transverse Jacobian. -/
def weightedCost (w : Point → ℝ≥0∞) (l : ℝ) : ℝ≥0∞ :=
  ∫⁻ s, ENNReal.ofReal (F.jacobian s l) * w (F.position s l, s)

theorem measurable_weightedCost (hb : ContDiff ℝ 1 b) {w : Point → ℝ≥0∞} (hw : Measurable w) :
    Measurable (F.weightedCost w) :=
  (((F.continuous_jacobian hb).measurable.ennreal_ofReal.mul
    (hw.comp (F.continuous_position.measurable.prodMk measurable_fst))).comp
      measurable_swap).lintegral_prod_right'

theorem lintegral_weightedCost (hb : ContDiff ℝ 1 b) {w : Point → ℝ≥0∞} (hw : Measurable w) :
    ∫⁻ l, F.weightedCost w l = ∫⁻ p, w p := by
  calc
    _ = ∫⁻ s, ∫⁻ l, ENNReal.ofReal (F.jacobian s l) * w (F.position s l, s) :=
      lintegral_lintegral_swap ((((F.continuous_jacobian hb).measurable.ennreal_ofReal.mul
        (hw.comp (F.continuous_position.measurable.prodMk measurable_fst))).comp
          measurable_swap).aemeasurable)
    _ = ∫⁻ s, ∫⁻ x, w (x, s) :=
      lintegral_congr fun s => F.lintegral_section hb s (fun x => w (x, s))
    _ = _ := by
      rw [Measure.volume_eq_prod, lintegral_prod_symm _ hw.aemeasurable]

theorem weightedCost_le_mul {v w : Point → ℝ≥0∞} (C : ℝ) (hv : ∀ p, v p ≤ ENNReal.ofReal C * w p)
    (l : ℝ) : F.weightedCost v l ≤ ENNReal.ofReal C * F.weightedCost w l := by
  rw [weightedCost, weightedCost, ← lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
  apply lintegral_mono fun s => ?_
  rw [mul_left_comm]
  exact mul_le_mul_right (hv _) _

/-- On a label with Jacobian at least one half, the ordinary trajectory cost
is at most twice the weighted cost. -/
theorem trajectory_cost_le_two (w : Point → ℝ≥0∞) {l : ℝ} (hJ : ∀ s, 1 / 2 ≤ F.jacobian s l) :
    (∫⁻ s, w (F.position s l, s)) ≤ 2 * F.weightedCost w l := by
  rw [weightedCost, ← lintegral_const_mul' _ _ (by norm_num : (2 : ℝ≥0∞) ≠ ∞)]
  apply lintegral_mono fun s => ?_
  rw [← mul_assoc]
  have h : 1 ≤ (2 : ℝ≥0∞) * ENNReal.ofReal (F.jacobian s l) := by
    rw [← ENNReal.ofReal_ofNat (n := 2), ← ENNReal.ofReal_mul (by norm_num)]
    exact_mod_cast ENNReal.ofReal_le_ofReal (show (1 : ℝ) ≤ 2 * F.jacobian s l by linarith [hJ s])
  simpa only [one_mul] using mul_le_mul_left h (w (F.position s l, s))

private theorem variation_le {u d : ℝ → ℝ} (hc : Continuous d) (hd : ∀ s, HasDerivAt u (d s) s)
    (a t : ℝ) : ENNReal.ofReal |u t - u a| ≤ ∫⁻ s, ‖d s‖ₑ := by
  rw [← intervalIntegral.integral_eq_sub_of_hasDerivAt (fun s _ => hd s)
    (hc.intervalIntegrable a t),
    ← Real.norm_eq_abs, intervalIntegral.norm_integral_eq_norm_integral_uIoc, ofReal_norm]
  exact (eNorm_integral_le_lintegral_eNorm _).trans
    (lintegral_mono' Measure.restrict_le_self le_rfl)

theorem jacobian_deviation_le (hb : ContDiff ℝ 1 b) (t l : ℝ) :
    ENNReal.ofReal |F.jacobian t l - 1| ≤
      F.weightedCost (fun p => ENNReal.ofReal |transverseDerivative b p|) l := by
  have hc : Continuous (fun s => transverseDerivative b (F.position s l, s) * F.jacobian s l) :=
    ((continuous_transverseDerivative hb).comp
    ((F.continuous_trajectory l).prodMk continuous_id)).mul
      ((F.continuous_jacobian hb).comp (continuous_id.prodMk (continuous_const (y := l))))
  simpa only [F.jacobian_initial, weightedCost, Real.eNorm_eq_ofReal_abs, abs_mul,
    abs_of_pos (F.jacobian_pos _ _), ENNReal.ofReal_mul (abs_nonneg _),
    ENNReal.ofReal_mul (F.jacobian_pos _ _).le, Function.comp_apply,
    id_eq, uncurry_apply_pair, mul_comm] using variation_le hc
      (fun s => F.hasDerivAt_jacobian_time hb s l) t₀ t

/-- The unstopped Jacobian budget at every time, in either direction from the initial section. -/
theorem jacobian_budget (hb : ContDiff ℝ 1 b) (t : ℝ) :
    ∫⁻ l, ENNReal.ofReal |F.jacobian t l - 1| ≤
      ∫⁻ p : Point, ENNReal.ofReal |transverseDerivative b p| :=
  (lintegral_mono (F.jacobian_deviation_le hb t)).trans_eq <| F.lintegral_weightedCost hb
    (continuous_transverseDerivative hb).abs.measurable.ennreal_ofReal

theorem jacobian_bounds_of_weightedCost (hb : ContDiff ℝ 1 b) {w : Point → ℝ≥0∞} {C τ l : ℝ}
    (hC : 0 ≤ C) (hsmall : C * τ ≤ 1 / 2)
    (hd : ∀ p, ENNReal.ofReal |transverseDerivative b p| ≤ ENNReal.ofReal C * w p)
    (hl : F.weightedCost w l ≤ ENNReal.ofReal τ) (t : ℝ) :
    1 / 2 ≤ F.jacobian t l ∧ F.jacobian t l ≤ 2 := by
  have h := (F.jacobian_deviation_le hb t l).trans ((F.weightedCost_le_mul C hd l).trans
    (mul_le_mul_right hl _))
  rw [← ENNReal.ofReal_mul hC] at h
  have he := h.trans (ENNReal.ofReal_le_ofReal hsmall)
  have ha := (ENNReal.ofReal_le_ofReal_iff (by norm_num : 0 ≤ (1 : ℝ) / 2)).mp he
  obtain ⟨hlo, hhi⟩ := abs_le.mp ha
  constructor <;> linarith

/-- Total change of a smooth observable along a single trajectory. -/
theorem observable_variation_le {h : Point → ℝ} (hh : ContDiff ℝ 1 h) (hb : Continuous b)
    (t l : ℝ) : ENNReal.ofReal |h (F.position t l, t) - h (l, t₀)| ≤
      ∫⁻ s, ‖fderiv ℝ h (F.position s l, s) (b (F.position s l, s), 1)‖ₑ := by
  let P (s : ℝ) : Point := (F.position s l, s)
  have hc : Continuous P := (F.continuous_trajectory l).prodMk continuous_id
  have hd (s : ℝ) : HasDerivAt (h ∘ P) (fderiv ℝ h (P s) (b (P s), 1)) s :=
    (hh.differentiable one_ne_zero (P s)).hasFDerivAt.comp_hasDerivAt s
      (HasDerivAt.prodMk (F.velocity s l) (hasDerivAt_id' s))
  have hD : Continuous (fun s => fderiv ℝ h (P s) (b (P s), 1)) :=
    ((hh.continuous_fderiv one_ne_zero).comp hc).clm_apply ((hb.comp hc).prodMk continuous_const)
  have hp := variation_le hD hd t₀ t
  simpa only [P, Function.comp_apply, F.initial] using hp

/-- Labels below a threshold for total Jacobian-weighted cost. -/
def lowCostLabels (w : Point → ℝ≥0∞) (τ : ℝ) : Set ℝ :=
  {l | F.weightedCost w l < ENNReal.ofReal τ}

theorem measurableSet_lowCostLabels (hb : ContDiff ℝ 1 b) {w : Point → ℝ≥0∞}
    (hw : Measurable w) (τ : ℝ) : MeasurableSet (F.lowCostLabels w τ) :=
  measurableSet_lt (F.measurable_weightedCost hb hw) measurable_const

theorem volume_compl_lowCostLabels_le (hb : ContDiff ℝ 1 b) {w : Point → ℝ≥0∞}
    (hw : Measurable w) {τ : ℝ} (hτ : 0 < τ) :
    volume (F.lowCostLabels w τ)ᶜ ≤ (∫⁻ p, w p) / ENNReal.ofReal τ := by
  have he : (F.lowCostLabels w τ)ᶜ = {l | ENNReal.ofReal τ ≤ F.weightedCost w l} := by
    ext l
    change (¬ F.weightedCost w l < ENNReal.ofReal τ) ↔ ENNReal.ofReal τ ≤ F.weightedCost w l
    exact not_lt
  rw [he, ← F.lintegral_weightedCost hb hw]
  exact meas_ge_le_lintegral_div (F.measurable_weightedCost hb hw).aemeasurable
    (ENNReal.ofReal_pos.mpr hτ).ne' ENNReal.ofReal_ne_top

/-- Occupation in physical coordinates for the actual flow through the section at height $y$. -/
theorem occupation (hb : ContDiff ℝ 1 b) {G : Set ℝ} (hG : MeasurableSet G)
    (hJ : ∀ s l, l ∈ G → 1 / 2 ≤ F.jacobian s l ∧ F.jacobian s l ≤ 2)
    (y : ℝ) {w : Point → ℝ≥0∞} (hw : Measurable w) :
    ∫⁻ x in F.position y '' G, ∫⁻ s in Iic y, w (F.position s (F.label (x, y)), s) ≤
      4 * ∫⁻ s in Iic y, ∫⁻ x, w (x, s) :=
  occupation_le_four hG F.position F.jacobian F.continuous_position.measurable
    (fun s => (F.bijective s).injective.injOn)
    (fun s l _ => (F.hasDerivAt_position hb s l).hasDerivWithinAt) hJ y
    (fun x => F.label (x, y)) (fun l _ => F.label_position y l) (w ∘ Prod.swap)
    (hw.comp measurable_swap)

theorem section_image_le (hb : ContDiff ℝ 1 b) {B : Set ℝ} (hB : MeasurableSet B) (t : ℝ) :
    volume (F.position t '' B) ≤
      volume B + ∫⁻ p : Point, ENNReal.ofReal |transverseDerivative b p| :=
  (section_image_le_measure_add_jacobian_error hB
    (fun l _ => (F.hasDerivAt_position hb t l).hasDerivWithinAt)).trans
      (add_le_add le_rfl (F.jacobian_budget hb t))

end SquarePacking.TransverseFlow
