import SqPack.O1.DeficitTwo
import SqPack.O1.StripGap
import SqPack.O1.GridQuarter

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# One side full: `a b - 1` unit squares for all `a ≥ 1`, `b ≥ 2`, and `a b - 2` for all `a ≥ 1`, `b ≥ 3`

`DeficitTwo` treats rectangles that are narrower than `a` AND lower than `b`.  Here the height `b` is full, so a unit square may touch the floor and the
ceiling.  `StripGap.side_full_of_light` needs, for every width `w = 2 .. a`, a cover of `[0, w] × [0, b]` lighter than `w b - d`.

* `w < b`: vertical lines, with the weights of the width `w`; `b < w`: horizontal lines, with the weights of the width `b` (`levelBoard`);
* `w = b`: the same lines for `d = 1`; for `d = 2` lines are too heavy (they save less than `2 b² / (b² + 1)`), so a cover of the square is a hypothesis;
* both at least 22: the table of side 23, a hypothesis here (`IsMeasureCover 23 ..`).

Results: `rect_sub_one_width_small`, `rect_sub_one_whole_small` (no hypothesis, the smaller side at most 21), `rect_sub_one_width`, `rect_sub_one_whole`
(from the cover of side 23), `rect_sub_two_width_of_square` (`d = 2`, from a light cover of the square `b × b`).
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42

/-! ### Horizontal lines -/

theorem exchange_measurable : Measurable exchange := exchange_preserves.measurable

/-- The lines of the strip of width `b`, laid across the rectangle `[0, w] × [0, b]`. -/
def levelBoard (b : ℕ) (r : ℕ → ENNReal) (w : ℝ) : Measure Plane := (lineBoard b r w).map exchange

