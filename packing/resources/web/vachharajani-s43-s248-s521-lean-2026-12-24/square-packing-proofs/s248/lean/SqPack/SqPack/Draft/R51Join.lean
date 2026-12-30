import SqPack.Draft.R51Rail
import SqPack.Draft.R50Dyadic

/-!
Round 51 (Fable).  THE JOIN OF A LEAF WITH THE PIXEL FLOOR.

`leaf_join`: for a fitted tile, a base level and an extra level a cell that are safe on every
cell the tile meets (`Board49.rounded_cell`), a pixel part below the extra areas and a rail part
below the rails of the cells with `1 ≤ base + (pixel part + rail part)` give mass at least one on
the painted board (`Board49.leaf_floor`).  Nothing is assumed.
-/

open MeasureTheory

noncomputable section

namespace SqPack.Ticket51

theorem leaf_join (tile : USq) (fits : tile.closedSet ⊆ box 23) (baseT : ENNReal)
    (extra : ℕ → ℕ → ENNReal)
    (safe : ∀ east ∈ Finset.range 23, ∀ north ∈ Finset.range 23,
      baseT + extra east north ≤ Board49.normalized
          (100 * Board49.pixel 23 (Board49.column north) (Board49.column east)) ∨
        (volume : Measure Plane) (tile.closedSet ∩ Board49.cellAt east north) = 0)
    (pixelPart railPart : ENNReal)
    (pixelsPaid : pixelPart ≤ ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
      extra east north * volume (tile.closedSet ∩ Board49.cellAt east north))
    (railsPaid : railPart ≤ ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
      Board49.railsOnly east north tile.closedSet)
    (total : 1 ≤ baseT + (pixelPart + railPart)) :
    1 ≤ Painted42.board Board49.seed Board49.paint 10 23 tile.closedSet := by
  have floor := Board49.leaf_floor tile fits baseT
    (fun east north => extra east north * volume (tile.closedSet ∩ Board49.cellAt east north) +
      Board49.railsOnly east north tile.closedSet)
    (fun east he north hn => Board49.rounded_cell east north tile.closedSet baseT
      (extra east north) (safe east he north hn))
  have split : (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
      (extra east north * volume (tile.closedSet ∩ Board49.cellAt east north) +
        Board49.railsOnly east north tile.closedSet)) =
      (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
        extra east north * volume (tile.closedSet ∩ Board49.cellAt east north)) +
      ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
        Board49.railsOnly east north tile.closedSet := by
    simp only [Finset.sum_add_distrib]
  have parts : pixelPart + railPart ≤ ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
      (extra east north * volume (tile.closedSet ∩ Board49.cellAt east north) +
        Board49.railsOnly east north tile.closedSet) := by
    rw [split]
    exact add_le_add pixelsPaid railsPaid
  refine total.trans (le_trans ?_ floor)
  exact add_le_add le_rfl ((parts.trans le_self_add).trans le_self_add)

#print axioms leaf_join

end SqPack.Ticket51
