module

public import SquarePacking.WastedSpace.CompressionAngles.Lower
public import SquarePacking.WastedSpace.CompressionAngles.Stacks
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Matching three-orientation deletion bounds -/

@[expose] public section
noncomputable section

open Filter

namespace SquarePacking.WastedSpace.CompressionAngles

/-- A compressed packing with an upright core, one stack angle and one
common angle for all end columns. The constant is deliberately coarse. -/
theorem three_witness {k : ℕ} (hk : 1000 ^ 5 ≤ (k : ℝ)) :
    ∃ (L β α : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧
      (k : ℝ) ^ 2 - n ≤ 150 * (k : ℝ) ^ (2 / 5 : ℝ) ∧
      ∀ i, (P.tile i).angle ∈ ({0, β, α} : Set ℝ) := by
  let x := (k : ℝ) ^ (1 / 5 : ℝ)
  let q := ⌈x⌉₊
  have xp : 0 ≤ x := by unfold x; positivity
  have fifth : x ^ 5 = (k : ℝ) := by
    unfold x
    rw [← Real.rpow_mul_natCast (Nat.cast_nonneg _)]
    norm_num
  have two : (k : ℝ) ^ (2 / 5 : ℝ) = x ^ 2 := by
    unfold x
    rw [← Real.rpow_mul_natCast (Nat.cast_nonneg _)]
    norm_num
  have xl : 1000 ≤ x := by
    apply le_of_pow_le_pow_left₀ (by decide : (5 : ℕ) ≠ 0) xp
    rwa [fifth]
  have ql : x ≤ q := Nat.le_ceil _
  have qu : (q : ℝ) ≤ 101 / 100 * x := by
    linarith [show (q : ℝ) < x + 1 from Nat.ceil_lt_add_one xp]
  have cap : (k : ℝ) ≤ (q : ℝ) ^ 5 := fifth.symm.trans_le (pow_le_pow_left₀ xp ql 5)
  have wide : 2 * (q : ℝ) ^ 3 ≤ k := by
    have sq : 16 ≤ x ^ 2 := by nlinarith
    linarith only [fifth, pow_le_pow_left₀ (Nat.cast_nonneg q : (0 : ℝ) ≤ q)
      (show (q : ℝ) ≤ 2 * x by linarith) 3,
      mul_le_mul_of_nonneg_right sq (pow_nonneg xp 3)]
  obtain ⟨L, β, α, hl, lt, fit⟩ := square_at_scale (xl.trans ql) wide cap
  obtain ⟨n, P, count, angles⟩ := fit.toPacking
  refine ⟨L, β, α, n, P, hl, lt, ?_, angles⟩
  rw [two]
  linarith only [count, pow_le_pow_left₀ (Nat.cast_nonneg q) qu 2, sq_nonneg x]

/-- In the three-orientation problem the number of deletions is Θ(k^(2/5)).
Both orientations of every inclination are allowed in the stronger lower
bound `three_inclinations`. The witness here uses three signed angles. -/
theorem three_bounds :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      (∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L), 0 ≤ L → L < k → P.UsesAtMost 3 →
        c * (k : ℝ) ^ (2 / 5 : ℝ) < (k : ℝ) ^ 2 - n) ∧
      ∃ (L : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧ P.UsesAtMost 3 ∧
        (k : ℝ) ^ 2 - n ≤ 150 * (k : ℝ) ^ (2 / 5 : ℝ) := by
  obtain ⟨c, hc, ready⟩ := three_orientations
  refine ⟨c, hc, ?_⟩
  filter_upwards [ready, eventually_ge_atTop (1000 ^ 5)] with k low large
  obtain ⟨L, β, α, n, P, hl, lt, loss, ang⟩ :=
    three_witness (k := k) (by exact_mod_cast large)
  refine ⟨low, L, n, P, hl, lt, ?_, loss⟩
  classical
  let S : Finset ℝ := {0, β, α}
  have size : S.card ≤ 3 := by
    exact (Finset.card_insert_le ..).trans
      (Nat.succ_le_succ ((Finset.card_insert_le ..).trans (by simp)))
  refine ⟨S.image orientation, Finset.card_image_le.trans size, fun i => ?_⟩
  have hi : (P.tile i).angle ∈ S := by simpa [S] using ang i
  exact Finset.mem_image_of_mem orientation hi

end SquarePacking.WastedSpace.CompressionAngles
