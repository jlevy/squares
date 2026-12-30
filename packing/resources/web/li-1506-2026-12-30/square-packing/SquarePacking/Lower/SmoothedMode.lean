module

public import SquarePacking.Lower.PredictedPhase

/-!
# Smoothed Predicted Diagonal Mode Estimates (`SquarePacking.Lower.SmoothedMode`)

Establishes regularity and integral bounds for the mollified predicted diagonal mode
`psiMode P τ = mol2D (1/τ) * uPred P τ` (`τ ∈ (0, 1/32]`, `Λ ∈ (0, τ]`):
1. `C²` regularity with `‖psiMode‖ ≤ 1` and `‖psiMode_d1‖ ≤ K1_mol2D * τ`;
2. Mixed-derivative `L¹` bound `∫ ‖∂₀∂₁ ψ‖ ≤ C_mode * (τ D + τ D²)` via 1D Lagrangian
   integration by parts along vertical characteristics;
3. Weighted gradient bound `∫ ρ_Λ ‖∂_a ψ‖ ≤ C_mode * τ * D²` and weighted approximation
   bound `∫ ρ_Λ² ‖ψ - uPred‖ ≤ C_mode * τ * D²`;
4. Slice integrability of `‖∂₁ ψ(x, ·)‖` and box `[0, L]²` gradient bounds.
-/

@[expose] public section

set_option maxHeartbeats 2400000

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

private lemma hasDerivAt_ofReal_comp {f : ℝ → ℝ} {f' t : ℝ} (h : HasDerivAt f f' t) :
    HasDerivAt (fun x : ℝ => (f x : ℂ)) (f' : ℂ) t :=
  Complex.ofRealCLM.hasFDerivAt.comp_hasDerivAt t h

private lemma hasDerivAt_comp_sub_self {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {g : ℝ → E} {g' : E} (hg : HasDerivAt g g' 0) (t : ℝ) :
    HasDerivAt (fun r : ℝ => g (r - t)) g' t := by
  have hg' : HasDerivAt g g' (t - t) := by rwa [sub_self]
  have hlin : HasDerivAt (fun r : ℝ => r - t) 1 t := by
    simpa using (hasDerivAt_id' t).sub_const t
  have h := HasDerivAt.scomp (h := fun r : ℝ => r - t) t hg' hlin
  change HasDerivAt (fun r : ℝ => g (r - t)) ((1 : ℝ) • g') t at h
  simpa using h

private lemma hasDerivAt_comp_neg_sub_self {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {g : ℝ → E} {g' : E} (hg : HasDerivAt g g' 0) (t : ℝ) :
    HasDerivAt (fun r : ℝ => g (-(r - t))) (-g') t := by
  have hg' : HasDerivAt g g' (t - t) := by rwa [sub_self]
  have hlin : HasDerivAt (fun r : ℝ => t - r) (-1) t := by
    have h0 := (hasDerivAt_const t t).sub (hasDerivAt_id' t)
    change HasDerivAt (fun r : ℝ => t - r) (0 - 1) t at h0
    simpa using h0
  have h := HasDerivAt.scomp (h := fun r : ℝ => t - r) t hg' hlin
  change HasDerivAt (fun r : ℝ => g (t - r)) ((-1 : ℝ) • g') t at h
  have hfn : (fun r : ℝ => g (t - r)) = fun r : ℝ => g (-(r - t)) := funext fun r => by ring_nf
  rw [hfn] at h; simpa using h

private lemma hasDerivAt_vec2 {f g : ℝ → ℝ} {f' g' t : ℝ}
    (hf : HasDerivAt f f' t) (hg : HasDerivAt g g' t) :
    HasDerivAt (fun s => vec2 (f s) (g s)) (vec2 f' g') t := by
  rw [hasDerivAt_iff_hasFDerivAt]
  have hpi : HasFDerivAt (fun s => vec2 (f s) (g s))
      (ContinuousLinearMap.pi fun i : Fin 2 =>
        if i = 0 then ContinuousLinearMap.smulRight (1 : ℝ →L[ℝ] ℝ) f'
        else ContinuousLinearMap.smulRight (1 : ℝ →L[ℝ] ℝ) g') t :=
    hasFDerivAt_pi.mpr fun i => by
      fin_cases i
      · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte, vec2_zero]; exact hf.hasFDerivAt
      · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte, vec2_one]; exact hg.hasFDerivAt
  convert hpi using 1
  ext i; fin_cases i <;> simp [vec2]

private lemma ofReal_integral_le_lintegral_ofReal' {α : Type*} [MeasurableSpace α] {μ : Measure α}
    {f : α → ℝ} (hf : ∀ x, 0 ≤ f x) :
    ENNReal.ofReal (∫ x, f x ∂μ) ≤ ∫⁻ x, ENNReal.ofReal (f x) ∂μ := by
  by_cases hi : Integrable f μ
  · exact (ofReal_integral_eq_lintegral_ofReal hi (Eventually.of_forall hf)).le
  · rw [integral_undef hi, ENNReal.ofReal_zero]; exact bot_le

private lemma conv2D_L1_nonneg_bound {K g : (Fin 2 → ℝ) → ℝ}
    (hKc : Continuous K) (hKi : Integrable K volume) (hKnn : ∀ z, 0 ≤ K z)
    (hgi : Integrable g volume) (hgnn : ∀ y, 0 ≤ g y) :
    Integrable (conv2D K g) volume ∧ ∫ p : Fin 2 → ℝ, conv2D K g p = (∫ z, K z) * (∫ y, g y) := by
  have hprod : Integrable (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) => K (q.1 - q.2) * g q.2) volume := by
    rw [Measure.volume_eq_prod]
    have hK_aem : AEStronglyMeasurable (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) => K (q.1 - q.2)) (volume.prod volume) :=
      (hKc.comp (continuous_fst.sub continuous_snd)).aestronglyMeasurable
    have hg_aem : AEStronglyMeasurable (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) => g q.2) (volume.prod volume) :=
      hgi.aestronglyMeasurable.comp_snd
    have hm := hK_aem.mul hg_aem
    refine ⟨hm, ?_⟩
    have hlin : ∫⁻ q : (Fin 2 → ℝ) × (Fin 2 → ℝ), ENNReal.ofReal (K (q.1 - q.2) * g q.2) ∂(volume.prod volume) < ⊤ := by
      rw [lintegral_prod_symm (f := fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) => ENNReal.ofReal (K (q.1 - q.2) * g q.2))
        (ENNReal.measurable_ofReal.comp_aemeasurable hm.aemeasurable)]
      have hslice : ∀ y : Fin 2 → ℝ, ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (K (p - y) * g y) =
          ENNReal.ofReal (∫ z, K z) * ENNReal.ofReal (g y) := fun y => by
        simp_rw [ENNReal.ofReal_mul (hKnn _)]
        rw [lintegral_mul_const' _ _ ENNReal.ofReal_ne_top,
          ← ofReal_integral_eq_lintegral_ofReal (hKi.comp_sub_right y) (Eventually.of_forall fun _ => hKnn _),
          integral_sub_right_eq_self K y]
      simp_rw [hslice]
      rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top,
        ← ofReal_integral_eq_lintegral_ofReal hgi (Eventually.of_forall hgnn)]
      exact ENNReal.mul_lt_top ENNReal.ofReal_lt_top ENNReal.ofReal_lt_top
    refine lt_of_eq_of_lt ?_ hlin
    exact lintegral_congr fun q => Real.eNorm_eq_ofReal (mul_nonneg (hKnn _) (hgnn _))
  have hp : Integrable (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) => K (q.1 - q.2) * g q.2) (volume.prod volume) :=
    Measure.volume_eq_prod (α := Fin 2 → ℝ) (β := Fin 2 → ℝ) ▸ hprod
  refine ⟨hp.integral_prod_left, ?_⟩
  change ∫ p, ∫ y, K (p - y) * g y = _
  rw [integral_integral_swap hp]
  have hinner : ∀ y : Fin 2 → ℝ, ∫ p : Fin 2 → ℝ, K (p - y) * g y = (∫ z, K z) * g y := fun y => by
    rw [integral_mul_const, integral_sub_right_eq_self K y]
  simp_rw [hinner, integral_const_mul]

private lemma normSq_ge_of_not_mem_box {ρ : ℝ} (hρ : 0 ≤ ρ) {z : Fin 2 → ℝ}
    (hz : z ∉ Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-ρ) ρ) :
    ρ ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2 := by
  simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hz
  rcases hz with ⟨i, h | h⟩ <;> fin_cases i <;> simp only [Fin.zero_eta, Fin.mk_one, Fin.isValue] at h <;>
    nlinarith [sq_nonneg (z 0), sq_nonneg (z 1)]

private lemma normSq_sub_ge_of_not_mem_box {ρ : ℝ} (hρ : 0 ≤ ρ) {p y : Fin 2 → ℝ}
    (hy : y ∉ Set.pi Set.univ fun i : Fin 2 => Set.Icc (p i - ρ) (p i + ρ)) :
    ρ ^ 2 ≤ (p - y) 0 ^ 2 + (p - y) 1 ^ 2 := by
  simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hy
  simp only [Pi.sub_apply]
  rcases hy with ⟨i, h | h⟩ <;> fin_cases i <;> simp only [Fin.zero_eta, Fin.mk_one, Fin.isValue] at h <;>
    nlinarith [sq_nonneg (p 0 - y 0), sq_nonneg (p 1 - y 1)]

private lemma normSq_sub_ge_of_not_mem_box1 {ρ : ℝ} (hρ : 0 ≤ ρ) {p y : Fin 2 → ℝ}
    (hy : y ∉ Set.pi Set.univ fun i : Fin 2 => Set.Icc (p i - ρ - 1) (p i + ρ + 1)) :
    ρ ^ 2 ≤ (p - y) 0 ^ 2 + (p - y) 1 ^ 2 := by
  simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hy
  simp only [Pi.sub_apply]
  rcases hy with ⟨i, h | h⟩ <;> fin_cases i <;> simp only [Fin.zero_eta, Fin.mk_one, Fin.isValue] at h <;>
    nlinarith [sq_nonneg (p 0 - y 0), sq_nonneg (p 1 - y 1)]

/-- Convolution-commutation identity for first partial derivatives of `psiMode P τ`. -/
theorem psiMode_d1_eq_conv {L τ : ℝ} (hL : 0 < L)
    (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32) (P : Packing L) (a : Fin 2) (p : Fin 2 → ℝ) :
    psiMode_d1 P τ a p =
      ∫ y : Fin 2 → ℝ, (mol2D (1 / τ) (p - y) : ℂ) *
        (if a = 0 then uPred_d0 P τ y else uPred_d1 P τ y) := by
  have hder := phiHoriz_phiVert_derivs hL hτ0 hτ1 P
  let ρ : ℝ := 1 / τ
  have hρ_pos : 0 < ρ := one_div_pos.mpr hτ0
  have hu_c : Continuous (uPred P τ) :=
    Complex.continuous_exp.comp (((continuous_const.mul (Complex.continuous_ofReal.comp (hder.1.1.add hder.1.2.1)))).mul continuous_const)
  have hu_d0_c : Continuous (uPred_d0 P τ) :=
    (((continuous_const.mul (Complex.continuous_ofReal.comp (hder.1.2.2.1.add hder.1.2.2.2.2.1)))).mul continuous_const).mul hu_c
  have hu_d1_c : Continuous (uPred_d1 P τ) :=
    (((continuous_const.mul (Complex.continuous_ofReal.comp (hder.1.2.2.2.1.add hder.1.2.2.2.2.2)))).mul continuous_const).mul hu_c
  have hu_hasDeriv : ∀ b q, HasDerivAt (fun s : ℝ => uPred P τ (q + s • stdBasis2 b))
      (if b = 0 then uPred_d0 P τ q else uPred_d1 P τ q) 0 := fun b q => by
    have hph : HasDerivAt (fun s : ℝ => phiHoriz P τ (q + s • stdBasis2 b) + phiVert P τ (q + s • stdBasis2 b))
        (if b = 0 then phiHoriz_d0 P τ q + phiVert_d0 P τ q else phiHoriz_d1 P τ q + phiVert_d1 P τ q) 0 := by
      fin_cases b
      · exact (hder.2 q).1.add (hder.2 q).2.2.1
      · exact (hder.2 q).2.1.add (hder.2 q).2.2.2
    have hC := hasDerivAt_ofReal_comp hph
    have hmul := (hC.const_mul (2 * (Real.pi : ℂ))).mul_const Complex.I
    have hexp := hmul.cexp
    refine hexp.congr_deriv ?_
    fin_cases b
    · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte, zero_smul, add_zero, uPred_d0, uPred]; push_cast; ring
    · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte, zero_smul, add_zero, uPred_d1, uPred]; push_cast; ring
  have hK_int : ∀ (f g : ℝ → ℂ) (K dK : ℝ → ℝ) (A B : ℝ), A ≤ B →
      Continuous f → Continuous g → Continuous K → Continuous dK →
      (∀ t, HasDerivAt f (g t) t) → (∀ t, HasDerivAt K (dK t) t) →
      K A = 0 → K B = 0 →
      ∫ t in A..B, (dK t : ℂ) * f t = -(∫ t in A..B, (K t : ℂ) * g t) := fun f g K dK A B _ hfc hgc hKc hdKc hfd hKd hKA hKB => by
    have hprod : ∀ t ∈ Set.uIcc A B, HasDerivAt (fun s => (K s : ℂ) * f s) ((dK t : ℂ) * f t + (K t : ℂ) * g t) t := fun t _ =>
      (hasDerivAt_ofReal_comp (hKd t)).mul (hfd t)
    have hci1 : IntervalIntegrable (fun t => (dK t : ℂ) * f t) volume A B :=
      ((Complex.continuous_ofReal.comp hdKc).mul hfc).intervalIntegrable A B
    have hci2 : IntervalIntegrable (fun t => (K t : ℂ) * g t) volume A B :=
      ((Complex.continuous_ofReal.comp hKc).mul hgc).intervalIntegrable A B
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hprod (hci1.add hci2)
    rw [hKA, hKB, Complex.ofReal_zero, zero_mul, zero_mul, sub_self,
      intervalIntegral.integral_add hci1 hci2] at hftc
    exact eq_neg_of_add_eq_zero_left hftc
  let R0 : ℝ := ρ + 1
  have hsupp_mol : ∀ (b : Fin 2) (z : Fin 2 → ℝ), R0 ≤ |z 0| ∨ R0 ≤ |z 1| → mol2D ρ z = 0 ∧ mol2D_d1 ρ b z = 0 := fun b z hz => by
    have hge : ρ ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2 := by
      rcases hz with h | h
      · have : ρ ^ 2 ≤ |z 0| ^ 2 := pow_le_pow_left₀ hρ_pos.le (by dsimp only [R0] at h; linarith) 2
        rw [sq_abs] at this; nlinarith [sq_nonneg (z 1)]
      · have : ρ ^ 2 ≤ |z 1| ^ 2 := pow_le_pow_left₀ hρ_pos.le (by dsimp only [R0] at h; linarith) 2
        rw [sq_abs] at this; nlinarith [sq_nonneg (z 0)]
    exact ⟨mol2D_zero_of_normSq_ge hρ_pos hge, (mol2D_d1_props hρ_pos b).2.1 z hge⟩
  have hint_lhs : Integrable (fun q : ℝ × ℝ => (mol2D_d1 ρ a (p - vec2 q.1 q.2) : ℂ) * uPred P τ (vec2 q.1 q.2)) volume := by
    have hcc : Continuous (fun q : ℝ × ℝ => (mol2D_d1 ρ a (p - vec2 q.1 q.2) : ℂ) * uPred P τ (vec2 q.1 q.2)) :=
      (Complex.continuous_ofReal.comp ((mol2D_d1_props hρ_pos a).1.comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd)))).mul
        (hu_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd))
    refine hcc.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      ((isCompact_Icc (a := p 0 - R0) (b := p 0 + R0)).prod (isCompact_Icc (a := p 1 - R0) (b := p 1 + R0))) fun q hq => ?_)
    by_contra hn; apply hq; dsimp only
    simp only [Set.mem_prod, Set.mem_Icc, not_and_or, not_le] at hn
    have h0 : mol2D_d1 ρ a (p - vec2 q.1 q.2) = 0 := (hsupp_mol a (p - vec2 q.1 q.2) (by
      rcases hn with (h | h) | (h | h)
      · left; simp [vec2]; exact le_trans (by linarith) (le_abs_self _)
      · left; simp [vec2]; exact le_trans (by linarith) (neg_le_abs _)
      · right; simp [vec2]; exact le_trans (by linarith) (le_abs_self _)
      · right; simp [vec2]; exact le_trans (by linarith) (neg_le_abs _))).2
    rw [h0, Complex.ofReal_zero, zero_mul]
  have hint_rhs : Integrable (fun q : ℝ × ℝ => (mol2D ρ (p - vec2 q.1 q.2) : ℂ) *
      (if a = 0 then uPred_d0 P τ (vec2 q.1 q.2) else uPred_d1 P τ (vec2 q.1 q.2))) volume := by
    have hdu_c : Continuous (fun q : ℝ × ℝ => if a = 0 then uPred_d0 P τ (vec2 q.1 q.2) else uPred_d1 P τ (vec2 q.1 q.2)) := by
      fin_cases a
      · exact hu_d0_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd)
      · exact hu_d1_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd)
    have hcc : Continuous (fun q : ℝ × ℝ => (mol2D ρ (p - vec2 q.1 q.2) : ℂ) *
        (if a = 0 then uPred_d0 P τ (vec2 q.1 q.2) else uPred_d1 P τ (vec2 q.1 q.2))) :=
      (Complex.continuous_ofReal.comp ((mol2D_continuous ρ).comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd)))).mul hdu_c
    refine hcc.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      ((isCompact_Icc (a := p 0 - R0) (b := p 0 + R0)).prod (isCompact_Icc (a := p 1 - R0) (b := p 1 + R0))) fun q hq => ?_)
    by_contra hn; apply hq; dsimp only
    simp only [Set.mem_prod, Set.mem_Icc, not_and_or, not_le] at hn
    have h0 : mol2D ρ (p - vec2 q.1 q.2) = 0 := (hsupp_mol a (p - vec2 q.1 q.2) (by
      rcases hn with (h | h) | (h | h)
      · left; simp [vec2]; exact le_trans (by linarith) (le_abs_self _)
      · left; simp [vec2]; exact le_trans (by linarith) (neg_le_abs _)
      · right; simp [vec2]; exact le_trans (by linarith) (le_abs_self _)
      · right; simp [vec2]; exact le_trans (by linarith) (neg_le_abs _))).1
    rw [h0, Complex.ofReal_zero, zero_mul]
  have hto_prod : ∀ (G : (Fin 2 → ℝ) → ℂ), ∫ y : Fin 2 → ℝ, G y = ∫ q : ℝ × ℝ, G (vec2 q.1 q.2) := fun G => by
    rw [← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => G (vec2 q.1 q.2))]
    congr 1; funext y; congr 1; ext i; fin_cases i <;> rfl
  unfold psiMode_d1; rw [hto_prod, hto_prod]
  fin_cases a
  · rw [Measure.volume_eq_prod, integral_prod_symm _ (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hint_lhs),
      integral_prod_symm _ (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hint_rhs)]
    congr 1; funext y1
    change ∫ x0 : ℝ, (mol2D_d1 ρ 0 (p - vec2 x0 y1) : ℂ) * uPred P τ (vec2 x0 y1) =
      ∫ x0 : ℝ, (mol2D ρ (p - vec2 x0 y1) : ℂ) * uPred_d0 P τ (vec2 x0 y1)
    have heq1 : ∫ x0 : ℝ, (mol2D_d1 ρ 0 (p - vec2 x0 y1) : ℂ) * uPred P τ (vec2 x0 y1) =
        ∫ x0 in (p 0 - R0)..(p 0 + R0), (mol2D_d1 ρ 0 (p - vec2 x0 y1) : ℂ) * uPred P τ (vec2 x0 y1) := by
      rw [intervalIntegral.integral_of_le (by linarith), ← integral_Icc_eq_integral_Ioc, ← integral_indicator measurableSet_Icc]
      congr 1; funext x0
      by_cases hx : x0 ∈ Set.Icc (p 0 - R0) (p 0 + R0)
      · rw [Set.indicator_of_mem hx]
      · rw [Set.indicator_of_notMem hx]
        simp only [Set.mem_Icc, not_and_or, not_le] at hx
        rw [(hsupp_mol 0 (p - vec2 x0 y1) (Or.inl (by rcases hx with h | h; simp [vec2]; exact le_trans (by linarith) (le_abs_self _); simp [vec2]; exact le_trans (by linarith) (neg_le_abs _)))).2, Complex.ofReal_zero, zero_mul]
    have heq2 : ∫ x0 : ℝ, (mol2D ρ (p - vec2 x0 y1) : ℂ) * uPred_d0 P τ (vec2 x0 y1) =
        ∫ x0 in (p 0 - R0)..(p 0 + R0), (mol2D ρ (p - vec2 x0 y1) : ℂ) * uPred_d0 P τ (vec2 x0 y1) := by
      rw [intervalIntegral.integral_of_le (by linarith), ← integral_Icc_eq_integral_Ioc, ← integral_indicator measurableSet_Icc]
      congr 1; funext x0
      by_cases hx : x0 ∈ Set.Icc (p 0 - R0) (p 0 + R0)
      · rw [Set.indicator_of_mem hx]
      · rw [Set.indicator_of_notMem hx]
        simp only [Set.mem_Icc, not_and_or, not_le] at hx
        rw [(hsupp_mol 0 (p - vec2 x0 y1) (Or.inl (by rcases hx with h | h; simp [vec2]; exact le_trans (by linarith) (le_abs_self _); simp [vec2]; exact le_trans (by linarith) (neg_le_abs _)))).1, Complex.ofReal_zero, zero_mul]
    rw [heq1, heq2]
    have hibp := hK_int (fun x0 => uPred P τ (vec2 x0 y1)) (fun x0 => uPred_d0 P τ (vec2 x0 y1))
      (fun x0 => mol2D ρ (p - vec2 x0 y1)) (fun x0 => -mol2D_d1 ρ 0 (p - vec2 x0 y1))
      (p 0 - R0) (p 0 + R0) (by linarith)
      (hu_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
      (hu_d0_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
      ((mol2D_continuous ρ).comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const)))
      ((mol2D_d1_props hρ_pos 0).1.comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))).neg
      (fun x0 => by
        have h := hasDerivAt_comp_sub_self (hu_hasDeriv 0 (vec2 x0 y1)) x0
        have hfn : (fun r => uPred P τ (vec2 x0 y1 + (r - x0) • stdBasis2 0)) = fun r => uPred P τ (vec2 r y1) := funext fun r => by congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rw [hfn] at h; exact h)
      (fun x0 => by
        have h := hasDerivAt_comp_neg_sub_self (mol2D_hasDerivAt_axis hρ_pos 0 (p - vec2 x0 y1)) x0
        have hfn : (fun r => mol2D ρ ((p - vec2 x0 y1) + -(r - x0) • stdBasis2 0)) = fun r => mol2D ρ (p - vec2 r y1) := funext fun r => by congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rw [hfn] at h; exact h)
      ((hsupp_mol 0 (p - vec2 (p 0 - R0) y1) (Or.inl (by simp [vec2, abs_of_pos (by linarith : 0 < R0)]))).1)
      ((hsupp_mol 0 (p - vec2 (p 0 + R0) y1) (Or.inl (by simp [vec2, abs_of_pos (by linarith : 0 < R0)]))).1)
    have hneg : ∫ x0 in (p 0 - R0)..(p 0 + R0), ((-mol2D_d1 ρ 0 (p - vec2 x0 y1) : ℝ) : ℂ) * uPred P τ (vec2 x0 y1) =
        -(∫ x0 in (p 0 - R0)..(p 0 + R0), (mol2D_d1 ρ 0 (p - vec2 x0 y1) : ℂ) * uPred P τ (vec2 x0 y1)) := by
      simp_rw [Complex.ofReal_neg, neg_mul, intervalIntegral.integral_neg]
    rw [hneg] at hibp; exact neg_inj.mp hibp
  · rw [Measure.volume_eq_prod, integral_prod _ (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hint_lhs),
      integral_prod _ (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hint_rhs)]
    congr 1; funext x0
    change ∫ y1 : ℝ, (mol2D_d1 ρ 1 (p - vec2 x0 y1) : ℂ) * uPred P τ (vec2 x0 y1) =
      ∫ y1 : ℝ, (mol2D ρ (p - vec2 x0 y1) : ℂ) * uPred_d1 P τ (vec2 x0 y1)
    have heq1 : ∫ y1 : ℝ, (mol2D_d1 ρ 1 (p - vec2 x0 y1) : ℂ) * uPred P τ (vec2 x0 y1) =
        ∫ y1 in (p 1 - R0)..(p 1 + R0), (mol2D_d1 ρ 1 (p - vec2 x0 y1) : ℂ) * uPred P τ (vec2 x0 y1) := by
      rw [intervalIntegral.integral_of_le (by linarith), ← integral_Icc_eq_integral_Ioc, ← integral_indicator measurableSet_Icc]
      congr 1; funext y1
      by_cases hy : y1 ∈ Set.Icc (p 1 - R0) (p 1 + R0)
      · rw [Set.indicator_of_mem hy]
      · rw [Set.indicator_of_notMem hy]
        simp only [Set.mem_Icc, not_and_or, not_le] at hy
        rw [(hsupp_mol 1 (p - vec2 x0 y1) (Or.inr (by rcases hy with h | h; simp [vec2]; exact le_trans (by linarith) (le_abs_self _); simp [vec2]; exact le_trans (by linarith) (neg_le_abs _)))).2, Complex.ofReal_zero, zero_mul]
    have heq2 : ∫ y1 : ℝ, (mol2D ρ (p - vec2 x0 y1) : ℂ) * uPred_d1 P τ (vec2 x0 y1) =
        ∫ y1 in (p 1 - R0)..(p 1 + R0), (mol2D ρ (p - vec2 x0 y1) : ℂ) * uPred_d1 P τ (vec2 x0 y1) := by
      rw [intervalIntegral.integral_of_le (by linarith), ← integral_Icc_eq_integral_Ioc, ← integral_indicator measurableSet_Icc]
      congr 1; funext y1
      by_cases hy : y1 ∈ Set.Icc (p 1 - R0) (p 1 + R0)
      · rw [Set.indicator_of_mem hy]
      · rw [Set.indicator_of_notMem hy]
        simp only [Set.mem_Icc, not_and_or, not_le] at hy
        rw [(hsupp_mol 1 (p - vec2 x0 y1) (Or.inr (by rcases hy with h | h; simp [vec2]; exact le_trans (by linarith) (le_abs_self _); simp [vec2]; exact le_trans (by linarith) (neg_le_abs _)))).1, Complex.ofReal_zero, zero_mul]
    rw [heq1, heq2]
    have hibp := hK_int (fun y1 => uPred P τ (vec2 x0 y1)) (fun y1 => uPred_d1 P τ (vec2 x0 y1))
      (fun y1 => mol2D ρ (p - vec2 x0 y1)) (fun y1 => -mol2D_d1 ρ 1 (p - vec2 x0 y1))
      (p 1 - R0) (p 1 + R0) (by linarith)
      (hu_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
      (hu_d1_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
      ((mol2D_continuous ρ).comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id)))
      ((mol2D_d1_props hρ_pos 1).1.comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))).neg
      (fun y1 => by
        have h := hasDerivAt_comp_sub_self (hu_hasDeriv 1 (vec2 x0 y1)) y1
        have hfn : (fun r => uPred P τ (vec2 x0 y1 + (r - y1) • stdBasis2 1)) = fun r => uPred P τ (vec2 x0 r) := funext fun r => by congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rw [hfn] at h; exact h)
      (fun y1 => by
        have h := hasDerivAt_comp_neg_sub_self (mol2D_hasDerivAt_axis hρ_pos 1 (p - vec2 x0 y1)) y1
        have hfn : (fun r => mol2D ρ ((p - vec2 x0 y1) + -(r - y1) • stdBasis2 1)) = fun r => mol2D ρ (p - vec2 x0 r) := funext fun r => by congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rw [hfn] at h; exact h)
      ((hsupp_mol 1 (p - vec2 x0 (p 1 - R0)) (Or.inr (by simp [vec2, abs_of_pos (by linarith : 0 < R0)]))).1)
      ((hsupp_mol 1 (p - vec2 x0 (p 1 + R0)) (Or.inr (by simp [vec2, abs_of_pos (by linarith : 0 < R0)]))).1)
    have hneg : ∫ y1 in (p 1 - R0)..(p 1 + R0), ((-mol2D_d1 ρ 1 (p - vec2 x0 y1) : ℝ) : ℂ) * uPred P τ (vec2 x0 y1) =
        -(∫ y1 in (p 1 - R0)..(p 1 + R0), (mol2D_d1 ρ 1 (p - vec2 x0 y1) : ℂ) * uPred P τ (vec2 x0 y1)) := by
      simp_rw [Complex.ofReal_neg, neg_mul, intervalIntegral.integral_neg]
    rw [hneg] at hibp; exact neg_inj.mp hibp

