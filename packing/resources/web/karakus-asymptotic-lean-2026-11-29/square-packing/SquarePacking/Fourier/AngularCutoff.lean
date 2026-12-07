module

public import SquarePacking.Transport.RescaledFields

/-! # Replacing the tile cutoff by the smooth background cutoff

On a tile the two cutoffs differ by at most a multiple of the local waste
divided by the cutoff scale. Integrating on the whole plane also charges
the uncovered area. This bounds the replacement against every bounded
Fourier weight, uniformly over the padded rectangle.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

def angularCutoff {ι : Type*} (tile : ι → UnitSquare) (Λ : ℝ) (p : Point) : ℝ :=
  saturationBump (averagedInclination tile p / Λ)

def tileCutoff {ι : Type*} (tile : ι → UnitSquare) (Λ : ℝ) : Point → ℝ :=
  tileField tile fun i => saturationBump ((tile i).inclination / Λ)

universe u

/-- Absolute integrated error in the packing-to-background comparison of §6. -/
theorem exists_cutoff_discrepancy :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ {Λ : ℝ}, 0 < Λ → Λ ≤ 1 →
      (∫⁻ p, ENNReal.ofReal |tileCutoff tile Λ p - angularCutoff tile Λ p|) ≤
        ENNReal.ofReal (C / Λ) * volume (⋃ i, (tile i).closedTile)ᶜ := by
  obtain ⟨_, D, _, hD, happ⟩ := exists_averagedInclination_bounds.{u}
  have hχ : ContDiff ℝ 1 (saturationBump : ℝ → ℝ) := saturationBump.contDiff
  obtain ⟨L, hLip⟩ := hχ.lipschitzWith_of_hasCompactSupport saturationBump.hasCompactSupport
    one_ne_zero
  let V := (diskArea 10).toReal
  let C := L * D * V + 1
  have hV : 0 ≤ V := ENNReal.toReal_nonneg
  refine ⟨C, by dsimp [C]; positivity, ?_⟩
  intro ι tile hd Λ hΛ hΛ₁
  let : Countable ι := countable_tiles tile hd
  let U := (⋃ i, (tile i).closedTile)ᶜ
  let A := (L : ℝ) * D / Λ
  have hA : 0 ≤ A := by dsimp [A]; positivity
  have hU : MeasurableSet U :=
    (MeasurableSet.iUnion fun i => (tile i).isClosed_closedTile.measurableSet).compl
  have hpt : ∀ᵐ p ∂volume, ENNReal.ofReal |tileCutoff tile Λ p - angularCutoff tile Λ p| ≤
      ENNReal.ofReal A * localWaste U 10 p + gapIndicator tile p := by
    filter_upwards [ae_openTile_or_uncovered tile] with p hp
    rcases hp with ⟨i, hi⟩ | hg
    · apply le_trans _ (le_add_of_nonneg_right bot_le)
      rw [tileCutoff, angularCutoff, tileField_of_mem tile hd _ hi,
        ← ENNReal.ofReal_toReal (localWaste_ne_top U 10 p), ← ENNReal.ofReal_mul hA]
      apply ENNReal.ofReal_le_ofReal
      have hh := hLip.dist_le_mul ((tile i).inclination / Λ) (averagedInclination tile p / Λ)
      rw [Real.dist_eq, Real.dist_eq, ← sub_div, abs_div, abs_of_pos hΛ,
        abs_sub_comm (tile i).inclination (averagedInclination tile p)] at hh
      have hl := (happ ι tile hd i p ((tile i).openTile_subset_closedTile hi)).2
      apply hh.trans
      calc
        _ ≤ (L : ℝ) * (D * (localWaste U 10 p).toReal / Λ) := by gcongr
        _ = A * (localWaste U 10 p).toReal := by dsimp [A]; ring
    · have hn (i : ι) : p ∉ (tile i).openTile := fun hi =>
        hg (mem_iUnion.mpr ⟨i, (tile i).openTile_subset_closedTile hi⟩)
      rw [tileCutoff, tileField_of_outside tile _ hn, zero_sub, abs_neg,
        abs_of_nonneg (show 0 ≤ angularCutoff tile Λ p from saturationBump.nonneg),
        gapIndicator, indicator_of_mem hg]
      exact (ENNReal.ofReal_le_one.mpr saturationBump.le_one).trans (le_add_of_nonneg_left bot_le)
  apply (lintegral_mono_ae hpt).trans
  rw [lintegral_add_right _ (measurable_gapIndicator tile), lintegral_const_mul' _ _
    ENNReal.ofReal_ne_top, lintegral_localWaste, gapIndicator, lintegral_indicator hU,
    setLIntegral_one,
    ← mul_assoc, ← add_one_mul, ← ENNReal.ofReal_toReal (diskArea_ne_top 10),
    ← ENNReal.ofReal_mul hA, ← ENNReal.ofReal_one,
    ← ENNReal.ofReal_add (mul_nonneg hA ENNReal.toReal_nonneg) zero_le_one]
  apply mul_le_mul_left (ENNReal.ofReal_le_ofReal ?_) _
  change A * V + 1 ≤ C / Λ
  rw [le_div_iff₀ hΛ]
  dsimp only [C, A]
  calc
    _ = L * D * V + Λ := by field_simp
    _ ≤ _ := by linarith

