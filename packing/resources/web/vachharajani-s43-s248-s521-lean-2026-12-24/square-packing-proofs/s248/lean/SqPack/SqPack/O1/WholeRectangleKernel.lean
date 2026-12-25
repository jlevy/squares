import SqPack.O1.OneLineCover
import SqPack.O1.LineTable2
import SqPack.O1.LineTable3
import SqPack.O1.LineTable4
import SqPack.O1.LineTable5
import SqPack.O1.LineTable6
import SqPack.O1.LineTable7
import SqPack.O1.LineTable8
import SqPack.O1.LineTable9
import SqPack.O1.LineTable10
import SqPack.O1.LineTable11
import SqPack.O1.LineTable12
import SqPack.O1.LineTable13
import SqPack.O1.LineTable14
import SqPack.O1.LineTable15
import SqPack.O1.LineTable16
import SqPack.O1.LineTable17
import SqPack.O1.LineTable18
import SqPack.O1.LineTable19
import SqPack.O1.LineTable20
import SqPack.O1.LineTable21

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# The whole rectangle, with the line covers checked in the kernel

`WholeRectangle` and `OneLineCover` had the covers by vertical lines as hypotheses.  `LineTable2 .. LineTable21` prove them, with
`decide +kernel` on whole numbers and `LineCheck.lines_of_checks`.  What is left as a hypothesis is written in each statement.

No hypothesis at all:
* `strip_count` : `n` unit squares in `[0, A] × [0, B]`, `A < w`, `2 ≤ w ≤ 21`, `B` real: `n ≤ P_w B`, `P_w = lineTotal w / 10^7`;
* `narrow_seven` : `a b - 7` unit squares in `[0, A] × [0, b]` force `a ≤ A`, for `2 ≤ a ≤ 21`, `b ≥ 75`; `narrow_six` : for `a ≤ 6`,
  `b ≥ 22`.

From the cover of side 23 (`IsMeasureCover 23 ..`, the hypothesis of the published family) alone:
* `whole_rectangle_75` : for `a, b ≥ 75`, `A ≤ a`, `B ≤ b`, `a b - 7` unit squares in `[0, A] × [0, B]` force `A = a` and `B = b`.

From that cover and the mended cover of `[0, 21] × [0, 23]`: `one_side_full_71`, `whole_rectangle_71`.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42

/-- The sums of the weights of the twenty tables, in units of `10^-7`. -/
def lineTotal : ℕ → ℕ
  | 2 => 12071093 | 3 => 24005447 | 4 => 35294202 | 5 => 46154022 | 6 => 56756948 | 7 => 67200600 | 8 => 77540849 | 9 => 87826210 | 10 => 98048330 | 11 => 108230257 | 12 => 118389778 | 13 => 128545689 | 14 => 138699513 | 15 => 148847584 | 16 => 158756231 | 17 => 168832522 | 18 => 178913307 | 19 => 188975901 | 20 => 199007323 | 21 => 209055159 | _ => 0

