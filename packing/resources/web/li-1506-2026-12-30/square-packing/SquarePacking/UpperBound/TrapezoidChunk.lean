module

public import SquarePacking.UpperBound.TrapezoidChain

/-!
# Trapezoid Chunk Packer and Chunked Integer-Width Trapezoid Engine
(`SquarePacking.UpperBound.TrapezoidChunk`)

1. Elementary Lipschitz bounds for `BentCutParams` (`w`, `q`, and exact `r_{m+1}` recurrence);
2. Deterministic `η`-controlled block chain guaranteeing `T_m ∈ [99/100 * T0, T0]`,
   `0 ≤ η_m < q_m * d_m`, `Y_1 ≤ Y_0`, and bounded staircase total variation;
3. `packTrapezoidChunk`: packs `rightTrapezoid χ' z w` (`w ≤ 1 / (200 * T0^3)`,
   `χ' ∈ [20 / T0^2, 20 / T0^2 + 1]`) using any `WallOracle T0 E_wall`;
4. `packTrapezoidInt`: slices any integer-width trapezoid `rightTrapezoid χ z W_int`
   (`χ ≥ 20 / T0^2`) into chunks, peeling off exact zero-waste integer bottom rectangles.
-/

@[expose] public section

noncomputable section

namespace SquarePacking.UpperBound

open Set BigOperators

/-! ## Section 1: Lipschitz & Recurrence Lemmas for `BentCutParams` -/

/-- `|1/√(1+a^2) - 1/√(1+b^2)| ≤ |a - b|` and `|a/√(1+a^2) - b/√(1+b^2)| ≤ |a - b|` for `a, b ≥ 0`. -/
theorem bentCut_u_a_lip {T1 T2 : ℝ} (h1 : 0 ≤ T1) (h2 : 0 ≤ T2) (h12 : T2 ≤ T1) :
    let l1 := Real.sqrt (1 + T1 ^ 2)
    let l2 := Real.sqrt (1 + T2 ^ 2)
    0 ≤ 1 / l2 - 1 / l1 ∧ 1 / l2 - 1 / l1 ≤ T1 * (T1 - T2) ∧
    0 ≤ T1 / l1 - T2 / l2 ∧ T1 / l1 - T2 / l2 ≤ T1 - T2 := by
  intro l1 l2
  have hl1_ge1 : 1 ≤ l1 := by
    calc (1 : ℝ) = Real.sqrt 1 := by simp
      _ ≤ Real.sqrt (1 + T1 ^ 2) := Real.sqrt_le_sqrt (by nlinarith)
  have hl2_ge1 : 1 ≤ l2 := by
    calc (1 : ℝ) = Real.sqrt 1 := by simp
      _ ≤ Real.sqrt (1 + T2 ^ 2) := Real.sqrt_le_sqrt (by nlinarith)
  have hl2_le_l1 : l2 ≤ l1 := Real.sqrt_le_sqrt (by nlinarith)
  have hl1_sq : l1 ^ 2 = 1 + T1 ^ 2 := Real.sq_sqrt (by positivity)
  have hl2_sq : l2 ^ 2 = 1 + T2 ^ 2 := Real.sq_sqrt (by positivity)
  have hl1_pos : 0 < l1 := by linarith
  have hl2_pos : 0 < l2 := by linarith
  have hl_diff : l1 - l2 = (T1 + T2) * (T1 - T2) / (l1 + l2) := by
    have hne : l1 + l2 ≠ 0 := by linarith
    rw [eq_div_iff hne]; nlinarith
  have hl_diff_le : l1 - l2 ≤ T1 * (T1 - T2) := by
    rw [hl_diff]
    have hnum : (T1 + T2) * (T1 - T2) ≤ 2 * T1 * (T1 - T2) := by nlinarith
    have hden : (2 : ℝ) ≤ l1 + l2 := by linarith
    calc (T1 + T2) * (T1 - T2) / (l1 + l2)
        ≤ (2 * T1 * (T1 - T2)) / 2 := div_le_div₀ (by nlinarith) hnum (by norm_num) hden
      _ = T1 * (T1 - T2) := by ring
  have ha_eq : 1 / l2 - 1 / l1 = (l1 - l2) / (l1 * l2) := by field_simp [hl1_pos.ne', hl2_pos.ne']
  have ha_nn : 0 ≤ 1 / l2 - 1 / l1 := by rw [ha_eq]; exact div_nonneg (by linarith) (by positivity)
  have ha_le : 1 / l2 - 1 / l1 ≤ T1 * (T1 - T2) := by
    rw [ha_eq]
    have hprod : 1 ≤ l1 * l2 := by nlinarith
    exact (div_le_self (by linarith) hprod).trans hl_diff_le
  -- `T1/l1 - T2/l2 = (T1*l2 - T2*l1)/(l1*l2)`: multiply by `(T1*l2 + T2*l1)` -> `(T1^2 - T2^2)`!
  have hu_num : (T1 * l2 - T2 * l1) * (T1 * l2 + T2 * l1) = T1 ^ 2 - T2 ^ 2 := by nlinarith
  have hu_nn : 0 ≤ T1 / l1 - T2 / l2 := by
    have heq : T1 / l1 - T2 / l2 = (T1 * l2 - T2 * l1) / (l1 * l2) := by
      field_simp [hl1_pos.ne', hl2_pos.ne']
    rw [heq]; refine div_nonneg ?_ (by positivity)
    have hsum_nn : 0 ≤ T1 * l2 + T2 * l1 := by positivity
    by_cases h0 : T1 * l2 + T2 * l1 = 0
    · have : T1 = 0 := by nlinarith
      have : T2 = 0 := by nlinarith
      simp [*]
    · have hpos : 0 < T1 * l2 + T2 * l1 := lt_of_le_of_ne hsum_nn (Ne.symm h0)
      nlinarith
  have hu_le : T1 / l1 - T2 / l2 ≤ T1 - T2 := by
    have heq : T1 / l1 - T2 / l2 = (T1 - T2) / l1 - T2 * (1 / l2 - 1 / l1) := by
      field_simp [hl1_pos.ne', hl2_pos.ne']; ring
    rw [heq]
    have h1 : (T1 - T2) / l1 ≤ T1 - T2 := div_le_self (by linarith) hl1_ge1
    have h2 : 0 ≤ T2 * (1 / l2 - 1 / l1) := mul_nonneg h2 ha_nn
    linarith
  exact ⟨ha_nn, ha_le, hu_nn, hu_le⟩

