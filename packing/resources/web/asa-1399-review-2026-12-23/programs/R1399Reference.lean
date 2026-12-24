/-
Reference statement of the stage 4 review of issue 1399.

Written by the review lane from this repository's wording of a packing (closed unit
squares, independent rotations, pairwise disjoint interiors, boundary contact permitted,
inside the closed square `[0, L]^2`) and from the issue text, before the source was
cloned and before any Lean file of the source was read. The definitions `place`, `tile`,
`core`, `board`, `Fits` and `FitsCore` are those of the reference of the review of issue
1357, which this repository's own lane wrote blind. It imports Mathlib and nothing else.
It states the claim; it proves nothing.
-/
import Mathlib

namespace R1399

/-- The point of the plane with frame coordinates `(u, v)` in the unit square of centre
`c` turned by the angle `θ`. -/
noncomputable def place (c : ℝ × ℝ) (θ u v : ℝ) : ℝ × ℝ :=
  (c.1 + u * Real.cos θ - v * Real.sin θ, c.2 + u * Real.sin θ + v * Real.cos θ)

/-- The closed unit square of centre `c` turned by `θ`. -/
def tile (c : ℝ × ℝ) (θ : ℝ) : Set (ℝ × ℝ) :=
  {p | ∃ u v : ℝ, |u| ≤ 1 / 2 ∧ |v| ≤ 1 / 2 ∧ p = place c θ u v}

/-- The same square without its boundary, written out. -/
def core (c : ℝ × ℝ) (θ : ℝ) : Set (ℝ × ℝ) :=
  {p | ∃ u v : ℝ, |u| < 1 / 2 ∧ |v| < 1 / 2 ∧ p = place c θ u v}

/-- The closed board `[0, L]^2`. -/
def board (L : ℝ) : Set (ℝ × ℝ) := {p | 0 ≤ p.1 ∧ p.1 ≤ L ∧ 0 ≤ p.2 ∧ p.2 ≤ L}

/-- `n` closed unit squares, each with its own centre and angle, lie in the closed square
`[0, L]^2` and have pairwise disjoint topological interiors. -/
def Fits (n : ℕ) (L : ℝ) : Prop :=
  ∃ (c : Fin n → ℝ × ℝ) (θ : Fin n → ℝ),
    (∀ i, tile (c i) (θ i) ⊆ board L) ∧
    (∀ i j, i ≠ j → Disjoint (interior (tile (c i) (θ i))) (interior (tile (c j) (θ j))))

/-- The same with the open squares written out, so that no fact of topology is used. -/
def FitsCore (n : ℕ) (L : ℝ) : Prop :=
  ∃ (c : Fin n → ℝ × ℝ) (θ : Fin n → ℝ),
    (∀ i, tile (c i) (θ i) ⊆ board L) ∧
    (∀ i j, i ≠ j → Disjoint (core (c i) (θ i)) (core (c j) (θ j)))

/-- `s(n) = L`: the side `L` admits a packing of `n` squares and no smaller side does. -/
def IsSide (n : ℕ) (L : ℝ) : Prop := IsLeast {L : ℝ | Fits n L} L

/-- The same over the written-out open squares. -/
def IsSideCore (n : ℕ) (L : ℝ) : Prop := IsLeast {L : ℝ | FitsCore n L} L

/-- The claim of issue 1399 in this lane's words, with no subtraction of natural numbers:
whenever `k ≥ 24` and `n + 8 = k^2`, the least side for `n` squares is `k`. -/
def Claim : Prop := ∀ k n : ℕ, 24 ≤ k → n + 8 = k ^ 2 → IsSide n (k : ℝ)

/-- The range form: every count from `k^2 - 8` to `k^2`. -/
def ClaimRange : Prop :=
  ∀ k n : ℕ, 24 ≤ k → k ^ 2 ≤ n + 8 → n ≤ k ^ 2 → IsSide n (k : ℝ)

/-- Both over the written-out open squares. -/
def ClaimCore : Prop := ∀ k n : ℕ, 24 ≤ k → n + 8 = k ^ 2 → IsSideCore n (k : ℝ)

def ClaimRangeCore : Prop :=
  ∀ k n : ℕ, 24 ≤ k → k ^ 2 ≤ n + 8 → n ≤ k ^ 2 → IsSideCore n (k : ℝ)

/-- The first three cases, as the issue names them. -/
def First : Prop := IsSide 568 24 ∧ IsSide 617 25 ∧ IsSide 668 26

end R1399
