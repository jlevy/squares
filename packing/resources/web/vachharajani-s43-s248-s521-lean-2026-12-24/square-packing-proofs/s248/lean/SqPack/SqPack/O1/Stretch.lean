import SqPack.O1.WholeRectangle

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# One table of a strip pays every greater height

A table on `[0, w] × [0, B]` that has period one in `y` on `D < y < D + 3`, `D + 3 ≤ B`, can be stretched: `insertRow` cuts it
at the height `c = D + 3/2`, moves the upper part up by one unit and fills the gap with the row below the cut, which is the row
above it by the period.

* `insertRow_low`, `insertRow_high` : below `D + 3` the new table is the old one, above `c` it is the old one moved up by one;
* `insertRow_cover` : a unit square is less than `3/2` high, so it lies in one of these two parts: the new table covers
  `[0, w] × [0, b + 1]` if the old one covers `[0, w] × [0, b]`;
* `insertRow_total` : the mass grows by the mass of one row, `rowMass`;
* `StripTable w height μ` : what is to be checked of ONE table on ONE reference height; `StripTable.boards` : it gives a light
  cover of `[0, w] × [0, b]` for every `b ≥ height`.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

/-- One unit up. -/
def up (p : Plane) : Plane := ![p 0, p 1 + 1]

theorem up_zero (p : Plane) : up p 0 = p 0 := rfl
theorem up_one (p : Plane) : up p 1 = p 1 + 1 := rfl

theorem measurable_up : Measurable up := by
  have first : Measurable fun p : Plane => up p 0 := by
    simp only [up_zero]
    exact measurable_pi_apply 0
  have second : Measurable fun p : Plane => up p 1 := by
    simp only [up_one]
    exact (measurable_pi_apply 1).add_const 1
  exact measurable_pi_iff.mpr (Fin.forall_fin_two.mpr ⟨first, second⟩)

theorem measurable_below (c : ℝ) : MeasurableSet {p : Plane | p 1 < c} :=
  measurableSet_lt (measurable_pi_apply 1) measurable_const

theorem measurable_above (c : ℝ) : MeasurableSet {p : Plane | c ≤ p 1} :=
  measurableSet_le measurable_const (measurable_pi_apply 1)

/-- The table with one more unit row, put in at the height `c`: below `c` the old table, from `c` on the old table moved up. -/
def insertRow (c : ℝ) (μ : Measure Plane) : Measure Plane :=
  μ.restrict {p | p 1 < c} + (μ.restrict {p | c - 1 ≤ p 1}).map up

