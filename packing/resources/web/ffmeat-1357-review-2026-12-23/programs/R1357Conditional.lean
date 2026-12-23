/-
The conditional theorem of the stage 4 review of issue 1357.

It joins the part of the source that this lane rebuilt with Lean's kernel alone (the
upper bound, the covering lemma, the reduction of every packing to the 9,094 classes,
the soundness of the search, the local certificates, the transfer to the literal board)
to the lane's blind wording of the claim. The hypothesis `Sq28.Discrete.Checks` is the
conjunction of the source's 27 Boolean evaluations and nothing else; no evaluation module
is imported here. The source's own statement of the same kind is `Sq28.s28_of_checks`.
-/
import Sq28.Exact
import Sq28.Stability
import Sq28.Count
import R1357Bridge

namespace R1357

/-- If the 27 evaluations return `true`, the claim holds in the lane's wording. -/
theorem claim_of_checks (h : Sq28.Discrete.Checks) : Claim :=
  bridge (Sq28.Original.statement_of_least
    (Sq28.Original.least_of_centered (Sq28.least_of_checks h)))

end R1357

#print axioms R1357.claim_of_checks
#print axioms Sq28.least_of_checks
#print axioms Sq28.stability_of_checks
#print axioms Sq28.ranges_of_checks
#print axioms Sq28.Global.unique_at_optimum
#print axioms Sq28.Global.match_packing
#print axioms Sq28.local_rigidity
#print axioms Sq28.upper_bound
#print axioms Sq28.Global.label_all
#print axioms Sq28.Global.to_canonical
#print axioms Sq28.Discrete.CaseChecks.results
#print axioms Sq28.Discrete.bridge_sound
