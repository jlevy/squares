import SqPack.Draft.R51Inject

open Set MeasureTheory

noncomputable section

namespace SqPack.Cap52

open Board49 Ticket51

def debt : ℕ := unit - 100 * pixel 23 9 11

def confined (tile : USq) : Prop := ∀ point ∈ tile.closedSet,
  9 ≤ point 0 ∧ point 0 < 13 ∧ 9 ≤ point 1 ∧ point 1 < 13

def strip (axis : Fin 2) : Set Plane := {point | point axis < 10}

theorem prices : ∀ east, east < 13 → ∀ north, north < 13 → (9 ≤ east ∧ 9 ≤ north) →
    unit ≤ 100 * pixel 23 (column north) (column east) + (if east = 9 then debt else 0) +
      (if north = 9 then debt else 0) := by decide +kernel

private theorem compatible {lower upper : ℕ} {value : ℝ}
    (first : value ∈ Ico (lower : ℝ) (lower+1)) (second : value ∈ Ico (upper : ℝ) (upper+1)) : lower = upper := by
  have before : lower < upper + 1 := by exact_mod_cast first.1.trans_lt second.2
  have after : upper < lower + 1 := by exact_mod_cast second.1.trans_lt first.2
  omega

private def sliceCell (west : Bool) (idx : ℕ) := if west then cellAt 9 idx else cellAt idx 9

private theorem slice_sum (tile : USq) (west : Bool) :
    ∑ idx ∈ Finset.range 23, volume (tile.closedSet ∩ sliceCell west idx) ≤
      volume (tile.closedSet ∩ strip (if west then 0 else 1)) := by
  have meas (east north : ℕ) : MeasurableSet (cellAt east north) :=
    (measurableSet_Ico.preimage (measurable_pi_apply 0)).inter (measurableSet_Ico.preimage (measurable_pi_apply 1))
  rw [← measure_biUnion_finset (s := Finset.range 23) (f := fun idx => tile.closedSet ∩ sliceCell west idx)
    (fun first _ second _ ne => Set.disjoint_left.mpr fun point one two => ne (by
      cases west
      · exact compatible one.2.1 two.2.1
      · exact compatible one.2.2 two.2.2))
    (fun idx _ => (tile_measurable tile).inter (by cases west <;> apply meas))]
  apply measure_mono
  intro point mem
  obtain ⟨idx, _, info⟩ := Set.mem_iUnion₂.mp mem
  refine ⟨info.1, ?_⟩
  cases west
  · have edge := info.2.2.2
    have ten : point 1 < 10 := by push_cast at edge; linarith
    simpa [strip] using ten
  · have edge := info.2.1.2
    have ten : point 0 < 10 := by push_cast at edge; linarith
    simpa [strip] using ten

private theorem cell_budget (tile : USq) (region : confined tile) (east north : ℕ) :
    volume (tile.closedSet ∩ cellAt east north) ≤
      normalized (100 * pixel 23 (column north) (column east)) * volume (tile.closedSet ∩ cellAt east north) +
      ((if east = 9 then normalized debt * volume (tile.closedSet ∩ cellAt east north) else 0) +
       (if north = 9 then normalized debt * volume (tile.closedSet ∩ cellAt east north) else 0)) := by
  rcases (tile.closedSet ∩ cellAt east north).eq_empty_or_nonempty with empty | ⟨point, hit, place⟩
  · simp [empty]
  obtain ⟨left, right, bottom, top⟩ := region point hit
  have ew : 9 < east + 1 := by exact_mod_cast left.trans_lt place.1.2
  have ee : east < 13 := by exact_mod_cast place.1.1.trans_lt right
  have ns : 9 < north + 1 := by exact_mod_cast bottom.trans_lt place.2.2
  have nn : north < 13 := by exact_mod_cast place.2.1.trans_lt top
  have rate := prices east ee north nn ⟨by omega, by omega⟩
  have normal : ∀ {a b : ℕ}, a ≤ b → normalized a ≤ normalized b := by
    intro first second ordered
    apply ENNReal.ofReal_le_ofReal
    exact div_le_div_of_nonneg_right (by exact_mod_cast ordered) (by positivity)
  have paid := normal rate
  rw [← normalized_add, ← normalized_add, show normalized unit = 1 by norm_num [normalized, Board49.unit]] at paid
  have scaled := mul_le_mul' paid (le_refl (volume (tile.closedSet ∩ cellAt east north)))
  by_cases col : east = 9 <;> by_cases row : north = 9 <;>
    simpa [col, row, add_mul, normalized, add_assoc] using scaled

