module

public import SquarePacking.Lower.PhaseDefect

/-!
# Analytic Helpers for Diagonal Rigidity (`SquarePacking.Lower.RigidityHelpers`)

Provides the self-contained analytic lemmas used to prove diagonal mode rigidity and
phase-defect area bounds for unrestricted 2D unit-square packings:
1. `zero_endpoint_ibp_box_2D`: two-dimensional zero-endpoint integration by parts on `[0, L]^2`;
2. `openRegion_slice_props` and `openRegion_osc_slice_le`: horizontal and vertical slice geometry
   and oscillatory cancellation for rotated unit squares;
3. `pair_psiMode_d1_bound`: pairing of bounded and slice-majorized weights with first partial
   derivatives of the smoothed predicted mode `psiMode`;
4. `ftc2D_sup_majorant`, `setLIntegral_openRegion_convex_combo_le`, and `overlap_cap_squareBox`:
   2D fundamental-theorem local supremum majorants, measurable convex-combination integral bounds,
   and tile overlap caps.
-/

@[expose] public section

set_option maxHeartbeats 800000

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

private theorem hasDerivAt_ofReal_comp' {f : ℝ → ℝ} {f' t : ℝ} (h : HasDerivAt f f' t) :
    HasDerivAt (fun r : ℝ => (f r : ℂ)) (f' : ℂ) t :=
  Complex.ofRealCLM.hasFDerivAt.comp_hasDerivAt t h

private theorem ofReal_integral_le_lintegral_ofReal' {α : Type*} [MeasurableSpace α] {μ : Measure α}
    {f : α → ℝ} (hf : ∀ x, 0 ≤ f x) :
    ENNReal.ofReal (∫ x, f x ∂μ) ≤ ∫⁻ x, ENNReal.ofReal (f x) ∂μ := by
  by_cases hi : Integrable f μ
  · exact (ofReal_integral_eq_lintegral_ofReal hi (Eventually.of_forall hf)).le
  · rw [integral_undef hi, ENNReal.ofReal_zero]; exact bot_le

/-! ## Section 1: Zero-Endpoint Integration by Parts on `[0, L]^2` -/

/-- Exact identity `box0L L = Set.pi Set.univ (fun _ : Fin 2 => Set.Icc 0 L)`. -/
theorem box0L_eq_univ_pi (L : ℝ) :
    box0L L = Set.pi Set.univ fun _ : Fin 2 => Set.Icc (0 : ℝ) L := by
  ext x; simp only [box0L, Set.mem_ofPred_eq, Set.mem_univ_pi, Set.mem_Icc]
  exact ⟨fun ⟨h0l, h0u, h1l, h1u⟩ i => by fin_cases i; exact ⟨h0l, h0u⟩; exact ⟨h1l, h1u⟩,
    fun h => ⟨(h 0).1, (h 0).2, (h 1).1, (h 1).2⟩⟩

/-- The closed box `box0L L` is compact. -/
theorem box0L_isCompact (L : ℝ) : IsCompact (box0L L) :=
  box0L_eq_univ_pi L ▸ isCompact_univ_pi fun _ : Fin 2 => isCompact_Icc

/-- Preimage of `[0, L] × [0, L]` under `fin2EquivProd` is `box0L L`. -/
theorem preimage_Icc_prod_eq_box0L (L : ℝ) :
    fin2EquivProd ⁻¹' (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) = box0L L := by
  ext p; simp only [Set.mem_preimage, Set.mem_prod, Set.mem_Icc, box0L, Set.mem_ofPred_eq, fin2EquivProd]
  tauto

/-- Complex finset-sum integrability helper. -/
theorem integral_finset_sum_complex {α ι : Type*} [MeasurableSpace α] {μ : Measure α}
    (s : Finset ι) {f : ι → α → ℂ} (hf : ∀ i ∈ s, Integrable (f i) μ) :
    ∫ a, ∑ i ∈ s, f i a ∂μ = ∑ i ∈ s, ∫ a, f i a ∂μ := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | insert a s ha ih =>
    have hfa : Integrable (f a) μ := hf a (Finset.mem_insert_self a s)
    have hfs : Integrable (fun x => ∑ i ∈ s, f i x) μ := by
      have hf' : ∀ i ∈ s, Integrable (f i) μ := fun i hi => hf i (Finset.mem_insert_of_mem hi)
      clear ha ih hf
      induction s using Finset.induction_on with
      | empty => simp
      | insert b s' hb ihs =>
        simp_rw [Finset.sum_insert hb]
        exact (hf' b (Finset.mem_insert_self b s')).add
          (ihs fun i hi => hf' i (Finset.mem_insert_of_mem hi))
    simp_rw [Finset.sum_insert ha]
    rw [integral_add hfa hfs, ih fun i hi => hf i (Finset.mem_insert_of_mem hi)]

/-- Zero-endpoint primitive `P_L(t)` for `e^{2πi t} - μ_L` on `[0, L]`. -/
private def zeroEndMean (L : ℝ) : ℂ :=
  (Complex.exp (2 * Real.pi * (L : ℂ) * Complex.I) - 1) / (2 * Real.pi * Complex.I * (L : ℂ))

private def zeroEndPrim (L t : ℝ) : ℂ :=
  (Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I) - 1) / (2 * Real.pi * Complex.I) -
    zeroEndMean L * (t : ℂ)

private theorem zeroEndPrim_props {k : ℕ} {δ : ℝ} (hk : 2 ≤ k) (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    let L : ℝ := (k : ℝ) - δ
    0 < L ∧
    ‖zeroEndMean L‖ ≤ δ / L ∧
    zeroEndPrim L 0 = 0 ∧ zeroEndPrim L L = 0 ∧
    Continuous (zeroEndPrim L) ∧
    (∀ t : ℝ, HasDerivAt (zeroEndPrim L)
      (Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I) - zeroEndMean L) t) ∧
    (∀ t ∈ Set.Icc (0 : ℝ) L, ‖zeroEndPrim L t‖ ≤ 1) := by
  intro L
  have hkR : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hL : 0 < L := by dsimp only [L]; linarith only [hkR, hδ1]
  have h2pi_ne : (2 * (Real.pi : ℂ) * Complex.I) ≠ 0 := by
    refine mul_ne_zero (mul_ne_zero (by norm_num) ?_) Complex.I_ne_zero
    exact Complex.ofReal_ne_zero.mpr Real.pi_pos.ne'
  have hL_ne : (L : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hL.ne'
  have hnorm_2pi : ‖(2 * (Real.pi : ℂ) * Complex.I)‖ = 2 * Real.pi := by
    rw [norm_mul, norm_mul, Complex.norm_ofNat, Complex.norm_real, Real.norm_eq_abs,
      abs_of_pos Real.pi_pos, Complex.norm_I, mul_one]
  have hmean_bd : ‖zeroEndMean L‖ ≤ δ / L := by
    unfold zeroEndMean
    have hexp_eq : Complex.exp (2 * Real.pi * (L : ℂ) * Complex.I) =
        Complex.exp (((-(2 * Real.pi * δ) : ℝ) : ℂ) * Complex.I) := by
      have harg : 2 * Real.pi * (L : ℂ) * Complex.I =
          ((-(2 * Real.pi * δ) : ℝ) : ℂ) * Complex.I + (k : ℤ) * (2 * Real.pi * Complex.I) := by
        dsimp only [L]; push_cast; ring
      rw [harg, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one]
    rw [hexp_eq, norm_div, norm_mul, hnorm_2pi, Complex.norm_real, Real.norm_eq_abs, abs_of_pos hL]
    have hnum : ‖Complex.exp (((-(2 * Real.pi * δ) : ℝ) : ℂ) * Complex.I) - 1‖ ≤ 2 * Real.pi * δ := by
      refine (norm_cexp_I_sub_one_le _).trans_eq ?_
      rw [abs_neg, abs_of_pos (by positivity)]
    calc _ ≤ (2 * Real.pi * δ) / (2 * Real.pi * L) :=
          div_le_div_of_nonneg_right hnum (by positivity)
      _ = δ / L := by field_simp [Real.pi_pos.ne', hL.ne']
  have hP0 : zeroEndPrim L 0 = 0 := by unfold zeroEndPrim; simp
  have hPL : zeroEndPrim L L = 0 := by
    unfold zeroEndPrim zeroEndMean; field_simp [h2pi_ne, hL_ne]; ring
  have hP_deriv : ∀ t : ℝ, HasDerivAt (zeroEndPrim L)
      (Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I) - zeroEndMean L) t := fun t => by
    unfold zeroEndPrim
    have h1 : HasDerivAt (fun r : ℝ => Complex.exp (2 * Real.pi * (r : ℂ) * Complex.I) - 1)
        (2 * Real.pi * Complex.I * Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I)) t := by
      have hi : HasDerivAt (fun r : ℝ => 2 * (Real.pi : ℂ) * (r : ℂ) * Complex.I)
          (2 * (Real.pi : ℂ) * Complex.I) t := by
        simpa using (((hasDerivAt_ofReal_comp' (hasDerivAt_id t)).const_mul (2 * (Real.pi : ℂ))).mul_const Complex.I)
      have he := hi.cexp.sub_const 1
      exact he.congr_deriv (by ring)
    have h2 : HasDerivAt (fun r : ℝ => (Complex.exp (2 * Real.pi * (r : ℂ) * Complex.I) - 1) / (2 * Real.pi * Complex.I))
        (Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I)) t :=
      (h1.div_const _).congr_deriv (by field_simp [h2pi_ne])
    have h3 : HasDerivAt (fun r : ℝ => zeroEndMean L * (r : ℂ)) (zeroEndMean L) t := by
      simpa using (hasDerivAt_ofReal_comp' (hasDerivAt_id t)).const_mul (zeroEndMean L)
    exact h2.sub h3
  have hP_cont : Continuous (zeroEndPrim L) :=
    continuous_iff_continuousAt.mpr fun t => (hP_deriv t).continuousAt
  have hP_bd : ∀ t ∈ Set.Icc (0 : ℝ) L, ‖zeroEndPrim L t‖ ≤ 1 := fun t ht => by
    unfold zeroEndPrim
    have h1 : ‖(Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I) - 1) / (2 * Real.pi * Complex.I)‖ ≤ 1 / Real.pi := by
      rw [norm_div, hnorm_2pi]
      have hn : ‖Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I) - 1‖ ≤ 2 := by
        have hrew : (2 * Real.pi * (t : ℂ) * Complex.I : ℂ) = ((2 * Real.pi * t : ℝ) : ℂ) * Complex.I := by push_cast; ring
        calc _ ≤ ‖Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I)‖ + ‖(1 : ℂ)‖ := norm_sub_le _ _
          _ = 2 := by rw [hrew, Complex.norm_exp_ofReal_mul_I, norm_one]; norm_num
      calc _ ≤ 2 / (2 * Real.pi) := div_le_div_of_nonneg_right hn (by positivity)
        _ = 1 / Real.pi := by field_simp [Real.pi_pos.ne']
    have h2 : ‖zeroEndMean L * (t : ℂ)‖ ≤ δ := by
      rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg ht.1]
      calc ‖zeroEndMean L‖ * t ≤ (δ / L) * L := mul_le_mul hmean_bd ht.2 ht.1 (by positivity)
        _ = δ := div_mul_cancel₀ δ hL.ne'
    have hpi : 1 / Real.pi ≤ 1 / 3 := by
      rw [div_le_div_iff₀ Real.pi_pos (by norm_num)]; linarith only [Real.pi_gt_three]
    calc ‖_ - _‖ ≤ ‖_‖ + ‖_‖ := norm_sub_le _ _
      _ ≤ 1 / Real.pi + δ := add_le_add h1 h2
      _ ≤ 1 := by linarith only [hpi, hδ1]
  exact ⟨hL, hmean_bd, hP0, hPL, hP_cont, hP_deriv, hP_bd⟩

