module

public import SquarePacking.Fourier.DetectorConcentration
import Mathlib.MeasureTheory.Group.Integral

/-! # Energy-weighted translation along the two coordinate directions

The transverse shift uses the density's line envelope and transverse
variation on each section. The own-direction shift uses the pointwise
density cap and the globally integrated derivative. The estimates apply
even when the field itself persists at infinity.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

variable {V : Type*} [NormedAddCommGroup V] [NormedSpace ℝ V] [CompleteSpace V]
  [MeasurableSpace V] [BorelSpace V]

/-- One-dimensional translation controlled by total variation, with no
integrability assumption on the undifferentiated function. -/
theorem lintegral_translation_le {u v : ℝ → V} (hd : ∀ x, HasDerivAt u (v x) x)
    (hv : Continuous v) (r : ℝ) :
    (∫⁻ x, ‖u (x + r) - u x‖ₑ) ≤ ENNReal.ofReal |r| * ∫⁻ x, ‖v x‖ₑ := by
  have h (x : ℝ) : (∫ s in 0..r, v (x + s)) = u (x + r) - u x := by
    simpa only [add_zero] using intervalIntegral.integral_eq_sub_of_hasDerivAt
      (a := 0) (b := r) (fun s _ => (hd (x + s)).comp_const_add x s)
      ((hv.comp (continuous_const.add continuous_id)).intervalIntegrable ..)
  calc
    _ ≤ ∫⁻ x, ∫⁻ s in uIoc 0 r, ‖v (x + s)‖ₑ := by
      apply lintegral_mono fun x => ?_
      rw [← h, ← ofReal_norm, intervalIntegral.norm_integral_eq_norm_integral_uIoc, ofReal_norm]
      exact eNorm_integral_le_lintegral_eNorm _
    _ = ∫⁻ s in uIoc 0 r, ∫⁻ x, ‖v (x + s)‖ₑ := lintegral_lintegral_swap
      ((hv.measurable.comp (measurable_fst.add measurable_snd)).eNorm.aemeasurable)
    _ = _ := by
      have he (s : ℝ) : (∫⁻ x, ‖v (x + s)‖ₑ) = ∫⁻ x, ‖v x‖ₑ :=
        (measurePreserving_add_right volume s).lintegral_comp hv.measurable.eNorm
      simp_rw [he, setLIntegral_const, Real.volume_uIoc, sub_zero, mul_comm]

/-- In section coordinates the transverse coordinate comes first. The
order of shifts keeps the line envelope at its original coordinate. -/
theorem weighted_translation_le {u v w : Point → V} (hu : Continuous u) (hv : Continuous v)
    (hw : Continuous w)
    (hx : ∀ x y, HasDerivAt (fun s => u (s, y)) (v (x, y)) x)
    (hy : ∀ x y, HasDerivAt (fun s => u (x, s)) (w (x, y)) y)
    {ρ : Point → ℝ≥0∞} {β : ℝ → ℝ≥0∞} (hβ : Measurable β)
    {K S : ℝ≥0∞} (hcap : ∀ p, ρ p ≤ K) (hrow : ∀ p, ρ p ≤ β p.2)
    (hsec : ∀ y : ℝ, (∫⁻ x, ‖v (x, y)‖ₑ) ≤ S) (e : Point) :
    (∫⁻ p, ρ p * ‖u (p + e) - u p‖ₑ) ≤
      (∫⁻ y, β y) * (ENNReal.ofReal |e.1| * S) +
        K * (ENNReal.ofReal |e.2| * ∫⁻ p, ‖w p‖ₑ) := by
  let xshift (p : Point) : Point := (p.1 + e.1, p.2)
  let X (p : Point) := ‖u (xshift p) - u p‖ₑ
  let Y (p : Point) := ‖u (p + e) - u (xshift p)‖ₑ
  have cx : Continuous xshift := (continuous_fst.add continuous_const).prodMk continuous_snd
  have hX : Measurable X := ((hu.comp cx).sub hu).measurable.eNorm
  have hY : Measurable Y := ((hu.comp (continuous_id.add continuous_const)).sub
    (hu.comp cx)).measurable.eNorm
  have hsplit (p : Point) : ‖u (p + e) - u p‖ₑ ≤ X p + Y p := by
    rw [← ofReal_norm]
    apply (ENNReal.ofReal_le_ofReal (norm_sub_le_norm_sub_add_norm_sub _ (u (xshift p)) _)).trans_eq
    simp only [ENNReal.ofReal_add (norm_nonneg _) (norm_nonneg _), ofReal_norm, X, Y, add_comm]
  have htrans : (∫⁻ p : Point, β p.2 * X p) ≤ (∫⁻ y, β y) * (ENNReal.ofReal |e.1| * S) := by
    rw [Measure.volume_eq_prod, lintegral_prod_symm (fun p : Point => β p.2 * X p)
      ((hβ.comp measurable_snd).mul hX).aemeasurable,
      ← lintegral_mul_const _ hβ]
    apply lintegral_mono fun y => ?_
    rw [lintegral_const_mul (β y) (f := fun x => X (x, y))
      (hX.comp (measurable_id.prodMk measurable_const))]
    apply mul_le_mul_right _ _
    exact (lintegral_translation_le (fun x => hx x y)
      (hv.comp (continuous_id.prodMk continuous_const)) e.1).trans (mul_le_mul_right (hsec y) _)
  have hown : (∫⁻ p, Y p) ≤ ENNReal.ofReal |e.2| * ∫⁻ p, ‖w p‖ₑ := by
    rw [Measure.volume_eq_prod, lintegral_prod _ hY.aemeasurable]
    let W (x : ℝ) := ∫⁻ y, ‖w (x, y)‖ₑ
    have hW : Measurable W := hw.measurable.eNorm.lintegral_prod_right'
    calc
      _ ≤ ∫⁻ x : ℝ, ENNReal.ofReal |e.2| * W (x + e.1) := by
        apply lintegral_mono fun x => ?_
        exact lintegral_translation_le (fun y => hy (x + e.1) y)
          (hw.comp (continuous_const.prodMk continuous_id)) e.2
      _ = _ := by
        rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top,
          (measurePreserving_add_right volume e.1).lintegral_comp hW,
          lintegral_prod _ hw.measurable.eNorm.aemeasurable]
  calc
    _ ≤ ∫⁻ p : Point, β p.2 * X p + K * Y p := lintegral_mono fun p => by
      apply (mul_le_mul_right (hsplit p) _).trans
      rw [mul_add]
      exact add_le_add (mul_le_mul_left (hrow p) _) (mul_le_mul_left (hcap p) _)
    _ ≤ _ := by
      rw [lintegral_add_left (f := fun p : Point => β p.2 * X p) ((hβ.comp measurable_snd).mul hX),
        lintegral_const_mul _ hY]
      exact add_le_add htrans (mul_le_mul_right hown _)