theorem exists_cutoff_weighted_comparison :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ {Λ : ℝ}, 0 < Λ → Λ ≤ 1 → ∀ (B : Set Point) (w : Point → ℂ), (∀ p, ‖w p‖ ≤ 1) →
      ‖∫ p in B, (tileCutoff tile Λ p - angularCutoff tile Λ p) • w p‖ₑ ≤
        ENNReal.ofReal (C / Λ) * volume (⋃ i, (tile i).closedTile)ᶜ := by
  obtain ⟨C, hC, hc⟩ := exists_cutoff_discrepancy.{u}
  refine ⟨C, hC, ?_⟩
  intro ι tile hd Λ hΛ hΛ₁ B w hw
  apply (eNorm_integral_le_lintegral_eNorm _).trans
  apply (lintegral_mono
    (g := fun p => ENNReal.ofReal |tileCutoff tile Λ p - angularCutoff tile Λ p|)
    fun p => ?_).trans ((setLIntegral_le_lintegral ..).trans (hc ι tile hd hΛ hΛ₁))
  rw [← ofReal_norm, norm_smul, Real.norm_eq_abs]
  exact ENNReal.ofReal_le_ofReal (mul_le_of_le_one_right (abs_nonneg _) (hw p))

/-- Total physical variation of the background cutoff. -/
theorem exists_angularCutoff_variation :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      volume (⋃ i, (tile i).closedTile)ᶜ ≠ ⊤ → ∀ {Λ : ℝ}, 0 < Λ →
      Integrable (fun p => ‖physicalGradient (angularCutoff tile Λ) p‖) ∧
      (∫ p, ‖physicalGradient (angularCutoff tile Λ) p‖) ≤
        C / Λ * (volume (⋃ i, (tile i).closedTile)ᶜ).toReal := by
  obtain ⟨D, hD, hgrad⟩ := exists_integral_orientationGradient_bound.{u}
  have hχ : ContDiff ℝ 1 (saturationBump : ℝ → ℝ) := saturationBump.contDiff
  obtain ⟨L, hLip⟩ := hχ.lipschitzWith_of_hasCompactSupport saturationBump.hasCompactSupport
    one_ne_zero
  refine ⟨(L + 1 : ℝ) * D, by positivity, ?_⟩
  intro ι tile hd hfin Λ hΛ
  let g := averagedInclination tile
  obtain ⟨hi, _, hb⟩ := hgrad ι tile hd hfin
  have hg := contDiff_averagedInclination tile hd
  have hh : ContDiff ℝ 1 (angularCutoff tile Λ) :=
    (saturationBump.contDiff.comp (hg.div_const Λ)).of_le (by simp)
  have hpt (p : Point) : ‖physicalGradient (angularCutoff tile Λ) p‖ ≤
      (L / Λ) * ‖physicalGradient g p‖ := by
    have ht := ((hχ.differentiable_one (g p / Λ)).hasDerivAt.comp
      (g p) ((hasDerivAt_id' (g p)).div_const Λ)).comp_hasFDerivAt p
      ((hg.differentiable (by simp) p).hasFDerivAt)
    have hdif : fderiv ℝ (angularCutoff tile Λ) p =
        (deriv saturationBump (g p / Λ) * (1 / Λ)) • fderiv ℝ g p := ht.fderiv
    rw [physicalGradient_of_smul hdif, norm_smul, Real.norm_eq_abs, abs_mul,
      abs_of_pos (one_div_pos.mpr hΛ)]
    apply mul_le_mul_of_nonneg_right _ (norm_nonneg _)
    simpa only [Real.norm_eq_abs, mul_one_div] using mul_le_mul_of_nonneg_right
      (norm_deriv_le_of_lipschitz hLip (x₀ := g p / Λ)) (one_div_pos.mpr hΛ).le
  have hi' := (hi.const_mul (L / Λ)).mono'
    (continuous_physicalGradient hh).norm.aestronglyMeasurable
    (ae_of_all _ fun p => by simpa only [norm_norm] using hpt p)
  refine ⟨hi', (integral_mono hi' (hi.const_mul (L / Λ)) hpt).trans ?_⟩
  rw [integral_const_mul]
  have hg' := (le_add_of_nonneg_right (integral_nonneg
    fun p => norm_nonneg (physicalGradient (averagedSlope tile) p))).trans hb
  calc
    _ ≤ (L / Λ) * (D * _) := by gcongr
    _ ≤ ((L + 1 : ℝ) / Λ) * (D * _) := by gcongr; linarith
    _ = _ := by ring

end SquarePacking
