import SqPack.Basic

/-!
# Issue 1375, lane-r1375: control K3, four statements that must be refused

Each line offers a claimed statement, taken as a hypothesis, for a neighbouring one.  The
file must end with exactly four errors.
-/

open SqPack

example (h : IsOptimal 38 (6 + Real.sqrt 2 / 2)) : IsOptimal 38 (6 + Real.sqrt 2) := h
example (h : IsOptimal 38 (6 + Real.sqrt 2 / 2)) : IsOptimal 39 (6 + Real.sqrt 2 / 2) := h
example (h : ∀ k : ℕ, 9 ≤ k → IsOptimal (k ^ 2 - 5) k) : ∀ k : ℕ, 8 ≤ k → IsOptimal (k ^ 2 - 5) k := h
example (h : ∀ k : ℕ, 22 ≤ k → IsOptimal (k ^ 2 - 7) k) : ∀ k : ℕ, 21 ≤ k → IsOptimal (k ^ 2 - 7) k := h
