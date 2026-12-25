import SqPack.O1.WholeRectangle19Tables

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# Narrow rectangles lose more than seven squares

`FullColumn` takes a full column out of `w b - 7` unit squares in `[0, A] × [0, b]`, `A < w`.  The number 7 enters at one place only: the cover of
`[0, w] × [0, b]` must weigh less than the number of squares.  So the same proof works for `w b - d` squares, for every `d` for which the covers of the
widths `2, …, a` weigh less than `w b - d` at the height `b`.  A unit row of a table weighs less than the `w` squares of a full row; so what a table saves
grows with the height, and the number `d` grows with it.

* `column_out` : a cover of `[0, W] × [0, b]` lighter than `n`, and `n` unit squares in `[0, A] × [0, b]` with `A < W`: then `n - b` of them fit in
  `[0, A - 1] × [0, b]`;
* `side_full_of_light` : the induction, for any number `d < b`;
* `Grid.mass_from_19` : a table of height 20 at the height `19 + k` weighs at most `P + k R` units of `1 / (2·10^8)`: `P` is its mass without one unit row,
  `R` the mass of that row;
* `offMass`, `rowMass` : these two numbers for the widths 6 to 19;
* `Gap a b d` : inequalities between whole numbers: each cover of the widths `2, …, a` is lighter than `w b - d` at the height `b`;
* `narrow_side` : if `Gap a b d`, then `a b - d` unit squares in `[0, A] × [0, b]` force `a ≤ A` (`1 ≤ a ≤ 19 ≤ b`);
* `narrow_side_45`, `narrow_side_10`, `narrow_side_25` : closed forms of the gap: `45 d ≤ 45·7 + (b - 19)` for `a ≤ 19`, `10 d ≤ 10·7 + (b - 19)` for
  `a ≤ 13`, `25 d ≤ 25·7 + 4 (b - 19)` for `a ≤ 10`;
* `narrow_count` : the same as a count.

What stays a hypothesis is `MidCovers w` for `6 ≤ w ≤ a`, as in `WholeRectangle19Tables`.  Neither the cover of side 23 nor the widths 20 and 21 are used.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42

/-! ### The step and the induction for any number of squares -/

