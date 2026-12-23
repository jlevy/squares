/-
Bridge of the stage 4 review of issue 1399, written after reading the source's two
definitions (`SqCover.unitSquare`, `SqCover.Packs` in `lean/SqCover/Packing.lean`).

It proves that the source's predicate is this lane's blind one, `R1399.Fits`, for every
count and every real side, that `Fits` is the same over the written-out open squares,
and that the source's two theorems, taken as hypotheses, are exactly the claim in the
lane's words (both directions, so the subtraction of natural numbers hides nothing).
It imports the source's `SqCover.Packing`, which imports Mathlib only.
-/
import SqCover.Packing
import R1399Reference

namespace R1399
open SqCover

theorem unitSquare_eq_tile (c : ℝ × ℝ) (θ : ℝ) : unitSquare c θ = tile c θ := by
  have h := Real.sin_sq_add_cos_sq θ
  ext q
  constructor
  · rintro ⟨h1, h2⟩
    refine ⟨(q.1 - c.1) * Real.cos θ + (q.2 - c.2) * Real.sin θ,
      (q.2 - c.2) * Real.cos θ - (q.1 - c.1) * Real.sin θ, h1, h2, ?_⟩
    simp only [place]
    refine Prod.ext ?_ ?_ <;> simp only
    · linear_combination (c.1 - q.1) * h
    · linear_combination (c.2 - q.2) * h
  · rintro ⟨u, v, hu, hv, rfl⟩
    have e1 : ((place c θ u v).1 - c.1) * Real.cos θ + ((place c θ u v).2 - c.2) * Real.sin θ = u := by
      simp only [place]
      linear_combination u * h
    have e2 : ((place c θ u v).2 - c.2) * Real.cos θ - ((place c θ u v).1 - c.1) * Real.sin θ = v := by
      simp only [place]
      linear_combination v * h
    change |((place c θ u v).1 - c.1) * Real.cos θ + ((place c θ u v).2 - c.2) * Real.sin θ| ≤ 1 / 2 ∧
      |((place c θ u v).2 - c.2) * Real.cos θ - ((place c θ u v).1 - c.1) * Real.sin θ| ≤ 1 / 2
    rw [e1, e2]
    exact ⟨hu, hv⟩

theorem board_eq (L : ℝ) : board L = Set.Icc 0 L ×ˢ Set.Icc 0 L := by
  ext p
  change (0 ≤ p.1 ∧ p.1 ≤ L ∧ 0 ≤ p.2 ∧ p.2 ≤ L) ↔ _
  rw [Set.mem_prod, Set.mem_Icc, Set.mem_Icc]
  tauto

/-- The source's predicate is the lane's, for every count and every side. -/
theorem packs_iff_fits (n : ℕ) (L : ℝ) : Packs n L ↔ Fits n L := by
  constructor
  · rintro ⟨c, θ, wall, pair⟩
    refine ⟨c, θ, fun i => ?_, fun i j hij => ?_⟩
    · rw [← unitSquare_eq_tile, board_eq]
      exact wall i
    · rw [← unitSquare_eq_tile, ← unitSquare_eq_tile]
      exact pair i j hij
  · rintro ⟨c, θ, wall, pair⟩
    refine ⟨c, θ, fun i => ?_, fun i j hij => ?_⟩
    · rw [unitSquare_eq_tile, ← board_eq]
      exact wall i
    · rw [unitSquare_eq_tile, unitSquare_eq_tile]
      exact pair i j hij

theorem packs_set (n : ℕ) : {L : ℝ | Packs n L} = {L : ℝ | Fits n L} :=
  Set.ext fun L => packs_iff_fits n L

/-- The rotation about `c` followed by the translation to `c`, as a homeomorphism. -/
noncomputable def chart (c : ℝ × ℝ) (θ : ℝ) : (ℝ × ℝ) ≃ₜ (ℝ × ℝ) where
  toFun x := (c.1 + x.1 * Real.cos θ - x.2 * Real.sin θ, c.2 + x.1 * Real.sin θ + x.2 * Real.cos θ)
  invFun x := ((x.1 - c.1) * Real.cos θ + (x.2 - c.2) * Real.sin θ,
    (x.2 - c.2) * Real.cos θ - (x.1 - c.1) * Real.sin θ)
  left_inv := by
    intro x
    refine Prod.ext ?_ ?_ <;> simp only
    · linear_combination x.1 * Real.sin_sq_add_cos_sq θ
    · linear_combination x.2 * Real.sin_sq_add_cos_sq θ
  right_inv := by
    intro x
    refine Prod.ext ?_ ?_ <;> simp only
    · linear_combination (x.1 - c.1) * Real.sin_sq_add_cos_sq θ
    · linear_combination (x.2 - c.2) * Real.sin_sq_add_cos_sq θ
  continuous_toFun := by fun_prop
  continuous_invFun := by fun_prop

