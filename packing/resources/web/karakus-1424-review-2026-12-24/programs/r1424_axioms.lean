/- For the review of issue 1424: the statements and the axioms of the three theorems, printed by
   the Lean kernel's own commands after the module is built. Run from the root of the pinned
   project with `lake env lean r1424_axioms.lean`. -/
import SquarePacking.Finite.EightDeletions

open SquarePacking SquarePacking.Finite SquarePacking.Finite.EightDeletions

#check @minimumSide_353
#check @minimumSide_392
#check @minimumSide_433
#check @Table.exact_side
#check @SevenDeletions.exists_tilted
#print Table.Covers
#print SevenDeletions.Tilted
#print minimumSide
#print feasibleSides
#print axioms minimumSide_353
#print axioms minimumSide_392
#print axioms minimumSide_433
#print axioms minimumSide_eight_deletions
#print axioms Table.exact_side
#print axioms SevenDeletions.exists_tilted
