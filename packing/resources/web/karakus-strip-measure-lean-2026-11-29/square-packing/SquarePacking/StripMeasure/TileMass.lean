module

public import SquarePacking.StripMeasure.CapArea

/-! # The strip measure on one square

An open interval longer than one contains an integer. At either atomic row
we credit at most one such point to the square. Extra atoms can only increase
its mass. The area and both weighted line contributions use the open chords.
-/

@[expose] public section
noncomputable section

open MeasureTheory

namespace SquarePacking.StripMeasure.Profile

variable (Q : Profile)

/-- A guaranteed atom in a row, before multiplication by its weight 1/2. -/
def atom (t : ℝ) : ℝ := if 1 < Q.width t then 1 else 0

theorem atom_nonneg (t : ℝ) : 0 ≤ Q.atom t := by unfold atom; split <;> norm_num

@[simp] theorem atom_reflect (t : ℝ) : Q.atom (Q.height - t) = Q.atom t := by simp [atom]

private def edgeScore (z : ℝ) :=
  -Q.cumulative (1 - z) + Q.width (1 - z) / 2 + Q.atom (4 / 5 - z) / 2

private theorem edge_far {z : ℝ} (h : 1 ≤ z) : 0 ≤ Q.edgeScore z := by
  have hd : 1 - z ≤ 0 := by linarith
  have hm : 1 - z ≤ Q.height / 2 := by linarith [Q.height_gt_one]
  simpa [edgeScore, cumulative, cap, hm, hd, width, Q.depth_lower hm] using
    (div_nonneg (Q.atom_nonneg (4 / 5 - z)) (by norm_num : (0 : ℝ) ≤ 2))

private theorem edge_center {z : ℝ} (h : 1 ≤ z + Q.height / 2) :
    -(Q.side ^ 2 - Q.side) / 2 ≤ Q.edgeScore z := by
  have hd : 1 - z ≤ Q.height / 2 := by linarith
  simp only [edgeScore, cumulative, ite_eq_left hd]
  linarith [Q.center_cut hd, Q.atom_nonneg (4 / 5 - z)]

private theorem edge_boundary {z : ℝ} (hz : 0 ≤ z) (h : z + Q.height / 2 ≤ 1) :
    1 < Q.side ^ 2 + Q.edgeScore z := by
  let d := Q.height - (1 - z)
  have hd : d ≤ Q.height / 2 := by dsimp [d]; linarith
  have he := Q.boundary_cut (d := d) (by dsimp [d]; linarith) hd
  have hw := Q.atom_chord (t := 4 / 5 - z) (by linarith) (by linarith)
  have hc : Q.cumulative (1 - z) = Q.side ^ 2 - Q.cap d := by
    have hh := Q.cumulative_reflect d
    rw [show Q.height - d = 1 - z by dsimp [d]; ring,
      show Q.cumulative d = Q.cap d by simp [cumulative, hd]] at hh
    exact hh
  have hwd : Q.width d = Q.width (1 - z) := Q.width_reflect _
  simp only [edgeScore, hc, atom, ite_eq_left hw]
  nlinarith [sq_nonneg (Q.side - 1), Q.enlarged]

/-- Lower bound on the strip mass of the interior of every contained enlarged tile. -/
theorem one_lt_strip_mass {z b : ℝ} (hb : 3 ≤ b) (hz : 0 ≤ z) (hZ : z + Q.height ≤ b) :
    1 < (∫ y in 1..b - 1, Q.width (y - z)) +
      (Q.width (1 - z) + Q.width (b - 1 - z) +
        Q.atom (4 / 5 - z) + Q.atom (b - 4 / 5 - z)) / 2 := by
  let z' := b - z - Q.height
  have h' : 0 ≤ z' := by dsimp [z']; linarith
  have hsum : z + z' + Q.height = b := by dsimp [z']; ring
  have hm : 1 < Q.side ^ 2 + Q.edgeScore z + Q.edgeScore z' := by
    by_cases h : z + Q.height / 2 ≤ 1
    · linarith [Q.edge_boundary hz h, Q.edge_far (z := z') (by linarith [Q.height_lt_two])]
    by_cases hh : z' + Q.height / 2 ≤ 1
    · linarith [Q.edge_boundary h' hh, Q.edge_far (z := z) (by linarith [Q.height_lt_two])]
    linarith [Q.edge_center (le_of_not_ge h), Q.edge_center (le_of_not_ge hh), Q.enlarged]
  rw [intervalIntegral.integral_comp_sub_right, Q.integral_width]
  have h₁ : b - 1 - z = Q.height - (1 - z') := by linarith
  have h₂ : b - 4 / 5 - z = Q.height - (4 / 5 - z') := by linarith
  rw [h₁, h₂, Q.cumulative_reflect, Q.width_reflect, Q.atom_reflect]
  dsimp only [edgeScore] at hm
  linarith

end SquarePacking.StripMeasure.Profile
