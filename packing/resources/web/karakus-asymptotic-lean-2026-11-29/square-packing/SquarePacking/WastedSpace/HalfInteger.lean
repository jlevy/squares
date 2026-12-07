module

public import SquarePacking.WastedSpace.Seam
public import SquarePacking.Transport.SectionDefect
public import SquarePacking.Fourier.IntegerRigidity
public import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.GCongr
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # The half-integer reduction

The phase-defect estimate applies across the full width of the four-copy seam.
A fixed cutoff gives the square-root bound. The cutoff from the Fourier
small-angle rigidity theorem gives the three-fifths bound for every
half-integer side length.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

/-- The full-width, half-integer special case of the segment estimate in §8.1.
In particular the estimate applies at the specified height. -/
def HalfIntegerSeamEstimate (C C₁ cutoff : ℝ) : Prop :=
  ∀ {a b n : ℕ} (P : Packing (Fin n) a b) (k : ℕ), halfSide k < b →
    P.HorizontalSeam (halfSide k) → 1 ≤ P.waste →
    ∀ t, 0 < t → t ≤ cutoff →
      (a : ℝ) ≤ C * (P.waste / t + P.smallAngleEnergy (C₁ * t))

/-- A lower bound on optimal waste, uniform in the half-integer side length. -/
def HalfIntegerWasteLowerBound (p : ℝ) : Prop :=
  ∃ C > (0 : ℝ), ∀ k : ℕ, ((2 * k + 1 : ℕ) : ℝ) ^ p ≤ C * minimumWaste (halfSide k)

