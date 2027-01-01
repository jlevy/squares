import SquarePacking.WastedSpace.TwoSided

-- Control: the source's guard form (verification/Axioms.lean) must refuse a theorem that
-- rests on sorryAx. The statement is false: nu(1, 1) = 0 (r1543_instances_1543.lean, R5).
theorem r1543_control : SquarePacking.strictRectPackingNumber 1 1 = 1 := sorry

/-- info: 'r1543_control' depends on axioms:
    [propext, Classical.choice, Quot.sound] -/
#guard_msgs (whitespace := lax) in
#print axioms r1543_control
