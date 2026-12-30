module

public import SquarePacking.Lower.BadSets

/-!
# Axial Phase Tracking and Phase-Defect Section Bounds (`SquarePacking.Lower.PhaseDefect`)

Establishes the characteristic phase-tracking and section estimates along both coordinate axes:
1. Unified axial phase fields (`uAx`, `phiAx`, `wPhaseAx`) and the smooth `ε`-regularized
   field `uAxEps`;
2. `goodTrajectory_accuracy`: `L¹` accuracy `∫_{I \ Ebad} ‖uAx - wPhaseAx‖ ≤ C_fl_acc * D`
   via global `C¹` regularization and the limit `ε → 0⁺`;
3. `phase_defect_section_bound`: 1D slice measure bounds for `Z_horiz` and `Z_vert`, plus
   the full-slice prediction error `∫_{[0, L]} ‖uAx - wPhaseAx‖ ≤ (2(C_fl + 12 C_con) + C_fl_acc) * (D / τ)`;
4. `weighted_phase_prediction_error`: weighted 2D phase prediction error
   `∫ ρ_{Λ'}² ‖uHoriz * uVert * uPred - 1‖ ≤ C_pred * (Λ' / τ) * D²`.
-/

@[expose] public section

set_option maxHeartbeats 2400000

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

/-! ## Section 1: Unified Axial Phase Fields and Regularized Field -/

/-- Unified axial phase field `uAx 0 = uHoriz`, `uAx 1 = uVert`. -/
def uAx {L : ℝ} (P : Packing L) (ax : Fin 2) (p : Fin 2 → ℝ) : ℂ :=
  if ax = 0 then uHoriz P p else uVert P p

/-- Unified predicted phase potential `phiAx 0 = phiHoriz`, `phiAx 1 = phiVert`. -/
def phiAx {L : ℝ} (P : Packing L) (τ : ℝ) (ax : Fin 2) (p : Fin 2 → ℝ) : ℝ :=
  if ax = 0 then phiHoriz P τ p else phiVert P τ p

/-- Unified predicted phase `wPhaseAx 0 = wHoriz`, `wPhaseAx 1 = wVert`. -/
def wPhaseAx {L : ℝ} (P : Packing L) (τ : ℝ) (ax : Fin 2) (p : Fin 2 → ℝ) : ℂ :=
  if ax = 0 then wHoriz P τ p else wVert P τ p

/-- Global `C¹` `ε`-regularization of `uAx P ax` across the strip. -/
def uAxEps {L : ℝ} (P : Packing L) (ax : Fin 2) (ε : ℝ) (p : Fin 2 → ℝ) : ℂ :=
  1 + (eta9 ((p ax + ε) / ε) : ℂ) * (Complex.exp (2 * Real.pi * (p ax : ℂ) * Complex.I) - 1) +
  ∑ q ∈ P.squares,
    ((boxBump1D ε (q.canonLocal p 0) * boxBump1D ε (q.canonLocal p 1) : ℝ) : ℂ) *
    (Complex.exp (2 * Real.pi * ((p ax - q.canonLocal p ax - 1 / 2 : ℝ) : ℂ) * Complex.I) -
     Complex.exp (2 * Real.pi * (p ax : ℂ) * Complex.I))

private theorem hasDerivAt_ofReal_comp' {f : ℝ → ℝ} {f' t : ℝ} (h : HasDerivAt f f' t) :
    HasDerivAt (fun r : ℝ => (f r : ℂ)) (f' : ℂ) t :=
  Complex.ofRealCLM.hasFDerivAt.comp_hasDerivAt t h

private theorem ofReal_integral_le_lintegral_ofReal' {α : Type*} [MeasurableSpace α] {μ : Measure α}
    {f : α → ℝ} (hf : ∀ x, 0 ≤ f x) :
    ENNReal.ofReal (∫ x, f x ∂μ) ≤ ∫⁻ x, ENNReal.ofReal (f x) ∂μ := by
  by_cases hi : Integrable f μ
  · exact (ofReal_integral_eq_lintegral_ofReal hi (Eventually.of_forall hf)).le
  · rw [integral_undef hi, ENNReal.ofReal_zero]; exact bot_le

private theorem continuous_finset_sum_C {α ι : Type*} [TopologicalSpace α]
    (s : Finset ι) {f : ι → α → ℂ} (hf : ∀ i ∈ s, Continuous (f i)) :
    Continuous (fun x => ∑ i ∈ s, f i x) := by
  classical
  induction s using Finset.induction_on with
  | empty => simpa using (continuous_const : Continuous (fun _ : α => (0 : ℂ)))
  | @insert a t ha ih =>
    have hfun : (fun x => ∑ i ∈ insert a t, f i x) = fun x => f a x + ∑ i ∈ t, f i x :=
      funext fun x => Finset.sum_insert ha
    rw [hfun]
    exact (hf a (Finset.mem_insert_self a t)).add
      (ih fun i hi => hf i (Finset.mem_insert_of_mem hi))

private theorem eta9_eq_zero_of_le {s : ℝ} (h : s ≤ 1 / 2) : eta9 s = 0 := by
  unfold eta9; simp only [h, ↓reduceIte]

private theorem eta9_eq_one_of_ge {s : ℝ} (h : 1 ≤ s) : eta9 s = 1 := by
  unfold eta9; simp only [show ¬ (s ≤ 1 / 2) by linarith, h, ↓reduceIte]

private theorem eta9_d1_eq_zero_of_le {s : ℝ} (h : s ≤ 1 / 2) : eta9_d1 s = 0 := by
  unfold eta9_d1; simp only [show ¬ (1 / 2 < s ∧ s < 1) by intro hc; linarith [hc.1], ↓reduceIte]

private theorem eta9_d1_eq_zero_of_ge {s : ℝ} (h : 1 ≤ s) : eta9_d1 s = 0 := by
  unfold eta9_d1; simp only [show ¬ (1 / 2 < s ∧ s < 1) by intro hc; linarith [hc.2], ↓reduceIte]

private theorem uHoriz_measurable {L : ℝ} (P : Packing L) : Measurable (uHoriz P) := by
  have hcexp_m : ∀ f : (Fin 2 → ℝ) → ℝ, Continuous f →
      Measurable (fun p => Complex.exp (2 * Real.pi * (f p : ℂ) * Complex.I)) := fun f hf =>
    (Complex.continuous_exp.comp ((continuous_const.mul (Complex.continuous_ofReal.comp hf)).mul continuous_const)).measurable
  unfold uHoriz
  have hset : MeasurableSet {z : Fin 2 → ℝ | 0 ≤ z 0 ∧ 0 ≤ z 1 ∧ z 1 ≤ L} :=
    (isClosed_le continuous_const (continuous_apply 0)).measurableSet.inter
      ((isClosed_le continuous_const (continuous_apply 1)).measurableSet.inter
        (isClosed_le (continuous_apply 1) continuous_const).measurableSet)
  refine (measurable_const.add (((hcexp_m (fun z => z 0) (continuous_apply 0)).sub measurable_const).indicator hset)).add ?_
  refine Finset.measurable_sum P.squares fun q _ => ?_
  unfold sqHorizJump
  have hc1 : Continuous (fun z : Fin 2 → ℝ => Complex.exp (2 * Real.pi * ((z 0 : ℂ) - (q.canonLocal z 0 : ℂ) - 1 / 2) * Complex.I)) :=
    Complex.continuous_exp.comp ((continuous_const.mul (((Complex.continuous_ofReal.comp (continuous_apply 0)).sub
      (Complex.continuous_ofReal.comp (q.canonLocal_continuous 0))).sub continuous_const)).mul continuous_const)
  exact (hc1.measurable.sub (hcexp_m (fun z => z 0) (continuous_apply 0))).indicator q.openRegion_measurableSet

private theorem uVert_measurable {L : ℝ} (P : Packing L) : Measurable (uVert P) := by
  have hcexp_m : ∀ f : (Fin 2 → ℝ) → ℝ, Continuous f →
      Measurable (fun p => Complex.exp (2 * Real.pi * (f p : ℂ) * Complex.I)) := fun f hf =>
    (Complex.continuous_exp.comp ((continuous_const.mul (Complex.continuous_ofReal.comp hf)).mul continuous_const)).measurable
  unfold uVert
  have hset : MeasurableSet {z : Fin 2 → ℝ | 0 ≤ z 1 ∧ 0 ≤ z 0 ∧ z 0 ≤ L} :=
    (isClosed_le continuous_const (continuous_apply 1)).measurableSet.inter
      ((isClosed_le continuous_const (continuous_apply 0)).measurableSet.inter
        (isClosed_le (continuous_apply 0) continuous_const).measurableSet)
  refine (measurable_const.add (((hcexp_m (fun z => z 1) (continuous_apply 1)).sub measurable_const).indicator hset)).add ?_
  refine Finset.measurable_sum P.squares fun q _ => ?_
  unfold sqVertJump
  have hc1 : Continuous (fun z : Fin 2 → ℝ => Complex.exp (2 * Real.pi * ((z 1 : ℂ) - (q.canonLocal z 1 : ℂ) - 1 / 2) * Complex.I)) :=
    Complex.continuous_exp.comp ((continuous_const.mul (((Complex.continuous_ofReal.comp (continuous_apply 1)).sub
      (Complex.continuous_ofReal.comp (q.canonLocal_continuous 1))).sub continuous_const)).mul continuous_const)
  exact (hc1.measurable.sub (hcexp_m (fun z => z 1) (continuous_apply 1))).indicator q.openRegion_measurableSet

/-- Complex exponential Lipschitz bound `‖exp(i θ) - 1‖ ≤ |θ|`. -/
theorem norm_cexp_I_sub_one_le (θ : ℝ) :
    ‖Complex.exp ((θ : ℂ) * Complex.I) - 1‖ ≤ |θ| := by
  have hhd : ∀ t ∈ Set.uIcc (0 : ℝ) θ,
      HasDerivAt (fun r : ℝ => Complex.exp ((r : ℂ) * Complex.I))
        (Complex.I * Complex.exp ((t : ℂ) * Complex.I)) t := fun t _ => by
    have h1 := (hasDerivAt_ofReal_comp' (hasDerivAt_id' t)).mul_const Complex.I
    have h2 := h1.cexp
    refine h2.congr_deriv ?_; push_cast; ring
  have hci : IntervalIntegrable (fun t : ℝ => Complex.I * Complex.exp ((t : ℂ) * Complex.I)) volume 0 θ :=
    (continuous_const.mul (Complex.continuous_exp.comp (Complex.continuous_ofReal.mul continuous_const))).intervalIntegrable 0 θ
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hhd hci
  rw [Complex.ofReal_zero, zero_mul, Complex.exp_zero] at hftc
  rw [← hftc]
  have hbd := intervalIntegral.norm_integral_le_of_norm_le_const (f := fun t : ℝ => Complex.I * Complex.exp ((t : ℂ) * Complex.I))
    (a := (0 : ℝ)) (b := θ) (C := 1)
    (fun t _ => by rw [norm_mul, Complex.norm_I, one_mul]; exact (Complex.norm_exp_ofReal_mul_I t).le)
  simpa [sub_zero, mul_one] using hbd

/-- Every point in `q.openRegion` for `q ∈ P.squares` has strictly positive coordinates. -/
private theorem packing_openRegion_pos_coord {L : ℝ} (P : Packing L) {q : UnitSquare}
    (hq : q ∈ P.squares) {p : Fin 2 → ℝ} (hp : p ∈ q.openRegion) (a : Fin 2) : 0 < p a := by
  rcases Metric.isOpen_iff.mp q.openRegion_isOpen p hp with ⟨r, hr0, hr_sub⟩
  have hmem : p - (r / 2) • stdBasis2 a ∈ q.openRegion := hr_sub (by
    rw [Metric.mem_ball, dist_eq_norm, sub_sub_cancel_left, norm_neg, norm_smul, Real.norm_eq_abs, abs_of_pos (half_pos hr0)]
    have hstd : ‖stdBasis2 a‖ ≤ 1 := by
      rw [pi_norm_le_iff_of_nonneg zero_le_one]; intro i; fin_cases a <;> fin_cases i <;> simp [stdBasis2]
    nlinarith)
  have hin := P.inBox q hq _ hmem
  have hge : 0 ≤ (p - (r / 2) • stdBasis2 a) a := by fin_cases a; exact hin.1; exact hin.2.2.1
  simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul, stdBasis2, ↓reduceIte, mul_one] at hge
  linarith

/-! ## Section 2: Good-Trajectory Phase Accuracy -/

