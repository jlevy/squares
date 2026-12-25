import SqPack.T5.Opus.NativeCore3
import SqPack.Draft.R53PixelBank

/-!
Team 5, Opus seat, round 4 (third checker: ticks of 1/163840).  SOUNDNESS OF THE COMPILED CHECKER, PART 2: THE PIXELS.
Panels that pass `cellOK` are a `Pixel53.Receipt` in moving natural form (the hypotheses of the reviewer's `pixel_sound`),
and the two sums of the checker are the receipts' areas.
-/

noncomputable section

namespace SqPack.T5.Opus.Native3

open Ticket51 Common51 Panel53 Pixel53

theorem sites_all (f : Fin 4 → Bool) (ok : sites f = true) : ∀ i, f i = true := by
  simp only [sites, Bool.and_eq_true] at ok
  obtain ⟨⟨⟨h0, h1⟩, h2⟩, h3⟩ := ok
  intro i
  match i with
  | 0 => exact h0
  | 1 => exact h1
  | 2 => exact h2
  | 3 => exact h3

/-- The natural panel of the library. -/
def Pan.toN (p : Pan) : PanelN :=
  ⟨p.low, p.high, fun i => (p.side i).l0, fun i => (p.side i).r0, fun i => (p.side i).l1, fun i => (p.side i).r1⟩

theorem pt_corner (a b cx cy east north x y : ℕ)
    (ok : ptOK a b (a * a + b * b) (east * 41943040) ((east + 1) * 41943040) (north * 41943040) ((north + 1) * 41943040)
      (a * cx + b * cy) (a * cy) (b * cx) x y = true) : CornerN 41943040 a b cx cy east north x y := by
  simp only [ptOK, Bool.and_eq_true, decide_eq_true_eq] at ok
  obtain ⟨⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5, h6⟩, h7, h8⟩ := ok
  exact ⟨h1, h2, h3, h4, by linarith only [h5], by linarith only [h6], by linarith only [h7], by linarith only [h8]⟩

theorem site_corners (a b cx cy east north st : ℕ) (i : Fin 4) : ∀ pans : List Pan,
    siteOK a b (a * a + b * b) (east * 41943040) ((east + 1) * 41943040) (north * 41943040) ((north + 1) * 41943040)
      (a * cx + b * cy) (a * cy) (b * cx) st i pans = true → ∀ p ∈ pans,
    CornerN 41943040 a b cx cy east north (p.side i).l0 (st + p.low) ∧
      CornerN 41943040 a b cx cy east north (p.side i).r0 (st + p.low) ∧
      CornerN 41943040 a b cx cy east north (p.side i).l1 (st + p.high) ∧
      CornerN 41943040 a b cx cy east north (p.side i).r1 (st + p.high)
  | [], _, _, mem => by cases mem
  | head :: rest, ok, p, mem => by
    simp only [siteOK, Bool.and_eq_true] at ok
    obtain ⟨⟨⟨⟨c1, c2⟩, c3⟩, c4⟩, later⟩ := ok
    rcases List.mem_cons.mp mem with same | there
    · subst same
      exact ⟨pt_corner _ _ _ _ _ _ _ _ c1, pt_corner _ _ _ _ _ _ _ _ c2, pt_corner _ _ _ _ _ _ _ _ c3,
        pt_corner _ _ _ _ _ _ _ _ c4⟩
    · exact site_corners a b cx cy east north st i rest later p there

theorem order_low : ∀ pans : List Pan, orderOK pans = true → ∀ p ∈ pans, p.low < p.high
  | [], _, _, mem => by cases mem
  | head :: rest, ok, p, mem => by
    simp only [orderOK, Bool.and_eq_true, decide_eq_true_eq] at ok
    rcases List.mem_cons.mp mem with same | there
    · subst same
      exact ok.1.1
    · exact order_low rest ok.2 p there

theorem order_pairs : ∀ pans : List Pan, orderOK pans = true → pans.Pairwise (fun p q => p.high ≤ q.low)
  | [], _ => List.Pairwise.nil
  | head :: rest, ok => by
    simp only [orderOK, Bool.and_eq_true, decide_eq_true_eq] at ok
    refine List.Pairwise.cons ?_ (order_pairs rest ok.2)
    intro q mem
    exact of_decide_eq_true (List.all_eq_true.mp ok.1.2 q mem)

/-- The coordinates of a box: panels in 1/41943040, a tick is 256 of them. -/
def coordOf (c : Chart) (x0 x1 y0 y1 : ℕ) : Coordinates :=
  ⟨41943040, c.a, c.b, fun i => sx x0 x1 i * 256, fun i => sy y0 y1 i * 256⟩

/-- The receipt of a cell. -/
def Cell.receipt (z : Cell) : Receipt := .moving z.start (z.pans.map Pan.toN)

theorem receipt_ok (c : Chart) (leaf : Leaf) (frame : Frame) (x0 x1 y0 y1 : ℕ) (it : Item)
    (ok : cellOK c x0 x1 y0 y1 it = true) :
    it.z.receipt.OK leaf frame (coordOf c x0 x1 y0 y1) it.key.1 it.key.2 := by
  unfold cellOK at ok
  rw [Bool.and_eq_true] at ok
  obtain ⟨order, all⟩ := ok
  have each := sites_all _ all
  refine ⟨fun idx => ?_, ?_⟩
  · have mem : (it.z.pans.map Pan.toN).get idx ∈ it.z.pans.map Pan.toN := List.get_mem _ _
    obtain ⟨p, listed, same⟩ := List.mem_map.mp mem
    rw [← same]
    exact ⟨order_low _ order p listed, fun site => site_corners _ _ _ _ _ _ _ site _ (each site) p listed⟩
  · have pairs : (it.z.pans.map Pan.toN).Pairwise (fun p q => p.high ≤ q.low) := by
      rw [List.pairwise_map]
      exact order_pairs _ order
    intro first last before
    exact List.pairwise_iff_getElem.mp pairs first.1 last.1 first.2 last.2 before

theorem plus_map (i : Fin 4) : ∀ pans : List Pan,
    ((pans.map Pan.toN).map fun p => (p.high - p.low) * (p.right0 i + p.right1 i)).sum = plus i pans
  | [] => rfl
  | p :: rest => by
    simp only [List.map_cons, List.sum_cons, plus]
    rw [plus_map i rest]
    rfl

theorem minus_map (i : Fin 4) : ∀ pans : List Pan,
    ((pans.map Pan.toN).map fun p => (p.high - p.low) * (p.left0 i + p.left1 i)).sum = minus i pans
  | [] => rfl
  | p :: rest => by
    simp only [List.map_cons, List.sum_cons, minus]
    rw [minus_map i rest]
    rfl

theorem plus_sum (i : Fin 4) (pans : List Pan) : plusN (pans.map Pan.toN).get i = plus i pans :=
  (Fin.sum_univ_fun_getElem (pans.map Pan.toN) fun p => (p.high - p.low) * (p.right0 i + p.right1 i)).trans (plus_map i pans)

theorem minus_sum (i : Fin 4) (pans : List Pan) : minusN (pans.map Pan.toN).get i = minus i pans :=
  (Fin.sum_univ_fun_getElem (pans.map Pan.toN) fun p => (p.high - p.low) * (p.left0 i + p.left1 i)).trans (minus_map i pans)

theorem area_eq (c : Chart) (x0 x1 y0 y1 : ℕ) (z : Cell) (site : Fin 4) :
    z.receipt.area (coordOf c x0 x1 y0 y1) site =
      ((plus site z.pans : ℚ) - (minus site z.pans : ℚ)) / (2 * 41943040 * 41943040) := by
  show ((plusN (z.pans.map Pan.toN).get site : ℚ) - (minusN (z.pans.map Pan.toN).get site : ℚ)) /
    (2 * ((41943040 : ℕ) : ℚ) * ((41943040 : ℕ) : ℚ)) = _
  rw [plus_sum, minus_sum]
  norm_num

theorem credit_list (cell : ℕ × ℕ → Cell) (ex : ℕ × ℕ → ℕ) (i : Fin 4) : ∀ keys : List (ℕ × ℕ),
    (keys.map fun key => (ex key : ℚ) / ((268435456 : ℕ) : ℚ) *
        (((plus i (cell key).pans : ℚ) - (minus i (cell key).pans : ℚ)) / (2 * 41943040 * 41943040))).sum =
      ((sumPlus i (keys.map fun key => ⟨key, ex key, cell key⟩) : ℚ) -
        (sumMinus i (keys.map fun key => ⟨key, ex key, cell key⟩) : ℚ)) / 944473296573929042739200
  | [] => by simp [sumPlus, sumMinus]
  | key :: rest => by
    simp only [List.map_cons, List.sum_cons, sumPlus, sumMinus]
    rw [credit_list cell ex i rest]
    push_cast
    ring

/-- The credits of the pixels at a corner, as the checker's two sums. -/
theorem credit_eq (c : Chart) (x0 x1 y0 y1 : ℕ) (cell : ℕ × ℕ → Cell) (ex : ℕ × ℕ → ℕ) (keys : List (ℕ × ℕ))
    (nodup : keys.Nodup) (site : Fin 4) :
    ∑ key ∈ keys.toFinset, (ex key : ℚ) / ((268435456 : ℕ) : ℚ) * (cell key).receipt.area (coordOf c x0 x1 y0 y1) site =
      ((sumPlus site (keys.map fun key => ⟨key, ex key, cell key⟩) : ℚ) -
        (sumMinus site (keys.map fun key => ⟨key, ex key, cell key⟩) : ℚ)) / 944473296573929042739200 := by
  rw [List.sum_toFinset _ nodup, ← credit_list cell ex site keys]
  simp only [area_eq]

#print axioms receipt_ok
#print axioms credit_eq

end SqPack.T5.Opus.Native3
