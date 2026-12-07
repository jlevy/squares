module

public import SquarePacking.Geometry.RegularizedSlope
import Mathlib.Analysis.Calculus.LocalExtr.Basic
import Mathlib.MeasureTheory.Group.Integral
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Variation of the regularized orientation fields

Differentiating the fixed convolution gives a kernel of integral zero in
every direction. Subtracting a single nearby tile value then bounds the
derivative by the local uncovered area, also at points between tiles.
-/

@[expose] public section
noncomputable section

open Set Filter MeasureTheory
open scoped ContDiff ENNReal Topology

namespace SquarePacking

private theorem continuous_kernelDerivative : Continuous (fderiv ℝ orientationKernel) :=
  contDiff_orientationKernel.continuous_fderiv (by simp)

private theorem fderiv_convolution_apply (u : Point → ℝ) (hu : LocallyIntegrable u volume)
    (p v : Point) :
    fderiv ℝ (convolution u orientationKernel (ContinuousLinearMap.mul ℝ ℝ) volume) p v =
      ∫ x, fderiv ℝ orientationKernel (p - x) v * u x := by
  let : (volume : Measure Point).IsAddLeftInvariant := by
    rw [Measure.volume_eq_prod]
    infer_instance
  have hd := HasCompactSupport.hasFDerivAt_convolution_right (ContinuousLinearMap.mul ℝ ℝ)
    hasCompactSupport_orientationKernel hu (contDiff_orientationKernel.of_le (by simp)) p
  rw [hd.fderiv, convolution_precompR_apply _ hu (hasCompactSupport_orientationKernel.fderiv ℝ)
    continuous_kernelDerivative p v]
  apply integral_congr_ae
  exact Eventually.of_forall fun _ => mul_comm _ _

/-- Each directional derivative of the translated unit-mass kernel has zero integral. -/
theorem integral_orientationKernel_fderiv_sub (p v : Point) :
    ∫ x, fderiv ℝ orientationKernel (p - x) v = 0 := by
  have hconst : convolution (fun _ : Point => (1 : ℝ)) orientationKernel
      (ContinuousLinearMap.mul ℝ ℝ) volume = fun _ => 1 := by
    funext y
    change (∫ x, 1 * orientationKernel (y - x)) = 1
    simpa only [one_mul] using integral_orientationKernel_sub y
  have h := fderiv_convolution_apply (fun _ => 1) (locallyIntegrable_const 1) p v
  rw [hconst] at h
  simpa using h.symm

private theorem support_directional_kernel (p v : Point) :
    Function.support (fun x => fderiv ℝ orientationKernel (p - x) v) ⊆ disk p 3 := by
  intro x hx
  apply support_orientationKernel_sub p
  intro hz
  change orientationKernel (p - x) = 0 at hz
  have hmin : IsLocalMin orientationKernel (p - x) :=
    Eventually.of_forall fun y => hz.le.trans (orientationKernel_nonneg y)
  exact hx (congrArg (fun L : Point →L[ℝ] ℝ => L v) hmin.fderiv_eq_zero)

private theorem integrable_shifted_kernelDerivative (p : Point) :
    Integrable (fun x => ‖fderiv ℝ orientationKernel (p - x)‖) := by
  rw [Measure.volume_eq_prod]
  exact ((continuous_kernelDerivative.integrable_of_hasCompactSupport
    (hasCompactSupport_orientationKernel.fderiv ℝ)
    (μ := (volume : Measure ℝ).prod volume)).norm.comp_sub_left p)

