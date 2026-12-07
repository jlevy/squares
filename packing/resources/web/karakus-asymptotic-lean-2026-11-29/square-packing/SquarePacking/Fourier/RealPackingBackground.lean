module

public import SquarePacking.Fourier.RealModeVariation
public import SquarePacking.Fourier.PackingBackground

/-! # The Fourier background contribution on the original real rectangle -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking.Fourier

universe u

theorem exists_real_packing_background_bound :
    ∃ K > (0 : ℝ), ∀ (ι : Type u) [Fintype ι] {a b : ℝ} (P : Packing ι a b),
      1 ≤ a → 1 ≤ b → 1 ≤ P.waste → ∀ {m n : ℤ}, m ≠ 0 → n ≠ 0 →
      ∀ {Λ S : ℝ}, 0 < Λ → Λ ≤ 1 → 0 ≤ S → ∀ {ψ : Point → ℂ}, ContDiff ℝ 2 ψ →
      (∀ p, ‖ψ p‖ ≤ 1) → (∀ p, ‖directional (1, 0) ψ p‖ ≤ S) →
      (∃ c : ℝ, ∀ p : Point, p.1 ≤ c ∨ p.2 ≤ c → ψ p = 1) →
      ‖∑ i, (saturationBump ((P.tile i).inclination / Λ) : ℝ) •
        ∫ p in (P.tile i).openTile, ψ p * mode n p.2 * mode m p.1‖ₑ ≤
      ENNReal.ofReal (K * (1 + S) * P.waste / Λ) +
        ENNReal.ofReal (8 / (|(m : ℝ)| * |(n : ℝ)|)) *
          ∫⁻ p, ‖directional (0, 1) (directional (1, 0) ψ) p‖ₑ := by
  obtain ⟨U, hU, comp⟩ := exists_background_comparison.{u}
  obtain ⟨V, hV, variation⟩ := exists_angularCutoff_variation.{u}
  refine ⟨U + 4 * V + 1, by positivity, ?_⟩
  intro ι _ a b P ha hb hE m n hm hn Λ S hΛ hΛ₁ hS ψ cs hψ hx inc
  let Q := P.realCompletion (zero_le_one.trans ha) (zero_le_one.trans hb)
  obtain ⟨c, hc⟩ := inc
  let C := angularCutoff Q.tiles Λ
  let f (p : Point) := ψ p * mode n p.2 * mode m p.1
  have cf : Continuous f := (cs.continuous.mul ((continuous_mode n).comp continuous_snd)).mul
    ((continuous_mode m).comp continuous_fst)
  have cC : ContDiff ℝ 1 C := (saturationBump.contDiff.comp
    ((contDiff_averagedInclination Q.tiles Q.disjoint).div_const Λ)).of_le (by simp)
  have hC (p : Point) : |C p| ≤ 1 := (abs_of_nonneg saturationBump.nonneg).le.trans
    saturationBump.le_one
  obtain ⟨ig, hg⟩ := variation _ Q.tiles Q.disjoint (Q.uncovered ▸ ENNReal.ofReal_ne_top) hΛ
  rw [Q.uncovered, ENNReal.toReal_ofReal (zero_le_one.trans hE)] at hg
  have bg := real_background_of_incoming ha hb hm hn cC cs hC hψ hS hx hc ig
  have eqn : (∫ p in rect a b, C p • f p) =
      ∫ p in rect a b, (C p : ℂ) * ψ p * mode n p.2 * mode m p.1 := by
    apply setIntegral_congr_fun (measurableSet_Icc.prod measurableSet_Icc)
    intro p _
    simp only [f, Complex.real_smul, mul_assoc]
  rw [← eqn, ← ofReal_integral_eq_lintegral_ofReal ig (ae_of_all _ fun _ => norm_nonneg _)] at bg
  have cmp := comp ι P Q hΛ hΛ₁ f cf (fun p => by simpa [f] using hψ p)
  apply (cmp.trans (add_le_add le_rfl bg)).trans
  let J := ENNReal.ofReal (8 / (|(m : ℝ)| * |(n : ℝ)|)) *
    ∫⁻ p, ‖directional (0, 1) (directional (1, 0) ψ) p‖ₑ
  calc
    _ ≤ ENNReal.ofReal (U / Λ) * ENNReal.ofReal P.waste +
        (J + ENNReal.ofReal (4 * (1 + S)) * ENNReal.ofReal (V / Λ * P.waste) + 1) := by gcongr
    _ = (ENNReal.ofReal (U / Λ) * ENNReal.ofReal P.waste +
        ENNReal.ofReal (4 * (1 + S)) * ENNReal.ofReal (V / Λ * P.waste) + 1) + J := by ac_rfl
    _ ≤ _ := by
      apply add_le_add _ (le_refl J)
      rw [← ENNReal.ofReal_mul (div_nonneg hU.le hΛ.le),
        ← ENNReal.ofReal_mul (by positivity : 0 ≤ 4 * (1 + S)),
        ← ENNReal.ofReal_add (by positivity) (by positivity), ← ENNReal.ofReal_one,
        ← ENNReal.ofReal_add (by positivity) zero_le_one]
      apply ENNReal.ofReal_le_ofReal
      have E₀ : 0 ≤ P.waste := zero_le_one.trans hE
      have one : 1 ≤ P.waste / Λ := (one_le_div hΛ).mpr (hΛ₁.trans hE)
      calc
        _ ≤ (U + 4 * (1 + S) * V + 1) * (P.waste / Λ) := by
          linarith only [one, show (U + 4 * (1 + S) * V + 1) * (P.waste / Λ) =
            U / Λ * P.waste + 4 * (1 + S) * (V / Λ * P.waste) + P.waste / Λ by ring]
        _ ≤ ((U + 4 * V + 1) * (1 + S)) * (P.waste / Λ) := by
          gcongr
          nlinarith [mul_nonneg hU.le hS]
        _ = _ := by ring

end SquarePacking.Fourier
