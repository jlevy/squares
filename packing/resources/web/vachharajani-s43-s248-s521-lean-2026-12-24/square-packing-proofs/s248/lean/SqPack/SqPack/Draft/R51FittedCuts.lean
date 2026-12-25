import SqPack.Draft.R51RootGrid
import SqPack.Draft.R51ChartReach
import SqPack.Draft.R51Join

open Set MeasureTheory

noncomputable section

namespace SqPack.Atlas51

open Ticket51

def FitOK (radius left right : ℚ) : Prop := 0 ≤ radius ∧
  2*radius*(1+left^2) ≤ 1+2*left-left^2 ∧ 2*radius*(1+right^2) ≤ 1+2*right-right^2

instance (radius left right : ℚ) : Decidable (FitOK radius left right) := by unfold FitOK; infer_instance

theorem center_fit (leaf : Leaf) (radius : ℚ) (cert : FitOK radius leaf.lo leaf.hi) (tile : USq) (turn : ℝ)
    (inside : Inside leaf tile turn) (fits : tile.closedSet ⊆ box 23) : (radius : ℝ) ≤ tile.x ∧ (radius : ℝ) ≤ tile.y := by
  have left : 2*(radius : ℝ)*(1+(leaf.lo : ℝ)^2) ≤ 1+2*(leaf.lo : ℝ)-(leaf.lo : ℝ)^2 := by exact_mod_cast cert.2.1
  have right : 2*(radius : ℝ)*(1+(leaf.hi : ℝ)^2) ≤ 1+2*(leaf.hi : ℝ)-(leaf.hi : ℝ)^2 := by exact_mod_cast cert.2.2
  have rad : (0 : ℝ) ≤ radius := by exact_mod_cast cert.1
  have coeff : 0 ≤ 1+2*(radius : ℝ) := by linarith
  have central : 2*(radius : ℝ)*(1+turn^2) ≤ 1+2*turn-turn^2 := by
    by_cases slope : 0 ≤ 2-2*(1+2*(radius:ℝ))*turn
    · nlinarith only [left,mul_nonneg (sub_nonneg.mpr inside.lo) slope,mul_nonneg coeff (sq_nonneg (turn-(leaf.lo:ℝ)))]
    · nlinarith only [right,mul_nonneg (sub_nonneg.mpr inside.hi) (neg_nonneg.mpr (le_of_not_ge slope)),
        mul_nonneg coeff (sq_nonneg ((leaf.hi:ℝ)-turn))]
  have span : (radius : ℝ) ≤ (Real.cos tile.angle + Real.sin tile.angle)/2 := by
    apply le_of_mul_le_mul_right _ (show 0 < 1+turn^2 by positivity)
    nlinarith only [inside.cosFrame,inside.sinFrame,central]
  obtain ⟨west,_,south,_⟩ := USq.center_bounds fits
  have a := le_abs_self (Real.cos tile.angle)
  have b := le_abs_self (Real.sin tile.angle)
  exact ⟨by linarith only [a,b,span,west],by linarith only [a,b,span,south]⟩

theorem clip_fit (leaf : Leaf) (radius : ℚ) (cert : FitOK radius leaf.lo leaf.hi)
    (paid : Paid {leaf with west := max leaf.west radius, south := max leaf.south radius}) : Paid leaf := by
  intro tile turn fits inside
  obtain ⟨low,high⟩ := center_fit leaf radius cert tile turn inside fits
  apply paid tile turn fits
  have west : ((max leaf.west radius : ℚ) : ℝ) ≤ tile.x := by
    simpa only [Rat.cast_max] using max_le inside.west low
  have south : ((max leaf.south radius : ℚ) : ℝ) ≤ tile.y := by
    simpa only [Rat.cast_max] using max_le inside.south high
  exact { inside with west := west, south := south }

theorem reject_fit (leaf : Leaf) (radius : ℚ) (cert : FitOK radius leaf.lo leaf.hi)
    (outside : leaf.east < radius ∨ leaf.north < radius) : Paid leaf := by
  intro tile turn fits inside
  obtain ⟨low,high⟩ := center_fit leaf radius cert tile turn inside fits
  rcases outside with left|right
  · exact ((not_lt_of_ge (low.trans inside.east)) (Rat.cast_lt.mpr left)).elim
  · exact ((not_lt_of_ge (high.trans inside.north)) (Rat.cast_lt.mpr right)).elim

theorem core_only (leaf : Leaf) (proper : leaf.Proper) (radius : ℚ) (pos : 0 ≤ radius)
    (outward : chartQ (2*radius+1) 1 (2*radius-1) leaf.lo leaf.hi)
    (west : 10 ≤ leaf.west-radius) (south : 10 ≤ leaf.south-radius)
    (east : leaf.east+radius < 13) (north : leaf.north+radius < 13) : Paid leaf := by
  intro tile turn fits inside
  have safe (col : ℕ) (_ : col ∈ Finset.range 23) (row : ℕ) (_ : row ∈ Finset.range 23) :
      (1:ENNReal)+0 ≤ Board49.normalized (100*Board49.pixel 23 (Board49.column row) (Board49.column col)) ∨
        volume (tile.closedSet ∩ Board49.cellAt col row) = 0 := by
    by_cases area : 10 ≤ col ∧ col ≤ 12 ∧ 10 ≤ row ∧ row ≤ 12
    · left
      have cx : Board49.column col=11 := if_pos ⟨area.1,area.2.1⟩
      have cy : Board49.column row=11 := if_pos area.2.2
      rw [cx,cy]; norm_num [Board49.pixel,Board49.unit,Board49.normalized]
    · right
      apply measure_mono_null (t := ∅) _ measure_empty
      rintro point ⟨mem, ⟨xl,xh⟩,yl,yh⟩
      obtain ⟨xx,yy⟩ := chart_near leaf proper radius pos outward tile turn inside point mem
      obtain ⟨x0,x1⟩ := abs_le.mp xx
      obtain ⟨y0,y1⟩ := abs_le.mp yy
      have w : (10:ℝ) ≤ (leaf.west:ℝ)-radius := by exact_mod_cast west
      have s : (10:ℝ) ≤ (leaf.south:ℝ)-radius := by exact_mod_cast south
      have e : (leaf.east:ℝ)+radius < 13 := by exact_mod_cast east
      have n : (leaf.north:ℝ)+radius < 13 := by exact_mod_cast north
      have cw : (9:ℝ)<col := by linarith only [inside.west,x0,w,xh]
      have cs : (9:ℝ)<row := by linarith only [inside.south,y0,s,yh]
      have ce : (col:ℝ)<13 := by linarith only [inside.east,x1,e,xl]
      have cn : (row:ℝ)<13 := by linarith only [inside.north,y1,n,yl]
      norm_cast at cw cs ce cn
      exact (area (by omega)).elim
  exact leaf_join tile fits 1 (fun _ _ => 0) safe 0 0 zero_le zero_le (by simp)

#print axioms center_fit
#print axioms reject_fit
#print axioms clip_fit
#print axioms core_only

end SqPack.Atlas51
