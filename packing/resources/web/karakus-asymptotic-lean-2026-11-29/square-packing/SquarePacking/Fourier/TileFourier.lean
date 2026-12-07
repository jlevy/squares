module

public import SquarePacking.Fourier.Rectangle
public import SquarePacking.Fourier.RotatedFrequency
public import SquarePacking.Transport.SectionGeometry
import Mathlib.MeasureTheory.Constructions.Polish.Basic
import Mathlib.Analysis.Calculus.Deriv.Prod

/-! # Oscillatory averaging on an actual packing tile

The intrinsic axes are chosen in the canonical quarter-turn frame. All area
integrals in the identity are over the original physical tile.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking.Fourier

def planeMode (m n : ℤ) (p : Point) : ℂ := mode n p.2 * mode m p.1

theorem continuous_planeMode (m n : ℤ) : Continuous (planeMode m n) :=
  ((continuous_mode n).comp continuous_snd).mul ((continuous_mode m).comp continuous_fst)

@[simp] theorem norm_planeMode (m n : ℤ) (p : Point) : ‖planeMode m n p‖ = 1 := by
  simp [planeMode]

theorem mode_int_eq_zpow (m : ℤ) (x : ℝ) : mode m x = gridPhase x ^ m := by
  simp only [mode, gridPhase, Circle.coe_exp]
  rw [← Complex.exp_int_mul]
  congr 1
  push_cast
  ring

def centerMode (q : UnitSquare) (m n : ℤ) : ℂ :=
  planeMode m n (q.center.1 - 1 / 2, q.center.2 - 1 / 2)

theorem centerMode_eq (q : UnitSquare) (m n : ℤ) :
    centerMode q m n = planeMode m n q.center * (-1 : ℂ) ^ (m + n) := by
  have hh : gridPhase (-(1 / 2)) = -1 := by
    rw [show -(1 / 2 : ℝ) = halfSide 0 - 1 by unfold halfSide; norm_num,
      gridPhase_sub_one, gridPhase_halfSide]
  simp only [centerMode, planeMode, mode_int_eq_zpow, sub_eq_add_neg, gridPhase_add, hh,
    mul_zpow, zpow_add₀ (by norm_num : (-1 : ℂ) ≠ 0)]
  ring

/-- Integrating a continuous complex weight on a tile in centered intrinsic coordinates. -/
theorem integral_openTile_frame (q : UnitSquare) {g : Point → ℂ} (hg : Continuous g) :
    (∫ p in q.openTile, g p) = squareAverage (fun z => g (q.verticalLine z.1 z.2)) := by
  let t (z : Point) := q.verticalLine z.1 z.2
  have ht : Continuous t := by dsimp [t, UnitSquare.verticalLine]; fun_prop
  have hc := hg.comp ht
  have h := q.measurePreserving_coord.setIntegral_preimage_emb
    (q.continuous_coord.measurable.measurableEmbedding q.coord_injective) (g ∘ t)
    (Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Ioo (-(1 / 2 : ℝ)) (1 / 2))
  simp only [Function.comp_apply, t, UnitSquare.verticalLine_coord] at h
  rw [UnitSquare.openTile, h, Measure.volume_eq_prod,
    setIntegral_prod (fun z : Point => g (q.verticalLine z.1 z.2))
    ((hc.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)).mono_set
      (prod_mono Ioo_subset_Icc_self Ioo_subset_Icc_self))]
  simp only [squareAverage, unitAverage, intervalIntegral.integral_of_le
    (by norm_num : -(1 / 2 : ℝ) ≤ 1 / 2), integral_Ioc_eq_integral_Ioo]

private theorem squareAverage_const_mul (c : ℂ) (F : Point → ℂ) :
    squareAverage (fun p => c * F p) = c * squareAverage F := by
  simp only [squareAverage, unitAverage, intervalIntegral.integral_const_mul]

def firstAxis (θ : ℝ) : Point := (Real.cos θ, Real.sin θ)
def secondAxis (θ : ℝ) : Point := (-Real.sin θ, Real.cos θ)

theorem planeMode_frame (q : UnitSquare) (m n : ℤ) (z : Point) :
    planeMode m n (q.verticalLine z.1 z.2) = planeMode m n q.center *
      (mode (rotatedFrequency m n q.angle) z.1 * mode (rotatedFrequency n m (-q.angle)) z.2) := by
  simp only [planeMode, mode, ← gridPhase_add, UnitSquare.verticalLine, rotatedFrequency,
    Real.sin_neg, Real.cos_neg]
  congr 1
  ring

