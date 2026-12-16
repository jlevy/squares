/-
Control K4 of the stage 4 review of issue 1306: the statement read is the statement the
name carries. Each `example` offers the source's statement, as a hypothesis, for a
different one. Lean must refuse both; this file is expected NOT to compile.
-/
import SqPack.Basic

open SqPack

example (h : ∀ k : ℕ, 11 ≤ k → IsOptimal (k ^ 2 - 6) (k : ℝ)) :
    ∀ k : ℕ, 11 ≤ k → IsOptimal (k ^ 2 - 7) (k : ℝ) := h

example (h : ∀ k : ℕ, 11 ≤ k → IsOptimal (k ^ 2 - 6) (k : ℝ)) :
    ∀ k : ℕ, 11 ≤ k → IsOptimal (k ^ 2 - 6) ((k : ℝ) - 1) := h
