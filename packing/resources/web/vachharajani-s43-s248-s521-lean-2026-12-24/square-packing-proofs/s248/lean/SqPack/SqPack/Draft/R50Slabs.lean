import SqPack.Draft.FundedAreaVolume
import SqPack.Draft.R50Floor

open MeasureTheory Set

noncomputable section

namespace SqPack.Leaf50

theorem point_chord (tile : USq) (east height : ℝ) (point : (![east,height] : Plane) ∈ tile.closedSet)
    (cosPos : 0 < Real.cos tile.angle) (sinPos : 0 < Real.sin tile.angle) :
    tile.x + tile.hLeft height ≤ east ∧ east ≤ tile.x + tile.hRight height := by
  obtain ⟨first, second⟩ := USq.mem_closedSet.mp point
  change |(east-tile.x)*Real.cos tile.angle + (height-tile.y)*Real.sin tile.angle| ≤ 1/2 at first
  change |-(east-tile.x)*Real.sin tile.angle + (height-tile.y)*Real.cos tile.angle| ≤ 1/2 at second
  obtain ⟨fl, fr⟩ := abs_le.mp first
  obtain ⟨sl, sr⟩ := abs_le.mp second
  have low : tile.hLeft height ≤ east-tile.x := max_le
    ((div_le_iff₀ cosPos).mpr (by linarith)) ((div_le_iff₀ sinPos).mpr (by linarith))
  have high : east-tile.x ≤ tile.hRight height := le_min
    ((le_div_iff₀ cosPos).mpr (by linarith)) ((le_div_iff₀ sinPos).mpr (by linarith))
  exact ⟨by linarith, by linarith⟩

structure Segment (tile : USq) (east : ℕ) (height : ℝ) where
  left : ℝ
  right : ℝ
  start : (east : ℝ) ≤ left
  stop : right ≤ (east : ℝ)+1
  leftIn : (![left,height] : Plane) ∈ tile.closedSet
  rightIn : (![right,height] : Plane) ∈ tile.closedSet

theorem Segment.width {tile : USq} {east : ℕ} {height : ℝ} (segment : Segment tile east height)
    (cosPos : 0 < Real.cos tile.angle) (sinPos : 0 < Real.sin tile.angle) :
    segment.right-segment.left ≤ Funded.signedWidth tile east (east+1) height :=
  sub_le_sub (le_min segment.stop (point_chord tile _ _ segment.rightIn cosPos sinPos).2)
    (max_le segment.start (point_chord tile _ _ segment.leftIn cosPos sinPos).1)

def layer (tile : USq) (east north : ℕ) (bottom top : ℝ) : Set Plane :=
  tile.closedSet ∩ Board49.cellAt east north ∩ {point | point 1 ∈ Ico bottom top}

theorem slab_floor (tile : USq) (east north : ℕ) {bottom top : ℝ}
    (bottomIn : (north : ℝ) ≤ bottom) (order : bottom < top) (topIn : top ≤ (north : ℝ)+1)
    (first : Segment tile east bottom) (last : Segment tile east top)
    (cosPos : 0 < Real.cos tile.angle) (sinPos : 0 < Real.sin tile.angle) :
    ENNReal.ofReal ((top-bottom)*(first.right-first.left+(last.right-last.left))/2) ≤
      volume (layer tile east north bottom top) := by
  have trapezoid := Funded.rectArea_trapezoid tile order cosPos sinPos
    (first.width cosPos sinPos) (last.width cosPos sinPos)
  rw [Funded.rectArea_eq_restrict, Measure.restrict_apply (Board49.tile_measurable tile)] at trapezoid
  let walls := {point : Plane | point 0 = (east : ℝ)+1} ∪ {point : Plane | point 1 = top}
  have noWalls : volume walls = 0 := measure_union_null
    (Measure.pi_hyperplane (μ := fun _ : Fin 2 => (volume : Measure ℝ)) 0 _)
    (Measure.pi_hyperplane (μ := fun _ : Fin 2 => (volume : Measure ℝ)) 1 _)
  have cover : tile.closedSet ∩ Funded.rectangle east (east+1) bottom top ⊆
      layer tile east north bottom top ∪ walls := by
    rintro point ⟨fits, px, py⟩
    rcases lt_or_eq_of_le px.2 with eastLt | edge
    · rcases lt_or_eq_of_le py.2 with northLt | edge
      · exact Or.inl ⟨⟨fits, ⟨px.1,eastLt⟩, bottomIn.trans py.1, northLt.trans_le topIn⟩,py.1,northLt⟩
      · exact Or.inr (Or.inr edge)
    · exact Or.inr (Or.inl edge)
  exact trapezoid.trans ((measure_mono cover).trans ((measure_union_le _ _).trans_eq (by rw [noWalls,add_zero])))

theorem sum_slabs {count : ℕ} (tile : USq) (east north : ℕ) (bottom top : Fin count → ℝ)
    (disjoint : ∀ first last, first ≠ last → Disjoint (Ico (bottom first) (top first)) (Ico (bottom last) (top last)))
    (fee : Fin count → ENNReal) (paid : ∀ idx, fee idx ≤ volume (layer tile east north (bottom idx) (top idx))) :
    ∑ idx, fee idx ≤ volume (tile.closedSet ∩ Board49.cellAt east north) := by
  let parts := fun idx => layer tile east north (bottom idx) (top idx)
  have distinct : ∀ first last, first ≠ last → Disjoint (parts first) (parts last) := by
    intro first last ne
    exact Set.disjoint_left.mpr fun _ one two => Set.disjoint_left.mp (disjoint first last ne) one.2 two.2
  have measurable (idx) : MeasurableSet (parts idx) :=
    ((Board49.tile_measurable tile).inter (((measurable_pi_apply 0) measurableSet_Ico).inter
      ((measurable_pi_apply 1) measurableSet_Ico))).inter ((measurable_pi_apply 1) measurableSet_Ico)
  calc
    _ ≤ ∑ idx, volume (parts idx) := Finset.sum_le_sum fun idx _ => paid idx
    _ = volume (⋃ idx ∈ (Finset.univ : Finset (Fin count)), parts idx) := by
      rw [measure_biUnion_finset (fun first _ last _ ne => distinct first last ne) (fun idx _ => measurable idx)]
    _ ≤ _ := measure_mono (Set.iUnion₂_subset fun _ _ _ inside => inside.1)

#print axioms point_chord
#print axioms Segment.width
#print axioms slab_floor
#print axioms sum_slabs

end SqPack.Leaf50
