import SqPack.Draft.R51Slab
import SqPack.Draft.R50Dyadic

open MeasureTheory Set

noncomputable section

namespace SqPack.Ticket51

theorem slab_sum_credit {count : ℕ} (leaf : Leaf) (proper : leaf.Proper) (frame : Frame)
    (frameOK : FrameOK leaf frame) (east north : ℕ) (pieces : Fin count → Slab)
    (valid : ∀ idx, SlabOK leaf frame east north (pieces idx))
    (positive : ∀ idx, 0 ≤ (pieces idx).area)
    (ordered : ∀ first last, first < last → (pieces first).high ≤ (pieces last).low)
    (tile : USq) (turn : ℝ) (inside : Inside leaf tile turn) :
    ENNReal.ofReal (((∑ idx, (pieces idx).area) : ℚ) : ℝ) ≤
      volume (tile.closedSet ∩ Board49.cellAt east north) := by
  let moved (height : ℚ) := (north : ℝ) + (height : ℝ) + (tile.y - (leaf.south : ℝ))
  have dis (first last : Fin count) (before : first < last) :
      Disjoint (Ico (moved (pieces first).low) (moved (pieces first).high))
        (Ico (moved (pieces last).low) (moved (pieces last).high)) := by
    have height : ((pieces first).high : ℝ) ≤ ((pieces last).low : ℝ) := by
      exact_mod_cast ordered first last before
    have sep : moved (pieces first).high ≤ moved (pieces last).low :=
      add_le_add (add_le_add le_rfl height) le_rfl
    exact Set.disjoint_left.mpr fun _ one two => (not_lt_of_ge two.1) (one.2.trans_le sep)
  have disjoint (first last : Fin count) (ne : first ≠ last) :=
    (lt_or_gt_of_ne ne).elim (dis first last) (fun after => (dis last first after).symm)
  rw [Rat.cast_sum, ENNReal.ofReal_sum_of_nonneg (fun idx _ => by exact_mod_cast positive idx)]
  exact Leaf50.sum_slabs tile east north (fun idx => moved (pieces idx).low)
    (fun idx => moved (pieces idx).high) disjoint _
    (fun idx => slab_sound leaf proper frame frameOK east north (pieces idx) (valid idx) tile turn inside)

theorem pixel_collection_credit (tile : USq) (den : ℕ) (extra : ℕ → ℕ → ℕ)
    (keys : Finset (ℕ × ℕ)) (areas : ℕ × ℕ → ℚ)
    (bounded : ∀ key ∈ keys, key.1 < 23 ∧ key.2 < 23)
    (positive : ∀ key ∈ keys, 0 ≤ areas key)
    (paid : ∀ key ∈ keys, ENNReal.ofReal (areas key : ℝ) ≤
      volume (tile.closedSet ∩ Board49.cellAt key.1 key.2)) :
    ENNReal.ofReal (((∑ key ∈ keys, ((extra key.1 key.2 : ℚ) / den) * areas key) : ℚ) : ℝ) ≤
      ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23,
        Board49.ticks den (extra east north) * volume (tile.closedSet ∩ Board49.cellAt east north) := by
  let term (key : ℕ × ℕ) := Board49.ticks den (extra key.1 key.2) *
    volume (tile.closedSet ∩ Board49.cellAt key.1 key.2)
  have first : ENNReal.ofReal (∑ key ∈ keys, (extra key.1 key.2 : ℝ) / den * (areas key : ℝ)) ≤
      ∑ key ∈ keys, term key := by
    rw [ENNReal.ofReal_sum_of_nonneg (fun key mem => mul_nonneg (by positivity)
      (show (0 : ℝ) ≤ (areas key : ℝ) by exact_mod_cast positive key mem))]
    apply Finset.sum_le_sum
    intro key mem
    rw [ENNReal.ofReal_mul (by positivity : (0 : ℝ) ≤ (extra key.1 key.2 : ℝ) / den)]
    exact mul_le_mul le_rfl (paid key mem) zero_le zero_le
  have subset : keys ⊆ Finset.range 23 ×ˢ Finset.range 23 := by
    intro key mem
    simpa only [Finset.mem_product, Finset.mem_range] using bounded key mem
  simp only [Rat.cast_sum, Rat.cast_mul, Rat.cast_div, Rat.cast_natCast]
  have middle : ∑ key ∈ keys, term key ≤ ∑ key ∈ Finset.range 23 ×ˢ Finset.range 23, term key :=
    Finset.sum_le_sum_of_subset subset
  exact first.trans (middle.trans_eq (Finset.sum_product' _ _ (fun east north => term (east,north))))

#print axioms slab_sum_credit
#print axioms pixel_collection_credit

end SqPack.Ticket51
