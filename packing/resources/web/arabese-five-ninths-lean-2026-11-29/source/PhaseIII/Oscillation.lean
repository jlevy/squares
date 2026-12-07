module

public import PhaseIII.PhysicalMoments

@[expose] public section

open Complex MeasureTheory Set PackingAudit
open scoped BigOperators

namespace PackingPhaseIII

/-- One coordinate of the exact square-container Fourier measurement
with a product test kernel. c is the macroscopic imaginary frequency. -/
noncomputable def wave (c : ℂ) (k : ℝ→ℂ) (z : ℝ) := measured c (fun x => k (z-x))

noncomputable def flux (c : ℂ) (k : ℝ→ℂ) (z : ℝ) := cexp c*k (z-1)-k z

theorem wave_parts (c : ℂ) (k d : ℝ→ℂ) (h : ∀ x, HasDerivAt k (d x) x) (cd : Continuous d) (z : ℝ) :
    c*wave c k z=flux c k z+wave c d z := by
  have he (x : ℝ) : HasDerivAt (carrier c) (c*carrier c x) x := by
    rw [mul_comm c (carrier c x)]
    apply (Complex.hasDerivAt_exp _).comp x
    simpa using ((hasDerivAt_id (x:ℂ)).const_mul c).comp_ofReal
  have hd (x : ℝ) : HasDerivAt (fun y => k (z-y)) (-d (z-x)) x := by
    simpa [Function.comp_def] using (h (z-x)).scomp x ((hasDerivAt_id x).const_sub z)
  have ce : Continuous (carrier c) := continuous_iff_continuousAt.mpr fun x => (he x).continuousAt
  have ck : Continuous k := continuous_iff_continuousAt.mpr fun x => (h x).continuousAt
  have a : Continuous (fun x : ℝ => c*carrier c x*k (z-x)) := by fun_prop
  have b : Continuous (fun x : ℝ => carrier c x * -d (z-x)) := by fun_prop
  have ce' : Continuous (fun x => c*carrier c x) := continuous_const.mul ce
  have cd' : Continuous (fun x : ℝ => -d (z-x)) := by fun_prop
  have ie := intervalIntegral.integral_deriv_mul_eq_sub (a := (0:ℝ)) (b:=1) (fun x _ => he x)
    (fun x _ => hd x) (ce'.intervalIntegrable _ _) (cd'.intervalIntegrable _ _)
  rw [intervalIntegral.integral_add (a.intervalIntegrable _ _) (b.intervalIntegrable _ _)] at ie
  simp_rw [mul_assoc c,mul_neg,intervalIntegral.integral_neg] at ie
  rw [intervalIntegral.integral_const_mul] at ie
  simp only [carrier,Complex.ofReal_one,mul_one,Complex.ofReal_zero,mul_zero,Complex.exp_zero,one_mul,sub_zero] at ie
  change _ = (cexp c*k (z-1)-k z)+_
  unfold wave measured carrier
  linear_combination ie

