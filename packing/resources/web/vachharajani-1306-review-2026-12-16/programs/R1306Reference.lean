/-
Reference statement of the stage 4 review of issue 1306.

Written by the review lane from this repository's `conventions.md` and the issue text,
before any file of the source was opened. It imports Mathlib and nothing else. It states
the claim; it proves nothing.
-/
import Mathlib

namespace R1306

/-- The point of the plane with frame coordinates `(u, v)` in the unit square of centre
`c` turned by the angle `θ`. -/
noncomputable def place (c : ℝ × ℝ) (θ u v : ℝ) : ℝ × ℝ :=
  (c.1 + u * Real.cos θ - v * Real.sin θ, c.2 + u * Real.sin θ + v * Real.cos θ)

/-- The closed unit square of centre `c` turned by `θ`. -/
def tile (c : ℝ × ℝ) (θ : ℝ) : Set (ℝ × ℝ) :=
  {p | ∃ u v : ℝ, |u| ≤ 1 / 2 ∧ |v| ≤ 1 / 2 ∧ p = place c θ u v}

/-- Its open interior. -/
def core (c : ℝ × ℝ) (θ : ℝ) : Set (ℝ × ℝ) :=
  {p | ∃ u v : ℝ, |u| < 1 / 2 ∧ |v| < 1 / 2 ∧ p = place c θ u v}

/-- `n` closed unit squares, each with its own centre and angle, lie in the closed square
`[0, L]^2` and have pairwise disjoint interiors. -/
def Fits (n : ℕ) (L : ℝ) : Prop :=
  ∃ (c : Fin n → ℝ × ℝ) (θ : Fin n → ℝ),
    (∀ i, ∀ p ∈ tile (c i) (θ i), 0 ≤ p.1 ∧ p.1 ≤ L ∧ 0 ≤ p.2 ∧ p.2 ≤ L) ∧
    (∀ i j, i ≠ j → ∀ p, p ∈ core (c i) (θ i) → p ∉ core (c j) (θ j))

/-- `L` is the least side at which `n` unit squares fit. -/
def RefOptimal (n : ℕ) (L : ℝ) : Prop :=
  Fits n L ∧ ∀ M : ℝ, Fits n M → L ≤ M

/-- The claim of issue 1306 in this lane's words. -/
def Claim : Prop :=
  ∀ k : ℕ, 11 ≤ k → RefOptimal (k ^ 2 - 6) (k : ℝ)

end R1306
