import SqPack.T2.Opus.N43.Sound43
import SqPack.T2.Opus.N43.Wide43
import SqPack.T2.Opus.N43.Deep43

/-! ## What the kernel proves without any evaluation

`isOptimal_43_of_evaluations`: IF the search program answers `true` for the cases of `reps`, 268 of them with one and the same list of depths and the case `(6, 25)` with the
finer search `runDeep`, THEN `s(43) = 7`. The kernel checks this theorem from the three standard axioms alone; no case is evaluated in this module. The 269 modules
`N43Run/c<a>_<b>.lean` evaluate the hypotheses one by one. The final theorem in `N43Join/Final.lean` does not use this module: it takes the 269 answers directly,
by the same theorems `isOptimal_43_of_ref`, `ref_of_wide` and `Deep.ref_of_deep`. -/

set_option linter.style.longLine false

namespace SqPack.T2.Opus.N43.Conditional43

open SqPack.T2.Opus.N43.Prog43
open SqPack.T2.Opus.Rack43 (reps)

/-- **The part of the proof that needs no evaluation**: 269 answers `true` of the program give `s(43) = 7`. -/
theorem isOptimal_43_of_evaluations
    (plain : ∀ p ∈ reps, p ≠ (6, 25) → runWide p.1.val p.2.val 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 1000] = true)
    (fine : Deep.runDeep 6 25 40 2 [4, 6, 8, 10, 12, 14, 17, 20, 24, 30, 36, 44, 54, 70, 1000] = true) :
    SqPack.IsOptimal 43 7 :=
  Sound43.isOptimal_43_of_ref fun p hp => by
    by_cases e : p = (6, 25)
    · subst e
      exact (show Ref 6 25 (rootOf 6 25) from Deep.ref_of_deep fine)
    · exact ref_of_wide (plain p hp e)

/-- There are 269 cases, and `(6, 25)` is one of them. -/
theorem cases_269 : reps.length = 269 ∧ ((6, 25) : Fin 45 × Fin 45) ∈ reps := by decide +kernel

end SqPack.T2.Opus.N43.Conditional43

#check @SqPack.T2.Opus.N43.Conditional43.isOptimal_43_of_evaluations
#print axioms SqPack.T2.Opus.N43.Conditional43.isOptimal_43_of_evaluations
#print axioms SqPack.T2.Opus.N43.Conditional43.cases_269
