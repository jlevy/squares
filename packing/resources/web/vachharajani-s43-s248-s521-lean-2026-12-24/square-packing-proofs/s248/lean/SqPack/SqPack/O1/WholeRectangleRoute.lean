import SqPack.O1.WholeRectangleKernel
import SqPack.O1.RectSections

set_option linter.style.longLine false

/-!
# The whole rectangle from the two open inputs of the team's Lean route

`Atlas51.Near` and `Atlas51.PositiveRoots` give the cover of side 23 (`Atlas51.cover`), which is the only hypothesis of
`whole_rectangle_75`.  Neither is proved here: when the route closes them, this theorem has no hypothesis left.
-/

namespace SqPack.O1

/-- For `a, b ≥ 75`, `A ≤ a`, `B ≤ b`: `a b - 7` unit squares in `[0, A] × [0, B]` force `A = a` and `B = b`. -/
theorem whole_rectangle_of_sections (near : Atlas51.Near) (roots : Atlas51.PositiveRoots) {a b : ℕ} (wide : 75 ≤ a)
    (tall : 75 ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b) (packed : RectPackable (a*b-7) A B) : A = a ∧ B = b :=
  whole_rectangle_75 (Atlas51.cover near roots) wide tall inA inB packed

/-- One side full, `b ≥ 75`, `a ≥ 21`, from the same two inputs. -/
theorem one_side_full_of_sections (near : Atlas51.Near) (roots : Atlas51.PositiveRoots) {a b : ℕ} (wide : 21 ≤ a)
    (tall : 75 ≤ b) {A : ℝ} (packed : RectPackable (a*b-7) A b) : (a:ℝ) ≤ A :=
  one_side_full_75 (Atlas51.cover near roots) wide tall packed

#print axioms whole_rectangle_of_sections
#print axioms one_side_full_of_sections

end SqPack.O1
