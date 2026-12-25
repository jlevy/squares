import SqPack.Draft.R50Wall

/-!
Round 50 (Fable).  The volumes that `board_literal` needs on the nine rectangles of
`Painted42.massTable`: the area of a rectangle in a unit cell (`area_volume`) and its length on a
tenth of a seed segment (`row_volume`, `col_volume`), by the cell and rail tests `inCols`,
`inRows` of the three bands `[0, 11]`, `(11, 12]`, `(12, 23]`.  Nothing is assumed.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.Board49

theorem band_low (x : ℝ) :
    x ∈ Painted42.band 10 (Sum.inl false : Painted42.Slot 1) ↔ 0 ≤ x ∧ x ≤ 11 := by
  simp only [Painted42.band, mem_Icc]
  norm_num

theorem band_mid (idx : Fin 1) (x : ℝ) :
    x ∈ Painted42.band 10 (Sum.inr idx : Painted42.Slot 1) ↔ 11 < x ∧ x ≤ 12 := by
  have zero : idx = 0 := Subsingleton.elim _ _
  subst zero
  simp only [Painted42.band, mem_Ioc]
  norm_num

theorem band_high (x : ℝ) :
    x ∈ Painted42.band 10 (Sum.inl true : Painted42.Slot 1) ↔ 12 < x ∧ x ≤ 23 := by
  simp only [Painted42.band, mem_Ioc]
  norm_num

/-- The unit cells (columns or rows) of a band. -/
def inCols : Painted42.Slot 1 → ℕ → Bool
  | .inl false, n => decide (n ≤ 10)
  | .inr _, n => decide (n = 11)
  | .inl true, n => decide (12 ≤ n ∧ n ≤ 22)

/-- The rails (by their true row `10 * cell + phase`) of a band. -/
def inRows : Painted42.Slot 1 → ℕ → Bool
  | .inl false, r => decide (r ≤ 110)
  | .inr _, r => decide (111 ≤ r ∧ r ≤ 120)
  | .inl true, r => decide (121 ≤ r ∧ r ≤ 230)

theorem interior_mem (s : Painted42.Slot 1) {n : ℕ} (fit : n ≤ 22) {x : ℝ} (lo : 0 < x)
    (hi : x < 1) : x + n ∈ Painted42.band 10 s ↔ inCols s n = true := by
  have nonneg : (0:ℝ) ≤ n := Nat.cast_nonneg n
  have fitR : (n : ℝ) ≤ 22 := by exact_mod_cast fit
  rcases s with (_ | _) | idx
  · rw [band_low]
    simp only [inCols, decide_eq_true_eq]
    constructor
    · rintro ⟨-, upper⟩
      have real : (n : ℝ) < 11 := by linarith
      have nat : n < 11 := by exact_mod_cast real
      omega
    · intro small
      have real : (n : ℝ) ≤ 10 := by exact_mod_cast small
      constructor <;> linarith
  · rw [band_high]
    simp only [inCols, decide_eq_true_eq]
    constructor
    · rintro ⟨lower, -⟩
      have real : (11 : ℝ) < n := by linarith
      have nat : 11 < n := by exact_mod_cast real
      omega
    · rintro ⟨large, -⟩
      have real : (12 : ℝ) ≤ n := by exact_mod_cast large
      constructor <;> linarith
  · rw [band_mid]
    simp only [inCols, decide_eq_true_eq]
    constructor
    · rintro ⟨lower, upper⟩
      have r1 : (10 : ℝ) < n := by linarith
      have r2 : (n : ℝ) < 12 := by linarith
      have n1 : 10 < n := by exact_mod_cast r1
      have n2 : n < 12 := by exact_mod_cast r2
      omega
    · intro same
      have real : (n : ℝ) = 11 := by exact_mod_cast same
      constructor <;> linarith

