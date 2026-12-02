/- r1117 control: claim B with the exponent 3/8 mutated to 1/2. Must be refused as a type mismatch. -/
import SquarePacking
open Filter
example : ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
    c * (k : ℝ) ^ (1 / 2 : ℝ) ≤ (SquarePacking.cStar k : ℝ) :=
  SquarePacking.Deficiency.cStar_three_eighths
