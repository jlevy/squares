module

public import PhaseIII.Tilt

@[expose] public section

open PackingAudit MeasureTheory Set Complex
open scoped BigOperators

namespace PackingPhaseIII

theorem measurable_box (c : ℂ) (r : ℝ) : MeasurableSet (box c r) :=
  (measurableSet_Icc.prod measurableSet_Icc).preimage Complex.measurableEquivRealProd.measurable

theorem box_radius {z c : ℂ} {r : ℝ} (hz : z ∈ box c r) : ‖z-c‖≤2*r := by
  change (_ ≤ z.re ∧ z.re ≤ _) ∧ (_ ≤ z.im ∧ z.im ≤ _) at hz
  have hr : |(z-c).re|≤r := abs_le.mpr ⟨by simp; linarith [hz.1.1],by simp; linarith [hz.1.2]⟩
  have hi : |(z-c).im|≤r := abs_le.mpr ⟨by simp; linarith [hz.2.1],by simp; linarith [hz.2.2]⟩
  have h := norm_add_le (((z-c).re):ℂ) (((z-c).im:ℂ)*I)
  rw [Complex.re_add_im] at h
  simp only [norm_mul,Complex.norm_real,Real.norm_eq_abs,Complex.norm_I,mul_one] at h
  linarith

/-- The sum of the local angular-waste budgets across *all* tile centers
is bounded by the actual original packing waste, uniformly in L and N. -/
theorem total_local_void {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 0≤L) :
    (∑ i, volume.real (localVoid P (P.tile i).center)) ≤ 400*waste L n := by
  classical
  let V := container L \ ⋃ i, (P.tile i).inside
  let μ := volume.restrict V
  let B := fun i => box (P.tile i).center 4
  have bm (i) : MeasurableSet (B i) := measurable_box _ _
  have fin : volume V≠⊤ := (measure_mono (show V ⊆ container L from Set.diff_subset)).trans_lt
    (by rw [container_area]; finiteness) |>.ne
  letI : IsFiniteMeasure μ := isFiniteMeasure_restrict.mpr fin
  have area (i) : μ.real (B i) = volume.real (localVoid P (P.tile i).center) := by
    simp only [μ,measureReal_restrict_apply (bm i)]
    congr 1
    ext z; change (_ ∧ _ ∧ _) ↔ ((_ ∧ _) ∧ _); tauto
  let f := fun i => (B i).indicator (fun _ : ℂ => (1:ℝ))
  have integral (i) : (∫ z, f i z ∂μ) = μ.real (B i) := integral_indicator_one (bm i)
  have integ (i) : Integrable (f i) μ := (integrable_const (1:ℝ)).indicator (bm i)
  have pointwise (z : ℂ) : (∑ i, f i z) ≤ 400 := by
    let S := Finset.univ.filter (fun i => z ∈ B i)
    have count := local_count P z (r:=8) (by norm_num) S (by
      intro i hi
      have hb : z ∈ B i := (Finset.mem_filter.mp hi).2
      refine ⟨(P.tile i).center,inside_closed _ (center_inside _),?_⟩
      rw [norm_sub_rev]
      exact (box_radius hb).trans (by norm_num))
    norm_num at count
    simp only [f,Set.indicator_apply]
    rw [← Finset.sum_filter]
    simpa [S] using (show (S.card:ℝ) ≤ 400 by exact_mod_cast count)
  have ineq := integral_mono (integrable_finset_sum Finset.univ (fun i _ => integ i))
    (integrable_const (400:ℝ)) pointwise
  rw [integral_finset_sum _ (fun i _ => integ i),integral_const,smul_eq_mul] at ineq
  simp_rw [integral,area] at ineq
  have mass : μ.real univ = waste L n := by simpa [μ,V,measureReal_def] using packing_area P hL
  rwa [mass,mul_comm (waste L n)] at ineq

end PackingPhaseIII
