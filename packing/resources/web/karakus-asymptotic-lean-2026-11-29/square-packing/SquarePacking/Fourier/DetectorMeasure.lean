module

public import SquarePacking.Transport.SimultaneousPrediction
public import SquarePacking.Fourier.Fejer
import Mathlib.MeasureTheory.Measure.WithDensity

/-! # The spread-out angular energy and the phase detector

Each interior carries the phase of its center throughout the rescaled tile.
The angular cutoff and the hard small-angle population therefore determine
measures on the same space of positions and pairs of phases.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

namespace Packing

variable {ι : Type*} [Fintype ι] {a b : ℝ} (P : Packing ι a b)

theorem measurable_weightDensity (w : ι → ℝ) : Measurable (P.weightDensity w) :=
  Finset.measurable_sum _ fun i _ =>
    measurable_const.indicator (P.tile i).isOpen_openTile.measurableSet

theorem weightDensity_mono {w v : ι → ℝ} (hw : w ≤ v) : P.weightDensity w ≤ P.weightDensity v := by
  intro p
  exact Finset.sum_le_sum fun i _ => Set.indicator_le_indicator' (fun _ => hw i)

/-- A center phase for each physical point. Outside the interiors the energy density is zero. -/
def centerPhase (p : Point) : ℂ × ℂ :=
  (gridPhase (P.weightDensity (fun i => (P.tile i).center.1 - 1 / 2) p),
   gridPhase (P.weightDensity (fun i => (P.tile i).center.2 - 1 / 2) p))

theorem measurable_centerPhase : Measurable P.centerPhase :=
  (continuous_gridPhase.measurable.comp (P.measurable_weightDensity _)).prodMk
    (continuous_gridPhase.measurable.comp (P.measurable_weightDensity _))

theorem centerPhase_of_mem {i : ι} {p : Point} (hp : p ∈ (P.tile i).openTile) :
    P.centerPhase p = (gridPhase ((P.tile i).center.1 - 1 / 2),
      gridPhase ((P.tile i).center.2 - 1 / 2)) := by
  simp only [centerPhase, P.weightDensity_of_mem _ hp]

def phasePoint (p : Point) : Point × (ℂ × ℂ) := (p, P.centerPhase (P.waste ^ 2 • p))

theorem measurable_phasePoint : Measurable P.phasePoint :=
  measurable_id.prodMk (P.measurable_centerPhase.comp
    (by fun_prop : Measurable (fun p : Point => P.waste ^ 2 • p)))

def spreadDensity (w : ι → ℝ) : Point → ℝ :=
  rescaleField (P.waste ^ 2) (P.waste ^ 2) (P.weightDensity w)

theorem measurable_spreadDensity (w : ι → ℝ) : Measurable (P.spreadDensity w) :=
  measurable_const.mul ((P.measurable_weightDensity w).comp
    (by fun_prop : Measurable (fun p : Point => P.waste ^ 2 • p)))

def phaseEnergyMeasure (w : ι → ℝ) : Measure (Point × (ℂ × ℂ)) :=
  (volume.withDensity (fun p => ENNReal.ofReal (P.spreadDensity w p))).map P.phasePoint

theorem phaseEnergyMeasure_mono {w v : ι → ℝ} (hw : w ≤ v) :
    P.phaseEnergyMeasure w ≤ P.phaseEnergyMeasure v := by
  apply Measure.map_mono _ P.measurable_phasePoint
  apply withDensity_mono (ae_of_all _ fun p => ?_)
  exact ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_left (P.weightDensity_mono hw _)
    (sq_nonneg _))

theorem lintegral_phaseEnergyMeasure (w : ι → ℝ) {D : Point × (ℂ × ℂ) → ℝ≥0∞}
    (hD : Measurable D) :
    ∫⁻ q, D q ∂P.phaseEnergyMeasure w =
      ∫⁻ p, ENNReal.ofReal (P.spreadDensity w p) * D (P.phasePoint p) := by
  rw [phaseEnergyMeasure, lintegral_map hD P.measurable_phasePoint]
  exact lintegral_withDensity_eq_lintegral_mul _ (P.measurable_spreadDensity w).ennreal_ofReal
    (hD.comp P.measurable_phasePoint)

