import SqPack.T5.Opus.NativeRails3
import SqPack.T5.Opus.NativePixels3
import SqPack.Draft.R51FittedCuts
import SqPack.Draft.R52ShallowCore
import SqPack.Draft.R54BandFold

/-!
Team 5, Opus seat, round 4 (third checker: ticks of 1/163840).  SOUNDNESS OF THE COMPILED CHECKER, PART 3: AN ACCEPTED BAND IS PAID.
`band_of_check`: if every chart of the tree passes the reviewer's rational tests (`CT.Fine`) and `rowsOK` accepts every
row of the root grid, then `Fold54.Band idx` holds.  Nothing is assumed; the native step only evaluates the two tests.
-/

noncomputable section

namespace SqPack.T5.Opus.Native3

open Ticket51 Common51 Fast51 Hoist52 Panel53 Pixel53 Atlas51

/-- The leaf of a box of centres in ticks of 1/163840 and a turn interval in 1/1048576. -/
def leafBox (lo hi x0 x1 y0 y1 : ℕ) : Leaf :=
  ⟨(x0 : ℚ) / 163840, (x1 : ℚ) / 163840, (y0 : ℚ) / 163840, (y1 : ℚ) / 163840, (lo : ℚ) / 1048576, (hi : ℚ) / 1048576⟩

theorem corners_box (lo hi x0 x1 y0 y1 : ℕ) : Corners (leafBox lo hi x0 x1 y0 y1) 16384 (sx x0 x1) (sy y0 y1) := by
  have ten : (10 : ℚ) * ((16384 : ℕ) : ℚ) = 163840 := by norm_num
  intro site
  rw [ten]
  match site with
  | 0 => exact ⟨rfl, rfl⟩
  | 1 => exact ⟨rfl, rfl⟩
  | 2 => exact ⟨rfl, rfl⟩
  | 3 => exact ⟨rfl, rfl⟩

/-! ## The charts -/

/-- The tests of a chart: the reviewer's own rational propositions, once a chart. -/
def Good (c : Chart) : Prop :=
  (0 < c.lo ∧ c.lo < c.hi ∧ c.hi < 1048576) ∧
  ((1 / 32 : ℚ) ≤ (c.lo : ℚ) / 1048576 ∧ (c.hi : ℚ) / 1048576 ≤ 1 / 2) ∧
  Calibrated c.low.toEnd ((c.lo : ℚ) / 1048576) (feeQ ((c.lo : ℚ) / 1048576) ((c.hi : ℚ) / 1048576)) ∧
  Calibrated c.high.toEnd ((c.hi : ℚ) / 1048576) (feeQ ((c.lo : ℚ) / 1048576) ((c.hi : ℚ) / 1048576)) ∧
  chartQ (2 * ((c.r : ℚ) / 163840) + 1) 1 (2 * ((c.r : ℚ) / 163840) - 1) ((c.lo : ℚ) / 1048576) ((c.hi : ℚ) / 1048576) ∧
  FrameOK (leafBox c.lo c.hi 0 1 0 1) ⟨(c.a : ℚ) / 41943040, (c.b : ℚ) / 41943040⟩ ∧
  FitOK ((c.f : ℚ) / 163840) ((c.lo : ℚ) / 1048576) ((c.hi : ℚ) / 1048576) ∧
  FitOK ((2 * (c.f : ℚ) + 1) / 327680) ((c.lo : ℚ) / 1048576) ((c.hi : ℚ) / 1048576)

instance (c : Chart) : Decidable (Good c) := by unfold Good; infer_instance

/-- Every chart of the tree is good and the turn intervals of two children make up their parent's. -/
def CT.Fine : CT → Prop
  | .tip c => Good c
  | .fork c l h => Good c ∧ l.root.lo = c.lo ∧ l.root.hi = h.root.lo ∧ h.root.hi = c.hi ∧ l.Fine ∧ h.Fine

