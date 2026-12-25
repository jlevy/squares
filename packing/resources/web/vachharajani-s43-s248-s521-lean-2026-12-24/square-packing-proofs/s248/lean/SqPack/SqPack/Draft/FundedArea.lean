import SqPack.Draft.ConcaveLayerSlab

noncomputable section

open MeasureTheory Set

namespace SqPack.Funded

def pointYX (coordinates : ℝ × ℝ) : Plane := hPoint coordinates.1 coordinates.2

theorem measurable_pointYX : Measurable pointYX := by
  refine measurable_pi_iff.mpr fun idx => ?_
  fin_cases idx
  · exact measurable_snd
  · exact measurable_fst

def rectArea (left right bottom top : ℝ) : Measure Plane :=
  ((volume.restrict (Icc bottom top)).prod (volume.restrict (Icc left right))).map pointYX

theorem rectArea_slices (left right bottom top : ℝ) {region : Set Plane} (hm : MeasurableSet region) :
    rectArea left right bottom top region = ∫⁻ height in Icc bottom top, hSeg height left right region := by
  rw [rectArea, Measure.map_apply measurable_pointYX hm, Measure.prod_apply (measurable_pointYX hm)]
  apply lintegral_congr
  intro height
  rw [hSeg, Measure.map_apply (measurable_hPoint height) hm]
  rfl

theorem rectArea_total (left right bottom top : ℝ) :
    rectArea left right bottom top univ = ENNReal.ofReal (top-bottom) * ENNReal.ofReal (right-left) := by
  rw [rectArea_slices _ _ _ _ MeasurableSet.univ]
  simp [hSeg_univ, Real.volume_Icc, mul_comm]

def signedWidth (tile : USq) (left right height : ℝ) : ℝ :=
  min right (tile.x + tile.hRight height) - max left (tile.x + tile.hLeft height)

theorem signedWidth_concave (tile : USq) (left right : ℝ) :
    ConcaveOn ℝ univ (signedWidth tile left right) := by
  let cosine := Real.cos tile.angle
  let sine := Real.sin tile.angle
  have upper : tile.hRight = (fun height => min (aff (1/2) sine cosine tile.y height)
      (aff (1/2) (-cosine) sine tile.y height)) := by
    funext height; unfold USq.hRight aff; dsimp [cosine,sine]; congr 1 <;> ring
  have lower : tile.hLeft = (fun height => max (aff (-1/2) sine cosine tile.y height)
      (aff (-1/2) (-cosine) sine tile.y height)) := by
    funext height; unfold USq.hLeft aff; dsimp [cosine,sine]; congr 1 <;> ring
  have up : ConcaveOn ℝ univ tile.hRight := by
    rw [upper]; exact (concaveOn_aff ..).inf (concaveOn_aff ..)
  have dn : ConvexOn ℝ univ tile.hLeft := by
    rw [lower]; exact (convexOn_aff ..).sup (convexOn_aff ..)
  exact ((concaveOn_const right convex_univ).inf ((concaveOn_const tile.x convex_univ).add up)).sub
    ((convexOn_const left convex_univ).sup ((convexOn_const tile.x convex_univ).add dn))

theorem signed_trapezoid {width : ℝ → ℝ} (concave : ConcaveOn ℝ univ width)
    {bottom top low high : ℝ} (ordered : bottom < top)
    (first : low ≤ width bottom) (last : high ≤ width top) :
    ENNReal.ofReal ((top-bottom)*(low+high)/2) ≤ ∫⁻ height in Icc bottom top, ENNReal.ofReal (width height) := by
  let slope := (high-low)/(top-bottom)
  let bias := low-slope*bottom
  let line := fun height : ℝ => slope*height+bias
  have identity : slope*(top-bottom) = high-low := div_mul_cancel₀ _ (sub_ne_zero.mpr ordered.ne')
  have cont : Continuous line := by dsimp only [line]; fun_prop
  have intg : IntegrableOn line (Icc bottom top) := cont.integrableOn_Icc
  have posCont : Continuous fun height => max (line height) 0 := cont.max continuous_const
  have upper : ∀ height ∈ Icc bottom top, line height ≤ width height := by
    intro height inside
    let factor := (height-bottom)/(top-bottom)
    have coeff : factor*(top-bottom) = height-bottom := div_mul_cancel₀ _ (sub_ne_zero.mpr ordered.ne')
    have nonneg : 0 ≤ factor := div_nonneg (sub_nonneg.mpr inside.1) (sub_nonneg.mpr ordered.le)
    have small : factor ≤ 1 := (div_le_one (sub_pos.mpr ordered)).mpr (by linarith [inside.2])
    have mix := concave.2 (mem_univ bottom) (mem_univ top) (sub_nonneg.mpr small) nonneg (sub_add_cancel _ _)
    simp only [smul_eq_mul] at mix
    have arg : (1-factor)*bottom+factor*top=height := by linarith [coeff]
    rw [arg] at mix
    apply le_trans _ mix
    have blend := add_le_add (mul_le_mul_of_nonneg_left first (sub_nonneg.mpr small)) (mul_le_mul_of_nonneg_left last nonneg)
    convert blend using 1
    dsimp only [line,bias]
    linear_combination -slope*coeff + factor*identity
  have average : (∫ height in Icc bottom top, line height) = (top-bottom)*(low+high)/2 := by
    rw [integral_Icc_eq_integral_Ioc, ← intervalIntegral.integral_of_le ordered.le]
    dsimp only [line]
    have linear : Continuous (fun height : ℝ => slope*height) := by fun_prop
    rw [intervalIntegral.integral_add (linear.intervalIntegrable ..)
      ((continuous_const : Continuous (fun _ : ℝ => bias)).intervalIntegrable ..), intervalIntegral.integral_const_mul, integral_id, intervalIntegral.integral_const]
    simp only [smul_eq_mul]; dsimp only [bias]
    linear_combination (top-bottom)/2 * identity
  rw [← average]
  calc
    _ ≤ ENNReal.ofReal (∫ height in Icc bottom top, max (line height) 0) :=
      ENNReal.ofReal_le_ofReal (integral_mono intg posCont.integrableOn_Icc (fun _ => le_max_left _ _))
    _ = ∫⁻ height in Icc bottom top, ENNReal.ofReal (max (line height) 0) :=
      ofReal_integral_eq_lintegral_ofReal posCont.integrableOn_Icc (Filter.Eventually.of_forall fun _ => le_max_right _ _)
    _ ≤ _ := by
      apply lintegral_mono_ae
      filter_upwards [ae_restrict_mem measurableSet_Icc] with height inside
      rw [ENNReal.ofReal_max, ENNReal.ofReal_zero]
      exact max_le (ENNReal.ofReal_le_ofReal (upper height inside)) (zero_le)

theorem rectArea_trapezoid (tile : USq) {left right bottom top low high : ℝ}
    (ordered : bottom < top) (hc : 0 < Real.cos tile.angle) (hs : 0 < Real.sin tile.angle)
    (first : low ≤ signedWidth tile left right bottom) (last : high ≤ signedWidth tile left right top) :
    ENNReal.ofReal ((top-bottom)*(low+high)/2) ≤ rectArea left right bottom top tile.closedSet := by
  rw [rectArea_slices _ _ _ _ tile.measurableSet_closedSet]
  exact (signed_trapezoid (signedWidth_concave tile left right) ordered first last).trans
    (lintegral_mono fun height => hSeg_closedSet_ge tile height left right hc hs)

#print axioms rectArea_trapezoid
#print axioms rectArea_total

end SqPack.Funded