/-- **A line cover for every width from 2 to 21**, with its total. -/
theorem strip_table {w : ℕ} (low : 2 ≤ w) (high : w ≤ 21) : ∃ r : ℕ → ENNReal, LineCover w r ∧
    (∑ k ∈ Finset.range (60*w+1), r k) * ((10000000 : ℕ) : ENNReal) ≤ ((lineTotal w : ℕ) : ENNReal) := by
  interval_cases w
  · exact ⟨rates 6 (10*2) 10000000 Table2.T, Table2.cover.1, Table2.cover.2⟩
  · exact ⟨rates 6 (10*3) 10000000 Table3.T, Table3.cover.1, Table3.cover.2⟩
  · exact ⟨rates 6 (10*4) 10000000 Table4.T, Table4.cover.1, Table4.cover.2⟩
  · exact ⟨rates 6 (10*5) 10000000 Table5.T, Table5.cover.1, Table5.cover.2⟩
  · exact ⟨rates 6 (10*6) 10000000 Table6.T, Table6.cover.1, Table6.cover.2⟩
  · exact ⟨rates 6 (10*7) 10000000 Table7.T, Table7.cover.1, Table7.cover.2⟩
  · exact ⟨rates 6 (10*8) 10000000 Table8.T, Table8.cover.1, Table8.cover.2⟩
  · exact ⟨rates 6 (10*9) 10000000 Table9.T, Table9.cover.1, Table9.cover.2⟩
  · exact ⟨rates 6 (10*10) 10000000 Table10.T, Table10.cover.1, Table10.cover.2⟩
  · exact ⟨rates 6 (10*11) 10000000 Table11.T, Table11.cover.1, Table11.cover.2⟩
  · exact ⟨rates 6 (10*12) 10000000 Table12.T, Table12.cover.1, Table12.cover.2⟩
  · exact ⟨rates 6 (10*13) 10000000 Table13.T, Table13.cover.1, Table13.cover.2⟩
  · exact ⟨rates 6 (10*14) 10000000 Table14.T, Table14.cover.1, Table14.cover.2⟩
  · exact ⟨rates 6 (10*15) 10000000 Table15.T, Table15.cover.1, Table15.cover.2⟩
  · exact ⟨rates 3 (20*16) 10000000 Table16.T, Table16.cover.1, Table16.cover.2⟩
  · exact ⟨rates 3 (20*17) 10000000 Table17.T, Table17.cover.1, Table17.cover.2⟩
  · exact ⟨rates 3 (20*18) 10000000 Table18.T, Table18.cover.1, Table18.cover.2⟩
  · exact ⟨rates 3 (20*19) 10000000 Table19.T, Table19.cover.1, Table19.cover.2⟩
  · exact ⟨rates 2 (30*20) 10000000 Table20.T, Table20.cover.1, Table20.cover.2⟩
  · exact ⟨rates 2 (30*21) 10000000 Table21.T, Table21.cover.1, Table21.cover.2⟩

/-! ### Lemma 1 for a real height -/

theorem lineBoard_mass_real (w : ℕ) (r : ℕ → ENNReal) (B : ℝ) {S : Set Plane} (meas : MeasurableSet S) :
    lineBoard w r B S ≤ (∑ k ∈ Finset.range (60*w+1), r k) * ENNReal.ofReal B := by
  rw [lineBoard_apply w r _ meas, Finset.sum_mul]
  refine Finset.sum_le_sum fun k _ => mul_le_mul_of_nonneg_left ?_ bot_le
  calc
    _ ≤ (volume : Measure ℝ) (Icc (0:ℝ) B) := measure_mono inter_subset_right
    _ = ENNReal.ofReal B := by rw [Real.volume_Icc, sub_zero]

/-- `line_bound` for a real height `B`. -/
theorem line_bound_real {w n : ℕ} {r : ℕ → ENNReal} (cover : LineCover w r) {A B : ℝ} (small : A < w)
    (packed : RectPackable n A B) : (n : ENNReal) ≤ (∑ k ∈ Finset.range (60*w+1), r k) * ENNReal.ofReal B := by
  obtain ⟨s, inside, apart⟩ := packed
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
  have fits (i : Fin n) : (slide (s i) δ 0).closedSet ⊆ rect ![(w:ℝ), B] := by
    intro p mem
    have bounds : (0 ≤ p 0 - δ ∧ p 0 - δ ≤ A) ∧ (0 ≤ p 1 - 0 ∧ p 1 - 0 ≤ B) :=
      rect_bounds (inside i ((slide_closed (s i) δ 0 p).mp mem))
    exact mem_rect_pair (by linarith [bounds.1.1]) (by linarith [bounds.1.2]) (by linarith [bounds.2.1])
      (by linarith [bounds.2.2])
  have null (i j : Fin n) (ne : i ≠ j) :
      lineBoard w r B ((slide (s i) δ 0).closedSet ∩ (slide (s j) δ 0).closedSet) = 0 :=
    line_contact w r B (off i) (Set.disjoint_left.mpr fun p here there =>
      Set.disjoint_left.mp (apart i j ne) ((slide_open (s i) δ 0 p).mp here) ((slide_open (s j) δ 0 p).mp there))
  have meas : MeasurableSet (⋃ i ∈ (Finset.univ : Finset (Fin n)), (slide (s i) δ 0).closedSet) :=
    Finset.measurableSet_biUnion _ fun i _ => measurable_tile _
  calc
    (n : ENNReal) = ∑ _i : Fin n, (1 : ENNReal) := by simp
    _ ≤ ∑ i : Fin n, lineBoard w r B (slide (s i) δ 0).closedSet :=
      Finset.sum_le_sum fun i _ => lineBoard_cover cover B _ (fits i)
    _ = lineBoard w r B (⋃ i ∈ (Finset.univ : Finset (Fin n)), (slide (s i) δ 0).closedSet) :=
      (measure_biUnion_finset₀ (s := Finset.univ) (f := fun i : Fin n => (slide (s i) δ 0).closedSet)
        (fun i _ j _ ne => null i j ne) (fun i _ => (measurable_tile _).nullMeasurableSet)).symm
    _ ≤ (∑ k ∈ Finset.range (60*w+1), r k) * ENNReal.ofReal B := lineBoard_mass_real w r B meas