/-- The same test as a program. -/
def CT.fine : CT → Bool
  | .tip c => decide (Good c)
  | .fork c l h => decide (Good c) && decide (l.root.lo = c.lo) && decide (l.root.hi = h.root.lo) &&
      decide (h.root.hi = c.hi) && l.fine && h.fine

theorem CT.fine_sound : ∀ ct : CT, ct.fine = true → ct.Fine
  | .tip c, ok => by
    have h : decide (Good c) = true := ok
    have good : Good c := of_decide_eq_true h
    exact good
  | .fork c l h, ok => by
    simp only [CT.fine, Bool.and_eq_true, decide_eq_true_eq] at ok
    obtain ⟨⟨⟨⟨⟨good, first⟩, middle⟩, last⟩, low⟩, high⟩ := ok
    exact ⟨good, first, middle, last, l.fine_sound low, h.fine_sound high⟩

/-! ## The arithmetic test of a box -/

theorem funded_q (base cp cm : ℕ) (bill : ℕ × ℕ) (ok : funded base cp cm bill = true) :
    (1 : ℚ) ≤ (base : ℚ) / ((268435456 : ℕ) : ℚ) + ((cp : ℚ) - (cm : ℚ)) / 944473296573929042739200 +
      ((bill.1 : ℚ) - (bill.2 : ℚ)) / 830103483316929822720 := by
  have h : 8500259669165361384652800 + cm * 9 + bill.2 * 10240 ≤ base * 31665934879948800 + cp * 9 + bill.1 * 10240 :=
    of_decide_eq_true ok
  have q : (8500259669165361384652800 : ℚ) + (cm : ℚ) * 9 + (bill.2 : ℚ) * 10240 ≤
      (base : ℚ) * 31665934879948800 + (cp : ℚ) * 9 + (bill.1 : ℚ) * 10240 := by exact_mod_cast h
  have den : ((268435456 : ℕ) : ℚ) = 268435456 := by norm_num
  rw [den]
  linarith only [q]

theorem win_low (x r : ℕ) : (((x - r) / 163840 : ℕ) : ℚ) ≤ max 0 ((x : ℚ) / 163840 - (r : ℚ) / 163840) := by
  rcases le_total x r with short | long
  · have none : (x - r) / 163840 = 0 := by omega
    rw [none]
    simp
  · apply le_max_of_le_right
    have h : 163840 * ((x - r) / 163840) + r ≤ x := by omega
    generalize (x - r) / 163840 = k at h ⊢
    have q : (163840 : ℚ) * (k : ℚ) + (r : ℚ) ≤ (x : ℚ) := by exact_mod_cast h
    linarith only [q]

theorem win_high (x r : ℕ) : (x : ℚ) / 163840 + (r : ℚ) / 163840 < (((x + r) / 163840 + 1 : ℕ) : ℚ) := by
  have h : x + r < 163840 * ((x + r) / 163840 + 1) := by omega
  generalize (x + r) / 163840 + 1 = k at h ⊢
  have q : (x : ℚ) + (r : ℚ) < (163840 : ℚ) * (k : ℚ) := by exact_mod_cast h
  linarith only [q]

theorem mem_window (l r b t col row : ℕ) (h1 : l ≤ col) (h2 : col < r) (h3 : b ≤ row) (h4 : row < t) :
    (col, row) ∈ window l r b t := by
  unfold window
  rw [List.mem_flatMap]
  exact ⟨col, List.mem_range'_1.mpr ⟨h1, by omega⟩, List.mem_map.mpr ⟨row, List.mem_range'_1.mpr ⟨h3, by omega⟩, rfl⟩⟩

