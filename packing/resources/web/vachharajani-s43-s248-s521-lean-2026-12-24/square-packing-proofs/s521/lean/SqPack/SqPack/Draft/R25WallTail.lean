import SqPack.Basic

namespace SqPack.Funded.R25Tail

theorem cap_tangent (reach offset : ℝ) :
    (1/4-offset^2)*(4*reach^2-1) ≤ (reach-offset)^2 := by
  nlinarith only [sq_nonneg (2*offset*reach-1/2)]

theorem cap_sublevel {lo mid hi offset ceiling : ℝ} (west : 0 ≤ lo) (positive : 0 ≤ offset)
    (ordered : lo ≤ mid) (next : mid ≤ hi)
    (left : (lo-offset)^2 ≤ ceiling*(4*lo^2-1)) (right : (hi-offset)^2 ≤ ceiling*(4*hi^2-1)) :
    (mid-offset)^2 ≤ ceiling*(4*mid^2-1) := by
  by_cases sign : 1-4*ceiling ≤ 0
  · have sqdiff := mul_nonpos_of_nonpos_of_nonneg sign
      (mul_nonneg (sub_nonneg.mpr ordered) (show 0 ≤ mid+lo by linarith))
    nlinarith only [left,sqdiff,mul_nonneg positive (sub_nonneg.mpr ordered)]
  by_cases gap : lo < hi
  · by_contra! bad
    have strictly := mul_pos (sub_pos.mpr gap) (sub_pos.mpr bad)
    have pieces := mul_nonneg (le_of_not_ge sign)
      (mul_nonneg (sub_nonneg.mpr (ordered.trans next))
        (mul_nonneg (sub_nonneg.mpr ordered) (sub_nonneg.mpr next)))
    nlinarith only [strictly,pieces,
      mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr next) (sub_nonpos.mpr left),
      mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr ordered) (sub_nonpos.mpr right)]
  · have eq : mid = lo := by linarith
    simpa only [eq] using left

#print axioms cap_tangent
#print axioms cap_sublevel

end SqPack.Funded.R25Tail
