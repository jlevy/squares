import SqPack.O1.SelectorWordCover

/-! Exhaustive assembly of interleaved finite tests; neither the grouping nor the join is trusted. -/

namespace H248c0.Glue

def stripe (predicate : Nat → Bool) (groups slots group : Nat) : Bool :=
  (List.range slots).all fun slot => predicate (group + groups * slot)

theorem all_of_stripes {predicate : Nat → Bool} {groups slots : Nat} (positive : 0 < groups)
    (receipts : ∀ group < groups, stripe predicate groups slots group = true) :
    ∀ index < groups * slots, predicate index = true := by
  intro index below
  have slot : index / groups < slots := (Nat.div_lt_iff_lt_mul positive).mpr (by
    simpa only [Nat.mul_comm] using below)
  have paid := List.all_eq_true.mp (receipts (index % groups) (Nat.mod_lt _ positive))
    (index / groups) (List.mem_range.mpr slot)
  simpa only [Nat.mod_add_div] using paid

#print axioms all_of_stripes

end H248c0.Glue