/-- **A full column can be taken out as soon as the cover is lighter than the number of squares.** -/
theorem column_out {n b : ℕ} {W : ℝ} (hb : 1 ≤ b) {μ : Measure Plane} (rails : OnRails μ)
    (cover : IsRectCover ![W, (b:ℝ)] μ) (light : μ (rect ![W, (b:ℝ)]) < (n : ENNReal))
    {A : ℝ} (small : A < W) (packed : RectPackable n A b) : RectPackable (n - b) (A-1) b := by
  obtain ⟨s, inside, apart⟩ := packed
  -- a step to the right that puts no vertical edge on a sixtieth
  obtain ⟨bad, badDef⟩ : ∃ bad : Set ℝ, bad = ⋃ i : Fin n, ⋃ j : ℤ,
      ({(j:ℝ)/60 - (s i).x + 1/2, (j:ℝ)/60 - (s i).x - 1/2} : Set ℝ) := ⟨_, rfl⟩
  have countable : bad.Countable := by
    rw [badDef]
    exact Set.countable_iUnion fun i => Set.countable_iUnion fun j => ((Set.finite_singleton _).insert _).countable
  obtain ⟨δ, good, range⟩ := (Set.Countable.dense_compl ℝ countable).exists_mem_open isOpen_Ioo
    (Set.nonempty_Ioo.mpr (by linarith : (0:ℝ) < W - A))
  have δ0 : 0 < δ := range.1
  have δ1 : δ < W - A := range.2
  have avoid (i : Fin n) (j : ℤ) : δ ≠ (j:ℝ)/60 - (s i).x + 1/2 ∧ δ ≠ (j:ℝ)/60 - (s i).x - 1/2 := by
    constructor
    · intro same
      apply good
      rw [badDef]
      exact Set.mem_iUnion.mpr ⟨i, Set.mem_iUnion.mpr ⟨j, Or.inl same⟩⟩
    · intro same
      apply good
      rw [badDef]
      exact Set.mem_iUnion.mpr ⟨i, Set.mem_iUnion.mpr ⟨j, Or.inr same⟩⟩
  obtain ⟨k, i, reach, top⟩ := column_of_light rails cover light (fun i => slide (s i) δ 0)
    (fun i p mem => by
      have bounds : (0 ≤ p 0 - δ ∧ p 0 - δ ≤ A) ∧ (0 ≤ p 1 - 0 ∧ p 1 - 0 ≤ (b:ℝ)) :=
        rect_bounds (inside i ((slide_closed (s i) δ 0 p).mp mem))
      exact mem_rect_pair (by linarith [bounds.1.1]) (by linarith [bounds.1.2]) (by linarith [bounds.2.1])
        (by linarith [bounds.2.2]))
    (fun i _ j => ⟨fun same => (avoid i j).1 (by
        have value : (s i).x + δ - 1/2 = (j:ℝ)/60 := same
        linarith), fun same => (avoid i j).2 (by
        have value : (s i).x + δ + 1/2 = (j:ℝ)/60 := same
        linarith)⟩)
    (fun i j ne => Set.disjoint_left.mpr fun p here there =>
      Set.disjoint_left.mp (apart i j ne) ((slide_open (s i) δ 0 p).mp here) ((slide_open (s j) δ 0 p).mp there))
  obtain ⟨c, tiles, links, last⟩ := reach.chain
  have tilesOld (m : ℕ) (hm : m ≤ k) : Upright (s (c m)) ∧ (s (c m)).y = (m:ℝ) + 1/2 := by
    obtain ⟨up, height⟩ := tiles m hm
    have value : (s (c m)).y + 0 = (m:ℝ) + 1/2 := height
    exact ⟨up, by linarith⟩
  have linksOld (m : ℕ) (hm : m < k) : |(s (c m)).x - (s (c (m+1))).x| < 1 := by
    have value : |((s (c m)).x + δ) - ((s (c (m+1))).x + δ)| < 1 := links m hm
    rwa [add_sub_add_right_eq_sub] at value
  -- the last tile of the chain stands at the ceiling, so the chain has exactly `b` tiles
  have height : (s i).y + 0 = (k:ℝ) + 1/2 := reach.level
  have reached : (b:ℝ) ≤ (s i).y + 0 + 1/2 := top
  have most : (s i).y + 1/2 ≤ (b:ℝ) := by
    have up : Upright (s i) := by rw [← last]; exact (tilesOld k le_rfl).1
    have roof : (![(s i).x, (s i).y + 1/2] : Plane) ∈ (s i).closedSet := by
      rw [upright_closed up]
      show |(s i).x - (s i).x| ≤ 1/2 ∧ |(s i).y + 1/2 - (s i).y| ≤ 1/2
      rw [abs_le, abs_le]
      exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
    exact (rect_bounds (inside i roof)).2.2
  have count : k + 1 = b := by
    have real : (k:ℝ) + 1 = b := by linarith
    exact_mod_cast real
  exact remove_column hb s inside apart c (fun m hm => tilesOld m (by omega)) (fun m hm => linksOld m (by omega))

/-- **The height full, for any number `d < b`.** If every `[0, w] × [0, b]`, `2 ≤ w ≤ a`, has a cover lighter than `w b - d` that charges no vertical line
off the sixtieths and no tilted line, then `a b - d` unit squares in `[0, A] × [0, b]` force `a ≤ A`. -/
theorem side_full_of_light {a b d : ℕ} (ha : 1 ≤ a) (few : d < b)
    (boards : ∀ w : ℕ, 2 ≤ w → w ≤ a → ∃ μ : Measure Plane, OnRails μ ∧ IsRectCover ![(w:ℝ), (b:ℝ)] μ ∧
      μ (rect ![(w:ℝ), (b:ℝ)]) < ((w*b-d : ℕ) : ENNReal))
    {A : ℝ} (packed : RectPackable (a*b-d) A b) : (a:ℝ) ≤ A := by
  have hb : 1 ≤ b := by omega
  induction a, ha using Nat.le_induction generalizing A with
  | base =>
    obtain ⟨s, inside, -⟩ := packed
    have index : 0 < 1*b-d := by omega
    have width := width_of_tile (inside ⟨0, index⟩)
    rw [Nat.cast_one]
    exact width
  | succ a ha ih =>
    by_contra less
    obtain ⟨μ, rails, cover, light⟩ := boards (a+1) (by omega) le_rfl
    have next := column_out hb rails cover light (not_le.mp less) packed
    have number : (a+1)*b - d - b = a*b - d := by
      rw [Nat.add_mul, Nat.one_mul]
      omega
    rw [number] at next
    have bound : (a:ℝ) ≤ A - 1 := by
      apply ih
      · exact fun w low high => boards w low (by omega)
      · exact next
    apply less
    push_cast
    linarith

