import SqPack.Draft.R26Periodic

noncomputable section

open MeasureTheory Set

namespace SqPack.Funded.Periodic

def center (tile : USq) (axis : Fin 2) : ℝ := ![tile.x, tile.y] axis

theorem reach_axis {tile : USq} {point : Plane} (mem : point ∈ tile.closedSet) (axis : Fin 2) :
    |point axis-center tile axis| < 71/100 := by
  obtain ⟨east,north⟩ := R25Repair.reach mem
  fin_cases axis <;> assumption

def internal (side : ℝ) (tile : USq) (axis : Fin 2) : Prop :=
  ∀ point ∈ tile.closedSet, point axis ∈ Ioo 6 (side-6)

theorem near_or_internal {side : ℝ} (large : 15 ≤ side) (tile : USq) (axis : Fin 2)
    (folded : center tile axis ≤ side/2) : center tile axis < 671/100 ∨ internal side tile axis := by
  by_cases near : center tile axis < 671/100
  · exact Or.inl near
  · right
    intro point mem
    obtain ⟨west,east⟩ := abs_lt.mp (reach_axis mem axis)
    exact ⟨by linarith, by linarith⟩

theorem nonpure_centers {side : ℝ} (large : 15 ≤ side) {tile : USq}
    (foldX : tile.x ≤ side/2) (foldY : tile.y ≤ side/2) (cornerTile : ¬ R25Repair.pureStrip side tile) :
    tile.x < 671/100 ∧ tile.y < 671/100 := by
  exact ⟨(near_or_internal large tile 0 foldX).resolve_right (fun inside => cornerTile (Or.inl inside)),
    (near_or_internal large tile 1 foldY).resolve_right (fun inside => cornerTile (Or.inr inside))⟩

theorem wall_phase (coord : ℝ) : ∃ shift : ℤ, 7 ≤ coord-(shift:ℝ) ∧ coord-(shift:ℝ) < 8 := by
  refine ⟨⌊coord-7⌋, ?_, ?_⟩
  · linarith only [Int.floor_le (coord-7)]
  · linarith only [Int.lt_floor_add_one (coord-7)]

theorem wall_window (tile : USq) (axis : Fin 2) : ∃ shift : ℤ,
    7 ≤ center tile axis-(shift:ℝ) ∧ center tile axis-(shift:ℝ) < 8 ∧
    ∀ point ∈ tile.closedSet, point axis-(shift:ℝ) ∈ Ioo 6 9 := by
  obtain ⟨shift,west,east⟩ := wall_phase (center tile axis)
  refine ⟨shift,west,east,?_⟩
  intro point mem
  obtain ⟨lower,upper⟩ := abs_lt.mp (reach_axis mem axis)
  exact ⟨by linarith, by linarith⟩

theorem wall_support {tile : USq} {phase depth : Fin 2} {shift : ℤ} (west : 7 ≤ center tile phase-(shift:ℝ))
    (east : center tile phase-(shift:ℝ) < 8) (near : center tile depth < 33/5) {point : Plane} (mem : point ∈ tile.closedSet) :
    point phase-(shift:ℝ) ∈ Ioo (629/100) (871/100) ∧ point depth < 731/100 := by
  obtain ⟨left,right⟩ := abs_lt.mp (reach_axis mem phase)
  have top := (abs_lt.mp (reach_axis mem depth)).2
  exact ⟨⟨by linarith,by linarith⟩,by linarith⟩

def interiorPatch (extra : ℕ) := rectangle (58/10) ((extra:ℝ)+15-58/10) (58/10) ((extra:ℝ)+15-58/10)

theorem middle_funded (extra : ℕ) {tile : USq} (inside : tile.closedSet ⊆ interiorPatch extra) :
    (unit : ENNReal) ≤ raw extra tile.closedSet := by
  have area : 1 ≤ middle extra tile.closedSet := rectArea_of_inside tile inside
  calc
    (unit : ENNReal) = (unit : ENNReal)*1 := (mul_one _).symm
    _ ≤ (unit : ENNReal)*middle extra tile.closedSet := mul_le_mul_of_nonneg_left area zero_le
    _ ≤ raw extra tile.closedSet := by
      simp only [raw, Measure.add_apply, Measure.smul_apply, smul_eq_mul]
      exact le_add_self

theorem inside_depth {side : ℝ} (large : 15 ≤ side) {tile : USq} (axis : Fin 2)
    (deep : 33/5 ≤ center tile axis) (folded : center tile axis ≤ side/2) {point : Plane}
    (mem : point ∈ tile.closedSet) : point axis ∈ Icc (58/10) (side-58/10) := by
  obtain ⟨lower,upper⟩ := abs_lt.mp (reach_axis mem axis)
  exact ⟨by linarith, by linarith⟩

theorem folded_pure_chart (extra : ℕ) {tile : USq} (foldX : tile.x ≤ ((extra:ℝ)+15)/2)
    (foldY : tile.y ≤ ((extra:ℝ)+15)/2) (pure : R25Repair.pureStrip ((extra:ℝ)+15) tile) :
    (internal ((extra:ℝ)+15) tile 0 ∧ tile.y < 33/5) ∨
    (internal ((extra:ℝ)+15) tile 1 ∧ tile.x < 33/5) ∨ tile.closedSet ⊆ interiorPatch extra := by
  have large : (15 : ℝ) ≤ (extra:ℝ)+15 := by linarith only [Nat.cast_nonneg (α := ℝ) extra]
  rcases pure with along | across
  · by_cases near : tile.y < 33/5
    · exact Or.inl ⟨along,near⟩
    · right; right
      intro point mem
      obtain ⟨west,east⟩ := along point mem
      exact ⟨⟨by linarith,by linarith⟩, inside_depth large 1 (le_of_not_gt near) foldY mem⟩
  · by_cases near : tile.x < 33/5
    · exact Or.inr (Or.inl ⟨across,near⟩)
    · right; right
      intro point mem
      obtain ⟨south,north⟩ := across point mem
      exact ⟨inside_depth large 0 (le_of_not_gt near) foldX mem, ⟨by linarith,by linarith⟩⟩

#print axioms nonpure_centers
#print axioms wall_window
#print axioms wall_support
#print axioms middle_funded
#print axioms folded_pure_chart

end SqPack.Funded.Periodic
