module

public import SquarePacking.StripMeasure.Rectangle
public import SquarePacking.StripMeasure.SmallBox

/-! # Minimum side lengths from the strip measure

The rectangle obstruction gives an explicit improvement over the area bound
for every nonsquare count from eight onwards, and exact values one tile short of a grid.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.StripMeasure

/-- Corollary 6.2. The explicit side bound for nonsquare counts is strictly above `√N`. -/
theorem minimumSide_lower {N : ℕ} (hN : 8 ≤ N) (hns : ¬ IsSquare N) :
    let t := 1 / 2 + Real.sqrt ((N : ℝ) - ⌊Real.sqrt (N : ℝ)⌋₊ + 1 / 4)
    t ≤ minimumSide N ∧ Real.sqrt (N : ℝ) < t := by
  rw [Real.nat_floor_real_sqrt_eq_nat_sqrt]
  let k := Nat.sqrt N
  let r := Real.sqrt ((N : ℝ) - k + 1 / 4)
  let t := 1 / 2 + r
  change t ≤ minimumSide N ∧ Real.sqrt N < t
  have hk2 : 2 ≤ k := Nat.le_sqrt'.mpr (by omega)
  have hk : (2 : ℝ) ≤ k := by exact_mod_cast hk2
  have hnlo : k ^ 2 < N := (Nat.sqrt_le' N).lt_of_ne (by
    intro he
    exact hns ⟨k, by simpa [pow_two] using he.symm⟩)
  have hnhi : N + 1 ≤ (k + 1) ^ 2 := Nat.lt_succ_sqrt' N
  have h₁ : (k : ℝ) ^ 2 < N := by exact_mod_cast hnlo
  have h₂ : (N : ℝ) + 1 ≤ (k + 1 : ℝ) ^ 2 := by exact_mod_cast hnhi
  have hr₀ : 0 ≤ r := Real.sqrt_nonneg _
  have hrsq : r ^ 2 = (N : ℝ) - k + 1 / 4 := Real.sq_sqrt (by
    have le : (k : ℝ) ≤ N := by exact_mod_cast Nat.sqrt_le_self N
    linarith)
  have low : (k : ℝ) < t := by
    have hh := (sq_lt_sq₀ (show 0 ≤ (k : ℝ) - 1 / 2 by linarith) hr₀).mp
      (show ((k : ℝ) - 1 / 2) ^ 2 < r ^ 2 by nlinarith)
    dsimp only [t]; linarith
  have high : t ≤ (k : ℝ) + 1 := by
    have hh := (sq_le_sq₀ hr₀ (show 0 ≤ (k : ℝ) + 1 / 2 by linarith)).mp
      (show r ^ 2 ≤ ((k : ℝ) + 1 / 2) ^ 2 by nlinarith)
    dsimp only [t]; linarith
  have ceil : ⌈t⌉₊ = k + 1 := le_antisymm (Nat.ceil_le.mpr (by simpa using high))
    (Nat.add_one_le_ceil_iff.mpr low)
  have ht : 3 ≤ t := by
    by_cases h8 : N = 8
    · have hk8 : k = 2 := by
        dsimp only [k]
        rw [h8]
        exact (Nat.eq_sqrt'.mpr (by decide : 2 ^ 2 ≤ 8 ∧ 8 < (2 + 1) ^ 2)).symm
      have he : r ^ 2 = (5 / 2 : ℝ) ^ 2 := by rw [hrsq, h8, hk8]; norm_num
      have hh := (sq_le_sq₀ (show (0 : ℝ) ≤ 5 / 2 by norm_num) hr₀).mp he.ge
      dsimp only [t]; linarith
    · have hk3 : 3 ≤ k := Nat.le_sqrt'.mpr (by omega)
      exact (show (3 : ℝ) ≤ k by exact_mod_cast hk3).trans low.le
  have hquad : t ^ 2 - t + k = (N : ℝ) := by dsimp only [t]; nlinarith
  constructor
  · by_contra! h
    obtain ⟨_, ⟨P⟩⟩ := minimumSide_attained N
    have hrect := rectangle_bound P (a := t) (b := t) (by linarith) ht h h
    rw [ceil, Nat.add_sub_cancel] at hrect
    nlinarith
  · exact (Real.sqrt_lt (Nat.cast_nonneg N) (by linarith : 0 ≤ t)).mpr (by nlinarith)

/-- Corollary 1.2. Removing a single tile from an integer grid leaves the
minimum side length unchanged, for every integer `k ≥ 2`. -/
theorem minimumSide_sq_sub_one {k : ℕ} (hk : 2 ≤ k) : minimumSide (k ^ 2 - 1) = k := by
  rcases eq_or_lt_of_le hk with h | h
  · subst k
    simpa using minimumSide_three
  apply le_antisymm ((minimumSide_mono (Nat.sub_le ..)).trans_eq (minimumSide_sq k))
  by_contra! hlt
  obtain ⟨_, ⟨P⟩⟩ := minimumSide_attained (k ^ 2 - 1)
  have hk3 : (3 : ℝ) ≤ k := by exact_mod_cast (show 3 ≤ k by omega)
  have hrect := rectangle_bound P (a := k) (b := k) (by linarith) hk3 hlt hlt
  have hk1 : 1 ≤ k := by omega
  have hkpow : 1 ≤ k ^ 2 := Nat.one_le_pow _ _ hk1
  rw [Nat.ceil_natCast, Nat.cast_sub hkpow, Nat.cast_sub hk1, Nat.cast_pow, Nat.cast_one] at hrect
  nlinarith

end SquarePacking.StripMeasure