/-- The kit of a box, for the reviewer's `Kit.fitted`. -/
def kitOf (c : Chart) (x0 x1 y0 y1 base : ℕ) (lines : List LineN) (keys : List (ℕ × ℕ)) (cell : ℕ × ℕ → Cell) : Kit where
  leaf := leafBox c.lo c.hi x0 x1 y0 y1
  radius := (c.r : ℚ) / 163840
  grid := 16384
  den := 268435456
  rden := 268435456
  base := base
  extra := fun east north => dens east north - base
  credits := fun site => ∑ key ∈ keys.toFinset, ((dens key.1 key.2 - base : ℕ) : ℚ) / ((268435456 : ℕ) : ℚ) *
    (cell key).receipt.area (coordOf c x0 x1 y0 y1) site
  low := c.low.toEnd
  high := c.high.toEnd
  sites := stdSites 16384 (sx x0 x1) (sy y0 y1)
  slots := expand (lines.map LineN.toLine)

theorem linked_box (c : Chart) (x0 x1 y0 y1 : ℕ) :
    Linked (leafBox c.lo c.hi x0 x1 y0 y1) ⟨(c.a : ℚ) / 41943040, (c.b : ℚ) / 41943040⟩ 41943040 c.a c.b
      (fun i => sx x0 x1 i * 256) (fun i => sy y0 y1 i * 256) := by
  have den : ((41943040 : ℕ) : ℚ) = 41943040 := by norm_num
  have ten : (10 : ℚ) * ((16384 : ℕ) : ℚ) = 163840 := by norm_num
  refine ⟨by norm_num, by rw [den], by rw [den], fun site => ?_, fun site => ?_⟩
  · rw [(corners_box c.lo c.hi x0 x1 y0 y1 site).1, den, ten, Nat.cast_mul]
    push_cast
    ring
  · rw [(corners_box c.lo c.hi x0 x1 y0 y1 site).2, den, ten, Nat.cast_mul]
    push_cast
    ring

