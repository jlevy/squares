import SqPack.O1.GridFold

/-!
# The small turns, in one corner

`Grid.Near` asks for the tiles with a small turn and the centre in the left half of the rectangle, so three walls matter.  Team 1's proof
for the board of side 23 has the centre in the lower left quarter, where two walls matter.  A tile in the upper left quarter, reflected in
the horizontal middle line and then in the diagonal, keeps its turn and comes to the lower left quarter of the table with its two axes
exchanged.  So the condition splits into two of the same form, one for the table and one for the exchanged table.

* `Grid.turned_measure` : a set and its mirror image in the diagonal have the same mass on the table and on the exchanged table;
* `Grid.near_of_quarters` : the two corner conditions give `Grid.Near`.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

/-- The table with its two axes exchanged. -/
def Grid.turned (T : Grid) : Grid := ⟨T.B, T.w, fun i j => T.h j i, fun i j => T.v j i, fun i j => T.c j i⟩

theorem exchange_preserves : MeasurePreserving exchange (volume : Measure Plane) volume := by
  have a : MeasurePreserving (MeasurableEquiv.finTwoArrow (α := ℝ)) volume volume := volume_preserving_finTwoArrow ℝ
  have b : MeasurePreserving (Prod.swap : ℝ × ℝ → ℝ × ℝ) volume volume := Measure.measurePreserving_swap
  have c : MeasurePreserving (MeasurableEquiv.finTwoArrow (α := ℝ)).symm volume volume := MeasurePreserving.symm _ a
  have same : exchange = (MeasurableEquiv.finTwoArrow (α := ℝ)).symm ∘ Prod.swap ∘ (MeasurableEquiv.finTwoArrow (α := ℝ)) := by
    funext p i
    fin_cases i <;> rfl
  rw [same]
  exact c.comp (b.comp a)

