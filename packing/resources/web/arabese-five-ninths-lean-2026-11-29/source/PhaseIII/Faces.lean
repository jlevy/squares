module

public import PhaseIII.Energy
public import PhaseIII.Mesh

@[expose] public section

open Set PackingAudit MeasureTheory Complex
open scoped BigOperators Classical

namespace PackingPhaseIII

abbrev Face (m : ℕ) := Bool × Fin (m+1) × Fin (m+2)

/-- Include the left and right exterior states on each line. -/
def lineEnds {α : Type*} {m : ℕ} (exterior : α) (v : Fin (m+1) → α) (i : Fin (m+2)) : α × α :=
  Fin.cases (exterior,v 0) (Fin.lastCases (v (Fin.last m),exterior) (fun j => (v j.castSucc,v j.succ))) i

def ends {α : Type*} {m : ℕ} (outside : α) (v : Cell (m+1) → α) (e : Face m) : α × α :=
  lineEnds outside (fun i => v (lineCell e.1 e.2.1 i)) e.2.2

theorem sum_face_jumps {m : ℕ} (v : Cell (m+1) → ℝ) :
    (∑ e : Face m, |(ends 0 v e).1-(ends 0 v e).2|) =
    (∑ r, lineVar (fun i => v (lineCell true r i)))+
    (∑ r, lineVar (fun i => v (lineCell false r i))) := by
  have onLine (f : Fin (m+1) → ℝ) :
      (∑ i : Fin (m+2), |(lineEnds 0 f i).1-(lineEnds 0 f i).2|)=lineVar f := by
    rw [Fin.sum_univ_succ,Fin.sum_univ_castSucc,lineVar]
    simp [lineEnds,abs_sub_comm,add_assoc]
    rw [← Fin.succ_last]
    simp only [Fin.cases_succ,Fin.lastCases_last,sub_zero]
  simp only [Fintype.sum_prod_type,ends,onLine]
  have all : (Finset.univ : Finset Bool)={true,false} := by decide
  rw [all]; simp

theorem threshold_indicator (a b t : ℝ) :
    crossed a b 1 t = if decide (t≤a) = decide (t≤b) then 0 else 1 := by
  simp only [crossed,Set.indicator_apply,Set.mem_Ioc]
  by_cases x : t≤a <;> by_cases y : t≤b <;> simp [x,y]

theorem lineEnds_map {α β : Type*} {m : ℕ} (f : α→β) (o : α) (v : Fin (m+1) → α) (i : Fin (m+2)) :
    lineEnds (f o) (fun j => f (v j)) i = ((lineEnds o v i).map f f) := by
  refine Fin.cases ?_ (fun j => ?_) i
  · rfl
  · refine Fin.lastCases ?_ (fun k => ?_) j <;> simp only [lineEnds,Fin.cases_succ,Fin.lastCases_last,Fin.lastCases_castSucc] <;> rfl

noncomputable def perimeterCount {m : ℕ} (U : Cell (m+1) → Bool) : ℕ :=
  (Finset.univ.filter fun e : Face m => (ends false U e).1≠(ends false U e).2).card

/-- A threshold for the actual packing. The superlevel mask's number of
boundary faces, including the outer box, is controlled by the original
waste divided by the physical tilt threshold. -/
theorem mesh_cutoff_threshold {L s t : ℝ} {n m : ℕ} (P : Packing L n) (hL : 0≤L)
    (side : ((m+1:ℕ):ℝ)*s=L) (hs : 1/5≤s) (hs' : s≤1/4) (ht : 0<t) :
    ∃ cut ∈ Ioc t (2*t),
      (perimeterCount (m:=m) (fun C => decide (cut≤cellTilt (s:=s) P C)) : ℝ)
       ≤ 80000*geomConstant*waste L n/t := by
  let v := fun C : Cell (m+1) => cellTilt (s:=s) P C
  let a := fun e : Face m => (ends 0 v e).1
  let b := fun e : Face m => (ends 0 v e).2
  obtain ⟨lam,hl,cost⟩ := threshold a b (fun _ => 1) (fun _ => zero_le_one) ht
  refine ⟨lam,hl,?_⟩
  let flag := fun x : ℝ => decide (lam≤x)
  have outside : flag 0=false := by simp [flag,show ¬lam≤0 by linarith [hl.1]]
  have map (e : Face m) : ends false (fun C => flag (v C)) e=(ends 0 v e).map flag flag := by
    rw [← outside]; exact lineEnds_map flag _ _ _
  have corners (e : Face m) := threshold_indicator (a e) (b e) lam
  have size : (perimeterCount (fun C => flag (v C)):ℝ)=∑ e, crossed (a e) (b e) 1 lam := by
    unfold perimeterCount
    rw [Finset.card_filter]; push_cast
    apply Finset.sum_congr rfl
    intro e _
    rw [map,corners]
    change (if _ ≠ _ then (1:ℝ) else 0) = if _ = _ then 0 else 1
    by_cases he : flag (a e)=flag (b e) <;> simp_all [flag,a,b]
  change (perimeterCount (fun C => flag (v C)):ℝ)≤_
  rw [size]
  apply cost.trans
  apply div_le_div_of_nonneg_right _ ht.le
  simp only [one_mul]
  change (∑ e, |(ends 0 v e).1-(ends 0 v e).2|) ≤ _
  rw [sum_face_jumps]
  linarith [mesh_variation P true hL side hs hs',mesh_variation P false hL side hs hs']

end PackingPhaseIII
