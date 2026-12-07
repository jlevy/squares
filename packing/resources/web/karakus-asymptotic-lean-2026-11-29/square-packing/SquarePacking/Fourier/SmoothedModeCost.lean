module

public import SquarePacking.Fourier.RescaledModeCost

/-! # All derivative errors of a single mixed mode at the physical scale -/

@[expose] public section
noncomputable section

open MeasureTheory
open scoped ENNReal ContDiff

namespace SquarePacking.Fourier

private theorem frequency_cost {μ ν M Λ r : ℝ} (hμ : 1 ≤ μ) (hν : 1 ≤ ν)
    (hμM : μ ≤ M) (hΛ : 0 ≤ Λ) (hr : 0 ≤ r) (hcut : M * Λ ≤ 1) :
    (μ * Λ + ν * r) / ν ≤ M * Λ + r ∧
    Λ * (ν * Λ + μ * r) / ν ≤ M * Λ + r ∧
    (μ * Λ + ν * r) / (μ * ν) ≤ Λ + r := by
  have hμ₀ := zero_lt_one.trans_le hμ
  have hν₀ := zero_lt_one.trans_le hν
  have hM := hμ.trans hμM
  have hΛ₁ : Λ ≤ 1 := (le_mul_of_one_le_left hΛ hM).trans hcut
  have hμνM : μ ≤ M * ν := hμM.trans (le_mul_of_one_le_right (by linarith) hν)
  have hμΛ : Λ * μ ≤ ν := (mul_comm Λ μ ▸ (mul_le_mul_of_nonneg_right hμM hΛ).trans hcut).trans hν
  constructor
  · rw [div_le_iff₀ hν₀]
    nlinarith only [mul_le_mul_of_nonneg_right hμνM hΛ]
  constructor
  · rw [div_le_iff₀ hν₀]
    have hΛM := hΛ₁.trans hM
    nlinarith only [mul_le_mul_of_nonneg_right hΛM (mul_nonneg hν₀.le hΛ),
      mul_le_mul_of_nonneg_right hμΛ hr]
  · rw [div_le_iff₀ (mul_pos hμ₀ hν₀)]
    nlinarith only [mul_le_mul_of_nonneg_right (le_mul_of_one_le_right hμ₀.le hν) hΛ,
      mul_le_mul_of_nonneg_right (le_mul_of_one_le_left hν₀.le hμ) hr]

