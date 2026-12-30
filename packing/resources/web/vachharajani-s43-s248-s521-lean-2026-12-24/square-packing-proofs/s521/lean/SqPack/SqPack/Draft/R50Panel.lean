import SqPack.Draft.R50Rail

/-!
Round 50 (Fable).  The mass that ONE panel `(east, north)`, `east, north ≤ 22`, of the reference
board `Painted42.board seed paint 10 23` gives to a measurable set, in the literal's own terms
(`panel_formula`): one pixel density times an area, and two double sums of rail entries times
lengths on tenth segments.  Nothing is assumed.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.Board49

theorem rails_null (axis : Fin 2) :
    (volume : Measure Plane) {point : Plane | onRail (point axis)} = 0 := by
  have union : {point : Plane | onRail (point axis)} =
      ⋃ phase : Fin 10, {point : Plane | point axis = (phase.val : ℝ) / 10} := by
    ext point
    simp [onRail]
  rw [union]
  refine measure_iUnion_null_iff.mpr fun phase => ?_
  exact Measure.pi_hyperplane (μ := fun _ : Fin 2 => (volume : Measure ℝ)) axis _

/-- The area part of a panel: the pixel density of the literal times the area. -/
theorem panel_area (idx : Painted42.Lattice) {east north : ℕ} (he : idx 0 = east)
    (hn : idx 1 = north) (eastFit : east ≤ 22) (northFit : north ≤ 22) {T : Set Plane}
    (hT : MeasurableSet T) :
    ∫⁻ point in T ∩ cell, paint (Painted42.signature 10 23 (Painted42.place idx point)) point
        ∂(volume : Measure Plane) =
      normalized (100 * pixel 23 (column north) (column east)) * volume (T ∩ cell) := by
  rw [← setLIntegral_const]
  refine setLIntegral_congr_fun_ae (hT.inter cell_measurable) ?_
  have off0 : ∀ᵐ point ∂(volume : Measure Plane), ¬ onRail (point 0) :=
    measure_eq_zero_iff_ae_notMem.mp (rails_null 0)
  have off1 : ∀ᵐ point ∂(volume : Measure Plane), ¬ onRail (point 1) :=
    measure_eq_zero_iff_ae_notMem.mp (rails_null 1)
  filter_upwards [off0, off1] with point offX offY mem
  have inCell : point 0 ∈ Ico (0:ℝ) 1 ∧ point 1 ∈ Ico (0:ℝ) 1 := mem.2
  have x0 : 0 < point 0 :=
    lt_of_le_of_ne inCell.1.1 fun zero => offX ⟨0, by simp [← zero]⟩
  have y0 : 0 < point 1 :=
    lt_of_le_of_ne inCell.2.1 fun zero => offY ⟨0, by simp [← zero]⟩
  exact paint_area idx he hn eastFit northFit x0 inCell.1.2 y0 inCell.2.2 offX offY

/-- An integrand on `[0, 1)` that is constant inside each open tenth. -/
theorem tenths_lintegral (F : ℝ → ENNReal) (c : Fin 10 → ENNReal) {U : Set ℝ}
    (hU : MeasurableSet U)
    (value : ∀ (q : Fin 10) (pos : ℝ), (q.val : ℝ) / 10 < pos → pos < ((q.val : ℝ) + 1) / 10 →
      F pos = c q) :
    ∫⁻ pos in U ∩ Ico (0:ℝ) 1, F pos =
      ∑ q : Fin 10, c q * volume (U ∩ Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) := by
  have split : U ∩ Ico (0:ℝ) 1 =
      ⋃ q : Fin 10, U ∩ Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10) := by
    ext pos
    simp only [mem_inter_iff, mem_iUnion, mem_Ico]
    constructor
    · rintro ⟨inU, lo, hi⟩
      have scaled : 0 ≤ 10 * pos := by linarith
      have small : ⌊10 * pos⌋₊ < 10 := (Nat.floor_lt scaled).mpr (by push_cast; linarith)
      refine ⟨⟨⌊10 * pos⌋₊, small⟩, inU, ?_, ?_⟩
      · have below := Nat.floor_le scaled
        show ((⌊10 * pos⌋₊ : ℕ) : ℝ) / 10 ≤ pos
        linarith
      · have above := Nat.lt_floor_add_one (10 * pos)
        show pos < (((⌊10 * pos⌋₊ : ℕ) : ℝ) + 1) / 10
        linarith
    · rintro ⟨q, inU, lo, hi⟩
      have qnonneg : (0:ℝ) ≤ q.val := Nat.cast_nonneg _
      have qsmall : (q.val : ℝ) + 1 ≤ 10 := by exact_mod_cast q.isLt
      exact ⟨inU, by linarith, by linarith⟩
  have measurable (q : Fin 10) :
      MeasurableSet (U ∩ Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) :=
    hU.inter measurableSet_Ico
  have disjoint : Pairwise (Function.onFun Disjoint fun q : Fin 10 =>
      U ∩ Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) := by
    intro q r different
    show Disjoint (U ∩ Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10))
      (U ∩ Ico ((r.val : ℝ) / 10) (((r.val : ℝ) + 1) / 10))
    refine Set.disjoint_left.mpr fun pos first second => ?_
    have a := first.2
    have b := second.2
    have h1 := a.1
    have h2 := a.2
    have h3 := b.1
    have h4 := b.2
    rcases Nat.lt_or_gt_of_ne (a := q.val) (b := r.val)
      (fun same => different (Fin.ext same)) with less | more
    · have cast : (q.val : ℝ) + 1 ≤ r.val := by exact_mod_cast (by omega : q.val + 1 ≤ r.val)
      linarith
    · have cast : (r.val : ℝ) + 1 ≤ q.val := by exact_mod_cast (by omega : r.val + 1 ≤ q.val)
      linarith
  rw [split, lintegral_iUnion measurable disjoint, tsum_fintype]
  refine Finset.sum_congr rfl fun q _ => ?_
  rw [← setLIntegral_const]
  refine setLIntegral_congr_fun_ae (measurable q) ?_
  have offEnd : ∀ᵐ pos ∂(volume : Measure ℝ), pos ∉ ({(q.val : ℝ) / 10} : Set ℝ) :=
    measure_eq_zero_iff_ae_notMem.mp Real.volume_singleton
  filter_upwards [offEnd] with pos notEnd mem
  have inside := mem.2
  exact value q pos (lt_of_le_of_ne inside.1 fun same => notEnd same.symm) inside.2