/-- 1D complex zero-endpoint integration by parts on `[0, L]`. -/
private theorem ibp_1d_zeroEnd {k : ℕ} {δ : ℝ} (hk : 2 ≤ k) (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    {f f' : ℝ → ℂ} (hf_c : Continuous f) (hf'_c : Continuous f')
    (hderiv : ∀ t : ℝ, HasDerivAt f (f' t) t) :
    let L : ℝ := (k : ℝ) - δ
    ∫ t in (0 : ℝ)..L, f t * (Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I) - zeroEndMean L) =
      -(∫ t in (0 : ℝ)..L, f' t * zeroEndPrim L t) := by
  intro L
  have hp := zeroEndPrim_props hk hδ0 hδ1
  have hprod : ∀ t ∈ Set.uIcc (0 : ℝ) L, HasDerivAt (fun s => f s * zeroEndPrim L s)
      (f' t * zeroEndPrim L t + f t * (Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I) - zeroEndMean L)) t :=
    fun t _ => (hderiv t).mul (hp.2.2.2.2.2.1 t)
  have hci1 : IntervalIntegrable (fun t => f' t * zeroEndPrim L t) volume 0 L :=
    (hf'_c.mul hp.2.2.2.2.1).intervalIntegrable 0 L
  have hci2 : IntervalIntegrable (fun t => f t * (Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I) - zeroEndMean L)) volume 0 L :=
    (hf_c.mul ((Complex.continuous_exp.comp ((continuous_const.mul Complex.continuous_ofReal).mul continuous_const)).sub continuous_const)).intervalIntegrable 0 L
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hprod (hci1.add hci2)
  rw [hp.2.2.1, hp.2.2.2.1, mul_zero, mul_zero, sub_self, intervalIntegral.integral_add hci1 hci2] at hftc
  exact eq_neg_of_add_eq_zero_right hftc

/-- Two-dimensional zero-endpoint integration by parts on `box0L (k - δ)` for `C²` fields
`G : ℝ² → ℝ` (`|G| ≤ 1`) and `ψ : ℝ² → ℂ` (`‖ψ‖ ≤ 1`). -/
theorem zero_endpoint_ibp_box_2D {k : ℕ} {δ : ℝ} (hk : 2 ≤ k) (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    {G d0 d1 d01 : (Fin 2 → ℝ) → ℝ}
    {ψ ψ0 ψ1 ψ01 : (Fin 2 → ℝ) → ℂ}
    (hGc : Continuous G) (hd0c : Continuous d0) (hd1c : Continuous d1) (hd01c : Continuous d01)
    (hψc : Continuous ψ) (hψ0c : Continuous ψ0) (hψ1c : Continuous ψ1) (hψ01c : Continuous ψ01)
    (hGbd : ∀ x, |G x| ≤ 1) (hψbd : ∀ x, ‖ψ x‖ ≤ 1)
    (hGd0 : ∀ x, HasDerivAt (fun s : ℝ => G (x + s • stdBasis2 0)) (d0 x) 0)
    (hGd1 : ∀ x, HasDerivAt (fun s : ℝ => G (x + s • stdBasis2 1)) (d1 x) 0)
    (hGd01 : ∀ x, HasDerivAt (fun s : ℝ => d0 (x + s • stdBasis2 1)) (d01 x) 0)
    (hψd0 : ∀ x, HasDerivAt (fun s : ℝ => ψ (x + s • stdBasis2 0)) (ψ0 x) 0)
    (hψd1 : ∀ x, HasDerivAt (fun s : ℝ => ψ (x + s • stdBasis2 1)) (ψ1 x) 0)
    (hψd01 : ∀ x, HasDerivAt (fun s : ℝ => ψ0 (x + s • stdBasis2 1)) (ψ01 x) 0) :
    let L : ℝ := (k : ℝ) - δ
    ‖∫ x in box0L L, (G x : ℂ) * ψ x * Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)‖ ≤
      (∫ x in box0L L, (|d01 x| + |d0 x| * ‖ψ1 x‖ + |d1 x| * ‖ψ0 x‖ + ‖ψ01 x‖)) +
      (δ / L) * (∫ x in box0L L, (|d0 x| + ‖ψ0 x‖ + |d1 x| + ‖ψ1 x‖)) + δ ^ 2 := by
  intro L
  have hp := zeroEndPrim_props hk hδ0 hδ1
  have hL : 0 < L := hp.1
  have hbox_c := box0L_isCompact L
  have hbox_m := box0L_measurableSet L
  have hpre := preimage_Icc_prod_eq_box0L L
  let F : (Fin 2 → ℝ) → ℂ := fun x => (G x : ℂ) * ψ x
  let F0 : (Fin 2 → ℝ) → ℂ := fun x => (d0 x : ℂ) * ψ x + (G x : ℂ) * ψ0 x
  let F1 : (Fin 2 → ℝ) → ℂ := fun x => (d1 x : ℂ) * ψ x + (G x : ℂ) * ψ1 x
  let F01 : (Fin 2 → ℝ) → ℂ := fun x =>
    (d01 x : ℂ) * ψ x + (d0 x : ℂ) * ψ1 x + (d1 x : ℂ) * ψ0 x + (G x : ℂ) * ψ01 x
  have hFc : Continuous F := (Complex.continuous_ofReal.comp hGc).mul hψc
  have hF0c : Continuous F0 := ((Complex.continuous_ofReal.comp hd0c).mul hψc).add ((Complex.continuous_ofReal.comp hGc).mul hψ0c)
  have hF1c : Continuous F1 := ((Complex.continuous_ofReal.comp hd1c).mul hψc).add ((Complex.continuous_ofReal.comp hGc).mul hψ1c)
  have hF01c : Continuous F01 :=
    ((((Complex.continuous_ofReal.comp hd01c).mul hψc).add ((Complex.continuous_ofReal.comp hd0c).mul hψ1c)).add
      ((Complex.continuous_ofReal.comp hd1c).mul hψ0c)).add ((Complex.continuous_ofReal.comp hGc).mul hψ01c)
  have hshift_r : ∀ (f df : (Fin 2 → ℝ) → ℝ) (a : Fin 2),
      (∀ x, HasDerivAt (fun s : ℝ => f (x + s • stdBasis2 a)) (df x) 0) →
      ∀ (x : Fin 2 → ℝ) (t : ℝ), HasDerivAt (fun s : ℝ => f (if a = 0 then vec2 s (x 1) else vec2 (x 0) s))
        (df (if a = 0 then vec2 t (x 1) else vec2 (x 0) t)) t := fun f df a hd x t => by
    let p : Fin 2 → ℝ := if a = 0 then vec2 t (x 1) else vec2 (x 0) t
    have h0 : HasDerivAt (fun s : ℝ => f (p + s • stdBasis2 a)) (df p) (t - t) := by
      simpa only [sub_self] using hd p
    have hg : HasDerivAt (fun s : ℝ => s - t) 1 t := by simpa using (hasDerivAt_id' t).sub_const t
    have hc := HasDerivAt.comp (h := fun s : ℝ => s - t) t h0 hg
    change HasDerivAt (fun s : ℝ => f (p + (s - t) • stdBasis2 a)) _ t at hc
    have hfn : (fun s : ℝ => f (p + (s - t) • stdBasis2 a)) =
        fun s => f (if a = 0 then vec2 s (x 1) else vec2 (x 0) s) := funext fun s => by
      congr 1; fin_cases a <;> ext i <;> fin_cases i <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, p, vec2, stdBasis2]
    rw [hfn] at hc; exact hc.congr_deriv (mul_one _)
  have hshift_c : ∀ (f df : (Fin 2 → ℝ) → ℂ) (a : Fin 2),
      (∀ x, HasDerivAt (fun s : ℝ => f (x + s • stdBasis2 a)) (df x) 0) →
      ∀ (x : Fin 2 → ℝ) (t : ℝ), HasDerivAt (fun s : ℝ => f (if a = 0 then vec2 s (x 1) else vec2 (x 0) s))
        (df (if a = 0 then vec2 t (x 1) else vec2 (x 0) t)) t := fun f df a hd x t => by
    let p : Fin 2 → ℝ := if a = 0 then vec2 t (x 1) else vec2 (x 0) t
    have h0 : HasDerivAt (fun s : ℝ => f (p + s • stdBasis2 a)) (df p) (t - t) := by
      simpa only [sub_self] using hd p
    have hg : HasDerivAt (fun s : ℝ => s - t) 1 t := by simpa using (hasDerivAt_id' t).sub_const t
    have hc := HasDerivAt.scomp (h := fun s : ℝ => s - t) t h0 hg
    change HasDerivAt (fun s : ℝ => f (p + (s - t) • stdBasis2 a)) _ t at hc
    have hfn : (fun s : ℝ => f (p + (s - t) • stdBasis2 a)) =
        fun s => f (if a = 0 then vec2 s (x 1) else vec2 (x 0) s) := funext fun s => by
      congr 1; fin_cases a <;> ext i <;> fin_cases i <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, p, vec2, stdBasis2]
    rw [hfn] at hc; exact hc.congr_deriv (one_smul _ _)
  have hFd0_line : ∀ y t, HasDerivAt (fun s => F (vec2 s y)) (F0 (vec2 t y)) t := fun y t => by
    have h1 := hasDerivAt_ofReal_comp' (by simpa using hshift_r G d0 0 hGd0 (vec2 0 y) t)
    have h2 : HasDerivAt (fun s => ψ (vec2 s y)) (ψ0 (vec2 t y)) t := by
      simpa using hshift_c ψ ψ0 0 hψd0 (vec2 0 y) t
    exact h1.mul h2
  have hFd1_line : ∀ x t, HasDerivAt (fun s => F (vec2 x s)) (F1 (vec2 x t)) t := fun x t => by
    have h1 := hasDerivAt_ofReal_comp' (by simpa using hshift_r G d1 1 hGd1 (vec2 x 0) t)
    have h2 : HasDerivAt (fun s => ψ (vec2 x s)) (ψ1 (vec2 x t)) t := by
      simpa using hshift_c ψ ψ1 1 hψd1 (vec2 x 0) t
    exact h1.mul h2
  have hF0d1_line : ∀ x t, HasDerivAt (fun s => F0 (vec2 x s)) (F01 (vec2 x t)) t := fun x t => by
    have h1 := hasDerivAt_ofReal_comp' (by simpa using hshift_r d0 d01 1 hGd01 (vec2 x 0) t)
    have h2 : HasDerivAt (fun s => ψ (vec2 x s)) (ψ1 (vec2 x t)) t := by
      simpa using hshift_c ψ ψ1 1 hψd1 (vec2 x 0) t
    have h3 := hasDerivAt_ofReal_comp' (by simpa using hshift_r G d1 1 hGd1 (vec2 x 0) t)
    have h4 : HasDerivAt (fun s => ψ0 (vec2 x s)) (ψ01 (vec2 x t)) t := by
      simpa using hshift_c ψ0 ψ01 1 hψd01 (vec2 x 0) t
    exact ((h1.mul h2).add (h3.mul h4)).congr_deriv (by dsimp only [F01]; ring)
  let e1 : ℝ → ℂ := fun t => Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I) - zeroEndMean L
  let μL : ℂ := zeroEndMean L
  let PL : ℝ → ℂ := zeroEndPrim L
  have he1c : Continuous e1 :=
    (Complex.continuous_exp.comp ((continuous_const.mul Complex.continuous_ofReal).mul continuous_const)).sub continuous_const
  have hbox_to_iter : ∀ (H : (Fin 2 → ℝ) → ℂ), Continuous H →
      (∫ x in box0L L, H x = ∫ x in (0 : ℝ)..L, ∫ y in (0 : ℝ)..L, H (vec2 x y)) ∧
      (∫ x in box0L L, H x = ∫ y in (0 : ℝ)..L, ∫ x in (0 : ℝ)..L, H (vec2 x y)) := fun H hHc => by
    have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
      continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
    have h1 : ∫ x in box0L L, H x = ∫ q in Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L, H (vec2 q.1 q.2) := by
      rw [← hpre, ← fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
        (fun q : ℝ × ℝ => H (vec2 q.1 q.2)) (Set.Icc 0 L ×ˢ Set.Icc 0 L)]
      refine setIntegral_congr_fun (hpre ▸ hbox_m) fun p _ => by rw [vec2_fin2EquivProd]
    have hi : Integrable (fun q : ℝ × ℝ => H (vec2 q.1 q.2))
        ((volume.restrict (Set.Icc (0 : ℝ) L)).prod (volume.restrict (Set.Icc (0 : ℝ) L))) := by
      rw [Measure.prod_restrict]; exact (hHc.comp hvec_c).continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
    have hIcc_eq : ∀ g : ℝ → ℂ, ∫ t in Set.Icc (0 : ℝ) L, g t = ∫ t in (0 : ℝ)..L, g t := fun g => by
      rw [intervalIntegral.integral_of_le hL.le, integral_Icc_eq_integral_Ioc]
    constructor
    · rw [h1, Measure.volume_eq_prod, ← Measure.prod_restrict, integral_prod _ hi, hIcc_eq]
      refine intervalIntegral.integral_congr fun x _ => hIcc_eq _
    · rw [h1, Measure.volume_eq_prod, ← Measure.prod_restrict, integral_prod_symm _ hi, hIcc_eq]
      refine intervalIntegral.integral_congr fun y _ => hIcc_eq _
  have hsplit_pt : ∀ x : Fin 2 → ℝ,
      (G x : ℂ) * ψ x * Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I) =
      (F x * e1 (x 0) * e1 (x 1)) +
      (μL * (F x * e1 (x 0))) +
      (μL * (F x * e1 (x 1))) +
      (μL ^ 2 * F x) := fun x => by
    have hexp : Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I) =
        (e1 (x 0) + μL) * (e1 (x 1) + μL) := by
      dsimp only [e1, μL]; rw [sub_add_cancel, sub_add_cancel, ← Complex.exp_add]
      congr 1; push_cast; ring
    dsimp only [F]; rw [hexp]; ring
  have hA_c : Continuous (fun x : Fin 2 → ℝ => F x * e1 (x 0) * e1 (x 1)) :=
    (hFc.mul (he1c.comp (continuous_apply 0))).mul (he1c.comp (continuous_apply 1))
  have hB_c : Continuous (fun x : Fin 2 → ℝ => μL * (F x * e1 (x 0))) :=
    continuous_const.mul (hFc.mul (he1c.comp (continuous_apply 0)))
  have hC_c : Continuous (fun x : Fin 2 → ℝ => μL * (F x * e1 (x 1))) :=
    continuous_const.mul (hFc.mul (he1c.comp (continuous_apply 1)))
  have hD_c : Continuous (fun x : Fin 2 → ℝ => μL ^ 2 * F x) := continuous_const.mul hFc
  have htot_eq : ∫ x in box0L L, (G x : ℂ) * ψ x * Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I) =
      (∫ x in box0L L, F x * e1 (x 0) * e1 (x 1)) +
      (∫ x in box0L L, μL * (F x * e1 (x 0))) +
      (∫ x in box0L L, μL * (F x * e1 (x 1))) +
      (∫ x in box0L L, μL ^ 2 * F x) := by
    rw [setIntegral_congr_fun hbox_m fun x _ => hsplit_pt x]
    have iA : IntegrableOn (fun x => F x * e1 (x 0) * e1 (x 1)) (box0L L) volume := hA_c.continuousOn.integrableOn_compact hbox_c
    have iB : IntegrableOn (fun x => μL * (F x * e1 (x 0))) (box0L L) volume := hB_c.continuousOn.integrableOn_compact hbox_c
    have iC : IntegrableOn (fun x => μL * (F x * e1 (x 1))) (box0L L) volume := hC_c.continuousOn.integrableOn_compact hbox_c
    have iD : IntegrableOn (fun x => μL ^ 2 * F x) (box0L L) volume := hD_c.continuousOn.integrableOn_compact hbox_c
    have iAB : IntegrableOn (fun x => F x * e1 (x 0) * e1 (x 1) + μL * (F x * e1 (x 0))) (box0L L) volume := iA.add iB
    have iABC : IntegrableOn (fun x => F x * e1 (x 0) * e1 (x 1) + μL * (F x * e1 (x 0)) + μL * (F x * e1 (x 1))) (box0L L) volume := iAB.add iC
    rw [integral_add iABC iD, integral_add iAB iC, integral_add iA iB]
  -- Term A: double zero-endpoint IBP
  have hTermA : ‖∫ x in box0L L, F x * e1 (x 0) * e1 (x 1)‖ ≤
      ∫ x in box0L L, (|d01 x| + |d0 x| * ‖ψ1 x‖ + |d1 x| * ‖ψ0 x‖ + ‖ψ01 x‖) := by
    have heqA : ∫ x in box0L L, F x * e1 (x 0) * e1 (x 1) =
        ∫ x in box0L L, F01 x * PL (x 0) * PL (x 1) := by
      have h1 : ∫ x in box0L L, F x * e1 (x 0) * e1 (x 1) =
          -(∫ x in box0L L, F0 x * PL (x 0) * e1 (x 1)) := by
        rw [(hbox_to_iter (fun x => F x * e1 (x 0) * e1 (x 1)) hA_c).2,
          (hbox_to_iter (fun x => F0 x * PL (x 0) * e1 (x 1))
            ((hF0c.mul (hp.2.2.2.2.1.comp (continuous_apply 0))).mul (he1c.comp (continuous_apply 1)))).2,
          ← intervalIntegral.integral_neg]
        refine intervalIntegral.integral_congr fun y _ => ?_
        have hstep : ∫ x in (0 : ℝ)..L, F (vec2 x y) * e1 x * e1 y =
            (∫ x in (0 : ℝ)..L, F (vec2 x y) * e1 x) * e1 y := intervalIntegral.integral_mul_const _ _
        have hstep2 : ∫ x in (0 : ℝ)..L, F0 (vec2 x y) * PL x * e1 y =
            (∫ x in (0 : ℝ)..L, F0 (vec2 x y) * PL x) * e1 y := intervalIntegral.integral_mul_const _ _
        simp only [vec2_zero, vec2_one]
        rw [hstep, hstep2, ibp_1d_zeroEnd hk hδ0 hδ1
          (f := fun s => F (vec2 s y)) (f' := fun s => F0 (vec2 s y))
          (hFc.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
          (hF0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
          (hFd0_line y), neg_mul]
      have h2 : ∫ x in box0L L, F0 x * PL (x 0) * e1 (x 1) =
          -(∫ x in box0L L, F01 x * PL (x 0) * PL (x 1)) := by
        rw [(hbox_to_iter (fun x => F0 x * PL (x 0) * e1 (x 1))
            ((hF0c.mul (hp.2.2.2.2.1.comp (continuous_apply 0))).mul (he1c.comp (continuous_apply 1)))).1,
          (hbox_to_iter (fun x => F01 x * PL (x 0) * PL (x 1))
            ((hF01c.mul (hp.2.2.2.2.1.comp (continuous_apply 0))).mul (hp.2.2.2.2.1.comp (continuous_apply 1)))).1,
          ← intervalIntegral.integral_neg]
        refine intervalIntegral.integral_congr fun x _ => ?_
        simp only [vec2_zero, vec2_one]
        have hrew1 : (fun y : ℝ => F0 (vec2 x y) * PL x * e1 y) = fun y => PL x * (F0 (vec2 x y) * e1 y) := funext fun y => by ring
        have hrew2 : (fun y : ℝ => F01 (vec2 x y) * PL x * PL y) = fun y => PL x * (F01 (vec2 x y) * PL y) := funext fun y => by ring
        rw [hrew1, hrew2, intervalIntegral.integral_const_mul, intervalIntegral.integral_const_mul,
          ibp_1d_zeroEnd hk hδ0 hδ1
            (f := fun s => F0 (vec2 x s)) (f' := fun s => F01 (vec2 x s))
            (hF0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
            (hF01c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
            (hF0d1_line x), mul_neg]
      rw [h1, h2, neg_neg]
    rw [heqA]
    refine (norm_integral_le_integral_norm _).trans (setIntegral_mono_on
      (((hF01c.mul (hp.2.2.2.2.1.comp (continuous_apply 0))).mul (hp.2.2.2.2.1.comp (continuous_apply 1))).norm.continuousOn.integrableOn_compact hbox_c)
      (((hd01c.abs.add (hd0c.abs.mul hψ1c.norm)).add (hd1c.abs.mul hψ0c.norm)).add hψ01c.norm |>.continuousOn.integrableOn_compact hbox_c)
      hbox_m fun x hx => ?_)
    rw [norm_mul, norm_mul]
    have hP0 : ‖PL (x 0)‖ ≤ 1 := hp.2.2.2.2.2.2 (x 0) ⟨hx.1, hx.2.1⟩
    have hP1 : ‖PL (x 1)‖ ≤ 1 := hp.2.2.2.2.2.2 (x 1) ⟨hx.2.2.1, hx.2.2.2⟩
    have hF01_bd : ‖F01 x‖ ≤ |d01 x| + |d0 x| * ‖ψ1 x‖ + |d1 x| * ‖ψ0 x‖ + ‖ψ01 x‖ := by
      dsimp only [F01]
      have h1 := norm_add_le ((d01 x : ℂ) * ψ x + (d0 x : ℂ) * ψ1 x + (d1 x : ℂ) * ψ0 x) ((G x : ℂ) * ψ01 x)
      have h2 := norm_add_le ((d01 x : ℂ) * ψ x + (d0 x : ℂ) * ψ1 x) ((d1 x : ℂ) * ψ0 x)
      have h3 := norm_add_le ((d01 x : ℂ) * ψ x) ((d0 x : ℂ) * ψ1 x)
      have ht1 : ‖(d01 x : ℂ) * ψ x‖ ≤ |d01 x| := by
        rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]; exact (mul_le_mul_of_nonneg_left (hψbd x) (abs_nonneg _)).trans_eq (mul_one _)
      have ht2 : ‖(d0 x : ℂ) * ψ1 x‖ = |d0 x| * ‖ψ1 x‖ := by rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
      have ht3 : ‖(d1 x : ℂ) * ψ0 x‖ = |d1 x| * ‖ψ0 x‖ := by rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
      have ht4 : ‖(G x : ℂ) * ψ01 x‖ ≤ ‖ψ01 x‖ := by
        rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]; exact (mul_le_mul_of_nonneg_right (hGbd x) (norm_nonneg _)).trans_eq (one_mul _)
      linarith only [h1, h2, h3, ht1, ht2, ht3, ht4]
    have hprod1 : ‖F01 x‖ * ‖PL (x 0)‖ * ‖PL (x 1)‖ ≤ ‖F01 x‖ :=
      (mul_le_mul_of_nonneg_left hP1 (mul_nonneg (norm_nonneg _) (norm_nonneg _))).trans
        (by rw [mul_one]; exact (mul_le_mul_of_nonneg_left hP0 (norm_nonneg _)).trans_eq (mul_one _))
    exact hprod1.trans hF01_bd
  -- Term B: 1D zero-endpoint IBP in `x 0`
  have hTermB : ‖∫ x in box0L L, μL * (F x * e1 (x 0))‖ ≤ (δ / L) * ∫ x in box0L L, (|d0 x| + ‖ψ0 x‖) := by
    have heqB : ∫ x in box0L L, μL * (F x * e1 (x 0)) = -(μL * ∫ x in box0L L, F0 x * PL (x 0)) := by
      rw [integral_const_mul, (hbox_to_iter (fun x => F x * e1 (x 0)) (hFc.mul (he1c.comp (continuous_apply 0)))).2,
        (hbox_to_iter (fun x => F0 x * PL (x 0)) (hF0c.mul (hp.2.2.2.2.1.comp (continuous_apply 0)))).2, ← mul_neg, ← intervalIntegral.integral_neg]
      congr 1; refine intervalIntegral.integral_congr fun y _ => ?_
      simp only [vec2_zero]
      exact ibp_1d_zeroEnd hk hδ0 hδ1
        (hFc.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
        (hF0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
        (hFd0_line y)
    rw [heqB, norm_neg, norm_mul]
    have hintB : ‖∫ x in box0L L, F0 x * PL (x 0)‖ ≤ ∫ x in box0L L, (|d0 x| + ‖ψ0 x‖) := by
      refine (norm_integral_le_integral_norm _).trans (setIntegral_mono_on
        ((hF0c.mul (hp.2.2.2.2.1.comp (continuous_apply 0))).norm.continuousOn.integrableOn_compact hbox_c)
        ((hd0c.abs.add hψ0c.norm).continuousOn.integrableOn_compact hbox_c) hbox_m fun x hx => ?_)
      rw [norm_mul]
      have hP0 : ‖PL (x 0)‖ ≤ 1 := hp.2.2.2.2.2.2 (x 0) ⟨hx.1, hx.2.1⟩
      have hF0_bd : ‖F0 x‖ ≤ |d0 x| + ‖ψ0 x‖ := by
        dsimp only [F0]
        calc ‖(d0 x : ℂ) * ψ x + (G x : ℂ) * ψ0 x‖
            ≤ ‖(d0 x : ℂ) * ψ x‖ + ‖(G x : ℂ) * ψ0 x‖ := norm_add_le _ _
          _ ≤ |d0 x| + ‖ψ0 x‖ := add_le_add
              (by rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]; exact (mul_le_mul_of_nonneg_left (hψbd x) (abs_nonneg _)).trans_eq (mul_one _))
              (by rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]; exact (mul_le_mul_of_nonneg_right (hGbd x) (norm_nonneg _)).trans_eq (one_mul _))
      exact ((mul_le_mul_of_nonneg_left hP0 (norm_nonneg _)).trans_eq (mul_one _)).trans hF0_bd
    exact mul_le_mul hp.2.1 hintB (norm_nonneg _) (by positivity)
  -- Term C: 1D zero-endpoint IBP in `x 1`
  have hTermC : ‖∫ x in box0L L, μL * (F x * e1 (x 1))‖ ≤ (δ / L) * ∫ x in box0L L, (|d1 x| + ‖ψ1 x‖) := by
    have heqC : ∫ x in box0L L, μL * (F x * e1 (x 1)) = -(μL * ∫ x in box0L L, F1 x * PL (x 1)) := by
      rw [integral_const_mul, (hbox_to_iter (fun x => F x * e1 (x 1)) (hFc.mul (he1c.comp (continuous_apply 1)))).1,
        (hbox_to_iter (fun x => F1 x * PL (x 1)) (hF1c.mul (hp.2.2.2.2.1.comp (continuous_apply 1)))).1, ← mul_neg, ← intervalIntegral.integral_neg]
      congr 1; refine intervalIntegral.integral_congr fun x _ => ?_
      simp only [vec2_one]
      exact ibp_1d_zeroEnd hk hδ0 hδ1
        (hFc.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
        (hF1c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
        (hFd1_line x)
    rw [heqC, norm_neg, norm_mul]
    have hintC : ‖∫ x in box0L L, F1 x * PL (x 1)‖ ≤ ∫ x in box0L L, (|d1 x| + ‖ψ1 x‖) := by
      refine (norm_integral_le_integral_norm _).trans (setIntegral_mono_on
        ((hF1c.mul (hp.2.2.2.2.1.comp (continuous_apply 1))).norm.continuousOn.integrableOn_compact hbox_c)
        ((hd1c.abs.add hψ1c.norm).continuousOn.integrableOn_compact hbox_c) hbox_m fun x hx => ?_)
      rw [norm_mul]
      have hP1 : ‖PL (x 1)‖ ≤ 1 := hp.2.2.2.2.2.2 (x 1) ⟨hx.2.2.1, hx.2.2.2⟩
      have hF1_bd : ‖F1 x‖ ≤ |d1 x| + ‖ψ1 x‖ := by
        dsimp only [F1]
        calc ‖(d1 x : ℂ) * ψ x + (G x : ℂ) * ψ1 x‖
            ≤ ‖(d1 x : ℂ) * ψ x‖ + ‖(G x : ℂ) * ψ1 x‖ := norm_add_le _ _
          _ ≤ |d1 x| + ‖ψ1 x‖ := add_le_add
              (by rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]; exact (mul_le_mul_of_nonneg_left (hψbd x) (abs_nonneg _)).trans_eq (mul_one _))
              (by rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]; exact (mul_le_mul_of_nonneg_right (hGbd x) (norm_nonneg _)).trans_eq (one_mul _))
      exact ((mul_le_mul_of_nonneg_left hP1 (norm_nonneg _)).trans_eq (mul_one _)).trans hF1_bd
    exact mul_le_mul hp.2.1 hintC (norm_nonneg _) (by positivity)
  -- Term D: mean-squared term `≤ δ^2`
  have hTermD : ‖∫ x in box0L L, μL ^ 2 * F x‖ ≤ δ ^ 2 := by
    rw [integral_const_mul, norm_mul, norm_pow]
    have hμ2 : ‖μL‖ ^ 2 ≤ (δ / L) ^ 2 := pow_le_pow_left₀ (norm_nonneg _) hp.2.1 2
    have hFb : ‖∫ x in box0L L, F x‖ ≤ L ^ 2 := by
      calc ‖∫ x in box0L L, F x‖ ≤ ∫ x in box0L L, ‖F x‖ := norm_integral_le_integral_norm _
        _ ≤ ∫ _x in box0L L, (1 : ℝ) :=
            setIntegral_mono_on (hFc.norm.continuousOn.integrableOn_compact hbox_c)
              (integrableOn_const (by rw [volume_box0L hL.le]; exact ENNReal.ofReal_ne_top)) hbox_m fun x _ => by
                dsimp only [F]; rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
                exact (mul_le_mul (hGbd x) (hψbd x) (norm_nonneg _) zero_le_one).trans_eq (mul_one 1)
        _ = L ^ 2 := by
            rw [setIntegral_const, Measure.real, volume_box0L hL.le, ENNReal.toReal_ofReal (sq_nonneg L), smul_eq_mul, mul_one]
    calc ‖μL‖ ^ 2 * ‖∫ x in box0L L, F x‖ ≤ (δ / L) ^ 2 * L ^ 2 := mul_le_mul hμ2 hFb (norm_nonneg _) (by positivity)
      _ = δ ^ 2 := by field_simp [hL.ne']
  have hBC_sum : (∫ x in box0L L, (|d0 x| + ‖ψ0 x‖)) + (∫ x in box0L L, (|d1 x| + ‖ψ1 x‖)) =
      ∫ x in box0L L, (|d0 x| + ‖ψ0 x‖ + |d1 x| + ‖ψ1 x‖) := by
    have i0 : IntegrableOn (fun x => |d0 x| + ‖ψ0 x‖) (box0L L) volume :=
      (hd0c.abs.add hψ0c.norm).continuousOn.integrableOn_compact hbox_c
    have i1 : IntegrableOn (fun x => |d1 x| + ‖ψ1 x‖) (box0L L) volume :=
      (hd1c.abs.add hψ1c.norm).continuousOn.integrableOn_compact hbox_c
    rw [← integral_add i0 i1]
    refine setIntegral_congr_fun hbox_m fun x _ => by ring
  rw [htot_eq]
  have htri1 := norm_add_le ((∫ x in box0L L, F x * e1 (x 0) * e1 (x 1)) + (∫ x in box0L L, μL * (F x * e1 (x 0))) +
    (∫ x in box0L L, μL * (F x * e1 (x 1)))) (∫ x in box0L L, μL ^ 2 * F x)
  have htri2 := norm_add_le ((∫ x in box0L L, F x * e1 (x 0) * e1 (x 1)) + (∫ x in box0L L, μL * (F x * e1 (x 0))))
    (∫ x in box0L L, μL * (F x * e1 (x 1)))
  have htri3 := norm_add_le (∫ x in box0L L, F x * e1 (x 0) * e1 (x 1)) (∫ x in box0L L, μL * (F x * e1 (x 0)))
  rw [← hBC_sum]
  nlinarith only [htri1, htri2, htri3, hTermA, hTermB, hTermC, hTermD]

/-! ## Section 2: Horizontal and Vertical Slices of a Rotated Unit Square -/

/-- Horizontal and vertical 1D slices of a rotated open unit square `q.openRegion`. -/
def horizSlice (q : UnitSquare) (y : ℝ) : Set ℝ := {x : ℝ | vec2 x y ∈ q.openRegion}
def vertSlice (q : UnitSquare) (x : ℝ) : Set ℝ := {y : ℝ | vec2 x y ∈ q.openRegion}

/-- Exact slice geometry of a rotated unit square along both axes:
empty outside `(c + σ) / 2`, full open interval of length `1 / c ∈ [1, 1 + σ²]` inside
`(|dy| < (c - σ) / 2)`, always measurable with measure `≤ 1 / c ≤ 1 + σ²`, and strictly
sub-unit positive measure only in the corner zone `(c - σ) / 2 ≤ |dy| < (c + σ) / 2`. -/
theorem openRegion_slice_props (q : UnitSquare) :
    let c := cosTilt q.angle
    let s := signedSin q.angle
    let σ := sinTilt q.angle
    (∀ y, MeasurableSet (horizSlice q y)) ∧
    (∀ y, (c + σ) / 2 ≤ |y - q.center 1| → horizSlice q y = ∅) ∧
    (∀ y, |y - q.center 1| < (c - σ) / 2 →
      horizSlice q y = Set.Ioo (q.center 0 + (-(1 / 2 : ℝ) - s * (y - q.center 1)) / c)
        (q.center 0 + (1 / 2 - s * (y - q.center 1)) / c)) ∧
    (∀ y, volume (horizSlice q y) ≤ ENNReal.ofReal (1 / c) ∧
      1 / c ≤ 1 + σ ^ 2 ∧
      (0 < (volume (horizSlice q y)).toReal → (volume (horizSlice q y)).toReal < 1 →
        (c - σ) / 2 ≤ |y - q.center 1| ∧ |y - q.center 1| < (c + σ) / 2)) ∧
    (∀ x, MeasurableSet (vertSlice q x)) ∧
    (∀ x, (c + σ) / 2 ≤ |x - q.center 0| → vertSlice q x = ∅) ∧
    (∀ x, |x - q.center 0| < (c - σ) / 2 →
      vertSlice q x = Set.Ioo (q.center 1 + (-(1 / 2 : ℝ) + s * (x - q.center 0)) / c)
        (q.center 1 + (1 / 2 + s * (x - q.center 0)) / c)) ∧
    (∀ x, volume (vertSlice q x) ≤ ENNReal.ofReal (1 / c) ∧
      (0 < (volume (vertSlice q x)).toReal → (volume (vertSlice q x)).toReal < 1 →
        (c - σ) / 2 ≤ |x - q.center 0| ∧ |x - q.center 0| < (c + σ) / 2)) := by
  intro c s σ
  have hb := sinTilt_bounds q.angle
  have hcs : c ^ 2 + s ^ 2 = 1 := by
    have h1 := cosTilt_sq_add_sinTilt_sq q.angle
    have h2 : s ^ 2 = σ ^ 2 := by dsimp only [s, σ]; rw [← sq_abs, abs_signedSin_eq]
    linarith only [h1, h2]
  have hc_ge : (7 / 10 : ℝ) ≤ c := by
    have hrt : Real.sqrt 2 ≤ 10 / 7 := by
      calc Real.sqrt 2 ≤ Real.sqrt ((10 / 7 : ℝ) ^ 2) := Real.sqrt_le_sqrt (by norm_num)
        _ = 10 / 7 := Real.sqrt_sq (by norm_num)
    have h1 : (7 / 10 : ℝ) ≤ 1 / Real.sqrt 2 := by rw [le_div_iff₀ (Real.sqrt_pos.mpr (by norm_num))]; linarith only [hrt]
    linarith only [h1, hb.2.2.1]
  have hc_pos : 0 < c := by linarith only [hc_ge]
  have hinv_le : 1 / c ≤ 1 + σ ^ 2 := by
    rw [div_le_iff₀ hc_pos]
    have hσ2 : σ ^ 2 = 1 - c ^ 2 := by have := cosTilt_sq_add_sinTilt_sq q.angle; linarith only [this]
    rw [hσ2]
    have hfact : c * (1 + (1 - c ^ 2)) - 1 = (1 - c) * (c ^ 2 + c - 1) := by ring
    have h1mc : 0 ≤ 1 - c := by linarith only [hb.2.2.2]
    have hc2 : 0 ≤ c ^ 2 + c - 1 := by nlinarith only [hc_ge]
    nlinarith only [hfact, h1mc, hc2]
  have hmem_iff : ∀ x y : ℝ, vec2 x y ∈ q.openRegion ↔
      |c * (x - q.center 0) + s * (y - q.center 1)| < 1 / 2 ∧
      |-s * (x - q.center 0) + c * (y - q.center 1)| < 1 / 2 := fun x y => by
    have h := (q.mem_regions_iff_canonLocal (vec2 x y)).1
    simpa [UnitSquare.canonLocal, vec2, c, s] using h
  -- Horizontal slice properties
  have hH_meas : ∀ y, MeasurableSet (horizSlice q y) := fun y =>
    q.openRegion_isOpen.preimage (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const) |>.measurableSet
  have hH_empty : ∀ y, (c + σ) / 2 ≤ |y - q.center 1| → horizSlice q y = ∅ := fun y hy => by
    ext x; simp only [horizSlice, Set.mem_ofPred_eq, Set.mem_empty_iff_false, iff_false]
    intro hx; rcases (hmem_iff x y).mp hx with ⟨h1, h2⟩
    have hident : y - q.center 1 = s * (c * (x - q.center 0) + s * (y - q.center 1)) +
        c * (-s * (x - q.center 0) + c * (y - q.center 1)) := by
      linear_combination (y - q.center 1) * (by linarith only [hcs] : 1 - (c ^ 2 + s ^ 2) = 0)
    have habs : |y - q.center 1| < (c + σ) / 2 := by
      rw [hident]
      have htri := abs_add_le (s * (c * (x - q.center 0) + s * (y - q.center 1)))
        (c * (-s * (x - q.center 0) + c * (y - q.center 1)))
      rw [abs_mul, abs_mul, abs_signedSin_eq, abs_of_pos hc_pos] at htri
      have ht1 : σ * |c * (x - q.center 0) + s * (y - q.center 1)| ≤ σ * (1 / 2) :=
        mul_le_mul_of_nonneg_left h1.le hb.1
      have ht2 : c * |-s * (x - q.center 0) + c * (y - q.center 1)| < c * (1 / 2) :=
        mul_lt_mul_of_pos_left h2 hc_pos
      linarith only [htri, ht1, ht2]
    linarith only [hy, habs]
  have hH_sub : ∀ y, horizSlice q y ⊆ Set.Ioo (q.center 0 + (-(1 / 2 : ℝ) - s * (y - q.center 1)) / c)
      (q.center 0 + (1 / 2 - s * (y - q.center 1)) / c) := fun y x hx => by
    rcases abs_lt.mp ((hmem_iff x y).mp hx).1 with ⟨hl, hu⟩
    exact ⟨by rw [add_comm, ← lt_sub_iff_add_lt, div_lt_iff₀ hc_pos]; linarith only [hl],
      by rw [add_comm, ← sub_lt_iff_lt_add, lt_div_iff₀ hc_pos]; linarith only [hu]⟩
  have hH_mid : ∀ y, |y - q.center 1| < (c - σ) / 2 →
      horizSlice q y = Set.Ioo (q.center 0 + (-(1 / 2 : ℝ) - s * (y - q.center 1)) / c)
        (q.center 0 + (1 / 2 - s * (y - q.center 1)) / c) := fun y hy => by
    refine Set.Subset.antisymm (hH_sub y) fun x hx => ?_
    rw [horizSlice, Set.mem_ofPred_eq, hmem_iff]
    have h1 : |c * (x - q.center 0) + s * (y - q.center 1)| < 1 / 2 := by
      rw [abs_lt]; constructor
      · have h1a : (-(1 / 2 : ℝ) - s * (y - q.center 1)) / c < x - q.center 0 := by linarith only [hx.1]
        have := (div_lt_iff₀ hc_pos).mp h1a; linarith only [this]
      · have h1b : x - q.center 0 < (1 / 2 - s * (y - q.center 1)) / c := by linarith only [hx.2]
        have := (lt_div_iff₀ hc_pos).mp h1b; linarith only [this]
    refine ⟨h1, ?_⟩
    set u := c * (x - q.center 0) + s * (y - q.center 1)
    have hrel : c * (-s * (x - q.center 0) + c * (y - q.center 1)) = (y - q.center 1) - s * u := by
      dsimp only [u]; linear_combination (y - q.center 1) * (by linarith only [hcs] : c ^ 2 + s ^ 2 - 1 = 0)
    have habs : c * |-s * (x - q.center 0) + c * (y - q.center 1)| < c * (1 / 2) := by
      have hmul_abs : c * |-s * (x - q.center 0) + c * (y - q.center 1)| = |c * (-s * (x - q.center 0) + c * (y - q.center 1))| := by
        rw [abs_mul, abs_of_pos hc_pos]
      rw [hmul_abs, hrel]
      have htri := abs_sub (y - q.center 1) (s * u)
      rw [abs_mul, abs_signedSin_eq] at htri
      have hsu : σ * |u| ≤ σ * (1 / 2) := mul_le_mul_of_nonneg_left h1.le hb.1
      linarith only [htri, hy, hsu]
    exact lt_of_mul_lt_mul_left habs hc_pos.le
  have hH_vol : ∀ y, volume (horizSlice q y) ≤ ENNReal.ofReal (1 / c) := fun y => by
    calc volume (horizSlice q y)
        ≤ volume (Set.Ioo (q.center 0 + (-(1 / 2 : ℝ) - s * (y - q.center 1)) / c)
            (q.center 0 + (1 / 2 - s * (y - q.center 1)) / c)) := measure_mono (hH_sub y)
      _ = ENNReal.ofReal (1 / c) := by
          rw [Real.volume_Ioo]; congr 1; field_simp [hc_pos.ne']; ring
  have hH_corner : ∀ y, 0 < (volume (horizSlice q y)).toReal → (volume (horizSlice q y)).toReal < 1 →
      (c - σ) / 2 ≤ |y - q.center 1| ∧ |y - q.center 1| < (c + σ) / 2 := fun y hpos hlt1 => by
    constructor
    · by_contra hlt; push Not at hlt
      rw [hH_mid y hlt, Real.volume_Ioo] at hlt1
      have hlen : (q.center 0 + (1 / 2 - s * (y - q.center 1)) / c) -
          (q.center 0 + (-(1 / 2 : ℝ) - s * (y - q.center 1)) / c) = 1 / c := by field_simp [hc_pos.ne']; ring
      rw [hlen, ENNReal.toReal_ofReal (by positivity)] at hlt1
      have hge1 : 1 ≤ 1 / c := (one_le_div hc_pos).mpr hb.2.2.2
      linarith only [hlt1, hge1]
    · by_contra hge; push Not at hge
      rw [hH_empty y hge, measure_empty, ENNReal.toReal_zero] at hpos; linarith only [hpos]
  -- Vertical slice properties (symmetric)
  have hV_meas : ∀ x, MeasurableSet (vertSlice q x) := fun x =>
    q.openRegion_isOpen.preimage (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id) |>.measurableSet
  have hV_empty : ∀ x, (c + σ) / 2 ≤ |x - q.center 0| → vertSlice q x = ∅ := fun x hx => by
    ext y; simp only [vertSlice, Set.mem_ofPred_eq, Set.mem_empty_iff_false, iff_false]
    intro hy; rcases (hmem_iff x y).mp hy with ⟨h1, h2⟩
    have hident : x - q.center 0 = c * (c * (x - q.center 0) + s * (y - q.center 1)) -
        s * (-s * (x - q.center 0) + c * (y - q.center 1)) := by
      linear_combination (x - q.center 0) * (by linarith only [hcs] : 1 - (c ^ 2 + s ^ 2) = 0)
    have habs : |x - q.center 0| < (c + σ) / 2 := by
      rw [hident]
      have htri := abs_sub (c * (c * (x - q.center 0) + s * (y - q.center 1)))
        (s * (-s * (x - q.center 0) + c * (y - q.center 1)))
      rw [abs_mul, abs_mul, abs_signedSin_eq, abs_of_pos hc_pos] at htri
      have ht1 : c * |c * (x - q.center 0) + s * (y - q.center 1)| < c * (1 / 2) :=
        mul_lt_mul_of_pos_left h1 hc_pos
      have ht2 : σ * |-s * (x - q.center 0) + c * (y - q.center 1)| ≤ σ * (1 / 2) :=
        mul_le_mul_of_nonneg_left h2.le hb.1
      linarith only [htri, ht1, ht2]
    linarith only [hx, habs]
  have hV_sub : ∀ x, vertSlice q x ⊆ Set.Ioo (q.center 1 + (-(1 / 2 : ℝ) + s * (x - q.center 0)) / c)
      (q.center 1 + (1 / 2 + s * (x - q.center 0)) / c) := fun x y hy => by
    rcases abs_lt.mp ((hmem_iff x y).mp hy).2 with ⟨hl, hu⟩
    exact ⟨by rw [add_comm, ← lt_sub_iff_add_lt, div_lt_iff₀ hc_pos]; linarith only [hl],
      by rw [add_comm, ← sub_lt_iff_lt_add, lt_div_iff₀ hc_pos]; linarith only [hu]⟩
  have hV_mid : ∀ x, |x - q.center 0| < (c - σ) / 2 →
      vertSlice q x = Set.Ioo (q.center 1 + (-(1 / 2 : ℝ) + s * (x - q.center 0)) / c)
        (q.center 1 + (1 / 2 + s * (x - q.center 0)) / c) := fun x hx => by
    refine Set.Subset.antisymm (hV_sub x) fun y hy => ?_
    rw [vertSlice, Set.mem_ofPred_eq, hmem_iff]
    have h2 : |-s * (x - q.center 0) + c * (y - q.center 1)| < 1 / 2 := by
      rw [abs_lt]; constructor
      · have h2a : (-(1 / 2 : ℝ) + s * (x - q.center 0)) / c < y - q.center 1 := by linarith only [hy.1]
        have := (div_lt_iff₀ hc_pos).mp h2a; linarith only [this]
      · have h2b : y - q.center 1 < (1 / 2 + s * (x - q.center 0)) / c := by linarith only [hy.2]
        have := (lt_div_iff₀ hc_pos).mp h2b; linarith only [this]
    refine ⟨?_, h2⟩
    set v := -s * (x - q.center 0) + c * (y - q.center 1)
    have hrel : c * (c * (x - q.center 0) + s * (y - q.center 1)) = (x - q.center 0) + s * v := by
      dsimp only [v]; linear_combination (x - q.center 0) * (by linarith only [hcs] : c ^ 2 + s ^ 2 - 1 = 0)
    have habs : c * |c * (x - q.center 0) + s * (y - q.center 1)| < c * (1 / 2) := by
      have hmul_abs : c * |c * (x - q.center 0) + s * (y - q.center 1)| = |c * (c * (x - q.center 0) + s * (y - q.center 1))| := by
        rw [abs_mul, abs_of_pos hc_pos]
      rw [hmul_abs, hrel]
      have htri := abs_add_le (x - q.center 0) (s * v)
      rw [abs_mul, abs_signedSin_eq] at htri
      have hsv : σ * |v| ≤ σ * (1 / 2) := mul_le_mul_of_nonneg_left h2.le hb.1
      linarith only [htri, hx, hsv]
    exact lt_of_mul_lt_mul_left habs hc_pos.le
  have hV_vol : ∀ x, volume (vertSlice q x) ≤ ENNReal.ofReal (1 / c) := fun x => by
    calc volume (vertSlice q x)
        ≤ volume (Set.Ioo (q.center 1 + (-(1 / 2 : ℝ) + s * (x - q.center 0)) / c)
            (q.center 1 + (1 / 2 + s * (x - q.center 0)) / c)) := measure_mono (hV_sub x)
      _ = ENNReal.ofReal (1 / c) := by
          rw [Real.volume_Ioo]; congr 1; field_simp [hc_pos.ne']; ring
  have hV_corner : ∀ x, 0 < (volume (vertSlice q x)).toReal → (volume (vertSlice q x)).toReal < 1 →
      (c - σ) / 2 ≤ |x - q.center 0| ∧ |x - q.center 0| < (c + σ) / 2 := fun x hpos hlt1 => by
    constructor
    · by_contra hlt; push Not at hlt
      rw [hV_mid x hlt, Real.volume_Ioo] at hlt1
      have hlen : (q.center 1 + (1 / 2 + s * (x - q.center 0)) / c) -
          (q.center 1 + (-(1 / 2 : ℝ) + s * (x - q.center 0)) / c) = 1 / c := by field_simp [hc_pos.ne']; ring
      rw [hlen, ENNReal.toReal_ofReal (by positivity)] at hlt1
      have hge1 : 1 ≤ 1 / c := (one_le_div hc_pos).mpr hb.2.2.2
      linarith only [hlt1, hge1]
    · by_contra hge; push Not at hge
      rw [hV_empty x hge, measure_empty, ENNReal.toReal_zero] at hpos; linarith only [hpos]
  exact ⟨hH_meas, hH_empty, hH_mid, fun y => ⟨hH_vol y, hinv_le, hH_corner y⟩,
    hV_meas, hV_empty, hV_mid, fun x => ⟨hV_vol x, hV_corner x⟩⟩

/-- Oscillatory slice cancellation on a rotated unit square along both coordinate axes:
`∫_ℝ ‖∫_{x ∈ horizSlice q y} e^{2πi x} dx‖ dy ≤ 4 * sinTilt q.angle` and identically for `vertSlice`. -/
theorem openRegion_osc_slice_le (q : UnitSquare) :
    (Integrable (fun y : ℝ => ‖∫ x in horizSlice q y, Complex.exp (2 * Real.pi * (x : ℂ) * Complex.I)‖) volume ∧
      ∫ y : ℝ, ‖∫ x in horizSlice q y, Complex.exp (2 * Real.pi * (x : ℂ) * Complex.I)‖ ≤ 4 * sinTilt q.angle) ∧
    (Integrable (fun x : ℝ => ‖∫ y in vertSlice q x, Complex.exp (2 * Real.pi * (y : ℂ) * Complex.I)‖) volume ∧
      ∫ x : ℝ, ‖∫ y in vertSlice q x, Complex.exp (2 * Real.pi * (y : ℂ) * Complex.I)‖ ≤ 4 * sinTilt q.angle) := by
  have hsl := openRegion_slice_props q
  have hb := sinTilt_bounds q.angle
  set c := cosTilt q.angle
  set s := signedSin q.angle
  set σ := sinTilt q.angle
  have hc_ge : (7 / 10 : ℝ) ≤ c := by
    have hrt : Real.sqrt 2 ≤ 10 / 7 := by
      calc Real.sqrt 2 ≤ Real.sqrt ((10 / 7 : ℝ) ^ 2) := Real.sqrt_le_sqrt (by norm_num)
        _ = 10 / 7 := Real.sqrt_sq (by norm_num)
    have h1 : (7 / 10 : ℝ) ≤ 1 / Real.sqrt 2 := by rw [le_div_iff₀ (Real.sqrt_pos.mpr (by norm_num))]; linarith only [hrt]
    linarith only [h1, hb.2.2.1]
  have hc_pos : 0 < c := by linarith only [hc_ge]
  have hσ_le1 : σ ≤ 1 := hb.2.1.trans (div_le_one_of_le₀ (by rw [← Real.sqrt_one]; exact Real.sqrt_le_sqrt (by norm_num)) (Real.sqrt_nonneg _))
  have hinv_le : 1 / c ≤ 1 + σ ^ 2 := (hsl.2.2.2.1 0).2.1
  have hinv_le32 : 1 / c ≤ 3 / 2 := by rw [div_le_iff₀ hc_pos]; linarith only [hc_ge]
  have hnorm_e : ∀ t : ℝ, ‖Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I)‖ = 1 := fun t => by
    rw [show (2 * Real.pi * (t : ℂ) * Complex.I : ℂ) = ((2 * Real.pi * t : ℝ) : ℂ) * Complex.I by push_cast; ring,
      Complex.norm_exp_ofReal_mul_I]
  have hosc_Ioo : ∀ a : ℝ, ‖∫ t in Set.Ioo a (a + 1 / c), Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I)‖ ≤ σ := fun a => by
    rw [Measure.restrict_congr_set Ioo_ae_eq_Ioc, ← intervalIntegral.integral_of_le (le_add_of_nonneg_right (div_nonneg zero_le_one hc_pos.le))]
    have h2pi_ne : (2 * (Real.pi : ℂ) * Complex.I) ≠ 0 := by
      refine mul_ne_zero (mul_ne_zero (by norm_num) ?_) Complex.I_ne_zero
      exact Complex.ofReal_ne_zero.mpr Real.pi_pos.ne'
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := a) (b := a + 1 / c)
      (f := fun t : ℝ => Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I) / (2 * Real.pi * Complex.I))
      (f' := fun t : ℝ => Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I))
      (fun t _ => by
        have hi : HasDerivAt (fun r : ℝ => 2 * (Real.pi : ℂ) * (r : ℂ) * Complex.I) (2 * (Real.pi : ℂ) * Complex.I) t := by
          simpa using (((hasDerivAt_ofReal_comp' (hasDerivAt_id t)).const_mul (2 * (Real.pi : ℂ))).mul_const Complex.I)
        exact (hi.cexp.div_const _).congr_deriv (by field_simp [h2pi_ne]))
      ((Complex.continuous_exp.comp ((continuous_const.mul Complex.continuous_ofReal).mul continuous_const)).intervalIntegrable _ _)
    rw [hftc, ← sub_div, norm_div]
    have hfact : Complex.exp (2 * Real.pi * ((a + 1 / c : ℝ) : ℂ) * Complex.I) -
        Complex.exp (2 * Real.pi * (a : ℂ) * Complex.I) =
        Complex.exp (2 * Real.pi * (a : ℂ) * Complex.I) *
          (Complex.exp (((2 * Real.pi * (1 / c - 1) : ℝ) : ℂ) * Complex.I) - 1) := by
      rw [mul_sub, mul_one, ← Complex.exp_add]
      have harg : 2 * Real.pi * (a : ℂ) * Complex.I + ((2 * Real.pi * (1 / c - 1) : ℝ) : ℂ) * Complex.I =
          2 * Real.pi * ((a + 1 / c : ℝ) : ℂ) * Complex.I + ((-1 : ℤ) : ℂ) * (2 * Real.pi * Complex.I) := by push_cast; ring
      rw [harg, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one]
    rw [hfact, norm_mul, hnorm_e, one_mul]
    have hnorm_2pi : ‖(2 * (Real.pi : ℂ) * Complex.I)‖ = 2 * Real.pi := by
      rw [norm_mul, norm_mul, Complex.norm_ofNat, Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos, Complex.norm_I, mul_one]
    rw [hnorm_2pi]
    have hnum : ‖Complex.exp (((2 * Real.pi * (1 / c - 1) : ℝ) : ℂ) * Complex.I) - 1‖ ≤ 2 * Real.pi * (1 / c - 1) := by
      refine (norm_cexp_I_sub_one_le _).trans_eq ?_
      have hge1 : 0 ≤ 1 / c - 1 := sub_nonneg.mpr ((one_le_div hc_pos).mpr hb.2.2.2)
      exact abs_of_nonneg (by positivity)
    calc _ ≤ (2 * Real.pi * (1 / c - 1)) / (2 * Real.pi) := div_le_div_of_nonneg_right hnum (by positivity)
      _ = 1 / c - 1 := mul_div_cancel_left₀ _ (by positivity)
      _ ≤ σ ^ 2 := by linarith only [hinv_le]
      _ ≤ σ := by nlinarith only [hb.1, hσ_le1]
  -- Unified proof for both axes using a simple 2-piece step majorant
  have h1D_piece : ∀ (c_ax : ℝ) (S : ℝ → Set ℝ),
      (∀ t, MeasurableSet (S t)) →
      (∀ t, (c + σ) / 2 ≤ |t - c_ax| → S t = ∅) →
      (∀ t, volume (S t) ≤ ENNReal.ofReal (1 / c)) →
      (∀ t, |t - c_ax| < (c - σ) / 2 → ‖∫ u in S t, Complex.exp (2 * Real.pi * (u : ℂ) * Complex.I)‖ ≤ σ) →
      Measurable (fun t : ℝ => ‖∫ u in S t, Complex.exp (2 * Real.pi * (u : ℂ) * Complex.I)‖) →
      Integrable (fun t : ℝ => ‖∫ u in S t, Complex.exp (2 * Real.pi * (u : ℂ) * Complex.I)‖) volume ∧
      ∫ t : ℝ, ‖∫ u in S t, Complex.exp (2 * Real.pi * (u : ℂ) * Complex.I)‖ ≤ 4 * σ := by
    intro c_ax S hSm hSemp hSvol hSmid hFmeas
    let I_mid : Set ℝ := Set.Ioo (c_ax - (c - σ) / 2) (c_ax + (c - σ) / 2)
    let I_cor : Set ℝ := Set.Icc (c_ax - (c + σ) / 2) (c_ax + (c + σ) / 2) \ I_mid
    let dom : ℝ → ℝ := fun t => I_mid.indicator (fun _ => σ) t + I_cor.indicator (fun _ => 3 / 2) t
    have hI_mid_m : MeasurableSet I_mid := measurableSet_Ioo
    have hI_cor_m : MeasurableSet I_cor := measurableSet_Icc.diff measurableSet_Ioo
    have hI_mid_vol : volume I_mid = ENNReal.ofReal (max 0 (c - σ)) := by
      dsimp only [I_mid]; rw [Real.volume_Ioo]
      by_cases hcs0 : 0 ≤ c - σ
      · rw [max_eq_right hcs0]; congr 1; ring
      · push Not at hcs0; rw [max_eq_left hcs0.le, ENNReal.ofReal_of_nonpos (by linarith only [hcs0]), ENNReal.ofReal_zero]
    have hI_cor_vol : volume I_cor ≤ ENNReal.ofReal (2 * σ) := by
      have hsub : I_cor ⊆ Set.Icc (c_ax - (c + σ) / 2) (c_ax - (c - σ) / 2) ∪
          Set.Icc (c_ax + (c - σ) / 2) (c_ax + (c + σ) / 2) := fun t ht => by
        rcases ht with ⟨⟨h1, h2⟩, hn⟩
        simp only [I_mid, Set.mem_Ioo, not_and_or, not_lt] at hn
        rcases hn with h | h
        · exact Or.inl ⟨h1, h⟩
        · exact Or.inr ⟨h, h2⟩
      calc volume I_cor ≤ volume (Set.Icc (c_ax - (c + σ) / 2) (c_ax - (c - σ) / 2) ∪
            Set.Icc (c_ax + (c - σ) / 2) (c_ax + (c + σ) / 2)) := measure_mono hsub
        _ ≤ volume (Set.Icc (c_ax - (c + σ) / 2) (c_ax - (c - σ) / 2)) +
            volume (Set.Icc (c_ax + (c - σ) / 2) (c_ax + (c + σ) / 2)) := measure_union_le _ _
        _ = ENNReal.ofReal σ + ENNReal.ofReal σ := by
            rw [Real.volume_Icc, Real.volume_Icc]
            congr 2 <;> ring
        _ = ENNReal.ofReal (2 * σ) := by rw [← ENNReal.ofReal_add hb.1 hb.1]; congr 1; ring
    have hdom_i1 : Integrable (I_mid.indicator fun _ : ℝ => σ) volume :=
      (integrableOn_const (by rw [hI_mid_vol]; exact ENNReal.ofReal_ne_top)).integrable_indicator hI_mid_m
    have hdom_i2 : Integrable (I_cor.indicator fun _ : ℝ => (3 / 2 : ℝ)) volume :=
      (integrableOn_const (lt_of_le_of_lt hI_cor_vol ENNReal.ofReal_lt_top).ne).integrable_indicator hI_cor_m
    have hdom_i : Integrable dom volume := hdom_i1.add hdom_i2
    have hpt : ∀ t : ℝ, ‖∫ u in S t, Complex.exp (2 * Real.pi * (u : ℂ) * Complex.I)‖ ≤ dom t := fun t => by
      dsimp only [dom]
      by_cases hm : t ∈ I_mid
      · have habs : |t - c_ax| < (c - σ) / 2 := abs_lt.mpr ⟨by linarith only [hm.1], by linarith only [hm.2]⟩
        rw [Set.indicator_of_mem hm, Set.indicator_of_notMem (fun (h : t ∈ I_cor) => h.2 hm), add_zero]
        exact hSmid t habs
      · by_cases hc_in : t ∈ Set.Icc (c_ax - (c + σ) / 2) (c_ax + (c + σ) / 2)
        · rw [Set.indicator_of_notMem hm, Set.indicator_of_mem (⟨hc_in, hm⟩ : t ∈ I_cor), zero_add]
          calc ‖∫ u in S t, Complex.exp (2 * Real.pi * (u : ℂ) * Complex.I)‖
              ≤ ∫ u in S t, ‖Complex.exp (2 * Real.pi * (u : ℂ) * Complex.I)‖ := norm_integral_le_integral_norm _
            _ = (volume (S t)).toReal := by
                simp_rw [hnorm_e]; rw [setIntegral_const, Measure.real, smul_eq_mul, mul_one]
            _ ≤ (ENNReal.ofReal (1 / c)).toReal := ENNReal.toReal_mono ENNReal.ofReal_ne_top (hSvol t)
            _ = 1 / c := ENNReal.toReal_ofReal (by positivity)
            _ ≤ 3 / 2 := hinv_le32
        · have hge : (c + σ) / 2 ≤ |t - c_ax| := by
            simp only [Set.mem_Icc, not_and_or, not_le] at hc_in
            rcases hc_in with h | h
            · exact (by linarith only [h] : (c + σ) / 2 ≤ -(t - c_ax)).trans (neg_le_abs _)
            · exact (by linarith only [h] : (c + σ) / 2 ≤ t - c_ax).trans (le_abs_self _)
          rw [hSemp t hge, Measure.restrict_empty, integral_zero_measure, norm_zero]
          exact add_nonneg (Set.indicator_nonneg (fun _ _ => hb.1) _) (Set.indicator_nonneg (fun _ _ => by norm_num) _)
    have hiF : Integrable (fun t : ℝ => ‖∫ u in S t, Complex.exp (2 * Real.pi * (u : ℂ) * Complex.I)‖) volume :=
      hdom_i.mono' hFmeas.aestronglyMeasurable
        (Eventually.of_forall fun t => by rw [Real.norm_eq_abs, abs_of_nonneg (norm_nonneg _)]; exact hpt t)
    refine ⟨hiF, ?_⟩
    calc ∫ t : ℝ, ‖∫ u in S t, Complex.exp (2 * Real.pi * (u : ℂ) * Complex.I)‖
        ≤ ∫ t : ℝ, dom t := integral_mono hiF hdom_i hpt
      _ = (∫ t, I_mid.indicator (fun _ => σ) t) + (∫ t, I_cor.indicator (fun _ => (3 / 2 : ℝ)) t) := integral_add hdom_i1 hdom_i2
      _ = (volume I_mid).toReal * σ + (volume I_cor).toReal * (3 / 2 : ℝ) := by
          rw [integral_indicator hI_mid_m, integral_indicator hI_cor_m, setIntegral_const, setIntegral_const,
            Measure.real, Measure.real, smul_eq_mul, smul_eq_mul]
      _ ≤ 1 * σ + (2 * σ) * (3 / 2 : ℝ) := by
          have h1 : (volume I_mid).toReal ≤ 1 := by
            rw [hI_mid_vol, ENNReal.toReal_ofReal (le_max_left _ _)]
            exact max_le zero_le_one (by linarith only [hb.2.2.2, hb.1])
          have h2 : (volume I_cor).toReal ≤ 2 * σ := by
            calc (volume I_cor).toReal ≤ (ENNReal.ofReal (2 * σ)).toReal := ENNReal.toReal_mono ENNReal.ofReal_ne_top hI_cor_vol
              _ = 2 * σ := ENNReal.toReal_ofReal (mul_nonneg (by norm_num) hb.1)
          exact add_le_add (mul_le_mul_of_nonneg_right h1 hb.1) (mul_le_mul_of_nonneg_right h2 (by norm_num))
      _ = 4 * σ := by ring
  -- Measurability of slice integrals via Fubini `stronglyMeasurable_integral_prod_left` / `right`
  have hcexp_c : Continuous (fun t : ℝ => Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I)) :=
    Complex.continuous_exp.comp ((continuous_const.mul Complex.continuous_ofReal).mul continuous_const)
  have hH_fmeas : Measurable (fun y : ℝ => ‖∫ x in horizSlice q y, Complex.exp (2 * Real.pi * (x : ℂ) * Complex.I)‖) := by
    have hsm : StronglyMeasurable (fun y : ℝ => ∫ x : ℝ, (q.openRegion.indicator (fun z => Complex.exp (2 * Real.pi * (z 0 : ℂ) * Complex.I)) (vec2 x y))) := by
      have hjoint : StronglyMeasurable (fun p : ℝ × ℝ => q.openRegion.indicator (fun z => Complex.exp (2 * Real.pi * (z 0 : ℂ) * Complex.I)) (vec2 p.1 p.2)) :=
        ((hcexp_c.comp (continuous_apply 0)).measurable.indicator q.openRegion_measurableSet).comp
          (continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd).measurable |>.stronglyMeasurable
      exact hjoint.integral_prod_left
    have heq : ∀ y : ℝ, ∫ x in horizSlice q y, Complex.exp (2 * Real.pi * (x : ℂ) * Complex.I) =
        ∫ x : ℝ, q.openRegion.indicator (fun z => Complex.exp (2 * Real.pi * (z 0 : ℂ) * Complex.I)) (vec2 x y) := fun y => by
      rw [← integral_indicator (hsl.1 y)]
      congr 1
    simp_rw [heq]; exact hsm.norm.measurable
  have hV_fmeas : Measurable (fun x : ℝ => ‖∫ y in vertSlice q x, Complex.exp (2 * Real.pi * (y : ℂ) * Complex.I)‖) := by
    have hsm : StronglyMeasurable (fun x : ℝ => ∫ y : ℝ, (q.openRegion.indicator (fun z => Complex.exp (2 * Real.pi * (z 1 : ℂ) * Complex.I)) (vec2 x y))) := by
      have hjoint : StronglyMeasurable (fun p : ℝ × ℝ => q.openRegion.indicator (fun z => Complex.exp (2 * Real.pi * (z 1 : ℂ) * Complex.I)) (vec2 p.1 p.2)) :=
        ((hcexp_c.comp (continuous_apply 1)).measurable.indicator q.openRegion_measurableSet).comp
          (continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd).measurable |>.stronglyMeasurable
      exact hjoint.integral_prod_right
    have heq : ∀ x : ℝ, ∫ y in vertSlice q x, Complex.exp (2 * Real.pi * (y : ℂ) * Complex.I) =
        ∫ y : ℝ, q.openRegion.indicator (fun z => Complex.exp (2 * Real.pi * (z 1 : ℂ) * Complex.I)) (vec2 x y) := fun x => by
      rw [← integral_indicator (hsl.2.2.2.2.1 x)]
      congr 1
    simp_rw [heq]; exact hsm.norm.measurable
  refine ⟨h1D_piece (q.center 1) (horizSlice q) hsl.1 hsl.2.1 (fun y => (hsl.2.2.2.1 y).1) (fun y hy => ?_) hH_fmeas,
    h1D_piece (q.center 0) (vertSlice q) hsl.2.2.2.2.1 hsl.2.2.2.2.2.1 (fun x => (hsl.2.2.2.2.2.2.2 x).1) (fun x hx => ?_) hV_fmeas⟩
  · rw [hsl.2.2.1 y hy]
    have hhi : q.center 0 + (1 / 2 - s * (y - q.center 1)) / c =
        (q.center 0 + (-(1 / 2 : ℝ) - s * (y - q.center 1)) / c) + 1 / c := by field_simp [hc_pos.ne']; ring
    rw [hhi]; exact hosc_Ioo _
  · rw [hsl.2.2.2.2.2.2.1 x hx]
    have hhi : q.center 1 + (1 / 2 + s * (x - q.center 0)) / c =
        (q.center 1 + (-(1 / 2 : ℝ) + s * (x - q.center 0)) / c) + 1 / c := by field_simp [hc_pos.ne']; ring
    rw [hhi]; exact hosc_Ioo _

/-! ## Section 3: Pairing Weights with `psiMode_d1` -/

/-- Unified pairing bound for any nonnegative measurable weight `W` against `‖psiMode_d1 P τ j‖`:
1. Given `W ≤ B_inf`, `∫⁻ W ≤ ofReal A_1`, and transverse slice majorant `supT` (`∫ supT ≤ A_sup`),
   `∫⁻ p, ofReal (W p * ‖psiMode_d1 P τ j p‖) ≤ ofReal (7 * (4 * τ² * A_1 + 120 C_con² τ D² B_inf + 20 C_con τ D A_sup))`.
2. Given `W ≤ B_h` (for the secant term), `W ≤ B_inf`, and `supT`,
   `∫⁻ p, ofReal (W p * ‖psiMode_d1 P τ j p‖) ≤ ofReal (7 * ((3/2) C_sob D² B_h + 120 C_con² τ D² B_inf + 20 C_con τ D A_sup))`. -/
theorem pair_psiMode_d1_lintegral {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) (j : Fin 2)
    {W : (Fin 2 → ℝ) → ℝ} {supT : ℝ → ℝ} {B_inf A_sup : ℝ}
    (hWm : Measurable W) (hWnn : ∀ p, 0 ≤ W p) (hWinf : ∀ p, W p ≤ B_inf) (hBinf : 0 ≤ B_inf)
    (hsup_nn : ∀ t, 0 ≤ supT t) (hsup_int : Integrable supT volume) (hsup_L1 : ∫ t, supT t ≤ A_sup) (hAsup : 0 ≤ A_sup)
    (hW_sup : ∀ x y, W (vec2 x y) ≤ if j = 0 then supT y else supT x) :
    let D := wastedArea P
    (∀ A_1 : ℝ, 0 ≤ A_1 → ∫⁻ p, ENNReal.ofReal (W p) ≤ ENNReal.ofReal A_1 →
      ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (W p * ‖psiMode_d1 P τ j p‖) ≤
        ENNReal.ofReal (7 * (4 * τ ^ 2 * A_1 + 120 * C_con ^ 2 * τ * D ^ 2 * B_inf + 20 * C_con * τ * D * A_sup))) ∧
    (∀ B_h : ℝ, 0 ≤ B_h → (∀ p, W p ≤ B_h) →
      ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (W p * ‖psiMode_d1 P τ j p‖) ≤
        ENNReal.ofReal (7 * ((3 / 2 : ℝ) * C_sob * D ^ 2 * B_h + 120 * C_con ^ 2 * τ * D ^ 2 * B_inf + 20 * C_con * τ * D * A_sup))) := by
  intro D
  have hvh := vTau_hTau_props hL hτ0 hτ1 P
  have hder := phiHoriz_phiVert_derivs hL hτ0 hτ1 P
  have htr := transverse_and_product_bounds hL hτ0 hτ1 P
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  let ρ : ℝ := 1 / τ
  have hρ_pos : 0 < ρ := one_div_pos.mpr hτ0
  have hmol_i : Integrable (mol2D ρ) volume := by
    refine (mol2D_continuous ρ).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_univ_pi fun _ => isCompact_Icc (a := -ρ) (b := ρ)) fun z hz => ?_)
    by_contra hnot; apply hz; apply mol2D_zero_of_normSq_ge hρ_pos
    simp only [Set.mem_univ_pi, Set.mem_Icc, not_forall, not_and_or, not_le] at hnot
    rcases hnot with ⟨i, h | h⟩ <;> fin_cases i <;> simp only [Fin.zero_eta, Fin.mk_one, Fin.isValue] at h <;> nlinarith
  have hu_norm : ∀ p, ‖uPred P τ p‖ = 1 := fun p => by
    unfold uPred
    rw [show (2 * Real.pi * ((phiHoriz P τ p + phiVert P τ p : ℝ) : ℂ) * Complex.I : ℂ) =
      ((2 * Real.pi * (phiHoriz P τ p + phiVert P τ p) : ℝ) : ℂ) * Complex.I by push_cast; ring,
      Complex.norm_exp_ofReal_mul_I]
  let du : (Fin 2 → ℝ) → ℂ := fun p => if j = 0 then uPred_d0 P τ p else uPred_d1 P τ p
  have hdu_c : Continuous du := by
    have hu_c : Continuous (uPred P τ) :=
      Complex.continuous_exp.comp (((continuous_const.mul (Complex.continuous_ofReal.comp (hder.1.1.add hder.1.2.1)))).mul continuous_const)
    fin_cases j
    · simp only [Fin.zero_eta, Fin.isValue, du, ↓reduceIte]; exact (((continuous_const.mul (Complex.continuous_ofReal.comp (hder.1.2.2.1.add hder.1.2.2.2.2.1)))).mul continuous_const).mul hu_c
    · simp only [Fin.mk_one, Fin.isValue, du, Fin.reduceEq, ↓reduceIte]; exact (((continuous_const.mul (Complex.continuous_ofReal.comp (hder.1.2.2.2.1.add hder.1.2.2.2.2.2)))).mul continuous_const).mul hu_c
  have hpt : ∀ p, ENNReal.ofReal (W p * ‖psiMode_d1 P τ j p‖) ≤
      ∫⁻ z : Fin 2 → ℝ, ENNReal.ofReal (mol2D ρ z) * ENNReal.ofReal (W p * ‖du (p - z)‖) := fun p => by
    have hR : W p * ‖psiMode_d1 P τ j p‖ ≤ ∫ z : Fin 2 → ℝ, mol2D ρ z * (W p * ‖du (p - z)‖) := by
      rw [psiMode_d1_eq_conv hL hτ0 hτ1 P j p]
      have hsub : ∫ y : Fin 2 → ℝ, (mol2D ρ (p - y) : ℂ) * du y = ∫ z : Fin 2 → ℝ, (mol2D ρ z : ℂ) * du (p - z) := by
        simpa [sub_sub_cancel] using (integral_sub_left_eq_self (fun y => (mol2D ρ (p - y) : ℂ) * du y) volume p).symm
      rw [hsub]
      calc W p * ‖∫ z : Fin 2 → ℝ, (mol2D ρ z : ℂ) * du (p - z)‖
          ≤ W p * ∫ z : Fin 2 → ℝ, ‖(mol2D ρ z : ℂ) * du (p - z)‖ :=
            mul_le_mul_of_nonneg_left (norm_integral_le_integral_norm _) (hWnn p)
        _ = ∫ z : Fin 2 → ℝ, W p * (mol2D ρ z * ‖du (p - z)‖) := by
            rw [← integral_const_mul]; congr 1; funext z
            rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (mol2D_nonneg hρ_pos z)]
        _ = ∫ z : Fin 2 → ℝ, mol2D ρ z * (W p * ‖du (p - z)‖) := by congr 1; funext z; ring
    refine (ENNReal.ofReal_le_ofReal hR).trans ((ofReal_integral_le_lintegral_ofReal' fun z =>
      mul_nonneg (mol2D_nonneg hρ_pos z) (mul_nonneg (hWnn p) (norm_nonneg _))).trans_eq ?_)
    refine lintegral_congr fun z => ENNReal.ofReal_mul (mol2D_nonneg hρ_pos z)
  have hpi7 : 2 * Real.pi ≤ 7 := by linarith only [Real.pi_lt_d2]
  -- Common bounds for the `v_τ * φ_other` and `φ_trans` parts for any shift `z`
  have hvp_bound : ∀ z : Fin 2 → ℝ,
      ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (W p * (if j = 0 then |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)| else |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|)) ≤
        ENNReal.ofReal (120 * C_con ^ 2 * τ * D ^ 2 * B_inf) := fun z => by
    have hstep : ∀ p, ENNReal.ofReal (W p * (if j = 0 then |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)| else |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|)) ≤
        ENNReal.ofReal B_inf * ENNReal.ofReal (if j = 0 then |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)| else |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|) := fun p => by
      rw [← ENNReal.ofReal_mul hBinf]
      exact ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_right (hWinf p) (by split_ifs <;> exact abs_nonneg _))
    refine (lintegral_mono hstep).trans ?_
    rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
    fin_cases j
    · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte]
      have hi := htr.2.2.2.1.1.comp_sub_right z
      rw [← ofReal_integral_eq_lintegral_ofReal hi (Eventually.of_forall fun _ => abs_nonneg _),
        integral_sub_right_eq_self (fun p => |vTauField P τ p * phiHoriz_d1 P τ p|) z, ← ENNReal.ofReal_mul hBinf]
      exact ENNReal.ofReal_le_ofReal (by rw [mul_comm]; exact mul_le_mul_of_nonneg_right htr.2.2.2.1.2 hBinf)
    · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte]
      have hi := htr.2.2.2.2.1.1.comp_sub_right z
      rw [← ofReal_integral_eq_lintegral_ofReal hi (Eventually.of_forall fun _ => abs_nonneg _),
        integral_sub_right_eq_self (fun p => |vTauField P τ p * phiVert_d0 P τ p|) z, ← ENNReal.ofReal_mul hBinf]
      exact ENNReal.ofReal_le_ofReal (by rw [mul_comm]; exact mul_le_mul_of_nonneg_right htr.2.2.2.2.1.2 hBinf)
  have htr_bound : ∀ z : Fin 2 → ℝ,
      ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (W p * (if j = 0 then |phiVert_d0 P τ (p - z)| else |phiHoriz_d1 P τ (p - z)|)) ≤
        ENNReal.ofReal (20 * C_con * τ * D * A_sup) := fun z => by
    have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
      continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
    have hrew : ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (W p * (if j = 0 then |phiVert_d0 P τ (p - z)| else |phiHoriz_d1 P τ (p - z)|)) =
        ∫⁻ q : ℝ × ℝ, ENNReal.ofReal (W (vec2 q.1 q.2) * (if j = 0 then |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))| else |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|)) := by
      rw [← fin2EquivProd_measurePreserving.lintegral_comp]
      · refine lintegral_congr fun p => ?_
        have h1 : vec2 (fin2EquivProd p).1 (fin2EquivProd p).2 = p := vec2_fin2EquivProd p
        have h2 : vec2 ((fin2EquivProd p).1 - z 0) ((fin2EquivProd p).2 - z 1) = p - z := by ext i; fin_cases i <;> rfl
        rw [h1, h2]
      · refine ENNReal.measurable_ofReal.comp ((hWm.comp hvec_c.measurable).mul ?_)
        fin_cases j
        · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte]; exact (hder.1.2.2.2.2.1.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst.sub continuous_const; exact continuous_snd.sub continuous_const)).abs.measurable
        · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte]; exact (hder.1.2.2.2.1.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst.sub continuous_const; exact continuous_snd.sub continuous_const)).abs.measurable
    rw [hrew, Measure.volume_eq_prod]
    fin_cases j
    · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte]
      have hm_le : ∫⁻ q : ℝ × ℝ, ENNReal.ofReal (W (vec2 q.1 q.2) * |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) ∂(volume.prod volume) ≤
          ∫⁻ q : ℝ × ℝ, ENNReal.ofReal (supT q.2 * |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) ∂(volume.prod volume) :=
        lintegral_mono fun q => ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_right (by simpa using hW_sup q.1 q.2) (abs_nonneg _))
      refine hm_le.trans ?_
      have hae_m : AEMeasurable (fun q : ℝ × ℝ => ENNReal.ofReal (supT q.2 * |phiVert_d0 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|)) (volume.prod volume) :=
        (hsup_int.aemeasurable.comp_quasiMeasurePreserving Measure.quasiMeasurePreserving_snd |>.mul
          ((hder.1.2.2.2.2.1.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst.sub continuous_const; exact continuous_snd.sub continuous_const)).abs.aemeasurable)).ennreal_ofReal
      rw [lintegral_prod_symm _ hae_m]
      calc ∫⁻ y : ℝ, ∫⁻ x : ℝ, ENNReal.ofReal (supT y * |phiVert_d0 P τ (vec2 (x - z 0) (y - z 1))|)
          ≤ ∫⁻ y : ℝ, ENNReal.ofReal (supT y) * ENNReal.ofReal (20 * C_con * τ * D) := by
            refine lintegral_mono fun y => ?_
            simp_rw [ENNReal.ofReal_mul (hsup_nn y)]
            rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
            gcongr
            have hi := (htr.2.1 (y - z 1)).1.comp_sub_right (z 0)
            rw [← ofReal_integral_eq_lintegral_ofReal hi (Eventually.of_forall fun _ => abs_nonneg _),
              integral_sub_right_eq_self (fun x => |phiVert_d0 P τ (vec2 x (y - z 1))|) (z 0)]
            exact ENNReal.ofReal_le_ofReal (htr.2.1 (y - z 1)).2
        _ = ENNReal.ofReal (20 * C_con * τ * D) * ∫⁻ y : ℝ, ENNReal.ofReal (supT y) := by
            simp_rw [mul_comm (ENNReal.ofReal (supT _))]; rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
        _ ≤ ENNReal.ofReal (20 * C_con * τ * D * A_sup) := by
            rw [← ofReal_integral_eq_lintegral_ofReal hsup_int (Eventually.of_forall hsup_nn),
              ← ENNReal.ofReal_mul (by have := C_con_pos; positivity)]
            exact ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_left hsup_L1 (by have := C_con_pos; positivity))
    · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte]
      have hm_le : ∫⁻ q : ℝ × ℝ, ENNReal.ofReal (W (vec2 q.1 q.2) * |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) ∂(volume.prod volume) ≤
          ∫⁻ q : ℝ × ℝ, ENNReal.ofReal (supT q.1 * |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|) ∂(volume.prod volume) :=
        lintegral_mono fun q => ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_right (by simpa using hW_sup q.1 q.2) (abs_nonneg _))
      refine hm_le.trans ?_
      have hae_m : AEMeasurable (fun q : ℝ × ℝ => ENNReal.ofReal (supT q.1 * |phiHoriz_d1 P τ (vec2 (q.1 - z 0) (q.2 - z 1))|)) (volume.prod volume) :=
        (hsup_int.aemeasurable.comp_quasiMeasurePreserving Measure.quasiMeasurePreserving_fst |>.mul
          ((hder.1.2.2.2.1.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst.sub continuous_const; exact continuous_snd.sub continuous_const)).abs.aemeasurable)).ennreal_ofReal
      rw [lintegral_prod _ hae_m]
      calc ∫⁻ x : ℝ, ∫⁻ y : ℝ, ENNReal.ofReal (supT x * |phiHoriz_d1 P τ (vec2 (x - z 0) (y - z 1))|)
          ≤ ∫⁻ x : ℝ, ENNReal.ofReal (supT x) * ENNReal.ofReal (20 * C_con * τ * D) := by
            refine lintegral_mono fun x => ?_
            simp_rw [ENNReal.ofReal_mul (hsup_nn x)]
            rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
            gcongr
            have hi := (htr.1 (x - z 0)).1.comp_sub_right (z 1)
            rw [← ofReal_integral_eq_lintegral_ofReal hi (Eventually.of_forall fun _ => abs_nonneg _),
              integral_sub_right_eq_self (fun y => |phiHoriz_d1 P τ (vec2 (x - z 0) y)|) (z 1)]
            exact ENNReal.ofReal_le_ofReal (htr.1 (x - z 0)).2
        _ = ENNReal.ofReal (20 * C_con * τ * D) * ∫⁻ x : ℝ, ENNReal.ofReal (supT x) := by
            simp_rw [mul_comm (ENNReal.ofReal (supT _))]; rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
        _ ≤ ENNReal.ofReal (20 * C_con * τ * D * A_sup) := by
            rw [← ofReal_integral_eq_lintegral_ofReal hsup_int (Eventually.of_forall hsup_nn),
              ← ENNReal.ofReal_mul (by have := C_con_pos; positivity)]
            exact ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_left hsup_L1 (by have := C_con_pos; positivity))
  -- Common reduction from shift-wise bound to final Tonelli bound
  have hcombine : ∀ H : ℝ, 0 ≤ H →
      (∀ z : Fin 2 → ℝ, ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (W p * ((1 / 2 : ℝ) * hTauField P τ (p - z))) ≤ ENNReal.ofReal H) →
      ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (W p * ‖psiMode_d1 P τ j p‖) ≤
        ENNReal.ofReal (7 * (H + 120 * C_con ^ 2 * τ * D ^ 2 * B_inf + 20 * C_con * τ * D * A_sup)) := by
    intro H hHnn hHbd
    have hdu_split : ∀ p z : Fin 2 → ℝ, ‖du (p - z)‖ ≤ 7 * ((1 / 2 : ℝ) * hTauField P τ (p - z) +
        (if j = 0 then |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)| else |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|) +
        (if j = 0 then |phiVert_d0 P τ (p - z)| else |phiHoriz_d1 P τ (p - z)|)) := fun p z => by
      fin_cases j
      · simp only [Fin.zero_eta, Fin.isValue, du, ↓reduceIte]; unfold uPred_d0 phiHoriz_d0
        rw [norm_mul, hu_norm, mul_one, norm_mul, Complex.norm_I, mul_one, norm_mul, norm_mul, Complex.norm_ofNat,
          Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos, Complex.norm_real, Real.norm_eq_abs]
        have h1 := abs_add_le ((1 / 2 : ℝ) * hTauField P τ (p - z) - vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)) (phiVert_d0 P τ (p - z))
        have h2 := abs_sub ((1 / 2 : ℝ) * hTauField P τ (p - z)) (vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z))
        rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), abs_of_nonneg (hvh.2.2.2.2.1 _).1] at h2
        nlinarith only [hpi7, h1, h2, abs_nonneg ((1 / 2 : ℝ) * hTauField P τ (p - z) - vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z) + phiVert_d0 P τ (p - z))]
      · simp only [Fin.mk_one, Fin.isValue, du, Fin.reduceEq, ↓reduceIte]; unfold uPred_d1 phiVert_d1
        rw [norm_mul, hu_norm, mul_one, norm_mul, Complex.norm_I, mul_one, norm_mul, norm_mul, Complex.norm_ofNat,
          Complex.norm_real, Real.norm_eq_abs, abs_of_pos Real.pi_pos, Complex.norm_real, Real.norm_eq_abs]
        have h1 := abs_add_le (phiHoriz_d1 P τ (p - z)) ((1 / 2 : ℝ) * hTauField P τ (p - z) + vTauField P τ (p - z) * phiVert_d0 P τ (p - z))
        have h2 := abs_add_le ((1 / 2 : ℝ) * hTauField P τ (p - z)) (vTauField P τ (p - z) * phiVert_d0 P τ (p - z))
        rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2), abs_of_nonneg (hvh.2.2.2.2.1 _).1] at h2
        nlinarith only [hpi7, h1, h2, abs_nonneg (phiHoriz_d1 P τ (p - z) + ((1 / 2 : ℝ) * hTauField P τ (p - z) + vTauField P τ (p - z) * phiVert_d0 P τ (p - z)))]
    have hm_pz : Measurable (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) =>
        ENNReal.ofReal (mol2D ρ q.2) * ENNReal.ofReal (W q.1 * ‖du (q.1 - q.2)‖)) :=
      (ENNReal.measurable_ofReal.comp ((mol2D_continuous ρ).comp continuous_snd).measurable).mul
        (ENNReal.measurable_ofReal.comp ((hWm.comp measurable_fst).mul (hdu_c.norm.comp (continuous_fst.sub continuous_snd)).measurable))
    have hRHS_nn : 0 ≤ 7 * (H + 120 * C_con ^ 2 * τ * D ^ 2 * B_inf + 20 * C_con * τ * D * A_sup) := by
      have := C_con_pos; positivity
    calc ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (W p * ‖psiMode_d1 P τ j p‖)
        ≤ ∫⁻ p : Fin 2 → ℝ, ∫⁻ z : Fin 2 → ℝ, ENNReal.ofReal (mol2D ρ z) * ENNReal.ofReal (W p * ‖du (p - z)‖) := lintegral_mono hpt
      _ = ∫⁻ z : Fin 2 → ℝ, ENNReal.ofReal (mol2D ρ z) * ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal (W p * ‖du (p - z)‖) := by
          rw [lintegral_lintegral_swap hm_pz.aemeasurable]
          refine lintegral_congr fun z => lintegral_const_mul' _ _ ENNReal.ofReal_ne_top
      _ ≤ ∫⁻ z : Fin 2 → ℝ, ENNReal.ofReal (mol2D ρ z) *
            ENNReal.ofReal (7 * (H + 120 * C_con ^ 2 * τ * D ^ 2 * B_inf + 20 * C_con * τ * D * A_sup)) := by
          refine lintegral_mono fun z => mul_le_mul_of_nonneg_left ?_ bot_le
          have hm1 : Measurable (fun p => ENNReal.ofReal (W p * ((1 / 2 : ℝ) * hTauField P τ (p - z)))) :=
            ENNReal.measurable_ofReal.comp (hWm.mul (measurable_const.mul (hvh.2.1.1.comp (continuous_id.sub continuous_const)).measurable))
          have hm2 : Measurable (fun p => ENNReal.ofReal (W p * (if j = 0 then |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)| else |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|))) := by
            refine ENNReal.measurable_ofReal.comp (hWm.mul ?_)
            fin_cases j
            · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte]; exact ((hvh.1.1.1.comp (continuous_id.sub continuous_const)).mul (hder.1.2.2.2.1.comp (continuous_id.sub continuous_const))).abs.measurable
            · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte]; exact ((hvh.1.1.1.comp (continuous_id.sub continuous_const)).mul (hder.1.2.2.2.2.1.comp (continuous_id.sub continuous_const))).abs.measurable
          have hm3 : Measurable (fun p => ENNReal.ofReal (W p * (if j = 0 then |phiVert_d0 P τ (p - z)| else |phiHoriz_d1 P τ (p - z)|))) := by
            refine ENNReal.measurable_ofReal.comp (hWm.mul ?_)
            fin_cases j
            · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte]; exact (hder.1.2.2.2.2.1.comp (continuous_id.sub continuous_const)).abs.measurable
            · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte]; exact (hder.1.2.2.2.1.comp (continuous_id.sub continuous_const)).abs.measurable
          have hm12 : Measurable (fun p => ENNReal.ofReal (W p * ((1 / 2 : ℝ) * hTauField P τ (p - z))) +
              ENNReal.ofReal (W p * (if j = 0 then |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)| else |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|))) := hm1.add hm2
          calc ∫⁻ p, ENNReal.ofReal (W p * ‖du (p - z)‖)
              ≤ ∫⁻ p, ENNReal.ofReal 7 * (ENNReal.ofReal (W p * ((1 / 2 : ℝ) * hTauField P τ (p - z))) +
                  ENNReal.ofReal (W p * (if j = 0 then |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)| else |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|)) +
                  ENNReal.ofReal (W p * (if j = 0 then |phiVert_d0 P τ (p - z)| else |phiHoriz_d1 P τ (p - z)|))) := by
                refine lintegral_mono fun p => ?_
                rw [← ENNReal.ofReal_add (mul_nonneg (hWnn p) (mul_nonneg (by norm_num) (hvh.2.2.2.2.1 _).1))
                    (mul_nonneg (hWnn p) (by split_ifs <;> exact abs_nonneg _)),
                  ← ENNReal.ofReal_add (add_nonneg (mul_nonneg (hWnn p) (mul_nonneg (by norm_num) (hvh.2.2.2.2.1 _).1))
                    (mul_nonneg (hWnn p) (by split_ifs <;> exact abs_nonneg _)))
                    (mul_nonneg (hWnn p) (by split_ifs <;> exact abs_nonneg _)),
                  ← ENNReal.ofReal_mul (by norm_num : (0 : ℝ) ≤ 7)]
                exact ENNReal.ofReal_le_ofReal (by
                  have h1 := mul_le_mul_of_nonneg_left (hdu_split p z) (hWnn p); linarith only [h1])
            _ = ENNReal.ofReal 7 * ((∫⁻ p, ENNReal.ofReal (W p * ((1 / 2 : ℝ) * hTauField P τ (p - z)))) +
                  (∫⁻ p, ENNReal.ofReal (W p * (if j = 0 then |vTauField P τ (p - z) * phiHoriz_d1 P τ (p - z)| else |vTauField P τ (p - z) * phiVert_d0 P τ (p - z)|))) +
                  (∫⁻ p, ENNReal.ofReal (W p * (if j = 0 then |phiVert_d0 P τ (p - z)| else |phiHoriz_d1 P τ (p - z)|)))) := by
                rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top, lintegral_add_left hm12, lintegral_add_left hm1]
            _ ≤ ENNReal.ofReal 7 * (ENNReal.ofReal H + ENNReal.ofReal (120 * C_con ^ 2 * τ * D ^ 2 * B_inf) +
                  ENNReal.ofReal (20 * C_con * τ * D * A_sup)) :=
                mul_le_mul_of_nonneg_left (add_le_add (add_le_add (hHbd z) (hvp_bound z)) (htr_bound z)) bot_le
            _ = ENNReal.ofReal (7 * (H + 120 * C_con ^ 2 * τ * D ^ 2 * B_inf + 20 * C_con * τ * D * A_sup)) := by
                rw [← ENNReal.ofReal_add hHnn (by have := C_con_pos; positivity),
                  ← ENNReal.ofReal_add (by have := C_con_pos; positivity) (by have := C_con_pos; positivity),
                  ← ENNReal.ofReal_mul (by norm_num : (0 : ℝ) ≤ 7)]
      _ = ENNReal.ofReal (7 * (H + 120 * C_con ^ 2 * τ * D ^ 2 * B_inf + 20 * C_con * τ * D * A_sup)) := by
          rw [lintegral_mul_const' _ _ ENNReal.ofReal_ne_top,
            ← ofReal_integral_eq_lintegral_ofReal hmol_i (Eventually.of_forall (mol2D_nonneg hρ_pos)),
            integral_mol2D hρ_pos, ENNReal.ofReal_one, one_mul]
  constructor
  · intro A_1 hA1 hWL1
    refine hcombine (4 * τ ^ 2 * A_1) (by positivity) fun z => ?_
    have hstep : ∀ p, ENNReal.ofReal (W p * ((1 / 2 : ℝ) * hTauField P τ (p - z))) ≤
        ENNReal.ofReal (4 * τ ^ 2) * ENNReal.ofReal (W p) := fun p => by
      rw [← ENNReal.ofReal_mul (by positivity : (0 : ℝ) ≤ 4 * τ ^ 2)]
      exact ENNReal.ofReal_le_ofReal (by
        have hh := (hvh.2.2.2.2.1 (p - z)).2
        have h1 := mul_le_mul_of_nonneg_left (show (1 / 2 : ℝ) * hTauField P τ (p - z) ≤ 4 * τ ^ 2 by linarith only [hh]) (hWnn p)
        linarith only [h1])
    calc _ ≤ ∫⁻ p, ENNReal.ofReal (4 * τ ^ 2) * ENNReal.ofReal (W p) := lintegral_mono hstep
      _ = ENNReal.ofReal (4 * τ ^ 2) * ∫⁻ p, ENNReal.ofReal (W p) := lintegral_const_mul' _ _ ENNReal.ofReal_ne_top
      _ ≤ ENNReal.ofReal (4 * τ ^ 2) * ENNReal.ofReal A_1 := mul_le_mul_of_nonneg_left hWL1 bot_le
      _ = ENNReal.ofReal (4 * τ ^ 2 * A_1) := (ENNReal.ofReal_mul (by positivity)).symm
  · intro B_h hBh hWBh
    refine hcombine ((3 / 2 : ℝ) * C_sob * D ^ 2 * B_h) (by have := C_sob_pos; positivity) fun z => ?_
    have hstep : ∀ p, ENNReal.ofReal (W p * ((1 / 2 : ℝ) * hTauField P τ (p - z))) ≤
        ENNReal.ofReal ((1 / 2 : ℝ) * B_h) * ENNReal.ofReal (hTauField P τ (p - z)) := fun p => by
      rw [← ENNReal.ofReal_mul (by positivity : (0 : ℝ) ≤ (1 / 2 : ℝ) * B_h)]
      exact ENNReal.ofReal_le_ofReal (by
        have h1 := mul_le_mul_of_nonneg_right (hWBh p) (hvh.2.2.2.2.1 (p - z)).1
        linarith only [h1])
    calc _ ≤ ∫⁻ p, ENNReal.ofReal ((1 / 2 : ℝ) * B_h) * ENNReal.ofReal (hTauField P τ (p - z)) := lintegral_mono hstep
      _ = ENNReal.ofReal ((1 / 2 : ℝ) * B_h) * ∫⁻ p, ENNReal.ofReal (hTauField P τ (p - z)) := lintegral_const_mul' _ _ ENNReal.ofReal_ne_top
      _ = ENNReal.ofReal ((1 / 2 : ℝ) * B_h * ∫ p, hTauField P τ p) := by
          rw [← ofReal_integral_eq_lintegral_ofReal (hvh.2.2.2.2.2.2.2.1.1.comp_sub_right z)
              (Eventually.of_forall fun _ => (hvh.2.2.2.2.1 _).1),
            integral_sub_right_eq_self _ z, ← ENNReal.ofReal_mul (by positivity)]
      _ ≤ ENNReal.ofReal ((3 / 2 : ℝ) * C_sob * D ^ 2 * B_h) :=
          ENNReal.ofReal_le_ofReal (by
            have h1 := mul_le_mul_of_nonneg_left hvh.2.2.2.2.2.2.2.1.2.2 (by positivity : (0 : ℝ) ≤ (1 / 2 : ℝ) * B_h)
            linarith only [h1])

