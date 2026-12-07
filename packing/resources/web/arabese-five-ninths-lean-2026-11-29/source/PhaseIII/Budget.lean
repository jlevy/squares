module

public import PhaseIII.GeometricData

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

noncomputable def errorBudget (S w D η : ℝ) :=
  w/D+D*w^2/S+w/S+(w/S)/η+(w^2/S^2)/η+1/(S^2*η^2)+η*D*w

noncomputable def gradSize := (averagingJet zero_lt_one).size₁
noncomputable def hessSize := (averagingJet zero_lt_one).size₂
noncomputable def modeSlope (p : Mode) := 4*(1+2*coeff p.vector)
noncomputable def modelScale (p : Mode) :=
  2*geomScale + 3700*geomScale^2 + gradSize*geomScale^2 + 2*modeSlope p*gradSize*geomScale +
  (3+2*‖iw⁻¹‖)*hessSize + geomScale + 2*geomScale

theorem budget_components {S w D η : ℝ} (sp : 0<S) (wp : 0<w) (dp : 0<D) (hp : 0<η) :
    let E := errorBudget S w D η
    w/D≤E ∧ D*w^2/S≤E ∧ w/S≤E ∧ (w/S)/η≤E ∧ (w^2/S^2)/η≤E ∧ 1/(S^2*η^2)≤E ∧ η*D*w≤E := by
  intro E
  have a : 0≤w/D := by positivity
  have b : 0≤D*w^2/S := by positivity
  have c : 0≤w/S := by positivity
  have d : 0≤(w/S)/η := by positivity
  have e : 0≤(w^2/S^2)/η := by positivity
  have f : 0≤1/(S^2*η^2) := by positivity
  have g : 0≤η*D*w := by positivity
  dsimp [E,errorBudget]
  refine ⟨?_,?_,?_,?_,?_,?_,?_⟩ <;> linarith only [a,b,c,d,e,f,g]

theorem gradSize_nonneg : 0≤gradSize := integral_nonneg fun z => norm_nonneg ((averagingJet zero_lt_one).gradient z)
theorem hessSize_nonneg : 0≤hessSize := integral_nonneg fun z => norm_nonneg ((averagingJet zero_lt_one).hessian z)
theorem modeSlope_nonneg (p : Mode) : 0≤modeSlope p := by dsimp [modeSlope,coeff]; positivity

private theorem cost_expansion {L : ℝ} {n m : ℕ} (s : ℝ) (Q : Packing L n) (p : Mode) (J : KernelJet) (v : Cell (m+1)→ℝ) :
    balanceCost s Q p J v = waste L n/L+
      (1850*J.size₀)*((∑ i, tilt (Q.tile i)^3)/L)+
      J.size₁*((∑ i, tilt (Q.tile i)^2)/L^2)+
      (2*modeSlope p*J.size₁)*((∑ i, tilt (Q.tile i))/L^2)+
      ((3+2*‖iw⁻¹‖)*J.size₂)*((n:ℝ)/L^3)+
      |p.factor| *(J.size₀*((∑ i, densityCost L s v (Q.tile i))/L^2)+
        (∫ t, ‖J.value t‖*‖t‖)*((s/L)*∑ e : Face m, |(ends 0 v e).1-(ends 0 v e).2|)) := by
  have one (i : Fin n) : tileCost L p J (Q.tile i)=
      (1850*J.size₀)*tilt (Q.tile i)^3+(J.size₁/L)*tilt (Q.tile i)^2+
      (2*modeSlope p*J.size₁/L)*tilt (Q.tile i)+(3+2*‖iw⁻¹‖)*J.size₂/L^2 := by
    dsimp [tileCost,modeSlope]; ring
  simp only [balanceCost,one,Finset.sum_add_distrib,←Finset.mul_sum,Finset.sum_const,Finset.card_univ,Fintype.card_fin,nsmul_eq_mul]
  ring

