/- r1117 control twin: each statement, restated here verbatim from the frozen audit and
closed by the theorem's own term. Must compile: it shows the controls fail for their
mutation and not for a mistake in the restatement. -/
import SquarePacking
open Filter
example : ∃ c > (0 : ℝ), ∀ k : ℕ,
    c * (k : ℝ) ^ (3 / 5 : ℝ) ≤ SquarePacking.minimumWaste ((k : ℝ) + 1 / 2) :=
  SquarePacking.WastedSpace.halfInteger_three_fifths
example : ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
    c * (k : ℝ) ^ (3 / 8 : ℝ) ≤ (SquarePacking.cStar k : ℝ) :=
  SquarePacking.Deficiency.cStar_three_eighths
