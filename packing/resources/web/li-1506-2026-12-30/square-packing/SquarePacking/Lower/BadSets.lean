module

public import SquarePacking.Lower.SmoothedMode

/-!
# Characteristic Bad Sets and Radial Collar Trace (`SquarePacking.Lower.BadSets`)

Establishes the geometric and dynamical prerequisites for axial phase tracking:
1. Explicit universal constants (`C_fl`, `C_fl_acc`, `C_sec`, `C_pred`) and the horizontal and
   vertical phase-defect slice sets `Z_horiz`, `Z_vert`;
2. The smooth 1D interior box cutoff `boxBump1D` and the radial collar trace inequality
   `radial_collar_trace_openRegion_le` on rotated unit squares;
3. The 1D image-measure derivative bound `volume_image_le_lintegral_abs_deriv` and exterior
   vanishing `smoothTileField_zero_of_coord_le_neg1`;
4. Unified axial characteristic flow definitions (`flowAx`, `jacAx`, `initAx`, `badSetAx`,
   `EbadAx`) and the Liouville bad-set measure bound `badSets_and_liouville`.
-/

@[expose] public section

set_option maxHeartbeats 1600000

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal Pointwise

/-! ## Section 1: Explicit Universal Constants and Phase-Defect Slice Sets -/

/-- Explicit Liouville bad-initial-set constant. -/
def C_fl : ℝ := 120 * C_con

/-- Explicit good-trajectory phase-accuracy constant. -/
def C_fl_acc : ℝ := 60 + 32000 * C_con

/-- Explicit 2D phase-defect section constant. -/
def C_sec : ℝ := 2 * (C_fl + 12 * C_con) + C_fl_acc + 40

/-- Explicit weighted phase-prediction constant. -/
def C_pred : ℝ := 16 * C_con * (2 * (C_fl + 12 * C_con) + C_fl_acc)

theorem C_fl_pos : 0 < C_fl := by unfold C_fl; have := C_con_pos; positivity
theorem C_fl_acc_pos : 0 < C_fl_acc := by unfold C_fl_acc; have := C_con_pos; positivity
theorem C_sec_pos : 0 < C_sec := by
  unfold C_sec; have := C_fl_pos; have := C_con_pos; have := C_fl_acc_pos; positivity
theorem C_pred_pos : 0 < C_pred := by
  unfold C_pred; have := C_fl_pos; have := C_con_pos; have := C_fl_acc_pos; positivity

/-- Horizontal phase-defect slice set `Z_horiz(x; ε) = {y ∈ [0, L] : ‖u_h(x, y) - 1‖ ≥ ε}`. -/
def Z_horiz {L : ℝ} (P : Packing L) (x ε : ℝ) : Set ℝ :=
  {y ∈ Set.Icc (0 : ℝ) L | ε ≤ ‖uHoriz P (vec2 x y) - 1‖}

/-- Vertical phase-defect slice set `Z_vert(y; ε) = {x ∈ [0, L] : ‖u_v(x, y) - 1‖ ≥ ε}`. -/
def Z_vert {L : ℝ} (P : Packing L) (y ε : ℝ) : Set ℝ :=
  {x ∈ Set.Icc (0 : ℝ) L | ε ≤ ‖uVert P (vec2 x y) - 1‖}

/-! ## Section 2: Smooth 1D Box Bump, Radial Collar Trace, and 1D Image Measure Bound -/

/-- Smooth `C⁴` 1D interior box cutoff supported in `(-1/2, 1/2)` and identically `1` on
`[-1/2 + ε, 1/2 - ε]` for `0 < ε ≤ 1/10`. -/
def boxBump1D (ε t : ℝ) : ℝ :=
  eta9 ((t + 1 / 2) / ε) * (1 - eta9 ((t - (1 / 2 - ε)) / ε))

/-- Derivative of `boxBump1D ε`. -/
def boxBump1D_deriv (ε t : ℝ) : ℝ :=
  (eta9_d1 ((t + 1 / 2) / ε) / ε) * (1 - eta9 ((t - (1 / 2 - ε)) / ε)) -
  eta9 ((t + 1 / 2) / ε) * (eta9_d1 ((t - (1 / 2 - ε)) / ε) / ε)

