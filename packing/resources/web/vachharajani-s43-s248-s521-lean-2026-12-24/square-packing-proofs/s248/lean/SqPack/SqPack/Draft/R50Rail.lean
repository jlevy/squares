import SqPack.Draft.R50Seed

/-!
Round 50 (Fable).  The paint of `R50Physical` on the seed's segments: which rail entry of the
literal the painted measure reads on the horizontal and on the vertical segments of the panel
`(east, north)` of the reference side (`paint_row`, `paint_col`), with the index maps `column`
(the tenth columns along a rail) and `railRow` (the rail's own row).  Nothing is assumed.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.Board49

theorem reference_interior {n : ℕ} (fit : n ≤ 22) {x : ℝ} (lo : 0 < x) (hi : x < 1) :
    reference (x + n) = x + column n := by
  have nonneg : (0:ℝ) ≤ n := Nat.cast_nonneg n
  by_cases low : n ≤ 9
  · have bound : (n : ℝ) ≤ 9 := by exact_mod_cast low
    rw [reference_low (coordinate := x + n) (by linarith), column, if_neg (by omega)]
  · by_cases high : 13 ≤ n
    · have bound : (13 : ℝ) ≤ n := by exact_mod_cast high
      rw [reference_high (coordinate := x + n) (by linarith), column, if_neg (by omega)]
    · have atLeast : (10 : ℝ) ≤ n := by exact_mod_cast (by omega : 10 ≤ n)
      have atMost : (n : ℝ) ≤ 12 := by exact_mod_cast (by omega : n ≤ 12)
      have fract : Int.fract (x + (n : ℝ)) = x := by
        rw [show x + (n : ℝ) = x + ((n : ℤ) : ℝ) by simp, Int.fract_add_intCast]
        exact Int.fract_eq_self.mpr ⟨lo.le, hi⟩
      rw [reference_wall (coordinate := x + n) (by linarith) (by linarith), fract, column,
        if_pos (by omega)]
      push_cast
      ring

theorem floor_tenths {base : ℕ} {x : ℝ} {q : ℕ} (lo : (q : ℝ) / 10 ≤ x)
    (hi : x < ((q : ℝ) + 1) / 10) : ⌊10 * (x + (base : ℝ))⌋₊ = 10 * base + q := by
  have nonneg : (0:ℝ) ≤ base := Nat.cast_nonneg base
  have qnonneg : (0:ℝ) ≤ q := Nat.cast_nonneg q
  have xnonneg : 0 ≤ x := le_trans (div_nonneg qnonneg (by norm_num)) lo
  refine (Nat.floor_eq_iff (by linarith)).mpr ⟨?_, ?_⟩
  · push_cast
    linarith
  · push_cast
    linarith

/-- The rail row of the reference side that the paint reads on the rail `phase` of the cell `n`. -/
def railRow (n phase : ℕ) : ℕ :=
  if (n = 10 ∧ 1 ≤ phase) ∨ n = 11 ∨ n = 12 then 110 + phase else 10 * n + phase

theorem floor_rail {n : ℕ} (phase : Fin 10) :
    ⌊10 * reference ((phase.val : ℝ) / 10 + n)⌋₊ = railRow n phase.val := by
  have small : (phase.val : ℝ) < 10 := by exact_mod_cast phase.isLt
  have pnonneg : (0:ℝ) ≤ phase.val := Nat.cast_nonneg _
  have nonneg : (0:ℝ) ≤ n := Nat.cast_nonneg n
  by_cases wall : (n = 10 ∧ 1 ≤ phase.val) ∨ n = 11 ∨ n = 12
  · have lo : (10:ℝ) < (phase.val : ℝ) / 10 + n := by
      rcases wall with ⟨ten, positive⟩ | eleven | twelve
      · have one : (1:ℝ) ≤ phase.val := by exact_mod_cast positive
        have cast : (n : ℝ) = 10 := by exact_mod_cast ten
        linarith
      · have cast : (n : ℝ) = 11 := by exact_mod_cast eleven
        linarith
      · have cast : (n : ℝ) = 12 := by exact_mod_cast twelve
        linarith
    have hi : (phase.val : ℝ) / 10 + n < 13 := by
      have cast : (n : ℝ) ≤ 12 := by exact_mod_cast (by omega : n ≤ 12)
      linarith
    have fract : Int.fract ((phase.val : ℝ) / 10 + (n : ℝ)) = (phase.val : ℝ) / 10 := by
      rw [show (phase.val : ℝ) / 10 + (n : ℝ) = (phase.val : ℝ) / 10 + ((n : ℤ) : ℝ) by simp,
        Int.fract_add_intCast]
      exact Int.fract_eq_self.mpr ⟨by positivity, by linarith⟩
    rw [reference_wall lo hi, fract, railRow, if_pos wall]
    refine (Nat.floor_eq_iff (by positivity)).mpr ⟨?_, ?_⟩
    · push_cast
      linarith
    · push_cast
      linarith
  · have coordinate : (phase.val : ℝ) / 10 + n ≤ 10 ∨ 13 ≤ (phase.val : ℝ) / 10 + n := by
      by_cases low : n ≤ 9
      · left
        have cast : (n : ℝ) ≤ 9 := by exact_mod_cast low
        linarith
      · by_cases ten : n = 10
        · left
          have zero : phase.val = 0 := by omega
          have cast : (n : ℝ) = 10 := by exact_mod_cast ten
          have none : (phase.val : ℝ) = 0 := by exact_mod_cast zero
          linarith
        · right
          have cast : (13:ℝ) ≤ n := by exact_mod_cast (by omega : 13 ≤ n)
          linarith
    have same : reference ((phase.val : ℝ) / 10 + n) = (phase.val : ℝ) / 10 + n := by
      rcases coordinate with low | high
      · exact reference_low low
      · exact reference_high high
    rw [same, railRow, if_neg wall]
    refine (Nat.floor_eq_iff (by positivity)).mpr ⟨?_, ?_⟩
    · push_cast
      linarith
    · push_cast
      linarith

theorem onRail_phase (phase : Fin 10) : onRail ((phase.val : ℝ) / 10) := ⟨phase, rfl⟩

theorem not_onRail {q : Fin 10} {x : ℝ} (lo : (q.val : ℝ) / 10 < x)
    (hi : x < ((q.val : ℝ) + 1) / 10) : ¬ onRail x := by
  rintro ⟨phase, same⟩
  by_cases order : phase.val ≤ q.val
  · have cast : (phase.val : ℝ) ≤ q.val := by exact_mod_cast order
    linarith
  · have cast : (q.val : ℝ) + 1 ≤ phase.val := by
      exact_mod_cast (by omega : q.val + 1 ≤ phase.val)
    linarith

/-- ON A HORIZONTAL SEED SEGMENT the paint of the panel `(east, north)` is one rail entry of the
literal: the rail `railRow north phase`, the tenth column `10 * column east + q`. -/
theorem paint_row (idx : Painted42.Lattice) {east north : ℕ} (he : idx 0 = east)
    (hn : idx 1 = north) (eastFit : east ≤ 22) (phase q : Fin 10) {pos : ℝ}
    (lo : (q.val : ℝ) / 10 < pos) (hi : pos < ((q.val : ℝ) + 1) / 10) :
    paint (Painted42.signature 10 23 (Painted42.place idx (segMap false phase pos)))
        (segMap false phase pos) =
      normalized (10 * rail 23 (railRow north phase.val) (10 * column east + q.val)) := by
  have qnonneg : (0:ℝ) ≤ q.val := Nat.cast_nonneg _
  have qsmall : (q.val : ℝ) + 1 ≤ 10 := by exact_mod_cast q.isLt
  have pos0 : 0 < pos := lt_of_le_of_lt (div_nonneg qnonneg (by norm_num)) lo
  have pos1 : pos < 1 := by linarith
  have p0 : segMap false phase pos 0 = pos := by simp [segMap]
  have p1 : segMap false phase pos 1 = (phase.val : ℝ) / 10 := by simp [segMap]
  have ex : Painted42.place idx (segMap false phase pos) 0 = pos + east := by
    simp [Painted42.place, Painted42.displacement, he, p0]
  have ey : Painted42.place idx (segMap false phase pos) 1 = (phase.val : ℝ) / 10 + north := by
    simp [Painted42.place, Painted42.displacement, hn, p1]
  have read (c : ℝ) :
      representativeCoordinate (Painted42.marker ((10:ℕ):ℝ) ((23:ℕ):ℝ) c) = reference c := by
    simp [reference]
  have rail1 : onRail (segMap false phase pos 1) := by
    rw [p1]
    exact onRail_phase phase
  have value : paint (Painted42.signature 10 23 (Painted42.place idx (segMap false phase pos)))
        (segMap false phase pos) =
      normalized (10 * rail 23 ⌊10 * reference ((phase.val : ℝ) / 10 + north)⌋₊
        ⌊10 * reference (pos + east)⌋₊) := by
    unfold paint
    simp only [Painted42.signature, if_pos rail1, ex, ey, read]
  rw [value, floor_rail, reference_interior eastFit pos0 pos1, floor_tenths lo.le hi]

/-- ON A VERTICAL SEED SEGMENT, off the tenth points, the paint of the panel `(east, north)` is
the transposed rail entry: the rail `railRow east phase`, the tenth column `10 * column north + q`. -/
theorem paint_col (idx : Painted42.Lattice) {east north : ℕ} (he : idx 0 = east)
    (hn : idx 1 = north) (northFit : north ≤ 22) (phase q : Fin 10) {pos : ℝ}
    (lo : (q.val : ℝ) / 10 < pos) (hi : pos < ((q.val : ℝ) + 1) / 10) :
    paint (Painted42.signature 10 23 (Painted42.place idx (segMap true phase pos)))
        (segMap true phase pos) =
      normalized (10 * rail 23 (railRow east phase.val) (10 * column north + q.val)) := by
  have qnonneg : (0:ℝ) ≤ q.val := Nat.cast_nonneg _
  have qsmall : (q.val : ℝ) + 1 ≤ 10 := by exact_mod_cast q.isLt
  have pos0 : 0 < pos := lt_of_le_of_lt (div_nonneg qnonneg (by norm_num)) lo
  have pos1 : pos < 1 := by linarith
  have p0 : segMap true phase pos 0 = (phase.val : ℝ) / 10 := by simp [segMap]
  have p1 : segMap true phase pos 1 = pos := by simp [segMap]
  have ex : Painted42.place idx (segMap true phase pos) 0 = (phase.val : ℝ) / 10 + east := by
    simp [Painted42.place, Painted42.displacement, he, p0]
  have ey : Painted42.place idx (segMap true phase pos) 1 = pos + north := by
    simp [Painted42.place, Painted42.displacement, hn, p1]
  have read (c : ℝ) :
      representativeCoordinate (Painted42.marker ((10:ℕ):ℝ) ((23:ℕ):ℝ) c) = reference c := by
    simp [reference]
  have off1 : ¬ onRail (segMap true phase pos 1) := by
    rw [p1]
    exact not_onRail lo hi
  have rail0 : onRail (segMap true phase pos 0) := by
    rw [p0]
    exact onRail_phase phase
  have value : paint (Painted42.signature 10 23 (Painted42.place idx (segMap true phase pos)))
        (segMap true phase pos) =
      normalized (10 * rail 23 ⌊10 * reference ((phase.val : ℝ) / 10 + east)⌋₊
        ⌊10 * reference (pos + north)⌋₊) := by
    unfold paint
    simp only [Painted42.signature, if_neg off1, if_pos rail0, ex, ey, read]
  rw [value, floor_rail, reference_interior northFit pos0 pos1, floor_tenths lo.le hi]

#print axioms floor_rail
#print axioms paint_row
#print axioms paint_col

end SqPack.Board49
