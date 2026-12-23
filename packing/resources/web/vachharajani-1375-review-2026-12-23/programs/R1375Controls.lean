import SqPack.Basic

/-!
# Issue 1375, lane-r1375: controls K1 and K3 on the statements

Against the source's `Basic.lean` only.  K3: the side of claim 1 parses as `6 + (√2)/2`
and lies between 6.7071 and 6.7072; `IsOptimal n` holds for at most one side, so the
statement of claim 1 excludes the side `6 + √2`; the natural subtractions at the ends of
the families are true subtractions.  K1: `#print axioms` shows the axiom of a
`native_decide` and shows none for `decide +kernel`.
-/

open SqPack

example : (6 + Real.sqrt 2 / 2 : ℝ) = 6 + (Real.sqrt 2) / 2 := rfl

example : (6.7071 : ℝ) < 6 + Real.sqrt 2 / 2 ∧ 6 + Real.sqrt 2 / 2 < (6.7072 : ℝ) := by
  have h := Real.sq_sqrt (show (0 : ℝ) ≤ 2 by norm_num)
  have p := Real.sqrt_nonneg 2
  constructor <;> nlinarith

theorem k3_pins_side (h : IsOptimal 38 (6 + Real.sqrt 2 / 2)) : ¬ IsOptimal 38 (6 + Real.sqrt 2) := by
  intro h'
  have same := h.unique h'
  have p : 0 < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
  linarith

example : (9 : ℕ) ^ 2 - 5 = 76 := by decide
example : (18 : ℕ) ^ 2 - 7 = 317 := by decide
example : (22 : ℕ) ^ 2 - 7 = 477 := by decide
example : (31 : ℕ) ^ 2 - 5 = 956 := by decide

example (h : ∀ k : ℕ, 9 ≤ k → IsOptimal (k ^ 2 - 5) k) : IsOptimal 76 9 := by
  simpa using h 9 (by norm_num)

example (h : ∀ k : ℕ, 22 ≤ k → IsOptimal (k ^ 2 - 7) k) : IsOptimal 477 22 := by
  simpa using h 22 (by norm_num)

theorem k1_native : (2 ^ 10 : ℕ) = 1024 := by native_decide
theorem k1_kernel : (2 ^ 10 : ℕ) = 1024 := by decide +kernel

#print axioms k3_pins_side
#print axioms k1_native
#print axioms k1_kernel