theorem insertRow_apply (c : ℝ) (μ : Measure Plane) {S : Set Plane} (meas : MeasurableSet S) :
    insertRow c μ S = μ (S ∩ {p | p 1 < c}) + μ (up ⁻¹' S ∩ {p | c - 1 ≤ p 1}) := by
  unfold insertRow
  rw [Measure.add_apply, Measure.restrict_apply meas, Measure.map_apply measurable_up meas,
    Measure.restrict_apply (measurable_up meas)]

/-- Period one in `y` on the open strip `D < y < D + 3`: a set between `D + 1` and `D + 3` and the same set one unit lower have
the same mass. -/
def UnitPeriod (D : ℝ) (μ : Measure Plane) : Prop :=
  ∀ S : Set Plane, MeasurableSet S → (∀ p ∈ S, D + 1 < p 1 ∧ p 1 < D + 3) → μ (up ⁻¹' S) = μ S

/-- Below `D + 3` nothing changes. -/
theorem insertRow_low {D : ℝ} {μ : Measure Plane} (period : UnitPeriod D μ) {S : Set Plane} (meas : MeasurableSet S)
    (low : ∀ p ∈ S, p 1 < D + 3) : insertRow (D + 3/2) μ S = μ S := by
  rw [insertRow_apply _ _ meas]
  have upper : up ⁻¹' S ∩ {p : Plane | D + 3/2 - 1 ≤ p 1} = up ⁻¹' (S \ {p | p 1 < D + 3/2}) := by
    ext p
    constructor
    · rintro ⟨mem, high⟩
      have bound : D + 3/2 - 1 ≤ p 1 := high
      refine ⟨mem, fun less => ?_⟩
      have less' : p 1 + 1 < D + 3/2 := less
      linarith
    · rintro ⟨mem, high⟩
      refine ⟨mem, ?_⟩
      have bound : ¬ (p 1 + 1 < D + 3/2) := high
      show D + 3/2 - 1 ≤ p 1
      linarith [not_lt.mp bound]
  rw [upper, period _ (meas.diff (measurable_below _)) ?_]
  · exact measure_inter_add_sdiff S (measurable_below _)
  · rintro p ⟨mem, high⟩
    have bound : D + 3/2 ≤ p 1 := not_lt.mp high
    exact ⟨by linarith, low p mem⟩

/-- From the cut on it is the old table one unit lower. -/
theorem insertRow_high {c : ℝ} (μ : Measure Plane) {S : Set Plane} (meas : MeasurableSet S)
    (high : ∀ p ∈ S, c ≤ p 1) : insertRow c μ S = μ (up ⁻¹' S) := by
  rw [insertRow_apply _ _ meas]
  have empty : S ∩ {p : Plane | p 1 < c} = ∅ := by
    ext p
    constructor
    · rintro ⟨mem, less⟩
      have less' : p 1 < c := less
      exact absurd (high p mem) (not_le.mpr less')
    · exact fun void => False.elim void
  have whole : up ⁻¹' S ∩ {p : Plane | c - 1 ≤ p 1} = up ⁻¹' S := by
    refine Set.inter_eq_left.mpr fun p mem => ?_
    have bound : c ≤ p 1 + 1 := high _ mem
    show c - 1 ≤ p 1
    linarith
  rw [empty, whole, measure_empty, zero_add]

/-- A unit square is less than `3/2` high. -/
theorem tile_height {tile : USq} {p q : Plane} (hp : p ∈ tile.closedSet) (hq : q ∈ tile.closedSet) : p 1 < q 1 + 3/2 := by
  obtain ⟨a, b, ha, hb, -, hp1⟩ := (USq.mem_closedSet_iff_exists tile p).mp hp
  obtain ⟨a', b', ha', hb', -, hq1⟩ := (USq.mem_closedSet_iff_exists tile q).mp hq
  have unit := Real.sin_sq_add_cos_sq tile.angle
  obtain ⟨a1, a2⟩ := abs_le.mp ha
  obtain ⟨b1, b2⟩ := abs_le.mp hb
  obtain ⟨a3, a4⟩ := abs_le.mp ha'
  obtain ⟨b3, b4⟩ := abs_le.mp hb'
  by_contra far
  have gap : 3/2 ≤ (a - a') * Real.sin tile.angle + (b - b') * Real.cos tile.angle := by
    have := not_lt.mp far
    rw [hp1, hq1] at this
    linarith
  have one : (a - a')^2 ≤ 1 := by nlinarith
  have two : (b - b')^2 ≤ 1 := by nlinarith
  have cauchy : ((a - a') * Real.sin tile.angle + (b - b') * Real.cos tile.angle)^2 +
      ((a - a') * Real.cos tile.angle - (b - b') * Real.sin tile.angle)^2 = (a - a')^2 + (b - b')^2 := by
    linear_combination ((a - a')^2 + (b - b')^2) * unit
  have square := sq_nonneg ((a - a') * Real.cos tile.angle - (b - b') * Real.sin tile.angle)
  have large : (3/2:ℝ)^2 ≤ ((a - a') * Real.sin tile.angle + (b - b') * Real.cos tile.angle)^2 :=
    pow_le_pow_left₀ (by norm_num) gap 2
  have number : (3/2:ℝ)^2 = 9/4 := by norm_num
  linarith

/-- The stretched table covers one unit more. -/
theorem insertRow_cover {w D b : ℝ} {μ : Measure Plane} (deep : 0 ≤ D) (tall : D + 3 ≤ b) (period : UnitPeriod D μ)
    (cover : IsRectCover ![w, b] μ) : IsRectCover ![w, b + 1] (insertRow (D + 3/2) μ) := by
  intro tile fits
  by_cases high : ∀ p ∈ tile.closedSet, D + 3/2 ≤ p 1
  · rw [insertRow_high μ (measurable_tile tile) high]
    have moved : up ⁻¹' tile.closedSet = (slide tile 0 (-1)).closedSet := by
      ext p
      rw [slide_closed]
      have same : (![p 0 - 0, p 1 - (-1)] : Plane) = up p := by
        unfold up
        rw [sub_zero, sub_neg_eq_add]
      rw [same]
      rfl
    rw [moved]
    refine cover _ fun p mem => ?_
    rw [← moved] at mem
    have inside : up p ∈ tile.closedSet := mem
    have level : D + 3/2 ≤ p 1 + 1 := high _ inside
    have bounds : (0 ≤ p 0 ∧ p 0 ≤ w) ∧ (0 ≤ p 1 + 1 ∧ p 1 + 1 ≤ b + 1) := rect_bounds (fits inside)
    exact mem_rect_pair bounds.1.1 bounds.1.2 (by linarith) (by linarith [bounds.2.2])
  · push Not at high
    obtain ⟨q, memq, less⟩ := high
    have low : ∀ p ∈ tile.closedSet, p 1 < D + 3 := fun p mem => by linarith [tile_height mem memq]
    rw [insertRow_low period (measurable_tile tile) low]
    refine cover _ fun p mem => ?_
    have bounds := rect_bounds (fits mem)
    exact mem_rect_pair bounds.1.1 bounds.1.2 bounds.2.1 (by linarith [low p mem])

theorem insertRow_period {D : ℝ} {μ : Measure Plane} (period : UnitPeriod D μ) : UnitPeriod D (insertRow (D + 3/2) μ) := by
  intro S meas range
  rw [insertRow_low period meas fun p mem => (range p mem).2, insertRow_low period (measurable_up meas) ?_]
  · exact period S meas range
  · intro p mem
    have bound : p 1 + 1 < D + 3 := (range _ mem).2
    linarith

theorem insertRow_rails {c : ℝ} {μ : Measure Plane} (rails : OnRails μ) : OnRails (insertRow c μ) := by
  have m0 : Measurable fun p : Plane => p 0 := measurable_pi_apply 0
  have m1 : Measurable fun p : Plane => p 1 := measurable_pi_apply 1
  constructor
  · intro x off
    have meas : MeasurableSet {p : Plane | p 0 = x} := measurableSet_eq_fun m0 measurable_const
    rw [insertRow_apply _ _ meas, measure_mono_null inter_subset_left (rails.vertical x off), zero_add]
    exact measure_mono_null (fun p mem => mem.1) (rails.vertical x off)
  · intro n0 n1 x h0 h1
    have meas : MeasurableSet {p : Plane | n0 * p 0 + n1 * p 1 = x} :=
      measurableSet_eq_fun ((m0.const_mul n0).add (m1.const_mul n1)) measurable_const
    rw [insertRow_apply _ _ meas, measure_mono_null inter_subset_left (rails.tilted n0 n1 x h0 h1), zero_add]
    refine measure_mono_null (fun p mem => ?_) (rails.tilted n0 n1 (x - n1) h0 h1)
    have line : n0 * p 0 + n1 * (p 1 + 1) = x := mem.1
    show n0 * p 0 + n1 * p 1 = x - n1
    linarith

/-- The unit row of the strip just below the cut. -/
def rowSet (w D : ℝ) : Set Plane := {p | (0 ≤ p 0 ∧ p 0 ≤ w) ∧ D + 1/2 ≤ p 1 ∧ p 1 < D + 3/2}

theorem measurable_rowSet (w D : ℝ) : MeasurableSet (rowSet w D) := by
  have m0 : Measurable fun p : Plane => p 0 := measurable_pi_apply 0
  have m1 : Measurable fun p : Plane => p 1 := measurable_pi_apply 1
  exact ((measurableSet_le measurable_const m0).inter (measurableSet_le m0 measurable_const)).inter
    ((measurableSet_le measurable_const m1).inter (measurableSet_lt m1 measurable_const))

theorem insertRow_row {w D : ℝ} {μ : Measure Plane} (period : UnitPeriod D μ) :
    insertRow (D + 3/2) μ (rowSet w D) = μ (rowSet w D) :=
  insertRow_low period (measurable_rowSet w D) fun p mem => by
    have bound : p 1 < D + 3/2 := mem.2.2
    linarith

/-- The mass grows by one row. -/
theorem insertRow_total {w D b : ℝ} (μ : Measure Plane) (deep : 0 ≤ D) (tall : D + 3 ≤ b) :
    insertRow (D + 3/2) μ (rect ![w, b + 1]) = μ (rect ![w, b]) + μ (rowSet w D) := by
  rw [insertRow_apply _ _ (rect_measurable _)]
  have lower : rect ![w, b + 1] ∩ {p : Plane | p 1 < D + 3/2} = rect ![w, b] ∩ {p : Plane | p 1 < D + 3/2} := by
    ext p
    constructor
    · rintro ⟨mem, less⟩
      have bounds := rect_bounds mem
      have less' : p 1 < D + 3/2 := less
      exact ⟨mem_rect_pair bounds.1.1 bounds.1.2 bounds.2.1 (by linarith), less⟩
    · rintro ⟨mem, less⟩
      have bounds := rect_bounds mem
      exact ⟨mem_rect_pair bounds.1.1 bounds.1.2 bounds.2.1 (by linarith [bounds.2.2]), less⟩
  have upper : up ⁻¹' rect ![w, b + 1] ∩ {p : Plane | D + 3/2 - 1 ≤ p 1} =
      (rect ![w, b] \ {p : Plane | p 1 < D + 3/2}) ∪ rowSet w D := by
    ext p
    constructor
    · rintro ⟨mem, high⟩
      have bounds : (0 ≤ p 0 ∧ p 0 ≤ w) ∧ (0 ≤ p 1 + 1 ∧ p 1 + 1 ≤ b + 1) := rect_bounds (show up p ∈ rect ![w, b + 1] from mem)
      have high' : D + 3/2 - 1 ≤ p 1 := high
      by_cases less : p 1 < D + 3/2
      · exact Or.inr ⟨bounds.1, by linarith, less⟩
      · exact Or.inl ⟨mem_rect_pair bounds.1.1 bounds.1.2 (by linarith) (by linarith [bounds.2.2]), less⟩
    · rintro (⟨mem, high⟩ | ⟨flat, low, less⟩)
      · have bounds := rect_bounds mem
        have high' : D + 3/2 ≤ p 1 := not_lt.mp high
        refine ⟨?_, ?_⟩
        · show up p ∈ rect ![w, b + 1]
          exact mem_rect_pair (p := up p) bounds.1.1 bounds.1.2 (by rw [up_one]; linarith) (by rw [up_one]; linarith [bounds.2.2])
        · show D + 3/2 - 1 ≤ p 1
          linarith
      · refine ⟨?_, ?_⟩
        · show up p ∈ rect ![w, b + 1]
          exact mem_rect_pair (p := up p) flat.1 flat.2 (by rw [up_one]; linarith) (by rw [up_one]; linarith)
        · show D + 3/2 - 1 ≤ p 1
          linarith
  have apart : Disjoint (rect ![w, b] \ {p : Plane | p 1 < D + 3/2}) (rowSet w D) :=
    Set.disjoint_left.mpr fun p high row => high.2 row.2.2
  rw [lower, upper, measure_union apart (measurable_rowSet w D), ← add_assoc,
    measure_inter_add_sdiff _ (measurable_below _)]

/-- `n` rows more. -/
theorem stretch {w D b : ℝ} {μ : Measure Plane} (deep : 0 ≤ D) (tall : D + 3 ≤ b) (rails : OnRails μ)
    (cover : IsRectCover ![w, b] μ) (period : UnitPeriod D μ) (n : ℕ) :
    ∃ ν : Measure Plane, OnRails ν ∧ IsRectCover ![w, b + n] ν ∧ UnitPeriod D ν ∧ ν (rowSet w D) = μ (rowSet w D) ∧
      ν (rect ![w, b + n]) = μ (rect ![w, b]) + n * μ (rowSet w D) := by
  induction n with
  | zero =>
    refine ⟨μ, rails, ?_, period, rfl, ?_⟩
    · rw [Nat.cast_zero, add_zero]; exact cover
    · rw [Nat.cast_zero, Nat.cast_zero, add_zero, zero_mul, add_zero]
  | succ n ih =>
    obtain ⟨ν, onν, coverν, periodν, rowν, totalν⟩ := ih
    have shape : b + ((n+1 : ℕ) : ℝ) = b + n + 1 := by push_cast; ring
    have room : D + 3 ≤ b + n := by
      have nonneg : (0:ℝ) ≤ n := Nat.cast_nonneg n
      linarith
    refine ⟨insertRow (D + 3/2) ν, insertRow_rails onν, ?_, insertRow_period periodν, ?_, ?_⟩
    · rw [shape]; exact insertRow_cover deep room periodν coverν
    · rw [insertRow_row periodν, rowν]
    · rw [shape, insertRow_total ν deep room, rowν, totalν, Nat.cast_succ, add_mul, one_mul, add_assoc]

/-! ### What is checked of a table, and what it gives -/

/-- `μ` is a table for the strip of width `w` that is light from the height `height` on: it charges only area, horizontal lines
and vertical lines at sixtieths; every closed unit square of the reference `[0, w] × [0, B]` has mass at least 1; it has period one
on `D < y < D + 3`, `D + 3 ≤ B ≤ height`; one row has mass at most `w`; and its mass at `height`, that is the mass of the reference
and `height - B` rows, is below `w height - 7`. -/
def StripTable (w height : ℕ) (μ : Measure Plane) : Prop :=
  ∃ D B : ℕ, D + 3 ≤ B ∧ B ≤ height ∧ OnRails μ ∧ IsRectCover ![(w:ℝ), (B:ℝ)] μ ∧ UnitPeriod D μ ∧
    μ (rowSet w D) ≤ (w:ENNReal) ∧
    μ (rect ![(w:ℝ), (B:ℝ)]) + ((height - B : ℕ) : ENNReal) * μ (rowSet w D) < ((w*height-7 : ℕ) : ENNReal)

/-- One such table gives a light cover for every greater height. -/
theorem StripTable.boards {w height : ℕ} {μ : Measure Plane} (table : StripTable w height μ) (big : 7 ≤ w * height) {b : ℕ}
    (tall : height ≤ b) : ∃ ν : Measure Plane, OnRails ν ∧ IsRectCover ![(w:ℝ), (b:ℝ)] ν ∧
      ν (rect ![(w:ℝ), (b:ℝ)]) < ((w*b-7 : ℕ) : ENNReal) := by
  obtain ⟨D, B, room, below, rails, cover, period, row, light⟩ := table
  have room' : (D:ℝ) + 3 ≤ (B:ℝ) := by exact_mod_cast room
  obtain ⟨ν, onν, coverν, -, -, totalν⟩ := stretch (Nat.cast_nonneg D) room' rails cover period (b - B)
  have shape : (B:ℝ) + ((b - B : ℕ) : ℝ) = (b:ℝ) := by
    rw [Nat.cast_sub (below.trans tall)]; ring
  rw [shape] at coverν totalν
  refine ⟨ν, onν, coverν, ?_⟩
  rw [totalν]
  have split : b - B = (height - B) + (b - height) := by omega
  have finish : (w*height-7) + (b - height) * w = w*b-7 := by
    obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le tall
    rw [Nat.add_sub_cancel_left, Nat.mul_add, Nat.mul_comm k w]
    omega
  have finite : ((b - height : ℕ) : ENNReal) * (w:ENNReal) ≠ ⊤ := ENNReal.mul_ne_top (ENNReal.natCast_ne_top _) (ENNReal.natCast_ne_top _)
  calc
    μ (rect ![(w:ℝ), (B:ℝ)]) + ((b - B : ℕ) : ENNReal) * μ (rowSet w D)
        = (μ (rect ![(w:ℝ), (B:ℝ)]) + ((height - B : ℕ) : ENNReal) * μ (rowSet w D)) +
          ((b - height : ℕ) : ENNReal) * μ (rowSet w D) := by rw [split, Nat.cast_add, add_mul, add_assoc]
    _ ≤ (μ (rect ![(w:ℝ), (B:ℝ)]) + ((height - B : ℕ) : ENNReal) * μ (rowSet w D)) +
          ((b - height : ℕ) : ENNReal) * (w:ENNReal) := by gcongr
    _ < ((w*height-7 : ℕ) : ENNReal) + ((b - height : ℕ) : ENNReal) * (w:ENNReal) := ENNReal.add_lt_add_right finite light
    _ = ((w*b-7 : ℕ) : ENNReal) := by rw [← Nat.cast_mul, ← Nat.cast_add, finish]

#print axioms insertRow_cover
#print axioms insertRow_total
#print axioms stretch
#print axioms StripTable.boards

end SqPack.O1
