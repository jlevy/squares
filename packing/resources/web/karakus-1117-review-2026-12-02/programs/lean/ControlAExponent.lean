/- r1117 control: claim A with the exponent 3/5 mutated to 2/3. Must be refused as a type mismatch. -/
import SquarePacking
example : ∃ c > (0 : ℝ), ∀ k : ℕ,
    c * (k : ℝ) ^ (2 / 3 : ℝ) ≤ SquarePacking.minimumWaste ((k : ℝ) + 1 / 2) :=
  SquarePacking.WastedSpace.halfInteger_three_fifths