/-- The complete derivative input to the packing detector, including the
first-derivative and pure second-derivative errors of §6. -/
theorem exists_smoothed_mode_cost {C : ℝ} (hC : 0 ≤ C) :
    ∃ B > (0 : ℝ), ∀ {ι : Type*} (tile : ι → UnitSquare),
    (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
    ∀ {E R Λ h : ℝ}, 0 < E → 0 ≤ R → 0 ≤ Λ → 0 < h → 2 * R / E ≤ 1 / 2 →
    let G := rescaleField E (E ^ 2) (averagedInclination tile)
    ∀ {f H : Point → ℝ}, RescaledFieldBounds C E R G f H → HasCompactSupport G →
    ContDiff ℝ ∞ f → HasCompactSupport f → ContDiff ℝ ∞ H → HasCompactSupport H →
    ∀ (s : TransportDirection → ℝ) (F : (d : TransportDirection) →
      TransverseFlow (d.sectionVelocity f) (s d)) (m n M : ℝ), 1 ≤ |m| → 1 ≤ |n| →
    |m| ≤ M → |n| ≤ M → M * Λ ≤ 1 →
    let L := E ^ 2
    let Φ := spatialConvolution (predictedMode F H m n) (fun p => (spatialMollifier h p : ℂ))
    let ψ (z : Point) := Φ (L⁻¹ • z)
    ENNReal.ofReal (1 / (|m| * |n|)) *
        (∫⁻ z, ‖directional (0, 1) (directional (1, 0) ψ) z‖ₑ) +
      (∫⁻ z, ENNReal.ofReal (tileDerivativeError |m| |n| (truncatedInclination tile 1 Λ z) ψ z)) ≤
      ENNReal.ofReal (B * (L * (M * Λ + R / E) + (R + M * R ^ 2 + R / (E * h)) +
        (Λ + R / E) / h)) := by
  obtain ⟨D, hD, grad⟩ := exists_weighted_mode_derivative_bounds hC
  obtain ⟨K, hK, kernel⟩ := mollifier_norms
  obtain ⟨A, hA, mixed⟩ := exists_smoothed_mixed_mode_bound hC
  let B := 96 * D + 17 * A + 32 * D * K
  refine ⟨B, by dsimp [B]; positivity, ?_⟩
  intro ι tile disj E R Λ h hE hR hΛ hh hsmall G f H fields kG cf kf cH kH s F
    m n M hm hn hmM hnM hcut L Φ ψ
  let μ := |m|
  let ν := |n|
  let r := R / E
  let a := μ * Λ + ν * r
  let b := ν * Λ + μ * r
  let z := M * Λ + r
  let q := R + M * R ^ 2 + R / (E * h)
  let k (p : Point) := (spatialMollifier h p : ℂ)
  let u := predictedMode F H m n
  let X := directional (1, 0)
  let Y := directional (0, 1)
  let J (v : Point → ℂ) := ∫⁻ p, ENNReal.ofReal (truncatedInclination tile E Λ p) * ‖v p‖ₑ
  have hμ : 0 < μ := zero_lt_one.trans_le hm
  have hν : 0 < ν := zero_lt_one.trans_le hn
  have hM : 0 ≤ M := (abs_nonneg _).trans hmM
  have hr : 0 ≤ r := div_nonneg hR hE.le
  have hL : 0 < L := sq_pos_of_pos hE
  have ha : 0 ≤ a := by dsimp [a]; positivity
  have hb : 0 ≤ b := by dsimp [b]; positivity
  have hz : 0 ≤ z := by dsimp [z]; positivity
  have hq : 0 ≤ q := by dsimp [q]; positivity
  have ck : ContDiff ℝ ∞ k := Complex.ofRealCLM.contDiff.comp (contDiff_spatialMollifier h)
  have ck₁ : ContDiff ℝ 1 k := ck.of_le (by simp)
  have sk : HasCompactSupport k := (compact_spatialMollifier hh).comp_left
    (g := Complex.ofReal) (by simp)
  have cu : ContDiff ℝ ∞ u := predictedMode_smooth F cf cH m n
  have cu₁ : ContDiff ℝ 1 u := cu.of_le (by simp)
  have cΦ : ContDiff ℝ 2 Φ := sk.contDiff_convolution_right (ContinuousLinearMap.mul ℝ ℂ)
    cu.continuous.locallyIntegrable (ck.of_le (by simp))
  have first (v : Point) : directional v Φ = spatialConvolution (directional v u) k :=
    (directional_convolve_kernel v cu.continuous ck₁ sk).trans
      (transfer_convolution_derivative v cu₁ ck₁ sk).symm
  have second (v : Point) : directional v (directional v Φ) =
      spatialConvolution (directional v u) (directional v k) := by
    rw [first v, directional_convolve_kernel v (continuous_directional v cu₁) ck₁ sk]
  have estimates {b : Point → ℂ} (mb : Measurable b) :=
    grad tile disj hE hR hΛ hsmall fields kG cf kf cH kH s F m n mb
  obtain ⟨k0, kx, ky⟩ := kernel hh
  have jx : J (X Φ) ≤ ENNReal.ofReal (D * a) := by
    rw [show X Φ = _ from first (1, 0)]
    exact ((estimates ck.continuous.measurable).1.trans
      (mul_le_mul_right k0 _)).trans_eq (mul_one _)
  have jy : J (Y Φ) ≤ ENNReal.ofReal (D * b) := by
    rw [show Y Φ = _ from first (0, 1)]
    exact ((estimates ck.continuous.measurable).2.trans
      (mul_le_mul_right k0 _)).trans_eq (mul_one _)
  have jxx : J (X (X Φ)) ≤ ENNReal.ofReal (D * a * (K / h)) := by
    rw [show X (X Φ) = _ from second (1, 0), ENNReal.ofReal_mul (mul_nonneg hD.le ha)]
    exact (estimates (continuous_directional (1, 0) ck₁).measurable).1.trans (mul_le_mul_right kx _)
  have jyy : J (Y (Y Φ)) ≤ ENNReal.ofReal (D * b * (K / h)) := by
    rw [show Y (Y Φ) = _ from second (0, 1), ENNReal.ofReal_mul (mul_nonneg hD.le hb)]
    exact (estimates (continuous_directional (0, 1) ck₁).measurable).2.trans (mul_le_mul_right ky _)
  have jxy := mixed fields hE hR hh hsmall (contDiff_rescaleField _ _
    ((contDiff_averagedInclination tile disj).of_le (by simp))).continuous
    kG cf kf cH kH s F m n M hm hn hmM hnM
  have bound := physical_mode_cost tile disj hE hΛ hμ hν cΦ
  apply bound.trans
  calc
    _ ≤ ENNReal.ofReal (16 * L / ν) * ENNReal.ofReal (D * a) +
        ENNReal.ofReal (32 * L * Λ / ν) * ENNReal.ofReal (D * b) +
        ENNReal.ofReal (16 * L / μ) * ENNReal.ofReal (D * b) +
        ENNReal.ofReal (32 * L * Λ / μ) * ENNReal.ofReal (D * a) +
        ENNReal.ofReal (17 / (μ * ν)) * ENNReal.ofReal (μ * ν * (A * q)) +
        ENNReal.ofReal (16 / (μ * ν)) * (ENNReal.ofReal (D * a * (K / h)) +
          ENNReal.ofReal (D * b * (K / h))) := by
      apply add_le_add (add_le_add (add_le_add (add_le_add (add_le_add
        (mul_le_mul_right jx _) (mul_le_mul_right jy _)) (mul_le_mul_right jy _))
        (mul_le_mul_right jx _)) (mul_le_mul_right jxy _))
        (mul_le_mul_right (add_le_add jxx jyy) _)
    _ ≤ _ := by
      obtain ⟨f₁, f₂, f₃⟩ := frequency_cost hm hn hmM hΛ hr hcut
      obtain ⟨f₄, f₅, f₆⟩ := frequency_cost hn hm hnM hΛ hr hcut
      change a / ν ≤ z at f₁
      change Λ * b / ν ≤ z at f₂
      change a / (μ * ν) ≤ Λ + r at f₃
      change b / μ ≤ z at f₄
      change Λ * a / μ ≤ z at f₅
      change b / (ν * μ) ≤ Λ + r at f₆
      rw [mul_comm ν μ] at f₆
      simp (disch := positivity) only [← ENNReal.ofReal_mul, ← ENNReal.ofReal_add]
      apply ENNReal.ofReal_le_ofReal
      have sumfirst : 16 * L / ν * (D * a) + 32 * L * Λ / ν * (D * b) +
          16 * L / μ * (D * b) + 32 * L * Λ / μ * (D * a) ≤ 96 * D * (L * z) := by
        calc
          _ = 16 * L * D * (a / ν) + 32 * L * D * (Λ * b / ν) +
              16 * L * D * (b / μ) + 32 * L * D * (Λ * a / μ) := by ring
          _ ≤ 16 * L * D * z + 32 * L * D * z + 16 * L * D * z + 32 * L * D * z :=
            add_le_add (add_le_add (add_le_add (mul_le_mul_of_nonneg_left f₁ (by positivity))
              (mul_le_mul_of_nonneg_left f₂ (by positivity))) (mul_le_mul_of_nonneg_left f₄
              (by positivity))) (mul_le_mul_of_nonneg_left f₅ (by positivity))
          _ = _ := by ring
      have pure : 16 / (μ * ν) * (D * a * (K / h) + D * b * (K / h)) ≤
          32 * D * K * ((Λ + r) / h) := by
        calc
          _ = (16 * D * (K / h)) * (a / (μ * ν) + b / (μ * ν)) := by ring
          _ ≤ (16 * D * (K / h)) * ((Λ + r) + (Λ + r)) :=
            mul_le_mul_of_nonneg_left (add_le_add f₃ f₆) (by positivity)
          _ = _ := by ring
      rw [show 17 / (μ * ν) * (μ * ν * (A * q)) = 17 * A * q by field_simp]
      have hb₁ : 96 * D ≤ B := by dsimp [B]; linarith [show 0 ≤ D * K by positivity]
      have hb₂ : 17 * A ≤ B := by dsimp [B]; linarith [show 0 ≤ D * K by positivity]
      have hb₃ : 32 * D * K ≤ B := by dsimp [B]; linarith
      exact ((add_le_add (add_le_add sumfirst le_rfl) pure).trans
        (add_le_add (add_le_add (mul_le_mul_of_nonneg_right hb₁ (mul_nonneg hL.le hz))
          (mul_le_mul_of_nonneg_right hb₂ hq)) (mul_le_mul_of_nonneg_right hb₃
          (div_nonneg (add_nonneg hΛ hr) hh.le)))).trans_eq (by dsimp only [z, q, r]; ring)

end SquarePacking.Fourier
