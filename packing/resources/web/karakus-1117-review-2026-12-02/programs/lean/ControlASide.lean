/- r1117 control: claim A with the side k + 1/2 mutated to k. Must be refused as a type mismatch. -/
import SquarePacking
example : ∃ c > (0 : ℝ), ∀ k : ℕ,
    c * (k : ℝ) ^ (3 / 5 : ℝ) ≤ SquarePacking.minimumWaste (k : ℝ) :=
  SquarePacking.WastedSpace.halfInteger_three_fifths
