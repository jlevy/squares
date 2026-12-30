import SqPack.Draft.R51FastRail

namespace SqPack.Fast51

open Ticket51

structure Slot where
  axis : Bool
  normal : ℕ
  segment : ℕ
  weight : ℕ

abbrev Sites := Bool → ℕ → Fin 4 → Sample

def Slot.rail (low high : End) (grid : ℕ) (sites : Sites) (slot : Slot) : Rail :=
  let corner := sites slot.axis slot.normal
  ⟨slot.axis,slot.normal,slot.segment,slot.weight,
    low.bill grid slot.segment (corner 0), low.bill grid slot.segment (corner 1),
    low.bill grid slot.segment (corner 2), low.bill grid slot.segment (corner 3),
    high.bill grid slot.segment (corner 0), high.bill grid slot.segment (corner 1),
    high.bill grid slot.segment (corner 2), high.bill grid slot.segment (corner 3)⟩

theorem first_bill (low high : End) (grid : ℕ) (sites : Sites) (slot : Slot) (site : Fin 4) :
    (slot.rail low high grid sites).first site = low.bill grid slot.segment (sites slot.axis slot.normal site) := by
  fin_cases site <;> rfl

theorem last_bill (low high : End) (grid : ℕ) (sites : Sites) (slot : Slot) (site : Fin 4) :
    (slot.rail low high grid sites).last site = high.bill grid slot.segment (sites slot.axis slot.normal site) := by
  fin_cases site <;> rfl

theorem slots_ok (leaf : Leaf) (fee : Fin 3 → ℚ) (low high : End) (lo : Calibrated low leaf.lo fee) (hi : Calibrated high leaf.hi fee)
    (grid : ℕ) (positive : 0 < grid) (sites : Sites) (slots : List Slot)
    (matched : ∀ slot ∈ slots, Matched leaf slot.axis slot.normal grid (sites slot.axis slot.normal)) :
    ∀ rail ∈ slots.map (Slot.rail low high grid sites), RailOK leaf fee rail := by
  intro rail mem
  obtain ⟨slot,listed,rfl⟩ := List.mem_map.mp mem
  exact natural_rail leaf fee low high lo hi grid positive _ _ (matched slot listed)
    (fun site => (first_bill ..).le) (fun site => (last_bill ..).le)

def total (params : End) (grid : ℕ) (sites : Sites) (slots : List Slot) (site : Fin 4) (upper : Bool) :=
  (slots.map fun slot => slot.weight * (if upper then params.stop else params.start) grid slot.segment (sites slot.axis slot.normal site)).sum

def net (params : End) (grid den : ℕ) (sites : Sites) (slots : List Slot) (site : Fin 4) : ℚ :=
  ((total params grid sites slots site true : ℚ)-(total params grid sites slots site false : ℚ))/params.scale grid/10/den

theorem net_eq (low high params : End) (grid den : ℕ) (sites : Sites) (slots : List Slot) (site : Fin 4) (pick : Rail → ℚ)
    (bills : ∀ slot : Slot, pick (slot.rail low high grid sites) = params.bill grid slot.segment (sites slot.axis slot.normal site)) :
    ratSum den (slots.map (Slot.rail low high grid sites)) pick = net params grid den sites slots site := by
  induction slots with
  | nil => simp [ratSum,net,total]
  | cons head tail ih =>
    change (head.weight : ℚ)/den * pick (head.rail low high grid sites) + ratSum den (tail.map (Slot.rail low high grid sites)) pick = _
    rw [ih,bills]
    simp only [net,total,List.map_cons,List.sum_cons,Nat.cast_add,Nat.cast_mul,Bool.false_eq_true,if_false,if_true,End.bill,End.read]
    ring

theorem first_net (low high : End) (grid den : ℕ) (sites : Sites) (slots : List Slot) (site : Fin 4) :
    ratSum den (slots.map (Slot.rail low high grid sites)) (fun rail => rail.first site) = net low grid den sites slots site :=
  net_eq low high low grid den sites slots site _ (fun slot => first_bill low high grid sites slot site)

theorem last_net (low high : End) (grid den : ℕ) (sites : Sites) (slots : List Slot) (site : Fin 4) :
    ratSum den (slots.map (Slot.rail low high grid sites)) (fun rail => rail.last site) = net high grid den sites slots site :=
  net_eq low high high grid den sites slots site _ (fun slot => last_bill low high grid sites slot site)

#print axioms slots_ok
#print axioms first_net
#print axioms last_net

end SqPack.Fast51
