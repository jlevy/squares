/- r1117 control: both statements proved by `sorry`. Lean accepts them with a warning; the
axiom list must then name `sorryAx`, which the acceptance rule refuses. -/
import SquarePacking
open Filter
theorem r1117_sorry_A : ∃ c > (0 : ℝ), ∀ k : ℕ,
    c * (k : ℝ) ^ (3 / 5 : ℝ) ≤ SquarePacking.minimumWaste ((k : ℝ) + 1 / 2) := by
  sorry
theorem r1117_sorry_B : ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
    c * (k : ℝ) ^ (3 / 8 : ℝ) ≤ (SquarePacking.cStar k : ℝ) := by
  sorry
#print axioms r1117_sorry_A
#print axioms r1117_sorry_B
