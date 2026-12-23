/-
Controls K5 of the stage 4 review of issue 1357, on the lane's own predicate `Fits`,
which `R1357Bridge.lean` identifies with the source's at 28 squares.

One unit square fits in the unit square; two do not; and the source's statement, taken
as a hypothesis, refuses side 5 and grants side 6 in the lane's wording. Mathlib only.
-/
import R1357Bridge

namespace R1357

/-- K5a. One square fits at side 1. -/
theorem fits_one : Fits 1 1 := by
  refine ⟨fun _ => (1 / 2, 1 / 2), fun _ => 0, fun _ => ?_, fun i j h => absurd (Subsingleton.elim i j) h⟩
  rintro p ⟨u, v, hu, hv, rfl⟩
  rw [abs_le] at hu hv
  change 0 ≤ (place (1 / 2, 1 / 2) 0 u v).1 ∧ (place (1 / 2, 1 / 2) 0 u v).1 ≤ 1 ∧
    0 ≤ (place (1 / 2, 1 / 2) 0 u v).2 ∧ (place (1 / 2, 1 / 2) 0 u v).2 ≤ 1
  simp only [place, Real.cos_zero, Real.sin_zero]
  refine ⟨?_, ?_, ?_, ?_⟩ <;> linarith [hu.1, hu.2, hv.1, hv.2]

theorem abs_sum (θ : ℝ) : 1 ≤ |Real.cos θ| + |Real.sin θ| := by
  have h := Real.sin_sq_add_cos_sq θ
  have a := abs_nonneg (Real.cos θ)
  have b := abs_nonneg (Real.sin θ)
  by_contra lt
  rw [not_le] at lt
  nlinarith [sq_abs (Real.cos θ), sq_abs (Real.sin θ), mul_nonneg a b]

/-- A unit square inside the unit board has the board's centre. -/
theorem centre_of_fit {c : ℝ × ℝ} {θ : ℝ} (h : tile c θ ⊆ board 1) : c = (1 / 2, 1 / 2) := by
  have corner : ∀ u v : ℝ, |u| ≤ 1 / 2 → |v| ≤ 1 / 2 →
      0 ≤ c.1 + u * Real.cos θ - v * Real.sin θ ∧ c.1 + u * Real.cos θ - v * Real.sin θ ≤ 1 ∧
      0 ≤ c.2 + u * Real.sin θ + v * Real.cos θ ∧ c.2 + u * Real.sin θ + v * Real.cos θ ≤ 1 :=
    fun u v hu hv => h ⟨u, v, hu, hv, rfl⟩
  have e : |(1 / 2 : ℝ)| ≤ 1 / 2 := by rw [abs_of_pos (by norm_num)]
  have e' : |(-(1 / 2) : ℝ)| ≤ 1 / 2 := by rw [abs_neg, abs_of_pos (by norm_num)]
  obtain ⟨a1, a2, a3, a4⟩ := corner (1 / 2) (1 / 2) e e
  obtain ⟨b1, b2, b3, b4⟩ := corner (1 / 2) (-(1 / 2)) e e'
  obtain ⟨c1, c2, c3, c4⟩ := corner (-(1 / 2)) (1 / 2) e' e
  obtain ⟨d1, d2, d3, d4⟩ := corner (-(1 / 2)) (-(1 / 2)) e' e'
  have s := abs_sum θ
  refine Prod.ext ?_ ?_ <;> simp only <;>
    rcases abs_cases (Real.cos θ) with ⟨hc, _⟩ | ⟨hc, _⟩ <;>
    rcases abs_cases (Real.sin θ) with ⟨hs, _⟩ | ⟨hs, _⟩ <;>
    rw [hc, hs] at s <;> linarith

/-- The rotation and translation of the source's tile, as a homeomorphism of the plane. -/
noncomputable def chart (o : ℝ × ℝ) (θ : ℝ) : (ℝ × ℝ) ≃ₜ (ℝ × ℝ) where
  toFun x := (o.1 + x.1 * Real.cos θ - x.2 * Real.sin θ, o.2 + x.1 * Real.sin θ + x.2 * Real.cos θ)
  invFun x := ((x.1 - o.1) * Real.cos θ + (x.2 - o.2) * Real.sin θ,
    (x.2 - o.2) * Real.cos θ - (x.1 - o.1) * Real.sin θ)
  left_inv := by
    intro x
    refine Prod.ext ?_ ?_ <;> simp only
    · linear_combination x.1 * Real.sin_sq_add_cos_sq θ
    · linear_combination x.2 * Real.sin_sq_add_cos_sq θ
  right_inv := by
    intro x
    refine Prod.ext ?_ ?_ <;> simp only
    · linear_combination (x.1 - o.1) * Real.sin_sq_add_cos_sq θ
    · linear_combination (x.2 - o.2) * Real.sin_sq_add_cos_sq θ
  continuous_toFun := by fun_prop
  continuous_invFun := by fun_prop

theorem centre_interior_src (o : ℝ × ℝ) (θ : ℝ) : centre o θ ∈ interior (srcTile o θ) := by
  change centre o θ ∈ interior (chart o θ '' (Set.Icc (0 : ℝ) 1 ×ˢ Set.Icc (0 : ℝ) 1))
  rw [← Homeomorph.image_interior, interior_prod_eq, interior_Icc]
  exact ⟨(1 / 2, 1 / 2), ⟨⟨by norm_num, by norm_num⟩, ⟨by norm_num, by norm_num⟩⟩, rfl⟩

/-- The centre of a tile is an interior point of it. -/
theorem centre_interior (c : ℝ × ℝ) (θ : ℝ) : c ∈ interior (tile c θ) := by
  have h := centre_interior_src (corner c θ) θ
  rwa [srcTile_eq, centre_corner] at h

/-- K5b. Two squares do not fit at side 1. -/
theorem not_fits_two : ¬ Fits 2 1 := by
  rintro ⟨c, θ, wall, pair⟩
  have m0 := centre_interior (c 0) (θ 0)
  have m1 := centre_interior (c 1) (θ 1)
  rw [centre_of_fit (wall 0)] at m0
  rw [centre_of_fit (wall 1)] at m1
  have d := pair 0 1 (by decide)
  rw [centre_of_fit (wall 0), centre_of_fit (wall 1)] at d
  exact Set.disjoint_left.mp d m0 m1

/-- K5c. The source's statement refuses side 5 and grants side 6, in the lane's wording. -/
theorem five_and_six (h : SourceStatement) : ¬ Fits 28 5 ∧ Fits 28 6 := by
  obtain ⟨r, lo, hi, _, _, criterion⟩ := h
  have src5 : SrcFits 5 ↔ (7 + 6 * r - r ^ 2) / (1 + 2 * r - r ^ 2) ≤ 5 := criterion 5
  have src6 : SrcFits 6 ↔ (7 + 6 * r - r ^ 2) / (1 + 2 * r - r ^ 2) ≤ 6 := criterion 6
  have den : 0 < 1 + 2 * r - r ^ 2 := by nlinarith
  rw [← srcFits_iff_fits, ← srcFits_iff_fits, src5, src6, div_le_iff₀ den, div_le_iff₀ den]
  constructor
  · nlinarith [sq_nonneg (2 * r - 1)]
  · nlinarith

end R1357

#print axioms R1357.fits_one
#print axioms R1357.not_fits_two
#print axioms R1357.five_and_six
