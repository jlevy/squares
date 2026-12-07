module

public import PhaseIII.KernelScale
public import PhaseIII.AxialDerivative

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

theorem kernel1_integral {η : ℝ} (h : 0<η) : (∫ x, kernel1 η x)=1 := by
  simp only [kernel1,integral_complex_ofReal,integral_const_mul,Measure.integral_comp_inv_mul_left profile η,
    smul_eq_mul,abs_of_pos h,profile_mass,mul_one,inv_mul_cancel₀ h.ne',Complex.ofReal_one]

theorem primitive_left {η x : ℝ} (h : 0<η) (left : x≤-η) : primitiveKernel (-η) (kernel1 η) x=0 := by
  unfold primitiveKernel
  rw [intervalIntegral.integral_symm,intervalIntegral.integral_of_le left]
  have eq : ∀ z∈Ioc x (-η), kernel1 η z=0 := fun z hz => kernel1_zero h (by linarith [le_abs_self (-z),abs_neg z,hz.2])
  rw [setIntegral_congr_fun measurableSet_Ioc eq]
  simp

theorem primitive_right {η x : ℝ} (h : 0<η) (right : η≤x) : primitiveKernel (-η) (kernel1 η) x=1 := by
  rw [primitiveKernel,intervalIntegral.integral_of_le (by linarith),setIntegral_eq_integral_of_forall_compl_eq_zero]
  · exact kernel1_integral h
  · intro z hz
    apply kernel1_zero h
    by_contra! nh
    exact hz ⟨(abs_lt.mp nh).1,(abs_lt.mp nh).2.le.trans right⟩

theorem primitive_unit {η : ℝ} (h : 0<η) (x : ℝ) : ‖primitiveKernel (-η) (kernel1 η) x‖≤1 :=
  intervalIntegral.norm_integral_le_integral_norm_uIoc.trans ((setIntegral_le_integral (oneD_sizes h).1.norm
    (Filter.Eventually.of_forall (fun t => norm_nonneg (kernel1 η t)))).trans_eq (kernel1_mass h))

theorem window_eq (η y : ℝ) : wave 0 (kernel1 η) y=∫ z in (y-1)..y, kernel1 η z := by
  simp only [wave,measured,carrier,zero_mul,Complex.exp_zero,one_mul]
  simpa only [sub_zero] using intervalIntegral.integral_comp_sub_left (kernel1 η) y (a:=0) (b:=1)

theorem window_unit {η : ℝ} (h : 0<η) (y : ℝ) : ‖wave 0 (kernel1 η) y‖≤1 := by
  rw [window_eq]
  exact intervalIntegral.norm_integral_le_integral_norm_uIoc.trans ((setIntegral_le_integral (oneD_sizes h).1.norm
    (Filter.Eventually.of_forall (fun t => norm_nonneg (kernel1 η t)))).trans_eq (kernel1_mass h))

theorem window_interior {η y : ℝ} (h : 0<η) (a : η≤y) (b : y≤1-η) : wave 0 (kernel1 η) y=1 := by
  rw [window_eq,intervalIntegral.integral_of_le (by linarith),setIntegral_eq_integral_of_forall_compl_eq_zero]
  · exact kernel1_integral h
  · intro z hz
    apply kernel1_zero h
    by_contra! nh
    exact hz ⟨by linarith [(abs_lt.mp nh).1],(abs_lt.mp nh).2.le.trans a⟩

theorem exterior_traces {η : ℝ} (h : 0<η) (c : ℂ) (x y : ℝ) :
    (η≤x → x≤1-η → exterior (-η) c (kernel1 η) x y=0) ∧
    (x≤-η → exterior (-η) c (kernel1 η) x y=wave 0 (kernel1 η) y) ∧
    (1+η≤x → exterior (-η) c (kernel1 η) x y=cexp c*wave 0 (kernel1 η) y) := by
  refine ⟨fun a b => ?_,fun a => ?_,fun a => ?_⟩
  · simp [exterior,primitive_right h a,primitive_left h (show x-1≤-η by linarith)]
  · simp [exterior,primitive_left h a,primitive_left h (show x-1≤-η by linarith)]
  · simp [exterior,primitive_right h (show η≤x by linarith),primitive_right h (show η≤x-1 by linarith)]

theorem exterior_norm {η : ℝ} (h : 0<η) {c : ℂ} (imag : c.re=0) (x y : ℝ) :
    ‖exterior (-η) c (kernel1 η) x y‖≤3 := by
  have hc : ‖cexp c‖=1 := by rw [Complex.norm_exp,imag,Real.exp_zero]
  unfold exterior
  rw [norm_mul]
  apply (mul_le_of_le_one_right (norm_nonneg _) (window_unit h y)).trans
  apply (norm_add_le _ _).trans
  have H := norm_sub_le (1:ℂ) (primitiveKernel (-η) (kernel1 η) x)
  rw [norm_one] at H
  rw [norm_mul,hc,one_mul]
  linarith [primitive_unit h x,primitive_unit h (x-1)]

theorem occupied_far {L η : ℝ} {n : ℕ} (P : Packing L n) (hL : 0<L) (hη : 0<η)
    (p : Mode) (b : Bool) (x y : ℝ) (far : x≤-η ∨ 1+η≤x) :
    occupiedMode P p (productK η) (slicePoint b x y)=0 := by
  rw [occupiedMode,smooth_source]
  apply integral_eq_zero_of_ae
  apply Filter.Eventually.of_forall
  intro X
  change productK η (slicePoint b x y-X)*tileSignal P p.phase X=0
  by_cases hit : ∃ i, X∈macroTile L (P.tile i)
  · obtain ⟨i,hi⟩ := hit
    have c := macro_inside P hL i hi
    have v (w : ℝ) (a : 0≤w) (d : w≤1) : kernel1 η (x-w)=0 := by
      apply kernel1_zero hη
      rcases far with f|f
      · linarith [neg_le_abs (x-w)]
      · linarith [le_abs_self (x-w)]
    rw [slicePoint_coordinates]
    cases b <;> simp [productK,v _ c.1 c.2.1,v _ c.2.2.1 c.2.2.2]
  · rw [signal_off P _ (not_exists.mp hit),mul_zero]

end PackingPhaseIII
