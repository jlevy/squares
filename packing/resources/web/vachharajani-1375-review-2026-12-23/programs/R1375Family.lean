import SqPack.Draft.R50Physical

/-!
# Issue 1375, lane-r1375: claim 4 from the side-23 cover and one table, in the kernel

The family for k² − 7 from two hypotheses: the cover of the reference side 23 by the
painted board, and the table of the nine rectangle integrals.  It is the source's
`Board49.deficit_of_cover_and_prices`, built here from the pin with the 11 modules below
it.  The source proves the table in `R50Price.lean` by one kernel decision, which passed
this lane's memory limit; and it proves the cover from `Atlas51.Near` and a hundred bands
in modules that were not all built here.  So this file is as far as the kernel went here.
-/

open SqPack

theorem r1375_family
    (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (integrals : Painted42.massTable Board49.seed Board49.paint 10 = Board49.tapeTable) :
    ∀ k : ℕ, 22 ≤ k → IsOptimal (k ^ 2 - 7) (k : ℝ) :=
  fun _ wide => Board49.deficit_of_cover_and_prices cover integrals wide

#print axioms SqPack.Board49.deficit_of_cover_and_prices
#print axioms r1375_family
#check @SqPack.Board49.deficit_of_cover_and_prices
