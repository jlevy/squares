module

public import SquarePacking.UpperBound.TrapezoidChunk

/-!
# Three-Phase Upper Bound for Unrestricted 2D Unit-Square Packing (`SquarePacking.UpperBound`)

Explicit construction proving the three-phase upper bound for
`[0, k - δ]²` across all integers `k ≥ 2` and all `δ ∈ (0, 1/2]`:
1. Depth-0 and Depth-1 recursive wall oracles (`wallOracle_depth0`, `wallOracle_depth1`);
2. Depth-2 integer-width (`packTrapezoidInt_depth2`) and real-width (`packTrapezoidReal_depth2`)
   trapezoid packers;
3. Vertical tilted-band packer (`packVerticalBand_depth2`) sandwiching a central tilted band
   between congruent bottom and `180°`-rotated top depth-2 trapezoids;
4. Explicit universal constant `C_ub` and main theorems:
   - `three_phase_upper_bound`:
     `∃ P : Packing (k - δ), wastedArea P ≤ C_ub * threePhaseEnvelope k δ`;
   - `minWastedArea_three_phase_ub`:
     `minWastedArea (k - δ) ≤ C_ub * threePhaseEnvelope k δ`;
   - `explicit_three_fifths_ub`:
     `∃ P : Packing (k - δ), wastedArea P ≤ C_ub * k^(3/5)`.
-/

@[expose] public section

namespace SquarePacking

open SquarePacking.UpperBound Set BigOperators

/-! ## Section 1: Depth-0 and Depth-1 Wall Oracles, and Depth-2 Trapezoid Packers -/

section Construction

noncomputable section

/-- Depth-0 wall oracle at slope `s ≤ 1/100` using `gridRightTrapezoid_pack`,
achieving wall waste `≤ 50 / s^2`. -/
theorem wallOracle_depth0 {s : ℝ} (hs_pos : 0 < s) (hs_le : s ≤ 1 / 100) :
    WallOracle s (50 / s ^ 2) := by
  intro χ_w z_w L_w hχw hzlo hzhi hLw
  have hχw_nn : 0 ≤ χ_w := by linarith [show 0 ≤ 20 / s by positivity]
  rcases gridRightTrapezoid_pack χ_w z_w L_w hχw_nn (by linarith) with ⟨P, hP⟩
  refine ⟨P, hP.trans ?_⟩
  have h1z : 1 + z_w / 2 ≤ 2 := by linarith
  have hmul : (1 + z_w / 2) * (L_w : ℝ) ≤ 2 * (25 / s ^ 2) :=
    mul_le_mul h1z hLw (Nat.cast_nonneg _) (by norm_num)
  have h50 : 2 * (25 / s ^ 2) = 50 / s ^ 2 := by ring
  linarith

/-- Depth-1 wall oracle (`T0 ≤ 1/10000`) built by instantiating `packTrapezoidInt` at `s = √T0`
with `wallOracle_depth0`, achieving waste `≤ 6 * 10^10 / (T0 * √T0)`. -/
theorem wallOracle_depth1 {T0 : ℝ} (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 10000) :
    WallOracle T0 (6e10 / (T0 * Real.sqrt T0)) := by
  intro χ_w z_w L_w hχw hzlo hzhi hLw
  let s : ℝ := Real.sqrt T0
  have hs_pos : 0 < s := Real.sqrt_pos.mpr hT0_pos
  have hs_sq : s ^ 2 = T0 := Real.sq_sqrt hT0_pos.le
  have hs_le : s ≤ 1 / 100 := by
    calc s ≤ Real.sqrt ((1 / 100 : ℝ) ^ 2) := Real.sqrt_le_sqrt (by linarith)
      _ = 1 / 100 := Real.sqrt_sq (by norm_num)
  have hzw_pos : 0 < z_w := by linarith
  have hzw_le : z_w ≤ 16 * s ^ 2 := by rw [hs_sq]; linarith
  have hs3_le : s ^ 3 ≤ z_w / 20 := by
    have h1 : s ^ 3 = T0 * s := by rw [pow_succ, hs_sq]
    rw [h1]; nlinarith
  have hχw_s : 20 / s ^ 2 ≤ χ_w := by rw [hs_sq]; exact hχw
  have hO0 : WallOracle s (50 / s ^ 2) := wallOracle_depth0 hs_pos hs_le
  rcases packTrapezoidInt L_w hs_pos hs_le hzw_pos hzw_le hs3_le hχw_s
    (by positivity) hO0 with ⟨P, hP⟩
  refine ⟨P, hP.trans ?_⟩
  have hT0s_pos : 0 < T0 * s := mul_pos hT0_pos hs_pos
  have hs3_eq : s ^ 3 = T0 * s := by rw [pow_succ, hs_sq]
  have h1 : (L_w : ℝ) * s ≤ 25 / (T0 * s) := by
    calc (L_w : ℝ) * s ≤ (25 / T0 ^ 2) * s := mul_le_mul_of_nonneg_right hLw hs_pos.le
      _ = 25 / (T0 * s) := by field_simp [hT0_pos.ne', hs_pos.ne']; linarith [hs_sq]
  have h2 : (L_w : ℝ) * z_w / s ≤ 25 / (T0 * s) := by
    have hnum : (L_w : ℝ) * z_w ≤ (25 / T0 ^ 2) * T0 :=
      mul_le_mul hLw hzhi hzw_pos.le (by positivity)
    calc (L_w : ℝ) * z_w / s ≤ ((25 / T0 ^ 2) * T0) / s :=
          div_le_div_of_nonneg_right hnum hs_pos.le
      _ = 25 / (T0 * s) := by field_simp [hT0_pos.ne', hs_pos.ne']
  have h3a : 1 + 400 * (L_w : ℝ) * s ^ 3 ≤ 10100 / s := by
    have hLw_s3 : 400 * (L_w : ℝ) * s ^ 3 ≤ 10000 / s := by
      calc 400 * (L_w : ℝ) * s ^ 3 ≤ 400 * (25 / T0 ^ 2) * (T0 * s) := by
            rw [hs3_eq]; exact mul_le_mul_of_nonneg_right
              (mul_le_mul_of_nonneg_left hLw (by norm_num)) hT0s_pos.le
        _ = 10000 / s := by field_simp [hT0_pos.ne', hs_pos.ne']; linarith [hs_sq]
    have h1s : (1 : ℝ) ≤ 100 / s := by rw [le_div_iff₀ hs_pos]; linarith
    have hsum : 100 / s + 10000 / s = 10100 / s := by ring
    linarith
  have h3b : 1 / s + 50 / s ^ 2 ≤ 51 / T0 := by
    rw [hs_sq]
    have h1s : 1 / s ≤ 1 / T0 := by
      rw [div_le_div_iff₀ hs_pos hT0_pos, one_mul, one_mul]
      nlinarith [hs_sq, hs_le]
    have hsum : 1 / T0 + 50 / T0 = 51 / T0 := by ring
    linarith
  have h3 : (1 + 400 * (L_w : ℝ) * s ^ 3) * (1 / s + 50 / s ^ 2) ≤ 515100 / (T0 * s) := by
    calc (1 + 400 * (L_w : ℝ) * s ^ 3) * (1 / s + 50 / s ^ 2)
        ≤ (10100 / s) * (51 / T0) := mul_le_mul h3a h3b (by positivity) (by positivity)
      _ = 515100 / (T0 * s) := by field_simp [hT0_pos.ne', hs_pos.ne']; ring
  have htot : (L_w : ℝ) * s + (L_w : ℝ) * z_w / s +
      (1 + 400 * (L_w : ℝ) * s ^ 3) * (1 / s + 50 / s ^ 2) ≤ 600000 / (T0 * s) := by
    have hsum : 25 / (T0 * s) + 25 / (T0 * s) + 515100 / (T0 * s) = 515150 / (T0 * s) := by ring
    have hle : 515150 / (T0 * s) ≤ 600000 / (T0 * s) :=
      div_le_div_of_nonneg_right (by norm_num) hT0s_pos.le
    linarith
  calc 100000 * ((L_w : ℝ) * s + (L_w : ℝ) * z_w / s +
          (1 + 400 * (L_w : ℝ) * s ^ 3) * (1 / s + 50 / s ^ 2))
      ≤ 100000 * (600000 / (T0 * s)) := mul_le_mul_of_nonneg_left htot (by norm_num)
    _ = 6e10 / (T0 * Real.sqrt T0) := by dsimp only [s]; ring

/-- Depth-2 integer-width trapezoid packer achieving waste
`≤ 3e16 * (W_int * T0 + W_int * z / T0 + 1 / (T0 * √T0))`. -/
theorem packTrapezoidInt_depth2 {T0 z χ : ℝ} (W_int : ℕ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 10000)
    (hz_pos : 0 < z) (hz_le_T : z ≤ 16 * T0 ^ 2) (hT3_le : T0 ^ 3 ≤ z / 20)
    (hχ_ge : 20 / T0 ^ 2 ≤ χ) :
    ∃ P : RegionPacking (rightTrapezoid χ z (W_int : ℝ)),
      rightTrapezoidArea χ z (W_int : ℝ) - (P.card : ℝ) ≤
        3e16 * ((W_int : ℝ) * T0 + (W_int : ℝ) * z / T0 + 1 / (T0 * Real.sqrt T0)) := by
  have hO1 := wallOracle_depth1 hT0_pos hT0_le
  rcases packTrapezoidInt W_int hT0_pos (by linarith) hz_pos hz_le_T hT3_le hχ_ge
    (by positivity) hO1 with ⟨P, hP⟩
  refine ⟨P, hP.trans ?_⟩
  have hs_pos : 0 < Real.sqrt T0 := Real.sqrt_pos.mpr hT0_pos
  have hs_sq : Real.sqrt T0 ^ 2 = T0 := Real.sq_sqrt hT0_pos.le
  have hs_le : Real.sqrt T0 ≤ 1 / 100 := by
    calc Real.sqrt T0 ≤ Real.sqrt ((1 / 100 : ℝ) ^ 2) := Real.sqrt_le_sqrt (by linarith)
      _ = 1 / 100 := Real.sqrt_sq (by norm_num)
  have hinv_T0 : 1 / T0 ≤ 1 / (T0 * Real.sqrt T0) := by
    rw [div_le_div_iff₀ hT0_pos (mul_pos hT0_pos hs_pos), one_mul, one_mul]
    nlinarith
  have hEw_sum : 1 / T0 + 6e10 / (T0 * Real.sqrt T0) ≤ 7e10 / (T0 * Real.sqrt T0) := by
    have hsum : 1 / (T0 * Real.sqrt T0) + 6e10 / (T0 * Real.sqrt T0) =
        (6e10 + 1) / (T0 * Real.sqrt T0) := by ring
    have hle : (6e10 + 1) / (T0 * Real.sqrt T0) ≤ 7e10 / (T0 * Real.sqrt T0) :=
      div_le_div_of_nonneg_right (by norm_num) (by positivity)
    linarith
  have hprod : (1 + 400 * (W_int : ℝ) * T0 ^ 3) * (1 / T0 + 6e10 / (T0 * Real.sqrt T0)) ≤
      7e10 / (T0 * Real.sqrt T0) + 2.8e11 * (W_int : ℝ) * T0 := by
    have h1 : (1 + 400 * (W_int : ℝ) * T0 ^ 3) * (1 / T0 + 6e10 / (T0 * Real.sqrt T0)) ≤
        (1 + 400 * (W_int : ℝ) * T0 ^ 3) * (7e10 / (T0 * Real.sqrt T0)) :=
      mul_le_mul_of_nonneg_left hEw_sum (by positivity)
    have h2 : 400 * (W_int : ℝ) * T0 ^ 3 * (7e10 / (T0 * Real.sqrt T0)) =
        2.8e13 * (W_int : ℝ) * T0 * Real.sqrt T0 := by
      field_simp [hT0_pos.ne', hs_pos.ne']
      have hT3 : T0 ^ 3 = T0 * T0 * Real.sqrt T0 * Real.sqrt T0 := by nlinarith [hs_sq]
      nlinarith [hs_sq]
    have h3 : 2.8e13 * (W_int : ℝ) * T0 * Real.sqrt T0 ≤ 2.8e11 * (W_int : ℝ) * T0 := by
      have hnn : 0 ≤ (W_int : ℝ) * T0 := by positivity
      nlinarith
    linarith
  have hnn1 : 0 ≤ (W_int : ℝ) * T0 := by positivity
  have hnn2 : 0 ≤ (W_int : ℝ) * z / T0 := by positivity
  have hnn3 : 0 ≤ 1 / (T0 * Real.sqrt T0) := by positivity
  have h7e : 7e10 / (T0 * Real.sqrt T0) = 7e10 * (1 / (T0 * Real.sqrt T0)) := by ring
  linarith