/-! ## Section 4: Overlap Cap, Convex Combination `lintegral`, and 2D FTC Supremum Majorant -/

/-- Closed axis-aligned square box `center + [-r, r]^2`. -/
def squareBox (center : Fin 2 → ℝ) (r : ℝ) : Set (Fin 2 → ℝ) :=
  {z : Fin 2 → ℝ | |z 0 - center 0| ≤ r ∧ |z 1 - center 1| ≤ r}

theorem squareBox_measurableSet (center : Fin 2 → ℝ) (r : ℝ) :
    MeasurableSet (squareBox center r) :=
  (isClosed_le ((continuous_apply 0).sub continuous_const).abs continuous_const).measurableSet.inter
    (isClosed_le ((continuous_apply 1).sub continuous_const).abs continuous_const).measurableSet

open Classical in
/-- At most `16` tiles in a packing `P` have `z ∈ squareBox q.center 1`. -/
theorem overlap_cap_squareBox {L : ℝ} (P : Packing L) (z : Fin 2 → ℝ) :
    ((P.squares.filter fun (q : UnitSquare) => z ∈ squareBox q.center 1).card : ℝ) ≤ 16 := by
  classical
  let S := P.squares.filter fun (q : UnitSquare) => z ∈ squareBox q.center 1
  have hsub : ⋃ q ∈ S, q.openRegion ⊆ Set.pi Set.univ fun i : Fin 2 => Set.Icc (z i - 2) (z i + 2) := by
    intro w hw; simp only [Set.mem_iUnion, exists_prop] at hw
    rcases hw with ⟨q, hq, hwq⟩
    have hzq : |z 0 - q.center 0| ≤ 1 ∧ |z 1 - q.center 1| ≤ 1 := (Finset.mem_filter.mp hq).2
    have hball : (w 0 - q.center 0) ^ 2 + (w 1 - q.center 1) ^ 2 < 1 / 2 := by
      have h := q.openRegion_subset_ball hwq; unfold normSq2 at h; simpa [Pi.sub_apply] using h
    have hw0 : |w 0 - q.center 0| ≤ 1 := by
      have hsq : |w 0 - q.center 0| ^ 2 ≤ 1 := by rw [sq_abs]; nlinarith only [hball, sq_nonneg (w 1 - q.center 1)]
      nlinarith only [hsq, abs_nonneg (w 0 - q.center 0)]
    have hw1 : |w 1 - q.center 1| ≤ 1 := by
      have hsq : |w 1 - q.center 1| ^ 2 ≤ 1 := by rw [sq_abs]; nlinarith only [hball, sq_nonneg (w 0 - q.center 0)]
      nlinarith only [hsq, abs_nonneg (w 1 - q.center 1)]
    intro i _
    fin_cases i
    · simp only [Fin.zero_eta, Fin.isValue, Set.mem_Icc]
      have htri : |w 0 - z 0| ≤ 2 := by
        have := abs_add_le (w 0 - q.center 0) (q.center 0 - z 0)
        rw [sub_add_sub_cancel, abs_sub_comm (q.center 0) (z 0)] at this; linarith only [this, hw0, hzq.1]
      rcases abs_le.mp htri with ⟨a1, a2⟩; exact ⟨by linarith only [a1], by linarith only [a2]⟩
    · simp only [Fin.mk_one, Fin.isValue, Set.mem_Icc]
      have htri : |w 1 - z 1| ≤ 2 := by
        have := abs_add_le (w 1 - q.center 1) (q.center 1 - z 1)
        rw [sub_add_sub_cancel, abs_sub_comm (q.center 1) (z 1)] at this; linarith only [this, hw1, hzq.2]
      rcases abs_le.mp htri with ⟨a1, a2⟩; exact ⟨by linarith only [a1], by linarith only [a2]⟩
  have hdisj : (S : Set UnitSquare).PairwiseDisjoint UnitSquare.openRegion :=
    P.pairwiseDisjoint.subset fun q hq => (Finset.mem_filter.mp hq).1
  have hmeas_sum : volume (⋃ q ∈ S, q.openRegion) = (S.card : ℝ≥0∞) := by
    rw [measure_biUnion_finset hdisj fun q _ => q.openRegion_measurableSet]
    simp [UnitSquare.volume_openRegion]
  have hbox_vol : volume (Set.pi Set.univ fun i : Fin 2 => Set.Icc (z i - 2) (z i + 2)) = ENNReal.ofReal 16 := by
    rw [MeasureTheory.volume_pi_pi, Fin.prod_univ_two, Real.volume_Icc, Real.volume_Icc,
      ← ENNReal.ofReal_mul (by linarith)]
    congr 1; ring
  have hle : (S.card : ℝ≥0∞) ≤ ENNReal.ofReal 16 := by
    rw [← hmeas_sum, ← hbox_vol]; exact measure_mono hsub
  have hto := ENNReal.toReal_mono ENNReal.ofReal_ne_top hle
  simpa [ENNReal.toReal_natCast, ENNReal.toReal_ofReal (by norm_num : (0 : ℝ) ≤ 16)] using hto

