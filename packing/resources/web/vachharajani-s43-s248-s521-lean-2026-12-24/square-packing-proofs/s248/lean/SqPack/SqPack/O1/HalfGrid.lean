import SqPack.O1.LowGrid

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# An integer table of height 20 with ends of depth `D + 1/2`, used from the height 19 on

`GridTable` and `LowGrid` treat tables whose two ends have a whole depth `D`.  The tables for the height 19 have height 20 and ends of depth 17/2.
Then the unit row that is taken out or repeated is one row of unit cells, `D + 1 ≤ y < D + 2`.

* `Grid.RepeatsHalf`, `Grid.halfPeriod` : equal rows of numbers make the measure periodic between the ends;
* `Grid.unitRow_le`, `Grid.withoutRow_le` : the mass of that row, and of the reference without it, as sums of the numbers;
* `Grid.mid_of_cover` : a table of height 20 that is used from the height 19 on: all that is left is the cover condition.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42

/-! ### Period one -/

/-- The numbers repeat with period one between two ends of depth `D + 1/2`. -/
structure Grid.RepeatsHalf (T : Grid) (D : ℕ) : Prop where
  room : D + 4 ≤ T.B
  v : ∀ i < 10*T.w+1, ∀ j < 20, T.v i (10*D+5+j) = T.v i (10*D+5+j+10)
  h : ∀ i < 10*T.w, ∀ j < 19, T.h i (10*D+6+j) = T.h i (10*D+6+j+10)
  c : ∀ i < T.w, ∀ j < 3, T.c i (D+j) = T.c i (D+j+1)

