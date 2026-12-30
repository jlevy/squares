import SqPack.T2.Opus.Rules43

/-! # The rules R2 (marks), R3 (chords) and R4 (cut) of the search for n = 43

The table rule - theorem - lines of `ck.cc` - section of `PROOF43.md`, the rounding and the list of what is not covered are at the head of
`SqPack.T2.Opus.Rules43`, which also holds the definitions. -/

set_option linter.style.longLine false
set_option linter.unusedVariables false

noncomputable section

namespace SqPack.T2.Opus.Rules43

open Real

/-! ## 3. R3, chords (functions `geom`: `h[k]`, `cap`, and the full line of `search`), unit side 1, side 7 -/

/-- Frame form of the closed tile, for each of its four side normals. -/
theorem mem_closedSet_turn (S : USq) (a : Quarter) (p : Plane) : p ∈ S.closedSet ↔
    |dot (turn a (dir S)) (p 0 - S.x, p 1 - S.y)| ≤ 1 / 2 ∧ |det (turn a (dir S)) (p 0 - S.x, p 1 - S.y)| ≤ 1 / 2 := by
  rw [USq.mem_closedSet]
  have hu : S.u p = dot (dir S) (p 0 - S.x, p 1 - S.y) := by simp only [USq.u, dot, dir]; ring
  have hv : S.v p = det (dir S) (p 0 - S.x, p 1 - S.y) := by simp only [USq.v, det, dir]; ring
  rw [hu, hv]
  generalize dir S = c
  generalize ((p 0 - S.x, p 1 - S.y) : Vec) = q
  cases a
  · exact Iff.rfl
  · have e1 : dot (turn .r1 c) q = det c q := by simp only [turn, dot, det]; ring
    have e2 : det (turn .r1 c) q = -dot c q := by simp only [turn, dot, det]; ring
    rw [e1, e2, abs_neg]; exact and_comm
  · have e1 : dot (turn .r2 c) q = -dot c q := by simp only [turn, dot]; ring
    have e2 : det (turn .r2 c) q = -det c q := by simp only [turn, det]; ring
    rw [e1, e2, abs_neg, abs_neg]
  · have e1 : dot (turn .r3 c) q = -det c q := by simp only [turn, dot, det]; ring
    have e2 : det (turn .r3 c) q = dot c q := by simp only [turn, dot, det]; ring
    rw [e1, e2, abs_neg]; exact and_comm

/-- `w/2 - s c` with `w = |c| + |s|`: at this distance from the centre a horizontal or vertical chord of the tile still has
length 1. The code's `h[k]` is `10^6` times the least value of this over the bin `k`, rounded down. -/
def halfChord (S : USq) : ℝ := (|cos S.angle| + |sin S.angle|) / 2 - |cos S.angle| * |sin S.angle|

theorem chord_core {c s δ : ℝ} (hc : 0 ≤ c) (hs : 0 ≤ s) (hu : c ^ 2 + s ^ 2 = 1) (hδ : |δ| ≤ (c + s) / 2 - c * s) :
    ∃ a : ℝ, ∀ ξ, a ≤ ξ → ξ ≤ a + 1 → |c * ξ + s * δ| ≤ 1 / 2 ∧ |c * δ - s * ξ| ≤ 1 / 2 := by
  obtain ⟨h1, h2⟩ := abs_le.mp hδ
  rcases eq_or_lt_of_le hc with h0 | h0
  · obtain rfl : c = 0 := h0.symm
    have hs1 : s = 1 := by
      have h5 : (s - 1) * (s + 1) = 0 := by linear_combination hu
      rcases mul_eq_zero.mp h5 with h6 | h6 <;> linarith
    obtain rfl : s = 1 := hs1
    exact ⟨-(1 / 2), fun ξ l r => ⟨abs_le.mpr ⟨by linarith, by linarith⟩, abs_le.mpr ⟨by linarith, by linarith⟩⟩⟩
  rcases eq_or_lt_of_le hs with h0' | h0'
  · obtain rfl : s = 0 := h0'.symm
    have hc1 : c = 1 := by
      have h5 : (c - 1) * (c + 1) = 0 := by linear_combination hu
      rcases mul_eq_zero.mp h5 with h6 | h6 <;> linarith
    obtain rfl : c = 1 := hc1
    exact ⟨-(1 / 2), fun ξ l r => ⟨abs_le.mpr ⟨by linarith, by linarith⟩, abs_le.mpr ⟨by linarith, by linarith⟩⟩⟩
  have c1 : c ≤ 1 := by nlinarith [sq_nonneg s, sq_nonneg (c - 1)]
  have s1 : s ≤ 1 := by nlinarith [sq_nonneg c, sq_nonneg (s - 1)]
  have hd : c ^ 2 * δ + s ^ 2 * δ = δ := by rw [← add_mul, hu, one_mul]
  obtain ⟨l1, e1⟩ : ∃ l1 : ℝ, l1 * c = -(1 / 2) - s * δ := ⟨(-(1 / 2) - s * δ) / c, div_mul_cancel₀ _ h0.ne'⟩
  obtain ⟨l2, e2⟩ : ∃ l2 : ℝ, l2 * s = c * δ - 1 / 2 := ⟨(c * δ - 1 / 2) / s, div_mul_cancel₀ _ h0'.ne'⟩
  refine ⟨max l1 l2, fun ξ l r => ?_⟩
  have k1 := mul_le_mul_of_nonneg_right ((le_max_left l1 l2).trans l) h0.le
  have k2 := mul_le_mul_of_nonneg_right ((le_max_right l1 l2).trans l) h0'.le
  have e1s : l1 * c * s = (-(1 / 2) - s * δ) * s := by rw [e1]
  have e2c : l2 * s * c = (c * δ - 1 / 2) * c := by rw [e2]
  have top : ξ * c ≤ 1 / 2 - s * δ ∧ ξ * s ≤ c * δ + 1 / 2 := by
    rcases le_total l2 l1 with h | h
    · rw [max_eq_left h] at r
      have q1 := mul_le_mul_of_nonneg_right r h0.le
      have q2 := mul_le_mul_of_nonneg_right q1 h0'.le
      refine ⟨by linarith, le_of_mul_le_mul_left (?_ : c * (ξ * s) ≤ c * (c * δ + 1 / 2)) h0⟩
      nlinarith [q2, e1s, hd, h1]
    · rw [max_eq_right h] at r
      have q1 := mul_le_mul_of_nonneg_right r h0'.le
      have q2 := mul_le_mul_of_nonneg_right q1 h0.le
      refine ⟨le_of_mul_le_mul_left (?_ : s * (ξ * c) ≤ s * (1 / 2 - s * δ)) h0', by linarith⟩
      nlinarith [q2, e2c, hd, h2]
  exact ⟨abs_le.mpr ⟨by linarith, by linarith [top.1]⟩, abs_le.mpr ⟨by linarith [top.2], by linarith⟩⟩

