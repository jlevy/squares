module

public import SquarePacking.Fourier.WeightedMode

/-! # The physical derivative error expressed on the macroscopic plane -/

@[expose] public section
noncomputable section

open MeasureTheory
open scoped ENNReal

namespace SquarePacking.Fourier

private theorem directional_dilation (u : Point) {Φ : Point → ℂ} (hΦ : Differentiable ℝ Φ)
    (c : ℝ) (p : Point) : directional u (fun z => Φ (c • z)) p = c • directional u Φ (c • p) := by
  have hd := ((hΦ (c • p)).hasFDerivAt.comp p ((hasFDerivAt_id p).const_smul c)).fderiv
  simpa only [Function.comp_def, directional, ContinuousLinearMap.comp_apply, smul_apply,
    ContinuousLinearMap.id_apply, map_smul] using congrArg (fun A : Point →L[ℝ] ℂ => A u) hd

private theorem second_dilation (u v : Point) {Φ : Point → ℂ} (cs : ContDiff ℝ 2 Φ)
    (c : ℝ) (p : Point) : directional v (directional u (fun z => Φ (c • z))) p =
      (c ^ 2) • directional v (directional u Φ) (c • p) := by
  have dΦ := cs.differentiable (by norm_num)
  have du : ContDiff ℝ 1 (directional u Φ) :=
    (cs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  rw [funext (directional_dilation u dΦ c)]
  have hd := ((((du.differentiable_one (c • p)).hasFDerivAt.comp p
    ((hasFDerivAt_id p).const_smul c))).const_smul c).fderiv
  simpa only [Function.comp_def, directional, Pi.smul_def, ContinuousLinearMap.comp_apply,
    smul_apply, ContinuousLinearMap.id_apply, map_smul, smul_smul, sq] using
    congrArg (fun A : Point →L[ℝ] ℂ => A v) hd

private theorem lintegral_dilate {L : ℝ} (hL : 0 < L) (g : Point → ℝ≥0∞) :
    (∫⁻ z, g z) = ∫⁻ p, ENNReal.ofReal (L ^ 2) * g (L • p) := by
  rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
  have hd := TransportDirection.vertical.lintegral_scaledSection hL g
  change (∫⁻ p, g (L • p)) = _ at hd
  rw [hd, ← mul_assoc, ← ENNReal.ofReal_mul (sq_nonneg _),
    mul_inv_cancel₀ (sq_pos_of_pos hL).ne', ENNReal.ofReal_one, one_mul]

/-- The physical mixed integral and rotated-tile errors are controlled by
two weighted first derivatives, two weighted pure derivatives, and one
unweighted mixed derivative on the macroscopic plane. -/
theorem physical_mode_cost {ι : Type*} (tile : ι → UnitSquare)
    (disj : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    {E Λ μ ν : ℝ} (hE : 0 < E) (hΛ : 0 ≤ Λ) (hμ : 0 < μ) (hν : 0 < ν)
    {Φ : Point → ℂ} (cs : ContDiff ℝ 2 Φ) :
    let L := E ^ 2
    let ψ (z : Point) := Φ (L⁻¹ • z)
    let X := directional (1, 0)
    let Y := directional (0, 1)
    let w (p : Point) := ENNReal.ofReal (truncatedInclination tile E Λ p)
    let J (u : Point → ℂ) := ∫⁻ p, w p * ‖u p‖ₑ
    ENNReal.ofReal (1 / (μ * ν)) * (∫⁻ z, ‖Y (X ψ) z‖ₑ) +
        (∫⁻ z, ENNReal.ofReal (tileDerivativeError μ ν (truncatedInclination tile 1 Λ z) ψ z)) ≤
      ENNReal.ofReal (16 * L / ν) * J (X Φ) +
      ENNReal.ofReal (32 * L * Λ / ν) * J (Y Φ) +
      ENNReal.ofReal (16 * L / μ) * J (Y Φ) +
      ENNReal.ofReal (32 * L * Λ / μ) * J (X Φ) +
      ENNReal.ofReal (17 / (μ * ν)) * (∫⁻ p, ‖Y (X Φ) p‖ₑ) +
      ENNReal.ofReal (16 / (μ * ν)) * (J (X (X Φ)) + J (Y (Y Φ))) := by
  intro L ψ X Y w J
  have hL : 0 < L := sq_pos_of_pos hE
  have hI := inv_pos.mpr hL
  let t := truncatedInclination tile E Λ
  have mt : Measurable t := (measurable_tileField tile disj _).comp
    (continuous_id.const_smul L).measurable
  have cap (p : Point) : 0 ≤ t p ∧ t p ≤ 2 * Λ := by
    by_cases h : ∃ i, L • p ∈ (tile i).openTile
    · obtain ⟨i, hi⟩ := h
      dsimp only [t, truncatedInclination]
      rw [tileField_of_mem _ disj _ hi]
      split
      · exact ⟨(tile i).inclination_nonneg, by assumption⟩
      · exact ⟨le_rfl, by positivity⟩
    · dsimp only [t, truncatedInclination]
      rw [tileField_of_outside tile _ (not_exists.mp h)]
      exact ⟨le_rfl, by positivity⟩
  have ht (p : Point) : truncatedInclination tile 1 Λ (L • p) = t p := by
    simp only [truncatedInclination, t, L, one_pow, one_smul]
  have scale (p : Point) : L⁻¹ • (L • p) = p := inv_smul_smul₀ hL.ne' p
  have h₁ (u p : Point) : ‖directional u ψ (L • p)‖ = L⁻¹ * ‖directional u Φ p‖ := by
    rw [show directional u ψ (L • p) = _ from directional_dilation u
      (cs.differentiable (by norm_num)) L⁻¹ (L • p), scale, norm_smul, Real.norm_of_nonneg hI.le]
  have h₂ (u v p : Point) : ‖directional v (directional u ψ) (L • p)‖ =
      (L⁻¹) ^ 2 * ‖directional v (directional u Φ) p‖ := by
    rw [show directional v (directional u ψ) (L • p) = _ from second_dilation u v cs L⁻¹ (L • p),
      scale, norm_smul, Real.norm_of_nonneg (sq_nonneg _)]
  have C₁ (v : Point) : ContDiff ℝ 1 (directional v Φ) :=
    (cs.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
  have C₂ (v u : Point) : Continuous (directional v (directional u Φ)) :=
    continuous_directional v (C₁ u)
  let x (p : Point) := t p * ‖X Φ p‖
  let y (p : Point) := t p * ‖Y Φ p‖
  let xx (p : Point) := t p * ‖X (X Φ) p‖
  let yy (p : Point) := t p * ‖Y (Y Φ) p‖
  let xy (p : Point) := ‖Y (X Φ) p‖
  have mx : Measurable x := mt.mul (C₁ _).continuous.norm.measurable
  have my : Measurable y := mt.mul (C₁ _).continuous.norm.measurable
  have mxx : Measurable xx := mt.mul (C₂ _ _).norm.measurable
  have myy : Measurable yy := mt.mul (C₂ _ _).norm.measurable
  have mxy : Measurable xy := (C₂ _ _).norm.measurable
  have posx (p : Point) : 0 ≤ x p := mul_nonneg (cap p).1 (norm_nonneg _)
  have posy (p : Point) : 0 ≤ y p := mul_nonneg (cap p).1 (norm_nonneg _)
  have posxx (p : Point) : 0 ≤ xx p := mul_nonneg (cap p).1 (norm_nonneg _)
  have posyy (p : Point) : 0 ≤ yy p := mul_nonneg (cap p).1 (norm_nonneg _)
  let g (p : Point) := 16 * L / ν * x p + 32 * L * Λ / ν * y p +
    16 * L / μ * y p + 32 * L * Λ / μ * x p + 17 / (μ * ν) * xy p +
    16 / (μ * ν) * (xx p + yy p)
  let gb (z : Point) := 1 / (μ * ν) * ‖Y (X ψ) z‖ +
    tileDerivativeError μ ν (truncatedInclination tile 1 Λ z) ψ z
  have pbound (p : Point) : L ^ 2 * gb (L • p) ≤ g p := by
    have ht₂ : t p ^ 2 ≤ 2 * Λ * t p := by
      simpa only [sq] using mul_le_mul_of_nonneg_right (cap p).2 (cap p).1
    have hxx := mul_le_mul_of_nonneg_right ht₂
      (show 0 ≤ (16 * L / μ) * ‖X Φ p‖ by positivity)
    have hyy := mul_le_mul_of_nonneg_right ht₂
      (show 0 ≤ (16 * L / ν) * ‖Y Φ p‖ by positivity)
    dsimp only [gb, g, x, y, xx, yy, xy, X, Y, tileDerivativeError] at hxx hyy ⊢
    rw [ht]
    simp only [h₁, h₂]
    field_simp [hL.ne', hμ.ne', hν.ne'] at hxx hyy ⊢
    nlinarith only [mul_le_mul_of_nonneg_right hxx (show 0 ≤ 16 * L * ν by positivity),
      mul_le_mul_of_nonneg_right hyy (show 0 ≤ 16 * L * μ by positivity)]
  have intg : (∫⁻ p, ENNReal.ofReal (g p)) = ENNReal.ofReal (16 * L / ν) * J (X Φ) +
      ENNReal.ofReal (32 * L * Λ / ν) * J (Y Φ) + ENNReal.ofReal (16 * L / μ) * J (Y Φ) +
      ENNReal.ofReal (32 * L * Λ / μ) * J (X Φ) +
      ENNReal.ofReal (17 / (μ * ν)) * (∫⁻ p, ‖Y (X Φ) p‖ₑ) +
      ENNReal.ofReal (16 / (μ * ν)) * (J (X (X Φ)) + J (Y (Y Φ))) := by
    have expand (p : Point) : ENNReal.ofReal (g p) =
        ENNReal.ofReal (16 * L / ν) * ENNReal.ofReal (x p) +
        ENNReal.ofReal (32 * L * Λ / ν) * ENNReal.ofReal (y p) +
        ENNReal.ofReal (16 * L / μ) * ENNReal.ofReal (y p) +
        ENNReal.ofReal (32 * L * Λ / μ) * ENNReal.ofReal (x p) +
        ENNReal.ofReal (17 / (μ * ν)) * ENNReal.ofReal (xy p) +
        ENNReal.ofReal (16 / (μ * ν)) * (ENNReal.ofReal (xx p) + ENNReal.ofReal (yy p)) := by
      have := posx p; have := posy p; have := posxx p; have := posyy p
      have : 0 ≤ xy p := norm_nonneg _
      simp (disch := positivity) only [g, ENNReal.ofReal_add, ENNReal.ofReal_mul]
    simp_rw [expand]
    simp (disch := fun_prop) only [lintegral_add_left,
      lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
    simp only [x, y, xx, yy, xy, ENNReal.ofReal_mul (cap _).1, ofReal_norm, J, w, t]
  apply le_trans _ intg.le
  rw [← lintegral_const_mul' _ _ ENNReal.ofReal_ne_top, ← lintegral_add_left]
  · rw [lintegral_dilate hL]
    apply lintegral_mono fun p => ?_
    rw [← ofReal_norm, ← ENNReal.ofReal_mul (by positivity),
      ← ENNReal.ofReal_add (by positivity)
        (tileDerivativeError_nonneg hμ.le hν.le ((ht p).symm ▸ (cap p).1) _ _),
      ← ENNReal.ofReal_mul (sq_nonneg _)]
    exact ENNReal.ofReal_le_ofReal (pbound p)
  · have cp : ContDiff ℝ 2 ψ := cs.comp (contDiff_id.const_smul L⁻¹)
    have cx : ContDiff ℝ 1 (X ψ) :=
      (cp.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const
    exact measurable_const.mul (continuous_directional _ cx).measurable.eNorm

end SquarePacking.Fourier
