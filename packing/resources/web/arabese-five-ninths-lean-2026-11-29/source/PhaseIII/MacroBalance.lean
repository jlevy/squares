module

public import PhaseIII.DensitySignal

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

noncomputable def occupiedMode {L : ℝ} {n : ℕ} (P : Packing L n) (p : Mode) (K : ℂ→ℂ) :=
  smooth K (tileSignal P p.phase)

noncomputable def firstTerm {L : ℝ} {n : ℕ} (P : Packing L n) (p : Mode) (J : KernelJet) (Z : ℂ) :=
  p.first true*occupiedMode P p (kernelSlope J.gradient true) Z +
  p.first false*occupiedMode P p (kernelSlope J.gradient false) Z

theorem spread_eq_smooth {L : ℝ} (hL : 0<L) {n : ℕ} (Q : Packing L n) (p : Mode) (J : KernelJet) (Z : ℂ) :
    (L:ℂ)⁻¹*(∑ i, spreadModel L p J (Q.tile i) Z) =
      -(p.factor:ℂ)*smooth J.value (tileSignal Q (energyPhase L p)) Z-firstTerm Q p J Z := by
  unfold firstTerm occupiedMode
  rw [smooth_signal Q hL _ J.int₀,smooth_signal Q hL _ (slope_integrable _ J.cont₁ J.int₁ true).1,
    smooth_signal Q hL _ (slope_integrable _ J.cont₁ J.int₁ false).1]
  simp only [←mul_assoc,Finset.mul_sum,←Finset.sum_sub_distrib,←Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro i _
  dsimp [spreadModel,model₀,model₁,energyPhase]
  push_cast
  have nz : (L:ℂ)≠0 := Complex.ofReal_ne_zero.mpr hL.ne'
  field_simp

noncomputable def balanceCost {L : ℝ} {n m : ℕ} (s : ℝ) (Q : Packing L n) (p : Mode) (J : KernelJet) (v : Cell (m+1)→ℝ) :=
  L⁻¹*(waste L n+∑ i, tileCost L p J (Q.tile i))+
  |p.factor| *(J.size₀*((L^2)⁻¹*∑ i, densityCost L s v (Q.tile i))+
    (∫ t, ‖J.value t‖*‖t‖)*((s/L)*∑ e : Face m, |(ends 0 v e).1-(ends 0 v e).2|))

/-- The three physical macroscopic balances after *all* tile substitutions.
Both full-container forcing and the smoothed occupied field are the actual
geometric integrals, and the coefficient is evaluated at the observation point. -/
theorem macro_balance {L s : ℝ} (hL : 0<L) (hs : 0<s) {n m : ℕ} (Q : Packing L n) (p : Mode)
    (J : KernelJet) (v : Cell (m+1)→ℝ) (support : HasCompactSupport J.value) (mass : J.size₀=1)
    (small : ∀ i, tilt (Q.tile i)≤1/16) (moment : Integrable fun t => ‖J.value t‖*‖t‖) :
    MassBound (fun Z => (L:ℂ)⁻¹*fullMeasurement L p J Z +
       (p.factor:ℂ)*(field (s/L) v Z:ℂ)*occupiedMode Q p J.value Z+firstTerm Q p J Z)
      (balanceCost s Q p J v) := by
  have H := packing_balance hL Q p J support mass small
  have E := (smooth_energy hL hs Q p v J.value J.cont.measurable J.int₀ moment).scale (-(p.factor:ℂ))
  have add := H.add E
  convert add using 1
  · funext Z
    rw [mul_sub,spread_eq_smooth hL Q]
    unfold occupiedMode
    ring
  · simp only [balanceCost,norm_neg,Complex.norm_real,Real.norm_eq_abs,KernelJet.size₀]

end PackingPhaseIII
