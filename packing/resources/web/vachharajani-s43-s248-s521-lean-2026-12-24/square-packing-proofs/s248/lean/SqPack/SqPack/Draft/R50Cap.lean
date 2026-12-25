import SqPack.Draft.FundedAreaVolume

open MeasureTheory Set

noncomputable section

namespace SqPack.Cap50

def apexX (tile : USq) : ℝ := tile.x + (Real.sin tile.angle - Real.cos tile.angle)/2

def apexY (tile : USq) : ℝ := tile.y - (Real.cos tile.angle + Real.sin tile.angle)/2

theorem wedge {cosine sine offset depth : ℝ} (cosPos : 0 < cosine) (sinPos : 0 < sine)
    (unit : cosine^2 + sine^2 = 1) (thinCos : depth ≤ cosine) (thinSin : depth ≤ sine) :
    (|offset*cosine + depth*sine - 1/2| ≤ 1/2 ∧ |-offset*sine + depth*cosine - 1/2| ≤ 1/2) ↔
    -(depth*sine)/cosine ≤ offset ∧ offset ≤ depth*cosine/sine := by
  have depthId : sine*(offset*cosine + depth*sine) + cosine*(-offset*sine + depth*cosine) = depth := by
    linear_combination depth*unit
  constructor
  · rintro ⟨first, second⟩
    exact ⟨(div_le_iff₀ cosPos).mpr (by linarith only [(abs_le.mp first).1]),
      (le_div_iff₀ sinPos).mpr (by linarith only [(abs_le.mp second).1])⟩
  · rintro ⟨first, second⟩
    have along : 0 ≤ offset*cosine + depth*sine := by linarith only [(div_le_iff₀ cosPos).mp first]
    have across : 0 ≤ -offset*sine + depth*cosine := by linarith only [(le_div_iff₀ sinPos).mp second]
    refine ⟨abs_le.mpr ⟨by linarith, ?_⟩, abs_le.mpr ⟨by linarith, ?_⟩⟩
    · by_contra! bad
      have large : 0 < offset*cosine + depth*sine - 1 := by linarith only [bad]
      nlinarith only [mul_pos sinPos large, mul_nonneg cosPos.le across, depthId, thinSin]
    · by_contra! bad
      have large : 0 < -offset*sine + depth*cosine - 1 := by linarith only [bad]
      nlinarith only [mul_pos cosPos large, mul_nonneg sinPos.le along, depthId, thinCos]

theorem cap_slice (tile : USq) (cursor depth : ℝ) (cosPos : 0 < Real.cos tile.angle)
    (sinPos : 0 < Real.sin tile.angle) (thinCos : depth ≤ Real.cos tile.angle)
    (thinSin : depth ≤ Real.sin tile.angle) :
    hPoint (apexY tile + depth) cursor ∈ tile.closedSet ↔
      cursor ∈ Icc (apexX tile - depth*Real.sin tile.angle/Real.cos tile.angle)
        (apexX tile + depth*Real.cos tile.angle/Real.sin tile.angle) := by
  let cosine := Real.cos tile.angle
  let sine := Real.sin tile.angle
  have unit : cosine^2 + sine^2 = 1 := Real.cos_sq_add_sin_sq _
  have first : (cursor-tile.x)*cosine + (apexY tile+depth-tile.y)*sine =
      (cursor-apexX tile)*cosine + depth*sine - 1/2 := by
    dsimp only [apexY, apexX, cosine, sine] at *; linear_combination -unit/2
  have second : -(cursor-tile.x)*sine + (apexY tile+depth-tile.y)*cosine =
      -(cursor-apexX tile)*sine + depth*cosine - 1/2 := by
    dsimp only [apexY, apexX, cosine, sine] at *; linear_combination -unit/2
  change (|(cursor-tile.x)*cosine + (apexY tile+depth-tile.y)*sine| ≤ 1/2 ∧
    |-(cursor-tile.x)*sine + (apexY tile+depth-tile.y)*cosine| ≤ 1/2) ↔ _
  rw [first, second, wedge cosPos sinPos unit thinCos thinSin]
  change _ ↔ apexX tile - depth*sine/cosine ≤ cursor ∧ cursor ≤ apexX tile + depth*cosine/sine
  rw [neg_div]; constructor <;> rintro ⟨lo, hi⟩ <;> constructor <;> linarith only [lo, hi]

theorem section_upper (tile : USq) (left right depth : ℝ) (cosPos : 0 < Real.cos tile.angle)
    (sinPos : 0 < Real.sin tile.angle) (thinCos : depth ≤ Real.cos tile.angle)
    (thinSin : depth ≤ Real.sin tile.angle) :
    hSeg (apexY tile + depth) left right tile.closedSet ≤
      ENNReal.ofReal (depth / (Real.sin tile.angle * Real.cos tile.angle)) := by
  rw [hSeg_apply _ _ _ tile.measurableSet_closedSet]
  have subset : hPoint (apexY tile + depth) ⁻¹' tile.closedSet ∩ Icc left right ⊆
      Icc (apexX tile - depth*Real.sin tile.angle/Real.cos tile.angle)
        (apexX tile + depth*Real.cos tile.angle/Real.sin tile.angle) :=
    fun point hit => (cap_slice tile point depth cosPos sinPos thinCos thinSin).mp hit.1
  refine (measure_mono subset).trans_eq ?_
  rw [Real.volume_Icc]; congr 1
  field_simp [ne_of_gt cosPos, ne_of_gt sinPos]
  linear_combination depth * Real.sin_sq_add_cos_sq tile.angle