theorem rail_mem (s : Painted42.Slot 1) (n : ℕ) (phase : Fin 10) :
    (phase.val : ℝ) / 10 + n ∈ Painted42.band 10 s ↔ inRows s (10 * n + phase.val) = true := by
  have nonneg : (0:ℝ) ≤ n := Nat.cast_nonneg n
  have pnonneg : (0:ℝ) ≤ phase.val := Nat.cast_nonneg _
  have cast : ((10 * n + phase.val : ℕ) : ℝ) = 10 * (n : ℝ) + (phase.val : ℝ) := by simp
  rcases s with (_ | _) | idx
  · rw [band_low]
    simp only [inRows, decide_eq_true_eq]
    constructor
    · rintro ⟨-, upper⟩
      have real : ((10 * n + phase.val : ℕ) : ℝ) ≤ 110 := by rw [cast]; linarith
      exact_mod_cast real
    · intro small
      have real : ((10 * n + phase.val : ℕ) : ℝ) ≤ 110 := by exact_mod_cast small
      rw [cast] at real
      constructor
      · positivity
      · linarith
  · rw [band_high]
    simp only [inRows, decide_eq_true_eq]
    constructor
    · rintro ⟨lower, upper⟩
      have r1 : (120 : ℝ) < ((10 * n + phase.val : ℕ) : ℝ) := by rw [cast]; linarith
      have r2 : ((10 * n + phase.val : ℕ) : ℝ) ≤ 230 := by rw [cast]; linarith
      have n1 : 120 < 10 * n + phase.val := by exact_mod_cast r1
      have n2 : 10 * n + phase.val ≤ 230 := by exact_mod_cast r2
      omega
    · rintro ⟨large, small⟩
      have r1 : (121 : ℝ) ≤ ((10 * n + phase.val : ℕ) : ℝ) := by exact_mod_cast large
      have r2 : ((10 * n + phase.val : ℕ) : ℝ) ≤ 230 := by exact_mod_cast small
      rw [cast] at r1 r2
      constructor <;> linarith
  · rw [band_mid]
    simp only [inRows, decide_eq_true_eq]
    constructor
    · rintro ⟨lower, upper⟩
      have r1 : (110 : ℝ) < ((10 * n + phase.val : ℕ) : ℝ) := by rw [cast]; linarith
      have r2 : ((10 * n + phase.val : ℕ) : ℝ) ≤ 120 := by rw [cast]; linarith
      have n1 : 110 < 10 * n + phase.val := by exact_mod_cast r1
      have n2 : 10 * n + phase.val ≤ 120 := by exact_mod_cast r2
      omega
    · rintro ⟨large, small⟩
      have r1 : (111 : ℝ) ≤ ((10 * n + phase.val : ℕ) : ℝ) := by exact_mod_cast large
      have r2 : ((10 * n + phase.val : ℕ) : ℝ) ≤ 120 := by exact_mod_cast small
      rw [cast] at r1 r2
      constructor <;> linarith

theorem cell_volume : (volume : Measure Plane) cell = 1 := by
  have shape : cell = Set.pi univ fun _ : Fin 2 => Ico (0:ℝ) 1 := by
    ext point
    simp [cell, Fin.forall_fin_two]
  rw [shape, Real.volume_pi_Ico]
  simp

theorem rect_place (E N : Painted42.Slot 1) (east north : ℕ) (point : Plane) :
    Painted42.place ![(east : ℤ), (north : ℤ)] point ∈ Painted42.rectangle 10 E N ↔
      point 0 + east ∈ Painted42.band 10 E ∧ point 1 + north ∈ Painted42.band 10 N := by
  have ex : Painted42.place ![(east : ℤ), (north : ℤ)] point 0 = point 0 + east := by
    simp [Painted42.place, Painted42.displacement]
  have ey : Painted42.place ![(east : ℤ), (north : ℤ)] point 1 = point 1 + north := by
    simp [Painted42.place, Painted42.displacement]
  show Painted42.place ![(east : ℤ), (north : ℤ)] point 0 ∈ Painted42.band 10 E ∧
    Painted42.place ![(east : ℤ), (north : ℤ)] point 1 ∈ Painted42.band 10 N ↔ _
  rw [ex, ey]

