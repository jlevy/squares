import SqPack.Draft.R51RootPlan
import SqPack.O1.RectDeficit

set_option linter.style.longLine false

/-!
# The two-parameter theorem from the two open inputs of the team's Lean route

`Atlas51.deficit_of_sections` derives `IsOptimal (k^2 - 7) k`, `k ≥ 22`, from two hypotheses: `Atlas51.Near` (the small
angles, `tan (θ/2) ≤ 1/32`) and `Atlas51.PositiveRoots` (the hundred bands of larger angles). It passes through
`Atlas51.cover : IsMeasureCover 23 board`, which is the only hypothesis of `rect_deficit_of_cover`. So the SAME two
hypotheses give the theorem for all rectangles: nothing has to be added to that route for it.

Neither hypothesis is proved here.
-/

open MeasureTheory

noncomputable section

namespace SqPack.O1

/-- `a b - 7` unit squares in `[0, A] × [0, B]` force `a ≤ A` or `b ≤ B`, for `a, b ≥ 22`, from `Near` and
`PositiveRoots`. -/
theorem rect_deficit_of_sections (near : Atlas51.Near) (roots : Atlas51.PositiveRoots) {a b : ℕ} (wide : 22 ≤ a)
    (high : 22 ≤ b) {A B : ℝ} (packed : RectPackable (a * b - 7) A B) : (a : ℝ) ≤ A ∨ (b : ℝ) ≤ B :=
  rect_deficit_of_cover (Atlas51.cover near roots) wide high packed

/-- A rectangle narrower than `a` and lower than `b` holds at most `a b - 8` unit squares, from the same two inputs. -/
theorem rect_count_of_sections (near : Atlas51.Near) (roots : Atlas51.PositiveRoots) {a b : ℕ} (wide : 22 ≤ a)
    (high : 22 ≤ b) {A B : ℝ} (narrow : A < a) (low : B < b) {n : ℕ} (packed : RectPackable n A B) : n + 8 ≤ a * b :=
  rect_count_of_cover (Atlas51.cover near roots) wide high narrow low packed

/-- The least `t` for which `a b - 7` unit squares fit in `[0, t a] × [0, t b]` is `1`, from the same two inputs. -/
theorem rect_isLeast_of_sections (near : Atlas51.Near) (roots : Atlas51.PositiveRoots) {a b : ℕ} (wide : 22 ≤ a)
    (high : 22 ≤ b) : IsLeast {t : ℝ | RectPackable (a * b - 7) (t * a) (t * b)} 1 :=
  rect_isLeast_of_cover (Atlas51.cover near roots) wide high

#print axioms rect_deficit_of_sections
#print axioms rect_count_of_sections
#print axioms rect_isLeast_of_sections

end SqPack.O1