theorem mass_phaseEnergyMeasure {w : ι → ℝ} (hw : ∀ i, 0 ≤ w i) (hE : 0 < P.waste) :
    P.phaseEnergyMeasure w univ = ENNReal.ofReal ((∑ i, w i) / P.waste ^ 2) := by
  let L := P.waste ^ 2
  let : Measure.IsAddHaarMeasure (volume : Measure Point) :=
    Measure.prod.instIsAddHaarMeasure (volume : Measure ℝ) (volume : Measure ℝ)
  have hL : 0 < L := sq_pos_of_pos hE
  have hi : Integrable (P.spreadDensity w) :=
    ((P.integrable_weightDensity w).comp_smul hL.ne').const_mul L
  have hn (p : Point) : 0 ≤ P.spreadDensity w p := mul_nonneg hL.le
    (Finset.sum_nonneg fun i _ => indicator_nonneg (fun _ _ => hw i) _)
  rw [phaseEnergyMeasure, Measure.map_apply P.measurable_phasePoint MeasurableSet.univ,
    preimage_univ, withDensity_apply _ MeasurableSet.univ, setLIntegral_univ,
    ← ofReal_integral_eq_lintegral_ofReal hi (ae_of_all _ hn)]
  congr 1
  rw [spreadDensity, integral_rescaleField _ hL, P.integral_weightDensity]
  dsimp only [L]
  field_simp

def smallPhaseMeasure (T : ℝ) := P.phaseEnergyMeasure fun i =>
  if (P.tile i).inclination ≤ T / P.waste then (P.tile i).inclination ^ 2 else 0

def cutoffPhaseMeasure (Λ : ℝ) := P.phaseEnergyMeasure fun i =>
  (P.tile i).inclination ^ 2 * saturationBump ((P.tile i).inclination / Λ)

theorem smallPhaseMeasure_le_cutoff {T Λ : ℝ} (hΛ : 0 < Λ) (hT : T / P.waste ≤ Λ) :
    P.smallPhaseMeasure T ≤ P.cutoffPhaseMeasure Λ := by
  apply P.phaseEnergyMeasure_mono
  intro i
  dsimp only
  split
  · rename_i hi
    have h : saturationBump ((P.tile i).inclination / Λ) = 1 := by
      apply saturationBump.one_of_mem_closedBall
      change dist _ 0 ≤ 1
      rw [Real.dist_0_eq_abs, abs_of_nonneg (div_nonneg (P.tile i).inclination_nonneg hΛ.le),
        div_le_one hΛ]
      exact hi.trans hT
    simp [h]
  · exact mul_nonneg (sq_nonneg _) saturationBump.nonneg

theorem mass_smallPhaseMeasure (T : ℝ) (hE : 0 < P.waste) :
    P.smallPhaseMeasure T univ = ENNReal.ofReal (P.smallAngleEnergy (T / P.waste) / P.waste ^ 2) :=
  P.mass_phaseEnergyMeasure (fun i => by split <;> positivity) hE

theorem mass_cutoffPhaseMeasure_le (Λ : ℝ) (hE : 0 < P.waste) :
    P.cutoffPhaseMeasure Λ univ ≤ ENNReal.ofReal (P.angularEnergy / P.waste ^ 2) := by
  rw [cutoffPhaseMeasure, P.mass_phaseEnergyMeasure (fun _ => mul_nonneg (sq_nonneg _)
    saturationBump.nonneg) hE]
  apply ENNReal.ofReal_le_ofReal
  exact div_le_div_of_nonneg_right (Finset.sum_le_sum fun _ _ =>
    mul_le_of_le_one_right (sq_nonneg _) saturationBump.le_one) (sq_nonneg _)

end Packing

namespace Fourier

def phaseDetector (M : ℕ) (Z : Point → ℂ × ℂ) (q : Point × (ℂ × ℂ)) : ℝ :=
  fejer M (q.2.1 / (Z q.1).1) * fejer M (q.2.2 / (Z q.1).2)

theorem continuous_fejer (M : ℕ) : Continuous (fejer M) :=
  ((continuous_finsetSum _ fun i _ => continuous_id.pow i.val).norm.pow 2).div_const _

theorem measurable_phaseDetector (M : ℕ) {Z : Point → ℂ × ℂ} (hZ : Measurable Z) :
    Measurable (phaseDetector M Z) :=
  ((continuous_fejer M).measurable.comp (measurable_snd.fst.div (hZ.comp measurable_fst).fst)).mul
    ((continuous_fejer M).measurable.comp (measurable_snd.snd.div (hZ.comp measurable_fst).snd))

theorem phaseDetector_bounds (M : ℕ) {Z : Point → ℂ × ℂ} {p : Point} {z w : ℂ}
    (hz : ‖z‖ = 1) (hw : ‖w‖ = 1) (hZ : ‖(Z p).1‖ = 1) (hW : ‖(Z p).2‖ = 1) :
    0 ≤ phaseDetector M Z (p, z, w) ∧ phaseDetector M Z (p, z, w) ≤ 1 := by
  have h₁ := fejer_bounds M (z := z / (Z p).1) (by simp [hz, hZ])
  have h₂ := fejer_bounds M (z := w / (Z p).2) (by simp [hw, hW])
  exact ⟨mul_nonneg h₁.1 h₂.1, (mul_le_of_le_one_right h₁.1 h₂.2).trans h₁.2⟩

theorem phaseDetector_defect {M : ℕ} (hM : 0 < M) {Z : Point → ℂ × ℂ} {p : Point} {z w : ℂ}
    (hz : ‖z‖ = 1) (hw : ‖w‖ = 1) (hZ : ‖(Z p).1‖ = 1) (hW : ‖(Z p).2‖ = 1) :
    1 - phaseDetector M Z (p, z, w) ≤ 2 * M * (‖z - (Z p).1‖ + ‖w - (Z p).2‖) := by
  have h {x y : ℂ} (hx : ‖x‖ = 1) (hy : ‖y‖ = 1) :
      0 ≤ fejer M (x / y) ∧ fejer M (x / y) ≤ 1 ∧
      1 - fejer M (x / y) ≤ 2 * M * ‖x - y‖ := by
    have hr : ‖x / y‖ ≤ 1 := by simp [hx, hy]
    obtain ⟨h₀, h₁⟩ := fejer_bounds M hr
    have he := fejer_lipschitz hM hr (norm_one (α := ℂ)).le
    rw [fejer_one hM, abs_of_nonpos (sub_nonpos.mpr h₁),
      div_sub_one (norm_ne_zero_iff.mp (hy ▸ one_ne_zero)), norm_div, hy, div_one] at he
    exact ⟨h₀, h₁, by linarith⟩
  obtain ⟨_, h₁, h₂⟩ := h hz hZ
  obtain ⟨_, h₃, h₄⟩ := h hw hW
  unfold phaseDetector
  dsimp only
  nlinarith only [h₂, h₄, mul_nonneg (sub_nonneg.mpr h₁) (sub_nonneg.mpr h₃)]

end Fourier
end SquarePacking
