import SquarePacking

/- Check that the main results are usable with exactly the advertised inputs.
   An axiom audit alone would allow a theorem to acquire an extra hypothesis. -/

open Filter

namespace SquarePacking

section Interpolation

open Finite.Interpolation

variable {b : Board} {n : ℕ} {t : ℝ}

example (b : Board) (t : ℝ) : b.contract t b.L = b.L - t * b.W :=
  b.shortened t

example (b : Board) (x σ d : ℝ) (hs : |σ| = 1) (hd : 0 ≤ d) :
    |2 * (∫ v in (0 : ℝ)..d / 2, b.height (x + σ * v)) - d * b.height x| ≤
      d ^ 2 / (4 * b.r) :=
  b.displacement x σ d hs hd

example (h : b.Geometry) (ht : 0 < t) (hτ : t ≤ 0.04) (hn : b.price t < n) :
    b.side t < minimumSide n :=
  Board.tapered h ht hτ hn

example (h : b.Geometry) (hw : b.Wide) (ht : 0 < t) (hτ : t ≤ 0.04)
    (hn : b.price t < n) (hu : (n : ℝ) < b.u) :
    b.L - (b.u - n) / (b.u - b.price t) * (b.L - b.side t) < minimumSide n :=
  Board.linear h hw ht hτ hn hu

example (h : b.Geometry) (ht : 0 < t) (hτ : t ≤ 0.04)
    (hn : b.price t < n) (hu : (n : ℝ) < b.u) (i : ℕ) :
    b.side (b.iterate n t i) < minimumSide n :=
  Board.iterative h ht hτ hn hu i

example (h : b.Geometry) (ht : 0 < t) (hτ : t ≤ 0.04)
    (hn : b.price t < n) (hu : b.u = n) : b.L ≤ minimumSide n :=
  Board.endpoint h ht hτ hn hu

example (h : b.Geometry) (wide : b.Wide) (ht : 0 < t) (hτ : t ≤ 0.04)
    {d : ℝ} (area : b.price t + d ≤ b.side t ^ 2)
    (slope : b.u - b.price t ≤ 2 * b.side t * (b.L - b.side t))
    (lo : b.price t < n) (hi : (n : ℝ) + d ≤ b.L ^ 2) :
    (n : ℝ) + d ≤ minimumSide n ^ 2 :=
  Board.area_interval h wide ht hτ area slope lo hi

example (depth : 2 * b.q ≤ b.L - b.w) (ht : 0 ≤ t) (hu : t < 1) :
    b.side t ^ 2 - b.price t ≤ b.L ^ 2 - b.u :=
  Board.correction_ceiling depth ht hu

end Interpolation

section FiveUnits

open Finite.FiveUnits

variable {k m : ℕ}

example (hk : 610 ≤ k) (hm : 1 ≤ m) (geom : Reduction k m) (tests : UniformChecks) :
    min (((k : ℝ) + 1) ^ 2) ((k : ℝ) ^ 2 + m + 5) ≤ minimumSide (k ^ 2 + m) ^ 2 :=
  Finite.FiveUnits.uniform hk hm geom tests

example (hk : 21 ≤ k) (hm : 1 ≤ m) (hi : m ≤ 2 * k)
    (range : Range k m) (geom : Reduction k m) (checks : UniformChecks)
    (finite : ∀ i j : ℕ, 21 ≤ i → i < 610 → 1 ≤ j → j ≤ 2 * i → Range i j →
      Certificate i j) :
    min (((k : ℝ) + 1) ^ 2) ((k : ℝ) ^ 2 + m + 5) ≤ minimumSide (k ^ 2 + m) ^ 2 :=
  correction hk hm hi range geom checks finite

example {x : ℝ} (hk : 610 ≤ k) (lo : k ≤ x) (hi : x < k + 1)
    (geom : ∀ m : ℕ, 1 ≤ m → Reduction k m) (checks : UniformChecks) :
    (minimumWaste x ≤ 5 ↔ x ≤ Real.sqrt ((k : ℝ) ^ 2 + 5)) ∧
    (minimumWaste x ≤ 5 → packingNumber x x = k ^ 2) :=
  Finite.FiveUnits.grid_threshold hk lo hi geom checks

end FiveUnits

section GridIntervals

open SquarePacking.Finite

variable {k : ℕ} {x : ℝ}

-- Keep the precise range and the direction of the cited bound visible.
example (grid : GridCertificates) (cited : CitedBounds)
    (earlier : ∀ i m : ℕ, 10 ≤ i → i ≤ 20 → 1 ≤ m → i ^ 2 + m + 7 ≤ (i + 1) ^ 2 →
      (i : ℝ) ^ 2 + m + 49 / 8 ≤ minimumSide (i ^ 2 + m) ^ 2)
    (walls : SixDeletions.Uniform) (boards : SixDeletions.FiniteChecks)
    (hk : 6 ≤ k) (hk' : k ≤ 20) (lo : k ≤ x) (hi : x < k + 1) :
    (minimumWaste x ≤ 5 ↔ x ≤ Real.sqrt ((k : ℝ) ^ 2 + 5)) ∧
    (x ≤ Real.sqrt ((k : ℝ) ^ 2 + 6) → packingNumber x x = k ^ 2) :=
  GridIntervals.small grid cited earlier walls boards hk hk' lo hi

example (hk : 610 ≤ k) (lo : k ≤ x) (hi : x < k + 1)
    (geom : ∀ m : ℕ, 1 ≤ m → FiveUnits.Reduction k m) (checks : FiveUnits.UniformChecks) :
    (minimumWaste x ≤ 5 ↔ x ≤ Real.sqrt ((k : ℝ) ^ 2 + 5)) ∧
    (x ≤ Real.sqrt ((k : ℝ) ^ 2 + 6) → packingNumber x x = k ^ 2) :=
  GridIntervals.large hk lo hi geom checks

end GridIntervals

section Growth

open Finite.Growth

example {k m : ℕ} (hk : 610 ≤ k) (hm : 1 ≤ m) (geom : Reduction k m) (checks : Checks) :
    min (((k : ℝ) + 1) ^ 2) ((k : ℝ) ^ 2 + m +
      max 5 (((k : ℝ) / 14) ^ (3 / 8 : ℝ))) ≤ minimumSide (k ^ 2 + m) ^ 2 :=
  (min_le_min le_rfl (add_le_add le_rfl (basic_le k))).trans (area hk hm geom checks)

example (k : ℕ) : 5 < ((k : ℝ) / 14) ^ (3 / 8 : ℝ) ↔ 1024 ≤ k := crossover k

example {k : ℕ} (hk : 3 * 10 ^ 24 ≤ k)
    (geom : ∀ m : ℕ, 1 ≤ m → Reduction k m) (checks : Checks)
    (extra : ∀ m : ℕ, 1 ≤ m → Additional k m) :
    ⌊((k : ℝ) / 2) ^ (3 / 8 : ℝ)⌋₊ ≤ cStar (k + 1) :=
  Finite.Growth.deletions hk geom checks extra

end Growth

section Simple

open Finite.Simple

example (h : Inputs) {n : ℕ} (hn : 36 ≤ n) :
    bound n.sqrt (n - n.sqrt ^ 2) ≤ minimumSide n :=
  lower h hn

example {H : ℝ → ℝ} (h : Envelope H) {k m : ℕ} (hk : 6 ≤ k) (hm : 1 ≤ m) :
    (k ^ 2 + m + 3 < (k + 1) ^ 2 → hosono H k m < bound k m) ∧
    ((k + 1) ^ 2 ≤ k ^ 2 + m + 3 →
      hosono H k m = (k : ℝ) + 1 ∧ bound k m = (k : ℝ) + 1) :=
  comparison h hk hm

end Simple

example : ∃ c > (0 : ℝ), ∀ k : ℕ,
    c * (k : ℝ) ^ (3 / 5 : ℝ) ≤ minimumWaste ((k : ℝ) + 1 / 2) :=
  WastedSpace.halfInteger_three_fifths

example :
    (fun k : ℕ => minimumWaste ((k : ℝ) + 1 / 2)) =Θ[atTop]
      (fun k => (k : ℝ) ^ (3 / 5 : ℝ)) :=
  WastedSpace.halfInteger_three_fifths_theta

open WastedSpace WastedSpace.FourAngles Asymptotics in
example {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    (fun k : ℕ => minimumWaste (k + r)) ~[atTop]
        (fun k => coefficientAt r * (k : ℝ) ^ (3 / 5 : ℝ)) ∧
    (fun k : ℕ => orientationWaste 4 (k + r)) ~[atTop]
        (fun k => coefficientAt r * (k : ℝ) ^ (3 / 5 : ℝ)) :=
  WastedSpace.minimumWaste_fixed_fraction_asymptotic hr hu

open WastedSpace WastedSpace.FourAngles in
example {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    Tendsto (fun k : ℕ => minimumWaste (k + r) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (coefficientAt r)) ∧
    Tendsto (fun k : ℕ => orientationWaste 4 (k + r) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (coefficientAt r)) :=
  WastedSpace.fixed_fraction_waste_limits hr hu

example :
    Tendsto (fun k : ℕ => minimumWaste ((k : ℝ) + 1 / 2) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (10 / 3 * (6 * Real.sqrt 2) ^ (2 / 5 : ℝ))) :=
  WastedSpace.halfInteger_waste_limit

open WastedSpace WastedSpace.FourAngles in
example {k : ℕ} {r : ℝ} (hk : 32 * 512 ^ 20 ≤ k) (hr : 0 ≤ r) (hu : r ≤ 1) :
    orientationWaste 4 (k + r) / (k : ℝ) ^ (3 / 5 : ℝ) ≤
      2 * min (r * (k : ℝ) ^ (2 / 5 : ℝ)) (sideCoefficient * (1 - r) ^ (2 / 5 : ℝ)) +
        29130 * (k : ℝ) ^ (-(1 / 20) : ℝ) :=
  Transition.upper hk hr hu

open WastedSpace WastedSpace.FourAngles in
example {r : ℕ → ℝ} {c : ℝ} (hr : ∀ᶠ k in atTop, 0 ≤ r k)
    (scale : Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop (nhds c)) :
    limsup (fun k => minimumWaste (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop ≤
      limsup (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop ∧
    limsup (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop ≤
      2 * min c sideCoefficient :=
  WastedSpace.critical_waste_limsup hr scale

open WastedSpace WastedSpace.FourAngles in
example :
    ∃ a ∈ Set.Ioc (0 : ℝ) sideCoefficient, ∀ {r : ℕ → ℝ} {c : ℝ},
      (∀ᶠ k in atTop, 0 ≤ r k) →
      Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop (nhds c) → c < a →
      (∀ᶠ k in atTop, packingNumber (k + r k) (k + r k) = k ^ 2) ∧
      Tendsto (fun k => minimumWaste (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop (nhds (2 * c)) ∧
      Tendsto (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ))
        atTop (nhds (2 * c)) :=
  WastedSpace.critical_grid_interval

open WastedSpace WastedSpace.FourAngles in
example {r : ℕ → ℝ} {c : ℝ} (hr : ∀ᶠ k in atTop, 0 ≤ r k)
    (scale : Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop (nhds c))
    (choose : Transition.Selection r) :
    Tendsto (fun k => minimumWaste (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (2 * min c sideCoefficient)) ∧
    Tendsto (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (2 * min c sideCoefficient)) :=
  WastedSpace.critical_waste_of_selection hr scale choose

open WastedSpace in
example {r : ℕ → ℝ} {c : ℝ} (hr : ∀ᶠ k in atTop, 0 ≤ r k)
    (scale : Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop (nhds c)) :
    Transition.Selection r :=
  Transition.geometric_selection hr scale

open WastedSpace WastedSpace.FourAngles in
example {r : ℕ → ℝ} {c : ℝ} (hr : ∀ᶠ k in atTop, 0 ≤ r k)
    (scale : Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop (nhds c)) :
    Tendsto (fun k => minimumWaste (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (2 * min c sideCoefficient)) ∧
    Tendsto (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (2 * min c sideCoefficient)) :=
  WastedSpace.critical_waste_limit hr scale

open WastedSpace WastedSpace.FourAngles in
example {r : ℕ → ℝ} {c : ℝ} {n : ℕ → ℕ}
    (hr : ∀ᶠ k in atTop, 0 ≤ r k)
    (scale : Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop (nhds c))
    (hc : c < sideCoefficient) (P : ∀ k, Packing (Fin (n k)) (k + r k) (k + r k))
    (near : Tendsto (fun k => (P k).waste / (k : ℝ) ^ (3 / 5 : ℝ)) atTop (nhds (2 * c))) :
    Tendsto (fun k => AboveInt.nonSlitWaste (P k) (r k) / (k : ℝ) ^ (3 / 5 : ℝ))
      atTop (nhds 0) :=
  Transition.off_slit_limit hr scale hc P near

open WastedSpace WastedSpace.FourAngles in
example {b : ℝ} (hb : b < sideCoefficient) :
    ∀ᶠ k : ℕ in atTop, ∀ r : ℝ, 0 ≤ r → r ≤ b * (k : ℝ) ^ (-(2 / 5) : ℝ) →
      packingNumber (k + r) (k + r) = k ^ 2 ∧ minimumWaste (k + r) = 2 * k * r + r ^ 2 :=
  WastedSpace.critical_grid_uniform hb

open WastedSpace WastedSpace.FourAngles in
example {r : ℕ → ℝ} {c : ℝ} (hr : ∀ᶠ k in atTop, 0 ≤ r k)
    (scale : Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop (nhds c))
    (hc : c < sideCoefficient) :
    ∀ᶠ k in atTop, packingNumber (k + r k) (k + r k) = k ^ 2 ∧
      minimumWaste (k + r k) = 2 * k * r k + r k ^ 2 :=
  WastedSpace.critical_grid_exact hr scale hc

open WastedSpace in
example :
    Tendsto (fun k : ℕ => (k : ℝ) ^ (2 / 5 : ℝ) * (minimumSide (k ^ 2 + 1) - k))
      atTop (nhds ((10 / 3 : ℝ) * (3 : ℝ) ^ (2 / 5 : ℝ))) :=
  WastedSpace.first_extra_limit

open WastedSpace WastedSpace.FourAngles Asymptotics in
example :
    (fun k : ℕ => minimumSide (k ^ 2 + 1) - k) ~[atTop]
      (fun k => sideCoefficient * (k : ℝ) ^ (-(2 / 5) : ℝ)) :=
  WastedSpace.first_extra_asymptotic

open WastedSpace WastedSpace.FourAngles in
example {r : ℕ → ℝ} (hr : ∀ᶠ k in atTop, 0 ≤ r k)
    (small : Tendsto r atTop (nhds 0))
    (large : Tendsto (fun k => r k * (k : ℝ) ^ (2 / 5 : ℝ)) atTop atTop) :
    Tendsto (fun k => minimumWaste (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (2 * sideCoefficient)) ∧
    Tendsto (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop
      (nhds (2 * sideCoefficient)) :=
  WastedSpace.above_critical_waste_limit hr small large

open WastedSpace WastedSpace.FourAngles in
example {m : ℕ → ℕ} (pos : ∀ᶠ k in atTop, 1 ≤ m k)
    (sub : Tendsto (fun k => (m k : ℝ) / k) atTop (nhds 0)) :
    Tendsto (fun k : ℕ => (k : ℝ) ^ (2 / 5 : ℝ) *
      (minimumSide (k ^ 2 + m k) - Real.sqrt ↑(k ^ 2 + m k))) atTop (nhds sideCoefficient) ∧
    Tendsto (fun k : ℕ => (k : ℝ) ^ (2 / 5 : ℝ) *
      (CompressionAngles.side 4 (k ^ 2 + m k) - Real.sqrt ↑(k ^ 2 + m k)))
        atTop (nhds sideCoefficient) :=
  WastedSpace.sublinear_extra_limit pos sub

open WastedSpace WastedSpace.FourAngles in
example {m : ℕ → ℕ} {b : ℝ} (pos : ∀ᶠ k in atTop, 1 ≤ m k)
    (scale : Tendsto (fun k => (m k : ℝ) / (k : ℝ) ^ (3 / 5 : ℝ)) atTop (nhds b)) :
    Tendsto (fun k : ℕ => (k : ℝ) ^ (2 / 5 : ℝ) * (minimumSide (k ^ 2 + m k) - k))
      atTop (nhds (sideCoefficient + b / 2)) ∧
    Tendsto (fun k : ℕ => (k : ℝ) ^ (2 / 5 : ℝ) * (CompressionAngles.side 4 (k ^ 2 + m k) - k))
      atTop (nhds (sideCoefficient + b / 2)) :=
  WastedSpace.critical_count_limit pos scale

open WastedSpace WastedSpace.FourAngles Set in
example {ε : ℝ} (he : 0 < ε) :
    ∀ᶠ k : ℕ in atTop, ∀ r ∈ Icc (0 : ℝ) 1,
      let w := 2 * min (r * (k : ℝ) ^ (2 / 5 : ℝ)) (sideCoefficient * (1 - r) ^ (2 / 5 : ℝ))
      |minimumWaste (k + r) / (k : ℝ) ^ (3 / 5 : ℝ) - w| ≤ ε ∧
      |orientationWaste 4 (k + r) / (k : ℝ) ^ (3 / 5 : ℝ) - w| ≤ ε :=
  WastedSpace.uniform_row_waste he

open WastedSpace WastedSpace.FourAngles Set in
example {r : ℕ → ℝ} {c : ℝ} (pc : 0 < c)
    (hr : ∀ᶠ k in atTop, r k ∈ Icc (0 : ℝ) 1) (lim : Tendsto r atTop (nhds c)) :
    Tendsto (fun k => minimumWaste (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ))
      atTop (nhds (coefficientAt c)) ∧
    Tendsto (fun k => orientationWaste 4 (k + r k) / (k : ℝ) ^ (3 / 5 : ℝ))
      atTop (nhds (coefficientAt c)) :=
  WastedSpace.moving_fraction_waste_limits pc hr lim

open WastedSpace WastedSpace.FourAngles Set in
example :
    Tendsto (fun n : ℕ => (n : ℝ) ^ (1 / 5 : ℝ) * (minimumSide n - Real.sqrt n) -
      sideCoefficient * gridGap n ^ (2 / 5 : ℝ)) atTop (nhds 0) ∧
    Tendsto (fun n : ℕ => (n : ℝ) ^ (1 / 5 : ℝ) *
      (CompressionAngles.side 4 n - Real.sqrt n) - sideCoefficient * gridGap n ^ (2 / 5 : ℝ))
        atTop (nhds 0) :=
  WastedSpace.uniform_side_limits

open WastedSpace WastedSpace.FourAngles Set in
example {ε : ℝ} (he : 0 < ε) :
    ∀ᶠ k : ℕ in atTop, ∀ n ∈ Ioo (k ^ 2) ((k + 1) ^ 2),
      (k : ℝ) ^ (2 / 5 : ℝ) * (minimumSide (n + 1) - minimumSide n) < ε :=
  WastedSpace.later_jumps_small he

open WastedSpace WastedSpace.FourAngles Set in
example :
    ∀ᶠ k : ℕ in atTop, ∀ n ∈ Ioo (k ^ 2) ((k + 1) ^ 2),
      minimumSide (n + 1) - minimumSide n < minimumSide (k ^ 2 + 1) - minimumSide (k ^ 2) :=
  WastedSpace.first_jump_largest

open WastedSpace WastedSpace.FourAngles Set in
example {α : ℝ} (pa : 0 < α) (ha : α < 2) :
    Tendsto (fun k : ℕ => (k : ℝ) ^ (2 / 5 : ℝ) *
      (minimumSide (k ^ 2 + ⌊α * k⌋₊) - (k + α / 2))) atTop
      (nhds (sideCoefficient * (1 - α / 2) ^ (2 / 5 : ℝ))) :=
  WastedSpace.linear_addition_limit pa ha

open WastedSpace WastedSpace.FourAngles Set in
example {α Δ : ℝ} (pa : 0 < α) (ha : α < 2) (pd : 0 < Δ) :
    IsLeast {K | GridCutoffs.belowFrom minimumSide α Δ K} (Row.startingGrid α Δ) :=
  WastedSpace.starting_grid_least pa ha pd

open WastedSpace WastedSpace.FourAngles Set in
example {α : ℝ} (pa : 0 < α) (ha : α < 2) :
    Tendsto (fun Δ : ℝ => (Row.startingGrid α Δ : ℝ) * Δ ^ (5 / 2 : ℝ))
      (nhdsWithin 0 (Ioi 0)) (nhds (sideCoefficient ^ (5 / 2 : ℝ) * (1 - α / 2))) :=
  WastedSpace.starting_grid_limit pa ha

open WastedSpace WastedSpace.FourAngles Set in
example :
    {b : ℝ | ∃ x : ℕ → ℝ, Tendsto x atTop atTop ∧
      Tendsto (fun k => minimumWaste (x k) / x k ^ (3 / 5 : ℝ)) atTop (nhds b)} =
        Icc (0 : ℝ) (2 * sideCoefficient) ∧
    limsup (fun L : ℝ => minimumWaste L / L ^ (3 / 5 : ℝ)) atTop = 2 * sideCoefficient :=
  WastedSpace.waste_envelope

open WastedSpace WastedSpace.FourAngles Set in
example :
    {b : ℝ | ∃ x : ℕ → ℝ, Tendsto x atTop atTop ∧
      Tendsto (fun k => orientationWaste 4 (x k) / x k ^ (3 / 5 : ℝ)) atTop (nhds b)} =
        Icc (0 : ℝ) (2 * sideCoefficient) ∧
    limsup (fun L : ℝ => orientationWaste 4 L / L ^ (3 / 5 : ℝ)) atTop = 2 * sideCoefficient :=
  WastedSpace.four_orientation_waste_envelope

open WastedSpace WastedSpace.Transition Set MeasureTheory in
example :
    ∃ D C : ℝ, 0 < D ∧ 0 < C ∧
    ∀ {k n : ℕ} {r d t μ R : ℝ} {a b : ℝ → ℝ}, 0 ≤ r → r ≤ 1 / 2 →
      0 ≤ d → 0 < t → 2 * t ≤ μ → 0 ≤ R → Mask d a → Mask d b →
      ∀ P : Packing (Fin n) (k + r) (k + r),
      r * ((∫ u in Icc 0 (k + r), a u) + ∫ u in Icc 0 (k + r), b u) ≤
        volume.real (reserve P t μ R a b) + Transition.error P D C d t μ R a b :=
  Transition.reserve_bound

open WastedSpace WastedSpace.Transition Set MeasureTheory in
example {M ε : ℝ} (hm : 1 ≤ M) (pe : 0 < ε) :
    ∀ᶠ k : ℕ in atTop, ∀ {n : ℕ} {r : ℝ}, 0 ≤ r → r ≤ 1 / 4 →
    k * r ≤ M * (k : ℝ) ^ (3 / 5 : ℝ) →
    ∀ P : Packing (Fin n) (k + r) (k + r), P.waste ≤ 3 * M * (k : ℝ) ^ (3 / 5 : ℝ) →
    let μ := 1 / (k : ℝ) ^ (29 / 120 : ℝ)
    let R := 100 * (k : ℝ) ^ (3 / 40 : ℝ)
    let S := slitReserve P
    MeasurableSet S ∧
      (∀ z ∈ S, z ∈ P.uncovered ∩ AboveInt.slitSet r ∧ clear P μ R z) ∧
      AboveInt.nonSlitWaste P r ≤ P.waste - volume.real S ∧
      r * k * (2 - (fraction P .horizontal + fraction P .vertical)) ≤
        volume.real S + ε * (k : ℝ) ^ (3 / 5 : ℝ) :=
  Transition.cleared_slits hm pe

open WastedSpace WastedSpace.Transition Set MeasureTheory in
example {M ε : ℝ} (hm : 1 ≤ M) (pe : 0 < ε) :
    ∀ᶠ k : ℕ in atTop, ∀ {n : ℕ} {r : ℝ}, 0 ≤ r → r ≤ 1 / 4 →
    k * r ≤ M * (k : ℝ) ^ (3 / 5 : ℝ) →
    ∀ P : Packing (Fin n) (k + r) (k + r),
    (n : ℝ) - (k : ℝ) ^ 2 ≤
      r * k * (fraction P .horizontal + fraction P .vertical) + r ^ 2 +
        ε * (k : ℝ) ^ (3 / 5 : ℝ) :=
  Transition.excess_bound hm pe

open WastedSpace WastedSpace.SharpWaste WastedSpace.Transition Set MeasureTheory in
example {M q σ : ℝ} (pm : 0 < M) (pq : 0 < q) (ps : 0 < σ) :
    ∀ᶠ x : ℝ in atTop, ∀ {n k : ℕ} {r δ : ℝ}, 0 ≤ r → r ≤ 1 / 4 →
      x ^ 30 = (k : ℝ) + r →
      ∀ P : Packing (Fin n) (x ^ 30) (x ^ 30), P.waste ≤ M * x ^ 18 →
      1 / x ^ 2 ≤ δ → δ ≤ Real.pi / 8 → ∀ d : TransportDirection,
      ∃ X : Set ℝ, volume X ≤ ENNReal.ofReal (q * x ^ 30) ∧
      ∀ y ∈ Icc 0 (x ^ 30), 1 ≤ lineEnergy d (actualTilt P) y → y ∉ X →
        ENNReal.ofReal (2 * (1 - r) - σ) ≤
          lineEnergy d (signedField P.pinwheelCompletion δ) y :=
  Transition.wrapped_sections pm pq ps

open WastedSpace WastedSpace.SharpWaste WastedSpace.Transition Set MeasureTheory in
example :
    ∃ C η : ℝ, 0 < C ∧ 0 < η ∧ ∀ {k n : ℕ} {r t : ℝ},
    0 ≤ r → r ≤ 1 / 4 → 0 < t → t ≤ η →
    ∀ (P : Packing (Fin n) (k + r) (k + r)) (d : TransportDirection),
    ∃ X : Set ℝ, MeasurableSet X ∧
      volume X ≤ ENNReal.ofReal (C * (P.waste / t + t * P.waste ^ 2)) ∧
      ∀ x ∈ Icc 0 (k + r), 1 ≤ lineEnergy d (actualTilt P) x → x ∉ X →
        ∀ w > (0 : ℝ), ∀ y, |y - x| ≤ w → mask (profile P d t 0) w y = 0 :=
  Transition.full_lines

example :
    ∃ C > (0 : ℝ), ∀ {L : ℝ} {n : ℕ}, 0 < L → ∀ P : Packing (Fin n) L L,
      let p := L * integerDistance L
      p ^ 3 ≤ C * P.waste ^ 2 * (p + P.tiltedCount) :=
  WastedSpace.tiltedCount_tradeoff

example :
    ∃ C > (0 : ℝ), ∀ {a b : ℝ} {n : ℕ}, 0 < a → 0 < b → ∀ P : Packing (Fin n) a b,
      ∀ {R s : ℝ}, 1 ≤ R → P.waste ≤ R → 0 < s → 1 ≤ R * s ^ 3 →
        P.tiltTail (s ^ 2) * s ^ 3 ≤ C * R ^ 2 :=
  WastedSpace.tiltTail_bound

example (t w₀ W M p s : ℝ) (ht : 0 < t) :
    let r := ⌈(2 + w₀ - W) / t - M - 4 * p - 2 * s⌉
    let H := M + (r : ℝ) + 4 * p
    W - 2 + t * (H + 2 * s) ∈ Set.Ico w₀ (w₀ + t) :=
  WastedSpace.Staircase.width_reset t w₀ W M p s ht

example (t p : ℝ) (ht : 0 < t) (ht' : t ≤ 1 / 4)
    (hp : 0 ≤ p) (hp' : p ≤ 1) (k : ℕ) (hk : 1 ≤ k) (j : ℤ) :
    let c := 1 - t
    let stepInv := 1 / c - p * t
    let η := t * c / stepInv
    let pitch := 1 / c + 10 * t ^ 2
    let z := k * stepInv + (j : ℝ)
    1 ≤ z + k * pitch * p ∨ 1 ≤ k * pitch * c - η * z :=
  WastedSpace.Staircase.row_separation t p ht ht' hp hp' k hk j

section ThreeAngles

open WastedSpace WastedSpace.ThreeAngles WastedSpace.Staircase Set

example {F : Layout} {W H : ℝ} (w : W ∈ Icc (target F 0) (target F 0 + 1)) (height : 0 ≤ H) :
    Fits (angles F : Set ℝ) (F.neg.trapezoid W H)
      (F.neg.area W H - ((8 / 3 + 3800 * FourAngles.eta F.pos) * F.pos.p * H + 50 * F.pos.m)) :=
  wall w height

example (k : ℕ) {r L : ℝ} (hr : 0 ≤ r) (hu : r < 1) (side : L = k + r)
    (large : 32 * (max 512 (8 / (1 - r))) ^ 20 ≤ L) :
    orientationWaste 3 L ≤
      10 / 3 * (16 * Real.sqrt (4 / 3) * (1 - r)) ^ (2 / 5 : ℝ) * L ^ (3 / 5 : ℝ) +
      125000 * (L / (16 * Real.sqrt (4 / 3) * (1 - r))) ^ (11 / 20 : ℝ) :=
  explicit_upper k hr hu side large

example {d : ℝ} (hd : 0 < d) :
    ∃ C > (0 : ℝ), ∃ K : ℕ, ∀ k ≥ K, ∀ r : ℝ, 0 ≤ r → r ≤ 1 - d →
      let L := (k : ℝ) + r
      orientationWaste 3 L ≤ coefficientAt r * L ^ (3 / 5 : ℝ) + C * L ^ (11 / 20 : ℝ) :=
  uniform_upper hd

example {r : ℝ} (hr : 0 ≤ r) (hu : r < 1) :
    ∃ C > (0 : ℝ), ∃ K : ℕ, ∀ k ≥ K,
      let L := (k : ℝ) + r
      minimumWaste L ≤ orientationWaste 3 L ∧
      orientationWaste 3 L ≤
        10 / 3 * (16 * Real.sqrt (4 / 3) * (1 - r)) ^ (2 / 5 : ℝ) * L ^ (3 / 5 : ℝ) +
        C * L ^ (11 / 20 : ℝ) :=
  three_orientation_profile_upper hr hu

example {r : ℝ} (hu : r < 1) :
    coefficientAt r = (32 / 27 : ℝ) ^ (1 / 5 : ℝ) * FourAngles.coefficientAt r :=
  coefficient_eq hu

example :
    8.11152455857607 < coefficientAt (1 / 2) ∧ coefficientAt (1 / 2) < 8.11152455857608 :=
  half_coefficient

example {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    limsup (fun k : ℕ => orientationWaste 3 (k + r) / ((k : ℝ) + r) ^ (3 / 5 : ℝ)) atTop ≤
      (32 / 27 : ℝ) ^ (1 / 5 : ℝ) * FourAngles.coefficientAt r :=
  ThreeAngles.limsup_le hr hu

example {r c : ℝ} (hr : 0 < r) (hu : r < 1) (hc : (32 / 27 : ℝ) ^ (1 / 5 : ℝ) < c) :
    ∀ᶠ k : ℕ in atTop, orientationWaste 3 (k + r) < c * minimumWaste (k + r) :=
  three_orientation_comparison hr hu hc

example {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    ∀ᶠ k : ℕ in atTop, orientationWaste 3 (k + r) < 1.0346 * minimumWaste (k + r) :=
  three_orientation_excess_bound hr hu

end ThreeAngles

section FourAngles

open WastedSpace WastedSpace.Staircase WastedSpace.FourAngles Set

example (m : ℕ) (large : 100000000 ≤ m) :
    ∃ f : Frame, f.m = m ∧ f.t = 1 / m ∧ f.t * f.m = 1 ∧
      f.t ^ (3 / 4 : ℝ) + 2 * f.t ∈ Icc (100 * f.t) (1 / 100) :=
  reciprocal_frame m large

example {f : Frame} (left : Bool) {W δ u : ℝ} (tm : f.t * f.m = 1)
    (margin : δ ∈ Icc (100 * f.t) (1 / 100)) (lo : 0 ≤ u) (hi : u ≤ 1 / 4)
    (w : W ∈ window f δ (u + side left)) :
    ∃ l : Layer f, l.left = left ∧ l.u = u ∧ l.Scheduled W δ ∧
      Fits (angles f : Set ℝ) (l.region W l.outgoing (l.level δ)) (f.m * (l.b : ℝ)) := by
  obtain ⟨l,hk,hu,h⟩ := schedule left tm margin lo hi w
  exact ⟨l,hk,hu,h,h.fits⟩

example {f : Frame} {W δ z : ℝ} (tm : f.t * f.m = 1)
    (margin : δ ∈ Icc (100 * f.t) (1 / 100)) (lo : 0 ≤ z) (hi : z ≤ 1 / 5)
    (w : W ∈ window f δ z) :
    let next := (1 - f.p ^ 2) * z + 4 * f.p + 2 * f.p ^ 2
    let cost := fun u : ℝ => f.m * f.p * (2 + u / 2) + 16 * f.m * δ
    ∃ d ∈ Icc (3 / 2 * (f.m : ℝ)) (4 * f.m),
      W - 2 + f.t * d ∈ window f δ next ∧
      ∀ H loss : ℝ, 5 * f.m ≤ H →
        Fills f (W - 2 + f.t * d) (H - d) next loss →
        Fills f W H z (cost z + cost (z + (2 - z) * f.p) + loss) :=
  ordinary_pair tm margin lo hi w

example (f : Frame) :
    let J := firstReset f
    let η := f.p ^ (1 / 4 : ℝ)
    (∀ i < J, drift f i < η) ∧
    |(J : ℝ) - η / (4 * f.p)| < 1 ∧
    drift f J ∈ Ico η (η + 4 * f.p + 2 * f.p ^ 2) :=
  ⟨fun _ => before_reset f, firstReset_error f, overshoot f⟩

example {f : Frame} {W : ℝ} {n : ℕ} (tm : f.t * f.m = 1) (small : f.t ≤ 1 / 100000000)
    (w : W ∈ window f (slack f.t) 0) (hn : n ≤ firstReset f) :
    ∃ d, Run f W (5 * (n : ℝ) * f.m) (slack f.t) n d ∧
      |d - 2 * n * f.m - f.m * f.p * drift f n| ≤ 4 ∧
      runCharge f (slack f.t) n ≤ (2 + 6 * eta f) * f.p * d := by
  obtain ⟨d,r⟩ := ordinary_prefix tm small w hn
  exact ⟨d,r,r.height_error tm w,r.loss_rate tm small w hn⟩

example {f : Frame} {W : ℝ} (tm : f.t * f.m = 1) (small : f.t ≤ 1 / 100000000)
    (w : W ∈ window f (slack f.t) 0) :
    let J := firstReset f
    let v := drift f J
    ∃ d ∈ Icc (2 * (J : ℝ) * f.m - 4) (2 * (J : ℝ) * f.m + 10 * J + 4),
      W - 2 * J + f.t * d ∈ window f (slack f.t) v ∧
      ∀ h loss : ℝ, 5 * J * f.m ≤ h →
        Fills f (W - 2 * J + f.t * d) (h - d) v loss →
        Fills f W h 0 ((2 + 6 * eta f) * f.p * d + loss) :=
  ordinary_run tm small w

example {f : Frame} {W H : ℝ} (tm : f.t * f.m = 1) (small : f.t ≤ 1 / 100000000)
    (w : W ∈ window f (slack f.t) 0) (hp : 0 ≤ H) :
    ∃ n ≤ firstReset f, ∃ d, Run f W H (slack f.t) n d ∧
      (n = firstReset f ∨ H - d < 5 * f.m) ∧
      runCharge f (slack f.t) n ≤ (2 + 6 * eta f) * f.p * d :=
  ordinary_until_reset tm small w hp

example {f : Frame} {W H : ℝ} (tm : f.t * f.m = 1) (large : 2 ^ 49 ≤ f.m)
    (w : W ∈ window f (slack f.t) 0) (hp : 0 ≤ H)
    (short : H ≤ 20 * (firstReset f : ℝ) * f.m) :
    ∃ n ≤ 10 * firstReset f, ∃ d, Run f W H (slack f.t) n d ∧
      H - d ∈ Ico 0 (5 * (f.m : ℝ)) ∧ drift f n ≤ 12 * eta f ∧
      runCharge f (slack f.t) n ≤ 16 * eta f * f.m :=
  last_run tm (eta_of_large_size tm large) w hp short

example (f : Frame) {B n : ℕ} {L h w₀ cost : ℝ}
    (split : L = B + h) (hw : 0 ≤ w₀) (wide : f.t * h + 2 * w₀ ≤ B)
    (lo : n + f.t ≤ h * f.D) (hi : h * f.D ≤ n + f.t + (f.D - 1))
    (walls : ∀ u ∈ Icc 0 h, ∀ w ∈ Icc w₀ (w₀ + 1),
      Fits (angles f : Set ℝ) (f.trapezoid w u) (f.area w u - cost)) :
    orientationWaste 4 L ≤ 2 * L * f.t + 4 * cost + 2 * L * f.t ^ 2 :=
  rounded_square f split hw wide lo hi walls

example {f : Frame} {H W : ℝ} (h : Scale f)
    (w : W ∈ window f (slack f.t) (drift f (firstReset f)))
    (height : 10 * (firstReset f : ℝ) * f.m ≤ H) :
    ∃ d ∈ Icc 0 H, ∃ B ∈ band f (startWidth f), ∀ cost,
      Fills f B (H - d) 0 cost →
      Fills f W H (drift f (firstReset f)) (180 * f.m * eta f ^ 2 + cost) :=
  reset_run h w height

example {f : Frame} {H W : ℝ} (h : Scale f) (w : W ∈ Icc (startWidth f) (startWidth f + 1))
    (height : 0 ≤ H) :
    Fits (angles f : Set ℝ) (f.trapezoid W H)
      (f.area W H - ((2 + 906 * eta f) * f.p * H + 50 * f.m)) :=
  wall h w height

example (k : ℕ) {r L : ℝ} (hr : 0 ≤ r) (hu : r < 1) (side : L = k + r)
    (large : 24 * (max 512 (4 / (1 - r))) ^ 20 ≤ L) :
    orientationWaste 4 L ≤
      10 / 3 * (12 * Real.sqrt 2 * (1 - r)) ^ (2 / 5 : ℝ) * L ^ (3 / 5 : ℝ) +
      30000 * (L / (12 * Real.sqrt 2 * (1 - r))) ^ (11 / 20 : ℝ) :=
  explicit_upper k hr hu side large

example {d : ℝ} (hd : 0 < d) :
    ∃ C > (0 : ℝ), ∃ K : ℕ, ∀ k ≥ K, ∀ r : ℝ, 0 ≤ r → r ≤ 1 - d →
      let L := (k : ℝ) + r
      orientationWaste 4 L ≤ coefficientAt r * L ^ (3 / 5 : ℝ) + C * L ^ (11 / 20 : ℝ) :=
  uniform_upper hd

example {r : ℝ} (hr : 0 ≤ r) (hu : r < 1) :
    ∃ C > (0 : ℝ), ∃ K : ℕ, ∀ k ≥ K,
      let L := (k : ℝ) + r
      minimumWaste L ≤ orientationWaste 4 L ∧
      orientationWaste 4 L ≤
        10 / 3 * (12 * Real.sqrt 2 * (1 - r)) ^ (2 / 5 : ℝ) * L ^ (3 / 5 : ℝ) +
        C * L ^ (11 / 20 : ℝ) :=
  four_orientation_upper hr hu

example (k : ℕ) {r L : ℝ} (hr : 0 ≤ r) (hu : r ≤ 1)
    (split : L = (k : ℝ) + r) (big : 32 * 512 ^ 20 ≤ L) :
    orientationWaste 4 L ≤
      10 / 3 * (12 * Real.sqrt 2 * (1 - r)) ^ (2 / 5 : ℝ) * L ^ (3 / 5 : ℝ) +
      29000 * (1 - r) ^ (9 / 20 : ℝ) * L ^ (11 / 20 : ℝ) + 130 * Real.sqrt L :=
  envelope k hr hu split big

open Real in
example {n : ℕ} (large : 2 ^ 370 ≤ n) :
    let ρ := (⌈√n⌉₊ : ℝ) - √n
    CompressionAngles.side 4 n ≤ √n +
      10 / 3 * (3 : ℝ) ^ (2 / 5 : ℝ) * ρ ^ (2 / 5 : ℝ) / (n : ℝ) ^ (1 / 5 : ℝ) +
      14500 * ρ ^ (9 / 20 : ℝ) / (n : ℝ) ^ (9 / 40 : ℝ) +
      65 / (n : ℝ) ^ (1 / 4 : ℝ) :=
  FourAngles.inverse large

open Real in
example {n : ℕ} (hn : 0 < n) :
    let ρ := (⌈√n⌉₊ : ℝ) - √n
    minimumSide n ≤ CompressionAngles.side 4 n ∧
      CompressionAngles.side 4 n ≤ √n +
        10 / 3 * (3 : ℝ) ^ (2 / 5 : ℝ) * ρ ^ (2 / 5 : ℝ) / (n : ℝ) ^ (1 / 5 : ℝ) +
        610000 / (n : ℝ) ^ (9 / 40 : ℝ) :=
  four_orientation_side hn

example : limsup (fun k : ℕ =>
    (k : ℝ) ^ (2 / 5 : ℝ) * (minimumSide (k ^ 2 + 1) - k)) atTop ≤
    10 / 3 * (3 : ℝ) ^ (2 / 5 : ℝ) :=
  first_extra_limsup

end FourAngles

section BelowInteger

open WastedSpace WastedSpace.SharpWaste WastedSpace.Staircase MeasureTheory Set
open scoped ENNReal

example {ι : Type*} [Fintype ι] {a g Y : ℝ} (large : 2 ^ 34 ≤ a) (height : 0 ≤ Y)
    (b t : ι → ℝ)
    (lo : 1 ≤ a ^ 2 * (g - ∑ i, |b i|)) (hi : a ^ 2 * (g + ∑ i, |b i|) ≤ 2)
    (w : ℝ → ℝ) (wide : 2 * a ^ 2 ≤ w 0)
    (eq : ∀ y, w y = w 0 + g * y + ∑ i, b i * max (y - t i) 0) :
    Fits univ {z : Point | 0 < z.1 ∧ z.1 < w z.2 ∧ 0 < z.2 ∧ z.2 < Y}
      ((∫ y in (0 : ℝ)..Y, w y) -
        (114 * a ^ 2 + 228 * Y / a + a ^ 6 * ∑ i, |b i| + w Y)) :=
  WastedSpace.BelowInteger.bent_wall large height b t lo hi w wide eq

example :
    ∃ C η : ℝ, 0 < C ∧ 0 < η ∧ ∀ {k n : ℕ} {r τ δ ε : ℝ},
      0 < τ → τ ≤ η → 0 < δ → δ ≤ Real.pi / 8 → τ ≤ δ ^ 2 →
      0 < ε → ε ≤ r → ε ≤ 1 - r →
      ∀ (P : Packing (Fin n) (k + r) (k + r)) (d : TransportDirection),
      volume {x ∈ Icc 0 (k + r) | lineEnergy d (signedField P.pinwheelCompletion δ) x ≤
          ENNReal.ofReal ((2 - τ ^ 2) * (1 - r - ε))} ≤
        ENNReal.ofReal (C * (P.waste + ε * (P.waste / τ) + τ * P.waste ^ 2) / ε) :=
  WastedSpace.BelowInteger.signed_line_bound

example {M σ : ℝ} (pm : 0 < M) (ps : 0 < σ) :
    ∃ C > (0 : ℝ), ∀ᶠ x : ℝ in atTop, ∀ {n k : ℕ} {r δ : ℝ},
      1 / 2 ≤ r → r < 1 →
      let q := 2 * (1 - r)
      1 ≤ q * x ^ 9 → ∀ P : Packing (Fin n) (k + r) (k + r),
      P.waste ≤ M * q * x ^ 18 → 1 / x ^ 2 ≤ δ → δ ≤ Real.pi / 8 →
      ∀ d : TransportDirection,
      volume {y ∈ Icc 0 (k + r) | lineEnergy d (signedField P.pinwheelCompletion δ) y ≤
        ENNReal.ofReal ((1 - σ) * q)} ≤ ENNReal.ofReal (C * q * x ^ 27) :=
  WastedSpace.BelowInteger.energy_sections pm ps

example {M : ℝ} (hm : 1 ≤ M) :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {x q : ℝ}, 1 ≤ x → 0 < q → 1 ≤ q * x ^ 9 →
      ∀ P : Packing (Fin n) (q * x ^ 30) (q * x ^ 30), P.waste ≤ M * q * x ^ 18 →
      ∀ {δ : ℝ}, 0 < δ → δ ≤ Real.pi / 8 →
      let g := fun z => ‖capField P.pinwheelCompletion δ z‖
      let f := capVelocity P.pinwheelCompletion δ
      (∫ z, g z + |f z|) ≤ C * (q ^ 2 * x ^ 44) ∧
      ∀ {l : ℝ}, 0 < l → l ≤ 1 →
        (∫ z, min (g z) (l ^ 2 / x ^ 12) ^ 2) ≤ C * (l * q ^ 2 * x ^ 30 + q ^ 2 * x ^ 24) :=
  WastedSpace.BelowInteger.tilt_moments hm

open WastedSpace.BelowInteger WastedSpace.BelowInteger.Block in
example {s g z χ : ℝ} {B M : ℕ} {X : ℝ → ℝ} {A : Set ℝ}
    (hz : 0 < z) (hg : 0 < g) (hd : 0 < d z g)
    (cut : Rising X s g B) (roof : required z g M B ≤ χ + z * s)
    (P : ℕ) (zero : 0 ∈ A) (tilt : -Real.arctan g ∈ A) :
    Fits A (region χ z X (clipped X z g B P)) (P * (M : ℝ)) :=
  pack_clipped hz hg hd cut roof P zero tilt

open WastedSpace.BelowInteger WastedSpace.BelowInteger.Block in
example {L Δ z S H u R g₀ U A K C D E : ℝ}
    (k : ℕ) (pΔ : 0 < Δ) (hz : 0 < z) (small : z ≤ 1)
    (ph : 0 ≤ H) (side : L = k - Δ) (room : targetWidth Δ z ≤ L)
    (eq : S = bandWidth L Δ z) (space : 2 * H + S * z ≤ L - S)
    (hg : 0 < g₀) (large : 2 ^ 34 ≤ u) (wide : 2 * u ^ 2 ≤ R) (base : 3 * R ≤ S)
    (pa : 0 < A) (pk : 0 ≤ K) (pc : 0 ≤ C)
    (test : ∀ χ ∈ Icc H (H + 1),
      let m := initial χ z R g₀
      let j := increment m g₀
      2 ≤ m * q g₀ ∧ m + (S / A + 1) * j ≤ U ∧
        (S / A + 1) * C + leftCost u χ z R g₀ + D ≤ E ∧
        ∀ g ∈ Icc g₀ (g₀ + S / A * K),
          Rates z g j U A K C ∧ marginTest u χ z S R g₀ g U D) :
    minimumWaste L ≤ 2 * L * (z + z ^ 2 / 2) + 4 * E :=
  upper_of_tests k pΔ hz small ph side room eq space hg large wide base pa pk pc test

example {r : ℕ → ℝ} (hr : ∀ᶠ k in atTop, r k ∈ Ico (0 : ℝ) 1)
    (apart : Tendsto (fun k => (1 - r k) * (k : ℝ) ^ (3 / 7 : ℝ)) atTop atTop)
    {ε : ℝ} (pe : 0 < ε) :
    ∀ᶠ k in atTop, minimumWaste (k + r k) ≤ min (2 * k * r k + r k ^ 2)
      ((1 + ε) * FourAngles.coefficientAt (r k) * (k : ℝ) ^ (3 / 5 : ℝ)) :=
  WastedSpace.BelowInteger.relative_upper hr apart pe

open WastedSpace.SharpWaste.Spans in
example {M A η ρ : ℝ} (hm : 1 ≤ M) (pa : 0 < A)
    (ph : 0 < η) (sh : η ≤ 1) (pr : 0 < ρ) :
    ∃ B : ℝ, 1 ≤ B ∧ ∀ᶠ x : ℝ in atTop, ∀ {q : ℝ}, 0 < q → q ≤ 1 → B ≤ q * x ^ 9 →
    ∀ {n : ℕ} (P : Packing (Fin n) (q * x ^ 30) (q * x ^ 30)), P.waste ≤ M * q * x ^ 18 →
      ∀ {δ h : ℝ}, 1 / x ^ 2 ≤ δ → δ ≤ slopeCutoffAngle → |h| ≤ x ^ 12 →
      ∀ d : TransportDirection,
      ∃ U : Set ℝ, volume U ≤ ENNReal.ofReal (ρ * (q * x ^ 30)) ∧
      ∀ y ∈ Icc 0 (q * x ^ 30), y ∉ U →
        ∃ V : Set ℝ, MeasurableSet V ∧ volume V ≤ ENNReal.ofReal (q * x ^ 23 / 2) ∧
        ∀ t ∈ Icc 0 (q * x ^ 30), t ∉ V → magnitude P.pinwheelCompletion δ d (y,t) ∈
          Icc (η / x ^ 12) (A / x ^ 12) → ∀ s ∈ ({h, -h} : Set ℝ),
          crossError P.pinwheelCompletion δ d y t s ≤ 1 / x ^ 2 :=
  WastedSpace.BelowInteger.phase_sections hm pa ph sh pr

open WastedSpace.SharpWaste.Spans WastedSpace.SharpWaste.Charging
  WastedSpace.SharpWaste.Spans.Joint in
example {M ε σ C V : ℝ}
    (hm : 1 ≤ M) (pe : 0 < ε) (ps : 0 < σ) (pc : 0 < C) (pv : 0 < V) :
    ∃ T η B b₀ : ℝ, 0 < b₀ ∧ 2 ≤ B ∧ 0 < T ∧ 0 < η ∧ η ≤ 1 ∧
    ∀ {m α m' α' : ℝ}, 0 < m → 0 < α → 0 < m' → 0 < α' →
    ∀ {ξ γ Z K D : ℝ}, 0 ≤ ξ → 2 * ξ * (diskArea 200).toReal * M ≤ ε / 8 →
      γ ≤ 1 / 10 → 0 ≤ Z → 0 < K → 0 < D → ∀ᶠ x : ℝ in atTop,
    ∀ {q a : ℝ} {l : ℕ}, 0 < q → q ≤ 1 → B ≤ q * x ^ 9 →
      q = 2 * (1 - a) → q * x ^ 30 = l + a →
    ∀ {n : ℕ} {δ : ℝ} {P : Packing (Fin n) (q * x ^ 30) (q * x ^ 30)},
      1 / x ^ 2 ≤ δ → δ ≤ slopeCutoffAngle → P.waste ≤ M * q * x ^ 18 →
    ∀ {s r N k J A ρ h G H : ℝ}
      {f : Matched P x s r δ m α N k K J A ρ ξ D h γ (Z * q)}
      {R : Index f → Work} {ν : Index f → Measure ℝ}, s ≤ -10 → q * x ^ 30 + 10 ≤ r →
      (∀ i, Adjusted (windows f i) (R i)) → Approximations f R C G V H →
      (∃ l m, ∀ i, ∃ B H, (windows f i).Ready (R i) ρ l m B H) →
      six (windows f) R (long f) (x ^ 2) (1 / x ^ 7) ν / ENNReal.ofReal (q * x ^ 18) ≤
        ENNReal.ofReal (2 * M + ε) →
      ∀ {p : ℝ}, 0 < p → p ≤ x ^ 12 → ∀ j,
      let d := across (axis j)
      let b := normalized (q * x ^ 18) (baseCost (windows f) R (long f) (x ^ 2) (1 / x ^ 7) d)
      b ≤ 2 * M + ε ∧ ∃ y w cost S G,
        ComparisonLine (f j) (traceLine P.pinwheelCompletion δ d y)
          (fun t => magnitude P.pinwheelCompletion δ d (y,t)) w cost S G
          x y a b T η ε (2 * (σ * q)) p (b₀ / x ^ 6) ∧
        (∫⁻ t, ENNReal.ofReal (windowDensity P.pinwheelCompletion (d.physical (y,t)))) ≤ 1 ∧
        (∀ i, ((f j).large i).clipped (R ⟨j,.inl i⟩) y ≤ 1 / x ^ 7) ∧
        FlatPaths (f j) G y p m α ∧ FlatPaths (f j) G y p m' α' :=
  WastedSpace.BelowInteger.comparison_pairs hm pe ps pc pv

open WastedSpace.FourAngles in
example {ε : ℝ} (pe : 0 < ε) :
    ∃ Y : ℝ, 2 ≤ Y ∧ ∀ᶠ x : ℝ in atTop,
    ∀ {q a : ℝ} {l : ℕ}, 0 < q → q ≤ 1 → Y ≤ q * x ^ 9 →
      q = 2 * (1 - a) → q * x ^ 30 = l + a →
    ∀ {n : ℕ} (P : Packing (Fin n) (q * x ^ 30) (q * x ^ 30)),
      coefficientAt (1 / 2) ≤ P.waste / (q * x ^ 18) + 7 / 2 * ε :=
  WastedSpace.BelowInteger.coefficient_le pe

open WastedSpace.FourAngles in
example {r : ℕ → ℝ} (hr : ∀ᶠ k in atTop, r k ∈ Ico (0 : ℝ) 1)
    (apart : Tendsto (fun k => (1 - r k) * (k : ℝ) ^ (3 / 7 : ℝ)) atTop atTop)
    {ε : ℝ} (pe : 0 < ε) :
    ∀ᶠ k in atTop, ∀ {n : ℕ}, k ^ 2 < n → ∀ P : Packing (Fin n) (k + r k) (k + r k),
      (1 - ε) * coefficientAt (r k) * (k : ℝ) ^ (3 / 5 : ℝ) ≤ P.waste :=
  WastedSpace.BelowInteger.relative_extra hr apart pe

open WastedSpace.FourAngles in
example {r : ℕ → ℝ} (hr : ∀ᶠ k in atTop, r k ∈ Ico (0 : ℝ) 1)
    (apart : Tendsto (fun k => (1 - r k) * (k : ℝ) ^ (3 / 7 : ℝ)) atTop atTop)
    {ε : ℝ} (pe : 0 < ε) :
    ∀ᶠ k in atTop, min (2 * k * r k + r k ^ 2)
      ((1 - ε) * coefficientAt (r k) * (k : ℝ) ^ (3 / 5 : ℝ)) ≤ minimumWaste (k + r k) :=
  WastedSpace.BelowInteger.relative_lower hr apart pe

open WastedSpace.FourAngles Asymptotics in
example {r : ℕ → ℝ} (hr : ∀ᶠ k in atTop, r k ∈ Ico (0 : ℝ) 1)
    (apart : Tendsto (fun k => (1 - r k) * (k : ℝ) ^ (3 / 7 : ℝ)) atTop atTop) :
    (fun k => minimumWaste (k + r k)) ~[atTop]
      (fun k => min (2 * k * r k + r k ^ 2)
        (coefficientAt (r k) * (k : ℝ) ^ (3 / 5 : ℝ))) :=
  WastedSpace.BelowInteger.relative_waste hr apart

open WastedSpace.FourAngles Real Asymptotics in
example {K n : ℕ → ℕ} {a : ℕ → ℝ} (grow : Tendsto K atTop atTop)
    (ha : ∀ᶠ i in atTop, a i ∈ Ioo (0 : ℝ) 1)
    (area : ∀ᶠ i in atTop, √(n i : ℝ) = K i + a i)
    (gap : Tendsto (fun i => (1 - a i) * (K i : ℝ) ^ (3 / 7 : ℝ)) atTop atTop) :
    (fun i => minimumSide (n i) - √(n i : ℝ)) ~[atTop]
      (fun i => coefficientAt (a i) / 2 * (K i : ℝ) ^ (-(2 / 5) : ℝ)) :=
  WastedSpace.BelowInteger.relative_side grow ha area gap

open Real Asymptotics in
example {m : ℕ → ℕ} (row : ∀ᶠ j in atTop, m j + 1 < 2 * j)
    (far : Tendsto (fun j => (m j : ℝ) / (j : ℝ) ^ (4 / 7 : ℝ)) atTop atTop) :
    (fun j => minimumSide (j ^ 2 - m j) - √((j ^ 2 - m j : ℕ) : ℝ)) ~[atTop]
      (fun j => 10 / 3 * (3 / 2 : ℝ) ^ (2 / 5 : ℝ) * (m j : ℝ) ^ (2 / 5 : ℝ) *
        (j : ℝ) ^ (-(4 / 5) : ℝ)) :=
  WastedSpace.BelowInteger.relative_deletions row far

end BelowInteger

section SharpWaste

open WastedSpace WastedSpace.SharpWaste MeasureTheory Set
open scoped ENNReal

example (k : ℕ) (r : ℝ) {v : ℝ} (hv : v ≤ 0) :
    min (ENNReal.ofReal r) (ENNReal.ofReal (1 - r) - ENNReal.ofReal (-v)) ≤
      ‖gridPhase (k + r) - gridPhase v‖ₑ :=
  shortfall_le_chord k r hv

example :
    ∃ C δ : ℝ, 0 < C ∧ 0 < δ ∧ ∀ {k n : ℕ} {r τ ε : ℝ}, 0 < τ → τ ≤ δ →
      0 < ε → ε ≤ r → ε ≤ 1 - r →
      ∀ (P : Packing (Fin n) (k + r) (k + r)) (d : TransportDirection),
      volume {x ∈ Icc 0 (k + r) | (∫⁻ t, ENNReal.ofReal
          ((P.weightDensity (fun i => min (P.tile i).inclination τ) (d.physical (x, t))) ^ 2)) ≤
          ENNReal.ofReal ((2 - τ ^ 2) * (1 - r - ε))} ≤
        ENNReal.ofReal (C * (P.waste / τ + τ * P.waste ^ 2) / ε) :=
  exists_capped_lineEnergy_bound

example :
    ∃ C η : ℝ, 0 < C ∧ 0 < η ∧ ∀ {k n : ℕ} {r τ δ ε : ℝ},
      0 < τ → τ ≤ η → 0 < δ → δ ≤ Real.pi / 8 → τ ≤ δ ^ 2 →
      0 < ε → ε ≤ r → ε ≤ 1 - r →
      ∀ (P : Packing (Fin n) (k + r) (k + r)) (d : TransportDirection),
      volume {x ∈ Icc 0 (k + r) | lineEnergy d (signedField P.pinwheelCompletion δ) x ≤
          ENNReal.ofReal ((2 - τ ^ 2) * (1 - r - ε))} ≤
        ENNReal.ofReal (C * (P.waste / τ + τ * P.waste ^ 2) / ε) :=
  exists_signed_lineEnergy_bound

example :
    ∃ C > (0 : ℝ), ∀ {r : ℝ}, 0 < r → r < 1 → ∃ K : ℕ, ∀ k ≥ K,
      let L := (k : ℝ) + r
      let u := L ^ (-(1 / 20) : ℝ)
      ∀ {n : ℕ} (P : Packing (Fin n) L L) {M : ℝ}, P.waste ≤ M * L ^ (3 / 5 : ℝ) →
      ∀ d : TransportDirection,
      volume {x ∈ Icc 0 L | min (lineEnergy d (cappedTilt P (u ^ 6)) x)
          (∫⁻ t, ENNReal.ofReal ((signedField P.pinwheelCompletion u (d.physical (x, t))) ^ 2)) ≤
          ENNReal.ofReal (2 * (1 - r) - 3 * u)} ≤
        ENNReal.ofReal (C * (M + M ^ 2) * L ^ (19 / 20 : ℝ)) :=
  straight_line_energy

example (z : Point) {r : ℝ} (hr : 0 < r) {f : Point → ℝ} (hf : ContDiff ℝ 1 f) :
    (∫ p in box z r, |f p - boxMean z r f|) ≤ 2 * r * boxVariation z r f ∧
    (∫ p in box z r, (f p - boxMean z r f) ^ 2) ≤ boxVariation z r f ^ 2 :=
  box_poincare z hr hf

example :
    ∃ C > (0 : ℝ), ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ (z : Point) {R : ℝ}, 0 < R → ∀ i j, (tile i).closedTile ⊆ box z R →
      (tile j).closedTile ⊆ box z R →
      orientationDist (tile i).angle (tile j).angle ≤
        C * ∫ p in box z R, (localWaste (⋃ k, (tile k).closedTile)ᶜ 10 p).toReal :=
  exists_orientationDist_box_bound

example :
    ∃ C η : ℝ, 0 < C ∧ 0 < η ∧ ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ (z : Point) {M e : ℝ}, 10 ≤ M → 0 < e → e ≤ 1 →
      boxWaste tile z (100 * M / e) ≤ η →
      ∀ i, z ∈ (tile i).closedTile → (tile i).inclination ≤ Real.pi / 16 →
      let r := 20 * M / e
      let β := boxMean z r (referenceField tile)
      let a := tileField tile (fun j => |(tile j).signedAngle - β|)
      (∀ j, (box z (r + 100) ∩ (tile j).closedTile).Nonempty →
        (tile j).inclination ≤ Real.pi / 8) ∧
      e * (∫ p in box z r, a p) + (∫ p in box z r, a p ^ 2) ≤
        C * M * boxWaste tile z (100 * M / e) :=
  local_angle_estimate

example :
    ∃ C η : ℝ, 0 < C ∧ 0 < η ∧ ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L),
      0 ≤ L → ∀ {M e τ t : ℝ}, 10 ≤ M → 0 < e → e ≤ 1 → 0 < τ → τ ≤ η → 0 < t →
      let tile := P.pinwheelCompletion
      let r := 20 * M / e
      ∃ S : Set Point, MeasurableSet S ∧
      volume S ≤ ENNReal.ofReal (C * (M ^ 2 / τ + M / t) * P.waste / e ^ 2) ∧
      ∀ z ∉ S, boxWaste tile z (100 * M / e) ≤ τ ∧
      ∀ i, z ∈ (tile i).closedTile → (tile i).inclination ≤ Real.pi / 16 →
      let β := referenceAngle tile z r
      let a := angleError tile β
      |(tile i).signedAngle - β| ≤ t * e ∧
      (∀ {δ : ℝ}, 0 < δ → δ ≤ Real.pi / 8 → (tile i).inclination ≤ δ / 2 →
        |signedField tile δ z - β| ≤ t * e) ∧
      (∀ j, (box z (r + 100) ∩ (tile j).closedTile).Nonempty →
        (tile j).inclination ≤ Real.pi / 8) ∧
      e * (∫ p in box z r, a p) + (∫ p in box z r, a p ^ 2) ≤
        C * M * boxWaste tile z (100 * M / e) :=
  packing_reference_estimate

example {ι : Type} {tile : ι → UnitSquare}
    (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    (frame : UnitSquare) (d : TransportDirection) {R r : ℝ} (hR : 0 ≤ R) (buf : 2 * R + 2 ≤ r) :
    ∃ B, VariationBound (rotatedPhase tile frame d) R B ∧
      (∫ x in spanI R, B x) ≤ 2 * Real.pi * boxWaste tile frame.center r +
        (2 * Real.pi + 8) * ∫ p in box frame.center r, angleError tile frame.angle p :=
  exists_rotated_variation hd frame d hR buf

example {F : Point → ℂ} {R : ℝ} {B : ℝ → ℝ} (h : VariationBound F R B)
    (hr : 0 < R) (hf : Measurable F) (hu : ∀ p, ‖F p‖ = 1)
    {x t : ℝ} (hx : x ∈ Icc (-R) R) (ht : t ∈ Icc (-R) R) :
    ‖F (x, t) - (2 * R)⁻¹ • ∫ y in Icc (-R) R, F (x, y)‖ ≤ B x :=
  h.profile hr hf hu hx ht

example :
    ∃ C η : ℝ, 0 < C ∧ 0 < η ∧ ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ (z : Point) {M e : ℝ}, 10 ≤ M → 0 < e → e ≤ 1 →
      boxWaste tile z (100 * M / e) ≤ η →
      ∀ i, z ∈ (tile i).closedTile → (tile i).inclination ≤ Real.pi / 16 →
      let R := 3 * M / e
      let K := boxWaste tile z (100 * M / e)
      let F := rotatedPhase tile ⟨z, referenceAngle tile z (20 * M / e)⟩
      let V := fun d => ∫⁻ x in Icc (-R) R, eVariationOn (fun t => F d (x, t)) (Icc (-R) R)
      let H := fun d (p : Point) => F d (p.1 / e, p.2 / e)
      let E := fun d => ∫ p in box 0 (3 * M), ‖H d p - lineProfile (H d) (3 * M) p.1‖
      V .horizontal + V .vertical ≤ ENNReal.ofReal (C * M * K / e) ∧
      E .horizontal + E .vertical ≤ 6 * C * M ^ 2 * K :=
  rotated_phase_estimates

example :
    ∃ C η : ℝ, 0 < C ∧ 0 < η ∧ ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ (z : Point) {M e : ℝ}, 10 ≤ M → 0 < e → e ≤ 1 →
      boxWaste tile z (100 * M / e) ≤ η →
      ∀ i, z ∈ (tile i).closedTile → (tile i).inclination ≤ Real.pi / 16 →
      ∀ c : ℂ, let frame := profileFrame tile z M e
      let G := scaledPhase (rotatedPhase tile frame .vertical) e
      let D := C * M * boxWaste tile z (100 * M / e) +
        ∫ x in spanI (2 * M), ‖lineProfile G (3 * M) x - c‖
      let err := fun p => ‖verticalCharacter tile p - affinePhase frame c p‖
      (∀ y ∈ Icc (z.2 - M / e) (z.2 + M / e),
        ∀ I ⊆ Icc (z.1 - M / e) (z.1 + M / e), e * (∫ x in I, err (x, y)) ≤ 2 * D) ∧
      e ^ 2 * (∫ p in box z (M / e), err p) ≤ 4 * M * D :=
  affine_error_from_profile

example (q : UnitSquare) {ψ : Point → ℂ} {D : ℝ}
    (hψ : Continuous ψ) (hd : 0 ≤ D)
    (osc : ∀ p ∈ box q.center 1, ‖ψ p - ψ q.center‖ ≤ D) :
    ‖(∫ p in q.openTile, ψ p * Fourier.planeMode 1 1 p) -
      ∫ p in parallelBox q, ψ p * Fourier.planeMode 1 1 p‖ ≤
      6 * D * |q.angle| + 64 * ‖ψ q.center‖ * q.angle ^ 2 :=
  diagonal_tile_comparison q hψ hd osc

example :
    ∃ C η : ℝ, 0 < C ∧ 0 < η ∧ ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ (z : Point) {M e : ℝ}, 10 ≤ M → 0 < e → e ≤ 1 →
      boxWaste tile z (100 * M / e) ≤ η →
      ∀ i, z ∈ (tile i).closedTile → (tile i).inclination ≤ Real.pi / 16 →
      let F := fun d => fun p : Point =>
        rotatedPhase tile (profileFrame tile z M e) d (p.1 / e, p.2 / e)
      ∀ a b, DiagonalTest (3 * M) 1 a → DiagonalTest (3 * M) 1 b →
        ‖∫ x in spanI (3 * M), a x * lineProfile (F .vertical) (3 * M) x‖ *
          ‖∫ x in spanI (3 * M), b x * lineProfile (F .horizontal) (3 * M) x‖ ≤
          C * M ^ 3 * boxWaste tile z (100 * M / e) :=
  diagonal_profile_bound

example :
    ∃ C η : ℝ, 0 < C ∧ 0 < η ∧ ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ (z : Point) {M e α : ℝ}, 10 ≤ M → 0 < e → e ≤ 1 → 0 < α → α ≤ 1 / 4 →
      boxWaste tile z (100 * M / e) ≤ η * α →
      ∀ i, z ∈ (tile i).closedTile → (tile i).inclination ≤ Real.pi / 16 →
      let frame := profileFrame tile z M e
      α * e ≤ |Real.sin frame.angle| →
      ∀ b : ℂ, e ^ 2 * (∫ p in box z (10 * M / e), ‖horizontalCharacter tile p - b‖) ≤ α * M ^ 2 →
      ∃ c : ℂ, ‖c‖ = 1 ∧
        (∫ x in spanI (2 * M), ‖lineProfile
          (scaledPhase (rotatedPhase tile frame .vertical) e) (3 * M) x - c‖) ≤
          C * M ^ 2 * boxWaste tile z (100 * M / e) / α :=
  exists_constant_profile

example :
    ∃ C > (0 : ℝ), ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ {δ : ℝ}, 0 < δ → δ ≤ Real.pi / 8 → ∀ i p, p ∈ (tile i).closedTile →
      ‖capField tile δ p - capVector δ (tile i)‖ ≤ C * wasteAt tile p :=
  exists_capField_error

example :
    ∃ C A : ℝ, 0 < C ∧ 0 < A ∧ ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {M e α : ℝ}, 10 ≤ M → 0 < e → e ≤ 1 → 0 < α → α ≤ 1 / 4 →
      let tile := P.pinwheelCompletion
      ∃ S : Set Point, MeasurableSet S ∧
        volume S ≤ ENNReal.ofReal (A * M ^ 2 * P.waste / (α * e ^ 2)) ∧
        ∀ z ∉ S, ∀ {a T δ : ℝ}, 3 * α ≤ a → 0 < δ → δ ≤ Real.pi / 8 →
        (T + a / 3) * e ≤ δ / 2 →
        (‖capField tile δ z‖ ∈ Icc (a * e) (T * e) ∨
          ∃ i, z ∈ (tile i).closedTile ∧ (tile i).inclination ∈ Icc (a * e) (T * e)) →
        let frame : UnitSquare := ⟨z, referenceAngle tile z (20 * M / e)⟩
        let β := frame.angle
        |Real.sin β| ∈ Icc (a / 3 * e) (2 * T * e) ∧
        |signedField tile δ z - β| ≤ α / 2 * e ∧
        |‖capField tile δ z‖ - abs β| ≤ α * e ∧
        ∀ b : ℂ, e ^ 2 * (∫ p in box z (10 * M / e), ‖horizontalCharacter tile p - b‖) ≤ α * M ^ 2 →
        ∃ c : ℂ, ‖c‖ = 1 ∧
          let D := C * M ^ 2 * boxWaste tile z (100 * M / e) / α
          let err := fun p => ‖verticalCharacter tile p - affinePhase frame c p‖
          (∀ y ∈ Icc (z.2 - M / e) (z.2 + M / e),
            ∀ I ⊆ Icc (z.1 - M / e) (z.1 + M / e), e * (∫ x in I, err (x, y)) ≤ 2 * D) ∧
          e ^ 2 * (∫ p in box z (M / e), err p) ≤ 4 * M * D :=
  packing_affine_estimate

example :
    ∃ A C : ℝ, 0 < A ∧ 0 < C ∧ ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {M e α : ℝ}, 10 ≤ M → 0 < e → e ≤ 1 → 0 < α → α ≤ 1 / 4 →
      let tile := P.pinwheelCompletion
      ∃ S : Set Point, MeasurableSet S ∧
        volume S ≤ ENNReal.ofReal (A * M ^ 2 * P.waste / (α * e ^ 2)) ∧
        ∀ z ∉ S, ∀ {a T δ : ℝ}, 3 * α ≤ a → 0 < δ → δ ≤ Real.pi / 8 →
        (T + a / 3) * e ≤ δ / 2 →
        (‖capField tile δ z‖ ∈ Icc (a * e) (T * e) ∨
          ∃ i, z ∈ (tile i).closedTile ∧ (tile i).inclination ∈ Icc (a * e) (T * e)) →
        ∀ b c : ℂ,
        e ^ 2 * (∫ p in box z (10 * M / e), ‖horizontalCharacter tile p - b‖) ≤ α * M ^ 2 →
        e ^ 2 * (∫ p in box z (M / e), ‖verticalCharacter tile p - c‖) ≤ α * M ^ 2 →
        α ^ 2 ≤ C * M * boxWaste tile z (100 * M / e) :=
  packing_phase_separation

example :
    ∃ C > (0 : ℝ), ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {R s : ℝ}, P.waste ≤ R → 0 < s → 1 ≤ R * s →
        P.tiltTail (s ^ 2) * s ^ 3 ≤ C * R ^ 2 :=
  fine_tiltTail_bound

example :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {R s : ℝ}, P.waste ≤ R → 0 < s → 1 ≤ R * s →
        (∑ i, (P.tile i).inclination) ≤ n * s ^ 2 + C * R ^ 2 / s :=
  inclination_sum_bound

example :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {R s : ℝ}, P.waste ≤ R → 0 < R → 0 < s →
        cappedEnergy P s ≤ 16 * n / R ^ 4 + C * R ^ 2 * s :=
  capped_energy_bound

example :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {s R : ℝ}, 0 < s → s ≤ 1 → P.waste ≤ R → 1 ≤ R * s →
      ∀ {δ : ℝ}, 0 < δ → δ ≤ Real.pi / 8 →
        volume {z | 2 * s ^ 2 ≤ ‖capField P.pinwheelCompletion δ z‖} ≤
          ENNReal.ofReal (C * R ^ 2 / s ^ 3) :=
  smoothed_tail_bound

example (M : ℝ) (hm : 1 ≤ M) :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {x : ℝ}, 1 ≤ x → ∀ P : Packing (Fin n) (x ^ 15) (x ^ 15),
      P.waste ≤ M * x ^ 9 → ∀ {δ : ℝ}, 0 < δ → δ ≤ Real.pi / 8 →
      let g := fun z => ‖capField P.pinwheelCompletion δ z‖
      let f := capVelocity P.pinwheelCompletion δ
      (∫ z, g z + |f z|) ≤ C * x ^ 22 ∧
      ∀ {l : ℝ}, 0 < l → l ≤ 1 →
        (∫ z, min (g z) (l ^ 2 / x ^ 6) ^ 2) ≤ C * (l * x ^ 15 + x ^ 3) :=
  straight_section_moments M hm

example :
    ∃ C > (0 : ℝ), ∀ {L M : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      1 ≤ L → 1 ≤ M → P.waste ≤ M * L ^ (3 / 5 : ℝ) →
      ∀ {x : ℝ}, 0 < x → (P.tiltTail x : ℝ) * Real.sqrt x ^ 3 ≤ C * M ^ 2 * L ^ (6 / 5 : ℝ) :=
  all_tiltTail_bound

example :
    ∃ C η : ℝ, 0 < C ∧ 0 < η ∧ ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ (z : Point) {M e α : ℝ}, 10 ≤ M → 0 < e → e ≤ 1 → 0 < α → α ≤ 1 / 4 →
      boxWaste tile z (100 * M / e) ≤ η * α →
      ∀ i, z ∈ (tile i).closedTile → (tile i).inclination ≤ Real.pi / 16 →
      let frame := profileFrame tile z M e
      α * e ≤ |Real.sin frame.angle| →
      ∀ b : ℂ, e ^ 2 * (∫ p in box z (10 * M / e), ‖verticalCharacter tile p - b‖) ≤ α * M ^ 2 →
      ∃ c : ℂ, ‖c‖ = 1 ∧
        e ^ 2 * (∫ p in box z (M / e), ‖horizontalCharacter tile p - columnPhase frame c p‖) ≤
          6 * M * (C * M ^ 2 * boxWaste tile z (100 * M / e) / α) :=
  local_column_model

example :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {e α δ τ h H : ℝ}, 0 < e → e ≤ 1 → 0 < α → α ≤ 1 / 4 →
      0 < δ → δ ≤ Real.pi / 8 → 0 < τ → τ ≤ 1 → |h| ≤ 1 / e → 0 < H →
      let tile := P.pinwheelCompletion
      ∃ U : Set ℝ, MeasurableSet U ∧
        volume U * ENNReal.ofReal H ≤ ENNReal.ofReal (C * P.waste / (τ * α * e ^ 2)) ∧
        ∀ x ∉ U, ∃ V : Set ℝ, MeasurableSet V ∧ volume V ≤ ENNReal.ofReal H ∧
          ∀ y ∉ V, (x, y) ∈ box 0 L → verticalFlat tile e α (x, y) →
          ∀ {T : ℝ}, (T + α) * e ≤ δ / 2 →
          ‖capField tile δ (x, y)‖ ∈ Icc (3 * α * e) (T * e) →
          ∀ s ∈ ({h, -h} : Set ℝ),
          shiftResidual (horizontalCharacter tile) s (signedField tile δ) (x, y) ≤
            τ + 2 * Real.pi * T ^ 2 * e :=
  column_ratio

example {x r d ω : ℝ} (hd : 0 < d) (hd' : d ≤ r / 4)
    (band : 2 * d * |ω| ≤ 1 / 4)
    {G : Set ℝ} (mg : MeasurableSet G) (sub : G ⊆ Icc x (x + 2 * r))
    (size : r ≤ volume.real G) (c : ℂ) :
    r * d * |ω| ≤ 3 * ∫ y in G, ‖gridPhase (y * ω) - c‖ :=
  slope_on_half hd hd' band mg sub size c

example {x r s t : ℝ} (hr : 0 < r) (small : r * |s - t| ≤ 1 / 2)
    {c : ℂ} (hc : ‖c‖ = 1) (b : ℂ) (H : ℝ → ℂ) (mh : Measurable H)
    (nh : ∀ y, ‖H y‖ = 1) :
    r ^ 2 * |s - t| ≤ 12 * ((∫ y in Icc x (x + 2 * r), ‖H y - sectionPhase c s y‖) +
        ∫ y in Icc x (x + 2 * r), ‖H y - sectionPhase b t y‖) :=
  window_slope hr small hc b H mh nh

example {v : Point → ℝ} {t₀ : ℝ} (F : TransverseFlow v t₀) (hv : ContDiff ℝ 1 v)
    (x z : ℝ) {l r : ℝ} (anchor : t₀ ∈ Icc l r) :
    ∃ J : ℝ → ℝ, IntegrableOn J (Icc x z) ∧ (∀ y, 0 ≤ J y) ∧
      (∫ y in Icc x z, J y) = windowCost F x z l r v ∧
      ∀ t ∈ Icc l r, ∀ y, |F.jacobian t y - 1| ≤ J y :=
  window_distortion F hv x z anchor

example {v : Point → ℝ} {t₀ : ℝ} (F : TransverseFlow v t₀) (hv : ContDiff ℝ 1 v)
    {f : Point → ℝ} (hf : ContDiff ℝ 1 f)
    {x z l r t : ℝ} (hx : x ≤ z) (anchor : t₀ ∈ Icc l r) (ht : t ∈ Icc l r)
    {H K : ℝ → ℂ} (mh : Measurable H) (nh : ∀ y, ‖H y‖ = 1)
    (mk : Measurable K) (nk : ∀ y, ‖K y‖ = 1) {c : ℂ} (hc : ‖c‖ = 1) (s : ℝ) :
    let q := sourceIntegral F t f
    let c' := drifted c s (F.position t x - x) (q x)
    let W := windowCost F x z l r
    (∫ u in Icc (F.position t x) (F.position t z), sectionError K c' s u) ≤
      (∫ y in Icc x z, sectionError H c s y) +
      (∫ y in Icc x z, pathResidual H K (F.position t) q y) +
      2 * W v + (z - x) * (2 * Real.pi * (W f + |s| * W v)) :=
  window_transport F hv hf hx anchor ht mh nh mk nk hc s

example {C B T l v q R Z : ℝ} (hc : 0 ≤ C) (hb : 0 ≤ B)
    (ht : 0 < T) (hl : T / 2 ≤ l)
    (vel : v ≤ C * B) (src : q ≤ C * B * B) (res : R ≤ C * B)
    (step : Z ≤ R + 2 * v + l * (2 * Real.pi * q)) :
    Z / l ≤ C * B * (6 / T + 2 * Real.pi * B) :=
  long_window_budget hc hb ht hl vel src res step

example :
    ∃ C > (0 : ℝ), ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ {δ : ℝ}, 0 < δ → δ ≤ Real.pi / 8 → ∀ p,
        ‖fderiv ℝ (signedField tile δ) p‖ ≤ C * wasteAt tile p ∧
        ‖fderiv ℝ (smoothComponent tile (crossCap δ)) p‖ ≤ C * wasteAt tile p ∧
        ‖fderiv ℝ (capVelocity tile δ) p‖ ≤ C * wasteAt tile p :=
  field_gradients

example :
    ∃ C > (0 : ℝ), ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ {δ : ℝ}, 0 < δ → δ ≤ Real.pi / 8 → ∀ d : TransportDirection,
      let v := d.sectionVelocity (capVelocity tile δ)
      ContDiff ℝ 1 v ∧ (∀ p, |transverseDerivative v p| ≤ C * wasteAt tile (d.physical p)) ∧
      ∀ s, Nonempty (TransverseFlow v s) :=
  packing_flow

open Restart in
example :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {δ U e N s r a b : ℝ}, 0 < δ → δ ≤ Real.pi / 8 → 0 < U → 0 < e → 0 < N →
      C * N * e ≤ 1 / 4 → s ≤ r → ∀ m : ℕ, b - a = m * U →
      let E := (diskArea 200).toReal * P.waste
      3 * U + C * E ≤ b - a → ∀ d : TransportDirection,
      let v := d.sectionVelocity (capVelocity P.pinwheelCompletion δ)
      let w := windowDensity P.pinwheelCompletion ∘ d.physical
      ∃ (F : TransverseFlow v s) (D : System) (ps : List Piece) (es : List Event),
        D.wall = F.sectionEquiv ∧ D.cost = swept F w ∧ D.U = U ∧ D.B = N * (e * U) ∧
        D.finish = r ∧ fresh D s a b ps ∧ ps.length = m ∧ Schedule D s ps es ∧
        es.length * (N * (e * U)) ≤ E ∧
        ∀ {K : ℝ}, 0 ≤ K → ∀ charge : Event → Piece → ℝ,
        (∀ ev ∈ es, ∀ p ∈ ev.ends, ∃ t, live D t p ∧
          charge ev p ≤ 2 * K * e * (F.position t p.right - F.position t p.left)) →
        loss es charge ≤ 25 * K * E / N :=
  packing_restart

example {M α T K : ℝ} (hm : 10 ≤ M) (ha : 0 < α) (ha' : α ≤ 1 / 4)
    (hk : 4 ≤ K) (kt : 32 * T ≤ K) :
    ∃ A C : ℝ, 0 < A ∧ 0 < C ∧ ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {e δ : ℝ}, 0 < e → e ≤ 1 → 0 < δ → δ ≤ Real.pi / 8 → (T + α) * e ≤ δ / 2 →
      let tile := P.pinwheelCompletion
      let g := fun z => ‖capField tile δ z‖
      let valid := fun z => g z ∈ Icc (3 * α * e) (T * e) ∧ horizontalFlat tile M e α z
      ∀ {μ : Measure (Point × Point)} {B : ℝ≥0∞}, μ.map Prod.fst ≤ B • volume →
        μ.map Prod.snd ≤ B • volume →
      ∀ {U : Set Point}, MeasurableSet U → ∀ {R : Point → ℝ}, Integrable R → (∀ z, 0 ≤ R z) →
      (∀ᵐ z ∂μ, valid z.1 ∧ valid z.2 ∧
        (z.1 ∉ U → z.2 ∉ U → RowTransport tile z.1 z.2 M e T (R z.1))) →
      (∫⁻ z, ENNReal.ofReal |g z.1 - g z.2| ∂μ) ≤
        2 * B * (ENNReal.ofReal ((1 + 12 * K) * (C * P.waste / e + ∫ z, R z)) +
          ENNReal.ofReal (T * e) * (ENNReal.ofReal (A * P.waste / e ^ 2) + volume U)) :=
  packing_pairs hm ha ha' hk kt

example :
    ∃ C A : ℝ, 0 < C ∧ 0 < A ∧ ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ {δ : ℝ}, 0 < δ → δ ≤ slopeCutoffAngle → ∀ d : TransportDirection,
      let v := d.sectionVelocity (capVelocity tile δ)
      ∀ {t₀ a b l r : ℝ} (F : TransverseFlow v t₀), a ≤ b → l + 2 ≤ r →
      t₀ ∈ Icc l r → (∀ t ∈ Icc l r, F.position t a + 3 ≤ F.position t b) →
      let B := Restart.swept F (windowDensity tile ∘ d.physical) a b l r
      let D := 2 * anchorTilt tile δ d a b t₀ + A * B
      D ≤ δ / 2 → ∀ t ∈ Icc l r, ∀ {c : ℂ}, ‖c‖ = 1 → ∀ s : ℝ,
      ∃ c' : ℂ, ‖c'‖ = 1 ∧
        (∫ x in Icc (F.position t a) (F.position t b),
          sectionError (phaseSection tile d t) c' s x) ≤
        (∫ x in Icc a b, sectionError (phaseSection tile d t₀) c s x) +
          C * B * (3 + 2 * Real.pi * (b - a) * (D + |s|)) :=
  packing_window

example (M α : ℝ) (hm : 1 ≤ M) (ha : 0 < α) (ha' : α ≤ 1 / 4) :
    ∃ K X : ℝ, 0 < K ∧ 1 ≤ X ∧ ∀ {x : ℝ}, X ≤ x → ∀ {n : ℕ}
      (P : Packing (Fin n) (x ^ 30) (x ^ 30)), P.waste ≤ M * x ^ 18 →
      ∀ {δ h : ℝ}, 1 / x ^ 7 ≤ δ / 2 → δ ≤ slopeCutoffAngle → |h| ≤ x ^ 12 →
      let d := 1 / x ^ 12
      let tile := P.pinwheelCompletion
      ∃ U : Set ℝ, MeasurableSet U ∧ volume U ≤ ENNReal.ofReal (K * x ^ 29) ∧
      ∀ a ∈ Icc 0 (x ^ 30), a ∉ U →
        ∃ V : Set ℝ, MeasurableSet V ∧ volume V ≤ ENNReal.ofReal (x ^ 21) ∧
        ∀ y ∈ Icc 0 (x ^ 30), y ∉ V → ∀ {T : ℝ}, (T + α) * d ≤ δ / 2 →
          ‖capField tile δ (a, y)‖ ∈ Icc (3 * α * d) (T * d) →
          ∀ s ∈ ({h, -h} : Set ℝ),
          shiftResidual (horizontalCharacter tile) s (signedField tile δ) (a, y) ≤
            1 / x ^ 3 + 2 * Real.pi * T ^ 2 * d :=
  straight_ratio M α hm ha ha'

example {α T B ε : ℝ} (ha : 0 < α) (ha' : α ≤ 1 / 4)
    (nt : 0 ≤ T) (hb : 1 ≤ B) (pos : 0 < ε) :
    ∃ H M e₀ : ℝ, 0 < H ∧ 10 ≤ M ∧ 0 < e₀ ∧
      ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {δ e : ℝ}, 0 < δ → δ ≤ slopeCutoffAngle → 0 < e → e ≤ e₀ → H * e ≤ δ / 2 →
      let tile := P.pinwheelCompletion
      let g := fun z => ‖capField tile δ z‖
      let valid := fun z => g z ∈ Icc (3 * α * e) (T * e) ∧ horizontalFlat tile M e α z
      ∀ {μ : Measure (Point × Point)} {D : ℝ≥0∞}, μ.map Prod.fst ≤ D • volume →
        μ.map Prod.snd ≤ D • volume →
      (∀ᵐ z ∂μ, valid z.1 ∧ valid z.2 ∧ z.2.1 = z.1.1 ∧ |z.2.2 - z.1.2| ≤ B / e ^ 2) →
      (∫⁻ z, ENNReal.ofReal |g z.1 - g z.2| ∂μ) ≤
        2 * D * ENNReal.ofReal (ε * P.waste / e ^ 2) :=
  separated_pairs ha ha' nt hb pos

example (K M α : ℝ) (pk : 0 < K) (pm : 0 < M) (pa : 0 < α) :
    ∃ J X : ℝ, 0 < J ∧ 1 ≤ X ∧ ∀ {x : ℝ}, X ≤ x → ∀ {n : ℕ}
      (P : Packing (Fin n) (x ^ 30) (x ^ 30)), P.waste ≤ K * x ^ 18 →
      ∀ {δ T : ℝ}, 1 / x ^ 4 ≤ δ / 2 → δ ≤ slopeCutoffAngle → 0 < T → T ≤ x ^ 2 →
      ∀ d : TransportDirection, let tile := P.pinwheelCompletion
      let v := d.sectionVelocity (capVelocity tile δ)
      ∀ {s r : ℝ} (F : TransverseFlow v s), s ≤ -1 → gridPhase s = 1 → 0 ≤ r →
      ∀ t ∈ Icc s r, ∃ Y : Set ℝ, volume Y ≤ ENNReal.ofReal (J * x ^ 23) ∧
        ∀ y ∈ Icc 0 (x ^ 30), y ∉ Y → ∃ z, F.position t z = y ∧
          ∀ a b, z ∈ Icc a b → b - a ≤ T →
            Retained tile d F r M (1 / x ^ 6) α (1 / x ^ 3) a b :=
  retained_windows K M α pk pm pa

example :
    ∃ C A : ℝ, 0 < C ∧ 0 < A ∧ ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {δ : ℝ}, 0 < δ → δ ≤ slopeCutoffAngle → ∀ d : TransportDirection,
      let tile := P.pinwheelCompletion
      let v := d.sectionVelocity (capVelocity tile δ)
      ∀ {s r M e α β a b : ℝ} (F : TransverseFlow v s), s ≤ -1 → s + 2 ≤ r →
      Retained tile d F r M e α β a b → 3 + β ≤ b - a → A * β ≤ δ / 2 →
      let B := Restart.swept F (windowDensity tile ∘ d.physical) a b s r
      (∀ z ∈ sweptRegion F a b s r, ‖capField tile δ (d.physical z)‖ ≤ A * B) ∧
      ∀ t ∈ Icc s r, ∃ c : ℂ, ‖c‖ = 1 ∧
        (∫ x in Icc (F.position t a) (F.position t b), ‖phaseSection tile d t x - c‖) ≤
          C * B * (3 + 2 * Real.pi * (b - a) * (A * B)) :=
  long_window

example {M α : ℝ} (hm : 10 ≤ M) (ha : 0 < α) (ha' : α ≤ 1 / 4) :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {e δ R : ℝ}, 0 < e → e ≤ 1 → 0 < δ → δ ≤ Real.pi / 8 → 0 < R → R ≤ 1 / e →
      let tile := P.pinwheelCompletion
      ∃ S : Set Point, MeasurableSet S ∧
        volume S ≤ ENNReal.ofReal (C * P.waste / (R * e ^ 3)) ∧
        ∀ z ∈ box 0 L, z ∉ S → horizontalFlat tile M e α z →
        ∀ {T : ℝ}, (T + α) * e ≤ δ / 2 → (T + α) ^ 2 * e ≤ α →
          ‖capField tile δ z‖ ∈ Icc (3 * α * e) (T * e) →
          ShortFit tile δ R α e z ∧
          ∀ {v : Point → ℝ} {s r β a b j k : ℝ} (F : TransverseFlow v s),
            Retained tile .vertical F r M e α β a b →
            Icc (z.2 - 10 * M / e) (z.2 + 10 * M / e) ⊆ Icc s r →
            z.1 ∈ Icc (F.position z.2 j) (F.position z.2 k) →
            F.position z.2 k - F.position z.2 j ≤ R → R + (b - a) + β ≤ M / e →
            ∀ t, Disjoint (Icc (F.position t j) (F.position t k))
              (Icc (F.position t a) (F.position t b)) :=
  eligible_rows hm ha ha'

example :
    ∃ C A : ℝ, 0 < C ∧ 0 < A ∧ ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ {δ : ℝ}, 0 < δ → δ ≤ slopeCutoffAngle →
      let v := TransportDirection.vertical.sectionVelocity (capVelocity tile δ)
      ∀ {s a b l r : ℝ} (F : TransverseFlow v s), l + 2 ≤ r →
      let W := fun u => F.position u b - F.position u a
      ∀ {R α e T : ℝ}, (∀ u ∈ Icc l r, 3 ≤ W u ∧ W u ≤ R) →
      ∀ z p : Point, z.2 ∈ Icc l r → p.2 ∈ Icc l r →
      z.1 ∈ Icc (F.position z.2 a) (F.position z.2 b) →
      p.1 ∈ Icc (F.position p.2 a) (F.position p.2 b) →
      ShortFit tile δ R α e z → ShortFit tile δ R α e p →
      ‖capField tile δ z‖ ≤ T * e → ‖capField tile δ p‖ ≤ T * e →
      W p.2 * (T * e) ≤ 1 / 2 →
      let B := Restart.swept F (windowDensity tile) a b l r
      let D := 2 * (W z.2 * ((T + α) * e)) + A * B
      D ≤ δ / 2 →
      (W p.2 / 2) ^ 2 * |signedField tile δ z - signedField tile δ p| ≤
        12 * (2 * ((1 + 12 * Real.pi) * α * e * R ^ 2) +
          C * B * (3 + 2 * Real.pi * W z.2 * (D + T * e))) :=
  selected_slope

example {C A N T α : ℝ} {e U : ℕ → ℝ}
    (small : Filter.Tendsto e Filter.atTop (nhds 0))
    (long : Filter.Tendsto U Filter.atTop Filter.atTop)
    (thin : Filter.Tendsto (fun n => e n * U n) Filter.atTop (nhds 0)) :
    Filter.Tendsto (fun n => slopeTolerance C A N T α (e n) (U n)) Filter.atTop
      (nhds (192 * (50 * (1 + 12 * Real.pi) * α))) :=
  slope_limit small long thin

open Restart in
example :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {δ : ℝ}, 0 < δ → δ ≤ Real.pi / 8 →
      let tile := P.pinwheelCompletion
      let v := TransportDirection.vertical.sectionVelocity (capVelocity tile δ)
      ∀ {s a b : ℝ} (F : TransverseFlow v s), s ≤ -1 →
      ∀ {D : System} {ps : List Piece} {es : List Event},
      D.wall = F.sectionEquiv → D.cost = swept F (windowDensity tile) →
      fresh D s a b ps → s ≤ D.finish → Schedule D s ps es →
      ∀ {α e T η N : ℝ}, 0 < e → 0 < η → 0 < N → D.B = N * (e * D.U) →
      ∀ mark : Piece → Bool,
      (∀ p ∈ ps, mark p = true → ∃ z : Point, z.2 ∈ Icc s D.finish ∧ live D z.2 p ∧
        z.1 ∈ Icc (F.position z.2 p.left) (F.position z.2 p.right) ∧
        ShortFit tile δ (5 * D.U) α e z ∧
        ‖capField tile δ z‖ ∈ Icc ((η + 3 * α) * e) (T * e)) →
      ((launches ps es).filter mark).length * (e * D.U) ≤
        (C / η + 3 / N) * ((diskArea 200).toReal * P.waste) :=
  selected_count

example :
    ∃ A > (0 : ℝ), ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ {δ : ℝ}, 0 < δ → δ ≤ Real.pi / 8 → ∀ {w d M}, SectionWeight w d M →
      ∀ K σ τ : ℝ, let f := signedField tile δ
      let v := TransportDirection.vertical.sectionVelocity (capVelocity tile δ)
      (∀ {a b : ℝ}, a ≤ b → a + d ≤ b → ∀ t : ℝ,
        let L := weightedMean w d M (fun x => f (a + x, t))
        let V := comparison K σ τ |L - σ|
        (∫ y in Icc a b, max (V - ‖capField tile δ (y, t)‖) 0) ≤
          2 * (b - a) * (A * ∫ y in Icc a b, windowDensity tile (y, t))) ∧
      ∀ {s a b l r : ℝ} (F : TransverseFlow v s), a ≤ b →
      (∀ t ∈ Icc l r, F.position t a + d ≤ F.position t b) →
      l < r → r - l ≤ 1 → ∀ {J : ℝ}, 0 ≤ J →
      (∀ t ∈ Icc l r, F.position t b - F.position t a ≤ J * M) →
      let P := fun t => |wallMean F a w d M f t - σ|
      let V := comparison K σ τ
      (∫ t in Icc l r, (F.position t b - F.position t a) *
        |V (interpolate P l r t) - V (P t)|) ≤
          J * (A * Restart.swept F (windowDensity tile) a b l r) :=
  comparison_cost

open Restart in
example {D : System} {ps : List Piece} {es : List Event}
    {s a b : ℝ} (start : fresh D s a b ps) (st : s ≤ D.finish) (run : Schedule D s ps es)
    {K e N : ℝ} (hk : 0 ≤ K) (he : 0 < e) (hn : 0 < N) (budget : D.B = N * (e * D.U))
    (time slope floorVal profile : Event → Piece → ℝ)
    (active : ∀ ev ∈ es, ∀ p ∈ ev.ends, live D (time ev p) p) :
    loss es (fun ev p => comparison (2 * K * e) (slope ev p) (floorVal ev p) (profile ev p) *
      width D (time ev p) p.left p.right) ≤ 25 * K * D.cost a b s D.finish / N :=
  comparison_resets start st run hk he hn budget time slope floorVal profile active

open WastedSpace.SharpWaste.Charging

example :
    ∃ K > (0 : ℝ), ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ {δ : ℝ}, 0 < δ → δ ≤ Real.pi / 8 → ∀ d : TransportDirection,
      let v := d.sectionVelocity (capVelocity tile δ)
      ∀ {t₀ a b l r : ℝ} (F : TransverseFlow v t₀), a ≤ b → t₀ ∈ Icc l r →
      (∀ t ∈ Icc l r, F.position t a + 12 ≤ F.position t b) →
      let A := 2 * anchorTilt tile δ d a b t₀ +
        K * Restart.swept F (windowDensity tile ∘ d.physical) a b l r
      ∀ {ρ : ℝ}, 0 < ρ → ρ ≤ 1 / 10 → A < ρ ^ 3 / 1024 → A / (ρ / 2) < δ →
      let X := transverse tile d 1
      let Y := level tile d
      ∃ S, Slabs (heights F X Y a b l r ρ) (rowError A ρ) S ∧
        ∀ t ∈ S, ∃ i j σ,
          let u := F.position t a + 2
          let z := F.position t b - 2
          Seed X Y i j u z t ρ σ ∧
            Persistence X Y (fun k => (tile k).inclination) i j u z t ρ σ (rowError A ρ) :=
  packing_slabs

example {ι α : Type*} {tile : ι → UnitSquare}
    (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    {d : TransportDirection} {S : Finset α} {I : α → ι} {a b t s : ℝ}
    (once : Set.InjOn I S) (row : SampleRow (d.sectionTile ∘ tile ∘ I) S a b t)
    (small : (b - a) * |s| ≤ 1 / 8) {c : ℂ} (hc : ‖c‖ = 1) :
    let q := d.sectionTile ∘ tile ∘ I
    ∃ z : ℝ, (∑ i ∈ S, |Interface.residual z s (q i)|) ≤
      (∫ x in Icc a b, sectionError (phaseSection tile d t) c s x) +
      ∑ i ∈ S, (Real.pi * (|(q i).angle| + |s| / 4) + 2 * |(q i).angle|) :=
  upper_lift hd once row small hc

example {ι : Type*} {η p q ρ : ℝ} (D : Interface ι η p q) (ne : 0 ≤ η)
    (pr : 0 < ρ) (small : 8 * η ≤ ρ) (hp : ρ ≤ p) (hq : ρ ≤ q) (one : p + q = 1)
    {m c l r s δ κ : ℝ} {P : ℝ → ℝ} (lr : l < r) (pm : 0 < m) (hc : 0 ≤ c)
    (lo : |m * P l - abs (D.lower - s)| ≤ δ) (hi : |m * P r - abs (D.upper - s)| ≤ δ)
    (nk : 0 ≤ κ) (sk : κ ≤ 2) (cost : 4 * D.loss s + 2 * δ ≤ κ * (ρ * c / 4))
    (φ : ℝ → ℝ) (contract : ∀ x y, |φ x - φ y| ≤ |x - y|) :
    ENNReal.ofReal m *
      eVariationOn (fun t => φ (cut (c / m) (interpolate P l r t))) (Icc l r) ≤
        ENNReal.ofReal ((2 + κ) * (1 + 24 * η / ρ) * D.area) :=
  interface_variation D ne pr small hp hq one lr pm hc lo hi nk sk cost φ contract

example {α : Type*} {η : ℝ} {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L) (hl : 0 ≤ L)
    (W : Windows α) (D E : Family P.pinwheelCompletion η)
    (slabs : ∀ k ∈ D.keys, ∃ i t, SlabUse W P.pinwheelCompletion k i t)
    (smooth : ∀ k ∈ E.keys, SmoothUse W P.pinwheelCompletion k)
    (δ : ℝ) {u : ℝ} (pu : 0 ≤ u) (long : ∀ k ∈ E.keys, u ≤ E.width k) :
    2 * D.total + u ^ 2 * E.jumps δ ≤ 2 * P.waste :=
  joint_charge P hl W D E slabs smooth δ pu long

example {τ ρ η κ : ℝ} {α β γ : Type*} {n : ℕ} {L : ℝ}
    (P : Packing (Fin n) L L) (hl : 0 ≤ L)
    (W : Windows γ) (F G : Family P.pinwheelCompletion η)
    (slabs : ∀ k ∈ F.keys, ∃ i t, SlabUse W P.pinwheelCompletion k i t)
    (smooth : ∀ k ∈ G.keys, SmoothUse W P.pinwheelCompletion k)
    (S : Finset β) (D : β → Piece α η ρ κ) (fit : Matched S D F)
    (A : Accuracy τ ρ η κ) (δ : ℝ)
    (long : ∀ k ∈ G.keys, 1 - ρ - 4 * η ≤ G.width k) :
    (∑ i ∈ S, (D i).variation) + ENNReal.ofReal (G.jumps δ) ≤
      ENNReal.ofReal ((2 + τ) * P.waste) :=
  finite_charge P hl W F G slabs smooth S D fit A δ long

example (f : ℝ → ℝ) (c : ℝ) (S : Set ℝ) :
    eVariationOn (fun t => min (f t) c) S + eVariationOn (fun t => cut c (f t)) S =
      eVariationOn f S :=
  variation_split f c S

example :
    ∃ A M J : ℝ, 0 < A ∧ 0 < M ∧ 0 < J ∧ ∀ {α : Type*} {ι : Type} {tile : ι → UnitSquare}
      {W : Windows α} {ρ η κ τ δ : ℝ} {G : Family tile η},
      Accuracy τ ρ η κ → (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      0 < δ → δ ≤ Real.pi / 8 → Complete W G ρ → ∀ {d p}, Active W tile d p ρ η →
      ∀ v : ℝ, |v| ≤ 2 * δ → |fderiv ℝ (sectionAngle tile δ d) p (v, 1)| ≤
        G.price δ (localLoss A M J ρ η δ) d p :=
  smooth_price

example :
    ∃ A M J : ℝ, 0 < A ∧ 0 < M ∧ 0 < J ∧
    ∀ {α : Type*} [Fintype α] {n : ℕ} {L δ ρ η κ τ : ℝ}
      (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {Q : α → Tube P.pinwheelCompletion δ} {R : α → Work}, Parallel Q →
      (∀ i, ∃ B H, (Q i).Ready (R i) ρ η κ B H) →
      0 < δ → δ ≤ Real.pi / 8 → Accuracy τ ρ η κ →
      (∑ i, (Q i).total (R i)) ≤
        ENNReal.ofReal ((2 + τ + excess A M J ρ η δ) * P.waste) :=
  common_charge

example {l γ h : ℝ} {I : Set ℝ} {w : ℝ → ℝ}
    (pl : 0 < l) (pg : 0 < γ) (g : γ ≤ 1 / 10) (ph : 0 < h)
    (large : 10 ≤ γ * l) (slow : 3 ≤ h * (γ * l))
    (distortion : ∀ t ∈ I, |w t - l| ≤ γ * l) :
    ∃ f D M L, Padded f D M L ∧ 12 ≤ D ∧ 1 ≤ h * D ∧ L ≤ h ∧ D * L ≤ 3 / γ ∧
      (1 - 5 * γ) * l ≤ M ∧ l ≤ 2 * D ∧
      ∀ t ∈ I, D ≤ w t ∧ w t ≤ (1 + γ) * l :=
  launch_weight pl pg g ph large slow distortion

example {α : Type*} [Fintype α] {ι : Type} {tile : ι → UnitSquare} {δ : ℝ}
    (Q : α → Tube tile δ) (R : α → Work) (long : α → Bool) (ν : α → Measure ℝ)
    (d : TransportDirection) :
    movingMeasure Q R long ν d univ = along Q d (moving Q R long ν) ∧
    ∀ x : ℝ, movingMeasure Q R long ν d {p | (d.physical.symm p).1 = x} = 0 :=
  moving_measure Q R long ν d

example :
    ∃ A M J : ℝ, 0 < A ∧ 0 < M ∧ 0 < J ∧
    ∀ {α β : Type*} [Fintype α] [Fintype β] {n : ℕ}
      {L δ ρ η κ τ m ε T e K N C E : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {Q : α → Tube P.pinwheelCompletion δ} {R : α → Work} {long : α → Bool},
      Parallel Q → (∀ i, ∃ B H, (Q i).Ready (R i) ρ η κ B H) →
      0 < δ → δ ≤ Real.pi / 8 → Accuracy τ ρ η κ →
      0 ≤ K → 0 < e → 0 < N → 0 ≤ C → 0 < E →
      Selection Q R long L m ε T K e →
      ∀ Y : β → Batch e N, (∑ j, (Y j).cost) ≤ C * E → AssignedEnds long Q R Y →
      ∃ ν : α → Measure ℝ,
        (∀ i, TimeMeasure ((Q i).value (R i)) (R i).first (R i).last (ν i)) ∧
        ∀ μ : ℝ, six Q R long T μ ν / ENNReal.ofReal E ≤
          ENNReal.ofReal (multiplier m ε (τ + excess A M J ρ η δ) * (P.waste / E)
            + 25 * C * (K / N)) :=
  six_terms

example :
    ∃ K J C A : ℝ, 0 < K ∧ 0 < J ∧ 0 < C ∧ 0 < A ∧
    ∀ u ξ : ℝ, 0 < u → 0 < ξ →
    ∃ ρ > (0 : ℝ), ∀ D > (0 : ℝ), ∃ h > (0 : ℝ), ∃ δ₀ > (0 : ℝ),
    ∀ {α : Type*} [Fintype α] {n : ℕ} {L δ : ℝ}
      (P : Packing (Fin n) L L), 0 ≤ L → 0 < δ → δ ≤ δ₀ →
      ∀ {Q : α → Tube P.pinwheelCompletion δ}, Parallel Q →
      (∀ i, ∃ q b, (Q i).Scaled q K J A ρ ξ D h b) →
      ∀ a b : α → ℝ, (∀ i, (Q i).l + 2 ≤ a i ∧ a i ≤ b i ∧ b i ≤ (Q i).r - 3) →
      ∃ R : α → Work,
        (∀ i, (R i).first ∈ Icc (a i - 1 / 4) (a i) ∧ (R i).last ∈ Icc (b i) (b i + 1 / 4)) ∧
        δ ≤ Real.pi / 8 ∧ (∃ η κ, ∀ i, ∃ B H, (Q i).Ready (R i) ρ η κ B H) ∧
        (∀ i, (Q i).total (R i) ≠ ∞) ∧
        ∀ {β : Type*} [Fintype β] {long : α → Bool} {m ε T e k N c E : ℝ},
          0 ≤ k → 0 < e → 0 < N → 0 ≤ c → 0 < E →
          Selection Q R long L m ε T k e →
          ∀ Y : β → Batch e N, (∑ j, (Y j).cost) ≤ c * E → AssignedEnds long Q R Y →
          ∃ ν : α → Measure ℝ,
            (∀ i, TimeMeasure ((Q i).value (R i)) (R i).first (R i).last (ν i)) ∧
            ∀ μ : ℝ, six Q R long T μ ν / ENNReal.ofReal E ≤
              ENNReal.ofReal (multiplier m ε u * (P.waste / E) + 25 * c * (k / N)) :=
  stage

example {z : ℕ → ℝ≥0∞} {w m ε u k N : ℕ → ℝ} {C D : ℝ}
    (mass : Tendsto m atTop (nhds 1)) (width : Tendsto ε atTop (nhds 0))
    (loss : Tendsto u atTop (nhds 0)) (reset : Tendsto (fun j => k j / N j) atTop (nhds 0))
    (bounded : ∀ᶠ j in atTop, 0 ≤ w j ∧ w j ≤ D)
    (estimate : ∀ᶠ j in atTop, z j ≤
      ENNReal.ofReal (multiplier (m j) (ε j) (u j) * w j + 25 * C * (k j / N j))) :
    ∀ t > (0 : ℝ), ∀ᶠ j in atTop, z j ≤ ENNReal.ofReal (2 * w j + t) :=
  six_limit mass width loss reset bounded estimate

open WastedSpace.SharpWaste.Spans WastedSpace.FourAngles Asymptotics

example {f g : ℝ → ℝ} {η : ℝ} (p : 0 < η) (cf : Continuous f) (ig : Integrable g)
    (ng : ∀ t, 0 ≤ g t)
    (step : ∀ x y, |f x - f y| ≤ ∫ t in uIcc x y, g t) :
    Mask (mask η f) (fun t => (4 / η) * g t) ∧
    Mask (mask η (-f)) (fun t => (4 / η) * g t) ∧
    ∀ t, mask η f t + mask η (-f) t ≤ 1 :=
  opposite_masks p cf ig ng step

example :
    ∃ C B : ℝ, 0 < C ∧ 0 < B ∧
    ∀ {n : ℕ} {L δ : ℝ} (P : Packing (Fin n) L L),
    0 ≤ L → 0 < δ → δ ≤ Real.pi / 8 → ∀ d : TransportDirection,
    let v := d.sectionVelocity (capVelocity P.pinwheelCompletion δ)
    let q := magnitude P.pinwheelCompletion δ d
    (∫⁻ t, lineFlux v t) ≤ ENNReal.ofReal (B * P.waste) ∧
    ∃ w : Point → ℝ≥0∞, (∫⁻ p, w p) ≤ ENNReal.ofReal (C * P.waste) ∧
    ∀ {α : Type*} [Fintype α] {T : α → Tube P.pinwheelCompletion δ} {U : α → Work}
      {long : α → Bool} {m ε W k e ρ η κ Z : ℝ} {μ : α → Measure ℝ},
    Parallel T → (∀ i, ∃ b a, (T i).Ready (U i) ρ η κ b a) →
    (∀ i, (T i).total (U i) ≠ ∞) → 0 ≤ k → 0 < e → Selection T U long L m ε W k e →
    (∀ i, TimeMeasure ((T i).value (U i)) (U i).first (U i).last (μ i)) →
    SectionBound (shortSet T long d) T U Z →
    let V := comparisonField T U long d
    let K := 2 * k * e
    ∀ {χ ψ φ g : ℝ → ℝ} {I : Set ℝ} {D h : ℝ} {H J H' J' : ℝ → ℝ → ℝ≥0∞},
    Gate χ → MeasurableSet I → (∀ x ∉ I, χ x = 0) →
    Mask ψ g → Mask φ g → (∀ t, ψ t + φ t ≤ 1) → Measurable g → 0 ≤ D →
    Pairs q V χ ψ h D H J → Pairs q V χ φ (-h) D H' J' →
    Measurable (Function.uncurry J) → Measurable (Function.uncurry J') →
    2 * (bulk H + bulk H') ≤ ENNReal.ofReal |h| *
      (movingMeasure T U long μ d (zone d I) + residual Z K (2*δ) v ψ φ g) +
      2 * (pairError V q v J w K (2*δ) D h + pairError V q v J' w K (2*δ) D (-h)) :=
  packing_return

example {r a s E e b f : ℝ} {z : ℝ≥0∞}
    {P N : ℝ≥0∞}
    {M peak phase jump total bad loss u v w : ℝ}
    (pa : 0 < a) (nf : 0 ≤ f)
    (energy : 2 * (1 - r) ≤ a * M + loss)
    (moment : M ≤ a / distance a * peak + phase + u)
    (peaks : peak ≤ normalized E P / 2 + v)
    (angles : phase ≤ (distance a / 8 + f / 2) * jump +
      (2 * f + 2 * b ^ 3 * e ^ 2) * total + b * bad)
    (back : jump ≤ normalized E N / 2 + w)
    (account : P + N ≤ z) (fin : z / ENNReal.ofReal E ≠ ∞)
    (small : loss + a * (a / distance a * v + u +
      (distance a / 8 + f / 2) * w + f / 4 * normalized E N +
      (2 * f + 2 * b ^ 3 * e ^ 2) * total + b * bad) ≤ tolerance s / 2) :
    SpanTest r s a E z :=
  span_estimate pa nf energy moment peaks angles back account fin small

example {r b : ℝ} (h : r < 1) (p : 0 < b) :
    coefficientAt r ≤ directionalCost r b ∧
      (directionalCost r b = coefficientAt r ↔ b = optimizer r) :=
  minimum h p

example :
    7.84052681683115 < coefficientAt (1/2) ∧ coefficientAt (1/2) < 7.84052681683116 :=
  half_coefficient

example {r : ℝ} (f : SpanFamilies r) (hr : 0 < r) (hu : r < 1) :
    (fun k : ℕ => minimumWaste (k + r)) ~[atTop]
        (fun k => coefficientAt r * (k : ℝ) ^ (3 / 5 : ℝ)) ∧
    (fun k : ℕ => orientationWaste 4 (k + r)) ~[atTop]
        (fun k => coefficientAt r * (k : ℝ) ^ (3 / 5 : ℝ)) :=
  SpanFamilies.asymptotic f hr hu

example {r : ℝ} (supply : WindowSupply r) (hr : 0 < r) (hu : r < 1) :
    (fun k : ℕ => minimumWaste (k + r)) ~[atTop]
        (fun k => coefficientAt r * (k : ℝ) ^ (3 / 5 : ℝ)) ∧
    (fun k : ℕ => orientationWaste 4 (k + r)) ~[atTop]
        (fun k => coefficientAt r * (k : ℝ) ^ (3 / 5 : ℝ)) :=
  WindowSupply.asymptotic supply hr hu

open Restart

example {C M α K J A ρ ξ D γ : ℝ} (pc : 0 < C) (pm : 0 < M)
    (pa : 0 < α) (pg : 0 < γ) (sg : γ ≤ 1 / 10) (nf : 0 ≤ ξ)
    (pr : launchPrice K J A ρ γ ≤ D) :
    ∃ B > (0 : ℝ), ∀ h δ₀ : ℝ, 0 < h → 0 < δ₀ →
    ∃ X Y : ℝ, 1 ≤ X ∧ 0 < Y ∧ ∀ x ≥ X, ∀ W ≥ Y, W ≤ x ^ 2 →
    ∀ δ : ℝ, 1 / x ^ 2 ≤ δ → δ ≤ 1 / x → 0 < δ ∧ δ ≤ δ₀ ∧ δ ≤ slopeCutoffAngle ∧
    ∀ {n : ℕ} (P : Packing (Fin n) (x ^ 30) (x ^ 30)), P.waste ≤ C * x ^ 18 →
    ∀ (d : TransportDirection) {s r : ℝ}
      (F : TransverseFlow (d.sectionVelocity (capVelocity P.pinwheelCompletion δ)) s),
    s ≤ -1 → gridPhase s = 1 → 0 ≤ r → s + 2 ≤ r →
    ∃ (S : Finset ℤ) (Q : ↥S → Tube P.pinwheelCompletion δ),
      LongGrid F r W M (1 / x ^ 6) α (1 / x ^ 3) K J A ρ ξ D h γ S Q ∧
      Covers Q s r (x ^ 30) (B * x ^ 23) :=
  long_family pc pm pa pg sg nf pr

example :
    ∃ C > (0 : ℝ), ∀ {d : TransportDirection} {n : ℕ} {L δ : ℝ}
    (P : Packing (Fin n) L L), 0 ≤ L → 0 < δ → δ ≤ Real.pi / 8 →
    ∀ {s r U N e γ K J A ρ ξ D h k α : ℝ}
      (F : TransverseFlow (d.sectionVelocity
        (capVelocity P.pinwheelCompletion δ)) s) {Y : System},
    Compatible F Y U N e → 0 < e → 0 ≤ k → 0 < γ → γ ≤ 1 / 10 → 0 ≤ ξ →
    launchPrice K J A ρ γ ≤ D → ShortPrice K J A ρ D (3 * (k + 1)) N → 3 * k ≤ D →
    0 < h → δ ≤ h → e * U ≤ h * δ → 10 ≤ γ * (U / 2) → 3 ≤ h * (γ * (U / 2)) →
    e ≤ γ / 2 → C * N * e ≤ γ / 2 → (1 + γ) * (3 * U) * (k * e) ≤ 1 / 8 →
    α ≤ 1 → 36 * (1 + 12 * Real.pi) * α ≤ h →
    ∀ {p : Restart.Piece}, live Y r p → p.born + 2 ≤ r →
    ∀ z : Point, z.2 ∈ Icc p.born r →
      z.1 ∈ Icc (F.position z.2 p.left) (F.position z.2 p.right) →
      TraceFit P d δ (3 * U) α e z →
      ‖capField P.pinwheelCompletion δ (d.physical z)‖ ≤ k * e →
      ∃ Q, ShortTube F p.left p.right p.born r z.2 (reading P.pinwheelCompletion δ d z)
        K J A ρ ξ D h γ (e * U) k e Q :=
  launched_piece

example {M α : ℝ} (hm : 10 ≤ M) (pa : 0 < α) (sa : α ≤ 1 / 4) :
    ∃ C > (0 : ℝ), ∀ {d : TransportDirection} {n : ℕ} {L : ℝ}
    (P : Packing (Fin n) L L), 0 ≤ L →
    ∀ {δ e U : ℝ}, 0 < e → e ≤ 1 → 0 < δ → δ ≤ Real.pi / 8 → 0 < U → 3 * U ≤ 1 / e →
    let tile := P.pinwheelCompletion
    ∃ S : Set Point, MeasurableSet S ∧
      volume S ≤ ENNReal.ofReal (C * P.waste / (3 * U * e ^ 3)) ∧
      ∀ z ∈ Icc 0 L ×ˢ Icc 0 L, z ∉ S → transverseFlat P d M e α z →
      ∀ {k : ℝ}, (k + α) * e ≤ δ / 2 → (k + α) ^ 2 * e ≤ α →
        ‖capField tile δ (d.physical z)‖ ∈ Icc (3 * α * e) (k * e) →
        TraceFit P d δ (3 * U) α e z ∧
        ∀ {s r W β N K J A ρ ξ D h γ : ℝ} {I : Finset ℤ}
          {F : TransverseFlow (d.sectionVelocity (capVelocity tile δ)) s}
          {Y : System} {Q : ↥I → Tube tile δ},
          LongGrid F r W M e α β K J A ρ ξ D h γ I Q →
          Compatible F Y U N e → 3 * U + W + β ≤ M / e →
          Icc (z.2 - 10 * M / e) (z.2 + 10 * M / e) ⊆ Icc s r →
          ∀ {p : Restart.Piece} {b : ℝ}, live Y b p → z.2 ∈ Icc p.born b →
          z.1 ∈ Icc (F.position z.2 p.left) (F.position z.2 p.right) →
          ∀ {T : Tube tile δ}, ShortTube F p.left p.right p.born b z.2 (reading tile δ d z)
            K J A ρ ξ D h γ (e * U) k e T →
            -3 * U ≤ T.a ∧ T.b ≤ L + 3 * U ∧ ∀ i, Disjoint T.region (Q i).region :=
  grid_separation hm pa sa

example :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
      ∀ {δ U e N s r : ℝ}, 0 < δ → δ ≤ Real.pi / 8 → 0 < U → 0 < e → 0 < N →
      C * N * e ≤ 1 / 4 → s ≤ r →
      ∀ {d : TransportDirection} (F : TransverseFlow
        (d.sectionVelocity (capVelocity P.pinwheelCompletion δ)) s),
        ∃ (Y : Batch e N) (S : Finset Life), BoardSchedule F r U Y S :=
  board_schedule

example :
    ∃ C > (0 : ℝ), ∀ {M α : ℝ}, 10 ≤ M → 0 < α → α ≤ 1 / 4 →
    ∃ B > (0 : ℝ), ∀ (d : TransportDirection) {n : ℕ} {L δ : ℝ}
    (P : Packing (Fin n) L L),
    0 ≤ L → 0 < δ → δ ≤ Real.pi / 8 →
    ∀ {s r W β U N e γ K J A ρ ξ D h k Z : ℝ}, 0 < U → 0 < N → 0 < e → 0 ≤ k →
    0 < γ → γ ≤ 1 / 10 → 0 ≤ ξ → launchPrice K J A ρ γ ≤ D →
    ShortPrice K J A ρ D (3 * (k + 1)) N → 3 * k ≤ D →
    0 < h → δ ≤ h → e * U ≤ h * δ → 10 ≤ γ * (U / 2) → 3 ≤ h * (γ * (U / 2)) →
    e ≤ γ / 2 → C * N * e ≤ γ / 2 → (1 + γ) * (3 * U) * (k * e) ≤ 1 / 8 →
    36 * (1 + 12 * Real.pi) * α ≤ h → 3 * U ≤ 1 / e → 3 * U + W + β ≤ M / e →
    (k + α) * e ≤ δ / 2 → (k + α) ^ 2 * e ≤ α →
    s ≤ -(10 * M / e) → L + 10 * M / e ≤ r →
    ∀ {I : Finset ℤ} {Q : ↥I → Tube P.pinwheelCompletion δ}
      {F : TransverseFlow (d.sectionVelocity
        (capVelocity P.pinwheelCompletion δ)) s},
      LongGrid F r W M e α β K J A ρ ξ D h γ I Q → Covers Q s r L Z →
      ∃ X : Set Point, MeasurableSet X ∧ volume X ≤ ENNReal.ofReal
        (B * P.waste / (3 * U * e ^ 3)) ∧
        ∃ f : Family P d s r δ W M e α β U N k K J A ρ ξ D h γ Z,
          f.flow = F ∧ Anchored f (eligible P d M e α δ k X)
            (reading P.pinwheelCompletion δ d) ∧
          ∀ z, eligible P d M e α δ k X z → TraceFit P d δ (3 * U) α e z :=
  direction_family

example {n : ℕ} {L s r δ W M e α β U N k K J A ρ ξ D h γ Z : ℝ}
    {P : Packing (Fin n) L L} {d : TransportDirection}
    {f : Family P d s r δ W M e α β U N k K J A ρ ξ D h γ Z}
    {good : Point → Prop} {slope : Point → ℝ} (chosen : Anchored f good slope)
    (start : s ≤ -4) (stop : L + 5 ≤ r) (pn : 0 < N) (pe : 0 < e) :
    ∃ X : Set Point, MeasurableSet X ∧ volume X ≤
      ENNReal.ofReal (75 * ((diskArea 200).toReal * P.waste) / (N * e)) ∧
      ∀ R : ↥f.chosen → Work, (∀ i, Adjusted (f.short i) (R i)) →
      ∀ x ∈ Icc 0 L ×ˢ Icc 0 L, good x → x ∉ X →
        ∃ i, x.1 ∈ closedStrip (f.short i) x.2 ∧ x.2 ∈ Ioo (R i).first (R i).last :=
  Anchored.cover chosen start stop pn pe

open Joint in
example {n : ℕ} {L s r δ W M e α β U N k K J A ρ ξ D h γ Z : ℝ}
    {P : Packing (Fin n) L L}
    (f : ∀ j, Family P (Joint.axis j) s r δ W M e α β U N k K J A ρ ξ D h γ Z)
    {a ε E u μ : ℝ} (hl : 0 ≤ L) (hp : 0 < δ) (hs : δ ≤ Real.pi / 8)
    (pw : 0 < W) (pe : 0 < e) (pn : 0 < N) (nk : 0 ≤ k) (pad : 1 ≤ 3 * U)
    (nz : 0 ≤ Z) (pg : 0 < γ) (sg : γ ≤ 1 / 10) (start : s ≤ -4) (stop : L + 5 ≤ r)
    (scale : 0 < E) (low : P.waste / E ≤ coefficientAt a)
    (err : max (multiplier (1 - 5 * γ) γ u - 2) 0 * coefficientAt a +
      25 * (2 * (diskArea 200).toReal * coefficientAt a) * (k / N) ≤ ε)
    {R : Index f → Work} (near : ∀ i, Adjusted (windows f i) (R i))
    {η κ : ℝ} (ready : ∀ i, ∃ B H, (windows f i).Ready (R i) ρ η κ B H)
    (spans : ∀ ν : Index f → Measure ℝ,
      (∀ i, TimeMeasure ((windows f i).value (R i)) (R i).first (R i).last (ν i)) →
      six (windows f) R (long f) W μ ν / ENNReal.ofReal E ≤
        ENNReal.ofReal (2 * (P.waste / E) + ε) →
      ∀ d, SectionBound (shortSet (windows f) (long f) d) (windows f) R
        ((Z + 2 * (3 * U)) * (2 * k * e)) →
        BothSpans (windows f) R (long f) W μ ν d a ε E) :
    Samples P (windows f) R a ε E u :=
  Joint.samples f (spec := usual a) (a := a) (μ := μ) hl hp hs pw pe pn nk pad nz pg sg
    start stop scale low err near ready spans

example {K J A ρ ξ γ k N M α D h δ₀ C : ℝ}
    (pc : 0 < C) (pg : 0 < γ) (sg : γ ≤ 1 / 10) (nf : 0 ≤ ξ)
    (pn : 0 < N) (nk : 0 ≤ k) (dp : launchPrice K J A ρ γ ≤ D)
    (price : ShortPrice K J A ρ D (3 * (k + 1)) N) (scale : 3 * k ≤ D)
    (ph : 0 < h) (pd : 0 < δ₀) (pm : 10 ≤ M) (pa : 0 < α) (sa : α ≤ 1 / 4)
    (accuracy : 36 * (1 + 12 * Real.pi) * α ≤ h) :
    ∃ B Z : ℝ, 0 < B ∧ 0 < Z ∧ ∀ᶠ x : ℝ in atTop,
      ∀ δ : ℝ, 1 / x ^ 2 ≤ δ → δ ≤ 1 / x → 0 < δ ∧ δ ≤ δ₀ ∧ δ ≤ slopeCutoffAngle ∧
      ∀ {n : ℕ} (P : Packing (Fin n) (x ^ 30) (x ^ 30)), P.waste ≤ C * x ^ 18 →
        ∃ s r : ℝ, s ≤ -10 ∧ x ^ 30 + 10 ≤ r ∧
          ∃ f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z, Anchors f B :=
  common_scale pc pg sg nf pn nk dp price scale ph pd pm pa sa accuracy

example {a : ℝ} (tests : MatchedTests a) (ha : 0 < a) (hu : a < 1) :
    WindowSupply a :=
  MatchedTests.supply tests ha hu

example {a : ℝ} (tests : MatchedTests a) (ha : 0 < a) (hu : a < 1) :
    (fun k : ℕ => minimumWaste (k + a)) ~[atTop]
        (fun k => coefficientAt a * (k : ℝ) ^ (3 / 5 : ℝ)) ∧
    (fun k : ℕ => orientationWaste 4 (k + a)) ~[atTop]
        (fun k => coefficientAt a * (k : ℝ) ^ (3 / 5 : ℝ)) :=
  MatchedTests.asymptotic tests ha hu

example :
    ∃ C V Y : ℝ, 0 < C ∧ 0 < V ∧ 0 < Y ∧
    ∀ {n : ℕ} {L δ : ℝ} (P : Packing (Fin n) L L), 0 ≤ L → 0 < δ → δ ≤ Real.pi / 8 →
    ∀ {d : TransportDirection} {s r W M e α β K J A ρ ξ D h γ : ℝ}
      {F : TransverseFlow (d.sectionVelocity (capVelocity P.pinwheelCompletion δ)) s}
      {S : Finset ℤ} {Q : ↥S → Tube P.pinwheelCompletion δ} {R : ↥S → Work} {η κ : ℝ},
    LongGrid F r W M e α β K J A ρ ξ D h γ S Q → 0 < W → γ ≤ 1 / 10 →
    0 < K → 0 < D → (D + Y) * β < δ →
    (∀ i, ∃ B H, (Q i).Ready (R i) ρ η κ B H) →
    let g := magnitude P.pinwheelCompletion δ d
    let cost := (2 * W + 2) * C * ((diskArea 200).toReal * P.waste)
    movingError W Q R g F.position ≤ ENNReal.ofReal cost ∧
    straightError W Q R g ≤ ENNReal.ofReal cost + ENNReal.ofReal (V * P.waste ^ 2) :=
  two_approximations

example :
    ∃ C G T : ℝ, 0 < C ∧ 0 < G ∧ 0 < T ∧
    ∀ {n : ℕ} {L δ : ℝ} (P : Packing (Fin n) L L),
    0 ≤ L → 0 < δ → δ ≤ slopeCutoffAngle →
    ∀ {d : TransportDirection} {s r W M e α β U N k K J A ρ ξ D h γ Z η κ : ℝ}
      (f : Family P d s r δ W M e α β U N k K J A ρ ξ D h γ Z),
    6 ≤ U → 0 < e → 0 < N → 0 ≤ k → 0 < α → 0 ≤ ξ → γ ≤ 1 / 10 →
    3 * U * (k * e) ≤ 1 / 2 → tiltLimit T N k α U e ≤ δ / 2 →
    2 * Real.pi * (3 * U) * (tiltLimit T N k α U e + k * e) ≤ 1 →
    ∀ {X : Set Point}, Anchored f (eligible P d M e α δ k X)
        (reading P.pinwheelCompletion δ d) →
      (∀ z, eligible P d M e α δ k X z → TraceFit P d δ (3 * U) α e z) →
    ∀ R : ↥f.chosen → Work, (∀ i, ∃ B H, (f.short i).Ready (R i) ρ η κ B H) →
      ComparisonBounds f R C G :=
  short_comparison

example :
    ∃ C G V H : ℝ, 0 < C ∧ 0 < G ∧ 0 < V ∧ 0 < H ∧
    ∀ {K α N k D γ ξ : ℝ}, 0 < K → 0 < α → 0 < N → 0 ≤ k → 0 < D →
      γ ≤ 1 / 10 → 0 ≤ ξ →
    ∀ᶠ x : ℝ in atTop, ∀ {n : ℕ} {L δ : ℝ} {P : Packing (Fin n) L L},
      0 ≤ L → 1 / x ^ 2 ≤ δ → δ ≤ slopeCutoffAngle →
    ∀ {s r M J A ρ h Z B : ℝ}
      {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z}, Anchors f B →
    ∀ R : Joint.Index f → Work, (∃ η κ, ∀ i, ∃ B H, (Joint.windows f i).Ready (R i) ρ η κ B H) →
      Approximations f R C G V H :=
  matched_approximations

open Joint in
example {M ε C V τ ξ γ : ℝ} (pm : 0 < M) (pe : 0 < ε)
    (pc : 0 < C) (pv : 0 < V) (pt : 0 < τ)
    (nf : 0 ≤ ξ) (fee : 2 * ξ * (diskArea 200).toReal * M ≤ ε / 8)
    (sg : γ ≤ 1 / 10) {Z : ℝ} (nz : 0 ≤ Z) :
    ∀ᶠ x : ℝ in atTop,
    ∀ {n : ℕ} {δ : ℝ} {P : Packing (Fin n) (x ^ 30) (x ^ 30)},
      0 < δ → δ ≤ Real.pi / 8 → P.waste ≤ M * x ^ 18 →
    ∀ {s r m α N k K J A ρ D h G H : ℝ}
      {f : Matched P x s r δ m α N k K J A ρ ξ D h γ Z}
      {R : Index f → Work} {ν : Index f → Measure ℝ}, s ≤ -4 → x ^ 30 + 5 ≤ r →
      (∀ i, Adjusted (windows f i) (R i)) → Approximations f R C G V H →
      six (windows f) R (long f) (x ^ 2) (1 / x ^ 7) ν / ENNReal.ofReal (x ^ 18) ≤
        ENNReal.ofReal (2 * M + ε) →
      ∀ d,
      let b := normalized (x ^ 18) (baseCost (windows f) R (long f) (x ^ 2) (1 / x ^ 7) d)
      b ≤ 2 * M + ε ∧ ∀ E : Set ℝ, volume E ≤ ENNReal.ofReal (fraction M ε * x ^ 30) →
        ∃ y ∈ Icc 0 (x ^ 30), y ∉ E ∧ excess (magnitude P.pinwheelCompletion δ d)
          ((b / 2 + ε / 2) / x ^ 12) (x ^ 30) y ≤ ENNReal.ofReal (τ * x ^ 12) :=
  capped_sections pm pe pc pv pt nf fee sg nz

example {f g w : ℝ → ℝ} {S : Set ℝ} {x a b T η ε σ h : ℝ}
    (r : SampleLine f g w S x a b T η ε σ)
    (px : 0 < x) (ph : 0 < η) (small : |h| ≤ x ^ 21) {q : ℝ → ℝ≥0∞} (mq : Measurable q) :
    (∫⁻ t in S, q (signShift f h t)) ≤ ∫⁻ t, q t :=
  SampleLine.shift_integral r px ph small mq

open Joint in
example {a M ε σ C V : ℝ} (ha : 0 < a) (hu : a < 1)
    (hm : 1 ≤ M) (pe : 0 < ε) (ps : 0 < σ) (pc : 0 < C) (pv : 0 < V) :
    ∃ T η : ℝ, 0 < T ∧ 0 < η ∧ η ≤ 1 ∧
    ∀ {ξ γ Z : ℝ}, 0 ≤ ξ → 2 * ξ * (diskArea 200).toReal * M ≤ ε / 8 →
      γ ≤ 1 / 10 → 0 ≤ Z → ∀ᶠ x : ℝ in atTop,
    ∀ {n l : ℕ} {δ : ℝ} {P : Packing (Fin n) (x ^ 30) (x ^ 30)},
      (∃ r ∈ Icc (a / 2) a, x ^ 30 = (l : ℝ) + r) → 1 / x ^ 2 ≤ δ →
      δ ≤ slopeCutoffAngle → P.waste ≤ M * x ^ 18 →
    ∀ {s r m α N k K J A ρ D h G H : ℝ}
      {f : Matched P x s r δ m α N k K J A ρ ξ D h γ Z}
      {R : Index f → Work} {ν : Index f → Measure ℝ}, s ≤ -4 → x ^ 30 + 5 ≤ r →
      (∀ i, Adjusted (windows f i) (R i)) → Approximations f R C G V H →
      six (windows f) R (long f) (x ^ 2) (1 / x ^ 7) ν / ENNReal.ofReal (x ^ 18) ≤
        ENNReal.ofReal (2 * M + ε) →
      ∀ {p : ℝ}, |p| ≤ x ^ 12 → ∀ d,
      let b := normalized (x ^ 18) (baseCost (windows f) R (long f) (x ^ 2) (1 / x ^ 7) d)
      b ≤ 2 * M + ε ∧ ∀ E : Set ℝ, volume E ≤ ENNReal.ofReal (fraction M ε / 8 * x ^ 30) →
      ∃ y ∈ Icc 0 (x ^ 30), y ∉ E ∧ ∃ w : ℝ → ℝ,
      ∀ U : Set ℝ, MeasurableSet U → volume U ≤ ENNReal.ofReal (x ^ 23 / 2) →
      ∃ S : Set ℝ, Disjoint S U ∧
        SampleLine (traceLine P.pinwheelCompletion δ d y)
          (fun t => magnitude P.pinwheelCompletion δ d (y,t)) w S x a b T η ε σ ∧
        Increments P.pinwheelCompletion δ d y p x S :=
  phase_lines ha hu hm pe ps pc pv

open Real in
example {I : Set ℝ} (mi : MeasurableSet I) {u v : ℝ → ℝ}
    {right : Bool} {H E C z : ℝ}
    (iu : IntegrableOn (fun t => (cos (u t))⁻¹ - 1) I)
    (iv : IntegrableOn (fun t => (cos (v t))⁻¹ - 1) I)
    (nh : 0 ≤ H) (sh : H ≤ 1 / 2)
    (angles : ∀ t ∈ I, u t ∈ Icc 0 H ∧ v t ∈ Icc 0 H)
    (phase : 4 * integerDistance (directed right (∫ t in I, (cos (v t))⁻¹ - 1) -
      directed right (∫ t in I, (cos (u t))⁻¹ - 1) - directed right z) ≤ E)
    (nz : 0 ≤ z) (cap : z ≤ C) (sc : C ≤ 1 / 4) (ne : 0 ≤ E) (se : E ≤ 1 / 2) :
    ENNReal.ofReal z ≤ (∫⁻ t in I, ENNReal.ofReal (rise (u t) (v t))) +
      ENNReal.ofReal (E / 4) + ENNReal.ofReal (4 * C * H) *
        ∫⁻ t in I, ENNReal.ofReal |v t - u t| :=
  wrap_integral mi iu iv nh sh angles phase nz cap sc ne se

open Joint in
example {a M ε σ C V : ℝ} (ha : 0 < a) (hu : a < 1)
    (hm : 1 ≤ M) (pe : 0 < ε) (ps : 0 < σ) (pc : 0 < C) (pv : 0 < V) :
    ∃ T η b₀ : ℝ, 0 < b₀ ∧ 0 < T ∧ 0 < η ∧ η ≤ 1 ∧
    ∀ {m α m' α' : ℝ}, 0 < m → 0 < α → 0 < m' → 0 < α' →
    ∀ {ξ γ Z K D : ℝ}, 0 ≤ ξ → 2 * ξ * (diskArea 200).toReal * M ≤ ε / 8 →
      γ ≤ 1 / 10 → 0 ≤ Z → 0 < K → 0 < D → ∀ᶠ x : ℝ in atTop,
    ∀ {n l : ℕ} {δ : ℝ} {P : Packing (Fin n) (x ^ 30) (x ^ 30)},
      (∃ r ∈ Icc (a / 2) a, x ^ 30 = (l : ℝ) + r) → 1 / x ^ 2 ≤ δ →
      δ ≤ slopeCutoffAngle → P.waste ≤ M * x ^ 18 →
    ∀ {s r N k J A ρ h G H : ℝ}
      {f : Matched P x s r δ m α N k K J A ρ ξ D h γ Z}
      {R : Index f → Work} {ν : Index f → Measure ℝ}, s ≤ -10 → x ^ 30 + 10 ≤ r →
      (∀ i, Adjusted (windows f i) (R i)) → Approximations f R C G V H →
      (∃ l m, ∀ i, ∃ B H, (windows f i).Ready (R i) ρ l m B H) →
      six (windows f) R (long f) (x ^ 2) (1 / x ^ 7) ν / ENNReal.ofReal (x ^ 18) ≤
        ENNReal.ofReal (2 * M + ε) →
      ∀ {p : ℝ}, 0 < p → p ≤ x ^ 12 → ∀ j,
      let d := across (axis j)
      let b := normalized (x ^ 18) (baseCost (windows f) R (long f) (x ^ 2) (1 / x ^ 7) d)
      b ≤ 2 * M + ε ∧ ∃ y w cost S G,
        ComparisonLine (f j) (traceLine P.pinwheelCompletion δ d y)
          (fun t => magnitude P.pinwheelCompletion δ d (y,t)) w cost S G
          x y a b T η ε (2 * σ) p (b₀ / x ^ 6) ∧
        (∫⁻ t, ENNReal.ofReal (windowDensity P.pinwheelCompletion (d.physical (y,t)))) ≤ 1 ∧
        (∀ i, ((f j).large i).clipped (R ⟨j,.inl i⟩) y ≤ 1 / x ^ 7) ∧
        FlatPaths (f j) G y p m α ∧ FlatPaths (f j) G y p m' α' :=
  comparison_pairs ha hu hm pe ps pc pv

example {B t ζ : ℝ} (nb : 0 ≤ B) (pt : 0 < t) (st : t ≤ 1 / 2) (pz : 0 < ζ) :
    ∃ m : ℝ, 10 ≤ m ∧ ∀ᶠ x : ℝ in atTop, JointSlab B m t ζ x :=
  joint_slab nb pt st pz

open Joint in
example {B m t ζ x : ℝ} (good : JointSlab B m t ζ x)
    {n : ℕ} {L s r δ M α N k K J A ρ ξ D h γ Z : ℝ}
    {P : Packing (Fin n) L L} {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z}
    {j : Bool} {p y a b T η ε σ : ℝ} {u g w cost : ℝ → ℝ} {S G : Set ℝ}
    (c : ComparisonLine (f j) u g w cost S G x y a b T η ε σ p (B / x ^ 6))
    (right : Bool) (flat : FlatPaths (f j) G y p m (t / 3)) (nt : 0 ≤ t)
    (cut : 1 / x ^ 2 ≤ δ) (sg : γ ≤ 1 / 10) (nf : 0 ≤ ξ)
    {C d : ℝ} (pd : 0 < d) (step : p * ((b / 2 + ε) / x ^ 12) ≤ C)
    (sc : C ≤ 1 / 4) (se : phaseFee x (B / x ^ 6) ≤ 1 / 2)
    (start : s ≤ -10) (stop : L + 10 ≤ r)
    {R : Index f → Work} {V F V' F' : ℝ}
    (adj : ∀ i, Adjusted (windows f i) (R i)) (approx : Approximations f R V F V' F')
    (work : ∃ η κ, ∀ i, ∃ B H, (windows f i).Ready (R i) ρ η κ B H)
    (low : ∀ i, ((f j).large i).clipped (R ⟨j, .inl i⟩) y ≤ 1 / x ^ 7) :
    let peak := peakOn (windows f) R (long f) (x ^ 2) (1 / x ^ 7)
      (across (axis j)) (min y (remote L right)) (max y (remote L right))
    peak ≠ ∞ →
    ENNReal.ofReal p * ENNReal.ofReal (2 * (1 - a) - 5 * σ) ≤
      pathBudget x p C d t B ζ η σ ξ P.waste V peak
        (pathMass (f j) G u y p right (jumpPart (t * (1 / x ^ 6)))) :=
  energy_budget good (f := f) (j := j) c right flat nt cut sg nf pd step sc se start stop adj approx work low

open Joint in
example {x B C F t rate U : ℝ}
    {n : ℕ} {L s r δ M α N k K J A ρ ξ D h γ Z : ℝ}
    {P : Packing (Fin n) L L} {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z}
    {j : Bool} {p y a b T η ε σ : ℝ} {u g w cost : ℝ → ℝ} {S G : Set ℝ}
    (c : ComparisonLine (f j) u g w cost S G x y a b T η ε σ p (B / x ^ 6))
    (right : Bool) (flat : FlatPaths (f j) G y p M α)
    (cap : B ≤ k) (cut : 3 * α ≤ 2 * t) (pt : 0 < t)
    (nr : 0 ≤ rate) (price : comparisonSlack F N α (x ^ 2) ξ (1 / x ^ 6) ≤
      rate * (t * (1 / x ^ 6)))
    (pg : 0 < γ) (sg : γ ≤ 1 / 10) (nc : 0 ≤ C)
    (start : s ≤ -10) (stop : L + 10 ≤ r)
    {R : Index f → Work} {V V' : ℝ} (covers : Guaranteed f U)
    (adj : ∀ i, Adjusted (windows f i) (R i)) (approx : Approximations f R V F V' C)
    (work : ∃ η κ, ∀ i, ∃ B H, (windows f i).Ready (R i) ρ η κ B H)
    (fin : ∀ i, (windows f i).total (R i) ≠ ∞)
    {ν : Index f → Measure ℝ}
    (law : ∀ i, TimeMeasure ((windows f i).value (R i)) (R i).first (R i).last (ν i))
    (bound : SectionBound (shortSet (windows f) (long f) (across (axis j))) (windows f) R
      ((Z * x ^ 23 + 2 * (3 * x ^ 2)) * (2 * k * (1 / x ^ 6)))) :
    let mass := returnOn (windows f) R (long f) ν
      (across (axis j)) (min y (remote L right)) (max y (remote L right))
    2 * pathMass (f j) G u y p right (jumpPart (t * (1 / x ^ 6))) ≤
      jumpBudget x p B T η σ Z k δ C U rate P.waste mass :=
  jump_budget (f := f) (j := j) c right flat cap cut pt nr price pg sg nc start stop covers adj approx work fin law bound

example {a : ℝ} (ha : 0 < a) (hu : a < 1) : MatchedTests a :=
  matched_tests ha hu

example {f : ℝ → ℝ} {l r μ A h : ℝ}
    (cf : Continuous f) (out : ∀ x, x ≤ l ∨ r ≤ x → f x = 0)
    (ph : 0 < h) (ha : h ≤ A) (lt : A < μ)
    (paid : eVariationOn (fun t => min (f t) μ) univ ≤ ENNReal.ofReal (2 * A))
    (hit : ∃ x, h ≤ f x) :
    ∃ u v, u ≤ v ∧ h ≤ f u ∧ h ≤ f v ∧
      (∀ t ∈ Icc u v, 2 * h - A ≤ f t ∧ f t ≤ A) ∧
      (∀ t ∉ Icc u v, f t < h) :=
  principal_interval cf out ph ha lt paid hit

example {n : ℕ} {L δ ρ η κ B H : ℝ}
    {P : Packing (Fin n) L L} {Q : Tube P.pinwheelCompletion δ} {R : Work}
    (hl : 0 ≤ L) (hp : 0 < δ) (hs : δ ≤ Real.pi / 8)
    (ready : Q.Ready R ρ η κ B H) (flat : Q.slope = 0) (id' : Q.transform = id)
    {a τ ε d μ : ℝ} (pd : 0 < d) (nt : 0 ≤ τ) (lt : τ < a) (ne : 0 ≤ ε)
    (cutoff : (a + ε) * d < μ)
    (paid : eVariationOn (fun t => min (Q.clipped R t) μ) univ ≤
      ENNReal.ofReal (2 * ((a + ε) * d)))
    (hit : ∃ x, (a - τ) * d ≤ Q.clipped R x) :
    ∃ u v, u ≤ v ∧ (a - τ) * d ≤ Q.clipped R u ∧ (a - τ) * d ≤ Q.clipped R v ∧
      (∀ t ∈ Icc u v, (a - 2 * τ - ε) * d ≤ Q.clipped R t ∧ Q.clipped R t ≤ (a + ε) * d) ∧
      (∀ t ∉ Icc u v, Q.clipped R t < (a - τ) * d) :=
  long_interval hl hp hs ready flat id' pd nt lt ne cutoff paid hit

open WastedSpace.SharpWaste.ThreeAngles Real
open scoped Topology

example {r σ Bv Bh Th Tv Nv Nh : ℝ}
    (hr : r < 1) (pos : 0 < σ)
    (bv : 0 ≤ Bv) (bh : 0 ≤ Bh) (th : 0 ≤ Th)
    (tv : 0 ≤ Tv) (nv : 0 ≤ Nv) (nh : 0 ≤ Nh)
    (pv : 8 * (1 - r) * σ ≤ (Bv / 2) ^ 2 * Th)
    (ph : 8 * (1 - r) * σ ≤ (Bh / 2) ^ 2 * Tv)
    (jv : 16 * (1 - r) ≤ Bv / 2 * σ * Nv)
    (jh : 16 * (1 - r) ≤ Bh / 2 * σ * Nh)
    (total : Bv + Bh + Th + Tv + Nv + Nh ≤ 2 * coefficientAt r) :
    let a := optimizer r
    Bv = 2 * a ∧ Bh = 2 * a ∧ Th = 2 * a / 3 ∧ Tv = 2 * a / 3 ∧
    Nv = 2 * a / 3 ∧ Nh = 2 * a / 3 ∧ σ = √(2 * a) :=
  SharpWaste.ThreeAngles.coefficients hr pos bv bh th tv nv nh pv ph jv jh total

example {a M lo hi H : ℝ} (ha : 0 < a) (hu : a < 1)
    (hm : 1 ≤ M) (pl : 0 < lo) : SpanFamilies a (testsFor M lo hi H) :=
  SharpWaste.ThreeAngles.separate_families ha hu hm pl

example {r lo η : ℝ} (hr : 0 < r) (hu : r < 1)
    (pl : 0 < lo) (pe : 0 < η) (hi H : ℝ) :
    ∀ᶠ ε in 𝓝[>] (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let E := L ^ (3 / 5 : ℝ)
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.waste ≤ (coefficientAt r + ε) * E →
      ∃ (δ : ℝ) (ι : Type) (_ : Fintype ι) (Q : ι → Tube P.pinwheelCompletion δ)
        (R : ι → Work) (long : ι → Bool) (W μ : ℝ) (ν : ι → Measure ℝ),
        Parallel Q ∧ (∀ i, TimeMeasure ((Q i).value (R i)) (R i).first (R i).last (ν i)) ∧
        (∃ m s K e, Selection Q R long L m s W K e) ∧
        six Q R long W μ ν / ENNReal.ofReal E ≤ ENNReal.ofReal (2 * (P.waste / E) + ε) ∧
        ∀ d ∈ Icc lo hi, HighAt P H d →
          balanced Q R long W μ ν r η d E ∧
          ∃ i, |(P.tile i).inclination * (L ^ (1 / 5 : ℝ)) ^ 2 - optimizer r| < η :=
  SharpWaste.ThreeAngles.sharp_charges hr hu pl pe hi H

example {r η : ℝ} (hr : 0 < r) (hu : r < 1) (pe : 0 < η) :
    ∃ ε > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let v := L ^ (1 / 5 : ℝ)
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + ε) * L ^ (3 / 5 : ℝ) →
        ∃ i j z, (P.tile i).inclination < (P.tile j).inclination ∧
          (P.tile j).inclination < (P.tile z).inclination ∧
          (∀ q, orientation (P.tile q).angle = orientation (P.tile i).angle ∨
            orientation (P.tile q).angle = orientation (P.tile j).angle ∨
            orientation (P.tile q).angle = orientation (P.tile z).angle) ∧
          (P.tile i).inclination * v ^ 2 < η ∧
          |(P.tile j).inclination * v ^ 2 - optimizer r| < η ∧
          |(P.tile z).inclination * v - √(2 * optimizer r)| < η :=
  three_orientation_sharp_tilts hr hu pe

example {r η : ℝ} (hr : 0 < r) (hu : r < 1) (pe : 0 < η) :
    ∃ ε > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + ε) * L ^ (3 / 5 : ℝ) →
        ∃ i, (∀ j, (P.tile j).inclination ≤ (P.tile i).inclination) ∧
          |(P.tile i).inclination * L ^ (1 / 5 : ℝ) - √(2 * optimizer r)| < η :=
  three_orientation_high_tilt hr hu pe

open Typical

example {c : ℝ → ℝ} {a L E : ℝ} (h : Excess c a L E) (S : Set ℝ) :
    (∫⁻ y in S, ENNReal.ofReal (c y)) ≤ ENNReal.ofReal a * volume S + ENNReal.ofReal (E * L) :=
  h.control S

example {r u v τ q η : ℝ} (hr : 0 < r) (hu : r < 1)
    (pu : 0 < u) (pv : 0 < v) (pt : 0 < τ) (pq : 0 < q) (pη : 0 < η)
    (tiny : 9 * u < optimizer r)
    (gap : u * (2 * optimizer r / 3) * √(2 * optimizer r) < 8 * v) :
    ∃ ε > (0 : ℝ), ε ≤ 1 ∧ ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let x := rootScale L
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + ε) * L ^ (3 / 5 : ℝ) →
        ∃ δ, 0 < δ ∧ δ ≤ Real.pi / 8 ∧
          Separated P.pinwheelCompletion δ x (optimizer r) u η ∧
          Budget P δ ε (fun j _ _ _ bill =>
            Lines P.pinwheelCompletion δ j x (optimizer r) r u v τ q bill) :=
  principal_profiles hr hu pu pv pt pq pη tiny gap

example {α g : ℝ → ℝ} {x a Q ε : ℝ} (h : Matches α g x a Q ε) :
    ∃ l s, 0 ≤ l ∧ l < s ∧ s ≤ x ^ 30 ∧ |(s - l) / x ^ 24 - Q / a ^ 2| ≤ ε ∧
      ∀ z ∈ ({α,g} : Set (ℝ → ℝ)), ENNReal.ofReal (Q - ε) ≤ traceEnergy z ∧
        traceEnergy z ≤ ENNReal.ofReal (Q + ε) ∧
        (∫⁻ t, ENNReal.ofReal ((z t - block (Icc l s) (a / x ^ 12) t) ^ 2)) ≤ ENNReal.ofReal ε ∧
        ∀ ρ > (0 : ℝ), (∫⁻ t in {t | ρ ≤ |z t * x ^ 12 - a|}, ENNReal.ofReal (z t ^ 2)) ≤
          ENNReal.ofReal ((1 + a / ρ) * ε) := by
  obtain ⟨l,s,hl,ls,hs,len,tiles,smooth⟩ := h
  refine ⟨l,s,hl,ls,hs,len,?_⟩
  simp only [mem_insert_iff,mem_singleton_iff]
  rintro z (rfl|rfl)
  · exact tiles
  exact smooth

example {r ε : ℝ} (hr : 0 < r)
    (hu : r < 1) (pe : 0 < ε) :
    ∃ σ > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let x := rootScale L
      let a := optimizer r
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + σ) * L ^ (3 / 5 : ℝ) →
        ∃ δ, 0 < δ ∧ δ ≤ Real.pi / 8 ∧ ∀ j : TransportDirection,
        ∃ X : Set ℝ, MeasurableSet X ∧ volume X ≤ ENNReal.ofReal (ε * L) ∧
          ∀ y ∈ Icc 0 L, y ∉ X →
            Matches (fun t => raw P.tile (j.physical (y,t)))
              (fun t => magnitude P.pinwheelCompletion δ j (y,t)) x a (2 * (1 - r)) ε :=
  three_orientation_principal_intervals hr hu pe

example {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    coefficientAt r ≤ liminf (Gap.ratio r) atTop :=
  Gap.lower_limit hr hu

example {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    Gap.StrictGap r ↔ ¬ Gap.SharpSequence r :=
  Gap.strict_iff_no_sequence hr hu

example {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    Gap.StrictGap r ↔ ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let E := L ^ (3 / 5 : ℝ)
      let extra := (orientationPackingNumber 4 L : ℝ) - orientationPackingNumber 3 L
      c * E ≤ extra ∧ extra ≤ 1800 * E :=
  Gap.strict_iff_count_gain hr hu

example {r : ℝ} (hr : 0 < r) :
    Gap.StrictGap r ↔ ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let E := L ^ (3 / 5 : ℝ)
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.waste ≤ (coefficientAt r + c) * E →
        ∀ S : Finset Real.Angle, S.card ≤ 3 → c * E ≤ (Gap.outsideSet P S).card :=
  Gap.strict_iff_many_outside hr

example {r : ℝ} (gap : Gap.StrictGap r) (hr : 0 < r) :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let E := L ^ (3 / 5 : ℝ)
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.waste ≤ (coefficientAt r + c) * E →
        ∀ S : Finset Real.Angle, S.card ≤ 4 → (∀ i, orientation (P.tile i).angle ∈ S) →
          ∀ θ ∈ S, c * E ≤ Gap.orientationCount P θ :=
  gap.each_orientation hr

example {r : ℝ} (hr : 0 < r) (hu : r < 1) : ¬ Gap.SharpSequence r :=
  Gap.no_sharp_sequence hr hu

example {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    coefficientAt r < liminf (Gap.ratio r) atTop :=
  Gap.strict_gap hr hu

example {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    ∃ c > (1 : ℝ), ∀ᶠ k : ℕ in atTop, c * minimumWaste (k + r) ≤ orientationWaste 3 (k + r) :=
  Gap.strict_comparison hr hu

example {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let E := L ^ (3 / 5 : ℝ)
      let extra := (orientationPackingNumber 4 L : ℝ) - orientationPackingNumber 3 L
      c * E ≤ extra ∧ extra ≤ 1800 * E :=
  Gap.count_gain hr hu

example {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let E := L ^ (3 / 5 : ℝ)
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.waste ≤ (coefficientAt r + c) * E →
        ∀ S : Finset Real.Angle, S.card ≤ 3 → c * E ≤ (Gap.outsideSet P S).card :=
  Gap.many_outside hr hu

example {r : ℝ} (hr : 0 < r) (hu : r < 1) :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let E := L ^ (3 / 5 : ℝ)
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.waste ≤ (coefficientAt r + c) * E →
        ∀ S : Finset Real.Angle, S.card ≤ 4 → (∀ i, orientation (P.tile i).angle ∈ S) →
          ∀ θ ∈ S, c * E ≤ Gap.orientationCount P θ :=
  (Gap.strict_gap hr hu).each_orientation hr

example (x y j k A C B D : ℂ) :
    Gap.corners x y j k A A C C B B D D - (y - x) * (k - j) =
      (C - A) * (D - B) :=
  Gap.four_corners x y j k A C B D

example (γ : ℝ) (h : Real.cos γ ≠ 0) :
    Real.sin γ * Real.tan γ - (1 / Real.cos γ - 1) = 1 - Real.cos γ :=
  Gap.high_speed γ h

example {a b l : ℝ} (pl : 0 < l) (room : a + l ≤ b)
    (f : ℝ → ℝ) (hf : Integrable f)
    (he : Integrable (fun x => |f x - (Ico a b).indicator (fun _ => (1 : ℝ)) x|)) :
    2 * l - 4 * (∫ x, |f x - (Ico a b).indicator (fun _ => (1 : ℝ)) x|) ≤
      ∫ x, |f x - f (x - l)| :=
  Gap.long_difference pl room f hf he

example {r u v τ q η b : ℝ} (hr : 0 < r) (hu : r < 1)
    (pu : 0 < u) (pv : 0 < v) (pt : 0 < τ) (pq : 0 < q) (pη : 0 < η)
    (tiny : 9 * u < optimizer r)
    (gap : u * (2 * optimizer r / 3) * √(2 * optimizer r) < 8 * v)
    (pb : 0 < b) (sb : 4 * b ≤ √(2 * optimizer r) / 2) :
    ∃ ε > (0 : ℝ), ε ≤ 1 ∧ ε ≤ η ∧ ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let x := rootScale L
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + ε) * L ^ (3 / 5 : ℝ) →
        ∃ δ, 0 < δ ∧ δ ≤ Real.pi / 8 ∧
          Separated P.pinwheelCompletion δ x (optimizer r) u η ∧
          ∃ z : Fin n, let d := (P.tile z).inclination * L ^ (1 / 5 : ℝ)
          d ∈ Icc (√(2 * optimizer r) / 2) (2 * √(2 * optimizer r)) ∧
          HighAt P (2 * optimizer r) d ∧
          ∃ ζ ∈ Ioc 0 η, Typical.Bundle (Gap.priced b) P δ ε r ζ d (fun j _ _ _ bill =>
            Lines P.pinwheelCompletion δ j x (optimizer r) r u v τ q bill) :=
  Gap.shared_profiles hr hu pu pv pt pq pη tiny gap pb sb

example {r b ε : ℝ} (hr : 0 < r) (hu : r < 1)
    (pb : 0 < b) (sb : 4 * b ≤ √(2 * optimizer r) / 2)
    (pe : 0 < ε) (se : ε ≤ 1 / 64) :
    ∃ σ > (0 : ℝ), σ ≤ ε ∧ ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let x := rootScale L
      let a := optimizer r
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + σ) * L ^ (3 / 5 : ℝ) →
        ∃ δ, 0 < δ ∧ δ ≤ Real.pi / 8 ∧ Gap.Cuts P δ x a r ε ∧
          ∃ z : Fin n, let d := (P.tile z).inclination * L ^ (1 / 5 : ℝ)
          d ∈ Icc (√(2 * a) / 2) (2 * √(2 * a)) ∧ HighAt P (2 * a) d ∧
          ∃ ζ ∈ Ioc 0 ε, ∃ u v τ : ℝ, u ≤ a ∧
            Typical.Bundle (Gap.priced b) P δ σ r ζ d (fun j _ _ _ bill =>
            Lines P.pinwheelCompletion δ j x a r u v τ (ε / 5) bill) :=
  Gap.common_sections hr hu pb sb pe se

example {r b ε B : ℝ} (hr : 0 < r) (hu : r < 1)
    (pb : 0 < b) (sb : 4 * b ≤ √(2 * optimizer r) / 2)
    (pB : 0 < B) (pe : 0 < ε) (se : ε ≤ 1 / 64) :
    ∃ σ > (0 : ℝ), σ ≤ ε ∧ ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let x := rootScale L
      let a := optimizer r
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + σ) * L ^ (3 / 5 : ℝ) →
        ∃ δ, 0 < δ ∧ δ ≤ Real.pi / 8 ∧ Gap.Buffered P δ x a r ε B ∧
          ∃ z : Fin n, let d := (P.tile z).inclination * L ^ (1 / 5 : ℝ)
          d ∈ Icc (√(2 * a) / 2) (2 * √(2 * a)) ∧ HighAt P (2 * a) d ∧
          ∃ ζ ∈ Ioc 0 ε, ∃ u v τ : ℝ, u ≤ a ∧
            Typical.Bundle (Gap.priced b) P δ σ r ζ d (fun j _ _ _ bill =>
            Lines P.pinwheelCompletion δ j x a r u v τ (ε / 5) bill) :=
  Gap.buffered_sections hr hu pb sb pB pe se

example {r b B ε : ℝ} (hr : 0 < r) (hu : r < 1)
    (pb : 0 < b) (sb : 4 * b ≤ √(2 * optimizer r) / 2)
    (pB : 0 < B) (pe : 0 < ε) :
    ∃ σ > (0 : ℝ), σ ≤ ε ∧ ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let x := rootScale L
      let a := optimizer r
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + σ) * L ^ (3 / 5 : ℝ) →
        ∃ δ γ σ' : ℝ, ∃ positive : Bool, 0 < δ ∧ δ ≤ slopeCutoffAngle ∧
          0 < γ ∧ σ' ∈ Ioc 0 ε ∧ Gap.ClockBoard P δ γ x a r b B σ' ε positive :=
  Gap.signed_width_law hr hu pb sb pB pe

example {r b B τ t : ℝ} (hr : 0 < r) (hu : r < 1)
    (pb : 0 < b) (sb : 4 * b ≤ √(2 * optimizer r) / 2)
    (pB : 0 < B) (pt : 0 < t) (pτ : 0 < τ) :
    ∃ σ > (0 : ℝ), σ ≤ τ ∧ ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let x := rootScale L
      let a := optimizer r
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + σ) * L ^ (3 / 5 : ℝ) →
        ∃ δ γ σ' ε : ℝ, ∃ positive : Bool, 0 < δ ∧ δ ≤ slopeCutoffAngle ∧
          0 < γ ∧ σ' ∈ Ioc 0 ε ∧ ε ∈ Ioc 0 τ ∧ Gap.ClockBoard P δ γ x a r b B σ' ε positive ∧
          ∃ h ∈ Ioc 0 (x ^ 12), ∃ y l u z i j,
            Gap.ClockSection P δ γ x a r σ' B h ε positive .vertical y l u ∧
            Gap.ClockSection P δ γ x a r σ' B h ε positive .horizontal z i j ∧
            (z + L / 8 ≤ l ∨ u + L / 8 ≤ z) ∧
            Gap.ShortSpans P δ γ x y l u t τ .vertical ∧
            Gap.ShortSpans P δ γ x z i j t τ .horizontal :=
  Gap.short_principal_spans hr hu pb sb pB pt pτ

example {r B ε : ℝ} (hr : 0 < r) (hu : r < 1) (pB : 0 < B) (pe : 0 < ε) :
    ∃ σ ∈ Ioc 0 ε, ∃ q ∈ Ioc 0 ε, ∃ η ∈ Ioc 0 (ε / 18), ∃ τ ∈ Ioc 0 ε,
      ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let x := rootScale L
      let a := optimizer r
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + σ) * L ^ (3 / 5 : ℝ) →
        ∃ δ p σ' e : ℝ, ∃ positive : Bool, 0 < δ ∧ δ ≤ slopeCutoffAngle ∧
          0 < p ∧ σ' ∈ Ioc 0 e ∧ e ∈ Ioc 0 ε ∧ Gap.ClockBoard P δ p x a r q B σ' e positive ∧
          ∃ h ∈ Ioc 0 (x ^ 12), ∃ y l u z i j,
            Gap.ClockSection P δ p x a r σ' B h e positive .vertical y l u ∧
            Gap.ClockSection P δ p x a r σ' B h e positive .horizontal z i j ∧
            (z + L / 8 ≤ l ∨ u + L / 8 ≤ z) ∧
            Gap.PrincipalRuns P δ p x q (2 * (1 - r) / a ^ 2) σ' B η τ y l u z i j :=
  Gap.principal_runs hr hu pB pe

example {r B ε : ℝ} {m : ℕ} (hr : 0 < r) (hu : r < 1)
    (pB : 0 < B) (pe : 0 < ε) (pm' : 0 < m) (ma : 1 ≤ m * optimizer r) :
    let η := 10 * (2 * (1 - r) / optimizer r ^ 2 + 1) / m
    ∃ σ ∈ Ioc 0 ε, ∃ q ∈ Ioc 0 ε, ∃ τ ∈ Ioc 0 (ε / (m * optimizer r)),
      ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let x := rootScale L
      let a := optimizer r
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + σ) * L ^ (3 / 5 : ℝ) →
        ∃ δ p σ' e : ℝ, ∃ positive : Bool, 0 < δ ∧ δ ≤ slopeCutoffAngle ∧
          0 < p ∧ σ' ∈ Ioc 0 e ∧ e ∈ Ioc 0 ε ∧ Gap.ClockBoard P δ p x a r q B σ' e positive ∧
          let h := x ^ 12 / (m * a)
          h ∈ Ioc 0 (x ^ 12) ∧ ∃ y l u z i j,
            Gap.ClockSection P δ p x a r σ' B h e positive .vertical y l u ∧
            Gap.ClockSection P δ p x a r σ' B h e positive .horizontal z i j ∧
            (z + L / 8 ≤ l ∨ u + L / 8 ≤ z) ∧
            Gap.MeshWidths P δ p y l u h (η * x ^ 24) .vertical ∧
            Gap.MeshWidths P δ p z i j h (η * x ^ 24) .horizontal ∧
            Gap.PrincipalRuns P δ p x q (2 * (1 - r) / a ^ 2) σ' B η τ y l u z i j :=
  Gap.mesh_runs hr hu pB pe pm' ma

example {r B ε : ℝ} {m : ℕ} (hr : 0 < r) (hu : r < 1)
    (big : 1 ≤ B) (pe : 0 < ε) (small : ε ≤ 1) (pm' : 0 < m) (ma : 1 ≤ m * optimizer r) :
    let S : ℝ := 2 * (1 - r) / optimizer r ^ 2
    let η : ℝ := 10 * (S + 1) / m
    ∃ σ ∈ Ioc 0 ε, ∃ q ∈ Ioc 0 ε, ∃ τ ∈ Ioc 0 (ε / (m * optimizer r)),
      ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let x := rootScale L
      let a := optimizer r
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + σ) * L ^ (3 / 5 : ℝ) →
        ∃ δ p σ' e : ℝ, ∃ positive : Bool, 0 < δ ∧ δ ≤ slopeCutoffAngle ∧
          0 < p ∧ σ' ∈ Ioc 0 e ∧ e ∈ Ioc 0 ε ∧ Gap.ClockBoard P δ p x a r q B σ' e positive ∧
          let w := x ^ 12 / (m * a)
          w ∈ Ioc 0 (x ^ 12) ∧ ∃ y l u z i j,
            Gap.ClockSection P δ p x a r σ' B w e positive .vertical y l u ∧
            Gap.ClockSection P δ p x a r σ' B w e positive .horizontal z i j ∧
            (z + L / 8 ≤ l ∨ u + L / 8 ≤ z) ∧
            Gap.MeshWidths P δ p y l u w (η * x ^ 24) .vertical ∧
            Gap.MeshWidths P δ p z i j w (η * x ^ 24) .horizontal ∧
            Gap.LongRuns P δ p x q S σ' B η τ y l u z i j w ε :=
  Gap.long_runs hr hu big pe small pm' ma

example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z : ℝ} {P : Packing (Fin n) L L}
    {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z} {R : Joint.Index f → Work}
    {p q S η ε w : ℝ} {j : Bool}
    (fields : Gap.FieldControl f R j p q S η) (pw : 0 < w)
    (lower : Gap.longFloor p q x w S η ε ≤ Gap.longDifference f R j p q w) :
    let b := q * (1 / x ^ 6)
    let G := Gap.longField f R j p b (1 / x ^ 7)
    let U := ENNReal.ofReal (1 + 1 / x ^ 5) *
      ENNReal.ofReal ((4 * (S * x ^ 24) + η * x ^ 24) * (p - 2 * b))
    ∃ ν : Measure Point, ν univ ≤ U ∧ Gap.Localizes (Joint.axis j) (f j).flow G ν (p - 2 * b) ∧
      ∀ A : Set Point, MeasurableSet A → ∀ base : ℝ,
        ENNReal.ofReal w * ν A ≤
          2 * (∫⁻ z in Metric.cthickening w A, ENNReal.ofReal |G z - base|) +
          (ENNReal.ofReal w * U - Gap.longFloor p q x w S η ε) :=
  Gap.FieldControl.long_local fields pw lower

example {r B ε : ℝ} {m : ℕ} (hr : 0 < r) (hu : r < 1)
    (big : 1 ≤ B) (pe : 0 < ε) (four : 4 ≤ m) (ma : 1 ≤ m * optimizer r) :
    let S : ℝ := 2 * (1 - r) / optimizer r ^ 2
    let η : ℝ := 10 * (S + 1) / m
    ∃ ε' ∈ Ioc 0 ε, ∃ σ ∈ Ioc 0 ε', ∃ q ∈ Ioc 0 ε', ∃ τ ∈ Ioc 0 (ε' / (m * optimizer r)),
      ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let x := rootScale L
      let a := optimizer r
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + σ) * L ^ (3 / 5 : ℝ) →
        ∃ δ p σ' e : ℝ, ∃ positive : Bool, 0 < δ ∧ δ ≤ slopeCutoffAngle ∧
          0 < p ∧ σ' ∈ Ioc 0 e ∧ e ∈ Ioc 0 ε' ∧ Gap.ClockBoard P δ p x a r q B σ' e positive ∧
          let w := x ^ 12 / (m * a)
          w ∈ Ioc 0 (x ^ 12) ∧ ∃ y l u z i j,
            Gap.ClockSection P δ p x a r σ' B w e positive .vertical y l u ∧
            Gap.ClockSection P δ p x a r σ' B w e positive .horizontal z i j ∧
            (z + L / 8 ≤ l ∨ u + L / 8 ≤ z) ∧
            Gap.MeshWidths P δ p y l u w (η * x ^ 24) .vertical ∧
            Gap.MeshWidths P δ p z i j w (η * x ^ 24) .horizontal ∧
            Gap.RestartRuns P δ p x q S σ' B η τ y l u z i j w ε' (1 / m) :=
  Gap.restart_runs hr hu big pe four ma

example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z : ℝ} {P : Packing (Fin n) L L}
    {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z} {R : Joint.Index f → Work}
    {p q S η ζ w : ℝ} {j : Bool}
    (fields : Gap.FieldControl f R j p q S η) (pw : 0 < w)
    (lower : Gap.restartFloor p q x w S η ζ ≤ Gap.restartDifference f R j p q w) :
    let b := q * (1 / x ^ 6)
    let G := Gap.restartField (Joint.windows f) R (Joint.long f) (Joint.axis j) p b
    let U := ENNReal.ofReal ((4 * (S * x ^ 24) + η * x ^ 24) * (p - 2 * b))
    ∃ ν : Measure Point, ν univ ≤ U ∧ Gap.Localizes (Joint.axis j) (f j).flow G ν (p - 2 * b) ∧
      ∀ A : Set Point, MeasurableSet A → ∀ base : ℝ,
        ENNReal.ofReal w * ν A ≤
          2 * (∫⁻ z in Metric.cthickening w A, ENNReal.ofReal |G z - base|) +
          ENNReal.ofReal ((48 * ζ * (S + 1) + 217 * η) * ((p - 2 * b) * w * x ^ 24)) :=
  Gap.FieldControl.restart_local fields pw lower

example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z : ℝ} {P : Packing (Fin n) L L}
    {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z} {R : Joint.Index f → Work}
    {p q σ S η : ℝ} {j : Bool} (budget : Gap.RunBudget f R p q S σ η)
    (hl : 0 ≤ L) (hp : 0 < δ) (cap : δ ≤ slopeCutoffAngle) (px : 0 < x) (ns : 0 ≤ σ)
    {ι : Type} (I : Finset ι) (a t d : ι → ℝ)
    (T : Finset ↥(f j).grid) (hit : ∀ i ∈ T, Gap.MeetsBox f j I a t d i) :
    let A := 2 * (p * x ^ 6) ^ 2
    let W := ∑ k ∈ I, ENNReal.ofReal (4 * (d k + (x ^ 2 + 1 / x ^ 3)))
    let E := ∫⁻ u, lineFlux ((Joint.axis j).sectionVelocity (capVelocity P.pinwheelCompletion δ)) u
    (∑ i ∈ T, Gap.lowBill f R j i) ≤ ENNReal.ofReal (2 / x ^ 12) *
      (ENNReal.ofReal A * (W + E) + ENNReal.ofReal (σ / 5 * A * x ^ 30)) :=
  Gap.RunBudget.low_boxes budget hl hp cap px ns I a t d T hit

example {p q x w S η ε ζ : ℝ} (px : 0 < x) (pw : 0 < w)
    (sep : 2 * (q * (1 / x ^ 6)) < p) (ns : 0 ≤ S) (nh : 0 ≤ η)
    (ne : ε ∈ Icc 0 1) (nz : 0 ≤ ζ) :
    Gap.fieldLoss x p q w S η ε ζ ≤
      ENNReal.ofReal (Gap.meshLoss x S η ε ζ * ((p - 2 * (q * (1 / x ^ 6))) * w * x ^ 24)) :=
  Gap.field_loss_bound px pw sep ns nh ne nz

example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z : ℝ} {P : Packing (Fin n) L L}
    {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z} {R : Joint.Index f → Work}
    {p q σ S η w ε ζ θ : ℝ} (budget : Gap.RunBudget f R p q S σ η)
    (hl : 0 ≤ L) (hp : 0 < δ) (cap : δ ≤ slopeCutoffAngle)
    (ns : 0 ≤ σ) (sep : 2 * (q * (1 / x ^ 6)) < p) (pw : 0 < w)
    (lower : ∀ j, Gap.longFloor p q x w S η ε ≤ Gap.longDifference f R j p q w ∧
      Gap.restartFloor p q x w S η ζ ≤ Gap.restartDifference f R j p q w)
    (U : Set Point) (mu : MeasurableSet U)
    (empty : U ⊆ (⋃ i, (P.pinwheelCompletion i).closedTile)ᶜ)
    {ι : Type} (I : Finset ι) (a t d : Bool → ι → ℝ)
    (cover : ∀ j, Gap.BoxCover j (Gap.marginRegion x U) I (a j) (t j) (d j)) (v z : Bool → ℝ)
    (nt : 0 ≤ θ)
    (osc : ∀ j, Gap.deviation f R j p q w U (v j) (z j) ≤
      ENNReal.ofReal w * ENNReal.ofReal (θ * L ^ (3 / 5 : ℝ)))
    (loss : Gap.fieldLoss x p q w S η ε ζ ≤ ENNReal.ofReal w * ENNReal.ofReal (θ * L ^ (3 / 5 : ℝ)))
    (low : ∀ j, Gap.boxBill P δ x p σ j I (d j) ≤ ENNReal.ofReal (θ * L ^ (3 / 5 : ℝ))) :
    volume U ≤ ENNReal.ofReal ((9 * σ + 8 * (2 + σ) * θ) * L ^ (3 / 5 : ℝ)) :=
  Gap.RunBudget.small_waste budget hl hp cap ns sep pw lower U mu empty I a t d cover v z
    nt osc loss low

example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z : ℝ} {P : Packing (Fin n) L L}
    {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z} {R : Joint.Index f → Work}
    {p q σ S η w ε ζ θ : ℝ} (budget : Gap.RunBudget f R p q S σ η)
    (hl : 0 ≤ L) (hp : 0 < δ) (cap : δ ≤ slopeCutoffAngle)
    (ns : 0 ≤ σ) (sep : 2 * (q * (1 / x ^ 6)) < p) (pw : 0 < w)
    (lower : ∀ j, Gap.longFloor p q x w S η ε ≤ Gap.longDifference f R j p q w ∧
      Gap.restartFloor p q x w S η ζ ≤ Gap.restartDifference f R j p q w)
    (V : Set Point) (mv : MeasurableSet V)
    {ι : Type} (I : Finset ι) (c : ι → Point) (d : ι → ℝ)
    (sub : V ⊆ ⋃ i ∈ I, Metric.closedBall (c i) (d i)) (v z : Bool → ℝ)
    (nt : 0 ≤ θ)
    (osc : ∀ j, Gap.deviation f R j p q w V (v j) (z j) ≤
      ENNReal.ofReal w * ENNReal.ofReal (θ * L ^ (3 / 5 : ℝ)))
    (loss : Gap.fieldLoss x p q w S η ε ζ ≤
      ENNReal.ofReal w * ENNReal.ofReal (θ * L ^ (3 / 5 : ℝ)))
    (low : ∀ j, Gap.boxBill P δ x p σ j I (fun i => d i + (3 * x ^ 2 + 3)) ≤
      ENNReal.ofReal (θ * L ^ (3 / 5 : ℝ))) :
    volume (V ∩ (⋃ i, (P.pinwheelCompletion i).closedTile)ᶜ) ≤
      ENNReal.ofReal ((9 * σ + 8 * (2 + σ) * θ) * L ^ (3 / 5 : ℝ)) :=
  Gap.RunBudget.observation_waste budget hl hp cap ns sep pw lower V mv I c d sub v z
    nt osc loss low

example {r H ε : ℝ} (hr : 0 < r) (hu : r < 1) (ph : 0 ≤ H) (pe : 0 < ε) :
    ∃ σ > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      let x := rootScale L
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + σ) * L ^ (3 / 5 : ℝ) →
        ∀ (j : Bool) (b y : ℝ) (Y : Set Point), MeasurableSet Y → (∀ z ∈ Y, ‖z‖ ≤ b) →
          (∀ z ∈ Y, |z.1 - y| ≤ H * x ^ 24) →
          Gap.velocityMass P.pinwheelCompletion (slopeWeight (2 * (2 * optimizer r / x ^ 12)))
            (Joint.axis j) Y ≤ ENNReal.ofReal (ε * x ^ 18) :=
  Gap.low_bands hr hu ph pe

example {r H ε : ℝ} (hr : 0 < r) (hu : r < 1) (ph : 0 ≤ H) (pe : 0 < ε) :
    ∃ σ > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + r
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + σ) * L ^ (3 / 5 : ℝ) →
        ∀ (j : Bool) (c : ℝ), Gap.velocityMass P.pinwheelCompletion
          (slopeWeight (4 * optimizer r / L ^ (2 / 5 : ℝ))) (Joint.axis j)
          {z | |z.1 - c| ≤ H * L ^ (4 / 5 : ℝ)} ≤ ENNReal.ofReal (ε * L ^ (3 / 5 : ℝ)) :=
  Gap.band_derivative hr hu ph pe

example {r H ε : ℝ} (hr : 0 < r) (hu : r < 1) (ph : 0 ≤ H) (pe : 0 < ε) :
    ∃ θ ∈ Ioc (0 : ℝ) 1, ∀ᶠ m : ℕ in atTop, ∀ κ > (0 : ℝ),
      ∃ e ∈ Ioc 0 κ, ∃ σ ∈ Ioc 0 e, ∃ q ∈ Ioc 0 e, ∃ τ ∈ Ioc 0 (e / (m * optimizer r)),
      ∀ᶠ k : ℕ in atTop, let L := (k : ℝ) + r
      ∀ {n : ℕ} (P : Packing (Fin n) L L), P.UsesAtMost 3 →
        P.waste ≤ (coefficientAt r + σ) * L ^ (3 / 5 : ℝ) →
          Gap.StripRuns P r H ε θ e q τ m :=
  Gap.strip_runs hr hu ph pe

example {n : ℕ} {L δ s x c sign H θ ε : ℝ} {P : Packing (Fin n) L L}
    {F : TransverseFlow (TransportDirection.horizontal.sectionVelocity
      (capVelocity P.pinwheelCompletion δ)) s}
    (control : Gap.StripControl P F x c sign H θ ε)
    {ι : Type} (I : Finset ι) (a b : ι → ℝ)
    (thin : (∑ i ∈ I, ENNReal.ofReal (b i - a i)) +
      I.card * ENNReal.ofReal (2 * (H + 20) * x ^ 12) ≤ ENNReal.ofReal (θ / 2 * x ^ 24))
    (Y : Set Point) (bound : ℝ) (my : MeasurableSet Y) (bd : ∀ z ∈ Y, ‖z‖ ≤ bound)
    (side : ∀ z ∈ Y, sign * (z.2 - c) ≤ H * x ^ 12)
    (sub : Y ⊆ Gap.strips F I a b (H * x ^ 12)) :
    Gap.velocityMass P.pinwheelCompletion (slopeWeight δ) .horizontal Y ≤
      ENNReal.ofReal (ε * x ^ 18) :=
  control I a b thin Y bound my bd side sub

example {ι : Type*} [Fintype ι] {q : ι → UnitSquare} {H : Finset ι}
    {a b j k v : ℝ} {p r s t : ι} (f : Gap.CleanFrame q H a b j k)
    (low : ∀ i ∉ H, |(q i).angle| ≤ v)
    (bl : (a, j) ∈ (q p).openTile) (br : (b, j) ∈ (q r).openTile)
    (tl : (a, k) ∈ (q s).openTile) (tr : (b, k) ∈ (q t).openTile) :
    let Q := Icc a b ×ˢ Icc j k
    ‖Gap.xPhase (q s) - Gap.xPhase (q p)‖ * ‖Gap.yPhase (q r) - Gap.yPhase (q p)‖ ≤
      4 * Real.pi * Gap.edgeLength q a b j k +
      (2 * Real.pi) ^ 2 * ((volume (Gap.frameHoles q Q)).toReal +
        64 * v ^ 2 * (Gap.lowTiles q H Q).card) :=
  f.estimate low bl br tl tr

example {ι : Type*} [Fintype ι] {q : ι → UnitSquare} {H : Finset ι} {v c p l u : ℝ}
    (hp : p ≠ 0)
    (dis : Pairwise fun i j => Disjoint (q i).openTile (q j).openTile)
    (high : ∀ i ∈ H, (q i).angle = 0) (low : ∀ i ∉ H, |(q i).angle| ≤ v)
    (μ ρ τ : Measure ℝ) [IsProbabilityMeasure μ] [IsProbabilityMeasure ρ] [IsProbabilityMeasure τ]
    {G : Set Point} (mg : MeasurableSet G)
    (points : ∀ᵐ z ∂μ.prod ρ, z ∉ G →
      Gap.CleanColumn q H l u z.1 ∧ z.2 ∈ Icc l u ∧ ∃ i, z ∈ (q i).openTile)
    {F : Set (Point × Point)} (mf : MeasurableSet F)
    {E : Point × Point → ℝ} (ie : Integrable E ((μ.prod μ).prod (Gap.heightPairs p τ)))
    (nn : ∀ z, 0 ≤ E z)
    (pairs : ∀ᵐ z ∂(μ.prod μ).prod (Gap.heightPairs p τ), z ∉ F →
      Gap.RectangleTest q H v c p l u z.1 z.2 (E z)) :
    let ν := Gap.heightPairs p τ
    ∃ w : ℂ, ‖w‖ = 1 ∧ (∫ z, ‖axialPhase q z - w‖ ∂μ.prod ρ) ≤
      (∫ x, Gap.columnLoss q l u x ∂μ) + 2 * (μ.prod ρ).real G +
      ((∫ z, E z ∂(μ.prod μ).prod ν) + 4 * ((μ.prod μ).prod ν).real F) :=
  Gap.half_period_phase hp dis high low μ ρ τ mg points mf ie nn pairs

open Gap in
example {ι : Type*} {n : ℕ} {L γ R M e α ε : ℝ}
    {P : Packing (Fin n) L L} {H : Finset (Fin n)}
    (hl : 0 ≤ L) (pos : 0 < |γ|) (angle : |γ| ≤ 1 / 20)
    (high : ∀ i ∈ H, (P.tile i).signedAngle = γ)
    (low : ∀ i ∉ H, (P.tile i).inclination ≤ |γ| / 2)
    (pm : 0 < M) (pe : 0 < e) (tol : 0 < ε) (tiny : ε ≤ 1 / 32)
    (small : α ≤ 2 * ε ^ 4) (shift : halfHeight γ ≤ M / e)
    (I : Finset ι) (Q : ι → PhasePatch) (E : ι → Set Point)
    (fits : ∀ i ∈ I, (Q i).Fits L γ R (M / e))
    (me : ∀ i ∈ I, MeasurableSet (E i)) (fe : ∀ i ∈ I, volume (E i) ≠ ∞)
    (flat : ∀ i ∈ I, ∀ z ∈ (Q i).outer, z ∉ E i → horizontalFlat P.pinwheelCompletion M e α z) :
    ∃ w : ι → ℂ, (∀ i ∈ I, ‖w i‖ = 1) ∧
    ε ^ 2 * (∑ i ∈ I, ∫ z in (Q i).target, affineError P.tile (highFrame γ) (w i) z) ≤
      16485 * ε ^ 3 * (∑ i ∈ I, volume.real (Q i).outer) +
      2 * (∑ i ∈ I, (volume.real (offHigh P.tile H (Q i).outer) + volume.real (E i))) +
      200 * R / lineThreshold γ * ∑ i ∈ I, volume.real ((Q i).holes P) :=
  Gap.lock_rectangles hl pos angle high low pm pe tol tiny small shift I Q E fits me fe flat

open Gap in
example {ι : Type*} {n : ℕ} {L γ R M e α ε T A K W d : ℝ}
    {P : Packing (Fin n) L L} {H : Finset (Fin n)}
    (hl : 0 ≤ L) (pos : 0 < |γ|) (angle : |γ| ≤ 1 / 20)
    (high : ∀ i ∈ H, (P.tile i).signedAngle = γ)
    (low : ∀ i ∉ H, (P.tile i).inclination ≤ |γ| / 2)
    (pm : 0 < M) (pe : 0 < e) (tol : 0 < ε) (tiny : ε ≤ 1 / 32)
    (small : α ≤ 2 * ε ^ 4) (shift : halfHeight γ ≤ M / e)
    (I : Finset ι) (Q : ι → PhasePatch) (E : ι → Set Point)
    (fits : ∀ i ∈ I, (Q i).Fits L γ R (M / e))
    (me : ∀ i ∈ I, MeasurableSet (E i)) (fe : ∀ i ∈ I, volume (E i) ≠ ∞)
    (flat : ∀ i ∈ I, ∀ z ∈ (Q i).outer, z ∉ E i → horizontalFlat P.pinwheelCompletion M e α z)
    (area : (∑ i ∈ I, volume.real (Q i).outer) ≤ A * T)
    (bad : (∑ i ∈ I, (volume.real (offHigh P.tile H (Q i).outer) + volume.real (E i))) ≤
      ε ^ 3 * T)
    {V : Set Point} (mv : MeasurableSet V) (sub : ∀ i ∈ I, (Q i).outer ⊆ V)
    (nk : 0 ≤ K) (nw : 0 ≤ W) (nr : 0 ≤ R)
    (count : ∀ z ∈ V, z ∉ ⋃ j, (P.pinwheelCompletion j).closedTile → overlapAt I Q z ≤ K)
    (waste : volume (V ∩ (⋃ j, (P.pinwheelCompletion j).closedTile)ᶜ) ≤ ENNReal.ofReal W)
    (enough : R * (K * W) ≤ lineThreshold γ * (ε ^ 3 * T))
    (a b l u : ι → ℝ) (G : ι → Set ℝ)
    (target : ∀ i ∈ I, (Q i).target = Icc (a i) (b i) ×ˢ Icc (l i) (u i))
    (pd : 0 < d) (inside : ∀ i ∈ I, G i ⊆ Icc (l i) (u i))
    (size : ∀ i ∈ I, d ≤ volume.real (G i)) :
    ∃ (w : ι → ℂ) (y : ι → ℝ), (∀ i ∈ I, ‖w i‖ = 1) ∧ (∀ i ∈ I, y i ∈ G i) ∧
      (∑ i ∈ I, ∫ z in (Q i).target, affineError P.tile (highFrame γ) (w i) z) ≤
        (16485 * A + 202) * ε * T ∧
      d * (∑ i ∈ I, ∫ x in Icc (a i) (b i), affineError P.tile (highFrame γ) (w i) (x, y i)) ≤
        (16485 * A + 202) * ε * T :=
  Gap.return_sections hl pos angle high low pm pe tol tiny small shift I Q E fits me fe flat
    area bad mv sub nk nw nr count waste enough a b l u G target pd inside size

open Gap in
example {ι : Type*} :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L γ δ t₀ K d B : ℝ}
      {P : Packing (Fin n) L L} {H : Finset (Fin n)},
      0 ≤ L → 0 < |γ| → |γ| ≤ 1 / 20 → |γ| ≤ δ / 2 → δ ≤ slopeCutoffAngle →
      (∀ i ∈ H, (P.tile i).signedAngle = γ) →
      (∀ i ∉ H, (P.tile i).inclination ≤ |γ| / 2) →
      ∀ (I : Finset ι) (a b l r m c s : ι → ℝ) (E : ι → Set ℝ) (w : ι → ℂ)
        (G : TransverseFlow (TransportDirection.horizontal.sectionVelocity
          (capVelocity P.pinwheelCompletion δ)) t₀),
      (∀ i ∈ I, l i + 2 ≤ r i) → (∀ i ∈ I, s i ∈ Icc (l i) (r i)) →
      (∀ i ∈ I, 4 * |γ| * (r i - l i) ≤ m i) → (∀ i ∈ I, a i + 2 * m i + 3 ≤ b i) →
      let Q := fun i => returnBox (a i) (b i) (l i) (r i) (m i)
      (∀ i ∈ I, Q i ⊆ rect L L) →
      (∀ p, (∑ i ∈ I, (Q i).indicator (fun _ => (1 : ℝ)) p) ≤ K) →
      (∀ i ∈ I, MeasurableSet (E i)) → (∀ i ∈ I, E i ⊆ Icc (a i + m i) (b i - m i)) →
      (∀ i ∈ I, ∀ x ∈ E i, G.position x (c i) ∈ Icc (l i) (r i)) →
      (∀ i ∈ I, ‖w i‖ = 1) → 0 < d →
      let f := fun i => affineError P.tile (highFrame γ) (w i)
      d * (∑ i ∈ I, ∫ y in Icc (a i) (b i), f i (y,s i)) ≤ B →
      (∑ i ∈ I, ∫ x in E i, f i (x,G.position x (c i))) ≤ B / d +
        C * (K * P.waste) + 36 * π * γ ^ 2 * ∑ i ∈ I, volume.real (offHigh P.tile H (Q i)) :=
  Gap.return_boxes (ι := ι)

open Gap in
example (I : Finset ℕ) (a : ℝ) {q A B : ℝ} (nz : q ≠ 0)
    {U V : Set ℝ} (mu : MeasurableSet U) (mv : MeasurableSet V) (pa : 0 < A) (pb : 0 < B)
    (cu : volume U ≤ ENNReal.ofReal A) (cv : volume V ≤ ENNReal.ofReal B) :
    ∃ z ∈ Ioc a (a + |q|), |q| * (markedBlocks I q U z).card ≤ 2 * A ∧
      |q| * (markedBlocks I q V z).card ≤ 2 * B :=
  Gap.common_shift I a nz mu mv pa pb cu cv

open Gap Joint in
example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z : ℝ}
    {P : Packing (Fin n) L L} {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z}
    {R : Joint.Index f → Work} {j : Bool} {p q y l u B H τ : ℝ}
    {a r' σ B' w ε t η E : ℝ} {positive : Bool} {m g k' : ℕ}
    (band : RunBand f R j p q y l u B H τ)
    (sec : ClockSection P δ p x a r' σ B' w ε positive (axis j) y l u)
    (short : ShortSpans P δ p x y l u t η (axis j))
    (start : s ≤ -5) (right : Bool) (pg : 0 < g) (pk : 0 < k') (pw : 0 < w)
    (eq : w * (a / x ^ 12) = 1 / m) (ne : 0 ≤ ε) (ph : 0 < H)
    (pt : 0 < t * (u - l) + η * x ^ 24)
    {ok : ℝ → Prop} (extra : OffLines E ok) (nn : 0 ≤ E)
    (room : g * (k' * w) ≤ u - l) :
    let v := clockShift (axis j) right positive w
    let len := g * (k' * w)
    let width := fun z => (1 - cos p) * spanWidth P (axis j) (f j).flow p y right z
    ∃ (T : Set ℝ) (z : ℝ) (b : ℕ) (X Y : Finset ℕ),
      FixedLabels (f j).flow (f (!j)).flow L H T ∧
      u - l - 2 * len ≤ b * len ∧ b * len ≤ u - l ∧ X ⊆ Finset.range b ∧ Y ⊆ Finset.range b ∧
      len * X.card ≤ 2 * (g * (k' : ℝ) * (ε * x ^ 24) + (g + 1 : ℝ) * (18 * H + E)) ∧
      len * Y.card ≤ 2 * (t * (u - l) + η * x ^ 24) ∧
      BlockSample (Finset.range b) g k' m l u v ε t width
        (fun z => ok z ∧ ObservedRun f R j p q y B H τ T z) z X Y :=
  band.blocks sec short start right pg pk pw eq ne ph pt extra nn room

open Gap in
example {s r L y τ p S x η H : ℝ} {v w : Point → ℝ} {F : TransverseFlow v s}
    {G : TransverseFlow w r} {c : ℕ → ℝ} {W : ℕ → Bool → ℝ}
    {m : ℕ} {I : Finset ℕ} {side : Bool} {E ε noise : ℝ}
    {U : ℕ → Snapshot L y τ}
    (chain : MeasuredChain F G y τ L c W m I side p S x η H E ε noise U)
    (pe : 0 ≤ ε) (half : ε ≤ 1 / 2) (nn : 0 ≤ noise) :
    let g := fun i => (1 - cos p) * gained F G U c i side
    let d := fun i => (1 - cos p) * withdrawn F G U c i side
    let bound := variationBound p S x η τ H E ε noise m I.card
    (∑ i ∈ Finset.range m, g i) ≤ bound ∧ (∑ i ∈ Finset.range m, d i) ≤ bound ∧
      (∑ i ∈ Finset.range m, (g i + d i)) ≤ 2 * bound :=
  chain.variation pe half nn

open Gap in
example {r H ε : ℝ} (hr : 0 < r) (hu : r < 1)
    (ph : 0 ≤ H) (pe : 0 < ε) {D : ℕ} (pd : 0 < D)
    {k n : ℕ → ℕ} (P : ∀ i, Packing (Fin (n i)) (k i + r) (k i + r))
    (grow : Tendsto k atTop atTop) (three : ∀ i, (P i).UsesAtMost 3)
    (conv : Tendsto (fun i => (P i).waste / (k i + r) ^ (3 / 5 : ℝ))
      atTop (nhds (coefficientAt r))) :
    ∀ᶠ g : ℕ in atTop, ∃ θ ∈ Ioc (0 : ℝ) 1, ∀ᶠ stride : ℕ in atTop,
      ∀ κ > (0 : ℝ), let m := stride * (g * D)
        ∃ e ∈ Ioc 0 κ, ∃ q ∈ Ioc 0 e, ∃ τ ∈ Ioc 0 (e / (m * optimizer r)),
          ∀ᶠ i : ℕ in atTop, SampledRuns (P i) r H ε θ e q τ g stride m :=
  Gap.sampled_sequence hr hu ph pe pd P grow three conv

open Gap in
example {r H ε radius err : ℝ} (hr : 0 < r) (hu : r < 1)
    (ph : 0 ≤ H) (pe : 0 < ε) {D : ℕ} (pd : 0 < D)
    (pr : 1 ≤ radius) (price : 0 < err)
    {k n : ℕ → ℕ} (P : ∀ i, Packing (Fin (n i)) (k i + r) (k i + r))
    (grow : Tendsto k atTop atTop) (three : ∀ i, (P i).UsesAtMost 3)
    (conv : Tendsto (fun i => (P i).waste / (k i + r) ^ (3 / 5 : ℝ))
      atTop (nhds (coefficientAt r))) :
    ∀ᶠ g : ℕ in atTop, ∃ θ ∈ Ioc (0 : ℝ) 1, ∀ᶠ stride : ℕ in atTop,
      ∀ κ > (0 : ℝ), let m := stride * (g * D)
        ∃ e ∈ Ioc 0 κ, ∃ q ∈ Ioc 0 e, ∃ τ ∈ Ioc 0 (e / (m * optimizer r)),
          ∀ᶠ i : ℕ in atTop, HistoryRuns (P i) r H ε θ e q τ radius err g stride (g * D) :=
  Gap.history_sequence hr hu ph pe pd pr price P grow three conv

open Gap Joint in
example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z : ℝ}
    {P : Packing (Fin n) L L} {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z}
    {R : Joint.Index f → Work} {p q S η y B τ l u a e width : ℝ}
    {positive : Bool} {g stride d : ℕ} {U : Set ℝ}
    {radius err β κ H θ : ℝ} {Q' : Set Point}
    (hist : HistoryAvailable f R p q a S η τ B y l u e radius err positive g stride d)
    (thin : ThinSamples f y H θ a η e positive g stride d)
    (hl : 0 ≤ L) (hs : δ ≤ slopeCutoffAngle) (px : 0 < x) (pa : 0 < a)
    (pk : 0 < stride) (pd : 0 < d) (ct : τ ∈ Ioc 0 (κ / ((stride * d : ℕ) * a)))
    (eq : |β| = p) (shape : PhaseAngles P δ (4 * a / x ^ 12) β)
    (clear : OffSlope P δ (4 * a / x ^ 12) p Q')
    (safe : OffLines (η * x ^ 24 / 4) (AvoidsArea (f false).flow L y (τ * x ^ 12) Q'))
    (side : Bool) (mu : MeasurableSet U) (pw : 0 < width)
    (labels : ENNReal.ofReal (2 * (2 * (radius * x ^ 12))) * volume U ≤
      ENNReal.ofReal width * ENNReal.ofReal (η * x ^ 24 / 4)) :
    let m := stride * d
    let w := x ^ 12 / (m * a)
    let L₀ := η * x ^ 24
    let len := g * (stride / (m : ℝ))
    ∃ Q bit, CleanBits P .vertical p Q bit ∧
    ∃ mesh : BandMesh f R false side p q y l u (B * x ^ 12) L₀ (τ * x ^ 12) (2 * len)
      η S η L₀ g stride m (clockShift .horizontal side positive w) e (a / x ^ 12) len L₀
      (fun z => HistoryTest f y (τ * x ^ 12) (radius * x ^ 12) (1 / x ^ 2)
        (x ^ 11) width U Q z ∧
          AvoidsArea (f false).flow L y (τ * x ^ 12) Q' z),
      mesh.history ≤ ENNReal.ofReal (err * x ^ 36) ∧
      mesh.cutLoss ≤ ENNReal.ofReal (err * x ^ 24) ∧
      mesh.blockHistory ≤ ENNReal.ofReal (2 * err * x ^ 36) ∧
      ENNReal.ofReal (1 - cos p) * mesh.expanding ≤
        ENNReal.ofReal (unionPrice a S len err * x ^ 24) ∧
      mesh.turnError β (4 * a / x ^ 12) ≤ ENNReal.ofReal (unionPrice a S len err * x ^ 24) ∧
      mesh.OffReadings (4 * a / x ^ 12) ∧
      Thin mesh.gaps mesh.gapStart mesh.gapEnd x H θ ∧
      (∀ I ⊆ Finset.range mesh.nodes.m,
        (∑ _i ∈ I, (2 * ENNReal.ofReal (τ * x ^ 12) + 2 * ENNReal.ofReal (τ * x ^ 12))) ≤
          ENNReal.ofReal (8 * κ * S * x ^ 24)) ∧
      ∀ w i, mesh.potential β (len ^ 2) w i ≤ ENNReal.ofReal (len ^ 2) * ENNReal.ofReal L₀ :=
  hist.phase_sample thin hl hs px pa pk pd ct eq shape clear safe side mu pw labels

open Gap in
example {a S W err : ℝ} {d : ℕ}
    (pa : 0 < a) (ps : 0 < S) (nw : 0 ≤ W) (pe : 0 < err) (pd : 0 < d) :
    ∀ᶠ stride : ℕ in atTop, ∀ K ≥ (0 : ℝ), ∀ᶠ x : ℝ in atTop,
      let m := stride * d
      let η := 10 * (S + 1) / m
      ∀ {n : ℕ} {L δ p τ clip : ℝ} (P : Packing (Fin n) L L),
      L = x ^ 30 → 0 < δ → δ ≤ slopeCutoffAngle → 0 < p →
      p * x ^ 6 ≤ 2 * √(2 * a) → τ ∈ Ioc 0 (1 / (m * a)) → clip ≤ 1 →
      P.waste ≤ W * x ^ 18 →
      ∀ I : Finset ℕ, I.card * (stride / (m : ℝ)) ≤ 2 * (a / x ^ 12 * (S * x ^ 24)) →
      BandMesh.transportCost P δ (η * x ^ 24) (τ * x ^ 12) p (4 * a / x ^ 12) clip K I ≤
        ENNReal.ofReal (err * x ^ 24) :=
  Gap.transport_small pa ps nw pe pd

open Gap Joint Gap.BandMesh in
example {n : ℕ} {L x s r δ M α N₀ k K J A ρ ξ D h γ Z : ℝ}
    {P : Packing (Fin n) L L} {f : Matched P x s r δ M α N₀ k K J A ρ ξ D h γ Z}
    {R : Joint.Index f → Work} {p q S σ η y B H τ : ℝ}
    {side : Bool} {l u t short E v e rate b allowance : ℝ} {g stride m : ℕ}
    {ok : ℝ → Prop}
    (Msh : BandMesh f R false side p q y l u B H τ t short S η E g stride m v e rate b allowance ok)
    {β d w overlap : ℝ} (eq : |β| = p) (shape : PhaseAngles P δ σ β)
    (hl : 0 ≤ L) (hs : δ ≤ slopeCutoffAngle) (off : Msh.OffReadings σ)
    (nd : 0 ≤ d) (pw : 0 < w) {N : ℕ} {a : ℕ → ℕ} (order : Monotone a)
    (last : a N ≤ Msh.nodes.m) {U X : ℕ → Set ℝ}
    (ma : ∀ i ∈ Finset.range N, MeasurableSet (U i))
    (mx : ∀ i ∈ Finset.range N, MeasurableSet (X i))
    {R₀ : ℕ → Set ℝ} (sub : ∀ i ∈ Finset.range N, U i ⊆ Msh.anchors (a i) w ∪ R₀ i)
    (padded : ∀ i ∈ Finset.range N, ∀ z ∈ U i, ∀ t ∈ Icc 0 w, z + t ∈ X i)
    (cover : FlightCover (f true).flow (f false).flow L β overlap (Finset.range N)
      (Msh.labelsAt ∘ a) (fun i => Msh.labelsAt (a (i + 1))) X)
    {q' : ℕ → Point → ℝ} (model : ∀ i ∈ Finset.range N, Prediction P δ σ β (q' i))
    (Y : ℕ → Set ℝ) :
    let F := (f true).flow
    let G := (f false).flow
    let c := Msh.labelsAt ∘ a
    let V := fun i => Msh.anchors (a i) w
    let value := fun i => clippedValue (Msh.character β (a i)) d w
    let buffer := fun i => V (i + 1) \ (carryX F G (c i) (c (i + 1)) '' U i ∪ Y i)
    let change := fun i => ∫⁻ z in U i,
      meanTurn (physicalTurns F G (q' i) (c i) (c (i + 1))) (offsetPairs w) z
    (∑ i ∈ Finset.range N, value i (V i \ U i)) ≤
      ENNReal.ofReal d * ENNReal.ofReal H +
      (∑ i ∈ Finset.range N, (ENNReal.ofReal d * volume (buffer i) + value (i + 1) (Y i) +
        value i (R₀ i))) +
      (transportCost P δ H τ p σ d overlap (Finset.range N) +
        ENNReal.ofReal (2 * π) * ∑ i ∈ Finset.range N, change i) :=
  Msh.physical_balance eq shape hl hs off nd pw order last ma mx sub padded cover model Y

open Gap in
example {a S B err radius : ℝ} {d : ℕ}
    (pa : 0 < a) (ps : 0 < S) (nw : 0 ≤ B) (pe : 0 < err) (pd : 0 < d)
    (fine : 1 ≤ d * a) (pr : 1 ≤ radius) :
    ∃ k : ℕ, ∀ᶠ stride : ℕ in atTop, ∀ᶠ x : ℝ in atTop, ∃ W H : ℝ,
      let m := stride * d
      let η := 10 * (S + 1) / m
      ∀ {n : ℕ} {L δ p τ : ℝ} (P : Packing (Fin n) L L),
      L = x ^ 30 → 0 < δ → δ ≤ slopeCutoffAngle → 0 < p →
      p * x ^ 6 ≤ 2 * √(2 * a) → τ ∈ Ioc 0 (1 / (m * a)) →
      P.waste ≤ B * x ^ 18 → CoverGrid.Ready P δ x p a S η τ radius err W H d k :=
  CoverGrid.grid_ready pa ps nw pe pd fine pr

open Gap Joint in
example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z₀ : ℝ}
    {P : Packing (Fin n) L L}
    {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z₀}
    {R : Index f → Work} {p q S η y B τ a : ℝ}
    {side : Bool} {l u t short E v e b allowance : ℝ} {g stride d : ℕ}
    {ok : ℝ → Prop}
    (Msh : BandMesh f R false side p q y l u B (η * x ^ 24) (τ * x ^ 12) t
      short S η E g stride (stride * d) v e (a / x ^ 12) b allowance ok)
    {β radius err W pad width : ℝ} {k' N' : ℕ} {j : ℕ → ℕ} {U : Set ℝ}
    (ready : CoverGrid.Ready P δ x p a S η τ radius err W pad d k')
    (hl : 0 ≤ L) (hs : δ ≤ slopeCutoffAngle) (eq : |β| = p)
    (shape : PhaseAngles P δ (4 * a / x ^ 12) β)
    (pk : 0 < stride) (pd : 0 < d) (hy : y ∈ Icc 0 L) (board : Icc 0 L ⊆ Icc s r)
    (test : ∀ z, ok z → FlightTest (f true).flow (f false).flow r y (radius * x ^ 12)
      (1 / x ^ 2) (x ^ 11) width U z)
    (step : |stride * v| = x ^ 12 / (d * a)) (band : u - l ≤ (S + 1) * x ^ 24)
    (order : Monotone j) (strict : StrictMonoOn j (Iic N')) (last : j N' ≤ Msh.nodes.m)
    (off : Msh.OffReadings (4 * a / x ^ 12)) {w clip : ℝ}
    (cap : clip ∈ Icc (0 : ℝ) 1) (pw : 0 < w) {Z : ℕ → Set ℝ}
    (mz : ∀ i ∈ Finset.range N', MeasurableSet (Z i))
    (sub : ∀ i ∈ Finset.range N', Z i ⊆ Msh.trimmed pad w (j i) (j (i + 1)))
    {q' : ℕ → Point → ℝ}
    (model : ∀ i ∈ Finset.range N', Prediction P δ (4 * a / x ^ 12) β (q' i))
    (Y : ℕ → Set ℝ) :
    let F := (f true).flow
    let G := (f false).flow
    let c := Msh.labelsAt ∘ j
    let V := fun i => Msh.anchors (j i) w
    let value := fun i => clippedValue (Msh.character β (j i)) clip w
    let buffer := fun i => V (i + 1) \ (carryX F G (c i) (c (i + 1)) '' Z i ∪ Y i)
    let change := fun i => ∫⁻ z in Z i,
      meanTurn (physicalTurns F G (q' i) (c i) (c (i + 1))) (offsetPairs w) z
    (∑ i ∈ Finset.range N', value i (V i \ Z i)) ≤
      ENNReal.ofReal clip * ENNReal.ofReal (η * x ^ 24) +
      (∑ i ∈ Finset.range N',
        (ENNReal.ofReal clip * volume (buffer i) + value (i + 1) (Y i))) +
      (ENNReal.ofReal (err * x ^ 24) +
        ENNReal.ofReal (2 * π) * ∑ i ∈ Finset.range N', change i) :=
  Msh.grid_balance ready hl hs eq shape pk pd hy board test step band order strict last off
    cap pw mz sub model Y

open Gap in
example {r H ε : ℝ} (hr : 0 < r) (hu : r < 1) (ph : 0 ≤ H) (pe : 0 < ε)
    {k n : ℕ → ℕ} (P : ∀ i, Packing (Fin (n i)) (k i + r) (k i + r))
    (grow : Tendsto k atTop atTop) (three : ∀ i, (P i).UsesAtMost 3)
    (conv : Tendsto (fun i => (P i).waste / (k i + r) ^ (3 / 5 : ℝ))
      atTop (nhds (coefficientAt r))) :
    ∀ᶠ i : ℕ in atTop, ∃ γ, PhaseBand (P i) r H ε γ :=
  Gap.phase_band hr hu ph pe P grow three conv

open Gap in
example :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L δ σ γ : ℝ} (P : Packing (Fin n) L L),
    0 ≤ L → 0 < δ → δ ≤ slopeCutoffAngle → PhaseAngles P δ σ γ →
      (∫⁻ z in rect L L, ENNReal.ofReal (sourceError P δ σ γ z)) ≤
        ENNReal.ofReal (C * P.waste) :=
  Gap.source_area

open Gap in
example {v w g : Point → ℝ} {s r : ℝ} {F : TransverseFlow v s} {G : TransverseFlow w r}
    (h : TransversePair F G) (hg : ContDiff ℝ 1 g)
    {I : Finset ℕ} {a b : ℕ → ℝ} (ord : SeparatedSteps I a b)
    {l B : ℝ} (nb : 0 ≤ B) (μ : Measure Point) [IsProbabilityMeasure μ]
    (support : ∀ᵐ z ∂μ, z ∈ Icc (0 : ℝ) l ×ˢ Icc (0 : ℝ) l)
    {A X : ℕ → Set ℝ} (ma : ∀ i ∈ I, MeasurableSet (A i)) (mx : ∀ i ∈ I, MeasurableSet (X i))
    (padded : ∀ i ∈ I, ∀ x ∈ A i, ∀ t ∈ Icc 0 l, x + t ∈ X i)
    {Y : Set Point} (my : MeasurableSet Y)
    (cover : ∀ i ∈ I, ∀ y, leafX F G (a i) y ∈ X i →
      ∀ t ∈ uIoc (leafTime F G (a i) y) (leafTime F G (b i) y), (F.sectionPath y t).swap ∈ Y) :
    (∑ i ∈ I, ∫⁻ x in A i, meanTurn (physicalTurns F G g (a i) (b i)) μ x) ≤
      ENNReal.ofReal l * (phaseVariation g Y +
        (∑ i ∈ I, ∫⁻ x in X i, endExcess F G g (a i) (b i) B x) +
          ENNReal.ofReal (2 * B) * ∑ i ∈ I, volume (A i)) :=
  Gap.turn_budget h hg ord nb μ support ma mx padded my cover

open Gap in
example {v w : Point → ℝ} {s r : ℝ} {F : TransverseFlow v s} {G : TransverseFlow w r}
    (h : TransversePair F G) (a b : ℝ) {d l : ℝ}
    (nd : 0 ≤ d) (pl : 0 < l) {D H : ℝ → ℂ}
    (md : Measurable D) (ud : ∀ t, ‖D t‖ = 1) (mh : Measurable H) (uh : ∀ t, ‖H t‖ = 1)
    {E : ℝ → ℝ≥0∞} (me : Measurable E)
    {A X : Set ℝ} (ma : MeasurableSet A) (mx : MeasurableSet X)
    (padded : ∀ x ∈ A, ∀ t ∈ Icc 0 l, x + t ∈ X) {Q : ℝ → ℝ}
    (cost : ∀ t ∈ X, ‖D (carryX F G a b t) - H t * gridPhase (Q t)‖ₑ ≤ E t)
    {U V Z W R : Set ℝ} (dis : Disjoint Z A) (start : Z ∪ A ⊆ U)
    (finish : V ⊆ carryX F G a b '' A ∪ R ∪ W) :
    clippedValue D d l V + clippedValue H d l Z ≤
      clippedValue H d l U + ENNReal.ofReal d * volume W +
        (anchorFee F G a b d l A X Q E + clippedValue D d l R) :=
  Gap.clipped_step h a b nd pl md ud mh uh me ma mx padded cost dis start finish

example {n : ℕ} {L x δ p q S σ η : ℝ} {P : Packing (Fin n) L L} {B τ y l u z i j : ℝ}
    (runs : Gap.PrincipalRuns P δ p x q S σ B η τ y l u z i j)
    (hl : 0 ≤ L) (hp : 0 < δ) (cap : δ ≤ slopeCutoffAngle) (px : 0 < x) :
    ∃ s v M α N k K J A ρ ξ D h γ Z : ℝ,
      ∃ (f : Matched P x s v δ M α N k K J A ρ ξ D h γ Z) (R : Joint.Index f → Work),
        Gap.RunBudget f R p q S σ η ∧ (∀ dir, Gap.FieldControl f R dir p q S η) ∧
        Gap.RunBand f R true p q y l u (B * x ^ 12) (η * x ^ 24) (τ * x ^ 12) ∧
        Gap.RunBand f R false p q z i j (B * x ^ 12) (η * x ^ 24) (τ * x ^ 12) :=
  Gap.PrincipalRuns.fields runs hl hp cap px

example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z : ℝ} {P : Packing (Fin n) L L}
    {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z} {R : Joint.Index f → Work}
    {p q y l u B H τ : ℝ} {j : Bool}
    (band : Gap.RunBand f R j p q y l u B H τ)
    (hy : y ∈ Icc 0 L) (pb : 0 < B) :
    ∃ V : Set ℝ, MeasurableSet V ∧ volume V ≤ ENNReal.ofReal (18 * H) ∧
      ∀ z ∈ Icc l u, z ∉ V → ∀ right : Bool, ∃ I : Set ℝ, OrdConnected I ∧ I.Nonempty ∧
        I ⊆ (if right then Icc (y + B) L else Icc 0 (y - B)) ∧
        Gap.runError f R j p q y z right I ≤ ENNReal.ofReal (3 * τ) :=
  Gap.RunBand.error band hy pb

example {v : Point → ℝ} {s C : ℝ} {F : TransverseFlow v s}
    {d : TransportDirection} {Z : Point → ℝ} {ν : Measure Point}
    (control : Gap.Localizes d F Z ν C) (h w : ℝ) (nw : 0 ≤ w)
    (k : Point → ℝ) (near : ∀ z, |k z - h| ≤ w) :
    (∫⁻ z, ENNReal.ofReal |Z (Gap.endpoint d F (k z) z) - Z (Gap.endpoint d F h z)|
      ∂Gap.flightMeasure F h) ≤
      ENNReal.ofReal (2 * w) * ν univ +
        ENNReal.ofReal C * (ENNReal.ofReal (2 * w) * ∫⁻ t, lineFlux v t) :=
  control.2.1.2 h w nw k near

example {v : Point → ℝ} {s h u : ℝ} (F : TransverseFlow v s)
    (hv : ContDiff ℝ 1 v) (hu : u ∈ Set.uIcc 0 h) :
    (Gap.flightMeasure F h).map (Gap.arrival F u) ≤ volume :=
  Gap.flight_marginal F hv hu

example {v : Point → ℝ} {s : ℝ} (F : TransverseFlow v s)
    (hv : ContDiff ℝ 1 v) (h : ℝ) {g : Point → Point → ℝ≥0∞}
    (mg : Measurable (Function.uncurry g)) :
    (∫⁻ z, g (Gap.arrival F 0 z) (Gap.arrival F h z) ∂Gap.flightMeasure F h) =
      ∫⁻ z, g (Gap.arrival F (-h) z) (Gap.arrival F 0 z) ∂Gap.flightMeasure F (-h) :=
  Gap.flight_reverse F hv h mg

example {H q ε ξ : ℝ} (pq : 0 < q) (pe : 0 < ε) (nf : 0 ≤ ξ)
    (fine : 48 * ξ * ((diskArea 200).toReal * H) ≤ ε * q)
    (G Z : ℝ) (ng : 0 ≤ G) (nz : 0 ≤ Z) :
    ∀ᶠ x : ℝ in atTop, ∀ b w : ℝ, q / x ^ 6 ≤ b → 0 ≤ w → w ≤ H * x ^ 18 →
      ENNReal.ofReal (G * x ^ 23) + ENNReal.ofReal (Z * x ^ 23) +
        ENNReal.ofReal (24 * ξ * ((diskArea 200).toReal * w) / b) ≤
        ENNReal.ofReal (ε * x ^ 24) :=
  Gap.label_scale pq pe nf fine G Z ng nz

example (J : ℕ → Set ℝ) {ε : ℝ} (step : ℕ → Gap.Step ε) {n s t : ℕ} {p x y : ℝ}
    (intervals : ∀ i ≤ n, OrdConnected (J i)) (shared : ∀ i ≤ n, p ∈ J i)
    (px : p ≤ x) (xy : x ≤ y) (out : x ∉ J 0)
    (a : Gap.First J x s) (b : Gap.First J y t) (tn : t ≤ n)
    (growth : ∀ i < n, (step i).turn = some 0)
    (gain : ∀ i < n, volume (Gap.arrivals J i) ≤ ENNReal.ofReal (step i).gain) :
    y - x ≤ t * ε - s * ε + ε + ∑ i ∈ Finset.range n, ((step i).cost + (step i).error) :=
  Gap.first_speed J step intervals shared px xy out a b tn growth gain

open Gap in
example {n : ℕ} {L δ σ γ r l : ℝ} {P : Packing (Fin n) L L}
    (G : TransverseFlow (TransportDirection.horizontal.sectionVelocity
      (capVelocity P.pinwheelCompletion δ)) r) (shape : PhaseAngles P δ σ γ)
    (hl : 0 ≤ L) (hs : δ ≤ slopeCutoffAngle) (pl : 0 < l) (a : ℝ)
    {A X : Set ℝ} (ma : MeasurableSet A) (mx : MeasurableSet X)
    (padded : ∀ x ∈ A, ∀ t ∈ Icc 0 l, x + t ∈ X)
    (inside : ∀ t ∈ X, onLeaf G a t ∈ rect L L) {w : ℂ} (unit : ‖w‖ = 1) :
    (∫⁻ x in A, ENNReal.ofReal (pairMean (leafCharacter P G γ a) (offsetPairs l) x)) ≤
      2 * (∫⁻ t in X, ENNReal.ofReal (affineError P.tile (highFrame γ) w (onLeaf G a t))) +
        ENNReal.ofReal (4 * π * |γ| ^ 3 * l) * volume A :=
  leaf_pair_trace G shape hl hs pl a ma mx padded inside unit

open Gap.TraceGrid in
example {L d : ℝ} {I : Finset ℕ} {T U V : ℕ → Set ℝ} (pd : 0 < d)
    (sub : ∀ i ∈ I, T i ⊆ U i \ V i)
    (hu : ∀ i ∈ I, OrdConnected (U i)) (bu : ∀ i ∈ I, BddBelow (U i) ∧ BddAbove (U i))
    (hv : ∀ i ∈ I, OrdConnected (V i)) (bv : ∀ i ∈ I, BddBelow (V i) ∧ BddAbove (V i)) :
    (∑ k ∈ selected L d I T, volume (cell d k.2)) ≤
      (∑ i ∈ I, volume (U i \ V i)) + I.card * ENNReal.ofReal (128 * d) :=
  Gap.TraceGrid.width pd sub hu bu hv bv

example {J : Finset (ℕ × ℕ)} {Y : ℕ × ℕ → ℝ} {d s γ : ℝ}
    (pd : 0 < d) (hs : |s| ≤ d) (small : 196 * |γ| ≤ 1)
    (sep : ∀ k ∈ J, ∀ l ∈ J, k.2 = l.2 → k.1 ≠ l.1 → 14 * d < |Y k - Y l|)
    {Q : ℕ × ℕ → Set Point} (sub : ∀ k ∈ J, Q k ⊆ Gap.TraceGrid.tube d s γ k.2 (Y k))
    (z : Point) : (∑ k ∈ J, (Q k).indicator (fun _ => (1 : ℝ)) z) ≤ 7 :=
  Gap.TraceGrid.overlap pd hs small sep sub z

open Gap in
example {v w : Point → ℝ} {s r d shift a : ℝ}
    {F : TransverseFlow v s} {G : TransverseFlow w r} {z : Point}
    (pair : TransversePair F G) (dir : |shift| = d)
    (loc : z.2 ∈ uIoo (G.position z.1 a) (G.position z.1 a + 9 * shift)) :
    |leafX F G a (F.label z) - z.1| ≤ 6 * d :=
  TraceGrid.projection pair dir loc

open Gap Joint Gap.TraceGrid in
example {r₀ B C d b₀ radius : ℝ} (hu : r₀ < 1) (big : 1 ≤ B)
    (pc : 0 < C) (pd : 0 < d) (pb : 0 < b₀) (pr : 0 < radius) :
    let a := optimizer r₀
    let S := 2 * (1 - r₀) / a ^ 2
    ∃ ω > (0 : ℝ), ∀ η ∈ Ioc 0 ω, ∃ ε > (0 : ℝ), ∀ q ∈ Ioc 0 ε, ∀ᶠ x : ℝ in atTop,
    ∀ {n : ℕ} {L s r δ M α N k K J A ρ ξ D h γ Z : ℝ} {P : Packing (Fin n) L L}
      {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z} {R : Joint.Index f → Work}
      {p σ e β y : ℝ} {positive : Bool},
      1 ≤ L → x = rootScale L → P.waste ≤ C * x ^ 18 → 0 < p → |β| = p →
      4 * p ≤ 1 / x ^ 2 → σ ∈ Ioc 0 e → e ∈ Ioc 0 ε → y ∈ Icc 0 L →
      ClockBoard P δ p x a r₀ q B σ e positive → RunBudget f R p q S σ η →
      ∃ U : Set ℝ, MeasurableSet U ∧
        ENNReal.ofReal (2 * (2 * (radius * x ^ 12))) * volume U ≤
          ENNReal.ofReal (ω * x ^ 12) * ENNReal.ofReal (η * x ^ 24 / 4) ∧
        ∀ b ≥ b₀, ∀ err ≤ ω, ReturnTests f R p q S σ y β (d * x ^ 12) b err (ω * x ^ 12) U :=
  TraceGrid.return_tests hu big pc pd pb pr

open Gap Joint Gap.TraceGrid Gap.CoverGrid in
example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z : ℝ}
    {P : Packing (Fin n) L L} {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z}
    {R : Joint.Index f → Work} {p q S η y B τ a : ℝ}
    {side : Bool} {l u t short E v e b allowance : ℝ} {g stride d : ℕ}
    {ok : ℝ → Prop}
    (Msh : BandMesh f R false side p q y l u B (η * x ^ 24) (τ * x ^ 12) t
      short S η E g stride (stride * d) v e (a / x ^ 12) b allowance ok)
    {β radius err W pad width D' σ : ℝ}
    {k' : ℕ} {I : Finset ℕ} {U : Set ℝ}
    (ready : Ready P δ x p a S η τ radius err W pad d k')
    (shape : PhaseAngles P δ (4 * a / x ^ 12) β) (eq : |β| = p)
    (hl : 0 ≤ L) (hs : δ ≤ slopeCutoffAngle) (hy : y ∈ Icc 0 L)
    (board : Icc 0 L ⊆ Icc s r)
    (test : ∀ z, ok z → FlightTest (f true).flow (f false).flow r y (radius * x ^ 12)
      (1 / x ^ 2) (x ^ 11) width U z)
    (hx : 8 ≤ x) (pa : 0 < a) (ps : 0 < S) (pk : 0 < stride) (pd : 0 < d) (pg : 0 < g)
    (len : b = g / (d : ℝ)) (sb : b ≤ 1 / 4) (step : |stride * v| = x ^ 12 / (d * a))
    (small : 4 * p ≤ 1 / x ^ 2) (tilt : p * x ^ 6 ∈ Icc (√(2 * a) / 2) (2 * √(2 * a)))
    (reach : b ≤ radius * a) (fine : 1 / (d : ℝ) ≤ b ^ 3)
    (window : 64 * D' ≤ 2 * b ^ 2 * x ^ 12 / a)
    (fineStep : 1 ≤ d * a) (history : Msh.history ≤ ENNReal.ofReal (err * x ^ 36))
    (flux : (∫⁻ t, lineFlux (returnVelocity P δ) t) ≤ ENNReal.ofReal (b ^ 3 * x ^ 24))
    (nw : 0 ≤ width) (mu : MeasurableSet U)
    (tests : ReturnTests f R p q S σ y β D' b err width U)
    (prior : ∀ i ∈ I, ∃ u ∈ Msh.nodes.wholeStarts, u + g = i)
    (last : Msh.nodes.m ∉ I) :
    let m := 50 * b ^ 2 * x ^ 12 / a
    (∑ i ∈ I, ∫⁻ z in Msh.returnCore m (64 * D') i (i - g),
      ENNReal.ofReal (pairMean (Msh.character β i) (offsetPairs (64 * D')) z)) ≤
        ENNReal.ofReal ((7 + 1024 * S) * b ^ 3 * x ^ 24) :=
  Msh.end_traces ready shape eq hl hs hy board test hx pa ps pk pd pg len sb step small tilt
    reach fine window fineStep history flux nw mu tests prior last

open Gap Joint Gap.TraceGrid Gap.CoverGrid in
example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z : ℝ}
    {P : Packing (Fin n) L L} {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z}
    {R : Joint.Index f → Work} {p q S η y B τ a : ℝ}
    {side : Bool} {l u t short E v e b allowance : ℝ} {g stride d : ℕ}
    {ok : ℝ → Prop}
    (Msh : BandMesh f R false side p q y l u B (η * x ^ 24) (τ * x ^ 12) t
      short S η E g stride (stride * d) v e (a / x ^ 12) b allowance ok)
    {β radius err W pad width D' σ r₀ H ε q' D₀ u' e' : ℝ}
    {k' : ℕ} {U : Set ℝ} {positive : Bool}
    (ready : Ready P δ x p a S η τ radius err W pad d k')
    (scale : x = rootScale L) (opt : a = optimizer r₀)
    (band : PhaseBand P r₀ H ε β) (hL : 1 ≤ L)
    (clock : ClockBoard P δ p x a r₀ q' D₀ u' e' positive)
    (small : 4 * p ≤ 1 / x ^ 2) (cover : u - l + 4 * p * L ≤ H * x ^ 24)
    (off : Msh.OffReadings (4 * a / x ^ 12)) (span : u - l ≤ (S + 1) * x ^ 24)
    (hy : y ∈ Icc 0 L) (board : Icc 0 L ⊆ Icc s r)
    (test : ∀ z, ok z → FlightTest (f true).flow (f false).flow r y (radius * x ^ 12)
      (1 / x ^ 2) (x ^ 11) width U z)
    (hx : 8 ≤ x) (pa : 0 < a) (ps : 0 < S) (pk : 0 < stride) (pd : 0 < d) (pg : 0 < g)
    (len : b = g / (d : ℝ)) (sb : b ≤ 1 / 4) (step : |stride * v| = x ^ 12 / (d * a))
    (reach : b ≤ radius * a) (fine : 1 / (d : ℝ) ≤ b ^ 3)
    (window : 64 * D' ≤ 2 * b ^ 2 * x ^ 12 / a)
    (fineStep : 1 ≤ d * a) (history : Msh.history ≤ ENNReal.ofReal (err * x ^ 36))
    (flux : (∫⁻ t, lineFlux (returnVelocity P δ) t) ≤ ENNReal.ofReal (b ^ 3 * x ^ 24))
    (nw : 0 ≤ width) (mu : MeasurableSet U)
    (tests : ReturnTests f R p q S σ y β D' b err width U)
    (pos : 0 ≤ ε) (na : 0 ≤ η) (cheap : err ≤ b ^ 3) (price : lowPrice a S ε η x d ≤ b)
    {I : Finset ℕ} (sub : I ⊆ Msh.nodes.wholeStarts) (last : ∀ i ∈ I, i + g ≠ Msh.nodes.m)
    {V : ℕ → Set ℝ} (mv : ∀ i ∈ I, MeasurableSet (V i))
    (keep : ∀ i ∈ I, V i ⊆ Msh.trimmed pad (64 * D') i (i + g))
    (deep : ∀ i ∈ I, ∀ z ∈ V i,
      let u := carryX (f true).flow (f false).flow (Msh.labelsAt i) (Msh.labelsAt (i + g)) z
      let m := 50 * b ^ 2 * x ^ 12 / a
      Icc (u - m) (u + 64 * D' + m) ⊆ (Msh.intervals (i + g)).run side)
    {Q : ℕ → ℝ → ℝ} (mq : ∀ i ∈ I, Measurable (Q i)) :
    let F := (f true).flow
    let G := (f false).flow
    let c := Msh.labelsAt
    let cut := 4 * a / x ^ 12
    let low := fun i => physicalTurns F G (phaseSource P β cut) (c i) (c (i + g))
    let raw := fun i => physicalTurns F G (binarySource P β cut) (c i) (c (i + g))
    let phase := fun i z => Msh.character β i z * gridPhase (Q i z)
    (∑ i ∈ I, ∫⁻ z in V i, ENNReal.ofReal (pairMean (phase i) (offsetPairs (64 * D')) z)) ≤
      ENNReal.ofReal ((9 + 1024 * S + 2 * π) * b ^ 3 * x ^ 24) +
      ENNReal.ofReal (4 * π) * ∑ i ∈ I, ∫⁻ z in windowPoints (64 * D') (V i),
        ENNReal.ofReal |raw i z - (Q i z + low i z)| :=
  Msh.end_prediction ready scale opt band hL clock small cover off span hy board test hx pa ps
    pk pd pg len sb step reach fine window fineStep history flux nw mu tests pos na cheap price
    sub last mv keep deep mq

open Gap Joint Gap.TraceGrid Gap.CoverGrid in
example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z : ℝ}
    {P : Packing (Fin n) L L} {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z}
    {R : Joint.Index f → Work} {p q S η y B τ a : ℝ}
    {side : Bool} {l u t short E v e b allowance : ℝ} {g stride d : ℕ}
    {ok : ℝ → Prop}
    (Msh : BandMesh f R false side p q y l u B (η * x ^ 24) (τ * x ^ 12) t
      short S η E g stride (stride * d) v e (a / x ^ 12) b allowance ok)
    {r₀ H ε sign θ q' D₀ u' e' β radius err W pad width ζ : ℝ}
    {D' σ : ℝ} {k' : ℕ} {U : Set ℝ} {positive : Bool}
    (ready : Ready P δ x p a S η τ radius err W pad d k')
    (scale : x = rootScale L) (opt : a = optimizer r₀)
    (band : PhaseBand P r₀ H ε β) (hL : 1 ≤ L)
    (clock : ClockBoard P δ p x a r₀ q' D₀ u' e' positive)
    (small : 4 * p ≤ 1 / x ^ 2) (cover : u - l + 4 * p * L ≤ H * x ^ 24)
    (str : StripControl P (f false).flow x y sign H θ ε)
    (thin : Thin Msh.gaps Msh.gapStart Msh.gapEnd x H θ)
    (outward : ∀ z ∈ insideSpan L y side, sign * (z - y) ≤ 0)
    (nh : 0 ≤ H) (st : θ ∈ Ioc 0 1) (time : τ ∈ Ioc 0 (1 / ((stride * d : ℕ) * a)))
    (off : Msh.OffReadings (4 * a / x ^ 12)) (span : u - l ≤ (S + 1) * x ^ 24)
    (hy : y ∈ Icc 0 L) (board : Icc 0 L ⊆ Icc s r)
    (test : ∀ z, ok z → FlightTest (f true).flow (f false).flow r y (radius * x ^ 12)
      (1 / x ^ 2) (x ^ 11) width U z)
    (step : |stride * v| = x ^ 12 / (d * a)) (hx : 8 ≤ x) (pa : 0 < a) (ps : 0 < S)
    (pk : 0 < stride) (pd : 0 < d) (pg : 0 < g)
    (wide : d * a ≤ x) (large : 2 * (d * a) + 6 ≤ b ^ 3 * x)
    (len : b = g / (d : ℝ)) (sb : b ≤ 1 / 128) (fine : 1 / (d : ℝ) ≤ b ^ 3)
    (meshSmall : (256 * S + 1) * b ^ 2 ≤ 1) (reach : b ≤ radius * a)
    (window : 64 * D' ≤ 2 * b ^ 2 * x ^ 12 / a)
    (ne : 0 ≤ ζ) (flux : 24 * g * (∫⁻ t, lineFlux (returnVelocity P δ) t) ≤
      ENNReal.ofReal (ζ * x ^ 24))
    (base : Msh.blockHistory ≤ ENNReal.ofReal (2 * ζ * x ^ 36))
    (pos : 0 ≤ ε) (na : η ∈ Icc 0 b) (nt : τ ≤ b)
    (cheap : 16 * (a + 1) * ζ ≤ b ^ 3) (cost : err ∈ Icc 0 (b ^ 3))
    (low : lowPrice a (128 * S + 1) ε (η + 2 * τ) x d ≤ b)
    (extra : 25600 * √(2 * a) * (128 * S + 1) ≤ b * x ^ 6)
    (fineStep : 1 ≤ d * a) (history : Msh.history ≤ ENNReal.ofReal (err * x ^ 36))
    (nw : 0 ≤ width) (mu : MeasurableSet U)
    (tests : ReturnTests f R p q S σ y β D' b err width U)
    {I : Finset ℕ} (sub : I ⊆ Msh.nodes.wholeStarts) (growth : I ⊆ Msh.growth)
    (last : ∀ i ∈ I, i + g ≠ Msh.nodes.m)
    {V : ℕ → Set ℝ} (mv : ∀ i ∈ I, MeasurableSet (V i))
    (keep : ∀ i ∈ I, V i ⊆ Msh.trimmed pad (64 * D') i (i + g))
    (deep : ∀ i ∈ I, ∀ z ∈ V i,
      let u := carryX (f true).flow (f false).flow (Msh.labelsAt i) (Msh.labelsAt (i + g)) z
      let m := 50 * b ^ 2 * x ^ 12 / a
      Icc (u - m) (u + 64 * D' + m) ⊆ (Msh.intervals (i + g)).run side)
    (broad : b ^ 2 * x ^ 12 / a ≤ 64 * D')
    (room : ∀ i ∈ I, ENNReal.ofReal (64 * D') ≤ volume ((Msh.intervals i).run side))
    (regular : ∀ i ∈ I, Msh.blockError i ≤ ENNReal.ofReal (b ^ 2 / 128))
    (inside : ∀ i ∈ I, ∀ z ∈ V i, Icc z (z + 64 * D') ⊆ Msh.blockRun i g) :
    (∑ i ∈ I, volume (V i)) ≤
      ENNReal.ofReal (12288 * (52 + 2040 * S + 156 / a + 2 * π * (11 + 540 * S)) * b * x ^ 24) :=
  Msh.tested_width ready scale opt band hL clock small cover str thin outward nh st time off
    span hy board test step hx pa ps pk pd pg wide large len sb fine meshSmall reach window
    ne flux base pos na nt cheap cost low extra fineStep history nw mu tests sub growth last mv
    keep deep broad room regular inside

open Gap Joint Gap.TraceGrid Gap.CoverGrid in
example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z : ℝ}
    {P : Packing (Fin n) L L} {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z}
    {R : Joint.Index f → Work} {p q S η y B τ a : ℝ}
    {side : Bool} {l u t short E v e b allowance : ℝ} {g stride d : ℕ}
    {ok : ℝ → Prop}
    (Msh : BandMesh f R false side p q y l u B (η * x ^ 24) (τ * x ^ 12) t
      short S η E g stride (stride * d) v e (a / x ^ 12) b allowance ok)
    {w pad : ℝ} (pair : TransversePair (f true).flow (f false).flow)
    (hy : y ∈ Icc 0 L) (na : 0 ≤ velocity a x) (small : velocity a x ≤ 1 / 4)
    (slow : ∀ z, |TransportDirection.vertical.sectionVelocity
      (capVelocity P.pinwheelCompletion δ) z| ≤ velocity a x)
    (time : τ ∈ Icc 0 (b ^ 3 / a)) (np : 0 ≤ pad) (nw : 0 ≤ w)
    (px : 0 < x) (pa : 0 < a) (ps : 0 < S) (pp : 0 < p) (angle : p ≤ π)
    (tilt : p * x ^ 6 ≤ 2 * √(2 * a)) (pk : 0 < stride) (pd : 0 < d)
    (len : b = g / (d : ℝ)) (pb : 0 < b) (sb : b ≤ 1)
    (window : w ≤ 2 * b ^ 2 * x ^ 12 / a) (tiny : 65536 * (S + 1) * b ≤ S)
    (edges :
      let C := Msh.nodes.coarse
      ∀ q ∈ Icc 0 L, (∑ k ∈ Finset.range C.m, CoverGrid.edge (f false).flow (velocity a x) pad
        (Msh.labelsAt (C.node k)) (Msh.labelsAt (C.node (k + 1))) q) ≤ b ^ 3 * x ^ 24)
    (flux : (∫⁻ z, lineFlux (returnVelocity P δ) z) ≤ ENNReal.ofReal (b ^ 3 * x ^ 24))
    {I : Finset ℕ} (sub : I ⊆ Msh.nodes.wholeStarts) (growth : I ⊆ Msh.growth)
    (regular : ∀ i ∈ I, Msh.blockError i ≤ ENNReal.ofReal (b ^ 2 / 128))
    (lower : S * (a * x ^ 12) / 2 ≤ b * I.card)
    (upper : b * I.card ≤ 2 * (S * (a * x ^ 12))) :
    ENNReal.ofReal (S * x ^ 24 / 64) ≤
      ∑ i ∈ I, volume (Msh.testStarts pad (50 * b ^ 2 * x ^ 12 / a) w i) :=
  Msh.tested_lower pair hy na small slow time np nw px pa ps pp angle tilt pk pd len pb sb
    window tiny edges flux sub growth regular lower upper

open Gap Joint Gap.TraceGrid Gap.CoverGrid in
example {n : ℕ} {L x s r δ M α N k K J A ρ ξ D h γ Z : ℝ}
    {P : Packing (Fin n) L L} {f : Matched P x s r δ M α N k K J A ρ ξ D h γ Z}
    {R : Joint.Index f → Work} {p q S η y B τ a : ℝ}
    {side : Bool} {l u t short E v e b allowance : ℝ} {g stride d : ℕ}
    {ok : ℝ → Prop}
    (Msh : BandMesh f R false side p q y l u B (η * x ^ 24) (τ * x ^ 12) t
      short S η E g stride (stride * d) v e (a / x ^ 12) b allowance ok)
    {r₀ H ε sign θ q' D₀ u' e' β radius err W pad width ζ : ℝ}
    {D' σ : ℝ} {k' : ℕ} {U : Set ℝ} {positive : Bool}
    (ready : Ready P δ x p a S η τ radius err W pad d k')
    (scale : x = rootScale L) (opt : a = optimizer r₀)
    (band : PhaseBand P r₀ H ε β) (hL : 1 ≤ L)
    (clock : ClockBoard P δ p x a r₀ q' D₀ u' e' positive)
    (small : 4 * p ≤ 1 / x ^ 2) (cover : u - l + 4 * p * L ≤ H * x ^ 24)
    (str : StripControl P (f false).flow x y sign H θ ε)
    (thin : Thin Msh.gaps Msh.gapStart Msh.gapEnd x H θ)
    (outward : ∀ z ∈ insideSpan L y side, sign * (z - y) ≤ 0)
    (nh : 0 ≤ H) (st : θ ∈ Ioc 0 1) (time : τ ∈ Ioc 0 (1 / ((stride * d : ℕ) * a)))
    (off : Msh.OffReadings (4 * a / x ^ 12)) (span : u - l ≤ (S + 1) * x ^ 24)
    (hy : y ∈ Icc 0 L) (board : Icc 0 L ⊆ Icc s r)
    (test : ∀ z, ok z → FlightTest (f true).flow (f false).flow r y (radius * x ^ 12)
      (1 / x ^ 2) (x ^ 11) width U z)
    (step : |stride * v| = x ^ 12 / (d * a)) (hx : 8 ≤ x) (pa : 0 < a) (ps : 0 < S)
    (pk : 0 < stride) (pd : 0 < d) (pg : 0 < g)
    (wide : d * a ≤ x) (large : 2 * (d * a) + 6 ≤ b ^ 3 * x)
    (len : b = g / (d : ℝ)) (sb : b ≤ 1 / 128) (fine : 1 / (d : ℝ) ≤ b ^ 3)
    (meshSmall : (256 * S + 1) * b ^ 2 ≤ 1) (reach : b ≤ radius * a)
    (window : 64 * D' ≤ 2 * b ^ 2 * x ^ 12 / a)
    (ne : 0 ≤ ζ) (flux : 24 * g * (∫⁻ t, lineFlux (returnVelocity P δ) t) ≤
      ENNReal.ofReal (ζ * x ^ 24))
    (base : Msh.blockHistory ≤ ENNReal.ofReal (2 * ζ * x ^ 36))
    (pos : 0 ≤ ε) (na : η ∈ Icc 0 b) (nt : τ ≤ b)
    (cheap : 16 * (a + 1) * ζ ≤ b ^ 3) (cost : err ∈ Icc 0 (b ^ 3))
    (low : lowPrice a (128 * S + 1) ε (η + 2 * τ) x d ≤ b)
    (extra : 25600 * √(2 * a) * (128 * S + 1) ≤ b * x ^ 6)
    (fineStep : 1 ≤ d * a) (history : Msh.history ≤ ENNReal.ofReal (err * x ^ 36))
    (nw : 0 ≤ width) (mu : MeasurableSet U)
    (tests : ReturnTests f R p q S σ y β D' b err width U)
    (duration : t = 2 * b) (shorter : short ≤ b)
    (broad : b ^ 2 * x ^ 12 / a ≤ 64 * D') (long : 1 ≤ S * (a * x ^ 12))
    (narrow : 12288 * (52 + 2040 * S + 156 / a + 2 * π * (11 + 540 * S)) * b < S / 64) :
    False :=
  Msh.mesh_conflict ready scale opt band hL clock small cover str thin outward nh st time off
    span hy board test step hx pa ps pk pd pg wide large len sb fine meshSmall reach window
    ne flux base pos na nt cheap cost low extra fineStep history nw mu tests duration shorter broad
    long narrow

open Gap in
example {C M α η radius : ℝ} (pc : 0 < C) (pm : 0 < M) (pa : 0 < α)
    (pn : 0 < η) (pr : 0 < radius) :
    ∃ W > (0 : ℝ), ∀ᶠ x : ℝ in atTop, ∀ {n : ℕ} {L δ s r y : ℝ}
      {P : Packing (Fin n) L L}, L = x ^ 30 → P.waste ≤ C * x ^ 18 →
      1 / x ^ 2 ≤ δ → δ ≤ slopeCutoffAngle → s ≤ -1 → L ≤ r → y ∈ Icc 0 L →
      ∀ G : TransverseFlow (TransportDirection.horizontal.sectionVelocity
          (capVelocity P.pinwheelCompletion δ)) s,
      ∃ U : Set ℝ, MeasurableSet U ∧
        ENNReal.ofReal (2 * (2 * (radius * x ^ 12))) * volume U ≤
          ENNReal.ofReal (W * x ^ 11) * ENNReal.ofReal (η * x ^ 24 / 4) ∧
        ∀ z : Point, z.1 ∈ Icc 0 L → G.position y (G.label z.swap) ∈ Icc 0 L →
          G.label z.swap ∉ U → horizontalFlat P.pinwheelCompletion M (1 / x ^ 6) α z :=
  flat_sample pc pm pa pn pr

example {a b S x m w err M₀ : ℝ} {N : ℕ} {G D : ℝ≥0∞}
    (px : 0 < x) (pa : 0 < a) (ps : 0 < S) (pb : 0 < b) (sb : b ≤ 1)
    (nm : 0 ≤ m) (nw : 0 ≤ w) (cost : err ∈ Icc 0 (b ^ 3))
    (margin : m ≤ M₀ * b * x ^ 12 / a) (window : w ≤ 2 * b ^ 2 * x ^ 12 / a)
    (count : (N : ℝ) ≤ x ^ 12)
    (gain : G ≤ ENNReal.ofReal ((128 * S + 1) * b ^ 3 * x ^ 24))
    (drift : D ≤ ENNReal.ofReal (3 * b ^ 3 * x ^ 24)) :
    ENNReal.ofReal (b ^ 2) * (G +
      ENNReal.ofReal (5 * err * x ^ 24 + N * (8 * w + 4 * m))) +
      (ENNReal.ofReal (err * x ^ 24) + ENNReal.ofReal (2 * Real.pi) * D) ≤
    ENNReal.ofReal ((128 * S + 7 + (16 + 4 * M₀) / a + 6 * Real.pi) * b ^ 3 * x ^ 24) :=
  Gap.across_price px pa ps pb sb nm nw cost margin window count gain drift

example {n g : ℕ} {X : Finset ℕ} (C : Gap.NodeChain (Gap.stepNodes n g X))
    (F : ℕ → ℕ → ℝ≥0∞) :
    (∑ k ∈ Finset.range C.coarse.m, F (C.coarse.node k) (C.coarse.node (k+1))) =
      (∑ i ∈ C.wholeStarts, F i (i+g)) +
      (∑ i ∈ Finset.range C.m \ C.steps (Gap.stepStarts n g X), F i (i+1)) :=
  C.coarse_sum F

example {n g : ℕ} {X : Finset ℕ} (C : Gap.NodeChain (Gap.stepNodes n g X)) :
    C.coarse.m * g ≤ 2 * C.m :=
  C.coarse_size

example {l ε x : ℝ} {n : ℕ} (J : ℕ → Set ℝ) (step : ℕ → Gap.Step ε)
    (pl : 0 < l) (pe : 0 ≤ ε)
    (intervals : ∀ i ≤ n, OrdConnected (J i))
    (gain : ∀ i < n, volume (Gap.arrivals J i) ≤ ENNReal.ofReal (step i).gain)
    (fine : ε + ∑ i ∈ Finset.range n, ((step i).cost + (step i).error) ≤ l / 6)
    (inside : Icc (x - 3 * l) (x + 4 * l) ⊆ J n)
    {i : ℕ} (h : i ≤ n) (near : ↑(n - i) * ε ≤ l) :
    Icc (x - l) (x + 2 * l) ⊆ J i :=
  Gap.terminal_slab J step pl pe intervals gain fine inside h near

example {ι : Type*} (s : Finset ι) (I : ι → Set ℝ)
    (hi : ∀ i ∈ s, OrdConnected (I i)) (lo : ∀ i ∈ s, BddBelow (I i))
    (up : ∀ i ∈ s, BddAbove (I i)) (d : ι → ℝ)
    {l : ℝ} (hl : 0 ≤ l) (Z : Set ℝ)
    (μ : Measure Point) [IsProbabilityMeasure μ]
    (support : ∀ᵐ z ∂μ, z ∈ Icc (0 : ℝ) l ×ˢ Icc (0 : ℝ) l) :
    let H := fun y => ∑ i ∈ s, d i * (I i).indicator (fun _ => (1 : ℝ)) y
    (∫⁻ x in Z, Gap.meanTurn H μ x) ≤ ENNReal.ofReal ((∑ i ∈ s, |d i|) * (2 * l)) :=
  Gap.reset_window s I hi lo up d hl Z μ support

example {K b : ℝ} (pk : 1 ≤ K) (pb : 0 < b) (sb : b ≤ 1 / 16)
    (o : Gap.Observations K b) : o.ν.real univ ≤ 624 * K * b * o.T :=
  Gap.swept_width pk pb sb o

example {r : ℝ} (hr : 0 < r) (hu : r < 1) (h : Gap.SamplingHypothesis r) :
    Gap.StrictGap r :=
  Gap.strict_of_sampling hr hu h

end SharpWaste

example {a b : ℝ} {m n : ℕ} (P : Packing (Fin n) a b) (h : m ≤ n) (i : Fin m) :
    (P.firstTiles h).tile i = P.tile (Fin.castLE h i) := rfl

open WastedSpace.Staircase in
example {w h : ℝ} {n : ℕ} {A : Set ℝ} (p : Fits A (box w h) n) :
    ∃ P : Packing (Fin n) w h, ∀ i, (P.tile i).angle ∈ A :=
  p.toPackingExact

section Orientations

open WastedSpace

example {a b : ℝ} {m n i j : ℕ} {P : Packing (Fin n) a b} (angles : P.UsesAtMost i)
    (h : m ≤ n) (le : i ≤ j) : (P.firstTiles h).UsesAtMost j :=
  (angles.firstTiles h).mono le

example {L : ℝ} (hL : 4000000 ^ 3 ≤ L) :
    orientationWaste 2 L ≤ 36 * L ^ (2 / 3 : ℝ) :=
  two_orientation_upper hL

example {L : ℝ} (hL : 2000 ^ 5 ≤ L) :
    orientationWaste 3 L ≤ 1800 * L ^ (3 / 5 : ℝ) :=
  three_orientation_upper hL

example {L : ℝ} (hL : 2000 ^ 5 ≤ L) :
    minimumWaste L ≤ 1800 * L ^ (3 / 5 : ℝ) :=
  minimumWaste_three_fifths_upper hL

example :
    ∃ c > (0 : ℝ), ∀ {δ L : ℝ}, 0 < δ → 1 / δ ≤ L → 2000 ^ 5 ≤ L →
      δ ≤ integerDistance L → ∀ j : ℕ, 3 ≤ j →
      c * δ ^ (3 / 5 : ℝ) * L ^ (3 / 5 : ℝ) ≤ minimumWaste L ∧
      minimumWaste L ≤ orientationWaste j L ∧
      orientationWaste j L ≤ 1800 * L ^ (3 / 5 : ℝ) :=
  orientationWaste_three_fifths

example :
    ∃ B > (0 : ℝ), ∃ η > (0 : ℝ), ∀ {k n : ℕ} {ε : ℝ}, 1 ≤ k → k ^ 2 < n →
      0 < ε → ε ≤ η → ∀ P : Packing (Fin n) (k + ε) (k + ε),
      ∃ i j, orientation (P.tile i).angle ≠ orientation (P.tile j).angle ∧
        (P.tile i).inclination ≤ B * ε ∧ (P.tile j).inclination ≤ B * ε :=
  extra_two_small_orientations

example :
    ∃ B > (0 : ℝ), ∃ η > (0 : ℝ), ∀ {k n : ℕ} {ε : ℝ}, 1 ≤ k → k ^ 2 < n →
      0 < ε → ε ≤ η → ∀ P : Packing (Fin n) (k + ε) (k + ε), P.UsesAtMost 2 →
      ∀ i, (P.tile i).inclination ≤ B * ε :=
  two_orientation_extra_tilt

example :
    ∃ c > (0 : ℝ), ∀ {k n : ℕ} {L : ℝ}, 1 ≤ k → k ^ 2 < n →
      ∀ P : Packing (Fin n) L L, 0 ≤ L → P.UsesAtMost 1 → c ≤ L - k :=
  one_orientation_extra_lower

example {k m : ℕ} (hm : m ≤ k) :
    ∃ P : Packing (Fin (k ^ 2 + m)) (k + 1) (k + 1), P.UsesAtMost 1 :=
  one_orientation_extra_upper hm

example :
    ∃ c > (0 : ℝ), ∀ {k n : ℕ} {ε : ℝ}, 1 ≤ k → k ^ 2 < n →
      0 < ε → ε ≤ GridTile.retentionThreshold → ∀ P : Packing (Fin n) (k + ε) (k + ε),
      ∀ b : ℝ, (∀ i, (P.tile i).inclination ≤ b) → c ≤ b ^ 2 * k * ε :=
  extra_inclination_lower

example :
    ∃ c > (0 : ℝ), ∀ {k n : ℕ} {L : ℝ}, 1 ≤ k → k ^ 2 < n →
      ∀ P : Packing (Fin n) L L, 0 ≤ L → P.UsesAtMost 2 →
        c * (k : ℝ) ^ (-(1 / 3) : ℝ) ≤ L - k :=
  two_orientation_first_lower

example :
    ∃ c > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      ∀ {L : ℝ} (P : Packing (Fin (k ^ 2 + m)) L L), 0 ≤ L → P.UsesAtMost 2 →
        c * ((k : ℝ) ^ (-(1 / 3) : ℝ) + m / (k : ℝ)) ≤ L - k :=
  two_orientation_extra_lower

example :
    ∃ c > (0 : ℝ), ∀ (k : ℕ) (r : ℝ), 1 ≤ k → 0 ≤ r → r < c →
      orientationPackingNumber 1 (k + r) = k ^ 2 ∧
      orientationWaste 1 (k + r) = 2 * k * r + r ^ 2 :=
  one_orientation_grid_plateau

example :
    ∃ c > (0 : ℝ), ∀ (k : ℕ) (r : ℝ), 1 ≤ k → 0 ≤ r →
      r < c * (k : ℝ) ^ (-(1 / 3) : ℝ) →
      orientationPackingNumber 2 (k + r) = k ^ 2 ∧
      orientationWaste 2 (k + r) = 2 * k * r + r ^ 2 :=
  two_orientation_grid_plateau

example :
    ∃ C > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      ∃ L ≥ (k : ℝ), L - k ≤ C * ((k : ℝ) ^ (-(1 / 3) : ℝ) + m / (k : ℝ)) ∧
        ∃ (β : ℝ) (P : Packing (Fin (k ^ 2 + m)) L L),
          ∀ i, (P.tile i).angle = 0 ∨ (P.tile i).angle = β :=
  two_orientation_extra_upright

example :
    ∃ C > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      ∃ L ≥ (k : ℝ), L - k ≤ C * ((k : ℝ) ^ (-(1 / 3) : ℝ) + m / (k : ℝ)) ∧
        ∃ P : Packing (Fin (k ^ 2 + m)) L L, P.UsesAtMost 2 :=
  two_orientation_extra_upper

example :
    ∃ C > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      ∃ L ≥ (k : ℝ), L - k ≤ C * ((k : ℝ) ^ (-(2 / 5) : ℝ) + m / (k : ℝ)) ∧
        ∃ P : Packing (Fin (k ^ 2 + m)) L L, P.UsesAtMost 3 :=
  three_orientation_extra_upper

example :
    ∃ C > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      minimumSide (k ^ 2 + m) - k ≤ C * ((k : ℝ) ^ (-(2 / 5) : ℝ) + m / (k : ℝ)) :=
  minimumSide_extra_upper

example {k : ℕ} (hk : 6 ≤ k) :
    let q := ⌊Real.sqrt (2 * (k : ℝ))⌋₊
    let L : ℝ := k - (1 / (q : ℝ)) ^ 3
    0 ≤ L ∧ L < k ∧ ∃ β : ℝ, Staircase.Fits {0, β} (Staircase.box L L)
      ((k : ℝ) ^ 2 - (4 * Real.sqrt (2 * k) + 2)) :=
  Goebel.Bands.compression_fits hk

example {k : ℕ} (hk : 1 ≤ k) :
    let L := (k : ℝ) - 1 / Real.sqrt k
    ∃ β : ℝ, Staircase.Fits {0, β} (Staircase.box L L) ((k : ℝ) ^ 2 - (9 * Real.sqrt k + 6)) :=
  Goebel.Bands.prescribed_shortfall hk

example {k : ℕ} (hk : 1 ≤ k) :
    (packingDeficiency k : ℝ) ≤ 4 * Real.sqrt (2 * k) + 2 :=
  Deficiency.packingDeficiency_sqrt_upper hk

example {k : ℕ} {r : ℝ}
    (hk : 1 ≤ k) (hr : 0 ≤ r) (lt : r < 1) :
    orientationWaste 2 (k + r) ≤ 5 * min (k * r) ((k : ℝ) ^ (2 / 3 : ℝ)) :=
  two_orientation_above_upper hk hr lt

example {L : ℝ} (hL : 0 ≤ L) :
    orientationWaste 2 L ≤ 5 * L ^ (2 / 3 : ℝ) :=
  two_orientation_all_sides hL

example {k : ℕ} {r : ℝ}
    (hk : 1 ≤ k) (hr : 0 < r) (half : r ≤ 1 / 2) :
    orientationWaste 2 (k - r) ≤
      9 * max (Real.sqrt k) (((k : ℝ) ^ 2 * r) ^ (1 / 3 : ℝ)) :=
  two_orientation_below_upper hk hr half

example {k : ℕ} (hk : 1 ≤ k) :
    ∃ L : ℝ, 0 ≤ L ∧ L < k ∧
      (k : ℝ) ^ 2 - orientationPackingNumber 2 L ≤ 4 * Real.sqrt (2 * k) + 2 :=
  two_orientation_compression hk

example {k m : ℕ}
    (hk : 1 ≤ k) (hm : m ≤ k) :
    ∃ L : ℝ, 0 ≤ L ∧ L ≤ k ∧
      L ^ 2 - ((k ^ 2 - m : ℕ) : ℝ) ≤
        min (m : ℝ) (9 * max (Real.sqrt k) (((k : ℝ) * m) ^ (1 / 3 : ℝ))) ∧
      ∃ P : Packing (Fin (k ^ 2 - m)) L L, P.UsesAtMost 2 :=
  two_orientation_deletions_upper hk hm

example :
    ∃ C > (0 : ℝ), ∀ {k n : ℕ} {r b : ℝ}, 0 ≤ r → r < 1 → 0 < b →
      ∀ P : Packing (Fin n) (k + r) (k + r),
        (∀ i, (P.tile i).inclination = 0 ∨ b ≤ (P.tile i).inclination) →
        r * b * (k + r) / (b + C * r) ≤ P.waste :=
  waste_of_inclination_gap

example (S : Finset Real.Angle) {r : ℝ} (hr : 0 < r) (hr' : r < 1) :
    ∃ c > (0 : ℝ), ∀ {k n : ℕ} (P : Packing (Fin n) (k + r) (k + r)),
      (∀ i, orientation (P.tile i).angle ∈ S) → c * (k + r) ≤ P.waste :=
  fixed_orientations_linear S hr hr'

example (S : Finset Real.Angle) :
    ∃ δ > (0 : ℝ), ∃ c > (0 : ℝ), ∀ {k n : ℕ} {r : ℝ},
      1 ≤ k → k ^ 2 < n → 0 < r → r < 1 → ∀ P : Packing (Fin n) (k + r) (k + r),
      (∀ i, orientation (P.tile i).angle ∈ S) → δ ≤ r ∧ c * (k + r) ≤ P.waste :=
  fixed_orientations_above_grid S

example (S : Finset Real.Angle) :
    ∃ c > (0 : ℝ), ∀ᶠ L : ℝ in atTop, (¬∃ k : ℕ, L = k) →
      ∀ {n : ℕ} (P : Packing (Fin n) L L), (∀ i, orientation (P.tile i).angle ∈ S) →
      ∃ T : ℝ, 0 ≤ T ∧ T < L ∧ (⌊L⌋₊ ^ 2 < n → T = L - c) ∧
        ∃ (β : ℝ) (Q : Packing (Fin n) T T), ∀ i, (Q.tile i).angle = 0 ∨ (Q.tile i).angle = β :=
  fixed_orientations_improvement S

example :
    ∃ c > (0 : ℝ), ∀ {L : ℝ} {k n : ℕ} (P : Packing (Fin n) L L) {r θ b : ℝ},
      1 ≤ L → L = k + r → 0 ≤ r → r ≤ 1 → 0 < b → b ≤ 1 →
      (∀ i, |θ| ≤ (P.tile i).inclination) → Chords.separated P θ b →
      c * L * min r (b * (1-r)) ≤ P.waste :=
  Chords.chord_bound

example :
    ∃ c > (0 : ℝ), ∀ {L : ℝ} {k n : ℕ} (P : Packing (Fin n) L L) {r : ℝ},
      1 ≤ L → L = k + r → 0 ≤ r → r ≤ 1 → P.UsesAtMost 2 →
      ∀ i, c * L * min r ((P.tile i).inclination * (1-r)) ≤ P.waste :=
  Chords.two_angle_chord

example :
    ∃ c > (0 : ℝ), ∀ {L : ℝ} {k : ℕ} {r : ℝ}, 1 ≤ L → L = k + r → 0 ≤ r → r ≤ 1 →
      c * L * min r (1-r) ≤ orientationWaste 1 L ∧ orientationWaste 1 L ≤ 2 * L * r :=
  one_orientation_bounds

example :
    ∃ c > (0 : ℝ), ∀ {L : ℝ}, 1 ≤ L →
      c * L * integerDistance L ≤ orientationWaste 1 L ∧ orientationWaste 1 L ≤ 2 * L :=
  one_orientation_linear

example :
    ∃ B > (0 : ℝ), ∃ δ > (0 : ℝ), ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      1 ≤ L → ∀ {t : ℝ}, 0 < t → t ≤ δ → (∀ i, (P.tile i).inclination ≤ t) →
      P.angularEnergy ≤ B * (P.waste + t * P.waste ^ 2) :=
  BoundedTilt.exists_energy_bound

example :
    ∃ B > (0 : ℝ), ∃ δ > (0 : ℝ), ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      1 ≤ L → ∀ {t : ℝ}, 0 < t → t ≤ δ → (∀ i, (P.tile i).inclination ≤ t) →
      L * integerDistance L ≤ B * (P.waste + t * P.waste ^ 2) :=
  BoundedTilt.exists_defect_bound

example :
    ∃ c > (0 : ℝ), ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      1 ≤ L → P.UsesAtMost 2 →
      ∀ i, c * (L * integerDistance L) * (P.tile i).inclination ≤ P.waste :=
  two_orientation_tilt

example :
    ∃ c > (0 : ℝ), ∀ {L : ℝ}, 1 ≤ L →
      let p := L * integerDistance L
      c * min p (p ^ (2 / 3 : ℝ)) ≤ orientationWaste 2 L :=
  two_orientation_lower

example :
    ∃ c > (0 : ℝ), ∀ {δ L : ℝ}, 0 < δ → 1 / δ ≤ L → 4000000 ^ 3 ≤ L →
      δ ≤ integerDistance L →
      c * δ ^ (2 / 3 : ℝ) * L ^ (2 / 3 : ℝ) ≤ orientationWaste 2 L ∧
      orientationWaste 2 L ≤ 36 * L ^ (2 / 3 : ℝ) :=
  two_orientation_two_thirds

example :
    ∃ c > (0 : ℝ), ∀ {k : ℕ} {r : ℝ}, 4000000 ^ 3 ≤ (k : ℝ) → 0 ≤ r → r ≤ 1 / 2 →
      let w := min (k * r) ((k : ℝ) ^ (2 / 3 : ℝ))
      c * w ≤ orientationWaste 2 (k + r) ∧ orientationWaste 2 (k + r) ≤ 5 * w :=
  two_orientation_above_bounds

example {k : ℕ} {r : ℝ}
    (hk : 1 ≤ k) (hr : 0 ≤ r) (lt : r < 1) :
    ∃ β : ℝ, Staircase.Fits {0, β} (Staircase.box (k + r) (k + r))
      (((k : ℝ) + r) ^ 2 - 5 * min (k * r) ((k : ℝ) ^ (2 / 3 : ℝ))) :=
  two_orientation_above_fits hk hr lt

example {k : ℕ} {r : ℝ}
    (hk : 1 ≤ k) (hr : 0 < r) (half : r ≤ 1 / 2) :
    ∃ β : ℝ, Staircase.Fits {0, β} (Staircase.box (k - r) (k - r))
      (((k : ℝ) - r) ^ 2 - 9 * max (Real.sqrt k) (((k : ℝ) ^ 2 * r) ^ (1 / 3 : ℝ))) :=
  two_orientation_below_fits hk hr half

example {k : ℕ} (hk : 1 ≤ k) :
    ∃ (L β : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧
      (k : ℝ) ^ 2 - n ≤ 4 * Real.sqrt (2 * k) + 2 ∧ ∀ i, (P.tile i).angle ∈ ({0, β} : Set ℝ) :=
  two_orientation_compression_witness hk

example :
    ∃ C > (0 : ℝ), ∀ {L : ℝ} {k n : ℕ} (P : Packing (Fin n) L L) {r : ℝ},
      1 ≤ L → L = k - r → 0 < r → r ≤ 1 / 2 → 1 ≤ P.waste → P.UsesAtMost 2 →
      L ≤ C * P.waste ^ 2 ∧ r * L ≤ C * (P.waste + P.waste ^ 3 / L) :=
  TwoOrientationBelow.joint_estimate

example :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ {r : ℝ}, 0 < r → r ≤ 1 / 2 →
      let w := max (Real.sqrt k) (((k : ℝ) ^ 2 * r) ^ (1 / 3 : ℝ))
      c * w ≤ orientationWaste 2 (k - r) ∧ orientationWaste 2 (k - r) ≤ 9 * w :=
  two_orientation_below_bounds

example :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      (∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L), 0 ≤ L → L < k → P.UsesAtMost 2 →
        c * Real.sqrt k ≤ (k : ℝ) ^ 2 - n) ∧
      ∃ (L β : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧
        (k : ℝ) ^ 2 - n ≤ 4 * Real.sqrt (2 * k) + 2 ∧ ∀ i, (P.tile i).angle ∈ ({0, β} : Set ℝ) :=
  two_orientation_compression_bounds

open CompressionAngles in
example :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      0 ≤ L → L < k → (Finset.univ.image fun i => (P.tile i).inclination).card ≤ 3 →
      c * (k : ℝ) ^ (2 / 5 : ℝ) < (k : ℝ) ^ 2 - n :=
  three_inclinations

open CompressionAngles in
example :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      0 ≤ L → L < k → P.UsesAtMost 3 → c * (k : ℝ) ^ (2 / 5 : ℝ) < (k : ℝ) ^ 2 - n :=
  three_orientations

open CompressionAngles in
example {C : ℝ} (hC : 0 < C) :
    ∃ B a b u v c : ℝ, 1 ≤ B ∧ 0 < a ∧ a < b ∧ 0 < u ∧ u < v ∧ 0 < c ∧
      ∀ᶠ k : ℕ in atTop, ∀ {n : ℕ} (P : Packing (Fin n) k k),
      let x := (k : ℝ) ^ (1 / 16 : ℝ)
      P.StrictlyCompressed → P.waste ≤ C * x ^ 6 →
      B / x ^ 11 < 1 / (B * x ^ 10) ∧ B / x ^ 10 < a / x ^ 4 ∧ b / x ^ 4 < u / x ^ 2 ∧
      x ^ 32 / 2 ≤ P.tiltBand (-1) (B / x ^ 11) ∧
      c * x ^ 26 ≤ P.tiltBand (1 / (B * x ^ 10)) (B / x ^ 10) ∧
      c * x ^ 18 ≤ P.tiltBand (a / x ^ 4) (b / x ^ 4) ∧
      c * x ^ 12 ≤ P.tiltBand (u / x ^ 2) (v / x ^ 2) :=
  populations hC

open CompressionAngles in
example {C : ℝ} (hC : 0 < C) :
    ∃ d > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ {n : ℕ} (P : Packing (Fin n) k k),
      let x := (k : ℝ) ^ (1 / 16 : ℝ)
      P.StrictlyCompressed → P.waste ≤ C * x ^ 6 → ∀ S : Finset ℝ,
      (S.card ≤ 1 → d * x ^ 26 ≤ outside P S) ∧
      (S.card ≤ 2 → d * x ^ 18 ≤ outside P S) ∧
      (S.card ≤ 3 → d * x ^ 12 ≤ outside P S) :=
  outside_bounds hC

open CompressionAngles in
example :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      0 ≤ L → L < k → ∀ S : Finset ℝ, S.card ≤ 3 →
      c * (k : ℝ) ^ (2 / 5 : ℝ) < (k : ℝ) ^ 2 - n + outside P S :=
  exception_cost

open CompressionAngles in
example {k : ℕ} (hk : 1000 ^ 5 ≤ (k : ℝ)) :
    ∃ (L β α : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧
      (k : ℝ) ^ 2 - n ≤ 150 * (k : ℝ) ^ (2 / 5 : ℝ) ∧
      ∀ i, (P.tile i).angle ∈ ({0, β, α} : Set ℝ) :=
  three_witness hk

open CompressionAngles in
example {k : ℕ} (hk : 12 ^ 5 ≤ k) :
    let t := (k : ℝ) ^ (1 / 5 : ℝ)
    ∃ (L z p : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧
      0 < z ∧ z * t ^ 3 ≤ 3.001 ∧ 0 < p ∧ p * t ≤ 2.75 ∧
      (k : ℝ) ^ 2 - n ≤ 15.24 * t ^ 2 + 54 * t ∧
      ∀ i, (P.tile i).angle ∈ ({0, Real.arctan z, Real.arctan p} : Set ℝ) :=
  three_explicit_large hk

open CompressionAngles in
example {k : ℕ} (hk : 1 ≤ k) :
    ∃ (L : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧ P.UsesAtMost 3 ∧
      (k : ℝ) ^ 2 - n ≤ min (20 * (k : ℝ) ^ (2 / 5 : ℝ))
        (15.24 * (k : ℝ) ^ (2 / 5 : ℝ) + 54 * (k : ℝ) ^ (1 / 5 : ℝ)) :=
  three_explicit hk

open CompressionAngles in
example :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      (∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L), 0 ≤ L → L < k → P.UsesAtMost 3 →
        c * (k : ℝ) ^ (2 / 5 : ℝ) < (k : ℝ) ^ 2 - n) ∧
      ∃ (L : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧ P.UsesAtMost 3 ∧
        (k : ℝ) ^ 2 - n ≤ 150 * (k : ℝ) ^ (2 / 5 : ℝ) :=
  three_bounds

open CompressionAngles in
example {k : ℕ} (hk : 10000 ^ 8 ≤ (k : ℝ)) :
    ∃ (L : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧ P.UsesAtMost 4 ∧
      (k : ℝ) ^ 2 - n ≤ 18000 * (k : ℝ) ^ (3 / 8 : ℝ) ∧
      ShortLists P (3 * (k : ℝ) ^ (13 / 8 : ℝ)) (55 * (k : ℝ) ^ (9 / 8 : ℝ))
        (23000 * (k : ℝ) ^ (3 / 4 : ℝ)) :=
  four_witness hk

open CompressionAngles in
example :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      (∀ {L : ℝ} {n : ℕ} (_P : Packing (Fin n) L L), 0 ≤ L → L < k →
        c * (k : ℝ) ^ (3 / 8 : ℝ) ≤ (k : ℝ) ^ 2 - n) ∧
      ∃ (L : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧ P.UsesAtMost 4 ∧
        (k : ℝ) ^ 2 - n ≤ 18000 * (k : ℝ) ^ (3 / 8 : ℝ) :=
  four_bounds

open CompressionAngles in
example :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      18000 * (k : ℝ) ^ (3 / 8 : ℝ) ≤ c / 2 * (k : ℝ) ^ (2 / 5 : ℝ) ∧
      ∀ m : ℕ, 18000 * (k : ℝ) ^ (3 / 8 : ℝ) ≤ m → (m : ℝ) ≤ c * (k : ℝ) ^ (2 / 5 : ℝ) →
        let n := k ^ 2 - m
        (k : ℝ) - 1 < Real.sqrt n ∧ Real.sqrt n ≤ minimumSide n ∧
        minimumSide n ≤ side 4 n ∧ side 4 n < side 3 n ∧ side 3 n = k ∧
        ∀ {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L → L < k → ∀ S : Finset ℝ,
          S.card ≤ 3 → c * (k : ℝ) ^ (2 / 5 : ℝ) < outside P S :=
  interval

open CompressionAngles in
example :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ m : ℕ,
      18000 * (k : ℝ) ^ (3 / 8 : ℝ) ≤ m → (m : ℝ) ≤ c * (k : ℝ) ^ (2 / 5 : ℝ) →
        let n := k ^ 2 - m
        ∀ P : Packing (Fin n) (minimumSide n) (minimumSide n),
          4 ≤ (Finset.univ.image fun i => (P.tile i).inclination).card :=
  optimal_inclinations

open CompressionAngles NonintegerOptima in
example :
    ∀ᶠ k : ℕ in atTop, ∀ r : ℝ, 0 < r → r ≤ 2 →
      orientationWaste 3 (k - r) ≤ 6752 * max ((k : ℝ) ^ (3 / 7 : ℝ))
        ((k : ℝ) ^ (7 / 11 : ℝ) * r ^ (4 / 11 : ℝ)) :=
  NonintegerOptima.three_upper

open CompressionAngles NonintegerOptima in
example :
    ∀ᶠ k : ℕ in atTop, ∀ r : ℝ, 0 < r → r ≤ 2 →
      orientationWaste 3 (k - r) * ((k : ℝ) / 2) ^ (1 / 33 : ℝ) ≤ 6752 * U k r :=
  NonintegerOptima.decay

open CompressionAngles NonintegerOptima in
example {c : ℝ} (hc : 0 < c) :
    ∀ᶠ k : ℕ in atTop, ∀ r : ℝ, 0 < r → r ≤ 2 →
      orientationWaste 3 (k - r) ≤ c * U k r :=
  NonintegerOptima.negligible hc

open CompressionAngles NonintegerOptima in
example :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ {L r : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      L = k - r → 0 < r → r < 1 → (k - 1) ^ 2 < n → P.UsesAtMost 2 →
      let t := c * U k r / k
      0 ≤ L - t ∧ n + c * U k r ≤ (orientationPackingNumber 3 (L - t) : ℝ) :=
  NonintegerOptima.improvement

open CompressionAngles NonintegerOptima in
example {b : ℕ} (hb : 1 ≤ b) (n : ℕ) : side b n ∈ sides b n :=
  NonintegerOptima.side_attained hb n

open CompressionAngles NonintegerOptima in
example :
    ∀ᶠ n : ℕ in atTop, side 2 n = minimumSide n ↔ ∃ k : ℕ, minimumSide n = k :=
  NonintegerOptima.exact_optimum

open CompressionAngles NonintegerOptima in
example :
    ∀ᶠ n : ℕ in atTop, (¬∃ k : ℕ, minimumSide n = k) →
      ∀ P : Packing (Fin n) (minimumSide n) (minimumSide n), ¬P.UsesAtMost 2 :=
  NonintegerOptima.necessary

open CompressionAngles NonintegerOptima in
example :
    ∃ c > (0 : ℝ), ∀ᶠ n : ℕ in atTop, (¬∃ m : ℕ, side 2 n = m) →
      let k := ⌈side 2 n⌉₊
      let r := (k : ℝ) - side 2 n
      c * U k r / k ≤ side 2 n - side 3 n ∧
      side 2 n - side 3 n ≤ side 2 n - minimumSide n ∧
      side 2 n - minimumSide n ≤ 44 * U k r / k :=
  NonintegerOptima.savings

open CompressionAngles NonintegerOptima in
example :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ {L r : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      L = k - r → 0 < r → r ≤ 1 / 2 → ∀ S : Finset ℝ, S.card ≤ 2 →
      (∀ i, (P.tile i).inclination ∈ S) →
      c * max (Real.sqrt k) (((k : ℝ) ^ 2 * r) ^ (1 / 3 : ℝ)) ≤ P.waste :=
  NonintegerOptima.two_inclinations

open CompressionAngles NonintegerOptima in
example {C : ℝ} (hc : 1 ≤ C) :
    ∃ d > (0 : ℝ), ∀ᶠ L : ℝ in atTop, ∀ {m n : ℕ} {u : ℝ} (P : Packing (Fin n) L L),
      L = m + u → 1 ≤ m → m ^ 2 < n → 0 < u → u ≤ 1 / 2 →
      P.waste ≤ C * (L ^ (1 / 5 : ℝ)) ^ 3 → ∀ S : Finset ℝ, S.card ≤ 2 →
      d * (L ^ (1 / 5 : ℝ)) ^ 6 ≤ (outside P S : ℝ) :=
  NonintegerOptima.above hc

open CompressionAngles NonintegerOptima in
example :
    ∃ c > (0 : ℝ), ∀ᶠ n : ℕ in atTop, (¬∃ m : ℕ, minimumSide n = m) →
      ∀ P : Packing (Fin n) (minimumSide n) (minimumSide n), ∀ S : Finset ℝ, S.card ≤ 2 →
      let k := ⌈minimumSide n⌉₊
      c * U k (k - minimumSide n) ≤ (outside P S : ℝ) :=
  NonintegerOptima.exceptions

open CompressionAngles NonintegerOptima in
example :
    ∀ᶠ n : ℕ in atTop, (¬∃ m : ℕ, minimumSide n = m) →
      ∀ P : Packing (Fin n) (minimumSide n) (minimumSide n),
        3 ≤ (Finset.univ.image fun i => (P.tile i).inclination).card :=
  NonintegerOptima.distinct

section TailProfiles

open Tails TailProfiles Set
open scoped Topology

example {c : ℝ → ℝ} {K : ℝ} {g : ℝ → ℕ} (p : Profile c) (bd : Budget c K) (grow : Enough c g) :
    ∃ (n : ℝ → ℕ) (P : ∀ L, Packing (Fin (n L)) L L),
      (∀ᶠ L in atTop, (P L).waste ≤ wasteFactor K * cost L ∧ (P L).UsesAtMost (g L)) ∧
      ∀ b ∈ Domain, Tendsto (fun L => ratio (P L) b) atTop (𝓝 (c b)) :=
  TailProfiles.realize p bd grow

example {c : ℝ → ℝ} {D : ℝ} {g : ℝ → ℕ} (p : Profile c) (bd : Budget c (1 / 100)) (hd : 2000 ≤ D)
    (grow : Enough c g) :
    ∃ (n : ℕ → ℕ) (P : ∀ k, Packing (Fin (n k)) (extraSide D k) (extraSide D k)),
      (∀ᶠ k in atTop, n k = k ^ 2 + 1 ∧ (P k).UsesAtMost (g (extraSide D k))) ∧
      ∀ b ∈ Domain, Tendsto (fun k => ratio (P k) b) atTop (𝓝 (c b)) :=
  TailProfiles.extra p bd hd grow

example {S : Set ℝ} (hs : S.Countable) (hd : S ⊆ Domain) :
    ∃ c : ℝ → ℝ, Profile c ∧ Budget c (1 / 100) ∧ Function.support c = S :=
  TailProfiles.prescribed hs hd

example {F : Finset ℝ} (hd : ∀ b ∈ F, b ∈ Domain) :
    Profile (common F) ∧ Budget (common F) (1 / 100) :=
  TailProfiles.common_budget hd

example {c : ℝ → ℝ} {K a : ℝ} (bd : Budget c K) {F : Finset ℝ}
    (ne : F.Nonempty) (lo : ∀ b ∈ F, a ≤ c b) :
    a ≤ (K / F.card : ℝ) ^ 2 :=
  TailProfiles.common_upper bd ne lo

example {c : ℝ → ℝ} (p : Profile c) (sum : Summable fun b => √(c b)) :
    Occurs c :=
  TailProfiles.occurs p sum

example : ∃ A : ℝ, Diagonal A := TailProfiles.diagonal

example : ∃ K ≥ 0, Localized K := TailProfiles.localize

example : ∃ K ≥ (0 : ℝ), TailBound K := TailProfiles.separated_tails

example :
    ∃ K ≥ (0 : ℝ), ∀ {ι : Type*} [Preorder ι] [NeBot (atTop : Filter ι)]
      {l : ι → ℝ} {m : ι → ℕ} (P : ∀ i, Packing (Fin (m i)) (l i) (l i)),
      Tendsto l atTop atTop → ∀ {C : ℝ}, (∀ᶠ i in atTop, (P i).waste ≤ C * cost (l i)) →
      ∀ {c : ℝ → ℝ}, Profile c →
      (∀ b ∈ Domain, c b ≤ liminf (fun i => ratio (P i) b) atTop) → Budget c (K * max 1 C) :=
  TailProfiles.liminf_budget

example {c : ℝ → ℝ} (p : Profile c) :
    Occurs c ↔ Summable fun b => √(c b) :=
  TailProfiles.criterion p

example {F : Finset ℝ} (hd : ∀ b ∈ F, b ∈ Domain) {D : ℝ} (big : 2000 ≤ D) :
    ∃ (n : ℕ → ℕ) (P : ∀ k, Packing (Fin (n k)) (extraSide D k) (extraSide D k)),
      (∀ᶠ k in atTop, n k = k ^ 2 + 1 ∧ (P k).UsesAtMost (3 + 2 * F.card)) ∧
      ∀ b ∈ Domain, Tendsto (fun k => ratio (P k) b) atTop (𝓝 (common F b)) :=
  TailProfiles.finite_extra hd big

example {F : Finset ℝ} (hd : ∀ b ∈ F, b ∈ Domain) :
    ∃ (n : ℝ → ℕ) (P : ∀ L, Packing (Fin (n L)) L L),
      (∀ᶠ L in atTop, (P L).waste ≤ 3900 * cost L ∧ (P L).UsesAtMost (3 + 2 * F.card)) ∧
      ∀ b ∈ Domain, Tendsto (fun L => ratio (P L) b) atTop (𝓝 (common F b)) :=
  TailProfiles.finite_limits hd

example {g : ℝ → ℕ} (grow : Tendsto g atTop atTop) :
    ∃ (n : ℝ → ℕ) (P : ∀ L, Packing (Fin (n L)) L L),
      (∀ᶠ L in atTop, (P L).waste ≤ 3900 * L ^ (3 / 5 : ℝ) ∧ (P L).UsesAtMost (g L)) ∧
      ∀ b ∈ Domain, ∃ a : ℝ, 0 ≤ a ∧ (0 < a ↔ ∃ q : ℚ, (q : ℝ) = b) ∧
        Tendsto (fun L => ((P L).tiltTail (L ^ (-b)) : ℝ) /
          L ^ (6 / 5 + 3 * b / 2 : ℝ)) atTop (𝓝 a) :=
  TailProfiles.rational grow

end TailProfiles

open CompressionAngles in
example {P e : ℝ} (he : 0 ≤ e) (small : e < 1)
    (p A ξ X : ℝ) :
    let u := p - P * e
    ∃ F ∈ Set.Ico X (X + 1), ∀ j : ℤ,
      let r := ⌈P * (j + 1 - A)⌉
      let L := F - (j + 1) * u - (ξ + r * (1 + e) - j * p)
      Int.fract L ≤ e :=
  aligned_cut he small p A ξ X

open CompressionAngles in
example {ν M T S s w₀ w : ℝ} (hv : 0 < ν) (hl : 1 ≤ ν * M)
    (hu : ν * M ≤ 1 + ν) (width : w ∈ Set.Ico w₀ (w₀ + ν))
    (lo : M + 1 ≤ T + 4 * S + 2 * s) (hi : T + 4 * S + 2 * s ≤ M + 3) :
    let r := ⌈(2 + w₀ - w) / ν - T - 4 * S - 2 * s⌉
    M - 6 ≤ (r : ℝ) ∧ (r : ℝ) ≤ M ∧
    w - 2 + ν * (T + r + 4 * S + 2 * s) ∈ Set.Ico w₀ (w₀ + ν) :=
  wall_step hv hl hu width lo hi

example :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ m : ℕ, m ≤ k →
      let w := min (m : ℝ) (max (Real.sqrt k) (((k : ℝ) * m) ^ (1 / 3 : ℝ)))
      (∀ {L : ℝ} (P : Packing (Fin (k ^ 2 - m)) L L), 0 ≤ L → P.UsesAtMost 2 →
        c * w ≤ P.waste) ∧
      ∃ (L : ℝ) (P : Packing (Fin (k ^ 2 - m)) L L),
        0 ≤ L ∧ L ≤ k ∧ P.UsesAtMost 2 ∧ P.waste ≤ 9 * w :=
  two_orientation_deletions_bounds

example :
    ∃ c > (0 : ℝ), ∀ {L R : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      1 ≤ L → L ≤ R ^ 2 → 0 < R → P.waste ≤ R →
      let p := L * integerDistance L
      R ≤ c * p → ∃ i, c * p ≤ (P.tile i).inclination * R ^ 2 :=
  tilt_scale_lower

example {C δ : ℝ} (hC : 1 ≤ C) (hd : 0 < δ) :
    ∃ c > (0 : ℝ), ∃ B > (0 : ℝ), ∃ X > (0 : ℝ),
      ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      let x := L ^ (1 / 3 : ℝ)
      1 ≤ L → X ≤ x → δ ≤ integerDistance L → P.waste ≤ C * x ^ 2 → P.UsesAtMost 2 →
      (∃ i, c ≤ (P.tile i).inclination * x) ∧ (∀ i, (P.tile i).inclination * x ≤ B) ∧
      P.angularEnergy ≤ B * L ∧ P.tiltTail (c / x) ≤ B * x ^ 5 ∧
      ∃ j, (P.tile j).inclination * Real.sqrt L ≤ B :=
  two_orientation_scales hC hd

example {C δ : ℝ} (hC : 1 ≤ C) (hd : 0 < δ) :
    ∃ c > (0 : ℝ), ∃ B > (0 : ℝ), ∃ X > (0 : ℝ),
      ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      let x := L ^ (1 / 3 : ℝ)
      1 ≤ L → X ≤ x → δ ≤ integerDistance L → P.waste ≤ C * x ^ 2 → P.UsesAtMost 2 →
      ∃ i j, (P.tile i).inclination < (P.tile j).inclination ∧
        (∀ k, orientation (P.tile k).angle = orientation (P.tile i).angle ∨
          orientation (P.tile k).angle = orientation (P.tile j).angle) ∧
        (P.tile i).inclination * Real.sqrt L ≤ B ∧
        c ≤ (P.tile j).inclination * x ∧ (P.tile j).inclination * x ≤ B ∧
        let N₁ := P.orientationCount (orientation (P.tile i).angle)
        let N₂ := P.orientationCount (orientation (P.tile j).angle)
        N₁ + N₂ = n ∧ c * x ^ 5 ≤ N₂ ∧ (N₂ : ℝ) ≤ B * x ^ 5 ∧
          (N₂ : ℝ) ≤ L ^ 2 - N₁ ∧ L ^ 2 - N₁ ≤ 2 * N₂ :=
  two_orientation_population hC hd

example {C δ : ℝ} (hC : 0 < C) (hd : 0 < δ) :
    ∃ a b u v c X : ℝ, 0 < a ∧ a < b ∧ 0 < u ∧ u < v ∧ 0 < c ∧ 0 < X ∧
      ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      let x := L ^ (1 / 5 : ℝ)
      1 ≤ L → X ≤ x → δ ≤ integerDistance L → P.waste ≤ C * x ^ 3 →
      b / x ^ 2 < u / x ∧
        c * x ^ 9 ≤ P.tiltBand (a / x ^ 2) (b / x ^ 2) ∧
        c * x ^ 6 ≤ P.tiltBand (u / x) (v / x) :=
  simultaneous_tilt_populations hC hd

open TiltScales in
example :
    ∃ D > (0 : ℝ), ∀ {k n : ℕ} {r t : ℝ}, 0 ≤ r → r ≤ 1 / 2 → 0 < t →
      ∀ P : Packing (Fin n) (k + r) (k + r),
      (n : ℝ) - (k : ℝ) ^ 2 + AboveInt.nonSlitWaste P r / 2 ≤
        8 * r * P.smallAngleEnergy t + D * r * P.waste / t :=
  grid_energy_balance

example {C δ : ℝ} (hC : 0 < C) (hd : 0 < δ) :
    ∃ a b u v c X : ℝ, 0 < a ∧ a < b ∧ 0 < u ∧ u < v ∧ 0 < c ∧ 0 < X ∧
      ∀ {k n : ℕ} {r : ℝ}, 1 ≤ k → 0 < r → r ≤ 1 / 2 →
      ∀ P : Packing (Fin n) (k + r) (k + r),
      let L := (k : ℝ) + r
      let x := L ^ (1 / 5 : ℝ)
      X ≤ x → P.waste ≤ C * x ^ 3 →
      δ * L * r ≤ (n : ℝ) - (k : ℝ) ^ 2 + AboveInt.nonSlitWaste P r / 2 →
      b / x ^ 2 < u / x ∧
        c * x ^ 9 ≤ P.tiltBand (a / x ^ 2) (b / x ^ 2) ∧
        c * x ^ 6 ≤ P.tiltBand (u / x) (v / x) :=
  tilt_populations_of_grid_gain hC hd

example {C : ℝ} (hC : 0 < C) :
    ∃ a b u v c X : ℝ, 0 < a ∧ a < b ∧ 0 < u ∧ u < v ∧ 0 < c ∧ 0 < X ∧
      ∀ {k n : ℕ} {r : ℝ}, 1 ≤ k → 0 < r → r ≤ 1 / 2 →
      ∀ P : Packing (Fin n) (k + r) (k + r),
      let L := (k : ℝ) + r
      let x := L ^ (1 / 5 : ℝ)
      X ≤ x → P.waste ≤ C * x ^ 3 → P.waste ≤ L * r →
      b / x ^ 2 < u / x ∧
        c * x ^ 9 ≤ P.tiltBand (a / x ^ 2) (b / x ^ 2) ∧
        c * x ^ 6 ≤ P.tiltBand (u / x) (v / x) :=
  tilt_populations_above_grid hC

open TiltScales in
example :
    ∃ K₀ > (0 : ℝ), ∀ K ≥ K₀, ∃ η > (0 : ℝ), ∃ c > (0 : ℝ),
      ∀ {k n : ℕ} {r : ℝ}, k ^ 2 < n → 0 < r → r ≤ η → (k : ℝ) * r ^ 3 ≤ η →
      ∀ P : Packing (Fin n) (k + r) (k + r),
      c ≤ r ^ 2 * exceptionalEnergy P (fun i => gridCutoff K r (P.tile i)) :=
  exceptional_energy_lower

example :
    ∃ a B η c : ℝ, 0 < a ∧ 0 < B ∧ 0 < η ∧ 0 < c ∧
      ∀ {k n : ℕ} {r : ℝ}, k ^ 2 < n → 0 < r → r ≤ η → (k : ℝ) * r ^ 3 ≤ η →
      ∀ P : Packing (Fin n) (k + r) (k + r),
      c ≤ r ^ 4 * (exceptionalBand P (a / (((k : ℝ) + r) * r)) (B * r) : ℝ) :=
  exceptional_tiles_above_grid

open TiltScales in
example :
    ∃ η > (0 : ℝ), ∀ {k n : ℕ} {r : ℝ}, 1 ≤ k → k ^ 2 < n →
      0 < r → r ≤ η → (k : ℝ) * r ^ 3 ≤ η →
      ∀ P : Packing (Fin n) (k + r) (k + r),
        η ≤ r ^ (3 / 2 : ℝ) * AboveInt.nonSlitWaste P r :=
  off_slit_obstruction

example {C : ℝ} (hC : 0 < C) :
    ∃ a b u v c X : ℝ, 0 < a ∧ a < b ∧ 0 < u ∧ u < v ∧ 0 < c ∧ 0 < X ∧
      ∀ {k n : ℕ} {r : ℝ}, 1 ≤ k → k ^ 2 < n → 0 < r → r ≤ 1 / 2 →
      ∀ P : Packing (Fin n) (k + r) (k + r),
      let L := (k : ℝ) + r
      let x := L ^ (1 / 5 : ℝ)
      X ≤ x → P.waste ≤ C * x ^ 3 →
      b / x ^ 2 < u / x ∧
        c * x ^ 9 ≤ P.tiltBand (a / x ^ 2) (b / x ^ 2) ∧
        c * x ^ 6 ≤ P.tiltBand (u / x) (v / x) :=
  uniform_tilt_populations_above_grid hC

example {C : ℝ} (hC : 0 < C) :
    ∃ a b u v c X : ℝ, 0 < a ∧ a < b ∧ 0 < u ∧ u < v ∧ 0 < c ∧ 0 < X ∧
      ∀ {k n : ℕ} {r : ℝ}, 1 ≤ k → k ^ 2 < n → 0 < r →
      let x := (k : ℝ) ^ (1 / 5 : ℝ)
      X ≤ x → r ≤ C / x ^ 2 → ∀ P : Packing (Fin n) (k + r) (k + r),
        b / x ^ 2 < u / x ∧
        c * x ^ 9 ≤ P.tiltBand (a / x ^ 2) (b / x ^ 2) ∧
        c * x ^ 6 ≤ P.tiltBand (u / x) (v / x) :=
  one_extra_tilt_populations hC

example {C : ℝ} (hC : 0 < C) :
    ∃ B > (0 : ℝ), ∃ X > (0 : ℝ), ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      let x := L ^ (1 / 5 : ℝ)
      1 ≤ L → X ≤ x → P.waste ≤ C * x ^ 3 →
      ∃ i, (P.tile i).inclination * Real.sqrt L ≤ B :=
  nearly_upright_tile hC

example {C δ : ℝ} (hC : 0 < C) (hd : 0 < δ) :
    ∃ c > (0 : ℝ), ∃ B > (0 : ℝ), ∃ X > (0 : ℝ),
      ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      let x := L ^ (1 / 5 : ℝ)
      1 ≤ L → X ≤ x → δ ≤ integerDistance L → P.waste ≤ C * x ^ 3 → P.UsesAtMost 3 →
      ∃ i j k, (P.tile i).inclination < (P.tile j).inclination ∧
        (P.tile j).inclination < (P.tile k).inclination ∧
        (∀ r, orientation (P.tile r).angle = orientation (P.tile i).angle ∨
          orientation (P.tile r).angle = orientation (P.tile j).angle ∨
          orientation (P.tile r).angle = orientation (P.tile k).angle) ∧
        (P.tile i).inclination * Real.sqrt L ≤ B ∧
        c ≤ (P.tile j).inclination * x ^ 2 ∧ (P.tile j).inclination * x ^ 2 ≤ B ∧
        c ≤ (P.tile k).inclination * x ∧ (P.tile k).inclination * x ≤ B ∧
        let N₁ := P.orientationCount (orientation (P.tile i).angle)
        let N₂ := P.orientationCount (orientation (P.tile j).angle)
        let N₃ := P.orientationCount (orientation (P.tile k).angle)
        N₁ + N₂ + N₃ = n ∧ c * x ^ 9 ≤ N₂ ∧ (N₂ : ℝ) ≤ B * x ^ 9 ∧
          c * x ^ 6 ≤ N₃ ∧ (N₃ : ℝ) ≤ B * x ^ 7 ∧
          (N₂ : ℝ) ≤ L ^ 2 - N₁ ∧ L ^ 2 - N₁ ≤ 2 * N₂ :=
  three_orientation_population hC hd

example {C c : ℝ} (hC : 0 < C) (hc : 0 < c) :
    ∃ a b d δ : ℝ, 0 < a ∧ a < b ∧ 0 < d ∧ 0 < δ ∧
      ∀ {L x : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      let R := L ^ (3 / 5 : ℝ)
      1 ≤ L → P.waste ≤ C * R → L ^ (-2 / 5 : ℝ) ≤ x → x ≤ δ →
      c * R ^ 2 ≤ P.tiltTail x * x ^ (3 / 2 : ℝ) →
      x < a * Real.sqrt x ∧
        d * R ≤ P.tiltBand (a * Real.sqrt x) (b * Real.sqrt x) * x ^ (3 / 2 : ℝ) :=
  fourth_tilt_scale hC hc

example {C c β : ℝ} (hC : 0 < C) (hc : 0 < c) (hβ : 0 < β) :
    ∃ a b d X : ℝ, 0 < a ∧ a < b ∧ 0 < d ∧ 0 < X ∧
      ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      let x := L ^ (1 / 10 : ℝ)
      1 ≤ L → X ≤ x → P.waste ≤ C * x ^ 6 → c * x ^ 15 ≤ P.tiltTail (β / x ^ 2) →
      d * x ^ 9 ≤ P.tiltBand (a / x) (b / x) :=
  fourth_tilt_population hC hc hβ

example {C c β δ : ℝ}
    (hC : 0 < C) (hc : 0 < c) (hβ : 0 < β) (hδ : 0 < δ) :
    ∃ X > (0 : ℝ), ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      let x := L ^ (1 / 10 : ℝ)
      1 ≤ L → X ≤ x → δ ≤ integerDistance L → P.waste ≤ C * x ^ 6 →
      c * x ^ 15 ≤ P.tiltTail (β / x ^ 2) → ¬ P.UsesAtMost 3 :=
  fourth_orientation_required hC hc hβ hδ

example {C c β : ℝ}
    (hC : 0 < C) (hc : 0 < c) (hβ : 0 < β) :
    ∃ X > (0 : ℝ), ∀ {k n : ℕ} {r : ℝ},
      1 ≤ k → k ^ 2 < n → 0 < r → r ≤ 1 / 2 →
      ∀ P : Packing (Fin n) (k + r) (k + r),
      let x := ((k : ℝ) + r) ^ (1 / 10 : ℝ)
      X ≤ x → P.waste ≤ C * x ^ 6 → c * x ^ 15 ≤ P.tiltTail (β / x ^ 2) →
      ¬ P.UsesAtMost 3 :=
  fourth_orientation_above_grid hC hc hβ

example {L Z : ℝ} {n : ℕ} (P : Packing (Fin n) L L) :
    HasTiltPopulations P Z ↔
    let v := L ^ (1 / 5 : ℝ)
    P.UsesAtMost 3 ∧ ∃ β γ : ℝ, 0 < -β ∧ -β < γ ∧ γ < Real.pi / 4 ∧
      -β * v ^ 2 ∈ Set.Icc (1 / 2 : ℝ) 4 ∧ γ * v ∈ Set.Icc (1 : ℝ) 6 ∧
      (∀ i, (P.tile i).angle ∈ ({0, β, γ} : Set ℝ)) ∧
      let N₁ := P.orientationCount (orientation 0)
      let N₂ := P.orientationCount (orientation β)
      let N₃ := P.orientationCount (orientation γ)
      0 < N₁ ∧ N₁ + N₂ + N₃ = n ∧
        v ^ 9 / 2 ≤ N₂ ∧ (N₂ : ℝ) ≤ 5 * v ^ 9 ∧
        Z / 12 ≤ N₃ ∧ (N₃ : ℝ) ≤ 80 * Z := Iff.rfl

example {L Z : ℝ} {n : ℕ} (large : 4000000 ^ 5 ≤ L)
    (lo : L ^ (6 / 5 : ℝ) ≤ Z) (hi : Z ≤ L ^ (7 / 5 : ℝ))
    (enough : 1840 * L ^ (3 / 5 : ℝ) ≤ L ^ 2 - n)
    (loss : L ^ 2 - n ≤ 5000 * L ^ (3 / 5 : ℝ)) :
    ∃ P : Packing (Fin n) L L, HasTiltPopulations P Z :=
  prescribed_tilt_populations large lo hi enough loss

example {L Z : ℝ} (large : 4000000 ^ 5 ≤ L)
    (lo : L ^ (6 / 5 : ℝ) ≤ Z) (hi : Z ≤ L ^ (7 / 5 : ℝ)) :
    ∃ (n : ℕ) (P : Packing (Fin n) L L),
      P.waste ≤ 1841 * L ^ (3 / 5 : ℝ) ∧ HasTiltPopulations P Z :=
  three_orientation_population_range large lo hi

example {k : ℕ} (large : (4000000 : ℝ) ^ 5 ≤ k) :
    let x := (k : ℝ) ^ (1 / 5 : ℝ)
    let L := (k : ℝ) + 2000 / x ^ 2
    ∀ Z : ℝ, L ^ (6 / 5 : ℝ) ≤ Z → Z ≤ L ^ (7 / 5 : ℝ) →
      ∃ P : Packing (Fin (k ^ 2 + 1)) L L,
        P.waste ≤ 4000 * L ^ (3 / 5 : ℝ) ∧ HasTiltPopulations P Z :=
  one_extra_population_range large

example {L x : ℝ} {n : ℕ} (P : Packing (Fin n) L L) :
    P.tiltMultiplicity x = (Finset.univ.filter fun i => (P.tile i).inclination = x).card := rfl

example {L x : ℝ} {n : ℕ} (P : Packing (Fin n) L L) :
    P.tiltMultiplicity x ≤ P.tiltTail x :=
  P.tiltMultiplicity_le_tiltTail x

example {L x : ℝ} (large : 4000000 ^ 5 ≤ L)
    (lo : L ^ (-2 / 5 : ℝ) ≤ x) (hi : x ≤ Real.pi / 4) :
    ∃ (n : ℕ) (P : Packing (Fin n) L L), P.UsesAtMost 5 ∧
      P.waste ≤ 5800 * L ^ (3 / 5 : ℝ) ∧
      L ^ (6 / 5 : ℝ) ≤ 16000000000 * P.tiltMultiplicity x * x ^ (3 / 2 : ℝ) :=
  tilt_tail_sharp large lo hi

example {L : ℝ} (large : 4000000 ^ 5 ≤ L) :
    ∃ (x : ℝ) (n : ℕ) (P : Packing (Fin n) L L),
      1 ≤ x * L ^ (1 / 5 : ℝ) ∧ x * L ^ (1 / 5 : ℝ) ≤ 6 ∧
      P.UsesAtMost 4 ∧ P.waste ≤ 5800 * L ^ (3 / 5 : ℝ) ∧
      L ^ (3 / 2 : ℝ) ≤ 576000000000 * P.tiltMultiplicity x :=
  four_orientation_tail_sharp large

section SimultaneousTails

open WastedSpace.Tails

variable {B : Finset ℝ} {m : ℕ}

example : Valid B ↔ ∀ b ∈ B, 0 < b ∧ b ≤ 2 / 5 := Iff.rfl

example {n : ℕ} {L c : ℝ} (hl : 0 < L) (P : Packing (Fin n) L L) :
    Sharp P B c ↔ ∀ b ∈ B, c * L ^ (6 / 5 + 3 * b / 2 : ℝ) ≤ P.tiltTail (L ^ (-b)) :=
  sharp_iff hl P

example : budget B = 1 + (({2 / 5, 1 / 5} : Finset ℝ) ∪ B ∪ B.image (· / 2)).card :=
  formula B

example {δ : ℝ} (h : Valid B) (hd : 0 < δ) (hu : δ ≤ 1 / 2) :
    (∃ C > (0 : ℝ), ∃ c > (0 : ℝ), ∀ᶠ L in atTop, δ ≤ integerDistance L →
      ∃ (n : ℕ) (P : Packing (Fin n) L L), P.waste ≤ C * L ^ (3 / 5 : ℝ) ∧
        P.UsesAtMost m ∧ Sharp P B c) ↔ budget B ≤ m :=
  away_iff h hd hu

example {D : ℝ} (h : Valid B) (hd : 2000 ≤ D) :
    (∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
      let L := (k : ℝ) + D * (k : ℝ) ^ (-2 / 5 : ℝ)
      ∃ P : Packing (Fin (k ^ 2 + 1)) L L, P.UsesAtMost m ∧ Sharp P B c) ↔ budget B ≤ m :=
  extra_iff h hd

example (hm : 3 ≤ m) :
    Valid (chain (m - 2)) ∧ (chain (m - 2)).card = m - 2 ∧ budget (chain (m - 2)) = m ∧
    ∀ S, Valid S → budget S ≤ m → S.card ≤ m - 2 ∧
      (S.card = m - 2 → S = chain (m - 2)) :=
  WastedSpace.Tails.maximum hm

end SimultaneousTails

end Orientations

section SixDeletions

open Finite.SixDeletions MeasureTheory

example {value : Point → ℝ} {q r : UnitSquare}
    (hq : Finite.Selector.matchesProjections value q)
    (hr : Finite.Selector.matchesProjections value r) :
    ¬Disjoint q.closedTile r.closedTile :=
  Finite.Selector.intersects_of_projections hq hr

example {r : ProbeRow} (hr : r ∈ probes) {ν μ : Measure Point}
    [IsFiniteMeasure ν] [IsFiniteMeasure μ] (test : r.Test ν) (h : ν ≤ μ)
    (cover : ∀ q : UnitSquare, q.closedTile ⊆ rect r.side r.side → 1 ≤ μ.real q.closedTile) :
    ((r.side ^ 2 - 6 : ℕ) : ℝ) < (r.lower : ℝ) / scale ∧
      (r.lower : ℝ) / scale ≤ μ.real (rect r.side r.side) :=
  extension_cost hr test h cover

example (q : UnitSquare) {z w : ℝ} (hz : z ≤ q.center.2) (hw : 0 ≤ w)
    (hlo : ∀ p ∈ q.closedTile, z - w ≤ p.2) :
    volume.real (cap q z) ≤ volume.real (chord q z) * w :=
  cap_area_le q hz hw hlo

example {D : Layout.Data} (h : D.Checked) (L : LineTotals)
    {a b : ℕ} (ha : 14 ≤ a) (hb : 14 ≤ b) :
    Comparison (Layout.Data.field h L ha hb) D.refs :=
  h.comparison L ha hb

example {D : Layout.Data} (h : D.Dense) (q : UnitSquare) (hq : WallPose q) :
    scale * (1 - volume.real (cap q 5.8)) + capDensity * volume.real (chord q 5.8) ≤
      D.refs.wall.real q.closedTile :=
  h.line58 q hq

example {A : Layout.Grid} {D : Layout.Data} (seed : Layout.totalsCheck A = true)
    (layout : D.check = true) (poses : PoseChecks D.refs) : Uniform :=
  Layout.uniform_of_check seed layout poses

example {r : ProbeRow} (hr : r ∈ probes) {C : Layout.Grid} {X Y : r.Index → ProbeRow.Motion}
    {d : ℝ} (c : r.Checks C X Y d) {μ : Measure Point} [IsFiniteMeasure μ]
    (h : r.prescribedField C ≤ μ)
    (cover : ∀ q : UnitSquare, q.closedTile ⊆ rect r.side r.side → 1 ≤ μ.real q.closedTile) :
    ((r.side ^ 2 - 6 : ℕ) : ℝ) < (r.lower : ℝ) / scale ∧
      (r.lower : ℝ) / scale ≤ μ.real (rect r.side r.side) :=
  extension_cost hr c.test h cover

example {A : Layout.Grid} {D : Layout.Data} (seed : Layout.totalsCheck A = true)
    (layout : D.check = true) (tests : Replay.Local D) {a b : ℕ} (ha : 14 ≤ a) (hb : 14 ≤ b)
    {x y : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y) (hxa : x < a) (hyb : y < b) :
    packingNumber x y ≤ a * b - 7 :=
  Finite.packingNumber_rectangle_six_deletions (Replay.uniform seed layout tests)
    ha hb hx hy hxa hyb

example {n : ℕ} {A : Layout.Grid} {t : Fin n → Replay.Tag} (h : Replay.Nine A t)
    (half : CubePacking.SixFace.Replay .halfStrip) :
    minimumSide 75 = 9 ∧ CubePacking.minimumSide 722 = 9 :=
  ⟨Finite.minimumSide_75 (.inr h.certified), CubePacking.minimumSide_722 half (.inr h.certified)⟩

example {A B : Layout.Grid} {D : Layout.Data} (seed : Layout.totalsCheck A = true)
    (layout : D.check = true) (tests : Replay.Local D)
    {n : ℕ} {t : Fin n → Replay.Tag} (nineData : Replay.Nine B t)
    (prior : ∀ r ∈ earlierRows, r.Certified) (half : CubePacking.SixFace.Replay .halfStrip)
    {k : ℕ} (hk : 9 ≤ k) : minimumSide (k ^ 2 - 6) = k ∧
    ∀ m, k ^ 3 - 7 ≤ m → m ≤ k ^ 3 → CubePacking.minimumSide m = k :=
  let u := Replay.uniform seed layout tests
  let f := nineData.finite prior
  ⟨Finite.minimumSide_six_deletions u f hk, fun _ lo hi =>
    CubePacking.minimumSide_seven_deletions_interval half u f hk lo hi⟩

example (h : Uniform) {a b : ℕ} (ha : 14 ≤ a) (hb : 14 ≤ b) :
    ∃ μ : Measure Point, μ Set.univ ≠ ⊤ ∧ μ (rect a b)ᶜ = 0 ∧
      μ.real Set.univ = (a : ℝ) * b - 6.258339660 ∧
      ∀ q : UnitSquare, q.closedTile ⊆ rect a b → 1 ≤ μ.real q.closedTile :=
  covering_measure h ha hb

example (h : Uniform) {a b : ℕ} (ha : 14 ≤ a) (hb : 14 ≤ b)
    {x y : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y) (hxa : x < a) (hyb : y < b) :
    packingNumber x y ≤ a * b - 7 :=
  Finite.packingNumber_rectangle_six_deletions h ha hb hx hy hxa hyb

example (h : Uniform) {k : ℕ} (hk : 14 ≤ k) : minimumSide (k ^ 2 - 6) = k :=
  Finite.minimumSide_six_deletions_of_fourteen h hk

example (h : Shortened.seven.Checked) : 6.944 ≤ minimumSide 43 :=
  Finite.minimumSide_43_lower h

example (h : Shortened.eight.Checked) : 7.9804 ≤ minimumSide 58 :=
  Finite.minimumSide_58_lower h

example (h : nine.Certified ∨ nineCross.Certified) : minimumSide 75 = 9 :=
  Finite.minimumSide_75 h

example (half : CubePacking.SixFace.Replay .halfStrip) (h : nine.Certified ∨ nineCross.Certified) :
    CubePacking.minimumSide 722 = 9 :=
  CubePacking.minimumSide_722 half h

example (h : Uniform) (small : FiniteChecks) {k : ℕ} (hk : 9 ≤ k) :
    minimumSide (k ^ 2 - 6) = k ∧ 7 ≤ packingDeficiency k :=
  ⟨Finite.minimumSide_six_deletions h small hk, Finite.seven_le_packingDeficiency h small hk⟩

example (half : CubePacking.SixFace.Replay .halfStrip) (h : Uniform)
    (small : FiniteChecks) {k : ℕ} (hk : 9 ≤ k) : CubePacking.minimumSide (k ^ 3 - 7) = k :=
  CubePacking.minimumSide_seven_deletions half h small hk

example (half : CubePacking.SixFace.Replay .halfStrip) (h : Uniform)
    (small : FiniteChecks) {k n : ℕ} (hk : 9 ≤ k) (lo : k ^ 3 - 7 ≤ n) (hi : n ≤ k ^ 3) :
    CubePacking.minimumSide n = k ∧ 8 ≤ CubePacking.packingDeficiency k :=
  ⟨CubePacking.minimumSide_seven_deletions_interval half h small hk lo hi,
    CubePacking.eight_le_packingDeficiency half h small hk⟩

example (half : CubePacking.SixFace.Replay .halfStrip) (h : Uniform)
    (small : FiniteChecks) (planes : CubePacking.GridPlanes.CoversFiveToEight)
    {k n : ℕ} (hk : 5 ≤ k) (lo : k ^ 3 - 7 ≤ n) (hi : n ≤ k ^ 3) :
    CubePacking.minimumSide n = k ∧ 8 ≤ CubePacking.packingDeficiency k :=
  ⟨CubePacking.minimumSide_seven_deletions_interval_of_five half h small planes hk lo hi,
    CubePacking.eight_le_packingDeficiency_of_five half h small planes hk⟩

end SixDeletions

section SevenDeletions

open Finite.SevenDeletions

example (h : seven.OneSided) : 6.875 < minimumSide 42 := Finite.minimumSide_42 h
example (h : eight.OneSided) : 7.914 < minimumSide 57 := Finite.minimumSide_57 h
example (h : nine.OneSided) : 8.9465 < minimumSide 74 := Finite.minimumSide_74 h

-- At 399/40 coverage of tilted tiles suffices even when the packing has shared edges.
example (F : Finite.SevenDeletions.Field) (hf : F.Diffuse)
    (cost : F.μ.real Set.univ ≤ 92801065491)
    (cover : ∀ q : UnitSquare, q.closedTile ⊆ rect (399/40) (399/40) → Tilted q →
      997866000 ≤ F.μ.real (F.claim q)) : 9.975 < minimumSide 93 := by
  apply Finite.minimumSide_93
  refine ⟨F, hf, ?_, ?_⟩
  · simpa [Row.cost, ten] using cost
  · simpa [Row.side, ten] using cover

example (h : NeighborChecks) : minimumSide 114 = 11 := Finite.minimumSide_114 h
example (h : twelve.Covered) : minimumSide 137 = 12 := Finite.minimumSide_137 h
example (h : thirteen.Covered) : minimumSide 162 = 13 := Finite.minimumSide_162 h
example (h : fourteen.Covered) : minimumSide 189 = 14 := Finite.minimumSide_189 h

example (h : ExactChecks) {k : ℕ} (lo : 11 ≤ k) (hi : k ≤ 14) :
    minimumSide (k ^ 2 - 7) = k :=
  Finite.minimumSide_seven_deletions h lo hi

example (half : CubePacking.SixFace.Replay .halfStrip) (checks : ExactChecks)
    (middle : ∀ k : ℕ, 15 ≤ k → k ≤ 18 → minimumSide (k ^ 2 - 7) = k)
    (large : ∀ k : ℕ, 19 ≤ k → minimumSide (k ^ 2 - 7) = k)
    {k n : ℕ} (hk : 11 ≤ k) (lo : k ^ 3 - 9 ≤ n) (hi : n ≤ k ^ 3) :
    minimumSide (k ^ 2 - 7) = k ∧ CubePacking.minimumSide (k ^ 3 - 9) = k ∧
      CubePacking.minimumSide n = k ∧ 10 ≤ CubePacking.packingDeficiency k :=
  ⟨Finite.minimumSide_seven_deletions_of_eleven checks middle large hk,
    CubePacking.minimumSide_nine_deletions half checks middle large hk,
    CubePacking.minimumSide_nine_deletions_interval half checks middle large hk lo hi,
    CubePacking.ten_le_packingDeficiency half checks middle large hk⟩

example (A : Lines) (h : A.Ordinary seven) : 6.875 < minimumSide 42 :=
  Finite.minimumSide_42 (A.oneSided h)
example (A : Lines) (h : A.Ordinary eight) : 7.914 < minimumSide 57 :=
  Finite.minimumSide_57 (A.oneSided h)
example (A : Lines) (h : A.Ordinary nine) : 8.9465 < minimumSide 74 :=
  Finite.minimumSide_74 (A.oneSided h)
example (A : Lines) (h : A.Positive ten) : 9.975 < minimumSide 93 :=
  Finite.minimumSide_93 (A.endpoint h)

example {a b c d : Lines} (cost : a.cost ≤ eleven.cost) (table : Table a)
    (h₁ : b.Positive twelve) (h₂ : c.Positive thirteen) (h₃ : d.Positive fourteen)
    {k : ℕ} (lo : 11 ≤ k) (hi : k ≤ 14) : minimumSide (k ^ 2 - 7) = k :=
  Finite.minimumSide_seven_deletions (Finite.exactChecks_of_lines cost table h₁ h₂ h₃) lo hi

end SevenDeletions

section EightDeletions

open Finite.EightDeletions

example {w : Witness 17} (mass : w.mass = 280378745800) (cover : w.Covers) :
    minimumSide 281 = 17 :=
  Finite.minimumSide_281 mass cover

example {w : Witness 17} (mass : w.mass = 280378745800) (cover : w.Covers)
    {n : ℕ} (lo : 281 ≤ n) (hi : n ≤ 289) : minimumSide n = 17 :=
  Finite.minimumSide_281_interval mass cover lo hi

example {w : Witness 18} (mass : w.mass = 315326047760) (cover : w.Covers) :
    minimumSide 316 = 18 :=
  Finite.minimumSide_316 mass cover

example {w : Witness 18} (mass : w.mass = 315326047760) (cover : w.Covers)
    {n : ℕ} (lo : 316 ≤ n) (hi : n ≤ 324) : minimumSide n = 18 :=
  Finite.minimumSide_316_interval mass cover lo hi

example {w : Table 19 48} (mass : w.mass = 3493142014025008) (cover : w.Covers) :
    minimumSide 353 = 19 :=
  Finite.minimumSide_353 mass cover

example {w : Table 19 48} (mass : w.mass = 3493142014025008) (cover : w.Covers)
    {n : ℕ} (lo : 353 ≤ n) (hi : n ≤ 361) : minimumSide n = 19 :=
  Finite.minimumSide_353_interval mass cover lo hi

example {w : Table 20 24} (mass : w.mass = 969767858077376) (cover : w.Covers) :
    minimumSide 392 = 20 :=
  Finite.minimumSide_392 mass cover

example {w : Table 20 24} (mass : w.mass = 969767858077376) (cover : w.Covers)
    {n : ℕ} (lo : 392 ≤ n) (hi : n ≤ 400) : minimumSide n = 20 :=
  Finite.minimumSide_392_interval mass cover lo hi

example {w : Table 21 24} (mass : w.mass = 1071195987314708) (cover : w.Covers) :
    minimumSide 433 = 21 :=
  Finite.minimumSide_433 mass cover

example {w : Table 21 24} (mass : w.mass = 1071195987314708) (cover : w.Covers)
    {n : ℕ} (lo : 433 ≤ n) (hi : n ≤ 441) : minimumSide n = 21 :=
  Finite.minimumSide_433_interval mass cover lo hi

example {w17 : Witness 17} {w18 : Witness 18}
    {w19 : Table 19 48} {w20 : Table 20 24} {w21 : Table 21 24}
    (mass17 : w17.mass = 280378745800) (cover17 : w17.Covers)
    (mass18 : w18.mass = 315326047760) (cover18 : w18.Covers)
    (mass19 : w19.mass = 3493142014025008) (cover19 : w19.Covers)
    (mass20 : w20.mass = 969767858077376) (cover20 : w20.Covers)
    (mass21 : w21.mass = 1071195987314708) (cover21 : w21.Covers)
    (side16 : minimumSide 248 = 16)
    (side22 : minimumSide 476 = 22) (side23 : minimumSide 521 = 23)
    (large : ∀ k : ℕ, 24 ≤ k → minimumSide (k ^ 2 - 8) = k)
    {k : ℕ} (hk : 16 ≤ k) : minimumSide (k ^ 2 - 8) = k :=
  Finite.minimumSide_eight_deletions mass17 cover17 mass18 cover18 mass19 cover19
    mass20 cover20 mass21 cover21 side16 side22 side23 large hk

example (half : CubePacking.SixFace.Replay .halfStrip)
    {w17 : Witness 17} {w18 : Witness 18}
    {w19 : Table 19 48} {w20 : Table 20 24} {w21 : Table 21 24}
    (mass17 : w17.mass = 280378745800) (cover17 : w17.Covers)
    (mass18 : w18.mass = 315326047760) (cover18 : w18.Covers)
    (mass19 : w19.mass = 3493142014025008) (cover19 : w19.Covers)
    (mass20 : w20.mass = 969767858077376) (cover20 : w20.Covers)
    (mass21 : w21.mass = 1071195987314708) (cover21 : w21.Covers)
    (side16 : minimumSide 248 = 16)
    (side22 : minimumSide 476 = 22) (side23 : minimumSide 521 = 23)
    (large : ∀ k : ℕ, 24 ≤ k → minimumSide (k ^ 2 - 8) = k)
    {k n : ℕ} (hk : 16 ≤ k) (lo : k ^ 3 - 10 ≤ n) (hi : n ≤ k ^ 3) :
    CubePacking.minimumSide (k ^ 3 - 10) = k ∧ CubePacking.minimumSide n = k ∧
      11 ≤ CubePacking.packingDeficiency k :=
  ⟨CubePacking.minimumSide_ten_deletions half mass17 cover17 mass18 cover18
      mass19 cover19 mass20 cover20 mass21 cover21 side16 side22 side23 large hk,
    CubePacking.minimumSide_ten_deletions_interval half mass17 cover17 mass18 cover18
      mass19 cover19 mass20 cover20 mass21 cover21 side16 side22 side23 large hk lo hi,
    CubePacking.eleven_le_packingDeficiency half mass17 cover17 mass18 cover18
      mass19 cover19 mass20 cover20 mass21 cover21 side16 side22 side23 large hk⟩

end EightDeletions

example (half : CubePacking.SixFace.Replay .halfStrip)
    (planar : ∀ k : ℕ, 32 ≤ k → minimumSide (k ^ 2 - 9) = k)
    {k n : ℕ} (hk : 32 ≤ k) (lo : k ^ 3 - 11 ≤ n) (hi : n ≤ k ^ 3) :
    CubePacking.minimumSide (k ^ 3 - 11) = k ∧ CubePacking.minimumSide n = k ∧
      12 ≤ CubePacking.packingDeficiency k :=
  ⟨CubePacking.minimumSide_eleven_deletions half planar hk,
    CubePacking.minimumSide_eleven_deletions_interval half planar hk lo hi,
    CubePacking.twelve_le_packingDeficiency half planar hk⟩

section PeriodicFields

open Finite.Patches

example (bm : BrunnMinkowski) (small : FiniteChecks) (checks : CoarseChecks)
    {k : ℕ} (hk : 6 ≤ k) : (k : ℝ) + 1 / 2 < minimumSide (k ^ 2 + k - 5) :=
  Finite.minimumSide_half_integer (certificates bm small).smallBoards (coarse bm checks) hk

example (bm : BrunnMinkowski) (checks : CoarseChecks) {k l : ℕ} (hk : 12 ≤ k) (hl : 12 ≤ l) :
    packingNumber (k + 1 / 2) (l + 1 / 2) ≤ k * l + (k + l + 1) / 2 - 6 :=
  Finite.rectangle_half_integer (coarse bm checks) hk hl

example (bm : BrunnMinkowski) (checks : FineChecks) {k l : ℕ} (hk : 16 ≤ k) (hl : 16 ≤ l) :
    packingNumber (k + 1 / 2) (l + 1 / 2) ≤ k * l + (k + l) / 2 - 6 :=
  Finite.rectangle_fine (fine bm checks) hk hl

example (bm : BrunnMinkowski) (checks : FineChecks) {k : ℕ} (hk : 16 ≤ k) :
    (k : ℝ) + 1 / 2 + 1 / (84 * (k + 1 / 2 : ℝ)) < minimumSide (k ^ 2 + k - 5) :=
  gain bm checks hk

end PeriodicFields

section GridThreshold

open WastedSpace

example : ∃ c > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
    c * max ((k : ℝ) ^ (-(1 / 2 : ℝ))) ((m : ℝ) ^ (3 / 8 : ℝ) * (k : ℝ) ^ (-(5 / 8 : ℝ))) ≤
      minimumSide (k ^ 2 + m) - k :=
  AboveInt.exists_minimumSide_extra_combined

example : ∃ c > (0 : ℝ), ∀ k : ℕ, 1 ≤ k → ∀ x : ℝ, (k : ℝ) ≤ x →
    x < k + c * (k : ℝ) ^ (-(1 / 2 : ℝ)) →
    ¬ Nonempty (Packing (Fin (k ^ 2 + 1)) x x) ∧ packingNumber x x = k ^ 2 ∧
      minimumWaste x = x ^ 2 - (k : ℝ) ^ 2 :=
  AboveInt.exists_packingNumber_eq_sq_just_above_int

example {k m : ℕ} (hk : 1 ≤ k) (hm : m ≤ k) (hmany : (k : ℝ) ^ (3 / 5 : ℝ) ≤ m) :
    ((k : ℝ) ^ (-(2 / 5) : ℝ) + m / (k : ℝ)) / 6 ≤ minimumSide (k ^ 2 + m) - k :=
  minimumSide_extra_two_fifths_of_many hk hm hmany

example {η c : ℝ} : GridWasteObstruction η c ↔
    ∀ (k n : ℕ) (t : ℝ), k ^ 2 < n → 0 < t → t < η →
      ∀ P : Packing (Fin n) (k + t) (k + t), c ≤ t ^ (3 / 2 : ℝ) * P.waste := Iff.rfl

example {η D : ℝ} (hD : 1 ≤ D) (hη : 0 < η)
    (estimates : ∀ (k n : ℕ) (ε : ℝ), k ^ 2 < n → 0 < ε → ε < η →
      ∀ P : Packing (Fin n) (k + ε) (k + ε), ε ^ (3 / 2 : ℝ) * P.waste < η →
      ∃ w : Fin n → ℝ, (∀ i, 0 ≤ w i) ∧ (∀ i, w i ≤ 1) ∧
        (∀ i, (P.tile i).inclination < 2 * AboveInt.slitThresholdConst * ε → w i = 1) ∧
        let X := cutoffEnergy P w
        let E := P.waste
        let A := P.angularEnergy
        AboveInt.nonSlitWaste P ε ≤ D * ε * X ∧ X ≤ D * (1 + E + ε * E ^ 2) ∧
        X ≤ D * (E + (A - X) + ε ^ 2 * (E + A) ^ 2) ∧ 1 ≤ D * ε ^ 3 * (E + A) ^ 2) :
    ∃ δ > (0 : ℝ), GridWasteObstruction δ δ :=
  gridWasteObstruction_of_cutoff_estimates hD hη estimates

example {η c : ℝ} (hη : 0 < η) (hc : 0 < c) (h : GridWasteObstruction η c) :
    ∃ a > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      a * ((k : ℝ) ^ (-(2 / 5) : ℝ) + m / (k : ℝ)) ≤ minimumSide (k ^ 2 + m) - k :=
  minimumSide_extra_lower_of_obstruction hη hc h

example {η c : ℝ} (hη : 0 < η) (hc : 0 < c) (h : GridWasteObstruction η c) :
    ∃ a > (0 : ℝ), ∀ (k : ℕ) (t : ℝ), 1 ≤ k → 0 ≤ t → t < a * (k : ℝ) ^ (-(2 / 5) : ℝ) →
      packingNumber (k + t) (k + t) = k ^ 2 ∧ minimumWaste (k + t) = 2 * k * t + t ^ 2 :=
  grid_plateau_of_obstruction hη hc h

example {x₀ B : ℝ} (hB : 0 ≤ B)
    (upper : ∀ x : ℝ, x₀ ≤ x → minimumWaste x ≤ B * x ^ (3 / 5 : ℝ)) :
    ∃ C > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      minimumSide (k ^ 2 + m) - k ≤ C * ((k : ℝ) ^ (-(2 / 5) : ℝ) + m / (k : ℝ)) :=
  minimumSide_extra_upper_of_waste hB upper

open MeasureTheory in
example {k m : ℕ} {ε : ℝ} (he : 0 ≤ ε) (he' : ε ≤ 1 / 200) {p : ℝ → ℝ}
    (hp : Continuous p) (per : Function.Periodic p 1) (hl : ∀ t, 0 ≤ p t) (hu : ∀ t, p t ≤ 1)
    (P : Packing (Fin (k ^ 2 + m)) (k + ε) (k + ε)) :
    (m : ℝ) + AboveInt.nonSlitWaste P ε / 2 ≤
      ∑ i, (1 - ∫ z in (P.tile i).closedTile, gridTest ε p z) :=
  extra_add_half_nonSlitWaste_le_gridTest_deficit he he' hp per hl hu P

example {ε : ℝ} (he : 0 ≤ ε) (hes : ε ≤ 1 / 200)
    {p : ℝ → ℝ} (hp : Continuous p) (per : Function.Periodic p 1)
    (h₀ : ∀ t, 0 ≤ p t) (h₁ : ∀ t, p t ≤ 1)
    (q : UnitSquare) (axis : q.inclination = 0) :
    (∫ z in q.closedTile, gridTest ε p z) = 1 :=
  gridTest_mass_of_zero_inclination he hes hp per h₀ h₁ q axis

example {ε : ℝ} (he : 0 < ε) (hes : ε ≤ 1 / 200)
    {p : ℝ → ℝ} (hp : Continuous p) (per : Function.Periodic p 1)
    (h₀ : ∀ t, 0 ≤ p t) (h₁ : ∀ t, p t ≤ 1)
    (zeroNear : ∀ (j : ℤ) (t : ℝ), |t - j| ≤ 3 / 25 → p t = 0)
    (hmean : 3 / 5 ≤ ∫ t in (0 : ℝ)..1, p t)
    (q : UnitSquare) (small : q.inclination ≤ 1 / 100)
    (near : nearGridLine q) (far : offGridCenter q) :
    17 * ε * (1 / Real.cos q.inclination - 1) ≤
      (1 - ε) ^ 2 * (1 + 200 * ε * retainedMean ε p) *
        ((∫ z in q.closedTile, gridTest ε p z) - 1) :=
  gridTest_secant_margin he hes hp per h₀ h₁ zeroNear hmean q small near far

example {ε : ℝ} (he : 0 < ε) (hes : ε ≤ 1 / 200)
    {p : ℝ → ℝ} (hp : Continuous p) (per : Function.Periodic p 1)
    (h₀ : ∀ t, 0 ≤ p t) (h₁ : ∀ t, p t ≤ 1)
    (zeroNear : ∀ (j : ℤ) (t : ℝ), |t - j| ≤ 3 / 25 → p t = 0)
    (hmean : 3 / 5 ≤ ∫ t in (0 : ℝ)..1, p t)
    (q : UnitSquare) (small : q.inclination ≤ 1 / 100)
    (near : nearGridLine q) (far : offGridCenter q) :
    1 + 4 * ε * q.inclination ^ 2 ≤ ∫ z in q.closedTile, gridTest ε p z :=
  gridTest_explicit_margin he hes hp per h₀ h₁ zeroNear hmean q small near far

open Classical GridTile in
example {k m : ℕ} {ε : ℝ} (he : 0 < ε) (he' : ε ≤ retentionThreshold)
    (P : Packing (Fin (k ^ 2 + m)) (k + ε) (k + ε))
    (small : ∀ i, (P.tile i).inclination ≤ retentionThreshold) :
    let S := ∑ i ∈ exceptionalTiles P retentionThreshold, (P.tile i).inclination ^ 2
    let S' := ∑ i ∈ Finset.univ.filter (fun i => offGridCenter (P.tile i)),
      (P.tile i).inclination ^ 2
    (m : ℝ) + AboveInt.nonSlitWaste P ε / 2 + 4 * ε * S' ≤ 812 * ε * S ∧
      P.angularEnergy ≤ 40 * P.waste + 41 * S :=
  signed_energy_bounds_explicit he he' P small

open GridTile in
example {ε : ℝ} (he : 0 < ε) (he' : ε ≤ retentionThreshold)
    {p : ℝ → ℝ} (hp : Continuous p) (per : Function.Periodic p 1)
    (h₀ : ∀ t, 0 ≤ p t) (h₁ : ∀ t, p t ≤ 1)
    (zeroNear : ∀ (j : ℤ) (t : ℝ), |t - j| ≤ 3 / 25 → p t = 0)
    (hmean : 3 / 5 ≤ ∫ t in (0 : ℝ)..1, p t)
    (q : UnitSquare) (ha : q.inclination ≤ retentionThreshold) (near : nearGridLine q) :
    let mass := ∫ z in q.closedTile, gridTest ε p z
    1 ≤ mass ∧ (offGridCenter q → 1 + ε * q.inclination ^ 2 ≤ mass) :=
  gridTest_signed_margin he he' hp per h₀ h₁ zeroNear hmean q ha near

open Classical GridTile in
example {k m : ℕ} {ε : ℝ} (he : 0 < ε) (he' : ε ≤ retentionThreshold)
    (P : Packing (Fin (k ^ 2 + m)) (k + ε) (k + ε))
    (small : ∀ i, (P.tile i).inclination ≤ retentionThreshold) :
    let S := ∑ i ∈ exceptionalTiles P retentionThreshold, (P.tile i).inclination ^ 2
    let S' := ∑ i ∈ Finset.univ.filter (fun i => offGridCenter (P.tile i)),
      (P.tile i).inclination ^ 2
    (m : ℝ) + AboveInt.nonSlitWaste P ε / 2 + ε * S' ≤ 809 * ε * S ∧
      P.angularEnergy ≤ 40 * P.waste + 41 * S :=
  signed_energy_bounds he he' P small

open MeasureTheory in
example (q : UnitSquare) {p : ℝ → ℝ} (hp : Continuous p) (per : Function.Periodic p 1)
    (hu : ∀ t, p t ≤ 1) (hz : ∀ (j : ℤ) (t : ℝ), |t - j| ≤ 3 / 25 → p t = 0)
    (hμ : 3 / 5 ≤ ∫ t in (0 : ℝ)..1, p t) (ht : q.inclination ≤ 1 / 100)
    (hn : (∃ j : ℤ, |q.center.1 - 1 / 2 - j| ≤ 1 / 10) ∨
      (∃ j : ℤ, |q.center.2 - 1 / 2 - j| ≤ 1 / 10)) :
    q.inclination ^ 2 / 20 ≤ (∫ z in q.closedTile, p z.1 + p z.2) - 2 * ∫ t in (0 : ℝ)..1, p t :=
  GridTile.axial_mass_near_grid_line q hp per hu hz hμ ht hn

example : ∃ C > (0 : ℝ), ∀ {n : ℕ} {s t : ℝ} (P : Packing (Fin n) s s), 0 ≤ s → t ≤ 1 / 100 →
    ((exceptionalTiles P t).card : ℝ) ≤ C * (P.waste + P.angularEnergy) ^ 2 :=
  exists_exceptionalTiles_card_bound

open MeasureTheory in
example : ∃ K₀ η : ℝ, AboveInt.slitThresholdConst ≤ K₀ ∧ 0 < η ∧
    ∀ {K ε : ℝ}, K₀ ≤ K → 0 < ε → ε ≤ η → ∀ {k n : ℕ}
    (P : Packing (Fin n) (k + ε) (k + ε)) {p : ℝ → ℝ}, Continuous p →
    Function.Periodic p 1 → (∀ t, 0 ≤ p t) → (∀ t, p t ≤ 1) →
    (n : ℝ) - (k : ℝ) ^ 2 + AboveInt.nonSlitWaste P ε / 4 ≤
      ∑ i, gridCutoff K ε (P.tile i) * (1 - ∫ z in (P.tile i).closedTile, gridTest ε p z) :=
  exists_gridCutoff_balance

example : ∃ δ > (0 : ℝ), GridWasteObstruction δ δ := exists_gridWasteObstruction

example : ∃ a > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
    a * ((k : ℝ) ^ (-(2 / 5) : ℝ) + m / (k : ℝ)) ≤ minimumSide (k ^ 2 + m) - k :=
  minimumSide_extra_lower

example : ∃ a > (0 : ℝ), ∀ k : ℕ, 1 ≤ k →
    a * (k : ℝ) ^ (-(2 / 5) : ℝ) ≤ minimumSide (k ^ 2 + 1) - k :=
  minimumSide_one_more_two_fifths

example : ∃ a > (0 : ℝ), ∀ (k : ℕ) (t : ℝ), 1 ≤ k → 0 ≤ t → t < a * (k : ℝ) ^ (-(2 / 5) : ℝ) →
    packingNumber (k + t) (k + t) = k ^ 2 ∧ minimumWaste (k + t) = 2 * k * t + t ^ 2 :=
  grid_plateau_two_fifths

end GridThreshold

example (k : ℕ) : (packingDeficiency k : ℝ) = (k : ℝ) ^ 2 - strictPackingNumber k :=
  packingDeficiency_real k

example {k : ℕ} (hk : 0 < k) :
    (k : ℝ) ^ 2 - strictPackingNumber k = (cStar k : ℝ) + 1 :=
  sq_sub_strictPackingNumber hk

example : ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop,
    c * (k : ℝ) ^ (3 / 8 : ℝ) ≤ (cStar k : ℝ) :=
  Deficiency.cStar_three_eighths

example {k : ℕ} (hk : 10 ^ 32 ≤ k) :
    (packingDeficiency k : ℝ) ≤ 18000 * (k : ℝ) ^ (3 / 8 : ℝ) :=
  Deficiency.packingDeficiency_three_eighths_upper hk

example :
    (fun k : ℕ => (cStar k : ℝ)) =Θ[atTop] (fun k => (k : ℝ) ^ (3 / 8 : ℝ)) :=
  Deficiency.cStar_three_eighths_theta

section DeficiencyCoefficients

open Deficiency.Coefficients

example {m n : ℕ} (hm : 1 ≤ m) (hn : 1 ≤ n) :
    packingDeficiency (m + n) ≤ packingDeficiency m + packingDeficiency n + 1 :=
  Deficiency.Coefficients.join hm hn

example (upper : IsBoundedUnder (· ≤ ·) atTop normalized) :
    {b | MapClusterPt b atTop normalized} =
      Set.Icc (liminf normalized atTop) (limsup normalized atTop) := limit_points upper

example : ∀ᶠ k in atTop, normalized k ≤ 18000 :=
  normalized_eventually_le

example :
    {b | MapClusterPt b atTop normalized} =
      Set.Icc (liminf normalized atTop) (limsup normalized atTop) :=
  normalized_deficiency_limit_points

example {n a b : ℕ} {F : ℕ → ℤ} (h : Paths.Certificate n a b F)
    (x : ℕ → ℕ) (m : ℕ) (start : x 0 = 0)
    (inc : ∀ i < m, x i < x (i + 1)) (stop : x m ≤ n) :
    (∑ i ∈ Finset.range m, Paths.gain n b (x i) (x (i + 1))) + 4 * b * x m ≤
      (∑ i ∈ Finset.range m, Paths.price n a (x (i + 1) - x i)) + Paths.price n a (x m) :=
  Paths.closed_path h x m start inc stop

example {L B H Y C c : ℝ} (hl : 0 ≤ L) (hb : 0 ≤ B) (hh : 0 ≤ H)
    (total : L + B + H ≤ 4) (hy : 0 < Y) (scale : Y ^ 3 * C ^ 8 = 1) (hc : 0 < c)
    (wall : Walls L B H Y c) :
    (128 / 15 : ℝ) ^ 3 * (64 / (5 * c)) ^ 2 ≤ C ^ 8 :=
  coefficient hl hb hh total hy scale hc wall

example {M B P : ℕ} {Z : ℝ} (hz : 0 < Z) :
    (∑ i ∈ Finset.range P, (M - Blocks.start M B Z i)) +
      (∑ j ∈ Finset.range M, (P - Blocks.skip P B Z j)) = P * M := Blocks.count hz

example {b x r : ℝ} (hb : 0 < b) (hx : 0 < x) (hr : 0 < r) :
    16 ≤ Blocks.leading b (x ^ 2) r ∧ Blocks.leading 1 1 1 = 16 := Blocks.minimum hb hx hr

example {S F : Type*} [Fintype S] [Fintype F] (slot : S → F × Bool)
    (unique : Function.Injective slot) (p x y : S → ℝ) (h rate : F → ℝ)
    (lengths : ∀ i, 0 ≤ p i ∧ p i ≤ 1)
    (jumps : ∀ i, 0 ≤ x i ∧ 0 ≤ y i ∧ |x i - y i| ≤ h (slot i).1)
    (pos : ∀ j, 0 ≤ h j) (direct : ∀ j, rate j ≤ 2)
    (ordinary : ∀ i, rate (slot i).1 ≤ 1) :
    (∑ i, (p i * x i + (1 - p i) * y i)) + (∑ j, rate j * h j) ≤
      2 * ((∑ i, (p i ^ 2 * x i + (1 - p i) ^ 2 * y i)) + ∑ j, h j) :=
  Middle.simultaneous slot unique p x y h rate lengths jumps pos direct ordinary

example {p a b L R F ε : ℝ} (hp : 0 ≤ p) (hq : p ≤ 1)
    (area : 2 * (p * L + (1 - p) * R) ≤ 2 * F + ε)
    (left : p * |b - a| ≤ 2 * L + ε) (right : (1 - p) * |b - a| ≤ 2 * R + ε)
    (phase : |2 * (L - R) - (a + b)| ≤ ε) :
    |(|a| - |b|)| ≤ 2 * F + 3 * ε := Middle.slab hp hq area left right phase

example {H Y C c : ℝ} (hh : 0 ≤ H) (h4 : H ≤ 4)
    (hy : 0 < Y) (scale : Y ^ 3 * C ^ 8 = 1) (hc : 0 < c)
    (price : c ^ 2 = (19794 / 100000 : ℝ) ^ 2 / 8) (wall : Middle.JointWalls H Y c) :
    (439804651110400000 : ℝ) / 2644666443 ≤ C ^ 8 :=
  Middle.numerical hh h4 hy scale hc price wall

end DeficiencyCoefficients

section OpenLists

open Deficiency.OpenList

-- The initial zero is implicit. The list may contain arbitrary signed samples.
example (p : List ℝ) :
    (∫ z in (0 : ℝ)..1, envelope p z ^ 2) ≤
      (2 / 5 * (3 / 5) * Real.sqrt (3 / 5)) * steps Real.sqrt 0 p :=
  open_bound p

example : coefficient ^ 2 = 108 / 3125 := coefficient_sq

example : area [3 / 5] = coefficient * cost [3 / 5] ∧ 0 < cost [3 / 5] :=
  extremizer

example {c : ℝ} (h : ∀ p : List ℝ, area p ≤ c * cost p) : coefficient ≤ c :=
  optimal h

example (p q : List ℝ) :
    closedCost (p ++ q) = cost p + cost q.reverse +
      Real.sqrt |q.reverse.getLastD 0 - p.getLastD 0| :=
  split_exact p q

example (p q : List ℝ) :
    area p + area q.reverse ≤ coefficient * cost ((p ++ q) ++ [0]) :=
  both_sides p q

end OpenLists

section OrderedArcs

open Deficiency.Ordered

example (w v A B : ℝ) :
    IsLUB (Set.range (fun z => 2 * (A * saw z w - B * saw z v)))
      (price (Int.fract (w - v)) A B) :=
  price_isLUB w v A B

-- Choose one split before choosing any test, even its height and slope bounds.
example {a : ℕ → Arc} {n : ℕ} {t M P R η : ℝ}
    (h₀ : (a 0).tilt = 0) (h₁ : (a (n + 1)).tilt = 0)
    (ht : 0 ≤ t) (hM : ∀ i < n, |(a (i + 1)).tilt| ≤ M)
    (hP : 0 < P) (peak : ∃ i < n, P ≤ |(a (i + 1)).coeff t|)
    (cost : totalPrice a t n ≤ energy a n + R) (hη : 0 ≤ η)
    (budget : R + M * travelError a n + t * Real.sqrt (n * energy a n) ≤ η * P) :
    ∃ j ≤ n, ∀ (h : ℝ → ℝ) (B K : ℝ), Test h B K →
      (∫ z in (0 : ℝ)..1, h z) - (B * (2 * η + M + 2 * travelError a n) +
        K * energy a n / 2) ≤
          min (sample a (Finset.Ico 0 j) h) (sample a (Finset.Ico j n) h) :=
  ordered_cover h₀ h₁ ht hM hP peak cost hη budget

end OrderedArcs

section CapSampling

open Deficiency Deficiency.Sampling MeasureTheory Topology

example {X : Type*} [MeasurableSpace X] {μ : Measure X}
    [LinearOrder X] [IsFiniteMeasure μ]
    {c : ℕ → Ordered.Arc} {k : ℕ} {t M P R η : ℝ}
    (h₀ : (c 0).tilt = 0) (h₁ : (c (k + 1)).tilt = 0)
    (ht : 0 ≤ t) (hM : ∀ i < k, |(c (i + 1)).tilt| ≤ M)
    (hP : 0 < P) (peak : ∃ i < k, P ≤ |(c (i + 1)).coeff t|)
    (cost : Ordered.totalPrice c t k ≤ Ordered.energy c k + R) (hη : 0 ≤ η)
    (budget : R + M * Ordered.travelError c k + t * Real.sqrt (k * Ordered.energy c k) ≤ η * P) :
    ∃ j ≤ k, ∀ {s B : Set X} {a q θ : X → ℝ} {A ε δ ρ p σ : ℝ},
      IsLowerSet s → MeasurableSet s → MeasurableSet B →
      Measurable a → Integrable a μ → (∀ x, 0 ≤ a x) → Measurable θ →
      0 < A → 0 < ε → 0 ≤ ρ → 0 ≤ p → |σ| = 1 →
      2 * η + M + 2 * Ordered.travelError c k + (2 / ε) * Ordered.energy c k / 2 + δ ≤ ρ →
      Transfer c (Finset.Ico 0 j) (μ.restrict s) θ ε δ p →
      Transfer c (Finset.Ico j k) (μ.restrict sᶜ) θ ε δ p →
      Fit (fun x => σ * θ x) q B ε →
      ∀ m : ℕ, ∃ l r : ℕ → Option X, Admissible s B a A m l ∧ Admissible sᶜ B a A m r ∧
        (columns m l ++ columns m r).Pairwise (· < ·) ∧
        A * (2 * (m / (m + 1 : ℝ)) - mean m (fun i => value q (l i)) -
          mean m (fun i => value q (r i))) ≤
          p * (∫ x, a x ∂μ) + A * (2 * (5 * ε + ρ) + p * μ.real B) :=
  ordered_mesh h₀ h₁ ht hM hP peak cost hη budget

example {X : Type*} [LinearOrder X] (m : ℕ) (l r : ℕ → ℕ → Option X) :
    ∃ φ : ℕ → ℕ, StrictMono φ ∧ ∀ k,
      Relabel m (l (φ 0)) (l (φ k)) ∧ Relabel m (r (φ 0)) (r (φ k)) :=
  stable_labels m l r

example {X Z : Type*} [LinearOrder X] [MeasurableSpace Z]
    {A H Y L B ξ : ℝ} {m : ℕ}
    {ν : Measure Z} {u : Z → X → ℝ} {l r : ℕ → Option X}
    {v w : ℕ → ℕ → ℝ} {T : ℕ → ℝ} (ha : 0 < A) (hy : 0 < Y)
    (paid : ∀ᶠ k in atTop, A * (2 * (m / (m + 1 : ℝ)) - mean m (v k) - mean m (w k)) ≤ T k)
    (total : ∀ δ : ℝ, 0 < δ → ∀ᶠ k in atTop, Y * T k ≤ L * B / 2 + ξ + δ)
    (left : ∀ i < m, Tendsto (fun k => v k i) atTop (𝓝 (value (energy ν u) (l i))))
    (right : ∀ i < m, Tendsto (fun k => w k i) atTop (𝓝 (value (energy ν u) (r i))))
    (iu : ∀ x ∈ columns m l ++ columns m r, Integrable (fun z => u z x ^ 2) ν)
    (caps : ∀ᵐ z ∂ν, Capped m A l (u z) ∧ Capped m A r (u z))
    (ij : Integrable (fun z => jumps m l r (u z)) ν)
    (jump : (∫ z, jumps m l r (u z) ∂ν) ≤ H / (4 * Real.sqrt 8)) :
    Y * A * (2 * (m / (m + 1 : ℝ)) -
      A * Real.sqrt A * OpenList.coefficient * H / (8 * Real.sqrt 8)) ≤ L * B / 2 + ξ :=
  mesh_limit ha hy paid total left right iu caps ij jump

example {A H Y L B : ℝ}
    (mesh : ∀ ξ : ℝ, 0 < ξ → ∀ᶠ m : ℕ in atTop,
      Y * A * (2 * (m / (m + 1 : ℝ)) -
        A * Real.sqrt A * OpenList.coefficient * H / (8 * Real.sqrt 8)) ≤ L * B / 2 + ξ) :
    4 * Y * A * (1 - A * Real.sqrt A * OpenList.coefficient * H / (16 * Real.sqrt 8)) ≤
      L * B :=
  wall_inequality mesh

end CapSampling

section WallOptimization

open Deficiency

example {L B H Y : ℝ} (hl : 0 ≤ L) (hb : 0 ≤ B) (hh : 0 ≤ H) (hy : 0 < Y) :
    (∀ A : ℝ, 0 < A →
      4 * Y * A * (1 - A * Real.sqrt A * OpenList.coefficient * H / (16 * Real.sqrt 8)) ≤
        L * B) ↔ 2 ^ 17 * Y ^ 3 ≤ (L * B) ^ 3 * H ^ 2 :=
  Wall.tests_iff_product hl hb hh hy

-- The four triples are fixed before varying the cap scale or refining the mesh.
example {l b h : Fin 4 → ℝ} {C : ℝ} (hc : 0 < C)
    (nonneg : ∀ s, 0 ≤ l s ∧ 0 ≤ b s ∧ 0 ≤ h s)
    (total : ∑ s, (2 * l s + 2 * b s + h s) ≤ 4)
    (mesh : ∀ s, ∀ A : ℝ, 0 < A → ∀ ξ : ℝ, 0 < ξ → ∀ᶠ m : ℕ in atTop,
      C ^ (-(8 / 3 : ℝ)) * A * (2 * (m / (m + 1 : ℝ)) -
        A * Real.sqrt A * OpenList.coefficient * h s / (8 * Real.sqrt 8)) ≤
          l s * b s / 2 + ξ) :
    64 / (18 : ℝ) ^ (3 / 8 : ℝ) ≤ C :=
  Wall.coefficient_of_mesh hc nonneg total mesh

example {C : ℝ} (hc : 0 < C) :
    (∃ l b h, Wall.Budgets (C ^ (-(8 / 3 : ℝ))) l b h) ↔ Wall.critical ≤ C :=
  Wall.feasible_iff hc

example {l b h : Fin 4 → ℝ} (w : Wall.Budgets (Wall.critical ^ (-(8 / 3 : ℝ))) l b h)
    (s : Fin 4) : l s = 3 / 16 ∧ b s = 3 / 16 ∧ h s = 1 / 4 :=
  Wall.critical_allocation w s

end WallOptimization

section LocalDeficiency

open Deficiency Deficiency.LocalEstimates WastedSpace.SharpWaste WastedSpace.SharpWaste.Spans
open MeasureTheory Set
open scoped ENNReal Topology

example {α : ℝ} (pa : 0 < α) (sa : α ≤ 1 / 4) :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
    ∀ {E e δ κ : ℝ}, P.waste ≤ E → 0 < e → e ≤ 1 → 1 ≤ E * (α * e) →
    e ≤ δ / 2 → δ ≤ slopeCutoffAngle → C * e ≤ κ → κ ≤ 1 → 1 ≤ κ * (E * e) →
    let d := e ^ 2
    let R := E / e
    let X := E / d
    ∃ (V H : Finset ℤ) (S : Set Point),
      (V.card : ℝ) * κ ≤ C ∧ (H.card : ℝ) * κ ≤ C ∧ MeasurableSet S ∧
      volume S ≤ ENNReal.ofReal (C * κ * R * X) ∧
      ∀ z ∈ rect L L, z ∉ S → ∀ {K : ℝ}, (K + α) * d ≤ δ / 2 → (K + α) ^ 2 * d ≤ α →
        ‖capField P.pinwheelCompletion δ z‖ ∈ Icc (3 * α * d) (K * d) →
        z.1 ∈ cells R V ∨ z.2 ∈ cells R H :=
  LocalEstimates.middle_band pa sa

example {α : ℝ} (pa : 0 < α) (sa : α ≤ 1 / 4) :
    ∃ A B C : ℝ, 0 < A ∧ 0 < B ∧ 0 < C ∧
    ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
    ∀ {E e δ κ K : ℝ}, P.waste ≤ E → 1 ≤ E → 0 < e → e ≤ 1 → 1 ≤ E * (α * e) →
    e ≤ δ / 2 → δ ≤ slopeCutoffAngle → C * e ≤ κ → κ ≤ 1 → 1 ≤ κ * (E * e) →
    0 < K → (K + α) * e ^ 2 ≤ δ / 2 → (K + α) ^ 2 * e ^ 2 ≤ α →
    let d := e ^ 2
    let R := E / e
    let X := E / d
    let tile := P.pinwheelCompletion
    let g := fun p => ‖capField tile δ p‖
    ∃ (H : Finset ℤ) (U : Set ℝ), (H.card : ℝ) * κ ≤ C ∧ MeasurableSet U ∧
      volume U ≤ ENNReal.ofReal (B * X / K + C / κ * R) ∧
      (∀ x ∉ U, (∃ w, RegularLine (traceLine tile δ .vertical x) w (K * d) L) ∧
        ∀ t, g (x, t) = |signedField tile δ (x, t)| ∧ g (x, t) ≤ K * d) ∧
      (∫⁻ p in (Icc 0 L \ U) ×ˢ (Icc (-5) (L + 5) \ cells R H), ENNReal.ofReal (g p ^ 2)) ≤
        ENNReal.ofReal (16 * n / E ^ 4 + A * E ^ 2 * (Real.sqrt (3 * α) * e) +
          (K * d) ^ 2 * (C * κ * R * X + 10 * L)) :=
  LocalEstimates.strip_energy pa sa

example {α : ℝ} (pa : 0 < α) (sa : α ≤ 1 / 4) :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L →
    ∀ {E e δ : ℝ}, P.waste ≤ E → 0 < e → e ≤ 1 → 1 ≤ E * e →
    e ≤ δ / 2 → δ ≤ slopeCutoffAngle →
    let tile := P.pinwheelCompletion
    let d := e ^ 2
    ∃ S : Set Point, MeasurableSet S ∧
      (∀ J : Set ℝ, MeasurableSet J →
        volume (S ∩ Prod.snd ⁻¹' J) ≤ ENNReal.ofReal (C * E / d ^ 2) +
          ENNReal.ofReal (C * E / e) * volume J) ∧
      ∀ z ∈ rect L L, z ∉ S → ∀ {K : ℝ}, (K + α) * d ≤ δ / 2 → (K + α) ^ 2 * d ≤ α →
        ‖capField tile δ z‖ ∈ Icc (3 * α * d) (K * d) →
        ∃ c : ℂ, ‖c‖ = 1 ∧
          d * (∫ y in rowSpan z.2 (1 / d),
            sectionError (fun t => horizontalCharacter tile (z.1, t))
              c (-signedField tile δ z) y) ≤ (1 + 12 * Real.pi) * α :=
  LocalEstimates.signed_columns pa sa

example {K : ℝ} {ι : Type} [Countable ι] {f w : ℕ → ι → ℝ → ℝ}
    {d R L : ℕ → ℝ} (a : ℕ → ι → ℝ) (pd : ∀ n, 0 < d n) (nr : ∀ n, 0 ≤ R n)
    (lines : ∀ n i, RegularLine (f n i) (w n i) (K * d n) (L n)) :
    let v := fun n i x => f n i (a n i + R n * x) / d n
    ∃ (k : ℕ → ℕ) (u : ι → ℝ → ℝ), StrictMono k ∧
      ∀ i, (∃ p q : ℝ → ℝ, Monotone p ∧ Monotone q ∧ u i = p - q) ∧
        (∀ x, |u i x| ≤ K) ∧
        (∀ x, Tendsto (fun n => v (k n) i x) atTop (𝓝 (u i x))) ∧
        Tendsto (fun n => ∫ x in Icc (0 : ℝ) 1, |v (k n) i x - u i x|) atTop (𝓝 0) ∧
        Tendsto (fun n => ∫ x in Icc (0 : ℝ) 1, (|v (k n) i x| - |u i x|) ^ 2) atTop (𝓝 0) :=
  LocalEstimates.profile_limits a pd nr lines

example {K : ℝ} {ι : Type} [Countable ι] {f w : ℕ → ι → ℝ → ℝ}
    {d R L : ℕ → ℝ} (a : ℕ → ι → ℝ) (pd : ∀ n, 0 < d n) (nr : ∀ n, 0 ≤ R n)
    (lines : ∀ n i, RegularLine (f n i) (w n i) (K * d n) (L n)) :
    let v := fun n i x => f n i (a n i + R n * x) / d n
    ∃ (k : ℕ → ℕ) (u : ι → ℝ → ℝ), StrictMono k ∧
      (∀ᵐ x : ℝ, ∀ i, ∀ ε > (0 : ℝ), ∃ h > (0 : ℝ), ∀ᶠ n in atTop,
        ∀ y, |y - x| ≤ h → |v (k n) i y - u i x| ≤ ε) ∧
      ∀ i, (∃ p q : ℝ → ℝ, Monotone p ∧ Monotone q ∧ u i = p - q) ∧
        (∀ x, |u i x| ≤ K) ∧
        (∀ x, Tendsto (fun n => v (k n) i x) atTop (𝓝 (u i x))) ∧
        Tendsto (fun n => ∫ x in Icc (0 : ℝ) 1, |v (k n) i x - u i x|) atTop (𝓝 0) ∧
        Tendsto (fun n => ∫ x in Icc (0 : ℝ) 1, (|v (k n) i x| - |u i x|) ^ 2) atTop (𝓝 0) :=
  LocalEstimates.local_profile_limits a pd nr lines

example :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L δ μ E : ℝ} (P : Packing (Fin n) L L),
      0 ≤ L → P.waste ≤ E → 1 ≤ E →
      0 < μ → μ ≤ δ / 2 → δ ≤ slopeCutoffAngle → ∀ d : TransportDirection,
      let tile := P.pinwheelCompletion
      let g := magnitude tile δ d
      ∀ t ∈ Icc 0 L, ∃ Z : ℝ → ℝ≥0∞, Measurable Z ∧
        (∫⁻ x, Z x) ≤ ENNReal.ofReal (C * (E / μ + μ * E ^ 2)) ∧
        ∀ x ∈ Icc 0 L, let H := phaseSection tile d t x
          ENNReal.ofReal ‖H - gridPhase (primitive g x t (-5))‖ ≤ Z x ∧
          ENNReal.ofReal ‖H - gridPhase L * gridPhase (primitive g x t (L + 5))‖ ≤ Z x :=
  LocalEstimates.straight_primitive

example :
    ∃ C > (0 : ℝ), ∀ {n k : ℕ} {δ E ε : ℝ} (P : Packing (Fin n) k k),
      P.waste ≤ E → 1 ≤ E → 1 / Real.sqrt E ≤ δ / 2 → δ ≤ slopeCutoffAngle → 0 < ε →
      ∀ d : TransportDirection, let tile := P.pinwheelCompletion
        let g := magnitude tile δ d
        ∀ t ∈ Icc (0 : ℝ) k, ∃ U : Set ℝ, MeasurableSet U ∧
          volume U ≤ ENNReal.ofReal (C * E * Real.sqrt E / ε) ∧
          ∀ x ∈ Icc (0 : ℝ) k, x ∉ U → ∀ θ, gridPhase θ = phaseSection tile d t x →
            integerDistance (θ + primitive g x (-5) t) ≤ ε ∧
            integerDistance (θ - primitive g x t (k + 5)) ≤ ε :=
  LocalEstimates.two_wall_phases

end LocalDeficiency

section OrderedBlocks

open Deficiency Deficiency.StripCover MeasureTheory Set
open scoped ENNReal

example :
    ∃ c₀ > (0 : ℝ), ∀ {n k a h : ℕ} {P : Packing (Fin n) k k}
      {c : ℕ → Ordered.Arc} {col : Fin n → ℕ} {τ e : ℕ → ℝ} {E t p : ℝ},
      P.StrictlyCompressed → 0 < h → a + h ≤ k → P.waste ≤ E →
      Columns P c a h col τ e →
      holeArea P (rows a h) + 3 * (h + 4) * (∑ j ∈ Finset.Ico 0 k, (τ j ^ 2 + 2 * e j)) ≤
        h / 8 →
      0 ≤ t → t ≤ p → 0 < p → p * E ^ (5 / 3 : ℝ) ≤ c₀ →
      ∃ j < k, p ≤ |(c (j + 1)).coeff t| :=
  StripCover.clipped_peak

example {L R : UnitSquare} {X Y Z m ε y : ℝ}
    (A : Facing L 1 X Y m ε) (B : Facing R (-1) X Z m ε)
    (sm : m ≤ 1 / 4) (pe : 0 < ε) (dis : Disjoint L.openTile R.openTile)
    (width : |Y - Z| + 6 * ε ≤ 1) (hl : |y - Y| ≤ 1 / 2) (hr : |y - Z| ≤ 1 / 2) :
    faceX L 1 + (Y - y) * slope L ≤ faceX R (-1) + (Z - y) * slope R +
      4 * ε * (|slope L| + |slope R|) :=
  StripCover.face_order A B sm pe dis width hl hr

example {k N : ℕ} (D : StripCover.Layout k N) (W : StripCover.Window N)
    {H t κ : ℝ} (wh : ∀ x, W.weight x ≤ H)
    (nt : 0 ≤ t) (nk : 0 ≤ κ) (sk : κ < 1) (budget : 6 * (W.rate * D.B) ≤ κ * t) :
    Ordered.totalPrice (D.arc W) t k ≤ Ordered.energy (D.arc W) k + D.excess W H κ :=
  D.price W wh nt nk sk budget

example :
    ∃ c₀ C : ℝ, 0 < c₀ ∧ 0 < C ∧
    ∀ {n k : ℕ} {E η : ℝ} (P : Packing (Fin n) k k),
      P.StrictlyCompressed → P.waste ≤ E → 0 < η →
      ∃ U : Set ℝ, MeasurableSet U ∧ volume U ≤ ENNReal.ofReal (C * P.waste / η) ∧
      ∀ {a h N : ℕ} {D : StripCover.Layout k N} {W : StripCover.Window N} {col : Fin n → ℕ}
        {τ r : ℕ → ℝ} {H p t κ γ : ℝ},
        D.Matches P a h col τ r → D.Budget P a h τ W c₀ E H p t κ γ →
        ∃ j ≤ k, ∀ y ∈ rows a h, y ∉ U →
          ∀ {δ ν : ℝ}, 0 < δ → δ ≤ Real.pi / 8 → H * D.B ≤ ν → ν ≤ δ →
          ∀ {f : ℝ → ℝ} {B K : ℝ}, Ordered.Test f B K →
            (∫ z in (0 : ℝ)..1, f z) - D.loss W τ r H γ η B K ≤
              min (rowTest P δ ν y f 0 j) (rowTest P δ ν y f j k) :=
  StripCover.block_cover

end OrderedBlocks

section PitchConstruction

open Deficiency Deficiency.ColumnPitch MeasureTheory Set

example {ι : Type*} {S : Finset ι} {a : ι → ℝ} {l u g : ℝ}
    (D : ColumnPitch.Line S a l u g) (small : g < 1 / 4) (room : l + 2 ≤ u) :
    ∃ v : ℝ, (∀ i ∈ S, a i ∈ Icc l u → ∃ z : ℤ, |a i - (v + z)| ≤ g) ∧
      ∀ z : ℤ, l + 1 ≤ v + z → v + z + 1 ≤ u → ∃ i ∈ S, |a i - (v + z)| ≤ g :=
  D.phase small room

example {k n : ℕ} {X l u m τ b d : ℝ} {P : Packing (Fin n) k k} {S : Finset (Fin n)}
    (D : ColumnPitch.Column P S X l u m τ b d) (small : ColumnPitch.gap P S X l u < 1 / 4)
    (room : l + 2 ≤ u) :
    ∃ v, Pitch P S l u b v (drift m τ d (ColumnPitch.gap P S X l u)) :=
  D.pitch small room

example :
    ∃ C > (0 : ℝ), ∀ {n k : ℕ} (P : Packing (Fin n) k k) {δ : ℝ},
      0 < δ → δ ≤ Real.pi / 8 → ∀ l u, OnLines P l u δ C :=
  ColumnPitch.vertical_comparison

example :
    ∃ C > (0 : ℝ), ∀ {n k : ℕ} (P : Packing (Fin n) k k)
      {l u s A δ : ℝ} {path : ℝ → ℝ},
      0 ≤ l → u ≤ k → 0 ≤ s → 3 * s ≤ 1 / 16 → 0 < δ → δ ≤ Real.pi / 8 → 3 * s ≤ δ / 2 →
      SectionBound P l u s → ColumnPitch.density P l u ≤ s → StripCover.holeArea P (Icc l u) ≤ s →
      Continuous path → (∀ x ∈ Icc (0 : ℝ) k, path x ∈ ColumnPitch.buffer l u) →
      (∫ x in Icc (0 : ℝ) k, traceEnergy P δ path x) ≤ A →
      ∀ {a h N : ℕ} {Y ζ : ℝ},
      let Q := 2 * A + 12 * C * s ^ 2
      let T := Real.sqrt (k * Q)
      let V := 4 * C * s + Q
      let J := 2 * s + 33 * s * T + 2 * V + Q
      let W := (k + 1 : ℝ) * ζ + 2 * J
      l + 2 ≤ a → (a : ℝ) + h + 1 ≤ u → 0 < ζ → 42 * W ≤ 1 →
      l + 3 + (2 * T + 6 * W) ≤ Y → Y + (2 * T + 6 * W) + N + 3 ≤ u →
      ∃ (L : StripCover.Layout k N) (τ r : ℕ → ℝ),
        L.Matches P a h (ColumnPitch.index P) τ r ∧ L.m = 12 * s ∧ L.B = 9 * s ∧
        ColumnPitch.Bounds L τ r Q T V J W :=
  ColumnPitch.from_sections

end PitchConstruction

section TransportedStrips

open Deficiency MeasureTheory Set WastedSpace.SharpWaste

example :
    ∃ C > (0 : ℝ), ∀ {ι : Type} (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ {δ : ℝ}, 0 < δ → δ ≤ Real.pi / 8 → ∀ p,
      |capVelocity tile δ p| ≤ 4 * |signedField tile δ p| + C * windowDensity tile p :=
  StripFlow.signed_speed

example :
    ∃ C ≥ (1 : ℝ), ∀ {n k : ℕ} (P : Packing (Fin n) k k) {H e : ℝ},
      4 ≤ H → 0 < e → 48 * (C * (H * e)) ≤ 1 →
      16 * (k + 10 : ℝ) * e ^ 2 ≤ 1 → 128 * (k + 10 : ℝ) * e ≤ H ^ 2 →
      ∃ U : Set ℝ, MeasurableSet U ∧ volume U ≤ ENNReal.ofReal (16 * H + C * P.waste / e) ∧
        ∀ y ∈ Icc (0 : ℝ) k, y ∉ U → StripFlow.Estimates P y H (C * (H * e)) e :=
  StripFlow.most_strips

example :
    ∃ C A : ℝ, 1 ≤ C ∧ 0 < A ∧
    ∀ {n k h : ℕ} (P : Packing (Fin n) k k) {e ζ : ℝ},
      let s := C * (h * e)
      let Q := 4 * e + 12 * A * s ^ 2
      let T := Real.sqrt (k * Q)
      let V := 4 * A * s + Q
      let J := 2 * s + 33 * s * T + 2 * V + Q
      let W := (k + 1 : ℝ) * ζ + 2 * J
      4 ≤ h → 0 < e → 48 * s ≤ 1 →
      16 * (k + 10 : ℝ) * e ^ 2 ≤ 1 → 128 * (k + 10 : ℝ) * e ≤ (h : ℝ) ^ 2 →
      0 < ζ → 42 * W ≤ 1 → 3 + 2 * T + 6 * W ≤ 3 * h →
      ∃ U : Set ℝ, MeasurableSet U ∧ volume U ≤ ENNReal.ofReal (16 * h + C * P.waste / e) ∧
        ∀ a : ℕ, (∃ y ∈ StripCover.rows a h, y ∈ Icc (0 : ℝ) k ∧ y ∉ U) →
          a + h ≤ k ∧ StripCover.holeArea P (StripCover.rows a h) ≤ s ∧
          ∃ (L : StripCover.Layout k (h + h)) (τ r : ℕ → ℝ),
            L.Matches P a h (ColumnPitch.index P) τ r ∧ L.m = 12 * s ∧ L.B = 9 * s ∧
            ColumnPitch.Bounds L τ r Q T V J W :=
  StripFlow.most_blocks

end TransportedStrips

section PhysicalOrderedCover

open Deficiency Deficiency.OrderedCover MeasureTheory Set WastedSpace.SharpWaste

example {n k : ℕ} (P : Packing (Fin n) k k) (x y : ℝ) :
    gridPhase (columnLift P x y) = horizontalCharacter P.pinwheelCompletion (x, y) :=
  columnLift_phase P x y

example (D : ℝ) (k : ℕ) (B K : ℝ) :
    loss D k B K = D * (B * (k : ℝ) ^ (-1 / 96 : ℝ) + K * (k : ℝ) ^ (-5 / 8 : ℝ)) :=
  loss_eq D k B K

example {c ε : ℝ} (pc : 0 < c) (pε : 0 < ε) :
    ∃ D > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ {n : ℕ} (P : Packing (Fin n) k k) {a : ℝ},
      0 < a → a < k → (∀ i, (P.tile i).closedTile ⊆ rect a a) →
      P.waste ≤ c * (k : ℝ) ^ (3 / 8 : ℝ) →
        Covers (StripCover.rowTest P) k ε (loss D k) ∧ Covers (columnTest P) k ε (loss D k) :=
  both_axes pc pε

example (line : OrderedCover.Line) (k : ℕ) (E ε τ B K : ℝ) :
    Passages line k E ε τ B K ↔
    ∃ U : Set ℝ, MeasurableSet U ∧ volume U ≤ ENNReal.ofReal (ε * k) ∧
      ∀ y ∈ Icc (0 : ℝ) k, y ∉ U → ∃ j ≤ k, ∀ f : ℝ → ℝ, Ordered.Test f B K →
        (∫ z in (0 : ℝ)..1, f z) - τ ≤
          min (line (E ^ (-1 / 12 : ℝ)) (E ^ (-5 / 6 : ℝ)) y f 0 j)
            (line (E ^ (-1 / 12 : ℝ)) (E ^ (-5 / 6 : ℝ)) y f j k) := Iff.rfl

example {c ε τ : ℝ} (pc : 0 < c) (pε : 0 < ε) (pt : 0 < τ) (B K : ℝ) :
    ∀ᶠ k : ℕ in atTop, ∀ {n : ℕ} (P : Packing (Fin n) k k) {a : ℝ},
      0 < a → a < k → (∀ i, (P.tile i).closedTile ⊆ rect a a) →
      let E := c * (k : ℝ) ^ (3 / 8 : ℝ)
      P.waste ≤ E → Passages (StripCover.rowTest P) k E ε τ B K ∧
        Passages (columnTest P) k E ε τ B K :=
  typical_lines pc pε pt B K

end PhysicalOrderedCover

section MovingWindowEstimates

open Deficiency.MovingWindows WastedSpace.SharpWaste WastedSpace.SharpWaste.Charging
open MeasureTheory Set
open scoped ENNReal

example (g s : ℝ → ℝ) (M c t : ℝ) :
    slabCost (difference g s) id M c t ≤
      frozen g s M c t + variation M s (t - 1 / 8) (t + 1 / 8) :=
  moving_slab g s M c t

example {ι : Type} {tile : ι → UnitSquare} {d : TransportDirection}
    {a t B ρ h p D M L η τ κ : ℝ} {i j : ℤ} {f g : ℤ → ι} {w : ℝ → ℝ}
    (P : PairRows tile d a D t B ρ h p i j f g)
    (C : Accuracy τ ρ η κ) (tiny : 2 * B ≤ η / 64)
    (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    (W : Padded w D M L) (s : ℝ) :
    (P.data C tiny hd W).loss (M * s) ≤
      12 * L * B + 32 * B ^ 2 + 2 * |M * s - rise w a h (level tile d ∘ g) i j| :=
  height_loss P C tiny hd W s

example {ι : Type} {tile : ι → UnitSquare} {δ ν μ : ℝ} (Q : Tube tile δ)
    (R : Work) (h : ν ≤ μ) : bands Q R ν μ = total Q R (fun _ => 0) :=
  bands_eq Q R h

example :
    ∃ K J A Z : ℝ, 0 < K ∧ 0 < J ∧ 0 < A ∧ 0 < Z ∧
    ∀ {ε ξ : ℝ}, 0 < ε → 0 < ξ →
    ∃ τ ρ η κ : ℝ, Accuracy τ ρ η κ ∧ 0 < κ ∧
    ∀ D > (0 : ℝ), ∃ h > (0 : ℝ),
    ∀ {α : Type*} [Fintype α] {n : ℕ} {L δ : ℝ} (P : Packing (Fin n) L L),
      0 ≤ L → 0 < δ → δ ≤ slopeCutoffAngle → δ ≤ ρ * η →
      ∀ Q : α → Tube P.pinwheelCompletion δ, (∀ i, LongInput (Q i) K J A ρ ξ D h) →
      ∀ x y : α → ℝ, (∀ i, (Q i).l + 2 ≤ x i ∧ x i ≤ y i ∧ y i ≤ (Q i).r - 3) →
      ∃ R : α → Work,
        (∀ i, (R i).first ∈ Icc (x i - 1 / 4) (x i) ∧
          (R i).last ∈ Icc (y i) (y i + 1 / 4) ∧
          Selected (Q i) (R i) ρ η (rowError ((Q i).tilt K) ρ)) ∧
        ∀ {β : Type*} [Fintype β] (S : β → Tube P.pinwheelCompletion δ),
          Parallel (Sum.elim Q S) →
          ∀ (u v : β → ℝ) (s : β → ℝ → ℝ),
            (∀ i, ShortInput (S i) K J ρ η κ (u i) (v i) (s i)) →
            ∀ {ν μ : ℝ}, ν ≤ μ → ∀ (cap : ℝ) (a : β → ℝ → ℝ) (j : β → ℝ), (∀ i, j i ≤ 1) →
              (∑ i, bands (Q i) (R i) ν μ) +
                (∑ i, ENNReal.ofReal (j i) * jump (S i) cap (s i) (a i)) ≤
                ENNReal.ofReal ((2 + ε) * P.waste) +
                  ∑ i, remainder (S i) Z (u i) (v i) (j i) (s i) (a i) :=
  fixed_offsets

end MovingWindowEstimates

section ShortWindowSlopes

open Deficiency.MovingWindows Deficiency.ShortSlope WastedSpace.SharpWaste
open WastedSpace.SharpWaste.Charging MeasureTheory Set
open scoped ComplexConjugate

example (w : ℝ → ℝ) (M : ℝ) (Z : ℝ → ℂ) :
    Deficiency.ShortSlope.slope w M Z =
      (conj (average w M Z) * average (fun z => -deriv w z) M Z).im / (2 * Real.pi) :=
  rfl

example {w : ℝ → ℝ} {s : ℝ} (hw : ContDiff ℝ 2 w)
    (range : ∀ z, w z ∈ Icc 0 1) (supp : ∀ z ∉ Icc s (1 - s), w z = 0)
    (mass : 0 < ∫ z, w z) :
    ∃ C > (0 : ℝ), ∀ {U D : ℝ}, 0 < U → 10 ≤ s * U → (1 - s) * U ≤ D - 10 →
      Kernel (fun z => w (z / U)) D (U * ∫ z, w z) (C / U) (C / U ^ 2) :=
  rescale hw range supp mass

example {ι : Type} {tile : ι → UnitSquare} {d : TransportDirection}
    {a D t B ρ h p u : ℝ} {i j : ℤ} {f g : ℤ → ι}
    {w : ℝ → ℝ} {M L N R : ℝ} {Z : ℝ → ℂ}
    (P : PairRows tile d a D t B ρ h p i j f g)
    (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    (tiny : 2 * B ≤ 1 / 64) (hu : |u - a| ≤ 1) (W : Kernel w D M L N)
    (wide : 1 ≤ D) (ratio : D ≤ R * M) (T : Trace Z) (trace : OnRow tile d g i j u Z) :
    |M * Deficiency.ShortSlope.slope w M Z - rise w a h (level tile d ∘ g) i j| ≤
      D * (L * ((384 * R + 64) * B ^ 2) + N * B) + 40 * L * B :=
  row_estimate P hd tiny hu W wide ratio T trace

example :
    ∃ C > (0 : ℝ), ∀ {K J ρ η κ ξ R : ℝ},
      0 < K → 0 < J → 0 < ρ → 0 < η → 0 < κ → 0 < ξ → 0 < R →
    ∃ e > (0 : ℝ), ∀ {ι : Type} {tile : ι → UnitSquare} {δ β N : ℝ} (Q : Tube tile δ),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      0 < δ → δ ≤ Real.pi / 8 → Q.Basic → Kernel Q.w Q.D Q.M Q.L N →
      Q.D ≤ R * Q.M → Q.D * Q.L ≤ R → Q.L ≤ e → Q.D * N ≤ e →
      δ ≤ e → 0 ≤ β → β ≤ e * δ → ξ * β ≤ Q.floor → Q.tilt (K + J + C) ≤ R * β →
      ∀ χ : ℝ → ℝ, Measurable χ → (∀ x, χ x ∈ Icc 0 1) → (∀ x ∈ Icc 0 (R * β), χ x = 1) →
      ∀ u v : ℝ, Q.l + 2 ≤ u → u ≤ v → v ≤ Q.r - 3 →
        ShortInput Q K J ρ η κ u v (along Q χ) :=
  short_input

end ShortWindowSlopes

section PhysicalWindows

open Deficiency.PhysicalWindows WastedSpace.SharpWaste WastedSpace.SharpWaste.Charging
open MeasureTheory Set
open scoped ENNReal

example :
    ∃ C > (0 : ℝ), ∀ {ι : Type} {tile : ι → UnitSquare} {δ : ℝ} (Q : Tube tile δ),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      0 < δ → δ ≤ Real.pi / 8 → Q.a ≤ Q.b → Q.l + 1 ≤ Q.r → Q.anchor ∈ Icc Q.l Q.r →
      ∀ t ∈ Icc Q.l Q.r, |translated Q t - translated Q Q.anchor| ≤ C * Q.budget :=
  translated_change

example :
    ∃ C A : ℝ, 0 < C ∧ 0 < A ∧
    ∀ {ι : Type} {tile : ι → UnitSquare} {δ U V : ℝ} (Q : Tube tile δ),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      0 < δ → δ ≤ slopeCutoffAngle → Q.Basic → 0 < U → Q.b - Q.a = U →
      0 < V → Smooth Q U V → Q.tilt A ≤ δ / 2 →
      ∀ t ∈ Icc Q.l Q.r, Q.M * |reference Q t - reference Q Q.anchor| ≤
        (1 + V ^ 2) * V * C * (1 / U + Q.tilt A) * Q.budget :=
  slope_change

example {ι : Type} {tile : ι → UnitSquare} {δ s : ℝ} (F : Flows tile δ s)
    (w : ℝ → ℝ) (U H D m L ξ b M cap : ℝ) (d : TransportDirection) (z : Point) :
    let f := endpoint tile δ w U D m ξ b M cap d
    changeAt (family F w U H D m L ξ b d z) M cap =
      ENNReal.ofReal |f (advance F d H z) - f z| :=
  change_eq F w U H D m L ξ b M cap d z

example {ι α : Type} [Fintype α] {tile : ι → UnitSquare} {δ : ℝ}
    (T : α → Tube tile δ) (R : α → Work) (S : TransportDirection → Point → Tube tile δ)
    (l r W U H M cap ν μ E : ℝ) :
    budget T R S l r W U H M cap ν μ E =
    2 * ((∑ i, ENNReal.ofReal W * (Deficiency.MovingWindows.bands (T i) (R i) ν μ /
      ENNReal.ofReal (T i).M)) +
      ((∫⁻ z, response T S l r U M cap .vertical z) +
        (∫⁻ z, response T S l r U M cap .horizontal z)) / ENNReal.ofReal H) / ENNReal.ofReal E :=
  rfl

example {ε k ξ : ℝ} (pe : 0 < ε) (pk : 0 < k) (px : 0 < ξ) :
    ∃ (w : ℝ → ℝ) (γ B M₀ : ℝ), Weight w γ ε ∧ 0 < B ∧ 0 < M₀ ∧
    ∀ M ≥ M₀, ∃ K J A ρ η D h a T₀ : ℝ, 0 < a ∧ 0 < T₀ ∧
    ∀ {n : ℕ} {L δ l r U W b β E : ℝ} (P : Packing (Fin n) L L),
      0 ≤ L → 0 < E → P.waste ≤ E → l ≤ -1 → l + 5 ≤ r → 0 < δ → δ ≤ a →
      T₀ ≤ W → T₀ ≤ U → 0 ≤ b → b ≤ a * δ → β ≤ a * δ →
      Nonempty (Flows P.pinwheelCompletion δ l) ∧
      ∀ (F : Flows P.pinwheelCompletion δ l) (Y e α : ℝ),
      ∃ (I J' : Finset ℤ) (V : ↥I → Tube P.pinwheelCompletion δ)
        (H : ↥J' → Tube P.pinwheelCompletion δ) (R : (↥I ⊕ ↥J') → Work),
        Grid (F .vertical) r W U Y e α β K J A ρ ξ D h γ I V ∧
        Grid (F .horizontal) r W U Y e α β K J A ρ ξ D h γ J' H ∧
        profiles (Sum.elim V H) R l r K ρ η ∧
        within (Sum.elim V H) R F w r W U B ξ b M k E T₀ ε :=
  w13 pe pk px

example {ε k ξ y₀ : ℝ} (pe : 0 < ε) (pk : 0 < k) (px : 0 < ξ) (pl : 0 < y₀) :
    ∃ (w : ℝ → ℝ) (γ B M₀ : ℝ), Weight w γ ε ∧ 0 < B ∧ 0 < M₀ ∧
    ∀ M ≥ M₀, ∃ K J A ρ η D h : ℝ, ∀ᶠ E : ℝ in atTop,
      let δ := E ^ (-1 / 12 : ℝ)
      let e := E ^ (-1 / 3 : ℝ)
      let W := E ^ (1 / 8 : ℝ)
      let U := E ^ (1 / 9 : ℝ)
      let β := E ^ (-1 / 8 : ℝ)
      ∀ {n : ℕ} {L l r : ℝ} (P : Packing (Fin n) L L),
      0 ≤ L → P.waste ≤ E → l ≤ -1 → l + 5 ≤ r →
      Nonempty (Flows P.pinwheelCompletion δ l) ∧
      ∀ (F : Flows P.pinwheelCompletion δ l) (Y α : ℝ),
      ∃ (I J' : Finset ℤ) (V : ↥I → Tube P.pinwheelCompletion δ)
        (H : ↥J' → Tube P.pinwheelCompletion δ) (R : (↥I ⊕ ↥J') → Work),
        Grid (F .vertical) r W U Y e α β K J A ρ ξ D h γ I V ∧
        Grid (F .horizontal) r W U Y e α β K J A ρ ξ D h γ J' H ∧
        profiles (Sum.elim V H) R l r K ρ η ∧
        ∀ y ≥ y₀, ∀ z ∈ Icc (0 : ℝ) k,
          budget (Sum.elim V H) R (shortFamily F w U (y / e ^ 2) B ξ (e * U)) l r
            W U (y / e ^ 2) M (2 * z * e) (E ^ (-5 / 6 : ℝ)) (E ^ (-1 / 2 : ℝ)) E ≤
              ENNReal.ofReal (4 + ε) :=
  at_scale pe pk px pl

end PhysicalWindows

section WallEndpoints

open Deficiency.WallEndpoints Deficiency.PhysicalWindows WastedSpace.SharpWaste
open WastedSpace.SharpWaste.Charging WastedSpace.SharpWaste.Spans MeasureTheory Set
open scoped ENNReal

example {w : ℝ → ℝ} {γ ε a k τ : ℝ}
    (weight : Weight w γ ε) (pa : 0 < a) (sa : a ≤ 3 / 4) (nk : 0 ≤ k) (pt : 0 < τ) :
    ∃ α₀ > (0 : ℝ), ∀ {α Y η : ℝ}, 0 < α → α ≤ α₀ → 10 ≤ Y → 0 < η →
    ∀ᶠ E : ℝ in atTop,
    let δ := E ^ (-1 / 12 : ℝ)
    let e := E ^ (-1 / 3 : ℝ)
    let W := E ^ (1 / 8 : ℝ)
    let U := E ^ (1 / 9 : ℝ)
    let β := E ^ (-1 / 8 : ℝ)
    ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L → P.waste ≤ E →
    let tile := P.pinwheelCompletion
    let l := left e
    let r := right L e
    ∀ (F : Flows tile δ l) (d : TransportDirection) (y : ℝ), y ∈ Icc (-10) (L + 10) →
    ∃ (X : Set ℝ) (S : Set Point), MeasurableSet X ∧ MeasurableSet S ∧
      volume X ≤ ENNReal.ofReal (η * (E / e)) ∧ volume S ≤ ENNReal.ofReal (η * E ^ 2) ∧
      let G := Icc 0 L \ X
      let g := magnitude tile δ (across d)
      let Z := flight (F d) y id
      (∃ D, EntryBudget tile δ d (F d) r D ∧
        ∀ z ∈ G, Safe (F d) D y (1 / e ^ 2) (E ^ (-1 / 6 : ℝ))
          (1 / e ^ 2 * E ^ (-1 / 6 : ℝ)) z) ∧
      (∀ {K J A ρ ξ D b : ℝ} {I : Finset ℤ} {T : ↥I → Tube tile δ},
        Grid (F d) r W U Y e α β K J A ρ ξ D b γ I T →
        ∀ z ∈ G, ∃ i : ↥I, ∀ t, move (F d) y t z ∈ strip (T i) t) ∧
      (∀ {A : Set Point} {h : ℝ}, MeasurableSet A → |h| ≤ 1 / e ^ 2 →
        let Z' := flight (F d) y (fun t => t + h)
        (∀ z ∈ A, z.1 ∈ Icc (-10) (L + 10) ∧ z.2 ∈ G ∧ z.2 + h ∈ G ∧
          g (Z z) ∈ Icc (a * e) (k * e) ∧ g (Z' z) ∈ Icc (a * e) (k * e)) →
        (∫⁻ z in A, ENNReal.ofReal |g (Z' z) - g (Z z)|) ≤
          ENNReal.ofReal (η * P.waste / e ^ 2)) ∧
      ∀ {K J A ρ ξ D b : ℝ} {I J' : Finset ℤ} {V : ↥I → Tube tile δ} {H : ↥J' → Tube tile δ},
        Grid (F .vertical) r W U Y e α β K J A ρ ξ D b γ I V →
        Grid (F .horizontal) r W U Y e α β K J A ρ ξ D b γ J' H →
        ∀ z ∈ Icc 0 L ×ˢ G, z ∉ S → g (Z z) ∈ Icc (2 * a * e) (k * e) →
        free (Sum.elim V H) l r U (across d) (Z z) ∧
        ∀ {M cap : ℝ}, 0 ≤ ξ → 0 < M → g (Z z) ≤ cap →
          g (Z z) - (2 * ξ + (k + 1) / M + τ) * e ≤
            Deficiency.PhysicalWindows.endpoint tile δ (fun x => w (x / U)) U (U - 12)
              (∫ x, w x) ξ (e * U) M cap (across d) (Z z) :=
  samples weight pa sa nk pt

end WallEndpoints

section WallProfiles

open Deficiency.WallProfiles Deficiency.PhysicalWindows WastedSpace.SharpWaste
open WastedSpace.SharpWaste.Charging (Tube Work)
open WastedSpace.SharpWaste.Spans
open MeasureTheory
open scoped ENNReal

example :
    ∃ C V : ℝ, 0 < C ∧ 0 < V ∧ ∀ K D : ℝ, ∀ᶠ E : ℝ in atTop,
    let δ := E ^ (-1 / 12 : ℝ)
    let β := E ^ (-1 / 8 : ℝ)
    ∀ {n : ℕ} {L : ℝ} {P : Packing (Fin n) L L}, 0 ≤ L →
    ∀ {d : TransportDirection} {l r W U Y e α J A ρ ξ h γ η : ℝ} {S : Finset ℤ}
      {Q : ↥S → Tube P.pinwheelCompletion δ} {R : ↥S → Work}
      {F : TransverseFlow (d.sectionVelocity (capVelocity P.pinwheelCompletion δ)) l},
      Grid F r W U Y e α β K J A ρ ξ D h γ S Q →
      0 < W → γ ≤ 1 / 10 → profiles Q R l r K ρ η →
      let g := magnitude P.pinwheelCompletion δ d
      let cost := (2 * W + 2) * C * ((diskArea 200).toReal * P.waste)
      movingError W Q R g F.position ≤ ENNReal.ofReal cost ∧
      straightError W Q R g ≤ ENNReal.ofReal cost + ENNReal.ofReal (V * P.waste ^ 2) :=
  w17

end WallProfiles

section WallShift

open Deficiency.WallShift WastedSpace.SharpWaste WastedSpace.SharpWaste.Spans MeasureTheory Set
open Deficiency.PhysicalWindows (Grid)
open WastedSpace.SharpWaste.Charging (Tube)
open Deficiency.WallEndpoints (left right)
open scoped ENNReal

example {ζ : ℝ → ℂ} (m : Measurable ζ) (unit : ∀ x, ‖ζ x‖ ≤ 1)
    (a b : ℝ) {d s h p lam : ℝ} (pd : 0 < d) (step : |h| = lam / d)
    (small : lam < 2) (target : s * h = p) :
    (∫⁻ v in Icc a b, Deficiency.WallShift.difference ζ p h v) ≤
      ENNReal.ofReal (4 / (2 - lam)) * (∫⁻ t in Icc a b, meanDeviation ζ s d t) +
        ENNReal.ofReal (4 / d) :=
  fixed_shift m unit a b pd step small target

example (K D : ℝ) :
    ∀ᶠ E : ℝ in atTop,
    let δ := E ^ (-1 / 12 : ℝ)
    let u := E ^ (-1 / 6 : ℝ)
    let e := E ^ (-1 / 3 : ℝ)
    let β := E ^ (-1 / 8 : ℝ)
    ∀ {n : ℕ} {L : ℝ} {P : Packing (Fin n) L L}, 0 ≤ L →
    let tile := P.pinwheelCompletion
    let l := left e
    let r := right L e
    ∀ {d : TransportDirection} {W U Y α J A ρ ξ b γ : ℝ} {I : Finset ℤ}
      {V : ↥I → Tube tile δ}
      {F : TransverseFlow (d.sectionVelocity (capVelocity tile δ)) l},
      Grid F r W U Y e α β K J A ρ ξ D b γ I V →
      ∀ {G : Set ℝ} {cost : ℝ → ℝ} {y t : ℝ},
      EntryBudget tile δ d F r cost →
      y ∈ Icc (-10) (L + 10) → t ∈ Icc (-10) (L + 10) → y ≤ t →
      (∀ z ∈ G, Safe F cost y (1 / e ^ 2) u (1 / e ^ 2 * u) z) →
      (∀ z ∈ G, ∃ i : ↥I, ∀ x, move F y x z ∈ strip (V i) x) →
      ∀ {lam : ℝ}, 0 ≤ lam → lam < 2 → ∀ (Δ : ℝ),
      let h := shift Δ lam (e ^ 2)
      let Q := gain F y t
      let ζ := ratio F y t
      ∀ {a c : ℝ} {S : Set ℝ}, MeasurableSet S → S ⊆ Icc a c →
      (∀ z ∈ S, z ∈ G ∧ z + h ∈ G) →
      (∫⁻ z in S, ENNReal.ofReal (4 * integerDistance (Q (z + h) - Q z - |Δ| * lam))) ≤
        ENNReal.ofReal (4 * u) * volume S +
          (ENNReal.ofReal (4 / (2 - lam)) *
            (∫⁻ z in Icc a c, meanDeviation ζ (Δ * e ^ 2) (e ^ 2) z) +
            ENNReal.ofReal (4 / e ^ 2)) :=
  gain_shift K D

variable {ι : Type} {tile : ι → UnitSquare} {δ l : ℝ} {d : TransportDirection}
    {F : TransverseFlow (d.sectionVelocity (capVelocity tile δ)) l}

example (hd : Pairwise fun i j =>
    Disjoint (tile i).openTile (tile j).openTile)
    (hp : 0 < δ) (hs : δ ≤ Real.pi / 8) (y t h : ℝ)
    {G : Set ℝ} (mg : MeasurableSet G) {M : ℝ → ℝ} (mm : Measurable M)
    {p D b H : ℝ} (pp : 0 < p) (sp : p ≤ 1 / 8) (pd : 0 < D)
    (nb : 0 ≤ b) (nh : 0 ≤ H) (sh : H ≤ 1 / 2)
    {P : Point → ℝ} {loss : ℝ≥0∞} (nm : ∀ z ∈ G, 0 ≤ M z) :
    let I := Icc y t
    let X := magnitude tile δ (across d) ∘ flight F y id
    let Y := magnitude tile δ (across d) ∘ flight F y (fun z => z + h)
    let Q := gain F y t
    let R := iterated I G (fun z => ENNReal.ofReal (weight D (M z.2)) *
      ENNReal.ofReal (rise (X z) (Y z)))
    (∀ z ∈ G, ∀ x ∈ I, P (x, z) ≤ M z ∧ X (x, z) ∈ Icc 0 H ∧ Y (x, z) ∈ Icc 0 H) →
    (∫⁻ z in G, ENNReal.ofReal (4 * integerDistance (Q (z + h) - Q z - p))) ≤ loss →
    ENNReal.ofReal p * volume G ≤
      ENNReal.ofReal (p / D) * (∫⁻ z in G, ENNReal.ofReal (M z)) +
        (R + (ENNReal.ofReal (1 / 4) * loss +
          ENNReal.ofReal (4 * p * H) * pairMass I G X Y Spans.difference)) ∧
    R ≤ ENNReal.ofReal (D / 8 + b / 2) * pairMass I G X Y (jumpPart b) +
      (ENNReal.ofReal (2 * b + 2 * H ^ 3) * pairMass I G X Y Spans.difference +
        ENNReal.ofReal H * (pairMass I G X Y (jointPart b) +
          iterated I G (fun z => ENNReal.ofReal |Y z - P z|))) :=
  gain_comparison (F := F) hd hp hs y t h mg mm pp sp pd nb nh sh nm

end WallShift

section SampledGain

open WastedSpace.SharpWaste WastedSpace.SharpWaste.Spans MeasureTheory Set
open WastedSpace.SharpWaste.Charging (Tube Work)
open Deficiency.PhysicalWindows (Grid profiles longitudinal)
open Deficiency.WallEndpoints (left right)
open Deficiency.WallPhase (Column Endpoint)
open Deficiency.WallShift (gain shift)
open scoped ENNReal

example :
    ∃ B > (0 : ℝ), ∀ {α : ℝ}, 0 < α → α ≤ 1 / 4 → ∃ C > (0 : ℝ),
    ∀ {n : ℕ} {L E e δ : ℝ} (P : Packing (Fin n) L L), 0 ≤ L → P.waste ≤ E →
    0 < e → e ≤ 1 → 1 ≤ E * e → e ≤ δ / 2 → δ ≤ slopeCutoffAngle →
    let tile := P.pinwheelCompletion
    let d := e ^ 2
    ∀ {K H A : ℝ}, 0 < K → 0 < H → 0 ≤ A →
      (K + 1 + α) * d ≤ δ / 2 → (K + 1 + α) ^ 2 * d ≤ α →
      ∀ (dir : TransportDirection) {J : Set ℝ}, MeasurableSet J → J ⊆ Icc 0 L →
      volume J ≤ ENNReal.ofReal A →
      ∃ U : Set ℝ, MeasurableSet U ∧
        volume U ≤ ENNReal.ofReal (B * P.waste / (K * d)) +
          ENNReal.ofReal ((C * E / d ^ 2 + C * E / e * A) / H) ∧
        ∀ x ∈ Icc 0 L, x ∉ U → ∃ X : Set ℝ, MeasurableSet X ∧
          volume X ≤ ENNReal.ofReal H ∧ Column tile dir δ d L K α x J X :=
  Deficiency.WallPhase.sample_lines

example (K D : ℝ) :
    ∃ C > (0 : ℝ), ∀ᶠ E : ℝ in atTop,
    let δ := E ^ (-1 / 12 : ℝ)
    let u := E ^ (-1 / 6 : ℝ)
    let e := E ^ (-1 / 3 : ℝ)
    let β := E ^ (-1 / 8 : ℝ)
    let d := e ^ 2
    ∀ {n : ℕ} {L : ℝ} {P : Packing (Fin n) L L}, 0 ≤ L → P.waste ≤ E →
    let tile := P.pinwheelCompletion
    let l := left e
    let r := right L e
    ∀ {dir : TransportDirection} {W U Y ξ J A ρ γ b α : ℝ} {I : Finset ℤ}
      {V : ↥I → Tube tile δ}
      {F : TransverseFlow (dir.sectionVelocity (capVelocity tile δ)) l},
      Grid F r W U Y e α β K J A ρ ξ D b γ I V →
      ∀ {R T X : Set ℝ} {cost : ℝ → ℝ} {y t a c p q k σ η : ℝ} {M : Set ℝ},
      y ≤ t → 0 ≤ σ → 0 ≤ η → MeasurableSet R → MeasurableSet T → MeasurableSet X →
      Endpoint tile dir δ d L k σ η y p M R → Endpoint tile dir δ d L k σ η t q M T →
      (∀ z ∈ Icc a c, rowSpan z (C * E) ⊆ M) →
      (∀ z ∈ M, rowSpan z (1 / d) ⊆ Icc 0 L) →
      EntryBudget tile δ dir F r cost →
      (∀ z ∈ Icc 0 L \ X, Safe F cost y (1 / d) u (1 / d * u) z) →
      (∀ z ∈ Icc 0 L \ X, ∃ i : ↥I, ∀ x, move F y x z ∈ strip (V i) x) →
      ∀ {lam : ℝ}, 0 ≤ lam → lam < 2 →
      let h := shift (orient (across dir) q - orient (across dir) p) lam d
      let Q := gain F y t
      ∀ {S : Set ℝ}, MeasurableSet S → S ⊆ Icc a c →
      (∀ z ∈ S, z ∈ Icc 0 L \ X ∧ z + h ∈ Icc 0 L \ X) →
      (∫⁻ z in S, ENNReal.ofReal (4 * integerDistance (Q (z + h) - Q z - |q - p| * lam))) ≤
        ENNReal.ofReal (4 * u) * volume S +
          (ENNReal.ofReal (4 / (2 - lam)) *
            (ENNReal.ofReal (Deficiency.WallPhase.error σ η u q) * volume (Icc a c) +
              2 * (volume X + volume R + 3 * volume T)) + ENNReal.ofReal (4 / d)) :=
  Deficiency.WallPhase.sampled_gain K D

example :
    ∃ C > (0 : ℝ), ∀ {n : ℕ} {L δ : ℝ} (P : Packing (Fin n) L L),
    0 ≤ L → 0 < δ → δ ≤ Real.pi / 8 → ∀ d : TransportDirection,
    let q := magnitude P.pinwheelCompletion δ (across d)
    ∃ w : Point → ℝ≥0∞, Measurable w ∧
      (∫⁻ p, w p) ≤ ENNReal.ofReal (C * P.waste) ∧
      Deficiency.WallVariation.Along q w ∧ Controlled (q ∘ Prod.swap) (w ∘ Prod.swap) :=
  Deficiency.WallVariation.density

example (K D : ℝ) :
    ∃ C B : ℝ, 0 < C ∧ 0 < B ∧ ∀ᶠ E : ℝ in atTop,
    let δ := E ^ (-1 / 12 : ℝ)
    let u := E ^ (-1 / 6 : ℝ)
    let e := E ^ (-1 / 3 : ℝ)
    let β := E ^ (-1 / 8 : ℝ)
    let d := e ^ 2
    ∀ {n : ℕ} {L : ℝ} {P : Packing (Fin n) L L}, 0 ≤ L → P.waste ≤ E →
    let tile := P.pinwheelCompletion
    let l := left e
    let r := right L e
    ∀ {dir : TransportDirection} {W U Y ξ J A ρ γ b α η : ℝ} {I : Finset ℤ}
      {Q : ↥I → Tube tile δ} {R : ↥I → Work}
      {F : TransverseFlow (dir.sectionVelocity (capVelocity tile δ)) l},
      Grid F r W U Y e α β K J A ρ ξ D b γ I Q →
      0 < W → γ ≤ 1 / 10 → 0 ≤ ξ → profiles Q R l r K ρ η →
      ∀ {ν μ : ℝ}, longitudinal Q R W ν μ ≠ ∞ →
      ∀ {Z T X M : Set ℝ} {cost : ℝ → ℝ} {y t a c p q k σ τ H b₀ : ℝ},
      y ≤ t → 0 ≤ σ → 0 ≤ τ → MeasurableSet Z → MeasurableSet T →
      MeasurableSet X → MeasurableSet M →
      Endpoint tile dir δ d L k σ τ y p M Z → Endpoint tile dir δ d L k σ τ t q M T →
      (∀ z ∈ Icc a c, rowSpan z (C * E) ⊆ M) →
      (∀ z ∈ M, rowSpan z (1 / d) ⊆ Icc 0 L) →
      0 ≤ k * d → k * d ≤ δ → 3 * (k * d) ≤ μ → k * d ≤ H / 2 →
      0 < H → H ≤ 1 / 2 → 0 ≤ b₀ →
      EntryBudget tile δ dir F r cost →
      (∀ z ∈ Icc 0 L \ X, Safe F cost y (1 / d) u (1 / d * u) z) →
      (∀ z ∈ Icc 0 L \ X, ∃ i, ∀ x, move F y x z ∈ strip (Q i) x) →
      let g := magnitude tile δ (across dir)
      ∀ {w : Point → ℝ≥0∞} {V lam D₀ : ℝ} {joint : ℝ≥0∞},
      Measurable w → Deficiency.WallVariation.Along g w → Controlled (g ∘ Prod.swap) (w ∘ Prod.swap) →
      (∫⁻ a in Icc y t ×ˢ M, w a) ≤ ENNReal.ofReal V →
      2 * u ≤ lam → lam ≤ 1 → 0 < D₀ →
      let target := |q - p| * lam
      0 < target → target ≤ 1 / 8 →
      let h := shift (orient (across dir) q - orient (across dir) p) lam d
      let g₁ := g ∘ flight F y id
      let g₂ := g ∘ flight F y (fun z => z + h)
      (∀ N : Set Point, MeasurableSet N →
        (∀ z ∈ N, z.1 ∈ Icc (-10) (L + 10) ∧ z.2 ∈ Icc 0 L \ X ∧ z.2 + h ∈ Icc 0 L \ X ∧
          g₁ z ∈ Icc b₀ H ∧ g₂ z ∈ Icc b₀ H) →
        (∫⁻ z in N, ENNReal.ofReal |g₂ z - g₁ z|) ≤ joint) →
      ∃ S : Set ℝ, MeasurableSet S ∧ S ⊆ Icc a c ∧
        volume (Icc a c \ S) ≤ 2 * (volume X + ENNReal.ofReal (6 * V / H)) ∧
        (∀ z ∈ S, z ∈ Icc 0 L \ X ∧ z + h ∈ Icc 0 L \ X) ∧
        (∀ z ∈ S, ∀ x ∈ Icc y t, g₁ (x,z) ∈ Icc 0 H ∧ g₂ (x,z) ∈ Icc 0 H) ∧
        let diff := ENNReal.ofReal (12 * |h|) * ENNReal.ofReal V
        let phase := ENNReal.ofReal (4 * u) * volume S +
          (ENNReal.ofReal (4 / (2 - lam)) *
            (ENNReal.ofReal (Deficiency.WallPhase.error σ τ u q) * volume (Icc a c) +
              2 * (volume X + volume Z + 3 * volume T)) + ENNReal.ofReal (4 / d))
        let peak := ENNReal.ofReal μ * volume S + ENNReal.ofReal (1 + u) *
          (ENNReal.ofReal (1 / 2) * Deficiency.WallPeaks.high Q R W μ y t M +
            ENNReal.ofReal (2 * ξ * ((diskArea 200).toReal * P.waste)))
        let travel := ENNReal.ofReal (1 + u) *
          ENNReal.ofReal ((2 * W + 2) * B * ((diskArea 200).toReal * P.waste))
        pairMass (Icc y t) S g₁ g₂ Spans.difference ≤ diff ∧
        ENNReal.ofReal target * volume S ≤
          ENNReal.ofReal (target / D₀) * peak +
            (ENNReal.ofReal (D₀ / 8 + b₀ / 2) * pairMass (Icc y t) S g₁ g₂ (jumpPart b₀) +
              (ENNReal.ofReal (2 * b₀ + 2 * H ^ 3) * diff +
                ENNReal.ofReal H * (joint + travel)) +
              (ENNReal.ofReal (1 / 4) * phase + ENNReal.ofReal (4 * target * H) * diff)) :=
  Deficiency.WallGain.local_gain K D

end SampledGain

section WallJump

open WastedSpace.SharpWaste WastedSpace.SharpWaste.Spans MeasureTheory Set
open WastedSpace.SharpWaste.Charging (Tube)
open Deficiency.PhysicalWindows (Weight Flows endpoint response shortFamily free)
open Deficiency.WallReturn (fee heights flux)
open scoped ENNReal

example :
    ∃ C B : ℝ, 0 < C ∧ 0 < B ∧ ∀ {n : ℕ} {L δ E : ℝ} (P : Packing (Fin n) L L),
      0 ≤ L → P.waste ≤ E → 1 ≤ E → 0 < δ → δ ≤ Real.pi / 8 →
      ∀ {w : ℝ → ℝ} {γ ε U ξ e M cap s : ℝ}, Weight w γ ε →
        0 < U → 22 ≤ γ * U → 0 < ξ → 0 < e → 0 < M →
        0 ≤ cap → cap + ξ * e ≤ s ^ 2 → 0 < s → s ≤ 1 →
        ∀ d : TransportDirection,
        let g := magnitude P.pinwheelCompletion δ d
        let f := endpoint P.pinwheelCompletion δ (fun x => w (x / U)) U (U - 12)
          (∫ x, w x) ξ (e * U) M cap d
        let err := ENNReal.ofReal (C * U * P.waste)
        Measurable f ∧ (∀ z, f z ∈ Icc 0 cap) ∧
          (∫⁻ z, ENNReal.ofReal (max (f z - g z) 0)) ≤ err ∧
          (∫⁻ z, ENNReal.ofReal (f z)) ≤ err +
            ENNReal.ofReal ((ξ * e)⁻¹) * ENNReal.ofReal (16 * n / E ^ 4 + B * E ^ 2 * s) :=
  Deficiency.WallPotential.global_bounds

example :
    ∃ C B V : ℝ, 0 < C ∧ 0 < B ∧ 0 < V ∧
    ∀ {n : ℕ} {L δ E : ℝ} (P : Packing (Fin n) L L),
      0 ≤ L → P.waste ≤ E → 1 ≤ E → 0 < δ → δ ≤ Real.pi / 8 →
      ∀ {w : ℝ → ℝ} {γ ε U ξ e M cap s : ℝ}, Weight w γ ε →
        0 < U → 22 ≤ γ * U → 0 < ξ → 0 < e → 0 < M →
        0 ≤ cap → cap + ξ * e ≤ s ^ 2 → 0 < s → s ≤ 1 →
      let tile := P.pinwheelCompletion
      ∀ {l r : ℝ} {F : Flows tile δ l} {d : TransportDirection}
        {α : Type} [Countable α] {T : α → Tube tile δ}
        {cost : ℝ → ℝ} {y t h H b p u a c rate : ℝ} {S : Set ℝ} {R : Set Point},
      let dir := across d
      let g := magnitude tile δ dir
      let Z := flight (F d) y id
      let Z' := flight (F d) y (fun z => z + h)
      let φ := endpoint tile δ (fun x => w (x / U)) U (U - 12) (∫ x, w x) ξ (e * U) M cap dir
      (∀ i, (T i).d = dir → (T i).F.position = (F dir).position) →
      EntryBudget tile δ d (F d) r cost →
      y ∈ Icc l r → t ∈ Icc l r → Icc y t ⊆ Icc (-5) (L + 5) →
      0 < u → u ≤ 1 / 2 → 0 < p → |h| ≤ p → 0 ≤ b → 0 ≤ rate →
      MeasurableSet S → MeasurableSet R →
      (∀ z ∈ S, Safe (F d) cost y p u (p * u) z ∧ Safe (F d) cost y p u (p * u) (z + h)) →
      (∀ z ∈ S, ∀ x ∈ Icc y t, move (F d) y x (z + h) ∈ Icc a c) →
      (∀ z ∈ S, ∀ x ∈ Icc y t, g (Z (x, z)) ∈ Icc 0 H ∧ g (Z' (x, z)) ∈ Icc 0 H) →
      (∀ z ∈ S, ∀ x ∈ Icc y t, x ∈ Icc 0 L → (x, z + h) ∉ R →
        2 * b ≤ g (Z' (x, z)) → free T l r U dir (Z' (x, z)) ∧
          g (Z' (x, z)) - rate * b ≤ φ (Z' (x, z))) →
      ∀ {m : ℕ}, 0 < m →
      let J := heights a c |h| m
      (∀ z ∈ J, z ∈ Icc l r ∧ z + |h| ∈ Icc l r) →
      ∀ B₀ : ℝ,
      let q := response T (shortFamily F w U |h| B₀ ξ (e * U)) l r U M cap dir
      let translation := ENNReal.ofReal (C * U * P.waste)
      let total := translation +
        ENNReal.ofReal ((ξ * e)⁻¹) * ENNReal.ofReal (16 * n / E ^ 4 + B * E ^ 2 * s)
      let dist := (ENNReal.ofReal (2 * (2 * δ * |h|)) + ENNReal.ofReal (2 * (2 * (p * u)))) *
        ENNReal.ofReal (V * P.waste)
      pairMass (Icc y t) S (g ∘ Z) (g ∘ Z') (jumpPart b) ≤
        ENNReal.ofReal (1 + 4 * u) *
          ((ENNReal.ofReal (1 / 4) * (2 * ∫⁻ z in Icc y t ×ˢ J, q z) +
            ENNReal.ofReal (3 / 2) * fee F dir |h| (2 * δ) cap J + total / (2 * m)) +
          ((translation + ENNReal.ofReal cap * flux F dir h) + dist)) +
        (ENNReal.ofReal rate * pairMass (Icc y t) S (g ∘ Z) (g ∘ Z') Spans.difference +
          ENNReal.ofReal H * (volume R + ENNReal.ofReal 10 * volume S)) :=
  Deficiency.WallJump.w16

end WallJump

section WallPrice

open Deficiency Deficiency.Sampling WastedSpace.SharpWaste WastedSpace.SharpWaste.Spans
open WastedSpace.SharpWaste.Charging (Tube Work)
open Deficiency.WallEndpoints (left right)
open Deficiency.WallPhase (Endpoint)
open Deficiency.WallReturn (fee flux)
open Deficiency.PhysicalWindows (Weight Flows Grid profiles longitudinal response shortFamily)
open Deficiency.WallPrice (displacement residual account)
open MeasureTheory Set
open scoped ENNReal Topology

example {w : ℝ → ℝ} {γ ε s τ : ℝ} (weight : Weight w γ ε)
    (ps : 0 < s) (small : 3 * s ≤ 1) (pt : 0 < τ) :
    ∃ α₀ > (0 : ℝ), ∀ {α Y err : ℝ}, 0 < α → α ≤ α₀ → 10 ≤ Y → 0 < err →
    ∀ K D : ℝ, ∃ C B C₁ B₁ V : ℝ, 0 < C ∧ 0 < B ∧ 0 < C₁ ∧ 0 < B₁ ∧ 0 < V ∧
    ∀ᶠ E : ℝ in atTop,
    let δ := E ^ (-1 / 12 : ℝ)
    let u := E ^ (-1 / 6 : ℝ)
    let e := E ^ (-1 / 3 : ℝ)
    let d := e ^ 2
    let β := E ^ (-1 / 8 : ℝ)
    let W := E ^ (1 / 8 : ℝ)
    let U := E ^ (1 / 9 : ℝ)
    let lam := s ^ 4
    let h := lam / d
    let H := e / s ^ 2
    ∀ {n : ℕ} {L : ℝ} (P : Packing (Fin n) L L), 0 ≤ L → P.waste ≤ E →
    let tile := P.pinwheelCompletion
    let l := left e
    let r := right L e
    ∀ {F : Flows tile δ l} {dir : TransportDirection} {ξ J A ρ b η : ℝ}
      {I I₁ I₂ : Finset ℤ} {Q : ↥I → Tube tile δ} {R : ↥I → Work}
      {Q₁ : ↥I₁ → Tube tile δ} {Q₂ : ↥I₂ → Tube tile δ},
      Grid (F .vertical) r W U Y e α β K J A ρ ξ D b γ I₁ Q₁ →
      Grid (F .horizontal) r W U Y e α β K J A ρ ξ D b γ I₂ Q₂ →
      Grid (F dir) r W U Y e α β K J A ρ ξ D b γ I Q →
      profiles Q R l r K ρ η →
      ∀ {ν μ M cap v B₀ : ℝ}, longitudinal Q R W ν μ ≠ ∞ →
      22 ≤ γ * U → 0 < ξ → 0 < M → H ≤ cap → cap + ξ * e ≤ v ^ 2 → 0 < v → v ≤ 1 →
      let axis := across dir
      let g := magnitude tile δ axis
      let resp := response (Sum.elim Q₁ Q₂) (shortFamily F w U h B₀ ξ (e * U)) l r U M cap axis
      ∀ {f : Point → ℝ≥0∞}, Measurable f → WallVariation.Along g f →
      Controlled (g ∘ Prod.swap) (f ∘ Prod.swap) → (∫⁻ p, f p) ≠ ∞ →
      ∀ {Z T O : Set ℝ} {y t p q k σ θ a c a' c' : ℝ} {m : ℕ},
      y ≤ t → 0 ≤ σ → 0 ≤ θ → MeasurableSet Z → MeasurableSet T →
      let I₀ := Icc a c
      let G := Icc a' c'
      let J₀ := WallReturn.heights a' c' h m
      Endpoint tile dir δ d L k σ θ y p G Z → Endpoint tile dir δ d L k σ θ t q G T →
      0 ≤ k * d → k * d ≤ δ → 3 * (k * d) ≤ μ → k * d ≤ H / 2 → H ≤ 1 / 2 →
      (∀ z ∈ I₀, rowSpan z (C * E) ⊆ G) → 0 < m → J₀ ⊆ O →
      (∀ z ∈ O, rowSpan z (1 / d) ⊆ Icc 0 L) →
      let z := |q - p|
      s ^ 2 ≤ z → z * s ^ 2 ≤ 1 →
      let D₀ := Real.sqrt (8 * z)
      let len := volume I₀
      let bad := ENNReal.ofReal (err * (E / e))
      let mass := ∫⁻ a in Icc y t ×ˢ G, f a
      let high := WallPeaks.high Q R W μ y t G
      let pay := ∫⁻ a in Icc y t ×ˢ J₀, resp a
      let floor := ENNReal.ofReal (2 * ξ * ((diskArea 200).toReal * P.waste))
      let joint := ENNReal.ofReal (err * P.waste / d)
      let travel := ENNReal.ofReal (1 + u) *
        ENNReal.ofReal ((2 * W + 2) * B * ((diskArea 200).toReal * P.waste))
      let phase := ENNReal.ofReal (4 * u) * len +
        (ENNReal.ofReal (4 / (2 - lam)) *
          (ENNReal.ofReal (WallPhase.error σ θ u q) * len +
            2 * (bad + volume Z + 3 * volume T)) + ENNReal.ofReal (4 / d))
      let translation := ENNReal.ofReal (C₁ * U * P.waste)
      let total := translation +
        ENNReal.ofReal ((ξ * e)⁻¹) * ENNReal.ofReal (16 * n / E ^ 4 + B₁ * E ^ 2 * v)
      let dist := (ENNReal.ofReal (2 * (2 * δ * h)) + ENNReal.ofReal (2 * (2 * (1 / d * u)))) *
        ENNReal.ofReal (V * P.waste)
      let rate := (2 * ξ + (1 / s ^ 2 + 1) / M + τ) / s ^ 2
      let extra := displacement u rate H (ENNReal.ofReal (err * E ^ 2)) len
        (ENNReal.ofReal (12 * h) * mass) (fee F axis h (2 * δ) cap J₀) (total / (2 * m))
        ((translation + ENNReal.ofReal cap * flux F axis h) + dist)
      ENNReal.ofReal (4 * D₀) * len ≤
        ENNReal.ofReal (E / e) * (∫⁻ a in O, account Q R W μ resp f s h E y t a) +
          residual s z D₀ e u μ len bad high pay mass floor extra joint travel phase :=
  Deficiency.WallPrice.physical weight ps small pt

example {α : Type} [Fintype α] [MeasurableSpace α] [MeasurableSingletonClass α]
    {X : Type*} [LinearOrder X] {m : ℕ} {l r : ℕ → Option X}
    {u : α × ℝ → X → ℝ} {A Y L B ξ : ℝ}
    {h R s : ℕ → ℝ} (ph : ∀ i, 0 < h i) (shrink : Tendsto h atTop (𝓝 0))
    (pr : ∀ᶠ n in atTop, 0 < R n) (cut : Tendsto s atTop (𝓝 0))
    {total : ℕ → ℕ → ℝ≥0∞} {H : ℕ → ℝ≥0∞}
    (fixed : ∀ j, Tendsto (total j) atTop (𝓝 (H j))) (fin : liminf H atTop ≠ ∞)
    (pick : ℕ → ℕ) (later : Tendsto pick atTop atTop)
    (μ : ℕ → ℕ → Measure ℝ) [∀ j n, SFinite (μ j n)] (C : ℝ)
    (charge : ∀ j, ∀ᶠ n in atTop, μ j n univ ≤
      total j (pick n) + ENNReal.ofReal (s j * (10 + 1248 * C)))
    (hu : ∀ x ∈ columns m l ++ columns m r, Measurable (fun z => u z x))
    (localPrice : ∀ᵐ v : ℝ,
      let xs := columns m l ++ columns m r
      let cost := 4 * Real.sqrt 8 * ∑ a : α, jumps m l r (u (a, v))
      cost ≠ 0 → ∀ j, 3 * s j ≤ 1 →
        (∀ a : α, ∀ p ∈ 0 :: xs.map (u (a, v)), ∀ q ∈ 0 :: xs.map (u (a, v)), p ≠ q →
          (s j) ^ 2 ≤ |q - p| ∧ |q - p| * (s j) ^ 2 ≤ 1) →
        ∃ err : α → ℕ × ℕ → ℝ≥0∞,
          (∀ a, Tendsto (fun k : ℕ × ℕ => err a k / ENNReal.ofReal (R k.2 * h k.1))
            (atTop.curry atTop) (𝓝 0)) ∧
          ∀ᶠ i in atTop, ∀ᶠ n in atTop,
            ENNReal.ofReal ((1 - h i) * cost) * ENNReal.ofReal (h i) ≤
              μ j n (Icc (v - h i / 2) (v + h i / 2)) +
                (∑ a, ((xs.length : ℝ≥0∞) + 1) * err a (i, n)) / ENNReal.ofReal (R n))
    {v w : ℕ → ℕ → ℝ} {T : ℕ → ℝ} (ha : 0 < A) (hy : 0 < Y)
    (paid : ∀ᶠ k in atTop, A * (2 * (m / (m + 1 : ℝ)) - mean m (v k) - mean m (w k)) ≤ T k)
    (capCost : ∀ δ : ℝ, 0 < δ → ∀ᶠ k in atTop, Y * T k ≤ L * B / 2 + ξ + δ) :
    let ν := (Measure.count : Measure α).prod (volume : Measure ℝ)
    (∀ i < m, Tendsto (fun k => v k i) atTop (𝓝 (value (energy ν u) (l i)))) →
    (∀ i < m, Tendsto (fun k => w k i) atTop (𝓝 (value (energy ν u) (r i)))) →
    (∀ x ∈ columns m l ++ columns m r, Integrable (fun z => u z x ^ 2) ν) →
    (∀ᵐ z ∂ν, Capped m A l (u z) ∧ Capped m A r (u z)) →
    Y * A * (2 * (m / (m + 1 : ℝ)) -
      A * Real.sqrt A * OpenList.coefficient * (liminf H atTop).toReal /
        (8 * Real.sqrt 8)) ≤ L * B / 2 + ξ :=
  Deficiency.WallPrice.sample_mesh ph shrink pr cut fixed fin pick later μ C charge hu
    localPrice ha hy paid capCost

example {C : ℝ} (pc : 0 < C)
    (L B : ℕ → Fin 4 → ℝ≥0∞) (H : ℕ → ℕ → Fin 4 → ℝ≥0∞)
    (area : ∀ j, ∀ ε > (0 : ℝ), ∀ᶠ n in atTop,
      ∑ s, (2 * L n s + 2 * B n s + H j n s) ≤ ENNReal.ofReal (4 + ε))
    (mesh : ∀ (pick : ℕ → ℕ) (l b : Fin 4 → ℝ≥0∞) (h : ℕ → Fin 4 → ℝ≥0∞),
      StrictMono pick →
      (∀ s, Tendsto (fun n => L (pick n) s) atTop (𝓝 (l s))) →
      (∀ s, Tendsto (fun n => B (pick n) s) atTop (𝓝 (b s))) →
      (∀ j s, Tendsto (fun n => H j (pick n) s) atTop (𝓝 (h j s))) →
      (∀ j s, ∀ᶠ n in atTop, H j (pick n) s ≤ 5) →
      ∀ s, l s ≠ ∞ → b s ≠ ∞ → liminf (fun j => h j s) atTop ≠ ∞ →
      ∀ A : ℝ, 0 < A → ∀ ξ : ℝ, 0 < ξ → ∀ᶠ m : ℕ in atTop,
        C ^ (-(8 / 3 : ℝ)) * A * (2 * (m / (m + 1 : ℝ)) -
          A * Real.sqrt A * OpenList.coefficient * (liminf (fun j => h j s) atTop).toReal /
            (8 * Real.sqrt 8)) ≤ (l s).toReal * (b s).toReal / 2 + ξ) :
    Wall.critical ≤ C :=
  Deficiency.WallPrice.coefficient pc L B H area mesh

end WallPrice

section WallAllocation

open Deficiency Deficiency.Sampling Deficiency.LocalEstimates
open WastedSpace.SharpWaste WastedSpace.SharpWaste.Spans MeasureTheory Set
open WastedSpace.SharpWaste.Charging (Tube Work)
open Deficiency.PhysicalWindows (Grid profiles longitudinal response budget Flows)
open Deficiency.WallAllocation (low middle remainder phase captured sectionCost)
open scoped ENNReal Topology

example {n : ℕ} {L l r δ W U Y e α β K J A ρ ξ D b γ η : ℝ}
    {P : Packing (Fin n) L L} {F : Flows P.pinwheelCompletion δ l}
    {I I' : Finset ℤ} {V : ↥I → Tube P.pinwheelCompletion δ}
    {H : ↥I' → Tube P.pinwheelCompletion δ} {R : (↥I ⊕ ↥I') → Work}
    (v : Grid (F .vertical) r W U Y e α β K J A ρ ξ D b γ I V)
    (u : Grid (F .horizontal) r W U Y e α β K J A ρ ξ D b γ I' H)
    (data : profiles (Sum.elim V H) R l r K ρ η) (early : l ≤ -10) (late : L + 10 ≤ r)
    {x y E h : ℝ} (cx : x ∈ Icc (-5) (L + 5)) (cy : y ∈ Icc (-5) (L + 5))
    (ph : 0 < h) (pe : 0 < E) {X Y' : Set ℝ} (mx : MeasurableSet X) (my : MeasurableSet Y')
    (T : TransportDirection → Point → Tube P.pinwheelCompletion δ) (M cap ν μ : ℝ) :
    let S := Sum.elim V H
    let Rv := R ∘ Sum.inl
    let Rh := R ∘ Sum.inr
    let q := response S T l r U M cap
    let lowPart := ![low H Rh W ν (-5) (L + 5) Y', low H Rh W ν (-5) (L + 5) Y'ᶜ,
      low V Rv W ν (-5) (L + 5) X, low V Rv W ν (-5) (L + 5) Xᶜ]
    let midPart := ![middle V Rv W ν μ (-5) y, middle V Rv W ν μ y (L + 5),
      middle H Rh W ν μ (-5) x, middle H Rh W ν μ x (L + 5)]
    let highPart := ![remainder H Rh W μ (-5) (L + 5) h E (q .vertical) Y',
      remainder H Rh W μ (-5) (L + 5) h E (q .vertical) Y'ᶜ,
      remainder V Rv W μ (-5) (L + 5) h E (q .horizontal) X,
      remainder V Rv W μ (-5) (L + 5) h E (q .horizontal) Xᶜ]
    ∑ i : Fin 4, (2 * (lowPart i / ENNReal.ofReal E) +
      2 * (midPart i / ENNReal.ofReal E) + highPart i) ≤
        budget S R T l r W U h M cap ν μ E :=
  Deficiency.WallAllocation.four_cost v u data early late cx cy ph pe mx my T M cap ν μ

example :
    ∃ C B : ℝ, 0 < C ∧ 0 < B ∧ ∀ K D : ℝ, ∀ᶠ E : ℝ in atTop,
    let δ := E ^ (-1 / 12 : ℝ)
    let W := E ^ (1 / 8 : ℝ)
    let β := E ^ (-1 / 8 : ℝ)
    ∀ {n : ℕ} {L l r : ℝ} {P : Packing (Fin n) L L}, 0 ≤ L → P.waste ≤ E →
    ∀ {dir : TransportDirection} {U Y e α ξ J A ρ b γ η : ℝ} {I : Finset ℤ}
      {Q : ↥I → Tube P.pinwheelCompletion δ} {R : ↥I → Work}
      {F : TransverseFlow (dir.sectionVelocity (capVelocity P.pinwheelCompletion δ)) l},
      Grid F r W U Y e α β K J A ρ ξ D b γ I Q →
      γ ≤ 1 / 10 → profiles Q R l r K ρ η → ∀ ν > (0 : ℝ), ∀ μ a : ℝ,
      (∀ i, Icc (a - E ^ 2) (a + E ^ 2) ⊆ Icc (R i).first (R i).last) →
      ∃ t ∈ Icc (a - E ^ 2) (a + E ^ 2), sectionCost Q R W ν μ t ≤ ENNReal.ofReal (C / ν + B) :=
  Deficiency.WallAllocation.choose_cut

example {f : ℕ → ℝ → ℝ} {a R d ν : ℕ → ℝ} {x u A : ℝ}
    (hx : x ∈ Ioo (0 : ℝ) 1) (pr : ∀ᶠ n in atTop, 0 < R n)
    (pd : ∀ᶠ n in atTop, 0 < d n) (small : Tendsto (fun n => ν n / d n) atTop (𝓝 0))
    (approx : ∀ ε > (0 : ℝ), ∃ h > (0 : ℝ), ∀ᶠ n in atTop, ∀ y, |y - x| ≤ h →
      |f n (a n + R n * y) / d n - u| ≤ ε)
    (loss : ∀ ε > (0 : ℝ), ∀ᶠ n in atTop,
      (∫⁻ t in Icc (a n) (a n + R n), ENNReal.ofReal (|f n t| - ν n - d n * A)) ≤
        ENNReal.ofReal (ε * d n * R n)) :
    |u| ≤ A :=
  Deficiency.WallAllocation.cap_limit hx pr pd small approx loss

example :
    ∃ C > (0 : ℝ), ∀ {n k : ℕ} {δ E ε : ℝ} (P : Packing (Fin n) k k),
      P.waste ≤ E → 1 ≤ E → 1 / Real.sqrt E ≤ δ / 2 → δ ≤ slopeCutoffAngle → 0 < ε →
      ∀ (dir : TransportDirection) {z ρ p : ℝ}, z ∈ Icc (0 : ℝ) k → 0 ≤ ρ → 0 ≤ p →
      let μ := volume.restrict (Ioc (0 : ℝ) k)
      let g := magnitude P.pinwheelCompletion δ (across dir)
      ∀ {j : ℕ}, Coverage (μ.restrict (Iic (j : ℝ))) (phase P dir z) ε ρ p →
        Coverage (μ.restrict (Iic (j : ℝ))ᶜ) (phase P dir z) ε ρ p →
      ∀ (far : Bool) {R : ℝ} {F G : Finset ℤ} {U B : Set ℝ}, 0 < R →
      MeasurableSet U → MeasurableSet B →
      let J := if far then Icc z (k + 5) else Icc (-5) z
      (∀ i ∈ F, (cell R i ∩ J).Nonempty → i ∈ G) →
      ∃ Z : Set ℝ, MeasurableSet Z ∧
        μ Z ≤ volume B + volume U + ENNReal.ofReal (C * E * Real.sqrt E / ε) +
          (∫⁻ w in (Icc (0 : ℝ) k \ U) ×ˢ (Icc (-5 : ℝ) (k + 5) \ cells R F),
            ENNReal.ofReal (g w ^ 2)) / ENNReal.ofReal (2 * ε) ∧
        (∀ x ∉ Z, x ∈ Icc (0 : ℝ) k ∧ x ∉ U ∧ x ∉ B) ∧
        ∀ {a : ℝ → ℝ} {A : ℝ}, 0 < A → Measurable a → Integrable a μ → (∀ x, 0 ≤ a x) →
          ∀ m : ℕ, ∃ l r : ℕ → Option ℝ,
            Admissible (Iic (j : ℝ)) Z a A m l ∧ Admissible (Iic (j : ℝ))ᶜ Z a A m r ∧
            (columns m l ++ columns m r).Pairwise (· < ·) ∧
            A * (2 * (m / (m + 1 : ℝ)) - mean m (fun i => value (captured g R G) (l i)) -
              mean m (fun i => value (captured g R G) (r i))) ≤
              p * (∫ x, a x ∂μ) + A * (2 * (5 * ε + ρ) + p * μ.real Z) :=
  Deficiency.WallAllocation.joint_sample

end WallAllocation

section WallSequence

open Deficiency Deficiency.WallSequence MeasureTheory Set
open scoped ENNReal Topology

example {c : ℝ} (pc : 0 < c) (r : ℕ) :
    ∀ᶠ k : ℕ in atTop, Deficiency.Coefficients.normalized k ≤ c →
      ∃ p : Board c, p.r = r ∧ p.k = k :=
  Deficiency.WallSequence.choose pc r

example {c : ℝ} (p : Board c) {j : ℕ} (hj : j ≤ p.r) :
    ∑ i, (2 * p.lowCost i + 2 * p.midCost i + p.highCost j i) ≤
      ENNReal.ofReal (4 + step p.r) :=
  p.total hj

variable {c A T K : ℝ} {p : ℕ → Board c} {i : Fin 4} {l b : ℝ≥0∞} {h : ℕ → ℝ≥0∞}
    {m n t : ℕ} {u v : Fin m → Option (Fin n)}

example (f : Limits p i l b h) (pc : 0 < c) {ξ : ℝ} (pa : 0 < A) (px : 0 < ξ) :
    ∃ N K : ℝ, 0 < N ∧ 0 < K ∧ ∀ {α : ℝ}, 0 < α → α ≤ 1 / 4 → ∀ᶠ n in atTop,
      ∀ m, ∃ s : Sample (p n) i A ((l.toReal * b.toReal / 2 + ξ) / c ^ (-(8 / 3 : ℝ))) K α m,
        (s.G.card : ℝ) ≤ N :=
  f.samples pc pa px

example (s : Stable p i A T K t u v) (pk : 0 < K) :
    ∃ k : ℕ → ℕ, ∃ hk : Tendsto k atTop atTop, ∃ w, (s.subseq hk).Fits w :=
  s.profiles pk

example {s : Stable p i A T K t u v} {w : Fin t × ℝ → Fin n → ℝ}
    (fit : s.Fits w) (f : Limits p i l b h) (pc : 0 < c) (pa : 0 < A) :
    ∀ᵐ z ∂stripMeasure t, Sampling.Capped m A (WallSequence.extend u) (w z) ∧
      Sampling.Capped m A (WallSequence.extend v) (w z) :=
  fit.capped f pc pa

example (s : Stable p i A T K t u v) (control : Control p i) (f : Limits p i l b h) :
    liminf (fun j => liminf (fun k => s.projected control j k univ) atTop) atTop ≤
      liminf h atTop :=
  s.total control f

example {s : Stable p i A T K t u v} {w : Fin t × ℝ → Fin n → ℝ}
    (fit : s.Fits w) (f : Limits p i l b h) (pc : 0 < c) (pk : 0 < K)
    (control : Control p i) : s.Local control w :=
  fit.local_price f pc pk control

example : 64 / (18 : ℝ) ^ (3 / 8 : ℝ) ≤
    liminf (fun k : ℕ => (packingDeficiency k : ℝ) / (k : ℝ) ^ (3 / 8 : ℝ)) atTop :=
  Deficiency.WallSequence.critical_le_liminf

end WallSequence

section SharpLimit

open Deficiency Deficiency.Thresholds Asymptotics
open scoped Topology

example : 64 / (18 : ℝ) ^ (3 / 8 : ℝ) ≤ liminf gridRatio atTop :=
  SharpLimit.grid_liminf

example : limsup (fun j : ℕ => (deletionThreshold j : ℝ) / (j : ℝ) ^ (8 / 3 : ℝ)) atTop ≤
    9 / 32768 :=
  SharpLimit.threshold_limsup

example {C : ℝ} (estimate : ∀ᶠ k : ℕ in atTop, (cStar k : ℝ) ≤
    64 * (Real.sqrt 2 / 6) ^ (3 / 4 : ℝ) * (k : ℝ) ^ (3 / 8 : ℝ) +
      C * (k : ℝ) ^ (7 / 20 : ℝ)) :
    limsup gridRatio atTop ≤ 64 / (18 : ℝ) ^ (3 / 8 : ℝ) :=
  SharpLimit.grid_limsup_of_hosono estimate

example {b : ℝ} (h : Tendsto normalized atTop (𝓝 b)) :
    Tendsto (fun n : ℕ => (∑ j ∈ Finset.range n, gapRatio (j + 1)) / (n : ℝ))
      atTop (𝓝 (8 / 3 * b)) :=
  gapRatio_cesaro h

example : ∀ᶠ k : ℕ in atTop, minimumSide (k ^ 2 - ⌊21 * (k : ℝ) ^ (3 / 8 : ℝ)⌋₊) = k :=
  SharpLimit.below (by norm_num) SharpLimit.critical_between.1

variable (upper : limsup gridRatio atTop ≤ 64 / (18 : ℝ) ^ (3 / 8 : ℝ))
include upper

example : Tendsto (fun k : ℕ => (cStar k : ℝ) / (k : ℝ) ^ (3 / 8 : ℝ)) atTop
    (𝓝 (64 / (18 : ℝ) ^ (3 / 8 : ℝ))) :=
  SharpLimit.grid_limit upper

example : Tendsto (fun k : ℕ => (packingDeficiency k : ℝ) / (k : ℝ) ^ (3 / 8 : ℝ)) atTop
    (𝓝 (64 / (18 : ℝ) ^ (3 / 8 : ℝ))) :=
  SharpLimit.deficiency_limit upper

example : Tendsto normalized atTop (𝓝 (9 / 32768)) :=
  SharpLimit.threshold_limit upper

example : (fun j : ℕ => (deletionThreshold j : ℝ)) ~[atTop]
    (fun j => 9 / 32768 * (j : ℝ) ^ (8 / 3 : ℝ)) :=
  SharpLimit.threshold_asymptotic upper

example : Tendsto (fun j => (deletionThreshold (j + 1) : ℝ) / deletionThreshold j) atTop (𝓝 1) :=
  SharpLimit.step_limit upper

example : Tendsto (fun n : ℕ => (∑ j ∈ Finset.range n, gapRatio (j + 1)) / (n : ℝ))
    atTop (𝓝 (3 / 4096)) :=
  SharpLimit.gap_mean upper

example : ∀ᶠ k : ℕ in atTop, minimumSide (k ^ 2 - ⌊22 * (k : ℝ) ^ (3 / 8 : ℝ)⌋₊) < k :=
  SharpLimit.above upper SharpLimit.critical_between.2

end SharpLimit

section EffectiveDeficiency

open Deficiency.Effective

example (s : Finset ℝ) {r R : ℝ} (hr : 0 < r) (le : r ≤ R) :
    r * length s R ≤ R * length s r := radius s hr le

example {d k : ℕ} {k₀ : ℝ} (test : Rates d k₀) (le : k₀ ≤ k)
    {z : PointData} (p : Path d k z) : False := no_path test le p

example (red : Reduction) (test : Rates 9 4030) {k : ℕ} (hk : 4030 ≤ k) :
    minimumSide (k ^ 2 - 9) = k := nine red test hk

example (red : Reduction) (test : Tail.Triangle) {d k : ℕ}
    (hd : 101 ≤ d) (size : 19 ^ 3 * d ^ 8 ≤ (2 * k) ^ 3) :
    minimumSide (k ^ 2 - d) = k := large red test hd size

example (eight : Eight) (red : Reduction) (tests : Checks) {k d : ℕ}
    (hk : 2 ≤ k) (size : 23 ^ 3 * d ^ 8 ≤ (2 * k) ^ 3) :
    minimumSide (k ^ 2 - d) = k := integer eight red tests hk size

example (eight : Eight) (red : Reduction) (tests : Checks) {k : ℕ} (hk : 2 ≤ k) :
    ⌊2 / 5 * (k : ℝ) ^ (3 / 8 : ℝ)⌋₊ ≤ cStar k :=
  (comparison k).trans (lower eight red tests hk)

end EffectiveDeficiency

section DeficiencySteps

open Deficiency.Steps

variable (ct : CornerTest) (bt : ChainTest) {k r : ℕ}

example (hk : 1 ≤ k) :
    envelope k ≤ packingDeficiency k ∧ packingDeficiency k ≤ envelope k+1 :=
  gap ct bt hk

example : packingDeficiency 2 = envelope 2+1 ∧ cStar 2 = cStar 1+2 :=
  sharp ct

example (hk : 1 ≤ k) (hr : 1 ≤ r) : cStar (k+r) ≤ cStar k + envelope (r+1) :=
  steps ct bt hk hr

example (fit : 157 ≤ strictPackingNumber 13) (hk : 1 ≤ k) (hr : 12 ≤ r) :
    cStar (k+r) ≤ cStar k+r := twelve ct bt fit hk hr

example (fit : 308 ≤ strictPackingNumber 18) (hk : 1 ≤ k) (hr : 17 ≤ r) :
    cStar (k+r)+1 ≤ cStar k+r := seventeen ct bt fit hk hr

example (fit : 423 ≤ strictPackingNumber 21) (hk : 1 ≤ k) (hr : 20 ≤ r) :
    cStar (k+r)+2 ≤ cStar k+r := twenty ct bt fit hk hr

example (fit : 510 ≤ strictPackingNumber 23) (hk : 1 ≤ k) (hr : 22 ≤ r) :
    cStar (k+r)+3 ≤ cStar k+r := twenty_two ct bt fit hk hr

example (fit21 : 423 ≤ strictPackingNumber 21) (fit22 : 465 ≤ strictPackingNumber 22)
    (fit23 : 510 ≤ strictPackingNumber 23) (hk : 21 ≤ k) : cStar k + 4 ≤ k :=
  linear_from_twenty_one ct bt fit21 fit22 fit23 hk

example (fit : 308 ≤ strictPackingNumber 18) (hk : 1 ≤ k) :
    ∃ i, k ≤ i ∧ i < k+17 ∧ cStar (i+1) ≤ cStar i := nonincrease ct bt fit hk

example (fit : 308 ≤ strictPackingNumber 18) {i j : ℕ} (hi : 1 ≤ i) (le : i ≤ j)
    (same : packingDeficiency i + j = packingDeficiency j + i) : j ≤ i + 16 :=
  level_span ct bt fit hi le same

end DeficiencySteps

section DeletionThresholds

open Deficiency Deficiency.Steps Finite.SixDeletions

variable {k d e r h : ℕ} (ct : CornerTest) (bt : ChainTest)

example : Tendsto cStar atTop atTop := tendsto_cStar

example (hk : 1 ≤ k) :
    deletionThreshold d ≤ k ↔ d < k ^ 2 ∧ ∀ n ≥ k, minimumSide (n ^ 2 - d) = n :=
  Thresholds.le_iff_minimumSide hk

example (k : ℕ) : ∃ n ≥ k, cStar n = tailMinimum k := Thresholds.attained k

example (hk : 1 ≤ k) : deletionThreshold d ≤ k ↔ d ≤ tailMinimum k :=
  Thresholds.inverse hk

example : Monotone deletionThreshold := Thresholds.monotone

example (hd : 1 ≤ d) :
    IsGreatest {n : ℕ | 1 ≤ n ∧ packingDeficiency n ≤ d} (deletionThreshold d - 1) :=
  Thresholds.last_failure hd

example : deletionThreshold 0 = 1 ∧ deletionThreshold 1 = 2 :=
  ⟨Thresholds.zero, Thresholds.one⟩

example (hd : 1 ≤ d)
    (step : ∀ n : ℕ, 1 ≤ n → packingDeficiency (n + r) ≤ packingDeficiency n + h) :
    deletionThreshold d + r ≤ deletionThreshold (d + h) :=
  Thresholds.translate hd step

example (hd : 1 ≤ d) : deletionThreshold d < deletionThreshold (d + 2) :=
  Thresholds.add_two hd

example (hd : 1 ≤ d) (hh : 1 ≤ h) :
    deletionThreshold d + h - 1 ≤ deletionThreshold (d + h) :=
  Thresholds.add ct bt hd hh

example (d : ℕ) : d ≤ deletionThreshold d := Thresholds.linear ct bt d

example (hd : 1 ≤ d) (he : 1 ≤ e) :
    deletionThreshold d + deletionThreshold e ≤ deletionThreshold (d + e) + 2 :=
  Thresholds.superadditive ct hd he

example (six : minimumSide 6 = 3) (uniform : Uniform) (small : FiniteChecks) :
    deletionThreshold 2 = 2 := Thresholds.two ct six uniform small

example (six : minimumSide 6 = 3) (uniform : Uniform) (small : FiniteChecks) {loss : ℕ}
    (bound : ∀ d e : ℕ, 1 ≤ d → 1 ≤ e →
      deletionThreshold d + deletionThreshold e ≤ deletionThreshold (d + e) + loss) :
    2 ≤ loss := Thresholds.sharp ct six uniform small bound

example (hd : 1 ≤ d) (he : 1 ≤ e) (cost : packingDeficiency (r + 1) ≤ e) :
    deletionThreshold d + r ≤ deletionThreshold (d + e) :=
  Thresholds.increment ct hd he cost

example (fit : 157 ≤ strictPackingNumber 13) (hd : 1 ≤ d) :
    deletionThreshold d + 12 ≤ deletionThreshold (d + 12) := Thresholds.twelve ct fit hd

example (fit : 308 ≤ strictPackingNumber 18) (hd : 1 ≤ d) :
    deletionThreshold d + 17 ≤ deletionThreshold (d + 16) := Thresholds.sixteen ct fit hd

example (fit : 423 ≤ strictPackingNumber 21) (hd : 1 ≤ d) :
    deletionThreshold d + 20 ≤ deletionThreshold (d + 18) := Thresholds.eighteen ct fit hd

example (fit : 510 ≤ strictPackingNumber 23) (hd : 1 ≤ d) :
    deletionThreshold d + 22 ≤ deletionThreshold (d + 19) := Thresholds.nineteen ct fit hd

example (fit : 510 ≤ strictPackingNumber 23) {j : ℕ} (hj : 1 ≤ j) :
    22 * j + 2 ≤ deletionThreshold (19 * j) := Thresholds.nineteen_mul ct fit hj

example (fit13 : 157 ≤ strictPackingNumber 13) (fit21 : 423 ≤ strictPackingNumber 21)
    (fit23 : 510 ≤ strictPackingNumber 23) (hd : 12 ≤ d) :
    d + 1 + max (2 * (d / 18)) (3 * (d / 19)) ≤ deletionThreshold d :=
  Thresholds.block_bound ct bt fit13 fit21 fit23 hd

example (h : minimumSide 73 = 9 ∨ minimumSide 91 = 10 ∨ minimumSide 111 = 11) :
    minimumSide 58 = 8 := Thresholds.fifty_eight ct bt h

example (h : deletionThreshold 9 ≤ 9) :
    deletionThreshold 7 ≤ 8 ∧ deletionThreshold 6 ≤ 7 := Thresholds.of_nine ct bt h

end DeletionThresholds

section ThresholdAsymptotics

open Deficiency Deficiency.Thresholds Asymptotics
open scoped Topology

example : (fun d : ℕ => (deletionThreshold d : ℝ)) =Θ[atTop]
    (fun d => (d : ℝ) ^ (8 / 3 : ℝ)) := deletionThreshold_theta

example : (fun k : ℕ => (tailMinimum k : ℝ)) =Θ[atTop]
    (fun k => (k : ℝ) ^ (3 / 8 : ℝ)) := tailMinimum_theta

example : liminf tailRatio atTop = liminf gridRatio atTop := tail_liminf

example : limsup normalized atTop = (liminf gridRatio atTop) ^ (-(8 / 3) : ℝ) :=
  normalized_limsup

example : liminf normalized atTop = (limsup tailRatio atTop) ^ (-(8 / 3) : ℝ) :=
  normalized_liminf

example {k : ℕ} (hk : 1 ≤ k) (hd : 1 ≤ tailMinimum k) :
    ∃ r, 1 ≤ r ∧ r ≤ gap (tailMinimum k) ∧
      cStar k ≤ tailMinimum k + packingDeficiency r := excursion hk hd

example (ct : Steps.CornerTest) (bt : Steps.ChainTest)
    {k : ℕ} (hk : 1 ≤ k) (hd : 1 ≤ tailMinimum k) :
    let t := k - deletionThreshold (tailMinimum k) + 2
    2 ≤ t ∧ t ≤ gap (tailMinimum k) + 1 ∧
      cStar k + 1 ≤ tailMinimum k + Steps.envelope t ∧
      Steps.envelope t ≤ packingDeficiency t :=
  excursion_envelope ct bt hk hd

example : ∃ B > (0 : ℝ), ∀ k : ℕ, 1 ≤ k → 1 ≤ tailMinimum k →
    (cStar k : ℝ) - tailMinimum k ≤ B * (gap (tailMinimum k) : ℝ) ^ (3 / 8 : ℝ) :=
  excursion_bound

example (ratio : Tendsto stepRatio atTop (𝓝 1)) :
    (fun k : ℕ => (cStar k : ℝ) - tailMinimum k) =o[atTop] (fun k => (k : ℝ) ^ (3 / 8 : ℝ)) :=
  excursion_isLittleO ratio

example {b : ℝ} (hb : 0 < b) (h : Tendsto normalized atTop (𝓝 b)) :
    Tendsto stepRatio atTop (𝓝 1) := stepRatio_tendsto hb h

example {a : ℝ} (ha : 0 < a) :
    Tendsto (fun k : ℕ => (cStar k : ℝ) / (k : ℝ) ^ (3 / 8 : ℝ)) atTop (𝓝 a) ↔
      Tendsto (fun d : ℕ => (deletionThreshold d : ℝ) / (d : ℝ) ^ (8 / 3 : ℝ)) atTop
        (𝓝 (a ^ (-(8 / 3) : ℝ))) := Thresholds.tendsto_iff ha

example {a : ℝ} (ha : 0 < a) :
    Tendsto Coefficients.normalized atTop (𝓝 a) ↔
      Tendsto normalized atTop (𝓝 (a ^ (-(8 / 3) : ℝ))) := tendsto_deficiency_iff ha

example : {b | MapClusterPt b atTop normalized} =
    Set.Icc (liminf normalized atTop) (limsup normalized atTop) := Thresholds.limit_points

example {a : ℝ} (ha : a < 8 / 3 * limsup normalized atTop) :
    ∃ᶠ d in atTop, a < gapRatio d := large_gaps ha

example : ((8 / 3 * limsup normalized atTop : ℝ) : EReal) ≤
    limsup (fun d => (gapRatio d : EReal)) atTop := gap_limsup

example {ε : ℝ} (hε : 0 < ε) {m n : ℕ} (h : m ≤ n) :
    (jumps ε m n : ℝ) * Real.log (1 + ε) ≤
      Real.log ((deletionThreshold n : ℝ) / deletionThreshold m) := jump_bound hε h

example {ε : ℝ} (hε : 0 < ε) : ∃ C : ℕ, ∀ n : ℕ, jumps ε n (2 * n) ≤ C :=
  dyadic_jumps hε

example {ε : ℝ} (hε : 0 < ε) :
    (fun n : ℕ => (jumps ε 1 n : ℝ)) =O[atTop] (fun n => Real.log (n : ℝ)) :=
  logarithmic_jumps hε

end ThresholdAsymptotics

section ThresholdConstants

open Deficiency Deficiency.Thresholds Asymptotics

example {d : ℕ} (hd : 1 ≤ d) : (d - 1) ^ 2 ≤ 32 * deletionThreshold d :=
  quadratic_lower hd

example (d : ℕ) :
    max ⌈(((d : ℝ) + 1) / 20) ^ (5 / 2 : ℝ)⌉₊
      ⌈((Real.sqrt (675 ^ 2 + 9525 * (d + 1 : ℝ)) - 675) / 381) ^ 5⌉₊ ≤
        deletionThreshold d :=
  three_lower d

example (h : ∀ k : ℕ, 2 ≤ k → (packingDeficiency k : ℝ) < 25 * (k : ℝ) ^ (3 / 8 : ℝ))
    {d : ℕ} (hd : 1 ≤ d) :
    ⌊(((d : ℝ) + 1) / 25) ^ (8 / 3 : ℝ)⌋₊ + 1 ≤ deletionThreshold d :=
  hosono_lower h hd

example (eight : Effective.Eight) (red : Effective.Reduction)
    (checks : Effective.Checks) {d : ℕ} (hd : 1 ≤ d) :
    deletionThreshold d ≤ ⌈23 / 2 * (d : ℝ) ^ (8 / 3 : ℝ)⌉₊ :=
  effective_upper eight red checks hd

example (red : Effective.Reduction) (test : Effective.Tail.Triangle)
    {d : ℕ} (hd : 101 ≤ d) :
    deletionThreshold d ≤ ⌈19 / 2 * (d : ℝ) ^ (8 / 3 : ℝ)⌉₊ :=
  large_upper red test hd

example (red : Effective.Reduction) {d m : ℕ}
    (lo : 9 ≤ d) (hi : d ≤ 100) (hm : d < m ^ 2) (test : Effective.Rates d m) :
    deletionThreshold d ≤ m := upper_of_rates red lo hi hm test

-- At an integer endpoint the lower test is strict and the upper test is inclusive.
example : ⌊(((199 : ℝ) + 1) / 25) ^ (8 / 3 : ℝ)⌋₊ + 1 = 257 := by
  have hi := (lower_test 199 257).mpr (by decide)
  have lo := (lower_test 199 256).not.mpr (by decide)
  push_cast at hi lo
  omega

example : ⌈23 / 2 * (8 : ℝ) ^ (8 / 3 : ℝ)⌉₊ = 2944 := by
  have hi := (upper_test 23 8 2944).mpr (by decide)
  have lo := (upper_test 23 8 2943).not.mpr (by decide)
  push_cast at hi lo
  omega

example (h : limsup gridRatio atTop ≤ 64 / (18 : ℝ) ^ (3 / 8 : ℝ)) :
    9 / 32768 ≤ liminf normalized atTop := hosono_liminf h

example (h : limsup gridRatio atTop ≤ 64 / (18 : ℝ) ^ (3 / 8 : ℝ))
    {a : ℝ} (ha : a < 3 / 4096) : ∃ᶠ d in atTop, a < gapRatio d :=
  hosono_gaps h ha

example {r : ℝ} (hr : 0 < r) (h : r ^ (1 / 8 : ℝ) ≤ liminf gridRatio atTop) :
    (limsup normalized atTop) ^ 3 ≤ 1 / r := limsup_of_eighth_root hr h

example (h : (54975581388800000 / 2644666443 : ℝ) ^ (1 / 8 : ℝ) ≤ liminf gridRatio atTop) :
    limsup normalized atTop < 0.003636920 := separated_upper h

example (h : (439804651110400000 / 2644666443 : ℝ) ^ (1 / 8 : ℝ) ≤ liminf gridRatio atTop) :
    limsup normalized atTop < 0.001818460 := middle_upper h

example (k d : ℕ) : Example.cost k ≤ d ↔ k < Example.cutoff d := Example.inverse k d

example : Monotone Example.cost ∧ Example.cost 1 = 1 := ⟨Example.monotone, Example.one⟩

example (m n : ℕ) : Example.cost (m + n) ≤ Example.cost m + Example.cost n :=
  Example.subadditive m n

example : (fun k : ℕ => (Example.cost k : ℝ)) =Θ[atTop] (fun k => (k : ℝ) ^ (3 / 8 : ℝ)) :=
  Example.cost_theta

example (j : ℕ) :
    32 * Example.cutoff (8 ^ (j + 1) - 1) < Example.cutoff (8 ^ (j + 1)) :=
  Example.jumps j

end ThresholdConstants

example {k : ℕ} (hk : 2 ≤ k) : minimumSide (k ^ 2 - 1) = k :=
  StripMeasure.minimumSide_sq_sub_one hk

namespace Finite

example (h : BoardCertificate 37 (6 + 1 / 2)) : minimumWaste (6 + 1 / 2) = 25 / 4 :=
  minimumWaste_six_and_half h

example (small : SmallBoards) (field : HalfIntegerField) {k : ℕ} (hk : 6 ≤ k) :
    25 / 4 ≤ minimumWaste (k + 1 / 2) :=
  minimumWaste_half_integer small field hk

example (small : SmallBoards) (field : HalfIntegerField) :
    IsLeast {w : ℝ | ∃ k : ℕ, 6 ≤ k ∧ minimumWaste (k + 1 / 2) = w} (25 / 4) :=
  isLeast_half_integer small field

example (field : HalfIntegerField) {k l : ℕ} (hk : 12 ≤ k) (hl : 12 ≤ l) :
    packingNumber (k + 1 / 2) (l + 1 / 2) ≤ k * l + (k + l + 1) / 2 - 6 :=
  rectangle_half_integer field hk hl

example (field : FineField) {k l : ℕ} (hk : 16 ≤ k) (hl : 16 ≤ l) :
    packingNumber (k + 1 / 2) (l + 1 / 2) ≤ k * l + (k + l) / 2 - 6 :=
  rectangle_fine field hk hl

example (field : WallEnvelope) {k : ℕ} (hk : 16 ≤ k) :
    (k : ℝ) + 1 / 2 + 1 / (84 * (k + 1 / 2 : ℝ)) < minimumSide (k ^ 2 + k - 5) :=
  minimumSide_half_integer_gain field hk

example {L : ℝ} (hL : 16 ≤ L) (hx : FineGrid.WindowBound FineGrid.xWallWeight L)
    (hy : FineGrid.WindowBound FineGrid.yWallWeight L) : WallGains L (FineGrid.density L L) :=
  FineGrid.wallGains_of_window_bounds hL hx hy

example {k : ℕ} (hk : 16 ≤ k) : let L : ℝ := k + 1 / 2
    WallGains L (FineGrid.density L L) := FineGrid.wallGains hk

example {k : ℕ} (hk : 16 ≤ k) (field : let L : ℝ := k + 1 / 2
    LocalField fineProfile L L (FineGrid.density L L)) :
    (k : ℝ) + 1 / 2 + 1 / (84 * (k + 1 / 2 : ℝ)) < minimumSide (k ^ 2 + k - 5) :=
  minimumSide_half_integer_gain_of_fineGrid hk field

example (field : ∀ k : ℕ, 16 ≤ k → let L : ℝ := k + 1 / 2
    LocalField fineProfile L L (FineGrid.density L L)) : WallEnvelope :=
  wallEnvelope_of_fineGrid field

example (field : ∀ k : ℕ, 16 ≤ k → let L : ℝ := k + 1 / 2
      LocalField fineProfile L L (FineGrid.density L L))
    (gains : ∀ k : ℕ, 16 ≤ k → let L : ℝ := k + 1 / 2
      WallGains L (FineGrid.density L L)) : WallEnvelope :=
  wallEnvelope_of_fineGrid field gains

example (h : Certificates) {k : ℕ} (lo : 7 ≤ k) (hi : k ≤ 10) :
    (k : ℝ) + 7 / 16 < minimumSide (k ^ 2 + k - 6) :=
  minimumSide_seven_sixteenths h lo hi

example : (gridEndpoints.filter Endpoint.certified).map Endpoint.count =
    [37, 42, 50, 51, 65, 66, 67, 74, 83, 84, 85, 93] ∧
    (endpoints.filter fun r => !r.certified).length = 32 := by decide

example (h : GridCertificates) (cited : CitedBounds) {x : ℝ} {n : ℕ}
    (lo : 6 ≤ x) (hi : x < 10) (more : ⌊x⌋₊ ^ 2 < n) (fit : minimumSide n ≤ x) :
    5 < x ^ 2 - n :=
  five_lt_of_beats_grid h cited lo hi more fit

example (h : GridCertificates) (cited : CitedBounds) {x : ℝ} (lo : 6 ≤ x) (hi : x < 10)
    (small : minimumWaste x ≤ 5) : packingNumber x x = ⌊x⌋₊ ^ 2 :=
  grid_optimal h cited lo hi small

example (h : GridCertificates) (cited : CitedBounds) {x : ℝ} (lo : 6 ≤ x) (hi : x < 10) :
    minimumWaste x ≤ 5 ↔ x ≤ Real.sqrt ((⌊x⌋₊ : ℝ) ^ 2 + 5) :=
  minimumWaste_le_five_iff h cited lo hi

-- Callers can still pass the complete set of fifteen certificates directly.
example (h : Certificates) (cited : CitedBounds) {x : ℝ} (lo : 6 ≤ x) (hi : x < 10) :
    minimumWaste x ≤ 5 ↔ x ≤ Real.sqrt ((⌊x⌋₊ : ℝ) ^ 2 + 5) :=
  minimumWaste_le_five_iff h cited lo hi

end Finite

example {L : ℝ} (h : Goebel.Selection 2 1 5 0 ⟨3, by decide⟩ L) :
    5 + 5 * (√2 / 2) ≤ L :=
  Goebel.thirteen_tiles h

example {a b : ℕ} (ha : 1 ≤ a) (hb : 1 ≤ b)
    (lo : (a : ℝ) - 1 < b * (√2 / 2)) (hi : b * (√2 / 2) < (a : ℝ) + 1)
    (exc : a ≠ 1 ∨ b ≠ 2) :
    ∃ i j : ℕ, ∃ r : Fin b, i + j + 1 = a ∧
      ∀ (k : ℕ) (L : ℝ), Goebel.Selection i j b k r L →
        a + (1 : ℝ) + b * (√2 / 2) + k ≤ L :=
  Goebel.staircase_obstruction ha hb lo hi exc

example (n : ℕ) {W H c s : ℝ} (height : n * c + s = H) :
    ∃ t ∈ Set.Ico (0 : ℝ) 1, n * c * W - n * (1 + s * c - s ^ 2) ≤
      ∑ i ∈ Finset.range n, ((Goebel.Bands.positions ((i + 1 : ℝ) * c * s)
        (c * W + s * H - 1 - (i + 1 : ℝ) * c * s) t).card : ℝ) :=
  Goebel.Bands.band_count n height

section FourBlocks

open WastedSpace.Staircase

example (a : Fits Set.univ (box (21 + 651401 / 1000000) (11 + 651401 / 1000000)) 237)
    (b : Fits Set.univ (box (12 + 651401 / 1000000) (25 + 651401 / 1000000)) 307) :
    minimumSide 1309 ≤ 36 + 651401 / 1000000 ∧
      36 + 651401 / 1000000 < 19 + 25 / Real.sqrt 2 :=
  Goebel.Composition.improve1309 ⟨a, b⟩

example (blocks : Goebel.Composition.Blocks) {m : ℕ} (hm : 36 ≤ m) :
    minimumSide (m ^ 2 + 13) ≤ m + 651401 / 1000000 :=
  Goebel.Composition.upper blocks hm

end FourBlocks

example {m x d : ℝ} (hm : 100 ≤ m) (hx : 1 / 2 < x) (hx' : x < 1)
    (hd : d < (2 * x - 1) * m + 1 / 2) :
    ∃ y c s : ℝ, 1 / 2 < y ∧ y < x ∧ 0 < c ∧ 0 < s ∧ s < 1 / 3 ∧
      c ^ 2 + s ^ 2 = 1 ∧ 15 * c + s = 14 + y ∧ d < Goebel.Bands.excess m y c s :=
  Goebel.Bands.improve hm hx hx' hd

example {m : ℝ} (hm : 100 ≤ m) :
    ∃ c s : ℝ, 0 < c ∧ 0 < s ∧ s < 289 / 1000 ∧ c ^ 2 + s ^ 2 = 1 ∧
      15 * c + s = 14 + 13 / 20 ∧
      (Real.sqrt 2 - 1) * m + 2 - 2 * Real.sqrt 2 < Goebel.Bands.excess m (13 / 20) c s :=
  Goebel.Bands.standard hm

section SideBounds

open WastedSpace.Staircase WastedSpace.CompressionAngles

example {L c s : ℝ} {a q : ℕ} (hc : 0 < c) (hs : 0 < s) (unit : c ^ 2 + s ^ 2 = 1)
    (height : q * c + s = L - a) (wide : c + q * s ≤ a) :
    Fits {0, Real.arccos c} (box L L) ((L - s) ^ 2 - q * (2 + s * c - 2 * s ^ 2)) :=
  Goebel.Bands.square hc hs unit height wide

example {n : ℕ} (hn : 0 < n) :
    let L := Real.sqrt n + 3 / (2 * Real.sqrt n) ^ (1 / 3 : ℝ)
    ∃ β : ℝ, Fits {0, β} (box L L) n :=
  Goebel.two_fits hn

example {n : ℕ} (hn : 0 < n) :
    let X := Real.sqrt n
    let D := (⌊X⌋₊ : ℝ) + 1 - X
    side 2 n ≤ X + min D (3 / (2 * X / D) ^ (1 / 3 : ℝ)) :=
  Goebel.side_two_calibrated hn

example {n : ℕ} (hn : 0 < n) :
    minimumSide n ≤ side 2 n ∧ side 2 n ≤ Real.sqrt n + 3 / (2 * Real.sqrt n) ^ (1 / 3 : ℝ) :=
  ⟨WastedSpace.NonintegerOptima.minimum_le (by decide) n, Goebel.side_two hn⟩

example {k : ℕ} (hk : 0 < k) (j : ℕ) :
    side 2 (k ^ 2 + j) ≤ k + j / (2 * (k : ℝ)) + 3 / (2 * (k : ℝ)) ^ (1 / 3 : ℝ) :=
  Goebel.above_grid hk j

example {β : ℝ} (base : Fits {0, β} (box 42.488224 42.488224) 1765)
    {k : ℕ} (hk : 42 ≤ k) :
    Fits {0, β} (box (k + 0.488224) (k + 0.488224)) ((k : ℝ) ^ 2 + 1) ∧
      side 2 (k ^ 2 + 1) ≤ k + 0.488224 ∧ (k : ℝ) + 0.488224 < k + 1 / 2 :=
  Goebel.one_extra_from_42 base hk

example {n : ℕ} (hn : 10000 ≤ n) : side 2 n < Real.sqrt n + 1 / 2 :=
  Goebel.side_half hn

example (checked : Goebel.HalfUnit.Certificates) {n : ℕ} (hn : 1948 ≤ n) :
    side 2 n < Real.sqrt n + 1 / 2 :=
  Goebel.HalfUnit.side_half_from_1948 checked hn

example {n : ℕ} (hn : 0 < n) :
    side 3 n ≤ Real.sqrt n + 1000 / (n : ℝ) ^ (1 / 5 : ℝ) :=
  Goebel.side_three hn

example : ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, let n : ℕ := k ^ 2 + 1
    c / (n : ℝ) ^ (1 / 6 : ℝ) ≤ side 2 n - Real.sqrt n ∧
    c / (n : ℝ) ^ (1 / 5 : ℝ) ≤ minimumSide n - Real.sqrt n :=
  Goebel.sharp

end SideBounds

section GridGaps

open Real WastedSpace WastedSpace.CompressionAngles WastedSpace.Staircase WastedSpace.GridCutoffs

example :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ r : ℝ, 0 ≤ r → r ≤ 1 / 2 →
      let w := min (k * r) ((k : ℝ) ^ (3 / 5 : ℝ))
      c * w ≤ minimumWaste (k + r) ∧ minimumWaste (k + r) ≤ orientationWaste 3 (k + r) ∧
        orientationWaste 3 (k + r) ≤ 3600 * w :=
  above_grid_waste

example {η : ℝ} (he : 0 < η) (he' : η < 2) :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ m : ℕ, 1 ≤ m → (m : ℝ) ≤ (2 - η) * k →
      let n := k ^ 2 + m
      let y := (k : ℝ) + m / (2 * (k : ℝ))
      √n ≤ y ∧
      c / (k : ℝ) ^ (2 / 5 : ℝ) ≤ minimumSide n - y ∧ minimumSide n ≤ side 3 n ∧
      side 3 n - √n ≤ 1000 / (k : ℝ) ^ (2 / 5 : ℝ) ∧
      c / (k : ℝ) ^ (1 / 3 : ℝ) ≤ side 2 n - y ∧
      side 2 n - √n ≤ 3 / (k : ℝ) ^ (1 / 3 : ℝ) :=
  uniform_gap he he'

example {α Δ : ℝ} (ha : 0 < α) (hd : 0 < Δ)
    (room : α / 2 + Δ < 1) :
    let D := 1 - α / 2
    let h := α / 2 + Δ - Δ ^ 3 / (27 * D)
    let q := (⌈9 * D / (2 * Δ ^ 2)⌉₊ : ℝ)
    let H := q - 1 + h
    let B := q ^ 2 + 1 - H ^ 2
    let c := (q * H - √B) / (q ^ 2 + 1)
    let s := (H + q * √B) / (q ^ 2 + 1)
    α / 2 < h ∧ h < α / 2 + Δ ∧ 0 < c ∧ 0 < s ∧ s < 2 * Δ / 3 ∧
      c ^ 2 + s ^ 2 = 1 ∧ q * c + s = H ∧
      ∀ k : ℕ, ⌈27 * D / (2 * Δ ^ 3) - α / 2⌉₊ ≤ k →
        Fits {0, arccos c} (box (k + h) (k + h)) (↑(k ^ 2 + ⌊α * k⌋₊ : ℕ) : ℝ) :=
  Goebel.Bands.fixed_tilt ha hd room

example {α : ℝ} (ha : 0 < α) (ha' : α < 2) :
    ∃ c > (0 : ℝ), ∃ δ > (0 : ℝ), ∀ Δ : ℝ, 0 < Δ → Δ < δ → ∀ K : ℕ,
      (belowFrom minimumSide α Δ K → c ≤ Δ * (K : ℝ) ^ (2 / 5 : ℝ)) ∧
      (1000 < Δ * (K : ℝ) ^ (2 / 5 : ℝ) → belowFrom (side 3) α Δ K) ∧
      (belowFrom (side 2) α Δ K → c ≤ Δ * (K : ℝ) ^ (1 / 3 : ℝ)) ∧
      (commonFrom α Δ K → belowFrom (side 2) α Δ K) ∧
      (⌈27 * (1 - α / 2) / (2 * Δ ^ 3) - α / 2⌉₊ ≤ K → commonFrom α Δ K) :=
  cutoff_bounds ha ha'

example {α Δ : ℝ} {K : ℕ} (hd : 0 < Δ) (left : 64 * Δ ≤ α / 2)
    (right : 64 * Δ ≤ 1 - α / 2) (pack : stacksFrom α Δ K) :
    ⌈27 * (1 - α / 2 - 2 * Δ) / (2 * Δ ^ 3)⌉₊ ≤ K :=
  stacksFrom_lower hd left right pack

example {y ε : ℝ} (yp : 0 < y) (hy : y < 1) (ep : 0 < ε) :
    ∀ᶠ k : ℕ in atTop, orientationWaste 2 (k + y) ≤
      (3 * (4 * (1 - y)) ^ (1 / 3 : ℝ) + ε) * (k : ℝ) ^ (2 / 3 : ℝ) :=
  Goebel.Bands.fixed_fraction_eventually yp hy ep

end GridGaps

section TiltedRowBounds

open Real TiltedRows WastedSpace WastedSpace.CompressionAngles WastedSpace.Staircase

example {θ h : ℝ} {a d b T L : ℕ} (hp : 0 ≤ h) (hh : h ≤ 1)
    (ht : 1 ≤ T) (hd : 1 ≤ d) (cost : a * T + 2 * (b + 1) * d ≤ 2 * T * d)
    (bases : ∀ k, L ≤ k → k < L + T → Pair θ h b T k (↑(a * k / d : ℕ) : ℝ))
    {k : ℕ} (hk : L ≤ k) :
    Fits {0, θ} (box (k + h) (k + h)) (↑(k ^ 2 + a * k / d : ℕ) : ℝ) :=
  TiltedRows.family hp hh ht hd cost bases hk

example (bases : ∀ k, 47 ≤ k → k < 63 →
    Pair (arccos (3 / √10)) (43 / √10 - 13) 13 16 k (↑(k / 4 : ℕ) : ℝ))
    {k : ℕ} (hk : 47 ≤ k) :
    side 2 (k ^ 2 + k / 4) ≤ k + (43 / √10 - 13) ∧ 43 / √10 - 13 < (0.598 : ℝ) :=
  TiltedRows.quarter bases hk

example (bases : ∀ k, 165 ≤ k → k < 207 →
    Pair (arccos (5 / √26)) ((121 * √26 - 614) / 5) 30 42 k (↑(k / 2 : ℕ) : ℝ))
    {k : ℕ} (hk : 165 ≤ k) :
    let h := (121 * √26 - 614) / 5
    side 2 (k ^ 2 + k / 2) ≤ k + h ∧ h < (0.597 : ℝ) :=
  TiltedRows.half bases hk

example (check : WidthCheck) {k : ℕ} (hk : 47 ≤ k)
    {x : ℝ} (xp : 0 < x) (cube : x ^ 3 = 5 * k) :
    ∃ θ h e : ℝ, 0 < h ∧ h < 3 / 5 ∧ 6 * k / 5 - 6 * x ^ 2 / 5 - 2 * x + 5 / 2 < e ∧
      Fits {0, θ} (box (k + h) (k + h)) ((k : ℝ) ^ 2 + e) :=
  TiltedRows.closed_bound check hk xp cube

example (check : WidthCheck) (small : SmallBoards) {k : ℕ} (hk : 1 ≤ k) :
    orientationWaste 2 (k + 3 / 5) < 4 * (k : ℝ) ^ (2 / 3 : ℝ) :=
  TiltedRows.waste check small hk

end TiltedRowBounds

section GoebelCutoffs

open Real Goebel WastedSpace.CompressionAngles WastedSpace.Staircase

example {L : ℝ} {n : ℕ} (h : Goebel.Family L n) : Irrational L := h.irrational

example {L : ℝ} {n : ℕ} (h : Goebel.Family L n) (large : 100 ≤ L) :
    ∃ T β : ℝ, 0 ≤ T ∧ T < L ∧ Fits {0, β} (box T T) n :=
  h.replacement large

example {L : ℝ} {n : ℕ} (h : Goebel.Family L n) (large : 100 ≤ L) : side 2 n < L :=
  h.improve large

example {k m : ℕ} (hk : 2 ≤ k) (km : k ≤ m) :
    Goebel.Family (m + √2 / 2) (stripCount k + (m ^ 2 - k ^ 2)) ∧
      stripCount k + (m ^ 2 - k ^ 2) ≤ stripCount m :=
  ⟨standard_layers hk km, stripCount_extension hk km⟩

example : stripCount 24 = 586 ∧ stripCount 32 = 1037 ∧ stripCount 36 = 1311 :=
  stripCount_thresholds

example {m : ℕ} (hm : 100 ≤ m) : side 2 (stripCount m) ≤ m + 13 / 20 :=
  standard_large hm

example (free : ∀ m : ℕ, 25 ≤ m → m < 33 →
    ∃ T < (m : ℝ) + √2 / 2, T ∈ feasibleSides (stripCount m))
    (three : ∀ m : ℕ, 33 ≤ m → m < 37 →
      (m : ℝ) + 702259 / 1000000 ∈ sides 3 (stripCount m))
    (two : ∀ m : ℕ, 37 ≤ m → m < 100 →
      (m : ℝ) + (if 61 ≤ m then 13 / 20 else if 52 ≤ m then 2 / 3 else 702259 / 1000000)
        ∈ sides 2 (stripCount m)) : StripChecks :=
  ⟨free, three, two⟩

example (checks : StripChecks) {m : ℕ} :
    (33 ≤ m → side 3 (stripCount m) ≤ m + 702259 / 1000000) ∧
    (37 ≤ m → side 2 (stripCount m) ≤ m + 702259 / 1000000) ∧
    (52 ≤ m → side 2 (stripCount m) ≤ m + 2 / 3) ∧
    (61 ≤ m → side 2 (stripCount m) ≤ m + 13 / 20) :=
  checks.bounds le_rfl

example (checks : StripChecks) {k m : ℕ} (hk : 2 ≤ k) (km : k ≤ m) :
    let n := stripCount k + (m ^ 2 - k ^ 2)
    (586 < n → minimumSide n < m + √2 / 2) ∧
    (1037 < n → side 3 n < m + √2 / 2) ∧
    (1311 < n → side 2 n < m + √2 / 2) :=
  checks.extensions hk km

example {L : ℝ} {n : ℕ} (free : 586 < n → ∃ T < L, T ∈ feasibleSides n)
    (two : 1309 < n → ∃ T < L, T ∈ sides 2 n) : Rivals L n :=
  ⟨free, two⟩

example (strips : StripChecks)
    (stairs : ∀ a b : ℕ, 1 ≤ a → 1 ≤ b → b < 100 →
      (a = ⌊(b : ℝ) / √2⌋₊ ∨ a = ⌊(b : ℝ) / √2⌋₊ + 1) →
      SmallCases (a + 1 + b / √2) (2 * a * (a + 1) + b ^ 2))
    (longer : ∀ k : ℕ, 2 ≤ k → k < 100 →
      SmallCases (2 + (stripFloor k + 2) / √2) (stripCount k + 1)) : CutoffChecks :=
  ⟨strips, stairs, longer⟩

example {L : ℝ} {n : ℕ} (h : Goebel.Family L n) (checks : CutoffChecks) :
    (586 < n → minimumSide n < L) ∧ (1309 < n → side 3 n < L) ∧
    (1311 < n → side 2 n < L) :=
  h.cutoffs checks

end GoebelCutoffs

section NarrowStrip

open Narrow Real

variable {k : ℕ} {W H : ℝ}

example (hk : 1 ≤ k) (lo : 1 ≤ W) (hi : W ≤ 2) (test : Admissible k W H) :
    Nonempty (Packing (Fin (k + 2)) W H) := upper hk lo hi test

example (h : LocalBounds) (lo : 1 ≤ W) (hi : W < 2) :
    Nonempty (Packing (Fin (k + 2)) W H) ↔ Admissible k W H :=
  fits_iff h lo hi

example (h : LocalBounds) (odd : Odd k) (lo : 1 ≤ W) (hi : W < 2) :
    Nonempty (Packing (Fin (k + 2)) W H) ↔
      min ((k : ℝ) + 2) (4 - W + k * (2 * √2 - W)) ≤ H :=
  odd_iff h odd lo hi

example (h : LocalBounds) (even : Even k) (lo : 1 ≤ W) (hi : W < 2) :
    Nonempty (Packing (Fin (k + 2)) W H) ↔
      (k : ℝ) + 2 ≤ H ∨ ∃ x : ℝ, 0 < x ∧ x ≤ 1 ∧ height k W x ≤ H :=
  even_iff h even lo hi

example (h : LocalBounds) (lo : 1 ≤ W) (hi : W < 2) :
    (∃ H : ℝ, H < (k : ℝ) + 2 ∧ Nonempty (Packing (Fin (k + 2)) W H)) ↔
      ∃ x : ℝ, 0 < x ∧ x ≤ 1 ∧ (Odd k → x = 1) ∧ criticalWidth k x < W :=
  strict_iff h lo hi

example (h : LocalBounds) (odd : Odd k) (lo : 1 ≤ W) (hi : W < 2) :
    (∃ H : ℝ, H < (k : ℝ) + 2 ∧ Nonempty (Packing (Fin (k + 2)) W H)) ↔
      threshold k < W := odd_threshold h odd lo hi

example (h : LocalBounds) (L : ℝ) :
    (∃ W H : ℝ, 1 ≤ W ∧ W < 2 ∧ H < L ∧ Nonempty (Packing (Fin (k + 2)) W H)) ↔
      2 + k * (2 * √2 - 2) < L := open_two h L

example (hk : 1 ≤ k) (hi : W < 2) :
    ∃! x : ℝ, x ∈ Set.Ioo 0 1 ∧ IsMinOn (height k W) (Set.Ioc 0 1) x :=
  minimizing_slope hk hi

example (h : LocalBounds) (hk : 1 ≤ k) (even : Even k) (lo : 1 ≤ W) (hi : W < 2) :
    ∃! x : ℝ, x ∈ Set.Ioo 0 1 ∧ IsMinOn (height k W) (Set.Ioc 0 1) x ∧
      ∀ H : ℝ, Nonempty (Packing (Fin (k + 2)) W H) ↔
        min ((k : ℝ) + 2) (height k W x) ≤ H := even_minimum h hk even lo hi

example (h : LocalBounds) {L : ℕ} (hL : 3 ≤ L) :
    (∃ W H : ℝ, 1 ≤ W ∧ W < 2 ∧ H < L ∧ Nonempty (Packing (Fin (k + 2)) W H)) ↔
      k + 2 ≤ 2 + ⌊((L : ℝ) - 2) * (1 + √2) / 2⌋₊ := open_capacity h hL

end NarrowStrip

section GoebelRing

open Goebel.Ring

example {a b : ℕ} (ha : 1 ≤ a) (hb : 4 ≤ b) (bal : |(a : ℝ) - b * ρ| < 1) :
    board a b < a + 1 + b * ρ ∧
    (∃ P : Packing (Goebel.Ring.Index a b) (board a b) (board a b),
      P.tile = placement (board a b)) ∧
    Fintype.card (Goebel.Ring.Index a b) + 4 * b = original a b + 4 * a :=
  smaller ha hb bal

example {a i j : ℕ} (eq : i + j + 2 = a) :
    ∃ p : Goebel.Ring.Corner a, address p = (i, j) := front eq

example : Fintype.card (Goebel.Ring.Index 13 18) = 668 ∧ board 13 18 = 15 + 8 * √2 ∧
    board 13 18 < 14 + 9 * √2 := example668

example :
    ∃ (P : Packing (Fin 668) (15 + 8 * √2) (15 + 8 * √2)) (e : Fin 668 ≃ Goebel.Ring.Index 13 18),
      P.tile = placement (15 + 8 * √2) ∘ e := packing668

example {X c s : ℝ} (hx : X < 1 - ρ / 2) (hs : 0 < s)
    (sc : s ≤ c) (unit : c ^ 2 + s ^ 2 = 1) (free : MarkFree X c s) :
    X < 1 - (c + s) / 2 + ρ * s * c := short_slice hx hs sc unit free

example {q r : UnitSquare} (h : Exceptional q) (k : Exceptional r) :
    ¬ Disjoint q.closedTile r.closedTile := corner_unique h k

variable {ι : Type*} [Fintype ι] {tile : ι → UnitSquare} {a b n r p t : ℕ}

example (ha : 1 ≤ a) (hb : 4 ≤ b) (cover : Goebel.Ring.Cover tile (marks a b))
    (area : n ≤ enclosed a b + Fintype.card ι) :
    n + 4 * b ≤ original a b + 4 * a + correction a b := loss ha hb cover area

example (ha : 1 ≤ a) (hb : 9 ≤ b) (bal : |(a : ℝ) - b * ρ| < 1)
    (cover : Goebel.Ring.Cover tile (marks a b)) (area : n ≤ enclosed a b + Fintype.card ι) :
    n + 4 ≤ original a b := cutoff ha hb bal cover area

example (cover : Goebel.Ring.Cover tile (marks 13 18)) (area : n ≤ 568 + Fintype.card ι) :
    Fintype.card ι ≤ 104 ∧ n ≤ 672 := at688 cover area

example (ha : 1 ≤ a) (hb : 4 ≤ b) (cover : Goebel.Ring.Cover tile (marks a b))
    (outside : (original a b : ℝ) ≤ (enclosed a b : ℝ) + Fintype.card ι + budget r p t) :
    4 * (b : ℝ) - 4 * a - correction a b ≤ budget r p t :=
  vacancies ha hb cover outside

example (bal : |(a : ℝ) - b * ρ| < 1) (hp : p ≤ 4)
    (h : 4 * (b : ℝ) - 4 * a - correction a b ≤ budget r p t) :
    (4 - 2 * √2) * b ≤ (2 * √2 + 3 * Real.pi / 2 - 2) * (r + p + t : ℝ) + 24 :=
  linear_vacancies bal hp h

example (h : 16 ≤ budget r p t) : 3 ≤ r + p + t ∧ (p = 0 → 4 ≤ r + t ∨ r = 0) :=
  vacancies688 h

example (cover : Goebel.Ring.Cover tile (marks 13 18))
    (outside : (688 : ℝ) ≤ 568 + Fintype.card ι + budget r p t) :
    16 ≤ budget r p t ∧ 3 ≤ r + p + t ∧ (p = 0 → 4 ≤ r + t ∨ r = 0) :=
  change688 cover outside

end GoebelRing

example {L : ℝ} {n : ℕ} (h : Goebel.Family L n) (many : ⌊L⌋₊ ^ 2 < n) :
    L - 3 / 4 < L ^ 2 - n :=
  h.waste many

example {L : ℝ} {n : ℕ} (h : Goebel.Family L n) (many : ⌊L⌋₊ ^ 2 < n)
    (hL : 2000 ^ 5 + 1 ≤ L) :
    1 / 2 - 1000 * L ^ (-(2 / 5) : ℝ) ≤ L - minimumSide n :=
  h.saving many hL

example {a b : ℕ} {L : ℝ} (h : |(a : ℝ) - b / Real.sqrt 2| < 1)
    (side : L = a + 1 + b / Real.sqrt 2) (hL : 2000 ^ 5 + 1 ≤ L) :
    let n := 2 * a * (a + 1) + b ^ 2
    1 / 2 - 1000 * L ^ (-(2 / 5) : ℝ) ≤ L - minimumSide n ∧
      L - minimumSide n ≤ 1 / 2 + 1 / L :=
  Goebel.staircase_saving h side hL

example {a b : ℕ → ℕ} {L : ℕ → ℝ}
    (h : ∀ i, |(a i : ℝ) - b i / Real.sqrt 2| < 1)
    (side : ∀ i, L i = a i + 1 + b i / Real.sqrt 2) (grow : Tendsto L atTop atTop) :
    Tendsto (fun i => L i - minimumSide (2 * a i * (a i + 1) + b i ^ 2)) atTop (nhds (1 / 2)) :=
  Goebel.staircase_limit h side grow

example {L x E Y V Vₛ K : ℝ} (hL : 32 ≤ L) (hx : 1 / 33 < x)
    (hE : 0 ≤ E) (hY : 0 ≤ Y) (hK : 0 ≤ K)
    (lower : 4 * (x * L - E) ≤ x * V) (upper : V ≤ Vₛ + 10 * E)
    (pairs : Vₛ ≤ 2 / 5 * K) (patch : 96 / 1000 * K ≤ 4 * E)
    (slits : (96 / 1000 - 142 / 100 * x) * K ≤ 4 * Y)
    (runs : x * (1 - x) * (2 * L - x) ≤ E - Y + x * V / 2) :
    L / 20 < E :=
  Diamonds.waste hL hx hE hY hK lower upper pairs patch slits runs

example {L x N : ℝ} (hL : 10 ^ 6 ≤ L) (hx : 1 / 33 < x) (hx' : x < 1)
    (hN : L / 20 < L ^ 2 - N) :
    let W := L - 1 / 2000
    let a := L - x - 7999
    ∃ c s : ℝ, 0 < c ∧ 0 < s ∧ s < 16 / 1000 ∧ c ^ 2 + s ^ 2 = 1 ∧
      8000 * c + s = W - a ∧ N < W ^ 2 - (s * (W + a) + 16000 * (1 + s * c - s ^ 2)) :=
  Diamonds.comparison hL hx hx' hN

example {m n : ℕ} {L x : ℝ} (eq : L = m + x) (hL : 10 ^ 6 ≤ L)
    (hx : 1 / 33 < x) (hx' : x < 1) (hN : L / 20 < L ^ 2 - n) :
    WastedSpace.CompressionAngles.side 2 n ≤ L - 1 / 2000 :=
  Diamonds.replacement eq hL hx hx' hN

example {m j : ℕ} (hm : 10 ^ 6 ≤ m) (hj : 1 ≤ j) (few : 100 * j ≤ m) :
    (m : ℝ) < minimumSide (m ^ 2 + j) ∧
      WastedSpace.CompressionAngles.side 2 (m ^ 2 + j) < m + 1 / 33 :=
  Diamonds.near_grid hm hj few

namespace Goebel
open Real Set Finset

variable {i j b k : ℕ} {r : Fin b} {L : ℝ}

example (C : Selection i j b k r L)
    (h : |level r - (i - (j : ℝ)) * (√2 / 2)| ≤ 0.293)
    (eq : L = i + (j : ℝ) + 2 + k + b * (√2 / 2)) (t : Fin b) :
    (C.tiles t).angle = π / 4 ∧
    ((C.tiles t).center.1 - C.corner.1 + ((C.tiles t).center.2 - C.corner.2)
      - (i + (j : ℝ) + 2)) * (√2 / 2) = t.val + 1 / 2 :=
  C.central_fixed h eq t

example (C : Selection i j b k r L)
    (h : |level r - (i - (j : ℝ)) * (√2 / 2)| ≤ 0.293)
    (eq : L = i + (j : ℝ) + 2 + k + b * (√2 / 2)) :
    (C.sw.row.Fixed ∧ C.sw.column.Fixed) ∧ (C.ne.row.Fixed ∧ C.ne.column.Fixed) :=
  C.arms_fixed h eq

example (a : ℕ) :
    4 * ∑ i ∈ range a, (a - i) = 2 * a * (a + 1) :=
  stairs a

example (n k : ℕ) :
    n ^ 2 + ∑ i ∈ range k, ((n + i + 1) + (n + i)) = (n+k) ^ 2 :=
  layers n k

example (k : ℕ) :
    65 + ∑ i ∈ range k, ((8 + i + 1) + (8 + i)) = (8+k) ^ 2 + 1 :=
  layers_65 k

example (a b : ℝ) :
    Continuous eightSide ∧ Continuous (movingTile a b) :=
  continuous_motion a b

example :
    eightSide 0 = 2 + √2 ∧ eightSide (π / 4) = 3 ∧
    StrictAntiOn eightSide (Icc 0 (π / 4)) ∧
    ∀ t ∈ Icc (0 : ℝ) (π / 4), 0 ≤ sin t ∧ sin t ≤ cos t ∧ sin t ^ 2 + cos t ^ 2 = 1 :=
  improvement

end Goebel

namespace StripMeasure.Contact
open MeasureTheory

example {a b ε : ℝ} (ha : 3 < a) (hb : 2 < b) (he : 0 < ε) :
    ∃ t : ℝ, 0 < t ∧ t ≤ 1 / 50 ∧ t < 10 * (a - 3) ∧ t < b - 2 ∧ t < ε :=
  small_parameter ha hb he

example {t : ℝ} (ht : 0 < t) :
    (∫ h in 0..t, width t h) = t * (1 + t ^ 2) / 2 :=
  cap ht

example {t A X Y : ℝ} (ht : 0 < t) (h : t ≤ 1 / 50)
    (area : A ≤ ∫ z in 0..t, width t z) (hor : X ≤ 1 + t ^ 2) (vert : Y ≤ t) :
    1 < score (∫ z in 0..t, width t z) (1 + t ^ 2) t true ∧
    score A X Y false ≤ 242551 / 250000 ∧ score A X Y false < 1 :=
  scores ht h area hor vert

end StripMeasure.Contact

namespace WastedSpace.Slicing
open Real

variable {n : ℕ} {L : ℝ}

example (checks : Checks) (hl : 0 ≤ L) (P : Packing (Fin n) L L) :
    √P.angularEnergy ≤ 17 * P.waste :=
  angular checks hl P

example (checks : Checks) (hl : 0 ≤ L) (P : Packing (Fin n) L L) :
    √P.angularEnergy ≤ 20 * P.waste ∧
    L * integerDistance L ≤ P.waste + 400 / √3 * P.waste ^ 2 :=
  appendix checks hl P

example (checks : Checks) {k : ℕ} (hk : 12750 ≤ k)
    (P : Packing (Fin n) (k + 1 / 2 : ℝ) (k + 1 / 2 : ℝ)) : 25 / 4 ≤ P.waste :=
  large_half checks hk P

end WastedSpace.Slicing

namespace CubePacking

example (cover : Dichotomy.Covered) {k : ℕ} (hk : 2 ≤ k) :
    (2 * SquarePacking.cStar k + 3) / 3 ≤ cStar k :=
  cStar_transfer cover hk

example (cover : Dichotomy.Covered) {x : ℝ} (hx : 1 ≤ x) :
    SquarePacking.minimumWaste x / 3 ≤ HypercubePacking.minimumWaste 3 x :=
  minimumWaste_three_transfer cover hx

example (cover : SixFace.Replay .halfStrip) {k : ℕ} (hk : 2 ≤ k) :
    (75 * SquarePacking.cStar k + 44) / 62 ≤ cStar k :=
  cStar_transfer_halfStrip cover hk

example (cover : SixFace.Replay .onePlane) {k : ℕ} (hk : 2 ≤ k) :
    19500 * (SquarePacking.cStar k + 1) < 14000 * (cStar k + 1) + 34391 :=
  cStar_transfer_onePlane cover hk

example (half : SixFace.Replay .halfStrip) {k : ℕ} (hk : 2 ≤ k)
    (hp : 2 ≤ SquarePacking.cStar k) :
    7 * SquarePacking.cStar k ≤ 6 * cStar k :=
  cStar_seven_sixths half hk hp

example (half : SixFace.Replay .halfStrip) {k : ℕ} (hk : 2 ≤ k)
    (hp : 2 ≤ SquarePacking.cStar k) {a : ℝ} (ha : 0 < a) (small : a < 7 / 6) :
    1 + ⌊a * SquarePacking.cStar k⌋₊ ≤ cStar k :=
  cStar_transfer_offset half hk hp ha small

example (plane : SixFace.Replay .onePlane) {a : ℝ}
    (ha : a < 39 / 28 * Deficiency.Wall.critical) :
    ∀ᶠ k : ℕ in atTop, a < (packingDeficiency k : ℝ) / (k : ℝ) ^ (3 / 8 : ℝ) :=
  eventually_lt_deficiency_ratio plane ha

example (plane : SixFace.Replay .onePlane) :
    ENNReal.ofReal (39 / 28 * Deficiency.Wall.critical) ≤
      liminf (fun k : ℕ => ENNReal.ofReal
        ((packingDeficiency k : ℝ) / (k : ℝ) ^ (3 / 8 : ℝ))) atTop :=
  deficiency_liminf_onePlane plane

example (cover : SixFace.Replay .halfStrip) {k j : ℕ} (hk : 2 ≤ k) (hj : 2 ≤ j) (hjk : j ≤ k ^ 2)
    (hp : SquarePacking.minimumSide (k ^ 2 - j) = k) : minimumSide (k ^ 3 - (j + 1)) = k :=
  minimumSide_cube_sub_succ_of_planar cover hk hj hjk hp

example (half : SixFace.Replay .halfStrip) {k j d n : ℕ} (hk : 2 ≤ k) (hj : j ≤ k ^ 2)
    (hp : SquarePacking.minimumSide (k ^ 2 - j) = k) (bound : 62 * d ≤ 75 * j + 44)
    (lo : k ^ 3 - d ≤ n) (hi : n ≤ k ^ 3) : minimumSide n = k :=
  minimumSide_interval_of_le_cStar (by omega) (le_cStar_of_planar half hk hj hp bound) lo hi

example (half : SixFace.Replay .halfStrip) {k : ℕ} (hk : 3 ≤ k)
    (hp : SquarePacking.minimumSide (k ^ 2 - 8) = k) :
    10 ≤ cStar k ∧ minimumSide (k ^ 3 - 10) = k :=
  ⟨ten_le_cStar_of_planar_eight half hk hp, minimumSide_cube_sub_ten_of_planar half hk hp⟩

example {n : ℕ} (lo : 2 ≤ n) (hi : n ≤ 8) : minimumSide n = 2 :=
  minimumSide_eq_two_of_le_eight lo hi

example : strictPackingNumber 2 = 1 ∧ cStar 2 = 6 :=
  ⟨strictPackingNumber_two_eq_one, cStar_two_eq_six⟩

example {n : ℕ} (lo : 9 ≤ n) (hi : n ≤ 10) : minimumSide n = 2 + 1 / Real.sqrt 2 :=
  minimumSide_nine_ten lo hi

example {m : ℕ} (hm : 1 ≤ m) : 2 + ((m : ℝ) - 1) / Real.sqrt 2 ≤ minimumSide (m ^ 3 + 1) :=
  minimumSide_grid_succ_lower hm

example : 2.708 ≤ minimumSide 12 ∧ 2 + Real.sqrt 2 ≤ minimumSide 28 ∧
    2 + 3 / Real.sqrt 2 ≤ minimumSide 65 :=
  ⟨minimumSide_twelve_lower, minimumSide_twenty_eight_lower, minimumSide_sixty_five_lower⟩

example : minimumSide 22 = 3 := minimumSide_twenty_two
section
open Seventeen
variable [Orientation.Cover]

example : minimumSide 19 = 3 := minimumSide_nineteen

example {n : ℕ} (lo : 19 ≤ n) (hi : n ≤ 27) : minimumSide n = 3 :=
  minimumSide_eq_three_of_nineteen_le lo hi

-- The animation uses a second cover, with the centre included.
example : minimumSide 19 = 3 :=
  Nineteen.minimumSide_eq_three_of_mark_cover Nineteen.mark_cover (by decide) (by decide)

variable [EdgeSegments.Cover] [FaceTest.Cover] [Patch.Oblique.Certificate]
  [Patch.Triangle.Cover] [Transverse.Cover]

example : Seventeen.MotionTest → Seventeen.FiveGeometry → minimumSide 17 = 3 :=
  minimumSide_seventeen_of_geometry

example {n : ℕ} (lo : 17 ≤ n) (hi : n ≤ 27)
    (motion : Seventeen.MotionTest) (five : Seventeen.FiveGeometry) : minimumSide n = 3 :=
  minimumSide_eq_three_of_seventeen_le_of_geometry motion five lo hi

-- The coordinates and the four groups of geometric inputs used for external checks.
example : Seventeen.Normalized.Motion → Seventeen.Normalized.Cross →
    Seventeen.RoleGeometry → Seventeen.Propagation → minimumSide 17 = 3 :=
  minimumSide_seventeen_of_normalized

example : PathChecks Near → PathChecks (fun R => ¬Near R) → AssignmentChecks →
    Propagation → minimumSide 17 = 3 := minimumSide_seventeen_of_checks

example : Sixteen.OwnershipChecks → PathChecks Near → PathChecks (fun R => ¬Near R) →
    AssignmentChecks → Sixteen.OwnerReduction := Sixteen.OwnershipChecks.reduction

section
open Sixteen
variable (flat : PathChecks Near) (tilted : PathChecks (fun R => ¬Near R))
  (a : AssignmentChecks) (owners : OwnershipChecks) (board : BoardChecks) (rows : RowChecks)

example : FaceTests ∧ AssignmentRules := board.reduction owners flat tilted a
example : LocalTests := rows.localTests
example : minimumSide 16 = 3 := minimumSide_sixteen_of_checks flat tilted a owners board rows
example {n : ℕ} (lo : 16 ≤ n) (hi : n ≤ 27) : minimumSide n = 3 :=
  minimumSide_eq_three_of_sixteen_le_of_checks flat tilted a owners board rows lo hi
example : 11 ≤ cStar 3 := eleven_le_cStar_three_of_checks flat tilted a owners board rows
end

example {q : Sixteen.Tiles} (P : Sixteen.Position q) (h : (Sixteen.misses q).card = 6)
    (motion : MotionTest) : ∃ (S : Sixteen.SixMiss q) (D : S.Directions), D.NoFull := by
  obtain ⟨S⟩ := P.six h
  obtain ⟨D⟩ := S.directions P
  exact ⟨S, D, D.no_full P motion⟩

end

section
open Sixteen
variable (owners : OwnerReduction) (faces : FaceTests) (roles : AssignmentRules)
  (tests : LocalTests)

example : minimumSide 16 = 3 := minimumSide_sixteen_of_geometry owners faces roles tests

example {n : ℕ} (lo : 16 ≤ n) (hi : n ≤ 27) : minimumSide n = 3 :=
  minimumSide_eq_three_of_sixteen_le_of_geometry owners faces roles tests lo hi

example : 11 ≤ cStar 3 := eleven_le_cStar_three_of_geometry owners faces roles tests
end

section
open SquareSections

example (h : LocalChecks) : OneCubeBound := h.oneCube

example (h : LocalChecks) {L : ℝ} (P : Packing (Fin 114) L) (hx : 0 ≤ L) (h5 : L < 5) :
    ∃ z, 20 ≤ (P.squareTiles z).card ∧ Regular P z := twenty_on_one_plane h.oneCube P hx h5

example (h : LocalChecks) : minimumSide 117 = 5 :=
  side_five_from_117 h.oneCube le_rfl (by decide)

example (h : LocalChecks) (planar : SquarePacking.minimumSide 21 = 5) :
    4.98595 < minimumSide 114 ∧ minimumSide 115 = 5 ∧ minimumSide 116 = 5 :=
  ⟨(lower_114 h.oneCube planar).1.trans_le (lower_114 h.oneCube planar).2,
    side_five_from_115 h.oneCube planar le_rfl (by decide),
    side_five_from_115 h.oneCube planar (by decide) (by decide)⟩

example (h : LocalChecks) (candidate : SquarePacking.minimumSide 20 = 5) :
    minimumSide 114 = 5 := side_five_from_114 h.oneCube candidate le_rfl (by decide)

example (cover : OneCubeBound) (q : UnitCube)
    (slab : ∀ p ∈ q.closedTile, p 2 ∈ Set.Icc 0 5) :
    100000 ≤ ∑ j, score q j (height j) := cover q slab

example (cover : OneCubeBound) {L : ℝ} (P : Packing (Fin 114) L) (hx : 0 ≤ L) (h5 : L < 5) :
    ∃ z, 20 ≤ (P.squareTiles z).card ∧ Regular P z := twenty_on_one_plane cover P hx h5

example (cover : OneCubeBound) :
    SquarePacking.minimumSide 20 ≤ minimumSide 114 ∧
    SquarePacking.minimumSide 21 ≤ minimumSide 115 ∧
    SquarePacking.minimumSide 23 ≤ minimumSide 116 := planar_comparisons cover

example (cover : OneCubeBound) {n : ℕ} (lo : 117 ≤ n) (hi : n ≤ 125) : minimumSide n = 5 :=
  side_five_from_117 cover lo hi

example (cover : OneCubeBound) (planar : SquarePacking.minimumSide 21 = 5) {n : ℕ}
    (lo : 115 ≤ n) (hi : n ≤ 125) : minimumSide n = 5 := side_five_from_115 cover planar lo hi

example (cover : OneCubeBound) (planar : SquarePacking.minimumSide 20 = 5) {n : ℕ}
    (lo : 114 ≤ n) (hi : n ≤ 125) : minimumSide n = 5 := side_five_from_114 cover planar lo hi

example (cover : OneCubeBound) (planar : SquarePacking.minimumSide 21 = 5) :
    4.98595 < minimumSide 114 := (lower_114 cover planar).1.trans_le (lower_114 cover planar).2

example (cover : OneCubeBound) (planar : SquarePacking.minimumSide 20 = 5) :
    4.97607 < minimumSide 113 := (lower_113 cover planar).1.trans_le (lower_113 cover planar).2

example (p : SupportTerms) {b₀ b₁ c₀ c₁ h₀ h₁ : ℝ}
    (disk : ∀ b ∈ Set.Icc b₀ b₁, ∀ c ∈ Set.Icc c₀ c₁, b ^ 2 + c ^ 2 ≤ 1)
    (corners : ∀ b ∈ ({b₀, b₁} : Set ℝ), ∀ c ∈ ({c₀, c₁} : Set ℝ),
      ∀ h ∈ ({h₀, h₁} : Set ℝ), 0 ≤ areaTest p integratedArea b c h)
    {b c h : ℝ} (hb : b ∈ Set.Icc b₀ b₁) (hc : c ∈ Set.Icc c₀ c₁) (hh : h ∈ Set.Icc h₀ h₁) :
    0 ≤ areaTest p integratedArea b c h := integratedArea_corner_test p disk corners hb hc hh
end

open GridPlanes

example {k n : ℕ} (hk : 4 ≤ k) (hk' : k ≤ 8) (hn : firstCount k ≤ n) (hmax : n ≤ k ^ 3) :
    Covered k (initialBox k) → minimumSide n = k :=
  minimumSide_eq_of_cover hk hk' hn hmax

example {k : ℕ} (hk : 4 ≤ k) (hk' : k ≤ 8) :
    Covered k (initialBox k) → k ^ 3 - firstCount k ≤ cStar k :=
  cStar_lower_of_cover hk hk'

example : [4, 5, 6, 7, 8].map firstCount = [58, 118, 209, 335, 504] := by decide

end CubePacking

namespace HypercubePacking

example (cover : CubePacking.Dichotomy.Covered) {k : ℕ} (hk : 2 ≤ k) :
    1 + 2 * cStar 2 k / 3 ≤ cStar 3 k :=
  cStar_three_transfer cover hk

example (cover : CubePacking.Dichotomy.Covered) {x : ℝ} (hx : 1 ≤ x) :
    minimumWaste 2 x / 3 ≤ minimumWaste 3 x :=
  minimumWaste_three_transfer cover hx

example {d : ℕ} {ι : Type*} [Fintype ι] {x L : ℝ}
    (P : Packing d ι x) (hx : 0 ≤ x) (hlt : x < L) (marks : Finset (Point d))
    (cover : ∀ q : UnitCube d, q.closedTile ⊆ container d L → ∃ p ∈ marks, p ∈ q.closedTile) :
    Fintype.card ι ≤ marks.card :=
  Piercing.card_le_of_finset P hx hlt marks cover

example {d k : ℕ} (hd : 2 ≤ d) (hk : 2 ≤ k) : minimumSide d (k ^ d - 1) = k :=
  minimumSide_pow_sub_one hd hk

example {d : ℕ} (hd : 2 ≤ d) :
    ∃ C > (0 : ℝ), ∀ x : ℝ, 1 ≤ x → C * minimumWaste 2 x ≤ minimumWaste d x :=
  minimumWaste_transfer hd

example {d : ℕ} (hd : 2 ≤ d) :
    ∃ a > (0 : ℝ), ∀ k : ℕ, 2 ≤ k → 1 + ⌊a * (cStar 2 k : ℝ)⌋₊ ≤ cStar d k :=
  cStar_transfer hd

example {d : ℕ} (hd : 2 ≤ d) :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, c * (k : ℝ) ^ (3 / 8 : ℝ) ≤ (cStar d k : ℝ) :=
  cStar_three_eighths hd

example {d : ℕ} (hd : 2 ≤ d) (j : ℕ) :
    ∀ᶠ k : ℕ in atTop, minimumSide d (k ^ d - j) = k :=
  minimumSide_pow_sub_eventually hd j

example : (38 : ℝ) / 25 ≤ ⨅ n : ℕ, minimumSide (n + 1) 2 :=
  inf_minimumSide_two_cubes

example (a : Seven.AllocationCover) (s : Seven.SimplexCover) {d : ℕ}
    (hd : d ≤ 7) (q : UnitCube d) (hq : q.closedTile ⊆ container d 2) :
    (fun _ => 1) ∈ q.closedTile :=
  UnitCube.center_mem_of_dimension_le_seven a s hd q hq

example (a : Seven.AllocationCover) (s : Seven.SimplexCover)
    {d n : ℕ} [NeZero d] (hd : d ≤ 7) (hn : 2 ≤ n) (hn' : n ≤ 2 ^ d) :
    minimumSide d n = 2 :=
  minimumSide_two_of_dimension_le_seven a s hd hn hn'

example : Seven.AllocationCover → Seven.SimplexCover → minimumSide 7 2 = 2 :=
  minimumSide_seven_two

example {L : ℝ} (hL : 1 ≤ L) : minimumWaste 3 L ≤ 65536000000 * L ^ (3 / 2 : ℝ) :=
  minimumWaste_three_upper hL

example :
    (fun k : ℕ => (cStar 3 k : ℝ)) =O[atTop] (fun k => (k : ℝ) ^ (11 / 8 : ℝ)) :=
  cStar_three_eleven_eighths

example :
    (fun k : ℕ => (cStar 3 k : ℝ)) =O[atTop] (fun k => (k : ℝ) ^ (7 / 5 : ℝ)) :=
  cStar_three_seven_fifths

end HypercubePacking

namespace Piercing
open scoped ENNReal Topology

example {d n : ℕ} [NeZero d] {L : ℝ} (h : HypercubePacking.minimumSide d n < L) :
    (n : ℝ≥0∞) ≤ fractionalNumber d L ∧ fractionalNumber d L ≤ closedNumber d L ∧
    closedNumber d L ≤ interiorNumber d L :=
  ⟨le_fractionalNumber_of_minimumSide_lt h, fractionalNumber_le_closedNumber d L,
    closedNumber_le_interiorNumber d L⟩

example {d n : ℕ} [NeZero d] {L : ℝ} (h : HypercubePacking.minimumSide d n < L) (e : ℕ) :
    n * closedNumber e L ≤ closedNumber (d + e) L :=
  mul_closedNumber_le h e

example (d : ℕ) {L : ℝ} (hl : 1 ≤ L) :
    Tendsto (closedNumber d) (𝓝[>] L) (𝓝 (interiorNumber d L)) :=
  tendsto_closedNumber_right d (zero_le_one.trans hl)

example : closedNumber 3 2 = 1 ∧ interiorNumber 3 2 = 8 := by
  refine ⟨closedNumber_eq_one (.inr rfl) (by norm_num) le_rfl, ?_⟩
  simpa using interiorNumber_eq_grid (d := 3) (m := 2) (.inr rfl) (by decide) (by decide)

example {L : ℝ} (hl : 2 < L) (hu : L ≤ 2 + 1 / Real.sqrt 2) :
    closedNumber 3 L = 8 := closedNumber_three_eq_eight hl hu

example {L : ℝ} (hl : 2 + 1 / Real.sqrt 2 < L) :
    11 ≤ closedNumber 3 L := eleven_le_closedNumber hl

example (q : HypercubePacking.UnitCube 3)
    (hq : q.closedTile ⊆ HypercubePacking.container 3 2.708) :
    ∃ k, Eleven.mark k ∈ q.closedTile := Eleven.hit q hq

example {L : ℝ} (hl : 1 ≤ L) (hu : L ≤ 2.708) :
    closedNumber 3 L = if L ≤ 2 then 1 else if L ≤ 2 + 1 / Real.sqrt 2 then 8 else 11 :=
  closedNumber_three_initial hl hu

example {L : ℝ} (hl : 2 + 1 / Real.sqrt 2 < L) (hu : L ≤ 2.708) :
    closedNumber 3 L = 11 := closedNumber_three_eq_eleven hl hu

example : closedNumber 3 (2 + 1 / Real.sqrt 2) = 8 ∧
    interiorNumber 3 (2 + 1 / Real.sqrt 2) = 11 :=
  ⟨closedNumber_three_eq_eight (lt_add_of_pos_right _ Jump.radius_pos) le_rfl,
    interiorNumber_three_endpoint⟩

example {L : ℝ} (hl : 2 + 1 / Real.sqrt 2 ≤ L) (hu : L < 2.708) :
    interiorNumber 3 L = 11 := interiorNumber_three_eq_eleven hl hu

example {d m : ℕ} {L : ℝ} (hd : 2 ≤ d) (hm : 2 ≤ m) (hl : (m : ℝ) + 1 / Real.sqrt 2 < L) :
    m ^ d < closedNumber d L := grid_lt_closedNumber hd hm hl

example {m : ℕ} {L : ℝ} (hm : 2 ≤ m) (hl : (m : ℝ) + 1 / Real.sqrt 2 < L) :
    m ^ 3 + 3 * (m - 1) ≤ closedNumber 3 L := closedNumber_three_first_step hm hl

example {m : ℕ} {L : ℝ} (hm : 2 ≤ m) (hl : (m : ℝ) + 2 * Real.sqrt 2 / 3 < L) :
    m ^ 3 + 3 * m ≤ closedNumber 3 L := closedNumber_three_second_step hm hl

example (cover : CubePacking.Seventeen.Orientation.Cover) : fractionalNumber 3 3 ≤ 18 :=
  fractionalNumber_three_le_eighteen cover

example (d : ℕ) : Monotone (fractionalNumber d) := fractionalNumber_mono d

example {d : ℕ} {L : ℝ} (big : Real.sqrt d < L) :
    Tendsto (fractionalNumber d) (𝓝[<] L) (𝓝 (fractionalNumber d L)) :=
  tendsto_fractionalNumber_left big

open scoped NNReal in
example {d : ℕ} {L : ℝ} {ι : Type*} [Fintype ι] (w : ι → ℝ≥0)
    (q : ℕ → ι → HypercubePacking.UnitCube d)
    (inside : ∀ n i, (q n i).closedTile ⊆ HypercubePacking.container d L)
    {C : ℝ≥0} (hC : 0 < C)
    (overlap : ∀ p ∈ HypercubePacking.container d L,
      limsup (fun n => testLoad w (q n) p) atTop ≤ C) :
    (∑ i, (w i : ℝ≥0∞)) / C ≤ fractionalNumber d L :=
  fractionalNumber_lower_of_limsup w q inside hC overlap

example (m : SideThree.Construction) : SideThree.OrbitGeometry m := SideThree.orbitGeometry m

example : (225 / 13 : ℝ≥0∞) ≤ fractionalNumber 3 3 := SideThree.lower_one_prism

example {μ : MeasureTheory.Measure (HypercubePacking.Point 3)} (cover : IsFractionalCover 3 μ) :
    17 < μ Set.univ := SideThree.mass_gt_seventeen cover

example : (52 / 3 : ℝ≥0∞) ≤ fractionalNumber 3 3 := SideThree.lower_two_prisms

example : Tendsto (fractionalNumber 3) (𝓝[<] (3 : ℝ)) (𝓝 (fractionalNumber 3 3)) :=
  SideThree.tendsto_fractionalNumber_three_left

example : ∀ᶠ L : ℝ in 𝓝[<] (3 : ℝ), 17 < fractionalNumber 3 L :=
  SideThree.eventually_gt_seventeen

example (orientation : CubePacking.Seventeen.Orientation.Cover) :
    (52 / 3 : ℝ≥0∞) ≤ fractionalNumber 3 3 ∧ fractionalNumber 3 3 ≤ 18 :=
  fractionalNumber_three_interval orientation

namespace SideThree.Twenty

example {S : Finset (HypercubePacking.Point 3)} (layout : TwoFaceLayout S) :
    ∃ q : HypercubePacking.UnitCube 3, q.closedTile ⊆ HypercubePacking.container 3 3 ∧
      ∀ p ∈ S, p ∉ q.closedTile := two_face_escape layout

example (layout : LayoutReduction) : 20 ≤ closedNumber 3 3 := lower layout

example (centres : CenterReduction) (cover : ∀ r, RegionCovered r) : closedNumber 3 3 ≤ 20 :=
  upper centres cover

example (layout : LayoutReduction) (centres : CenterReduction) (cover : ∀ r, RegionCovered r) :
    closedNumber 3 3 = 20 := closedNumber_eq_twenty layout centres cover

variable (slabs : SlabChecks) (labels : LabelChecks) (centres : CenterChecks)
  (widths : WidthChecks) (trees : ∀ r, RotationChecks r)

example : LayoutReduction := layoutReduction slabs labels
example : CenterReduction := centres.reduction widths
example (r) : RegionCovered r := (trees r).covered
example : closedNumber 3 3 = 20 := closedNumber_of_checks slabs labels centres widths trees
example : IsLeast {n : ℕ | ∃ S : Finset (HypercubePacking.Point 3),
    AxialCover S ∧ S.card = n} 20 := axial_minimum slabs labels centres widths trees

end SideThree.Twenty

example : closedNumber 3 3 ≤ 21 ∧ interiorNumber 3 3 = 27 := by
  refine ⟨closedNumber_three_le_twenty_one, ?_⟩
  simpa using interiorNumber_eq_grid (d := 3) (m := 3) (.inr rfl) (by decide) (by decide)

example (d : ℕ) : Tendsto (fun L : ℝ => (closedNumber d L : ℝ) / L ^ d) atTop (𝓝 (density d)) :=
  tendsto_closed_density d

example (d : ℕ) : Tendsto (fun L : ℝ => (interiorNumber d L : ℝ) / L ^ d)
    atTop (𝓝 (density d)) :=
  tendsto_interior_density d

example (d : ℕ) : density d = ⨅ P : PeriodicCover d, P.cost :=
  density_eq_inf_periodic d

namespace Planar

open Real

example (q : HypercubePacking.UnitCube 2) : ∃ m n : ℤ, triangularPoint m n ∈ q.closedTile :=
  triangular_hit q

example : density 1 < density 2 ∧ 1.000019 ≤ density 2 ∧ density 2 ≤ 2 / √3 :=
  ⟨density_one_lt_two, density_lower, density_upper⟩

example {L : ℝ} (hl : 1 ≤ L) :
    2 / √3 * (max (L - √2) 0) ^ 2 ≤ closedNumber 2 L ∧
    closedNumber 2 L ≤ interiorNumber 2 L ∧ interiorNumber 2 L ≤ ⌊(2 / √3) * L ^ 2⌋₊ :=
  finite_bounds hl

example {d : ℕ} {L : ℝ} (hd : 2 ≤ d) (hl : 1 < L) :
    ((⌈L⌉₊ - 1 : ℕ) : ℝ) ^ (d - 2) * (2 / √3) * (max (L - √2) 0) ^ 2 ≤
      (closedNumber d L : ℝ) :=
  product_lower_numeric hd hl

example (T : Face) : 1 - √3 / 4 ≤ T.score ∧
    (T.score = 1 - √3 / 4 ↔ T.a = 1 ∧ T.b = 1 ∧ T.c = 1) := T.sharp

example {P : PeriodicCover 2} {r : ℝ} (hr : 4 < r) (hp : P.GridCell r)
    {x : HypercubePacking.Point 2} (hx : x ∈ marked P) :
    ∃ y, 0 < distanceSq x y ∧ SharesEmptyCircle (marked P) x y :=
  incident_chord (wide_of_grid hr hp) hx

example {P : PeriodicCover 2} (hw : Wide P) {R : Frame} {o : HypercubePacking.Point 2}
    {t p : ℝ} (ht : 0 < t) (h : EmptyCircumdisk (localMarks P R o) t p) :
    ∃ z ∈ localMarks P R o, ∃ w ∈ localMarks P R o, 0 < z 1 ∧ w 1 < 0 ∧
      EmptyCircumdisk (localMarks P R o) t (chordHeight t z) ∧
      EmptyCircumdisk (localMarks P R o) t (-chordHeight t w) :=
  paired_neighbours hw ht h

example (P : PeriodicCover 2) (M : Mesh P) (he : M.InducedEuler) : 2 / √3 ≤ P.cost :=
  M.cost_lower he

example {P : PeriodicCover 2} {r : ℝ} (hr : 4 < r) (hp : P.GridCell r) :
    ∃ M : Mesh P, M.FiniteEuler :=
  periodic_triangulation hr hp

example : density 2 = 2 / √3 := density_eq

example :
    Tendsto (fun n : ℕ => (interiorNumber 2 n : ℝ) / (n : ℝ) ^ 2) atTop (𝓝 (2 / √3)) :=
  tendsto_interior

example {P : PeriodicCover 2} (eq : P.cost = 2 / √3) : IsTriangular (marked P) :=
  triangular_of_eq eq

example {P : PeriodicCover 2}
    (hit : ∀ q : HypercubePacking.UnitCube 2, ∃ p ∈ marked P, p ∈ q.openTile) :
    2 / √3 < P.cost :=
  strict_cost_of_interior hit

namespace Disk
open HypercubePacking

example {X : Set Plane} (loc : LocallyFinite X) (hit : Pierces X)
    {c : ℝ} (hc : c < 2 / √3) : ∀ᶠ R in atTop, c < ratio X R :=
  eventually_lower loc hit hc

example : LocallyFinite (lattice 1) ∧ Pierces (lattice 1) ∧
    Tendsto (ratio (lattice 1)) atTop (𝓝 (2 / √3)) :=
  closed_lattice

example : LocallyFinite (union scale) ∧
    (∀ q : UnitCube 2, ∃ x ∈ union scale, x ∈ q.openTile) ∧
    Tendsto (ratio (union scale)) atTop (𝓝 (2 / √3)) :=
  interior_annuli

end Disk

end Planar

end Piercing

namespace Covering

example {L : ℝ} (hL : 0 ≤ L) (Θ : Set Real.Angle) :
    capacity L Θ = budget L Θ := duality hL Θ

example {L : ℝ} (hL : 0 ≤ L) (Θ : Set Real.Angle) :
    IsLeast (costs L Θ) (budget L Θ) := minimum_cover hL Θ

example {L ε : ℝ} (hL : 0 ≤ L) (Θ : Set Real.Angle) (he : 0 < ε) :
    ∃ a ∈ weights L Θ, budget L Θ - ε < a := exists_near_capacity hL Θ he

example {ι : Type} [Fintype ι] {x L : ℝ} (hx : 0 < x) (lt : x < L)
    {Θ : Set Real.Angle} (P : Packing ι x x)
    (allowed : ∀ i, orientation (P.tile i).angle ∈ Θ) :
    (Fintype.card ι : ℝ) ≤ budget L Θ := card_le_budget hx lt P allowed

example {k : ℕ} (hk : 0 < k) :
    saving k Set.univ ≤ packingDeficiency k := saving_le_deficiency hk

example {k m : ℕ} (hk : 0 < k) (hm : 0 < m) {Θ : Set Real.Angle}
    (h : ∀ θ ∈ Θ, ∃ z : ℤ, m * cosine θ = z) :
    (k : ℝ) / m ≤ saving k Θ := common_denominator hk hm h

example {k m : ℕ} (hk : 0 < k) (hm : 0 < m) {q : UnitSquare}
    (fit : q.closedTile ⊆ board k) (hs : 0 < sine (orientation q.angle)) (z : ℤ) :
    let θ := orientation q.angle
    |(grid k m).real q.closedTile / m - 1| ≤
      min (|m * cosine θ - z| / ((m : ℝ) ^ 2 * cosine θ * sine θ)) (sine θ / m) :=
  grid_discrepancy hk hm fit hs z

example {d m : ℕ} (hd : 0 < d) (hm : 0 < m) {Θ : Set Real.Angle}
    (h : ∀ θ ∈ Θ, (∃ z : ℤ, 8 * (d : ℝ) * |m * cosine θ - z| ≤ sine θ) ∨
      4 * (d : ℝ) * m * sine θ ≤ 1) :
    (d : ℝ) / (1 - 1 / (4 * (d : ℝ) * m ^ 2)) ≤ saving (↑(2 * d * m : ℕ)) Θ :=
  line_saving hd hm h

example (Θ : Finset Real.Angle) {d : ℕ} (hd : 0 < d) :
    ∃ k : ℕ, 2 * d ≤ k ∧ k ≤ 2 * d * (33 * d ^ 2) ^ (2 ^ Θ.card - 1) ∧
      (d : ℝ) < saving k (insert 0 (Θ : Set Real.Angle)) :=
  finite_list Θ hd

example (Θ : Finset Real.Angle) {d N : ℕ} (hd : 0 < d) (hN : 1 < N)
    (works : ∀ k : ℕ, 1 ≤ k → k ≤ N → saving k (withUpright Θ) ≤ d) :
    Real.log (Real.log N) <
      Θ.card * Real.log 2 + Real.log (Real.log (33 * (d : ℝ) ^ 2)) :=
  list_size_lower Θ hd hN works

example (Θ : Finset Real.Angle) :
    ∃ c : ℝ, 0 < c ∧ ∀ K : ℕ, ∃ k : ℕ, K ≤ k ∧
      c * (k : ℝ) ^ (1 / ((Θ.card : ℝ) + 1)) < saving k (withUpright Θ) :=
  fixed_list Θ

section
open MeasureTheory Set

variable {a b c d N : ℝ} {Θ : Set Real.Angle} {μ : Measure Point} [IsFiniteMeasure μ]

example {x X y Y r T : ℝ} (cov : TestsOn (box a b c d) Θ μ)
    (light : μ.real (box a b c d) ≤ (b - a) * (d - c))
    (hr : 0 < r) (wt : b - a ≤ T) (ht : d - c ≤ T) (tn : T ≤ N)
    (l : a + r ≤ x) (u : X + r ≤ b) (bot : c + r ≤ y) (top : Y + r ≤ d)
    (xx : x ≤ X) (yy : y ≤ Y) :
    μ.real (Icc x X ×ˢ Icc y Y) - (X - x) * (Y - y) ≤ 4 * (T / r) * worst N Θ :=
  interior_excess cov light hr wt ht tn l u bot top xx yy

example {n m i j : ℕ} (cov : TestsOn (box a b c d) Θ μ) (up : 0 ∈ Θ)
    (h : Cut.Split a b n m) (v : Cut.Split c d i j) :
    ((n : ℝ) + m) * (i + (j : ℝ)) ≤ μ.real (box a b c d) +
      μ.real (Icc (b - m) (a + n) ×ˢ Ioo c d) +
      μ.real (Ioo a b ×ˢ Icc (d - j) (c + i)) +
      μ.real (Icc (b - m) (a + n) ×ˢ Icc (d - j) (c + i)) :=
  Cut.four_corners cov up h v

example {F : ℝ → ℝ} {m E u : ℝ} (P : Phase F m E) (hu : 0 < u)
    (small : u ≤ 1 / 4) (X Y : ℝ) :
    F Y - F X ≤ 16 * m * u ^ 2 + 11 * E / u := P.oscillation hu small X Y

example (ν : Measure ℝ) [IsFiniteMeasure ν] {u v : ℝ} (le : u ≤ v) :
    ν.real (closedArc u v) ≤ (v - u) * ν.real univ + discrepancy ν :=
  closedArc_le ν le

example (ν : Measure ℝ) [IsFiniteMeasure ν] {s : ℝ} (hs : 0 < s) (le : s ≤ c)
    (hc : c < 1) (t : ℝ) :
    (∫ x, periodLoad c s t x ∂ν) = ν.real univ - (1 - c) / (c * s) *
      (windowMean (primitive ν) (1 - c) (t + s) - windowMean (primitive ν) (1 - c) t) :=
  period_identity ν hs le hc t

example {ν : Measure ℝ} [IsFiniteMeasure ν] {E : ℝ}
    (h : TiltedTests ν E) (he : 0 ≤ E) : Steps ν E :=
  h.steps he

example {p A D : ℝ} {ν : Measure ℝ} (h : Band A D p ν) (ha : 1 ≤ A) (hd : 1 ≤ D)
    (hp : 2 ≤ p) : discrepancy ν ≤ 621 * A ^ 2 * D / p :=
  h.bound ha hd hp

example {A : ℝ} (ha : 1 ≤ A) (h : BandEstimates Θ A) :
    worst N Θ ≤ 2 * A * (9936 * A ^ 2) ^ 9 + 1 :=
  worst_le_of_bands ha h N

example {A L : ℝ} (ha : 1 ≤ A) (h : BandEstimates Θ A) (hl : 0 < L) :
    saving L Θ ≤ 2 * A * (9936 * A ^ 2) ^ 9 + 1 :=
  bounded_of_bands ha h hl

example {A : ℝ} (ha : 1 ≤ A) (h : BandEstimates Θ A) (cov : TestsOn (box a b c d) Θ μ)
    (w : a < b) (t : c < d) :
    (b - a) * (d - c) - μ.real (box a b c d) ≤
      max (b - a) (d - c) / min (b - a) (d - c) * (2 * A * (9936 * A ^ 2) ^ 9 + 1) :=
  rectangle_of_bands ha h cov w t

open scoped Topology in
example {C : ℝ} (bound : ∀ k : ℕ, 0 < k → saving k univ ≤ C) :
    Tendsto (fun k : ℕ => saving k univ / (packingDeficiency k : ℝ)) atTop (𝓝 0) :=
  saving_ratio bound

open scoped Topology in
example {A : ℝ} (ha : 1 ≤ A) (h : BandEstimates univ A) :
    Tendsto (fun k : ℕ => saving k univ / (packingDeficiency k : ℝ)) atTop (𝓝 0) :=
  saving_ratio_of_bands ha h

example {A L ε : ℝ} (ha : 1 ≤ A) (h : BandEstimates Θ A) (hl : 0 < L) (he : 0 < ε) :
    ∃ w ∈ weights L Θ, L ^ 2 - (2 * A * (9936 * A ^ 2) ^ 9 + 1) - ε < w :=
  fractional_of_bands ha h hl he

example {s : ℝ} (q : UnitSquare) (hc : 0 < c) (hs : 0 < s)
    (hcos : Real.cos q.angle = c) (hsin : |Real.sin q.angle| = s)
    (center : q.center.1 = a + (c + s) / 2) (y : ℝ) :
    c * chord q y = Wall.level a s y - Wall.level (a + c) s y :=
  Wall.row q hc hs hcos hsin center y

example (m : ℕ) {H : ℝ} (depth : 22 * (2 : ℝ) ^ m ≤ H) :
    ∃ z M f, Wall.Profile ((1 / 2 ^ m) / 10) (1 / 2 ^ m) z M f ∧
      z ≤ H ∧ H - 1 / 2 ^ m ≤ M + (H - z) ∧ ∀ y, 0 ≤ f y ∧ f y ≤ 1 :=
  Wall.profile m depth

example {H : ℝ} (depth : 22 ≤ H) :
    ∃ m : ℕ, ∃ z M f, Wall.Profile ((1 / 2 ^ m) / 10) (1 / 2 ^ m) z M f ∧
      z ≤ H ∧ H - 44 / H < M + (H - z) ∧ ∀ y, 0 ≤ f y ∧ f y ≤ 1 :=
  Wall.at_depth depth

end

namespace Sparse
open MeasureTheory Set

example {n : ℕ} {L : ℝ} (lower : (n : ℝ) < L) (upper : L ≤ (n : ℝ) + 1) :
    budget L {0} = (n : ℝ) ^ 2 := upright_budget lower upper

example {N : ℕ} {sides : Set ℝ} {C : ℝ} (hN : 1 ≤ N) (last : (N : ℝ) ∈ sides)
    (upper : sides ⊆ Ioc 0 (N : ℝ)) :
    0 ∈ counts C sides ↔ 2 * (N : ℝ) - 1 ≤ C := zero_iff hN last upper

example : Monotone angles := angles_mono

example {N : ℕ} {θ : Real.Angle} (h : θ ∈ angles N) :
    ∃ t : ℝ, |t| ≤ Real.pi / 6 ∧ orientation t = θ := angle_bound h

example {N : ℕ} (h : 2 ≤ N) :
    ((angles N).card : ℝ) ≤ 38 * (1 + Real.log (Real.log N / Real.log 2) /
      Real.log (17 / 16)) := angles_card h

example {ν : Measure ℝ} [IsFiniteMeasure ν] {u E : ℝ} {D : ℕ}
    (he : 0 ≤ E) (hu : 0 < u) (sm : u ≤ 1 / 16)
    (hd : 1 ≤ (D : ℝ)) (fine : 1 / u ≤ (D : ℝ) ^ 16)
    (tests : ∀ s ∈ magnitudes u D, TiltedTest ν E s) :
    discrepancy ν ≤ 514 * ν.real univ * u ^ 2 + 64 * D * (E / u) :=
  oscillation he hu sm hd fine tests

example {N : ℕ} {ν : Measure ℝ} {A D p : ℝ} (h : Band (sines N) A D p ν)
    (ha : 1 ≤ A) (hd : 1 ≤ D) (hp : 2 ≤ p) (top : p ^ 94 ≤ N) :
    discrepancy ν ≤ 395010 * A ^ 2 * D / p ^ 2 := h.bound ha hd hp top

variable {A C : ℝ} (ha : 1 ≤ A) (est : Estimates A)

include ha est

example {N : ℕ} {L : ℝ} (pos : 0 < L) (le : L ≤ N) :
    saving L (withUpright (angles N)) ≤ ceiling A := simultaneous ha est pos le

example {N : ℕ} {L ε : ℝ} (pos : 0 < L) (le : L ≤ N) (he : 0 < ε) :
    ∃ w ∈ weights L (withUpright (angles N)), L ^ 2 - ceiling A - ε < w :=
  fractional ha est pos le he

example {N : ℕ} {a b c d : ℝ} {μ : Measure Point} [IsFiniteMeasure μ]
    (side : ComparableSides N (b - a) (d - c))
    (cov : TestsOn (box a b c d) (withUpright (angles N)) μ) :
    (b - a) * (d - c) - μ.real (box a b c d) ≤ ceiling A :=
  rectangle ha est side cov

example (hc : ceiling A ≤ C) :
    ∃ m : ℕ → ℕ, (∀ N, IsLeast (counts C (integerSides N)) (m N)) ∧
      (fun N => (m N : ℝ)) =Θ[atTop] (fun N : ℕ => Real.log (Real.log N)) :=
  integer_order ha est hc

example (hc : ceiling A ≤ C) :
    ∃ m : ℕ → ℕ, (∀ N : ℕ, IsLeast (counts C (Ioc 0 (N : ℝ))) (m N)) ∧
      (fun N => (m N : ℝ)) =Θ[atTop] (fun N : ℕ => Real.log (Real.log N)) :=
  real_order ha est hc

example (lines : LineEstimates A) {d : ℝ} (hd : 0 < d) :
    ∃ R c : ℝ, 0 < R ∧ 0 < c ∧ ∀ N k : ℕ, k ≤ N → 8 * R ≤ k →
      ∀ μ : Measure Point, IsFiniteMeasure μ → Covers k (withUpright (angles N)) μ →
      d ≤ (k : ℝ) ^ 2 - μ.real (board k) → c * k ≤ μ.real (boundary k R) :=
  persistent ha est lines hd

end Sparse

namespace Restricted
open MeasureTheory Set

example {A r h s u v : ℝ} {σ : Measure ℝ} (piece : Piece A r h s σ)
    (ha : 1 ≤ A) (le : u ≤ v) :
    σ.real (closedArc u v) - (v - u) * σ.real univ ≤ 32 * A * cost (v - u) r h s :=
  piece.bound ha le

example (C : ℝ) (hc : 0 ≤ C) :
    ∃ (q α : ℝ) (k : ℕ), 16 ≤ q ∧ 0 < α ∧ α ≤ 1 / 2 ∧
      1 ≤ (k : ℝ) - α ∧ (k : ℝ) - α < q ^ 2 ∧
      C * (q + α * (k - α)) < saving (k - α : ℝ) (angles (1 / q)) :=
  short_board C hc

example {q α : ℝ} (hq : 16 ≤ q) (ha : 0 ≤ α) (small : α ≤ 1 / 2) :
    ∃ k : ℕ, 1 ≤ k ∧ (q + α * q ^ 2) / 64 ≤ saving (k - α : ℝ) (angles (1 / q)) :=
  sharp_offset hq ha small

example {A B q L : ℝ} (hb : 1 ≤ B) (est : Estimates B)
    (ha : 1 ≤ A) (arcs : ArcEstimates (uniform B) A) (hq : 2 ≤ q) (hl : 0 < L) :
    saving L (angles (1 / q)) ≤ near A *
      (q + min ((⌈L⌉₊ - L) * q ^ 2) ((L - ⌊L⌋₊) * L)) :=
  saving_le hb est ha arcs hq hl

end Restricted

namespace Directional
open MeasureTheory Set

variable {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsFiniteMeasure μ]
    {f : Ω → Point → ℝ} {Z : Set Ω} {ε δ L : ℝ}

example (sys : System μ f L) (hl : 0 ≤ L) (he : 0 ≤ ε) (hd : 0 ≤ δ)
    (mz : MeasurableSet Z) (good : ∀ ω ∉ Z, ∃ p, Agrees (f ω) p ε δ) :
    budget (L / (1 + 2 * δ)) (Restricted.angles ε) ≤
      μ.real univ + penalty ε * μ.real Z :=
  reduction sys hl he hd mz good

example {k : ℕ} (hk : 0 < k) (sys : System μ f k) (hd : 0 ≤ δ)
    {q A B M : ℝ} (hq : 2 ≤ q) (long : q ^ 2 ≤ k)
    (hb : 1 ≤ B) (est : Restricted.Estimates B)
    (ha : 1 ≤ A) (arcs : Restricted.ArcEstimates (Restricted.uniform B) A)
    (mz : MeasurableSet Z) (good : ∀ ω ∉ Z, ∃ p, Agrees (f ω) p (1 / q) δ)
    (rate : δ * (k : ℝ) ^ 2 ≤ M * q) :
    (k : ℝ) ^ 2 - μ.real univ ≤ 8 * μ.real Z +
      (Restricted.near A + (4 + 2 * Restricted.near A) * M) * q :=
  power_bound hk sys hd hq long hb est ha arcs mz good rate

end Directional

end Covering
end SquarePacking