theorem wave_l1 (c : ℂ) (imag : c.re=0) (k : ℝ→ℂ) (ck : Continuous k) (ik : Integrable k) :
    Integrable (wave c k) ∧ (∫ z, ‖wave c k z‖)≤∫ z, ‖k z‖ := by
  let J : Set ℝ := Icc 0 1
  let ν := volume.restrict J
  have unit : ν univ=1 := by simp [ν,J,Real.volume_Icc]
  letI : IsFiniteMeasure ν := ⟨by rw [unit]; simp⟩
  have hc : Continuous (carrier c) := by unfold carrier; fun_prop
  have normc (x : ℝ) : ‖carrier c x‖=1 := by simp [carrier,Complex.norm_exp,imag]
  let f := fun p : ℝ×ℝ => carrier c p.2*k (p.1-p.2)
  have cf : Continuous f := by dsimp [f]; fun_prop
  have trans (t : ℝ) : (∫ x, ‖k (x-t)‖)=∫ x, ‖k x‖ := integral_sub_right_eq_self (fun x => ‖k x‖) t
  have prod : Integrable f (volume.prod ν) := by
    apply (integrable_prod_iff' cf.aestronglyMeasurable).mpr
    refine ⟨Filter.Eventually.of_forall (fun x => (ik.comp_sub_right x).const_mul (carrier c x)),?_⟩
    simp only [f,norm_mul,normc,one_mul,trans]
    exact integrable_const _
  have g (z : ℝ) : wave c k z=∫ x, f (z,x) ∂ν := by
    simp only [wave,measured,intervalIntegral.integral_of_le (by norm_num : (0:ℝ)≤1)]
    rw [restrict_Ioc_eq_restrict_Icc]
  simp_rw [funext g]
  refine ⟨prod.integral_prod_left,?_⟩
  have maj := integral_mono_of_nonneg (Filter.Eventually.of_forall (fun z => norm_nonneg _))
    prod.norm.integral_prod_left (Filter.Eventually.of_forall (fun z => norm_integral_le_integral_norm (fun x => f (z,x))))
  apply maj.trans
  rw [integral_integral_swap prod.norm]
  simp only [f,norm_mul,normc,one_mul,trans,
    integral_const,smul_eq_mul,measureReal_def,unit,ENNReal.toReal_one,one_mul,le_refl]

theorem flux_l1 (c : ℂ) (imag : c.re=0) (k : ℝ→ℂ) (ik : Integrable k) :
    Integrable (flux c k) ∧ (∫ z, ‖flux c k z‖)≤2*∫ z, ‖k z‖ := by
  have h := (ik.comp_sub_right 1).const_mul (cexp c)
  refine ⟨h.sub ik,?_⟩
  have mono := integral_mono (h.sub ik).norm (h.norm.add ik.norm)
    (fun z => norm_sub_le (cexp c*k (z-1)) (k z))
  simp only [Pi.sub_apply,Pi.add_apply] at mono
  rw [integral_add h.norm ik.norm] at mono
  have shift : (∫ z, ‖k (z-1)‖)=∫ z, ‖k z‖ := integral_sub_right_eq_self (fun z => ‖k z‖) 1
  simp only [norm_mul,Complex.norm_exp,imag,Real.exp_zero,one_mul,shift] at mono
  unfold flux
  linarith

/-- Both scale losses in the measured wall formula, integrated over all
test centers. Applying the first bound in each coordinate treats the
diagonal measurement without forming a mixed distributional boundary. -/
theorem container_wave_bounds (c : ℂ) (imag : c.re=0) (k d dd : ℝ→ℂ)
    (hk : ∀ x, HasDerivAt k (d x) x) (hd : ∀ x, HasDerivAt d (dd x) x) (cdd : Continuous dd)
    (ik : Integrable k) (id : Integrable d) (idd : Integrable dd) :
    ‖c‖*(∫ z, ‖wave c k z‖) ≤ 2*(∫ z, ‖k z‖)+(∫ z, ‖d z‖) ∧
    ‖c‖*(∫ z, ‖c*wave c k z-flux c k z‖) ≤ 2*(∫ z, ‖d z‖)+(∫ z, ‖dd z‖) := by
  have cd : Continuous d := continuous_iff_continuousAt.mpr fun x => (hd x).continuousAt
  have one (f g : ℝ→ℂ) (h : ∀ x, HasDerivAt f (g x) x) (cg : Continuous g) (fi : Integrable f) (gi : Integrable g) :
      ‖c‖*(∫ z, ‖wave c f z‖) ≤ 2*(∫ z, ‖f z‖)+(∫ z, ‖g z‖) := by
    have F := flux_l1 c imag f fi
    have G := wave_l1 c imag g cg gi
    have ineq := integral_mono_of_nonneg (Filter.Eventually.of_forall (fun z => norm_nonneg _)) (F.1.norm.add G.1.norm)
      (Filter.Eventually.of_forall (fun z => norm_add_le (flux c f z) (wave c g z)))
    simp only [Pi.add_apply] at ineq
    rw [integral_add F.1.norm G.1.norm] at ineq
    simp_rw [←wave_parts c f g h cg,norm_mul,integral_const_mul] at ineq
    exact ineq.trans (add_le_add F.2 G.2)
  refine ⟨one k d hk cd ik id,?_⟩
  have eq (z : ℝ) : c*wave c k z-flux c k z=wave c d z := by rw [wave_parts c k d hk cd]; abel
  simp_rw [eq]
  exact one d dd hd cdd id idd

end PackingPhaseIII
