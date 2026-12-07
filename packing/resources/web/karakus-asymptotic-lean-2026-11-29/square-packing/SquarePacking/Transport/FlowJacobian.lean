module

public import SquarePacking.Transport.TransverseFlow
import Mathlib.Analysis.Calculus.Deriv.Prod
import Mathlib.Analysis.Calculus.Deriv.Slope
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.MeasureTheory.Integral.DominatedConvergence
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus

/-! # The transverse Jacobian of the transport flow

The difference of two trajectories solves a scalar linear equation with
coefficient equal to the mean transverse derivative between the trajectories.
As the two labels coalesce, this gives the derivative of the section map.
-/

@[expose] public section
noncomputable section

open Set Filter Function MeasureTheory
open scoped Topology

namespace SquarePacking

/-- Spatial derivative of a scalar velocity in space-time coordinates $(x,t)$. -/
def transverseDerivative (b : Point → ℝ) (p : Point) : ℝ := fderiv ℝ b p (1, 0)

theorem continuous_transverseDerivative {b : Point → ℝ} (hb : ContDiff ℝ 1 b) :
    Continuous (transverseDerivative b) :=
  (hb.continuous_fderiv one_ne_zero).clm_apply continuous_const

private def secantRate (b : Point → ℝ) (t x z : ℝ) : ℝ :=
  ∫ r in 0..1, transverseDerivative b (x + r * (z - x), t)

private theorem continuous_secantRate {b : Point → ℝ} (hb : ContDiff ℝ 1 b) :
    Continuous (fun q : ℝ × ℝ × ℝ => secantRate b q.1 q.2.1 q.2.2) := by
  apply intervalIntegral.continuous_parametric_intervalIntegral_of_continuous'
    (f := fun (q : ℝ × ℝ × ℝ) r => transverseDerivative b (q.2.1 + r * (q.2.2 - q.2.1), q.1))
  exact (continuous_transverseDerivative hb).comp (by fun_prop)

@[simp] private theorem secantRate_same (b : Point → ℝ) (t x : ℝ) :
    secantRate b t x x = transverseDerivative b (x, t) := by simp [secantRate]

