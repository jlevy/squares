import Sq27.Sym
import Sq27.Core

/-!
The cover condition for the rack of 32 marks and the sets of five vacant marks.

A class is named by its vacant set, five of the 32 mark indices, written as a quintuple
`(a, b, c, d, e)` with `a < b < c < d < e < 32`.  A support or a class is a natural number whose
bits `0..31` mark its elements (`maskSet`).

The cover test asks, for every quintuple, for a symmetry of the rack and a support in `sup` such
that the symmetry maps the five marks outside the support (then the support lies in the assigned
marks).  A class that is not excluded is entered as a support too, by its 27 assigned marks.  The
pairs (symmetry, support) are numbered, and each mark `v` gets the row `coverRow sup v`, a natural
number whose bit `j` is set when the `j`-th pair maps `v` outside its support.  A quintuple is
covered when the bitwise and of its five rows is not zero; `coverTop` checks this for all
quintuples, sharing the partial ands.  Both are written for the Lean kernel (`decide +kernel` in
`Data.lean`), so no compiled code is trusted.  `cover_sound` turns a passing test into the
statement about all sets of five marks.
-/

noncomputable section

namespace Sq27

open Sq26

/-- The mark index `u mod 32`. -/
def fin32 (u : ℕ) : Fin 32 := ⟨u % 32, Nat.mod_lt _ (by norm_num)⟩

theorem fin32_val (x : Fin 32) : fin32 x.val = x := Fin.ext (Nat.mod_eq_of_lt x.isLt)

/-- The set of marks whose bit is set in `m`. -/
def maskSet (m : ℕ) : Finset (Fin 32) := Finset.univ.filter fun i => m.testBit i.val = true

/-- A set of five mark indices, written as a quintuple of natural numbers. -/
abbrev Quint := ℕ × ℕ × ℕ × ℕ × ℕ

/-- The set of marks named by a quintuple. -/
def quintFinset (q : Quint) : Finset (Fin 32) :=
  {fin32 q.1, fin32 q.2.1, fin32 q.2.2.1, fin32 q.2.2.2.1, fin32 q.2.2.2.2}

/-- The five entries of a quintuple. -/
def quintList (q : Quint) : List ℕ := [q.1, q.2.1, q.2.2.1, q.2.2.2.1, q.2.2.2.2]

/-- Every set of five marks is named by a quintuple `a < b < c < d < e < 32`. -/
theorem exists_quint (U : Finset (Fin 32)) (hU : U.card = 5) :
    ∃ a b c d e : ℕ, a < b ∧ b < c ∧ c < d ∧ d < e ∧ e < 32 ∧ U = quintFinset (a, b, c, d, e) := by
  classical
  set f := U.orderEmbOfFin hU with hf
  have h01 : (f 0).val < (f 1).val := f.strictMono (by decide)
  have h12 : (f 1).val < (f 2).val := f.strictMono (by decide)
  have h23 : (f 2).val < (f 3).val := f.strictMono (by decide)
  have h34 : (f 3).val < (f 4).val := f.strictMono (by decide)
  refine ⟨(f 0).val, (f 1).val, (f 2).val, (f 3).val, (f 4).val, h01, h12, h23, h34, (f 4).isLt, ?_⟩
  have hrange : Set.range f = (U : Set (Fin 32)) := Finset.range_orderEmbOfFin U hU
  ext x
  simp only [quintFinset, fin32_val, Finset.mem_insert, Finset.mem_singleton]
  constructor
  · intro hx
    have hx' : x ∈ Set.range f := by rw [hrange]; exact hx
    obtain ⟨i, rfl⟩ := hx'
    fin_cases i <;> simp
  · rintro (rfl | rfl | rfl | rfl | rfl) <;> exact Finset.orderEmbOfFin_mem U hU _

/-- The image of the vacant set of a quintuple under a permutation of the marks. -/
def imageList (σ : Equiv.Perm (Fin 32)) (q : Quint) : List (Fin 32) :=
  [σ (fin32 q.1), σ (fin32 q.2.1), σ (fin32 q.2.2.1), σ (fin32 q.2.2.2.1), σ (fin32 q.2.2.2.2)]

/-- The number whose bit `j` is the entry `j` of `bs`. -/
def bitsOf (bs : List Bool) : ℕ := bs.foldr (fun b n => 2 * n + cond b 1 0) 0

theorem bitsOf_cons (b : Bool) (bs : List Bool) :
    bitsOf (b :: bs) = 2 * bitsOf bs + cond b 1 0 := rfl

theorem testBit_bitsOf : ∀ (bs : List Bool) (j : ℕ), (bitsOf bs).testBit j = bs.getD j false
  | [], j => by simp [bitsOf]
  | b :: bs, 0 => by
      rw [bitsOf_cons, Nat.testBit_zero]
      cases b <;> simp
  | b :: bs, j + 1 => by
      have h : (2 * bitsOf bs + cond b 1 0) / 2 = bitsOf bs := by cases b <;> simp; omega
      rw [bitsOf_cons, Nat.testBit_add_one, h, testBit_bitsOf bs j]
      simp