/-! ### No hypothesis: strips of width below 21 -/

/-- **How many unit squares fit in a strip.** Let `2 ≤ w ≤ 21`, `A < w`, `B ≥ 0` real. If `n` unit squares with pairwise
disjoint interiors, any rotations, lie in `[0, A] × [0, B]`, then `n ≤ (lineTotal w / 10^7) B`. -/
theorem strip_count {w n : ℕ} (low : 2 ≤ w) (high : w ≤ 21) {A B : ℝ} (tall : 0 ≤ B) (small : A < w)
    (packed : RectPackable n A B) : (n:ℝ) * 10000000 ≤ (lineTotal w : ℝ) * B := by
  obtain ⟨r, cover, total⟩ := strip_table low high
  have bound := line_bound_real cover small packed
  have scaled : ENNReal.ofReal ((n:ℝ) * 10000000) ≤ ENNReal.ofReal ((lineTotal w : ℝ) * B) := by
    have e0 : ENNReal.ofReal (10000000:ℝ) = ((10000000 : ℕ) : ENNReal) := by
      have cast : ((10000000 : ℕ) : ℝ) = 10000000 := by norm_num
      rw [← cast]
      exact ENNReal.ofReal_natCast _
    have e1 : ENNReal.ofReal ((n:ℝ) * 10000000) = (n:ENNReal) * ((10000000 : ℕ) : ENNReal) := by
      rw [ENNReal.ofReal_mul (Nat.cast_nonneg n), ENNReal.ofReal_natCast n, e0]
    have e2 : ENNReal.ofReal ((lineTotal w : ℝ) * B) = ((lineTotal w : ℕ) : ENNReal) * ENNReal.ofReal B := by
      rw [ENNReal.ofReal_mul (Nat.cast_nonneg _), ENNReal.ofReal_natCast]
    rw [e1, e2]
    calc (n:ENNReal) * ((10000000 : ℕ) : ENNReal)
        ≤ (∑ k ∈ Finset.range (60*w+1), r k) * ENNReal.ofReal B * ((10000000 : ℕ) : ENNReal) := mul_le_mul_of_nonneg_right bound bot_le
      _ = (∑ k ∈ Finset.range (60*w+1), r k) * ((10000000 : ℕ) : ENNReal) * ENNReal.ofReal B := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_right total bot_le
  exact (ENNReal.ofReal_le_ofReal_iff (mul_nonneg (Nat.cast_nonneg _) tall)).mp scaled

/-- One side full, any deficit `d` below the saving of the lines. -/
theorem narrow_full {a b d : ℕ} (low : 2 ≤ a) (high : a ≤ 21) (gain : lineTotal a * b < (a*b-d) * 10000000) {A : ℝ}
    (packed : RectPackable (a*b-d) A b) : (a:ℝ) ≤ A := by
  by_contra less
  have count := strip_count low high (Nat.cast_nonneg b) (not_le.mp less) packed
  have back : (a*b-d) * 10000000 ≤ lineTotal a * b := by exact_mod_cast count
  omega

/-- **`a b - 7` unit squares in height `b ≥ 75` need the whole width `a`, for `2 ≤ a ≤ 21`.** -/
theorem narrow_seven {a b : ℕ} (low : 2 ≤ a) (high : a ≤ 21) (tall : 75 ≤ b) {A : ℝ} (packed : RectPackable (a*b-7) A b) :
    (a:ℝ) ≤ A := by
  refine narrow_full low high ?_ packed
  clear packed
  interval_cases a <;> first | (simp only [lineTotal]; omega) | (norm_num [lineTotal]; omega) | (unfold lineTotal; omega)