private theorem halfInteger_lower_of_seam_power {q C : ℝ} (hq : 0 < q) (hC : 0 < C)
    (h : ∀ (k n : ℕ) (Q : Packing (Fin n) (↑(2 * k + 1 : ℕ)) (↑(2 * k + 1 : ℕ))),
      Q.HorizontalSeam (halfSide k) → 1 ≤ Q.waste →
      ((2 * k + 1 : ℕ) : ℝ) ≤ C * Q.waste ^ q) :
    HalfIntegerWasteLowerBound q⁻¹ := by
  refine ⟨4 * C ^ q⁻¹, by positivity, fun k => ?_⟩
  obtain ⟨P⟩ := packingNumber_attained (halfSide k) (halfSide k)
  obtain ⟨Q, hseam, hw, hE⟩ := P.exists_integer_seam_packing
  have hP : P.waste = minimumWaste (halfSide k) := by simp [Packing.waste, minimumWaste]
  have hE₀ : 0 ≤ Q.waste := zero_le_one.trans hE
  have hpow := Real.rpow_le_rpow (by positivity) (h k _ Q hseam hE) (inv_nonneg.mpr hq.le)
  rw [Real.mul_rpow hC.le (Real.rpow_nonneg hE₀ _), ← Real.rpow_mul hE₀,
    mul_inv_cancel₀ hq.ne', Real.rpow_one, hw, hP] at hpow
  convert hpow using 1; ring

private theorem seam_height_lt (k : ℕ) : halfSide k < ((2 * k + 1 : ℕ) : ℝ) := by
  rw [← two_mul_halfSide]
  linarith [halfSide_pos k]

/-- A fixed cutoff and the coarse energy estimate give the square-root bound. -/
theorem halfInteger_sqrt_of_seam_and_coarse {C C₁ cutoff K : ℝ}
    (hC : 0 < C) (hcutoff : 0 < cutoff) (hK : 0 < K)
    (hs : HalfIntegerSeamEstimate C C₁ cutoff) (hA : CoarseEnergyEstimate K) :
    HalfIntegerWasteLowerBound (1 / 2) := by
  rw [show (1 / 2 : ℝ) = (2 : ℝ)⁻¹ by norm_num]
  apply halfInteger_lower_of_seam_power (C := C * (1 / cutoff + K)) (by norm_num) (by positivity)
  intro k n Q hseam hE
  have h := hs Q k (seam_height_lt k) hseam hE cutoff hcutoff le_rfl
  have he := (Q.smallAngleEnergy_le (C₁ * cutoff)).trans (hA Q hE)
  have hsq : Q.waste ≤ Q.waste ^ 2 := by nlinarith [sq_nonneg (Q.waste - 1)]
  norm_num only [Real.rpow_two]
  calc
    _ ≤ _ := h
    _ ≤ C * (Q.waste ^ 2 / cutoff + K * Q.waste ^ 2) := by gcongr
    _ = _ := by ring

/-- For the square-root bound, the seam estimate is the remaining geometric hypothesis. -/
theorem halfInteger_sqrt_of_seam {C C₁ cutoff : ℝ} (hC : 0 < C) (hcutoff : 0 < cutoff)
    (hs : HalfIntegerSeamEstimate C C₁ cutoff) : HalfIntegerWasteLowerBound (1 / 2) := by
  obtain ⟨K, hK, hA⟩ := exists_coarseEnergyEstimate
  exact halfInteger_sqrt_of_seam_and_coarse hC hcutoff hK hs hA

/-- The same seam gives the three-fifths bound with the rigidity cutoff. -/
theorem halfInteger_three_fifths_of_seam_and_rigidity {C C₁ cutoff K : ℝ}
    (hC : 0 < C) (hC₁ : 0 < C₁) (hcutoff : 0 < cutoff) (hK : 0 < K)
    (hs : HalfIntegerSeamEstimate C C₁ cutoff) (hA : SmallAngleRigidity K) :
    HalfIntegerWasteLowerBound (3 / 5) := by
  let c := min cutoff (1 / C₁)
  have hc : 0 < c := lt_min hcutoff (by positivity)
  rw [show (3 / 5 : ℝ) = (5 / 3 : ℝ)⁻¹ by norm_num]
  apply halfInteger_lower_of_seam_power (C := C * (1 / c + K)) (by norm_num) (by positivity)
  intro k n Q hseam hE
  let u := Q.waste ^ (-(2 / 3) : ℝ)
  have hEpos : 0 < Q.waste := zero_lt_one.trans_le hE
  obtain ⟨hpos, hadmissible, hcut⟩ := energy_cutoff_admissible hE hC₁ hcutoff
  have he := (Q.monotone_smallAngleEnergy hcut).trans (hA Q hE)
  have h := hs Q k (seam_height_lt k) hseam hE (c * u) hpos hadmissible
  calc
    _ ≤ _ := h
    _ ≤ C * (Q.waste / (c * u) + K * Q.waste ^ (5 / 3 : ℝ)) := by gcongr
    _ = _ := by rw [div_energy_cutoff hEpos]; ring

/-- The half-integer seam has a fixed defect of two across the entire rectangle width. -/
theorem exists_halfIntegerSeamEstimate :
    ∃ C K δ : ℝ, 0 < C ∧ 1 ≤ K ∧ 0 < δ ∧ HalfIntegerSeamEstimate C K δ := by
  obtain ⟨C, K, δ, hC, hK, hδ, h⟩ := exists_phaseDefect_section_bound.{0}
    (η := 2) (by norm_num)
  refine ⟨C, K, δ, hC, hK, hδ, ?_⟩
  intro a b n P k hkb hseam hE τ hτ hτδ
  have inc : Icc 0 (a : ℝ) ⊆ TransportDirection.vertical.defectiveSection
      P.gridCompletion (halfSide k) 2 := by
    intro x hx
    have he : TransportDirection.vertical.phase P.gridCompletion (x, halfSide k) =
        gridPhase (halfSide k) := by
      apply TransportDirection.phase_outside
      rintro (i | z)
      · rw [TransportDirection.openTile_sectionTile]
        exact hseam x hx i
      · rw [TransportDirection.openTile_sectionTile]
        exact fun hz => disjoint_left.mp (exterior_separation z).1 hz
          ⟨hx, (halfSide_pos k).le, hkb.le⟩
    change 2 ≤ ‖TransportDirection.vertical.phase P.gridCompletion (x, halfSide k) - 1‖
    rw [he, halfSide_phase_defect]
  have hwidth := (measure_mono inc).trans (h (Fin n) P .vertical hτ hτδ (halfSide k))
  have hQ := P.smallAngleEnergy_nonneg (K * τ)
  have hE' := zero_le_one.trans hE
  apply (ENNReal.ofReal_le_ofReal_iff (by positivity)).mp
  simpa using hwidth

/-- Unconditional square-root wasted-area bound on the half-integer sequence. -/
theorem halfInteger_sqrt : HalfIntegerWasteLowerBound (1 / 2) := by
  obtain ⟨_, _, _, hC, _, hδ, h⟩ := exists_halfIntegerSeamEstimate
  exact halfInteger_sqrt_of_seam hC hδ h

/-- The three-fifths half-integer bound has only the sharp rigidity estimate left as input. -/
theorem halfInteger_three_fifths_of_rigidity {A : ℝ} (hA : 0 < A) (hR : SmallAngleRigidity A) :
    HalfIntegerWasteLowerBound (3 / 5) := by
  obtain ⟨_, _, _, hC, hK, hδ, h⟩ := exists_halfIntegerSeamEstimate
  exact halfInteger_three_fifths_of_seam_and_rigidity hC (zero_lt_one.trans_le hK) hδ hA h hR

/-- The three-fifths waste bound on the half-integer sequence. -/
theorem halfInteger_three_fifths_scaled : HalfIntegerWasteLowerBound (3 / 5) := by
  obtain ⟨A, hA, rigid⟩ := exists_smallAngleRigidity
  exact halfInteger_three_fifths_of_rigidity hA rigid

end SquarePacking
