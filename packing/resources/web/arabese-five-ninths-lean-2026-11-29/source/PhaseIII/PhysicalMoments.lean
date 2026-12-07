module

public import PhaseIII.Density
public import PhaseIII.Dilation
public import PhaseIII.Moments

@[expose] public section

open Complex MeasureTheory Set PackingAudit
open scoped BigOperators

namespace PackingPhaseIII

/-- Mass a translated macroscopic kernel puts in one physical tile. -/
noncomputable def localWeight (L : ℝ) (K : ℂ→ℝ) (Z : ℂ) (q : Tile) :=
  (L^2)⁻¹ * ∫ x in q.inside, K (Z-L⁻¹ • x)

theorem localWeight_pos {L : ℝ} {K : ℂ→ℝ} (hK : ∀ x, 0≤K x) (Z : ℂ) (q : Tile) :
    0≤localWeight L K Z q := mul_nonneg (inv_nonneg.mpr (sq_nonneg _)) (integral_nonneg (fun x => hK _))

theorem weight_subprob {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 0<L) (K : ℂ→ℝ) (iK : Integrable K)
    (nonneg : ∀ x, 0≤K x) (mass : ∫ x, K x=1) (Z : ℂ) : (∑ i, localWeight L K Z (P.tile i))≤1 := by
  let f := fun x : ℂ => K (Z-x)
  have hf : Integrable f := iK.comp_sub_left Z
  have sum := integral_iUnion_fintype (fun i => measurable_interior (P.tile i))
    (fun i j h => P.separate i j h) (fun _ => (hf.comp_smul (inv_ne_zero hL.ne')).integrableOn)
  have total : (∫ x, f (L⁻¹ • x))=L^2 := by
    rw [Measure.integral_comp_smul (volume : Measure ℂ) f,Complex.finrank_real_complex,inv_pow,inv_inv,
      abs_of_nonneg (sq_nonneg _),smul_eq_mul,show (∫ x, f x)=1 from (integral_sub_left_eq_self K volume Z).trans mass,mul_one]
  have bound := setIntegral_le_integral (hf.comp_smul (inv_ne_zero hL.ne'))
    (Filter.Eventually.of_forall (fun x => nonneg (Z-L⁻¹ • x))) (s:=⋃ i, (P.tile i).inside)
  simp only [localWeight,← Finset.mul_sum]
  rw [←sum]
  have h := mul_le_mul_of_nonneg_left (bound.trans_eq total) (inv_nonneg.mpr (sq_nonneg L))
  simpa only [inv_mul_cancel₀ (pow_ne_zero 2 hL.ne')] using h

/-- The two recentered axial characters of a physical tile. -/
noncomputable def xPhase (q : Tile) := character (2*Real.pi*(q.center.re+1/2))
noncomputable def yPhase (q : Tile) := character (2*Real.pi*(q.center.im+1/2))

noncomputable def smoothedPhase {L : ℝ} {n : ℕ} (P : Packing L n) (K : ℂ→ℝ) (p : Tile→ℂ) (Z : ℂ) :=
  moment (fun i => localWeight L K Z (P.tile i)) (fun i => p (P.tile i))

/-- At every kernel center the axial and product moments of the actual
packing satisfy the modulus inequality with the *same* tile-area law. -/
theorem physical_coherence {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 0<L) (K : ℂ→ℝ) (iK : Integrable K)
    (pos : ∀ x, 0≤K x) (mass : ∫ x, K x=1) (Z : ℂ) :
    1-‖smoothedPhase P K (fun q => xPhase q*yPhase q) Z‖ ≤
    2*(1-‖smoothedPhase P K xPhase Z‖)+2*(1-‖smoothedPhase P K yPhase Z‖) :=
  common_weights _ _ _ (fun i => localWeight_pos pos Z (P.tile i)) (weight_subprob P hL K iK pos mass Z)
    (fun i => char_norm _) (fun i => char_norm _)

theorem smoothedPhase_unit {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 0<L) (K : ℂ→ℝ) (iK : Integrable K)
    (pos : ∀ x, 0≤K x) (mass : ∫ x, K x=1) (p : Tile→ℂ) (ph : ∀ q, ‖p q‖=1) (Z : ℂ) :
    ‖smoothedPhase P K p Z‖ ≤ 1 := by
  unfold smoothedPhase moment
  apply (norm_sum_le _ _).trans
  simpa only [norm_mul,Complex.norm_real,Real.norm_eq_abs,abs_of_nonneg (localWeight_pos pos _ _),ph,mul_one] using weight_subprob P hL K iK pos mass Z

end PackingPhaseIII
