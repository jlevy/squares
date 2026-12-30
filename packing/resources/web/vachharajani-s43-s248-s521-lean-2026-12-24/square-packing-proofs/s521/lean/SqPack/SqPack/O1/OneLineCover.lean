import SqPack.O1.WholeRectangle

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# The whole rectangle from ONE cover by vertical lines

`WholeRectangle` steps down through all widths.  With Lemma 1 (`line_bound`) the steps can stop at one width:

* `line_bound` : if the lines cover the strip of width `w`, then `n` unit squares in `[0, A] × [0, b]`, `A < w`, satisfy
  `n ≤ P b`, `P` the sum of the weights;
* `one_side_full_20`, `whole_rectangle_20` : `a, b ≥ 71`, from the cover of side 23, the mended cover of `[0, 21] × [0, 23]`
  and the line cover of width 20;
* `one_side_full_21`, `whole_rectangle_21` : `a, b ≥ 75`, from the cover of side 23 and one line cover of width 21 alone.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42

/-- The lines charge no horizontal line. -/
theorem lineBoard_level (w : ℕ) (r : ℕ → ENNReal) (b h : ℝ) : lineBoard w r b {p : Plane | p 1 = h} = 0 := by
  have m1 : Measurable fun p : Plane => p 1 := measurable_pi_apply 1
  have meas : MeasurableSet {p : Plane | p 1 = h} := measurableSet_eq_fun m1 measurable_const
  rw [lineBoard_apply w r b meas]
  refine Finset.sum_eq_zero fun k _ => ?_
  have null : (volume : Measure ℝ) ({y : ℝ | (![(k:ℝ)/60, y] : Plane) ∈ {p : Plane | p 1 = h}} ∩ Icc 0 b) = 0 := by
    refine measure_mono_null (fun y mem => ?_) (Real.volume_singleton (a := h))
    have eq : y = h := mem.1
    exact eq
  rw [null, mul_zero]

