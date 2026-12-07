module

public import SquarePacking.Fourier.PhaseTranslation
public import SquarePacking.Transport.FlowDerivativeBounds
public import SquarePacking.Fourier.RigidityParameters
import Mathlib.Analysis.Real.Pi.Bounds

/-! # Spatial smoothing of the packing detector

The normalized density has a directional envelope and a pointwise cap.
Together with the rescaled rate and velocity estimates these give a
translation bound for each actual predicted phase. Averaging preserves
the center phase of every tile.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

universe u

/-- Weighted translation of either packing prediction on the macroscopic plane. -/
theorem exists_packing_phase_translation_of_completion (K : ℝ) (hK : 0 < K) :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℝ} (P : Packing ι a b)
      {κ : Type} (Q : P.PlaneCompletion κ)
      (T R : ℝ), 0 < P.waste → 0 ≤ T → 0 < R → 2 * (K * (R / P.waste)) ≤ 1 →
      let E := P.waste
      let tile := Q.tiles
      let r := K * (R / E)
      ∀ (d : TransportDirection) {s : ℝ} (F : TransverseFlow (d.velocity tile r) s)
        (e : Point) {h : ℝ}, |e.1| ≤ h → |e.2| ≤ h →
      let Z := F.scaledPackingPhase d tile r (E ^ 2)
      (∫⁻ p, ENNReal.ofReal (P.normalizedDensity T p) * ‖Z p - Z (p + e)‖ₑ) ≤
        ENNReal.ofReal (C * (T * R * h + T ^ 2 * h * (1 + R / E))) := by
  obtain ⟨A, hA, hfields⟩ := exists_rescaledFieldBounds.{u}
  obtain ⟨c, hc, hρG⟩ := exists_density_projection_bound_of_completion.{u}
  let C := 2 * Real.pi * (A ^ 2 * K / c + A + A ^ 2 * K)
  refine ⟨C, by dsimp [C]; positivity, ?_⟩
  intro ι _ a b P κ Q T R hE hT hR hsmall E tile r d s F e h hx hy Z
  let L := E ^ 2
  let G := rescaleField E L (averagedInclination tile)
  let f := rescaleField 1 L (transportSlope tile r)
  let H := rescaleField L L (transportSecant tile r)
  let v (p : Point) := d.velocity tile r (L • p)
  let g := rescaleField L L (d.secantRate tile r)
  let ρ (p : Point) := ENNReal.ofReal (P.normalizedDensity T (d.physical p))
  let β (y : ℝ) := ENNReal.ofReal (T / c * d.sectionSup G y)
  let m (y : ℝ) := ENNReal.ofReal (d.sectionSup f y)
  have hL : 0 < L := sq_pos_of_pos hE
  have hr : 0 < r := mul_pos hK (div_pos hR hE)
  have h₀ : 0 ≤ h := (abs_nonneg _).trans hx
  have he := Q.uncovered
  have hd := Q.disjoint
  have hR' : K * R / E = r := mul_div_assoc ..
  have fields : RescaledFieldBounds A E (K * R) G f H := by
    have hh := hfields _ tile hd _ (isCompact_Icc.prod isCompact_Icc) Q.tilted
      E (K * R) hE (mul_pos hK hR) (hR' ▸ hsmall) he
    simpa only [hR'] using hh
  obtain ⟨k₁, k₂⟩ := hasCompactSupport_orientationFields tile hd
    (isCompact_Icc.prod isCompact_Icc) Q.tilted
  have c₁ : ContDiff ℝ 1 G := contDiff_rescaleField _ _
    ((contDiff_averagedInclination tile hd).of_le (by simp))
  have c₂ : ContDiff ℝ 1 f := contDiff_rescaleField _ _ ((contDiff_transportSlope tile hd _).of_le
    (by simp))
  have c₃ : ContDiff ℝ 1 H := contDiff_rescaleField _ _ ((contDiff_transportSecant tile hd hr
    (by linarith [Real.pi_gt_three])).of_le (by simp))
  have kG : HasCompactSupport G := hasCompactSupport_rescaleField _ hL k₁
  have kf : HasCompactSupport f := hasCompactSupport_rescaleField _ hL
    (k₂.comp_left (smoothSaturation_zero r))
  have kH : HasCompactSupport H := hasCompactSupport_rescaleField _ hL
    (k₁.comp_left (g := fun x : ℝ => 2 * ((Real.cos (smoothSaturation r x))⁻¹ - 1)) (by simp))
  have hg : g = fun p : Point => -(H (d.physical p)) / 2 := by
    funext p
    simp only [g, H, rescaleField, TransportDirection.secantRate, map_smul]
    ring
  have cg : ContDiff ℝ 1 g :=
    hg ▸ (c₃.comp d.physical.toContinuousLinearEquiv.contDiff).neg.div_const 2
  have cv : ContDiff ℝ 1 v :=
    ((d.contDiff_velocity tile hd r).comp (contDiff_id.const_smul L)).of_le (by simp)
  have hbG := d.sectionSup_properties c₁.continuous kG
  have hbf := d.sectionSup_properties c₂.continuous kf
  have hβ : Measurable β := (measurable_const.mul hbG.1).ennreal_ofReal
  have hm : Measurable m := hbf.1.ennreal_ofReal
  have htc := div_nonneg hT hc.le
  obtain ⟨iG, bG, iv, bv⟩ := fields.projection d
  have Iβ : (∫⁻ y, β y) ≤ ENNReal.ofReal (T / c * A) := by
    rw [← ofReal_integral_eq_lintegral_ofReal (iG.const_mul (T / c))
      (ae_of_all _ fun y => mul_nonneg htc (hbG.2.2 y)), integral_const_mul]
    exact ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_left bG htc)
  have Im : (∫⁻ y, m y) ≤ ENNReal.ofReal (A / E) := by
    rw [← ofReal_integral_eq_lintegral_ofReal iv (ae_of_all _ hbf.2.2)]
    exact ENNReal.ofReal_le_ofReal bv
  have hrate := d.section_rate_integrals c₃ kH (fun p => (fields.secant_cap p).1)
  have IV : (∫⁻ p, ENNReal.ofReal |transverseDerivative g p|) ≤ ENNReal.ofReal (A * (K * R)) := by
    rw [hg]
    exact hrate.2.trans (ENNReal.ofReal_le_ofReal fields.secant_variation)
  have Ig : (∫⁻ p, ENNReal.ofReal |g p|) ≤ ENNReal.ofReal A := by
    rw [hg]
    exact hrate.1.trans (ENNReal.ofReal_le_ofReal fields.secant_mass)
  have hcap (p : Point) : ρ p ≤ ENNReal.ofReal (T ^ 2) :=
    ENNReal.ofReal_le_ofReal (P.normalizedDensity_bounds hE T _).2
  have hrow (p : Point) : ρ p ≤ β p.2 := by
    have h' := hρG ι P Q hE hT d (d.physical p)
    simp only [d.physical.symm_apply_apply] at h'
    apply ENNReal.ofReal_le_ofReal
    rw [div_mul_eq_mul_div, le_div_iff₀ hc, mul_comm _ c]
    exact h'
  have hvel (p : Point) : ENNReal.ofReal |v p| ≤ m p.2 := by
    apply ENNReal.ofReal_le_ofReal
    have h' := hbf.2.1 p
    cases d <;> simpa [v, f, rescaleField, TransportDirection.physical, Prod.smul_swap] using h'
  let e' := d.physical.symm e
  have he' : |e'.1| ≤ h ∧ |e'.2| ≤ h := by cases d <;> first | exact ⟨hx, hy⟩ | exact ⟨hy, hx⟩
  have hZ (p : Point) : Z (d.physical p) = gridPhase ((F.rescaled hL).predictedLift g p) := by
    rw [F.predictedLift_rescaled hL]
    simp [Z, TransverseFlow.scaledPackingPhase, TransportDirection.scaledSection, L, map_smul]
  rw [← d.lintegral_physical (fun p =>
    ENNReal.ofReal (P.normalizedDensity T p) * ‖Z p - Z (p + e)‖ₑ)]
  have hdiff (p : Point) : ‖Z (d.physical p) - Z (d.physical p + e)‖ₑ =
      ‖gridPhase ((F.rescaled hL).predictedLift g (p + e')) -
        gridPhase ((F.rescaled hL).predictedLift g p)‖ₑ := by
    rw [show d.physical p + e = d.physical (p + e') by simp [e'], hZ, hZ,
      ← ofReal_norm, norm_sub_rev, ofReal_norm]
  simp_rw [hdiff]
  apply ((F.rescaled hL).weighted_phase_translation cv cg hβ hm hcap hrow hvel e').trans
  calc
    _ ≤ ENNReal.ofReal (2 * Real.pi) * (ENNReal.ofReal (T / c * A) *
          (ENNReal.ofReal h * ENNReal.ofReal (A * (K * R))) + ENNReal.ofReal (T ^ 2) *
          (ENNReal.ofReal h * (ENNReal.ofReal A + ENNReal.ofReal (A / E) *
            ENNReal.ofReal (A * (K * R))))) := by
      gcongr <;> first | exact he'.1 | exact he'.2
    _ ≤ _ := by
      repeat rw [← ENNReal.ofReal_mul (by positivity)]
      rw [← ENNReal.ofReal_add (by positivity) (by positivity)]
      repeat rw [← ENNReal.ofReal_mul (by positivity)]
      rw [← ENNReal.ofReal_add (by positivity) (by positivity),
        ← ENNReal.ofReal_mul (by positivity)]
      apply ENNReal.ofReal_le_ofReal
      let D := A ^ 2 * K / c + A + A ^ 2 * K
      have d₁ : A ^ 2 * K / c ≤ D := by dsimp [D]; linarith [show 0 ≤ A ^ 2 * K by positivity]
      have d₂ : A ≤ D := by dsimp [D]; linarith [show 0 ≤ A ^ 2 * K / c by positivity,
        show 0 ≤ A ^ 2 * K by positivity]
      have d₃ : A ^ 2 * K ≤ D := by dsimp [D]; linarith [show 0 ≤ A ^ 2 * K / c by positivity]
      calc
        _ = 2 * Real.pi * ((A ^ 2 * K / c) * (T * R * h) +
            T ^ 2 * h * (A + (A ^ 2 * K) * (R / E))) := by ring
        _ ≤ 2 * Real.pi * (D * (T * R * h) + T ^ 2 * h * (D + D * (R / E))) := by gcongr
        _ = _ := by dsimp only [C, D]; ring

theorem exists_packing_phase_translation (K : ℝ) (hK : 0 < K) :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℕ} (P : Packing ι a b)
      (T R : ℝ), 0 < P.waste → 0 ≤ T → 0 < R → 2 * (K * (R / P.waste)) ≤ 1 →
      let E := P.waste
      let tile := P.gridCompletion
      let r := K * (R / E)
      ∀ (d : TransportDirection) {s : ℝ} (F : TransverseFlow (d.velocity tile r) s)
        (e : Point) {h : ℝ}, |e.1| ≤ h → |e.2| ≤ h →
      let Z := F.scaledPackingPhase d tile r (E ^ 2)
      (∫⁻ p, ENNReal.ofReal (P.normalizedDensity T p) * ‖Z p - Z (p + e)‖ₑ) ≤
        ENNReal.ofReal (C * (T * R * h + T ^ 2 * h * (1 + R / E))) := by
  obtain ⟨C, hC, h⟩ := exists_packing_phase_translation_of_completion.{u} K hK
  exact ⟨C, hC, fun ι _ a b P => h ι P P.integerCompletion⟩

/-- The common lower estimate for every spatial probability kernel with the given support. -/
def Packing.SmoothedDetectorLower {ι κ : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (tile : κ → UnitSquare) (C K T R : ℝ) : Prop :=
  let E := P.waste
  let r := K * (R / E)
  ∃ (s : TransportDirection → ℝ)
    (F : (d : TransportDirection) → TransverseFlow (d.velocity tile r) (s d)),
    (∀ d : TransportDirection, d.ExteriorSection tile (s d)) ∧
    let Z := fun p => ((F .horizontal).scaledPackingPhase .horizontal tile r (E ^ 2) p,
      (F .vertical).scaledPackingPhase .vertical tile r (E ^ 2) p)
    ∀ (M : ℕ) (Λ h : ℝ), 0 < M → 0 < Λ → T / E ≤ Λ → 0 ≤ h →
      ∀ (κ : Measure Point) [IsProbabilityMeasure κ],
      (∀ᵐ e ∂κ, |e.1| ≤ h ∧ |e.2| ≤ h) →
      ENNReal.ofReal (P.smallAngleEnergy (T / E) / E ^ 2) ≤
        (∫⁻ q, Fourier.smoothedPhaseDetector κ M Z q ∂P.cutoffPhaseMeasure Λ) +
        ENNReal.ofReal (C * detectorLowerError E T R M h)

theorem Packing.smoothedDetectorLower_of_translation {ι κ : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (Q : P.PlaneCompletion κ) {U A K T R : ℝ}
    (hU : 0 < U) (hA : 0 < A) (hK : 0 < K) (hE : 0 < P.waste) (hT : 0 ≤ T) (hR : 0 < R)
    (hsmall : 2 * (K * (R / P.waste)) ≤ 1)
    (lower : P.UnsmoothedDetectorLower Q.tiles U K T R)
    (trans : ∀ (d : TransportDirection) {s : ℝ}
      (F : TransverseFlow (d.velocity Q.tiles (K * (R / P.waste))) s)
      (e : Point) {h : ℝ}, |e.1| ≤ h → |e.2| ≤ h →
      let Z := F.scaledPackingPhase d Q.tiles (K * (R / P.waste)) (P.waste ^ 2)
      (∫⁻ p, ENNReal.ofReal (P.normalizedDensity T p) * ‖Z p - Z (p + e)‖ₑ) ≤
        ENNReal.ofReal (A * (T * R * h + T ^ 2 * h * (1 + R / P.waste)))) :
    P.SmoothedDetectorLower Q.tiles (U + 4 * A) K T R := by
  let E := P.waste
  let tile := Q.tiles
  let r := K * (R / E)
  let C := U + 4 * A
  obtain ⟨s, F, hext, hlower⟩ := lower
  have hr : 0 < r := mul_pos hK (div_pos hR hE)
  have hs : 2 * r < Real.pi / 2 := by linarith [Real.pi_gt_three]
  refine ⟨s, F, hext, ?_⟩
  intro Z M Λ h hM hΛ hTΛ hh κ _ hκ
  let φ (p : Point) := P.centerPhase (E ^ 2 • p)
  let ρ (p : Point) := ENNReal.ofReal (P.normalizedDensity T p)
  let b₀ := T / R + M * (R ^ 2 / E ^ 2 + T / E)
  let W := T * R * h + T ^ 2 * h * (1 + R / E)
  have hW : 0 ≤ W := by dsimp [W]; positivity
  have h₀ : 0 ≤ b₀ := by dsimp [b₀]; positivity
  have hm (d : TransportDirection) := (F d).measurable_scaledPackingPhase d tile
    Q.disjoint hr hs (E ^ 2)
  have hmZ : Measurable Z := (hm .horizontal).prodMk (hm .vertical)
  have hmφ : Measurable φ := P.measurable_centerPhase.comp
    (by fun_prop : Measurable (fun p : Point => E ^ 2 • p))
  have hmρ : Measurable ρ := (P.measurable_spreadDensity _).ennreal_ofReal
  have hcost : ∀ᵐ e ∂κ, (∫⁻ p, ρ p * (‖(Z p).1 - (Z (p + e)).1‖ₑ +
      ‖(Z p).2 - (Z (p + e)).2‖ₑ)) ≤ ENNReal.ofReal (2 * A * W) := by
    filter_upwards [hκ] with e he
    simp_rw [mul_add]
    rw [lintegral_add_left (f := fun p => ρ p * ‖(Z p).1 - (Z (p + e)).1‖ₑ)
      (hmρ.mul ((hmZ.fst.sub (hmZ.fst.comp (measurable_id.add_const e))).eNorm))]
    have hd (d : TransportDirection) := trans d (F d) e he.1 he.2
    apply (add_le_add (hd .horizontal) (hd .vertical)).trans
    rw [← ENNReal.ofReal_add (by positivity : 0 ≤ A * W) (by positivity)]
    exact ENNReal.ofReal_le_ofReal (le_of_eq (by ring))
  have hsm := Fourier.integral_detector_le_smoothed κ hM hmZ hmφ
    (fun _ => norm_gridPhase _) (fun _ => norm_gridPhase _)
    (fun _ => norm_gridPhase _) (fun _ => norm_gridPhase _) hmρ hcost
  have hd := (Fourier.measurable_phaseDetector M hmZ).ennreal_ofReal
  have hds := Fourier.measurable_smoothedPhaseDetector κ M hmZ
  have hν := lintegral_mono' (P.smallPhaseMeasure_le_cutoff hΛ hTΛ)
    (f := Fourier.smoothedPhaseDetector κ M Z) (fun _ => le_rfl)
  have hmain := hlower M hM
  rw [P.lintegral_smallPhaseMeasure T hd] at hmain
  rw [P.lintegral_smallPhaseMeasure T hds] at hν
  apply hmain.trans ((add_le_add_left hsm _).trans ?_)
  rw [add_assoc]
  apply add_le_add hν
  rw [← ENNReal.ofReal_mul (by positivity : 0 ≤ 2 * (M : ℝ)),
    ← ENNReal.ofReal_add (by positivity) (by positivity : 0 ≤ U * b₀)]
  apply ENNReal.ofReal_le_ofReal
  have hc₁ : 4 * A ≤ C := by dsimp [C]; linarith
  have hc₂ : U ≤ C := by dsimp [C]; linarith
  have hc : 0 ≤ C := hU.le.trans hc₂
  calc
    _ = (4 * A) * (M * W) + U * b₀ := by dsimp only [b₀]; ring
    _ ≤ C * (M * W) + C * b₀ := by gcongr
    _ ≤ C * detectorLowerError E T R M h := by
      rw [← mul_add]
      apply mul_le_mul_of_nonneg_left _ hc
      dsimp only [W, b₀, detectorLowerError]
      linarith only [div_nonneg hT hE.le]

/-- The detector lower estimate of §7 for every positive unit-mass spatial
kernel supported in the square of radius `h`. -/
theorem exists_smoothed_detector_lower :
    ∃ C K δ : ℝ, 0 < C ∧ 0 < K ∧ 0 < δ ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℕ}
      (P : Packing ι a b) (T R : ℝ), 0 < P.waste → 0 ≤ T → 0 < R → R / P.waste ≤ δ →
      T / P.waste ≤ slopeCutoffAngle →
      let E := P.waste
      let tile := P.gridCompletion
      let r := K * (R / E)
      ∃ (s : TransportDirection → ℝ)
        (F : (d : TransportDirection) → TransverseFlow (d.velocity tile r) (s d)),
        (∀ d : TransportDirection, d.ExteriorSection tile (s d)) ∧
        let Z := fun p => ((F .horizontal).scaledPackingPhase .horizontal tile r (E ^ 2) p,
          (F .vertical).scaledPackingPhase .vertical tile r (E ^ 2) p)
        ∀ (M : ℕ) (Λ h : ℝ), 0 < M → 0 < Λ → T / E ≤ Λ → 0 ≤ h →
          ∀ (κ : Measure Point) [IsProbabilityMeasure κ],
          (∀ᵐ e ∂κ, |e.1| ≤ h ∧ |e.2| ≤ h) →
          ENNReal.ofReal (P.smallAngleEnergy (T / E) / E ^ 2) ≤
            (∫⁻ q, Fourier.smoothedPhaseDetector κ M Z q ∂P.cutoffPhaseMeasure Λ) +
            ENNReal.ofReal (C * detectorLowerError E T R M h) := by
  obtain ⟨U, K, δ, hU, hK, hδ, lower⟩ := exists_unsmoothed_detector_lower.{u}
  obtain ⟨A, hA, trans⟩ := exists_packing_phase_translation.{u} K hK
  let C := U + 4 * A
  refine ⟨C, K, min δ (1 / (2 * K)), by dsimp [C]; positivity, hK,
    lt_min hδ (by positivity), ?_⟩
  intro ι _ a b P T R hE hT hR hδR hcut
  have h := (le_div_iff₀ (show 0 < 2 * K by positivity)).mp (hδR.trans (min_le_right ..))
  have hs : 2 * (K * (R / P.waste)) ≤ 1 := by linarith
  exact P.smoothedDetectorLower_of_translation P.integerCompletion hU hA hK hE hT hR hs
    (lower ι P T R hE hT hR (hδR.trans (min_le_left ..)) hcut) (trans ι P T R hE hT hR hs)

end SquarePacking
