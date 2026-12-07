module

public import PhaseIII.Dilation
public import PhaseIII.Sections

@[expose] public section

open Complex MeasureTheory PackingAudit
open scoped BigOperators

namespace PackingPhaseIII

private theorem integrable_remainder {η : ℝ} (hη : 0 < η) (K : ℂ → ℂ) (A : ℂ → ℂ →L[ℝ] ℂ)
    (ik : Integrable K) (ca : Continuous A) (ia : Integrable (fun z => ‖A z‖)) (h : ℂ) :
    Integrable (fun z => kernelRemainder η K A z h) := by
  have iD : Integrable (dilate η K) :=
    (ik.comp_smul (inv_ne_zero hη.ne')).smul ((η^2)⁻¹)
  let v := η⁻¹ • h
  have iv : Integrable (fun z => A z v) :=
    (ia.mul_const ‖v‖).mono' (ca.clm_apply continuous_const).aestronglyMeasurable
      (Filter.Eventually.of_forall fun z => (A z).le_opNorm v)
  have sh : Integrable (fun z => dilate η K (z+h)) := by simpa using iD.comp_sub_right (-h)
  exact (sh.sub iD).sub ((iv.comp_smul (inv_ne_zero hη.ne')).smul ((η^2)⁻¹))

/-- The error integrated in actual tile coordinates and over every kernel center. -/
noncomputable def tileRemainder (L η : ℝ) (K : ℂ → ℂ) (A : ℂ → ℂ →L[ℝ] ℂ)
    (χ : ℂ → ℂ) (q : Tile) (Z : ℂ) :=
  ∫ x in q.inside, χ x * kernelRemainder η K A (Z-q.center/(L:ℂ)) ((q.center-x)/(L:ℂ))

theorem tile_remainder_L1 {L η : ℝ} (hL : 0 < L) (hη : 0 < η) (K : ℂ → ℂ)
    (A : ℂ → ℂ →L[ℝ] ℂ) (B : ℂ → ℂ →L[ℝ] (ℂ →L[ℝ] ℂ))
    (hk : ∀ z, HasFDerivAt K (A z) z) (ha : ∀ z, HasFDerivAt A (B z) z)
    (cb : Continuous B) (ik : Integrable K) (ia : Integrable (fun z => ‖A z‖))
    (ib : Integrable (fun z => ‖B z‖)) (χ : ℂ → ℂ) (cχ : Continuous χ) (hχ : ∀ z, ‖χ z‖ ≤ 1)
    (q : Tile) :
    Integrable (tileRemainder L η K A χ q) ∧
    (∫ Z, ‖tileRemainder L η K A χ q Z‖) ≤ (1/L/η)^2 * ∫ z, ‖B z‖ := by
  let ν := volume.restrict q.inside
  have hm : ν Set.univ = 1 := by simp [ν, interior_area]
  letI : IsFiniteMeasure ν := ⟨by rw [hm]; simp⟩
  let h := fun x : ℂ => (q.center-x)/(L:ℂ)
  let f := fun Z x : ℂ => χ x * kernelRemainder η K A (Z-q.center/(L:ℂ)) (h x)
  have ca : Continuous A := continuous_iff_continuousAt.mpr fun x => (ha x).continuousAt
  have ck : Continuous K := continuous_iff_continuousAt.mpr fun x => (hk x).continuousAt
  have cf : Continuous (fun p : ℂ × ℂ => f p.1 p.2) := by
    dsimp [f,h,kernelRemainder,dilate]; fun_prop
  let M := (1/L/η)^2 * ∫ z, ‖B z‖
  have pos : 0 ≤ ∫ z, ‖B z‖ := integral_nonneg (fun z => norm_nonneg (B z))
  have fi (x : ℂ) : Integrable (fun z => f z x) :=
    ((integrable_remainder hη K A ik ca ia (h x)).comp_sub_right (q.center/(L:ℂ))).const_mul _
  have cost (x : ℂ) (hx : x ∈ q.inside) : (∫ z, ‖f z x‖) ≤ M := by
    have H := kernel_remainder_L1 hη K A B hk ha cb ib (h x)
    have eh : ‖h x‖ ≤ 1/L := by
      simp only [h,norm_div,Complex.norm_real,Real.norm_eq_abs,abs_of_pos hL]
      rw [norm_sub_rev]
      exact div_le_div_of_nonneg_right (tile_radius _ (inside_closed _ hx)) hL.le
    have small : (‖h x‖/η)^2 ≤ (1/L/η)^2 :=
      pow_le_pow_left₀ (by positivity) (div_le_div_of_nonneg_right eh hη.le) 2
    simp only [f,norm_mul,integral_const_mul]
    rw [integral_sub_right_eq_self (fun z => ‖kernelRemainder η K A z (h x)‖)]
    exact (mul_le_of_le_one_left (integral_nonneg (fun _ => norm_nonneg _)) (hχ x)).trans
      (H.trans (mul_le_mul_of_nonneg_right small pos))
  have ae : ∀ᵐ x ∂ν, (∫ z, ‖f z x‖) ≤ M := (ae_restrict_iff' (measurable_interior q)).mpr (Filter.Eventually.of_forall cost)
  have cp : Integrable (fun p : ℂ × ℂ => f p.1 p.2) (volume.prod ν) := by
    apply (integrable_prod_iff' cf.aestronglyMeasurable).mpr
    refine ⟨Filter.Eventually.of_forall fi,?_⟩
    apply Integrable.of_bound (cf.norm.stronglyMeasurable.integral_prod_left' (μ := volume)).aestronglyMeasurable M
    filter_upwards [ae] with x hx
    rwa [Real.norm_eq_abs,abs_of_nonneg (integral_nonneg (fun _ => norm_nonneg _))]
  refine ⟨cp.integral_prod_left,?_⟩
  have le1 := integral_mono_of_nonneg (Filter.Eventually.of_forall fun _ => norm_nonneg _)
    cp.integral_norm_prod_left (Filter.Eventually.of_forall fun Z => norm_integral_le_integral_norm (f Z))
  change (∫ Z, ‖∫ x, f Z x ∂ν‖) ≤ M
  refine le1.trans ?_
  rw [integral_integral_swap cp.norm]
  have le2 := integral_mono_ae cp.integral_norm_prod_right (integrable_const M) ae
  simpa [integral_const, measureReal_def, hm] using le2

/-- The summed, physically normalized Taylor error for *every* geometric packing. -/
theorem packing_taylor {L η : ℝ} (hL : 0 < L) (hη : 0 < η) {n : ℕ} (P : Packing L n)
    (K : ℂ → ℂ) (A : ℂ → ℂ →L[ℝ] ℂ) (B : ℂ → ℂ →L[ℝ] (ℂ →L[ℝ] ℂ))
    (hk : ∀ z, HasFDerivAt K (A z) z) (ha : ∀ z, HasFDerivAt A (B z) z)
    (cb : Continuous B) (ik : Integrable K) (ia : Integrable (fun z => ‖A z‖))
    (ib : Integrable (fun z => ‖B z‖)) (χ : ℂ → ℂ) (cχ : Continuous χ) (hχ : ∀ z, ‖χ z‖ ≤ 1) :
    (∫ Z, ‖(L⁻¹ : ℝ) • ∑ i, tileRemainder L η K A χ (P.tile i) Z‖) ≤
      (∫ z, ‖B z‖)/(L*η^2) := by
  let F := fun i => tileRemainder L η K A χ (P.tile i)
  have h (i) := tile_remainder_L1 hL hη K A B hk ha cb ik ia ib χ cχ hχ (P.tile i)
  have hn := PackingAudit.packing_area P hL.le
  have count : (n:ℝ) ≤ L^2 := by
    have h0 := measureReal_nonneg (μ := volume) (s := container L \ ⋃ i, (P.tile i).inside)
    rw [hn] at h0; exact sub_nonneg.mp h0
  have b : (∫ Z, ‖∑ i, F i Z‖) ≤ ∫ Z, ∑ i, ‖F i Z‖ :=
    integral_mono_of_nonneg (Filter.Eventually.of_forall fun _ => norm_nonneg _)
      (integrable_finset_sum _ fun i _ => (h i).1.norm)
      (Filter.Eventually.of_forall fun Z => norm_sum_le _ _)
  rw [integral_finset_sum _ (fun i _ => (h i).1.norm)] at b
  have d := Finset.sum_le_sum (s := Finset.univ) (fun (i : Fin n) _ => (h i).2)
  simp only [Finset.sum_const,Finset.card_univ,Fintype.card_fin,nsmul_eq_mul] at d
  simp only [norm_smul,Real.norm_eq_abs,abs_of_pos (inv_pos.mpr hL),integral_const_mul]
  have Bpos : 0 ≤ ∫ z, ‖B z‖ := integral_nonneg (fun z => norm_nonneg (B z))
  have H := mul_le_mul_of_nonneg_left (b.trans (d.trans (mul_le_mul_of_nonneg_right count
    (mul_nonneg (sq_nonneg _) Bpos)))) (inv_nonneg.mpr hL.le)
  convert H using 1
  field_simp

end PackingPhaseIII
