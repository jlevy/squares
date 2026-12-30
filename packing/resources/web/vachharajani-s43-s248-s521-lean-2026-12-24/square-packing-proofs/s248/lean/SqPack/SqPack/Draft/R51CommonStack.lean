import SqPack.Draft.R51CommonBand
import SqPack.Draft.R50Bend

open MeasureTheory Set

noncomputable section

namespace SqPack.Common51

open Chord49 Leaf50 Bend50

theorem ofReal_sum_le {index : Type*} (terms : index → ℝ) (keys : Finset index) :
    ENNReal.ofReal (∑ key ∈ keys, terms key) ≤ ∑ key ∈ keys, ENNReal.ofReal (terms key) := by
  classical
  induction keys using Finset.induction_on with
  | empty => simp
  | @insert key rest fresh ih =>
    simp only [Finset.sum_insert fresh]
    exact ENNReal.ofReal_add_le.trans (add_le_add le_rfl ih)

theorem moving_stack {count pieces : ℕ} (tile : USq) (east north : ℕ) (weights base : Fin count → ℝ)
    (low high : Fin pieces → ℝ) (cost : Fin pieces → Fin count → ℝ)
    (ordered : ∀ first last, first < last → high first ≤ low last)
    (paid : ∀ idx, ENNReal.ofReal (mix weights (cost idx)) ≤ volume (layer tile east north
      (mix weights base + low idx) (mix weights base + high idx))) :
    ENNReal.ofReal (mix weights (fun site => ∑ idx, cost idx site)) ≤
      volume (tile.closedSet ∩ Board49.cellAt east north) := by
  have eqSum : mix weights (fun site => ∑ idx, cost idx site) = ∑ idx, mix weights (cost idx) := by
    simp only [mix, Finset.mul_sum]
    exact Finset.sum_comm
  have before (first last : Fin pieces) (order : first < last) :
      Disjoint (Ico (mix weights base + low first) (mix weights base + high first))
        (Ico (mix weights base + low last) (mix weights base + high last)) :=
    Set.disjoint_left.mpr fun _ one two => (not_lt_of_ge two.1)
      (one.2.trans_le (add_le_add le_rfl (ordered first last order)))
  rw [eqSum]
  exact (ofReal_sum_le _ _).trans (sum_slabs tile east north _ _
    (fun first last ne => (lt_or_gt_of_ne ne).elim (before first last) (fun after => (before last first after).symm)) _ paid)

theorem moving_vertex_total {count : ℕ} (weights pixel first last : Fin count → ℝ) (base ratio : ℝ)
    (positive : ∀ site, 0 ≤ weights site) (unit : ∑ site, weights site = 1)
    (start : 0 ≤ ratio) (stop : ratio ≤ 1)
    (lo : ∀ site, 1 ≤ base + pixel site + first site) (hi : ∀ site, 1 ≤ base + pixel site + last site) :
    1 ≤ base + mix weights pixel + mix weights (fun site => blend ratio (first site) (last site)) := by
  let rail := fun site => blend ratio (first site) (last site)
  have localBill (site) : 1 ≤ pixel site + rail site + base := by
    have one := lo site
    have two := hi site
    have funded : 1 - (base + pixel site) ≤ rail site := blend_ge start stop (by linarith) (by linarith)
    linarith
  have allPaid := vertex_floor weights _ 1 positive unit localBill
  have affine := mix_line weights pixel rail unit 1 1 base
  simp only [one_mul] at affine
  rw [affine] at allPaid
  change 1 ≤ base + mix weights pixel + mix weights rail
  linarith

#print axioms moving_stack
#print axioms moving_vertex_total

end SqPack.Common51