private theorem norm_fderiv_averagedTileField_le {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    (weight : ι → ℝ) {B : ℝ} (hB : 0 ≤ B) (hb : ∀ i, |weight i| ≤ B) (p : Point)
    {e : ℝ} (he : 0 ≤ e)
    (hosc : ∀ i k, (disk p 4 ∩ (tile i).closedTile).Nonempty →
      (disk p 4 ∩ (tile k).closedTile).Nonempty → |weight i - weight k| ≤ e)
    {M : ℝ} (hM : 0 ≤ M) (hm : ∀ x, ‖fderiv ℝ orientationKernel x‖ ≤ M) :
    ‖fderiv ℝ (averagedTileField tile weight) p‖ ≤
      (∫ x, ‖fderiv ℝ orientationKernel x‖) * e +
      M * B * (localWaste (⋃ i, (tile i).closedTile)ᶜ 10 p).toReal := by
  obtain ⟨r, hr, hnear⟩ : ∃ r : ℝ, |r| ≤ B ∧
      ∀ i, (disk p 4 ∩ (tile i).closedTile).Nonempty → |weight i - r| ≤ e := by
    by_cases h : ∃ k, (disk p 4 ∩ (tile k).closedTile).Nonempty
    · obtain ⟨k, hk⟩ := h
      exact ⟨weight k, hb k, fun i hi => hosc i k hi hk⟩
    · exact ⟨0, by simpa using hB, fun i hi => (h ⟨i, hi⟩).elim⟩
  apply ContinuousLinearMap.opNorm_le_of_unit_norm (by positivity)
  intro v hv
  let κ (x : Point) := fderiv ℝ orientationKernel (p - x) v
  let raw := tileField tile weight
  have hmajor (x : Point) : |κ x| ≤ ‖fderiv ℝ orientationKernel (p - x)‖ := by
    simpa only [κ, hv, mul_one, Real.norm_eq_abs] using
      (fderiv ℝ orientationKernel (p - x)).le_opNorm v
  have hκcont : Continuous κ :=
    (continuous_kernelDerivative.comp (continuous_const.sub continuous_id)).clm_apply
      continuous_const
  have hshift := integrable_shifted_kernelDerivative p
  have hκ : Integrable κ := hshift.mono' hκcont.aestronglyMeasurable (Eventually.of_forall hmajor)
  have hL₁ : (∫ x, |κ x|) ≤ ∫ x, ‖fderiv ℝ orientationKernel x‖ := by
    refine (integral_mono hκ.abs hshift hmajor).trans_eq ?_
    rw [Measure.volume_eq_prod]
    exact integral_sub_left_eq_self (fun x => ‖fderiv ℝ orientationKernel x‖) _ p
  have hraw := hκ.mul_bdd (measurable_tileField tile hd weight).aestronglyMeasurable
    (Eventually.of_forall (abs_tileField_le tile hd weight hB hb))
  have hc : (∫ x, κ x * (raw x - r)) = ∫ x, κ x * raw x := by
    simp_rw [mul_sub]
    rw [integral_sub hraw (hκ.mul_const r), integral_mul_const,
      show (∫ x, κ x) = 0 from integral_orientationKernel_fderiv_sub p v, zero_mul, sub_zero]
  have hdir := fderiv_convolution_apply raw (locallyIntegrable_tileField tile hd weight hB hb) p v
  change fderiv ℝ (averagedTileField tile weight) p v = ∫ x, κ x * raw x at hdir
  rw [Real.norm_eq_abs, hdir, ← hc]
  refine (tileField_test_error_le tile hd weight hB hb p hκ (support_directional_kernel p v)
    hM (fun x => (hmajor x).trans (hm _)) he hnear).trans ?_
  gcongr

universe u

/-- The sum of the two differential operator norms is controlled at every
point of the plane by a universal constant times the radius-ten local waste. -/
theorem exists_orientation_fderiv_bound :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) →
      ∀ p : Point, ‖fderiv ℝ (averagedInclination tile) p‖ + ‖fderiv ℝ (averagedSlope tile) p‖ ≤
        C * (localWaste (⋃ i, (tile i).closedTile)ᶜ 10 p).toReal := by
  obtain ⟨K, hK, hgeom⟩ := exists_orientationDist_le_localWaste.{u}
  obtain ⟨M, hm⟩ := (hasCompactSupport_orientationKernel.fderiv ℝ).exists_bound_of_continuous
    continuous_kernelDerivative
  have hM : 0 ≤ M := (norm_nonneg _).trans (hm 0)
  let A := ∫ x, ‖fderiv ℝ orientationKernel x‖
  have hA : 0 ≤ A := integral_nonneg fun _ => norm_nonneg _
  let C := A * (5 * K) + M * (Real.pi / 4 + 1)
  have hC : 0 ≤ C := by dsimp [C]; positivity
  refine ⟨C + 1, by linarith, ?_⟩
  intro ι tile hd p
  let w := (localWaste (⋃ i, (tile i).closedTile)ᶜ 10 p).toReal
  have hw : 0 ≤ w := ENNReal.toReal_nonneg
  have hg := norm_fderiv_averagedTileField_le tile hd (fun i => (tile i).inclination)
    (by positivity) (fun i => (tile i).abs_inclination_le) p (mul_nonneg hK.le hw)
    (fun i k hi hk => (abs_inclination_sub_le _ _).trans (hgeom ι tile hd p i k hi hk)) hM hm
  have hf := norm_fderiv_averagedTileField_le tile hd (fun i => signedSlope (orientation
    (tile i).angle)) zero_le_one (fun _ => abs_signedSlope_le_one _) p
    (show 0 ≤ 4 * (K * w) by positivity) (fun i k hi hk => (abs_signedSlope_sub_le _ _).trans
      (mul_le_mul_of_nonneg_left (hgeom ι tile hd p i k hi hk) (by norm_num))) hM hm
  calc
    _ ≤ (A * (K * w) + M * (Real.pi / 4) * w) + (A * (4 * (K * w)) + M * 1 * w) :=
      add_le_add hg hf
    _ = C * w := by dsimp only [C]; ring
    _ ≤ (C + 1) * w := by gcongr; linarith

/-- The two Cartesian partial derivatives, identified with a Euclidean vector. -/
def physicalGradient (h : Point → ℝ) (p : Point) : ℂ :=
  Complex.equivRealProdCLM.symm (fderiv ℝ h p (1, 0), fderiv ℝ h p (0, 1))

