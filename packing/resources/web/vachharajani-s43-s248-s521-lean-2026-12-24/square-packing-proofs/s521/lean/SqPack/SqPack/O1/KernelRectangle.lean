import SqPack.O1.WholeRectangleRoute
import SqPack.Draft.R54BandFold

set_option linter.style.longLine false

/-!
# The rectangle theorems from the kernel route to the family `k² - 7`

`Atlas51.Near` (the turns up to `1/32`) and the hundred statements `Fold54.Band idx` (the larger turns) are what the kernel route to the family
`IsOptimal (k ^ 2 - 7) k` proves: `NearQ.near_natural` and `BandF.bands` of team 5's Opus seat, both by `decide +kernel`.  From these two, and from
nothing else, this module derives the statements about rectangles.  So the same kernel run that ends in the family also gives them, on the three
standard axioms:

* `deficit_of_bands` : `a, b ≥ 22`: `a b - 7` unit squares in `[0, A] × [0, B]` force `a ≤ A` or `b ≤ B`;
* `count_of_bands` : `A < a`, `B < b` leave room for at most `a b - 8` unit squares;
* `one_side_of_bands` : `a ≥ 2`, `b ≥ 75`: `a b - 7` unit squares in `[0, A] × [0, b]` force `a ≤ A`;
* `whole_of_bands` : `a, b ≥ 75`, `A ≤ a`, `B ≤ b`: they force `A = a` and `B = b`.

"Packed" means pairwise disjoint interiors, any rotations.  The two hypotheses are not proved here.
-/

namespace SqPack.O1

/-- `a, b ≥ 22`: `a b - 7` unit squares do not fit in a rectangle that is both narrower than `a` and lower than `b`. -/
theorem deficit_of_bands (near : Atlas51.Near) (bands : ∀ idx, idx < 100 → Fold54.Band idx) {a b : ℕ} (wide : 22 ≤ a) (high : 22 ≤ b)
    {A B : ℝ} (packed : RectPackable (a * b - 7) A B) : (a : ℝ) ≤ A ∨ (b : ℝ) ≤ B :=
  rect_deficit_of_sections near (Fold54.positive_of_bands bands) wide high packed

/-- The same as a count. -/
theorem count_of_bands (near : Atlas51.Near) (bands : ∀ idx, idx < 100 → Fold54.Band idx) {a b : ℕ} (wide : 22 ≤ a) (high : 22 ≤ b)
    {A B : ℝ} (narrow : A < a) (low : B < b) {n : ℕ} (packed : RectPackable n A B) : n + 8 ≤ a * b :=
  rect_count_of_sections near (Fold54.positive_of_bands bands) wide high narrow low packed

/-- One side full, `b ≥ 75`, every `a ≥ 2`.  Up to `a = 21` the vertical lines of `WholeRectangleKernel` suffice, without the two inputs. -/
theorem one_side_of_bands (near : Atlas51.Near) (bands : ∀ idx, idx < 100 → Fold54.Band idx) {a b : ℕ} (two : 2 ≤ a) (tall : 75 ≤ b)
    {A : ℝ} (packed : RectPackable (a * b - 7) A b) : (a : ℝ) ≤ A := by
  rcases le_total 21 a with wide | slim
  · exact one_side_full_of_sections near (Fold54.positive_of_bands bands) wide tall packed
  · exact narrow_seven two slim tall packed

/-- The whole rectangle for `a, b ≥ 75`. -/
theorem whole_of_bands (near : Atlas51.Near) (bands : ∀ idx, idx < 100 → Fold54.Band idx) {a b : ℕ} (wide : 75 ≤ a) (tall : 75 ≤ b)
    {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b) (packed : RectPackable (a * b - 7) A B) : A = a ∧ B = b :=
  whole_rectangle_of_sections near (Fold54.positive_of_bands bands) wide tall inA inB packed

#print axioms deficit_of_bands
#print axioms count_of_bands
#print axioms one_side_of_bands
#print axioms whole_of_bands

end SqPack.O1
