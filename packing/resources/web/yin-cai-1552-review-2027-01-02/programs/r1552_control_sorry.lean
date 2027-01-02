import SquarePackingAsymptotic

-- Control 1: the axiom print must name sorryAx for a theorem closed by sorry. The statement
-- is false: two unit squares do not fit in the open unit box (r1552_instances.lean, I5).
theorem r1552_control : SquarePacking.RoomCalculus.Fits 2 (SquarePacking.RoomCalculus.box 0 0 1 1) := sorry

#print axioms r1552_control
