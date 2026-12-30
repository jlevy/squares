import SqPack.Draft.R52CapChord
import SqPack.Draft.R51FittedCuts
import SqPack.Draft.R51FastKit
import SqPack.Draft.R52AstraWallPublic

open Set MeasureTheory

noncomputable section

namespace SqPack.Cap52

open Cap50 Board49 Ticket51 Fast51 Atlas51

def seamPrice := normalized (10 * rate 100 104)

theorem native_prices : debt ≤ 40 * (10 * rate 100 104) ∧
    ∀ segment, segment < 131 → 99 ≤ segment → rate 100 104 ≤ rate 100 segment := by
  refine ⟨?_, by decide +kernel⟩
  rw [show debt = 1711016220000000000 by decide +kernel,
      show rate 100 104 = 4283515000000000 by decide +kernel]
  exact Packed.debt_le_seam

private theorem debt_paid : normalized debt * ENNReal.ofReal (1/40 : ℝ) ≤ seamPrice := by
  unfold seamPrice normalized
  rw [← ENNReal.ofReal_mul (by positivity)]
  apply ENNReal.ofReal_le_ofReal
  have num : (debt : ℝ) ≤ 40 * (10 * (rate 100 104 : ℝ)) := by exact_mod_cast native_prices.1
  have pos : 0 < (unit : ℝ) := by norm_num [Board49.unit]
  push_cast; field_simp; linarith only [num]

private theorem priced {segment : ℕ} (lo : 99 ≤ segment) (hi : segment < 131) :
    seamPrice ≤ normalized (10 * rate 100 segment) := by
  apply ENNReal.ofReal_le_ofReal
  exact div_le_div_of_nonneg_right (by exact_mod_cast Nat.mul_le_mul_left 10 (native_prices.2 _ hi lo)) (by positivity)

private theorem support_covered (vertical : Bool) (tile : USq)
    (support : ∀ cursor ∈ chord vertical tile, 99/10 ≤ cursor ∧ cursor < 131/10) :
    chord vertical tile ⊆ ⋃ segment ∈ Finset.Icc 99 130, boardSection vertical 100 segment tile.closedSet := by
  intro cursor hit
  obtain ⟨west, east⟩ := support cursor hit
  let index := ⌊10 * cursor⌋₊
  have lo : (index : ℝ) ≤ 10*cursor := Nat.floor_le (by linarith only [west])
  have hi : 10*cursor < (index : ℝ)+1 := Nat.lt_floor_add_one _
  have lower : 99 ≤ index := Nat.le_floor (by push_cast; linarith only [west])
  have upper : index < 131 := by
    exact_mod_cast (show (index : ℝ) < 131 by linarith only [lo,east])
  refine Set.mem_iUnion₂.mpr ⟨index, Finset.mem_Icc.mpr ⟨lower, by omega⟩, ?_⟩
  have ticks : (index : ℝ) = 10 * ((index/10 : ℕ) : ℝ) + ((index%10 : ℕ) : ℝ) := by
    exact_mod_cast (Nat.div_add_mod index 10).symm
  have span : cursor ∈ Ico (((index/10 : ℕ) : ℝ)+((index%10 : ℕ) : ℝ)/10)
      (((index/10 : ℕ) : ℝ)+(((index%10 : ℕ) : ℝ)+1)/10) :=
    ⟨by linarith only [ticks,lo], by linarith only [ticks,hi]⟩
  cases vertical <;> exact ⟨by simpa [chord] using hit, span⟩

private theorem buy_line (vertical : Bool) (tile : USq)
    (support : ∀ cursor ∈ chord vertical tile, 99/10 ≤ cursor ∧ cursor < 131/10) :
    seamPrice * volume (chord vertical tile) ≤
      ∑ normal ∈ Finset.range (10*23), ∑ segment ∈ Finset.range (10*23), railTerm tile.closedSet vertical normal segment := by
  let segments := Finset.Icc 99 130
  have count : volume (chord vertical tile) ≤
      ∑ segment ∈ segments, volume (boardSection vertical 100 segment tile.closedSet) :=
    (measure_mono (support_covered vertical tile support)).trans (measure_biUnion_finset_le _ _)
  calc seamPrice * volume (chord vertical tile) ≤ _ := mul_le_mul' (le_refl seamPrice) count
    _ = ∑ segment ∈ segments, seamPrice * volume (boardSection vertical 100 segment tile.closedSet) := Finset.mul_sum ..
    _ ≤ ∑ segment ∈ segments, railTerm tile.closedSet vertical 100 segment := by
      refine Finset.sum_le_sum fun idx mem => mul_le_mul' (priced (Finset.mem_Icc.mp mem).1 ?_) le_rfl
      have bound := (Finset.mem_Icc.mp mem).2; omega
    _ ≤ ∑ segment ∈ Finset.range (10*23), railTerm tile.closedSet vertical 100 segment := by
      apply Finset.sum_le_sum_of_subset
      intro idx mem; apply Finset.mem_range.mpr; have bound := (Finset.mem_Icc.mp mem).2; omega
    _ ≤ _ := Finset.single_le_sum
      (f := fun normal => ∑ segment ∈ Finset.range (10*23), railTerm tile.closedSet vertical normal segment)
      (fun _ _ => zero_le) (by decide : 100 ∈ Finset.range (10*23))

