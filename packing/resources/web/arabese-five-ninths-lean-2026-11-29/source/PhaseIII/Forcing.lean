module

public import PhaseIII.Traces

@[expose] public section

open Set Complex MeasureTheory PackingAudit
open scoped BigOperators

namespace PackingPhaseIII

def axisMode (b : Bool) : Mode := if b then .horizontal else .vertical
noncomputable def frequencyL (L : ℝ) : ℂ := iw*(L:ℂ)
noncomputable def modeFrequency (p : Mode) (b : Bool) (L : ℝ) := if p=.diagonal ∨ p=axisMode b then frequencyL L else 0

theorem frequencyL_imag (L : ℝ) : (frequencyL L).re=0 := by simp [frequencyL,iw,Complex.mul_re,Complex.mul_im]
theorem frequencyL_norm {L : ℝ} (h : 0<L) : ‖frequencyL L‖=freq*L := by
  have fpos : 0≤freq := by unfold freq; positivity
  simp [frequencyL,iw,norm_mul,abs_of_pos h,abs_of_nonneg fpos]

private theorem carrier_scaled (L : ℝ) (p : Mode) (X : ℂ) : p.carrier (L • X)=
    carrier (modeFrequency p true L) X.re*carrier (modeFrequency p false L) X.im := by
  cases p <;> simp [Mode.carrier,frequency,Mode.vector,character,modeFrequency,axisMode,frequencyL,iw,carrier,←Complex.exp_add,
    Complex.smul_re,Complex.smul_im] <;> congr 1 <;> ring

theorem container_preimage {L : ℝ} (h : 0<L) : (fun z : ℂ => L • z) ⁻¹' container L=container 1 := by
  ext z; change (0≤(L • z).re ∧ (L • z).re≤L ∧ 0≤(L • z).im ∧ (L • z).im≤L) ↔ _
  simp only [Complex.smul_re,Complex.smul_im,smul_eq_mul,container,mem_setOf_eq]
  have e (x : ℝ) : L*x≤L ↔ x≤1 := by simpa only [mul_one] using (mul_le_mul_iff_right₀ h : L*x≤L*1 ↔ x≤1)
  simp [e,h.le,h]

