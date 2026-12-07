module

public import Audit

@[expose] public section

open Complex MeasureTheory Set
open scoped BigOperators

namespace PackingPhaseIII

/-- Fubini estimate for a translated majorant along a segment. The ambient
measure is planar Lebesgue measure; all translates have the same L¹ cost. -/
private theorem segment_cost (H : ℂ → ℝ) (hi : Integrable H) (hc : Continuous H)
    (hn : ∀ z, 0 ≤ H z) (v : ℂ) (F : ℂ → ℝ → ℂ)
    (bound : ∀ z t, t ∈ Icc (0:ℝ) 1 → ‖F z t‖ ≤ H (z+t • v)) :
    (∫ z : ℂ, ‖∫ t in (0:ℝ)..1, F z t‖) ≤ ∫ z, H z := by
  let ν : Measure ℝ := volume.restrict (Ioc 0 1)
  letI : IsFiniteMeasure ν := MeasureTheory.isFiniteMeasure_restrict.mpr measure_Ioc_lt_top.ne
  let G := fun (z : ℂ) (t : ℝ) => H (z+t • v)
  have cg : Continuous (fun p : ℂ × ℝ => G p.1 p.2) := hc.comp (by fun_prop)
  have trans (t : ℝ) : (∫ z, G z t) = ∫ z, H z := by
    simpa [G] using integral_sub_right_eq_self H (-(t • v))
  have pg : Integrable (fun p : ℂ × ℝ => G p.1 p.2) (volume.prod ν) := by
    apply (integrable_prod_iff' cg.aestronglyMeasurable).mpr
    constructor
    · exact Filter.Eventually.of_forall fun t => by simpa [G] using hi.comp_sub_right (-(t • v))
    · simp only [Real.norm_eq_abs, abs_of_nonneg (hn _), G]
      change Integrable (fun t => ∫ z, G z t) ν
      simp_rw [trans]
      exact integrable_const _
  have leval (z : ℂ) : ‖∫ t in (0:ℝ)..1, F z t‖ ≤ ∫ t, G z t ∂ν := by
    rw [intervalIntegral.integral_of_le zero_le_one]
    refine (norm_integral_le_integral_norm _).trans ?_
    apply integral_mono_of_nonneg (Filter.Eventually.of_forall fun _ => norm_nonneg _)
      ((hc.comp (by fun_prop : Continuous (fun t : ℝ => z+t • v))).continuousOn.integrableOn_compact
        isCompact_Icc |>.mono_set Ioc_subset_Icc_self)
    exact (ae_restrict_iff' measurableSet_Ioc).mpr (Filter.Eventually.of_forall fun t ht =>
      bound z t ⟨ht.1.le, ht.2⟩)
  have m := integral_mono_of_nonneg (Filter.Eventually.of_forall fun z => norm_nonneg _)
    pg.integral_prod_left (Filter.Eventually.of_forall leval)
  rw [integral_integral_swap pg] at m
  simp_rw [trans] at m
  simpa [ν, measureReal_def, Real.volume_Ioc] using m

private theorem path_deriv (z v : ℂ) (t : ℝ) :
    HasDerivAt (fun s : ℝ => z+s • v) v t := by
  simpa using ((hasDerivAt_id' t).smul_const v).const_add z

/-- First-order translation bound for an actual differentiable kernel. -/
theorem translated_first (K : ℂ → ℂ) (A : ℂ → ℂ →L[ℝ] ℂ)
    (hk : ∀ z, HasFDerivAt K (A z) z) (ca : Continuous A) (ia : Integrable (fun z => ‖A z‖))
    (v : ℂ) :
    (∫ z : ℂ, ‖K (z+v)-K z‖) ≤ ‖v‖ * ∫ z, ‖A z‖ := by
  let F := fun (z : ℂ) (t : ℝ) => A (z+t • v) v
  have cf (z : ℂ) : Continuous (F z) := (ca.comp (by fun_prop)).clm_apply continuous_const
  have eq (z : ℂ) : K (z+v)-K z = ∫ t in (0:ℝ)..1, F z t := by
    have h := intervalIntegral.integral_eq_sub_of_hasDerivAt (f := fun t : ℝ => K (z+t • v))
      (fun t _ => (hk _).comp_hasDerivAt t (path_deriv z v t)) ((cf z).intervalIntegrable 0 1)
    simpa [F] using h.symm
  simp_rw [eq]
  have h := segment_cost (fun z => ‖v‖*‖A z‖) (ia.const_mul _) (continuous_const.mul ca.norm)
    (fun _ => by positivity) v F (fun z t _ => by simpa [F,mul_comm] using (A (z+t • v)).le_opNorm v)
  simpa only [integral_const_mul] using h

/-- Integrated second-order Taylor remainder for every translate, including
kernels crossing the container boundary. The displacement can have any size. -/
theorem translated_second (K : ℂ → ℂ) (A : ℂ → ℂ →L[ℝ] ℂ)
    (B : ℂ → ℂ →L[ℝ] (ℂ →L[ℝ] ℂ))
    (hk : ∀ z, HasFDerivAt K (A z) z) (ha : ∀ z, HasFDerivAt A (B z) z)
    (cb : Continuous B) (ib : Integrable (fun z => ‖B z‖)) (v : ℂ) :
    (∫ z : ℂ, ‖K (z+v)-K z-A z v‖) ≤ ‖v‖^2 * ∫ z, ‖B z‖ := by
  let F := fun (z : ℂ) (t : ℝ) => (1-t) • (B (z+t • v) v v)
  have cf (z : ℂ) : Continuous (F z) := by dsimp [F]; fun_prop
  have eq (z : ℂ) : K (z+v)-K z-A z v = ∫ t in (0:ℝ)..1, F z t := by
    let path := fun t : ℝ => z+t • v
    have dh (t : ℝ) : HasDerivAt (fun r => K (path r)+(1-r) • A (path r) v) (F z t) t := by
      have da := ((ha _).comp_hasDerivAt t (path_deriv z v t)).clm_apply (hasDerivAt_const t v)
      have d := ((hk _).comp_hasDerivAt t (path_deriv z v t)).add
        (((hasDerivAt_const t (1:ℝ)).sub (hasDerivAt_id t)).smul da)
      simpa [path,F,Function.comp_def,sub_eq_add_neg,add_assoc,Pi.add_def,Pi.neg_def,Pi.smul_def] using d
    have h := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => dh t) ((cf z).intervalIntegrable 0 1)
    simpa [path,sub_add_eq_sub_sub] using h.symm
  simp_rw [eq]
  have cn : Continuous (fun z : ℂ => ‖B z‖) := @Continuous.norm ℂ (ℂ →L[ℝ] (ℂ →L[ℝ] ℂ)) _ _ B cb
  have h := segment_cost (fun z => ‖v‖^2*‖B z‖) (ib.const_mul _) (continuous_const.mul cn)
    (fun _ => by positivity) v F (fun z t ht => by
      have h1 := ((B (z+t • v)) v).le_opNorm v
      have h2 := (B (z+t • v)).le_opNorm v
      have hw : |1-t| ≤ 1 := by rw [abs_of_nonneg (sub_nonneg.mpr ht.2)]; linarith [ht.1]
      simp only [F,norm_smul,Real.norm_eq_abs]
      refine (mul_le_of_le_one_left (norm_nonneg _) hw).trans ?_
      nlinarith [mul_le_mul_of_nonneg_right h2 (norm_nonneg v)])
  simpa only [integral_const_mul] using h

end PackingPhaseIII
