import SqPack.Draft.R51Section
import SqPack.Draft.R50Dyadic

/-!
Round 51 (Fable).  THE LISTED RAILS INSIDE THE RAIL SUMS OF THE CELLS.

`railTerm S vertical normal segment` is the mass of one rail segment on a set: the density of the
painted board times the length of the set `boardSection`.  `railsOnly_eq`: the rails of the unit
cell `(east, north)` (`Board49.railsOnly`, the rail part of `Board49.cellPhysical`) are the 100
horizontal terms `(10 north + phase, 10 east + q)` and the 100 vertical terms
`(10 east + phase, 10 north + q)`.  `cells_eq`: over the 529 cells this is the sum of all terms
`(vertical, normal, segment)` with `normal, segment < 230`.  `list_le_cells`: a list of DISTINCT
rails in that range carries at most the rails of the cells.  Nothing is assumed.
-/

open MeasureTheory

noncomputable section

namespace SqPack.Ticket51

/-- The mass of one rail segment on a set, in the terms of `Board49.cellPhysical`. -/
def railTerm (S : Set Plane) (vertical : Bool) (normal segment : ℕ) : ENNReal :=
  Board49.normalized (10 * Board49.rail 23 (Board49.railRow (normal / 10) (normal % 10))
    (10 * Board49.column (segment / 10) + segment % 10)) *
    volume (boardSection vertical normal segment S)

theorem railsOnly_eq (east north : ℕ) (S : Set Plane) :
    Board49.railsOnly east north S =
      (∑ phase : Fin 10, ∑ q : Fin 10,
        railTerm S false (10 * north + phase.val) (10 * east + q.val)) +
      ∑ phase : Fin 10, ∑ q : Fin 10,
        railTerm S true (10 * east + phase.val) (10 * north + q.val) := by
  unfold Board49.railsOnly Board49.cellExcess
  have zero : Board49.normalized (100 * Board49.pixel 23 (Board49.column north)
      (Board49.column east) - 100 * Board49.pixel 23 (Board49.column north)
      (Board49.column east)) = 0 := by
    rw [Nat.sub_self]
    unfold Board49.normalized
    simp
  rw [zero, zero_mul, zero_add]
  congr 1
  · refine Finset.sum_congr rfl fun phase _ => Finset.sum_congr rfl fun q _ => ?_
    have hp := phase.isLt
    have hq := q.isLt
    have h1 : (10 * north + phase.val) / 10 = north := by omega
    have h2 : (10 * north + phase.val) % 10 = phase.val := by omega
    have h3 : (10 * east + q.val) / 10 = east := by omega
    have h4 : (10 * east + q.val) % 10 = q.val := by omega
    unfold railTerm boardSection
    rw [h1, h2, h3, h4]
    rfl
  · refine Finset.sum_congr rfl fun phase _ => Finset.sum_congr rfl fun q _ => ?_
    have hp := phase.isLt
    have hq := q.isLt
    have h1 : (10 * east + phase.val) / 10 = east := by omega
    have h2 : (10 * east + phase.val) % 10 = phase.val := by omega
    have h3 : (10 * north + q.val) / 10 = north := by omega
    have h4 : (10 * north + q.val) % 10 = q.val := by omega
    unfold railTerm boardSection
    rw [h1, h2, h3, h4]
    rfl

theorem sum_tens (g : ℕ → ENNReal) (n : ℕ) :
    ∑ k ∈ Finset.range n, ∑ phase : Fin 10, g (10 * k + phase.val) =
      ∑ r ∈ Finset.range (10 * n), g r := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih, show 10 * (n + 1) = 10 * n + 10 by ring,
      Finset.sum_range_add, Finset.sum_range (fun x => g (10 * n + x))]

