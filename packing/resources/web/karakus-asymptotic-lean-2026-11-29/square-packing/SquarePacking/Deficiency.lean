module

public import SquarePacking.Deficiency.CompressionNecessity
public import SquarePacking.Fourier.IntegerRigidity

/-! # The deletion threshold for a square grid

`cStar k` is the largest number of tiles that can be removed from a `k × k`
grid while the remaining tiles still require a square of side `k`, even after
rearrangement and rotation.
-/

@[expose] public section
noncomputable section

open Filter
open scoped Topology

namespace SquarePacking.Deficiency

/-- For all sufficiently large `k`, the deletion threshold is at least an
absolute positive constant times the three-eighths power of `k`. -/
theorem cStar_three_eighths :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, c * (k : ℝ) ^ (3 / 8 : ℝ) ≤ (cStar k : ℝ) := by
  obtain ⟨C, K, δ, hC, hK, hδ, necessity⟩ := exists_smallAngleNecessity
  obtain ⟨A, hA, rigidity⟩ := exists_smallAngleRigidity
  obtain ⟨c, hc, rectangles⟩ := horizontalDeficiency_lower_of_energy hC hK hδ hA necessity rigidity
  exact cStar_lower_of_horizontalDeficiency (by norm_num) hc rectangles

/-- As the side length approaches a positive integer `k` from below, the
minimum wasted area tends to the first number of deletions that permits a smaller square. -/
theorem tendsto_minimumWaste_left_cStar {k : ℕ} (hk : 0 < k) :
    Tendsto minimumWaste (𝓝[<] (k : ℝ)) (𝓝 ((cStar k : ℝ) + 1)) := by
  simpa only [packingDeficiency_eq_cStar_add_one hk, Nat.cast_add, Nat.cast_one] using
    tendsto_minimumWaste_left hk

end SquarePacking.Deficiency
