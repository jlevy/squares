import SqPack.T2.Opus.Calculus43
import SqPack.T2.Opus.Grid43

/-! # The steps of the calculus for one set of centres in every bin of turns

A state of the two programs (`m43/runs/R7/ck.cc`, `m43/ind/chk43.cc`) is one convex polygon of centres for every tile and every bin. `Places G P` = the
tiles with their turn in some bin `k < B` and their centre in `P k`. Each theorem below is one step of the programs: its side conditions speak only of
points of the sets `P k` and of linear inequalities, so they are what a checker in integers has to decide. -/

set_option linter.style.longLine false
set_option linter.unusedVariables false

noncomputable section

namespace SqPack.T2.Opus.Calculus43

open SqPack.T2.Opus.Rules43
open SqPack.T2.Opus.Rack43 (rack)

variable {V : Finset (Fin 45)} {K : Fin 45 → Set USq} {B : ℕ}

/-- The places given by one set of centres for every bin of turns. -/
def Places (G : Grid B) (P : ℕ → Set Vec) : Set USq :=
  {S | ∃ k, k < B ∧ InBin S (G.n k) (G.n (k + 1)) ∧ centre S ∈ P k}

/-- Mark `i` as a vector. -/
def spot (i : Fin 45) : Vec := (rack i 0, rack i 1)

theorem spot_eq (i : Fin 45) : (![(spot i).1, (spot i).2] : Plane) = rack i := by
  funext k; fin_cases k <;> rfl

/-- The root: nothing is known, all centres in all bins. -/
theorem univ_places (G : Grid B) (bins : ∀ S : USq, ∃ k < B, InBin S (G.n k) (G.n (k + 1))) :
    (Set.univ : Set USq) = Places G fun _ => Set.univ := by
  ext S
  constructor
  · intro _
    obtain ⟨k, hk, b⟩ := bins S
    exact ⟨k, hk, b, Set.mem_univ _⟩
  · intro _
    exact Set.mem_univ _

