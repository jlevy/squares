import SquarePacking
open SquarePacking

-- instances of the theorem of record at the ends of T-084's held range, and k = 2.
example : minimumSide 3 = 2 := by simpa using StripMeasure.minimumSide_sq_sub_one (k := 2) (by norm_num)
example : minimumSide 8 = 3 := by simpa using StripMeasure.minimumSide_sq_sub_one (k := 3) (by norm_num)
example : minimumSide 323 = 18 := by simpa using StripMeasure.minimumSide_sq_sub_one (k := 18) (by norm_num)
