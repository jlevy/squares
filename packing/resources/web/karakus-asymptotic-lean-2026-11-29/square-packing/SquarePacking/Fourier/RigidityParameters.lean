module

public import SquarePacking.Geometry.RealExteriorGrid

/-! # Endpoint parameter choice for the Fourier detector

The two error expressions are the full upper and lower master estimates of
§§6–7. Substituting the integer frequency cutoff and the physical smoothing
radius gives explicit error bounds and the sharp exponent. The analytic
detector inequalities are hypotheses of the resulting rigidity reduction.
-/

@[expose] public section
noncomputable section

namespace SquarePacking

def detectorUpperError (E R M Λ h : ℝ) : ℝ :=
  1 / M + 1 / (E * Λ) + M * Λ + R / E + M * Λ * R / E + Λ ^ 2 +
  (R + M * R ^ 2) / E ^ 2 + R / (E ^ 3 * h) + (Λ + R / E) / (E ^ 2 * h)

def detectorLowerError (E T R M h : ℝ) : ℝ :=
  T / R + T / E + M * (R ^ 2 / E ^ 2 + T / E) + M * (T * R * h + T ^ 2 * h * (1 + R / E))

theorem detector_errors_at_endpoint {T : ℝ} (hT : 2 ≤ T) :
    let M := (⌊T⌋₊ : ℝ)
    detectorUpperError (T ^ 3) (T ^ 2) M (1 / T ^ 2) (1 / T ^ 6) ≤ 12 / T ∧
    detectorLowerError (T ^ 3) T (T ^ 2) M (1 / T ^ 6) ≤ 7 / T := by
  intro M
  have ht : 0 < T := by linarith
  have hm : M ≤ T := Nat.floor_le ht.le
  have hm' : T < M + 1 := Nat.lt_floor_add_one T
  have hM : 0 < M := by linarith
  have hi : 1 / M ≤ 2 / T := (div_le_div_iff₀ hM ht).mpr (by linarith)
  let x := 1 / T
  have hx : 0 ≤ x := by dsimp [x]; positivity
  have hx₁ : x ≤ 1 := (div_le_one ht).mpr (by linarith)
  have hp (n : ℕ) : x ^ (n + 1) ≤ x := by
    rw [pow_succ]
    exact mul_le_of_le_one_left hx (pow_le_one₀ hx hx₁)
  constructor
  · calc
      _ ≤ 2 / T + 1 / (T ^ 3 * (1 / T ^ 2)) + T * (1 / T ^ 2) + T ^ 2 / T ^ 3 +
          T * (1 / T ^ 2) * T ^ 2 / T ^ 3 + (1 / T ^ 2) ^ 2 +
          (T ^ 2 + T * (T ^ 2) ^ 2) / (T ^ 3) ^ 2 +
          T ^ 2 / ((T ^ 3) ^ 3 * (1 / T ^ 6)) +
          (1 / T ^ 2 + T ^ 2 / T ^ 3) / ((T ^ 3) ^ 2 * (1 / T ^ 6)) := by
        unfold detectorUpperError
        gcongr
      _ = 8 * x + 2 * x ^ 2 + 2 * x ^ 4 := by dsimp [x]; field_simp; ring
      _ ≤ 12 / T := by change _ ≤ 12 * T⁻¹; simp only [x, one_div] at *; linarith [hp 1, hp 3]
  · calc
      _ ≤ T / T ^ 2 + T / T ^ 3 + T * ((T ^ 2) ^ 2 / (T ^ 3) ^ 2 + T / T ^ 3) +
          T * (T * T ^ 2 * (1 / T ^ 6) + T ^ 2 * (1 / T ^ 6) * (1 + T ^ 2 / T ^ 3)) := by
        unfold detectorLowerError
        gcongr
      _ = 3 * x + 2 * x ^ 2 + x ^ 3 + x ^ 4 := by dsimp [x]; field_simp; ring
      _ ≤ 7 / T := by change _ ≤ 7 * T⁻¹; simp only [x, one_div] at *; linarith [hp 1, hp 2, hp 3]

/-- The detector upper and lower inequalities at all admissible parameters for one packing. -/
def Packing.DetectorEstimates {ι : Type*} [Fintype ι] {a b : ℝ} (P : Packing ι a b)
    (C δ : ℝ) : Prop :=
  let E := P.waste
  ∀ (T R : ℝ) (M : ℕ) (Λ h : ℝ), 1 ≤ T → 1 ≤ R → 2 ≤ M → R / E ≤ δ →
    M * Λ ≤ δ → T / E ≤ Λ → 1 / E ^ 2 ≤ h → h ≤ 1 →
    ∃ I : ℝ, I ≤ C * detectorUpperError E R M Λ h ∧
      P.smallAngleEnergy (T / E) / E ^ 2 ≤ I + C * detectorLowerError E T R M h