theorem exists_quadrant (S : USq) : ∃ a : Quarter, 0 ≤ (turn a (dir S)).1 ∧ 0 ≤ (turn a (dir S)).2 ∧
    ((turn a (dir S)).1 + (turn a (dir S)).2) / 2 - (turn a (dir S)).1 * (turn a (dir S)).2 = halfChord S := by
  rcases le_total 0 (cos S.angle) with hc | hc <;> rcases le_total 0 (sin S.angle) with hs | hs
  · refine ⟨.r0, hc, hs, ?_⟩
    simp only [turn, dir, halfChord, abs_of_nonneg hc, abs_of_nonneg hs]
  · refine ⟨.r1, neg_nonneg.mpr hs, hc, ?_⟩
    simp only [turn, dir, halfChord, abs_of_nonneg hc, abs_of_nonpos hs]
    ring
  · refine ⟨.r3, hs, neg_nonneg.mpr hc, ?_⟩
    simp only [turn, dir, halfChord, abs_of_nonpos hc, abs_of_nonneg hs]
    ring
  · refine ⟨.r2, neg_nonneg.mpr hc, neg_nonneg.mpr hs, ?_⟩
    simp only [turn, dir, halfChord, abs_of_nonpos hc, abs_of_nonpos hs]

/-- The row `y = v` meets the tile in a chord that holds an interval of length 1. -/
theorem chord_row (S : USq) {v : ℝ} (h : |v - S.y| ≤ halfChord S) :
    ∃ a : ℝ, ∀ X, a ≤ X → X ≤ a + 1 → (![X, v] : Plane) ∈ S.closedSet := by
  obtain ⟨r, hc, hs, hh⟩ := exists_quadrant S
  have hu := turn_unit r (dir S)
  rw [dir_unit] at hu
  obtain ⟨a, ha⟩ := chord_core hc hs hu (h.trans hh.ge)
  refine ⟨S.x + a, fun X l l' => (mem_closedSet_turn S r _).mpr ?_⟩
  exact ha (X - S.x) (by linarith) (by linarith)

/-- The column `x = v`. -/
theorem chord_column (S : USq) {v : ℝ} (h : |v - S.x| ≤ halfChord S) :
    ∃ a : ℝ, ∀ Y, a ≤ Y → Y ≤ a + 1 → (![v, Y] : Plane) ∈ S.closedSet := by
  obtain ⟨r, hc, hs, hh⟩ := exists_quadrant S
  have hu := turn_unit r (dir S)
  rw [dir_unit] at hu
  obtain ⟨a, ha⟩ := chord_core (δ := v - S.x) hs hc (by linarith) (by linarith [h.trans hh.ge])
  refine ⟨S.y + a, fun Y l l' => (mem_closedSet_turn S r _).mpr ?_⟩
  obtain ⟨g1, g2⟩ := ha (Y - S.y) (by linarith) (by linarith)
  refine ⟨?_, ?_⟩
  · change |(turn r (dir S)).1 * (v - S.x) + (turn r (dir S)).2 * (Y - S.y)| ≤ 1 / 2
    rw [add_comm]; exact g1
  · change |(turn r (dir S)).1 * (Y - S.y) - (turn r (dir S)).2 * (v - S.x)| ≤ 1 / 2
    rw [abs_sub_comm]; exact g2