theorem levelBoard_apply (b : ℕ) (r : ℕ → ENNReal) (w : ℝ) {S : Set Plane} (meas : MeasurableSet S) :
    levelBoard b r w S = lineBoard b r w (exchange ⁻¹' S) := by
  unfold levelBoard
  rw [Measure.map_apply exchange_measurable meas]

theorem levelBoard_cover {b : ℕ} {r : ℕ → ENNReal} (cover : LineCover b r) (w : ℝ) :
    IsRectCover ![w, (b:ℝ)] (levelBoard b r w) := by
  intro tile fits
  rw [levelBoard_apply b r w (measurable_tile tile), exchange_tile]
  refine lineBoard_cover cover w (mirror tile) fun p mem => ?_
  have source : exchange p ∈ tile.closedSet := by
    rw [← exchange_tile] at mem
    exact mem
  have bounds := fits source
  have first : 0 ≤ p 0 ∧ p 0 ≤ (b:ℝ) := bounds 1
  have second : 0 ≤ p 1 ∧ p 1 ≤ w := bounds 0
  show ∀ axis : Fin 2, 0 ≤ p axis ∧ p axis ≤ (![(b:ℝ), w] : Fin 2 → ℝ) axis
  exact Fin.forall_fin_two.mpr ⟨first, second⟩

theorem levelBoard_mass (b : ℕ) (r : ℕ → ENNReal) (w : ℕ) {S : Set Plane} (meas : MeasurableSet S) :
    levelBoard b r (w:ℝ) S ≤ (∑ k ∈ Finset.range (60*b+1), r k) * (w:ENNReal) := by
  rw [levelBoard_apply b r w meas]
  exact lineBoard_mass b r w (exchange_measurable meas)

theorem levelBoard_rails (b : ℕ) (r : ℕ → ENNReal) (w : ℝ) : OnRails (levelBoard b r w) := by
  have m0 : Measurable fun p : Plane => p 0 := measurable_pi_apply 0
  have m1 : Measurable fun p : Plane => p 1 := measurable_pi_apply 1
  refine ⟨fun c _ => ?_, fun n0 n1 c h0 h1 => ?_⟩
  · have meas : MeasurableSet {p : Plane | p 0 = c} := measurableSet_eq_fun m0 measurable_const
    rw [levelBoard_apply b r w meas]
    exact lineBoard_level b r w c
  · have meas : MeasurableSet {p : Plane | n0 * p 0 + n1 * p 1 = c} :=
      measurableSet_eq_fun ((m0.const_mul n0).add (m1.const_mul n1)) measurable_const
    rw [levelBoard_apply b r w meas]
    refine measure_mono_null (fun p mem => ?_) (lineBoard_null b r w (Slant.tilted n1 n0 c h1 h0))
    have eq : n0 * p 1 + n1 * p 0 = c := mem
    show n1 * p 0 + n0 * p 1 = c
    linarith

/-! ### Light boards -/

/-- A measure that charges no vertical line off the sixtieths and no tilted line, gives every closed unit square in `[0, w] × [0, b]` the mass 1, and
weighs less than `w b - d`. -/
def LightBoard (w b d : ℕ) : Prop := ∃ μ : Measure Plane, OnRails μ ∧ IsRectCover ![(w:ℝ), (b:ℝ)] μ ∧
  μ (rect ![(w:ℝ), (b:ℝ)]) < ((w*b-d : ℕ) : ENNReal)

/-- A light board for a deficit is one for every smaller deficit. -/
theorem LightBoard.less {w b d e : ℕ} (board : LightBoard w b d) (le : e ≤ d) : LightBoard w b e := by
  obtain ⟨μ, rails, cover, light⟩ := board
  have fewer : w*b-d ≤ w*b-e := by omega
  exact ⟨μ, rails, cover, light.trans_le (Nat.cast_le.mpr fewer)⟩

/-- Vertical lines. -/
theorem board_by_width {w b d : ℕ} (low : 2 ≤ w) (high : w ≤ 21) (gain : lightTotal w * b < (w*b-d) * 10000000) : LightBoard w b d := by
  obtain ⟨r, lines, total⟩ := light_table low high
  exact ⟨lineBoard w r b, onRails_of_slant fun S slant => lineBoard_null w r b slant, lineBoard_cover lines b,
    (lineBoard_mass w r b (rect_measurable _)).trans_lt (lines_below gain total)⟩

/-- Horizontal lines. -/
theorem board_by_height {w b d : ℕ} (low : 2 ≤ b) (high : b ≤ 21) (gain : lightTotal b * w < (w*b-d) * 10000000) : LightBoard w b d := by
  obtain ⟨r, lines, total⟩ := light_table low high
  exact ⟨levelBoard b r w, levelBoard_rails b r w, levelBoard_cover lines w,
    (levelBoard_mass b r w (rect_measurable _)).trans_lt (lines_below gain total)⟩

/-- **One side full, from light boards.** -/
theorem width_of_boards {a b d : ℕ} (pos : 1 ≤ a) (few : d < b) (boards : ∀ w : ℕ, 2 ≤ w → w ≤ a → LightBoard w b d)
    {A : ℝ} (packed : RectPackable (a*b-d) A b) : (a:ℝ) ≤ A :=
  side_full_of_light pos few boards packed

/-! ### `d = 1` -/

theorem one_room {w b : ℕ} (low : 2 ≤ w) (high : w ≤ 21) (order : w ≤ b) : lightTotal w * b < (w*b-1) * 10000000 := by
  interval_cases w <;> (simp only [lightTotal, lineTotal]; omega)

/-- The lines are a light board for the deficit 1 as soon as the smaller side is at most 21. -/
theorem one_board {w b : ℕ} (wide : 2 ≤ w) (tall : 2 ≤ b) (small : w ≤ 21 ∨ b ≤ 21) : LightBoard w b 1 := by
  rcases Nat.le_total w b with order | order
  · exact board_by_width wide (by omega) (one_room wide (by omega) order)
  · refine board_by_height tall (by omega) ?_
    have room := one_room tall (by omega) order
    rwa [Nat.mul_comm b w] at room

/-- **`a b - 1` unit squares of height `b` need the width `a`**; the smaller side at most 21; no hypothesis. -/
theorem rect_sub_one_width_small {a b : ℕ} (pos : 1 ≤ a) (tall : 2 ≤ b) (small : a ≤ 21 ∨ b ≤ 21) {A : ℝ}
    (packed : RectPackable (a*b-1) A b) : (a:ℝ) ≤ A :=
  width_of_boards pos (by omega) (fun _ low high => one_board low tall (by omega)) packed

/-- From one side to both. -/
theorem whole_of_width {a b n : ℕ} (width : ∀ {A : ℝ}, RectPackable n A b → (a:ℝ) ≤ A) (height : ∀ {B : ℝ}, RectPackable n B a → (b:ℝ) ≤ B)
    {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b) (packed : RectPackable n A B) : A = a ∧ B = b :=
  ⟨le_antisymm inA (width (packed.mono le_rfl inB)), le_antisymm inB (height (packed.mono inA le_rfl).swap)⟩

/-- **`a b - 1` unit squares inside the `a × b` rectangle need the whole of it**, `a, b ≥ 2`, the smaller side at most 21; no hypothesis. -/
theorem rect_sub_one_whole_small {a b : ℕ} (wide : 2 ≤ a) (tall : 2 ≤ b) (small : a ≤ 21 ∨ b ≤ 21) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b)
    (packed : RectPackable (a*b-1) A B) : A = a ∧ B = b :=
  whole_of_width (fun one => rect_sub_one_width_small (by omega) tall small one)
    (fun one => rect_sub_one_width_small (by omega) wide small.symm (by rw [Nat.mul_comm b a]; exact one)) inA inB packed