private theorem frame_first (q : UnitSquare) (x y : ℝ) :
    HasDerivAt (fun t => q.verticalLine t y) (firstAxis q.angle) x := by
  unfold UnitSquare.verticalLine firstAxis
  convert (((hasDerivAt_id' x).mul_const (Real.cos q.angle)).const_add q.center.1).sub_const
    (y * Real.sin q.angle) |>.prodMk
    ((((hasDerivAt_id' x).mul_const (Real.sin q.angle)).const_add q.center.2).add_const
      (y * Real.cos q.angle)) using 1
  simp

private theorem frame_second (q : UnitSquare) (x y : ℝ) :
    HasDerivAt (fun t => q.verticalLine x t) (secondAxis q.angle) y := by
  unfold UnitSquare.verticalLine secondAxis
  convert ((hasDerivAt_const y (q.center.1 + x * Real.cos q.angle)).sub
    ((hasDerivAt_id' y).mul_const (Real.sin q.angle))).prodMk
    (((hasDerivAt_id' y).mul_const (Real.cos q.angle)).const_add
      (q.center.2 + x * Real.sin q.angle)) using 1
  simp

theorem tile_mode_identity (q : UnitSquare) (m n : ℤ) {ψ : Point → ℂ} (hs : ContDiff ℝ 2 ψ) :
    let θ := q.signedAngle
    let a := rotatedFrequency m n θ
    let b := rotatedFrequency n m (-θ)
    let P (p : Point) := centeredPrimitive a (q.canonical.coord p).1
    let Q (p : Point) := centeredPrimitive b (q.canonical.coord p).2
    let U := directional (firstAxis θ) ψ
    let V := directional (secondAxis θ) ψ
    let W := directional (secondAxis θ) U
    (∫ p in q.openTile, ψ p * planeMode m n p) = planeMode m n q.center *
      (modeMean a * modeMean b * (∫ p in q.openTile, ψ p) -
        modeMean b * (∫ p in q.openTile, P p * U p) -
        modeMean a * (∫ p in q.openTile, Q p * V p) +
        ∫ p in q.openTile, P p * Q p * W p) := by
  intro θ a b P Q U V W
  let t (z : Point) := q.canonical.verticalLine z.1 z.2
  have ct : Continuous t := by dsimp [t, UnitSquare.verticalLine]; fun_prop
  have hp : Continuous P := (continuous_centeredPrimitive a).comp
    (continuous_fst.comp q.canonical.continuous_coord)
  have hq : Continuous Q := (continuous_centeredPrimitive b).comp
    (continuous_snd.comp q.canonical.continuous_coord)
  have cu : ContDiff ℝ 1 U := (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have cv : ContDiff ℝ 1 V := (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have cw : Continuous W := (cu.continuous_fderiv one_ne_zero).clm_apply continuous_const
  have h := square_mode_average a b (F := ψ ∘ t) (Fx := U ∘ t) (Fy := V ∘ t) (Fxy := W ∘ t)
    (hs.continuous.comp ct) (cu.continuous.comp ct) (cv.continuous.comp ct) (cw.comp ct)
    (fun x y => ((hs.differentiable (by norm_num) _).hasFDerivAt.comp_hasDerivAt x
      (frame_first q.canonical x y)))
    (fun x y => ((hs.differentiable (by norm_num) _).hasFDerivAt.comp_hasDerivAt y
      (frame_second q.canonical x y)))
    (fun x y => ((cu.differentiable_one _).hasFDerivAt.comp_hasDerivAt y
      (frame_second q.canonical x y)))
  have hi {g : Point → ℂ} (cg : Continuous g) :
      (∫ p in q.openTile, g p) = squareAverage (fun z => g (t z)) := by
    rw [← q.openTile_canonical]
    exact integral_openTile_frame q.canonical cg
  rw [hi (g := fun p => ψ p * planeMode m n p) (hs.continuous.mul (continuous_planeMode ..)),
    hi hs.continuous, hi (g := fun p => P p * U p) (hp.mul cu.continuous),
    hi (g := fun p => Q p * V p) (hq.mul cv.continuous),
    hi (g := fun p => P p * Q p * W p) ((hp.mul hq).mul cw)]
  simp only [t, P, Q, UnitSquare.coord_verticalLine, planeMode_frame]
  have he (z : Point) : ψ (t z) *
      (planeMode m n q.center * (mode a z.1 * mode b z.2)) =
      planeMode m n q.center * (mode a z.1 * mode b z.2 * ψ (t z)) := by ring
  change squareAverage (fun z => ψ (t z) *
    (planeMode m n q.center * (mode a z.1 * mode b z.2))) = _
  simp_rw [he]
  rw [squareAverage_const_mul]
  apply congrArg (planeMode m n q.center * ·)
  simpa only [t, Function.comp_def, mul_assoc] using h

theorem directional_coordinates (v : Point) (f : Point → ℂ) (p : Point) :
    directional v f p = (v.1 : ℂ) * directional (1, 0) f p +
      (v.2 : ℂ) * directional (0, 1) f p := by
  have he : v.1 • ((1, 0) : Point) + v.2 • ((0, 1) : Point) = v := by ext <;> simp
  unfold directional
  conv_lhs => rw [← he, map_add, map_smul, map_smul]
  simp only [Complex.real_smul]

/-- First and mixed intrinsic derivatives bounded in physical coordinates.
Only the pure second derivatives carry an inclination factor. -/
theorem rotated_derivative_bounds (θ : ℝ) {ψ : Point → ℂ} (hs : ContDiff ℝ 2 ψ) (p : Point) :
    let X := directional (1, 0)
    let Y := directional (0, 1)
    let U := directional (firstAxis θ)
    let V := directional (secondAxis θ)
    ‖U ψ p‖ ≤ ‖X ψ p‖ + |θ| * ‖Y ψ p‖ ∧
    ‖V ψ p‖ ≤ ‖Y ψ p‖ + |θ| * ‖X ψ p‖ ∧
    ‖V (U ψ) p‖ ≤ ‖Y (X ψ) p‖ + |θ| * (‖X (X ψ) p‖ + ‖Y (Y ψ) p‖) := by
  intro X Y U V
  let c : ℂ := Real.cos θ
  let s : ℂ := Real.sin θ
  have ueq (F : Point → ℂ) (z : Point) : U F z = c * X F z + s * Y F z :=
    directional_coordinates _ _ _
  have veq (F : Point → ℂ) (z : Point) : V F z = -s * X F z + c * Y F z := by
    simpa only [V, X, Y, s, c, secondAxis, Complex.ofReal_neg] using
      directional_coordinates (secondAxis θ) F z
  have hc : ‖c‖ ≤ 1 := by
    simpa only [c, Complex.norm_real, Real.norm_eq_abs] using Real.abs_cos_le_one θ
  have hsn : ‖s‖ ≤ |θ| := by
    simpa only [s, Complex.norm_real, Real.norm_eq_abs] using Real.abs_sin_le_abs (x := θ)
  have hsc : ‖s * c‖ ≤ |θ| := by
    rw [norm_mul]
    exact (mul_le_of_le_one_right (norm_nonneg s) hc).trans hsn
  have hc₂ : ‖c ^ 2 - s ^ 2‖ ≤ 1 := by
    rw [show c ^ 2 - s ^ 2 = (Real.cos (2 * θ) : ℂ) by
      rw [two_mul, Real.cos_add]; simp only [c, s, Complex.ofReal_sub, Complex.ofReal_mul, pow_two]]
    simpa only [Complex.norm_real, Real.norm_eq_abs] using Real.abs_cos_le_one (2 * θ)
  have lin (a b x y : ℂ) : ‖a * x + b * y‖ ≤ ‖a‖ * ‖x‖ + ‖b‖ * ‖y‖ := by
    simpa only [norm_mul] using norm_add_le (a * x) (b * y)
  refine ⟨?_, ?_, ?_⟩
  · rw [ueq]
    apply (lin ..).trans
    exact add_le_add (mul_le_of_le_one_left (norm_nonneg _) hc) (by gcongr)
  · rw [veq]
    apply (lin ..).trans
    rw [norm_neg, add_comm]
    exact add_le_add (mul_le_of_le_one_left (norm_nonneg _) hc) (by gcongr)
  · have cx : ContDiff ℝ 1 (X ψ) :=
      (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
    have cy : ContDiff ℝ 1 (Y ψ) :=
      (hs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
    have hx := ((cx.differentiable_one p).hasFDerivAt.const_mul c).add
      ((cy.differentiable_one p).hasFDerivAt.const_mul s)
    have du : V (U ψ) p = c * V (X ψ) p + s * V (Y ψ) p := by
      rw [funext (ueq ψ)]
      exact congrArg (fun A : Point →L[ℝ] ℂ => A (secondAxis θ)) hx.fderiv
    have mix : X (Y ψ) p = Y (X ψ) p := directional_comm _ _ hs p
    rw [du, veq, veq, mix, show c * (-s * X (X ψ) p + c * Y (X ψ) p) +
      s * (-s * Y (X ψ) p + c * Y (Y ψ) p) =
      (c ^ 2 - s ^ 2) * Y (X ψ) p + (s * c) * (Y (Y ψ) p - X (X ψ) p) by ring]
    apply (lin ..).trans
    refine add_le_add (mul_le_of_le_one_left (norm_nonneg _) hc₂) ?_
    rw [add_comm ‖X (X ψ) p‖]
    exact mul_le_mul hsc (norm_sub_le ..) (norm_nonneg _) (abs_nonneg _)

end SquarePacking.Fourier
