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

/-!
Statements and definitions of the covering development at 098ae00, printed from the built
library. Each named theorem is printed twice: as Lean prints it by default, and with the
types of coercions and numerals shown, so that an exponent such as `3 / 5` is seen to be a
real number and not a natural-number quotient.

  lake env lean r1535_statements.lean
-/

open SquarePacking SquarePacking.SquareCovering

section plain
#check @number_le_iff
#check @number_attained
#check @area_le_number
#check @number_le_grid
#check @number_integer
#check @number_zero
#check @side_attained
#check @number_le_iff_le_side
#check @enlargement_isLeast
#check @enlargement_stable
#check @number_right
#check @enlargement_isLeast_side
#check @side_eq_integer_iff
#check @excess_le_grid_gap
#check @three_orientation_upper
#check @excess_three_fifths_upper
#check @excess_three_fifths_isBigO
#check @excess_quadratic_lower
#check @excess_away_from_next_integer
#check @excess_gap
#check @Profile.first
#check @Profile.middle
#check @Profile.last
#check @Profile.transitions
#check @profile_upper
#check @profile_lower
#check @grid_order
#check @profile_theta
#check @one_le_extra
#check @extra_upper
#check @extra_sqrt_lower
#check @extra_lower
#check @extra_theta
#check @extra_not_sqrt
#check @side_stable
#check @half_integer
#check @sharp_upper
#check @sharp_upper_relative
#check @sharp_lower
#check @sharp_relative
#check @sharp_additive
#check @excess_le_waste
#check @waste_le_excess
#check @half_integer_comparison
#check @moving_fraction_excess_limit
#check @fraction_excess_relative
#check @Sharp.coefficient_eq_twice
#check @fraction_comparison
#check @half_integer_asymptotics
#check @relative_comparison
#check @inverse_square_waste
#check @inverse_square_contrast
#check @extra_limit
#check @extra_asymptotic
#check @grid_thresholds
#check @extra_equivalent_area
#check @side_relative_limit
#check @side_additive
#check @deletion_bounds
#check @few_deletions
#check @one_deletion
#check @WastedSpace.first_extra_limit
#check @WastedSpace.critical_count_limit
#check @WastedSpace.moving_fraction_waste_limits
#check @WastedSpace.BelowInteger.relative_waste
#check @minimumWaste_away_from_integers
#check @WastedSpace.minimumWaste_three_fifths_upper
end plain

section typed
set_option pp.coercions.types true
set_option pp.numericTypes true
set_option pp.funBinderTypes true
#check @three_orientation_upper
#check @excess_three_fifths_upper
#check @excess_three_fifths_isBigO
#check @profile_theta
#check @extra_theta
#check @extra_not_sqrt
#check @sharp_upper
#check @sharp_lower
#check @sharp_relative
#check @sharp_additive
#check @excess_le_waste
#check @waste_le_excess
#check @fraction_comparison
#check @half_integer_asymptotics
#check @relative_comparison
#check @inverse_square_contrast
#check @extra_limit
#check @grid_thresholds
#check @extra_equivalent_area
#check @side_additive
#check @deletion_bounds
end typed

section definitions
set_option pp.numericTypes true
#print SquarePacking.Point
#print SquarePacking.rect
#print SquarePacking.UnitSquare
#print SquarePacking.UnitSquare.coord
#print SquarePacking.UnitSquare.closedTile
#print SquarePacking.UnitSquare.openTile
#print SquarePacking.orientation
#print SquarePacking.SquareCovering.Covers
#print SquarePacking.SquareCovering.UsesAtMost
#print SquarePacking.SquareCovering.CanCover
#print SquarePacking.SquareCovering.number
#print SquarePacking.SquareCovering.excess
#print SquarePacking.SquareCovering.side
#print SquarePacking.SquareCovering.enlargement
#print SquarePacking.SquareCovering.extra
#print SquarePacking.SquareCovering.envelope
#print SquarePacking.SquareCovering.profile
#print SquarePacking.SquareCovering.Sharp.coefficient
#print SquarePacking.SquareCovering.Inverse.q
#print SquarePacking.SquareCovering.Inverse.offset
#print SquarePacking.SquareCovering.Inverse.gap
#print SquarePacking.SquareCovering.Inverse.unitScale
#print SquarePacking.SquareCovering.Inverse.scale
#print SquarePacking.SquareCovering.sideCorrection
#print SquarePacking.SquareCovering.deletionScale
#print SquarePacking.Packing
#print SquarePacking.packingNumber
#print SquarePacking.minimumWaste
#print SquarePacking.feasibleSides
#print SquarePacking.minimumSide
#print SquarePacking.integerDistance
#print SquarePacking.WastedSpace.FourAngles.sideCoefficient
#print SquarePacking.WastedSpace.FourAngles.scaleFactor
#print SquarePacking.WastedSpace.FourAngles.coefficientAt
end definitions
