import SqPack.O1.DeficitOne
import SqPack.O1.KernelRectangle

/-!
# `a b - 2` and `a b - 1` unit squares, for ALL sides

Two hypotheses, the same as in `KernelRectangle`: `Atlas51.Near` and the hundred turn bands `Fold54.Band idx`.  Both are theorems of the family's kernel
proof (release v1.5.0: `T5.Opus.NearQ.near_natural` and `T5.Opus.BandF.bands`).  They enter only where both sides are at least 22; the theorems with
`small` in their name (`DeficitTwo`, `DeficitOne`) do not need them.

* `rect_sub_two_of_bands`   : `a, b ≥ 2`, a rectangle narrower than `a` AND lower than `b`: no `a b - 2` unit squares.
  This is Theorem 1 of Nagamochi, "Packing Unit Squares in a Rectangle" (EJC 12 (2005) #R37), for whole numbers `a`, `b`;
* `rect_count_two_of_bands` : the same as a count, at most `a b - 3`;
* `rect_sub_one_whole_of_bands` : `a, b ≥ 2`: `a b - 1` unit squares inside the `a × b` rectangle need the whole of it;
* `rect_sub_two_whole_of_bands` : `a, b ≥ 3`: the same for `a b - 2`, if the squares `3 × 3` to `21 × 21` have a cover lighter than `k k - 2`;
* `strip_leaves_room` : why the sides must be greater than the number of missing squares.
-/

set_option linter.style.longLine false

namespace SqPack.O1

/-- **No `a b - 2` unit squares fit into a rectangle that is narrower than `a` and lower than `b`**, all whole `a, b ≥ 2`. -/
theorem rect_sub_two_of_bands (near : Atlas51.Near) (bands : ∀ idx, idx < 100 → Fold54.Band idx) {a b : ℕ} (wide : 2 ≤ a) (tall : 2 ≤ b)
    {A B : ℝ} (packed : RectPackable (a*b-2) A B) : (a:ℝ) ≤ A ∨ (b:ℝ) ≤ B :=
  rect_sub_two_of_family (fun one two _ _ seven => deficit_of_bands near bands one two seven) wide tall packed

/-- **At most `a b - 3`**: Theorem 1 of Nagamochi 2005 for whole `a, b ≥ 2`. -/
theorem rect_count_two_of_bands (near : Atlas51.Near) (bands : ∀ idx, idx < 100 → Fold54.Band idx) {a b : ℕ} (wide : 2 ≤ a) (tall : 2 ≤ b)
    {A B : ℝ} (narrow : A < a) (lower : B < b) {n : ℕ} (packed : RectPackable n A B) : n + 3 ≤ a*b := by
  by_contra many
  have enough : a*b-2 ≤ n := by omega
  rcases rect_sub_two_of_bands near bands wide tall (RectPackable.of_le enough packed) with full | full
  · exact absurd narrow (not_lt.mpr full)
  · exact absurd lower (not_lt.mpr full)

/-- **`a b - 1` unit squares of height `b` need the width `a`**, all `a ≥ 1`, `b ≥ 2`. -/
theorem rect_sub_one_width_of_bands (near : Atlas51.Near) (bands : ∀ idx, idx < 100 → Fold54.Band idx) {a b : ℕ} (pos : 1 ≤ a) (tall : 2 ≤ b)
    {A : ℝ} (packed : RectPackable (a*b-1) A b) : (a:ℝ) ≤ A :=
  rect_sub_one_width (Atlas51.cover near (Fold54.positive_of_bands bands)) pos tall packed

/-- **`a b - 1` unit squares inside the `a × b` rectangle need the whole of it**, all `a, b ≥ 2`. -/
theorem rect_sub_one_whole_of_bands (near : Atlas51.Near) (bands : ∀ idx, idx < 100 → Fold54.Band idx) {a b : ℕ} (wide : 2 ≤ a) (tall : 2 ≤ b)
    {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b) (packed : RectPackable (a*b-1) A B) : A = a ∧ B = b :=
  rect_sub_one_whole (Atlas51.cover near (Fold54.positive_of_bands bands)) wide tall inA inB packed

/-- **`a b - 2` unit squares inside the `a × b` rectangle need the whole of it**, all `a, b ≥ 3`, from light boards of the squares `3 × 3` to `21 × 21`. -/
theorem rect_sub_two_whole_of_bands (near : Atlas51.Near) (bands : ∀ idx, idx < 100 → Fold54.Band idx)
    (squares : ∀ k : ℕ, 3 ≤ k → k ≤ 21 → LightBoard k k 2) {a b : ℕ} (wide : 3 ≤ a) (tall : 3 ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b)
    (packed : RectPackable (a*b-2) A B) : A = a ∧ B = b :=
  rect_sub_two_whole_of_squares (Atlas51.cover near (Fold54.positive_of_bands bands)) squares wide tall inA inB packed

/-- If at least `a` squares are missing, a whole row can be left out: `a b - d` unit squares, `d ≥ a`, fit into the lower rectangle `a × (b - 1)`.
So `rect_sub_one_whole` needs `a, b ≥ 2` and `rect_sub_two_whole` needs `a, b ≥ 3`. -/
theorem strip_leaves_room {a b d : ℕ} (many : a ≤ d) : RectPackable (a*b-d) a ((b-1 : ℕ) : ℝ) := by
  apply rectPackable_grid
  rw [Nat.mul_sub_one]
  exact Nat.sub_le_sub_left many _

#print axioms rect_sub_two_of_bands
#print axioms rect_count_two_of_bands
#print axioms rect_sub_one_width_of_bands
#print axioms rect_sub_one_whole_of_bands
#print axioms rect_sub_two_whole_of_bands
#print axioms strip_leaves_room

end SqPack.O1