theorem paid_of (c : Chart) (good : Good c) (x0 x1 y0 y1 base : ℕ) (win keys : List (ℕ × ℕ)) (lines : List LineN)
    (cell : ℕ × ℕ → Cell)
    (ok : paidBy table c x0 x1 y0 y1 base win keys lines
      (keys.map fun key => ⟨key, dens key.1 key.2 - base, cell key⟩) = true)
    (inWin : ∀ col row, (x0 - c.r) / 163840 ≤ col → col < (x1 + c.r) / 163840 + 1 → (y0 - c.r) / 163840 ≤ row →
      row < (y1 + c.r) / 163840 + 1 → (col, row) ∈ win) :
    Paid (leafBox c.lo c.hi x0 x1 y0 y1) := by
  obtain ⟨⟨loPos, order, hiOne⟩, _, low, high, radius, frame, _⟩ := good
  unfold paidBy at ok
  simp only [Bool.and_eq_true] at ok
  obtain ⟨⟨⟨⟨⟨⟨⟨⟨wide, tall⟩, winOK⟩, nodup⟩, keysOK⟩, chained⟩, lineOK⟩, totals⟩, cells⟩ := ok
  have wide := of_decide_eq_true wide
  have tall := of_decide_eq_true tall
  have nodup := of_decide_eq_true nodup
  have proper : (leafBox c.lo c.hi x0 x1 y0 y1).Proper := by
    refine ⟨?_, ?_, ?_, ?_, ?_⟩
    · show (x0 : ℚ) / 163840 < (x1 : ℚ) / 163840
      have q : (x0 : ℚ) < (x1 : ℚ) := by exact_mod_cast wide
      linarith only [q]
    · show (y0 : ℚ) / 163840 < (y1 : ℚ) / 163840
      have q : (y0 : ℚ) < (y1 : ℚ) := by exact_mod_cast tall
      linarith only [q]
    · show (0 : ℚ) < (c.lo : ℚ) / 1048576
      have q : (0 : ℚ) < (c.lo : ℚ) := by exact_mod_cast loPos
      linarith only [q]
    · show (c.lo : ℚ) / 1048576 < (c.hi : ℚ) / 1048576
      have q : (c.lo : ℚ) < (c.hi : ℚ) := by exact_mod_cast order
      linarith only [q]
    · show (c.hi : ℚ) / 1048576 < 1
      have q : (c.hi : ℚ) < 1048576 := by exact_mod_cast hiOne
      linarith only [q]
  have valid : (kitOf c x0 x1 y0 y1 base lines keys cell).OK := by
    refine Clamped52.std_ok (kitOf c x0 x1 y0 y1 base lines keys cell) (lines.map LineN.toLine) (sx x0 x1) (sy y0 y1)
      ((x0 - c.r) / 163840) ((x1 + c.r) / 163840 + 1) ((y0 - c.r) / 163840) ((y1 + c.r) / 163840 + 1) rfl rfl proper
      (show 0 < 16384 by norm_num) (show 0 < 268435456 by norm_num) (show 0 < 268435456 by norm_num)
      (show (0 : ℚ) ≤ (c.r : ℚ) / 163840 by positivity) radius low high (order_of_chain lines chained)
      (bounds_of_chain lines 1 chained) (corners_box c.lo c.hi x0 x1 y0 y1) (fits_of_test x0 x1 y0 y1 lines lineOK)
      (win_low x0 c.r) (win_high x1 c.r) (win_low y0 c.r) (win_high y1 c.r) ?_ ?_
    · intro col below row under inside
      have test := List.all_eq_true.mp winOK (col, row) (inWin col row inside.1 below inside.2.1 under)
      simp only [Bool.and_eq_true, decide_eq_true_eq] at test
      show Board49.unit * (base + (dens col row - base)) ≤
        268435456 * (100 * Board49.pixel 23 (Board49.column row) (Board49.column col))
      rw [Nat.add_sub_of_le test.2]
      exact Nat.mul_div_le _ _
    · intro site
      have both := sites_all _ totals site
      simp only [siteTotal, Bool.and_eq_true] at both
      have one := funded_q _ _ _ _ both.1
      have two := funded_q _ _ _ _ both.2
      have credit := credit_eq c x0 x1 y0 y1 cell (fun key => dens key.1 key.2 - base) keys nodup site
      constructor
      · show (1 : ℚ) ≤ (base : ℚ) / ((268435456 : ℕ) : ℚ) + (∑ key ∈ keys.toFinset,
            ((dens key.1 key.2 - base : ℕ) : ℚ) / ((268435456 : ℕ) : ℚ) *
              (cell key).receipt.area (coordOf c x0 x1 y0 y1) site) +
          netLines c.low.toEnd 16384 268435456 (stdSites 16384 (sx x0 x1) (sy y0 y1)) (lines.map LineN.toLine) site
        rw [credit, rails_net]
        exact one
      · show (1 : ℚ) ≤ (base : ℚ) / ((268435456 : ℕ) : ℚ) + (∑ key ∈ keys.toFinset,
            ((dens key.1 key.2 - base : ℕ) : ℚ) / ((268435456 : ℕ) : ℚ) *
              (cell key).receipt.area (coordOf c x0 x1 y0 y1) site) +
          netLines c.high.toEnd 16384 268435456 (stdSites 16384 (sx x0 x1) (sy y0 y1)) (lines.map LineN.toLine) site
        rw [credit, rails_net]
        exact two
  intro tile turn fits inside
  refine (kitOf c x0 x1 y0 y1 base lines keys cell).fitted valid tile turn inside fits ?_
  refine mixed_prices tile (location (leafBox c.lo c.hi x0 x1 y0 y1) tile) 268435456 (fun east north => dens east north - base)
    keys.toFinset (fun key site => (cell key).receipt.area (coordOf c x0 x1 y0 y1) site) ?_ ?_
  · intro key mem
    have test := List.all_eq_true.mp keysOK key (List.mem_toFinset.mp mem)
    simpa only [Bool.and_eq_true, decide_eq_true_eq] using test
  · intro key mem
    have test := List.all_eq_true.mp cells ⟨key, dens key.1 key.2 - base, cell key⟩
      (List.mem_map.mpr ⟨key, List.mem_toFinset.mp mem, rfl⟩)
    exact (cell key).receipt.paid (leafBox c.lo c.hi x0 x1 y0 y1) proper ⟨(c.a : ℚ) / 41943040, (c.b : ℚ) / 41943040⟩ frame
      (coordOf c x0 x1 y0 y1) (linked_box c x0 x1 y0 y1) key.1 key.2 (receipt_ok c _ _ x0 x1 y0 y1 _ test) tile turn inside