theorem full_to_waves {L η : ℝ} (hL : 0<L) (hη : 0<η) (p : Mode) (Z : ℂ) :
    (L:ℂ)⁻¹*fullMeasurement L p (averagingJet hη) Z =
      (L:ℂ)*wave (modeFrequency p true L) (kernel1 η) Z.re*wave (modeFrequency p false L) (kernel1 η) Z.im := by
  let F := fun X : ℂ => p.carrier (L • X)*productK η (Z-X)
  have H := macro_restrict hL (container L) F
  have ie (x : ℂ) : F (L⁻¹ • x)=p.carrier x*(averagingJet hη).value (Z-x/(L:ℂ)) := by
    dsimp only [F]; rw [smul_smul,mul_inv_cancel₀ hL.ne',one_smul,physical_div]; rfl
  rw [container_preimage hL] at H
  simp_rw [ie] at H
  simp only [Complex.real_smul,Complex.ofReal_inv,Complex.ofReal_pow] at H
  have eq : (∫ X in container 1, F X)=boxWave (modeFrequency p true L) (modeFrequency p false L) (kernel1 η) Z := by
    simp only [F,boxWave,carrier_scaled,productK,Complex.sub_re,Complex.sub_im]
  rw [eq,boxWave_eq] at H
  change _ = ((L:ℂ)^2)⁻¹*fullMeasurement L p (averagingJet hη) Z at H
  rw [mul_assoc, H]
  have nz := Complex.ofReal_ne_zero.mpr hL.ne'
  field_simp

private theorem plane_tensor (b : Bool) (f g : ℝ→ℂ) (fi : Integrable f) (gi : Integrable g) :
    MassBound (fun Z => f (coord b Z)*g (coord (!b) Z)) ((∫ t, ‖f t‖)*(∫ t, ‖g t‖)) := by
  have H (f g : ℝ→ℂ) (a : Integrable f) (d : Integrable g) :
      MassBound (fun Z : ℂ => f Z.re*g Z.im) ((∫ t, ‖f t‖)*(∫ t, ‖g t‖)) := by
    refine ⟨Complex.volume_preserving_equiv_real_prod.integrable_comp_of_integrable (a.mul_prod d),?_⟩
    let G := fun p : ℝ × ℝ => ‖f p.1‖*‖g p.2‖
    simp only [norm_mul]
    exact ((Complex.volume_preserving_equiv_real_prod.integral_comp' G).trans (integral_prod_mul (μ:=volume) (ν:=volume) (fun x => ‖f x‖) (fun x => ‖g x‖))).le
  cases b
  · simpa [coord,mul_comm] using H g f gi fi
  · exact H f g fi gi

noncomputable def axialFlux (L η : ℝ) (b : Bool) (Z : ℂ) :=
  flux (frequencyL L) (kernel1 η) (coord b Z)*wave 0 (kernel1 η) (coord (!b) Z)

theorem axial_forcing {L η : ℝ} (hL : 0<L) (hη : 0<η) (b : Bool) :
    MassBound (fun Z => iw*((L:ℂ)⁻¹*fullMeasurement L (axisMode b) (averagingJet hη) Z)-axialFlux L η b Z)
      ((2*(∫ t, ‖kernelD η t‖)+(∫ t, ‖kernelDD η t‖))/‖frequencyL L‖) := by
  let c := frequencyL L
  let k := kernel1 η
  have ci := frequencyL_imag L
  have cp : 0<‖c‖ := by rw [show ‖c‖=freq*L from frequencyL_norm hL]; unfold freq; positivity
  obtain ⟨ik,id,idd,cdd,_,_⟩ := oneD_sizes hη
  have ck := (kernel1_diff η).continuous
  have freqB := (container_wave_bounds c ci k _ _ (kernel1_deriv hη) (kernelD_deriv η) cdd ik id idd).2
  have w := wave_l1 c ci k ck ik
  have r := flux_l1 c ci k ik
  have t0 := wave_l1 0 rfl k ck ik
  let f := fun x => c*wave c k x-flux c k x
  have f0 : (∫ x, ‖f x‖)≤(2*(∫ t, ‖kernelD η t‖)+(∫ t, ‖kernelDD η t‖))/‖c‖ :=
    (le_div_iff₀ cp).mpr (by simpa only [f,mul_comm _ ‖c‖] using freqB)
  have m0 : (∫ y, ‖wave 0 k y‖)≤1 := t0.2.trans_eq (kernel1_mass hη)
  have H := (plane_tensor b f _ ((w.1.const_mul c).sub r.1) t0.1).weaken
    ((mul_le_of_le_one_right (integral_nonneg fun x => norm_nonneg (f x)) m0).trans f0)
  convert H using 1
  funext Z
  rw [full_to_waves hL hη]
  cases b <;> simp [modeFrequency,axisMode,axialFlux,f,c,k,coord,frequencyL] <;> ring

theorem diagonal_forcing {L η : ℝ} (hL : 0<L) (hη : 0<η) :
    MassBound (fun Z => (L:ℂ)⁻¹*fullMeasurement L .diagonal (averagingJet hη) Z)
      (L*((2+(∫ t, ‖kernelD η t‖))/‖frequencyL L‖)^2) := by
  let c := frequencyL L
  let k := kernel1 η
  have ci := frequencyL_imag L
  have cp : 0<‖c‖ := by rw [show ‖c‖=freq*L from frequencyL_norm hL]; unfold freq; positivity
  obtain ⟨ik,id,idd,cdd,_,_⟩ := oneD_sizes hη
  have H := (container_wave_bounds c ci k _ _ (kernel1_deriv hη) (kernelD_deriv η) cdd ik id idd).1
  rw [show (∫ x, ‖k x‖)=1 from kernel1_mass hη,mul_one] at H
  have w := (wave_l1 c ci k (kernel1_diff η).continuous ik).1
  have one : (∫ x, ‖wave c k x‖)≤(2+(∫ t, ‖kernelD η t‖))/‖c‖ :=
    (le_div_iff₀ cp).mpr (by simpa only [mul_comm _ ‖c‖] using H)
  have g := (plane_tensor true _ _ w w).weaken ((show _ ≤ ((2+(∫ t, ‖kernelD η t‖))/‖c‖)^2 by
    rw [←sq]; exact pow_le_pow_left₀ (integral_nonneg fun x => norm_nonneg (wave c k x)) one 2))
  convert g.scale (L:ℂ) using 1
  · funext Z
    rw [full_to_waves hL hη]
    simp [modeFrequency,c,k,coord,mul_assoc]
  · simp [c,abs_of_pos hL]

end PackingPhaseIII
