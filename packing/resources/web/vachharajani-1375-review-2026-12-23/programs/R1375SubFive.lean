import SqPack.T2.SubFiveReduction

/-!
# Issue 1375, lane-r1375: claim 3 from its one hypothesis, in the kernel

`sub_five_of_sub_six` is the source's 14-line module, compiled here from the pin.  The
family for k² − 5 follows from the family for k² − 6 at the same lower limit, whoever
proved the latter.
-/

open SqPack

theorem r1375_sub_five (six : ∀ k : ℕ, 9 ≤ k → IsOptimal (k ^ 2 - 6) (k : ℝ)) :
    ∀ k : ℕ, 9 ≤ k → IsOptimal (k ^ 2 - 5) (k : ℝ) :=
  fun k wide => SqPack.T2.sub_five_of_sub_six (six k wide)

#print axioms SqPack.T2.sub_five_of_sub_six
#print axioms r1375_sub_five
#check @SqPack.T2.sub_five_of_sub_six
