module

public import SquarePacking.Geometry.OrientationAverage
public import SquarePacking.Geometry.SignedSlope
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # The regularized signed slope

The same physical kernel averages the signed slope and the unsigned
inclination. Its positivity compares the two averages at every point.
-/

@[expose] public section
noncomputable section

open Set Filter MeasureTheory
open scoped ContDiff ENNReal

namespace SquarePacking

/-- The signed field called $f^0$ in §2 of the draft. -/
def averagedSlope {ι : Type*} (tile : ι → UnitSquare) : Point → ℝ :=
  averagedTileField tile (fun i => signedSlope (orientation (tile i).angle))

theorem contDiff_averagedSlope {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) :
    ContDiff ℝ ∞ (averagedSlope tile) :=
  contDiff_averagedTileField tile hd _ zero_le_one (fun _ => abs_signedSlope_le_one _)

/-- If all tilted tiles lie in a fixed compact region, both averaged fields
have compact support. This allows arbitrarily many axis-aligned exterior tiles. -/
theorem hasCompactSupport_orientationFields {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    {K : Set Point} (hK : IsCompact K)
    (htilt : ∀ i, (tile i).inclination ≠ 0 → (tile i).openTile ⊆ K) :
    HasCompactSupport (averagedInclination tile) ∧ HasCompactSupport (averagedSlope tile) := by
  have hfield (weight : ι → ℝ) (hzero : ∀ i, (tile i).inclination = 0 → weight i = 0) :
      HasCompactSupport (averagedTileField tile weight) := by
    apply HasCompactSupport.convolution _ _ hasCompactSupport_orientationKernel
    apply exists_compact_iff_hasCompactSupport.mp ⟨K, hK, ?_⟩
    intro x hx
    by_cases h : ∃ i, x ∈ (tile i).openTile
    · obtain ⟨i, hi⟩ := h
      rw [tileField_of_mem tile hd weight hi]
      exact hzero i (by by_contra hn; exact hx (htilt i hn hi))
    · exact tileField_of_outside tile weight (not_exists.mp h)
  refine ⟨hfield _ (fun _ hi => hi), hfield _ (fun i hi => ?_)⟩
  have hb := abs_signedSlope_le_inclination (tile i)
  simpa only [hi, mul_zero, abs_nonpos_iff] using hb

/-- Positivity of the kernel turns the tilewise slope bound into a pointwise
comparison on the entire plane, including the uncovered set. -/
theorem abs_averagedSlope_le {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) (p : Point) :
    |averagedSlope tile p| ≤ 4 * averagedInclination tile p := by
  let f (i : ι) := signedSlope (orientation (tile i).angle)
  let g (i : ι) := (tile i).inclination
  let κ (x : Point) := orientationKernel (p - x)
  have hraw (x : Point) : |tileField tile f x| ≤ 4 * tileField tile g x := by
    by_cases h : ∃ i, x ∈ (tile i).openTile
    · obtain ⟨i, hi⟩ := h
      rw [tileField_of_mem tile hd f hi, tileField_of_mem tile hd g hi]
      exact abs_signedSlope_le_inclination _
    · push Not at h
      simp [tileField_of_outside tile _ h]
  have hf := integrable_kernel_mul_tileField tile hd f zero_le_one
    (fun _ => abs_signedSlope_le_one _) p
  have hg := integrable_kernel_mul_tileField tile hd g (by positivity)
    (fun i => (tile i).abs_inclination_le) p
  rw [averagedSlope, averagedInclination, averagedTileField_eq, averagedTileField_eq,
    ← integral_const_mul]
  refine abs_integral_le_integral_abs.trans (integral_mono hf.abs (hg.const_mul 4) ?_)
  intro x
  change |κ x * tileField tile f x| ≤ 4 * (κ x * tileField tile g x)
  rw [abs_mul, abs_of_nonneg (orientationKernel_nonneg _), mul_left_comm]
  exact mul_le_mul_of_nonneg_left (hraw x) (orientationKernel_nonneg _)

universe u

/-- On any small-angle closed square the field approximates the tangent of
its signed representative. The constant also works for boundary traces. -/
theorem exists_averagedSlope_tan_bound :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) →
      ∀ (i : ι) (p : Point), p ∈ (tile i).closedTile → (tile i).inclination ≤ slopeCutoffAngle →
        |averagedSlope tile p - Real.tan (tile i).signedAngle| ≤
          C * (localWaste (⋃ k, (tile k).closedTile)ᶜ 10 p).toReal := by
  obtain ⟨K, hK, hgeom⟩ := exists_orientationDist_le_localWaste.{u}
  refine ⟨4 * K + orientationKernelHeight, by linarith [orientationKernelHeight_pos], ?_⟩
  intro ι tile hd i p hp hi
  let w := (localWaste (⋃ k, (tile k).closedTile)ᶜ 10 p).toReal
  let f (k : ι) := signedSlope (orientation (tile k).angle)
  have hpi : (disk p 4 ∩ (tile i).closedTile).Nonempty :=
    ⟨p, Metric.mem_ball_self (by norm_num), hp⟩
  have hnear (k : ι) (hk : (disk p 4 ∩ (tile k).closedTile).Nonempty) :
      |f k - f i| ≤ 4 * (K * w) :=
    (abs_signedSlope_sub_le _ _).trans (by gcongr; exact hgeom ι tile hd p k i hk hpi)
  have hw : 0 ≤ w := ENNReal.toReal_nonneg
  have herr := averagedTileField_error_le tile hd f zero_le_one (fun _ => abs_signedSlope_le_one _)
    p (by positivity) hnear
  have he : f i = Real.tan (tile i).signedAngle := by
    rw [← signedSlope_eq_tan (x := (tile i).signedAngle) (by simpa using hi),
      UnitSquare.orientation_signedAngle]
  rw [← he]
  change |averagedTileField tile f p - f i| ≤ (4 * K + orientationKernelHeight) * w
  have hb := mul_le_mul_of_nonneg_right
    (mul_le_mul_of_nonneg_left (abs_signedSlope_le_one (orientation (tile i).angle))
      orientationKernelHeight_pos.le) hw
  change orientationKernelHeight * |f i| * w ≤ orientationKernelHeight * 1 * w at hb
  exact herr.trans (by dsimp only [w] at *; linarith)

end SquarePacking
