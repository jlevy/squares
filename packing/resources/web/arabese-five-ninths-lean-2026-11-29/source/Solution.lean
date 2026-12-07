module

public import Semantics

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


/-- The physical area infimum agrees with the audited counting formulation. -/
private theorem leastWaste_eq (L : ℝ) (hL : 0 ≤ L) :
    leastWaste L = PackingAudit.minimumWaste L := by
  unfold leastWaste PackingAudit.minimumWaste
  apply congrArg sInf
  ext a
  constructor
  · rintro ⟨n, c, θ, hcont, hsep, rfl⟩
    let P : PackingAudit.Packing L n := {
      tile := fun i => IndependentAudit.pose (c i) (θ i)
      contained := fun i => (IndependentAudit.as_closed ..) ▸ hcont i
      separate := fun i j hij => by
        rw [← IndependentAudit.actual_interior, ← IndependentAudit.actual_interior,
          IndependentAudit.as_closed, IndependentAudit.as_closed]
        exact hsep hij }
    refine ⟨n, ⟨P⟩, ?_⟩
    have h := IndependentAudit.closed_waste P hL
    change volume.real (PackingAudit.container L \ ⋃ i, (IndependentAudit.pose (c i) (θ i)).closed) = _ at h
    simp only [IndependentAudit.as_closed] at h
    exact h
  · rintro ⟨n, ⟨P⟩, rfl⟩
    let c := fun i => (P.tile i).center
    let θ := fun i => (P.tile i).direction.arg
    have hc (i : Fin n) : (P.tile i).closed = tile (c i) (θ i) :=
      (congrArg PackingAudit.Tile.closed (IndependentAudit.every_direction (P.tile i))).trans
        (IndependentAudit.as_closed ..)
    refine ⟨n, c, θ, fun i => (hc i) ▸ P.contained i, ?_, ?_⟩
    · intro i j hij
      rw [← hc, ← hc, IndependentAudit.actual_interior, IndependentAudit.actual_interior]
      exact P.separate i j hij
    · have h := IndependentAudit.closed_waste P hL
      simp_rw [hc] at h
      exact h.symm

/-- Every admissible packing obeys the five-ninths lower bound. -/
theorem unrestricted_five_ninths :
    ∀ δ : ℝ, 0 < δ → δ ≤ 1/2 → ∃ k > (0 : ℝ), ∃ T > (0 : ℝ),
      ∀ L : ℝ, T ≤ L → δ ≤ L - ⌊L⌋ → L - ⌊L⌋ ≤ 1 - δ →
      ∀ (ι : Type*) (c : ι → ℂ) (θ : ι → ℝ),
        (∀ i, tile (c i) (θ i) ⊆ box L) →
        (Pairwise fun i j => Disjoint (interior (tile (c i) (θ i)))
                                      (interior (tile (c j) (θ j)))) →
        k * L^(5/9 : ℝ) ≤ uncovered L c θ := by
  exact IndependentAudit.arbitrary_family_area

/-- The same bound for the optimal packing. -/
theorem least_waste_lower_bound :
    ∀ δ : ℝ, 0 < δ → δ ≤ 1/2 → ∃ k > (0 : ℝ), ∃ T > (0 : ℝ),
      ∀ L : ℝ, T ≤ L → δ ≤ L - ⌊L⌋ → L - ⌊L⌋ ≤ 1 - δ →
        k * L^(5/9 : ℝ) ≤ leastWaste L := by
  intro δ hd hh
  obtain ⟨c, hc, T, hT, H⟩ := PackingPhaseIII.minimum_waste_lower_bound δ hd hh
  refine ⟨c, hc, T, hT, ?_⟩
  intro L hL lo hi
  rw [leastWaste_eq L (hT.le.trans hL)]
  exact H L hL lo hi

/-- Optimal waste divided by the square root diverges along half-integer sides. -/
theorem half_integer_divergence (C : ℝ) : ∃ k₀ : ℕ, ∀ k : ℕ, k₀ ≤ k →
    let L : ℝ := (k : ℝ) + 1/2
    C * Real.sqrt L < leastWaste L := by
  obtain ⟨k₀, H⟩ := PackingPhaseIII.half_integer_square_root C
  refine ⟨k₀, ?_⟩
  intro k hk L
  rw [leastWaste_eq L (by dsimp [L]; positivity)]
  exact H k hk

end SquarePacking