/-- The part of a panel on one horizontal seed segment. -/
theorem panel_row (idx : Painted42.Lattice) {east north : ℕ} (he : idx 0 = east)
    (hn : idx 1 = north) (eastFit : east ≤ 22) (phase : Fin 10) {U : Set ℝ}
    (hU : MeasurableSet U) :
    ∫⁻ pos in U ∩ Ico (0:ℝ) 1,
        paint (Painted42.signature 10 23 (Painted42.place idx (segMap false phase pos)))
          (segMap false phase pos) =
      ∑ q : Fin 10,
        normalized (10 * rail 23 (railRow north phase.val) (10 * column east + q.val)) *
          volume (U ∩ Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) :=
  tenths_lintegral _ _ hU fun q _ lo hi => paint_row idx he hn eastFit phase q lo hi

/-- The part of a panel on one vertical seed segment. -/
theorem panel_col (idx : Painted42.Lattice) {east north : ℕ} (he : idx 0 = east)
    (hn : idx 1 = north) (northFit : north ≤ 22) (phase : Fin 10) {U : Set ℝ}
    (hU : MeasurableSet U) :
    ∫⁻ pos in U ∩ Ico (0:ℝ) 1,
        paint (Painted42.signature 10 23 (Painted42.place idx (segMap true phase pos)))
          (segMap true phase pos) =
      ∑ q : Fin 10,
        normalized (10 * rail 23 (railRow east phase.val) (10 * column north + q.val)) *
          volume (U ∩ Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) :=
  tenths_lintegral _ _ hU fun q _ lo hi => paint_col idx he hn northFit phase q lo hi

/-- THE PANEL FORMULA: the mass that the panel `(east, north)`, `east, north ≤ 22`, of the
reference board gives to a measurable set, in pixel densities and rail entries of the literal. -/
theorem panel_formula (idx : Painted42.Lattice) {east north : ℕ} (he : idx 0 = east)
    (hn : idx 1 = north) (eastFit : east ≤ 22) (northFit : north ≤ 22) {S : Set Plane}
    (hS : MeasurableSet S) :
    Painted42.panel seed paint 10 23 idx S =
      normalized (100 * pixel 23 (column north) (column east)) *
          volume ((Painted42.place idx) ⁻¹' S ∩ cell) +
      (∑ phase : Fin 10, ∑ q : Fin 10,
        normalized (10 * rail 23 (railRow north phase.val) (10 * column east + q.val)) *
          volume ((segMap false phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩
            Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10))) +
      ∑ phase : Fin 10, ∑ q : Fin 10,
        normalized (10 * rail 23 (railRow east phase.val) (10 * column north + q.val)) *
          volume ((segMap true phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩
            Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) := by
  have meas : Measurable (Painted42.place idx) := by unfold Painted42.place; fun_prop
  have hT : MeasurableSet ((Painted42.place idx) ⁻¹' S) := meas hS
  have segMeas (vertical : Bool) (phase : Fin 10) :
      MeasurableSet ((segMap vertical phase) ⁻¹' ((Painted42.place idx) ⁻¹' S)) :=
    (segMap_embedding vertical phase).measurable hT
  rw [panel_split idx hS, panel_area idx he hn eastFit northFit hT]
  congr 1
  · congr 1
    exact Finset.sum_congr rfl fun phase _ =>
      panel_row idx he hn eastFit phase (segMeas false phase)
  · exact Finset.sum_congr rfl fun phase _ =>
      panel_col idx he hn northFit phase (segMeas true phase)

#print axioms panel_area
#print axioms tenths_lintegral
#print axioms panel_formula

end SqPack.Board49
