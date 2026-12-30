import SqPack.Draft.R51Slab

open MeasureTheory Set

noncomputable section

namespace SqPack.Ticket51

def InRadius (leaf : Leaf) (radius : ℚ) (east north : ℕ) : Prop :=
  leaf.west - radius < (east : ℚ) + 1 ∧ (east : ℚ) ≤ leaf.east + radius ∧
  leaf.south - radius < (north : ℚ) + 1 ∧ (north : ℚ) ≤ leaf.north + radius

instance (leaf : Leaf) (radius : ℚ) (east north : ℕ) : Decidable (InRadius leaf radius east north) := by
  unfold InRadius
  infer_instance

theorem radius_bound (leaf : Leaf) (radius : ℚ) (positive : 0 ≤ radius)
    (test : chartQ (2*radius+1) 1 (2*radius-1) leaf.lo leaf.hi)
    (tile : USq) (turn : ℝ) (inside : Inside leaf tile turn) :
    (Real.cos tile.angle + Real.sin tile.angle)/2 ≤ (radius : ℝ) := by
  have rad : (0 : ℝ) ≤ (radius : ℝ) := by exact_mod_cast positive
  have valid := chartQ_cast test
  push_cast at valid
  have bound := Chart50.chart_nonneg (by linarith : 0 < 2*(radius : ℝ)+1) inside.lo inside.hi valid
  unfold Chart50.quad at bound
  apply le_of_mul_le_mul_right _ (show 0 < 1 + turn^2 by positivity)
  nlinarith only [bound, inside.cosFrame, inside.sinFrame]

theorem chart_near (leaf : Leaf) (proper : leaf.Proper) (radius : ℚ) (positive : 0 ≤ radius)
    (test : chartQ (2*radius+1) 1 (2*radius-1) leaf.lo leaf.hi)
    (tile : USq) (turn : ℝ) (inside : Inside leaf tile turn) (point : Plane) (mem : point ∈ tile.closedSet) :
    |point 0 - tile.x| ≤ (radius : ℝ) ∧ |point 1 - tile.y| ≤ (radius : ℝ) := by
  obtain ⟨first,second,one,two,xx,yy⟩ := (USq.mem_closedSet_iff_exists tile point).mp mem
  obtain ⟨cosPos,sinPos⟩ := angle_pos leaf proper tile turn inside
  have cutoff := radius_bound leaf radius positive test tile turn inside
  constructor
  · rw [xx, show tile.x + first * Real.cos tile.angle - second * Real.sin tile.angle - tile.x =
        first * Real.cos tile.angle + -(second * Real.sin tile.angle) by ring]
    refine (abs_add_le _ _).trans ?_
    rw [abs_neg, abs_mul, abs_mul, abs_of_pos cosPos, abs_of_pos sinPos]
    linarith only [mul_le_mul_of_nonneg_right one cosPos.le, mul_le_mul_of_nonneg_right two sinPos.le, cutoff]
  · rw [yy, show tile.y + first * Real.sin tile.angle + second * Real.cos tile.angle - tile.y =
        first * Real.sin tile.angle + second * Real.cos tile.angle by ring]
    refine (abs_add_le _ _).trans ?_
    rw [abs_mul, abs_mul, abs_of_pos cosPos, abs_of_pos sinPos]
    linarith only [mul_le_mul_of_nonneg_right one sinPos.le, mul_le_mul_of_nonneg_right two cosPos.le, cutoff]

theorem outside_chart_reach (leaf : Leaf) (proper : leaf.Proper) (radius : ℚ) (positive : 0 ≤ radius)
    (test : chartQ (2*radius+1) 1 (2*radius-1) leaf.lo leaf.hi)
    (tile : USq) (turn : ℝ) (inside : Inside leaf tile turn) (east north : ℕ)
    (outside : ¬ InRadius leaf radius east north) : volume (tile.closedSet ∩ Board49.cellAt east north) = 0 := by
  apply measure_mono_null (t := ∅) _ measure_empty
  rintro point ⟨mem, ⟨west,eastLt⟩, south,northLt⟩
  obtain ⟨horizontal,vertical⟩ := chart_near leaf proper radius positive test tile turn inside point mem
  obtain ⟨left,right⟩ := abs_le.mp horizontal
  obtain ⟨low,high⟩ := abs_le.mp vertical
  exfalso
  apply outside
  have reach : (leaf.west : ℝ) - (radius : ℝ) < (east : ℝ) + 1 ∧ (east : ℝ) ≤ (leaf.east : ℝ) + (radius : ℝ) ∧
      (leaf.south : ℝ) - (radius : ℝ) < (north : ℝ) + 1 ∧ (north : ℝ) ≤ (leaf.north : ℝ) + (radius : ℝ) :=
    ⟨by linarith only [inside.west, left, eastLt], by linarith only [inside.east, right, west],
      by linarith only [inside.south, low, northLt], by linarith only [inside.north, high, south]⟩
  unfold InRadius
  exact_mod_cast reach

#print axioms radius_bound
#print axioms outside_chart_reach

end SqPack.Ticket51