/-- Seven intervals `[a i, a i + 1]` in `[0, 7]` cannot be pairwise disjoint. -/
theorem no_seven_unit_intervals (a : Fin 7 → ℝ) (lo : ∀ i, 0 ≤ a i) (hi : ∀ i, a i + 1 ≤ 7)
    (apart : ∀ i j, i ≠ j → 1 < |a i - a j|) : False := by
  have maps : ∀ i ∈ (Finset.univ : Finset (Fin 7)), (max ⌈a i⌉ 1 : ℤ) ∈ Finset.Icc (1 : ℤ) 6 := by
    intro i _
    rw [Finset.mem_Icc]
    refine ⟨le_max_right _ _, max_le (Int.ceil_le.mpr ?_) (by norm_num)⟩
    push_cast
    linarith [hi i]
  have card : (Finset.Icc (1 : ℤ) 6).card < (Finset.univ : Finset (Fin 7)).card := by decide
  obtain ⟨i, _, j, _, hne, heq⟩ := Finset.exists_ne_map_eq_of_card_lt_of_maps_to card
    (fun i hi => Finset.mem_coe.mpr (maps i (Finset.mem_coe.mp hi)))
  have key : ∀ x y : ℝ, 0 ≤ x → (max ⌈x⌉ 1 : ℤ) = max ⌈y⌉ 1 → y ≤ x + 1 := by
    intro x y hx h
    have h1 : (y : ℝ) ≤ ((max ⌈y⌉ 1 : ℤ) : ℝ) := (Int.le_ceil y).trans (Int.cast_le.mpr (le_max_left _ _))
    rw [← h] at h1
    have h2 : ((max ⌈x⌉ 1 : ℤ) : ℝ) ≤ x + 1 := by
      rcases le_total (1 : ℤ) ⌈x⌉ with e | e
      · rw [max_eq_left e]; exact (Int.ceil_lt_add_one x).le
      · rw [max_eq_right e]; push_cast; linarith
    linarith
  have h1 := key _ _ (lo i) heq
  have h2 := key _ _ (lo j) heq.symm
  have h3 := apart i j hne
  rw [lt_abs] at h3
  rcases h3 with h | h <;> linarith

/-- **R3, rows.** Seven pairwise disjoint closed tiles in `[0, 7]²` cannot all have the row `y = v` within `halfChord` of
their centres. -/
theorem no_seven_rows {v : ℝ} (tile : Fin 7 → USq) (fit : ∀ i, (tile i).closedSet ⊆ box 7)
    (apart : ∀ i j, i ≠ j → Disjoint (tile i).closedSet (tile j).closedSet)
    (near : ∀ i, |v - (tile i).y| ≤ halfChord (tile i)) : False := by
  choose a ha using fun i => chord_row (tile i) (near i)
  have inside : ∀ i X, a i ≤ X → X ≤ a i + 1 → 0 ≤ X ∧ X ≤ 7 := fun i X l r => mem_box.mp (fit i (ha i X l r)) 0
  refine no_seven_unit_intervals a (fun i => (inside i _ le_rfl (by linarith)).1)
    (fun i => (inside i _ (by linarith) le_rfl).2) fun i j hij => ?_
  by_contra! h
  obtain ⟨h1, h2⟩ := abs_le.mp h
  rcases le_total (a i) (a j) with k | k
  · exact Set.disjoint_left.mp (apart i j hij) (ha i (a j) k (by linarith)) (ha j (a j) le_rfl (by linarith))
  · exact Set.disjoint_left.mp (apart i j hij) (ha i (a i) le_rfl (by linarith)) (ha j (a i) k (by linarith))

/-- **R3, columns.** -/
theorem no_seven_columns {v : ℝ} (tile : Fin 7 → USq) (fit : ∀ i, (tile i).closedSet ⊆ box 7)
    (apart : ∀ i j, i ≠ j → Disjoint (tile i).closedSet (tile j).closedSet)
    (near : ∀ i, |v - (tile i).x| ≤ halfChord (tile i)) : False := by
  choose a ha using fun i => chord_column (tile i) (near i)
  have inside : ∀ i Y, a i ≤ Y → Y ≤ a i + 1 → 0 ≤ Y ∧ Y ≤ 7 := fun i Y l r => mem_box.mp (fit i (ha i Y l r)) 1
  refine no_seven_unit_intervals a (fun i => (inside i _ le_rfl (by linarith)).1)
    (fun i => (inside i _ (by linarith) le_rfl).2) fun i j hij => ?_
  by_contra! h
  obtain ⟨h1, h2⟩ := abs_le.mp h
  rcases le_total (a i) (a j) with k | k
  · exact Set.disjoint_left.mp (apart i j hij) (ha i (a j) k (by linarith)) (ha j (a j) le_rfl (by linarith))
  · exact Set.disjoint_left.mp (apart i j hij) (ha i (a i) le_rfl (by linarith)) (ha j (a i) k (by linarith))

/-! ## 5. R2, the start rules for the marks (function `start`) -/

theorem turn_comp (a b : Quarter) (d : Vec) : ∃ i : Quarter, turn a (turn b d) = turn i d := by
  obtain ⟨x, y⟩ := d
  cases a <;> cases b <;> first
    | (refine ⟨.r0, ?_⟩; simp [turn]; done)
    | (refine ⟨.r1, ?_⟩; simp [turn]; done)
    | (refine ⟨.r2, ?_⟩; simp [turn]; done)
    | (refine ⟨.r3, ?_⟩; simp [turn]; done)

theorem turn_comb (a : Quarter) (α β : ℝ) (p q : Vec) : turn a (comb α β p q) = comb α β (turn a p) (turn a q) := by
  cases a <;> simp only [turn, comb] <;> refine Prod.ext ?_ ?_ <;> simp only <;> ring

