module

public import SquarePacking.Transport.PackingPhase
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
import Mathlib.MeasureTheory.Integral.Prod

/-! # Exact oscillatory averaging on a square

An endpoint-vanishing primitive removes the mean of a single Fourier
character. Integration by parts in the two intrinsic coordinates yields the
four area integrals in §6. On a translated full unit interval it also gives
the cancellation needed for the partially cut exterior tiles in §8.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory

namespace SquarePacking.Fourier

def mode (a u : ℝ) := gridPhase (a * u)

theorem continuous_mode (a : ℝ) : Continuous (mode a) :=
  continuous_gridPhase.comp (continuous_const.mul continuous_id)

@[simp] theorem norm_mode (a u : ℝ) : ‖mode a u‖ = 1 := norm_gridPhase _

def frequency (a : ℝ) : ℂ := (2 * Real.pi * a : ℝ) * Complex.I

private theorem mode_exp (a u : ℝ) : mode a u = Complex.exp (frequency a * u) := by
  simp only [mode, gridPhase, Circle.coe_exp, frequency]
  congr 1
  push_cast
  ring

private theorem norm_frequency (a : ℝ) : ‖frequency a‖ = 2 * Real.pi * |a| := by
  simp [frequency, Real.norm_eq_abs]

theorem integral_mode_eq {a : ℝ} (ha : a ≠ 0) (l r : ℝ) :
    (∫ u in l..r, mode a u) = (mode a r - mode a l) / frequency a := by
  have h : frequency a ≠ 0 := norm_ne_zero_iff.mp (norm_frequency a ▸
    (mul_pos (by positivity : 0 < 2 * Real.pi) (abs_pos.mpr ha)).ne')
  simp only [mode_exp, integral_exp_mul_complex h]

theorem norm_integral_mode_le {a : ℝ} (ha : a ≠ 0) (l r : ℝ) :
    ‖∫ u in l..r, mode a u‖ ≤ 1 / (Real.pi * |a|) := by
  rw [integral_mode_eq ha, norm_div, norm_frequency, div_le_div_iff₀
    (by positivity) (by positivity)]
  have hn := norm_sub_le (mode a r) (mode a l)
  simp only [norm_mode] at hn
  nlinarith [mul_le_mul_of_nonneg_right hn (mul_nonneg Real.pi_pos.le (abs_nonneg a))]

def unitAverage (F : ℝ → ℂ) : ℂ := ∫ u in -(1 / 2 : ℝ)..1 / 2, F u

def modeMean (a : ℝ) := unitAverage (mode a)

def centeredPrimitive (a u : ℝ) : ℂ := ∫ s in -(1 / 2 : ℝ)..u, mode a s - modeMean a

theorem hasDerivAt_centeredPrimitive (a u : ℝ) :
    HasDerivAt (centeredPrimitive a) (mode a u - modeMean a) u := by
  have hc := (continuous_mode a).sub (continuous_const (y := modeMean a))
  exact intervalIntegral.integral_hasDerivAt_right (hc.intervalIntegrable ..)
    hc.aestronglyMeasurable.stronglyMeasurableAtFilter hc.continuousAt

theorem continuous_centeredPrimitive (a : ℝ) : Continuous (centeredPrimitive a) :=
  continuous_iff_continuousAt.mpr fun u => (hasDerivAt_centeredPrimitive a u).continuousAt

@[simp] theorem centeredPrimitive_left (a : ℝ) : centeredPrimitive a (-(1 / 2)) = 0 := by
  simp [centeredPrimitive]

@[simp] theorem centeredPrimitive_right (a : ℝ) : centeredPrimitive a (1 / 2) = 0 := by
  rw [centeredPrimitive, intervalIntegral.integral_sub ((continuous_mode a).intervalIntegrable ..)
    intervalIntegrable_const, intervalIntegral.integral_const]
  norm_num [modeMean, unitAverage]

theorem norm_centeredPrimitive_le {a u : ℝ} (ha : a ≠ 0) (hu : u ∈ Icc (-(1 / 2 : ℝ)) (1 / 2)) :
    ‖centeredPrimitive a u‖ ≤ 2 / (Real.pi * |a|) := by
  rw [centeredPrimitive, intervalIntegral.integral_sub ((continuous_mode a).intervalIntegrable ..)
    intervalIntegrable_const, intervalIntegral.integral_const]
  apply (norm_sub_le ..).trans
  rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (sub_nonneg.mpr hu.1)]
  have h := norm_integral_mode_le ha (-(1 / 2)) u
  have hs : ‖modeMean a‖ ≤ 1 / (Real.pi * |a|) := norm_integral_mode_le ha _ _
  exact (add_le_add h ((mul_le_of_le_one_left (norm_nonneg (modeMean a))
    (show u - -(1 / 2 : ℝ) ≤ 1 by linarith [hu.2])).trans hs)).trans_eq (by ring)

