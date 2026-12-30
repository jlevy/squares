module

public import SquarePacking.WastedSpace.Transition.Sublinear

/-! # Wasted area on the critical scale just above an integer

The grid and the four-orientation upper bound give competing prices.
The lower estimate reserves the holes paid for by unwrapped lines.
On the same packing the angular estimate charges the remaining
holes, up to a vanishing loss from transverse crossings. This gives
both limits through the transition, including the crossover itself.
The off-slit obstruction gives exact grid capacity strictly below it.
-/

@[expose] public section
noncomputable section

open Filter Set

namespace SquarePacking.WastedSpace

open FourAngles

/-- The grid and the four-orientation construction compete on the scale
of the first extra square. The comparison holds for every finite limit. -/
theorem critical_waste_limsup {r : ℕ → ℝ} {c : ℝ} (hr : ∀ᶠ k in atTop, 0 ≤ r k)
    (scale : Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop (nhds c)) :
    limsup (fun k => minimumWaste (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop ≤
      limsup (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop ∧
    limsup (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop ≤
      2 * min c sideCoefficient := by
  refine ⟨limsup_le_limsup ?_ ?_ (isBoundedUnder_of_eventually_le
    (Transition.eventual_upper hr scale zero_lt_one)), Transition.limsup_bound hr scale⟩
  · filter_upwards [hr] with k h
    exact div_le_div_of_nonneg_right (minimumWaste_le_orientationWaste _ (by positivity))
      (by positivity)
  · refine isCoboundedUnder_le_of_eventually_le _ (x := (0 : ℝ)) ?_
    filter_upwards [hr] with k h
    have pos : 0 ≤ k + r k := by positivity
    obtain ⟨P⟩ := packingNumber_attained (k + r k) (k + r k)
    apply div_nonneg _ (by positivity)
    simpa only [Packing.waste, Fintype.card_fin, minimumWaste] using P.waste_nonneg pos pos

/-- The grid wins throughout some initial interval, including zero.
The endpoint supplied by this theorem is unspecified. -/
theorem critical_grid_interval :
    ∃ a ∈ Ioc (0 : ℝ) sideCoefficient, ∀ {r : ℕ → ℝ} {c : ℝ},
      (∀ᶠ k in atTop, 0 ≤ r k) →
      Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop (nhds c) → c < a →
      (∀ᶠ k in atTop, packingNumber (k + r k) (k + r k) = k ^ 2) ∧
      Tendsto (fun k => minimumWaste (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop (nhds (2 * c)) ∧
      Tendsto (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ))
        atTop (nhds (2 * c)) :=
  Transition.plateau

/-- The mixed estimate reduces both limits to a common selection of
contacts in the two directions on packings with extra tiles. -/
theorem critical_waste_of_selection {r : ℕ → ℝ} {c : ℝ} (hr : ∀ᶠ k in atTop, 0 ≤ r k)
    (scale : Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop (nhds c))
    (choose : Transition.Selection r) :
    Tendsto (fun k => minimumWaste (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (2 * min c sideCoefficient)) ∧
    Tendsto (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (2 * min c sideCoefficient)) :=
  Transition.limits_of_supply hr scale (Transition.supply_of_selection hr scale choose)

/-- On the critical scale just above an integer, unrestricted packings
and packings with at most four orientations have the same leading waste.
This includes both zero shift and the crossover c = sideCoefficient. -/
theorem critical_waste_limit {r : ℕ → ℝ} {c : ℝ} (hr : ∀ᶠ k in atTop, 0 ≤ r k)
    (scale : Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop (nhds c)) :
    Tendsto (fun k => minimumWaste (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (2 * min c sideCoefficient)) ∧
    Tendsto (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (2 * min c sideCoefficient)) :=
  critical_waste_of_selection hr scale (Transition.geometric_selection hr scale)

/-- At any fixed distance below the crossover, the grid is exactly
optimal on the entire interval, including its left endpoint. -/
theorem critical_grid_uniform {b : ℝ} (hb : b < sideCoefficient) :
    ∀ᶠ k : ℕ in atTop, ∀ r : ℝ, 0 ≤ r → r ≤ b * (k : ℝ) ^ (-(2 / 5) : ℝ) →
      packingNumber (k + r) (k + r) = k ^ 2 ∧ minimumWaste (k + r) = 2 * k * r + r ^ 2 := by
  filter_upwards [eventually_ge_atTop 1,Transition.exact_grid hb] with k hk grid
  intro r hr size
  have pk : 0 < (k : ℝ) := by exact_mod_cast hk
  rw [Real.rpow_neg pk.le,← div_eq_mul_inv] at size
  exact grid r hr ((le_div_iff₀ (by positivity)).mp size)

/-- The exact count holds for every subcritical limiting shift,
including c = 0. The strict inequality is essential to this proof. -/
theorem critical_grid_exact {r : ℕ → ℝ} {c : ℝ} (hr : ∀ᶠ k in atTop, 0 ≤ r k)
    (scale : Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop (nhds c))
    (hc : c < sideCoefficient) :
    ∀ᶠ k in atTop, packingNumber (k + r k) (k + r k) = k ^ 2 ∧
      minimumWaste (k + r k) = 2 * k * r k + r k ^ 2 := by
  obtain ⟨b,cb,hb⟩ := exists_between hc
  filter_upwards [hr,scale.eventually_le_const cb,Transition.exact_grid hb]
    with k h size grid using grid _ h size

/-- The first extra tile has the same leading coefficient as the
crossover in the waste bound. -/
theorem first_extra_limit :
    Tendsto (fun k : ℕ => (k : ℝ) ^ (2 / 5 : ℝ) * (minimumSide (k ^ 2 + 1) - k))
      atTop (nhds sideCoefficient) :=
  Transition.first_limit

open Asymptotics in
theorem first_extra_asymptotic :
    (fun k : ℕ => minimumSide (k ^ 2 + 1) - k) ~[atTop]
      (fun k => sideCoefficient * (k : ℝ) ^ (-(2 / 5) : ℝ)) :=
  Transition.first_equivalent

/-- When the shift tends to zero more slowly than the critical scale,
both waste coefficients tend to twice the first-extra coefficient. -/
theorem above_critical_waste_limit {r : ℕ → ℝ} (hr : ∀ᶠ k in atTop, 0 ≤ r k)
    (small : Tendsto r atTop (nhds 0))
    (large : Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop atTop) :
    Tendsto (fun k => minimumWaste (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (2 * sideCoefficient)) ∧
    Tendsto (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (2 * sideCoefficient)) :=
  Transition.beyond_limits hr small large

/-- For every eventually positive sublinear number of extra squares,
the excess over the area side has the first-extra coefficient. The same
limit holds with at most four orientations. -/
theorem sublinear_extra_limit {m : ℕ → ℕ} (pos : ∀ᶠ k in atTop, 1 ≤ m k)
    (sub : Tendsto (fun k => (m k : ℝ) / k) atTop (nhds 0)) :
    Tendsto (fun k : ℕ => (k : ℝ) ^ (2 / 5 : ℝ) *
      (minimumSide (k ^ 2 + m k) - Real.sqrt ↑(k ^ 2 + m k))) atTop (nhds sideCoefficient) ∧
    Tendsto (fun k : ℕ => (k : ℝ) ^ (2 / 5 : ℝ) *
      (CompressionAngles.side 4 (k ^ 2 + m k) - Real.sqrt ↑(k ^ 2 + m k)))
        atTop (nhds sideCoefficient) :=
  Transition.sublinear_limits pos sub

/-- Measured from the integer side, the increase includes half the
limiting scaled tile count in addition to the first-extra coefficient. -/
theorem critical_count_limit {m : ℕ → ℕ} {b : ℝ} (pos : ∀ᶠ k in atTop, 1 ≤ m k)
    (scale : Tendsto (fun k => (m k : ℝ) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop (nhds b)) :
    Tendsto (fun k : ℕ => (k : ℝ) ^ (2 / 5 : ℝ) * (minimumSide (k ^ 2 + m k) - k))
      atTop (nhds (sideCoefficient + b / 2)) ∧
    Tendsto (fun k : ℕ => (k : ℝ) ^ (2 / 5 : ℝ) * (CompressionAngles.side 4 (k ^ 2 + m k) - k))
      atTop (nhds (sideCoefficient + b / 2)) :=
  Transition.count_limits pos scale

end SquarePacking.WastedSpace
