import SqPack.O1.DeficitFamily

/-!
# From light boards to whole rectangles, for any number `d` of missing squares

`LightBoard w b d` (`DeficitOne`) : a cover of `[0, w] × [0, b]` that is lighter than `w b - d`.

* `whole_of_light_boards` : let `d < m`, `2 ≤ m`.  If every rectangle `w × b` with `2 ≤ w ≤ b`, `m ≤ b` has light boards in both orders of the axes, then for all
  `a, b ≥ m` the `a b - d` unit squares inside the `a × b` rectangle need the whole of it.  `d < m` cannot be left out (`strip_leaves_room`);
* `lines_both` : straight lines are such a pair as soon as `lightTotal w * b < (w b - d) 10^7`, `2 ≤ w ≤ 21`;
* `rect_sub_three_whole_of_boards` : `d = 3`, `m = 4`: what lines and the family's table do not pay is a finite list, `3 ≤ w ≤ 21`, `w ≤ b ≤ 31`.
-/

set_option linter.style.longLine false

namespace SqPack.O1

/-- **Whole rectangles from light boards.** -/
theorem whole_of_light_boards {d m : ℕ} (two : 2 ≤ m) (few : d < m) (boards : ∀ w b : ℕ, 2 ≤ w → w ≤ b → m ≤ b → LightBoard w b d ∧ LightBoard b w d)
    {a b : ℕ} (wide : m ≤ a) (tall : m ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b) (packed : RectPackable (a*b-d) A B) : A = a ∧ B = b := by
  have width : ∀ {a b : ℕ}, m ≤ a → m ≤ b → ∀ {A : ℝ}, RectPackable (a*b-d) A b → (a:ℝ) ≤ A := by
    intro a b wide tall A packed
    refine width_of_boards (by omega) (by omega) (fun w low high => ?_) packed
    rcases Nat.le_total w b with order | order
    · exact (boards w b low order tall).1
    · exact (boards b w (by omega) order (by omega)).2
  exact whole_of_width (fun one => width wide tall one) (fun one => width tall wide (by rw [Nat.mul_comm b a]; exact one)) inA inB packed

/-- Straight lines, in both orders of the axes. -/
theorem lines_both {w b d : ℕ} (low : 2 ≤ w) (high : w ≤ 21) (gain : lightTotal w * b < (w*b-d) * 10000000) : LightBoard w b d ∧ LightBoard b w d :=
  ⟨board_by_width low high gain, board_by_height low high (by rw [Nat.mul_comm b w]; exact gain)⟩

/-- The rectangles `w × b` that are left for `d = 3`: from the height 32 on, and for `w = 2`, the lines are light enough. -/
theorem three_left {w b : ℕ} (low : 2 ≤ w) (high : w ≤ 21) (tall : 4 ≤ b) (heavy : ¬ lightTotal w * b < (w*b-3) * 10000000) : 3 ≤ w ∧ b ≤ 31 := by
  interval_cases w <;> simp only [lightTotal, lineTotal] at heavy <;> omega

/-- **`a b - 3` unit squares inside the `a × b` rectangle need the whole of it**, all `a, b ≥ 4`, from the cover of side 23 and light boards for the finitely
many rectangles that the lines do not pay. -/
theorem rect_sub_three_whole_of_boards (near : Atlas51.Near) (bands : ∀ idx, idx < 100 → Fold54.Band idx)
    (tables : ∀ w b : ℕ, 3 ≤ w → w ≤ 21 → w ≤ b → 4 ≤ b → b ≤ 31 → ¬ lightTotal w * b < (w*b-3) * 10000000 → LightBoard w b 3 ∧ LightBoard b w 3)
    {a b : ℕ} (wide : 4 ≤ a) (tall : 4 ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b) (packed : RectPackable (a*b-3) A B) : A = a ∧ B = b := by
  refine whole_of_light_boards (m := 4) (by norm_num) (by norm_num) (fun w b low order high => ?_) wide tall inA inB packed
  have cover := Atlas51.cover near (Fold54.positive_of_bands bands)
  by_cases small : w ≤ 21
  · by_cases gain : lightTotal w * b < (w*b-3) * 10000000
    · exact lines_both low small gain
    · obtain ⟨three, last⟩ := three_left low small high gain
      exact tables w b three small order high last gain
  · exact ⟨(seven_board cover (by omega) (by omega)).less (by norm_num), (seven_board cover (by omega) (by omega)).less (by norm_num)⟩

#print axioms whole_of_light_boards
#print axioms lines_both
#print axioms three_left
#print axioms rect_sub_three_whole_of_boards

end SqPack.O1