/-- A changed tile keeps the state in the form of sets of centres. -/
theorem update_places (G : Grid B) (P : Fin 45 → ℕ → Set Vec) (i : Fin 45) (P' : ℕ → Set Vec) :
    Function.update (fun j => Places G (P j)) i (Places G P') = fun j => Places G (Function.update P i P' j) := by
  funext j
  by_cases e : j = i
  · subst e
    rw [Function.update_self, Function.update_self]
  · rw [Function.update_of_ne e, Function.update_of_ne e]

/-- Closure: all sets of one tile are empty. -/
theorem empty_places (G : Grid B) {i : Fin 45} (hi : i ∉ V) {P : ℕ → Set Vec} (hP : K i = Places G P) (h : ∀ k < B, P k = ∅) :
    Refuted V K := by
  refine Refuted.empty i hi ?_
  rw [hP]
  ext S
  constructor
  · rintro ⟨k, hk, _, c⟩
    rw [h k hk] at c
    exact ((Set.mem_empty_iff_false _).mp c).elim
  · intro c
    exact ((Set.mem_empty_iff_false _).mp c).elim

/-- **Pair step.** `W w` = vertices for the source set `Q w`; `m w a j` = a lower bound over them of the normal `turn a (n j)`; a centre is dropped
from bin `u` only if it passes all strict tests for every bin `w` in which the source still has a centre. -/
theorem pair_places (G : Grid B) {i j : Fin 45} (hi : i ∉ V) (hj : j ∉ V) (ne : i ≠ j) {P P' Q W : ℕ → Set Vec}
    (hP : K i = Places G P) (hQ : K j = Places G Q) (hW : ∀ w < B, Q w ⊆ convexHull ℝ (W w))
    (m : ℕ → Quarter → ℕ → ℝ) (hm : ∀ w < B, ∀ a j, ∀ p ∈ W w, m w a j ≤ dot (turn a (G.n j)) p) (lim : ℕ → ℕ → Quarter → ℕ → ℝ)
    (limT : ∀ u w, u < B → w < B → w ≠ u → ∀ a j, (j = w ∨ j = w + 1) → lim u w a j ≤ m w a j + G.mid w j + G.lam u j)
    (limA : ∀ u w, u < B → w < B → w ≠ u → ∀ a j, (j = u ∨ j = u + 1) → lim u w a j ≤ m w a j + G.lam w j + G.mid u j)
    (limC : ∀ u, u < B → ∀ a j, (j = u ∨ j = u + 1) → lim u u a j ≤ m u a j + 2 * G.mid u j)
    (cut : ∀ u < B, ∀ x ∈ P u, x ∉ P' u → ∀ w < B, (Q w).Nonempty → ∀ a j, (j = w ∨ j = w + 1 ∨ j = u ∨ j = u + 1) →
      dot (turn a (G.n j)) x < lim u w a j)
    (next : Refuted V (Function.update K i (Places G P'))) : Refuted V K := by
  refine Refuted.pair i j hi hj ne (Places G P') ?_ next
  intro S hS hA Z hZ
  rw [hP] at hS
  rw [hQ] at hZ
  obtain ⟨u, hu, bS, cS⟩ := hS
  obtain ⟨w, hw, bZ, cZ⟩ := hZ
  have out : centre S ∉ P' u := fun k => hA ⟨u, hu, bS, k⟩
  have ban := cut u hu _ cS out w hw ⟨_, cZ⟩
  refine arcs G hu hw bS bZ (hW w hw cZ) (m w) (hm w hw) (lim u w) (limT u w hu hw) (limA u w hu hw) ?_ ban
  intro e
  subst e
  exact limC _ hw

/-- **Walls and marks.** `r u` = a lower bound of the half-extent in bin `u`. The four tests: wall, own mark, mark of another tile, nearer mark. -/
theorem marks_places (G : Grid B) (r : ℕ → ℝ) (hr : ∀ k < B, ∀ S, InBin S (G.n k) (G.n (k + 1)) → r k ≤ supp (dir S) (1, 0))
    {i : Fin 45} (hi : i ∉ V) {P P' : ℕ → Set Vec} (hP : K i = Places G P)
    (cut : ∀ u < B, ∀ x ∈ P u, x ∉ P' u →
      (x.1 < r u ∨ 7 - r u < x.1 ∨ x.2 < r u ∨ 7 - r u < x.2) ∨
      (∃ a, dot (turn a (G.n u)) x < dot (turn a (G.n u)) (spot i) - G.len u / 2 ∧
        dot (turn a (G.n (u + 1))) x < dot (turn a (G.n (u + 1))) (spot i) - G.len (u + 1) / 2) ∨
      (∃ j, j ∉ V ∧ j ≠ i ∧ ∀ a, dot (turn a (G.n u)) x < dot (turn a (G.n u)) (spot j) + G.mid u u ∧
        dot (turn a (G.n (u + 1))) x < dot (turn a (G.n (u + 1))) (spot j) + G.mid u (u + 1)) ∨
      (∃ l a, (0 < dot (turn a (G.n u)) (spot l) - dot (turn a (G.n u)) (spot i) ∧
          0 < dot (turn a (G.n (u + 1))) (spot l) - dot (turn a (G.n (u + 1))) (spot i)) ∧
        (∀ b, b ≠ .r0 → dot (turn b (turn a (G.n u))) x - dot (turn a (G.n u)) x
          < dot (turn b (turn a (G.n u))) (spot l) - dot (turn a (G.n u)) (spot i)) ∧
        ∀ b, b ≠ .r0 → dot (turn b (turn a (G.n (u + 1)))) x - dot (turn a (G.n (u + 1))) x
          < dot (turn b (turn a (G.n (u + 1)))) (spot l) - dot (turn a (G.n (u + 1))) (spot i)))
    (next : Refuted V (Function.update K i (Places G P'))) : Refuted V K := by
  refine Refuted.marks i hi (Places G P') ?_ next
  intro S hS hA
  rw [hP] at hS
  obtain ⟨u, hu, b, c⟩ := hS
  have hu1 : u + 1 ≤ B := hu
  rcases cut u hu _ c (fun q => hA ⟨u, hu, b, q⟩) with w | ⟨a, o0, o1⟩ | ⟨j, hj, ne, t⟩ | ⟨l, a, ⟨f0, f1⟩, t0, t1⟩
  · left
    intro fit
    obtain ⟨⟨w1, w2⟩, ⟨w3, w4⟩⟩ := walls fit
    have k := hr u hu S b
    change S.x < r u ∨ 7 - r u < S.x ∨ S.y < r u ∨ 7 - r u < S.y at w
    rcases w with w | w | w | w <;> linarith
  · right; left
    rw [← spot_eq i]
    exact own_mark b (G.len_pos u hu.le) (G.len_pos (u + 1) hu1) (G.len_sq u hu.le) (G.len_sq (u + 1) hu1) a o0 o1
  · right; right; left
    refine ⟨j, hj, ne, ?_⟩
    rw [← spot_eq j]
    exact foreign_mark b (G.mu_le u hu) (fun a => (t a).1) (fun a => (t a).2)
  · right; right; right
    refine ⟨l, ?_⟩
    rw [← spot_eq l, ← spot_eq i]
    exact nearest_mark b a f0 f1 t0 t1

/-- **Closure by seven chords on a row**; `h k` = a lower bound of `halfChord` in bin `k`. -/
theorem rows_places (G : Grid B) (h : ℕ → ℝ) (hh : ∀ k < B, ∀ S, InBin S (G.n k) (G.n (k + 1)) → h k ≤ halfChord S) (v : ℝ)
    (t : Fin 7 → Fin 45) (inj : Function.Injective t) (ht : ∀ m, t m ∉ V) (P : Fin 7 → ℕ → Set Vec) (hP : ∀ m, K (t m) = Places G (P m))
    (all : ∀ m, ∀ k < B, ∀ x ∈ P m k, |v - x.2| ≤ h k) : Refuted V K := by
  refine Refuted.rows v t inj ht fun m S hS => ?_
  rw [hP m] at hS
  obtain ⟨k, hk, b, c⟩ := hS
  exact (all m k hk _ c).trans (hh k hk S b)

/-- The same on a column. -/
theorem columns_places (G : Grid B) (h : ℕ → ℝ) (hh : ∀ k < B, ∀ S, InBin S (G.n k) (G.n (k + 1)) → h k ≤ halfChord S) (v : ℝ)
    (t : Fin 7 → Fin 45) (inj : Function.Injective t) (ht : ∀ m, t m ∉ V) (P : Fin 7 → ℕ → Set Vec) (hP : ∀ m, K (t m) = Places G (P m))
    (all : ∀ m, ∀ k < B, ∀ x ∈ P m k, |v - x.1| ≤ h k) : Refuted V K := by
  refine Refuted.columns v t inj ht fun m S hS => ?_
  rw [hP m] at hS
  obtain ⟨k, hk, b, c⟩ := hS
  exact (all m k hk _ c).trans (hh k hk S b)

/-- **Strip, rows**: the tiles `t 1 .. t 6` have a certain chord on every row between `lo` and `up`; a centre of `t 0` is dropped if it has one on such a row. -/
theorem stripRows_places (G : Grid B) (h : ℕ → ℝ) (hh : ∀ k < B, ∀ S, InBin S (G.n k) (G.n (k + 1)) → h k ≤ halfChord S) (lo up : ℝ)
    (t : Fin 7 → Fin 45) (inj : Function.Injective t) (ht : ∀ m, t m ∉ V) (P : Fin 7 → ℕ → Set Vec) (hP : ∀ m, K (t m) = Places G (P m))
    (P' : ℕ → Set Vec) (six : ∀ m, m ≠ 0 → ∀ k < B, ∀ x ∈ P m k, ∀ v, lo ≤ v → v ≤ up → |v - x.2| ≤ h k)
    (cut : ∀ k < B, ∀ x ∈ P 0 k, x ∉ P' k → ∃ v, lo ≤ v ∧ v ≤ up ∧ |v - x.2| ≤ h k)
    (next : Refuted V (Function.update K (t 0) (Places G P'))) : Refuted V K := by
  refine Refuted.stripRows t inj ht (Places G P') ?_ next
  intro S hS hA
  rw [hP 0] at hS
  obtain ⟨k, hk, b, c⟩ := hS
  obtain ⟨v, l, r, near⟩ := cut k hk _ c fun q => hA ⟨k, hk, b, q⟩
  refine ⟨v, near.trans (hh k hk S b), fun m hm Z hZ => ?_⟩
  rw [hP m] at hZ
  obtain ⟨k', hk', b', c'⟩ := hZ
  exact (six m hm k' hk' _ c' v l r).trans (hh k' hk' Z b')

/-- **Strip, columns.** -/
theorem stripColumns_places (G : Grid B) (h : ℕ → ℝ) (hh : ∀ k < B, ∀ S, InBin S (G.n k) (G.n (k + 1)) → h k ≤ halfChord S) (lo up : ℝ)
    (t : Fin 7 → Fin 45) (inj : Function.Injective t) (ht : ∀ m, t m ∉ V) (P : Fin 7 → ℕ → Set Vec) (hP : ∀ m, K (t m) = Places G (P m))
    (P' : ℕ → Set Vec) (six : ∀ m, m ≠ 0 → ∀ k < B, ∀ x ∈ P m k, ∀ v, lo ≤ v → v ≤ up → |v - x.1| ≤ h k)
    (cut : ∀ k < B, ∀ x ∈ P 0 k, x ∉ P' k → ∃ v, lo ≤ v ∧ v ≤ up ∧ |v - x.1| ≤ h k)
    (next : Refuted V (Function.update K (t 0) (Places G P'))) : Refuted V K := by
  refine Refuted.stripColumns t inj ht (Places G P') ?_ next
  intro S hS hA
  rw [hP 0] at hS
  obtain ⟨k, hk, b, c⟩ := hS
  obtain ⟨v, l, r, near⟩ := cut k hk _ c fun q => hA ⟨k, hk, b, q⟩
  refine ⟨v, near.trans (hh k hk S b), fun m hm Z hZ => ?_⟩
  rw [hP m] at hZ
  obtain ⟨k', hk', b', c'⟩ := hZ
  exact (six m hm k' hk' _ c' v l r).trans (hh k' hk' Z b')

/-- **Split** of one tile, bin by bin (a line, or low / central / high with the bin's own width in two splits). -/
theorem split_places (G : Grid B) {i : Fin 45} (hi : i ∉ V) {P P1 P2 : ℕ → Set Vec} (hP : K i = Places G P)
    (h : ∀ k < B, P k ⊆ P1 k ∪ P2 k) (one : Refuted V (Function.update K i (Places G P1)))
    (two : Refuted V (Function.update K i (Places G P2))) : Refuted V K := by
  refine Refuted.split i hi (Places G P1) (Places G P2) ?_ one two
  rw [hP]
  rintro S ⟨k, hk, b, c⟩
  rcases h k hk c with q | q
  · exact Or.inl ⟨k, hk, b, q⟩
  · exact Or.inr ⟨k, hk, b, q⟩

end SqPack.T2.Opus.Calculus43

#print axioms SqPack.T2.Opus.Calculus43.univ_places
#print axioms SqPack.T2.Opus.Calculus43.update_places
#print axioms SqPack.T2.Opus.Calculus43.empty_places
#print axioms SqPack.T2.Opus.Calculus43.pair_places
#print axioms SqPack.T2.Opus.Calculus43.marks_places
#print axioms SqPack.T2.Opus.Calculus43.rows_places
#print axioms SqPack.T2.Opus.Calculus43.columns_places
#print axioms SqPack.T2.Opus.Calculus43.stripRows_places
#print axioms SqPack.T2.Opus.Calculus43.stripColumns_places
#print axioms SqPack.T2.Opus.Calculus43.split_places
