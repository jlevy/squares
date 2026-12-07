module

public import PhaseIII.CellTilt

@[expose] public section

open Set PackingAudit MeasureTheory Complex
open scoped BigOperators Classical

namespace PackingPhaseIII

/-- A horizontal or vertical line, with r fixed and i varying. -/
def lineCell {k : ℕ} (horizontal : Bool) (r i : Fin k) : Cell k :=
  if horizontal then (i,r) else (r,i)

noncomputable def lineVar {m : ℕ} (v : Fin (m+1) → ℝ) : ℝ :=
  |v 0|+(∑ i : Fin m, |v i.succ-v i.castSucc|)+|v (Fin.last m)|

theorem variation_controls {m : ℕ} (v : Fin (m+1) → ℝ) (j : Fin (m+1)) :
    |v j|≤lineVar v := by
  have from_left : ∀ (a : ℕ) (f : Fin (a+1) → ℝ) j, |f j| ≤ |f 0| + ∑ i : Fin a, |f i.succ-f i.castSucc| := by
    intro a
    induction a with
    | zero => intro f j; have he : j=0 := Fin.ext (by have := j.isLt; omega); simp [he]
    | succ a ih =>
      intro f j
      let v' := fun i : Fin (a+1) => f i.castSucc
      let k := Fin.last a
      have prior (i : Fin (a+1)) := ih v' i
      rw [Fin.sum_univ_castSucc]
      rcases Fin.eq_castSucc_or_eq_last j with ⟨i,rfl⟩|rfl
      · exact (prior i).trans (by dsimp [v']; simp only [Fin.succ_castSucc]; gcongr; exact le_add_of_nonneg_right (abs_nonneg _))
      · have tri := abs_add_le (f k.castSucc) (f k.succ-f k.castSucc)
        rw [add_sub_cancel] at tri
        have hh := prior k
        dsimp [v'] at hh
        simp only [Fin.succ_castSucc] at *
        exact tri.trans (by dsimp [k] at *; linarith)
  exact (from_left m v j).trans (le_add_of_nonneg_right (abs_nonneg _))

theorem physical_line_variation {L s : ℝ} {n m : ℕ} (P : Packing L n) (b : Bool) (r : Fin (m+1))
    (side : ((m+1:ℕ):ℝ)*s=L) (hs : 1/5≤s) (hs' : s≤1/4) :
    lineVar (fun i => cellTilt (s:=s) P (lineCell b r i)) ≤
      (4*geomConstant)*∑ i, cellBudget P s (lineCell b r i) := by
  let C := lineCell b r
  let value := fun i => cellTilt (s:=s) P (C i)
  let B := fun i => cellBudget P s (C i)
  have B0 (i) : 0≤B i := measureReal_nonneg
  have ss : 0≤s := by linarith
  have adjacent (i : Fin m) : ‖midpoint s (C i.castSucc)-midpoint s (C i.succ)‖≤s := by
    cases b with
    | false =>
      have eq : midpoint s (C i.castSucc)-midpoint s (C i.succ)=-(s:ℂ)*I := by
        apply Complex.ext <;> simp [C,lineCell,midpoint] <;> ring
      rw [eq]; simp [abs_of_nonneg ss]
    | true =>
      have eq : midpoint s (C i.castSucc)-midpoint s (C i.succ)=-(s:ℂ) := by
        apply Complex.ext <;> simp [C,lineCell,midpoint] <;> ring
      rw [eq]; simp [abs_of_nonneg ss]
  have edge (i : Fin m) : |value i.succ-value i.castSucc|≤geomConstant*(B i.castSucc+B i.succ) := by
    rw [abs_sub_comm]; exact edge_charge P _ _ side hs hs' (adjacent i)
  have start : value 0≤geomConstant*B 0 := by
    apply wall_charge P (C 0) (if b then .left else .bottom) hs'
    cases b <;> simp [C,lineCell,midpoint,Wall.margin] <;> linarith
  have stop : value (Fin.last m)≤geomConstant*B (Fin.last m) := by
    apply wall_charge P (C (Fin.last m)) (if b then .right else .top) hs'
    cases b <;> simp [C,lineCell,midpoint,Wall.margin] <;>
      push_cast at side <;> nlinarith
  have main := Finset.sum_le_sum (s:=Finset.univ) (fun i _ => edge i)
  rw [←Finset.mul_sum,Finset.sum_add_distrib] at main
  have left : (∑ i : Fin m, B i.castSucc) ≤ ∑ i, B i := by
    conv_rhs => rw [Fin.sum_univ_castSucc]
    linarith [B0 (Fin.last m)]
  have right : (∑ i : Fin m, B i.succ) ≤ ∑ i, B i := by
    conv_rhs => rw [Fin.sum_univ_succ]
    linarith [B0 0]
  have single (j : Fin (m+1)) : B j ≤ ∑ i, B i := Finset.single_le_sum (fun i _ => B0 i) (Finset.mem_univ j)
  change |value 0|+_+|value (Fin.last m)| ≤ _
  rw [abs_of_nonneg (cellTilt_bounds P (C 0)).1,abs_of_nonneg (cellTilt_bounds P (C (Fin.last m))).1]
  change value 0+(∑ i : Fin m, |value i.succ-value i.castSucc|)+value (Fin.last m) ≤ 4*geomConstant*(∑ i, B i)
  linarith [mul_le_mul_of_nonneg_left (single 0) geom_pos.le,
    mul_le_mul_of_nonneg_left (single (Fin.last m)) geom_pos.le,
    mul_le_mul_of_nonneg_left (add_le_add left right) geom_pos.le]

theorem sum_grid {k : ℕ} (b : Bool) (f : Cell k → ℝ) :
    (∑ r, ∑ i, f (lineCell b r i)) = ∑ C, f C := by
  rw [Fintype.sum_prod_type]
  cases b <;> simp only [lineCell,Bool.false_eq_true,ite_false,ite_true]
  exact Finset.sum_comm

theorem mesh_variation {L s : ℝ} {n m : ℕ} (P : Packing L n) (b : Bool)
    (hL : 0≤L) (side : ((m+1:ℕ):ℝ)*s=L) (hs : 1/5≤s) (hs' : s≤1/4) :
    (∑ r : Fin (m+1), lineVar (fun i => cellTilt (s:=s) P (lineCell b r i))) ≤
      40000*geomConstant*waste L n := by
  have h := Finset.sum_le_sum (s:=Finset.univ) (fun r _ => physical_line_variation P b r side hs hs')
  rw [←Finset.mul_sum,sum_grid] at h
  exact h.trans ((mul_le_mul_of_nonneg_left (total_cell_budget (k:=m+1) P hL hs)
    (show 0≤4*geomConstant by linarith [geom_pos])).trans_eq (by ring))

end PackingPhaseIII
