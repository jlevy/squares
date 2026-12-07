module

public import SquarePacking.Transport.PhaseControl

/-! # Incoming phase and occupation costs in the completed integer rectangle

The ordinary exterior grid has constant phase one along surviving paths.
The drift density integrates to the original waste plus the finite packing's
small-angle energy. These identities fix the initial value and the costs in
the packing version of the stopped-flow estimates.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

@[simp] theorem gridPhase_intCast (n : ℤ) : gridPhase n = 1 := by
  rw [gridPhase, Circle.coe_exp]
  push_cast
  rw [show 2 * (Real.pi : ℂ) * n * Complex.I = n * (2 * Real.pi * Complex.I) by ring]
  exact Complex.exp_int_mul_two_pi_mul_I n

theorem TransportDirection.verticalPhase_gridSquare (d : TransportDirection) (z : ℤ × ℤ)
    (p : Point) : (d.sectionTile (gridSquare z)).verticalPhase p = 1 := by
  have hθ : (gridSquare z).signedAngle = 0 := abs_eq_zero.mp (by simp)
  have hc : (gridSquare z).canonical = gridSquare z := by
    unfold UnitSquare.canonical
    rw [hθ]
    rfl
  have hs : (gridSquare z).swapAxes = gridSquare z.swap := by simp [gridSquare, UnitSquare.swapAxes]
  have hq (j : ℤ × ℤ) : (gridSquare j).verticalLift p = (j.2 : ℝ) := by
    simp [gridSquare, UnitSquare.verticalLift, UnitSquare.coord]
    ring
  cases d with
  | vertical => rw [sectionTile, hc, UnitSquare.verticalPhase, hq, gridPhase_intCast]
  | horizontal => rw [sectionTile, hc, hs, UnitSquare.verticalPhase, hq, gridPhase_intCast]

