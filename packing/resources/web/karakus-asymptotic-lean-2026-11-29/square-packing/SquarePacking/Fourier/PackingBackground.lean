module

public import SquarePacking.Fourier.AngularCutoff
public import SquarePacking.Fourier.Rectangle
public import SquarePacking.Geometry.PlaneCompletion
import SquarePacking.Fourier.DetectorMeasure

/-! # The complete mixed-frequency background estimate on the packing rectangle -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

theorem Packing.integral_rect_weightDensity_smul {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (w : ι → ℝ) {f : Point → ℂ} (hf : Continuous f) :
    (∫ p in rect a b, P.weightDensity w p • f p) =
      ∑ i, w i • ∫ p in (P.tile i).openTile, f p := by
  classical
  have hi (i : ι) := (P.tile i).isOpen_openTile.measurableSet
  have sub (i : ι) := (P.tile i).openTile_subset_closedTile.trans (P.contained i)
  have he (p : Point) : P.weightDensity w p • f p =
      ∑ i, (P.tile i).openTile.indicator (fun z => w i • f z) p := by
    rw [weightDensity, Finset.sum_smul]
    apply Finset.sum_congr rfl
    intro i _
    by_cases hp : p ∈ (P.tile i).openTile <;> simp [hp]
  simp_rw [he]
  rw [integral_finsetSum]
  · apply Finset.sum_congr rfl
    intro i _
    rw [setIntegral_indicator (hi i), inter_eq_right.mpr (sub i), integral_smul]
  · intro i _
    apply Integrable.integrableOn
    rw [integrable_indicator_iff (hi i)]
    exact (((continuous_const (y := w i)).smul hf).continuousOn.integrableOn_compact
      (P.tile i).isCompact_closedTile).mono_set (P.tile i).openTile_subset_closedTile

theorem Packing.tileCutoff_on_rect_of_completion {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) {κ : Type*} (Q : P.PlaneCompletion κ)
    (Λ : ℝ) {p : Point} (hp : p ∈ rect a b) :
    tileCutoff Q.tiles Λ p =
      P.weightDensity (fun i => saturationBump ((P.tile i).inclination / Λ)) p := by
  by_cases h : ∃ i, p ∈ (P.tile i).openTile
  · obtain ⟨i, hi⟩ := h
    rw [tileCutoff, tileField_of_mem _ Q.disjoint _ (i := Sum.inl i) hi,
      P.weightDensity_of_mem _ hi]
    rfl
  · rw [P.weightDensity_of_outside _ (not_exists.mp h), tileCutoff]
    apply tileField_of_outside
    rintro (i | z)
    · exact not_exists.mp h i
    · exact fun hx => disjoint_left.mp (Q.outside z) hx hp

theorem Packing.tileCutoff_on_rect {ι : Type*} [Fintype ι] {a b : ℕ} (P : Packing ι a b)
    (Λ : ℝ) {p : Point} (hp : p ∈ rect a b) :
    tileCutoff P.gridCompletion Λ p =
      P.weightDensity (fun i => saturationBump ((P.tile i).inclination / Λ)) p :=
  P.tileCutoff_on_rect_of_completion P.integerCompletion Λ hp

namespace Fourier

universe u

/-- Replacing the tile cutoff by its smooth version costs at most a constant
times the physical waste divided by the transition width. -/
theorem exists_background_comparison :
    ∃ U > (0 : ℝ), ∀ (ι : Type u) [Fintype ι] {a b : ℝ} (P : Packing ι a b)
      {κ : Type} (Q : P.PlaneCompletion κ) {Λ : ℝ}, 0 < Λ → Λ ≤ 1 →
      ∀ (f : Point → ℂ), Continuous f → (∀ p, ‖f p‖ ≤ 1) →
      ‖∑ i, (saturationBump ((P.tile i).inclination / Λ) : ℝ) •
        ∫ p in (P.tile i).openTile, f p‖ₑ ≤ ENNReal.ofReal (U / Λ) * ENNReal.ofReal P.waste +
          ‖∫ p in rect a b, angularCutoff Q.tiles Λ p • f p‖ₑ := by
  obtain ⟨U, hU, comp⟩ := exists_cutoff_weighted_comparison.{u}
  refine ⟨U, hU, ?_⟩
  intro ι _ a b P κ Q Λ hΛ hΛ₁ f cf hf
  let tile := Q.tiles
  let C := angularCutoff tile Λ
  let w (i : ι) := saturationBump ((P.tile i).inclination / Λ)
  have cC : ContDiff ℝ 1 C :=
    (saturationBump.contDiff.comp
      ((contDiff_averagedInclination tile Q.disjoint).div_const Λ)).of_le (by simp)
  have hiw : IntegrableOn (fun p => P.weightDensity w p • f p) (rect a b) := by
    apply Integrable.integrableOn
    apply ((P.integrable_weightDensity w).norm).mono'
      (((P.measurable_weightDensity w).smul cf.measurable).aestronglyMeasurable)
    exact ae_of_all _ fun p => (norm_smul (P.weightDensity w p) (f p)).le.trans
      (mul_le_of_le_one_right (norm_nonneg _) (hf p))
  have hiC : IntegrableOn (fun p => C p • f p) (rect a b) :=
    (cC.continuous.smul cf).continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
  let R := rect a b
  have hcmp := comp _ tile Q.disjoint hΛ hΛ₁ R f hf
  have heq : (∫ p in R, (tileCutoff tile Λ p - C p) • f p) =
      (∫ p in R, P.weightDensity w p • f p) - ∫ p in R, C p • f p := by
    rw [← integral_sub hiw hiC]
    apply setIntegral_congr_fun (measurableSet_Icc.prod measurableSet_Icc)
    intro p hp
    change (tileCutoff Q.tiles Λ p - C p) • f p = _
    rw [P.tileCutoff_on_rect_of_completion Q Λ hp, sub_smul]
  change ‖∫ p in R, (tileCutoff tile Λ p - C p) • f p‖ₑ ≤ _ at hcmp
  rw [heq, Q.uncovered] at hcmp
  change ‖∑ i, w i • ∫ p in (P.tile i).openTile, f p‖ₑ ≤ _
  rw [← P.integral_rect_weightDensity_smul w cf]
  exact (show ‖∫ p in R, P.weightDensity w p • f p‖ₑ ≤ _ from
    (le_of_eq (congrArg _ (sub_add_cancel (∫ p in R, P.weightDensity w p • f p)
      (∫ p in R, C p • f p)).symm)).trans (eNorm_add_le ..)).trans (add_le_add hcmp le_rfl)

/-- The physical background contribution of all original tiles. Division by
the squared waste gives the normalized estimate in §6. -/
theorem exists_packing_background_bound :
    ∃ K : ℝ, 0 < K ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℕ} (P : Packing ι a b)
      {m n : ℤ}, m ≠ 0 → n ≠ 0 → ∀ {Λ S : ℝ}, 0 < Λ → Λ ≤ 1 → 0 ≤ S →
      ∀ {ψ : Point → ℂ}, ContDiff ℝ 2 ψ → (∀ p, ‖ψ p‖ ≤ 1) →
      (∀ p, ‖directional (1, 0) ψ p‖ ≤ S) →
      ‖∑ i, (saturationBump ((P.tile i).inclination / Λ) : ℝ) •
        (∫ p in (P.tile i).openTile, ψ p * mode n p.2 * mode m p.1)‖ₑ ≤
      ENNReal.ofReal (K * (1 + S) * P.waste / Λ) +
        ENNReal.ofReal (1 / (|(m : ℝ)| * |(n : ℝ)|)) *
          ∫⁻ p, ‖directional (0, 1) (directional (1, 0) ψ) p‖ₑ := by
  obtain ⟨U, hU, comp⟩ := exists_background_comparison.{u}
  obtain ⟨V, hV, variation⟩ := exists_angularCutoff_variation.{u}
  refine ⟨U + V, add_pos hU hV, ?_⟩
  intro ι _ a b P m n hm hn Λ S hΛ hΛ₁ hS ψ cψ hψ hx
  let tile := P.gridCompletion
  let C := angularCutoff tile Λ
  let w (i : ι) := saturationBump ((P.tile i).inclination / Λ)
  let f (p : Point) := ψ p * mode n p.2 * mode m p.1
  have cf : Continuous f := (cψ.continuous.mul ((continuous_mode n).comp continuous_snd)).mul
    ((continuous_mode m).comp continuous_fst)
  have hf (p : Point) : ‖f p‖ ≤ 1 := by simpa [f] using hψ p
  have hE := P.waste_nonneg (a := (a : ℝ)) (b := (b : ℝ)) (by positivity) (by positivity)
  have he := P.volume_gridCompletion_uncovered
  have hd := P.gridCompletion_disjoint
  have hfin := ne_top_of_le_ne_top ENNReal.ofReal_ne_top he.le
  have cC : ContDiff ℝ 1 C :=
    (saturationBump.contDiff.comp ((contDiff_averagedInclination tile hd).div_const Λ)).of_le
      (by simp)
  have hC (p : Point) : |C p| ≤ 1 := (abs_of_nonneg saturationBump.nonneg).le.trans
    saturationBump.le_one
  obtain ⟨ig, hg⟩ := variation _ tile hd hfin hΛ
  rw [he, ENNReal.toReal_ofReal hE] at hg
  have bg := rectangle_background_bound a b hm hn cC cψ hC hψ hS hx
  let R := rect a b
  have hcmp := comp ι P P.integerCompletion hΛ hΛ₁ f cf hf
  have hbgEq : (∫ p in R, C p • f p) =
      ∫ p in rect a b, (C p : ℂ) * ψ p * mode n p.2 * mode m p.1 := by
    apply setIntegral_congr_fun (measurableSet_Icc.prod measurableSet_Icc)
    intro p _
    simp only [f, Complex.real_smul, mul_assoc]
  rw [← hbgEq] at bg
  change ‖∑ i, w i • ∫ p in (P.tile i).openTile, f p‖ₑ ≤ _
  apply (hcmp.trans (add_le_add le_rfl bg)).trans
  rw [← ofReal_integral_eq_lintegral_ofReal ig (ae_of_all _ fun _ => norm_nonneg _)]
  calc
    _ ≤ ENNReal.ofReal (U / Λ) * ENNReal.ofReal P.waste +
        (ENNReal.ofReal (1 / (|(m : ℝ)| * |(n : ℝ)|)) *
          (∫⁻ p, ‖directional (0, 1) (directional (1, 0) ψ) p‖ₑ) +
          ENNReal.ofReal (S + 1) * ENNReal.ofReal (V / Λ * P.waste)) := by
      gcongr
    _ ≤ _ := by
      rw [add_comm (_ * (∫⁻ p, _)) _, ← add_assoc,
        ← ENNReal.ofReal_mul (div_nonneg hU.le hΛ.le),
        ← ENNReal.ofReal_mul (show 0 ≤ S + 1 by positivity),
        ← ENNReal.ofReal_add (by positivity) (by positivity)]
      refine add_le_add (ENNReal.ofReal_le_ofReal ?_) le_rfl
      calc
        _ = (U + (S + 1) * V) * (P.waste / Λ) := by ring
        _ ≤ ((U + V) * (1 + S)) * (P.waste / Λ) := by
          gcongr
          nlinarith [mul_nonneg hU.le hS]
        _ = _ := by ring

end Fourier
end SquarePacking