theorem ordinary_sound (c : Chart) (good : Good c) (x0 x1 y0 y1 : ℕ) (ok : ordinary table c x0 x1 y0 y1 = true) :
    Paid (leafBox c.lo c.hi x0 x1 y0 y1) :=
  paid_of c good x0 x1 y0 y1 _ (window ((x0 - c.r) / 163840) ((x1 + c.r) / 163840 + 1) ((y0 - c.r) / 163840) ((y1 + c.r) / 163840 + 1))
    _ _ (fun key => gen c x0 x1 y0 y1 key.1 key.2) ok fun col row h1 h2 h3 h4 => mem_window _ _ _ _ col row h1 h2 h3 h4

/-! ## The test, the walk, the band -/

theorem cut_box (lo hi x0 x1 y0 y1 f : ℕ) : leafBox lo hi (max x0 f) x1 (max y0 f) y1 =
    {leafBox lo hi x0 x1 y0 y1 with
      west := max (leafBox lo hi x0 x1 y0 y1).west ((f : ℚ) / 163840)
      south := max (leafBox lo hi x0 x1 y0 y1).south ((f : ℚ) / 163840)} := by
  have one (a b : ℕ) : ((max a b : ℕ) : ℚ) / 163840 = max ((a : ℚ) / 163840) ((b : ℚ) / 163840) := by
    rw [Nat.cast_max, max_div_div_right (by norm_num : (0 : ℚ) ≤ 163840)]
  simp only [leafBox, one]

