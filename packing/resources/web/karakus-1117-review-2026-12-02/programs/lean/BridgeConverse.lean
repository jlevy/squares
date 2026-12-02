/-
r1117 bridge, converse, written after the findings were frozen: the review's definition
of a packing (`R1117.Packs`, copied verbatim from Bridge.lean with its two lemmas) is
equivalent to the source's. Bridge.lean shows that every packing of the review's
definition is one of the source's; this file adds the other direction, so the bridge
loses nothing and is not vacuous, and it exhibits one packing of the review's definition.
-/
import SquarePacking

namespace R1117

open Set

/-- The closed unit square with centre `c` turned through the angle `θ`: the points
`c + u (cos θ, sin θ) + v (-sin θ, cos θ)` with `|u|, |v| ≤ 1/2`. -/
def square (c : ℝ × ℝ) (θ : ℝ) : Set (ℝ × ℝ) :=
  {p | ∃ u v : ℝ, |u| ≤ 1 / 2 ∧ |v| ≤ 1 / 2 ∧
    p = (c.1 + u * Real.cos θ - v * Real.sin θ, c.2 + u * Real.sin θ + v * Real.cos θ)}

/-- `n` unit squares, at any centres and angles, inside `[0, x]²`, with pairwise
disjoint interiors (the topological interior of the closed square). -/
def Packs (n : ℕ) (x : ℝ) : Prop :=
  ∃ (c : Fin n → ℝ × ℝ) (θ : Fin n → ℝ),
    (∀ i, square (c i) (θ i) ⊆ Icc (0 : ℝ) x ×ˢ Icc (0 : ℝ) x) ∧
    ∀ i j, i ≠ j → Disjoint (interior (square (c i) (θ i))) (interior (square (c j) (θ j)))

theorem square_eq (c : ℝ × ℝ) (θ : ℝ) :
    square c θ = (SquarePacking.UnitSquare.mk c θ).closedTile := by
  ext p
  constructor
  · rintro ⟨u, v, hu, hv, rfl⟩
    have h := SquarePacking.UnitSquare.coord_verticalLine ⟨c, θ⟩ u v
    change (SquarePacking.UnitSquare.mk c θ).coord
      ((SquarePacking.UnitSquare.mk c θ).verticalLine u v) ∈
        Icc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Icc (-(1 / 2 : ℝ)) (1 / 2)
    rw [h]
    exact ⟨⟨by linarith [(abs_le.mp hu).1], (abs_le.mp hu).2⟩,
      ⟨by linarith [(abs_le.mp hv).1], (abs_le.mp hv).2⟩⟩
  · intro hp
    have hp' : (SquarePacking.UnitSquare.mk c θ).coord p ∈
        Icc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Icc (-(1 / 2 : ℝ)) (1 / 2) := hp
    obtain ⟨⟨h1, h2⟩, ⟨h3, h4⟩⟩ := hp'
    refine ⟨((SquarePacking.UnitSquare.mk c θ).coord p).1,
      ((SquarePacking.UnitSquare.mk c θ).coord p).2,
      abs_le.mpr ⟨by linarith, h2⟩, abs_le.mpr ⟨by linarith, h4⟩, ?_⟩
    exact ((SquarePacking.UnitSquare.mk c θ).verticalLine_coord p).symm

/-- Every packing of the review's definition is a packing of the source's. -/
theorem packs_to_packing {n : ℕ} {x : ℝ} (h : Packs n x) :
    Nonempty (SquarePacking.Packing (Fin n) x x) := by
  obtain ⟨c, θ, hin, hdis⟩ := h
  refine ⟨⟨fun i => ⟨c i, θ i⟩, fun i => ?_, fun i j hij => ?_⟩⟩
  · have h1 := hin i
    rw [square_eq] at h1
    exact h1
  · have h2 := hdis i j hij
    rw [square_eq, square_eq, SquarePacking.UnitSquare.interior_closedTile,
      SquarePacking.UnitSquare.interior_closedTile] at h2
    exact h2

/-- Every packing of the source's definition is a packing of the review's. -/
theorem packs_iff {n : ℕ} {x : ℝ} :
    Packs n x ↔ Nonempty (SquarePacking.Packing (Fin n) x x) := by
  refine ⟨packs_to_packing, ?_⟩
  rintro ⟨P⟩
  refine ⟨fun i => (P.tile i).center, fun i => (P.tile i).angle, fun i => ?_,
    fun i j hij => ?_⟩
  · rw [square_eq]
    exact P.contained i
  · rw [square_eq, square_eq, SquarePacking.UnitSquare.interior_closedTile,
      SquarePacking.UnitSquare.interior_closedTile]
    exact P.disjoint hij

/-- The `k × k` grid is a packing of the review's definition in side `k`. -/
theorem packs_grid (k : ℕ) : Packs (k * k) (k : ℝ) := by
  rw [packs_iff, SquarePacking.nonempty_packing_iff (Nat.cast_nonneg k) (Nat.cast_nonneg k)]
  simp

end R1117

#print axioms R1117.packs_iff
#print axioms R1117.packs_grid