theorem coeff_pos {n0 n1 : Vec} {α β : ℝ} (hα : 0 ≤ α) (hβ : 0 ≤ β)
    (uc : (comb α β n0 n1).1 ^ 2 + (comb α β n0 n1).2 ^ 2 = 1) : 0 < α ∨ 0 < β := by
  by_contra! hh
  have a0 : α = 0 := le_antisymm hh.1 hα
  have b0 : β = 0 := le_antisymm hh.2 hβ
  rw [a0, b0] at uc
  simp [comb] at uc

theorem comb_pos {α β s t : ℝ} (hα : 0 ≤ α) (hβ : 0 ≤ β) (h : 0 < α ∨ 0 < β) (hs : 0 < s) (ht : 0 < t) :
    0 < α * s + β * t := by
  rcases h with h | h
  · have k1 := mul_pos h hs
    have k2 := mul_nonneg hβ ht.le
    linarith
  · have k1 := mul_pos h ht
    have k2 := mul_nonneg hα hs.le
    linarith

theorem dot_sub (n M : Vec) (S : USq) : dot n (M.1 - S.x, M.2 - S.y) = dot n M - dot n (centre S) := by
  simp only [dot, centre]; ring

theorem det_sub (n M : Vec) (S : USq) : det n (M.1 - S.x, M.2 - S.y) = det n M - det n (centre S) := by
  simp only [det, centre]; ring

/-- **R2, own mark.** A tile that holds the mark `M` has its centre outside the region that the code removes: strictly beyond the
line at distance `1/2` from `M` for both end normals of one wedge (lengths `l0`, `l1` of the end normals). -/
theorem own_mark {S : USq} {n0 n1 M : Vec} {l0 l1 : ℝ} (h : InBin S n0 n1) (p0 : 0 < l0) (p1 : 0 < l1)
    (e0 : n0.1 ^ 2 + n0.2 ^ 2 = l0 ^ 2) (e1 : n1.1 ^ 2 + n1.2 ^ 2 = l1 ^ 2) (a : Quarter)
    (t0 : dot (turn a n0) (centre S) < dot (turn a n0) M - l0 / 2)
    (t1 : dot (turn a n1) (centre S) < dot (turn a n1) M - l1 / 2) : (![M.1, M.2] : Plane) ∉ S.closedSet := by
  intro hM
  obtain ⟨b, α, β, hα, hβ, hc⟩ := h
  have uc : (comb α β n0 n1).1 ^ 2 + (comb α β n0 n1).2 ^ 2 = 1 := by rw [← hc, turn_unit]; exact dir_unit S
  have big := one_le_coeff hα hβ p0 p1 e0 e1 uc
  obtain ⟨i, hi⟩ := turn_comp a b (dir S)
  have m : |dot (turn i (dir S)) (M.1 - S.x, M.2 - S.y)| ≤ 1 / 2 := ((mem_closedSet_turn S i _).mp hM).1
  rw [← hi, hc, dot_sub, dot_turn_comb, dot_turn_comb] at m
  have m1 := (abs_le.mp m).2
  have strict := comb_pos hα hβ (coeff_pos hα hβ uc)
    (by linarith : 0 < dot (turn a n0) M - l0 / 2 - dot (turn a n0) (centre S))
    (by linarith : 0 < dot (turn a n1) M - l1 / 2 - dot (turn a n1) (centre S))
  linarith

/-- **R2, foreign mark.** If the centre passes the strict test against the mark `Z` for the eight end normals, then `Z` lies in the
closed tile (so `Z` is not the mark of another tile, the tiles being disjoint). -/
theorem foreign_mark {S : USq} {n0 n1 Z mu : Vec} (h : InBin S n0 n1) (hmu : mu.1 ^ 2 + mu.2 ^ 2 ≤ 1)
    (t0 : ∀ a, dot (turn a n0) (centre S) < dot (turn a n0) Z + dot n0 mu / 2)
    (t1 : ∀ a, dot (turn a n1) (centre S) < dot (turn a n1) Z + dot n1 mu / 2) : (![Z.1, Z.2] : Plane) ∈ S.closedSet := by
  obtain ⟨b, α, β, hα, hβ, hc⟩ := h
  have uc : (comb α β n0 n1).1 ^ 2 + (comb α β n0 n1).2 ^ 2 = 1 := by rw [← hc, turn_unit]; exact dir_unit S
  have hm := dot_le_one uc.le hmu
  rw [dot_comb_left] at hm
  have all : ∀ a, dot (turn a (comb α β n0 n1)) (centre S) - dot (turn a (comb α β n0 n1)) Z ≤ 1 / 2 := by
    intro a
    have k0 := mul_le_mul_of_nonneg_left (t0 a).le hα
    have k1 := mul_le_mul_of_nonneg_left (t1 a).le hβ
    rw [dot_turn_comb, dot_turn_comb]
    linarith
  refine (mem_closedSet_turn S b _).mpr ?_
  change |dot (turn b (dir S)) (Z.1 - S.x, Z.2 - S.y)| ≤ 1 / 2 ∧ |det (turn b (dir S)) (Z.1 - S.x, Z.2 - S.y)| ≤ 1 / 2
  rw [hc, dot_sub, det_sub]
  generalize comb α β n0 n1 = c at *
  have g0 := all .r0
  have g1 := all .r1
  have g2 := all .r2
  have g3 := all .r3
  simp only [turn, dot, det] at g0 g1 g2 g3 ⊢
  exact ⟨abs_le.mpr ⟨by linarith, by linarith⟩, abs_le.mpr ⟨by linarith, by linarith⟩⟩

