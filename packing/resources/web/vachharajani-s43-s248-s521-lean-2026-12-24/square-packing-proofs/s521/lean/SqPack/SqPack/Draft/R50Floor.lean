import SqPack.Draft.R50Place

/-!
Round 50 (Fable).  THE PIXEL FLOOR (`pixel_floor`): the first line of every leaf of the cover.
For a fitted closed unit square `T` and a number `base` that is not above the pixel numerator of
any unit cell that `T` meets in positive area,

  `normalized base + (the cells' excess over base + their rails + the two wall rails) ≤ board T`,

because the cells of the closed box carry all of the area of `T`, which is at least one
(`cells_cover`, `tile_volume`).  Nothing is assumed.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.Board49

theorem tile_measurable (tile : USq) : MeasurableSet tile.closedSet := by
  have hu : Continuous tile.u := by unfold USq.u; fun_prop
  have hv : Continuous tile.v := by unfold USq.v; fun_prop
  exact ((isClosed_le hu.abs continuous_const).inter
    (isClosed_le hv.abs continuous_const)).measurableSet

theorem tile_volume (tile : USq) : 1 ≤ (volume : Measure Plane) tile.closedSet := by
  have inner : tile.openSet ⊆ tile.closedSet := fun point mem => ⟨mem.1.le, mem.2.le⟩
  calc (1 : ENNReal) = volume tile.openSet := (USq.volume_openSet tile).symm
    _ ≤ volume tile.closedSet := measure_mono inner

/-- The 529 unit cells carry all the area of a subset of the closed box. -/
theorem cells_cover {T : Set Plane} (inBox : T ⊆ box 23) :
    (volume : Measure Plane) T ≤
      ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, volume (T ∩ cellAt east north) := by
  have wall (axis : Fin 2) : (volume : Measure Plane) {point : Plane | point axis = 23} = 0 :=
    Measure.pi_hyperplane (μ := fun _ : Fin 2 => (volume : Measure ℝ)) axis 23
  have cover : T ⊆
      (⋃ east ∈ Finset.range 23, ⋃ north ∈ Finset.range 23, T ∩ cellAt east north) ∪
        ({point : Plane | point 0 = 23} ∪ {point : Plane | point 1 = 23}) := by
    intro point mem
    have fit := inBox mem
    have f0 := fit 0
    have f1 := fit 1
    by_cases right : point 0 = 23
    · exact Or.inr (Or.inl right)
    · by_cases top : point 1 = 23
      · exact Or.inr (Or.inr top)
      · refine Or.inl ?_
        have x1 : point 0 < 23 := lt_of_le_of_ne f0.2 right
        have y1 : point 1 < 23 := lt_of_le_of_ne f1.2 top
        have ex : ⌊point 0⌋₊ < 23 := (Nat.floor_lt f0.1).mpr (by push_cast; exact x1)
        have ey : ⌊point 1⌋₊ < 23 := (Nat.floor_lt f1.1).mpr (by push_cast; exact y1)
        have inCell : point ∈ cellAt ⌊point 0⌋₊ ⌊point 1⌋₊ :=
          ⟨⟨Nat.floor_le f0.1, Nat.lt_floor_add_one _⟩, ⟨Nat.floor_le f1.1, Nat.lt_floor_add_one _⟩⟩
        exact mem_iUnion₂.mpr ⟨⌊point 0⌋₊, Finset.mem_range.mpr ex,
          mem_iUnion₂.mpr ⟨⌊point 1⌋₊, Finset.mem_range.mpr ey, ⟨mem, inCell⟩⟩⟩
  calc volume T
      ≤ volume ((⋃ east ∈ Finset.range 23, ⋃ north ∈ Finset.range 23, T ∩ cellAt east north) ∪
          ({point : Plane | point 0 = 23} ∪ {point : Plane | point 1 = 23})) := measure_mono cover
    _ ≤ volume (⋃ east ∈ Finset.range 23, ⋃ north ∈ Finset.range 23, T ∩ cellAt east north) +
          volume ({point : Plane | point 0 = 23} ∪ {point : Plane | point 1 = 23}) :=
        measure_union_le _ _
    _ = volume (⋃ east ∈ Finset.range 23, ⋃ north ∈ Finset.range 23, T ∩ cellAt east north) := by
        rw [measure_union_null (wall 0) (wall 1), add_zero]
    _ ≤ ∑ east ∈ Finset.range 23, volume (⋃ north ∈ Finset.range 23, T ∩ cellAt east north) :=
        measure_biUnion_finset_le _ _
    _ ≤ ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, volume (T ∩ cellAt east north) :=
        Finset.sum_le_sum fun east _ => measure_biUnion_finset_le _ _

