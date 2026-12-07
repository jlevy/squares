module

public import PhaseIII.Budget

@[expose] public section

open Complex Set MeasureTheory PackingAudit
open scoped BigOperators

namespace PackingPhaseIII

noncomputable def profileSize₁ := ∫ x, ‖profileD x‖
noncomputable def profileSize₂ := ∫ x, ‖profileDD x‖
noncomputable def allModels := ∑ p : Mode, modelScale p
noncomputable def residualScale :=
  (1+‖iw‖)*allModels+(2*profileSize₁+profileSize₂)+(2+profileSize₁)^2+12*‖iw/2‖*geomScale
noncomputable def rowScale := (4*geomScale)^2
noncomputable def finalScale :=
  4*(residualScale+4*Real.pi*(2*rowScale+residualScale+64*rowScale*residualScale))+1

theorem modelScale_nonneg (p : Mode) : 0≤modelScale p := by
  have := geom_one.trans' zero_le_one
  have := gradSize_nonneg
  have := hessSize_nonneg
  have := modeSlope_nonneg p
  dsimp [modelScale]; positivity
theorem allModels_nonneg : 0≤allModels := Finset.sum_nonneg fun i _ => modelScale_nonneg i
theorem profileSize₁_nonneg : 0≤profileSize₁ := integral_nonneg fun x => norm_nonneg (profileD x)
theorem profileSize₂_nonneg : 0≤profileSize₂ := integral_nonneg fun x => norm_nonneg (profileDD x)
theorem residualScale_nonneg : 0≤residualScale := by
  have := allModels_nonneg; have := profileSize₁_nonneg; have := profileSize₂_nonneg; have := geom_one.trans' zero_le_one
  dsimp [residualScale]; positivity
theorem finalScale_pos : 0<finalScale := by
  have := residualScale_nonneg; have : 0≤rowScale := sq_nonneg _
  dsimp [finalScale]; positivity

private theorem frequency_ge {L : ℝ} (lp : 0<L) : L≤‖frequencyL L‖ := by
  rw [frequencyL_norm lp]; exact le_mul_of_one_le_left lp.le (by dsimp [freq]; linarith [Real.two_le_pi])

private theorem wall_scales {L S η : ℝ} (lp : 0<L) (hp : 0<η) (η₁ : η≤1) (sqL : S^2=L) :
    (2*(∫ x, ‖kernelD η x‖)+(∫ x, ‖kernelDD η x‖))/‖frequencyL L‖ ≤ (2*profileSize₁+profileSize₂)*(1/(S^2*η^2)) ∧
    L*((2+(∫ x, ‖kernelD η x‖))/‖frequencyL L‖)^2 ≤ (2+profileSize₁)^2*(1/(S^2*η^2)) := by
  obtain ⟨_,_,_,_,d,dd⟩ := oneD_sizes hp
  change (∫ x, ‖kernelD η x‖)=η⁻¹*profileSize₁ at d
  change (∫ x, ‖kernelDD η x‖)=η⁻¹^2*profileSize₂ at dd
  rw [d,dd,sqL]
  have large := frequency_ge lp
  have plus := profileSize₁_nonneg
  have plus' := profileSize₂_nonneg
  constructor
  · apply (div_le_div_of_nonneg_left (by positivity) lp large).trans
    apply (div_le_iff₀ lp).mpr
    field_simp
    nlinarith only [mul_le_mul_of_nonneg_left η₁ plus]
  · have h : (2+η⁻¹*profileSize₁)/‖frequencyL L‖≤(2+profileSize₁)/(L*η) := by
      apply (div_le_div_of_nonneg_left (by positivity) lp large).trans
      apply (div_le_div_iff₀ lp (mul_pos lp hp)).mpr
      field_simp
      linarith only [η₁]
    have bound := mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (by positivity : 0≤(2+η⁻¹*profileSize₁)/‖frequencyL L‖) h 2) lp.le
    exact bound.trans_eq (by field_simp)

