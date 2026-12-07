module

public import PhaseIII.LineMass

@[expose] public section

open Set Complex MeasureTheory PackingAudit
open scoped BigOperators

namespace PackingPhaseIII

private noncomputable def edgeWeight (η x : ℝ) := (Icc 0 η).indicator (fun _ => (1:ℝ)) x +
  (Icc (1-η) 1).indicator (fun _ => (1:ℝ)) x

private theorem edge_cost {η : ℝ} (h : 0≤η) :
    Integrable (edgeWeight η) ∧ (∫ x, edgeWeight η x)=2*η := by
  have ix (a b : ℝ) : Integrable ((Icc a b).indicator (fun _ => (1:ℝ))) :=
    (integrableOn_const (hs:=measure_Icc_lt_top.ne)).integrable_indicator measurableSet_Icc
  refine ⟨(ix _ _).add (ix _ _),?_⟩
  rw [show (∫ x, edgeWeight η x) = (∫ x, (Icc 0 η).indicator (fun _ => (1:ℝ)) x)+
    ∫ x, (Icc (1-η) 1).indicator (fun _ => (1:ℝ)) x from integral_add (ix _ _) (ix _ _),
    integral_indicator_const 1 measurableSet_Icc,integral_indicator_const 1 measurableSet_Icc]
  simp [measureReal_def,Real.volume_Icc,h,show 0≤1-(1-η) by linarith]; ring

private theorem edge_nonneg (η x : ℝ) : 0≤edgeWeight η x := add_nonneg
  (indicator_nonneg (fun _ _ => zero_le_one) _) (indicator_nonneg (fun _ _ => zero_le_one) _)

