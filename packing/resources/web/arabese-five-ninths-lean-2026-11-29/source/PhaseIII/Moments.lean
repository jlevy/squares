module

public import PhaseIII.Symbols

@[expose] public section

open Complex MeasureTheory
open scoped BigOperators

namespace PackingPhaseIII

noncomputable def frequency (p z : ℂ) := p.re*z.re+p.im*z.im
noncomputable def coeff (p : ℂ) := |p.re|+|p.im|

theorem frequency_bound (p z : ℂ) : |frequency p z| ≤ coeff p*‖z‖ := by
  calc |frequency p z| ≤ |p.re*z.re|+|p.im*z.im| := abs_add_le _ _
    _ ≤ coeff p*‖z‖ := by
      simp only [coeff, abs_mul, add_mul]
      exact add_le_add (mul_le_mul_of_nonneg_left (abs_re_le_norm _) (abs_nonneg _))
        (mul_le_mul_of_nonneg_left (abs_im_le_norm _) (abs_nonneg _))

private theorem frequency_sub (p a b : ℂ) : frequency p a-frequency p b = frequency p (a-b) := by
  unfold frequency; simp; ring

noncomputable def character (x : ℝ) : ℂ := cexp ((x:ℂ)*I)

theorem char_norm (x : ℝ) : ‖character x‖ = 1 := norm_exp_ofReal_mul_I x

theorem character_lipschitz (x y : ℝ) : ‖character x-character y‖ ≤ 2*|x-y| := by
  by_cases h : |x-y| ≤ 1
  · have he : character x-character y = (character (x-y)-1)*character y := by
      rw [sub_mul, one_mul]; congr 1
      unfold character; rw [← Complex.exp_add]; push_cast; ring_nf
    rw [he, norm_mul, char_norm, mul_one]
    have hn : ‖((x-y:ℝ):ℂ)*I‖=|x-y| := by rw [norm_mul, Complex.norm_I, mul_one, Complex.norm_real, Real.norm_eq_abs]
    simpa only [character, hn] using Complex.norm_exp_sub_one_le (x := ((x-y:ℝ):ℂ)*I) (hn.trans_le h)
  · have ht := norm_sub_le (character x) (character y)
    simp only [char_norm] at ht; linarith

/-- A projected first moment integrand. Choosing q=1 or q=I gives the two
components, retaining the full complex character in either case. -/
noncomputable def momentIntegrand (p q z : ℂ) :=
  ((frequency q z : ℝ):ℂ)*character (frequency p z)

theorem rotation_moment_error {d z : ℂ} (hz : ‖z‖ ≤ 1) (p q : ℂ) :
    ‖momentIntegrand p q (d*z)-momentIntegrand p q z‖ ≤
      coeff q*(1+2*coeff p)*‖d-1‖ := by
  let a := d*z
  have hda : ‖a-z‖ ≤ ‖d-1‖ := by
    rw [show a-z=(d-1)*z by dsimp [a]; ring, norm_mul]
    exact mul_le_of_le_one_right (norm_nonneg _) hz
  have hp : 0 ≤ coeff p := add_nonneg (abs_nonneg _) (abs_nonneg _)
  have hq : 0 ≤ coeff q := add_nonneg (abs_nonneg _) (abs_nonneg _)
  have dif (k : ℂ) (hk : 0 ≤ coeff k) : |frequency k a-frequency k z| ≤ coeff k*‖d-1‖ := by
    rw [frequency_sub]
    exact (frequency_bound k _).trans (mul_le_mul_of_nonneg_left hda hk)
  have harr := (character_lipschitz (frequency p a) (frequency p z)).trans
    (mul_le_mul_of_nonneg_left (dif p hp) (by norm_num : (0:ℝ) ≤ 2))
  have hqz := (frequency_bound q z).trans (mul_le_of_le_one_right hq hz)
  have ha : momentIntegrand p q a - momentIntegrand p q z =
      ((frequency q a-frequency q z:ℝ):ℂ)*character (frequency p a) +
      (frequency q z:ℂ)*(character (frequency p a)-character (frequency p z)) := by
    unfold momentIntegrand; push_cast; ring
  change ‖momentIntegrand p q a - momentIntegrand p q z‖ ≤ _
  rw [ha]
  refine (norm_add_le _ _).trans ?_
  simp only [norm_mul, char_norm, mul_one, Complex.norm_real, Real.norm_eq_abs]
  have h2 := mul_le_mul hqz harr (norm_nonneg _) hq
  nlinarith [dif q hq]

private theorem mom_cont (p q : ℂ) : Continuous (momentIntegrand p q) := by
  unfold momentIntegrand frequency character; fun_prop

noncomputable def centerTile (d : ℂ) (hd : ‖d‖=1) : PackingAudit.Tile := ⟨0,d,hd⟩
noncomputable def firstMoment (p q d : ℂ) (hd : ‖d‖=1) :=
  ∫ z in (centerTile d hd).closed, momentIntegrand p q z

/-- First-moment perturbation on the actual Lebesgue-measured rotated planar tile. -/
theorem first_moment_bound (p q d : ℂ) (hd : ‖d‖=1) :
    ‖firstMoment p q d hd-firstMoment p q 1 norm_one‖ ≤ coeff q*(1+2*coeff p)*‖d-1‖ := by
  let J := Set.Icc (-(1/2):ℝ) (1/2)
  let square := J ×ˢ J
  let F := fun (v : ℂ) (x : ℝ × ℝ) => momentIntegrand p q (v*((x.1:ℂ)+(x.2:ℂ)*I))
  have hf (v : ℂ) : Continuous (F v) := (mom_cont p q).comp (by fun_prop)
  have intg (v : ℂ) : IntegrableOn (F v) square :=
    (hf v).continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
  have pull (v : ℂ) (hv : ‖v‖=1) : firstMoment p q v hv = ∫ x in square, F v x := by
    rw [firstMoment, PackingAudit.actual_tile_integral _ _ (mom_cont p q)]
    change _ = ∫ z in square, F v z ∂((volume : Measure ℝ).prod volume)
    rw [setIntegral_prod _ (intg v)]
    simp only [intervalIntegral.integral_of_le (by norm_num : -(1/2:ℝ) ≤ 1/2),
      restrict_Ioc_eq_restrict_Icc, PackingAudit.Tile.point, centerTile, zero_add, J, F]
  rw [pull, pull, ← integral_sub (intg d) (intg 1)]
  have area : volume.real square = 1 := by
    change (((volume : Measure ℝ).prod volume) (J ×ˢ J)).toReal = 1
    rw [Measure.prod_prod]; norm_num [J,Real.volume_Icc]
  have hb : ∀ x ∈ square, ‖F d x-F 1 x‖ ≤ coeff q*(1+2*coeff p)*‖d-1‖ := by
    rintro ⟨x,y⟩ ⟨hx,hy⟩
    have xx : |x| ≤ 1/2 := abs_le.mpr hx
    have yy : |y| ≤ 1/2 := abs_le.mpr hy
    have zz := norm_le_abs_re_add_abs_im ((x:ℂ)+(y:ℂ)*I)
    simp at zz
    simpa [F] using rotation_moment_error (d := d) (z := (x:ℂ)+(y:ℂ)*I) (by linarith) p q
  simpa [area] using norm_setIntegral_le_of_norm_le_const (μ := volume) (s := square)
    (C := coeff q*(1+2*coeff p)*‖d-1‖) (f := fun x => F d x - F 1 x)
    ((isCompact_Icc.prod isCompact_Icc).measure_lt_top) hb

end PackingPhaseIII
