import SqPack.O1.WholeRectangle20
import SqPack.O1.GridTable

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# An integer table of height 21 as a table for the heights from 20 on

`Grid` is a table of whole numbers (`GridTable`).  Here everything that `LowTable` asks of a measure is proved for such a table, except the
cover condition:

* `Grid.turned_rails` : its horizontal lines are at tenths;
* `Grid.rest_le` : the mass of the reference without the unit row `D + 1/2 ≤ y < D + 3/2`, as a sum of the numbers;
* `Grid.low_of_cover` : a table of height 21 that is used from the height 20 on; `Grid.last_of_cover` : one that is used from 21 on.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42

/-! ### Horizontal lines -/

/-- A horizontal line off the sixtieths has no mass. -/
theorem Grid.level_null (T : Grid) {c : ℝ} (away : ∀ j : ℤ, c ≠ (j:ℝ)/60) : T.measure {p : Plane | p 1 = c} = 0 := by
  have meas : MeasurableSet {p : Plane | p 1 = c} := measurableSet_eq_fun (measurable_pi_apply 1) measurable_const
  have col (i j : ℕ) : volume (colOf {p : Plane | p 1 = c} i ∩ tenth j) = 0 := by
    have point : colOf {p : Plane | p 1 = c} i ⊆ {c} := fun y mem => mem
    exact measure_mono_null (inter_subset_left.trans point) (measure_singleton c)
  have row (i j : ℕ) : volume (rowOf {p : Plane | p 1 = c} j ∩ tenth i) = 0 := by
    have empty : rowOf {p : Plane | p 1 = c} j = ∅ := by
      refine Set.eq_empty_of_forall_notMem fun x mem => ?_
      have same : (j:ℝ)/10 = c := mem
      refine away (6*(j:ℤ)) ?_
      rw [← same]
      push_cast
      ring
    rw [empty, empty_inter, measure_empty]
  have area (i j : ℕ) : volume ({p : Plane | p 1 = c} ∩ unitCell i j) = 0 := by
    refine measure_mono_null inter_subset_left ?_
    have flat := line_null (n0 := 0) (n1 := 1) (c := c) (Or.inr one_ne_zero)
    refine measure_mono_null (fun p mem => ?_) flat
    have here : p 1 = c := mem
    show (0:ℝ) * p 0 + 1 * p 1 = c
    rw [zero_mul, zero_add, one_mul]
    exact here
  rw [T.measure_apply, T.mass_apply meas]
  have one : ∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf {p : Plane | p 1 = c} i ∩ tenth j) = 0 :=
    Finset.sum_eq_zero fun i _ => Finset.sum_eq_zero fun j _ => by rw [col, mul_zero]
  have two : ∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf {p : Plane | p 1 = c} j ∩ tenth i) = 0 :=
    Finset.sum_eq_zero fun i _ => Finset.sum_eq_zero fun j _ => by rw [row, mul_zero]
  have three : ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume ({p : Plane | p 1 = c} ∩ unitCell i j) = 0 :=
    Finset.sum_eq_zero fun i _ => Finset.sum_eq_zero fun j _ => by rw [area, mul_zero]
  rw [one, two, three, add_zero, add_zero, mul_zero]

/-- The table with its axes exchanged charges no vertical line off the sixtieths and no tilted line. -/
theorem Grid.turned_rails (T : Grid) : OnRails (turned T.measure) := by
  have m0 : Measurable fun p : Plane => p 0 := measurable_pi_apply 0
  have m1 : Measurable fun p : Plane => p 1 := measurable_pi_apply 1
  constructor
  · intro c away
    have meas : MeasurableSet {p : Plane | p 0 = c} := measurableSet_eq_fun m0 measurable_const
    rw [turned_apply T.measure meas]
    exact measure_mono_null (fun p mem => mem) (T.level_null away)
  · intro n0 n1 c h0 h1
    have meas : MeasurableSet {p : Plane | n0 * p 0 + n1 * p 1 = c} :=
      measurableSet_eq_fun ((m0.const_mul n0).add (m1.const_mul n1)) measurable_const
    rw [turned_apply T.measure meas]
    refine measure_mono_null (fun p mem => ?_) (T.onRails.tilted n1 n0 c h1 h0)
    have sum : n0 * p 1 + n1 * p 0 = c := mem
    show n1 * p 0 + n0 * p 1 = c
    linarith