/-- The table of side 23 is a light board for the deficit 7, both sides at least 22. -/
theorem seven_board (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23)) {w b : ℕ} (wide : 22 ≤ w) (tall : 22 ≤ b) :
    LightBoard w b 7 := family_board cover wide tall

/-- **`a b - 1` unit squares of height `b` need the width `a`**, all `a ≥ 1`, `b ≥ 2`, from the cover of side 23. -/
theorem rect_sub_one_width (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23)) {a b : ℕ} (pos : 1 ≤ a) (tall : 2 ≤ b)
    {A : ℝ} (packed : RectPackable (a*b-1) A b) : (a:ℝ) ≤ A := by
  refine width_of_boards pos (by omega) (fun w low high => ?_) packed
  by_cases small : w ≤ 21 ∨ b ≤ 21
  · exact one_board low tall small
  · exact (seven_board cover (by omega) (by omega)).less (by norm_num)

/-- **`a b - 1` unit squares inside the `a × b` rectangle need the whole of it**, all `a, b ≥ 2`, from the cover of side 23. -/
theorem rect_sub_one_whole (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23)) {a b : ℕ} (wide : 2 ≤ a) (tall : 2 ≤ b)
    {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b) (packed : RectPackable (a*b-1) A B) : A = a ∧ B = b :=
  whole_of_width (fun one => rect_sub_one_width cover (by omega) tall one)
    (fun one => rect_sub_one_width cover (by omega) wide (by rw [Nat.mul_comm b a]; exact one)) inA inB packed

/-! ### `d = 2` -/

/-- The lines are a light board for the deficit 2 if the sides differ and the smaller one is at most 21. -/
theorem two_board {w b : ℕ} (wide : 2 ≤ w) (tall : 2 ≤ b) (small : w ≤ 21 ∨ b ≤ 21) (uneven : w ≠ b) : LightBoard w b 2 := by
  rcases Nat.lt_or_gt_of_ne uneven with order | order
  · exact board_by_width wide (by omega) (short_room wide (by omega) order)
  · refine board_by_height tall (by omega) ?_
    have room := short_room tall (by omega) order
    rwa [Nat.mul_comm b w] at room

/-- **`a b - 2` unit squares of height `b ≥ 3` need the width `a`**, `b ≤ 21`, from a light board of the square `b × b`; it is not needed if `a < b`. -/
theorem rect_sub_two_width_of_square {a b : ℕ} (pos : 1 ≤ a) (tall : 3 ≤ b) (low : b ≤ 21) (square : b ≤ a → LightBoard b b 2) {A : ℝ}
    (packed : RectPackable (a*b-2) A b) : (a:ℝ) ≤ A := by
  refine width_of_boards pos (by omega) (fun w two high => ?_) packed
  by_cases same : w = b
  · subst same
    exact square high
  · exact two_board two (by omega) (Or.inr low) same

/-- **`a b - 2` unit squares inside the `a × b` rectangle need the whole of it**, all `a, b ≥ 3`, from light boards of the squares `3 × 3` to `21 × 21` and
the cover of side 23. -/
theorem rect_sub_two_whole_of_squares (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (squares : ∀ k : ℕ, 3 ≤ k → k ≤ 21 → LightBoard k k 2) {a b : ℕ} (wide : 3 ≤ a) (tall : 3 ≤ b) {A B : ℝ} (inA : A ≤ a) (inB : B ≤ b)
    (packed : RectPackable (a*b-2) A B) : A = a ∧ B = b := by
  have width : ∀ {a b : ℕ}, 1 ≤ a → 3 ≤ b → ∀ {A : ℝ}, RectPackable (a*b-2) A b → (a:ℝ) ≤ A := by
    intro a b pos tall A packed
    refine width_of_boards pos (by omega) (fun w two high => ?_) packed
    by_cases small : w ≤ 21 ∨ b ≤ 21
    · by_cases same : w = b
      · subst same
        exact squares w tall (by omega)
      · exact two_board two (by omega) small same
    · exact (seven_board cover (by omega) (by omega)).less (by norm_num)
  exact whole_of_width (fun one => width (by omega) tall one)
    (fun one => width (by omega) wide (by rw [Nat.mul_comm b a]; exact one)) inA inB packed

#print axioms levelBoard_cover
#print axioms levelBoard_rails
#print axioms rect_sub_one_width_small
#print axioms rect_sub_one_whole_small
#print axioms rect_sub_one_width
#print axioms rect_sub_one_whole
#print axioms rect_sub_two_width_of_square
#print axioms rect_sub_two_whole_of_squares

end SqPack.O1
