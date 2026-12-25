import SqPack.O1.WholeRectangleStrips

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# The whole rectangle below the height 22: all `a, b ≥ 20`, from sixteen tables

Below the height 22 the family's cover of side 23 gives nothing.  A rectangle that is wider than it is high is then paid by the table of
its height with the axes exchanged.

* `turned μ` : the measure with the two axes exchanged; `turned_cover`, `turned_total` : it covers the exchanged rectangle, with the same mass;
* `removeRow D μ` : the table without one unit row; `removeRow_cover`, `removeRow_total` : a table of height 21 with a middle of period one also covers
  the height 20, and its mass falls by the mass of one row;
* `LowTable w height μ` : what is checked of one table; its reference is at most one unit higher than `height`;
* `LowTable.boards` : one table gives light covers of `[0, w] × [0, b]` and of `[0, b] × [0, w]` for every `b ≥ height`;
* `one_side_full_low`, `whole_rectangle_low` : from tables for the widths 6 to 20 at the height `h`, `h = 20` or `h = 21`, and one of width 21 at the
  height 21: for `b ≥ h` and `a ≥ 1`, `a b - 7` unit squares in `[0, A] × [0, b]` force `a ≤ A`; for `a, b ≥ h` they need the whole rectangle;
* `least_width_low`, `count_low` : the same as a least width and as a count.

The hypotheses are the cover of side 23 (used from 22 on only) and the tables; they are checked outside Lean.  The widths 2 to 5 are
paid by the vertical lines that the kernel has checked.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42

/-! ### The two axes exchanged -/

theorem measurable_exchange : Measurable exchange := by
  have first : Measurable fun p : Plane => exchange p 0 := by
    show Measurable fun p : Plane => p 1
    exact measurable_pi_apply 1
  have second : Measurable fun p : Plane => exchange p 1 := by
    show Measurable fun p : Plane => p 0
    exact measurable_pi_apply 0
  exact measurable_pi_iff.mpr (Fin.forall_fin_two.mpr ⟨first, second⟩)

/-- The measure with the two axes exchanged. -/
def turned (μ : Measure Plane) : Measure Plane := μ.map exchange