/-- A set and its mirror image in the diagonal have the same mass on the table and on the exchanged table. -/
theorem Grid.turned_measure (T : Grid) {S : Set Plane} (meas : MeasurableSet S) :
    T.turned.measure (exchange ⁻¹' S) = T.measure S := by
  have shifted : MeasurableSet (exchange ⁻¹' S) := exchange_preserves.measurable meas
  have cells : ∀ i j : ℕ, (volume : Measure Plane) (exchange ⁻¹' S ∩ unitCell i j) = volume (S ∩ unitCell j i) := by
    intro i j
    have regular : MeasurableSet (S ∩ unitCell j i) := meas.inter (measurable_unitCell _ _)
    rw [← exchange_preserves.measure_preimage regular.nullMeasurableSet]
    refine congrArg _ (Set.ext fun p => ?_)
    exact and_congr_right fun _ => and_comm
  have one : ∑ i ∈ Finset.range (10*T.B+1), ∑ j ∈ Finset.range (10*T.w), ((T.h j i : ℕ) : ENNReal) *
        volume (colOf (exchange ⁻¹' S) i ∩ tenth j) =
      ∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf S j ∩ tenth i) := by
    rw [Finset.sum_comm]
    rfl
  have two : ∑ i ∈ Finset.range (10*T.B), ∑ j ∈ Finset.range (10*T.w+1), ((T.v j i : ℕ) : ENNReal) *
        volume (rowOf (exchange ⁻¹' S) j ∩ tenth i) =
      ∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf S i ∩ tenth j) := by
    rw [Finset.sum_comm]
    rfl
  have three : ∑ i ∈ Finset.range T.B, ∑ j ∈ Finset.range T.w, ((T.c j i : ℕ) : ENNReal) *
        volume (exchange ⁻¹' S ∩ unitCell i j) =
      ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (S ∩ unitCell i j) := by
    rw [Finset.sum_comm]
    exact Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => by rw [cells j i]
  have whole : T.turned.mass (exchange ⁻¹' S) =
      (∑ i ∈ Finset.range (10*T.B+1), ∑ j ∈ Finset.range (10*T.w), ((T.h j i : ℕ) : ENNReal) *
        volume (colOf (exchange ⁻¹' S) i ∩ tenth j)) +
      (∑ i ∈ Finset.range (10*T.B), ∑ j ∈ Finset.range (10*T.w+1), ((T.v j i : ℕ) : ENNReal) *
        volume (rowOf (exchange ⁻¹' S) j ∩ tenth i)) +
      ∑ i ∈ Finset.range T.B, ∑ j ∈ Finset.range T.w, ((T.c j i : ℕ) : ENNReal) * volume (exchange ⁻¹' S ∩ unitCell i j) :=
    T.turned.mass_apply shifted
  rw [T.turned.measure_apply, T.measure_apply, whole, T.mass_apply meas, one, two, three]
  first | ring | (congr 2; exact add_comm _ _)

/-- The tile reflected in the horizontal middle line and then in the diagonal: the turn stays. -/
def quarterTile (b : ℝ) (tile : USq) : USq := ⟨b - tile.y, tile.x, tile.angle⟩

theorem quarter_closed (b : ℝ) (tile : USq) :
    (quarterTile b tile).closedSet = exchange ⁻¹' (upDown b ⁻¹' tile.closedSet) := by
  ext p
  have cu : (quarterTile b tile).u p = -tile.v (upDown b (exchange p)) := by
    show (p 0 - (b - tile.y)) * Real.cos tile.angle + (p 1 - tile.x) * Real.sin tile.angle =
      -(-(p 1 - tile.x) * Real.sin tile.angle + ((b - p 0) - tile.y) * Real.cos tile.angle)
    ring
  have cv : (quarterTile b tile).v p = tile.u (upDown b (exchange p)) := by
    show -(p 0 - (b - tile.y)) * Real.sin tile.angle + (p 1 - tile.x) * Real.cos tile.angle =
      (p 1 - tile.x) * Real.cos tile.angle + ((b - p 0) - tile.y) * Real.sin tile.angle
    ring
  show |(quarterTile b tile).u p| ≤ 1/2 ∧ |(quarterTile b tile).v p| ≤ 1/2 ↔
    |tile.u (upDown b (exchange p))| ≤ 1/2 ∧ |tile.v (upDown b (exchange p))| ≤ 1/2
  rw [cu, cv, abs_neg]
  exact and_comm

/-- The small turns with the centre in the lower left quarter: `tan (angle / 2) ≤ 1/32`. -/
def Grid.NearQuarter (T : Grid) : Prop := ∀ (tile : USq) (turn : ℝ), tile.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)] →
  tile.x ≤ (T.w:ℝ)/2 → tile.y ≤ (T.B:ℝ)/2 → 0 ≤ turn → turn ≤ 1/32 → Real.cos tile.angle * (1 + turn ^ 2) = 1 - turn ^ 2 →
  Real.sin tile.angle * (1 + turn ^ 2) = 2 * turn → 1 ≤ T.measure tile.closedSet

/-- **The small turns of a symmetric table from its corner and the corner of the exchanged table.** -/
theorem Grid.near_of_quarters (T : Grid) (sym : T.Mirrored) (plain : T.NearQuarter) (turned : T.turned.NearQuarter) : T.Near := by
  intro tile turn fits left zero small cf sf
  rcases le_total tile.y ((T.B:ℝ)/2) with low | high
  · exact plain tile turn fits left low zero small cf sf
  · have inside : (quarterTile T.B tile).closedSet ⊆ rect ![(T.turned.w:ℝ), (T.turned.B:ℝ)] := by
      intro p mem
      rw [quarter_closed] at mem
      have image : upDown T.B (exchange p) ∈ tile.closedSet := mem
      obtain ⟨⟨a, b⟩, c, d⟩ := in_rect.mp (fits image)
      have a' : 0 ≤ p 1 := a
      have b' : p 1 ≤ (T.w:ℝ) := b
      have c' : 0 ≤ (T.B:ℝ) - p 0 := c
      have d' : (T.B:ℝ) - p 0 ≤ (T.B:ℝ) := d
      have there : p ∈ rect ![(T.B:ℝ), (T.w:ℝ)] := in_rect.mpr ⟨⟨by linarith, by linarith⟩, a', b'⟩
      exact there
    have west : (quarterTile T.B tile).x ≤ (T.turned.w:ℝ)/2 := by
      show (T.B:ℝ) - tile.y ≤ (T.B:ℝ)/2
      linarith
    have south : (quarterTile T.B tile).y ≤ (T.turned.B:ℝ)/2 := left
    have found := turned (quarterTile T.B tile) turn inside west south zero small cf sf
    rw [quarter_closed, T.turned_measure ((upDown_preserves _).measurable (measurable_tile tile)),
      T.mirror_y sym (measurable_tile tile)] at found
    exact found

#print axioms Grid.turned_measure
#print axioms Grid.near_of_quarters

end SqPack.O1
