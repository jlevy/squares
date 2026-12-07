module

public import SquarePacking.Fourier.UpperBound

/-! # The Fourier detector upper bound for integer rectangles -/

@[expose] public section
noncomputable section

namespace SquarePacking

/-- The upper estimate of §6 for every integer-rectangle packing and the
same pair of physical packing flows used in the detector lower bound. -/
theorem exists_fourierDetectorUpper (K : ℝ) (hK : 0 < K) :
    ∃ U > (0 : ℝ), ∃ δ > (0 : ℝ), ∀ {a b n : ℕ} (P : Packing (Fin n) a b),
      1 ≤ P.waste → P.FourierDetectorUpper K U δ := by
  obtain ⟨U, hU, δ, hδ, upper⟩ := exists_fourierDetectorUpper_of_completion K hK
  refine ⟨U, hU, δ, hδ, ?_⟩
  intro a b n P hE
  have h : 1 ≤ (a : ℝ) * b - n := by simpa [Packing.waste] using hE
  have ha : a ≠ 0 := by rintro rfl; simp at h; linarith [Nat.cast_nonneg (α := ℝ) n]
  have hb : b ≠ 0 := by rintro rfl; simp at h; linarith [Nat.cast_nonneg (α := ℝ) n]
  exact upper P P.integerCompletion (by exact_mod_cast Nat.one_le_iff_ne_zero.mpr ha)
    (by exact_mod_cast Nat.one_le_iff_ne_zero.mpr hb) hE

end SquarePacking