theorem resolved_fields {L S w D η : ℝ} (data : GeometricData L S w D) (sp : 0<S) (wp : 0<w) (dp : 0<D)
    (hp : 0<η) (η₁ : η≤1) (sqL : S^2=L) :
    let β := field (data.s/L) data.v
    let H := residualScale*errorBudget S w D η
    (∀ b, MassBound (axialResidual hp data.Q β b) H) ∧ MassBound (mixedResidual data.Q β η) H := by
  intro β H
  let E := errorBudget S w D η
  have lp : 0<L := sqL ▸ sq_pos_of_pos sp
  obtain ⟨e1,_,_,_,_,e6,e7⟩ := budget_components sp wp dp hp
  have E0 : 0≤E := (div_nonneg wp.le dp.le).trans e1
  have core (p) : balanceCost data.s data.Q p (averagingJet hp) data.v≤allModels*E :=
    (model_cost data sp wp dp hp sqL p).trans (mul_le_mul_of_nonneg_right
      (Finset.single_le_sum (s:=Finset.univ) (f:=modelScale) (fun i _ => modelScale_nonneg i) (Finset.mem_univ p)) E0)
  have c := wall_scales lp hp η₁ sqL
  have g0 := geom_one.trans' zero_le_one
  have d0 := profileSize₁_nonneg; have dd0 := profileSize₂_nonneg
  have c1 := c.1.trans (mul_le_mul_of_nonneg_left e6 (show 0≤2*profileSize₁+profileSize₂ by positivity))
  have c2 := c.2.trans (mul_le_mul_of_nonneg_left e6 (sq_nonneg _))
  have tv := data.variation
  have last := (mul_le_mul_of_nonneg_left tv (show 0≤12*η by positivity)).trans_eq
    (show 12*η*(geomScale*D*w)=(12*geomScale)*(η*D*w) by ring)
  have cw := last.trans (mul_le_mul_of_nonneg_left e7 (by positivity : 0≤12*geomScale))
  have extra1 : 0≤(2+profileSize₁)^2*E := by positivity
  have extra2 : 0≤12*‖iw/2‖*geomScale*E := by positivity
  have extra3 : 0≤allModels*E := mul_nonneg allModels_nonneg E0
  have extra4 : 0≤(2*profileSize₁+profileSize₂)*E := by positivity
  constructor
  · intro b
    apply (axial_residual lp data.hs hp data.Q data.v data.side data.small b).weaken
    have add := add_le_add (add_le_add (mul_le_mul_of_nonneg_left (core (axisMode b)) (norm_nonneg iw)) c1)
      (mul_le_mul_of_nonneg_left cw (norm_nonneg (iw/2)))
    apply add.trans
    change _≤residualScale*E
    dsimp only [residualScale]; nlinarith only [extra1,extra3]
  · apply (mixed_residual lp data.hs hp data.Q data.v data.small).weaken
    apply (add_le_add (core .diagonal) c2).trans
    change _≤residualScale*E
    have x := mul_nonneg (norm_nonneg iw) extra3
    dsimp only [residualScale]; nlinarith only [extra2,extra4,x]

/-- The selected-row obstruction with a fixed constant and the complete
scale-dependent error, for the unrestricted original packing. -/
theorem geometric_obstruction {L S w D η : ℝ} {n : ℕ} (P : Packing L n) (hL : 1≤L) (hS : 1≤S) (hw : 1≤w)
    (hD : 1≤D) (hp : 0<η) (hη : η≤1/4) (sqL : S^2=L) (w0 : waste L n≤S*w) (d0 : 2*D/S≤1/16) :
    ‖cexp (frequencyL L)-1‖≤finalScale*(w^2*(errorBudget S w D η+η)) := by
  obtain ⟨d⟩ := geometric_data P hL hS hw hD sqL w0 d0
  have lp : 0<L := by linarith
  have sp : 0<S := by linarith
  have wp : 0<w := by linarith
  have dp : 0<D := by linarith
  have w2 : 1≤w^2 := by nlinarith only [hw,sq_nonneg (w-1)]
  have r := resolved_fields d sp wp dp hp (by linarith) sqL
  have side : ((d.m+1:ℕ):ℝ)*(d.s/L)=1 := by rw [←mul_div_assoc,d.side,div_self lp.ne']
  have H := selected_rows lp hp hη (div_pos d.hs lp) d.Q d.v side (sq_nonneg _) d.G d.measurable d.middle d.large
    d.nonneg d.good (r.1 true) (r.1 false) r.2
  let E := errorBudget S w D η
  let Z := w^2*(E+η)
  have e0 : 0≤E := (div_nonneg wp.le dp.le).trans (budget_components sp wp dp hp).1
  have zs : 0≤Z := mul_nonneg (sq_nonneg _) (add_nonneg e0 hp.le)
  have one : E≤Z := (le_add_of_nonneg_right hp.le).trans (le_mul_of_one_le_left (add_nonneg e0 hp.le) w2)
  have two : η*w^2≤Z := by dsimp [Z]; nlinarith only [mul_nonneg (sq_nonneg w) e0]
  have three : w^2*E≤Z := by dsimp [Z]; nlinarith only [mul_nonneg (sq_nonneg w) hp.le]
  have rs := residualScale_nonneg
  have rt : 0≤rowScale := sq_nonneg _
  have q (a : ℝ) (pa : 0≤a) : a*E≤a*Z := mul_le_mul_of_nonneg_left one pa
  have hq := q residualScale rs
  have ht := mul_le_mul_of_nonneg_left two (show 0≤4*Real.pi*2*rowScale by positivity)
  have hthree := mul_le_mul_of_nonneg_left three (show 0≤4*Real.pi*64*rowScale*residualScale by positivity)
  have hc := mul_le_mul_of_nonneg_left hq (show 0≤4*Real.pi by positivity)
  have cap : (4*geomScale*w)^2=rowScale*w^2 := by dsimp [rowScale]; ring
  rw [cap] at H
  change ‖cexp (frequencyL L)-1‖/4≤residualScale*E+4*Real.pi*(2*η*(rowScale*w^2)+residualScale*E+
    16*(rowScale*w^2)*(3*(residualScale*E)+residualScale*E)) at H
  change _≤finalScale*Z
  dsimp only [finalScale]
  nlinarith only [H,hq,ht,hthree,hc,zs]

end PackingPhaseIII
