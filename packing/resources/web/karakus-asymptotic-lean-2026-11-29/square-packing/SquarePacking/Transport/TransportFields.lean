module

public import SquarePacking.Geometry.OrientationGradient
import Mathlib.Analysis.Calculus.ContDiff.Deriv
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Tactic.Linarith

/-! # Smooth saturation of the transport fields

The primitive of a bump with values in $[0,1]$ has slope at most one at
every scale. The same saturation can be used for signed slopes and for
nonnegative inclinations.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ContDiff Interval

namespace SquarePacking

def saturationBump : ContDiffBump (0 : ℝ) := ⟨1, 2, by norm_num, by norm_num⟩

/-- Identity on $[-r,r]$ and constant on each of the two tails beyond $2r$. -/
def smoothSaturation (r x : ℝ) : ℝ := ∫ t in 0..x, saturationBump (t / r)

private theorem continuous_saturationBump (r : ℝ) : Continuous fun t => saturationBump (t / r) :=
  saturationBump.continuous.comp (continuous_id.div_const r)

theorem hasDerivAt_smoothSaturation (r x : ℝ) :
    HasDerivAt (smoothSaturation r) (saturationBump (x / r)) x := by
  have hc := continuous_saturationBump r
  exact intervalIntegral.integral_hasDerivAt_right (hc.intervalIntegrable ..)
    hc.aestronglyMeasurable.stronglyMeasurableAtFilter hc.continuousAt

theorem contDiff_smoothSaturation (r : ℝ) : ContDiff ℝ ∞ (smoothSaturation r) := by
  refine contDiff_infty_iff_deriv.mpr ⟨fun x => (hasDerivAt_smoothSaturation r x).differentiableAt,
    ?_⟩
  rw [funext fun x => (hasDerivAt_smoothSaturation r x).deriv]
  exact saturationBump.contDiff.comp (contDiff_id.div_const r)

@[simp] theorem smoothSaturation_zero (r : ℝ) : smoothSaturation r 0 = 0 := by
  simp [smoothSaturation]

theorem smoothSaturation_eq_self {r x : ℝ} (hr : 0 < r) (hx : |x| ≤ r) :
    smoothSaturation r x = x := by
  have hi : EqOn (fun t => saturationBump (t / r)) (fun _ => (1 : ℝ)) (uIcc 0 x) := by
    intro t ht
    apply saturationBump.one_of_mem_closedBall
    change dist (t / r) 0 ≤ 1
    rw [Real.dist_0_eq_abs, abs_div, abs_of_pos hr, div_le_iff₀ hr, one_mul, abs_le]
    exact uIcc_subset_Icc ⟨by linarith, hr.le⟩ (abs_le.mp hx) ht
  rw [smoothSaturation, intervalIntegral.integral_congr hi, intervalIntegral.integral_const]
  simp

theorem abs_smoothSaturation_le_self (r x : ℝ) : |smoothSaturation r x| ≤ |x| := by
  simpa [smoothSaturation, Real.norm_eq_abs] using
    (intervalIntegral.norm_integral_le_of_norm_le_const (a := 0) (b := x) (C := 1)
      (f := fun t => saturationBump (t / r)) fun t _ => by
        rw [Real.norm_eq_abs, abs_of_nonneg saturationBump.nonneg]; exact saturationBump.le_one)

theorem smoothSaturation_nonneg (r : ℝ) {x : ℝ} (hx : 0 ≤ x) : 0 ≤ smoothSaturation r x :=
  intervalIntegral.integral_nonneg hx fun _ _ => saturationBump.nonneg