/-! ### The mass of a table at every height -/

/-- The arithmetic of the masses: the reference has height 20, the cover the height `19 + k`. -/
theorem mass_count {whole rest row total U : ENNReal} {k P R : ℕ} (finite : row ≠ ⊤) (split : whole ≤ rest + row)
    (m0 : rest * U ≤ (P : ENNReal)) (m1 : row * U ≤ (R : ENNReal))
    (mass : total + ((20 : ℕ) : ENNReal) * row = whole + ((19 + k : ℕ) : ENNReal) * row) :
    total * U ≤ ((P + k*R : ℕ) : ENNReal) := by
  have most : total + ((20 : ℕ) : ENNReal) * row ≤ (rest + (k : ENNReal) * row) + ((20 : ℕ) : ENNReal) * row := by
    rw [mass]
    calc whole + ((19 + k : ℕ) : ENNReal) * row ≤ (rest + row) + ((19 + k : ℕ) : ENNReal) * row := add_le_add split le_rfl
      _ = (rest + (k : ENNReal) * row) + ((20 : ℕ) : ENNReal) * row := by push_cast; ring
  have bound : total ≤ rest + (k : ENNReal) * row := by
    by_contra heavy
    exact absurd most (not_le.mpr (ENNReal.add_lt_add_right (ENNReal.mul_ne_top (ENNReal.natCast_ne_top _) finite) (not_le.mp heavy)))
  calc total * U ≤ (rest + (k : ENNReal) * row) * U := mul_le_mul_of_nonneg_right bound bot_le
    _ = rest * U + (k : ENNReal) * (row * U) := by ring
    _ ≤ (P : ENNReal) + (k : ENNReal) * (R : ENNReal) := by
        first
          | exact add_le_add m0 (mul_le_mul_of_nonneg_left m1 bot_le)
          | gcongr
    _ = ((P + k*R : ℕ) : ENNReal) := by rw [Nat.cast_add, Nat.cast_mul]

/-- **The mass of a table of height 20 at every height from 19 on.** -/
theorem Grid.mass_from_19 (T : Grid) {w D P R k : ℕ} (tall : T.B = 20) (rep : T.repeatsHalf D = true)
    (whole : Nat.beq (T.total (offPiece D) (offPiece D) (offCell D)) P = true)
    (row : Nat.beq (T.total (rowPiece D) (rowPiece D) (rowCell D)) R = true)
    (cover : IsRectCover ![(w:ℝ), ((20 : ℕ) : ℝ)] T.measure) :
    ∃ ν : Measure Plane, OnRails ν ∧ IsRectCover ![(w:ℝ), ((19 + k : ℕ) : ℝ)] ν ∧
      ν (rect ![(w:ℝ), ((19 + k : ℕ) : ℝ)]) * ((200000000 : ℕ) : ENNReal) ≤ ((P + k*R : ℕ) : ENNReal) := by
  have repeats := T.repeatsHalf_sound rep
  have countP : T.count (offPiece D) (offPiece D) (offCell D) = P := by rw [← T.total_eq]; exact Nat.eq_of_beq_eq_true whole
  have countR : T.count (rowPiece D) (rowPiece D) (rowCell D) = R := by rw [← T.total_eq]; exact Nat.eq_of_beq_eq_true row
  have m0 := T.withoutRow_le (w:ℝ) ((20 : ℕ) : ℝ) D
  have m1 := T.unitRow_le (w:ℝ) D
  rw [countP] at m0
  rw [countR] at m1
  have rowle : T.measure (rowSet (w:ℝ) ((D:ℝ)+1/2)) ≤ ((R : ℕ) : ENNReal) := atmost_of_count m1 (by omega)
  have finite : T.measure (rowSet (w:ℝ) ((D:ℝ)+1/2)) ≠ ⊤ := (rowle.trans_lt (ENNReal.natCast_lt_top R)).ne
  have nat := repeats.room
  rw [tall] at nat
  have deep : (0:ℝ) ≤ (D:ℝ) + 1/2 := by
    have nonneg : (0:ℝ) ≤ (D:ℝ) := Nat.cast_nonneg D
    linarith
  have room : (D:ℝ) + 1/2 + 3 ≤ ((20 : ℕ) : ℝ) := by
    have real : ((D+4 : ℕ) : ℝ) ≤ ((20 : ℕ) : ℝ) := Nat.cast_le.mpr nat
    push_cast at real ⊢
    linarith
  have split : T.measure (rect ![(w:ℝ), ((20 : ℕ) : ℝ)]) ≤
      T.measure (rect ![(w:ℝ), ((20 : ℕ) : ℝ)] \ rowSet (w:ℝ) ((D:ℝ)+1/2)) + T.measure (rowSet (w:ℝ) ((D:ℝ)+1/2)) := by
    refine (measure_mono fun p mem => ?_).trans (measure_union_le _ _)
    by_cases inside : p ∈ rowSet (w:ℝ) ((D:ℝ)+1/2)
    · exact Or.inr inside
    · exact Or.inl ⟨mem, inside⟩
  obtain ⟨ν, onν, -, coverν, totalν⟩ := board_of_table (b := 19 + k) deep room (by omega) T.onRails T.turned_rails cover
    (T.halfPeriod repeats)
  exact ⟨ν, onν, coverν, mass_count finite split m0 m1 totalν⟩