/-- The area of a rectangle of the price table inside the unit cell `(east, north)`. -/
theorem area_volume (E N : Painted42.Slot 1) {east north : ℕ} (eastFit : east ≤ 22)
    (northFit : north ≤ 22) :
    (volume : Measure Plane)
      ((Painted42.place ![(east : ℤ), (north : ℤ)]) ⁻¹' (Painted42.rectangle 10 E N) ∩ cell) =
      if inCols E east && inCols N north then 1 else 0 := by
  have nullRails : (volume : Measure Plane)
      ({point : Plane | onRail (point 0)} ∪ {point : Plane | onRail (point 1)}) = 0 :=
    measure_union_null (rails_null 0) (rails_null 1)
  have inside {point : Plane} (inCell : point ∈ cell) (off0 : ¬ onRail (point 0))
      (off1 : ¬ onRail (point 1)) :
      (Painted42.place ![(east : ℤ), (north : ℤ)] point ∈ Painted42.rectangle 10 E N ↔
        (inCols E east = true ∧ inCols N north = true)) := by
    have both : point 0 ∈ Ico (0:ℝ) 1 ∧ point 1 ∈ Ico (0:ℝ) 1 := inCell
    have x0 : 0 < point 0 := lt_of_le_of_ne both.1.1 fun zero => off0 ⟨0, by simp [← zero]⟩
    have y0 : 0 < point 1 := lt_of_le_of_ne both.2.1 fun zero => off1 ⟨0, by simp [← zero]⟩
    rw [rect_place, interior_mem E eastFit x0 both.1.2, interior_mem N northFit y0 both.2.2]
  by_cases full : inCols E east = true ∧ inCols N north = true
  · rw [if_pos (by simp [full.1, full.2] : (inCols E east && inCols N north) = true)]
    refine le_antisymm ((measure_mono inter_subset_right).trans_eq cell_volume) ?_
    have cover : cell ⊆ ((Painted42.place ![(east : ℤ), (north : ℤ)]) ⁻¹'
        (Painted42.rectangle 10 E N) ∩ cell) ∪
        ({point : Plane | onRail (point 0)} ∪ {point : Plane | onRail (point 1)}) := by
      intro point inCell
      by_cases off0 : onRail (point 0)
      · exact Or.inr (Or.inl off0)
      · by_cases off1 : onRail (point 1)
        · exact Or.inr (Or.inr off1)
        · exact Or.inl ⟨(inside inCell off0 off1).mpr full, inCell⟩
    have step := (measure_mono (μ := (volume : Measure Plane)) cover).trans (measure_union_le _ _)
    rw [nullRails, add_zero, cell_volume] at step
    exact step
  · have none : ¬ (inCols E east && inCols N north) = true := fun both =>
      full (by simpa [Bool.and_eq_true] using both)
    rw [if_neg none]
    refine measure_mono_null ?_ nullRails
    intro point mem
    by_cases off0 : onRail (point 0)
    · exact Or.inl off0
    · by_cases off1 : onRail (point 1)
      · exact Or.inr off1
      · exact (full ((inside mem.2 off0 off1).mp mem.1)).elim

/-- The length of a set on one tenth of `[0, 1)` when membership inside the open tenth is one
fixed proposition. -/
theorem tenth_volume (c : Prop) [Decidable c] (U : Set ℝ) (q : Fin 10)
    (rule : ∀ pos : ℝ, (q.val : ℝ) / 10 < pos → pos < ((q.val : ℝ) + 1) / 10 → (pos ∈ U ↔ c)) :
    (volume : Measure ℝ) (U ∩ Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) =
      if c then ENNReal.ofReal (1 / 10) else 0 := by
  have width : ((q.val : ℝ) + 1) / 10 - (q.val : ℝ) / 10 = 1 / 10 := by ring
  by_cases holds : c
  · rw [if_pos holds]
    refine le_antisymm ?_ ?_
    · calc volume (U ∩ Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10))
          ≤ volume (Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) :=
            measure_mono inter_subset_right
        _ = ENNReal.ofReal (1 / 10) := by rw [Real.volume_Ico, width]
    · calc ENNReal.ofReal (1 / 10)
          = volume (Ioo ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) := by
            rw [Real.volume_Ioo, width]
        _ ≤ volume (U ∩ Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) :=
            measure_mono fun pos mem => ⟨(rule pos mem.1 mem.2).mpr holds, mem.1.le, mem.2⟩
  · rw [if_neg holds]
    refine measure_mono_null ?_ (Real.volume_singleton (a := (q.val : ℝ) / 10))
    intro pos mem
    by_contra notEnd
    exact holds ((rule pos (lt_of_le_of_ne mem.2.1 fun same => notEnd same.symm) mem.2.2).mp mem.1)