private theorem average_sub {F G : ℝ → ℂ} (hf : Continuous F) (hg : Continuous G) :
    unitAverage (fun u => F u - G u) = unitAverage F - unitAverage G :=
  intervalIntegral.integral_sub (hf.intervalIntegrable ..) (hg.intervalIntegrable ..)

private theorem average_const_mul (c : ℂ) (g : ℝ → ℂ) :
    unitAverage (fun u => c * g u) = c * unitAverage g := intervalIntegral.integral_const_mul ..

/-- The one-variable mean and derivative identity for any real frequency. -/
theorem average_mode_mul (a : ℝ) {F F' : ℝ → ℂ} (hd : ∀ u, HasDerivAt F (F' u) u)
    (hc : Continuous F') : unitAverage (fun u => mode a u * F u) =
      modeMean a * unitAverage F - unitAverage (fun u => centeredPrimitive a u * F' u) := by
  have hF : Continuous F := continuous_iff_continuousAt.mpr fun u => (hd u).continuousAt
  have h := intervalIntegral.integral_mul_deriv_eq_deriv_mul
    (a := -(1 / 2 : ℝ)) (b := 1 / 2) (fun u _ => hd u) (fun u _ => hasDerivAt_centeredPrimitive a u)
    (hc.intervalIntegrable ..) (((continuous_mode a).sub continuous_const).intervalIntegrable ..)
  simp only [centeredPrimitive_left, centeredPrimitive_right, mul_zero, sub_zero, zero_sub] at h
  change unitAverage (fun u => F u * (mode a u - modeMean a)) =
    -unitAverage (fun u => F' u * centeredPrimitive a u) at h
  simp_rw [mul_sub, mul_comm (F _) _, mul_comm (F' _) _] at h
  rw [average_sub (F := fun u => mode a u * F u) (G := fun u => modeMean a * F u)
    ((continuous_mode a).mul hF) (continuous_const.mul hF), average_const_mul] at h
  linear_combination h

def squareAverage (F : Point → ℂ) : ℂ := unitAverage fun x => unitAverage fun y => F (x, y)

private theorem continuous_inner {F : Point → ℂ} (hf : Continuous F) :
    Continuous fun x => unitAverage fun y => F (x, y) :=
  intervalIntegral.continuous_parametric_intervalIntegral_of_continuous'
    (f := fun x y => F (x, y)) hf _ _

theorem squareAverage_swap {F : Point → ℂ} (hf : Continuous F) :
    squareAverage F = squareAverage (F ∘ Prod.swap) := by
  apply intervalIntegral_intervalIntegral_swap
  apply (hf.continuousOn.integrableOn_compact (isCompact_uIcc.prod isCompact_uIcc)).mono_set
  exact prod_mono uIoc_subset_uIcc uIoc_subset_uIcc

private theorem weighted_snd (a : ℝ) {F Fy : Point → ℂ} (hF : Continuous F)
    (hFy : Continuous Fy) (hd : ∀ x y, HasDerivAt (fun t => F (x, t)) (Fy (x, y)) y) :
    squareAverage (fun p => mode a p.2 * F p) = modeMean a * squareAverage F -
      squareAverage (fun p => centeredPrimitive a p.2 * Fy p) := by
  change unitAverage (fun x => unitAverage (fun y => mode a y * F (x, y))) = _
  simp_rw [average_mode_mul a (hd _) (hFy.comp (continuous_const.prodMk continuous_id))]
  rw [average_sub (F := fun x => modeMean a * unitAverage fun y => F (x, y))
    (G := fun x => unitAverage fun y => centeredPrimitive a y * Fy (x, y))
    (continuous_const.mul (continuous_inner hF))
    (continuous_inner (((continuous_centeredPrimitive a).comp continuous_snd).mul hFy)),
    average_const_mul]
  rfl

private theorem weighted_fst (a : ℝ) {F Fx : Point → ℂ} (hF : Continuous F)
    (hFx : Continuous Fx) (hd : ∀ x y, HasDerivAt (fun t => F (t, y)) (Fx (x, y)) x) :
    squareAverage (fun p => mode a p.1 * F p) = modeMean a * squareAverage F -
      squareAverage (fun p => centeredPrimitive a p.1 * Fx p) := by
  rw [squareAverage_swap (F := fun p => mode a p.1 * F p)
    (((continuous_mode a).comp continuous_fst).mul hF), squareAverage_swap hF,
    squareAverage_swap (F := fun p => centeredPrimitive a p.1 * Fx p)
    (((continuous_centeredPrimitive a).comp
      continuous_fst).mul hFx)]
  exact weighted_snd a (hF.comp continuous_swap) (hFx.comp continuous_swap) fun x y => hd y x

/-- The four terms of the tensorized square identity, including the positive mixed term. -/
theorem square_mode_average (a b : ℝ) {F Fx Fy Fxy : Point → ℂ}
    (hF : Continuous F) (hx : Continuous Fx) (hy : Continuous Fy) (hxy : Continuous Fxy)
    (h₁ : ∀ x y, HasDerivAt (fun t => F (t, y)) (Fx (x, y)) x)
    (h₂ : ∀ x y, HasDerivAt (fun t => F (x, t)) (Fy (x, y)) y)
    (h₃ : ∀ x y, HasDerivAt (fun t => Fx (x, t)) (Fxy (x, y)) y) :
    squareAverage (fun p => mode a p.1 * (mode b p.2 * F p)) =
      modeMean a * modeMean b * squareAverage F -
      modeMean b * squareAverage (fun p => centeredPrimitive a p.1 * Fx p) -
      modeMean a * squareAverage (fun p => centeredPrimitive b p.2 * Fy p) +
      squareAverage (fun p => centeredPrimitive a p.1 * centeredPrimitive b p.2 * Fxy p) := by
  have hm : Continuous (fun p : Point => mode b p.2) := (continuous_mode b).comp continuous_snd
  have hp : Continuous (fun p : Point => centeredPrimitive a p.1) :=
    (continuous_centeredPrimitive a).comp continuous_fst
  rw [weighted_fst a (F := fun p => mode b p.2 * F p) (Fx := fun p => mode b p.2 * Fx p)
    (hm.mul hF) (hm.mul hx) (fun x y => (h₁ x y).const_mul (mode b y)),
    weighted_snd b hF hy h₂]
  simp_rw [mul_left_comm (centeredPrimitive a _) (mode b _) _]
  rw [weighted_snd b (F := fun p => centeredPrimitive a p.1 * Fx p)
    (Fy := fun p => centeredPrimitive a p.1 * Fxy p) (hp.mul hx) (hp.mul hxy)
    (fun x y => (h₃ x y).const_mul
    (centeredPrimitive a x))]
  simp_rw [mul_left_comm (centeredPrimitive b _) (centeredPrimitive a _) _, ← mul_assoc]
  ring

/-- Cancellation on a shifted unit interval, uniform in the position of the cut grid. -/
theorem shifted_mode_bound {n : ℤ} (hn : n ≠ 0) (t : ℝ) {F F' : ℝ → ℂ}
    (hd : ∀ x, HasDerivAt F (F' x) x) (hc : Continuous F') :
    ‖∫ x in t..t + 1, F x * mode n x‖ ≤
      1 / (Real.pi * |(n : ℝ)|) * ∫ x in t..t + 1, ‖F' x‖ := by
  have hh : (n : ℝ) ≠ 0 := by exact_mod_cast hn
  let P (u : ℝ) := ∫ x in t..u, mode n x
  have hp (u : ℝ) : HasDerivAt P (mode n u) u :=
    intervalIntegral.integral_hasDerivAt_right ((continuous_mode n).intervalIntegrable ..)
      (continuous_mode n).aestronglyMeasurable.stronglyMeasurableAtFilter
      (continuous_mode n).continuousAt
  have hP := continuous_iff_continuousAt.mpr fun u => (hp u).continuousAt
  have hz : P (t + 1) = 0 := by
    rw [show P (t + 1) = _ from integral_mode_eq hh t (t + 1)]
    simp [mode, mul_add, gridPhase_add, gridPhase_intCast]
  have he := intervalIntegral.integral_mul_deriv_eq_deriv_mul (a := t) (b := t + 1)
    (fun x _ => hd x) (fun x _ => hp x) (hc.intervalIntegrable ..)
    ((continuous_mode n).intervalIntegrable ..)
  simp only [he, hz, show P t = 0 by simp [P], mul_zero, sub_zero, zero_sub, norm_neg]
  let B := 1 / (Real.pi * |(n : ℝ)|)
  rw [← intervalIntegral.integral_const_mul]
  apply (intervalIntegral.norm_integral_le_integral_norm (by linarith : t ≤ t + 1)).trans
  apply intervalIntegral.integral_mono_on (by linarith) ((hc.mul hP).norm.intervalIntegrable ..)
    ((continuous_const.mul hc.norm).intervalIntegrable ..)
  intro x _
  change ‖F' x * P x‖ ≤ B * ‖F' x‖
  rw [norm_mul, mul_comm B]
  exact mul_le_mul_of_nonneg_left (norm_integral_mode_le hh t x) (norm_nonneg _)

end SquarePacking.Fourier
