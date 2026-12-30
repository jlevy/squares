import SqPack.Draft.R50Panel

/-!
Round 50 (Fable).  The reference board on a measurable subset of the closed box `[0, 23]^2` is a
FINITE sum of panels (`board_eq_sum`): the panels `(east, north)` with `east, north ≤ 23`; every
other panel gives the set no mass (`panel_outside`).  Nothing is assumed.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.Board49

theorem segMap_cell (vertical : Bool) (phase : Fin 10) {pos : ℝ} (inside : pos ∈ Ico (0:ℝ) 1) :
    segMap vertical phase pos ∈ cell := by
  have small : (phase.val : ℝ) + 1 ≤ 10 := by exact_mod_cast phase.isLt
  have nonneg : (0:ℝ) ≤ phase.val := Nat.cast_nonneg _
  have tenth : (phase.val : ℝ) / 10 ∈ Ico (0:ℝ) 1 := ⟨by positivity, by linarith⟩
  cases vertical
  · have p0 : segMap false phase pos 0 = pos := by simp [segMap]
    have p1 : segMap false phase pos 1 = (phase.val : ℝ) / 10 := by simp [segMap]
    show segMap false phase pos 0 ∈ Ico (0:ℝ) 1 ∧ segMap false phase pos 1 ∈ Ico (0:ℝ) 1
    rw [p0, p1]
    exact ⟨inside, tenth⟩
  · have p0 : segMap true phase pos 0 = (phase.val : ℝ) / 10 := by simp [segMap]
    have p1 : segMap true phase pos 1 = pos := by simp [segMap]
    show segMap true phase pos 0 ∈ Ico (0:ℝ) 1 ∧ segMap true phase pos 1 ∈ Ico (0:ℝ) 1
    rw [p0, p1]
    exact ⟨tenth, inside⟩

/-- A panel gives no mass to a set that its translated cell does not meet. -/
theorem panel_outside (idx : Painted42.Lattice) {S : Set Plane} (hS : MeasurableSet S)
    (out : ∀ point ∈ cell, Painted42.place idx point ∉ S) :
    Painted42.panel seed paint 10 23 idx S = 0 := by
  have area : (Painted42.place idx) ⁻¹' S ∩ cell = ∅ := by
    ext point
    simp only [mem_inter_iff, mem_preimage, mem_empty_iff_false, iff_false, not_and]
    exact fun inS inCell => out point inCell inS
  have seg (vertical : Bool) (phase : Fin 10) :
      (segMap vertical phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩ Ico (0:ℝ) 1 = ∅ := by
    ext pos
    simp only [mem_inter_iff, mem_preimage, mem_empty_iff_false, iff_false, not_and]
    exact fun inS inside => out _ (segMap_cell vertical phase inside) inS
  rw [panel_split idx hS, area]
  simp only [seg]
  simp

/-- The lattice points whose panels can meet the closed reference box. -/
def grid : Finset Painted42.Lattice :=
  (Finset.range 24 ×ˢ Finset.range 24).image fun pair => ![(pair.1 : ℤ), (pair.2 : ℤ)]

/-- ON THE CLOSED BOX THE REFERENCE BOARD IS A FINITE SUM OF PANELS. -/
theorem board_eq_sum {S : Set Plane} (hS : MeasurableSet S) (inBox : S ⊆ box 23) :
    Painted42.board seed paint 10 23 S =
      ∑ east ∈ Finset.range 24, ∑ north ∈ Finset.range 24,
        Painted42.panel seed paint 10 23 ![(east : ℤ), (north : ℤ)] S := by
  have outside : ∀ idx ∉ grid, Painted42.panel seed paint 10 23 idx S = 0 := by
    intro idx notGrid
    unfold grid at notGrid
    refine panel_outside idx hS fun point inCell inS => notGrid ?_
    have fit := inBox inS
    have inCell' : point 0 ∈ Ico (0:ℝ) 1 ∧ point 1 ∈ Ico (0:ℝ) 1 := inCell
    have range (axis : Fin 2) (lo : 0 ≤ point axis) (hi : point axis < 1) :
        0 ≤ idx axis ∧ idx axis < 24 := by
      have both := fit axis
      have placed : Painted42.place idx point axis = point axis + (idx axis : ℝ) := by
        simp [Painted42.place, Painted42.displacement]
      rw [placed] at both
      constructor
      · have real : (-1 : ℝ) < (idx axis : ℝ) := by linarith [both.1]
        have int : (-1 : ℤ) < idx axis := by exact_mod_cast real
        omega
      · have real : (idx axis : ℝ) < 24 := by linarith [both.2]
        exact_mod_cast real
    obtain ⟨e0, e1⟩ := range 0 inCell'.1.1 inCell'.1.2
    obtain ⟨n0, n1⟩ := range 1 inCell'.2.1 inCell'.2.2
    refine Finset.mem_image.mpr ⟨((idx 0).toNat, (idx 1).toNat), ?_, ?_⟩
    · simp only [Finset.mem_product, Finset.mem_range]
      omega
    · funext axis
      fin_cases axis
      · simp [Int.toNat_of_nonneg e0, e0]
      · simp [Int.toNat_of_nonneg n0, n0]
  have inj : ∀ x ∈ Finset.range 24 ×ˢ Finset.range 24, ∀ y ∈ Finset.range 24 ×ˢ Finset.range 24,
      (![(x.1 : ℤ), (x.2 : ℤ)] : Painted42.Lattice) = ![(y.1 : ℤ), (y.2 : ℤ)] → x = y := by
    intro x _ y _ same
    have first := congrFun same 0
    have second := congrFun same 1
    simp at first second
    exact Prod.ext (by exact_mod_cast first) (by exact_mod_cast second)
  rw [Painted42.board, Measure.sum_apply _ hS, tsum_eq_sum outside, grid, Finset.sum_image inj,
    Finset.sum_product]

#print axioms panel_outside
#print axioms board_eq_sum

end SqPack.Board49
