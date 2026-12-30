import SqPack.Draft.ConcaveLayer
import SqPack.MeasureCover

/-!
# The concave layer bound: segment measures and the corner lemma (round 13, draft; it closes no cell)

* `hSeg y0 a b`, `vSeg x0 a b` : the length measures of the axis-parallel segments `[a, b] × {y0}` and `{x0} × [a, b]`
  as measures on the plane; their total mass is `b - a` (`hSeg_univ`, `vSeg_univ`).
* `hSeg_closedSet_ge`, `vSeg_closedSet_ge` : a closed unit square with `cos > 0`, `sin > 0` carries at least
  `min b (centre + right chord end) - max a (centre + left chord end)` of such a segment (the LAYER TERM; it may be
  negative, then the statement is empty).
* `corner_min_le` : a function of two real variables that is concave in each variable takes on a rectangle a value
  not below the least of its four corner values.
-/

set_option linter.style.longLine false

open MeasureTheory

noncomputable section

namespace SqPack

/-- The point `(ξ, y0)`. -/
def hPoint (y0 ξ : ℝ) : Plane := ![ξ, y0]

/-- The point `(x0, η)`. -/
def vPoint (x0 η : ℝ) : Plane := ![x0, η]

theorem measurable_hPoint (y0 : ℝ) : Measurable (hPoint y0) := by
  refine measurable_pi_iff.mpr fun i => ?_
  fin_cases i
  · exact measurable_id
  · exact measurable_const

theorem measurable_vPoint (x0 : ℝ) : Measurable (vPoint x0) := by
  refine measurable_pi_iff.mpr fun i => ?_
  fin_cases i
  · exact measurable_const
  · exact measurable_id

theorem USq.measurableSet_closedSet (tile : USq) : MeasurableSet tile.closedSet := by
  have horizontal : Continuous fun pos => tile.u pos := by unfold USq.u; fun_prop
  have vertical : Continuous fun pos => tile.v pos := by unfold USq.v; fun_prop
  exact ((isClosed_le horizontal.abs continuous_const).inter (isClosed_le vertical.abs continuous_const)).measurableSet

/-- The length measure of the horizontal segment `[a, b] × {y0}`. -/
def hSeg (y0 a b : ℝ) : Measure Plane := (volume.restrict (Set.Icc a b)).map (hPoint y0)

/-- The length measure of the vertical segment `{x0} × [a, b]`. -/
def vSeg (x0 a b : ℝ) : Measure Plane := (volume.restrict (Set.Icc a b)).map (vPoint x0)

theorem hSeg_apply (y0 a b : ℝ) {region : Set Plane} (meas : MeasurableSet region) :
    hSeg y0 a b region = volume (hPoint y0 ⁻¹' region ∩ Set.Icc a b) := by
  unfold hSeg
  rw [Measure.map_apply (measurable_hPoint y0) meas, Measure.restrict_apply (measurable_hPoint y0 meas)]

theorem vSeg_apply (x0 a b : ℝ) {region : Set Plane} (meas : MeasurableSet region) :
    vSeg x0 a b region = volume (vPoint x0 ⁻¹' region ∩ Set.Icc a b) := by
  unfold vSeg
  rw [Measure.map_apply (measurable_vPoint x0) meas, Measure.restrict_apply (measurable_vPoint x0 meas)]

theorem hSeg_univ (y0 a b : ℝ) : hSeg y0 a b Set.univ = ENNReal.ofReal (b - a) := by
  rw [hSeg_apply y0 a b MeasurableSet.univ, Set.preimage_univ, Set.univ_inter, Real.volume_Icc]

theorem vSeg_univ (x0 a b : ℝ) : vSeg x0 a b Set.univ = ENNReal.ofReal (b - a) := by
  rw [vSeg_apply x0 a b MeasurableSet.univ, Set.preimage_univ, Set.univ_inter, Real.volume_Icc]

/-- THE LAYER TERM, horizontal: the square carries at least `min b xR - max a xL` of the segment `[a, b] × {y0}`. -/
theorem hSeg_closedSet_ge (q : USq) (y0 a b : ℝ) (hc : 0 < Real.cos q.angle) (hs : 0 < Real.sin q.angle) :
    ENNReal.ofReal (min b (q.x + q.hRight y0) - max a (q.x + q.hLeft y0)) ≤ hSeg y0 a b q.closedSet := by
  rw [hSeg_apply y0 a b q.measurableSet_closedSet, ← Real.volume_Icc]
  apply measure_mono
  intro ξ hξ
  obtain ⟨lower, upper⟩ := hξ
  refine ⟨?_, ?_, ?_⟩
  · exact USq.hchord_subset q y0 hc hs ⟨(le_max_right _ _).trans lower, upper.trans (min_le_right _ _)⟩
  · exact (le_max_left _ _).trans lower
  · exact upper.trans (min_le_left _ _)

/-- THE LAYER TERM, vertical: the square carries at least `min b yT - max a yB` of the segment `{x0} × [a, b]`. -/
theorem vSeg_closedSet_ge (q : USq) (x0 a b : ℝ) (hc : 0 < Real.cos q.angle) (hs : 0 < Real.sin q.angle) :
    ENNReal.ofReal (min b (q.y + q.vHigh x0) - max a (q.y + q.vLow x0)) ≤ vSeg x0 a b q.closedSet := by
  rw [vSeg_apply x0 a b q.measurableSet_closedSet, ← Real.volume_Icc]
  apply measure_mono
  intro η hη
  obtain ⟨lower, upper⟩ := hη
  refine ⟨?_, ?_, ?_⟩
  · exact USq.vchord_subset q x0 hc hs ⟨(le_max_right _ _).trans lower, upper.trans (min_le_right _ _)⟩
  · exact (le_max_left _ _).trans lower
  · exact upper.trans (min_le_left _ _)

/-- THE CORNER LEMMA: concave in each variable ⟹ on a rectangle, not below the least corner value. -/
theorem corner_min_le {G : ℝ → ℝ → ℝ} (hx : ∀ y, ConcaveOn ℝ Set.univ fun x => G x y)
    (hy : ∀ x, ConcaveOn ℝ Set.univ fun y => G x y) {x1 x2 y1 y2 x y : ℝ}
    (hxm : x ∈ Set.Icc x1 x2) (hym : y ∈ Set.Icc y1 y2) :
    min (min (G x1 y1) (G x1 y2)) (min (G x2 y1) (G x2 y2)) ≤ G x y := by
  have stepx : min (G x1 y) (G x2 y) ≤ G x y :=
    (hx y).min_le_of_mem_Icc (Set.mem_univ x1) (Set.mem_univ x2) hxm
  have step1 : min (G x1 y1) (G x1 y2) ≤ G x1 y :=
    (hy x1).min_le_of_mem_Icc (Set.mem_univ y1) (Set.mem_univ y2) hym
  have step2 : min (G x2 y1) (G x2 y2) ≤ G x2 y :=
    (hy x2).min_le_of_mem_Icc (Set.mem_univ y1) (Set.mem_univ y2) hym
  exact (min_le_min step1 step2).trans stepx

end SqPack
