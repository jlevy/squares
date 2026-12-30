import SquarePacking
open SquarePacking
#check @StripMeasure.minimumSide_sq_sub_one
#check @StripMeasure.minimumSide_lower
#print axioms StripMeasure.minimumSide_sq_sub_one
#print axioms StripMeasure.minimumSide_lower
#print axioms StripMeasure.rectangle_bound
#print minimumSide
#print feasibleSides
#print Packing
example : minimumSide 8 = 3 := by simpa using StripMeasure.minimumSide_sq_sub_one (k := 3) (by norm_num)
example : minimumSide 323 = 18 := by simpa using StripMeasure.minimumSide_sq_sub_one (k := 18) (by norm_num)
