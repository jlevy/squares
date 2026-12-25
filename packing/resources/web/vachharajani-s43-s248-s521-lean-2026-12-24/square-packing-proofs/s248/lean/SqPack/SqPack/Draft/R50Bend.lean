import Mathlib

noncomputable section

namespace SqPack.Bend50

def blend (ratio left right : ℝ) : ℝ := (1-ratio)*left + ratio*right

theorem blend_ge {ratio left right lower : ℝ} (start : 0 ≤ ratio) (stop : ratio ≤ 1)
    (first : lower ≤ left) (last : lower ≤ right) : lower ≤ blend ratio left right := by
  unfold blend
  nlinarith only [mul_nonneg (sub_nonneg.mpr stop) (sub_nonneg.mpr first),
    mul_nonneg start (sub_nonneg.mpr last)]

theorem reciprocal_gap {ratio left right lower : ℝ} (start : 0 ≤ ratio) (stop : ratio ≤ 1)
    (pos : 0 < lower) (first : lower ≤ left) (last : lower ≤ right) :
    |blend ratio (1/left) (1/right) - 1/(blend ratio left right)| ≤
      (right-left)^2 / (4*lower^3) := by
  have center := blend_ge start stop first last
  have posLeft := pos.trans_le first
  have posRight := pos.trans_le last
  have posCenter := pos.trans_le center
  have identity : blend ratio (1/left) (1/right) - 1/(blend ratio left right) =
      (ratio*(1-ratio)*(right-left)^2)/(left*right*blend ratio left right) := by
    have hz := ne_of_gt posCenter
    unfold blend at hz ⊢
    field_simp [ne_of_gt posLeft, ne_of_gt posRight, hz]; ring
  have low : 0 ≤ ratio*(1-ratio) := mul_nonneg start (sub_nonneg.mpr stop)
  have fourth : ratio*(1-ratio) ≤ 1/4 := by nlinarith [sq_nonneg (ratio-1/2)]
  have denom : lower^3 ≤ left*right*blend ratio left right := by
    rw [pow_succ, pow_two]; gcongr
  rw [identity, abs_of_nonneg (div_nonneg (mul_nonneg low (sq_nonneg _)) (by positivity))]
  calc
    _ ≤ ((1/4)*(right-left)^2)/(lower^3) := div_le_div₀ (by positivity)
      (mul_le_mul_of_nonneg_right fourth (sq_nonneg _)) (by positivity) denom
    _ = _ := by ring

def secFace (side off turn : ℝ) : ℝ :=
  -side + (side-off)/(1-turn) + (side+off)/(1+turn)

def cscFace (side off turn : ℝ) : ℝ :=
  (side-off)*turn/2 + (side+off)/(2*turn)

theorem sec_form (side off turn : ℝ) (left : 0 < turn) (right : turn < 1) :
    (side*(1+turn^2)-2*off*turn)/(1-turn^2) = secFace side off turn := by
  have pos : 0 < 1-turn^2 := by nlinarith [mul_pos (by linarith : 0 < 1-turn) (by linarith : 0 < 1+turn)]
  unfold secFace
  field_simp [ne_of_gt pos, ne_of_gt (by linarith : 0 < 1-turn), ne_of_gt (by linarith : 0 < 1+turn)]; ring

theorem csc_form (side off turn : ℝ) (left : 0 < turn) :
    (side*(1+turn^2)+off*(1-turn^2))/(2*turn) = cscFace side off turn := by
  unfold cscFace
  field_simp [ne_of_gt left]; ring

theorem sec_bend {side off ratio left right : ℝ}
    (start : 0 ≤ ratio) (stop : ratio ≤ 1) (order : left ≤ right) (positive : 0 < left) (short : right < 1)
    (first : |side-off| ≤ 14) (last : |side+off| ≤ 14) :
    |blend ratio (secFace side off left) (secFace side off right) - secFace side off (blend ratio left right)| ≤
      14*((right-left)^2/(4*(1-right)^3) + (right-left)^2/(4*(1+left)^3)) := by
  have lo := reciprocal_gap start stop (show 0 < 1-right by linarith)
    (show 1-right ≤ 1-left by linarith) (le_refl (1-right))
  have hi := reciprocal_gap start stop (show 0 < 1+left by linarith)
    (le_refl (1+left)) (show 1+left ≤ 1+right by linarith)
  have minus : blend ratio (1-left) (1-right) = 1-blend ratio left right := by unfold blend; ring
  have plus : blend ratio (1+left) (1+right) = 1+blend ratio left right := by unfold blend; ring
  rw [minus, show (1-right-(1-left))^2 = (right-left)^2 by ring] at lo
  rw [plus, show (1+right-(1+left))^2 = (right-left)^2 by ring] at hi
  let err₁ := blend ratio (1/(1-left)) (1/(1-right)) - 1/(1-blend ratio left right)
  let err₂ := blend ratio (1/(1+left)) (1/(1+right)) - 1/(1+blend ratio left right)
  have expr : blend ratio (secFace side off left) (secFace side off right) -
      secFace side off (blend ratio left right) = (side-off)*err₁ + (side+off)*err₂ := by
    unfold secFace err₁ err₂ blend; simp only [div_eq_mul_inv]; ring
  rw [expr, mul_add]
  exact (abs_add_le _ _).trans (add_le_add (by rw [abs_mul]; gcongr)
    (by rw [abs_mul]; gcongr))

theorem csc_bend {side off ratio left right : ℝ}
    (start : 0 ≤ ratio) (stop : ratio ≤ 1) (order : left ≤ right) (positive : 0 < left)
    (last : |side+off| ≤ 14) :
    |blend ratio (cscFace side off left) (cscFace side off right) - cscFace side off (blend ratio left right)| ≤
      7*((right-left)^2/(4*left^3)) := by
  have bound := reciprocal_gap start stop positive (le_refl left) order
  have expr : blend ratio (cscFace side off left) (cscFace side off right) - cscFace side off (blend ratio left right) =
      (side+off)/2 * (blend ratio (1/left) (1/right) - 1/(blend ratio left right)) := by
    unfold cscFace blend; simp only [div_eq_mul_inv, mul_inv_rev]; ring
  rw [expr, abs_mul, abs_div, abs_of_pos (by norm_num : (0:ℝ)<2)]
  exact mul_le_mul (by linarith only [last]) bound (abs_nonneg _) (by norm_num)

#print axioms reciprocal_gap
#print axioms sec_form
#print axioms csc_form
#print axioms sec_bend
#print axioms csc_bend

end SqPack.Bend50
