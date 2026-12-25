import SqPack.Draft.FundedStrips

noncomputable section

open MeasureTheory Set

namespace SqPack.Funded

def rectangle (left right bottom top : ℝ) : Set Plane :=
  {pt | pt 0 ∈ Icc left right ∧ pt 1 ∈ Icc bottom top}

theorem rect_measurable (left right bottom top : ℝ) : MeasurableSet (rectangle left right bottom top) :=
  ((measurable_pi_apply 0) measurableSet_Icc).inter ((measurable_pi_apply 1) measurableSet_Icc)

theorem pointYX_preserves : MeasurePreserving pointYX (volume.prod (volume : Measure ℝ)) volume := by
  have flip := Measure.measurePreserving_swap (μ := (volume : Measure ℝ)) (ν := (volume : Measure ℝ))
  have pair := (volume_preserving_finTwoArrow ℝ).symm MeasurableEquiv.finTwoArrow
  have result := pair.comp flip
  convert result using 1
  funext pt idx
  fin_cases idx <;> rfl

theorem rectArea_eq_restrict (left right bottom top : ℝ) :
    rectArea left right bottom top = volume.restrict (rectangle left right bottom top) := by
  ext region hm
  rw [rectArea,Measure.prod_restrict,Measure.map_apply measurable_pointYX hm,
    Measure.restrict_apply (measurable_pointYX hm), Measure.restrict_apply hm]
  have eqset : pointYX ⁻¹' (region ∩ rectangle left right bottom top) =
      pointYX ⁻¹' region ∩ (Icc bottom top ×ˢ Icc left right) := by
    ext pair
    change (_ ∧ _ ∧ _) ↔ _ ∧ _ ∧ _
    exact and_congr_right' and_comm
  rw [← eqset]
  exact pointYX_preserves.measure_preimage (hm.inter (rect_measurable ..)).nullMeasurableSet

theorem rectArea_of_inside (tile : USq) {left right bottom top : ℝ}
    (inside : tile.closedSet ⊆ rectangle left right bottom top) :
    1 ≤ rectArea left right bottom top tile.closedSet := by
  rw [rectArea_eq_restrict,Measure.restrict_apply tile.measurableSet_closedSet,inter_eq_left.mpr inside]
  exact tile.volume_openSet ▸ measure_mono tile.openSet_subset_closedSet

#print axioms rectArea_eq_restrict
#print axioms rectArea_of_inside

end SqPack.Funded