/-! ### The mass without one unit row -/

/-- The pieces outside the unit row `D + 1/2 ≤ y < D + 3/2`. -/
def outBand (D j : ℕ) : ℕ := bif Nat.ble (10*D+5) j && Nat.ble (j+1) (10*D+15) then 0 else 2

/-- The cells outside it: of two rows only one half. -/
def outHalf (D j : ℕ) : ℕ := bif Nat.beq j D || Nat.beq j (D+1) then 10 else 20

theorem outBand_out {D j : ℕ} (out : ¬ (10*D+5 ≤ j ∧ j < 10*D+15)) : outBand D j = 2 := by
  unfold outBand
  cases h : (Nat.ble (10*D+5) j && Nat.ble (j+1) (10*D+15)) with
  | false => rfl
  | true =>
    obtain ⟨one, two⟩ := and_split h
    have low : 10*D+5 ≤ j := Nat.le_of_ble_eq_true one
    have high : j + 1 ≤ 10*D+15 := Nat.le_of_ble_eq_true two
    exact False.elim (out ⟨low, high⟩)

theorem outHalf_in {D j : ℕ} (mem : j = D ∨ j = D+1) : outHalf D j = 10 := by
  unfold outHalf
  rcases mem with rfl | rfl
  · rw [Nat.beq_refl]; rfl
  · rw [Nat.beq_refl, Bool.or_true]; rfl

theorem outHalf_out {D j : ℕ} (out : ¬ (j = D ∨ j = D+1)) : outHalf D j = 20 := by
  unfold outHalf
  cases h : (Nat.beq j D || Nat.beq j (D+1)) with
  | false => rfl
  | true =>
    rw [Bool.or_eq_true] at h
    rcases h with one | two
    · exact False.elim (out (Or.inl (Nat.eq_of_beq_eq_true one)))
    · exact False.elim (out (Or.inr (Nat.eq_of_beq_eq_true two)))

