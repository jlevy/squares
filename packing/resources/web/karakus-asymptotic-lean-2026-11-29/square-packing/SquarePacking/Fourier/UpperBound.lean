module

public import SquarePacking.Fourier.IntegerDetector
public import SquarePacking.Fourier.SmoothedModeCost
public import SquarePacking.Fourier.RealPackingMoments
public import SquarePacking.Fourier.IncomingMode
import Mathlib.Analysis.Real.Pi.Bounds

/-! # The Fourier detector upper estimate on real packing rectangles -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal ContDiff

namespace SquarePacking

private def macroPackingFlow {ι : Type*} (d : TransportDirection) (tile : ι → UnitSquare)
    (r : ℝ) {s L : ℝ} (hL : 0 < L) (F : TransverseFlow (d.velocity tile r) s) :
    TransverseFlow (d.sectionVelocity (rescaleField 1 L (transportSlope tile r))) (s / L) where
  position := (F.rescaled hL).position
  initial := (F.rescaled hL).initial
  bijective := (F.rescaled hL).bijective
  velocity t l := by
    have h (p : Point) : d.velocity tile r (L • p) =
        d.sectionVelocity (rescaleField 1 L (transportSlope tile r)) p := by
      cases d <;> simp [TransportDirection.sectionVelocity, rescaleField, Prod.smul_swap]
    rw [← h]
    exact (F.rescaled hL).velocity t l

private theorem macroPackingFlow_phase {ι : Type*} (d : TransportDirection) (tile : ι → UnitSquare)
    (r : ℝ) {s L : ℝ} (hL : 0 < L) (F : TransverseFlow (d.velocity tile r) s) (p : Point) :
    F.scaledPackingPhase d tile r L p =
      gridPhase ((macroPackingFlow d tile r hL F).predictedLift
        (d.sectionRate (rescaleField L L (transportSecant tile r))) (d.physical.symm p)) := by
  have hg : d.sectionRate (rescaleField L L (transportSecant tile r)) =
      rescaleField L L (d.secantRate tile r) := by
    funext z
    simp only [TransportDirection.sectionRate, rescaleField, TransportDirection.secantRate,
      map_smul]
    ring
  rw [hg]
  change _ = gridPhase ((F.rescaled hL).predictedLift (rescaleField L L (d.secantRate tile r)) _)
  rw [F.predictedLift_rescaled hL]
  simp only [TransverseFlow.scaledPackingPhase, TransportDirection.scaledSection, map_smul]

