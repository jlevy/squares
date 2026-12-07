module

public import PhaseIII.FieldCells

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators Classical

namespace PackingPhaseIII

noncomputable def heaviside (a x : ℝ) : ℝ := if a≤x then 1 else 0

theorem step_shift (a h : ℝ) :
    Integrable (fun x => |heaviside a (x+h)-heaviside a x|) ∧
    (∫ x, |heaviside a (x+h)-heaviside a x|)= |h| := by
  let A := Ico (min a (a-h)) (max a (a-h))
  have eq : (fun x => |heaviside a (x+h)-heaviside a x|)= A.indicator (fun _ => (1:ℝ)) := by
    funext x
    by_cases h0 : 0≤h
    · have H : a-h≤a := by linarith
      simp only [A,min_eq_right H,max_eq_left H,Set.indicator_apply,Set.mem_Ico,heaviside]
      by_cases p : a≤x+h <;> by_cases q : a≤x <;> split_ifs <;> norm_num <;> grind
    · have H : a≤a-h := by linarith
      simp only [A,min_eq_left H,max_eq_right H,Set.indicator_apply,Set.mem_Ico,heaviside]
      by_cases p : a≤x+h <;> by_cases q : a≤x <;> split_ifs <;> norm_num <;> grind
  rw [eq]
  refine ⟨(integrableOn_const (hs:=measure_Ico_lt_top.ne)).integrable_indicator measurableSet_Ico,?_⟩
  change (∫ x, A.indicator 1 x) = |h|
  rw [integral_indicator_one (show MeasurableSet A from measurableSet_Ico),measureReal_def,Real.volume_Ico,
    ENNReal.toReal_ofReal (sub_nonneg.mpr min_le_max)]
  rcases le_total 0 h with h'|h'
  · have e : a-h≤a := by linarith
    rw [max_eq_left e,min_eq_right e,abs_of_nonneg h']; ring
  · have e : a≤a-h := by linarith
    rw [max_eq_right e,min_eq_left e,abs_of_nonpos h']; ring

noncomputable def lineField {k : ℕ} (s : ℝ) (v : Fin k → ℝ) (x : ℝ) :=
  ∑ i, (band s i).indicator (fun _ => v i) x

/-- Summation by parts on a grid line expresses its field by signed edge
jumps, including jumps to and from zero outside the grid. -/
theorem line_by_parts {m : ℕ} {s : ℝ} (hs : 0≤s) (v : Fin (m+1) → ℝ) (x : ℝ) :
    lineField s v x = ∑ j : Fin (m+2), ((lineEnds 0 v j).2-(lineEnds 0 v j).1)*heaviside (j.val*s) x := by
  let H := fun k : ℕ => heaviside (k*s) x
  have piece (i : Fin (m+1)) : (band s i).indicator (fun _ => v i) x = v i*H i.val-v i*H (i.val+1) := by
    simp only [band,Set.indicator_apply,Set.mem_Ico,H,heaviside,Nat.cast_add,Nat.cast_one]
    have order : (i.val:ℝ)*s≤((i.val:ℝ)+1)*s := by linarith
    split_ifs <;> simp_all <;> grind
  unfold lineField
  simp_rw [piece]
  rw [Finset.sum_sub_distrib]
  let R := fun j : Fin (m+2) => (lineEnds 0 v j).2*H j.val
  let L := fun j : Fin (m+2) => (lineEnds 0 v j).1*H j.val
  have decomp (j : Fin (m+2)) :
      ((lineEnds 0 v j).2-(lineEnds 0 v j).1)*heaviside (j.val*s) x=R j-L j := sub_mul _ _ _
  simp_rw [decomp,Finset.sum_sub_distrib]
  have right (i : Fin (m+1)) : R i.castSucc=v i*H i.val := by
    refine Fin.cases ?_ (fun j => ?_) i
    · rfl
    · change (lineEnds 0 v j.castSucc.succ).2*_ = _
      simp only [lineEnds,Fin.cases_succ,Fin.lastCases_castSucc]; rfl
  have left (i : Fin (m+1)) : L i.succ=v i*H (i.val+1) := by
    refine Fin.lastCases ?_ (fun j => ?_) i <;>
      simp only [L,lineEnds,Fin.cases_succ,Fin.lastCases_last,Fin.lastCases_castSucc,Fin.val_succ]
  have rend : R (Fin.last (m+1))=0 := by
    dsimp only [R]
    rw [←Fin.succ_last]; simp only [lineEnds,Fin.cases_succ,Fin.lastCases_last,zero_mul]
  have lstart : L 0=0 := by change 0*_ = _; exact zero_mul _
  rw [Fin.sum_univ_castSucc R,Fin.sum_univ_succ L,rend,lstart,zero_add,add_zero]
  simp_rw [right,left]

theorem line_field_shift {m : ℕ} {s : ℝ} (hs : 0≤s) (v : Fin (m+1)→ℝ) (h : ℝ) :
    (∫ x, |lineField s v (x+h)-lineField s v x|) ≤ |h| * lineVar v := by
  let d := fun j : Fin (m+2) => (lineEnds 0 v j).2-(lineEnds 0 v j).1
  let a := fun j : Fin (m+2) => (j.val:ℝ)*s
  let F := fun j x => |d j| * |heaviside (a j) (x+h)-heaviside (a j) x|
  have fi (j) : Integrable (F j) := (step_shift (a j) h).1.const_mul _
  have bd (x : ℝ) : |lineField s v (x+h)-lineField s v x| ≤ ∑ j, F j x := by
    rw [line_by_parts hs,line_by_parts hs,←Finset.sum_sub_distrib]
    simp_rw [←mul_sub]
    simpa only [Real.norm_eq_abs,abs_mul,F,d,a] using norm_sum_le Finset.univ
      (fun j => d j*(heaviside (a j) (x+h)-heaviside (a j) x))
  have mono := integral_mono_of_nonneg (Filter.Eventually.of_forall (fun x => abs_nonneg _))
    (integrable_finset_sum Finset.univ (fun i _ => fi i)) (Filter.Eventually.of_forall bd)
  rw [integral_finset_sum _ (fun i _ => fi i)] at mono
  have each (j) : (∫ x, F j x)= |d j| * |h| := by rw [show (∫ x, F j x)=_ from integral_const_mul _ _,(step_shift _ h).2]
  simp_rw [each,←Finset.sum_mul] at mono
  have tot : (∑ j, |d j|)=lineVar v := by
    rw [Fin.sum_univ_succ,Fin.sum_univ_castSucc,lineVar]
    simp [d,lineEnds,add_assoc]
    rw [←Fin.succ_last]; simp only [Fin.cases_succ,Fin.lastCases_last,zero_sub,abs_neg,sub_zero]
  rw [tot,mul_comm] at mono
  exact mono

end PackingPhaseIII
