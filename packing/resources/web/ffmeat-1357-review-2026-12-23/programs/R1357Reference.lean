/-
Reference statement of the stage 4 review of issue 1357.

Written by the review lane from this repository's wording of a packing (closed unit
squares, independent rotations, pairwise disjoint interiors, boundary contact permitted)
and from the issue text, before the source was cloned. It imports Mathlib and nothing
else. It states the claim; it proves nothing.
-/
import Mathlib

namespace R1357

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

/-- The sextic of the issue. -/
def Sextic (t : ℝ) : Prop :=
  t ^ 6 + 8 * t ^ 5 - 13 * t ^ 4 - 4 * t ^ 3 + 3 * t ^ 2 - 4 * t + 1 = 0

/-- The closed form of the issue. -/
noncomputable def side (t : ℝ) : ℝ := (7 + 6 * t - t ^ 2) / (1 + 2 * t - t ^ 2)

/-- The claim of issue 1357 in this lane's words: at the root of the sextic between 0.27
and 0.28, twenty-eight unit squares fit at side `L` exactly when `L` is at least the
closed form. That the interval holds one root is decided outside Lean by this lane's
`r1357_algebra.py`; the statement quantifies over every root in it and so needs no such
fact. -/
def Claim : Prop :=
  ∀ t : ℝ, 27 / 100 < t → t < 28 / 100 → Sextic t → ∀ L : ℝ, Fits 28 L ↔ side t ≤ L

/-- The same claim over the written-out open squares. -/
def ClaimCore : Prop :=
  ∀ t : ℝ, 27 / 100 < t → t < 28 / 100 → Sextic t → ∀ L : ℝ, FitsCore 28 L ↔ side t ≤ L

/-- The eight symmetries of the board of side `L`, as maps of the plane. -/
def boardSymmetries (L : ℝ) : List (ℝ × ℝ → ℝ × ℝ) :=
  [fun p => (p.1, p.2), fun p => (L - p.1, p.2), fun p => (p.1, L - p.2),
   fun p => (L - p.1, L - p.2), fun p => (p.2, p.1), fun p => (L - p.2, p.1),
   fun p => (p.2, L - p.1), fun p => (L - p.2, L - p.1)]

/-- Uniqueness up to board symmetry and relabeling, in this lane's words: any two
packings of 28 squares at the minimal side have the same set of tiles after one of the
eight symmetries of the board. -/
def UniqueClaim : Prop :=
  ∀ t : ℝ, 27 / 100 < t → t < 28 / 100 → Sextic t →
    ∀ (c c' : Fin 28 → ℝ × ℝ) (θ θ' : Fin 28 → ℝ),
      ((∀ i, tile (c i) (θ i) ⊆ board (side t)) ∧
        ∀ i j, i ≠ j → Disjoint (interior (tile (c i) (θ i))) (interior (tile (c j) (θ j)))) →
      ((∀ i, tile (c' i) (θ' i) ⊆ board (side t)) ∧
        ∀ i j, i ≠ j → Disjoint (interior (tile (c' i) (θ' i))) (interior (tile (c' j) (θ' j)))) →
      ∃ g ∈ boardSymmetries (side t),
        Set.range (fun i => g '' tile (c i) (θ i)) = Set.range (fun i => tile (c' i) (θ' i))

end R1357