/-- The mass of the table of width `w`, `6 ≤ w ≤ 19`, without one unit row, in units of `1 / (2·10^8)`. -/
def offMass : ℕ → ℕ
  | 6 => 21106101312 | 7 => 25005374460 | 8 => 28874721340 | 9 => 32721527364 | 10 => 36555568264 | 11 => 40374329724 | 12 => 44188215296
  | 13 => 47999106416 | 14 => 51799053852 | 15 => 55597346976 | 16 => 59398455844 | 17 => 63198728708 | 18 => 66993017480 | 19 => 70790183516 | _ => 0

/-- The mass of one unit row of its middle, in the same units. -/
def rowMass : ℕ → ℕ
  | 6 => 1137308792 | 7 => 1348173888 | 8 => 1556424992 | 9 => 1762726104 | 10 => 1967953376 | 11 => 2171678128 | 12 => 2375708760
  | 13 => 2579745056 | 14 => 2782834608 | 15 => 2985526072 | 16 => 3187976860 | 17 => 3390801316 | 18 => 3593041224 | 19 => 3795488684 | _ => 0

/-- **The table of width `w` at the height `19 + k`**, with its mass. -/
theorem mass_of_table {w : ℕ} (least : 6 ≤ w) (most : w ≤ 19) (cover : MidCovers w) (k : ℕ) :
    ∃ ν : Measure Plane, OnRails ν ∧ IsRectCover ![(w:ℝ), ((19 + k : ℕ) : ℝ)] ν ∧
      ν (rect ![(w:ℝ), ((19 + k : ℕ) : ℝ)]) * ((200000000 : ℕ) : ENNReal) ≤ ((offMass w + k * rowMass w : ℕ) : ENNReal) := by
  interval_cases w <;> simp only [offMass, rowMass]
  · have found := Mid6.table.mass_from_19 (k := k) rfl Mid6.repeats Mid6.whole Mid6.row cover
    exact found
  · have found := Mid7.table.mass_from_19 (k := k) rfl Mid7.repeats Mid7.whole Mid7.row cover
    exact found
  · have found := Mid8.table.mass_from_19 (k := k) rfl Mid8.repeats Mid8.whole Mid8.row cover
    exact found
  · have found := Mid9.table.mass_from_19 (k := k) rfl Mid9.repeats Mid9.whole Mid9.row cover
    exact found
  · have found := Mid10.table.mass_from_19 (k := k) rfl Mid10.repeats Mid10.whole Mid10.row cover
    exact found
  · have found := Mid11.table.mass_from_19 (k := k) rfl Mid11.repeats Mid11.whole Mid11.row cover
    exact found
  · have found := Mid12.table.mass_from_19 (k := k) rfl Mid12.repeats Mid12.whole Mid12.row cover
    exact found
  · have found := Mid13.table.mass_from_19 (k := k) rfl Mid13.repeats Mid13.whole Mid13.row cover
    exact found
  · have found := Mid14.table.mass_from_19 (k := k) rfl Mid14.repeats Mid14.whole Mid14.row cover
    exact found
  · have found := Mid15.table.mass_from_19 (k := k) rfl Mid15.repeats Mid15.whole Mid15.row cover
    exact found
  · have found := Mid16.table.mass_from_19 (k := k) rfl Mid16.repeats Mid16.whole Mid16.row cover
    exact found
  · have found := Mid17.table.mass_from_19 (k := k) rfl Mid17.repeats Mid17.whole Mid17.row cover
    exact found
  · have found := Mid18.table.mass_from_19 (k := k) rfl Mid18.repeats Mid18.whole Mid18.row cover
    exact found
  · have found := Mid19.table.mass_from_19 (k := k) rfl Mid19.repeats Mid19.whole Mid19.row cover
    exact found

