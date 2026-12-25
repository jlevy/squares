import SqPack.Draft.ConcaveLayerBox

/-!
# The concave layer bound: an arc of angles (round 13, draft; it closes no cell)

`arc_linear_nonneg` : let `A = (cA, sA)`, `B = (cB, sB)`, `X = (c, s)` be points of the unit circle, `X` on the arc
from `A` to `B` (counter-clockwise, less than a half turn: the three cross products below).  Then
`X = lam A + mu B` with `lam, mu ≥ 0` and `lam + mu ≤ K` for every `K ≥ 1` with `K² (1 + A·B) ≥ 2`, and a function
`p c + q s + 1/2` that is at least `(K - 1)/(2 K)` at `A` and at `B` is nonnegative at `X`.

This turns "for every angle of a slab" into two evaluations at the ends of the slab with a loss of the second order
(`(K - 1)/(2K)` is about the sixteenth of the squared arc angle), and each chord end bound it gives is a minimum /
maximum of two functions that are affine in the centre coordinate: concave / convex, as `box_mass_ge` needs.
-/

set_option linter.style.longLine false

namespace SqPack

set_option maxHeartbeats 800000 in
-- the chain of `linarith` calls over degree-4 monomials needs more than the default limit
theorem arc_linear_nonneg {cA sA cB sB c s p q K : ℝ}
    (hA : cA ^ 2 + sA ^ 2 = 1) (hB : cB ^ 2 + sB ^ 2 = 1) (hX : c ^ 2 + s ^ 2 = 1)
    (cross : 0 < cA * sB - sA * cB) (hXA : 0 ≤ cA * s - sA * c) (hXB : 0 ≤ c * sB - s * cB)
    (hK : 1 ≤ K) (hKK : 2 ≤ K ^ 2 * (1 + (cA * cB + sA * sB)))
    (fA : (K - 1) / (2 * K) ≤ p * cA + q * sA + 1 / 2)
    (fB : (K - 1) / (2 * K) ≤ p * cB + q * sB + 1 / 2) :
    0 ≤ p * c + q * s + 1 / 2 := by
  have hDne : cA * sB - sA * cB ≠ 0 := cross.ne'
  have hKpos : 0 < K := by linarith
  obtain ⟨lam, hlam⟩ : ∃ lam : ℝ, lam * (cA * sB - sA * cB) = c * sB - s * cB :=
    ⟨(c * sB - s * cB) / (cA * sB - sA * cB), div_mul_cancel₀ _ hDne⟩
  obtain ⟨mu, hmu⟩ : ∃ mu : ℝ, mu * (cA * sB - sA * cB) = cA * s - sA * c :=
    ⟨(cA * s - sA * c) / (cA * sB - sA * cB), div_mul_cancel₀ _ hDne⟩
  have hlam0 : 0 ≤ lam := nonneg_of_mul_nonneg_left (by rw [hlam]; exact hXB) cross
  have hmu0 : 0 ≤ mu := nonneg_of_mul_nonneg_left (by rw [hmu]; exact hXA) cross
  have hc : c = lam * cA + mu * cB := by
    apply mul_right_cancel₀ hDne
    linear_combination (-cA) * hlam + (-cB) * hmu
  have hs : s = lam * sA + mu * sB := by
    apply mul_right_cancel₀ hDne
    linear_combination (-sA) * hlam + (-sB) * hmu
  have unit : lam ^ 2 + mu ^ 2 + 2 * (lam * mu) * (cA * cB + sA * sB) = 1 := by
    linear_combination hX - (c + (lam * cA + mu * cB)) * hc - (s + (lam * sA + mu * sB)) * hs
      - lam ^ 2 * hA - mu ^ 2 * hB
  have dist : (cA - cB) ^ 2 + (sA - sB) ^ 2 = 2 - 2 * (cA * cB + sA * sB) := by
    linear_combination hA + hB
  have hg1 : 0 ≤ 1 - (cA * cB + sA * sB) := by
    linarith [sq_nonneg (cA - cB), sq_nonneg (sA - sB)]
  have hg : 0 < 1 + (cA * cB + sA * sB) := by
    by_contra hneg
    have hneg' : 1 + (cA * cB + sA * sB) ≤ 0 := not_lt.mp hneg
    have prod := mul_nonneg (sq_nonneg K) (neg_nonneg.mpr hneg')
    linarith [prod, hKK]
  have diff : (lam - mu) ^ 2 = 1 - 2 * (lam * mu) * (1 + (cA * cB + sA * sB)) := by
    linear_combination unit
  have hP : 2 * (lam * mu) * (1 + (cA * cB + sA * sB)) ≤ 1 := by
    linarith [sq_nonneg (lam - mu)]
  have sq_eq : (lam + mu) ^ 2 = 1 + 2 * (lam * mu) * (1 - (cA * cB + sA * sB)) := by
    linear_combination unit
  have hsum2 : (lam + mu) ^ 2 * (1 + (cA * cB + sA * sB)) ≤ 2 := by
    have scaled := mul_le_mul_of_nonneg_right hP hg1
    rw [sq_eq]
    linarith [scaled]
  have hsumK : lam + mu ≤ K := by
    by_contra hlt
    have hlt' : K < lam + mu := not_le.mp hlt
    have gap : 0 < (lam + mu - K) * (K + (lam + mu)) := mul_pos (by linarith) (by linarith)
    have gap2 := mul_pos gap hg
    linarith [gap2, hsum2, hKK]
  have halfK : K * (1 / (2 * K)) = 1 / 2 := by field_simp
  have kappa : (K - 1) / (2 * K) = 1 / 2 - 1 / (2 * K) := by field_simp
  rw [kappa] at fA fB
  have inv_nonneg : 0 ≤ 1 / (2 * K) := by positivity
  have bound : (lam + mu) * (1 / (2 * K)) ≤ 1 / 2 := by
    calc (lam + mu) * (1 / (2 * K)) ≤ K * (1 / (2 * K)) := mul_le_mul_of_nonneg_right hsumK inv_nonneg
      _ = 1 / 2 := halfK
  have partA : lam * (-(1 / (2 * K))) ≤ lam * (p * cA + q * sA) :=
    mul_le_mul_of_nonneg_left (by linarith) hlam0
  have partB : mu * (-(1 / (2 * K))) ≤ mu * (p * cB + q * sB) :=
    mul_le_mul_of_nonneg_left (by linarith) hmu0
  rw [hc, hs]
  linarith [partA, partB, bound]

end SqPack
