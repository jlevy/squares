import SqPack.Draft.R51RootGrid

open MeasureTheory

noncomputable section

namespace SqPack.Atlas51

open Flat51

def edge (idx : ℕ) : ℚ := (#[1/32, 9/256, 5/128, 11/256, 3/64, 13/256, 7/128, 15/256, 1/16, 17/256, 9/128, 19/256, 5/64, 21/256, 11/128, 23/256, 3/32, 25/256, 13/128, 27/256, 7/64, 29/256, 15/128, 31/256, 1/8, 33/256, 17/128, 35/256, 9/64, 37/256, 19/128, 39/256, 5/32, 41/256, 21/128, 43/256, 11/64, 45/256, 23/128, 47/256, 3/16, 49/256, 25/128, 51/256, 13/64, 53/256, 27/128, 55/256, 7/32, 57/256, 29/128, 59/256, 15/64, 61/256, 31/128, 63/256, 1/4, 65/256, 33/128, 67/256, 17/64, 69/256, 35/128, 71/256, 9/32, 73/256, 37/128, 75/256, 19/64, 77/256, 39/128, 79/256, 5/16, 81/256, 41/128, 83/256, 167/512, 21/64, 85/256, 43/128, 87/256, 11/32, 89/256, 45/128, 91/256, 23/64, 93/256, 47/128, 95/256, 3/8, 97/256, 49/128, 99/256, 25/64, 101/256, 51/128, 103/256, 13/32, 105/256, 53/128, 207106781187/500000000000] : Array ℚ)[idx]?.getD 0

def start (idx : ℕ) : ℕ := (#[5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7] : Array ℕ)[idx]?.getD 0

theorem bounds : ∀ idx, idx < 100 → start idx < 115 ∧ Starts (start idx) (edge idx) ∧ Starts (start idx) (edge (idx+1)) := by decide +kernel

def Near := ∀ (tile : USq) (turn : ℝ), tile.closedSet ⊆ box 23 → Pose tile turn → turn ≤ 1/32 → 1 ≤ board tile.closedSet

def PositiveRoots := ∀ idx, idx < 100 → ∀ east, start idx ≤ east → east < 115 → ∀ north, start idx ≤ north → north < 115 →
  Paid (root east north (edge idx) (edge (idx+1)))

theorem cover (near : Near) (roots : PositiveRoots) : IsMeasureCover 23 board := by
  apply cover_of_folded
  intro tile turn fits pose
  by_cases small : turn ≤ 1/32
  · exact near tile turn fits pose small
  · have first : edge 0 = 1/32 := by decide +kernel
    have last : edge 100 = 207106781187/500000000000 := by decide +kernel
    have lo : (edge 0 : ℝ) ≤ turn := by rw [first]; push_cast; exact (not_le.mp small).le
    have hi : turn ≤ (edge 100 : ℝ) := by rw [last]; push_cast; exact pose.diagonal.trans diagonal_enclosure
    obtain ⟨idx,within,left,right⟩ := span_index (fun idx => (edge idx : ℝ)) turn lo (by decide : 0 < 100) hi
    obtain ⟨inside,one,two⟩ := bounds idx within
    exact root_dispatch (start idx) (edge idx) (edge (idx+1)) inside one two (roots idx within) tile turn fits pose left right

theorem deficit_of_sections (near : Near) (roots : PositiveRoots) {side : ℕ} (wide : 22 ≤ side) : IsOptimal (side^2-7) side :=
  Board49.deficit_of_cover (cover near roots) wide

#print axioms bounds
#print axioms cover
#print axioms deficit_of_sections

end SqPack.Atlas51