set_option maxHeartbeats 600000 in
theorem model_cost {L S w D η : ℝ} (data : GeometricData L S w D) (sp : 0<S) (wp : 0<w)
    (dp : 0<D) (hp : 0<η) (sqL : S^2=L) (p : Mode) :
    balanceCost data.s data.Q p (averagingJet hp) data.v ≤ modelScale p*errorBudget S w D η := by
  let A := geomScale
  let E := errorBudget S w D η
  let J := averagingJet hp
  have ap : 0≤A := geom_one.trans' zero_le_one
  have lp : 0<L := sqL ▸ sq_pos_of_pos sp
  have hn := packing_count data.Q lp.le
  have a0 := gradSize_nonneg
  have b0 := hessSize_nonneg
  have p0 := modeSlope_nonneg p
  obtain ⟨e1,e2,e3,e4,e5,e6,e7⟩ := budget_components sp wp dp hp
  have m₀ : J.size₀=1 := (jet_sizes hp).1
  have m₁ : J.size₁=gradSize/η := (jet_sizes hp).2.1.trans (by dsimp [gradSize]; ring)
  have m₂ : J.size₂=hessSize/η^2 := (jet_sizes hp).2.2.trans (by dsimp [hessSize]; ring)
  have loss : waste L data.n/L≤2*A*(w/D) := (div_le_iff₀ lp).mpr (data.loss.trans_eq (by dsimp [A]; ring))
  have c3 : (∑ i, tilt (data.Q.tile i)^3)/L≤2*A^2*(D*w^2/S) := by
    apply (div_le_iff₀ lp).mpr (data.cubic.trans_eq _)
    rw [←sqL]; dsimp [A]; ring
  have c2 : (∑ i, tilt (data.Q.tile i)^2)/L^2≤A^2*(w^2/S^2) := by
    apply (div_le_iff₀ (sq_pos_of_pos lp)).mpr (data.square.trans_eq _)
    rw [←sqL]; dsimp [A]; field_simp
  have c1 : (∑ i, tilt (data.Q.tile i))/L^2≤A*(w/S) := by
    apply (div_le_iff₀ (sq_pos_of_pos lp)).mpr (data.linear.trans_eq _)
    rw [←sqL]; dsimp [A]; field_simp
  have c0 : (data.n:ℝ)/L^3≤1/S^2 := by
    apply (div_le_iff₀ (pow_pos lp 3)).mpr (hn.trans_eq _); rw [←sqL]; field_simp
  have den : (∑ i, densityCost L data.s data.v (data.Q.tile i))/L^2 ≤ A*(w/S) := by
    apply (div_le_iff₀ (sq_pos_of_pos lp)).mpr (data.density.trans_eq _)
    rw [←sqL]; dsimp [A]; field_simp
  let V := data.s/L*(∑ e : Face data.m, |(ends 0 data.v e).1-(ends 0 data.v e).2|)
  have v0 : 0≤V := by dsimp [V]; exact mul_nonneg (div_nonneg data.hs.le lp.le) (Finset.sum_nonneg fun e _ => abs_nonneg _)
  have cV := mul_le_mul (kernel_moment hp).2 data.variation v0 (show 0≤2*η by positivity)
  have factor : |p.factor|≤1 := by cases p <;> norm_num [Mode.factor]
  have costV : |p.factor| *((∑ i, densityCost L data.s data.v (data.Q.tile i))/L^2+(∫ t, ‖J.value t‖*‖t‖)*V)
      ≤A*(w/S)+2*A*(η*D*w) := by
    have Vupper : (∫ t, ‖J.value t‖*‖t‖)*V≤2*A*(η*D*w) := cV.trans_eq (by dsimp [A]; ring)
    exact (mul_le_mul_of_nonneg_left (add_le_add den Vupper) (abs_nonneg _)).trans (mul_le_of_le_one_left (by positivity) factor)
  rw [cost_expansion,m₀,m₁,m₂]; simp only [mul_one,one_mul]
  have b₃ := mul_le_mul_of_nonneg_left c3 (by norm_num : 0≤(1850:ℝ))
  have b₂ := mul_le_mul_of_nonneg_left c2 (div_nonneg a0 hp.le)
  have b₁ := mul_le_mul_of_nonneg_left c1 (show 0≤2*modeSlope p*(gradSize/η) by positivity)
  have h0 : 0≤3+2*‖iw⁻¹‖ := by positivity
  have b₀ := mul_le_mul_of_nonneg_left c0 (mul_nonneg h0 (div_nonneg b0 (sq_nonneg η)))
  have sum := add_le_add (add_le_add (add_le_add (add_le_add (add_le_add loss b₃) b₂) b₁) b₀) costV
  apply sum.trans
  change _ ≤ modelScale p*E
  calc
    _ = (2*A)*(w/D)+(3700*A^2)*(D*w^2/S)+(gradSize*A^2)*((w^2/S^2)/η)+
      (2*modeSlope p*gradSize*A)*((w/S)/η)+((3+2*‖iw⁻¹‖)*hessSize)*(1/(S^2*η^2))+A*(w/S)+(2*A)*(η*D*w) := by ring
    _ ≤ (2*A)*E+(3700*A^2)*E+(gradSize*A^2)*E+(2*modeSlope p*gradSize*A)*E+
      ((3+2*‖iw⁻¹‖)*hessSize)*E+A*E+(2*A)*E := by
        gcongr
    _ = _ := by dsimp [A,modelScale]; ring

end PackingPhaseIII
