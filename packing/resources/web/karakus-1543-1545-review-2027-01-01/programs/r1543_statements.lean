-- Not `import SquarePacking`: see r1543_axioms.lean.
import SquarePacking.WastedSpace.TwoSided
import SquarePacking.HypercubePacking
import SquarePacking.Piercing.Planar
import SquarePacking.Deficiency.Rectangle
import SquarePacking.Deficiency.Rectangle.Daniel

/-!
Statements and definitions behind issues 1543, 1544 and 1545 at da42491, printed from the
built library. Each claimed theorem is printed twice: as Lean prints it by default, and with
the types of coercions and numerals shown, so that an exponent such as `3 / 8` is seen to be
a real number and not a natural-number quotient, and a subtraction is seen to be real or
natural.

  lake env lean r1543_statements.lean
-/

open SquarePacking

section plain
-- 1543
#check @WastedSpace.two_sided_rectangle_waste
#check @WastedSpace.strict_rectangle_arbitrary_multiple
#check @WastedSpace.strict_rectangle_sum
#check @WastedSpace.strict_width_waste
#check @WastedSpace.strict_rectangle_integer_waste
#check @WastedSpace.strict_rectangle_small_defect
#check @WastedSpace.leftFract_natCast
#check @WastedSpace.leftFract_pos
#check @WastedSpace.leftFract_le_one
#check @strictRectPackingNumber_attained
#check @packingNumber_le_strictRect
#check @strictRectPackingNumber_lt_area
#check @strictRectPackingNumber_eq_grid
#check @strictRectPackingNumber_integer_square
#check @WastedSpace.minimumRectWaste_below_integer_real
#check @uniformWaste_of_rigidity
#check @nonempty_packing_iff
#check @packingNumber_attained
-- 1544, cubes
#check @HypercubePacking.minimumSide_pow_sub_eventually
#check @HypercubePacking.minimumSide_pow_sub_one
#check @HypercubePacking.cStar_transfer
#check @HypercubePacking.cStar_three_eighths
#check @HypercubePacking.cStar_growth_transfer
#check @HypercubePacking.minimumWaste_transfer
#check @HypercubePacking.deficiency_transfer
#check @HypercubePacking.le_cStar_iff
#check @HypercubePacking.minimumSide_pow
#check @HypercubePacking.minimumSide_eq_integer_iff
#check @HypercubePacking.minimumSide_lt_iff
#check @HypercubePacking.packingDeficiency_eq_cStar_add_one
#check @HypercubePacking.nonempty_packing_two_iff
#check @HypercubePacking.minimumSide_two
#check @HypercubePacking.cStar_two
#check @HypercubePacking.minimumWaste_two
#check @HypercubePacking.UnitCube.mem_closedTile
#check @HypercubePacking.UnitCube.mem_openTile
#check @HypercubePacking.UnitCube.interior_closedTile
#check @Deficiency.cStar_three_eighths
-- 1544, rectangles
#check @gridOptimalRect_iff
#check @packsRect_iff
#check @le_cStarRect_iff
#check @rectangleDeficiency_le_iff
#check @Deficiency.rectangleDeficiency_stabilizes
#check @Deficiency.cStarRect_stabilizes
#check @Deficiency.cStarRect_three_eighths_theta
-- 1545
#check @Piercing.Planar.density_eq
#check @Piercing.Planar.finite_bounds
#check @Piercing.Planar.tendsto_interior
#check @Piercing.Planar.periodic_triangulation
#check @Piercing.Planar.product_lower_numeric
#check @Piercing.Planar.triangular_of_eq
#check @Piercing.Planar.strict_cost_of_interior
#check @Piercing.Planar.density_upper
#check @Piercing.density_bounds
#check @Piercing.tendsto_closed_density
#check @Piercing.tendsto_interior_density
#check @Piercing.closedNumber_attained
#check @Piercing.interiorNumber_attained
#check @Piercing.closedNumber_le_interiorNumber
#check @Piercing.interiorNumber_le_closedNumber
#check @Piercing.density_le_periodic
#check @Piercing.packing_le_interiorNumber
end plain

section typed
set_option pp.numericTypes true
set_option pp.coercions.types true
#check @WastedSpace.two_sided_rectangle_waste
#check @WastedSpace.strict_rectangle_arbitrary_multiple
#check @WastedSpace.strict_rectangle_sum
#check @WastedSpace.strict_width_waste
#check @WastedSpace.strict_rectangle_integer_waste
#check @WastedSpace.strict_rectangle_small_defect
#check @HypercubePacking.minimumSide_pow_sub_eventually
#check @HypercubePacking.minimumSide_pow_sub_one
#check @HypercubePacking.cStar_transfer
#check @HypercubePacking.cStar_three_eighths
#check @HypercubePacking.minimumWaste_transfer
#check @HypercubePacking.le_cStar_iff
#check @Deficiency.cStar_three_eighths
#check @Deficiency.rectangleDeficiency_stabilizes
#check @Deficiency.cStarRect_stabilizes
#check @gridOptimalRect_iff
#check @Piercing.Planar.density_eq
#check @Piercing.Planar.finite_bounds
#check @Piercing.Planar.tendsto_interior
#check @Piercing.density_bounds
end typed

section definitions
set_option pp.numericTypes true
-- 1543
#print WastedSpace.leftFract
#print FitsStrictRectangle
#print strictRectPackingNumber
#print SquarePacking.packingNumber
#print SquarePacking.Packing
#print SquarePacking.UnitSquare
#print SquarePacking.UnitSquare.coord
#print SquarePacking.UnitSquare.closedTile
#print SquarePacking.UnitSquare.openTile
#print SquarePacking.rect
#print SquarePacking.minimumRectWaste
#print SquarePacking.integerDistance
#print SquarePacking.rectangleBoundaryDefect
-- 1544
#print HypercubePacking.Point
#print HypercubePacking.Euclidean
#print HypercubePacking.container
#print HypercubePacking.UnitCube
#print HypercubePacking.UnitCube.frame
#print HypercubePacking.UnitCube.coord
#print HypercubePacking.UnitCube.closedTile
#print HypercubePacking.UnitCube.openTile
#print HypercubePacking.Packing
#print HypercubePacking.feasibleSides
#print HypercubePacking.minimumSide
#print HypercubePacking.packingNumber
#print HypercubePacking.minimumWaste
#print HypercubePacking.strictPackingNumber
#print HypercubePacking.packingDeficiency
#print HypercubePacking.cStar
#print SquarePacking.feasibleSides
#print SquarePacking.minimumSide
#print SquarePacking.strictPackingNumber
#print SquarePacking.packingDeficiency
#print SquarePacking.cStar
#print SquarePacking.Packing.StrictlyCompressed
#print SquarePacking.compressedPackingNumber
#print SquarePacking.horizontalDeficiency
#print SquarePacking.rectangleDeficiency
#print SquarePacking.cStarRect
#print UnitSquarePacking.Conjectures.PacksRect
#print UnitSquarePacking.Conjectures.GridOptimalRect
#print UnitSquarePacking.Conjectures.RectMonotone
#print UnitSquarePacking.Conjectures.CubePacks
#print UnitSquarePacking.Conjectures.CubesGridOptimal
-- 1545
#print Piercing.IsUnavoidable
#print Piercing.IsInteriorUnavoidable
#print Piercing.closedNumber
#print Piercing.interiorNumber
#print Piercing.ratios
#print Piercing.density
#print Piercing.PeriodicCover
#print Piercing.PeriodicCover.cost
#print Piercing.PeriodicCover.GridCell
end definitions
