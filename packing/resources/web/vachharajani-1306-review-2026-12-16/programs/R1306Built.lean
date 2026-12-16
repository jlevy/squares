import SqPack.Draft.R36Border190
import SqPack.Draft.R28StencilAll
import SqPack.Draft.R27WallMarginals
import SqPack.Draft.W16Corners163
import SqPack.Draft.R26CornerMeasure

/-! Written after the findings freeze.  Statements and axiom reports of theorems of the
source whose modules were built here, printed by this lane's Lean. -/

open SqPack SqPack.Funded

#check @SqPack.packable_grid
#print axioms SqPack.packable_grid
#check @SqPack.isOptimal_of_measure_cover
#print axioms SqPack.isOptimal_of_measure_cover
#check @Periodic.budget_exact
#print axioms Periodic.budget_exact
#check @Periodic.optimal_of_wall_corner
#print axioms Periodic.optimal_of_wall_corner
#check @Border14.optimal_of_border
#print axioms Border14.optimal_of_border
#check @Upright.stencils
#print axioms Upright.stencils
#check @Periodic.Near.atom_identity
#print axioms Periodic.Near.atom_identity
#check @Seam13.Near16
