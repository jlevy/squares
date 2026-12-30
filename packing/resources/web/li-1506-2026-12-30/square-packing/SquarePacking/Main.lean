module

public import SquarePacking.UpperBound
public import SquarePacking.LowerBound

/-!
# Three-Phase Wasted Area Law for 2D Unit-Square Packing (`SquarePacking.Main`)

Combines the constructive upper bound (`SquarePacking.UpperBound`) and the matching lower bound
(`SquarePacking.LowerBound`) for unrestricted packings of freely rotated open unit squares inside
`[0, k - δ]²` (`k ∈ ℕ`, `k ≥ 2`, `δ ∈ (0, 1/2]`).

## Main Declarations in `namespace SquarePacking`

- `main_three_phase_theorem`: matching two-sided bound on `minWastedArea (k - δ)` with explicit
  positive rational constants `c_lb` and `C_ub`;
- `main_three_phase_packing_theorem`: direct packing-level form combining the universal lower
  bound (`∀ P`) and constructive upper bound (`∃ P`);
- One-sided and endpoint bounds exported in `SquarePacking`:
  `three_phase_lower_bound`, `three_phase_upper_bound`, `minWastedArea_three_phase_lb`,
  `minWastedArea_three_phase_ub`, `minWastedArea_three_eighths_lb`,
  `minWastedArea_three_fifths_lb`, `explicit_three_fifths_ub`, and `minWastedArea_three_fifths_ub`.
-/

@[expose] public section

namespace SquarePacking

/-- **Main Three-Phase Theorem**: for every integer `k ≥ 2` and every shortfall `δ ∈ (0, 1/2]`,
the minimum wasted area `minWastedArea (k - δ)` satisfies matching two-sided bounds
`c_lb * threePhaseEnvelope k δ ≤ minWastedArea (k - δ) ≤ C_ub * threePhaseEnvelope k δ`
with explicit positive rational constants `c_lb` and `C_ub`. -/
theorem main_three_phase_theorem (k : ℕ) (hk : 2 ≤ k) (δ : ℝ)
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    c_lb * threePhaseEnvelope k δ ≤ minWastedArea ((k : ℝ) - δ) ∧
    minWastedArea ((k : ℝ) - δ) ≤ C_ub * threePhaseEnvelope k δ :=
  ⟨minWastedArea_three_phase_lb hk hδ0 hδ1,
   minWastedArea_three_phase_ub k hk δ hδ0 hδ1⟩

/-- Packing-level form of `main_three_phase_theorem`: every packing `P : Packing (k - δ)` wastes
at least `c_lb * threePhaseEnvelope k δ`, and there exists an explicit packing wasting at most
`C_ub * threePhaseEnvelope k δ`. -/
theorem main_three_phase_packing_theorem (k : ℕ) (hk : 2 ≤ k) (δ : ℝ)
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    (∀ P : Packing ((k : ℝ) - δ), c_lb * threePhaseEnvelope k δ ≤ wastedArea P) ∧
    (∃ P : Packing ((k : ℝ) - δ), wastedArea P ≤ C_ub * threePhaseEnvelope k δ) :=
  ⟨fun P => three_phase_lower_bound hk hδ0 hδ1 P,
   three_phase_upper_bound k hk δ hδ0 hδ1⟩

/-- Infimal `O(k^{3/5})` upper bound across `δ ∈ (0, 1/2]`. -/
theorem minWastedArea_three_fifths_ub (k : ℕ) (hk : 2 ≤ k) (δ : ℝ)
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    minWastedArea ((k : ℝ) - δ) ≤ C_ub * (k : ℝ) ^ ((3 : ℝ) / 5) := by
  rcases explicit_three_fifths_ub k hk δ hδ0 hδ1 with ⟨P, hP⟩
  exact (minWastedArea_le P).trans hP

end SquarePacking
