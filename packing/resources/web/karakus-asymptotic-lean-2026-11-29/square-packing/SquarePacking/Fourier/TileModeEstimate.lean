module

public import SquarePacking.Fourier.TileFourier
import Mathlib.Analysis.Real.Pi.Bounds

/-! # The error in the signed quadratic approximation on each physical tile -/

@[expose] public section
noncomputable section

open Set MeasureTheory

namespace SquarePacking.Fourier

/-- The derivative part of the per-tile error, in physical coordinates.
The inclination multiplies each pure derivative and both first derivative terms. -/
def tileDerivativeError (μ ν t : ℝ) (ψ : Point → ℂ) (p : Point) : ℝ :=
  let X := directional (1, 0)
  let Y := directional (0, 1)
  16 * t / ν * (‖X ψ p‖ + t * ‖Y ψ p‖) +
  16 * t / μ * (‖Y ψ p‖ + t * ‖X ψ p‖) +
  16 / (μ * ν) * (‖Y (X ψ) p‖ + t * (‖X (X ψ) p‖ + ‖Y (Y ψ) p‖))

theorem continuous_tileDerivativeError (μ ν t : ℝ) {ψ : Point → ℂ} (hs : ContDiff ℝ 2 ψ) :
    Continuous (tileDerivativeError μ ν t ψ) := by
  have h (v : Point) : ContDiff ℝ 1 (directional v ψ) :=
    (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have h' (v w : Point) : Continuous (directional w (directional v ψ)) :=
    ((h v).continuous_fderiv one_ne_zero).clm_apply continuous_const
  unfold tileDerivativeError
  fun_prop (disch := first | apply h' | exact (h _).continuous)

theorem tileDerivativeError_nonneg {μ ν t : ℝ} (hμ : 0 ≤ μ) (hν : 0 ≤ ν) (ht : 0 ≤ t)
    (ψ : Point → ℂ) (p : Point) : 0 ≤ tileDerivativeError μ ν t ψ p := by
  unfold tileDerivativeError
  positivity

private theorem primitive_le_four {a u μ : ℝ} (hμ : 0 < μ) (ha : μ / 2 ≤ |a|)
    (hu : u ∈ Icc (-(1 / 2 : ℝ)) (1 / 2)) : ‖centeredPrimitive a u‖ ≤ 4 / μ := by
  have ha' : 0 < |a| := (half_pos hμ).trans_le ha
  apply (norm_centeredPrimitive_le (abs_pos.mp ha') hu).trans
  rw [div_le_div_iff₀ (mul_pos Real.pi_pos ha') hμ]
  nlinarith [mul_nonneg (show 0 ≤ Real.pi - 1 by linarith [Real.pi_gt_three]) ha'.le]

/-- A single nonzero mixed mode on a rotated unit square. The quadratic
contribution uses the actual center phase, including its half-unit shift. -/
theorem tile_mode_error (q : UnitSquare) {m n : ℤ} (hm : m ≠ 0) (hn : n ≠ 0) {M : ℝ}
    (hmM : |(m : ℝ)| ≤ M) (hnM : |(n : ℝ)| ≤ M) (hsmall : M * q.inclination ≤ 1 / 8)
    {ψ : Point → ℂ} (hs : ContDiff ℝ 2 ψ) (hψ : ∀ p, ‖ψ p‖ ≤ 1) :
    ‖(∫ p in q.openTile, ψ p * planeMode m n p) +
      q.inclination ^ 2 • (centerMode q m n * ∫ p in q.openTile, ψ p)‖ ≤
      130 * M * q.inclination ^ 3 +
      ∫ p in q.openTile, tileDerivativeError |(m : ℝ)| |(n : ℝ)| q.inclination ψ p := by
  let μ := |(m : ℝ)|
  let ν := |(n : ℝ)|
  let θ := q.signedAngle
  let t := q.inclination
  let a := rotatedFrequency m n θ
  let b := rotatedFrequency n m (-θ)
  let P (p : Point) := centeredPrimitive a (q.canonical.coord p).1
  let Q (p : Point) := centeredPrimitive b (q.canonical.coord p).2
  let U := directional (firstAxis θ) ψ
  let V := directional (secondAxis θ) ψ
  let W := directional (secondAxis θ) U
  let c := modeMean a * modeMean b + (-1 : ℂ) ^ (m + n) * (θ : ℂ) ^ 2
  have hμ : 0 < μ := abs_pos.mpr (by exact_mod_cast hm)
  have hν : 0 < ν := abs_pos.mpr (by exact_mod_cast hn)
  have ht : 0 ≤ t := q.inclination_nonneg
  have habs : |θ| = t := q.abs_signedAngle
  obtain ⟨ha, hb, hsa, hsb, hc⟩ := rotated_modeMean_product hm hn hmM hnM (θ := θ)
    (habs.symm ▸ hsmall)
  rw [habs] at hsa hsb hc
  have cp : Continuous P := (continuous_centeredPrimitive a).comp
    (continuous_fst.comp q.canonical.continuous_coord)
  have cq : Continuous Q := (continuous_centeredPrimitive b).comp
    (continuous_snd.comp q.canonical.continuous_coord)
  have cu : ContDiff ℝ 1 U := (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have cv : ContDiff ℝ 1 V := (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have cw : Continuous W := (cu.continuous_fderiv one_ne_zero).clm_apply continuous_const
  let err (p : Point) := c * ψ p - modeMean b * (P p * U p) -
    modeMean a * (Q p * V p) + P p * Q p * W p
  have cerr : Continuous err := (((hs.continuous.const_mul c).sub
    ((cp.mul cu.continuous).const_mul _)).sub ((cq.mul cv.continuous).const_mul _)).add
    ((cp.mul cq).mul cw)
  have integ {F : Type} [NormedAddCommGroup F] {g : Point → F} (hg : Continuous g) :
      IntegrableOn g q.openTile :=
    (hg.continuousOn.integrableOn_compact q.isCompact_closedTile).mono_set
      q.openTile_subset_closedTile
  have hi : (∫ p in q.openTile, ψ p * planeMode m n p) +
      t ^ 2 • (centerMode q m n * ∫ p in q.openTile, ψ p) =
      planeMode m n q.center * ∫ p in q.openTile, err p := by
    have hsq : (t ^ 2 : ℝ) = θ ^ 2 := by rw [← habs, sq_abs]
    rw [tile_mode_identity q m n hs, centerMode_eq, Complex.real_smul, hsq, Complex.ofReal_pow]
    dsimp only [err]
    rw [integral_add, integral_sub, integral_sub]
    · simp only [integral_const_mul, c, P, Q, U, V, W, a, b, θ]
      ring
    all_goals
      apply integ
      fun_prop (disch := first | exact hs.continuous | exact cu.continuous | exact cv.continuous)
  rw [hi, norm_mul, norm_planeMode, one_mul]
  let g := tileDerivativeError μ ν t ψ
  have cg : Continuous g := continuous_tileDerivativeError _ _ _ hs
  calc
    _ ≤ ∫ p in q.openTile, ‖err p‖ := norm_integral_le_integral_norm _
    _ ≤ ∫ p in q.openTile, 130 * M * t ^ 3 + g p := by
      apply setIntegral_mono_on (integ cerr.norm) (integ (cg.const_add _))
        q.isOpen_openTile.measurableSet
      intro p hp
      have hp' : p ∈ q.canonical.openTile := q.openTile_canonical.symm ▸ hp
      have hP : ‖P p‖ ≤ 4 / μ := primitive_le_four hμ ha (Ioo_subset_Icc_self hp'.1)
      have hQ : ‖Q p‖ ≤ 4 / ν := primitive_le_four hν hb (Ioo_subset_Icc_self hp'.2)
      obtain ⟨hu, hv, hw⟩ := rotated_derivative_bounds θ hs p
      rw [habs] at hu hv hw
      have h₁ : ‖modeMean b‖ * ‖P p‖ ≤ 16 * t / ν := by
        apply (mul_le_mul hsb hP (norm_nonneg _) (by positivity)).trans_eq
        change 4 * (μ / ν) * t * (4 / μ) = _
        field_simp
        ring
      have h₂ : ‖modeMean a‖ * ‖Q p‖ ≤ 16 * t / μ := by
        apply (mul_le_mul hsa hQ (norm_nonneg _) (by positivity)).trans_eq
        change 4 * (ν / μ) * t * (4 / ν) = _
        field_simp
        ring
      have h₃ : ‖P p‖ * ‖Q p‖ ≤ 16 / (μ * ν) :=
        (mul_le_mul hP hQ (norm_nonneg _) (by positivity)).trans_eq (by ring)
      dsimp only [err]
      apply (norm_add_le ..).trans
      apply (add_le_add (norm_sub_le ..) le_rfl).trans
      apply (add_le_add (add_le_add (norm_sub_le ..) le_rfl) le_rfl).trans
      simp only [norm_mul, ← mul_assoc]
      unfold g tileDerivativeError
      rw [← add_assoc, ← add_assoc]
      exact add_le_add (add_le_add (add_le_add
        ((mul_le_of_le_one_right (norm_nonneg _) (hψ p)).trans hc)
        (mul_le_mul h₁ hu (norm_nonneg _) (by positivity)))
        (mul_le_mul h₂ hv (norm_nonneg _) (by positivity)))
        (mul_le_mul h₃ hw (norm_nonneg _) (by positivity))
    _ = _ := by
      rw [integral_add (integ continuous_const) (integ cg), setIntegral_const]
      simp [measureReal_def, g, μ, ν, t]

end SquarePacking.Fourier
