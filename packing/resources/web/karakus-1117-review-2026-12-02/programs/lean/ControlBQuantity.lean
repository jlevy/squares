/- r1117 control: claim B with `cStar k` mutated to `cStar (k + 1)`. Must be refused as a type mismatch. -/
import SquarePacking
open Filter
example : ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
    c * (k : ℝ) ^ (3 / 8 : ℝ) ≤ (SquarePacking.cStar (k + 1) : ℝ) :=
  SquarePacking.Deficiency.cStar_three_eighths
