module

public import SquarePacking.Fourier.MixedDerivativeBounds
public import Mathlib.Analysis.LConvolution

/-! # Angularly weighted convolution estimates in §6

An inclination truncated to the small-angle population has both a uniform cap
and an integrable envelope in either section direction. The convolution of a
transverse derivative inherits its line bound, even when its plane integral
is infinite.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal ContDiff

namespace SquarePacking

local instance : Measure.IsAddHaarMeasure (volume : Measure Point) :=
  Measure.prod.instIsAddHaarMeasure (volume : Measure ℝ) (volume : Measure ℝ)

private theorem lconvolution_mass {k q : Point → ℝ≥0∞} (hk : Measurable k) (hq : Measurable q) :
    (∫⁻ p, lconvolution k q volume p) = (∫⁻ p, k p) * ∫⁻ p, q p := by
  simp only [lconvolution_def]
  rw [lintegral_lintegral_swap]
  · rw [← lintegral_mul_const _ hk]
    apply lintegral_congr fun z => ?_
    rw [lintegral_const_mul _ (f := fun p => q (-z + p))
      (hq.comp (measurable_const.add measurable_id)), lintegral_add_left_eq_self]
  · exact ((hk.comp measurable_snd).mul
      (hq.comp (measurable_snd.neg.add measurable_fst))).aemeasurable

private theorem lconvolution_line_le (d : TransportDirection) {k q : Point → ℝ≥0∞}
    (hk : Measurable k) (hq : Measurable q) {Q : ℝ≥0∞}
    (hb : ∀ y, (∫⁻ x : ℝ, q (d.physical (x, y))) ≤ Q) (y : ℝ) :
    (∫⁻ x : ℝ, lconvolution k q volume (d.physical (x, y))) ≤ (∫⁻ z, k z) * Q := by
  simp only [lconvolution_def]
  rw [lintegral_lintegral_swap]
  · rw [← lintegral_mul_const _ hk]
    apply lintegral_mono fun z => ?_
    rw [lintegral_const_mul _ (f := fun x : ℝ => q (-z + d.physical (x, y)))
      (hq.comp (measurable_const.add (d.physical.continuous.measurable.comp
        (measurable_id.prodMk measurable_const))))]
    apply mul_le_mul_right _ _
    let a := d.physical.symm z
    have he (x : ℝ) : -z + d.physical (x, y) = d.physical (-a.1 + x, -a.2 + y) := by
      rw [show (-a.1 + x, -a.2 + y) = -a + (x, y) from rfl, map_add, map_neg]
      simp [a]
    simp_rw [he]
    exact (lintegral_add_left_eq_self (fun x : ℝ => q (d.physical (x, -a.2 + y))) (-a.1)).le.trans
      (hb _)
  · have hxy : Measurable (fun t : ℝ × Point => d.physical (t.1, y)) :=
      d.physical.continuous.measurable.comp (measurable_fst.prodMk measurable_const)
    exact ((hk.comp measurable_snd).mul (hq.comp (measurable_snd.neg.add hxy))).aemeasurable

/-- The piecewise inclination on the selected tile interiors in macroscopic
coordinates. Gaps and aligned exterior squares have weight zero. -/
def truncatedInclination {ι : Type*} (tile : ι → UnitSquare) (E Λ : ℝ) (p : Point) : ℝ :=
  tileField tile (fun i => if (tile i).inclination ≤ 2 * Λ then (tile i).inclination else 0)
    (E ^ 2 • p)

universe u

