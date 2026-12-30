import SqPack.Draft.R50Slice

/-!
Round 50 (Fable).  THE NINE RECTANGLE INTEGRALS OF THE PAINTED REFERENCE BOARD
(`integrals : Painted42.massTable seed paint 10 = tapeTable`): the second hypothesis of
`deficit_of_cover_and_prices`, proved from `board_literal` and the volumes of `R50Slice`; the
numerators are compared with `price` of the board module by kernel evaluation.

`deficit_of_cover`: `IsOptimal (side ^ 2 - 7) side` for every `side ≥ 22` from ONE hypothesis,
the cover of the reference side 23 by the painted board.  Nothing is assumed.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.Board49

theorem rectangle_inBox (E N : Painted42.Slot 1) : Painted42.rectangle 10 E N ⊆ box 23 := by
  intro point mem
  have both : point 0 ∈ Painted42.band 10 E ∧ point 1 ∈ Painted42.band 10 N := mem
  have bound (s : Painted42.Slot 1) {x : ℝ} (h : x ∈ Painted42.band 10 s) : 0 ≤ x ∧ x ≤ 23 := by
    rcases s with (_ | _) | idx
    · have facts := (band_low x).mp h
      exact ⟨facts.1, by linarith [facts.2]⟩
    · have facts := (band_high x).mp h
      exact ⟨by linarith [facts.1], facts.2⟩
    · have facts := (band_mid idx x).mp h
      exact ⟨by linarith [facts.1], by linarith [facts.2]⟩
  rw [mem_box]
  intro axis
  fin_cases axis
  · exact bound E both.1
  · exact bound N both.2

theorem normalized_zero : normalized 0 = 0 := by simp [normalized]

theorem normalized_cell (a : ℕ) (b : Bool) :
    normalized a * (if b then (1 : ENNReal) else 0) = normalized (if b then a else 0) := by
  cases b <;> simp [normalized_zero]

theorem normalized_tenth (r : ℕ) (b : Bool) :
    normalized (10 * r) * (if b then ENNReal.ofReal (1 / 10) else 0) =
      normalized (if b then r else 0) := by
  cases b
  · simp [normalized_zero]
  · show normalized (10 * r) * ENNReal.ofReal (1 / 10) = normalized r
    unfold normalized
    rw [← ENNReal.ofReal_mul (by positivity)]
    congr 1
    push_cast
    ring

theorem normalized_sum {ι : Type*} (s : Finset ι) (f : ι → ℕ) :
    ∑ i ∈ s, normalized (f i) = normalized (∑ i ∈ s, f i) := by
  classical
  refine Finset.induction_on s ?_ ?_
  · simp [normalized_zero]
  · intro a s ha ih
    rw [Finset.sum_insert ha, Finset.sum_insert ha, ih, normalized_add]

/-- The numerator (in units of `unit`) of the mass of the unit cell `(east, north)` inside the
rectangle `(E, N)` of the price table: its pixel and its own 20 rails. -/
def cellNumerator (E N : Painted42.Slot 1) (east north : ℕ) : ℕ :=
  (if inCols E east && inCols N north then 100 * pixel 23 (column north) (column east) else 0) +
  (∑ phase : Fin 10, ∑ q : Fin 10,
    if inCols E east && inRows N (10 * north + phase.val) then
      rail 23 (railRow north phase.val) (10 * column east + q.val) else 0) +
  ∑ phase : Fin 10, ∑ q : Fin 10,
    if inRows E (10 * east + phase.val) && inCols N north then
      rail 23 (railRow east phase.val) (10 * column north + q.val) else 0

def topNumerator (E N : Painted42.Slot 1) (east : ℕ) : ℕ :=
  ∑ q : Fin 10, if inCols E east && inRows N 230 then rail 23 230 (10 * column east + q.val) else 0

def rightNumerator (E N : Painted42.Slot 1) (north : ℕ) : ℕ :=
  ∑ q : Fin 10, if inRows E 230 && inCols N north then rail 23 230 (10 * column north + q.val) else 0

theorem interior_value (E N : Painted42.Slot 1) {east north : ℕ} (he : east ≤ 22)
    (hn : north ≤ 22) :
    interiorMass east north (Painted42.rectangle 10 E N) =
      normalized (cellNumerator E N east north) := by
  unfold interiorMass cellNumerator
  simp only [area_volume E N he hn, row_volume E N he north, col_volume E N east hn,
    normalized_cell, normalized_tenth, normalized_sum, normalized_add]