/-- Good-trajectory `L¹` phase accuracy: for both axes `ax ∈ {0, 1}` and every `x ∈ [0, L]`,
`∫ y in Set.Icc 0 L \ EbadAx P τ ax x, ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖ ≤ C_fl_acc * D`. -/
theorem goodTrajectory_accuracy {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) (ax : Fin 2) {x : ℝ} (hx : x ∈ Set.Icc (0 : ℝ) L) :
    let D := wastedArea P
    IntegrableOn (fun y : ℝ => ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖)
      (Set.Icc (0 : ℝ) L \ EbadAx P τ ax x) volume ∧
    ∫ y in Set.Icc (0 : ℝ) L \ EbadAx P τ ax x,
      ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖ ≤ C_fl_acc * D := by
  intro D
  classical
  have hvh := vTau_hTau_props hL hτ0 hτ1 P
  have hode := wHV_tau_ode_hyps hL hτ0 hτ1 P
  have hM := hode.1; have hH := hode.2.1; have hV := hode.2.2
  have hbad := badSets_and_liouville hL hτ0 hτ1 P ax
  have hu_props := uHoriz_uVert_props P
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hC2_nn : 0 ≤ C_con := C_con_pos.le
  have hE_meas : MeasurableSet (EbadAx P τ ax x) := (hbad.2.2.1 x hx).1
  let Gx : Set ℝ := Set.Icc (0 : ℝ) L \ EbadAx P τ ax x
  have hGx_meas : MeasurableSet Gx := measurableSet_Icc.diff hE_meas
  have hGx_fin : volume Gx < ⊤ := lt_of_le_of_lt (measure_mono Set.sdiff_subset) (by rw [Real.volume_Icc]; exact ENNReal.ofReal_lt_top)
  have hw_hyps : Continuous (Function.uncurry (wAx P τ ax)) ∧ Continuous (Function.uncurry (wyAx P τ ax)) ∧
      (∀ t y, |wAx P τ ax t y| ≤ 3 * τ) ∧
      (∀ t y, HasDerivAt (wAx P τ ax t) (wyAx P τ ax t y) y) ∧
      (∀ t y, |wyAx P τ ax t y| ≤ 60 * K1_mol2D * τ) ∧
      (∀ t y₁ y₂, |wyAx P τ ax t y₁ - wyAx P τ ax t y₂| ≤ (1200 * K2_mol2D * τ) * |y₁ - y₂|) := by
    fin_cases ax
    · have hw0 : wAx P τ ((fun i => i) ⟨0, by decide⟩) = wH_tau P τ := funext fun _ => funext fun _ => rfl
      have hwy0 : wyAx P τ ((fun i => i) ⟨0, by decide⟩) = wHy_tau P τ := funext fun _ => funext fun _ => rfl
      rw [hw0, hwy0]; exact hH
    · have hw1 : wAx P τ ((fun i => i) ⟨1, by decide⟩) = wV_tau P τ := funext fun _ => funext fun _ => rfl
      have hwy1 : wyAx P τ ((fun i => i) ⟨1, by decide⟩) = wVx_tau P τ := funext fun _ => funext fun _ => rfl
      rw [hw1, hwy1]; exact hV
  have hw_lip : ∀ t y₁ y₂, |wAx P τ ax t y₁ - wAx P τ ax t y₂| ≤ (60 * K1_mol2D * τ) * |y₁ - y₂| := fun t y₁ y₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun y _ => (hw_hyps.2.2.2.1 t y).differentiableAt)
      (fun y _ => by rw [(hw_hyps.2.2.2.1 t y).deriv, Real.norm_eq_abs]; exact hw_hyps.2.2.2.2.1 t y)
      convex_univ (Set.mem_univ y₂) (Set.mem_univ y₁)
    simpa [Real.norm_eq_abs] using h
  have hsg := flow1D_semigroup_and_lip hw_hyps.1 hM.1 hM.2.2.1 hw_hyps.2.2.1 hw_lip
  have hcov := flow1D_changeOfVariables_and_liouville hw_hyps.1 hw_hyps.2.1 hM.1 hM.2.2.1 hM.2.2.2
    hw_hyps.2.2.1 hw_hyps.2.2.2.1 hw_hyps.2.2.2.2.1 hw_hyps.2.2.2.2.2
  have hpt_cont : Continuous (fun p : ℝ × ℝ => ptAx ax p.1 p.2) := by
    fin_cases ax
    · exact continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
    · exact continuous_pi fun i => by fin_cases i; exact continuous_snd; exact continuous_fst
  have hpt_e := ptAxEquiv_measurePreserving ax
  have hpt_mp : MeasurePreserving (fun p : ℝ × ℝ => ptAx ax p.1 p.2) volume volume := by
    have hfn : (fun p : ℝ × ℝ => ptAx ax p.1 p.2) = ptAxEquiv ax := funext fun p => (ptAxEquiv_apply ax p).symm
    rw [hfn]; exact hpt_e
  have hflow_c : Continuous (fun p : ℝ × ℝ => flowAx P τ ax p.1 p.2) := hsg.2.2.2.2.1 (-2)
  have hflow_s : ∀ y₀ : ℝ, Continuous (fun s => flowAx P τ ax s y₀) := fun y₀ => by
    have h1 := hflow_c.comp (continuous_id.prodMk (continuous_const (y := y₀)))
    exact h1
  have hflow_y : ∀ s : ℝ, Continuous (fun y₀ => flowAx P τ ax s y₀) := fun s => by
    have h1 := hflow_c.comp ((continuous_const (y := s)).prodMk continuous_id)
    exact h1
  have hinit_c : Continuous (fun p : ℝ × ℝ => initAx P τ ax p.1 p.2) := hsg.2.2.2.2.2 (-2)
  have hphi_c : Continuous (phiAx P τ ax) := by
    have hd := (phiHoriz_phiVert_derivs hL hτ0 hτ1 P).1
    fin_cases ax; exact hd.1; exact hd.2.1
  have hwP_c : Continuous (wPhaseAx P τ ax) := by
    fin_cases ax <;>
      exact Complex.continuous_exp.comp (((continuous_const.mul (Complex.continuous_ofReal.comp hphi_c)).mul continuous_const).neg)
  have hwP_norm : ∀ p, ‖wPhaseAx P τ ax p‖ = 1 := fun p => by
    fin_cases ax
    · simp only [Fin.zero_eta, Fin.isValue, wPhaseAx, wHoriz, ↓reduceIte]
      rw [show -(2 * (Real.pi : ℂ) * (phiHoriz P τ p : ℂ) * Complex.I) = (((-(2 * Real.pi * phiHoriz P τ p) : ℝ) : ℂ) * Complex.I) by push_cast; ring, Complex.norm_exp_ofReal_mul_I]
    · simp only [Fin.mk_one, Fin.isValue, wPhaseAx, wVert, Fin.reduceEq, ↓reduceIte]
      rw [show -(2 * (Real.pi : ℂ) * (phiVert P τ p : ℂ) * Complex.I) = (((-(2 * Real.pi * phiVert P τ p) : ℝ) : ℂ) * Complex.I) by push_cast; ring, Complex.norm_exp_ofReal_mul_I]
  have hu_meas : Measurable (uAx P ax) := by
    fin_cases ax
    · change Measurable (uHoriz P); exact uHoriz_measurable P
    · change Measurable (uVert P); exact uVert_measurable P
  have hu_norm : ∀ p, ‖uAx P ax p‖ = 1 := fun p => by
    fin_cases ax; exact (hu_props.1 p).1; exact (hu_props.1 p).2
  have hint_Gx : IntegrableOn (fun y : ℝ => ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖) Gx volume := by
    refine (integrableOn_const (C := (2 : ℝ)) hGx_fin.ne).mono'
      (((hu_meas.comp (hpt_cont.comp (continuous_const.prodMk continuous_id)).measurable).sub
        (hwP_c.comp (hpt_cont.comp (continuous_const.prodMk continuous_id))).measurable).norm.aestronglyMeasurable)
      (Eventually.of_forall fun y => ?_)
    rw [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)]
    calc ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖
        ≤ ‖uAx P ax (ptAx ax x y)‖ + ‖wPhaseAx P τ ax (ptAx ax x y)‖ := norm_sub_le _ _
      _ = 2 := by rw [hu_norm, hwP_norm]; norm_num
  refine ⟨hint_Gx, ?_⟩
  refine le_of_forall_pos_le_add fun η hη => ?_
  let M_eps : ℝ := 200 * L + 2000 * (P.squares.card : ℝ) + 1
  have hMe_pos : 0 < M_eps := by dsimp only [M_eps]; positivity
  obtain ⟨ε, hε0, hε1, hε10, hεM⟩ : ∃ ε : ℝ, 0 < ε ∧ ε ≤ 1 / 20 ∧ ε ≤ 1 / 10 ∧ M_eps * ε ≤ η := by
    refine ⟨min (1 / 20 : ℝ) (η / M_eps), lt_min (by norm_num) (div_pos hη hMe_pos),
      min_le_left _ _, (min_le_left _ _).trans (by norm_num), ?_⟩
    calc M_eps * min (1 / 20 : ℝ) (η / M_eps)
        ≤ M_eps * (η / M_eps) := mul_le_mul_of_nonneg_left (min_le_right _ _) hMe_pos.le
      _ = η := mul_div_cancel₀ η hMe_pos.ne'
  have hbb := boxBump1D_props hε0 hε10
  have hη_c : Continuous eta9 := continuous_iff_continuousAt.mpr fun s => (eta9_hasDerivAt_all s).1.continuousAt
  have hη1_c : Continuous eta9_d1 := continuous_iff_continuousAt.mpr fun s => (eta9_hasDerivAt_all s).2.1.continuousAt
  have huEps_c : Continuous (uAxEps P ax ε) := by
    unfold uAxEps
    have hax_c : Continuous (fun p : Fin 2 → ℝ => p ax) := continuous_apply ax
    have hcexp_c : ∀ f : (Fin 2 → ℝ) → ℝ, Continuous f → Continuous (fun p => Complex.exp (2 * Real.pi * (f p : ℂ) * Complex.I)) := fun f hf =>
      Complex.continuous_exp.comp ((continuous_const.mul (Complex.continuous_ofReal.comp hf)).mul continuous_const)
    refine (continuous_const.add ((Complex.continuous_ofReal.comp (hη_c.comp ((hax_c.add continuous_const).div_const ε))).mul
      ((hcexp_c (fun p => p ax) hax_c).sub continuous_const))).add ?_
    refine continuous_finset_sum_C P.squares fun q _ => ?_
    have hcan0 := q.canonLocal_continuous 0
    have hcan1 := q.canonLocal_continuous 1
    have hcanA := q.canonLocal_continuous ax
    exact (Complex.continuous_ofReal.comp ((hbb.1.comp hcan0).mul (hbb.1.comp hcan1))).mul
      ((hcexp_c (fun p => p ax - q.canonLocal p ax - 1 / 2) ((hax_c.sub hcanA).sub continuous_const)).sub
       (hcexp_c (fun p => p ax) hax_c))
  let Gx_open : Set ℝ := Set.Ioo (0 : ℝ) L \ EbadAx P τ ax x
  have hGx_ae : Gx_open =ᵐ[volume] Gx := by
    have hsub : Gx \ Gx_open ⊆ ({0, L} : Set ℝ) := by
      rintro y ⟨⟨hyI, hyE⟩, hnot⟩
      by_contra hne
      apply hnot; refine ⟨⟨lt_of_le_of_ne hyI.1 (fun h => hne (Or.inl h.symm)),
        lt_of_le_of_ne hyI.2 (fun h => hne (Or.inr h))⟩, hyE⟩
    have hnull : volume (Gx \ Gx_open) = 0 :=
      measure_mono_null hsub (measure_union_null Real.volume_singleton Real.volume_singleton)
    have hsub2 : Gx_open ⊆ Gx := Set.sdiff_subset_sdiff_left Set.Ioo_subset_Icc_self
    exact ae_eq_set.mpr ⟨measure_mono_null (Set.sdiff_eq_empty.mpr hsub2 ▸ subset_rfl) measure_empty, hnull⟩
  have hGx_open_meas : MeasurableSet Gx_open := measurableSet_Ioo.diff hE_meas
  let G0 : Set ℝ := (initAx P τ ax x) '' Gx_open
  have hG0_meas : MeasurableSet G0 := by
    have hpre : G0 = (flowAx P τ ax x) ⁻¹' Gx_open := by
      ext y₀; constructor
      · rintro ⟨y, hy, rfl⟩; show flowAx P τ ax x (initAx P τ ax x y) ∈ Gx_open
        unfold flowAx initAx; rwa [hsg.2.2.2.1 (-2) x y]
      · intro hy; exact ⟨flowAx P τ ax x y₀, hy, hsg.2.2.1 (-2) x y₀⟩
    rw [hpre]; exact (hflow_y x).measurable hGx_open_meas
  have hG0_img : (flow1D (wAx P τ ax) (-2) x) '' G0 = Gx_open := by
    ext y; constructor
    · rintro ⟨_, ⟨y', hy', rfl⟩, rfl⟩; unfold initAx; rwa [hsg.2.2.2.1 (-2) x y']
    · intro hy; exact ⟨initAx P τ ax x y, ⟨y, hy, rfl⟩, hsg.2.2.2.1 (-2) x y⟩
  have hG0_props : ∀ y₀ ∈ G0, y₀ ∉ badSetAx P τ ax ∧
      (∀ s ∈ Set.Icc (-2 : ℝ) x, 0 < flowAx P τ ax s y₀ ∧ flowAx P τ ax s y₀ < L ∧
        (1 / 2 : ℝ) ≤ jacAx P τ ax s y₀ ∧ jacAx P τ ax s y₀ ≤ 2 ∧
        sTildeAlpha P (2 * τ) (ptAx ax s (flowAx P τ ax s y₀)) < τ / 2) := fun y₀ hy₀ => by
    rcases hy₀ with ⟨y, ⟨hyI, hyE⟩, rfl⟩
    have hnb : initAx P τ ax x y ∉ badSetAx P τ ax := fun hb =>
      hyE ⟨initAx P τ ax x y, hb, hsg.2.2.2.1 (-2) x y⟩
    refine ⟨hnb, fun s hs => ?_⟩
    have hs_big : s ∈ Set.Icc (-2 : ℝ) (L + 2) := ⟨hs.1, by linarith [hs.2, hx.2]⟩
    have hJ := hbad.2.2.2 (initAx P τ ax x y) hnb s hs_big
    have hne0 : ∀ t ∈ Set.Icc (-2 : ℝ) x, flowAx P τ ax t (initAx P τ ax x y) ≠ 0 := fun t ht h0 => by
      apply hnb; right; left
      refine ⟨t, ⟨ht.1, by linarith [ht.2, hx.2]⟩, ?_⟩
      show initAx P τ ax t 0 = initAx P τ ax x y
      rw [← h0]; exact hsg.2.2.1 (-2) t _
    have hneL : ∀ t ∈ Set.Icc (-2 : ℝ) x, flowAx P τ ax t (initAx P τ ax x y) ≠ L := fun t ht hL0 => by
      apply hnb; right; right
      refine ⟨t, ⟨ht.1, by linarith [ht.2, hx.2]⟩, ?_⟩
      show flow1D (wAx P τ ax) t (-2) L = initAx P τ ax x y
      calc flow1D (wAx P τ ax) t (-2) L
          = flow1D (wAx P τ ax) t (-2) (flowAx P τ ax t (initAx P τ ax x y)) := by rw [hL0]
        _ = initAx P τ ax x y := hsg.2.2.1 (-2) t _
    have hcont_t : Continuous (fun t => flowAx P τ ax t (initAx P τ ax x y)) :=
      hflow_s (initAx P τ ax x y)
    have hval_x : flowAx P τ ax x (initAx P τ ax x y) = y := hsg.2.2.2.1 (-2) x y
    have hgt0 : 0 < flowAx P τ ax s (initAx P τ ax x y) := by
      by_contra hle; push Not at hle
      have h0mem : (0 : ℝ) ∈ Set.Icc (flowAx P τ ax s (initAx P τ ax x y)) (flowAx P τ ax x (initAx P τ ax x y)) :=
        ⟨hle, hval_x.symm ▸ hyI.1.le⟩
      rcases intermediate_value_Icc hs.2 hcont_t.continuousOn h0mem with ⟨t, ht, ht0⟩
      exact hne0 t ⟨hs.1.trans ht.1, ht.2⟩ ht0
    have hltL : flowAx P τ ax s (initAx P τ ax x y) < L := by
      by_contra hge; push Not at hge
      have hLmem : L ∈ Set.Icc (flowAx P τ ax x (initAx P τ ax x y)) (flowAx P τ ax s (initAx P τ ax x y)) :=
        ⟨hval_x.symm ▸ hyI.2.le, hge⟩
      rcases intermediate_value_Icc' hs.2 hcont_t.continuousOn hLmem with ⟨t, ht, htL⟩
      exact hneL t ⟨hs.1.trans ht.1, ht.2⟩ htL
    exact ⟨hgt0, hltL, hJ.1, hJ.2.1, hJ.2.2⟩
  -- Quarter-disk exclusion: no good point enters `q.closedRegion` when `sinTilt q.angle ≥ 2 τ`
  have hqd_excl : ∀ q ∈ P.squares, ∀ p : Fin 2 → ℝ, 2 * τ ≤ sinTilt q.angle →
      p ∈ q.closedRegion → τ / 2 ≤ sTildeAlpha P (2 * τ) p := fun q hq p hsin hp => by
    unfold sTildeAlpha; rw [smoothTileField_eq_sum]
    have hw_nn : ∀ q' : UnitSquare, 0 ≤ truncSinWeight (2 * τ) q'.angle := fun q' =>
      le_min (sinTilt_bounds _).1 (by positivity)
    have hwi : truncSinWeight (2 * τ) q.angle = 2 * τ := by
      unfold truncSinWeight; exact min_eq_right hsin
    have hsingle := Finset.single_le_sum
      (f := fun q' : UnitSquare => truncSinWeight (2 * τ) q'.angle * ∫ y in q'.openRegion, mol2D (1 / 20) (p - y))
      (fun q' _ => mul_nonneg (hw_nn q') (setIntegral_nonneg q'.openRegion_measurableSet fun _ _ => mol2D_nonneg (by norm_num) _))
      hq
    rw [hwi] at hsingle
    have hqd := quarter_disk_lemma q (by norm_num : (0 : ℝ) < 1 / 20) (by norm_num) hp
    linarith [mul_le_mul_of_nonneg_left hqd (by positivity : (0 : ℝ) ≤ 2 * τ)]
  -- Step A: Slice difference `∫ y in Gx_open, ‖uAx - uAxEps‖ ≤ 30 * P.squares.card * ε`
  have hStepA : ∫ y in Gx_open, ‖uAx P ax (ptAx ax x y) - uAxEps P ax ε (ptAx ax x y)‖ ≤ 30 * (P.squares.card : ℝ) * ε := by
    have hpt_diff : ∀ y ∈ Gx_open,
        ‖uAx P ax (ptAx ax x y) - uAxEps P ax ε (ptAx ax x y)‖ ≤
          ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle < 2 * τ),
            q.openRegion.indicator (fun p =>
              if 1 / 2 - ε < |q.canonLocal p (transAx ax)| then (2 : ℝ)
              else if 1 / 2 - ε < |q.canonLocal p ax| then 8 * ε else 0) (ptAx ax x y) := fun y hy => by
      let p : Fin 2 → ℝ := ptAx ax x y
      have hp_ax : p ax = x := by fin_cases ax <;> simp [p, ptAx]
      have hge1 : 1 ≤ (p ax + ε) / ε := by rw [le_div_iff₀ hε0, hp_ax]; linarith [hx.1]
      have hη1 : eta9 ((p ax + ε) / ε) = 1 := by
        unfold eta9; simp only [show ¬ ((p ax + ε) / ε ≤ 1 / 2) by linarith, hge1, ↓reduceIte]
      have hy0_mem : initAx P τ ax x y ∈ G0 := ⟨y, hy, rfl⟩
      have hsT_lt : sTildeAlpha P (2 * τ) p < τ / 2 := by
        have h := (hG0_props _ hy0_mem).2 x ⟨by linarith [hx.1], le_rfl⟩
        have hinv_xy : flowAx P τ ax x (initAx P τ ax x y) = y := hsg.2.2.2.1 (-2) x y
        simpa only [p, hinv_xy] using h.2.2.2.2
      by_cases hex : ∃ q ∈ P.squares, p ∈ q.openRegion
      · rcases hex with ⟨q, hq, hqp⟩
        have hsin_lt : sinTilt q.angle < 2 * τ := by
          by_contra hge; push Not at hge
          linarith [hqd_excl q hq p hge (q.openRegion_subset_closedRegion hqp)]
        have hother_zero : ∀ q' ∈ P.squares, q' ≠ q →
            boxBump1D ε (q'.canonLocal p 0) * boxBump1D ε (q'.canonLocal p 1) = 0 := fun q' hq' hne => by
          have hnot : p ∉ q'.openRegion := fun h' => Set.disjoint_left.mp (P.pairwiseDisjoint hq' hq hne) h' hqp
          rw [(q'.mem_regions_iff_canonLocal p).1] at hnot
          have hge : 1 / 2 ≤ |q'.canonLocal p 0| ∨ 1 / 2 ≤ |q'.canonLocal p 1| := by
            by_contra hlt; push Not at hlt; exact hnot hlt
          rcases hge with h0 | h1
          · rw [hbb.2.2.2.2.1 _ h0, zero_mul]
          · rw [hbb.2.2.2.2.1 _ h1, mul_zero]
        have hu_eq : uAx P ax p = Complex.exp (2 * Real.pi * ((p ax - q.canonLocal p ax - 1 / 2 : ℝ) : ℂ) * Complex.I) := by
          fin_cases ax
          · simpa [uAx] using (hu_props.2.2.2.1 q hq p hqp).1
          · simpa [uAx] using (hu_props.2.2.2.1 q hq p hqp).2
        have huEps_eq : uAxEps P ax ε p =
            Complex.exp (2 * Real.pi * (p ax : ℂ) * Complex.I) +
            ((boxBump1D ε (q.canonLocal p 0) * boxBump1D ε (q.canonLocal p 1) : ℝ) : ℂ) *
              (Complex.exp (2 * Real.pi * ((p ax - q.canonLocal p ax - 1 / 2 : ℝ) : ℂ) * Complex.I) -
               Complex.exp (2 * Real.pi * (p ax : ℂ) * Complex.I)) := by
          unfold uAxEps; rw [hη1, Complex.ofReal_one, one_mul, add_sub_cancel]
          rw [Finset.sum_eq_single q (fun q' hq' hne => by rw [hother_zero q' hq' hne, Complex.ofReal_zero, zero_mul])
            (fun h => absurd hq h)]
        let b0 := boxBump1D ε (q.canonLocal p 0)
        let b1 := boxBump1D ε (q.canonLocal p 1)
        have hdiff_eq : uAx P ax p - uAxEps P ax ε p =
            ((1 - b0 * b1 : ℝ) : ℂ) *
              (Complex.exp (2 * Real.pi * ((p ax - q.canonLocal p ax - 1 / 2 : ℝ) : ℂ) * Complex.I) -
               Complex.exp (2 * Real.pi * (p ax : ℂ) * Complex.I)) := by
          rw [hu_eq, huEps_eq]; push_cast; ring
        have h1b : 0 ≤ 1 - b0 * b1 ∧ 1 - b0 * b1 ≤ 1 := by
          have hb0 := hbb.2.2.2.1 (q.canonLocal p 0)
          have hb1 := hbb.2.2.2.1 (q.canonLocal p 1)
          exact ⟨by nlinarith, by nlinarith⟩
        have hterm_le : ‖uAx P ax p - uAxEps P ax ε p‖ ≤
            (if 1 / 2 - ε < |q.canonLocal p (transAx ax)| then (2 : ℝ)
             else if 1 / 2 - ε < |q.canonLocal p ax| then 8 * ε else 0) := by
          rw [hdiff_eq, norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg h1b.1]
          by_cases hT : 1 / 2 - ε < |q.canonLocal p (transAx ax)|
          · simp only [hT, ↓reduceIte]
            have h2 : ‖Complex.exp (2 * Real.pi * ((p ax - q.canonLocal p ax - 1 / 2 : ℝ) : ℂ) * Complex.I) -
                Complex.exp (2 * Real.pi * (p ax : ℂ) * Complex.I)‖ ≤ 2 := by
              refine (norm_sub_le _ _).trans ?_
              have hn1 : ‖Complex.exp (2 * Real.pi * ((p ax - q.canonLocal p ax - 1 / 2 : ℝ) : ℂ) * Complex.I)‖ = 1 := by
                rw [show (2 * (Real.pi : ℂ) * ((p ax - q.canonLocal p ax - 1 / 2 : ℝ) : ℂ) * Complex.I) =
                  (((2 * Real.pi * (p ax - q.canonLocal p ax - 1 / 2) : ℝ) : ℂ) * Complex.I) by push_cast; ring,
                  Complex.norm_exp_ofReal_mul_I]
              have hn2 : ‖Complex.exp (2 * Real.pi * (p ax : ℂ) * Complex.I)‖ = 1 := by
                rw [show (2 * (Real.pi : ℂ) * (p ax : ℂ) * Complex.I) = (((2 * Real.pi * p ax : ℝ) : ℂ) * Complex.I) by push_cast; ring,
                  Complex.norm_exp_ofReal_mul_I]
              rw [hn1, hn2]; norm_num
            nlinarith
          · simp only [hT, ↓reduceIte]; push Not at hT
            by_cases hL_c : 1 / 2 - ε < |q.canonLocal p ax|
            · simp only [hL_c, ↓reduceIte]
              let tL := q.canonLocal p ax
              have htL_lt : |tL| < 1 / 2 := by
                have h := (q.mem_regions_iff_canonLocal p).1.mp hqp
                fin_cases ax; exact h.1; exact h.2
              have hdist_int : ∃ k : ℤ, |tL + 1 / 2 - (k : ℝ)| ≤ ε := by
                rcases le_or_gt 0 tL with h0 | h0
                · refine ⟨1, ?_⟩; rw [abs_of_nonneg h0] at hL_c htL_lt; rw [Int.cast_one, abs_le]; constructor <;> linarith
                · refine ⟨0, ?_⟩; rw [abs_of_neg h0] at hL_c htL_lt; rw [Int.cast_zero, sub_zero, abs_le]; constructor <;> linarith
              rcases hdist_int with ⟨k, hk⟩
              have hexp_eq : Complex.exp (2 * Real.pi * ((p ax - tL - 1 / 2 : ℝ) : ℂ) * Complex.I) -
                  Complex.exp (2 * Real.pi * (p ax : ℂ) * Complex.I) =
                  Complex.exp (2 * Real.pi * (p ax : ℂ) * Complex.I) *
                    (Complex.exp (((-(2 * Real.pi * (tL + 1 / 2 - (k : ℝ))) : ℝ) : ℂ) * Complex.I) - 1) := by
                rw [mul_sub, mul_one, ← Complex.exp_add]
                congr 1
                have hk_per : Complex.exp (2 * Real.pi * (p ax : ℂ) * Complex.I +
                    ((-(2 * Real.pi * (tL + 1 / 2 - (k : ℝ))) : ℝ) : ℂ) * Complex.I) =
                    Complex.exp (2 * Real.pi * ((p ax - tL - 1 / 2 : ℝ) : ℂ) * Complex.I + (k : ℂ) * (2 * Real.pi * Complex.I)) := by
                  congr 1; push_cast; ring
                rw [hk_per, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one]
              rw [hexp_eq, norm_mul,
                show (2 * (Real.pi : ℂ) * (p ax : ℂ) * Complex.I) = (((2 * Real.pi * p ax : ℝ) : ℂ) * Complex.I) by push_cast; ring,
                Complex.norm_exp_ofReal_mul_I, one_mul]
              have hbd : ‖Complex.exp (((-(2 * Real.pi * (tL + 1 / 2 - (k : ℝ))) : ℝ) : ℂ) * Complex.I) - 1‖ ≤ 8 * ε := by
                refine (norm_cexp_I_sub_one_le (-(2 * Real.pi * (tL + 1 / 2 - (k : ℝ))))).trans ?_
                rw [abs_neg, abs_mul, abs_of_pos (by positivity : (0 : ℝ) < 2 * Real.pi)]
                have hpi : 2 * Real.pi ≤ 8 := by linarith [Real.pi_lt_four]
                nlinarith [abs_nonneg (tL + 1 / 2 - (k : ℝ)), hk]
              nlinarith [norm_nonneg (Complex.exp (((-(2 * Real.pi * (tL + 1 / 2 - (k : ℝ))) : ℝ) : ℂ) * Complex.I) - 1)]
            · simp only [hL_c, ↓reduceIte]; push Not at hL_c
              have hb0_1 : b0 = 1 := by
                dsimp only [b0]; apply hbb.2.2.2.2.2.1; fin_cases ax; exact hL_c; exact hT
              have hb1_1 : b1 = 1 := by
                dsimp only [b1]; apply hbb.2.2.2.2.2.1; fin_cases ax; exact hT; exact hL_c
              rw [hb0_1, hb1_1]; norm_num
        have hmem_f : q ∈ P.squares.filter (fun q' => sinTilt q'.angle < 2 * τ) :=
          Finset.mem_filter.mpr ⟨hq, hsin_lt⟩
        have hsingle := Finset.single_le_sum
          (f := fun q' => q'.openRegion.indicator (fun z =>
            if 1 / 2 - ε < |q'.canonLocal z (transAx ax)| then (2 : ℝ)
            else if 1 / 2 - ε < |q'.canonLocal z ax| then 8 * ε else 0) p)
          (fun q' _ => Set.indicator_nonneg (fun z _ => by split_ifs; norm_num; positivity; rfl) p) hmem_f
        rw [Set.indicator_of_mem hqp] at hsingle
        exact hterm_le.trans hsingle
      · push Not at hex
        have hother_zero : ∀ q' ∈ P.squares,
            boxBump1D ε (q'.canonLocal p 0) * boxBump1D ε (q'.canonLocal p 1) = 0 := fun q' hq' => by
          have hnot := hex q' hq'; rw [(q'.mem_regions_iff_canonLocal p).1] at hnot
          have hge : 1 / 2 ≤ |q'.canonLocal p 0| ∨ 1 / 2 ≤ |q'.canonLocal p 1| := by
            by_contra hlt; push Not at hlt; exact hnot hlt
          rcases hge with h0 | h1
          · rw [hbb.2.2.2.2.1 _ h0, zero_mul]
          · rw [hbb.2.2.2.2.1 _ h1, mul_zero]
        have hu_eq : uAx P ax p = Complex.exp (2 * Real.pi * (p ax : ℂ) * Complex.I) := by
          fin_cases ax
          · simp only [Fin.zero_eta, Fin.isValue, uAx, ↓reduceIte]; unfold uHoriz sqHorizJump
            rw [Finset.sum_eq_zero fun q' hq' => Set.indicator_of_notMem (hex q' hq') _, add_zero,
              Set.indicator_of_mem (show p ∈ {z : Fin 2 → ℝ | 0 ≤ z 0 ∧ 0 ≤ z 1 ∧ z 1 ≤ L} from
                ⟨by simpa [p, ptAx, vec2] using hx.1, by simpa [p, ptAx, vec2] using hy.1.1.le, by simpa [p, ptAx, vec2] using hy.1.2.le⟩),
              add_sub_cancel]
          · simp only [Fin.mk_one, Fin.isValue, uAx, Fin.reduceEq, ↓reduceIte]; unfold uVert sqVertJump
            rw [Finset.sum_eq_zero fun q' hq' => Set.indicator_of_notMem (hex q' hq') _, add_zero,
              Set.indicator_of_mem (show p ∈ {z : Fin 2 → ℝ | 0 ≤ z 1 ∧ 0 ≤ z 0 ∧ z 0 ≤ L} from
                ⟨by simpa [p, ptAx, vec2] using hx.1, by simpa [p, ptAx, vec2] using hy.1.1.le, by simpa [p, ptAx, vec2] using hy.1.2.le⟩),
              add_sub_cancel]
        have huEps_eq : uAxEps P ax ε p = Complex.exp (2 * Real.pi * (p ax : ℂ) * Complex.I) := by
          unfold uAxEps; rw [hη1, Complex.ofReal_one, one_mul, add_sub_cancel,
            Finset.sum_eq_zero fun q' hq' => by rw [hother_zero q' hq', Complex.ofReal_zero, zero_mul], add_zero]
        rw [hu_eq, huEps_eq, sub_self, norm_zero]
        exact Finset.sum_nonneg fun q' _ => Set.indicator_nonneg (fun z _ => by split_ifs <;> positivity) _
    have hsingle_slice : ∀ q ∈ P.squares.filter (fun q => sinTilt q.angle < 2 * τ),
        IntegrableOn (fun y : ℝ => q.openRegion.indicator (fun p =>
          if 1 / 2 - ε < |q.canonLocal p (transAx ax)| then (2 : ℝ)
          else if 1 / 2 - ε < |q.canonLocal p ax| then 8 * ε else 0) (ptAx ax x y)) Gx_open volume ∧
        ∫ y in Gx_open, q.openRegion.indicator (fun p =>
          if 1 / 2 - ε < |q.canonLocal p (transAx ax)| then (2 : ℝ)
          else if 1 / 2 - ε < |q.canonLocal p ax| then 8 * ε else 0) (ptAx ax x y) ≤ 30 * ε := fun q hqf => by
      have hsin : sinTilt q.angle < 2 * τ := (Finset.mem_filter.mp hqf).2
      have hcos_ge : (1 / 2 : ℝ) ≤ cosTilt q.angle := by
        have hsq := cosTilt_sq_add_sinTilt_sq q.angle
        have hcs := sinTilt_bounds q.angle
        have hc0 : 0 ≤ cosTilt q.angle := by unfold cosTilt; exact le_trans (abs_nonneg _) (le_max_left _ _)
        nlinarith
      have hT_lin : ∀ y : ℝ, q.canonLocal (ptAx ax x y) (transAx ax) =
          cosTilt q.angle * (y - q.center (transAx ax)) +
            (if ax = 0 then -signedSin q.angle else signedSin q.angle) * (x - q.center ax) := fun y => by
        unfold UnitSquare.canonLocal
        fin_cases ax
        · simp [Fin.zero_eta, Fin.isValue, ptAx, transAx, vec2]; ring
        · simp [Fin.mk_one, Fin.isValue, ptAx, transAx, vec2]
      let c := cosTilt q.angle
      let y₀_c : ℝ := q.center (transAx ax) - ((if ax = 0 then -signedSin q.angle else signedSin q.angle) * (x - q.center ax)) / c
      have hT_shift : ∀ y : ℝ, q.canonLocal (ptAx ax x y) (transAx ax) = c * (y - y₀_c) := fun y => by
        rw [hT_lin y]; dsimp only [y₀_c, c]; field_simp [show c ≠ 0 by linarith]; ring
      let I_all : Set ℝ := Set.Icc (y₀_c - 1) (y₀_c + 1)
      let I_pos : Set ℝ := Set.Icc (y₀_c + (1 / 2 - ε) / c) (y₀_c + (1 / 2) / c)
      let I_neg : Set ℝ := Set.Icc (y₀_c - (1 / 2) / c) (y₀_c - (1 / 2 - ε) / c)
      have hpt_y : ∀ y : ℝ, q.openRegion.indicator (fun p =>
          if 1 / 2 - ε < |q.canonLocal p (transAx ax)| then (2 : ℝ)
          else if 1 / 2 - ε < |q.canonLocal p ax| then 8 * ε else 0) (ptAx ax x y) ≤
          2 * I_pos.indicator (fun _ => (1 : ℝ)) y + 2 * I_neg.indicator (fun _ => (1 : ℝ)) y +
            (8 * ε) * I_all.indicator (fun _ => (1 : ℝ)) y := fun y => by
        by_cases hm : ptAx ax x y ∈ q.openRegion
        · rw [Set.indicator_of_mem hm]
          have htT_lt : |c * (y - y₀_c)| < 1 / 2 := by
            rw [← hT_shift y]
            have h := (q.mem_regions_iff_canonLocal _).1.mp hm
            fin_cases ax; exact h.2; exact h.1
          rw [abs_mul, abs_of_pos (by linarith : 0 < c)] at htT_lt
          have hy_all : y ∈ I_all := by
            have h1 : |y - y₀_c| ≤ 1 := by nlinarith [abs_nonneg (y - y₀_c)]
            rcases abs_le.mp h1 with ⟨a1, a2⟩; exact ⟨by linarith, by linarith⟩
          by_cases hT : 1 / 2 - ε < |q.canonLocal (ptAx ax x y) (transAx ax)|
          · simp only [hT, ↓reduceIte]
            have hcpos : 0 < c := by linarith
            rw [hT_shift y, abs_mul, abs_of_pos hcpos] at hT
            rcases le_or_gt 0 (y - y₀_c) with h0 | h0
            · rw [abs_of_nonneg h0] at hT htT_lt
              have hmP : y ∈ I_pos :=
                ⟨by have h1 : (1 / 2 - ε) / c ≤ y - y₀_c := (div_le_iff₀ hcpos).mpr (by linarith); linarith,
                 by have h1 : y - y₀_c ≤ (1 / 2) / c := (le_div_iff₀ hcpos).mpr (by linarith); linarith⟩
              rw [Set.indicator_of_mem hmP]
              have hn1 : 0 ≤ 2 * I_neg.indicator (fun _ => (1 : ℝ)) y := mul_nonneg zero_le_two (Set.indicator_nonneg (fun _ _ => zero_le_one) _)
              have hn2 : 0 ≤ (8 * ε) * I_all.indicator (fun _ => (1 : ℝ)) y := mul_nonneg (mul_nonneg (by norm_num) hε0.le) (Set.indicator_nonneg (fun _ _ => zero_le_one) _)
              linarith
            · rw [abs_of_neg h0] at hT htT_lt
              have hmN : y ∈ I_neg :=
                ⟨by have h1 : y₀_c - y ≤ (1 / 2) / c := (le_div_iff₀ hcpos).mpr (by linarith); linarith,
                 by have h1 : (1 / 2 - ε) / c ≤ y₀_c - y := (div_le_iff₀ hcpos).mpr (by linarith); linarith⟩
              rw [Set.indicator_of_mem hmN]
              have hn1 : 0 ≤ 2 * I_pos.indicator (fun _ => (1 : ℝ)) y := mul_nonneg zero_le_two (Set.indicator_nonneg (fun _ _ => zero_le_one) _)
              have hn2 : 0 ≤ (8 * ε) * I_all.indicator (fun _ => (1 : ℝ)) y := mul_nonneg (mul_nonneg (by norm_num) hε0.le) (Set.indicator_nonneg (fun _ _ => zero_le_one) _)
              linarith
          · simp only [hT, ↓reduceIte]; rw [Set.indicator_of_mem hy_all]
            have hn1 : 0 ≤ 2 * I_pos.indicator (fun _ => (1 : ℝ)) y := mul_nonneg zero_le_two (Set.indicator_nonneg (fun _ _ => zero_le_one) _)
            have hn2 : 0 ≤ 2 * I_neg.indicator (fun _ => (1 : ℝ)) y := mul_nonneg zero_le_two (Set.indicator_nonneg (fun _ _ => zero_le_one) _)
            split_ifs <;> linarith
        · rw [Set.indicator_of_notMem hm]
          have hn1 : 0 ≤ 2 * I_pos.indicator (fun _ => (1 : ℝ)) y := mul_nonneg zero_le_two (Set.indicator_nonneg (fun _ _ => zero_le_one) _)
          have hn2 : 0 ≤ 2 * I_neg.indicator (fun _ => (1 : ℝ)) y := mul_nonneg zero_le_two (Set.indicator_nonneg (fun _ _ => zero_le_one) _)
          have hn3 : 0 ≤ (8 * ε) * I_all.indicator (fun _ => (1 : ℝ)) y := mul_nonneg (mul_nonneg (by norm_num) hε0.le) (Set.indicator_nonneg (fun _ _ => zero_le_one) _)
          linarith
      have hmeas_i : Measurable (fun y : ℝ => q.openRegion.indicator (fun p =>
          if 1 / 2 - ε < |q.canonLocal p (transAx ax)| then (2 : ℝ)
          else if 1 / 2 - ε < |q.canonLocal p ax| then 8 * ε else 0) (ptAx ax x y)) := by
        have hcanA : Continuous (fun y : ℝ => q.canonLocal (ptAx ax x y) ax) :=
          (q.canonLocal_continuous ax).comp (hpt_cont.comp (continuous_const.prodMk continuous_id))
        have hcanT : Continuous (fun y : ℝ => q.canonLocal (ptAx ax x y) (transAx ax)) :=
          (q.canonLocal_continuous (transAx ax)).comp (hpt_cont.comp (continuous_const.prodMk continuous_id))
        have h1 : Measurable (fun y : ℝ => if 1 / 2 - ε < |q.canonLocal (ptAx ax x y) (transAx ax)| then (2 : ℝ)
            else if 1 / 2 - ε < |q.canonLocal (ptAx ax x y) ax| then 8 * ε else 0) :=
          measurable_const.ite (isOpen_lt continuous_const hcanT.abs).measurableSet
            (measurable_const.ite (isOpen_lt continuous_const hcanA.abs).measurableSet measurable_const)
        have hpreQ : MeasurableSet ((fun y : ℝ => ptAx ax x y) ⁻¹' q.openRegion) :=
          (hpt_cont.comp (continuous_const.prodMk continuous_id)).measurable q.openRegion_measurableSet
        have heq : (fun y : ℝ => q.openRegion.indicator (fun p =>
            if 1 / 2 - ε < |q.canonLocal p (transAx ax)| then (2 : ℝ)
            else if 1 / 2 - ε < |q.canonLocal p ax| then 8 * ε else 0) (ptAx ax x y)) =
          ((fun y : ℝ => ptAx ax x y) ⁻¹' q.openRegion).indicator (fun y =>
            if 1 / 2 - ε < |q.canonLocal (ptAx ax x y) (transAx ax)| then (2 : ℝ)
            else if 1 / 2 - ε < |q.canonLocal (ptAx ax x y) ax| then 8 * ε else 0) := by
          funext y; by_cases h : ptAx ax x y ∈ q.openRegion
          · rw [Set.indicator_of_mem h, Set.indicator_of_mem (show y ∈ _ from h)]
          · rw [Set.indicator_of_notMem h, Set.indicator_of_notMem (show y ∉ _ from h)]
        rw [heq]; exact h1.indicator hpreQ
      have hdom_i : Integrable (fun y : ℝ => 2 * I_pos.indicator (fun _ => (1 : ℝ)) y +
          2 * I_neg.indicator (fun _ => (1 : ℝ)) y + (8 * ε) * I_all.indicator (fun _ => (1 : ℝ)) y) volume :=
        (((integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).integrable_indicator measurableSet_Icc).const_mul 2).add
          (((integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).integrable_indicator measurableSet_Icc).const_mul 2) |>.add
          (((integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).integrable_indicator measurableSet_Icc).const_mul (8 * ε))
      have hint_i : Integrable (fun y : ℝ => q.openRegion.indicator (fun p =>
          if 1 / 2 - ε < |q.canonLocal p (transAx ax)| then (2 : ℝ)
          else if 1 / 2 - ε < |q.canonLocal p ax| then 8 * ε else 0) (ptAx ax x y)) volume :=
        hdom_i.mono' hmeas_i.aestronglyMeasurable (Eventually.of_forall fun y => by
          rw [Real.norm_eq_abs, abs_of_nonneg (Set.indicator_nonneg (fun _ _ => by split_ifs <;> positivity) _)]
          exact hpt_y y)
      refine ⟨hint_i.integrableOn, ?_⟩
      have hdom_eval : ∫ y : ℝ, (2 * I_pos.indicator (fun _ => (1 : ℝ)) y +
          2 * I_neg.indicator (fun _ => (1 : ℝ)) y + (8 * ε) * I_all.indicator (fun _ => (1 : ℝ)) y) ≤ 30 * ε := by
        have hiP : Integrable (I_pos.indicator (fun _ => (1 : ℝ))) volume :=
          (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).integrable_indicator measurableSet_Icc
        have hiN : Integrable (I_neg.indicator (fun _ => (1 : ℝ))) volume :=
          (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).integrable_indicator measurableSet_Icc
        have hiA : Integrable (I_all.indicator (fun _ => (1 : ℝ))) volume :=
          (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).integrable_indicator measurableSet_Icc
        have h12 : Integrable (fun y : ℝ => 2 * I_pos.indicator (fun _ => (1 : ℝ)) y + 2 * I_neg.indicator (fun _ => (1 : ℝ)) y) volume :=
          (hiP.const_mul 2).add (hiN.const_mul 2)
        rw [integral_add h12 (hiA.const_mul (8 * ε)),
          integral_add (hiP.const_mul 2) (hiN.const_mul 2),
          integral_const_mul, integral_const_mul, integral_const_mul,
          integral_indicator measurableSet_Icc, integral_indicator measurableSet_Icc, integral_indicator measurableSet_Icc,
          setIntegral_const, setIntegral_const, setIntegral_const]
        simp only [Measure.real, smul_eq_mul, mul_one, Real.volume_Icc]
        have hcpos : 0 < c := by linarith
        have hlen1 : (y₀_c + (1 / 2 : ℝ) / c) - (y₀_c + (1 / 2 - ε) / c) = ε / c := by field_simp [hcpos.ne']; ring
        have hlen2 : (y₀_c - (1 / 2 - ε) / c) - (y₀_c - (1 / 2 : ℝ) / c) = ε / c := by field_simp [hcpos.ne']; ring
        have hlen3 : (y₀_c + 1) - (y₀_c - 1) = 2 := by ring
        have hεc_nn : 0 ≤ ε / c := div_nonneg hε0.le hcpos.le
        rw [hlen1, hlen2, hlen3, ENNReal.toReal_ofReal hεc_nn,
          ENNReal.toReal_ofReal (by norm_num)]
        have hεc : ε / c ≤ 2 * ε := by rw [div_le_iff₀ hcpos]; nlinarith
        linarith
      calc ∫ y in Gx_open, _
          ≤ ∫ y : ℝ, _ := setIntegral_le_integral hint_i (Eventually.of_forall fun _ => Set.indicator_nonneg (fun _ _ => by split_ifs; norm_num; exact mul_nonneg (by norm_num) hε0.le; rfl) _)
        _ ≤ ∫ y : ℝ, (2 * I_pos.indicator (fun _ => (1 : ℝ)) y + 2 * I_neg.indicator (fun _ => (1 : ℝ)) y + (8 * ε) * I_all.indicator (fun _ => (1 : ℝ)) y) :=
            integral_mono hint_i hdom_i hpt_y
        _ ≤ 30 * ε := hdom_eval
    have hLHS_i : IntegrableOn (fun y : ℝ => ‖uAx P ax (ptAx ax x y) - uAxEps P ax ε (ptAx ax x y)‖) Gx_open volume := by
      have huE_i : IntegrableOn (fun y : ℝ => ‖uAxEps P ax ε (ptAx ax x y)‖) Gx_open volume :=
        (huEps_c.norm.comp (hpt_cont.comp (continuous_const.prodMk continuous_id))).integrableOn_Icc.mono_set (Set.sdiff_subset.trans Set.Ioo_subset_Icc_self)
      have hdom := (integrableOn_const (C := (1 : ℝ)) (lt_of_le_of_lt (measure_mono (Set.sdiff_subset.trans Set.Ioo_subset_Icc_self))
        (by rw [Real.volume_Icc]; exact ENNReal.ofReal_lt_top)).ne).add huE_i
      refine hdom.mono'
        (((hu_meas.comp (hpt_cont.comp (continuous_const.prodMk continuous_id)).measurable).sub
          (huEps_c.comp (hpt_cont.comp (continuous_const.prodMk continuous_id))).measurable).norm.aestronglyMeasurable)
        (Eventually.of_forall fun y => ?_)
      rw [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)]
      exact (norm_sub_le _ _).trans_eq (by rw [hu_norm]; rfl)
    calc ∫ y in Gx_open, ‖uAx P ax (ptAx ax x y) - uAxEps P ax ε (ptAx ax x y)‖
        ≤ ∫ y in Gx_open, ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle < 2 * τ),
            q.openRegion.indicator (fun p =>
              if 1 / 2 - ε < |q.canonLocal p (transAx ax)| then (2 : ℝ)
              else if 1 / 2 - ε < |q.canonLocal p ax| then 8 * ε else 0) (ptAx ax x y) :=
          setIntegral_mono_on hLHS_i (integrable_finset_sum_real _ fun q hq => (hsingle_slice q hq).1) hGx_open_meas hpt_diff
      _ = ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle < 2 * τ),
            ∫ y in Gx_open, q.openRegion.indicator (fun p =>
              if 1 / 2 - ε < |q.canonLocal p (transAx ax)| then (2 : ℝ)
              else if 1 / 2 - ε < |q.canonLocal p ax| then 8 * ε else 0) (ptAx ax x y) :=
          integral_finset_sum_real _ fun q hq => (hsingle_slice q hq).1
      _ ≤ ∑ _q ∈ P.squares.filter (fun q => sinTilt q.angle < 2 * τ), (30 * ε) :=
          Finset.sum_le_sum fun q hq => (hsingle_slice q hq).2
      _ ≤ 30 * (P.squares.card : ℝ) * ε := by
          rw [Finset.sum_const, nsmul_eq_mul]
          have hcard : ((P.squares.filter (fun q => sinTilt q.angle < 2 * τ)).card : ℝ) ≤ (P.squares.card : ℝ) := by
            exact_mod_cast (Finset.card_filter_le P.squares _)
          nlinarith
  -- Step B: Characteristic FTC bound with global nonnegative integrable 2D majorant `H_maj`
  have hsT_gen := smoothTileField_general_C2 hL (by positivity : 0 ≤ 2 * τ) P (truncSinWeight (2 * τ)) (fun q _ => by
    have h1 : 0 ≤ truncSinWeight (2 * τ) q.angle := le_min (sinTilt_bounds _).1 (by positivity)
    rw [abs_of_nonneg h1]; exact min_le_right _ _)
  have hsT_c0 := tilt_gradient_bound hL P (truncSinWeight (2 * τ)) (truncSinWeight_isC4 (by positivity)) 0
  have hsT_c1 := tilt_gradient_bound hL P (truncSinWeight (2 * τ)) (truncSinWeight_isC4 (by positivity)) 1
  let stripNeg : Set (Fin 2 → ℝ) := {p | p ax ∈ Set.Icc (-ε) 0 ∧ p (transAx ax) ∈ Set.Icc (0 : ℝ) L}
  let hNegDom : (Fin 2 → ℝ) → ℝ := fun p =>
    (Set.Icc (-2 : ℝ) 0).indicator (fun _ => 10 * hTauField P τ p) (p ax) +
    stripNeg.indicator (fun _ => (40 : ℝ)) p
  let qMaj : UnitSquare → (Fin 2 → ℝ) → ℝ := fun q p =>
    q.openRegion.indicator (fun z =>
      let collarT : ℝ := if 1 / 2 - ε < |q.canonLocal z (transAx ax)| then 1 else 0
      let collarA : ℝ := if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then 1 else 0
      if sinTilt q.angle ≤ τ then
        4 * |hTauField P τ z - 2 * (1 / cosTilt q.angle - 1)| +
        8 * τ * |vTauField P τ z - signedSin q.angle / cosTilt q.angle| +
        (10 / ε) * collarT * |vTauField P τ z - signedSin q.angle / cosTilt q.angle| +
        100 * collarA
      else if sinTilt q.angle < 2 * τ then
        240 * τ * |sTildeAlpha P (2 * τ) z - sinTilt q.angle| +
        (120 / ε) * collarT * |sTildeAlpha P (2 * τ) z - sinTilt q.angle| +
        100 * collarA
      else 0) p
  let H_maj : (Fin 2 → ℝ) → ℝ := fun p =>
    hNegDom p + P.void.indicator (fun _ => (8 : ℝ)) p + ∑ q ∈ P.squares, qMaj q p
  have hqMaj_nn : ∀ q p, 0 ≤ qMaj q p := fun q p => by
    refine Set.indicator_nonneg (fun z _ => ?_) _
    dsimp only
    have hcT : 0 ≤ (if 1 / 2 - ε < |q.canonLocal z (transAx ax)| then (1 : ℝ) else 0) := by split_ifs <;> norm_num
    have hcA : 0 ≤ (if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0) := by split_ifs <;> norm_num
    by_cases h1 : sinTilt q.angle ≤ τ
    · simp only [h1, ↓reduceIte]
      exact add_nonneg (add_nonneg (add_nonneg
        (mul_nonneg (by norm_num) (abs_nonneg _))
        (mul_nonneg (mul_nonneg (by norm_num) hτ0.le) (abs_nonneg _)))
        (mul_nonneg (mul_nonneg (div_nonneg (by norm_num) hε0.le) hcT) (abs_nonneg _)))
        (mul_nonneg (by norm_num) hcA)
    · by_cases h2 : sinTilt q.angle < 2 * τ
      · simp only [h1, h2, ↓reduceIte]
        exact add_nonneg (add_nonneg
          (mul_nonneg (mul_nonneg (by norm_num) hτ0.le) (abs_nonneg _))
          (mul_nonneg (mul_nonneg (div_nonneg (by norm_num) hε0.le) hcT) (abs_nonneg _)))
          (mul_nonneg (by norm_num) hcA)
      · simp only [h1, h2, ↓reduceIte]; exact le_rfl
  have hHmaj_nn : ∀ p, 0 ≤ H_maj p := fun p => by
    refine add_nonneg (add_nonneg ?_ (Set.indicator_nonneg (fun _ _ => by norm_num) _)) ?_
    · exact add_nonneg (Set.indicator_nonneg (fun _ _ => mul_nonneg (by norm_num) (hvh.2.2.2.2.1 p).1) _)
        (Set.indicator_nonneg (fun _ _ => by norm_num) _)
    · exact Finset.sum_nonneg fun q _ => hqMaj_nn q p
  have hHmaj_meas : Measurable H_maj := by
    have hS1 : MeasurableSet stripNeg :=
      ((continuous_apply ax).measurable measurableSet_Icc).inter ((continuous_apply (transAx ax)).measurable measurableSet_Icc)
    have hm1 : Measurable hNegDom :=
      ((measurable_const.mul hvh.2.1.1.measurable).indicator ((continuous_apply ax).measurable measurableSet_Icc)).add
        (measurable_const.indicator hS1)
    have hm2 : Measurable (fun p => ∑ q ∈ P.squares, qMaj q p) := by
      refine Finset.measurable_sum P.squares fun q _ => ?_
      have hcan0 := q.canonLocal_continuous 0
      have hcan1 := q.canonLocal_continuous 1
      have hcanT := q.canonLocal_continuous (transAx ax)
      have hmT : Measurable (fun z => if 1 / 2 - ε < |q.canonLocal z (transAx ax)| then (1 : ℝ) else 0) :=
        measurable_const.ite (isOpen_lt continuous_const hcanT.abs).measurableSet measurable_const
      have hmA : Measurable (fun z => if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0) :=
        measurable_const.ite ((isOpen_lt continuous_const hcan0.abs).measurableSet.union (isOpen_lt continuous_const hcan1.abs).measurableSet) measurable_const
      refine Measurable.indicator ?_ q.openRegion_measurableSet
      dsimp only; split_ifs
      · exact (((measurable_const.mul (hvh.2.1.1.sub continuous_const).abs.measurable).add
          (measurable_const.mul (hvh.1.1.1.sub continuous_const).abs.measurable)).add
          ((measurable_const.mul hmT).mul (hvh.1.1.1.sub continuous_const).abs.measurable)).add (measurable_const.mul hmA)
      · exact ((measurable_const.mul (hsT_gen.1.1.sub continuous_const).abs.measurable).add
          ((measurable_const.mul hmT).mul (hsT_gen.1.1.sub continuous_const).abs.measurable)).add (measurable_const.mul hmA)
      · exact measurable_const
    exact (hm1.add (measurable_const.indicator P.void_measurableSet)).add hm2
  have hF_ftc : ∀ y₀ ∈ G0,
      ‖uAxEps P ax ε (ptAx ax x (flowAx P τ ax x y₀)) - wPhaseAx P τ ax (ptAx ax x (flowAx P τ ax x y₀))‖ ≤
        ∫ s in Set.Icc (-2 : ℝ) x, H_maj (ptAx ax s (flowAx P τ ax s y₀)) := by
    intro y₀ hy₀
    let γ : ℝ → Fin 2 → ℝ := fun s => ptAx ax s (flowAx P τ ax s y₀)
    have hfl_c := hflow_c.comp (continuous_id.prodMk (continuous_const (y := y₀)))
    have hγ_c : Continuous γ := hpt_cont.comp (continuous_id.prodMk hfl_c)
    have hγ_ax : ∀ s, γ s ax = s := fun s => by fin_cases ax <;> simp [γ, ptAx]
    have hY_d : ∀ s, HasDerivAt (fun t => flowAx P τ ax t y₀) (wAx P τ ax s (flowAx P τ ax s y₀)) s := fun s =>
      (flow1D_ode hw_hyps.1 hM.1 hM.2.2.1 hw_hyps.2.2.1 hw_lip (-2) y₀).2.2.2.2.2 s
    have hphi_γ_eq : ∀ s, phiAx P τ ax (γ s) = (1 / 2 : ℝ) * ∫ t in (-2 : ℝ)..s, hTauField P τ (γ t) := fun s => by
      fin_cases ax
      · dsimp only [phiAx, phiHoriz, γ, ptAx]
        have h1 : y0Tau P τ s (flowAx P τ 0 s y₀) = y₀ := hsg.2.2.1 (-2) s y₀
        simp only [Fin.zero_eta, Fin.isValue, vec2_zero, vec2_one, ↓reduceIte, h1]; rfl
      · dsimp only [phiAx, phiVert, γ, ptAx]
        have h1 : x0Tau P τ (flowAx P τ 1 s y₀) s = y₀ := hsg.2.2.1 (-2) s y₀
        simp only [Fin.mk_one, Fin.isValue, vec2_zero, vec2_one, Fin.reduceEq, ↓reduceIte, h1]; rfl
    have hphi_d : ∀ s, HasDerivAt (fun t => phiAx P τ ax (γ t)) ((1 / 2 : ℝ) * hTauField P τ (γ s)) s := fun s => by
      simp_rw [hphi_γ_eq]
      have hhc : Continuous (fun t => hTauField P τ (γ t)) := hvh.2.1.1.comp hγ_c
      exact (intervalIntegral.integral_hasDerivAt_right (hhc.intervalIntegrable _ _) (hhc.stronglyMeasurableAtFilter volume (𝓝 s)) hhc.continuousAt).const_mul (1 / 2)
    let Eφ : ℝ → ℂ := fun s => Complex.exp (2 * Real.pi * (phiAx P τ ax (γ s) : ℂ) * Complex.I)
    have hEφ_norm : ∀ s, ‖Eφ s‖ = 1 := fun s => by
      dsimp only [Eφ]
      rw [show (2 * (Real.pi : ℂ) * (phiAx P τ ax (γ s) : ℂ) * Complex.I) = (((2 * Real.pi * phiAx P τ ax (γ s) : ℝ) : ℂ) * Complex.I) by push_cast; ring,
        Complex.norm_exp_ofReal_mul_I]
    have hEφ_mul : ∀ s, wPhaseAx P τ ax (γ s) * Eφ s = 1 := fun s => by
      fin_cases ax
      · simp only [Fin.zero_eta, Fin.isValue, wPhaseAx, wHoriz, Eφ, phiAx, ↓reduceIte]
        rw [← Complex.exp_add]; simp
      · simp only [Fin.mk_one, Fin.isValue, wPhaseAx, wVert, Eφ, phiAx, Fin.reduceEq, ↓reduceIte]
        rw [← Complex.exp_add]; simp
    have hEφ_d : ∀ s, HasDerivAt Eφ ((2 * Real.pi * (((1 / 2 : ℝ) * hTauField P τ (γ s) : ℝ) : ℂ) * Complex.I) * Eφ s) s := fun s => by
      have h1 := ((hasDerivAt_ofReal_comp' (hphi_d s)).const_mul (2 * (Real.pi : ℂ))).mul_const Complex.I
      exact h1.cexp.congr_deriv (by ring)
    have ht_d : ∀ (q : UnitSquare) (s : ℝ),
        HasDerivAt (fun t => q.canonLocal (γ t) ax)
          (cosTilt q.angle + signedSin q.angle * vTauField P τ (γ s)) s ∧
        HasDerivAt (fun t => q.canonLocal (γ t) (transAx ax))
          ((if ax = 0 then 1 else -1) * (cosTilt q.angle * (vTauField P τ (γ s) - signedSin q.angle / cosTilt q.angle))) s := by
      intro q s
      have hcpos : cosTilt q.angle ≠ 0 := by
        have hsq := cosTilt_sq_add_sinTilt_sq q.angle
        have hsin := sinTilt_bounds q.angle
        have hc0 : 0 ≤ cosTilt q.angle := by unfold cosTilt; exact le_trans (abs_nonneg _) (le_max_left _ _)
        intro h0; rw [h0] at hsq; nlinarith [hsin.2.1]
      have h0 : ∀ t, q.canonLocal (γ t) 0 =
          cosTilt q.angle * (γ t 0 - q.center 0) + signedSin q.angle * (γ t 1 - q.center 1) := fun t => by
        unfold UnitSquare.canonLocal; simp [vec2]
      have h1 : ∀ t, q.canonLocal (γ t) 1 =
          -signedSin q.angle * (γ t 0 - q.center 0) + cosTilt q.angle * (γ t 1 - q.center 1) := fun t => by
        unfold UnitSquare.canonLocal; simp [vec2]
      fin_cases ax
      · simp only [Fin.zero_eta, Fin.isValue, transAx, ↓reduceIte, one_mul]
        have hγ0 : ∀ t, γ t 0 = t := fun t => by simp [γ, ptAx]
        have hγ1 : ∀ t, γ t 1 = flowAx P τ 0 t y₀ := fun t => by simp [γ, ptAx]
        have hv_eq : wAx P τ ((fun i => i) ⟨0, by decide⟩) s (flowAx P τ ((fun i => i) ⟨0, by decide⟩) s y₀) = vTauField P τ (γ s) := rfl
        constructor
        · simp_rw [h0, hγ0, hγ1]
          have hd := (((hasDerivAt_id' s).sub_const (q.center 0)).const_mul (cosTilt q.angle)).add
            (((hY_d s).sub_const (q.center 1)).const_mul (signedSin q.angle))
          exact hd.congr_deriv (by rw [hv_eq]; ring)
        · simp_rw [h1, hγ0, hγ1]
          have hd := (((hasDerivAt_id' s).sub_const (q.center 0)).const_mul (-signedSin q.angle)).add
            (((hY_d s).sub_const (q.center 1)).const_mul (cosTilt q.angle))
          exact hd.congr_deriv (by rw [hv_eq]; field_simp [hcpos]; ring)
      · simp only [Fin.mk_one, Fin.isValue, transAx, Fin.reduceEq, ↓reduceIte]
        have hγ0 : ∀ t, γ t 0 = flowAx P τ 1 t y₀ := fun t => by simp [γ, ptAx]
        have hγ1 : ∀ t, γ t 1 = t := fun t => by simp [γ, ptAx]
        have hv_eq : wAx P τ ((fun i => i) ⟨1, by decide⟩) s (flowAx P τ ((fun i => i) ⟨1, by decide⟩) s y₀) = -vTauField P τ (γ s) := rfl
        constructor
        · simp_rw [h1, hγ0, hγ1]
          have hd := (((hY_d s).sub_const (q.center 0)).const_mul (-signedSin q.angle)).add
            (((hasDerivAt_id' s).sub_const (q.center 1)).const_mul (cosTilt q.angle))
          exact hd.congr_deriv (by rw [hv_eq]; ring)
        · simp_rw [h0, hγ0, hγ1]
          have hd := (((hY_d s).sub_const (q.center 0)).const_mul (cosTilt q.angle)).add
            (((hasDerivAt_id' s).sub_const (q.center 1)).const_mul (signedSin q.angle))
          exact hd.congr_deriv (by rw [hv_eq]; field_simp [hcpos]; ring)
    let e0 : ℝ → ℂ := fun s => Complex.exp (2 * Real.pi * (s : ℂ) * Complex.I)
    let e0_d : ℝ → ℂ := fun s => (2 * Real.pi * Complex.I) * e0 s
    let term_d : UnitSquare → ℝ → ℂ := fun q s =>
      let tL := q.canonLocal (γ s) ax
      let tT := q.canonLocal (γ s) (transAx ax)
      let tL' := cosTilt q.angle + signedSin q.angle * vTauField P τ (γ s)
      let tT' := (if ax = 0 then (1 : ℝ) else -1) * (cosTilt q.angle * (vTauField P τ (γ s) - signedSin q.angle / cosTilt q.angle))
      let bL := boxBump1D ε tL
      let bT := boxBump1D ε tT
      let bL' := boxBump1D_deriv ε tL * tL'
      let bT' := boxBump1D_deriv ε tT * tT'
      let eQ := Complex.exp (2 * Real.pi * ((s - tL - 1 / 2 : ℝ) : ℂ) * Complex.I)
      (((bL' * bT + bL * bT' : ℝ) : ℂ)) * (eQ - e0 s) +
      (((bL * bT : ℝ) : ℂ)) * ((2 * Real.pi * ((1 - tL' : ℝ) : ℂ) * Complex.I) * eQ - e0_d s)
    let uEps_d : ℝ → ℂ := fun s =>
      (((eta9_d1 ((s + ε) / ε) / ε : ℝ) : ℂ)) * (e0 s - 1) +
      ((eta9 ((s + ε) / ε) : ℝ) : ℂ) * e0_d s +
      ∑ q ∈ P.squares, term_d q s
    have huEps_hasDeriv : ∀ s, HasDerivAt (fun t => uAxEps P ax ε (γ t)) (uEps_d s) s := fun s => by
      have h0d : HasDerivAt e0 (e0_d s) s := by
        have h := (((hasDerivAt_ofReal_comp' (hasDerivAt_id' s)).const_mul (2 * (Real.pi : ℂ))).mul_const Complex.I).cexp
        exact h.congr_deriv (by dsimp only [e0_d, e0]; push_cast; ring)
      have hηd : HasDerivAt (fun t => ((eta9 ((t + ε) / ε) : ℝ) : ℂ)) (((eta9_d1 ((s + ε) / ε) / ε : ℝ) : ℂ)) s := by
        have h1 := (eta9_hasDerivAt_all ((s + ε) / ε)).1.comp s (((hasDerivAt_id' s).add_const ε).div_const ε)
        have h2 := hasDerivAt_ofReal_comp' h1
        exact h2.congr_deriv (by push_cast; ring)
      have hcar : HasDerivAt (fun t => (1 : ℂ) + ((eta9 ((t + ε) / ε) : ℝ) : ℂ) * (e0 t - 1))
          ((((eta9_d1 ((s + ε) / ε) / ε : ℝ) : ℂ)) * (e0 s - 1) + ((eta9 ((s + ε) / ε) : ℝ) : ℂ) * e0_d s) s := by
        have hm := hηd.mul (h0d.sub (hasDerivAt_const s (1 : ℂ)))
        have ha := (hasDerivAt_const s (1 : ℂ)).add hm
        exact ha.congr_deriv (by dsimp only [Pi.sub_apply]; push_cast; ring)
      have hsum : HasDerivAt (fun t => ∑ q ∈ P.squares,
            ((boxBump1D ε (q.canonLocal (γ t) 0) * boxBump1D ε (q.canonLocal (γ t) 1) : ℝ) : ℂ) *
            (Complex.exp (2 * Real.pi * ((t - q.canonLocal (γ t) ax - 1 / 2 : ℝ) : ℂ) * Complex.I) - e0 t))
          (∑ q ∈ P.squares, term_d q s) s := by
        refine HasDerivAt.fun_sum fun q _ => ?_
        have htd := ht_d q s
        have hbL := (hbb.2.2.1 _).comp s htd.1
        have hbT := (hbb.2.2.1 _).comp s htd.2
        have hprod_eq : (fun t => boxBump1D ε (q.canonLocal (γ t) 0) * boxBump1D ε (q.canonLocal (γ t) 1)) =
            fun t => boxBump1D ε (q.canonLocal (γ t) ax) * boxBump1D ε (q.canonLocal (γ t) (transAx ax)) := by
          funext t; fin_cases ax <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, transAx, mul_comm]
        have hbp : HasDerivAt (fun t => ((boxBump1D ε (q.canonLocal (γ t) 0) * boxBump1D ε (q.canonLocal (γ t) 1) : ℝ) : ℂ))
            ((((boxBump1D_deriv ε (q.canonLocal (γ s) ax) * (cosTilt q.angle + signedSin q.angle * vTauField P τ (γ s))) *
                boxBump1D ε (q.canonLocal (γ s) (transAx ax)) +
                boxBump1D ε (q.canonLocal (γ s) ax) *
                (boxBump1D_deriv ε (q.canonLocal (γ s) (transAx ax)) *
                  ((if ax = 0 then (1 : ℝ) else -1) * (cosTilt q.angle * (vTauField P τ (γ s) - signedSin q.angle / cosTilt q.angle))))) : ℝ) : ℂ) s := by
          have hbp_r : HasDerivAt (fun t => boxBump1D ε (q.canonLocal (γ t) 0) * boxBump1D ε (q.canonLocal (γ t) 1))
              ((boxBump1D_deriv ε (q.canonLocal (γ s) ax) * (cosTilt q.angle + signedSin q.angle * vTauField P τ (γ s))) *
                boxBump1D ε (q.canonLocal (γ s) (transAx ax)) +
                boxBump1D ε (q.canonLocal (γ s) ax) *
                (boxBump1D_deriv ε (q.canonLocal (γ s) (transAx ax)) *
                  ((if ax = 0 then (1 : ℝ) else -1) * (cosTilt q.angle * (vTauField P τ (γ s) - signedSin q.angle / cosTilt q.angle))))) s := by
            rw [hprod_eq]; exact (hbL.mul hbT).congr_deriv (by dsimp only [Function.comp_apply])
          exact (hasDerivAt_ofReal_comp' hbp_r).congr_deriv (by push_cast; ring)
        have heQ_d : HasDerivAt (fun t => Complex.exp (2 * Real.pi * ((t - q.canonLocal (γ t) ax - 1 / 2 : ℝ) : ℂ) * Complex.I))
            ((2 * Real.pi * ((1 - (cosTilt q.angle + signedSin q.angle * vTauField P τ (γ s)) : ℝ) : ℂ) * Complex.I) *
              Complex.exp (2 * Real.pi * ((s - q.canonLocal (γ s) ax - 1 / 2 : ℝ) : ℂ) * Complex.I)) s := by
          have hlin := ((hasDerivAt_id' s).sub htd.1).sub_const (1 / 2 : ℝ)
          have h1 := ((hasDerivAt_ofReal_comp' hlin).const_mul (2 * (Real.pi : ℂ))).mul_const Complex.I
          exact h1.cexp.congr_deriv (by dsimp only [Pi.sub_apply]; ring)
        have hmul := hbp.mul (heQ_d.sub h0d)
        refine hmul.congr_deriv ?_
        dsimp only [term_d, Pi.sub_apply]; rw [show boxBump1D ε (q.canonLocal (γ s) 0) * boxBump1D ε (q.canonLocal (γ s) 1) =
          boxBump1D ε (q.canonLocal (γ s) ax) * boxBump1D ε (q.canonLocal (γ s) (transAx ax)) by
            fin_cases ax <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, transAx, mul_comm]]
      have heq_fn : (fun t => uAxEps P ax ε (γ t)) = fun t =>
          ((1 : ℂ) + ((eta9 ((t + ε) / ε) : ℝ) : ℂ) * (e0 t - 1)) +
          ∑ q ∈ P.squares,
            ((boxBump1D ε (q.canonLocal (γ t) 0) * boxBump1D ε (q.canonLocal (γ t) 1) : ℝ) : ℂ) *
            (Complex.exp (2 * Real.pi * ((t - q.canonLocal (γ t) ax - 1 / 2 : ℝ) : ℂ) * Complex.I) - e0 t) := by
        funext t; unfold uAxEps; simp only [hγ_ax, e0]
      rw [heq_fn]
      exact hcar.add hsum
    let F : ℝ → ℂ := fun t => uAxEps P ax ε (γ t) * Eφ t
    let F' : ℝ → ℂ := fun s => (uEps_d s + (2 * Real.pi * (((1 / 2 : ℝ) * hTauField P τ (γ s) : ℝ) : ℂ) * Complex.I) * uAxEps P ax ε (γ s)) * Eφ s
    have hF_d : ∀ s, HasDerivAt F (F' s) s := fun s =>
      ((huEps_hasDeriv s).mul (hEφ_d s)).congr_deriv (by dsimp only [F']; ring)
    have hF_m2 : F (-2) = 1 := by
      dsimp only [F, Eφ]
      have hphi0 : phiAx P τ ax (γ (-2)) = 0 := by rw [hphi_γ_eq, intervalIntegral.integral_same, mul_zero]
      have hu1 : uAxEps P ax ε (γ (-2)) = 1 := by
        unfold uAxEps; rw [hγ_ax]
        have hη0 : eta9 ((-2 + ε) / ε) = 0 := eta9_eq_zero_of_le ((div_nonpos_of_nonpos_of_nonneg (by linarith) hε0.le).trans (by norm_num))
        have hsum0 : ∑ q ∈ P.squares, ((boxBump1D ε (q.canonLocal (γ (-2)) 0) *
            boxBump1D ε (q.canonLocal (γ (-2)) 1) : ℝ) : ℂ) *
            (Complex.exp (2 * Real.pi * ((-2 - q.canonLocal (γ (-2)) ax - 1 / 2 : ℝ) : ℂ) * Complex.I) -
             Complex.exp (2 * Real.pi * ((-2 : ℝ) : ℂ) * Complex.I)) = 0 := by
          refine Finset.sum_eq_zero fun q hq => ?_
          have hnot : γ (-2) ∉ q.openRegion := fun h => by
            have hpos := packing_openRegion_pos_coord P hq h ax
            rw [hγ_ax] at hpos; linarith
          rw [(q.mem_regions_iff_canonLocal _).1] at hnot
          have hge : 1 / 2 ≤ |q.canonLocal (γ (-2)) 0| ∨ 1 / 2 ≤ |q.canonLocal (γ (-2)) 1| := by
            by_contra hlt; push Not at hlt; exact hnot hlt
          rcases hge with h0 | h1
          · rw [hbb.2.2.2.2.1 _ h0, zero_mul, Complex.ofReal_zero, zero_mul]
          · rw [hbb.2.2.2.2.1 _ h1, mul_zero, Complex.ofReal_zero, zero_mul]
        rw [hη0, Complex.ofReal_zero, zero_mul, add_zero, hsum0, add_zero]
      rw [hu1, hphi0, Complex.ofReal_zero, mul_zero, zero_mul, Complex.exp_zero, mul_one]
    have hF_c : Continuous F' := by
      have he0c : Continuous e0 := Complex.continuous_exp.comp ((continuous_const.mul Complex.continuous_ofReal).mul continuous_const)
      have he0dc : Continuous e0_d := continuous_const.mul he0c
      have hterm_c : ∀ q ∈ P.squares, Continuous (term_d q) := fun q _ => by
        have hcanA : Continuous (fun s => q.canonLocal (γ s) ax) := (q.canonLocal_continuous ax).comp hγ_c
        have hcanT : Continuous (fun s => q.canonLocal (γ s) (transAx ax)) := (q.canonLocal_continuous (transAx ax)).comp hγ_c
        have hv_c : Continuous (fun s => vTauField P τ (γ s)) := hvh.1.1.1.comp hγ_c
        have htL'_c : Continuous (fun s => cosTilt q.angle + signedSin q.angle * vTauField P τ (γ s)) :=
          continuous_const.add (continuous_const.mul hv_c)
        have htT'_c : Continuous (fun s => (if ax = 0 then (1 : ℝ) else -1) * (cosTilt q.angle * (vTauField P τ (γ s) - signedSin q.angle / cosTilt q.angle))) :=
          continuous_const.mul (continuous_const.mul (hv_c.sub continuous_const))
        have heQc : Continuous (fun s => Complex.exp (2 * Real.pi * ((s - q.canonLocal (γ s) ax - 1 / 2 : ℝ) : ℂ) * Complex.I)) :=
          Complex.continuous_exp.comp ((continuous_const.mul (Complex.continuous_ofReal.comp ((continuous_id.sub hcanA).sub continuous_const))).mul continuous_const)
        exact ((Complex.continuous_ofReal.comp (((hbb.2.1.comp hcanA).mul htL'_c).mul (hbb.1.comp hcanT) |>.add
          ((hbb.1.comp hcanA).mul ((hbb.2.1.comp hcanT).mul htT'_c)))).mul (heQc.sub he0c)).add
          ((Complex.continuous_ofReal.comp ((hbb.1.comp hcanA).mul (hbb.1.comp hcanT))).mul
            (((continuous_const.mul (Complex.continuous_ofReal.comp (continuous_const.sub htL'_c))).mul continuous_const).mul heQc |>.sub he0dc))
      have huEd_c : Continuous uEps_d :=
        ((Complex.continuous_ofReal.comp ((hη1_c.comp ((continuous_id.add continuous_const).div_const ε)).div_const ε)).mul (he0c.sub continuous_const)).add
          ((Complex.continuous_ofReal.comp (hη_c.comp ((continuous_id.add continuous_const).div_const ε))).mul he0dc) |>.add
          (continuous_finset_sum_C P.squares hterm_c)
      have hEφ_c : Continuous Eφ := Complex.continuous_exp.comp ((continuous_const.mul (Complex.continuous_ofReal.comp (hphi_c.comp hγ_c))).mul continuous_const)
      exact (huEd_c.add (((continuous_const.mul (Complex.continuous_ofReal.comp (continuous_const.mul (hvh.2.1.1.comp hγ_c)))).mul continuous_const).mul (huEps_c.comp hγ_c))).mul hEφ_c
    have hpt_F' : ∀ s ∈ Set.Icc (-2 : ℝ) x, ‖F' s‖ ≤ H_maj (γ s) := fun s hs => by
      have hgp := (hG0_props y₀ hy₀).2 s hs
      have hpi_le4 : Real.pi ≤ 4 := Real.pi_lt_four.le
      have hE_norm : ‖Eφ s‖ = 1 := hEφ_norm s
      have he0_norm : ‖e0 s‖ = 1 := by
        dsimp only [e0]; rw [show (2 * (Real.pi : ℂ) * (s : ℂ) * Complex.I) = (((2 * Real.pi * s : ℝ) : ℂ) * Complex.I) by push_cast; ring, Complex.norm_exp_ofReal_mul_I]
      have hF'_norm : ‖F' s‖ = ‖uEps_d s + (2 * Real.pi * (((1 / 2 : ℝ) * hTauField P τ (γ s) : ℝ) : ℂ) * Complex.I) * uAxEps P ax ε (γ s)‖ := by
        dsimp only [F']; rw [norm_mul, hE_norm, mul_one]
      rw [hF'_norm]
      by_cases hs0 : s ≤ 0
      · have hnot_cube : ∀ q ∈ P.squares, γ s ∉ q.openRegion := fun q hq hi => by
          have hpos := packing_openRegion_pos_coord P hq hi ax
          rw [hγ_ax] at hpos; linarith
        have hzero_i : ∀ q ∈ P.squares,
            boxBump1D ε (q.canonLocal (γ s) 0) * boxBump1D ε (q.canonLocal (γ s) 1) = 0 ∧
            term_d q s = 0 := fun q hq => by
          have hnot := hnot_cube q hq; rw [(q.mem_regions_iff_canonLocal _).1] at hnot
          have hge : 1 / 2 ≤ |q.canonLocal (γ s) 0| ∨ 1 / 2 ≤ |q.canonLocal (γ s) 1| := by
            by_contra hlt; push Not at hlt; exact hnot hlt
          have h01 : boxBump1D ε (q.canonLocal (γ s) 0) * boxBump1D ε (q.canonLocal (γ s) 1) = 0 := by
            rcases hge with h | h
            · rw [hbb.2.2.2.2.1 _ h, zero_mul]
            · rw [hbb.2.2.2.2.1 _ h, mul_zero]
          refine ⟨h01, ?_⟩
          dsimp only [term_d]
          have hge' : 1 / 2 ≤ |q.canonLocal (γ s) ax| ∨ 1 / 2 ≤ |q.canonLocal (γ s) (transAx ax)| := by
            fin_cases ax
            · simpa [Fin.zero_eta, Fin.isValue, transAx] using hge
            · simpa [Fin.mk_one, Fin.isValue, transAx] using hge.symm
          rcases hge' with h | h
          · rw [hbb.2.2.2.2.1 _ h, hbb.2.2.2.2.2.2.2.1 _ h]; simp
          · rw [hbb.2.2.2.2.1 _ h, hbb.2.2.2.2.2.2.2.1 _ h]; simp
        have hu_s : uAxEps P ax ε (γ s) = 1 + (eta9 ((s + ε) / ε) : ℂ) * (e0 s - 1) := by
          unfold uAxEps; rw [hγ_ax, Finset.sum_eq_zero fun q hq => by rw [(hzero_i q hq).1, Complex.ofReal_zero, zero_mul], add_zero]
        have hud_s : uEps_d s = (((eta9_d1 ((s + ε) / ε) / ε : ℝ) : ℂ)) * (e0 s - 1) + ((eta9 ((s + ε) / ε) : ℝ) : ℂ) * e0_d s := by
          dsimp only [uEps_d]; rw [Finset.sum_eq_zero fun q hq => (hzero_i q hq).2, add_zero]
        have hu_bd : ‖uAxEps P ax ε (γ s)‖ ≤ 3 := by
          rw [hu_s]; refine (norm_add_le _ _).trans ?_
          rw [norm_one, norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (eta9_bounds _).1.1]
          have h2 : ‖e0 s - 1‖ ≤ 2 := (norm_sub_le _ _).trans (by rw [he0_norm, norm_one]; norm_num)
          nlinarith [(eta9_bounds ((s + ε) / ε)).1.1, (eta9_bounds ((s + ε) / ε)).1.2, norm_nonneg (e0 s - 1)]
        have hh_term : ‖(2 * Real.pi * (((1 / 2 : ℝ) * hTauField P τ (γ s) : ℝ) : ℂ) * Complex.I) * uAxEps P ax ε (γ s)‖ ≤
            10 * hTauField P τ (γ s) := by
          rw [norm_mul, norm_mul, norm_mul, norm_mul, Complex.norm_I, mul_one,
            Complex.norm_ofNat, Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos,
            Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (by norm_num) (hvh.2.2.2.2.1 _).1)]
          have hpi_ht : 2 * Real.pi * ((1 / 2 : ℝ) * hTauField P τ (γ s)) ≤ 10 / 3 * hTauField P τ (γ s) := by
            have := Real.pi_lt_d2; nlinarith [(hvh.2.2.2.2.1 (γ s)).1]
          nlinarith [hpi_ht, hu_bd, norm_nonneg (uAxEps P ax ε (γ s)), (hvh.2.2.2.2.1 (γ s)).1]
        have hud_bd : ‖uEps_d s‖ ≤ stripNeg.indicator (fun _ => (40 : ℝ)) (γ s) := by
          by_cases hneg : s < -ε
          · have hle0 : (s + ε) / ε ≤ 1 / 2 := (div_nonpos_of_nonpos_of_nonneg (by linarith) hε0.le).trans (by norm_num)
            have h0 : eta9 ((s + ε) / ε) = 0 := eta9_eq_zero_of_le hle0
            have h0d : eta9_d1 ((s + ε) / ε) = 0 := eta9_d1_eq_zero_of_le hle0
            rw [hud_s, h0, h0d]; simp; exact Set.indicator_nonneg (fun _ _ => by norm_num) _
          · push Not at hneg
            have hmemS : γ s ∈ stripNeg := by
              refine ⟨?_, ?_⟩
              · rw [hγ_ax]; exact ⟨hneg, hs0⟩
              · have htr : γ s (transAx ax) = flowAx P τ ax s y₀ := by
                  fin_cases ax <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, γ, ptAx, transAx]
                rw [htr]; exact ⟨hgp.1.le, hgp.2.1.le⟩
            rw [Set.indicator_of_mem hmemS, hud_s]
            have ht1 : ‖(((eta9_d1 ((s + ε) / ε) / ε : ℝ) : ℂ)) * (e0 s - 1)‖ ≤ 40 - 8 := by
              rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_div, abs_of_pos hε0]
              have hd1 := (eta9_bounds ((s + ε) / ε)).2.1
              have hpi_tight : Real.pi < 3.15 := Real.pi_lt_d2
              have he0_t : ‖e0 s - 1‖ ≤ 6.3 * ε := by
                dsimp only [e0]
                rw [show (2 * (Real.pi : ℂ) * (s : ℂ) * Complex.I) = (((2 * Real.pi * s : ℝ) : ℂ) * Complex.I) by push_cast; ring]
                refine (norm_cexp_I_sub_one_le (2 * Real.pi * s)).trans ?_
                rw [abs_mul, abs_of_pos Real.two_pi_pos]
                have habs_s : |s| ≤ ε := abs_le.mpr ⟨by linarith, by linarith⟩
                nlinarith [abs_nonneg s, Real.pi_pos]
              rw [abs_of_nonneg hd1.1]
              calc eta9_d1 ((s + ε) / ε) / ε * ‖e0 s - 1‖
                  ≤ (5 / ε) * (6.3 * ε) := mul_le_mul (div_le_div_of_nonneg_right hd1.2 hε0.le) he0_t (norm_nonneg _) (div_nonneg (by norm_num) hε0.le)
                _ = 31.5 := by field_simp [hε0.ne']; ring
                _ ≤ 40 - 8 := by norm_num
            have ht2 : ‖((eta9 ((s + ε) / ε) : ℝ) : ℂ) * e0_d s‖ ≤ 8 := by
              rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (eta9_bounds _).1.1]
              dsimp only [e0_d]
              rw [norm_mul, norm_mul, norm_mul, Complex.norm_ofNat, Complex.norm_real, Real.norm_eq_abs,
                abs_of_pos Real.pi_pos, Complex.norm_I, mul_one, he0_norm, mul_one]
              nlinarith [(eta9_bounds ((s + ε) / ε)).1.1, (eta9_bounds ((s + ε) / ε)).1.2, hpi_le4]
            exact (norm_add_le _ _).trans (by linarith)
        have hmem_neg : γ s ax ∈ Set.Icc (-2 : ℝ) 0 := by rw [hγ_ax]; exact ⟨hs.1, hs0⟩
        have hH_ge : hNegDom (γ s) ≤ H_maj (γ s) := by
          dsimp only [H_maj]
          have hnn1 : 0 ≤ P.void.indicator (fun _ => (8 : ℝ)) (γ s) := Set.indicator_nonneg (fun _ _ => by norm_num) _
          have hnn2 : 0 ≤ ∑ q ∈ P.squares, qMaj q (γ s) :=
            Finset.sum_nonneg fun q _ => hqMaj_nn q (γ s)
          linarith
        have hNeg_eq : hNegDom (γ s) = 10 * hTauField P τ (γ s) + stripNeg.indicator (fun _ => (40 : ℝ)) (γ s) := by
          dsimp only [hNegDom]; rw [Set.indicator_of_mem hmem_neg]
        exact (norm_add_le _ _).trans (by linarith [hud_bd, hh_term, hNeg_eq, hH_ge])
      · push Not at hs0
        have hge1 : 1 ≤ (s + ε) / ε := by rw [le_div_iff₀ hε0]; linarith
        have hη1 : eta9 ((s + ε) / ε) = 1 := eta9_eq_one_of_ge hge1
        have hηd0 : eta9_d1 ((s + ε) / ε) = 0 := eta9_d1_eq_zero_of_ge hge1
        by_cases hex : ∃ q ∈ P.squares, γ s ∈ q.openRegion
        · rcases hex with ⟨q, hq, hi⟩
          have hsin_lt : sinTilt q.angle < 2 * τ := by
            by_contra hge; push Not at hge
            linarith [hqd_excl q hq (γ s) hge (q.openRegion_subset_closedRegion hi)]
          have hother : ∀ q' ∈ P.squares, q' ≠ q →
              boxBump1D ε (q'.canonLocal (γ s) 0) * boxBump1D ε (q'.canonLocal (γ s) 1) = 0 ∧
              term_d q' s = 0 := fun q' hq' hne => by
            have hnot : γ s ∉ q'.openRegion := fun hj => Set.disjoint_left.mp (P.pairwiseDisjoint hq' hq hne) hj hi
            rw [(q'.mem_regions_iff_canonLocal _).1] at hnot
            have hge : 1 / 2 ≤ |q'.canonLocal (γ s) 0| ∨ 1 / 2 ≤ |q'.canonLocal (γ s) 1| := by
              by_contra hlt; push Not at hlt; exact hnot hlt
            have h01 : boxBump1D ε (q'.canonLocal (γ s) 0) * boxBump1D ε (q'.canonLocal (γ s) 1) = 0 := by
              rcases hge with h | h; rw [hbb.2.2.2.2.1 _ h, zero_mul]; rw [hbb.2.2.2.2.1 _ h, mul_zero]
            refine ⟨h01, ?_⟩
            dsimp only [term_d]
            have hge' : 1 / 2 ≤ |q'.canonLocal (γ s) ax| ∨ 1 / 2 ≤ |q'.canonLocal (γ s) (transAx ax)| := by
              fin_cases ax
              · simpa [Fin.zero_eta, Fin.isValue, transAx] using hge
              · simpa [Fin.mk_one, Fin.isValue, transAx] using hge.symm
            rcases hge' with h | h
            · rw [hbb.2.2.2.2.1 _ h, hbb.2.2.2.2.2.2.2.1 _ h]; simp
            · rw [hbb.2.2.2.2.1 _ h, hbb.2.2.2.2.2.2.2.1 _ h]; simp
          let tL := q.canonLocal (γ s) ax
          let tT := q.canonLocal (γ s) (transAx ax)
          let c := cosTilt q.angle
          let sS := signedSin q.angle
          let v := vTauField P τ (γ s)
          let h := hTauField P τ (γ s)
          let bL := boxBump1D ε tL
          let bT := boxBump1D ε tT
          let tL' := c + sS * v
          let tT' := (if ax = 0 then (1 : ℝ) else -1) * (c * (v - sS / c))
          let eQ := Complex.exp (2 * Real.pi * ((s - tL - 1 / 2 : ℝ) : ℂ) * Complex.I)
          have heQ_norm : ‖eQ‖ = 1 := by
            dsimp only [eQ]; rw [show (2 * (Real.pi : ℂ) * ((s - tL - 1 / 2 : ℝ) : ℂ) * Complex.I) =
              (((2 * Real.pi * (s - tL - 1 / 2) : ℝ) : ℂ) * Complex.I) by push_cast; ring, Complex.norm_exp_ofReal_mul_I]
          have hc_lo : (1 / 2 : ℝ) ≤ c := by
            have hsq := cosTilt_sq_add_sinTilt_sq q.angle
            have hc0 : 0 ≤ c := by unfold c cosTilt; exact le_trans (abs_nonneg _) (le_max_left _ _)
            nlinarith [(sinTilt_bounds q.angle).1]
          have hc_le1 : c ≤ 1 := (sinTilt_bounds q.angle).2.2.2
          have hsS_abs : |sS| = sinTilt q.angle := abs_signedSin_eq q.angle
          have hv_bd : |v| ≤ 3 * τ := hvh.1.2.2.2.1 (γ s)
          have hh_bd : 0 ≤ h ∧ h ≤ 8 * τ ^ 2 := hvh.2.2.2.2.1 (γ s)
          have hcore_id : (1 - tL') + (1 / 2 : ℝ) * h =
              (1 / 2 : ℝ) * (h - 2 * (1 / c - 1)) + sS * (sS / c - v) := by
            have hsq : c ^ 2 + sS ^ 2 = 1 := by rw [← sq_abs sS, hsS_abs]; exact cosTilt_sq_add_sinTilt_sq q.angle
            dsimp only [tL']; field_simp [show c ≠ 0 by linarith]; nlinarith
          have hu_i : uAxEps P ax ε (γ s) = e0 s + ((bL * bT : ℝ) : ℂ) * (eQ - e0 s) := by
            unfold uAxEps; rw [hγ_ax, hη1, Complex.ofReal_one, one_mul, add_sub_cancel]
            rw [Finset.sum_eq_single q (fun q' hq' hne => by rw [(hother q' hq' hne).1, Complex.ofReal_zero, zero_mul])
              (fun h0 => absurd hq h0)]
            have hb_eq : boxBump1D ε (q.canonLocal (γ s) 0) * boxBump1D ε (q.canonLocal (γ s) 1) = bL * bT := by
              fin_cases ax <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, bL, bT, tL, tT, transAx, mul_comm]
            rw [hb_eq]
          have hud_i : uEps_d s = e0_d s + term_d q s := by
            dsimp only [uEps_d]; rw [hη1, hηd0, zero_div, Complex.ofReal_zero, zero_mul, zero_add, Complex.ofReal_one, one_mul,
              Finset.sum_eq_single q (fun q' hq' hne => (hother q' hq' hne).2) (fun h0 => absurd hq h0)]
          have hq_le : ‖uEps_d s + (2 * Real.pi * (((1 / 2 : ℝ) * h : ℝ) : ℂ) * Complex.I) * uAxEps P ax ε (γ s)‖ ≤ qMaj q (γ s) := by
            dsimp only [qMaj]; rw [Set.indicator_of_mem hi]
            by_cases hcoll : 1 / 2 - ε < |q.canonLocal (γ s) 0| ∨ 1 / 2 - ε < |q.canonLocal (γ s) 1|
            · simp only [hcoll, ↓reduceIte, mul_one]
              have hL_term : ‖(((boxBump1D_deriv ε tL * tL' * bT : ℝ) : ℂ)) * (eQ - e0 s)‖ ≤ 65 := by
                by_cases hLc : |tL| ≤ 1 / 2 - ε
                · rw [hbb.2.2.2.2.2.2.1 _ hLc]; simp
                · push Not at hLc
                  have htL_lt : |tL| < 1 / 2 := by
                    have h := (q.mem_regions_iff_canonLocal _).1.mp hi
                    fin_cases ax; exact h.1; exact h.2
                  have hdist_int : ∃ k : ℤ, |tL + 1 / 2 - (k : ℝ)| ≤ ε := by
                    rcases le_or_gt 0 tL with h0 | h0
                    · refine ⟨1, ?_⟩; rw [abs_of_nonneg h0] at hLc htL_lt; rw [Int.cast_one, abs_le]; constructor <;> linarith
                    · refine ⟨0, ?_⟩; rw [abs_of_neg h0] at hLc htL_lt; rw [Int.cast_zero, sub_zero, abs_le]; constructor <;> linarith
                  rcases hdist_int with ⟨k, hk⟩
                  have heQ_sub : ‖eQ - e0 s‖ ≤ 6.3 * ε := by
                    have hpi_t : Real.pi < 3.15 := Real.pi_lt_d2
                    have hexp_eq : eQ - e0 s = e0 s * (Complex.exp (((-(2 * Real.pi * (tL + 1 / 2 - (k : ℝ))) : ℝ) : ℂ) * Complex.I) - 1) := by
                      dsimp only [eQ, e0]; rw [mul_sub, mul_one, ← Complex.exp_add]
                      have hk_per : Complex.exp (2 * Real.pi * (s : ℂ) * Complex.I +
                          ((-(2 * Real.pi * (tL + 1 / 2 - (k : ℝ))) : ℝ) : ℂ) * Complex.I) =
                          Complex.exp (2 * Real.pi * ((s - tL - 1 / 2 : ℝ) : ℂ) * Complex.I + (k : ℂ) * (2 * Real.pi * Complex.I)) := by
                        congr 1; push_cast; ring
                      rw [hk_per, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one]
                    rw [hexp_eq, norm_mul, he0_norm, one_mul]
                    refine (norm_cexp_I_sub_one_le _).trans ?_
                    rw [abs_neg, abs_mul, abs_of_pos Real.two_pi_pos]
                    nlinarith [abs_nonneg (tL + 1 / 2 - (k : ℝ))]
                  rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_mul, abs_mul]
                  have htL'_bd : |tL'| ≤ 2 := by
                    dsimp only [tL']; refine (abs_add_le _ _).trans ?_
                    rw [abs_of_nonneg (by linarith : 0 ≤ c), abs_mul, hsS_abs]; nlinarith [(sinTilt_bounds q.angle).1]
                  have hbT_bd : |bT| ≤ 1 := by rw [abs_of_nonneg (hbb.2.2.2.1 _).1]; exact (hbb.2.2.2.1 _).2
                  have h5ε : 0 ≤ 5 / ε := div_nonneg (by norm_num) hε0.le
                  have h1 : |boxBump1D_deriv ε tL| * |tL'| * |bT| ≤ (5 / ε) * 2 * 1 :=
                    mul_le_mul (mul_le_mul (hbb.2.2.2.2.2.2.2.2 tL) htL'_bd (abs_nonneg _) h5ε) hbT_bd (abs_nonneg _) (mul_nonneg h5ε (by norm_num))
                  calc |boxBump1D_deriv ε tL| * |tL'| * |bT| * ‖eQ - e0 s‖
                      ≤ ((5 / ε) * 2 * 1) * (6.3 * ε) := mul_le_mul h1 heQ_sub (norm_nonneg _) (mul_nonneg (mul_nonneg h5ε (by norm_num)) zero_le_one)
                    _ = 63 := by field_simp [hε0.ne']; ring
                    _ ≤ 65 := by norm_num
              have hPh_term : ‖e0_d s + ((bL * bT : ℝ) : ℂ) * ((2 * Real.pi * ((1 - tL' : ℝ) : ℂ) * Complex.I) * eQ - e0_d s) +
                  (2 * Real.pi * (((1 / 2 : ℝ) * h : ℝ) : ℂ) * Complex.I) * uAxEps P ax ε (γ s)‖ ≤ 35 := by
                have hpi_t : Real.pi < 3.15 := Real.pi_lt_d2
                have hbLT : 0 ≤ bL * bT ∧ bL * bT ≤ 1 := by
                  have h1 := hbb.2.2.2.1 tL; have h2 := hbb.2.2.2.1 tT; exact ⟨by nlinarith, by nlinarith⟩
                have hrew : e0_d s + ((bL * bT : ℝ) : ℂ) * ((2 * Real.pi * ((1 - tL' : ℝ) : ℂ) * Complex.I) * eQ - e0_d s) =
                    ((1 - bL * bT : ℝ) : ℂ) * e0_d s + ((bL * bT : ℝ) : ℂ) * ((2 * Real.pi * ((1 - tL' : ℝ) : ℂ) * Complex.I) * eQ) := by
                  push_cast; ring
                rw [hrew]
                have he0d_n : ‖e0_d s‖ = 2 * Real.pi := by
                  dsimp only [e0_d]; rw [norm_mul, norm_mul, norm_mul, Complex.norm_ofNat, Complex.norm_real,
                    Real.norm_eq_abs, abs_of_pos Real.pi_pos, Complex.norm_I, mul_one, he0_norm, mul_one]
                have htL'_sub : |1 - tL'| ≤ 2 := by
                  dsimp only [tL']; have : |sS * v| ≤ 1 := by rw [abs_mul, hsS_abs]; nlinarith [(sinTilt_bounds q.angle).1]
                  rw [abs_le]; constructor <;> linarith [(abs_le.mp this).1, (abs_le.mp this).2]
                have h1 : ‖((1 - bL * bT : ℝ) : ℂ) * e0_d s‖ ≤ 6.3 := by
                  rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (by linarith), he0d_n]; nlinarith
                have h2 : ‖((bL * bT : ℝ) : ℂ) * ((2 * Real.pi * ((1 - tL' : ℝ) : ℂ) * Complex.I) * eQ)‖ ≤ 13 := by
                  rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg hbLT.1, norm_mul, heQ_norm, mul_one,
                    norm_mul, norm_mul, norm_mul, Complex.norm_ofNat, Complex.norm_real, Real.norm_eq_abs,
                    abs_of_pos Real.pi_pos, Complex.norm_real, Real.norm_eq_abs, Complex.norm_I, mul_one]
                  calc bL * bT * (2 * Real.pi * |1 - tL'|)
                      ≤ 1 * (2 * 3.15 * 2) := mul_le_mul hbLT.2
                        (mul_le_mul (by linarith) htL'_sub (abs_nonneg _) (by norm_num))
                        (mul_nonneg (mul_nonneg (by norm_num) Real.pi_pos.le) (abs_nonneg _)) zero_le_one
                    _ ≤ 13 := by norm_num
                have hu_bd3 : ‖uAxEps P ax ε (γ s)‖ ≤ 3 := by
                  rw [hu_i]; refine (norm_add_le _ _).trans ?_
                  rw [he0_norm, norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg hbLT.1]
                  have h2n : ‖eQ - e0 s‖ ≤ 2 := (norm_sub_le _ _).trans (by rw [heQ_norm, he0_norm]; norm_num)
                  nlinarith only [hbLT.1, hbLT.2, h2n, norm_nonneg (eQ - e0 s)]
                have h3 : ‖(2 * Real.pi * (((1 / 2 : ℝ) * h : ℝ) : ℂ) * Complex.I) * uAxEps P ax ε (γ s)‖ ≤ 1 := by
                  rw [norm_mul, norm_mul, norm_mul, norm_mul, Complex.norm_I, mul_one, Complex.norm_ofNat,
                    Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos, Complex.norm_real, Real.norm_eq_abs,
                    abs_of_nonneg (by linarith)]
                  have hh_le : h ≤ 1 / 100 := by nlinarith only [hh_bd.2, hτ0, hτ1]
                  calc 2 * Real.pi * (1 / 2 * h) * ‖uAxEps P ax ε (γ s)‖
                      ≤ (2 * 3.15 * (1 / 2 * (1 / 100))) * 3 := mul_le_mul
                        (mul_le_mul (by linarith) (by linarith) (by linarith [hh_bd.1]) (by norm_num))
                        hu_bd3 (norm_nonneg _) (by norm_num)
                    _ ≤ 1 := by norm_num
                exact ((norm_add_le _ _).trans (add_le_add (norm_add_le _ _) le_rfl)).trans (by linarith)
              have hT_term : ‖(((bL * (boxBump1D_deriv ε tT * tT') : ℝ) : ℂ)) * (eQ - e0 s)‖ ≤
                  (if 1 / 2 - ε < |tT| then (1 : ℝ) else 0) * ((10 / ε) * |v - sS / c|) := by
                by_cases hTc : 1 / 2 - ε < |tT|
                · simp only [hTc, ↓reduceIte, one_mul]
                  rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_mul, abs_mul]
                  have htT'_bd : |tT'| ≤ |v - sS / c| := by
                    dsimp only [tT']; rw [abs_mul, abs_mul, abs_of_pos (by linarith : 0 < c)]
                    have hsign : |(if ax = 0 then (1 : ℝ) else -1)| = 1 := by split_ifs <;> norm_num
                    rw [hsign, one_mul]; nlinarith [abs_nonneg (v - sS / c)]
                  have h2n : ‖eQ - e0 s‖ ≤ 2 := (norm_sub_le _ _).trans (by rw [heQ_norm, he0_norm]; norm_num)
                  have hbL_le : |bL| ≤ 1 := by rw [abs_of_nonneg (hbb.2.2.2.1 _).1]; exact (hbb.2.2.2.1 _).2
                  have h5ε : 0 ≤ 5 / ε := div_nonneg (by norm_num) hε0.le
                  calc |bL| * (|boxBump1D_deriv ε tT| * |tT'|) * ‖eQ - e0 s‖
                      ≤ 1 * ((5 / ε) * |v - sS / c|) * 2 :=
                        mul_le_mul (mul_le_mul hbL_le (mul_le_mul (hbb.2.2.2.2.2.2.2.2 tT) htT'_bd (abs_nonneg _) h5ε)
                          (mul_nonneg (abs_nonneg _) (abs_nonneg _)) zero_le_one) h2n (norm_nonneg _) (mul_nonneg zero_le_one (mul_nonneg h5ε (abs_nonneg _)))
                    _ = (10 / ε) * |v - sS / c| := by ring
                · simp only [hTc, ↓reduceIte, zero_mul]; push Not at hTc
                  rw [hbb.2.2.2.2.2.2.1 _ hTc]; simp
              have hsplit : uEps_d s + (2 * Real.pi * (((1 / 2 : ℝ) * h : ℝ) : ℂ) * Complex.I) * uAxEps P ax ε (γ s) =
                  (((boxBump1D_deriv ε tL * tL' * bT : ℝ) : ℂ)) * (eQ - e0 s) +
                  (((bL * (boxBump1D_deriv ε tT * tT') : ℝ) : ℂ)) * (eQ - e0 s) +
                  (e0_d s + ((bL * bT : ℝ) : ℂ) * ((2 * Real.pi * ((1 - tL' : ℝ) : ℂ) * Complex.I) * eQ - e0_d s) +
                    (2 * Real.pi * (((1 / 2 : ℝ) * h : ℝ) : ℂ) * Complex.I) * uAxEps P ax ε (γ s)) := by
                rw [hud_i]; dsimp only [term_d, tL, tT, tL', tT', bL, bT, eQ]; push_cast; ring
              have htot_c := hsplit ▸ ((norm_add_le _ _).trans (add_le_add (norm_add_le _ _) le_rfl)).trans
                (add_le_add (add_le_add hL_term hT_term) hPh_term)
              by_cases hstau : sinTilt q.angle ≤ τ
              · simp only [hstau, ↓reduceIte]
                have hnn1 : 0 ≤ 4 * |h - 2 * (1 / c - 1)| := mul_nonneg (by norm_num) (abs_nonneg _)
                have hnn2 : 0 ≤ 8 * τ * |v - sS / c| := mul_nonneg (mul_nonneg (by norm_num) hτ0.le) (abs_nonneg _)
                linarith
              · simp only [hstau, hsin_lt, ↓reduceIte]; push Not at hstau
                have hgap : |v - sS / c| ≤ 12 * |sTildeAlpha P (2 * τ) (γ s) - sinTilt q.angle| := by
                  have h1 : |v - sS / c| ≤ 6 * τ := by
                    refine (abs_sub _ _).trans ?_
                    have hc_tight : (3 / 4 : ℝ) ≤ c := by
                      have hsq := cosTilt_sq_add_sinTilt_sq q.angle
                      have hc0 : 0 ≤ c := by unfold c cosTilt; exact le_trans (abs_nonneg _) (le_max_left _ _)
                      nlinarith only [hsq, hc0, hsin_lt, hτ0, hτ1, (sinTilt_bounds q.angle).1]
                    have h2' : |sS / c| ≤ 3 * τ := by
                      rw [abs_div, hsS_abs, abs_of_pos (by linarith : 0 < c), div_le_iff₀ (by linarith)]
                      nlinarith only [hc_tight, hsin_lt, hτ0]
                    linarith
                  have hdiff_s : τ / 2 ≤ |sTildeAlpha P (2 * τ) (γ s) - sinTilt q.angle| := by
                    have hlt : sTildeAlpha P (2 * τ) (γ s) < τ / 2 := hgp.2.2.2.2
                    rw [abs_of_neg (by linarith)]; linarith
                  linarith
                have hnn1 : 0 ≤ 240 * τ * |sTildeAlpha P (2 * τ) (γ s) - sinTilt q.angle| := mul_nonneg (mul_nonneg (by norm_num) hτ0.le) (abs_nonneg _)
                have hcol_nn : 0 ≤ (if 1 / 2 - ε < |tT| then (1 : ℝ) else 0) := by split_ifs <;> norm_num
                have hmul := mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hgap (div_nonneg (by norm_num : (0 : ℝ) ≤ 10) hε0.le)) hcol_nn
                have heq120 : (if 1 / 2 - ε < |tT| then (1 : ℝ) else 0) * ((10 / ε) * (12 * |sTildeAlpha P (2 * τ) (γ s) - sinTilt q.angle|)) =
                    (120 / ε) * (if 1 / 2 - ε < |tT| then (1 : ℝ) else 0) * |sTildeAlpha P (2 * τ) (γ s) - sinTilt q.angle| := by ring
                linarith only [htot_c, hmul, heq120, hnn1]
            · push Not at hcoll
              have hL_le : |tL| ≤ 1 / 2 - ε := by
                fin_cases ax
                · simpa [Fin.zero_eta, Fin.isValue, tL] using hcoll.1
                · simpa [Fin.mk_one, Fin.isValue, tL] using hcoll.2
              have hT_le : |tT| ≤ 1 / 2 - ε := by
                fin_cases ax
                · simpa [Fin.zero_eta, Fin.isValue, tT, transAx] using hcoll.2
                · simpa [Fin.mk_one, Fin.isValue, tT, transAx] using hcoll.1
              have hbL1 : bL = 1 := hbb.2.2.2.2.2.1 _ hL_le
              have hbT1 : bT = 1 := hbb.2.2.2.2.2.1 _ hT_le
              have hbLd0 : boxBump1D_deriv ε tL = 0 := hbb.2.2.2.2.2.2.1 _ hL_le
              have hbTd0 : boxBump1D_deriv ε tT = 0 := hbb.2.2.2.2.2.2.1 _ hT_le
              have hcore_eq : uEps_d s + (2 * Real.pi * (((1 / 2 : ℝ) * h : ℝ) : ℂ) * Complex.I) * uAxEps P ax ε (γ s) =
                  (2 * Real.pi * (((1 - tL') + (1 / 2 : ℝ) * h : ℝ) : ℂ) * Complex.I) * eQ := by
                rw [hud_i, hu_i]; dsimp only [term_d, tL, tT, tL', tT', bL, bT, eQ] at hbL1 hbT1 hbLd0 hbTd0 ⊢
                rw [hbL1, hbT1, hbLd0, hbTd0]; push_cast; ring
              rw [hcore_eq, norm_mul, heQ_norm, mul_one, norm_mul, norm_mul, norm_mul, Complex.norm_I, mul_one,
                Complex.norm_ofNat, Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos, Complex.norm_real, Real.norm_eq_abs,
                hcore_id]
              have hbase : 2 * Real.pi * |(1 / 2 : ℝ) * (h - 2 * (1 / c - 1)) + sS * (sS / c - v)| ≤
                  3.15 * |h - 2 * (1 / c - 1)| + 6.3 * sinTilt q.angle * |v - sS / c| := by
                have hpi_t : Real.pi < 3.15 := Real.pi_lt_d2
                have h1 := abs_add_le ((1 / 2 : ℝ) * (h - 2 * (1 / c - 1))) (sS * (sS / c - v))
                rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), abs_mul, hsS_abs, abs_sub_comm (sS / c) v] at h1
                have h2pi := mul_le_mul_of_nonneg_left h1 Real.two_pi_pos.le
                have hBC : 0 ≤ sinTilt q.angle * |v - sS / c| := mul_nonneg (sinTilt_bounds q.angle).1 (abs_nonneg _)
                have h315 : 2 * Real.pi * ((1 / 2 : ℝ) * |h - 2 * (1 / c - 1)| + sinTilt q.angle * |v - sS / c|) ≤
                    2 * 3.15 * ((1 / 2 : ℝ) * |h - 2 * (1 / c - 1)| + sinTilt q.angle * |v - sS / c|) :=
                  mul_le_mul_of_nonneg_right (by linarith) (add_nonneg (mul_nonneg (by norm_num) (abs_nonneg _)) hBC)
                linarith only [h2pi, h315]
              by_cases hstau : sinTilt q.angle ≤ τ
              · simp only [hstau, ↓reduceIte]
                have hnn1 : 0 ≤ (10 / ε) * (if 1 / 2 - ε < |tT| then (1 : ℝ) else 0) * |v - sS / c| :=
                  mul_nonneg (mul_nonneg (div_nonneg (by norm_num) hε0.le) (by split_ifs <;> norm_num)) (abs_nonneg _)
                have hnn2 : 0 ≤ 100 * (if 1 / 2 - ε < |q.canonLocal (γ s) 0| ∨ 1 / 2 - ε < |q.canonLocal (γ s) 1| then (1 : ℝ) else 0) :=
                  mul_nonneg (by norm_num) (by split_ifs <;> norm_num)
                have hm := mul_le_mul_of_nonneg_right hstau (abs_nonneg (v - sS / c))
                nlinarith only [hbase, hm, hnn1, hnn2, abs_nonneg (h - 2 * (1 / c - 1)), abs_nonneg (v - sS / c), (sinTilt_bounds q.angle).1, hτ0]
              · simp only [hstau, hsin_lt, ↓reduceIte]; push Not at hstau
                have hc_tight : (3 / 4 : ℝ) ≤ c := by
                  have hsq := cosTilt_sq_add_sinTilt_sq q.angle
                  have hc0 : 0 ≤ c := by unfold c cosTilt; exact le_trans (abs_nonneg _) (le_max_left _ _)
                  nlinarith only [hsq, hc0, hsin_lt, hτ0, hτ1, (sinTilt_bounds q.angle).1]
                have hsec : 0 ≤ 1 / c - 1 ∧ 1 / c - 1 ≤ 4 * τ ^ 2 := by
                  have hsq := cosTilt_sq_add_sinTilt_sq q.angle
                  have h1 : 1 / c - 1 = (1 - c) / c := by field_simp [show c ≠ 0 by linarith]
                  have h2 : (1 + c) * (1 - c) = sinTilt q.angle ^ 2 := by nlinarith only [hsq]
                  have hsin_sq : sinTilt q.angle ^ 2 ≤ 4 * τ ^ 2 := by nlinarith only [hsin_lt, (sinTilt_bounds q.angle).1, hτ0]
                  refine ⟨by rw [h1]; exact div_nonneg (by linarith) (by linarith), ?_⟩
                  rw [h1, div_le_iff₀ (by linarith)]
                  have h1c : (7 / 4 : ℝ) * (1 - c) ≤ 4 * τ ^ 2 := by nlinarith only [h2, hsin_sq, hc_tight, hc_le1]
                  have h4c : 3 * τ ^ 2 ≤ 4 * τ ^ 2 * c := by nlinarith only [hc_tight, sq_nonneg τ]
                  linarith only [h1c, h4c, sq_nonneg τ]
                have hv_diff : |v - sS / c| ≤ 6 * τ := by
                  refine (abs_sub _ _).trans ?_
                  have h2' : |sS / c| ≤ 3 * τ := by
                    rw [abs_div, hsS_abs, abs_of_pos (by linarith : 0 < c), div_le_iff₀ (by linarith)]
                    nlinarith only [hc_tight, hsin_lt, hτ0]
                  linarith
                have hh_diff : |h - 2 * (1 / c - 1)| ≤ 8 * τ ^ 2 := by
                  rw [abs_le]; constructor <;> linarith [hh_bd.1, hh_bd.2, hsec.1, hsec.2]
                have hdiff_s : τ / 2 ≤ |sTildeAlpha P (2 * τ) (γ s) - sinTilt q.angle| := by
                  have hlt : sTildeAlpha P (2 * τ) (γ s) < τ / 2 := hgp.2.2.2.2
                  rw [abs_of_neg (by linarith)]; linarith
                have hnn1 : 0 ≤ (120 / ε) * (if 1 / 2 - ε < |tT| then (1 : ℝ) else 0) * |sTildeAlpha P (2 * τ) (γ s) - sinTilt q.angle| :=
                  mul_nonneg (mul_nonneg (div_nonneg (by norm_num) hε0.le) (by split_ifs <;> norm_num)) (abs_nonneg _)
                have hnn2 : 0 ≤ 100 * (if 1 / 2 - ε < |q.canonLocal (γ s) 0| ∨ 1 / 2 - ε < |q.canonLocal (γ s) 1| then (1 : ℝ) else 0) :=
                  mul_nonneg (by norm_num) (by split_ifs <;> norm_num)
                have h101 : 3.15 * |h - 2 * (1 / c - 1)| + 6.3 * sinTilt q.angle * |v - sS / c| ≤ 120 * τ ^ 2 := by
                  have hterm2 : sinTilt q.angle * |v - sS / c| ≤ 12 * τ ^ 2 := by
                    nlinarith only [hsin_lt, hv_diff, (sinTilt_bounds q.angle).1, abs_nonneg (v - sS / c), hτ0]
                  nlinarith only [hh_diff, hterm2, sq_nonneg τ]
                have h240 : 120 * τ ^ 2 ≤ 240 * τ * |sTildeAlpha P (2 * τ) (γ s) - sinTilt q.angle| := by
                  nlinarith only [hdiff_s, hτ0]
                linarith only [hbase, h101, h240, hnn1, hnn2]
          have hsingle := Finset.single_le_sum (f := fun q' : UnitSquare => qMaj q' (γ s))
            (fun q' _ => hqMaj_nn q' (γ s)) hq
          have hH_ge : ∑ q' ∈ P.squares, qMaj q' (γ s) ≤ H_maj (γ s) := by
            dsimp only [H_maj]
            have h1 : 0 ≤ hNegDom (γ s) := add_nonneg (Set.indicator_nonneg (fun _ _ => mul_nonneg (by norm_num) (hvh.2.2.2.2.1 _).1) _)
              (Set.indicator_nonneg (fun _ _ => by norm_num) _)
            have h2 : 0 ≤ P.void.indicator (fun _ => (8 : ℝ)) (γ s) := Set.indicator_nonneg (fun _ _ => by norm_num) _
            linarith
          linarith
        · push Not at hex
          have hzero_i : ∀ q ∈ P.squares,
              boxBump1D ε (q.canonLocal (γ s) 0) * boxBump1D ε (q.canonLocal (γ s) 1) = 0 ∧
              term_d q s = 0 := fun q hq => by
            have hnot := hex q hq; rw [(q.mem_regions_iff_canonLocal _).1] at hnot
            have hge : 1 / 2 ≤ |q.canonLocal (γ s) 0| ∨ 1 / 2 ≤ |q.canonLocal (γ s) 1| := by
              by_contra hlt; push Not at hlt; exact hnot hlt
            have h01 : boxBump1D ε (q.canonLocal (γ s) 0) * boxBump1D ε (q.canonLocal (γ s) 1) = 0 := by
              rcases hge with h | h; rw [hbb.2.2.2.2.1 _ h, zero_mul]; rw [hbb.2.2.2.2.1 _ h, mul_zero]
            refine ⟨h01, ?_⟩
            dsimp only [term_d]
            have hge' : 1 / 2 ≤ |q.canonLocal (γ s) ax| ∨ 1 / 2 ≤ |q.canonLocal (γ s) (transAx ax)| := by
              fin_cases ax
              · simpa [Fin.zero_eta, Fin.isValue, transAx] using hge
              · simpa [Fin.mk_one, Fin.isValue, transAx] using hge.symm
            rcases hge' with h | h
            · rw [hbb.2.2.2.2.1 _ h, hbb.2.2.2.2.2.2.2.1 _ h]; simp
            · rw [hbb.2.2.2.2.1 _ h, hbb.2.2.2.2.2.2.2.1 _ h]; simp
          have hu_v : uAxEps P ax ε (γ s) = e0 s := by
            unfold uAxEps; rw [hγ_ax, hη1, Complex.ofReal_one, one_mul, add_sub_cancel,
              Finset.sum_eq_zero fun q hq => by rw [(hzero_i q hq).1, Complex.ofReal_zero, zero_mul], add_zero]
          have hud_v : uEps_d s = e0_d s := by
            dsimp only [uEps_d]; rw [hη1, hηd0, zero_div, Complex.ofReal_zero, zero_mul, zero_add, Complex.ofReal_one, one_mul,
              Finset.sum_eq_zero fun q hq => (hzero_i q hq).2, add_zero]
          have hmemV : γ s ∈ P.void := by
            refine ⟨?_, ?_⟩
            · fin_cases ax
              · exact ⟨by simp [Fin.zero_eta, Fin.isValue, γ, ptAx]; exact hs0.le,
                  by simp [Fin.zero_eta, Fin.isValue, γ, ptAx]; exact hs.2.trans hx.2,
                  by simp [Fin.zero_eta, Fin.isValue, γ, ptAx]; exact hgp.1.le,
                  by simp [Fin.zero_eta, Fin.isValue, γ, ptAx]; exact hgp.2.1.le⟩
              · exact ⟨by simp [Fin.mk_one, Fin.isValue, γ, ptAx]; exact hgp.1.le,
                  by simp [Fin.mk_one, Fin.isValue, γ, ptAx]; exact hgp.2.1.le,
                  by simp [Fin.mk_one, Fin.isValue, γ, ptAx]; exact hs0.le,
                  by simp [Fin.mk_one, Fin.isValue, γ, ptAx]; exact hs.2.trans hx.2⟩
            · intro hmem; rcases Set.mem_iUnion₂.mp hmem with ⟨q, hq, hi⟩; exact hex q hq hi
          have h8 : ‖e0_d s + (2 * Real.pi * (((1 / 2 : ℝ) * hTauField P τ (γ s) : ℝ) : ℂ) * Complex.I) * e0 s‖ ≤ 8 := by
            have hrew : e0_d s + (2 * Real.pi * (((1 / 2 : ℝ) * hTauField P τ (γ s) : ℝ) : ℂ) * Complex.I) * e0 s =
                (2 * Real.pi * ((1 + (1 / 2 : ℝ) * hTauField P τ (γ s) : ℝ) : ℂ) * Complex.I) * e0 s := by
              dsimp only [e0_d]; push_cast; ring
            rw [hrew, norm_mul, he0_norm, mul_one, norm_mul, norm_mul, norm_mul, Complex.norm_I, mul_one,
              Complex.norm_ofNat, Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos,
              Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (by linarith [(hvh.2.2.2.2.1 (γ s)).1])]
            have hpi_t : Real.pi < 3.15 := Real.pi_lt_d2
            have hh_le : hTauField P τ (γ s) ≤ 1 / 100 := by nlinarith [(hvh.2.2.2.2.1 (γ s)).2, hτ0, hτ1]
            nlinarith [Real.pi_pos, hh_le]
          have hH_ge : (8 : ℝ) ≤ H_maj (γ s) := by
            dsimp only [H_maj]; rw [Set.indicator_of_mem hmemV]
            have h1 : 0 ≤ hNegDom (γ s) := add_nonneg (Set.indicator_nonneg (fun _ _ => mul_nonneg (by norm_num) (hvh.2.2.2.2.1 _).1) _)
              (Set.indicator_nonneg (fun _ _ => by norm_num) _)
            have h2 : 0 ≤ ∑ q ∈ P.squares, qMaj q (γ s) :=
              Finset.sum_nonneg fun q _ => hqMaj_nn q (γ s)
            linarith
          rw [hud_v, hu_v]; linarith
    have hnorm_eq : ‖uAxEps P ax ε (γ x) - wPhaseAx P τ ax (γ x)‖ = ‖F x - F (-2)‖ := by
      rw [hF_m2]; dsimp only [F]
      have h1 : uAxEps P ax ε (γ x) * Eφ x - 1 = (uAxEps P ax ε (γ x) - wPhaseAx P τ ax (γ x)) * Eφ x := by
        rw [sub_mul, hEφ_mul]
      rw [h1, norm_mul, hEφ_norm, mul_one]
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun s _ => hF_d s) (hF_c.intervalIntegrable (-2) x)
    rw [hnorm_eq, ← hftc, intervalIntegral.integral_of_le (by linarith [hx.1] : (-2 : ℝ) ≤ x), ← integral_Icc_eq_integral_Ioc]
    have hF'_int : IntegrableOn (fun s => ‖F' s‖) (Set.Icc (-2 : ℝ) x) volume := hF_c.norm.integrableOn_Icc
    have hHmaj_bd_c : ∃ B : ℝ, 0 ≤ B ∧ ∀ p, H_maj p ≤ B := by
      have hB_q_nn : 0 ≤ 4 * (8 * τ ^ 2 + 2) + 8 * τ * (3 * τ + 2) + (10 / ε) * (3 * τ + 2) + 240 * τ * (2 * τ + 1) + (120 / ε) * (2 * τ + 1) + 100 := by
        have h1 : 0 ≤ 4 * (8 * τ ^ 2 + 2) := by nlinarith [sq_nonneg τ]
        have h2 : 0 ≤ 8 * τ * (3 * τ + 2) := by nlinarith [hτ0]
        have h3 : 0 ≤ (10 / ε) * (3 * τ + 2) := mul_nonneg (div_nonneg (by norm_num) hε0.le) (by linarith)
        have h4 : 0 ≤ 240 * τ * (2 * τ + 1) := by nlinarith [hτ0]
        have h5 : 0 ≤ (120 / ε) * (2 * τ + 1) := mul_nonneg (div_nonneg (by norm_num) hε0.le) (by linarith)
        linarith
      have hB_nn : 0 ≤ 10 * (8 * τ ^ 2) + 40 + 8 + (P.squares.card : ℝ) * (4 * (8 * τ ^ 2 + 2) + 8 * τ * (3 * τ + 2) + (10 / ε) * (3 * τ + 2) + 240 * τ * (2 * τ + 1) + (120 / ε) * (2 * τ + 1) + 100) :=
        add_nonneg (by nlinarith [sq_nonneg τ]) (mul_nonneg (Nat.cast_nonneg _) hB_q_nn)
      refine ⟨10 * (8 * τ ^ 2) + 40 + 8 + (P.squares.card : ℝ) * (4 * (8 * τ ^ 2 + 2) + 8 * τ * (3 * τ + 2) + (10 / ε) * (3 * τ + 2) + 240 * τ * (2 * τ + 1) + (120 / ε) * (2 * τ + 1) + 100), hB_nn, fun p => ?_⟩
      dsimp only [H_maj, hNegDom]
      have h1 : (Set.Icc (-2 : ℝ) 0).indicator (fun _ => 10 * hTauField P τ p) (p ax) ≤ 10 * (8 * τ ^ 2) := by
        by_cases hm : p ax ∈ Set.Icc (-2 : ℝ) 0
        · rw [Set.indicator_of_mem hm]; linarith [(hvh.2.2.2.2.1 p).2]
        · rw [Set.indicator_of_notMem hm]; nlinarith [sq_nonneg τ]
      have h2 : stripNeg.indicator (fun _ => (40 : ℝ)) p ≤ 40 := by
        by_cases hm : p ∈ stripNeg <;> simp [hm]
      have h3 : P.void.indicator (fun _ => (8 : ℝ)) p ≤ 8 := by
        by_cases hm : p ∈ P.void <;> simp [hm]
      have h4 : ∑ q ∈ P.squares, qMaj q p ≤ (P.squares.card : ℝ) * (4 * (8 * τ ^ 2 + 2) + 8 * τ * (3 * τ + 2) + (10 / ε) * (3 * τ + 2) + 240 * τ * (2 * τ + 1) + (120 / ε) * (2 * τ + 1) + 100) := by
        have hpt_q : ∀ q ∈ P.squares, qMaj q p ≤ 4 * (8 * τ ^ 2 + 2) + 8 * τ * (3 * τ + 2) + (10 / ε) * (3 * τ + 2) + 240 * τ * (2 * τ + 1) + (120 / ε) * (2 * τ + 1) + 100 := by
          intro q _
          dsimp only [qMaj]
          by_cases hm : p ∈ q.openRegion
          · rw [Set.indicator_of_mem hm]
            have hcT : (if 1 / 2 - ε < |q.canonLocal p (transAx ax)| then (1 : ℝ) else 0) ≤ 1 := by split_ifs <;> norm_num
            have hcA : (if 1 / 2 - ε < |q.canonLocal p 0| ∨ 1 / 2 - ε < |q.canonLocal p 1| then (1 : ℝ) else 0) ≤ 1 := by split_ifs <;> norm_num
            by_cases hst : sinTilt q.angle ≤ τ
            · simp only [hst, ↓reduceIte]
              have hc0 : (1 / 2 : ℝ) ≤ cosTilt q.angle := by
                have hsq := cosTilt_sq_add_sinTilt_sq q.angle
                have hc_nn : 0 ≤ cosTilt q.angle := by unfold cosTilt; exact le_trans (abs_nonneg _) (le_max_left _ _)
                nlinarith only [hsq, hc_nn, hst, hτ0, hτ1, (sinTilt_bounds q.angle).1]
              have hsec : |2 * (1 / cosTilt q.angle - 1)| ≤ 2 := by
                have h1 : 1 / cosTilt q.angle ≤ 2 := by rw [div_le_iff₀ (by linarith)]; linarith
                have h2 : 1 ≤ 1 / cosTilt q.angle := by
                  rw [le_div_iff₀ (by linarith)]; linarith [(sinTilt_bounds q.angle).2.2.2]
                rw [abs_of_nonneg (by linarith)]; linarith
              have htan : |signedSin q.angle / cosTilt q.angle| ≤ 2 := by
                rw [abs_div, abs_signedSin_eq, abs_of_pos (by linarith), div_le_iff₀ (by linarith)]
                have hsin1 : sinTilt q.angle ≤ 1 := (sinTilt_bounds _).2.1.trans (div_le_one_of_le₀
                  (by rw [← Real.sqrt_one]; exact Real.sqrt_le_sqrt (by norm_num)) (Real.sqrt_nonneg _))
                linarith
              have hh_b : |hTauField P τ p - 2 * (1 / cosTilt q.angle - 1)| ≤ 8 * τ ^ 2 + 2 :=
                (abs_sub _ _).trans (by rw [abs_of_nonneg (hvh.2.2.2.2.1 p).1]; linarith [(hvh.2.2.2.2.1 p).2])
              have hv_b : |vTauField P τ p - signedSin q.angle / cosTilt q.angle| ≤ 3 * τ + 2 :=
                (abs_sub _ _).trans (by linarith [hvh.1.2.2.2.1 p])
              have h10 : (10 / ε) * (if 1 / 2 - ε < |q.canonLocal p (transAx ax)| then (1 : ℝ) else 0) * |vTauField P τ p - signedSin q.angle / cosTilt q.angle| ≤ (10 / ε) * (3 * τ + 2) := by
                have hnn : 0 ≤ (10 / ε) := div_nonneg (by norm_num) hε0.le
                calc _ ≤ (10 / ε) * 1 * (3 * τ + 2) := mul_le_mul (mul_le_mul_of_nonneg_left hcT hnn) hv_b (abs_nonneg _) (mul_nonneg hnn zero_le_one)
                  _ = _ := by ring
              have h4n : 0 ≤ 240 * τ * (2 * τ + 1) := by nlinarith only [hτ0]
              have h5n : 0 ≤ (120 / ε) * (2 * τ + 1) := mul_nonneg (div_nonneg (by norm_num) hε0.le) (by linarith)
              nlinarith only [hh_b, hv_b, h10, hcA, h4n, h5n, hτ0]
            · by_cases hlt : sinTilt q.angle < 2 * τ
              · simp only [hst, hlt, ↓reduceIte]
                have hs_b : |sTildeAlpha P (2 * τ) p - sinTilt q.angle| ≤ 2 * τ + 1 :=
                  (abs_sub _ _).trans (by
                    have hsb := (rhoLambda_majorant_props hL hτ0 P).2.2.1 p
                    have hsin1 : sinTilt q.angle ≤ 1 := (sinTilt_bounds _).2.1.trans (div_le_one_of_le₀
                      (by rw [← Real.sqrt_one]; exact Real.sqrt_le_sqrt (by norm_num)) (Real.sqrt_nonneg _))
                    rw [abs_of_nonneg hsb.1, abs_of_nonneg (sinTilt_bounds _).1]; linarith)
                have h120 : (120 / ε) * (if 1 / 2 - ε < |q.canonLocal p (transAx ax)| then (1 : ℝ) else 0) * |sTildeAlpha P (2 * τ) p - sinTilt q.angle| ≤ (120 / ε) * (2 * τ + 1) := by
                  have hnn : 0 ≤ (120 / ε) := div_nonneg (by norm_num) hε0.le
                  calc _ ≤ (120 / ε) * 1 * (2 * τ + 1) := mul_le_mul (mul_le_mul_of_nonneg_left hcT hnn) hs_b (abs_nonneg _) (mul_nonneg hnn zero_le_one)
                    _ = _ := by ring
                have h1n : 0 ≤ 4 * (8 * τ ^ 2 + 2) := by nlinarith only [sq_nonneg τ]
                have h2n : 0 ≤ 8 * τ * (3 * τ + 2) := by nlinarith only [hτ0]
                have h3n : 0 ≤ (10 / ε) * (3 * τ + 2) := mul_nonneg (div_nonneg (by norm_num) hε0.le) (by linarith)
                nlinarith only [hs_b, h120, hcA, h1n, h2n, h3n, hτ0]
              · simp only [hst, hlt, ↓reduceIte]; exact hB_q_nn
          · rw [Set.indicator_of_notMem hm]; exact hB_q_nn
        calc ∑ q ∈ P.squares, qMaj q p
            ≤ ∑ _q ∈ P.squares, (4 * (8 * τ ^ 2 + 2) + 8 * τ * (3 * τ + 2) + (10 / ε) * (3 * τ + 2) + 240 * τ * (2 * τ + 1) + (120 / ε) * (2 * τ + 1) + 100) := Finset.sum_le_sum hpt_q
          _ = (P.squares.card : ℝ) * (4 * (8 * τ ^ 2 + 2) + 8 * τ * (3 * τ + 2) + (10 / ε) * (3 * τ + 2) + 240 * τ * (2 * τ + 1) + (120 / ε) * (2 * τ + 1) + 100) := by
              rw [Finset.sum_const, nsmul_eq_mul]
      linarith
    rcases hHmaj_bd_c with ⟨BM, hBM_nn, hBM⟩
    have hHmaj_γ_int : IntegrableOn (fun s => H_maj (γ s)) (Set.Icc (-2 : ℝ) x) volume :=
      (integrableOn_const (C := BM) (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).mono'
        (hHmaj_meas.comp hγ_c.measurable).aestronglyMeasurable
        (Eventually.of_forall fun s => by rw [Real.norm_eq_abs, abs_of_nonneg (hHmaj_nn _)]; exact hBM _)
    exact (norm_integral_le_integral_norm _).trans (setIntegral_mono_on hF'_int hHmaj_γ_int measurableSet_Icc hpt_F')
  -- Global `L¹` bound for `H_maj`
  have hHmaj_L1 : Integrable H_maj volume ∧ ∫ p : Fin 2 → ℝ, H_maj p ≤ (C_fl_acc / 4) * D + (40 * L + 400 * (P.squares.card : ℝ)) * ε := by
    have hhNeg_int : Integrable hNegDom volume ∧ ∫ p : Fin 2 → ℝ, hNegDom p ≤ 20 * C_con * D + 40 * L * ε := by
      have hi1 : Integrable (fun p : Fin 2 → ℝ => (Set.Icc (-2 : ℝ) 0).indicator (fun _ => 10 * hTauField P τ p) (p ax)) volume :=
        (hvh.2.2.2.2.2.2.2.1.1.const_mul 10).indicator ((continuous_apply ax).measurable measurableSet_Icc)
      have hS1 : MeasurableSet stripNeg :=
        ((continuous_apply ax).measurable measurableSet_Icc).inter ((continuous_apply (transAx ax)).measurable measurableSet_Icc)
      have hvolS : volume stripNeg = ENNReal.ofReal (L * ε) := by
        have hpre : (fun p : ℝ × ℝ => ptAx ax p.1 p.2) ⁻¹' stripNeg = Set.Icc (-ε) 0 ×ˢ Set.Icc (0 : ℝ) L := by
          ext p; fin_cases ax <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, stripNeg, ptAx, transAx, vec2, Prod.le_def] <;> tauto
        rw [← hpt_mp.measure_preimage hS1.nullMeasurableSet, hpre, Measure.volume_eq_prod, Measure.prod_prod,
          Real.volume_Icc, Real.volume_Icc, ← ENNReal.ofReal_mul (by linarith)]
        congr 1; ring
      have hi2 : Integrable (stripNeg.indicator (fun _ => (40 : ℝ))) volume :=
        (integrableOn_const (by rw [hvolS]; exact ENNReal.ofReal_ne_top)).integrable_indicator hS1
      have hbound1 : ∫ p : Fin 2 → ℝ, (Set.Icc (-2 : ℝ) 0).indicator (fun _ => 10 * hTauField P τ p) (p ax) ≤ 20 * C_con * D := by
        rw [← hpt_e.integral_comp' (g := fun p => (Set.Icc (-2 : ℝ) 0).indicator (fun _ => 10 * hTauField P τ p) (p ax))]
        simp_rw [ptAxEquiv_apply]
        have hfn : (fun p : ℝ × ℝ => (Set.Icc (-2 : ℝ) 0).indicator (fun _ => 10 * hTauField P τ (ptAx ax p.1 p.2)) (ptAx ax p.1 p.2 ax)) =
            fun p => (Set.Icc (-1 : ℝ) 0).indicator (fun _ => 10 * hTauField P τ (ptAx ax p.1 p.2)) p.1 := by
          funext p
          have hax : ptAx ax p.1 p.2 ax = p.1 := by fin_cases ax <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, ptAx, vec2]
          rw [hax]
          by_cases hm1 : p.1 ∈ Set.Icc (-1 : ℝ) 0
          · rw [Set.indicator_of_mem (⟨by linarith [hm1.1], hm1.2⟩ : p.1 ∈ Set.Icc (-2 : ℝ) 0), Set.indicator_of_mem hm1]
          · rw [Set.indicator_of_notMem hm1]
            by_cases hm2 : p.1 ∈ Set.Icc (-2 : ℝ) 0
            · rw [Set.indicator_of_mem hm2]
              have hle1 : p.1 ≤ -1 := by simp only [Set.mem_Icc, not_and_or, not_le] at hm1; rcases hm1 with h | h; linarith; linarith [hm2.2]
              have hz : hTauField P τ (ptAx ax p.1 p.2) = 0 := by
                apply smoothTileField_zero_of_coord_le_neg1; fin_cases ax
                · left; simpa [Fin.zero_eta, Fin.isValue, ptAx, vec2] using hle1
                · right; simpa [Fin.mk_one, Fin.isValue, ptAx, vec2] using hle1
              rw [hz, mul_zero]
            · rw [Set.indicator_of_notMem hm2]
        have hi_q : Integrable (fun p : ℝ × ℝ => (Set.Icc (-1 : ℝ) 0).indicator (fun _ => 10 * hTauField P τ (ptAx ax p.1 p.2)) p.1) volume := by
          rw [← hfn]; exact hpt_mp.integrable_comp_of_integrable hi1
        rw [show (fun p : ℝ × ℝ => ((Set.Icc (-2 : ℝ) 0).indicator (fun _ => 10 * hTauField P τ (ptAx ax p.1 p.2)) (ptAx ax p.1 p.2 ax))) = _ from hfn,
          Measure.volume_eq_prod, integral_prod _ (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hi_q)]
        have hd_int : Integrable (fun p : ℝ × ℝ => |hTauField_d1 P τ ax (ptAx ax p.1 p.2)|) (volume.prod volume) :=
          Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hpt_mp.integrable_comp_of_integrable (hvh.2.2.2.2.2.2.1 ax).1.abs
        have hslice_s : ∀ s : ℝ, ∫ y : ℝ, (Set.Icc (-1 : ℝ) 0).indicator (fun _ => 10 * hTauField P τ (ptAx ax s y)) s ≤
            (Set.Icc (-1 : ℝ) 0).indicator (fun _ => 10 * ∫ p : ℝ × ℝ, |hTauField_d1 P τ ax (ptAx ax p.1 p.2)|) s := by
          intro s
          by_cases hs : s ∈ Set.Icc (-1 : ℝ) 0
          · simp only [Set.indicator_of_mem hs]
            have hpt_y : ∀ y : ℝ, 10 * hTauField P τ (ptAx ax s y) ≤ 10 * ∫ t : ℝ, |hTauField_d1 P τ ax (ptAx ax t y)| := by
              intro y
              refine mul_le_mul_of_nonneg_left ?_ (by norm_num)
              have hz1 : hTauField P τ (ptAx ax (-1) y) = 0 := by
                apply smoothTileField_zero_of_coord_le_neg1; fin_cases ax
                · left; simp [Fin.zero_eta, Fin.isValue, ptAx, vec2]
                · right; simp [Fin.mk_one, Fin.isValue, ptAx, vec2]
              have hd_t : ∀ t ∈ Set.uIcc (-1 : ℝ) s, HasDerivAt (fun r => hTauField P τ (ptAx ax r y)) (hTauField_d1 P τ ax (ptAx ax t y)) t := by
                intro t _
                refine hasDerivAt_shift_zero ?_
                have hfn' : (fun r : ℝ => hTauField P τ (ptAx ax (t + r) y)) = fun r : ℝ => hTauField P τ (ptAx ax t y + r • stdBasis2 ax) := by
                  funext r; congr 1; ext i; fin_cases ax <;> fin_cases i <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, ptAx, vec2, stdBasis2]
                rw [hfn']; exact hvh.2.2.2.2.2.1 ax (ptAx ax t y)
              have hci : IntervalIntegrable (fun t => hTauField_d1 P τ ax (ptAx ax t y)) volume (-1) s :=
                ((hvh.2.1.2 ax).comp (hpt_cont.comp (continuous_id.prodMk (continuous_const (y := y))))).intervalIntegrable (-1) s
              have hv := intervalIntegral.integral_eq_sub_of_hasDerivAt hd_t hci
              rw [hz1, sub_zero] at hv
              have hti : Integrable (fun t => |hTauField_d1 P τ ax (ptAx ax t y)|) volume := by
                refine ((hvh.2.1.2 ax).comp (hpt_cont.comp (continuous_id.prodMk continuous_const))).abs.integrable_of_hasCompactSupport ?_
                refine HasCompactSupport.of_support_subset_isCompact (isCompact_Icc (a := -(L + 1)) (b := L + 1)) fun t ht => ?_
                by_contra hnot; apply ht; rw [Set.mem_Icc, not_and_or, not_le, not_le] at hnot
                have hge : L + 1 ≤ max |(ptAx ax t y) 0| |(ptAx ax t y) 1| := by
                  fin_cases ax
                  · exact le_trans (by rcases hnot with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_left _ _)
                  · exact le_trans (by rcases hnot with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_right _ _)
                simp only [Function.comp_apply, id_eq]; rw [hvh.2.2.2.1 ax _ hge, abs_zero]
              rw [← hv, intervalIntegral.integral_of_le hs.1]
              exact (le_abs_self _).trans (abs_integral_le_integral_abs.trans (setIntegral_le_integral hti (Eventually.of_forall fun _ => abs_nonneg _)))
            have hi_hy : Integrable (fun y : ℝ => 10 * hTauField P τ (ptAx ax s y)) volume := by
              refine (continuous_const.mul (hvh.2.1.1.comp (hpt_cont.comp (continuous_const.prodMk continuous_id)))).integrable_of_hasCompactSupport ?_
              refine HasCompactSupport.of_support_subset_isCompact (isCompact_Icc (a := -(L + 1)) (b := L + 1)) fun y hy => ?_
              by_contra hnot; apply hy; rw [Set.mem_Icc, not_and_or, not_le, not_le] at hnot
              have hge : L + 1 ≤ max |(ptAx ax s y) 0| |(ptAx ax s y) 1| := by
                fin_cases ax
                · exact le_trans (by rcases hnot with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_right _ _)
                · exact le_trans (by rcases hnot with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_left _ _)
              simp only [Pi.mul_apply, Function.comp_apply, id_eq]; rw [hvh.2.2.1 _ hge, mul_zero]
            have hi_rhs : Integrable (fun y : ℝ => 10 * ∫ t : ℝ, |hTauField_d1 P τ ax (ptAx ax t y)|) volume :=
              hd_int.integral_prod_right.const_mul 10
            calc ∫ y : ℝ, 10 * hTauField P τ (ptAx ax s y)
                ≤ ∫ y : ℝ, 10 * ∫ t : ℝ, |hTauField_d1 P τ ax (ptAx ax t y)| := integral_mono hi_hy hi_rhs hpt_y
              _ = 10 * ∫ y : ℝ, ∫ t : ℝ, |hTauField_d1 P τ ax (ptAx ax t y)| := integral_const_mul _ _
              _ = 10 * ∫ p : ℝ × ℝ, |hTauField_d1 P τ ax (ptAx ax p.1 p.2)| := by
                  rw [Measure.volume_eq_prod, integral_prod_symm _ hd_int]
          · simp only [Set.indicator_of_notMem hs, integral_zero, le_rfl]
        have hdom_s : Integrable (fun s : ℝ => (Set.Icc (-1 : ℝ) 0).indicator (fun _ => 10 * ∫ p : ℝ × ℝ, |hTauField_d1 P τ ax (ptAx ax p.1 p.2)|) s) volume :=
          (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).integrable_indicator measurableSet_Icc
        have hL_s : Integrable (fun s : ℝ => ∫ y : ℝ, (Set.Icc (-1 : ℝ) 0).indicator (fun _ => 10 * hTauField P τ (ptAx ax s y)) s) volume :=
          (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hi_q).integral_prod_left
        calc ∫ s : ℝ, ∫ y : ℝ, (Set.Icc (-1 : ℝ) 0).indicator (fun _ => 10 * hTauField P τ (ptAx ax s y)) s
            ≤ ∫ s : ℝ, (Set.Icc (-1 : ℝ) 0).indicator (fun _ => 10 * ∫ p : ℝ × ℝ, |hTauField_d1 P τ ax (ptAx ax p.1 p.2)|) s :=
              integral_mono hL_s hdom_s hslice_s
          _ = 10 * ∫ p : ℝ × ℝ, |hTauField_d1 P τ ax (ptAx ax p.1 p.2)| := by
              rw [integral_indicator measurableSet_Icc, setIntegral_const, Measure.real, Real.volume_Icc,
                show (0 : ℝ) - -1 = 1 by ring, ENNReal.toReal_ofReal zero_le_one, smul_eq_mul, one_mul]
          _ = 10 * ∫ p : Fin 2 → ℝ, |hTauField_d1 P τ ax p| := by
              have heq : (fun p : ℝ × ℝ => |hTauField_d1 P τ ax (ptAx ax p.1 p.2)|) = fun p => |hTauField_d1 P τ ax (ptAxEquiv ax p)| :=
                funext fun p => by rw [ptAxEquiv_apply]
              rw [heq, hpt_e.integral_comp' (g := fun p => |hTauField_d1 P τ ax p|)]
          _ ≤ 10 * (40 * C_con * τ * D) := mul_le_mul_of_nonneg_left (hvh.2.2.2.2.2.2.1 ax).2 (by norm_num)
          _ ≤ 20 * C_con * D := by nlinarith [mul_nonneg hC2_nn hD_nn]
      refine ⟨hi1.add hi2, ?_⟩
      rw [integral_add hi1 hi2, integral_indicator hS1, setIntegral_const, Measure.real, hvolS,
        ENNReal.toReal_ofReal (by positivity), smul_eq_mul]
      linarith
    have hV_int : Integrable (P.void.indicator (fun _ => (8 : ℝ))) volume ∧
        ∫ p : Fin 2 → ℝ, P.void.indicator (fun _ => (8 : ℝ)) p = 8 * D := by
      have hV_vol := P.volume_void_eq_wastedArea hL.le
      have hfin : volume P.void ≠ ⊤ := by rw [hV_vol.2]; exact ENNReal.ofReal_ne_top
      refine ⟨(integrableOn_const hfin).integrable_indicator P.void_measurableSet, ?_⟩
      rw [integral_indicator P.void_measurableSet, setIntegral_const, Measure.real, hV_vol.2,
        ENNReal.toReal_ofReal hD_nn, smul_eq_mul]; ring
    have hq_int : ∀ q ∈ P.squares, Integrable (qMaj q) volume ∧
        ∫ p : Fin 2 → ℝ, qMaj q p ≤
          16 * (∫ z in q.openRegion, (|hTauField_d1 P τ 0 z| + |hTauField_d1 P τ 1 z|)) +
          (160 + 32 * τ) * (∫ z in q.openRegion, (|vTauField_d1 P τ 0 z| + |vTauField_d1 P τ 1 z|)) +
          (1920 + 960 * τ) * (∫ z in q.openRegion, (|smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 z| + |smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 z|)) +
          400 * ε := by
      intro q hq
      have hQ_m := q.openRegion_measurableSet
      have hcan0 := q.canonLocal_continuous 0
      have hcan1 := q.canonLocal_continuous 1
      have hcanT := q.canonLocal_continuous (transAx ax)
      have hS_T_m : MeasurableSet {z : Fin 2 → ℝ | 1 / 2 - ε < |q.canonLocal z (transAx ax)|} :=
        (isOpen_lt continuous_const hcanT.abs).measurableSet
      have hS_0_m : MeasurableSet {z : Fin 2 → ℝ | 1 / 2 - ε < |q.canonLocal z 0|} :=
        (isOpen_lt continuous_const hcan0.abs).measurableSet
      have hS_1_m : MeasurableSet {z : Fin 2 → ℝ | 1 / 2 - ε < |q.canonLocal z 1|} :=
        (isOpen_lt continuous_const hcan1.abs).measurableSet
      have hS_A_m : MeasurableSet {z : Fin 2 → ℝ | 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1|} :=
        hS_0_m.union hS_1_m
      have hcollA_int : IntegrableOn (fun z => if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0) q.openRegion volume ∧
          ∫ z in q.openRegion, (if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0) ≤ 4 * ε := by
        have hrew : (fun z => if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0) =
            {z : Fin 2 → ℝ | 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1|}.indicator (fun _ => (1 : ℝ)) := by
          funext z; simp only [Set.indicator, Set.mem_ofPred_eq]
        have hiA : IntegrableOn (fun z => if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0) q.openRegion volume := by
          rw [hrew]; exact (integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top)).indicator hS_A_m
        refine ⟨hiA, ?_⟩
        rw [hrew, setIntegral_indicator hS_A_m, setIntegral_const, Measure.real, smul_eq_mul, mul_one]
        let e := rigidEquiv q.center (signedTilt q.angle)
        have he_mp := rigidEquiv_measurePreserving q.center (signedTilt q.angle)
        have hcan_eq : ∀ z, e.symm z = q.canonLocal z := q.rigidEquiv_signedTilt_symm_eq_canonLocal
        have hsub_u : e ⁻¹' (q.openRegion ∩ {z | 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1|}) ⊆
            (fin2EquivProd ⁻¹' ((Set.Icc (-(1 / 2 : ℝ)) (-(1 / 2) + ε) ∪ Set.Icc (1 / 2 - ε) (1 / 2)) ×ˢ Set.Icc (-(1 / 2 : ℝ)) (1 / 2))) ∪
            (fin2EquivProd ⁻¹' (Set.Icc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ (Set.Icc (-(1 / 2 : ℝ)) (-(1 / 2) + ε) ∪ Set.Icc (1 / 2 - ε) (1 / 2)))) := by
          intro u hu
          have hcan_u : q.canonLocal (e u) = u := by rw [← hcan_eq, e.symm_apply_apply]
          have hu_in := (q.mem_regions_iff_canonLocal (e u)).1.mp hu.1
          rw [hcan_u] at hu_in
          have h0 := abs_lt.mp hu_in.1; have h1 := abs_lt.mp hu_in.2
          have hu_c : 1 / 2 - ε < |q.canonLocal (e u) 0| ∨ 1 / 2 - ε < |q.canonLocal (e u) 1| := hu.2
          rw [hcan_u] at hu_c
          rcases hu_c with hlt | hlt
          · left; rw [Set.mem_preimage]; show (u 0, u 1) ∈ _; refine ⟨?_, ⟨h1.1.le, h1.2.le⟩⟩
            rcases lt_or_ge (u 0) 0 with hn | hp
            · left; rw [abs_of_neg hn] at hlt; exact ⟨h0.1.le, by linarith⟩
            · right; rw [abs_of_nonneg hp] at hlt; exact ⟨by linarith, h0.2.le⟩
          · right; rw [Set.mem_preimage]; show (u 0, u 1) ∈ _; refine ⟨⟨h0.1.le, h0.2.le⟩, ?_⟩
            rcases lt_or_ge (u 1) 0 with hn | hp
            · left; rw [abs_of_neg hn] at hlt; exact ⟨h1.1.le, by linarith⟩
            · right; rw [abs_of_nonneg hp] at hlt; exact ⟨by linarith, h1.2.le⟩
        have hvol_band : volume (Set.Icc (-(1 / 2 : ℝ)) (-(1 / 2) + ε) ∪ Set.Icc (1 / 2 - ε) (1 / 2)) ≤ ENNReal.ofReal (2 * ε) := by
          refine (measure_union_le _ _).trans ?_
          rw [Real.volume_Icc, Real.volume_Icc,
            show -(1 / 2 : ℝ) + ε - -(1 / 2) = ε by ring, show (1 / 2 : ℝ) - (1 / 2 - ε) = ε by ring,
            ← ENNReal.ofReal_add hε0.le hε0.le]
          exact ENNReal.ofReal_le_ofReal (by linarith)
        have hvol_I : volume (Set.Icc (-(1 / 2 : ℝ)) (1 / 2)) = ENNReal.ofReal 1 := by
          rw [Real.volume_Icc]; congr 1; ring
        have hvol_le : volume (q.openRegion ∩ {z | 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1|}) ≤ ENNReal.ofReal (4 * ε) := by
          rw [← he_mp.measure_preimage (hQ_m.inter hS_A_m).nullMeasurableSet]
          refine (measure_mono hsub_u).trans ((measure_union_le _ _).trans ?_)
          have hm1 := fin2EquivProd_measurePreserving.measure_preimage
            (s := (Set.Icc (-(1 / 2 : ℝ)) (-(1 / 2) + ε) ∪ Set.Icc (1 / 2 - ε) (1 / 2)) ×ˢ Set.Icc (-(1 / 2 : ℝ)) (1 / 2))
            ((measurableSet_Icc.union measurableSet_Icc).prod measurableSet_Icc).nullMeasurableSet
          have hm2 := fin2EquivProd_measurePreserving.measure_preimage
            (s := Set.Icc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ (Set.Icc (-(1 / 2 : ℝ)) (-(1 / 2) + ε) ∪ Set.Icc (1 / 2 - ε) (1 / 2)))
            (measurableSet_Icc.prod (measurableSet_Icc.union measurableSet_Icc)).nullMeasurableSet
          rw [hm1, hm2, Measure.volume_eq_prod, Measure.prod_prod, Measure.prod_prod, hvol_I]
          calc _ ≤ ENNReal.ofReal (2 * ε) * ENNReal.ofReal 1 + ENNReal.ofReal 1 * ENNReal.ofReal (2 * ε) :=
                add_le_add (mul_le_mul_of_nonneg_right hvol_band bot_le) (mul_le_mul_of_nonneg_left hvol_band bot_le)
            _ = ENNReal.ofReal (4 * ε) := by
                rw [← ENNReal.ofReal_mul (by positivity), ← ENNReal.ofReal_mul zero_le_one,
                  ← ENNReal.ofReal_add (by positivity) (by positivity)]
                congr 1; ring
        exact (ENNReal.toReal_mono ENNReal.ofReal_ne_top hvol_le).trans_eq (ENNReal.toReal_ofReal (by positivity))
      have hnn_h : 0 ≤ ∫ z in q.openRegion, (|hTauField_d1 P τ 0 z| + |hTauField_d1 P τ 1 z|) :=
        setIntegral_nonneg hQ_m fun _ _ => add_nonneg (abs_nonneg _) (abs_nonneg _)
      have hnn_v : 0 ≤ ∫ z in q.openRegion, (|vTauField_d1 P τ 0 z| + |vTauField_d1 P τ 1 z|) :=
        setIntegral_nonneg hQ_m fun _ _ => add_nonneg (abs_nonneg _) (abs_nonneg _)
      have hnn_s : 0 ≤ ∫ z in q.openRegion, (|smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 z| + |smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 z|) :=
        setIntegral_nonneg hQ_m fun _ _ => add_nonneg (abs_nonneg _) (abs_nonneg _)
      dsimp only [qMaj]
      by_cases hst : sinTilt q.angle ≤ τ
      · have hf_eq : (fun p => q.openRegion.indicator (fun z =>
            if sinTilt q.angle ≤ τ then
              4 * |hTauField P τ z - 2 * (1 / cosTilt q.angle - 1)| +
              8 * τ * |vTauField P τ z - signedSin q.angle / cosTilt q.angle| +
              (10 / ε) * (if 1 / 2 - ε < |q.canonLocal z (transAx ax)| then (1 : ℝ) else 0) * |vTauField P τ z - signedSin q.angle / cosTilt q.angle| +
              100 * (if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0)
            else if sinTilt q.angle < 2 * τ then
              240 * τ * |sTildeAlpha P (2 * τ) z - sinTilt q.angle| +
              (120 / ε) * (if 1 / 2 - ε < |q.canonLocal z (transAx ax)| then (1 : ℝ) else 0) * |sTildeAlpha P (2 * τ) z - sinTilt q.angle| +
              100 * (if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0)
            else 0) p) =
            q.openRegion.indicator (fun z =>
              4 * |hTauField P τ z - 2 * (1 / cosTilt q.angle - 1)| +
              8 * τ * |vTauField P τ z - signedSin q.angle / cosTilt q.angle| +
              (10 / ε) * {w | 1 / 2 - ε < |q.canonLocal w (transAx ax)|}.indicator (fun w => |vTauField P τ w - signedSin q.angle / cosTilt q.angle|) z +
              100 * (if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0)) := by
          funext p; by_cases hp : p ∈ q.openRegion
          · rw [Set.indicator_of_mem hp, Set.indicator_of_mem hp]; simp only [hst, ↓reduceIte, Set.indicator, Set.mem_ofPred_eq]
            split_ifs <;> ring
          · rw [Set.indicator_of_notMem hp, Set.indicator_of_notMem hp]
        rw [hf_eq]
        have hi_h : IntegrableOn (fun z => 4 * |hTauField P τ z - 2 * (1 / cosTilt q.angle - 1)|) q.openRegion volume :=
          ((continuous_const.mul (hvh.2.1.1.sub continuous_const).abs).continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
        have hi_v : IntegrableOn (fun z => 8 * τ * |vTauField P τ z - signedSin q.angle / cosTilt q.angle|) q.openRegion volume :=
          ((continuous_const.mul (hvh.1.1.1.sub continuous_const).abs).continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
        have hi_vT : IntegrableOn (fun z => (10 / ε) * {w | 1 / 2 - ε < |q.canonLocal w (transAx ax)|}.indicator (fun w => |vTauField P τ w - signedSin q.angle / cosTilt q.angle|) z) q.openRegion volume :=
          ((((hvh.1.1.1.sub continuous_const).abs.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion).indicator hS_T_m).const_mul _
        have hi_A : IntegrableOn (fun z => 100 * (if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0)) q.openRegion volume :=
          hcollA_int.1.const_mul 100
        have hi_hv : IntegrableOn (fun z => 4 * |hTauField P τ z - 2 * (1 / cosTilt q.angle - 1)| +
            8 * τ * |vTauField P τ z - signedSin q.angle / cosTilt q.angle|) q.openRegion volume := hi_h.add hi_v
        have hi_hvT : IntegrableOn (fun z => 4 * |hTauField P τ z - 2 * (1 / cosTilt q.angle - 1)| +
            8 * τ * |vTauField P τ z - signedSin q.angle / cosTilt q.angle| +
            (10 / ε) * {w | 1 / 2 - ε < |q.canonLocal w (transAx ax)|}.indicator (fun w => |vTauField P τ w - signedSin q.angle / cosTilt q.angle|) z) q.openRegion volume := hi_hv.add hi_vT
        refine ⟨(hi_hvT.add hi_A).integrable_indicator hQ_m, ?_⟩
        rw [integral_indicator hQ_m,
          integral_add hi_hvT hi_A, integral_add hi_hv hi_vT, integral_add hi_h hi_v,
          integral_const_mul, integral_const_mul, integral_const_mul, integral_const_mul, setIntegral_indicator hS_T_m]
        have hb_h := radial_contraction_openRegion_le q (f := fun z => hTauField P τ z - 2 * (1 / cosTilt q.angle - 1))
          (hvh.2.1.1.sub continuous_const) (hvh.2.1.2 0) (hvh.2.1.2 1)
          (fun z => (hvh.2.2.2.2.2.1 0 z).sub_const (2 * (1 / cosTilt q.angle - 1)))
          (fun z => (hvh.2.2.2.2.2.1 1 z).sub_const (2 * (1 / cosTilt q.angle - 1)))
          (fun z hz => by rw [hvh.2.2.2.2.2.2.2.2 q hq hst z hz, sub_self])
        have hb_v := radial_contraction_openRegion_le q (f := fun z => vTauField P τ z - signedSin q.angle / cosTilt q.angle)
          (hvh.1.1.1.sub continuous_const) (hvh.1.1.2.1 0) (hvh.1.1.2.1 1)
          (fun z => (hvh.1.2.2.2.2.2.2.1 0 z).sub_const (signedSin q.angle / cosTilt q.angle))
          (fun z => (hvh.1.2.2.2.2.2.2.1 1 z).sub_const (signedSin q.angle / cosTilt q.angle))
          (fun z hz => by rw [hvh.1.2.2.2.2.2.2.2.2.2 q hq hst z hz, sub_self])
        have hb_vT := radial_collar_trace_openRegion_le q (transAx ax) hε0 hε10
          (f := fun z => vTauField P τ z - signedSin q.angle / cosTilt q.angle)
          (hvh.1.1.1.sub continuous_const) (hvh.1.1.2.1 0) (hvh.1.1.2.1 1)
          (fun z => (hvh.1.2.2.2.2.2.2.1 0 z).sub_const (signedSin q.angle / cosTilt q.angle))
          (fun z => (hvh.1.2.2.2.2.2.2.1 1 z).sub_const (signedSin q.angle / cosTilt q.angle))
          (fun z hz => by rw [hvh.1.2.2.2.2.2.2.2.2.2 q hq hst z hz, sub_self])
        have hb_vT' : (1 / ε) * ∫ z in q.openRegion ∩ {w | 1 / 2 - ε < |q.canonLocal w (transAx ax)|}, |vTauField P τ z - signedSin q.angle / cosTilt q.angle| ≤
            16 * ∫ z in q.openRegion, (|vTauField_d1 P τ 0 z| + |vTauField_d1 P τ 1 z|) := hb_vT
        have h10 : (10 / ε) * ∫ z in q.openRegion ∩ {w | 1 / 2 - ε < |q.canonLocal w (transAx ax)|}, |vTauField P τ z - signedSin q.angle / cosTilt q.angle| ≤
            160 * ∫ z in q.openRegion, (|vTauField_d1 P τ 0 z| + |vTauField_d1 P τ 1 z|) := by
          have heq : (10 / ε) = 10 * (1 / ε) := by ring
          rw [heq, mul_assoc]; linarith only [hb_vT']
        nlinarith only [hb_h, hb_v, h10, hcollA_int.2, hnn_h, hnn_v, hnn_s, hτ0]
      · by_cases hlt : sinTilt q.angle < 2 * τ
        · have hf_eq : (fun p => q.openRegion.indicator (fun z =>
              if sinTilt q.angle ≤ τ then
                4 * |hTauField P τ z - 2 * (1 / cosTilt q.angle - 1)| +
                8 * τ * |vTauField P τ z - signedSin q.angle / cosTilt q.angle| +
                (10 / ε) * (if 1 / 2 - ε < |q.canonLocal z (transAx ax)| then (1 : ℝ) else 0) * |vTauField P τ z - signedSin q.angle / cosTilt q.angle| +
                100 * (if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0)
              else if sinTilt q.angle < 2 * τ then
                240 * τ * |sTildeAlpha P (2 * τ) z - sinTilt q.angle| +
                (120 / ε) * (if 1 / 2 - ε < |q.canonLocal z (transAx ax)| then (1 : ℝ) else 0) * |sTildeAlpha P (2 * τ) z - sinTilt q.angle| +
                100 * (if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0)
              else 0) p) =
              q.openRegion.indicator (fun z =>
                240 * τ * |sTildeAlpha P (2 * τ) z - sinTilt q.angle| +
                (120 / ε) * {w | 1 / 2 - ε < |q.canonLocal w (transAx ax)|}.indicator (fun w => |sTildeAlpha P (2 * τ) w - sinTilt q.angle|) z +
                100 * (if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0)) := by
            funext p; by_cases hp : p ∈ q.openRegion
            · rw [Set.indicator_of_mem hp, Set.indicator_of_mem hp]; simp only [hst, hlt, ↓reduceIte, Set.indicator, Set.mem_ofPred_eq]
              split_ifs <;> ring
            · rw [Set.indicator_of_notMem hp, Set.indicator_of_notMem hp]
          rw [hf_eq]
          have hi_s : IntegrableOn (fun z => 240 * τ * |sTildeAlpha P (2 * τ) z - sinTilt q.angle|) q.openRegion volume :=
            ((continuous_const.mul (hsT_gen.1.1.sub continuous_const).abs).continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
          have hi_sT : IntegrableOn (fun z => (120 / ε) * {w | 1 / 2 - ε < |q.canonLocal w (transAx ax)|}.indicator (fun w => |sTildeAlpha P (2 * τ) w - sinTilt q.angle|) z) q.openRegion volume :=
            ((((hsT_gen.1.1.sub continuous_const).abs.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion).indicator hS_T_m).const_mul _
          have hi_A : IntegrableOn (fun z => 100 * (if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0)) q.openRegion volume :=
            hcollA_int.1.const_mul 100
          have hi_ssT : IntegrableOn (fun z => 240 * τ * |sTildeAlpha P (2 * τ) z - sinTilt q.angle| +
              (120 / ε) * {w | 1 / 2 - ε < |q.canonLocal w (transAx ax)|}.indicator (fun w => |sTildeAlpha P (2 * τ) w - sinTilt q.angle|) z) q.openRegion volume := hi_s.add hi_sT
          refine ⟨(hi_ssT.add hi_A).integrable_indicator hQ_m, ?_⟩
          rw [integral_indicator hQ_m, integral_add hi_ssT hi_A, integral_add hi_s hi_sT,
            integral_const_mul, integral_const_mul, integral_const_mul, setIntegral_indicator hS_T_m]
          have hzero_s : ∀ z ∈ q.innerBox, sTildeAlpha P (2 * τ) z - sinTilt q.angle = 0 := fun z hz => by
            change smoothTileField P (truncSinWeight (2 * τ)) z - sinTilt q.angle = 0
            rw [hsT_gen.2.2.2.2 q hq z hz]; unfold truncSinWeight
            rw [min_eq_left hlt.le, sub_self]
          have hb_s := radial_contraction_openRegion_le q (f := fun z => sTildeAlpha P (2 * τ) z - sinTilt q.angle)
            (hsT_gen.1.1.sub continuous_const) (hsT_gen.1.2.1 0) (hsT_gen.1.2.1 1)
            (fun z => (hsT_gen.2.2.2.1.1 0 z).sub_const (sinTilt q.angle))
            (fun z => (hsT_gen.2.2.2.1.1 1 z).sub_const (sinTilt q.angle)) hzero_s
          have hb_sT := radial_collar_trace_openRegion_le q (transAx ax) hε0 hε10
            (f := fun z => sTildeAlpha P (2 * τ) z - sinTilt q.angle)
            (hsT_gen.1.1.sub continuous_const) (hsT_gen.1.2.1 0) (hsT_gen.1.2.1 1)
            (fun z => (hsT_gen.2.2.2.1.1 0 z).sub_const (sinTilt q.angle))
            (fun z => (hsT_gen.2.2.2.1.1 1 z).sub_const (sinTilt q.angle)) hzero_s
          have hb_sT' : (1 / ε) * ∫ z in q.openRegion ∩ {w | 1 / 2 - ε < |q.canonLocal w (transAx ax)|}, |sTildeAlpha P (2 * τ) z - sinTilt q.angle| ≤
              16 * ∫ z in q.openRegion, (|smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 z| + |smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 z|) := hb_sT
          have h120 : (120 / ε) * ∫ z in q.openRegion ∩ {w | 1 / 2 - ε < |q.canonLocal w (transAx ax)|}, |sTildeAlpha P (2 * τ) z - sinTilt q.angle| ≤
              1920 * ∫ z in q.openRegion, (|smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 z| + |smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 z|) := by
            have heq : (120 / ε) = 120 * (1 / ε) := by ring
            rw [heq, mul_assoc]; linarith only [hb_sT']
          nlinarith only [hb_s, h120, hcollA_int.2, hnn_h, hnn_v, hnn_s, hτ0]
        · have hz : (fun p => q.openRegion.indicator (fun z =>
              if sinTilt q.angle ≤ τ then
                4 * |hTauField P τ z - 2 * (1 / cosTilt q.angle - 1)| +
                8 * τ * |vTauField P τ z - signedSin q.angle / cosTilt q.angle| +
                (10 / ε) * (if 1 / 2 - ε < |q.canonLocal z (transAx ax)| then (1 : ℝ) else 0) * |vTauField P τ z - signedSin q.angle / cosTilt q.angle| +
                100 * (if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0)
              else if sinTilt q.angle < 2 * τ then
                240 * τ * |sTildeAlpha P (2 * τ) z - sinTilt q.angle| +
                (120 / ε) * (if 1 / 2 - ε < |q.canonLocal z (transAx ax)| then (1 : ℝ) else 0) * |sTildeAlpha P (2 * τ) z - sinTilt q.angle| +
                100 * (if 1 / 2 - ε < |q.canonLocal z 0| ∨ 1 / 2 - ε < |q.canonLocal z 1| then (1 : ℝ) else 0)
              else 0) p) = fun _ => 0 := by
            funext p; by_cases hp : p ∈ q.openRegion <;> simp [hp, hst, hlt]
          rw [hz]; refine ⟨integrable_zero _ _ _, ?_⟩
          rw [integral_zero]; nlinarith only [hnn_h, hnn_v, hnn_s, hτ0, hε0]
    have hsum_q_int : Integrable (fun p => ∑ q ∈ P.squares, qMaj q p) volume :=
      integrable_finset_sum_real P.squares fun q hq => (hq_int q hq).1
    have hsum_disj : ∀ (g : (Fin 2 → ℝ) → ℝ), Integrable g volume → (∀ p, 0 ≤ g p) →
        ∑ q ∈ P.squares, ∫ z in q.openRegion, g z ≤ ∫ z, g z := fun g hg hgnn => by
      rw [← integral_biUnion_finset P.squares (fun q _ => q.openRegion_measurableSet) P.pairwiseDisjoint (fun _ _ => hg.integrableOn)]
      exact setIntegral_le_integral hg (Eventually.of_forall hgnn)
    have hsum_h : ∑ q ∈ P.squares, ∫ z in q.openRegion, (|hTauField_d1 P τ 0 z| + |hTauField_d1 P τ 1 z|) ≤ 80 * C_con * τ * D := by
      have hi := (hvh.2.2.2.2.2.2.1 0).1.abs.add (hvh.2.2.2.2.2.2.1 1).1.abs
      refine (hsum_disj _ hi fun _ => add_nonneg (abs_nonneg _) (abs_nonneg _)).trans ?_
      dsimp only [Pi.add_apply]; rw [integral_add (hvh.2.2.2.2.2.2.1 0).1.abs (hvh.2.2.2.2.2.2.1 1).1.abs]
      linarith [(hvh.2.2.2.2.2.2.1 0).2, (hvh.2.2.2.2.2.2.1 1).2]
    have hsum_v : ∑ q ∈ P.squares, ∫ z in q.openRegion, (|vTauField_d1 P τ 0 z| + |vTauField_d1 P τ 1 z|) ≤ 24 * C_con * D := by
      have hi := (hvh.1.2.2.2.2.2.2.2.2.1 0).1.abs.add (hvh.1.2.2.2.2.2.2.2.2.1 1).1.abs
      refine (hsum_disj _ hi fun _ => add_nonneg (abs_nonneg _) (abs_nonneg _)).trans ?_
      dsimp only [Pi.add_apply]; rw [integral_add (hvh.1.2.2.2.2.2.2.2.2.1 0).1.abs (hvh.1.2.2.2.2.2.2.2.2.1 1).1.abs]
      linarith [(hvh.1.2.2.2.2.2.2.2.2.1 0).2, (hvh.1.2.2.2.2.2.2.2.2.1 1).2]
    have hsum_s : ∑ q ∈ P.squares, ∫ z in q.openRegion, (|smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 z| + |smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 z|) ≤ 2 * C_con * D := by
      have hi := hsT_c0.2.1.abs.add hsT_c1.2.1.abs
      refine (hsum_disj _ hi fun _ => add_nonneg (abs_nonneg _) (abs_nonneg _)).trans ?_
      dsimp only [Pi.add_apply]; rw [integral_add hsT_c0.2.1.abs hsT_c1.2.1.abs]
      linarith [hsT_c0.2.2, hsT_c1.2.2]
    have hsum_q_le : ∫ p : Fin 2 → ℝ, ∑ q ∈ P.squares, qMaj q p ≤ 7804 * C_con * D + 400 * (P.squares.card : ℝ) * ε := by
      rw [integral_finset_sum_real P.squares fun q hq => (hq_int q hq).1]
      have h1 := Finset.sum_le_sum fun q hq => (hq_int q hq).2
      simp only [Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_const, nsmul_eq_mul] at h1
      nlinarith only [h1, hsum_h, hsum_v, hsum_s, hτ0, hτ1, mul_nonneg hC2_nn hD_nn]
    refine ⟨(hhNeg_int.1.add hV_int.1).add hsum_q_int, ?_⟩
    dsimp only [H_maj]
    have h12_H : Integrable (fun p => hNegDom p + P.void.indicator (fun _ => (8 : ℝ)) p) volume := hhNeg_int.1.add hV_int.1
    rw [integral_add h12_H hsum_q_int, integral_add hhNeg_int.1 hV_int.1, hV_int.2]
    unfold C_fl_acc
    linarith [hhNeg_int.2, hsum_q_le, mul_nonneg hC2_nn hD_nn]
  have hStepB : ∫ y in Gx_open, ‖uAxEps P ax ε (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖ ≤
      C_fl_acc * D + 4 * (40 * L + 400 * (P.squares.card : ℝ)) * ε := by
    have hf_cont : Continuous (fun y : ℝ => ‖uAxEps P ax ε (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖) :=
      ((huEps_c.comp (hpt_cont.comp (continuous_const.prodMk continuous_id))).sub
        (hwP_c.comp (hpt_cont.comp (continuous_const.prodMk continuous_id)))).norm
    have hf_i : IntegrableOn (fun y : ℝ => ‖uAxEps P ax ε (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖) Gx_open volume :=
      hf_cont.integrableOn_Icc.mono_set (Set.sdiff_subset.trans Set.Ioo_subset_Icc_self)
    have hL_le : ∫⁻ y in Gx_open, ENNReal.ofReal ‖uAxEps P ax ε (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖ ≤
        ENNReal.ofReal (4 * ∫ p : Fin 2 → ℝ, H_maj p) := by
      have hcov_x := (hcov (-2) x).2.2.1 G0 hG0_meas (fun y => ENNReal.ofReal ‖uAxEps P ax ε (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖)
      rw [hG0_img] at hcov_x
      rw [hcov_x]
      have h1 : ∫⁻ y₀ in G0, ENNReal.ofReal (jacAx P τ ax x y₀) *
            ENNReal.ofReal ‖uAxEps P ax ε (ptAx ax x (flowAx P τ ax x y₀)) - wPhaseAx P τ ax (ptAx ax x (flowAx P τ ax x y₀))‖ ≤
          2 * ∫⁻ y₀ in G0, ∫⁻ s in Set.Icc (-2 : ℝ) x, ENNReal.ofReal (H_maj (ptAx ax s (flowAx P τ ax s y₀))) := by
        rw [← lintegral_const_mul' (2 : ℝ≥0∞) _ (by simp)]
        refine setLIntegral_mono' hG0_meas fun y₀ hy₀ => ?_
        have hJx : jacAx P τ ax x y₀ ≤ 2 := ((hG0_props y₀ hy₀).2 x ⟨by linarith [hx.1], le_rfl⟩).2.2.2.1
        have hftc0 := hF_ftc y₀ hy₀
        calc _ ≤ 2 * ENNReal.ofReal (∫ s in Set.Icc (-2 : ℝ) x, H_maj (ptAx ax s (flowAx P τ ax s y₀))) :=
              mul_le_mul' ((ENNReal.ofReal_le_ofReal hJx).trans_eq (by norm_num)) (ENNReal.ofReal_le_ofReal hftc0)
          _ ≤ 2 * ∫⁻ s in Set.Icc (-2 : ℝ) x, ENNReal.ofReal (H_maj (ptAx ax s (flowAx P τ ax s y₀))) :=
              mul_le_mul_of_nonneg_left (ofReal_integral_le_lintegral_ofReal' fun _ => hHmaj_nn _) bot_le
      have hfl_sw := hflow_c.comp (continuous_snd.prodMk continuous_fst)
      have hH_m : Measurable (fun p : ℝ × ℝ => ENNReal.ofReal (H_maj (ptAx ax p.2 (flowAx P τ ax p.2 p.1)))) :=
        ENNReal.measurable_ofReal.comp (hHmaj_meas.comp (hpt_cont.comp (continuous_snd.prodMk hfl_sw)).measurable)
      have h2 : ∫⁻ y₀ in G0, ∫⁻ s in Set.Icc (-2 : ℝ) x, ENNReal.ofReal (H_maj (ptAx ax s (flowAx P τ ax s y₀))) ≤
          2 * ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (H_maj p) := by
        rw [lintegral_lintegral_swap hH_m.aemeasurable]
        have hslice_s : ∀ s ∈ Set.Icc (-2 : ℝ) x,
            ∫⁻ y₀ in G0, ENNReal.ofReal (H_maj (ptAx ax s (flowAx P τ ax s y₀))) ≤
              2 * ∫⁻ z : ℝ, ENNReal.ofReal (H_maj (ptAx ax s z)) := fun s hs => by
          have hcov_s := (hcov (-2) s).2.2.1 G0 hG0_meas (fun z => ENNReal.ofReal (H_maj (ptAx ax s z)))
          have hhalf : ∫⁻ y₀ in G0, ENNReal.ofReal (H_maj (ptAx ax s (flowAx P τ ax s y₀))) ≤
              2 * ∫⁻ y₀ in G0, ENNReal.ofReal (jacAx P τ ax s y₀) * ENNReal.ofReal (H_maj (ptAx ax s (flowAx P τ ax s y₀))) := by
            rw [← lintegral_const_mul' (2 : ℝ≥0∞) _ (by simp)]
            refine setLIntegral_mono' hG0_meas fun y₀ hy₀ => ?_
            have hJs : (1 / 2 : ℝ) ≤ jacAx P τ ax s y₀ := ((hG0_props y₀ hy₀).2 s hs).2.2.1
            calc ENNReal.ofReal (H_maj (ptAx ax s (flowAx P τ ax s y₀)))
                = 2 * (ENNReal.ofReal (1 / 2 : ℝ) * ENNReal.ofReal (H_maj (ptAx ax s (flowAx P τ ax s y₀)))) := by
                    rw [← mul_assoc, show (2 : ℝ≥0∞) * ENNReal.ofReal (1 / 2 : ℝ) = 1 by
                      rw [show (2 : ℝ≥0∞) = ENNReal.ofReal 2 by norm_num, ← ENNReal.ofReal_mul (by norm_num)]; norm_num, one_mul]
              _ ≤ 2 * (ENNReal.ofReal (jacAx P τ ax s y₀) * ENNReal.ofReal (H_maj (ptAx ax s (flowAx P τ ax s y₀)))) :=
                    mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_right (ENNReal.ofReal_le_ofReal hJs) bot_le) bot_le
          exact hhalf.trans (mul_le_mul_of_nonneg_left (hcov_s ▸ setLIntegral_le_lintegral _ _) bot_le)
        calc ∫⁻ s in Set.Icc (-2 : ℝ) x, ∫⁻ y₀ in G0, ENNReal.ofReal (H_maj (ptAx ax s (flowAx P τ ax s y₀)))
            ≤ ∫⁻ s in Set.Icc (-2 : ℝ) x, 2 * ∫⁻ z : ℝ, ENNReal.ofReal (H_maj (ptAx ax s z)) :=
              setLIntegral_mono' measurableSet_Icc hslice_s
          _ ≤ ∫⁻ s : ℝ, 2 * ∫⁻ z : ℝ, ENNReal.ofReal (H_maj (ptAx ax s z)) := setLIntegral_le_lintegral _ _
          _ = 2 * ∫⁻ s : ℝ, ∫⁻ z : ℝ, ENNReal.ofReal (H_maj (ptAx ax s z)) := lintegral_const_mul' _ _ (by simp)
          _ = 2 * ∫⁻ p : ℝ × ℝ, ENNReal.ofReal (H_maj (ptAx ax p.1 p.2)) := by
              rw [Measure.volume_eq_prod,
                lintegral_prod (f := fun p : ℝ × ℝ => ENNReal.ofReal (H_maj (ptAx ax p.1 p.2)))
                  (ENNReal.measurable_ofReal.comp (hHmaj_meas.comp hpt_cont.measurable)).aemeasurable]
          _ = 2 * ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (H_maj p) := by
              have hmH : Measurable (fun p : Fin 2 → ℝ => ENNReal.ofReal (H_maj p)) :=
                ENNReal.measurable_ofReal.comp hHmaj_meas
              rw [hpt_mp.lintegral_comp hmH]
      calc _ ≤ 2 * (2 * ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (H_maj p)) := h1.trans (mul_le_mul_of_nonneg_left h2 bot_le)
        _ = 4 * ENNReal.ofReal (∫ p : Fin 2 → ℝ, H_maj p) := by
            rw [← mul_assoc, show (2 : ℝ≥0∞) * 2 = 4 by norm_num,
              ofReal_integral_eq_lintegral_ofReal hHmaj_L1.1 (Eventually.of_forall hHmaj_nn)]
        _ = ENNReal.ofReal (4 * ∫ p : Fin 2 → ℝ, H_maj p) := by
            rw [show (4 : ℝ≥0∞) = ENNReal.ofReal 4 by norm_num, ← ENNReal.ofReal_mul (by norm_num)]
    have hL_eq := ofReal_integral_eq_lintegral_ofReal hf_i (Eventually.of_forall fun _ => norm_nonneg _)
    have h4 : ∫ y in Gx_open, ‖uAxEps P ax ε (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖ ≤ 4 * ∫ p : Fin 2 → ℝ, H_maj p := by
      have hnn : 0 ≤ ∫ p : Fin 2 → ℝ, H_maj p := integral_nonneg hHmaj_nn
      have hle := ENNReal.toReal_mono ENNReal.ofReal_ne_top (hL_eq.symm ▸ hL_le)
      rwa [ENNReal.toReal_ofReal (setIntegral_nonneg hGx_open_meas fun _ _ => norm_nonneg _),
        ENNReal.toReal_ofReal (by positivity)] at hle
    linarith [hHmaj_L1.2]
  have huE_i : IntegrableOn (fun y : ℝ => ‖uAxEps P ax ε (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖) Gx_open volume :=
    (((huEps_c.comp (hpt_cont.comp (continuous_const.prodMk continuous_id))).sub
      (hwP_c.comp (hpt_cont.comp (continuous_const.prodMk continuous_id)))).norm).integrableOn_Icc.mono_set
      (Set.sdiff_subset.trans Set.Ioo_subset_Icc_self)
  have huD_i : IntegrableOn (fun y : ℝ => ‖uAx P ax (ptAx ax x y) - uAxEps P ax ε (ptAx ax x y)‖) Gx_open volume := by
    have huE_n : IntegrableOn (fun y : ℝ => ‖uAxEps P ax ε (ptAx ax x y)‖) Gx_open volume :=
      (huEps_c.norm.comp (hpt_cont.comp (continuous_const.prodMk continuous_id))).integrableOn_Icc.mono_set
        (Set.sdiff_subset.trans Set.Ioo_subset_Icc_self)
    have hdom := (integrableOn_const (C := (1 : ℝ)) (lt_of_le_of_lt (measure_mono (Set.sdiff_subset.trans Set.Ioo_subset_Icc_self))
      (by rw [Real.volume_Icc]; exact ENNReal.ofReal_lt_top)).ne).add huE_n
    refine hdom.mono'
      (((hu_meas.comp (hpt_cont.comp (continuous_const.prodMk continuous_id)).measurable).sub
        (huEps_c.comp (hpt_cont.comp (continuous_const.prodMk continuous_id))).measurable).norm.aestronglyMeasurable)
      (Eventually.of_forall fun y => by
        rw [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)]
        exact (norm_sub_le _ _).trans_eq (by rw [hu_norm]; rfl))
  have htri : ∫ y in Gx, ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖ ≤
      (∫ y in Gx_open, ‖uAx P ax (ptAx ax x y) - uAxEps P ax ε (ptAx ax x y)‖) +
      (∫ y in Gx_open, ‖uAxEps P ax ε (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖) := by
    rw [← setIntegral_congr_set hGx_ae, ← integral_add huD_i huE_i]
    refine setIntegral_mono_on (hint_Gx.mono_set (Set.sdiff_subset_sdiff_left Set.Ioo_subset_Icc_self))
      (huD_i.add huE_i) hGx_open_meas fun y _ => norm_sub_le_norm_sub_add_norm_sub _ _ _
  have hM_bound : 30 * (P.squares.card : ℝ) * ε + 4 * (40 * L + 400 * (P.squares.card : ℝ)) * ε ≤ η := by
    have h1 : 30 * (P.squares.card : ℝ) * ε + 4 * (40 * L + 400 * (P.squares.card : ℝ)) * ε ≤ M_eps * ε := by
      dsimp only [M_eps]; nlinarith [Nat.cast_nonneg (α := ℝ) P.squares.card]
    linarith [hεM]
  linarith [htri, hStepA, hStepB, hM_bound]

/-! ## Section 3: Phase-Defect Section Bounds and Weighted Phase Prediction Error -/

/-- Phase-defect slice measure bounds and full-slice axial prediction error:
for every `L > 0`, `τ ∈ (0, 1/32]`, and packing `P : Packing L`:
1. `volume (Z_horiz P x ε) ≤ (C_sec / ε) * (D / τ + ∑_{sinTilt ≤ 2 τ} sinTilt²)` for `x ∈ [0, L]`;
2. `volume (Z_vert P y ε) ≤ (C_sec / ε) * (D / τ + ∑_{sinTilt ≤ 2 τ} sinTilt²)` for `y ∈ [0, L]`;
3. `∫ y in [0, L], ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖ ≤ (2(C_fl + 12 C_con) + C_fl_acc) * (D / τ)`. -/
theorem phase_defect_section_bound {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) :
    let D := wastedArea P
    let S2τ := ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ 2 * τ), (sinTilt q.angle) ^ 2
    (∀ x ∈ Set.Icc (0 : ℝ) L, ∀ ε : ℝ, 0 < ε →
      MeasurableSet (Z_horiz P x ε) ∧
      volume (Z_horiz P x ε) ≤ ENNReal.ofReal ((C_sec / ε) * (D / τ + S2τ))) ∧
    (∀ y ∈ Set.Icc (0 : ℝ) L, ∀ ε : ℝ, 0 < ε →
      MeasurableSet (Z_vert P y ε) ∧
      volume (Z_vert P y ε) ≤ ENNReal.ofReal ((C_sec / ε) * (D / τ + S2τ))) ∧
    (∀ (ax : Fin 2), ∀ x ∈ Set.Icc (0 : ℝ) L,
      IntegrableOn (fun y : ℝ => ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖) (Set.Icc (0 : ℝ) L) volume ∧
      ∫ y in Set.Icc (0 : ℝ) L, ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖ ≤
        (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) := by
  intro D S2τ
  classical
  have hvh := vTau_hTau_props hL hτ0 hτ1 P
  have hode := wHV_tau_ode_hyps hL hτ0 hτ1 P
  have hM := hode.1; have hH := hode.2.1; have hV := hode.2.2
  have hu_props := uHoriz_uVert_props P
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hS2_nn : 0 ≤ S2τ := Finset.sum_nonneg fun _ _ => sq_nonneg _
  have hunif : ∀ (ax : Fin 2), ∀ x ∈ Set.Icc (0 : ℝ) L,
      (∀ ε : ℝ, 0 < ε →
        MeasurableSet {y ∈ Set.Icc (0 : ℝ) L | ε ≤ ‖uAx P ax (ptAx ax x y) - 1‖} ∧
        volume {y ∈ Set.Icc (0 : ℝ) L | ε ≤ ‖uAx P ax (ptAx ax x y) - 1‖} ≤
          ENNReal.ofReal ((C_sec / ε) * (D / τ + S2τ))) ∧
      (IntegrableOn (fun y : ℝ => ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖) (Set.Icc (0 : ℝ) L) volume ∧
        ∫ y in Set.Icc (0 : ℝ) L, ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖ ≤
          (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) := by
    intro ax x hx
    have hbad := badSets_and_liouville hL hτ0 hτ1 P ax
    have hacc := goodTrajectory_accuracy hL hτ0 hτ1 P ax hx
    have hE_m : MeasurableSet (EbadAx P τ ax x) := (hbad.2.2.1 x hx).1
    have hE_vol : volume (EbadAx P τ ax x) ≤ ENNReal.ofReal ((C_fl + 12 * C_con) * D / τ) := (hbad.2.2.1 x hx).2
    have hpt_cont : Continuous (fun p : ℝ × ℝ => ptAx ax p.1 p.2) := by
      fin_cases ax
      · exact continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
      · exact continuous_pi fun i => by fin_cases i; exact continuous_snd; exact continuous_fst
    have hpt_e := ptAxEquiv_measurePreserving ax
    have hpt_mp : MeasurePreserving (fun p : ℝ × ℝ => ptAx ax p.1 p.2) volume volume := by
      have hfn : (fun p : ℝ × ℝ => ptAx ax p.1 p.2) = ptAxEquiv ax := funext fun p => (ptAxEquiv_apply ax p).symm
      rw [hfn]; exact hpt_e
    have hw_hyps : Continuous (Function.uncurry (wAx P τ ax)) ∧ Continuous (Function.uncurry (wyAx P τ ax)) ∧
        (∀ t y, |wAx P τ ax t y| ≤ 3 * τ) ∧
        (∀ t y, HasDerivAt (wAx P τ ax t) (wyAx P τ ax t y) y) ∧
        (∀ t y, |wyAx P τ ax t y| ≤ 60 * K1_mol2D * τ) ∧
        (∀ t y₁ y₂, |wyAx P τ ax t y₁ - wyAx P τ ax t y₂| ≤ (1200 * K2_mol2D * τ) * |y₁ - y₂|) := by
      fin_cases ax
      · have hw0 : wAx P τ ((fun i => i) ⟨0, by decide⟩) = wH_tau P τ := funext fun _ => funext fun _ => rfl
        have hwy0 : wyAx P τ ((fun i => i) ⟨0, by decide⟩) = wHy_tau P τ := funext fun _ => funext fun _ => rfl
        rw [hw0, hwy0]; exact hH
      · have hw1 : wAx P τ ((fun i => i) ⟨1, by decide⟩) = wV_tau P τ := funext fun _ => funext fun _ => rfl
        have hwy1 : wyAx P τ ((fun i => i) ⟨1, by decide⟩) = wVx_tau P τ := funext fun _ => funext fun _ => rfl
        rw [hw1, hwy1]; exact hV
    have hw_lip : ∀ t y₁ y₂, |wAx P τ ax t y₁ - wAx P τ ax t y₂| ≤ (60 * K1_mol2D * τ) * |y₁ - y₂| := fun t y₁ y₂ => by
      have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun y _ => (hw_hyps.2.2.2.1 t y).differentiableAt)
        (fun y _ => by rw [(hw_hyps.2.2.2.1 t y).deriv, Real.norm_eq_abs]; exact hw_hyps.2.2.2.2.1 t y)
        convex_univ (Set.mem_univ y₂) (Set.mem_univ y₁)
      simpa [Real.norm_eq_abs] using h
    have hsg := flow1D_semigroup_and_lip hw_hyps.1 hM.1 hM.2.2.1 hw_hyps.2.2.1 hw_lip
    have hcov := flow1D_changeOfVariables_and_liouville hw_hyps.1 hw_hyps.2.1 hM.1 hM.2.2.1 hM.2.2.2
      hw_hyps.2.2.1 hw_hyps.2.2.2.1 hw_hyps.2.2.2.2.1 hw_hyps.2.2.2.2.2
    have hflow_c : Continuous (fun p : ℝ × ℝ => flowAx P τ ax p.1 p.2) := hsg.2.2.2.2.1 (-2)
    have hflow_y : ∀ s : ℝ, Continuous (fun y₀ => flowAx P τ ax s y₀) := fun s => by
      have h1 := hflow_c.comp ((continuous_const (y := s)).prodMk continuous_id)
      exact h1
    have hphi_c : Continuous (phiAx P τ ax) := by
      have hd := (phiHoriz_phiVert_derivs hL hτ0 hτ1 P).1
      fin_cases ax; exact hd.1; exact hd.2.1
    have hwP_c : Continuous (wPhaseAx P τ ax) := by
      fin_cases ax <;> exact Complex.continuous_exp.comp (((continuous_const.mul (Complex.continuous_ofReal.comp hphi_c)).mul continuous_const).neg)
    have hwP_norm : ∀ p, ‖wPhaseAx P τ ax p‖ = 1 := fun p => by
      fin_cases ax
      · simp only [Fin.zero_eta, Fin.isValue, wPhaseAx, wHoriz, ↓reduceIte]
        rw [show -(2 * (Real.pi : ℂ) * (phiHoriz P τ p : ℂ) * Complex.I) = (((-(2 * Real.pi * phiHoriz P τ p) : ℝ) : ℂ) * Complex.I) by push_cast; ring, Complex.norm_exp_ofReal_mul_I]
      · simp only [Fin.mk_one, Fin.isValue, wPhaseAx, wVert, Fin.reduceEq, ↓reduceIte]
        rw [show -(2 * (Real.pi : ℂ) * (phiVert P τ p : ℂ) * Complex.I) = (((-(2 * Real.pi * phiVert P τ p) : ℝ) : ℂ) * Complex.I) by push_cast; ring, Complex.norm_exp_ofReal_mul_I]
    have hu_norm : ∀ p, ‖uAx P ax p‖ = 1 := fun p => by fin_cases ax; exact (hu_props.1 p).1; exact (hu_props.1 p).2
    have hu_meas : Measurable (uAx P ax) := by
      fin_cases ax
      · change Measurable (uHoriz P); exact uHoriz_measurable P
      · change Measurable (uVert P); exact uVert_measurable P
    let Gx : Set ℝ := Set.Icc (0 : ℝ) L \ EbadAx P τ ax x
    have hGx_m : MeasurableSet Gx := measurableSet_Icc.diff hE_m
    have hw1_Gx : ∫ y in Gx, ‖wPhaseAx P τ ax (ptAx ax x y) - 1‖ ≤ 40 * S2τ := by
      let G0 : Set ℝ := (flowAx P τ ax x) ⁻¹' Gx
      have hG0_m : MeasurableSet G0 := (hflow_y x).measurable hGx_m
      have hG0_img : (flow1D (wAx P τ ax) (-2) x) '' G0 = Gx := by
        ext y; constructor
        · rintro ⟨y₀, hy₀, rfl⟩; exact hy₀
        · intro hy; refine ⟨initAx P τ ax x y, ?_, hsg.2.2.2.1 (-2) x y⟩
          show flowAx P τ ax x (initAx P τ ax x y) ∈ Gx
          unfold flowAx initAx; rwa [hsg.2.2.2.1 (-2) x y]
      have hG0_nb : ∀ y₀ ∈ G0, y₀ ∉ badSetAx P τ ax := fun y₀ hy₀ hb => hy₀.2 ⟨y₀, hb, rfl⟩
      have hcov_x := (hcov (-2) x).2.2.1 G0 hG0_m (fun y => ENNReal.ofReal ‖wPhaseAx P τ ax (ptAx ax x y) - 1‖)
      rw [hG0_img] at hcov_x
      have hw1_pt : ∀ y₀ ∈ G0, ‖wPhaseAx P τ ax (ptAx ax x (flowAx P τ ax x y₀)) - 1‖ ≤
          Real.pi * ∫ s in Set.Icc (-2 : ℝ) x, hTauField P τ (ptAx ax s (flowAx P τ ax s y₀)) := fun y₀ _ => by
        have hph : phiAx P τ ax (ptAx ax x (flowAx P τ ax x y₀)) =
            (1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..x, hTauField P τ (ptAx ax s (flowAx P τ ax s y₀)) := by
          fin_cases ax
          · dsimp only [phiAx, phiHoriz, ptAx]
            have h1 : y0Tau P τ x (flowAx P τ 0 x y₀) = y₀ := hsg.2.2.1 (-2) x y₀
            simp only [Fin.zero_eta, Fin.isValue, vec2_zero, vec2_one, ↓reduceIte, h1]; rfl
          · dsimp only [phiAx, phiVert, ptAx]
            have h1 : x0Tau P τ (flowAx P τ 1 x y₀) x = y₀ := hsg.2.2.1 (-2) x y₀
            simp only [Fin.mk_one, Fin.isValue, vec2_zero, vec2_one, Fin.reduceEq, ↓reduceIte, h1]; rfl
        have hnorm_w : ‖wPhaseAx P τ ax (ptAx ax x (flowAx P τ ax x y₀)) - 1‖ ≤
            2 * Real.pi * |phiAx P τ ax (ptAx ax x (flowAx P τ ax x y₀))| := by
          have heq : wPhaseAx P τ ax (ptAx ax x (flowAx P τ ax x y₀)) =
              Complex.exp (((-(2 * Real.pi * phiAx P τ ax (ptAx ax x (flowAx P τ ax x y₀))) : ℝ) : ℂ) * Complex.I) := by
            fin_cases ax
            · simp only [Fin.zero_eta, Fin.isValue, wPhaseAx, wHoriz, phiAx, ↓reduceIte]; congr 1; push_cast; ring
            · simp only [Fin.mk_one, Fin.isValue, wPhaseAx, wVert, phiAx, Fin.reduceEq, ↓reduceIte]; congr 1; push_cast; ring
          rw [heq]
          refine (norm_cexp_I_sub_one_le _).trans ?_
          rw [abs_neg, abs_mul, abs_of_pos (by positivity : (0 : ℝ) < 2 * Real.pi)]
        rw [hph, intervalIntegral.integral_of_le (by linarith [hx.1]), ← integral_Icc_eq_integral_Ioc, abs_mul,
          abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2),
          abs_of_nonneg (setIntegral_nonneg measurableSet_Icc fun s _ => (hvh.2.2.2.2.1 _).1)] at hnorm_w
        linarith
      have hL_le : ∫⁻ y in Gx, ENNReal.ofReal ‖wPhaseAx P τ ax (ptAx ax x y) - 1‖ ≤ ENNReal.ofReal (40 * S2τ) := by
        rw [hcov_x]
        have h1 : ∫⁻ y₀ in G0, ENNReal.ofReal (jacAx P τ ax x y₀) * ENNReal.ofReal ‖wPhaseAx P τ ax (ptAx ax x (flowAx P τ ax x y₀)) - 1‖ ≤
            ENNReal.ofReal (2 * Real.pi) * ∫⁻ y₀ in G0, ∫⁻ s in Set.Icc (-2 : ℝ) x, ENNReal.ofReal (hTauField P τ (ptAx ax s (flowAx P τ ax s y₀))) := by
          rw [← lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
          refine setLIntegral_mono' hG0_m fun y₀ hy₀ => ?_
          have hJx : jacAx P τ ax x y₀ ≤ 2 := (hbad.2.2.2 y₀ (hG0_nb y₀ hy₀) x ⟨by linarith [hx.1], by linarith [hx.2]⟩).2.1
          calc _ ≤ ENNReal.ofReal 2 * ENNReal.ofReal (Real.pi * ∫ s in Set.Icc (-2 : ℝ) x, hTauField P τ (ptAx ax s (flowAx P τ ax s y₀))) :=
                mul_le_mul' (ENNReal.ofReal_le_ofReal hJx) (ENNReal.ofReal_le_ofReal (hw1_pt y₀ hy₀))
            _ = ENNReal.ofReal (2 * Real.pi) * ENNReal.ofReal (∫ s in Set.Icc (-2 : ℝ) x, hTauField P τ (ptAx ax s (flowAx P τ ax s y₀))) := by
                rw [ENNReal.ofReal_mul Real.pi_pos.le, ENNReal.ofReal_mul (by norm_num : (0 : ℝ) ≤ 2)]; ring
            _ ≤ ENNReal.ofReal (2 * Real.pi) * ∫⁻ s in Set.Icc (-2 : ℝ) x, ENNReal.ofReal (hTauField P τ (ptAx ax s (flowAx P τ ax s y₀))) :=
                mul_le_mul_of_nonneg_left (ofReal_integral_le_lintegral_ofReal' fun _ => (hvh.2.2.2.2.1 _).1) bot_le
        have h2 : ∫⁻ y₀ in G0, ∫⁻ s in Set.Icc (-2 : ℝ) x, ENNReal.ofReal (hTauField P τ (ptAx ax s (flowAx P τ ax s y₀))) ≤
            2 * ENNReal.ofReal (∫ p : Fin 2 → ℝ, hTauField P τ p) := by
          have hm : Measurable (fun p : ℝ × ℝ => ENNReal.ofReal (hTauField P τ (ptAx ax p.2 (flowAx P τ ax p.2 p.1)))) :=
            ENNReal.measurable_ofReal.comp (hvh.2.1.1.comp (hpt_cont.comp (continuous_snd.prodMk (hflow_c.comp (continuous_snd.prodMk continuous_fst))))).measurable
          rw [lintegral_lintegral_swap hm.aemeasurable]
          have hslice_s : ∀ s ∈ Set.Icc (-2 : ℝ) x,
              ∫⁻ y₀ in G0, ENNReal.ofReal (hTauField P τ (ptAx ax s (flowAx P τ ax s y₀))) ≤
                2 * ∫⁻ z : ℝ, ENNReal.ofReal (hTauField P τ (ptAx ax s z)) := fun s hs => by
            have hcov_s := (hcov (-2) s).2.2.1 G0 hG0_m (fun z => ENNReal.ofReal (hTauField P τ (ptAx ax s z)))
            have hhalf : ∫⁻ y₀ in G0, ENNReal.ofReal (hTauField P τ (ptAx ax s (flowAx P τ ax s y₀))) ≤
                2 * ∫⁻ y₀ in G0, ENNReal.ofReal (jacAx P τ ax s y₀) * ENNReal.ofReal (hTauField P τ (ptAx ax s (flowAx P τ ax s y₀))) := by
              rw [← lintegral_const_mul' (2 : ℝ≥0∞) _ (by simp)]
              refine setLIntegral_mono' hG0_m fun y₀ hy₀ => ?_
              have hJs : (1 / 2 : ℝ) ≤ jacAx P τ ax s y₀ := (hbad.2.2.2 y₀ (hG0_nb y₀ hy₀) s ⟨hs.1, by linarith [hs.2, hx.2]⟩).1
              calc ENNReal.ofReal (hTauField P τ (ptAx ax s (flowAx P τ ax s y₀)))
                  = 2 * (ENNReal.ofReal (1 / 2 : ℝ) * ENNReal.ofReal (hTauField P τ (ptAx ax s (flowAx P τ ax s y₀)))) := by
                      rw [← mul_assoc, show (2 : ℝ≥0∞) * ENNReal.ofReal (1 / 2 : ℝ) = 1 by
                        rw [show (2 : ℝ≥0∞) = ENNReal.ofReal 2 by norm_num, ← ENNReal.ofReal_mul (by norm_num)]; norm_num, one_mul]
                _ ≤ 2 * (ENNReal.ofReal (jacAx P τ ax s y₀) * ENNReal.ofReal (hTauField P τ (ptAx ax s (flowAx P τ ax s y₀)))) :=
                      mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_right (ENNReal.ofReal_le_ofReal hJs) bot_le) bot_le
            exact hhalf.trans (mul_le_mul_of_nonneg_left (hcov_s ▸ setLIntegral_le_lintegral _ _) bot_le)
          calc _ ≤ ∫⁻ s in Set.Icc (-2 : ℝ) x, 2 * ∫⁻ z : ℝ, ENNReal.ofReal (hTauField P τ (ptAx ax s z)) :=
                setLIntegral_mono' measurableSet_Icc hslice_s
            _ ≤ ∫⁻ s : ℝ, 2 * ∫⁻ z : ℝ, ENNReal.ofReal (hTauField P τ (ptAx ax s z)) := setLIntegral_le_lintegral _ _
            _ = 2 * ∫⁻ s : ℝ, ∫⁻ z : ℝ, ENNReal.ofReal (hTauField P τ (ptAx ax s z)) := lintegral_const_mul' _ _ (by simp)
            _ = 2 * ∫⁻ p : ℝ × ℝ, ENNReal.ofReal (hTauField P τ (ptAx ax p.1 p.2)) := by
                rw [Measure.volume_eq_prod,
                  lintegral_prod (f := fun p : ℝ × ℝ => ENNReal.ofReal (hTauField P τ (ptAx ax p.1 p.2)))
                    (ENNReal.measurable_ofReal.comp (hvh.2.1.1.comp hpt_cont).measurable).aemeasurable]
            _ = 2 * ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (hTauField P τ p) := by
                have hmH : Measurable (fun p : Fin 2 → ℝ => ENNReal.ofReal (hTauField P τ p)) :=
                  ENNReal.measurable_ofReal.comp hvh.2.1.1.measurable
                rw [hpt_mp.lintegral_comp hmH]
            _ = 2 * ENNReal.ofReal (∫ p : Fin 2 → ℝ, hTauField P τ p) := by
                rw [ofReal_integral_eq_lintegral_ofReal hvh.2.2.2.2.2.2.2.1.1 (Eventually.of_forall fun p => (hvh.2.2.2.2.1 p).1)]
        calc _ ≤ ENNReal.ofReal (2 * Real.pi) * (2 * ENNReal.ofReal (∫ p : Fin 2 → ℝ, hTauField P τ p)) :=
              h1.trans (mul_le_mul_of_nonneg_left h2 bot_le)
          _ = ENNReal.ofReal ((4 * Real.pi) * ∫ p : Fin 2 → ℝ, hTauField P τ p) := by
              rw [show (2 : ℝ≥0∞) = ENNReal.ofReal 2 by norm_num, ← mul_assoc,
                ← ENNReal.ofReal_mul (by positivity), ← ENNReal.ofReal_mul (by positivity)]
              congr 1; ring
          _ ≤ ENNReal.ofReal (40 * S2τ) := by
              apply ENNReal.ofReal_le_ofReal
              have hpi_t : Real.pi < 3.15 := Real.pi_lt_d2
              have hhint : ∫ p : Fin 2 → ℝ, hTauField P τ p ≤ 3 * S2τ := hvh.2.2.2.2.2.2.2.1.2.1
              have hnn : 0 ≤ ∫ p : Fin 2 → ℝ, hTauField P τ p := integral_nonneg fun p => (hvh.2.2.2.2.1 p).1
              nlinarith
      have hw1_i : IntegrableOn (fun y : ℝ => ‖wPhaseAx P τ ax (ptAx ax x y) - 1‖) Gx volume :=
        ((hwP_c.comp (hpt_cont.comp (continuous_const.prodMk continuous_id))).sub continuous_const).norm.integrableOn_Icc.mono_set Set.sdiff_subset
      have hL_eq := ofReal_integral_eq_lintegral_ofReal hw1_i (Eventually.of_forall fun _ => norm_nonneg _)
      have hle := ENNReal.toReal_mono ENNReal.ofReal_ne_top (hL_eq.symm ▸ hL_le)
      rwa [ENNReal.toReal_ofReal (setIntegral_nonneg hGx_m fun _ _ => norm_nonneg _),
        ENNReal.toReal_ofReal (by positivity)] at hle
    have hint_all : IntegrableOn (fun y : ℝ => ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖) (Set.Icc (0 : ℝ) L) volume := by
      refine (integrableOn_const (C := (2 : ℝ)) (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).mono'
        (((hu_meas.comp (hpt_cont.comp (continuous_const.prodMk continuous_id)).measurable).sub
          (hwP_c.comp (hpt_cont.comp (continuous_const.prodMk continuous_id))).measurable).norm.aestronglyMeasurable)
        (Eventually.of_forall fun y => by
          rw [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)]
          exact (norm_sub_le _ _).trans (by rw [hu_norm, hwP_norm]; norm_num))
    have hslice_all : ∫ y in Set.Icc (0 : ℝ) L, ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖ ≤
        (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ) := by
      have hsplit : Set.Icc (0 : ℝ) L = (Set.Icc (0 : ℝ) L ∩ EbadAx P τ ax x) ∪ Gx := by
        ext y; simp only [Set.mem_union, Set.mem_inter_iff, Gx, Set.mem_sdiff]; tauto
      have hdisj : Disjoint (Set.Icc (0 : ℝ) L ∩ EbadAx P τ ax x) Gx :=
        Set.disjoint_left.mpr fun _ h1 h2 => h2.2 h1.2
      rw [hsplit, setIntegral_union hdisj hGx_m (hint_all.mono_set Set.inter_subset_left) hacc.1]
      have hbad_int : ∫ y in Set.Icc (0 : ℝ) L ∩ EbadAx P τ ax x, ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖ ≤
          2 * (C_fl + 12 * C_con) * (D / τ) := by
        have hfin : volume (Set.Icc (0 : ℝ) L ∩ EbadAx P τ ax x) ≠ ⊤ :=
          ne_top_of_le_ne_top (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top) (measure_mono Set.inter_subset_left)
        calc _ ≤ ∫ _y in Set.Icc (0 : ℝ) L ∩ EbadAx P τ ax x, (2 : ℝ) :=
              setIntegral_mono_on (hint_all.mono_set Set.inter_subset_left) (integrableOn_const hfin)
                (measurableSet_Icc.inter hE_m) fun y _ => (norm_sub_le _ _).trans (by rw [hu_norm, hwP_norm]; norm_num)
          _ = 2 * (volume (Set.Icc (0 : ℝ) L ∩ EbadAx P τ ax x)).toReal := by
              rw [setIntegral_const, Measure.real, smul_eq_mul, mul_comm]
          _ ≤ 2 * ((C_fl + 12 * C_con) * D / τ) := by
              refine mul_le_mul_of_nonneg_left ?_ (by norm_num)
              exact (ENNReal.toReal_mono ENNReal.ofReal_ne_top ((measure_mono Set.inter_subset_right).trans hE_vol)).trans_eq
                (ENNReal.toReal_ofReal (by have := C_fl_pos; have := C_con_pos; positivity))
          _ = 2 * (C_fl + 12 * C_con) * (D / τ) := by ring
      have hD_le : D ≤ D / τ := by
        have h1 : (1 : ℝ) ≤ 1 / τ := by rw [le_div_iff₀ hτ0]; linarith
        nlinarith [show D * (1 / τ) = D / τ by ring]
      have hacc_le : C_fl_acc * D ≤ C_fl_acc * (D / τ) := mul_le_mul_of_nonneg_left hD_le C_fl_acc_pos.le
      linarith [hacc.2, hbad_int, hacc_le]
    refine ⟨fun ε hε => ?_, hint_all, hslice_all⟩
    let Z : Set ℝ := {y ∈ Set.Icc (0 : ℝ) L | ε ≤ ‖uAx P ax (ptAx ax x y) - 1‖}
    have hZ_m : MeasurableSet Z := measurableSet_Icc.inter
      (measurableSet_le measurable_const (((hu_meas.comp (hpt_cont.comp (continuous_const.prodMk continuous_id)).measurable).sub measurable_const).norm))
    refine ⟨hZ_m, ?_⟩
    by_cases hε2 : 2 < ε
    · have hempty : Z = ∅ := by
        ext y; simp only [Z, Set.mem_ofPred_eq, Set.mem_empty_iff_false, iff_false, not_and, not_le]
        intro _; have h2 : ‖uAx P ax (ptAx ax x y) - 1‖ ≤ 2 := (norm_sub_le _ _).trans (by rw [hu_norm, norm_one]; norm_num)
        linarith
      change volume Z ≤ _
      rw [hempty, measure_empty]; exact bot_le
    · push Not at hε2
      have hsub : Z ⊆ EbadAx P τ ax x ∪ (Z ∩ Gx) := fun y hy => by
        by_cases hE : y ∈ EbadAx P τ ax x; exact Or.inl hE; exact Or.inr ⟨hy, hy.1, hE⟩
      have hZG_vol : volume (Z ∩ Gx) ≤ ENNReal.ofReal ((1 / ε) * (C_fl_acc * D + 40 * S2τ)) := by
        have hZG_m : MeasurableSet (Z ∩ Gx) := hZ_m.inter hGx_m
        have hZG_fin : volume (Z ∩ Gx) ≠ ⊤ :=
          ne_top_of_le_ne_top (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top) (measure_mono (Set.inter_subset_right.trans Set.sdiff_subset))
        have hu1_i : IntegrableOn (fun y : ℝ => ‖uAx P ax (ptAx ax x y) - 1‖) Gx volume :=
          (integrableOn_const (C := (2 : ℝ)) (ne_top_of_le_ne_top (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top) (measure_mono Set.sdiff_subset))).mono'
            (((hu_meas.comp (hpt_cont.comp (continuous_const.prodMk continuous_id)).measurable).sub measurable_const).norm.aestronglyMeasurable)
            (Eventually.of_forall fun y => by rw [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)]; exact (norm_sub_le _ _).trans (by rw [hu_norm, norm_one]; norm_num))
        have hw1_i : IntegrableOn (fun y : ℝ => ‖wPhaseAx P τ ax (ptAx ax x y) - 1‖) Gx volume :=
          ((hwP_c.comp (hpt_cont.comp (continuous_const.prodMk continuous_id))).sub continuous_const).norm.integrableOn_Icc.mono_set Set.sdiff_subset
        have hmarkov : ε * (volume (Z ∩ Gx)).toReal ≤ C_fl_acc * D + 40 * S2τ := by
          calc ε * (volume (Z ∩ Gx)).toReal
              = ∫ _y in Z ∩ Gx, ε := by rw [setIntegral_const, Measure.real, smul_eq_mul, mul_comm]
            _ ≤ ∫ y in Z ∩ Gx, ‖uAx P ax (ptAx ax x y) - 1‖ :=
                setIntegral_mono_on (integrableOn_const hZG_fin) (hu1_i.mono_set Set.inter_subset_right) hZG_m fun y hy => hy.1.2
            _ ≤ ∫ y in Gx, ‖uAx P ax (ptAx ax x y) - 1‖ :=
                setIntegral_mono_set hu1_i (Eventually.of_forall fun _ => norm_nonneg _) (Eventually.of_forall fun _ hy => hy.2)
            _ ≤ ∫ y in Gx, (‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖ + ‖wPhaseAx P τ ax (ptAx ax x y) - 1‖) :=
                setIntegral_mono_on hu1_i (hacc.1.add hw1_i) hGx_m fun y _ => norm_sub_le_norm_sub_add_norm_sub _ _ _
            _ = (∫ y in Gx, ‖uAx P ax (ptAx ax x y) - wPhaseAx P τ ax (ptAx ax x y)‖) + (∫ y in Gx, ‖wPhaseAx P τ ax (ptAx ax x y) - 1‖) :=
                integral_add hacc.1 hw1_i
            _ ≤ C_fl_acc * D + 40 * S2τ := add_le_add hacc.2 hw1_Gx
        have hreal : (volume (Z ∩ Gx)).toReal ≤ (1 / ε) * (C_fl_acc * D + 40 * S2τ) := by
          rw [one_div_mul_eq_div, le_div_iff₀ hε]; linarith
        rw [← ENNReal.ofReal_toReal hZG_fin]; exact ENNReal.ofReal_le_ofReal hreal
      calc volume Z
          ≤ volume (EbadAx P τ ax x) + volume (Z ∩ Gx) := (measure_mono hsub).trans (measure_union_le _ _)
        _ ≤ ENNReal.ofReal ((C_fl + 12 * C_con) * D / τ) + ENNReal.ofReal ((1 / ε) * (C_fl_acc * D + 40 * S2τ)) :=
            add_le_add hE_vol hZG_vol
        _ = ENNReal.ofReal ((C_fl + 12 * C_con) * D / τ + (1 / ε) * (C_fl_acc * D + 40 * S2τ)) :=
            (ENNReal.ofReal_add (by have := C_fl_pos; have := C_con_pos; positivity) (by have := C_fl_acc_pos; positivity)).symm
        _ ≤ ENNReal.ofReal ((C_sec / ε) * (D / τ + S2τ)) := by
            apply ENNReal.ofReal_le_ofReal
            have h1ε : (1 : ℝ) ≤ 2 / ε := by rw [le_div_iff₀ hε]; linarith
            have h1τ : D ≤ D / τ := by
              have : (1 : ℝ) ≤ 1 / τ := by rw [le_div_iff₀ hτ0]; linarith
              nlinarith [show D * (1 / τ) = D / τ by ring]
            have hE1 : (C_fl + 12 * C_con) * D / τ ≤ (2 * (C_fl + 12 * C_con) / ε) * (D / τ) := by
              have hnn : 0 ≤ (C_fl + 12 * C_con) * (D / τ) := by have := C_fl_pos; have := C_con_pos; positivity
              have := mul_le_mul_of_nonneg_right h1ε hnn
              linarith [show (C_fl + 12 * C_con) * D / τ = 1 * ((C_fl + 12 * C_con) * (D / τ)) by ring,
                show 2 / ε * ((C_fl + 12 * C_con) * (D / τ)) = 2 * (C_fl + 12 * C_con) / ε * (D / τ) by ring]
            have hC1 : (1 / ε) * (C_fl_acc * D + 40 * S2τ) ≤ (C_fl_acc / ε) * (D / τ) + (40 / ε) * S2τ := by
              have := mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left h1τ C_fl_acc_pos.le) (by positivity : (0 : ℝ) ≤ 1 / ε)
              linarith [show (1 / ε) * (C_fl_acc * D + 40 * S2τ) = (1 / ε) * (C_fl_acc * D) + (40 / ε) * S2τ by ring,
                show (1 / ε) * (C_fl_acc * (D / τ)) = (C_fl_acc / ε) * (D / τ) by ring]
            unfold C_sec
            have heq : ((2 * (C_fl + 12 * C_con) + C_fl_acc + 40) / ε) * (D / τ + S2τ) =
                (2 * (C_fl + 12 * C_con) / ε) * (D / τ) + (C_fl_acc / ε) * (D / τ) + (40 / ε) * S2τ +
                (40 / ε) * (D / τ) + ((2 * (C_fl + 12 * C_con) + C_fl_acc) / ε) * S2τ := by ring
            have hnn1 : 0 ≤ (40 / ε) * (D / τ) := by positivity
            have hnn2 : 0 ≤ ((2 * (C_fl + 12 * C_con) + C_fl_acc) / ε) * S2τ := by
              have := C_fl_pos; have := C_con_pos; have := C_fl_acc_pos; positivity
            linarith
  refine ⟨fun x hx ε hε => ?_, fun y hy ε hε => ?_, fun ax x hx => (hunif ax x hx).2⟩
  · simpa only [Z_horiz, uAx, ptAx, ↓reduceIte] using (hunif 0 x hx).1 ε hε
  · simpa only [Z_vert, uAx, ptAx, Fin.reduceEq, ↓reduceIte] using (hunif 1 y hy).1 ε hε

/-- Weighted 2D phase prediction error: for `0 < Λ' ≤ τ ≤ 1/32` and `P : Packing L`,
`∫ p, (rhoLambda P Λ' p)² * ‖uHoriz P p * uVert P p - wHoriz P τ p * wVert P τ p‖ ≤ C_pred * (Λ' / τ) * D²`,
and identically for `‖uHoriz P p * uVert P p * uPred P τ p - 1‖`. -/
theorem weighted_phase_prediction_error {L τ Λ' : ℝ} (hL : 0 < L)
    (hΛ0 : 0 < Λ') (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) :
    let D := wastedArea P
    (∀ p, ‖uHoriz P p * uVert P p * uPred P τ p - 1‖ =
      ‖uHoriz P p * uVert P p - wHoriz P τ p * wVert P τ p‖) ∧
    Integrable (fun p : Fin 2 → ℝ => (rhoLambda P Λ' p) ^ 2 * ‖uHoriz P p * uVert P p - wHoriz P τ p * wVert P τ p‖) volume ∧
    ∫ p : Fin 2 → ℝ, (rhoLambda P Λ' p) ^ 2 * ‖uHoriz P p * uVert P p - wHoriz P τ p * wVert P τ p‖ ≤
      C_pred * (Λ' / τ) * D ^ 2 := by
  intro D
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hsec := phase_defect_section_bound hL hτ0 hτ1 P
  have hρ := rhoLambda_majorant_props hL hΛ0 P
  have hu_props := uHoriz_uVert_props P
  have hphi_d := (phiHoriz_phiVert_derivs hL hτ0 hτ1 P).1
  have hwH_c : Continuous (wHoriz P τ) :=
    Complex.continuous_exp.comp (((continuous_const.mul (Complex.continuous_ofReal.comp hphi_d.1)).mul continuous_const).neg)
  have hwV_c : Continuous (wVert P τ) :=
    Complex.continuous_exp.comp (((continuous_const.mul (Complex.continuous_ofReal.comp hphi_d.2.1)).mul continuous_const).neg)
  have hwH_norm : ∀ p, ‖wHoriz P τ p‖ = 1 := fun p => by
    unfold wHoriz
    rw [show -(2 * (Real.pi : ℂ) * (phiHoriz P τ p : ℂ) * Complex.I) = (((-(2 * Real.pi * phiHoriz P τ p) : ℝ) : ℂ) * Complex.I) by push_cast; ring, Complex.norm_exp_ofReal_mul_I]
  have hwV_norm : ∀ p, ‖wVert P τ p‖ = 1 := fun p => by
    unfold wVert
    rw [show -(2 * (Real.pi : ℂ) * (phiVert P τ p : ℂ) * Complex.I) = (((-(2 * Real.pi * phiVert P τ p) : ℝ) : ℂ) * Complex.I) by push_cast; ring, Complex.norm_exp_ofReal_mul_I]
  have huPred_norm : ∀ p, ‖uPred P τ p‖ = 1 := fun p => by
    unfold uPred
    rw [show (2 * (Real.pi : ℂ) * ((phiHoriz P τ p + phiVert P τ p : ℝ) : ℂ) * Complex.I) = (((2 * Real.pi * (phiHoriz P τ p + phiVert P τ p) : ℝ) : ℂ) * Complex.I) by push_cast; ring, Complex.norm_exp_ofReal_mul_I]
  have hwPred_eq : ∀ p, ‖uHoriz P p * uVert P p * uPred P τ p - 1‖ =
      ‖uHoriz P p * uVert P p - wHoriz P τ p * wVert P τ p‖ := fun p => by
    have hinv : wHoriz P τ p * wVert P τ p * uPred P τ p = 1 := by
      unfold wHoriz wVert uPred; rw [← Complex.exp_add, ← Complex.exp_add]
      have h0 : -(2 * (Real.pi : ℂ) * (phiHoriz P τ p : ℂ) * Complex.I) +
          -(2 * (Real.pi : ℂ) * (phiVert P τ p : ℂ) * Complex.I) +
          2 * (Real.pi : ℂ) * ((phiHoriz P τ p + phiVert P τ p : ℝ) : ℂ) * Complex.I = 0 := by push_cast; ring
      rw [h0, Complex.exp_zero]
    calc ‖uHoriz P p * uVert P p * uPred P τ p - 1‖
        = ‖(uHoriz P p * uVert P p - wHoriz P τ p * wVert P τ p) * uPred P τ p‖ := by rw [sub_mul, hinv]
      _ = ‖uHoriz P p * uVert P p - wHoriz P τ p * wVert P τ p‖ := by rw [norm_mul, huPred_norm, mul_one]
  have hρ_meas : Measurable (rhoLambda P Λ') := by
    unfold rhoLambda tileField
    exact Finset.measurable_sum P.squares fun q _ => measurable_const.indicator q.openRegion_measurableSet
  have hρ_out : ∀ p, p ∉ box0L L → rhoLambda P Λ' p = 0 := fun p hp => by
    unfold rhoLambda tileField
    exact Finset.sum_eq_zero fun q hq => Set.indicator_of_notMem (fun h => hp (P.inBox q hq p h)) _
  have huH_m : Measurable (uHoriz P) := uHoriz_measurable P
  have huV_m : Measurable (uVert P) := uVert_measurable P
  have hρ_int_box : ∀ (g : (Fin 2 → ℝ) → ℝ), Measurable g → (∀ p, 0 ≤ g p ∧ g p ≤ 2) →
      Integrable (fun p : Fin 2 → ℝ => (rhoLambda P Λ' p) ^ 2 * g p) volume := fun g hg hgb => by
    have hdom : Integrable ((box0L L).indicator (fun _ => (2 * Λ') ^ 2 * 2)) volume :=
      (integrableOn_const (by rw [volume_box0L hL.le]; exact ENNReal.ofReal_ne_top)).integrable_indicator (box0L_measurableSet L)
    refine hdom.mono' ((hρ_meas.pow_const 2).mul hg).aestronglyMeasurable (Eventually.of_forall fun p => ?_)
    rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (sq_nonneg _) (hgb p).1)]
    by_cases hp : p ∈ box0L L
    · rw [Set.indicator_of_mem hp]
      have hρb := hρ.1 p
      exact mul_le_mul (pow_le_pow_left₀ hρb.1 hρb.2 2) (hgb p).2 (hgb p).1 (by positivity)
    · rw [Set.indicator_of_notMem hp, hρ_out p hp, zero_pow (by norm_num), zero_mul]
  have hmain_int : Integrable (fun p : Fin 2 → ℝ => (rhoLambda P Λ' p) ^ 2 * ‖uHoriz P p * uVert P p - wHoriz P τ p * wVert P τ p‖) volume :=
    hρ_int_box _ (((huH_m.mul huV_m).sub (hwH_c.measurable.mul hwV_c.measurable)).norm) fun p =>
      ⟨norm_nonneg _, (norm_sub_le _ _).trans (by rw [norm_mul, norm_mul, (hu_props.1 p).1, (hu_props.1 p).2, hwH_norm, hwV_norm]; norm_num)⟩
  refine ⟨hwPred_eq, hmain_int, ?_⟩
  rcases hρ.2.2.2.2 with ⟨supX, supY, hsupX_nn, hsupY_nn, hsup_dom, hsupX_int, hsupY_int, hsupX_L1, hsupY_L1⟩
  let fH : (Fin 2 → ℝ) → ℝ := fun p => (rhoLambda P Λ' p) ^ 2 * ‖uHoriz P p - wHoriz P τ p‖
  let fV : (Fin 2 → ℝ) → ℝ := fun p => (rhoLambda P Λ' p) ^ 2 * ‖uVert P p - wVert P τ p‖
  have hfH_int : Integrable fH volume :=
    hρ_int_box _ ((huH_m.sub hwH_c.measurable).norm) fun p =>
      ⟨norm_nonneg _, (norm_sub_le _ _).trans (by rw [(hu_props.1 p).1, hwH_norm]; norm_num)⟩
  have hfV_int : Integrable fV volume :=
    hρ_int_box _ ((huV_m.sub hwV_c.measurable).norm) fun p =>
      ⟨norm_nonneg _, (norm_sub_le _ _).trans (by rw [(hu_props.1 p).2, hwV_norm]; norm_num)⟩
  have hpt_tri : ∀ p, (rhoLambda P Λ' p) ^ 2 * ‖uHoriz P p * uVert P p - wHoriz P τ p * wVert P τ p‖ ≤ fH p + fV p := fun p => by
    have hsplit : uHoriz P p * uVert P p - wHoriz P τ p * wVert P τ p =
        (uHoriz P p - wHoriz P τ p) * uVert P p + wHoriz P τ p * (uVert P p - wVert P τ p) := by ring
    have hnorm : ‖uHoriz P p * uVert P p - wHoriz P τ p * wVert P τ p‖ ≤
        ‖uHoriz P p - wHoriz P τ p‖ + ‖uVert P p - wVert P τ p‖ := by
      rw [hsplit]
      exact (norm_add_le _ _).trans (by rw [norm_mul, norm_mul, (hu_props.1 p).2, hwH_norm, mul_one, one_mul])
    dsimp only [fH, fV]; nlinarith [sq_nonneg (rhoLambda P Λ' p)]
  have hpre : fin2EquivProd ⁻¹' (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) = box0L L := by
    ext p
    change (0 ≤ p 0 ∧ p 0 ≤ L) ∧ (0 ≤ p 1 ∧ p 1 ≤ L) ↔ 0 ≤ p 0 ∧ p 0 ≤ L ∧ 0 ≤ p 1 ∧ p 1 ≤ L
    tauto
  have hH_le : ∫ p : Fin 2 → ℝ, fH p ≤ (C_pred / 2) * (Λ' / τ) * D ^ 2 := by
    have heq_box : ∫ p : Fin 2 → ℝ, fH p = ∫ p in box0L L, fH p := by
      rw [← integral_indicator (box0L_measurableSet L)]
      refine integral_congr_ae (Eventually.of_forall fun p => ?_)
      by_cases hp : p ∈ box0L L
      · rw [Set.indicator_of_mem hp]
      · rw [Set.indicator_of_notMem hp]; dsimp only [fH]; rw [hρ_out p hp, zero_pow (by norm_num), zero_mul]
    rw [heq_box, ← hpre]
    have hcomp : ∫ p in fin2EquivProd ⁻¹' (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L), fH p =
        ∫ q in Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L, fH (vec2 q.1 q.2) := by
      rw [← fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
        (fun q : ℝ × ℝ => fH (vec2 q.1 q.2)) (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L)]
      refine setIntegral_congr_fun (fin2EquivProd.measurable (measurableSet_Icc.prod measurableSet_Icc)) fun p _ => ?_
      rw [vec2_fin2EquivProd]
    have hfH_prod : IntegrableOn (fun q : ℝ × ℝ => fH (vec2 q.1 q.2)) (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) (volume.prod volume) := by
      rw [← Measure.volume_eq_prod]
      have h1 : IntegrableOn fH (fin2EquivProd ⁻¹' (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L)) volume := hfH_int.integrableOn
      have h2 := (fin2EquivProd_measurePreserving.integrableOn_comp_preimage fin2EquivProd.measurableEmbedding
        (s := Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) (f := fun q : ℝ × ℝ => fH (vec2 q.1 q.2))).mp
      exact h2 (h1.congr_fun (fun p _ => by dsimp only [Function.comp_apply]; rw [vec2_fin2EquivProd])
        (fin2EquivProd.measurable (measurableSet_Icc.prod measurableSet_Icc)))
    rw [hcomp, Measure.volume_eq_prod, setIntegral_prod_real hfH_prod]
    have hslice_x : ∀ x ∈ Set.Icc (0 : ℝ) L,
        ∫ y in Set.Icc (0 : ℝ) L, fH (vec2 x y) ≤
          (8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) * supX x := fun x hx => by
      have hpt_y : ∀ y ∈ Set.Icc (0 : ℝ) L, fH (vec2 x y) ≤ (8 * Λ' * supX x) * ‖uHoriz P (vec2 x y) - wHoriz P τ (vec2 x y)‖ := fun y _ => by
        dsimp only [fH]
        have hρb := hρ.1 (vec2 x y)
        have hρ4 := hρ.2.1 (vec2 x y)
        have hsX := (hsup_dom x y).1
        have hsq : (rhoLambda P Λ' (vec2 x y)) ^ 2 ≤ 8 * Λ' * supX x := by
          rw [sq]; nlinarith [hρb.1, hρb.2, hρ4, hsX, hsupX_nn x]
        exact mul_le_mul_of_nonneg_right hsq (norm_nonneg _)
      have hax0 := hsec.2.2 0 x hx
      simp only [uAx, wPhaseAx, ptAx, ↓reduceIte] at hax0
      have hfH_x : IntegrableOn (fun y => fH (vec2 x y)) (Set.Icc (0 : ℝ) L) volume := by
        have hdom := hax0.1.const_mul (8 * Λ' * supX x)
        refine hdom.mono' ((((hρ_meas.pow_const 2).mul (huH_m.sub hwH_c.measurable).norm).comp
          (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id).measurable).aestronglyMeasurable)
          ((ae_restrict_iff' measurableSet_Icc).mpr (Eventually.of_forall fun y hy => by
            rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (sq_nonneg _) (norm_nonneg _))]; exact hpt_y y hy))
      calc ∫ y in Set.Icc (0 : ℝ) L, fH (vec2 x y)
          ≤ ∫ y in Set.Icc (0 : ℝ) L, (8 * Λ' * supX x) * ‖uHoriz P (vec2 x y) - wHoriz P τ (vec2 x y)‖ :=
            setIntegral_mono_on hfH_x (hax0.1.const_mul _) measurableSet_Icc hpt_y
        _ = (8 * Λ' * supX x) * ∫ y in Set.Icc (0 : ℝ) L, ‖uHoriz P (vec2 x y) - wHoriz P τ (vec2 x y)‖ := integral_const_mul _ _
        _ ≤ (8 * Λ' * supX x) * ((2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) :=
            mul_le_mul_of_nonneg_left hax0.2 (by have := hsupX_nn x; positivity)
        _ = (8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) * supX x := by ring
    rw [IntegrableOn, ← Measure.prod_restrict] at hfH_prod
    have hconst_nn : 0 ≤ 8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ) := by
      have := C_fl_pos; have := C_con_pos; have := C_fl_acc_pos; positivity
    calc ∫ x in Set.Icc (0 : ℝ) L, ∫ y in Set.Icc (0 : ℝ) L, fH (vec2 x y)
        ≤ ∫ x in Set.Icc (0 : ℝ) L, (8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) * supX x :=
          setIntegral_mono_on hfH_prod.integral_prod_left (hsupX_int.const_mul _).integrableOn measurableSet_Icc hslice_x
      _ = (8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) * ∫ x in Set.Icc (0 : ℝ) L, supX x := integral_const_mul _ _
      _ ≤ (8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) * ∫ x : ℝ, supX x :=
          mul_le_mul_of_nonneg_left (setIntegral_le_integral hsupX_int (Eventually.of_forall hsupX_nn)) hconst_nn
      _ ≤ (8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) * ((1 / 2 : ℝ) * C_con * D) :=
          mul_le_mul_of_nonneg_left hsupX_L1 hconst_nn
      _ ≤ (C_pred / 2) * (Λ' / τ) * D ^ 2 := by
          unfold C_pred
          have hnn : 0 ≤ C_con * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (Λ' / τ) * D ^ 2 := by
            have := C_fl_pos; have := C_con_pos; have := C_fl_acc_pos; positivity
          have heq1 : 8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ) * ((1 / 2 : ℝ) * C_con * D) =
              4 * (C_con * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (Λ' / τ) * D ^ 2) := by ring
          have heq2 : 16 * C_con * (2 * (C_fl + 12 * C_con) + C_fl_acc) / 2 * (Λ' / τ) * D ^ 2 =
              8 * (C_con * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (Λ' / τ) * D ^ 2) := by ring
          linarith
  have hV_le : ∫ p : Fin 2 → ℝ, fV p ≤ (C_pred / 2) * (Λ' / τ) * D ^ 2 := by
    have heq_box : ∫ p : Fin 2 → ℝ, fV p = ∫ p in box0L L, fV p := by
      rw [← integral_indicator (box0L_measurableSet L)]
      refine integral_congr_ae (Eventually.of_forall fun p => ?_)
      by_cases hp : p ∈ box0L L
      · rw [Set.indicator_of_mem hp]
      · rw [Set.indicator_of_notMem hp]; dsimp only [fV]; rw [hρ_out p hp, zero_pow (by norm_num), zero_mul]
    rw [heq_box, ← hpre]
    have hcomp : ∫ p in fin2EquivProd ⁻¹' (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L), fV p =
        ∫ q in Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L, fV (vec2 q.1 q.2) := by
      rw [← fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
        (fun q : ℝ × ℝ => fV (vec2 q.1 q.2)) (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L)]
      refine setIntegral_congr_fun (fin2EquivProd.measurable (measurableSet_Icc.prod measurableSet_Icc)) fun p _ => ?_
      rw [vec2_fin2EquivProd]
    have hfV_prod : IntegrableOn (fun q : ℝ × ℝ => fV (vec2 q.1 q.2)) (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) (volume.prod volume) := by
      rw [← Measure.volume_eq_prod]
      have h1 : IntegrableOn fV (fin2EquivProd ⁻¹' (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L)) volume := hfV_int.integrableOn
      have h2 := (fin2EquivProd_measurePreserving.integrableOn_comp_preimage fin2EquivProd.measurableEmbedding
        (s := Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) (f := fun q : ℝ × ℝ => fV (vec2 q.1 q.2))).mp
      exact h2 (h1.congr_fun (fun p _ => by dsimp only [Function.comp_apply]; rw [vec2_fin2EquivProd])
        (fin2EquivProd.measurable (measurableSet_Icc.prod measurableSet_Icc)))
    rw [hcomp, Measure.volume_eq_prod, setIntegral_prod_symm_real hfV_prod]
    have hslice_y : ∀ y ∈ Set.Icc (0 : ℝ) L,
        ∫ x in Set.Icc (0 : ℝ) L, fV (vec2 x y) ≤
          (8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) * supY y := fun y hy => by
      have hpt_x : ∀ x ∈ Set.Icc (0 : ℝ) L, fV (vec2 x y) ≤ (8 * Λ' * supY y) * ‖uVert P (vec2 x y) - wVert P τ (vec2 x y)‖ := fun x _ => by
        dsimp only [fV]
        have hρb := hρ.1 (vec2 x y)
        have hρ4 := hρ.2.1 (vec2 x y)
        have hsY := (hsup_dom x y).2
        have hsq : (rhoLambda P Λ' (vec2 x y)) ^ 2 ≤ 8 * Λ' * supY y := by
          rw [sq]; nlinarith [hρb.1, hρb.2, hρ4, hsY, hsupY_nn y]
        exact mul_le_mul_of_nonneg_right hsq (norm_nonneg _)
      have hax1 := hsec.2.2 1 y hy
      simp only [uAx, wPhaseAx, ptAx, Fin.reduceEq, ↓reduceIte] at hax1
      have hfV_y : IntegrableOn (fun x => fV (vec2 x y)) (Set.Icc (0 : ℝ) L) volume := by
        have hdom := hax1.1.const_mul (8 * Λ' * supY y)
        refine hdom.mono' ((((hρ_meas.pow_const 2).mul (huV_m.sub hwV_c.measurable).norm).comp
          (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const).measurable).aestronglyMeasurable)
          ((ae_restrict_iff' measurableSet_Icc).mpr (Eventually.of_forall fun x hx => by
            rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (sq_nonneg _) (norm_nonneg _))]; exact hpt_x x hx))
      calc ∫ x in Set.Icc (0 : ℝ) L, fV (vec2 x y)
          ≤ ∫ x in Set.Icc (0 : ℝ) L, (8 * Λ' * supY y) * ‖uVert P (vec2 x y) - wVert P τ (vec2 x y)‖ :=
            setIntegral_mono_on hfV_y (hax1.1.const_mul _) measurableSet_Icc hpt_x
        _ = (8 * Λ' * supY y) * ∫ x in Set.Icc (0 : ℝ) L, ‖uVert P (vec2 x y) - wVert P τ (vec2 x y)‖ := integral_const_mul _ _
        _ ≤ (8 * Λ' * supY y) * ((2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) :=
            mul_le_mul_of_nonneg_left hax1.2 (by have := hsupY_nn y; positivity)
        _ = (8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) * supY y := by ring
    rw [IntegrableOn, ← Measure.prod_restrict] at hfV_prod
    have hconst_nn : 0 ≤ 8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ) := by
      have := C_fl_pos; have := C_con_pos; have := C_fl_acc_pos; positivity
    calc ∫ y in Set.Icc (0 : ℝ) L, ∫ x in Set.Icc (0 : ℝ) L, fV (vec2 x y)
        ≤ ∫ y in Set.Icc (0 : ℝ) L, (8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) * supY y :=
          setIntegral_mono_on hfV_prod.integral_prod_right (hsupY_int.const_mul _).integrableOn measurableSet_Icc hslice_y
      _ = (8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) * ∫ y in Set.Icc (0 : ℝ) L, supY y := integral_const_mul _ _
      _ ≤ (8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) * ∫ y : ℝ, supY y :=
          mul_le_mul_of_nonneg_left (setIntegral_le_integral hsupY_int (Eventually.of_forall hsupY_nn)) hconst_nn
      _ ≤ (8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ)) * ((1 / 2 : ℝ) * C_con * D) :=
          mul_le_mul_of_nonneg_left hsupY_L1 hconst_nn
      _ ≤ (C_pred / 2) * (Λ' / τ) * D ^ 2 := by
          unfold C_pred
          have hnn : 0 ≤ C_con * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (Λ' / τ) * D ^ 2 := by
            have := C_fl_pos; have := C_con_pos; have := C_fl_acc_pos; positivity
          have heq1 : 8 * Λ' * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (D / τ) * ((1 / 2 : ℝ) * C_con * D) =
              4 * (C_con * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (Λ' / τ) * D ^ 2) := by ring
          have heq2 : 16 * C_con * (2 * (C_fl + 12 * C_con) + C_fl_acc) / 2 * (Λ' / τ) * D ^ 2 =
              8 * (C_con * (2 * (C_fl + 12 * C_con) + C_fl_acc) * (Λ' / τ) * D ^ 2) := by ring
          linarith
  have htot := integral_mono hmain_int (hfH_int.add hfV_int) hpt_tri
  change ∫ p, _ ≤ ∫ p, fH p + fV p at htot
  rw [integral_add hfH_int hfV_int] at htot
  linarith

end SquarePacking
