/-
Control K3 (negative part) of the stage 4 review of issue 1399: neighbouring statements
are refused. Every `example` below must be an error; the file is expected NOT to compile,
with exactly four type mismatches.
-/
import R1399Bridge

namespace R1399
open SqCover

/-- nine squares removed instead of eight -/
example (h : SourceMain) : ∀ k : ℕ, 24 ≤ k → IsLeast {L : ℝ | Packs (k ^ 2 - 9) L} k := h

/-- from 23 instead of from 24 -/
example (h : SourceMain) : ∀ k : ℕ, 23 ≤ k → IsLeast {L : ℝ | Packs (k ^ 2 - 8) L} k := h

/-- side `k - 1` instead of `k` -/
example (h : SourceMain) : ∀ k : ℕ, 24 ≤ k → IsLeast {L : ℝ | Packs (k ^ 2 - 8) L} ((k : ℝ) - 1) := h

/-- a lower bound of the set of sides only, offered as the least element of another count -/
example (h : SourceMain) : ∀ k : ℕ, 24 ≤ k → IsLeast {L : ℝ | Packs (k ^ 2 + 1) L} k := h

end R1399
