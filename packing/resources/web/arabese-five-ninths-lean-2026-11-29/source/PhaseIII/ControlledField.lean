module

public import PhaseIII.Cutoff

@[expose] public section

open Set PackingAudit MeasureTheory Complex
open scoped BigOperators Classical ENNReal

namespace PackingPhaseIII

noncomputable def field {k : ℕ} (s : ℝ) (v : Cell k → ℝ) (z : ℂ) :=
  latticeValue 0 v (indexAt s z.re) (indexAt s z.im)

noncomputable def truncateCoeff (L t x : ℝ) : ℝ := if t≤x then 0 else L*x^2

noncomputable def coefficient {L s : ℝ} {n k : ℕ} (P : Packing L n) (t : ℝ) (C : Cell k) : ℝ :=
  truncateCoeff L t (cellTilt (s:=s) P C)

theorem coeff_bounds {L s t : ℝ} {n k : ℕ} (P : Packing L n) (hL : 0≤L) (ht : 0<t) (C : Cell k) :
    0≤coefficient (s:=s) P t C ∧ coefficient (s:=s) P t C≤L*t^2 ∧
      coefficient (s:=s) P t C≤L*(cellTilt (s:=s) P C)^2 := by
  unfold coefficient truncateCoeff
  split_ifs with h
  · exact ⟨le_rfl,by positivity,by positivity⟩
  · have h' := cellTilt_bounds (s:=s) P C
    refine ⟨by positivity,mul_le_mul_of_nonneg_left (by nlinarith [mul_nonneg (sub_nonneg.mpr (le_of_not_ge h)) (show 0≤t+cellTilt (s:=s) P C by linarith [h'.1])]) hL, le_rfl⟩

private theorem truncate_jump {L t a b : ℝ} (hL : 0≤L) (ht : 0<t) (ha : 0≤a) (hb : 0≤b) :
    |truncateCoeff L t a-truncateCoeff L t b| ≤ 2*L*t*|a-b|+L*t^2*crossed a b 1 t := by
  rw [threshold_indicator]
  unfold truncateCoeff
  by_cases at' : t≤a <;> by_cases bt : t≤b
  · simp [at',bt]; positivity
  · simp [at',bt,abs_of_nonneg (mul_nonneg hL (sq_nonneg _))]
    have bd : b^2≤t^2 := by nlinarith [mul_nonneg (sub_nonneg.mpr (le_of_not_ge bt)) (add_nonneg ht.le hb)]
    nlinarith [mul_le_mul_of_nonneg_left bd hL,mul_nonneg (mul_nonneg hL ht.le) (abs_nonneg (a-b))]
  · simp [at',bt,abs_of_nonneg (mul_nonneg hL (sq_nonneg _))]
    have bd : a^2≤t^2 := by nlinarith [mul_nonneg (sub_nonneg.mpr (le_of_not_ge at')) (add_nonneg ht.le ha)]
    nlinarith [mul_le_mul_of_nonneg_left bd hL,mul_nonneg (mul_nonneg hL ht.le) (abs_nonneg (a-b))]
  · simp only [at',bt,if_false,decide_false,if_true,mul_zero,add_zero]
    rw [←mul_sub,sq_sub_sq,abs_mul,abs_mul,abs_of_nonneg hL,abs_of_nonneg (add_nonneg ha hb)]
    nlinarith [mul_le_mul_of_nonneg_left (show a+b≤2*t by linarith) (mul_nonneg hL (abs_nonneg (a-b)))]

theorem face_values_nonneg {m : ℕ} {v : Cell (m+1) → ℝ} (hv : ∀ C, 0≤v C) (e : Face m) :
    0≤(ends 0 v e).1 ∧ 0≤(ends 0 v e).2 := by
  obtain ⟨b,r,j⟩ := e
  rw [face_values]
  have h (t : ℤ) : 0≤orientedValue b 0 v r.val t := by
    cases b <;> dsimp [orientedValue,latticeValue] <;> split_ifs <;> first | exact hv _ | exact le_rfl
  exact ⟨h _,h _⟩

/-- Threshold selection and variation control for the *retained*
coefficient of the edited packing, computed from the original waste. -/
theorem coefficient_cutoff {L s t : ℝ} {n m : ℕ} (P : Packing L n) (hL : 0≤L)
    (side : ((m+1:ℕ):ℝ)*s=L) (hs : 1/5≤s) (hs' : s≤1/4) (ht : 0<t) :
    ∃ cut ∈ Ioc t (2*t),
      (perimeterCount (m:=m) (fun C => decide (cut≤cellTilt (s:=s) P C)):ℝ) ≤ 80000*geomConstant*waste L n/t ∧
      (∑ e : Face m, |(ends 0 (coefficient (s:=s) P cut) e).1-(ends 0 (coefficient (s:=s) P cut) e).2|) ≤
        640000*L*t*geomConstant*waste L n := by
  let v := fun C : Cell (m+1) => cellTilt (s:=s) P C
  let a := fun e : Face m => (ends 0 v e).1
  let b := fun e : Face m => (ends 0 v e).2
  obtain ⟨lam,ran,co⟩ := threshold a b (fun _ => 1) (fun _ => zero_le_one) ht
  have jump : (∑ e, |a e-b e|) ≤ 80000*geomConstant*waste L n := by
    change (∑ e, |(ends 0 v e).1-(ends 0 v e).2|) ≤ _
    rw [sum_face_jumps]
    linarith [mesh_variation P true hL side hs hs',mesh_variation P false hL side hs hs']
  simp only [one_mul] at co
  let flag := fun x : ℝ => decide (lam≤x)
  have outside : flag 0=false := by simp [flag,show ¬lam≤0 by linarith [ran.1]]
  have lp : 0<lam := ht.trans ran.1
  have tr : truncateCoeff L lam 0=0 := by simp [truncateCoeff,lp.not_ge]
  have cutCost : (∑ e, crossed (a e) (b e) 1 lam) ≤ 80000*geomConstant*waste L n/t :=
    co.trans (div_le_div_of_nonneg_right jump ht.le)
  refine ⟨lam,ran,?_,?_⟩
  · let U := fun C => flag (v C)
    change (perimeterCount U:ℝ) ≤ _
    unfold perimeterCount
    rw [Finset.card_filter]; push_cast
    apply le_trans _ cutCost
    apply Finset.sum_le_sum
    intro e _
    have id : ends false U e = (ends 0 v e).map flag flag := by rw [←outside]; exact lineEnds_map _ _ _ _
    rw [id,threshold_indicator]
    change (if flag (a e)≠flag (b e) then (1:ℝ) else 0) ≤ if flag (a e)=flag (b e) then 0 else 1
    split_ifs <;> simp_all
  · have mapped (e : Face m) : ends 0 (coefficient (s:=s) P lam) e=(ends 0 v e).map (truncateCoeff L lam) (truncateCoeff L lam) := by
      conv_lhs => rw [←tr]
      exact lineEnds_map _ _ _ _
    have each (e : Face m) : |(ends 0 (coefficient (s:=s) P lam) e).1-(ends 0 (coefficient (s:=s) P lam) e).2| ≤
        2*L*lam*|a e-b e|+L*lam^2*crossed (a e) (b e) 1 lam := by
      rw [mapped]
      exact truncate_jump hL lp (face_values_nonneg (fun C => (cellTilt_bounds _ C).1) e).1
        (face_values_nonneg (fun C => (cellTilt_bounds _ C).1) e).2
    have bd := Finset.sum_le_sum (s:=Finset.univ) (fun e _ => each e)
    rw [Finset.sum_add_distrib,←Finset.mul_sum,←Finset.mul_sum] at bd
    have w0 : 0≤waste L n := by rw [←packing_area P hL]; exact measureReal_nonneg
    let A := 80000*geomConstant*waste L n
    have an : 0≤A := mul_nonneg (mul_nonneg (by norm_num) geom_pos.le) w0
    change _ ≤ A at jump; change _ ≤ A/t at cutCost
    have u := mul_le_mul_of_nonneg_left jump (show 0≤2*L*lam by positivity)
    have v' := mul_le_mul_of_nonneg_left cutCost (show 0≤L*lam^2 by positivity)
    have t2 : lam^2≤4*t^2 := by nlinarith [mul_nonneg (sub_nonneg.mpr ran.2) (add_nonneg (by linarith : 0≤2*t) lp.le)]
    have one := mul_le_mul_of_nonneg_left ran.2 (mul_nonneg hL an)
    have two := mul_le_mul_of_nonneg_left t2 (mul_nonneg hL (div_nonneg an ht.le))
    have inv : t*(A/t)=A := by field_simp
    have red : (L*(A/t))*(4*t^2)=4*t*L*A := by linear_combination (norm := ring_nf) 4*t*L*inv
    rw [red] at two
    apply bd.trans
    have final : 8*L*t*A=640000*L*t*geomConstant*waste L n := by dsimp [A]; ring
    rw [←final]
    linarith

end PackingPhaseIII
