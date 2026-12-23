/-
The conditional theorem of the stage 4 review of issue 1399.

The source's `SqCover.main` is assembled in `Main24`, `Main25`, `Main27` and `Main` from
54 evaluations by `native_decide`. This file takes every one of those evaluations as a
hypothesis, about three ARBITRARY tables in the place of `T24`, `T25` and `T27`, and
derives the claim in the lane's blind wording with the source's two kernel-checked
theorems `isLeast_of_tests` and `isLeast_large`. It imports no module that runs an
evaluation. If it type-checks on the three standard axioms, the passage from the 54
Booleans to the theorem needs nothing but the kernel.
-/
import SqCover.Theorem
import SqCover.LargeTheorem
import R1399Bridge

namespace R1399
open SqCover

/-- The source's `main` from the tests of three arbitrary tables. -/
theorem source_main_of_tests {A B C : Tab} {m : ℕ}
    (kA : A.K = 24) (a1 : tabOK A = true) (a2 : linOK A = true) (a3 : massOK A 568 = true)
    (a4 : ∀ J < 13, checkRow A noSkip m J = true)
    (kB : B.K = 25) (b1 : tabOK B = true) (b2 : linOK B = true) (b3 : massOK B 617 = true)
    (b4 : ∀ J < 13, checkRow B noSkip m J = true)
    (c1 : tabOK C = true) (c2 : linOK C = true) (c3 : perOK C = true) (c4 : midOK C = true)
    (c5 : totOK C = true) (c6 : ∀ j < 12, rowOK C j = true)
    (c7 : ∀ J < 14, checkRow C ruleP m J = true) : SourceMain := by
  intro k hk
  rcases Nat.lt_or_ge k 26 with h | h
  · have h' : k = 24 ∨ k = 25 := by omega
    rcases h' with rfl | rfl
    · have t := isLeast_of_tests (T := A) (n := 568) (m := m) (by rw [kA]; norm_num) a1 a2 a3
        (by rw [kA]; exact a4)
      rw [kA] at t
      exact_mod_cast t
    · have t := isLeast_of_tests (T := B) (n := 617) (m := m) (by rw [kB]; norm_num) b1 b2 b3
        (by rw [kB]; exact b4)
      rw [kB] at t
      exact_mod_cast t
  · exact isLeast_large c1 c2 c3 c4 c5 c6 c7 h

/-- A packing of `n` squares contains one of `m ≤ n` squares (the lane's own proof). -/
theorem packs_mono {m n : ℕ} (h : m ≤ n) {L : ℝ} : Packs n L → Packs m L := by
  rintro ⟨c, θ, wall, pair⟩
  exact ⟨fun i => c (Fin.castLE h i), fun i => θ (Fin.castLE h i), fun i => wall _,
    fun i j hij => pair _ _ fun e => hij (Fin.castLE_injective h e)⟩

theorem range_of_main (h : SourceMain) : SourceRange := fun {k _} hk h1 h2 =>
  ⟨packs_grid h2, fun _ hL => (h k hk).2 (packs_mono h1 hL)⟩

/-- **The conditional theorem.** The 54 evaluations of the source, as hypotheses about
three arbitrary tables, give the claim of issue 1399 in this lane's blind wording: the
family, the range, both again over the written-out open squares, and the first cases. -/
theorem conditional {A B C : Tab} {m : ℕ}
    (kA : A.K = 24) (a1 : tabOK A = true) (a2 : linOK A = true) (a3 : massOK A 568 = true)
    (a4 : ∀ J < 13, checkRow A noSkip m J = true)
    (kB : B.K = 25) (b1 : tabOK B = true) (b2 : linOK B = true) (b3 : massOK B 617 = true)
    (b4 : ∀ J < 13, checkRow B noSkip m J = true)
    (c1 : tabOK C = true) (c2 : linOK C = true) (c3 : perOK C = true) (c4 : midOK C = true)
    (c5 : totOK C = true) (c6 : ∀ j < 12, rowOK C j = true)
    (c7 : ∀ J < 14, checkRow C ruleP m J = true) :
    Claim ∧ ClaimRange ∧ ClaimCore ∧ First := by
  have main := source_main_of_tests kA a1 a2 a3 a4 kB b1 b2 b3 b4 c1 c2 c3 c4 c5 c6 c7
  have claim := main_iff_claim.mp main
  exact ⟨claim, range_iff_claimRange.mp (range_of_main main), claim_iff_core.mp claim,
    first_of_claim claim⟩

end R1399

#print axioms SqCover.isLeast_of_tests
#print axioms SqCover.isLeast_large
#print axioms R1399.source_main_of_tests
#print axioms R1399.conditional
