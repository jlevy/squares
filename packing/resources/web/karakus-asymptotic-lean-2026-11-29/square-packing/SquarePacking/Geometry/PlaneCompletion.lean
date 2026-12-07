module

public import SquarePacking.Geometry.RealExteriorGrid

/-! # The common geometric data of the two exterior completions -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking.Packing

/-- A plane packing obtained by adjoining axis-aligned tiles outside the original
rectangle, preserving the uncovered area. -/
structure PlaneCompletion {ι : Type*} [Fintype ι] {a b : ℝ} (P : Packing ι a b) (κ : Type*) where
  exterior : κ → UnitSquare
  outside : ∀ j, Disjoint (exterior j).openTile (rect a b)
  untilted : ∀ j, (exterior j).inclination = 0
  disjoint : Pairwise fun i j => Disjoint ((Sum.elim P.tile exterior) i).openTile
    ((Sum.elim P.tile exterior) j).openTile
  uncovered : volume (⋃ i, ((Sum.elim P.tile exterior) i).closedTile)ᶜ = ENNReal.ofReal P.waste

abbrev PlaneCompletion.tiles {ι κ : Type*} [Fintype ι] {a b : ℝ} {P : Packing ι a b}
    (Q : P.PlaneCompletion κ) := Sum.elim P.tile Q.exterior

theorem PlaneCompletion.tilted {ι κ : Type*} [Fintype ι] {a b : ℝ} {P : Packing ι a b}
    (Q : P.PlaneCompletion κ) (i : ι ⊕ κ) (hi : (Q.tiles i).inclination ≠ 0) :
    (Q.tiles i).openTile ⊆ rect a b := by
  cases i with
  | inl j => exact (P.tile j).openTile_subset_closedTile.trans (P.contained j)
  | inr j => exact (hi (Q.untilted j)).elim

def integerCompletion {ι : Type*} [Fintype ι] {a b : ℕ} (P : Packing ι a b) :
    P.PlaneCompletion (ExteriorIndex a b) where
  exterior z := gridSquare z.val
  outside z := (exterior_separation z).1
  untilted z := gridSquare_inclination z.val
  disjoint := P.gridCompletion_disjoint
  uncovered := P.volume_gridCompletion_uncovered

def realCompletion {ι : Type*} [Fintype ι] {a b : ℝ} (P : Packing ι a b)
    (ha : 0 ≤ a) (hb : 0 ≤ b) : P.PlaneCompletion (ExteriorQuadrant × (ℕ × ℕ)) where
  exterior z := z.1.cell a b z.2
  outside z := z.1.openTile_disjoint_rect a b z.2
  untilted z := gridSquare_inclination (z.1.gridIndex z.2)
  disjoint := P.pinwheelCompletion_disjoint ha hb
  uncovered := P.volume_pinwheelCompletion_uncovered ha

end SquarePacking.Packing
