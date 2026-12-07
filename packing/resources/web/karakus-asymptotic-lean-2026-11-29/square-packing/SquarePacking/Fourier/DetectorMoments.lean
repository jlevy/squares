module

public import SquarePacking.Fourier.PhaseTranslation

/-! # The finite Fourier sum of the spatially smoothed packing detector -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking.Fourier

/-- Integrating the product Fejér kernel costs the pure-mode mass times the
mass of the measure, plus a uniform bound on the nonzero mixed moments. -/
theorem integral_fejer_product_le {α : Type*} [MeasurableSpace α] (μ : Measure α)
    [IsFiniteMeasure μ] {M : ℕ} (hM : 0 < M) {z w : α → ℂ} (mz : Measurable z)
    (mw : Measurable w) (hz : ∀ᵐ x ∂μ, ‖z x‖ = 1) (hw : ∀ᵐ x ∂μ, ‖w x‖ = 1)
    {B : ℝ} (hB : 0 ≤ B) (bound : ∀ m ∈ frequencies M, ∀ n ∈ frequencies M,
      m ≠ 0 → n ≠ 0 → ‖∫ x, z x ^ m * w x ^ n ∂μ‖ ≤ B) :
    (∫⁻ x, ENNReal.ofReal (fejer M (z x) * fejer M (w x)) ∂μ) ≤
      ENNReal.ofReal ((2 / M - 1 / (M : ℝ) ^ 2) * μ.real univ + B) := by
  let D (x : α) := fejer M (z x) * fejer M (w x)
  let c (m n : ℤ) := fejerCoeff M m * fejerCoeff M n
  let u (m n : ℤ) (x : α) := z x ^ m * w x ^ n
  let I (m n : ℤ) := ∫ x, u m n x ∂μ
  have hc (m n : ℤ) : 0 ≤ c m n := by unfold c fejerCoeff; positivity
  have hu (m n : ℤ) : ∀ᵐ x ∂μ, ‖u m n x‖ ≤ 1 := by
    filter_upwards [hz, hw] with x hx hy
    simp only [u, norm_mul, norm_zpow, hx, hy, one_zpow, mul_one, le_refl]
  have iu (m n : ℤ) : Integrable (u m n) μ := Integrable.of_bound
    (((mz.pow_const m).mul (mw.pow_const n)).aestronglyMeasurable) 1 (hu m n)
  have hd : ∀ᵐ x ∂μ, 0 ≤ D x ∧ D x ≤ 1 := by
    filter_upwards [hz, hw] with x hx hy
    obtain ⟨hz₀, hz₁⟩ := fejer_bounds M hx.le
    obtain ⟨hw₀, hw₁⟩ := fejer_bounds M hy.le
    exact ⟨mul_nonneg hz₀ hw₀, (mul_le_of_le_one_right hz₀ hw₁).trans hz₁⟩
  have iD : Integrable D μ := Integrable.of_bound
    (((continuous_fejer M).measurable.comp mz).mul
      ((continuous_fejer M).measurable.comp mw)).aestronglyMeasurable 1 (by
        filter_upwards [hd] with x hx
        simpa only [Real.norm_eq_abs, abs_of_nonneg hx.1] using hx.2)
  have he : (fun x => (D x : ℂ)) =ᵐ[μ] fun x =>
      ∑ m ∈ frequencies M, ∑ n ∈ frequencies M, (c m n : ℂ) * u m n x := by
    filter_upwards [hz, hw] with x hx hy
    dsimp only [D]
    rw [Complex.ofReal_mul, fejer_expansion M hx, fejer_expansion M hy, Finset.sum_mul]
    apply Finset.sum_congr rfl
    intro m _
    rw [Finset.mul_sum]
    exact Finset.sum_congr rfl fun n _ => by simp only [c, u, Complex.ofReal_mul]; ring
  have he' : Complex.ofReal (∫ x, D x ∂μ) =
      ∑ m ∈ frequencies M, ∑ n ∈ frequencies M, (c m n : ℂ) * I m n := by
    rw [← integral_complex_ofReal, integral_congr_ae he, integral_finsetSum]
    · apply Finset.sum_congr rfl
      intro m _
      rw [integral_finsetSum]
      · simp only [integral_const_mul, I]
      · exact fun n _ => (iu m n).const_mul _
    · exact fun m _ => integrable_finsetSum _ fun n _ => (iu m n).const_mul _
  have coeff : (∑ m ∈ frequencies M, ∑ n ∈ frequencies M, c m n) = 1 := by
    simp only [c, ← Finset.mul_sum, sum_fejerCoeff hM, mul_one]
  have hpoint (m : ℤ) (hm : m ∈ frequencies M) (n : ℤ) (hn : n ∈ frequencies M) :
      ‖(c m n : ℂ) * I m n‖ ≤
        (if m = 0 ∨ n = 0 then c m n else 0) * μ.real univ + c m n * B := by
    rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (hc m n)]
    by_cases hp : m = 0 ∨ n = 0
    · rw [ite_eq_left hp]
      apply (mul_le_mul_of_nonneg_left _ (hc m n)).trans
        (le_add_of_nonneg_right (mul_nonneg (hc m n) hB))
      simpa only [one_mul] using norm_integral_le_of_norm_le_const (hu m n)
    · simp only [ite_eq_right hp, zero_mul, zero_add]
      exact mul_le_mul_of_nonneg_left (bound m hm n hn (fun h => hp (.inl h))
        (fun h => hp (.inr h))) (hc m n)
  rw [← ofReal_integral_eq_lintegral_ofReal iD (hd.mono fun _ h => h.1)]
  apply ENNReal.ofReal_le_ofReal
  calc
    (∫ x, D x ∂μ) = ‖Complex.ofReal (∫ x, D x ∂μ)‖ := by
      rw [Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (integral_nonneg_of_ae
        (hd.mono fun _ h => h.1))]
    _ ≤ ∑ m ∈ frequencies M, ∑ n ∈ frequencies M, ‖(c m n : ℂ) * I m n‖ := by
      rw [he']
      exact (norm_sum_le ..).trans (Finset.sum_le_sum fun _ _ => norm_sum_le ..)
    _ ≤ _ := (Finset.sum_le_sum fun m hm => Finset.sum_le_sum fun n hn =>
      hpoint m hm n hn).trans_eq (by
        simp only [Finset.sum_add_distrib, ← Finset.sum_mul]
        rw [coeff, one_mul, ← fejer_pure_mode_mass hM])

/-- Mixed coefficient after translating only the position coordinate. -/
def translatedMoment (ν : Measure (Point × (ℂ × ℂ))) (κ : Measure Point)
    (Z : Point → ℂ × ℂ) (m n : ℤ) : ℂ :=
  ∫ x : (Point × (ℂ × ℂ)) × Point,
    (x.1.2.1 / (Z (x.1.1 + x.2)).1) ^ m * (x.1.2.2 / (Z (x.1.1 + x.2)).2) ^ n ∂ν.prod κ

/-- The detector in §7 obeys the finite moment estimate for any spatial
probability kernel, using the same fixed phase at every translation. -/
theorem smoothed_detector_le_of_moments (ν : Measure (Point × (ℂ × ℂ))) [IsFiniteMeasure ν]
    (κ : Measure Point) [IsProbabilityMeasure κ] {M : ℕ} (hM : 0 < M)
    {Z : Point → ℂ × ℂ} (mZ : Measurable Z) (hZ : ∀ p, ‖(Z p).1‖ = 1 ∧ ‖(Z p).2‖ = 1)
    (hν : ∀ᵐ q ∂ν, ‖q.2.1‖ = 1 ∧ ‖q.2.2‖ = 1) {B : ℝ} (hB : 0 ≤ B)
    (bound : ∀ m ∈ frequencies M, ∀ n ∈ frequencies M, m ≠ 0 → n ≠ 0 →
      ‖translatedMoment ν κ Z m n‖ ≤ B) :
    (∫⁻ q, smoothedPhaseDetector κ M Z q ∂ν) ≤
      ENNReal.ofReal ((2 / M - 1 / (M : ℝ) ^ 2) * ν.real univ + B) := by
  let μ := ν.prod κ
  let pos (x : (Point × (ℂ × ℂ)) × Point) := x.1.1 + x.2
  let z (x : (Point × (ℂ × ℂ)) × Point) := x.1.2.1 / (Z (pos x)).1
  let w (x : (Point × (ℂ × ℂ)) × Point) := x.1.2.2 / (Z (pos x)).2
  have mp : Measurable pos := measurable_fst.fst.add measurable_snd
  have mz : Measurable z := measurable_fst.snd.fst.div ((mZ.comp mp).fst)
  have mw : Measurable w := measurable_fst.snd.snd.div ((mZ.comp mp).snd)
  have hz : ∀ᵐ x ∂μ, ‖z x‖ = 1 ∧ ‖w x‖ = 1 := by
    filter_upwards [Measure.quasiMeasurePreserving_fst.ae hν] with x hx
    exact ⟨by simp only [z, norm_div, hx.1, (hZ _).1, div_one],
      by simp only [w, norm_div, hx.2, (hZ _).2, div_one]⟩
  have h := integral_fejer_product_le μ hM mz mw (hz.mono fun _ h => h.1)
    (hz.mono fun _ h => h.2) hB bound
  have mD : Measurable (fun x => ENNReal.ofReal (fejer M (z x) * fejer M (w x))) :=
    (((continuous_fejer M).measurable.comp mz).mul
      ((continuous_fejer M).measurable.comp mw)).ennreal_ofReal
  dsimp only [μ] at h
  rw [lintegral_prod _ mD.aemeasurable] at h
  have mass : (ν.prod κ) univ = ν univ := by
    rw [← univ_prod_univ, Measure.prod_prod, measure_univ (μ := κ), mul_one]
  simpa only [μ, Measure.real_def, mass, smoothedPhaseDetector, phaseDetector, z, w, pos] using h

end SquarePacking.Fourier