/-- The four weighted-gradient inequalities of §6, valid for every nonnegative
measurable convolution kernel. Taking the kernel to be the modulus of a
mollifier derivative also gives the estimates used for pure second derivatives. -/
theorem exists_weighted_gradient_bounds :
    ∃ c : ℝ, 0 < c ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
    (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
    ∀ {E R C Λ : ℝ}, 0 < E → 0 ≤ R → 0 ≤ C → 0 ≤ Λ → 2 * R / E ≤ 1 / 2 →
    let G := rescaleField E (E ^ 2) (averagedInclination tile)
    ∀ {f H : Point → ℝ}, RescaledFieldBounds C E R G f H → HasCompactSupport G →
    ContDiff ℝ ∞ f → HasCompactSupport f → ContDiff ℝ ∞ H → HasCompactSupport H →
    ∀ (s : TransportDirection → ℝ) (F : (d : TransportDirection) → TransverseFlow
      (d.sectionVelocity f) (s d)) (k : Point → ℝ≥0∞), Measurable k → ∀ d : TransportDirection,
    let q := fun (v : Point) p => ENNReal.ofReal
      |fderiv ℝ ((F d).predictedLift (d.sectionRate H)) (d.physical.symm p) v|
    let w := fun p => ENNReal.ofReal (truncatedInclination tile E Λ p)
    (∫⁻ p, w p * lconvolution k (q (0, 1)) volume p) ≤
      ENNReal.ofReal (2 * Λ * (C + (C / E) * (C * R))) * (∫⁻ z, k z) ∧
    (∫⁻ p, w p * lconvolution k (q (1, 0)) volume p) ≤
      ENNReal.ofReal (C ^ 2 * R / (c * E)) * (∫⁻ z, k z) := by
  obtain ⟨c, _, hc, _, happ⟩ := exists_averagedInclination_bounds.{u}
  refine ⟨c, hc, ?_⟩
  intro ι tile hd E R C Λ hE hR hC hΛ hsmall G f H bounds kG cf kf cH kH s F k hk d q w
  obtain ⟨hline, hown, _⟩ := predictedLift_derivative_bounds bounds hC hE hR hsmall
    (cf.of_le (by simp)) kf (cH.of_le (by simp)) kH s F
  have cmG : Continuous G := (contDiff_rescaleField _ _
    ((contDiff_averagedInclination tile hd).of_le (by simp))).continuous
  have hmG := d.sectionSup_properties cmG kG
  have cb : ContDiff ℝ ∞ (d.sectionVelocity f) := by
    cases d with
    | vertical => exact cf.neg
    | horizontal => exact cf.comp (ContinuousLinearEquiv.prodComm ℝ ℝ ℝ).contDiff
  have cr : ContDiff ℝ ∞ (d.sectionRate H) :=
    (cH.comp d.physical.toContinuousLinearEquiv.contDiff).neg.div_const 2
  have cp := (F d).contDiff_predictedLift cb cr
  have mq (v : Point) : Measurable (q v) := (((cp.continuous_fderiv (by simp)).clm_apply
    (continuous_const (y := v))).comp d.physical.symm.continuous).abs.measurable.ennreal_ofReal
  have hce : 0 < c * E := mul_pos hc hE
  have hw (p : Point) : truncatedInclination tile E Λ (d.physical p) ≤ 2 * Λ ∧
      truncatedInclination tile E Λ (d.physical p) ≤ d.sectionSup G p.2 / (c * E) := by
    let z := E ^ 2 • d.physical p
    have hzero : 0 ≤ d.sectionSup G p.2 / (c * E) := div_nonneg (hmG.2.2 _) hce.le
    unfold truncatedInclination
    by_cases hi : ∃ i, z ∈ (tile i).openTile
    · obtain ⟨i, hi⟩ := hi
      rw [tileField_of_mem tile hd _ hi]
      split
      · rename_i hθ
        refine ⟨hθ, (le_div_iff₀ hce).mpr ?_⟩
        have hiG := (happ _ tile hd i z ((tile i).openTile_subset_closedTile hi)).1
        calc
          _ = E * (c * (tile i).inclination) := by ring
          _ ≤ E * averagedInclination tile z := mul_le_mul_of_nonneg_left hiG hE.le
          _ ≤ d.sectionSup G p.2 := (le_abs_self (G (d.physical p))).trans (hmG.2.1 p)
      · exact ⟨by positivity, hzero⟩
    · rw [tileField_of_outside tile _ (not_exists.mp hi)]
      exact ⟨by positivity, hzero⟩
  have cap (p : Point) : w p ≤ ENNReal.ofReal (2 * Λ) := by
    apply ENNReal.ofReal_le_ofReal
    simpa only [d.physical.apply_symm_apply] using (hw (d.physical.symm p)).1
  constructor
  · apply (lintegral_mono fun p => mul_le_mul_left (cap p) _).trans
    rw [lintegral_const_mul _ (measurable_lconvolution volume hk (mq _)),
      lconvolution_mass hk (mq _)]
    have ho : (∫⁻ p, q (0, 1) p) ≤ ENNReal.ofReal (C + (C / E) * (C * R)) := by
      rw [← d.lintegral_physical (q (0, 1))]
      simpa only [q, d.physical.symm_apply_apply] using hown d
    rw [ENNReal.ofReal_mul (show 0 ≤ 2 * Λ by positivity), mul_right_comm, mul_assoc]
    gcongr
  · let m (y : ℝ) := ENNReal.ofReal ((1 / (c * E)) * d.sectionSup G y)
    have hm : Measurable m := (measurable_const.mul hmG.1).ennreal_ofReal
    have hm' (p : Point) : w (d.physical p) ≤ m p.2 := by
      apply ENNReal.ofReal_le_ofReal
      simpa only [div_eq_mul_inv, one_mul, mul_comm (c * E)⁻¹] using (hw p).2
    have hq (y : ℝ) : (∫⁻ x : ℝ, q (1, 0) (d.physical (x, y))) ≤ ENNReal.ofReal (C * R) := by
      simpa only [q, d.physical.symm_apply_apply, transverseDerivative] using hline d y
    have hmMass : (∫⁻ y, m y) ≤ ENNReal.ofReal ((1 / (c * E)) * C) := by
      obtain ⟨hi, hb, _⟩ := bounds.projection d
      rw [← ofReal_integral_eq_lintegral_ofReal (hi.const_mul (1 / (c * E)))
        (ae_of_all _ fun y => mul_nonneg (by positivity) (hmG.2.2 y)), integral_const_mul]
      exact ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_left hb (by positivity))
    apply (d.section_product_le hm (measurable_lconvolution volume hk (mq _)) hm'
      (lconvolution_line_le d hk (mq _) hq)).trans
    calc
      _ ≤ ENNReal.ofReal ((1 / (c * E)) * C) * ((∫⁻ z, k z) * ENNReal.ofReal (C * R)) := by gcongr
      _ = _ := by
        rw [← mul_left_comm, mul_comm (∫⁻ z, k z), ← ENNReal.ofReal_mul (by positivity)]
        congr 2
        ring

end SquarePacking