/-- Integral of the physical drift for any completion by zero-inclination tiles. -/
theorem Packing.lintegral_phaseDriftDensity_of_completion {ι κ : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (ext : κ → UnitSquare) (hext : ∀ j, (ext j).inclination = 0)
    (hd : Pairwise fun i j => Disjoint ((Sum.elim P.tile ext) i).openTile
      ((Sum.elim P.tile ext) j).openTile) (r : ℝ) :
    let tile := Sum.elim P.tile ext
    ∫⁻ p, phaseDriftDensity tile r p =
      volume (⋃ i, (tile i).closedTile)ᶜ + ENNReal.ofReal (P.smallAngleEnergy r) := by
  intro tile
  let : Countable (ι ⊕ κ) := countable_tiles tile hd
  let W (q : UnitSquare) := if q.inclination ≤ r then q.inclination ^ 2 else 0
  have hfield (p : Point) : tileField tile (W ∘ tile) p = P.smallAngleDensity r p := by
    by_cases h : ∃ i, p ∈ (P.tile i).openTile
    · obtain ⟨i, hi⟩ := h
      exact (tileField_of_mem tile hd _ (i := Sum.inl i) hi).trans
        (P.weightDensity_of_mem (W ∘ P.tile) hi).symm
    · rw [Packing.smallAngleDensity, P.weightDensity_of_outside _ (not_exists.mp h)]
      by_cases e : ∃ j, p ∈ (tile j).openTile
      · obtain ⟨i | z, hi⟩ := e
        · exact (h ⟨i, hi⟩).elim
        · rw [tileField_of_mem tile hd _ hi]
          change (if (ext z).inclination ≤ r then (ext z).inclination ^ 2
            else 0) = 0
          simp [hext]
      · exact tileField_of_outside tile _ (not_exists.mp e)
  have hnn (p : Point) : 0 ≤ P.smallAngleDensity r p := by
    unfold Packing.smallAngleDensity Packing.weightDensity
    apply Finset.sum_nonneg
    intro i _
    apply indicator_nonneg
    intro _ _
    dsimp only
    split <;> positivity
  have hgap : ∫⁻ p, gapIndicator tile p = volume (⋃ i, (tile i).closedTile)ᶜ := by
    rw [gapIndicator, lintegral_indicator
      (MeasurableSet.iUnion fun i => (tile i).isClosed_closedTile.measurableSet).compl]
    simp
  change (∫⁻ p, gapIndicator tile p + ENNReal.ofReal (tileField tile (W ∘ tile) p)) = _
  have hi : Integrable (P.smallAngleDensity r) := P.integrable_weightDensity _
  simp only [hfield, lintegral_add_left (measurable_gapIndicator tile), hgap]
  rw [← ofReal_integral_eq_lintegral_ofReal hi (.of_forall hnn), P.integral_smallAngleDensity]

theorem Packing.lintegral_phaseDriftDensity {ι : Type*} [Fintype ι] {a b : ℕ}
    (P : Packing ι a b) (r : ℝ) :
    ∫⁻ p, phaseDriftDensity P.gridCompletion r p =
      ENNReal.ofReal P.waste + ENNReal.ofReal (P.smallAngleEnergy r) := by
  rw [← P.volume_gridCompletion_uncovered]
  exact P.lintegral_phaseDriftDensity_of_completion
    (fun z : ExteriorIndex a b => gridSquare z.val) (fun z => gridSquare_inclination z.val)
    P.gridCompletion_disjoint r

theorem TransportDirection.lintegral_sections_le (d : TransportDirection) (v : Point → ℝ≥0∞)
    (hv : Measurable v) (y : ℝ) : ∫⁻ s in Iic y, ∫⁻ x, v (d.physical (x, s)) ≤ ∫⁻ p, v p := by
  apply (setLIntegral_le_lintegral _ _).trans_eq
  rw [Measure.volume_eq_prod]
  cases d
  · exact (lintegral_prod_symm v hv.aemeasurable).symm
  · exact (lintegral_prod v hv.aemeasurable).symm

theorem TransverseFlow.incoming_gridPhase {ι : Type*} {a b : ℕ} (P : Packing ι a b)
    {v : Point → ℝ} {t₀ : ℝ} (F : TransverseFlow v t₀) {d : TransportDirection} {τ l s : ℝ}
    (hl : l ∈ F.survivingLabels d P.gridCompletion τ) (hs : s < 0) :
    d.phase P.gridCompletion (F.sectionPath l s) = 1 := by
  let p := F.sectionPath l s
  have he : d.physical p ∉ rect a b := by
    cases d with
    | vertical => exact fun h => hs.not_ge h.2.1
    | horizontal => exact fun h => hs.not_ge h.1.1
  obtain ⟨z, hz⟩ := exists_exterior_cell he
  have hcl : p ∈ (d.sectionTile (P.gridCompletion (Sum.inr z))).closedTile := by
    rw [d.closedTile_sectionTile]
    exact hz
  have h := d.phase_on_closedTile _ P.gridCompletion_disjoint hcl (F.avoids_lateralEdges hl s _)
  change d.phase _ p = (if (gridSquare z.val).inclination ≤ slopeCutoffAngle then
    (d.sectionTile (gridSquare z.val)).verticalPhase p else gridPhase p.2) at h
  simpa only [gridSquare_inclination, slopeCutoffAngle_pos.le, ↓reduceIte,
    d.verticalPhase_gridSquare] using h

universe u

/-- The prediction and drift inequalities of the stopped-flow lemma, starting at minus
infinity and valid at every endpoint on a surviving label in an integer rectangle. -/
theorem exists_packing_phase_control :
    ∃ A > (0 : ℝ), ∀ {ι : Type u} {a b : ℕ} (P : Packing ι a b) {d : TransportDirection}
      {K τ t₀ : ℝ} {F : TransverseFlow (d.velocity P.gridCompletion (K * τ)) t₀},
      CostControlledFlow d P.gridCompletion K τ F →
      0 < K → 0 < τ → 2 * (K * τ) ≤ 1 / 2 → K * τ ≤ slopeCutoffAngle →
      ∀ {l}, l ∈ F.survivingLabels d P.gridCompletion τ → ∀ y : ℝ,
      let path := F.sectionPath l
      let tile := P.gridCompletion
      let err := ENNReal.ofReal (A * K * τ ^ 2)
      (‖d.phase tile (path y) - 1‖ₑ ≤ err + ENNReal.ofReal (2 * Real.pi) *
        ∫⁻ s in Iic y, phaseDriftDensity tile (K * τ) (d.physical (path s))) ∧
      (‖d.phase tile (path y) - gridPhase (∫ s in Iic y, d.secantRate tile (K * τ) (path s))‖ₑ ≤
        err + ENNReal.ofReal (4 * Real.pi) *
          ∫⁻ s in Iic y, gapIndicator tile (d.physical (path s))) := by
  obtain ⟨A, hA, h⟩ := exists_trajectory_phase_control.{u}
  refine ⟨A, hA, ?_⟩
  intro ι a b P d K τ t₀ F H hK hτ hv hcut l hl y path tile err
  let c := min t₀ y
  have hc₀ : c ≤ t₀ := min_le_left ..
  have hcy : c ≤ y := min_le_right ..
  obtain ⟨hdrift, hpred⟩ := h H P.gridCompletion_disjoint hK hτ hv hcut hl hcy
  have hstart := F.incoming_gridPhase P hl (hc₀.trans_lt (H.exterior_time.trans (by norm_num)))
  rw [hstart] at hdrift hpred
  rw [one_mul] at hpred
  let v (s : ℝ) := d.secantRate tile (K * τ) (path s)
  have hzero (s : ℝ) (hs : s ≤ c) : v s = 0 := by
    have he := H.exterior_inclination s (hs.trans hc₀) (F.position s l)
    simp [v, TransportDirection.secantRate, transportSecant, path, TransverseFlow.sectionPath,
      tile, he]
  have hi : (∫ s in Iic y, v s) = ∫ s in c..y, v s := by
    rw [intervalIntegral.integral_of_le hcy, ← integral_indicator measurableSet_Iic,
      ← integral_indicator measurableSet_Ioc]
    apply integral_congr_ae
    filter_upwards with s
    by_cases hs : s ≤ c
    · simp [indicator, hzero s hs]
    · simp [indicator, mem_Ioc, mem_Iic, lt_of_not_ge hs]
  constructor
  · exact hdrift.trans (add_le_add (min_le_left ..)
      (mul_le_mul_right (lintegral_mono_set Ioc_subset_Iic_self) _))
  · change ‖_ - gridPhase (∫ s in Iic y, v s)‖ₑ ≤ _
    rw [hi]
    exact hpred.trans (add_le_add (min_le_left ..)
      (mul_le_mul_right (lintegral_mono_set Ioc_subset_Iic_self) _))

end SquarePacking
