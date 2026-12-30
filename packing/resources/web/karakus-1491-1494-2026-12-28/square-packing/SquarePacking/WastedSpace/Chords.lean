module

public import SquarePacking.WastedSpace.Chords.Obstruction
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # One and two freely chosen orientations

The constant for one orientation is independent of the angle. For two,
the same chord argument controls the largest inclination in terms of
the waste and the two offsets from the integers.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking.WastedSpace
namespace Chords

variable {k n : ℕ} {L r : ℝ} (P : Packing (Fin n) L L)

theorem same_inclination {q q' : UnitSquare} (h : orientation q.angle = orientation q'.angle) :
    q.inclination = q'.inclination := by
  rw [q.inclination_eq_orientationDist,q'.inclination_eq_orientationDist,orientationDist,
    orientationDist,h]

theorem one_angle (h : P.UsesAtMost 1) :
    ∃ θ, (∀ i, |θ| ≤ (P.tile i).inclination) ∧ separated P θ 1 := by
  obtain ⟨S,card,mem⟩ := h
  by_cases e : Nonempty (Fin n)
  · obtain ⟨i⟩ := e
    have eq (j) := Finset.card_le_one.mp card _ (mem i) _ (mem j)
    exact ⟨(P.tile i).signedAngle, fun j => by
      rw [UnitSquare.abs_signedAngle,same_inclination (eq j)],
      fun j => Or.inl (by rw [aligned,UnitSquare.orientation_signedAngle,eq j])⟩
  · exact ⟨0,fun j => (e ⟨j⟩).elim,fun j => (e ⟨j⟩).elim⟩

/-- For a two-orientation packing, the second inclination controls all
tiles. This includes opposite signed angles of the same magnitude. -/
theorem two_angles (h : P.UsesAtMost 2) :
    ∃ θ b, b ≤ 1 ∧ (∀ i, |θ| ≤ (P.tile i).inclination) ∧ separated P θ b ∧
      ∀ i, (P.tile i).inclination ≤ b := by
  classical
  obtain ⟨S,card,mem⟩ := h
  by_cases e : Nonempty (Fin n)
  · obtain ⟨i,_,minim⟩ := Finset.exists_min_image Finset.univ
      (fun i => (P.tile i).inclination) (by exact Finset.univ_nonempty_iff.mpr e)
    obtain ⟨j,_,maxim⟩ := Finset.exists_max_image Finset.univ
      (fun i => (P.tile i).inclination) (by exact Finset.univ_nonempty_iff.mpr e)
    refine ⟨(P.tile i).signedAngle,(P.tile j).inclination,
      by linarith [(P.tile j).inclination_le,Real.pi_lt_four],
      fun a => by rw [UnitSquare.abs_signedAngle]; exact minim a (Finset.mem_univ _),
      ?_,fun a => maxim a (Finset.mem_univ _)⟩
    intro a
    rw [aligned,UnitSquare.orientation_signedAngle]
    by_cases ha : orientation (P.tile a).angle = orientation (P.tile i).angle
    · exact Or.inl ha
    right
    by_cases hj : orientation (P.tile j).angle = orientation (P.tile i).angle
    · rw [same_inclination hj]
      exact minim _ (Finset.mem_univ _)
    have size := Finset.card_erase_add_one (mem i)
    have le : (S.erase (orientation (P.tile i).angle)).card ≤ 1 := by omega
    exact (same_inclination (Finset.card_le_one.mp le _ (Finset.mem_erase.mpr ⟨hj,mem j⟩)
      _ (Finset.mem_erase.mpr ⟨ha,mem a⟩))).le
  · exact ⟨0,1,le_rfl,fun j => (e ⟨j⟩).elim,fun j => (e ⟨j⟩).elim,fun j => (e ⟨j⟩).elim⟩

