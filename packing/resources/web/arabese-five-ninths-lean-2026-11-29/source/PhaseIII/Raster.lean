module

public import PhaseIII.Faces

@[expose] public section

open Complex PackingAudit Set MeasureTheory
open scoped BigOperators Classical

namespace PackingPhaseIII

/-- Extend a finite grid field to the integer lattice by an exterior value. -/
def latticeValue {α : Type*} {k : ℕ} (o : α) (U : Cell k → α) (i j : ℤ) : α :=
  if h : (0 ≤ i ∧ i<(k:ℤ)) ∧ (0≤j ∧ j<(k:ℤ)) then
    U (⟨i.toNat,by omega⟩,⟨j.toNat,by omega⟩) else o

theorem lattice_fin {α : Type*} {k : ℕ} (o : α) (U : Cell k → α) (i j : Fin k) :
    latticeValue o U i.val j.val=U (i,j) := by
  simp [latticeValue,i.isLt,j.isLt]

def orientedValue {α : Type*} {k : ℕ} (b : Bool) (o : α) (U : Cell k → α) (r j : ℤ) :=
  if b then latticeValue o U j r else latticeValue o U r j

theorem oriented_fin {α : Type*} {k : ℕ} (b : Bool) (o : α) (U : Cell k → α) (r j : Fin k) :
    orientedValue b o U r.val j.val=U (lineCell b r j) := by cases b <;> simp [orientedValue,lineCell,lattice_fin]

theorem oriented_out {α : Type*} {k : ℕ} (b : Bool) (o : α) (U : Cell k → α) {r j : ℤ}
    (h : r<0 ∨ (k:ℤ)≤r ∨ j<0 ∨ (k:ℤ)≤j) : orientedValue b o U r j=o := by
  cases b <;> dsimp [orientedValue,latticeValue] <;> split_ifs <;> first | rfl | omega

/-- The two labels on either side of a face are evaluations of the
zero-extended grid at consecutive lattice indices. -/
theorem face_values {α : Type*} {m : ℕ} (o : α) (U : Cell (m+1) → α) (b : Bool)
    (r : Fin (m+1)) (j : Fin (m+2)) :
    ends o U (b,r,j) = (orientedValue b o U r.val ((j.val:ℤ)-1),
                         orientedValue b o U r.val (j.val:ℤ)) := by
  refine Fin.cases ?_ (fun t => ?_) j
  · change (o,U (lineCell b r 0)) = (_, _)
    rw [oriented_out b o U (by norm_num)]
    exact Prod.ext rfl (oriented_fin b o U r 0).symm
  · refine Fin.lastCases ?_ (fun u => ?_) t
    · simp only [ends,lineEnds,Fin.cases_succ,Fin.lastCases_last]
      have prev : ((((Fin.last m).succ.val:ℕ):ℤ)-1)=(Fin.last m).val := by simp
      rw [prev,oriented_fin,oriented_out b o U (by right; right; right; simp)]
    · simp only [ends,lineEnds,Fin.cases_succ,Fin.lastCases_castSucc]
      have prev : (((u.castSucc.succ.val:ℕ):ℤ)-1)=u.castSucc.val := by simp
      rw [prev,oriented_fin]
      exact Prod.ext rfl (oriented_fin b o U r u.succ).symm

noncomputable def anchor {m : ℕ} (s : ℝ) (e : Face m) : ℂ :=
  if e.1 then ⟨e.2.2.val*s,(e.2.1.val+1/2)*s⟩ else ⟨(e.2.1.val+1/2)*s,e.2.2.val*s⟩

def boundaryFaces {m : ℕ} (U : Cell (m+1) → Bool) :=
  Finset.univ.filter fun e : Face m => (ends false U e).1≠(ends false U e).2

/-- Each transition along a grid line corresponds to a counted boundary
face at the intervening lattice coordinate. -/
theorem transition_face {m : ℕ} (U : Cell (m+1) → Bool) (b : Bool) (r j : ℤ)
    (h : orientedValue b false U r j ≠ orientedValue b false U r (j+1)) :
    ∃ e ∈ boundaryFaces U, e.1=b ∧ (e.2.1.val:ℤ)=r ∧ (e.2.2.val:ℤ)=j+1 := by
  have row : 0≤r ∧ r<(m+1:ℕ) := by
    by_contra hh
    have out : r<0 ∨ ((m+1:ℕ):ℤ)≤r := by omega
    exact h ((oriented_out b false U (j:=j) (by omega)).trans (oriented_out b false U (j:=j+1) (by omega)).symm)
  have col : 0≤j+1 ∧ j+1≤(m+1:ℕ) := by
    by_contra hh
    have a : j<0 ∨ ((m+1:ℕ):ℤ)≤j := by omega
    have d : j+1<0 ∨ ((m+1:ℕ):ℤ)≤j+1 := by omega
    exact h ((oriented_out b false U (r:=r) (j:=j) (by omega)).trans (oriented_out b false U (j:=j+1) (by omega)).symm)
  let i : Fin (m+1) := ⟨r.toNat,by omega⟩
  let k : Fin (m+2) := ⟨(j+1).toNat,by omega⟩
  have ei : (i.val:ℤ)=r := Int.toNat_of_nonneg row.1
  have ek : (k.val:ℤ)=j+1 := Int.toNat_of_nonneg col.1
  refine ⟨(b,i,k),Finset.mem_filter.mpr ⟨Finset.mem_univ _,?_⟩,rfl,ei,ek⟩
  rw [face_values,ei,ek,add_sub_cancel_right]; exact h

/-- Some adjacent integers between endpoints with different values change
value. The ordering is independent of the direction of travel. -/
theorem integer_crossing {α : Type*} (f : ℤ→α) (a b : ℤ) (hab : f a≠f b) :
    ∃ j, min a b ≤ j ∧ j<max a b ∧ f j≠f (j+1) := by
  have aux (x : ℤ) (d : ℕ) : f x ≠ f (x+d) → ∃ j, x≤j ∧ j<x+d ∧ f j≠f (j+1) := by
    induction d with
    | zero => simp
    | succ d ih =>
      intro he
      by_cases prev : f x=f (x+d)
      · refine ⟨x+d,by omega,by omega,?_⟩
        exact fun h => he (by simpa [Nat.cast_succ,add_assoc] using prev.trans h)
      · obtain ⟨j,l,r,h⟩ := ih prev
        exact ⟨j,l,by omega,h⟩
  rcases le_total a b with h|h
  · obtain ⟨j,l,r,e⟩ := aux a (b-a).toNat (by rwa [show a+((b-a).toNat:ℤ)=b by omega])
    exact ⟨j,by simpa [min_eq_left h] using l,by rw [max_eq_right h]; omega,e⟩
  · obtain ⟨j,l,r,e⟩ := aux b (a-b).toNat (by rw [show b+((a-b).toNat:ℤ)=a by omega]; exact hab.symm)
    exact ⟨j,by simpa [min_eq_right h] using l,by rw [max_eq_left h]; omega,e⟩

end PackingPhaseIII