theorem abs_smoothSaturation_le {r : ℝ} (hr : 0 < r) (x : ℝ) :
    |smoothSaturation r x| ≤ 2 * r := by
  have outer {a : ℝ} (ha : ∀ t ∈ uIcc a x, 2 * r ≤ |t|) :
      smoothSaturation r x = smoothSaturation r a := by
    let f (t : ℝ) := saturationBump (t / r)
    have hc := continuous_saturationBump r
    have hz : EqOn f (fun _ => (0 : ℝ)) (uIcc a x) := by
      intro t ht
      apply saturationBump.zero_of_le_dist
      change 2 ≤ dist (t / r) 0
      rw [Real.dist_0_eq_abs, abs_div, abs_of_pos hr, le_div_iff₀ hr]
      exact ha t ht
    have h := intervalIntegral.integral_add_adjacent_intervals
      (hc.intervalIntegrable (μ := volume) 0 a) (hc.intervalIntegrable a x)
    change (∫ t in 0..a, f t) + (∫ t in a..x, f t) = ∫ t in 0..x, f t at h
    simpa [smoothSaturation, f, intervalIntegral.integral_congr hz] using h.symm
  by_cases hx : |x| ≤ 2 * r
  · exact (abs_smoothSaturation_le_self r x).trans hx
  rcases lt_or_ge x 0 with hn | hp
  · rw [abs_of_neg hn] at hx
    rw [outer (a := -(2 * r)) (fun t ht => by
      rw [uIcc_of_ge (by linarith : x ≤ -(2 * r))] at ht
      linarith [neg_abs_le t, ht.2])]
    simpa [abs_of_pos hr] using abs_smoothSaturation_le_self r (-(2 * r))
  · rw [abs_of_nonneg hp] at hx
    rw [outer (a := 2 * r) (fun t ht =>
      (uIcc_of_le (le_of_not_ge hx) ▸ ht).1.trans (le_abs_self t))]
    simpa [abs_of_pos hr] using abs_smoothSaturation_le_self r (2 * r)

theorem fderiv_smoothSaturation_comp {f : Point → ℝ} {p : Point} (hf : DifferentiableAt ℝ f p)
    (r : ℝ) : fderiv ℝ (smoothSaturation r ∘ f) p =
      saturationBump (f p / r) • fderiv ℝ f p := by
  exact ((hasDerivAt_smoothSaturation r (f p)).comp_hasFDerivAt p hf.hasFDerivAt).fderiv

/-- The signed transport slope at saturation scale $r=K'τ$. -/
def transportSlope {ι : Type*} (tile : ι → UnitSquare) (r : ℝ) : Point → ℝ :=
  smoothSaturation r ∘ averagedSlope tile

theorem contDiff_transportSlope {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) (r : ℝ) :
    ContDiff ℝ ∞ (transportSlope tile r) :=
  (contDiff_smoothSaturation r).comp (contDiff_averagedSlope tile hd)

theorem norm_fderiv_transportSlope_le {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) (r : ℝ) (p : Point) :
    ‖fderiv ℝ (transportSlope tile r) p‖ ≤ ‖fderiv ℝ (averagedSlope tile) p‖ := by
  rw [transportSlope, fderiv_smoothSaturation_comp
    ((contDiff_averagedSlope tile hd).differentiable (by simp) p), norm_smul, Real.norm_eq_abs,
    abs_of_nonneg saturationBump.nonneg]
  exact mul_le_of_le_one_left (norm_nonneg _) saturationBump.le_one

/-- Twice the capped secant excess used in the phase prediction, with $r=Kτ$. -/
def transportSecant {ι : Type*} (tile : ι → UnitSquare) (r : ℝ) (p : Point) : ℝ :=
  2 * ((Real.cos (smoothSaturation r (averagedInclination tile p)))⁻¹ - 1)

private theorem cos_saturation_pos {r : ℝ} (hr : 0 < r) (hsmall : 2 * r < Real.pi / 2) (x : ℝ) :
    0 < Real.cos (smoothSaturation r x) := by
  obtain ⟨hl, hu⟩ := abs_lt.mp ((abs_smoothSaturation_le hr x).trans_lt hsmall)
  exact Real.cos_pos_of_mem_Ioo ⟨hl, hu⟩

theorem contDiff_transportSecant {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    {r : ℝ} (hr : 0 < r) (hsmall : 2 * r < Real.pi / 2) :
    ContDiff ℝ ∞ (transportSecant tile r) := by
  apply contDiff_const.mul
  apply ContDiff.sub _ contDiff_const
  exact (((contDiff_smoothSaturation r).comp (contDiff_averagedInclination tile hd)).cos).inv
    fun p => (cos_saturation_pos hr hsmall _).ne'

theorem transportSecant_nonneg {ι : Type*} (tile : ι → UnitSquare) {r : ℝ}
    (hr : 0 < r) (hsmall : 2 * r < Real.pi / 2) (p : Point) : 0 ≤ transportSecant tile r p := by
  exact mul_nonneg (by norm_num : (0 : ℝ) ≤ 2) (sub_nonneg.mpr
    ((one_le_inv₀ (cos_saturation_pos hr hsmall _)).mpr (Real.cos_le_one _)))

end SquarePacking