theorem top_volume (E N : Painted42.Slot 1) {east : ℕ} (he : east ≤ 22) (q : Fin 10) :
    (volume : Measure ℝ) ((segMap false 0) ⁻¹'
        ((Painted42.place ![(east : ℤ), ((23 : ℕ) : ℤ)]) ⁻¹' (Painted42.rectangle 10 E N)) ∩
        Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) =
      if inCols E east && inRows N 230 then ENNReal.ofReal (1 / 10) else 0 :=
  row_volume E N he 23 0 q

theorem right_volume (E N : Painted42.Slot 1) {north : ℕ} (hn : north ≤ 22) (q : Fin 10) :
    (volume : Measure ℝ) ((segMap true 0) ⁻¹'
        ((Painted42.place ![((23 : ℕ) : ℤ), (north : ℤ)]) ⁻¹' (Painted42.rectangle 10 E N)) ∩
        Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) =
      if inRows E 230 && inCols N north then ENNReal.ofReal (1 / 10) else 0 :=
  col_volume E N 23 hn 0 q

theorem top_value (E N : Painted42.Slot 1) {east : ℕ} (he : east ≤ 22) :
    topMass east (Painted42.rectangle 10 E N) = normalized (topNumerator E N east) := by
  unfold topMass topNumerator
  simp only [top_volume E N he, normalized_tenth, normalized_sum]

theorem right_value (E N : Painted42.Slot 1) {north : ℕ} (hn : north ≤ 22) :
    rightMass north (Painted42.rectangle 10 E N) = normalized (rightNumerator E N north) := by
  unfold rightMass rightNumerator
  simp only [right_volume E N hn, normalized_tenth, normalized_sum]

/-- The numerator of the painted mass of the rectangle `(E, N)`. -/
def tableNumerator (E N : Painted42.Slot 1) : ℕ :=
  (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, cellNumerator E N east north) +
    (∑ east ∈ Finset.range 23, topNumerator E N east) +
    ∑ north ∈ Finset.range 23, rightNumerator E N north

theorem massTable_value (E N : Painted42.Slot 1) :
    Painted42.massTable seed paint 10 E N = normalized (tableNumerator E N) := by
  have literal := board_literal (Painted42.rectangle_measurable 10 E N) (rectangle_inBox E N)
  have e1 : ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
        interiorMass east north (Painted42.rectangle 10 E N) =
      ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
        normalized (cellNumerator E N east north) :=
    Finset.sum_congr rfl fun east he => Finset.sum_congr rfl fun north hn =>
      interior_value E N (by have := Finset.mem_range.mp he; omega)
        (by have := Finset.mem_range.mp hn; omega)
  have e2 : ∑ east ∈ Finset.range 23, topMass east (Painted42.rectangle 10 E N) =
      ∑ east ∈ Finset.range 23, normalized (topNumerator E N east) :=
    Finset.sum_congr rfl fun east he =>
      top_value E N (by have := Finset.mem_range.mp he; omega)
  have e3 : ∑ north ∈ Finset.range 23, rightMass north (Painted42.rectangle 10 E N) =
      ∑ north ∈ Finset.range 23, normalized (rightNumerator E N north) :=
    Finset.sum_congr rfl fun north hn =>
      right_value E N (by have := Finset.mem_range.mp hn; omega)
  show Painted42.board seed paint 10 23 (Painted42.rectangle 10 E N) = _
  rw [literal, e1, e2, e3]
  unfold tableNumerator
  simp only [normalized_sum, normalized_add]

set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
/-- The painted numerators are the nine prices of the board module (kernel evaluation). -/
theorem tableNumerator_eq :
    ∀ E N : Painted42.Slot 1, tableNumerator E N = price (slotIndex N) (slotIndex E) := by
  decide +kernel

/-- THE NINE RECTANGLE INTEGRALS: hypothesis `integrals` of `deficit_of_cover_and_prices`. -/
theorem integrals : Painted42.massTable seed paint 10 = tapeTable := by
  funext E N
  rw [massTable_value, tableNumerator_eq]
  rfl

/-- THE FAMILY FROM THE REFERENCE COVER ALONE: with the nine prices proved, the cover of the
reference side 23 by the painted board is the only hypothesis left. -/
theorem deficit_of_cover (cover : IsMeasureCover 23 (Painted42.board seed paint 10 23))
    {side : ℕ} (wide : 22 ≤ side) : IsOptimal (side ^ 2 - 7) side :=
  deficit_of_cover_and_prices cover integrals wide

#print axioms massTable_value
#print axioms tableNumerator_eq
#print axioms integrals
#print axioms deficit_of_cover

end SqPack.Board49