/-- Complete regularity, mixed-derivative `L¹`, weighted gradient, weighted approximation,
and box-gradient estimates for the smoothed predicted mode `psiMode P τ`. -/
theorem smoothed_mode_bounds {L τ Λ : ℝ} (hL : 0 < L)
    (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32) (hΛ0 : 0 < Λ) (hΛτ : Λ ≤ τ)
    (P : Packing L) :
    let D := wastedArea P
    (Continuous (psiMode P τ) ∧ (∀ a, Continuous (psiMode_d1 P τ a)) ∧
      (∀ a b, Continuous (psiMode_d2 P τ a b)) ∧
      (∀ p, ‖psiMode P τ p‖ ≤ 1) ∧
      (∀ a p, ‖psiMode_d1 P τ a p‖ ≤ K1_mol2D * τ) ∧
      (∀ a p, HasDerivAt (fun s : ℝ => psiMode P τ (p + s • stdBasis2 a)) (psiMode_d1 P τ a p) 0) ∧
      (∀ a b p, HasDerivAt (fun s : ℝ => psiMode_d1 P τ a (p + s • stdBasis2 b)) (psiMode_d2 P τ a b p) 0)) ∧
    (Integrable (fun p => ‖psiMode_d2 P τ 0 1 p‖) volume ∧
      ∫ p : Fin 2 → ℝ, ‖psiMode_d2 P τ 0 1 p‖ ≤ C_mode * (τ * D + τ * D ^ 2)) ∧
    (∀ a : Fin 2, Integrable (fun p => rhoLambda P Λ p * ‖psiMode_d1 P τ a p‖) volume ∧
      ∫ p : Fin 2 → ℝ, rhoLambda P Λ p * ‖psiMode_d1 P τ a p‖ ≤ C_mode * τ * D ^ 2) ∧
    (Integrable (fun p => (rhoLambda P Λ p) ^ 2 * ‖psiMode P τ p - uPred P τ p‖) volume ∧
      ∫ p : Fin 2 → ℝ, (rhoLambda P Λ p) ^ 2 * ‖psiMode P τ p - uPred P τ p‖ ≤ C_mode * τ * D ^ 2) ∧
    (∀ x, Integrable (fun y => ‖psiMode_d1 P τ 1 (vec2 x y)‖) volume) ∧
    (∀ a : Fin 2, Integrable (fun p => ‖psiMode_d1 P τ a p‖) (volume.restrict (box0L L)) ∧
      ∫ p in box0L L, ‖psiMode_d1 P τ a p‖ ≤ C_mode * (L * τ * D + D ^ 2)) := by
  intro D
  have hvh := vTau_hTau_props hL hτ0 hτ1 P
  have hder := phiHoriz_phiVert_derivs hL hτ0 hτ1 P
  have htr := transverse_and_product_bounds hL hτ0 hτ1 P
  have hρ := rhoLambda_majorant_props hL hΛ0 P
  have hode := wHV_tau_ode_hyps hL hτ0 hτ1 P
  have hM := hode.1; have hV := hode.2.2
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  let ρ : ℝ := 1 / τ
  have hρ_pos : 0 < ρ := one_div_pos.mpr hτ0
  have hu_norm : ∀ p, ‖uPred P τ p‖ = 1 := fun p => by
    unfold uPred
    have h : (2 * Real.pi * ((phiHoriz P τ p + phiVert P τ p : ℝ) : ℂ) * Complex.I : ℂ) =
        ((2 * Real.pi * (phiHoriz P τ p + phiVert P τ p) : ℝ) : ℂ) * Complex.I := by push_cast; ring
    rw [h, Complex.norm_exp_ofReal_mul_I]
  have hu_c : Continuous (uPred P τ) :=
    Complex.continuous_exp.comp (((continuous_const.mul (Complex.continuous_ofReal.comp (hder.1.1.add hder.1.2.1)))).mul continuous_const)
  have hu_d0_c : Continuous (uPred_d0 P τ) :=
    (((continuous_const.mul (Complex.continuous_ofReal.comp (hder.1.2.2.1.add hder.1.2.2.2.2.1)))).mul continuous_const).mul hu_c
  have hu_d1_c : Continuous (uPred_d1 P τ) :=
    (((continuous_const.mul (Complex.continuous_ofReal.comp (hder.1.2.2.2.1.add hder.1.2.2.2.2.2)))).mul continuous_const).mul hu_c
  have hu_hasDeriv : ∀ a p, HasDerivAt (fun s : ℝ => uPred P τ (p + s • stdBasis2 a))
      (if a = 0 then uPred_d0 P τ p else uPred_d1 P τ p) 0 := fun a p => by
    have hph : HasDerivAt (fun s : ℝ => phiHoriz P τ (p + s • stdBasis2 a) + phiVert P τ (p + s • stdBasis2 a))
        (if a = 0 then phiHoriz_d0 P τ p + phiVert_d0 P τ p else phiHoriz_d1 P τ p + phiVert_d1 P τ p) 0 := by
      fin_cases a
      · exact (hder.2 p).1.add (hder.2 p).2.2.1
      · exact (hder.2 p).2.1.add (hder.2 p).2.2.2
    have hC := hasDerivAt_ofReal_comp hph
    have hmul := (hC.const_mul (2 * (Real.pi : ℂ))).mul_const Complex.I
    have hexp := hmul.cexp
    refine hexp.congr_deriv ?_
    fin_cases a
    · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte, zero_smul, add_zero, uPred_d0, uPred]; push_cast; ring
    · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte, zero_smul, add_zero, uPred_d1, uPred]; push_cast; ring
  have hconvC : ∀ (K dK : (Fin 2 → ℝ) → ℝ) (M_K M_dK : ℝ) (a : Fin 2),
      0 ≤ M_K → 0 ≤ M_dK → Continuous K → Continuous dK →
      (∀ z, ρ ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2 → K z = 0) →
      (∀ z, ρ ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2 → dK z = 0) →
      (∀ z, |K z| ≤ M_K) → (∀ z, |dK z| ≤ M_dK) →
      (∀ z, HasDerivAt (fun s : ℝ => K (z + s • stdBasis2 a)) (dK z) 0) →
      Continuous (fun p => ∫ y : Fin 2 → ℝ, (K (p - y) : ℂ) * uPred P τ y) ∧
      (∀ p, HasDerivAt (fun s : ℝ => ∫ y : Fin 2 → ℝ, (K ((p + s • stdBasis2 a) - y) : ℂ) * uPred P τ y)
        (∫ y : Fin 2 → ℝ, (dK (p - y) : ℂ) * uPred P τ y) 0) := by
    intro K dK M_K M_dK a hMK hMdK hKc hdKc hKs hdKs hKbd hdKbd hKd
    have hsub_eq : ∀ (H : (Fin 2 → ℝ) → ℝ) (p : Fin 2 → ℝ),
        ∫ y : Fin 2 → ℝ, (H (p - y) : ℂ) * uPred P τ y = ∫ z : Fin 2 → ℝ, (H z : ℂ) * uPred P τ (p - z) := fun H p => by
      have h := (integral_sub_left_eq_self (fun y => (H (p - y) : ℂ) * uPred P τ y) volume p).symm
      simp only [sub_sub_cancel] at h; exact h
    let boxρ : Set (Fin 2 → ℝ) := Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-ρ) ρ
    have hboxρ_m : MeasurableSet boxρ := MeasurableSet.univ_pi fun _ => measurableSet_Icc
    have hboxρ_c : IsCompact boxρ := isCompact_univ_pi fun _ => isCompact_Icc
    have hboxρ_fin : volume boxρ < ⊤ := hboxρ_c.measure_lt_top
    have hK_out : ∀ z, z ∉ boxρ → K z = 0 := fun z hz => hKs z (normSq_ge_of_not_mem_box hρ_pos.le hz)
    constructor
    · simp_rw [hsub_eq K]
      refine continuous_of_dominated (bound := boxρ.indicator fun _ => M_K)
        (fun p => ((Complex.continuous_ofReal.comp hKc).mul (hu_c.comp (continuous_const.sub continuous_id))).aestronglyMeasurable)
        (fun p => Eventually.of_forall fun z => ?_)
        ((integrableOn_const (C := M_K) hboxρ_fin.ne).integrable_indicator hboxρ_m)
        (Eventually.of_forall fun z => continuous_const.mul (hu_c.comp (continuous_id.sub continuous_const)))
      by_cases hz : z ∈ boxρ
      · rw [Set.indicator_of_mem hz, norm_mul, Complex.norm_real, Real.norm_eq_abs, hu_norm, mul_one]; exact hKbd z
      · rw [Set.indicator_of_notMem hz, hK_out z hz, Complex.ofReal_zero, zero_mul, norm_zero]
    · intro p
      let boxP : Set (Fin 2 → ℝ) := Set.pi Set.univ fun i : Fin 2 => Set.Icc (p i - ρ - 1) (p i + ρ + 1)
      have hboxP_m : MeasurableSet boxP := MeasurableSet.univ_pi fun _ => measurableSet_Icc
      have hboxP_fin : volume boxP < ⊤ := (isCompact_univ_pi fun _ => isCompact_Icc).measure_lt_top
      have hres := hasDerivAt_integral_of_dominated_loc_of_deriv_le
        (F := fun (s : ℝ) y => (K ((p + s • stdBasis2 a) - y) : ℂ) * uPred P τ y)
        (F' := fun (s : ℝ) y => (dK ((p + s • stdBasis2 a) - y) : ℂ) * uPred P τ y)
        (bound := boxP.indicator fun _ => M_dK) (Metric.ball_mem_nhds (0 : ℝ) zero_lt_one)
        (Eventually.of_forall fun s => ((Complex.continuous_ofReal.comp (hKc.comp (continuous_const.sub continuous_id))).mul hu_c).aestronglyMeasurable)
        (by
          refine ((integrableOn_const (C := M_K) hboxP_fin.ne).integrable_indicator hboxP_m).mono'
            ((Complex.continuous_ofReal.comp (hKc.comp (continuous_const.sub continuous_id))).mul hu_c).aestronglyMeasurable
            (Eventually.of_forall fun y => ?_)
          by_cases hy : y ∈ boxP
          · rw [Set.indicator_of_mem hy, norm_mul, Complex.norm_real, Real.norm_eq_abs, hu_norm, mul_one]; exact hKbd _
          · rw [Set.indicator_of_notMem hy]
            have hfar : ρ ^ 2 ≤ ((p + (0 : ℝ) • stdBasis2 a) - y) 0 ^ 2 + ((p + (0 : ℝ) • stdBasis2 a) - y) 1 ^ 2 := by
              simp only [zero_smul, add_zero]; exact normSq_sub_ge_of_not_mem_box1 hρ_pos.le hy
            rw [hKs _ hfar, Complex.ofReal_zero, zero_mul, norm_zero])
        ((Complex.continuous_ofReal.comp (hdKc.comp (continuous_const.sub continuous_id))).mul hu_c).aestronglyMeasurable
        (Eventually.of_forall fun y s hs => by
          have hs1 : |s| < 1 := by simpa [Metric.mem_ball, Real.dist_eq] using hs
          by_cases hy : y ∈ boxP
          · rw [Set.indicator_of_mem hy, norm_mul, Complex.norm_real, Real.norm_eq_abs, hu_norm, mul_one]; exact hdKbd _
          · rw [Set.indicator_of_notMem hy]
            have hfar : ρ ^ 2 ≤ ((p + s • stdBasis2 a) - y) 0 ^ 2 + ((p + s • stdBasis2 a) - y) 1 ^ 2 := by
              simp only [Pi.sub_apply, Pi.add_apply, Pi.smul_apply, smul_eq_mul, stdBasis2]
              simp only [boxP, Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hy
              rcases abs_lt.mp hs1 with ⟨hsl, hsr⟩
              rcases hy with ⟨i, h | h⟩ <;> fin_cases i <;> fin_cases a <;> simp at h ⊢ <;>
                nlinarith [sq_nonneg (p 0 + s - y 0), sq_nonneg (p 0 - y 0), sq_nonneg (p 1 + s - y 1), sq_nonneg (p 1 - y 1)]
            rw [hdKs _ hfar, Complex.ofReal_zero, zero_mul, norm_zero])
        ((integrableOn_const (C := M_dK) hboxP_fin.ne).integrable_indicator hboxP_m)
        (Eventually.of_forall fun y s _ => by
          have hreal : HasDerivAt (fun t : ℝ => K ((p + t • stdBasis2 a) - y)) (dK ((p + s • stdBasis2 a) - y)) s := by
            have hfn : (fun t : ℝ => K ((p + t • stdBasis2 a) - y)) =
                fun t => K (((p + s • stdBasis2 a) - y) + (t - s) • stdBasis2 a) := funext fun t => by
              congr 1; ext i; simp only [Pi.sub_apply, Pi.add_apply, Pi.smul_apply, smul_eq_mul]; ring
            rw [hfn]; exact hasDerivAt_comp_sub_self (hKd ((p + s • stdBasis2 a) - y)) s
          exact (hasDerivAt_ofReal_comp hreal).mul_const (uPred P τ y))
      simpa only [zero_smul, add_zero] using hres.2
  have hmol_bd : ∀ z, |mol2D ρ z| ≤ 7 / (Real.pi * ρ ^ 2) := fun z => by
    rw [abs_of_nonneg (mol2D_nonneg hρ_pos z)]; exact mol2D_le hρ_pos z
  have hpsi_reg : Continuous (psiMode P τ) ∧ (∀ a, Continuous (psiMode_d1 P τ a)) ∧
      (∀ a b, Continuous (psiMode_d2 P τ a b)) ∧
      (∀ p, ‖psiMode P τ p‖ ≤ 1) ∧ (∀ a p, ‖psiMode_d1 P τ a p‖ ≤ K1_mol2D * τ) ∧
      (∀ a p, HasDerivAt (fun s : ℝ => psiMode P τ (p + s • stdBasis2 a)) (psiMode_d1 P τ a p) 0) ∧
      (∀ a b p, HasDerivAt (fun s : ℝ => psiMode_d1 P τ a (p + s • stdBasis2 b)) (psiMode_d2 P τ a b p) 0) := by
    have h0 := fun a => hconvC (mol2D ρ) (mol2D_d1 ρ a) (7 / (Real.pi * ρ ^ 2)) (K1_mol2D / (Real.pi * ρ ^ 3)) a
      (by positivity) (by unfold K1_mol2D; positivity) (mol2D_continuous ρ) (mol2D_d1_props hρ_pos a).1
      (fun z hz => mol2D_zero_of_normSq_ge hρ_pos hz) (mol2D_d1_props hρ_pos a).2.1 hmol_bd
      (mol2D_d1_props hρ_pos a).2.2.1 (mol2D_hasDerivAt_axis hρ_pos a)
    have h1 := fun a b => hconvC (mol2D_d1 ρ a) (mol2D_d2 ρ a b) (K1_mol2D / (Real.pi * ρ ^ 3)) (K2_mol2D / (Real.pi * ρ ^ 4)) b
      (by unfold K1_mol2D; positivity) (by unfold K2_mol2D; positivity) (mol2D_d1_props hρ_pos a).1 (mol2D_d2_props hρ_pos a b).1
      (mol2D_d1_props hρ_pos a).2.1 (mol2D_d2_props hρ_pos a b).2.1 (mol2D_d1_props hρ_pos a).2.2.1
      (mol2D_d2_props hρ_pos a b).2.2.1 (mol2D_d1_hasDerivAt_axis hρ_pos a b)
    refine ⟨(h0 0).1, fun a => (h1 a 0).1, ?_, fun p => ?_, fun a p => ?_, fun a => (h0 a).2, fun a b => (h1 a b).2⟩
    · intro a b
      have hsub : ∀ p, psiMode_d2 P τ a b p = ∫ z : Fin 2 → ℝ, (mol2D_d2 ρ a b z : ℂ) * uPred P τ (p - z) := fun p => by
        unfold psiMode_d2
        have h := (integral_sub_left_eq_self (fun y => (mol2D_d2 ρ a b (p - y) : ℂ) * uPred P τ y) volume p).symm
        simp only [sub_sub_cancel] at h; exact h
      rw [show psiMode_d2 P τ a b = _ from funext hsub]
      let boxρ : Set (Fin 2 → ℝ) := Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-ρ) ρ
      refine continuous_of_dominated (bound := boxρ.indicator fun _ => K2_mol2D / (Real.pi * ρ ^ 4))
        (fun p => ((Complex.continuous_ofReal.comp (mol2D_d2_props hρ_pos a b).1).mul (hu_c.comp (continuous_const.sub continuous_id))).aestronglyMeasurable)
        (fun p => Eventually.of_forall fun z => ?_)
        ((integrableOn_const (C := K2_mol2D / (Real.pi * ρ ^ 4)) (isCompact_univ_pi fun _ => isCompact_Icc).measure_lt_top.ne).integrable_indicator (MeasurableSet.univ_pi fun _ => measurableSet_Icc))
        (Eventually.of_forall fun z => continuous_const.mul (hu_c.comp (continuous_id.sub continuous_const)))
      by_cases hz : z ∈ boxρ
      · rw [Set.indicator_of_mem hz, norm_mul, Complex.norm_real, Real.norm_eq_abs, hu_norm, mul_one]; exact (mol2D_d2_props hρ_pos a b).2.2.1 z
      · rw [Set.indicator_of_notMem hz, (mol2D_d2_props hρ_pos a b).2.1 z (normSq_ge_of_not_mem_box hρ_pos.le hz), Complex.ofReal_zero, zero_mul, norm_zero]
    · unfold psiMode
      calc ‖∫ y, (mol2D ρ (p - y) : ℂ) * uPred P τ y‖
          ≤ ∫ y, ‖(mol2D ρ (p - y) : ℂ) * uPred P τ y‖ := norm_integral_le_integral_norm _
        _ = ∫ y, mol2D ρ (p - y) := by
            congr 1; funext y; rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (mol2D_nonneg hρ_pos _), hu_norm, mul_one]
        _ = 1 := by rw [integral_sub_left_eq_self (mol2D ρ) volume p, integral_mol2D hρ_pos]
    · unfold psiMode_d1
      calc ‖∫ y, (mol2D_d1 ρ a (p - y) : ℂ) * uPred P τ y‖
          ≤ ∫ y, ‖(mol2D_d1 ρ a (p - y) : ℂ) * uPred P τ y‖ := norm_integral_le_integral_norm _
        _ = ∫ y, |mol2D_d1 ρ a (p - y)| := by
            congr 1; funext y; rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, hu_norm, mul_one]
        _ = ∫ z, |mol2D_d1 ρ a z| := integral_sub_left_eq_self (fun z => |mol2D_d1 ρ a z|) volume p
        _ ≤ K1_mol2D / ρ := (mol2D_d1_props hρ_pos a).2.2.2.2
        _ = K1_mol2D * τ := by dsimp only [ρ]; field_simp [hτ0.ne']
  have hpsi_d1_comm : ∀ (a : Fin 2) (p : Fin 2 → ℝ),
      psiMode_d1 P τ a p = ∫ y : Fin 2 → ℝ, (mol2D ρ (p - y) : ℂ) * (if a = 0 then uPred_d0 P τ y else uPred_d1 P τ y) :=
    fun a p => psiMode_d1_eq_conv hL hτ0 hτ1 P a p
  have hpsi_d2_comm : ∀ p : Fin 2 → ℝ,
      psiMode_d2 P τ 0 1 p = ∫ y : Fin 2 → ℝ, (mol2D_d1 ρ 1 (p - y) : ℂ) * uPred_d0 P τ y := fun p => by
    have hd1 : HasDerivAt (fun s : ℝ => psiMode_d1 P τ 0 (p + s • stdBasis2 1)) (psiMode_d2 P τ 0 1 p) 0 := hpsi_reg.2.2.2.2.2.2 0 1 p
    have hd2 : HasDerivAt (fun s : ℝ => ∫ y : Fin 2 → ℝ, (mol2D ρ ((p + s • stdBasis2 1) - y) : ℂ) * uPred_d0 P τ y)
        (∫ y : Fin 2 → ℝ, (mol2D_d1 ρ 1 (p - y) : ℂ) * uPred_d0 P τ y) 0 := by
      let boxP : Set (Fin 2 → ℝ) := Set.pi Set.univ fun i : Fin 2 => Set.Icc (p i - ρ - 1) (p i + ρ + 1)
      have hboxP_m : MeasurableSet boxP := MeasurableSet.univ_pi fun _ => measurableSet_Icc
      have hboxP_c : IsCompact boxP := isCompact_univ_pi fun _ => isCompact_Icc
      rcases hboxP_c.exists_bound_of_continuousOn hu_d0_c.continuousOn with ⟨Mu, hMu⟩
      let M : ℝ := (K1_mol2D / (Real.pi * ρ ^ 3)) * max Mu 0
      have hc0 : Continuous (fun y => (mol2D ρ ((p + (0 : ℝ) • stdBasis2 1) - y) : ℂ) * uPred_d0 P τ y) :=
        (Complex.continuous_ofReal.comp ((mol2D_continuous ρ).comp (continuous_const.sub continuous_id))).mul hu_d0_c
      have hres := hasDerivAt_integral_of_dominated_loc_of_deriv_le
        (F := fun (s : ℝ) y => (mol2D ρ ((p + s • stdBasis2 1) - y) : ℂ) * uPred_d0 P τ y)
        (F' := fun (s : ℝ) y => (mol2D_d1 ρ 1 ((p + s • stdBasis2 1) - y) : ℂ) * uPred_d0 P τ y)
        (bound := boxP.indicator fun _ => M) (Metric.ball_mem_nhds (0 : ℝ) zero_lt_one)
        (Eventually.of_forall fun s => ((Complex.continuous_ofReal.comp ((mol2D_continuous ρ).comp (continuous_const.sub continuous_id))).mul hu_d0_c).aestronglyMeasurable)
        (hc0.integrable_of_hasCompactSupport
          (HasCompactSupport.of_support_subset_isCompact hboxP_c fun y hy => by
            by_contra hnot; apply hy; dsimp only
            have hfar : ρ ^ 2 ≤ ((p + (0 : ℝ) • stdBasis2 1) - y) 0 ^ 2 + ((p + (0 : ℝ) • stdBasis2 1) - y) 1 ^ 2 := by
              simp only [zero_smul, add_zero]; exact normSq_sub_ge_of_not_mem_box1 hρ_pos.le hnot
            rw [mol2D_zero_of_normSq_ge hρ_pos hfar, Complex.ofReal_zero, zero_mul]))
        ((Complex.continuous_ofReal.comp ((mol2D_d1_props hρ_pos 1).1.comp (continuous_const.sub continuous_id))).mul hu_d0_c).aestronglyMeasurable
        (Eventually.of_forall fun y s hs => by
          have hs1 : |s| < 1 := by simpa [Metric.mem_ball, Real.dist_eq] using hs
          by_cases hy : y ∈ boxP
          · rw [Set.indicator_of_mem hy, norm_mul, Complex.norm_real, Real.norm_eq_abs]
            exact mul_le_mul ((mol2D_d1_props hρ_pos 1).2.2.1 _) ((hMu y hy).trans (le_max_left _ _)) (norm_nonneg _) (by unfold K1_mol2D; positivity)
          · rw [Set.indicator_of_notMem hy]
            have hfar : ρ ^ 2 ≤ ((p + s • stdBasis2 1) - y) 0 ^ 2 + ((p + s • stdBasis2 1) - y) 1 ^ 2 := by
              simp only [Pi.sub_apply, Pi.add_apply, Pi.smul_apply, smul_eq_mul, stdBasis2]
              simp only [boxP, Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hy
              rcases abs_lt.mp hs1 with ⟨hsl, hsr⟩
              rcases hy with ⟨i, h | h⟩ <;> fin_cases i <;> simp at h ⊢ <;>
                nlinarith [sq_nonneg (p 0 - y 0), sq_nonneg (p 1 + s - y 1)]
            rw [(mol2D_d1_props hρ_pos 1).2.1 _ hfar, Complex.ofReal_zero, zero_mul, norm_zero])
        ((integrableOn_const (C := M) (hboxP_c.measure_lt_top (μ := volume)).ne).integrable_indicator hboxP_m)
        (Eventually.of_forall fun y s _ => by
          have hreal : HasDerivAt (fun t : ℝ => mol2D ρ ((p + t • stdBasis2 1) - y)) (mol2D_d1 ρ 1 ((p + s • stdBasis2 1) - y)) s := by
            have hfn : (fun t : ℝ => mol2D ρ ((p + t • stdBasis2 1) - y)) =
                fun t => mol2D ρ (((p + s • stdBasis2 1) - y) + (t - s) • stdBasis2 1) := funext fun t => by
              congr 1; ext i; simp only [Pi.sub_apply, Pi.add_apply, Pi.smul_apply, smul_eq_mul]; ring
            rw [hfn]; exact hasDerivAt_comp_sub_self (mol2D_hasDerivAt_axis hρ_pos 1 ((p + s • stdBasis2 1) - y)) s
          exact (hasDerivAt_ofReal_comp hreal).mul_const (uPred_d0 P τ y))
      simpa only [zero_smul, add_zero] using hres.2
    have hfn : (fun s : ℝ => psiMode_d1 P τ 0 (p + s • stdBasis2 1)) =
        fun s => ∫ y : Fin 2 → ℝ, (mol2D ρ ((p + s • stdBasis2 1) - y) : ℂ) * uPred_d0 P τ y :=
      funext fun s => by simpa using hpsi_d1_comm 0 (p + s • stdBasis2 1)
    rw [hfn] at hd1
    exact hd1.unique hd2
  -- Core Bound 1: `‖∂₀ ∂₁ ψ‖_{L¹} ≤ C_mode * (τ D + τ D²)` via 1D Lagrangian IBP
  have hmixed_L1 : Integrable (fun p => ‖psiMode_d2 P τ 0 1 p‖) volume ∧
      ∫ p : Fin 2 → ℝ, ‖psiMode_d2 P τ 0 1 p‖ ≤ C_mode * (τ * D + τ * D ^ 2) := by
    have hwV_lip : ∀ t x₁ x₂, |wV_tau P τ t x₁ - wV_tau P τ t x₂| ≤ (60 * K1_mol2D * τ) * |x₁ - x₂| := fun t x₁ x₂ => by
      have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun x _ => (hV.2.2.2.1 t x).differentiableAt)
        (fun x _ => by rw [(hV.2.2.2.1 t x).deriv, Real.norm_eq_abs]; exact hV.2.2.2.2.1 t x)
        convex_univ (Set.mem_univ x₂) (Set.mem_univ x₁)
      simpa [Real.norm_eq_abs] using h
    have hsgV := flow1D_semigroup_and_lip hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip
    have hvarV := flow1D_variational_derivs hV.1 hV.2.1 hM.1 hM.2.2.1 hM.2.2.2 hV.2.2.1 hV.2.2.2.1 hV.2.2.2.2.1 hV.2.2.2.2.2
    have hcovV := fun s => flow1D_changeOfVariables_and_liouville hV.1 hV.2.1 hM.1 hM.2.2.1 hM.2.2.2 hV.2.2.1 hV.2.2.2.1 hV.2.2.2.2.1 hV.2.2.2.2.2 (-2) s
    have hlag_ibp : ∀ p : Fin 2 → ℝ,
        ∫ y : Fin 2 → ℝ, (mol2D_d1 ρ 1 (p - y) : ℂ) * ((phiVert_d0 P τ y : ℂ) * uPred P τ y) =
          ∫ y : Fin 2 → ℝ, ((mol2D_d1 ρ 0 (p - y) : ℂ) * ((vTauField P τ y * phiVert_d0 P τ y : ℝ) : ℂ) +
            (mol2D ρ (p - y) : ℂ) * (((1 / 2 : ℝ) * hTauField_d1 P τ 0 y : ℝ) : ℂ) +
            (mol2D ρ (p - y) : ℂ) * (2 * Real.pi * Complex.I *
              ((phiVert_d0 P τ y * ((1 + (vTauField P τ y) ^ 2) * phiHoriz_d1 P τ y +
                (1 / 2 : ℝ) * (1 - vTauField P τ y) * hTauField P τ y) : ℝ) : ℂ))) * uPred P τ y := by
      intro p
      let R0 : ℝ := ρ + 1
      have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
        continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
      have hvec_sw : Continuous (fun q : ℝ × ℝ => vec2 q.2 q.1) :=
        continuous_pi fun i => by fin_cases i; exact continuous_snd; exact continuous_fst
      have hflowV_c : Continuous (fun q : ℝ × ℝ => flowV P τ q.1 q.2) := hsgV.2.2.2.2.1 (-2)
      have hjacV_c : Continuous (fun q : ℝ × ℝ => jacV P τ q.1 q.2) := by
        have hrew : (fun q : ℝ × ℝ => jacV P τ q.1 q.2) = fun q => (flow1DJac (wV_tau P τ) (wVx_tau P τ) q.1 (-2) (flowV P τ q.1 q.2))⁻¹ :=
          funext fun q => by unfold jacV flowV; rw [hvarV.2.2.2.1, inv_inv]
        rw [hrew]; exact ((hvarV.2.2.2.2.2 (-2)).comp (continuous_fst.prodMk hflowV_c)).inv₀ fun q => (hvarV.1 _ _ _).ne'
      have hsupp0 : ∀ z : Fin 2 → ℝ, R0 ≤ |z 0| ∨ R0 ≤ |z 1| → mol2D ρ z = 0 ∧ mol2D_d1 ρ 0 z = 0 ∧ mol2D_d1 ρ 1 z = 0 := fun z hz => by
        have hge : ρ ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2 := by
          rcases hz with h | h
          · have : ρ ^ 2 ≤ |z 0| ^ 2 := pow_le_pow_left₀ hρ_pos.le (by dsimp only [R0] at h; linarith) 2
            rw [sq_abs] at this; nlinarith [sq_nonneg (z 1)]
          · have : ρ ^ 2 ≤ |z 1| ^ 2 := pow_le_pow_left₀ hρ_pos.le (by dsimp only [R0] at h; linarith) 2
            rw [sq_abs] at this; nlinarith [sq_nonneg (z 0)]
        exact ⟨mol2D_zero_of_normSq_ge hρ_pos hge, (mol2D_d1_props hρ_pos 0).2.1 z hge, (mol2D_d1_props hρ_pos 1).2.1 z hge⟩
      let gLag : ℝ → ℝ → ℝ := fun x₀ s => (1 / 2 : ℝ) * ∫ u in (-2 : ℝ)..s, hTauField_d1 P τ 0 (vec2 (flowV P τ u x₀) u) * jacV P τ u x₀
      have hgLag_eq : ∀ s x₀, phiVert_d0 P τ (vec2 (flowV P τ s x₀) s) * jacV P τ s x₀ = gLag x₀ s := fun s x₀ => by
        unfold phiVert_d0; dsimp only [gLag]
        have hinv : x0Tau P τ (flowV P τ s x₀) s = x₀ := hsgV.2.2.1 (-2) s x₀
        rw [vec2_zero, vec2_one, hinv]
        have hJ : jacV P τ s x₀ ≠ 0 := (hvarV.1 (-2) s x₀).ne'
        rw [mul_assoc, inv_mul_cancel₀ hJ, mul_one]
      have h1D_ibp : ∀ x₀ : ℝ,
          ∫ s in (p 1 - R0)..(p 1 + R0),
            (mol2D_d1 ρ 1 (p - vec2 (flowV P τ s x₀) s) : ℂ) * ((gLag x₀ s : ℂ) * uPred P τ (vec2 (flowV P τ s x₀) s)) =
          ∫ s in (p 1 - R0)..(p 1 + R0),
            ((mol2D_d1 ρ 0 (p - vec2 (flowV P τ s x₀) s) : ℂ) * ((vTauField P τ (vec2 (flowV P τ s x₀) s) * gLag x₀ s : ℝ) : ℂ) +
              (mol2D ρ (p - vec2 (flowV P τ s x₀) s) : ℂ) * (((1 / 2 : ℝ) * hTauField_d1 P τ 0 (vec2 (flowV P τ s x₀) s) * jacV P τ s x₀ : ℝ) : ℂ) +
              (mol2D ρ (p - vec2 (flowV P τ s x₀) s) : ℂ) * (2 * Real.pi * Complex.I *
                ((gLag x₀ s * ((1 + (vTauField P τ (vec2 (flowV P τ s x₀) s)) ^ 2) * phiHoriz_d1 P τ (vec2 (flowV P τ s x₀) s) +
                  (1 / 2 : ℝ) * (1 - vTauField P τ (vec2 (flowV P τ s x₀) s)) * hTauField P τ (vec2 (flowV P τ s x₀) s)) : ℝ) : ℂ))) *
            uPred P τ (vec2 (flowV P τ s x₀) s) := fun x₀ => by
        let X : ℝ → ℝ := fun s => flowV P τ s x₀
        let γ : ℝ → Fin 2 → ℝ := fun s => vec2 (X s) s
        have hXc : Continuous X := (flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) x₀).2.2.2.2.1
        have hXd : ∀ s, HasDerivAt X (-vTauField P τ (γ s)) s := fun s =>
          (flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) x₀).2.2.2.2.2 s
        have hγc : Continuous γ := hvec_c.comp (hXc.prodMk continuous_id)
        have hjac_x0 : Continuous (fun u : ℝ => jacV P τ u x₀) := by
          have h1 := hjacV_c.comp (continuous_id.prodMk (continuous_const (y := x₀)))
          exact h1
        have hφ_d : ∀ s, HasDerivAt (fun t => mol2D ρ (p - γ t))
            (vTauField P τ (γ s) * mol2D_d1 ρ 0 (p - γ s) - mol2D_d1 ρ 1 (p - γ s)) s := fun s => by
          have hfd := hasFDerivAt_fin2_of_partials (mol2D_d1_props hρ_pos 0).1 (mol2D_d1_props hρ_pos 1).1
            (fun z => by
              have h := hasDerivAt_comp_sub_self (mol2D_hasDerivAt_axis hρ_pos 0 z) (z 0)
              have hfn : (fun r => mol2D ρ (z + (r - z 0) • stdBasis2 0)) = fun r => mol2D ρ (vec2 r (z 1)) := funext fun r => by congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
              simpa [hfn] using h)
            (fun z => by
              have h := hasDerivAt_comp_sub_self (mol2D_hasDerivAt_axis hρ_pos 1 z) (z 1)
              have hfn : (fun r => mol2D ρ (z + (r - z 1) • stdBasis2 1)) = fun r => mol2D ρ (vec2 (z 0) r) := funext fun r => by congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
              simpa [hfn] using h) (p - γ s)
          have hγ_d : HasDerivAt (fun t => p - γ t) (vec2 (vTauField P τ (γ s)) (-1)) s := by
            have h0 : HasDerivAt (fun t => p 0 - X t) (vTauField P τ (γ s)) s :=
              ((hasDerivAt_const s (p 0)).sub (hXd s)).congr_deriv (by ring)
            have h1 : HasDerivAt (fun t => p 1 - t) (-1) s :=
              ((hasDerivAt_const s (p 1)).sub (hasDerivAt_id' s)).congr_deriv (by ring)
            have h2 := hasDerivAt_vec2 h0 h1
            have hfn : (fun t => vec2 (p 0 - X t) (p 1 - t)) = fun t => p - γ t :=
              funext fun t => by ext i; fin_cases i <;> simp [γ, vec2]
            rwa [hfn] at h2
          refine (hfd.comp_hasDerivAt s hγ_d).congr_deriv ?_
          rw [add_apply, smul_apply, smul_apply, ContinuousLinearMap.proj_apply, ContinuousLinearMap.proj_apply,
            smul_eq_mul, smul_eq_mul, vec2_zero, vec2_one]; ring
        have hg_d : ∀ s, HasDerivAt (gLag x₀) ((1 / 2 : ℝ) * hTauField_d1 P τ 0 (γ s) * jacV P τ s x₀) s := fun s => by
          have hc : Continuous (fun u => hTauField_d1 P τ 0 (γ u) * jacV P τ u x₀) :=
            ((hvh.2.1.2 0).comp hγc).mul hjac_x0
          have h := (intervalIntegral.integral_hasDerivAt_right (hc.intervalIntegrable (-2) s)
            (hc.stronglyMeasurableAtFilter volume (𝓝 s)) hc.continuousAt).const_mul (1 / 2 : ℝ)
          exact h.congr_deriv (by ring)
        have huγ_d : ∀ s, HasDerivAt (fun t => uPred P τ (γ t))
            (2 * Real.pi * Complex.I * (((1 + (vTauField P τ (γ s)) ^ 2) * phiHoriz_d1 P τ (γ s) +
              (1 / 2 : ℝ) * (1 - vTauField P τ (γ s)) * hTauField P τ (γ s) : ℝ) : ℂ) * uPred P τ (γ s)) s := fun s => by
          have hΦV_s : HasDerivAt (fun t => phiVert P τ (γ t)) ((1 / 2 : ℝ) * hTauField P τ (γ s)) s := by
            have hfn : (fun t => phiVert P τ (γ t)) = fun t => (1 / 2 : ℝ) * ∫ u in (-2 : ℝ)..t, hTauField P τ (γ u) := funext fun t => by
              unfold phiVert; dsimp only [γ, X]
              have hinv : x0Tau P τ (flowV P τ t x₀) t = x₀ := hsgV.2.2.1 (-2) t x₀
              rw [vec2_zero, vec2_one, hinv]
            rw [hfn]
            have hc : Continuous (fun u => hTauField P τ (γ u)) := hvh.2.1.1.comp hγc
            exact (intervalIntegral.integral_hasDerivAt_right (hc.intervalIntegrable (-2) s)
              (hc.stronglyMeasurableAtFilter volume (𝓝 s)) hc.continuousAt).const_mul (1 / 2 : ℝ)
          have hΦH_s : HasDerivAt (fun t => phiHoriz P τ (γ t))
              (-vTauField P τ (γ s) * phiHoriz_d0 P τ (γ s) + phiHoriz_d1 P τ (γ s)) s := by
            have hfd := hasFDerivAt_fin2_of_partials hder.1.2.2.1 hder.1.2.2.2.1
              (fun z => by
                have h := hasDerivAt_comp_sub_self (hder.2 z).1 (z 0)
                have hfn : (fun r => phiHoriz P τ (z + (r - z 0) • stdBasis2 0)) = fun r => phiHoriz P τ (vec2 r (z 1)) := funext fun r => by congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
                rw [hfn] at h; exact h)
              (fun z => by
                have h := hasDerivAt_comp_sub_self (hder.2 z).2.1 (z 1)
                have hfn : (fun r => phiHoriz P τ (z + (r - z 1) • stdBasis2 1)) = fun r => phiHoriz P τ (vec2 (z 0) r) := funext fun r => by congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
                rw [hfn] at h; exact h) (γ s)
            have hγ_d : HasDerivAt γ (vec2 (-vTauField P τ (γ s)) 1) s :=
              hasDerivAt_vec2 (hXd s) (hasDerivAt_id' s)
            refine (hfd.comp_hasDerivAt s hγ_d).congr_deriv ?_
            rw [add_apply, smul_apply, smul_apply, ContinuousLinearMap.proj_apply, ContinuousLinearMap.proj_apply,
              smul_eq_mul, smul_eq_mul, vec2_zero, vec2_one]; ring
          have hsum := hΦH_s.add hΦV_s
          have hsum_val : -vTauField P τ (γ s) * phiHoriz_d0 P τ (γ s) + phiHoriz_d1 P τ (γ s) + (1 / 2 : ℝ) * hTauField P τ (γ s) =
              (1 + (vTauField P τ (γ s)) ^ 2) * phiHoriz_d1 P τ (γ s) + (1 / 2 : ℝ) * (1 - vTauField P τ (γ s)) * hTauField P τ (γ s) := by
            unfold phiHoriz_d0; ring
          rw [hsum_val] at hsum
          have hexp := (((hasDerivAt_ofReal_comp hsum).const_mul (2 * (Real.pi : ℂ))).mul_const Complex.I).cexp
          exact hexp.congr_deriv (by unfold uPred; dsimp only [Pi.add_apply]; ring)
        have htot_d : ∀ s ∈ Set.uIcc (p 1 - R0) (p 1 + R0),
            HasDerivAt (fun t => (mol2D ρ (p - γ t) : ℂ) * ((gLag x₀ t : ℂ) * uPred P τ (γ t)))
              (((vTauField P τ (γ s) * mol2D_d1 ρ 0 (p - γ s) - mol2D_d1 ρ 1 (p - γ s) : ℝ) : ℂ) * ((gLag x₀ s : ℂ) * uPred P τ (γ s)) +
                (mol2D ρ (p - γ s) : ℂ) * ((((1 / 2 : ℝ) * hTauField_d1 P τ 0 (γ s) * jacV P τ s x₀ : ℝ) : ℂ) * uPred P τ (γ s) +
                  (gLag x₀ s : ℂ) * (2 * Real.pi * Complex.I * (((1 + (vTauField P τ (γ s)) ^ 2) * phiHoriz_d1 P τ (γ s) +
                    (1 / 2 : ℝ) * (1 - vTauField P τ (γ s)) * hTauField P τ (γ s) : ℝ) : ℂ) * uPred P τ (γ s)))) s := fun s _ =>
          (hasDerivAt_ofReal_comp (hφ_d s)).mul
            ((hasDerivAt_ofReal_comp (hg_d s)).mul (huγ_d s))
        have hgc : Continuous (gLag x₀) := continuous_const.mul (intervalIntegral.continuous_primitive
          (fun a b => (((hvh.2.1.2 0).comp hγc).mul hjac_x0).intervalIntegrable a b) (-2))
        have htot_c : Continuous (fun s =>
            ((vTauField P τ (γ s) * mol2D_d1 ρ 0 (p - γ s) - mol2D_d1 ρ 1 (p - γ s) : ℝ) : ℂ) * ((gLag x₀ s : ℂ) * uPred P τ (γ s)) +
              (mol2D ρ (p - γ s) : ℂ) * ((((1 / 2 : ℝ) * hTauField_d1 P τ 0 (γ s) * jacV P τ s x₀ : ℝ) : ℂ) * uPred P τ (γ s) +
                (gLag x₀ s : ℂ) * (2 * Real.pi * Complex.I * (((1 + (vTauField P τ (γ s)) ^ 2) * phiHoriz_d1 P τ (γ s) +
                  (1 / 2 : ℝ) * (1 - vTauField P τ (γ s)) * hTauField P τ (γ s) : ℝ) : ℂ) * uPred P τ (γ s)))) := by
          have hφ1 : Continuous (fun s => ((vTauField P τ (γ s) * mol2D_d1 ρ 0 (p - γ s) - mol2D_d1 ρ 1 (p - γ s) : ℝ) : ℂ)) :=
            Complex.continuous_ofReal.comp (((hvh.1.1.1.comp hγc).mul ((mol2D_d1_props hρ_pos 0).1.comp (continuous_const.sub hγc))).sub
              ((mol2D_d1_props hρ_pos 1).1.comp (continuous_const.sub hγc)))
          exact (hφ1.mul ((Complex.continuous_ofReal.comp hgc).mul (hu_c.comp hγc))).add
            ((Complex.continuous_ofReal.comp ((mol2D_continuous ρ).comp (continuous_const.sub hγc))).mul
              (((Complex.continuous_ofReal.comp ((continuous_const.mul ((hvh.2.1.2 0).comp hγc)).mul hjac_x0)).mul (hu_c.comp hγc)).add
                ((Complex.continuous_ofReal.comp hgc).mul ((continuous_const.mul (Complex.continuous_ofReal.comp
                  (((continuous_const.add ((hvh.1.1.1.comp hγc).pow 2)).mul (hder.1.2.2.2.1.comp hγc)).add
                    ((continuous_const.mul (continuous_const.sub (hvh.1.1.1.comp hγc))).mul (hvh.2.1.1.comp hγc))))).mul (hu_c.comp hγc)))))
        have hint_tot := htot_c.intervalIntegrable (μ := volume) (p 1 - R0) (p 1 + R0)
        have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt htot_d hint_tot
        have hbdL : mol2D ρ (p - γ (p 1 - R0)) = 0 := (hsupp0 (p - γ (p 1 - R0)) (Or.inr (by simp [γ, vec2, abs_of_pos (by linarith : 0 < R0)]))).1
        have hbdR : mol2D ρ (p - γ (p 1 + R0)) = 0 := (hsupp0 (p - γ (p 1 + R0)) (Or.inr (by simp [γ, vec2, abs_of_pos (by linarith : 0 < R0)]))).1
        rw [hbdL, hbdR, Complex.ofReal_zero, zero_mul, zero_mul, sub_self] at hftc
        have hsplit : ∀ s, (((vTauField P τ (γ s) * mol2D_d1 ρ 0 (p - γ s) - mol2D_d1 ρ 1 (p - γ s) : ℝ) : ℂ) * ((gLag x₀ s : ℂ) * uPred P τ (γ s)) +
            (mol2D ρ (p - γ s) : ℂ) * ((((1 / 2 : ℝ) * hTauField_d1 P τ 0 (γ s) * jacV P τ s x₀ : ℝ) : ℂ) * uPred P τ (γ s) +
              (gLag x₀ s : ℂ) * (2 * Real.pi * Complex.I * (((1 + (vTauField P τ (γ s)) ^ 2) * phiHoriz_d1 P τ (γ s) +
                (1 / 2 : ℝ) * (1 - vTauField P τ (γ s)) * hTauField P τ (γ s) : ℝ) : ℂ) * uPred P τ (γ s)))) =
          ((mol2D_d1 ρ 0 (p - γ s) : ℂ) * ((vTauField P τ (γ s) * gLag x₀ s : ℝ) : ℂ) +
            (mol2D ρ (p - γ s) : ℂ) * (((1 / 2 : ℝ) * hTauField_d1 P τ 0 (γ s) * jacV P τ s x₀ : ℝ) : ℂ) +
            (mol2D ρ (p - γ s) : ℂ) * (2 * Real.pi * Complex.I *
              ((gLag x₀ s * ((1 + (vTauField P τ (γ s)) ^ 2) * phiHoriz_d1 P τ (γ s) +
                (1 / 2 : ℝ) * (1 - vTauField P τ (γ s)) * hTauField P τ (γ s)) : ℝ) : ℂ))) * uPred P τ (γ s) -
          (mol2D_d1 ρ 1 (p - γ s) : ℂ) * ((gLag x₀ s : ℂ) * uPred P τ (γ s)) := fun s => by push_cast; ring
        simp_rw [hsplit] at hftc
        have hci_L : IntervalIntegrable (fun s => (mol2D_d1 ρ 1 (p - γ s) : ℂ) * ((gLag x₀ s : ℂ) * uPred P τ (γ s))) volume (p 1 - R0) (p 1 + R0) :=
          ((Complex.continuous_ofReal.comp ((mol2D_d1_props hρ_pos 1).1.comp (continuous_const.sub hγc))).mul
            ((Complex.continuous_ofReal.comp hgc).mul (hu_c.comp hγc))).intervalIntegrable _ _
        have hci_R : IntervalIntegrable (fun s => ((mol2D_d1 ρ 0 (p - γ s) : ℂ) * ((vTauField P τ (γ s) * gLag x₀ s : ℝ) : ℂ) +
            (mol2D ρ (p - γ s) : ℂ) * (((1 / 2 : ℝ) * hTauField_d1 P τ 0 (γ s) * jacV P τ s x₀ : ℝ) : ℂ) +
            (mol2D ρ (p - γ s) : ℂ) * (2 * Real.pi * Complex.I *
              ((gLag x₀ s * ((1 + (vTauField P τ (γ s)) ^ 2) * phiHoriz_d1 P τ (γ s) +
                (1 / 2 : ℝ) * (1 - vTauField P τ (γ s)) * hTauField P τ (γ s)) : ℝ) : ℂ))) * uPred P τ (γ s)) volume (p 1 - R0) (p 1 + R0) := by
          have h := hint_tot.add hci_L
          exact ⟨h.1.congr_fun (fun s _ => by change _ + _ = _; rw [hsplit s, sub_add_cancel]) measurableSet_Ioc,
            h.2.congr_fun (fun s _ => by change _ + _ = _; rw [hsplit s, sub_add_cancel]) measurableSet_Ioc⟩
        rw [intervalIntegral.integral_sub hci_R hci_L] at hftc
        exact (sub_eq_zero.mp hftc).symm
      let R_x0 : ℝ := |p 0| + R0 + (|p 1| + R0 + 2) + 2
      have hRx0_supp : ∀ s ∈ Set.Icc (p 1 - R0) (p 1 + R0), ∀ x₀ : ℝ, R_x0 ≤ |x₀| →
          R0 ≤ |(p - vec2 (flowV P τ s x₀) s) 0| := fun s hs x₀ hx₀ => by
        have hlip := (flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) x₀).2.2.2.1 s (-2)
        rw [(flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) x₀).2.2.1] at hlip
        have hs_b : |s - (-2)| ≤ |p 1| + R0 + 2 := by
          rcases hs with ⟨h1, h2⟩; rw [abs_le]
          exact ⟨by linarith [neg_le_abs (p 1)], by linarith [le_abs_self (p 1)]⟩
        have hmv : |flowV P τ s x₀ - x₀| ≤ |p 1| + R0 + 2 := by
          have h01 : 3 * τ ≤ 1 := by linarith
          calc |flowV P τ s x₀ - x₀| ≤ (3 * τ) * |s - (-2)| := hlip
            _ ≤ 1 * (|p 1| + R0 + 2) := mul_le_mul h01 hs_b (abs_nonneg _) zero_le_one
            _ = |p 1| + R0 + 2 := one_mul _
        rw [Pi.sub_apply, vec2_zero]
        have htri1 := abs_sub_abs_le_abs_sub x₀ (flowV P τ s x₀)
        have htri2 := abs_sub_abs_le_abs_sub (flowV P τ s x₀) (p 0)
        rw [abs_sub_comm x₀ (flowV P τ s x₀)] at htri1
        rw [abs_sub_comm (p 0) (flowV P τ s x₀)]
        dsimp only [R_x0] at hx₀; linarith
      have hpull : ∀ (F : (Fin 2 → ℝ) → ℂ), Continuous F →
          (∀ y, R0 ≤ |p 0 - y 0| ∨ R0 ≤ |p 1 - y 1| → F y = 0) →
          ∫ y : Fin 2 → ℝ, F y = ∫ x₀ in Set.Icc (-R_x0) R_x0, ∫ s in (p 1 - R0)..(p 1 + R0),
            F (vec2 (flowV P τ s x₀) s) * (jacV P τ s x₀ : ℂ) := fun F hFc hFs => by
        have hFp_i : Integrable (fun q : ℝ × ℝ => F (vec2 q.1 q.2)) volume := by
          refine (hFc.comp hvec_c).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
            ((isCompact_Icc (a := p 0 - R0) (b := p 0 + R0)).prod (isCompact_Icc (a := p 1 - R0) (b := p 1 + R0))) fun q hq => ?_)
          by_contra hn; apply hq; apply hFs
          simp only [Set.mem_prod, Set.mem_Icc, not_and_or, not_le] at hn
          rcases hn with (h | h) | (h | h)
          · left; simp [vec2]; exact le_trans (by linarith) (le_abs_self _)
          · left; simp [vec2]; exact le_trans (by linarith) (neg_le_abs _)
          · right; simp [vec2]; exact le_trans (by linarith) (le_abs_self _)
          · right; simp [vec2]; exact le_trans (by linarith) (neg_le_abs _)
        have hto : ∫ y : Fin 2 → ℝ, F y = ∫ s : ℝ, ∫ x : ℝ, F (vec2 x s) := by
          have h1 : F = fun y : Fin 2 → ℝ => F (vec2 (fin2EquivProd y).1 (fin2EquivProd y).2) := funext fun y => by
            rw [vec2_fin2EquivProd]
          conv_lhs => rw [h1]
          rw [fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => F (vec2 q.1 q.2)),
            Measure.volume_eq_prod, integral_prod_symm _ (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hFp_i)]
        rw [hto]
        have hs_trim : ∫ s : ℝ, ∫ x : ℝ, F (vec2 x s) = ∫ s in Set.Icc (p 1 - R0) (p 1 + R0), ∫ x : ℝ, F (vec2 x s) := by
          rw [← integral_indicator measurableSet_Icc]; congr 1; funext s
          by_cases hs : s ∈ Set.Icc (p 1 - R0) (p 1 + R0)
          · rw [Set.indicator_of_mem hs]
          · rw [Set.indicator_of_notMem hs]
            simp only [Set.mem_Icc, not_and_or, not_le] at hs
            have hz : ∀ x : ℝ, F (vec2 x s) = 0 := fun x => hFs _ (Or.inr (by rcases hs with h | h; simp [vec2]; exact le_trans (by linarith) (le_abs_self _); simp [vec2]; exact le_trans (by linarith) (neg_le_abs _)))
            simp [hz]
        rw [hs_trim]
        have hcovC : ∀ s ∈ Set.Icc (p 1 - R0) (p 1 + R0),
            ∫ x : ℝ, F (vec2 x s) = ∫ x₀ in Set.Icc (-R_x0) R_x0, F (vec2 (flowV P τ s x₀) s) * (jacV P τ s x₀ : ℂ) := fun s hs => by
          have hre := (hcovV s).2.1 (fun x => (F (vec2 x s)).re)
          have him := (hcovV s).2.1 (fun x => (F (vec2 x s)).im)
          have hFx_c : Continuous (fun x : ℝ => F (vec2 x s)) :=
            hFc.comp (hvec_c.comp (continuous_id.prodMk continuous_const))
          have hFx_i : Integrable (fun x : ℝ => F (vec2 x s)) volume :=
            hFx_c.integrable_of_hasCompactSupport
              (HasCompactSupport.of_support_subset_isCompact (isCompact_Icc (a := p 0 - R0) (b := p 0 + R0)) fun x hx => by
                by_contra hn; apply hx; dsimp only; apply hFs; left
                simp only [Set.mem_Icc, not_and_or, not_le] at hn; simp [vec2]
                rcases hn with h | h; exact le_trans (by linarith) (le_abs_self _); exact le_trans (by linarith) (neg_le_abs _))
          have hflow_s : Continuous (fun x₀ : ℝ => flowV P τ s x₀) := by
            have h1 := hflowV_c.comp ((continuous_const (y := s)).prodMk continuous_id)
            exact h1
          have hjac_s : Continuous (fun x₀ : ℝ => jacV P τ s x₀) := by
            have h1 := hjacV_c.comp ((continuous_const (y := s)).prodMk continuous_id)
            exact h1
          have hGx_c : Continuous (fun x₀ : ℝ => F (vec2 (flowV P τ s x₀) s) * (jacV P τ s x₀ : ℂ)) :=
            (hFc.comp (hvec_sw.comp (continuous_const.prodMk hflow_s))).mul (Complex.continuous_ofReal.comp hjac_s)
          have hGx_i : Integrable (fun x₀ : ℝ => F (vec2 (flowV P τ s x₀) s) * (jacV P τ s x₀ : ℂ)) volume :=
            hGx_c.integrable_of_hasCompactSupport
              (HasCompactSupport.of_support_subset_isCompact (isCompact_Icc (a := -R_x0) (b := R_x0)) fun x₀ hx₀ => by
                by_contra hn; apply hx₀; dsimp only
                simp only [Set.mem_Icc, not_and_or, not_le] at hn
                have habs : R_x0 ≤ |x₀| := by rcases hn with h | h; exact le_trans (by linarith) (neg_le_abs _); exact le_trans (by linarith) (le_abs_self _)
                rw [hFs _ (Or.inl (by simpa [Pi.sub_apply] using hRx0_supp s hs x₀ habs)), zero_mul])
          have hfull_C : ∫ x : ℝ, F (vec2 x s) = ∫ x₀ : ℝ, F (vec2 (flowV P τ s x₀) s) * (jacV P τ s x₀ : ℂ) := by
            apply Complex.ext
            · rw [← Complex.reCLM_apply, ← Complex.reCLM_apply,
                ← Complex.reCLM.integral_comp_comm hFx_i, ← Complex.reCLM.integral_comp_comm hGx_i]
              simp only [Complex.reCLM_apply]
              rw [hre]; congr 1; funext x₀; simp [Complex.mul_re, flowV, jacV]
            · rw [← Complex.imCLM_apply, ← Complex.imCLM_apply,
                ← Complex.imCLM.integral_comp_comm hFx_i, ← Complex.imCLM.integral_comp_comm hGx_i]
              simp only [Complex.imCLM_apply]
              rw [him]; congr 1; funext x₀; simp [Complex.mul_im, flowV, jacV]
          rw [hfull_C, ← integral_indicator measurableSet_Icc]
          congr 1; funext x₀
          by_cases hx₀ : x₀ ∈ Set.Icc (-R_x0) R_x0
          · rw [Set.indicator_of_mem hx₀]
          · rw [Set.indicator_of_notMem hx₀]
            simp only [Set.mem_Icc, not_and_or, not_le] at hx₀
            have habs : R_x0 ≤ |x₀| := by rcases hx₀ with h | h; exact le_trans (by linarith) (neg_le_abs _); exact le_trans (by linarith) (le_abs_self _)
            rw [hFs _ (Or.inl (by simpa [Pi.sub_apply] using hRx0_supp s hs x₀ habs)), zero_mul]
        rw [setIntegral_congr_fun measurableSet_Icc hcovC]
        have hcomp_c : Continuous (fun q : ℝ × ℝ => F (vec2 (flowV P τ q.1 q.2) q.1) * (jacV P τ q.1 q.2 : ℂ)) :=
          (hFc.comp (hvec_sw.comp (continuous_fst.prodMk hflowV_c))).mul (Complex.continuous_ofReal.comp hjacV_c)
        have hci : Integrable (fun q : ℝ × ℝ => F (vec2 (flowV P τ q.1 q.2) q.1) * (jacV P τ q.1 q.2 : ℂ))
            ((volume.restrict (Set.Icc (p 1 - R0) (p 1 + R0))).prod (volume.restrict (Set.Icc (-R_x0) R_x0))) := by
          rw [Measure.prod_restrict]; exact hcomp_c.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
        rw [integral_integral_swap hci]
        refine setIntegral_congr_fun measurableSet_Icc fun x₀ _ => ?_
        rw [intervalIntegral.integral_of_le (by linarith), integral_Icc_eq_integral_Ioc]
      have hF1_c : Continuous (fun y : Fin 2 → ℝ => (mol2D_d1 ρ 1 (p - y) : ℂ) * ((phiVert_d0 P τ y : ℂ) * uPred P τ y)) :=
        (Complex.continuous_ofReal.comp ((mol2D_d1_props hρ_pos 1).1.comp (continuous_const.sub continuous_id))).mul
          ((Complex.continuous_ofReal.comp hder.1.2.2.2.2.1).mul hu_c)
      have hF2_c : Continuous (fun y : Fin 2 → ℝ => ((mol2D_d1 ρ 0 (p - y) : ℂ) * ((vTauField P τ y * phiVert_d0 P τ y : ℝ) : ℂ) +
            (mol2D ρ (p - y) : ℂ) * (((1 / 2 : ℝ) * hTauField_d1 P τ 0 y : ℝ) : ℂ) +
            (mol2D ρ (p - y) : ℂ) * (2 * Real.pi * Complex.I *
              ((phiVert_d0 P τ y * ((1 + (vTauField P τ y) ^ 2) * phiHoriz_d1 P τ y +
                (1 / 2 : ℝ) * (1 - vTauField P τ y) * hTauField P τ y) : ℝ) : ℂ))) * uPred P τ y) :=
        ((((Complex.continuous_ofReal.comp ((mol2D_d1_props hρ_pos 0).1.comp (continuous_const.sub continuous_id))).mul
          (Complex.continuous_ofReal.comp (hvh.1.1.1.mul hder.1.2.2.2.2.1))).add
          ((Complex.continuous_ofReal.comp ((mol2D_continuous ρ).comp (continuous_const.sub continuous_id))).mul
            (Complex.continuous_ofReal.comp (continuous_const.mul (hvh.2.1.2 0))))).add
          ((Complex.continuous_ofReal.comp ((mol2D_continuous ρ).comp (continuous_const.sub continuous_id))).mul
            (continuous_const.mul (Complex.continuous_ofReal.comp (hder.1.2.2.2.2.1.mul
              (((continuous_const.add (hvh.1.1.1.pow 2)).mul hder.1.2.2.2.1).add
                ((continuous_const.mul (continuous_const.sub hvh.1.1.1)).mul hvh.2.1.1))))))).mul hu_c
      rw [hpull _ hF1_c (fun y hy => by rw [(hsupp0 (p - y) hy).2.2, Complex.ofReal_zero, zero_mul]),
          hpull _ hF2_c (fun y hy => by have h0 := hsupp0 (p - y) hy; rw [h0.1, h0.2.1, Complex.ofReal_zero]; simp)]
      refine setIntegral_congr_fun measurableSet_Icc fun x₀ _ => ?_
      have hlhs : ∫ s in (p 1 - R0)..(p 1 + R0),
          (mol2D_d1 ρ 1 (p - vec2 (flowV P τ s x₀) s) : ℂ) * ((phiVert_d0 P τ (vec2 (flowV P τ s x₀) s) : ℂ) * uPred P τ (vec2 (flowV P τ s x₀) s)) * (jacV P τ s x₀ : ℂ) =
          ∫ s in (p 1 - R0)..(p 1 + R0),
          (mol2D_d1 ρ 1 (p - vec2 (flowV P τ s x₀) s) : ℂ) * ((gLag x₀ s : ℂ) * uPred P τ (vec2 (flowV P τ s x₀) s)) :=
        intervalIntegral.integral_congr fun s _ => by rw [← hgLag_eq s x₀]; push_cast; ring
      have hrhs : ∫ s in (p 1 - R0)..(p 1 + R0),
          ((mol2D_d1 ρ 0 (p - vec2 (flowV P τ s x₀) s) : ℂ) * ((vTauField P τ (vec2 (flowV P τ s x₀) s) * phiVert_d0 P τ (vec2 (flowV P τ s x₀) s) : ℝ) : ℂ) +
            (mol2D ρ (p - vec2 (flowV P τ s x₀) s) : ℂ) * (((1 / 2 : ℝ) * hTauField_d1 P τ 0 (vec2 (flowV P τ s x₀) s) : ℝ) : ℂ) +
            (mol2D ρ (p - vec2 (flowV P τ s x₀) s) : ℂ) * (2 * Real.pi * Complex.I *
              ((phiVert_d0 P τ (vec2 (flowV P τ s x₀) s) * ((1 + (vTauField P τ (vec2 (flowV P τ s x₀) s)) ^ 2) * phiHoriz_d1 P τ (vec2 (flowV P τ s x₀) s) +
                (1 / 2 : ℝ) * (1 - vTauField P τ (vec2 (flowV P τ s x₀) s)) * hTauField P τ (vec2 (flowV P τ s x₀) s)) : ℝ) : ℂ))) *
            uPred P τ (vec2 (flowV P τ s x₀) s) * (jacV P τ s x₀ : ℂ) =
          ∫ s in (p 1 - R0)..(p 1 + R0),
          ((mol2D_d1 ρ 0 (p - vec2 (flowV P τ s x₀) s) : ℂ) * ((vTauField P τ (vec2 (flowV P τ s x₀) s) * gLag x₀ s : ℝ) : ℂ) +
            (mol2D ρ (p - vec2 (flowV P τ s x₀) s) : ℂ) * (((1 / 2 : ℝ) * hTauField_d1 P τ 0 (vec2 (flowV P τ s x₀) s) * jacV P τ s x₀ : ℝ) : ℂ) +
            (mol2D ρ (p - vec2 (flowV P τ s x₀) s) : ℂ) * (2 * Real.pi * Complex.I *
              ((gLag x₀ s * ((1 + (vTauField P τ (vec2 (flowV P τ s x₀) s)) ^ 2) * phiHoriz_d1 P τ (vec2 (flowV P τ s x₀) s) +
                (1 / 2 : ℝ) * (1 - vTauField P τ (vec2 (flowV P τ s x₀) s)) * hTauField P τ (vec2 (flowV P τ s x₀) s)) : ℝ) : ℂ))) *
            uPred P τ (vec2 (flowV P τ s x₀) s) :=
        intervalIntegral.integral_congr fun s _ => by rw [← hgLag_eq s x₀]; push_cast; ring
      rw [hlhs, hrhs]; exact h1D_ibp x₀
    let g1 : (Fin 2 → ℝ) → ℝ := fun y => (2 * Real.pi) * ((1 / 2 : ℝ) * hTauField P τ y + |vTauField P τ y * phiHoriz_d1 P τ y|)
    let g2 : (Fin 2 → ℝ) → ℝ := fun y => (2 * Real.pi) * |vTauField P τ y * phiVert_d0 P τ y|
    let g3 : (Fin 2 → ℝ) → ℝ := fun y => (2 * Real.pi) * ((1 / 2 : ℝ) * |hTauField_d1 P τ 0 y| +
        (2 * Real.pi) * (2 * (|phiVert_d0 P τ y| * |phiHoriz_d1 P τ y|) + |phiVert_d0 P τ y| * hTauField P τ y))
    have hg1_i : Integrable g1 volume := ((hvh.2.2.2.2.2.2.2.1.1.const_mul (1 / 2 : ℝ)).add htr.2.2.2.1.1).const_mul (2 * Real.pi)
    have hg2_i : Integrable g2 volume := htr.2.2.2.2.1.1.const_mul (2 * Real.pi)
    have hg3_i : Integrable g3 volume := (((hvh.2.2.2.2.2.2.1 0).1.abs.const_mul (1 / 2 : ℝ)).add
      (((htr.2.2.1.1.const_mul 2).add htr.2.2.2.2.2.1).const_mul (2 * Real.pi))).const_mul (2 * Real.pi)
    have hmol_i : Integrable (mol2D ρ) volume :=
      (mol2D_continuous ρ).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
        (isCompact_univ_pi fun _ => isCompact_Icc (a := -ρ) (b := ρ)) fun z hz => by
          by_contra hn; apply hz; exact mol2D_zero_of_normSq_ge hρ_pos (normSq_ge_of_not_mem_box hρ_pos.le hn))
    have hy1 := conv2D_L1_nonneg_bound (mol2D_d1_props hρ_pos 1).1.abs (mol2D_d1_props hρ_pos 1).2.2.2.1.abs
      (fun _ => abs_nonneg _) hg1_i (fun y => mul_nonneg (by positivity) (add_nonneg (mul_nonneg (by norm_num) (hvh.2.2.2.2.1 y).1) (abs_nonneg _)))
    have hy2 := conv2D_L1_nonneg_bound (mol2D_d1_props hρ_pos 0).1.abs (mol2D_d1_props hρ_pos 0).2.2.2.1.abs
      (fun _ => abs_nonneg _) hg2_i (fun _ => mul_nonneg (by positivity) (abs_nonneg _))
    have hy3 := conv2D_L1_nonneg_bound (mol2D_continuous ρ) hmol_i (mol2D_nonneg hρ_pos) hg3_i
      (fun y => mul_nonneg (by positivity) (add_nonneg (mul_nonneg (by norm_num) (abs_nonneg _))
        (mul_nonneg (by positivity) (add_nonneg (mul_nonneg (by norm_num) (mul_nonneg (abs_nonneg _) (abs_nonneg _)))
          (mul_nonneg (abs_nonneg _) (hvh.2.2.2.2.1 y).1)))))
    have hpt_mix : ∀ p : Fin 2 → ℝ, ‖psiMode_d2 P τ 0 1 p‖ ≤
        conv2D (fun z => |mol2D_d1 ρ 1 z|) g1 p + conv2D (fun z => |mol2D_d1 ρ 0 z|) g2 p + conv2D (mol2D ρ) g3 p := by
      intro p
      rw [hpsi_d2_comm p]
      have hsplit_u : ∀ y, (mol2D_d1 ρ 1 (p - y) : ℂ) * uPred_d0 P τ y =
          (2 * Real.pi * Complex.I) * ((mol2D_d1 ρ 1 (p - y) : ℂ) * ((phiVert_d0 P τ y : ℂ) * uPred P τ y)) +
          (2 * Real.pi * Complex.I) * ((mol2D_d1 ρ 1 (p - y) : ℂ) *
            ((((1 / 2 : ℝ) * hTauField P τ y - vTauField P τ y * phiHoriz_d1 P τ y : ℝ) : ℂ) * uPred P τ y)) := fun y => by
        unfold uPred_d0 phiHoriz_d0; push_cast; ring
      have hci_comp : ∀ (F : (Fin 2 → ℝ) → ℂ), Continuous F →
          Integrable (fun y => (mol2D_d1 ρ 1 (p - y) : ℂ) * F y) volume := fun F hFc => by
        have hcc : Continuous (fun y => (mol2D_d1 ρ 1 (p - y) : ℂ) * F y) :=
          (Complex.continuous_ofReal.comp ((mol2D_d1_props hρ_pos 1).1.comp (continuous_const.sub continuous_id))).mul hFc
        exact hcc.integrable_of_hasCompactSupport
          (HasCompactSupport.of_support_subset_isCompact (isCompact_univ_pi fun i => isCompact_Icc (a := p i - ρ) (b := p i + ρ)) fun y hy => by
            by_contra hn; apply hy; dsimp only
            rw [(mol2D_d1_props hρ_pos 1).2.1 _ (normSq_sub_ge_of_not_mem_box hρ_pos.le hn), Complex.ofReal_zero, zero_mul])
      simp_rw [hsplit_u]
      have hia : Integrable (fun y => (2 * Real.pi * Complex.I) * ((mol2D_d1 ρ 1 (p - y) : ℂ) * ((phiVert_d0 P τ y : ℂ) * uPred P τ y))) volume :=
        (hci_comp (fun y => (phiVert_d0 P τ y : ℂ) * uPred P τ y) ((Complex.continuous_ofReal.comp hder.1.2.2.2.2.1).mul hu_c)).const_mul _
      have hib : Integrable (fun y => (2 * Real.pi * Complex.I) * ((mol2D_d1 ρ 1 (p - y) : ℂ) *
          ((((1 / 2 : ℝ) * hTauField P τ y - vTauField P τ y * phiHoriz_d1 P τ y : ℝ) : ℂ) * uPred P τ y))) volume :=
        (hci_comp (fun y => ((((1 / 2 : ℝ) * hTauField P τ y - vTauField P τ y * phiHoriz_d1 P τ y : ℝ) : ℂ) * uPred P τ y))
          ((Complex.continuous_ofReal.comp ((continuous_const.mul hvh.2.1.1).sub (hvh.1.1.1.mul hder.1.2.2.2.1))).mul hu_c)).const_mul _
      rw [integral_add hia hib, integral_const_mul, integral_const_mul, hlag_ibp p]
      have hg2_m : Integrable (fun y => |mol2D_d1 ρ 0 (p - y)| * g2 y) volume :=
        (hg2_i.const_mul (K1_mol2D / (Real.pi * ρ ^ 3))).mono'
          (((mol2D_d1_props hρ_pos 0).1.comp (continuous_const.sub continuous_id)).abs.aestronglyMeasurable.mul hg2_i.aestronglyMeasurable)
          (Eventually.of_forall fun y => by
            have hg2nn : 0 ≤ g2 y := mul_nonneg (by positivity) (abs_nonneg _)
            rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (abs_nonneg _) hg2nn)]
            exact mul_le_mul_of_nonneg_right ((mol2D_d1_props hρ_pos 0).2.2.1 _) hg2nn)
      have hg3_m : Integrable (fun y => mol2D ρ (p - y) * g3 y) volume :=
        (hg3_i.const_mul (7 / (Real.pi * ρ ^ 2))).mono'
          (((mol2D_continuous ρ).comp (continuous_const.sub continuous_id)).aestronglyMeasurable.mul hg3_i.aestronglyMeasurable)
          (Eventually.of_forall fun y => by
            have hg3nn : 0 ≤ g3 y := mul_nonneg (by positivity) (add_nonneg (mul_nonneg (by norm_num) (abs_nonneg _))
              (mul_nonneg (by positivity) (add_nonneg (mul_nonneg (by norm_num) (mul_nonneg (abs_nonneg _) (abs_nonneg _)))
                (mul_nonneg (abs_nonneg _) (hvh.2.2.2.2.1 y).1))))
            rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (mol2D_nonneg hρ_pos _) hg3nn)]
            exact mul_le_mul_of_nonneg_right (mol2D_le hρ_pos _) hg3nn)
      have h1 : ‖(2 * Real.pi * Complex.I) * ∫ y, ((mol2D_d1 ρ 0 (p - y) : ℂ) * ((vTauField P τ y * phiVert_d0 P τ y : ℝ) : ℂ) +
            (mol2D ρ (p - y) : ℂ) * (((1 / 2 : ℝ) * hTauField_d1 P τ 0 y : ℝ) : ℂ) +
            (mol2D ρ (p - y) : ℂ) * (2 * Real.pi * Complex.I *
              ((phiVert_d0 P τ y * ((1 + (vTauField P τ y) ^ 2) * phiHoriz_d1 P τ y +
                (1 / 2 : ℝ) * (1 - vTauField P τ y) * hTauField P τ y) : ℝ) : ℂ))) * uPred P τ y‖ ≤
          conv2D (fun z => |mol2D_d1 ρ 0 z|) g2 p + conv2D (mol2D ρ) g3 p := by
        rw [norm_mul, show ‖(2 * Real.pi * Complex.I : ℂ)‖ = 2 * Real.pi by
          rw [norm_mul, norm_mul, Complex.norm_I, mul_one, Complex.norm_ofNat, Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos]]
        calc (2 * Real.pi) * ‖∫ y, _‖ ≤ (2 * Real.pi) * ∫ y, ‖_‖ := mul_le_mul_of_nonneg_left (norm_integral_le_integral_norm _) (by positivity)
          _ = ∫ y, (2 * Real.pi) * ‖_‖ := (integral_const_mul _ _).symm
          _ ≤ ∫ y, (|mol2D_d1 ρ 0 (p - y)| * g2 y + mol2D ρ (p - y) * g3 y) := by
              refine integral_mono ?_ (hg2_m.add hg3_m) fun y => ?_
              · have hcc1 : Continuous (fun y => (2 * Real.pi) * ‖((mol2D_d1 ρ 0 (p - y) : ℂ) * ((vTauField P τ y * phiVert_d0 P τ y : ℝ) : ℂ) +
                    (mol2D ρ (p - y) : ℂ) * (((1 / 2 : ℝ) * hTauField_d1 P τ 0 y : ℝ) : ℂ) +
                    (mol2D ρ (p - y) : ℂ) * (2 * Real.pi * Complex.I *
                      ((phiVert_d0 P τ y * ((1 + (vTauField P τ y) ^ 2) * phiHoriz_d1 P τ y +
                        (1 / 2 : ℝ) * (1 - vTauField P τ y) * hTauField P τ y) : ℝ) : ℂ))) * uPred P τ y‖) :=
                  ((((Complex.continuous_ofReal.comp ((mol2D_d1_props hρ_pos 0).1.comp (continuous_const.sub continuous_id))).mul
                    (Complex.continuous_ofReal.comp (hvh.1.1.1.mul hder.1.2.2.2.2.1))).add
                    ((Complex.continuous_ofReal.comp ((mol2D_continuous ρ).comp (continuous_const.sub continuous_id))).mul
                      (Complex.continuous_ofReal.comp (continuous_const.mul (hvh.2.1.2 0))))).add
                    ((Complex.continuous_ofReal.comp ((mol2D_continuous ρ).comp (continuous_const.sub continuous_id))).mul
                      (continuous_const.mul (Complex.continuous_ofReal.comp (hder.1.2.2.2.2.1.mul
                        (((continuous_const.add (hvh.1.1.1.pow 2)).mul hder.1.2.2.2.1).add
                          ((continuous_const.mul (continuous_const.sub hvh.1.1.1)).mul hvh.2.1.1))))))).mul hu_c |>.norm.const_mul _
                exact hcc1.integrable_of_hasCompactSupport
                  (HasCompactSupport.of_support_subset_isCompact (isCompact_univ_pi fun i => isCompact_Icc (a := p i - ρ) (b := p i + ρ)) fun y hy => by
                    by_contra hn; apply hy; dsimp only
                    have hfar := normSq_sub_ge_of_not_mem_box hρ_pos.le hn
                    rw [mol2D_zero_of_normSq_ge hρ_pos hfar, (mol2D_d1_props hρ_pos 0).2.1 _ hfar, Complex.ofReal_zero]; simp)
              · rw [norm_mul, hu_norm, mul_one]
                have h2pi : ‖(2 * Real.pi * Complex.I : ℂ)‖ = 2 * Real.pi := by
                  rw [norm_mul, norm_mul, Complex.norm_I, mul_one, Complex.norm_ofNat, Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos]
                have hv_b : |vTauField P τ y| ≤ 1 / 10 := (hvh.1.2.2.2.1 y).trans hM.2.1
                have h1v2 : |1 + (vTauField P τ y) ^ 2| ≤ 2 := by
                  rw [abs_of_pos (by positivity)]; nlinarith [sq_abs (vTauField P τ y), abs_nonneg (vTauField P τ y), hv_b]
                have h1mv : |(1 / 2 : ℝ) * (1 - vTauField P τ y)| ≤ 1 := by
                  rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
                  have : |1 - vTauField P τ y| ≤ 2 := by rcases abs_le.mp hv_b with ⟨h1, h2⟩; rw [abs_le]; constructor <;> linarith
                  linarith
                have hmid : |phiVert_d0 P τ y * ((1 + (vTauField P τ y) ^ 2) * phiHoriz_d1 P τ y +
                    (1 / 2 : ℝ) * (1 - vTauField P τ y) * hTauField P τ y)| ≤
                    2 * (|phiVert_d0 P τ y| * |phiHoriz_d1 P τ y|) + |phiVert_d0 P τ y| * hTauField P τ y := by
                  rw [abs_mul]
                  have htri := abs_add_le ((1 + (vTauField P τ y) ^ 2) * phiHoriz_d1 P τ y)
                    ((1 / 2 : ℝ) * (1 - vTauField P τ y) * hTauField P τ y)
                  rw [abs_mul, abs_mul, abs_of_nonneg (hvh.2.2.2.2.1 y).1] at htri
                  have hle : |(1 + (vTauField P τ y) ^ 2) * phiHoriz_d1 P τ y +
                      (1 / 2 : ℝ) * (1 - vTauField P τ y) * hTauField P τ y| ≤
                      2 * |phiHoriz_d1 P τ y| + hTauField P τ y := by
                    have ha := mul_le_mul_of_nonneg_right h1v2 (abs_nonneg (phiHoriz_d1 P τ y))
                    have hb := mul_le_mul_of_nonneg_right h1mv (hvh.2.2.2.2.1 y).1
                    linarith
                  have := mul_le_mul_of_nonneg_left hle (abs_nonneg (phiVert_d0 P τ y)); linarith
                have htr1 := norm_add_le ((mol2D_d1 ρ 0 (p - y) : ℂ) * ((vTauField P τ y * phiVert_d0 P τ y : ℝ) : ℂ) +
                  (mol2D ρ (p - y) : ℂ) * (((1 / 2 : ℝ) * hTauField_d1 P τ 0 y : ℝ) : ℂ))
                  ((mol2D ρ (p - y) : ℂ) * (2 * Real.pi * Complex.I *
                    ((phiVert_d0 P τ y * ((1 + (vTauField P τ y) ^ 2) * phiHoriz_d1 P τ y +
                      (1 / 2 : ℝ) * (1 - vTauField P τ y) * hTauField P τ y) : ℝ) : ℂ)))
                have htr2 := norm_add_le ((mol2D_d1 ρ 0 (p - y) : ℂ) * ((vTauField P τ y * phiVert_d0 P τ y : ℝ) : ℂ))
                  ((mol2D ρ (p - y) : ℂ) * (((1 / 2 : ℝ) * hTauField_d1 P τ 0 y : ℝ) : ℂ))
                simp only [norm_mul, Complex.norm_real, Real.norm_eq_abs, h2pi, abs_of_nonneg (mol2D_nonneg hρ_pos _)] at htr1 htr2
                rw [abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)] at htr2
                dsimp only [g2, g3]
                rw [abs_mul (vTauField P τ y) (phiVert_d0 P τ y)]
                have hmul_m := mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hmid (by positivity : 0 ≤ 2 * Real.pi)) (mol2D_nonneg hρ_pos (p - y))
                rw [abs_mul] at hmul_m
                have htot_n : ‖(mol2D_d1 ρ 0 (p - y) : ℂ) * ((vTauField P τ y * phiVert_d0 P τ y : ℝ) : ℂ) +
                    (mol2D ρ (p - y) : ℂ) * (((1 / 2 : ℝ) * hTauField_d1 P τ 0 y : ℝ) : ℂ) +
                    (mol2D ρ (p - y) : ℂ) * (2 * Real.pi * Complex.I *
                      ((phiVert_d0 P τ y * ((1 + (vTauField P τ y) ^ 2) * phiHoriz_d1 P τ y +
                        (1 / 2 : ℝ) * (1 - vTauField P τ y) * hTauField P τ y) : ℝ) : ℂ))‖ ≤
                    |mol2D_d1 ρ 0 (p - y)| * (|vTauField P τ y| * |phiVert_d0 P τ y|) +
                    mol2D ρ (p - y) * ((1 / 2 : ℝ) * |hTauField_d1 P τ 0 y| +
                      (2 * Real.pi) * (2 * (|phiVert_d0 P τ y| * |phiHoriz_d1 P τ y|) + |phiVert_d0 P τ y| * hTauField P τ y)) := by
                  linarith
                have h2pi_tot := mul_le_mul_of_nonneg_left htot_n (by positivity : (0 : ℝ) ≤ 2 * Real.pi)
                linarith
          _ = conv2D (fun z => |mol2D_d1 ρ 0 z|) g2 p + conv2D (mol2D ρ) g3 p := by
              unfold conv2D; exact integral_add hg2_m hg3_m
      have hg1_m : Integrable (fun y => |mol2D_d1 ρ 1 (p - y)| * g1 y) volume :=
        (hg1_i.const_mul (K1_mol2D / (Real.pi * ρ ^ 3))).mono'
          (((mol2D_d1_props hρ_pos 1).1.comp (continuous_const.sub continuous_id)).abs.aestronglyMeasurable.mul hg1_i.aestronglyMeasurable)
          (Eventually.of_forall fun y => by
            have hg1nn : 0 ≤ g1 y := mul_nonneg (by positivity) (add_nonneg (mul_nonneg (by norm_num) (hvh.2.2.2.2.1 y).1) (abs_nonneg _))
            rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (abs_nonneg _) hg1nn)]
            exact mul_le_mul_of_nonneg_right ((mol2D_d1_props hρ_pos 1).2.2.1 _) hg1nn)
      have h2 : ‖(2 * Real.pi * Complex.I) * ∫ y, (mol2D_d1 ρ 1 (p - y) : ℂ) *
            ((((1 / 2 : ℝ) * hTauField P τ y - vTauField P τ y * phiHoriz_d1 P τ y : ℝ) : ℂ) * uPred P τ y)‖ ≤
          conv2D (fun z => |mol2D_d1 ρ 1 z|) g1 p := by
        rw [norm_mul, show ‖(2 * Real.pi * Complex.I : ℂ)‖ = 2 * Real.pi by
          rw [norm_mul, norm_mul, Complex.norm_I, mul_one, Complex.norm_ofNat, Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos]]
        calc (2 * Real.pi) * ‖∫ y, _‖ ≤ (2 * Real.pi) * ∫ y, ‖_‖ := mul_le_mul_of_nonneg_left (norm_integral_le_integral_norm _) (by positivity)
          _ = ∫ y, (2 * Real.pi) * ‖_‖ := (integral_const_mul _ _).symm
          _ ≤ ∫ y, |mol2D_d1 ρ 1 (p - y)| * g1 y := by
              refine integral_mono ?_ hg1_m fun y => ?_
              · exact ((hci_comp _ ((Complex.continuous_ofReal.comp ((continuous_const.mul hvh.2.1.1).sub (hvh.1.1.1.mul hder.1.2.2.2.1))).mul hu_c)).norm).const_mul _
              · simp only [norm_mul, Complex.norm_real, Real.norm_eq_abs, hu_norm, mul_one]
                have htri := abs_sub ((1 / 2 : ℝ) * hTauField P τ y) (vTauField P τ y * phiHoriz_d1 P τ y)
                rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), abs_of_nonneg (hvh.2.2.2.2.1 y).1] at htri
                have hm := mul_le_mul_of_nonneg_left htri (abs_nonneg (mol2D_d1 ρ 1 (p - y)))
                have hm2 := mul_le_mul_of_nonneg_left hm (by positivity : (0 : ℝ) ≤ 2 * Real.pi)
                dsimp only [g1]; linarith
      exact (norm_add_le _ _).trans (by linarith)
    have hy12 : Integrable (fun p => conv2D (fun z => |mol2D_d1 ρ 1 z|) g1 p +
        conv2D (fun z => |mol2D_d1 ρ 0 z|) g2 p) volume := hy1.1.add hy2.1
    have hdom_i : Integrable (fun p => conv2D (fun z => |mol2D_d1 ρ 1 z|) g1 p +
        conv2D (fun z => |mol2D_d1 ρ 0 z|) g2 p + conv2D (mol2D ρ) g3 p) volume := hy12.add hy3.1
    have hmix_i : Integrable (fun p => ‖psiMode_d2 P τ 0 1 p‖) volume :=
      hdom_i.mono' (hpsi_reg.2.2.1 0 1).norm.aestronglyMeasurable
        (Eventually.of_forall fun p => by rw [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)]; exact hpt_mix p)
    refine ⟨hmix_i, ?_⟩
    have hle := integral_mono hmix_i hdom_i hpt_mix
    rw [integral_add hy12 hy3.1, integral_add hy1.1 hy2.1, hy1.2, hy2.2, hy3.2, integral_mol2D hρ_pos, one_mul] at hle
    have hK1_le : ∀ a, ∫ z, |mol2D_d1 ρ a z| ≤ K1_mol2D * τ := fun a =>
      (mol2D_d1_props hρ_pos a).2.2.2.2.trans_eq (by dsimp only [ρ]; field_simp [hτ0.ne'])
    have hg1_L1 : ∫ y, g1 y ≤ 7 * ((3 / 2 : ℝ) * C_sob * D ^ 2 + 120 * C_con ^ 2 * τ * D ^ 2) := by
      dsimp only [g1]; rw [integral_const_mul, integral_add (hvh.2.2.2.2.2.2.2.1.1.const_mul _) htr.2.2.2.1.1, integral_const_mul]
      have hpi7 : 2 * Real.pi ≤ 7 := by linarith [Real.pi_lt_d2]
      have hnn : 0 ≤ (1 / 2 : ℝ) * (∫ y, hTauField P τ y) + (∫ y, |vTauField P τ y * phiHoriz_d1 P τ y|) :=
        add_nonneg (mul_nonneg (by norm_num) (integral_nonneg fun y => (hvh.2.2.2.2.1 y).1)) (integral_nonneg fun _ => abs_nonneg _)
      have hin : (1 / 2 : ℝ) * (∫ y, hTauField P τ y) + (∫ y, |vTauField P τ y * phiHoriz_d1 P τ y|) ≤
          (3 / 2 : ℝ) * C_sob * D ^ 2 + 120 * C_con ^ 2 * τ * D ^ 2 := by linarith [hvh.2.2.2.2.2.2.2.1.2.2, htr.2.2.2.1.2]
      exact mul_le_mul hpi7 hin hnn (by norm_num)
    have hg2_L1 : ∫ y, g2 y ≤ 7 * (120 * C_con ^ 2 * τ * D ^ 2) := by
      dsimp only [g2]; rw [integral_const_mul]
      have hpi7 : 2 * Real.pi ≤ 7 := by linarith [Real.pi_lt_d2]
      exact mul_le_mul hpi7 htr.2.2.2.2.1.2 (integral_nonneg fun _ => abs_nonneg _) (by norm_num)
    have hg3_L1 : ∫ y, g3 y ≤ 7 * (20 * C_con * τ * D + 7 * (2 * (20 * C_con * τ * D) ^ 2 + 400 * C_con ^ 2 * τ ^ 2 * D ^ 2)) := by
      dsimp only [g3]
      have hi_a : Integrable (fun y => (1 / 2 : ℝ) * |hTauField_d1 P τ 0 y|) volume := (hvh.2.2.2.2.2.2.1 0).1.abs.const_mul _
      have hi_b1 : Integrable (fun y => 2 * (|phiVert_d0 P τ y| * |phiHoriz_d1 P τ y|)) volume := htr.2.2.1.1.const_mul 2
      have hi_b2 : Integrable (fun y => |phiVert_d0 P τ y| * hTauField P τ y) volume := htr.2.2.2.2.2.1
      have hi_b : Integrable (fun y => (2 * Real.pi) * (2 * (|phiVert_d0 P τ y| * |phiHoriz_d1 P τ y|) + |phiVert_d0 P τ y| * hTauField P τ y)) volume :=
        (hi_b1.add hi_b2).const_mul (2 * Real.pi)
      rw [integral_const_mul, integral_add hi_a hi_b, integral_const_mul, integral_const_mul,
        integral_add hi_b1 hi_b2, integral_const_mul]
      have hpi7 : 2 * Real.pi ≤ 7 := by linarith [Real.pi_lt_d2]
      have hnn1 : 0 ≤ 2 * (∫ y, |phiVert_d0 P τ y| * |phiHoriz_d1 P τ y|) + (∫ y, |phiVert_d0 P τ y| * hTauField P τ y) :=
        add_nonneg (mul_nonneg (by norm_num) (integral_nonneg fun _ => mul_nonneg (abs_nonneg _) (abs_nonneg _)))
          (integral_nonneg fun y => mul_nonneg (abs_nonneg _) (hvh.2.2.2.2.1 y).1)
      have hnn2 : 0 ≤ (1 / 2 : ℝ) * (∫ y, |hTauField_d1 P τ 0 y|) +
          (2 * Real.pi) * (2 * (∫ y, |phiVert_d0 P τ y| * |phiHoriz_d1 P τ y|) + (∫ y, |phiVert_d0 P τ y| * hTauField P τ y)) :=
        add_nonneg (mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _)) (mul_nonneg (by positivity) hnn1)
      have hin1 : (2 * Real.pi) * (2 * (∫ y, |phiVert_d0 P τ y| * |phiHoriz_d1 P τ y|) + (∫ y, |phiVert_d0 P τ y| * hTauField P τ y)) ≤
          7 * (2 * (20 * C_con * τ * D) ^ 2 + 400 * C_con ^ 2 * τ ^ 2 * D ^ 2) :=
        mul_le_mul hpi7 (by linarith [htr.2.2.1.2, htr.2.2.2.2.2.2]) hnn1 (by norm_num)
      exact mul_le_mul hpi7 (by linarith [(hvh.2.2.2.2.2.2.1 0).2, hin1]) hnn2 (by norm_num)
    have hK1_pos : (0 : ℝ) < K1_mol2D := by unfold K1_mol2D; norm_num
    have hCcon := C_con_pos; have hCsob := C_sob_pos
    have h1 := mul_le_mul (hK1_le 1) hg1_L1 (integral_nonneg fun y => mul_nonneg (by positivity) (add_nonneg (mul_nonneg (by norm_num) (hvh.2.2.2.2.1 y).1) (abs_nonneg _))) (by positivity)
    have h2 := mul_le_mul (hK1_le 0) hg2_L1 (integral_nonneg fun y => mul_nonneg (by positivity) (abs_nonneg _)) (by positivity)
    have hC_step : (K1_mol2D * τ) * (7 * ((3 / 2 : ℝ) * C_sob * D ^ 2 + 120 * C_con ^ 2 * τ * D ^ 2)) +
        (K1_mol2D * τ) * (7 * (120 * C_con ^ 2 * τ * D ^ 2)) +
        7 * (20 * C_con * τ * D + 7 * (2 * (20 * C_con * τ * D) ^ 2 + 400 * C_con ^ 2 * τ ^ 2 * D ^ 2)) ≤
        C_mode * (τ * D + τ * D ^ 2) := by
      have hsq1 : (20 * C_con * τ * D) ^ 2 = 400 * C_con ^ 2 * τ ^ 2 * D ^ 2 := by ring
      rw [hsq1]
      have hτD2_nn : 0 ≤ C_con ^ 2 * τ * D ^ 2 := by positivity
      have hτ2_le : τ ^ 2 ≤ (1 / 32 : ℝ) * τ := by nlinarith [hτ0, hτ1]
      have hτ2D2_le : C_con ^ 2 * τ ^ 2 * D ^ 2 ≤ (1 / 32 : ℝ) * (C_con ^ 2 * τ * D ^ 2) := by
        have hnn : 0 ≤ C_con ^ 2 * D ^ 2 := by positivity
        nlinarith
      have hc_D : 140 * C_con ≤ C_mode := by unfold C_mode K1_mol2D; nlinarith [sq_nonneg C_con]
      have hc_D2 : (21 / 2 : ℝ) * K1_mol2D * C_sob + (1680 / 32 : ℝ) * K1_mol2D * C_con ^ 2 + (58800 / 32 : ℝ) * C_con ^ 2 ≤ C_mode := by
        unfold C_mode K1_mol2D; nlinarith [sq_nonneg C_con]
      have h1' : 140 * C_con * (τ * D) ≤ C_mode * (τ * D) := mul_le_mul_of_nonneg_right hc_D (by positivity)
      have h2' : ((21 / 2 : ℝ) * K1_mol2D * C_sob + (1680 / 32 : ℝ) * K1_mol2D * C_con ^ 2 + (58800 / 32 : ℝ) * C_con ^ 2) * (τ * D ^ 2) ≤
          C_mode * (τ * D ^ 2) := mul_le_mul_of_nonneg_right hc_D2 (by positivity)
      have hK1_le_t : K1_mol2D * (C_con ^ 2 * τ ^ 2 * D ^ 2) ≤ K1_mol2D * ((1 / 32 : ℝ) * (C_con ^ 2 * τ * D ^ 2)) :=
        mul_le_mul_of_nonneg_left hτ2D2_le hK1_pos.le
      linarith
    linarith
  -- Core Bounds 2 & 3: Weighted Gradient `∬ ρ_Λ ‖∂_a ψ‖` and Weighted Approximation `∬ ρ_Λ² ‖ψ - uPred‖`
  rcases hρ.2.2.2.2 with ⟨supX, supY, hsupX_nn, hsupY_nn, hsup_le, hsupX_i, hsupY_i, hsupX_L1, hsupY_L1⟩
  have hmol_i : Integrable (mol2D ρ) volume :=
    (mol2D_continuous ρ).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_univ_pi fun _ => isCompact_Icc (a := -ρ) (b := ρ)) fun z hz => by
        by_contra hn; apply hz; exact mol2D_zero_of_normSq_ge hρ_pos (normSq_ge_of_not_mem_box hρ_pos.le hn))
  have hrho_m : Measurable (rhoLambda P Λ) := by
    unfold rhoLambda tileField
    exact Finset.measurable_sum P.squares fun q _ => measurable_const.indicator q.openRegion_measurableSet
  have hshift_grad : ∀ (a : Fin 2) (z : Fin 2 → ℝ),
      Integrable (fun p => rhoLambda P Λ p * ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖) volume ∧
      ∫ p : Fin 2 → ℝ, rhoLambda P Λ p * ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖ ≤
        1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2 := by
    intro a z
    have hpi7 : 2 * Real.pi ≤ 7 := by linarith [Real.pi_lt_d2]
    have hCcon := C_con_pos; have hCsob := C_sob_pos
    fin_cases a
    · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte]
      have hdom : ∀ p, rhoLambda P Λ p * ‖uPred_d0 P τ (p - z)‖ ≤
          28 * (supY (p 1) * |phiVert_d0 P τ (p - z)|) +
          14 * τ * ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)|) := fun p => by
        have h1 : ‖uPred_d0 P τ (p - z)‖ ≤ 7 * (|phiVert_d0 P τ (p - z)| +
            ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)|)) := by
          unfold uPred_d0 phiHoriz_d0
          simp only [norm_mul, hu_norm, mul_one, Complex.norm_I, Complex.norm_ofNat,
            Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos]
          have htri1 := abs_add_le ((1 / 2 : ℝ) * hTauField P τ (p - z) - vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)) (phiVert_d0 P τ (p - z))
          have htri2 := abs_sub ((1 / 2 : ℝ) * hTauField P τ (p - z)) (vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z))
          rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), abs_of_nonneg (hvh.2.2.2.2.1 _).1] at htri2
          have hnn := abs_nonneg ((1 / 2 : ℝ) * hTauField P τ (p - z) - vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z) + phiVert_d0 P τ (p - z))
          nlinarith
        have hρ_le_sup : rhoLambda P Λ p ≤ 4 * supY (p 1) := by
          have hp_eq : vec2 (p 0) (p 1) = p := by ext i; fin_cases i <;> rfl
          have h1' := hρ.2.1 p
          have h2' := (hsup_le (p 0) (p 1)).2; rw [hp_eq] at h2'; linarith
        have hρ_le_τ : rhoLambda P Λ p ≤ 2 * τ := (hρ.1 p).2.trans (by linarith)
        have hm := mul_le_mul_of_nonneg_left h1 (hρ.1 p).1
        have ha := mul_le_mul_of_nonneg_right hρ_le_sup (abs_nonneg (phiVert_d0 P τ (p - z)))
        have hb := mul_le_mul_of_nonneg_right hρ_le_τ (add_nonneg (mul_nonneg (by norm_num : (0 : ℝ) ≤ 1 / 2) (hvh.2.2.2.2.1 (p - z)).1) (abs_nonneg (vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z))))
        linarith
      have hterm1 : Integrable (fun p : Fin 2 → ℝ => supY (p 1) * |phiVert_d0 P τ (p - z)|) volume ∧
          ∫ p : Fin 2 → ℝ, supY (p 1) * |phiVert_d0 P τ (p - z)| ≤ ((1 / 2 : ℝ) * C_con * D) * (20 * C_con * τ * D) := by
        have hprod_i : Integrable (fun q : ℝ × ℝ => supY q.2 * |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) volume := by
          rw [Measure.volume_eq_prod]
          have hm : AEStronglyMeasurable (fun q : ℝ × ℝ => supY q.2 * |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) (volume.prod volume) :=
            (hsupY_i.aestronglyMeasurable.comp_snd).mul
              ((hder.1.2.2.2.2.1.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst.sub continuous_const; exact continuous_snd.sub continuous_const)).abs.aestronglyMeasurable)
          refine ⟨hm, ?_⟩
          have hlin : ∫⁻ q : ℝ × ℝ, ENNReal.ofReal (supY q.2 * |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) ∂(volume.prod volume) < ⊤ := by
            rw [lintegral_prod_symm (f := fun q : ℝ × ℝ => ENNReal.ofReal (supY q.2 * |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|)) (ENNReal.measurable_ofReal.comp_aemeasurable hm.aemeasurable)]
            have h20 : 0 ≤ 20 * C_con * τ * D := by positivity
            have hslice : ∀ y : ℝ, ∫⁻ x : ℝ, ENNReal.ofReal (supY y * |phiVert_d0 P τ (vec2 (x - z 0) (y - z 1))|) ≤
                ENNReal.ofReal (supY y * (20 * C_con * τ * D)) := fun y => by
              simp_rw [ENNReal.ofReal_mul (hsupY_nn y)]
              rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
              gcongr
              have htr_i : Integrable (fun x => |phiVert_d0 P τ (vec2 (x - z 0) (y - z 1))|) volume :=
                (htr.2.1 (y - z 1)).1.comp_sub_right (z 0)
              rw [← ofReal_integral_eq_lintegral_ofReal htr_i (Eventually.of_forall fun _ => abs_nonneg _),
                integral_sub_right_eq_self (fun x => |phiVert_d0 P τ (vec2 x (y - z 1))|) (z 0)]
              exact ENNReal.ofReal_le_ofReal (htr.2.1 (y - z 1)).2
            have htot : (∫⁻ y : ℝ, ∫⁻ x : ℝ, ENNReal.ofReal (supY y * |phiVert_d0 P τ (vec2 (x - z 0) (y - z 1))|)) ≤
                ENNReal.ofReal (((1 / 2 : ℝ) * C_con * D) * (20 * C_con * τ * D)) := by
              calc _ ≤ ∫⁻ y : ℝ, ENNReal.ofReal (supY y * (20 * C_con * τ * D)) := lintegral_mono hslice
                _ = ENNReal.ofReal (∫ y : ℝ, supY y * (20 * C_con * τ * D)) :=
                    (ofReal_integral_eq_lintegral_ofReal (hsupY_i.mul_const _) (Eventually.of_forall fun y => mul_nonneg (hsupY_nn y) h20)).symm
                _ ≤ ENNReal.ofReal (((1 / 2 : ℝ) * C_con * D) * (20 * C_con * τ * D)) := by
                    rw [integral_mul_const]; exact ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_right hsupY_L1 h20)
            exact lt_of_le_of_lt htot ENNReal.ofReal_lt_top
          refine lt_of_eq_of_lt ?_ hlin
          refine lintegral_congr fun q => Real.eNorm_eq_ofReal (mul_nonneg (hsupY_nn q.2) (abs_nonneg _))
        have hint : Integrable (fun p : Fin 2 → ℝ => supY (p 1) * |phiVert_d0 P τ (p - z)|) volume := by
          have h := fin2EquivProd_measurePreserving.integrable_comp_of_integrable hprod_i
          refine h.congr (Eventually.of_forall fun p => ?_)
          change supY (p 1) * |phiVert_d0 P τ (vec2 (p 0 - z 0) (p 1 - z 1))| = _
          rw [show vec2 (p 0 - z 0) (p 1 - z 1) = p - z by ext i; fin_cases i <;> rfl]
        refine ⟨hint, ?_⟩
        have hcomp : ∫ p : Fin 2 → ℝ, supY (p 1) * |phiVert_d0 P τ (p - z)| =
            ∫ q : ℝ × ℝ, supY q.2 * |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))| := by
          rw [← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => supY q.2 * |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|)]
          refine integral_congr_ae (Eventually.of_forall fun p => ?_)
          change supY (p 1) * |phiVert_d0 P τ (p - z)| = supY (p 1) * |phiVert_d0 P τ (vec2 (p 0 - z 0) (p 1 - z 1))|
          rw [show vec2 (p 0 - z 0) (p 1 - z 1) = p - z by ext i; fin_cases i <;> rfl]
        rw [hcomp, Measure.volume_eq_prod, integral_prod_symm _ (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod_i)]
        have h20 : 0 ≤ 20 * C_con * τ * D := by positivity
        calc ∫ y : ℝ, ∫ x : ℝ, supY y * |phiVert_d0 P τ (vec2 (x - z 0) (y - z 1))|
            ≤ ∫ y : ℝ, supY y * (20 * C_con * τ * D) := by
              refine integral_mono (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod_i).integral_prod_right (hsupY_i.mul_const _) fun y => ?_
              rw [integral_const_mul, integral_sub_right_eq_self (fun x => |phiVert_d0 P τ (vec2 x (y - z 1))|) (z 0)]
              exact mul_le_mul_of_nonneg_left (htr.2.1 (y - z 1)).2 (hsupY_nn y)
          _ = (∫ y : ℝ, supY y) * (20 * C_con * τ * D) := integral_mul_const _ _
          _ ≤ ((1 / 2 : ℝ) * C_con * D) * (20 * C_con * τ * D) := mul_le_mul_of_nonneg_right hsupY_L1 h20
      have hterm2_i : Integrable (fun p => (1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)|) volume :=
        ((hvh.2.2.2.2.2.2.2.1.1.comp_sub_right z).const_mul (1 / 2 : ℝ)).add (htr.2.2.2.1.1.comp_sub_right z)
      have hdom_i : Integrable (fun p => 28 * (supY (p 1) * |phiVert_d0 P τ (p - z)|) +
          14 * τ * ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)|)) volume :=
        (hterm1.1.const_mul 28).add (hterm2_i.const_mul (14 * τ))
      have hint : Integrable (fun p => rhoLambda P Λ p * ‖uPred_d0 P τ (p - z)‖) volume :=
        hdom_i.mono' (hrho_m.aestronglyMeasurable.mul (hu_d0_c.comp (continuous_id.sub continuous_const)).norm.aestronglyMeasurable)
          (Eventually.of_forall fun p => by rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (hρ.1 p).1 (norm_nonneg _))]; exact hdom p)
      refine ⟨hint, (integral_mono hint hdom_i hdom).trans ?_⟩
      rw [integral_add (hterm1.1.const_mul 28) (hterm2_i.const_mul (14 * τ)), integral_const_mul, integral_const_mul,
        integral_add ((hvh.2.2.2.2.2.2.2.1.1.comp_sub_right z).const_mul _) (htr.2.2.2.1.1.comp_sub_right z), integral_const_mul,
        integral_sub_right_eq_self (hTauField P τ) z, integral_sub_right_eq_self (fun p => |vTauField P τ p * phiHoriz_d1 P τ p|) z]
      have h1 := hterm1.2
      have h2 : ∫ x : Fin 2 → ℝ, hTauField P τ x ≤ 3 * C_sob * D ^ 2 := hvh.2.2.2.2.2.2.2.1.2.2
      have h3 : ∫ p : Fin 2 → ℝ, |vTauField P τ p * phiHoriz_d1 P τ p| ≤ 120 * C_con ^ 2 * τ * D ^ 2 := htr.2.2.2.1.2
      have h2' := mul_le_mul_of_nonneg_left h2 (by positivity : (0 : ℝ) ≤ 7 * τ)
      have h3' := mul_le_mul_of_nonneg_left h3 (by positivity : (0 : ℝ) ≤ 14 * τ)
      have hτ_le : τ ^ 2 ≤ (1 / 32 : ℝ) * τ := by nlinarith [hτ0, hτ1]
      have hCD_nn : 0 ≤ C_con ^ 2 * D ^ 2 := by positivity
      have hτ2 : C_con ^ 2 * τ ^ 2 * D ^ 2 ≤ (1 / 32 : ℝ) * (C_con ^ 2 * τ * D ^ 2) := by nlinarith
      have hnn1 : 0 ≤ C_con ^ 2 * τ * D ^ 2 := by positivity
      have hnn2 : 0 ≤ C_sob * τ * D ^ 2 := by positivity
      linarith
    · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte]
      have hdom : ∀ p, rhoLambda P Λ p * ‖uPred_d1 P τ (p - z)‖ ≤
          28 * (supX (p 0) * |phiHoriz_d1 P τ (p - z)|) +
          14 * τ * ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|) := fun p => by
        have h1 : ‖uPred_d1 P τ (p - z)‖ ≤ 7 * (|phiHoriz_d1 P τ (p - z)| +
            ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|)) := by
          unfold uPred_d1 phiVert_d1
          simp only [norm_mul, hu_norm, mul_one, Complex.norm_I, Complex.norm_ofNat,
            Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos]
          have htri1 := abs_add_le (phiHoriz_d1 P τ (p - z)) ((1 / 2 : ℝ) * hTauField P τ (p - z) + vTauField P τ (p - z) * phiVert_d0 P τ (p - z))
          have htri2 := abs_add_le ((1 / 2 : ℝ) * hTauField P τ (p - z)) (vTauField P τ (p - z) * phiVert_d0 P τ (p - z))
          rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), abs_of_nonneg (hvh.2.2.2.2.1 _).1] at htri2
          have hnn := abs_nonneg (phiHoriz_d1 P τ (p - z) + ((1 / 2 : ℝ) * hTauField P τ (p - z) + vTauField P τ (p - z) * phiVert_d0 P τ (p - z)))
          nlinarith
        have hρ_le_sup : rhoLambda P Λ p ≤ 4 * supX (p 0) := by
          have hp_eq : vec2 (p 0) (p 1) = p := by ext i; fin_cases i <;> rfl
          have h1' := hρ.2.1 p
          have h2' := (hsup_le (p 0) (p 1)).1; rw [hp_eq] at h2'; linarith
        have hρ_le_τ : rhoLambda P Λ p ≤ 2 * τ := (hρ.1 p).2.trans (by linarith)
        have hm := mul_le_mul_of_nonneg_left h1 (hρ.1 p).1
        have ha := mul_le_mul_of_nonneg_right hρ_le_sup (abs_nonneg (phiHoriz_d1 P τ (p - z)))
        have hb := mul_le_mul_of_nonneg_right hρ_le_τ (add_nonneg (mul_nonneg (by norm_num : (0 : ℝ) ≤ 1 / 2) (hvh.2.2.2.2.1 (p - z)).1) (abs_nonneg (vTauField P τ (p - z) * phiVert_d0 P τ (p - z))))
        linarith
      have hterm1 : Integrable (fun p : Fin 2 → ℝ => supX (p 0) * |phiHoriz_d1 P τ (p - z)|) volume ∧
          ∫ p : Fin 2 → ℝ, supX (p 0) * |phiHoriz_d1 P τ (p - z)| ≤ ((1 / 2 : ℝ) * C_con * D) * (20 * C_con * τ * D) := by
        have hprod_i : Integrable (fun q : ℝ × ℝ => supX q.1 * |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) volume := by
          rw [Measure.volume_eq_prod]
          have hm : AEStronglyMeasurable (fun q : ℝ × ℝ => supX q.1 * |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) (volume.prod volume) :=
            (hsupX_i.aestronglyMeasurable.comp_fst).mul
              ((hder.1.2.2.2.1.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst.sub continuous_const; exact continuous_snd.sub continuous_const)).abs.aestronglyMeasurable)
          refine ⟨hm, ?_⟩
          have hlin : ∫⁻ q : ℝ × ℝ, ENNReal.ofReal (supX q.1 * |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) ∂(volume.prod volume) < ⊤ := by
            rw [lintegral_prod (f := fun q : ℝ × ℝ => ENNReal.ofReal (supX q.1 * |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|)) (ENNReal.measurable_ofReal.comp_aemeasurable hm.aemeasurable)]
            have h20 : 0 ≤ 20 * C_con * τ * D := by positivity
            have hslice : ∀ x : ℝ, ∫⁻ y : ℝ, ENNReal.ofReal (supX x * |phiHoriz_d1 P τ (vec2 (x - z 0) (y - z 1))|) ≤
                ENNReal.ofReal (supX x * (20 * C_con * τ * D)) := fun x => by
              simp_rw [ENNReal.ofReal_mul (hsupX_nn x)]
              rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
              gcongr
              have htr_i : Integrable (fun y => |phiHoriz_d1 P τ (vec2 (x - z 0) (y - z 1))|) volume :=
                (htr.1 (x - z 0)).1.comp_sub_right (z 1)
              rw [← ofReal_integral_eq_lintegral_ofReal htr_i (Eventually.of_forall fun _ => abs_nonneg _),
                integral_sub_right_eq_self (fun y => |phiHoriz_d1 P τ (vec2 (x - z 0) y)|) (z 1)]
              exact ENNReal.ofReal_le_ofReal (htr.1 (x - z 0)).2
            have htot : (∫⁻ x : ℝ, ∫⁻ y : ℝ, ENNReal.ofReal (supX x * |phiHoriz_d1 P τ (vec2 (x - z 0) (y - z 1))|)) ≤
                ENNReal.ofReal (((1 / 2 : ℝ) * C_con * D) * (20 * C_con * τ * D)) := by
              calc _ ≤ ∫⁻ x : ℝ, ENNReal.ofReal (supX x * (20 * C_con * τ * D)) := lintegral_mono hslice
                _ = ENNReal.ofReal (∫ x : ℝ, supX x * (20 * C_con * τ * D)) :=
                    (ofReal_integral_eq_lintegral_ofReal (hsupX_i.mul_const _) (Eventually.of_forall fun x => mul_nonneg (hsupX_nn x) h20)).symm
                _ ≤ ENNReal.ofReal (((1 / 2 : ℝ) * C_con * D) * (20 * C_con * τ * D)) := by
                    rw [integral_mul_const]; exact ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_right hsupX_L1 h20)
            exact lt_of_le_of_lt htot ENNReal.ofReal_lt_top
          refine lt_of_eq_of_lt ?_ hlin
          refine lintegral_congr fun q => Real.eNorm_eq_ofReal (mul_nonneg (hsupX_nn q.1) (abs_nonneg _))
        have hint : Integrable (fun p : Fin 2 → ℝ => supX (p 0) * |phiHoriz_d1 P τ (p - z)|) volume := by
          have h := fin2EquivProd_measurePreserving.integrable_comp_of_integrable hprod_i
          refine h.congr (Eventually.of_forall fun p => ?_)
          change supX (p 0) * |phiHoriz_d1 P τ (vec2 (p 0 - z 0) (p 1 - z 1))| = _
          rw [show vec2 (p 0 - z 0) (p 1 - z 1) = p - z by ext i; fin_cases i <;> rfl]
        refine ⟨hint, ?_⟩
        have hcomp : ∫ p : Fin 2 → ℝ, supX (p 0) * |phiHoriz_d1 P τ (p - z)| =
            ∫ q : ℝ × ℝ, supX q.1 * |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))| := by
          rw [← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => supX q.1 * |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|)]
          refine integral_congr_ae (Eventually.of_forall fun p => ?_)
          change supX (p 0) * |phiHoriz_d1 P τ (p - z)| = supX (p 0) * |phiHoriz_d1 P τ (vec2 (p 0 - z 0) (p 1 - z 1))|
          rw [show vec2 (p 0 - z 0) (p 1 - z 1) = p - z by ext i; fin_cases i <;> rfl]
        rw [hcomp, Measure.volume_eq_prod, integral_prod _ (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod_i)]
        have h20 : 0 ≤ 20 * C_con * τ * D := by positivity
        calc ∫ x : ℝ, ∫ y : ℝ, supX x * |phiHoriz_d1 P τ (vec2 (x - z 0) (y - z 1))|
            ≤ ∫ x : ℝ, supX x * (20 * C_con * τ * D) := by
              refine integral_mono (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod_i).integral_prod_left (hsupX_i.mul_const _) fun x => ?_
              rw [integral_const_mul, integral_sub_right_eq_self (fun y => |phiHoriz_d1 P τ (vec2 (x - z 0) y)|) (z 1)]
              exact mul_le_mul_of_nonneg_left (htr.1 (x - z 0)).2 (hsupX_nn x)
          _ = (∫ x : ℝ, supX x) * (20 * C_con * τ * D) := integral_mul_const _ _
          _ ≤ ((1 / 2 : ℝ) * C_con * D) * (20 * C_con * τ * D) := mul_le_mul_of_nonneg_right hsupX_L1 h20
      have hterm2_i : Integrable (fun p => (1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|) volume :=
        ((hvh.2.2.2.2.2.2.2.1.1.comp_sub_right z).const_mul (1 / 2 : ℝ)).add (htr.2.2.2.2.1.1.comp_sub_right z)
      have hdom_i : Integrable (fun p => 28 * (supX (p 0) * |phiHoriz_d1 P τ (p - z)|) +
          14 * τ * ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|)) volume :=
        (hterm1.1.const_mul 28).add (hterm2_i.const_mul (14 * τ))
      have hint : Integrable (fun p => rhoLambda P Λ p * ‖uPred_d1 P τ (p - z)‖) volume :=
        hdom_i.mono' (hrho_m.aestronglyMeasurable.mul (hu_d1_c.comp (continuous_id.sub continuous_const)).norm.aestronglyMeasurable)
          (Eventually.of_forall fun p => by rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (hρ.1 p).1 (norm_nonneg _))]; exact hdom p)
      refine ⟨hint, (integral_mono hint hdom_i hdom).trans ?_⟩
      rw [integral_add (hterm1.1.const_mul 28) (hterm2_i.const_mul (14 * τ)), integral_const_mul, integral_const_mul,
        integral_add ((hvh.2.2.2.2.2.2.2.1.1.comp_sub_right z).const_mul _) (htr.2.2.2.2.1.1.comp_sub_right z), integral_const_mul,
        integral_sub_right_eq_self (hTauField P τ) z, integral_sub_right_eq_self (fun p => |vTauField P τ p * phiVert_d0 P τ p|) z]
      have h1 := hterm1.2
      have h2 : ∫ x : Fin 2 → ℝ, hTauField P τ x ≤ 3 * C_sob * D ^ 2 := hvh.2.2.2.2.2.2.2.1.2.2
      have h3 : ∫ p : Fin 2 → ℝ, |vTauField P τ p * phiVert_d0 P τ p| ≤ 120 * C_con ^ 2 * τ * D ^ 2 := htr.2.2.2.2.1.2
      have h2' := mul_le_mul_of_nonneg_left h2 (by positivity : (0 : ℝ) ≤ 7 * τ)
      have h3' := mul_le_mul_of_nonneg_left h3 (by positivity : (0 : ℝ) ≤ 14 * τ)
      have hτ_le : τ ^ 2 ≤ (1 / 32 : ℝ) * τ := by nlinarith [hτ0, hτ1]
      have hCD_nn : 0 ≤ C_con ^ 2 * D ^ 2 := by positivity
      have hτ2 : C_con ^ 2 * τ ^ 2 * D ^ 2 ≤ (1 / 32 : ℝ) * (C_con ^ 2 * τ * D ^ 2) := by nlinarith
      have hnn1 : 0 ≤ C_con ^ 2 * τ * D ^ 2 := by positivity
      have hnn2 : 0 ≤ C_sob * τ * D ^ 2 := by positivity
      linarith
  have hwt_grad : ∀ a : Fin 2, Integrable (fun p => rhoLambda P Λ p * ‖psiMode_d1 P τ a p‖) volume ∧
      ∫ p : Fin 2 → ℝ, rhoLambda P Λ p * ‖psiMode_d1 P τ a p‖ ≤ C_mode * τ * D ^ 2 := fun a => by
    have hpt : ∀ p, rhoLambda P Λ p * ‖psiMode_d1 P τ a p‖ ≤
        ∫ z : Fin 2 → ℝ, mol2D ρ z * (rhoLambda P Λ p * ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖) := fun p => by
      rw [hpsi_d1_comm a p]
      have hsub : ∫ y : Fin 2 → ℝ, (mol2D ρ (p - y) : ℂ) * (if a = 0 then uPred_d0 P τ y else uPred_d1 P τ y) =
          ∫ z : Fin 2 → ℝ, (mol2D ρ z : ℂ) * (if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)) := by
        simpa [sub_sub_cancel] using (integral_sub_left_eq_self (fun y => (mol2D ρ (p - y) : ℂ) * (if a = 0 then uPred_d0 P τ y else uPred_d1 P τ y)) volume p).symm
      rw [hsub]
      calc rhoLambda P Λ p * ‖∫ z, _‖ ≤ rhoLambda P Λ p * ∫ z, ‖_‖ := mul_le_mul_of_nonneg_left (norm_integral_le_integral_norm _) (hρ.1 p).1
        _ = ∫ z, rhoLambda P Λ p * ‖_‖ := (integral_const_mul _ _).symm
        _ = _ := by
            congr 1; funext z
            rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (mol2D_nonneg hρ_pos z)]; ring
    have hCcon := C_con_pos; have hCsob := C_sob_pos
    have hprod_i : Integrable (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) =>
        mol2D ρ q.2 * (rhoLambda P Λ q.1 * ‖if a = 0 then uPred_d0 P τ (q.1 - q.2) else uPred_d1 P τ (q.1 - q.2)‖)) volume := by
      rw [Measure.volume_eq_prod]
      have hdu_c : Continuous (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) => ‖if a = 0 then uPred_d0 P τ (q.1 - q.2) else uPred_d1 P τ (q.1 - q.2)‖) := by
        fin_cases a
        · exact (hu_d0_c.comp (continuous_fst.sub continuous_snd)).norm
        · exact (hu_d1_c.comp (continuous_fst.sub continuous_snd)).norm
      have hm : Measurable (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) =>
          mol2D ρ q.2 * (rhoLambda P Λ q.1 * ‖if a = 0 then uPred_d0 P τ (q.1 - q.2) else uPred_d1 P τ (q.1 - q.2)‖)) :=
        ((mol2D_continuous ρ).comp continuous_snd).measurable.mul ((hrho_m.comp measurable_fst).mul hdu_c.measurable)
      refine ⟨hm.aestronglyMeasurable, ?_⟩
      have hlin : ∫⁻ q : (Fin 2 → ℝ) × (Fin 2 → ℝ), ENNReal.ofReal (mol2D ρ q.2 * (rhoLambda P Λ q.1 *
            ‖if a = 0 then uPred_d0 P τ (q.1 - q.2) else uPred_d1 P τ (q.1 - q.2)‖)) ∂(volume.prod volume) < ⊤ := by
        rw [lintegral_prod_symm (f := fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) => ENNReal.ofReal (mol2D ρ q.2 * (rhoLambda P Λ q.1 *
            ‖if a = 0 then uPred_d0 P τ (q.1 - q.2) else uPred_d1 P τ (q.1 - q.2)‖))) (ENNReal.measurable_ofReal.comp hm).aemeasurable]
        have hslice : ∀ z : Fin 2 → ℝ, ∫⁻ p, ENNReal.ofReal (mol2D ρ z * (rhoLambda P Λ p *
              ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖)) ≤
            ENNReal.ofReal (mol2D ρ z * (1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2)) := fun z => by
          simp_rw [ENNReal.ofReal_mul (mol2D_nonneg hρ_pos z)]
          rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
          gcongr
          rw [← ofReal_integral_eq_lintegral_ofReal (hshift_grad a z).1 (Eventually.of_forall fun p => mul_nonneg (hρ.1 p).1 (norm_nonneg _))]
          exact ENNReal.ofReal_le_ofReal (hshift_grad a z).2
        have htot : (∫⁻ z, ∫⁻ p, ENNReal.ofReal (mol2D ρ z * (rhoLambda P Λ p *
              ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖))) ≤
            ENNReal.ofReal (1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2) := by
          calc _ ≤ ∫⁻ z, ENNReal.ofReal (mol2D ρ z * (1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2)) := lintegral_mono hslice
            _ = ENNReal.ofReal (∫ z, mol2D ρ z * (1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2)) :=
                (ofReal_integral_eq_lintegral_ofReal (hmol_i.mul_const _) (Eventually.of_forall fun z => mul_nonneg (mol2D_nonneg hρ_pos z) (by positivity))).symm
            _ = ENNReal.ofReal (1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2) := by rw [integral_mul_const, integral_mol2D hρ_pos, one_mul]
        exact lt_of_le_of_lt htot ENNReal.ofReal_lt_top
      refine lt_of_eq_of_lt ?_ hlin
      refine lintegral_congr fun q => Real.eNorm_eq_ofReal (mul_nonneg (mol2D_nonneg hρ_pos q.2) (mul_nonneg (hρ.1 q.1).1 (norm_nonneg _)))
    have hint : Integrable (fun p => rhoLambda P Λ p * ‖psiMode_d1 P τ a p‖) volume :=
      (Measure.volume_eq_prod (α := Fin 2 → ℝ) (β := Fin 2 → ℝ) ▸ hprod_i).integral_prod_left.mono'
        (hrho_m.aestronglyMeasurable.mul (hpsi_reg.2.1 a).norm.aestronglyMeasurable)
        (Eventually.of_forall fun p => by rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (hρ.1 p).1 (norm_nonneg _))]; exact hpt p)
    refine ⟨hint, ?_⟩
    calc ∫ p, rhoLambda P Λ p * ‖psiMode_d1 P τ a p‖
        ≤ ∫ p, ∫ z, mol2D ρ z * (rhoLambda P Λ p * ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖) :=
          integral_mono hint (Measure.volume_eq_prod (α := Fin 2 → ℝ) (β := Fin 2 → ℝ) ▸ hprod_i).integral_prod_left hpt
      _ = ∫ z, ∫ p, mol2D ρ z * (rhoLambda P Λ p * ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖) :=
          integral_integral_swap (Measure.volume_eq_prod (α := Fin 2 → ℝ) (β := Fin 2 → ℝ) ▸ hprod_i)
      _ ≤ ∫ z, mol2D ρ z * (1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2) :=
          integral_mono (Measure.volume_eq_prod (α := Fin 2 → ℝ) (β := Fin 2 → ℝ) ▸ hprod_i).integral_prod_right (hmol_i.mul_const _) fun z => by
            rw [integral_const_mul]; exact mul_le_mul_of_nonneg_left (hshift_grad a z).2 (mol2D_nonneg hρ_pos z)
      _ = 1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2 := by rw [integral_mul_const, integral_mol2D hρ_pos, one_mul]
      _ ≤ C_mode * τ * D ^ 2 := by
          have hc : 1500 * (C_con ^ 2 + C_sob) ≤ C_mode := by
            unfold C_mode K1_mol2D; nlinarith [sq_nonneg C_con]
          have hnn : 0 ≤ τ * D ^ 2 := by positivity
          nlinarith
  have hwt_approx : Integrable (fun p => (rhoLambda P Λ p) ^ 2 * ‖psiMode P τ p - uPred P τ p‖) volume ∧
      ∫ p : Fin 2 → ℝ, (rhoLambda P Λ p) ^ 2 * ‖psiMode P τ p - uPred P τ p‖ ≤ C_mode * τ * D ^ 2 := by
    have hLpath : ∀ p z : Fin 2 → ℝ, ‖uPred P τ (p - z) - uPred P τ p‖ ≤
        |z 0| * (∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖) +
        |z 1| * (∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖) := fun p z => by
      have hleg0 : ‖uPred P τ (p - vec2 (z 0) 0) - uPred P τ p‖ ≤
          |z 0| * (∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖) := by
        let f : ℝ → ℂ := fun t => uPred P τ (p - vec2 (t * z 0) 0)
        have hfd : ∀ t ∈ Set.uIcc (0 : ℝ) 1, HasDerivAt f ((-(z 0 : ℂ)) * uPred_d0 P τ (p - vec2 (t * z 0) 0)) t := fun t _ => by
          have hg0 : HasDerivAt (fun s : ℝ => uPred P τ ((p - vec2 (t * z 0) 0) + s • stdBasis2 0))
              (uPred_d0 P τ (p - vec2 (t * z 0) 0)) ((t - t) * (-z 0)) := by
            simpa [sub_self, zero_mul] using hu_hasDeriv 0 (p - vec2 (t * z 0) 0)
          have h := hg0.scomp t
            (by simpa using (((hasDerivAt_id' t).sub_const t).mul_const (-(z 0))) : HasDerivAt (fun s => (s - t) * (-z 0)) (-z 0) t)
          change HasDerivAt (fun s => uPred P τ ((p - vec2 (t * z 0) 0) + ((s - t) * -z 0) • stdBasis2 0)) _ t at h
          have hfn : (fun s => uPred P τ ((p - vec2 (t * z 0) 0) + ((s - t) * -z 0) • stdBasis2 0)) = f := funext fun s => by
            dsimp only [f]; congr 1; ext i; fin_cases i
            · simp [vec2, stdBasis2]; ring
            · simp [vec2, stdBasis2]
          rw [hfn] at h
          exact h.congr_deriv (by simp only [Complex.real_smul]; push_cast; ring)
        have hfc : Continuous (fun t => (-(z 0 : ℂ)) * uPred_d0 P τ (p - vec2 (t * z 0) 0)) :=
          continuous_const.mul (hu_d0_c.comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_id.mul continuous_const; exact continuous_const)))
        have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hfd (hfc.intervalIntegrable 0 1)
        have hf0 : f 0 = uPred P τ p := by dsimp only [f]; congr 1; ext i; fin_cases i <;> simp [vec2]
        have hf1 : f 1 = uPred P τ (p - vec2 (z 0) 0) := by dsimp only [f]; simp
        rw [hf0, hf1] at hftc; rw [← hftc, intervalIntegral.integral_of_le zero_le_one, ← integral_Icc_eq_integral_Ioc]
        calc ‖∫ t in Set.Icc (0 : ℝ) 1, _‖ ≤ ∫ t in Set.Icc (0 : ℝ) 1, ‖_‖ := norm_integral_le_integral_norm _
          _ = |z 0| * ∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖ := by
              rw [← integral_const_mul]; refine setIntegral_congr_fun measurableSet_Icc fun t _ => ?_
              rw [norm_mul, norm_neg, Complex.norm_real, Real.norm_eq_abs]
      have hleg1 : ‖uPred P τ (p - z) - uPred P τ (p - vec2 (z 0) 0)‖ ≤
          |z 1| * (∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖) := by
        let f : ℝ → ℂ := fun t => uPred P τ (p - vec2 (z 0) (t * z 1))
        have hfd : ∀ t ∈ Set.uIcc (0 : ℝ) 1, HasDerivAt f ((-(z 1 : ℂ)) * uPred_d1 P τ (p - vec2 (z 0) (t * z 1))) t := fun t _ => by
          have hg0 : HasDerivAt (fun s : ℝ => uPred P τ ((p - vec2 (z 0) (t * z 1)) + s • stdBasis2 1))
              (uPred_d1 P τ (p - vec2 (z 0) (t * z 1))) ((t - t) * (-z 1)) := by
            simpa [sub_self, zero_mul] using hu_hasDeriv 1 (p - vec2 (z 0) (t * z 1))
          have h := hg0.scomp t
            (by simpa using (((hasDerivAt_id' t).sub_const t).mul_const (-(z 1))) : HasDerivAt (fun s => (s - t) * (-z 1)) (-z 1) t)
          change HasDerivAt (fun s => uPred P τ ((p - vec2 (z 0) (t * z 1)) + ((s - t) * -z 1) • stdBasis2 1)) _ t at h
          have hfn : (fun s => uPred P τ ((p - vec2 (z 0) (t * z 1)) + ((s - t) * -z 1) • stdBasis2 1)) = f := funext fun s => by
            dsimp only [f]; congr 1; ext i; fin_cases i
            · simp [vec2, stdBasis2]
            · simp [vec2, stdBasis2]; ring
          rw [hfn] at h
          exact h.congr_deriv (by simp only [Complex.real_smul]; push_cast; ring)
        have hfc : Continuous (fun t => (-(z 1 : ℂ)) * uPred_d1 P τ (p - vec2 (z 0) (t * z 1))) :=
          continuous_const.mul (hu_d1_c.comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id.mul continuous_const)))
        have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hfd (hfc.intervalIntegrable 0 1)
        have hf0 : f 0 = uPred P τ (p - vec2 (z 0) 0) := by dsimp only [f]; simp
        have hf1 : f 1 = uPred P τ (p - z) := by dsimp only [f]; congr 1; ext i; fin_cases i <;> simp [vec2]
        rw [hf0, hf1] at hftc; rw [← hftc, intervalIntegral.integral_of_le zero_le_one, ← integral_Icc_eq_integral_Ioc]
        calc ‖∫ t in Set.Icc (0 : ℝ) 1, _‖ ≤ ∫ t in Set.Icc (0 : ℝ) 1, ‖_‖ := norm_integral_le_integral_norm _
          _ = |z 1| * ∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖ := by
              rw [← integral_const_mul]; refine setIntegral_congr_fun measurableSet_Icc fun t _ => ?_
              rw [norm_mul, norm_neg, Complex.norm_real, Real.norm_eq_abs]
      have htri := norm_add_le (uPred P τ (p - z) - uPred P τ (p - vec2 (z 0) 0)) (uPred P τ (p - vec2 (z 0) 0) - uPred P τ p)
      rw [sub_add_sub_cancel] at htri; linarith
    have hCcon := C_con_pos; have hCsob := C_sob_pos
    have hlin_bd : ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal ((rhoLambda P Λ p) ^ 2 * ‖psiMode P τ p - uPred P τ p‖) ≤
        ENNReal.ofReal (C_mode * τ * D ^ 2) := by
      have hpt_lin : ∀ p : Fin 2 → ℝ, ENNReal.ofReal ((rhoLambda P Λ p) ^ 2 * ‖psiMode P τ p - uPred P τ p‖) ≤
          ∫⁻ z : Fin 2 → ℝ, ENNReal.ofReal (mol2D ρ z * (2 * Λ * ρ * rhoLambda P Λ p *
            ((∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖) +
             (∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖)))) := fun p => by
        have hmolC_i : Integrable (fun z => (mol2D ρ z : ℂ)) volume := Complex.ofRealCLM.integrable_comp hmol_i
        have hdiff_eq : psiMode P τ p - uPred P τ p =
            ∫ z : Fin 2 → ℝ, (mol2D ρ z : ℂ) * (uPred P τ (p - z) - uPred P τ p) := by
          unfold psiMode
          have hsub : ∫ y, (mol2D ρ (p - y) : ℂ) * uPred P τ y = ∫ z, (mol2D ρ z : ℂ) * uPred P τ (p - z) := by
            have h := (integral_sub_left_eq_self (fun y => (mol2D ρ (p - y) : ℂ) * uPred P τ y) volume p).symm
            simp only [sub_sub_cancel] at h; exact h
          have h1 : uPred P τ p = ∫ z, (mol2D ρ z : ℂ) * uPred P τ p := by
            rw [integral_mul_const]
            have hmol1 : ∫ z : Fin 2 → ℝ, (mol2D ρ z : ℂ) = 1 := by
              change ∫ z : Fin 2 → ℝ, Complex.ofRealCLM (mol2D ρ z) = 1
              rw [Complex.ofRealCLM.integral_comp_comm hmol_i, Complex.ofRealCLM_apply, integral_mol2D hρ_pos, Complex.ofReal_one]
            rw [hmol1, one_mul]
          rw [hsub]; conv_lhs => rw [h1]
          have hi1 : Integrable (fun z => (mol2D ρ z : ℂ) * uPred P τ (p - z)) volume :=
            hmol_i.mono' ((Complex.continuous_ofReal.comp (mol2D_continuous ρ)).mul
              (hu_c.comp (continuous_const.sub continuous_id))).aestronglyMeasurable
              (Eventually.of_forall fun z => by rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, hu_norm, mul_one, abs_of_nonneg (mol2D_nonneg hρ_pos z)])
          have hi2 : Integrable (fun z => (mol2D ρ z : ℂ) * uPred P τ p) volume := hmolC_i.mul_const _
          rw [← integral_sub hi1 hi2]; congr 1; funext z; ring
        have hR : (rhoLambda P Λ p) ^ 2 * ‖psiMode P τ p - uPred P τ p‖ ≤
            ∫ z : Fin 2 → ℝ, mol2D ρ z * (2 * Λ * ρ * rhoLambda P Λ p *
              ((∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖) +
               (∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖))) := by
          rw [hdiff_eq]
          have hi_norm : Integrable (fun z => (rhoLambda P Λ p) ^ 2 * ‖(mol2D ρ z : ℂ) * (uPred P τ (p - z) - uPred P τ p)‖) volume := by
            refine (hmol_i.const_mul ((rhoLambda P Λ p) ^ 2 * 2)).mono'
              (continuous_const.mul ((Complex.continuous_ofReal.comp (mol2D_continuous ρ)).mul
                ((hu_c.comp (continuous_const.sub continuous_id)).sub continuous_const)).norm).aestronglyMeasurable
              (Eventually.of_forall fun z => ?_)
            rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (sq_nonneg _) (norm_nonneg _)),
              norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (mol2D_nonneg hρ_pos z)]
            have h2 : ‖uPred P τ (p - z) - uPred P τ p‖ ≤ 2 := (norm_sub_le _ _).trans (by linarith [hu_norm (p - z), hu_norm p])
            have h2' := mul_le_mul_of_nonneg_left h2 (mol2D_nonneg hρ_pos z)
            have h3' := mul_le_mul_of_nonneg_left h2' (sq_nonneg (rhoLambda P Λ p))
            linarith
          have hi_rhs : Integrable (fun z => mol2D ρ z * (2 * Λ * ρ * rhoLambda P Λ p *
              ((∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖) +
               (∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖)))) volume := by
            have hc1 : Continuous (fun z : Fin 2 → ℝ => ∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖) := by
              rw [continuous_iff_continuousAt]; intro z₀
              have hK : IsCompact ((Set.Icc (z₀ 0 - 1) (z₀ 0 + 1)) ×ˢ Set.Icc (0 : ℝ) 1) := isCompact_Icc.prod isCompact_Icc
              have hcc : Continuous (fun q : ℝ × ℝ => ‖uPred_d0 P τ (p - vec2 (q.2 * q.1) 0)‖) :=
                (hu_d0_c.comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_snd.mul continuous_fst; exact continuous_const))).norm
              rcases hK.exists_bound_of_continuousOn hcc.continuousOn with ⟨M, hM⟩
              refine continuousAt_of_dominated (bound := fun _ => max M 0)
                (Eventually.of_forall fun z => (hu_d0_c.comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_id.mul continuous_const; exact continuous_const))).norm.aestronglyMeasurable)
                (by filter_upwards [Metric.ball_mem_nhds z₀ zero_lt_one] with z hz
                    filter_upwards [ae_restrict_mem measurableSet_Icc] with t ht
                    have hz0 : |z 0 - z₀ 0| < 1 := by
                      have := (norm_le_pi_norm (z - z₀) 0).trans_lt (by simpa [Metric.mem_ball, dist_eq_norm] using hz)
                      simpa [Real.norm_eq_abs] using this
                    rcases abs_lt.mp hz0 with ⟨h1, h2⟩
                    rw [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)]
                    have hMt : ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖ ≤ M := by
                      simpa [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)] using hM (z 0, t) ⟨⟨by linarith, by linarith⟩, ht⟩
                    exact hMt.trans (le_max_left _ _))
                (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
                (Eventually.of_forall fun t => (hu_d0_c.comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_const.mul (continuous_apply 0); exact continuous_const))).norm.continuousAt)
            have hc2 : Continuous (fun z : Fin 2 → ℝ => ∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖) := by
              rw [continuous_iff_continuousAt]; intro z₀
              have hK : IsCompact ((Set.Icc (z₀ 0 - 1) (z₀ 0 + 1) ×ˢ Set.Icc (z₀ 1 - 1) (z₀ 1 + 1)) ×ˢ Set.Icc (0 : ℝ) 1) :=
                (isCompact_Icc.prod isCompact_Icc).prod isCompact_Icc
              have hcc : Continuous (fun q : (ℝ × ℝ) × ℝ => ‖uPred_d1 P τ (p - vec2 q.1.1 (q.2 * q.1.2))‖) :=
                (hu_d1_c.comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_fst.comp continuous_fst; exact continuous_snd.mul (continuous_snd.comp continuous_fst)))).norm
              rcases hK.exists_bound_of_continuousOn hcc.continuousOn with ⟨M, hM⟩
              refine continuousAt_of_dominated (bound := fun _ => max M 0)
                (Eventually.of_forall fun z => (hu_d1_c.comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id.mul continuous_const))).norm.aestronglyMeasurable)
                (by filter_upwards [Metric.ball_mem_nhds z₀ zero_lt_one] with z hz
                    filter_upwards [ae_restrict_mem measurableSet_Icc] with t ht
                    have hz0 : |z 0 - z₀ 0| < 1 := by simpa [Real.norm_eq_abs] using (norm_le_pi_norm (z - z₀) 0).trans_lt (by simpa [Metric.mem_ball, dist_eq_norm] using hz)
                    have hz1 : |z 1 - z₀ 1| < 1 := by simpa [Real.norm_eq_abs] using (norm_le_pi_norm (z - z₀) 1).trans_lt (by simpa [Metric.mem_ball, dist_eq_norm] using hz)
                    rcases abs_lt.mp hz0 with ⟨h1, h2⟩; rcases abs_lt.mp hz1 with ⟨h3, h4⟩
                    rw [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)]
                    have hMt : ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖ ≤ M := by
                      simpa [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)] using hM ((z 0, z 1), t) ⟨⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩, ht⟩
                    exact hMt.trans (le_max_left _ _))
                (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
                (Eventually.of_forall fun t => (hu_d1_c.comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_apply 0; exact continuous_const.mul (continuous_apply 1)))).norm.continuousAt)
            have hc12 : Continuous (fun z : Fin 2 → ℝ =>
                (∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖) +
                (∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖)) := hc1.add hc2
            have hcc_rhs : Continuous (fun z => mol2D ρ z * (2 * Λ * ρ * rhoLambda P Λ p *
                ((∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖) +
                 (∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖)))) :=
              (mol2D_continuous ρ).mul (continuous_const.mul hc12)
            exact hcc_rhs.integrable_of_hasCompactSupport
              (HasCompactSupport.of_support_subset_isCompact (isCompact_univ_pi fun _ => isCompact_Icc (a := -ρ) (b := ρ)) fun z hz => by
                by_contra hn; apply hz; dsimp only
                rw [mol2D_zero_of_normSq_ge hρ_pos (normSq_ge_of_not_mem_box hρ_pos.le hn), zero_mul])
          calc (rhoLambda P Λ p) ^ 2 * ‖∫ z, _‖
              ≤ (rhoLambda P Λ p) ^ 2 * ∫ z, ‖_‖ := mul_le_mul_of_nonneg_left (norm_integral_le_integral_norm _) (sq_nonneg _)
            _ = ∫ z, (rhoLambda P Λ p) ^ 2 * ‖_‖ := (integral_const_mul _ _).symm
            _ ≤ ∫ z, mol2D ρ z * (2 * Λ * ρ * rhoLambda P Λ p * _) := by
                refine integral_mono hi_norm hi_rhs fun z => ?_
                rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (mol2D_nonneg hρ_pos z)]
                by_cases hfar : ρ ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2
                · rw [mol2D_zero_of_normSq_ge hρ_pos hfar]; simp
                · push Not at hfar
                  have hz0 : |z 0| ≤ ρ := by
                    have h0 : |z 0| ^ 2 ≤ ρ ^ 2 := by rw [sq_abs]; nlinarith [sq_nonneg (z 1)]
                    nlinarith [abs_nonneg (z 0)]
                  have hz1 : |z 1| ≤ ρ := by
                    have h1 : |z 1| ^ 2 ≤ ρ ^ 2 := by rw [sq_abs]; nlinarith [sq_nonneg (z 0)]
                    nlinarith [abs_nonneg (z 1)]
                  have hρ2 : (rhoLambda P Λ p) ^ 2 ≤ (2 * Λ) * rhoLambda P Λ p := by nlinarith [(hρ.1 p).1, (hρ.1 p).2]
                  have hlp := hLpath p z
                  have hI0 : 0 ≤ ∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖ := setIntegral_nonneg measurableSet_Icc fun _ _ => norm_nonneg _
                  have hI1 : 0 ≤ ∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖ := setIntegral_nonneg measurableSet_Icc fun _ _ => norm_nonneg _
                  have hlp' : ‖uPred P τ (p - z) - uPred P τ p‖ ≤ ρ * ((∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖) +
                      (∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖)) := by
                    have ha := mul_le_mul_of_nonneg_right hz0 hI0
                    have hb := mul_le_mul_of_nonneg_right hz1 hI1
                    linarith
                  have hm := mul_le_mul hρ2 hlp' (norm_nonneg _) (mul_nonneg (by positivity) (hρ.1 p).1)
                  have hm2 := mul_le_mul_of_nonneg_left hm (mol2D_nonneg hρ_pos z)
                  linarith
        exact (ENNReal.ofReal_le_ofReal hR).trans (ofReal_integral_le_lintegral_ofReal' fun z =>
          mul_nonneg (mol2D_nonneg hρ_pos z) (mul_nonneg (mul_nonneg (by positivity) (hρ.1 p).1)
            (add_nonneg (setIntegral_nonneg measurableSet_Icc fun _ _ => norm_nonneg _) (setIntegral_nonneg measurableSet_Icc fun _ _ => norm_nonneg _))))
      have h2Λρ : 2 * Λ * ρ ≤ 2 := by dsimp only [ρ]; rw [show 2 * Λ * (1 / τ) = 2 * (Λ / τ) by ring]; have : Λ / τ ≤ 1 := (div_le_one hτ0).mpr hΛτ; linarith
      calc ∫⁻ p, ENNReal.ofReal ((rhoLambda P Λ p) ^ 2 * ‖psiMode P τ p - uPred P τ p‖)
          ≤ ∫⁻ p, ∫⁻ z, ENNReal.ofReal (mol2D ρ z * (2 * Λ * ρ * rhoLambda P Λ p *
              ((∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖) +
               (∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖)))) := lintegral_mono hpt_lin
        _ ≤ ∫⁻ p, ∫⁻ z, (ENNReal.ofReal (2 * mol2D ρ z) *
              ((∫⁻ t in Set.Icc (0 : ℝ) 1, ENNReal.ofReal (rhoLambda P Λ p * ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖)) +
               (∫⁻ t in Set.Icc (0 : ℝ) 1, ENNReal.ofReal (rhoLambda P Λ p * ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖)))) := by
            refine lintegral_mono fun p => lintegral_mono fun z => ?_
            have hI0 : IntegrableOn (fun t => rhoLambda P Λ p * ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖) (Set.Icc (0 : ℝ) 1) volume :=
              (continuous_const.mul (hu_d0_c.comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_id.mul continuous_const; exact continuous_const))).norm).continuousOn.integrableOn_compact isCompact_Icc
            have hI1 : IntegrableOn (fun t => rhoLambda P Λ p * ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖) (Set.Icc (0 : ℝ) 1) volume :=
              (continuous_const.mul (hu_d1_c.comp (continuous_const.sub (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id.mul continuous_const))).norm).continuousOn.integrableOn_compact isCompact_Icc
            rw [← ofReal_integral_eq_lintegral_ofReal hI0 (Eventually.of_forall fun _ => mul_nonneg (hρ.1 p).1 (norm_nonneg _)),
              ← ofReal_integral_eq_lintegral_ofReal hI1 (Eventually.of_forall fun _ => mul_nonneg (hρ.1 p).1 (norm_nonneg _)),
              integral_const_mul, integral_const_mul,
              ← ENNReal.ofReal_add (mul_nonneg (hρ.1 p).1 (setIntegral_nonneg measurableSet_Icc fun _ _ => norm_nonneg _))
                (mul_nonneg (hρ.1 p).1 (setIntegral_nonneg measurableSet_Icc fun _ _ => norm_nonneg _)),
              ← ENNReal.ofReal_mul (by have := mol2D_nonneg hρ_pos z; positivity)]
            apply ENNReal.ofReal_le_ofReal
            have hnn1 : 0 ≤ ∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖ := setIntegral_nonneg measurableSet_Icc fun _ _ => norm_nonneg _
            have hnn2 : 0 ≤ ∫ t in Set.Icc (0 : ℝ) 1, ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖ := setIntegral_nonneg measurableSet_Icc fun _ _ => norm_nonneg _
            have hstep1 := mul_le_mul_of_nonneg_right h2Λρ (mul_nonneg (hρ.1 p).1 (add_nonneg hnn1 hnn2))
            have hstep2 := mul_le_mul_of_nonneg_left hstep1 (mol2D_nonneg hρ_pos z)
            linarith
        _ = ∫⁻ z, ENNReal.ofReal (2 * mol2D ρ z) *
              ((∫⁻ t in Set.Icc (0 : ℝ) 1, ∫⁻ p, ENNReal.ofReal (rhoLambda P Λ p * ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖)) +
               (∫⁻ t in Set.Icc (0 : ℝ) 1, ∫⁻ p, ENNReal.ofReal (rhoLambda P Λ p * ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖))) := by
            have hm0 : Measurable (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) =>
                ENNReal.ofReal (2 * mol2D ρ q.2) *
                  ((∫⁻ t in Set.Icc (0 : ℝ) 1, ENNReal.ofReal (rhoLambda P Λ q.1 * ‖uPred_d0 P τ (q.1 - vec2 (t * q.2 0) 0)‖)) +
                   (∫⁻ t in Set.Icc (0 : ℝ) 1, ENNReal.ofReal (rhoLambda P Λ q.1 * ‖uPred_d1 P τ (q.1 - vec2 (q.2 0) (t * q.2 1))‖)))) := by
              have hmA : Measurable (fun r : ((Fin 2 → ℝ) × (Fin 2 → ℝ)) × ℝ =>
                  ENNReal.ofReal (rhoLambda P Λ r.1.1 * ‖uPred_d0 P τ (r.1.1 - vec2 (r.2 * r.1.2 0) 0)‖)) :=
                ENNReal.measurable_ofReal.comp ((hrho_m.comp (measurable_fst.comp measurable_fst)).mul
                  (hu_d0_c.norm.measurable.comp ((measurable_fst.comp measurable_fst).sub (Measurable.of_eval fun i => by fin_cases i; exact measurable_snd.mul ((measurable_pi_apply 0).comp (measurable_snd.comp measurable_fst)); exact measurable_const))))
              have hmB : Measurable (fun r : ((Fin 2 → ℝ) × (Fin 2 → ℝ)) × ℝ =>
                  ENNReal.ofReal (rhoLambda P Λ r.1.1 * ‖uPred_d1 P τ (r.1.1 - vec2 (r.1.2 0) (r.2 * r.1.2 1))‖)) :=
                ENNReal.measurable_ofReal.comp ((hrho_m.comp (measurable_fst.comp measurable_fst)).mul
                  (hu_d1_c.norm.measurable.comp ((measurable_fst.comp measurable_fst).sub (Measurable.of_eval fun i => by fin_cases i; exact (measurable_pi_apply 0).comp (measurable_snd.comp measurable_fst); exact measurable_snd.mul ((measurable_pi_apply 1).comp (measurable_snd.comp measurable_fst))))))
              have hmA' : Measurable (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) =>
                  ∫⁻ t in Set.Icc (0 : ℝ) 1, ENNReal.ofReal (rhoLambda P Λ q.1 * ‖uPred_d0 P τ (q.1 - vec2 (t * q.2 0) 0)‖)) :=
                hmA.lintegral_prod_right'
              have hmB' : Measurable (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) =>
                  ∫⁻ t in Set.Icc (0 : ℝ) 1, ENNReal.ofReal (rhoLambda P Λ q.1 * ‖uPred_d1 P τ (q.1 - vec2 (q.2 0) (t * q.2 1))‖)) :=
                hmB.lintegral_prod_right'
              exact (ENNReal.measurable_ofReal.comp (measurable_const.mul ((mol2D_continuous ρ).comp continuous_snd).measurable)).mul (hmA'.add hmB')
            rw [lintegral_lintegral_swap hm0.aemeasurable]
            refine lintegral_congr fun z => ?_
            have hmA_z : Measurable (fun r : (Fin 2 → ℝ) × ℝ =>
                ENNReal.ofReal (rhoLambda P Λ r.1 * ‖uPred_d0 P τ (r.1 - vec2 (r.2 * z 0) 0)‖)) :=
              ENNReal.measurable_ofReal.comp ((hrho_m.comp measurable_fst).mul
                (hu_d0_c.norm.measurable.comp (measurable_fst.sub (Measurable.of_eval fun i => by fin_cases i; exact measurable_snd.mul measurable_const; exact measurable_const))))
            have hmB_z : Measurable (fun r : (Fin 2 → ℝ) × ℝ =>
                ENNReal.ofReal (rhoLambda P Λ r.1 * ‖uPred_d1 P τ (r.1 - vec2 (z 0) (r.2 * z 1))‖)) :=
              ENNReal.measurable_ofReal.comp ((hrho_m.comp measurable_fst).mul
                (hu_d1_c.norm.measurable.comp (measurable_fst.sub (Measurable.of_eval fun i => by fin_cases i; exact measurable_const; exact measurable_snd.mul measurable_const))))
            have hmA_z' : Measurable (fun p : Fin 2 → ℝ =>
                ∫⁻ t in Set.Icc (0 : ℝ) 1, ENNReal.ofReal (rhoLambda P Λ p * ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖)) :=
              hmA_z.lintegral_prod_right'
            rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top, lintegral_add_left hmA_z']
            congr 1; congr 1
            · rw [lintegral_lintegral_swap hmA_z.aemeasurable]
            · rw [lintegral_lintegral_swap hmB_z.aemeasurable]
        _ ≤ ∫⁻ z, ENNReal.ofReal (2 * mol2D ρ z) *
              (ENNReal.ofReal (1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2) +
               ENNReal.ofReal (1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2)) := by
            refine lintegral_mono fun z => mul_le_mul_of_nonneg_left (add_le_add ?_ ?_) bot_le
            · calc ∫⁻ t in Set.Icc (0 : ℝ) 1, ∫⁻ p, ENNReal.ofReal (rhoLambda P Λ p * ‖uPred_d0 P τ (p - vec2 (t * z 0) 0)‖)
                  ≤ ∫⁻ _t in Set.Icc (0 : ℝ) 1, ENNReal.ofReal (1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2) := by
                    refine setLIntegral_mono' measurableSet_Icc fun t _ => ?_
                    have hsh := hshift_grad 0 (vec2 (t * z 0) 0); simp only [↓reduceIte] at hsh
                    rw [← ofReal_integral_eq_lintegral_ofReal hsh.1 (Eventually.of_forall fun p => mul_nonneg (hρ.1 p).1 (norm_nonneg _))]
                    exact ENNReal.ofReal_le_ofReal hsh.2
                _ = ENNReal.ofReal (1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2) := by
                    rw [setLIntegral_const, Real.volume_Icc, sub_zero, ENNReal.ofReal_one, mul_one]
            · calc ∫⁻ t in Set.Icc (0 : ℝ) 1, ∫⁻ p, ENNReal.ofReal (rhoLambda P Λ p * ‖uPred_d1 P τ (p - vec2 (z 0) (t * z 1))‖)
                  ≤ ∫⁻ _t in Set.Icc (0 : ℝ) 1, ENNReal.ofReal (1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2) := by
                    refine setLIntegral_mono' measurableSet_Icc fun t _ => ?_
                    have hsh := hshift_grad 1 (vec2 (z 0) (t * z 1)); simp only [Fin.reduceEq, ↓reduceIte] at hsh
                    rw [← ofReal_integral_eq_lintegral_ofReal hsh.1 (Eventually.of_forall fun p => mul_nonneg (hρ.1 p).1 (norm_nonneg _))]
                    exact ENNReal.ofReal_le_ofReal hsh.2
                _ = ENNReal.ofReal (1500 * (C_con ^ 2 + C_sob) * τ * D ^ 2) := by
                    rw [setLIntegral_const, Real.volume_Icc, sub_zero, ENNReal.ofReal_one, mul_one]
        _ ≤ ENNReal.ofReal (C_mode * τ * D ^ 2) := by
            rw [← ENNReal.ofReal_add (by positivity) (by positivity),
              lintegral_mul_const' _ _ ENNReal.ofReal_ne_top,
              ← ofReal_integral_eq_lintegral_ofReal (hmol_i.const_mul 2) (Eventually.of_forall fun z => mul_nonneg (by norm_num) (mol2D_nonneg hρ_pos z)),
              integral_const_mul, integral_mol2D hρ_pos, mul_one, ← ENNReal.ofReal_mul (by norm_num : (0 : ℝ) ≤ 2)]
            apply ENNReal.ofReal_le_ofReal
            have hc : 2 * (1500 * (C_con ^ 2 + C_sob) + 1500 * (C_con ^ 2 + C_sob)) ≤ C_mode := by
              unfold C_mode K1_mol2D; nlinarith [sq_nonneg C_con]
            have hnn : 0 ≤ τ * D ^ 2 := by positivity
            nlinarith
    have hint_ap : Integrable (fun p => (rhoLambda P Λ p) ^ 2 * ‖psiMode P τ p - uPred P τ p‖) volume := by
      refine ⟨((hrho_m.pow_const 2).aestronglyMeasurable.mul (hpsi_reg.1.sub hu_c).norm.aestronglyMeasurable), ?_⟩
      refine lt_of_eq_of_lt ?_ (hlin_bd.trans_lt ENNReal.ofReal_lt_top)
      refine lintegral_congr fun p => Real.eNorm_eq_ofReal (mul_nonneg (sq_nonneg _) (norm_nonneg _))
    refine ⟨hint_ap, ?_⟩
    have hof := ofReal_integral_eq_lintegral_ofReal hint_ap (Eventually.of_forall fun p => mul_nonneg (sq_nonneg _) (norm_nonneg _))
    rw [← hof] at hlin_bd
    exact (ENNReal.ofReal_le_ofReal_iff (by have := C_mode_pos; positivity)).mp hlin_bd
  -- Box `[0, L]^2` gradient bound
  have hbox_eq : box0L L = Set.pi Set.univ fun _ : Fin 2 => Set.Icc (0 : ℝ) L := by
    ext p; simp only [box0L, Set.mem_ofPred_eq, Set.mem_univ_pi, Set.mem_Icc]
    exact ⟨fun ⟨h0l, h0u, h1l, h1u⟩ i => by fin_cases i; exact ⟨h0l, h0u⟩; exact ⟨h1l, h1u⟩,
      fun h => ⟨(h 0).1, (h 0).2, (h 1).1, (h 1).2⟩⟩
  have hbox_comp : IsCompact (box0L L) := hbox_eq ▸ isCompact_univ_pi fun _ : Fin 2 => isCompact_Icc
  have hbox_meas : MeasurableSet (box0L L) := hbox_eq ▸ MeasurableSet.univ_pi fun _ : Fin 2 => measurableSet_Icc
  have hbox_grad : ∀ a : Fin 2, Integrable (fun p => ‖psiMode_d1 P τ a p‖) (volume.restrict (box0L L)) ∧
      ∫ p in box0L L, ‖psiMode_d1 P τ a p‖ ≤ C_mode * (L * τ * D + D ^ 2) := fun a => by
    have hbi : IntegrableOn (fun p => ‖psiMode_d1 P τ a p‖) (box0L L) volume :=
      (hpsi_reg.2.1 a).norm.continuousOn.integrableOn_compact hbox_comp
    refine ⟨hbi, ?_⟩
    have hCcon := C_con_pos; have hCsob := C_sob_pos
    have hshift_box : ∀ z : Fin 2 → ℝ, ∫ p in box0L L, ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖ ≤
        7 * (20 * C_con * L * τ * D + (3 / 2 : ℝ) * C_sob * D ^ 2 + 120 * C_con ^ 2 * τ * D ^ 2) := fun z => by
      have hpi7 : 2 * Real.pi ≤ 7 := by linarith [Real.pi_lt_d2]
      fin_cases a
      · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte]
        have hdom : ∀ p, ‖uPred_d0 P τ (p - z)‖ ≤ 7 * (|phiVert_d0 P τ (p - z)| + (1 / 2 : ℝ) * hTauField P τ (p - z) +
            |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)|) := fun p => by
          unfold uPred_d0 phiHoriz_d0
          simp only [norm_mul, hu_norm, mul_one, Complex.norm_I, Complex.norm_ofNat,
            Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos]
          have htri1 := abs_add_le ((1 / 2 : ℝ) * hTauField P τ (p - z) - vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)) (phiVert_d0 P τ (p - z))
          have htri2 := abs_sub ((1 / 2 : ℝ) * hTauField P τ (p - z)) (vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z))
          rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), abs_of_nonneg (hvh.2.2.2.2.1 _).1] at htri2
          have hnn := abs_nonneg ((1 / 2 : ℝ) * hTauField P τ (p - z) - vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z) + phiVert_d0 P τ (p - z))
          nlinarith
        have hbox_v : ∫ p in box0L L, |phiVert_d0 P τ (p - z)| ≤ 20 * C_con * L * τ * D := by
          have hpre : fin2EquivProd ⁻¹' (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) = box0L L := by
            ext p; simp only [Set.mem_preimage, Set.mem_prod, Set.mem_Icc, box0L, Set.mem_ofPred_eq, fin2EquivProd]
            tauto
          have h1 : ∫ p in box0L L, |phiVert_d0 P τ (p - z)| =
              ∫ q in Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L, |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))| := by
            rw [← hpre]
            have hc := fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
              (fun q : ℝ × ℝ => |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) (Set.Icc 0 L ×ˢ Set.Icc 0 L)
            rw [← hc]; refine setIntegral_congr_fun (hpre ▸ hbox_meas) fun p _ => ?_
            change |phiVert_d0 P τ (p - z)| = |phiVert_d0 P τ (vec2 (p 0 - z 0) (p 1 - z 1))|
            rw [show vec2 (p 0 - z 0) (p 1 - z 1) = p - z by ext i; fin_cases i <;> rfl]
          rw [h1, Measure.volume_eq_prod, ← Measure.prod_restrict]
          have hcc : Continuous (fun q : ℝ × ℝ => |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) :=
            (hder.1.2.2.2.2.1.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst.sub continuous_const; exact continuous_snd.sub continuous_const)).abs
          have hci : Integrable (fun q : ℝ × ℝ => |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|)
              ((volume.restrict (Set.Icc (0 : ℝ) L)).prod (volume.restrict (Set.Icc (0 : ℝ) L))) := by
            rw [Measure.prod_restrict]; exact hcc.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
          rw [integral_prod_symm _ hci]
          calc ∫ y in Set.Icc (0 : ℝ) L, ∫ x in Set.Icc (0 : ℝ) L, |phiVert_d0 P τ (vec2 (x - z 0) (y - z 1))|
              ≤ ∫ _y in Set.Icc (0 : ℝ) L, (20 * C_con * τ * D) := by
                refine setIntegral_mono_on hci.integral_prod_right (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
                  measurableSet_Icc fun y _ => ?_
                calc ∫ x in Set.Icc (0 : ℝ) L, |phiVert_d0 P τ (vec2 (x - z 0) (y - z 1))|
                    ≤ ∫ x : ℝ, |phiVert_d0 P τ (vec2 (x - z 0) (y - z 1))| :=
                      setIntegral_le_integral ((htr.2.1 (y - z 1)).1.comp_sub_right (z 0)) (Eventually.of_forall fun _ => abs_nonneg _)
                  _ = ∫ x : ℝ, |phiVert_d0 P τ (vec2 x (y - z 1))| := integral_sub_right_eq_self (fun x => |phiVert_d0 P τ (vec2 x (y - z 1))|) (z 0)
                  _ ≤ 20 * C_con * τ * D := (htr.2.1 (y - z 1)).2
            _ = 20 * C_con * L * τ * D := by
                rw [setIntegral_const, Measure.real, Real.volume_Icc, sub_zero, ENNReal.toReal_ofReal hL.le, smul_eq_mul]; ring
        have hbox_h : ∫ p in box0L L, ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)|) ≤
            (3 / 2 : ℝ) * C_sob * D ^ 2 + 120 * C_con ^ 2 * τ * D ^ 2 := by
          have hi := ((hvh.2.2.2.2.2.2.2.1.1.comp_sub_right z).const_mul (1 / 2 : ℝ)).add (htr.2.2.2.1.1.comp_sub_right z)
          calc _ ≤ ∫ p : Fin 2 → ℝ, ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)|) :=
                setIntegral_le_integral hi (Eventually.of_forall fun p => add_nonneg (mul_nonneg (by norm_num) (hvh.2.2.2.2.1 _).1) (abs_nonneg _))
            _ = (1 / 2 : ℝ) * (∫ p, hTauField P τ p) + ∫ p, |vTauField P τ p * phiHoriz_d1 P τ p| := by
                rw [integral_add ((hvh.2.2.2.2.2.2.2.1.1.comp_sub_right z).const_mul _) (htr.2.2.2.1.1.comp_sub_right z),
                  integral_const_mul, integral_sub_right_eq_self (hTauField P τ) z,
                  integral_sub_right_eq_self (fun p => |vTauField P τ p * phiHoriz_d1 P τ p|) z]
            _ ≤ _ := by linarith [hvh.2.2.2.2.2.2.2.1.2.2, htr.2.2.2.1.2]
        have hi_lhs : IntegrableOn (fun p => ‖uPred_d0 P τ (p - z)‖) (box0L L) volume :=
          (hu_d0_c.comp (continuous_id.sub continuous_const)).norm.continuousOn.integrableOn_compact hbox_comp
        have hi1 : IntegrableOn (fun p => |phiVert_d0 P τ (p - z)|) (box0L L) volume :=
          (hder.1.2.2.2.2.1.comp (continuous_id.sub continuous_const)).abs.continuousOn.integrableOn_compact hbox_comp
        have hi2 : IntegrableOn (fun p => (1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)|) (box0L L) volume :=
          ((continuous_const.mul (hvh.2.1.1.comp (continuous_id.sub continuous_const))).add
            ((hvh.1.1.1.comp (continuous_id.sub continuous_const)).mul (hder.1.2.2.2.1.comp (continuous_id.sub continuous_const))).abs).continuousOn.integrableOn_compact hbox_comp
        have hi_rhs : IntegrableOn (fun p => 7 * (|phiVert_d0 P τ (p - z)| + ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)|))) (box0L L) volume :=
          (hi1.add hi2).const_mul 7
        calc ∫ p in box0L L, ‖uPred_d0 P τ (p - z)‖
            ≤ ∫ p in box0L L, 7 * (|phiVert_d0 P τ (p - z)| + ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)|)) :=
              setIntegral_mono_on hi_lhs hi_rhs hbox_meas fun p _ => by linarith [hdom p]
          _ = 7 * ((∫ p in box0L L, |phiVert_d0 P τ (p - z)|) + (∫ p in box0L L, ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)|))) := by
              rw [integral_const_mul, integral_add hi1 hi2]
          _ ≤ _ := by linarith
      · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte]
        have hdom : ∀ p, ‖uPred_d1 P τ (p - z)‖ ≤ 7 * (|phiHoriz_d1 P τ (p - z)| + (1 / 2 : ℝ) * hTauField P τ (p - z) +
            |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|) := fun p => by
          unfold uPred_d1 phiVert_d1
          simp only [norm_mul, hu_norm, mul_one, Complex.norm_I, Complex.norm_ofNat,
            Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos]
          have htri1 := abs_add_le (phiHoriz_d1 P τ (p - z)) ((1 / 2 : ℝ) * hTauField P τ (p - z) + vTauField P τ (p - z) * phiVert_d0 P τ (p - z))
          have htri2 := abs_add_le ((1 / 2 : ℝ) * hTauField P τ (p - z)) (vTauField P τ (p - z) * phiVert_d0 P τ (p - z))
          rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), abs_of_nonneg (hvh.2.2.2.2.1 _).1] at htri2
          have hnn := abs_nonneg (phiHoriz_d1 P τ (p - z) + ((1 / 2 : ℝ) * hTauField P τ (p - z) + vTauField P τ (p - z) * phiVert_d0 P τ (p - z)))
          nlinarith
        have hbox_h1 : ∫ p in box0L L, |phiHoriz_d1 P τ (p - z)| ≤ 20 * C_con * L * τ * D := by
          have hpre : fin2EquivProd ⁻¹' (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) = box0L L := by
            ext p; simp only [Set.mem_preimage, Set.mem_prod, Set.mem_Icc, box0L, Set.mem_ofPred_eq, fin2EquivProd]
            tauto
          have h1 : ∫ p in box0L L, |phiHoriz_d1 P τ (p - z)| =
              ∫ q in Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L, |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))| := by
            rw [← hpre]
            have hc := fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
              (fun q : ℝ × ℝ => |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) (Set.Icc 0 L ×ˢ Set.Icc 0 L)
            rw [← hc]; refine setIntegral_congr_fun (hpre ▸ hbox_meas) fun p _ => ?_
            change |phiHoriz_d1 P τ (p - z)| = |phiHoriz_d1 P τ (vec2 (p 0 - z 0) (p 1 - z 1))|
            rw [show vec2 (p 0 - z 0) (p 1 - z 1) = p - z by ext i; fin_cases i <;> rfl]
          rw [h1, Measure.volume_eq_prod, ← Measure.prod_restrict]
          have hcc : Continuous (fun q : ℝ × ℝ => |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) :=
            (hder.1.2.2.2.1.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst.sub continuous_const; exact continuous_snd.sub continuous_const)).abs
          have hci : Integrable (fun q : ℝ × ℝ => |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|)
              ((volume.restrict (Set.Icc (0 : ℝ) L)).prod (volume.restrict (Set.Icc (0 : ℝ) L))) := by
            rw [Measure.prod_restrict]; exact hcc.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
          rw [integral_prod _ hci]
          calc ∫ x in Set.Icc (0 : ℝ) L, ∫ y in Set.Icc (0 : ℝ) L, |phiHoriz_d1 P τ (vec2 (x - z 0) (y - z 1))|
              ≤ ∫ _x in Set.Icc (0 : ℝ) L, (20 * C_con * τ * D) := by
                refine setIntegral_mono_on hci.integral_prod_left (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
                  measurableSet_Icc fun x _ => ?_
                calc ∫ y in Set.Icc (0 : ℝ) L, |phiHoriz_d1 P τ (vec2 (x - z 0) (y - z 1))|
                    ≤ ∫ y : ℝ, |phiHoriz_d1 P τ (vec2 (x - z 0) (y - z 1))| :=
                      setIntegral_le_integral ((htr.1 (x - z 0)).1.comp_sub_right (z 1)) (Eventually.of_forall fun _ => abs_nonneg _)
                  _ = ∫ y : ℝ, |phiHoriz_d1 P τ (vec2 (x - z 0) y)| := integral_sub_right_eq_self (fun y => |phiHoriz_d1 P τ (vec2 (x - z 0) y)|) (z 1)
                  _ ≤ 20 * C_con * τ * D := (htr.1 (x - z 0)).2
            _ = 20 * C_con * L * τ * D := by
                rw [setIntegral_const, Measure.real, Real.volume_Icc, sub_zero, ENNReal.toReal_ofReal hL.le, smul_eq_mul]; ring
        have hbox_h : ∫ p in box0L L, ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|) ≤
            (3 / 2 : ℝ) * C_sob * D ^ 2 + 120 * C_con ^ 2 * τ * D ^ 2 := by
          have hi := ((hvh.2.2.2.2.2.2.2.1.1.comp_sub_right z).const_mul (1 / 2 : ℝ)).add (htr.2.2.2.2.1.1.comp_sub_right z)
          calc _ ≤ ∫ p : Fin 2 → ℝ, ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|) :=
                setIntegral_le_integral hi (Eventually.of_forall fun p => add_nonneg (mul_nonneg (by norm_num) (hvh.2.2.2.2.1 _).1) (abs_nonneg _))
            _ = (1 / 2 : ℝ) * (∫ p, hTauField P τ p) + ∫ p, |vTauField P τ p * phiVert_d0 P τ p| := by
                rw [integral_add ((hvh.2.2.2.2.2.2.2.1.1.comp_sub_right z).const_mul _) (htr.2.2.2.2.1.1.comp_sub_right z),
                  integral_const_mul, integral_sub_right_eq_self (hTauField P τ) z,
                  integral_sub_right_eq_self (fun p => |vTauField P τ p * phiVert_d0 P τ p|) z]
            _ ≤ _ := by linarith [hvh.2.2.2.2.2.2.2.1.2.2, htr.2.2.2.2.1.2]
        have hi_lhs : IntegrableOn (fun p => ‖uPred_d1 P τ (p - z)‖) (box0L L) volume :=
          (hu_d1_c.comp (continuous_id.sub continuous_const)).norm.continuousOn.integrableOn_compact hbox_comp
        have hi1 : IntegrableOn (fun p => |phiHoriz_d1 P τ (p - z)|) (box0L L) volume :=
          (hder.1.2.2.2.1.comp (continuous_id.sub continuous_const)).abs.continuousOn.integrableOn_compact hbox_comp
        have hi2 : IntegrableOn (fun p => (1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|) (box0L L) volume :=
          ((continuous_const.mul (hvh.2.1.1.comp (continuous_id.sub continuous_const))).add
            ((hvh.1.1.1.comp (continuous_id.sub continuous_const)).mul (hder.1.2.2.2.2.1.comp (continuous_id.sub continuous_const))).abs).continuousOn.integrableOn_compact hbox_comp
        have hi_rhs : IntegrableOn (fun p => 7 * (|phiHoriz_d1 P τ (p - z)| + ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|))) (box0L L) volume :=
          (hi1.add hi2).const_mul 7
        calc ∫ p in box0L L, ‖uPred_d1 P τ (p - z)‖
            ≤ ∫ p in box0L L, 7 * (|phiHoriz_d1 P τ (p - z)| + ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|)) :=
              setIntegral_mono_on hi_lhs hi_rhs hbox_meas fun p _ => by linarith [hdom p]
          _ = 7 * ((∫ p in box0L L, |phiHoriz_d1 P τ (p - z)|) + (∫ p in box0L L, ((1 / 2 : ℝ) * hTauField P τ (p - z) + |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|))) := by
              rw [integral_const_mul, integral_add hi1 hi2]
          _ ≤ _ := by linarith
    have hpt_box : ∀ p, ‖psiMode_d1 P τ a p‖ ≤
        ∫ z : Fin 2 → ℝ, mol2D ρ z * ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖ := fun p => by
      rw [hpsi_d1_comm a p]
      have hsub : ∫ y : Fin 2 → ℝ, (mol2D ρ (p - y) : ℂ) * (if a = 0 then uPred_d0 P τ y else uPred_d1 P τ y) =
          ∫ z : Fin 2 → ℝ, (mol2D ρ z : ℂ) * (if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)) := by
        simpa [sub_sub_cancel] using (integral_sub_left_eq_self (fun y => (mol2D ρ (p - y) : ℂ) * (if a = 0 then uPred_d0 P τ y else uPred_d1 P τ y)) volume p).symm
      rw [hsub]
      refine (norm_integral_le_integral_norm _).trans_eq ?_
      congr 1; funext z; rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (mol2D_nonneg hρ_pos z)]
    have hdu_c : Continuous (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) =>
        mol2D ρ q.2 * ‖if a = 0 then uPred_d0 P τ (q.1 - q.2) else uPred_d1 P τ (q.1 - q.2)‖) :=
      ((mol2D_continuous ρ).comp continuous_snd).mul (by
        fin_cases a
        · exact (hu_d0_c.comp (continuous_fst.sub continuous_snd)).norm
        · exact (hu_d1_c.comp (continuous_fst.sub continuous_snd)).norm)
    have hprod_box : Integrable (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) =>
        mol2D ρ q.2 * ‖if a = 0 then uPred_d0 P τ (q.1 - q.2) else uPred_d1 P τ (q.1 - q.2)‖)
        ((volume.restrict (box0L L)).prod volume) := by
      refine ⟨hdu_c.aestronglyMeasurable, ?_⟩
      let C_box : ℝ := 7 * (20 * C_con * L * τ * D + (3 / 2 : ℝ) * C_sob * D ^ 2 + 120 * C_con ^ 2 * τ * D ^ 2)
      have hCb_nn : 0 ≤ C_box := by dsimp only [C_box]; positivity
      have hlin : ∫⁻ q : (Fin 2 → ℝ) × (Fin 2 → ℝ), ENNReal.ofReal (mol2D ρ q.2 *
            ‖if a = 0 then uPred_d0 P τ (q.1 - q.2) else uPred_d1 P τ (q.1 - q.2)‖)
            ∂((volume.restrict (box0L L)).prod volume) < ⊤ := by
        rw [lintegral_prod_symm (f := fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) => ENNReal.ofReal (mol2D ρ q.2 *
              ‖if a = 0 then uPred_d0 P τ (q.1 - q.2) else uPred_d1 P τ (q.1 - q.2)‖))
          (ENNReal.measurable_ofReal.comp hdu_c.measurable).aemeasurable]
        have hslice : ∀ z : Fin 2 → ℝ, ∫⁻ p in box0L L, ENNReal.ofReal (mol2D ρ z *
              ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖) ≤
            ENNReal.ofReal (mol2D ρ z * C_box) := fun z => by
          simp_rw [ENNReal.ofReal_mul (mol2D_nonneg hρ_pos z)]
          rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
          gcongr
          have hc_z : Continuous (fun p => ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖) := by
            fin_cases a
            · exact (hu_d0_c.comp (continuous_id.sub continuous_const)).norm
            · exact (hu_d1_c.comp (continuous_id.sub continuous_const)).norm
          have hi_z : IntegrableOn (fun p => ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖) (box0L L) volume :=
            hc_z.continuousOn.integrableOn_compact hbox_comp
          rw [← ofReal_integral_eq_lintegral_ofReal hi_z (Eventually.of_forall fun _ => norm_nonneg _)]
          exact ENNReal.ofReal_le_ofReal (hshift_box z)
        have htot : (∫⁻ z : Fin 2 → ℝ, ∫⁻ p in box0L L, ENNReal.ofReal (mol2D ρ z *
              ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖)) ≤ ENNReal.ofReal C_box := by
          calc _ ≤ ∫⁻ z, ENNReal.ofReal (mol2D ρ z * C_box) := lintegral_mono hslice
            _ = ENNReal.ofReal (∫ z, mol2D ρ z * C_box) :=
                (ofReal_integral_eq_lintegral_ofReal (hmol_i.mul_const _) (Eventually.of_forall fun z => mul_nonneg (mol2D_nonneg hρ_pos z) hCb_nn)).symm
            _ = ENNReal.ofReal C_box := by rw [integral_mul_const, integral_mol2D hρ_pos, one_mul]
        exact lt_of_le_of_lt htot ENNReal.ofReal_lt_top
      refine lt_of_eq_of_lt ?_ hlin
      exact lintegral_congr fun q => Real.eNorm_eq_ofReal (mul_nonneg (mol2D_nonneg hρ_pos q.2) (norm_nonneg _))
    calc ∫ p in box0L L, ‖psiMode_d1 P τ a p‖
        ≤ ∫ p in box0L L, ∫ z, mol2D ρ z * ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖ :=
          integral_mono hbi hprod_box.integral_prod_left hpt_box
      _ = ∫ z, ∫ p in box0L L, mol2D ρ z * ‖if a = 0 then uPred_d0 P τ (p - z) else uPred_d1 P τ (p - z)‖ :=
          integral_integral_swap hprod_box
      _ ≤ ∫ z, mol2D ρ z * (7 * (20 * C_con * L * τ * D + (3 / 2 : ℝ) * C_sob * D ^ 2 + 120 * C_con ^ 2 * τ * D ^ 2)) :=
          integral_mono hprod_box.integral_prod_right (hmol_i.mul_const _) fun z => by
            rw [integral_const_mul]; exact mul_le_mul_of_nonneg_left (hshift_box z) (mol2D_nonneg hρ_pos z)
      _ = 7 * (20 * C_con * L * τ * D + (3 / 2 : ℝ) * C_sob * D ^ 2 + 120 * C_con ^ 2 * τ * D ^ 2) := by
          rw [integral_mul_const, integral_mol2D hρ_pos, one_mul]
      _ ≤ C_mode * (L * τ * D + D ^ 2) := by
          have hc1 : 140 * C_con ≤ C_mode := by unfold C_mode K1_mol2D; nlinarith [sq_nonneg C_con]
          have hc2 : (21 / 2 : ℝ) * C_sob + 840 * C_con ^ 2 ≤ C_mode := by unfold C_mode K1_mol2D; nlinarith [sq_nonneg C_con]
          have hτle : 840 * C_con ^ 2 * τ * D ^ 2 ≤ 840 * C_con ^ 2 * D ^ 2 := by nlinarith [sq_nonneg (C_con * D)]
          have hnn1 : 0 ≤ L * τ * D := by positivity
          have hnn2 : 0 ≤ D ^ 2 := sq_nonneg D
          nlinarith
  -- Slice integrability `∀ x, Integrable (fun y => ‖psiMode_d1 P τ 1 (vec2 x y)‖) volume`
  have hslice_psi1 : ∀ x : ℝ, Integrable (fun y => ‖psiMode_d1 P τ 1 (vec2 x y)‖) volume := fun x => by
    have hK_c : Continuous (fun y : ℝ => ‖psiMode_d1 P τ 1 (vec2 x y)‖) :=
      (hpsi_reg.2.1 1).norm.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id)
    have hlin : ∫⁻ y : ℝ, ENNReal.ofReal ‖psiMode_d1 P τ 1 (vec2 x y)‖ < ⊤ := by
      have hpt : ∀ y : ℝ, ENNReal.ofReal ‖psiMode_d1 P τ 1 (vec2 x y)‖ ≤
          ∫⁻ z : Fin 2 → ℝ, ENNReal.ofReal (mol2D ρ z * ‖uPred_d1 P τ (vec2 (x - z 0) (y - z 1))‖) := fun y => by
        have hR : ‖psiMode_d1 P τ 1 (vec2 x y)‖ ≤ ∫ z, mol2D ρ z * ‖uPred_d1 P τ (vec2 (x - z 0) (y - z 1))‖ := by
          rw [hpsi_d1_comm 1 (vec2 x y)]; simp only [Fin.reduceEq, ↓reduceIte]
          have hsub := (integral_sub_left_eq_self (fun w => (mol2D ρ (vec2 x y - w) : ℂ) * uPred_d1 P τ w) volume (vec2 x y)).symm
          simp only [sub_sub_cancel] at hsub; rw [hsub]
          refine (norm_integral_le_integral_norm _).trans_eq ?_
          congr 1; funext z
          rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (mol2D_nonneg hρ_pos z),
            show vec2 x y - z = vec2 (x - z 0) (y - z 1) by ext i; fin_cases i <;> simp [vec2]]
        exact (ENNReal.ofReal_le_ofReal hR).trans (ofReal_integral_le_lintegral_ofReal' fun z => mul_nonneg (mol2D_nonneg hρ_pos z) (norm_nonneg _))
      let boxX : Set (Fin 2 → ℝ) := Set.pi Set.univ fun i : Fin 2 => if i = 0 then Set.Icc (x - ρ) (x + ρ) else Set.Icc (-(L + 1)) (L + 1)
      have hMx_c : Continuous (fun q : Fin 2 → ℝ => (1 / 2 : ℝ) * hTauField P τ q + |vTauField P τ q * phiVert_d0 P τ q|) :=
        (continuous_const.mul hvh.2.1.1).add (hvh.1.1.1.mul hder.1.2.2.2.2.1).abs
      rcases (isCompact_univ_pi fun i : Fin 2 => by split_ifs <;> exact isCompact_Icc : IsCompact boxX).exists_bound_of_continuousOn
        hMx_c.continuousOn with ⟨Mx, hMx⟩
      let M_tot : ℝ := 7 * (20 * C_con * τ * D + (2 * (L + 1)) * max Mx 0)
      have hM_nn : 0 ≤ M_tot := by dsimp only [M_tot]; have := C_con_pos; positivity
      have hslice_z : ∀ z : Fin 2 → ℝ, z 0 ^ 2 + z 1 ^ 2 < ρ ^ 2 →
          ∫⁻ y : ℝ, ENNReal.ofReal (mol2D ρ z * ‖uPred_d1 P τ (vec2 (x - z 0) (y - z 1))‖) ≤
          ENNReal.ofReal (mol2D ρ z * M_tot) := fun z hz => by
        simp_rw [ENNReal.ofReal_mul (mol2D_nonneg hρ_pos z)]
        rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
        gcongr
        have hz0 : |z 0| ≤ ρ := by
          have h0 : |z 0| ^ 2 ≤ ρ ^ 2 := by rw [sq_abs]; nlinarith [sq_nonneg (z 1)]
          nlinarith [abs_nonneg (z 0)]
        have hdom_y : ∀ y : ℝ, ‖uPred_d1 P τ (vec2 (x - z 0) (y - z 1))‖ ≤
            7 * |phiHoriz_d1 P τ (vec2 (x - z 0) (y - z 1))| +
            (Set.Icc (-(L + 1) + z 1) (L + 1 + z 1)).indicator (fun _ => 7 * max Mx 0) y := fun y => by
          have h1 : ‖uPred_d1 P τ (vec2 (x - z 0) (y - z 1))‖ ≤ 7 * |phiHoriz_d1 P τ (vec2 (x - z 0) (y - z 1))| +
              7 * ((1 / 2 : ℝ) * hTauField P τ (vec2 (x - z 0) (y - z 1)) + |vTauField P τ (vec2 (x - z 0) (y - z 1)) * phiVert_d0 P τ (vec2 (x - z 0) (y - z 1))|) := by
            unfold uPred_d1 phiVert_d1
            simp only [norm_mul, hu_norm, mul_one, Complex.norm_I, Complex.norm_ofNat,
              Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos]
            have hpi7 : 2 * Real.pi ≤ 7 := by linarith [Real.pi_lt_d2]
            let pt := vec2 (x - z 0) (y - z 1)
            have htri1 := abs_add_le (phiHoriz_d1 P τ pt) ((1 / 2 : ℝ) * hTauField P τ pt + vTauField P τ pt * phiVert_d0 P τ pt)
            have htri2 := abs_add_le ((1 / 2 : ℝ) * hTauField P τ pt) (vTauField P τ pt * phiVert_d0 P τ pt)
            rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), abs_of_nonneg (hvh.2.2.2.2.1 pt).1] at htri2
            have hnn := abs_nonneg (phiHoriz_d1 P τ pt + ((1 / 2 : ℝ) * hTauField P τ pt + vTauField P τ pt * phiVert_d0 P τ pt))
            nlinarith
          by_cases hy : y ∈ Set.Icc (-(L + 1) + z 1) (L + 1 + z 1)
          · rw [Set.indicator_of_mem hy]
            have hmem : vec2 (x - z 0) (y - z 1) ∈ boxX := fun i _ => by
              fin_cases i
              · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte, vec2_zero, Set.mem_Icc]; rcases abs_le.mp hz0 with ⟨a1, a2⟩; exact ⟨by linarith, by linarith⟩
              · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte, vec2_one, Set.mem_Icc]; exact ⟨by linarith [hy.1], by linarith [hy.2]⟩
            have hb0 : |((1 / 2 : ℝ) * hTauField P τ (vec2 (x - z 0) (y - z 1)) + |vTauField P τ (vec2 (x - z 0) (y - z 1)) * phiVert_d0 P τ (vec2 (x - z 0) (y - z 1))|)| ≤ Mx := by
              simpa [Real.norm_eq_abs] using hMx _ hmem
            have hb : |((1 / 2 : ℝ) * hTauField P τ (vec2 (x - z 0) (y - z 1)) + |vTauField P τ (vec2 (x - z 0) (y - z 1)) * phiVert_d0 P τ (vec2 (x - z 0) (y - z 1))|)| ≤ max Mx 0 :=
              hb0.trans (le_max_left _ _)
            rw [abs_of_nonneg (add_nonneg (mul_nonneg (by norm_num) (hvh.2.2.2.2.1 _).1) (abs_nonneg _))] at hb
            linarith
          · rw [Set.indicator_of_notMem hy]
            have hmx : L + 1 ≤ max |(vec2 (x - z 0) (y - z 1)) 0| |(vec2 (x - z 0) (y - z 1)) 1| := by
              simp only [Set.mem_Icc, not_and_or, not_le] at hy
              apply le_trans _ (le_max_right _ _); rw [vec2_one]
              rcases hy with h | h; exact le_trans (by linarith) (neg_le_abs _); exact le_trans (by linarith) (le_abs_self _)
            rw [hvh.2.2.1 _ hmx, hvh.1.2.1 _ hmx] at h1; simp at h1; linarith
        have hi_dom : Integrable (fun y => 7 * |phiHoriz_d1 P τ (vec2 (x - z 0) (y - z 1))| +
            (Set.Icc (-(L + 1) + z 1) (L + 1 + z 1)).indicator (fun _ => 7 * max Mx 0) y) volume :=
          (((htr.1 (x - z 0)).1.comp_sub_right (z 1)).const_mul 7).add
            ((integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).integrable_indicator measurableSet_Icc)
        have hi_u : Integrable (fun y => ‖uPred_d1 P τ (vec2 (x - z 0) (y - z 1))‖) volume :=
          hi_dom.mono' (hu_d1_c.norm.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id.sub continuous_const)).aestronglyMeasurable
            (Eventually.of_forall fun y => by rw [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)]; exact hdom_y y)
        rw [← ofReal_integral_eq_lintegral_ofReal hi_u (Eventually.of_forall fun _ => norm_nonneg _)]
        apply ENNReal.ofReal_le_ofReal
        calc ∫ y, ‖uPred_d1 P τ (vec2 (x - z 0) (y - z 1))‖
            ≤ ∫ y, (7 * |phiHoriz_d1 P τ (vec2 (x - z 0) (y - z 1))| +
                (Set.Icc (-(L + 1) + z 1) (L + 1 + z 1)).indicator (fun _ => 7 * max Mx 0) y) := integral_mono hi_u hi_dom hdom_y
          _ = 7 * (∫ y, |phiHoriz_d1 P τ (vec2 (x - z 0) y)|) + (2 * (L + 1)) * (7 * max Mx 0) := by
              rw [integral_add (((htr.1 (x - z 0)).1.comp_sub_right (z 1)).const_mul 7)
                ((integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).integrable_indicator measurableSet_Icc),
                integral_const_mul, integral_sub_right_eq_self (fun y => |phiHoriz_d1 P τ (vec2 (x - z 0) y)|) (z 1),
                integral_indicator measurableSet_Icc,
                setIntegral_const, Measure.real, Real.volume_Icc, ENNReal.toReal_ofReal (by linarith), smul_eq_mul]; ring
          _ ≤ M_tot := by dsimp only [M_tot]; linarith [(htr.1 (x - z 0)).2]
      have hm_yz : Measurable (fun q : ℝ × (Fin 2 → ℝ) =>
          ENNReal.ofReal (mol2D ρ q.2 * ‖uPred_d1 P τ (vec2 (x - q.2 0) (q.1 - q.2 1))‖)) :=
        ENNReal.measurable_ofReal.comp (((mol2D_continuous ρ).comp continuous_snd).measurable.mul
          (hu_d1_c.norm.measurable.comp (Measurable.of_eval fun i => by fin_cases i; exact measurable_const.sub ((measurable_pi_apply 0).comp measurable_snd); exact measurable_fst.sub ((measurable_pi_apply 1).comp measurable_snd))))
      have htot : ∫⁻ y : ℝ, ENNReal.ofReal ‖psiMode_d1 P τ 1 (vec2 x y)‖ ≤ ENNReal.ofReal M_tot := by
        calc _ ≤ ∫⁻ y : ℝ, ∫⁻ z : Fin 2 → ℝ, ENNReal.ofReal (mol2D ρ z * ‖uPred_d1 P τ (vec2 (x - z 0) (y - z 1))‖) := lintegral_mono hpt
          _ = ∫⁻ z : Fin 2 → ℝ, ∫⁻ y : ℝ, ENNReal.ofReal (mol2D ρ z * ‖uPred_d1 P τ (vec2 (x - z 0) (y - z 1))‖) := lintegral_lintegral_swap hm_yz.aemeasurable
          _ ≤ ∫⁻ z : Fin 2 → ℝ, ENNReal.ofReal (mol2D ρ z * M_tot) := by
              refine lintegral_mono fun z => ?_
              by_cases hz : z 0 ^ 2 + z 1 ^ 2 < ρ ^ 2
              · exact hslice_z z hz
              · push Not at hz; simp [mol2D_zero_of_normSq_ge hρ_pos hz]
          _ = ENNReal.ofReal M_tot := by
              rw [← ofReal_integral_eq_lintegral_ofReal (hmol_i.mul_const M_tot) (Eventually.of_forall fun z => mul_nonneg (mol2D_nonneg hρ_pos z) hM_nn),
                integral_mul_const, integral_mol2D hρ_pos, one_mul]
      exact lt_of_le_of_lt htot ENNReal.ofReal_lt_top
    exact ⟨hK_c.aestronglyMeasurable, by
      rw [HasFiniteIntegral, lintegral_congr fun y => Real.eNorm_eq_ofReal (norm_nonneg _)]
      exact hlin⟩
  exact ⟨hpsi_reg, hmixed_L1, hwt_grad, hwt_approx, hslice_psi1, hbox_grad⟩

end SquarePacking