/-- The four symmetries of the rack as lists of mark indices, in the order of `symPerms`. -/
def symL : List (List ℕ) := [List.range 32, pFx, pFy, pFxy]

theorem symL_spec : ∀ s ∈ symL, ∃ σ ∈ symPerms, ∀ v < 32, (σ (fin32 v)).val = s.getD v 0 := by
  have h : ∀ v : Fin 32, ((1 : Equiv.Perm (Fin 32)) (fin32 v.val)).val = (List.range 32).getD v.val 0 ∧
      (permFx (fin32 v.val)).val = pFx.getD v.val 0 ∧ (permFy (fin32 v.val)).val = pFy.getD v.val 0 ∧
      (permFxy (fin32 v.val)).val = pFxy.getD v.val 0 := by decide +kernel
  intro s hs
  simp only [symL, List.mem_cons, List.not_mem_nil, or_false] at hs
  rcases hs with rfl | rfl | rfl | rfl
  · exact ⟨1, by simp [symPerms], fun v hv => (h ⟨v, hv⟩).1⟩
  · exact ⟨permFx, by simp [symPerms], fun v hv => (h ⟨v, hv⟩).2.1⟩
  · exact ⟨permFy, by simp [symPerms], fun v hv => (h ⟨v, hv⟩).2.2.1⟩
  · exact ⟨permFxy, by simp [symPerms], fun v hv => (h ⟨v, hv⟩).2.2.2⟩

/-- The pairs (symmetry, support), in the order of `symL` and then of `sup`. -/
def coverPairs (sup : List ℕ) : List (List ℕ × ℕ) :=
  symL.flatMap fun s => sup.map fun m => (s, m)

/-- The row of the mark `v`: bit `j` is set when the `j`-th pair maps `v` outside its support.
A fold over the reversed pairs, which the kernel evaluates quickly; `coverRow_eq` gives it as
`bitsOf`. -/
def coverRow (sup : List ℕ) (v : ℕ) : ℕ :=
  (coverPairs sup).reverse.foldl (fun acc p => 2 * acc + cond (p.2.testBit (p.1.getD v 0)) 0 1) 0

theorem coverRow_eq (sup : List ℕ) (v : ℕ) :
    coverRow sup v = bitsOf ((coverPairs sup).map fun p => !p.2.testBit (p.1.getD v 0)) := by
  unfold coverRow bitsOf
  rw [List.foldl_reverse, List.foldr_map]
  generalize coverPairs sup = l
  induction l with
  | nil => rfl
  | cons p l ih =>
    simp only [List.foldr_cons] at ih ⊢
    rw [ih]
    cases p.2.testBit (p.1.getD v 0) <;> rfl

theorem coverRow_bit {sup : List ℕ} {v j : ℕ} (h : (coverRow sup v).testBit j = true) :
    ∃ p, (coverPairs sup)[j]? = some p ∧ p.2.testBit (p.1.getD v 0) = false := by
  rw [coverRow_eq, testBit_bitsOf, List.getD_eq_getElem?_getD, List.getElem?_map] at h
  cases hp : (coverPairs sup)[j]? with
  | none => simp [hp] at h
  | some p => exact ⟨p, rfl, by simpa [hp] using h⟩

/-- Every `k` of the rows `ds`, taken in order, have a bit in common with `c`. -/
def coverGo : List ℕ → ℕ → ℕ → Bool
  | _, 0, c => c != 0
  | [], _ + 1, _ => true
  | d :: ds, k + 1, c => coverGo ds k (Nat.land c d) && coverGo ds (k + 1) c

/-- Every five of the rows `ds`, taken in order, have a bit in common. -/
def coverTop : List ℕ → Bool
  | [] => true
  | d :: ds => coverGo ds 4 d && coverTop ds

theorem coverGo_sound : ∀ {ds : List ℕ} {k c : ℕ} {S : List ℕ}, coverGo ds k c = true →
    List.Sublist S ds → S.length = k → ∃ j, c.testBit j = true ∧ ∀ x ∈ S, x.testBit j = true
  | _, 0, c, S, h, _, hl => by
      rw [List.length_eq_zero_iff] at hl
      subst hl
      have hc : c ≠ 0 := by simpa [coverGo] using h
      obtain ⟨j, hj⟩ := Nat.exists_testBit_of_ne_zero hc
      exact ⟨j, hj, by simp⟩
  | [], _ + 1, _, _, _, hS, hl => by
      rw [List.sublist_nil] at hS
      subst hS
      simp at hl
  | d :: ds, k + 1, c, S, h, hS, hl => by
      simp only [coverGo, Bool.and_eq_true] at h
      cases hS with
      | cons _ hS' => exact coverGo_sound h.2 hS' hl
      | cons_cons _ hS' =>
        obtain ⟨j, hj, hx⟩ := coverGo_sound h.1 hS' (by simpa using hl)
        have hj' : (c &&& d).testBit j = true := hj
        rw [Nat.testBit_and, Bool.and_eq_true] at hj'
        refine ⟨j, hj'.1, ?_⟩
        simp only [List.mem_cons, forall_eq_or_imp]
        exact ⟨hj'.2, hx⟩