theorem cap_area (tile : USq) (left right depth : ℝ) (nonneg : 0 ≤ depth)
    (cosPos : 0 < Real.cos tile.angle) (sinPos : 0 < Real.sin tile.angle)
    (thinCos : depth ≤ Real.cos tile.angle) (thinSin : depth ≤ Real.sin tile.angle) :
    Funded.rectArea left right (apexY tile) (apexY tile + depth) tile.closedSet ≤
      ENNReal.ofReal (depth^2 / (2 * (Real.sin tile.angle * Real.cos tile.angle))) := by
  let base := apexY tile
  let scale := 1/(Real.sin tile.angle * Real.cos tile.angle)
  let width := fun height : ℝ => scale * (height-base)
  have cont : Continuous width := by dsimp only [width]; fun_prop
  have ordered : base ≤ base+depth := by linarith
  have integral : (∫ height in Icc base (base+depth), width height) = scale * depth^2 / 2 := by
    rw [integral_Icc_eq_integral_Ioc, ← intervalIntegral.integral_of_le ordered]
    dsimp only [width]
    have split : (∫ height : ℝ in base..base+depth, height-base) =
        (∫ height : ℝ in base..base+depth, height) - ∫ _ : ℝ in base..base+depth, base :=
      intervalIntegral.integral_sub (f := fun height : ℝ => height) (g := fun _ : ℝ => base)
        (continuous_id.intervalIntegrable ..) (continuous_const.intervalIntegrable ..)
    rw [intervalIntegral.integral_const_mul, split, integral_id, intervalIntegral.integral_const]
    simp only [smul_eq_mul]; ring
  rw [Funded.rectArea_slices _ _ _ _ tile.measurableSet_closedSet]
  calc
    _ ≤ ∫⁻ height in Icc base (base+depth), ENNReal.ofReal (width height) := by
      apply lintegral_mono_ae
      filter_upwards [ae_restrict_mem measurableSet_Icc] with height inside
      have limit : height-base ≤ depth := by linarith only [inside.2]
      have bound := section_upper tile left right (height-base) cosPos sinPos
        (limit.trans thinCos) (limit.trans thinSin)
      rw [show apexY tile+(height-base) = height by dsimp [base]; ring] at bound
      convert bound using 2 <;> dsimp only [width, scale] <;> ring
    _ = ENNReal.ofReal (∫ height in Icc base (base+depth), width height) := by
      symm; apply ofReal_integral_eq_lintegral_ofReal cont.integrableOn_Icc
      filter_upwards [ae_restrict_mem measurableSet_Icc] with height inside
      exact mul_nonneg (by dsimp [scale]; positivity) (sub_nonneg.mpr inside.1)
    _ = _ := by rw [integral]; congr 1; dsimp [scale]; ring

theorem vertical_fee (tile : USq) (column low high : ℝ) (cosPos : 0 < Real.cos tile.angle)
    (sinPos : 0 < Real.sin tile.angle) (thinCos : high ≤ Real.cos tile.angle) (thinSin : high ≤ Real.sin tile.angle) :
    ENNReal.ofReal (high-max low (max ((apexX tile-column)*Real.cos tile.angle/Real.sin tile.angle)
      ((column-apexX tile)*Real.sin tile.angle/Real.cos tile.angle))) ≤
      volume ({cursor : ℝ | (![column,cursor] : Plane) ∈ tile.closedSet} ∩ Ico (apexY tile+low) (apexY tile+high)) := by
  let cut := max low (max ((apexX tile-column)*Real.cos tile.angle/Real.sin tile.angle)
    ((column-apexX tile)*Real.sin tile.angle/Real.cos tile.angle))
  change ENNReal.ofReal (high-cut) ≤ _
  rw [show high-cut = (apexY tile+high)-(apexY tile+cut) by ring, ← Real.volume_Ico]
  apply measure_mono
  rintro cursor ⟨start, stop⟩
  let depth := cursor-apexY tile
  have limit : depth ≤ high := by dsimp [depth]; linarith only [stop]
  have skip : cut ≤ depth := by dsimp [depth]; linarith only [start]
  obtain ⟨floor, west, east⟩ := (max_le_iff.mp skip).imp_right max_le_iff.mp
  have first := (div_le_iff₀ sinPos).mp west
  have second := (div_le_iff₀ cosPos).mp east
  have inside : column ∈ Icc (apexX tile-depth*Real.sin tile.angle/Real.cos tile.angle)
      (apexX tile+depth*Real.cos tile.angle/Real.sin tile.angle) := by
    constructor
    · have h := (le_div_iff₀ cosPos).mpr first; linarith only [h]
    · have h := (le_div_iff₀ sinPos).mpr second; linarith only [h]
  have landed := (cap_slice tile column depth cosPos sinPos (limit.trans thinCos) (limit.trans thinSin)).mpr inside
  rw [show apexY tile+depth = cursor by dsimp [depth]; ring] at landed
  exact ⟨landed,by dsimp [depth] at floor; linarith only [floor],stop⟩

theorem excludes_corner (tile : USq) (point : Plane) (east north : ℝ)
    (cosPos : 0 < Real.cos tile.angle) (sinPos : 0 < Real.sin tile.angle) (hit : point ∈ tile.closedSet)
    (cut : 1/2 ≤ (tile.x-east)*Real.cos tile.angle + (tile.y-north)*Real.sin tile.angle) :
    east ≤ point 0 ∨ north ≤ point 1 := by
  by_contra! both
  have left := (abs_le.mp (USq.mem_closedSet.mp hit).1).1
  unfold USq.u at left
  nlinarith only [left,cut,mul_pos (sub_pos.mpr both.1) cosPos,mul_pos (sub_pos.mpr both.2) sinPos]

#print axioms wedge
#print axioms cap_slice
#print axioms section_upper
#print axioms cap_area
#print axioms vertical_fee
#print axioms excludes_corner

end SqPack.Cap50
