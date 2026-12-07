module

public import PhaseIII.WeakTile

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

structure KernelJet where
  value : ℂ → ℂ
  gradient : ℂ → ℂ →L[ℝ] ℂ
  hessian : ℂ → ℂ →L[ℝ] (ℂ →L[ℝ] ℂ)
  diff : ∀ z, HasFDerivAt value (gradient z) z
  diff₂ : ∀ z, HasFDerivAt gradient (hessian z) z
  cont₂ : Continuous hessian
  int₀ : Integrable value
  int₁ : Integrable (fun z => ‖gradient z‖)
  int₂ : Integrable (fun z => ‖hessian z‖)

namespace KernelJet

theorem cont (J : KernelJet) : Continuous J.value :=
  continuous_iff_continuousAt.mpr (fun z => (J.diff z).continuousAt)
theorem cont₁ (J : KernelJet) : Continuous J.gradient :=
  continuous_iff_continuousAt.mpr (fun z => (J.diff₂ z).continuousAt)
noncomputable def size₀ (J : KernelJet) := ∫ z, ‖J.value z‖
noncomputable def size₁ (J : KernelJet) := ∫ z, ‖J.gradient z‖
noncomputable def size₂ (J : KernelJet) := ∫ z, ‖J.hessian z‖

end KernelJet

noncomputable def measuredTile (L : ℝ) (p : Mode) (J : KernelJet) (q : Tile) (Z : ℂ) :=
  ∫ x in q.inside, p.carrier x*J.value (Z-x/(L:ℂ))
noncomputable def model₀ (p : Mode) (q : Tile) := p.phase q*((-p.factor*tilt q^2:ℝ):ℂ)
noncomputable def model₁ (p : Mode) (q : Tile) (b : Bool) := p.phase q*p.first b
noncomputable def spreadModel (L : ℝ) (p : Mode) (J : KernelJet) (q : Tile) (Z : ℂ) :=
  model₀ p q*tileAverage L q J.value Z -
  (model₁ p q true*tileAverage L q (kernelSlope J.gradient true) Z +
   model₁ p q false*tileAverage L q (kernelSlope J.gradient false) Z)/(L:ℂ)

noncomputable def tileCost (L : ℝ) (p : Mode) (J : KernelJet) (q : Tile) :=
  1850*tilt q^3*J.size₀+tilt q^2*(J.size₁/L) +
  L⁻¹*(2*(4*(1+2*coeff p.vector)*tilt q*J.size₁+(1+‖iw⁻¹‖)*(J.size₂/L))) +
  (1/L)^2*J.size₂

/-- The complete physical tile measurement, with all three character
symbols and with the leading terms already spread over tile interiors. -/
theorem spread_tile_balance {L : ℝ} (hL : 0<L) (p : Mode) (J : KernelJet) (q : Tile) (small : tilt q≤1/16) :
    MassBound (fun Z => measuredTile L p J q Z-spreadModel L p J q Z) (tileCost L p J q) := by
  let U := fun Z => Z-q.center/(L:ℂ)
  have d1 : 0≤J.size₁ := integral_nonneg (fun z => norm_nonneg (J.gradient z))
  have d2 : 0≤J.size₂ := integral_nonneg (fun z => norm_nonneg (J.hessian z))
  have d0 : 0≤J.size₀ := integral_nonneg (fun z => norm_nonneg (J.value z))
  have mod0 : ‖model₀ p q‖≤tilt q^2 := by
    rw [model₀,norm_mul,mode_phase_norm,one_mul,Complex.norm_real,Real.norm_eq_abs,abs_mul,abs_neg]
    cases p <;> norm_num [Mode.factor,abs_of_nonneg (sq_nonneg (tilt q))] <;> nlinarith [sq_nonneg (tilt q)]
  have m₀ := replace_point hL q J.value J.cont J.int₀ d1 (translated_first _ _ J.diff J.cont₁ J.int₁) (mass0 q p) (model₀ p q)
  have M₀ := m₀.weaken (add_le_add (mul_le_mul_of_nonneg_right (mass_symbol p q small) d0)
    (mul_le_mul_of_nonneg_right mod0 (div_nonneg d1 hL.le)))
  let H := fun b Z => mass1 q p b*kernelSlope J.gradient b (U Z)-model₁ p q b*tileAverage L q (kernelSlope J.gradient b) Z
  let C := 4*(1+2*coeff p.vector)*tilt q*J.size₁+(1+‖iw⁻¹‖)*(J.size₂/L)
  have M₁ (b : Bool) : MassBound (H b) C := by
    have v := slope_integrable _ J.cont₁ J.int₁ b
    have orig := replace_point hL q (kernelSlope J.gradient b) (J.cont₁.clm_apply continuous_const) v.1 d2
      (derivative_translation _ _ J.diff₂ J.cont₂ J.int₂ b) (mass1 q p b) (model₁ p q b)
    have fnorm : ‖model₁ p q b‖≤1+‖iw⁻¹‖ := by
      rw [model₁,norm_mul,mode_phase_norm,one_mul]
      cases p <;> cases b <;> simp [Mode.first] <;> positivity
    apply orig.weaken
    refine add_le_add (mul_le_mul (first_symbol p b q) v.2 (integral_nonneg fun _ => norm_nonneg _) ?_)
      (mul_le_mul_of_nonneg_right fnorm (div_nonneg d2 hL.le))
    dsimp [coeff]; have := tilt_nonneg q; positivity
  have rem := tile_remainder_L1 hL (show (0:ℝ)<1 by norm_num) _ _ _ J.diff J.diff₂ J.cont₂ J.int₀ J.int₁ J.int₂ p.carrier p.carrier_cont
    (fun x => (mode_carrier_norm p x).le) q
  have R : MassBound (tileRemainder L 1 J.value J.gradient p.carrier q) ((1/L)^2*J.size₂) :=
    ⟨rem.1,by simpa [KernelJet.size₂] using rem.2⟩
  have bound := (M₀.add (((M₁ true).add (M₁ false)).scale (-(L:ℂ)⁻¹))).add R
  convert bound using 1
  · funext Z
    rw [measuredTile,weak_tile _ _ _ _ _ J.cont]
    dsimp [spreadModel,H,U,kernelSlope,axisVector]
    ring
  · simp only [tileCost,norm_neg,norm_inv,Complex.norm_real,Real.norm_eq_abs,abs_of_pos hL]
    dsimp [C,KernelJet.size₀]; simp only [norm_inv]; ring