theorem cells_eq (S : Set Plane) :
    ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, Board49.railsOnly east north S =
      (∑ r ∈ Finset.range (10 * 23), ∑ j ∈ Finset.range (10 * 23), railTerm S false r j) +
      ∑ r ∈ Finset.range (10 * 23), ∑ j ∈ Finset.range (10 * 23), railTerm S true r j := by
  simp only [railsOnly_eq, Finset.sum_add_distrib]
  congr 1
  · calc ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, ∑ phase : Fin 10, ∑ q : Fin 10,
          railTerm S false (10 * north + phase.val) (10 * east + q.val)
        = ∑ east ∈ Finset.range 23, ∑ r ∈ Finset.range (10 * 23), ∑ q : Fin 10,
          railTerm S false r (10 * east + q.val) := by
          refine Finset.sum_congr rfl fun east _ => ?_
          exact sum_tens (fun r => ∑ q : Fin 10, railTerm S false r (10 * east + q.val)) 23
      _ = ∑ r ∈ Finset.range (10 * 23), ∑ east ∈ Finset.range 23, ∑ q : Fin 10,
          railTerm S false r (10 * east + q.val) := Finset.sum_comm
      _ = ∑ r ∈ Finset.range (10 * 23), ∑ j ∈ Finset.range (10 * 23), railTerm S false r j := by
          refine Finset.sum_congr rfl fun r _ => ?_
          exact sum_tens (fun j => railTerm S false r j) 23
  · calc ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, ∑ phase : Fin 10, ∑ q : Fin 10,
          railTerm S true (10 * east + phase.val) (10 * north + q.val)
        = ∑ east ∈ Finset.range 23, ∑ phase : Fin 10, ∑ north ∈ Finset.range 23, ∑ q : Fin 10,
          railTerm S true (10 * east + phase.val) (10 * north + q.val) := by
          refine Finset.sum_congr rfl fun east _ => ?_
          exact Finset.sum_comm
      _ = ∑ east ∈ Finset.range 23, ∑ phase : Fin 10, ∑ j ∈ Finset.range (10 * 23),
          railTerm S true (10 * east + phase.val) j := by
          refine Finset.sum_congr rfl fun east _ => Finset.sum_congr rfl fun phase _ => ?_
          exact sum_tens (fun j => railTerm S true (10 * east + phase.val) j) 23
      _ = ∑ r ∈ Finset.range (10 * 23), ∑ j ∈ Finset.range (10 * 23), railTerm S true r j :=
          sum_tens (fun r => ∑ j ∈ Finset.range (10 * 23), railTerm S true r j) 23

/-- A list of distinct rails with `normal, segment < 230` carries at most the rails of the cells. -/
theorem list_le_cells (S : Set Plane) (ids : List (Bool × ℕ × ℕ)) (nodup : ids.Nodup)
    (inside : ∀ id ∈ ids, id.2.1 < 10 * 23 ∧ id.2.2 < 10 * 23) :
    (ids.map fun id => railTerm S id.1 id.2.1 id.2.2).sum ≤
      ∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, Board49.railsOnly east north S := by
  have all : ∑ id ∈ (Finset.univ : Finset Bool) ×ˢ
        (Finset.range (10 * 23) ×ˢ Finset.range (10 * 23)), railTerm S id.1 id.2.1 id.2.2 =
      (∑ r ∈ Finset.range (10 * 23), ∑ j ∈ Finset.range (10 * 23), railTerm S false r j) +
      ∑ r ∈ Finset.range (10 * 23), ∑ j ∈ Finset.range (10 * 23), railTerm S true r j := by
    rw [Finset.sum_product' (Finset.univ : Finset Bool)
      (Finset.range (10 * 23) ×ˢ Finset.range (10 * 23)) (fun v p => railTerm S v p.1 p.2),
      Fintype.sum_bool, Finset.sum_product' _ _ (fun r j => railTerm S true r j),
      Finset.sum_product' _ _ (fun r j => railTerm S false r j)]
    exact add_comm _ _
  rw [cells_eq, ← all, ← List.sum_toFinset _ nodup]
  apply Finset.sum_le_sum_of_subset
  intro id mem
  have h := inside id (List.mem_toFinset.mp mem)
  simp only [Finset.mem_product, Finset.mem_univ, Finset.mem_range, true_and]
  exact h

#print axioms railsOnly_eq
#print axioms sum_tens
#print axioms cells_eq
#print axioms list_le_cells

end SqPack.Ticket51
