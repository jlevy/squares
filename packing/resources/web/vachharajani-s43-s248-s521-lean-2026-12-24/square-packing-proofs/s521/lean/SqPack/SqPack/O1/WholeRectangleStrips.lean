import SqPack.O1.Stretch
import SqPack.O1.WholeRectangleKernel

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# The whole rectangle for `a, b ≥ height`, from one table a width

`WholeRectangleKernel` has the strong form from the height 71 on: vertical lines alone cannot reach lower.  Here the widths 7 to 20
use tables with end masses instead (`StripTable`, one table and one reference height a width; `Stretch.lean` carries it to every
greater height).  The widths 2 to 6 keep their vertical lines, checked in the kernel, light from the height 22 on.

* `one_side_full_from` : for every `height ≥ 22`, `b ≥ height`, `a ≥ 1`: `a b - 7` unit squares in `[0, A] × [0, b]` force `a ≤ A`;
  it asks for the tables of the widths up to `a` only, so a small `a` may start at a smaller height;
* `whole_rectangle_from` : for `a, b ≥ height`, `A ≤ a`, `B ≤ b`: `a b - 7` unit squares in `[0, A] × [0, B]` force `A = a`, `B = b`.

The hypotheses: the cover of side 23 (the published family's), the mended cover of `[0, 21] × [0, 23]`, and for each width 7 to 20 a
`StripTable w height μ`.  The last ones are checked outside Lean, `work/opus/r6/STRIPS.md`, which names the heights.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42

/-- Lines whose weights sum to at most `lineTotal w / 10^7` weigh less than `w b - 7` where the number says so. -/
theorem light_of_lines {w b : ℕ} (gain : lineTotal w * b < (w*b-7) * 10000000) {total : ENNReal}
    (bound : total * ((10000000 : ℕ) : ENNReal) ≤ ((lineTotal w : ℕ) : ENNReal)) :
    total * (b:ENNReal) < ((w*b-7 : ℕ) : ENNReal) := by
  by_contra heavy
  have least : ((w*b-7 : ℕ) : ENNReal) ≤ total * b := not_lt.mp heavy
  have scaled : (((w*b-7)*10000000 : ℕ) : ENNReal) ≤ ((lineTotal w * b : ℕ) : ENNReal) := by
    rw [Nat.cast_mul, Nat.cast_mul]
    calc
      _ ≤ total * b * ((10000000 : ℕ) : ENNReal) := mul_le_mul_of_nonneg_right least bot_le
      _ = total * ((10000000 : ℕ) : ENNReal) * b := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_right bound bot_le
  have count : (w*b-7)*10000000 ≤ lineTotal w * b := by exact_mod_cast scaled
  omega

/-- The widths 2 to 6: vertical lines, checked in the kernel, from the height 22 on. -/
theorem line_board {w b : ℕ} (low : 2 ≤ w) (high : w ≤ 6) (tall : 22 ≤ b) : ∃ μ : Measure Plane, OnRails μ ∧
    IsRectCover ![(w:ℝ), (b:ℝ)] μ ∧ μ (rect ![(w:ℝ), (b:ℝ)]) < ((w*b-7 : ℕ) : ENNReal) := by
  obtain ⟨r, lines, total⟩ := strip_table low (high.trans (by norm_num))
  have gain : lineTotal w * b < (w*b-7) * 10000000 := by
    clear lines total
    interval_cases w <;> first | (simp only [lineTotal]; omega) | (norm_num [lineTotal]; omega) | (unfold lineTotal; omega)
  exact ⟨lineBoard w r b, onRails_of_slant fun S slant => lineBoard_null w r b slant, lineBoard_cover lines b,
    (lineBoard_mass w r b (rect_measurable _)).trans_lt (light_of_lines gain total)⟩

/-- **One side full, from any height on that the tables allow.** Only the widths `w ≤ a` need a table. -/
theorem one_side_full_from (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23)) {height a b : ℕ} (least : 22 ≤ height)
    (tables : ∀ w : ℕ, 7 ≤ w → w ≤ 20 → w ≤ a → ∃ μ : Measure Plane, StripTable w height μ)
    (pos : 1 ≤ a) (tall : height ≤ b) {A : ℝ} (packed : RectPackable (a*b-7) A b) : (a:ℝ) ≤ A := by
  refine strong_of_boards pos (by omega) (fun w low inside => ?_) packed
  rcases Nat.lt_or_ge w 7 with small | middle
  · exact line_board low (by omega) (least.trans tall)
  rcases Nat.lt_or_ge w 21 with narrow | large
  · obtain ⟨μ, table⟩ := tables w middle (by omega) inside
    exact table.boards ((by omega : 7 ≤ 7 * height).trans (Nat.mul_le_mul_right height middle)) tall
  rcases Nat.eq_or_lt_of_le large with rfl | wider
  · exact mended_board strip (least.trans tall)
  · exact family_board cover (by omega) (least.trans tall)

/-- **The whole rectangle, from any height on that the tables allow.** -/
theorem whole_rectangle_from (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23)) {height : ℕ} (least : 22 ≤ height)
    (tables : ∀ w : ℕ, 7 ≤ w → w ≤ 20 → ∃ μ : Measure Plane, StripTable w height μ)
    {a b : ℕ} (wide : height ≤ a) (tall : height ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b)
    (packed : RectPackable (a*b-7) A B) : A = a ∧ B = b := by
  have first := one_side_full_from cover strip least (fun w low high _ => tables w low high) (by omega) tall (packed.mono le_rfl inB)
  have turned : RectPackable (b*a-7) B A := by
    rw [Nat.mul_comm b a]
    exact packed.swap
  have second := one_side_full_from cover strip least (fun w low high _ => tables w low high) (by omega) wide (turned.mono le_rfl inA)
  exact ⟨le_antisymm inA first, le_antisymm inB second⟩

/-- **The case `height = 30`**: for `a, b ≥ 30` nothing smaller than the whole `a × b` rectangle holds `a b - 7` unit squares. -/
theorem whole_rectangle_30 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23))
    (tables : ∀ w : ℕ, 7 ≤ w → w ≤ 20 → ∃ μ : Measure Plane, StripTable w 30 μ)
    {a b : ℕ} (wide : 30 ≤ a) (tall : 30 ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b)
    (packed : RectPackable (a*b-7) A B) : A = a ∧ B = b :=
  whole_rectangle_from cover strip (by norm_num) tables wide tall inA inB packed

/-- **The case `height = 26`.** -/
theorem whole_rectangle_26 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23))
    (tables : ∀ w : ℕ, 7 ≤ w → w ≤ 20 → ∃ μ : Measure Plane, StripTable w 26 μ)
    {a b : ℕ} (wide : 26 ≤ a) (tall : 26 ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b)
    (packed : RectPackable (a*b-7) A B) : A = a ∧ B = b :=
  whole_rectangle_from cover strip (by norm_num) tables wide tall inA inB packed

#print axioms whole_rectangle_26
#print axioms light_of_lines
#print axioms line_board
#print axioms one_side_full_from
#print axioms whole_rectangle_from
#print axioms whole_rectangle_30

end SqPack.O1
