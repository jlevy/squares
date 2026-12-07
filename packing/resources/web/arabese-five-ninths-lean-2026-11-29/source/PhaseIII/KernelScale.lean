module

public import PhaseIII.Kernel
public import Mathlib.Analysis.Calculus.Deriv.Support

@[expose] public section

open Complex Set MeasureTheory
open scoped ContDiff Pointwise

namespace PackingPhaseIII

private theorem scale_fderiv {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {f : ℂ→E} {A : ℂ→L[ℝ]E} {c : ℝ} {x : ℂ} (k : ℕ) (h : HasFDerivAt f A (c • x)) :
    HasFDerivAt (fun z : ℂ => c^k • f (c • z)) (c^(k+1) • A) x := by
  have H := (h.comp x ((hasFDerivAt_id x).const_smul c)).const_smul (c^k)
  convert H using 1
  · rfl
  ext z
  simp [pow_succ,smul_smul,Function.comp_def]

theorem kernel_scale_formula {η : ℝ} (h : 0<η) (z : ℂ) :
    productK η z=(η⁻¹)^2 • productK 1 (η⁻¹ • z) := by
  simp [productK,kernel1,Complex.smul_re,Complex.smul_im,smul_eq_mul,Complex.real_smul]
  ring

private theorem size_scale {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E] {η : ℝ} (h : 0<η)
    (a : ℕ) (f : ℂ→E) :
    (∫ z : ℂ, ‖(η⁻¹)^(2+a) • f (η⁻¹ • z)‖)=(η⁻¹)^a*(∫ z, ‖f z‖) := by
  simp only [norm_smul,Real.norm_eq_abs,abs_of_nonneg (pow_nonneg (inv_nonneg.mpr h.le) _),integral_const_mul]
  rw [Measure.integral_comp_smul (volume : Measure ℂ) (fun z => ‖f z‖) η⁻¹,
    Complex.finrank_real_complex,smul_eq_mul,show ((η⁻¹)^2)⁻¹=η^2 by simp,abs_of_nonneg (sq_nonneg _),pow_add]
  field_simp

/-- Exact dependence of both planar derivative norms on the smoothing scale. -/
theorem jet_sizes {η : ℝ} (h : 0<η) :
    (averagingJet h).size₀=1 ∧
    (averagingJet h).size₁=η⁻¹*(averagingJet zero_lt_one).size₁ ∧
    (averagingJet h).size₂=(η⁻¹)^2*(averagingJet zero_lt_one).size₂ := by
  let J := averagingJet zero_lt_one
  let J' := averagingJet h
  let c := η⁻¹
  have val : J'.value=(fun z => c^2 • J.value (c • z)) := funext (kernel_scale_formula h)
  have grad (z : ℂ) : J'.gradient z=c^3 • J.gradient (c • z) := by
    apply (J'.diff z).unique
    rw [val]; exact scale_fderiv 2 (J.diff _)
  have second (z : ℂ) : J'.hessian z=c^4 • J.hessian (c • z) := by
    apply (J'.diff₂ z).unique
    rw [funext grad]; exact scale_fderiv 3 (J.diff₂ _)
  refine ⟨productK_mass h,?_,?_⟩
  · change (∫ z, ‖J'.gradient z‖)=_
    simp_rw [grad]
    change (∫ z : ℂ, ‖(η⁻¹)^3 • J.gradient (η⁻¹ • z)‖) = η⁻¹ * ∫ z, ‖J.gradient z‖
    simpa only [pow_one] using size_scale h 1 J.gradient
  · change (∫ z, ‖J'.hessian z‖)=_
    simp_rw [second]
    exact size_scale h 2 J.hessian

private theorem base1_support : HasCompactSupport (kernel1 1) := by
  apply HasCompactSupport.intro' (isCompact_Icc (a:=(-1:ℝ)) (b:=1)) isClosed_Icc
  intro x hx
  apply kernel1_zero zero_lt_one
  by_contra! hp
  exact hx ⟨(abs_lt.mp hp).1.le,(abs_lt.mp hp).2.le⟩

noncomputable def profileD (x : ℝ) := deriv (kernel1 1) x
noncomputable def profileDD (x : ℝ) := deriv profileD x
noncomputable def kernelD (η x : ℝ) := (η⁻¹)^2 • profileD (η⁻¹*x)
noncomputable def kernelDD (η x : ℝ) := (η⁻¹)^3 • profileDD (η⁻¹*x)

theorem profileD_diff : ContDiff ℝ ∞ profileD := (contDiff_infty_iff_deriv.mp (kernel1_diff 1)).2
theorem profileDD_diff : ContDiff ℝ ∞ profileDD := (contDiff_infty_iff_deriv.mp profileD_diff).2

theorem kernel1_deriv {η : ℝ} (h : 0<η) (x : ℝ) : HasDerivAt (kernel1 η) (kernelD η x) x := by
  have base := ((contDiff_infty_iff_deriv.mp (kernel1_diff 1)).1 (η⁻¹*x)).hasDerivAt
  have chain := (base.scomp x ((hasDerivAt_id' x).const_mul η⁻¹)).const_smul (η⁻¹)
  convert chain using 1
  · funext t; simp [kernel1,Complex.real_smul]
  · simp [kernelD,profileD,smul_smul,Function.comp_def,pow_two,mul_assoc]

theorem kernelD_deriv (η x : ℝ) : HasDerivAt (kernelD η) (kernelDD η x) x := by
  have base := ((contDiff_infty_iff_deriv.mp profileD_diff).1 (η⁻¹*x)).hasDerivAt
  have chain := (base.scomp x ((hasDerivAt_id' x).const_mul η⁻¹)).const_smul ((η⁻¹)^2)
  convert chain using 1
  · rfl
  simp [kernelDD,profileDD,smul_smul,pow_succ,mul_assoc]

theorem oneD_sizes {η : ℝ} (h : 0<η) :
    Integrable (kernel1 η) ∧ Integrable (kernelD η) ∧ Integrable (kernelDD η) ∧
    Continuous (kernelDD η) ∧
    (∫ t, ‖kernelD η t‖)=η⁻¹*(∫ t, ‖profileD t‖) ∧
    (∫ t, ‖kernelDD η t‖)=(η⁻¹)^2*(∫ t, ‖profileDD t‖) := by
  have hD : Integrable profileD := profileD_diff.continuous.integrable_of_hasCompactSupport base1_support.deriv
  have hDD : Integrable profileDD := profileDD_diff.continuous.integrable_of_hasCompactSupport (base1_support.deriv).deriv
  have raw : Integrable (kernel1 1) := (kernel1_diff 1).continuous.integrable_of_hasCompactSupport base1_support
  have eq (x : ℝ) : kernel1 η x=η⁻¹ • kernel1 1 (η⁻¹ • x) := by simp [kernel1,Complex.real_smul]
  have si (f : ℝ→ℂ) (n : ℕ) : (∫ x : ℝ, ‖(η⁻¹)^(n+1) • f (η⁻¹*x)‖)=(η⁻¹)^n*(∫ x, ‖f x‖) := by
    simp only [norm_smul,Real.norm_eq_abs,abs_of_nonneg (pow_nonneg (inv_nonneg.mpr h.le) _),integral_const_mul,
      Measure.integral_comp_inv_mul_left (fun x => ‖f x‖) η,smul_eq_mul,abs_of_pos h,pow_succ]
    field_simp
    rw [abs_of_nonneg (by positivity : 0≤(1/η)^n/η)]
    field_simp
  refine ⟨?_,?_,?_,?_,?_,si profileDD 2⟩
  · rw [funext eq]; exact (raw.comp_smul (inv_ne_zero h.ne')).smul η⁻¹
  · exact (hD.comp_smul (inv_ne_zero h.ne')).smul ((η⁻¹)^2)
  · exact (hDD.comp_smul (inv_ne_zero h.ne')).smul ((η⁻¹)^3)
  · exact (profileDD_diff.continuous.comp (continuous_const (y := η⁻¹) |>.mul continuous_id)).const_smul ((η⁻¹)^3)
  · simpa only [kernelD, pow_one] using si profileD 1

end PackingPhaseIII