/-- The mass of the unit cell `(east, north)` on a set above the pixel level `base`: the excess of
its pixel over `base` times the area, and its own 20 rails. -/
def cellExcess (base east north : ℕ) (S : Set Plane) : ENNReal :=
  normalized (100 * pixel 23 (column north) (column east) - base) *
      volume (S ∩ cellAt east north) +
  (∑ phase : Fin 10, ∑ q : Fin 10,
    normalized (10 * rail 23 (railRow north phase.val) (10 * column east + q.val)) *
      volume ({x : ℝ | (![x, (north : ℝ) + (phase.val : ℝ) / 10] : Plane) ∈ S} ∩
        Ico ((east : ℝ) + (q.val : ℝ) / 10) ((east : ℝ) + ((q.val : ℝ) + 1) / 10))) +
  ∑ phase : Fin 10, ∑ q : Fin 10,
    normalized (10 * rail 23 (railRow east phase.val) (10 * column north + q.val)) *
      volume ({y : ℝ | (![(east : ℝ) + (phase.val : ℝ) / 10, y] : Plane) ∈ S} ∩
        Ico ((north : ℝ) + (q.val : ℝ) / 10) ((north : ℝ) + ((q.val : ℝ) + 1) / 10))

theorem cell_split (base east north : ℕ) (S : Set Plane)
    (low : base ≤ 100 * pixel 23 (column north) (column east) ∨
      (volume : Measure Plane) (S ∩ cellAt east north) = 0) :
    cellPhysical east north S =
      normalized base * volume (S ∩ cellAt east north) + cellExcess base east north S := by
  unfold cellPhysical cellExcess
  rcases low with fits | empty
  · have split : normalized (100 * pixel 23 (column north) (column east)) =
        normalized base + normalized (100 * pixel 23 (column north) (column east) - base) := by
      rw [normalized_add, Nat.add_sub_of_le fits]
    rw [split, add_mul]
    simp only [add_assoc]
  · rw [empty]
    simp

/-- THE PIXEL FLOOR of a fitted tile. -/
theorem pixel_floor (tile : USq) (fits : tile.closedSet ⊆ box 23) (base : ℕ)
    (low : ∀ east ∈ Finset.range 23, ∀ north ∈ Finset.range 23,
      base ≤ 100 * pixel 23 (column north) (column east) ∨
        (volume : Measure Plane) (tile.closedSet ∩ cellAt east north) = 0) :
    normalized base +
        ((∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
            cellExcess base east north tile.closedSet) +
          (∑ east ∈ Finset.range 23, topPhysical east tile.closedSet) +
          ∑ north ∈ Finset.range 23, rightPhysical north tile.closedSet) ≤
      Painted42.board seed paint 10 23 tile.closedSet := by
  have cells : ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
        cellPhysical east north tile.closedSet =
      normalized base * (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
          volume (tile.closedSet ∩ cellAt east north)) +
        ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
          cellExcess base east north tile.closedSet := by
    rw [Finset.mul_sum, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun east he => ?_
    rw [Finset.mul_sum, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun north hn => cell_split base east north _ (low east he north hn)
  have full : (1 : ENNReal) ≤ ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
      volume (tile.closedSet ∩ cellAt east north) :=
    (tile_volume tile).trans (cells_cover fits)
  have key : normalized base ≤ normalized base *
      (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
        volume (tile.closedSet ∩ cellAt east north)) := by
    calc normalized base = normalized base * 1 := (mul_one _).symm
      _ ≤ _ := by gcongr
  rw [board_physical (tile_measurable tile) fits, cells]
  calc _ ≤ normalized base * (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
          volume (tile.closedSet ∩ cellAt east north)) +
        ((∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
            cellExcess base east north tile.closedSet) +
          (∑ east ∈ Finset.range 23, topPhysical east tile.closedSet) +
          ∑ north ∈ Finset.range 23, rightPhysical north tile.closedSet) := by gcongr
    _ = _ := by simp only [add_assoc]

#print axioms cells_cover
#print axioms pixel_floor

end SqPack.Board49
