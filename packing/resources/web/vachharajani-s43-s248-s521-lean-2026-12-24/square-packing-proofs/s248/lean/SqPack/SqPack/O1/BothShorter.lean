import SqPack.O1.DeficitBoards
import SqPack.O1.KernelRectangle

/-!
# Rectangles that are shorter than `a × b` in both directions

The two-parameter form of `s(k² - d) = k`.  `BothShorter a b d` says: if `A < a` and `B < b`, then `[0, A] × [0, B]` holds at most `a b - d - 1` unit squares,
turned in any way.  So `a b - d` unit squares do not fit into any smaller copy of the `a × b` rectangle (`BothShorter.scale`).

* `bothShorter_square_iff` : for `a = b = k` it is exactly `s(k² - d) = k`.  So every proved value of a square can be used here;
* `LightCover.bothShorter` : ONE light cover of the rectangle `[0, a] × [0, b]` itself is enough.  (The form with one full side, `whole_of_light_boards`, needs light
  boards for all smaller widths too.);
* `both_shorter_of_rows`   : all `a, b ≥ m`, `d ≤ 7`: only the rectangles whose smaller side is at most 21 and for which the vertical lines do not pay are left as a
  hypothesis; from the smaller side 22 on the bound of the family `k² - 7` serves (two hypotheses here, theorems of the release v1.5.0);
* `both_shorter_of_squares_and_covers` : the same, the hypothesis split: values of squares for `w = b`, light covers for `w < b`;
* `BothShorter.of_wider` : a column of `b - 1` squares beside the packing: `a + 1` with `d + 1` missing squares gives `a` with `d`.  So `both_shorter_below_22` goes from the
  family's bound a little below 22, without any table.
-/

open MeasureTheory

set_option linter.style.longLine false
set_option linter.style.whitespace false

namespace SqPack.O1

/-- A rectangle that is shorter than `a × b` in both directions holds at most `a b - d - 1` unit squares. -/
def BothShorter (a b d : ℕ) : Prop := ∀ ⦃n : ℕ⦄ ⦃A B : ℝ⦄, A < a → B < b → RectPackable n A B → n + (d+1) ≤ a*b

/-- A measure that gives every closed unit square in `[0, a] × [0, b]` the mass 1 and weighs less than `a b - d`. -/
def LightCover (a b d : ℕ) : Prop := ∃ μ : Measure Plane, IsRectCover ![(a:ℝ), (b:ℝ)] μ ∧ μ (rect ![(a:ℝ), (b:ℝ)]) < ((a*b-d : ℕ) : ENNReal)

theorem LightBoard.light {a b d : ℕ} (board : LightBoard a b d) : LightCover a b d := by
  obtain ⟨μ, -, cover, light⟩ := board
  exact ⟨μ, cover, light⟩

/-- **One light cover, one rectangle.** -/
theorem LightCover.bothShorter {a b d : ℕ} (cover : LightCover a b d) (few : d < a*b) : BothShorter a b d := by
  intro n A B narrow low packed
  obtain ⟨μ, pays, light⟩ := cover
  by_contra many
  have more : a*b-d ≤ n := by omega
  exact not_rectPackable_of_cover (side := ![(a:ℝ), (b:ℝ)]) pays light narrow low (RectPackable.of_le more packed)

theorem BothShorter.swap {a b d : ℕ} (tight : BothShorter a b d) : BothShorter b a d := by
  intro n A B narrow low packed
  have turned := tight low narrow packed.swap
  rw [Nat.mul_comm b a]
  exact turned

/-- **`a = b = k`: exactly `s(k² - d) = k`.** -/
theorem bothShorter_square_iff {k d : ℕ} (few : d < k*k) : BothShorter k k d ↔ IsOptimal (k*k-d) k := by
  constructor
  · intro tight
    refine ⟨packable_grid (Nat.sub_le _ _), fun side packing => ?_⟩
    by_contra less
    have count := tight (not_le.mp less) (not_le.mp less) ((rectPackable_square _ _).mpr packing)
    omega
  · intro best n A B narrow low packed
    by_contra many
    have more : k*k-d ≤ n := by omega
    have wide : RectPackable (k*k-d) (max A B) (max A B) := (RectPackable.of_le more packed).mono (le_max_left A B) (le_max_right A B)
    exact absurd (best.2 _ ((rectPackable_square _ _).mp wide)) (not_le.mpr (max_lt narrow low))

