module

public import PhaseIII.Oscillation
public import PhaseIII.Translation

@[expose] public section

open Set PackingAudit MeasureTheory Complex
open scoped BigOperators

namespace PackingPhaseIII

/-- Exact full-container measurement in macroscopic coordinates, with a
separable test function and independent axial frequencies. -/
noncomputable def boxWave (c d : ℂ) (k : ℝ→ℂ) (Z : ℂ) :=
  ∫ w in container 1, carrier c w.re*carrier d w.im*(k (Z.re-w.re)*k (Z.im-w.im))

theorem boxWave_eq (c d : ℂ) (k : ℝ→ℂ) (Z : ℂ) :
    boxWave c d k Z=wave c k Z.re*wave d k Z.im := by
  let J : Set ℝ := Icc 0 1
  have reg : container 1=Complex.measurableEquivRealProd ⁻¹' (J ×ˢ J) := by
    ext w; simp [container,J,Complex.measurableEquivRealProd_apply,and_assoc]; tauto
  let f := fun p : ℝ×ℝ => (carrier c p.1*k (Z.re-p.1))*(carrier d p.2*k (Z.im-p.2))
  have eq (w : ℂ) : carrier c w.re*carrier d w.im*(k (Z.re-w.re)*k (Z.im-w.im))=f (Complex.measurableEquivRealProd w) := by
    dsimp [f,Complex.measurableEquivRealProd_apply]; ring
  unfold boxWave
  simp_rw [eq,reg]
  rw [Complex.volume_preserving_equiv_real_prod.setIntegral_preimage_emb Complex.measurableEquivRealProd.measurableEmbedding]
  change (∫ x in J ×ˢ J, (carrier c x.1*k (Z.re-x.1))*(carrier d x.2*k (Z.im-x.2)) ∂(volume.prod volume))=_
  rw [setIntegral_prod_mul (fun x => carrier c x*k (Z.re-x)) (fun x => carrier d x*k (Z.im-x)) J J]
  simp only [wave,measured,intervalIntegral.integral_of_le (by norm_num : (0:ℝ)≤1),restrict_Ioc_eq_restrict_Icc,J]

private theorem tensor_norm (f g : ℝ→ℂ) :
    (∫ Z : ℂ, ‖f Z.re*g Z.im‖)=(∫ x, ‖f x‖)*(∫ y, ‖g y‖) := by
  let F := fun p : ℝ×ℝ => ‖f p.1‖*‖g p.2‖
  simp only [norm_mul]
  exact (Complex.volume_preserving_equiv_real_prod.integral_comp' F).trans (integral_prod_mul (μ:=volume) (ν:=volume) (fun x => ‖f x‖) (fun x => ‖g x‖))

/-- Integrated mixed-mode bound for the measured two-dimensional
container, using one oscillatory integration in each coordinate. -/
theorem diagonal_box (c : ℂ) (imag : c.re=0) (k d dd : ℝ→ℂ)
    (hk : ∀ x, HasDerivAt k (d x) x) (hd : ∀ x, HasDerivAt d (dd x) x) (cdd : Continuous dd)
    (ik : Integrable k) (id : Integrable d) (idd : Integrable dd) :
    ‖c‖^2*(∫ Z, ‖boxWave c c k Z‖) ≤ (2*(∫ x, ‖k x‖)+(∫ x, ‖d x‖))^2 := by
  have h := (container_wave_bounds c imag k d dd hk hd cdd ik id idd).1
  simp_rw [boxWave_eq,tensor_norm]
  rw [←sq,←mul_pow]
  exact pow_le_pow_left₀ (by positivity) h 2

/-- Twice integrating along one direction isolates the actual signed
wall flux in the remaining full-container measurement. -/
theorem axial_box (c : ℂ) (imag : c.re=0) (k d dd : ℝ→ℂ)
    (hk : ∀ x, HasDerivAt k (d x) x) (hd : ∀ x, HasDerivAt d (dd x) x) (cdd : Continuous dd)
    (ik : Integrable k) (id : Integrable d) (idd : Integrable dd) :
    ‖c‖*(∫ Z, ‖c*boxWave c 0 k Z-flux c k Z.re*wave 0 k Z.im‖) ≤
    (2*(∫ x, ‖d x‖)+(∫ x, ‖dd x‖))*(∫ x, ‖k x‖) := by
  have ck : Continuous k := continuous_iff_continuousAt.mpr fun x => (hk x).continuousAt
  have h := (container_wave_bounds c imag k d dd hk hd cdd ik id idd).2
  have g := (wave_l1 0 rfl k ck ik).2
  have eq (Z : ℂ) : c*boxWave c 0 k Z-flux c k Z.re*wave 0 k Z.im =
      (c*wave c k Z.re-flux c k Z.re)*wave 0 k Z.im := by rw [boxWave_eq]; ring
  simp_rw [eq]
  rw [tensor_norm (fun x => c*wave c k x-flux c k x) (wave 0 k),←mul_assoc]
  exact mul_le_mul h g (integral_nonneg (fun x => norm_nonneg _)) (by positivity)

/-- Cumulative kernel giving the exterior half-strip contribution. The
transverse window is constant along the line of differentiation. -/
noncomputable def primitiveKernel (a : ℝ) (k : ℝ→ℂ) (x : ℝ) := ∫ y in a..x, k y

noncomputable def exterior (a : ℝ) (c : ℂ) (k : ℝ→ℂ) (x y : ℝ) :=
  (1-primitiveKernel a k x+cexp c*primitiveKernel a k (x-1))*wave 0 k y

theorem exterior_derivative (a : ℝ) (c : ℂ) (k : ℝ→ℂ) (ck : Continuous k) (x y : ℝ) :
    HasDerivAt (fun z => exterior a c k z y) (flux c k x*wave 0 k y) x := by
  have prim (x : ℝ) : HasDerivAt (primitiveKernel a k) (k x) x :=
    intervalIntegral.integral_hasDerivAt_right (ck.intervalIntegrable _ _) ck.aestronglyMeasurable.stronglyMeasurableAtFilter ck.continuousAt
  have trans : HasDerivAt (fun z => primitiveKernel a k (z-1)) (k (x-1)) x := by
    simpa [Function.comp_def] using (prim (x-1)).scomp x ((hasDerivAt_id x).sub_const 1)
  have H := (((prim x).const_sub 1).add (trans.const_mul (cexp c))).mul_const (wave 0 k y)
  convert H using 1
  · funext z; rfl
  · unfold flux; ring

end PackingPhaseIII