theorem tile_eq_image (c : ℝ × ℝ) (θ : ℝ) :
    tile c θ = chart c θ '' (Set.Icc (-(1 / 2)) (1 / 2) ×ˢ Set.Icc (-(1 / 2)) (1 / 2)) := by
  ext p
  constructor
  · rintro ⟨u, v, hu, hv, rfl⟩
    exact ⟨(u, v), ⟨Set.mem_Icc.mpr (abs_le.mp hu), Set.mem_Icc.mpr (abs_le.mp hv)⟩, rfl⟩
  · rintro ⟨⟨u, v⟩, ⟨hu, hv⟩, rfl⟩
    exact ⟨u, v, abs_le.mpr (Set.mem_Icc.mp hu), abs_le.mpr (Set.mem_Icc.mp hv), rfl⟩

theorem core_eq_image (c : ℝ × ℝ) (θ : ℝ) :
    core c θ = chart c θ '' (Set.Ioo (-(1 / 2)) (1 / 2) ×ˢ Set.Ioo (-(1 / 2)) (1 / 2)) := by
  ext p
  constructor
  · rintro ⟨u, v, hu, hv, rfl⟩
    exact ⟨(u, v), ⟨Set.mem_Ioo.mpr (abs_lt.mp hu), Set.mem_Ioo.mpr (abs_lt.mp hv)⟩, rfl⟩
  · rintro ⟨⟨u, v⟩, ⟨hu, hv⟩, rfl⟩
    exact ⟨u, v, abs_lt.mpr (Set.mem_Ioo.mp hu), abs_lt.mpr (Set.mem_Ioo.mp hv), rfl⟩

/-- The topological interior of a tile is the square written out with strict bounds. -/
theorem interior_tile (c : ℝ × ℝ) (θ : ℝ) : interior (tile c θ) = core c θ := by
  rw [tile_eq_image, ← Homeomorph.image_interior, interior_prod_eq, interior_Icc, core_eq_image]

theorem fits_iff_fitsCore (n : ℕ) (L : ℝ) : Fits n L ↔ FitsCore n L := by
  constructor
  · rintro ⟨c, θ, wall, pair⟩
    refine ⟨c, θ, wall, fun i j hij => ?_⟩
    rw [← interior_tile, ← interior_tile]
    exact pair i j hij
  · rintro ⟨c, θ, wall, pair⟩
    refine ⟨c, θ, wall, fun i j hij => ?_⟩
    rw [interior_tile, interior_tile]
    exact pair i j hij

theorem fits_set (n : ℕ) : {L : ℝ | Fits n L} = {L : ℝ | FitsCore n L} :=
  Set.ext fun L => fits_iff_fitsCore n L

/-- The statement of the source's `SqCover.main`. -/
def SourceMain : Prop := ∀ k : ℕ, 24 ≤ k → IsLeast {L : ℝ | Packs (k ^ 2 - 8) L} k

/-- The statement of the source's `SqCover.main_range`. -/
def SourceRange : Prop :=
  ∀ {k n : ℕ}, 24 ≤ k → k ^ 2 - 8 ≤ n → n ≤ k ^ 2 → IsLeast {L : ℝ | Packs n L} k

theorem sq_ge {k : ℕ} (hk : 24 ≤ k) : 576 ≤ k ^ 2 := Nat.pow_le_pow_left hk 2

/-- The source's main statement is the claim in the lane's words, and conversely. -/
theorem main_iff_claim : SourceMain ↔ Claim := by
  constructor
  · intro h k n hk hn
    have e : n = k ^ 2 - 8 := by omega
    rw [e]
    change IsLeast {L : ℝ | Fits (k ^ 2 - 8) L} k
    rw [← packs_set]
    exact h k hk
  · intro h k hk
    have s := sq_ge hk
    rw [packs_set]
    exact h k (k ^ 2 - 8) hk (by omega)

/-- The same for the range form. -/
theorem range_iff_claimRange : SourceRange ↔ ClaimRange := by
  constructor
  · intro h k n hk h1 h2
    change IsLeast {L : ℝ | Fits n L} k
    rw [← packs_set]
    exact h hk (by omega) h2
  · intro h k n hk h1 h2
    have s := sq_ge hk
    rw [packs_set]
    exact h k n hk (by omega) h2

/-- The claims over the written-out open squares are the same claims. -/
theorem claim_iff_core : Claim ↔ ClaimCore := by
  constructor
  · intro h k n hk hn
    change IsLeast {L : ℝ | FitsCore n L} k
    rw [← fits_set]
    exact h k n hk hn
  · intro h k n hk hn
    change IsLeast {L : ℝ | Fits n L} k
    rw [fits_set]
    exact h k n hk hn

/-- The first three cases follow from the claim. -/
theorem first_of_claim (h : Claim) : First :=
  ⟨by simpa using h 24 568 (by norm_num) (by norm_num),
   by simpa using h 25 617 (by norm_num) (by norm_num),
   by simpa using h 26 668 (by norm_num) (by norm_num)⟩

end R1399

#print axioms R1399.packs_iff_fits
#print axioms R1399.fits_iff_fitsCore
#print axioms R1399.main_iff_claim
#print axioms R1399.range_iff_claimRange
#print axioms R1399.claim_iff_core
#print axioms R1399.first_of_claim