theorem shallow_core (leaf : Leaf) (proper : leaf.Proper) (radius : ℚ) (positive : 0 ≤ radius)
    (outward : chartQ (2*radius+1) 1 (2*radius-1) leaf.lo leaf.hi)
    (initial : 1/32 ≤ leaf.lo) (final : leaf.hi ≤ 1/2)
    (west : 10-1/20 ≤ leaf.west-radius) (south : 10-1/20 ≤ leaf.south-radius)
    (east : leaf.east+radius < 13) (north : leaf.north+radius < 13) : Paid leaf := by
  intro tile turn fits inside
  have left : (10:ℝ)-1/20 ≤ (leaf.west : ℝ)-radius := by
    have cast := (Rat.cast_le (K := ℝ)).mpr west; push_cast at cast ⊢; linarith only [cast]
  have bottom : (10:ℝ)-1/20 ≤ (leaf.south : ℝ)-radius := by
    have cast := (Rat.cast_le (K := ℝ)).mpr south; push_cast at cast ⊢; linarith only [cast]
  have right : (leaf.east : ℝ)+radius < 13 := by exact_mod_cast east
  have top : (leaf.north : ℝ)+radius < 13 := by exact_mod_cast north
  have band (point : Plane) (hit : point ∈ tile.closedSet) :
      99/10 ≤ point 0 ∧ point 0 < 13 ∧ 99/10 ≤ point 1 ∧ point 1 < 13 := by
    obtain ⟨xx, yy⟩ := chart_near leaf proper radius positive outward tile turn inside point hit
    obtain ⟨x0,x1⟩ := abs_le.mp xx; obtain ⟨y0,y1⟩ := abs_le.mp yy
    exact ⟨by linarith only [x0,left,inside.west], by linarith only [x1,right,inside.east],
      by linarith only [y0,bottom,inside.south], by linarith only [y1,top,inside.north]⟩
  have broad : confined tile := by
    intro point hit; obtain ⟨x0,x1,y0,y1⟩ := band point hit
    exact ⟨by linarith only [x0],x1,by linarith only [y0],y1⟩
  have reach := radius_bound leaf radius positive outward tile turn inside
  have southD : 10-apexY tile ≤ 1/20 := by unfold apexY; linarith only [reach, bottom, inside.south]
  have westD : 10-(tile.x-(Real.cos tile.angle+Real.sin tile.angle)/2) ≤ 1/20 := by linarith only [reach,left,inside.west]
  have lo : 1/32 ≤ turn := (show (1:ℝ)/32 ≤ (leaf.lo:ℝ) by have cast := (Rat.cast_le (K := ℝ)).mpr initial; push_cast at cast; linarith only [cast]).trans inside.lo
  have hi : turn ≤ 1/2 := inside.hi.trans (show (leaf.hi:ℝ) ≤ 1/2 by have cast := (Rat.cast_le (K := ℝ)).mpr final; push_cast at cast; linarith only [cast])
  have square : turn^2 ≤ 1/4 := by nlinarith only [mul_nonneg (sub_nonneg.mpr hi) (show 0 ≤ 1/2+turn by linarith only [lo])]
  have sine : (1:ℝ)/20 ≤ Real.sin tile.angle := by
    apply le_of_mul_le_mul_right _ (show 0 < 1+turn^2 by positivity)
    nlinarith only [inside.sinFrame,lo,square]
  have cosine : (1:ℝ)/20 ≤ Real.cos tile.angle := by
    apply le_of_mul_le_mul_right _ (show 0 < 1+turn^2 by positivity)
    nlinarith only [inside.cosFrame,square]
  obtain ⟨cp,sp⟩ := angle_pos leaf proper tile turn inside
  have smallS := south_chord tile fits (1/20) (by norm_num) cp sp (southD.trans cosine) (southD.trans sine) southD
  have smallW := west_chord tile fits (1/20) (by norm_num) cp sp (westD.trans cosine) (westD.trans sine) westD
  have fund (side : Bool) (axis : Fin 2)
      (small : volume (tile.closedSet ∩ strip axis) ≤ ENNReal.ofReal ((1/20)/2 : ℝ) * volume (chord side tile))
      (support : ∀ cursor ∈ chord side tile, 99/10 ≤ cursor ∧ cursor < 131/10) :
      normalized debt * volume (tile.closedSet ∩ strip axis) ≤
        ∑ r ∈ Finset.range (10*23), ∑ j ∈ Finset.range (10*23), railTerm tile.closedSet side r j := by
    have bound := mul_le_mul' (le_refl (normalized debt)) small
    rw [← mul_assoc, show (1/20:ℝ)/2 = 1/40 by norm_num] at bound
    exact bound.trans ((mul_le_mul' debt_paid le_rfl).trans (buy_line side tile support))
  have horizontal := fund false 1 smallS (by intro cursor mem; obtain ⟨low,high,_,_⟩ := band (![cursor,10]) mem; exact ⟨low,by change cursor < 13 at high; linarith only [high]⟩)
  have vertical := fund true 0 smallW (by intro cursor mem; obtain ⟨_,_,low,high⟩ := band (![10,cursor]) mem; exact ⟨low,by change cursor < 13 at high; linarith only [high]⟩)
  apply cap_join tile fits broad
  rw [cells_eq, mul_add, add_comm (normalized debt * _)]
  exact add_le_add horizontal vertical

#print axioms native_prices
#print axioms shallow_core

end SqPack.Cap52