theorem test_sound (c : Chart) (good : Good c) (x0 x1 y0 y1 : ℕ) (ok : test table c x0 x1 y0 y1 = true) :
    Paid (leafBox c.lo c.hi x0 x1 y0 y1) := by
  have fit := good.2.2.2.2.2.2.1
  have strictFit := good.2.2.2.2.2.2.2
  unfold test at ok
  simp only [Bool.or_eq_true, Bool.and_eq_true, decide_eq_true_eq] at ok
  rcases ok with (out | core) | main
  · refine reject_fit _ ((2 * (c.f : ℚ) + 1) / 327680) strictFit ?_
    rcases out with e | n
    · left
      show (x1 : ℚ) / 163840 < (2 * (c.f : ℚ) + 1) / 327680
      have q : (x1 : ℚ) ≤ (c.f : ℚ) := by exact_mod_cast e
      linarith only [q]
    · right
      show (y1 : ℚ) / 163840 < (2 * (c.f : ℚ) + 1) / 327680
      have q : (y1 : ℚ) ≤ (c.f : ℚ) := by exact_mod_cast n
      linarith only [q]
  · obtain ⟨⟨⟨⟨⟨hx, hy⟩, w⟩, s⟩, e⟩, n⟩ := core
    obtain ⟨⟨loPos, order, hiOne⟩, ⟨first, last⟩, _, _, radius, _, _⟩ := good
    have proper : (leafBox c.lo c.hi x0 x1 y0 y1).Proper := by
      refine ⟨?_, ?_, ?_, ?_, ?_⟩
      · show (x0 : ℚ) / 163840 < (x1 : ℚ) / 163840
        have q : (x0 : ℚ) < (x1 : ℚ) := by exact_mod_cast hx
        linarith only [q]
      · show (y0 : ℚ) / 163840 < (y1 : ℚ) / 163840
        have q : (y0 : ℚ) < (y1 : ℚ) := by exact_mod_cast hy
        linarith only [q]
      · show (0 : ℚ) < (c.lo : ℚ) / 1048576
        have q : (0 : ℚ) < (c.lo : ℚ) := by exact_mod_cast loPos
        linarith only [q]
      · show (c.lo : ℚ) / 1048576 < (c.hi : ℚ) / 1048576
        have q : (c.lo : ℚ) < (c.hi : ℚ) := by exact_mod_cast order
        linarith only [q]
      · show (c.hi : ℚ) / 1048576 < 1
        have q : (c.hi : ℚ) < 1048576 := by exact_mod_cast hiOne
        linarith only [q]
    refine Cap52.shallow_core _ proper ((c.r : ℚ) / 163840) (by positivity) radius first last ?_ ?_ ?_ ?_
    · show (10 : ℚ) - 1 / 20 ≤ (x0 : ℚ) / 163840 - (c.r : ℚ) / 163840
      have q : (32604160 : ℚ) + 20 * (c.r : ℚ) ≤ 20 * (x0 : ℚ) := by exact_mod_cast w
      linarith only [q]
    · show (10 : ℚ) - 1 / 20 ≤ (y0 : ℚ) / 163840 - (c.r : ℚ) / 163840
      have q : (32604160 : ℚ) + 20 * (c.r : ℚ) ≤ 20 * (y0 : ℚ) := by exact_mod_cast s
      linarith only [q]
    · show (x1 : ℚ) / 163840 + (c.r : ℚ) / 163840 < 13
      have q : (x1 : ℚ) + (c.r : ℚ) < 2129920 := by exact_mod_cast e
      linarith only [q]
    · show (y1 : ℚ) / 163840 + (c.r : ℚ) / 163840 < 13
      have q : (y1 : ℚ) + (c.r : ℚ) < 2129920 := by exact_mod_cast n
      linarith only [q]
  · refine clip_fit _ ((c.f : ℚ) / 163840) fit ?_
    have inner := ordinary_sound c good _ _ _ _ main
    rw [cut_box] at inner
    exact inner

theorem quarters (lo hi x0 mx x1 y0 my y1 : ℕ) (a : Paid (leafBox lo hi x0 mx y0 my)) (b : Paid (leafBox lo hi mx x1 y0 my))
    (c : Paid (leafBox lo hi x0 mx my y1)) (d : Paid (leafBox lo hi mx x1 my y1)) : Paid (leafBox lo hi x0 x1 y0 y1) :=
  split_y _ ((my : ℚ) / 163840) (split_x _ ((mx : ℚ) / 163840) a b) (split_x _ ((mx : ℚ) / 163840) c d)

theorem halves (lo mid hi x0 x1 y0 y1 : ℕ) (a : Paid (leafBox lo mid x0 x1 y0 y1)) (b : Paid (leafBox mid hi x0 x1 y0 y1)) :
    Paid (leafBox lo hi x0 x1 y0 y1) :=
  split_turn _ ((mid : ℚ) / 1048576) a b