/-- Distance of a point in the maximum norm of the tile's own frame (the reviewer's `Review43Marks.distance`). -/
def distance (S : USq) (p : Plane) : ℝ := max |S.u p| |S.v p|

theorem distance_turn (S : USq) (a : Quarter) (p : Vec) : distance S ![p.1, p.2] =
    max |dot (turn a (dir S)) (p.1 - S.x, p.2 - S.y)| |det (turn a (dir S)) (p.1 - S.x, p.2 - S.y)| := by
  have hu : S.u ![p.1, p.2] = dot (dir S) (p.1 - S.x, p.2 - S.y) := by
    change (p.1 - S.x) * cos S.angle + (p.2 - S.y) * sin S.angle = _
    simp only [dot, dir]; ring
  have hv : S.v ![p.1, p.2] = det (dir S) (p.1 - S.x, p.2 - S.y) := by
    change -(p.1 - S.x) * sin S.angle + (p.2 - S.y) * cos S.angle = _
    simp only [det, dir]; ring
  unfold distance
  rw [hu, hv]
  generalize dir S = c
  generalize ((p.1 - S.x, p.2 - S.y) : Vec) = q
  cases a
  · rfl
  · have e1 : dot (turn .r1 c) q = det c q := by simp only [turn, dot, det]; ring
    have e2 : det (turn .r1 c) q = -dot c q := by simp only [turn, dot, det]; ring
    rw [e1, e2, abs_neg]; exact max_comm _ _
  · have e1 : dot (turn .r2 c) q = -dot c q := by simp only [turn, dot]; ring
    have e2 : det (turn .r2 c) q = -det c q := by simp only [turn, det]; ring
    rw [e1, e2, abs_neg, abs_neg]
  · have e1 : dot (turn .r3 c) q = -det c q := by simp only [turn, dot, det]; ring
    have e2 : det (turn .r3 c) q = dot c q := by simp only [turn, dot, det]; ring
    rw [e1, e2, abs_neg]; exact max_comm _ _

/-- **R2, nearest mark.** In the region that the code removes for the mark `Z` and the wedge `a` (`A` = its end normals, `C` = the end
normals of the three other wedges: `(C - A) . x < C . Z - A . M`, tried only if `A . (Z - M) > 0` at both ends) the mark `Z` is
strictly nearer to the tile than `M`. -/
theorem nearest_mark {S : USq} {n0 n1 M Z : Vec} (h : InBin S n0 n1) (a : Quarter)
    (f0 : 0 < dot (turn a n0) Z - dot (turn a n0) M) (f1 : 0 < dot (turn a n1) Z - dot (turn a n1) M)
    (t0 : ∀ b, b ≠ .r0 → dot (turn b (turn a n0)) (centre S) - dot (turn a n0) (centre S)
      < dot (turn b (turn a n0)) Z - dot (turn a n0) M)
    (t1 : ∀ b, b ≠ .r0 → dot (turn b (turn a n1)) (centre S) - dot (turn a n1) (centre S)
      < dot (turn b (turn a n1)) Z - dot (turn a n1) M) :
    distance S ![Z.1, Z.2] < distance S ![M.1, M.2] := by
  obtain ⟨b, α, β, hα, hβ, hc⟩ := h
  have uc : (comb α β n0 n1).1 ^ 2 + (comb α β n0 n1).2 ^ 2 = 1 := by rw [← hc, turn_unit]; exact dir_unit S
  have pos := coeff_pos hα hβ uc
  obtain ⟨i, hi⟩ := turn_comp a b (dir S)
  have all : ∀ b, dot (turn b (turn a (comb α β n0 n1))) (centre S) - dot (turn b (turn a (comb α β n0 n1))) Z
      < dot (turn a (comb α β n0 n1)) (centre S) - dot (turn a (comb α β n0 n1)) M := by
    intro b
    rw [turn_comb a, dot_turn_comb, dot_turn_comb, dot_comb_left, dot_comb_left]
    by_cases hb : b = .r0
    · subst hb
      have k := comb_pos hα hβ pos f0 f1
      have r : ∀ v : Vec, turn Quarter.r0 v = v := fun v => rfl
      simp only [r]
      linarith
    · have k := comb_pos hα hβ pos (sub_pos.mpr (t0 b hb)) (sub_pos.mpr (t1 b hb))
      linarith
  rw [distance_turn S i Z, distance_turn S i M, ← hi, hc, dot_sub, det_sub, dot_sub, det_sub]
  generalize turn a (comb α β n0 n1) = c at *
  have g0 := all .r0
  have g1 := all .r1
  have g2 := all .r2
  have g3 := all .r3
  have top := neg_le_abs (dot c M - dot c (centre S))
  refine lt_of_lt_of_le (max_lt ?_ ?_) (le_max_left _ _)
  · refine lt_of_lt_of_le ?_ top
    simp only [turn, dot, det] at g0 g1 g2 g3 ⊢
    exact abs_lt.mpr ⟨by linarith, by linarith⟩
  · refine lt_of_lt_of_le ?_ top
    simp only [turn, dot, det] at g0 g1 g2 g3 ⊢
    exact abs_lt.mpr ⟨by linarith, by linarith⟩

