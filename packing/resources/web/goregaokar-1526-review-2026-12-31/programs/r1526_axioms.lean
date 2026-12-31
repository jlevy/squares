import Squares.Lower.Selector

/-!
Axioms of the statements of `Squares/Lower/Selector.lean` that issue 1526 names, and the
master theorem's statement as the kernel holds it. Written for the stage 4 review; run
with `lake env lean r1526_axioms.lean` in a copy of the source's Lean project that holds
`Squares/Geometry.lean` and `Squares/Lower/Selector.lean` only.
-/

#check @Squares.Lower.selectorMeasure_no_packing_lt
#print axioms Squares.Lower.selectorMeasure_no_packing_lt
#print axioms Squares.Lower.claims_disjoint_of_closed_disjoint
#print axioms Squares.Lower.exists_strictly_tilted_closed_disjoint
#print axioms Squares.Lower.exists_d4_fundDomain
#print axioms Squares.Lower.pieceClaimLowerBound_of_endpoints
#print axioms Squares.containedIn_iff_center
#print Squares.Lower.InFundDomain
#print Squares.Lower.claimedWeight
#print Squares.Lower.totalMass
#print Squares.Lower.Claims
#print Squares.NoPacking
#print Squares.ValidPacking