theorem solve_sound (fuel : ℕ) : ∀ ct : CT, ct.Fine → ∀ x0 x1 y0 y1 : ℕ, solve table fuel ct x0 x1 y0 y1 = true →
    Paid (leafBox ct.root.lo ct.root.hi x0 x1 y0 y1) := by
  induction fuel with
  | zero =>
    intro ct _ x0 x1 y0 y1 ok
    rw [solve] at ok
    exact absurd ok Bool.false_ne_true
  | succ k ih =>
    intro ct fine x0 x1 y0 y1 ok
    cases ct with
    | tip c =>
      rw [solve, Bool.or_eq_true] at ok
      rcases ok with leaf | later
      · exact test_sound c fine x0 x1 y0 y1 leaf
      · simp only [Bool.and_eq_true] at later
        obtain ⟨⟨⟨one, two⟩, three⟩, four⟩ := later
        exact quarters _ _ _ _ _ _ _ _ (ih (.tip c) fine _ _ _ _ one) (ih (.tip c) fine _ _ _ _ two)
          (ih (.tip c) fine _ _ _ _ three) (ih (.tip c) fine _ _ _ _ four)
    | fork c l h =>
      obtain ⟨good, first, middle, last, low, high⟩ := id fine
      rw [solve, Bool.or_eq_true] at ok
      rcases ok with leaf | later
      · exact test_sound c good x0 x1 y0 y1 leaf
      · by_cases early : turnFirst c x0 x1 y0 = true
        · rw [ite_eq_left early, Bool.and_eq_true] at later
          have one := ih l low _ _ _ _ later.1
          have two := ih h high _ _ _ _ later.2
          rw [first, middle] at one
          rw [last] at two
          exact halves _ _ _ _ _ _ _ one two
        · rw [ite_eq_right early] at later
          simp only [Bool.and_eq_true] at later
          obtain ⟨⟨⟨one, two⟩, three⟩, four⟩ := later
          exact quarters _ _ _ _ _ _ _ _ (ih (.fork c l h) fine _ _ _ _ one) (ih (.fork c l h) fine _ _ _ _ two)
            (ih (.fork c l h) fine _ _ _ _ three) (ih (.fork c l h) fine _ _ _ _ four)

theorem root_tree (depth lo hi : ℕ) : (mkTree depth lo hi).root.lo = lo ∧ (mkTree depth lo hi).root.hi = hi := by
  cases depth <;> exact ⟨rfl, rfl⟩

theorem root_box (left right e n : ℕ) : leafBox left right (e * 16384) ((e + 1) * 16384) (n * 16384) ((n + 1) * 16384) =
    root e n ((left : ℚ) / 1048576) ((right : ℚ) / 1048576) := by
  have one (k : ℕ) : ((k * 16384 : ℕ) : ℚ) / 163840 = (k : ℚ) / 10 := by push_cast; ring
  simp only [leafBox, root, one, Nat.cast_add, Nat.cast_one]

theorem rows_sound (depth start left right east count : ℕ) (fine : (mkTree depth left right).fine = true)
    (ok : rowsOK depth start left right east count = true) (e : ℕ) (low : east ≤ e) (high : e < east + count)
    (n : ℕ) (first : start ≤ n) (last : n < 115) :
    Paid (root e n ((left : ℚ) / 1048576) ((right : ℚ) / 1048576)) := by
  unfold rowsOK at ok
  have row := List.all_eq_true.mp ok e (List.mem_range'_1.mpr ⟨low, high⟩)
  have cell := List.all_eq_true.mp row n (List.mem_range'_1.mpr ⟨first, by omega⟩)
  have paid := solve_sound 40 _ (CT.fine_sound _ fine) _ _ _ _ cell
  rw [(root_tree depth left right).1, (root_tree depth left right).2, root_box] at paid
  exact paid

/-- The whole native computation of a band: the charts and every root address. -/
def bandOK (depth start left right : ℕ) : Bool :=
  (mkTree depth left right).fine && rowsOK depth start left right start (115 - start)

theorem band_of_check (idx depth left right : ℕ) (hl : (left : ℚ) / 1048576 = edge idx)
    (hr : (right : ℚ) / 1048576 = edge (idx + 1)) (ok : bandOK depth (start idx) left right = true) : Fold54.Band idx := by
  unfold bandOK at ok
  rw [Bool.and_eq_true] at ok
  intro east e0 e1 north n0 n1
  have h := rows_sound depth (start idx) left right (start idx) (115 - start idx) ok.1 ok.2 east e0 (by omega) north n0 n1
  rw [hl, hr] at h
  exact h

#print axioms solve_sound
#print axioms band_of_check

end SqPack.T5.Opus.Native3