private theorem upper_constants {K G S A D : ℝ} (hK : 0 < K) (hG : 0 < G) (hS : 0 ≤ S)
    (hA : 0 < A) (hD : 0 < D) :
    ∃ U > (0 : ℝ), ∀ {E R M Λ h W : ℝ}, 0 < E → 0 ≤ R → 0 < M → 0 < Λ → 0 < h →
    W ≤ A * E ^ 2 →
    let B := D * (E ^ 2 * (M * Λ + K * R / E) +
      (K * R + M * (K * R) ^ 2 + K * R / (E * h)) + (Λ + K * R / E) / h)
    (2 / M) * (W / E ^ 2) + (G * (1 + S) * E / Λ + 260 * M * Λ * W + B) / E ^ 2 ≤
      U * detectorUpperError E R M Λ h := by
  let V := 1 + K + K ^ 2
  let U := 262 * A + G * (1 + S) + D * V
  have hV : 0 < V := by dsimp [V]; positivity
  refine ⟨U, by dsimp [U]; positivity, ?_⟩
  intro E R M Λ h W hE hR hM hΛ hh hW B
  let L := E ^ 2
  let d₀ := L * (M * Λ) + Λ / h
  let d₁ := L * (R / E) + R + R / (E * h) + (R / E) / h
  let d₂ := M * R ^ 2
  have h₀ : 0 ≤ d₀ := by dsimp [d₀, L]; positivity
  have h₁ : 0 ≤ d₁ := by dsimp [d₁, L]; positivity
  have h₂ : 0 ≤ d₂ := by dsimp [d₂]; positivity
  have hB : B ≤ D * V * (d₀ + d₁ + d₂) := by
    have hv₀ : 1 ≤ V := by dsimp [V]; linarith [sq_nonneg K]
    have hv₁ : K ≤ V := by dsimp [V]; linarith [sq_nonneg K]
    have hv₂ : K ^ 2 ≤ V := by dsimp [V]; linarith
    calc
      B = D * (1 * d₀ + K * d₁ + K ^ 2 * d₂) := by dsimp [B, d₀, d₁, d₂, L]; ring
      _ ≤ D * (V * d₀ + V * d₁ + V * d₂) := by gcongr
      _ = _ := by ring
  let x₀ := 1 / M
  let x₁ := 1 / (E * Λ)
  let x₂ := M * Λ
  let x₃ := R / E + (R + M * R ^ 2) / E ^ 2 + R / (E ^ 3 * h) + (Λ + R / E) / (E ^ 2 * h)
  have hx₀ : 0 ≤ x₀ := by dsimp [x₀]; positivity
  have hx₁ : 0 ≤ x₁ := by dsimp [x₁]; positivity
  have hx₂ : 0 ≤ x₂ := by dsimp [x₂]; positivity
  have hx₃ : 0 ≤ x₃ := by dsimp [x₃]; positivity
  have hU₀ : 2 * A ≤ U := by dsimp [U]; nlinarith [mul_nonneg hD.le hV.le, mul_nonneg hG.le hS]
  have hU₁ : G * (1 + S) ≤ U := by dsimp [U]; nlinarith [mul_nonneg hD.le hV.le]
  have hU₂ : 260 * A + D * V ≤ U := by dsimp [U]; nlinarith [mul_nonneg hG.le hS]
  have hU₃ : D * V ≤ U := by dsimp [U]; nlinarith [mul_nonneg hG.le hS]
  have hU : 0 ≤ U := by dsimp [U]; positivity
  calc
    _ ≤ (2 / M) * ((A * E ^ 2) / E ^ 2) +
        (G * (1 + S) * E / Λ + 260 * M * Λ * (A * E ^ 2) + D * V * (d₀ + d₁ + d₂)) /
          E ^ 2 := by gcongr
    _ = 2 * A * x₀ + G * (1 + S) * x₁ + (260 * A + D * V) * x₂ + D * V * x₃ := by
      dsimp only [d₀, d₁, d₂, x₀, x₁, x₂, x₃, L]
      field_simp
      ring
    _ ≤ U * x₀ + U * x₁ + U * x₂ + U * x₃ := by gcongr
    _ = U * (x₀ + x₁ + x₂ + x₃) := by ring
    _ ≤ _ := by
      apply mul_le_mul_of_nonneg_left _ hU
      dsimp only [x₀, x₁, x₂, x₃, detectorUpperError]
      linarith [show 0 ≤ M * Λ * R / E by positivity, sq_nonneg Λ]

