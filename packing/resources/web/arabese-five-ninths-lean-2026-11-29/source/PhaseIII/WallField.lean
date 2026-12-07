module

public import PhaseIII.Forcing

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

noncomputable def wallField (L η : ℝ) (b : Bool) (Z : ℂ) :=
  exterior (-η) (frequencyL L) (kernel1 η) (coord b Z) (coord (!b) Z)

theorem coord_cont (b : Bool) : Continuous (coord b) := by cases b; exact Complex.continuous_im; exact Complex.continuous_re

theorem primitive_cont (a : ℝ) (k : ℝ→ℂ) (ck : Continuous k) : Continuous (primitiveKernel a k) :=
  continuous_iff_continuousAt.mpr fun x => (intervalIntegral.integral_hasDerivAt_right (ck.intervalIntegrable a x)
    ck.aestronglyMeasurable.stronglyMeasurableAtFilter ck.continuousAt).continuousAt

theorem window_cont (η : ℝ) : Continuous (wave 0 (kernel1 η)) := by
  let k := kernel1 η
  have ck := (kernel1_diff η).continuous
  have P := primitive_cont 0 k ck
  have e (y : ℝ) : wave 0 k y=primitiveKernel 0 k y-primitiveKernel 0 k (y-1) := by
    rw [window_eq]
    have H := intervalIntegral.integral_add_adjacent_intervals (ck.intervalIntegrable 0 (y-1) (μ:=volume)) (ck.intervalIntegrable (y-1) y)
    unfold primitiveKernel; linear_combination H
  rw [funext e]
  exact P.sub (P.comp (continuous_id.sub continuous_const))

theorem wall_cont (L η : ℝ) (b : Bool) : Continuous (wallField L η b) := by
  have pr := primitive_cont (-η) _ (kernel1_diff η).continuous
  exact ((continuous_const.sub (pr.comp (coord_cont b))).add
    (continuous_const.mul (pr.comp ((coord_cont b).sub continuous_const)))).mul ((window_cont η).comp (coord_cont (!b)))

theorem field_outside {k : ℕ} {σ : ℝ} (hs : 0<σ) (side : (k:ℝ)*σ=1) (v : Cell k→ℝ) {z : ℂ} (outside : z∉container 1) :
    field σ v z=0 := by
  rw [field_expansion hs]
  apply Finset.sum_eq_zero
  intro C _
  exact Set.indicator_of_notMem (fun hz => outside (cell_subset side hs.le C (patch_closed C hz))) _

theorem wall_product {L η σ : ℝ} {m : ℕ} (hs : 0<σ) (side : ((m+1:ℕ):ℝ)*σ=1) (hη : 0<η)
    (v : Cell (m+1)→ℝ) (b : Bool) :
    MassBound (fun Z => (field σ v Z:ℂ)*wallField L η b Z)
      (12*η*(σ*∑ e : Face m, |(ends 0 v e).1-(ends 0 v e).2|)) := by
  let β := field σ v
  let d := (2*η) • axisVector b
  let T := σ*∑ e : Face m, |(ends 0 v e).1-(ends 0 v e).2|
  let f := fun u (z : ℂ) => |β (z+u)-β z|
  have mag : ‖d‖=2*η := by cases b <;> simp [d,axisVector,norm_smul,abs_of_pos hη]
  have translate (z : ℂ) (w : ℝ) : coord b (z+w • axisVector b)=coord b z+w := by
    cases b <;> simp [coord,axisVector,Complex.real_smul]
  have contain (z : ℂ) (hz : z∈container 1) : 0≤coord b z ∧ coord b z≤1 := by
    cases b <;> simp only [coord] <;> first | exact ⟨hz.1,hz.2.1⟩ | exact hz.2.2
  have pair (z : ℂ) : ‖(β z:ℂ)*wallField L η b z‖≤3*(f d z+f (-d) z) := by
    have nn : 0≤f d z+f (-d) z := add_nonneg (abs_nonneg _) (abs_nonneg _)
    by_cases inside : z∈container 1
    · have c := contain z inside
      by_cases low : η≤coord b z
      · by_cases high : coord b z≤1-η
        · have zero := (exterior_traces hη (frequencyL L) (coord b z) (coord (!b) z)).1 low high
          simp [wallField,zero,nn]
        · have miss : z+d∉container 1 := by
            intro hit
            have q := (contain _ hit).2
            change coord b (z+(2*η) • axisVector b)≤1 at q
            rw [translate] at q; linarith [lt_of_not_ge high]
          have ee : f d z=|β z| := by simp [f,β,field_outside hs side v miss]
          rw [ee,norm_mul,Complex.norm_real,Real.norm_eq_abs]
          change |β z| * ‖exterior (-η) _ _ _ _‖ ≤ 3*(|β z|+|β (z+-d)-β z|)
          linarith [mul_le_mul_of_nonneg_left (exterior_norm hη (frequencyL_imag L) (coord b z) (coord (!b) z)) (abs_nonneg (β z)),abs_nonneg (β (z+-d)-β z)]
      · have miss : z+-d∉container 1 := by
          intro hit
          have q := (contain _ hit).1
          rw [show -d=(-(2*η)) • axisVector b by simp [d],translate] at q
          linarith [lt_of_not_ge low]
        have ee : f (-d) z=|β z| := by simp [f,β,field_outside hs side v miss]
        rw [ee,norm_mul,Complex.norm_real,Real.norm_eq_abs]
        change |β z| * ‖exterior (-η) _ _ _ _‖ ≤ 3*(|β (z+d)-β z|+|β z|)
        linarith [mul_le_mul_of_nonneg_left (exterior_norm hη (frequencyL_imag L) (coord b z) (coord (!b) z)) (abs_nonneg (β z)),abs_nonneg (β (z+d)-β z)]
    · have h := field_outside hs side v inside
      simp [β,h,nn]
  have ib := integrable_field hs v
  have fi (u : ℂ) : Integrable (f u) := ((ib.comp_add_right u).sub ib).abs
  have dom := ((fi d).add (fi (-d))).const_mul (3:ℝ)
  have meas : AEStronglyMeasurable (fun Z => (field σ v Z:ℂ)*wallField L η b Z) volume := ((Complex.continuous_ofReal.measurable.comp (field_measurable hs v)).mul (wall_cont L η b).measurable).aestronglyMeasurable
  have inF := dom.mono' meas (Filter.Eventually.of_forall pair)
  refine ⟨inF,?_⟩
  have H := integral_mono inF.norm dom pair
  change _≤∫ z, 3*(f d z+f (-d) z) at H
  rw [integral_const_mul,integral_add (fi d) (fi (-d))] at H
  have one (u : ℂ) : (∫ z, f u z)≤‖u‖*T := (field_translation hs v u).trans_eq (by dsimp [T]; ring)
  have a := one d; have b' := one (-d); rw [norm_neg] at b'; rw [mag] at a b'
  change _≤12*η*T
  linarith

end PackingPhaseIII