/-- Depth-2 real-width trapezoid packer (`W = b - δ`) peeling off a right vertical tilted-row
strip of width `⌈1 / T0⌉ - δ`. -/
theorem packTrapezoidReal_depth2 {b : ℕ} (hb : 32 ≤ b) {δ T0 χ : ℝ}
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 10000)
    (hb_ge : 2 / T0 ≤ (b : ℝ))
    (hAz_le : (mkTiltedRowAngle hb hδ0 hδ1).z ≤ 16 * T0 ^ 2)
    (hT3_le : T0 ^ 3 ≤ (mkTiltedRowAngle hb hδ0 hδ1).z / 20)
    (hχ_lo : 20 / T0 ^ 2 ≤ χ) (hχ_hi : χ ≤ 22 / T0 ^ 2) :
    let A := mkTiltedRowAngle hb hδ0 hδ1
    let W : ℝ := (b : ℝ) - δ
    ∃ P : RegionPacking (rightTrapezoid χ A.z W),
      rightTrapezoidArea χ A.z W - (P.card : ℝ) ≤
        4e16 * (W * T0 + W * A.z / T0 + 1 / (T0 * Real.sqrt T0)) := by
  intro A W
  let m_s : ℕ := Nat.ceil (1 / T0)
  have hms_ge : 1 / T0 ≤ (m_s : ℝ) := Nat.le_ceil (1 / T0)
  have hms_lt : (m_s : ℝ) < 1 / T0 + 1 := Nat.ceil_lt_add_one (by positivity)
  have h1T0_ge : (10000 : ℝ) ≤ 1 / T0 := by rw [le_div_iff₀ hT0_pos]; linarith
  have hms_ge32 : 32 ≤ m_s := by
    have : (32 : ℝ) ≤ (m_s : ℝ) := by linarith
    exact_mod_cast this
  have hms_le2 : (m_s : ℝ) ≤ 2 / T0 := by
    have h2T : 1 / T0 + 1 / T0 = 2 / T0 := by ring
    linarith
  have hms_le_b : m_s ≤ b := by
    have : (m_s : ℝ) ≤ (b : ℝ) := by linarith
    exact_mod_cast this
  let W_int : ℕ := b - m_s
  have hWint_R : (W_int : ℝ) = (b : ℝ) - (m_s : ℝ) := Nat.cast_sub hms_le_b
  have hWint_le_W : (W_int : ℝ) ≤ W := by dsimp only [W]; linarith
  let W_s : ℝ := (m_s : ℝ) - δ
  have hWs_pos : 0 < W_s := by dsimp only [W_s]; linarith
  have hWs_le : W_s ≤ 2 / T0 := by dsimp only [W_s]; linarith
  have hW_split : (W_int : ℝ) + W_s = W := by dsimp only [W, W_s]; linarith
  let H_s : ℝ := χ + A.z * (W_int : ℝ)
  have hχ_nn : 0 ≤ χ := by linarith [show 0 ≤ 20 / T0 ^ 2 by positivity]
  have hHs_nn : 0 ≤ H_s := by dsimp only [H_s]; have := A.hz_pos; positivity
  rcases packTrapezoidInt_depth2 W_int hT0_pos hT0_le A.hz_pos hAz_le hT3_le hχ_lo with ⟨P_L, hPL⟩
  rcases packTiltedRect_pure hms_ge32 hδ0 hδ1 hHs_nn with ⟨P_R0, hPR0⟩
  let A_s := mkTiltedRowAngle hms_ge32 hδ0 hδ1
  let P_R := P_R0.translate (vec2 (W_int : ℝ) 0)
  let P_comb : RegionPacking (rightTrapezoid χ A.z W) := P_L.appendHalfspace P_R
    (fun x hx => ⟨hx.1, hx.2.1.trans hWint_le_W, hx.2.2.1, hx.2.2.2⟩)
    (fun x hx => by
      have h0 := hx 0 (Set.mem_univ 0); have h1 := hx 1 (Set.mem_univ 1)
      simp only [Pi.sub_apply, vec2_0, vec2_1, sub_zero, Set.mem_Icc,
        Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one] at h0 h1
      have hx0_lo : (W_int : ℝ) ≤ x 0 := by linarith [h0.1]
      have hx0_hi : x 0 ≤ W := by linarith [h0.2, hW_split]
      exact ⟨by linarith [Nat.cast_nonneg (α := ℝ) W_int], hx0_hi, h1.1,
        by dsimp only [H_s] at h1; nlinarith [A.hz_pos, h1.2]⟩)
    (u := vec2 1 0) (Or.inl one_ne_zero) (W_int : ℝ)
    (fun x hx => by simp [dot2, hx.2.1])
    (fun x hx => by
      have h0 := hx 0 (Set.mem_univ 0)
      simp only [Pi.sub_apply, vec2_0, Set.mem_Icc, Matrix.cons_val_zero] at h0
      simp [dot2]; linarith [h0.1])
  refine ⟨P_comb, ?_⟩
  have hcard : (P_comb.card : ℝ) = (P_L.card : ℝ) + (P_R0.card : ℝ) := by
    change ((P_L.card + P_R0.card : ℕ) : ℝ) = _; push_cast; ring
  have harea : rightTrapezoidArea χ A.z W =
      rightTrapezoidArea χ A.z (W_int : ℝ) + W_s * H_s + (1 / 2 : ℝ) * A.z * W_s ^ 2 := by
    unfold rightTrapezoidArea; dsimp only [H_s]; rw [← hW_split]; ring
  have hs_pos : 0 < Real.sqrt T0 := Real.sqrt_pos.mpr hT0_pos
  have hs_sq : Real.sqrt T0 ^ 2 = T0 := Real.sq_sqrt hT0_pos.le
  have hs_le : Real.sqrt T0 ≤ 1 / 100 := by
    calc Real.sqrt T0 ≤ Real.sqrt ((1 / 100 : ℝ) ^ 2) := Real.sqrt_le_sqrt (by linarith)
      _ = 1 / 100 := Real.sqrt_sq (by norm_num)
  have hT0_inv_le : 1 / T0 ≤ 1 / (T0 * Real.sqrt T0) := by
    rw [div_le_div_iff₀ hT0_pos (mul_pos hT0_pos hs_pos), one_mul, one_mul]; nlinarith
  have h1_le_inv : (1 : ℝ) ≤ 1 / (T0 * Real.sqrt T0) := by
    rw [le_div_iff₀ (mul_pos hT0_pos hs_pos)]; nlinarith
  have hAs_z_le : A_s.z ≤ 4 * (T0 + Real.sqrt T0) := by
    have h1 : 1 / (m_s : ℝ) ≤ T0 := by
      rw [div_le_iff₀ (by linarith)]; rw [div_le_iff₀ hT0_pos] at hms_ge; linarith
    have h2 : δ / (m_s : ℝ) ≤ T0 := by
      rw [div_le_iff₀ (by linarith)]; rw [div_le_iff₀ hT0_pos] at hms_ge; nlinarith
    have h3 : Real.sqrt (δ / (m_s : ℝ)) ≤ Real.sqrt T0 := Real.sqrt_le_sqrt h2
    linarith [A_s.hz_le]
  have hAs_c_inv : 1 / A_s.c ≤ 2 := by
    have hc := A_s.hc_ge_half hms_ge32 hδ0 hδ1
    rw [div_le_iff₀ A_s.hc_pos]; linarith
  have hW_pos : 0 ≤ W := by dsimp only [W]; linarith
  have hAz_pos : 0 < A.z := A.hz_pos
  have hsqrt_inv : Real.sqrt T0 / T0 ^ 2 = 1 / (T0 * Real.sqrt T0) := by
    rw [div_eq_div_iff (by positivity) (by positivity)]
    nlinarith only [hs_sq]
  have hT0_div : T0 / T0 ^ 2 = 1 / T0 := by field_simp [hT0_pos.ne']
  have hR1 : (1 / 2 : ℝ) * A.z * W_s ^ 2 ≤ 32 * (1 / (T0 * Real.sqrt T0)) := by
    have h1 : (1 / 2 : ℝ) * A.z * W_s ^ 2 ≤ (1 / 2 : ℝ) * (16 * T0 ^ 2) * (2 / T0) ^ 2 := by
      have hWsq : W_s ^ 2 ≤ (2 / T0) ^ 2 := by nlinarith only [hWs_pos, hWs_le]
      have hAz : (1 / 2 : ℝ) * A.z ≤ (1 / 2 : ℝ) * (16 * T0 ^ 2) := by linarith only [hAz_le]
      exact mul_le_mul hAz hWsq (sq_nonneg _) (by positivity)
    have h2 : (1 / 2 : ℝ) * (16 * T0 ^ 2) * (2 / T0) ^ 2 = 32 := by field_simp [hT0_pos.ne']; ring
    linarith only [h1, h2, h1_le_inv]
  have hR2 : W_s * (1 / A_s.c) ≤ 4 * (1 / (T0 * Real.sqrt T0)) := by
    have h1 : W_s * (1 / A_s.c) ≤ (2 / T0) * 2 :=
      mul_le_mul hWs_le hAs_c_inv (div_nonneg zero_le_one A_s.hc_pos.le) (by positivity)
    have h2 : (2 / T0) * 2 = 4 * (1 / T0) := by ring
    linarith only [h1, h2, hT0_inv_le]
  have hR3 : W_s * (A_s.z * W_s) ≤ 32 * (1 / (T0 * Real.sqrt T0)) := by
    have hWsq : W_s ^ 2 ≤ (2 / T0) ^ 2 := by nlinarith only [hWs_pos, hWs_le]
    have h1 : W_s * (A_s.z * W_s) = A_s.z * W_s ^ 2 := by ring
    rw [h1]
    have h2 : A_s.z * W_s ^ 2 ≤ 4 * (T0 + Real.sqrt T0) * (2 / T0) ^ 2 :=
      mul_le_mul hAs_z_le hWsq (sq_nonneg _) (by positivity)
    have h3 : 4 * (T0 + Real.sqrt T0) * (2 / T0) ^ 2 =
        16 * (1 / T0) + 16 * (1 / (T0 * Real.sqrt T0)) := by
      calc 4 * (T0 + Real.sqrt T0) * (2 / T0) ^ 2
          = 16 * (T0 / T0 ^ 2) + 16 * (Real.sqrt T0 / T0 ^ 2) := by ring
        _ = 16 * (1 / T0) + 16 * (1 / (T0 * Real.sqrt T0)) := by rw [hT0_div, hsqrt_inv]
    linarith only [h2, h3, hT0_inv_le]
  have hR4 : H_s * A_s.z ≤ 176 * (1 / (T0 * Real.sqrt T0)) + 8 * (W * A.z / T0) := by
    have hHs_le : H_s ≤ 22 / T0 ^ 2 + W * A.z := by
      dsimp only [H_s]
      have hWA : A.z * (W_int : ℝ) ≤ W * A.z := by nlinarith only [hWint_le_W, hAz_pos]
      linarith only [hχ_hi, hWA]
    have h1 : H_s * A_s.z ≤ (22 / T0 ^ 2 + W * A.z) * (4 * (T0 + Real.sqrt T0)) :=
      mul_le_mul hHs_le hAs_z_le A_s.hz_pos.le (by positivity)
    have h2a : (22 / T0 ^ 2) * (4 * (T0 + Real.sqrt T0)) =
        88 * (1 / T0) + 88 * (1 / (T0 * Real.sqrt T0)) := by
      calc (22 / T0 ^ 2) * (4 * (T0 + Real.sqrt T0))
          = 88 * (T0 / T0 ^ 2) + 88 * (Real.sqrt T0 / T0 ^ 2) := by ring
        _ = 88 * (1 / T0) + 88 * (1 / (T0 * Real.sqrt T0)) := by rw [hT0_div, hsqrt_inv]
    have h2b : (W * A.z) * (4 * (T0 + Real.sqrt T0)) ≤ 8 * (W * A.z / T0) := by
      have hT_le : 4 * (T0 + Real.sqrt T0) ≤ 8 / T0 := by
        have h8T : 8 * (1 / T0) = 8 / T0 := by ring
        linarith only [hT0_le, hs_le, h1T0_ge, h8T]
      have hnn : 0 ≤ W * A.z := mul_nonneg hW_pos hAz_pos.le
      calc (W * A.z) * (4 * (T0 + Real.sqrt T0)) ≤ (W * A.z) * (8 / T0) :=
            mul_le_mul_of_nonneg_left hT_le hnn
        _ = 8 * (W * A.z / T0) := by ring
    linarith only [h1, h2a, h2b, hT0_inv_le]
  have hL_mono : (W_int : ℝ) * T0 + (W_int : ℝ) * A.z / T0 ≤ W * T0 + W * A.z / T0 := by
    have h1 : (W_int : ℝ) * T0 ≤ W * T0 := mul_le_mul_of_nonneg_right hWint_le_W hT0_pos.le
    have h2 : (W_int : ℝ) * A.z / T0 ≤ W * A.z / T0 :=
      div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_right hWint_le_W hAz_pos.le) hT0_pos.le
    linarith only [h1, h2]
  have hnn_T0 : 0 ≤ W * T0 := mul_nonneg hW_pos hT0_pos.le
  have hnn_z : 0 ≤ W * A.z / T0 := div_nonneg (mul_nonneg hW_pos hAz_pos.le) hT0_pos.le
  have hnn_inv : 0 ≤ 1 / (T0 * Real.sqrt T0) := by positivity
  have hPR_simp : W_s * H_s - (P_R0.card : ℝ) ≤ H_s * A_s.z + W_s * (1 / A_s.c) + W_s * (A_s.z * W_s) := by
    have h0 : W_s * H_s - (P_R0.card : ℝ) ≤ H_s * A_s.z + W_s * (1 / A_s.c + A_s.z * W_s) := hPR0
    linarith only [h0]
  rw [harea, hcard]
  linarith only [hPL, hPR_simp, hR1, hR2, hR3, hR4, hL_mono, hnn_T0, hnn_z, hnn_inv]

/-- Pack the vertical band `[0, b - δ] × [0, H_tot]` by sandwiching `packTiltedBand`
between a bottom depth-2 trapezoid and a `180°`-rotated congruent top depth-2 trapezoid. -/
theorem packVerticalBand_depth2 {b : ℕ} (hb : 32 ≤ b) {δ T0 H_tot : ℝ}
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 10000)
    (hb_ge : 2 / T0 ≤ (b : ℝ))
    (hAz_le : (mkTiltedRowAngle hb hδ0 hδ1).z ≤ 16 * T0 ^ 2)
    (hT3_le : T0 ^ 3 ≤ (mkTiltedRowAngle hb hδ0 hδ1).z / 20)
    (hH_ge : 40 / T0 ^ 2 + (mkTiltedRowAngle hb hδ0 hδ1).z * ((b : ℝ) - δ) ≤ H_tot) :
    let A := mkTiltedRowAngle hb hδ0 hδ1
    let W : ℝ := (b : ℝ) - δ
    ∃ P : RegionPacking (Set.pi Set.univ ![Set.Icc 0 W, Set.Icc 0 H_tot]),
      W * H_tot - (P.card : ℝ) ≤
        H_tot * A.z + 8e16 * (W * T0 + W * A.z / T0 + 1 / (T0 * Real.sqrt T0)) := by
  intro A W
  let χ_bot : ℝ := 20 / T0 ^ 2
  have hχbot_lo : 20 / T0 ^ 2 ≤ χ_bot := le_rfl
  have hχbot_hi : χ_bot ≤ 22 / T0 ^ 2 := by
    dsimp only [χ_bot]; exact div_le_div_of_nonneg_right (by norm_num) (by positivity)
  have hc_pos := A.hc_pos
  have hz_pos := A.hz_pos
  have hc_inv_le2 : 1 / A.c ≤ 2 := by
    have hc := A.hc_ge_half hb hδ0 hδ1
    rw [div_le_iff₀ hc_pos]; linarith
  have hW_pos : 0 < W := by
    have hbR : (32 : ℝ) ≤ (b : ℝ) := by exact_mod_cast hb
    dsimp only [W]; linarith
  have hH_rem_nn : 0 ≤ H_tot - 2 * χ_bot - A.z * W := by
    dsimp only [χ_bot]
    have h40 : 2 * (20 / T0 ^ 2) = 40 / T0 ^ 2 := by ring
    linarith
  let N : ℕ := Nat.floor ((H_tot - 2 * χ_bot - A.z * W) * A.c)
  have hN_le : (N : ℝ) ≤ (H_tot - 2 * χ_bot - A.z * W) * A.c := Nat.floor_le (by positivity)
  have hN_gt : (H_tot - 2 * χ_bot - A.z * W) * A.c - 1 < (N : ℝ) := by
    dsimp only [N]; linarith [Nat.lt_floor_add_one ((H_tot - 2 * χ_bot - A.z * W) * A.c)]
  let χ_top : ℝ := H_tot - χ_bot - (N : ℝ) / A.c - A.z * W
  have hχtop_lo : 20 / T0 ^ 2 ≤ χ_top := by
    have hNc : (N : ℝ) / A.c ≤ H_tot - 2 * χ_bot - A.z * W := (div_le_iff₀ hc_pos).mpr hN_le
    dsimp only [χ_top, χ_bot] at *; linarith
  have hχtop_hi : χ_top ≤ 22 / T0 ^ 2 := by
    have hNc : H_tot - 2 * χ_bot - A.z * W - 1 / A.c < (N : ℝ) / A.c := by
      rw [lt_div_iff₀ hc_pos]; linarith [show (1 / A.c) * A.c = 1 by field_simp [hc_pos.ne']]
    have h2le : (2 : ℝ) ≤ 2 / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith
    have h22 : 20 / T0 ^ 2 + 2 / T0 ^ 2 = 22 / T0 ^ 2 := by ring
    dsimp only [χ_top, χ_bot] at *; linarith
  rcases packTrapezoidReal_depth2 hb hδ0 hδ1 hT0_pos hT0_le hb_ge hAz_le hT3_le hχbot_lo hχbot_hi
    with ⟨P_bot, hPbot⟩
  rcases packTiltedBand A χ_bot N with ⟨P_mid, hPmid_card⟩
  rcases packTrapezoidReal_depth2 hb hδ0 hδ1 hT0_pos hT0_le hb_ge hAz_le hT3_le hχtop_lo hχtop_hi
    with ⟨P_top0, hPtop0⟩
  let v180 : Fin 2 → ℝ := vec2 W H_tot
  let Ω_top : Set (Fin 2 → ℝ) :=
    {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ W ∧ χ_bot + (N : ℝ) / A.c + A.z * x 0 ≤ x 1 ∧ x 1 ≤ H_tot}
  let P_top : RegionPacking Ω_top :=
    P_top0.rigidMap (-1) 0 (by norm_num) v180 (fun p hp => by
      have h0 : vec2 (v180 0 + (-1) * p 0 - 0 * p 1) (v180 1 + 0 * p 0 + (-1) * p 1) 0 = W - p 0 := by
        simp [v180]; ring
      have h1 : vec2 (v180 0 + (-1) * p 0 - 0 * p 1) (v180 1 + 0 * p 0 + (-1) * p 1) 1 = H_tot - p 1 := by
        simp [v180]; ring
      change 0 ≤ _ ∧ _ ∧ _ ∧ _
      rw [h0, h1]
      exact ⟨by linarith [hp.2.1], by linarith [hp.1],
        by dsimp only [χ_top] at hp; linarith [hp.2.2.2], by linarith [hp.2.2.1]⟩)
  let u_sl : Fin 2 → ℝ := vec2 (-A.z) 1
  have hu_sl : u_sl 0 ≠ 0 ∨ u_sl 1 ≠ 0 := Or.inr one_ne_zero
  have hdot_sl : ∀ x : Fin 2 → ℝ, dot2 u_sl x = x 1 - A.z * x 0 := fun x => by
    simp [dot2, u_sl]; ring
  let Ω_bm : Set (Fin 2 → ℝ) :=
    {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ W ∧ 0 ≤ x 1 ∧ x 1 ≤ χ_bot + A.z * x 0 + (N : ℝ) / A.c}
  let P_bm : RegionPacking Ω_bm :=
    P_bot.appendHalfspace P_mid
      (fun x hx => ⟨hx.1, hx.2.1, hx.2.2.1, by linarith [hx.2.2.2, show 0 ≤ (N : ℝ) / A.c by positivity]⟩)
      (fun x hx => ⟨hx.1, hx.2.1, by linarith [hx.2.2.1, show 0 ≤ χ_bot by positivity, mul_nonneg hz_pos.le hx.1], hx.2.2.2⟩)
      hu_sl χ_bot
      (fun x hx => by change dot2 u_sl x ≤ χ_bot; rw [hdot_sl]; linarith [hx.2.2.2])
      (fun x hx => by change χ_bot ≤ dot2 u_sl x; rw [hdot_sl]; linarith [hx.2.2.1])
  let P_all : RegionPacking (Set.pi Set.univ ![Set.Icc 0 W, Set.Icc 0 H_tot]) :=
    P_bm.appendHalfspace P_top
      (fun x hx j _ => by
        fin_cases j
        · change 0 ≤ x 0 ∧ x 0 ≤ W; exact ⟨hx.1, hx.2.1⟩
        · change 0 ≤ x 1 ∧ x 1 ≤ H_tot
          have h1 : x 1 ≤ H_tot := by
            have hzx : A.z * x 0 ≤ A.z * W := mul_le_mul_of_nonneg_left hx.2.1 hz_pos.le
            have hNc : (N : ℝ) / A.c ≤ H_tot - 2 * χ_bot - A.z * W := (div_le_iff₀ hc_pos).mpr hN_le
            have hχnn : 0 ≤ χ_bot := by positivity
            linarith [hx.2.2.2]
          exact ⟨hx.2.2.1, h1⟩)
      (fun x hx j _ => by
        fin_cases j
        · change 0 ≤ x 0 ∧ x 0 ≤ W; exact ⟨hx.1, hx.2.1⟩
        · change 0 ≤ x 1 ∧ x 1 ≤ H_tot
          have h1 : 0 ≤ x 1 := by
            have : 0 ≤ χ_bot + (N : ℝ) / A.c + A.z * x 0 := by
              have : 0 ≤ χ_bot := by positivity
              have : 0 ≤ (N : ℝ) / A.c := by positivity
              have : 0 ≤ A.z * x 0 := mul_nonneg hz_pos.le hx.1
              linarith
            linarith [hx.2.2.1]
          exact ⟨h1, hx.2.2.2⟩)
      hu_sl (χ_bot + (N : ℝ) / A.c)
      (fun x hx => by change dot2 u_sl x ≤ χ_bot + (N : ℝ) / A.c; rw [hdot_sl]; linarith [hx.2.2.2])
      (fun x hx => by change χ_bot + (N : ℝ) / A.c ≤ dot2 u_sl x; rw [hdot_sl]; linarith [hx.2.2.1])
  refine ⟨P_all, ?_⟩
  have hcard : (P_all.card : ℝ) = (P_bot.card : ℝ) + ((N : ℝ) * (b : ℝ)) + (P_top0.card : ℝ) := by
    change (((P_bot.card + P_mid.card) + P_top0.card : ℕ) : ℝ) = _
    rw [hPmid_card]; push_cast; ring
  have harea : W * H_tot =
      rightTrapezoidArea χ_bot A.z W + W * ((N : ℝ) / A.c) + rightTrapezoidArea χ_top A.z W := by
    unfold rightTrapezoidArea; dsimp only [χ_top]; ring
  have hmid_waste : W * ((N : ℝ) / A.c) - (N : ℝ) * (b : ℝ) ≤ H_tot * A.z := by
    have h1 : W * ((N : ℝ) / A.c) - (N : ℝ) * (b : ℝ) = (N : ℝ) * A.z := by
      rw [A.hz_eq]
      have hWb : W = (b : ℝ) * A.c + A.s := by dsimp only [W]; linarith [A.hwidth]
      rw [hWb]; field_simp [hc_pos.ne']; ring
    rw [h1]
    have hN_le_H : (N : ℝ) ≤ H_tot := by
      have h1 : (N : ℝ) ≤ H_tot * A.c := by
        nlinarith [hN_le, show 0 ≤ 2 * χ_bot + A.z * W by positivity]
      have hH_nn : 0 ≤ H_tot := by linarith [show 0 ≤ 40 / T0 ^ 2 + A.z * W by positivity]
      nlinarith [A.hc_le1]
    exact mul_le_mul_of_nonneg_right hN_le_H hz_pos.le
  rw [harea, hcard]
  linarith [hPbot, hPtop0, hmid_waste]

private theorem three_phase_build (k : ℕ) (δ : ℝ) (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (b : ℕ) (hb : 32 ≤ b) (hbk : b ≤ k / 2) (T0 : ℝ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 10000) (hb_ge : 2 / T0 ≤ (b : ℝ))
    (hAz_le : (mkTiltedRowAngle hb hδ0 hδ1).z ≤ 16 * T0 ^ 2)
    (hT3_le : T0 ^ 3 ≤ (mkTiltedRowAngle hb hδ0 hδ1).z / 20)
    (hH_ge : 40 / T0 ^ 2 + (mkTiltedRowAngle hb hδ0 hδ1).z * ((b : ℝ) - δ) ≤ (k : ℝ) - (b : ℝ)) :
    let A := mkTiltedRowAngle hb hδ0 hδ1
    ∃ P : Packing ((k : ℝ) - δ),
      wastedArea P ≤
        2 * (k : ℝ) * A.z + 16e16 * ((b : ℝ) * T0 + (b : ℝ) * A.z / T0 + 1 / (T0 * Real.sqrt T0)) := by
  intro A
  let L : ℝ := (k : ℝ) - δ
  let W : ℝ := (b : ℝ) - δ
  have hkb_R : ((k - b : ℕ) : ℝ) = (k : ℝ) - (b : ℝ) := Nat.cast_sub (by omega)
  have hH1 : 40 / T0 ^ 2 + A.z * W ≤ (k : ℝ) - (b : ℝ) := hH_ge
  have hH2 : 40 / T0 ^ 2 + A.z * W ≤ L := by
    dsimp only [L]; have : (1 : ℝ) ≤ (b : ℝ) := by exact_mod_cast (by omega : 1 ≤ b)
    linarith
  -- 1. Core `[0, k - b]²`
  let P_core := (axisGrid2D (k - b) (k - b)).1
  -- 2. Top band `[0, k - b] × [k - b, L]` = `+90°` rotated vertical band `[0, W] × [0, k - b]`
  rcases packVerticalBand_depth2 hb hδ0 hδ1 hT0_pos hT0_le hb_ge hAz_le hT3_le hH1 with ⟨P_top0, hPtop0⟩
  let v_top : Fin 2 → ℝ := vec2 ((k : ℝ) - (b : ℝ)) ((k : ℝ) - (b : ℝ))
  let Ω_top : Set (Fin 2 → ℝ) := Set.pi Set.univ ![Set.Icc 0 ((k : ℝ) - (b : ℝ)), Set.Icc ((k : ℝ) - (b : ℝ)) L]
  let P_top : RegionPacking Ω_top :=
    P_top0.rigidMap 0 1 (by norm_num) v_top (fun p hp j _ => by
      have hp0 := hp 0 (Set.mem_univ 0); have hp1 := hp 1 (Set.mem_univ 1)
      simp only [Set.mem_Icc, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one] at hp0 hp1
      fin_cases j
      · change 0 ≤ v_top 0 + 0 * p 0 - 1 * p 1 ∧ v_top 0 + 0 * p 0 - 1 * p 1 ≤ (k : ℝ) - (b : ℝ)
        simp only [v_top, vec2_0, zero_mul, add_zero, one_mul]
        exact ⟨by linarith [hp1.2], by linarith [hp1.1]⟩
      · change (k : ℝ) - (b : ℝ) ≤ v_top 1 + 1 * p 0 + 0 * p 1 ∧ v_top 1 + 1 * p 0 + 0 * p 1 ≤ L
        simp only [v_top, vec2_1, one_mul, zero_mul, add_zero]
        dsimp only [L, W] at *; exact ⟨by linarith [hp0.1], by linarith [hp0.2]⟩)
  -- 3. Right band `[k - b, L] × [0, L]` = translated vertical band `[0, W] × [0, L]`
  rcases packVerticalBand_depth2 hb hδ0 hδ1 hT0_pos hT0_le hb_ge hAz_le hT3_le hH2 with ⟨P_right0, hPright0⟩
  let P_right := P_right0.translate (vec2 ((k : ℝ) - (b : ℝ)) 0)
  -- Glue Core + Top across `y = k - b` into `[0, k - b] × [0, L]`
  let Ω_left : Set (Fin 2 → ℝ) := Set.pi Set.univ ![Set.Icc 0 ((k : ℝ) - (b : ℝ)), Set.Icc 0 L]
  let P_left : RegionPacking Ω_left :=
    P_core.appendHalfspace P_top
      (fun x hx j _ => by
        have h0 := hx 0 (Set.mem_univ 0); have h1 := hx 1 (Set.mem_univ 1)
        simp only [Set.mem_Icc, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one, hkb_R] at h0 h1
        fin_cases j
        · change 0 ≤ x 0 ∧ x 0 ≤ (k : ℝ) - (b : ℝ); exact h0
        · change 0 ≤ x 1 ∧ x 1 ≤ L
          have hb1 : (1 : ℝ) ≤ (b : ℝ) := by exact_mod_cast (by omega : 1 ≤ b)
          dsimp only [L]; exact ⟨h1.1, by linarith [h1.2]⟩)
      (fun x hx j _ => by
        have h0 := hx 0 (Set.mem_univ 0); have h1 := hx 1 (Set.mem_univ 1)
        simp only [Set.mem_Icc, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one] at h0 h1
        fin_cases j
        · change 0 ≤ x 0 ∧ x 0 ≤ (k : ℝ) - (b : ℝ); exact h0
        · change 0 ≤ x 1 ∧ x 1 ≤ L
          have hkb_nn : 0 ≤ (k : ℝ) - (b : ℝ) := by rw [← hkb_R]; exact Nat.cast_nonneg _
          exact ⟨by linarith [h1.1], h1.2⟩)
      (u := vec2 0 1) (Or.inr one_ne_zero) ((k : ℝ) - (b : ℝ))
      (fun x hx => by
        have h1 := hx 1 (Set.mem_univ 1)
        simp only [Set.mem_Icc, Matrix.cons_val_one, Matrix.cons_val_fin_one, hkb_R] at h1
        simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add]; exact h1.2)
      (fun x hx => by
        have h1 := hx 1 (Set.mem_univ 1)
        simp only [Set.mem_Icc, Matrix.cons_val_one, Matrix.cons_val_fin_one] at h1
        simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add]; exact h1.1)
  -- Glue Left + Right across `x = k - b` into `box2D L`
  let P_box_reg : RegionPacking (box2D L) :=
    P_left.appendHalfspace P_right
      (fun x hx j _ => by
        have h0 := hx 0 (Set.mem_univ 0); have h1 := hx 1 (Set.mem_univ 1)
        simp only [Set.mem_Icc, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one] at h0 h1
        fin_cases j
        · change 0 ≤ x 0 ∧ x 0 ≤ L
          have hb1 : (1 : ℝ) ≤ (b : ℝ) := by exact_mod_cast (by omega : 1 ≤ b)
          dsimp only [L]; exact ⟨h0.1, by linarith [h0.2]⟩
        · change 0 ≤ x 1 ∧ x 1 ≤ L; exact h1)
      (fun x hx j _ => by
        have h0 := hx 0 (Set.mem_univ 0); have h1 := hx 1 (Set.mem_univ 1)
        simp only [Pi.sub_apply, vec2_0, vec2_1, sub_zero, Set.mem_Icc,
          Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one] at h0 h1
        have hkb_nn : 0 ≤ (k : ℝ) - (b : ℝ) := by rw [← hkb_R]; exact Nat.cast_nonneg _
        fin_cases j
        · change 0 ≤ x 0 ∧ x 0 ≤ L; dsimp only [L, W] at *; exact ⟨by linarith [h0.1], by linarith [h0.2]⟩
        · change 0 ≤ x 1 ∧ x 1 ≤ L; exact h1)
      (u := vec2 1 0) (Or.inl one_ne_zero) ((k : ℝ) - (b : ℝ))
      (fun x hx => by
        have h0 := hx 0 (Set.mem_univ 0)
        simp only [Set.mem_Icc, Matrix.cons_val_zero] at h0
        simp only [dot2, vec2_0, vec2_1, one_mul, zero_mul, add_zero]; exact h0.2)
      (fun x hx => by
        have h0 := hx 0 (Set.mem_univ 0)
        simp only [Pi.sub_apply, vec2_0, Set.mem_Icc, Matrix.cons_val_zero] at h0
        change (k : ℝ) - (b : ℝ) ≤ dot2 (vec2 1 0) x
        simp only [dot2, vec2_0, vec2_1, one_mul, zero_mul, add_zero]; linarith [h0.1])
  refine ⟨P_box_reg.toPacking, ?_⟩
  unfold wastedArea
  rw [P_box_reg.toPacking_card]
  have hcard : (P_box_reg.card : ℝ) = ((k : ℝ) - (b : ℝ)) ^ 2 + (P_top0.card : ℝ) + (P_right0.card : ℝ) := by
    have hcore : (P_core.card : ℝ) = ((k : ℝ) - (b : ℝ)) ^ 2 := by
      dsimp only [P_core]; rw [(axisGrid2D (k - b) (k - b)).2]
      rw [Nat.cast_mul, hkb_R]; ring
    change ((((P_core.card + P_top0.card) + P_right0.card : ℕ) : ℝ)) = _
    push_cast; linarith
  have harea : L ^ (2 : ℕ) = ((k : ℝ) - (b : ℝ)) ^ 2 + W * ((k : ℝ) - (b : ℝ)) + W * L := by
    dsimp only [L, W]; ring
  rw [harea, hcard]
  have hW_le_b : W ≤ (b : ℝ) := by dsimp only [W]; linarith
  have hkb_le_k : (k : ℝ) - (b : ℝ) ≤ (k : ℝ) := by linarith [Nat.cast_nonneg (α := ℝ) b]
  have hL_le_k : L ≤ (k : ℝ) := by dsimp only [L]; linarith
  have h1 : ((k : ℝ) - (b : ℝ)) * A.z ≤ (k : ℝ) * A.z := mul_le_mul_of_nonneg_right hkb_le_k A.hz_pos.le
  have h2 : L * A.z ≤ (k : ℝ) * A.z := mul_le_mul_of_nonneg_right hL_le_k A.hz_pos.le
  have h3 : W * T0 ≤ (b : ℝ) * T0 := mul_le_mul_of_nonneg_right hW_le_b hT0_pos.le
  have h4 : W * A.z / T0 ≤ (b : ℝ) * A.z / T0 :=
    div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_right hW_le_b A.hz_pos.le) hT0_pos.le
  linarith [hPtop0, hPright0]

private theorem three_phase_phase1 (k : ℕ) (hsmall : 10 ^ 24 ≤ k) (δ : ℝ)
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (hk_1_8 : (1000 : ℝ) ≤ (k : ℝ) ^ ((1 : ℝ) / 8))
    (hP1 : δ ≤ (k : ℝ) ^ (-(5 : ℝ) / 8)) :
    ∃ P : Packing ((k : ℝ) - δ),
      wastedArea P ≤ (2 * 16 + 16e16 * (1 + 16 + 1)) * (k : ℝ) ^ ((3 : ℝ) / 8) := by
  have hk_ge : (10 : ℝ) ^ (24 : ℕ) ≤ (k : ℝ) := by exact_mod_cast hsmall
  have hkR_pos : (0 : ℝ) < (k : ℝ) := by positivity
  have hkR_ge2 : (2 : ℝ) ≤ (k : ℝ) := by linarith [show (2 : ℝ) ≤ (10 : ℝ) ^ (24 : ℕ) by norm_num]
  let M1 : ℝ := (k : ℝ) ^ ((3 : ℝ) / 8)
  let b0 : ℝ := (k : ℝ) ^ ((5 : ℝ) / 8)
  let b : ℕ := Nat.floor b0
  let T0 : ℝ := (k : ℝ) ^ (-(1 : ℝ) / 4)
  have hb0_pos : 0 < b0 := Real.rpow_pos_of_pos hkR_pos _
  have hb0_ge : (1000 : ℝ) ≤ b0 := by
    calc (1000 : ℝ) ≤ (k : ℝ) ^ ((1 : ℝ) / 8) := hk_1_8
      _ ≤ (k : ℝ) ^ ((5 : ℝ) / 8) := Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)
  have hb_le : (b : ℝ) ≤ b0 := Nat.floor_le hb0_pos.le
  have hb_ge_half : (1 / 2 : ℝ) * b0 ≤ (b : ℝ) := by
    have hfl : b0 - 1 < (b : ℝ) := by dsimp only [b]; linarith [Nat.lt_floor_add_one b0]
    linarith
  have hb32 : 32 ≤ b := by
    have h32 : (32 : ℝ) ≤ (b : ℝ) := by linarith
    exact_mod_cast h32
  have hb_half_k : b ≤ k / 2 := by
    have h1 : b0 ≤ (k : ℝ) / 2 := by
      have hk38 : (2 : ℝ) ≤ (k : ℝ) ^ ((3 : ℝ) / 8) := by
        calc (2 : ℝ) ≤ (1000 : ℝ) := by norm_num
          _ ≤ (k : ℝ) ^ ((1 : ℝ) / 8) := hk_1_8
          _ ≤ (k : ℝ) ^ ((3 : ℝ) / 8) := Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)
      have hmul : b0 * (k : ℝ) ^ ((3 : ℝ) / 8) = (k : ℝ) := by
        dsimp only [b0]; rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith
    have hb2 : ((2 * b : ℕ) : ℝ) ≤ (k : ℝ) := by push_cast; linarith
    have hb2N : 2 * b ≤ k := by exact_mod_cast hb2
    omega
  have hT0_pos : 0 < T0 := Real.rpow_pos_of_pos hkR_pos _
  have hT0_inv : 1 / T0 = (k : ℝ) ^ ((1 : ℝ) / 4) := by
    dsimp only [T0]; rw [one_div, ← Real.rpow_neg hkR_pos.le]; norm_num
  have hT0_le : T0 ≤ 1 / 10000 := by
    have hk14 : (10000 : ℝ) ≤ (k : ℝ) ^ ((1 : ℝ) / 4) := by
      have h2 : (k : ℝ) ^ ((1 : ℝ) / 8) * (k : ℝ) ^ ((1 : ℝ) / 8) = (k : ℝ) ^ ((1 : ℝ) / 4) := by
        rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith
    rw [le_div_iff₀ (by norm_num : (0 : ℝ) < 10000)]
    have hmul : T0 * (k : ℝ) ^ ((1 : ℝ) / 4) = 1 := by
      dsimp only [T0]; rw [← Real.rpow_add hkR_pos]; norm_num
    nlinarith
  have hb_ge_2T : 2 / T0 ≤ (b : ℝ) := by
    have h1 : 2 / T0 = 2 * (k : ℝ) ^ ((1 : ℝ) / 4) := by rw [div_eq_mul_one_div, hT0_inv]
    rw [h1]
    have h2 : (k : ℝ) ^ ((1 : ℝ) / 4) * (k : ℝ) ^ ((3 : ℝ) / 8) = b0 := by
      dsimp only [b0]; rw [← Real.rpow_add hkR_pos]; norm_num
    have hk38 : (4 : ℝ) ≤ (k : ℝ) ^ ((3 : ℝ) / 8) := by
      calc (4 : ℝ) ≤ 1000 := by norm_num
        _ ≤ (k : ℝ) ^ ((1 : ℝ) / 8) := hk_1_8
        _ ≤ (k : ℝ) ^ ((3 : ℝ) / 8) := Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)
    have hpos14 : 0 < (k : ℝ) ^ ((1 : ℝ) / 4) := Real.rpow_pos_of_pos hkR_pos _
    nlinarith
  let A := mkTiltedRowAngle hb32 hδ0 hδ1
  have hb0_inv : 1 / b0 = (k : ℝ) ^ (-(5 : ℝ) / 8) := by
    dsimp only [b0]; rw [one_div, ← Real.rpow_neg hkR_pos.le, ← neg_div]
  have hAz_hi : A.z ≤ 16 * (k : ℝ) ^ (-(5 : ℝ) / 8) := by
    have h1b : 1 / (b : ℝ) ≤ 2 * (k : ℝ) ^ (-(5 : ℝ) / 8) := by
      rw [← hb0_inv]
      calc 1 / (b : ℝ) ≤ 1 / ((1 / 2 : ℝ) * b0) :=
            div_le_div_of_nonneg_left zero_le_one (by positivity) hb_ge_half
        _ = 2 * (1 / b0) := by ring
    have hsq : Real.sqrt (δ / (b : ℝ)) ≤ 2 * (k : ℝ) ^ (-(5 : ℝ) / 8) := by
      have hsq1 : δ / (b : ℝ) ≤ (2 * (k : ℝ) ^ (-(5 : ℝ) / 8)) ^ 2 := by
        have h1 : δ / (b : ℝ) ≤ (k : ℝ) ^ (-(5 : ℝ) / 8) / ((1 / 2 : ℝ) * b0) :=
          div_le_div₀ (by positivity) hP1 (by positivity) hb_ge_half
        have h2 : (k : ℝ) ^ (-(5 : ℝ) / 8) / ((1 / 2 : ℝ) * b0) = 2 * ((k : ℝ) ^ (-(5 : ℝ) / 8)) ^ 2 := by
          rw [show (k : ℝ) ^ (-(5 : ℝ) / 8) / ((1 / 2 : ℝ) * b0) = 2 * ((k : ℝ) ^ (-(5 : ℝ) / 8) * (1 / b0)) by ring,
            hb0_inv]; ring
        nlinarith [sq_nonneg ((k : ℝ) ^ (-(5 : ℝ) / 8))]
      calc Real.sqrt (δ / (b : ℝ)) ≤ Real.sqrt ((2 * (k : ℝ) ^ (-(5 : ℝ) / 8)) ^ 2) := Real.sqrt_le_sqrt hsq1
        _ = 2 * (k : ℝ) ^ (-(5 : ℝ) / 8) := Real.sqrt_sq (by positivity)
    linarith [A.hz_le]
  have hAz_le : A.z ≤ 16 * T0 ^ 2 := by
    have h1 : (k : ℝ) ^ (-(5 : ℝ) / 8) ≤ T0 ^ 2 := by
      have hTsq : T0 ^ 2 = (k : ℝ) ^ (-(1 : ℝ) / 2) := by
        dsimp only [T0]; rw [← Real.rpow_natCast, ← Real.rpow_mul hkR_pos.le]; norm_num
      rw [hTsq]; exact Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)
    linarith
  have hT3_le : T0 ^ 3 ≤ A.z / 20 := by
    have hAz_lo : (k : ℝ) ^ (-(5 : ℝ) / 8) ≤ A.z := by
      rw [← hb0_inv]
      exact le_trans (div_le_div_of_nonneg_left zero_le_one (by exact_mod_cast (by omega : 0 < b)) hb_le) A.hz_ge
    have hT3_eq : T0 ^ 3 = (k : ℝ) ^ (-(5 : ℝ) / 8) * (k : ℝ) ^ (-(1 : ℝ) / 8) := by
      dsimp only [T0]; rw [← Real.rpow_natCast, ← Real.rpow_mul hkR_pos.le, ← Real.rpow_add hkR_pos]; norm_num
    have hneg18 : (k : ℝ) ^ (-(1 : ℝ) / 8) ≤ 1 / 20 := by
      rw [neg_div, Real.rpow_neg hkR_pos.le, inv_eq_one_div]
      exact div_le_div_of_nonneg_left zero_le_one (by norm_num) (by linarith)
    rw [hT3_eq]
    have hpos : 0 < (k : ℝ) ^ (-(5 : ℝ) / 8) := Real.rpow_pos_of_pos hkR_pos _
    nlinarith
  have hH_ge : 40 / T0 ^ 2 + A.z * ((b : ℝ) - δ) ≤ (k : ℝ) - (b : ℝ) := by
    have h40 : 40 / T0 ^ 2 = 40 * (k : ℝ) ^ ((1 : ℝ) / 2) := by
      dsimp only [T0]; rw [← Real.rpow_natCast, ← Real.rpow_mul hkR_pos.le, div_eq_mul_inv,
        ← Real.rpow_neg hkR_pos.le]; norm_num
    have hAb : A.z * ((b : ℝ) - δ) ≤ 16 := by
      have h1 : A.z * ((b : ℝ) - δ) ≤ (16 * (k : ℝ) ^ (-(5 : ℝ) / 8)) * b0 :=
        mul_le_mul hAz_hi (by linarith) (by linarith [show (32 : ℝ) ≤ (b : ℝ) by exact_mod_cast hb32]) (by positivity)
      have h2 : (k : ℝ) ^ (-(5 : ℝ) / 8) * b0 = 1 := by
        dsimp only [b0]; rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith
    have hk12_le : 40 * (k : ℝ) ^ ((1 : ℝ) / 2) + 16 ≤ (k : ℝ) / 2 := by
      have hk12 : (1000 : ℝ) ≤ (k : ℝ) ^ ((1 : ℝ) / 2) :=
        hk_1_8.trans (Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num))
      have hsq : (k : ℝ) ^ ((1 : ℝ) / 2) * (k : ℝ) ^ ((1 : ℝ) / 2) = (k : ℝ) := by
        rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith
    have hbk_R : (b : ℝ) ≤ (k : ℝ) / 2 := by
      have h2b : ((2 * b : ℕ) : ℝ) ≤ (k : ℝ) := by exact_mod_cast (by omega : 2 * b ≤ k)
      push_cast at h2b; linarith
    linarith
  rcases three_phase_build k δ hδ0 hδ1 b hb32 hb_half_k T0 hT0_pos hT0_le hb_ge_2T hAz_le hT3_le hH_ge with ⟨P, hP⟩
  refine ⟨P, hP.trans ?_⟩
  have ht1 : (k : ℝ) * A.z ≤ 16 * M1 := by
    have h1 : (k : ℝ) * (16 * (k : ℝ) ^ (-(5 : ℝ) / 8)) = 16 * M1 := by
      dsimp only [M1]; rw [show (k : ℝ) * (16 * (k : ℝ) ^ (-(5 : ℝ) / 8)) = 16 * ((k : ℝ) ^ (1 : ℝ) * (k : ℝ) ^ (-(5 : ℝ) / 8)) by
        rw [Real.rpow_one]; ring, ← Real.rpow_add hkR_pos]; norm_num
    nlinarith [mul_le_mul_of_nonneg_left hAz_hi hkR_pos.le]
  have ht2 : (b : ℝ) * T0 ≤ M1 := by
    have h1 : b0 * T0 = M1 := by dsimp only [b0, T0, M1]; rw [← Real.rpow_add hkR_pos]; norm_num
    nlinarith [mul_le_mul_of_nonneg_right hb_le hT0_pos.le]
  have ht3 : (b : ℝ) * A.z / T0 ≤ 16 * M1 := by
    have h1 : (b : ℝ) * A.z ≤ 16 := by
      have h2 : (b : ℝ) * A.z ≤ b0 * (16 * (k : ℝ) ^ (-(5 : ℝ) / 8)) :=
        mul_le_mul hb_le hAz_hi A.hz_pos.le hb0_pos.le
      have h3 : b0 * (k : ℝ) ^ (-(5 : ℝ) / 8) = 1 := by dsimp only [b0]; rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith
    have h2 : 16 / T0 = 16 * (k : ℝ) ^ ((1 : ℝ) / 4) := by rw [div_eq_mul_one_div, hT0_inv]
    have h3 : (k : ℝ) ^ ((1 : ℝ) / 4) ≤ M1 := Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)
    have h4 : (b : ℝ) * A.z / T0 ≤ 16 / T0 := div_le_div_of_nonneg_right h1 hT0_pos.le
    linarith
  have ht4 : 1 / (T0 * Real.sqrt T0) = M1 := by
    rw [Real.sqrt_eq_rpow]
    dsimp only [T0, M1]
    rw [← Real.rpow_mul hkR_pos.le, ← Real.rpow_add hkR_pos, one_div, ← Real.rpow_neg hkR_pos.le]; norm_num
  linarith [ht1, ht2, ht3, ht4]