theorem cap_join (tile : USq) (fits : tile.closedSet ⊆ box 23) (region : confined tile)
    (rails : normalized debt * (volume (tile.closedSet ∩ strip 0) + volume (tile.closedSet ∩ strip 1)) ≤
      ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, railsOnly east north tile.closedSet) :
    1 ≤ Painted42.board seed paint 10 23 tile.closedSet := by
  let area := fun east north => volume (tile.closedSet ∩ cellAt east north)
  let money := fun east north => normalized (100 * pixel 23 (column north) (column east)) * area east north
  have one : (1 : ENNReal) ≤ ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, area east north :=
    (tile_volume tile).trans (cells_cover fits)
  have separate := Finset.sum_le_sum (s := Finset.range 23) fun east _ =>
    Finset.sum_le_sum (s := Finset.range 23) fun north _ => cell_budget tile region east north
  have collapse (f : ℕ → ENNReal) (east : ℕ) :
      (∑ row ∈ Finset.range 23, if east = 9 then f row else 0) =
      if east = 9 then ∑ row ∈ Finset.range 23, f row else 0 := by
    by_cases equal : east = 9 <;> simp [equal]
  have total : 1 ≤ (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, money east north) +
      (normalized debt * (∑ north ∈ Finset.range 23, area 9 north) +
       normalized debt * (∑ east ∈ Finset.range 23, area east 9)) := by
    simpa [area, money, Finset.sum_add_distrib, Finset.mul_sum, collapse, Finset.sum_ite_eq'] using one.trans separate
  have cover := add_le_add (slice_sum tile true) (slice_sum tile false)
  change (∑ north ∈ Finset.range 23, area 9 north) + (∑ east ∈ Finset.range 23, area east 9) ≤ _ at cover
  rw [← mul_add] at total
  apply total.trans
  have joined := (show normalized debt * _ ≤ normalized debt * _ from mul_le_mul' le_rfl cover).trans rails
  rw [board_physical (tile_measurable tile) fits]
  refine (add_le_add le_rfl joined).trans ?_
  have aggregate : (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, money east north) +
        (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, railsOnly east north tile.closedSet) =
      ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, cellPhysical east north tile.closedSet := by
    simp only [← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun east _ => Finset.sum_congr rfl fun north _ =>
      (cell_split _ east north tile.closedSet (Or.inl le_rfl)).symm
  rw [aggregate]
  exact le_self_add.trans le_self_add

theorem cap_join_lists (tile : USq) (fits : tile.closedSet ⊆ box 23) (region : confined tile)
    (west south : List (Bool × ℕ × ℕ)) (unique : (west ++ south).Nodup)
    (bounds : ∀ id ∈ west ++ south, id.2.1 < 230 ∧ id.2.2 < 230)
    (westPaid : normalized debt * volume (tile.closedSet ∩ strip 0) ≤
      (west.map fun id => railTerm tile.closedSet id.1 id.2.1 id.2.2).sum)
    (southPaid : normalized debt * volume (tile.closedSet ∩ strip 1) ≤
      (south.map fun id => railTerm tile.closedSet id.1 id.2.1 id.2.2).sum) :
    1 ≤ Painted42.board seed paint 10 23 tile.closedSet := by
  apply cap_join tile fits region
  rw [mul_add]
  apply (add_le_add westPaid southPaid).trans
  simpa only [List.map_append, List.sum_append] using list_le_cells tile.closedSet (west ++ south) unique bounds

#print axioms prices
#print axioms cap_join
#print axioms cap_join_lists

end SqPack.Cap52
