/-
The end of the replay of the stage 4 review of issue 1399: the source's `SqCover.main`
and `SqCover.main_range`, as built here from the 54 evaluations replayed here, give the
claim in the lane's blind wording. The axiom report lists the three standard axioms and
one axiom for each of the 54 evaluations.
-/
import SqCover.Main
import R1399Bridge

namespace R1399
open SqCover

theorem claim : Claim := main_iff_claim.mp fun k hk => SqCover.main k hk

theorem claimRange : ClaimRange := range_iff_claimRange.mp fun {_ _} hk h1 h2 => SqCover.main_range hk h1 h2

theorem claimCore : ClaimCore := claim_iff_core.mp claim

theorem first : First := first_of_claim claim

end R1399

#print axioms SqCover.main
#print axioms SqCover.main_range
#print axioms R1399.claim
#print axioms R1399.claimRange
#print axioms R1399.claimCore
#print axioms R1399.first
