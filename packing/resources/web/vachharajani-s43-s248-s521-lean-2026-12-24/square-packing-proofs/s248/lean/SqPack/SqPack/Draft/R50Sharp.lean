import SqPack.Draft.R50Bend
import SqPack.Draft.R50Face

open MeasureTheory

noncomputable section

namespace SqPack.Sharp50

open Bend50 Leaf50

def faceAt (bound side center off turn : ℝ) : Fin 3 → ℝ :=
  ![bound, center + secFace side (10*off) turn / 10, center + cscFace side (10*off) turn / 10]

def fee (left right : ℝ) : Fin 3 → ℝ :=
  ![0, 14*((right-left)^2/(4*(1-right)^3) + (right-left)^2/(4*(1+left)^3))/10,
    7*((right-left)^2/(4*left^3))/10]

theorem face_bend (bound side center off : ℝ) {ratio left right : ℝ} (face : Fin 3)
    (start : 0 ≤ ratio) (stop : ratio ≤ 1) (order : left ≤ right) (pos : 0 < left) (small : right < 1)
    (one : |side-10*off| ≤ 14) (two : |side+10*off| ≤ 14) :
    |blend ratio (faceAt bound side center off left face) (faceAt bound side center off right face) -
      faceAt bound side center off (blend ratio left right) face| ≤ fee left right face := by
  have scaled (first last mid upper : ℝ) (bound : |blend ratio first last-mid| ≤ upper) :
      |blend ratio (center+first/10) (center+last/10) - (center+mid/10)| ≤ upper/10 := by
    rw [show blend ratio (center+first/10) (center+last/10) - (center+mid/10) =
      (blend ratio first last-mid)/10 by unfold blend; ring, abs_div, abs_of_pos (by norm_num : (0:ℝ)<10)]
    linarith only [bound]
  fin_cases face
  · change |blend ratio bound bound - bound| ≤ 0
    rw [show blend ratio bound bound - bound = 0 by unfold blend; ring, abs_zero]
  · exact scaled _ _ _ _ (sec_bend start stop order pos small one two)
  · exact scaled _ _ _ _ (csc_bend start stop order pos two)

theorem face_physical {turn cosine sine : ℝ} (bound side center off : ℝ)
    (pos : 0 < turn) (small : turn < 1)
    (cosFrame : cosine*(1+turn^2) = 1-turn^2) (sinFrame : sine*(1+turn^2) = 2*turn) :
    faceAt bound side center off turn = faces bound (side/20) center off (cosine/2) (sine/2) := by
  have circle : 1+turn^2 ≠ 0 := by positivity
  have sec : 1-turn^2 ≠ 0 := ne_of_gt (by nlinarith only [mul_pos (show 0 < 1-turn by linarith) (show 0 < 1+turn by linarith)])
  rw [(eq_div_iff circle).mpr cosFrame, (eq_div_iff circle).mpr sinFrame]
  funext face
  fin_cases face
  · rfl
  · change center + secFace side (10*off) turn/10 = center + _
    rw [← sec_form side (10*off) turn pos small]
    field_simp [circle,sec,ne_of_gt pos] <;> ring
  · change center + cscFace side (10*off) turn/10 = center + _
    rw [← csc_form side (10*off) turn pos]
    field_simp [circle,sec,ne_of_gt pos] <;> ring

theorem endpoint_bill {ratio lower upper first last : ℝ} (start : 0 ≤ ratio) (stop : ratio ≤ 1)
    (high low : ℝ → ℝ) (penaltyHigh penaltyLow : ℝ)
    (leftBill : first ≤ high lower - penaltyHigh - (low lower + penaltyLow))
    (rightBill : last ≤ high upper - penaltyHigh - (low upper + penaltyLow))
    (highBend : |blend ratio (high lower) (high upper) - high (blend ratio lower upper)| ≤ penaltyHigh)
    (lowBend : |blend ratio (low lower) (low upper) - low (blend ratio lower upper)| ≤ penaltyLow) :
    blend ratio first last ≤ high (blend ratio lower upper) - low (blend ratio lower upper) := by
  have paid := add_le_add (mul_le_mul_of_nonneg_left leftBill (sub_nonneg.mpr stop))
    (mul_le_mul_of_nonneg_left rightBill start)
  have top := (abs_le.mp highBend).2
  have bottom := (abs_le.mp lowBend).1
  unfold blend at *; linarith only [paid,top,bottom]