theorem two_angle_chord :
    ∃ c > (0 : ℝ), ∀ {L : ℝ} {k n : ℕ} (P : Packing (Fin n) L L) {r : ℝ},
      1 ≤ L → L = k + r → 0 ≤ r → r ≤ 1 → P.UsesAtMost 2 →
      ∀ i, c * L * min r ((P.tile i).inclination * (1-r)) ≤ P.waste := by
  obtain ⟨c,hc,bound⟩ := chord_bound
  refine ⟨c,hc,?_⟩
  intro L k n P r hl eq hr hr' h i
  obtain ⟨θ,b,hb,least,sep,maxim⟩ := two_angles P h
  have lp := zero_le_one.trans hl
  by_cases bp : 0 < b
  · refine le_trans ?_ (bound P hl eq hr hr' bp hb least sep)
    gcongr
    exact maxim _
  have h₀ := le_antisymm ((maxim i).trans (le_of_not_gt bp)) (P.tile i).inclination_nonneg
  simpa [h₀,min_eq_right hr] using P.waste_nonneg lp lp

theorem integerDistance_add {k : ℕ} {r : ℝ} (hr : 0 ≤ r) (hr' : r < 1) :
    integerDistance (k + r) = min r (1-r) := by
  rw [integerDistance, abs_sub_round_eq_min, Int.fract_natCast_add, Int.fract_eq_self.mpr ⟨hr,hr'⟩]

theorem offset {L : ℝ} (hl : 1 ≤ L) :
    ∃ (k : ℕ) (r : ℝ), L = k + r ∧ 0 ≤ r ∧ r ≤ 1 ∧ integerDistance L = min r (1-r) := by
  let k := ⌊L⌋₊
  let r := L - k
  have hr : 0 ≤ r := sub_nonneg.mpr (Nat.floor_le (zero_le_one.trans hl))
  have hr' : r < 1 := by unfold r k; linarith [Nat.lt_floor_add_one L]
  have h : L = k + r := by unfold r; ring
  exact ⟨k,r,h,hr,hr'.le,congrArg integerDistance h |>.trans (integerDistance_add hr hr')⟩

end Chords

/-- With one freely chosen orientation the waste above the grid is of
order kr up to the half-integer. The lower bound keeps both offsets. -/
theorem one_orientation_bounds :
    ∃ c > (0 : ℝ), ∀ {L : ℝ} {k : ℕ} {r : ℝ}, 1 ≤ L → L = k + r → 0 ≤ r → r ≤ 1 →
      c * L * min r (1-r) ≤ orientationWaste 1 L ∧ orientationWaste 1 L ≤ 2 * L * r := by
  obtain ⟨c,hc,bound⟩ := Chords.chord_bound
  refine ⟨c,hc,?_⟩
  intro L k r hl eq hr hr'
  constructor
  · obtain ⟨P,h⟩ := orientationPackingNumber_attained 1 L
    obtain ⟨θ,least,sep⟩ := Chords.one_angle P h
    simpa [Packing.waste,orientationWaste] using bound P hl eq hr hr' one_pos le_rfl least sep
  · have grid := grid_le_orientationPackingNumber (j := 1) le_rfl (show (k : ℝ) ≤ L by linarith)
    have g : (k : ℝ) ^ 2 ≤ orientationPackingNumber 1 L := by exact_mod_cast grid
    unfold orientationWaste
    rw [eq] at *
    nlinarith

/-- Sharp linear order away from integers, uniformly in the single angle. -/
theorem one_orientation_linear :
    ∃ c > (0 : ℝ), ∀ {L : ℝ}, 1 ≤ L →
      c * L * integerDistance L ≤ orientationWaste 1 L ∧ orientationWaste 1 L ≤ 2 * L := by
  obtain ⟨c,hc,base⟩ := one_orientation_bounds
  refine ⟨c,hc,?_⟩
  intro L hl
  obtain ⟨k,r,eq,hr,hr',dist⟩ := Chords.offset hl
  obtain ⟨lo,hi⟩ := base hl eq hr hr'
  rw [dist]
  have lp := zero_le_one.trans hl
  exact ⟨lo,
    hi.trans (mul_le_of_le_one_right (by positivity) hr')⟩

end SquarePacking.WastedSpace
