import SqPack.O1.WholeRectangleStrips

set_option linter.style.longLine false
set_option linter.style.whitespace false

/-!
# The whole rectangle for all `a, b ≥ 22`, from one table a width at the height 22

`WholeRectangleStrips` has the statement for any height from 22 on for which the tables of the widths 7 to 20 exist.  Here is the case
`height = 22`, in which nothing is left out between the family's least side 22 and the strong form.

* `one_side_full_22` : `b ≥ 22`, `a ≥ 1`: `a b - 7` unit squares in `[0, A] × [0, b]` force `a ≤ A`;
* `least_width_22` : the same with the grid: `a` is the least width of a rectangle of height `b` that holds `a b - 7` unit squares;
* `count_22` : a rectangle of height `b` and width below `a` holds at most `a b - 8` unit squares;
* `whole_rectangle_22` : `a, b ≥ 22`, `A ≤ a`, `B ≤ b`: `a b - 7` unit squares in `[0, A] × [0, B]` force `A = a` and `B = b`.

The hypotheses are those of `one_side_full_from`: the cover of side 23, the mended cover of `[0, 21] × [0, 23]`, and one table a width.
The tables are checked outside Lean, `work/opus/r7/HEIGHT22.md`.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42

/-- **One side full from the height 22 on.** -/
theorem one_side_full_22 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23)) {a b : ℕ}
    (tables : ∀ w : ℕ, 7 ≤ w → w ≤ 20 → w ≤ a → ∃ μ : Measure Plane, StripTable w 22 μ)
    (pos : 1 ≤ a) (tall : 22 ≤ b) {A : ℝ} (packed : RectPackable (a*b-7) A b) : (a:ℝ) ≤ A :=
  one_side_full_from cover strip le_rfl tables pos tall packed

/-- **The least width for the height `b ≥ 22` is exactly `a`.** The packing at width `a` is the grid. -/
theorem least_width_22 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23)) {a b : ℕ}
    (tables : ∀ w : ℕ, 7 ≤ w → w ≤ 20 → w ≤ a → ∃ μ : Measure Plane, StripTable w 22 μ)
    (pos : 1 ≤ a) (tall : 22 ≤ b) : IsLeast {A : ℝ | RectPackable (a*b-7) A b} (a:ℝ) :=
  ⟨rectPackable_grid (Nat.sub_le (a*b) 7), fun _ packed => one_side_full_22 cover strip tables pos tall packed⟩

/-- The same as a count: height `b ≥ 22` and width below `a` leave room for at most `a b - 8` unit squares. -/
theorem count_22 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23)) {a b : ℕ}
    (tables : ∀ w : ℕ, 7 ≤ w → w ≤ 20 → w ≤ a → ∃ μ : Measure Plane, StripTable w 22 μ)
    (pos : 1 ≤ a) (tall : 22 ≤ b) {A : ℝ} (narrow : A < a) {n : ℕ} (packed : RectPackable n A b) : n + 8 ≤ a*b := by
  by_contra many
  have enough : a*b-7 ≤ n := by omega
  exact absurd narrow (not_lt.mpr (one_side_full_22 cover strip tables pos tall (RectPackable.of_le enough packed)))

/-- **The whole rectangle for all `a, b ≥ 22`.** -/
theorem whole_rectangle_22 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23))
    (tables : ∀ w : ℕ, 7 ≤ w → w ≤ 20 → ∃ μ : Measure Plane, StripTable w 22 μ)
    {a b : ℕ} (wide : 22 ≤ a) (tall : 22 ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b)
    (packed : RectPackable (a*b-7) A B) : A = a ∧ B = b :=
  whole_rectangle_from cover strip le_rfl tables wide tall inA inB packed

#print axioms one_side_full_22
#print axioms least_width_22
#print axioms count_22
#print axioms whole_rectangle_22

end SqPack.O1
