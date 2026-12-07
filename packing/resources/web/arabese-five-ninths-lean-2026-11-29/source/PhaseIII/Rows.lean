module

public import Audit

@[expose] public section

open Complex MeasureTheory Set
open scoped BigOperators

namespace PackingPhaseIII

/-- Residual mass along one partitioned line. k includes the frequency multiplier.
All functions can vary from one row to the next. -/
noncomputable def rowCost (n : ℕ) (t k : ℕ → ℝ) (u du : ℝ → ℂ) :=
  ∑ i ∈ Finset.range n, ∫ x in t i..t (i+1), ‖du x + (k i : ℂ)*I*u x‖

theorem transport_interior (n : ℕ) (t k : ℕ → ℝ) (ht : Monotone t)
    (u du : ℝ → ℂ) (hd : ∀ x, HasDerivAt u (du x) x) (hc : Continuous du)
    {x : ℝ} (hx : x ∈ Icc (t 0) (t n)) :
    ‖u (t 0)‖-‖u x‖ ≤ rowCost n t k u du := by
  let v := fun i => min (t i) x
  have hv : Monotone v := fun _ _ h => min_le_min (ht h) le_rfl
  have H := PackingAudit.transport_row v k hv u du hd hc n
  have h0 : v 0 = t 0 := min_eq_left hx.1
  have hn : v n = x := min_eq_right hx.2
  rw [h0, hn] at H
  apply H.trans
  apply Finset.sum_le_sum
  intro i _
  have hu : Continuous u := continuous_iff_continuousAt.mpr fun z => (hd z).continuousAt
  have integ : IntervalIntegrable (fun z => ‖du z + (k i : ℂ)*I*u z‖) volume (t i) (t (i+1)) :=
    (hc.add (continuous_const.mul hu)).norm.intervalIntegrable _ _
  have hstep := ht (Nat.le_succ i)
  by_cases hix : t i ≤ x
  · rw [show v i=t i from min_eq_left hix]
    exact intervalIntegral.integral_mono_interval le_rfl (le_min hstep hix) (min_le_left _ _)
      (Filter.Eventually.of_forall fun _ => norm_nonneg _) integ
  · have hxi := (le_of_not_ge hix)
    rw [show v i=x from min_eq_right hxi, show v (i+1)=x from min_eq_right (hxi.trans hstep)]
    simpa using intervalIntegral.integral_nonneg hstep (fun _ _ => norm_nonneg _)

/-- Both physical wall phases enter through their actual complex difference.
A coefficient bound is needed only on the rows on which this estimate is integrated. -/
theorem endpoint_cost (n : ℕ) (t k : ℕ → ℝ) (ht : Monotone t)
    (u du : ℝ → ℂ) (hd : ∀ x, HasDerivAt u (du x) x) (hc : Continuous du)
    (hu : ∀ x, ‖u x‖ ≤ 1) :
    ‖u (t n)-u (t 0)‖ ≤ rowCost n t k u du +
      ∑ i ∈ Finset.range n, (t (i+1)-t i)*|k i| := by
  have hcu : Continuous u := continuous_iff_continuousAt.mpr fun z => (hd z).continuousAt
  rw [rowCost, ← Finset.sum_add_distrib, ← dist_eq_norm, dist_comm]
  apply dist_le_range_sum_of_dist_le (f := fun i => u (t i))
  intro i _
  have step := ht (Nat.le_succ i)
  rw [dist_comm, dist_eq_norm, ← intervalIntegral.integral_eq_sub_of_hasDerivAt
    (fun x _ => hd x) (hc.intervalIntegrable _ _)]
  have ci : Continuous (fun x => ‖du x + (k i : ℂ)*I*u x‖) :=
    (hc.add (continuous_const.mul hcu)).norm
  have maj : ∀ x, ‖du x‖ ≤ ‖du x + (k i : ℂ)*I*u x‖ + |k i| := by
    intro x
    have H := norm_sub_le (du x + (k i : ℂ)*I*u x) ((k i : ℂ)*I*u x)
    rw [add_sub_cancel_right, norm_mul, norm_mul, Complex.norm_I, mul_one,
      Complex.norm_real, Real.norm_eq_abs] at H
    linarith [mul_le_of_le_one_right (abs_nonneg (k i)) (hu x)]
  refine (intervalIntegral.norm_integral_le_integral_norm step).trans ?_
  have hm := intervalIntegral.integral_mono_on (μ := volume) step (hc.norm.intervalIntegrable _ _)
    ((ci.add continuous_const).intervalIntegrable _ _) (fun x _ => maj x)
  simp only [Pi.add_apply] at hm
  rw [intervalIntegral.integral_add (ci.intervalIntegrable _ _)
    (continuous_const.intervalIntegrable _ _), intervalIntegral.integral_const, smul_eq_mul] at hm
  exact hm

end PackingPhaseIII