theorem BothShorter.fewer {a b d e : ℕ} (tight : BothShorter a b d) (less : e ≤ d) : BothShorter a b e := by
  intro n A B narrow low packed
  have count := tight narrow low packed
  omega

/-! ### One column more -/

/-- The tile moved to the right by `step`. -/
noncomputable def east (step : ℝ) (tile : USq) : USq := ⟨tile.x + step, tile.y, tile.angle⟩

theorem mem_east_closed {step : ℝ} {tile : USq} {p : Plane} : p ∈ (east step tile).closedSet ↔ (![p 0 - step, p 1] : Plane) ∈ tile.closedSet := by
  have first : (east step tile).u p = tile.u ![p 0 - step, p 1] := by
    show (p 0 - (tile.x + step)) * Real.cos tile.angle + (p 1 - tile.y) * Real.sin tile.angle =
      (p 0 - step - tile.x) * Real.cos tile.angle + (p 1 - tile.y) * Real.sin tile.angle
    ring
  have second : (east step tile).v p = tile.v ![p 0 - step, p 1] := by
    show -(p 0 - (tile.x + step)) * Real.sin tile.angle + (p 1 - tile.y) * Real.cos tile.angle =
      -(p 0 - step - tile.x) * Real.sin tile.angle + (p 1 - tile.y) * Real.cos tile.angle
    ring
  rw [USq.mem_closedSet, USq.mem_closedSet, first, second]

theorem mem_east_open {step : ℝ} {tile : USq} {p : Plane} : p ∈ (east step tile).openSet ↔ (![p 0 - step, p 1] : Plane) ∈ tile.openSet := by
  have first : (east step tile).u p = tile.u ![p 0 - step, p 1] := by
    show (p 0 - (tile.x + step)) * Real.cos tile.angle + (p 1 - tile.y) * Real.sin tile.angle =
      (p 0 - step - tile.x) * Real.cos tile.angle + (p 1 - tile.y) * Real.sin tile.angle
    ring
  have second : (east step tile).v p = tile.v ![p 0 - step, p 1] := by
    show -(p 0 - (tile.x + step)) * Real.sin tile.angle + (p 1 - tile.y) * Real.cos tile.angle =
      -(p 0 - step - tile.x) * Real.sin tile.angle + (p 1 - tile.y) * Real.cos tile.angle
    ring
  rw [USq.mem_openSet, USq.mem_openSet, first, second]

