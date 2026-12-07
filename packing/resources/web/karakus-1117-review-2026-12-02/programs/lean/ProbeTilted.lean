/-
r1117 probe B5: rotation is not excluded by a hidden condition. The unit square with
centre (1, 1) turned through pi/4 is a tile of the source's definition, lies in the
container of side 2, and contains the point (1, 17/10), which no axis-parallel unit
square centred at (1, 1) contains. So the source's packings of one square in side 2
include a tilted one. Written by the review lane.
-/
import SquarePacking

namespace R1117

open Set

theorem sqrt_two_le : Real.sqrt 2 ≤ 10 / 7 := by
  rw [show (10 / 7 : ℝ) = Real.sqrt ((10 / 7) ^ 2) from (Real.sqrt_sq (by norm_num)).symm]
  exact Real.sqrt_le_sqrt (by norm_num)

/-- The tilted square lies in the container `[0, 2]²`. -/
theorem tilted_fits :
    (SquarePacking.UnitSquare.mk (1, 1) (Real.pi / 4)).closedTile ⊆ SquarePacking.rect 2 2 := by
  intro p hp
  have hp' : (SquarePacking.UnitSquare.mk (1, 1) (Real.pi / 4)).coord p ∈
      Icc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Icc (-(1 / 2 : ℝ)) (1 / 2) := hp
  obtain ⟨⟨h1, h2⟩, ⟨h3, h4⟩⟩ := hp'
  have e := (SquarePacking.UnitSquare.mk (1, 1) (Real.pi / 4)).verticalLine_coord p
  generalize ((SquarePacking.UnitSquare.mk (1, 1) (Real.pi / 4)).coord p).1 = u at h1 h2 e
  generalize ((SquarePacking.UnitSquare.mk (1, 1) (Real.pi / 4)).coord p).2 = v at h3 h4 e
  have hs := sqrt_two_le
  have hs0 := Real.sqrt_nonneg 2
  have a1 := mul_nonneg (show (0 : ℝ) ≤ u + 1 / 2 by linarith) hs0
  have a2 := mul_nonneg (show (0 : ℝ) ≤ 1 / 2 - u by linarith) hs0
  have a3 := mul_nonneg (show (0 : ℝ) ≤ v + 1 / 2 by linarith) hs0
  have a4 := mul_nonneg (show (0 : ℝ) ≤ 1 / 2 - v by linarith) hs0
  rw [← e]
  simp only [SquarePacking.UnitSquare.verticalLine, Real.cos_pi_div_four, Real.sin_pi_div_four]
  refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩⟩ <;> dsimp only <;> nlinarith

/-- It contains a point that no axis-parallel unit square centred at `(1, 1)` contains. -/
theorem tilted_contains :
    ((1 : ℝ), (17 / 10 : ℝ)) ∈ (SquarePacking.UnitSquare.mk (1, 1) (Real.pi / 4)).closedTile := by
  have hs := sqrt_two_le
  have hs0 := Real.sqrt_nonneg 2
  change (SquarePacking.UnitSquare.mk (1, 1) (Real.pi / 4)).coord ((1 : ℝ), (17 / 10 : ℝ)) ∈
      Icc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Icc (-(1 / 2 : ℝ)) (1 / 2)
  simp only [SquarePacking.UnitSquare.coord, Real.cos_pi_div_four, Real.sin_pi_div_four]
  refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩⟩ <;> dsimp only <;> nlinarith

/-- One tilted square is a packing of the source's definition in side 2. -/
noncomputable def tiltedPacking : SquarePacking.Packing (Fin 1) 2 2 where
  tile _ := ⟨(1, 1), Real.pi / 4⟩
  contained _ := tilted_fits
  disjoint i j h := absurd (Subsingleton.elim i j) h

end R1117

#print axioms R1117.tilted_fits
#print axioms R1117.tilted_contains
#print axioms R1117.tiltedPacking