theorem continuous_physicalGradient {h : Point → ℝ} (hh : ContDiff ℝ 1 h) :
    Continuous (physicalGradient h) := by
  have hd := hh.continuous_fderiv one_ne_zero
  exact Complex.equivRealProdCLM.symm.continuous.comp
    ((hd.clm_apply continuous_const).prodMk (hd.clm_apply continuous_const))

private theorem norm_physicalGradient_le (h : Point → ℝ) (p : Point) :
    ‖physicalGradient h p‖ ≤ 2 * ‖fderiv ℝ h p‖ := by
  have hv (v : Point) (hv : ‖v‖ = 1) : |fderiv ℝ h p v| ≤ ‖fderiv ℝ h p‖ := by
    simpa only [hv, mul_one, Real.norm_eq_abs] using (fderiv ℝ h p).le_opNorm v
  apply (Complex.norm_le_abs_re_add_abs_im _).trans
  change |fderiv ℝ h p (1, 0)| + |fderiv ℝ h p (0, 1)| ≤ 2 * ‖fderiv ℝ h p‖
  linarith [hv (1, 0) (by simp [Prod.norm_def]), hv (0, 1) (by simp [Prod.norm_def])]

/-- The pointwise gradient inequality of §2, with Euclidean lengths. -/
theorem exists_orientationGradient_bound :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) →
      ∀ p : Point, ‖physicalGradient (averagedInclination tile) p‖ +
        ‖physicalGradient (averagedSlope tile) p‖ ≤
        C * (localWaste (⋃ i, (tile i).closedTile)ᶜ 10 p).toReal := by
  obtain ⟨C, hC, h⟩ := exists_orientation_fderiv_bound.{u}
  refine ⟨2 * C, by positivity, ?_⟩
  intro ι tile hd p
  linarith [norm_physicalGradient_le (averagedInclination tile) p,
    norm_physicalGradient_le (averagedSlope tile) p, h ι tile hd p]

/-- For a plane packing of finite total waste, both Euclidean gradient norms
are integrable and their integrals together cost at most a constant times that waste. -/
theorem exists_integral_orientationGradient_bound :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) →
      volume (⋃ i, (tile i).closedTile)ᶜ ≠ ⊤ →
      Integrable (fun p => ‖physicalGradient (averagedInclination tile) p‖) ∧
      Integrable (fun p => ‖physicalGradient (averagedSlope tile) p‖) ∧
      (∫ p, ‖physicalGradient (averagedInclination tile) p‖) +
        (∫ p, ‖physicalGradient (averagedSlope tile) p‖) ≤
        C * (volume (⋃ i, (tile i).closedTile)ᶜ).toReal := by
  obtain ⟨K, hK, hpoint⟩ := exists_orientationGradient_bound.{u}
  refine ⟨K * ((diskArea 10).toReal + 1), by positivity, ?_⟩
  intro ι tile hd hfin
  let U := (⋃ i, (tile i).closedTile)ᶜ
  let w (p : Point) := (localWaste U 10 p).toReal
  let g (p : Point) := ‖physicalGradient (averagedInclination tile) p‖
  let f (p : Point) := ‖physicalGradient (averagedSlope tile) p‖
  have hsum (p : Point) : g p + f p ≤ K * w p := hpoint ι tile hd p
  have hm := (measurable_localWaste U 10).aemeasurable (μ := volume)
  have hw : Integrable w := integrable_toReal_of_lintegral_ne_top hm (by
    rw [lintegral_localWaste]; exact ENNReal.mul_ne_top (diskArea_ne_top _) hfin)
  have hgcont : Continuous g :=
    (continuous_physicalGradient ((contDiff_averagedInclination tile hd).of_le (by simp))).norm
  have hfcont : Continuous f :=
    (continuous_physicalGradient ((contDiff_averagedSlope tile hd).of_le (by simp))).norm
  have hg : Integrable g := (hw.const_mul K).mono' hgcont.aestronglyMeasurable
    (Eventually.of_forall fun p => by
      rw [Real.norm_of_nonneg (show 0 ≤ g p from norm_nonneg _)]
      exact (le_add_of_nonneg_right (norm_nonneg _)).trans (hsum p))
  have hf : Integrable f := (hw.const_mul K).mono' hfcont.aestronglyMeasurable
    (Eventually.of_forall fun p => by
      rw [Real.norm_of_nonneg (show 0 ≤ f p from norm_nonneg _)]
      exact (le_add_of_nonneg_left (norm_nonneg _)).trans (hsum p))
  refine ⟨hg, hf, ?_⟩
  calc
    _ = ∫ p, g p + f p := (integral_add hg hf).symm
    _ ≤ ∫ p, K * w p := integral_mono (hg.add hf) (hw.const_mul K) hsum
    _ = K * ((diskArea 10).toReal * (volume U).toReal) := by
      rw [integral_const_mul, show ∫ p, w p = _ from integral_toReal hm
        (Eventually.of_forall fun p => (localWaste_ne_top U 10 p).lt_top),
        lintegral_localWaste, ENNReal.toReal_mul]
    _ ≤ _ := by
      rw [← mul_assoc]
      gcongr
      linarith

end SquarePacking
