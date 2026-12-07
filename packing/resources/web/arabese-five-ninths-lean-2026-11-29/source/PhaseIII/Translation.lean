module

public import PhaseIII.StepVariation

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators Classical

namespace PackingPhaseIII

private def axial (b : Bool) (z : ℂ) := if b then z.re else z.im
private def transverse (b : Bool) (z : ℂ) := if b then z.im else z.re
private noncomputable def advance (b : Bool) (h : ℝ) : ℂ := if b then (h:ℂ) else (h:ℂ)*I

private theorem line_integrable {k : ℕ} (s : ℝ) (v : Fin k→ℝ) : Integrable (lineField s v) :=
  integrable_finset_sum _ (fun i _ => (integrableOn_const (hs:=measure_Ico_lt_top.ne)).integrable_indicator measurableSet_Ico)

private theorem product_mass (b : Bool) (f g : ℝ→ℝ) (fi : Integrable f) (gi : Integrable g) :
    Integrable (fun z : ℂ => f (axial b z)*g (transverse b z)) ∧
    (∫ z : ℂ, f (axial b z)*g (transverse b z))=(∫ x, f x)*(∫ y, g y) := by
  let e := Complex.measurableEquivRealProd
  have mp := Complex.volume_preserving_equiv_real_prod
  cases b with
  | true =>
    let F := fun p : ℝ×ℝ => f p.1*g p.2
    exact ⟨mp.integrable_comp_of_integrable (fi.mul_prod gi),
      (mp.integral_comp' F).trans (integral_prod_mul _ _)⟩
  | false =>
    let G := fun p : ℝ×ℝ => g p.1*f p.2
    have int : Integrable (fun z : ℂ => G (e z)) := mp.integrable_comp_of_integrable (gi.mul_prod fi)
    have eq := (mp.integral_comp' G).trans (integral_prod_mul _ _)
    exact ⟨by simpa [G,e,axial,transverse,mul_comm] using int,
      by simpa [G,e,axial,transverse,mul_comm] using eq⟩

private theorem slice_field {k : ℕ} {s : ℝ} (hs : 0<s) (v : Cell k → ℝ) (b : Bool) (z : ℂ) :
    field s v z=∑ r, lineField s (fun i => v (lineCell b r i)) (axial b z)*
      (band s r).indicator (fun _ => (1:ℝ)) (transverse b z) := by
  rw [field_expansion hs v,←sum_grid b]
  apply Finset.sum_congr rfl
  intro r _
  unfold lineField
  rw [Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro i _
  cases b <;> simp only [lineCell,Bool.false_eq_true,ite_false,ite_true,axial,transverse,patch,
    Set.indicator_apply,Set.mem_preimage,Set.mem_prod,Complex.measurableEquivRealProd_apply] <;>
    split_ifs <;> simp_all

/-- Physical translation of a finite mesh field, with all exterior jumps
included by zero extension. The constant is independent of the number of
cells and the translation can cross arbitrarily many of them. -/
theorem field_translation {m : ℕ} {s : ℝ} (hs : 0<s) (v : Cell (m+1) → ℝ) (u : ℂ) :
    (∫ z, |field s v (z+u)-field s v z|) ≤
      ‖u‖*s*(∑ e : Face m, |(ends 0 v e).1-(ends 0 v e).2|) := by
  have one (b : Bool) (h : ℝ) : (∫ z, |field s v (z+advance b h)-field s v z|) ≤
      |h| * s*(∑ r, lineVar (fun i => v (lineCell b r i))) := by
    let f := fun r : Fin (m+1) => lineField s (fun i => v (lineCell b r i))
    let d := fun r (x : ℝ) => |f r (x+h)-f r x|
    let g := fun r : Fin (m+1) => (band s r).indicator (fun _ => (1:ℝ))
    have gd (r) : Integrable (g r) := (integrableOn_const (hs:=measure_Ico_lt_top.ne)).integrable_indicator measurableSet_Ico
    have fd (r) : Integrable (d r) := (((line_integrable s _).comp_add_right h).sub (line_integrable s _)).abs
    have mass (r) := product_mass b (d r) (g r) (fd r) (gd r)
    have diff (z : ℂ) : |field s v (z+advance b h)-field s v z| ≤
        ∑ r, d r (axial b z)*g r (transverse b z) := by
      rw [slice_field hs v b,slice_field hs v b]
      have ax : axial b (z+advance b h)=axial b z+h := by cases b <;> simp [axial,advance]
      have tr : transverse b (z+advance b h)=transverse b z := by cases b <;> simp [transverse,advance]
      rw [ax,tr,←Finset.sum_sub_distrib]
      simp_rw [←sub_mul]
      have nn (r x) : 0≤g r x := indicator_nonneg (fun _ _ => zero_le_one) _
      simpa only [Real.norm_eq_abs,abs_mul,abs_of_nonneg (nn _ _),d,f,g] using
        norm_sum_le Finset.univ (fun r => (f r (axial b z+h)-f r (axial b z))*g r (transverse b z))
    have H := integral_mono_of_nonneg (Filter.Eventually.of_forall (fun x => abs_nonneg _))
      (integrable_finset_sum Finset.univ (fun r _ => (mass r).1)) (Filter.Eventually.of_forall diff)
    rw [integral_finset_sum _ (fun r _ => (mass r).1)] at H
    apply H.trans
    rw [Finset.mul_sum]
    apply Finset.sum_le_sum
    intro r _
    have gm : (∫ y, g r y)=s := by
      rw [show (∫ y,g r y)=volume.real (band s r) from integral_indicator_one measurableSet_Ico,
        measureReal_def,rowBand_area hs.le,ENNReal.toReal_ofReal hs.le]
    rw [(mass r).2,gm]
    exact (mul_le_mul_of_nonneg_right (line_field_shift hs.le _ h) hs.le).trans_eq (by ring)
  let A := advance true u.re
  let B := advance false u.im
  have eq : A+B=u := by simpa [A,B,advance] using Complex.re_add_im u
  let F := field s v
  have iF := integrable_field hs v
  have pair (h : ℂ) : Integrable (fun z => |F (z+h)-F z|) := ((iF.comp_add_right h).sub iF).abs
  have shifted := (pair B).comp_add_right A
  have bd := integral_mono (pair u) (shifted.add (pair A)) (by
    intro z
    change |F (z+u)-F z|≤ |F ((z+A)+B)-F (z+A)|+|F (z+A)-F z|
    rw [add_assoc,eq]; exact abs_sub_le _ _ _)
  simp only [Pi.add_apply] at bd
  rw [integral_add shifted (pair A),integral_add_right_eq_self (fun z => |F (z+B)-F z|) A] at bd
  have h1 := one true u.re; have h2 := one false u.im
  rw [sum_face_jumps]
  have nonneg (b : Bool) : 0≤s*(∑ r, lineVar (fun i => v (lineCell b r i))) := by dsimp [lineVar]; positivity
  have x := mul_le_mul_of_nonneg_right (Complex.abs_re_le_norm u) (nonneg true)
  have y := mul_le_mul_of_nonneg_right (Complex.abs_im_le_norm u) (nonneg false)
  change (∫ z, |F (z+u)-F z|)≤_
  change (∫ z, |F (z+A)-F z|)≤_ at h1
  change (∫ z, |F (z+B)-F z|)≤_ at h2
  linarith

end PackingPhaseIII
