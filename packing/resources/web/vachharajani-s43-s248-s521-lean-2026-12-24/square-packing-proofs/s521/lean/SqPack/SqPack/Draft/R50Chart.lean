import SqPack.Draft.R50Leaf

noncomputable section

namespace SqPack.Chart50

def quad (leading linear constant turn : ℝ) : ℝ :=
  leading * turn ^ 2 - 2 * linear * turn + constant

def chartTest (leading linear constant left right : ℝ) : Prop :=
  (linear ≤ leading * left ∧ 0 ≤ quad leading linear constant left) ∨
  (leading * right ≤ linear ∧ 0 ≤ quad leading linear constant right) ∨
  linear ^ 2 ≤ leading * constant

theorem chart_nonneg {leading linear constant left right turn : ℝ} (positive : 0 < leading)
    (lower : left ≤ turn) (upper : turn ≤ right) (test : chartTest leading linear constant left right) :
    0 ≤ quad leading linear constant turn := by
  rcases test with ⟨slope, bound⟩ | ⟨slope, bound⟩ | minimum
  · unfold quad at *
    nlinarith only [bound, mul_nonneg positive.le (sq_nonneg (turn - left)),
      mul_nonneg (sub_nonneg.mpr lower) (sub_nonneg.mpr slope)]
  · unfold quad at *
    nlinarith only [bound, mul_nonneg positive.le (sq_nonneg (turn - right)),
      mul_nonneg (sub_nonneg.mpr upper) (sub_nonneg.mpr slope)]
  · unfold quad
    by_contra! bad
    nlinarith only [mul_neg_of_pos_of_neg positive bad, sq_nonneg (leading * turn - linear), minimum]

theorem projected_support {cosine sine turn coeffCos coeffSin : ℝ}
    (cosChart : cosine * (1 + turn ^ 2) = 1 - turn ^ 2)
    (sinChart : sine * (1 + turn ^ 2) = 2 * turn)
    (test : 0 ≤ quad (1/2 + coeffCos) coeffSin (1/2 - coeffCos) turn) :
    coeffCos * cosine + coeffSin * sine ≤ 1/2 := by
  have positive : 0 < 1 + turn ^ 2 := by positivity
  apply (le_of_mul_le_mul_right _ positive)
  calc
    (coeffCos * cosine + coeffSin * sine) * (1 + turn ^ 2) =
        coeffCos * (1-turn ^ 2) + coeffSin * (2*turn) := by linear_combination coeffCos*cosChart + coeffSin*sinChart
    _ ≤ 1/2 * (1+turn ^ 2) := by unfold quad at test; linarith only [test]

theorem chart_support (tile : USq) {along across left right turn : ℝ}
    (alongPos : 0 < along) (acrossPos : 0 < across)
    (leading : 0 < 1/2 + (along - across))
    (cosPos : 0 ≤ Real.cos tile.angle) (sinPos : 0 ≤ Real.sin tile.angle)
    (cosChart : Real.cos tile.angle * (1 + turn ^ 2) = 1 - turn ^ 2)
    (sinChart : Real.sin tile.angle * (1 + turn ^ 2) = 2 * turn)
    (lower : left ≤ turn) (upper : turn ≤ right)
    (plus : chartTest (1/2 + (along + across)) (across - along) (1/2 - (along + across)) left right)
    (minus : chartTest (1/2 + (along - across)) (across + along) (1/2 - (along - across)) left right) :
    Leaf50.support tile along across := by
  have first := projected_support cosChart sinChart (chart_nonneg (by positivity) lower upper plus)
  have second := projected_support cosChart sinChart (chart_nonneg leading lower upper minus)
  unfold Leaf50.support
  rw [abs_of_nonneg (add_nonneg (mul_nonneg alongPos.le cosPos) (mul_nonneg acrossPos.le sinPos))]
  rcases le_total 0 (across * Real.cos tile.angle - along * Real.sin tile.angle) with pos | neg
  · rw [abs_of_nonneg pos]; linarith only [first]
  · rw [abs_of_nonpos neg]; linarith only [second]

#print axioms chart_nonneg
#print axioms projected_support
#print axioms chart_support

end SqPack.Chart50
