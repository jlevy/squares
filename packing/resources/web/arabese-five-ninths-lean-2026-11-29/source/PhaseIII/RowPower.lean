module

public import PhaseIII.AxialDerivative

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators ComplexConjugate

namespace PackingPhaseIII

/-- Modulus propagation without partitioning a line at the mesh jumps.
The derivative of squared modulus sees no imaginary potential, even at
zeros of the complex field. -/
theorem row_power (u du : ℝ→ℂ) (k : ℝ→ℝ) {a x b B : ℝ} (ax : a≤x) (xb : x≤b)
    (der : ∀ t, HasDerivAt u (du t) t) (dc : Continuous du) (bd : ∀ t, ‖u t‖≤B)
    (start : ‖u a‖=1)
    (iR : IntervalIntegrable (fun t => ‖du t+(k t:ℂ)*I*u t‖) volume a b) :
    1-‖u x‖≤2*B*(∫ t in a..b, ‖du t+(k t:ℂ)*I*u t‖) := by
  let R := fun t => du t+(k t:ℂ)*I*u t
  let D := fun t => 2*((u t).re*(du t).re+(u t).im*(du t).im)
  have cu : Continuous u := continuous_iff_continuousAt.mpr (fun t => (der t).continuousAt)
  have cd : Continuous D := by dsimp [D]; fun_prop
  have de (t : ℝ) : HasDerivAt (fun s => ‖u s‖^2) (D t) t := by
    have re := Complex.reCLM.hasFDerivAt.comp_hasDerivAt t (der t)
    have im := Complex.imCLM.hasFDerivAt.comp_hasDerivAt t (der t)
    have H := (re.mul re).add (im.mul im)
    convert H using 1
    · funext z; simp [Complex.sq_norm,Complex.normSq_apply]
    · dsimp [D]; ring
  have orth (t : ℝ) : D t=2*(conj (u t)*R t).re := by simp [D,R,Complex.mul_re,Complex.mul_im]; ring
  have r0 (t : ℝ) : -D t≤2*B*‖R t‖ := by
    rw [orth]
    have H := Complex.abs_re_le_norm (conj (u t)*R t)
    rw [norm_mul,Complex.norm_conj] at H
    linarith [(neg_le_abs _).trans H,mul_le_mul_of_nonneg_right (bd t) (norm_nonneg (R t))]
  have sub : IntervalIntegrable (fun t => ‖R t‖) volume a x := iR.mono_set (by
    rw [uIcc_of_le ax,uIcc_of_le (ax.trans xb)]; exact Icc_subset_Icc le_rfl xb)
  have le := intervalIntegral.integral_mono_on (μ:=volume) ax (cd.neg.intervalIntegrable a x)
    (sub.const_mul (2*B)) fun t _ => r0 t
  have H := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => de t) (cd.intervalIntegrable a x)
  change (∫ t in a..x, -D t)≤∫ t in a..x, 2*B*‖R t‖ at le
  rw [intervalIntegral.integral_neg,H,start,one_pow,intervalIntegral.integral_const_mul] at le
  have full := intervalIntegral.integral_mono_interval (a:=a) (b:=x) le_rfl ax xb (Filter.Eventually.of_forall fun t => norm_nonneg (R t)) iR
  have B0 := (norm_nonneg _).trans (bd a)
  have cost := mul_le_mul_of_nonneg_left full (show 0≤2*B by linarith)
  change 1-‖u x‖≤2*B*∫ t in a..b, ‖R t‖
  by_cases ux : ‖u x‖≤1
  · nlinarith [mul_nonneg (norm_nonneg (u x)) (sub_nonneg.mpr ux)]
  · exact (sub_nonpos.mpr (le_of_not_ge ux)).trans (mul_nonneg (by linarith) (intervalIntegral.integral_nonneg (ax.trans xb) fun t _ => norm_nonneg _))

theorem row_endpoint (u du : ℝ→ℂ) (k : ℝ→ℝ) {a b B : ℝ} (ab : a≤b)
    (der : ∀ t, HasDerivAt u (du t) t) (dc : Continuous du) (bd : ∀ t, ‖u t‖≤B)
    (iR : IntervalIntegrable (fun t => ‖du t+(k t:ℂ)*I*u t‖) volume a b)
    (ik : IntervalIntegrable (fun t => |k t|) volume a b) :
    ‖u b-u a‖≤(∫ t in a..b, ‖du t+(k t:ℂ)*I*u t‖)+B*(∫ t in a..b, |k t|) := by
  let R := fun t => du t+(k t:ℂ)*I*u t
  have v (t : ℝ) : ‖du t‖≤‖R t‖+B*|k t| := by
    have H := norm_sub_le (R t) ((k t:ℂ)*I*u t)
    rw [show R t-(k t:ℂ)*I*u t=du t by dsimp [R]; ring,norm_mul,norm_mul,Complex.norm_real,
      Real.norm_eq_abs,Complex.norm_I,mul_one] at H
    linarith [mul_le_mul_of_nonneg_left (bd t) (abs_nonneg (k t))]
  rw [←intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => der t) (dc.intervalIntegrable a b)]
  have le := intervalIntegral.integral_mono_on (μ:=volume) ab (dc.norm.intervalIntegrable a b) (iR.add (ik.const_mul B)) (fun t _ => v t)
  change _ ≤ ∫ t in a..b, ‖R t‖+B*|k t| at le
  rw [intervalIntegral.integral_add iR (ik.const_mul B),intervalIntegral.integral_const_mul] at le
  exact (intervalIntegral.norm_integral_le_integral_norm ab).trans le

end PackingPhaseIII