/-! ### Light covers for a larger number `d` -/

/-- Lines whose weights sum to at most `t / 10^7` weigh less than `m` on the height `b` where the numbers say so. -/
theorem lines_below {t b m : ℕ} (gain : t * b < m * 10000000) {total : ENNReal}
    (bound : total * ((10000000 : ℕ) : ENNReal) ≤ ((t : ℕ) : ENNReal)) : total * (b:ENNReal) < ((m : ℕ) : ENNReal) := by
  by_contra heavy
  have least : ((m : ℕ) : ENNReal) ≤ total * b := not_lt.mp heavy
  have scaled : ((m * 10000000 : ℕ) : ENNReal) ≤ ((t * b : ℕ) : ENNReal) := by
    rw [Nat.cast_mul, Nat.cast_mul]
    calc
      _ ≤ total * b * ((10000000 : ℕ) : ENNReal) := mul_le_mul_of_nonneg_right least bot_le
      _ = total * ((10000000 : ℕ) : ENNReal) * b := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_right bound bot_le
  have count : m * 10000000 ≤ t * b := by exact_mod_cast scaled
  omega

/-- The widths 2 to 5: vertical lines, checked in the kernel. -/
theorem lines_light {w b d : ℕ} (low : 2 ≤ w) (high : w ≤ 5) (gain : lineTotal w * b < (w*b-d) * 10000000) :
    ∃ μ : Measure Plane, OnRails μ ∧ IsRectCover ![(w:ℝ), (b:ℝ)] μ ∧ μ (rect ![(w:ℝ), (b:ℝ)]) < ((w*b-d : ℕ) : ENNReal) := by
  obtain ⟨r, lines, total⟩ := strip_table low (high.trans (by norm_num))
  exact ⟨lineBoard w r b, onRails_of_slant fun S slant => lineBoard_null w r b slant, lineBoard_cover lines b,
    (lineBoard_mass w r b (rect_measurable _)).trans_lt (lines_below gain total)⟩

/-- The widths 6 to 19: the explicit tables. -/
theorem table_light {w k d : ℕ} (least : 6 ≤ w) (most : w ≤ 19) (cover : MidCovers w)
    (gain : offMass w + k * rowMass w < (w*(19+k)-d) * 200000000) :
    ∃ μ : Measure Plane, OnRails μ ∧ IsRectCover ![(w:ℝ), ((19 + k : ℕ) : ℝ)] μ ∧
      μ (rect ![(w:ℝ), ((19 + k : ℕ) : ℝ)]) < ((w*(19+k)-d : ℕ) : ENNReal) := by
  obtain ⟨ν, onν, coverν, mass⟩ := mass_of_table least most cover k
  exact ⟨ν, onν, coverν, below_of_count mass (Nat.succ_le_of_lt gain)⟩

/-- Each cover of the widths `2, …, a` weighs less than `w b - d` at the height `b ≥ 19`: inequalities between whole numbers. -/
def Gap (a b d : ℕ) : Prop := ∀ w : ℕ, 2 ≤ w → w ≤ a →
  (w ≤ 5 → lineTotal w * b < (w*b-d) * 10000000) ∧ (6 ≤ w → offMass w + (b-19) * rowMass w < (w*b-d) * 200000000)

/-- **Narrow rectangles, `1 ≤ a ≤ 19 ≤ b`.** If the numbers allow `d`, then `a b - d` unit squares with pairwise disjoint interiors, any rotations, lie in
`[0, A] × [0, b]` only if `a ≤ A`. -/
theorem narrow_side {a b d : ℕ} (tables : ∀ w : ℕ, 6 ≤ w → w ≤ a → MidCovers w) (pos : 1 ≤ a) (narrow : a ≤ 19) (tall : 19 ≤ b)
    (few : d < b) (gap : Gap a b d) {A : ℝ} (packed : RectPackable (a*b-d) A b) : (a:ℝ) ≤ A := by
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le tall
  refine side_full_of_light pos few (fun w low inside => ?_) packed
  obtain ⟨line, table⟩ := gap w low inside
  rcases Nat.lt_or_ge w 6 with small | middle
  · exact lines_light low (by omega) (line (by omega))
  · have gain := table middle
    rw [Nat.add_sub_cancel_left] at gain
    exact table_light middle (by omega) (tables w middle inside) gain