/-! ## 6. R4, the cut (function `removeOpen`) -/

/-- `v = r k` with `k` in `K` and `r ≥ 0`: the cone over `K`. -/
def InCone (K : Set Vec) (v : Vec) (r : ℝ) : Prop := 0 ≤ r ∧ ∃ k ∈ K, v = r • k

theorem InCone.add {K : Set Vec} (hK : Convex ℝ K) {v w : Vec} {r s : ℝ} (h1 : InCone K v r) (h2 : InCone K w s) :
    InCone K (v + w) (r + s) := by
  obtain ⟨hr, k, hk, rfl⟩ := h1
  obtain ⟨hs, l, hl, rfl⟩ := h2
  refine ⟨add_nonneg hr hs, ?_⟩
  rcases eq_or_lt_of_le (add_nonneg hr hs) with h0 | h0
  · have r0 : r = 0 := by linarith
    have s0 : s = 0 := by linarith
    exact ⟨k, hk, by rw [r0, s0]; simp⟩
  · have ne : r + s ≠ 0 := h0.ne'
    have e0 : r / (r + s) + s / (r + s) = 1 := by rw [← add_div, div_self ne]
    have e1 : (r + s) * (r / (r + s)) = r := by rw [mul_comm]; exact div_mul_cancel₀ r ne
    have e2 : (r + s) * (s / (r + s)) = s := by rw [mul_comm]; exact div_mul_cancel₀ s ne
    refine ⟨(r / (r + s)) • k + (s / (r + s)) • l, hK hk hl (div_nonneg hr h0.le) (div_nonneg hs h0.le) e0, ?_⟩
    rw [smul_add, smul_smul, smul_smul, e1, e2]

theorem InCone.smul {K : Set Vec} {v : Vec} {r t : ℝ} (h : InCone K v r) (ht : 0 ≤ t) : InCone K (t • v) (t * r) := by
  obtain ⟨hr, k, hk, rfl⟩ := h
  exact ⟨mul_nonneg ht hr, k, hk, by rw [smul_smul]⟩

/-- Crossing point of the segment `a b` with the line `n . p = c`, times `n . b - n . a`. -/
def crossing (n : Vec) (c : ℝ) (a b : Vec) : Vec := (dot n b - c) • a + (c - dot n a) • b

