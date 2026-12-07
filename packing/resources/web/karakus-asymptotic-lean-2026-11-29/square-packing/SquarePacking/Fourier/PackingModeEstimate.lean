module

public import SquarePacking.Fourier.PackingBackground
public import SquarePacking.Fourier.TileModeEstimate
public import SquarePacking.Fourier.WeightedConvolution

/-! # Summing the signed approximation over the original packing -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

def Packing.cutoffModeMoment {ι : Type*} [Fintype ι] {a b : ℝ} (P : Packing ι a b)
    (Λ : ℝ) (m n : ℤ) (ψ : Point → ℂ) : ℂ :=
  ∑ i, ((P.tile i).inclination ^ 2 * saturationBump ((P.tile i).inclination / Λ)) •
    (Fourier.centerMode (P.tile i) m n * ∫ p in (P.tile i).openTile, ψ p)

namespace Fourier

universe u

/-- Sum the tile errors for any disjoint plane completion. The background
term uses only the original finite packing. -/
theorem packing_mode_of_background {ι κ : Type*} [Fintype ι] {a b : ℝ} (P : Packing ι a b)
    (Q : P.PlaneCompletion κ) {m n : ℤ} (hm : m ≠ 0) (hn : n ≠ 0) {M Λ : ℝ}
    (hmM : |(m : ℝ)| ≤ M) (hnM : |(n : ℝ)| ≤ M) (hΛ : 0 < Λ) (hsmall : M * Λ ≤ 1 / 16)
    {ψ : Point → ℂ} (hs : ContDiff ℝ 2 ψ) (hψ : ∀ p, ‖ψ p‖ ≤ 1) {B : ℝ≥0∞}
    (hb : ‖∑ i, (saturationBump ((P.tile i).inclination / Λ) : ℝ) •
      ∫ p in (P.tile i).openTile, ψ p * mode n p.2 * mode m p.1‖ₑ ≤ B) :
    ‖P.cutoffModeMoment Λ m n ψ‖ₑ ≤ B + ENNReal.ofReal (260 * M * Λ * P.angularEnergy) +
      ∫⁻ p, ENNReal.ofReal (tileDerivativeError |(m : ℝ)| |(n : ℝ)|
        (truncatedInclination Q.tiles 1 Λ p) ψ p) := by
  classical
  let t (i : ι) := (P.tile i).inclination
  let χ (i : ι) := (saturationBump (t i / Λ) : ℝ)
  let A (i : ι) := ∫ p in (P.tile i).openTile, ψ p * planeMode m n p
  let B (i : ι) := t i ^ 2 • (centerMode (P.tile i) m n * ∫ p in (P.tile i).openTile, ψ p)
  let g (s : ℝ) := tileDerivativeError |(m : ℝ)| |(n : ℝ)| s ψ
  let w := truncatedInclination Q.tiles 1 Λ
  have ht (i : ι) : 0 ≤ t i := (P.tile i).inclination_nonneg
  have hM := (abs_nonneg _).trans hmM
  have cg (s : ℝ) : Continuous (g s) := continuous_tileDerivativeError _ _ _ hs
  have hg {s : ℝ} (hs' : 0 ≤ s) (p : Point) : 0 ≤ g s p :=
    tileDerivativeError_nonneg (abs_nonneg _) (abs_nonneg _) hs' ψ p
  have per (i : ι) : ‖χ i • (A i + B i)‖ₑ ≤ ENNReal.ofReal (260 * M * Λ * (t i) ^ 2) +
      ∫⁻ p in (P.tile i).openTile, ENNReal.ofReal (g (w p) p) := by
    by_cases htΛ : t i ≤ 2 * Λ
    · have hw (p : Point) (hp : p ∈ (P.tile i).openTile) : w p = t i := by
        simp only [w, truncatedInclination, one_pow, one_smul]
        rw [tileField_of_mem _ Q.disjoint _ (i := Sum.inl i) hp]
        exact ite_eq_left htΛ
      have hsmall' : M * t i ≤ 1 / 8 := by
        linarith [mul_le_mul_of_nonneg_left htΛ hM]
      have he := tile_mode_error (P.tile i) hm hn hmM hnM hsmall' hs hψ
      have ig : IntegrableOn (g (t i)) (P.tile i).openTile :=
        ((cg (t i)).continuousOn.integrableOn_compact (P.tile i).isCompact_closedTile
          ).mono_set (P.tile i).openTile_subset_closedTile
      have h₃ : 130 * M * (t i) ^ 3 ≤ 260 * M * Λ * (t i) ^ 2 := by
        nlinarith only [mul_le_mul_of_nonneg_right htΛ (mul_nonneg (mul_nonneg
          (by norm_num : (0 : ℝ) ≤ 130) hM) (sq_nonneg (t i)))]
      rw [← ofReal_norm, norm_smul, Real.norm_eq_abs, abs_of_nonneg (show 0 ≤ χ i from
        saturationBump.nonneg)]
      apply (ENNReal.ofReal_le_ofReal ((mul_le_of_le_one_left (norm_nonneg _)
        (show χ i ≤ 1 from saturationBump.le_one)).trans he)).trans
      rw [ENNReal.ofReal_add (mul_nonneg (mul_nonneg (by norm_num) hM) (pow_nonneg (ht i) 3))
          (integral_nonneg (hg (ht i))),
        ofReal_integral_eq_lintegral_ofReal ig (ae_of_all _ (hg (ht i)))]
      apply add_le_add (ENNReal.ofReal_le_ofReal h₃)
      apply le_of_eq
      apply setLIntegral_congr_fun (P.tile i).isOpen_openTile.measurableSet
      intro p hp
      exact congrArg (fun s => ENNReal.ofReal (g s p)) (hw p hp).symm
    · have hz : χ i = 0 := by
        apply saturationBump.zero_of_le_dist
        change 2 ≤ dist (t i / Λ) 0
        rw [Real.dist_0_eq_abs, abs_of_nonneg (div_nonneg (ht i) hΛ.le), le_div_iff₀ hΛ]
        exact le_of_not_ge htΛ
      simp [hz]
  have hsum := (eNorm_sum_le Finset.univ (fun i => χ i • (A i + B i))).trans
    (Finset.sum_le_sum fun i _ => per i)
  rw [Finset.sum_add_distrib, ← ENNReal.ofReal_sum_of_nonneg
    (fun i _ => by positivity), ← Finset.mul_sum,
    ← lintegral_biUnion_finset (fun i _ j _ hij => P.disjoint hij)
      (fun i _ => (P.tile i).isOpen_openTile.measurableSet)] at hsum
  have hsum' := hsum.trans (add_le_add le_rfl (setLIntegral_le_lintegral _ _))
  simp only [mul_assoc] at hb
  change ‖∑ i, χ i • A i‖ₑ ≤ _ at hb
  have heq : P.cutoffModeMoment Λ m n ψ =
      (∑ i, χ i • (A i + B i)) - ∑ i, χ i • A i := by
    simp only [smul_add, Finset.sum_add_distrib, add_sub_cancel_left]
    apply Finset.sum_congr rfl
    intro i _
    simp only [B, smul_smul]
    rw [mul_comm (χ i)]
  rw [heq]
  calc
    _ ≤ ‖∑ i, χ i • A i‖ₑ + ‖∑ i, χ i • (A i + B i)‖ₑ := by
      rw [add_comm]
      exact eNorm_sub_le
    _ ≤ _ := (add_le_add hb hsum').trans_eq (by
      simp only [add_assoc, mul_assoc, Packing.angularEnergy, t, w, g])

/-- A physical-space bound for the center-phase moment of the whole packing.
The mixed derivative is integrated on the plane. Pure derivatives have
the truncated inclination as their weight. -/
theorem exists_packing_mode_bound :
    ∃ K : ℝ, 0 < K ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℕ} (P : Packing ι a b)
      {m n : ℤ}, m ≠ 0 → n ≠ 0 → ∀ {M Λ S : ℝ}, |(m : ℝ)| ≤ M → |(n : ℝ)| ≤ M →
      0 < Λ → Λ ≤ 1 → M * Λ ≤ 1 / 16 → 0 ≤ S →
      ∀ {ψ : Point → ℂ}, ContDiff ℝ 2 ψ → (∀ p, ‖ψ p‖ ≤ 1) →
      (∀ p, ‖directional (1, 0) ψ p‖ ≤ S) →
      ‖P.cutoffModeMoment Λ m n ψ‖ₑ ≤
        ENNReal.ofReal (K * (1 + S) * P.waste / Λ) +
        ENNReal.ofReal (1 / (|(m : ℝ)| * |(n : ℝ)|)) *
          (∫⁻ p, ‖directional (0, 1) (directional (1, 0) ψ) p‖ₑ) +
        ENNReal.ofReal (260 * M * Λ * P.angularEnergy) +
          ∫⁻ p, ENNReal.ofReal (tileDerivativeError |(m : ℝ)| |(n : ℝ)|
            (truncatedInclination P.gridCompletion 1 Λ p) ψ p) := by
  obtain ⟨K, hK, background⟩ := exists_packing_background_bound.{u}
  refine ⟨K, hK, ?_⟩
  intro ι _ a b P m n hm hn M Λ S hmM hnM hΛ hΛ₁ hsmall hS ψ hs hψ hx
  exact packing_mode_of_background P P.integerCompletion hm hn hmM hnM hΛ hsmall hs hψ
    (background ι P hm hn hΛ hΛ₁ hS hs hψ hx)

end Fourier
end SquarePacking
