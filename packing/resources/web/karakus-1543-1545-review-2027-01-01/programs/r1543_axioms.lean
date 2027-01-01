-- Not `import SquarePacking`: a plain file importing the whole library maps more files than this
-- container's vm.max_map_count allows (see r1543_split_imports.py). These imports hold every
-- declaration named below.
import SquarePacking.WastedSpace.TwoSided
import SquarePacking.HypercubePacking
import SquarePacking.Piercing.Planar
import SquarePacking.Deficiency.Rectangle
import SquarePacking.Deficiency.Rectangle.Daniel

/-!
Axiom print for the theorems that issues 1543, 1544 and 1545 link or name at
Hakkush-07/square-packing da42491, the basic lemmas of the definitions they rest on, and the
earlier theorems their proofs call by name. Run against the built library:

  lake env lean r1543_axioms.lean
-/

-- Issue 1543: WastedSpace/TwoSided.lean and Deficiency/StrictRectangle.lean.
#print axioms SquarePacking.WastedSpace.two_sided_rectangle_waste
#print axioms SquarePacking.WastedSpace.strict_rectangle_arbitrary_multiple
#print axioms SquarePacking.WastedSpace.strict_rectangle_sum
#print axioms SquarePacking.WastedSpace.strict_width_waste
#print axioms SquarePacking.WastedSpace.strict_rectangle_integer_waste
#print axioms SquarePacking.WastedSpace.strict_rectangle_small_defect
#print axioms SquarePacking.WastedSpace.leftFract_natCast
#print axioms SquarePacking.WastedSpace.leftFract_pos
#print axioms SquarePacking.WastedSpace.leftFract_le_one
#print axioms SquarePacking.strictRectPackingNumber_attained
#print axioms SquarePacking.packingNumber_le_strictRect
#print axioms SquarePacking.strictRectPackingNumber_lt_area
#print axioms SquarePacking.strictRectPackingNumber_eq_grid
#print axioms SquarePacking.strictRectPackingNumber_integer_square
-- What the proof of the uniform bound calls.
#print axioms SquarePacking.WastedSpace.minimumRectWaste_below_integer_real
#print axioms SquarePacking.WastedSpace.minimumRectWaste_below_integer_three_eighths
#print axioms SquarePacking.exists_realRectangleRigidity
#print axioms SquarePacking.uniformWaste_of_rigidity
#print axioms SquarePacking.packingNumber_attained
#print axioms SquarePacking.nonempty_packing_iff
#print axioms SquarePacking.packingNumber_mono

-- Issue 1544, cubes: HypercubePacking.lean and HypercubePacking/OneDeletion.lean.
#print axioms SquarePacking.HypercubePacking.minimumSide_pow_sub_eventually
#print axioms SquarePacking.HypercubePacking.minimumSide_pow_sub_one
#print axioms SquarePacking.HypercubePacking.cStar_transfer
#print axioms SquarePacking.HypercubePacking.cStar_three_eighths
#print axioms SquarePacking.HypercubePacking.cStar_growth_transfer
#print axioms SquarePacking.HypercubePacking.minimumWaste_transfer
#print axioms SquarePacking.HypercubePacking.deficiency_transfer
#print axioms SquarePacking.HypercubePacking.minimumSide_sq_sub_one
#print axioms SquarePacking.HypercubePacking.minimumSide_cube_sub_one
#print axioms SquarePacking.HypercubePacking.halfInteger_three_fifths
#print axioms SquarePacking.HypercubePacking.minimumWaste_below_integer_three_eighths
#print axioms SquarePacking.HypercubePacking.le_cStar_iff
#print axioms SquarePacking.HypercubePacking.minimumSide_pow
#print axioms SquarePacking.HypercubePacking.minimumSide_eq_integer_iff
#print axioms SquarePacking.HypercubePacking.minimumSide_lt_iff
#print axioms SquarePacking.HypercubePacking.minimumSide_mono
#print axioms SquarePacking.HypercubePacking.packingNumber_attained
#print axioms SquarePacking.HypercubePacking.packingDeficiency_eq_cStar_add_one
#print axioms SquarePacking.HypercubePacking.nonempty_packing_two_iff
#print axioms SquarePacking.HypercubePacking.minimumSide_two
#print axioms SquarePacking.HypercubePacking.packingNumber_two
#print axioms SquarePacking.HypercubePacking.minimumWaste_two
#print axioms SquarePacking.HypercubePacking.cStar_two
#print axioms SquarePacking.HypercubePacking.UnitCube.interior_closedTile
#print axioms SquarePacking.HypercubePacking.UnitCube.volume_closedTile
#print axioms SquarePacking.HypercubePacking.Packing.card_le_volume
-- The planar lower bound the issue links (Deficiency.lean:23).
#print axioms SquarePacking.Deficiency.cStar_three_eighths
-- Issue 1544, rectangles: Deficiency/Rectangle.lean and Rectangle/Daniel.lean.
#print axioms SquarePacking.gridOptimalRect_iff
#print axioms SquarePacking.packsRect_iff
#print axioms SquarePacking.packs_iff
#print axioms SquarePacking.le_cStarRect_iff
#print axioms SquarePacking.rectangleDeficiency_le_iff
#print axioms SquarePacking.Deficiency.rectangleDeficiency_stabilizes
#print axioms SquarePacking.Deficiency.cStarRect_stabilizes
#print axioms SquarePacking.Deficiency.horizontalDeficiency_three_eighths_lower
#print axioms SquarePacking.Deficiency.rectangle_three_eighths_bounds
#print axioms SquarePacking.Deficiency.cStarRect_three_eighths_theta
#print axioms SquarePacking.Deficiency.tendsto_horizontalDeficiency

-- Issue 1545: Piercing/Planar.lean, Piercing/Numbers.lean, Piercing/Density/.
#print axioms SquarePacking.Piercing.Planar.density_eq
#print axioms SquarePacking.Piercing.Planar.finite_bounds
#print axioms SquarePacking.Piercing.Planar.tendsto_interior
#print axioms SquarePacking.Piercing.Planar.periodic_triangulation
#print axioms SquarePacking.Piercing.Planar.product_lower_numeric
#print axioms SquarePacking.Piercing.Planar.triangular_of_eq
#print axioms SquarePacking.Piercing.Planar.strict_cost_of_interior
#print axioms SquarePacking.Piercing.Planar.density_upper
#print axioms SquarePacking.Piercing.density_bounds
#print axioms SquarePacking.Piercing.density_le_closedNumber
#print axioms SquarePacking.Piercing.interiorNumber_le_density
#print axioms SquarePacking.Piercing.ratio_le_density
#print axioms SquarePacking.Piercing.density_le_periodic
#print axioms SquarePacking.Piercing.tendsto_closed_density
#print axioms SquarePacking.Piercing.tendsto_interior_density
#print axioms SquarePacking.Piercing.closedNumber_attained
#print axioms SquarePacking.Piercing.interiorNumber_attained
#print axioms SquarePacking.Piercing.closedNumber_le_interiorNumber
#print axioms SquarePacking.Piercing.closedNumber_mono
#print axioms SquarePacking.Piercing.interiorNumber_mono
#print axioms SquarePacking.Piercing.one_le_closedNumber
#print axioms SquarePacking.Piercing.packing_le_interiorNumber
#print axioms SquarePacking.Piercing.grid_le_interiorNumber
#print axioms SquarePacking.Piercing.interiorNumber_le_closedNumber
