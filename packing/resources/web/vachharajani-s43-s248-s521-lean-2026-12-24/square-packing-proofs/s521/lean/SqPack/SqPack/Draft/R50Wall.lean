import SqPack.Draft.R50Sum

/-!
Round 50 (Fable).  THE IDENTIFICATION OF THE PAINTED MEASURE ON THE CLOSED REFERENCE BOX
(`board_literal`): for every measurable `S ⊆ [0, 23]^2`

  `Painted42.board seed paint 10 23 S`
    = the sum over the 23 x 23 unit cells of `interiorMass` (pixel density times area, rail entries
      times lengths on the cell's own 20 rails)
    + the sum over the 23 top panels of `topMass` (the rail at height 23)
    + the sum over the 23 right panels of `rightMass` (the rail at abscissa 23).

The panels with `east = 23` or `north = 23` give a subset of the closed box only the mass of
their phase-zero rail on the wall (`panel_top`, `panel_right`); the corner panel gives nothing
(`panel_corner`).  Nothing is assumed.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.Board49

/-- A point of the cell whose placed image lies in the box has coordinate `≤ 0` on an axis on
which the panel starts at 23. -/
theorem edge_low {idx : Painted42.Lattice} (axis : Fin 2) (edge : idx axis = 23) {S : Set Plane}
    (inBox : S ⊆ box 23) {point : Plane} (inS : Painted42.place idx point ∈ S) :
    point axis ≤ 0 := by
  have bound := (inBox inS axis).2
  have placed : Painted42.place idx point axis = point axis + 23 := by
    simp [Painted42.place, Painted42.displacement, edge]
  rw [placed] at bound
  linarith

theorem area_null {idx : Painted42.Lattice} (axis : Fin 2) (edge : idx axis = 23) {S : Set Plane}
    (inBox : S ⊆ box 23) :
    (volume : Measure Plane) ((Painted42.place idx) ⁻¹' S ∩ cell) = 0 := by
  refine measure_mono_null ?_
    (Measure.pi_hyperplane (μ := fun _ : Fin 2 => (volume : Measure ℝ)) axis 0)
  intro point mem
  have inCell : point 0 ∈ Ico (0:ℝ) 1 ∧ point 1 ∈ Ico (0:ℝ) 1 := mem.2
  have nonneg : 0 ≤ point axis := by
    fin_cases axis
    · exact inCell.1.1
    · exact inCell.2.1
  exact le_antisymm (edge_low axis edge inBox (point := point) mem.1) nonneg

theorem row_null {idx : Painted42.Lattice} (edge : idx 0 = 23) {S : Set Plane}
    (inBox : S ⊆ box 23) (phase : Fin 10) :
    (volume : Measure ℝ)
      ((segMap false phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩ Ico (0:ℝ) 1) = 0 := by
  refine measure_mono_null ?_ (Real.volume_singleton (a := 0))
  intro pos mem
  have p0 : segMap false phase pos 0 = pos := by simp [segMap]
  have bound := edge_low 0 edge inBox (point := segMap false phase pos) mem.1
  rw [p0] at bound
  exact le_antisymm bound mem.2.1

theorem col_null {idx : Painted42.Lattice} (edge : idx 1 = 23) {S : Set Plane}
    (inBox : S ⊆ box 23) (phase : Fin 10) :
    (volume : Measure ℝ)
      ((segMap true phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩ Ico (0:ℝ) 1) = 0 := by
  refine measure_mono_null ?_ (Real.volume_singleton (a := 0))
  intro pos mem
  have p1 : segMap true phase pos 1 = pos := by simp [segMap]
  have bound := edge_low 1 edge inBox (point := segMap true phase pos) mem.1
  rw [p1] at bound
  exact le_antisymm bound mem.2.1

theorem row_empty {idx : Painted42.Lattice} (edge : idx 1 = 23) {S : Set Plane}
    (inBox : S ⊆ box 23) (phase : Fin 10) (positive : phase ≠ 0) :
    (segMap false phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩ Ico (0:ℝ) 1 = ∅ := by
  ext pos
  simp only [mem_inter_iff, mem_preimage, mem_empty_iff_false, iff_false, not_and]
  intro inS _
  have p1 : segMap false phase pos 1 = (phase.val : ℝ) / 10 := by simp [segMap]
  have bound := edge_low 1 edge inBox (point := segMap false phase pos) inS
  rw [p1] at bound
  have natPos : 0 < phase.val := Nat.pos_of_ne_zero fun zero => positive (Fin.ext zero)
  have cast : (0:ℝ) < phase.val := by exact_mod_cast natPos
  linarith [div_pos cast (by norm_num : (0:ℝ) < 10)]

theorem col_empty {idx : Painted42.Lattice} (edge : idx 0 = 23) {S : Set Plane}
    (inBox : S ⊆ box 23) (phase : Fin 10) (positive : phase ≠ 0) :
    (segMap true phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩ Ico (0:ℝ) 1 = ∅ := by
  ext pos
  simp only [mem_inter_iff, mem_preimage, mem_empty_iff_false, iff_false, not_and]
  intro inS _
  have p0 : segMap true phase pos 0 = (phase.val : ℝ) / 10 := by simp [segMap]
  have bound := edge_low 0 edge inBox (point := segMap true phase pos) inS
  rw [p0] at bound
  have natPos : 0 < phase.val := Nat.pos_of_ne_zero fun zero => positive (Fin.ext zero)
  have cast : (0:ℝ) < phase.val := by exact_mod_cast natPos
  linarith [div_pos cast (by norm_num : (0:ℝ) < 10)]

theorem railRow_top : railRow 23 ((0 : Fin 10).val) = 230 := by decide

/-- A TOP PANEL (`north = 23`) gives a subset of the closed box only its rail at height 23. -/
theorem panel_top (idx : Painted42.Lattice) {east : ℕ} (he : idx 0 = east)
    (hn : idx 1 = ((23 : ℕ) : ℤ)) (eastFit : east ≤ 22) {S : Set Plane} (hS : MeasurableSet S)
    (inBox : S ⊆ box 23) :
    Painted42.panel seed paint 10 23 idx S =
      ∑ q : Fin 10, normalized (10 * rail 23 230 (10 * column east + q.val)) *
        volume ((segMap false 0) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩
          Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) := by
  have edge : idx 1 = 23 := by simpa using hn
  have meas : Measurable (Painted42.place idx) := by unfold Painted42.place; fun_prop
  have hT : MeasurableSet ((Painted42.place idx) ⁻¹' S) := meas hS
  have colZero (phase : Fin 10) :
      ∫⁻ pos in (segMap true phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩ Ico (0:ℝ) 1,
        paint (Painted42.signature 10 23 (Painted42.place idx (segMap true phase pos)))
          (segMap true phase pos) = 0 :=
    setLIntegral_measure_zero _ _ (col_null edge inBox phase)
  have rowZero (phase : Fin 10) (positive : phase ≠ 0) :
      ∫⁻ pos in (segMap false phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩ Ico (0:ℝ) 1,
        paint (Painted42.signature 10 23 (Painted42.place idx (segMap false phase pos)))
          (segMap false phase pos) = 0 := by
    rw [row_empty edge inBox phase positive]
    simp
  rw [panel_split idx hS, setLIntegral_measure_zero _ _ (area_null 1 edge inBox)]
  simp only [colZero, Finset.sum_const_zero, add_zero, zero_add]
  rw [Finset.sum_eq_single (0 : Fin 10) (fun phase _ ne => rowZero phase ne)
      (fun absent => (absent (Finset.mem_univ _)).elim),
    panel_row idx he hn eastFit 0 ((segMap_embedding false 0).measurable hT), railRow_top]

/-- A RIGHT PANEL (`east = 23`) gives a subset of the closed box only its rail at abscissa 23. -/
theorem panel_right (idx : Painted42.Lattice) {north : ℕ} (he : idx 0 = ((23 : ℕ) : ℤ))
    (hn : idx 1 = north) (northFit : north ≤ 22) {S : Set Plane} (hS : MeasurableSet S)
    (inBox : S ⊆ box 23) :
    Painted42.panel seed paint 10 23 idx S =
      ∑ q : Fin 10, normalized (10 * rail 23 230 (10 * column north + q.val)) *
        volume ((segMap true 0) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩
          Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) := by
  have edge : idx 0 = 23 := by simpa using he
  have meas : Measurable (Painted42.place idx) := by unfold Painted42.place; fun_prop
  have hT : MeasurableSet ((Painted42.place idx) ⁻¹' S) := meas hS
  have rowZero (phase : Fin 10) :
      ∫⁻ pos in (segMap false phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩ Ico (0:ℝ) 1,
        paint (Painted42.signature 10 23 (Painted42.place idx (segMap false phase pos)))
          (segMap false phase pos) = 0 :=
    setLIntegral_measure_zero _ _ (row_null edge inBox phase)
  have colZero (phase : Fin 10) (positive : phase ≠ 0) :
      ∫⁻ pos in (segMap true phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩ Ico (0:ℝ) 1,
        paint (Painted42.signature 10 23 (Painted42.place idx (segMap true phase pos)))
          (segMap true phase pos) = 0 := by
    rw [col_empty edge inBox phase positive]
    simp
  rw [panel_split idx hS, setLIntegral_measure_zero _ _ (area_null 0 edge inBox)]
  simp only [rowZero, Finset.sum_const_zero, add_zero, zero_add]
  rw [Finset.sum_eq_single (0 : Fin 10) (fun phase _ ne => colZero phase ne)
      (fun absent => (absent (Finset.mem_univ _)).elim),
    panel_col idx he hn northFit 0 ((segMap_embedding true 0).measurable hT), railRow_top]

/-- THE CORNER PANEL `(23, 23)` gives a subset of the closed box no mass. -/
theorem panel_corner (idx : Painted42.Lattice) (he : idx 0 = ((23 : ℕ) : ℤ))
    (hn : idx 1 = ((23 : ℕ) : ℤ)) {S : Set Plane} (hS : MeasurableSet S) (inBox : S ⊆ box 23) :
    Painted42.panel seed paint 10 23 idx S = 0 := by
  have edge0 : idx 0 = 23 := by simpa using he
  have edge1 : idx 1 = 23 := by simpa using hn
  have rowZero (phase : Fin 10) :
      ∫⁻ pos in (segMap false phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩ Ico (0:ℝ) 1,
        paint (Painted42.signature 10 23 (Painted42.place idx (segMap false phase pos)))
          (segMap false phase pos) = 0 :=
    setLIntegral_measure_zero _ _ (row_null edge0 inBox phase)
  have colZero (phase : Fin 10) :
      ∫⁻ pos in (segMap true phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩ Ico (0:ℝ) 1,
        paint (Painted42.signature 10 23 (Painted42.place idx (segMap true phase pos)))
          (segMap true phase pos) = 0 :=
    setLIntegral_measure_zero _ _ (col_null edge1 inBox phase)
  rw [panel_split idx hS, setLIntegral_measure_zero _ _ (area_null 1 edge1 inBox)]
  simp only [rowZero, colZero, Finset.sum_const_zero, add_zero]

/-- The literal mass of the unit cell `(east, north)` on a set: its pixel and its own 20 rails. -/
def interiorMass (east north : ℕ) (S : Set Plane) : ENNReal :=
  normalized (100 * pixel 23 (column north) (column east)) *
      volume ((Painted42.place ![(east : ℤ), (north : ℤ)]) ⁻¹' S ∩ cell) +
  (∑ phase : Fin 10, ∑ q : Fin 10,
    normalized (10 * rail 23 (railRow north phase.val) (10 * column east + q.val)) *
      volume ((segMap false phase) ⁻¹' ((Painted42.place ![(east : ℤ), (north : ℤ)]) ⁻¹' S) ∩
        Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10))) +
  ∑ phase : Fin 10, ∑ q : Fin 10,
    normalized (10 * rail 23 (railRow east phase.val) (10 * column north + q.val)) *
      volume ((segMap true phase) ⁻¹' ((Painted42.place ![(east : ℤ), (north : ℤ)]) ⁻¹' S) ∩
        Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10))

/-- The literal mass of the top rail (height 23) over the unit column `east` on a set. -/
def topMass (east : ℕ) (S : Set Plane) : ENNReal :=
  ∑ q : Fin 10, normalized (10 * rail 23 230 (10 * column east + q.val)) *
    volume ((segMap false 0) ⁻¹' ((Painted42.place ![(east : ℤ), ((23 : ℕ) : ℤ)]) ⁻¹' S) ∩
      Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10))

/-- The literal mass of the right rail (abscissa 23) along the unit row `north` on a set. -/
def rightMass (north : ℕ) (S : Set Plane) : ENNReal :=
  ∑ q : Fin 10, normalized (10 * rail 23 230 (10 * column north + q.val)) *
    volume ((segMap true 0) ⁻¹' ((Painted42.place ![((23 : ℕ) : ℤ), (north : ℤ)]) ⁻¹' S) ∩
      Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10))

/-- THE IDENTIFICATION: on a measurable subset of the closed box the painted reference board is
the literal's finite sum of pixel and rail masses. -/
theorem board_literal {S : Set Plane} (hS : MeasurableSet S) (inBox : S ⊆ box 23) :
    Painted42.board seed paint 10 23 S =
      (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, interiorMass east north S) +
        (∑ east ∈ Finset.range 23, topMass east S) +
        ∑ north ∈ Finset.range 23, rightMass north S := by
  have innerEq : ∀ east ∈ Finset.range 23, ∀ north ∈ Finset.range 23,
      Painted42.panel seed paint 10 23 ![(east : ℤ), (north : ℤ)] S =
        interiorMass east north S := by
    intro east he north hn
    have e := Finset.mem_range.mp he
    have n := Finset.mem_range.mp hn
    exact panel_formula (east := east) (north := north) _ rfl rfl (by omega) (by omega) hS
  have topEq : ∀ east ∈ Finset.range 23,
      Painted42.panel seed paint 10 23 ![(east : ℤ), ((23 : ℕ) : ℤ)] S = topMass east S := by
    intro east he
    have e := Finset.mem_range.mp he
    exact panel_top (east := east) _ rfl rfl (by omega) hS inBox
  have rightEq : ∀ north ∈ Finset.range 23,
      Painted42.panel seed paint 10 23 ![((23 : ℕ) : ℤ), (north : ℤ)] S = rightMass north S := by
    intro north hn
    have n := Finset.mem_range.mp hn
    exact panel_right (north := north) _ rfl rfl (by omega) hS inBox
  have cornerEq :
      Painted42.panel seed paint 10 23 ![((23 : ℕ) : ℤ), ((23 : ℕ) : ℤ)] S = 0 :=
    panel_corner _ rfl rfl hS inBox
  have splitLast (east : ℤ) :
      ∑ north ∈ Finset.range 24, Painted42.panel seed paint 10 23 ![east, (north : ℤ)] S =
        (∑ north ∈ Finset.range 23, Painted42.panel seed paint 10 23 ![east, (north : ℤ)] S) +
          Painted42.panel seed paint 10 23 ![east, ((23 : ℕ) : ℤ)] S :=
    Finset.sum_range_succ _ 23
  have step1 : ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 24,
        Painted42.panel seed paint 10 23 ![(east : ℤ), (north : ℤ)] S =
      (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, interiorMass east north S) +
        ∑ east ∈ Finset.range 23, topMass east S := by
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun east he => ?_
    rw [splitLast, topEq east he]
    congr 1
    exact Finset.sum_congr rfl (innerEq east he)
  have step2 : ∑ north ∈ Finset.range 24,
        Painted42.panel seed paint 10 23 ![((23 : ℕ) : ℤ), (north : ℤ)] S =
      ∑ north ∈ Finset.range 23, rightMass north S := by
    rw [splitLast, cornerEq, add_zero]
    exact Finset.sum_congr rfl rightEq
  rw [board_eq_sum hS inBox, Finset.sum_range_succ, step1, step2]

#print axioms panel_top
#print axioms panel_right
#print axioms panel_corner
#print axioms board_literal

end SqPack.Board49
