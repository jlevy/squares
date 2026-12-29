module

public import SquarePacking.WastedSpace.CompressionAngles.Lists
public import SquarePacking.Deficiency
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Four signed orientations suffice at the unrestricted deletion order -/

@[expose] public section
noncomputable section

open Filter

namespace SquarePacking.WastedSpace.CompressionAngles

private theorem choose_scale {q : ℕ} (hq : 10000 ≤ (q : ℝ)) :
    ∃ s : Scale, s.q = q := by
  let W := 4 * q ^ 4
  let B := q ^ 5
  have power : (B : ℝ) = (q : ℝ) ^ 5 := by simp [B]
  obtain ⟨a⟩ := Tilt.exists_tilt (W := W) hq (by simp [W])
  have big : 5000000 ≤ (B : ℝ) := by
    rw [power]
    exact le_trans (by norm_num : (5000000 : ℝ) ≤ 10000 ^ 5)
      (pow_le_pow_left₀ (by norm_num) hq 5)
  obtain ⟨f, h, lo, hi, loss, slope, height, mu, short, spacing, rise⟩ := stack_data big
  exact ⟨⟨q, W, a, B, f, h, power, lo, hi, loss, slope, height, mu, short, spacing, rise⟩, rfl⟩

/-- The four-angle construction. The bounds for one, two and three
inclinations all refer to this packing. Constants are rounded up. -/
theorem four_witness {k : ℕ} (hk : 10000 ^ 8 ≤ (k : ℝ)) :
    ∃ (L : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧ P.UsesAtMost 4 ∧
      (k : ℝ) ^ 2 - n ≤ 18000 * (k : ℝ) ^ (3 / 8 : ℝ) ∧
      ShortLists P (3 * (k : ℝ) ^ (13 / 8 : ℝ)) (55 * (k : ℝ) ^ (9 / 8 : ℝ))
        (23000 * (k : ℝ) ^ (3 / 4 : ℝ)) := by
  let x := (k : ℝ) ^ (1 / 8 : ℝ)
  let q := ⌈x⌉₊
  have xp : 0 ≤ x := by unfold x; positivity
  have eighth : x ^ 8 = (k : ℝ) := by
    unfold x
    rw [← Real.rpow_mul_natCast (Nat.cast_nonneg _)]
    norm_num
  have xl : 10000 ≤ x := by
    apply le_of_pow_le_pow_left₀ (by decide : (8 : ℕ) ≠ 0) xp
    rwa [eighth]
  have ql : x ≤ q := Nat.le_ceil _
  have qu : (q : ℝ) ≤ 101 / 100 * x := by
    linarith [show (q : ℝ) < x + 1 from Nat.ceil_lt_add_one xp]
  have cap : (k : ℝ) ≤ (q : ℝ) ^ 8 := eighth.symm.trans_le (pow_le_pow_left₀ xp ql 8)
  have wide : 2 * (q : ℝ) ^ 5 ≤ k := by
    have cube := pow_le_pow_left₀ (by norm_num : (0 : ℝ) ≤ 4)
      (by linarith : 4 ≤ x) 3
    linarith only [eighth, pow_le_pow_left₀ (Nat.cast_nonneg q : (0 : ℝ) ≤ q)
      (show (q : ℝ) ≤ 2 * x by linarith) 5,
      mul_le_mul_of_nonneg_right cube (pow_nonneg xp 5)]
  obtain ⟨s, eq⟩ := choose_scale (xl.trans ql)
  obtain ⟨L, n, P, hl, lt, ang, count, lists⟩ := s.packing (k := k)
    (by rw [s.power, eq]; exact wide) (by rw [eq]; exact cap)
  have cost (m : ℕ) {a b : ℝ} (ha : 0 ≤ a) (hb : a * (101 / 100) ^ m ≤ b) :
      a * s.q ^ m ≤ b * (k : ℝ) ^ (1 / 8 * m : ℝ) := by
    rw [eq, Real.rpow_mul_natCast (Nat.cast_nonneg _)]
    apply (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (Nat.cast_nonneg q) qu m) ha).trans
    rw [mul_pow, ← mul_assoc]
    exact mul_le_mul_of_nonneg_right hb (pow_nonneg xp m)
  refine ⟨L, n, P, hl, lt, ang, count.trans ?_, lists.mono ?_ ?_ ?_⟩
  · convert cost 3 (a := 17000) (b := 18000) (by norm_num) (by norm_num) using 2
    norm_num
  · convert cost 13 (a := 2) (b := 3) (by norm_num) (by norm_num) using 2
    norm_num
  · convert cost 9 (a := 50) (b := 55) (by norm_num) (by norm_num) using 2
    norm_num
  · convert cost 6 (a := 21000) (b := 23000) (by norm_num) (by norm_num) using 2
    norm_num

/-- The lower bound holds without any restriction on the orientations. -/
theorem four_bounds :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      (∀ {L : ℝ} {n : ℕ} (_P : Packing (Fin n) L L), 0 ≤ L → L < k →
        c * (k : ℝ) ^ (3 / 8 : ℝ) ≤ (k : ℝ) ^ 2 - n) ∧
      ∃ (L : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧ P.UsesAtMost 4 ∧
        (k : ℝ) ^ 2 - n ≤ 18000 * (k : ℝ) ^ (3 / 8 : ℝ) := by
  obtain ⟨c, hc, ready⟩ := Deficiency.cStar_three_eighths
  refine ⟨c, hc, ?_⟩
  filter_upwards [ready, eventually_ge_atTop (10000 ^ 8)] with k low large
  obtain ⟨L, n, P, hl, lt, ang, loss, -⟩ :=
    four_witness (k := k) (by exact_mod_cast large)
  refine ⟨?_, L, n, P, hl, lt, ang, loss⟩
  intro d m Q hd hdk
  have bound := Q.card_le_strictPackingNumber hd hdk
  rw [Fintype.card_fin] at bound
  have cost := sq_sub_strictPackingNumber (show 0 < k by omega)
  linarith only [cost, low, (Nat.cast_le.mpr bound : (m : ℝ) ≤ strictPackingNumber k)]

end SquarePacking.WastedSpace.CompressionAngles
