module

public import AboveInt
public import SquarePacking.WastedSpace.GridThreshold.SideBounds
public import SquarePacking.WastedSpace.GridThreshold.Obstruction
public import SquarePacking.WastedSpace.GridThreshold.StrictSign
public import SquarePacking.WastedSpace.GridThreshold.CutoffFourier

/-! # Side increments above a square grid

* `exists_gridWasteObstruction` bounds the waste from below by a constant
  times ε^(-3/2) whenever a packing beats the grid at side k + ε for small ε > 0.
* `minimumSide_extra_lower` gives the lower scale k^(-2/5) + m/k for 1 ≤ m ≤ k.
  The matching upper bound is `minimumSide_extra_upper` in `OrientationThreshold`.
* `minimumSide_one_more_two_fifths` treats the first extra tile.
  `grid_plateau_two_fifths` gives the exact tile count and waste before it fits.

`StrictSign` and `CutoffFourier` supply the two estimates in `Tests`.
`Obstruction` combines them, and `SideBounds` converts waste bounds into
bounds on the side length.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.WastedSpace

/-- A slit-masked periodic weight of mean one gives mass at least one to
every tile of sufficiently small inclination near either grid line. -/
theorem gridTestNearLine : GridTestNearLine := by
  obtain ⟨p, hp, per, h₀, h₁, zeroNear, hmean⟩ := exists_axial_profile
  refine ⟨p, GridTile.retentionThreshold, by norm_num [GridTile.retentionThreshold],
    hp, per, h₀, h₁, ?_⟩
  intro ε he he' q ha near
  exact (gridTest_signed_margin he he'.le hp per h₀ h₁ zeroNear hmean q ha.le near).1

/-- Every packing that beats its integer grid wastes at least a constant
times the inverse three-halves power of its side increment. -/
theorem exists_gridWasteObstruction : ∃ δ > (0 : ℝ), GridWasteObstruction δ δ :=
  gridWasteObstruction_of_sign_and_fourier gridTestNearLine
    (gridCutoffFourierBound_of_phase
      (gridCutoffPhaseBound_of_derivatives gridSmoothedDerivativeBound))

/-- The sharp lower bound on the side needed for the first `k` extra
tiles, allowing independent rotations. The same constant works for all `k` and `m`. -/
theorem minimumSide_extra_lower :
    ∃ a > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      a * ((k : ℝ) ^ (-(2 / 5) : ℝ) + m / (k : ℝ)) ≤ minimumSide (k ^ 2 + m) - k := by
  obtain ⟨δ, hδ, obstruction⟩ := exists_gridWasteObstruction
  exact minimumSide_extra_lower_of_obstruction hδ hδ obstruction

/-- One additional square needs a side increment of order at least `k^(-2/5)`. -/
theorem minimumSide_one_more_two_fifths :
    ∃ a > (0 : ℝ), ∀ k : ℕ, 1 ≤ k →
      a * (k : ℝ) ^ (-(2 / 5) : ℝ) ≤ minimumSide (k ^ 2 + 1) - k := by
  obtain ⟨a, ha, lower⟩ := minimumSide_extra_lower
  refine ⟨a, ha, fun k hk => ?_⟩
  exact (mul_le_mul_of_nonneg_left (le_add_of_nonneg_right (by positivity)) ha.le).trans
    (lower k 1 hk le_rfl hk)

/-- Exact grid count and optimal waste throughout the two-fifths plateau. -/
theorem grid_plateau_two_fifths :
    ∃ a > (0 : ℝ), ∀ (k : ℕ) (t : ℝ), 1 ≤ k → 0 ≤ t → t < a * (k : ℝ) ^ (-(2 / 5) : ℝ) →
      packingNumber (k + t) (k + t) = k ^ 2 ∧ minimumWaste (k + t) = 2 * k * t + t ^ 2 := by
  obtain ⟨δ, hδ, obstruction⟩ := exists_gridWasteObstruction
  exact grid_plateau_of_obstruction hδ hδ obstruction

end SquarePacking.WastedSpace
