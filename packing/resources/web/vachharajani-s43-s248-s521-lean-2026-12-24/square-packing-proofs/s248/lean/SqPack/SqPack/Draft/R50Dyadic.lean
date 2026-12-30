import SqPack.Draft.R50Floor

open MeasureTheory Set

noncomputable section

namespace SqPack.Board49

def ticks (den count : ℕ) : ENNReal := ENNReal.ofReal ((count : ℝ) / den)

theorem rounded_density (den base value physical : ℕ) (denPos : 0 < den) (low : base ≤ value)
    (floor : unit * value ≤ den * physical) :
    ticks den base + ticks den (value - base) ≤ normalized physical := by
  have pos : (0 : ℝ) < den := by exact_mod_cast denPos
  have unitPos : (0 : ℝ) < unit := by norm_num [unit]
  unfold ticks normalized
  rw [← ENNReal.ofReal_add (by positivity) (by positivity), ← add_div, Nat.cast_sub low]
  apply ENNReal.ofReal_le_ofReal
  rw [show (base : ℝ) + (value - base) = value by ring, div_le_div_iff₀ pos unitPos]
  have cast : (unit : ℝ) * value ≤ (den : ℝ) * physical := by exact_mod_cast floor
  linarith only [cast]

def railsOnly (east north : ℕ) (S : Set Plane) : ENNReal :=
  cellExcess (100 * pixel 23 (column north) (column east)) east north S

theorem rounded_cell (east north : ℕ) (S : Set Plane) (base extra : ENNReal)
    (safe : base + extra ≤ normalized (100 * pixel 23 (column north) (column east)) ∨
      (volume : Measure Plane) (S ∩ cellAt east north) = 0) :
    base * volume (S ∩ cellAt east north) +
      (extra * volume (S ∩ cellAt east north) + railsOnly east north S) ≤ cellPhysical east north S := by
  rw [cell_split (100 * pixel 23 (column north) (column east)) east north S (Or.inl le_rfl),
    ← add_assoc, ← add_mul]
  apply add_le_add _ (le_refl _)
  rcases safe with low | empty
  · gcongr
  · simp [empty]

theorem leaf_floor (tile : USq) (fits : tile.closedSet ⊆ box 23) (base : ENNReal)
    (credit : ℕ → ℕ → ENNReal)
    (paid : ∀ east ∈ Finset.range 23, ∀ north ∈ Finset.range 23,
      base * volume (tile.closedSet ∩ cellAt east north) + credit east north ≤
        cellPhysical east north tile.closedSet) :
    base + ((∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, credit east north) +
      (∑ east ∈ Finset.range 23, topPhysical east tile.closedSet) +
      ∑ north ∈ Finset.range 23, rightPhysical north tile.closedSet) ≤
      Painted42.board seed paint 10 23 tile.closedSet := by
  have full := (tile_volume tile).trans (cells_cover fits)
  have lower : base ≤ base * (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
      volume (tile.closedSet ∩ cellAt east north)) := by
    calc base = base * 1 := (mul_one base).symm
         _ ≤ _ := by gcongr
  have sumPaid : base * (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
      volume (tile.closedSet ∩ cellAt east north)) +
      (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, credit east north) ≤
      ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, cellPhysical east north tile.closedSet := by
    simp only [Finset.mul_sum, ← Finset.sum_add_distrib]
    exact Finset.sum_le_sum fun east he => Finset.sum_le_sum fun north hn => paid east he north hn
  rw [board_physical (tile_measurable tile) fits]
  simp only [← add_assoc]
  exact add_le_add (add_le_add ((add_le_add lower le_rfl).trans sumPaid) le_rfl) le_rfl

#print axioms rounded_density
#print axioms rounded_cell
#print axioms leaf_floor

end SqPack.Board49
