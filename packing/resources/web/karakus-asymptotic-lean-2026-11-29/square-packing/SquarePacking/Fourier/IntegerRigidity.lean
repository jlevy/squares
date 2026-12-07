module

public import SquarePacking.Fourier.IntegerUpperBound

/-! # Sharp angular rigidity in integer rectangles -/

@[expose] public section
noncomputable section

namespace SquarePacking

/-- Proposition 3 for every finite packing in an integer rectangle with waste at least one. -/
theorem exists_smallAngleRigidity : ∃ A > (0 : ℝ), SmallAngleRigidity A := by
  obtain ⟨K, hK, rigid⟩ := smallAngleRigidity_of_fourier_upper
  obtain ⟨U, hU, δ, hδ, upper⟩ := exists_fourierDetectorUpper K hK
  exact rigid hU.le hδ upper

end SquarePacking
