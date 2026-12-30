import SquarePacking

-- control: the source's guard form must refuse a theorem that rests on sorryAx.
theorem r1144_control : SquarePacking.minimumSide 8 = 4 := sorry

/-- info: 'r1144_control' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs (whitespace := lax) in
#print axioms r1144_control