private theorem selected_line {L η σ cap : ℝ} (hL : 0<L) (hp : 0<η) (ht : η≤1/4) (hs : 0<σ)
    {n k : ℕ} (Q : Packing L n) (v : Cell k→ℝ) (side : (k:ℝ)*σ=1) (hc : 0≤cap)
    (y : ℝ) (mid : y∈Icc (1/4:ℝ) (3/4)) (β0 : ∀ z, 0≤field σ v z)
    (capY : ∀ z : ℂ, z.im=y → field σ v z≤cap)
    (i2 : Integrable (axialResidual hp Q (field σ v) false)) :
    let R := fun b => axialResidual hp Q (field σ v) b
    ‖cexp (frequencyL L)-1‖ ≤ lineMass true (R true) y +
      4*Real.pi*(2*η*cap+lineMass true (mixedResidual Q (field σ v) η) y+
        16*cap*(3*lineMass true (R true) y+(∫ z, ‖R false z‖))) := by
  intro R
  let β := field σ v
  let z := fun x => slicePoint true x y
  let M := mixedResidual Q β η
  let a := lineMass true (R true) y
  let d := lineMass false (R false)
  have xz (x) : (z x).re=x ∧ (z x).im=y := by simp [z,slicePoint_coordinates]
  have sy (x) : slicePoint false y x=z x := by simp [z,slicePoint_coordinates]
  have yr : η≤y ∧ y≤1-η := ⟨ht.trans mid.1,by linarith [mid.2]⟩
  have yJ : y∈lineWindow := ⟨by linarith [mid.1],by linarith [mid.2]⟩
  have η₁ : η≤1 := by linarith
  have hh := line_estimates hL hp η₁ hs Q v true yr.1 yr.2
  have n0 (x) : 0≤β (z x) := β0 _
  have capx (x) : β (z x)≤cap := capY _ (xz x).2
  have a0 : 0≤a := lineMass_nonneg _ _ _
  have d0 (x) : 0≤d x := lineMass_nonneg _ _ _
  have point (x : ℝ) (xJ : x∈lineWindow) : |β (z x)|≤cap*edgeWeight η x+‖M (z x)‖+16*cap*(a+d x) := by
    rw [abs_of_nonneg (n0 x)]
    have ne : 0≤cap*edgeWeight η x := mul_nonneg hc (edge_nonneg _ _)
    have nc : 0≤16*cap*(a+d x) := mul_nonneg (by linarith) (add_nonneg a0 (d0 x))
    by_cases xΩ : x∈Icc (0:ℝ) 1
    · by_cases interior : x∈Icc η (1-η)
      · have coh := interior_coherence hL hp Q (Z:=z x) (by simpa only [(xz x).1] using interior.1)
          (by simpa only [(xz x).1] using interior.2) (by simpa only [(xz x).2] using yr.1) (by simpa only [(xz x).2] using yr.2)
        have vline := (line_estimates hL hp η₁ hs Q v false interior.1 interior.2).1 y yJ
        rw [sy] at vline
        have marginal : 1-‖occupiedMode Q .diagonal (productK η) (z x)‖≤16*(a+d x) := by
          have h := hh.1 x xJ
          change 1-‖completeMode Q η true (z x)‖≤8*a at h
          change 1-‖completeMode Q η false (z x)‖≤8*d x at vline
          linarith
        have mixed : ‖M (z x)‖=β (z x)*‖occupiedMode Q .diagonal (productK η) (z x)‖ := by
          simp [M,mixedResidual,norm_mul,abs_of_nonneg (n0 x)]
        rw [mixed]
        have one := occupied_unit hL hp Q .diagonal (z x)
        nlinarith [mul_le_mul_of_nonneg_left marginal hc,mul_le_mul_of_nonneg_right (capx x) (sub_nonneg.mpr one)]
      · have hit : x∈Icc 0 η ∨ x∈Icc (1-η) 1 := by
          by_cases low : x≤η
          · exact .inl ⟨xΩ.1,low⟩
          · exact .inr ⟨le_of_not_ge (fun h => interior ⟨le_of_not_ge low,h⟩),xΩ.2⟩
        have big : 1≤edgeWeight η x := by
          rcases hit with low|high
          · simp only [edgeWeight,indicator_of_mem low,le_add_iff_nonneg_right]; exact indicator_nonneg (fun _ _ => zero_le_one) _
          · simp only [edgeWeight,indicator_of_mem high,le_add_iff_nonneg_left]; exact indicator_nonneg (fun _ _ => zero_le_one) _
        linarith [mul_le_mul_of_nonneg_left big hc,capx x,norm_nonneg (M (z x))]
    · have outside : z x∉container 1 := fun hh => xΩ ⟨(xz x).1 ▸ hh.1,(xz x).1 ▸ hh.2.1⟩
      rw [show β (z x)=0 from field_outside hs side v outside]
      linarith [norm_nonneg (M (z x))]
  letI : IsFiniteMeasure (volume.restrict lineWindow) := isFiniteMeasure_restrict.mpr window_measure
  have mb := (field_measurable hs v).comp (slice_cont true y).measurable
  have iβ : IntegrableOn (fun x => |β (z x)|) lineWindow := by
    apply Integrable.of_bound (continuous_abs.measurable.comp mb).aestronglyMeasurable (∑ C, |v C|)
    exact Filter.Eventually.of_forall fun x => by change ‖|β (z x)|‖≤_; rw [Real.norm_eq_abs,abs_abs]; exact field_bound σ v (z x)
  obtain ⟨B,bb⟩ := (productK_support hp).exists_bound_of_continuous (productK_diff η).continuous
  have cM := smooth_continuous (productK η) _ (productK_diff η).continuous (signal_measurable Q Mode.diagonal.phase) (signal_integrable Q hL _) bb
  have iM : IntegrableOn (fun x => ‖M (z x)‖) lineWindow := by
    apply Integrable.of_bound (((Complex.continuous_ofReal.measurable.comp mb).mul (cM.comp (slice_cont true y)).measurable).norm.aestronglyMeasurable) (∑ C, |v C|)
    apply Filter.Eventually.of_forall
    intro x; rw [Real.norm_eq_abs,abs_norm]
    change ‖(β (z x):ℂ)*occupiedMode Q .diagonal (productK η) (z x)‖≤_
    rw [norm_mul,Complex.norm_real,Real.norm_eq_abs]
    exact (mul_le_of_le_one_right (abs_nonneg _) (occupied_unit hL hp Q _ _)).trans (field_bound _ _ _)
  have id := lineMass_global false (R false) i2
  have ie := (edge_cost hp.le).1
  have ic : IntegrableOn (fun x => a+d x) lineWindow := (integrable_const _).add id.1.integrableOn
  have maj := ((ie.integrableOn.const_mul cap).add iM).add (ic.const_mul (16*cap))
  have H := integral_mono_ae iβ maj ((ae_restrict_iff' measurableSet_Icc).mpr (Filter.Eventually.of_forall point))
  change _≤∫ x in lineWindow, (cap*edgeWeight η x+‖M (z x)‖)+16*cap*(a+d x) at H
  have sum1 := integral_add ((ie.integrableOn.const_mul cap).add iM) (ic.const_mul (16*cap))
  simp only [Pi.add_apply] at sum1
  rw [sum1,integral_add (ie.integrableOn.const_mul _) iM,
    integral_const_mul,integral_const_mul,integral_add (integrable_const a) id.1.integrableOn,integral_const,smul_eq_mul,measureReal_restrict_apply_univ,window_length] at H
  have edge := (setIntegral_le_integral (s:=lineWindow) ie (Filter.Eventually.of_forall (edge_nonneg η))).trans_eq (edge_cost hp.le).2
  have col := (setIntegral_le_integral (s:=lineWindow) id.1 (Filter.Eventually.of_forall d0)).trans id.2
  have total : (∫ x in lineWindow, |β (z x)|) ≤ 2*η*cap+lineMass true M y+16*cap*(3*a+(∫ z, ‖R false z‖)) := by
    change _≤cap*_+lineMass true M y+16*cap*(3*a+_) at H
    linarith [mul_le_mul_of_nonneg_left edge hc,mul_le_mul_of_nonneg_left col (show 0≤16*cap by linarith)]
  exact hh.2.trans (add_le_add le_rfl (mul_le_mul_of_nonneg_left total (by positivity)))


/-- The endpoint mismatch for a set of entire rows of macroscopic length
at least one quarter, with its actual cost in the three global residuals.
The coefficient cap enters only on the selected rows. -/
theorem selected_rows {L η σ cap : ℝ} (hL : 0<L) (hp : 0<η) (ht : η≤1/4) (hs : 0<σ)
    {n k : ℕ} (Q : Packing L n) (v : Cell k→ℝ) (side : (k:ℝ)*σ=1) (hc : 0≤cap)
    (G : Set ℝ) (mg : MeasurableSet G) (mid : G⊆Icc (1/4:ℝ) (3/4)) (size : 1/4≤volume.real G)
    (β0 : ∀ z, 0≤field σ v z) (good : ∀ z : ℂ, z.im∈G → field σ v z≤cap)
    {A B C : ℝ} (h₁ : MassBound (axialResidual hp Q (field σ v) true) A)
    (h₂ : MassBound (axialResidual hp Q (field σ v) false) B)
    (h₃ : MassBound (mixedResidual Q (field σ v) η) C) :
    ‖cexp (frequencyL L)-1‖/4 ≤ A+4*Real.pi*(2*η*cap+C+16*cap*(3*A+B)) := by
  let R := fun b => axialResidual hp Q (field σ v) b
  let a := lineMass true (R true)
  let d := lineMass true (mixedResidual Q (field σ v) η)
  let c := 4*Real.pi
  let T := c*(2*η*cap+16*cap*B)
  let K := 1+c*16*cap*3
  have c0 : 0≤c := by dsimp [c]; positivity
  have k0 : 0≤K := by dsimp [K]; positivity
  have b0 : 0≤B := (integral_nonneg fun z => norm_nonneg _).trans h₂.2
  have t0 : 0≤T := by dsimp [T]; positivity
  have per (y : ℝ) (h : y∈G) : ‖cexp (frequencyL L)-1‖≤T+K*a y+c*d y := by
    have H := selected_line hL hp ht hs Q v side hc y (mid h) β0 (fun z eq => good z (eq ▸ h)) h₂.1
    change _≤a y+c*(2*η*cap+d y+16*cap*(3*a y+(∫ z, ‖R false z‖))) at H
    dsimp only [T,K]
    nlinarith [mul_le_mul_of_nonneg_left h₂.2 (mul_nonneg c0 (show 0≤16*cap by linarith))]
  have Gfin : volume G≠⊤ := (lt_of_le_of_lt (measure_mono mid) measure_Icc_lt_top).ne
  letI : IsFiniteMeasure (volume.restrict G) := isFiniteMeasure_restrict.mpr Gfin
  have aI := lineMass_global true (R true) h₁.1
  have dI := lineMass_global true (mixedResidual Q (field σ v) η) h₃.1
  have ai : IntegrableOn a G := aI.1.integrableOn
  have di : IntegrableOn d G := dI.1.integrableOn
  have mp := integral_mono_ae (integrable_const ‖cexp (frequencyL L)-1‖) (((integrable_const T).add (ai.const_mul K)).add (di.const_mul c))
    ((ae_restrict_iff' mg).mpr (Filter.Eventually.of_forall per))
  have e := integral_add ((integrable_const T).add (ai.const_mul K)) (di.const_mul c)
  simp only [Pi.add_apply] at e
  change (∫ _ in G, ‖cexp (frequencyL L)-1‖) ≤ ∫ y in G, T+K*a y+c*d y at mp
  rw [e,integral_add (integrable_const T) (ai.const_mul K),integral_const,integral_const,integral_const_mul,integral_const_mul,smul_eq_mul,smul_eq_mul] at mp
  simp only [measureReal_restrict_apply_univ] at mp
  have vol := measureReal_mono (μ:=volume) mid measure_Icc_lt_top.ne
  have upper : volume.real G≤1 := by
    have h : volume.real (Icc (1/4:ℝ) (3/4))=1/2 := by norm_num [measureReal_def,Real.volume_Icc]
    linarith
  have old := mul_le_mul_of_nonneg_right size (norm_nonneg (cexp (frequencyL L)-1))
  have va := (setIntegral_le_integral (s:=G) aI.1 (Filter.Eventually.of_forall (lineMass_nonneg _ _))).trans (aI.2.trans h₁.2)
  have vd := (setIntegral_le_integral (s:=G) dI.1 (Filter.Eventually.of_forall (lineMass_nonneg _ _))).trans (dI.2.trans h₃.2)
  change (∫ y in G, a y)≤A at va
  change (∫ y in G, d y)≤C at vd
  have maj := add_le_add (add_le_add (mul_le_of_le_one_left t0 upper) (mul_le_mul_of_nonneg_left va k0)) (mul_le_mul_of_nonneg_left vd c0)
  calc
    _ ≤ volume.real G*‖cexp (frequencyL L)-1‖ := by linarith
    _ ≤ T+K*A+c*C := mp.trans maj
    _ = _ := by dsimp [c,T,K]; ring

end PackingPhaseIII