/-- The mass of the reference without one unit row between the ends. -/
theorem Grid.rest_le (T : Grid) (w b : ℝ) (D : ℕ) : T.measure (rect ![w, b] \ rowSet w D) * ((200000000 : ℕ) : ENNReal) ≤
    ((T.count (outBand D) (outBand D) (outHalf D) : ℕ) : ENNReal) := by
  refine T.measure_le ((rect_measurable _).diff (measurable_rowSet w D)) _ _ _ (fun i j => ?_) (fun i j => ?_) (fun i j => ?_)
  · by_cases mem : 10*D+5 ≤ j ∧ j < 10*D+15
    · have empty : colOf (rect ![w, b] \ rowSet w D) i ∩ tenth j = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun y inside => ?_
        obtain ⟨⟨within, out⟩, first, last⟩ := inside
        have bounds := rect_bounds within
        have first' : (j:ℝ)/10 ≤ y := first
        have last' : y < ((j:ℝ)+1)/10 := last
        have low : ((10*D+5 : ℕ) : ℝ) ≤ (j:ℝ) := Nat.cast_le.mpr mem.1
        have high : ((j+1 : ℕ) : ℝ) ≤ ((10*D+15 : ℕ) : ℝ) := Nat.cast_le.mpr mem.2
        push_cast at low high
        have one : (D:ℝ) + 1/2 ≤ y := by linarith
        have two : y < (D:ℝ) + 3/2 := by linarith
        exact out ⟨bounds.1, one, two⟩
      rw [empty, measure_empty, zero_mul]
      exact bot_le
    · rw [outBand_out mem]
      exact tenth_volume_le _ _
  · by_cases mem : 10*D+5 ≤ j ∧ j < 10*D+15
    · have empty : rowOf (rect ![w, b] \ rowSet w D) j ∩ tenth i = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun x inside => ?_
        obtain ⟨⟨within, out⟩, -⟩ := inside
        have bounds := rect_bounds within
        have low : ((10*D+5 : ℕ) : ℝ) ≤ (j:ℝ) := Nat.cast_le.mpr mem.1
        have high : ((j+1 : ℕ) : ℝ) ≤ ((10*D+15 : ℕ) : ℝ) := Nat.cast_le.mpr mem.2
        push_cast at low high
        have one : (D:ℝ) + 1/2 ≤ (j:ℝ)/10 := by linarith
        have two : (j:ℝ)/10 < (D:ℝ) + 3/2 := by linarith
        exact out ⟨bounds.1, one, two⟩
      rw [empty, measure_empty, zero_mul]
      exact bot_le
    · rw [outBand_out mem]
      exact tenth_volume_le _ _
  · by_cases mem : j = D ∨ j = D+1
    · have halves (c d : ℝ) (size : d - c = 1/2) (inside : ∀ p ∈ (rect ![w, b] \ rowSet w D) ∩ unitCell i j, c ≤ p 1 ∧ p 1 ≤ d) :
          (volume : Measure Plane) ((rect ![w, b] \ rowSet w D) ∩ unitCell i j) * 20 ≤ ((10 : ℕ) : ENNReal) := by
        have bound : (volume : Measure Plane) ((rect ![w, b] \ rowSet w D) ∩ unitCell i j) ≤ ENNReal.ofReal 1 * ENNReal.ofReal (1/2) := by
          refine (box_le (a := i) (b := (i:ℝ)+1) (c := c) (d := d) fun p mem => ?_).trans_eq ?_
          · exact ⟨⟨mem.2.1.1, mem.2.1.2.le⟩, inside p mem⟩
          · rw [add_sub_cancel_left, size]
        calc
          _ ≤ ENNReal.ofReal 1 * ENNReal.ofReal (1/2) * 20 := mul_le_mul_of_nonneg_right bound bot_le
          _ = ENNReal.ofReal (1/2) * 20 := by rw [ENNReal.ofReal_one, one_mul]
          _ = ((10 : ℕ) : ENNReal) := twentieths (by norm_num) (by norm_num)
      rw [outHalf_in mem]
      rcases mem with same | same
      · refine halves (D:ℝ) ((D:ℝ)+1/2) (by ring) fun p inside => ?_
        have bounds := rect_bounds inside.1.1
        have low : (j:ℝ) ≤ p 1 := inside.2.2.1
        have top : p 1 < (j:ℝ)+1 := inside.2.2.2
        rw [same] at low top
        refine ⟨low, ?_⟩
        by_contra above
        have one : (D:ℝ) + 1/2 ≤ p 1 := (not_le.mp above).le
        have two : p 1 < (D:ℝ) + 3/2 := by linarith
        exact inside.1.2 ⟨bounds.1, one, two⟩
      · refine halves ((D:ℝ)+3/2) ((D:ℝ)+2) (by ring) fun p inside => ?_
        have bounds := rect_bounds inside.1.1
        have low : (j:ℝ) ≤ p 1 := inside.2.2.1
        have top : p 1 < (j:ℝ)+1 := inside.2.2.2
        rw [same] at low top
        push_cast at low top
        refine ⟨?_, by linarith⟩
        by_contra under
        have two : p 1 < (D:ℝ) + 3/2 := not_le.mp under
        have one : (D:ℝ) + 1/2 ≤ p 1 := by linarith
        exact inside.1.2 ⟨bounds.1, one, two⟩
    · rw [outHalf_out mem]
      exact cell_volume_le _ _ _

/-! ### From the numbers to `LowTable` -/

theorem below_of_count {x : ENNReal} {n m : ℕ} (bound : x * ((200000000 : ℕ) : ENNReal) ≤ ((n : ℕ) : ENNReal))
    (small : n + 1 ≤ m * 200000000) : x < ((m : ℕ) : ENNReal) := by
  by_contra heavy
  have scaled := mul_le_mul_of_nonneg_right (not_lt.mp heavy) (bot_le : (0 : ENNReal) ≤ ((200000000 : ℕ) : ENNReal))
  have both := scaled.trans bound
  rw [← Nat.cast_mul] at both
  have count : m * 200000000 ≤ n := Nat.cast_le.mp both
  omega