/-- One half-plane: a point of the hull of `V` with `n . x ≥ c` lies in every convex set that holds the points of `V` with
`n . v ≥ c` and the crossing points of the pairs. -/
theorem cut_plane {V K : Set Vec} {n x : Vec} {c : ℝ} (hx : x ∈ convexHull ℝ V) (hc : c ≤ dot n x) (hK : Convex ℝ K)
    (keep : ∀ v ∈ V, c ≤ dot n v → v ∈ K)
    (cross : ∀ a ∈ V, ∀ b ∈ V, dot n a < c → c ≤ dot n b → InCone K (crossing n c a b) (dot n b - dot n a)) : x ∈ K := by
  have lin : ∀ (s t : ℝ) (p q : Vec), dot n (s • p + t • q) = s * dot n p + t * dot n q := by
    intro s t p q
    simp only [dot, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul]; ring
  have conv_ge : Convex ℝ {v : Vec | c ≤ dot n v} := by
    intro p hp q hq s t hs ht hst
    simp only [Set.mem_setOf_eq] at hp hq ⊢
    rw [lin]
    have one : s * c + t * c = c := by rw [← add_mul, hst, one_mul]
    linarith [mul_le_mul_of_nonneg_left hp hs, mul_le_mul_of_nonneg_left hq ht]
  have conv_lt : Convex ℝ {v : Vec | dot n v < c} := by
    intro p hp q hq s t hs ht hst
    simp only [Set.mem_setOf_eq] at hp hq ⊢
    rw [lin]
    have one : s * c + t * c = c := by rw [← add_mul, hst, one_mul]
    rcases eq_or_lt_of_le hs with h0 | h0
    · have t1 : t = 1 := by linarith
      rw [← h0, t1]; linarith
    · linarith [mul_lt_mul_of_pos_left hp h0, mul_le_mul_of_nonneg_left hq.le ht]
  -- first the point below the line, then the point above it
  have step1 : ∀ b ∈ V, c ≤ dot n b → ∀ q ∈ convexHull ℝ {v ∈ V | dot n v < c},
      InCone K (crossing n c q b) (dot n b - dot n q) := by
    intro b hb hbc
    refine convexHull_min (t := {q | InCone K (crossing n c q b) (dot n b - dot n q)}) ?_ ?_
    · rintro a ⟨ha, hac⟩
      exact cross a ha b hb hac hbc
    · intro q1 h1 q2 h2 s t hs ht hst
      have k := InCone.add hK (InCone.smul h1 hs) (InCone.smul h2 ht)
      have e1 : s • crossing n c q1 b + t • crossing n c q2 b = crossing n c (s • q1 + t • q2) b := by
        unfold crossing
        rw [lin]
        refine Prod.ext ?_ ?_
        · simp only [Prod.fst_add, Prod.smul_fst, smul_eq_mul]
          linear_combination c * b.1 * hst
        · simp only [Prod.snd_add, Prod.smul_snd, smul_eq_mul]
          linear_combination c * b.2 * hst
      have e2 : s * (dot n b - dot n q1) + t * (dot n b - dot n q2) = dot n b - dot n (s • q1 + t • q2) := by
        rw [lin]; linear_combination dot n b * hst
      rw [e1, e2] at k
      exact k
  have step2 : ∀ q ∈ convexHull ℝ {v ∈ V | dot n v < c}, ∀ p ∈ convexHull ℝ {v ∈ V | c ≤ dot n v},
      InCone K (crossing n c q p) (dot n p - dot n q) := by
    intro q hq
    refine convexHull_min (t := {p | InCone K (crossing n c q p) (dot n p - dot n q)}) ?_ ?_
    · rintro b ⟨hb, hbc⟩
      exact step1 b hb hbc q hq
    · intro p1 h1 p2 h2 s t hs ht hst
      have k := InCone.add hK (InCone.smul h1 hs) (InCone.smul h2 ht)
      have e1 : s • crossing n c q p1 + t • crossing n c q p2 = crossing n c q (s • p1 + t • p2) := by
        unfold crossing
        rw [lin]
        refine Prod.ext ?_ ?_
        · simp only [Prod.fst_add, Prod.smul_fst, smul_eq_mul]
          linear_combination -(c * q.1) * hst
        · simp only [Prod.snd_add, Prod.smul_snd, smul_eq_mul]
          linear_combination -(c * q.2) * hst
      have e2 : s * (dot n p1 - dot n q) + t * (dot n p2 - dot n q) = dot n (s • p1 + t • p2) - dot n q := by
        rw [lin]; linear_combination -(dot n q) * hst
      rw [e1, e2] at k
      exact k
  have above : convexHull ℝ {v ∈ V | c ≤ dot n v} ⊆ K := convexHull_min (fun v hv => keep v hv.1 hv.2) hK
  have high : convexHull ℝ {v ∈ V | c ≤ dot n v} ⊆ {v : Vec | c ≤ dot n v} := convexHull_min (fun v hv => hv.2) conv_ge
  have low : convexHull ℝ {v ∈ V | dot n v < c} ⊆ {v : Vec | dot n v < c} := convexHull_min (fun v hv => hv.2) conv_lt
  have split : V = {v ∈ V | c ≤ dot n v} ∪ {v ∈ V | dot n v < c} := by
    ext v
    simp only [Set.mem_union, Set.mem_setOf_eq]
    constructor
    · intro hv
      rcases le_or_gt c (dot n v) with h | h
      · exact Or.inl ⟨hv, h⟩
      · exact Or.inr ⟨hv, h⟩
    · rintro (h | h) <;> exact h.1
  rcases Set.eq_empty_or_nonempty {v ∈ V | dot n v < c} with e | hlow
  · rw [split, e, Set.union_empty] at hx
    exact above hx
  rcases Set.eq_empty_or_nonempty {v ∈ V | c ≤ dot n v} with e | hhigh
  · rw [split, e, Set.empty_union] at hx
    have k : dot n x < c := low hx
    linarith
  rw [split, convexHull_union hhigh hlow, mem_convexJoin] at hx
  obtain ⟨p, hp, q, hq, s, t, hs, ht, hst, rfl⟩ := hx
  have hpc : c ≤ dot n p := high hp
  have hqc : dot n q < c := low hq
  rw [lin] at hc
  have one : s * c + t * c = c := by rw [← add_mul, hst, one_mul]
  rcases eq_or_lt_of_le hpc with h0 | h0
  · -- `p` on the line: then `x = p`
    have t0 : t = 0 := by
      by_contra hne
      have tpos : 0 < t := lt_of_le_of_ne ht (Ne.symm hne)
      have sp : s * dot n p = s * c := by rw [← h0]
      linarith [mul_lt_mul_of_pos_left hqc tpos]
    have s1 : s = 1 := by linarith
    rw [t0, s1, one_smul, zero_smul, add_zero]
    exact above hp
  · have k1 : InCone K ((s * dot n p + t * dot n q - c) • p) (s * dot n p + t * dot n q - c) :=
      ⟨by linarith, p, above hp, rfl⟩
    have k := InCone.add hK k1 (InCone.smul (step2 q hq p hp) ht)
    have e1 : (s * dot n p + t * dot n q - c) • p + t • crossing n c q p = (dot n p - c) • (s • p + t • q) := by
      unfold crossing
      refine Prod.ext ?_ ?_
      · simp only [Prod.fst_add, Prod.smul_fst, smul_eq_mul]
        linear_combination c * p.1 * hst
      · simp only [Prod.snd_add, Prod.smul_snd, smul_eq_mul]
        linear_combination c * p.2 * hst
    have e2 : s * dot n p + t * dot n q - c + t * (dot n p - dot n q) = dot n p - c := by
      linear_combination dot n p * hst
    rw [e1, e2] at k
    obtain ⟨_, w, hw, ew⟩ := k
    have pos : dot n p - c ≠ 0 := (sub_pos.mpr h0).ne'
    have xw : s • p + t • q = w := smul_right_injective Vec pos ew
    rw [xw]
    exact hw

