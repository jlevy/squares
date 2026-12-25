import SqPack.T2.Opus.N43.Pair43
import SqPack.T2.Opus.N43.Marks43
import SqPack.T2.Opus.N43.Lines43
import SqPack.T2.Opus.N43.Search43

/-! # The program of `Prog43` is sound

`sound`: a derivation of the program is a derivation of the calculus. `not_realizes_of_run`: if the program answers `true` for a pair of vacant marks, no
packing has this pair vacant. `isOptimal_43_of_run`: 269 answers `true` give `s(43) = 7`. -/

set_option linter.style.longLine false

namespace SqPack.T2.Opus.N43.Sound43

open SqPack.T2.Opus.N43.Prog43
open SqPack.T2.Opus.Calculus43 (Refuted)
open SqPack.T2.Opus.Rack43 (rack reps isOptimal_43_of_classes)
open SqPack.T2.Review43Marks (Realizes)

theorem index_of {p q : Fin 45} {i : ℕ} (h : free p.val q.val i = true) : ∃ k : Fin 45, k.val = i ∧ k ∉ ({p, q} : Finset (Fin 45)) := by
  have k := h
  unfold free at k
  simp only [Bool.and_eq_true, decide_eq_true_eq] at k
  exact ⟨⟨i, k.1.1⟩, rfl, (free_iff p q ⟨i, k.1.1⟩).mp h⟩

/-- **Soundness of the steps of the program.** -/
theorem sound {p q : Fin 45} {s : State} (h : Ref p.val q.val s) : Refuted {p, q} (semS s) := by
  induction h with
  | empty i hi h =>
    obtain ⟨k, rfl, hk⟩ := index_of hi
    exact empty_step hk h
  | lines ax v t h => exact lines_step ax v t h
  | marks i hi next ih =>
    obtain ⟨k, rfl, hk⟩ := index_of hi
    exact marks_step p q k _ hk ih
  | pair i j m r hr hi hj ne next ih =>
    obtain ⟨k, rfl, hk⟩ := index_of hi
    obtain ⟨l, rfl, hl⟩ := index_of hj
    exact pair_step p q k l _ m r hr hk hl (fun e => ne (by rw [e])) ih
  | strip ax i six lo up ok next ih => exact strip_step ax i six lo up ok ih
  | split i ax cut hi low high ih1 ih2 =>
    obtain ⟨k, rfl, hk⟩ := index_of hi
    exact split_step ax cut hk ih1 ih2

/-- **The end from derivations**, whatever has found them (a tape: `T2/Cert43.lean`, `ref_root_of_tape`; the program: `run_ref`). -/
theorem isOptimal_43_of_ref (h : ∀ p ∈ reps, Ref p.1.val p.2.val (rootOf p.1.val p.2.val)) : IsOptimal 43 7 :=
  isOptimal_43_of_classes fun p hp => not_realizes_of_ref_root p.1 p.2 (sound (h p hp))

/-- **The answer `true` of the program is a proof for its class.** -/
theorem not_realizes_of_run {p q : Fin 45} (h : run p.val q.val = true) : ¬Realizes 7 rack {p, q} :=
  not_realizes_of_ref_root p q (sound (run_ref h))

/-- **The end**: the program answers `true` for the 269 classes, so 43 unit squares need a square of side 7. -/
theorem isOptimal_43_of_run (h : ∀ p ∈ reps, run p.1.val p.2.val = true) : IsOptimal 43 7 :=
  isOptimal_43_of_ref fun p hp => run_ref (h p hp)

end SqPack.T2.Opus.N43.Sound43

#print axioms SqPack.T2.Opus.N43.Sound43.sound
#print axioms SqPack.T2.Opus.N43.Sound43.isOptimal_43_of_ref
#print axioms SqPack.T2.Opus.N43.Sound43.not_realizes_of_run
#print axioms SqPack.T2.Opus.N43.Sound43.isOptimal_43_of_run