/-- Measurable `lintegral` convex-combination bound on any rotated unit square `q`:
for any measurable `F : (Fin 2 → ℝ) → ℝ≥0∞`,
`∫⁻ x in q.openRegion, ∫⁻ y in q.openRegion, ∫⁻ s in Icc 0 1, F ((1 - s) • y + s • x) ≤ 4 * ∫⁻ z in q.openRegion, F z`. -/
theorem setLIntegral_openRegion_convex_combo_le (q : UnitSquare) {F : (Fin 2 → ℝ) → ℝ≥0∞}
    (hFm : Measurable F) :
    ∫⁻ x in q.openRegion, ∫⁻ y in q.openRegion, ∫⁻ s in Set.Icc (0 : ℝ) 1, F ((1 - s) • y + s • x) ≤
      4 * ∫⁻ z in q.openRegion, F z := by
  have hQm := q.openRegion_measurableSet
  have hQ_conv : Convex ℝ q.openRegion := by
    have hpre : q.openRegion = (rigidEquiv q.center q.angle) '' stdOpenSquare := by
      rw [← q.preimage_openRegion, MeasurableEquiv.image_preimage]
    rw [hpre]
    intro a ha b hb t1 t2 ht1 ht2 hsum
    rcases ha with ⟨u, hu, rfl⟩; rcases hb with ⟨v, hv, rfl⟩
    refine ⟨t1 • u + t2 • v, ?_, ?_⟩
    · intro i _
      have hui : -(1 / 2 : ℝ) < u i ∧ u i < 1 / 2 := hu i (Set.mem_univ i)
      have hvi : -(1 / 2 : ℝ) < v i ∧ v i < 1 / 2 := hv i (Set.mem_univ i)
      simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul, Set.mem_Ioo]
      rcases eq_or_lt_of_le ht1 with rfl | ht1p
      · rw [zero_add] at hsum; rw [zero_mul, zero_add, hsum, one_mul]; exact hvi
      · exact ⟨by nlinarith only [hui.1, hvi.1, ht1p, ht2, hsum], by nlinarith only [hui.2, hvi.2, ht1p, ht2, hsum]⟩
    · ext i; fin_cases i
      · simp [Fin.zero_eta, Fin.isValue, rigidEquiv_apply, vec2]
        linear_combination q.center 0 * (by linarith only [hsum] : 1 - (t1 + t2) = 0)
      · simp [Fin.mk_one, Fin.isValue, rigidEquiv_apply, vec2]
        linear_combination q.center 1 * (by linarith only [hsum] : 1 - (t1 + t2) = 0)
  have hscale_le : ∀ (t : ℝ), 1 / 2 ≤ t → t ≤ 1 → ∀ x ∈ q.openRegion,
      ∫⁻ y in q.openRegion, F (t • y + (1 - t) • x) ≤ 4 * ∫⁻ z in q.openRegion, F z := fun t ht0 ht1 x hx => by
    have ht_pos : 0 < t := by linarith only [ht0]
    let shift : Fin 2 → ℝ := (1 - t) • x
    let g : (Fin 2 → ℝ) → ℝ≥0∞ := (q.openRegion.indicator F)
    have hgm : Measurable g := hFm.indicator hQm
    have hsub_img : (fun y => t • y + shift) '' q.openRegion ⊆ q.openRegion := by
      rintro _ ⟨y, hy, rfl⟩; exact hQ_conv hy hx ht_pos.le (by linarith only [ht1]) (by ring)
    have hle1 : ∫⁻ y in q.openRegion, F (t • y + shift) ≤ ∫⁻ y : Fin 2 → ℝ, g (t • y + shift) := by
      calc ∫⁻ y in q.openRegion, F (t • y + shift)
          = ∫⁻ y in q.openRegion, g (t • y + shift) :=
            setLIntegral_congr_fun hQm fun y hy => (Set.indicator_of_mem (hsub_img ⟨y, hy, rfl⟩) F).symm
        _ ≤ ∫⁻ y : Fin 2 → ℝ, g (t • y + shift) := setLIntegral_le_lintegral _ _
    have hchg : ∫⁻ y : Fin 2 → ℝ, g (t • y + shift) =
        ENNReal.ofReal (1 / t ^ 2) * ∫⁻ z : Fin 2 → ℝ, g z := by
      have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
        continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
      have haff_c : Continuous (fun q : ℝ × ℝ => vec2 (t * q.1 + shift 0) (t * q.2 + shift 1)) :=
        continuous_pi fun i => by
          fin_cases i
          · exact ((continuous_const (y := t)).mul continuous_fst).add continuous_const
          · exact ((continuous_const (y := t)).mul continuous_snd).add continuous_const
      have h1m : Measurable (fun q : ℝ × ℝ => g (vec2 (t * q.1 + shift 0) (t * q.2 + shift 1))) := hgm.comp haff_c.measurable
      have h2m : Measurable (fun q : ℝ × ℝ => g (vec2 q.1 q.2)) := hgm.comp hvec_c.measurable
      have h1 : ∫⁻ y : Fin 2 → ℝ, g (t • y + shift) = ∫⁻ q : ℝ × ℝ, g (vec2 (t * q.1 + shift 0) (t * q.2 + shift 1)) := by
        rw [← fin2EquivProd_measurePreserving.lintegral_comp h1m]
        refine lintegral_congr fun y => ?_; congr 1; ext i; fin_cases i <;> rfl
      have h2 : ∫⁻ z : Fin 2 → ℝ, g z = ∫⁻ q : ℝ × ℝ, g (vec2 q.1 q.2) := by
        rw [← fin2EquivProd_measurePreserving.lintegral_comp h2m]
        refine lintegral_congr fun z => ?_; rw [vec2_fin2EquivProd]
      rw [h1, h2, Measure.volume_eq_prod,
        lintegral_prod (f := fun q : ℝ × ℝ => g (vec2 (t * q.1 + shift 0) (t * q.2 + shift 1))) h1m.aemeasurable,
        lintegral_prod (f := fun q : ℝ × ℝ => g (vec2 q.1 q.2)) h2m.aemeasurable]
      have hmul_1d : ∀ (φ : ℝ → ℝ≥0∞), Measurable φ →
          ∫⁻ u : ℝ, φ (t * u) = ENNReal.ofReal (1 / t) * ∫⁻ u : ℝ, φ u := fun φ hφm => by
        have h := lintegral_map hφm (measurable_const_mul t) (μ := volume)
        rw [Real.map_volume_mul_left ht_pos.ne', lintegral_smul_measure, smul_eq_mul,
          abs_of_pos (inv_pos.mpr ht_pos), ← one_div] at h
        exact h.symm
      have hinner : ∀ x0 : ℝ, ∫⁻ y0 : ℝ, g (vec2 (t * x0 + shift 0) (t * y0 + shift 1)) =
          ENNReal.ofReal (1 / t) * ∫⁻ y1 : ℝ, g (vec2 (t * x0 + shift 0) y1) := fun x0 => by
        have hmφ : Measurable (fun u : ℝ => g (vec2 (t * x0 + shift 0) (u + shift 1))) :=
          hgm.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id.add continuous_const).measurable
        rw [hmul_1d (fun u => g (vec2 (t * x0 + shift 0) (u + shift 1))) hmφ,
          lintegral_add_right_eq_self (fun u => g (vec2 (t * x0 + shift 0) u)) (shift 1)]
      simp_rw [hinner]
      have h_out_c : Continuous (fun p : ℝ × ℝ => vec2 (p.1 + shift 0) p.2) :=
        continuous_pi fun i => by fin_cases i; exact continuous_fst.add continuous_const; exact continuous_snd
      have hm_out : Measurable (fun u : ℝ => ∫⁻ y1 : ℝ, g (vec2 (u + shift 0) y1)) :=
        Measurable.lintegral_prod_right' (hgm.comp h_out_c.measurable)
      rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top,
        hmul_1d (fun u => ∫⁻ y1 : ℝ, g (vec2 (u + shift 0) y1)) hm_out,
        lintegral_add_right_eq_self (fun u => ∫⁻ y1 : ℝ, g (vec2 u y1)) (shift 0),
        ← mul_assoc, ← ENNReal.ofReal_mul (by positivity)]
      congr 2; field_simp [ht_pos.ne']
    have h4 : ENNReal.ofReal (1 / t ^ 2) ≤ 4 := by
      rw [show (4 : ℝ≥0∞) = ENNReal.ofReal 4 by norm_num]
      exact ENNReal.ofReal_le_ofReal (by rw [div_le_iff₀ (pow_pos ht_pos 2)]; nlinarith only [ht0])
    calc ∫⁻ y in q.openRegion, F (t • y + shift)
        ≤ ENNReal.ofReal (1 / t ^ 2) * ∫⁻ z : Fin 2 → ℝ, g z := hle1.trans_eq hchg
      _ = ENNReal.ofReal (1 / t ^ 2) * ∫⁻ z in q.openRegion, F z := by rw [lintegral_indicator hQm]
      _ ≤ 4 * ∫⁻ z in q.openRegion, F z := mul_le_mul_of_nonneg_right h4 bot_le
  have hslice_s : ∀ s ∈ Set.Icc (0 : ℝ) 1,
      ∫⁻ x in q.openRegion, ∫⁻ y in q.openRegion, F ((1 - s) • y + s • x) ≤ 4 * ∫⁻ z in q.openRegion, F z := fun s hs => by
    by_cases hhalf : s ≤ 1 / 2
    · calc ∫⁻ x in q.openRegion, ∫⁻ y in q.openRegion, F ((1 - s) • y + s • x)
          ≤ ∫⁻ _x in q.openRegion, (4 * ∫⁻ z in q.openRegion, F z) :=
            setLIntegral_mono' hQm fun x hx => by
              have := hscale_le (1 - s) (by linarith only [hhalf]) (by linarith only [hs.1]) x hx
              simpa [sub_sub_cancel] using this
        _ = 4 * ∫⁻ z in q.openRegion, F z := by rw [setLIntegral_const, q.volume_openRegion, mul_one]
    · push Not at hhalf
      have hm_xy : Measurable (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => F ((1 - s) • p.2 + s • p.1)) :=
        hFm.comp (((continuous_const (y := 1 - s)).smul continuous_snd).add ((continuous_const (y := s)).smul continuous_fst)).measurable
      rw [lintegral_lintegral_swap hm_xy.aemeasurable]
      calc ∫⁻ y in q.openRegion, ∫⁻ x in q.openRegion, F ((1 - s) • y + s • x)
          ≤ ∫⁻ _y in q.openRegion, (4 * ∫⁻ z in q.openRegion, F z) :=
            setLIntegral_mono' hQm fun y hy => by
              have := hscale_le s hhalf.le hs.2 y hy
              simpa [add_comm] using this
        _ = 4 * ∫⁻ z in q.openRegion, F z := by rw [setLIntegral_const, q.volume_openRegion, mul_one]
  have hm_3a : Measurable (fun p : (Fin 2 → ℝ) × ((Fin 2 → ℝ) × ℝ) => F ((1 - p.2.2) • p.2.1 + p.2.2 • p.1)) :=
    hFm.comp (((continuous_const.sub continuous_snd.snd).smul continuous_snd.fst).add (continuous_snd.snd.smul continuous_fst)).measurable
  have hm_ys : ∀ x, Measurable (fun p : (Fin 2 → ℝ) × ℝ => F ((1 - p.2) • p.1 + p.2 • x)) := fun x =>
    hFm.comp (((continuous_const.sub continuous_snd).smul continuous_fst).add (continuous_snd.smul continuous_const)).measurable
  have hm_xs : Measurable (fun p : (Fin 2 → ℝ) × ℝ => ∫⁻ y in q.openRegion, F ((1 - p.2) • y + p.2 • p.1)) :=
    Measurable.lintegral_prod_right' (hFm.comp (((continuous_const.sub continuous_fst.snd).smul continuous_snd).add
      (continuous_fst.snd.smul continuous_fst.fst)).measurable)
  calc ∫⁻ x in q.openRegion, ∫⁻ y in q.openRegion, ∫⁻ s in Set.Icc (0 : ℝ) 1, F ((1 - s) • y + s • x)
      = ∫⁻ x in q.openRegion, ∫⁻ s in Set.Icc (0 : ℝ) 1, ∫⁻ y in q.openRegion, F ((1 - s) • y + s • x) :=
        setLIntegral_congr_fun hQm fun x _ => lintegral_lintegral_swap (hm_ys x).aemeasurable
    _ = ∫⁻ s in Set.Icc (0 : ℝ) 1, ∫⁻ x in q.openRegion, ∫⁻ y in q.openRegion, F ((1 - s) • y + s • x) :=
        lintegral_lintegral_swap hm_xs.aemeasurable
    _ ≤ ∫⁻ _s in Set.Icc (0 : ℝ) 1, (4 * ∫⁻ z in q.openRegion, F z) := setLIntegral_mono' measurableSet_Icc hslice_s
    _ = 4 * ∫⁻ z in q.openRegion, F z := by
        rw [setLIntegral_const, Real.volume_Icc, sub_zero, ENNReal.ofReal_one, mul_one]

