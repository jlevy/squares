module

public import SquarePacking.WastedSpace.Row.Envelope
public import SquarePacking.WastedSpace.Row.Jumps
public import SquarePacking.WastedSpace.Row.StartingGrid

/-! # Wasted area and side lengths uniformly across an entire row -/

@[expose] public section
noncomputable section

open Filter Set

namespace SquarePacking.WastedSpace

open FourAngles

/-- Both packing models have the same leading waste across the whole
row. The error is additive on the scale k^(3/5), including at each grid. -/
theorem uniform_row_waste {ε : ℝ} (he : 0 < ε) :
    ∀ᶠ k : ℕ in atTop, ∀ r ∈ Icc (0 : ℝ) 1,
      let w := 2 * min (r * (k : ℝ) ^ (2 / 5 : ℝ)) (sideCoefficient * (1 - r) ^ (2 / 5 : ℝ))
      |minimumWaste (k + r) / (k : ℝ) ^ (3 / 5 : ℝ) - w| ≤ ε ∧
      |orientationWaste 4 (k + r) / (k : ℝ) ^ (3 / 5 : ℝ) - w| ≤ ε :=
  Row.uniform he

/-- A positive limiting fraction determines the normalized waste,
including the zero limit at the right endpoint. -/
theorem moving_fraction_waste_limits {r : ℕ → ℝ} {c : ℝ} (pc : 0 < c)
    (hr : ∀ᶠ k in atTop, r k ∈ Icc (0 : ℝ) 1) (lim : Tendsto r atTop (nhds c)) :
    Tendsto (fun k => minimumWaste (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ))
      atTop (nhds (coefficientAt c)) ∧
    Tendsto (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ))
      atTop (nhds (coefficientAt c)) :=
  Row.moving_limits pc hr lim

/-- One additive asymptotic for all counts. The grid gap is the
distance from the area side to its ceiling, zero at a perfect square. -/
theorem uniform_side_limits :
    Tendsto (fun n : ℕ => (n : ℝ) ^ (1 / 5 : ℝ) * (minimumSide n - Real.sqrt n) -
      sideCoefficient * gridGap n ^ (2 / 5 : ℝ)) atTop (nhds 0) ∧
    Tendsto (fun n : ℕ => (n : ℝ) ^ (1 / 5 : ℝ) *
      (CompressionAngles.side 4 n - Real.sqrt n) - sideCoefficient * gridGap n ^ (2 / 5 : ℝ))
        atTop (nhds 0) :=
  Row.side_limits

/-- Every later step in the row is uniformly smaller in order. -/
theorem later_jumps_small {ε : ℝ} (he : 0 < ε) :
    ∀ᶠ k : ℕ in atTop, ∀ n ∈ Ioo (k ^ 2) ((k + 1) ^ 2),
      (k : ℝ) ^ (2 / 5 : ℝ) * (minimumSide (n + 1) - minimumSide n) < ε :=
  Row.later_jumps he

/-- The first step is eventually the unique largest jump of the row. -/
theorem first_jump_largest :
    ∀ᶠ k : ℕ in atTop, ∀ n ∈ Ioo (k ^ 2) ((k + 1) ^ 2),
      minimumSide (n + 1) - minimumSide n < minimumSide (k ^ 2 + 1) - minimumSide (k ^ 2) :=
  Row.largest_jump

/-- The first correction for a fixed positive fraction of a row. -/
theorem linear_addition_limit {α : ℝ} (pa : 0 < α) (ha : α < 2) :
    Tendsto (fun k : ℕ => (k : ℝ) ^ (2 / 5 : ℝ) *
      (minimumSide (k ^ 2 + ⌊α * k⌋₊) - (k + α / 2))) atTop
      (nhds (sideCoefficient * (1 - α / 2) ^ (2 / 5 : ℝ))) :=
  Row.linear_limit pa ha

/-- The least grid from which every subsequent size beats the target. -/
theorem starting_grid_least {α Δ : ℝ} (pa : 0 < α) (ha : α < 2) (pd : 0 < Δ) :
    IsLeast {K | GridCutoffs.belowFrom minimumSide α Δ K} (Row.startingGrid α Δ) :=
  Row.startingGrid_least pa ha pd

/-- The sharp leading coefficient for the unrestricted starting grid
as the allowed excess tends to zero from above. -/
theorem starting_grid_limit {α : ℝ} (pa : 0 < α) (ha : α < 2) :
    Tendsto (fun Δ : ℝ => (Row.startingGrid α Δ : ℝ) * Δ ^ (5 / 2 : ℝ))
      (nhdsWithin 0 (Ioi 0)) (nhds (sideCoefficient ^ (5 / 2 : ℝ) * (1 - α / 2))) :=
  Row.startingGrid_limit pa ha

/-- All subsequential limits and the exact upper envelope on real sides. -/
theorem waste_envelope :
    {b : ℝ | ∃ x : ℕ → ℝ, Tendsto x atTop atTop ∧
      Tendsto (fun k => minimumWaste (x k) / x k ^ (3 / 5 : ℝ)) atTop (nhds b)} =
        Icc (0 : ℝ) (2 * sideCoefficient) ∧
    limsup (fun L : ℝ => minimumWaste L / L ^ (3 / 5 : ℝ)) atTop = 2 * sideCoefficient :=
  Row.envelope minimumWaste (fun _ _ => le_rfl) (fun _ h => minimumWaste_le_orientationWaste 4 h)

/-- The same range of limits holds with at most four orientations. -/
theorem four_orientation_waste_envelope :
    {b : ℝ | ∃ x : ℕ → ℝ, Tendsto x atTop atTop ∧
      Tendsto (fun k => orientationWaste 4 (x k) / x k ^ (3 / 5 : ℝ)) atTop (nhds b)} =
        Icc (0 : ℝ) (2 * sideCoefficient) ∧
    limsup (fun L : ℝ => orientationWaste 4 L / L ^ (3 / 5 : ℝ)) atTop = 2 * sideCoefficient :=
  Row.envelope (orientationWaste 4) (fun _ h => minimumWaste_le_orientationWaste 4 h)
    (fun _ _ => le_rfl)

end SquarePacking.WastedSpace