theorem sharp_rail {count : ℕ} (vertical : Bool) (tile : USq) (level start stop left right ratio : ℝ)
    (atStart : 0 ≤ ratio) (atStop : ratio ≤ 1) (order : left ≤ right) (pos : 0 < left) (small : right < 1)
    (cosPos : 0 < Real.cos tile.angle) (sinPos : 0 < Real.sin tile.angle)
    (cosFrame : Real.cos tile.angle * (1+(blend ratio left right)^2) = 1-(blend ratio left right)^2)
    (sinFrame : Real.sin tile.angle * (1+(blend ratio left right)^2) = 2*blend ratio left right)
    (weights first last center off : Fin count → ℝ) (positive : ∀ site, 0 ≤ weights site)
    (normalized : ∑ site, weights site = 1) (centerEq : Chord49.mix weights center = tangent vertical tile)
    (offEq : Chord49.mix weights off = offset vertical tile level)
    (short : ∀ site, |10*off site| ≤ 9)
    (firstBill : ∀ top bottom site, first site ≤ faceAt stop 5 (center site) (off site) left top - fee left right top -
      (faceAt start (-5) (center site) (off site) left bottom + fee left right bottom))
    (lastBill : ∀ top bottom site, last site ≤ faceAt stop 5 (center site) (off site) right top - fee left right top -
      (faceAt start (-5) (center site) (off site) right bottom + fee left right bottom))
    (multiplier : ℝ) (zero : 0 ≤ multiplier) (one : multiplier ≤ 1) :
    ENNReal.ofReal (multiplier * Chord49.mix weights (fun site => blend ratio (first site) (last site))) ≤
      volume (sectionSet vertical tile level start stop) := by
  let cosine := Real.cos tile.angle
  let sine := Real.sin tile.angle
  have norm : normSq (cosine/2) (sine/2) = 1/4 := by
    unfold normSq cosine sine; linear_combination Real.cos_sq_add_sin_sq tile.angle / 4
  have midPos := pos.trans_le (blend_ge atStart atStop le_rfl order)
  have midSmall : blend ratio left right < 1 := by
    unfold blend; nlinarith only [small,mul_nonneg (sub_nonneg.mpr atStop) (sub_nonneg.mpr order)]
  apply vertex_rail vertical tile level start stop (cosine/2) (sine/2) (half_pos cosPos) (half_pos sinPos)
    (unit_support tile) weights _ center off positive normalized centerEq offEq _ zero one
  intro top bottom site
  have limits := abs_le.mp (short site)
  have sharp (side bound : ℝ) (face : Fin 3) (firstBound : |side-10*off site| ≤ 14) (lastBound : |side+10*off site| ≤ 14) :=
    face_bend bound side (center site) (off site) face atStart atStop order pos small firstBound lastBound
  have bill := endpoint_bill atStart atStop (fun turn => faceAt stop 5 (center site) (off site) turn top)
    (fun turn => faceAt start (-5) (center site) (off site) turn bottom) _ _ (firstBill top bottom site)
    (lastBill top bottom site) (sharp 5 stop top (abs_le.mpr ⟨by linarith,by linarith⟩) (abs_le.mpr ⟨by linarith,by linarith⟩))
    (sharp (-5) start bottom (abs_le.mpr ⟨by linarith,by linarith⟩) (abs_le.mpr ⟨by linarith,by linarith⟩))
  change blend ratio (first site) (last site) ≤ faceAt stop 5 (center site) (off site) (blend ratio left right) top -
    faceAt start (-5) (center site) (off site) (blend ratio left right) bottom at bill
  rw [face_physical _ _ _ _ midPos midSmall cosFrame sinFrame, face_physical _ _ _ _ midPos midSmall cosFrame sinFrame] at bill
  change _ ≤ faces stop (normSq (cosine/2) (sine/2)) _ _ _ _ top - faces start (-(normSq (cosine/2) (sine/2))) _ _ _ _ bottom
  rw [norm]
  rw [show (5:ℝ)/20 = 1/4 by norm_num, show (-5:ℝ)/20 = -(1/4) by norm_num] at bill
  exact bill

#print axioms face_bend
#print axioms face_physical
#print axioms endpoint_bill
#print axioms sharp_rail

end SqPack.Sharp50