/-- Constants are uniform in the dimensions. Bounded waste is covered by the coarse estimate. -/
theorem Packing.smallAngleEnergy_le_of_detector {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) {C δ A : ℝ} (hC : 0 ≤ C) (hδ : 0 < δ)
    (hE : 1 ≤ P.waste) (hcoarse : P.angularEnergy ≤ A * P.waste ^ 2)
    (hdet : P.DetectorEstimates C δ) :
    P.smallAngleEnergy (P.waste ^ (-(2 / 3) : ℝ)) ≤
      max (A * max 2 (1 / δ)) (19 * C) * P.waste ^ (5 / 3 : ℝ) := by
  let E := P.waste
  let T := E ^ (1 / 3 : ℝ)
  let T₀ := max 2 (1 / δ)
  have he : 0 < E := zero_lt_one.trans_le hE
  have ht : 0 < T := Real.rpow_pos_of_pos he _
  have heq (n : ℕ) : T ^ n = E ^ ((1 / 3 : ℝ) * n) := by
    rw [Real.rpow_mul_natCast he.le]
  have h₃ : T ^ 3 = E := by simpa using heq 3
  have h₅ : T ^ 5 = E ^ (5 / 3 : ℝ) := by
    rw [heq, show (1 / 3 : ℝ) * (5 : ℕ) = 5 / 3 by norm_num]
  have hcut : E ^ (-(2 / 3) : ℝ) = T / E := by
    rw [show (-(2 / 3) : ℝ) = 1 / 3 - 1 by norm_num, Real.rpow_sub he, Real.rpow_one]
  change P.smallAngleEnergy (E ^ (-(2 / 3) : ℝ)) ≤ _ * E ^ (5 / 3 : ℝ)
  rw [← h₅]
  by_cases hsmall : T ≤ T₀
  · have hA : 0 ≤ A := by
      by_contra! hn
      have hz : 0 ≤ P.angularEnergy := Finset.sum_nonneg fun _ _ => sq_nonneg _
      exact (mul_neg_of_neg_of_pos hn (sq_pos_of_pos he)).not_ge (hz.trans hcoarse)
    calc
      _ ≤ A * E ^ 2 := (P.smallAngleEnergy_le _).trans hcoarse
      _ = (A * T) * T ^ 5 := by rw [← h₃]; ring
      _ ≤ _ := mul_le_mul_of_nonneg_right
        ((mul_le_mul_of_nonneg_left hsmall hA).trans (le_max_left ..)) (pow_nonneg ht.le _)
  · have hT : 2 ≤ T := (le_max_left ..).trans (le_of_not_ge hsmall)
    have hs : 1 / T ≤ δ := (div_le_iff₀ ht).mpr (by
      have h := (div_le_iff₀ hδ).mp ((le_max_right ..).trans (le_of_not_ge hsmall))
      linarith)
    have hm : (⌊T⌋₊ : ℝ) ≤ T := Nat.floor_le ht.le
    have h₁ : 1 ≤ T := by linarith
    have hr : T ^ 2 / E = 1 / T := by rw [← h₃]; field_simp
    have hcutoff : T / E = 1 / T ^ 2 := by rw [← h₃]; field_simp
    have hh : 1 / E ^ 2 = 1 / T ^ 6 := by rw [← h₃]; ring
    obtain ⟨I, hi, hlo⟩ := hdet T (T ^ 2) ⌊T⌋₊ (1 / T ^ 2) (1 / T ^ 6) h₁ (one_le_pow₀ h₁)
      (Nat.le_floor (by exact_mod_cast hT)) (hr.trans_le hs)
      ((mul_le_mul_of_nonneg_right hm (by positivity : 0 ≤ 1 / T ^ 2)).trans
        (by rw [show T * (1 / T ^ 2) = 1 / T by field_simp]; exact hs))
      hcutoff.le hh.le ((div_le_one (pow_pos ht _)).mpr (one_le_pow₀ h₁))
    obtain ⟨hu, hl⟩ := detector_errors_at_endpoint hT
    rw [h₃] at hu hl
    have hsum : P.smallAngleEnergy (T / E) / E ^ 2 ≤ 19 * C / T := by
      have hu' := hi.trans (mul_le_mul_of_nonneg_left hu hC)
      have hl' := hlo.trans (add_le_add_right (mul_le_mul_of_nonneg_left hl hC) I)
      change P.smallAngleEnergy (T / E) / E ^ 2 ≤ I + C * (7 / T) at hl'
      exact hl'.trans ((add_le_add_left hu' _).trans_eq (by ring))
    rw [hcut]
    calc
      _ ≤ (19 * C / T) * E ^ 2 := (div_le_iff₀ (sq_pos_of_pos he)).mp hsum
      _ = (19 * C) * T ^ 5 := by rw [← h₃]; field_simp
      _ ≤ _ := mul_le_mul_of_nonneg_right (le_max_right ..) (pow_nonneg ht.le _)

theorem realRectangleRigidity_of_detector {C δ : ℝ} (hC : 0 ≤ C) (hδ : 0 < δ)
    (hdet : ∀ {a b : ℝ} {n : ℕ}, 0 < a → 0 < b → ∀ P : Packing (Fin n) a b,
      1 ≤ P.waste → P.DetectorEstimates C δ) : ∃ A > (0 : ℝ), RealRectangleRigidity A := by
  obtain ⟨M, hM, hm⟩ := exists_realPacking_angularEnergy_bound.{0}
  refine ⟨_, (mul_pos hM ((by norm_num : (0 : ℝ) < 2).trans_le (le_max_left ..))).trans_le
    (le_max_left ..), fun ha hb P hE =>
      P.smallAngleEnergy_le_of_detector hC hδ hE (hm _ P ha.le hb.le) (hdet ha hb P hE)⟩

theorem smallAngleRigidity_of_detector {C δ : ℝ} (hC : 0 ≤ C) (hδ : 0 < δ)
    (hdet : ∀ {a b n : ℕ} (P : Packing (Fin n) a b), 1 ≤ P.waste → P.DetectorEstimates C δ) :
    ∃ A > (0 : ℝ), SmallAngleRigidity A := by
  obtain ⟨M, hM, hm⟩ := exists_packing_angularEnergy_bound.{0}
  refine ⟨_, (mul_pos hM ((by norm_num : (0 : ℝ) < 2).trans_le (le_max_left ..))).trans_le
    (le_max_left ..), fun P hE => P.smallAngleEnergy_le_of_detector hC hδ hE (hm _ P) (hdet P hE)⟩

end SquarePacking
