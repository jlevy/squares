module

public import PhaseIII.MacroBalance
public import Mathlib.Analysis.Calculus.ParametricIntegral

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

noncomputable def slicePoint (b : Bool) (x y : ℝ) : ℂ :=
  x • axisVector b + y • axisVector (!b)

theorem slicePoint_coordinates (b : Bool) (x y : ℝ) :
    slicePoint b x y=if b then (⟨x,y⟩:ℂ) else ⟨y,x⟩ := by
  cases b <;> apply Complex.ext <;> simp [slicePoint,axisVector,Complex.real_smul]

theorem slicePoint_derivative (b : Bool) (y x : ℝ) : HasDerivAt (fun r => slicePoint b r y) (axisVector b) x := by
  simpa [slicePoint] using ((hasDerivAt_id' x).smul_const (axisVector b)).add_const (y • axisVector (!b))

theorem smooth_source (K f : ℂ→ℂ) (Z : ℂ) : smooth K f Z=∫ x, K (Z-x)*f x := by
  let g := fun x => K (Z-x)*f x
  have e (t : ℂ) : K t*f (Z-t)=g (Z-t) := by simp [g]
  simp only [smooth,e,integral_sub_left_eq_self g volume Z]; rfl

theorem smooth_continuous (K f : ℂ→ℂ) (ck : Continuous K) (mf : Measurable f) (fi : Integrable f)
    {B : ℝ} (bd : ∀ x, ‖K x‖≤B) : Continuous (smooth K f) := by
  simp_rw [funext (smooth_source K f)]
  apply continuous_of_dominated (bound:=fun x => B*‖f x‖)
  · exact fun Z => ((ck.comp (by fun_prop : Continuous (fun x : ℂ => Z-x))).measurable.mul mf).aestronglyMeasurable
  · exact fun Z => Filter.Eventually.of_forall fun x => (norm_mul _ _).le.trans (mul_le_mul_of_nonneg_right (bd _) (norm_nonneg _))
  · exact fi.norm.const_mul B
  · exact Filter.Eventually.of_forall fun x => (ck.comp (by fun_prop : Continuous (fun Z : ℂ => Z-x))).mul continuous_const

/-- The first-order terms in the weak balances are actual axial
derivatives of the smoothed mode, on each individual line. -/
theorem smooth_slice_derivative (J : KernelJet) (f : ℂ→ℂ) (mf : Measurable f) (fi : Integrable f)
    (support : HasCompactSupport J.value) (b : Bool) (y x : ℝ) :
    HasDerivAt (fun r => smooth J.value f (slicePoint b r y))
      (smooth (kernelSlope J.gradient b) f (slicePoint b x y)) x := by
  have egrad : J.gradient = fderiv ℝ J.value := funext (fun z => (J.diff z).fderiv.symm)
  obtain ⟨B,bb⟩ := support.exists_bound_of_continuous J.cont
  obtain ⟨D,dd⟩ := (support.fderiv ℝ).exists_bound_of_continuous (egrad ▸ J.cont₁)
  let F := fun r (z : ℂ) => J.value (slicePoint b r y-z)*f z
  let G := fun r (z : ℂ) => kernelSlope J.gradient b (slicePoint b r y-z)*f z
  have fd (r : ℝ) (z : ℂ) : HasDerivAt (fun s => F s z) (G r z) r :=
    ((J.diff _).comp_hasDerivAt r ((slicePoint_derivative b y r).sub_const z)).mul_const (f z)
  have fm (r : ℝ) : Measurable (F r) := (J.cont.measurable.comp (measurable_const.sub measurable_id)).mul mf
  have gm (r : ℝ) : Measurable (G r) := ((J.cont₁.clm_apply continuous_const).measurable.comp (measurable_const.sub measurable_id)).mul mf
  have mag (r : ℝ) (z : ℂ) : ‖G r z‖≤D*‖f z‖ := by
    have one : ‖axisVector b‖=1 := by cases b <;> simp [axisVector]
    have g := (J.gradient (slicePoint b r y-z)).le_opNorm (axisVector b)
    rw [one,mul_one] at g
    have bd : ‖kernelSlope J.gradient b (slicePoint b r y-z)‖≤D := g.trans (egrad ▸ dd _)
    exact (norm_mul _ _).le.trans (mul_le_mul_of_nonneg_right bd (norm_nonneg _))
  have iF : Integrable (F x) := (fi.norm.const_mul B).mono' (fm x).aestronglyMeasurable (Filter.Eventually.of_forall fun z =>
    (norm_mul _ _).le.trans (mul_le_mul_of_nonneg_right (bb _) (norm_nonneg _)))
  have h := hasDerivAt_integral_of_dominated_loc_of_deriv_le (F:=F) (F':=G) (x₀:=x) (s := Set.univ) Filter.univ_mem
    (Filter.Eventually.of_forall fun r => (fm r).aestronglyMeasurable) iF (gm x).aestronglyMeasurable
    (Filter.Eventually.of_forall fun z r _ => mag r z) (fi.norm.const_mul D) (Filter.Eventually.of_forall fun z r _ => fd r z)
  simp_rw [smooth_source]
  exact h.2

end PackingPhaseIII