/-- The upper estimate on a rectangle with both sides at least one. The two
exterior sections determine the incoming values of the Fourier test. -/
theorem exists_fourierDetectorUpper_of_completion (K : ℝ) (hK : 0 < K) :
    ∃ U > (0 : ℝ), ∃ δ > (0 : ℝ), ∀ {a b : ℝ} {n : ℕ} (P : Packing (Fin n) a b) {ι : Type}
      (Q : P.PlaneCompletion ι), 1 ≤ a → 1 ≤ b → 1 ≤ P.waste →
      P.FourierDetectorUpperFor Q.tiles K U δ := by
  obtain ⟨C, hC, fields⟩ := exists_rescaledFieldBounds.{0}
  obtain ⟨A, hA, energy⟩ := exists_realPacking_angularEnergy_bound.{0}
  obtain ⟨G, hG, detector⟩ := Fourier.exists_real_detector_bound_of_derivatives
  obtain ⟨S, hS, smooth⟩ := Fourier.exists_mollified_physical_bounds
  obtain ⟨D, hD, cost⟩ := Fourier.exists_smoothed_mode_cost.{0} hC.le
  obtain ⟨U, hU, estimate⟩ := upper_constants hK hG hS hA (mul_pos (by norm_num : (0 : ℝ) < 8) hD)
  let δ := min (1 / 16 : ℝ) (1 / (4 * K))
  have hδ : 0 < δ := lt_min (by norm_num) (by positivity)
  refine ⟨U, hU, δ, hδ, ?_⟩
  intro a b n P ι Q ha hb h₁
  let E := P.waste
  let L := E ^ 2
  let tile := Q.tiles
  have hE : 0 < E := zero_lt_one.trans_le h₁
  have hL : 0 < L := sq_pos_of_pos hE
  intro T R M Λ h hT hR hM hRδ hMδ hTΛ hh₀ _ r s F ext Z
  have hR₀ : 0 < R := zero_lt_one.trans_le hR
  have hM₀ : 0 < M := by omega
  have hΛ : 0 < Λ := (div_pos (zero_lt_one.trans_le hT) hE).trans_le hTΛ
  have hh : 0 < h := (one_div_pos.mpr hL).trans_le hh₀
  have hwidth : 1 ≤ L * h := by
    rw [div_le_iff₀ hL, mul_comm h] at hh₀
    exact hh₀
  have hcut : M * Λ ≤ 1 / 16 := hMδ.trans (min_le_left ..)
  have hΛ₁ : Λ ≤ 1 := (le_mul_of_one_le_left hΛ.le (show (1 : ℝ) ≤ M by
    exact_mod_cast (show 1 ≤ M by omega))).trans (hcut.trans (by norm_num))
  have hsmall : 2 * (K * R) / E ≤ 1 / 2 := by
    have h' := (le_div_iff₀ (show 0 < 4 * K by positivity)).mp (hRδ.trans (min_le_right ..))
    linarith only [show R / E * (4 * K) = 2 * (2 * (K * R) / E) by ring, h']
  have hr : 0 < r := mul_pos hK (div_pos hR₀ hE)
  have hr' : K * R / E = r := mul_div_assoc ..
  have hsmall' : 2 * r ≤ 1 / 2 := by simpa only [mul_div_assoc, hr'] using hsmall
  let f := rescaleField 1 L (transportSlope tile r)
  let H := rescaleField L L (transportSecant tile r)
  let γ := rescaleField E L (averagedInclination tile)
  let F' (d : TransportDirection) := macroPackingFlow d tile r hL (F d)
  have hd := Q.disjoint
  have hfields : RescaledFieldBounds C E (K * R) γ f H := by
    have hfield := fields _ tile hd _ (isCompact_Icc.prod isCompact_Icc) Q.tilted
      E (K * R) hE (mul_pos hK hR₀) (hr' ▸ (hsmall'.trans (by norm_num : (1 / 2 : ℝ) ≤ 1)))
      Q.uncovered
    simpa only [hr'] using hfield
  obtain ⟨k₁, k₂⟩ := hasCompactSupport_orientationFields tile hd
    (isCompact_Icc.prod isCompact_Icc) Q.tilted
  have kγ : HasCompactSupport γ := hasCompactSupport_rescaleField _ hL k₁
  have kf : HasCompactSupport f := hasCompactSupport_rescaleField _ hL
    (k₂.comp_left (smoothSaturation_zero r))
  have kH : HasCompactSupport H := hasCompactSupport_rescaleField _ hL
    (k₁.comp_left (g := fun x : ℝ => 2 * ((Real.cos (smoothSaturation r x))⁻¹ - 1)) (by simp))
  have cf : ContDiff ℝ ∞ f := contDiff_const.mul
    ((contDiff_transportSlope tile hd r).comp (contDiff_id.const_smul L))
  have cH : ContDiff ℝ ∞ H := contDiff_const.mul
    ((contDiff_transportSecant tile hd hr (by linarith [Real.pi_gt_three])).comp
      (contDiff_id.const_smul L))
  have mz (d : TransportDirection) := (F d).measurable_scaledPackingPhase d tile hd hr
    (by linarith [Real.pi_gt_three]) L
  have mZ : Measurable Z := (mz .horizontal).prodMk (mz .vertical)
  have hZ (p : Point) : ‖(Z p).1‖ = 1 ∧ ‖(Z p).2‖ = 1 := ⟨norm_gridPhase _, norm_gridPhase _⟩
  let κ := Fourier.detectorMollifier h
  obtain ⟨inst, support⟩ := Fourier.detectorMollifier_probability hh
  let : IsProbabilityMeasure κ := inst
  refine ⟨κ, inst, support, ?_⟩
  let B := D * (L * (M * Λ + K * R / E) + (K * R + M * (K * R) ^ 2 + K * R / (E * h)) +
    (Λ + K * R / E) / h)
  have hB : 0 ≤ B := by dsimp [B]; positivity
  obtain ⟨c, cinc⟩ := P.exists_incoming_unit_phases Q hE r s F ext
  have hz (p : Point) (hp : p.1 ≤ c ∨ p.2 ≤ c) : Z (L⁻¹ • p) = (1, 1) :=
    Prod.ext (cinc .horizontal p hp) (cinc .vertical p hp)
  apply (detector P Q ha hb h₁ κ mZ hZ hM₀ hΛ hΛ₁ hcut hS hB ?_).trans
    (ENNReal.ofReal_le_ofReal (by
      simpa only [B, L, E, mul_assoc] using estimate hE hR₀.le (Nat.cast_pos.mpr hM₀)
        hΛ hh (energy _ P (zero_le_one.trans ha) (zero_le_one.trans hb))))
  intro j hj l hl hj₀ hl₀ ψ
  let u := Fourier.predictedMode F' H (j : ℝ) (l : ℝ)
  have hu : Fourier.averagedInverseMode κ Z j l =
      Fourier.spatialConvolution u (fun p => (Fourier.spatialMollifier h p : ℂ)) := by
    rw [Fourier.averagedInverseMode_mollifier h mZ]
    congr 1
    funext p
    change ((F .horizontal).scaledPackingPhase .horizontal tile r L p ^ j *
      (F .vertical).scaledPackingPhase .vertical tile r L p ^ l)⁻¹ = _
    rw [macroPackingFlow_phase, macroPackingFlow_phase]
    exact Fourier.predictedMode_inverse F' H j l p
  have cu := (Fourier.predictedMode_smooth F' cf cH (j : ℝ) (l : ℝ)).continuous
  obtain ⟨cs, _, bound⟩ := smooth hh hL hwidth cu (fun p => by
    simp [Fourier.predictedMode, Complex.norm_exp, Complex.mul_re, Complex.mul_im])
  have freq {i : ℤ} (hi : i ∈ Fourier.frequencies M) (hi₀ : i ≠ 0) :
      1 ≤ |(i : ℝ)| ∧ |(i : ℝ)| ≤ M := by
    obtain ⟨hl', hu'⟩ := Finset.mem_Ioo.mp hi
    exact ⟨by exact_mod_cast Int.one_le_abs hi₀, abs_le.mpr
      ⟨by exact_mod_cast hl'.le, by exact_mod_cast hu'.le⟩⟩
  have hfreq := freq hj hj₀
  have hfreq' := freq hl hl₀
  have analytic := cost tile hd hE (mul_pos hK hR₀).le hΛ.le hh hsmall hfields kγ cf kf cH kH
    _ F' (j : ℝ) (l : ℝ) M hfreq.1 hfreq'.1 hfreq.2 hfreq'.2 (hcut.trans (by norm_num))
  have incoming : ∃ c' : ℝ, ∀ p : Point, p.1 ≤ c' ∨ p.2 ≤ c' → ψ p = 1 :=
    ⟨c - L * h, fun p hp => Fourier.averagedInverseMode_incoming hL κ support hz j l p hp⟩
  dsimp only [ψ] at incoming ⊢
  rw [hu] at incoming ⊢
  exact ⟨cs, bound, incoming, analytic⟩

end SquarePacking