/-- **As a count**: a rectangle of height `b ≥ 19` whose width is below the integer `a ≤ 19` holds at most `a b - d - 1` unit squares. -/
theorem narrow_count {a b d : ℕ} (tables : ∀ w : ℕ, 6 ≤ w → w ≤ a → MidCovers w) (pos : 1 ≤ a) (narrow : a ≤ 19) (tall : 19 ≤ b)
    (few : d < b) (gap : Gap a b d) {A : ℝ} (small : A < a) {n : ℕ} (packed : RectPackable n A b) : n + d < a*b := by
  by_contra many
  have enough : a*b-d ≤ n := by omega
  exact absurd small (not_lt.mpr (narrow_side tables pos narrow tall few gap (RectPackable.of_le enough packed)))

/-! ### The gap in closed form -/

theorem gap_45 {a b d : ℕ} (narrow : a ≤ 19) (tall : 19 ≤ b) (room : 45*d ≤ 45*7 + (b-19)) : Gap a b d := by
  intro w low inside
  have top : w ≤ 19 := inside.trans narrow
  clear inside narrow
  interval_cases w <;> refine ⟨fun small => ?_, fun large => ?_⟩ <;>
    first
      | (exfalso; omega)
      | (simp only [lineTotal]; omega)
      | (simp only [offMass, rowMass]; omega)

theorem gap_10 {a b d : ℕ} (narrow : a ≤ 13) (tall : 19 ≤ b) (room : 10*d ≤ 10*7 + (b-19)) : Gap a b d := by
  intro w low inside
  have top : w ≤ 13 := inside.trans narrow
  clear inside narrow
  interval_cases w <;> refine ⟨fun small => ?_, fun large => ?_⟩ <;>
    first
      | (exfalso; omega)
      | (simp only [lineTotal]; omega)
      | (simp only [offMass, rowMass]; omega)

theorem gap_25 {a b d : ℕ} (narrow : a ≤ 10) (tall : 19 ≤ b) (room : 25*d ≤ 25*7 + 4*(b-19)) : Gap a b d := by
  intro w low inside
  have top : w ≤ 10 := inside.trans narrow
  clear inside narrow
  interval_cases w <;> refine ⟨fun small => ?_, fun large => ?_⟩ <;>
    first
      | (exfalso; omega)
      | (simp only [lineTotal]; omega)
      | (simp only [offMass, rowMass]; omega)

/-- **`a ≤ 19`: one more square is lost for every 45 units of height.** -/
theorem narrow_side_45 {a b d : ℕ} (tables : ∀ w : ℕ, 6 ≤ w → w ≤ a → MidCovers w) (pos : 1 ≤ a) (narrow : a ≤ 19) (tall : 19 ≤ b)
    (room : 45*d ≤ 45*7 + (b-19)) {A : ℝ} (packed : RectPackable (a*b-d) A b) : (a:ℝ) ≤ A :=
  narrow_side tables pos narrow tall (by omega) (gap_45 narrow tall room) packed

/-- **`a ≤ 13`: one more for every 10 units.** -/
theorem narrow_side_10 {a b d : ℕ} (tables : ∀ w : ℕ, 6 ≤ w → w ≤ a → MidCovers w) (pos : 1 ≤ a) (narrow : a ≤ 13) (tall : 19 ≤ b)
    (room : 10*d ≤ 10*7 + (b-19)) {A : ℝ} (packed : RectPackable (a*b-d) A b) : (a:ℝ) ≤ A :=
  narrow_side tables pos (by omega) tall (by omega) (gap_10 narrow tall room) packed

/-- **`a ≤ 10`: four more for every 25 units.** -/
theorem narrow_side_25 {a b d : ℕ} (tables : ∀ w : ℕ, 6 ≤ w → w ≤ a → MidCovers w) (pos : 1 ≤ a) (narrow : a ≤ 10) (tall : 19 ≤ b)
    (room : 25*d ≤ 25*7 + 4*(b-19)) {A : ℝ} (packed : RectPackable (a*b-d) A b) : (a:ℝ) ≤ A :=
  narrow_side tables pos (by omega) tall (by omega) (gap_25 narrow tall room) packed

#print axioms column_out
#print axioms side_full_of_light
#print axioms mass_count
#print axioms Grid.mass_from_19
#print axioms mass_of_table
#print axioms lines_light
#print axioms table_light
#print axioms narrow_side
#print axioms narrow_count
#print axioms gap_45
#print axioms gap_10
#print axioms gap_25
#print axioms narrow_side_45
#print axioms narrow_side_10
#print axioms narrow_side_25

end SqPack.O1
