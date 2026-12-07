module

public import PhaseIII.WallField
public import PhaseIII.RowPower

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

noncomputable def completeMode {L : ℝ} {n : ℕ} (Q : Packing L n) (η : ℝ) (b : Bool) (Z : ℂ) :=
  occupiedMode Q (axisMode b) (productK η) Z + wallField L η b Z
noncomputable def completeSlope {L η : ℝ} (hη : 0<η) {n : ℕ} (Q : Packing L n) (b : Bool) (Z : ℂ) :=
  occupiedMode Q (axisMode b) (kernelSlope (averagingJet hη).gradient b) Z + axialFlux L η b Z
noncomputable def axialResidual {L η : ℝ} (hη : 0<η) {n : ℕ} (Q : Packing L n) (β : ℂ→ℝ) (b : Bool) (Z : ℂ) :=
  completeSlope hη Q b Z + (Real.pi*β Z:ℝ)*I*completeMode Q η b Z
noncomputable def mixedResidual {L : ℝ} {n : ℕ} (Q : Packing L n) (β : ℂ→ℝ) (η : ℝ) (Z : ℂ) :=
  (β Z:ℂ)*occupiedMode Q .diagonal (productK η) Z

theorem signed_derivative {L η : ℝ} (hL : 0<L) (hη : 0<η) {n : ℕ} (Q : Packing L n) (b : Bool) (x y : ℝ) :
    HasDerivAt (fun r => completeMode Q η b (slicePoint b r y)) (completeSlope hη Q b (slicePoint b x y)) x := by
  have h := smooth_slice_derivative (averagingJet hη) (tileSignal Q (axisMode b).phase) (signal_measurable _ _)
    (signal_integrable Q hL _) (productK_support hη) b y x
  have f := exterior_derivative (-η) (frequencyL L) (kernel1 η) (kernel1_diff η).continuous x y
  have eq (r : ℝ) : coord b (slicePoint b r y)=r ∧ coord (!b) (slicePoint b r y)=y := by
    cases b <;> simp [slicePoint_coordinates,coord]
  simpa only [Pi.add_def, show (averagingJet hη).value = productK η from rfl, completeMode,completeSlope,occupiedMode,wallField,axialFlux,(eq _).1,(eq _).2] using h.add f

theorem kernel_real {η : ℝ} (hη : 0<η) (Z : ℂ) :
    productK η Z=((‖productK η Z‖:ℝ):ℂ) := by
  have nn (x : ℝ) : 0≤η⁻¹*profile (η⁻¹*x) := kernel1_nonnegative hη x
  simp only [productK,norm_mul,kernel1,Complex.norm_real,Real.norm_eq_abs,abs_of_nonneg (nn _),Complex.ofReal_mul]
  simp [abs_of_nonneg (profile_positive _),abs_of_pos hη]

