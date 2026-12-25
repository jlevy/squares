import SqPack.O1.WholeRectangle20

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# The whole rectangle for all `a, b ≥ 19`, from sixteen tables

`WholeRectangle20` goes down to the height 20.  One height more needs tables for the widths 6 to 19 that are light from the height 19 on; the widths
20 and 21 keep their tables, because a rectangle of height 19, 20 or 21 that is wider than it is high is paid by the table of its height with the axes
exchanged.  The widths 2 to 5 are paid by the vertical lines that the kernel has checked, and from 22 on both ways by the family's cover of side 23.

* `light_from_19` : a light cover for every width from 2 on, at every height from 19 on;
* `one_side_full_from_19` : `b ≥ 19`, `a ≥ 1`: `a b - 7` unit squares in `[0, A] × [0, b]` force `a ≤ A`;
* `whole_rectangle_from_19` : `a, b ≥ 19`, `A ≤ a`, `B ≤ b`: `a b - 7` unit squares in `[0, A] × [0, B]` force `A = a` and `B = b`.

The hypotheses are the cover of side 23 and the sixteen tables.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42

/-- The widths 2 to 5: vertical lines, checked in the kernel, from the height 19 on. -/
theorem line_board_19 {w b : ℕ} (low : 2 ≤ w) (high : w ≤ 5) (tall : 19 ≤ b) : HasLightCover w b := by
  obtain ⟨r, lines, total⟩ := strip_table low (high.trans (by norm_num))
  have gain : lineTotal w * b < (w*b-7) * 10000000 := by
    clear lines total
    interval_cases w <;> first | (simp only [lineTotal]; omega) | (norm_num [lineTotal]; omega) | (unfold lineTotal; omega)
  exact ⟨lineBoard w r b, onRails_of_slant fun S slant => lineBoard_null w r b slant, lineBoard_cover lines b,
    (lineBoard_mass w r b (rect_measurable _)).trans_lt (light_of_lines gain total)⟩

/-- A light cover for every width, at every height from 19 on. -/
theorem light_from_19 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (tables : ∀ w : ℕ, 6 ≤ w → w ≤ 19 → ∃ μ : Measure Plane, LowTable w 19 μ) (twenty : ∃ μ : Measure Plane, LowTable 20 20 μ)
    (last : ∃ μ : Measure Plane, LowTable 21 21 μ) {w b : ℕ} (low : 2 ≤ w) (tall : 19 ≤ b) : HasLightCover w b := by
  rcases Nat.lt_or_ge w 6 with small | middle
  · exact line_board_19 low (by omega) tall
  rcases Nat.lt_or_ge w 20 with narrow | from20
  · obtain ⟨μ, table⟩ := tables w middle (by omega)
    exact (table.boards ((by norm_num : 7 ≤ 6 * 19).trans (Nat.mul_le_mul_right 19 middle)) tall).1
  rcases Nat.lt_or_ge b 20 with below20 | above20
  · obtain ⟨μ, table⟩ := tables 19 (by norm_num) le_rfl
    have hb : b = 19 := by omega
    subst hb
    exact (table.boards (by norm_num) (by omega : 19 ≤ w)).2
  rcases Nat.lt_or_ge w 21 with narrow | from21
  · obtain ⟨μ, table⟩ := twenty
    have hw : w = 20 := by omega
    subst hw
    exact (table.boards (by norm_num) above20).1
  rcases Nat.lt_or_ge b 21 with below21 | above21
  · obtain ⟨μ, table⟩ := twenty
    have hb : b = 20 := by omega
    subst hb
    exact (table.boards (by norm_num) from20).2
  obtain ⟨μ, table⟩ := last
  rcases Nat.lt_or_ge b 22 with below22 | above22
  · have hb : b = 21 := by omega
    subst hb
    exact (table.boards (by norm_num) from21).2
  rcases Nat.lt_or_ge w 22 with narrow | from22
  · have hw : w = 21 := by omega
    subst hw
    exact (table.boards (by norm_num) above21).1
  · exact family_board cover from22 above22

/-- **One side full, from the height 19 on.** -/
theorem one_side_full_from_19 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (tables : ∀ w : ℕ, 6 ≤ w → w ≤ 19 → ∃ μ : Measure Plane, LowTable w 19 μ) (twenty : ∃ μ : Measure Plane, LowTable 20 20 μ)
    (last : ∃ μ : Measure Plane, LowTable 21 21 μ) {a b : ℕ} (pos : 1 ≤ a) (tall : 19 ≤ b) {A : ℝ}
    (packed : RectPackable (a*b-7) A b) : (a:ℝ) ≤ A :=
  strong_of_boards pos (by omega) (fun _ low _ => light_from_19 cover tables twenty last low tall) packed

/-- **The whole rectangle, for all `a, b ≥ 19`.** -/
theorem whole_rectangle_from_19 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (tables : ∀ w : ℕ, 6 ≤ w → w ≤ 19 → ∃ μ : Measure Plane, LowTable w 19 μ) (twenty : ∃ μ : Measure Plane, LowTable 20 20 μ)
    (last : ∃ μ : Measure Plane, LowTable 21 21 μ) {a b : ℕ} (wide : 19 ≤ a) (tall : 19 ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b)
    (packed : RectPackable (a*b-7) A B) : A = a ∧ B = b := by
  have first := one_side_full_from_19 cover tables twenty last (by omega) tall (packed.mono le_rfl inB)
  have swapped : RectPackable (b*a-7) B A := by
    rw [Nat.mul_comm b a]
    exact packed.swap
  have second := one_side_full_from_19 cover tables twenty last (by omega) wide (swapped.mono le_rfl inA)
  exact ⟨le_antisymm inA first, le_antisymm inB second⟩

#print axioms line_board_19
#print axioms light_from_19
#print axioms one_side_full_from_19
#print axioms whole_rectangle_from_19

end SqPack.O1