/-- Two unit squares with disjoint interiors, the first with no vertical edge on a sixtieth, share nothing that the lines
charge. -/
theorem line_contact (w : ℕ) (r : ℕ → ENNReal) (b : ℝ) {one two : USq} (off : OffSixtieths one)
    (apart : Disjoint one.openSet two.openSet) : lineBoard w r b (one.closedSet ∩ two.closedSet) = 0 := by
  have rails : OnRails (lineBoard w r b) := onRails_of_slant fun S slant => lineBoard_null w r b slant
  by_cases up : Upright one
  · by_cases up' : Upright two
    · rcases upright_contact rails up up' off apart with zero | ⟨_, above | above⟩
      · exact zero
      · refine measure_mono_null (fun p mem => ?_) (lineBoard_level w r b (one.y + 1/2))
        have high := (abs_le.mp ((upright_closed up p).mp mem.1).2).2
        have low := (abs_le.mp ((upright_closed up' p).mp mem.2).2).1
        show p 1 = one.y + 1/2
        linarith
      · refine measure_mono_null (fun p mem => ?_) (lineBoard_level w r b (one.y - 1/2))
        have low := (abs_le.mp ((upright_closed up p).mp mem.1).2).1
        have high := (abs_le.mp ((upright_closed up' p).mp mem.2).2).2
        show p 1 = one.y - 1/2
        linarith
    · rw [Set.inter_comm]
      exact tilted_contact rails up' apart.symm
  · exact tilted_contact rails up apart

/-- **Lemma 1.** If the lines cover the endless strip of width `w` and `n` unit squares with pairwise disjoint interiors, any
rotations, lie in `[0, A] × [0, b]` with `A < w`, then `n` is at most the sum of the weights times `b`. -/
theorem line_bound {w n b : ℕ} {r : ℕ → ENNReal} (cover : LineCover w r) {A : ℝ} (small : A < w)
    (packed : RectPackable n A b) : (n : ENNReal) ≤ (∑ k ∈ Finset.range (60*w+1), r k) * (b:ENNReal) := by
  obtain ⟨s, inside, apart⟩ := packed
  -- a step to the right that puts no vertical edge on a sixtieth
  obtain ⟨bad, badDef⟩ : ∃ bad : Set ℝ, bad = ⋃ i : Fin n, ⋃ j : ℤ,
      ({(j:ℝ)/60 - (s i).x + 1/2, (j:ℝ)/60 - (s i).x - 1/2} : Set ℝ) := ⟨_, rfl⟩
  have countable : bad.Countable := by
    rw [badDef]
    exact Set.countable_iUnion fun i => Set.countable_iUnion fun j => ((Set.finite_singleton _).insert _).countable
  obtain ⟨δ, good, range⟩ := (Set.Countable.dense_compl ℝ countable).exists_mem_open isOpen_Ioo
    (Set.nonempty_Ioo.mpr (by linarith : (0:ℝ) < (w:ℝ) - A))
  have δ0 : 0 < δ := range.1
  have δ1 : δ < (w:ℝ) - A := range.2
  have avoid (i : Fin n) (j : ℤ) : δ ≠ (j:ℝ)/60 - (s i).x + 1/2 ∧ δ ≠ (j:ℝ)/60 - (s i).x - 1/2 := by
    constructor
    · intro same
      apply good
      rw [badDef]
      exact Set.mem_iUnion.mpr ⟨i, Set.mem_iUnion.mpr ⟨j, Or.inl same⟩⟩
    · intro same
      apply good
      rw [badDef]
      exact Set.mem_iUnion.mpr ⟨i, Set.mem_iUnion.mpr ⟨j, Or.inr same⟩⟩
  have off (i : Fin n) : OffSixtieths (slide (s i) δ 0) := fun j =>
    ⟨fun same => (avoid i j).1 (by
      have value : (s i).x + δ - 1/2 = (j:ℝ)/60 := same
      linarith), fun same => (avoid i j).2 (by
      have value : (s i).x + δ + 1/2 = (j:ℝ)/60 := same
      linarith)⟩
  have fits (i : Fin n) : (slide (s i) δ 0).closedSet ⊆ rect ![(w:ℝ), (b:ℝ)] := by
    intro p mem
    have bounds : (0 ≤ p 0 - δ ∧ p 0 - δ ≤ A) ∧ (0 ≤ p 1 - 0 ∧ p 1 - 0 ≤ (b:ℝ)) :=
      rect_bounds (inside i ((slide_closed (s i) δ 0 p).mp mem))
    exact mem_rect_pair (by linarith [bounds.1.1]) (by linarith [bounds.1.2]) (by linarith [bounds.2.1])
      (by linarith [bounds.2.2])
  have null (i j : Fin n) (ne : i ≠ j) :
      lineBoard w r (b:ℝ) ((slide (s i) δ 0).closedSet ∩ (slide (s j) δ 0).closedSet) = 0 :=
    line_contact w r (b:ℝ) (off i) (Set.disjoint_left.mpr fun p here there =>
      Set.disjoint_left.mp (apart i j ne) ((slide_open (s i) δ 0 p).mp here) ((slide_open (s j) δ 0 p).mp there))
  have meas : MeasurableSet (⋃ i ∈ (Finset.univ : Finset (Fin n)), (slide (s i) δ 0).closedSet) :=
    Finset.measurableSet_biUnion _ fun i _ => measurable_tile _
  calc
    (n : ENNReal) = ∑ _i : Fin n, (1 : ENNReal) := by simp
    _ ≤ ∑ i : Fin n, lineBoard w r (b:ℝ) (slide (s i) δ 0).closedSet :=
      Finset.sum_le_sum fun i _ => lineBoard_cover cover (b:ℝ) _ (fits i)
    _ = lineBoard w r (b:ℝ) (⋃ i ∈ (Finset.univ : Finset (Fin n)), (slide (s i) δ 0).closedSet) :=
      (measure_biUnion_finset₀ (s := Finset.univ) (f := fun i : Fin n => (slide (s i) δ 0).closedSet)
        (fun i _ j _ ne => null i j ne) (fun i _ => (measurable_tile _).nullMeasurableSet)).symm
    _ ≤ (∑ k ∈ Finset.range (60*w+1), r k) * (b:ENNReal) := lineBoard_mass w r b meas

/-- **One side full, from boards for the widths above `v` and one line cover of width `v`.** -/
theorem strong_from_line {v b : ℕ} {r : ℕ → ENNReal} (lines : LineCover v r)
    (light : (∑ k ∈ Finset.range (60*v+1), r k) * (b:ENNReal) < ((v*b-7 : ℕ) : ENNReal)) {a : ℕ} (wide : v ≤ a)
    (boards : ∀ w : ℕ, v < w → w ≤ a → ∃ μ : Measure Plane, OnRails μ ∧ IsRectCover ![(w:ℝ), (b:ℝ)] μ ∧
      μ (rect ![(w:ℝ), (b:ℝ)]) < ((w*b-7 : ℕ) : ENNReal))
    {A : ℝ} (packed : RectPackable (a*b-7) A b) : (a:ℝ) ≤ A := by
  induction a, wide using Nat.le_induction generalizing A with
  | base =>
    by_contra less
    exact absurd light (not_lt.mpr (line_bound lines (not_le.mp less) packed))
  | succ a ha ih =>
    by_contra less
    obtain ⟨μ, rails, cover, cheap⟩ := boards (a+1) (by omega) le_rfl
    have next := one_side_step rails cover cheap (not_le.mp less) packed
    rw [Nat.add_sub_cancel] at next
    have bound : (a:ℝ) ≤ A - 1 := by
      apply ih <;>
        first
          | exact next
          | exact fun w low high => boards w low (by omega)
    apply less
    push_cast
    linarith

/-- The family's table is a light board for all widths and heights from 22 on. -/
theorem family_board (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23)) {w b : ℕ}
    (wide : 22 ≤ w) (high : 22 ≤ b) : ∃ μ : Measure Plane, OnRails μ ∧ IsRectCover ![(w:ℝ), (b:ℝ)] μ ∧
      μ (rect ![(w:ℝ), (b:ℝ)]) < ((w*b-7 : ℕ) : ENNReal) := by
  have shape : (![(w:ℝ), (b:ℝ)] : Fin 2 → ℝ) = fun axis => ((![w, b] axis : ℕ) : ℝ) := by
    funext axis
    fin_cases axis <;> rfl
  have enough : ∀ axis, 2 * 10 + 2 ≤ (![w, b] : Fin 2 → ℕ) axis :=
    Fin.forall_fin_two.mpr ⟨by show 22 ≤ w; omega, by show 22 ≤ b; omega⟩
  have whole : IsRectCover ![(w:ℝ), (b:ℝ)] (rectBoard Board49.seed Board49.paint 10 ![w, b]) := by
    rw [shape]
    exact rect_cover_of_reference (depth := 10) (side := ![w, b]) enough Board49.seed Board49.paint cover
  exact ⟨rectBoard Board49.seed Board49.paint 10 ![w, b],
    onRails_of_slant fun S slant => rectBoard_null _ _ _ slant, whole, rectBoard_light wide high⟩

/-- The mended table is a light board of width 21 for all heights from 22 on. -/
theorem mended_board (strip : IsRectCover ![21, 23] (strip21 23)) {b : ℕ} (high : 22 ≤ b) :
    ∃ μ : Measure Plane, OnRails μ ∧ IsRectCover ![((21:ℕ):ℝ), (b:ℝ)] μ ∧
      μ (rect ![((21:ℕ):ℝ), (b:ℝ)]) < ((21*b-7 : ℕ) : ENNReal) := by
  have width : ((21:ℕ):ℝ) = 21 := by norm_num
  rw [width]
  exact ⟨strip21 b, onRails_of_slant fun S slant => strip21_null b slant, strip21_cover strip high, strip21_light high⟩

/-! ### Width 20: `a, b ≥ 71` -/

/-- **One side full** for `b ≥ 71`, `a ≥ 20`, from the two covers and ONE line cover, that of width 20. -/
theorem one_side_full_20 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23)) {r : ℕ → ENNReal} (lines : LineCover 20 r)
    (total : (∑ k ∈ Finset.range (60*20+1), r k) * ((10000000 : ℕ) : ENNReal) ≤ (stripTotal 20 : ENNReal))
    {a b : ℕ} (wide : 20 ≤ a) (tall : 71 ≤ b) {A : ℝ} (packed : RectPackable (a*b-7) A b) : (a:ℝ) ≤ A := by
  refine strong_from_line lines (light_of_total (by norm_num) le_rfl tall total) wide (fun w low _ => ?_) packed
  have start : 21 ≤ w := low
  rcases Nat.eq_or_lt_of_le start with rfl | wider
  · exact mended_board strip (by omega)
  · exact family_board cover (by omega) (by omega)

/-- **The whole rectangle** for `a, b ≥ 71`, from the two covers and the line cover of width 20. -/
theorem whole_rectangle_20 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23)) {r : ℕ → ENNReal} (lines : LineCover 20 r)
    (total : (∑ k ∈ Finset.range (60*20+1), r k) * ((10000000 : ℕ) : ENNReal) ≤ (stripTotal 20 : ENNReal))
    {a b : ℕ} (wide : 71 ≤ a) (tall : 71 ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b)
    (packed : RectPackable (a*b-7) A B) : A = a ∧ B = b := by
  have first := one_side_full_20 cover strip lines total (by omega) tall (packed.mono le_rfl inB)
  have turned : RectPackable (b*a-7) B A := by
    rw [Nat.mul_comm b a]
    exact packed.swap
  have second := one_side_full_20 cover strip lines total (by omega) wide (turned.mono le_rfl inA)
  exact ⟨le_antisymm inA first, le_antisymm inB second⟩

/-! ### Width 21: `a, b ≥ 75`, without the mended table -/

/-- The total of the line cover of width 21, `work/opus/r4/strips/strip_21.json`, in units of `10^-7`. -/
def total21 : ℕ := 209055159

theorem light_21 {b : ℕ} (tall : 75 ≤ b) {total : ENNReal}
    (bound : total * ((10000000 : ℕ) : ENNReal) ≤ (total21 : ENNReal)) : total * (b:ENNReal) < ((21*b-7 : ℕ) : ENNReal) := by
  by_contra heavy
  have least : ((21*b-7 : ℕ) : ENNReal) ≤ total * b := not_lt.mp heavy
  have scaled : (((21*b-7)*10000000 : ℕ) : ENNReal) ≤ ((total21 * b : ℕ) : ENNReal) := by
    rw [Nat.cast_mul, Nat.cast_mul]
    calc
      _ ≤ total * b * ((10000000 : ℕ) : ENNReal) := mul_le_mul_of_nonneg_right least bot_le
      _ = total * ((10000000 : ℕ) : ENNReal) * b := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_right bound bot_le
  have count : (21*b-7)*10000000 ≤ total21 * b := by
    first
      | exact Nat.cast_le.mp scaled
      | exact_mod_cast scaled
  unfold total21 at count
  omega

/-- **One side full** for `b ≥ 75`, `a ≥ 21`, from the cover of side 23 and ONE line cover, that of width 21. -/
theorem one_side_full_21 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    {r : ℕ → ENNReal} (lines : LineCover 21 r)
    (total : (∑ k ∈ Finset.range (60*21+1), r k) * ((10000000 : ℕ) : ENNReal) ≤ (total21 : ENNReal))
    {a b : ℕ} (wide : 21 ≤ a) (tall : 75 ≤ b) {A : ℝ} (packed : RectPackable (a*b-7) A b) : (a:ℝ) ≤ A := by
  refine strong_from_line lines (light_21 tall total) wide (fun w low _ => ?_) packed
  exact family_board cover (by omega) (by omega)

/-- **The whole rectangle** for `a, b ≥ 75`, from the cover of side 23 and the line cover of width 21. -/
theorem whole_rectangle_21 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    {r : ℕ → ENNReal} (lines : LineCover 21 r)
    (total : (∑ k ∈ Finset.range (60*21+1), r k) * ((10000000 : ℕ) : ENNReal) ≤ (total21 : ENNReal))
    {a b : ℕ} (wide : 75 ≤ a) (tall : 75 ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b)
    (packed : RectPackable (a*b-7) A B) : A = a ∧ B = b := by
  have first := one_side_full_21 cover lines total (by omega) tall (packed.mono le_rfl inB)
  have turned : RectPackable (b*a-7) B A := by
    rw [Nat.mul_comm b a]
    exact packed.swap
  have second := one_side_full_21 cover lines total (by omega) wide (turned.mono le_rfl inA)
  exact ⟨le_antisymm inA first, le_antisymm inB second⟩

#print axioms line_contact
#print axioms line_bound
#print axioms strong_from_line
#print axioms family_board
#print axioms one_side_full_20
#print axioms whole_rectangle_20
#print axioms one_side_full_21
#print axioms whole_rectangle_21

end SqPack.O1
