/-
r1117 probe B2: the two theorems of issue 1117 as Lean elaborates them, every definition
in their statements' closure, and their axioms. Written by the review lane; it proves
nothing and is compiled against the built project with `lake env lean Probe.lean`.
-/
import SquarePacking

-- The statements as written.
#check @SquarePacking.WastedSpace.halfInteger_three_fifths
#check @SquarePacking.Deficiency.cStar_three_eighths

-- The statements with coercions, numerals and instances shown.
section
set_option pp.coercions.types true
set_option pp.numericTypes true
#check @SquarePacking.WastedSpace.halfInteger_three_fifths
#check @SquarePacking.Deficiency.cStar_three_eighths
end

section
set_option pp.explicit true
#check @SquarePacking.WastedSpace.halfInteger_three_fifths
#check @SquarePacking.Deficiency.cStar_three_eighths
end

-- Every definition in the closure.
#print SquarePacking.Point
#print SquarePacking.rect
#print SquarePacking.UnitSquare
#print SquarePacking.UnitSquare.coord
#print SquarePacking.UnitSquare.closedTile
#print SquarePacking.UnitSquare.openTile
#print SquarePacking.Packing
#print SquarePacking.packingNumber
#print SquarePacking.minimumWaste
#print SquarePacking.feasibleSides
#print SquarePacking.minimumSide
#print SquarePacking.cStar

-- Axioms: the two claimed theorems, then the three the issue does not name.
#print axioms SquarePacking.WastedSpace.halfInteger_three_fifths
#print axioms SquarePacking.Deficiency.cStar_three_eighths
#print axioms SquarePacking.WastedSpace.uniformWaste_three_fifths
#print axioms SquarePacking.WastedSpace.minimumWaste_fixed_fraction_three_fifths
#print axioms SquarePacking.Deficiency.tendsto_minimumWaste_left_cStar
-- Probe B5: W(k) = 0 at integer sides, the source's own lemma.
#check @SquarePacking.minimumWaste_integer
#print axioms SquarePacking.minimumWaste_integer
