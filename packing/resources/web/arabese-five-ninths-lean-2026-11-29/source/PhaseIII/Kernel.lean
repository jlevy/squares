module

public import PhaseIII.MacroBalance
public import PhaseIII.Container
public import Mathlib.Analysis.Calculus.BumpFunction.InnerProduct
public import Mathlib.Analysis.Calculus.BumpFunction.Normed

@[expose] public section

open Complex Set MeasureTheory PackingAudit
open scoped ContDiff BigOperators

namespace PackingPhaseIII

noncomputable def bump : ContDiffBump (0:ℝ) := ⟨1/2,1,by norm_num,by norm_num⟩
noncomputable def profile (x : ℝ) : ℝ := bump.normed volume x
noncomputable def kernel1 (η x : ℝ) : ℂ := ((η⁻¹*profile (η⁻¹*x):ℝ):ℂ)
noncomputable def productK (η : ℝ) (z : ℂ) := kernel1 η z.re*kernel1 η z.im

theorem profile_positive (x : ℝ) : 0≤profile x := bump.nonneg_normed x
theorem profile_mass : ∫ x, profile x=1 := bump.integral_normed
theorem profile_diff : ContDiff ℝ ∞ profile := bump.contDiff_normed
theorem profile_off {x : ℝ} (h : 1≤|x|) : profile x=0 := by
  by_contra nh
  have mem : x∈Function.support (bump.normed volume) := nh
  rw [bump.support_normed_eq,Metric.mem_ball,Real.dist_eq,sub_zero] at mem
  exact (not_lt.mpr h) mem

theorem kernel1_nonnegative {η : ℝ} (h : 0<η) (x : ℝ) : 0≤(kernel1 η x).re := by
  change 0≤η⁻¹*profile (η⁻¹*x)
  exact mul_nonneg (inv_nonneg.mpr h.le) (profile_positive _)

theorem kernel1_mass {η : ℝ} (h : 0<η) : (∫ x, ‖kernel1 η x‖)=1 := by
  have nn (x : ℝ) : 0≤η⁻¹*profile (η⁻¹*x) := kernel1_nonnegative h x
  simp only [kernel1,Complex.norm_real,Real.norm_eq_abs,abs_of_nonneg (nn _),integral_const_mul,
    Measure.integral_comp_inv_mul_left profile η,smul_eq_mul,abs_of_pos h,profile_mass,mul_one,inv_mul_cancel₀ h.ne']

theorem kernel1_zero {η x : ℝ} (h : 0<η) (off : η≤|x|) : kernel1 η x=0 := by
  have hh : 1≤|η⁻¹*x| := by rw [abs_mul,abs_inv,abs_of_pos h,←div_eq_inv_mul]; exact (one_le_div h).mpr off
  simp [kernel1,profile_off hh]

theorem kernel1_diff (η : ℝ) : ContDiff ℝ ∞ (kernel1 η) := by
  unfold kernel1
  exact Complex.ofRealCLM.contDiff.comp (contDiff_const.mul (profile_diff.comp (contDiff_const.mul contDiff_id)))

theorem productK_diff (η : ℝ) : ContDiff ℝ ∞ (productK η) :=
  ((kernel1_diff η).comp Complex.reCLM.contDiff).mul ((kernel1_diff η).comp Complex.imCLM.contDiff)

theorem productK_support {η : ℝ} (h : 0<η) : HasCompactSupport (productK η) := by
  apply HasCompactSupport.intro' (isCompact_closedBall (0:ℂ) (2*η)) Metric.isClosed_closedBall
  intro z hz
  by_cases h₁ : η≤|z.re|
  · simp [productK,kernel1_zero h h₁]
  by_cases h₂ : η≤|z.im|
  · simp [productK,kernel1_zero h h₂]
  exfalso; apply hz
  rw [Metric.mem_closedBall,dist_zero_right]
  exact (Complex.norm_le_abs_re_add_abs_im _).trans (by linarith [lt_of_not_ge h₁,lt_of_not_ge h₂])

theorem productK_mass {η : ℝ} (h : 0<η) : (∫ z, ‖productK η z‖)=1 := by
  let g := fun p : ℝ × ℝ => ‖kernel1 η p.1‖*‖kernel1 η p.2‖
  have eq := (Complex.volume_preserving_equiv_real_prod.integral_comp' g).trans
    (integral_prod_mul (μ:=volume) (ν:=volume) (fun x => ‖kernel1 η x‖) (fun x => ‖kernel1 η x‖))
  simp only [kernel1_mass h,one_mul] at eq
  simpa only [productK, norm_mul, g, Complex.measurableEquivRealProd_apply] using eq

noncomputable def compactJet (K : ℂ→ℂ) (diff : ContDiff ℝ ∞ K) (supp : HasCompactSupport K) : KernelJet where
  value := K
  gradient := fderiv ℝ K
  hessian := fderiv ℝ (fderiv ℝ K)
  diff z := ((contDiff_infty_iff_fderiv.mp diff).1 z).hasFDerivAt
  diff₂ z := ((contDiff_infty_iff_fderiv.mp (contDiff_infty_iff_fderiv.mp diff).2).1 z).hasFDerivAt
  cont₂ := (contDiff_infty_iff_fderiv.mp (contDiff_infty_iff_fderiv.mp diff).2).2.continuous
  int₀ := diff.continuous.integrable_of_hasCompactSupport supp
  int₁ := ((contDiff_infty_iff_fderiv.mp diff).2.continuous.integrable_of_hasCompactSupport (supp.fderiv ℝ)).norm
  int₂ := ((contDiff_infty_iff_fderiv.mp (contDiff_infty_iff_fderiv.mp diff).2).2.continuous.integrable_of_hasCompactSupport ((supp.fderiv ℝ).fderiv ℝ)).norm

noncomputable def averagingJet {η : ℝ} (hη : 0<η) := compactJet (productK η) (productK_diff η) (productK_support hη)

theorem kernel_moment {η : ℝ} (h : 0<η) :
    Integrable (fun t => ‖productK η t‖*‖t‖) ∧ (∫ t, ‖productK η t‖*‖t‖)≤2*η := by
  let K := productK η
  have iK : Integrable K := (productK_diff η).continuous.integrable_of_hasCompactSupport (productK_support h)
  have maj (z : ℂ) : ‖K z‖*‖z‖≤‖K z‖*(2*η) := by
    by_cases hn : ‖z‖≤2*η
    · exact mul_le_mul_of_nonneg_left hn (norm_nonneg _)
    have one : η≤|z.re| ∨ η≤|z.im| := by
      by_contra! ne
      exact hn ((Complex.norm_le_abs_re_add_abs_im _).trans (by linarith [ne.1,ne.2]))
    rcases one with a|b
    · simp [K,productK,kernel1_zero h a]
    · simp [K,productK,kernel1_zero h b]
  have mi := (productK_diff η).continuous.norm.mul (continuous_norm (E:=ℂ))
  have im : Integrable (fun t => ‖K t‖*‖t‖) := (iK.norm.mul_const _).mono' mi.aestronglyMeasurable
    (Filter.Eventually.of_forall fun t => by rw [Real.norm_eq_abs,abs_of_nonneg (by positivity)]; exact maj t)
  exact ⟨im,(integral_mono im (iK.norm.mul_const _) maj).trans_eq (by rw [integral_mul_const,show (∫ t, ‖K t‖)=1 from productK_mass h,one_mul])⟩

end PackingPhaseIII
