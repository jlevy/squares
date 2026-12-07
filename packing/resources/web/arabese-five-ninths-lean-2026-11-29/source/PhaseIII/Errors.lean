module

public import PhaseIII.Spread

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

/-- Actual global Lebesgue L1 bound, including integrability. -/
def MassBound (f : ℂ→ℂ) (a : ℝ) : Prop := Integrable f ∧ (∫ z, ‖f z‖)≤a

theorem MassBound.add {f g : ℂ→ℂ} {a b : ℝ} (hf : MassBound f a) (hg : MassBound g b) :
    MassBound (fun z => f z+g z) (a+b) := by
  refine ⟨hf.1.add hg.1,?_⟩
  have h := integral_mono (hf.1.add hg.1).norm (hf.1.norm.add hg.1.norm) (fun z => norm_add_le (f z) (g z))
  simp only [Pi.add_apply,integral_add hf.1.norm hg.1.norm] at h
  exact h.trans (add_le_add hf.2 hg.2)

theorem MassBound.neg {f : ℂ→ℂ} {a : ℝ} (hf : MassBound f a) : MassBound (fun z => -f z) a :=
  ⟨hf.1.neg,by simpa only [norm_neg] using hf.2⟩

theorem MassBound.scale {f : ℂ→ℂ} {a : ℝ} (hf : MassBound f a) (w : ℂ) :
    MassBound (fun z => w*f z) (‖w‖*a) := by
  refine ⟨hf.1.const_mul w,?_⟩
  simp only [norm_mul,integral_const_mul]
  exact mul_le_mul_of_nonneg_left hf.2 (norm_nonneg _)

theorem MassBound.sum {ι : Type*} [Fintype ι] {f : ι→ℂ→ℂ} {a : ι→ℝ} (hf : ∀ i, MassBound (f i) (a i)) :
    MassBound (fun z => ∑ i, f i z) (∑ i, a i) := by
  refine ⟨integrable_finset_sum _ (fun i _ => (hf i).1),?_⟩
  have h := integral_mono_of_nonneg (Filter.Eventually.of_forall (fun z => norm_nonneg _))
    (integrable_finset_sum _ (fun i _ => (hf i).1.norm)) (Filter.Eventually.of_forall (fun z => norm_sum_le Finset.univ (fun i => f i z)))
  rw [integral_finset_sum _ (fun i _ => (hf i).1.norm)] at h
  exact h.trans (Finset.sum_le_sum (fun i _ => (hf i).2))

theorem MassBound.weaken {f : ℂ→ℂ} {a b : ℝ} (hf : MassBound f a) (ab : a≤b) : MassBound f b :=
  ⟨hf.1,hf.2.trans ab⟩

theorem MassBound.translated (f : ℂ→ℂ) (fi : Integrable f) (x : ℂ) :
    MassBound (fun z => f (z-x)) (∫ z, ‖f z‖) :=
  ⟨fi.comp_sub_right x,(integral_sub_right_eq_self (fun z => ‖f z‖) x).le⟩

theorem MassBound.comparison {f g : ℂ→ℂ} {a b : ℝ} (hf : MassBound f a) (hg : MassBound g b)
    (eq : ∀ z, f z=g z) : (∫ z, ‖f z‖)≤min a b := le_min hf.2 (by simpa only [funext eq] using hg.2)

/-- Replace the coefficient of a translate and move the resulting point
mass to actual tile area in the same estimate. -/
theorem replace_point {L : ℝ} (hL : 0<L) (q : Tile) (f : ℂ→ℂ) (cf : Continuous f) (fi : Integrable f)
    {D : ℝ} (D0 : 0≤D) (translation : ∀ v, (∫ z : ℂ, ‖f (z+v)-f z‖)≤‖v‖*D) (a b : ℂ) :
    MassBound (fun Z => a*f (Z-q.center/(L:ℂ))-b*tileAverage L q f Z)
      (‖a-b‖*(∫ z, ‖f z‖)+‖b‖*(D/L)) := by
  let x := q.center/(L:ℂ)
  have diff : MassBound (fun Z => f (Z-x)-tileAverage L q f Z) (D/L) :=
    ⟨(fi.comp_sub_right x).sub (tileAverage_norm L q f cf fi).1,point_to_tile hL q f cf fi D0 translation⟩
  have H := ((MassBound.translated f fi x).scale (a-b)).add (diff.scale b)
  convert H using 2 <;> dsimp [x] <;> ring

end PackingPhaseIII