theorem coverTop_sound : ∀ {ds : List ℕ} {d : ℕ} {S : List ℕ}, coverTop ds = true →
    List.Sublist (d :: S) ds → S.length = 4 → ∃ j, d.testBit j = true ∧ ∀ x ∈ S, x.testBit j = true
  | [], _, _, _, hS, _ => by simp at hS
  | _ :: _, _, _, h, hS, hl => by
      simp only [coverTop, Bool.and_eq_true] at h
      cases hS with
      | cons _ hS' => exact coverTop_sound h.2 hS' hl
      | cons_cons _ hS' => exact coverGo_sound h.1 hS' hl

theorem mem_map_quint (σ : Equiv.Perm (Fin 32)) (q : Quint) (i : Fin 32) :
    i ∈ (quintFinset q).map σ.toEmbedding ↔ i ∈ imageList σ q := by
  simp only [quintFinset, imageList, Finset.map_insert, Finset.map_singleton, Finset.mem_insert,
    Finset.mem_singleton, List.mem_cons, List.not_mem_nil, or_false, Equiv.coe_toEmbedding]

theorem imageList_eq (σ : Equiv.Perm (Fin 32)) (q : Quint) :
    imageList σ q = (quintList q).map fun a => σ (fin32 a) := rfl

/-- **Soundness of the cover test.**  If the 32 numbers `rows` are the rows of `sup` and pass
`coverTop`, every set of five marks is mapped by a symmetry of the rack outside a support of
`sup`. -/
theorem cover_sound {sup rows : List ℕ} (hlen : rows.length = 32)
    (hrows : ∀ v < 32, rows.getD v 0 = coverRow sup v) (h : coverTop rows = true)
    (U : Finset (Fin 32)) (hU : U.card = 5) :
    ∃ σ ∈ symPerms, ∃ m ∈ sup, maskSet m ⊆ (U.map σ.toEmbedding)ᶜ := by
  obtain ⟨a, b, c, d, e, hab, hbc, hcd, hde, he, rfl⟩ := exists_quint U hU
  have hr : ∀ v (hv : v < 32), coverRow sup v = rows[v]'(by omega) := fun v hv => by
    rw [← hrows v hv, List.getD_eq_getElem?_getD, List.getElem?_eq_getElem (by omega)]
    rfl
  have hsub := List.map_getElem_sublist (l := rows)
    (is := [⟨a, by omega⟩, ⟨b, by omega⟩, ⟨c, by omega⟩, ⟨d, by omega⟩, ⟨e, by omega⟩])
    (by simp [Fin.mk_lt_mk]; omega)
  simp only [List.map_cons, List.map_nil] at hsub
  obtain ⟨j, hj, hx⟩ := coverTop_sound h hsub rfl
  simp only [List.mem_cons, List.not_mem_nil, or_false, forall_eq_or_imp, forall_eq] at hx
  have hrow : ∀ v ∈ quintList (a, b, c, d, e), (coverRow sup v).testBit j = true := by
    intro v hv
    simp only [quintList, List.mem_cons, List.not_mem_nil, or_false] at hv
    rcases hv with rfl | rfl | rfl | rfl | rfl
    · rw [hr _ (by omega)]; exact hj
    · rw [hr _ (by omega)]; exact hx.1
    · rw [hr _ (by omega)]; exact hx.2.1
    · rw [hr _ (by omega)]; exact hx.2.2.1
    · rw [hr _ (by omega)]; exact hx.2.2.2
  have hlt : ∀ v ∈ quintList (a, b, c, d, e), v < 32 := by
    intro v hv
    simp only [quintList, List.mem_cons, List.not_mem_nil, or_false] at hv
    omega
  obtain ⟨p, hp, -⟩ := coverRow_bit (hrow a (by simp [quintList]))
  have hpmem : p ∈ coverPairs sup := List.mem_of_getElem? hp
  simp only [coverPairs, List.mem_flatMap, List.mem_map] at hpmem
  obtain ⟨s, hs, m, hm, rfl⟩ := hpmem
  obtain ⟨σ, hσ, hσs⟩ := symL_spec s hs
  have hout : ∀ v ∈ quintList (a, b, c, d, e), m.testBit (σ (fin32 v)).val = false := by
    intro v hv
    obtain ⟨p', hp', hbit⟩ := coverRow_bit (hrow v hv)
    rw [hp] at hp'
    cases hp'
    rw [hσs v (hlt v hv)]
    exact hbit
  refine ⟨σ, hσ, m, hm, fun i hi => ?_⟩
  simp only [maskSet, Finset.mem_filter, Finset.mem_univ, true_and] at hi
  rw [Finset.mem_compl, mem_map_quint, imageList_eq, List.mem_map]
  rintro ⟨v, hv, rfl⟩
  rw [hout v hv] at hi
  exact Bool.false_ne_true hi

end Sq27