private theorem secantRate_mul_sub {b : Point → ℝ} (hb : ContDiff ℝ 1 b) (t x z : ℝ) :
    secantRate b t x z * (z - x) = b (z, t) - b (x, t) := by
  let s (r : ℝ) : Point := (x + r * (z - x), t)
  have ds (r : ℝ) : HasDerivAt s (z - x, 0) r := by
    simpa [s] using (((hasDerivAt_id' r).mul_const (z - x)).const_add x).prodMk
      (hasDerivAt_const r t)
  have hd (r : ℝ) : HasDerivAt (b ∘ s) (transverseDerivative b (s r) * (z - x)) r := by
    have h := (hb.differentiable one_ne_zero (s r)).hasFDerivAt.comp_hasDerivAt r (ds r)
    have he : (z - x, (0 : ℝ)) = (z - x) • ((1, 0) : Point) := by simp
    rwa [he, map_smul, smul_eq_mul, mul_comm] at h
  rw [secantRate, ← intervalIntegral.integral_mul_const]
  have hc := ((continuous_transverseDerivative hb).comp (show Continuous s by dsimp [s]; fun_prop)
    ).mul_const (z - x)
  simpa [s, Function.comp_def] using intervalIntegral.integral_eq_sub_of_hasDerivAt
    (fun r _ => hd r) (hc.intervalIntegrable (μ := volume) 0 1)

private theorem scalar_variation {u a : ℝ → ℝ} (ha : Continuous a)
    (hu : ∀ s, HasDerivAt u (a s * u s) s) (t₀ t : ℝ) :
    u t = u t₀ * Real.exp (∫ s in t₀..t, a s) := by
  let P (s : ℝ) := ∫ r in t₀..s, a r
  have hP (s : ℝ) : HasDerivAt P (a s) s := intervalIntegral.integral_hasDerivAt_right
    (ha.intervalIntegrable ..) ha.aestronglyMeasurable.stronglyMeasurableAtFilter ha.continuousAt
  have hR (s : ℝ) : HasDerivAt (fun r => u r * Real.exp (-P r)) 0 s := by
    convert (hu s).mul ((hP s).neg.exp) using 1
    ring
  have he := is_const_of_deriv_eq_zero (fun s => (hR s).differentiableAt)
    (fun s => (hR s).deriv) t t₀
  simpa [P, Real.exp_neg, ← div_eq_mul_inv, div_eq_iff (Real.exp_ne_zero _)] using he

namespace TransverseFlow

variable {b : Point → ℝ} {t₀ : ℝ} (F : TransverseFlow b t₀)

/-- Jacobian of the section map from the initial label to physical position. -/
def jacobian (t l : ℝ) : ℝ :=
  Real.exp (∫ s in t₀..t, transverseDerivative b (F.position s l, s))

@[simp] theorem jacobian_initial (l : ℝ) : F.jacobian t₀ l = 1 := by simp [jacobian]

theorem jacobian_pos (t l : ℝ) : 0 < F.jacobian t l := Real.exp_pos _

private def secantIntegral (t l k : ℝ) : ℝ :=
  ∫ s in t₀..t, secantRate b s (F.position s l) (F.position s k)

private theorem continuous_secantIntegral (hb : ContDiff ℝ 1 b) :
    Continuous (fun q : ℝ × ℝ × ℝ => F.secantIntegral q.1 q.2.1 q.2.2) := by
  apply intervalIntegral.continuous_parametric_intervalIntegral_of_continuous
    (f := fun (q : ℝ × ℝ × ℝ) s => secantRate b s (F.position s q.2.1) (F.position s q.2.2))
    (s := Prod.fst)
  · exact (continuous_secantRate hb).comp (continuous_snd.prodMk
      ((F.continuous_position.comp (continuous_snd.prodMk (continuous_snd.comp continuous_fst).fst)
        ).prodMk (F.continuous_position.comp
          (continuous_snd.prodMk (continuous_snd.comp continuous_fst).snd))))
  · exact continuous_fst

private theorem difference_eq (hb : ContDiff ℝ 1 b) (t l k : ℝ) :
    F.position t k - F.position t l = (k - l) * Real.exp (F.secantIntegral t l k) := by
  let a (s : ℝ) := secantRate b s (F.position s l) (F.position s k)
  have ha : Continuous a := (continuous_secantRate hb).comp (continuous_id.prodMk
    ((F.continuous_trajectory l).prodMk (F.continuous_trajectory k)))
  have hu (s : ℝ) : HasDerivAt (fun r => F.position r k - F.position r l)
      (a s * (F.position s k - F.position s l)) s := by
    rw [show a s * _ = _ from secantRate_mul_sub hb s (F.position s l) (F.position s k)]
    exact (F.velocity s k).sub (F.velocity s l)
  simpa only [F.initial, secantIntegral, a] using scalar_variation ha hu t₀ t

theorem hasDerivAt_position (hb : ContDiff ℝ 1 b) (t l : ℝ) :
    HasDerivAt (F.position t) (F.jacobian t l) l := by
  rw [hasDerivAt_iff_tendsto_slope]
  have hc : Continuous fun k => Real.exp (F.secantIntegral t l k) :=
    ((F.continuous_secantIntegral hb).comp
      (continuous_const.prodMk (continuous_const.prodMk continuous_id))).rexp
  have ht : Tendsto (fun k => Real.exp (F.secantIntegral t l k)) (𝓝[≠] l)
      (𝓝 (F.jacobian t l)) := by
    have he : Real.exp (F.secantIntegral t l l) = F.jacobian t l := by
      simp only [secantIntegral, secantRate_same, jacobian]
    rw [← he]
    exact (hc.tendsto l).mono_left nhdsWithin_le_nhds
  apply ht.congr'
  filter_upwards [self_mem_nhdsWithin] with k hk
  change k ≠ l at hk
  rw [slope_def_field, F.difference_eq hb]
  exact (mul_div_cancel_left₀ _ (sub_ne_zero.mpr hk)).symm

theorem continuous_jacobian (hb : ContDiff ℝ 1 b) : Continuous (uncurry F.jacobian) := by
  change Continuous fun q : Point => F.jacobian q.1 q.2
  have h := ((F.continuous_secantIntegral hb).comp
    (continuous_fst.prodMk (continuous_snd.prodMk continuous_snd))).rexp
  simpa only [Function.comp_def, secantIntegral, secantRate_same, uncurry, jacobian] using h

theorem hasDerivAt_jacobian_time (hb : ContDiff ℝ 1 b) (t l : ℝ) :
    HasDerivAt (fun s => F.jacobian s l)
      (transverseDerivative b (F.position t l, t) * F.jacobian t l) t := by
  have hc := (continuous_transverseDerivative hb).comp
    ((F.continuous_trajectory l).prodMk continuous_id)
  simpa only [jacobian, mul_comm, Function.comp_apply, id_eq] using
    (intervalIntegral.integral_hasDerivAt_right (hc.intervalIntegrable (μ := volume) t₀ t)
      hc.aestronglyMeasurable.stronglyMeasurableAtFilter hc.continuousAt).exp

end TransverseFlow
end SquarePacking