theorem atmost_of_count {x : ENNReal} {n m : ℕ} (bound : x * ((200000000 : ℕ) : ENNReal) ≤ ((n : ℕ) : ENNReal))
    (small : n ≤ m * 200000000) : x ≤ ((m : ℕ) : ENNReal) := by
  have pos : ((200000000 : ℕ) : ENNReal) ≠ 0 := by norm_num
  have fin : ((200000000 : ℕ) : ENNReal) ≠ ⊤ := ENNReal.natCast_ne_top _
  have scaled : x * ((200000000 : ℕ) : ENNReal) ≤ ((m : ℕ) : ENNReal) * ((200000000 : ℕ) : ENNReal) := by
    refine bound.trans ?_
    rw [← Nat.cast_mul]
    exact Nat.cast_le.mpr small
  have back := mul_le_mul_of_nonneg_right scaled (bot_le : (0 : ENNReal) ≤ ((200000000 : ℕ) : ENNReal)⁻¹)
  rwa [ENNReal.mul_inv_cancel_right pos fin, ENNReal.mul_inv_cancel_right pos fin] at back

/-- The comparisons for a table of height 21 used from the height 20 on: `P` is the mass without one unit row and `R` that of the row, in units of
`1/(2 10^8)`. -/
def low20 (w P R : ℕ) : Bool := Nat.ble R (w*200000000) && Nat.ble (P + 1) ((w*20-7)*200000000)

/-- The comparisons for a table of height 21 used from the height 21 on: `N` is its mass. -/
def low21 (w N R : ℕ) : Bool := Nat.ble R (w*200000000) && Nat.ble (N + 1) ((w*21-7)*200000000)

/-- **A table of height 21 used from the height 20 on**: all that is left is the cover condition. -/
theorem Grid.low_of_cover (T : Grid) {w D P R : ℕ} (tall : T.B = 21) (rep : T.repeats D = true)
    (whole : Nat.beq (T.total (outBand D) (outBand D) (outHalf D)) P = true)
    (row : Nat.beq (T.total (band D) (band D) (half D)) R = true) (less : low20 w P R = true)
    (cover : IsRectCover ![(w:ℝ), ((21 : ℕ) : ℝ)] T.measure) : LowTable w 20 T.measure := by
  have repeats := T.repeats_sound rep
  have countP : T.count (outBand D) (outBand D) (outHalf D) = P := by rw [← T.total_eq]; exact Nat.eq_of_beq_eq_true whole
  have countR : T.count (band D) (band D) (half D) = R := by rw [← T.total_eq]; exact Nat.eq_of_beq_eq_true row
  unfold low20 at less
  obtain ⟨flat, small⟩ := and_split less
  have flat := Nat.le_of_ble_eq_true flat
  have small := Nat.le_of_ble_eq_true small
  have m0 := T.rest_le (w:ℝ) ((21 : ℕ) : ℝ) D
  have m1 := T.row_le (w:ℝ) D
  rw [countP] at m0
  rw [countR] at m1
  have rowle : T.measure (rowSet (w:ℝ) (D:ℝ)) ≤ ((w : ℕ) : ENNReal) := atmost_of_count m1 flat
  have rest : T.measure (rect ![(w:ℝ), ((21 : ℕ) : ℝ)] \ rowSet (w:ℝ) (D:ℝ)) < ((w*20-7 : ℕ) : ENNReal) := below_of_count m0 small
  have nat := repeats.room
  rw [tall] at nat
  have room : (D:ℝ) + 3 ≤ ((21 : ℕ) : ℝ) := by exact_mod_cast nat
  refine ⟨(D:ℝ), 21, Nat.cast_nonneg D, room, by norm_num, T.onRails, T.turned_rails, cover, T.period repeats, rowle, ?_⟩
  have finite : T.measure (rowSet (w:ℝ) (D:ℝ)) ≠ ⊤ := (rowle.trans_lt (ENNReal.natCast_lt_top w)).ne
  have split : T.measure (rect ![(w:ℝ), ((21 : ℕ) : ℝ)]) ≤
      T.measure (rect ![(w:ℝ), ((21 : ℕ) : ℝ)] \ rowSet (w:ℝ) (D:ℝ)) + T.measure (rowSet (w:ℝ) (D:ℝ)) := by
    refine (measure_mono fun p mem => ?_).trans (measure_union_le _ _)
    by_cases inside : p ∈ rowSet (w:ℝ) (D:ℝ)
    · exact Or.inr inside
    · exact Or.inl ⟨mem, inside⟩
  have number : ((21 : ℕ) : ENNReal) = ((20 : ℕ) : ENNReal) + 1 := by norm_num
  calc
    T.measure (rect ![(w:ℝ), ((21 : ℕ) : ℝ)]) + ((20 : ℕ) : ENNReal) * T.measure (rowSet (w:ℝ) (D:ℝ))
        ≤ (T.measure (rect ![(w:ℝ), ((21 : ℕ) : ℝ)] \ rowSet (w:ℝ) (D:ℝ)) + T.measure (rowSet (w:ℝ) (D:ℝ))) +
          ((20 : ℕ) : ENNReal) * T.measure (rowSet (w:ℝ) (D:ℝ)) := add_le_add split le_rfl
    _ = T.measure (rect ![(w:ℝ), ((21 : ℕ) : ℝ)] \ rowSet (w:ℝ) (D:ℝ)) + ((21 : ℕ) : ENNReal) * T.measure (rowSet (w:ℝ) (D:ℝ)) := by
          rw [number, add_mul, one_mul, add_assoc, add_comm (T.measure (rowSet (w:ℝ) (D:ℝ)))]
    _ < ((w*20-7 : ℕ) : ENNReal) + ((21 : ℕ) : ENNReal) * T.measure (rowSet (w:ℝ) (D:ℝ)) :=
          ENNReal.add_lt_add_right (ENNReal.mul_ne_top (ENNReal.natCast_ne_top _) finite) rest