/-- The same for the widths up to 6 from the height 22 on. -/
theorem narrow_six {a b : ℕ} (low : 2 ≤ a) (high : a ≤ 6) (tall : 22 ≤ b) {A : ℝ} (packed : RectPackable (a*b-7) A b) :
    (a:ℝ) ≤ A := by
  refine narrow_full low (by omega) ?_ packed
  clear packed
  interval_cases a <;> first | (simp only [lineTotal]; omega) | (norm_num [lineTotal]; omega) | (unfold lineTotal; omega)

/-! ### From the cover of side 23 alone: `a, b ≥ 75` -/

/-- **One side full** for `b ≥ 75`, `a ≥ 21`, from the cover of side 23 alone. -/
theorem one_side_full_75 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23)) {a b : ℕ}
    (wide : 21 ≤ a) (tall : 75 ≤ b) {A : ℝ} (packed : RectPackable (a*b-7) A b) : (a:ℝ) ≤ A :=
  one_side_full_21 cover (r := rates 2 (30*21) 10000000 Table21.T) Table21.cover.1 Table21.cover.2 wide tall packed

/-- **The whole rectangle** for `a, b ≥ 75`, from the cover of side 23 alone. -/
theorem whole_rectangle_75 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23)) {a b : ℕ}
    (wide : 75 ≤ a) (tall : 75 ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b) (packed : RectPackable (a*b-7) A B) :
    A = a ∧ B = b :=
  whole_rectangle_21 cover (r := rates 2 (30*21) 10000000 Table21.T) Table21.cover.1 Table21.cover.2 wide tall inA inB packed


/-! ### With the mended cover of width 21: `b ≥ 71`, every `a` -/

/-- The nineteen line covers as one family. -/
theorem all_tables : ∃ r : ℕ → ℕ → ENNReal, (∀ w, 2 ≤ w → w ≤ 20 → LineCover w (r w)) ∧ ∀ w, 2 ≤ w → w ≤ 20 →
    (∑ k ∈ Finset.range (60*w+1), r w k) * ((10000000 : ℕ) : ENNReal) ≤ (stripTotal w : ENNReal) := by
  have each : ∀ w : ℕ, ∃ r : ℕ → ENNReal, 2 ≤ w → w ≤ 20 → LineCover w r ∧
      (∑ k ∈ Finset.range (60*w+1), r k) * ((10000000 : ℕ) : ENNReal) ≤ (stripTotal w : ENNReal) := by
    intro w
    by_cases range : 2 ≤ w ∧ w ≤ 20
    · obtain ⟨r, cover, total⟩ := strip_table range.1 (range.2.trans (by norm_num))
      have same : lineTotal w = stripTotal w := by
        obtain ⟨low, high⟩ := range
        clear cover total
        interval_cases w <;> rfl
      rw [same] at total
      exact ⟨r, fun _ _ => ⟨cover, total⟩⟩
    · exact ⟨fun _ => 0, fun low high => absurd ⟨low, high⟩ range⟩
  choose r spec using each
  exact ⟨r, fun w low high => (spec w low high).1, fun w low high => (spec w low high).2⟩

/-- **One side full** for `b ≥ 71` and every `a ≥ 1`, from the covers of `[0, 23]²` and `[0, 21] × [0, 23]`. -/
theorem one_side_full_71 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23)) {a b : ℕ} (pos : 1 ≤ a) (tall : 71 ≤ b) {A : ℝ}
    (packed : RectPackable (a*b-7) A b) : (a:ℝ) ≤ A := by
  obtain ⟨r, lines, totals⟩ := all_tables
  exact one_side_full cover strip r lines totals pos tall packed

/-- **The whole rectangle** for `a, b ≥ 71`, from the same two covers. -/
theorem whole_rectangle_71 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23)) {a b : ℕ} (wide : 71 ≤ a) (tall : 71 ≤ b) {A B : ℝ} (inA : A ≤ a)
    (inB : B ≤ b) (packed : RectPackable (a*b-7) A B) : A = a ∧ B = b := by
  obtain ⟨r, lines, totals⟩ := all_tables
  exact whole_rectangle cover strip r lines totals wide tall inA inB packed

#print axioms strip_table
#print axioms strip_count
#print axioms narrow_full
#print axioms narrow_seven
#print axioms narrow_six
#print axioms one_side_full_75
#print axioms whole_rectangle_75
#print axioms one_side_full_71
#print axioms whole_rectangle_71

end SqPack.O1