/-- Equal rows of numbers make the measure periodic between the ends. -/
theorem Grid.halfPeriod (T : Grid) {D : ℕ} (rep : T.RepeatsHalf D) : UnitPeriod ((D:ℝ)+1/2) T.measure := by
  intro S meas range
  have room := rep.room
  have shifted : MeasurableSet (up ⁻¹' S) := measurable_up meas
  have one : ∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf (up ⁻¹' S) i ∩ tenth j) =
      ∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf S i ∩ tenth j) := by
    refine Finset.sum_congr rfl fun i mem => ?_
    have turn : ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf (up ⁻¹' S) i ∩ tenth j) =
        ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf S i ∩ tenth (j+10)) :=
      Finset.sum_congr rfl fun j _ => by rw [col_up]
    rw [turn]
    refine shift_sum (a := 10*D+5) (m := 20) (fun j => ((T.v i j : ℕ) : ENNReal)) (fun j => volume (colOf S i ∩ tenth j)) ?_ ?_ (by omega)
    · intro k out
      have empty : colOf S i ∩ tenth k = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun y inside => out ?_
        obtain ⟨mem, low, high⟩ := inside
        have bounds : (D:ℝ) + 1/2 + 1 < y ∧ y < (D:ℝ) + 1/2 + 3 := range _ mem
        have low' : (k:ℝ)/10 ≤ y := low
        have high' : y < ((k:ℝ)+1)/10 := high
        have first : (10*D+15 : ℕ) < k + 1 := by
          have real : ((10*D+15 : ℕ) : ℝ) < ((k+1 : ℕ) : ℝ) := by push_cast; linarith [bounds.1]
          exact_mod_cast real
        have last : k < 10*D+35 := by
          have real : (k:ℝ) < ((10*D+35 : ℕ) : ℝ) := by push_cast; linarith [bounds.2]
          exact_mod_cast real
        omega
      show volume (colOf S i ∩ tenth k) = 0
      rw [empty, measure_empty]
    · intro j low high
      obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le low
      exact congrArg (Nat.cast : ℕ → ENNReal) (rep.v i (Finset.mem_range.mp mem) k (by omega))
  have two : ∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf (up ⁻¹' S) j ∩ tenth i) =
      ∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf S j ∩ tenth i) := by
    refine Finset.sum_congr rfl fun i mem => ?_
    have turn : ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf (up ⁻¹' S) j ∩ tenth i) =
        ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf S (j+10) ∩ tenth i) :=
      Finset.sum_congr rfl fun j _ => by rw [row_up]
    rw [turn]
    refine shift_sum (a := 10*D+6) (m := 19) (fun j => ((T.h i j : ℕ) : ENNReal)) (fun j => volume (rowOf S j ∩ tenth i)) ?_ ?_ (by omega)
    · intro k out
      have empty : rowOf S k ∩ tenth i = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun x inside => out ?_
        have bounds : (D:ℝ) + 1/2 + 1 < (k:ℝ)/10 ∧ (k:ℝ)/10 < (D:ℝ) + 1/2 + 3 := range _ inside.1
        have first : (10*D+15 : ℕ) < k := by
          have real : ((10*D+15 : ℕ) : ℝ) < (k:ℝ) := by push_cast; linarith [bounds.1]
          exact_mod_cast real
        have last : k < 10*D+35 := by
          have real : (k:ℝ) < ((10*D+35 : ℕ) : ℝ) := by push_cast; linarith [bounds.2]
          exact_mod_cast real
        omega
      show volume (rowOf S k ∩ tenth i) = 0
      rw [empty, measure_empty]
    · intro j low high
      obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le low
      exact congrArg (Nat.cast : ℕ → ENNReal) (rep.h i (Finset.mem_range.mp mem) k (by omega))
  have three : ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (up ⁻¹' S ∩ unitCell i j) =
      ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (S ∩ unitCell i j) := by
    refine Finset.sum_congr rfl fun i mem => ?_
    have turn : ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (up ⁻¹' S ∩ unitCell i j) =
        ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (S ∩ unitCell i (j+1)) :=
      Finset.sum_congr rfl fun j _ => by rw [cell_up]
    rw [turn]
    refine shift_sum (a := D) (m := 3) (fun j => ((T.c i j : ℕ) : ENNReal)) (fun j => volume (S ∩ unitCell i j)) ?_ ?_ (by omega)
    · intro k out
      have empty : S ∩ unitCell i k = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun p inside => out ?_
        obtain ⟨mem, -, low, high⟩ := inside
        have bounds : (D:ℝ) + 1/2 + 1 < p 1 ∧ p 1 < (D:ℝ) + 1/2 + 3 := range _ mem
        have first : 2*D+1 < 2*k := by
          have real : ((2*D+1 : ℕ) : ℝ) < ((2*k : ℕ) : ℝ) := by push_cast; linarith [bounds.1]
          exact_mod_cast real
        have last : 2*k < 2*D+7 := by
          have real : ((2*k : ℕ) : ℝ) < ((2*D+7 : ℕ) : ℝ) := by push_cast; linarith [bounds.2]
          exact_mod_cast real
        omega
      show volume (S ∩ unitCell i k) = 0
      rw [empty, measure_empty]
    · intro j low high
      obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le low
      exact congrArg (Nat.cast : ℕ → ENNReal) (rep.c i (Finset.mem_range.mp mem) k (by omega))
  rw [T.measure_apply, T.measure_apply, T.mass_apply shifted, T.mass_apply meas, one, two, three]

/-! ### The unit row, and the reference without it -/

/-- The pieces of the unit row `D + 1 ≤ y < D + 2`. -/
def rowPiece (D j : ℕ) : ℕ := bif Nat.ble (10*D+10) j && Nat.ble (j+1) (10*D+20) then 2 else 0

/-- Its cells: one row. -/
def rowCell (D j : ℕ) : ℕ := bif Nat.beq j (D+1) then 20 else 0

/-- The pieces outside that row. -/
def offPiece (D j : ℕ) : ℕ := bif Nat.ble (10*D+10) j && Nat.ble (j+1) (10*D+20) then 0 else 2

/-- The cells outside it. -/
def offCell (D j : ℕ) : ℕ := bif Nat.beq j (D+1) then 0 else 20

theorem rowPiece_in {D j : ℕ} (low : 10*D+10 ≤ j) (high : j < 10*D+20) : rowPiece D j = 2 := by
  unfold rowPiece
  rw [Nat.ble_eq_true_of_le low, Nat.ble_eq_true_of_le (show j+1 ≤ 10*D+20 from high)]
  rfl

theorem rowCell_in {D j : ℕ} (same : j = D+1) : rowCell D j = 20 := by
  unfold rowCell
  cases h : Nat.beq j (D+1) with
  | true => rfl
  | false =>
    rw [same, Nat.beq_refl] at h
    exact absurd h (by decide)

theorem offPiece_out {D j : ℕ} (out : ¬ (10*D+10 ≤ j ∧ j < 10*D+20)) : offPiece D j = 2 := by
  unfold offPiece
  cases h : (Nat.ble (10*D+10) j && Nat.ble (j+1) (10*D+20)) with
  | false => rfl
  | true =>
    obtain ⟨one, two⟩ := and_split h
    have low : 10*D+10 ≤ j := Nat.le_of_ble_eq_true one
    have high : j + 1 ≤ 10*D+20 := Nat.le_of_ble_eq_true two
    exact False.elim (out ⟨low, high⟩)

theorem offCell_out {D j : ℕ} (out : j ≠ D+1) : offCell D j = 20 := by
  unfold offCell
  cases h : Nat.beq j (D+1) with
  | false => rfl
  | true => exact False.elim (out (Nat.eq_of_beq_eq_true h))

/-- The mass of the unit row `D + 1 ≤ y < D + 2`. -/
theorem Grid.unitRow_le (T : Grid) (w : ℝ) (D : ℕ) : T.measure (rowSet w ((D:ℝ)+1/2)) * ((200000000 : ℕ) : ENNReal) ≤
    ((T.count (rowPiece D) (rowPiece D) (rowCell D) : ℕ) : ENNReal) := by
  refine T.measure_le (measurable_rowSet w ((D:ℝ)+1/2)) _ _ _ (fun i j => ?_) (fun i j => ?_) (fun i j => ?_)
  · by_cases mem : 10*D+10 ≤ j ∧ j < 10*D+20
    · rw [rowPiece_in mem.1 mem.2]
      exact tenth_volume_le _ _
    · have empty : colOf (rowSet w ((D:ℝ)+1/2)) i ∩ tenth j = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun y inside => mem ?_
        obtain ⟨⟨-, low, high⟩, first, last⟩ := inside
        have low' : (D:ℝ) + 1/2 + 1/2 ≤ y := low
        have high' : y < (D:ℝ) + 1/2 + 3/2 := high
        have first' : (j:ℝ)/10 ≤ y := first
        have last' : y < ((j:ℝ)+1)/10 := last
        have one : 10*D+10 < j+1 := by
          have real : ((10*D+10 : ℕ) : ℝ) < ((j+1 : ℕ) : ℝ) := by push_cast; linarith
          exact_mod_cast real
        have two : j < 10*D+20 := by
          have real : (j:ℝ) < ((10*D+20 : ℕ) : ℝ) := by push_cast; linarith
          exact_mod_cast real
        omega
      rw [empty, measure_empty, zero_mul]
      exact bot_le
  · by_cases mem : 10*D+10 ≤ j ∧ j < 10*D+20
    · rw [rowPiece_in mem.1 mem.2]
      exact tenth_volume_le _ _
    · have empty : rowOf (rowSet w ((D:ℝ)+1/2)) j ∩ tenth i = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun x inside => mem ?_
        obtain ⟨⟨-, low, high⟩, -⟩ := inside
        have low' : (D:ℝ) + 1/2 + 1/2 ≤ (j:ℝ)/10 := low
        have high' : (j:ℝ)/10 < (D:ℝ) + 1/2 + 3/2 := high
        have one : 10*D+10 ≤ j := by
          have real : ((10*D+10 : ℕ) : ℝ) ≤ (j:ℝ) := by push_cast; linarith
          exact_mod_cast real
        have two : j < 10*D+20 := by
          have real : (j:ℝ) < ((10*D+20 : ℕ) : ℝ) := by push_cast; linarith
          exact_mod_cast real
        exact ⟨one, two⟩
      rw [empty, measure_empty, zero_mul]
      exact bot_le
  · by_cases same : j = D+1
    · rw [rowCell_in same]
      exact cell_volume_le _ _ _
    · have empty : rowSet w ((D:ℝ)+1/2) ∩ unitCell i j = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun p inside => same ?_
        obtain ⟨⟨-, low, high⟩, -, first, last⟩ := inside
        have one : D+1 < j+1 := by
          have real : ((D+1 : ℕ) : ℝ) < ((j+1 : ℕ) : ℝ) := by push_cast; linarith
          exact_mod_cast real
        have two : j < D+2 := by
          have real : (j:ℝ) < ((D+2 : ℕ) : ℝ) := by push_cast; linarith
          exact_mod_cast real
        omega
      rw [empty, measure_empty, zero_mul]
      exact bot_le

/-- The mass of the reference without that row. -/
theorem Grid.withoutRow_le (T : Grid) (w b : ℝ) (D : ℕ) : T.measure (rect ![w, b] \ rowSet w ((D:ℝ)+1/2)) * ((200000000 : ℕ) : ENNReal) ≤
    ((T.count (offPiece D) (offPiece D) (offCell D) : ℕ) : ENNReal) := by
  refine T.measure_le ((rect_measurable _).diff (measurable_rowSet w ((D:ℝ)+1/2))) _ _ _ (fun i j => ?_) (fun i j => ?_) (fun i j => ?_)
  · by_cases mem : 10*D+10 ≤ j ∧ j < 10*D+20
    · have empty : colOf (rect ![w, b] \ rowSet w ((D:ℝ)+1/2)) i ∩ tenth j = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun y inside => ?_
        obtain ⟨⟨within, out⟩, first, last⟩ := inside
        have bounds := rect_bounds within
        have first' : (j:ℝ)/10 ≤ y := first
        have last' : y < ((j:ℝ)+1)/10 := last
        have low : ((10*D+10 : ℕ) : ℝ) ≤ (j:ℝ) := Nat.cast_le.mpr mem.1
        have high : ((j+1 : ℕ) : ℝ) ≤ ((10*D+20 : ℕ) : ℝ) := Nat.cast_le.mpr mem.2
        push_cast at low high
        have one : (D:ℝ) + 1/2 + 1/2 ≤ y := by linarith
        have two : y < (D:ℝ) + 1/2 + 3/2 := by linarith
        exact out ⟨bounds.1, one, two⟩
      rw [empty, measure_empty, zero_mul]
      exact bot_le
    · rw [offPiece_out mem]
      exact tenth_volume_le _ _
  · by_cases mem : 10*D+10 ≤ j ∧ j < 10*D+20
    · have empty : rowOf (rect ![w, b] \ rowSet w ((D:ℝ)+1/2)) j ∩ tenth i = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun x inside => ?_
        obtain ⟨⟨within, out⟩, -⟩ := inside
        have bounds := rect_bounds within
        have low : ((10*D+10 : ℕ) : ℝ) ≤ (j:ℝ) := Nat.cast_le.mpr mem.1
        have high : ((j+1 : ℕ) : ℝ) ≤ ((10*D+20 : ℕ) : ℝ) := Nat.cast_le.mpr mem.2
        push_cast at low high
        have one : (D:ℝ) + 1/2 + 1/2 ≤ (j:ℝ)/10 := by linarith
        have two : (j:ℝ)/10 < (D:ℝ) + 1/2 + 3/2 := by linarith
        exact out ⟨bounds.1, one, two⟩
      rw [empty, measure_empty, zero_mul]
      exact bot_le
    · rw [offPiece_out mem]
      exact tenth_volume_le _ _
  · by_cases same : j = D+1
    · have empty : (rect ![w, b] \ rowSet w ((D:ℝ)+1/2)) ∩ unitCell i j = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun p inside => ?_
        have bounds := rect_bounds inside.1.1
        have low : (j:ℝ) ≤ p 1 := inside.2.2.1
        have top : p 1 < (j:ℝ)+1 := inside.2.2.2
        rw [same] at low top
        push_cast at low top
        have one : (D:ℝ) + 1/2 + 1/2 ≤ p 1 := by linarith
        have two : p 1 < (D:ℝ) + 1/2 + 3/2 := by linarith
        exact inside.1.2 ⟨bounds.1, one, two⟩
      rw [empty, measure_empty, zero_mul]
      exact bot_le
    · rw [offCell_out same]
      exact cell_volume_le _ _ _

/-! ### From the numbers to `LowTable` -/

/-- The numbers repeat, as a program. -/
def Grid.repeatsHalf (T : Grid) (D : ℕ) : Bool :=
  Nat.ble (D+4) T.B &&
  (upto (10*T.w+1) (fun i => upto 20 fun j => Nat.beq (T.v i (10*D+5+j)) (T.v i (10*D+5+j+10))) &&
  (upto (10*T.w) (fun i => upto 19 fun j => Nat.beq (T.h i (10*D+6+j)) (T.h i (10*D+6+j+10))) &&
   upto T.w (fun i => upto 3 fun j => Nat.beq (T.c i (D+j)) (T.c i (D+j+1)))))

theorem Grid.repeatsHalf_sound (T : Grid) {D : ℕ} (ok : T.repeatsHalf D = true) : T.RepeatsHalf D := by
  unfold Grid.repeatsHalf at ok
  obtain ⟨room, rest⟩ := and_split ok
  obtain ⟨one, rest⟩ := and_split rest
  obtain ⟨two, three⟩ := and_split rest
  exact ⟨Nat.le_of_ble_eq_true room,
    fun i hi j hj => Nat.eq_of_beq_eq_true (upto_spec (upto_spec one i hi) j hj),
    fun i hi j hj => Nat.eq_of_beq_eq_true (upto_spec (upto_spec two i hi) j hj),
    fun i hi j hj => Nat.eq_of_beq_eq_true (upto_spec (upto_spec three i hi) j hj)⟩

/-- The comparisons for a table of height 20 used from the height 19 on: `P` is the mass without one unit row and `R` that of the row, in units of
`1/(2 10^8)`. -/
def low19 (w P R : ℕ) : Bool := Nat.ble R (w*200000000) && Nat.ble (P + 1) ((w*19-7)*200000000)

/-- **A table of height 20 with ends of depth `D + 1/2`, used from the height 19 on**: all that is left is the cover condition. -/
theorem Grid.mid_of_cover (T : Grid) {w D P R : ℕ} (tall : T.B = 20) (rep : T.repeatsHalf D = true)
    (whole : Nat.beq (T.total (offPiece D) (offPiece D) (offCell D)) P = true)
    (row : Nat.beq (T.total (rowPiece D) (rowPiece D) (rowCell D)) R = true) (less : low19 w P R = true)
    (cover : IsRectCover ![(w:ℝ), ((20 : ℕ) : ℝ)] T.measure) : LowTable w 19 T.measure := by
  have repeats := T.repeatsHalf_sound rep
  have countP : T.count (offPiece D) (offPiece D) (offCell D) = P := by rw [← T.total_eq]; exact Nat.eq_of_beq_eq_true whole
  have countR : T.count (rowPiece D) (rowPiece D) (rowCell D) = R := by rw [← T.total_eq]; exact Nat.eq_of_beq_eq_true row
  unfold low19 at less
  obtain ⟨flat, small⟩ := and_split less
  have flat := Nat.le_of_ble_eq_true flat
  have small := Nat.le_of_ble_eq_true small
  have m0 := T.withoutRow_le (w:ℝ) ((20 : ℕ) : ℝ) D
  have m1 := T.unitRow_le (w:ℝ) D
  rw [countP] at m0
  rw [countR] at m1
  have rowle : T.measure (rowSet (w:ℝ) ((D:ℝ)+1/2)) ≤ ((w : ℕ) : ENNReal) := atmost_of_count m1 flat
  have rest : T.measure (rect ![(w:ℝ), ((20 : ℕ) : ℝ)] \ rowSet (w:ℝ) ((D:ℝ)+1/2)) < ((w*19-7 : ℕ) : ENNReal) := below_of_count m0 small
  have nat := repeats.room
  rw [tall] at nat
  have deep : (0:ℝ) ≤ (D:ℝ) + 1/2 := by
    have nonneg : (0:ℝ) ≤ (D:ℝ) := Nat.cast_nonneg D
    linarith
  have room : (D:ℝ) + 1/2 + 3 ≤ ((20 : ℕ) : ℝ) := by
    have real : ((D+4 : ℕ) : ℝ) ≤ ((20 : ℕ) : ℝ) := Nat.cast_le.mpr nat
    push_cast at real ⊢
    linarith
  refine ⟨(D:ℝ)+1/2, 20, deep, room, by norm_num, T.onRails, T.turned_rails, cover, T.halfPeriod repeats, rowle, ?_⟩
  have finite : T.measure (rowSet (w:ℝ) ((D:ℝ)+1/2)) ≠ ⊤ := (rowle.trans_lt (ENNReal.natCast_lt_top w)).ne
  have split : T.measure (rect ![(w:ℝ), ((20 : ℕ) : ℝ)]) ≤
      T.measure (rect ![(w:ℝ), ((20 : ℕ) : ℝ)] \ rowSet (w:ℝ) ((D:ℝ)+1/2)) + T.measure (rowSet (w:ℝ) ((D:ℝ)+1/2)) := by
    refine (measure_mono fun p mem => ?_).trans (measure_union_le _ _)
    by_cases inside : p ∈ rowSet (w:ℝ) ((D:ℝ)+1/2)
    · exact Or.inr inside
    · exact Or.inl ⟨mem, inside⟩
  have number : ((20 : ℕ) : ENNReal) = ((19 : ℕ) : ENNReal) + 1 := by norm_num
  calc
    T.measure (rect ![(w:ℝ), ((20 : ℕ) : ℝ)]) + ((19 : ℕ) : ENNReal) * T.measure (rowSet (w:ℝ) ((D:ℝ)+1/2))
        ≤ (T.measure (rect ![(w:ℝ), ((20 : ℕ) : ℝ)] \ rowSet (w:ℝ) ((D:ℝ)+1/2)) + T.measure (rowSet (w:ℝ) ((D:ℝ)+1/2))) +
          ((19 : ℕ) : ENNReal) * T.measure (rowSet (w:ℝ) ((D:ℝ)+1/2)) := add_le_add split le_rfl
    _ = T.measure (rect ![(w:ℝ), ((20 : ℕ) : ℝ)] \ rowSet (w:ℝ) ((D:ℝ)+1/2)) + ((20 : ℕ) : ENNReal) * T.measure (rowSet (w:ℝ) ((D:ℝ)+1/2)) := by
          rw [number, add_mul, one_mul, add_assoc, add_comm (T.measure (rowSet (w:ℝ) ((D:ℝ)+1/2)))]
    _ < ((w*19-7 : ℕ) : ENNReal) + ((20 : ℕ) : ENNReal) * T.measure (rowSet (w:ℝ) ((D:ℝ)+1/2)) :=
          ENNReal.add_lt_add_right (ENNReal.mul_ne_top (ENNReal.natCast_ne_top _) finite) rest

#print axioms Grid.halfPeriod
#print axioms Grid.unitRow_le
#print axioms Grid.withoutRow_le
#print axioms Grid.mid_of_cover

end SqPack.O1