noncomputable def fullMeasurement (L : ℝ) (p : Mode) (J : KernelJet) (Z : ℂ) :=
  ∫ x in container L, p.carrier x*J.value (Z-x/(L:ℂ))

private theorem measurement_integrable (L : ℝ) (p : Mode) (J : KernelJet) (S : Set ℂ) (finite : volume S≠⊤) :
    Integrable (fun Z => ∫ x in S, p.carrier x*J.value (Z-x/(L:ℂ))) := by
  let ν := volume.restrict S
  letI : IsFiniteMeasure ν := isFiniteMeasure_restrict.mpr finite
  let f := fun w : ℂ × ℂ => p.carrier w.2*J.value (w.1-w.2/(L:ℂ))
  have c : Continuous f := (p.carrier_cont.comp continuous_snd).mul (J.cont.comp (by fun_prop))
  have mass (x : ℂ) : (∫ Z, ‖f (Z,x)‖)=J.size₀ := by
    simp only [f,norm_mul,mode_carrier_norm,one_mul]
    exact integral_sub_right_eq_self (fun z : ℂ => ‖J.value z‖) (x/(L:ℂ))
  have prod : Integrable f (volume.prod ν) := by
    apply (integrable_prod_iff' c.aestronglyMeasurable).mpr
    refine ⟨Filter.Eventually.of_forall fun x => (J.int₀.comp_sub_right (x/(L:ℂ))).const_mul (p.carrier x),?_⟩
    simp_rw [mass]; exact integrable_const _
  exact prod.integral_prod_left

/-- Global weak balance at every admissible packing, for each of the
three modes. The error is physical void plus explicit tile moments. -/
theorem packing_balance {L : ℝ} (hL : 0<L) {n : ℕ} (P : Packing L n) (p : Mode) (J : KernelJet)
    (support : HasCompactSupport J.value) (mass : J.size₀=1) (small : ∀ i, tilt (P.tile i)≤1/16) :
    MassBound (fun Z => ((L:ℂ)⁻¹)*(fullMeasurement L p J Z-∑ i, spreadModel L p J (P.tile i) Z))
      (L⁻¹*(waste L n+∑ i, tileCost L p J (P.tile i))) := by
  have eq (i : Fin n) (Z : ℂ) : measuredTile L p J (P.tile i) Z =
      ∫ x in (P.tile i).closed, p.carrier x*J.value (Z-x/(L:ℂ)) :=
    setIntegral_congr_set (interior_ae_closed _)
  have void := smoothed_void P hL.le J.value p.carrier J.cont support mass p.carrier_cont (fun x => (mode_carrier_norm p x).le)
  have V : MassBound (fun Z => fullMeasurement L p J Z-∑ i, measuredTile L p J (P.tile i) Z) (waste L n) := by
    refine ⟨(measurement_integrable _ _ _ _ (by rw [container_area]; finiteness)).sub (integrable_finset_sum _ fun i _ =>
      measurement_integrable _ _ _ _ (by rw [interior_area]; simp)),?_⟩
    simpa only [fullMeasurement,eq] using void
  have con := (V.add (MassBound.sum (fun i => spread_tile_balance hL p J (P.tile i) (small i)))).scale ((L:ℂ)⁻¹)
  convert con using 1
  · funext Z
    simp only [Finset.sum_sub_distrib]
    ring
  · simp only [norm_inv,Complex.norm_real,Real.norm_eq_abs,abs_of_pos hL]

end PackingPhaseIII
