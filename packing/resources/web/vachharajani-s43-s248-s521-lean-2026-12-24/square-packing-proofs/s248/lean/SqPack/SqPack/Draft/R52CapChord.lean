import SqPack.Draft.R52CapLedger
import SqPack.Draft.R50Cap
import SqPack.Draft.R51Fold

open Set MeasureTheory

noncomputable section

namespace SqPack.Cap52

open Cap50 Funded Funded.Periodic Board49 Ticket51

def chord (vertical : Bool) (tile : USq) : Set ℝ :=
  if vertical then {cursor | (![10,cursor] : Plane) ∈ tile.closedSet}
  else {cursor | (![cursor,10] : Plane) ∈ tile.closedSet}

theorem south_floor (tile : USq) (cosPos : 0 ≤ Real.cos tile.angle) (sinPos : 0 ≤ Real.sin tile.angle)
    (point : Plane) (hit : point ∈ tile.closedSet) : apexY tile ≤ point 1 := by
  obtain ⟨along, across, ha, hb, _, hy⟩ := (tile.mem_closedSet_iff_exists point).mp hit
  have first := (abs_le.mp ha).1
  have second := (abs_le.mp hb).1
  unfold apexY
  nlinarith only [hy, mul_le_mul_of_nonneg_right first sinPos, mul_le_mul_of_nonneg_right second cosPos]

theorem south_chord (tile : USq) (fits : tile.closedSet ⊆ box 23) (limit : ℝ) (nonneg : 0 ≤ limit)
    (cosPos : 0 < Real.cos tile.angle) (sinPos : 0 < Real.sin tile.angle)
    (thinCos : 10-apexY tile ≤ Real.cos tile.angle) (thinSin : 10-apexY tile ≤ Real.sin tile.angle)
    (thin : 10-apexY tile ≤ limit) :
    volume (tile.closedSet ∩ strip 1) ≤ ENNReal.ofReal (limit/2) * volume (chord false tile) := by
  let depth := 10-apexY tile
  have seam : apexY tile+depth = 10 := by dsimp [depth]; ring
  by_cases positive : 0 < depth
  · have loss := cap_area tile 0 23 depth positive.le cosPos sinPos thinCos thinSin
    have part : tile.closedSet ∩ strip 1 ⊆ tile.closedSet ∩ rectangle 0 23 (apexY tile) (apexY tile+depth) := by
      rintro point ⟨hit, below⟩
      exact ⟨hit, (mem_box.mp (fits hit) 0), south_floor tile cosPos.le sinPos.le point hit, seam.ge.trans' (le_of_lt below)⟩
    rw [rectArea_eq_restrict, Measure.restrict_apply (tile_measurable tile)] at loss
    have sectionEq : chord false tile = Icc (apexX tile-depth*Real.sin tile.angle/Real.cos tile.angle)
        (apexX tile+depth*Real.cos tile.angle/Real.sin tile.angle) := by
      ext cursor
      have slice := cap_slice tile cursor depth cosPos sinPos thinCos thinSin
      rw [seam] at slice
      exact slice
    have length : volume (chord false tile) = ENNReal.ofReal (depth/(Real.sin tile.angle*Real.cos tile.angle)) := by
      rw [sectionEq, Real.volume_Icc]; congr 1
      field_simp [ne_of_gt cosPos, ne_of_gt sinPos]
      linear_combination depth * Real.sin_sq_add_cos_sq tile.angle
    refine (measure_mono part).trans (loss.trans ?_)
    rw [length, ← ENNReal.ofReal_mul (by positivity)]
    apply ENNReal.ofReal_le_ofReal
    calc depth^2/(2*(Real.sin tile.angle*Real.cos tile.angle)) = (depth/2)*(depth/(Real.sin tile.angle*Real.cos tile.angle)) := by
           field_simp [ne_of_gt sinPos, ne_of_gt cosPos] <;> ring
      _ ≤ _ := mul_le_mul_of_nonneg_right (by dsimp [depth]; linarith only [thin]) (by positivity)
  · have empty : tile.closedSet ∩ strip 1 = ∅ := Set.eq_empty_iff_forall_notMem.mpr (by
      rintro point ⟨hit, below⟩
      have least := south_floor tile cosPos.le sinPos.le point hit
      change point 1 < 10 at below
      dsimp [depth] at positive; linarith)
    simp [empty]

theorem west_chord (tile : USq) (fits : tile.closedSet ⊆ box 23) (limit : ℝ) (nonneg : 0 ≤ limit)
    (cosPos : 0 < Real.cos tile.angle) (sinPos : 0 < Real.sin tile.angle)
    (thinCos : 10-(tile.x-(Real.cos tile.angle + Real.sin tile.angle)/2) ≤ Real.cos tile.angle)
    (thinSin : 10-(tile.x-(Real.cos tile.angle + Real.sin tile.angle)/2) ≤ Real.sin tile.angle)
    (thin : 10-(tile.x-(Real.cos tile.angle + Real.sin tile.angle)/2) ≤ limit) :
    volume (tile.closedSet ∩ strip 0) ≤ ENNReal.ofReal (limit/2) * volume (chord true tile) := by
  have cosEq : Real.cos (swapTile tile).angle = Real.sin tile.angle := Real.cos_pi_div_two_sub _
  have sinEq : Real.sin (swapTile tile).angle = Real.cos tile.angle := Real.sin_pi_div_two_sub _
  have apex : apexY (swapTile tile) = tile.x - (Real.cos tile.angle + Real.sin tile.angle)/2 := by
    unfold apexY; rw [cosEq, sinEq, add_comm]; rfl
  have value := south_chord (swapTile tile) (swap_fits_any fits) limit nonneg (cosEq.symm ▸ sinPos) (sinEq.symm ▸ cosPos)
    (by rwa [apex, cosEq]) (by rwa [apex, sinEq]) (by rwa [apex])
  have cor : chord false (swapTile tile) = chord true tile := by
    ext cursor; change (![cursor,10] : Plane) ∈ (swapTile tile).closedSet ↔ _
    rw [closedSet_swapTile]; rfl
  have swap : (swapTile tile).closedSet ∩ strip 1 = swapP ⁻¹' (tile.closedSet ∩ strip 0) := by rw [closedSet_swapTile]; rfl
  have meas : MeasurableSet (tile.closedSet ∩ strip 0) :=
    (tile_measurable tile).inter ((measurableSet_Iio (a := (10 : ℝ))).preimage (measurable_pi_apply 0))
  rw [cor, swap, swapP_preserves.measure_preimage meas.nullMeasurableSet] at value
  exact value

#print axioms south_chord
#print axioms west_chord

end SqPack.Cap52
