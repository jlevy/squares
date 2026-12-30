import SqPack.Draft.R51Inject

open Set MeasureTheory

noncomputable section

namespace SqPack.Flat51

open Board49 Ticket51

def pixelRate (east north : ℕ) := pixel 23 (column north) (column east)
def rowIndex (normal : ℕ) := railRow (normal / 10) (normal % 10)
def colIndex (segment : ℕ) := 10 * column (segment / 10) + segment % 10
def railRate (normal segment : ℕ) := rail 23 (rowIndex normal) (colIndex segment)
def panel (region : Set Plane) (east north : ℕ) :=
  normalized (100 * pixelRate east north) * volume (region ∩ cellAt east north)
def areas (region : Set Plane) := ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, panel region east north
def lines (vertical : Bool) (region : Set Plane) :=
  ∑ normal ∈ Finset.range 231, ∑ segment ∈ Finset.range 230, railTerm region vertical normal segment

private theorem wall_cell (region : Set Plane) (idx : ℕ) (phase : Fin 10) (axis : Bool) :
    railTerm region axis 230 (10*idx + phase.val) = normalized (10*rail 23 230 (10*column idx+phase.val)) *
      volume ((if axis then {v : ℝ | (![23,v] : Plane) ∈ region} else {v : ℝ | (![v,23] : Plane) ∈ region}) ∩
        Ico ((idx : ℝ)+(phase : ℝ)/10) ((idx : ℝ)+((phase : ℝ)+1)/10)) := by
  have bound := phase.isLt
  have div : (10*idx+phase.val)/10 = idx := by omega
  have mod : (10*idx+phase.val)%10 = phase.val := by omega
  cases axis <;> simp only [railTerm,boardSection,div,mod] <;> norm_num [railRow]

theorem board_flat {region : Set Plane} (regular : MeasurableSet region) (fits : region ⊆ box 23) :
    Painted42.board seed paint 10 23 region = areas region + lines false region + lines true region := by
  have split (east north : ℕ) : cellPhysical east north region = panel region east north + railsOnly east north region :=
    cell_split _ _ _ _ (Or.inl le_rfl)
  have top (idx : ℕ) : topPhysical idx region = ∑ phase : Fin 10, railTerm region false 230 (10*idx+phase.val) := by
    unfold topPhysical
    apply Finset.sum_congr rfl; intro phase _
    simpa using (wall_cell region idx phase false).symm
  have right (idx : ℕ) : rightPhysical idx region = ∑ phase : Fin 10, railTerm region true 230 (10*idx+phase.val) := by
    unfold rightPhysical
    apply Finset.sum_congr rfl; intro phase _
    simpa using (wall_cell region idx phase true).symm
  rw [board_physical regular fits]
  simp only [split,Finset.sum_add_distrib,top,right]
  rw [cells_eq, sum_tens (railTerm region false 230), sum_tens (railTerm region true 230)]
  have edge (axis : Bool) : lines axis region =
      (∑ normal ∈ Finset.range 230, ∑ segment ∈ Finset.range 230, railTerm region axis normal segment) +
      ∑ segment ∈ Finset.range 230, railTerm region axis 230 segment := Finset.sum_range_succ _ 230
  rw [edge,edge]
  unfold areas
  ac_rfl

private theorem pixel_index : ∀ idx, idx < 23 → min (column (22-idx)) (22-column (22-idx)) =
    min (column idx) (22-column idx) := by decide +kernel

private theorem row_index : ∀ idx, idx < 231 → min (rowIndex (230-idx)) (230-rowIndex (230-idx)) =
    min (rowIndex idx) (230-rowIndex idx) := by decide +kernel

private theorem col_index : ∀ idx, idx < 230 → min (colIndex (229-idx)) (229-colIndex (229-idx)) =
    min (colIndex idx) (229-colIndex idx) := by decide +kernel

theorem pixel_reflect (east north : ℕ) (inside : north < 23) : pixelRate east (22-north) = pixelRate east north := by
  unfold pixelRate pixel
  simp only [show 23-1=22 by decide, pixel_index north inside]

theorem pixel_swap (east north : ℕ) : pixelRate north east = pixelRate east north := by
  unfold pixelRate pixel
  simp only [min_comm, max_comm]

theorem rail_normal (normal segment : ℕ) (inside : normal < 231) : railRate (230-normal) segment = railRate normal segment := by
  unfold railRate rail
  simp only [show 10*23=230 by decide, row_index normal inside]

theorem rail_segment (normal segment : ℕ) (inside : segment < 230) : railRate normal (229-segment) = railRate normal segment := by
  unfold railRate rail
  simp only [show 10*23-1=229 by decide, col_index segment inside]

#print axioms board_flat
#print axioms pixel_reflect
#print axioms pixel_swap
#print axioms rail_normal
#print axioms rail_segment

end SqPack.Flat51
