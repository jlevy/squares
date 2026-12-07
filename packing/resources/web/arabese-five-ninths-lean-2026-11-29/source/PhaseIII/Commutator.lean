module

public import PhaseIII.Balance
public import PhaseIII.Translation

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators Classical

namespace PackingPhaseIII

noncomputable def smooth (K f : ℂ→ℂ) (Z : ℂ) := ∫ t, K t*f (Z-t)

private theorem integrated_fibers (F : ℂ × ℂ→ℂ) (meas : Measurable F) (g : ℂ→ℝ) (ig : Integrable g)
    (slices : ∀ t, Integrable (fun z => F (z,t))) (bound : ∀ t, (∫ z, ‖F (z,t)‖)≤g t) :
    MassBound (fun z => ∫ t, F (z,t)) (∫ t, g t) := by
  have it : Integrable (fun t => ∫ z, ‖F (z,t)‖) := ig.mono'
    (meas.stronglyMeasurable.norm.integral_prod_left' (μ:=volume)).aestronglyMeasurable
    (Filter.Eventually.of_forall fun t => by
      rw [Real.norm_eq_abs,abs_of_nonneg (integral_nonneg fun _ => norm_nonneg _)]; exact bound t)
  have joint : Integrable F (volume.prod volume) :=
    (integrable_prod_iff' meas.aestronglyMeasurable).mpr ⟨Filter.Eventually.of_forall slices,it⟩
  refine ⟨joint.integral_prod_left,?_⟩
  have H := integral_mono_of_nonneg (Filter.Eventually.of_forall fun _ => norm_nonneg _)
    joint.norm.integral_prod_left (Filter.Eventually.of_forall fun Z => norm_integral_le_integral_norm (fun t => F (Z,t)))
  rw [integral_integral_swap joint.norm] at H
  exact H.trans (integral_mono it ig bound)

/-- Young's L¹ estimate in the measure and coordinate conventions of the
physical measurements. -/
theorem smooth_mass (K f : ℂ→ℂ) (mk : Measurable K) (mf : Measurable f) (ik : Integrable K) (fi : Integrable f) :
    MassBound (smooth K f) ((∫ z, ‖K z‖)*(∫ z, ‖f z‖)) := by
  let F := fun p : ℂ × ℂ => K p.2*f (p.1-p.2)
  have H := integrated_fibers F ((mk.comp measurable_snd).mul (mf.comp (measurable_fst.sub measurable_snd)))
    (fun t => ‖K t‖*(∫ z, ‖f z‖)) (ik.norm.mul_const _)
    (fun t => (fi.comp_sub_right t).const_mul (K t)) (fun t => by
      simp only [F,norm_mul,integral_const_mul,integral_sub_right_eq_self (fun z => ‖f z‖) t,le_refl])
  change MassBound (fun z => ∫ t, F (z,t)) _
  simpa only [integral_mul_const] using H

theorem smooth_exists (K f : ℂ→ℂ) {B : ℝ} (mk : Measurable K) (mf : Measurable f) (ik : Integrable K)
    (bd : ∀ x, ‖f x‖≤B) (Z : ℂ) : Integrable fun t => K t*f (Z-t) := by
  apply (ik.norm.mul_const B).mono' (mk.mul (mf.comp (measurable_const.sub measurable_id))).aestronglyMeasurable
  exact Filter.Eventually.of_forall fun t => (norm_mul _ _).le.trans (mul_le_mul_of_nonneg_left (bd _) (norm_nonneg _))

theorem field_measurable {k : ℕ} {s : ℝ} (hs : 0<s) (v : Cell k→ℝ) : Measurable (field s v) := by
  rw [funext (field_expansion hs v)]
  exact Finset.measurable_sum _ (fun C _ => measurable_const.indicator (measurable_patch s C))

theorem field_bound {k : ℕ} (s : ℝ) (v : Cell k→ℝ) (z : ℂ) : |field s v z|≤∑ C, |v C| := by
  unfold field latticeValue
  split
  · exact Finset.single_le_sum (s:=Finset.univ) (fun C _ => abs_nonneg (v C)) (Finset.mem_univ _)
  · simp [Finset.sum_nonneg (fun C _ => abs_nonneg (v C))]

/-- Whole-plane commutation for the actual step coefficient. The only
kernel cost is its first absolute spatial moment. -/
theorem mesh_commutator {m : ℕ} {s : ℝ} (hs : 0<s) (v : Cell (m+1)→ℝ)
    (K f : ℂ→ℂ) (mk : Measurable K) (mf : Measurable f) (ik : Integrable K)
    (moment : Integrable fun t => ‖K t‖*‖t‖) (unit : ∀ z, ‖f z‖≤1) :
    MassBound (fun Z => smooth K (fun x => (field s v x:ℂ)*f x) Z - (field s v Z:ℂ)*smooth K f Z)
      ((∫ t, ‖K t‖*‖t‖)*(s*∑ e : Face m, |(ends 0 v e).1-(ends 0 v e).2|)) := by
  let β := field s v
  let T := s*∑ e : Face m, |(ends 0 v e).1-(ends 0 v e).2|
  let F := fun p : ℂ × ℂ => K p.2*((β (p.1-p.2)-β p.1:ℝ):ℂ)*f (p.1-p.2)
  have mb := field_measurable hs v
  have mbc := Complex.continuous_ofReal.measurable.comp mb
  have mF : Measurable F := (mk.comp measurable_snd |>.mul
    (Complex.continuous_ofReal.measurable.comp ((mb.comp (measurable_fst.sub measurable_snd)).sub (mb.comp measurable_fst)))).mul
    (mf.comp (measurable_fst.sub measurable_snd))
  have maj (z t : ℂ) : ‖F (z,t)‖≤‖K t‖*|β (z-t)-β z| := by
    simp only [F,norm_mul,Complex.norm_real,Real.norm_eq_abs]
    exact mul_le_of_le_one_right (by positivity) (unit _)
  have ib := integrable_field hs v
  have integ (t : ℂ) := (((ib.comp_sub_right t).sub ib).abs).const_mul ‖K t‖
  have slices (t : ℂ) : Integrable (fun z => F (z,t)) :=
    (integ t).mono' ((mF.comp (measurable_id.prodMk measurable_const)).aestronglyMeasurable) (Filter.Eventually.of_forall fun z => maj z t)
  have bd (t : ℂ) : (∫ z, ‖F (z,t)‖)≤(‖K t‖*‖t‖)*T := by
    have H := integral_mono (slices t).norm (integ t) (fun z => maj z t)
    change _ ≤ ∫ z, ‖K t‖*|β (z-t)-β z| at H
    have h := field_translation hs v (-t)
    simp only [←sub_eq_add_neg,norm_neg] at h
    rw [integral_const_mul] at H
    exact H.trans ((mul_le_mul_of_nonneg_left h (norm_nonneg _)).trans_eq (by dsimp [T]; ring))
  have H := integrated_fibers F mF _ (moment.mul_const T) slices bd
  rw [integral_mul_const] at H
  have eq (Z : ℂ) : smooth K (fun x => (β x:ℂ)*f x) Z-(β Z:ℂ)*smooth K f Z = ∫ t, F (Z,t) := by
    have b (x : ℂ) : ‖(β x:ℂ)*f x‖≤∑ C, |v C| := by
      rw [norm_mul,Complex.norm_real,Real.norm_eq_abs]
      exact (mul_le_of_le_one_right (abs_nonneg _) (unit x)).trans (field_bound _ _ _)
    unfold smooth
    rw [←integral_const_mul]
    refine (integral_sub (smooth_exists K (fun x => (β x:ℂ)*f x) mk (mbc.mul mf) ik b Z) ((smooth_exists K f mk mf ik unit Z).const_mul (β Z:ℂ))).symm.trans ?_
    apply integral_congr_ae
    exact Filter.Eventually.of_forall fun t => by dsimp [F]; push_cast; ring
  change MassBound (fun Z => smooth K (fun x => (β x:ℂ)*f x) Z - (β Z:ℂ)*smooth K f Z) _
  rw [funext eq]; exact H

end PackingPhaseIII
