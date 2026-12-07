module

public import SquarePacking.Transport.RescaledFields

/-! # Simultaneous predicted phases on macroscopic coordinates

The two families of surviving trajectories give a common measurable good
set. Dilation by the square of the waste pushes the normalized energy on this
set to the physical small-angle energy divided by the square of the waste.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

/-- Section coordinates of the physical point represented by a macroscopic point. -/
def TransportDirection.scaledSection (d : TransportDirection) (L : ℝ) (p : Point) : Point :=
  d.physical.symm (L • p)

theorem TransportDirection.measurable_scaledSection (d : TransportDirection) (L : ℝ) :
    Measurable (d.scaledSection L) :=
  (d.physical.symm.continuous.comp (continuous_id.const_smul L)).measurable

theorem TransportDirection.lintegral_scaledSection (d : TransportDirection) {L : ℝ}
    (hL : 0 < L) (g : Point → ℝ≥0∞) :
    ∫⁻ p, g (d.scaledSection L p) = ENNReal.ofReal (L ^ 2)⁻¹ * ∫⁻ p, g p := by
  let : Measure.IsAddHaarMeasure (volume : Measure Point) :=
    Measure.prod.instIsAddHaarMeasure (volume : Measure ℝ) (volume : Measure ℝ)
  let e : Point ≃ᵐ Point := (Homeomorph.smul (Units.mk0 L hL.ne')).toMeasurableEquiv
  have hmap : Measure.map e volume = ENNReal.ofReal (L ^ 2)⁻¹ • volume := by
    change Measure.map (L • ·) volume = _
    rw [Measure.map_addHaar_smul _ hL.ne', show Module.finrank ℝ Point = 2 by
      simp [Point, Module.finrank_prod], abs_of_nonneg (by positivity : 0 ≤ (L ^ 2)⁻¹)]
  change (∫⁻ p, (g ∘ d.physical.symm) (e p)) = _
  rw [← lintegral_map_equiv, hmap, lintegral_smul_measure, smul_eq_mul]
  congr 1
  cases d with
  | vertical => rfl
  | horizontal => exact lintegral_prod_swap g

/-- Change of variables for a weighted integral on an arbitrary measurable
physical section set, including the complement of the good set. -/
theorem Packing.lintegral_normalizedDensity_section {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (hE : 0 < P.waste) (T : ℝ) (d : TransportDirection)
    {S : Set Point} (hS : MeasurableSet S) (e : Point → ℝ≥0∞) :
    let L := P.waste ^ 2
    (∫⁻ p in d.scaledSection L ⁻¹' S,
      ENNReal.ofReal (P.normalizedDensity T p) * e (d.scaledSection L p)) =
      ENNReal.ofReal L⁻¹ * ∫⁻ p in S, ENNReal.ofReal
        (P.smallAngleDensity (T / P.waste) (d.physical p)) * e p := by
  intro L
  have hL : 0 < L := sq_pos_of_pos hE
  let ρ (z : Point) := ENNReal.ofReal (P.smallAngleDensity (T / P.waste) (d.physical z))
  let g := S.indicator fun z => ρ z * e z
  have he (p : Point) :
      (d.scaledSection L ⁻¹' S).indicator
        (fun p => ENNReal.ofReal (P.normalizedDensity T p) * e (d.scaledSection L p)) p =
        ENNReal.ofReal L * g (d.scaledSection L p) := by
    by_cases hp : d.scaledSection L p ∈ S
    · rw [indicator_of_mem (show p ∈ d.scaledSection L ⁻¹' S from hp)]
      dsimp only [g]
      rw [indicator_of_mem hp]
      simp only [ρ, TransportDirection.scaledSection,
        d.physical.apply_symm_apply, normalizedDensity, rescaleField, ENNReal.ofReal_mul hL.le,
        mul_assoc, L]
    · simp [g, indicator, hp]
  rw [← lintegral_indicator (hS.preimage (d.measurable_scaledSection L))]
  simp_rw [he]
  rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top, d.lintegral_scaledSection hL,
    ← mul_assoc, ← ENNReal.ofReal_mul hL.le, show L * (L ^ 2)⁻¹ = L⁻¹ by field_simp,
    ← lintegral_indicator hS]

def TransverseFlow.scaledPackingPhase {v : Point → ℝ} {s : ℝ} (F : TransverseFlow v s)
    {ι : Type*} (d : TransportDirection) (tile : ι → UnitSquare) (r L : ℝ) (p : Point) : ℂ :=
  gridPhase (F.predictedLift (d.secantRate tile r) (d.scaledSection L p))

theorem TransverseFlow.measurable_scaledPackingPhase {ι : Type*} (d : TransportDirection)
    (tile : ι → UnitSquare) (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    {r s : ℝ} (hr : 0 < r) (hs : 2 * r < Real.pi / 2)
    (F : TransverseFlow (d.velocity tile r) s) (L : ℝ) :
    Measurable (F.scaledPackingPhase d tile r L) := by
  have hv : ContDiff ℝ 1 (d.velocity tile r) := (d.contDiff_velocity tile hd r).of_le (by simp)
  have hg : ContDiff ℝ 1 (d.secantRate tile r) :=
    (((contDiff_transportSecant tile hd hr hs).comp d.physical.toContinuousLinearEquiv.contDiff
      ).neg.div_const 2).of_le (by simp)
  have hf : Continuous (F.predictedLift (d.secantRate tile r)) :=
    continuous_iff_continuousAt.mpr fun p => (F.hasFDerivAt_predictedLift hv hg p).continuousAt
  exact continuous_gridPhase.measurable.comp (hf.measurable.comp (d.measurable_scaledSection _))

universe u

/-- Weighted phase prediction of §4 with both phase errors controlled on one
macroscopic set and normalized exceptional energy at most a constant times
`T / R`. The base times and flows are those of the actual packing. -/
theorem exists_simultaneous_prediction :
    ∃ C K δ : ℝ, 0 < C ∧ 0 < K ∧ 0 < δ ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℕ}
      (P : Packing ι a b) (T R : ℝ), 0 < P.waste → 0 ≤ T → 0 < R → R / P.waste ≤ δ →
      let E := P.waste
      let tile := P.gridCompletion
      let r := K * (R / E)
      ∃ (s : TransportDirection → ℝ)
        (F : (d : TransportDirection) → TransverseFlow (d.velocity tile r) (s d))
        (G : Set Point), (∀ d : TransportDirection, d.ExteriorSection tile (s d)) ∧
        MeasurableSet G ∧
        (∫⁻ p in Gᶜ, ENNReal.ofReal (P.normalizedDensity T p)) ≤ ENNReal.ofReal (C * (T / R)) ∧
        ∀ d : TransportDirection,
          (∫⁻ p in G, ENNReal.ofReal (P.normalizedDensity T p) *
            ‖d.phase tile (d.scaledSection (E ^ 2) p) -
              (F d).scaledPackingPhase d tile r (E ^ 2) p‖ₑ) ≤
                ENNReal.ofReal (C * (R ^ 2 / E ^ 2 + T / E)) := by
  obtain ⟨A, K, δ, hA, hK, hδ, hp⟩ := exists_weighted_packing_prediction.{u}
  refine ⟨2 * A, K, δ, by positivity, hK, hδ, ?_⟩
  intro ι _ a b P T R hE hT hR hδR E tile r
  let L := E ^ 2
  let t := T / E
  let τ := R / E
  have hτ : 0 < τ := div_pos hR hE
  have ht : 0 ≤ t := div_nonneg hT hE.le
  choose s F H using fun d => hp ι P d hτ hδR ht
  let S (d : TransportDirection) := (F d).label ⁻¹' (F d).survivingLabels d tile τ
  let V (d : TransportDirection) := d.scaledSection L ⁻¹' S d
  let err (d : TransportDirection) (z : Point) :=
    ‖d.phase tile z - gridPhase ((F d).predictedLift (d.secantRate tile r) z)‖ₑ
  let ρ (p : Point) := ENNReal.ofReal (P.normalizedDensity T p)
  have hS (d : TransportDirection) : MeasurableSet (S d) := (H d).2.1
  have hV (d : TransportDirection) : MeasurableSet (V d) :=
    (hS d).preimage (d.measurable_scaledSection L)
  have hbad (d : TransportDirection) : (∫⁻ p in (V d)ᶜ, ρ p) ≤ ENNReal.ofReal (A * (T / R)) := by
    have h := P.lintegral_normalizedDensity_section hE T d (hS d).compl (fun _ => 1)
    simp only [preimage_compl, mul_one] at h
    apply h.le.trans ((mul_le_mul_right (H d).2.2.1 _).trans ?_)
    rw [← ENNReal.ofReal_mul (inv_nonneg.mpr (sq_nonneg _))]
    apply ENNReal.ofReal_le_ofReal
    change (E ^ 2)⁻¹ * (A * (T / E / (R / E)) * E ^ 2) ≤ A * (T / R)
    exact le_of_eq (by field_simp [show E ≠ 0 from hE.ne'])
  refine ⟨s, F, V .vertical ∩ V .horizontal, fun d => (H d).1,
    (hV _).inter (hV _), ?_, ?_⟩
  · rw [compl_inter]
    apply (lintegral_union_le ρ _ _).trans ((add_le_add (hbad _) (hbad _)).trans ?_)
    rw [← ENNReal.ofReal_add (by positivity) (by positivity)]
    exact ENNReal.ofReal_le_ofReal (by ring_nf; rfl)
  · intro d
    have hsub : V .vertical ∩ V .horizontal ⊆ V d := by cases d <;> simp
    apply (lintegral_mono_set hsub).trans
    change (∫⁻ p in V d, ρ p * err d (d.scaledSection L p)) ≤ _
    apply (P.lintegral_normalizedDensity_section hE T d (hS d) (err d)).le.trans
      ((mul_le_mul_right (H d).2.2.2 _).trans ?_)
    rw [← ENNReal.ofReal_mul (inv_nonneg.mpr (sq_nonneg _))]
    apply ENNReal.ofReal_le_ofReal
    calc
      _ = A * (R ^ 2 / E ^ 2 + T / E) := by dsimp only [τ, t]; field_simp
      _ ≤ 2 * A * (R ^ 2 / E ^ 2 + T / E) := by gcongr; linarith

end SquarePacking