/-- Apply the translation estimate directly to an integral phase lift.
The bounds involve only the rate, its transverse derivative and the
section envelope of the velocity. -/
theorem TransverseFlow.weighted_phase_translation {v g : Point → ℝ} {s : ℝ}
    (F : TransverseFlow v s) (hv : ContDiff ℝ 1 v) (hg : ContDiff ℝ 1 g)
    {ρ : Point → ℝ≥0∞} {β m : ℝ → ℝ≥0∞} (hβ : Measurable β) (hm : Measurable m)
    {K : ℝ≥0∞} (hcap : ∀ p, ρ p ≤ K) (hrow : ∀ p, ρ p ≤ β p.2)
    (hvel : ∀ p, ENNReal.ofReal |v p| ≤ m p.2) (e : Point) :
    let u := F.predictedLift g
    let V := ∫⁻ p, ENNReal.ofReal |transverseDerivative g p|
    (∫⁻ p, ρ p * ‖gridPhase (u (p + e)) - gridPhase (u p)‖ₑ) ≤
      ENNReal.ofReal (2 * Real.pi) * ((∫⁻ y, β y) * (ENNReal.ofReal |e.1| * V) +
        K * (ENNReal.ofReal |e.2| * ((∫⁻ p, ENNReal.ofReal |g p|) + (∫⁻ y, m y) * V))) := by
  intro u V
  have hu (p : Point) : DifferentiableAt ℝ u p :=
    (F.hasFDerivAt_predictedLift hv hg p).differentiableAt
  let X := transverseDerivative u
  let Y (p : Point) := fderiv ℝ u p (0, 1)
  have hX : Continuous X := F.continuous_transverse_predictedLift hv hg
  have hY : Continuous Y := (hg.continuous.sub (hv.continuous.mul hX)).congr fun p =>
    (eq_sub_iff_add_eq.mpr (F.predictedLift_partials hv hg p).2).symm
  have hx (x y : ℝ) : HasDerivAt (fun t => u (t, y)) (X (x, y)) x := by
    have hp : HasDerivAt (fun t : ℝ => (t, y)) (1, 0) x :=
      (hasDerivAt_id' x).prodMk (hasDerivAt_const x y)
    exact (hu (x, y)).hasFDerivAt.comp_hasDerivAt x hp
  have hy (x y : ℝ) : HasDerivAt (fun t => u (x, t)) (Y (x, y)) y := by
    have hp : HasDerivAt (fun t : ℝ => (x, t)) (0, 1) y :=
      (hasDerivAt_const y x).prodMk (hasDerivAt_id' y)
    exact (hu (x, y)).hasFDerivAt.comp_hasDerivAt y hp
  have hsec (y : ℝ) : (∫⁻ x, ‖X (x, y)‖ₑ) ≤ V := by
    simpa only [Real.eNorm_eq_ofReal_abs] using F.lintegral_transverse_predictedLift_le hv hg y
  have hown := F.lintegral_time_predictedLift_le hv hg hm hvel
  have htrans := weighted_translation_le
    (continuous_iff_continuousAt.mpr fun p => (hu p).continuousAt)
    hX hY hx hy hβ hcap hrow hsec e
  calc
    _ ≤ ∫⁻ p, ENNReal.ofReal (2 * Real.pi) * (ρ p * ‖u (p + e) - u p‖ₑ) := by
      apply lintegral_mono fun p => ?_
      rw [mul_left_comm, ← ofReal_norm, Real.eNorm_eq_ofReal_abs,
        ← ENNReal.ofReal_mul (by positivity : 0 ≤ 2 * Real.pi)]
      exact mul_le_mul_right (ENNReal.ofReal_le_ofReal (norm_gridPhase_sub_le ..)) _
    _ ≤ _ := by
      rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
      apply mul_le_mul_right (htrans.trans ?_)
      exact add_le_add le_rfl (mul_le_mul_right (mul_le_mul_right (by
        simpa only [Real.eNorm_eq_ofReal_abs] using hown) _) _)

namespace Fourier

theorem phaseDetector_translation {M : ℕ} (hM : 0 < M) {Z : Point → ℂ × ℂ} {p a : Point}
    {s t : ℂ} (hs : ‖s‖ = 1) (ht : ‖t‖ = 1)
    (hx : ∀ z, ‖(Z z).1‖ = 1) (hy : ∀ z, ‖(Z z).2‖ = 1) :
    |phaseDetector M Z (p, s, t) - phaseDetector M Z (a, s, t)| ≤ 2 * M *
      (‖(Z p).1 - (Z a).1‖ + ‖(Z p).2 - (Z a).2‖) := by
  have hf {c z w : ℂ} (hc : ‖c‖ = 1) (hz : ‖z‖ = 1) (hw : ‖w‖ = 1) :
      |fejer M (c / z) - fejer M (c / w)| ≤ 2 * M * ‖z - w‖ := by
    have hd : c / z - c / w = c * (w - z) / (z * w) := by
      field_simp [norm_ne_zero_iff.mp (hz ▸ one_ne_zero),
        norm_ne_zero_iff.mp (hw ▸ one_ne_zero)]
    simpa only [hd, norm_div, norm_mul, hc, hz, hw, one_mul, div_one, norm_sub_rev w z] using
      fejer_lipschitz hM (z := c / z) (w := c / w) (by simp [hc, hz]) (by simp [hc, hw])
  let A := fejer M (s / (Z p).1)
  let B := fejer M (t / (Z p).2)
  let A' := fejer M (s / (Z a).1)
  let B' := fejer M (t / (Z a).2)
  have hB : |B| ≤ 1 := by
    obtain ⟨h₀, h₁⟩ := fejer_bounds M (z := t / (Z p).2) (by simp [ht, hy])
    exact (abs_of_nonneg h₀).le.trans h₁
  have hA : |A'| ≤ 1 := by
    obtain ⟨h₀, h₁⟩ := fejer_bounds M (z := s / (Z a).1) (by simp [hs, hx])
    exact (abs_of_nonneg h₀).le.trans h₁
  change |A * B - A' * B'| ≤ _
  rw [show A * B - A' * B' = (A - A') * B + A' * (B - B') by ring]
  apply (abs_add_le ..).trans
  rw [abs_mul, abs_mul, mul_add]
  exact add_le_add ((mul_le_of_le_one_right (abs_nonneg _) hB).trans (hf hs (hx p) (hx a)))
    ((mul_le_of_le_one_left (abs_nonneg _) hA).trans (hf ht (hy p) (hy a)))

/-- Spatial convolution of the nonnegative detector. The phase coordinates of
the integration point are held fixed during each translation. -/
def smoothedPhaseDetector (κ : Measure Point) (M : ℕ) (Z : Point → ℂ × ℂ)
    (q : Point × (ℂ × ℂ)) : ℝ≥0∞ :=
  ∫⁻ e, ENNReal.ofReal (phaseDetector M Z (q.1 + e, q.2)) ∂κ

theorem measurable_smoothedPhaseDetector (κ : Measure Point) [SFinite κ] (M : ℕ)
    {Z : Point → ℂ × ℂ} (hZ : Measurable Z) : Measurable (smoothedPhaseDetector κ M Z) :=
  ((measurable_phaseDetector M hZ).ennreal_ofReal.comp
    ((measurable_fst.fst.add measurable_snd).prodMk measurable_fst.snd)).lintegral_prod_right'

/-- Averaging the two directional translation costs against any unit-mass spatial kernel. -/
theorem integral_detector_le_smoothed (κ : Measure Point) [IsProbabilityMeasure κ]
    {M : ℕ} (hM : 0 < M) {Z φ : Point → ℂ × ℂ} (hZ : Measurable Z) (hφ : Measurable φ)
    (hx : ∀ p, ‖(Z p).1‖ = 1) (hy : ∀ p, ‖(Z p).2‖ = 1)
    (hs : ∀ p, ‖(φ p).1‖ = 1) (ht : ∀ p, ‖(φ p).2‖ = 1)
    {ρ : Point → ℝ≥0∞} (hρ : Measurable ρ) {W : ℝ≥0∞}
    (hcost : ∀ᵐ e ∂κ, (∫⁻ p, ρ p * (‖(Z p).1 - (Z (p + e)).1‖ₑ +
      ‖(Z p).2 - (Z (p + e)).2‖ₑ)) ≤ W) :
    (∫⁻ p, ρ p * ENNReal.ofReal (phaseDetector M Z (p, φ p))) ≤
      (∫⁻ p, ρ p * smoothedPhaseDetector κ M Z (p, φ p)) + ENNReal.ofReal (2 * M) * W := by
  let D (e p : Point) := ENNReal.ofReal (phaseDetector M Z (p + e, φ p))
  let err (e p : Point) := ‖(Z p).1 - (Z (p + e)).1‖ₑ + ‖(Z p).2 - (Z (p + e)).2‖ₑ
  let K := ENNReal.ofReal (2 * (M : ℝ))
  have hmD : Measurable (Function.uncurry D) := (measurable_phaseDetector M hZ).ennreal_ofReal.comp
    ((measurable_snd.add measurable_fst).prodMk (hφ.comp measurable_snd))
  have hmDe (e : Point) : Measurable (D e) :=
    (measurable_phaseDetector M hZ).ennreal_ofReal.comp ((measurable_id.add_const e).prodMk hφ)
  have hd (e p : Point) : D 0 p ≤ D e p + K * err e p := by
    have h := phaseDetector_translation hM (p := p) (a := p + e) (hs p) (ht p) hx hy
    have hn := (phaseDetector_bounds M (hs p) (ht p) (hx (p + e)) (hy (p + e))).1
    have he := ENNReal.ofReal_le_ofReal ((sub_le_iff_le_add'.mp ((le_abs_self _).trans h)))
    rw [ENNReal.ofReal_add hn (by positivity), ENNReal.ofReal_mul (by positivity : 0 ≤ 2 * (M : ℝ)),
      ENNReal.ofReal_add (norm_nonneg _) (norm_nonneg _), ofReal_norm, ofReal_norm] at he
    simpa only [D, add_zero, K, err] using he
  have he : ∀ᵐ e ∂κ, (∫⁻ p, ρ p * D 0 p) ≤ (∫⁻ p, ρ p * D e p) + K * W := by
    filter_upwards [hcost] with e he
    calc
      _ ≤ ∫⁻ p, ρ p * D e p + K * (ρ p * err e p) := lintegral_mono fun p =>
        (mul_le_mul_right (hd e p) (ρ p)).trans_eq (by rw [mul_add, mul_left_comm (ρ p) K])
      _ ≤ _ := by
        rw [lintegral_add_left (f := fun p => ρ p * D e p) (hρ.mul (hmDe e)),
          lintegral_const_mul' K (fun p => ρ p * err e p) ENNReal.ofReal_ne_top]
        exact add_le_add le_rfl (mul_le_mul_right he _)
  have hm : Measurable (fun q : Point × Point => ρ q.2 * D q.1 q.2) :=
    (hρ.comp measurable_snd).mul hmD
  have h := lintegral_mono_ae he
  rw [lintegral_const, measure_univ, mul_one, lintegral_add_right _ measurable_const,
    lintegral_const, measure_univ, mul_one, lintegral_lintegral_swap hm.aemeasurable] at h
  have hsmooth (p : Point) :
      (∫⁻ e, ρ p * D e p ∂κ) = ρ p * smoothedPhaseDetector κ M Z (p, φ p) := by
    change _ = ρ p * ∫⁻ e, D e p ∂κ
    apply lintegral_const_mul (ρ p) (f := fun e => D e p)
    exact (measurable_phaseDetector M hZ).ennreal_ofReal.comp
      ((measurable_const.add measurable_id).prodMk measurable_const)
  simpa only [hsmooth, D, add_zero, K] using h

end Fourier
end SquarePacking