/-- The length of a rectangle of the price table on a tenth of a horizontal seed segment. -/
theorem row_volume (E N : Painted42.Slot 1) {east : ℕ} (eastFit : east ≤ 22) (north : ℕ)
    (phase q : Fin 10) :
    (volume : Measure ℝ) ((segMap false phase) ⁻¹'
        ((Painted42.place ![(east : ℤ), (north : ℤ)]) ⁻¹' (Painted42.rectangle 10 E N)) ∩
        Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) =
      if inCols E east && inRows N (10 * north + phase.val) then ENNReal.ofReal (1 / 10) else 0 := by
  refine tenth_volume _ _ q fun pos lo hi => ?_
  have qnonneg : (0:ℝ) ≤ q.val := Nat.cast_nonneg _
  have qsmall : (q.val : ℝ) + 1 ≤ 10 := by exact_mod_cast q.isLt
  have pos0 : 0 < pos := lt_of_le_of_lt (div_nonneg qnonneg (by norm_num)) lo
  have pos1 : pos < 1 := by linarith
  have p0 : segMap false phase pos 0 = pos := by simp [segMap]
  have p1 : segMap false phase pos 1 = (phase.val : ℝ) / 10 := by simp [segMap]
  show Painted42.place ![(east : ℤ), (north : ℤ)] (segMap false phase pos) ∈
    Painted42.rectangle 10 E N ↔ _
  rw [rect_place, p0, p1, interior_mem E eastFit pos0 pos1, rail_mem N north phase,
    Bool.and_eq_true]

/-- The length of a rectangle of the price table on a tenth of a vertical seed segment. -/
theorem col_volume (E N : Painted42.Slot 1) (east : ℕ) {north : ℕ} (northFit : north ≤ 22)
    (phase q : Fin 10) :
    (volume : Measure ℝ) ((segMap true phase) ⁻¹'
        ((Painted42.place ![(east : ℤ), (north : ℤ)]) ⁻¹' (Painted42.rectangle 10 E N)) ∩
        Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) =
      if inRows E (10 * east + phase.val) && inCols N north then ENNReal.ofReal (1 / 10) else 0 := by
  refine tenth_volume _ _ q fun pos lo hi => ?_
  have qnonneg : (0:ℝ) ≤ q.val := Nat.cast_nonneg _
  have qsmall : (q.val : ℝ) + 1 ≤ 10 := by exact_mod_cast q.isLt
  have pos0 : 0 < pos := lt_of_le_of_lt (div_nonneg qnonneg (by norm_num)) lo
  have pos1 : pos < 1 := by linarith
  have p0 : segMap true phase pos 0 = (phase.val : ℝ) / 10 := by simp [segMap]
  have p1 : segMap true phase pos 1 = pos := by simp [segMap]
  show Painted42.place ![(east : ℤ), (north : ℤ)] (segMap true phase pos) ∈
    Painted42.rectangle 10 E N ↔ _
  rw [rect_place, p0, p1, rail_mem E east phase, interior_mem N northFit pos0 pos1,
    Bool.and_eq_true]

#print axioms area_volume
#print axioms row_volume
#print axioms col_volume

end SqPack.Board49