theorem turned_apply (μ : Measure Plane) {S : Set Plane} (meas : MeasurableSet S) : turned μ S = μ (exchange ⁻¹' S) :=
  Measure.map_apply measurable_exchange meas

theorem exchange_tile (tile : USq) : exchange ⁻¹' tile.closedSet = (mirror tile).closedSet := by
  ext point
  show exchange point ∈ tile.closedSet ↔ point ∈ (mirror tile).closedSet
  rw [USq.mem_closedSet, USq.mem_closedSet, mirror_u, mirror_v]
  exact and_comm

/-- A cover of `[0, A] × [0, B]` turns into a cover of `[0, B] × [0, A]`. -/
theorem turned_cover {A B : ℝ} {μ : Measure Plane} (cover : IsRectCover ![A, B] μ) : IsRectCover ![B, A] (turned μ) := by
  intro tile inside
  rw [turned_apply μ (measurable_tile tile), exchange_tile]
  refine cover (mirror tile) fun point mem => ?_
  have source : exchange point ∈ tile.closedSet := by
    rw [← exchange_tile] at mem
    exact mem
  have first : 0 ≤ point 1 ∧ point 1 ≤ B := inside source 0
  have second : 0 ≤ point 0 ∧ point 0 ≤ A := inside source 1
  show ∀ axis : Fin 2, 0 ≤ point axis ∧ point axis ≤ (![A, B] : Fin 2 → ℝ) axis
  exact Fin.forall_fin_two.mpr ⟨second, first⟩

theorem turned_total (A B : ℝ) (μ : Measure Plane) : turned μ (rect ![B, A]) = μ (rect ![A, B]) := by
  rw [turned_apply μ (rect_measurable _)]
  congr 1
  ext point
  show (∀ axis : Fin 2, 0 ≤ exchange point axis ∧ exchange point axis ≤ (![B, A] : Fin 2 → ℝ) axis) ↔
    ∀ axis : Fin 2, 0 ≤ point axis ∧ point axis ≤ (![A, B] : Fin 2 → ℝ) axis
  rw [Fin.forall_fin_two, Fin.forall_fin_two]
  exact and_comm

/-- One more unit row keeps the horizontal lines at the sixtieths. -/
theorem insertRow_turned {c : ℝ} {μ : Measure Plane} (rails : OnRails (turned μ)) : OnRails (turned (insertRow c μ)) := by
  have m0 : Measurable fun p : Plane => p 0 := measurable_pi_apply 0
  have m1 : Measurable fun p : Plane => p 1 := measurable_pi_apply 1
  constructor
  · intro x off
    have meas : ∀ z : ℝ, MeasurableSet {p : Plane | p 0 = z} := fun z => measurableSet_eq_fun m0 measurable_const
    have off' : ∀ j : ℤ, x - 1 ≠ (j:ℝ)/60 := by
      intro j eq
      refine off (j+60) ?_
      push_cast
      linarith
    have here := rails.vertical x off
    have lower := rails.vertical (x-1) off'
    rw [turned_apply μ (meas x)] at here
    rw [turned_apply μ (meas (x-1))] at lower
    rw [turned_apply _ (meas x), insertRow_apply _ _ (measurable_exchange (meas x)), measure_mono_null inter_subset_left here, zero_add]
    refine measure_mono_null (fun p mem => ?_) lower
    have line : p 1 + 1 = x := mem.1
    show p 1 = x - 1
    linarith
  · intro n0 n1 x h0 h1
    have meas : ∀ z : ℝ, MeasurableSet {p : Plane | n0 * p 0 + n1 * p 1 = z} := fun z =>
      measurableSet_eq_fun ((m0.const_mul n0).add (m1.const_mul n1)) measurable_const
    have here := rails.tilted n0 n1 x h0 h1
    have lower := rails.tilted n0 n1 (x - n0) h0 h1
    rw [turned_apply μ (meas x)] at here
    rw [turned_apply μ (meas (x - n0))] at lower
    rw [turned_apply _ (meas x), insertRow_apply _ _ (measurable_exchange (meas x)), measure_mono_null inter_subset_left here, zero_add]
    refine measure_mono_null (fun p mem => ?_) lower
    have line : n0 * (p 1 + 1) + n1 * p 0 = x := mem.1
    show n0 * p 1 + n1 * p 0 = x - n0
    linarith

/-- `stretch`, with the lines of both directions at the sixtieths. -/
theorem stretch_both {w D b : ℝ} {μ : Measure Plane} (deep : 0 ≤ D) (tall : D + 3 ≤ b) (rails : OnRails μ)
    (across : OnRails (turned μ)) (cover : IsRectCover ![w, b] μ) (period : UnitPeriod D μ) (n : ℕ) :
    ∃ ν : Measure Plane, OnRails ν ∧ OnRails (turned ν) ∧ IsRectCover ![w, b + n] ν ∧ UnitPeriod D ν ∧
      ν (rowSet w D) = μ (rowSet w D) ∧ ν (rect ![w, b + n]) = μ (rect ![w, b]) + n * μ (rowSet w D) := by
  induction n with
  | zero =>
    refine ⟨μ, rails, across, ?_, period, rfl, ?_⟩
    · rw [Nat.cast_zero, add_zero]; exact cover
    · rw [Nat.cast_zero, Nat.cast_zero, add_zero, zero_mul, add_zero]
  | succ n ih =>
    obtain ⟨ν, onν, acrossν, coverν, periodν, rowν, totalν⟩ := ih
    have shape : b + ((n+1 : ℕ) : ℝ) = b + n + 1 := by push_cast; ring
    have room : D + 3 ≤ b + n := by
      have nonneg : (0:ℝ) ≤ n := Nat.cast_nonneg n
      linarith
    refine ⟨insertRow (D + 3/2) ν, insertRow_rails onν, insertRow_turned acrossν, ?_, insertRow_period periodν, ?_, ?_⟩
    · rw [shape]; exact insertRow_cover deep room periodν coverν
    · rw [insertRow_row periodν, rowν]
    · rw [shape, insertRow_total ν deep room, rowν, totalν, Nat.cast_succ, add_mul, one_mul, add_assoc]

/-! ### One unit row less

A table of height 21 whose middle has period one also pays the height 20: the unit row `D + 1/2 ≤ y < D + 3/2` is taken out and the upper part comes
down by one.  Below `D + 2` the new table is the old one, above `D` it is the old one moved down, and a unit square is less than `3/2` high. -/

/-- One unit down. -/
def down (p : Plane) : Plane := ![p 0, p 1 - 1]

theorem down_zero (p : Plane) : down p 0 = p 0 := rfl
theorem down_one (p : Plane) : down p 1 = p 1 - 1 := rfl

theorem down_up (p : Plane) : down (up p) = p := by
  have first : down (up p) 0 = p 0 := rfl
  have second : down (up p) 1 = p 1 := by
    show p 1 + 1 - 1 = p 1
    ring
  exact funext (Fin.forall_fin_two.mpr ⟨first, second⟩)

theorem measurable_down : Measurable down := by
  have first : Measurable fun p : Plane => down p 0 := by
    simp only [down_zero]
    exact measurable_pi_apply 0
  have second : Measurable fun p : Plane => down p 1 := by
    simp only [down_one]
    exact (measurable_pi_apply 1).sub_const 1
  exact measurable_pi_iff.mpr (Fin.forall_fin_two.mpr ⟨first, second⟩)

/-- The table without the unit row `D + 1/2 ≤ y < D + 3/2`: below it the old table, from it on the old table moved down. -/
def removeRow (D : ℝ) (μ : Measure Plane) : Measure Plane :=
  μ.restrict {p | p 1 < D + 1/2} + (μ.restrict {p | D + 3/2 ≤ p 1}).map down

theorem removeRow_apply (D : ℝ) (μ : Measure Plane) {S : Set Plane} (meas : MeasurableSet S) :
    removeRow D μ S = μ (S ∩ {p | p 1 < D + 1/2}) + μ (down ⁻¹' S ∩ {p | D + 3/2 ≤ p 1}) := by
  unfold removeRow
  rw [Measure.add_apply, Measure.restrict_apply meas, Measure.map_apply measurable_down meas,
    Measure.restrict_apply (measurable_down meas)]

/-- Below `D + 2` nothing changes. -/
theorem removeRow_low {D : ℝ} {μ : Measure Plane} (period : UnitPeriod D μ) {S : Set Plane} (meas : MeasurableSet S)
    (low : ∀ p ∈ S, p 1 < D + 2) : removeRow D μ S = μ S := by
  rw [removeRow_apply _ _ meas]
  have upper : down ⁻¹' S ∩ {p : Plane | D + 3/2 ≤ p 1} = down ⁻¹' (S \ {p : Plane | p 1 < D + 1/2}) := by
    ext p
    constructor
    · rintro ⟨mem, high⟩
      have bound : D + 3/2 ≤ p 1 := high
      refine ⟨mem, fun less => ?_⟩
      have less' : p 1 - 1 < D + 1/2 := less
      linarith
    · rintro ⟨mem, high⟩
      refine ⟨mem, ?_⟩
      have bound : ¬ (p 1 - 1 < D + 1/2) := high
      show D + 3/2 ≤ p 1
      linarith [not_lt.mp bound]
  have back : up ⁻¹' (down ⁻¹' (S \ {p : Plane | p 1 < D + 1/2})) = S \ {p : Plane | p 1 < D + 1/2} := by
    ext p
    show down (up p) ∈ S \ {p : Plane | p 1 < D + 1/2} ↔ p ∈ S \ {p : Plane | p 1 < D + 1/2}
    rw [down_up]
  have range : ∀ p ∈ down ⁻¹' (S \ {p : Plane | p 1 < D + 1/2}), D + 1 < p 1 ∧ p 1 < D + 3 := by
    rintro p ⟨mem, high⟩
    have bound : ¬ (p 1 - 1 < D + 1/2) := high
    have top : p 1 - 1 < D + 2 := low _ mem
    exact ⟨by linarith [not_lt.mp bound], by linarith⟩
  have same := period (down ⁻¹' (S \ {p : Plane | p 1 < D + 1/2})) (measurable_down (meas.diff (measurable_below _))) range
  rw [back] at same
  rw [upper, ← same]
  exact measure_inter_add_sdiff S (measurable_below _)

/-- Above `D` it is the old table one unit higher. -/
theorem removeRow_high {D : ℝ} {μ : Measure Plane} (period : UnitPeriod D μ) {S : Set Plane} (meas : MeasurableSet S)
    (high : ∀ p ∈ S, D < p 1) : removeRow D μ S = μ (down ⁻¹' S) := by
  rw [removeRow_apply _ _ meas]
  have lower : down ⁻¹' (S ∩ {p : Plane | p 1 < D + 1/2}) = down ⁻¹' S \ {p : Plane | D + 3/2 ≤ p 1} := by
    ext p
    constructor
    · rintro ⟨mem, less⟩
      have less' : p 1 - 1 < D + 1/2 := less
      refine ⟨mem, fun more => ?_⟩
      have more' : D + 3/2 ≤ p 1 := more
      linarith
    · rintro ⟨mem, out⟩
      have out' : ¬ (D + 3/2 ≤ p 1) := out
      refine ⟨mem, ?_⟩
      show p 1 - 1 < D + 1/2
      linarith [not_le.mp out']
  have back : up ⁻¹' (down ⁻¹' (S ∩ {p : Plane | p 1 < D + 1/2})) = S ∩ {p : Plane | p 1 < D + 1/2} := by
    ext p
    show down (up p) ∈ S ∩ {p : Plane | p 1 < D + 1/2} ↔ p ∈ S ∩ {p : Plane | p 1 < D + 1/2}
    rw [down_up]
  have range : ∀ p ∈ down ⁻¹' (S ∩ {p : Plane | p 1 < D + 1/2}), D + 1 < p 1 ∧ p 1 < D + 3 := by
    rintro p ⟨mem, less⟩
    have less' : p 1 - 1 < D + 1/2 := less
    have more : D < p 1 - 1 := high _ mem
    exact ⟨by linarith, by linarith⟩
  have same := period (down ⁻¹' (S ∩ {p : Plane | p 1 < D + 1/2})) (measurable_down (meas.inter (measurable_below _))) range
  rw [back, lower] at same
  rw [same, add_comm]
  exact measure_inter_add_sdiff _ (measurable_above _)

/-- The shortened table covers one unit less. -/
theorem removeRow_cover {w D b : ℝ} {μ : Measure Plane} (period : UnitPeriod D μ)
    (cover : IsRectCover ![w, b + 1] μ) : IsRectCover ![w, b] (removeRow D μ) := by
  intro tile fits
  by_cases low : ∀ p ∈ tile.closedSet, p 1 < D + 2
  · rw [removeRow_low period (measurable_tile tile) low]
    refine cover _ fun p mem => ?_
    have bounds := rect_bounds (fits mem)
    exact mem_rect_pair bounds.1.1 bounds.1.2 bounds.2.1 (by linarith [bounds.2.2])
  · push Not at low
    obtain ⟨q, memq, more⟩ := low
    have high : ∀ p ∈ tile.closedSet, D < p 1 := fun p mem => by linarith [tile_height memq mem]
    rw [removeRow_high period (measurable_tile tile) high]
    have moved : down ⁻¹' tile.closedSet = (slide tile 0 1).closedSet := by
      ext p
      rw [slide_closed]
      have same : (![p 0 - 0, p 1 - 1] : Plane) = down p := by
        unfold down
        rw [sub_zero]
      rw [same]
      rfl
    rw [moved]
    refine cover _ fun p mem => ?_
    rw [← moved] at mem
    have inside : down p ∈ tile.closedSet := mem
    have bounds : (0 ≤ p 0 ∧ p 0 ≤ w) ∧ (0 ≤ p 1 - 1 ∧ p 1 - 1 ≤ b) := rect_bounds (fits inside)
    exact mem_rect_pair bounds.1.1 bounds.1.2 (by linarith [bounds.2.1]) (by linarith [bounds.2.2])

/-- The mass falls by one row. -/
theorem removeRow_total {w D b : ℝ} (μ : Measure Plane) (deep : 0 ≤ D) (tall : D + 2 ≤ b) :
    removeRow D μ (rect ![w, b]) + μ (rowSet w D) = μ (rect ![w, b + 1]) := by
  rw [removeRow_apply _ _ (rect_measurable _)]
  have lower : rect ![w, b] ∩ {p : Plane | p 1 < D + 1/2} = rect ![w, b + 1] ∩ {p : Plane | p 1 < D + 1/2} := by
    ext p
    constructor
    · rintro ⟨mem, less⟩
      have bounds := rect_bounds mem
      exact ⟨mem_rect_pair bounds.1.1 bounds.1.2 bounds.2.1 (by linarith [bounds.2.2]), less⟩
    · rintro ⟨mem, less⟩
      have bounds := rect_bounds mem
      have less' : p 1 < D + 1/2 := less
      exact ⟨mem_rect_pair bounds.1.1 bounds.1.2 bounds.2.1 (by linarith), less⟩
  have upper : (down ⁻¹' rect ![w, b] ∩ {p : Plane | D + 3/2 ≤ p 1}) ∪ rowSet w D =
      rect ![w, b + 1] \ {p : Plane | p 1 < D + 1/2} := by
    ext p
    constructor
    · rintro (⟨mem, high⟩ | ⟨flat, low, less⟩)
      · have bounds : (0 ≤ p 0 ∧ p 0 ≤ w) ∧ (0 ≤ p 1 - 1 ∧ p 1 - 1 ≤ b) := rect_bounds (show down p ∈ rect ![w, b] from mem)
        have high' : D + 3/2 ≤ p 1 := high
        refine ⟨mem_rect_pair bounds.1.1 bounds.1.2 (by linarith [bounds.2.1]) (by linarith [bounds.2.2]), fun less => ?_⟩
        have less' : p 1 < D + 1/2 := less
        linarith
      · refine ⟨mem_rect_pair flat.1 flat.2 (by linarith) (by linarith), fun under => ?_⟩
        have under' : p 1 < D + 1/2 := under
        linarith
    · rintro ⟨mem, out⟩
      have bounds := rect_bounds mem
      have out' : ¬ (p 1 < D + 1/2) := out
      by_cases less : p 1 < D + 3/2
      · exact Or.inr ⟨bounds.1, not_lt.mp out', less⟩
      · have more : D + 3/2 ≤ p 1 := not_lt.mp less
        refine Or.inl ⟨?_, more⟩
        show down p ∈ rect ![w, b]
        exact mem_rect_pair (p := down p) bounds.1.1 bounds.1.2 (by rw [down_one]; linarith) (by rw [down_one]; linarith [bounds.2.2])
  have apart : Disjoint (down ⁻¹' rect ![w, b] ∩ {p : Plane | D + 3/2 ≤ p 1}) (rowSet w D) := by
    refine Set.disjoint_left.mpr fun p high row => ?_
    have more : D + 3/2 ≤ p 1 := high.2
    have less : p 1 < D + 3/2 := row.2.2
    linarith
  rw [lower, add_assoc, ← measure_union apart (measurable_rowSet w D), upper]
  exact measure_inter_add_sdiff _ (measurable_below _)

theorem removeRow_rails {D : ℝ} {μ : Measure Plane} (rails : OnRails μ) : OnRails (removeRow D μ) := by
  have m0 : Measurable fun p : Plane => p 0 := measurable_pi_apply 0
  have m1 : Measurable fun p : Plane => p 1 := measurable_pi_apply 1
  constructor
  · intro x off
    have meas : MeasurableSet {p : Plane | p 0 = x} := measurableSet_eq_fun m0 measurable_const
    rw [removeRow_apply _ _ meas, measure_mono_null inter_subset_left (rails.vertical x off), zero_add]
    exact measure_mono_null (fun p mem => mem.1) (rails.vertical x off)
  · intro n0 n1 x h0 h1
    have meas : MeasurableSet {p : Plane | n0 * p 0 + n1 * p 1 = x} :=
      measurableSet_eq_fun ((m0.const_mul n0).add (m1.const_mul n1)) measurable_const
    rw [removeRow_apply _ _ meas, measure_mono_null inter_subset_left (rails.tilted n0 n1 x h0 h1), zero_add]
    refine measure_mono_null (fun p mem => ?_) (rails.tilted n0 n1 (x + n1) h0 h1)
    have line : n0 * p 0 + n1 * (p 1 - 1) = x := mem.1
    show n0 * p 0 + n1 * p 1 = x + n1
    linarith

/-- One unit row less keeps the horizontal lines at the sixtieths. -/
theorem removeRow_turned {D : ℝ} {μ : Measure Plane} (rails : OnRails (turned μ)) : OnRails (turned (removeRow D μ)) := by
  have m0 : Measurable fun p : Plane => p 0 := measurable_pi_apply 0
  have m1 : Measurable fun p : Plane => p 1 := measurable_pi_apply 1
  constructor
  · intro x off
    have meas : ∀ z : ℝ, MeasurableSet {p : Plane | p 0 = z} := fun z => measurableSet_eq_fun m0 measurable_const
    have off' : ∀ j : ℤ, x + 1 ≠ (j:ℝ)/60 := by
      intro j eq
      refine off (j-60) ?_
      push_cast
      linarith
    have here := rails.vertical x off
    have upper := rails.vertical (x+1) off'
    rw [turned_apply μ (meas x)] at here
    rw [turned_apply μ (meas (x+1))] at upper
    rw [turned_apply _ (meas x), removeRow_apply _ _ (measurable_exchange (meas x)), measure_mono_null inter_subset_left here, zero_add]
    refine measure_mono_null (fun p mem => ?_) upper
    have line : p 1 - 1 = x := mem.1
    show p 1 = x + 1
    linarith
  · intro n0 n1 x h0 h1
    have meas : ∀ z : ℝ, MeasurableSet {p : Plane | n0 * p 0 + n1 * p 1 = z} := fun z =>
      measurableSet_eq_fun ((m0.const_mul n0).add (m1.const_mul n1)) measurable_const
    have here := rails.tilted n0 n1 x h0 h1
    have upper := rails.tilted n0 n1 (x + n0) h0 h1
    rw [turned_apply μ (meas x)] at here
    rw [turned_apply μ (meas (x + n0))] at upper
    rw [turned_apply _ (meas x), removeRow_apply _ _ (measurable_exchange (meas x)), measure_mono_null inter_subset_left here, zero_add]
    refine measure_mono_null (fun p mem => ?_) upper
    have line : n0 * (p 1 - 1) + n1 * p 0 = x := mem.1
    show n0 * p 1 + n1 * p 0 = x + n0
    linarith

/-! ### What is checked of a table, and what it gives -/

/-- A cover of `[0, w] × [0, b]` with a mass below `w b - 7` that charges no vertical line off the sixtieths and no tilted line. -/
def HasLightCover (w b : ℕ) : Prop := ∃ μ : Measure Plane, OnRails μ ∧ IsRectCover ![(w:ℝ), (b:ℝ)] μ ∧
  μ (rect ![(w:ℝ), (b:ℝ)]) < ((w*b-7 : ℕ) : ENNReal)

/-- `μ` is a table for the strip of width `w` that is light from the height `height` on: it charges only area and horizontal and vertical lines at
sixtieths; every closed unit square of the reference `[0, w] × [0, B]` has mass at least 1; it has period one on `D < y < D + 3`, `D + 3 ≤ B`; one row
has mass `R` at most `w`; and with the mass `N` of the reference, `N + (height - B) R` is below `w height - 7`.  The reference may be ONE unit higher
than `height`; so the last condition is written with `B R` on the right. -/
def LowTable (w height : ℕ) (μ : Measure Plane) : Prop :=
  ∃ (D : ℝ) (B : ℕ), 0 ≤ D ∧ D + 3 ≤ B ∧ B ≤ height + 1 ∧ OnRails μ ∧ OnRails (turned μ) ∧ IsRectCover ![(w:ℝ), (B:ℝ)] μ ∧ UnitPeriod D μ ∧
    μ (rowSet w D) ≤ (w:ENNReal) ∧
    μ (rect ![(w:ℝ), (B:ℝ)]) + (height:ENNReal) * μ (rowSet w D) < ((w*height-7 : ℕ) : ENNReal) + (B:ENNReal) * μ (rowSet w D)

/-- A table on the reference `[0, w] × [0, B]` gives a cover of `[0, w] × [0, b]` for every `b ≥ B - 1`: its mass is the mass of the reference and
`b - B` rows. -/
theorem board_of_table {w B b : ℕ} {D : ℝ} {μ : Measure Plane} (deep : 0 ≤ D) (room : D + 3 ≤ B) (near : B ≤ b + 1) (rails : OnRails μ)
    (across : OnRails (turned μ)) (cover : IsRectCover ![(w:ℝ), (B:ℝ)] μ) (period : UnitPeriod D μ) :
    ∃ ν : Measure Plane, OnRails ν ∧ OnRails (turned ν) ∧ IsRectCover ![(w:ℝ), (b:ℝ)] ν ∧
      ν (rect ![(w:ℝ), (b:ℝ)]) + (B:ENNReal) * μ (rowSet w D) = μ (rect ![(w:ℝ), (B:ℝ)]) + (b:ENNReal) * μ (rowSet w D) := by
  rcases Nat.lt_or_ge b B with short | long
  · have eq : B = b + 1 := by omega
    subst eq
    have shape : ((b + 1 : ℕ) : ℝ) = (b:ℝ) + 1 := Nat.cast_succ b
    rw [shape] at cover room
    have total := removeRow_total (w := (w:ℝ)) (D := D) (b := (b:ℝ)) μ deep (by linarith)
    refine ⟨removeRow D μ, removeRow_rails rails, removeRow_turned across, removeRow_cover period cover, ?_⟩
    rw [shape, ← total, Nat.cast_succ, add_mul, one_mul, add_assoc, add_comm (μ (rowSet w D))]
  · obtain ⟨ν, onν, acrossν, coverν, -, -, totalν⟩ := stretch_both deep room rails across cover period (b - B)
    have shape : (B:ℝ) + ((b - B : ℕ) : ℝ) = (b:ℝ) := by
      rw [Nat.cast_sub long]; ring
    rw [shape] at coverν totalν
    refine ⟨ν, onν, acrossν, coverν, ?_⟩
    rw [totalν, add_assoc, ← add_mul, ← Nat.cast_add, Nat.sub_add_cancel long]

/-- One such table gives light covers of `[0, w] × [0, b]` and of `[0, b] × [0, w]` for every `b ≥ height`. -/
theorem LowTable.boards {w height : ℕ} {μ : Measure Plane} (table : LowTable w height μ) (big : 7 ≤ w * height) {b : ℕ}
    (tall : height ≤ b) : HasLightCover w b ∧ HasLightCover b w := by
  obtain ⟨D, B, deep, room, below, rails, across, cover, period, row, light⟩ := table
  obtain ⟨ν, onν, acrossν, coverν, totalν⟩ := board_of_table (b := b) deep room (by omega) rails across cover period
  have finish : (w*height-7) + (b - height) * w = w*b-7 := by
    obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le tall
    rw [Nat.add_sub_cancel_left, Nat.mul_add, Nat.mul_comm k w]
    omega
  have split : (b:ENNReal) = (height:ENNReal) + ((b - height : ℕ) : ENNReal) := by
    rw [← Nat.cast_add, Nat.add_sub_cancel' tall]
  have finite : ((b - height : ℕ) : ENNReal) * (w:ENNReal) ≠ ⊤ := ENNReal.mul_ne_top (ENNReal.natCast_ne_top _) (ENNReal.natCast_ne_top _)
  have bounded : ν (rect ![(w:ℝ), (b:ℝ)]) + (B:ENNReal) * μ (rowSet w D) < ((w*b-7 : ℕ) : ENNReal) + (B:ENNReal) * μ (rowSet w D) := by
    rw [totalν]
    calc
      μ (rect ![(w:ℝ), (B:ℝ)]) + (b:ENNReal) * μ (rowSet w D)
          = (μ (rect ![(w:ℝ), (B:ℝ)]) + (height:ENNReal) * μ (rowSet w D)) + ((b - height : ℕ) : ENNReal) * μ (rowSet w D) := by
            rw [split, add_mul, ← add_assoc]
      _ ≤ (μ (rect ![(w:ℝ), (B:ℝ)]) + (height:ENNReal) * μ (rowSet w D)) + ((b - height : ℕ) : ENNReal) * (w:ENNReal) := by gcongr
      _ < (((w*height-7 : ℕ) : ENNReal) + (B:ENNReal) * μ (rowSet w D)) + ((b - height : ℕ) : ENNReal) * (w:ENNReal) :=
            ENNReal.add_lt_add_right finite light
      _ = ((w*b-7 : ℕ) : ENNReal) + (B:ENNReal) * μ (rowSet w D) := by
            rw [add_right_comm, ← Nat.cast_mul, ← Nat.cast_add, finish]
  have less : ν (rect ![(w:ℝ), (b:ℝ)]) < ((w*b-7 : ℕ) : ENNReal) := by
    by_contra heavy
    exact absurd bounded (not_lt.mpr (add_le_add (not_lt.mp heavy) le_rfl))
  refine ⟨⟨ν, onν, coverν, less⟩, ⟨turned ν, acrossν, turned_cover coverν, ?_⟩⟩
  rw [turned_total, Nat.mul_comm b w]
  exact less

/-- The widths 2 to 5: vertical lines, checked in the kernel, from the height 20 on. -/
theorem line_board_low {w b : ℕ} (low : 2 ≤ w) (high : w ≤ 5) (tall : 20 ≤ b) : HasLightCover w b := by
  obtain ⟨r, lines, total⟩ := strip_table low (high.trans (by norm_num))
  have gain : lineTotal w * b < (w*b-7) * 10000000 := by
    clear lines total
    interval_cases w <;> first | (simp only [lineTotal]; omega) | (norm_num [lineTotal]; omega) | (unfold lineTotal; omega)
  exact ⟨lineBoard w r b, onRails_of_slant fun S slant => lineBoard_null w r b slant, lineBoard_cover lines b,
    (lineBoard_mass w r b (rect_measurable _)).trans_lt (light_of_lines gain total)⟩

/-- A light cover for every width, at every height from `h` on, `h = 20` or `h = 21`. -/
theorem light_everywhere (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23)) {h : ℕ} (least : 20 ≤ h) (most : h ≤ 21)
    (tables : ∀ w : ℕ, 6 ≤ w → w ≤ 20 → ∃ μ : Measure Plane, LowTable w h μ) (last : ∃ μ : Measure Plane, LowTable 21 21 μ)
    {w b : ℕ} (low : 2 ≤ w) (tall : h ≤ b) : HasLightCover w b := by
  rcases Nat.lt_or_ge w 6 with small | middle
  · exact line_board_low low (by omega) (least.trans tall)
  rcases Nat.lt_or_ge w 21 with narrow | large
  · obtain ⟨μ, table⟩ := tables w middle (by omega)
    exact (table.boards ((by omega : 7 ≤ 6 * h).trans (Nat.mul_le_mul_right h middle)) tall).1
  rcases Nat.lt_or_ge b 21 with below | above
  · obtain ⟨μ, table⟩ := tables 20 (by norm_num) le_rfl
    have hb : b = 20 := by omega
    have hh : h = 20 := by omega
    subst hb
    subst hh
    exact (table.boards (by norm_num) (by omega : 20 ≤ w)).2
  obtain ⟨μ, table⟩ := last
  rcases Nat.lt_or_ge b 22 with at21 | high
  · have hb : b = 21 := by omega
    subst hb
    exact (table.boards (by norm_num) large).2
  rcases Nat.lt_or_ge w 22 with square | wide
  · have hw : w = 21 := by omega
    subst hw
    exact (table.boards (by norm_num) above).1
  · exact family_board cover wide high

/-- **One side full, from the height `h` on.** -/
theorem one_side_full_low (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23)) {h : ℕ} (least : 20 ≤ h) (most : h ≤ 21)
    (tables : ∀ w : ℕ, 6 ≤ w → w ≤ 20 → ∃ μ : Measure Plane, LowTable w h μ) (last : ∃ μ : Measure Plane, LowTable 21 21 μ)
    {a b : ℕ} (pos : 1 ≤ a) (tall : h ≤ b) {A : ℝ} (packed : RectPackable (a*b-7) A b) : (a:ℝ) ≤ A :=
  strong_of_boards pos (by omega) (fun _ low _ => light_everywhere cover least most tables last low tall) packed

/-- **The least width for the height `b ≥ h` is exactly `a`.** The packing at width `a` is the grid. -/
theorem least_width_low (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23)) {h : ℕ} (least : 20 ≤ h) (most : h ≤ 21)
    (tables : ∀ w : ℕ, 6 ≤ w → w ≤ 20 → ∃ μ : Measure Plane, LowTable w h μ) (last : ∃ μ : Measure Plane, LowTable 21 21 μ)
    {a b : ℕ} (pos : 1 ≤ a) (tall : h ≤ b) : IsLeast {A : ℝ | RectPackable (a*b-7) A b} (a:ℝ) :=
  ⟨rectPackable_grid (Nat.sub_le (a*b) 7), fun _ packed => one_side_full_low cover least most tables last pos tall packed⟩

/-- The same as a count: height `b ≥ h` and width below `a` leave room for at most `a b - 8` unit squares. -/
theorem count_low (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23)) {h : ℕ} (least : 20 ≤ h) (most : h ≤ 21)
    (tables : ∀ w : ℕ, 6 ≤ w → w ≤ 20 → ∃ μ : Measure Plane, LowTable w h μ) (last : ∃ μ : Measure Plane, LowTable 21 21 μ)
    {a b : ℕ} (pos : 1 ≤ a) (tall : h ≤ b) {A : ℝ} (narrow : A < a) {n : ℕ} (packed : RectPackable n A b) : n + 8 ≤ a*b := by
  by_contra many
  have enough : a*b-7 ≤ n := by omega
  exact absurd narrow (not_lt.mpr (one_side_full_low cover least most tables last pos tall (RectPackable.of_le enough packed)))

/-- **The whole rectangle, for all `a, b ≥ h`, `h = 20` or `h = 21`.** -/
theorem whole_rectangle_low (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23)) {h : ℕ} (least : 20 ≤ h) (most : h ≤ 21)
    (tables : ∀ w : ℕ, 6 ≤ w → w ≤ 20 → ∃ μ : Measure Plane, LowTable w h μ) (last : ∃ μ : Measure Plane, LowTable 21 21 μ)
    {a b : ℕ} (wide : h ≤ a) (tall : h ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b)
    (packed : RectPackable (a*b-7) A B) : A = a ∧ B = b := by
  have first := one_side_full_low cover least most tables last (by omega) tall (packed.mono le_rfl inB)
  have swapped : RectPackable (b*a-7) B A := by
    rw [Nat.mul_comm b a]
    exact packed.swap
  have second := one_side_full_low cover least most tables last (by omega) wide (swapped.mono le_rfl inA)
  exact ⟨le_antisymm inA first, le_antisymm inB second⟩

/-- **The case `h = 20`**: `a b - 7` unit squares need the whole `a × b` rectangle for all `a, b ≥ 20`. -/
theorem whole_rectangle_from_20 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (tables : ∀ w : ℕ, 6 ≤ w → w ≤ 20 → ∃ μ : Measure Plane, LowTable w 20 μ) (last : ∃ μ : Measure Plane, LowTable 21 21 μ)
    {a b : ℕ} (wide : 20 ≤ a) (tall : 20 ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b)
    (packed : RectPackable (a*b-7) A B) : A = a ∧ B = b :=
  whole_rectangle_low cover le_rfl (by norm_num) tables last wide tall inA inB packed

#print axioms one_side_full_low
#print axioms least_width_low
#print axioms count_low
#print axioms whole_rectangle_low
#print axioms whole_rectangle_from_20

end SqPack.O1
