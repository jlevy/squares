-- Not `import SquarePacking`: a plain file importing the whole library maps more files than this
-- container's vm.max_map_count allows (see r1535_two_imports.py). These imports hold every
-- declaration named below.
import SquarePacking.SquareCovering
import SquarePacking.WastedSpace
import SquarePacking.WastedSpace.BelowInteger
import SquarePacking.WastedSpace.Transition
import SquarePacking.WastedSpace.Row
import SquarePacking.Deficiency
import SquarePacking.AddingSquares
import SquarePacking.Orientations

-- Control: the source's guard form (verification/Axioms.lean) must refuse a theorem that
-- rests on sorryAx. The statement is false: N(1) = 1.
theorem r1535_control : SquarePacking.SquareCovering.number ⊤ 1 = 2 := sorry

/-- info: 'r1535_control' depends on axioms:
    [propext, Classical.choice, Quot.sound] -/
#guard_msgs (whitespace := lax) in
#print axioms r1535_control
