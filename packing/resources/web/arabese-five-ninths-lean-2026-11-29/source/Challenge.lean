module

public import Mathlib.LinearAlgebra.Complex.FiniteDimensional
public import Mathlib.MeasureTheory.Measure.Lebesgue.Complex
public import Mathlib.Analysis.SpecialFunctions.Pow.Real
public import Mathlib.Analysis.SpecialFunctions.Complex.Log

@[expose] public section

/-! # Waste in a square packed with rotated unit squares

The exponent applies uniformly once the fractional part of the side is
separated from zero and one. Each tile has its own center and real angle.
Boundaries may touch. The main theorem allows an arbitrary indexing type.
-/

open Complex Set MeasureTheory

namespace SquarePacking

/-- The image of the closed Cartesian unit square under rotation and translation. -/
noncomputable def tile (c : ℂ) (θ : ℝ) : Set ℂ :=
  (fun t : ℝ × ℝ => c + cexp ((θ : ℂ) * I) * (t.1 + t.2 * I)) ''
    (Icc (-(1/2 : ℝ)) (1/2) ×ˢ Icc (-(1/2 : ℝ)) (1/2))

/-- The closed axis-parallel square of side L. -/
def box (L : ℝ) : Set ℂ := {z | 0 ≤ z.re ∧ z.re ≤ L ∧ 0 ≤ z.im ∧ z.im ≤ L}

/-- Actual uncovered planar Lebesgue area. -/
noncomputable def uncovered {ι : Type*} (L : ℝ) (c : ι → ℂ) (θ : ι → ℝ) : ℝ :=
  volume.real (box L \ ⋃ i, tile (c i) (θ i))

/-- Infimum over every attainable finite packing, including the empty one. -/
noncomputable def leastWaste (L : ℝ) : ℝ :=
  sInf {a : ℝ | ∃ (n : ℕ) (c : Fin n → ℂ) (θ : Fin n → ℝ),
    (∀ i, tile (c i) (θ i) ⊆ box L) ∧
    (Pairwise fun i j => Disjoint (interior (tile (c i) (θ i)))
                                  (interior (tile (c j) (θ j)))) ∧ a = uncovered L c θ}

/-- Every admissible packing obeys the five-ninths lower bound. -/
theorem unrestricted_five_ninths :
    ∀ δ : ℝ, 0 < δ → δ ≤ 1/2 → ∃ k > (0 : ℝ), ∃ T > (0 : ℝ),
      ∀ L : ℝ, T ≤ L → δ ≤ L - ⌊L⌋ → L - ⌊L⌋ ≤ 1 - δ →
      ∀ (ι : Type*) (c : ι → ℂ) (θ : ι → ℝ),
        (∀ i, tile (c i) (θ i) ⊆ box L) →
        (Pairwise fun i j => Disjoint (interior (tile (c i) (θ i)))
                                      (interior (tile (c j) (θ j)))) →
        k * L^(5/9 : ℝ) ≤ uncovered L c θ := by
  sorry

/-- The same bound for the optimal packing. -/
theorem least_waste_lower_bound :
    ∀ δ : ℝ, 0 < δ → δ ≤ 1/2 → ∃ k > (0 : ℝ), ∃ T > (0 : ℝ),
      ∀ L : ℝ, T ≤ L → δ ≤ L - ⌊L⌋ → L - ⌊L⌋ ≤ 1 - δ →
        k * L^(5/9 : ℝ) ≤ leastWaste L := by
  sorry

/-- Optimal waste divided by the square root diverges along half-integer sides. -/
theorem half_integer_divergence (C : ℝ) : ∃ k₀ : ℕ, ∀ k : ℕ, k₀ ≤ k →
    let L : ℝ := (k : ℝ) + 1/2
    C * Real.sqrt L < leastWaste L := by
  sorry

end SquarePacking