/-- **Side by side.** -/
theorem RectPackable.beside {m n : ℕ} {A A' B : ℝ} (left : RectPackable m A B) (right : RectPackable n A' B) (room : 0 ≤ A) (space : 0 ≤ A') :
    RectPackable (m+n) (A+A') B := by
  obtain ⟨s, inside, apart⟩ := left
  obtain ⟨t, within, away⟩ := right
  -- the open tiles of the two halves do not meet: a common point would lie on the line `p 0 = A`, and the left tile would pass it
  have meet : ∀ (i : Fin m) (j : Fin n), Disjoint (s i).openSet (east A (t j)).openSet := by
    intro i j
    refine Set.disjoint_left.mpr fun p here there => ?_
    have low : 0 ≤ p 0 - A := (within j ((t j).openSet_subset_closedSet (mem_east_open.mp there)) 0).1
    obtain ⟨ε, pos, move⟩ := open_moves (s i).isOpen_openSet here ![1, 0]
    have half : 0 < ε/2 := by linarith
    have next := move (ε/2) (by rw [abs_of_pos half]; linarith)
    have high : (p + (ε/2) • (![1, 0] : Plane)) 0 ≤ A := (inside i ((s i).openSet_subset_closedSet next) 0).2
    have value : (p + (ε/2) • (![1, 0] : Plane)) 0 = p 0 + ε/2 := by simp
    rw [value] at high
    linarith
  refine ⟨Fin.append s (fun j => east A (t j)), fun k => ?_, fun k l ne => ?_⟩
  · induction k using Fin.addCases with
    | left i =>
      rw [Fin.append_left]
      intro p mem
      have one : 0 ≤ p 0 ∧ p 0 ≤ A := inside i mem 0
      have two : 0 ≤ p 1 ∧ p 1 ≤ B := inside i mem 1
      have total : p 0 ≤ A + A' := by linarith [one.2]
      show ∀ axis : Fin 2, 0 ≤ p axis ∧ p axis ≤ (![A+A', B] : Fin 2 → ℝ) axis
      exact Fin.forall_fin_two.mpr ⟨⟨one.1, total⟩, two⟩
    | right j =>
      rw [Fin.append_right]
      intro p mem
      have one : 0 ≤ p 0 - A ∧ p 0 - A ≤ A' := within j (mem_east_closed.mp mem) 0
      have two : 0 ≤ p 1 ∧ p 1 ≤ B := within j (mem_east_closed.mp mem) 1
      have start : 0 ≤ p 0 := by linarith [one.1]
      have total : p 0 ≤ A + A' := by linarith [one.2]
      show ∀ axis : Fin 2, 0 ≤ p axis ∧ p axis ≤ (![A+A', B] : Fin 2 → ℝ) axis
      exact Fin.forall_fin_two.mpr ⟨⟨start, total⟩, two⟩
  · induction k using Fin.addCases with
    | left i =>
      induction l using Fin.addCases with
      | left j =>
        rw [Fin.append_left, Fin.append_left]
        exact apart i j fun same => ne (by rw [same])
      | right j =>
        rw [Fin.append_left, Fin.append_right]
        exact meet i j
    | right i =>
      induction l using Fin.addCases with
      | left j =>
        rw [Fin.append_right, Fin.append_left]
        exact (meet j i).symm
      | right j =>
        rw [Fin.append_right, Fin.append_right]
        refine Set.disjoint_left.mpr fun p here there => ?_
        exact Set.disjoint_left.mp (away i j fun same => ne (by rw [same])) (mem_east_open.mp here) (mem_east_open.mp there)

/-- **A column of `b - 1` squares**: what holds for `a + 1` with `d + 1` missing squares holds for `a` with `d`. -/
theorem BothShorter.of_wider {a b d : ℕ} (tight : BothShorter (a+1) b (d+1)) (wide : 1 ≤ a) (tall : 1 ≤ b) : BothShorter a b d := by
  intro n A B narrow low packed
  have positive : (0:ℝ) < a := by exact_mod_cast wide
  have cast : ((b-1 : ℕ):ℝ) = (b:ℝ) - 1 := by rw [Nat.cast_sub tall, Nat.cast_one]
  have grown : RectPackable n (max A 0) (max B ((b-1 : ℕ):ℝ)) := packed.mono (le_max_left _ _) (le_max_left _ _)
  have column : RectPackable (b-1) ((1:ℕ):ℝ) (max B ((b-1 : ℕ):ℝ)) :=
    (rectPackable_grid (n := b-1) (a := 1) (b := b-1) (Nat.one_mul (b-1)).ge).mono le_rfl (le_max_right _ _)
  have joined := grown.beside column (le_max_right _ _) (by norm_num)
  have less : max A 0 + ((1:ℕ):ℝ) < ((a+1 : ℕ):ℝ) := by
    push_cast
    linarith [max_lt narrow positive]
  have under : max B ((b-1 : ℕ):ℝ) < b := max_lt low (by rw [cast]; linarith)
  have count := tight less under joined
  rw [Nat.add_mul, Nat.one_mul] at count
  omega

/-- The same, `i` times. -/
theorem BothShorter.of_wider_steps (i : ℕ) : ∀ {a b d : ℕ}, BothShorter (a+i) b (d+i) → 1 ≤ a → 1 ≤ b → BothShorter a b d := by
  induction i with
  | zero => intro a b d tight _ _; exact tight
  | succ i ih =>
    intro a b d tight wide tall
    exact ih (BothShorter.of_wider (a := a+i) (d := d+i) tight (wide.trans (Nat.le_add_right a i)) tall) wide tall

/-- **A little below 22**: with `count_of_bands` alone, every deficit `d` with `(22 - a) + (22 - b) + d ≤ 7` (differences of natural numbers, `0` if negative). -/
theorem both_shorter_below_22 (near : Atlas51.Near) (bands : ∀ idx, idx < 100 → Fold54.Band idx) {a b d : ℕ} (wide : 1 ≤ a) (tall : 1 ≤ b)
    (close : (22 - a) + (22 - b) + d ≤ 7) : BothShorter a b d := by
  have big : BothShorter (a + (22 - a)) (b + (22 - b)) 7 := by
    intro n A B narrow low packed
    have count := count_of_bands near bands (by omega) (by omega) narrow low packed
    omega
  have first : BothShorter a (b + (22 - b)) (d + (22 - b)) :=
    BothShorter.of_wider_steps (22 - a) (big.fewer (by omega)) wide (tall.trans (Nat.le_add_right _ _))
  exact (BothShorter.of_wider_steps (22 - b) first.swap tall wide).swap

/-- **No smaller copy**: `a b - d` unit squares in `[0, t a] × [0, t b]` force `t ≥ 1`. -/
theorem BothShorter.scale {a b d : ℕ} (tight : BothShorter a b d) (few : d ≤ a*b) (wide : 0 < a) (tall : 0 < b) {t : ℝ}
    (packed : RectPackable (a*b-d) (t * a) (t * b)) : 1 ≤ t := by
  by_contra less
  have small : t < 1 := not_le.mp less
  have first : (0:ℝ) < a := by exact_mod_cast wide
  have second : (0:ℝ) < b := by exact_mod_cast tall
  have count := tight (by nlinarith : t * (a:ℝ) < a) (by nlinarith : t * (b:ℝ) < b) packed
  omega

/-- **All `a, b ≥ m`.**  `rows`: the rectangles with a smaller side `w ≤ 21` for which the vertical lines do not pay. -/
theorem both_shorter_of_rows (near : Atlas51.Near) (bands : ∀ idx, idx < 100 → Fold54.Band idx) {d m : ℕ} (two : 2 ≤ m) (few : d < m*m) (seven : d ≤ 7)
    (rows : ∀ w b : ℕ, m ≤ w → w ≤ 21 → w ≤ b → ¬ lightTotal w * b < (w*b-d) * 10000000 → BothShorter w b d)
    {a b : ℕ} (wide : m ≤ a) (tall : m ≤ b) : BothShorter a b d := by
  have ordered : ∀ {a b : ℕ}, m ≤ a → a ≤ b → BothShorter a b d := by
    intro a b wide order
    have area : d < a*b := few.trans_le (Nat.mul_le_mul wide (wide.trans order))
    by_cases small : a ≤ 21
    · by_cases gain : lightTotal a * b < (a*b-d) * 10000000
      · exact (lines_both (two.trans wide) small gain).1.light.bothShorter area
      · exact rows a b wide small order gain
    · intro n A B narrow low packed
      have big := count_of_bands near bands (by omega) (by omega) narrow low packed
      omega
  rcases Nat.le_total a b with order | order
  · exact ordered wide order
  · exact (ordered tall order).swap

/-- **All `a, b ≥ m`, from the values of the squares and light covers of the others.** -/
theorem both_shorter_of_squares_and_covers (near : Atlas51.Near) (bands : ∀ idx, idx < 100 → Fold54.Band idx) {d m : ℕ} (two : 2 ≤ m) (few : d < m*m)
    (seven : d ≤ 7) (squares : ∀ k : ℕ, m ≤ k → k ≤ 21 → ¬ lightTotal k * k < (k*k-d) * 10000000 → IsOptimal (k*k-d) k)
    (covers : ∀ w b : ℕ, m ≤ w → w ≤ 21 → w < b → ¬ lightTotal w * b < (w*b-d) * 10000000 → LightCover w b d)
    {a b : ℕ} (wide : m ≤ a) (tall : m ≤ b) : BothShorter a b d := by
  refine both_shorter_of_rows near bands two few seven (fun w b least small order heavy => ?_) wide tall
  have area : d < w*b := few.trans_le (Nat.mul_le_mul least (least.trans order))
  rcases Nat.eq_or_lt_of_le order with same | longer
  · subst same
    exact (bothShorter_square_iff area).mpr (squares w least small heavy)
  · exact (covers w b least small longer heavy).bothShorter area

#print axioms bothShorter_square_iff
#print axioms LightCover.bothShorter
#print axioms RectPackable.beside
#print axioms BothShorter.of_wider
#print axioms both_shorter_below_22
#print axioms BothShorter.scale
#print axioms both_shorter_of_rows
#print axioms both_shorter_of_squares_and_covers

end SqPack.O1
