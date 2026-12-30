import SqPack.O1.WholeRectangleKernel
import SqPack.O1.LineTableFine14
import SqPack.O1.LineTableFine15
import SqPack.ArchiveNagamochi

set_option linter.style.longLine false
set_option linter.style.whitespace false

/-!
# `a b - 2` unit squares and rectangles narrower than `a` and lower than `b`, for all integers `a, b ≥ 2`

H. Nagamochi (Electronic Journal of Combinatorics 12 (2005), #R37, Theorem 1) states for real `a, b ≥ 2` that a rectangle narrower than `a` and
lower than `b` holds fewer than `a b - (a + 1 - ⌈a⌉) - (b + 1 - ⌈b⌉)` unit squares; for integers this is `a b - 2`.  Lemma 1 of that paper is false
(H. Karakuş, arXiv:2609.37410), so its proof has a gap.  This file proves the integer case.

* `short_count`  : `n` unit squares in `[0, A] × [0, B]` with `A < w`, `2 ≤ w ≤ 21`, `B` real: `n ≤ P_w B`, `P_w = lightTotal w / 10^7`;
* `short_side`   : for `2 ≤ a ≤ 21`, `a < b`: `a b - 2` unit squares in `[0, A] × [0, b]` need `a ≤ A` (vertical lines only; the height is full);
* `square_two`   : for `k ≥ 2`: `k k - 2` unit squares in `[0, A] × [0, B]` need `k ≤ A` or `k ≤ B` (the archive's theorem `s(k² - 2) = k`);
* `rect_sub_two_of_family` : for `a, b ≥ 2`: `a b - 2` unit squares in `[0, A] × [0, B]` need `a ≤ A` or `b ≤ B`.  Hypothesis: the same with `a b - 7`
  for `a, b ≥ 22` (`SqPack.rect_sub_seven_side` of the release v1.5.0).  For `min a b ≤ 21` no hypothesis: `rect_sub_two_small`.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

/-- `strip_count` for any line cover: `n` unit squares in `[0, A] × [0, B]`, `A < w`, number at most `(T / 10^7) B`. -/
theorem count_of_lines {w n T : ℕ} {r : ℕ → ENNReal} (cover : LineCover w r)
    (total : (∑ k ∈ Finset.range (60*w+1), r k) * ((10000000 : ℕ) : ENNReal) ≤ ((T : ℕ) : ENNReal)) {A B : ℝ} (tall : 0 ≤ B) (small : A < w)
    (packed : RectPackable n A B) : (n:ℝ) * 10000000 ≤ (T:ℝ) * B := by
  have bound := line_bound_real cover small packed
  have scaled : ENNReal.ofReal ((n:ℝ) * 10000000) ≤ ENNReal.ofReal ((T:ℝ) * B) := by
    have e0 : ENNReal.ofReal (10000000:ℝ) = ((10000000 : ℕ) : ENNReal) := by
      have cast : ((10000000 : ℕ) : ℝ) = 10000000 := by norm_num
      rw [← cast]
      exact ENNReal.ofReal_natCast _
    have e1 : ENNReal.ofReal ((n:ℝ) * 10000000) = (n:ENNReal) * ((10000000 : ℕ) : ENNReal) := by
      rw [ENNReal.ofReal_mul (Nat.cast_nonneg n), ENNReal.ofReal_natCast n, e0]
    have e2 : ENNReal.ofReal ((T:ℝ) * B) = ((T : ℕ) : ENNReal) * ENNReal.ofReal B := by
      rw [ENNReal.ofReal_mul (Nat.cast_nonneg _), ENNReal.ofReal_natCast]
    rw [e1, e2]
    calc (n:ENNReal) * ((10000000 : ℕ) : ENNReal)
        ≤ (∑ k ∈ Finset.range (60*w+1), r k) * ENNReal.ofReal B * ((10000000 : ℕ) : ENNReal) := mul_le_mul_of_nonneg_right bound bot_le
      _ = (∑ k ∈ Finset.range (60*w+1), r k) * ((10000000 : ℕ) : ENNReal) * ENNReal.ofReal B := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_right total bot_le
  exact (ENNReal.ofReal_le_ofReal_iff (mul_nonneg (Nat.cast_nonneg _) tall)).mp scaled

/-- The totals of the line covers of the widths 2 to 21, in units of `10^-7`: those of `lineTotal`, and finer ones for 14 and 15. -/
def lightTotal : ℕ → ℕ
  | 14 => 138613853
  | 15 => 148700110
  | w => lineTotal w

/-- A line cover for every width from 2 to 21, with the total `lightTotal`. -/
theorem light_table {w : ℕ} (low : 2 ≤ w) (high : w ≤ 21) : ∃ r : ℕ → ENNReal, LineCover w r ∧
    (∑ k ∈ Finset.range (60*w+1), r k) * ((10000000 : ℕ) : ENNReal) ≤ ((lightTotal w : ℕ) : ENNReal) := by
  by_cases h14 : w = 14
  · subst h14
    exact ⟨rates 3 (20*14) 10000000 TableFine14.T, TableFine14.cover.1, TableFine14.cover.2⟩
  by_cases h15 : w = 15
  · subst h15
    exact ⟨rates 3 (20*15) 10000000 TableFine15.T, TableFine15.cover.1, TableFine15.cover.2⟩
  have same : lightTotal w = lineTotal w := by
    interval_cases w <;> first | rfl | exact absurd rfl h14 | exact absurd rfl h15
  rw [same]
  exact strip_table low high

/-- **How many unit squares fit into a rectangle narrower than `w`**, `2 ≤ w ≤ 21`: at most `P_w` a unit of height. -/
theorem short_count {w n : ℕ} (low : 2 ≤ w) (high : w ≤ 21) {A B : ℝ} (tall : 0 ≤ B) (small : A < w)
    (packed : RectPackable n A B) : (n:ℝ) * 10000000 ≤ (lightTotal w : ℝ) * B := by
  obtain ⟨r, cover, total⟩ := light_table low high
  exact count_of_lines cover total tall small packed

/-- The numbers: `P_a b < a b - 2` as soon as `b > a`. -/
theorem short_room {a b : ℕ} (low : 2 ≤ a) (high : a ≤ 21) (longer : a < b) : lightTotal a * b < (a*b-2) * 10000000 := by
  interval_cases a <;> first | (simp only [lightTotal, lineTotal]; omega) | (norm_num [lightTotal, lineTotal]; omega)

/-- **The shorter side, with the longer one full.**  For `2 ≤ a ≤ 21` and `a < b`, `a b - 2` unit squares with pairwise disjoint interiors, any
rotations, lie in `[0, A] × [0, b]` only if `a ≤ A`. -/
theorem short_side {a b : ℕ} (low : 2 ≤ a) (high : a ≤ 21) (longer : a < b) {A : ℝ} (packed : RectPackable (a*b-2) A b) : (a:ℝ) ≤ A := by
  by_contra less
  have count := short_count low high (Nat.cast_nonneg b) (not_le.mp less) packed
  have back : (a*b-2) * 10000000 ≤ lightTotal a * b := by exact_mod_cast count
  exact absurd (short_room low high longer) (not_lt.mpr back)

/-- **The square**: `k k - 2` unit squares need the width `k` or the height `k` (`SquarePackingArchive`, `s(k² - 2) = k`). -/
theorem square_two {k : ℕ} (two : 2 ≤ k) {A B : ℝ} (packed : RectPackable (k*k-2) A B) : (k:ℝ) ≤ A ∨ (k:ℝ) ≤ B := by
  have big : Packable (k*k-2) (max A B) :=
    (rectPackable_square _ _).mp (packed.mono (le_max_left A B) (le_max_right A B))
  have least := (isOptimal_sq_sub_two k two).2 (max A B) (by rw [pow_two]; exact big)
  exact le_max_iff.mp least

/-- `a b - 2` unit squares when the smaller side is at most 21 and the sides differ. -/
theorem rect_sub_two_uneven {a b : ℕ} (two : 2 ≤ a) (high : a ≤ 21) (longer : a < b) {A B : ℝ} (packed : RectPackable (a*b-2) A B) :
    (a:ℝ) ≤ A ∨ (b:ℝ) ≤ B := by
  by_cases inB : (b:ℝ) ≤ B
  · exact Or.inr inB
  · exact Or.inl (short_side two high longer (packed.mono le_rfl (not_le.mp inB).le))

/-- **`a b - 2` unit squares, the smaller side from 2 to 21; no hypothesis.** -/
theorem rect_sub_two_small {a b : ℕ} (wide : 2 ≤ a) (tall : 2 ≤ b) (small : a ≤ 21 ∨ b ≤ 21) {A B : ℝ} (packed : RectPackable (a*b-2) A B) :
    (a:ℝ) ≤ A ∨ (b:ℝ) ≤ B := by
  rcases Nat.lt_trichotomy a b with longer | same | longer
  · exact rect_sub_two_uneven wide (by omega) longer packed
  · subst same
    exact square_two wide packed
  · have turned : RectPackable (b*a-2) B A := by
      rw [Nat.mul_comm b a]
      exact packed.swap
    exact (rect_sub_two_uneven tall (by omega) longer turned).symm

/-- **`a b - 2` unit squares do not fit into a rectangle narrower than `a` and lower than `b`, for all integers `a, b ≥ 2`.**  The hypothesis is the
theorem of the family for `a, b ≥ 22` with the greater deficit 7. -/
theorem rect_sub_two_of_family
    (family : ∀ {a b : ℕ}, 22 ≤ a → 22 ≤ b → ∀ {A B : ℝ}, RectPackable (a*b-7) A B → (a:ℝ) ≤ A ∨ (b:ℝ) ≤ B)
    {a b : ℕ} (wide : 2 ≤ a) (tall : 2 ≤ b) {A B : ℝ} (packed : RectPackable (a*b-2) A B) : (a:ℝ) ≤ A ∨ (b:ℝ) ≤ B := by
  by_cases small : a ≤ 21 ∨ b ≤ 21
  · exact rect_sub_two_small wide tall small packed
  · exact family (by omega) (by omega) (RectPackable.of_le (by omega) packed)

/-- The same as a count: at most `a b - 3`. -/
theorem rect_count_two_small {a b : ℕ} (wide : 2 ≤ a) (tall : 2 ≤ b) (small : a ≤ 21 ∨ b ≤ 21) {A B : ℝ} (narrow : A < a) (lower : B < b) {n : ℕ}
    (packed : RectPackable n A B) : n + 3 ≤ a*b := by
  by_contra many
  have enough : a*b-2 ≤ n := by omega
  rcases rect_sub_two_small wide tall small (RectPackable.of_le enough packed) with full | full
  · exact absurd narrow (not_lt.mpr full)
  · exact absurd lower (not_lt.mpr full)

#print axioms count_of_lines
#print axioms short_count
#print axioms short_side
#print axioms square_two
#print axioms rect_sub_two_small
#print axioms rect_sub_two_of_family
#print axioms rect_count_two_small

end SqPack.O1