theorem boxBump1D_props {ε : ℝ} (hε0 : 0 < ε) (hε1 : ε ≤ 1 / 10) :
    Continuous (boxBump1D ε) ∧ Continuous (boxBump1D_deriv ε) ∧
    (∀ t, HasDerivAt (boxBump1D ε) (boxBump1D_deriv ε t) t) ∧
    (∀ t, 0 ≤ boxBump1D ε t ∧ boxBump1D ε t ≤ 1) ∧
    (∀ t, 1 / 2 ≤ |t| → boxBump1D ε t = 0) ∧
    (∀ t, |t| ≤ 1 / 2 - ε → boxBump1D ε t = 1) ∧
    (∀ t, |t| ≤ 1 / 2 - ε → boxBump1D_deriv ε t = 0) ∧
    (∀ t, 1 / 2 ≤ |t| → boxBump1D_deriv ε t = 0) ∧
    (∀ t, |boxBump1D_deriv ε t| ≤ 5 / ε) := by
  have hη_c : Continuous eta9 := continuous_iff_continuousAt.mpr fun s => (eta9_hasDerivAt_all s).1.continuousAt
  have hη1_c : Continuous eta9_d1 := continuous_iff_continuousAt.mpr fun s => (eta9_hasDerivAt_all s).2.1.continuousAt
  have hc1 : Continuous (fun t => (t + 1 / 2) / ε) := (continuous_id.add continuous_const).div_const ε
  have hc2 : Continuous (fun t => (t - (1 / 2 - ε)) / ε) := (continuous_id.sub continuous_const).div_const ε
  refine ⟨(hη_c.comp hc1).mul (continuous_const.sub (hη_c.comp hc2)),
    (((hη1_c.comp hc1).div_const ε).mul (continuous_const.sub (hη_c.comp hc2))).sub
      ((hη_c.comp hc1).mul ((hη1_c.comp hc2).div_const ε)),
    fun t => ?_, fun t => ?_, fun t ht => ?_, fun t ht => ?_, fun t ht => ?_, fun t ht => ?_, fun t => ?_⟩
  · have hd1 : HasDerivAt (fun s : ℝ => (s + 1 / 2) / ε) (1 / ε) t :=
      ((hasDerivAt_id t).add_const (1 / 2)).div_const ε
    have hd2 : HasDerivAt (fun s : ℝ => (s - (1 / 2 - ε)) / ε) (1 / ε) t :=
      ((hasDerivAt_id t).sub_const (1 / 2 - ε)).div_const ε
    have h1 := (eta9_hasDerivAt_all ((t + 1 / 2) / ε)).1.comp t hd1
    have h2 := (hasDerivAt_const t (1 : ℝ)).sub ((eta9_hasDerivAt_all ((t - (1 / 2 - ε)) / ε)).1.comp t hd2)
    refine (h1.mul h2).congr_deriv ?_
    unfold boxBump1D_deriv; simp only [Pi.sub_apply, Function.comp_apply]; ring
  · have b1 := (eta9_bounds ((t + 1 / 2) / ε)).1
    have b2 := (eta9_bounds ((t - (1 / 2 - ε)) / ε)).1
    unfold boxBump1D
    exact ⟨mul_nonneg b1.1 (by linarith [b2.2]),
      (mul_le_mul b1.2 (by linarith [b2.1]) (by linarith [b2.2]) zero_le_one).trans_eq (mul_one 1)⟩
  · unfold boxBump1D
    rcases le_or_gt 0 t with h0 | h0
    · rw [abs_of_nonneg h0] at ht
      have hge : 1 ≤ (t - (1 / 2 - ε)) / ε := by rw [le_div_iff₀ hε0]; linarith
      have h1 : eta9 ((t - (1 / 2 - ε)) / ε) = 1 := by
        unfold eta9; simp only [show ¬ ((t - (1 / 2 - ε)) / ε ≤ 1 / 2) by linarith, hge, ↓reduceIte]
      rw [h1, sub_self, mul_zero]
    · rw [abs_of_neg h0] at ht
      have hle : (t + 1 / 2) / ε ≤ 1 / 2 := (div_nonpos_of_nonpos_of_nonneg (by linarith) hε0.le).trans (by norm_num)
      have h0' : eta9 ((t + 1 / 2) / ε) = 0 := by unfold eta9; simp only [hle, ↓reduceIte]
      rw [h0', zero_mul]
  · unfold boxBump1D
    rcases abs_le.mp ht with ⟨ht1, ht2⟩
    have hge1 : 1 ≤ (t + 1 / 2) / ε := by rw [le_div_iff₀ hε0]; linarith
    have hle2 : (t - (1 / 2 - ε)) / ε ≤ 1 / 2 := (div_nonpos_of_nonpos_of_nonneg (by linarith) hε0.le).trans (by norm_num)
    have h1 : eta9 ((t + 1 / 2) / ε) = 1 := by
      unfold eta9; simp only [show ¬ ((t + 1 / 2) / ε ≤ 1 / 2) by linarith, hge1, ↓reduceIte]
    have h0' : eta9 ((t - (1 / 2 - ε)) / ε) = 0 := by unfold eta9; simp only [hle2, ↓reduceIte]
    rw [h1, h0']; norm_num
  · unfold boxBump1D_deriv
    rcases abs_le.mp ht with ⟨ht1, ht2⟩
    have hge1 : 1 ≤ (t + 1 / 2) / ε := by rw [le_div_iff₀ hε0]; linarith
    have hle2 : (t - (1 / 2 - ε)) / ε ≤ 0 := div_nonpos_of_nonpos_of_nonneg (by linarith) hε0.le
    have hnot1 : ¬ (1 / 2 < (t + 1 / 2) / ε ∧ (t + 1 / 2) / ε < 1) := fun h => by linarith [h.2]
    have hnot2 : ¬ (1 / 2 < (t - (1 / 2 - ε)) / ε ∧ (t - (1 / 2 - ε)) / ε < 1) := fun h => by linarith [h.1]
    have hd1z : eta9_d1 ((t + 1 / 2) / ε) = 0 := by unfold eta9_d1; simp only [hnot1, ↓reduceIte]
    have hd2z : eta9_d1 ((t - (1 / 2 - ε)) / ε) = 0 := by unfold eta9_d1; simp only [hnot2, ↓reduceIte]
    rw [hd1z, hd2z]; ring
  · unfold boxBump1D_deriv
    rcases le_or_gt 0 t with h0 | h0
    · rw [abs_of_nonneg h0] at ht
      have hge1 : 1 ≤ (t + 1 / 2) / ε := by rw [le_div_iff₀ hε0]; linarith
      have hge2 : 1 ≤ (t - (1 / 2 - ε)) / ε := by rw [le_div_iff₀ hε0]; linarith
      have hnot1 : ¬ (1 / 2 < (t + 1 / 2) / ε ∧ (t + 1 / 2) / ε < 1) := fun h => by linarith [h.2]
      have hnot2 : ¬ (1 / 2 < (t - (1 / 2 - ε)) / ε ∧ (t - (1 / 2 - ε)) / ε < 1) := fun h => by linarith [h.2]
      have hd1z : eta9_d1 ((t + 1 / 2) / ε) = 0 := by unfold eta9_d1; simp only [hnot1, ↓reduceIte]
      have hd2z : eta9_d1 ((t - (1 / 2 - ε)) / ε) = 0 := by unfold eta9_d1; simp only [hnot2, ↓reduceIte]
      rw [hd1z, hd2z]; ring
    · rw [abs_of_neg h0] at ht
      have hle1 : (t + 1 / 2) / ε ≤ 0 := div_nonpos_of_nonpos_of_nonneg (by linarith) hε0.le
      have hle2 : (t - (1 / 2 - ε)) / ε ≤ 0 := div_nonpos_of_nonpos_of_nonneg (by linarith) hε0.le
      have hnot1 : ¬ (1 / 2 < (t + 1 / 2) / ε ∧ (t + 1 / 2) / ε < 1) := fun h => by linarith [h.1]
      have hnot2 : ¬ (1 / 2 < (t - (1 / 2 - ε)) / ε ∧ (t - (1 / 2 - ε)) / ε < 1) := fun h => by linarith [h.1]
      have hd1z : eta9_d1 ((t + 1 / 2) / ε) = 0 := by unfold eta9_d1; simp only [hnot1, ↓reduceIte]
      have hd2z : eta9_d1 ((t - (1 / 2 - ε)) / ε) = 0 := by unfold eta9_d1; simp only [hnot2, ↓reduceIte]
      rw [hd1z, hd2z]; ring
  · unfold boxBump1D_deriv
    by_cases hneg : t < 0
    · have hle2 : (t - (1 / 2 - ε)) / ε ≤ 0 := div_nonpos_of_nonpos_of_nonneg (by linarith) hε0.le
      have hnot2 : ¬ (1 / 2 < (t - (1 / 2 - ε)) / ε ∧ (t - (1 / 2 - ε)) / ε < 1) := fun h => by linarith [h.1]
      have hd2z : eta9_d1 ((t - (1 / 2 - ε)) / ε) = 0 := by unfold eta9_d1; simp only [hnot2, ↓reduceIte]
      rw [hd2z, zero_div, mul_zero, sub_zero, abs_mul, abs_div, abs_of_pos hε0]
      have b1 := (eta9_bounds ((t + 1 / 2) / ε)).2.1
      have b2 := (eta9_bounds ((t - (1 / 2 - ε)) / ε)).1
      rw [abs_of_nonneg b1.1, abs_of_nonneg (by linarith [b2.2])]
      calc eta9_d1 ((t + 1 / 2) / ε) / ε * (1 - eta9 ((t - (1 / 2 - ε)) / ε))
          ≤ (5 / ε) * 1 := mul_le_mul (div_le_div_of_nonneg_right b1.2 hε0.le) (by linarith [b2.1]) (by linarith [b2.2]) (by positivity)
        _ = 5 / ε := mul_one _
    · push Not at hneg
      have hge1 : 1 ≤ (t + 1 / 2) / ε := by rw [le_div_iff₀ hε0]; linarith
      have hnot1 : ¬ (1 / 2 < (t + 1 / 2) / ε ∧ (t + 1 / 2) / ε < 1) := fun h => by linarith [h.2]
      have hd1z : eta9_d1 ((t + 1 / 2) / ε) = 0 := by unfold eta9_d1; simp only [hnot1, ↓reduceIte]
      rw [hd1z, zero_div, zero_mul, zero_sub, abs_neg, abs_mul, abs_div, abs_of_pos hε0]
      have b1 := (eta9_bounds ((t + 1 / 2) / ε)).1
      have b2 := (eta9_bounds ((t - (1 / 2 - ε)) / ε)).2.1
      rw [abs_of_nonneg b1.1, abs_of_nonneg b2.1]
      calc eta9 ((t + 1 / 2) / ε) * (eta9_d1 ((t - (1 / 2 - ε)) / ε) / ε)
          ≤ 1 * (5 / ε) := mul_le_mul b1.2 (div_le_div_of_nonneg_right b2.2 hε0.le) (div_nonneg b2.1 hε0.le) zero_le_one
        _ = 5 / ε := one_mul _

/-- Continuity of the canonical local coordinate `x ↦ q.canonLocal x a`. -/
theorem UnitSquare.canonLocal_continuous (q : UnitSquare) (a : Fin 2) :
    Continuous (fun x : Fin 2 → ℝ => q.canonLocal x a) := by
  fin_cases a
  · change Continuous (fun x : Fin 2 → ℝ =>
      cosTilt q.angle * (x 0 - q.center 0) + signedSin q.angle * (x 1 - q.center 1))
    exact (continuous_const.mul ((continuous_apply (0 : Fin 2)).sub continuous_const)).add
      (continuous_const.mul ((continuous_apply (1 : Fin 2)).sub continuous_const))
  · change Continuous (fun x : Fin 2 → ℝ =>
      -signedSin q.angle * (x 0 - q.center 0) + cosTilt q.angle * (x 1 - q.center 1))
    exact (continuous_const.mul ((continuous_apply (0 : Fin 2)).sub continuous_const)).add
      (continuous_const.mul ((continuous_apply (1 : Fin 2)).sub continuous_const))

/-- Inverse of `rigidEquiv q.center (signedTilt q.angle)` equals `q.canonLocal`. -/
theorem UnitSquare.rigidEquiv_signedTilt_symm_eq_canonLocal (q : UnitSquare) (z : Fin 2 → ℝ) :
    (rigidEquiv q.center (signedTilt q.angle)).symm z = q.canonLocal z := by
  have hsp := signedTilt_props q.angle
  rw [rigidEquiv_symm_apply]; unfold UnitSquare.canonLocal
  rw [hsp.2.1, hsp.2.2]

/-- Radial collar trace inequality on a rotated unit square `q`:
for any coordinate `a : Fin 2`, collar width `ε ∈ (0, 1/10]`, and `C¹` function `f`
vanishing on `q.innerBox`,
`(1 / ε) * ∫ x in {x ∈ q.openRegion | 1 / 2 - ε < |q.canonLocal x a|}, |f x| ≤ 16 * ∫ z in q.openRegion, (|d0 z| + |d1 z|)`. -/
theorem radial_collar_trace_openRegion_le (q : UnitSquare) (a : Fin 2) {ε : ℝ}
    (hε0 : 0 < ε) (hε1 : ε ≤ 1 / 10)
    {f d0 d1 : (Fin 2 → ℝ) → ℝ}
    (hf_c : Continuous f) (hd0_c : Continuous d0) (hd1_c : Continuous d1)
    (hd0 : ∀ x, HasDerivAt (fun s : ℝ => f (x + s • stdBasis2 0)) (d0 x) (0 : ℝ))
    (hd1 : ∀ x, HasDerivAt (fun s : ℝ => f (x + s • stdBasis2 1)) (d1 x) (0 : ℝ))
    (hzero : ∀ x ∈ q.innerBox, f x = 0) :
    let S := {x ∈ q.openRegion | 1 / 2 - ε < |q.canonLocal x a|}
    (1 / ε) * ∫ x in S, |f x| ≤ 16 * ∫ z in q.openRegion, (|d0 z| + |d1 z|) := by
  intro S
  have hQ_meas := q.openRegion_measurableSet
  have hcan_c : Continuous (fun x => q.canonLocal x a) := q.canonLocal_continuous a
  have hS_meas : MeasurableSet S := hQ_meas.inter (isOpen_lt continuous_const hcan_c.abs).measurableSet
  have hdist_Q : ∀ x ∈ q.openRegion, ∀ b : Fin 2, |x b - q.center b| ≤ 1 := fun x hx b => by
    have hnorm : (x 0 - q.center 0) ^ 2 + (x 1 - q.center 1) ^ 2 < 1 / 2 := by
      have h := q.openRegion_subset_ball hx; unfold normSq2 at h; simpa [Pi.sub_apply] using h
    have hsq : (x b - q.center b) ^ 2 ≤ 1 := by
      fin_cases b
      · change (x 0 - q.center 0) ^ 2 ≤ 1; nlinarith only [hnorm, sq_nonneg (x 1 - q.center 1)]
      · change (x 1 - q.center 1) ^ 2 ≤ 1; nlinarith only [hnorm, sq_nonneg (x 0 - q.center 0)]
    rw [← sq_abs] at hsq; nlinarith only [hsq, abs_nonneg (x b - q.center b)]
  have hp_in : ∀ x ∈ q.openRegion, (1 - (4 / 5 : ℝ)) • q.center + (4 / 5 : ℝ) • x ∈ q.innerBox := fun x hx => by
    have hstd : (rigidEquiv q.center q.angle).symm x ∈ stdOpenSquare := by
      rw [← q.preimage_openRegion, Set.mem_preimage, (rigidEquiv q.center q.angle).apply_symm_apply]; exact hx
    intro b _
    have hlin : (rigidEquiv q.center q.angle).symm ((1 - (4 / 5 : ℝ)) • q.center + (4 / 5 : ℝ) • x) b =
        (4 / 5 : ℝ) * (rigidEquiv q.center q.angle).symm x b := by
      rw [rigidEquiv_symm_apply, rigidEquiv_symm_apply]
      fin_cases b
      · simp only [Fin.zero_eta, Fin.isValue, Pi.add_apply, Pi.smul_apply, smul_eq_mul, vec2_zero]; ring
      · simp only [Fin.mk_one, Fin.isValue, Pi.add_apply, Pi.smul_apply, smul_eq_mul, vec2_one]; ring
    rw [hlin]
    have hb := hstd b (Set.mem_univ b)
    exact ⟨by linarith only [hb.1], by linarith only [hb.2]⟩
  let G : (Fin 2 → ℝ) → ℝ := fun z => |d0 z| + |d1 z|
  have hGc : Continuous G := hd0_c.abs.add hd1_c.abs
  have hGnn : ∀ z, 0 ≤ G z := fun z => add_nonneg (abs_nonneg _) (abs_nonneg _)
  have hpt : ∀ x ∈ q.openRegion, |f x| ≤ ∫ t in Set.Icc (4 / 5 : ℝ) 1, G ((1 - t) • q.center + t • x) := fun x hx => by
    have hderiv_seg : ∀ t : ℝ, HasDerivAt (fun s => f ((1 - s) • q.center + s • x))
        ((x 0 - q.center 0) * d0 ((1 - t) • q.center + t • x) +
         (x 1 - q.center 1) * d1 ((1 - t) • q.center + t • x)) t := fun t =>
      hasDerivAt_segment_2D hd0_c hd1_c hd0 hd1 q.center x t
    have hci : IntervalIntegrable (fun t => (x 0 - q.center 0) * d0 ((1 - t) • q.center + t • x) +
        (x 1 - q.center 1) * d1 ((1 - t) • q.center + t • x)) volume (4 / 5) 1 :=
      ((continuous_const.mul (hd0_c.comp (((continuous_const.sub continuous_id).smul continuous_const).add (continuous_id.smul continuous_const)))).add
        (continuous_const.mul (hd1_c.comp (((continuous_const.sub continuous_id).smul continuous_const).add (continuous_id.smul continuous_const))))).intervalIntegrable _ _
    have hval := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => hderiv_seg t) hci
    have hfx : f x = ∫ t in (4 / 5 : ℝ)..1, ((x 0 - q.center 0) * d0 ((1 - t) • q.center + t • x) +
        (x 1 - q.center 1) * d1 ((1 - t) • q.center + t • x)) := by
      have h1 : (1 - (1 : ℝ)) • q.center + (1 : ℝ) • x = x := by simp
      rw [h1, hzero _ (hp_in x hx), sub_zero] at hval; exact hval.symm
    rw [hfx, intervalIntegral.integral_of_le (by norm_num : (4 / 5 : ℝ) ≤ 1),
      ← integral_Icc_eq_integral_Ioc]
    refine abs_integral_le_integral_abs.trans ?_
    have hci_icc : IntegrableOn (fun t => (x 0 - q.center 0) * d0 ((1 - t) • q.center + t • x) +
        (x 1 - q.center 1) * d1 ((1 - t) • q.center + t • x)) (Set.Icc (4 / 5 : ℝ) 1) volume := by
      rw [IntegrableOn, ← Measure.restrict_congr_set Ioc_ae_eq_Icc]; exact hci.1
    refine setIntegral_mono_on hci_icc.abs
      ((hGc.comp (((continuous_const.sub continuous_id).smul continuous_const).add (continuous_id.smul continuous_const))).integrableOn_Icc)
      measurableSet_Icc fun t _ => ?_
    have hv0 : |x 0 - q.center 0| ≤ 1 := hdist_Q x hx 0
    have hv1 : |x 1 - q.center 1| ≤ 1 := hdist_Q x hx 1
    calc |(x 0 - q.center 0) * d0 ((1 - t) • q.center + t • x) + (x 1 - q.center 1) * d1 ((1 - t) • q.center + t • x)|
        ≤ |x 0 - q.center 0| * |d0 ((1 - t) • q.center + t • x)| + |x 1 - q.center 1| * |d1 ((1 - t) • q.center + t • x)| := by
          rw [← abs_mul, ← abs_mul]; exact abs_add_le _ _
      _ ≤ 1 * |d0 ((1 - t) • q.center + t • x)| + 1 * |d1 ((1 - t) • q.center + t • x)| :=
          add_le_add (mul_le_mul_of_nonneg_right hv0 (abs_nonneg _)) (mul_le_mul_of_nonneg_right hv1 (abs_nonneg _))
      _ = G ((1 - t) • q.center + t • x) := by dsimp only [G]; ring
  have hprod_int : Integrable (fun p : (Fin 2 → ℝ) × ℝ => G ((1 - p.2) • q.center + p.2 • p.1))
      ((volume.restrict S).prod (volume.restrict (Set.Icc (4 / 5 : ℝ) 1))) := by
    have hKc : Continuous (fun p : (Fin 2 → ℝ) × ℝ => G ((1 - p.2) • q.center + p.2 • p.1)) :=
      hGc.comp (((continuous_const.sub continuous_snd).smul continuous_const).add (continuous_snd.smul continuous_fst))
    have hcomp := q.closedRegion_isCompact.prod (isCompact_Icc (a := (4 / 5 : ℝ)) (b := 1))
    rw [Measure.prod_restrict]
    exact (hKc.continuousOn.integrableOn_compact hcomp).mono_set
      (Set.prod_mono (fun x hx => q.openRegion_subset_closedRegion hx.1) subset_rfl)
  have hf_int : IntegrableOn (fun x => |f x|) S volume :=
    (hf_c.abs.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set
      (fun x hx => q.openRegion_subset_closedRegion hx.1)
  have hstep1 : ∫ x in S, |f x| ≤ ∫ t in Set.Icc (4 / 5 : ℝ) 1, ∫ x in S, G ((1 - t) • q.center + t • x) := by
    calc ∫ x in S, |f x|
        ≤ ∫ x in S, ∫ t in Set.Icc (4 / 5 : ℝ) 1, G ((1 - t) • q.center + t • x) :=
          setIntegral_mono_on hf_int hprod_int.integral_prod_left hS_meas fun x hx => hpt x hx.1
      _ = ∫ t in Set.Icc (4 / 5 : ℝ) 1, ∫ x in S, G ((1 - t) • q.center + t • x) :=
          integral_integral_swap hprod_int
  let Tset : ℝ → Set (Fin 2 → ℝ) := fun t =>
    {y ∈ q.openRegion | t * (1 / 2 - ε) < |q.canonLocal y a| ∧ |q.canonLocal y a| < t * (1 / 2)}
  have hTset_meas : ∀ t, MeasurableSet (Tset t) := fun t =>
    hQ_meas.inter ((isOpen_lt continuous_const hcan_c.abs).measurableSet.inter (isOpen_lt hcan_c.abs continuous_const).measurableSet)
  have hchg_t : ∀ t ∈ Set.Icc (4 / 5 : ℝ) 1,
      ∫ x in S, G ((1 - t) • q.center + t • x) ≤ (25 / 16 : ℝ) * ∫ y in Tset t, G y := fun t ht => by
    have ht0 : 0 < t := by linarith [ht.1]
    have ht1 : t ≤ 1 := ht.2
    let e := rigidEquiv q.center (signedTilt q.angle)
    have he_mp := rigidEquiv_measurePreserving q.center (signedTilt q.angle)
    have hcan_eq : ∀ z, e.symm z = q.canonLocal z := q.rigidEquiv_signedTilt_symm_eq_canonLocal
    have hpreQ : e ⁻¹' q.openRegion = stdOpenSquare := q.preimage_canon_openRegion
    have hpreS : e ⁻¹' S = {u ∈ stdOpenSquare | 1 / 2 - ε < |u a|} := by
      ext u; simp only [Set.mem_preimage, S, Set.mem_ofPred_eq, ← hcan_eq, e.symm_apply_apply]
      rw [← Set.mem_preimage (f := e), hpreQ]
    have hlin : ∀ u : Fin 2 → ℝ, (1 - t) • q.center + t • e u = e (t • u) := fun u => by
      change (1 - t) • q.center + t • rigidEquiv q.center (signedTilt q.angle) u =
        rigidEquiv q.center (signedTilt q.angle) (t • u)
      rw [rigidEquiv_apply, rigidEquiv_apply]
      ext i; fin_cases i
      · simp only [Fin.zero_eta, Fin.isValue, Pi.add_apply, Pi.smul_apply, smul_eq_mul, vec2_zero]; ring
      · simp only [Fin.mk_one, Fin.isValue, Pi.add_apply, Pi.smul_apply, smul_eq_mul, vec2_one]; ring
    have hL : ∫ x in S, G ((1 - t) • q.center + t • x) = ∫ u in e ⁻¹' S, G (e (t • u)) := by
      have h := he_mp.setIntegral_preimage_emb e.measurableEmbedding (fun x => G ((1 - t) • q.center + t • x)) S
      rw [← h]; exact setIntegral_congr_fun (e.measurable hS_meas) fun u _ => by rw [hlin u]
    let S' : Set (Fin 2 → ℝ) := e ⁻¹' S
    let T' : Set (Fin 2 → ℝ) := e ⁻¹' Tset t
    have hSmul_sub : (t • ·) '' S' ⊆ T' := by
      rintro v ⟨u, hu, rfl⟩
      dsimp only [S'] at hu; rw [hpreS] at hu
      change e (t • u) ∈ Tset t
      have hcanv : q.canonLocal (e (t • u)) = t • u := by rw [← hcan_eq, e.symm_apply_apply]
      refine ⟨(q.mem_regions_iff_canonLocal _).1.mpr ?_, ?_, ?_⟩
      · rw [hcanv]; constructor
        · have h0 := hu.1 0 (Set.mem_univ 0)
          simp only [Pi.smul_apply, smul_eq_mul, Set.mem_Ioo] at h0 ⊢
          rw [abs_lt]; exact ⟨by nlinarith [h0.1], by nlinarith [h0.2]⟩
        · have h1 := hu.1 1 (Set.mem_univ 1)
          simp only [Pi.smul_apply, smul_eq_mul, Set.mem_Ioo] at h1 ⊢
          rw [abs_lt]; exact ⟨by nlinarith [h1.1], by nlinarith [h1.2]⟩
      · rw [hcanv, Pi.smul_apply, smul_eq_mul, abs_mul, abs_of_pos ht0]
        exact mul_lt_mul_of_pos_left hu.2 ht0
      · rw [hcanv, Pi.smul_apply, smul_eq_mul, abs_mul, abs_of_pos ht0]
        have ha := hu.1 a (Set.mem_univ a)
        exact mul_lt_mul_of_pos_left (abs_lt.mpr ha) ht0
    have hsc := Measure.setIntegral_comp_smul_of_pos (μ := (volume : Measure (Fin 2 → ℝ))) (fun v => G (e v)) S' ht0
    simp only [Module.finrank_fin_fun, smul_eq_mul] at hsc
    rw [hL, hsc]
    have hinv_le : (t ^ 2)⁻¹ ≤ 25 / 16 := by
      rw [inv_le_comm₀ (sq_pos_of_pos ht0) (by norm_num : (0 : ℝ) < 25 / 16)]
      nlinarith [ht.1]
    have hR : ∫ y in Tset t, G y = ∫ v in T', G (e v) :=
      (he_mp.setIntegral_preimage_emb e.measurableEmbedding G (Tset t)).symm
    have hmono : ∫ v in t • S', G (e v) ≤ ∫ v in T', G (e v) := by
      refine setIntegral_mono_set ?_ (Eventually.of_forall fun _ => hGnn _) (Eventually.of_forall fun v hv => hSmul_sub hv)
      have hTi : IntegrableOn G (Tset t) volume :=
        (hGc.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set
          (fun y hy => q.openRegion_subset_closedRegion hy.1)
      exact (he_mp.integrableOn_comp_preimage e.measurableEmbedding (s := Tset t)).mpr hTi
    have hnn : 0 ≤ ∫ v in T', G (e v) := setIntegral_nonneg (e.measurable (hTset_meas t)) fun _ _ => hGnn _
    rw [hR]
    calc (t ^ 2)⁻¹ * ∫ v in t • S', G (e v)
        ≤ (t ^ 2)⁻¹ * ∫ v in T', G (e v) := mul_le_mul_of_nonneg_left hmono (by positivity)
      _ ≤ (25 / 16 : ℝ) * ∫ v in T', G (e v) := mul_le_mul_of_nonneg_right hinv_le hnn
  let indT : ℝ × (Fin 2 → ℝ) → ℝ := fun p =>
    if p.1 * (1 / 2 - ε) < |q.canonLocal p.2 a| ∧ |q.canonLocal p.2 a| < p.1 * (1 / 2) then G p.2 else 0
  have hindT_meas : Measurable indT := by
    have hset : MeasurableSet {p : ℝ × (Fin 2 → ℝ) | p.1 * (1 / 2 - ε) < |q.canonLocal p.2 a| ∧ |q.canonLocal p.2 a| < p.1 * (1 / 2)} :=
      (isOpen_lt (continuous_fst.mul continuous_const) (hcan_c.comp continuous_snd).abs).measurableSet.inter
        (isOpen_lt (hcan_c.comp continuous_snd).abs (continuous_fst.mul continuous_const)).measurableSet
    exact (hGc.comp continuous_snd).measurable.ite hset measurable_const
  have hindT_int : Integrable indT ((volume.restrict (Set.Icc (4 / 5 : ℝ) 1)).prod (volume.restrict q.openRegion)) := by
    have hdom : Integrable (fun p : ℝ × (Fin 2 → ℝ) => G p.2)
        ((volume.restrict (Set.Icc (4 / 5 : ℝ) 1)).prod (volume.restrict q.openRegion)) := by
      rw [Measure.prod_restrict]
      exact ((hGc.comp continuous_snd).continuousOn.integrableOn_compact
        ((isCompact_Icc (a := (4 / 5 : ℝ)) (b := 1)).prod q.closedRegion_isCompact)).mono_set
        (Set.prod_mono subset_rfl q.openRegion_subset_closedRegion)
    refine hdom.mono' hindT_meas.aestronglyMeasurable (Eventually.of_forall fun p => ?_)
    dsimp only [indT]; split_ifs
    · rw [Real.norm_eq_abs, abs_of_nonneg (hGnn p.2)]
    · rw [norm_zero]; exact hGnn p.2
  have hstep2 : ∫ t in Set.Icc (4 / 5 : ℝ) 1, ∫ x in S, G ((1 - t) • q.center + t • x) ≤
      (25 / 16 : ℝ) * ∫ t in Set.Icc (4 / 5 : ℝ) 1, ∫ y in q.openRegion, indT (t, y) := by
    rw [← integral_const_mul]
    refine setIntegral_mono_on hprod_int.integral_prod_right (hindT_int.integral_prod_left.const_mul _) measurableSet_Icc fun t ht => ?_
    refine (hchg_t t ht).trans_eq ?_
    congr 1
    rw [← integral_indicator (hTset_meas t), ← integral_indicator hQ_meas]
    congr 1; funext y
    by_cases hy : y ∈ q.openRegion
    · rw [Set.indicator_of_mem hy]
      by_cases hc : t * (1 / 2 - ε) < |q.canonLocal y a| ∧ |q.canonLocal y a| < t * (1 / 2)
      · have hmem : y ∈ Tset t := ⟨hy, hc⟩
        rw [Set.indicator_of_mem hmem]; dsimp only [indT]; split_ifs; rfl
      · have hnot : y ∉ Tset t := fun h => hc h.2
        rw [Set.indicator_of_notMem hnot]; dsimp only [indT]; split_ifs; rfl
    · have hnot : y ∉ Tset t := fun h => hy h.1
      rw [Set.indicator_of_notMem hy, Set.indicator_of_notMem hnot]
  have hswapT := integral_integral_swap (f := fun t y => indT (t, y)) hindT_int
  rw [hswapT] at hstep2
  have hslice_y : ∀ y ∈ q.openRegion, ∫ t in Set.Icc (4 / 5 : ℝ) 1, indT (t, y) ≤ (5 * ε) * G y := fun y hy => by
    let r : ℝ := |q.canonLocal y a|
    have hr_lt : r < 1 / 2 := by
      have h := (q.mem_regions_iff_canonLocal y).1.mp hy
      fin_cases a; exact h.1; exact h.2
    have hr_nn : 0 ≤ r := abs_nonneg _
    let I : Set ℝ := Set.Icc (2 * r) (r / (1 / 2 - ε))
    have hpt_t : ∀ t ∈ Set.Icc (4 / 5 : ℝ) 1, indT (t, y) ≤ I.indicator (fun _ => G y) t := fun t _ => by
      dsimp only [indT]
      split_ifs with hc
      · have hmem : t ∈ I := ⟨by linarith [hc.2], (le_div_iff₀ (by linarith : (0 : ℝ) < 1 / 2 - ε)).mpr (by linarith [hc.1])⟩
        rw [Set.indicator_of_mem hmem]
      · exact Set.indicator_nonneg (fun _ _ => hGnn y) t
    have hi1 : IntegrableOn (fun t => indT (t, y)) (Set.Icc (4 / 5 : ℝ) 1) volume := by
      have hdom : IntegrableOn (fun _ : ℝ => G y) (Set.Icc (4 / 5 : ℝ) 1) volume :=
        integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)
      refine hdom.mono' (hindT_meas.comp (measurable_id.prodMk measurable_const)).aestronglyMeasurable (Eventually.of_forall fun t => ?_)
      dsimp only [indT]; split_ifs
      · rw [Real.norm_eq_abs, abs_of_nonneg (hGnn y)]
      · rw [norm_zero]; exact hGnn y
    have hi2 : IntegrableOn (I.indicator (fun _ => G y)) (Set.Icc (4 / 5 : ℝ) 1) volume :=
      (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).indicator isClosed_Icc.measurableSet
    calc ∫ t in Set.Icc (4 / 5 : ℝ) 1, indT (t, y)
        ≤ ∫ t in Set.Icc (4 / 5 : ℝ) 1, I.indicator (fun _ => G y) t := setIntegral_mono_on hi1 hi2 measurableSet_Icc hpt_t
      _ ≤ ∫ t : ℝ, I.indicator (fun _ => G y) t :=
          setIntegral_le_integral ((integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).integrable_indicator isClosed_Icc.measurableSet)
            (Eventually.of_forall fun t => Set.indicator_nonneg (fun _ _ => hGnn y) t)
      _ = (volume I).toReal * G y := by
          rw [integral_indicator isClosed_Icc.measurableSet, setIntegral_const, Measure.real, smul_eq_mul]
      _ ≤ (5 * ε) * G y := by
          refine mul_le_mul_of_nonneg_right ?_ (hGnn y)
          dsimp only [I]; rw [Real.volume_Icc]
          have hlen : r / (1 / 2 - ε) - 2 * r ≤ 5 * ε := by
            have hden : (2 / 5 : ℝ) ≤ 1 / 2 - ε := by linarith
            have hne : (1 / 2 : ℝ) - ε ≠ 0 := by linarith
            have h1 : r / (1 / 2 - ε) - 2 * r = (2 * ε * r) / (1 / 2 - ε) := by
              apply mul_right_cancel₀ hne
              rw [sub_mul, div_mul_cancel₀ _ hne, div_mul_cancel₀ _ hne]; ring
            rw [h1, div_le_iff₀ (by linarith)]
            nlinarith
          calc (ENNReal.ofReal (r / (1 / 2 - ε) - 2 * r)).toReal
              ≤ (ENNReal.ofReal (5 * ε)).toReal :=
                ENNReal.toReal_mono ENNReal.ofReal_ne_top (ENNReal.ofReal_le_ofReal hlen)
            _ = 5 * ε := ENNReal.toReal_ofReal (by positivity)
  have htot : ∫ y in q.openRegion, ∫ t in Set.Icc (4 / 5 : ℝ) 1, indT (t, y) ≤ (5 * ε) * ∫ y in q.openRegion, G y := by
    rw [← integral_const_mul]
    exact setIntegral_mono_on hindT_int.integral_prod_right
      (((hGc.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion).const_mul _)
      hQ_meas hslice_y
  have hcomb : ∫ x in S, |f x| ≤ (125 / 16 : ℝ) * ε * ∫ y in q.openRegion, G y := by
    have := hstep1.trans hstep2
    have hmul := mul_le_mul_of_nonneg_left htot (by norm_num : (0 : ℝ) ≤ 25 / 16)
    linarith
  have hG_int_nn : 0 ≤ ∫ y in q.openRegion, G y := setIntegral_nonneg hQ_meas fun _ _ => hGnn _
  calc (1 / ε) * ∫ x in S, |f x|
      ≤ (1 / ε) * ((125 / 16 : ℝ) * ε * ∫ y in q.openRegion, G y) := mul_le_mul_of_nonneg_left hcomb (by positivity)
    _ = (125 / 16 : ℝ) * ∫ y in q.openRegion, G y := by field_simp [hε0.ne']
    _ ≤ 16 * ∫ y in q.openRegion, G y := by linarith

/-- 1D image measure bound: for any measurable `A ⊆ ℝ` and `C¹` map `g : ℝ → ℝ` with
derivative `g'`, `volume (g '' A) ≤ ∫⁻ x in A, ENNReal.ofReal |g' x|`. -/
theorem volume_image_le_lintegral_abs_deriv {g g' : ℝ → ℝ} {A : Set ℝ} (hA : MeasurableSet A)
    (hg : ∀ x ∈ A, HasDerivAt g (g' x) x) :
    volume (g '' A) ≤ ∫⁻ x in A, ENNReal.ofReal |g' x| := by
  let f' : ℝ → (ℝ →L[ℝ] ℝ) := fun x => ContinuousLinearMap.smulRight (1 : ℝ →L[ℝ] ℝ) (g' x)
  have hf' : ∀ x ∈ A, HasFDerivWithinAt g (f' x) A x := fun x hx => (hg x hx).hasFDerivAt.hasFDerivWithinAt
  have h := MeasureTheory.addHaar_image_le_lintegral_abs_det_fderiv (μ := (volume : Measure ℝ)) hA hf'
  refine h.trans_eq ?_
  refine setLIntegral_congr_fun hA fun x _ => ?_
  congr 2
  have hdet : (f' x).det = g' x := by
    dsimp only [f']
    rw [ContinuousLinearMap.det]
    have h1 : (ContinuousLinearMap.smulRight (1 : ℝ →L[ℝ] ℝ) (g' x)).toLinearMap = g' x • LinearMap.id := by
      ext; simp [smul_eq_mul, mul_comm]
    rw [h1, LinearMap.det_smul, LinearMap.det_id, Module.finrank_self, pow_one, mul_one]
  rw [hdet]

/-- Any `smoothTileField` vanishes whenever `x 0 ≤ -1` or `x 1 ≤ -1`. -/
theorem smoothTileField_zero_of_coord_le_neg1 {L : ℝ} (P : Packing L)
    (w : ℝ → ℝ) {x : Fin 2 → ℝ} (hx : x 0 ≤ -1 ∨ x 1 ≤ -1) :
    smoothTileField P w x = 0 := by
  rw [smoothTileField_eq_sum]
  refine Finset.sum_eq_zero fun q hq => ?_
  have h0 : ∫ y in q.openRegion, mol2D (1 / 20) (x - y) = 0 := by
    refine setIntegral_eq_zero_of_forall_eq_zero fun y hy => ?_
    rcases P.inBox q hq y hy with ⟨hy0l, _, hy1l, _⟩
    have hge : (1 / 20 : ℝ) ^ 2 ≤ (x - y) 0 ^ 2 + (x - y) 1 ^ 2 := by
      simp only [Pi.sub_apply]
      rcases hx with h | h <;> nlinarith
    exact mol2D_zero_of_normSq_ge (by norm_num) hge
  rw [h0, mul_zero]

/-! ## Section 3: Unified Axial Flow Definitions and Liouville Bad-Set Bound -/

/-- Coordinate pair `ptAx 0 s y = (s, y)`, `ptAx 1 s x = (x, s)`. -/
def ptAx (ax : Fin 2) (s y : ℝ) : Fin 2 → ℝ :=
  if ax = 0 then vec2 s y else vec2 y s

private theorem hasDerivAt_vec2' {f g : ℝ → ℝ} {f' g' t : ℝ}
    (hf : HasDerivAt f f' t) (hg : HasDerivAt g g' t) :
    HasDerivAt (fun s => vec2 (f s) (g s)) (vec2 f' g') t := by
  rw [hasDerivAt_iff_hasFDerivAt]
  have hpi : HasFDerivAt (fun s (i : Fin 2) => if i = 0 then f s else g s)
      (ContinuousLinearMap.pi fun i : Fin 2 =>
        if i = 0 then ContinuousLinearMap.toSpanSingleton ℝ f' else ContinuousLinearMap.toSpanSingleton ℝ g') t :=
    hasFDerivAt_pi.mpr fun i => by fin_cases i; exact hf.hasFDerivAt; exact hg.hasFDerivAt
  have hfn : (fun s => vec2 (f s) (g s)) = fun s (i : Fin 2) => if i = 0 then f s else g s :=
    funext fun s => funext fun i => by fin_cases i <;> rfl
  have hL : ContinuousLinearMap.pi (fun i : Fin 2 =>
      if i = 0 then ContinuousLinearMap.toSpanSingleton ℝ f' else ContinuousLinearMap.toSpanSingleton ℝ g') =
      ContinuousLinearMap.toSpanSingleton ℝ (vec2 f' g') := by
    ext i; fin_cases i <;> simp [vec2]
  rw [hfn, ← hL]; exact hpi

/-- Measurable equivalence version of `ptAx ax`. -/
def ptAxEquiv (ax : Fin 2) : (ℝ × ℝ) ≃ᵐ (Fin 2 → ℝ) :=
  if ax = 0 then fin2EquivProd.symm else MeasurableEquiv.prodComm.trans fin2EquivProd.symm

theorem ptAxEquiv_apply (ax : Fin 2) (p : ℝ × ℝ) : ptAxEquiv ax p = ptAx ax p.1 p.2 := by
  fin_cases ax <;> ext i <;> fin_cases i <;> rfl

theorem ptAxEquiv_measurePreserving (ax : Fin 2) :
    MeasurePreserving (ptAxEquiv ax) volume volume := by
  fin_cases ax
  · simp only [Fin.zero_eta, Fin.isValue, ptAxEquiv, ↓reduceIte]
    exact fin2EquivProd_measurePreserving.symm
  · simp only [Fin.mk_one, Fin.isValue, ptAxEquiv, Fin.reduceEq, ↓reduceIte]
    exact fin2EquivProd_measurePreserving.symm.comp Measure.measurePreserving_swap

/-- Transverse axis `transAx 0 = 1`, `transAx 1 = 0`. -/
def transAx (ax : Fin 2) : Fin 2 := if ax = 0 then 1 else 0

/-- Axial flow velocity `wAx 0 = wH_tau`, `wAx 1 = wV_tau`. -/
def wAx {L : ℝ} (P : Packing L) (τ : ℝ) (ax : Fin 2) (s y : ℝ) : ℝ :=
  if ax = 0 then wH_tau P τ s y else wV_tau P τ s y

/-- Axial flow transverse derivative `wyAx 0 = wHy_tau`, `wyAx 1 = wVx_tau`. -/
def wyAx {L : ℝ} (P : Packing L) (τ : ℝ) (ax : Fin 2) (s y : ℝ) : ℝ :=
  if ax = 0 then wHy_tau P τ s y else wVx_tau P τ s y

/-- Axial forward characteristic flow `flowAx 0 = flowH`, `flowAx 1 = flowV`. -/
def flowAx {L : ℝ} (P : Packing L) (τ : ℝ) (ax : Fin 2) (s y₀ : ℝ) : ℝ :=
  flow1D (wAx P τ ax) (-2) s y₀

/-- Axial forward flow Jacobian `jacAx 0 = jacH`, `jacAx 1 = jacV`. -/
def jacAx {L : ℝ} (P : Packing L) (τ : ℝ) (ax : Fin 2) (s y₀ : ℝ) : ℝ :=
  flow1DJac (wAx P τ ax) (wyAx P τ ax) (-2) s y₀

/-- Axial backward initial label `initAx 0 s y = y0Tau s y`, `initAx 1 s x = x0Tau x s`. -/
def initAx {L : ℝ} (P : Packing L) (τ : ℝ) (ax : Fin 2) (s y : ℝ) : ℝ :=
  flow1D (wAx P τ ax) s (-2) y

/-- Initial labels where the integrated transverse velocity derivative reaches `1/2`. -/
def badJacAx {L : ℝ} (P : Packing L) (τ : ℝ) (ax : Fin 2) : Set ℝ :=
  {y₀ : ℝ | 1 / 2 ≤ ∫ s in (-2 : ℝ)..(L + 2), |wyAx P τ ax s (flowAx P τ ax s y₀)|}

/-- Initial labels whose characteristic encounters smoothed tilt `≥ τ / 2`. -/
def badTiltAx {L : ℝ} (P : Packing L) (τ : ℝ) (ax : Fin 2) : Set ℝ :=
  {y₀ : ℝ | ∃ s ∈ Set.Icc (-2 : ℝ) (L + 2), τ / 2 ≤ sTildeAlpha P (2 * τ) (ptAx ax s (flowAx P τ ax s y₀))}

/-- Initial labels whose characteristic hits the horizontal or vertical walls `{0, L}`. -/
def badBdryAx {L : ℝ} (P : Packing L) (τ : ℝ) (ax : Fin 2) : Set ℝ :=
  (fun s => initAx P τ ax s 0) '' Set.Icc (-2 : ℝ) (L + 2) ∪
  (fun s => initAx P τ ax s L) '' Set.Icc (-2 : ℝ) (L + 2)

/-- Combined bad initial set `badSetAx = badJacAx ∪ badTiltAx ∪ badBdryAx`. -/
def badSetAx {L : ℝ} (P : Packing L) (τ : ℝ) (ax : Fin 2) : Set ℝ :=
  badJacAx P τ ax ∪ badTiltAx P τ ax ∪ badBdryAx P τ ax

/-- Evolved bad slice set `EbadAx P τ ax x = flowAx(x, badSetAx)`. -/
def EbadAx {L : ℝ} (P : Packing L) (τ : ℝ) (ax : Fin 2) (x : ℝ) : Set ℝ :=
  (flowAx P τ ax x) '' badSetAx P τ ax

private theorem exp_half_bounds :
    (1 / 2 : ℝ) ≤ Real.exp (-(1 / 2 : ℝ)) ∧ Real.exp (-(1 / 2 : ℝ)) ≤ 2 / 3 ∧ Real.exp (1 / 2 : ℝ) ≤ 2 := by
  have hlo : (3 / 2 : ℝ) ≤ Real.exp (1 / 2 : ℝ) := by linarith [Real.add_one_le_exp (1 / 2 : ℝ)]
  have hneg_lo : (1 / 2 : ℝ) ≤ Real.exp (-(1 / 2 : ℝ)) := by linarith [Real.add_one_le_exp (-(1 / 2 : ℝ))]
  have hinv : Real.exp (-(1 / 2 : ℝ)) = (Real.exp (1 / 2 : ℝ))⁻¹ := Real.exp_neg _
  have hp : 0 < Real.exp (1 / 2 : ℝ) := Real.exp_pos _
  have hneg_hi : Real.exp (-(1 / 2 : ℝ)) ≤ 2 / 3 := by
    rw [hinv, inv_le_comm₀ hp (by norm_num : (0 : ℝ) < 2 / 3)]; linarith
  have hhi : Real.exp (1 / 2 : ℝ) ≤ 2 := by
    have h1 : (1 / 2 : ℝ) ≤ (Real.exp (1 / 2 : ℝ))⁻¹ := hinv ▸ hneg_lo
    have h2 := (le_inv_comm₀ (by norm_num : (0 : ℝ) < 1 / 2) hp).mp h1
    linarith
  exact ⟨hneg_lo, hneg_hi, hhi⟩

/-- Liouville bad-set measure bound: for both axes `ax ∈ {0, 1}`, `badSetAx` and `EbadAx x`
are measurable with `volume (badSetAx P τ ax) ≤ C_fl * D / τ`,
`volume (EbadAx P τ ax x) ≤ (C_fl + 12 * C_con) * D / τ` for all `x ∈ [0, L]`,
and every good initial label `y₀ ∉ badSetAx` satisfies `jacAx ∈ [1/2, 2]` and
`sTildeAlpha (2 τ) < τ / 2` along `[-2, L + 2]`. -/
theorem badSets_and_liouville {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) (ax : Fin 2) :
    let D := wastedArea P
    MeasurableSet (badSetAx P τ ax) ∧
    volume (badSetAx P τ ax) ≤ ENNReal.ofReal (C_fl * D / τ) ∧
    (∀ x ∈ Set.Icc (0 : ℝ) L,
      MeasurableSet (EbadAx P τ ax x) ∧
      volume (EbadAx P τ ax x) ≤ ENNReal.ofReal ((C_fl + 12 * C_con) * D / τ)) ∧
    (∀ y₀ ∉ badSetAx P τ ax, ∀ s ∈ Set.Icc (-2 : ℝ) (L + 2),
      (1 / 2 : ℝ) ≤ jacAx P τ ax s y₀ ∧ jacAx P τ ax s y₀ ≤ 2 ∧
      sTildeAlpha P (2 * τ) (ptAx ax s (flowAx P τ ax s y₀)) < τ / 2) := by
  intro D
  have hvh := vTau_hTau_props hL hτ0 hτ1 P
  have hode := wHV_tau_ode_hyps hL hτ0 hτ1 P
  have hM := hode.1; have hH := hode.2.1; have hV := hode.2.2
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hC2_nn : 0 ≤ C_con := C_con_pos.le
  have hw_hyps : Continuous (Function.uncurry (wAx P τ ax)) ∧ Continuous (Function.uncurry (wyAx P τ ax)) ∧
      (∀ t y, |wAx P τ ax t y| ≤ 3 * τ) ∧
      (∀ t y, HasDerivAt (wAx P τ ax t) (wyAx P τ ax t y) y) ∧
      (∀ t y, |wyAx P τ ax t y| ≤ 60 * K1_mol2D * τ) ∧
      (∀ t y₁ y₂, |wyAx P τ ax t y₁ - wyAx P τ ax t y₂| ≤ (1200 * K2_mol2D * τ) * |y₁ - y₂|) := by
    fin_cases ax
    · have hw0 : wAx P τ ((fun i => i) ⟨0, by decide⟩) = wH_tau P τ := funext fun _ => funext fun _ => rfl
      have hwy0 : wyAx P τ ((fun i => i) ⟨0, by decide⟩) = wHy_tau P τ := funext fun _ => funext fun _ => rfl
      rw [hw0, hwy0]; exact hH
    · have hw1 : wAx P τ ((fun i => i) ⟨1, by decide⟩) = wV_tau P τ := funext fun _ => funext fun _ => rfl
      have hwy1 : wyAx P τ ((fun i => i) ⟨1, by decide⟩) = wVx_tau P τ := funext fun _ => funext fun _ => rfl
      rw [hw1, hwy1]; exact hV
  have hw_lip : ∀ t y₁ y₂, |wAx P τ ax t y₁ - wAx P τ ax t y₂| ≤ (60 * K1_mol2D * τ) * |y₁ - y₂| := fun t y₁ y₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun y _ => (hw_hyps.2.2.2.1 t y).differentiableAt)
      (fun y _ => by rw [(hw_hyps.2.2.2.1 t y).deriv, Real.norm_eq_abs]; exact hw_hyps.2.2.2.2.1 t y)
      convex_univ (Set.mem_univ y₂) (Set.mem_univ y₁)
    simpa [Real.norm_eq_abs] using h
  have hsg := flow1D_semigroup_and_lip hw_hyps.1 hM.1 hM.2.2.1 hw_hyps.2.2.1 hw_lip
  have hvar := flow1D_variational_derivs hw_hyps.1 hw_hyps.2.1 hM.1 hM.2.2.1 hM.2.2.2
    hw_hyps.2.2.1 hw_hyps.2.2.2.1 hw_hyps.2.2.2.2.1 hw_hyps.2.2.2.2.2
  have hcov := flow1D_changeOfVariables_and_liouville hw_hyps.1 hw_hyps.2.1 hM.1 hM.2.2.1 hM.2.2.2
    hw_hyps.2.2.1 hw_hyps.2.2.2.1 hw_hyps.2.2.2.2.1 hw_hyps.2.2.2.2.2
  have hpt_e := ptAxEquiv_measurePreserving ax
  have hpt_mp : MeasurePreserving (fun p : ℝ × ℝ => ptAx ax p.1 p.2) volume volume := by
    have hfn : (fun p : ℝ × ℝ => ptAx ax p.1 p.2) = ptAxEquiv ax := funext fun p => (ptAxEquiv_apply ax p).symm
    rw [hfn]; exact hpt_e
  have hpt_cont : Continuous (fun p : ℝ × ℝ => ptAx ax p.1 p.2) := by
    fin_cases ax
    · exact continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
    · exact continuous_pi fun i => by fin_cases i; exact continuous_snd; exact continuous_fst
  have hflow_c : Continuous (fun p : ℝ × ℝ => flowAx P τ ax p.1 p.2) := hsg.2.2.2.2.1 (-2)
  have hinit_c : Continuous (fun p : ℝ × ℝ => initAx P τ ax p.1 p.2) := hsg.2.2.2.2.2 (-2)
  have hflow_s : ∀ y₀ : ℝ, Continuous (fun s => flowAx P τ ax s y₀) := fun y₀ => by
    have h1 := hflow_c.comp (continuous_id.prodMk (continuous_const (y := y₀)))
    exact h1
  have hflow_y : ∀ s : ℝ, Continuous (fun y₀ => flowAx P τ ax s y₀) := fun s => by
    have h1 := hflow_c.comp ((continuous_const (y := s)).prodMk continuous_id)
    exact h1
  have hinit_s : ∀ c : ℝ, Continuous (fun s => initAx P τ ax s c) := fun c => by
    have h1 := hinit_c.comp (continuous_id.prodMk (continuous_const (y := c)))
    exact h1
  have hinit_y : ∀ x : ℝ, Continuous (fun y => initAx P τ ax x y) := fun x => by
    have h1 := hinit_c.comp ((continuous_const (y := x)).prodMk continuous_id)
    exact h1
  have hwy_L1 : Integrable (fun p : ℝ × ℝ => |wyAx P τ ax p.1 p.2|) volume ∧
      ∫ p : ℝ × ℝ, |wyAx P τ ax p.1 p.2| ≤ 12 * C_con * D := by
    have ha_idx : ∃ a : Fin 2, ∀ p : ℝ × ℝ, |wyAx P τ ax p.1 p.2| = |vTauField_d1 P τ a (ptAx ax p.1 p.2)| := by
      fin_cases ax
      · exact ⟨1, fun _ => rfl⟩
      · exact ⟨0, fun _ => by simp [wyAx, wVx_tau, ptAx, abs_neg]⟩
    rcases ha_idx with ⟨a, ha⟩
    have heq : (fun p : ℝ × ℝ => |wyAx P τ ax p.1 p.2|) = fun p => |vTauField_d1 P τ a (ptAxEquiv ax p)| :=
      funext fun p => by rw [ptAxEquiv_apply, ha p]
    rw [heq]
    refine ⟨hpt_e.integrable_comp_of_integrable (hvh.1.2.2.2.2.2.2.2.2.1 a).1.abs, ?_⟩
    rw [hpt_e.integral_comp' (g := fun x => |vTauField_d1 P τ a x|)]
    exact (hvh.1.2.2.2.2.2.2.2.2.1 a).2
  have hw_c : Continuous (fun p : ℝ × ℝ => wAx P τ ax p.1 p.2) := hw_hyps.1
  have hwy_c : Continuous (fun p : ℝ × ℝ => |wyAx P τ ax p.1 p.2|) := hw_hyps.2.1.abs
  have hA_cont : Continuous (fun y₀ : ℝ => ∫ s in (-2 : ℝ)..(L + 2), |wyAx P τ ax s (flowAx P τ ax s y₀)|) := by
    refine intervalIntegral.continuous_of_dominated_interval (bound := fun _ => 60 * K1_mol2D * τ)
      (fun y₀ => by have h1 := hwy_c.comp (continuous_id.prodMk (hflow_s y₀)); exact h1.aestronglyMeasurable)
      (fun y₀ => Eventually.of_forall fun s _ => by rw [Real.norm_eq_abs, abs_abs]; exact hw_hyps.2.2.2.2.1 s _)
      intervalIntegrable_const
      (Eventually.of_forall fun s _ => by have h1 := hwy_c.comp ((continuous_const (y := s)).prodMk (hflow_y s)); exact h1)
  have hJac_meas : MeasurableSet (badJacAx P τ ax) := (isClosed_le continuous_const hA_cont).measurableSet
  have hTilt_meas : MeasurableSet (badTiltAx P τ ax) := by
    have hsT_c : Continuous (sTildeAlpha P (2 * τ)) := (rhoLambda_majorant_props hL hτ0 P).2.2.2.1.1
    have hF_c : Continuous (fun p : ℝ × ℝ => sTildeAlpha P (2 * τ) (ptAx ax p.1 (flowAx P τ ax p.1 p.2))) :=
      hsT_c.comp (hpt_cont.comp (continuous_fst.prodMk hflow_c))
    have hclosed : IsClosed (badTiltAx P τ ax) := by
      rw [← isSeqClosed_iff_isClosed]
      intro u y₀ hu hlim
      choose s hsI hsge using hu
      rcases (isCompact_Icc (a := (-2 : ℝ)) (b := L + 2)).isSeqCompact hsI with ⟨s₀, hs₀I, φ, hφ_mono, hφ_lim⟩
      refine ⟨s₀, hs₀I, ?_⟩
      have hpair : Tendsto (fun n => (s (φ n), u (φ n))) atTop (𝓝 (s₀, y₀)) :=
        hφ_lim.prodMk_nhds (hlim.comp hφ_mono.tendsto_atTop)
      have htend := (hF_c.continuousAt (x := (s₀, y₀))).tendsto.comp hpair
      exact ge_of_tendsto htend (Eventually.of_forall fun n => hsge (φ n))
    exact hclosed.measurableSet
  have hBdry_meas : MeasurableSet (badBdryAx P τ ax) :=
    ((isCompact_Icc.image (hinit_s 0)).isClosed.measurableSet).union
      ((isCompact_Icc.image (hinit_s L)).isClosed.measurableSet)
  have hBad_meas : MeasurableSet (badSetAx P τ ax) := (hJac_meas.union hTilt_meas).union hBdry_meas
  have hJ_good : ∀ y₀ ∉ badJacAx P τ ax, ∀ s ∈ Set.Icc (-2 : ℝ) (L + 2),
      (1 / 2 : ℝ) ≤ jacAx P τ ax s y₀ ∧ jacAx P τ ax s y₀ ≤ 2 := fun y₀ hy₀ s hs => by
    have hlt : ∫ t in (-2 : ℝ)..(L + 2), |wyAx P τ ax t (flowAx P τ ax t y₀)| < 1 / 2 := by
      simpa [badJacAx] using hy₀
    have habs_int : |∫ t in (-2 : ℝ)..s, wyAx P τ ax t (flowAx P τ ax t y₀)| ≤ 1 / 2 := by
      have hci : IntervalIntegrable (fun t => |wyAx P τ ax t (flowAx P τ ax t y₀)|) volume (-2) (L + 2) := by
        have h1 := hwy_c.comp (continuous_id.prodMk (hflow_s y₀))
        exact h1.intervalIntegrable _ _
      have h1 : |∫ t in (-2 : ℝ)..s, wyAx P τ ax t (flowAx P τ ax t y₀)| ≤
          ∫ t in (-2 : ℝ)..s, |wyAx P τ ax t (flowAx P τ ax t y₀)| :=
        intervalIntegral.abs_integral_le_integral_abs hs.1
      have h2 : ∫ t in (-2 : ℝ)..s, |wyAx P τ ax t (flowAx P τ ax t y₀)| ≤
          ∫ t in (-2 : ℝ)..(L + 2), |wyAx P τ ax t (flowAx P τ ax t y₀)| := by
        rw [intervalIntegral.integral_of_le hs.1, intervalIntegral.integral_of_le (by linarith : (-2 : ℝ) ≤ L + 2)]
        exact setIntegral_mono_set hci.1 (Eventually.of_forall fun _ => abs_nonneg _)
          (Eventually.of_forall fun t ht => ⟨ht.1, ht.2.trans hs.2⟩)
      linarith
    rcases abs_le.mp habs_int with ⟨hlo, hhi⟩
    unfold jacAx flow1DJac
    exact ⟨exp_half_bounds.1.trans (Real.exp_le_exp.mpr hlo), (Real.exp_le_exp.mpr hhi).trans exp_half_bounds.2.2⟩
  -- Bound 1: exponential FTC bound on `volume (badJacAx P τ ax) ≤ 36 C_con D`
  have hVol_Jac : volume (badJacAx P τ ax) ≤ ENNReal.ofReal (36 * C_con * D) := by
    have hpt_exp : ∀ y₀ : ℝ,
        ENNReal.ofReal (1 - Real.exp (-(∫ s in (-2 : ℝ)..(L + 2), |wyAx P τ ax s (flowAx P τ ax s y₀)|))) ≤
          ∫⁻ s in Set.Icc (-2 : ℝ) (L + 2), ENNReal.ofReal (jacAx P τ ax s y₀ * |wyAx P τ ax s (flowAx P τ ax s y₀)|) := fun y₀ => by
      let f : ℝ → ℝ := fun s => |wyAx P τ ax s (flowAx P τ ax s y₀)|
      let A : ℝ → ℝ := fun x => ∫ s in (-2 : ℝ)..x, f s
      have hf_c : Continuous f := by
        have h1 := hwy_c.comp (continuous_id.prodMk (hflow_s y₀))
        exact h1
      have hA_deriv : ∀ x : ℝ, HasDerivAt A (f x) x := fun x =>
        intervalIntegral.integral_hasDerivAt_right (hf_c.intervalIntegrable _ _) (hf_c.stronglyMeasurableAtFilter volume (𝓝 x)) hf_c.continuousAt
      have hF_deriv : ∀ x : ℝ, HasDerivAt (fun t => 1 - Real.exp (-A t)) (Real.exp (-A x) * f x) x := fun x => by
        have h1 := ((Real.hasDerivAt_exp (-A x)).comp x (hA_deriv x).neg)
        have h2 := (hasDerivAt_const x (1 : ℝ)).sub h1
        exact h2.congr_deriv (by ring)
      have hF_ci : IntervalIntegrable (fun x => Real.exp (-A x) * f x) volume (-2) (L + 2) :=
        ((Real.continuous_exp.comp (continuous_iff_continuousAt.mpr fun x => (hA_deriv x).continuousAt).neg).mul hf_c).intervalIntegrable _ _
      have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun x _ => hF_deriv x) hF_ci
      have hA0 : A (-2) = 0 := intervalIntegral.integral_same
      have hlhs : 1 - Real.exp (-A (L + 2)) = ∫ s in Set.Icc (-2 : ℝ) (L + 2), Real.exp (-A s) * f s := by
        rw [hA0, neg_zero, Real.exp_zero, sub_self, sub_zero] at hftc
        rw [← hftc, intervalIntegral.integral_of_le (by linarith : (-2 : ℝ) ≤ L + 2), ← integral_Icc_eq_integral_Ioc]
      have hF_ci_icc : IntegrableOn (fun x => Real.exp (-A x) * f x) (Set.Icc (-2 : ℝ) (L + 2)) volume := by
        rw [IntegrableOn, ← Measure.restrict_congr_set Ioc_ae_eq_Icc]; exact hF_ci.1
      rw [hlhs, ofReal_integral_eq_lintegral_ofReal hF_ci_icc
        (Eventually.of_forall fun s => mul_nonneg (Real.exp_pos _).le (abs_nonneg _))]
      refine setLIntegral_mono' measurableSet_Icc fun s hs => ENNReal.ofReal_le_ofReal ?_
      refine mul_le_mul_of_nonneg_right ?_ (abs_nonneg _)
      have hle_A : -A s ≤ ∫ t in (-2 : ℝ)..s, wyAx P τ ax t (flowAx P τ ax t y₀) := by
        have h1 := intervalIntegral.abs_integral_le_integral_abs (μ := volume) hs.1 (f := fun t => wyAx P τ ax t (flowAx P τ ax t y₀))
        linarith [(abs_le.mp h1).1]
      exact Real.exp_le_exp.mpr hle_A
    have hm_prod : Measurable (fun p : ℝ × ℝ => ENNReal.ofReal (jacAx P τ ax p.2 p.1 * |wyAx P τ ax p.2 (flowAx P τ ax p.2 p.1)|)) := by
      have hJ_c : Continuous (fun p : ℝ × ℝ => jacAx P τ ax p.2 p.1) := by
        have hrew : (fun p : ℝ × ℝ => jacAx P τ ax p.2 p.1) =
            fun p => (flow1DJac (wAx P τ ax) (wyAx P τ ax) p.2 (-2) (flowAx P τ ax p.2 p.1))⁻¹ :=
          funext fun p => by unfold jacAx flowAx; rw [hvar.2.2.2.1, inv_inv]
        rw [hrew]
        exact ((hvar.2.2.2.2.2 (-2)).comp (continuous_snd.prodMk (hflow_c.comp continuous_swap))).inv₀ fun _ => (hvar.1 _ _ _).ne'
      exact ENNReal.measurable_ofReal.comp (hJ_c.measurable.mul (hwy_c.comp (continuous_snd.prodMk (hflow_c.comp continuous_swap))).measurable)
    have hmarkov : ENNReal.ofReal (1 / 3 : ℝ) * volume (badJacAx P τ ax) ≤
        ∫⁻ y₀ : ℝ, ENNReal.ofReal (1 - Real.exp (-(∫ s in (-2 : ℝ)..(L + 2), |wyAx P τ ax s (flowAx P τ ax s y₀)|))) := by
      calc ENNReal.ofReal (1 / 3 : ℝ) * volume (badJacAx P τ ax)
          = ∫⁻ _y₀ in badJacAx P τ ax, ENNReal.ofReal (1 / 3 : ℝ) := by rw [setLIntegral_const]
        _ ≤ ∫⁻ y₀ in badJacAx P τ ax, ENNReal.ofReal (1 - Real.exp (-(∫ s in (-2 : ℝ)..(L + 2), |wyAx P τ ax s (flowAx P τ ax s y₀)|))) := by
            refine setLIntegral_mono' hJac_meas fun y₀ hy₀ => ENNReal.ofReal_le_ofReal ?_
            have h1 : Real.exp (-(∫ s in (-2 : ℝ)..(L + 2), |wyAx P τ ax s (flowAx P τ ax s y₀)|)) ≤ Real.exp (-(1 / 2 : ℝ)) :=
              Real.exp_le_exp.mpr (by linarith [show (1 / 2 : ℝ) ≤ _ from hy₀])
            linarith [exp_half_bounds.2.1]
        _ ≤ ∫⁻ y₀ : ℝ, ENNReal.ofReal (1 - Real.exp (-(∫ s in (-2 : ℝ)..(L + 2), |wyAx P τ ax s (flowAx P τ ax s y₀)|))) :=
            setLIntegral_le_lintegral _ _
    have hswap : ∫⁻ y₀ : ℝ, ∫⁻ s in Set.Icc (-2 : ℝ) (L + 2), ENNReal.ofReal (jacAx P τ ax s y₀ * |wyAx P τ ax s (flowAx P τ ax s y₀)|) ≤
        ENNReal.ofReal (12 * C_con * D) := by
      rw [lintegral_lintegral_swap hm_prod.aemeasurable]
      have hinner : ∀ s : ℝ, ∫⁻ y₀ : ℝ, ENNReal.ofReal (jacAx P τ ax s y₀ * |wyAx P τ ax s (flowAx P τ ax s y₀)|) =
          ∫⁻ y : ℝ, ENNReal.ofReal |wyAx P τ ax s y| := fun s => by
        have h := (hcov (-2) s).2.2.1 Set.univ MeasurableSet.univ (fun y => ENNReal.ofReal |wyAx P τ ax s y|)
        have hsurj : (flow1D (wAx P τ ax) (-2) s) '' Set.univ = Set.univ := Set.image_univ_of_surjective fun y => ⟨initAx P τ ax s y, hsg.2.2.2.1 (-2) s y⟩
        rw [hsurj, Measure.restrict_univ] at h
        rw [h]; refine lintegral_congr fun y₀ => ?_
        rw [← ENNReal.ofReal_mul (hvar.1 (-2) s y₀).le]; rfl
      simp_rw [hinner]
      calc ∫⁻ s in Set.Icc (-2 : ℝ) (L + 2), ∫⁻ y : ℝ, ENNReal.ofReal |wyAx P τ ax s y|
          ≤ ∫⁻ s : ℝ, ∫⁻ y : ℝ, ENNReal.ofReal |wyAx P τ ax s y| := setLIntegral_le_lintegral _ _
        _ = ∫⁻ p : ℝ × ℝ, ENNReal.ofReal |wyAx P τ ax p.1 p.2| := by
            rw [Measure.volume_eq_prod,
              lintegral_prod (f := fun p : ℝ × ℝ => ENNReal.ofReal |wyAx P τ ax p.1 p.2|)
                (ENNReal.measurable_ofReal.comp hwy_c.measurable).aemeasurable]
        _ = ENNReal.ofReal (∫ p : ℝ × ℝ, |wyAx P τ ax p.1 p.2|) :=
            (ofReal_integral_eq_lintegral_ofReal hwy_L1.1 (Eventually.of_forall fun _ => abs_nonneg _)).symm
        _ ≤ ENNReal.ofReal (12 * C_con * D) := ENNReal.ofReal_le_ofReal hwy_L1.2
    have hmul := hmarkov.trans ((lintegral_mono hpt_exp).trans hswap)
    calc volume (badJacAx P τ ax)
        = ENNReal.ofReal 3 * (ENNReal.ofReal (1 / 3 : ℝ) * volume (badJacAx P τ ax)) := by
          rw [← mul_assoc, ← ENNReal.ofReal_mul (by norm_num)]; norm_num
      _ ≤ ENNReal.ofReal 3 * ENNReal.ofReal (12 * C_con * D) := mul_le_mul_of_nonneg_left hmul bot_le
      _ = ENNReal.ofReal (36 * C_con * D) := by rw [← ENNReal.ofReal_mul (by norm_num)]; congr 1; ring
  -- Bound 2: tilt-crossing bound `volume (badTiltAx \ badJacAx) ≤ 8 C_con D / τ`
  have hVol_Tilt : volume (badTiltAx P τ ax \ badJacAx P τ ax) ≤ ENNReal.ofReal (8 * C_con * D / τ) := by
    have hsT_gen := smoothTileField_general_C2 hL (by positivity : 0 ≤ 2 * τ) P (truncSinWeight (2 * τ)) (fun q _ => by
      have h1 : 0 ≤ truncSinWeight (2 * τ) q.angle := le_min (sinTilt_bounds _).1 (by positivity)
      rw [abs_of_nonneg h1]; exact min_le_right _ _)
    have hsT_c0 := tilt_gradient_bound hL P (truncSinWeight (2 * τ)) (truncSinWeight_isC4 (by positivity)) 0
    have hsT_c1 := tilt_gradient_bound hL P (truncSinWeight (2 * τ)) (truncSinWeight_isC4 (by positivity)) 1
    let gS : (Fin 2 → ℝ) → ℝ := fun z =>
      |smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 z| + |smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 z|
    have hgS_c : Continuous gS := (hsT_gen.1.2.1 0).abs.add (hsT_gen.1.2.1 1).abs
    have hgS_int : Integrable gS volume ∧ ∫ z, gS z ≤ 2 * C_con * D :=
      ⟨hsT_c0.2.1.abs.add hsT_c1.2.1.abs, by
        rw [integral_add hsT_c0.2.1.abs hsT_c1.2.1.abs]; linarith [hsT_c0.2.2, hsT_c1.2.2]⟩
    have hpt_tilt : ∀ y₀ ∈ badTiltAx P τ ax \ badJacAx P τ ax,
        ENNReal.ofReal (τ / 2) ≤ ∫⁻ s in Set.Icc (-2 : ℝ) (L + 2),
          ENNReal.ofReal (2 * jacAx P τ ax s y₀ * gS (ptAx ax s (flowAx P τ ax s y₀))) := fun y₀ ⟨htilt, hnjac⟩ => by
      rcases htilt with ⟨x₁, hx₁I, hx₁ge⟩
      have h0_zero : sTildeAlpha P (2 * τ) (ptAx ax (-2) (flowAx P τ ax (-2) y₀)) = 0 := by
        apply smoothTileField_zero_of_coord_le_neg1
        fin_cases ax
        · left; simp [ptAx, vec2]
        · right; simp [ptAx, vec2]
      have hderiv_s : ∀ s : ℝ,
          HasDerivAt (fun t => sTildeAlpha P (2 * τ) (ptAx ax t (flowAx P τ ax t y₀)))
            ((if ax = 0 then smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 (ptAx ax s (flowAx P τ ax s y₀)) +
                wAx P τ ax s (flowAx P τ ax s y₀) * smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 (ptAx ax s (flowAx P τ ax s y₀))
              else wAx P τ ax s (flowAx P τ ax s y₀) * smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 (ptAx ax s (flowAx P τ ax s y₀)) +
                smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 (ptAx ax s (flowAx P τ ax s y₀)))) s := fun s => by
        have hY_d : HasDerivAt (fun t => flowAx P τ ax t y₀) (wAx P τ ax s (flowAx P τ ax s y₀)) s :=
          (flow1D_ode hw_hyps.1 hM.1 hM.2.2.1 hw_hyps.2.2.1 hw_lip (-2) y₀).2.2.2.2.2 s
        let p : Fin 2 → ℝ := ptAx ax s (flowAx P τ ax s y₀)
        let d0 := smoothTileField_d1 P (truncSinWeight (2 * τ)) 0
        let d1 := smoothTileField_d1 P (truncSinWeight (2 * τ)) 1
        have hpt_d : HasDerivAt (fun t => ptAx ax t (flowAx P τ ax t y₀))
            (if ax = 0 then vec2 1 (wAx P τ ax s (flowAx P τ ax s y₀))
             else vec2 (wAx P τ ax s (flowAx P τ ax s y₀)) 1) s := by
          fin_cases ax
          · simpa only [Fin.zero_eta, Fin.isValue, ptAx, ↓reduceIte] using
              hasDerivAt_vec2' (hasDerivAt_id' s) hY_d
          · simpa only [Fin.mk_one, Fin.isValue, ptAx, Fin.reduceEq, ↓reduceIte] using
              hasDerivAt_vec2' hY_d (hasDerivAt_id' s)
        have hF_fderiv : HasFDerivAt (sTildeAlpha P (2 * τ))
            ((d0 p) • ContinuousLinearMap.proj (R := ℝ) (0 : Fin 2) +
             (d1 p) • ContinuousLinearMap.proj (R := ℝ) (1 : Fin 2)) p :=
          hasFDerivAt_fin2_of_partials (hsT_gen.1.2.1 0) (hsT_gen.1.2.1 1)
            (fun z => by
              refine hasDerivAt_shift_zero ?_
              have hfn : (fun h : ℝ => sTildeAlpha P (2 * τ) (vec2 (z 0 + h) (z 1))) =
                  fun h : ℝ => sTildeAlpha P (2 * τ) (z + h • stdBasis2 0) := by
                funext h; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
              rw [hfn]; exact hsT_gen.2.2.2.1.1 0 z)
            (fun z => by
              refine hasDerivAt_shift_zero ?_
              have hfn : (fun h : ℝ => sTildeAlpha P (2 * τ) (vec2 (z 0) (z 1 + h))) =
                  fun h : ℝ => sTildeAlpha P (2 * τ) (z + h • stdBasis2 1) := by
                funext h; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
              rw [hfn]; exact hsT_gen.2.2.2.1.1 1 z) p
        have hcomp := hF_fderiv.comp_hasDerivAt s hpt_d
        refine hcomp.congr_deriv ?_
        fin_cases ax
        · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte, add_apply, smul_apply,
            ContinuousLinearMap.proj_apply, vec2_zero, vec2_one, smul_eq_mul, d0, d1, p]; ring
        · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte, add_apply, smul_apply,
            ContinuousLinearMap.proj_apply, vec2_zero, vec2_one, smul_eq_mul, d0, d1, p]; ring
      have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := (-2 : ℝ)) (b := x₁) (fun s _ => hderiv_s s)
        (by
          fin_cases ax
          · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte]
            exact (((hsT_gen.1.2.1 0).comp (hpt_cont.comp (continuous_id.prodMk (hflow_s y₀)))).add
              ((hw_c.comp (continuous_id.prodMk (hflow_s y₀))).mul
               ((hsT_gen.1.2.1 1).comp (hpt_cont.comp (continuous_id.prodMk (hflow_s y₀)))))).intervalIntegrable (-2) x₁
          · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte]
            exact (((hw_c.comp (continuous_id.prodMk (hflow_s y₀))).mul
               ((hsT_gen.1.2.1 0).comp (hpt_cont.comp (continuous_id.prodMk (hflow_s y₀))))).add
              ((hsT_gen.1.2.1 1).comp (hpt_cont.comp (continuous_id.prodMk (hflow_s y₀))))).intervalIntegrable (-2) x₁)
      rw [h0_zero, sub_zero] at hftc
      have hle_int : τ / 2 ≤ ∫ s in Set.Icc (-2 : ℝ) (L + 2), 2 * jacAx P τ ax s y₀ * gS (ptAx ax s (flowAx P τ ax s y₀)) := by
        have h1 : sTildeAlpha P (2 * τ) (ptAx ax x₁ (flowAx P τ ax x₁ y₀)) ≤
            ∫ s in (-2 : ℝ)..x₁, gS (ptAx ax s (flowAx P τ ax s y₀)) := by
          rw [← hftc]
          refine (le_abs_self _).trans ((intervalIntegral.abs_integral_le_integral_abs hx₁I.1).trans ?_)
          refine intervalIntegral.integral_mono_on hx₁I.1
            (by
              fin_cases ax
              · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte]
                exact (((hsT_gen.1.2.1 0).comp (hpt_cont.comp (continuous_id.prodMk (hflow_s y₀)))).add
                  ((hw_c.comp (continuous_id.prodMk (hflow_s y₀))).mul
                   ((hsT_gen.1.2.1 1).comp (hpt_cont.comp (continuous_id.prodMk (hflow_s y₀)))))).abs.intervalIntegrable _ _
              · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte]
                exact (((hw_c.comp (continuous_id.prodMk (hflow_s y₀))).mul
                   ((hsT_gen.1.2.1 0).comp (hpt_cont.comp (continuous_id.prodMk (hflow_s y₀))))).add
                  ((hsT_gen.1.2.1 1).comp (hpt_cont.comp (continuous_id.prodMk (hflow_s y₀))))).abs.intervalIntegrable _ _)
            ((hgS_c.comp (hpt_cont.comp (continuous_id.prodMk (hflow_s y₀)))).intervalIntegrable _ _)
            fun s _ => ?_
          have hwb : |wAx P τ ax s (flowAx P τ ax s y₀)| ≤ 1 := (hw_hyps.2.2.1 _ _).trans (by linarith)
          fin_cases ax
          · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte]; dsimp only [gS]
            calc |smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 (ptAx 0 s (flowAx P τ 0 s y₀)) +
                    wAx P τ 0 s (flowAx P τ 0 s y₀) * smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 (ptAx 0 s (flowAx P τ 0 s y₀))|
                ≤ |smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 _| + |wAx P τ 0 s (flowAx P τ 0 s y₀)| * |smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 _| := by
                  rw [← abs_mul]; exact abs_add_le _ _
              _ ≤ |smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 _| + 1 * |smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 _| :=
                  add_le_add le_rfl (mul_le_mul_of_nonneg_right hwb (abs_nonneg _))
              _ = _ := by ring
          · simp only [Fin.mk_one, Fin.isValue, Fin.reduceEq, ↓reduceIte]; dsimp only [gS]
            calc |wAx P τ 1 s (flowAx P τ 1 s y₀) * smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 (ptAx 1 s (flowAx P τ 1 s y₀)) +
                    smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 (ptAx 1 s (flowAx P τ 1 s y₀))|
                ≤ |wAx P τ 1 s (flowAx P τ 1 s y₀)| * |smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 _| + |smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 _| := by
                  rw [← abs_mul]; exact abs_add_le _ _
              _ ≤ 1 * |smoothTileField_d1 P (truncSinWeight (2 * τ)) 0 _| + |smoothTileField_d1 P (truncSinWeight (2 * τ)) 1 _| :=
                  add_le_add (mul_le_mul_of_nonneg_right hwb (abs_nonneg _)) le_rfl
              _ = _ := by ring
        have h2 : ∫ s in (-2 : ℝ)..x₁, gS (ptAx ax s (flowAx P τ ax s y₀)) ≤
            ∫ s in Set.Icc (-2 : ℝ) (L + 2), 2 * jacAx P τ ax s y₀ * gS (ptAx ax s (flowAx P τ ax s y₀)) := by
          rw [intervalIntegral.integral_of_le hx₁I.1, ← integral_Icc_eq_integral_Ioc]
          have hJ_c_y : Continuous (fun s => jacAx P τ ax s y₀) := by
            have hrew : (fun s => jacAx P τ ax s y₀) = fun s => (flow1DJac (wAx P τ ax) (wyAx P τ ax) s (-2) (flowAx P τ ax s y₀))⁻¹ :=
              funext fun s => by unfold jacAx flowAx; rw [hvar.2.2.2.1, inv_inv]
            rw [hrew]; exact ((hvar.2.2.2.2.2 (-2)).comp (continuous_id.prodMk (hflow_s y₀))).inv₀ fun _ => (hvar.1 _ _ _).ne'
          have hi_rhs : IntegrableOn (fun s => 2 * jacAx P τ ax s y₀ * gS (ptAx ax s (flowAx P τ ax s y₀))) (Set.Icc (-2 : ℝ) (L + 2)) volume :=
            ((continuous_const.mul hJ_c_y).mul (hgS_c.comp (hpt_cont.comp (continuous_id.prodMk (hflow_s y₀))))).integrableOn_Icc
          have hmono1 : ∫ s in Set.Icc (-2 : ℝ) x₁, gS (ptAx ax s (flowAx P τ ax s y₀)) ≤
              ∫ s in Set.Icc (-2 : ℝ) x₁, 2 * jacAx P τ ax s y₀ * gS (ptAx ax s (flowAx P τ ax s y₀)) := by
            refine setIntegral_mono_on
              ((hgS_c.comp (hpt_cont.comp (continuous_id.prodMk (hflow_s y₀)))).integrableOn_Icc)
              (hi_rhs.mono_set (Set.Icc_subset_Icc_right hx₁I.2)) measurableSet_Icc fun s hs => ?_
            have hJge := (hJ_good y₀ hnjac s ⟨hs.1, hs.2.trans hx₁I.2⟩).1
            have hgS_nn : 0 ≤ gS (ptAx ax s (flowAx P τ ax s y₀)) := add_nonneg (abs_nonneg _) (abs_nonneg _)
            nlinarith
          exact hmono1.trans (setIntegral_mono_set hi_rhs
            (Eventually.of_forall fun s => mul_nonneg (mul_nonneg zero_le_two (hvar.1 (-2) s y₀).le) (add_nonneg (abs_nonneg _) (abs_nonneg _)))
            (Eventually.of_forall fun s hs => ⟨hs.1, hs.2.trans hx₁I.2⟩))
        linarith
      have hJ_c_y : Continuous (fun s => jacAx P τ ax s y₀) := by
        have hrew : (fun s => jacAx P τ ax s y₀) = fun s => (flow1DJac (wAx P τ ax) (wyAx P τ ax) s (-2) (flowAx P τ ax s y₀))⁻¹ :=
          funext fun s => by unfold jacAx flowAx; rw [hvar.2.2.2.1, inv_inv]
        rw [hrew]; exact ((hvar.2.2.2.2.2 (-2)).comp (continuous_id.prodMk (hflow_s y₀))).inv₀ fun _ => (hvar.1 _ _ _).ne'
      have hi_rhs : IntegrableOn (fun s => 2 * jacAx P τ ax s y₀ * gS (ptAx ax s (flowAx P τ ax s y₀))) (Set.Icc (-2 : ℝ) (L + 2)) volume :=
        ((continuous_const.mul hJ_c_y).mul (hgS_c.comp (hpt_cont.comp (continuous_id.prodMk (hflow_s y₀))))).integrableOn_Icc
      rw [← ofReal_integral_eq_lintegral_ofReal hi_rhs
        (Eventually.of_forall fun s => mul_nonneg (mul_nonneg zero_le_two (hvar.1 (-2) s y₀).le) (add_nonneg (abs_nonneg _) (abs_nonneg _)))]
      exact ENNReal.ofReal_le_ofReal hle_int
    have hm_prodS : Measurable (fun p : ℝ × ℝ => ENNReal.ofReal (2 * jacAx P τ ax p.2 p.1 * gS (ptAx ax p.2 (flowAx P τ ax p.2 p.1)))) := by
      have hJ_c : Continuous (fun p : ℝ × ℝ => jacAx P τ ax p.2 p.1) := by
        have hrew : (fun p : ℝ × ℝ => jacAx P τ ax p.2 p.1) =
            fun p => (flow1DJac (wAx P τ ax) (wyAx P τ ax) p.2 (-2) (flowAx P τ ax p.2 p.1))⁻¹ :=
          funext fun p => by unfold jacAx flowAx; rw [hvar.2.2.2.1, inv_inv]
        rw [hrew]; exact ((hvar.2.2.2.2.2 (-2)).comp (continuous_snd.prodMk (hflow_c.comp continuous_swap))).inv₀ fun _ => (hvar.1 _ _ _).ne'
      exact ENNReal.measurable_ofReal.comp (((continuous_const.mul hJ_c).mul (hgS_c.comp (hpt_cont.comp (continuous_snd.prodMk (hflow_c.comp continuous_swap))))).measurable)
    have hmul : ENNReal.ofReal (τ / 2) * volume (badTiltAx P τ ax \ badJacAx P τ ax) ≤ ENNReal.ofReal (4 * C_con * D) := by
      calc ENNReal.ofReal (τ / 2) * volume (badTiltAx P τ ax \ badJacAx P τ ax)
          = ∫⁻ _y₀ in badTiltAx P τ ax \ badJacAx P τ ax, ENNReal.ofReal (τ / 2) := by rw [setLIntegral_const]
        _ ≤ ∫⁻ y₀ in badTiltAx P τ ax \ badJacAx P τ ax, ∫⁻ s in Set.Icc (-2 : ℝ) (L + 2),
              ENNReal.ofReal (2 * jacAx P τ ax s y₀ * gS (ptAx ax s (flowAx P τ ax s y₀))) :=
            setLIntegral_mono' (hTilt_meas.diff hJac_meas) hpt_tilt
        _ ≤ ∫⁻ y₀ : ℝ, ∫⁻ s in Set.Icc (-2 : ℝ) (L + 2),
              ENNReal.ofReal (2 * jacAx P τ ax s y₀ * gS (ptAx ax s (flowAx P τ ax s y₀))) :=
            setLIntegral_le_lintegral _ _
        _ = ∫⁻ s in Set.Icc (-2 : ℝ) (L + 2), ∫⁻ y₀ : ℝ,
              ENNReal.ofReal (2 * jacAx P τ ax s y₀ * gS (ptAx ax s (flowAx P τ ax s y₀))) :=
            lintegral_lintegral_swap hm_prodS.aemeasurable
        _ = ∫⁻ s in Set.Icc (-2 : ℝ) (L + 2), ∫⁻ y : ℝ, ENNReal.ofReal (2 * gS (ptAx ax s y)) := by
            refine setLIntegral_congr_fun measurableSet_Icc fun s _ => ?_
            have h := (hcov (-2) s).2.2.1 Set.univ MeasurableSet.univ (fun y => ENNReal.ofReal (2 * gS (ptAx ax s y)))
            have hsurj : (flow1D (wAx P τ ax) (-2) s) '' Set.univ = Set.univ := Set.image_univ_of_surjective fun y => ⟨initAx P τ ax s y, hsg.2.2.2.1 (-2) s y⟩
            rw [hsurj, Measure.restrict_univ] at h
            rw [h]; refine lintegral_congr fun y₀ => ?_
            rw [← ENNReal.ofReal_mul (hvar.1 (-2) s y₀).le]; congr 1; unfold jacAx flowAx; ring
        _ ≤ ∫⁻ s : ℝ, ∫⁻ y : ℝ, ENNReal.ofReal (2 * gS (ptAx ax s y)) := setLIntegral_le_lintegral _ _
        _ = ∫⁻ p : ℝ × ℝ, ENNReal.ofReal (2 * gS (ptAx ax p.1 p.2)) := by
            rw [Measure.volume_eq_prod,
              lintegral_prod (f := fun p : ℝ × ℝ => ENNReal.ofReal (2 * gS (ptAx ax p.1 p.2)))
                (ENNReal.measurable_ofReal.comp (continuous_const.mul (hgS_c.comp hpt_cont)).measurable).aemeasurable]
        _ = ENNReal.ofReal (∫ p : ℝ × ℝ, 2 * gS (ptAx ax p.1 p.2)) :=
            (ofReal_integral_eq_lintegral_ofReal ((hpt_mp.integrable_comp_of_integrable hgS_int.1).const_mul 2)
              (Eventually.of_forall fun _ => mul_nonneg zero_le_two (add_nonneg (abs_nonneg _) (abs_nonneg _)))).symm
        _ ≤ ENNReal.ofReal (4 * C_con * D) := by
            apply ENNReal.ofReal_le_ofReal
            rw [integral_const_mul]
            have heq : (fun p : ℝ × ℝ => gS (ptAx ax p.1 p.2)) = fun p => gS (ptAxEquiv ax p) :=
              funext fun p => by rw [ptAxEquiv_apply]
            rw [heq, hpt_e.integral_comp' (g := gS)]; linarith [hgS_int.2]
    calc volume (badTiltAx P τ ax \ badJacAx P τ ax)
        = ENNReal.ofReal (2 / τ) * (ENNReal.ofReal (τ / 2) * volume (badTiltAx P τ ax \ badJacAx P τ ax)) := by
          rw [← mul_assoc, ← ENNReal.ofReal_mul (by positivity), show (2 / τ) * (τ / 2) = 1 by field_simp [hτ0.ne'], ENNReal.ofReal_one, one_mul]
      _ ≤ ENNReal.ofReal (2 / τ) * ENNReal.ofReal (4 * C_con * D) := mul_le_mul_of_nonneg_left hmul bot_le
      _ = ENNReal.ofReal (8 * C_con * D / τ) := by rw [← ENNReal.ofReal_mul (by positivity)]; congr 1; ring
  -- Bound 3: boundary-hit bound `volume (badBdryAx \ badJacAx) ≤ 24 C_con D`
  have hVol_Bdry_c : ∀ c : ℝ, volume (((fun s => initAx P τ ax s c) '' Set.Icc (-2 : ℝ) (L + 2)) \ badJacAx P τ ax) ≤
      ENNReal.ofReal (12 * C_con * D) := fun c => by
    let g : ℝ → ℝ := fun s => initAx P τ ax s c
    let A : Set ℝ := {s ∈ Set.Icc (-2 : ℝ) (L + 2) | g s ∉ badJacAx P τ ax}
    have hA_meas : MeasurableSet A := measurableSet_Icc.inter ((hinit_s c).measurable hJac_meas.compl)
    have hsub : (g '' Set.Icc (-2 : ℝ) (L + 2)) \ badJacAx P τ ax ⊆ g '' A := by
      rintro y₀ ⟨⟨s, hs, rfl⟩, hnj⟩; exact ⟨s, ⟨hs, hnj⟩, rfl⟩
    have hg_deriv : ∀ s ∈ A, HasDerivAt g (-wAx P τ ax s c * flow1DJac (wAx P τ ax) (wyAx P τ ax) s (-2) c) s := fun s _ =>
      hvar.2.2.2.2.1 (-2) s c
    have himg := (measure_mono hsub).trans (volume_image_le_lintegral_abs_deriv hA_meas hg_deriv)
    have hpt_A : ∀ s ∈ A, ENNReal.ofReal |-wAx P τ ax s c * flow1DJac (wAx P τ ax) (wyAx P τ ax) s (-2) c| ≤
        ENNReal.ofReal (2 * |wAx P τ ax s c|) := fun s hs => by
      apply ENNReal.ofReal_le_ofReal
      rw [abs_mul, abs_neg, abs_of_pos (hvar.1 s (-2) c)]
      have hJinv : flow1DJac (wAx P τ ax) (wyAx P τ ax) s (-2) c = (jacAx P τ ax s (g s))⁻¹ := by
        unfold jacAx g initAx
        have h := hvar.2.2.2.1 (-2) s (flow1D (wAx P τ ax) s (-2) c)
        rw [hsg.2.2.2.1 (-2) s c] at h; exact h
      rw [hJinv]
      have hJge : (1 / 2 : ℝ) ≤ jacAx P τ ax s (g s) := (hJ_good (g s) hs.2 s hs.1).1
      have hinv2 : (jacAx P τ ax s (g s))⁻¹ ≤ 2 := by
        rw [inv_le_comm₀ (by linarith) zero_lt_two]; linarith
      nlinarith [abs_nonneg (wAx P τ ax s c)]
    have h1d_ftc : ∀ s : ℝ, |wAx P τ ax s c| ≤ (1 / 2 : ℝ) * ∫ y : ℝ, |wyAx P τ ax s y| := fun s => by
      have hbd_supp : ∀ y : ℝ, L + 1 ≤ |y| → wAx P τ ax s y = 0 := fun y hy => by
        fin_cases ax
        · exact hvh.1.2.1 (vec2 s y) (le_trans hy (le_max_right _ _))
        · simp [wAx, wV_tau, hvh.1.2.1 (vec2 y s) (le_trans hy (le_max_left _ _))]
      have hwy_raw : Continuous (fun p : ℝ × ℝ => wyAx P τ ax p.1 p.2) := hw_hyps.2.1
      have hwy_s := hwy_raw.comp ((continuous_const (y := s)).prodMk continuous_id)
      exact ftc_1d_abs_le_half_L1 (R := L + 1) (by linarith)
        (fun y => hw_hyps.2.2.2.1 s y) hwy_s hbd_supp c
    calc volume ((g '' Set.Icc (-2 : ℝ) (L + 2)) \ badJacAx P τ ax)
        ≤ ∫⁻ s in A, ENNReal.ofReal (2 * |wAx P τ ax s c|) := himg.trans (setLIntegral_mono' hA_meas hpt_A)
      _ ≤ ∫⁻ s : ℝ, ENNReal.ofReal (∫ y : ℝ, |wyAx P τ ax s y|) := by
          refine (setLIntegral_le_lintegral _ _).trans (lintegral_mono fun s => ENNReal.ofReal_le_ofReal ?_)
          linarith [h1d_ftc s]
      _ = ENNReal.ofReal (∫ s : ℝ, ∫ y : ℝ, |wyAx P τ ax s y|) :=
          (ofReal_integral_eq_lintegral_ofReal (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hwy_L1.1).integral_prod_left
            (Eventually.of_forall fun _ => integral_nonneg fun _ => abs_nonneg _)).symm
      _ ≤ ENNReal.ofReal (12 * C_con * D) := by
          apply ENNReal.ofReal_le_ofReal
          rw [← integral_prod (fun p : ℝ × ℝ => |wyAx P τ ax p.1 p.2|) (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hwy_L1.1), ← Measure.volume_eq_prod]
          exact hwy_L1.2
  have hVol_Bad : volume (badSetAx P τ ax) ≤ ENNReal.ofReal (C_fl * D / τ) := by
    have hcov_set : badSetAx P τ ax ⊆ badJacAx P τ ax ∪ (badTiltAx P τ ax \ badJacAx P τ ax) ∪
        (((fun s => initAx P τ ax s 0) '' Set.Icc (-2 : ℝ) (L + 2)) \ badJacAx P τ ax) ∪
        (((fun s => initAx P τ ax s L) '' Set.Icc (-2 : ℝ) (L + 2)) \ badJacAx P τ ax) := by
      intro y₀ hy₀; rcases hy₀ with (h1 | h2) | (h3 | h4)
      · exact Or.inl (Or.inl (Or.inl h1))
      · by_cases hj : y₀ ∈ badJacAx P τ ax
        · exact Or.inl (Or.inl (Or.inl hj))
        · exact Or.inl (Or.inl (Or.inr ⟨h2, hj⟩))
      · by_cases hj : y₀ ∈ badJacAx P τ ax
        · exact Or.inl (Or.inl (Or.inl hj))
        · exact Or.inl (Or.inr ⟨h3, hj⟩)
      · by_cases hj : y₀ ∈ badJacAx P τ ax
        · exact Or.inl (Or.inl (Or.inl hj))
        · exact Or.inr ⟨h4, hj⟩
    calc volume (badSetAx P τ ax)
        ≤ volume (badJacAx P τ ax) + volume (badTiltAx P τ ax \ badJacAx P τ ax) +
          volume (((fun s => initAx P τ ax s 0) '' Set.Icc (-2 : ℝ) (L + 2)) \ badJacAx P τ ax) +
          volume (((fun s => initAx P τ ax s L) '' Set.Icc (-2 : ℝ) (L + 2)) \ badJacAx P τ ax) :=
          (measure_mono hcov_set).trans ((measure_union_le _ _).trans (add_le_add ((measure_union_le _ _).trans (add_le_add (measure_union_le _ _) le_rfl)) le_rfl))
      _ ≤ ENNReal.ofReal (36 * C_con * D) + ENNReal.ofReal (8 * C_con * D / τ) +
          ENNReal.ofReal (12 * C_con * D) + ENNReal.ofReal (12 * C_con * D) :=
          add_le_add (add_le_add (add_le_add hVol_Jac hVol_Tilt) (hVol_Bdry_c 0)) (hVol_Bdry_c L)
      _ = ENNReal.ofReal (60 * C_con * D + 8 * C_con * D / τ) := by
          rw [← ENNReal.ofReal_add (by positivity) (by positivity),
              ← ENNReal.ofReal_add (by positivity) (by positivity),
              ← ENNReal.ofReal_add (by positivity) (by positivity)]
          congr 1; ring
      _ ≤ ENNReal.ofReal (C_fl * D / τ) := by
          apply ENNReal.ofReal_le_ofReal; unfold C_fl
          have h1τ : (1 : ℝ) ≤ 1 / τ := by rw [le_div_iff₀ hτ0]; linarith
          have hle : 60 * C_con * D ≤ 60 * C_con * D * (1 / τ) := by nlinarith [mul_nonneg hC2_nn hD_nn]
          have heq : 60 * C_con * D * (1 / τ) = 60 * C_con * D / τ := by ring
          have hsub : 120 * C_con * D / τ - (60 * C_con * D / τ + 8 * C_con * D / τ) = 52 * (C_con * D / τ) := by ring
          have hnn : 0 ≤ C_con * D / τ := by positivity
          linarith
  refine ⟨hBad_meas, hVol_Bad, fun x hx => ?_, fun y₀ hy₀ s hs => ?_⟩
  · have hpre : EbadAx P τ ax x = (fun y => initAx P τ ax x y) ⁻¹' badSetAx P τ ax := by
      ext y; constructor
      · rintro ⟨y₀, hy₀, rfl⟩; show initAx P τ ax x (flowAx P τ ax x y₀) ∈ badSetAx P τ ax
        unfold initAx flowAx; rwa [hsg.2.2.1 (-2) x y₀]
      · intro hy; exact ⟨initAx P τ ax x y, hy, hsg.2.2.2.1 (-2) x y⟩
    have hE_meas : MeasurableSet (EbadAx P τ ax x) :=
      hpre ▸ (hinit_y x).measurable hBad_meas
    have hliou := (hcov (-2) x).2.2.2 (by linarith [hx.1]) (badSetAx P τ ax) hBad_meas
    have hwy_box : ∫⁻ s in Set.Icc (-2 : ℝ) x, ∫⁻ y : ℝ, ENNReal.ofReal |wyAx P τ ax s y| ≤ ENNReal.ofReal (12 * C_con * D) := by
      calc _ ≤ ∫⁻ s : ℝ, ∫⁻ y : ℝ, ENNReal.ofReal |wyAx P τ ax s y| := setLIntegral_le_lintegral _ _
        _ = ∫⁻ p : ℝ × ℝ, ENNReal.ofReal |wyAx P τ ax p.1 p.2| := by
            rw [Measure.volume_eq_prod,
              lintegral_prod (f := fun p : ℝ × ℝ => ENNReal.ofReal |wyAx P τ ax p.1 p.2|)
                (ENNReal.measurable_ofReal.comp hwy_c.measurable).aemeasurable]
        _ = ENNReal.ofReal (∫ p : ℝ × ℝ, |wyAx P τ ax p.1 p.2|) :=
            (ofReal_integral_eq_lintegral_ofReal hwy_L1.1 (Eventually.of_forall fun _ => abs_nonneg _)).symm
        _ ≤ ENNReal.ofReal (12 * C_con * D) := ENNReal.ofReal_le_ofReal hwy_L1.2
    refine ⟨hE_meas, ?_⟩
    have hCfl_nn : 0 ≤ C_fl := by unfold C_fl; positivity
    calc volume (EbadAx P τ ax x)
        ≤ ENNReal.ofReal (C_fl * D / τ) + ENNReal.ofReal (12 * C_con * D) :=
          hliou.trans (add_le_add hVol_Bad hwy_box)
      _ = ENNReal.ofReal (C_fl * D / τ + 12 * C_con * D) := (ENNReal.ofReal_add (by positivity) (by positivity)).symm
      _ ≤ ENNReal.ofReal ((C_fl + 12 * C_con) * D / τ) := by
          apply ENNReal.ofReal_le_ofReal
          have h1τ : (1 : ℝ) ≤ 1 / τ := by rw [le_div_iff₀ hτ0]; linarith
          have hle : 12 * C_con * D ≤ 12 * C_con * D / τ := by
            have := mul_le_mul_of_nonneg_left h1τ (show 0 ≤ 12 * C_con * D by positivity)
            linarith [show 12 * C_con * D * (1 / τ) = 12 * C_con * D / τ by ring]
          linarith [show (C_fl + 12 * C_con) * D / τ = C_fl * D / τ + 12 * C_con * D / τ by ring]
  · have hnjac : y₀ ∉ badJacAx P τ ax := fun h => hy₀ (Or.inl (Or.inl h))
    have hntilt : y₀ ∉ badTiltAx P τ ax := fun h => hy₀ (Or.inl (Or.inr h))
    have hJ := hJ_good y₀ hnjac s hs
    have hst : sTildeAlpha P (2 * τ) (ptAx ax s (flowAx P τ ax s y₀)) < τ / 2 := by
      by_contra hge; push Not at hge; exact hntilt ⟨s, hs, hge⟩
    exact ⟨hJ.1, hJ.2, hst⟩

end SquarePacking
