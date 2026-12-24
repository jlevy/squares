/-
Controls K3 (positive part) and K4 of the stage 4 review of issue 1399.

K3: the predicate is neither empty nor trivial. One unit square fits at side 1 and two do
not, for the lane's `Fits` and, through the bridge, for the source's `Packs`; a count has
at most one least side. K4: the axiom report of this toolchain shows a `sorry`, shows an
evaluation by `native_decide`, and shows neither for a kernel decision.
-/
import R1399Bridge

namespace R1399
open SqCover

/-- K3a. One square fits at side 1. -/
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

/-- The centre of a tile is an interior point of it. -/
theorem centre_interior (c : ℝ × ℝ) (θ : ℝ) : c ∈ interior (tile c θ) := by
  rw [interior_tile]
  refine ⟨0, 0, by norm_num, by norm_num, ?_⟩
  simp [place]

/-- K3b. Two squares do not fit at side 1. -/
theorem not_fits_two : ¬ Fits 2 1 := by
  rintro ⟨c, θ, wall, pair⟩
  have m0 := centre_interior (c 0) (θ 0)
  have m1 := centre_interior (c 1) (θ 1)
  rw [centre_of_fit (wall 0)] at m0
  rw [centre_of_fit (wall 1)] at m1
  have d := pair 0 1 (by decide)
  rw [centre_of_fit (wall 0), centre_of_fit (wall 1)] at d
  exact Set.disjoint_left.mp d m0 m1

/-- K3c. The same two facts for the source's predicate. -/
theorem packs_one_and_not_two : Packs 1 1 ∧ ¬ Packs 2 1 :=
  ⟨(packs_iff_fits 1 1).mpr fits_one, fun h => not_fits_two ((packs_iff_fits 2 1).mp h)⟩

/-- K3d. A count has at most one least side. -/
theorem side_unique {n : ℕ} {a b : ℝ} (ha : IsSide n a) (hb : IsSide n b) : a = b :=
  ha.unique hb

/-- K3e. The source's statement, as a hypothesis, refuses side 23 for 568 squares and grants 24. -/
theorem k3_568 (h : SourceMain) : ¬ Fits 568 23 ∧ Fits 568 24 := by
  have t := (main_iff_claim.mp h) 24 568 (by norm_num) (by norm_num)
  refine ⟨fun f => ?_, by simpa using t.1⟩
  have := t.2 f
  norm_num at this

/-- K4a. An evaluation by compiled code. -/
theorem k4_native : (2 : ℕ) ^ 10 = 1024 := by native_decide

/-- K4b. A kernel decision. -/
theorem k4_kernel : (2 : ℕ) ^ 10 = 1024 := by decide +kernel

/-- K4c. A gap. -/
theorem k4_sorry : (2 : ℕ) ^ 10 = 1024 := sorry

end R1399

#print axioms R1399.fits_one
#print axioms R1399.not_fits_two
#print axioms R1399.packs_one_and_not_two
#print axioms R1399.side_unique
#print axioms R1399.k3_568
#print axioms R1399.k4_native
#print axioms R1399.k4_kernel
#print axioms R1399.k4_sorry