/-- **R4.** `R` = the open region `nj j . p < cj j` for all `j`. A point `x` of the hull of `V` outside `R` lies in every convex set that
holds the points of `V` outside `R` and, for `a` in `R` and `b` outside, the point `a + (u/v) (b - a)` with the code's `u/v`: the least
`z/(w+z)` over the planes with `w = nj j . b - cj j > 0`, `z = cj j - nj j . a` (`u = v = 1` if there is none). The code uses only the
edges `a b` of a convex polygon; this theorem is about all pairs. -/
theorem remove_open {J : Type*} {V K : Set Vec} {nj : J → Vec} {cj : J → ℝ} {x : Vec} (hx : x ∈ convexHull ℝ V)
    (hK : Convex ℝ K) (out : ∃ j, cj j ≤ dot (nj j) x) (keep : ∀ v ∈ V, (∃ j, cj j ≤ dot (nj j) v) → v ∈ K)
    (exit : ∀ a ∈ V, ∀ b ∈ V, (∀ j, dot (nj j) a < cj j) → (∃ j, cj j ≤ dot (nj j) b) →
      ∃ u v : ℝ, 0 ≤ u ∧ 0 < v ∧
        (∀ j, cj j < dot (nj j) b → u * (dot (nj j) b - dot (nj j) a) ≤ (cj j - dot (nj j) a) * v) ∧
        (1 - u / v) • a + (u / v) • b ∈ K) : x ∈ K := by
  obtain ⟨j, hj⟩ := out
  refine cut_plane hx hj hK (fun v hv h => keep v hv ⟨j, h⟩) ?_
  intro a ha b hb hac hbc
  have hb' := keep b hb ⟨j, hbc⟩
  generalize hfa : dot (nj j) a = fa at *
  generalize hfb : dot (nj j) b = fb at *
  have pos : 0 < fb - fa := by linarith
  have shape : crossing (nj j) (cj j) a b = (fb - cj j) • a + (cj j - fa) • b := by
    unfold crossing; rw [hfa, hfb]
  rw [shape]
  by_cases hin : ∀ i, dot (nj i) a < cj i
  · obtain ⟨u, v, hu, hv, hmin, hq⟩ := exit a ha b hb hin ⟨j, by rw [hfb]; exact hbc⟩
    rcases eq_or_lt_of_le hbc with e0 | e0
    · refine ⟨pos.le, b, hb', ?_⟩
      rw [← e0, sub_self, zero_smul, zero_add]
    · have hm := hmin j (by rw [hfb]; exact e0)
      rw [hfa, hfb] at hm
      generalize ht : u / v = τ at *
      have hv' : v ≠ 0 := hv.ne'
      have hτ : τ * (fb - fa) ≤ cj j - fa := by
        have e : τ * (fb - fa) * v = u * (fb - fa) := by rw [← ht]; field_simp
        exact le_of_mul_le_mul_right (by rw [e]; exact hm) hv
      have lt1 : τ < 1 := by
        by_contra! h1
        have k := mul_le_mul_of_nonneg_right h1 pos.le
        linarith
      have p1 : 0 < 1 - τ := by linarith
      obtain ⟨r1, hr1⟩ : ∃ r1 : ℝ, r1 * (1 - τ) = fb - cj j := ⟨(fb - cj j) / (1 - τ), div_mul_cancel₀ _ p1.ne'⟩
      have r1pos : 0 ≤ r1 := by
        by_contra! h1
        have k := mul_pos_of_neg_of_neg h1 (by linarith : -(1 - τ) < 0)
        linarith
      have r1le : r1 ≤ fb - fa := by
        refine le_of_mul_le_mul_right (?_ : r1 * (1 - τ) ≤ (fb - fa) * (1 - τ)) p1
        rw [hr1]; linarith
      have k := InCone.add hK (⟨r1pos, _, hq, rfl⟩ : InCone K (r1 • ((1 - τ) • a + τ • b)) r1)
        (⟨by linarith, b, hb', rfl⟩ : InCone K ((fb - fa - r1) • b) (fb - fa - r1))
      have e1 : r1 • ((1 - τ) • a + τ • b) + (fb - fa - r1) • b = (fb - cj j) • a + (cj j - fa) • b := by
        refine Prod.ext ?_ ?_
        · simp only [Prod.fst_add, Prod.smul_fst, smul_eq_mul]
          linear_combination (a.1 - b.1) * hr1
        · simp only [Prod.snd_add, Prod.smul_snd, smul_eq_mul]
          linear_combination (a.2 - b.2) * hr1
      have e2 : r1 + (fb - fa - r1) = fb - fa := by ring
      rw [e1, e2] at k
      exact k
  · push_neg at hin
    have ha' := keep a ha hin
    have k := InCone.add hK (⟨by linarith, a, ha', rfl⟩ : InCone K ((fb - cj j) • a) (fb - cj j))
      (⟨by linarith, b, hb', rfl⟩ : InCone K ((cj j - fa) • b) (cj j - fa))
    have e2 : fb - cj j + (cj j - fa) = fb - fa := by ring
    rw [e2] at k
    exact k


end SqPack.T2.Opus.Rules43

#print axioms SqPack.T2.Opus.Rules43.own_mark
#print axioms SqPack.T2.Opus.Rules43.foreign_mark
#print axioms SqPack.T2.Opus.Rules43.nearest_mark
#print axioms SqPack.T2.Opus.Rules43.chord_row
#print axioms SqPack.T2.Opus.Rules43.chord_column
#print axioms SqPack.T2.Opus.Rules43.no_seven_rows
#print axioms SqPack.T2.Opus.Rules43.no_seven_columns
#print axioms SqPack.T2.Opus.Rules43.cut_plane
#print axioms SqPack.T2.Opus.Rules43.remove_open
