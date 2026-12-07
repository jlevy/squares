module

public import Audit

@[expose] public section

open PackingAudit
namespace PackingPhaseIII

/-- The requested per-placement statement, starting with the geometric Packing
structure: each tile is a translated rotated unit square, is contained in the
closed container, and has interior disjoint from every other tile. -/
def GeometricLowerBound : Prop :=
  ∀ δ : ℝ, 0 < δ → δ ≤ 1/2 → ∃ c > (0:ℝ), ∃ L₀ > (0:ℝ),
    ∀ L : ℝ, L₀ ≤ L → δ ≤ Int.fract L → Int.fract L ≤ 1-δ →
      ∀ n : ℕ, Packing L n → c * L^(5/9:ℝ) ≤ L^2 - n

theorem same_target : GeometricLowerBound ↔ PrincipalClaim := by
  constructor
  · intro h δ hδ hδ'
    obtain ⟨c,hc,L₀,h₀,H⟩ := h δ hδ hδ'
    refine ⟨c,hc,L₀,h₀, fun L hL h₁ h₂ => ?_⟩
    exact (minimum_iff L _ (h₀.le.trans hL)).mpr (H L hL h₁ h₂)
  · intro h δ hδ hδ'
    obtain ⟨c,hc,L₀,h₀,H⟩ := h δ hδ hδ'
    exact ⟨c,hc,L₀,h₀, fun L hL h₁ h₂ => (minimum_iff L _ (h₀.le.trans hL)).mp (H L hL h₁ h₂)⟩

end PackingPhaseIII