/-- 2D fundamental-theorem local supremum majorant for a compactly supported `C²` function `f`
with partial derivatives `f0`, `f1`, `f01`, `f10`: builds an explicit measurable majorant `W ≥ 0`
dominating `|f w|` on `w ∈ squareBox z 2`, together with `L∞`, `L¹`, and both 1D slice-supremum
bounds `supX`, `supY`. -/
theorem ftc2D_sup_majorant {f f0 f1 f01 f10 : (Fin 2 → ℝ) → ℝ} {M_inf R_supp : ℝ}
    (hMinf : 0 ≤ M_inf) (hR : 0 < R_supp)
    (hfc : Continuous f) (hf0c : Continuous f0) (hf1c : Continuous f1)
    (hf01c : Continuous f01) (hf10c : Continuous f10)
    (hfbd : ∀ x, |f x| ≤ M_inf)
    (hfsupp : ∀ x, x ∉ symBox R_supp → f x = 0)
    (hf0supp : ∀ x, x ∉ symBox R_supp → f0 x = 0)
    (hf1supp : ∀ x, x ∉ symBox R_supp → f1 x = 0)
    (hd0 : ∀ x, HasDerivAt (fun s : ℝ => f (x + s • stdBasis2 0)) (f0 x) 0)
    (hd1 : ∀ x, HasDerivAt (fun s : ℝ => f (x + s • stdBasis2 1)) (f1 x) 0)
    (hd01 : ∀ x, HasDerivAt (fun s : ℝ => f0 (x + s • stdBasis2 1)) (f01 x) 0)
    (hd10 : ∀ x, HasDerivAt (fun s : ℝ => f1 (x + s • stdBasis2 0)) (f10 x) 0)
    (hf_int : Integrable f volume) (hf0_int : Integrable f0 volume)
    (hf1_int : Integrable f1 volume) (hf01_int : Integrable f01 volume) (hf10_int : Integrable f10 volume) :
    ∃ (W : (Fin 2 → ℝ) → ℝ) (supX supY : ℝ → ℝ),
      Measurable W ∧ (∀ z, 0 ≤ W z) ∧ (∀ z, W z ≤ M_inf) ∧
      (∀ z w, w ∈ squareBox z 2 → |f w| ≤ W z) ∧
      (∫⁻ z, ENNReal.ofReal (W z) ≤ ENNReal.ofReal ((∫ x, |f x|) + 4 * (∫ x, |f0 x|) + 4 * (∫ x, |f1 x|) + 16 * (∫ x, |f01 x|))) ∧
      (∀ x, 0 ≤ supX x) ∧ (∀ y, 0 ≤ supY y) ∧
      Integrable supX volume ∧ Integrable supY volume ∧
      (∀ x y, W (vec2 x y) ≤ supX x ∧ W (vec2 x y) ≤ supY y) ∧
      (∫ x, supX x ≤ (∫ z, |f1 z|) + 4 * (∫ z, |f01 z|)) ∧
      (∫ y, supY y ≤ (∫ z, |f0 z|) + 4 * (∫ z, |f10 z|)) := by
  have hshift_line : ∀ (g dg : (Fin 2 → ℝ) → ℝ) (a : Fin 2),
      (∀ x, HasDerivAt (fun s : ℝ => g (x + s • stdBasis2 a)) (dg x) 0) →
      ∀ (x : Fin 2 → ℝ) (t : ℝ), HasDerivAt (fun s : ℝ => g (if a = 0 then vec2 s (x 1) else vec2 (x 0) s))
        (dg (if a = 0 then vec2 t (x 1) else vec2 (x 0) t)) t := fun g dg a hd x t => by
    let p : Fin 2 → ℝ := if a = 0 then vec2 t (x 1) else vec2 (x 0) t
    have h0 : HasDerivAt (fun s : ℝ => g (p + s • stdBasis2 a)) (dg p) (t - t) := by
      simpa only [sub_self] using hd p
    have hg : HasDerivAt (fun s : ℝ => s - t) 1 t := by simpa using (hasDerivAt_id' t).sub_const t
    have hc := HasDerivAt.comp (h := fun s : ℝ => s - t) t h0 hg
    change HasDerivAt (fun s : ℝ => g (p + (s - t) • stdBasis2 a)) _ t at hc
    have hfn : (fun s : ℝ => g (p + (s - t) • stdBasis2 a)) =
        fun s => g (if a = 0 then vec2 s (x 1) else vec2 (x 0) s) := funext fun s => by
      congr 1; fin_cases a <;> ext i <;> fin_cases i <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, p, vec2, stdBasis2]
    rw [hfn] at hc; exact hc.congr_deriv (mul_one _)
  -- 1D FTC difference bound on any interval `[a, b]`
  have hftc_diff : ∀ (g dg : ℝ → ℝ) (a b A B : ℝ), Continuous g → Continuous dg →
      (∀ t, HasDerivAt g (dg t) t) → a ∈ Set.Icc A B → b ∈ Set.Icc A B →
      |g b - g a| ≤ ∫ t in Set.Icc A B, |dg t| := fun g dg a b A B _ hdgc hd ha hb => by
    rw [← intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => hd t) (hdgc.intervalIntegrable a b)]
    have h1 := abs_intervalIntegral_le_of_abs_le (hdgc.intervalIntegrable a b) (hdgc.abs.intervalIntegrable a b) fun _ _ => le_rfl
    have hab_le : A ≤ B := ha.1.trans ha.2
    rcases le_total a b with hle | hle
    · rw [intervalIntegral.integral_of_le hle, ← integral_Icc_eq_integral_Ioc]
      rw [intervalIntegral.integral_of_le hle, intervalIntegral.integral_of_le hle,
        ← integral_Icc_eq_integral_Ioc, ← integral_Icc_eq_integral_Ioc,
        abs_of_nonneg (setIntegral_nonneg measurableSet_Icc fun _ _ => abs_nonneg _)] at h1
      exact h1.trans (setIntegral_mono_set hdgc.abs.integrableOn_Icc (Eventually.of_forall fun _ => abs_nonneg _)
        (Eventually.of_forall fun t ht => ⟨ha.1.trans ht.1, ht.2.trans hb.2⟩))
    · rw [intervalIntegral.integral_of_ge hle, abs_neg, ← integral_Icc_eq_integral_Ioc]
      rw [intervalIntegral.integral_of_ge hle, intervalIntegral.integral_of_ge hle, abs_neg, abs_neg,
        ← integral_Icc_eq_integral_Ioc, ← integral_Icc_eq_integral_Ioc,
        abs_of_nonneg (setIntegral_nonneg measurableSet_Icc fun _ _ => abs_nonneg _)] at h1
      exact h1.trans (setIntegral_mono_set hdgc.abs.integrableOn_Icc (Eventually.of_forall fun _ => abs_nonneg _)
        (Eventually.of_forall fun t ht => ⟨hb.1.trans ht.1, ht.2.trans ha.2⟩))
  -- 1D FTC vanishing-at-infinity bound for compactly supported `g`
  have hftc_ray : ∀ (g dg : ℝ → ℝ) (R : ℝ), 0 < R → Continuous g → Continuous dg →
      (∀ t, HasDerivAt g (dg t) t) → (∀ t, R < |t| → g t = 0) →
      Integrable (fun t => |dg t|) volume → ∀ t, |g t| ≤ ∫ s : ℝ, |dg s| := fun g dg R hR' hgc hdgc hd hsupp hi t => by
    let B := max (|t| + 1) (R + 1)
    have hgt : R < |B| := by dsimp only [B]; rw [abs_of_pos (by positivity)]; linarith only [le_max_right (|t| + 1) (R + 1)]
    have hgB : g B = 0 := hsupp B hgt
    have hdiff := hftc_diff g dg B t (-B) B hgc hdgc hd ⟨by dsimp only [B]; linarith only [le_max_right (|t| + 1) (R + 1), hR'], le_rfl⟩
      ⟨by dsimp only [B]; linarith only [neg_le_abs t, le_max_left (|t| + 1) (R + 1)],
       by dsimp only [B]; linarith only [le_abs_self t, le_max_left (|t| + 1) (R + 1)]⟩
    rw [hgB, sub_zero] at hdiff
    exact hdiff.trans (setIntegral_le_integral hi (Eventually.of_forall fun _ => abs_nonneg _))
  -- Define the explicit `L¹` local-box majorant `L1_box z` and slice majorants `supX`, `supY`
  let K2 : Set (Fin 2 → ℝ) := Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-2 : ℝ) 2
  have hK2_m : MeasurableSet K2 := MeasurableSet.univ_pi fun _ => measurableSet_Icc
  have hK2_vol : volume K2 = ENNReal.ofReal 16 := by
    dsimp only [K2]; rw [MeasureTheory.volume_pi_pi, Fin.prod_univ_two, Real.volume_Icc, ← ENNReal.ofReal_mul (by norm_num)]; norm_num
  let boxAvg : ((Fin 2 → ℝ) → ℝ) → (Fin 2 → ℝ) → ℝ := fun g z => ∫ u in K2, |g (z + u)|
  have hboxAvg_props : ∀ (g : (Fin 2 → ℝ) → ℝ), Continuous g → Integrable g volume →
      Measurable (boxAvg g) ∧ (∀ z, 0 ≤ boxAvg g z) ∧
      Integrable (boxAvg g) volume ∧ ∫ z, boxAvg g z = 16 * ∫ x, |g x| := fun g hgc hgi => by
    have hprod : Integrable (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => |g (p.1 + p.2)|) (volume.prod (volume.restrict K2)) := by
      have hm : Measurable (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => |g (p.1 + p.2)|) :=
        (hgc.abs.comp (continuous_fst.add continuous_snd)).measurable
      refine ⟨hm.aestronglyMeasurable, ?_⟩
      have hlin : ∫⁻ p : (Fin 2 → ℝ) × (Fin 2 → ℝ), ENNReal.ofReal |g (p.1 + p.2)| ∂(volume.prod (volume.restrict K2)) =
          ENNReal.ofReal 16 * ∫⁻ x, ENNReal.ofReal |g x| := by
        rw [lintegral_prod_symm (f := fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => ENNReal.ofReal |g (p.1 + p.2)|)
          (ENNReal.measurable_ofReal.comp hm).aemeasurable]
        have htr : ∀ u : Fin 2 → ℝ, ∫⁻ z, ENNReal.ofReal |g (z + u)| = ∫⁻ x, ENNReal.ofReal |g x| := fun u =>
          lintegral_add_right_eq_self (fun x => ENNReal.ofReal |g x|) u
        simp_rw [htr]; rw [setLIntegral_const, hK2_vol, mul_comm]
      have hfin : ∫⁻ x, ENNReal.ofReal |g x| < ⊤ := by
        simpa [HasFiniteIntegral, Real.eNorm_eq_ofReal_abs, abs_abs] using hgi.abs.hasFiniteIntegral
      have hlt : ∫⁻ p : (Fin 2 → ℝ) × (Fin 2 → ℝ), ENNReal.ofReal |g (p.1 + p.2)| ∂(volume.prod (volume.restrict K2)) < ⊤ := by
        rw [hlin]; exact ENNReal.mul_lt_top ENNReal.ofReal_lt_top hfin
      simpa [HasFiniteIntegral, Real.eNorm_eq_ofReal_abs, abs_abs] using hlt
    have hsm2 : StronglyMeasurable (Function.uncurry fun z u : Fin 2 → ℝ => |g (z + u)|) :=
      (hgc.abs.comp (continuous_fst.add continuous_snd)).stronglyMeasurable
    have hsm : StronglyMeasurable (boxAvg g) := hsm2.integral_prod_right
    refine ⟨hsm.measurable, fun z => setIntegral_nonneg hK2_m fun _ _ => abs_nonneg _, hprod.integral_prod_left, ?_⟩
    rw [integral_integral_swap hprod]
    simp_rw [integral_add_right_eq_self (fun x => |g x|) _]
    rw [setIntegral_const, Measure.real, hK2_vol, ENNReal.toReal_ofReal (by norm_num), smul_eq_mul]
  let L1_box : (Fin 2 → ℝ) → ℝ := fun z =>
    (1 / 16 : ℝ) * boxAvg f z + (1 / 4 : ℝ) * boxAvg f0 z + (1 / 4 : ℝ) * boxAvg f1 z + boxAvg f01 z
  have hL1_m : Measurable L1_box :=
    ((((hboxAvg_props f hfc hf_int).1.const_mul _).add ((hboxAvg_props f0 hf0c hf0_int).1.const_mul _)).add
      ((hboxAvg_props f1 hf1c hf1_int).1.const_mul _)).add (hboxAvg_props f01 hf01c hf01_int).1
  have hL1_int : Integrable L1_box volume :=
    ((((hboxAvg_props f hfc hf_int).2.2.1.const_mul _).add ((hboxAvg_props f0 hf0c hf0_int).2.2.1.const_mul _)).add
      ((hboxAvg_props f1 hf1c hf1_int).2.2.1.const_mul _)).add (hboxAvg_props f01 hf01c hf01_int).2.2.1
  have hL1_val : ∫ z, L1_box z = (∫ x, |f x|) + 4 * (∫ x, |f0 x|) + 4 * (∫ x, |f1 x|) + 16 * (∫ x, |f01 x|) := by
    have i0 := (hboxAvg_props f hfc hf_int).2.2.1.const_mul (1 / 16 : ℝ)
    have i1 := (hboxAvg_props f0 hf0c hf0_int).2.2.1.const_mul (1 / 4 : ℝ)
    have i2 := (hboxAvg_props f1 hf1c hf1_int).2.2.1.const_mul (1 / 4 : ℝ)
    have i3 := (hboxAvg_props f01 hf01c hf01_int).2.2.1
    have i01 : Integrable (fun z => (1 / 16 : ℝ) * boxAvg f z + (1 / 4 : ℝ) * boxAvg f0 z) volume := i0.add i1
    have i012 : Integrable (fun z => (1 / 16 : ℝ) * boxAvg f z + (1 / 4 : ℝ) * boxAvg f0 z + (1 / 4 : ℝ) * boxAvg f1 z) volume := i01.add i2
    dsimp only [L1_box]
    rw [integral_add i012 i3, integral_add i01 i2, integral_add i0 i1,
      integral_const_mul, integral_const_mul, integral_const_mul,
      (hboxAvg_props f hfc hf_int).2.2.2, (hboxAvg_props f0 hf0c hf0_int).2.2.2,
      (hboxAvg_props f1 hf1c hf1_int).2.2.2, (hboxAvg_props f01 hf01c hf01_int).2.2.2]
    ring
  -- Pointwise domination `w ∈ squareBox z 2 → |f w| ≤ L1_box z`
  have hf_le_L1 : ∀ z w, w ∈ squareBox z 2 → |f w| ≤ L1_box z := fun z w hw => by
    have hw0 : w 0 ∈ Set.Icc (z 0 - 2) (z 0 + 2) := by rcases abs_le.mp hw.1 with ⟨a, b⟩; exact ⟨by linarith, by linarith⟩
    have hw1 : w 1 ∈ Set.Icc (z 1 - 2) (z 1 + 2) := by rcases abs_le.mp hw.2 with ⟨a, b⟩; exact ⟨by linarith, by linarith⟩
    -- For every `w' ∈ [z 0 - 2, z 0 + 2] × [z 1 - 2, z 1 + 2]`:
    have hpt_w' : ∀ u ∈ K2,
        |f w| ≤ |f (z + u)| +
          (∫ s in Set.Icc (z 0 - 2) (z 0 + 2), |f0 (vec2 s (z 1 + u 1))|) +
          (∫ t in Set.Icc (z 1 - 2) (z 1 + 2), |f1 (vec2 (z 0 + u 0) t)|) +
          (∫ s in Set.Icc (z 0 - 2) (z 0 + 2), ∫ t in Set.Icc (z 1 - 2) (z 1 + 2), |f01 (vec2 s t)|) := fun u hu => by
      have hu0 : z 0 + u 0 ∈ Set.Icc (z 0 - 2) (z 0 + 2) := by have := hu 0 (Set.mem_univ 0); exact ⟨by linarith [this.1], by linarith [this.2]⟩
      have hu1 : z 1 + u 1 ∈ Set.Icc (z 1 - 2) (z 1 + 2) := by have := hu 1 (Set.mem_univ 1); exact ⟨by linarith [this.1], by linarith [this.2]⟩
      have h1 : |f w - f (vec2 (z 0 + u 0) (w 1))| ≤ ∫ s in Set.Icc (z 0 - 2) (z 0 + 2), |f0 (vec2 s (w 1))| := by
        have h := hftc_diff (fun s => f (vec2 s (w 1))) (fun s => f0 (vec2 s (w 1))) (z 0 + u 0) (w 0) (z 0 - 2) (z 0 + 2)
          (hfc.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
          (hf0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
          (fun t => by simpa using hshift_line f f0 0 hd0 (vec2 0 (w 1)) t) hu0 hw0
        have hw_eq : vec2 (w 0) (w 1) = w := by ext i; fin_cases i <;> rfl
        rwa [hw_eq] at h
      have h2 : |f (vec2 (z 0 + u 0) (w 1)) - f (z + u)| ≤ ∫ t in Set.Icc (z 1 - 2) (z 1 + 2), |f1 (vec2 (z 0 + u 0) t)| := by
        have h := hftc_diff (fun t => f (vec2 (z 0 + u 0) t)) (fun t => f1 (vec2 (z 0 + u 0) t)) (z 1 + u 1) (w 1) (z 1 - 2) (z 1 + 2)
          (hfc.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
          (hf1c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
          (fun t => by simpa using hshift_line f f1 1 hd1 (vec2 (z 0 + u 0) 0) t) hu1 hw1
        have hzu : vec2 (z 0 + u 0) (z 1 + u 1) = z + u := by ext i; fin_cases i <;> rfl
        rwa [hzu] at h
      have h3 : ∀ s ∈ Set.Icc (z 0 - 2) (z 0 + 2),
          |f0 (vec2 s (w 1))| ≤ |f0 (vec2 s (z 1 + u 1))| + ∫ t in Set.Icc (z 1 - 2) (z 1 + 2), |f01 (vec2 s t)| := fun s _ => by
        have hd := hftc_diff (fun t => f0 (vec2 s t)) (fun t => f01 (vec2 s t)) (z 1 + u 1) (w 1) (z 1 - 2) (z 1 + 2)
          (hf0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
          (hf01c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
          (fun t => by simpa using hshift_line f0 f01 1 hd01 (vec2 s 0) t) hu1 hw1
        have htri := abs_add_le (f0 (vec2 s (w 1)) - f0 (vec2 s (z 1 + u 1))) (f0 (vec2 s (z 1 + u 1)))
        rw [sub_add_cancel] at htri; linarith only [htri, hd]
      have h1' : ∫ s in Set.Icc (z 0 - 2) (z 0 + 2), |f0 (vec2 s (w 1))| ≤
          (∫ s in Set.Icc (z 0 - 2) (z 0 + 2), |f0 (vec2 s (z 1 + u 1))|) +
          (∫ s in Set.Icc (z 0 - 2) (z 0 + 2), ∫ t in Set.Icc (z 1 - 2) (z 1 + 2), |f01 (vec2 s t)|) := by
        have hi_L : IntegrableOn (fun s => |f0 (vec2 s (w 1))|) (Set.Icc (z 0 - 2) (z 0 + 2)) volume :=
          (hf0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const)).abs.integrableOn_Icc
        have hi_R1 : IntegrableOn (fun s => |f0 (vec2 s (z 1 + u 1))|) (Set.Icc (z 0 - 2) (z 0 + 2)) volume :=
          (hf0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const)).abs.integrableOn_Icc
        have hprod01 : Integrable (fun q : ℝ × ℝ => |f01 (vec2 q.1 q.2)|)
            ((volume.restrict (Set.Icc (z 0 - 2) (z 0 + 2))).prod (volume.restrict (Set.Icc (z 1 - 2) (z 1 + 2)))) := by
          rw [Measure.prod_restrict]
          exact ((hf01c.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd)).abs).continuousOn.integrableOn_compact
            (isCompact_Icc.prod isCompact_Icc)
        rw [← integral_add hi_R1 hprod01.integral_prod_left]
        exact setIntegral_mono_on hi_L (hi_R1.add hprod01.integral_prod_left) measurableSet_Icc h3
      have htri1 := abs_add_le (f w - f (vec2 (z 0 + u 0) (w 1))) (f (vec2 (z 0 + u 0) (w 1)))
      have htri2 := abs_add_le (f (vec2 (z 0 + u 0) (w 1)) - f (z + u)) (f (z + u))
      rw [sub_add_cancel] at htri1 htri2
      linarith only [htri1, htri2, h1, h1', h2]
    -- Integrate `hpt_w'` over `(u0, u1) ∈ [-2, 2] × [-2, 2]` (measure `16`)
    have hshift_Icc : ∀ (a : ℝ) (g : ℝ → ℝ),
        ∫ s in Set.Icc (a - 2) (a + 2), g s = ∫ u in Set.Icc (-2 : ℝ) 2, g (a + u) := fun a g => by
      rw [integral_Icc_eq_integral_Ioc, integral_Icc_eq_integral_Ioc,
        ← intervalIntegral.integral_of_le (by linarith : a - 2 ≤ a + 2),
        ← intervalIntegral.integral_of_le (by norm_num : (-2 : ℝ) ≤ 2)]
      have h := intervalIntegral.integral_comp_add_left g a (a := (-2 : ℝ)) (b := 2)
      rw [show a + (-2 : ℝ) = a - 2 by ring] at h; exact h.symm
    have hboxAvg_iter : ∀ (g : (Fin 2 → ℝ) → ℝ), Continuous g →
        boxAvg g z = ∫ u0 in Set.Icc (-2 : ℝ) 2, ∫ u1 in Set.Icc (-2 : ℝ) 2, |g (vec2 (z 0 + u0) (z 1 + u1))| := fun g hgc => by
      have hpreK : fin2EquivProd ⁻¹' (Set.Icc (-2 : ℝ) 2 ×ˢ Set.Icc (-2 : ℝ) 2) = K2 := by
        ext u; simp only [Set.mem_preimage, Set.mem_prod, K2, Set.mem_univ_pi, fin2EquivProd]
        exact ⟨fun ⟨a, b⟩ i => by fin_cases i; exact a; exact b, fun h => ⟨h 0, h 1⟩⟩
      have heq : ∫ x in fin2EquivProd ⁻¹' (Set.Icc (-2 : ℝ) 2 ×ˢ Set.Icc (-2 : ℝ) 2), |g (z + x)| =
          ∫ x in fin2EquivProd ⁻¹' (Set.Icc (-2 : ℝ) 2 ×ˢ Set.Icc (-2 : ℝ) 2), |g (vec2 (z 0 + (fin2EquivProd x).1) (z 1 + (fin2EquivProd x).2))| :=
        setIntegral_congr_fun (hpreK ▸ hK2_m) fun x _ => by congr 2; ext i; fin_cases i <;> rfl
      dsimp only [boxAvg]
      rw [← hpreK, heq, fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
        (fun q : ℝ × ℝ => |g (vec2 (z 0 + q.1) (z 1 + q.2))|) (Set.Icc (-2 : ℝ) 2 ×ˢ Set.Icc (-2 : ℝ) 2),
        Measure.volume_eq_prod, ← Measure.prod_restrict]
      have hci : Integrable (fun q : ℝ × ℝ => |g (vec2 (z 0 + q.1) (z 1 + q.2))|)
          ((volume.restrict (Set.Icc (-2 : ℝ) 2)).prod (volume.restrict (Set.Icc (-2 : ℝ) 2))) := by
        rw [Measure.prod_restrict]
        exact ((hgc.comp (continuous_pi fun i => by fin_cases i; exact continuous_const.add continuous_fst; exact continuous_const.add continuous_snd)).abs).continuousOn.integrableOn_compact
          (isCompact_Icc.prod isCompact_Icc)
      exact integral_prod _ hci
    have hi_box_f : Integrable (fun q : ℝ × ℝ => |f (vec2 (z 0 + q.1) (z 1 + q.2))|)
        ((volume.restrict (Set.Icc (-2 : ℝ) 2)).prod (volume.restrict (Set.Icc (-2 : ℝ) 2))) := by
      rw [Measure.prod_restrict]
      exact ((hfc.comp (continuous_pi fun i => by fin_cases i; exact continuous_const.add continuous_fst; exact continuous_const.add continuous_snd)).abs).continuousOn.integrableOn_compact
        (isCompact_Icc.prod isCompact_Icc)
    have hi_box_f0 : Integrable (fun q : ℝ × ℝ => |f0 (vec2 (z 0 + q.1) (z 1 + q.2))|)
        ((volume.restrict (Set.Icc (-2 : ℝ) 2)).prod (volume.restrict (Set.Icc (-2 : ℝ) 2))) := by
      rw [Measure.prod_restrict]
      exact ((hf0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const.add continuous_fst; exact continuous_const.add continuous_snd)).abs).continuousOn.integrableOn_compact
        (isCompact_Icc.prod isCompact_Icc)
    have hi_box_f1 : Integrable (fun q : ℝ × ℝ => |f1 (vec2 (z 0 + q.1) (z 1 + q.2))|)
        ((volume.restrict (Set.Icc (-2 : ℝ) 2)).prod (volume.restrict (Set.Icc (-2 : ℝ) 2))) := by
      rw [Measure.prod_restrict]
      exact ((hf1c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const.add continuous_fst; exact continuous_const.add continuous_snd)).abs).continuousOn.integrableOn_compact
        (isCompact_Icc.prod isCompact_Icc)
    have hvol4 : (volume (Set.Icc (-2 : ℝ) 2)).toReal = 4 := by
      rw [Real.volume_Icc, ENNReal.toReal_ofReal (by norm_num)]; norm_num
    have hconst4 : ∀ C : ℝ, ∫ _u in Set.Icc (-2 : ℝ) 2, C = 4 * C := fun C => by
      rw [setIntegral_const, Measure.real, hvol4, smul_eq_mul]
    have hbox01_eq : (∫ s in Set.Icc (z 0 - 2) (z 0 + 2), ∫ t in Set.Icc (z 1 - 2) (z 1 + 2), |f01 (vec2 s t)|) = boxAvg f01 z := by
      rw [hboxAvg_iter f01 hf01c, hshift_Icc (z 0)]
      refine setIntegral_congr_fun measurableSet_Icc fun u0 _ => hshift_Icc (z 1) _
    have hpt_u : ∀ u0 ∈ Set.Icc (-2 : ℝ) 2, ∀ u1 ∈ Set.Icc (-2 : ℝ) 2,
        |f w| ≤ |f (vec2 (z 0 + u0) (z 1 + u1))| +
          (∫ s in Set.Icc (-2 : ℝ) 2, |f0 (vec2 (z 0 + s) (z 1 + u1))|) +
          (∫ t in Set.Icc (-2 : ℝ) 2, |f1 (vec2 (z 0 + u0) (z 1 + t))|) + boxAvg f01 z := fun u0 hu0 u1 hu1 => by
      have hmem : vec2 u0 u1 ∈ K2 := fun i _ => by fin_cases i; exact hu0; exact hu1
      have h := hpt_w' (vec2 u0 u1) hmem
      have hzu : z + vec2 u0 u1 = vec2 (z 0 + u0) (z 1 + u1) := by ext i; fin_cases i <;> rfl
      rw [hzu, vec2_zero, vec2_one, hshift_Icc (z 0), hshift_Icc (z 1), hbox01_eq] at h; exact h
    have h1_u1 : ∀ u0 ∈ Set.Icc (-2 : ℝ) 2,
        4 * |f w| ≤ (∫ u1 in Set.Icc (-2 : ℝ) 2, |f (vec2 (z 0 + u0) (z 1 + u1))|) +
          boxAvg f0 z + 4 * (∫ t in Set.Icc (-2 : ℝ) 2, |f1 (vec2 (z 0 + u0) (z 1 + t))|) + 4 * boxAvg f01 z := fun u0 hu0 => by
      have hi1 : IntegrableOn (fun u1 => |f (vec2 (z 0 + u0) (z 1 + u1))|) (Set.Icc (-2 : ℝ) 2) volume :=
        (hfc.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_const.add continuous_id)).abs.integrableOn_Icc
      have hi2 : IntegrableOn (fun u1 => ∫ s in Set.Icc (-2 : ℝ) 2, |f0 (vec2 (z 0 + s) (z 1 + u1))|) (Set.Icc (-2 : ℝ) 2) volume :=
        hi_box_f0.integral_prod_right
      have hi3 : IntegrableOn (fun _u1 : ℝ => ∫ t in Set.Icc (-2 : ℝ) 2, |f1 (vec2 (z 0 + u0) (z 1 + t))|) (Set.Icc (-2 : ℝ) 2) volume :=
        integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)
      have hi4 : IntegrableOn (fun _u1 : ℝ => boxAvg f01 z) (Set.Icc (-2 : ℝ) 2) volume :=
        integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)
      have hi12 : IntegrableOn (fun u1 => |f (vec2 (z 0 + u0) (z 1 + u1))| + ∫ s in Set.Icc (-2 : ℝ) 2, |f0 (vec2 (z 0 + s) (z 1 + u1))|) (Set.Icc (-2 : ℝ) 2) volume := hi1.add hi2
      have hi123 : IntegrableOn (fun u1 => |f (vec2 (z 0 + u0) (z 1 + u1))| + (∫ s in Set.Icc (-2 : ℝ) 2, |f0 (vec2 (z 0 + s) (z 1 + u1))|) +
          ∫ t in Set.Icc (-2 : ℝ) 2, |f1 (vec2 (z 0 + u0) (z 1 + t))|) (Set.Icc (-2 : ℝ) 2) volume := hi12.add hi3
      have hi1234 : IntegrableOn (fun u1 => |f (vec2 (z 0 + u0) (z 1 + u1))| + (∫ s in Set.Icc (-2 : ℝ) 2, |f0 (vec2 (z 0 + s) (z 1 + u1))|) +
          (∫ t in Set.Icc (-2 : ℝ) 2, |f1 (vec2 (z 0 + u0) (z 1 + t))|) + boxAvg f01 z) (Set.Icc (-2 : ℝ) 2) volume := hi123.add hi4
      have hmono := setIntegral_mono_on (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
        hi1234 measurableSet_Icc (hpt_u u0 hu0)
      rw [hconst4, integral_add hi123 hi4, integral_add hi12 hi3, integral_add hi1 hi2,
        hconst4, hconst4, ← integral_integral_swap hi_box_f0, ← hboxAvg_iter f0 hf0c] at hmono
      exact hmono
    have hi_o1 : IntegrableOn (fun u0 => ∫ u1 in Set.Icc (-2 : ℝ) 2, |f (vec2 (z 0 + u0) (z 1 + u1))|) (Set.Icc (-2 : ℝ) 2) volume :=
      hi_box_f.integral_prod_left
    have hi_o2 : IntegrableOn (fun _u0 : ℝ => boxAvg f0 z) (Set.Icc (-2 : ℝ) 2) volume :=
      integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)
    have hi_o3 : IntegrableOn (fun u0 => 4 * ∫ t in Set.Icc (-2 : ℝ) 2, |f1 (vec2 (z 0 + u0) (z 1 + t))|) (Set.Icc (-2 : ℝ) 2) volume :=
      hi_box_f1.integral_prod_left.const_mul 4
    have hi_o4 : IntegrableOn (fun _u0 : ℝ => 4 * boxAvg f01 z) (Set.Icc (-2 : ℝ) 2) volume :=
      integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)
    have hi_o12 : IntegrableOn (fun u0 => (∫ u1 in Set.Icc (-2 : ℝ) 2, |f (vec2 (z 0 + u0) (z 1 + u1))|) + boxAvg f0 z) (Set.Icc (-2 : ℝ) 2) volume := hi_o1.add hi_o2
    have hi_o123 : IntegrableOn (fun u0 => (∫ u1 in Set.Icc (-2 : ℝ) 2, |f (vec2 (z 0 + u0) (z 1 + u1))|) + boxAvg f0 z +
        4 * ∫ t in Set.Icc (-2 : ℝ) 2, |f1 (vec2 (z 0 + u0) (z 1 + t))|) (Set.Icc (-2 : ℝ) 2) volume := hi_o12.add hi_o3
    have hi_o1234 : IntegrableOn (fun u0 => (∫ u1 in Set.Icc (-2 : ℝ) 2, |f (vec2 (z 0 + u0) (z 1 + u1))|) + boxAvg f0 z +
        4 * (∫ t in Set.Icc (-2 : ℝ) 2, |f1 (vec2 (z 0 + u0) (z 1 + t))|) + 4 * boxAvg f01 z) (Set.Icc (-2 : ℝ) 2) volume := hi_o123.add hi_o4
    have h2_u0 := setIntegral_mono_on (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
      hi_o1234 measurableSet_Icc h1_u1
    rw [hconst4, integral_add hi_o123 hi_o4, integral_add hi_o12 hi_o3,
      integral_add hi_o1 hi_o2, integral_const_mul, hconst4, hconst4,
      ← hboxAvg_iter f hfc, ← hboxAvg_iter f1 hf1c] at h2_u0
    dsimp only [L1_box]; linarith only [h2_u0]
  -- Define 1D slice-supremum majorants `supX` and `supY`
  have hprod_of : ∀ (g : (Fin 2 → ℝ) → ℝ), Integrable g volume →
      Integrable (fun q : ℝ × ℝ => |g (vec2 q.1 q.2)|) volume := fun g hgi => by
    have h := fin2EquivProd_measurePreserving.symm.integrable_comp_of_integrable hgi.abs
    refine h.congr (Eventually.of_forall fun q => ?_)
    have heq : fin2EquivProd.symm q = vec2 q.1 q.2 := by ext i; fin_cases i <;> rfl
    rw [Function.comp_apply, heq]
  have hf0_prod := hprod_of f0 hf0_int
  have hf1_prod := hprod_of f1 hf1_int
  have hf01_prod := hprod_of f01 hf01_int
  have hf10_prod := hprod_of f10 hf10_int
  have h1D_conv4 : ∀ (h : ℝ → ℝ), Measurable h → Integrable h volume → (∀ t, 0 ≤ h t) →
      Integrable (fun x : ℝ => ∫ u in Set.Icc (-2 : ℝ) 2, h (x + u)) volume ∧
      ∫ x : ℝ, (∫ u in Set.Icc (-2 : ℝ) 2, h (x + u)) = 4 * ∫ t, h t := fun h hm hi hnn => by
    have hprod : Integrable (fun q : ℝ × ℝ => h (q.1 + q.2)) (volume.prod (volume.restrict (Set.Icc (-2 : ℝ) 2))) := by
      have hae : AEStronglyMeasurable (fun q : ℝ × ℝ => h (q.1 + q.2)) (volume.prod (volume.restrict (Set.Icc (-2 : ℝ) 2))) :=
        (hm.comp (measurable_fst.add measurable_snd)).aestronglyMeasurable
      refine ⟨hae, ?_⟩
      have hlin : ∫⁻ q : ℝ × ℝ, ENNReal.ofReal (h (q.1 + q.2)) ∂(volume.prod (volume.restrict (Set.Icc (-2 : ℝ) 2))) =
          ENNReal.ofReal 4 * ∫⁻ t, ENNReal.ofReal (h t) := by
        rw [lintegral_prod_symm (f := fun q : ℝ × ℝ => ENNReal.ofReal (h (q.1 + q.2))) hae.aemeasurable.ennreal_ofReal]
        simp_rw [lintegral_add_right_eq_self (fun t => ENNReal.ofReal (h t)) _]
        rw [setLIntegral_const, Real.volume_Icc, show (2 : ℝ) - -2 = 4 by norm_num, mul_comm]
      have hfin : ∫⁻ t, ENNReal.ofReal (h t) < ⊤ := by
        simpa [HasFiniteIntegral, Real.eNorm_eq_ofReal (hnn _)] using hi.hasFiniteIntegral
      have hlt : ∫⁻ q : ℝ × ℝ, ENNReal.ofReal (h (q.1 + q.2)) ∂(volume.prod (volume.restrict (Set.Icc (-2 : ℝ) 2))) < ⊤ := by
        rw [hlin]; exact ENNReal.mul_lt_top ENNReal.ofReal_lt_top hfin
      simpa [HasFiniteIntegral, Real.eNorm_eq_ofReal (hnn _)] using hlt
    have hint_left := hprod.integral_prod_left
    have heval : ∫ x : ℝ, ∫ u in Set.Icc (-2 : ℝ) 2, h (x + u) = 4 * ∫ t, h t := by
      rw [integral_integral_swap hprod]
      simp_rw [integral_add_right_eq_self h _]
      rw [setIntegral_const, Measure.real, Real.volume_Icc, ENNReal.toReal_ofReal (by norm_num), smul_eq_mul]; ring
    exact ⟨hint_left, heval⟩
  have hf01supp : ∀ x, x ∉ symBox (R_supp + 1) → f01 x = 0 := fun x hx => by
    have hev : (fun s : ℝ => f0 (x + s • stdBasis2 1)) =ᶠ[𝓝 0] (fun _ : ℝ => (0 : ℝ)) := by
      filter_upwards [Metric.ball_mem_nhds (0 : ℝ) zero_lt_one] with s hs
      have hs1 : |s| < 1 := by simpa [Metric.mem_ball, Real.dist_eq] using hs
      apply hf0supp
      intro hm; apply hx
      simp only [symBox, Set.mem_ofPred_eq] at hm ⊢
      have hm0 : |x 0| ≤ R_supp := by simpa [stdBasis2] using hm.1
      have hm1 : |x 1 + s| ≤ R_supp := by simpa [stdBasis2] using hm.2
      have hx1 : |x 1| ≤ R_supp + 1 := by
        have htri := abs_add_le (x 1 + s) (-s); rw [add_neg_cancel_right, abs_neg] at htri; linarith only [htri, hm1, hs1]
      exact ⟨by linarith only [hm0], hx1⟩
    exact (hd01 x).unique ((hasDerivAt_const (0 : ℝ) (0 : ℝ)).congr_of_eventuallyEq hev)
  have hf10supp : ∀ x, x ∉ symBox (R_supp + 1) → f10 x = 0 := fun x hx => by
    have hev : (fun s : ℝ => f1 (x + s • stdBasis2 0)) =ᶠ[𝓝 0] (fun _ : ℝ => (0 : ℝ)) := by
      filter_upwards [Metric.ball_mem_nhds (0 : ℝ) zero_lt_one] with s hs
      have hs1 : |s| < 1 := by simpa [Metric.mem_ball, Real.dist_eq] using hs
      apply hf1supp
      intro hm; apply hx
      simp only [symBox, Set.mem_ofPred_eq] at hm ⊢
      have hm0 : |x 0 + s| ≤ R_supp := by simpa [stdBasis2] using hm.1
      have hm1 : |x 1| ≤ R_supp := by simpa [stdBasis2] using hm.2
      have hx0 : |x 0| ≤ R_supp + 1 := by
        have htri := abs_add_le (x 0 + s) (-s); rw [add_neg_cancel_right, abs_neg] at htri; linarith only [htri, hm0, hs1]
      exact ⟨hx0, by linarith only [hm1]⟩
    exact (hd10 x).unique ((hasDerivAt_const (0 : ℝ) (0 : ℝ)).congr_of_eventuallyEq hev)
  -- Build `supX` and `supY` directly from continuous `f0, f1, f01, f10` so measurability is immediate
  let h01_x : ℝ → ℝ := fun u => ∫ t : ℝ, |f01 (vec2 u t)|
  let h10_y : ℝ → ℝ := fun v => ∫ s : ℝ, |f10 (vec2 s v)|
  have hh01_m : Measurable h01_x :=
    (hf01c.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd)).abs.stronglyMeasurable.integral_prod_right.measurable
  have hh10_m : Measurable h10_y :=
    (hf10c.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd)).abs.stronglyMeasurable.integral_prod_left.measurable
  have hh01_i : Integrable h01_x volume := (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf01_prod).integral_prod_left
  have hh10_i : Integrable h10_y volume := (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf10_prod).integral_prod_right
  have hh01_val : ∫ u, h01_x u = ∫ z, |f01 z| := by
    dsimp only [h01_x]
    rw [← integral_prod (f := fun q : ℝ × ℝ => |f01 (vec2 q.1 q.2)|) (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf01_prod),
      ← Measure.volume_eq_prod,
      ← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |f01 (vec2 q.1 q.2)|)]
    congr 1; funext z; congr 2; exact vec2_fin2EquivProd z
  have hh10_val : ∫ v, h10_y v = ∫ z, |f10 z| := by
    dsimp only [h10_y]
    rw [← integral_prod_symm (f := fun q : ℝ × ℝ => |f10 (vec2 q.1 q.2)|) (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf10_prod),
      ← Measure.volume_eq_prod,
      ← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |f10 (vec2 q.1 q.2)|)]
    congr 1; funext z; congr 2; exact vec2_fin2EquivProd z
  let supX : ℝ → ℝ := fun x => (∫ t : ℝ, |f1 (vec2 x t)|) + ∫ u in Set.Icc (-2 : ℝ) 2, h01_x (x + u)
  let supY : ℝ → ℝ := fun y => (∫ s : ℝ, |f0 (vec2 s y)|) + ∫ v in Set.Icc (-2 : ℝ) 2, h10_y (y + v)
  have hsupX_m : Measurable supX := by
    have hm1 : StronglyMeasurable (Function.uncurry fun x t : ℝ => |f1 (vec2 x t)|) :=
      (hf1c.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd)).abs.stronglyMeasurable
    have hm2 : StronglyMeasurable (Function.uncurry fun x u : ℝ => h01_x (x + u)) :=
      (hh01_m.comp (measurable_fst.add measurable_snd)).stronglyMeasurable
    exact hm1.integral_prod_right.measurable.add hm2.integral_prod_right.measurable
  have hsupY_m : Measurable supY := by
    have hm1 : StronglyMeasurable (Function.uncurry fun s y : ℝ => |f0 (vec2 s y)|) :=
      (hf0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd)).abs.stronglyMeasurable
    have hm2 : StronglyMeasurable (Function.uncurry fun y v : ℝ => h10_y (y + v)) :=
      (hh10_m.comp (measurable_fst.add measurable_snd)).stronglyMeasurable
    exact hm1.integral_prod_left.measurable.add hm2.integral_prod_right.measurable
  have hsupX_c4 := h1D_conv4 h01_x hh01_m hh01_i (fun _ => integral_nonneg fun _ => abs_nonneg _)
  have hsupY_c4 := h1D_conv4 h10_y hh10_m hh10_i (fun _ => integral_nonneg fun _ => abs_nonneg _)
  have hsupX_i : Integrable supX volume := (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf1_prod).integral_prod_left.add hsupX_c4.1
  have hsupY_i : Integrable supY volume := (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf0_prod).integral_prod_right.add hsupY_c4.1
  have hsupX_L1 : ∫ x, supX x = (∫ z, |f1 z|) + 4 * (∫ z, |f01 z|) := by
    dsimp only [supX]
    rw [integral_add (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf1_prod).integral_prod_left hsupX_c4.1,
      hsupX_c4.2, hh01_val,
      ← integral_prod (f := fun q : ℝ × ℝ => |f1 (vec2 q.1 q.2)|) (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf1_prod),
      ← Measure.volume_eq_prod,
      ← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |f1 (vec2 q.1 q.2)|)]
    congr 2; funext z; congr 2; exact vec2_fin2EquivProd z
  have hsupY_L1 : ∫ y, supY y = (∫ z, |f0 z|) + 4 * (∫ z, |f10 z|) := by
    dsimp only [supY]
    rw [integral_add (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf0_prod).integral_prod_right hsupY_c4.1,
      hsupY_c4.2, hh10_val,
      ← integral_prod_symm (f := fun q : ℝ × ℝ => |f0 (vec2 q.1 q.2)|) (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf0_prod),
      ← Measure.volume_eq_prod,
      ← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |f0 (vec2 q.1 q.2)|)]
    congr 2; funext z; congr 2; exact vec2_fin2EquivProd z
  have hf_le_supX : ∀ z w, w ∈ squareBox z 2 → |f w| ≤ supX (z 0) := fun z w hw => by
    have hw0 : w 0 ∈ Set.Icc (z 0 - 2) (z 0 + 2) := by rcases abs_le.mp hw.1 with ⟨a, b⟩; exact ⟨by linarith, by linarith⟩
    have hdiff : |f w - f (vec2 (z 0) (w 1))| ≤ ∫ u in Set.Icc (z 0 - 2) (z 0 + 2), |f0 (vec2 u (w 1))| := by
      have h := hftc_diff (fun u => f (vec2 u (w 1))) (fun u => f0 (vec2 u (w 1))) (z 0) (w 0) (z 0 - 2) (z 0 + 2)
        (hfc.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
        (hf0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
        (fun t => by simpa using hshift_line f f0 0 hd0 (vec2 0 (w 1)) t) ⟨by linarith, by linarith⟩ hw0
      have hw_eq : vec2 (w 0) (w 1) = w := by ext i; fin_cases i <;> rfl
      rwa [hw_eq] at h
    have hray1 : |f (vec2 (z 0) (w 1))| ≤ ∫ t : ℝ, |f1 (vec2 (z 0) t)| := by
      have hi1 : Integrable (fun t : ℝ => |f1 (vec2 (z 0) t)|) volume :=
        (hf1c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id)).abs.integrable_of_hasCompactSupport
          (HasCompactSupport.of_support_subset_isCompact (isCompact_Icc (a := -R_supp) (b := R_supp)) fun t ht => by
            by_contra hn; apply ht; simp only [Function.comp_apply]; rw [hf1supp (vec2 (z 0) t) (fun h => hn (abs_le.mp (by simpa [vec2] using h.2))), abs_zero])
      exact hftc_ray (fun t => f (vec2 (z 0) t)) (fun t => f1 (vec2 (z 0) t)) R_supp hR
        (hfc.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
        (hf1c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
        (fun t => by simpa using hshift_line f f1 1 hd1 (vec2 (z 0) 0) t)
        (fun t ht => hfsupp (vec2 (z 0) t) (fun h => not_le.mpr ht (by simpa [vec2] using h.2))) hi1 (w 1)
    have hray0 : ∀ u : ℝ, |f0 (vec2 u (w 1))| ≤ h01_x u := fun u => by
      have hi01 : Integrable (fun t : ℝ => |f01 (vec2 u t)|) volume :=
        (hf01c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id)).abs.integrable_of_hasCompactSupport
          (HasCompactSupport.of_support_subset_isCompact (isCompact_Icc (a := -(R_supp + 1)) (b := R_supp + 1)) fun t ht => by
            by_contra hn; apply ht; simp only [Function.comp_apply]; rw [hf01supp (vec2 u t) (fun h => hn (abs_le.mp (by simpa [vec2] using h.2))), abs_zero])
      exact hftc_ray (fun t => f0 (vec2 u t)) (fun t => f01 (vec2 u t)) R_supp hR
        (hf0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
        (hf01c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
        (fun t => by simpa using hshift_line f0 f01 1 hd01 (vec2 u 0) t)
        (fun t ht => hf0supp (vec2 u t) (fun h => not_le.mpr ht (by simpa [vec2] using h.2))) hi01 (w 1)
    have hshift0 : ∫ u in Set.Icc (z 0 - 2) (z 0 + 2), |f0 (vec2 u (w 1))| ≤ ∫ u in Set.Icc (-2 : ℝ) 2, h01_x (z 0 + u) := by
      have hiL : IntegrableOn (fun u => |f0 (vec2 u (w 1))|) (Set.Icc (z 0 - 2) (z 0 + 2)) volume :=
        (hf0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const)).abs.integrableOn_Icc
      have hiR : IntegrableOn h01_x (Set.Icc (z 0 - 2) (z 0 + 2)) volume := hh01_i.integrableOn
      have hle := setIntegral_mono_on hiL hiR measurableSet_Icc fun u _ => hray0 u
      have hsh : ∫ u in Set.Icc (z 0 - 2) (z 0 + 2), h01_x u = ∫ u in Set.Icc (-2 : ℝ) 2, h01_x (z 0 + u) := by
        rw [integral_Icc_eq_integral_Ioc, integral_Icc_eq_integral_Ioc,
          ← intervalIntegral.integral_of_le (by linarith : z 0 - 2 ≤ z 0 + 2),
          ← intervalIntegral.integral_of_le (by norm_num : (-2 : ℝ) ≤ 2)]
        have h := intervalIntegral.integral_comp_add_left h01_x (z 0) (a := (-2 : ℝ)) (b := 2)
        rw [show z 0 + (-2 : ℝ) = z 0 - 2 by ring] at h; exact h.symm
      rwa [hsh] at hle
    have htri := abs_add_le (f w - f (vec2 (z 0) (w 1))) (f (vec2 (z 0) (w 1)))
    rw [sub_add_cancel] at htri; dsimp only [supX]; linarith only [htri, hdiff, hray1, hshift0]
  have hf_le_supY : ∀ z w, w ∈ squareBox z 2 → |f w| ≤ supY (z 1) := fun z w hw => by
    have hw1 : w 1 ∈ Set.Icc (z 1 - 2) (z 1 + 2) := by rcases abs_le.mp hw.2 with ⟨a, b⟩; exact ⟨by linarith, by linarith⟩
    have hdiff : |f w - f (vec2 (w 0) (z 1))| ≤ ∫ v in Set.Icc (z 1 - 2) (z 1 + 2), |f1 (vec2 (w 0) v)| := by
      have h := hftc_diff (fun v => f (vec2 (w 0) v)) (fun v => f1 (vec2 (w 0) v)) (z 1) (w 1) (z 1 - 2) (z 1 + 2)
        (hfc.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
        (hf1c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
        (fun t => by simpa using hshift_line f f1 1 hd1 (vec2 (w 0) 0) t) ⟨by linarith, by linarith⟩ hw1
      have hw_eq : vec2 (w 0) (w 1) = w := by ext i; fin_cases i <;> rfl
      rwa [hw_eq] at h
    have hray0 : |f (vec2 (w 0) (z 1))| ≤ ∫ s : ℝ, |f0 (vec2 s (z 1))| := by
      have hi0 : Integrable (fun s : ℝ => |f0 (vec2 s (z 1))|) volume :=
        (hf0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const)).abs.integrable_of_hasCompactSupport
          (HasCompactSupport.of_support_subset_isCompact (isCompact_Icc (a := -R_supp) (b := R_supp)) fun s hs => by
            by_contra hn; apply hs; simp only [Function.comp_apply]; rw [hf0supp (vec2 s (z 1)) (fun h => hn (abs_le.mp (by simpa [vec2] using h.1))), abs_zero])
      exact hftc_ray (fun s => f (vec2 s (z 1))) (fun s => f0 (vec2 s (z 1))) R_supp hR
        (hfc.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
        (hf0c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
        (fun t => by simpa using hshift_line f f0 0 hd0 (vec2 0 (z 1)) t)
        (fun s hs => hfsupp (vec2 s (z 1)) (fun h => not_le.mpr hs (by simpa [vec2] using h.1))) hi0 (w 0)
    have hray1 : ∀ v : ℝ, |f1 (vec2 (w 0) v)| ≤ h10_y v := fun v => by
      have hi10 : Integrable (fun s : ℝ => |f10 (vec2 s v)|) volume :=
        (hf10c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const)).abs.integrable_of_hasCompactSupport
          (HasCompactSupport.of_support_subset_isCompact (isCompact_Icc (a := -(R_supp + 1)) (b := R_supp + 1)) fun s hs => by
            by_contra hn; apply hs; simp only [Function.comp_apply]; rw [hf10supp (vec2 s v) (fun h => hn (abs_le.mp (by simpa [vec2] using h.1))), abs_zero])
      exact hftc_ray (fun s => f1 (vec2 s v)) (fun s => f10 (vec2 s v)) R_supp hR
        (hf1c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
        (hf10c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
        (fun t => by simpa using hshift_line f1 f10 0 hd10 (vec2 0 v) t)
        (fun s hs => hf1supp (vec2 s v) (fun h => not_le.mpr hs (by simpa [vec2] using h.1))) hi10 (w 0)
    have hshift1 : ∫ v in Set.Icc (z 1 - 2) (z 1 + 2), |f1 (vec2 (w 0) v)| ≤ ∫ v in Set.Icc (-2 : ℝ) 2, h10_y (z 1 + v) := by
      have hiL : IntegrableOn (fun v => |f1 (vec2 (w 0) v)|) (Set.Icc (z 1 - 2) (z 1 + 2)) volume :=
        (hf1c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id)).abs.integrableOn_Icc
      have hiR : IntegrableOn h10_y (Set.Icc (z 1 - 2) (z 1 + 2)) volume := hh10_i.integrableOn
      have hle := setIntegral_mono_on hiL hiR measurableSet_Icc fun v _ => hray1 v
      have hsh : ∫ v in Set.Icc (z 1 - 2) (z 1 + 2), h10_y v = ∫ v in Set.Icc (-2 : ℝ) 2, h10_y (z 1 + v) := by
        rw [integral_Icc_eq_integral_Ioc, integral_Icc_eq_integral_Ioc,
          ← intervalIntegral.integral_of_le (by linarith : z 1 - 2 ≤ z 1 + 2),
          ← intervalIntegral.integral_of_le (by norm_num : (-2 : ℝ) ≤ 2)]
        have h := intervalIntegral.integral_comp_add_left h10_y (z 1) (a := (-2 : ℝ)) (b := 2)
        rw [show z 1 + (-2 : ℝ) = z 1 - 2 by ring] at h; exact h.symm
      rwa [hsh] at hle
    have htri := abs_add_le (f w - f (vec2 (w 0) (z 1))) (f (vec2 (w 0) (z 1)))
    rw [sub_add_cancel] at htri; dsimp only [supY]; linarith only [htri, hdiff, hray0, hshift1]
  let W : (Fin 2 → ℝ) → ℝ := fun z => min M_inf (min (L1_box z) (min (supX (z 0)) (supY (z 1))))
  have hL1_nn : ∀ z, 0 ≤ L1_box z := fun z => by
    dsimp only [L1_box]
    have h0 := (hboxAvg_props f hfc hf_int).2.1 z; have h1 := (hboxAvg_props f0 hf0c hf0_int).2.1 z
    have h2 := (hboxAvg_props f1 hf1c hf1_int).2.1 z; have h3 := (hboxAvg_props f01 hf01c hf01_int).2.1 z
    positivity
  have hsupX_nn : ∀ x, 0 ≤ supX x := fun x =>
    add_nonneg (integral_nonneg fun _ => abs_nonneg _)
      (setIntegral_nonneg measurableSet_Icc fun _ _ => integral_nonneg fun _ => abs_nonneg _)
  have hsupY_nn : ∀ y, 0 ≤ supY y := fun y =>
    add_nonneg (integral_nonneg fun _ => abs_nonneg _)
      (setIntegral_nonneg measurableSet_Icc fun _ _ => integral_nonneg fun _ => abs_nonneg _)
  refine ⟨W, supX, supY,
    measurable_const.min (hL1_m.min ((hsupX_m.comp (measurable_pi_apply 0)).min (hsupY_m.comp (measurable_pi_apply 1)))),
    fun z => le_min hMinf (le_min (hL1_nn z) (le_min (hsupX_nn _) (hsupY_nn _))),
    fun z => min_le_left _ _,
    fun z w hw => le_min (hfbd w) (le_min (hf_le_L1 z w hw) (le_min (hf_le_supX z w hw) (hf_le_supY z w hw))),
    ?_, hsupX_nn, hsupY_nn, hsupX_i, hsupY_i,
    fun x y => ⟨(min_le_right _ _).trans ((min_le_right _ _).trans (min_le_left _ _)),
      (min_le_right _ _).trans ((min_le_right _ _).trans (min_le_right _ _))⟩,
    hsupX_L1.le, hsupY_L1.le⟩
  calc ∫⁻ z, ENNReal.ofReal (W z)
      ≤ ∫⁻ z, ENNReal.ofReal (L1_box z) :=
        lintegral_mono fun z => ENNReal.ofReal_le_ofReal ((min_le_right _ _).trans (min_le_left _ _))
    _ = ENNReal.ofReal (∫ z, L1_box z) := (ofReal_integral_eq_lintegral_ofReal hL1_int (Eventually.of_forall hL1_nn)).symm
    _ = _ := by rw [hL1_val]

end SquarePacking