/-- **A table of height 21 used from the height 21 on**: all that is left is the cover condition. -/
theorem Grid.last_of_cover (T : Grid) {w D N R : ℕ} (tall : T.B = 21) (rep : T.repeats D = true)
    (whole : Nat.beq (T.total (fun _ => 2) (fun _ => 2) (fun _ => 20)) N = true)
    (row : Nat.beq (T.total (band D) (band D) (half D)) R = true) (less : low21 w N R = true)
    (cover : IsRectCover ![(w:ℝ), ((21 : ℕ) : ℝ)] T.measure) : LowTable w 21 T.measure := by
  have repeats := T.repeats_sound rep
  have countN : T.count (fun _ => 2) (fun _ => 2) (fun _ => 20) = N := by rw [← T.total_eq]; exact Nat.eq_of_beq_eq_true whole
  have countR : T.count (band D) (band D) (half D) = R := by rw [← T.total_eq]; exact Nat.eq_of_beq_eq_true row
  unfold low21 at less
  obtain ⟨flat, small⟩ := and_split less
  have flat := Nat.le_of_ble_eq_true flat
  have small := Nat.le_of_ble_eq_true small
  have m0 := T.whole_le ![(w:ℝ), ((21 : ℕ) : ℝ)]
  have m1 := T.row_le (w:ℝ) D
  rw [countN] at m0
  rw [countR] at m1
  have rowle : T.measure (rowSet (w:ℝ) (D:ℝ)) ≤ ((w : ℕ) : ENNReal) := atmost_of_count m1 flat
  have all : T.measure (rect ![(w:ℝ), ((21 : ℕ) : ℝ)]) < ((w*21-7 : ℕ) : ENNReal) := below_of_count m0 small
  have nat := repeats.room
  rw [tall] at nat
  have room : (D:ℝ) + 3 ≤ ((21 : ℕ) : ℝ) := by exact_mod_cast nat
  have finite : T.measure (rowSet (w:ℝ) (D:ℝ)) ≠ ⊤ := (rowle.trans_lt (ENNReal.natCast_lt_top w)).ne
  exact ⟨(D:ℝ), 21, Nat.cast_nonneg D, room, by norm_num, T.onRails, T.turned_rails, cover, T.period repeats, rowle,
    ENNReal.add_lt_add_right (ENNReal.mul_ne_top (ENNReal.natCast_ne_top _) finite) all⟩

#print axioms Grid.turned_rails
#print axioms Grid.rest_le
#print axioms Grid.low_of_cover
#print axioms Grid.last_of_cover

end SqPack.O1
