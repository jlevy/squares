import SqPack.Draft.R51BandTicket
import SqPack.Draft.R50Dyadic

open MeasureTheory

noncomputable section

namespace SqPack.Common51

open Chord49

theorem mixed_prices (tile : USq) (weights : Fin 4 → ℝ) (den : ℕ) (extra : ℕ → ℕ → ℕ)
    (keys : Finset (ℕ × ℕ)) (areas : ℕ × ℕ → Fin 4 → ℚ)
    (bounded : ∀ key ∈ keys, key.1 < 23 ∧ key.2 < 23)
    (paid : ∀ key ∈ keys, ENNReal.ofReal (mix weights (fun site => (areas key site : ℝ))) ≤
      volume (tile.closedSet ∩ Board49.cellAt key.1 key.2)) :
    ENNReal.ofReal (mix weights (fun site => ((∑ key ∈ keys,
      (extra key.1 key.2 : ℚ) / den * areas key site : ℚ) : ℝ))) ≤
      ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, Board49.ticks den (extra east north) *
        volume (tile.closedSet ∩ Board49.cellAt east north) := by
  let term (key : ℕ × ℕ) := Board49.ticks den (extra key.1 key.2) *
    volume (tile.closedSet ∩ Board49.cellAt key.1 key.2)
  have interchange : mix weights (fun site => ∑ key ∈ keys, (extra key.1 key.2 : ℝ) / den * (areas key site : ℝ)) =
      ∑ key ∈ keys, (extra key.1 key.2 : ℝ) / den * mix weights (fun site => (areas key site : ℝ)) := by
    unfold mix
    simp only [Finset.mul_sum]
    rw [Finset.sum_comm]
    exact Finset.sum_congr rfl fun key _ => Finset.sum_congr rfl fun site _ => by ring
  simp only [Rat.cast_sum, Rat.cast_mul, Rat.cast_div, Rat.cast_natCast, interchange]
  refine (ofReal_sum_le _ keys).trans ?_
  have first : ∑ key ∈ keys, ENNReal.ofReal ((extra key.1 key.2 : ℝ) / den * mix weights (fun site => (areas key site : ℝ))) ≤
      ∑ key ∈ keys, term key := by
    apply Finset.sum_le_sum
    intro key mem
    rw [ENNReal.ofReal_mul (by positivity : (0 : ℝ) ≤ (extra key.1 key.2 : ℝ) / den)]
    exact mul_le_mul le_rfl (paid key mem) zero_le zero_le
  have subset : keys ⊆ Finset.range 23 ×ˢ Finset.range 23 := by
    intro key mem
    simpa only [Finset.mem_product, Finset.mem_range] using bounded key mem
  have middle : ∑ key ∈ keys, term key ≤ ∑ key ∈ Finset.range 23 ×ˢ Finset.range 23, term key :=
    Finset.sum_le_sum_of_subset subset
  exact first.trans (middle.trans_eq (Finset.sum_product' _ _ (fun east north => term (east,north))))

#print axioms mixed_prices

end SqPack.Common51
