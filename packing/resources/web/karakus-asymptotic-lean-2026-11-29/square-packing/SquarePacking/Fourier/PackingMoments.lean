module

public import SquarePacking.Fourier.DetectorMoments
public import SquarePacking.Fourier.PackingModeEstimate

/-! # Identifying the detector moment with the normalized physical tile sum -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

local instance : Measure.IsAddHaarMeasure (volume : Measure Point) :=
  Measure.prod.instIsAddHaarMeasure (volume : Measure ℝ) (volume : Measure ℝ)

namespace Packing

variable {ι : Type*} [Fintype ι] {a b : ℝ} (P : Packing ι a b)

theorem ae_unit_centerPhase (w : ι → ℝ) :
    ∀ᵐ q ∂P.phaseEnergyMeasure w, ‖q.2.1‖ = 1 ∧ ‖q.2.2‖ = 1 := by
  apply (ae_map_iff P.measurable_phasePoint.aemeasurable
    ((measurable_snd.fst.norm (measurableSet_singleton (1 : ℝ))).inter
      (measurable_snd.snd.norm (measurableSet_singleton (1 : ℝ))))).2
  exact ae_of_all _ fun _ => ⟨norm_gridPhase _, norm_gridPhase _⟩

/-- Unfolding the measure on position and center phase gives the exact
physical normalization by the squared waste. -/
theorem integral_cutoff_centerMode {Λ : ℝ} (hE : 0 < P.waste) (m n : ℤ)
    {Φ : Point → ℂ} (mΦ : Measurable Φ) (hΦ : ∀ p, ‖Φ p‖ ≤ 1) :
    (∫ q, q.2.1 ^ m * q.2.2 ^ n * Φ q.1 ∂P.cutoffPhaseMeasure Λ) =
      (P.waste ^ 2)⁻¹ • P.cutoffModeMoment Λ m n (fun z => Φ ((P.waste ^ 2)⁻¹ • z)) := by
  classical
  let L := P.waste ^ 2
  have hL : 0 < L := sq_pos_of_pos hE
  let w (i : ι) := (P.tile i).inclination ^ 2 * saturationBump ((P.tile i).inclination / Λ)
  let f (p : Point) := (P.centerPhase p).1 ^ m * (P.centerPhase p).2 ^ n * Φ (L⁻¹ • p)
  have hw (p : Point) : 0 ≤ P.spreadDensity w p := mul_nonneg hL.le
    (Finset.sum_nonneg fun i _ => indicator_nonneg (fun _ _ => mul_nonneg
      (sq_nonneg _) saturationBump.nonneg) _)
  have mp : Measurable (fun p : Point => L⁻¹ • p) := (continuous_id.const_smul L⁻¹).measurable
  have mD : Measurable (fun q : Point × (ℂ × ℂ) => q.2.1 ^ m * q.2.2 ^ n * Φ q.1) :=
    ((measurable_snd.fst.pow_const _).mul (measurable_snd.snd.pow_const _)).mul
      (mΦ.comp measurable_fst)
  change (∫ q, _ ∂P.phaseEnergyMeasure w) = _
  rw [phaseEnergyMeasure, integral_map_of_stronglyMeasurable P.measurable_phasePoint
    mD.stronglyMeasurable, integral_withDensity_eq_integral_toReal_smul
    (P.measurable_spreadDensity w).ennreal_ofReal (ae_of_all _ fun _ => ENNReal.ofReal_lt_top)]
  have eqn (p : Point) : (ENNReal.ofReal (P.spreadDensity w p)).toReal •
      ((P.phasePoint p).2.1 ^ m * (P.phasePoint p).2.2 ^ n * Φ (P.phasePoint p).1) =
      L • (P.weightDensity w (L • p) • f (L • p)) := by
    rw [ENNReal.toReal_ofReal (hw p)]
    simp only [spreadDensity, phasePoint, rescaleField, f, L, smul_smul,
      inv_mul_cancel₀ hL.ne', one_smul]
  simp_rw [eqn]
  have hdim : Module.finrank ℝ Point = 2 := by simp [Point, Module.finrank_prod]
  rw [integral_smul, Measure.integral_comp_smul_of_nonneg volume
    (fun p => P.weightDensity w p • f p) L (hR := hL.le), hdim, smul_smul,
    show L * (L ^ 2)⁻¹ = L⁻¹ by field_simp]
  apply congrArg (L⁻¹ • ·)
  let F (i : ι) (p : Point) := w i • (Fourier.centerMode (P.tile i) m n * Φ (L⁻¹ • p))
  have he (p : Point) : P.weightDensity w p • f p = ∑ i, (P.tile i).openTile.indicator (F i) p := by
    rw [weightDensity, Finset.sum_smul]
    apply Finset.sum_congr rfl
    intro i _
    by_cases hp : p ∈ (P.tile i).openTile
    · simp only [indicator_of_mem hp, f, P.centerPhase_of_mem hp, F, Fourier.centerMode,
        Fourier.planeMode, Fourier.mode_int_eq_zpow]
      rw [mul_comm (gridPhase ((P.tile i).center.1 - 1 / 2) ^ m)]
    · simp [hp]
  simp_rw [he]
  rw [integral_finsetSum]
  · apply Finset.sum_congr rfl
    intro i _
    rw [integral_indicator (P.tile i).isOpen_openTile.measurableSet]
    simp only [F, integral_smul, integral_const_mul]
    rfl
  · intro i _
    apply (integrable_indicator_iff (P.tile i).isOpen_openTile.measurableSet).mpr
    let : IsFiniteMeasure (volume.restrict (P.tile i).openTile) :=
      ⟨by simp only [Measure.restrict_apply_univ, UnitSquare.volume_openTile, ENNReal.one_lt_top]⟩
    have mF : Measurable (F i) := (measurable_const (a := w i)).smul
      ((measurable_const (a := Fourier.centerMode (P.tile i) m n)).mul (mΦ.comp mp))
    apply Integrable.of_bound mF.aestronglyMeasurable ‖w i‖
    apply ae_of_all
    intro p
    simp only [F, norm_smul, norm_mul, Fourier.centerMode, Fourier.norm_planeMode, one_mul]
    exact mul_le_of_le_one_right (norm_nonneg _) (hΦ _)

end Packing

namespace Fourier

/-- The scalar coefficient field left by the spatial translation. -/
def averagedInverseMode (κ : Measure Point) (Z : Point → ℂ × ℂ) (m n : ℤ) (p : Point) : ℂ :=
  ∫ e, ((Z (p + e)).1 ^ m * (Z (p + e)).2 ^ n)⁻¹ ∂κ

theorem measurable_averagedInverseMode (κ : Measure Point) [SFinite κ] {Z : Point → ℂ × ℂ}
    (mZ : Measurable Z) (m n : ℤ) : Measurable (averagedInverseMode κ Z m n) := by
  have h := mZ.comp (measurable_fst.add measurable_snd)
  exact (((h.fst.pow_const m).mul (h.snd.pow_const n)).inv.stronglyMeasurable
    ).integral_prod_right'.measurable

theorem norm_averagedInverseMode_le (κ : Measure Point) [IsProbabilityMeasure κ]
    {Z : Point → ℂ × ℂ} (hZ : ∀ p, ‖(Z p).1‖ = 1 ∧ ‖(Z p).2‖ = 1)
    (m n : ℤ) (p : Point) : ‖averagedInverseMode κ Z m n p‖ ≤ 1 := by
  simpa only [averagedInverseMode, Measure.real_def, measure_univ, ENNReal.toReal_one,
    mul_one] using
    (norm_integral_le_of_norm_le_const (μ := κ) (C := (1 : ℝ)) (f := fun e =>
      ((Z (p + e)).1 ^ m * (Z (p + e)).2 ^ n)⁻¹) (ae_of_all _ fun e => by
        simp only [norm_inv, norm_mul, norm_zpow, (hZ _).1, (hZ _).2, one_zpow, mul_one,
          inv_one, le_refl]))

/-- The moment in the Fejér sum is precisely the tile moment estimated in
physical coordinates. This holds for every spatial probability kernel. -/
theorem translatedMoment_eq_packing {ι : Type*} [Fintype ι] {a b : ℝ} (P : Packing ι a b)
    {Λ : ℝ} (hE : 0 < P.waste) (κ : Measure Point) [IsProbabilityMeasure κ]
    {Z : Point → ℂ × ℂ} (mZ : Measurable Z) (hZ : ∀ p, ‖(Z p).1‖ = 1 ∧ ‖(Z p).2‖ = 1)
    (m n : ℤ) : translatedMoment (P.cutoffPhaseMeasure Λ) κ Z m n =
      (P.waste ^ 2)⁻¹ • P.cutoffModeMoment Λ m n
        (fun z => averagedInverseMode κ Z m n ((P.waste ^ 2)⁻¹ • z)) := by
  let ν := P.cutoffPhaseMeasure Λ
  let : IsFiniteMeasure ν := ⟨(P.mass_cutoffPhaseMeasure_le Λ hE).trans_lt ENNReal.ofReal_lt_top⟩
  let φ (x : (Point × (ℂ × ℂ)) × Point) :=
    (x.1.2.1 / (Z (x.1.1 + x.2)).1) ^ m * (x.1.2.2 / (Z (x.1.1 + x.2)).2) ^ n
  have mp : Measurable (fun x : (Point × (ℂ × ℂ)) × Point => Z (x.1.1 + x.2)) :=
    mZ.comp (measurable_fst.fst.add measurable_snd)
  have mφ : Measurable φ := ((measurable_fst.snd.fst.div mp.fst).pow_const m).mul
    ((measurable_fst.snd.snd.div mp.snd).pow_const n)
  have hν : ∀ᵐ q ∂ν, ‖q.2.1‖ = 1 ∧ ‖q.2.2‖ = 1 := P.ae_unit_centerPhase _
  have iφ : Integrable φ (ν.prod κ) := Integrable.of_bound mφ.aestronglyMeasurable 1 (by
    filter_upwards [Measure.quasiMeasurePreserving_fst.ae hν] with x hx
    simp only [φ, norm_mul, norm_zpow, norm_div, hx.1, hx.2, (hZ _).1, (hZ _).2,
      div_one, one_zpow, mul_one, le_refl])
  change (∫ x, φ x ∂ν.prod κ) = _
  rw [integral_prod _ iφ, ← P.integral_cutoff_centerMode hE m n
    (measurable_averagedInverseMode κ mZ m n) (norm_averagedInverseMode_le κ hZ m n)]
  apply integral_congr_ae (ae_of_all _ fun q => ?_)
  change (∫ e, φ (q, e) ∂κ) = q.2.1 ^ m * q.2.2 ^ n * ∫ e, _ ∂κ
  rw [← integral_const_mul]
  exact integral_congr_ae (ae_of_all _ fun e => by
    simp only [φ, div_eq_mul_inv, mul_zpow, inv_zpow, mul_inv_rev]; ring)

/-- Fejér weights turn a uniform bound for the physical mixed moments into
a bound for the smoothed detector against the normalized packing measure. -/
theorem detector_bound_of_cutoff_moments {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (κ : Measure Point) [IsProbabilityMeasure κ] {Z : Point → ℂ × ℂ}
    (mZ : Measurable Z) (hZ : ∀ p, ‖(Z p).1‖ = 1 ∧ ‖(Z p).2‖ = 1) (hE : 0 < P.waste)
    {M : ℕ} (hM : 0 < M) {Λ D : ℝ} (hD : 0 ≤ D)
    (moments : ∀ m ∈ frequencies M, ∀ n ∈ frequencies M, m ≠ 0 → n ≠ 0 →
      let ψ (z : Point) := averagedInverseMode κ Z m n ((P.waste ^ 2)⁻¹ • z)
      ‖P.cutoffModeMoment Λ m n ψ‖ₑ ≤ ENNReal.ofReal D) :
    (∫⁻ q, smoothedPhaseDetector κ M Z q ∂P.cutoffPhaseMeasure Λ) ≤
      ENNReal.ofReal ((2 / M) * (P.angularEnergy / P.waste ^ 2) + D / P.waste ^ 2) := by
  let ν := P.cutoffPhaseMeasure Λ
  have mass := P.mass_cutoffPhaseMeasure_le Λ hE
  let : IsFiniteMeasure ν := ⟨mass.trans_lt ENNReal.ofReal_lt_top⟩
  have hA : 0 ≤ P.angularEnergy := Finset.sum_nonneg fun i _ => sq_nonneg _
  have hL := sq_pos_of_pos hE
  have mixed (m : ℤ) (hm : m ∈ frequencies M) (n : ℤ) (hn : n ∈ frequencies M)
      (hm₀ : m ≠ 0) (hn₀ : n ≠ 0) : ‖translatedMoment ν κ Z m n‖ ≤ D / P.waste ^ 2 := by
    let ψ (z : Point) := averagedInverseMode κ Z m n ((P.waste ^ 2)⁻¹ • z)
    have bd := moments m hm n hn hm₀ hn₀
    change ‖P.cutoffModeMoment Λ m n ψ‖ₑ ≤ ENNReal.ofReal D at bd
    rw [← ofReal_norm, ENNReal.ofReal_le_ofReal_iff hD] at bd
    change ‖translatedMoment (P.cutoffPhaseMeasure Λ) κ Z m n‖ ≤ _
    rw [translatedMoment_eq_packing P hE κ mZ hZ, norm_smul, Real.norm_of_nonneg
      (inv_nonneg.mpr hL.le), div_eq_inv_mul]
    exact mul_le_mul_of_nonneg_left bd (inv_nonneg.mpr hL.le)
  have hu := smoothed_detector_le_of_moments ν κ hM mZ hZ (P.ae_unit_centerPhase _)
    (div_nonneg hD hL.le) mixed
  apply hu.trans (ENNReal.ofReal_le_ofReal (add_le_add ?_ le_rfl))
  have hm : ν.real univ ≤ P.angularEnergy / P.waste ^ 2 :=
    (ENNReal.toReal_mono ENNReal.ofReal_ne_top mass).trans_eq
      (ENNReal.toReal_ofReal (div_nonneg hA hL.le))
  exact (mul_le_mul_of_nonneg_right (sub_le_self _ (by positivity)) ENNReal.toReal_nonneg).trans
    (mul_le_mul_of_nonneg_left hm (by positivity))

/-- The complete geometric and finite Fourier estimate for the actual detector.
The remaining inputs are derivative estimates for the scalar smoothed phase
in physical coordinates. The bound is independent of the number of tiles. -/
theorem exists_detector_bound_of_derivatives :
    ∃ K > (0 : ℝ), ∀ {a b N : ℕ} (P : Packing (Fin N) a b) (κ : Measure Point)
      [IsProbabilityMeasure κ] {Z : Point → ℂ × ℂ}, Measurable Z →
      (∀ p, ‖(Z p).1‖ = 1 ∧ ‖(Z p).2‖ = 1) → 0 < P.waste →
      ∀ {M : ℕ} {Λ S B : ℝ}, 0 < M → 0 < Λ → Λ ≤ 1 → M * Λ ≤ 1 / 16 → 0 ≤ S → 0 ≤ B →
      (∀ m ∈ frequencies M, ∀ n ∈ frequencies M, m ≠ 0 → n ≠ 0 →
        let ψ (z : Point) := averagedInverseMode κ Z m n ((P.waste ^ 2)⁻¹ • z)
        ContDiff ℝ 2 ψ ∧ (∀ p, ‖directional (1, 0) ψ p‖ ≤ S) ∧
          ENNReal.ofReal (1 / (|(m : ℝ)| * |(n : ℝ)|)) *
            (∫⁻ p, ‖directional (0, 1) (directional (1, 0) ψ) p‖ₑ) +
          (∫⁻ p, ENNReal.ofReal (tileDerivativeError |(m : ℝ)| |(n : ℝ)|
            (truncatedInclination P.gridCompletion 1 Λ p) ψ p)) ≤ ENNReal.ofReal B) →
      (∫⁻ q, smoothedPhaseDetector κ M Z q ∂P.cutoffPhaseMeasure Λ) ≤
        ENNReal.ofReal ((2 / M) * (P.angularEnergy / P.waste ^ 2) +
          (K * (1 + S) * P.waste / Λ + 260 * M * Λ * P.angularEnergy + B) / P.waste ^ 2) := by
  obtain ⟨K, hK, geom⟩ := exists_packing_mode_bound.{0}
  refine ⟨K, hK, ?_⟩
  intro a b N P κ _ Z mZ hZ hE M Λ S B hM hΛ hΛ₁ hcut hS hB deriv
  have hA : 0 ≤ P.angularEnergy := Finset.sum_nonneg fun _ _ => sq_nonneg _
  let D := K * (1 + S) * P.waste / Λ + 260 * M * Λ * P.angularEnergy + B
  have hD : 0 ≤ D := by dsimp [D]; positivity
  have fbound {j : ℤ} (hj : j ∈ frequencies M) : |(j : ℝ)| ≤ M := by
    obtain ⟨hl, hu⟩ := Finset.mem_Ioo.mp hj
    apply abs_le.mpr
    exact ⟨by exact_mod_cast hl.le, by exact_mod_cast hu.le⟩
  apply detector_bound_of_cutoff_moments P κ mZ hZ hE hM hD
  intro m hm n hn hm₀ hn₀ ψ
  obtain ⟨cs, hS', hder⟩ := deriv m hm n hn hm₀ hn₀
  have h := geom _ P hm₀ hn₀ (fbound hm) (fbound hn) hΛ hΛ₁ hcut hS cs
    (fun p => norm_averagedInverseMode_le κ hZ m n _) hS'
  have bd : ‖P.cutoffModeMoment Λ m n ψ‖ₑ ≤ ENNReal.ofReal D := by
    apply h.trans
    calc
      _ = ENNReal.ofReal (K * (1 + S) * P.waste / Λ) +
          ENNReal.ofReal (260 * M * Λ * P.angularEnergy) + _ := by ac_rfl
      _ ≤ _ := (add_le_add le_rfl hder).trans_eq (by
        simp only [D, ENNReal.ofReal_add (by positivity : 0 ≤ K * (1 + S) * P.waste / Λ)
          (by positivity : 0 ≤ 260 * M * Λ * P.angularEnergy),
          ENNReal.ofReal_add (by positivity : 0 ≤ K * (1 + S) * P.waste / Λ +
            260 * M * Λ * P.angularEnergy) hB])
  exact bd

end Fourier
end SquarePacking
