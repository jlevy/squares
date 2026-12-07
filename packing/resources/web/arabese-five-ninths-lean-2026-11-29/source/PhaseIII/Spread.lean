module

public import PhaseIII.TileFirst
public import PhaseIII.TileRemainder

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

noncomputable def tileAverage (L : ℝ) (q : Tile) (f : ℂ→ℂ) (Z : ℂ) :=
  ∫ x in q.inside, f (Z-x/(L:ℂ))

theorem tileAverage_norm (L : ℝ) (q : Tile) (f : ℂ→ℂ) (cf : Continuous f) (fi : Integrable f) :
    Integrable (tileAverage L q f) ∧ (∫ Z, ‖tileAverage L q f Z‖)≤∫ z, ‖f z‖ := by
  let ν := volume.restrict q.inside
  have mass : ν univ=1 := by simp [ν,interior_area]
  letI : IsFiniteMeasure ν := ⟨by rw [mass]; simp⟩
  let F := fun p : ℂ × ℂ => f (p.1-p.2/(L:ℂ))
  have joint : Continuous F := by dsimp [F]; fun_prop
  have trans (x : ℂ) : (∫ Z, ‖F (Z,x)‖)=∫ z, ‖f z‖ := integral_sub_right_eq_self (fun z => ‖f z‖) (x/(L:ℂ))
  have prod : Integrable F (volume.prod ν) := by
    apply (integrable_prod_iff' joint.aestronglyMeasurable).mpr
    refine ⟨Filter.Eventually.of_forall fun x => fi.comp_sub_right (x/(L:ℂ)),?_⟩
    simp_rw [trans]; exact integrable_const _
  refine ⟨prod.integral_prod_left,?_⟩
  have hi := integral_mono_of_nonneg (Filter.Eventually.of_forall (fun _ => norm_nonneg _)) prod.norm.integral_prod_left
    (Filter.Eventually.of_forall (fun Z => norm_integral_le_integral_norm (fun x => F (Z,x))))
  rw [integral_integral_swap prod.norm] at hi
  simp_rw [trans] at hi
  change (∫ Z : ℂ, ‖∫ x : ℂ, F (Z,x) ∂ν‖) ≤ _
  simpa only [integral_const,smul_eq_mul,measureReal_def,mass,ENNReal.toReal_one,one_mul] using hi

/-- Move a point evaluation to the whole physical tile with a quantitative
global error. The translation modulus can be taken from a first derivative
or, for a projected kernel gradient, from the Hessian. -/
theorem point_to_tile {L : ℝ} (hL : 0<L) (q : Tile) (f : ℂ→ℂ) (cf : Continuous f) (fi : Integrable f)
    {D : ℝ} (D0 : 0≤D) (translation : ∀ v, (∫ z : ℂ, ‖f (z+v)-f z‖)≤‖v‖*D) :
    (∫ Z, ‖f (Z-q.center/(L:ℂ))-tileAverage L q f Z‖)≤D/L := by
  let ν := volume.restrict q.inside
  have mass : ν univ=1 := by simp [ν,interior_area]
  letI : IsFiniteMeasure ν := ⟨by rw [mass]; simp⟩
  let c := q.center/(L:ℂ)
  let F := fun p : ℂ × ℂ => f (p.1-c)-f (p.1-p.2/(L:ℂ))
  have joint : Continuous F := by dsimp [F]; fun_prop
  have integ (x : ℂ) : Integrable (fun Z => F (Z,x)) := (fi.comp_sub_right c).sub (fi.comp_sub_right (x/(L:ℂ)))
  have translated (x : ℂ) : (∫ Z, ‖F (Z,x)‖)≤‖q.center-x‖/L*D := by
    let v := (q.center-x)/(L:ℂ)
    let g := fun z => ‖f (z+v)-f z‖
    have eq (Z : ℂ) : ‖F (Z,x)‖=g (Z-c) := by
      rw [norm_sub_rev]; dsimp [g,F,v,c]; congr 3; ring
    simp_rw [eq]
    rw [integral_sub_right_eq_self g c]
    have H := translation v
    simpa only [v,norm_div,Complex.norm_real,Real.norm_eq_abs,abs_of_pos hL] using H
  have bound : ∀ᵐ x ∂ν, (∫ Z, ‖F (Z,x)‖)≤D/L := by
    filter_upwards [ae_restrict_mem (measurable_interior q)] with x hx
    have r := tile_radius _ (inside_closed _ hx)
    rw [norm_sub_rev] at r
    exact (translated x).trans ((mul_le_mul_of_nonneg_right (div_le_div_of_nonneg_right r hL.le) D0).trans_eq (by ring))
  have prod : Integrable F (volume.prod ν) := by
    apply (integrable_prod_iff' joint.aestronglyMeasurable).mpr
    refine ⟨Filter.Eventually.of_forall integ,?_⟩
    apply Integrable.of_bound (joint.norm.stronglyMeasurable.integral_prod_left' (μ:=volume)).aestronglyMeasurable (D/L)
    filter_upwards [bound] with x hx
    rwa [Real.norm_eq_abs,abs_of_nonneg (integral_nonneg (fun _ => norm_nonneg _))]
  have per (Z : ℂ) : (∫ x, F (Z,x) ∂ν) = f (Z-c)-tileAverage L q f Z := by
    have ix : Integrable (fun x : ℂ => f (Z-x/(L:ℂ))) ν := by
      have eq : (fun x : ℂ => f (Z-x/(L:ℂ)))=(fun x => f (Z-L⁻¹ • x)) := by
        funext x; rw [Complex.real_smul,Complex.ofReal_inv,div_eq_inv_mul]
      rw [eq]; exact ((fi.comp_sub_left _).comp_smul (inv_ne_zero hL.ne')).integrableOn
    rw [show (∫ x, F (Z,x) ∂ν) = (∫ x, f (Z-c) ∂ν) - ∫ x, f (Z-x/(L:ℂ)) ∂ν from integral_sub (integrable_const (f (Z-c))) ix]
    simp only [integral_const,measureReal_def,mass,ENNReal.toReal_one,one_smul,tileAverage,ν]
  have hi := integral_mono_of_nonneg (Filter.Eventually.of_forall (fun _ => norm_nonneg _)) prod.norm.integral_prod_left
    (Filter.Eventually.of_forall (fun Z => norm_integral_le_integral_norm (fun x => F (Z,x))))
  rw [integral_integral_swap prod.norm] at hi
  simp_rw [per] at hi
  have up := integral_mono_ae prod.norm.integral_prod_right (integrable_const (D/L)) bound
  exact hi.trans (by simpa only [integral_const,smul_eq_mul,measureReal_def,mass,ENNReal.toReal_one,one_mul] using up)

theorem derivative_translation (A : ℂ→ℂ→L[ℝ]ℂ) (B : ℂ→ℂ→L[ℝ](ℂ→L[ℝ]ℂ))
    (hd : ∀ z, HasFDerivAt A (B z) z) (cont : Continuous B) (ib : Integrable (fun z => ‖B z‖))
    (b : Bool) (h : ℂ) :
    (∫ z, ‖A (z+h) (axisVector b)-A z (axisVector b)‖)≤‖h‖*(∫ z, ‖B z‖) := by
  let ev := ContinuousLinearMap.apply ℝ ℂ (axisVector b)
  let d := fun z => ev.comp (B z)
  have V : ‖axisVector b‖=1 := by cases b <;> simp [axisVector]
  have en : ‖ev‖≤1 := (ContinuousLinearMap.opNorm_le_bound _ zero_le_one (by intro g; simpa [ev,V] using g.le_opNorm (axisVector b)))
  have cc : Continuous d := by dsimp [d]; fun_prop
  have bnorm (z : ℂ) : ‖d z‖≤‖B z‖ := (ev.opNorm_comp_le _).trans (mul_le_of_le_one_left (norm_nonneg _) en)
  have id : Integrable (fun z => ‖d z‖) := ib.mono' cc.norm.aestronglyMeasurable
    (Filter.Eventually.of_forall fun z => by simpa only [Real.norm_eq_abs,abs_norm] using bnorm z)
  have der (z) : HasFDerivAt (fun x => A x (axisVector b)) (d z) z := ev.hasFDerivAt.comp z (hd z)
  exact (translated_first _ d der cc id h).trans (mul_le_mul_of_nonneg_left (integral_mono id ib bnorm) (norm_nonneg _))

end PackingPhaseIII