theorem occupied_eq_phase {L η : ℝ} (hL : 0<L) (hη : 0<η) {n : ℕ} (Q : Packing L n) (p : Mode) (Z : ℂ) :
    occupiedMode Q p (productK η) Z=smoothedPhase Q (fun z => ‖productK η z‖) p.phase Z := by
  rw [occupiedMode,smooth_signal Q hL (productK η) (averagingJet hη).int₀,smoothedPhase,moment,Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro i _
  unfold localWeight tileAverage
  simp only [Complex.ofReal_mul,Complex.ofReal_inv,physical_div,←integral_complex_ofReal]
  rw [show (∫ x in (Q.tile i).inside, productK η (Z-x/(L:ℂ))) =
      ∫ x in (Q.tile i).inside, (‖productK η (Z-x/(L:ℂ))‖:ℂ) from
        integral_congr_ae (Filter.Eventually.of_forall fun _ => kernel_real hη _)]
  ring

theorem occupied_unit {L η : ℝ} (hL : 0<L) (hη : 0<η) {n : ℕ} (Q : Packing L n) (p : Mode) (Z : ℂ) :
    ‖occupiedMode Q p (productK η) Z‖≤1 := by
  rw [occupied_eq_phase hL hη]
  exact smoothedPhase_unit Q hL _ (averagingJet hη).int₀.norm (fun _ => norm_nonneg _) (productK_mass hη) _ (mode_phase_norm _) _

theorem complete_bound {L η : ℝ} (hL : 0<L) (hη : 0<η) {n : ℕ} (Q : Packing L n) (b : Bool) (Z : ℂ) :
    ‖completeMode Q η b Z‖≤4 :=
  (norm_add_le _ _).trans ((add_le_add (occupied_unit hL hη Q _ _) (exterior_norm hη (frequencyL_imag L) _ _)).trans_eq (by norm_num))

theorem complete_endpoints {L η : ℝ} (hL : 0<L) (hη : 0<η) (hs : η≤1) {n : ℕ} (Q : Packing L n) (b : Bool) {y : ℝ}
    (y₀ : η≤y) (y₁ : y≤1-η) :
    completeMode Q η b (slicePoint b (-1) y)=1 ∧ completeMode Q η b (slicePoint b 2 y)=cexp (frequencyL L) := by
  have eq (x) : coord b (slicePoint b x y)=x ∧ coord (!b) (slicePoint b x y)=y := by
    cases b <;> simp [slicePoint_coordinates,coord]
  simp only [completeMode,wallField,(eq _).1,(eq _).2,occupied_far Q hL hη _ b (-1) y (.inl (by linarith)),
    occupied_far Q hL hη _ b 2 y (.inr (by linarith)),zero_add,
    (exterior_traces hη (frequencyL L) (-1) y).2.1 (by linarith),
    (exterior_traces hη (frequencyL L) 2 y).2.2 (by linarith),window_interior hη y₀ y₁,mul_one,and_self]

theorem interior_coherence {L η : ℝ} (hL : 0<L) (hη : 0<η) {n : ℕ} (Q : Packing L n) {Z : ℂ}
    (x₀ : η≤Z.re) (x₁ : Z.re≤1-η) (y₀ : η≤Z.im) (y₁ : Z.im≤1-η) :
    1-‖occupiedMode Q .diagonal (productK η) Z‖ ≤
      2*(1-‖completeMode Q η true Z‖)+2*(1-‖completeMode Q η false Z‖) := by
  have H := physical_coherence Q hL _ (averagingJet hη).int₀.norm (fun z => norm_nonneg _) (productK_mass hη) Z
  have eqH := funext fun q => (mode_phase_eq q).1
  have eqV := funext fun q => (mode_phase_eq q).2.1
  have eqD := funext fun q => (mode_phase_eq q).2.2
  simp only [completeMode,wallField,coord,axisMode,Bool.not_true,Bool.not_false,Bool.false_eq_true,ite_false,ite_true,
    (exterior_traces hη _ _ _).1 x₀ x₁,(exterior_traces hη _ _ _).1 y₀ y₁,add_zero,occupied_eq_phase hL hη,eqH,eqV,eqD]
  exact H

/-- Both full axial residuals, including the flux of the *actual* walls. -/
theorem axial_residual {L s η : ℝ} (hL : 0<L) (hs : 0<s) (hη : 0<η) {n m : ℕ} (Q : Packing L n)
    (v : Cell (m+1)→ℝ) (side : ((m+1:ℕ):ℝ)*s=L) (small : ∀ i, tilt (Q.tile i)≤1/16) (b : Bool) :
    MassBound (axialResidual hη Q (field (s/L) v) b)
      (‖iw‖*balanceCost s Q (axisMode b) (averagingJet hη) v +
       (2*(∫ t, ‖kernelD η t‖)+(∫ t, ‖kernelDD η t‖))/‖frequencyL L‖ +
       ‖iw/2‖*(12*η*((s/L)*∑ e : Face m, |(ends 0 v e).1-(ends 0 v e).2|))) := by
  let J := averagingJet hη
  have mb := (macro_balance hL hs Q (axisMode b) J v (productK_support hη) (productK_mass hη) small (kernel_moment hη).1).scale iw
  have force := (axial_forcing hL hη b).neg
  have ss : ((m+1:ℕ):ℝ)*(s/L)=1 := by rw [←mul_div_assoc,side,div_self hL.ne']
  have ext := (wall_product (div_pos hs hL) ss hη v b (L:=L)).scale (iw/2)
  convert (mb.add force).add ext using 1
  funext Z
  have first : firstTerm Q (axisMode b) J Z=iw⁻¹*occupiedMode Q (axisMode b) (kernelSlope J.gradient b) Z := by cases b <;> simp [firstTerm,axisMode,Mode.first]
  have fac : (axisMode b).factor=1/2 := by cases b <;> rfl
  simp only [first,fac,Complex.ofReal_div,Complex.ofReal_one,Complex.ofReal_ofNat,axialResidual,completeMode,completeSlope]
  change _ + _ * I * (_ + _) = _ 
  have e : iw=(2:ℂ)*Real.pi*I := by simp [iw,freq]
  simp only [J,show (averagingJet hη).value=productK η from rfl]
  push_cast
  field_simp [iw_ne]
  rw [e]
  ring

theorem mixed_residual {L s η : ℝ} (hL : 0<L) (hs : 0<s) (hη : 0<η) {n m : ℕ} (Q : Packing L n)
    (v : Cell (m+1)→ℝ) (small : ∀ i, tilt (Q.tile i)≤1/16) :
    MassBound (mixedResidual Q (field (s/L) v) η)
      (balanceCost s Q .diagonal (averagingJet hη) v + L*((2+(∫ t, ‖kernelD η t‖))/‖frequencyL L‖)^2) := by
  have mb := macro_balance hL hs Q .diagonal (averagingJet hη) v (productK_support hη) (productK_mass hη) small (kernel_moment hη).1
  have H := mb.add (diagonal_forcing hL hη).neg
  convert H using 1
  funext Z
  simp [mixedResidual,firstTerm,Mode.first,Mode.factor,averagingJet,compactJet]

end PackingPhaseIII