private theorem three_phase_phase2 (k : ℕ) (hsmall : 10 ^ 24 ≤ k) (δ : ℝ)
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (hk_1_8 : (1000 : ℝ) ≤ (k : ℝ) ^ ((1 : ℝ) / 8))
    (hk_1_7 : (1000 : ℝ) ≤ (k : ℝ) ^ ((1 : ℝ) / 7))
    (hP1 : (k : ℝ) ^ (-(5 : ℝ) / 8) < δ) (hP2 : δ ≤ (k : ℝ) ^ (-(3 : ℝ) / 7)) :
    ∃ P : Packing ((k : ℝ) - δ),
      wastedArea P ≤ (2 * 16 + 16e16 * (1 + 16 + 1)) * ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) := by
  have hk_ge : (10 : ℝ) ^ (24 : ℕ) ≤ (k : ℝ) := by exact_mod_cast hsmall
  have hkR_pos : (0 : ℝ) < (k : ℝ) := by positivity
  have hkR_ge2 : (2 : ℝ) ≤ (k : ℝ) := by linarith [show (2 : ℝ) ≤ (10 : ℝ) ^ (24 : ℕ) by norm_num]
  let M2 : ℝ := (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)
  let b0 : ℝ := (k : ℝ) ^ ((10 : ℝ) / 11) * δ ^ ((5 : ℝ) / 11)
  let b : ℕ := Nat.floor b0
  let T0 : ℝ := (k : ℝ) ^ (-(4 : ℝ) / 11) * δ ^ (-(2 : ℝ) / 11)
  let z0 : ℝ := (k : ℝ) ^ (-(5 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)
  have hb0_pos : 0 < b0 := by positivity
  have hT0_pos : 0 < T0 := by positivity
  have hz0_pos : 0 < z0 := by positivity
  have hδ_lo : (k : ℝ) ^ (-(5 : ℝ) / 8) ≤ δ := hP1.le
  have hratio_lo : (k : ℝ) ^ (-(5 : ℝ) / 11) * δ ^ (-(8 : ℝ) / 11) ≤ 1 := by
    have h1 : δ ^ (-(8 : ℝ) / 11) ≤ ((k : ℝ) ^ (-(5 : ℝ) / 8)) ^ (-(8 : ℝ) / 11) :=
      Real.rpow_le_rpow_of_nonpos (Real.rpow_pos_of_pos hkR_pos _) hδ_lo (by norm_num)
    have h2 : ((k : ℝ) ^ (-(5 : ℝ) / 8)) ^ (-(8 : ℝ) / 11) = (k : ℝ) ^ ((5 : ℝ) / 11) := by
      rw [← Real.rpow_mul hkR_pos.le]; norm_num
    have h3 : (k : ℝ) ^ (-(5 : ℝ) / 11) * (k : ℝ) ^ ((5 : ℝ) / 11) = 1 := by
      rw [← Real.rpow_add hkR_pos]; norm_num
    nlinarith only [h1, h2, h3, Real.rpow_pos_of_pos hkR_pos (-(5 : ℝ) / 11)]
  have hratio_hi : (k : ℝ) ^ ((3 : ℝ) / 11) * δ ^ ((7 : ℝ) / 11) ≤ 1 := by
    have h1 : δ ^ ((7 : ℝ) / 11) ≤ ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ ((7 : ℝ) / 11) :=
      Real.rpow_le_rpow hδ0.le hP2 (by norm_num)
    have h2 : ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ ((7 : ℝ) / 11) = (k : ℝ) ^ (-(3 : ℝ) / 11) := by
      rw [← Real.rpow_mul hkR_pos.le]; norm_num
    have h3 : (k : ℝ) ^ ((3 : ℝ) / 11) * (k : ℝ) ^ (-(3 : ℝ) / 11) = 1 := by
      rw [← Real.rpow_add hkR_pos]; norm_num
    nlinarith only [h1, h2, h3, Real.rpow_pos_of_pos hkR_pos ((3 : ℝ) / 11)]
  have hb0_ge_58 : (k : ℝ) ^ ((5 : ℝ) / 8) ≤ b0 := by
    have h1 : ((k : ℝ) ^ (-(5 : ℝ) / 8)) ^ ((5 : ℝ) / 11) ≤ δ ^ ((5 : ℝ) / 11) :=
      Real.rpow_le_rpow (Real.rpow_pos_of_pos hkR_pos _).le hδ_lo (by norm_num)
    have h2 : (k : ℝ) ^ ((10 : ℝ) / 11) * ((k : ℝ) ^ (-(5 : ℝ) / 8)) ^ ((5 : ℝ) / 11) = (k : ℝ) ^ ((5 : ℝ) / 8) := by
      rw [← Real.rpow_mul hkR_pos.le, ← Real.rpow_add hkR_pos]; norm_num
    dsimp only [b0]; nlinarith only [h1, h2, Real.rpow_pos_of_pos hkR_pos ((10 : ℝ) / 11)]
  have hb0_le_57 : b0 ≤ (k : ℝ) ^ ((5 : ℝ) / 7) := by
    have h1 : δ ^ ((5 : ℝ) / 11) ≤ ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ ((5 : ℝ) / 11) :=
      Real.rpow_le_rpow hδ0.le hP2 (by norm_num)
    have h2 : (k : ℝ) ^ ((10 : ℝ) / 11) * ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ ((5 : ℝ) / 11) = (k : ℝ) ^ ((5 : ℝ) / 7) := by
      rw [← Real.rpow_mul hkR_pos.le, ← Real.rpow_add hkR_pos]; norm_num
    dsimp only [b0]; nlinarith only [h1, h2, Real.rpow_pos_of_pos hkR_pos ((10 : ℝ) / 11)]
  have hb0_ge1000 : (1000 : ℝ) ≤ b0 :=
    le_trans hk_1_8 (le_trans (Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)) hb0_ge_58)
  have hb_le : (b : ℝ) ≤ b0 := Nat.floor_le hb0_pos.le
  have hb_ge_half : (1 / 2 : ℝ) * b0 ≤ (b : ℝ) := by
    have hfl : b0 - 1 < (b : ℝ) := by dsimp only [b]; linarith [Nat.lt_floor_add_one b0]
    linarith
  have hb32 : 32 ≤ b := by
    have h32 : (32 : ℝ) ≤ (b : ℝ) := by linarith
    exact_mod_cast h32
  have hb_half_k : b ≤ k / 2 := by
    have h1 : b0 ≤ (k : ℝ) / 2 := by
      have hk27 : (2 : ℝ) ≤ (k : ℝ) ^ ((2 : ℝ) / 7) :=
        le_trans (by norm_num) (hk_1_7.trans (Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)))
      have hmul : (k : ℝ) ^ ((5 : ℝ) / 7) * (k : ℝ) ^ ((2 : ℝ) / 7) = (k : ℝ) := by
        rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith only [hb0_le_57, hk27, hmul, Real.rpow_pos_of_pos hkR_pos ((5 : ℝ) / 7)]
    have hb2 : ((2 * b : ℕ) : ℝ) ≤ (k : ℝ) := by push_cast; linarith
    have hb2N : 2 * b ≤ k := by exact_mod_cast hb2
    omega
  have hT0_le_14 : T0 ≤ (k : ℝ) ^ (-(1 : ℝ) / 4) := by
    have h1 : δ ^ (-(2 : ℝ) / 11) ≤ ((k : ℝ) ^ (-(5 : ℝ) / 8)) ^ (-(2 : ℝ) / 11) :=
      Real.rpow_le_rpow_of_nonpos (Real.rpow_pos_of_pos hkR_pos _) hδ_lo (by norm_num)
    have h2 : (k : ℝ) ^ (-(4 : ℝ) / 11) * ((k : ℝ) ^ (-(5 : ℝ) / 8)) ^ (-(2 : ℝ) / 11) = (k : ℝ) ^ (-(1 : ℝ) / 4) := by
      rw [← Real.rpow_mul hkR_pos.le, ← Real.rpow_add hkR_pos]; norm_num
    dsimp only [T0]; nlinarith only [h1, h2, Real.rpow_pos_of_pos hkR_pos (-(4 : ℝ) / 11)]
  have hT0_le : T0 ≤ 1 / 10000 := by
    have hk14 : (10000 : ℝ) ≤ (k : ℝ) ^ ((1 : ℝ) / 4) := by
      have h2 : (k : ℝ) ^ ((1 : ℝ) / 8) * (k : ℝ) ^ ((1 : ℝ) / 8) = (k : ℝ) ^ ((1 : ℝ) / 4) := by
        rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith only [hk_1_8, h2]
    have h1 : (k : ℝ) ^ (-(1 : ℝ) / 4) ≤ 1 / 10000 := by
      rw [le_div_iff₀ (by norm_num : (0 : ℝ) < 10000)]
      have hmul : (k : ℝ) ^ (-(1 : ℝ) / 4) * (k : ℝ) ^ ((1 : ℝ) / 4) = 1 := by
        rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith only [hk14, hmul, Real.rpow_pos_of_pos hkR_pos (-(1 : ℝ) / 4)]
    linarith
  have hT0_inv : 1 / T0 = (k : ℝ) ^ ((4 : ℝ) / 11) * δ ^ ((2 : ℝ) / 11) := by
    dsimp only [T0]; rw [one_div, mul_inv, ← Real.rpow_neg hkR_pos.le, ← Real.rpow_neg hδ0.le]; norm_num
  have hT0_inv_le : 1 / T0 ≤ (k : ℝ) ^ ((2 : ℝ) / 7) := by
    rw [hT0_inv]
    have h1 : δ ^ ((2 : ℝ) / 11) ≤ ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ ((2 : ℝ) / 11) :=
      Real.rpow_le_rpow hδ0.le hP2 (by norm_num)
    have h2 : (k : ℝ) ^ ((4 : ℝ) / 11) * ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ ((2 : ℝ) / 11) = (k : ℝ) ^ ((2 : ℝ) / 7) := by
      rw [← Real.rpow_mul hkR_pos.le, ← Real.rpow_add hkR_pos]; norm_num
    nlinarith only [h1, h2, Real.rpow_pos_of_pos hkR_pos ((4 : ℝ) / 11)]
  have hb_ge_2T : 2 / T0 ≤ (b : ℝ) := by
    have h1 : 2 / T0 ≤ 2 * (k : ℝ) ^ ((2 : ℝ) / 7) := by linarith [show 2 / T0 = 2 * (1 / T0) by ring]
    have h2 : 4 * (k : ℝ) ^ ((2 : ℝ) / 7) ≤ (k : ℝ) ^ ((5 : ℝ) / 8) := by
      have hk_diff : (4 : ℝ) ≤ (k : ℝ) ^ ((19 : ℝ) / 56) :=
        le_trans (by norm_num) (hk_1_8.trans (Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)))
      have hmul : (k : ℝ) ^ ((2 : ℝ) / 7) * (k : ℝ) ^ ((19 : ℝ) / 56) = (k : ℝ) ^ ((5 : ℝ) / 8) := by
        rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith only [hk_diff, hmul, Real.rpow_pos_of_pos hkR_pos ((2 : ℝ) / 7)]
    linarith
  let A := mkTiltedRowAngle hb32 hδ0 hδ1
  have hδ_div_b0 : δ / b0 = z0 ^ 2 := by
    dsimp only [b0, z0]
    rw [div_eq_mul_inv, mul_inv, ← Real.rpow_neg hkR_pos.le, ← Real.rpow_neg hδ0.le, ← neg_div, ← neg_div]
    have h1 : δ * ((k : ℝ) ^ (-(10 : ℝ) / 11) * δ ^ (-(5 : ℝ) / 11)) =
        (k : ℝ) ^ (-(10 : ℝ) / 11) * (δ ^ (1 : ℝ) * δ ^ (-(5 : ℝ) / 11)) := by rw [Real.rpow_one]; ring
    rw [h1, ← Real.rpow_add hδ0]
    have h2 : ((k : ℝ) ^ (-(5 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) ^ 2 =
        ((k : ℝ) ^ (-(5 : ℝ) / 11) * (k : ℝ) ^ (-(5 : ℝ) / 11)) * (δ ^ ((3 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) := by ring
    rw [h2, ← Real.rpow_add hkR_pos, ← Real.rpow_add hδ0]; norm_num
  have hAz_hi : A.z ≤ 16 * z0 := by
    have h1b0 : 1 / b0 ≤ z0 := by
      have heq : 1 / b0 = z0 * ((k : ℝ) ^ (-(5 : ℝ) / 11) * δ ^ (-(8 : ℝ) / 11)) := by
        dsimp only [b0, z0]
        rw [one_div, mul_inv, ← Real.rpow_neg hkR_pos.le, ← Real.rpow_neg hδ0.le, ← neg_div, ← neg_div]
        have h1 : ((k : ℝ) ^ (-(5 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) * ((k : ℝ) ^ (-(5 : ℝ) / 11) * δ ^ (-(8 : ℝ) / 11)) =
            ((k : ℝ) ^ (-(5 : ℝ) / 11) * (k : ℝ) ^ (-(5 : ℝ) / 11)) * (δ ^ ((3 : ℝ) / 11) * δ ^ (-(8 : ℝ) / 11)) := by ring
        rw [h1, ← Real.rpow_add hkR_pos, ← Real.rpow_add hδ0]; norm_num
      rw [heq]; nlinarith only [hz0_pos, hratio_lo]
    have h1b : 1 / (b : ℝ) ≤ 2 * z0 := by
      calc 1 / (b : ℝ) ≤ 1 / ((1 / 2 : ℝ) * b0) :=
            div_le_div_of_nonneg_left zero_le_one (by positivity) hb_ge_half
        _ = 2 * (1 / b0) := by ring
        _ ≤ 2 * z0 := by linarith
    have hsq : Real.sqrt (δ / (b : ℝ)) ≤ 2 * z0 := by
      have h1 : δ / (b : ℝ) ≤ (2 * z0) ^ 2 := by
        calc δ / (b : ℝ) ≤ δ / ((1 / 2 : ℝ) * b0) :=
              div_le_div_of_nonneg_left hδ0.le (by positivity) hb_ge_half
          _ = 2 * (δ / b0) := by ring
          _ = 2 * z0 ^ 2 := by rw [hδ_div_b0]
          _ ≤ (2 * z0) ^ 2 := by nlinarith only [hz0_pos]
      calc Real.sqrt (δ / (b : ℝ)) ≤ Real.sqrt ((2 * z0) ^ 2) := Real.sqrt_le_sqrt h1
        _ = 2 * z0 := Real.sqrt_sq (by positivity)
    linarith [A.hz_le]
  have hz0_le_T2 : z0 ≤ T0 ^ 2 := by
    have heq : z0 = T0 ^ 2 * ((k : ℝ) ^ ((3 : ℝ) / 11) * δ ^ ((7 : ℝ) / 11)) := by
      dsimp only [z0, T0]
      have h1 : ((k : ℝ) ^ (-(4 : ℝ) / 11) * δ ^ (-(2 : ℝ) / 11)) ^ 2 * ((k : ℝ) ^ ((3 : ℝ) / 11) * δ ^ ((7 : ℝ) / 11)) =
          (((k : ℝ) ^ (-(4 : ℝ) / 11) * (k : ℝ) ^ (-(4 : ℝ) / 11)) * (k : ℝ) ^ ((3 : ℝ) / 11)) *
          ((δ ^ (-(2 : ℝ) / 11) * δ ^ (-(2 : ℝ) / 11)) * δ ^ ((7 : ℝ) / 11)) := by ring
      rw [h1, ← Real.rpow_add hkR_pos, ← Real.rpow_add hkR_pos, ← Real.rpow_add hδ0, ← Real.rpow_add hδ0]
      norm_num
    rw [heq]; nlinarith only [hratio_hi, sq_nonneg T0]
  have hAz_le : A.z ≤ 16 * T0 ^ 2 := by linarith
  have hT3_le : T0 ^ 3 ≤ A.z / 20 := by
    have hAz_lo : (1 / 2 : ℝ) * z0 ≤ A.z := by
      have h1 : z0 ≤ Real.sqrt (δ / (b : ℝ)) := by
        have hle : z0 ^ 2 ≤ δ / (b : ℝ) := by
          rw [← hδ_div_b0]; exact div_le_div_of_nonneg_left hδ0.le (by exact_mod_cast (by omega : 0 < b)) hb_le
        calc z0 = Real.sqrt (z0 ^ 2) := (Real.sqrt_sq hz0_pos.le).symm
          _ ≤ Real.sqrt (δ / (b : ℝ)) := Real.sqrt_le_sqrt hle
      linarith [A.hz_ge_sqrt (by omega) hδ0]
    have hT3_eq : T0 ^ 3 = z0 * ((k : ℝ) ^ (-(7 : ℝ) / 11) * δ ^ (-(9 : ℝ) / 11)) := by
      dsimp only [T0, z0]
      have h1 : ((k : ℝ) ^ (-(4 : ℝ) / 11) * δ ^ (-(2 : ℝ) / 11)) ^ 3 =
          ((k : ℝ) ^ (-(4 : ℝ) / 11) * (k : ℝ) ^ (-(4 : ℝ) / 11) * (k : ℝ) ^ (-(4 : ℝ) / 11)) *
          (δ ^ (-(2 : ℝ) / 11) * δ ^ (-(2 : ℝ) / 11) * δ ^ (-(2 : ℝ) / 11)) := by ring
      have h2 : ((k : ℝ) ^ (-(5 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) * ((k : ℝ) ^ (-(7 : ℝ) / 11) * δ ^ (-(9 : ℝ) / 11)) =
          ((k : ℝ) ^ (-(5 : ℝ) / 11) * (k : ℝ) ^ (-(7 : ℝ) / 11)) * (δ ^ ((3 : ℝ) / 11) * δ ^ (-(9 : ℝ) / 11)) := by ring
      rw [h1, h2, ← Real.rpow_add hkR_pos, ← Real.rpow_add hkR_pos, ← Real.rpow_add hkR_pos,
        ← Real.rpow_add hδ0, ← Real.rpow_add hδ0, ← Real.rpow_add hδ0]; norm_num
    have hfac : (k : ℝ) ^ (-(7 : ℝ) / 11) * δ ^ (-(9 : ℝ) / 11) ≤ 1 / 40 := by
      have h1 : δ ^ (-(9 : ℝ) / 11) ≤ ((k : ℝ) ^ (-(5 : ℝ) / 8)) ^ (-(9 : ℝ) / 11) :=
        Real.rpow_le_rpow_of_nonpos (Real.rpow_pos_of_pos hkR_pos _) hδ_lo (by norm_num)
      have h2 : (k : ℝ) ^ (-(7 : ℝ) / 11) * ((k : ℝ) ^ (-(5 : ℝ) / 8)) ^ (-(9 : ℝ) / 11) = (k : ℝ) ^ (-(1 : ℝ) / 8) := by
        rw [← Real.rpow_mul hkR_pos.le, ← Real.rpow_add hkR_pos]; norm_num
      have h3 : (k : ℝ) ^ (-(1 : ℝ) / 8) ≤ 1 / 40 := by
        rw [neg_div, Real.rpow_neg hkR_pos.le, inv_eq_one_div]
        exact div_le_div_of_nonneg_left zero_le_one (by norm_num) (by linarith)
      nlinarith only [h1, h2, h3, Real.rpow_pos_of_pos hkR_pos (-(7 : ℝ) / 11)]
    rw [hT3_eq]; nlinarith only [hAz_lo, hfac, hz0_pos]
  have hH_ge : 40 / T0 ^ 2 + A.z * ((b : ℝ) - δ) ≤ (k : ℝ) - (b : ℝ) := by
    have h40 : 40 / T0 ^ 2 ≤ 40 * (k : ℝ) ^ ((4 : ℝ) / 7) := by
      have hsq : (1 / T0) ^ 2 ≤ ((k : ℝ) ^ ((2 : ℝ) / 7)) ^ 2 := by
        nlinarith only [hT0_inv_le, show 0 ≤ 1 / T0 by positivity]
      have h1 : 40 / T0 ^ 2 = 40 * (1 / T0) ^ 2 := by ring
      have h2 : ((k : ℝ) ^ ((2 : ℝ) / 7)) ^ 2 = (k : ℝ) ^ ((4 : ℝ) / 7) := by
        rw [← Real.rpow_natCast, ← Real.rpow_mul hkR_pos.le]; norm_num
      linarith
    have hAb : A.z * ((b : ℝ) - δ) ≤ 16 * (k : ℝ) ^ ((4 : ℝ) / 7) := by
      have h1 : A.z * ((b : ℝ) - δ) ≤ (16 * z0) * b0 :=
        mul_le_mul hAz_hi (by linarith) (by linarith [show (32 : ℝ) ≤ (b : ℝ) by exact_mod_cast hb32]) (by positivity)
      have h2 : z0 * b0 = (k : ℝ) ^ ((5 : ℝ) / 11) * δ ^ ((8 : ℝ) / 11) := by
        dsimp only [z0, b0]
        have h3 : ((k : ℝ) ^ (-(5 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) * ((k : ℝ) ^ ((10 : ℝ) / 11) * δ ^ ((5 : ℝ) / 11)) =
            ((k : ℝ) ^ (-(5 : ℝ) / 11) * (k : ℝ) ^ ((10 : ℝ) / 11)) * (δ ^ ((3 : ℝ) / 11) * δ ^ ((5 : ℝ) / 11)) := by ring
        rw [h3, ← Real.rpow_add hkR_pos, ← Real.rpow_add hδ0]; norm_num
      have h3 : δ ^ ((8 : ℝ) / 11) ≤ 1 := Real.rpow_le_one hδ0.le (by linarith) (by norm_num)
      have h4 : (k : ℝ) ^ ((5 : ℝ) / 11) ≤ (k : ℝ) ^ ((4 : ℝ) / 7) :=
        Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)
      nlinarith only [h1, h2, h3, h4, Real.rpow_pos_of_pos hkR_pos ((5 : ℝ) / 11)]
    have hk47 : 56 * (k : ℝ) ^ ((4 : ℝ) / 7) ≤ (k : ℝ) / 2 := by
      have hk37 : (112 : ℝ) ≤ (k : ℝ) ^ ((3 : ℝ) / 7) :=
        le_trans (by norm_num) (hk_1_7.trans (Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)))
      have hmul : (k : ℝ) ^ ((4 : ℝ) / 7) * (k : ℝ) ^ ((3 : ℝ) / 7) = (k : ℝ) := by
        rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith only [hk37, hmul, Real.rpow_pos_of_pos hkR_pos ((4 : ℝ) / 7)]
    have hbk_R : (b : ℝ) ≤ (k : ℝ) / 2 := by
      have h2b : ((2 * b : ℕ) : ℝ) ≤ (k : ℝ) := by exact_mod_cast (by omega : 2 * b ≤ k)
      push_cast at h2b; linarith
    linarith
  rcases three_phase_build k δ hδ0 hδ1 b hb32 hb_half_k T0 hT0_pos hT0_le hb_ge_2T hAz_le hT3_le hH_ge with ⟨P, hP⟩
  refine ⟨P, hP.trans ?_⟩
  have ht1 : (k : ℝ) * A.z ≤ 16 * M2 := by
    have h1 : (k : ℝ) * z0 = M2 := by
      dsimp only [z0, M2]
      rw [show (k : ℝ) * ((k : ℝ) ^ (-(5 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) =
        ((k : ℝ) ^ (1 : ℝ) * (k : ℝ) ^ (-(5 : ℝ) / 11)) * δ ^ ((3 : ℝ) / 11) by rw [Real.rpow_one]; ring,
        ← Real.rpow_add hkR_pos]; norm_num
    nlinarith only [h1, mul_le_mul_of_nonneg_left hAz_hi hkR_pos.le]
  have ht2 : (b : ℝ) * T0 ≤ M2 := by
    have h1 : b0 * T0 = M2 := by
      dsimp only [b0, T0, M2]
      rw [show ((k : ℝ) ^ ((10 : ℝ) / 11) * δ ^ ((5 : ℝ) / 11)) * ((k : ℝ) ^ (-(4 : ℝ) / 11) * δ ^ (-(2 : ℝ) / 11)) =
        ((k : ℝ) ^ ((10 : ℝ) / 11) * (k : ℝ) ^ (-(4 : ℝ) / 11)) * (δ ^ ((5 : ℝ) / 11) * δ ^ (-(2 : ℝ) / 11)) by ring,
        ← Real.rpow_add hkR_pos, ← Real.rpow_add hδ0]; norm_num
    nlinarith only [h1, mul_le_mul_of_nonneg_right hb_le hT0_pos.le]
  have ht3 : (b : ℝ) * A.z / T0 ≤ 16 * M2 := by
    have h1 : (b : ℝ) * A.z / T0 ≤ 16 * (b : ℝ) * T0 := by
      have h2 : (b : ℝ) * A.z ≤ (b : ℝ) * (16 * T0 ^ 2) :=
        mul_le_mul_of_nonneg_left hAz_le (Nat.cast_nonneg _)
      calc (b : ℝ) * A.z / T0 ≤ ((b : ℝ) * (16 * T0 ^ 2)) / T0 :=
            div_le_div_of_nonneg_right h2 hT0_pos.le
        _ = 16 * (b : ℝ) * T0 := by field_simp [hT0_pos.ne']
    linarith
  have ht4 : 1 / (T0 * Real.sqrt T0) = M2 := by
    rw [Real.sqrt_eq_rpow]
    have hT32 : T0 * T0 ^ ((1 : ℝ) / 2) = T0 ^ ((3 : ℝ) / 2) := by
      calc T0 * T0 ^ ((1 : ℝ) / 2) = T0 ^ (1 : ℝ) * T0 ^ ((1 : ℝ) / 2) := by rw [Real.rpow_one]
        _ = T0 ^ ((3 : ℝ) / 2) := by rw [← Real.rpow_add hT0_pos]; norm_num
    rw [hT32, one_div, ← Real.rpow_neg hT0_pos.le]
    dsimp only [T0, M2]
    rw [Real.mul_rpow (Real.rpow_pos_of_pos hkR_pos _).le (Real.rpow_pos_of_pos hδ0 _).le,
      ← Real.rpow_mul hkR_pos.le, ← Real.rpow_mul hδ0.le]; norm_num
  linarith [ht1, ht2, ht3, ht4]

private theorem three_phase_phase3 (k : ℕ) (hsmall : 10 ^ 24 ≤ k) (δ : ℝ)
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (hk_1_5 : (10000 : ℝ) ≤ (k : ℝ) ^ ((1 : ℝ) / 5))
    (hk_1_7 : (1000 : ℝ) ≤ (k : ℝ) ^ ((1 : ℝ) / 7))
    (hP2 : (k : ℝ) ^ (-(3 : ℝ) / 7) < δ) :
    ∃ P : Packing ((k : ℝ) - δ),
      wastedArea P ≤ (2 * 16 + 16e16 * (1 + 16 + 1)) * ((k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)) := by
  have hk_ge : (10 : ℝ) ^ (24 : ℕ) ≤ (k : ℝ) := by exact_mod_cast hsmall
  have hkR_pos : (0 : ℝ) < (k : ℝ) := by positivity
  have hkR_ge2 : (2 : ℝ) ≤ (k : ℝ) := by linarith [show (2 : ℝ) ≤ (10 : ℝ) ^ (24 : ℕ) by norm_num]
  let M3 : ℝ := (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)
  let b0 : ℝ := (k : ℝ) ^ ((4 : ℝ) / 5) * δ ^ ((1 : ℝ) / 5)
  let b : ℕ := Nat.floor b0
  let T0 : ℝ := (k : ℝ) ^ (-(1 : ℝ) / 5) * δ ^ ((1 : ℝ) / 5)
  let z0 : ℝ := T0 ^ 2
  have hb0_pos : 0 < b0 := by positivity
  have hT0_pos : 0 < T0 := by positivity
  have hz0_pos : 0 < z0 := by positivity
  have hδ_lo : (k : ℝ) ^ (-(3 : ℝ) / 7) ≤ δ := hP2.le
  have hz0_eq : z0 = (k : ℝ) ^ (-(2 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5) := by
    dsimp only [z0, T0]
    rw [mul_pow, ← Real.rpow_natCast, ← Real.rpow_natCast, ← Real.rpow_mul hkR_pos.le,
      ← Real.rpow_mul hδ0.le]; norm_num
  have hb0_ge_57 : (k : ℝ) ^ ((5 : ℝ) / 7) ≤ b0 := by
    have h1 : ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ ((1 : ℝ) / 5) ≤ δ ^ ((1 : ℝ) / 5) :=
      Real.rpow_le_rpow (Real.rpow_pos_of_pos hkR_pos _).le hδ_lo (by norm_num)
    have h2 : (k : ℝ) ^ ((4 : ℝ) / 5) * ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ ((1 : ℝ) / 5) = (k : ℝ) ^ ((5 : ℝ) / 7) := by
      rw [← Real.rpow_mul hkR_pos.le, ← Real.rpow_add hkR_pos]; norm_num
    dsimp only [b0]; nlinarith only [h1, h2, Real.rpow_pos_of_pos hkR_pos ((4 : ℝ) / 5)]
  have hb0_le_45 : b0 ≤ (k : ℝ) ^ ((4 : ℝ) / 5) := by
    have h1 : δ ^ ((1 : ℝ) / 5) ≤ 1 := Real.rpow_le_one hδ0.le (by linarith) (by norm_num)
    dsimp only [b0]; nlinarith only [h1, Real.rpow_pos_of_pos hkR_pos ((4 : ℝ) / 5)]
  have hb0_ge1000 : (1000 : ℝ) ≤ b0 :=
    le_trans hk_1_7 (le_trans (Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)) hb0_ge_57)
  have hb_le : (b : ℝ) ≤ b0 := Nat.floor_le hb0_pos.le
  have hb_ge_half : (1 / 2 : ℝ) * b0 ≤ (b : ℝ) := by
    have hfl : b0 - 1 < (b : ℝ) := by dsimp only [b]; linarith [Nat.lt_floor_add_one b0]
    linarith
  have hb32 : 32 ≤ b := by
    have h32 : (32 : ℝ) ≤ (b : ℝ) := by linarith
    exact_mod_cast h32
  have hb_half_k : b ≤ k / 2 := by
    have h1 : b0 ≤ (k : ℝ) / 2 := by
      have hmul : (k : ℝ) ^ ((4 : ℝ) / 5) * (k : ℝ) ^ ((1 : ℝ) / 5) = (k : ℝ) := by
        rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith only [hb0_le_45, hk_1_5, hmul, Real.rpow_pos_of_pos hkR_pos ((4 : ℝ) / 5)]
    have hb2 : ((2 * b : ℕ) : ℝ) ≤ (k : ℝ) := by push_cast; linarith
    have hb2N : 2 * b ≤ k := by exact_mod_cast hb2
    omega
  have hT0_le : T0 ≤ 1 / 10000 := by
    have h1 : T0 ≤ (k : ℝ) ^ (-(1 : ℝ) / 5) := by
      have hδ15 : δ ^ ((1 : ℝ) / 5) ≤ 1 := Real.rpow_le_one hδ0.le (by linarith) (by norm_num)
      dsimp only [T0]; nlinarith only [hδ15, Real.rpow_pos_of_pos hkR_pos (-(1 : ℝ) / 5)]
    have h2 : (k : ℝ) ^ (-(1 : ℝ) / 5) ≤ 1 / 10000 := by
      rw [le_div_iff₀ (by norm_num : (0 : ℝ) < 10000)]
      have hmul : (k : ℝ) ^ (-(1 : ℝ) / 5) * (k : ℝ) ^ ((1 : ℝ) / 5) = 1 := by
        rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith only [hk_1_5, hmul, Real.rpow_pos_of_pos hkR_pos (-(1 : ℝ) / 5)]
    linarith
  have hT0_inv : 1 / T0 = (k : ℝ) ^ ((1 : ℝ) / 5) * δ ^ (-(1 : ℝ) / 5) := by
    dsimp only [T0]; rw [one_div, mul_inv, ← Real.rpow_neg hkR_pos.le, ← Real.rpow_neg hδ0.le, ← neg_div]; norm_num
  have hT0_inv_le : 1 / T0 ≤ (k : ℝ) ^ ((2 : ℝ) / 7) := by
    rw [hT0_inv]
    have h1 : δ ^ (-(1 : ℝ) / 5) ≤ ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ (-(1 : ℝ) / 5) :=
      Real.rpow_le_rpow_of_nonpos (Real.rpow_pos_of_pos hkR_pos _) hδ_lo (by norm_num)
    have h2 : (k : ℝ) ^ ((1 : ℝ) / 5) * ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ (-(1 : ℝ) / 5) = (k : ℝ) ^ ((2 : ℝ) / 7) := by
      rw [← Real.rpow_mul hkR_pos.le, ← Real.rpow_add hkR_pos]; norm_num
    nlinarith only [h1, h2, Real.rpow_pos_of_pos hkR_pos ((1 : ℝ) / 5)]
  have hb_ge_2T : 2 / T0 ≤ (b : ℝ) := by
    have h1 : 2 / T0 ≤ 2 * (k : ℝ) ^ ((2 : ℝ) / 7) := by linarith [show 2 / T0 = 2 * (1 / T0) by ring]
    have h2 : 4 * (k : ℝ) ^ ((2 : ℝ) / 7) ≤ (k : ℝ) ^ ((5 : ℝ) / 7) := by
      have hk37 : (4 : ℝ) ≤ (k : ℝ) ^ ((3 : ℝ) / 7) :=
        le_trans (by norm_num) (hk_1_7.trans (Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)))
      have hmul : (k : ℝ) ^ ((2 : ℝ) / 7) * (k : ℝ) ^ ((3 : ℝ) / 7) = (k : ℝ) ^ ((5 : ℝ) / 7) := by
        rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith only [hk37, hmul, Real.rpow_pos_of_pos hkR_pos ((2 : ℝ) / 7)]
    linarith
  let A := mkTiltedRowAngle hb32 hδ0 hδ1
  have hδ_div_b0 : δ / b0 = z0 ^ 2 := by
    rw [hz0_eq]
    dsimp only [b0]
    rw [div_eq_mul_inv, mul_inv, ← Real.rpow_neg hkR_pos.le, ← Real.rpow_neg hδ0.le, ← neg_div, ← neg_div]
    have h1 : δ * ((k : ℝ) ^ (-(4 : ℝ) / 5) * δ ^ (-(1 : ℝ) / 5)) =
        (k : ℝ) ^ (-(4 : ℝ) / 5) * (δ ^ (1 : ℝ) * δ ^ (-(1 : ℝ) / 5)) := by rw [Real.rpow_one]; ring
    rw [h1, ← Real.rpow_add hδ0]
    have h2 : ((k : ℝ) ^ (-(2 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)) ^ 2 =
        ((k : ℝ) ^ (-(2 : ℝ) / 5) * (k : ℝ) ^ (-(2 : ℝ) / 5)) * (δ ^ ((2 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)) := by ring
    rw [h2, ← Real.rpow_add hkR_pos, ← Real.rpow_add hδ0]; norm_num
  have hAz_hi : A.z ≤ 16 * z0 := by
    have h1b0 : 1 / b0 ≤ z0 := by
      have heq : 1 / b0 = z0 * ((k : ℝ) ^ (-(2 : ℝ) / 5) * δ ^ (-(3 : ℝ) / 5)) := by
        rw [hz0_eq]; dsimp only [b0]
        rw [one_div, mul_inv, ← Real.rpow_neg hkR_pos.le, ← Real.rpow_neg hδ0.le, ← neg_div, ← neg_div]
        have h1 : ((k : ℝ) ^ (-(2 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)) * ((k : ℝ) ^ (-(2 : ℝ) / 5) * δ ^ (-(3 : ℝ) / 5)) =
            ((k : ℝ) ^ (-(2 : ℝ) / 5) * (k : ℝ) ^ (-(2 : ℝ) / 5)) * (δ ^ ((2 : ℝ) / 5) * δ ^ (-(3 : ℝ) / 5)) := by ring
        rw [h1, ← Real.rpow_add hkR_pos, ← Real.rpow_add hδ0]; norm_num
      have hfac : (k : ℝ) ^ (-(2 : ℝ) / 5) * δ ^ (-(3 : ℝ) / 5) ≤ 1 := by
        have h1 : δ ^ (-(3 : ℝ) / 5) ≤ ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ (-(3 : ℝ) / 5) :=
          Real.rpow_le_rpow_of_nonpos (Real.rpow_pos_of_pos hkR_pos _) hδ_lo (by norm_num)
        have h2 : (k : ℝ) ^ (-(2 : ℝ) / 5) * ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ (-(3 : ℝ) / 5) = (k : ℝ) ^ (-(1 : ℝ) / 7) := by
          rw [← Real.rpow_mul hkR_pos.le, ← Real.rpow_add hkR_pos]; norm_num
        have h3 : (k : ℝ) ^ (-(1 : ℝ) / 7) ≤ 1 := Real.rpow_le_one_of_one_le_of_nonpos (by linarith) (by norm_num)
        nlinarith only [h1, h2, h3, Real.rpow_pos_of_pos hkR_pos (-(2 : ℝ) / 5)]
      rw [heq]; nlinarith only [hz0_pos, hfac]
    have h1b : 1 / (b : ℝ) ≤ 2 * z0 := by
      calc 1 / (b : ℝ) ≤ 1 / ((1 / 2 : ℝ) * b0) :=
            div_le_div_of_nonneg_left zero_le_one (by positivity) hb_ge_half
        _ = 2 * (1 / b0) := by ring
        _ ≤ 2 * z0 := by linarith
    have hsq : Real.sqrt (δ / (b : ℝ)) ≤ 2 * z0 := by
      have h1 : δ / (b : ℝ) ≤ (2 * z0) ^ 2 := by
        calc δ / (b : ℝ) ≤ δ / ((1 / 2 : ℝ) * b0) :=
              div_le_div_of_nonneg_left hδ0.le (by positivity) hb_ge_half
          _ = 2 * (δ / b0) := by ring
          _ = 2 * z0 ^ 2 := by rw [hδ_div_b0]
          _ ≤ (2 * z0) ^ 2 := by nlinarith only [hz0_pos]
      calc Real.sqrt (δ / (b : ℝ)) ≤ Real.sqrt ((2 * z0) ^ 2) := Real.sqrt_le_sqrt h1
        _ = 2 * z0 := Real.sqrt_sq (by positivity)
    linarith [A.hz_le]
  have hAz_le : A.z ≤ 16 * T0 ^ 2 := hAz_hi
  have hT3_le : T0 ^ 3 ≤ A.z / 20 := by
    have hAz_lo : (1 / 2 : ℝ) * z0 ≤ A.z := by
      have h1 : z0 ≤ Real.sqrt (δ / (b : ℝ)) := by
        have hle : z0 ^ 2 ≤ δ / (b : ℝ) := by
          rw [← hδ_div_b0]; exact div_le_div_of_nonneg_left hδ0.le (by exact_mod_cast (by omega : 0 < b)) hb_le
        calc z0 = Real.sqrt (z0 ^ 2) := (Real.sqrt_sq hz0_pos.le).symm
          _ ≤ Real.sqrt (δ / (b : ℝ)) := Real.sqrt_le_sqrt hle
      linarith [A.hz_ge_sqrt (by omega) hδ0]
    dsimp only [z0] at hAz_lo; nlinarith only [hAz_lo, hT0_le, sq_nonneg T0]
  have hH_ge : 40 / T0 ^ 2 + A.z * ((b : ℝ) - δ) ≤ (k : ℝ) - (b : ℝ) := by
    have h40 : 40 / T0 ^ 2 ≤ 40 * (k : ℝ) ^ ((4 : ℝ) / 7) := by
      have hsq : (1 / T0) ^ 2 ≤ ((k : ℝ) ^ ((2 : ℝ) / 7)) ^ 2 := by
        nlinarith only [hT0_inv_le, show 0 ≤ 1 / T0 by positivity]
      have h1 : 40 / T0 ^ 2 = 40 * (1 / T0) ^ 2 := by ring
      have h2 : ((k : ℝ) ^ ((2 : ℝ) / 7)) ^ 2 = (k : ℝ) ^ ((4 : ℝ) / 7) := by
        rw [← Real.rpow_natCast, ← Real.rpow_mul hkR_pos.le]; norm_num
      linarith
    have hAb : A.z * ((b : ℝ) - δ) ≤ 16 * (k : ℝ) ^ ((4 : ℝ) / 7) := by
      have h1 : A.z * ((b : ℝ) - δ) ≤ (16 * z0) * b0 :=
        mul_le_mul hAz_hi (by linarith) (by linarith [show (32 : ℝ) ≤ (b : ℝ) by exact_mod_cast hb32]) (by positivity)
      have h2 : z0 * b0 = (k : ℝ) ^ ((2 : ℝ) / 5) * δ ^ ((3 : ℝ) / 5) := by
        rw [hz0_eq]; dsimp only [b0]
        have h3 : ((k : ℝ) ^ (-(2 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)) * ((k : ℝ) ^ ((4 : ℝ) / 5) * δ ^ ((1 : ℝ) / 5)) =
            ((k : ℝ) ^ (-(2 : ℝ) / 5) * (k : ℝ) ^ ((4 : ℝ) / 5)) * (δ ^ ((2 : ℝ) / 5) * δ ^ ((1 : ℝ) / 5)) := by ring
        rw [h3, ← Real.rpow_add hkR_pos, ← Real.rpow_add hδ0]; norm_num
      have h3 : δ ^ ((3 : ℝ) / 5) ≤ 1 := Real.rpow_le_one hδ0.le (by linarith) (by norm_num)
      have h4 : (k : ℝ) ^ ((2 : ℝ) / 5) ≤ (k : ℝ) ^ ((4 : ℝ) / 7) :=
        Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)
      nlinarith only [h1, h2, h3, h4, Real.rpow_pos_of_pos hkR_pos ((2 : ℝ) / 5)]
    have hk47 : 56 * (k : ℝ) ^ ((4 : ℝ) / 7) ≤ (k : ℝ) / 2 := by
      have hk37 : (112 : ℝ) ≤ (k : ℝ) ^ ((3 : ℝ) / 7) :=
        le_trans (by norm_num) (hk_1_7.trans (Real.rpow_le_rpow_of_exponent_le (by linarith) (by norm_num)))
      have hmul : (k : ℝ) ^ ((4 : ℝ) / 7) * (k : ℝ) ^ ((3 : ℝ) / 7) = (k : ℝ) := by
        rw [← Real.rpow_add hkR_pos]; norm_num
      nlinarith only [hk37, hmul, Real.rpow_pos_of_pos hkR_pos ((4 : ℝ) / 7)]
    have hbk_R : (b : ℝ) ≤ (k : ℝ) / 2 := by
      have h2b : ((2 * b : ℕ) : ℝ) ≤ (k : ℝ) := by exact_mod_cast (by omega : 2 * b ≤ k)
      push_cast at h2b; linarith
    linarith
  rcases three_phase_build k δ hδ0 hδ1 b hb32 hb_half_k T0 hT0_pos hT0_le hb_ge_2T hAz_le hT3_le hH_ge with ⟨P, hP⟩
  refine ⟨P, hP.trans ?_⟩
  have ht1 : (k : ℝ) * A.z ≤ 16 * M3 := by
    have h1 : (k : ℝ) * z0 = M3 := by
      rw [hz0_eq]; dsimp only [M3]
      rw [show (k : ℝ) * ((k : ℝ) ^ (-(2 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)) =
        ((k : ℝ) ^ (1 : ℝ) * (k : ℝ) ^ (-(2 : ℝ) / 5)) * δ ^ ((2 : ℝ) / 5) by rw [Real.rpow_one]; ring,
        ← Real.rpow_add hkR_pos]; norm_num
    nlinarith only [h1, mul_le_mul_of_nonneg_left hAz_hi hkR_pos.le]
  have ht2 : (b : ℝ) * T0 ≤ M3 := by
    have h1 : b0 * T0 = M3 := by
      dsimp only [b0, T0, M3]
      rw [show ((k : ℝ) ^ ((4 : ℝ) / 5) * δ ^ ((1 : ℝ) / 5)) * ((k : ℝ) ^ (-(1 : ℝ) / 5) * δ ^ ((1 : ℝ) / 5)) =
        ((k : ℝ) ^ ((4 : ℝ) / 5) * (k : ℝ) ^ (-(1 : ℝ) / 5)) * (δ ^ ((1 : ℝ) / 5) * δ ^ ((1 : ℝ) / 5)) by ring,
        ← Real.rpow_add hkR_pos, ← Real.rpow_add hδ0]; norm_num
    nlinarith only [h1, mul_le_mul_of_nonneg_right hb_le hT0_pos.le]
  have ht3 : (b : ℝ) * A.z / T0 ≤ 16 * M3 := by
    have h1 : (b : ℝ) * A.z / T0 ≤ 16 * (b : ℝ) * T0 := by
      have h2 : (b : ℝ) * A.z ≤ (b : ℝ) * (16 * T0 ^ 2) :=
        mul_le_mul_of_nonneg_left hAz_le (Nat.cast_nonneg _)
      calc (b : ℝ) * A.z / T0 ≤ ((b : ℝ) * (16 * T0 ^ 2)) / T0 :=
            div_le_div_of_nonneg_right h2 hT0_pos.le
        _ = 16 * (b : ℝ) * T0 := by field_simp [hT0_pos.ne']
    linarith
  have ht4 : 1 / (T0 * Real.sqrt T0) ≤ M3 := by
    rw [Real.sqrt_eq_rpow]
    have hT32 : T0 * T0 ^ ((1 : ℝ) / 2) = T0 ^ ((3 : ℝ) / 2) := by
      calc T0 * T0 ^ ((1 : ℝ) / 2) = T0 ^ (1 : ℝ) * T0 ^ ((1 : ℝ) / 2) := by rw [Real.rpow_one]
        _ = T0 ^ ((3 : ℝ) / 2) := by rw [← Real.rpow_add hT0_pos]; norm_num
    rw [hT32, one_div, ← Real.rpow_neg hT0_pos.le, ← neg_div]
    have heq : T0 ^ (-(3 : ℝ) / 2) = M3 * ((k : ℝ) ^ (-(3 : ℝ) / 10) * δ ^ (-(7 : ℝ) / 10)) := by
      dsimp only [T0, M3]
      rw [Real.mul_rpow (Real.rpow_pos_of_pos hkR_pos _).le (Real.rpow_pos_of_pos hδ0 _).le,
        ← Real.rpow_mul hkR_pos.le, ← Real.rpow_mul hδ0.le]
      have h1 : ((k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)) * ((k : ℝ) ^ (-(3 : ℝ) / 10) * δ ^ (-(7 : ℝ) / 10)) =
          ((k : ℝ) ^ ((3 : ℝ) / 5) * (k : ℝ) ^ (-(3 : ℝ) / 10)) * (δ ^ ((2 : ℝ) / 5) * δ ^ (-(7 : ℝ) / 10)) := by ring
      rw [h1, ← Real.rpow_add hkR_pos, ← Real.rpow_add hδ0]; norm_num
    have hfac : (k : ℝ) ^ (-(3 : ℝ) / 10) * δ ^ (-(7 : ℝ) / 10) ≤ 1 := by
      have h1 : δ ^ (-(7 : ℝ) / 10) ≤ ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ (-(7 : ℝ) / 10) :=
        Real.rpow_le_rpow_of_nonpos (Real.rpow_pos_of_pos hkR_pos _) hδ_lo (by norm_num)
      have h2 : (k : ℝ) ^ (-(3 : ℝ) / 10) * ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ (-(7 : ℝ) / 10) = 1 := by
        rw [← Real.rpow_mul hkR_pos.le, ← Real.rpow_add hkR_pos]; norm_num
      nlinarith only [h1, h2, Real.rpow_pos_of_pos hkR_pos (-(3 : ℝ) / 10)]
    rw [heq]; nlinarith only [hfac, show 0 < M3 by positivity]
  linarith [ht1, ht2, ht3, ht4]

end

end Construction

/-! ## Section 2: Explicit Constant and Flagship Three-Phase Upper Bound Theorems -/

/-- Explicit universal upper-bound constant `C_ub = 2 * 10^24`. -/
def C_ub : ℝ := (2 : ℝ) * (10 : ℝ) ^ (24 : ℕ)

theorem C_ub_pos : 0 < C_ub := by
  unfold C_ub
  positivity

/-- **Unified Three-Phase Upper Bound**:
For every integer `k ≥ 2` and every `δ ∈ (0, 1/2]`, there exists an explicit
unrestricted packing `P : Packing (k - δ)` with
`wastedArea P ≤ C_ub * max(k^{3/8}, k^{6/11} δ^{3/11}, k^{3/5} δ^{2/5})`. -/
theorem three_phase_upper_bound (k : ℕ) (hk : 2 ≤ k) (δ : ℝ)
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    ∃ P : Packing ((k : ℝ) - δ), wastedArea P ≤ C_ub * threePhaseEnvelope k δ := by
  have hkR_ge2 : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hkR_pos : (0 : ℝ) < (k : ℝ) := by linarith
  -- Split into small `k < 10^24` (axis-aligned grid) vs large `k ≥ 10^24` (3-phase construction).
  by_cases hsmall : k < 10 ^ 24
  · have hkm1_le : ((k - 1 : ℕ) : ℝ) ≤ (k : ℝ) - δ := by
      rw [Nat.cast_sub (by omega : 1 ≤ k), Nat.cast_one]; linarith
    refine ⟨axisAlignedGridPacking (k - 1) hkm1_le, ?_⟩
    rw [wastedArea_axisAlignedGridPacking]
    have hkm1 : ((k - 1 : ℕ) : ℝ) = (k : ℝ) - 1 := by rw [Nat.cast_sub (by omega : 1 ≤ k), Nat.cast_one]
    rw [hkm1]
    have hw_le : ((k : ℝ) - δ) ^ 2 - ((k : ℝ) - 1) ^ 2 ≤ 2 * (k : ℝ) := by nlinarith
    have hk_le : (k : ℝ) ≤ (10 : ℝ) ^ (24 : ℕ) := by exact_mod_cast hsmall.le
    have hM1_ge1 : (1 : ℝ) ≤ (k : ℝ) ^ ((3 : ℝ) / 8) := Real.one_le_rpow (by linarith) (by norm_num)
    have hM_ge1 : (1 : ℝ) ≤ threePhaseEnvelope k δ := le_trans hM1_ge1 (le_max_left _ _)
    unfold C_ub; nlinarith
  · push Not at hsmall
    have hk_ge : (10 : ℝ) ^ (24 : ℕ) ≤ (k : ℝ) := by exact_mod_cast hsmall
    have hk_1_8 : (1000 : ℝ) ≤ (k : ℝ) ^ ((1 : ℝ) / 8) := by
      have h1 : (1000 : ℝ) = ((10 : ℝ) ^ (24 : ℕ)) ^ ((1 : ℝ) / 8) := by
        rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]; norm_num
      rw [h1]; exact Real.rpow_le_rpow (by positivity) hk_ge (by norm_num)
    have hk_1_5 : (10000 : ℝ) ≤ (k : ℝ) ^ ((1 : ℝ) / 5) := by
      have h1 : (10000 : ℝ) = ((10 : ℝ) ^ (20 : ℕ)) ^ ((1 : ℝ) / 5) := by
        rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]; norm_num
      rw [h1]; exact Real.rpow_le_rpow (by positivity)
        (by linarith [show (10 : ℝ) ^ (20 : ℕ) ≤ (10 : ℝ) ^ (24 : ℕ) by norm_num]) (by norm_num)
    have hk_1_7 : (1000 : ℝ) ≤ (k : ℝ) ^ ((1 : ℝ) / 7) := by
      have h1 : (1000 : ℝ) = ((10 : ℝ) ^ (21 : ℕ)) ^ ((1 : ℝ) / 7) := by
        rw [← Real.rpow_natCast, ← Real.rpow_mul (by norm_num)]; norm_num
      rw [h1]; exact Real.rpow_le_rpow (by positivity)
        (by linarith [show (10 : ℝ) ^ (21 : ℕ) ≤ (10 : ℝ) ^ (24 : ℕ) by norm_num]) (by norm_num)
    have hcoeff : (2 * 16 + 16e16 * (1 + 16 + 1) : ℝ) ≤ C_ub := by unfold C_ub; norm_num
    by_cases hP1 : δ ≤ (k : ℝ) ^ (-(5 : ℝ) / 8)
    · rcases three_phase_phase1 k hsmall δ hδ0 hδ1 hk_1_8 hP1 with ⟨P, hP⟩
      refine ⟨P, hP.trans ?_⟩
      have hM1_le : (k : ℝ) ^ ((3 : ℝ) / 8) ≤ threePhaseEnvelope k δ := le_max_left _ _
      exact mul_le_mul hcoeff hM1_le (by positivity) C_ub_pos.le
    · push Not at hP1
      by_cases hP2 : δ ≤ (k : ℝ) ^ (-(3 : ℝ) / 7)
      · rcases three_phase_phase2 k hsmall δ hδ0 hδ1 hk_1_8 hk_1_7 hP1 hP2 with ⟨P, hP⟩
        refine ⟨P, hP.trans ?_⟩
        have hM2_le : (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11) ≤ threePhaseEnvelope k δ :=
          le_trans (le_max_left _ _) (le_max_right _ _)
        exact mul_le_mul hcoeff hM2_le (by positivity) C_ub_pos.le
      · push Not at hP2
        rcases three_phase_phase3 k hsmall δ hδ0 hδ1 hk_1_5 hk_1_7 hP2 with ⟨P, hP⟩
        refine ⟨P, hP.trans ?_⟩
        have hM3_le : (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5) ≤ threePhaseEnvelope k δ :=
          le_trans (le_max_right _ _) (le_max_right _ _)
        exact mul_le_mul hcoeff hM3_le (by positivity) C_ub_pos.le

/-- Corollary: `minWastedArea (k - δ) ≤ C_ub * threePhaseEnvelope k δ` for all `k ≥ 2`, `δ ∈ (0, 1/2]`. -/
theorem minWastedArea_three_phase_ub (k : ℕ) (hk : 2 ≤ k) (δ : ℝ)
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    minWastedArea ((k : ℝ) - δ) ≤ C_ub * threePhaseEnvelope k δ := by
  rcases three_phase_upper_bound k hk δ hδ0 hδ1 with ⟨P, hP⟩
  exact (minWastedArea_le P).trans hP

/-- Uniform `O(k^{3/5})` corollary across the entire below-grid band `δ ∈ (0, 1/2]`:
for all `k ≥ 2` and `δ ∈ (0, 1/2]`, there exists an explicit packing `P : Packing (k - δ)`
with `wastedArea P ≤ C_ub * k^(3/5)`. -/
theorem explicit_three_fifths_ub (k : ℕ) (hk : 2 ≤ k) (δ : ℝ)
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    ∃ P : Packing ((k : ℝ) - δ), wastedArea P ≤ C_ub * (k : ℝ) ^ ((3 : ℝ) / 5) := by
  rcases three_phase_upper_bound k hk δ hδ0 hδ1 with ⟨P, hP⟩
  refine ⟨P, hP.trans ?_⟩
  have hk1 : (1 : ℝ) ≤ (k : ℝ) := by exact_mod_cast (by omega : 1 ≤ k)
  have h1 : (k : ℝ) ^ ((3 : ℝ) / 8) ≤ (k : ℝ) ^ ((3 : ℝ) / 5) :=
    Real.rpow_le_rpow_of_exponent_le hk1 (by norm_num)
  have h2 : (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11) ≤ (k : ℝ) ^ ((3 : ℝ) / 5) := by
    have hδle1 : δ ^ ((3 : ℝ) / 11) ≤ 1 := Real.rpow_le_one hδ0.le (by linarith) (by norm_num)
    have hk611 : (k : ℝ) ^ ((6 : ℝ) / 11) ≤ (k : ℝ) ^ ((3 : ℝ) / 5) :=
      Real.rpow_le_rpow_of_exponent_le hk1 (by norm_num)
    calc (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)
        ≤ (k : ℝ) ^ ((6 : ℝ) / 11) * 1 := mul_le_mul_of_nonneg_left hδle1 (by positivity)
      _ = (k : ℝ) ^ ((6 : ℝ) / 11) := mul_one _
      _ ≤ (k : ℝ) ^ ((3 : ℝ) / 5) := hk611
  have h3 : (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5) ≤ (k : ℝ) ^ ((3 : ℝ) / 5) := by
    have hδle1 : δ ^ ((2 : ℝ) / 5) ≤ 1 := Real.rpow_le_one hδ0.le (by linarith) (by norm_num)
    calc (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)
        ≤ (k : ℝ) ^ ((3 : ℝ) / 5) * 1 := mul_le_mul_of_nonneg_left hδle1 (by positivity)
      _ = (k : ℝ) ^ ((3 : ℝ) / 5) := mul_one _
  have henv : threePhaseEnvelope k δ ≤ (k : ℝ) ^ ((3 : ℝ) / 5) :=
    max_le h1 (max_le h2 h3)
  exact mul_le_mul_of_nonneg_left henv C_ub_pos.le

end SquarePacking
