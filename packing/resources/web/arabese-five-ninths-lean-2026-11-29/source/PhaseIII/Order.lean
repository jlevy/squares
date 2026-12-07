module

public import PhaseIII.EdgeGraphs

@[expose] public section

open Set PackingAudit MeasureTheory Complex

namespace PackingPhaseIII

/-- Disjoint positive-width affine fibers cannot overtake one another. The
permutation is constructed by sorting at the first transverse coordinate. -/
theorem order_fibers {ι : Type*} [Fintype ι] (l u : ι → Edge) (a b : ℝ) (hab : a ≤ b)
    (wide : ∀ x ∈ Icc a b, ∀ i, (l i).atX x < (u i).atX x)
    (sep : ∀ x ∈ Icc a b, Pairwise fun i j =>
      Disjoint (Ioo ((l i).atX x) ((u i).atX x)) (Ioo ((l j).atX x) ((u j).atX x))) :
    ∃ e : Fin (Fintype.card ι) ≃ ι, ∀ x ∈ Icc a b, ∀ i j, i < j →
      (u (e i)).atX x ≤ (l (e j)).atX x := by
  classical
  let mid := fun (i : ι) (x : ℝ) => ((l i).atX x+(u i).atX x)/2
  have interior (i : ι) {x : ℝ} (hx : x ∈ Icc a b) :
      mid i x ∈ Ioo ((l i).atX x) ((u i).atX x) := by
    dsimp [mid]; constructor <;> linarith [wide x hx i]
  have unique {x : ℝ} (hx : x ∈ Icc a b) : Function.Injective (fun i => mid i x) := by
    intro i j he
    by_contra h
    exact (Set.disjoint_left.mp (sep x hx h)) (interior i hx) (by change mid i x = mid j x at he; rw [he]; exact interior j hx)
  have ha : a ∈ Icc a b := ⟨le_rfl,hab⟩
  letI : LinearOrder ι := LinearOrder.lift' (fun i => mid i a) (unique ha)
  let e := Fintype.orderIsoFinOfCardEq ι rfl
  refine ⟨e.toEquiv,?_⟩
  intro x hx i j hij
  have init : mid (e i) a < mid (e j) a := e.strictMono hij
  have neq : e i ≠ e j := e.injective.ne hij.ne
  let f := fun t => mid (e i) t-mid (e j) t
  have cf : Continuous f := by dsimp [f,mid,Edge.atX]; fun_prop
  have ord : mid (e i) x < mid (e j) x := by
    by_contra! H
    have mem : 0 ∈ Icc (f a) (f x) := ⟨sub_nonpos.mpr init.le,sub_nonneg.mpr H⟩
    obtain ⟨t,ht,he⟩ := isPreconnected_Icc.intermediate_value ha hx cf.continuousOn mem
    exact neq (unique ht (sub_eq_zero.mp he))
  have dj := Set.Ioo_disjoint_Ioo.mp (sep x hx neq)
  have wi := wide x hx (e i)
  have wj := wide x hx (e j)
  change mid (e i) x < mid (e j) x at ord
  dsimp [mid] at ord
  change (u (e i)).atX x ≤ (l (e j)).atX x
  rcases le_total ((u (e i)).atX x) ((u (e j)).atX x) with H|H
  · rw [min_eq_left H, le_max_iff] at dj
    exact dj.resolve_left (not_le.mpr wi)
  · rw [min_eq_right H,le_max_iff] at dj
    rcases dj with h|h <;> linarith

/-- Consecutive windows of empty space in an ordered bank of affine tile
sections are disjoint, and no tile in the bank meets their interiors. -/
theorem bank_gaps (n : ℕ) (h : ℝ) (l u : Fin (n+1) → Edge)
    (wide : ∀ x ∈ Icc 0 h, ∀ i, (l i).atX x ≤ (u i).atX x)
    (order : ∀ x ∈ Icc 0 h, ∀ i j, i < j → (u i).atX x ≤ (l j).atX x) :
    let A := fun i : Fin n => gap h (u i.castSucc).offset (u i.castSucc).slope
                                  (l i.succ).offset (l i.succ).slope
    Pairwise (fun i j => Disjoint (A i) (A j)) ∧
      ∀ i (z : ℝ × ℝ), z ∈ A i → ∀ j, z.2 ∉ Icc ((l j).atX z.1) ((u j).atX z.1) := by
  dsimp only
  have sorted {x : ℝ} (hx : x ∈ Icc 0 h) {i j} (hi : i ≤ j) :
      (u i).atX x ≤ (u j).atX x := by
    rcases hi.eq_or_lt with e|e
    · rw [e]
    · exact (order x hx i j e).trans (wide x hx j)
  have sortedL {x : ℝ} (hx : x ∈ Icc 0 h) {i j} (hi : i ≤ j) :
      (l i).atX x ≤ (l j).atX x := by
    rcases hi.eq_or_lt with e|e
    · rw [e]
    · exact (wide x hx i).trans (order x hx i j e)
  have free (i : Fin n) (z : ℝ × ℝ)
      (hx : z.1 ∈ Icc 0 h) (hz : z.2 ∈ Ioo ((u i.castSucc).atX z.1) ((l i.succ).atX z.1)) (j : Fin (n+1)) :
      z.2 ∉ Icc ((l j).atX z.1) ((u j).atX z.1) := by
    intro bad
    by_cases H : j ≤ i.castSucc
    · exact (not_lt.mpr (bad.2.trans (sorted hx H))) hz.1
    · have H' : i.succ ≤ j := by change i.val+1 ≤ j.val; exact Nat.succ_le_of_lt (lt_of_not_ge H)
      exact (not_lt.mpr ((sortedL hx H').trans bad.1)) hz.2
  constructor
  · intro i j hij
    apply Set.disjoint_left.mpr
    rintro ⟨x,y⟩ ⟨hx,hi⟩ ⟨_,hj⟩
    change y ∈ Ioo ((u i.castSucc).atX x) ((l i.succ).atX x) at hi
    change y ∈ Ioo ((u j.castSucc).atX x) ((l j.succ).atX x) at hj
    rcases lt_or_gt_of_ne hij with h|h
    · have H : i.succ ≤ j.castSucc := Nat.succ_le_of_lt h
      linarith [(sortedL hx H).trans (wide x hx j.castSucc),hi.2,hj.1]
    · have H : j.succ ≤ i.castSucc := Nat.succ_le_of_lt h
      linarith [(sortedL hx H).trans (wide x hx i.castSucc),hj.2,hi.1]
  · intro i z hz; exact free i z hz.1 hz.2

end PackingPhaseIII