/-- `|B1.w - B2.w| ≤ 2 * (T1 - T2)` and `0 ≤ B1.q - B2.q ≤ T1 * (T1 - T2)` for `0 < T2 ≤ T1 ≤ 1/4`. -/
theorem bentCut_wq_lip {T1 T2 z : ℝ} (hT2 : 0 < T2) (h12 : T2 ≤ T1) (hT1 : T1 ≤ 1 / 4)
    (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) :
    let B1 := mkBentCutParams (lt_of_lt_of_le hT2 h12) hT1 hz0 hz1
    let B2 := mkBentCutParams hT2 (h12.trans hT1) hz0 hz1
    0 ≤ B1.q - B2.q ∧ B1.q - B2.q ≤ T1 * (T1 - T2) ∧ |B1.w - B2.w| ≤ 2 * (T1 - T2) := by
  intro B1 B2
  have hlip := bentCut_u_a_lip (by linarith : 0 ≤ T1) hT2.le h12
  have hq_eq : B1.q - B2.q = 1 / Real.sqrt (1 + T2 ^ 2) - 1 / Real.sqrt (1 + T1 ^ 2) := by
    change (1 - 1 / Real.sqrt (1 + T1 ^ 2)) - (1 - 1 / Real.sqrt (1 + T2 ^ 2)) = _; ring
  refine ⟨by rw [hq_eq]; exact hlip.1, by rw [hq_eq]; exact hlip.2.1, ?_⟩
  have hmax_lip : ∀ x y : ℝ, |max x 0 - max y 0| ≤ |x - y| := fun x y => by
    rcases le_total x 0 with hx | hx <;> rcases le_total y 0 with hy | hy
    · rw [max_eq_right hx, max_eq_right hy, sub_self, abs_zero]; exact abs_nonneg _
    · rw [max_eq_right hx, max_eq_left hy, zero_sub, abs_neg, abs_of_nonneg hy,
        abs_of_nonpos (by linarith)]; linarith
    · rw [max_eq_left hx, max_eq_right hy, sub_zero, abs_of_nonneg hx,
        abs_of_nonneg (by linarith)]; linarith
    · rw [max_eq_left hx, max_eq_left hy]
  refine (hmax_lip _ _).trans ?_
  have hdiff : (T1 / Real.sqrt (1 + T1 ^ 2) - z / Real.sqrt (1 + T1 ^ 2)) -
      (T2 / Real.sqrt (1 + T2 ^ 2) - z / Real.sqrt (1 + T2 ^ 2)) =
      (T1 / Real.sqrt (1 + T1 ^ 2) - T2 / Real.sqrt (1 + T2 ^ 2)) +
      z * (1 / Real.sqrt (1 + T2 ^ 2) - 1 / Real.sqrt (1 + T1 ^ 2)) := by ring
  change |(T1 / Real.sqrt (1 + T1 ^ 2) - z / Real.sqrt (1 + T1 ^ 2)) -
      (T2 / Real.sqrt (1 + T2 ^ 2) - z / Real.sqrt (1 + T2 ^ 2))| ≤ 2 * (T1 - T2)
  rw [hdiff]
  have hnn : 0 ≤ (T1 / Real.sqrt (1 + T1 ^ 2) - T2 / Real.sqrt (1 + T2 ^ 2)) +
      z * (1 / Real.sqrt (1 + T2 ^ 2) - 1 / Real.sqrt (1 + T1 ^ 2)) :=
    add_nonneg hlip.2.2.1 (mul_nonneg hz0.le hlip.1)
  rw [abs_of_nonneg hnn]
  have hzx : z * (1 / Real.sqrt (1 + T2 ^ 2) - 1 / Real.sqrt (1 + T1 ^ 2)) ≤ z * (T1 * (T1 - T2)) :=
    mul_le_mul_of_nonneg_left hlip.2.1 hz0.le
  have hu : T1 / Real.sqrt (1 + T1 ^ 2) - T2 / Real.sqrt (1 + T2 ^ 2) ≤ T1 - T2 := hlip.2.2.2
  have hzT1 : z * T1 ≤ 1 := by nlinarith only [hz0, hz1, hT1, hT2, h12]
  have hzx' : z * (T1 * (T1 - T2)) ≤ T1 - T2 := by nlinarith only [hzT1, h12]
  linarith only [hu, hzx, hzx']

/-- **Exact `r_{m+1}` Recurrence Identity**:
Across a full bent-cut block with `M + Y = N`, `P = M * Z - α`, `C' = C - κ * Y + P + c0`,
`r' = N + (η - z * α + z * c0 + (w - w')) / d'` identically! -/
theorem bentCut_r_next_identity {T z χ C : ℝ} (hT0 : 0 < T) (hT1 : T ≤ 1 / 4)
    (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) (N M P : ℕ) (hMN : M ≤ N)
    (hT'_pos : 0 < (mkBentCutParams hT0 hT1 hz0 hz1).T') :
    let B := mkBentCutParams hT0 hT1 hz0 hz1
    let B' := mkBentCutParams hT'_pos (by
      have hid0 := bentCutParams_identities hT0 hT1 hz0 hz1
      have hd0 : 0 ≤ B.d := by linarith [hid0.2.2.2.1.1]
      have hκ_nn : 0 ≤ B.κ := by rw [hid0.2.2.2.2.2.1]; positivity
      change T - B.κ ≤ 1 / 4; linarith) hz0 hz1
    let Y : ℕ := N - M
    let s : ℝ := C - T * (Y : ℝ)
    let C' : ℝ := s + (P : ℝ) + B.c0 + B.T' * (Y : ℝ)
    let η : ℝ := (χ - (Y : ℝ)) + z * s - (M : ℝ) * B.a * B.d - B.w
    let α : ℝ := (M : ℝ) * B.Z - (P : ℝ)
    let r' : ℝ := (χ + z * C' - B'.w) / B'.d
    r' = (N : ℝ) + (η - z * α + z * B.c0 + (B.w - B'.w)) / B'.d := by
  intro B B' Y s C' η α r'
  have hid := bentCutParams_identities hT0 hT1 hz0 hz1
  have haq := hid.2.1.2.2.2.2.2
  have hκ_eq := hid.2.2.2.2.2.1
  have hd_diff := hid.2.2.2.2.2.2.1
  have hqad := hid.2.2.2.2.2.2.2.1
  have hd'_eq : B'.d = B.d' := rfl
  have hd'_pos : 0 < B'.d := by change 0 < 1 + z * B.T'; nlinarith
  have hY_cast : (Y : ℝ) = (N : ℝ) - (M : ℝ) := by dsimp only [Y]; exact Nat.cast_sub hMN
  have hzκ : z * B.κ = B.q ^ 2 * B.d := by rw [hκ_eq, mul_div_cancel₀ _ hz0.ne']
  have hd'_factor : B'.d = (1 - B.q ^ 2) * B.d := by rw [hd'_eq]; linarith
  have hC'_eq : C' = C - B.κ * (Y : ℝ) + (P : ℝ) + B.c0 := by
    dsimp only [C', s]
    have : B.T' = T - B.κ := rfl; rw [this]; ring
  dsimp only [r']
  rw [div_eq_iff hd'_pos.ne', add_mul, div_mul_cancel₀ _ hd'_pos.ne']
  have hnum : χ + z * C' - B'.w = (N : ℝ) * B'.d + (η - z * α + z * B.c0 + (B.w - B'.w)) := by
    rw [hC'_eq, hd'_factor]
    have hη_exp : η = χ + z * C - (Y : ℝ) * B.d - (M : ℝ) * B.a * B.d - B.w := by
      dsimp only [η, s]; change _ = χ + z * C - (Y : ℝ) * (1 + z * T) - (M : ℝ) * B.a * B.d - B.w; ring
    have hP_exp : z * (P : ℝ) = (M : ℝ) * (B.q * B.a * B.d) - z * α := by
      dsimp only [α]; rw [hqad]; ring
    rw [hη_exp]
    have h1 : χ + z * (C - B.κ * (Y : ℝ) + (P : ℝ) + B.c0) - B'.w =
        (χ + z * C) - (z * B.κ) * (Y : ℝ) + z * (P : ℝ) + z * B.c0 - B'.w := by ring
    rw [h1, hzκ, hP_exp, hY_cast]
    have ha_eq : B.a = 1 - B.q := by linarith only [haq]
    rw [ha_eq]; ring
  linarith

/-! ## Section 2: `η`-Controlled Chunk Packer (`packTrapezoidChunk`) -/

/-- Clamped tangent helper keeping `T` inside `[min(T0, 1/4)/2, 1/4]`. -/
private def clampT (T0 T : ℝ) : ℝ :=
  min (max (min T0 (1 / 4) / 2) T) (1 / 4)

private theorem clampT_pos {T0 : ℝ} (hT0 : 0 < T0) (T : ℝ) : 0 < clampT T0 T :=
  lt_min (lt_of_lt_of_le (half_pos (lt_min hT0 (by norm_num))) (le_max_left _ _)) (by norm_num)

private theorem clampT_le {T0 : ℝ} (T : ℝ) : clampT T0 T ≤ 1 / 4 :=
  min_le_right _ _

private theorem clampT_eq_self {T0 T : ℝ} (hT0 : T0 ≤ 1 / 4) (hlo : T0 / 2 ≤ T) (hhi : T ≤ 1 / 4) :
    clampT T0 T = T := by
  unfold clampT
  rw [min_eq_left hT0, max_eq_right hlo, min_eq_left hhi]

private theorem bentCut_lam_pos {T z : ℝ} (B : BentCutParams T z) : 0 < B.lam :=
  lt_trans zero_lt_one (bentCutParams_identities B.hT0 B.hT1 B.hz0 B.hz1).1.1

private theorem bentCut_d_pos {T z : ℝ} (B : BentCutParams T z) : 0 < B.d :=
  lt_of_lt_of_le zero_lt_one (bentCutParams_identities B.hT0 B.hT1 B.hz0 B.hz1).2.2.2.1.1

private theorem bentCut_q_pos {T z : ℝ} (B : BentCutParams T z) : 0 < B.q := by
  have h := (bentCutParams_identities B.hT0 B.hT1 B.hz0 B.hz1).2.2.1.1
  have hB : B = mkBentCutParams B.hT0 B.hT1 B.hz0 B.hz1 := rfl
  have hsq : 0 < T ^ 2 := sq_pos_of_pos B.hT0
  rw [hB]; linarith

private theorem bentCut_Z_pos {T z : ℝ} (B : BentCutParams T z) : 0 < B.Z :=
  (bentCutParams_identities B.hT0 B.hT1 B.hz0 B.hz1).2.2.2.2.1

private theorem bentCut_κ_nonneg {T z : ℝ} (B : BentCutParams T z) : 0 ≤ B.κ := by
  have hid := bentCutParams_identities B.hT0 B.hT1 B.hz0 B.hz1
  have hκ : B.κ = B.q ^ 2 * B.d / z := hid.2.2.2.2.2.1
  have hd : 0 ≤ B.d := le_trans zero_le_one hid.2.2.2.1.1
  rw [hκ]
  exact div_nonneg (mul_nonneg (sq_nonneg _) hd) B.hz0.le

private theorem bentCut_fields_eq {T1 T2 z : ℝ}
    (h1 : 0 < T1) (h1' : T1 ≤ 1 / 4) (h2 : 0 < T2) (h2' : T2 ≤ 1 / 4)
    (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) (heq : T1 = T2) :
    let B1 := mkBentCutParams h1 h1' hz0 hz1
    let B2 := mkBentCutParams h2 h2' hz0 hz1
    B1.lam = B2.lam ∧ B1.a = B2.a ∧ B1.u = B2.u ∧ B1.q = B2.q ∧ B1.d = B2.d ∧
    B1.w = B2.w ∧ B1.Z = B2.Z ∧ B1.κ = B2.κ ∧ B1.T' = B2.T' ∧ B1.d' = B2.d' ∧ B1.c0 = B2.c0 := by
  subst heq
  exact ⟨rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩

private theorem bentCut_identities_at {T_c t z : ℝ}
    (hc0 : 0 < T_c) (hc1 : T_c ≤ 1 / 4) (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) (heq : T_c = t) :
    let B := mkBentCutParams hc0 hc1 hz0 hz1
    (1 < B.lam ∧ B.lam ≤ 1 + t ^ 2 / 2 ∧ B.lam ^ 2 = 1 + t ^ 2) ∧
    (0 < B.a ∧ B.a < 1 ∧ B.u = t * B.a ∧ B.a ^ 2 + B.u ^ 2 = 1 ∧ B.a * B.lam = 1 ∧ B.a + B.q = 1) ∧
    ((2 / 5 : ℝ) * t ^ 2 ≤ B.q ∧ B.q ≤ (1 / 2 : ℝ) * t ^ 2) ∧
    (1 ≤ B.d ∧ B.d ≤ 17 / 16 ∧ 0 ≤ B.w ∧ B.w ≤ t) ∧
    (0 < B.Z ∧ B.κ = B.q ^ 2 * B.d / z ∧ B.d - B.d' = z * B.κ ∧
      B.q * B.a * B.d = z * B.Z ∧ B.lam - 1 = B.q * B.lam ∧
      z * B.lam ^ 2 / B.d = B.κ / B.Z ^ 2) ∧
    (B.T' = t - B.κ ∧ B.c0 = t + (B.lam - 1) + B.κ ∧ B.d = 1 + z * t) := by
  subst heq
  have hid := bentCutParams_identities hc0 hc1 hz0 hz1
  exact ⟨hid.1, hid.2.1, hid.2.2.1, hid.2.2.2.1, hid.2.2.2.2, rfl, rfl, rfl⟩

private theorem trapCutArea_full_block_identity_at {T_c t z χ C : ℝ}
    (hc0 : 0 < T_c) (hc1 : T_c ≤ 1 / 4) (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) (heq : T_c = t)
    (Y M P : ℕ) (hT'_nn : 0 ≤ (mkBentCutParams hc0 hc1 hz0 hz1).T') :
    let B := mkBentCutParams hc0 hc1 hz0 hz1
    let s : ℝ := C - t * (Y : ℝ)
    let C' : ℝ := s + (P : ℝ) + B.c0 + B.T' * (Y : ℝ)
    let η : ℝ := (χ - (Y : ℝ)) + z * s - (M : ℝ) * B.a * B.d - B.w
    let eR : ℝ := z * ((P : ℝ) - (M : ℝ) * B.Z) + B.w + η + z * B.c0
    let L_bot : ℝ := (Y : ℝ) * ((C' - C) - (1 / 2 : ℝ) * (B.T' - t) * (Y : ℝ))
    trapCutArea χ z C' B.T' - trapCutArea χ z C t - L_bot =
      (M : ℝ) * ((P : ℝ) + B.c0) + (1 / 2 : ℝ) * B.κ * (M : ℝ) ^ 2 -
        ((M : ℝ) * B.q * B.d - B.w - η) ^ 2 / (2 * z * B.d) + eR ^ 2 / (2 * z * B.d') := by
  subst heq
  exact trapCutArea_full_block_identity hc0 hc1 hz0 hz1 Y M P hT'_nn

private theorem trapCutArea_partial_block_identity_at {T_c t z χ C : ℝ}
    (hc0 : 0 < T_c) (hc1 : T_c ≤ 1 / 4) (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) (heq : T_c = t)
    (Y M P J_s : ℕ) :
    let B := mkBentCutParams hc0 hc1 hz0 hz1
    let s : ℝ := C - t * (Y : ℝ)
    let C_hi : ℝ := s + (P : ℝ) * B.lam + t * (Y : ℝ)
    let η : ℝ := (χ - (Y : ℝ)) + z * s - (M : ℝ) * B.a * B.d - B.w
    let Δ_right : ℝ := (J_s : ℝ) * B.c0 + (1 / 2 : ℝ) * B.κ * (J_s : ℝ) ^ 2 -
        (J_s : ℝ) * (P : ℝ) * (B.lam - 1)
    trapCutArea χ z C_hi t - trapCutArea χ z C t + Δ_right =
      (P : ℝ) * B.lam * (Y : ℝ) + (M : ℝ) * (P : ℝ) +
        (P : ℝ) * B.lam * (B.w + η) / B.d + (J_s : ℝ) * B.c0 +
        (B.κ / (2 * B.Z ^ 2)) * ((P : ℝ) - B.Z * (J_s : ℝ)) ^ 2 := by
  subst heq
  exact trapCutArea_partial_block_identity hc0 hc1 hz0 hz1 Y M P J_s

private theorem right_wall_piecewise_split_identity_at {T_c t z W s : ℝ}
    (hc0 : 0 < T_c) (hc1 : T_c ≤ 1 / 4) (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) (heq : T_c = t)
    (Y P J_s H_top : ℕ) (hYJ : Y + J_s ≤ H_top) :
    let B := mkBentCutParams hc0 hc1 hz0 hz1
    let C_hi : ℝ := s + (P : ℝ) * B.lam + t * (Y : ℝ)
    let Δ_right : ℝ := (J_s : ℝ) * B.c0 + (1 / 2 : ℝ) * B.κ * (J_s : ℝ) ^ 2 -
        (J_s : ℝ) * (P : ℝ) * (B.lam - 1)
    let wall_lo : ℝ := rightTrapezoidArea (W - (s + (P : ℝ) + B.c0)) B.T' (J_s : ℝ)
    let wall_hi : ℝ := rightTrapezoidArea (W - (C_hi - t * ((Y + J_s : ℕ) : ℝ))) t ((H_top - (Y + J_s) : ℕ) : ℝ)
    rightTrapezoidArea (W - (C_hi - t * (Y : ℝ))) t ((H_top - Y : ℕ) : ℝ) =
      wall_lo + wall_hi + Δ_right := by
  subst heq
  exact right_wall_piecewise_split_identity hc0 hc1 hz0 hz1 Y P J_s H_top hYJ

private theorem bentCutBlock_full_area_deficit_le_at {T_c t z _s η : ℝ}
    (hc0 : 0 < T_c) (hc1 : T_c ≤ 1 / 4) (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) (heq : T_c = t)
    (hzT : z ≤ t) (M P : ℕ)
    (hT'_ge : t / 2 ≤ (mkBentCutParams hc0 hc1 hz0 hz1).T')
    (hM_le : (M : ℝ) ≤ 4 / (mkBentCutParams hc0 hc1 hz0 hz1).q)
    (hη0 : 0 ≤ η) (hη_le : η ≤ 2 * (mkBentCutParams hc0 hc1 hz0 hz1).q * (mkBentCutParams hc0 hc1 hz0 hz1).d)
    (hP_abs : |(P : ℝ) - (M : ℝ) * (mkBentCutParams hc0 hc1 hz0 hz1).Z| ≤ 1) :
    let B := mkBentCutParams hc0 hc1 hz0 hz1
    let eR : ℝ := z * ((P : ℝ) - (M : ℝ) * B.Z) + B.w + η + z * B.c0
    let Ω_area : ℝ := (M : ℝ) * ((P : ℝ) + B.c0) + (1 / 2 : ℝ) * B.κ * (M : ℝ) ^ 2 -
        ((M : ℝ) * B.q * B.d - B.w - η) ^ 2 / (2 * z * B.d) + eR ^ 2 / (2 * z * B.d')
    Ω_area - (M : ℝ) * (P : ℝ) =
      (M : ℝ) * B.c0 + ((M : ℝ) * B.q / z) * (B.w + η) - (B.w + η) ^ 2 / (2 * z * B.d) +
        eR ^ 2 / (2 * z * B.d') ∧
    Ω_area - (M : ℝ) * (P : ℝ) ≤ 80 * (1 / t + t / z) := by
  subst heq
  exact bentCutBlock_full_area_deficit_le (_s := _s) hc0 hc1 hz0 hz1 hzT M P hT'_ge hM_le hη0 hη_le hP_abs

/-- Clean deterministic block-chain state `(C_m, T_m, N_m)`. -/
private def chainState (χ' z T0 : ℝ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le : z ≤ 1 / 4) :
    ℕ → ℝ × ℝ × ℕ
  | 0 =>
      let H_left : ℕ := Nat.floor χ'
      let C0 : ℝ := T0 * (H_left : ℝ) + 30 / T0
      let B0 := mkBentCutParams (clampT_pos hT0_pos T0) (clampT_le T0) hz_pos hz_le
      let r0 : ℝ := (χ' + z * C0 - B0.w) / B0.d
      (C0, T0, Nat.ceil (r0 + 11 / 20))
  | m + 1 =>
      let st := chainState χ' z T0 hT0_pos hz_pos hz_le m
      let Tc := clampT T0 st.2.1
      let B := mkBentCutParams (clampT_pos hT0_pos st.2.1) (clampT_le st.2.1) hz_pos hz_le
      let r : ℝ := (χ' + z * st.1 - B.w) / B.d
      let M : ℕ := Nat.ceil (((st.2.2 : ℝ) - r) / B.q)
      let Y : ℕ := st.2.2 - M
      let s : ℝ := st.1 - Tc * (Y : ℝ)
      let P_full : ℕ := Nat.floor ((M : ℝ) * B.Z)
      let C_next : ℝ := s + (P_full : ℝ) + B.c0 + B.T' * (Y : ℝ)
      (C_next, B.T', st.2.2 + 2)

private abbrev chC (χ' z T0 : ℝ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (m : ℕ) : ℝ :=
  (chainState χ' z T0 hT0_pos hz_pos hz_le_q m).1

private abbrev chT (χ' z T0 : ℝ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (m : ℕ) : ℝ :=
  (chainState χ' z T0 hT0_pos hz_pos hz_le_q m).2.1

private abbrev chN (χ' z T0 : ℝ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (m : ℕ) : ℕ :=
  (chainState χ' z T0 hT0_pos hz_pos hz_le_q m).2.2

private abbrev chB (χ' z T0 : ℝ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (m : ℕ) :
    BentCutParams (clampT T0 (chT χ' z T0 hT0_pos hz_pos hz_le_q m)) z :=
  mkBentCutParams (clampT_pos hT0_pos (chT χ' z T0 hT0_pos hz_pos hz_le_q m))
    (clampT_le (chT χ' z T0 hT0_pos hz_pos hz_le_q m)) hz_pos hz_le_q

private abbrev chR (χ' z T0 : ℝ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (m : ℕ) : ℝ :=
  (χ' + z * chC χ' z T0 hT0_pos hz_pos hz_le_q m - (chB χ' z T0 hT0_pos hz_pos hz_le_q m).w) /
    (chB χ' z T0 hT0_pos hz_pos hz_le_q m).d

private abbrev chM (χ' z T0 : ℝ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (m : ℕ) : ℕ :=
  Nat.ceil (((chN χ' z T0 hT0_pos hz_pos hz_le_q m : ℝ) - chR χ' z T0 hT0_pos hz_pos hz_le_q m) /
    (chB χ' z T0 hT0_pos hz_pos hz_le_q m).q)

private abbrev chY (χ' z T0 : ℝ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (m : ℕ) : ℕ :=
  chN χ' z T0 hT0_pos hz_pos hz_le_q m - chM χ' z T0 hT0_pos hz_pos hz_le_q m

private abbrev chS (χ' z T0 : ℝ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (m : ℕ) : ℝ :=
  chC χ' z T0 hT0_pos hz_pos hz_le_q m -
    clampT T0 (chT χ' z T0 hT0_pos hz_pos hz_le_q m) * (chY χ' z T0 hT0_pos hz_pos hz_le_q m : ℝ)

private abbrev chPFull (χ' z T0 : ℝ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (m : ℕ) : ℕ :=
  Nat.floor ((chM χ' z T0 hT0_pos hz_pos hz_le_q m : ℝ) * (chB χ' z T0 hT0_pos hz_pos hz_le_q m).Z)

private abbrev chEta (χ' z T0 : ℝ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (m : ℕ) : ℝ :=
  (χ' - (chY χ' z T0 hT0_pos hz_pos hz_le_q m : ℝ)) + z * chS χ' z T0 hT0_pos hz_pos hz_le_q m -
    (chM χ' z T0 hT0_pos hz_pos hz_le_q m : ℝ) *
      (chB χ' z T0 hT0_pos hz_pos hz_le_q m).a * (chB χ' z T0 hT0_pos hz_pos hz_le_q m).d -
    (chB χ' z T0 hT0_pos hz_pos hz_le_q m).w

private abbrev chInv (χ' z T0 : ℝ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (m : ℕ) : Prop :=
  let C := chC χ' z T0 hT0_pos hz_pos hz_le_q
  let T := chT χ' z T0 hT0_pos hz_pos hz_le_q
  let N := chN χ' z T0 hT0_pos hz_pos hz_le_q
  let B := chB χ' z T0 hT0_pos hz_pos hz_le_q
  let r := chR χ' z T0 hT0_pos hz_pos hz_le_q
  let M := chM χ' z T0 hT0_pos hz_pos hz_le_q
  let Y := chY χ' z T0 hT0_pos hz_pos hz_le_q
  let P_full := chPFull χ' z T0 hT0_pos hz_pos hz_le_q
  let η := chEta χ' z T0 hT0_pos hz_pos hz_le_q
  (99 / 100 : ℝ) * T0 ≤ T m ∧ T m ≤ T0 ∧
  T0 - T m ≤ 2 * T0 ^ 4 * (C m - C 0) ∧
  C 0 ≤ C m ∧
  (if m = 0 then (11 / 20 : ℝ) ≤ (N m : ℝ) - r m ∧ (N m : ℝ) - r m ≤ 31 / 20
   else (199 / 100 : ℝ) ≤ (N m : ℝ) - r m ∧ (N m : ℝ) - r m ≤ 201 / 100) ∧
  1 ≤ M m ∧ (1 / (2 * (B m).q) ≤ (M m : ℝ)) ∧ ((M m : ℝ) ≤ 4 / (B m).q) ∧
  M m ≤ N m ∧ 1 ≤ Y m ∧ (Y m : ℝ) ≤ 25 / T0 ^ 2 ∧
  0 ≤ η m ∧ η m ≤ (B m).q * (B m).d ∧
  1 ≤ P_full m ∧ (1 / (4 * z) ≤ C (m + 1) - C m) ∧
  (B m).κ ≤ 2 * T0 ^ 4 * (C (m + 1) - C m)

private abbrev chFullFit (χ' z T0 : ℝ) (w : ℕ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (m : ℕ) : Prop :=
  chS χ' z T0 hT0_pos hz_pos hz_le_q m +
    (chPFull χ' z T0 hT0_pos hz_pos hz_le_q m : ℝ) +
    (chB χ' z T0 hT0_pos hz_pos hz_le_q m).c0 ≤ (w : ℝ) - 40 / T0

private theorem chunk_derive_inv {T0 z χ' : ℝ} (w : ℕ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 100)
    (hz_pos : 0 < z) (hz_le_T : z ≤ 16 * T0 ^ 2) (_hT3_le : T0 ^ 3 ≤ z / 20)
    (hχ_lo : 20 / T0 ^ 2 ≤ χ') (hχ_hi : χ' ≤ 20 / T0 ^ 2 + 1)
    (hw_le : (w : ℝ) ≤ 1 / (200 * T0 ^ 3)) (hz_le_q : z ≤ 1 / 4) :
    ∀ m : ℕ,
      (99 / 100 : ℝ) * T0 ≤ chT χ' z T0 hT0_pos hz_pos hz_le_q m →
      chT χ' z T0 hT0_pos hz_pos hz_le_q m ≤ T0 →
      T0 - chT χ' z T0 hT0_pos hz_pos hz_le_q m ≤ 2 * T0 ^ 4 * (chC χ' z T0 hT0_pos hz_pos hz_le_q m - chC χ' z T0 hT0_pos hz_pos hz_le_q 0) →
      chC χ' z T0 hT0_pos hz_pos hz_le_q 0 ≤ chC χ' z T0 hT0_pos hz_pos hz_le_q m →
      chC χ' z T0 hT0_pos hz_pos hz_le_q m ≤ (w : ℝ) →
      (if m = 0 then (11 / 20 : ℝ) ≤ (chN χ' z T0 hT0_pos hz_pos hz_le_q m : ℝ) - chR χ' z T0 hT0_pos hz_pos hz_le_q m ∧
        (chN χ' z T0 hT0_pos hz_pos hz_le_q m : ℝ) - chR χ' z T0 hT0_pos hz_pos hz_le_q m ≤ 31 / 20
       else (199 / 100 : ℝ) ≤ (chN χ' z T0 hT0_pos hz_pos hz_le_q m : ℝ) - chR χ' z T0 hT0_pos hz_pos hz_le_q m ∧
        (chN χ' z T0 hT0_pos hz_pos hz_le_q m : ℝ) - chR χ' z T0 hT0_pos hz_pos hz_le_q m ≤ 201 / 100) →
      chInv χ' z T0 hT0_pos hz_pos hz_le_q m := by
  let st : ℕ → ℝ × ℝ × ℕ := chainState χ' z T0 hT0_pos hz_pos hz_le_q
  let C : ℕ → ℝ := fun m => (st m).1
  let T : ℕ → ℝ := fun m => (st m).2.1
  let N : ℕ → ℕ := fun m => (st m).2.2
  let B : (m : ℕ) → BentCutParams (clampT T0 (T m)) z := fun m =>
    mkBentCutParams (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q
  let r : ℕ → ℝ := fun m => (χ' + z * C m - (B m).w) / (B m).d
  let M : ℕ → ℕ := fun m => Nat.ceil (((N m : ℝ) - r m) / (B m).q)
  let Y : ℕ → ℕ := fun m => N m - M m
  let s : ℕ → ℝ := fun m => C m - clampT T0 (T m) * (Y m : ℝ)
  let P_full : ℕ → ℕ := fun m => Nat.floor ((M m : ℝ) * (B m).Z)
  let η : ℕ → ℝ := fun m => (χ' - (Y m : ℝ)) + z * s m - (M m : ℝ) * (B m).a * (B m).d - (B m).w
  intro m hTlo hThi hTdrop hC0_le hCw hNr
  have hTc_eq : clampT T0 (T m) = T m :=
    clampT_eq_self (by linarith) (by linarith) (by linarith)
  have hBm_pos : 0 < clampT T0 (T m) := clampT_pos hT0_pos (T m)
  have hBm_le : clampT T0 (T m) ≤ 1 / 4 := clampT_le (T m)
  have hid := bentCutParams_identities hBm_pos hBm_le hz_pos hz_le_q
  have hlam_gt1 := hid.1.1; have hlam_le := hid.1.2.1
  have ha_pos := hid.2.1.1; have haq := hid.2.1.2.2.2.2.2
  have hq_lo : (2 / 5 : ℝ) * (T m) ^ 2 ≤ (B m).q := by
    have h1 : (2 / 5 : ℝ) * (clampT T0 (T m)) ^ 2 ≤ (B m).q := hid.2.2.1.1
    have hsq : (clampT T0 (T m)) ^ 2 = (T m) ^ 2 := by rw [hTc_eq]
    linarith
  have hq_hi : (B m).q ≤ (1 / 2 : ℝ) * (T m) ^ 2 := by
    have h1 : (B m).q ≤ (1 / 2 : ℝ) * (clampT T0 (T m)) ^ 2 := hid.2.2.1.2
    have hsq : (clampT T0 (T m)) ^ 2 = (T m) ^ 2 := by rw [hTc_eq]
    linarith
  have hd_ge1 := hid.2.2.2.1.1; have hd_le := hid.2.2.2.1.2.1
  have hw_nn := hid.2.2.2.1.2.2.1
  have hBw_le : (B m).w ≤ T m := by
    have h1 : (B m).w ≤ clampT T0 (T m) := hid.2.2.2.1.2.2.2
    linarith
  have hZ_pos := hid.2.2.2.2.1; have hκ_eq := hid.2.2.2.2.2.1
  have hq_lo0 : (1 / 3 : ℝ) * T0 ^ 2 ≤ (B m).q := by nlinarith only [hq_lo, hTlo, hT0_pos]
  have hq_hi0 : (B m).q ≤ (1 / 2 : ℝ) * T0 ^ 2 := by nlinarith only [hq_hi, hThi, hTlo, hT0_pos]
  have hq_pos : 0 < (B m).q := by nlinarith only [hq_lo0, hT0_pos]
  have hq_small : (B m).q ≤ 1 / 20000 := by nlinarith only [hq_hi0, hT0_pos, hT0_le]
  have hNr_lo : (11 / 20 : ℝ) ≤ (N m : ℝ) - r m := by
    split_ifs at hNr <;> linarith [hNr.1]
  have hNr_hi : (N m : ℝ) - r m ≤ 201 / 100 := by
    split_ifs at hNr <;> linarith [hNr.2]
  have hM_ge_div : ((N m : ℝ) - r m) / (B m).q ≤ (M m : ℝ) := Nat.le_ceil _
  have hM_lt_div : (M m : ℝ) < ((N m : ℝ) - r m) / (B m).q + 1 :=
    Nat.ceil_lt_add_one (div_nonneg (by linarith only [hNr_lo]) hq_pos.le)
  have hM_lo : 1 / (2 * (B m).q) ≤ (M m : ℝ) := by
    have h1 : 1 / (2 * (B m).q) ≤ ((N m : ℝ) - r m) / (B m).q := by
      rw [div_le_div_iff₀ (by positivity) hq_pos]; nlinarith only [hNr_lo, hq_pos]
    linarith only [h1, hM_ge_div]
  have hM_hi : (M m : ℝ) ≤ 4 / (B m).q := by
    have h1 : ((N m : ℝ) - r m) / (B m).q + 1 ≤ 4 / (B m).q := by
      rw [div_add_one hq_pos.ne']; exact div_le_div_of_nonneg_right (by linarith only [hNr_hi, hq_small]) hq_pos.le
    linarith only [h1, hM_lt_div]
  have hM1 : 1 ≤ M m := by
    have : (1 : ℝ) ≤ (M m : ℝ) := by
      have : (1 : ℝ) ≤ 1 / (2 * (B m).q) := by rw [le_div_iff₀ (by positivity)]; linarith only [hq_small]
      linarith only [this, hM_lo]
    exact_mod_cast this
  have hM_le_T0 : (M m : ℝ) ≤ 7 / T0 ^ 2 := by
    have h1 : ((N m : ℝ) - r m) / (B m).q ≤ (201 / 100 : ℝ) / ((1 / 3 : ℝ) * T0 ^ 2) :=
      div_le_div₀ (by positivity) hNr_hi (by positivity) hq_lo0
    have h2 : (201 / 100 : ℝ) / ((1 / 3 : ℝ) * T0 ^ 2) = (603 / 100 : ℝ) / T0 ^ 2 := by
      field_simp [hT0_pos.ne']; ring
    have h3 : (1 : ℝ) ≤ (1 / 10 : ℝ) / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
    have h4 : (603 / 100 : ℝ) / T0 ^ 2 + (1 / 10 : ℝ) / T0 ^ 2 ≤ 7 / T0 ^ 2 := by
      rw [← add_div]; exact div_le_div_of_nonneg_right (by norm_num) (by positivity)
    linarith only [hM_lt_div, h1, h2, h3, h4]
  have hC0_nn : 0 ≤ C 0 := by
    change 0 ≤ T0 * (Nat.floor χ' : ℝ) + 30 / T0; positivity
  have hr_num_lo : 19.5 / T0 ^ 2 ≤ χ' + z * C m - (B m).w := by
    have hzC : 0 ≤ z * C m := mul_nonneg hz_pos.le (by linarith only [hC0_nn, hC0_le])
    have hwT : (B m).w ≤ (1 / 2 : ℝ) / T0 ^ 2 := by
      rw [le_div_iff₀ (by positivity)]; nlinarith only [hBw_le, hThi, hT0_pos, hT0_le]
    have hsub : 20 / T0 ^ 2 - (1 / 2 : ℝ) / T0 ^ 2 = 19.5 / T0 ^ 2 := by ring
    linarith only [hχ_lo, hzC, hwT, hsub]
  have hr_lo : 18 / T0 ^ 2 ≤ r m := by
    dsimp only [r]
    have hd_pos : 0 < (B m).d := by linarith only [hd_ge1]
    have h195_nn : 0 ≤ 19.5 / T0 ^ 2 := by positivity
    calc 18 / T0 ^ 2 = (18 * (17 / 16 : ℝ)) / ((17 / 16 : ℝ) * T0 ^ 2) := by ring
      _ ≤ (19.5 / T0 ^ 2) / (17 / 16 : ℝ) := by
          rw [div_div, mul_comm (T0 ^ 2)]; exact div_le_div_of_nonneg_right (by norm_num) (by positivity)
      _ ≤ (χ' + z * C m - (B m).w) / (B m).d :=
          div_le_div₀ (by linarith only [hr_num_lo, h195_nn]) hr_num_lo hd_pos hd_le
  have hr_hi : r m ≤ 22 / T0 ^ 2 := by
    dsimp only [r]
    have hzw : z * (w : ℝ) ≤ 1 / T0 ^ 2 := by
      have h1 : z * (w : ℝ) ≤ (16 * T0 ^ 2) * (1 / (200 * T0 ^ 3)) :=
        mul_le_mul hz_le_T hw_le (Nat.cast_nonneg _) (by positivity)
      have h2 : (16 * T0 ^ 2) * (1 / (200 * T0 ^ 3)) = (2 / 25 : ℝ) / T0 := by
        field_simp [hT0_pos.ne']; ring
      have h3 : (2 / 25 : ℝ) / T0 ≤ 1 / T0 ^ 2 := by
        rw [div_le_div_iff₀ hT0_pos (by positivity)]; nlinarith only [hT0_pos, hT0_le]
      linarith only [h1, h2, h3]
    have h1_le : (1 : ℝ) ≤ 1 / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
    have h22 : 20 / T0 ^ 2 + 1 / T0 ^ 2 + 1 / T0 ^ 2 = 22 / T0 ^ 2 := by ring
    have hnum : χ' + z * C m - (B m).w ≤ 22 / T0 ^ 2 := by
      have hzCm : z * C m ≤ z * (w : ℝ) := mul_le_mul_of_nonneg_left hCw hz_pos.le
      linarith only [hχ_hi, hzCm, hzw, h1_le, h22, hw_nn]
    have hnum_nn : 0 ≤ χ' + z * C m - (B m).w := by
      have : 0 ≤ 19.5 / T0 ^ 2 := by positivity
      linarith only [this, hr_num_lo]
    exact (div_le_self hnum_nn hd_ge1).trans hnum
  have hMN : M m ≤ N m := by
    have hR : (M m : ℝ) + 1 ≤ (N m : ℝ) := by
      have h1 : (1 : ℝ) ≤ 1 / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
      have hsum : 7 / T0 ^ 2 + 1 / T0 ^ 2 ≤ 18 / T0 ^ 2 := by
        rw [← add_div]; exact div_le_div_of_nonneg_right (by norm_num) (by positivity)
      linarith only [hM_le_T0, h1, hsum, hr_lo, hNr_lo]
    exact_mod_cast (by linarith only [hR] : (M m : ℝ) ≤ (N m : ℝ))
  have hY_cast : (Y m : ℝ) = (N m : ℝ) - (M m : ℝ) := by dsimp only [Y]; exact Nat.cast_sub hMN
  have hY1 : 1 ≤ Y m := by
    have hR : (1 : ℝ) ≤ (Y m : ℝ) := by
      rw [hY_cast]
      have h1 : (1 : ℝ) ≤ 1 / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
      have hsum : 7 / T0 ^ 2 + 1 / T0 ^ 2 ≤ 18 / T0 ^ 2 := by
        rw [← add_div]; exact div_le_div_of_nonneg_right (by norm_num) (by positivity)
      linarith only [hM_le_T0, h1, hsum, hr_lo, hNr_lo]
    exact_mod_cast hR
  have hY_hi : (Y m : ℝ) ≤ 25 / T0 ^ 2 := by
    rw [hY_cast]
    have h3 : (3 : ℝ) ≤ 3 / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
    have h25 : 22 / T0 ^ 2 + 3 / T0 ^ 2 = 25 / T0 ^ 2 := by ring
    have hM_nn : (0 : ℝ) ≤ (M m : ℝ) := Nat.cast_nonneg _
    linarith only [h3, h25, hr_hi, hNr_hi, hM_nn]
  -- Check `η m = ((M m) * q - (N m - r m)) * d ∈ [0, q * d]`!
  have hη_eq : η m = ((M m : ℝ) * (B m).q - ((N m : ℝ) - r m)) * (B m).d := by
    dsimp only [η, s, r]
    have hd_ne : (B m).d ≠ 0 := by linarith
    have hd_def : (B m).d = 1 + z * clampT T0 (T m) := rfl
    have ha_eq : (B m).a = 1 - (B m).q := by linarith only [haq]
    rw [hY_cast]
    field_simp [hd_ne]
    rw [ha_eq, hd_def]; ring
  have hη_lo : 0 ≤ η m := by
    rw [hη_eq]
    have h1 : (N m : ℝ) - r m ≤ (M m : ℝ) * (B m).q := (div_le_iff₀ hq_pos).mp hM_ge_div
    exact mul_nonneg (by linarith) (by linarith)
  have hη_hi : η m ≤ (B m).q * (B m).d := by
    rw [hη_eq]
    have h1 : (M m : ℝ) * (B m).q - ((N m : ℝ) - r m) ≤ (B m).q := by
      have := (lt_div_iff₀ hq_pos).mp (by
        have : (M m : ℝ) - 1 < ((N m : ℝ) - r m) / (B m).q := by linarith
        exact this)
      linarith
    exact mul_le_mul_of_nonneg_right h1 (by linarith)
  -- Check `P_full m ≥ 1`, `C (m+1) - C m ≥ 1 / (4 * z)`, and `κ m ≤ 2 * T0^4 * (C (m+1) - C m)`!
  have hMZ_ge : 1 / (2.2 * z) ≤ (M m : ℝ) * (B m).Z := by
    have hZ_def : (B m).Z = (B m).q * (B m).d / (z * (B m).lam) := rfl
    have hqZ : (1 / (2 * (B m).q)) * (B m).Z = (B m).d / (2 * z * (B m).lam) := by
      rw [hZ_def]; field_simp [hq_pos.ne', hz_pos.ne', show (B m).lam ≠ 0 by linarith only [hlam_gt1]]
    have hlam_le11 : (B m).lam ≤ 11 / 10 := by nlinarith only [hlam_le, hBm_pos, hBm_le]
    have h1 : (1 / (2.2 * z)) ≤ (B m).d / (2 * z * (B m).lam) := by
      have hlam_pos : 0 < (B m).lam := by linarith only [hlam_gt1]
      rw [div_le_div_iff₀ (by positivity) (by positivity)]
      nlinarith only [hd_ge1, hlam_le11, hz_pos]
    have h2 : (1 / (2 * (B m).q)) * (B m).Z ≤ (M m : ℝ) * (B m).Z :=
      mul_le_mul_of_nonneg_right hM_lo hZ_pos.le
    linarith only [hqZ, h1, h2]
  have h1_le_z : (1 : ℝ) ≤ 1 / (10 * z) := by
    rw [le_div_iff₀ (by positivity)]; nlinarith only [hz_le_T, hT0_pos, hT0_le]
  have hP_ge : 1 / (3 * z) ≤ (P_full m : ℝ) := by
    have hfl : (M m : ℝ) * (B m).Z - 1 < (P_full m : ℝ) := by
      dsimp only [P_full]; linarith only [Nat.lt_floor_add_one ((M m : ℝ) * (B m).Z)]
    have h1 : 1 / (2.2 * z) - 1 / (10 * z) ≥ 1 / (3 * z) := by
      have heq : 1 / (2.2 * z) - 1 / (10 * z) = (39 / 110 : ℝ) / z := by
        field_simp [hz_pos.ne']; ring
      have heq2 : 1 / (3 * z) = (1 / 3 : ℝ) / z := by ring
      rw [heq, heq2]; exact div_le_div_of_nonneg_right (by norm_num) hz_pos.le
    linarith only [hMZ_ge, h1_le_z, hfl, h1]
  have hP1 : 1 ≤ P_full m := by
    have h3z : (1 : ℝ) ≤ 1 / (3 * z) := by
      rw [le_div_iff₀ (by positivity)]; nlinarith only [hz_le_T, hT0_pos, hT0_le]
    exact_mod_cast (le_trans h3z hP_ge)
  have hκ_hi : (B m).κ ≤ (1 / 2 : ℝ) * T0 ^ 4 / z := by
    rw [hκ_eq]
    have hq2 : (B m).q ^ 2 ≤ (1 / 4 : ℝ) * T0 ^ 4 := by nlinarith only [hq_pos, hq_hi0, hT0_pos]
    have hnum : (B m).q ^ 2 * (B m).d ≤ (1 / 2 : ℝ) * T0 ^ 4 := by nlinarith only [hq2, hd_le, hq_pos, hT0_pos]
    exact div_le_div_of_nonneg_right hnum hz_pos.le
  have hC_step_eq : C (m + 1) - C m = (P_full m : ℝ) + (B m).c0 - (B m).κ * (Y m : ℝ) := by
    change (s m + (P_full m : ℝ) + (B m).c0 + (B m).T' * (Y m : ℝ)) - C m = _
    dsimp only [s]
    have hT'_def : (B m).T' = clampT T0 (T m) - (B m).κ := rfl
    rw [hT'_def]; ring
  have hc0_nn : 0 ≤ (B m).c0 := by
    change 0 ≤ clampT T0 (T m) + ((B m).lam - 1) + (B m).κ
    have hκ_nn : 0 ≤ (B m).κ := bentCut_κ_nonneg (B m)
    linarith only [hBm_pos, hlam_gt1, hκ_nn]
  have hκY_le : (B m).κ * (Y m : ℝ) ≤ 1 / (12 * z) := by
    have h1 : (B m).κ * (Y m : ℝ) ≤ ((1 / 2 : ℝ) * T0 ^ 4 / z) * (25 / T0 ^ 2) :=
      mul_le_mul hκ_hi hY_hi (Nat.cast_nonneg _) (by positivity)
    have h2 : ((1 / 2 : ℝ) * T0 ^ 4 / z) * (25 / T0 ^ 2) = (25 / 2 : ℝ) * T0 ^ 2 / z := by
      field_simp [hT0_pos.ne', hz_pos.ne']
    have h3 : (25 / 2 : ℝ) * T0 ^ 2 / z ≤ (1 / 12 : ℝ) / z :=
      div_le_div_of_nonneg_right (by nlinarith only [hT0_pos, hT0_le]) hz_pos.le
    have h4 : (1 / 12 : ℝ) / z = 1 / (12 * z) := by ring
    linarith only [h1, h2, h3, h4]
  have hC_adv : 1 / (4 * z) ≤ C (m + 1) - C m := by
    rw [hC_step_eq]
    have h1 : 1 / (3 * z) - 1 / (12 * z) = 1 / (4 * z) := by field_simp [hz_pos.ne']; ring
    linarith only [hP_ge, hc0_nn, hκY_le, h1]
  have hκ_adv : (B m).κ ≤ 2 * T0 ^ 4 * (C (m + 1) - C m) := by
    have h1 : (1 / 2 : ℝ) * T0 ^ 4 / z = 2 * T0 ^ 4 * (1 / (4 * z)) := by ring
    calc (B m).κ ≤ (1 / 2 : ℝ) * T0 ^ 4 / z := hκ_hi
      _ = 2 * T0 ^ 4 * (1 / (4 * z)) := h1
      _ ≤ 2 * T0 ^ 4 * (C (m + 1) - C m) := mul_le_mul_of_nonneg_left hC_adv (by positivity)
  exact ⟨hTlo, hThi, hTdrop, hC0_le, hNr, hM1, hM_lo, hM_hi, hMN, hY1, hY_hi,
    hη_lo, hη_hi, hP1, hC_adv, hκ_adv⟩

private theorem chunk_inv_zero {T0 z χ' : ℝ} (w : ℕ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 100)
    (hz_pos : 0 < z) (hz_le_T : z ≤ 16 * T0 ^ 2) (hT3_le : T0 ^ 3 ≤ z / 20)
    (hχ_lo : 20 / T0 ^ 2 ≤ χ') (hχ_hi : χ' ≤ 20 / T0 ^ 2 + 1)
    (hw_le : (w : ℝ) ≤ 1 / (200 * T0 ^ 3)) (hz_le_q : z ≤ 1 / 4)
    (hC0w : chC χ' z T0 hT0_pos hz_pos hz_le_q 0 ≤ (w : ℝ)) :
    chInv χ' z T0 hT0_pos hz_pos hz_le_q 0 := by
  let st : ℕ → ℝ × ℝ × ℕ := chainState χ' z T0 hT0_pos hz_pos hz_le_q
  let C : ℕ → ℝ := fun m => (st m).1
  let T : ℕ → ℝ := fun m => (st m).2.1
  let N : ℕ → ℕ := fun m => (st m).2.2
  let B : (m : ℕ) → BentCutParams (clampT T0 (T m)) z := fun m =>
    mkBentCutParams (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q
  let r : ℕ → ℝ := fun m => (χ' + z * C m - (B m).w) / (B m).d
  have hT0_eq : T 0 = T0 := rfl
  refine chunk_derive_inv w hT0_pos hT0_le hz_pos hz_le_T hT3_le hχ_lo hχ_hi hw_le hz_le_q 0
    (by change (99 / 100 : ℝ) * T0 ≤ T0; linarith)
    (by change T0 ≤ T0; exact le_rfl)
    (by change T0 - T0 ≤ 2 * T0 ^ 4 * (C 0 - C 0); simp)
    le_rfl hC0w ?_
  simp only [↓reduceIte]
  change (11 / 20 : ℝ) ≤ (Nat.ceil (r 0 + 11 / 20) : ℝ) - r 0 ∧
    (Nat.ceil (r 0 + 11 / 20) : ℝ) - r 0 ≤ 31 / 20
  have hTc0 : clampT T0 (T 0) = T0 := by
    rw [hT0_eq]; exact clampT_eq_self (by linarith) (by linarith) (by linarith)
  have hr0_nn : 0 ≤ r 0 := by
    dsimp only [r]
    have hid0 := bentCut_identities_at (clampT_pos hT0_pos (T 0)) (clampT_le (T 0)) hz_pos hz_le_q hTc0
    have hw0 : (B 0).w ≤ T0 := hid0.2.2.2.1.2.2.2
    have hC0_nn : 0 ≤ C 0 := by change 0 ≤ T0 * (Nat.floor χ' : ℝ) + 30 / T0; positivity
    have hnum : 0 ≤ χ' + z * C 0 - (B 0).w := by
      have h1 : T0 ≤ 20 / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
      nlinarith only [hχ_lo, hz_pos, hC0_nn, hw0, h1]
    exact div_nonneg hnum (by linarith only [hid0.2.2.2.1.1])
  exact ⟨by linarith [Nat.le_ceil (r 0 + 11 / 20)],
    by linarith [Nat.ceil_lt_add_one (by linarith : 0 ≤ r 0 + 11 / 20)]⟩

private theorem chunk_inv_step {T0 z χ' : ℝ} (w : ℕ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 100)
    (hz_pos : 0 < z) (hz_le_T : z ≤ 16 * T0 ^ 2) (hT3_le : T0 ^ 3 ≤ z / 20)
    (hχ_lo : 20 / T0 ^ 2 ≤ χ') (hχ_hi : χ' ≤ 20 / T0 ^ 2 + 1)
    (hw_le : (w : ℝ) ≤ 1 / (200 * T0 ^ 3)) (hz_le_q : z ≤ 1 / 4) :
    ∀ m : ℕ, chInv χ' z T0 hT0_pos hz_pos hz_le_q m →
      chC χ' z T0 hT0_pos hz_pos hz_le_q (m + 1) ≤ (w : ℝ) →
      chInv χ' z T0 hT0_pos hz_pos hz_le_q (m + 1) := by
  let st : ℕ → ℝ × ℝ × ℕ := chainState χ' z T0 hT0_pos hz_pos hz_le_q
  let C : ℕ → ℝ := fun m => (st m).1
  let T : ℕ → ℝ := fun m => (st m).2.1
  let N : ℕ → ℕ := fun m => (st m).2.2
  let B : (m : ℕ) → BentCutParams (clampT T0 (T m)) z := fun m =>
    mkBentCutParams (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q
  let r : ℕ → ℝ := fun m => (χ' + z * C m - (B m).w) / (B m).d
  let M : ℕ → ℕ := fun m => Nat.ceil (((N m : ℝ) - r m) / (B m).q)
  let Y : ℕ → ℕ := fun m => N m - M m
  let s : ℕ → ℝ := fun m => C m - clampT T0 (T m) * (Y m : ℝ)
  let P_full : ℕ → ℕ := fun m => Nat.floor ((M m : ℝ) * (B m).Z)
  let η : ℕ → ℝ := fun m => (χ' - (Y m : ℝ)) + z * s m - (M m : ℝ) * (B m).a * (B m).d - (B m).w
  intro m hm hC1w
  rcases hm with ⟨hTlo, hThi, hTdrop, hC0_le, _, _, _, _, hMN, _, _, hη_lo, hη_hi, _, hC_adv, hκ_adv⟩
  have hTc_eq : clampT T0 (T m) = T m :=
    clampT_eq_self (by linarith) (by linarith) (by linarith)
  have hid := bentCut_identities_at (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q hTc_eq
  have hκ_nn : 0 ≤ (B m).κ := bentCut_κ_nonneg (B m)
  have hT1_eq : T (m + 1) = (B m).T' := rfl
  have hT1_sub : T m - T (m + 1) = (B m).κ := by
    rw [hT1_eq, hid.2.2.2.2.2.1]; ring
  have hT1_hi : T (m + 1) ≤ T0 := by linarith
  have hT1_drop : T0 - T (m + 1) ≤ 2 * T0 ^ 4 * (C (m + 1) - C 0) := by linarith
  have hC0_le1 : C 0 ≤ C (m + 1) := by linarith [show 0 < 1 / (4 * z) by positivity]
  have hC0_nn : 0 ≤ C 0 := by change 0 ≤ T0 * (Nat.floor χ' : ℝ) + 30 / T0; positivity
  have hT1_lo : (99 / 100 : ℝ) * T0 ≤ T (m + 1) := by
    have h1 : 2 * T0 ^ 4 * (C (m + 1) - C 0) ≤ 2 * T0 ^ 4 * (w : ℝ) := by
      have : C (m + 1) - C 0 ≤ (w : ℝ) := by linarith
      exact mul_le_mul_of_nonneg_left this (by positivity)
    have h2 : 2 * T0 ^ 4 * (w : ℝ) ≤ 2 * T0 ^ 4 * (1 / (200 * T0 ^ 3)) :=
      mul_le_mul_of_nonneg_left hw_le (by positivity)
    have h3 : 2 * T0 ^ 4 * (1 / (200 * T0 ^ 3)) = (1 / 100 : ℝ) * T0 := by
      field_simp [hT0_pos.ne']; ring
    linarith
  have hTc1_eq : clampT T0 (T (m + 1)) = T (m + 1) :=
    clampT_eq_self (by linarith) (by linarith) (by linarith)
  -- Exact `r (m + 1)` formula via `bentCut_r_next_identity`!
  have hT'_pos : 0 < (B m).T' := by rw [← hT1_eq]; linarith
  have hr_next := bentCut_r_next_identity (χ := χ') (C := C m) (clampT_pos hT0_pos (T m)) (clampT_le (T m))
    hz_pos hz_le_q (N m) (M m) (P_full m) hMN hT'_pos
  have hrm1_eq : r (m + 1) = (N m : ℝ) +
      (η m - z * ((M m : ℝ) * (B m).Z - (P_full m : ℝ)) + z * (B m).c0 + ((B m).w - (B (m + 1)).w)) /
        (B (m + 1)).d := by
    have hfe := bentCut_fields_eq (clampT_pos hT0_pos (T (m + 1))) (clampT_le (T (m + 1)))
      hT'_pos (by rw [← hT1_eq]; linarith) hz_pos hz_le_q (by rw [hTc1_eq, hT1_eq])
    dsimp only [r]
    rw [hfe.2.2.2.2.2.1, hfe.2.2.2.2.1]
    exact hr_next
  -- Bound `|r (m + 1) - N m| ≤ 1 / 100`!
  have hα_nn : 0 ≤ (M m : ℝ) * (B m).Z - (P_full m : ℝ) := by
    dsimp only [P_full]
    linarith [Nat.floor_le (mul_nonneg (Nat.cast_nonneg (M m)) (bentCut_Z_pos (B m)).le)]
  have hα_le1 : (M m : ℝ) * (B m).Z - (P_full m : ℝ) ≤ 1 := by
    dsimp only [P_full]; linarith [Nat.lt_floor_add_one ((M m : ℝ) * (B m).Z)]
  have hκ_small : (B m).κ ≤ (1 / 40 : ℝ) * T0 := by
    have hq_hi : (B m).q ≤ (1 / 2 : ℝ) * T0 ^ 2 := by nlinarith only [hid.2.2.1.2, hTlo, hThi, hT0_pos]
    have hq_pos : 0 < (B m).q := bentCut_q_pos (B m)
    have hd_le := hid.2.2.2.1.2.1
    rw [hid.2.2.2.2.1.2.1]
    have hnum : (B m).q ^ 2 * (B m).d ≤ (1 / 2 : ℝ) * T0 ^ 4 := by nlinarith only [hq_pos, hq_hi, hd_le, hT0_pos]
    calc (B m).q ^ 2 * (B m).d / z ≤ ((1 / 2 : ℝ) * T0 ^ 4) / (20 * T0 ^ 3) :=
          div_le_div₀ (by positivity) hnum (by positivity) (by linarith)
      _ = (1 / 40 : ℝ) * T0 := by field_simp [hT0_pos.ne']; ring
  have hc0_le : (B m).c0 ≤ 2 * T0 := by
    rw [hid.2.2.2.2.2.2.1]; nlinarith only [hid.1.2.1, hTlo, hThi, hκ_small, hT0_pos, hT0_le]
  have hw_lip : |(B m).w - (B (m + 1)).w| ≤ 2 * (B m).κ := by
    have h := bentCut_wq_lip (by linarith : 0 < T (m + 1)) (by linarith : T (m + 1) ≤ T m)
      (by linarith : T m ≤ 1 / 4) hz_pos hz_le_q
    have hw1 := (bentCut_fields_eq (clampT_pos hT0_pos (T m)) (clampT_le (T m))
      (by linarith : 0 < T m) (by linarith : T m ≤ 1 / 4) hz_pos hz_le_q hTc_eq).2.2.2.2.2.1
    have hw2 := (bentCut_fields_eq (clampT_pos hT0_pos (T (m + 1))) (clampT_le (T (m + 1)))
      (by linarith : 0 < T (m + 1)) (by linarith : T (m + 1) ≤ 1 / 4) hz_pos hz_le_q hTc1_eq).2.2.2.2.2.1
    rw [hw1, hw2]; have h2 := h.2.2; linarith only [h2, hT1_sub]
  have hη_small : η m ≤ T0 ^ 2 := by
    have hq_hi : (B m).q ≤ (1 / 2 : ℝ) * T0 ^ 2 := by nlinarith only [hid.2.2.1.2, hTlo, hThi, hT0_pos]
    nlinarith only [hη_hi, hq_hi, hid.2.2.2.1.2.1, hid.2.2.2.1.1, hT0_pos]
  have hnum_abs : |η m - z * ((M m : ℝ) * (B m).Z - (P_full m : ℝ)) + z * (B m).c0 +
      ((B m).w - (B (m + 1)).w)| ≤ 1 / 100 := by
    have h1 : |η m| ≤ T0 ^ 2 := by rw [abs_of_nonneg hη_lo]; exact hη_small
    have h2 : |z * ((M m : ℝ) * (B m).Z - (P_full m : ℝ))| ≤ z := by
      rw [abs_of_nonneg (mul_nonneg hz_pos.le hα_nn)]; nlinarith only [hz_pos, hα_le1]
    have h3 : |z * (B m).c0| ≤ 2 * z * T0 := by
      have hc0_nn : 0 ≤ (B m).c0 := by
        rw [hid.2.2.2.2.2.2.1]; linarith only [hTlo, hT0_pos, hid.1.1, hκ_nn]
      rw [abs_of_nonneg (mul_nonneg hz_pos.le hc0_nn)]; nlinarith only [hz_pos, hc0_le]
    have htri1 := abs_add_le (η m - z * ((M m : ℝ) * (B m).Z - (P_full m : ℝ)) + z * (B m).c0)
      ((B m).w - (B (m + 1)).w)
    have htri2 := abs_add_le (η m - z * ((M m : ℝ) * (B m).Z - (P_full m : ℝ))) (z * (B m).c0)
    have htri3 := abs_sub (η m) (z * ((M m : ℝ) * (B m).Z - (P_full m : ℝ)))
    nlinarith only [h1, h2, h3, hw_lip, hκ_small, htri1, htri2, htri3, hz_le_T, hT0_pos, hT0_le]
  have hd1_ge1 : 1 ≤ (B (m + 1)).d :=
    (bentCutParams_identities (clampT_pos hT0_pos (T (m + 1))) (clampT_le (T (m + 1))) hz_pos hz_le_q).2.2.2.1.1
  have hε_abs : |r (m + 1) - (N m : ℝ)| ≤ 1 / 100 := by
    rw [hrm1_eq, add_sub_cancel_left, abs_div, abs_of_pos (bentCut_d_pos (B (m + 1)))]
    exact (div_le_self (abs_nonneg _) hd1_ge1).trans hnum_abs
  refine chunk_derive_inv w hT0_pos hT0_le hz_pos hz_le_T hT3_le hχ_lo hχ_hi hw_le hz_le_q (m + 1) hT1_lo hT1_hi hT1_drop hC0_le1 hC1w ?_
  simp only [Nat.succ_ne_zero m, ↓reduceIte]
  have hN1 : (N (m + 1) : ℝ) = (N m : ℝ) + 2 := by change ((N m + 2 : ℕ) : ℝ) = _; push_cast; ring
  rcases abs_le.mp hε_abs with ⟨hlo, hhi⟩
  rw [hN1]; constructor <;> linarith

private theorem chunk_chain_props {T0 z χ' : ℝ} (w : ℕ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 100)
    (hz_pos : 0 < z) (hz_le_T : z ≤ 16 * T0 ^ 2) (hT3_le : T0 ^ 3 ≤ z / 20)
    (hχ_lo : 20 / T0 ^ 2 ≤ χ') (hχ_hi : χ' ≤ 20 / T0 ^ 2 + 1)
    (hw_le : (w : ℝ) ≤ 1 / (200 * T0 ^ 3)) (hz_le_q : z ≤ 1 / 4)
    (hχ_nn : 0 ≤ χ') (hw_small : 200 / T0 < (w : ℝ)) :
    ∃ K : ℕ,
      ¬ chFullFit χ' z T0 w hT0_pos hz_pos hz_le_q K ∧
      (∀ m < K, chFullFit χ' z T0 w hT0_pos hz_pos hz_le_q m) ∧
      (∀ m ≤ K, chInv χ' z T0 hT0_pos hz_pos hz_le_q m ∧ chC χ' z T0 hT0_pos hz_pos hz_le_q m ≤ (w : ℝ)) ∧
      (K : ℝ) ≤ 4 * (w : ℝ) * z ∧
      (1 ≤ K → chY χ' z T0 hT0_pos hz_pos hz_le_q 1 ≤ chY χ' z T0 hT0_pos hz_pos hz_le_q 0) ∧
      chC χ' z T0 hT0_pos hz_pos hz_le_q 0 ≤ 51 / T0 := by
  let st : ℕ → ℝ × ℝ × ℕ := chainState χ' z T0 hT0_pos hz_pos hz_le_q
  let C : ℕ → ℝ := fun m => (st m).1
  let T : ℕ → ℝ := fun m => (st m).2.1
  let N : ℕ → ℕ := fun m => (st m).2.2
  let B : (m : ℕ) → BentCutParams (clampT T0 (T m)) z := fun m =>
    mkBentCutParams (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q
  let r : ℕ → ℝ := fun m => (χ' + z * C m - (B m).w) / (B m).d
  let M : ℕ → ℕ := fun m => Nat.ceil (((N m : ℝ) - r m) / (B m).q)
  let Y : ℕ → ℕ := fun m => N m - M m
  let s : ℕ → ℝ := fun m => C m - clampT T0 (T m) * (Y m : ℝ)
  let P_full : ℕ → ℕ := fun m => Nat.floor ((M m : ℝ) * (B m).Z)
  let Inv : ℕ → Prop := chInv χ' z T0 hT0_pos hz_pos hz_le_q
  have hHleft_le : (Nat.floor χ' : ℝ) ≤ χ' := Nat.floor_le hχ_nn
  have hC0_le51 : C 0 ≤ 51 / T0 := by
    change T0 * (Nat.floor χ' : ℝ) + 30 / T0 ≤ 51 / T0
    have h1 : T0 * (Nat.floor χ' : ℝ) ≤ T0 * (20 / T0 ^ 2 + 1) :=
      mul_le_mul_of_nonneg_left (hHleft_le.trans hχ_hi) hT0_pos.le
    have h2 : T0 * (20 / T0 ^ 2 + 1) = 20 / T0 + T0 := by field_simp [hT0_pos.ne']
    have h3 : T0 ≤ 1 / T0 := by rw [le_div_iff₀ hT0_pos]; nlinarith only [hT0_pos, hT0_le]
    have hsum : 20 / T0 + 1 / T0 + 30 / T0 = 51 / T0 := by ring
    linarith only [h1, h2, h3, hsum]
  have hC0_le_w : C 0 ≤ (w : ℝ) := by
    have h51 : 51 / T0 ≤ 200 / T0 := div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
    linarith only [hC0_le51, h51, hw_small]
  let fullFit : ℕ → Prop := fun m => s m + (P_full m : ℝ) + (B m).c0 ≤ (w : ℝ) - 40 / T0
  have hC_step_le_w : ∀ m : ℕ, Inv m → fullFit m → C (m + 1) ≤ (w : ℝ) := by
    intro m hm hfit
    have hTc_eq : clampT T0 (T m) = T m :=
      clampT_eq_self (by linarith) (by linarith [hm.1]) (by linarith [hm.2.1])
    have hid := bentCut_identities_at (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q hTc_eq
    have hT'_le : (B m).T' ≤ T0 := by
      have hκ_nn : 0 ≤ (B m).κ := bentCut_κ_nonneg (B m)
      rw [hid.2.2.2.2.2.1]; linarith only [hm.2.1, hκ_nn]
    have hTY : (B m).T' * (Y m : ℝ) ≤ 25 / T0 := by
      have h1 : (B m).T' * (Y m : ℝ) ≤ T0 * (25 / T0 ^ 2) :=
        mul_le_mul hT'_le hm.2.2.2.2.2.2.2.2.2.2.1 (Nat.cast_nonneg _) hT0_pos.le
      have h2 : T0 * (25 / T0 ^ 2) = 25 / T0 := by field_simp [hT0_pos.ne']
      linarith only [h1, h2]
    change s m + (P_full m : ℝ) + (B m).c0 + (B m).T' * (Y m : ℝ) ≤ (w : ℝ)
    dsimp only [fullFit] at hfit
    have h25_40 : 25 / T0 ≤ 40 / T0 := div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
    linarith only [hfit, hTY, h25_40]
  have hex_stop : ∃ m : ℕ, ¬ fullFit m := by
    by_contra hall; push Not at hall
    have hInv_all : ∀ m : ℕ, Inv m ∧ C m ≤ (w : ℝ) := fun m => by
      induction m with
      | zero => exact ⟨chunk_inv_zero w hT0_pos hT0_le hz_pos hz_le_T hT3_le hχ_lo hχ_hi hw_le hz_le_q hC0_le_w, hC0_le_w⟩
      | succ k ihk =>
        have hCk1 : C (k + 1) ≤ (w : ℝ) := hC_step_le_w k ihk.1 (hall k)
        exact ⟨chunk_inv_step w hT0_pos hT0_le hz_pos hz_le_T hT3_le hχ_lo hχ_hi hw_le hz_le_q k ihk.1 hCk1, hCk1⟩
    have hlin : ∀ m : ℕ, C 0 + (m : ℝ) / (4 * z) ≤ C m := fun m => by
      induction m with
      | zero => simp
      | succ k ihk =>
        have hadv := (hInv_all k).1.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1
        push_cast; rw [add_div]; linarith
    let m_big : ℕ := Nat.ceil (4 * z * (w : ℝ)) + 1
    have hbig : (w : ℝ) < C m_big := by
      have h1 := hlin m_big
      have hC0_nn : 0 ≤ C 0 := by change 0 ≤ T0 * (Nat.floor χ' : ℝ) + 30 / T0; positivity
      have h2 : 4 * z * (w : ℝ) < (m_big : ℝ) := by
        dsimp only [m_big]; push_cast; linarith [Nat.le_ceil (4 * z * (w : ℝ))]
      have h3 : (w : ℝ) < (m_big : ℝ) / (4 * z) := (lt_div_iff₀ (by positivity)).mpr (by linarith)
      linarith
    linarith [(hInv_all m_big).2]
  classical
  let K : ℕ := Nat.find hex_stop
  have hK_not : ¬ fullFit K := Nat.find_spec hex_stop
  have hlt_K_fit : ∀ m < K, fullFit m := fun m hm => by
    by_contra hn; exact Nat.find_min hex_stop hm hn
  have hInv_le_K : ∀ m ≤ K, Inv m ∧ C m ≤ (w : ℝ) := fun m hm => by
    induction m with
    | zero => exact ⟨chunk_inv_zero w hT0_pos hT0_le hz_pos hz_le_T hT3_le hχ_lo hχ_hi hw_le hz_le_q hC0_le_w, hC0_le_w⟩
    | succ k ihk =>
      have hkK : k < K := by omega
      have hih := ihk hkK.le
      have hCk1 : C (k + 1) ≤ (w : ℝ) := hC_step_le_w k hih.1 (hlt_K_fit k hkK)
      exact ⟨chunk_inv_step w hT0_pos hT0_le hz_pos hz_le_T hT3_le hχ_lo hχ_hi hw_le hz_le_q k hih.1 hCk1, hCk1⟩
  -- Bound `K ≤ 4 * w * z`!
  have hK_bound : (K : ℝ) ≤ 4 * (w : ℝ) * z := by
    have hlin : ∀ m ≤ K, C 0 + (m : ℝ) / (4 * z) ≤ C m := fun m hm => by
      induction m with
      | zero => simp
      | succ k ihk =>
        have h1 := ihk (by omega)
        have hadv := (hInv_le_K k (by omega)).1.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1
        push_cast; rw [add_div]; linarith
    have hC0_nn : 0 ≤ C 0 := by change 0 ≤ T0 * (Nat.floor χ' : ℝ) + 30 / T0; positivity
    have h1 := hlin K le_rfl
    have h2 := (hInv_le_K K le_rfl).2
    have h3 : (K : ℝ) / (4 * z) ≤ (w : ℝ) := by linarith
    have h4 := (div_le_iff₀ (by positivity : 0 < 4 * z)).mp h3
    linarith
  -- Check `Y 1 ≤ Y 0` when `1 ≤ K`!
  have hY1_le_Y0 : 1 ≤ K → Y 1 ≤ Y 0 := fun hK1 => by
    have h0 := (hInv_le_K 0 (by omega)).1
    have h1 := (hInv_le_K 1 hK1).1
    have hT0_eq : T 0 = T0 := rfl
    have hTc0 : clampT T0 (T 0) = T 0 := clampT_eq_self (by linarith) (by linarith [h0.1]) (by linarith [h0.2.1])
    have hTc1 : clampT T0 (T 1) = T 1 := clampT_eq_self (by linarith) (by linarith [h1.1]) (by linarith [h1.2.1])
    have hid0 := bentCut_identities_at (clampT_pos hT0_pos (T 0)) (clampT_le (T 0)) hz_pos hz_le_q hTc0
    have hT1_le_T0 : T 1 ≤ T 0 := by rw [hT0_eq]; exact h1.2.1
    have hq1_le_q0 : (B 1).q ≤ (B 0).q := by
      have hT0_le4 : T 0 ≤ 1 / 4 := by linarith [h0.2.1]
      have hT1_le4 : T 1 ≤ 1 / 4 := by linarith [h1.2.1]
      have h := bentCut_wq_lip (by linarith [h1.1] : 0 < T 1) hT1_le_T0 hT0_le4 hz_pos hz_le_q
      have hq0e := (bentCut_fields_eq (clampT_pos hT0_pos (T 0)) (clampT_le (T 0))
        (by linarith [h0.1] : 0 < T 0) hT0_le4 hz_pos hz_le_q hTc0).2.2.2.1
      have hq1e := (bentCut_fields_eq (clampT_pos hT0_pos (T 1)) (clampT_le (T 1))
        (by linarith [h1.1] : 0 < T 1) hT1_le4 hz_pos hz_le_q hTc1).2.2.2.1
      linarith [h.1]
    have hq0_pos : 0 < (B 0).q := bentCut_q_pos (B 0)
    have hq1_pos : 0 < (B 1).q := bentCut_q_pos (B 1)
    have hq0_hi : (B 0).q ≤ (1 / 2 : ℝ) * T0 ^ 2 := by
      have := hid0.2.2.1.2; rw [hT0_eq] at this; exact this
    have hNr0 := h0.2.2.2.2.1; simp only [↓reduceIte] at hNr0
    have hNr1 := h1.2.2.2.2.1; simp only [show (1 : ℕ) ≠ 0 by omega, ↓reduceIte] at hNr1
    have hM0_lt : (M 0 : ℝ) < (31 / 20 : ℝ) / (B 0).q + 1 := by
      have hNr0_lo : (11 / 20 : ℝ) ≤ (N 0 : ℝ) - r 0 := hNr0.1
      have hNr0_hi : (N 0 : ℝ) - r 0 ≤ 31 / 20 := hNr0.2
      have hlt : (M 0 : ℝ) < ((N 0 : ℝ) - r 0) / (B 0).q + 1 :=
        Nat.ceil_lt_add_one (div_nonneg (by linarith only [hNr0_lo]) hq0_pos.le)
      have hdiv : ((N 0 : ℝ) - r 0) / (B 0).q ≤ (31 / 20 : ℝ) / (B 0).q :=
        div_le_div_of_nonneg_right hNr0_hi hq0_pos.le
      linarith only [hlt, hdiv]
    have hM1_ge : (199 / 100 : ℝ) / (B 0).q ≤ (M 1 : ℝ) := by
      have hge : ((N 1 : ℝ) - r 1) / (B 1).q ≤ (M 1 : ℝ) := Nat.le_ceil _
      have hdiv : (199 / 100 : ℝ) / (B 0).q ≤ ((N 1 : ℝ) - r 1) / (B 1).q :=
        div_le_div₀ (by linarith only [hNr1.1]) hNr1.1 hq1_pos hq1_le_q0
      linarith
    have hgap : (4 : ℝ) ≤ (44 / 100 : ℝ) / (B 0).q := by
      rw [le_div_iff₀ hq0_pos]; nlinarith only [hq0_hi, hT0_pos, hT0_le]
    have hN1 : N 1 = N 0 + 2 := rfl
    have hMdiff : (M 0 : ℝ) + 2 ≤ (M 1 : ℝ) := by
      have heq : (199 / 100 : ℝ) / (B 0).q - (31 / 20 : ℝ) / (B 0).q = (44 / 100 : ℝ) / (B 0).q := by ring
      linarith
    have hMdiffN : M 0 + 2 ≤ M 1 := by exact_mod_cast hMdiff
    dsimp only [Y]; rw [hN1]; omega
  exact ⟨K, hK_not, hlt_K_fit, hInv_le_K, hK_bound, hY1_le_Y0, hC0_le51⟩

private theorem chunk_Y_step_bd {T0 z χ' : ℝ} (w : ℕ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 100)
    (hz_pos : 0 < z) (hT3_le : T0 ^ 3 ≤ z / 20) (hz_le_q : z ≤ 1 / 4)
    (K : ℕ)
    (hInv_le_K : ∀ m ≤ K, chInv χ' z T0 hT0_pos hz_pos hz_le_q m ∧ chC χ' z T0 hT0_pos hz_pos hz_le_q m ≤ (w : ℝ)) :
    ∀ m : ℕ, 1 ≤ m → m < K →
      |(chY χ' z T0 hT0_pos hz_pos hz_le_q (m + 1) : ℝ) - (chY χ' z T0 hT0_pos hz_pos hz_le_q m : ℝ)| ≤
        100 * (1 + z / T0 ^ 2 + T0 / z) := by
  let st : ℕ → ℝ × ℝ × ℕ := chainState χ' z T0 hT0_pos hz_pos hz_le_q
  let C : ℕ → ℝ := fun m => (st m).1
  let T : ℕ → ℝ := fun m => (st m).2.1
  let N : ℕ → ℕ := fun m => (st m).2.2
  let B : (m : ℕ) → BentCutParams (clampT T0 (T m)) z := fun m =>
    mkBentCutParams (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q
  let r : ℕ → ℝ := fun m => (χ' + z * C m - (B m).w) / (B m).d
  let M : ℕ → ℕ := fun m => Nat.ceil (((N m : ℝ) - r m) / (B m).q)
  let Y : ℕ → ℕ := fun m => N m - M m
  let s : ℕ → ℝ := fun m => C m - clampT T0 (T m) * (Y m : ℝ)
  let P_full : ℕ → ℕ := fun m => Nat.floor ((M m : ℝ) * (B m).Z)
  let η : ℕ → ℝ := fun m => (χ' - (Y m : ℝ)) + z * s m - (M m : ℝ) * (B m).a * (B m).d - (B m).w
  intro m hm1 hmK
  have hm := (hInv_le_K m hmK.le).1
  have hm1' := (hInv_le_K (m + 1) (by omega)).1
  have hTc_m : clampT T0 (T m) = T m := clampT_eq_self (by linarith) (by linarith [hm.1]) (by linarith [hm.2.1])
  have hTc_m1 : clampT T0 (T (m + 1)) = T (m + 1) :=
    clampT_eq_self (by linarith) (by linarith [hm1'.1]) (by linarith [hm1'.2.1])
  have hidm := bentCut_identities_at (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q hTc_m
  have hidm1 := bentCut_identities_at (clampT_pos hT0_pos (T (m + 1))) (clampT_le (T (m + 1))) hz_pos hz_le_q hTc_m1
  have hq_lo_m1 : (1 / 3 : ℝ) * T0 ^ 2 ≤ (B (m + 1)).q := by nlinarith only [hidm1.2.2.1.1, hm1'.1, hT0_pos]
  have hq_lo_m : (1 / 3 : ℝ) * T0 ^ 2 ≤ (B m).q := by nlinarith only [hidm.2.2.1.1, hm.1, hT0_pos]
  have hqm_pos : 0 < (B m).q := bentCut_q_pos (B m)
  have hqm1_pos : 0 < (B (m + 1)).q := bentCut_q_pos (B (m + 1))
  have hT_sub : T m - T (m + 1) = (B m).κ := by
    change T m - (B m).T' = (B m).κ; rw [hidm.2.2.2.2.2.1]; ring
  have hκ_hi : (B m).κ ≤ (1 / 2 : ℝ) * T0 ^ 4 / z := by
    rw [hidm.2.2.2.2.1.2.1]
    have hq_hi : (B m).q ≤ (1 / 2 : ℝ) * T0 ^ 2 := by nlinarith only [hidm.2.2.1.2, hm.1, hm.2.1, hT0_pos]
    exact div_le_div_of_nonneg_right (by nlinarith only [hqm_pos, hq_hi, hidm.2.2.2.1.2.1, hT0_pos]) hz_pos.le
  have hq_diff : 0 ≤ (B m).q - (B (m + 1)).q ∧ (B m).q - (B (m + 1)).q ≤ T0 * (B m).κ := by
    have hκ_nn : 0 ≤ (B m).κ := bentCut_κ_nonneg (B m)
    have hTm_le4 : T m ≤ 1 / 4 := by linarith [hm.2.1]
    have hTm1_le4 : T (m + 1) ≤ 1 / 4 := by linarith [hm1'.2.1]
    have hlip := bentCut_wq_lip (by linarith [hm1'.1] : 0 < T (m + 1)) (by linarith : T (m + 1) ≤ T m)
      hTm_le4 hz_pos hz_le_q
    have hqm_e := (bentCut_fields_eq (clampT_pos hT0_pos (T m)) (clampT_le (T m))
      (by linarith [hm.1] : 0 < T m) hTm_le4 hz_pos hz_le_q hTc_m).2.2.2.1
    have hqm1_e := (bentCut_fields_eq (clampT_pos hT0_pos (T (m + 1))) (clampT_le (T (m + 1)))
      (by linarith [hm1'.1] : 0 < T (m + 1)) hTm1_le4 hz_pos hz_le_q hTc_m1).2.2.2.1
    rw [hqm_e, hqm1_e]
    exact ⟨hlip.1, hlip.2.1.trans (by rw [hT_sub]; exact mul_le_mul_of_nonneg_right hm.2.1 hκ_nn)⟩
  have hinvq_diff : 1 / (B (m + 1)).q - 1 / (B m).q ≤ 5 * (T0 / z) := by
    have heq : 1 / (B (m + 1)).q - 1 / (B m).q = ((B m).q - (B (m + 1)).q) / ((B m).q * (B (m + 1)).q) := by
      field_simp [hqm_pos.ne', hqm1_pos.ne']
    rw [heq]
    have hnum : (B m).q - (B (m + 1)).q ≤ (1 / 2 : ℝ) * T0 ^ 5 / z := by
      calc (B m).q - (B (m + 1)).q ≤ T0 * (B m).κ := hq_diff.2
        _ ≤ T0 * ((1 / 2 : ℝ) * T0 ^ 4 / z) := mul_le_mul_of_nonneg_left hκ_hi hT0_pos.le
        _ = (1 / 2 : ℝ) * T0 ^ 5 / z := by ring
    have hden : (1 / 9 : ℝ) * T0 ^ 4 ≤ (B m).q * (B (m + 1)).q := by nlinarith only [hq_lo_m, hq_lo_m1, hT0_pos]
    calc ((B m).q - (B (m + 1)).q) / ((B m).q * (B (m + 1)).q)
        ≤ ((1 / 2 : ℝ) * T0 ^ 5 / z) / ((1 / 9 : ℝ) * T0 ^ 4) :=
          div_le_div₀ (by positivity) hnum (by positivity) hden
      _ = (9 / 2 : ℝ) * (T0 / z) := by field_simp [hT0_pos.ne', hz_pos.ne']
      _ ≤ 5 * (T0 / z) := by
          have : 0 ≤ T0 / z := by positivity
          linarith
  -- Bound `|(N(m+1) - r(m+1)) - (N m - r m)| ≤ 2 * (T0^2 + 2*z + T0^4/z)` via `r (j+1) - N j`!
  have hε_bd : ∀ j : ℕ, j < K → |r (j + 1) - (N j : ℝ)| ≤ 2 * T0 ^ 2 + 2 * z + 2 * T0 ^ 4 / z := by
    intro j hjK
    have hj := (hInv_le_K j hjK.le).1
    have hj1 := (hInv_le_K (j + 1) (by omega)).1
    have hTcj : clampT T0 (T j) = T j := clampT_eq_self (by linarith) (by linarith [hj.1]) (by linarith [hj.2.1])
    have hTcj1 : clampT T0 (T (j + 1)) = T (j + 1) :=
      clampT_eq_self (by linarith) (by linarith [hj1.1]) (by linarith [hj1.2.1])
    have hidj := bentCut_identities_at (clampT_pos hT0_pos (T j)) (clampT_le (T j)) hz_pos hz_le_q hTcj
    have hT'_posj : 0 < (B j).T' := by change 0 < T (j + 1); linarith [hj1.1]
    have hrn := bentCut_r_next_identity (χ := χ') (C := C j) (clampT_pos hT0_pos (T j)) (clampT_le (T j))
      hz_pos hz_le_q (N j) (M j) (P_full j) hj.2.2.2.2.2.2.2.2.1 hT'_posj
    have hT1_eqj : T (j + 1) = (B j).T' := rfl
    have hT'_le4j : (B j).T' ≤ 1 / 4 := by rw [← hT1_eqj]; linarith [hj1.2.1]
    have hr_eqj : r (j + 1) = (N j : ℝ) +
        (η j - z * ((M j : ℝ) * (B j).Z - (P_full j : ℝ)) + z * (B j).c0 + ((B j).w - (B (j + 1)).w)) /
          (B (j + 1)).d := by
      have hfe := bentCut_fields_eq (clampT_pos hT0_pos (T (j + 1))) (clampT_le (T (j + 1)))
        hT'_posj hT'_le4j hz_pos hz_le_q (by rw [hTcj1, hT1_eqj])
      dsimp only [r]; rw [hfe.2.2.2.2.2.1, hfe.2.2.2.2.1]; exact hrn
    rw [hr_eqj, add_sub_cancel_left, abs_div]
    have hd1j : 1 ≤ (B (j + 1)).d :=
      (bentCutParams_identities (clampT_pos hT0_pos (T (j + 1))) (clampT_le (T (j + 1))) hz_pos hz_le_q).2.2.2.1.1
    rw [abs_of_pos (bentCut_d_pos (B (j + 1)))]
    refine (div_le_self (abs_nonneg _) hd1j).trans ?_
    have hκ_j_hi : (B j).κ ≤ (1 / 2 : ℝ) * T0 ^ 4 / z := by
      rw [hidj.2.2.2.2.1.2.1]
      have hqj : (B j).q ≤ (1 / 2 : ℝ) * T0 ^ 2 := by nlinarith only [hidj.2.2.1.2, hj.1, hj.2.1, hT0_pos]
      exact div_le_div_of_nonneg_right (by nlinarith only [bentCut_q_pos (B j), hqj, hidj.2.2.2.1.2.1, hT0_pos]) hz_pos.le
    have hκ_j_nn : 0 ≤ (B j).κ := bentCut_κ_nonneg (B j)
    have hα_nnj : 0 ≤ (M j : ℝ) * (B j).Z - (P_full j : ℝ) := by
      dsimp only [P_full]
      linarith [Nat.floor_le (mul_nonneg (Nat.cast_nonneg (M j)) (bentCut_Z_pos (B j)).le)]
    have hα_le1j : (M j : ℝ) * (B j).Z - (P_full j : ℝ) ≤ 1 := by
      dsimp only [P_full]; linarith [Nat.lt_floor_add_one ((M j : ℝ) * (B j).Z)]
    have hηj_hi : η j ≤ T0 ^ 2 := by
      have hqj : (B j).q ≤ (1 / 2 : ℝ) * T0 ^ 2 := by nlinarith only [hidj.2.2.1.2, hj.1, hj.2.1, hT0_pos]
      nlinarith only [hj.2.2.2.2.2.2.2.2.2.2.2.2.1, hqj, hidj.2.2.2.1.2.1, hidj.2.2.2.1.1, hT0_pos]
    have hc0j_le : (B j).c0 ≤ 2 * T0 := by
      rw [hidj.2.2.2.2.2.2.1]
      have hκs : (B j).κ ≤ (1 / 40 : ℝ) * T0 := by
        calc (B j).κ ≤ (1 / 2 : ℝ) * T0 ^ 4 / z := hκ_j_hi
          _ ≤ ((1 / 2 : ℝ) * T0 ^ 4) / (20 * T0 ^ 3) := div_le_div_of_nonneg_left (by positivity) (by positivity) (by linarith)
          _ = (1 / 40 : ℝ) * T0 := by field_simp [hT0_pos.ne']; ring
      nlinarith only [hidj.1.2.1, hj.1, hj.2.1, hκs, hT0_pos, hT0_le]
    have hw_lipj : |(B j).w - (B (j + 1)).w| ≤ 2 * (B j).κ := by
      have hsub : T j - T (j + 1) = (B j).κ := by
        change T j - (B j).T' = (B j).κ; rw [hidj.2.2.2.2.2.1]; ring
      have hTj_le4 : T j ≤ 1 / 4 := by linarith [hj.2.1]
      have hTj1_le4 : T (j + 1) ≤ 1 / 4 := by linarith [hj1.2.1]
      have h := bentCut_wq_lip (by linarith [hj1.1] : 0 < T (j + 1)) (by linarith : T (j + 1) ≤ T j)
        hTj_le4 hz_pos hz_le_q
      have hw1 := (bentCut_fields_eq (clampT_pos hT0_pos (T j)) (clampT_le (T j))
        (by linarith [hj.1] : 0 < T j) hTj_le4 hz_pos hz_le_q hTcj).2.2.2.2.2.1
      have hw2 := (bentCut_fields_eq (clampT_pos hT0_pos (T (j + 1))) (clampT_le (T (j + 1)))
        (by linarith [hj1.1] : 0 < T (j + 1)) hTj1_le4 hz_pos hz_le_q hTcj1).2.2.2.2.2.1
      rw [hw1, hw2]; have h2 := h.2.2; linarith only [h2, hsub]
    have h1 : |η j| ≤ T0 ^ 2 := by rw [abs_of_nonneg hj.2.2.2.2.2.2.2.2.2.2.2.1]; exact hηj_hi
    have h2 : |z * ((M j : ℝ) * (B j).Z - (P_full j : ℝ))| ≤ z := by
      rw [abs_of_nonneg (mul_nonneg hz_pos.le hα_nnj)]; nlinarith only [hz_pos, hα_le1j]
    have h3 : |z * (B j).c0| ≤ z := by
      have hc0_nn : 0 ≤ (B j).c0 := by
        rw [hidj.2.2.2.2.2.2.1]; linarith only [hj.1, hT0_pos, hidj.1.1, hκ_j_nn]
      rw [abs_of_nonneg (mul_nonneg hz_pos.le hc0_nn)]; nlinarith only [hz_pos, hc0j_le, hT0_pos, hT0_le]
    have htri1 := abs_add_le (η j - z * ((M j : ℝ) * (B j).Z - (P_full j : ℝ)) + z * (B j).c0)
      ((B j).w - (B (j + 1)).w)
    have htri2 := abs_add_le (η j - z * ((M j : ℝ) * (B j).Z - (P_full j : ℝ))) (z * (B j).c0)
    have htri3 := abs_sub (η j) (z * ((M j : ℝ) * (B j).Z - (P_full j : ℝ)))
    have h2κ : 2 * ((1 / 2 : ℝ) * T0 ^ 4 / z) ≤ 2 * T0 ^ 4 / z := by
      have heq1 : 2 * ((1 / 2 : ℝ) * T0 ^ 4 / z) = T0 ^ 4 / z := by ring
      have heq2 : 2 * T0 ^ 4 / z = 2 * (T0 ^ 4 / z) := by ring
      have hnn : 0 ≤ T0 ^ 4 / z := by positivity
      linarith only [heq1, heq2, hnn]
    have hT02_nn : 0 ≤ T0 ^ 2 := sq_nonneg T0
    linarith only [h1, h2, h3, hw_lipj, hκ_j_hi, h2κ, htri1, htri2, htri3, hT02_nn]
  have hε_prev := hε_bd (m - 1) (by omega)
  have hε_cur := hε_bd m hmK
  have hm_eq : m - 1 + 1 = m := by omega
  rw [hm_eq] at hε_prev
  have hNm_eq : (N m : ℝ) = (N (m - 1) : ℝ) + 2 := by
    have h1 : N m = N (m - 1) + 2 := by
      have : N (m - 1 + 1) = N (m - 1) + 2 := rfl
      rw [← hm_eq]; exact this
    exact_mod_cast h1
  have hNm1_eq : (N (m + 1) : ℝ) = (N m : ℝ) + 2 := by
    have : N (m + 1) = N m + 2 := rfl
    exact_mod_cast this
  have hNr_diff : |((N (m + 1) : ℝ) - r (m + 1)) - ((N m : ℝ) - r m)| ≤
      4 * T0 ^ 2 + 4 * z + 4 * T0 ^ 4 / z := by
    have heq : ((N (m + 1) : ℝ) - r (m + 1)) - ((N m : ℝ) - r m) =
        (r m - (N (m - 1) : ℝ)) - (r (m + 1) - (N m : ℝ)) := by linarith
    have hsum : (2 * T0 ^ 2 + 2 * z + 2 * T0 ^ 4 / z) + (2 * T0 ^ 2 + 2 * z + 2 * T0 ^ 4 / z) =
        4 * T0 ^ 2 + 4 * z + 4 * T0 ^ 4 / z := by ring
    rw [heq]; exact (abs_sub _ _).trans (by linarith only [hε_prev, hε_cur, hsum])
  have hYm_cast : (Y m : ℝ) = (N m : ℝ) - (M m : ℝ) := by
    dsimp only [Y]; exact Nat.cast_sub hm.2.2.2.2.2.2.2.2.1
  have hYm1_cast : (Y (m + 1) : ℝ) = (N (m + 1) : ℝ) - (M (m + 1) : ℝ) := by
    dsimp only [Y]; exact Nat.cast_sub hm1'.2.2.2.2.2.2.2.2.1
  have hM_diff : |(M (m + 1) : ℝ) - (M m : ℝ)| ≤
      1 + |((N (m + 1) : ℝ) - r (m + 1)) / (B (m + 1)).q - ((N m : ℝ) - r m) / (B m).q| := by
    have hNr_m := hm.2.2.2.2.1; simp only [show m ≠ 0 by omega, ↓reduceIte] at hNr_m
    have hNr_m1 := hm1'.2.2.2.2.1; simp only [show m + 1 ≠ 0 by omega, ↓reduceIte] at hNr_m1
    have h1 : ((N m : ℝ) - r m) / (B m).q ≤ (M m : ℝ) := Nat.le_ceil _
    have h2 : (M m : ℝ) < ((N m : ℝ) - r m) / (B m).q + 1 := Nat.ceil_lt_add_one (div_nonneg (by linarith [hNr_m.1]) hqm_pos.le)
    have h3 : ((N (m + 1) : ℝ) - r (m + 1)) / (B (m + 1)).q ≤ (M (m + 1) : ℝ) := Nat.le_ceil _
    have h4 : (M (m + 1) : ℝ) < ((N (m + 1) : ℝ) - r (m + 1)) / (B (m + 1)).q + 1 :=
      Nat.ceil_lt_add_one (div_nonneg (by linarith [hNr_m1.1]) hqm1_pos.le)
    rw [abs_le]
    rcases abs_le.mp (le_refl |((N (m + 1) : ℝ) - r (m + 1)) / (B (m + 1)).q - ((N m : ℝ) - r m) / (B m).q|) with ⟨ha, hb⟩
    exact ⟨by linarith, by linarith⟩
  have hdiv_diff : |((N (m + 1) : ℝ) - r (m + 1)) / (B (m + 1)).q - ((N m : ℝ) - r m) / (B m).q| ≤
      12 * (1 + z / T0 ^ 2 + T0 ^ 2 / z) + 15 * (T0 / z) := by
    have hsplit : ((N (m + 1) : ℝ) - r (m + 1)) / (B (m + 1)).q - ((N m : ℝ) - r m) / (B m).q =
        (((N (m + 1) : ℝ) - r (m + 1)) - ((N m : ℝ) - r m)) / (B (m + 1)).q +
        ((N m : ℝ) - r m) * (1 / (B (m + 1)).q - 1 / (B m).q) := by
      field_simp [hqm_pos.ne', hqm1_pos.ne']; ring
    rw [hsplit]
    refine (abs_add_le _ _).trans (add_le_add ?_ ?_)
    · rw [abs_div, abs_of_pos hqm1_pos]
      calc |((N (m + 1) : ℝ) - r (m + 1)) - ((N m : ℝ) - r m)| / (B (m + 1)).q
          ≤ (4 * T0 ^ 2 + 4 * z + 4 * T0 ^ 4 / z) / ((1 / 3 : ℝ) * T0 ^ 2) :=
            div_le_div₀ (by positivity) hNr_diff (by positivity) hq_lo_m1
        _ = 12 * (1 + z / T0 ^ 2 + T0 ^ 2 / z) := by field_simp [hT0_pos.ne', hz_pos.ne']; ring
    · have hNr_m := hm.2.2.2.2.1; simp only [show m ≠ 0 by omega, ↓reduceIte] at hNr_m
      have hinv_nn : 0 ≤ 1 / (B (m + 1)).q - 1 / (B m).q := by
        have heq : 1 / (B (m + 1)).q - 1 / (B m).q = ((B m).q - (B (m + 1)).q) / ((B m).q * (B (m + 1)).q) := by
          field_simp [hqm_pos.ne', hqm1_pos.ne']
        rw [heq]; exact div_nonneg hq_diff.1 (by positivity)
      rw [abs_mul, abs_of_nonneg (by linarith [hNr_m.1]), abs_of_nonneg hinv_nn]
      nlinarith
  have hY_diff : |(Y (m + 1) : ℝ) - (Y m : ℝ)| ≤ 2 + |(M (m + 1) : ℝ) - (M m : ℝ)| := by
    rw [hYm1_cast, hYm_cast, hNm1_eq]
    have heq : (N m : ℝ) + 2 - (M (m + 1) : ℝ) - ((N m : ℝ) - (M m : ℝ)) =
        2 - ((M (m + 1) : ℝ) - (M m : ℝ)) := by ring
    rw [heq]
    exact (abs_sub _ _).trans (by norm_num)
  have hT2_le_T : T0 ^ 2 / z ≤ T0 / z :=
    div_le_div_of_nonneg_right (by nlinarith) hz_pos.le
  have hnn1 : 0 ≤ z / T0 ^ 2 := by positivity
  have hnn2 : 0 ≤ T0 / z := by positivity
  linarith

/-- **Trapezoid Chunk Packer (`packTrapezoidChunk`)**:
Packs `rightTrapezoid χ' z w` for any `T0 ∈ (0, 1/100]`, `z ∈ (0, 16 T0^2]` with `T0^3 ≤ z / 20`,
`χ' ∈ [20/T0^2, 20/T0^2 + 1]`, integer width `w ≤ 1 / (200 * T0^3)`, and any `WallOracle T0 E_wall`,
with total wasted area `≤ 50000 * (w * T0 + w * z / T0 + 1 / T0 + E_wall)`! -/
private abbrev chPTerm (χ' z T0 : ℝ) (w : ℕ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (K : ℕ) : ℕ :=
  min (chPFull χ' z T0 hT0_pos hz_pos hz_le_q K)
    (Nat.floor ((w : ℝ) - 30 / T0 - chS χ' z T0 hT0_pos hz_pos hz_le_q K - (chB χ' z T0 hT0_pos hz_pos hz_le_q K).c0))

private abbrev chJs (χ' z T0 : ℝ) (w : ℕ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (K : ℕ) : ℕ :=
  Nat.floor (((chPTerm χ' z T0 w hT0_pos hz_pos hz_le_q K : ℝ) - 1) / (chB χ' z T0 hT0_pos hz_pos hz_le_q K).Z)

private abbrev chChi (χ' z T0 : ℝ) (w : ℕ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (K : ℕ) : ℝ :=
  chS χ' z T0 hT0_pos hz_pos hz_le_q K +
    (chPTerm χ' z T0 w hT0_pos hz_pos hz_le_q K : ℝ) * (chB χ' z T0 hT0_pos hz_pos hz_le_q K).lam +
    chT χ' z T0 hT0_pos hz_pos hz_le_q K * (chY χ' z T0 hT0_pos hz_pos hz_le_q K : ℝ)

private abbrev chClo (χ' z T0 : ℝ) (w : ℕ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (K : ℕ) : ℝ :=
  chS χ' z T0 hT0_pos hz_pos hz_le_q K +
    (chPTerm χ' z T0 w hT0_pos hz_pos hz_le_q K : ℝ) +
    (chB χ' z T0 hT0_pos hz_pos hz_le_q K).c0 +
    (chB χ' z T0 hT0_pos hz_pos hz_le_q K).T' * (chY χ' z T0 hT0_pos hz_pos hz_le_q K : ℝ)

private abbrev chYTopR (χ' z T0 : ℝ) (w : ℕ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (K : ℕ) : ℝ :=
  (χ' + z * chChi χ' z T0 w hT0_pos hz_pos hz_le_q K) / (1 + z * chT χ' z T0 hT0_pos hz_pos hz_le_q K)

private abbrev chHR (χ' z T0 : ℝ) (w : ℕ) (hT0_pos : 0 < T0) (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4) (K : ℕ) : ℕ :=
  Nat.floor (chYTopR χ' z T0 w hT0_pos hz_pos hz_le_q K)

private theorem chunk_term_setup {T0 z χ' : ℝ} (w : ℕ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 100)
    (hz_pos : 0 < z) (hz_le_T : z ≤ 16 * T0 ^ 2) (hT3_le : T0 ^ 3 ≤ z / 20)
    (hχ_lo : 20 / T0 ^ 2 ≤ χ') (hχ_hi : χ' ≤ 20 / T0 ^ 2 + 1)
    (hw_le : (w : ℝ) ≤ 1 / (200 * T0 ^ 3)) (hz_le_q : z ≤ 1 / 4)
    (hχ_nn : 0 ≤ χ') (hw_small : 200 / T0 < (w : ℝ))
    (K : ℕ)
    (hK_not : ¬ chFullFit χ' z T0 w hT0_pos hz_pos hz_le_q K)
    (hlt_K_fit : ∀ m < K, chFullFit χ' z T0 w hT0_pos hz_pos hz_le_q m)
    (hInv_le_K : ∀ m ≤ K, chInv χ' z T0 hT0_pos hz_pos hz_le_q m ∧ chC χ' z T0 hT0_pos hz_pos hz_le_q m ≤ (w : ℝ))
    (hC0_le51 : chC χ' z T0 hT0_pos hz_pos hz_le_q 0 ≤ 51 / T0) :
    let B := chB χ' z T0 hT0_pos hz_pos hz_le_q
    let T := chT χ' z T0 hT0_pos hz_pos hz_le_q
    let C := chC χ' z T0 hT0_pos hz_pos hz_le_q
    let M := chM χ' z T0 hT0_pos hz_pos hz_le_q
    let Y := chY χ' z T0 hT0_pos hz_pos hz_le_q
    let s := chS χ' z T0 hT0_pos hz_pos hz_le_q
    let P_term := chPTerm χ' z T0 w hT0_pos hz_pos hz_le_q K
    let J_s := chJs χ' z T0 w hT0_pos hz_pos hz_le_q K
    let C_hi := chChi χ' z T0 w hT0_pos hz_pos hz_le_q K
    let H_R := chHR χ' z T0 w hT0_pos hz_pos hz_le_q K
    (B K).κ ≤ (1 / 40 : ℝ) * T0 ∧ (B K).c0 ≤ 2 * T0 ∧ 0 ≤ (B K).c0 ∧
    1 ≤ P_term ∧ (P_term : ℝ) ≤ (M K : ℝ) * (B K).Z ∧
    (P_term : ℝ) ≤ (w : ℝ) - 30 / T0 - s K - (B K).c0 ∧
    (w : ℝ) - 41 / T0 ≤ s K + (P_term : ℝ) + (B K).c0 ∧
    0 < T K ∧ (1 / 2 : ℝ) * T0 ≤ (B K).T' ∧ (B K).T' ≤ T0 ∧
    J_s < M K ∧ Y K + J_s ≤ H_R ∧ z * (w : ℝ) ≤ 1 / T0 ^ 2 ∧
    C_hi ≤ (w : ℝ) ∧ 30 / T0 ≤ C 0 ∧ 25 / T0 ≤ 30 / T0 ∧
    0 ≤ s K ∧ 0 ≤ C_hi ∧ (H_R : ℝ) ≤ 25 / T0 ^ 2 ∧ Y 0 ≤ Nat.floor χ' := by
  let st : ℕ → ℝ × ℝ × ℕ := chainState χ' z T0 hT0_pos hz_pos hz_le_q
  let C : ℕ → ℝ := fun m => (st m).1
  let T : ℕ → ℝ := fun m => (st m).2.1
  let N : ℕ → ℕ := fun m => (st m).2.2
  let B : (m : ℕ) → BentCutParams (clampT T0 (T m)) z := fun m =>
    mkBentCutParams (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q
  let r : ℕ → ℝ := fun m => (χ' + z * C m - (B m).w) / (B m).d
  let M : ℕ → ℕ := fun m => Nat.ceil (((N m : ℝ) - r m) / (B m).q)
  let Y : ℕ → ℕ := fun m => N m - M m
  let s : ℕ → ℝ := fun m => C m - clampT T0 (T m) * (Y m : ℝ)
  let P_full : ℕ → ℕ := fun m => Nat.floor ((M m : ℝ) * (B m).Z)
  let η : ℕ → ℝ := fun m => (χ' - (Y m : ℝ)) + z * s m - (M m : ℝ) * (B m).a * (B m).d - (B m).w
  have hInvK := (hInv_le_K K le_rfl).1
  have hTcK : clampT T0 (T K) = T K :=
    clampT_eq_self (by linarith) (by linarith [hInvK.1]) (by linarith [hInvK.2.1])
  have hidK := bentCut_identities_at (clampT_pos hT0_pos (T K)) (clampT_le (T K)) hz_pos hz_le_q hTcK
  have hsK_def : s K = C K - T K * (Y K : ℝ) := by
    dsimp only [s]; exact congrArg (fun x => C K - x * (Y K : ℝ)) hTcK
  have hsK_margin : s K ≤ (w : ℝ) - 33 / T0 := by
    by_cases hK0 : K = 0
    · subst hK0
      have hY0_nn : (0 : ℝ) ≤ (Y 0 : ℝ) := Nat.cast_nonneg _
      have hs0_le : s 0 ≤ C 0 := by dsimp only [s]; nlinarith only [clampT_pos hT0_pos (T 0), hY0_nn]
      have h84 : 51 / T0 + 33 / T0 ≤ 200 / T0 := by
        have : 51 / T0 + 33 / T0 = 84 / T0 := by ring
        rw [this]; exact div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
      linarith only [hs0_le, hC0_le51, h84, hw_small]
    · have hKm1 : K - 1 < K := by omega
      have hfit_prev : s (K - 1) + (P_full (K - 1) : ℝ) + (B (K - 1)).c0 ≤ (w : ℝ) - 40 / T0 :=
        hlt_K_fit (K - 1) hKm1
      have hInv_prev := (hInv_le_K (K - 1) hKm1.le).1
      have hK_eq : K - 1 + 1 = K := by omega
      have hTK_eq : T K = (B (K - 1)).T' := by
        have : T (K - 1 + 1) = (B (K - 1)).T' := rfl
        rw [← hK_eq]; exact this
      have hCK_eq : C K = s (K - 1) + (P_full (K - 1) : ℝ) + (B (K - 1)).c0 + T K * (Y (K - 1) : ℝ) := by
        have h1 : C (K - 1 + 1) = s (K - 1) + (P_full (K - 1) : ℝ) + (B (K - 1)).c0 + (B (K - 1)).T' * (Y (K - 1) : ℝ) := rfl
        calc C K = C (K - 1 + 1) := by rw [hK_eq]
          _ = s (K - 1) + (P_full (K - 1) : ℝ) + (B (K - 1)).c0 + (B (K - 1)).T' * (Y (K - 1) : ℝ) := h1
          _ = s (K - 1) + (P_full (K - 1) : ℝ) + (B (K - 1)).c0 + T K * (Y (K - 1) : ℝ) := by rw [hTK_eq]
      have hsK_eq : s K = (s (K - 1) + (P_full (K - 1) : ℝ) + (B (K - 1)).c0) +
          T K * ((Y (K - 1) : ℝ) - (Y K : ℝ)) := by
        rw [hsK_def, hCK_eq]; ring
      -- Bound `Y (K - 1) - Y K ≤ 7 / T0^2`!
      have hYdiff_le : (Y (K - 1) : ℝ) - (Y K : ℝ) ≤ 7 / T0 ^ 2 := by
        have h1 : (Y (K - 1) : ℝ) = (N (K - 1) : ℝ) - (M (K - 1) : ℝ) := by
          dsimp only [Y]; exact Nat.cast_sub hInv_prev.2.2.2.2.2.2.2.2.1
        have h2 : (Y K : ℝ) = (N K : ℝ) - (M K : ℝ) := by
          dsimp only [Y]; exact Nat.cast_sub hInvK.2.2.2.2.2.2.2.2.1
        have hNK_eq : (N K : ℝ) = (N (K - 1) : ℝ) + 2 := by
          have hN' : N K = N (K - 1) + 2 := by
            have : N (K - 1 + 1) = N (K - 1) + 2 := rfl
            rw [← hK_eq]; exact this
          exact_mod_cast hN'
        have hMK_le : (M K : ℝ) ≤ 7 / T0 ^ 2 := by
          have hqK_lo : (1 / 3 : ℝ) * T0 ^ 2 ≤ (B K).q := by nlinarith only [hidK.2.2.1.1, hInvK.1, hT0_pos]
          have hqK_pos : 0 < (B K).q := bentCut_q_pos (B K)
          have hNrK := hInvK.2.2.2.2.1; simp only [hK0, ↓reduceIte] at hNrK
          have hNrK_lo : (199 / 100 : ℝ) ≤ (N K : ℝ) - r K := hNrK.1
          have hNrK_hi : (N K : ℝ) - r K ≤ 201 / 100 := hNrK.2
          have hlt : (M K : ℝ) < ((N K : ℝ) - r K) / (B K).q + 1 :=
            Nat.ceil_lt_add_one (div_nonneg (by linarith only [hNrK_lo]) hqK_pos.le)
          have hdiv : ((N K : ℝ) - r K) / (B K).q ≤ (201 / 100 : ℝ) / ((1 / 3 : ℝ) * T0 ^ 2) :=
            div_le_div₀ (by positivity) hNrK_hi (by positivity) hqK_lo
          have h2' : (201 / 100 : ℝ) / ((1 / 3 : ℝ) * T0 ^ 2) = (603 / 100 : ℝ) / T0 ^ 2 := by
            field_simp [hT0_pos.ne']; ring
          have h3' : (1 : ℝ) ≤ (1 / 10 : ℝ) / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
          have h4' : (603 / 100 : ℝ) / T0 ^ 2 + (1 / 10 : ℝ) / T0 ^ 2 ≤ 7 / T0 ^ 2 := by
            rw [← add_div]; exact div_le_div_of_nonneg_right (by norm_num) (by positivity)
          linarith only [hlt, hdiv, h2', h3', h4']
        have hMprev_nn : (0 : ℝ) ≤ (M (K - 1) : ℝ) := Nat.cast_nonneg _
        linarith only [h1, h2, hNK_eq, hMK_le, hMprev_nn]
      have hTK_mul : T K * ((Y (K - 1) : ℝ) - (Y K : ℝ)) ≤ 7 / T0 := by
        have hTK_nn : 0 ≤ T K := by linarith only [hInvK.1, hT0_pos]
        have h1 : T K * ((Y (K - 1) : ℝ) - (Y K : ℝ)) ≤ T K * (7 / T0 ^ 2) :=
          mul_le_mul_of_nonneg_left hYdiff_le hTK_nn
        have h2 : T K * (7 / T0 ^ 2) ≤ T0 * (7 / T0 ^ 2) :=
          mul_le_mul_of_nonneg_right hInvK.2.1 (by positivity)
        have h3 : T0 * (7 / T0 ^ 2) = 7 / T0 := by field_simp [hT0_pos.ne']
        linarith only [h1, h2, h3]
      have h40_7 : (w : ℝ) - 40 / T0 + 7 / T0 = (w : ℝ) - 33 / T0 := by ring
      linarith only [hsK_eq, hfit_prev, hTK_mul, h40_7]
  -- Partial terminal block parameter `P_term := min (P_full K) (Nat.floor (w - 30 / T0 - s K - (B K).c0))`!
  let P_avail : ℕ := Nat.floor ((w : ℝ) - 30 / T0 - s K - (B K).c0)
  let P_term : ℕ := min (P_full K) P_avail
  have hκK_hi : (B K).κ ≤ (1 / 40 : ℝ) * T0 := by
    rw [hidK.2.2.2.2.1.2.1]
    have hqK : (B K).q ≤ (1 / 2 : ℝ) * T0 ^ 2 := by nlinarith only [hidK.2.2.1.2, hInvK.1, hInvK.2.1, hT0_pos]
    have hqK_pos : 0 < (B K).q := bentCut_q_pos (B K)
    calc (B K).q ^ 2 * (B K).d / z ≤ ((1 / 2 : ℝ) * T0 ^ 4) / (20 * T0 ^ 3) :=
          div_le_div₀ (by positivity) (by nlinarith only [hqK_pos, hqK, hidK.2.2.2.1.2.1, hT0_pos]) (by positivity) (by linarith only [hT3_le])
      _ = (1 / 40 : ℝ) * T0 := by field_simp [hT0_pos.ne']; ring
  have hc0K_le : (B K).c0 ≤ 2 * T0 := by
    rw [hidK.2.2.2.2.2.2.1]; nlinarith only [hidK.1.2.1, hInvK.1, hInvK.2.1, hκK_hi, hT0_pos, hT0_le]
  have hc0K_nn : 0 ≤ (B K).c0 := by
    rw [hidK.2.2.2.2.2.2.1]
    have hκ_nn : 0 ≤ (B K).κ := bentCut_κ_nonneg (B K)
    linarith only [hidK.1.1, hInvK.1, hT0_pos, hκ_nn]
  have hPavail_ge1 : 1 ≤ P_avail := by
    have h1 : ((1 : ℕ) : ℝ) ≤ (w : ℝ) - 30 / T0 - s K - (B K).c0 := by
      push_cast
      have h2 : (1 : ℝ) + 2 * T0 ≤ 3 / T0 := by
        have : (2 : ℝ) ≤ 3 / T0 := by rw [le_div_iff₀ hT0_pos]; nlinarith only [hT0_pos, hT0_le]
        linarith only [this, hT0_le]
      have h33 : 33 / T0 - 30 / T0 = 3 / T0 := by ring
      linarith only [hsK_margin, hc0K_le, h2, h33]
    exact Nat.le_floor h1
  have hPterm_ge1 : 1 ≤ P_term := le_min hInvK.2.2.2.2.2.2.2.2.2.2.2.2.2.1 hPavail_ge1
  have hPterm_le_MZ : (P_term : ℝ) ≤ (M K : ℝ) * (B K).Z := by
    have h1 : (P_term : ℝ) ≤ (P_full K : ℝ) := by exact_mod_cast min_le_left _ _
    have h2 : (P_full K : ℝ) ≤ (M K : ℝ) * (B K).Z :=
      Nat.floor_le (mul_nonneg (Nat.cast_nonneg (M K)) (bentCut_Z_pos (B K)).le)
    linarith only [h1, h2]
  have hPterm_le_avail : (P_term : ℝ) ≤ (w : ℝ) - 30 / T0 - s K - (B K).c0 := by
    have h1 : (P_term : ℝ) ≤ (P_avail : ℝ) := by exact_mod_cast min_le_right _ _
    have h0le : 0 ≤ (w : ℝ) - 30 / T0 - s K - (B K).c0 := by
      have h2 : (2 : ℝ) ≤ 3 / T0 := by rw [le_div_iff₀ hT0_pos]; nlinarith only [hT0_pos, hT0_le]
      have h33 : 33 / T0 - 30 / T0 = 3 / T0 := by ring
      linarith only [hsK_margin, hc0K_le, h2, h33, hT0_le]
    have h2 : (P_avail : ℝ) ≤ (w : ℝ) - 30 / T0 - s K - (B K).c0 := Nat.floor_le h0le
    linarith only [h1, h2]
  have hPterm_ge_w41 : (w : ℝ) - 41 / T0 ≤ s K + (P_term : ℝ) + (B K).c0 := by
    have hnot : (w : ℝ) - 40 / T0 < s K + (P_full K : ℝ) + (B K).c0 := not_le.mp hK_not
    have h1 : (w : ℝ) - 30 / T0 - s K - (B K).c0 - 1 < (P_avail : ℝ) := by
      dsimp only [P_avail]; linarith only [Nat.lt_floor_add_one ((w : ℝ) - 30 / T0 - s K - (B K).c0)]
    have h1le : (1 : ℝ) ≤ 1 / T0 := by rw [le_div_iff₀ hT0_pos]; nlinarith only [hT0_pos, hT0_le]
    have h40 : 40 / T0 ≤ 41 / T0 := div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
    have h31 : 30 / T0 + 1 / T0 ≤ 41 / T0 := by
      have : 30 / T0 + 1 / T0 = 31 / T0 := by ring
      rw [this]; exact div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
    rcases le_total (P_full K) P_avail with hle | hge
    · have : P_term = P_full K := min_eq_left hle
      rw [this]; linarith only [hnot, h40]
    · have : P_term = P_avail := min_eq_right hge
      rw [this]; linarith only [h1, h1le, h31]
  -- Key heights and cuts for walls
  let H_left : ℕ := Nat.floor χ'
  let J_s : ℕ := Nat.floor (((P_term : ℝ) - 1) / (B K).Z)
  let C_hi : ℝ := s K + (P_term : ℝ) * (B K).lam + T K * (Y K : ℝ)
  let C_lo : ℝ := s K + (P_term : ℝ) + (B K).c0 + (B K).T' * (Y K : ℝ)
  let y_top_R : ℝ := (χ' + z * C_hi) / (1 + z * T K)
  let H_R : ℕ := Nat.floor y_top_R
  have hTK_pos : 0 < T K := by linarith only [hInvK.1, hT0_pos]
  have hTK'_lo : (1 / 2 : ℝ) * T0 ≤ (B K).T' := by
    rw [hidK.2.2.2.2.2.1]; linarith only [hInvK.1, hκK_hi, hT0_pos]
  have hTK'_le : (B K).T' ≤ T0 := by
    have hκ_nn : 0 ≤ (B K).κ := bentCut_κ_nonneg (B K)
    rw [hidK.2.2.2.2.2.1]; linarith only [hInvK.2.1, hκ_nn]
  -- Show `Y K + J_s ≤ H_R`! (From `y_top_R - Y K > J_s`!)
  have hJs_lt_MK : J_s < M K := by
    have hP1R : (1 : ℝ) ≤ (P_term : ℝ) := by exact_mod_cast hPterm_ge1
    have hdiv : ((P_term : ℝ) - 1) / (B K).Z < (M K : ℝ) := by
      rw [div_lt_iff₀ hidK.2.2.2.2.1.1]; linarith only [hPterm_le_MZ]
    exact (Nat.floor_lt (div_nonneg (by linarith only [hP1R]) hidK.2.2.2.2.1.1.le)).mpr hdiv
  have hYK_Js_le_HR : Y K + J_s ≤ H_R := by
    have hZ_def : (B K).Z = (B K).q * (B K).d / (z * (B K).lam) := rfl
    have hP1R : (1 : ℝ) ≤ (P_term : ℝ) := by exact_mod_cast hPterm_ge1
    have hfl : (J_s : ℝ) ≤ ((P_term : ℝ) - 1) / (B K).Z :=
      Nat.floor_le (div_nonneg (by linarith only [hP1R]) hidK.2.2.2.2.1.1.le)
    have hP_gt : (J_s : ℝ) * (B K).Z < (P_term : ℝ) := by
      have := (le_div_iff₀ hidK.2.2.2.2.1.1).mp hfl; linarith only [this]
    have hdK_eq : (1 + z * T K) = (B K).d := hidK.2.2.2.2.2.2.2.symm
    have hdK_pos : 0 < (B K).d := bentCut_d_pos (B K)
    have hnum : χ' + z * C_hi = (Y K : ℝ) * (B K).d + (M K : ℝ) * (B K).a * (B K).d +
        (B K).w + η K + z * (P_term : ℝ) * (B K).lam := by
      dsimp only [C_hi, η]; rw [hsK_def, ← hdK_eq]; ring
    have hzPlam : (J_s : ℝ) * (B K).q * (B K).d ≤ z * (P_term : ℝ) * (B K).lam := by
      have h1 : (J_s : ℝ) * (z * (B K).Z * (B K).lam) ≤ z * (P_term : ℝ) * (B K).lam := by
        have : 0 < z * (B K).lam := mul_pos hz_pos (bentCut_lam_pos (B K))
        nlinarith only [hP_gt, this]
      have h2 : z * (B K).Z * (B K).lam = (B K).q * (B K).d := by
        rw [hZ_def]; field_simp [hz_pos.ne', (bentCut_lam_pos (B K)).ne']
      rw [h2, ← mul_assoc] at h1; exact h1
    have hMK_ge : (J_s : ℝ) + 1 ≤ (M K : ℝ) := by exact_mod_cast hJs_lt_MK
    have hy_ge : ((Y K + J_s : ℕ) : ℝ) ≤ y_top_R := by
      dsimp only [y_top_R]; rw [hdK_eq, hnum, le_div_iff₀ hdK_pos, Nat.cast_add]
      have haq := hidK.2.1.2.2.2.2.2
      have ha_pos := hidK.2.1.1
      have h1 : (M K : ℝ) * (B K).a * (B K).d + (J_s : ℝ) * (B K).q * (B K).d ≥
          (J_s : ℝ) * (B K).d := by
        have hle : (J_s : ℝ) * (B K).a * (B K).d ≤ (M K : ℝ) * (B K).a * (B K).d := by
          have had : 0 ≤ (B K).a * (B K).d := mul_nonneg ha_pos.le hdK_pos.le
          nlinarith only [hMK_ge, had]
        have hsum : (J_s : ℝ) * (B K).a * (B K).d + (J_s : ℝ) * (B K).q * (B K).d = (J_s : ℝ) * (B K).d := by
          linear_combination (J_s : ℝ) * (B K).d * haq
        linarith only [hle, hsum]
      linarith only [h1, hzPlam, hidK.2.2.2.1.2.2.1, hInvK.2.2.2.2.2.2.2.2.2.2.2.1]
    exact Nat.le_floor hy_ge
  -- Show `H_R ≤ 25 / T0^2` and `H_left ≤ 25 / T0^2` and `Y 0 ≤ H_left`!
  have hzw_le1 : z * (w : ℝ) ≤ 1 / T0 ^ 2 := by
    have h1 : z * (w : ℝ) ≤ (16 * T0 ^ 2) * (1 / (200 * T0 ^ 3)) :=
      mul_le_mul hz_le_T hw_le (Nat.cast_nonneg _) (by positivity)
    have h2 : (16 * T0 ^ 2) * (1 / (200 * T0 ^ 3)) = (2 / 25 : ℝ) / T0 := by
      field_simp [hT0_pos.ne']; ring
    have h3 : (2 / 25 : ℝ) / T0 ≤ 1 / T0 ^ 2 := by
      rw [div_le_div_iff₀ hT0_pos (by positivity)]; nlinarith only [hT0_pos, hT0_le]
    linarith only [h1, h2, h3]
  have hChi_le_w : C_hi ≤ (w : ℝ) := by
    have hPlam_diff : (P_term : ℝ) * ((B K).lam - 1) ≤ 1 / T0 := by
      have h1 : (P_term : ℝ) * ((B K).lam - 1) ≤ (M K : ℝ) * (B K).Z * ((B K).lam - 1) :=
        mul_le_mul_of_nonneg_right hPterm_le_MZ (by linarith only [hidK.1.1])
      have h2 : (M K : ℝ) * (B K).Z * ((B K).lam - 1) = (M K : ℝ) * (B K).κ := by
        have : (B K).κ = ((B K).lam - 1) * (B K).Z := rfl; rw [this]; ring
      have hMK_le : (M K : ℝ) ≤ 12 / T0 ^ 2 := by
        have hqK : (1 / 3 : ℝ) * T0 ^ 2 ≤ (B K).q := by nlinarith only [hidK.2.2.1.1, hInvK.1, hT0_pos]
        calc (M K : ℝ) ≤ 4 / (B K).q := hInvK.2.2.2.2.2.2.2.1
          _ ≤ 4 / ((1 / 3 : ℝ) * T0 ^ 2) := div_le_div_of_nonneg_left (by norm_num) (by positivity) hqK
          _ = 12 / T0 ^ 2 := by field_simp [hT0_pos.ne']; ring
      have h3 : (M K : ℝ) * (B K).κ ≤ (12 / T0 ^ 2) * ((1 / 40 : ℝ) * T0) :=
        mul_le_mul hMK_le hκK_hi (bentCut_κ_nonneg (B K)) (by positivity)
      have h4 : (12 / T0 ^ 2) * ((1 / 40 : ℝ) * T0) = (3 / 10 : ℝ) / T0 := by
        field_simp [hT0_pos.ne']; ring
      have h5 : (3 / 10 : ℝ) / T0 ≤ 1 / T0 := div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
      linarith only [h1, h2, h3, h4, h5]
    have hTYK : T K * (Y K : ℝ) ≤ 25 / T0 := by
      have h1 : T K * (Y K : ℝ) ≤ T0 * (25 / T0 ^ 2) :=
        mul_le_mul hInvK.2.1 hInvK.2.2.2.2.2.2.2.2.2.2.1 (Nat.cast_nonneg _) hT0_pos.le
      have h2 : T0 * (25 / T0 ^ 2) = 25 / T0 := by field_simp [hT0_pos.ne']
      linarith only [h1, h2]
    dsimp only [C_hi]
    have hrew : s K + (P_term : ℝ) * (B K).lam + T K * (Y K : ℝ) =
        (s K + (P_term : ℝ) + (B K).c0) + (P_term : ℝ) * ((B K).lam - 1) - (B K).c0 + T K * (Y K : ℝ) := by ring
    have h26 : 1 / T0 + 25 / T0 ≤ 30 / T0 := by
      have : 1 / T0 + 25 / T0 = 26 / T0 := by ring
      rw [this]; exact div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
    rw [hrew]; linarith only [hPterm_le_avail, hPlam_diff, hc0K_nn, hTYK, h26]
  have hC0_ge30 : 30 / T0 ≤ C 0 := by
    change 30 / T0 ≤ T0 * (H_left : ℝ) + 30 / T0
    have : 0 ≤ T0 * (H_left : ℝ) := by positivity
    linarith only [this]
  have h25_30 : 25 / T0 ≤ 30 / T0 := div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
  have hsK_nn : 0 ≤ s K := by
    have hTYK : T K * (Y K : ℝ) ≤ 25 / T0 := by
      have h1 : T K * (Y K : ℝ) ≤ T0 * (25 / T0 ^ 2) :=
        mul_le_mul hInvK.2.1 hInvK.2.2.2.2.2.2.2.2.2.2.1 (Nat.cast_nonneg _) hT0_pos.le
      have h2 : T0 * (25 / T0 ^ 2) = 25 / T0 := by field_simp [hT0_pos.ne']
      linarith only [h1, h2]
    rw [hsK_def]; linarith only [hInvK.2.2.2.1, hC0_ge30, hTYK, h25_30]
  have hChi_nn : 0 ≤ C_hi := by
    dsimp only [C_hi]
    have h1 : 0 ≤ (P_term : ℝ) * (B K).lam := mul_nonneg (Nat.cast_nonneg _) (bentCut_lam_pos (B K)).le
    have h2 : 0 ≤ T K * (Y K : ℝ) := mul_nonneg hTK_pos.le (Nat.cast_nonneg _)
    linarith only [hsK_nn, h1, h2]
  have hHR_le : (H_R : ℝ) ≤ 25 / T0 ^ 2 := by
    have hy_nn : 0 ≤ y_top_R := div_nonneg (by nlinarith only [hχ_nn, hz_pos, hChi_nn]) (by nlinarith only [hz_pos, hTK_pos])
    have hfl : (H_R : ℝ) ≤ y_top_R := Nat.floor_le hy_nn
    have hy_le : y_top_R ≤ χ' + z * (w : ℝ) := by
      dsimp only [y_top_R]
      have h1 : χ' + z * C_hi ≤ χ' + z * (w : ℝ) := by nlinarith only [hz_pos, hChi_le_w]
      exact (div_le_self (by nlinarith only [hχ_nn, hz_pos, hChi_nn]) (by nlinarith only [hz_pos, hTK_pos])).trans h1
    have h1le : (1 : ℝ) ≤ 1 / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
    have h22 : 20 / T0 ^ 2 + 1 / T0 ^ 2 + 1 / T0 ^ 2 ≤ 25 / T0 ^ 2 := by
      have : 20 / T0 ^ 2 + 1 / T0 ^ 2 + 1 / T0 ^ 2 = 22 / T0 ^ 2 := by ring
      rw [this]; exact div_le_div_of_nonneg_right (by norm_num) (by positivity)
    linarith only [hfl, hy_le, hχ_hi, hzw_le1, h1le, h22]
  have hY0_le_Hleft : Y 0 ≤ H_left := by
    have h0 := (hInv_le_K 0 (Nat.zero_le K)).1
    have hT0_eq : T 0 = T0 := rfl
    have hTc0 : clampT T0 (T 0) = T 0 := clampT_eq_self (by linarith) (by linarith [h0.1]) (by linarith [h0.2.1])
    have hid0 := bentCut_identities_at (clampT_pos hT0_pos (T 0)) (clampT_le (T 0)) hz_pos hz_le_q hTc0
    have hY0_cast : (Y 0 : ℝ) = (N 0 : ℝ) - (M 0 : ℝ) := by dsimp only [Y]; exact Nat.cast_sub h0.2.2.2.2.2.2.2.2.1
    have hNr0 := h0.2.2.2.2.1; simp only [↓reduceIte] at hNr0
    have hM0_ge : 1 / (2 * (B 0).q) ≤ (M 0 : ℝ) := h0.2.2.2.2.2.2.1
    have hq0_pos : 0 < (B 0).q := bentCut_q_pos (B 0)
    have hq0_hi : (B 0).q ≤ (1 / 2 : ℝ) * T0 ^ 2 := by have := hid0.2.2.1.2; rw [hT0_eq] at this; exact this
    have hM0_ge_T : 1 / T0 ^ 2 ≤ (M 0 : ℝ) := by
      have h1 : 1 / T0 ^ 2 ≤ 1 / (2 * (B 0).q) :=
        div_le_div_of_nonneg_left zero_le_one (by positivity) (by linarith only [hq0_hi])
      linarith only [h1, hM0_ge]
    have hr0_le : r 0 ≤ χ' + z * C 0 := by
      dsimp only [r]
      have hd0 : 1 ≤ (B 0).d := hid0.2.2.2.1.1
      have hw0 : 0 ≤ (B 0).w := hid0.2.2.2.1.2.2.1
      have hC0_nn : 0 ≤ C 0 := by change 0 ≤ T0 * (H_left : ℝ) + 30 / T0; positivity
      have hnum_nn : 0 ≤ χ' + z * C 0 - (B 0).w := by
        have hwT : (B 0).w ≤ T0 := by have := hid0.2.2.2.1.2.2.2; rw [hT0_eq] at this; exact this
        have h1 : T0 ≤ 20 / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
        nlinarith only [hχ_lo, hz_pos, hC0_nn, hwT, h1]
      exact (div_le_self hnum_nn hd0).trans (by linarith only [hw0])
    have hzC0 : z * C 0 ≤ 1 / (2 * T0 ^ 2) := by
      have h1 : z * C 0 ≤ (16 * T0 ^ 2) * (51 / T0) :=
        mul_le_mul hz_le_T hC0_le51 (by change 0 ≤ T0 * (Nat.floor χ' : ℝ) + 30 / T0; positivity) (by positivity)
      have h2 : (16 * T0 ^ 2) * (51 / T0) = 816 * T0 := by field_simp [hT0_pos.ne']; ring
      have h3 : 816 * T0 ≤ 1 / (2 * T0 ^ 2) := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
      linarith only [h1, h2, h3]
    have hY0_le_χ : (Y 0 : ℝ) ≤ χ' := by
      have h31 : (31 / 20 : ℝ) ≤ 1 / (2 * T0 ^ 2) := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
      have hhalf : 1 / (2 * T0 ^ 2) + 1 / (2 * T0 ^ 2) = 1 / T0 ^ 2 := by ring
      linarith only [hY0_cast, hNr0.2, hr0_le, hzC0, h31, hM0_ge_T, hhalf]
    exact Nat.le_floor hY0_le_χ
  exact ⟨hκK_hi, hc0K_le, hc0K_nn, hPterm_ge1, hPterm_le_MZ, hPterm_le_avail, hPterm_ge_w41,
    hTK_pos, hTK'_lo, hTK'_le, hJs_lt_MK, hYK_Js_le_HR, hzw_le1, hChi_le_w, hC0_ge30, h25_30,
    hsK_nn, hChi_nn, hHR_le, hY0_le_Hleft⟩

private theorem chunk_Rlo_in {T0 z χ' : ℝ} (w : ℕ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 100)
    (hz_pos : 0 < z) (hz_le_q : z ≤ 1 / 4)
    (K : ℕ)
    (hInvK : chInv χ' z T0 hT0_pos hz_pos hz_le_q K)
    (hκK_hi : (chB χ' z T0 hT0_pos hz_pos hz_le_q K).κ ≤ (1 / 40 : ℝ) * T0)
    (hc0K_nn : 0 ≤ (chB χ' z T0 hT0_pos hz_pos hz_le_q K).c0)
    (hPterm_ge1 : 1 ≤ chPTerm χ' z T0 w hT0_pos hz_pos hz_le_q K)
    (hTK'_le : (chB χ' z T0 hT0_pos hz_pos hz_le_q K).T' ≤ T0)
    (hJs_lt_MK : chJs χ' z T0 w hT0_pos hz_pos hz_le_q K < chM χ' z T0 hT0_pos hz_pos hz_le_q K)
    (hYK_Js_le_HR : chY χ' z T0 hT0_pos hz_pos hz_le_q K + chJs χ' z T0 w hT0_pos hz_pos hz_le_q K ≤ chHR χ' z T0 w hT0_pos hz_pos hz_le_q K)
    (hC0_ge30 : 30 / T0 ≤ chC χ' z T0 hT0_pos hz_pos hz_le_q 0)
    (hHR_le : (chHR χ' z T0 w hT0_pos hz_pos hz_le_q K : ℝ) ≤ 25 / T0 ^ 2) :
    {x : Fin 2 → ℝ | chClo χ' z T0 w hT0_pos hz_pos hz_le_q K - (chB χ' z T0 hT0_pos hz_pos hz_le_q K).T' * x 1 ≤ x 0 ∧
      x 0 ≤ (w : ℝ) ∧ (chY χ' z T0 hT0_pos hz_pos hz_le_q K : ℝ) ≤ x 1 ∧
      x 1 ≤ ((chY χ' z T0 hT0_pos hz_pos hz_le_q K + chJs χ' z T0 w hT0_pos hz_pos hz_le_q K : ℕ) : ℝ)} ⊆
      rightTrapezoid χ' z (w : ℝ) := by
  intro x hx
  let st : ℕ → ℝ × ℝ × ℕ := chainState χ' z T0 hT0_pos hz_pos hz_le_q
  let C : ℕ → ℝ := fun m => (st m).1
  let T : ℕ → ℝ := fun m => (st m).2.1
  let N : ℕ → ℕ := fun m => (st m).2.2
  let B : (m : ℕ) → BentCutParams (clampT T0 (T m)) z := fun m =>
    mkBentCutParams (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q
  let r : ℕ → ℝ := fun m => (χ' + z * C m - (B m).w) / (B m).d
  let M : ℕ → ℕ := fun m => Nat.ceil (((N m : ℝ) - r m) / (B m).q)
  let Y : ℕ → ℕ := fun m => N m - M m
  let s : ℕ → ℝ := fun m => C m - clampT T0 (T m) * (Y m : ℝ)
  let P_full : ℕ → ℕ := fun m => Nat.floor ((M m : ℝ) * (B m).Z)
  let η : ℕ → ℝ := fun m => (χ' - (Y m : ℝ)) + z * s m - (M m : ℝ) * (B m).a * (B m).d - (B m).w
  let P_term : ℕ := chPTerm χ' z T0 w hT0_pos hz_pos hz_le_q K
  let J_s : ℕ := chJs χ' z T0 w hT0_pos hz_pos hz_le_q K
  let C_lo : ℝ := chClo χ' z T0 w hT0_pos hz_pos hz_le_q K
  let H_R : ℕ := chHR χ' z T0 w hT0_pos hz_pos hz_le_q K
  have hTcK : clampT T0 (T K) = T K :=
    clampT_eq_self (by linarith) (by linarith [hInvK.1]) (by linarith [hInvK.2.1])
  have hidK := bentCut_identities_at (clampT_pos hT0_pos (T K)) (clampT_le (T K)) hz_pos hz_le_q hTcK
  have hsK_def : s K = C K - T K * (Y K : ℝ) := by
    dsimp only [s]; exact congrArg (fun x => C K - x * (Y K : ℝ)) hTcK
  have hx1_nn : 0 ≤ x 1 := by linarith only [hx.2.2.1, Nat.cast_nonneg (α := ℝ) (Y K)]
  have hx0_ge : 0 ≤ x 0 := by
    have hY_hi : x 1 ≤ 25 / T0 ^ 2 := by
      have : ((Y K + J_s : ℕ) : ℝ) ≤ (H_R : ℝ) := by exact_mod_cast hYK_Js_le_HR
      linarith only [hx.2.2.2, this, hHR_le]
    have hClo_ge_C0 : C 0 - 1 / T0 ≤ C_lo := by
      have h1 : C K ≤ C_lo + (B K).κ * (Y K : ℝ) := by
        have hT'e : (B K).T' = T K - (B K).κ := hidK.2.2.2.2.2.1
        have hP1R : (1 : ℝ) ≤ (P_term : ℝ) := by exact_mod_cast hPterm_ge1
        have hrew : C_lo + (B K).κ * (Y K : ℝ) = C K + (P_term : ℝ) + (B K).c0 := by
          have hsK_ch : chS χ' z T0 hT0_pos hz_pos hz_le_q K = C K - T K * (Y K : ℝ) := hsK_def
          dsimp only [C_lo, chClo]; rw [hsK_ch, hT'e]; ring
        linarith only [hrew, hP1R, hc0K_nn]
      have hκY : (B K).κ * (Y K : ℝ) ≤ 1 / T0 := by
        have h1' : (B K).κ * (Y K : ℝ) ≤ ((1 / 40 : ℝ) * T0) * (25 / T0 ^ 2) :=
          mul_le_mul hκK_hi hInvK.2.2.2.2.2.2.2.2.2.2.1 (Nat.cast_nonneg _) (by positivity)
        have h2' : ((1 / 40 : ℝ) * T0) * (25 / T0 ^ 2) = (5 / 8 : ℝ) / T0 := by
          field_simp [hT0_pos.ne']; ring
        have h3' : (5 / 8 : ℝ) / T0 ≤ 1 / T0 := div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
        linarith only [h1', h2', h3']
      linarith only [h1, hκY, hInvK.2.2.2.1]
    have hTx : (B K).T' * x 1 ≤ 25 / T0 := by
      have h1 : (B K).T' * x 1 ≤ T0 * (25 / T0 ^ 2) :=
        mul_le_mul hTK'_le hY_hi hx1_nn hT0_pos.le
      have h2 : T0 * (25 / T0 ^ 2) = 25 / T0 := by field_simp [hT0_pos.ne']
      linarith only [h1, h2]
    have h26 : 1 / T0 + 25 / T0 ≤ 30 / T0 := by
      have : 1 / T0 + 25 / T0 = 26 / T0 := by ring
      rw [this]; exact div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
    linarith only [hx.1, hClo_ge_C0, hC0_ge30, hTx, h26]
  have hroof : x 1 ≤ χ' + z * x 0 := by
    have hP1R : (1 : ℝ) ≤ (P_term : ℝ) := by exact_mod_cast hPterm_ge1
    have hfl : (J_s : ℝ) ≤ ((P_term : ℝ) - 1) / (B K).Z :=
      Nat.floor_le (div_nonneg (by linarith only [hP1R]) hidK.2.2.2.2.1.1.le)
    have hP_ge : (J_s : ℝ) * (B K).Z ≤ (P_term : ℝ) := by
      have := (le_div_iff₀ hidK.2.2.2.2.1.1).mp hfl; linarith only [this]
    have hzP : (J_s : ℝ) * (B K).q * (B K).a * (B K).d ≤ z * (P_term : ℝ) := by
      have hqad : (B K).q * (B K).a * (B K).d = z * (B K).Z := hidK.2.2.2.2.1.2.2.2.1
      have h1 : (J_s : ℝ) * (z * (B K).Z) ≤ z * (P_term : ℝ) := by nlinarith only [hP_ge, hz_pos]
      rw [← hqad] at h1; linarith only [h1]
    have hytil_le : x 1 - (Y K : ℝ) ≤ (J_s : ℝ) := by
      have := hx.2.2.2; rw [Nat.cast_add] at this; linarith only [this]
    have hytil_nn : 0 ≤ x 1 - (Y K : ℝ) := by linarith only [hx.2.2.1]
    have hx0_ge_s : s K + (P_term : ℝ) - T K * (x 1 - (Y K : ℝ)) ≤ x 0 := by
      have h1 : C_lo - (B K).T' * x 1 = s K + (P_term : ℝ) + (B K).c0 - (B K).T' * (x 1 - (Y K : ℝ)) := by
        dsimp only [C_lo]; ring
      have hκ_nn : 0 ≤ (B K).κ := bentCut_κ_nonneg (B K)
      have hT'_le_TK : (B K).T' ≤ T K := by rw [hidK.2.2.2.2.2.1]; linarith only [hκ_nn]
      nlinarith only [hx.1, h1, hc0K_nn, hT'_le_TK, hytil_nn]
    have hdK_eq : 1 + z * T K = (B K).d := hidK.2.2.2.2.2.2.2.symm
    have hcomb : (χ' - (Y K : ℝ)) + z * (s K + (P_term : ℝ) - T K * (x 1 - (Y K : ℝ))) ≥
        (x 1 - (Y K : ℝ)) := by
      have hη_ge := hInvK.2.2.2.2.2.2.2.2.2.2.2.1
      have hη_def : (χ' - (Y K : ℝ)) + z * s K = (M K : ℝ) * (B K).a * (B K).d + (B K).w + η K := by
        dsimp only [η]; ring
      have hMK_ge : (J_s : ℝ) + 1 ≤ (M K : ℝ) := by exact_mod_cast hJs_lt_MK
      have haq := hidK.2.1.2.2.2.2.2
      have hqK_hi : (B K).q ≤ (1 / 2 : ℝ) * T0 ^ 2 := by nlinarith only [hidK.2.2.1.2, hInvK.1, hInvK.2.1, hT0_pos]
      have hqK_nn : 0 ≤ (B K).q := (bentCut_q_pos (B K)).le
      have hJs_le25 : (J_s : ℝ) ≤ 25 / T0 ^ 2 := by
        have : (J_s : ℝ) ≤ (H_R : ℝ) := by exact_mod_cast (by omega : J_s ≤ H_R)
        linarith only [this, hHR_le]
      have hJq2 : (J_s : ℝ) * (B K).q ^ 2 ≤ 1 / 4 := by
        have h1 : (J_s : ℝ) * (B K).q ^ 2 ≤ (25 / T0 ^ 2) * ((1 / 2 : ℝ) * T0 ^ 2) ^ 2 :=
          mul_le_mul hJs_le25 (pow_le_pow_left₀ hqK_nn hqK_hi 2) (sq_nonneg _) (by positivity)
        have h2 : (25 / T0 ^ 2) * ((1 / 2 : ℝ) * T0 ^ 2) ^ 2 = (25 / 4 : ℝ) * T0 ^ 2 := by
          field_simp [hT0_pos.ne']; ring
        nlinarith only [h1, h2, hT0_pos, hT0_le]
      have ha_ge : 1 / 2 ≤ (B K).a := by nlinarith only [haq, hqK_hi, hT0_pos, hT0_le]
      have hd_ge1 := hidK.2.2.2.1.1
      have hmain : (M K : ℝ) * (B K).a * (B K).d + (J_s : ℝ) * (B K).q * (B K).a * (B K).d ≥
          (J_s : ℝ) * (B K).d := by
        have h1 : ((J_s : ℝ) + 1) * (B K).a + (J_s : ℝ) * (B K).q * (B K).a =
            (J_s : ℝ) * (1 - (B K).q ^ 2) + (B K).a := by
          have : (B K).a = 1 - (B K).q := by linarith only [haq]
          rw [this]; ring
        have h2 : (J_s : ℝ) ≤ (J_s : ℝ) * (1 - (B K).q ^ 2) + (B K).a := by linarith only [hJq2, ha_ge]
        have h3 : ((J_s : ℝ) + 1) * (B K).a ≤ (M K : ℝ) * (B K).a :=
          mul_le_mul_of_nonneg_right hMK_ge hidK.2.1.1.le
        have h4 : (J_s : ℝ) ≤ (M K : ℝ) * (B K).a + (J_s : ℝ) * (B K).q * (B K).a := by linarith only [h1, h2, h3]
        have h5 := mul_le_mul_of_nonneg_right h4 (by linarith only [hd_ge1])
        linarith only [h5]
      have hsub : (x 1 - (Y K : ℝ)) * (B K).d = (x 1 - (Y K : ℝ)) + z * T K * (x 1 - (Y K : ℝ)) := by
        rw [← hdK_eq]; ring
      have hJs_d : (x 1 - (Y K : ℝ)) * (B K).d ≤ (J_s : ℝ) * (B K).d :=
        mul_le_mul_of_nonneg_right hytil_le (by linarith only [hd_ge1])
      linarith only [hη_def, hη_ge, hzP, hmain, hsub, hJs_d, hidK.2.2.2.1.2.2.1]
    have hzx : z * (s K + (P_term : ℝ) - T K * (x 1 - (Y K : ℝ))) ≤ z * x 0 :=
      mul_le_mul_of_nonneg_left hx0_ge_s hz_pos.le
    linarith only [hcomb, hzx]
  exact ⟨hx0_ge, hx.2.1, hx1_nn, hroof⟩

private theorem chunk_term_caps {T0 z χ' : ℝ} (w : ℕ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 100)
    (hz_pos : 0 < z) (hz_le_T : z ≤ 16 * T0 ^ 2) (hz_le_q : z ≤ 1 / 4) (hz_le_T0 : z ≤ T0)
    (hχ_nn : 0 ≤ χ')
    (K : ℕ)
    (hInvK : chInv χ' z T0 hT0_pos hz_pos hz_le_q K)
    (hκK_hi : (chB χ' z T0 hT0_pos hz_pos hz_le_q K).κ ≤ (1 / 40 : ℝ) * T0)
    (hc0K_le : (chB χ' z T0 hT0_pos hz_pos hz_le_q K).c0 ≤ 2 * T0)
    (hc0K_nn : 0 ≤ (chB χ' z T0 hT0_pos hz_pos hz_le_q K).c0)
    (hPterm_ge1 : 1 ≤ chPTerm χ' z T0 w hT0_pos hz_pos hz_le_q K)
    (hPterm_le_avail : (chPTerm χ' z T0 w hT0_pos hz_pos hz_le_q K : ℝ) ≤ (w : ℝ) - 30 / T0 - chS χ' z T0 hT0_pos hz_pos hz_le_q K - (chB χ' z T0 hT0_pos hz_pos hz_le_q K).c0)
    (hPterm_ge_w41 : (w : ℝ) - 41 / T0 ≤ chS χ' z T0 hT0_pos hz_pos hz_le_q K + (chPTerm χ' z T0 w hT0_pos hz_pos hz_le_q K : ℝ) + (chB χ' z T0 hT0_pos hz_pos hz_le_q K).c0)
    (hTK_pos : 0 < chT χ' z T0 hT0_pos hz_pos hz_le_q K)
    (hJs_lt_MK : chJs χ' z T0 w hT0_pos hz_pos hz_le_q K < chM χ' z T0 hT0_pos hz_pos hz_le_q K)
    (hChi_le_w : chChi χ' z T0 w hT0_pos hz_pos hz_le_q K ≤ (w : ℝ))
    (hC0_ge30 : 30 / T0 ≤ chC χ' z T0 hT0_pos hz_pos hz_le_q 0)
    (h25_30 : 25 / T0 ≤ 30 / T0)
    (hsK_nn : 0 ≤ chS χ' z T0 hT0_pos hz_pos hz_le_q K)
    (hChi_nn : 0 ≤ chChi χ' z T0 w hT0_pos hz_pos hz_le_q K)
    (hHR_le : (chHR χ' z T0 w hT0_pos hz_pos hz_le_q K : ℝ) ≤ 25 / T0 ^ 2) :
    let C := chC χ' z T0 hT0_pos hz_pos hz_le_q
    let T := chT χ' z T0 hT0_pos hz_pos hz_le_q
    let B := chB χ' z T0 hT0_pos hz_pos hz_le_q
    let η := chEta χ' z T0 hT0_pos hz_pos hz_le_q
    let H_left : ℕ := Nat.floor χ'
    let P_term := chPTerm χ' z T0 w hT0_pos hz_pos hz_le_q K
    let J_s := chJs χ' z T0 w hT0_pos hz_pos hz_le_q K
    let C_hi := chChi χ' z T0 w hT0_pos hz_pos hz_le_q K
    let H_R := chHR χ' z T0 w hT0_pos hz_pos hz_le_q K
    (C 0 - T 0 * (H_left : ℝ)) * ((χ' - (H_left : ℝ)) + z * (C 0 - T 0 * (H_left : ℝ))) ≤ 200 / T0 ∧
    (let x_top_R : ℝ := C_hi - T K * (H_R : ℝ)
     ((w : ℝ) - x_top_R) * ((χ' - (H_R : ℝ)) + (1 / 2 : ℝ) * z * ((w : ℝ) + x_top_R)) +
       T K * (χ' - (H_R : ℝ) + z * x_top_R) ^ 2 / (2 * (1 + z * T K)) ≤ 600 / T0) ∧
    ((P_term : ℝ) * (B K).lam * ((B K).w + η K) / (B K).d + (J_s : ℝ) * (B K).c0 +
      ((B K).κ / (2 * (B K).Z ^ 2)) * ((P_term : ℝ) - (B K).Z * (J_s : ℝ)) ^ 2 ≤
      4 * (w : ℝ) * T0 + 30 / T0) := by
  let st : ℕ → ℝ × ℝ × ℕ := chainState χ' z T0 hT0_pos hz_pos hz_le_q
  let C : ℕ → ℝ := fun m => (st m).1
  let T : ℕ → ℝ := fun m => (st m).2.1
  let N : ℕ → ℕ := fun m => (st m).2.2
  let B : (m : ℕ) → BentCutParams (clampT T0 (T m)) z := fun m =>
    mkBentCutParams (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q
  let r : ℕ → ℝ := fun m => (χ' + z * C m - (B m).w) / (B m).d
  let M : ℕ → ℕ := fun m => Nat.ceil (((N m : ℝ) - r m) / (B m).q)
  let Y : ℕ → ℕ := fun m => N m - M m
  let s : ℕ → ℝ := fun m => C m - clampT T0 (T m) * (Y m : ℝ)
  let P_full : ℕ → ℕ := fun m => Nat.floor ((M m : ℝ) * (B m).Z)
  let η : ℕ → ℝ := fun m => (χ' - (Y m : ℝ)) + z * s m - (M m : ℝ) * (B m).a * (B m).d - (B m).w
  let H_left : ℕ := Nat.floor χ'
  let P_term : ℕ := chPTerm χ' z T0 w hT0_pos hz_pos hz_le_q K
  let J_s : ℕ := chJs χ' z T0 w hT0_pos hz_pos hz_le_q K
  let C_hi : ℝ := chChi χ' z T0 w hT0_pos hz_pos hz_le_q K
  let y_top_R : ℝ := chYTopR χ' z T0 w hT0_pos hz_pos hz_le_q K
  let H_R : ℕ := chHR χ' z T0 w hT0_pos hz_pos hz_le_q K
  have hTcK : clampT T0 (T K) = T K :=
    clampT_eq_self (by linarith) (by linarith [hInvK.1]) (by linarith [hInvK.2.1])
  have hidK := bentCut_identities_at (clampT_pos hT0_pos (T K)) (clampT_le (T K)) hz_pos hz_le_q hTcK
  have hsK_def : s K = C K - T K * (Y K : ℝ) := by
    dsimp only [s]; exact congrArg (fun x => C K - x * (Y K : ℝ)) hTcK
  have hLeft_cap : (C 0 - T 0 * (H_left : ℝ)) * ((χ' - (H_left : ℝ)) + z * (C 0 - T 0 * (H_left : ℝ))) ≤
      200 / T0 := by
    have heq : C 0 - T 0 * (H_left : ℝ) = 30 / T0 := by
      change (T0 * (H_left : ℝ) + 30 / T0) - T0 * (H_left : ℝ) = 30 / T0; ring
    rw [heq]
    have h1 : χ' - (H_left : ℝ) ≤ 1 := by linarith only [Nat.lt_floor_add_one χ']
    have h2 : z * (30 / T0) ≤ 5 := by
      have h2a : z * (30 / T0) ≤ (16 * T0 ^ 2) * (30 / T0) :=
        mul_le_mul_of_nonneg_right hz_le_T (by positivity)
      have h2b : (16 * T0 ^ 2) * (30 / T0) = 480 * T0 := by field_simp [hT0_pos.ne']; ring
      nlinarith only [h2a, h2b, hT0_pos, hT0_le]
    have h180 : (30 / T0) * 6 ≤ 200 / T0 := by
      have : (30 / T0) * 6 = 180 / T0 := by ring
      rw [this]; exact div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
    nlinarith only [h1, h2, h180, show 0 ≤ 30 / T0 by positivity]
  have hRight_cap :
      let x_top_R : ℝ := C_hi - T K * (H_R : ℝ)
      ((w : ℝ) - x_top_R) * ((χ' - (H_R : ℝ)) + (1 / 2 : ℝ) * z * ((w : ℝ) + x_top_R)) +
        T K * (χ' - (H_R : ℝ) + z * x_top_R) ^ 2 / (2 * (1 + z * T K)) ≤ 600 / T0 := by
    intro x_top_R
    have hx_top_nn : 0 ≤ x_top_R := by
      have hC0_le : C 0 ≤ C_hi := by
        have hpl : 0 ≤ (P_term : ℝ) * (B K).lam := mul_nonneg (Nat.cast_nonneg _) (bentCut_lam_pos (B K)).le
        have hsK_ch : chS χ' z T0 hT0_pos hz_pos hz_le_q K = C K - T K * (Y K : ℝ) := hsK_def
        have hrew : C_hi = C K + (P_term : ℝ) * (B K).lam := by dsimp only [C_hi, chChi]; rw [hsK_ch]; ring
        linarith only [hpl, hrew, hInvK.2.2.2.1]
      have hTx : T K * (H_R : ℝ) ≤ 25 / T0 := by
        have h1 : T K * (H_R : ℝ) ≤ T0 * (25 / T0 ^ 2) :=
          mul_le_mul hInvK.2.1 hHR_le (Nat.cast_nonneg _) hT0_pos.le
        have h2 : T0 * (25 / T0 ^ 2) = 25 / T0 := by field_simp [hT0_pos.ne']
        linarith only [h1, h2]
      dsimp only [x_top_R]; linarith only [hC0_le, hC0_ge30, hTx, h25_30]
    have hwx_le : (w : ℝ) - x_top_R ≤ 70 / T0 := by
      have hChi_ge : (w : ℝ) - 42 / T0 ≤ C_hi := by
        dsimp only [C_hi]
        have h1 : s K + (P_term : ℝ) ≤ s K + (P_term : ℝ) * (B K).lam := by
          have hP_nn : (0 : ℝ) ≤ (P_term : ℝ) := Nat.cast_nonneg _
          nlinarith only [hidK.1.1, hP_nn]
        have h2 : 0 ≤ T K * (Y K : ℝ) := mul_nonneg hTK_pos.le (Nat.cast_nonneg _)
        have h3 : 2 * T0 ≤ 1 / T0 := by rw [le_div_iff₀ hT0_pos]; nlinarith only [hT0_pos, hT0_le]
        have h42 : 41 / T0 + 1 / T0 = 42 / T0 := by ring
        linarith only [hPterm_ge_w41, hc0K_le, h1, h2, h3, h42]
      have hTx : T K * (H_R : ℝ) ≤ 25 / T0 := by
        have h1 : T K * (H_R : ℝ) ≤ T0 * (25 / T0 ^ 2) :=
          mul_le_mul hInvK.2.1 hHR_le (Nat.cast_nonneg _) hT0_pos.le
        have h2 : T0 * (25 / T0 ^ 2) = 25 / T0 := by field_simp [hT0_pos.ne']
        linarith only [h1, h2]
      have h67 : 42 / T0 + 25 / T0 ≤ 70 / T0 := by
        have : 42 / T0 + 25 / T0 = 67 / T0 := by ring
        rw [this]; exact div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
      dsimp only [x_top_R]; linarith only [hChi_ge, hTx, h67]
    have hwx_nn : 0 ≤ (w : ℝ) - x_top_R := by
      dsimp only [x_top_R]
      have hTx_nn : 0 ≤ T K * (H_R : ℝ) := mul_nonneg hTK_pos.le (Nat.cast_nonneg _)
      linarith only [hChi_le_w, hTx_nn]
    have hdiff_le : χ' - (H_R : ℝ) + z * x_top_R ≤ 2 := by
      have hlt : y_top_R < (H_R : ℝ) + 1 := Nat.lt_floor_add_one y_top_R
      have hmul : χ' + z * C_hi < ((H_R : ℝ) + 1) * (1 + z * T K) :=
        (div_lt_iff₀ (by nlinarith only [hz_pos, hTK_pos] : 0 < 1 + z * T K)).mp hlt
      dsimp only [x_top_R]
      nlinarith only [hmul, hz_le_q, hInvK.2.1, hT0_le, hz_pos, hTK_pos]
    have hdiff_nn : 0 ≤ χ' - (H_R : ℝ) + z * x_top_R := by
      have hy_nn : 0 ≤ y_top_R := div_nonneg (by nlinarith only [hχ_nn, hz_pos, hChi_nn]) (by nlinarith only [hz_pos, hTK_pos])
      have hle : (H_R : ℝ) ≤ y_top_R := Nat.floor_le hy_nn
      have hmul := (le_div_iff₀ (by nlinarith only [hz_pos, hTK_pos] : 0 < 1 + z * T K)).mp hle
      dsimp only [x_top_R]; nlinarith only [hmul]
    have hmid : (χ' - (H_R : ℝ)) + (1 / 2 : ℝ) * z * ((w : ℝ) + x_top_R) ≤ 8 := by
      have heq : (χ' - (H_R : ℝ)) + (1 / 2 : ℝ) * z * ((w : ℝ) + x_top_R) =
          (χ' - (H_R : ℝ) + z * x_top_R) + (1 / 2 : ℝ) * z * ((w : ℝ) - x_top_R) := by ring
      rw [heq]
      have hz70 : z * ((w : ℝ) - x_top_R) ≤ 12 := by
        have h1 : z * ((w : ℝ) - x_top_R) ≤ (16 * T0 ^ 2) * (70 / T0) :=
          mul_le_mul hz_le_T hwx_le hwx_nn (by positivity)
        have h2 : (16 * T0 ^ 2) * (70 / T0) = 1120 * T0 := by field_simp [hT0_pos.ne']; ring
        nlinarith only [h1, h2, hT0_pos, hT0_le]
      linarith only [hdiff_le, hz70]
    have ht1 : ((w : ℝ) - x_top_R) * ((χ' - (H_R : ℝ)) + (1 / 2 : ℝ) * z * ((w : ℝ) + x_top_R)) ≤ 560 / T0 := by
      calc ((w : ℝ) - x_top_R) * ((χ' - (H_R : ℝ)) + (1 / 2 : ℝ) * z * ((w : ℝ) + x_top_R))
          ≤ (70 / T0) * 8 := by nlinarith only [hwx_le, hwx_nn, hmid]
        _ = 560 / T0 := by ring
    have ht2 : T K * (χ' - (H_R : ℝ) + z * x_top_R) ^ 2 / (2 * (1 + z * T K)) ≤ 2 / T0 := by
      have hsq : (χ' - (H_R : ℝ) + z * x_top_R) ^ 2 ≤ 4 := by nlinarith only [hdiff_nn, hdiff_le]
      have hnum : T K * (χ' - (H_R : ℝ) + z * x_top_R) ^ 2 ≤ 4 * T0 := by
        nlinarith only [hsq, hTK_pos, hInvK.2.1]
      have hden : 2 ≤ 2 * (1 + z * T K) := by nlinarith only [hz_pos, hTK_pos]
      have h1 : T K * (χ' - (H_R : ℝ) + z * x_top_R) ^ 2 / (2 * (1 + z * T K)) ≤ 2 * T0 := by
        rw [div_le_iff₀ (by linarith only [hden])]; nlinarith only [hnum, hden, hT0_pos]
      have h2 : 2 * T0 ≤ 2 / T0 := by rw [le_div_iff₀ hT0_pos]; nlinarith only [hT0_pos, hT0_le]
      linarith only [h1, h2]
    have h562 : 560 / T0 + 2 / T0 ≤ 600 / T0 := by
      have : 560 / T0 + 2 / T0 = 562 / T0 := by ring
      rw [this]; exact div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
    linarith only [ht1, ht2, h562]
  -- Partial terminal block deficit bound (using `P_term ≤ w` directly so NO `T0 / z` term!)
  have hPart_def :
      (P_term : ℝ) * (B K).lam * ((B K).w + η K) / (B K).d + (J_s : ℝ) * (B K).c0 +
        ((B K).κ / (2 * (B K).Z ^ 2)) * ((P_term : ℝ) - (B K).Z * (J_s : ℝ)) ^ 2 ≤
        4 * (w : ℝ) * T0 + 30 / T0 := by
    have hPl_w : (P_term : ℝ) ≤ (w : ℝ) := by
      linarith only [hPterm_le_avail, hsK_nn, hc0K_nn, show 0 ≤ 30 / T0 by positivity]
    have hwη : (B K).w + η K ≤ 2 * T0 := by
      have hwK : (B K).w ≤ T0 := by linarith only [hidK.2.2.2.1.2.2.2, hInvK.2.1]
      have hqK : (B K).q ≤ (1 / 2 : ℝ) * T0 ^ 2 := by nlinarith only [hidK.2.2.1.2, hInvK.1, hInvK.2.1, hT0_pos]
      have hqK_nn : 0 ≤ (B K).q := (bentCut_q_pos (B K)).le
      have hdK_nn : 0 ≤ (B K).d := (bentCut_d_pos (B K)).le
      nlinarith only [hwK, hqK, hqK_nn, hdK_nn, hInvK.2.2.2.2.2.2.2.2.2.2.2.2.1, hidK.2.2.2.1.2.1, hT0_pos, hT0_le]
    have hlam_le2 : (B K).lam ≤ 2 := by nlinarith only [hidK.1.2.1, hInvK.1, hInvK.2.1, hT0_pos, hT0_le]
    have ht1 : (P_term : ℝ) * (B K).lam * ((B K).w + η K) / (B K).d ≤ 4 * (w : ℝ) * T0 := by
      have hnum_nn : 0 ≤ (P_term : ℝ) * (B K).lam * ((B K).w + η K) :=
        mul_nonneg (mul_nonneg (Nat.cast_nonneg _) (bentCut_lam_pos (B K)).le)
          (by linarith only [hidK.2.2.2.1.2.2.1, hInvK.2.2.2.2.2.2.2.2.2.2.2.1])
      refine (div_le_self hnum_nn hidK.2.2.2.1.1).trans ?_
      have h1 : (P_term : ℝ) * (B K).lam ≤ (w : ℝ) * 2 :=
        mul_le_mul hPl_w hlam_le2 (bentCut_lam_pos (B K)).le (Nat.cast_nonneg _)
      have h2 : ((P_term : ℝ) * (B K).lam) * ((B K).w + η K) ≤ ((w : ℝ) * 2) * (2 * T0) :=
        mul_le_mul h1 hwη (by linarith only [hidK.2.2.2.1.2.2.1, hInvK.2.2.2.2.2.2.2.2.2.2.2.1]) (by positivity)
      linarith only [h2]
    have ht2 : (J_s : ℝ) * (B K).c0 ≤ 25 / T0 := by
      have hMK_le : (M K : ℝ) ≤ 12 / T0 ^ 2 := by
        have hqK : (1 / 3 : ℝ) * T0 ^ 2 ≤ (B K).q := by nlinarith only [hidK.2.2.1.1, hInvK.1, hT0_pos]
        calc (M K : ℝ) ≤ 4 / (B K).q := hInvK.2.2.2.2.2.2.2.1
          _ ≤ 4 / ((1 / 3 : ℝ) * T0 ^ 2) := div_le_div_of_nonneg_left (by norm_num) (by positivity) hqK
          _ = 12 / T0 ^ 2 := by field_simp [hT0_pos.ne']; ring
      have hJs_le : (J_s : ℝ) ≤ 12 / T0 ^ 2 := le_trans (by exact_mod_cast hJs_lt_MK.le) hMK_le
      have h1 : (J_s : ℝ) * (B K).c0 ≤ (12 / T0 ^ 2) * (2 * T0) :=
        mul_le_mul hJs_le hc0K_le hc0K_nn (by positivity)
      have h2 : (12 / T0 ^ 2) * (2 * T0) = 24 / T0 := by field_simp [hT0_pos.ne']; ring
      have h24_25 : 24 / T0 ≤ 25 / T0 := div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
      linarith only [h1, h2, h24_25]
    have ht3 : ((B K).κ / (2 * (B K).Z ^ 2)) * ((P_term : ℝ) - (B K).Z * (J_s : ℝ)) ^ 2 ≤ 3 / T0 := by
      have hP1R : (1 : ℝ) ≤ (P_term : ℝ) := by exact_mod_cast hPterm_ge1
      have hfl1 : (J_s : ℝ) ≤ ((P_term : ℝ) - 1) / (B K).Z :=
        Nat.floor_le (div_nonneg (by linarith only [hP1R]) hidK.2.2.2.2.1.1.le)
      have hfl2 : ((P_term : ℝ) - 1) / (B K).Z < (J_s : ℝ) + 1 := Nat.lt_floor_add_one _
      have hdiff_nn : 0 ≤ (P_term : ℝ) - (B K).Z * (J_s : ℝ) := by
        have := (le_div_iff₀ hidK.2.2.2.2.1.1).mp hfl1; linarith only [this]
      have hdiff_le : (P_term : ℝ) - (B K).Z * (J_s : ℝ) ≤ (B K).Z + 1 := by
        have := (div_lt_iff₀ hidK.2.2.2.2.1.1).mp hfl2; linarith only [this]
      have hsq : ((P_term : ℝ) - (B K).Z * (J_s : ℝ)) ^ 2 ≤ 2 * ((B K).Z ^ 2 + 1) := by
        have h1 := pow_le_pow_left₀ hdiff_nn hdiff_le 2
        nlinarith only [h1, sq_nonneg ((B K).Z - 1)]
      have hκZ2 : (B K).κ / (B K).Z ^ 2 ≤ 2 * z := by
        rw [← hidK.2.2.2.2.1.2.2.2.2.2]
        have hlam2 : (B K).lam ^ 2 ≤ 2 := by rw [hidK.1.2.2]; nlinarith only [hInvK.1, hInvK.2.1, hT0_pos, hT0_le]
        calc z * (B K).lam ^ 2 / (B K).d ≤ z * 2 / 1 :=
              div_le_div₀ (by positivity) (by nlinarith only [hz_pos, hlam2]) one_pos hidK.2.2.2.1.1
          _ = 2 * z := by ring
      have hsplit : ((B K).κ / (2 * (B K).Z ^ 2)) * (2 * ((B K).Z ^ 2 + 1)) = (B K).κ + (B K).κ / (B K).Z ^ 2 := by
        have hZne : (B K).Z ≠ 0 := (bentCut_Z_pos (B K)).ne'
        field_simp [hZne]
      have hκ_nn : 0 ≤ (B K).κ := bentCut_κ_nonneg (B K)
      have hcoef_nn : 0 ≤ (B K).κ / (2 * (B K).Z ^ 2) := div_nonneg hκ_nn (by positivity)
      have h1 : ((B K).κ / (2 * (B K).Z ^ 2)) * ((P_term : ℝ) - (B K).Z * (J_s : ℝ)) ^ 2 ≤ (B K).κ + 2 * z := by
        calc _ ≤ ((B K).κ / (2 * (B K).Z ^ 2)) * (2 * ((B K).Z ^ 2 + 1)) :=
              mul_le_mul_of_nonneg_left hsq hcoef_nn
          _ = (B K).κ + (B K).κ / (B K).Z ^ 2 := hsplit
          _ ≤ (B K).κ + 2 * z := by linarith only [hκZ2]
      have h2 : (B K).κ + 2 * z ≤ 3 / T0 := by
        have : 3 * T0 ≤ 3 / T0 := by rw [le_div_iff₀ hT0_pos]; nlinarith only [hT0_pos, hT0_le]
        linarith only [hκK_hi, hz_le_T0, this, hT0_pos]
      linarith only [h1, h2]
    have h28 : 25 / T0 + 3 / T0 ≤ 30 / T0 := by
      have : 25 / T0 + 3 / T0 = 28 / T0 := by ring
      rw [this]; exact div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
    linarith only [ht1, ht2, ht3, h28]
  exact ⟨hLeft_cap, hRight_cap, hPart_def⟩

private theorem chunk_full_def_sum_le {T0 z χ' : ℝ} (w : ℕ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 100)
    (hz_pos : 0 < z) (hz_le_T : z ≤ 16 * T0 ^ 2) (hz_le_q : z ≤ 1 / 4) (_hz_le_T0 : z ≤ T0)
    (K : ℕ)
    (hInv_le_K : ∀ m ≤ K, chInv χ' z T0 hT0_pos hz_pos hz_le_q m ∧ chC χ' z T0 hT0_pos hz_pos hz_le_q m ≤ (w : ℝ))
    (hK_bound : (K : ℝ) ≤ 4 * (w : ℝ) * z) :
    let C := chC χ' z T0 hT0_pos hz_pos hz_le_q
    let T := chT χ' z T0 hT0_pos hz_pos hz_le_q
    let M := chM χ' z T0 hT0_pos hz_pos hz_le_q
    let Y := chY χ' z T0 hT0_pos hz_pos hz_le_q
    let P_full := chPFull χ' z T0 hT0_pos hz_pos hz_le_q
    (∑ m : Fin K,
      (trapCutArea χ' z (C (m.val + 1)) (T (m.val + 1)) - trapCutArea χ' z (C m.val) (T m.val) -
        (Y m.val : ℝ) * ((C (m.val + 1) - C m.val) - (1 / 2 : ℝ) * (T (m.val + 1) - T m.val) * (Y m.val : ℝ)) -
        (M m.val : ℝ) * (P_full m.val : ℝ))) ≤
      400 * ((w : ℝ) * z / T0 + (w : ℝ) * T0) := by
  let st : ℕ → ℝ × ℝ × ℕ := chainState χ' z T0 hT0_pos hz_pos hz_le_q
  let C : ℕ → ℝ := fun m => (st m).1
  let T : ℕ → ℝ := fun m => (st m).2.1
  let N : ℕ → ℕ := fun m => (st m).2.2
  let B : (m : ℕ) → BentCutParams (clampT T0 (T m)) z := fun m =>
    mkBentCutParams (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q
  let r : ℕ → ℝ := fun m => (χ' + z * C m - (B m).w) / (B m).d
  let M : ℕ → ℕ := fun m => Nat.ceil (((N m : ℝ) - r m) / (B m).q)
  let Y : ℕ → ℕ := fun m => N m - M m
  let s : ℕ → ℝ := fun m => C m - clampT T0 (T m) * (Y m : ℝ)
  let P_full : ℕ → ℕ := fun m => Nat.floor ((M m : ℝ) * (B m).Z)
  let η : ℕ → ℝ := fun m => (χ' - (Y m : ℝ)) + z * s m - (M m : ℝ) * (B m).a * (B m).d - (B m).w
  have heach : ∀ m : Fin K,
      trapCutArea χ' z (C (m.val + 1)) (T (m.val + 1)) - trapCutArea χ' z (C m.val) (T m.val) -
        (Y m.val : ℝ) * ((C (m.val + 1) - C m.val) - (1 / 2 : ℝ) * (T (m.val + 1) - T m.val) * (Y m.val : ℝ)) -
        (M m.val : ℝ) * (P_full m.val : ℝ) ≤ 90 * (1 / T0 + T0 / z) := fun m => by
    have hm := (hInv_le_K m.val m.isLt.le).1
    have hm1 := (hInv_le_K (m.val + 1) m.isLt).1
    have hTc_m : clampT T0 (T m.val) = T m.val :=
      clampT_eq_self (by linarith) (by linarith [hm.1]) (by linarith [hm.2.1])
    have hsm_def : s m.val = C m.val - T m.val * (Y m.val : ℝ) := by
      dsimp only [s]; exact congrArg (fun t => C m.val - t * (Y m.val : ℝ)) hTc_m
    have hT'_nn : 0 ≤ (B m.val).T' := by change 0 ≤ T (m.val + 1); linarith only [hm1.1, hT0_pos]
    have hid_area := trapCutArea_full_block_identity_at (χ := χ') (C := C m.val)
      (clampT_pos hT0_pos (T m.val)) (clampT_le (T m.val))
      hz_pos hz_le_q hTc_m (Y m.val) (M m.val) (P_full m.val) hT'_nn
    have hPabs : |(P_full m.val : ℝ) - (M m.val : ℝ) * (B m.val).Z| ≤ 1 := by
      have h1 : (P_full m.val : ℝ) ≤ (M m.val : ℝ) * (B m.val).Z :=
        Nat.floor_le (mul_nonneg (Nat.cast_nonneg (M m.val)) (bentCut_Z_pos (B m.val)).le)
      have h2 : (M m.val : ℝ) * (B m.val).Z - 1 < (P_full m.val : ℝ) := by
        dsimp only [P_full]; linarith only [Nat.lt_floor_add_one ((M m.val : ℝ) * (B m.val).Z)]
      rw [abs_le]; exact ⟨by linarith only [h2], by linarith only [h1]⟩
    have hdef := (bentCutBlock_full_area_deficit_le_at (_s := s m.val) (η := η m.val)
      (clampT_pos hT0_pos (T m.val)) (clampT_le (T m.val))
      hz_pos hz_le_q hTc_m (by nlinarith only [hz_le_T, hm.1, hT0_pos, hT0_le] : z ≤ T m.val)
      (M m.val) (P_full m.val)
      (by change T m.val / 2 ≤ T (m.val + 1); linarith only [hm1.1, hm.2.1, hT0_pos])
      hm.2.2.2.2.2.2.2.1 hm.2.2.2.2.2.2.2.2.2.2.2.1
      (by
        have hqd : 0 ≤ (B m.val).q * (B m.val).d := mul_nonneg (bentCut_q_pos _).le (bentCut_d_pos _).le
        linarith only [hm.2.2.2.2.2.2.2.2.2.2.2.2.1, hqd])
      hPabs).2
    have h80_90 : 80 * (1 / T m.val + T m.val / z) ≤ 90 * (1 / T0 + T0 / z) := by
      have h1 : 1 / T m.val ≤ (100 / 99 : ℝ) * (1 / T0) := by
        rw [show (100 / 99 : ℝ) * (1 / T0) = 1 / ((99 / 100 : ℝ) * T0) by ring]
        exact div_le_div_of_nonneg_left zero_le_one (by positivity) hm.1
      have h2 : T m.val / z ≤ T0 / z := div_le_div_of_nonneg_right hm.2.1 hz_pos.le
      have hnn1 : 0 ≤ 1 / T0 := by positivity
      have hnn2 : 0 ≤ T0 / z := by positivity
      linarith only [h1, h2, hnn1, hnn2]
    have hT1e : T (m.val + 1) = (B m.val).T' := rfl
    have hC1e : C (m.val + 1) = (C m.val - T m.val * (Y m.val : ℝ)) + (P_full m.val : ℝ) + (B m.val).c0 + (B m.val).T' * (Y m.val : ℝ) := by
      rw [← hsm_def]; rfl
    have hηm_eq : (χ' - (Y m.val : ℝ)) + z * (C m.val - T m.val * (Y m.val : ℝ)) -
        (M m.val : ℝ) * (B m.val).a * (B m.val).d - (B m.val).w = η m.val := by
      dsimp only [η]; rw [hsm_def]
    dsimp only at hid_area hdef
    rw [hηm_eq] at hid_area
    rw [hT1e, hC1e]; linarith only [hid_area, hdef, h80_90]
  calc _ ≤ ∑ _m : Fin K, (90 * (1 / T0 + T0 / z)) := Finset.sum_le_sum fun m _ => heach m
    _ = (K : ℝ) * (90 * (1 / T0 + T0 / z)) := by simp
    _ ≤ (4 * (w : ℝ) * z) * (90 * (1 / T0 + T0 / z)) :=
        mul_le_mul_of_nonneg_right hK_bound (by positivity)
    _ = 360 * ((w : ℝ) * z / T0 + (w : ℝ) * T0) := by field_simp [hz_pos.ne', hT0_pos.ne']; ring
    _ ≤ 400 * ((w : ℝ) * z / T0 + (w : ℝ) * T0) := by
        have hnn : 0 ≤ (w : ℝ) * z / T0 + (w : ℝ) * T0 := by positivity
        linarith only [hnn]

private theorem chunk_fin_sum_split {K : ℕ} (hK1 : 1 ≤ K) (f : Fin (K + 1) → ℝ) :
    ∑ m : Fin (K + 1), f m =
      f ⟨0, by omega⟩ +
      (∑ m ∈ (Finset.univ : Finset (Fin K)).erase ⟨0, hK1⟩, f m.castSucc) +
      f ⟨K, by omega⟩ := by
  rw [Fin.sum_univ_castSucc]
  have h0m : (⟨0, hK1⟩ : Fin K) ∈ (Finset.univ : Finset (Fin K)) := Finset.mem_univ _
  rw [← Finset.add_sum_erase _ _ h0m]
  have h0 : (⟨0, hK1⟩ : Fin K).castSucc = (⟨0, by omega⟩ : Fin (K + 1)) := rfl
  have hK : Fin.last K = (⟨K, by omega⟩ : Fin (K + 1)) := rfl
  rw [h0, hK]

private theorem chunk_finK_sum_split {K : ℕ} (hK1 : 1 ≤ K) (g : Fin K → ℝ) :
    ∑ m : Fin K, g m =
      g ⟨0, hK1⟩ + ∑ m ∈ (Finset.univ : Finset (Fin K)).erase ⟨0, hK1⟩, g m := by
  have h0m : (⟨0, hK1⟩ : Fin K) ∈ (Finset.univ : Finset (Fin K)) := Finset.mem_univ _
  rw [← Finset.add_sum_erase _ _ h0m]

private theorem chunk_fin_telescope (K : ℕ) (f : ℕ → ℝ) :
    ∑ m : Fin K, (f (m.val + 1) - f m.val) = f K - f 0 := by
  induction K with
  | zero => simp
  | succ n ihn =>
    rw [Fin.sum_univ_castSucc]
    simp only [Fin.val_castSucc, Fin.val_last]
    rw [ihn]; ring

private theorem chunk_Y_le_chi {T0 z χ' : ℝ} (w : ℕ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 100)
    (hz_pos : 0 < z) (hz_le_T : z ≤ 16 * T0 ^ 2) (hz_le_q : z ≤ 1 / 4)
    (hχ_lo : 20 / T0 ^ 2 ≤ χ') (hw_le : (w : ℝ) ≤ 1 / (200 * T0 ^ 3))
    (j : ℕ) (hjI : chInv χ' z T0 hT0_pos hz_pos hz_le_q j)
    (hCjw : chC χ' z T0 hT0_pos hz_pos hz_le_q j ≤ (w : ℝ)) :
    (chY χ' z T0 hT0_pos hz_pos hz_le_q j : ℝ) ≤ χ' := by
  let st : ℕ → ℝ × ℝ × ℕ := chainState χ' z T0 hT0_pos hz_pos hz_le_q
  let C : ℕ → ℝ := fun m => (st m).1
  let T : ℕ → ℝ := fun m => (st m).2.1
  let N : ℕ → ℕ := fun m => (st m).2.2
  let B : (m : ℕ) → BentCutParams (clampT T0 (T m)) z := fun m =>
    mkBentCutParams (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q
  let r : ℕ → ℝ := fun m => (χ' + z * C m - (B m).w) / (B m).d
  let M : ℕ → ℕ := fun m => Nat.ceil (((N m : ℝ) - r m) / (B m).q)
  let Y : ℕ → ℕ := fun m => N m - M m
  let H_left : ℕ := Nat.floor χ'
  have hTcj : clampT T0 (T j) = T j := clampT_eq_self (by linarith) (by linarith [hjI.1]) (by linarith [hjI.2.1])
  have hYj_cast : (Y j : ℝ) = (N j : ℝ) - (M j : ℝ) := by
    dsimp only [Y]; exact Nat.cast_sub hjI.2.2.2.2.2.2.2.2.1
  have hNrj := hjI.2.2.2.2.1
  have hNr_hi : (N j : ℝ) - r j ≤ 3 := by split_ifs at hNrj <;> linarith [hNrj.2]
  have hMj_ge : 1 / T0 ^ 2 ≤ (M j : ℝ) := by
    have hidj := bentCut_identities_at (clampT_pos hT0_pos (T j)) (clampT_le (T j)) hz_pos hz_le_q hTcj
    have hq_hi : (B j).q ≤ (1 / 2 : ℝ) * T0 ^ 2 := by nlinarith only [hidj.2.2.1.2, hjI.1, hjI.2.1, hT0_pos]
    have hq_pos : 0 < (B j).q := bentCut_q_pos (B j)
    have h1 : 1 / T0 ^ 2 ≤ 1 / (2 * (B j).q) :=
      div_le_div_of_nonneg_left zero_le_one (by positivity) (by linarith only [hq_hi])
    linarith only [h1, hjI.2.2.2.2.2.2.1]
  have hrj_le : r j ≤ χ' + (2 / 25 : ℝ) / T0 := by
    dsimp only [r]
    have hidj := bentCut_identities_at (clampT_pos hT0_pos (T j)) (clampT_le (T j)) hz_pos hz_le_q hTcj
    have hC0_nn' : 0 ≤ C 0 := by change 0 ≤ T0 * (H_left : ℝ) + 30 / T0; positivity
    have hCj_nn : 0 ≤ C j := by linarith only [hjI.2.2.2.1, hC0_nn']
    have hzw' : z * C j ≤ (2 / 25 : ℝ) / T0 := by
      have h1 : z * C j ≤ (16 * T0 ^ 2) * (1 / (200 * T0 ^ 3)) :=
        mul_le_mul hz_le_T (hCjw.trans hw_le) hCj_nn (by positivity)
      have h2 : (16 * T0 ^ 2) * (1 / (200 * T0 ^ 3)) = (2 / 25 : ℝ) / T0 := by
        field_simp [hT0_pos.ne']; ring
      linarith only [h1, h2]
    have hnum_nn : 0 ≤ χ' + z * C j - (B j).w := by
      have hwj : (B j).w ≤ T0 := by linarith only [hidj.2.2.2.1.2.2.2, hjI.2.1]
      have h1 : T0 ≤ 20 / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
      nlinarith only [hχ_lo, hz_pos, hCj_nn, hwj, h1]
    exact (div_le_self hnum_nn hidj.2.2.2.1.1).trans (by linarith only [hzw', hidj.2.2.2.1.2.2.1])
  have hgap : (2 / 25 : ℝ) / T0 + 3 ≤ 1 / T0 ^ 2 := by
    have h1 : (2 / 25 : ℝ) / T0 ≤ (1 / 2 : ℝ) / T0 ^ 2 := by
      rw [div_le_div_iff₀ hT0_pos (by positivity)]; nlinarith only [hT0_pos, hT0_le]
    have h2 : (3 : ℝ) ≤ (1 / 2 : ℝ) / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
    have hhalf : (1 / 2 : ℝ) / T0 ^ 2 + (1 / 2 : ℝ) / T0 ^ 2 = 1 / T0 ^ 2 := by ring
    linarith only [h1, h2, hhalf]
  linarith only [hYj_cast, hNr_hi, hrj_le, hgap, hMj_ge]

private theorem chunk_cut_mono
    (K : ℕ) (hK1 : 1 ≤ K) (w : ℕ) (T0 : ℝ) (hT0_pos : 0 < T0)
    (C T : ℕ → ℝ) (Bst Sst : Fin (K + 2) → ℝ)
    (hBst_0 : ∀ i : Fin (K + 2), i.val = 0 → Bst i = 0)
    (hBst_K1 : ∀ i : Fin (K + 2), i.val = K + 1 → Bst i = (w : ℝ))
    (hBst_mid : ∀ i : Fin (K + 2), i.val ≠ 0 → i.val ≠ K + 1 → Bst i = C i.val)
    (hSst_0 : ∀ i : Fin (K + 2), i.val = 0 → Sst i = 0)
    (hSst_K1 : ∀ i : Fin (K + 2), i.val = K + 1 → Sst i = 0)
    (hSst_mid : ∀ i : Fin (K + 2), i.val ≠ 0 → i.val ≠ K + 1 → Sst i = T i.val)
    (hC1_ge : 30 / T0 ≤ C 1) (hT1_le : T 1 ≤ T0)
    (hCKw : C K ≤ (w : ℝ)) (hTK_pos : 0 < T K)
    (hMid : ∀ a : ℕ, 1 ≤ a → a < K → C a ≤ C (a + 1) ∧ T (a + 1) ≤ T a) :
    ∀ (i j : Fin (K + 2)) (y : ℝ), i.val ≤ j.val → 0 ≤ y → y ≤ 25 / T0 ^ 2 →
      Bst i - Sst i * y ≤ Bst j - Sst j * y := by
  intro i j y hij hy0 hy25
  have hstep : ∀ (a : ℕ) (ha : a < K + 1),
      Bst ⟨a, by omega⟩ - Sst ⟨a, by omega⟩ * y ≤ Bst ⟨a + 1, by omega⟩ - Sst ⟨a + 1, by omega⟩ * y := by
    intro a ha
    by_cases ha0 : a = 0
    · subst ha0
      have hL : Bst ⟨0, by omega⟩ - Sst ⟨0, by omega⟩ * y = 0 := by
        rw [hBst_0 ⟨0, by omega⟩ rfl, hSst_0 ⟨0, by omega⟩ rfl]; ring
      have hR : Bst ⟨1, by omega⟩ - Sst ⟨1, by omega⟩ * y = C 1 - T 1 * y := by
        rw [hBst_mid ⟨1, by omega⟩ Nat.one_ne_zero (by change 1 ≠ K + 1; omega),
          hSst_mid ⟨1, by omega⟩ Nat.one_ne_zero (by change 1 ≠ K + 1; omega)]
      rw [hL, hR]
      have hT1y : T 1 * y ≤ 25 / T0 := by
        have h1 : T 1 * y ≤ T0 * (25 / T0 ^ 2) := mul_le_mul hT1_le hy25 hy0 hT0_pos.le
        have h2 : T0 * (25 / T0 ^ 2) = 25 / T0 := by field_simp [hT0_pos.ne']
        linarith only [h1, h2]
      have h25_30 : 25 / T0 ≤ 30 / T0 := div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
      linarith only [hC1_ge, hT1y, h25_30]
    · by_cases haK : a = K
      · have hL : Bst ⟨a, by omega⟩ - Sst ⟨a, by omega⟩ * y = C K - T K * y := by
          rw [hBst_mid ⟨a, by omega⟩ ha0 (by change a ≠ K + 1; omega),
            hSst_mid ⟨a, by omega⟩ ha0 (by change a ≠ K + 1; omega)]
          change C a - T a * y = C K - T K * y; rw [haK]
        have hR : Bst ⟨a + 1, by omega⟩ - Sst ⟨a + 1, by omega⟩ * y = (w : ℝ) := by
          rw [hBst_K1 ⟨a + 1, by omega⟩ (by change a + 1 = K + 1; omega),
            hSst_K1 ⟨a + 1, by omega⟩ (by change a + 1 = K + 1; omega)]; ring
        rw [hL, hR]; nlinarith only [hCKw, hTK_pos, hy0]
      · have hL : Bst ⟨a, by omega⟩ - Sst ⟨a, by omega⟩ * y = C a - T a * y := by
          rw [hBst_mid ⟨a, by omega⟩ ha0 (by change a ≠ K + 1; omega),
            hSst_mid ⟨a, by omega⟩ ha0 (by change a ≠ K + 1; omega)]
        have hR : Bst ⟨a + 1, by omega⟩ - Sst ⟨a + 1, by omega⟩ * y = C (a + 1) - T (a + 1) * y := by
          rw [hBst_mid ⟨a + 1, by omega⟩ (by change a + 1 ≠ 0; omega) (by change a + 1 ≠ K + 1; omega),
            hSst_mid ⟨a + 1, by omega⟩ (by change a + 1 ≠ 0; omega) (by change a + 1 ≠ K + 1; omega)]
        rw [hL, hR]
        rcases hMid a (by omega) (by omega) with ⟨hC, hT⟩
        nlinarith only [hC, hT, hy0]
  have hind : ∀ d : ℕ, ∀ (a : ℕ) (ha : a + d < K + 2),
      Bst ⟨a, by omega⟩ - Sst ⟨a, by omega⟩ * y ≤ Bst ⟨a + d, ha⟩ - Sst ⟨a + d, ha⟩ * y := by
    intro d
    induction d with
    | zero => intro a _; exact le_rfl
    | succ d ihd =>
      intro a ha
      exact (ihd a (by omega)).trans (hstep (a + d) (by omega))
  have hi_eq : (⟨i.val, by omega⟩ : Fin (K + 2)) = i := Fin.ext rfl
  have hj_eq : (⟨i.val + (j.val - i.val), by omega⟩ : Fin (K + 2)) = j :=
    Fin.ext (by change i.val + (j.val - i.val) = j.val; omega)
  have h := hind (j.val - i.val) i.val (by omega)
  rwa [hi_eq, hj_eq] at h

private theorem chunk_lower_area_identity
    (K : ℕ) (hK1 : 1 ≤ K) (w : ℕ)
    (C T : ℕ → ℝ) (Y : ℕ → ℕ) (hY10 : Y 1 ≤ Y 0)
    (lamP C_hi : ℝ) (hChi : C_hi = C K + lamP)
    (Bst Sst : Fin (K + 2) → ℝ) (Yst : Fin (K + 1) → ℕ)
    (hBst_0 : ∀ i : Fin (K + 2), i.val = 0 → Bst i = 0)
    (hBst_K1 : ∀ i : Fin (K + 2), i.val = K + 1 → Bst i = (w : ℝ))
    (hBst_mid : ∀ i : Fin (K + 2), i.val ≠ 0 → i.val ≠ K + 1 → Bst i = C i.val)
    (hSst_0 : ∀ i : Fin (K + 2), i.val = 0 → Sst i = 0)
    (hSst_K1 : ∀ i : Fin (K + 2), i.val = K + 1 → Sst i = 0)
    (hSst_mid : ∀ i : Fin (K + 2), i.val ≠ 0 → i.val ≠ K + 1 → Sst i = T i.val)
    (hYst_0 : ∀ m : Fin (K + 1), m.val = 0 → Yst m = Y 1)
    (hYst_pos : ∀ m : Fin (K + 1), m.val ≠ 0 → Yst m = Y m.val) :
    (∑ m : Fin (K + 1),
      (Yst m : ℝ) * ((Bst m.succ - Bst m.castSucc) - (1 / 2 : ℝ) * (Sst m.succ - Sst m.castSucc) * (Yst m : ℝ))) +
    rightTrapezoidArea (C 1 - T 1 * (Y 0 : ℝ)) (T 1) ((Y 0 - Y 1 : ℕ) : ℝ) =
    (Y 0 : ℝ) * (C 0 - (1 / 2 : ℝ) * T 0 * (Y 0 : ℝ)) +
    (∑ m : Fin K, (Y m.val : ℝ) * ((C (m.val + 1) - C m.val) - (1 / 2 : ℝ) * (T (m.val + 1) - T m.val) * (Y m.val : ℝ))) +
    lamP * (Y K : ℝ) +
    (Y K : ℝ) * (((w : ℝ) - C_hi) + (1 / 2 : ℝ) * T K * (Y K : ℝ)) := by
  let fL : Fin (K + 1) → ℝ := fun m =>
    (Yst m : ℝ) * ((Bst m.succ - Bst m.castSucc) - (1 / 2 : ℝ) * (Sst m.succ - Sst m.castSucc) * (Yst m : ℝ))
  let gL : Fin K → ℝ := fun m =>
    (Y m.val : ℝ) * ((C (m.val + 1) - C m.val) - (1 / 2 : ℝ) * (T (m.val + 1) - T m.val) * (Y m.val : ℝ))
  have hmid_eq :
      ∑ m ∈ (Finset.univ : Finset (Fin K)).erase ⟨0, hK1⟩, fL m.castSucc =
      ∑ m ∈ (Finset.univ : Finset (Fin K)).erase ⟨0, hK1⟩, gL m := by
    refine Finset.sum_congr rfl fun m hm => ?_
    have hm0 : m.val ≠ 0 := fun hv => (Finset.mem_erase.mp hm).1 (Fin.ext hv)
    have hmK : m.val < K := m.isLt
    dsimp only [fL, gL]
    rw [hBst_mid m.castSucc.castSucc (by simp only [Fin.val_castSucc]; exact hm0) (by simp only [Fin.val_castSucc]; omega),
      hBst_mid m.castSucc.succ (by simp only [Fin.val_succ, Fin.val_castSucc]; omega) (by simp only [Fin.val_succ, Fin.val_castSucc]; omega),
      hSst_mid m.castSucc.castSucc (by simp only [Fin.val_castSucc]; exact hm0) (by simp only [Fin.val_castSucc]; omega),
      hSst_mid m.castSucc.succ (by simp only [Fin.val_succ, Fin.val_castSucc]; omega) (by simp only [Fin.val_succ, Fin.val_castSucc]; omega),
      hYst_pos m.castSucc (by simp only [Fin.val_castSucc]; exact hm0)]
    simp only [Fin.val_castSucc, Fin.val_succ]
  have hf0 : fL ⟨0, by omega⟩ = (Y 1 : ℝ) * (C 1 - (1 / 2 : ℝ) * T 1 * (Y 1 : ℝ)) := by
    dsimp only [fL]
    rw [hBst_0 (⟨0, by omega⟩ : Fin (K + 1)).castSucc rfl,
      hSst_0 (⟨0, by omega⟩ : Fin (K + 1)).castSucc rfl,
      hBst_mid (⟨0, by omega⟩ : Fin (K + 1)).succ (by simp only [Fin.val_succ]; omega) (by simp only [Fin.val_succ]; omega),
      hSst_mid (⟨0, by omega⟩ : Fin (K + 1)).succ (by simp only [Fin.val_succ]; omega) (by simp only [Fin.val_succ]; omega),
      hYst_0 ⟨0, by omega⟩ rfl]
    simp only [Fin.val_succ, zero_add]; ring
  have hfK : fL ⟨K, by omega⟩ = (Y K : ℝ) * (((w : ℝ) - C K) + (1 / 2 : ℝ) * T K * (Y K : ℝ)) := by
    dsimp only [fL]
    rw [hBst_mid (⟨K, by omega⟩ : Fin (K + 1)).castSucc (by simp only [Fin.val_castSucc]; omega) (by simp only [Fin.val_castSucc]; omega),
      hSst_mid (⟨K, by omega⟩ : Fin (K + 1)).castSucc (by simp only [Fin.val_castSucc]; omega) (by simp only [Fin.val_castSucc]; omega),
      hBst_K1 (⟨K, by omega⟩ : Fin (K + 1)).succ rfl,
      hSst_K1 (⟨K, by omega⟩ : Fin (K + 1)).succ rfl,
      hYst_pos ⟨K, by omega⟩ (by dsimp; omega)]
    simp only [Fin.val_castSucc]; ring
  have hwall01_eq : rightTrapezoidArea (C 1 - T 1 * (Y 0 : ℝ)) (T 1) ((Y 0 - Y 1 : ℕ) : ℝ) =
      ((Y 0 : ℝ) - (Y 1 : ℝ)) * (C 1 - (1 / 2 : ℝ) * T 1 * ((Y 0 : ℝ) + (Y 1 : ℝ))) := by
    unfold rightTrapezoidArea; rw [Nat.cast_sub hY10]; ring
  have h0_magic : fL ⟨0, by omega⟩ + rightTrapezoidArea (C 1 - T 1 * (Y 0 : ℝ)) (T 1) ((Y 0 - Y 1 : ℕ) : ℝ) =
      (Y 0 : ℝ) * (C 0 - (1 / 2 : ℝ) * T 0 * (Y 0 : ℝ)) + gL ⟨0, hK1⟩ := by
    rw [hf0, hwall01_eq]; dsimp only [gL]; ring
  have hK_magic : fL ⟨K, by omega⟩ = lamP * (Y K : ℝ) +
      (Y K : ℝ) * (((w : ℝ) - C_hi) + (1 / 2 : ℝ) * T K * (Y K : ℝ)) := by
    rw [hfK, hChi]; ring
  change (∑ m : Fin (K + 1), fL m) + _ = _ + (∑ m : Fin K, gL m) + _ + _
  rw [chunk_fin_sum_split hK1 fL, chunk_finK_sum_split hK1 gL, hmid_eq]
  linarith only [h0_magic, hK_magic]

theorem packTrapezoidChunk {T0 z χ' E_wall : ℝ} (w : ℕ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 100)
    (hz_pos : 0 < z) (hz_le_T : z ≤ 16 * T0 ^ 2) (hT3_le : T0 ^ 3 ≤ z / 20)
    (hχ_lo : 20 / T0 ^ 2 ≤ χ') (hχ_hi : χ' ≤ 20 / T0 ^ 2 + 1)
    (hw_le : (w : ℝ) ≤ 1 / (200 * T0 ^ 3))
    (hEw_nn : 0 ≤ E_wall) (hO : WallOracle T0 E_wall) :
    ∃ P : RegionPacking (rightTrapezoid χ' z (w : ℝ)),
      rightTrapezoidArea χ' z (w : ℝ) - (P.card : ℝ) ≤
        50000 * ((w : ℝ) * T0 + (w : ℝ) * z / T0 + 1 / T0 + E_wall) := by
  have hz_le_q : z ≤ 1 / 4 := by nlinarith
  have hz_le_T0 : z ≤ T0 := by nlinarith
  have hχ_nn : 0 ≤ χ' := by
    have : 0 ≤ 20 / T0 ^ 2 := by positivity
    linarith
  -- Case 1: Narrow chunk `w ≤ 200 / T0` -> depth-0 axis-aligned grid suffices!
  by_cases hw_small : (w : ℝ) ≤ 200 / T0
  · rcases gridRightTrapezoid_pack χ' z w hχ_nn hz_pos.le with ⟨P, hP⟩
    refine ⟨P, hP.trans ?_⟩
    have h1 : (1 + z / 2) * (w : ℝ) ≤ 2 * (w : ℝ) := by
      have : (0 : ℝ) ≤ (w : ℝ) := Nat.cast_nonneg _; nlinarith
    have h2 : 2 * (w : ℝ) ≤ 400 * (1 / T0) := by
      calc 2 * (w : ℝ) ≤ 2 * (200 / T0) := by linarith
        _ = 400 * (1 / T0) := by ring
    have hnn1 : 0 ≤ (w : ℝ) * T0 := by positivity
    have hnn2 : 0 ≤ (w : ℝ) * z / T0 := by positivity
    have hnn3 : 0 ≤ 1 / T0 := by positivity
    linarith
  · -- Case 2: Wide chunk `200 / T0 < w ≤ 1 / (200 * T0^3)` -> deterministic `η`-controlled chain!
    push Not at hw_small
    let st : ℕ → ℝ × ℝ × ℕ := chainState χ' z T0 hT0_pos hz_pos hz_le_q
    let C : ℕ → ℝ := fun m => (st m).1
    let T : ℕ → ℝ := fun m => (st m).2.1
    let N : ℕ → ℕ := fun m => (st m).2.2
    let B : (m : ℕ) → BentCutParams (clampT T0 (T m)) z := fun m =>
      mkBentCutParams (clampT_pos hT0_pos (T m)) (clampT_le (T m)) hz_pos hz_le_q
    let r : ℕ → ℝ := fun m => (χ' + z * C m - (B m).w) / (B m).d
    let M : ℕ → ℕ := fun m => Nat.ceil (((N m : ℝ) - r m) / (B m).q)
    let Y : ℕ → ℕ := fun m => N m - M m
    let s : ℕ → ℝ := fun m => C m - clampT T0 (T m) * (Y m : ℝ)
    let P_full : ℕ → ℕ := fun m => Nat.floor ((M m : ℝ) * (B m).Z)
    let η : ℕ → ℝ := fun m => (χ' - (Y m : ℝ)) + z * s m - (M m : ℝ) * (B m).a * (B m).d - (B m).w
    have hHleft_le : (Nat.floor χ' : ℝ) ≤ χ' := Nat.floor_le hχ_nn
    rcases chunk_chain_props w hT0_pos hT0_le hz_pos hz_le_T hT3_le hχ_lo hχ_hi hw_le hz_le_q hχ_nn hw_small with
      ⟨K, hK_not, hlt_K_fit, hInv_le_K, hK_bound, hY1_le_Y0, hC0_le51⟩
    have hY_step_bd : ∀ m : ℕ, 1 ≤ m → m < K →
        |(Y (m + 1) : ℝ) - (Y m : ℝ)| ≤ 100 * (1 + z / T0 ^ 2 + T0 / z) :=
      chunk_Y_step_bd w hT0_pos hT0_le hz_pos hT3_le hz_le_q K hInv_le_K
    -- =========================================================================
    -- Assemble all pieces of the chunk `rightTrapezoid χ' z w`!
    -- =========================================================================
    have hInvK := (hInv_le_K K le_rfl).1
    have hCKw := (hInv_le_K K le_rfl).2
    have hTcK : clampT T0 (T K) = T K :=
      clampT_eq_self (by linarith) (by linarith [hInvK.1]) (by linarith [hInvK.2.1])
    have hidK := bentCut_identities_at (clampT_pos hT0_pos (T K)) (clampT_le (T K)) hz_pos hz_le_q hTcK
    have hsK_def : s K = C K - T K * (Y K : ℝ) := by
      dsimp only [s]; exact congrArg (fun x => C K - x * (Y K : ℝ)) hTcK
    have hC0_le_w : C 0 ≤ (w : ℝ) := by
      have h51 : 51 / T0 ≤ 200 / T0 := div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
      linarith only [hC0_le51, h51, hw_small]
    -- Check `w - s K ≥ 33 / T0`!
    let P_term : ℕ := chPTerm χ' z T0 w hT0_pos hz_pos hz_le_q K
    let H_left : ℕ := Nat.floor χ'
    let J_s : ℕ := chJs χ' z T0 w hT0_pos hz_pos hz_le_q K
    let C_hi : ℝ := chChi χ' z T0 w hT0_pos hz_pos hz_le_q K
    let C_lo : ℝ := chClo χ' z T0 w hT0_pos hz_pos hz_le_q K
    let y_top_R : ℝ := chYTopR χ' z T0 w hT0_pos hz_pos hz_le_q K
    let H_R : ℕ := chHR χ' z T0 w hT0_pos hz_pos hz_le_q K
    rcases chunk_term_setup w hT0_pos hT0_le hz_pos hz_le_T hT3_le hχ_lo hχ_hi hw_le hz_le_q hχ_nn hw_small
        K hK_not hlt_K_fit hInv_le_K hC0_le51 with
      ⟨hκK_hi, hc0K_le, hc0K_nn, hPterm_ge1, hPterm_le_MZ, hPterm_le_avail, hPterm_ge_w41,
       hTK_pos, hTK'_lo, hTK'_le, hJs_lt_MK, hYK_Js_le_HR, hzw_le1, hChi_le_w, hC0_ge30, h25_30,
       hsK_nn, hChi_nn, hHR_le, hY0_le_Hleft⟩
    -- Build the left wall packing on `[Y 0, H_left]`
    have hHleft_le25 : ((H_left - Y 0 : ℕ) : ℝ) ≤ 25 / T0 ^ 2 := by
      have h1 : ((H_left - Y 0 : ℕ) : ℝ) ≤ (H_left : ℝ) := by exact_mod_cast Nat.sub_le H_left (Y 0)
      have h2 : (1 : ℝ) ≤ 1 / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
      have h21 : 20 / T0 ^ 2 + 1 / T0 ^ 2 ≤ 25 / T0 ^ 2 := by
        have : 20 / T0 ^ 2 + 1 / T0 ^ 2 = 21 / T0 ^ 2 := by ring
        rw [this]; exact div_le_div_of_nonneg_right (by norm_num) (by positivity)
      linarith only [h1, hHleft_le, hχ_hi, h2, h21]
    have hC0_wall : 20 / T0 ≤ C 0 - T 0 * (H_left : ℝ) := by
      change 20 / T0 ≤ (T0 * (H_left : ℝ) + 30 / T0) - T0 * (H_left : ℝ)
      have : 20 / T0 ≤ 30 / T0 := div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
      linarith only [this]
    rcases packLeftWall_of_oracle hO (Y 0) H_left hY0_le_Hleft hC0_wall
      (by change (1 / 2 : ℝ) * T0 ≤ T0; linarith) le_rfl hHleft_le25 with ⟨P_lwall, hP_lwall⟩
    -- Build the lower & upper right wall packings on `[Y K, Y K + J_s]` and `[Y K + J_s, H_R]`
    have hRlo_base : 20 / T0 ≤ (w : ℝ) - (C_lo - (B K).T' * (Y K : ℝ)) := by
      have heq : C_lo - (B K).T' * (Y K : ℝ) = s K + (P_term : ℝ) + (B K).c0 := by dsimp only [C_lo]; ring
      have h20_30 : 20 / T0 ≤ 30 / T0 := div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
      rw [heq]; linarith only [hPterm_le_avail, h20_30]
    have hRlo_L : ((Y K + J_s - Y K : ℕ) : ℝ) ≤ 25 / T0 ^ 2 := by
      rw [Nat.add_sub_cancel_left]
      have h1 : (J_s : ℝ) ≤ (H_R : ℝ) := by exact_mod_cast (by omega : J_s ≤ H_R)
      linarith only [h1, hHR_le]
    rcases packRightWall_of_oracle hO (Y K) (Y K + J_s) (Nat.le_add_right _ _)
      hRlo_base hTK'_lo hTK'_le hRlo_L with ⟨P_rwall_lo, hP_rwall_lo⟩
    have hRhi_base : 20 / T0 ≤ (w : ℝ) - (C_hi - T K * ((Y K + J_s : ℕ) : ℝ)) := by
      have hfl : ((P_term : ℝ) - 1) / (B K).Z < (J_s : ℝ) + 1 := Nat.lt_floor_add_one _
      have hPlt : (P_term : ℝ) - 1 < ((J_s : ℝ) + 1) * (B K).Z := (div_lt_iff₀ hidK.2.2.2.2.1.1).mp hfl
      have hPlam : (P_term : ℝ) * ((B K).lam - 1) ≤ ((J_s : ℝ) + 1) * (B K).κ + ((B K).lam - 1) := by
        have hPlt' : (P_term : ℝ) ≤ ((J_s : ℝ) + 1) * (B K).Z + 1 := by linarith only [hPlt]
        have h1 : (P_term : ℝ) * ((B K).lam - 1) ≤ (((J_s : ℝ) + 1) * (B K).Z + 1) * ((B K).lam - 1) :=
          mul_le_mul_of_nonneg_right hPlt' (by linarith only [hidK.1.1])
        have hκd : (B K).κ = ((B K).lam - 1) * (B K).Z := rfl
        rw [hκd]; linarith only [h1]
      have hdiff : C_hi - T K * ((Y K + J_s : ℕ) : ℝ) ≤ s K + (P_term : ℝ) + (B K).c0 := by
        dsimp only [C_hi]; rw [Nat.cast_add, hidK.2.2.2.2.2.2.1]
        have hJs_nn : (0 : ℝ) ≤ (J_s : ℝ) := Nat.cast_nonneg _
        have hκ_le_TK : (B K).κ ≤ T K := by linarith only [hκK_hi, hInvK.1, hT0_pos]
        nlinarith only [hPlam, hJs_nn, hκ_le_TK, hTK_pos]
      have h20_30 : 20 / T0 ≤ 30 / T0 := div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
      linarith only [hdiff, hPterm_le_avail, h20_30]
    have hRhi_L : ((H_R - (Y K + J_s) : ℕ) : ℝ) ≤ 25 / T0 ^ 2 := by
      have h1 : ((H_R - (Y K + J_s) : ℕ) : ℝ) ≤ (H_R : ℝ) := by exact_mod_cast Nat.sub_le H_R _
      linarith only [h1, hHR_le]
    rcases packRightWall_of_oracle hO (Y K + J_s) H_R hYK_Js_le_HR
      hRhi_base (by linarith only [hInvK.1, hT0_pos]) hInvK.2.1 hRhi_L with ⟨P_rwall_hi, hP_rwall_hi⟩
    -- Build the terminal block `K` packing via `bentCutBlock_pack`!
    have hTerm_pack := bentCutBlock_pack (clampT_pos hT0_pos (T K)) (clampT_le (T K))
      hz_pos hz_le_q (Y K) (M K) P_term hInvK.2.2.2.2.2.1 hPterm_ge1 hPterm_le_MZ
      hInvK.2.2.2.2.2.2.2.2.2.2.2.1
    rcases hTerm_pack with ⟨P_term_blk, hP_term_card⟩
    -- Build all `K` full blocks `m : Fin K` via `bentCutBlock_pack`!
    let fullBlk : ∀ m : Fin K,
        { P : RegionPacking
            {x : Fin 2 → ℝ | (Y m.val : ℝ) ≤ x 1 ∧ x 1 ≤ χ' + z * x 0 ∧
              s m.val ≤ x 0 + clampT T0 (T m.val) * (x 1 - (Y m.val : ℝ)) ∧
              x 0 + (B m.val).T' * (x 1 - (Y m.val : ℝ)) ≤ s m.val + (P_full m.val : ℝ) + (B m.val).c0 ∧
              ((Nat.floor (((P_full m.val : ℝ) - 1) / (B m.val).Z) : ℝ) < x 1 - (Y m.val : ℝ) →
                x 0 + clampT T0 (T m.val) * (x 1 - (Y m.val : ℝ)) ≤ s m.val + (P_full m.val : ℝ) * (B m.val).lam)} //
          P.card = M m.val * P_full m.val } := fun m =>
      have hm := (hInv_le_K m.val m.isLt.le).1
      have hPm_le_MZ : (P_full m.val : ℝ) ≤ (M m.val : ℝ) * (B m.val).Z :=
        Nat.floor_le (mul_nonneg (Nat.cast_nonneg (M m.val)) (bentCut_Z_pos (B m.val)).le)
      let ex := bentCutBlock_pack (clampT_pos hT0_pos (T m.val)) (clampT_le (T m.val))
        hz_pos hz_le_q (Y m.val) (M m.val) (P_full m.val) hm.2.2.2.2.2.1
        hm.2.2.2.2.2.2.2.2.2.2.2.2.2.1 hPm_le_MZ hm.2.2.2.2.2.2.2.2.2.2.2.1
      ⟨Classical.choose ex, Classical.choose_spec ex⟩
    -- Helper: containment of every full block `m : Fin K` in `rightTrapezoid χ' z w` and its slanted strip!
    have hFull_strip : ∀ (m : Fin K) (x : Fin 2 → ℝ),
        ((Y m.val : ℝ) ≤ x 1 ∧ x 1 ≤ χ' + z * x 0 ∧
          s m.val ≤ x 0 + clampT T0 (T m.val) * (x 1 - (Y m.val : ℝ)) ∧
          x 0 + (B m.val).T' * (x 1 - (Y m.val : ℝ)) ≤ s m.val + (P_full m.val : ℝ) + (B m.val).c0) →
        0 ≤ x 0 ∧ x 0 ≤ (w : ℝ) ∧ 0 ≤ x 1 ∧ x 1 ≤ χ' + z * x 0 ∧
          C m.val ≤ x 0 + T m.val * x 1 ∧ x 0 + T (m.val + 1) * x 1 ≤ C (m.val + 1) := by
      intro m x hx
      have hm := (hInv_le_K m.val m.isLt.le).1
      have hTc_m : clampT T0 (T m.val) = T m.val :=
        clampT_eq_self (by linarith) (by linarith [hm.1]) (by linarith [hm.2.1])
      have hCm_eq : x 0 + T m.val * x 1 ≥ C m.val := by
        have hsm : s m.val = C m.val - T m.val * (Y m.val : ℝ) := by
          dsimp only [s]; exact congrArg (fun t => C m.val - t * (Y m.val : ℝ)) hTc_m
        have h1 : s m.val ≤ x 0 + T m.val * (x 1 - (Y m.val : ℝ)) := by
          have := hx.2.2.1; rw [hTc_m] at this; exact this
        linarith only [hsm, h1]
      have hCm1_eq : x 0 + T (m.val + 1) * x 1 ≤ C (m.val + 1) := by
        have hT1e : T (m.val + 1) = (B m.val).T' := rfl
        have hC1e : C (m.val + 1) = s m.val + (P_full m.val : ℝ) + (B m.val).c0 + (B m.val).T' * (Y m.val : ℝ) := rfl
        rw [hT1e, hC1e]; linarith only [hx.2.2.2]
      have hTm1_nn : 0 ≤ T (m.val + 1) := by
        have hm1 := (hInv_le_K (m.val + 1) m.isLt).1; linarith only [hm1.1, hT0_pos]
      have hx1_nn : 0 ≤ x 1 := by linarith only [hx.1, Nat.cast_nonneg (α := ℝ) (Y m.val)]
      have hx0_le : x 0 ≤ (w : ℝ) := by
        have hCw := (hInv_le_K (m.val + 1) m.isLt).2
        nlinarith only [hCm1_eq, hCw, hTm1_nn, hx1_nn]
      have hx0_ge : 0 ≤ x 0 := by
        have hx1_le : x 1 ≤ χ' + z * (w : ℝ) := by nlinarith only [hx.2.1, hx0_le, hz_pos]
        have hC0_ge : T0 * (H_left : ℝ) + 30 / T0 ≤ C m.val := hm.2.2.2.1
        have hTm_le : T m.val ≤ T0 := hm.2.1
        have hT0_x1 : T m.val * x 1 ≤ T0 * ((H_left : ℝ) + 1 + 1 / T0 ^ 2) := by
          have h1 : x 1 ≤ (H_left : ℝ) + 1 + 1 / T0 ^ 2 := by
            have : χ' < (H_left : ℝ) + 1 := Nat.lt_floor_add_one χ'
            linarith only [hx1_le, this, hzw_le1]
          exact mul_le_mul hTm_le h1 hx1_nn hT0_pos.le
        have h2 : T0 * ((H_left : ℝ) + 1 + 1 / T0 ^ 2) = T0 * (H_left : ℝ) + T0 + 1 / T0 := by
          field_simp [hT0_pos.ne']
        have h3 : T0 ≤ 1 / T0 := by rw [le_div_iff₀ hT0_pos]; nlinarith only [hT0_pos, hT0_le]
        have h2_30 : 1 / T0 + 1 / T0 ≤ 30 / T0 := by
          have : 1 / T0 + 1 / T0 = 2 / T0 := by ring
          rw [this]; exact div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
        linarith only [hCm_eq, hC0_ge, hT0_x1, h2, h3, h2_30]
      exact ⟨hx0_ge, hx0_le, hx1_nn, hx.2.1, hCm_eq, hCm1_eq⟩
    -- Helper: containment of terminal block `K` in `rightTrapezoid χ' z w`!
    have hTerm_in_trap : ∀ x : Fin 2 → ℝ,
        ((Y K : ℝ) ≤ x 1 ∧ x 1 ≤ χ' + z * x 0 ∧
          s K ≤ x 0 + clampT T0 (T K) * (x 1 - (Y K : ℝ)) ∧
          x 0 + (B K).T' * (x 1 - (Y K : ℝ)) ≤ s K + (P_term : ℝ) + (B K).c0 ∧
          ((J_s : ℝ) < x 1 - (Y K : ℝ) → x 0 + clampT T0 (T K) * (x 1 - (Y K : ℝ)) ≤ s K + (P_term : ℝ) * (B K).lam)) →
        0 ≤ x 0 ∧ x 0 ≤ (w : ℝ) ∧ 0 ≤ x 1 ∧ x 1 ≤ χ' + z * x 0 ∧
          C K ≤ x 0 + T K * x 1 ∧ x 0 + (B K).T' * x 1 ≤ C_lo ∧
          ((Y K + J_s : ℕ) < x 1 → x 0 + T K * x 1 ≤ C_hi) := by
      intro x hx
      have hCK_ge : C K ≤ x 0 + T K * x 1 := by
        have h1 : s K ≤ x 0 + T K * (x 1 - (Y K : ℝ)) := by
          have := hx.2.2.1; rw [hTcK] at this; exact this
        linarith only [hsK_def, h1]
      have hClo_le : x 0 + (B K).T' * x 1 ≤ C_lo := by
        dsimp only [C_lo]; linarith only [hx.2.2.2.1]
      have hChi_le' : ((Y K + J_s : ℕ) : ℝ) < x 1 → x 0 + T K * x 1 ≤ C_hi := by
        intro hgt
        rw [Nat.cast_add] at hgt
        have h1 : x 0 + T K * (x 1 - (Y K : ℝ)) ≤ s K + (P_term : ℝ) * (B K).lam := by
          have := hx.2.2.2.2 (by linarith only [hgt])
          have heq : x 0 + clampT T0 (T K) * (x 1 - (Y K : ℝ)) = x 0 + T K * (x 1 - (Y K : ℝ)) :=
            congrArg (fun t => x 0 + t * (x 1 - (Y K : ℝ))) hTcK
          linarith only [this, heq]
        dsimp only [C_hi]; linarith only [h1]
      have hx1_nn : 0 ≤ x 1 := by linarith only [hx.1, Nat.cast_nonneg (α := ℝ) (Y K)]
      have hx0_le : x 0 ≤ (w : ℝ) := by
        have hClo_le_w : C_lo ≤ (w : ℝ) := by
          dsimp only [C_lo]
          have hTYK : (B K).T' * (Y K : ℝ) ≤ 25 / T0 := by
            have h1 : (B K).T' * (Y K : ℝ) ≤ T0 * (25 / T0 ^ 2) :=
              mul_le_mul hTK'_le hInvK.2.2.2.2.2.2.2.2.2.2.1 (Nat.cast_nonneg _) hT0_pos.le
            have h2 : T0 * (25 / T0 ^ 2) = 25 / T0 := by field_simp [hT0_pos.ne']
            linarith only [h1, h2]
          linarith only [hPterm_le_avail, hTYK, h25_30]
        nlinarith only [hClo_le, hClo_le_w, hTK'_lo, hT0_pos, hx1_nn]
      have hx0_ge : 0 ≤ x 0 := by
        have hx1_le : x 1 ≤ χ' + z * (w : ℝ) := by nlinarith only [hx.2.1, hx0_le, hz_pos]
        have hC0_ge : T0 * (H_left : ℝ) + 30 / T0 ≤ C K := hInvK.2.2.2.1
        have hT0_x1 : T K * x 1 ≤ T0 * ((H_left : ℝ) + 1 + 1 / T0 ^ 2) := by
          have h1 : x 1 ≤ (H_left : ℝ) + 1 + 1 / T0 ^ 2 := by
            have : χ' < (H_left : ℝ) + 1 := Nat.lt_floor_add_one χ'
            linarith only [hx1_le, this, hzw_le1]
          exact mul_le_mul hInvK.2.1 h1 hx1_nn hT0_pos.le
        have h2 : T0 * ((H_left : ℝ) + 1 + 1 / T0 ^ 2) = T0 * (H_left : ℝ) + T0 + 1 / T0 := by
          field_simp [hT0_pos.ne']
        have h3 : T0 ≤ 1 / T0 := by rw [le_div_iff₀ hT0_pos]; nlinarith only [hT0_pos, hT0_le]
        have h2_30 : 1 / T0 + 1 / T0 ≤ 30 / T0 := by
          have : 1 / T0 + 1 / T0 = 2 / T0 := by ring
          rw [this]; exact div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
        linarith only [hCK_ge, hC0_ge, hT0_x1, h2, h3, h2_30]
      exact ⟨hx0_ge, hx0_le, hx1_nn, hx.2.1, hCK_ge, hClo_le, hChi_le'⟩
    -- Helper: containment of left wall, lower right wall, upper right wall in `rightTrapezoid χ' z w`!
    have hLwall_in : {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ C 0 - T 0 * x 1 ∧ (Y 0 : ℝ) ≤ x 1 ∧ x 1 ≤ (H_left : ℝ)} ⊆
        rightTrapezoid χ' z (w : ℝ) := fun x hx => by
      have hx1_nn : 0 ≤ x 1 := by linarith only [hx.2.2.1, Nat.cast_nonneg (α := ℝ) (Y 0)]
      have hT0_nn : 0 ≤ T 0 := hT0_pos.le
      have hx0_le : x 0 ≤ (w : ℝ) := by nlinarith only [hx.2.1, hC0_le_w, hT0_nn, hx1_nn]
      exact ⟨hx.1, hx0_le, hx1_nn, by nlinarith only [hx.2.2.2, hHleft_le, hx.1, hz_pos]⟩
    have hRlo_in : {x : Fin 2 → ℝ | C_lo - (B K).T' * x 1 ≤ x 0 ∧ x 0 ≤ (w : ℝ) ∧
        (Y K : ℝ) ≤ x 1 ∧ x 1 ≤ ((Y K + J_s : ℕ) : ℝ)} ⊆ rightTrapezoid χ' z (w : ℝ) :=
      chunk_Rlo_in w hT0_pos hT0_le hz_pos hz_le_q K hInvK hκK_hi hc0K_nn hPterm_ge1 hTK'_le hJs_lt_MK hYK_Js_le_HR hC0_ge30 hHR_le
    have hRhi_in : {x : Fin 2 → ℝ | C_hi - T K * x 1 ≤ x 0 ∧ x 0 ≤ (w : ℝ) ∧
        ((Y K + J_s : ℕ) : ℝ) ≤ x 1 ∧ x 1 ≤ (H_R : ℝ)} ⊆ rightTrapezoid χ' z (w : ℝ) := fun x hx => by
      have hx1_nn : 0 ≤ x 1 := by linarith only [hx.2.2.1, Nat.cast_nonneg (α := ℝ) (Y K + J_s)]
      have hx0_ge : 0 ≤ x 0 := by
        have h1 : C 0 ≤ C_hi := by
          have hCK_le : C K ≤ C_hi := by
            have hpl : 0 ≤ (P_term : ℝ) * (B K).lam := mul_nonneg (Nat.cast_nonneg _) (bentCut_lam_pos (B K)).le
            have hsK_ch : chS χ' z T0 hT0_pos hz_pos hz_le_q K = C K - T K * (Y K : ℝ) := hsK_def
            have hrew : C_hi = C K + (P_term : ℝ) * (B K).lam := by dsimp only [C_hi, chChi]; rw [hsK_ch]; ring
            linarith only [hpl, hrew]
          linarith only [hCK_le, hInvK.2.2.2.1]
        have hTx : T K * x 1 ≤ 25 / T0 := by
          have h1' : T K * x 1 ≤ T0 * (25 / T0 ^ 2) :=
            mul_le_mul hInvK.2.1 (hx.2.2.2.trans hHR_le) hx1_nn hT0_pos.le
          have h2' : T0 * (25 / T0 ^ 2) = 25 / T0 := by field_simp [hT0_pos.ne']
          linarith only [h1', h2']
        linarith only [hx.1, h1, hC0_ge30, hTx, h25_30]
      have hroof : x 1 ≤ χ' + z * x 0 := by
        have hy_nn : 0 ≤ y_top_R := div_nonneg (by nlinarith only [hχ_nn, hz_pos, hChi_nn]) (by nlinarith only [hz_pos, hTK_pos])
        have hHR_le_y : (H_R : ℝ) ≤ y_top_R := Nat.floor_le hy_nn
        have hmul : x 1 * (1 + z * T K) ≤ χ' + z * C_hi :=
          (le_div_iff₀ (by nlinarith only [hz_pos, hTK_pos] : 0 < 1 + z * T K)).mp (hx.2.2.2.trans hHR_le_y)
        nlinarith only [hmul, hx.1, hz_pos]
      exact ⟨hx0_ge, hx.2.1, hx1_nn, hroof⟩
    -- Common right roof cap + partial block deficit + left roof cap bounds!
    rcases chunk_term_caps w hT0_pos hT0_le hz_pos hz_le_T hz_le_q hz_le_T0 hχ_nn K hInvK
        hκK_hi hc0K_le hc0K_nn hPterm_ge1 hPterm_le_avail hPterm_ge_w41 hTK_pos hJs_lt_MK
        hChi_le_w hC0_ge30 h25_30 hsK_nn hChi_nn hHR_le with
      ⟨hLeft_cap, hRight_cap, hPart_def⟩
    -- Now split into `K = 0` vs `1 ≤ K` to assemble cleanly!
    by_cases hK0 : K = 0
    · -- `K = 0`: Bottom rect `[0, w] × [0, Y 0]` + Left wall + Terminal block 0 + Lower/Upper Right walls!
      subst hK0
      let P_bot := (axisGrid2D w (Y 0)).1
      have hBot_in : Set.pi Set.univ ![Set.Icc (0 : ℝ) (w : ℝ), Set.Icc (0 : ℝ) (Y 0 : ℝ)] ⊆
          rightTrapezoid χ' z (w : ℝ) := fun x hx => by
        have h0 := hx 0 (Set.mem_univ 0); have h1 := hx 1 (Set.mem_univ 1)
        simp only [Set.mem_Icc, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one] at h0 h1
        have hY0_χ : (Y 0 : ℝ) ≤ χ' := le_trans (by exact_mod_cast hY0_le_Hleft) hHleft_le
        exact ⟨h0.1, h0.2, h1.1, by nlinarith only [h1.2, h0.1, hY0_χ, hz_pos]⟩
      -- Assemble: `P_rw2 := P_rwall_lo + P_rwall_hi` (separated by `y = Y 0 + J_s`),
      -- `P_mid := P_term_blk + P_rw2` (separated by piecewise right cut),
      -- `P_up := P_lwall + P_mid` (separated by `x + T 0 * y = C 0`),
      -- `P_all := P_bot + P_up` (separated by `y = Y 0`)!
      let P_rw2 := P_rwall_lo.appendHalfspace P_rwall_hi Set.subset_union_left Set.subset_union_right
        (u := vec2 0 1) (Or.inr one_ne_zero) ((Y 0 + J_s : ℕ) : ℝ)
        (fun x hx => by simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add]; exact hx.2.2.2)
        (fun x hx => by simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add]; exact hx.2.2.1)
      have hSep_term_rw : ∀ i j, Disjoint (P_term_blk.squares i).openRegion (P_rw2.squares j).openRegion := fun i j => by
        rw [Set.disjoint_left]; intro x hxi hxj
        have hti := hTerm_in_trap x (P_term_blk.hIn i ((P_term_blk.squares i).openRegion_subset_closedRegion hxi))
        -- Distinguish whether `P_rw2.squares j` is in `P_rwall_lo` or `P_rwall_hi`
        dsimp only [P_rw2, RegionPacking.appendHalfspace, RegionPacking.append] at hxj
        split_ifs at hxj with hj
        · let u1 : Fin 2 → ℝ := vec2 1 (B 0).T'
          have hgt : C_lo < dot2 u1 x := openRegion_strict_halfspace_ge (P_rwall_lo.squares ⟨j.val, hj⟩)
            (Or.inl one_ne_zero) (fun y hy => by
              have hy' := P_rwall_lo.hIn ⟨j.val, hj⟩ hy
              change C_lo ≤ dot2 u1 y; simp only [dot2, u1, vec2_0, vec2_1, one_mul]; linarith only [hy'.1]) hxj
          simp only [dot2, u1, vec2_0, vec2_1, one_mul] at hgt; linarith only [hgt, hti.2.2.2.2.2.1]
        · have hygt : ((Y 0 + J_s : ℕ) : ℝ) < dot2 (vec2 0 1) x :=
            openRegion_strict_halfspace_ge (P_rwall_hi.squares ⟨j.val - P_rwall_lo.card, by omega⟩)
              (Or.inr one_ne_zero) (fun y hy => by
                have hy' := P_rwall_hi.hIn ⟨j.val - P_rwall_lo.card, by omega⟩ hy
                simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add]; exact hy'.2.2.1) hxj
          simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add] at hygt
          let u2 : Fin 2 → ℝ := vec2 1 (T 0)
          have hgt : C_hi < dot2 u2 x := openRegion_strict_halfspace_ge (P_rwall_hi.squares ⟨j.val - P_rwall_lo.card, by omega⟩)
            (Or.inl one_ne_zero) (fun y hy => by
              have hy' := P_rwall_hi.hIn ⟨j.val - P_rwall_lo.card, by omega⟩ hy
              change C_hi ≤ dot2 u2 y; simp only [dot2, u2, vec2_0, vec2_1, one_mul]; linarith only [hy'.1]) hxj
          simp only [dot2, u2, vec2_0, vec2_1, one_mul] at hgt
          linarith only [hgt, hti.2.2.2.2.2.2 hygt]
      let Ω_mid : Set (Fin 2 → ℝ) :=
        {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ (w : ℝ) ∧ (Y 0 : ℝ) ≤ x 1 ∧ x 1 ≤ χ' + z * x 0 ∧ C 0 ≤ x 0 + T 0 * x 1}
      have hTerm_mid : ∀ x, ((Y 0 : ℝ) ≤ x 1 ∧ x 1 ≤ χ' + z * x 0 ∧
          s 0 ≤ x 0 + clampT T0 (T 0) * (x 1 - (Y 0 : ℝ)) ∧
          x 0 + (B 0).T' * (x 1 - (Y 0 : ℝ)) ≤ s 0 + (P_term : ℝ) + (B 0).c0 ∧
          ((J_s : ℝ) < x 1 - (Y 0 : ℝ) → x 0 + clampT T0 (T 0) * (x 1 - (Y 0 : ℝ)) ≤ s 0 + (P_term : ℝ) * (B 0).lam)) →
          x ∈ Ω_mid := fun x hx => by
        have h := hTerm_in_trap x hx
        exact ⟨h.1, h.2.1, hx.1, h.2.2.2.1, h.2.2.2.2.1⟩
      have hRw_mid : ∀ x ∈
          ({x : Fin 2 → ℝ | C_lo - (B 0).T' * x 1 ≤ x 0 ∧ x 0 ≤ (w : ℝ) ∧ (Y 0 : ℝ) ≤ x 1 ∧ x 1 ≤ ((Y 0 + J_s : ℕ) : ℝ)} ∪
           {x : Fin 2 → ℝ | C_hi - T 0 * x 1 ≤ x 0 ∧ x 0 ≤ (w : ℝ) ∧ ((Y 0 + J_s : ℕ) : ℝ) ≤ x 1 ∧ x 1 ≤ (H_R : ℝ)}),
          x ∈ Ω_mid := fun x hx => by
        have hs0_ch : chS χ' z T0 hT0_pos hz_pos hz_le_q 0 = C 0 - T 0 * (Y 0 : ℝ) := hsK_def
        rcases hx with hlo | hhi
        · have ht := hRlo_in hlo
          have hC0_le : C 0 ≤ x 0 + T 0 * x 1 := by
            have h1 : C_lo - (B 0).T' * x 1 = C 0 - T 0 * x 1 + (P_term : ℝ) + (B 0).c0 + (B 0).κ * (x 1 - (Y 0 : ℝ)) := by
              dsimp only [C_lo, chClo]; rw [hs0_ch, hidK.2.2.2.2.2.1]; ring
            have hκ_nn : 0 ≤ (B 0).κ := bentCut_κ_nonneg (B 0)
            have hP1 : (1 : ℝ) ≤ (P_term : ℝ) := by exact_mod_cast hPterm_ge1
            nlinarith only [h1, hlo.1, hlo.2.2.1, hκ_nn, hP1, hc0K_nn]
          exact ⟨ht.1, ht.2.1, hlo.2.2.1, ht.2.2.2, hC0_le⟩
        · have ht := hRhi_in hhi
          have hC0_le : C 0 ≤ x 0 + T 0 * x 1 := by
            have h1 : C 0 ≤ C_hi := by
              have hpl : 0 ≤ (P_term : ℝ) * (B 0).lam := mul_nonneg (Nat.cast_nonneg _) (bentCut_lam_pos (B 0)).le
              have hrew : C_hi = C 0 + (P_term : ℝ) * (B 0).lam := by dsimp only [C_hi, chChi]; rw [hs0_ch]; ring
              linarith only [hpl, hrew]
            linarith only [h1, hhi.1]
          exact ⟨ht.1, ht.2.1, le_trans (by exact_mod_cast Nat.le_add_right (Y 0) J_s) hhi.2.2.1, ht.2.2.2, hC0_le⟩
      let P_mid := P_term_blk.append P_rw2 hTerm_mid hRw_mid hSep_term_rw
      let Ω_up : Set (Fin 2 → ℝ) :=
        {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ (w : ℝ) ∧ (Y 0 : ℝ) ≤ x 1 ∧ x 1 ≤ χ' + z * x 0}
      let u0 : Fin 2 → ℝ := vec2 1 (T 0)
      let P_up : RegionPacking Ω_up := P_lwall.appendHalfspace P_mid (Ω := Ω_up)
        (fun x hx => ⟨(hLwall_in hx).1, (hLwall_in hx).2.1, hx.2.2.1, (hLwall_in hx).2.2.2⟩)
        (fun x hx => ⟨hx.1, hx.2.1, hx.2.2.1, hx.2.2.2.1⟩)
        (u := u0) (Or.inl one_ne_zero) (C 0)
        (fun x hx => by change dot2 u0 x ≤ C 0; simp only [dot2, u0, vec2_0, vec2_1, one_mul]; linarith [hx.2.1])
        (fun x hx => by change C 0 ≤ dot2 u0 x; simp only [dot2, u0, vec2_0, vec2_1, one_mul]; linarith [hx.2.2.2.2])
      let P_all := P_bot.appendHalfspace P_up hBot_in
        (fun x hx => ⟨hx.1, hx.2.1, by linarith [hx.2.2.1, Nat.cast_nonneg (α := ℝ) (Y 0)], hx.2.2.2⟩)
        (u := vec2 0 1) (Or.inr one_ne_zero) (Y 0 : ℝ)
        (fun x hx => by
          have h1 := hx 1 (Set.mem_univ 1)
          simp only [Set.mem_Icc, Matrix.cons_val_one, Matrix.cons_val_fin_one] at h1
          simp [dot2, h1.2])
        (fun x hx => by simp [dot2, hx.2.2.1])
      refine ⟨P_all, ?_⟩
      -- Exact telescoping area bound for `K = 0`!
      have hcard_all : (P_all.card : ℝ) = (w : ℝ) * (Y 0 : ℝ) + (P_lwall.card : ℝ) +
          (M 0 : ℝ) * (P_term : ℝ) + (P_rwall_lo.card : ℝ) + (P_rwall_hi.card : ℝ) := by
        have hbot_c : P_bot.card = w * Y 0 := by
          dsimp only [P_bot]; rw [(axisGrid2D w (Y 0)).2]
        change ((P_bot.card + (P_lwall.card + (P_term_blk.card + (P_rwall_lo.card + P_rwall_hi.card))) : ℕ) : ℝ) = _
        rw [hbot_c, hP_term_card]; push_cast; ring
      have hL_split := trapCutArea_left_wall_le (C := C 0) (T := T 0) hT0_pos.le hz_pos.le (Y 0) H_left hY0_le_Hleft hHleft_le
        (by linarith only [hC0_wall, show 0 < 20 / T0 by positivity])
      have hPart_id := trapCutArea_partial_block_identity_at (χ := χ') (C := C 0)
        (clampT_pos hT0_pos (T 0)) (clampT_le (T 0))
        hz_pos hz_le_q hTcK (Y 0) (M 0) P_term J_s
      have hR_id := trapCutArea_right_wall_identity (χ := χ') (W := (w : ℝ)) (C := C_hi) hTK_pos.le hz_pos.le (Y 0) H_R (le_trans (Nat.le_add_right _ _) hYK_Js_le_HR)
      have hR_piece := right_wall_piecewise_split_identity_at (W := (w : ℝ)) (s := s 0)
        (clampT_pos hT0_pos (T 0)) (clampT_le (T 0))
        hz_pos hz_le_q hTcK (Y 0) P_term J_s H_R hYK_Js_le_HR
      have hs0_ch : chS χ' z T0 hT0_pos hz_pos hz_le_q 0 = C 0 - T 0 * (Y 0 : ℝ) := hsK_def
      -- Check `L_bot` sum = `w * Y 0` identically!
      have hBot_sum : (Y 0 : ℝ) * (C 0 - (1 / 2 : ℝ) * T 0 * (Y 0 : ℝ)) +
          (P_term : ℝ) * (B 0).lam * (Y 0 : ℝ) +
          (Y 0 : ℝ) * (((w : ℝ) - C_hi) + (1 / 2 : ℝ) * T 0 * (Y 0 : ℝ)) = (w : ℝ) * (Y 0 : ℝ) := by
        dsimp only [C_hi, chChi]; rw [hs0_ch]; ring
      have hArea_eq : rightTrapezoidArea χ' z (w : ℝ) = trapCutArea χ' z (w : ℝ) 0 :=
        (trapCutArea_vertical χ' z (w : ℝ)).symm
      rw [hArea_eq, hcard_all]
      have hRlo_eq : (w : ℝ) - (C_lo - (B 0).T' * (Y 0 : ℝ)) = (w : ℝ) - (s 0 + (P_term : ℝ) + (B 0).c0) := by
        dsimp only [C_lo, chClo]; ring
      rw [hRlo_eq] at hP_rwall_lo
      have hRlo_sub : ((Y 0 + J_s - Y 0 : ℕ) : ℝ) = (J_s : ℝ) := by rw [Nat.add_sub_cancel_left]
      rw [hRlo_sub] at hP_rwall_lo
      have hnn_wz : 0 ≤ (w : ℝ) * z / T0 := by positivity
      have hnn_wT : 0 ≤ (w : ℝ) * T0 := by positivity
      have hnn_invT : 0 ≤ 1 / T0 := by positivity
      have hT0_scale : 200 / T0 + 600 / T0 + 30 / T0 = 830 * (1 / T0) := by ring
      have hη0_eq : (χ' - (Y 0 : ℝ)) + z * (C 0 - T 0 * (Y 0 : ℝ)) - (M 0 : ℝ) * (B 0).a * (B 0).d - (B 0).w = η 0 := by
        dsimp only [η]; rw [hsK_def]
      have hChi0_eq : C 0 - T 0 * (Y 0 : ℝ) + (P_term : ℝ) * (B 0).lam + T 0 * (Y 0 : ℝ) = C_hi := by
        dsimp only [C_hi, chChi]; rw [hs0_ch]
      dsimp only at hL_split hPart_id hR_id hR_piece hRight_cap
      rw [hη0_eq, hChi0_eq] at hPart_id
      have hChi0_eq2 : s 0 + (P_term : ℝ) * (B 0).lam + T 0 * (Y 0 : ℝ) = C_hi := rfl
      rw [hChi0_eq2] at hR_piece
      change (C 0 - T 0 * (H_left : ℝ)) * ((χ' - (H_left : ℝ)) + z * (C 0 - T 0 * (H_left : ℝ))) ≤ 200 / T0 at hLeft_cap
      change ((w : ℝ) - (C_hi - T 0 * (H_R : ℝ))) * ((χ' - (H_R : ℝ)) + (1 / 2 : ℝ) * z * ((w : ℝ) + (C_hi - T 0 * (H_R : ℝ)))) +
          T 0 * (χ' - (H_R : ℝ) + z * (C_hi - T 0 * (H_R : ℝ))) ^ 2 / (2 * (1 + z * T 0)) ≤ 600 / T0 at hRight_cap
      change (P_term : ℝ) * (B 0).lam * ((B 0).w + η 0) / (B 0).d + (J_s : ℝ) * (B 0).c0 +
          ((B 0).κ / (2 * (B 0).Z ^ 2)) * ((P_term : ℝ) - (B 0).Z * (J_s : ℝ)) ^ 2 ≤ 4 * (w : ℝ) * T0 + 30 / T0 at hPart_def
      linarith only [hL_split, hPart_id, hR_id, hR_piece, hBot_sum, hP_lwall, hP_rwall_lo, hP_rwall_hi,
        hLeft_cap, hRight_cap, hPart_def, hnn_wz, hnn_wT, hnn_invT, hT0_scale, hEw_nn]
    · -- `1 ≤ K`: Staircase lower packing + Step `0→1` wall + Left wall + `K` full blocks + Terminal block `K` + Right walls!
      have hK1 : 1 ≤ K := Nat.one_le_iff_ne_zero.mpr hK0
      have hY10 : Y 1 ≤ Y 0 := hY1_le_Y0 hK1
      have hInv1 := (hInv_le_K 1 hK1).1
      have hTc1 : clampT T0 (T 1) = T 1 := clampT_eq_self (by linarith) (by linarith [hInv1.1]) (by linarith [hInv1.2.1])
      -- Step `0→1` left wall on `{0 ≤ x ≤ C 1 - T 1 * y, Y 1 ≤ y ≤ Y 0}`!
      have hStep01_base : 20 / T0 ≤ C 1 - T 1 * (Y 0 : ℝ) := by
        have hC1_eq : C 1 - T 1 * (Y 0 : ℝ) = s 0 + (P_full 0 : ℝ) + (B 0).c0 := by
          change (s 0 + (P_full 0 : ℝ) + (B 0).c0 + (B 0).T' * (Y 0 : ℝ)) - (B 0).T' * (Y 0 : ℝ) = _; ring
        rw [hC1_eq]
        have hs0_ge : 30 / T0 ≤ s 0 := by
          have hY0_le : (Y 0 : ℝ) ≤ (H_left : ℝ) := by exact_mod_cast hY0_le_Hleft
          dsimp only [s]; change 30 / T0 ≤ (T0 * (H_left : ℝ) + 30 / T0) - clampT T0 T0 * (Y 0 : ℝ)
          rw [clampT_eq_self (by linarith) (by linarith) (by linarith)]
          nlinarith only [hY0_le, hT0_pos]
        have h0 := (hInv_le_K 0 (Nat.zero_le K)).1
        have hc00_nn : 0 ≤ (B 0).c0 := by
          have hid0 := bentCutParams_identities (clampT_pos hT0_pos (T 0)) (clampT_le (T 0)) hz_pos hz_le_q
          have hκ0_nn : 0 ≤ (B 0).κ := bentCut_κ_nonneg (B 0)
          change 0 ≤ clampT T0 (T 0) + ((B 0).lam - 1) + (B 0).κ; linarith only [hid0.1.1, clampT_pos hT0_pos (T 0), hκ0_nn]
        have hP0_nn : (0 : ℝ) ≤ (P_full 0 : ℝ) := Nat.cast_nonneg _
        have h20_30 : 20 / T0 ≤ 30 / T0 := div_le_div_of_nonneg_right (by norm_num) hT0_pos.le
        linarith only [hs0_ge, hc00_nn, hP0_nn, h20_30]
      have hStep01_L : ((Y 0 - Y 1 : ℕ) : ℝ) ≤ 25 / T0 ^ 2 := by
        have h1 : ((Y 0 - Y 1 : ℕ) : ℝ) ≤ (Y 0 : ℝ) := by exact_mod_cast Nat.sub_le (Y 0) (Y 1)
        exact h1.trans (hInv_le_K 0 (Nat.zero_le K)).1.2.2.2.2.2.2.2.2.2.2.1
      rcases packLeftWall_of_oracle hO (Y 1) (Y 0) hY10 hStep01_base
        (by linarith [hInv1.1]) hInv1.2.1 hStep01_L with ⟨P_step01, hP_step01⟩
      -- Lower staircase packing (`K + 1` strips: strip 0 = `[0, C 1 - T 1 y]` height `Y 1`,
      -- strips `1 ≤ m < K` = `[C m - T m y, C (m+1) - T (m+1) y]` height `Y m`,
      -- strip `K` = `[C K - T K y, w]` height `Y K`)!
      let Bst : Fin (K + 2) → ℝ := fun i =>
        if h0 : i.val = 0 then 0
        else if hK : i.val = K + 1 then (w : ℝ)
        else C i.val
      let Sst : Fin (K + 2) → ℝ := fun i =>
        if h0 : i.val = 0 then 0
        else if hK : i.val = K + 1 then 0
        else T i.val
      let Yst : Fin (K + 1) → ℕ := fun m => if m.val = 0 then Y 1 else Y m.val
      have hBst_0 : ∀ i : Fin (K + 2), i.val = 0 → Bst i = 0 := fun i h => by dsimp only [Bst]; simp only [h, ↓reduceDIte]
      have hBst_K1 : ∀ i : Fin (K + 2), i.val = K + 1 → Bst i = (w : ℝ) := fun i h => by
        dsimp only [Bst]; simp only [h, Nat.add_one_ne_zero, ↓reduceDIte]
      have hBst_mid : ∀ i : Fin (K + 2), i.val ≠ 0 → i.val ≠ K + 1 → Bst i = C i.val := fun i h0 h1 => by
        dsimp only [Bst]; simp only [h0, h1, ↓reduceDIte]
      have hSst_0 : ∀ i : Fin (K + 2), i.val = 0 → Sst i = 0 := fun i h => by dsimp only [Sst]; simp only [h, ↓reduceDIte]
      have hSst_K1 : ∀ i : Fin (K + 2), i.val = K + 1 → Sst i = 0 := fun i h => by
        dsimp only [Sst]; simp only [h, Nat.add_one_ne_zero, ↓reduceDIte]
      have hSst_mid : ∀ i : Fin (K + 2), i.val ≠ 0 → i.val ≠ K + 1 → Sst i = T i.val := fun i h0 h1 => by
        dsimp only [Sst]; simp only [h0, h1, ↓reduceDIte]
      have hYst_0 : ∀ m : Fin (K + 1), m.val = 0 → Yst m = Y 1 := fun m h => by dsimp only [Yst]; simp only [h, ↓reduceIte]
      have hYst_pos : ∀ m : Fin (K + 1), m.val ≠ 0 → Yst m = Y m.val := fun m h => by dsimp only [Yst]; simp only [h, ↓reduceIte]
      let Y_max_st : ℕ := Finset.univ.sup' (Finset.univ_nonempty_iff.mpr ⟨⟨0, by omega⟩⟩) Yst
      have hYmax_le25 : (Y_max_st : ℝ) ≤ 25 / T0 ^ 2 := by
        rcases Finset.exists_mem_eq_sup' (Finset.univ_nonempty_iff.mpr ⟨⟨0, by omega⟩⟩) Yst with ⟨m0, _, hm0⟩
        dsimp only [Y_max_st]; rw [hm0]; dsimp only [Yst]; split_ifs with h0'
        · exact hInv1.2.2.2.2.2.2.2.2.2.2.1
        · exact (hInv_le_K m0.val (by omega)).1.2.2.2.2.2.2.2.2.2.2.1
      have hYmax_le_χ : (Y_max_st : ℝ) ≤ χ' := by
        rcases Finset.exists_mem_eq_sup' (Finset.univ_nonempty_iff.mpr ⟨⟨0, by omega⟩⟩) Yst with ⟨m0, _, hm0⟩
        dsimp only [Y_max_st]; rw [hm0]; dsimp only [Yst]; split_ifs with h0'
        · exact chunk_Y_le_chi w hT0_pos hT0_le hz_pos hz_le_T hz_le_q hχ_lo hw_le 1 hInv1 (hInv_le_K 1 hK1).2
        · exact chunk_Y_le_chi w hT0_pos hT0_le hz_pos hz_le_T hz_le_q hχ_lo hw_le m0.val (hInv_le_K m0.val (by omega)).1 (hInv_le_K m0.val (by omega)).2
      have hSst_bd : ∀ i : Fin (K + 2), 0 ≤ Sst i ∧ Sst i ≤ 1 / 4 := fun i => by
        dsimp only [Sst]; split_ifs with h0' hK'
        · norm_num
        · norm_num
        · have hi := (hInv_le_K i.val (by omega)).1
          exact ⟨by linarith [hi.1], by linarith [hi.2.1]⟩
      have hCut_mono : ∀ (i j : Fin (K + 2)) (y : ℝ), i.val ≤ j.val → 0 ≤ y → y ≤ 25 / T0 ^ 2 →
          Bst i - Sst i * y ≤ Bst j - Sst j * y :=
        chunk_cut_mono K hK1 w T0 hT0_pos C T Bst Sst
          hBst_0 hBst_K1 hBst_mid hSst_0 hSst_K1 hSst_mid
          (by linarith only [hInv1.2.2.2.1, hC0_ge30]) hInv1.2.1 hCKw hTK_pos
          (fun a ha1 haK => by
            have haI := (hInv_le_K a (by omega)).1
            have hTca : clampT T0 (T a) = T a :=
              clampT_eq_self (by linarith only [hT0_pos, hT0_le]) (by linarith only [haI.1, hT0_pos]) (by linarith only [haI.2.1, hT0_le])
            have hida := bentCut_identities_at (clampT_pos hT0_pos (T a)) (clampT_le (T a)) hz_pos hz_le_q hTca
            have hκ_nn : 0 ≤ (B a).κ := bentCut_κ_nonneg (B a)
            have hTdec : T (a + 1) ≤ T a := by change (B a).T' ≤ T a; rw [hida.2.2.2.2.2.1]; linarith only [hκ_nn]
            have hCinc : C a ≤ C (a + 1) := by linarith only [haI.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1, show 0 < 1 / (4 * z) by positivity]
            exact ⟨hCinc, hTdec⟩)
      have hOrd_st : ∀ (m : Fin (K + 1)) (y : ℝ), 0 ≤ y → y ≤ (Y_max_st : ℝ) →
          Bst m.castSucc - Sst m.castSucc * y ≤ Bst m.succ - Sst m.succ * y :=
        fun m y hy0 hyM =>
          hCut_mono m.castSucc m.succ y (by simp only [Fin.val_castSucc, Fin.val_succ]; omega) hy0 (hyM.trans hYmax_le25)
      rcases packStaircaseLower (w := w) (by omega : 1 ≤ K + 1) Bst Sst Yst
        (hBst_0 0 rfl) (hSst_0 0 rfl)
        (hBst_K1 (Fin.last _) rfl) (hSst_K1 (Fin.last _) rfl)
        hSst_bd Y_max_st (fun m => Finset.le_sup' Yst (Finset.mem_univ m)) hOrd_st with ⟨P_stair, hP_stair⟩
      -- Assemble all upper regions:
      -- 1) `P_left_all := P_step01 + (P_lwall + fullBlk 0)` (all inside `{0 ≤ x 0, x 0 ≤ C 1 - T 1 * x 1, Y 1 ≤ x 1 ≤ χ' + z * x 0}`)
      let P_blk0 := (fullBlk ⟨0, hK1⟩).1
      let u0 : Fin 2 → ℝ := vec2 1 (T 0)
      let Ω_top0 : Set (Fin 2 → ℝ) :=
        {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ (w : ℝ) ∧ (Y 0 : ℝ) ≤ x 1 ∧ x 1 ≤ χ' + z * x 0 ∧ x 0 + T 1 * x 1 ≤ C 1}
      let P_top0 : RegionPacking Ω_top0 := P_lwall.appendHalfspace P_blk0 (Ω := Ω_top0)
        (fun x hx => by
          have ht := hLwall_in hx
          have hC1 : x 0 + T 1 * x 1 ≤ C 1 := by
            have h0 := (hInv_le_K 0 (Nat.zero_le K)).1
            have hT1_le : T 1 ≤ T 0 := hInv1.2.1
            have hadv : 0 ≤ C 1 - C 0 := by linarith only [h0.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1, show 0 < 1 / (4 * z) by positivity]
            nlinarith only [hx.2.1, ht.2.2.1, hT1_le, hadv]
          exact ⟨ht.1, ht.2.1, hx.2.2.1, ht.2.2.2, hC1⟩)
        (fun x hx => by
          have hs := hFull_strip ⟨0, hK1⟩ x ⟨hx.1, hx.2.1, hx.2.2.1, hx.2.2.2.1⟩
          exact ⟨hs.1, hs.2.1, hx.1, hs.2.2.2.1, hs.2.2.2.2.2⟩)
        (u := u0) (Or.inl one_ne_zero) (C 0)
        (fun x hx => by change dot2 u0 x ≤ C 0; simp only [dot2, u0, vec2_0, vec2_1, one_mul]; linarith [hx.2.1])
        (fun x hx => by
          have hs := hFull_strip ⟨0, hK1⟩ x ⟨hx.1, hx.2.1, hx.2.2.1, hx.2.2.2.1⟩
          change C 0 ≤ dot2 u0 x; simp only [dot2, u0, vec2_0, vec2_1, one_mul]; linarith [hs.2.2.2.2.1])
      have hStep01_in : {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ C 1 - T 1 * x 1 ∧ (Y 1 : ℝ) ≤ x 1 ∧ x 1 ≤ (Y 0 : ℝ)} ⊆
          {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ (w : ℝ) ∧ (Y 1 : ℝ) ≤ x 1 ∧ x 1 ≤ χ' + z * x 0 ∧ x 0 + T 1 * x 1 ≤ C 1} :=
        fun x hx => by
          have hx1_nn : 0 ≤ x 1 := by linarith [hx.2.2.1, Nat.cast_nonneg (α := ℝ) (Y 1)]
          have hT1_nn : 0 ≤ T 1 := by linarith [hInv1.1]
          have hY0_χ : (Y 0 : ℝ) ≤ χ' := le_trans (by exact_mod_cast hY0_le_Hleft) hHleft_le
          exact ⟨hx.1, by nlinarith only [hx.2.1, (hInv_le_K 1 hK1).2, hT1_nn, hx1_nn], hx.2.2.1, by nlinarith only [hx.2.2.2, hx.1, hY0_χ, hz_pos], by linarith only [hx.2.1]⟩
      let P_strip0 := P_step01.appendHalfspace P_top0 hStep01_in
        (fun x hx => ⟨hx.1, hx.2.1, le_trans (by exact_mod_cast hY10) hx.2.2.1, hx.2.2.2.1, hx.2.2.2.2⟩)
        (u := vec2 0 1) (Or.inr one_ne_zero) (Y 0 : ℝ)
        (fun x hx => by simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add]; exact hx.2.2.2)
        (fun x hx => by simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add]; exact hx.2.2.1)
      -- 2) Glue `P_strip0` with full blocks `1..K-1` and terminal strip `K` (`P_term_blk + P_rwall_lo + P_rwall_hi`)!
      let P_rw2 := P_rwall_lo.appendHalfspace P_rwall_hi Set.subset_union_left Set.subset_union_right
        (u := vec2 0 1) (Or.inr one_ne_zero) ((Y K + J_s : ℕ) : ℝ)
        (fun x hx => by simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add]; exact hx.2.2.2)
        (fun x hx => by simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add]; exact hx.2.2.1)
      have hSep_term_rw : ∀ i j, Disjoint (P_term_blk.squares i).openRegion (P_rw2.squares j).openRegion := fun i j => by
        rw [Set.disjoint_left]; intro x hxi hxj
        have hti := hTerm_in_trap x (P_term_blk.hIn i ((P_term_blk.squares i).openRegion_subset_closedRegion hxi))
        dsimp only [P_rw2, RegionPacking.appendHalfspace, RegionPacking.append] at hxj
        split_ifs at hxj with hj
        · let u1 : Fin 2 → ℝ := vec2 1 (B K).T'
          have hgt : C_lo < dot2 u1 x := openRegion_strict_halfspace_ge (P_rwall_lo.squares ⟨j.val, hj⟩)
            (Or.inl one_ne_zero) (fun y hy => by
              have hy' := P_rwall_lo.hIn ⟨j.val, hj⟩ hy
              change C_lo ≤ dot2 u1 y; simp only [dot2, u1, vec2_0, vec2_1, one_mul]; linarith only [hy'.1]) hxj
          simp only [dot2, u1, vec2_0, vec2_1, one_mul] at hgt; linarith only [hgt, hti.2.2.2.2.2.1]
        · have hygt : ((Y K + J_s : ℕ) : ℝ) < dot2 (vec2 0 1) x :=
            openRegion_strict_halfspace_ge (P_rwall_hi.squares ⟨j.val - P_rwall_lo.card, by omega⟩)
              (Or.inr one_ne_zero) (fun y hy => by
                have hy' := P_rwall_hi.hIn ⟨j.val - P_rwall_lo.card, by omega⟩ hy
                simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add]; exact hy'.2.2.1) hxj
          simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add] at hygt
          let u2 : Fin 2 → ℝ := vec2 1 (T K)
          have hgt : C_hi < dot2 u2 x := openRegion_strict_halfspace_ge (P_rwall_hi.squares ⟨j.val - P_rwall_lo.card, by omega⟩)
            (Or.inl one_ne_zero) (fun y hy => by
              have hy' := P_rwall_hi.hIn ⟨j.val - P_rwall_lo.card, by omega⟩ hy
              change C_hi ≤ dot2 u2 y; simp only [dot2, u2, vec2_0, vec2_1, one_mul]; linarith only [hy'.1]) hxj
          simp only [dot2, u2, vec2_0, vec2_1, one_mul] at hgt
          linarith only [hgt, hti.2.2.2.2.2.2 hygt]
      let Ω_strip : Fin (K + 1) → Set (Fin 2 → ℝ) := fun m =>
        {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ (w : ℝ) ∧ (Yst m : ℝ) ≤ x 1 ∧ x 1 ≤ χ' + z * x 0 ∧
          Bst m.castSucc ≤ x 0 + Sst m.castSucc * x 1 ∧ x 0 + Sst m.succ * x 1 ≤ Bst m.succ}
      let P_stripK : RegionPacking (Ω_strip ⟨K, by omega⟩) :=
        P_term_blk.append P_rw2
          (fun x hx => by
            have h := hTerm_in_trap x hx
            have hB : Bst (⟨K, by omega⟩ : Fin (K + 1)).castSucc = C K :=
              hBst_mid _ (by simp only [Fin.val_castSucc]; exact hK0) (by simp only [Fin.val_castSucc]; omega)
            have hS : Sst (⟨K, by omega⟩ : Fin (K + 1)).castSucc = T K :=
              hSst_mid _ (by simp only [Fin.val_castSucc]; exact hK0) (by simp only [Fin.val_castSucc]; omega)
            have hB' : Bst (⟨K, by omega⟩ : Fin (K + 1)).succ = (w : ℝ) := hBst_K1 _ rfl
            have hS' : Sst (⟨K, by omega⟩ : Fin (K + 1)).succ = 0 := hSst_K1 _ rfl
            have hY' : Yst ⟨K, by omega⟩ = Y K := hYst_pos _ hK0
            exact ⟨h.1, h.2.1, by rw [hY']; exact hx.1, h.2.2.2.1,
              by rw [hB, hS]; exact h.2.2.2.2.1, by rw [hB', hS']; linarith only [h.2.1]⟩)
          (fun x hx => by
            have hB : Bst (⟨K, by omega⟩ : Fin (K + 1)).castSucc = C K :=
              hBst_mid _ (by simp only [Fin.val_castSucc]; exact hK0) (by simp only [Fin.val_castSucc]; omega)
            have hS : Sst (⟨K, by omega⟩ : Fin (K + 1)).castSucc = T K :=
              hSst_mid _ (by simp only [Fin.val_castSucc]; exact hK0) (by simp only [Fin.val_castSucc]; omega)
            have hB' : Bst (⟨K, by omega⟩ : Fin (K + 1)).succ = (w : ℝ) := hBst_K1 _ rfl
            have hS' : Sst (⟨K, by omega⟩ : Fin (K + 1)).succ = 0 := hSst_K1 _ rfl
            have hY' : Yst ⟨K, by omega⟩ = Y K := hYst_pos _ hK0
            have hsK_ch : chS χ' z T0 hT0_pos hz_pos hz_le_q K = C K - T K * (Y K : ℝ) := hsK_def
            rcases hx with hlo | hhi
            · have ht := hRlo_in hlo
              have hCK_le : C K ≤ x 0 + T K * x 1 := by
                have h1 : C_lo - (B K).T' * x 1 = C K - T K * x 1 + (P_term : ℝ) + (B K).c0 + (B K).κ * (x 1 - (Y K : ℝ)) := by
                  dsimp only [C_lo, chClo]; rw [hsK_ch, hidK.2.2.2.2.2.1]; ring
                have hκ_nn : 0 ≤ (B K).κ := bentCut_κ_nonneg (B K)
                have hP1 : (1 : ℝ) ≤ (P_term : ℝ) := by exact_mod_cast hPterm_ge1
                nlinarith only [h1, hlo.1, hlo.2.2.1, hκ_nn, hP1, hc0K_nn]
              exact ⟨ht.1, ht.2.1, by rw [hY']; exact hlo.2.2.1, ht.2.2.2,
                by rw [hB, hS]; exact hCK_le, by rw [hB', hS']; linarith only [ht.2.1]⟩
            · have ht := hRhi_in hhi
              have hCK_le : C K ≤ x 0 + T K * x 1 := by
                have h1 : C K ≤ C_hi := by
                  have hpl : 0 ≤ (P_term : ℝ) * (B K).lam := mul_nonneg (Nat.cast_nonneg _) (bentCut_lam_pos (B K)).le
                  have hrew : C_hi = C K + (P_term : ℝ) * (B K).lam := by dsimp only [C_hi, chChi]; rw [hsK_ch]; ring
                  linarith only [hpl, hrew]
                linarith only [h1, hhi.1]
              exact ⟨ht.1, ht.2.1, by rw [hY']; exact le_trans (by exact_mod_cast Nat.le_add_right (Y K) J_s) hhi.2.2.1,
                ht.2.2.2, by rw [hB, hS]; exact hCK_le, by rw [hB', hS']; linarith only [ht.2.1]⟩)
          hSep_term_rw
      let P_strips : ∀ m : Fin (K + 1), RegionPacking (Ω_strip m) := fun m =>
        if h0 : m.val = 0 then
          P_strip0.mono (fun x hx => by
            have hB : Bst m.castSucc = 0 := hBst_0 _ (by simp [h0])
            have hS : Sst m.castSucc = 0 := hSst_0 _ (by simp [h0])
            have hB' : Bst m.succ = C 1 := by
              rw [hBst_mid _ (by simp only [Fin.val_succ]; omega) (by simp only [Fin.val_succ]; omega)]; simp only [Fin.val_succ, h0, zero_add]
            have hS' : Sst m.succ = T 1 := by
              rw [hSst_mid _ (by simp only [Fin.val_succ]; omega) (by simp only [Fin.val_succ]; omega)]; simp only [Fin.val_succ, h0, zero_add]
            have hY' : Yst m = Y 1 := hYst_0 _ h0
            exact ⟨hx.1, hx.2.1, by rw [hY']; exact hx.2.2.1, hx.2.2.2.1,
              by rw [hB, hS]; linarith only [hx.1], by rw [hB', hS']; exact hx.2.2.2.2⟩)
        else if hK : m.val = K then
          P_stripK.mono (by
            have hm_eq : m = ⟨K, by omega⟩ := Fin.ext hK
            rw [hm_eq])
        else
          (fullBlk ⟨m.val, by omega⟩).1.mono (fun x hx => by
            have hs := hFull_strip ⟨m.val, by omega⟩ x ⟨hx.1, hx.2.1, hx.2.2.1, hx.2.2.2.1⟩
            have hB : Bst m.castSucc = C m.val :=
              hBst_mid _ (by simp only [Fin.val_castSucc]; exact h0) (by simp only [Fin.val_castSucc]; omega)
            have hS : Sst m.castSucc = T m.val :=
              hSst_mid _ (by simp only [Fin.val_castSucc]; exact h0) (by simp only [Fin.val_castSucc]; omega)
            have hB' : Bst m.succ = C (m.val + 1) := hBst_mid _ (by simp only [Fin.val_succ]; omega) (by simp only [Fin.val_succ]; omega)
            have hS' : Sst m.succ = T (m.val + 1) := hSst_mid _ (by simp only [Fin.val_succ]; omega) (by simp only [Fin.val_succ]; omega)
            have hY' : Yst m = Y m.val := hYst_pos _ h0
            exact ⟨hs.1, hs.2.1, by rw [hY']; exact hx.1, hs.2.2.2.1,
              by rw [hB, hS]; exact hs.2.2.2.2.1, by rw [hB', hS']; exact hs.2.2.2.2.2⟩)
      -- Disjointness between distinct strips `m1 ≠ m2` (separated along intermediate cut `C (m+1) - T (m+1) y`!)
      have hSep_strips : ∀ m1 m2 : Fin (K + 1), m1 ≠ m2 → ∀ i j,
          Disjoint ((P_strips m1).squares i).openRegion ((P_strips m2).squares j).openRegion := fun m1 m2 hne i j => by
        rw [Set.disjoint_left]; intro x hx1 hx2
        have h1 := (P_strips m1).hIn i (((P_strips m1).squares i).openRegion_subset_closedRegion hx1)
        have h2 := (P_strips m2).hIn j (((P_strips m2).squares j).openRegion_subset_closedRegion hx2)
        have hx1_nn : 0 ≤ x 1 := by linarith only [h1.2.2.1, Nat.cast_nonneg (α := ℝ) (Yst m1)]
        have hx1_le25 : x 1 ≤ 25 / T0 ^ 2 := by
          have h1le : (1 : ℝ) ≤ 1 / T0 ^ 2 := by rw [le_div_iff₀ (by positivity)]; nlinarith only [hT0_pos, hT0_le]
          have h22 : 20 / T0 ^ 2 + 1 / T0 ^ 2 + 1 / T0 ^ 2 ≤ 25 / T0 ^ 2 := by
            have : 20 / T0 ^ 2 + 1 / T0 ^ 2 + 1 / T0 ^ 2 = 22 / T0 ^ 2 := by ring
            rw [this]; exact div_le_div_of_nonneg_right (by norm_num) (by positivity)
          nlinarith only [h1.2.2.2.1, h1.2.1, hχ_hi, hzw_le1, h1le, h22, hz_pos]
        have hval : m1.val ≠ m2.val := fun hv => hne (Fin.ext hv)
        rcases lt_or_gt_of_ne hval with hlt | hgt
        · let u : Fin 2 → ℝ := vec2 1 (Sst m1.succ)
          have hlt1 : dot2 u x < Bst m1.succ := openRegion_strict_halfspace ((P_strips m1).squares i)
            (Or.inl one_ne_zero)
            (fun y hy => by
              have hy' := (P_strips m1).hIn i hy
              change dot2 u y ≤ Bst m1.succ; simp only [dot2, u, vec2_0, vec2_1, one_mul]; exact hy'.2.2.2.2.2) hx1
          simp only [dot2, u, vec2_0, vec2_1, one_mul] at hlt1
          have hmono := hCut_mono m1.succ m2.castSucc (x 1) (by simp only [Fin.val_succ, Fin.val_castSucc]; omega) hx1_nn hx1_le25
          linarith only [hlt1, hmono, h2.2.2.2.2.1]
        · let u : Fin 2 → ℝ := vec2 1 (Sst m2.succ)
          have hlt2 : dot2 u x < Bst m2.succ := openRegion_strict_halfspace ((P_strips m2).squares j)
            (Or.inl one_ne_zero)
            (fun y hy => by
              have hy' := (P_strips m2).hIn j hy
              change dot2 u y ≤ Bst m2.succ; simp only [dot2, u, vec2_0, vec2_1, one_mul]; exact hy'.2.2.2.2.2) hx2
          simp only [dot2, u, vec2_0, vec2_1, one_mul] at hlt2
          have hmono := hCut_mono m2.succ m1.castSucc (x 1) (by simp only [Fin.val_succ, Fin.val_castSucc]; omega) hx1_nn hx1_le25
          linarith only [hlt2, hmono, h1.2.2.2.2.1]
      have hUpper_ex : ∃ P : RegionPacking (rightTrapezoid χ' z (w : ℝ)),
          P.card = ∑ m : Fin (K + 1), (P_strips m).card ∧
          ∀ j : Fin P.card, ∃ (m : Fin (K + 1)) (idx : Fin (P_strips m).card),
            P.squares j = (P_strips m).squares idx := by
        let g := RegionPacking.glueFin (Ω := rightTrapezoid χ' z (w : ℝ)) Ω_strip P_strips
          (fun m x hx => ⟨hx.1, hx.2.1, by linarith only [hx.2.2.1, Nat.cast_nonneg (α := ℝ) (Yst m)], hx.2.2.2.1⟩)
          hSep_strips
        exact ⟨g.1, g.2, fun j => ⟨_, _, rfl⟩⟩
      rcases hUpper_ex with ⟨P_upper, hP_upper_card, hU_mem⟩
      -- Disjointness between `P_stair` and `P_upper`!
      have hSep_stair_upper : ∀ i j, Disjoint (P_stair.squares i).openRegion (P_upper.squares j).openRegion := fun i j => by
        rw [Set.disjoint_left]; intro x hxi hxj
        have hst := P_stair.hIn i ((P_stair.squares i).openRegion_subset_closedRegion hxi)
        rcases hU_mem j with ⟨m, idx, hsq⟩
        rw [hsq] at hxj
        have hygt : (Yst m : ℝ) < dot2 (vec2 0 1) x :=
          openRegion_strict_halfspace_ge ((P_strips m).squares idx)
            (Or.inr one_ne_zero) (fun y hy => by
              have hy' := (P_strips m).hIn idx hy
              simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add]; exact hy'.2.2.1) hxj
        simp only [dot2, vec2_0, vec2_1, zero_mul, one_mul, zero_add] at hygt
        let uL : Fin 2 → ℝ := vec2 1 (Sst m.castSucc)
        have hxL : Bst m.castSucc < dot2 uL x := openRegion_strict_halfspace_ge ((P_strips m).squares idx)
          (Or.inl one_ne_zero)
          (fun y hy => by
            have hy' := (P_strips m).hIn idx hy
            change Bst m.castSucc ≤ dot2 uL y; simp only [dot2, uL, vec2_0, vec2_1, one_mul]; exact hy'.2.2.2.2.1) hxj
        let uR : Fin 2 → ℝ := vec2 1 (Sst m.succ)
        have hxR : dot2 uR x < Bst m.succ := openRegion_strict_halfspace ((P_strips m).squares idx)
          (Or.inl one_ne_zero)
          (fun y hy => by
            have hy' := (P_strips m).hIn idx hy
            change dot2 uR y ≤ Bst m.succ; simp only [dot2, uR, vec2_0, vec2_1, one_mul]; exact hy'.2.2.2.2.2) hxj
        simp only [dot2, uL, uR, vec2_0, vec2_1, one_mul] at hxL hxR
        rcases hst.2.2.2.2 m hygt with hle | hge
        · linarith only [hxL, hle]
        · linarith only [hxR, hge]
      let P_all : RegionPacking (rightTrapezoid χ' z (w : ℝ)) := P_stair.append P_upper
        (fun x hx => ⟨hx.1, hx.2.1, hx.2.2.1, by nlinarith only [hx.2.2.2.1, hYmax_le_χ, hx.1, hz_pos]⟩)
        (subset_refl _) hSep_stair_upper
      refine ⟨P_all, ?_⟩
      -- Exact card accounting & telescoping area bound for `1 ≤ K`!
      have hcard_upper : (P_upper.card : ℝ) = (P_step01.card : ℝ) + (P_lwall.card : ℝ) +
          (∑ m : Fin K, (M m.val : ℝ) * (P_full m.val : ℝ)) +
          (M K : ℝ) * (P_term : ℝ) + (P_rwall_lo.card : ℝ) + (P_rwall_hi.card : ℝ) := by
        rw [hP_upper_card, Nat.cast_sum,
          chunk_fin_sum_split hK1 (fun m : Fin (K + 1) => ((P_strips m).card : ℝ)),
          chunk_finK_sum_split hK1 (fun m : Fin K => (M m.val : ℝ) * (P_full m.val : ℝ))]
        have hc0 : ((P_strips ⟨0, by omega⟩).card : ℝ) =
            (P_step01.card : ℝ) + (P_lwall.card : ℝ) + (M 0 : ℝ) * (P_full 0 : ℝ) := by
          change ((P_step01.card + (P_lwall.card + P_blk0.card) : ℕ) : ℝ) = _
          have hpb0 : P_blk0.card = M 0 * P_full 0 := (fullBlk ⟨0, hK1⟩).2
          rw [hpb0]; push_cast; ring
        have hcK : ((P_strips ⟨K, by omega⟩).card : ℝ) =
            (M K : ℝ) * (P_term : ℝ) + (P_rwall_lo.card : ℝ) + (P_rwall_hi.card : ℝ) := by
          have hne0 : (⟨K, by omega⟩ : Fin (K + 1)).val ≠ 0 := hK0
          dsimp only [P_strips]; simp only [hne0, ↓reduceDIte]
          change ((P_term_blk.card + (P_rwall_lo.card + P_rwall_hi.card) : ℕ) : ℝ) = _
          rw [hP_term_card]; push_cast; ring
        have hcMid : ∀ m ∈ (Finset.univ : Finset (Fin K)).erase ⟨0, hK1⟩,
            ((P_strips m.castSucc).card : ℝ) = (M m.val : ℝ) * (P_full m.val : ℝ) := fun m hm => by
          have hm0 : m.val ≠ 0 := fun hv => (Finset.mem_erase.mp hm).1 (Fin.ext hv)
          have hmK : m.val < K := m.isLt
          have hne0 : m.castSucc.val ≠ 0 := by simp only [Fin.val_castSucc]; exact hm0
          have hneK : m.castSucc.val ≠ K := by simp only [Fin.val_castSucc]; omega
          dsimp only [P_strips]; simp only [hne0, hneK, ↓reduceDIte]
          change (((fullBlk ⟨m.val, hmK⟩).1.card : ℕ) : ℝ) = _
          have hpm := (fullBlk ⟨m.val, hmK⟩).2
          rw [hpm]; push_cast; ring
        rw [hc0, hcK, Finset.sum_congr rfl hcMid]; ring
      -- Bound staircase TV: `TV ≤ 4000 * (w * T0 + w * z / T0)`!
      have hTV_bd : (∑ k : Fin (K + 1 - 1),
          |(Yst ⟨k.val + 1, by omega⟩ : ℝ) - (Yst ⟨k.val, by omega⟩ : ℝ)|) ≤
          2000 * ((w : ℝ) * T0 + (w : ℝ) * z / T0) := by
        have hterm : ∀ k : Fin (K + 1 - 1),
            |(Yst ⟨k.val + 1, by omega⟩ : ℝ) - (Yst ⟨k.val, by omega⟩ : ℝ)| ≤
            100 * (1 + z / T0 ^ 2 + T0 / z) := fun k => by
          by_cases hk0 : k.val = 0
          · dsimp only [Yst]; simp [hk0]; positivity
          · have hk1 : 1 ≤ k.val := by omega
            have hkK : k.val < K := by omega
            have hne1 : k.val + 1 ≠ 0 := by omega
            dsimp only [Yst]; simp only [hk0, hne1, ↓reduceIte]
            exact hY_step_bd k.val hk1 hkK
        calc ∑ k : Fin (K + 1 - 1), |(Yst ⟨k.val + 1, by omega⟩ : ℝ) - (Yst ⟨k.val, by omega⟩ : ℝ)|
            ≤ ∑ _k : Fin (K + 1 - 1), (100 * (1 + z / T0 ^ 2 + T0 / z)) :=
              Finset.sum_le_sum fun k _ => hterm k
          _ = (K : ℝ) * (100 * (1 + z / T0 ^ 2 + T0 / z)) := by
              simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, Nat.add_sub_cancel]
          _ ≤ (4 * (w : ℝ) * z) * (100 * (1 + z / T0 ^ 2 + T0 / z)) :=
              mul_le_mul_of_nonneg_right hK_bound (by positivity)
          _ = 400 * ((w : ℝ) * z + (w : ℝ) * z ^ 2 / T0 ^ 2 + (w : ℝ) * T0) := by
              field_simp [hz_pos.ne', hT0_pos.ne']; ring
          _ ≤ 2000 * ((w : ℝ) * T0 + (w : ℝ) * z / T0) := by
              have h1 : (w : ℝ) * z ≤ (w : ℝ) * T0 := mul_le_mul_of_nonneg_left hz_le_T0 (Nat.cast_nonneg _)
              have h2 : (w : ℝ) * z ^ 2 / T0 ^ 2 ≤ (w : ℝ) * z / T0 := by
                have hwz_nn : 0 ≤ (w : ℝ) * z := mul_nonneg (Nat.cast_nonneg _) hz_pos.le
                have hnum : (w : ℝ) * z ^ 2 ≤ (w : ℝ) * z * T0 := by
                  calc (w : ℝ) * z ^ 2 = ((w : ℝ) * z) * z := by ring
                    _ ≤ ((w : ℝ) * z) * T0 := mul_le_mul_of_nonneg_left hz_le_T0 hwz_nn
                calc (w : ℝ) * z ^ 2 / T0 ^ 2 ≤ ((w : ℝ) * z * T0) / T0 ^ 2 :=
                      div_le_div_of_nonneg_right hnum (by positivity)
                  _ = (w : ℝ) * z / T0 := by field_simp [hT0_pos.ne']
              linarith only [h1, h2, show 0 ≤ (w : ℝ) * T0 by positivity, show 0 ≤ (w : ℝ) * z / T0 by positivity]
      -- Bound sum of full-block deficits over `m : Fin K`!
      have hFull_def_sum : (∑ m : Fin K,
          (trapCutArea χ' z (C (m.val + 1)) (T (m.val + 1)) - trapCutArea χ' z (C m.val) (T m.val) -
            (Y m.val : ℝ) * ((C (m.val + 1) - C m.val) - (1 / 2 : ℝ) * (T (m.val + 1) - T m.val) * (Y m.val : ℝ)) -
            (M m.val : ℝ) * (P_full m.val : ℝ))) ≤
          400 * ((w : ℝ) * z / T0 + (w : ℝ) * T0) :=
        chunk_full_def_sum_le w hT0_pos hT0_le hz_pos hz_le_T hz_le_q hz_le_T0 K hInv_le_K hK_bound
      -- Combine telescoping `trapCutArea` across `0 → C 0 → C 1 → ... → C K → C_hi → w`!
      have hTele_F : ∑ m : Fin K,
          (trapCutArea χ' z (C (m.val + 1)) (T (m.val + 1)) - trapCutArea χ' z (C m.val) (T m.val)) =
          trapCutArea χ' z (C K) (T K) - trapCutArea χ' z (C 0) (T 0) :=
        chunk_fin_telescope K (fun i => trapCutArea χ' z (C i) (T i))
      -- Exact lower-area sum identity:
      -- `L_tot_stair + wall_step01 = L_bot_left(Y 0) + ∑_{m < K} L_bot(m) + P_term*lam_K*Y_K + L_bot_right(Y K)`!
      have hsK_ch : chS χ' z T0 hT0_pos hz_pos hz_le_q K = C K - T K * (Y K : ℝ) := hsK_def
      have hChi_eq_K : C_hi = C K + (P_term : ℝ) * (B K).lam := by
        dsimp only [C_hi, chChi]; rw [hsK_ch]; ring
      have hLower_exact := chunk_lower_area_identity K hK1 w C T Y hY10
        ((P_term : ℝ) * (B K).lam) C_hi hChi_eq_K Bst Sst Yst
        hBst_0 hBst_K1 hBst_mid hSst_0 hSst_K1 hSst_mid hYst_0 hYst_pos
      -- Combine ALL bounds!
      have hL_split := trapCutArea_left_wall_le (C := C 0) (T := T 0) hT0_pos.le hz_pos.le (Y 0) H_left hY0_le_Hleft hHleft_le
        (by linarith only [hC0_wall, show 0 < 20 / T0 by positivity])
      have hPart_id := trapCutArea_partial_block_identity_at (χ := χ') (C := C K)
        (clampT_pos hT0_pos (T K)) (clampT_le (T K))
        hz_pos hz_le_q hTcK (Y K) (M K) P_term J_s
      have hR_id := trapCutArea_right_wall_identity (χ := χ') (W := (w : ℝ)) (C := C_hi) hTK_pos.le hz_pos.le (Y K) H_R (le_trans (Nat.le_add_right _ _) hYK_Js_le_HR)
      have hR_piece := right_wall_piecewise_split_identity_at (W := (w : ℝ)) (s := s K)
        (clampT_pos hT0_pos (T K)) (clampT_le (T K))
        hz_pos hz_le_q hTcK (Y K) P_term J_s H_R hYK_Js_le_HR
      have hRlo_eq : (w : ℝ) - (C_lo - (B K).T' * (Y K : ℝ)) = (w : ℝ) - (s K + (P_term : ℝ) + (B K).c0) := by
        dsimp only [C_lo, chClo]; ring
      have hRlo_sub : ((Y K + J_s - Y K : ℕ) : ℝ) = (J_s : ℝ) := by rw [Nat.add_sub_cancel_left]
      have hP_rwall_lo' : rightTrapezoidArea ((w : ℝ) - (s K + (P_term : ℝ) + (B K).c0)) (B K).T' (J_s : ℝ) -
          (P_rwall_lo.card : ℝ) ≤ E_wall := by
        simpa only [hRlo_eq, hRlo_sub] using hP_rwall_lo
      have hcard_tot : (P_all.card : ℝ) = (P_stair.card : ℝ) + (P_upper.card : ℝ) := by
        change ((P_stair.card + P_upper.card : ℕ) : ℝ) = _; push_cast; ring
      have hArea_eq : rightTrapezoidArea χ' z (w : ℝ) = trapCutArea χ' z (w : ℝ) 0 :=
        (trapCutArea_vertical χ' z (w : ℝ)).symm
      rw [hArea_eq, hcard_tot, hcard_upper]
      have hSum_split : ∑ m : Fin K,
          (trapCutArea χ' z (C (m.val + 1)) (T (m.val + 1)) - trapCutArea χ' z (C m.val) (T m.val) -
            (Y m.val : ℝ) * ((C (m.val + 1) - C m.val) - (1 / 2 : ℝ) * (T (m.val + 1) - T m.val) * (Y m.val : ℝ)) -
            (M m.val : ℝ) * (P_full m.val : ℝ)) =
          (trapCutArea χ' z (C K) (T K) - trapCutArea χ' z (C 0) (T 0)) -
          (∑ m : Fin K, (Y m.val : ℝ) * ((C (m.val + 1) - C m.val) - (1 / 2 : ℝ) * (T (m.val + 1) - T m.val) * (Y m.val : ℝ))) -
          (∑ m : Fin K, (M m.val : ℝ) * (P_full m.val : ℝ)) := by
        rw [Finset.sum_sub_distrib, Finset.sum_sub_distrib, hTele_F]
      have hFull_def_sum' := hSum_split ▸ hFull_def_sum
      have hsK_ch' : chS χ' z T0 hT0_pos hz_pos hz_le_q K = C K - T K * (Y K : ℝ) := hsK_def
      have hηK_eq : (χ' - (Y K : ℝ)) + z * (C K - T K * (Y K : ℝ)) - (M K : ℝ) * (B K).a * (B K).d - (B K).w = η K := by
        dsimp only [η]; rw [hsK_def]
      have hChiK_eq : C K - T K * (Y K : ℝ) + (P_term : ℝ) * (B K).lam + T K * (Y K : ℝ) = C_hi := by
        dsimp only [C_hi, chChi]; rw [hsK_ch']
      dsimp only at hL_split hPart_id hR_id hR_piece
      rw [hηK_eq, hChiK_eq] at hPart_id
      have hChiK_eq2 : s K + (P_term : ℝ) * (B K).lam + T K * (Y K : ℝ) = C_hi := rfl
      rw [hChiK_eq2] at hR_piece
      have hLeft_cap' : (C 0 - T 0 * (H_left : ℝ)) * ((χ' - (H_left : ℝ)) + z * (C 0 - T 0 * (H_left : ℝ))) ≤
          200 / T0 := hLeft_cap
      have hRight_cap' : ((w : ℝ) - (C_hi - T K * (H_R : ℝ))) *
          ((χ' - (H_R : ℝ)) + (1 / 2 : ℝ) * z * ((w : ℝ) + (C_hi - T K * (H_R : ℝ)))) +
          T K * (χ' - (H_R : ℝ) + z * (C_hi - T K * (H_R : ℝ))) ^ 2 / (2 * (1 + z * T K)) ≤ 600 / T0 := hRight_cap
      have hPart_def' : (P_term : ℝ) * (B K).lam * ((B K).w + η K) / (B K).d + (J_s : ℝ) * (B K).c0 +
          ((B K).κ / (2 * (B K).Z ^ 2)) * ((P_term : ℝ) - (B K).Z * (J_s : ℝ)) ^ 2 ≤
          4 * (w : ℝ) * T0 + 30 / T0 := hPart_def
      have hT0_scale : 200 / T0 + 600 / T0 + 30 / T0 = 830 * (1 / T0) := by ring
      have hnn1 : 0 ≤ (w : ℝ) * T0 := by positivity
      have hnn2 : 0 ≤ (w : ℝ) * z / T0 := by positivity
      have hnn3 : 0 ≤ 1 / T0 := by positivity
      linarith only [hL_split, hPart_id, hR_id, hR_piece, hLower_exact, hP_stair, hP_step01,
        hP_lwall, hP_rwall_lo', hP_rwall_hi, hLeft_cap', hRight_cap', hPart_def', hTV_bd, hFull_def_sum',
        hT0_scale, hnn1, hnn2, hnn3, hEw_nn]

/-! ## Section 3: Chunked Arbitrary-Height Integer-Width Trapezoid Packer -/

/-- **Chunked Generic Integer-Width Trapezoid Packer (`packTrapezoidInt`)**:
Slices `rightTrapezoid χ z W_int` (for ANY `χ ≥ 20 / T0^2`, ANY `W_int : ℕ`, `T0 ∈ (0, 1/100]`,
`z ∈ (0, 16 T0^2]` with `T0^3 ≤ z / 20`, and ANY `WallOracle T0 E_wall`) into vertical chunks
of integer width `≤ ⌊1 / (200 * T0^3)⌋`, peels off exact zero-waste integer bottom rectangles
`[0, w_r] × [0, ⌊χ_r - 20/T0^2⌋]` from each chunk, and invokes `packTrapezoidChunk`,
achieving total waste
`≤ 100000 * (W_int * T0 + W_int * z / T0 + (1 + 400 * W_int * T0^3) * (1 / T0 + E_wall))`! -/
theorem packTrapezoidInt {T0 z χ E_wall : ℝ} (W_int : ℕ)
    (hT0_pos : 0 < T0) (hT0_le : T0 ≤ 1 / 100)
    (hz_pos : 0 < z) (hz_le_T : z ≤ 16 * T0 ^ 2) (hT3_le : T0 ^ 3 ≤ z / 20)
    (hχ_ge : 20 / T0 ^ 2 ≤ χ)
    (hEw_nn : 0 ≤ E_wall) (hO : WallOracle T0 E_wall) :
    ∃ P : RegionPacking (rightTrapezoid χ z (W_int : ℝ)),
      rightTrapezoidArea χ z (W_int : ℝ) - (P.card : ℝ) ≤
        100000 * ((W_int : ℝ) * T0 + (W_int : ℝ) * z / T0 +
          (1 + 400 * (W_int : ℝ) * T0 ^ 3) * (1 / T0 + E_wall)) := by
  let W_max : ℕ := Nat.floor (1 / (200 * T0 ^ 3))
  have hWmax_ge : 1 / (400 * T0 ^ 3) ≤ (W_max : ℝ) := by
    have h1 : (5000 : ℝ) ≤ 1 / (200 * T0 ^ 3) := by rw [le_div_iff₀ (by positivity)]; nlinarith
    have hfl : 1 / (200 * T0 ^ 3) - 1 < (W_max : ℝ) := by dsimp only [W_max]; linarith [Nat.lt_floor_add_one (1 / (200 * T0 ^ 3))]
    have h2 : 1 / (400 * T0 ^ 3) + 1 ≤ 1 / (200 * T0 ^ 3) := by
      have : 1 / (200 * T0 ^ 3) - 1 / (400 * T0 ^ 3) = 1 / (400 * T0 ^ 3) := by
        field_simp [hT0_pos.ne']; ring
      linarith
    linarith
  have hWmax_pos : 1 ≤ W_max := by
    have : (1 : ℝ) ≤ (W_max : ℝ) := by
      have : (1 : ℝ) ≤ 1 / (400 * T0 ^ 3) := by rw [le_div_iff₀ (by positivity)]; nlinarith
      linarith
    exact_mod_cast this
  have hWmax_le : (W_max : ℝ) ≤ 1 / (200 * T0 ^ 3) := Nat.floor_le (by positivity)
  -- Helper: pack a single chunk `rightTrapezoid χ_r z w_r` for ANY `χ_r ≥ 20/T0^2` and `w_r ≤ W_max`
  -- by peeling off the exact zero-waste integer bottom rectangle `[0, w_r] × [0, H_peel]`!
  have hSingle : ∀ (χ_r : ℝ) (w_r : ℕ), 20 / T0 ^ 2 ≤ χ_r → w_r ≤ W_max →
      ∃ P : RegionPacking (rightTrapezoid χ_r z (w_r : ℝ)),
        rightTrapezoidArea χ_r z (w_r : ℝ) - (P.card : ℝ) ≤
          50000 * ((w_r : ℝ) * T0 + (w_r : ℝ) * z / T0 + 1 / T0 + E_wall) := by
    intro χ_r w_r hχr hwr
    let H_peel : ℕ := Nat.floor (χ_r - 20 / T0 ^ 2)
    let χ' : ℝ := χ_r - (H_peel : ℝ)
    have hH_le : (H_peel : ℝ) ≤ χ_r - 20 / T0 ^ 2 := Nat.floor_le (by linarith)
    have hH_gt : χ_r - 20 / T0 ^ 2 - 1 < (H_peel : ℝ) := by
      dsimp only [H_peel]; linarith [Nat.lt_floor_add_one (χ_r - 20 / T0 ^ 2)]
    have hχ'_lo : 20 / T0 ^ 2 ≤ χ' := by dsimp only [χ']; linarith
    have hχ'_hi : χ' ≤ 20 / T0 ^ 2 + 1 := by dsimp only [χ']; linarith
    have hwr_R : (w_r : ℝ) ≤ 1 / (200 * T0 ^ 3) := le_trans (by exact_mod_cast hwr) hWmax_le
    rcases packTrapezoidChunk w_r hT0_pos hT0_le hz_pos hz_le_T hT3_le
      hχ'_lo hχ'_hi hwr_R hEw_nn hO with ⟨P_top, hP_top⟩
    let P_bot := (axisGrid2D w_r H_peel).1
    let P_top_sh := P_top.translate (vec2 0 (H_peel : ℝ))
    let P_comb : RegionPacking (rightTrapezoid χ_r z (w_r : ℝ)) := P_bot.appendHalfspace P_top_sh
      (fun x hx => by
        have h0 := hx 0 (Set.mem_univ 0); have h1 := hx 1 (Set.mem_univ 1)
        simp only [Set.mem_Icc, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one] at h0 h1
        have hHχ : (H_peel : ℝ) ≤ χ_r := by linarith [show 0 ≤ 20 / T0 ^ 2 by positivity]
        exact ⟨h0.1, h0.2, h1.1, by nlinarith [h1.2, h0.1]⟩)
      (fun x hx => by
        change 0 ≤ x 0 - 0 ∧ x 0 - 0 ≤ (w_r : ℝ) ∧ 0 ≤ x 1 - (H_peel : ℝ) ∧
          x 1 - (H_peel : ℝ) ≤ χ' + z * (x 0 - 0) at hx
        dsimp only [χ'] at hx
        exact ⟨by linarith [hx.1], by linarith [hx.2.1],
          by linarith [hx.2.2.1, Nat.cast_nonneg (α := ℝ) H_peel], by linarith [hx.2.2.2]⟩)
      (u := vec2 0 1) (Or.inr one_ne_zero) (H_peel : ℝ)
      (fun x hx => by
        have h1 := hx 1 (Set.mem_univ 1)
        simp only [Set.mem_Icc, Matrix.cons_val_one, Matrix.cons_val_fin_one] at h1
        simp [dot2, h1.2])
      (fun x hx => by
        change 0 ≤ x 0 - 0 ∧ x 0 - 0 ≤ (w_r : ℝ) ∧ 0 ≤ x 1 - (H_peel : ℝ) ∧ _ at hx
        simp [dot2]; linarith [hx.2.2.1])
    refine ⟨P_comb, ?_⟩
    have hcard : (P_comb.card : ℝ) = (w_r : ℝ) * (H_peel : ℝ) + (P_top.card : ℝ) := by
      have hbc : P_bot.card = w_r * H_peel := by
        dsimp only [P_bot]; rw [(axisGrid2D w_r H_peel).2]
      change ((P_bot.card + P_top.card : ℕ) : ℝ) = _
      rw [hbc]; push_cast; ring
    have harea : rightTrapezoidArea χ_r z (w_r : ℝ) = (w_r : ℝ) * (H_peel : ℝ) + rightTrapezoidArea χ' z (w_r : ℝ) := by
      unfold rightTrapezoidArea; dsimp only [χ']; ring
    rw [harea, hcard]; linarith
  -- Slice `[0, W_int]` into `N_ch := W_int / W_max + 1` chunks!
  let q_ch : ℕ := W_int / W_max
  let r_ch : ℕ := W_int % W_max
  let N_ch : ℕ := q_ch + 1
  let w_k : Fin N_ch → ℕ := fun k => if k.val < q_ch then W_max else r_ch
  let x_k : Fin N_ch → ℕ := fun k => k.val * W_max
  have hsum_w : ∑ k : Fin N_ch, w_k k = W_int := by
    rw [Fin.sum_univ_castSucc]
    have h1 : ∑ k : Fin q_ch, w_k k.castSucc = q_ch * W_max := by
      have hpt : ∀ k : Fin q_ch, w_k k.castSucc = W_max := fun k => by simp [w_k, k.isLt]
      simp [hpt]
    have h2 : w_k (Fin.last q_ch) = r_ch := by simp [w_k, Fin.last]
    rw [h1, h2]; dsimp only [q_ch, r_ch]; linarith [Nat.div_add_mod W_int W_max]
  let P_ch : ∀ k : Fin N_ch,
      { P : RegionPacking
          {x : Fin 2 → ℝ | (x_k k : ℝ) ≤ x 0 ∧ x 0 ≤ (x_k k : ℝ) + (w_k k : ℝ) ∧
            0 ≤ x 1 ∧ x 1 ≤ χ + z * x 0} //
        rightTrapezoidArea (χ + z * (x_k k : ℝ)) z (w_k k : ℝ) - (P.card : ℝ) ≤
          50000 * ((w_k k : ℝ) * T0 + (w_k k : ℝ) * z / T0 + 1 / T0 + E_wall) } := fun k =>
    have hχk : 20 / T0 ^ 2 ≤ χ + z * (x_k k : ℝ) := by
      have : 0 ≤ z * (x_k k : ℝ) := by positivity
      linarith
    have hwk_le : w_k k ≤ W_max := by
      dsimp only [w_k]; split_ifs
      · exact le_rfl
      · exact (Nat.mod_lt W_int (by omega : 0 < W_max)).le
    let ex := hSingle (χ + z * (x_k k : ℝ)) (w_k k) hχk hwk_le
    let P0 := (Classical.choose ex).translate (vec2 (x_k k : ℝ) 0)
    ⟨P0.mono (fun x hx => by
      change 0 ≤ x 0 - (x_k k : ℝ) ∧ x 0 - (x_k k : ℝ) ≤ (w_k k : ℝ) ∧
        0 ≤ x 1 - 0 ∧ x 1 - 0 ≤ (χ + z * (x_k k : ℝ)) + z * (x 0 - (x_k k : ℝ)) at hx
      exact ⟨by linarith [hx.1], by linarith [hx.2.1], by linarith [hx.2.2.1], by linarith [hx.2.2.2]⟩),
     Classical.choose_spec ex⟩
  have hIn_ch : ∀ k : Fin N_ch,
      {x : Fin 2 → ℝ | (x_k k : ℝ) ≤ x 0 ∧ x 0 ≤ (x_k k : ℝ) + (w_k k : ℝ) ∧
        0 ≤ x 1 ∧ x 1 ≤ χ + z * x 0} ⊆ rightTrapezoid χ z (W_int : ℝ) := fun k x hx => by
    have hhi : x_k k + w_k k ≤ W_int := by
      dsimp only [x_k, w_k, q_ch, r_ch]
      split_ifs with hlt
      · have h1 : (k.val + 1) * W_max ≤ (W_int / W_max) * W_max := Nat.mul_le_mul_right W_max hlt
        have h2 : (W_int / W_max) * W_max ≤ W_int := Nat.div_mul_le_self W_int W_max
        nlinarith
      · have hkeq : k.val = W_int / W_max := by omega
        rw [hkeq]; linarith [Nat.div_add_mod W_int W_max]
    have hhiR : (x_k k : ℝ) + (w_k k : ℝ) ≤ (W_int : ℝ) := by exact_mod_cast hhi
    exact ⟨by linarith [hx.1, Nat.cast_nonneg (α := ℝ) (x_k k)], by linarith [hx.2.1], hx.2.2.1, hx.2.2.2⟩
  have hSep_ch : ∀ k1 k2 : Fin N_ch, k1 ≠ k2 → ∀ i j,
      Disjoint ((P_ch k1).1.squares i).openRegion ((P_ch k2).1.squares j).openRegion := fun k1 k2 hne i j => by
    rw [Set.disjoint_left]; intro x hx1 hx2
    have h1hi : dot2 (vec2 1 0) x < (x_k k1 : ℝ) + (w_k k1 : ℝ) :=
      openRegion_strict_halfspace ((P_ch k1).1.squares i) (Or.inl one_ne_zero)
        (((P_ch k1).1.hIn i).trans (fun y hy => by change dot2 (vec2 1 0) y ≤ _; simp [dot2, hy.2.1])) hx1
    have h1lo : (x_k k1 : ℝ) < dot2 (vec2 1 0) x :=
      openRegion_strict_halfspace_ge ((P_ch k1).1.squares i) (Or.inl one_ne_zero)
        (((P_ch k1).1.hIn i).trans (fun y hy => by change _ ≤ dot2 (vec2 1 0) y; simp [dot2, hy.1])) hx1
    have h2hi : dot2 (vec2 1 0) x < (x_k k2 : ℝ) + (w_k k2 : ℝ) :=
      openRegion_strict_halfspace ((P_ch k2).1.squares j) (Or.inl one_ne_zero)
        (((P_ch k2).1.hIn j).trans (fun y hy => by change dot2 (vec2 1 0) y ≤ _; simp [dot2, hy.2.1])) hx2
    have h2lo : (x_k k2 : ℝ) < dot2 (vec2 1 0) x :=
      openRegion_strict_halfspace_ge ((P_ch k2).1.squares j) (Or.inl one_ne_zero)
        (((P_ch k2).1.hIn j).trans (fun y hy => by change _ ≤ dot2 (vec2 1 0) y; simp [dot2, hy.1])) hx2
    simp only [dot2, vec2_0, vec2_1, one_mul, zero_mul, add_zero] at h1hi h1lo h2hi h2lo
    have hval : k1.val ≠ k2.val := fun hv => hne (Fin.ext hv)
    rcases lt_or_gt_of_ne hval with hlt | hgt
    · have hle : x_k k1 + w_k k1 ≤ x_k k2 := by
        dsimp only [x_k, w_k]
        have h1 : k1.val < q_ch := by omega
        simp only [h1, ↓reduceIte]
        have : k1.val + 1 ≤ k2.val := hlt
        nlinarith
      have hleR : (x_k k1 : ℝ) + (w_k k1 : ℝ) ≤ (x_k k2 : ℝ) := by exact_mod_cast hle
      linarith
    · have hle : x_k k2 + w_k k2 ≤ x_k k1 := by
        dsimp only [x_k, w_k]
        have h2 : k2.val < q_ch := by omega
        simp only [h2, ↓reduceIte]
        have : k2.val + 1 ≤ k1.val := hgt
        nlinarith
      have hleR : (x_k k2 : ℝ) + (w_k k2 : ℝ) ≤ (x_k k1 : ℝ) := by exact_mod_cast hle
      linarith
  rcases RegionPacking.glueFin _ (fun k => (P_ch k).1) hIn_ch hSep_ch with ⟨P_tot, hP_tot_card⟩
  refine ⟨P_tot, ?_⟩
  -- Exact sum of chunk trapezoid areas = `rightTrapezoidArea χ z W_int`!
  have hArea_sum : ∑ k : Fin N_ch, rightTrapezoidArea (χ + z * (x_k k : ℝ)) z (w_k k : ℝ) =
      rightTrapezoidArea χ z (W_int : ℝ) := by
    have hdiff : ∀ k : Fin N_ch, rightTrapezoidArea (χ + z * (x_k k : ℝ)) z (w_k k : ℝ) =
        rightTrapezoidArea χ z ((x_k k : ℝ) + (w_k k : ℝ)) - rightTrapezoidArea χ z (x_k k : ℝ) := fun k => by
      unfold rightTrapezoidArea; ring
    simp_rw [hdiff]
    let f : Fin (N_ch + 1) → ℝ := fun i =>
      if h : i.val < N_ch then rightTrapezoidArea χ z (x_k ⟨i.val, h⟩ : ℝ)
      else rightTrapezoidArea χ z (W_int : ℝ)
    have hpt : ∀ k : Fin N_ch,
        rightTrapezoidArea χ z ((x_k k : ℝ) + (w_k k : ℝ)) - rightTrapezoidArea χ z (x_k k : ℝ) =
        f k.succ - f k.castSucc := fun k => by
      dsimp only [f]
      have hk_lt : k.val < N_ch := k.isLt
      simp only [Fin.val_castSucc, Fin.val_succ, hk_lt, ↓reduceDIte]
      by_cases h1 : k.val + 1 < N_ch
      · simp only [h1, ↓reduceDIte]
        have hltq : k.val < q_ch := by omega
        have heq : (x_k k : ℝ) + (w_k k : ℝ) = (x_k ⟨k.val + 1, h1⟩ : ℝ) := by
          dsimp only [x_k, w_k]; simp only [hltq, ↓reduceIte]; push_cast; ring
        rw [heq]
      · simp only [h1, ↓reduceDIte]
        have heqq : k.val = q_ch := by omega
        have heq : (x_k k : ℝ) + (w_k k : ℝ) = (W_int : ℝ) := by
          have hN : x_k k + w_k k = W_int := by
            dsimp only [x_k, w_k]
            rw [heqq]
            simp only [lt_irrefl, ↓reduceIte]
            dsimp only [q_ch, r_ch]
            linarith [Nat.div_add_mod W_int W_max]
          exact_mod_cast hN
        rw [heq]
    simp_rw [hpt]
    have htele_fin : ∀ (n : ℕ) (g : Fin (n + 1) → ℝ), ∑ m : Fin n, (g m.succ - g m.castSucc) = g (Fin.last n) - g 0 := by
      intro n
      induction n with
      | zero => intro g; simp
      | succ n ihn =>
        intro g
        rw [Fin.sum_univ_castSucc]
        have hsh : ∑ i : Fin n, (g i.castSucc.succ - g i.castSucc.castSucc) =
            ∑ i : Fin n, (g i.succ.castSucc - g i.castSucc.castSucc) :=
          Finset.sum_congr rfl fun i _ => by rw [Fin.succ_castSucc]
        rw [hsh, ihn (fun i => g i.castSucc)]
        simp only [Fin.succ_last, Fin.castSucc_zero]
        ring
    rw [htele_fin N_ch f]
    dsimp only [f, Fin.last]
    have h0 : (0 : ℕ) < N_ch := Nat.succ_pos q_ch
    simp only [Fin.val_zero, h0, ↓reduceDIte, lt_irrefl]
    have hx0 : (x_k ⟨0, h0⟩ : ℝ) = 0 := by simp [x_k]
    rw [hx0]; unfold rightTrapezoidArea; ring
  have hCard_sum : (P_tot.card : ℝ) = ∑ k : Fin N_ch, ((P_ch k).1.card : ℝ) := by
    rw [hP_tot_card, Nat.cast_sum]
  rw [← hArea_sum, hCard_sum, ← Finset.sum_sub_distrib]
  have hsum_bd : ∑ k : Fin N_ch, (rightTrapezoidArea (χ + z * (x_k k : ℝ)) z (w_k k : ℝ) - ((P_ch k).1.card : ℝ)) ≤
      ∑ k : Fin N_ch, (50000 * ((w_k k : ℝ) * T0 + (w_k k : ℝ) * z / T0 + 1 / T0 + E_wall)) :=
    Finset.sum_le_sum fun k _ => (P_ch k).2
  have hsum_wR : ∑ k : Fin N_ch, (w_k k : ℝ) = (W_int : ℝ) := by
    rw [← Nat.cast_sum, hsum_w]
  have hNch_bd : (N_ch : ℝ) ≤ 1 + 400 * (W_int : ℝ) * T0 ^ 3 := by
    dsimp only [N_ch, q_ch]
    have hq_le : ((W_int / W_max : ℕ) : ℝ) ≤ (W_int : ℝ) / (W_max : ℝ) := by
      rw [le_div_iff₀ (by exact_mod_cast hWmax_pos)]
      exact_mod_cast Nat.div_mul_le_self W_int W_max
    have hdiv_le : (W_int : ℝ) / (W_max : ℝ) ≤ 400 * (W_int : ℝ) * T0 ^ 3 := by
      calc (W_int : ℝ) / (W_max : ℝ) ≤ (W_int : ℝ) / (1 / (400 * T0 ^ 3)) :=
            div_le_div_of_nonneg_left (Nat.cast_nonneg _) (by positivity) hWmax_ge
        _ = 400 * (W_int : ℝ) * T0 ^ 3 := by field_simp [hT0_pos.ne']
    push_cast; linarith
  have hRHS_eq : ∑ k : Fin N_ch, (50000 * ((w_k k : ℝ) * T0 + (w_k k : ℝ) * z / T0 + 1 / T0 + E_wall)) =
      50000 * ((W_int : ℝ) * T0 + (W_int : ℝ) * z / T0 + (N_ch : ℝ) * (1 / T0 + E_wall)) := by
    rw [← Finset.mul_sum]
    congr 1
    have hpt : ∀ k : Fin N_ch, (w_k k : ℝ) * T0 + (w_k k : ℝ) * z / T0 + 1 / T0 + E_wall =
        ((w_k k : ℝ) * T0 + (w_k k : ℝ) * (z / T0)) + (1 / T0 + E_wall) := fun _ => by ring
    simp_rw [hpt, Finset.sum_add_distrib, ← Finset.sum_mul, hsum_wR]
    simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]; ring
  rw [hRHS_eq] at hsum_bd
  have hnn1 : 0 ≤ (W_int : ℝ) * T0 := by positivity
  have hnn2 : 0 ≤ (W_int : ℝ) * z / T0 := by positivity
  have hnn3 : 0 ≤ 1 / T0 + E_wall := by positivity
  have hnn4 : 0 ≤ (1 + 400 * (W_int : ℝ) * T0 ^ 3) * (1 / T0 + E_wall) := by positivity
  have hmul_N : (N_ch : ℝ) * (1 / T0 + E_wall) ≤ (1 + 400 * (W_int : ℝ) * T0 ^ 3) * (1 / T0 + E_wall) :=
    mul_le_mul_of_nonneg_right hNch_bd hnn3
  linarith

end SquarePacking.UpperBound
