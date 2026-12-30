module

public import SquarePacking.UpperBound.BentCutBlock

/-!
# Trapezoid Cut Antiderivative, Staircase Lower Grid, and Wall Oracle (`SquarePacking.UpperBound.TrapezoidChain`)

Geometric accounting and wall-packing abstractions for bent-cut trapezoid chains:
1. Exact trapezoid cut antiderivative `trapCutArea χ z C T` and algebraic telescoping identities
   for full blocks, partial terminal blocks, left walls, right walls, and piecewise right splits;
2. Contiguous-run integer cell counting lemma `flagged_cells_card_le` and lower staircase packer
   `packStaircaseLower` (exact zero waste below `Y_min`, total waste `≤ 8 * TV`);
3. Generic wall-packing oracle `WallOracle` and rotated left/right wall packers
   (`packLeftWall_of_oracle`, `packRightWall_of_oracle`).
-/

@[expose] public section

noncomputable section

namespace SquarePacking.UpperBound

open Set BigOperators

/-! ## Section 1: Trapezoid Cut Antiderivative `trapCutArea` and Telescoping Identities -/

/-- Exact area of `{0 ≤ x ≤ C - T * y, 0 ≤ y ≤ χ + z * x}`:
`F(χ, z; C, T) = (2 * χ * C + z * C^2 - T * χ^2) / (2 * (1 + z * T))`. -/
def trapCutArea (χ z C T : ℝ) : ℝ :=
  (2 * χ * C + z * C ^ 2 - T * χ ^ 2) / (2 * (1 + z * T))

theorem trapCutArea_zero (χ z : ℝ) : trapCutArea χ z 0 0 = 0 := by
  unfold trapCutArea; ring

theorem trapCutArea_vertical (χ z W : ℝ) : trapCutArea χ z W 0 = rightTrapezoidArea χ z W := by
  unfold trapCutArea rightTrapezoidArea; ring

theorem trapCutArea_shift_Y (χ z Y s T : ℝ) (hd : 1 + z * T ≠ 0) :
    trapCutArea χ z (s + T * Y) T =
      trapCutArea (χ - Y) z s T + Y * (s + (1 / 2 : ℝ) * T * Y) := by
  unfold trapCutArea
  have h2d : 2 * (1 + z * T) ≠ 0 := mul_ne_zero two_ne_zero hd
  calc (2 * χ * (s + T * Y) + z * (s + T * Y) ^ 2 - T * χ ^ 2) / (2 * (1 + z * T))
      = ((2 * (χ - Y) * s + z * s ^ 2 - T * (χ - Y) ^ 2) +
          Y * (s + (1 / 2 : ℝ) * T * Y) * (2 * (1 + z * T))) / (2 * (1 + z * T)) := by
        congr 1; ring
    _ = (2 * (χ - Y) * s + z * s ^ 2 - T * (χ - Y) ^ 2) / (2 * (1 + z * T)) +
          Y * (s + (1 / 2 : ℝ) * T * Y) := by rw [add_div, mul_div_cancel_right₀ _ h2d]

/-- Exact algebraic identity across a full bent-cut block. -/
theorem trapCutArea_full_block_identity {T z χ C : ℝ} (hT0 : 0 < T) (hT1 : T ≤ 1 / 4)
    (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) (Y M P : ℕ)
    (hT'_nn : 0 ≤ (mkBentCutParams hT0 hT1 hz0 hz1).T') :
    let B := mkBentCutParams hT0 hT1 hz0 hz1
    let s : ℝ := C - T * (Y : ℝ)
    let C' : ℝ := s + (P : ℝ) + B.c0 + B.T' * (Y : ℝ)
    let η : ℝ := (χ - (Y : ℝ)) + z * s - (M : ℝ) * B.a * B.d - B.w
    let eR : ℝ := z * ((P : ℝ) - (M : ℝ) * B.Z) + B.w + η + z * B.c0
    let L_bot : ℝ := (Y : ℝ) * ((C' - C) - (1 / 2 : ℝ) * (B.T' - T) * (Y : ℝ))
    trapCutArea χ z C' B.T' - trapCutArea χ z C T - L_bot =
      (M : ℝ) * ((P : ℝ) + B.c0) + (1 / 2 : ℝ) * B.κ * (M : ℝ) ^ 2 -
        ((M : ℝ) * B.q * B.d - B.w - η) ^ 2 / (2 * z * B.d) + eR ^ 2 / (2 * z * B.d') := by
  intro B s C' η eR L_bot
  have hid := bentCutParams_identities hT0 hT1 hz0 hz1
  have haq := hid.2.1.2.2.2.2.2
  have hκ_eq := hid.2.2.2.2.2.1
  have hqad := hid.2.2.2.2.2.2.2.1
  have hd_pos : 0 < B.d := by linarith [hid.2.2.2.1.1]
  have hd'_pos : 0 < B.d' := by change 0 < 1 + z * B.T'; nlinarith
  have hC_eq : C = s + T * (Y : ℝ) := by dsimp only [s]; ring
  have hC'_eq : C' = (s + (P : ℝ) + B.c0) + B.T' * (Y : ℝ) := rfl
  rw [hC'_eq, trapCutArea_shift_Y χ z (Y : ℝ) (s + (P : ℝ) + B.c0) B.T' hd'_pos.ne',
    hC_eq, trapCutArea_shift_Y χ z (Y : ℝ) s T hd_pos.ne']
  have hL_eq : (Y : ℝ) * (s + (P : ℝ) + B.c0 + (1 / 2 : ℝ) * B.T' * (Y : ℝ)) -
      (Y : ℝ) * (s + (1 / 2 : ℝ) * T * (Y : ℝ)) = L_bot := by
    dsimp only [L_bot, C', s]; ring
  have h1 : trapCutArea (χ - (Y : ℝ)) z (s + (P : ℝ) + B.c0) B.T' +
      (Y : ℝ) * (s + (P : ℝ) + B.c0 + (1 / 2 : ℝ) * B.T' * (Y : ℝ)) -
      (trapCutArea (χ - (Y : ℝ)) z s T + (Y : ℝ) * (s + (1 / 2 : ℝ) * T * (Y : ℝ))) - L_bot =
      trapCutArea (χ - (Y : ℝ)) z (s + (P : ℝ) + B.c0) B.T' -
      trapCutArea (χ - (Y : ℝ)) z s T := by linarith
  rw [h1]
  have hsq_form : ∀ (χt st Tt : ℝ), 1 + z * Tt ≠ 0 →
      trapCutArea χt z st Tt = (χt + z * st) ^ 2 / (2 * z * (1 + z * Tt)) - χt ^ 2 / (2 * z) := by
    intro χt st Tt hne
    unfold trapCutArea
    have h2z : 2 * z ≠ 0 := mul_ne_zero two_ne_zero hz0.ne'
    have h2d : 2 * (1 + z * Tt) ≠ 0 := mul_ne_zero two_ne_zero hne
    have h2zd : 2 * z * (1 + z * Tt) ≠ 0 := mul_ne_zero h2z hne
    rw [div_sub_div _ _ h2zd h2z, div_eq_div_iff h2d (mul_ne_zero h2zd h2z)]
    ring
  rw [hsq_form (χ - (Y : ℝ)) (s + (P : ℝ) + B.c0) B.T' hd'_pos.ne',
    hsq_form (χ - (Y : ℝ)) s T hd_pos.ne']
  have ha_eq : B.a = 1 - B.q := by linarith only [haq]
  have hzκ : z * B.κ = B.q ^ 2 * B.d := by
    change B.κ = B.q ^ 2 * B.d / z at hκ_eq
    rw [hκ_eq, mul_div_cancel₀ _ hz0.ne']
  have hdd : B.d' = B.d - z * B.κ := by
    change 1 + z * (T - B.κ) = (1 + z * T) - z * B.κ; ring
  have hzZ : z * B.Z = B.q * (1 - B.q) * B.d := by
    change B.q * B.a * B.d = z * B.Z at hqad
    rw [← ha_eq]; exact hqad.symm
  have hL_num : (χ - (Y : ℝ)) + z * s = (M : ℝ) * B.d - ((M : ℝ) * B.q * B.d - B.w - η) := by
    dsimp only [η]; rw [ha_eq]; ring
  have hR_num : (χ - (Y : ℝ)) + z * (s + (P : ℝ) + B.c0) = (M : ℝ) * B.d' + eR := by
    dsimp only [eR, η]
    have hBd' : B.a * B.d + z * B.Z = B.d' := by rw [hdd, hzκ, hzZ, ha_eq]; ring
    calc (χ - (Y : ℝ)) + z * (s + (P : ℝ) + B.c0)
        = (M : ℝ) * (B.a * B.d + z * B.Z) +
            (z * ((P : ℝ) - (M : ℝ) * B.Z) + B.w +
              ((χ - (Y : ℝ)) + z * s - (M : ℝ) * B.a * B.d - B.w) + z * B.c0) := by ring
      _ = (M : ℝ) * B.d' + _ := by rw [hBd']
  have hdd' : (1 + z * B.T') = B.d' := rfl
  have hdd0 : (1 + z * T) = B.d := rfl
  rw [hdd', hdd0, hL_num, hR_num]
  set A : ℝ := (M : ℝ) * B.q * B.d - B.w - η
  have h2z : 2 * z ≠ 0 := mul_ne_zero two_ne_zero hz0.ne'
  have h2zd' : 2 * z * B.d' ≠ 0 := mul_ne_zero h2z hd'_pos.ne'
  have h2zd : 2 * z * B.d ≠ 0 := mul_ne_zero h2z hd_pos.ne'
  have hR_exp : ((M : ℝ) * B.d' + eR) ^ 2 / (2 * z * B.d') =
      (M : ℝ) ^ 2 * B.d' / (2 * z) + (M : ℝ) * eR / z + eR ^ 2 / (2 * z * B.d') := by
    rw [div_eq_iff h2zd']
    calc ((M : ℝ) * B.d' + eR) ^ 2
        = ((M : ℝ) ^ 2 * B.d' / (2 * z)) * (2 * z) * B.d' +
          ((M : ℝ) * eR / z) * z * (2 * B.d') +
          (eR ^ 2 / (2 * z * B.d')) * (2 * z * B.d') := by
            rw [div_mul_cancel₀ _ h2z, div_mul_cancel₀ _ hz0.ne', div_mul_cancel₀ _ h2zd']; ring
      _ = ((M : ℝ) ^ 2 * B.d' / (2 * z) + (M : ℝ) * eR / z + eR ^ 2 / (2 * z * B.d')) * (2 * z * B.d') := by ring
  have hL_exp : ((M : ℝ) * B.d - A) ^ 2 / (2 * z * B.d) =
      (M : ℝ) ^ 2 * B.d / (2 * z) - (M : ℝ) * A / z + A ^ 2 / (2 * z * B.d) := by
    rw [div_eq_iff h2zd]
    calc ((M : ℝ) * B.d - A) ^ 2
        = ((M : ℝ) ^ 2 * B.d / (2 * z)) * (2 * z) * B.d -
          ((M : ℝ) * A / z) * z * (2 * B.d) +
          (A ^ 2 / (2 * z * B.d)) * (2 * z * B.d) := by
            rw [div_mul_cancel₀ _ h2z, div_mul_cancel₀ _ hz0.ne', div_mul_cancel₀ _ h2zd]; ring
      _ = ((M : ℝ) ^ 2 * B.d / (2 * z) - (M : ℝ) * A / z + A ^ 2 / (2 * z * B.d)) * (2 * z * B.d) := by ring
  have heA : eR + A = z * ((P : ℝ) + B.c0 + (M : ℝ) * B.κ) := by
    dsimp only [eR, A]
    have hqκ : (M : ℝ) * (B.q * B.d - z * B.Z) = z * ((M : ℝ) * B.κ) := by
      calc (M : ℝ) * (B.q * B.d - z * B.Z)
          = (M : ℝ) * (B.q * B.d - B.q * (1 - B.q) * B.d) := by rw [hzZ]
        _ = (M : ℝ) * (B.q ^ 2 * B.d) := by ring
        _ = (M : ℝ) * (z * B.κ) := by rw [← hzκ]
        _ = z * ((M : ℝ) * B.κ) := by ring
    linarith only [hqκ]
  have hterm1 : (M : ℝ) ^ 2 * B.d' / (2 * z) - (M : ℝ) ^ 2 * B.d / (2 * z) =
      -(1 / 2 : ℝ) * B.κ * (M : ℝ) ^ 2 := by
    rw [← sub_div, ← mul_sub, hdd, show B.d - z * B.κ - B.d = -(z * B.κ) by ring]
    rw [div_eq_iff h2z]; ring
  have hterm2 : (M : ℝ) * eR / z + (M : ℝ) * A / z =
      (M : ℝ) * ((P : ℝ) + B.c0) + B.κ * (M : ℝ) ^ 2 := by
    rw [← add_div, ← mul_add, heA, show (M : ℝ) * (z * ((P : ℝ) + B.c0 + (M : ℝ) * B.κ)) =
      ((M : ℝ) * ((P : ℝ) + B.c0) + B.κ * (M : ℝ) ^ 2) * z by ring,
      mul_div_cancel_right₀ _ hz0.ne']
  rw [hR_exp, hL_exp]
  linarith only [hterm1, hterm2]

/-- Exact algebraic identity for a parallel strip adjusted by the piecewise terminal right cut. -/
theorem trapCutArea_partial_block_identity {T z χ C : ℝ} (hT0 : 0 < T) (hT1 : T ≤ 1 / 4)
    (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) (Y M P J_s : ℕ) :
    let B := mkBentCutParams hT0 hT1 hz0 hz1
    let s : ℝ := C - T * (Y : ℝ)
    let C_hi : ℝ := s + (P : ℝ) * B.lam + T * (Y : ℝ)
    let η : ℝ := (χ - (Y : ℝ)) + z * s - (M : ℝ) * B.a * B.d - B.w
    let Δ_right : ℝ := (J_s : ℝ) * B.c0 + (1 / 2 : ℝ) * B.κ * (J_s : ℝ) ^ 2 -
        (J_s : ℝ) * (P : ℝ) * (B.lam - 1)
    trapCutArea χ z C_hi T - trapCutArea χ z C T + Δ_right =
      (P : ℝ) * B.lam * (Y : ℝ) + (M : ℝ) * (P : ℝ) +
        (P : ℝ) * B.lam * (B.w + η) / B.d + (J_s : ℝ) * B.c0 +
        (B.κ / (2 * B.Z ^ 2)) * ((P : ℝ) - B.Z * (J_s : ℝ)) ^ 2 := by
  intro B s C_hi η Δ_right
  have hid := bentCutParams_identities hT0 hT1 hz0 hz1
  have halam := hid.2.1.2.2.2.2.1
  have hd_pos : 0 < B.d := by linarith [hid.2.2.2.1.1]
  have hZ_pos := hid.2.2.2.2.1
  have hquad_id := hid.2.2.2.2.2.2.2.2.2
  have hκ_def : B.κ = (B.lam - 1) * B.Z := rfl
  have hC_eq : C = s + T * (Y : ℝ) := by dsimp only [s]; ring
  have hChi_eq : C_hi = (s + (P : ℝ) * B.lam) + T * (Y : ℝ) := rfl
  rw [hChi_eq, trapCutArea_shift_Y χ z (Y : ℝ) (s + (P : ℝ) * B.lam) T hd_pos.ne',
    hC_eq, trapCutArea_shift_Y χ z (Y : ℝ) s T hd_pos.ne']
  have hdiff : trapCutArea (χ - (Y : ℝ)) z (s + (P : ℝ) * B.lam) T -
      trapCutArea (χ - (Y : ℝ)) z s T =
      (P : ℝ) * B.lam * ((χ - (Y : ℝ)) + z * s + (1 / 2 : ℝ) * z * ((P : ℝ) * B.lam)) / B.d := by
    unfold trapCutArea; change _ = _ / (1 + z * T); field_simp [hd_pos.ne']; ring
  have hr_sub : (χ - (Y : ℝ)) + z * s = (M : ℝ) * B.a * B.d + (B.w + η) := by dsimp only [η]; ring
  have hmain : trapCutArea (χ - (Y : ℝ)) z (s + (P : ℝ) * B.lam) T -
      trapCutArea (χ - (Y : ℝ)) z s T =
      (M : ℝ) * (P : ℝ) + (P : ℝ) * B.lam * (B.w + η) / B.d +
        (1 / 2 : ℝ) * (z * B.lam ^ 2 / B.d) * (P : ℝ) ^ 2 := by
    rw [hdiff, hr_sub]
    have h1 : (P : ℝ) * B.lam * ((M : ℝ) * B.a * B.d) / B.d = (M : ℝ) * (P : ℝ) := by
      change B.a * B.lam = 1 at halam
      calc (P : ℝ) * B.lam * ((M : ℝ) * B.a * B.d) / B.d
          = (M : ℝ) * (P : ℝ) * (B.a * B.lam) * (B.d / B.d) := by ring
        _ = (M : ℝ) * (P : ℝ) := by rw [halam, div_self hd_pos.ne']; ring
    have h2 : (P : ℝ) * B.lam * ((M : ℝ) * B.a * B.d + (B.w + η) +
          (1 / 2 : ℝ) * z * ((P : ℝ) * B.lam)) / B.d =
        (P : ℝ) * B.lam * ((M : ℝ) * B.a * B.d) / B.d +
        (P : ℝ) * B.lam * (B.w + η) / B.d +
        (1 / 2 : ℝ) * (z * B.lam ^ 2 / B.d) * (P : ℝ) ^ 2 := by ring
    rw [h2, h1]
  have hquad : (1 / 2 : ℝ) * (z * B.lam ^ 2 / B.d) * (P : ℝ) ^ 2 +
      (1 / 2 : ℝ) * B.κ * (J_s : ℝ) ^ 2 - (J_s : ℝ) * (P : ℝ) * (B.lam - 1) =
      (B.κ / (2 * B.Z ^ 2)) * ((P : ℝ) - B.Z * (J_s : ℝ)) ^ 2 := by
    change 0 < B.Z at hZ_pos
    change z * B.lam ^ 2 / B.d = B.κ / B.Z ^ 2 at hquad_id
    have hZ2 : 2 * B.Z ^ 2 ≠ 0 := mul_ne_zero two_ne_zero (pow_ne_zero 2 hZ_pos.ne')
    rw [hquad_id, hκ_def]
    calc (1 / 2 : ℝ) * ((B.lam - 1) * B.Z / B.Z ^ 2) * (P : ℝ) ^ 2 +
          (1 / 2 : ℝ) * ((B.lam - 1) * B.Z) * (J_s : ℝ) ^ 2 - (J_s : ℝ) * (P : ℝ) * (B.lam - 1)
        = (((B.lam - 1) * B.Z) * ((P : ℝ) - B.Z * (J_s : ℝ)) ^ 2) / (2 * B.Z ^ 2) := by
          rw [eq_div_iff hZ2]
          have h1 : ((B.lam - 1) * B.Z / B.Z ^ 2) * B.Z ^ 2 = (B.lam - 1) * B.Z :=
            div_mul_cancel₀ _ (pow_ne_zero 2 hZ_pos.ne')
          calc (1 / 2 * ((B.lam - 1) * B.Z / B.Z ^ 2) * (P : ℝ) ^ 2 +
                1 / 2 * ((B.lam - 1) * B.Z) * (J_s : ℝ) ^ 2 - (J_s : ℝ) * (P : ℝ) * (B.lam - 1)) * (2 * B.Z ^ 2)
              = ((B.lam - 1) * B.Z / B.Z ^ 2 * B.Z ^ 2) * (P : ℝ) ^ 2 +
                ((B.lam - 1) * B.Z) * (B.Z ^ 2 * (J_s : ℝ) ^ 2 - 2 * B.Z * (J_s : ℝ) * (P : ℝ)) := by ring
            _ = (B.lam - 1) * B.Z * ((P : ℝ) - B.Z * (J_s : ℝ)) ^ 2 := by rw [h1]; ring
      _ = ((B.lam - 1) * B.Z / (2 * B.Z ^ 2)) * ((P : ℝ) - B.Z * (J_s : ℝ)) ^ 2 := by ring
  have hY : (Y : ℝ) * (s + (P : ℝ) * B.lam + (1 / 2 : ℝ) * T * (Y : ℝ)) -
      (Y : ℝ) * (s + (1 / 2 : ℝ) * T * (Y : ℝ)) = (P : ℝ) * B.lam * (Y : ℝ) := by ring
  dsimp only [Δ_right]; linarith

/-- Left-wall area split leaving only the top-left roof cap. -/
theorem trapCutArea_left_wall_le {χ z C T : ℝ} (hT0 : 0 ≤ T) (hz0 : 0 ≤ z)
    (Y H_top : ℕ) (hYH : Y ≤ H_top) (hH_le : (H_top : ℝ) ≤ χ)
    (hbase_nn : 0 ≤ C - T * (H_top : ℝ)) :
    let L_bot : ℝ := (Y : ℝ) * (C - (1 / 2 : ℝ) * T * (Y : ℝ))
    let base_w : ℝ := C - T * (H_top : ℝ)
    let wall_area : ℝ := rightTrapezoidArea base_w T ((H_top - Y : ℕ) : ℝ)
    trapCutArea χ z C T - L_bot - wall_area ≤
      base_w * ((χ - (H_top : ℝ)) + z * base_w) := by
  intro L_bot base_w wall_area
  have hd_pos : 0 < 1 + z * T := by nlinarith
  have hwall_eq : wall_area = ((H_top : ℝ) - (Y : ℝ)) * (C - (1 / 2 : ℝ) * T * ((H_top : ℝ) + (Y : ℝ))) := by
    dsimp only [wall_area, base_w]; unfold rightTrapezoidArea
    rw [Nat.cast_sub hYH]; ring
  have hsum_bot_wall : L_bot + wall_area = (H_top : ℝ) * (C - (1 / 2 : ℝ) * T * (H_top : ℝ)) := by
    rw [hwall_eq]; dsimp only [L_bot]; ring
  have hshift := trapCutArea_shift_Y χ z (H_top : ℝ) base_w T hd_pos.ne'
  have hC_eq : base_w + T * (H_top : ℝ) = C := by dsimp only [base_w]; ring
  rw [hC_eq] at hshift
  have hrem : trapCutArea χ z C T - L_bot - wall_area = trapCutArea (χ - (H_top : ℝ)) z base_w T := by
    rw [hshift]; dsimp only [base_w] at *; linarith
  rw [hrem]
  unfold trapCutArea
  have hnum : 2 * (χ - (H_top : ℝ)) * base_w + z * base_w ^ 2 - T * (χ - (H_top : ℝ)) ^ 2 ≤
      2 * (base_w * ((χ - (H_top : ℝ)) + z * base_w)) * (1 + z * T) := by
    have h1 : 0 ≤ T * (χ - (H_top : ℝ)) ^ 2 := by positivity
    have h2 : 0 ≤ z * base_w ^ 2 := by positivity
    have h3 : 0 ≤ base_w * ((χ - (H_top : ℝ)) + z * base_w) * (z * T) := by
      have : 0 ≤ χ - (H_top : ℝ) := by linarith
      positivity
    nlinarith
  exact (div_le_iff₀ (by linarith)).mpr (by linarith)

/-- Exact right-wall area identity leaving only the top-right roof cap. -/
theorem trapCutArea_right_wall_identity {χ z W C T : ℝ} (hT0 : 0 ≤ T) (hz0 : 0 ≤ z)
    (Y H_top : ℕ) (hYH : Y ≤ H_top) :
    let L_bot : ℝ := (Y : ℝ) * ((W - C) + (1 / 2 : ℝ) * T * (Y : ℝ))
    let base_w : ℝ := W - (C - T * (Y : ℝ))
    let wall_area : ℝ := rightTrapezoidArea base_w T ((H_top - Y : ℕ) : ℝ)
    let x_top : ℝ := C - T * (H_top : ℝ)
    trapCutArea χ z W 0 - trapCutArea χ z C T - L_bot - wall_area =
      (W - x_top) * ((χ - (H_top : ℝ)) + (1 / 2 : ℝ) * z * (W + x_top)) +
        T * (χ - (H_top : ℝ) + z * x_top) ^ 2 / (2 * (1 + z * T)) := by
  intro L_bot base_w wall_area x_top
  have hd_pos : 0 < 1 + z * T := by nlinarith
  have hwall_eq : wall_area = ((H_top : ℝ) - (Y : ℝ)) *
      (W - C + (1 / 2 : ℝ) * T * ((H_top : ℝ) + (Y : ℝ))) := by
    dsimp only [wall_area, base_w]; unfold rightTrapezoidArea
    rw [Nat.cast_sub hYH]; ring
  have hsum : L_bot + wall_area = (H_top : ℝ) * (W - C + (1 / 2 : ℝ) * T * (H_top : ℝ)) := by
    rw [hwall_eq]; dsimp only [L_bot]; ring
  have hshiftW := trapCutArea_shift_Y χ z (H_top : ℝ) W 0 (by norm_num)
  have hshiftC := trapCutArea_shift_Y χ z (H_top : ℝ) x_top T hd_pos.ne'
  have hC_eq : x_top + T * (H_top : ℝ) = C := by dsimp only [x_top]; ring
  rw [hC_eq] at hshiftC
  simp only [zero_mul, add_zero] at hshiftW
  have hrem : trapCutArea χ z W 0 - trapCutArea χ z C T - L_bot - wall_area =
      trapCutArea (χ - (H_top : ℝ)) z W 0 - trapCutArea (χ - (H_top : ℝ)) z x_top T := by
    rw [hshiftW, hshiftC]; dsimp only [x_top] at *; linarith
  rw [hrem]
  unfold trapCutArea
  field_simp [hd_pos.ne']
  ring

/-- Exact split of a right wall along `C_hi - T y` into lower (`T'`) and upper (`T`) right walls
plus `Δ_right`. -/
theorem right_wall_piecewise_split_identity {T z W s : ℝ} (hT0 : 0 < T) (hT1 : T ≤ 1 / 4)
    (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) (Y P J_s H_top : ℕ) (hYJ : Y + J_s ≤ H_top) :
    let B := mkBentCutParams hT0 hT1 hz0 hz1
    let C_hi : ℝ := s + (P : ℝ) * B.lam + T * (Y : ℝ)
    let Δ_right : ℝ := (J_s : ℝ) * B.c0 + (1 / 2 : ℝ) * B.κ * (J_s : ℝ) ^ 2 -
        (J_s : ℝ) * (P : ℝ) * (B.lam - 1)
    let wall_lo : ℝ := rightTrapezoidArea (W - (s + (P : ℝ) + B.c0)) B.T' (J_s : ℝ)
    let wall_hi : ℝ := rightTrapezoidArea (W - (C_hi - T * ((Y + J_s : ℕ) : ℝ))) T ((H_top - (Y + J_s) : ℕ) : ℝ)
    rightTrapezoidArea (W - (C_hi - T * (Y : ℝ))) T ((H_top - Y : ℕ) : ℝ) =
      wall_lo + wall_hi + Δ_right := by
  intro B C_hi Δ_right wall_lo wall_hi
  have hYH : Y ≤ H_top := by omega
  have hT'_eq : B.T' = T - B.κ := rfl
  dsimp only [wall_lo, wall_hi, C_hi, Δ_right]
  unfold rightTrapezoidArea
  rw [Nat.cast_sub hYH, Nat.cast_sub hYJ, Nat.cast_add, hT'_eq]
  ring

/-! ## Section 2: Contiguous-Run Integer Counting Lemma and Staircase Lower Packer -/

/-- **Contiguous-Run Integer Counting Lemma**:
Given `M` consecutive intervals `[a k, a (k + 1)]` covering `[0, w]` and a boolean mask `flag`,
the number of integers `n < w` whose unit cell `[n, n + 1]` meets any `1/2`-fattened flagged
interval is bounded by the flagged length plus `4 * (1 + #transitions)`. -/
theorem flagged_cells_card_le :
    ∀ (M : ℕ) (w : ℕ) (a : Fin (M + 1) → ℝ) (flag : Fin M → Bool),
      a 0 = 0 → a (Fin.last M) = (w : ℝ) →
      (∀ k : Fin M, a k.castSucc ≤ a k.succ) →
      ((Finset.univ.filter fun n : Fin w =>
          ∃ k : Fin M, flag k = true ∧
            (n.val : ℝ) < a k.succ + 1 / 2 ∧ a k.castSucc - 1 / 2 < (n.val : ℝ) + 1).card : ℝ) ≤
        (∑ k : Fin M, if flag k = true then a k.succ - a k.castSucc else 0) +
        4 * (1 + ((Finset.univ.filter fun k : Fin (M - 1) =>
          flag ⟨k.val, by omega⟩ ≠ flag ⟨k.val + 1, by omega⟩).card : ℝ)) := by
  intro M
  induction M using Nat.strong_induction_on with
  | ind M ih =>
    intro w a flag ha0 haw hmono
    by_cases hM0 : M = 0
    · subst hM0; simp
    · by_cases hall_false : ∀ k : Fin M, flag k = false
      · have hfilt : (Finset.univ.filter fun n : Fin w =>
            ∃ k : Fin M, flag k = true ∧
              (n.val : ℝ) < a k.succ + 1 / 2 ∧ a k.castSucc - 1 / 2 < (n.val : ℝ) + 1) = ∅ := by
          ext n; simp [hall_false]
        rw [hfilt, Finset.card_empty, Nat.cast_zero]
        have hsum0 : (∑ k : Fin M, if flag k = true then a k.succ - a k.castSucc else 0) = 0 :=
          Finset.sum_eq_zero fun k _ => by simp [hall_false k]
        rw [hsum0]; positivity
      · by_cases hmerge : ∃ k : Fin (M - 1), flag ⟨k.val, by omega⟩ = flag ⟨k.val + 1, by omega⟩
        · rcases hmerge with ⟨k0, hk0⟩
          let M' : ℕ := M - 1
          have hk0_lt : k0.val < M - 1 := k0.isLt
          have hM'_lt : M' < M := by omega
          let dropIdx : Fin (M' + 1) → Fin (M + 1) := fun i =>
            if h : i.val ≤ k0.val then ⟨i.val, by omega⟩ else ⟨i.val + 1, by omega⟩
          let a' : Fin (M' + 1) → ℝ := fun i => a (dropIdx i)
          let flag' : Fin M' → Bool := fun j =>
            if h : j.val ≤ k0.val then flag ⟨j.val, by omega⟩ else flag ⟨j.val + 1, by omega⟩
          have ha'0 : a' 0 = 0 := by dsimp only [a', dropIdx]; simp [ha0]
          have ha'w : a' (Fin.last M') = (w : ℝ) := by
            dsimp only [a', dropIdx, Fin.last]
            have hnot : ¬ M' ≤ k0.val := by dsimp only [M']; omega
            simp only [hnot, ↓reduceDIte]
            have hlast : (⟨M' + 1, by omega⟩ : Fin (M + 1)) = Fin.last M := Fin.ext (by dsimp only [M', Fin.last]; omega)
            rw [hlast]; exact haw
          have hmono' : ∀ j : Fin M', a' j.castSucc ≤ a' j.succ := fun j => by
            have hj_lt : j.val < M' := j.isLt
            dsimp only [a', dropIdx]
            by_cases hj1 : j.val < k0.val
            · have h1 : j.val ≤ k0.val := by omega
              have h2 : j.val + 1 ≤ k0.val := by omega
              simp only [Fin.val_castSucc, Fin.val_succ, h1, h2, ↓reduceDIte]
              exact hmono ⟨j.val, by dsimp only [M'] at hj_lt; omega⟩
            · by_cases hj2 : j.val = k0.val
              · have h1 : j.val ≤ k0.val := by omega
                have h2 : ¬ j.val + 1 ≤ k0.val := by omega
                simp only [Fin.val_castSucc, Fin.val_succ, h1, h2, ↓reduceDIte]
                have hm1 : a ⟨j.val, by omega⟩ ≤ a ⟨k0.val + 1, by omega⟩ := by
                  have := hmono ⟨k0.val, by omega⟩
                  simpa only [Fin.castSucc_mk, Fin.succ_mk, hj2] using this
                have hm2 : a ⟨k0.val + 1, by omega⟩ ≤ a ⟨j.val + 1 + 1, by omega⟩ := by
                  have := hmono ⟨k0.val + 1, by omega⟩
                  simpa only [Fin.castSucc_mk, Fin.succ_mk, hj2] using this
                exact hm1.trans hm2
              · have h1 : ¬ j.val ≤ k0.val := by omega
                have h2 : ¬ j.val + 1 ≤ k0.val := by omega
                simp only [Fin.val_castSucc, Fin.val_succ, h1, h2, ↓reduceDIte]
                exact hmono ⟨j.val + 1, by dsimp only [M'] at hj_lt; omega⟩
          have hIH := ih M' hM'_lt w a' flag' ha'0 ha'w hmono'
          have hlhs_le : (Finset.univ.filter fun n : Fin w =>
              ∃ k : Fin M, flag k = true ∧
                (n.val : ℝ) < a k.succ + 1 / 2 ∧ a k.castSucc - 1 / 2 < (n.val : ℝ) + 1) ⊆
              (Finset.univ.filter fun n : Fin w =>
              ∃ j : Fin M', flag' j = true ∧
                (n.val : ℝ) < a' j.succ + 1 / 2 ∧ a' j.castSucc - 1 / 2 < (n.val : ℝ) + 1) := by
            intro n hn
            rcases (Finset.mem_filter.mp hn).2 with ⟨k, hfk, h1, h2⟩
            have hk_lt : k.val < M := k.isLt
            refine Finset.mem_filter.mpr ⟨Finset.mem_univ n, ?_⟩
            by_cases hk1 : k.val < k0.val
            · refine ⟨⟨k.val, by dsimp only [M']; omega⟩, ?_, ?_, ?_⟩
              · dsimp only [flag']; simp only [show k.val ≤ k0.val by omega, ↓reduceDIte]; exact hfk
              · dsimp only [a', dropIdx]
                simp only [Fin.val_succ, show k.val + 1 ≤ k0.val by omega, ↓reduceDIte]; exact h1
              · dsimp only [a', dropIdx]
                simp only [Fin.val_castSucc, show k.val ≤ k0.val by omega, ↓reduceDIte]; exact h2
            · by_cases hk2 : k.val = k0.val
              · refine ⟨⟨k0.val, by dsimp only [M']; omega⟩, ?_, ?_, ?_⟩
                · dsimp only [flag']; simp only [le_rfl, ↓reduceDIte]
                  have hkeq : (⟨k0.val, by omega⟩ : Fin M) = k := Fin.ext hk2.symm
                  rw [hkeq]; exact hfk
                · dsimp only [a', dropIdx]
                  have hnot : ¬ k0.val + 1 ≤ k0.val := by omega
                  simp only [Fin.val_succ, hnot, ↓reduceDIte]
                  have hm : a ⟨k0.val + 1, by omega⟩ ≤ a ⟨k0.val + 1 + 1, by omega⟩ :=
                    hmono ⟨k0.val + 1, by omega⟩
                  have hkeq : (⟨k0.val + 1, by omega⟩ : Fin (M + 1)) = k.succ := Fin.ext (by simp [hk2])
                  rw [hkeq] at hm
                  exact lt_of_lt_of_le h1 (by linarith only [hm])
                · dsimp only [a', dropIdx]; simp only [Fin.val_castSucc, le_rfl, ↓reduceDIte]
                  have hkeq : (⟨k0.val, by omega⟩ : Fin (M + 1)) = k.castSucc := Fin.ext (by simp [hk2])
                  rw [hkeq]; exact h2
              · by_cases hk3 : k.val = k0.val + 1
                · refine ⟨⟨k0.val, by dsimp only [M']; omega⟩, ?_, ?_, ?_⟩
                  · dsimp only [flag']; simp only [le_rfl, ↓reduceDIte]
                    rw [hk0]
                    have hkeq : (⟨k0.val + 1, by omega⟩ : Fin M) = k := Fin.ext hk3.symm
                    rw [hkeq]; exact hfk
                  · dsimp only [a', dropIdx]
                    have hnot : ¬ k0.val + 1 ≤ k0.val := by omega
                    simp only [Fin.val_succ, hnot, ↓reduceDIte]
                    have hkeq : (⟨k0.val + 1 + 1, by omega⟩ : Fin (M + 1)) = k.succ := Fin.ext (by simp [hk3])
                    rw [hkeq]; exact h1
                  · dsimp only [a', dropIdx]; simp only [Fin.val_castSucc, le_rfl, ↓reduceDIte]
                    have hm : a ⟨k0.val, by omega⟩ ≤ a ⟨k0.val + 1, by omega⟩ :=
                      hmono ⟨k0.val, by omega⟩
                    have hkeq : (⟨k0.val + 1, by omega⟩ : Fin (M + 1)) = k.castSucc := Fin.ext (by simp [hk3])
                    rw [hkeq] at hm
                    exact lt_of_le_of_lt (by linarith only [hm]) h2
                · refine ⟨⟨k.val - 1, by dsimp only [M']; omega⟩, ?_, ?_, ?_⟩
                  · dsimp only [flag']
                    have hnot : ¬ k.val - 1 ≤ k0.val := by omega
                    simp only [hnot, ↓reduceDIte]
                    have hkeq : (⟨k.val - 1 + 1, by omega⟩ : Fin M) = k := Fin.ext (by dsimp; omega)
                    rw [hkeq]; exact hfk
                  · dsimp only [a', dropIdx]
                    have hnot : ¬ (k.val - 1) + 1 ≤ k0.val := by omega
                    simp only [Fin.val_succ, hnot, ↓reduceDIte]
                    have hkeq : (⟨k.val - 1 + 1 + 1, by omega⟩ : Fin (M + 1)) = k.succ := Fin.ext (by simp; omega)
                    rw [hkeq]; exact h1
                  · dsimp only [a', dropIdx]
                    have hnot : ¬ k.val - 1 ≤ k0.val := by omega
                    simp only [Fin.val_castSucc, hnot, ↓reduceDIte]
                    have hkeq : (⟨k.val - 1 + 1, by omega⟩ : Fin (M + 1)) = k.castSucc := Fin.ext (by simp; omega)
                    rw [hkeq]; exact h2
          have hlen_eq : (∑ j : Fin M', if flag' j = true then a' j.succ - a' j.castSucc else 0) =
              ∑ k : Fin M, if flag k = true then a k.succ - a k.castSucc else 0 := by
            let g : Fin M' → ℝ := fun j => if flag' j = true then a' j.succ - a' j.castSucc else 0
            let f : Fin M → ℝ := fun k => if flag k = true then a k.succ - a k.castSucc else 0
            let j0 : Fin M' := ⟨k0.val, by dsimp only [M']; omega⟩
            let i0 : Fin M := ⟨k0.val, by omega⟩
            let i1 : Fin M := ⟨k0.val + 1, by omega⟩
            have hi01 : i0 ≠ i1 := fun h => by have := congrArg Fin.val h; dsimp only [i0, i1] at this; omega
            have hgj0 : g j0 = f i0 + f i1 := by
              dsimp only [g, f, j0, i0, i1, flag', a', dropIdx]
              have hnot : ¬ k0.val + 1 ≤ k0.val := by omega
              simp only [le_rfl, ↓reduceDIte, Fin.succ_mk, Fin.castSucc_mk, hnot]
              rw [hk0]
              by_cases hfl : flag ⟨k0.val + 1, by omega⟩ = true
              · simp only [hfl, ↓reduceIte]; ring
              · simp only [hfl, Bool.false_eq_true, ↓reduceIte, add_zero]
            have hbij : ∑ j ∈ Finset.univ.erase j0, g j =
                ∑ k ∈ (Finset.univ.erase i0).erase i1, f k := by
              refine Finset.sum_nbij (fun j => if j.val < k0.val then ⟨j.val, by omega⟩ else ⟨j.val + 1, by omega⟩)
                ?_ ?_ ?_ ?_
              · intro j hj
                have hjne : j.val ≠ k0.val := fun hv => (Finset.mem_erase.mp hj).1 (Fin.ext hv)
                rw [Finset.mem_erase, Finset.mem_erase]
                split_ifs with hlt
                · refine ⟨fun h => by have := congrArg Fin.val h; dsimp [i1] at this; omega,
                    fun h => by have := congrArg Fin.val h; dsimp [i0] at this; omega, Finset.mem_univ _⟩
                · refine ⟨fun h => by have := congrArg Fin.val h; dsimp [i1] at this; omega,
                    fun h => by have := congrArg Fin.val h; dsimp [i0] at this; omega, Finset.mem_univ _⟩
              · intro j1 hj1 j2 hj2 heq
                have h1ne : j1.val ≠ k0.val := fun hv => (Finset.mem_erase.mp hj1).1 (Fin.ext hv)
                have h2ne : j2.val ≠ k0.val := fun hv => (Finset.mem_erase.mp hj2).1 (Fin.ext hv)
                by_cases hlt1 : j1.val < k0.val <;> by_cases hlt2 : j2.val < k0.val
                · simp only [hlt1, hlt2, ↓reduceIte] at heq
                  have hv := congrArg Fin.val heq; exact Fin.ext hv
                · simp only [hlt1, hlt2, ↓reduceIte] at heq
                  have hv := congrArg Fin.val heq; dsimp only at hv; omega
                · simp only [hlt1, hlt2, ↓reduceIte] at heq
                  have hv := congrArg Fin.val heq; dsimp only at hv; omega
                · simp only [hlt1, hlt2, ↓reduceIte] at heq
                  have hv := congrArg Fin.val heq; dsimp only at hv; exact Fin.ext (by omega)
              · intro k hk
                rw [Finset.mem_coe, Finset.mem_erase, Finset.mem_erase] at hk
                have hk_lt := k.isLt
                have hk1 : k.val ≠ k0.val + 1 := fun hv => hk.1 (Fin.ext hv)
                have hk0' : k.val ≠ k0.val := fun hv => hk.2.1 (Fin.ext hv)
                by_cases hlt : k.val < k0.val
                · refine ⟨⟨k.val, by dsimp only [M']; omega⟩, Finset.mem_coe.mpr (Finset.mem_erase.mpr ⟨fun h => by
                    have := congrArg Fin.val h; dsimp [j0] at this; omega, Finset.mem_univ _⟩), ?_⟩
                  simp [hlt]
                · refine ⟨⟨k.val - 1, by dsimp only [M']; omega⟩, Finset.mem_coe.mpr (Finset.mem_erase.mpr ⟨fun h => by
                    have := congrArg Fin.val h; dsimp [j0] at this; omega, Finset.mem_univ _⟩), ?_⟩
                  have hnot : ¬ k.val - 1 < k0.val := by omega
                  simp only [hnot, ↓reduceIte]; exact Fin.ext (by simp; omega)
              · intro j hj
                have hjne : j.val ≠ k0.val := fun hv => (Finset.mem_erase.mp hj).1 (Fin.ext hv)
                by_cases hlt : j.val < k0.val
                · have h1 : j.val ≤ k0.val := by omega
                  have h2 : j.val + 1 ≤ k0.val := by omega
                  simp only [g, f, flag', a', dropIdx, hlt, ↓reduceIte, Fin.val_castSucc, Fin.val_succ,
                    Fin.castSucc_mk, Fin.succ_mk, h1, h2, ↓reduceDIte]
                · have h1 : ¬ j.val ≤ k0.val := by omega
                  have h2 : ¬ j.val + 1 ≤ k0.val := by omega
                  simp only [g, f, flag', a', dropIdx, hlt, ↓reduceIte, Fin.val_castSucc, Fin.val_succ,
                    Fin.castSucc_mk, Fin.succ_mk, h1, h2, ↓reduceDIte]
            have hL := Finset.add_sum_erase Finset.univ g (Finset.mem_univ j0)
            have hR1 := Finset.add_sum_erase Finset.univ f (Finset.mem_univ i0)
            have hR2 := Finset.add_sum_erase (Finset.univ.erase i0) f
              (Finset.mem_erase.mpr ⟨hi01.symm, Finset.mem_univ i1⟩)
            linarith
          have htrans_le : (Finset.univ.filter fun j : Fin (M' - 1) =>
              flag' ⟨j.val, by omega⟩ ≠ flag' ⟨j.val + 1, by omega⟩).card ≤
              (Finset.univ.filter fun k : Fin (M - 1) =>
              flag ⟨k.val, by omega⟩ ≠ flag ⟨k.val + 1, by omega⟩).card := by
            let emb : Fin (M' - 1) → Fin (M - 1) := fun j =>
              if j.val < k0.val then ⟨j.val, by dsimp only [M'] at j; omega⟩
              else ⟨j.val + 1, by dsimp only [M'] at j; omega⟩
            have hinj : Function.Injective emb := fun j1 j2 heq => by
              have hv := congrArg Fin.val heq; dsimp only [emb] at hv
              by_cases h1 : j1.val < k0.val <;> by_cases h2 : j2.val < k0.val
              · simp only [h1, h2, ↓reduceIte] at hv; exact Fin.ext hv
              · simp only [h1, h2, ↓reduceIte] at hv; exfalso; omega
              · simp only [h1, h2, ↓reduceIte] at hv; exfalso; omega
              · simp only [h1, h2, ↓reduceIte] at hv; exact Fin.ext (by omega)
            have hmap : (Finset.univ.filter fun j : Fin (M' - 1) =>
                flag' ⟨j.val, by omega⟩ ≠ flag' ⟨j.val + 1, by omega⟩).image emb ⊆
                (Finset.univ.filter fun k : Fin (M - 1) =>
                flag ⟨k.val, by omega⟩ ≠ flag ⟨k.val + 1, by omega⟩) := by
              intro k hk
              rcases Finset.mem_image.mp hk with ⟨j, hj, rfl⟩
              have hj_lt : j.val < M' - 1 := j.isLt
              have hne := (Finset.mem_filter.mp hj).2
              refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩
              dsimp only [emb]
              by_cases hlt : j.val < k0.val
              · simp only [hlt, ↓reduceIte]
                dsimp only [flag'] at hne
                have h1 : j.val ≤ k0.val := by omega
                have h2 : j.val + 1 ≤ k0.val := by omega
                simpa only [h1, h2, ↓reduceDIte] using hne
              · simp only [hlt, ↓reduceIte]
                dsimp only [flag'] at hne
                by_cases hjeq : j.val = k0.val
                · have h1 : j.val ≤ k0.val := by omega
                  have h2 : ¬ j.val + 1 ≤ k0.val := by omega
                  simp only [h1, h2, ↓reduceDIte] at hne
                  have heq1 : (⟨j.val, by omega⟩ : Fin M) = ⟨k0.val, by omega⟩ := Fin.ext hjeq
                  have heq2 : (⟨j.val + 1, by omega⟩ : Fin M) = ⟨k0.val + 1, by omega⟩ := Fin.ext (by dsimp; omega)
                  rw [heq1, hk0, ← heq2] at hne
                  exact hne
                · have h1 : ¬ j.val ≤ k0.val := by omega
                  have h2 : ¬ j.val + 1 ≤ k0.val := by omega
                  simp only [h1, h2, ↓reduceDIte] at hne
                  exact hne
            calc (Finset.univ.filter fun j : Fin (M' - 1) =>
                  flag' ⟨j.val, by omega⟩ ≠ flag' ⟨j.val + 1, by omega⟩).card
                = ((Finset.univ.filter fun j : Fin (M' - 1) =>
                  flag' ⟨j.val, by omega⟩ ≠ flag' ⟨j.val + 1, by omega⟩).image emb).card :=
                  (Finset.card_image_of_injective _ hinj).symm
              _ ≤ (Finset.univ.filter fun k : Fin (M - 1) =>
                  flag ⟨k.val, by omega⟩ ≠ flag ⟨k.val + 1, by omega⟩).card := Finset.card_le_card hmap
          have hcard_le : ((Finset.univ.filter fun n : Fin w =>
              ∃ k : Fin M, flag k = true ∧
                (n.val : ℝ) < a k.succ + 1 / 2 ∧ a k.castSucc - 1 / 2 < (n.val : ℝ) + 1).card : ℝ) ≤
              ((Finset.univ.filter fun n : Fin w =>
              ∃ j : Fin M', flag' j = true ∧
                (n.val : ℝ) < a' j.succ + 1 / 2 ∧ a' j.castSucc - 1 / 2 < (n.val : ℝ) + 1).card : ℝ) := by
            exact_mod_cast Finset.card_le_card hlhs_le
          have htrR : ((Finset.univ.filter fun j : Fin (M' - 1) =>
              flag' ⟨j.val, by omega⟩ ≠ flag' ⟨j.val + 1, by omega⟩).card : ℝ) ≤
              ((Finset.univ.filter fun k : Fin (M - 1) =>
              flag ⟨k.val, by omega⟩ ≠ flag ⟨k.val + 1, by omega⟩).card : ℝ) := by exact_mod_cast htrans_le
          linarith
        · push Not at hmerge
          have hall_trans : (Finset.univ.filter fun k : Fin (M - 1) =>
              flag ⟨k.val, by omega⟩ ≠ flag ⟨k.val + 1, by omega⟩) = Finset.univ := by
            ext k; simp [hmerge k]
          have hsub : (Finset.univ.filter fun n : Fin w =>
              ∃ k : Fin M, flag k = true ∧
                (n.val : ℝ) < a k.succ + 1 / 2 ∧ a k.castSucc - 1 / 2 < (n.val : ℝ) + 1) ⊆
              (Finset.univ.filter fun k : Fin M => flag k = true).biUnion (fun k =>
                Finset.univ.filter fun n : Fin w =>
                  (n.val : ℝ) < a k.succ + 1 / 2 ∧ a k.castSucc - 1 / 2 < (n.val : ℝ) + 1) := by
            intro n hn
            rcases (Finset.mem_filter.mp hn).2 with ⟨k, hfk, h1, h2⟩
            exact Finset.mem_biUnion.mpr ⟨k, Finset.mem_filter.mpr ⟨Finset.mem_univ k, hfk⟩,
              Finset.mem_filter.mpr ⟨Finset.mem_univ n, h1, h2⟩⟩
          have heach : ∀ k : Fin M,
              ((Finset.univ.filter fun n : Fin w =>
                (n.val : ℝ) < a k.succ + 1 / 2 ∧ a k.castSucc - 1 / 2 < (n.val : ℝ) + 1).card : ℝ) ≤
              (a k.succ - a k.castSucc) + 4 := fun k => by
            let S := Finset.univ.filter fun n : Fin w =>
              (n.val : ℝ) < a k.succ + 1 / 2 ∧ a k.castSucc - 1 / 2 < (n.val : ℝ) + 1
            by_cases hS : S.Nonempty
            · let nMin := S.min' hS
              let nMax := S.max' hS
              have hmin_mem : nMin ∈ S := Finset.min'_mem S hS
              have hmax_mem : nMax ∈ S := Finset.max'_mem S hS
              have hmin_lo : a k.castSucc - 1 / 2 < (nMin.val : ℝ) + 1 := (Finset.mem_filter.mp hmin_mem).2.2
              have hmax_hi : (nMax.val : ℝ) < a k.succ + 1 / 2 := (Finset.mem_filter.mp hmax_mem).2.1
              have hcard_S : S.card ≤ nMax.val - nMin.val + 1 := by
                have himg : S.image Fin.val ⊆ Finset.Icc nMin.val nMax.val := fun v hv => by
                  rcases Finset.mem_image.mp hv with ⟨n, hn, rfl⟩
                  exact Finset.mem_Icc.mpr ⟨Finset.min'_le S n hn, Finset.le_max' S n hn⟩
                have h1 : S.card = (S.image Fin.val).card := (Finset.card_image_of_injective S Fin.val_injective).symm
                rw [h1]
                exact (Finset.card_le_card himg).trans (by rw [Nat.card_Icc]; omega)
              have hle_mm : nMin.val ≤ nMax.val := Finset.min'_le S nMax hmax_mem
              have hcard_R : (S.card : ℝ) ≤ (nMax.val : ℝ) - (nMin.val : ℝ) + 1 := by
                have h1 : (S.card : ℝ) ≤ ((nMax.val - nMin.val + 1 : ℕ) : ℝ) := by exact_mod_cast hcard_S
                rw [Nat.cast_add, Nat.cast_sub hle_mm, Nat.cast_one] at h1; exact h1
              linarith
            · change (S.card : ℝ) ≤ _
              rw [Finset.not_nonempty_iff_eq_empty.mp hS, Finset.card_empty, Nat.cast_zero]
              linarith [hmono k]
          have hcard_bi : ((Finset.univ.filter fun n : Fin w =>
              ∃ k : Fin M, flag k = true ∧
                (n.val : ℝ) < a k.succ + 1 / 2 ∧ a k.castSucc - 1 / 2 < (n.val : ℝ) + 1).card : ℝ) ≤
              ∑ k ∈ Finset.univ.filter (fun k : Fin M => flag k = true), ((a k.succ - a k.castSucc) + 4) := by
            have h1 : (Finset.univ.filter fun n : Fin w =>
                ∃ k : Fin M, flag k = true ∧
                  (n.val : ℝ) < a k.succ + 1 / 2 ∧ a k.castSucc - 1 / 2 < (n.val : ℝ) + 1).card ≤
                ∑ k ∈ Finset.univ.filter (fun k : Fin M => flag k = true),
                  (Finset.univ.filter fun n : Fin w =>
                    (n.val : ℝ) < a k.succ + 1 / 2 ∧ a k.castSucc - 1 / 2 < (n.val : ℝ) + 1).card :=
              (Finset.card_le_card hsub).trans Finset.card_biUnion_le
            have h1R : ((Finset.univ.filter fun n : Fin w =>
                ∃ k : Fin M, flag k = true ∧
                  (n.val : ℝ) < a k.succ + 1 / 2 ∧ a k.castSucc - 1 / 2 < (n.val : ℝ) + 1).card : ℝ) ≤
                ∑ k ∈ Finset.univ.filter (fun k : Fin M => flag k = true),
                  ((Finset.univ.filter fun n : Fin w =>
                    (n.val : ℝ) < a k.succ + 1 / 2 ∧ a k.castSucc - 1 / 2 < (n.val : ℝ) + 1).card : ℝ) := by
              exact_mod_cast h1
            exact h1R.trans (Finset.sum_le_sum fun k _ => heach k)
          rw [Finset.sum_add_distrib, Finset.sum_const, nsmul_eq_mul,
            Finset.sum_filter (p := fun k : Fin M => flag k = true)
              (f := fun k : Fin M => a k.succ - a k.castSucc)] at hcard_bi
          rw [hall_trans, Finset.card_univ, Fintype.card_fin]
          have htrue_le : ((Finset.univ.filter fun k : Fin M => flag k = true).card : ℝ) ≤ 1 + ((M - 1 : ℕ) : ℝ) := by
            have hleM : (Finset.univ.filter fun k : Fin M => flag k = true).card ≤ M :=
              (Finset.card_filter_le _ _).trans (by simp)
            have hleM' : (Finset.univ.filter fun k : Fin M => flag k = true).card ≤ 1 + (M - 1) := by omega
            exact_mod_cast hleM'
          linarith

/-- **Staircase Lower-Region Packer**:
Places axis-aligned unit squares `[n, n+1] × [j, j+1]` inside `[0, w] × [0, Y_max]`
disjoint from every upper strip `{y ≥ Y m, B_m - S_m y ≤ x ≤ B_{m+1} - S_{m+1} y}`, with total lower
waste `≤ 8 * ∑_{m < M - 1} |Y (m + 1) - Y m|` (exact zero waste below `Y_min`). -/
theorem packStaircaseLower {M w : ℕ} (hM : 1 ≤ M)
    (B S : Fin (M + 1) → ℝ) (Y : Fin M → ℕ)
    (hB0 : B 0 = 0) (hS0 : S 0 = 0) (hBM : B (Fin.last M) = (w : ℝ)) (hSM : S (Fin.last M) = 0)
    (hS_bd : ∀ i : Fin (M + 1), 0 ≤ S i ∧ S i ≤ 1 / 4)
    (Y_max : ℕ) (hY_le : ∀ m : Fin M, Y m ≤ Y_max)
    (hOrd : ∀ (m : Fin M) (y : ℝ), 0 ≤ y → y ≤ (Y_max : ℝ) →
      B m.castSucc - S m.castSucc * y ≤ B m.succ - S m.succ * y) :
    let L_tot : ℝ := ∑ m : Fin M,
      (Y m : ℝ) * ((B m.succ - B m.castSucc) - (1 / 2 : ℝ) * (S m.succ - S m.castSucc) * (Y m : ℝ))
    let TV : ℝ := ∑ k : Fin (M - 1), |(Y ⟨k.val + 1, by omega⟩ : ℝ) - (Y ⟨k.val, by omega⟩ : ℝ)|
    ∃ P : RegionPacking
      {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ (w : ℝ) ∧ 0 ≤ x 1 ∧ x 1 ≤ (Y_max : ℝ) ∧
        ∀ m : Fin M, (Y m : ℝ) < x 1 →
          x 0 ≤ B m.castSucc - S m.castSucc * x 1 ∨ B m.succ - S m.succ * x 1 ≤ x 0},
      L_tot - (P.card : ℝ) ≤ 8 * TV := by
  intro L_tot TV
  classical
  let Y_min : ℕ := Finset.univ.inf' (Finset.univ_nonempty_iff.mpr ⟨⟨0, hM⟩⟩) Y
  let Ωlow : Set (Fin 2 → ℝ) :=
    {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ (w : ℝ) ∧ 0 ≤ x 1 ∧ x 1 ≤ (Y_max : ℝ) ∧
      ∀ m : Fin M, (Y m : ℝ) < x 1 →
        x 0 ≤ B m.castSucc - S m.castSucc * x 1 ∨ B m.succ - S m.succ * x 1 ≤ x 0}
  let aMid : ℕ → Fin (M + 1) → ℝ := fun j i => B i - S i * ((j : ℝ) + 1 / 2)
  let isBlocked : Fin Y_max → Fin w → Prop := fun j n =>
    ∃ m : Fin M, Y m ≤ j.val ∧
      (n.val : ℝ) < aMid j.val m.succ + 1 / 2 ∧ aMid j.val m.castSucc - 1 / 2 < (n.val : ℝ) + 1
  let goodCells : Finset (Fin Y_max × Fin w) := Finset.univ.filter fun p => ¬ isBlocked p.1 p.2
  let e : Fin goodCells.card ≃ {p : Fin Y_max × Fin w // p ∈ goodCells} :=
    (Fintype.equivFinOfCardEq (by simp)).symm
  let P : RegionPacking Ωlow :=
    { card := goodCells.card
      squares := fun idx =>
        let p := (e idx).1
        mkSquareCorner (p.2.val : ℝ) (p.1.val : ℝ) 1 0
      hIn := fun idx x hx => by
        rcases (mem_closedRegion_mkSquareCorner_iff _ _ _ _ (by norm_num) _).mp hx with
          ⟨t1, t2, ht1, ht2, hx0, hx1⟩
        simp only [mul_one, mul_zero, sub_zero, add_zero] at hx0 hx1
        let j := (e idx).1.1
        let n := (e idx).1.2
        have hnot : ¬ isBlocked j n := (Finset.mem_filter.mp (e idx).2).2
        have hn_lt : (n.val : ℝ) + 1 ≤ (w : ℝ) := by exact_mod_cast n.isLt
        have hj_lt : (j.val : ℝ) + 1 ≤ (Y_max : ℝ) := by exact_mod_cast j.isLt
        refine ⟨by linarith [ht1.1, Nat.cast_nonneg (α := ℝ) n.val], by linarith [ht1.2],
          by linarith [ht2.1, Nat.cast_nonneg (α := ℝ) j.val], by linarith [ht2.2], fun m hm => ?_⟩
        have hYm_le : Y m ≤ j.val := by
          by_contra hgt; push Not at hgt
          have : (j.val : ℝ) + 1 ≤ (Y m : ℝ) := by exact_mod_cast hgt
          linarith [ht2.2]
        have hnot_m : ¬ ((n.val : ℝ) < aMid j.val m.succ + 1 / 2 ∧
            aMid j.val m.castSucc - 1 / 2 < (n.val : ℝ) + 1) :=
          fun h => hnot ⟨m, hYm_le, h.1, h.2⟩
        rw [not_and_or, not_lt, not_lt] at hnot_m
        have hS1 := hS_bd m.castSucc; have hS2 := hS_bd m.succ
        rcases hnot_m with hR | hL
        · right
          dsimp only [aMid] at hR
          have hdiff : S m.succ * (x 1 - ((j.val : ℝ) + 1 / 2)) ≥ -(1 / 2 : ℝ) := by nlinarith [ht2.1, ht2.2]
          linarith [ht1.1]
        · left
          dsimp only [aMid] at hL
          have hdiff : S m.castSucc * (x 1 - ((j.val : ℝ) + 1 / 2)) ≤ 1 / 2 := by nlinarith [ht2.1, ht2.2]
          linarith [ht1.2]
      hDisj := fun i1 i2 hne => by
        rw [Set.disjoint_left]; intro x hx1 hx2
        rcases (mem_openRegion_mkSquareCorner_iff _ _ _ _ (by norm_num) _).mp hx1 with
          ⟨t1, t2, ht1, ht2, hx0, hx1'⟩
        rcases (mem_openRegion_mkSquareCorner_iff _ _ _ _ (by norm_num) _).mp hx2 with
          ⟨s1, s2, hs1, hs2, hy0, hy1'⟩
        simp only [mul_one, mul_zero, sub_zero, add_zero] at hx0 hx1' hy0 hy1'
        have hpne : (e i1).1 ≠ (e i2).1 := fun h => hne (e.injective (Subtype.ext h))
        by_cases hj : (e i1).1.1 = (e i2).1.1
        · have hn : (e i1).1.2.val ≠ (e i2).1.2.val := fun hv =>
            hpne (Prod.ext hj (Fin.ext hv))
          rcases lt_or_gt_of_ne hn with hlt | hgt
          · have : ((e i1).1.2.val : ℝ) + 1 ≤ ((e i2).1.2.val : ℝ) := by exact_mod_cast hlt
            linarith
          · have : ((e i2).1.2.val : ℝ) + 1 ≤ ((e i1).1.2.val : ℝ) := by exact_mod_cast hgt
            linarith
        · have hjv : (e i1).1.1.val ≠ (e i2).1.1.val := fun hv => hj (Fin.ext hv)
          rcases lt_or_gt_of_ne hjv with hlt | hgt
          · have : ((e i1).1.1.val : ℝ) + 1 ≤ ((e i2).1.1.val : ℝ) := by exact_mod_cast hlt
            linarith
          · have : ((e i2).1.1.val : ℝ) + 1 ≤ ((e i1).1.1.val : ℝ) := by exact_mod_cast hgt
            linarith }
  refine ⟨P, ?_⟩
  have hL_row : L_tot = ∑ j : Fin Y_max, ∑ m : Fin M,
      if j.val < Y m then aMid j.val m.succ - aMid j.val m.castSucc else 0 := by
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl fun m _ => ?_
    have hsplit : (∑ j : Fin Y_max, if j.val < Y m then aMid j.val m.succ - aMid j.val m.castSucc else 0) =
        ∑ j ∈ Finset.range (Y m), ((B m.succ - B m.castSucc) - (S m.succ - S m.castSucc) * ((j : ℝ) + 1 / 2)) := by
      have hfilt : (∑ j : Fin Y_max, if j.val < Y m then aMid j.val m.succ - aMid j.val m.castSucc else 0) =
          ∑ j ∈ Finset.univ.filter (fun j : Fin Y_max => j.val < Y m),
            ((B m.succ - B m.castSucc) - (S m.succ - S m.castSucc) * ((j.val : ℝ) + 1 / 2)) := by
        rw [← Finset.sum_filter]; refine Finset.sum_congr rfl fun j _ => by dsimp only [aMid]; ring
      rw [hfilt]
      refine Finset.sum_nbij (fun j : Fin Y_max => j.val)
        (fun j hj => Finset.mem_range.mpr (Finset.mem_filter.mp hj).2)
        (fun _ _ _ _ h => Fin.ext h)
        (fun k hk => ⟨⟨k, lt_of_lt_of_le (Finset.mem_range.mp hk) (hY_le m)⟩,
          Finset.mem_coe.mpr (Finset.mem_filter.mpr ⟨Finset.mem_univ _, Finset.mem_range.mp hk⟩), rfl⟩)
        (fun _ _ => rfl)
    rw [hsplit, Finset.sum_sub_distrib, ← Finset.mul_sum]
    simp only [Finset.sum_const, Finset.card_range, nsmul_eq_mul]
    have hsum_half : ∑ j ∈ Finset.range (Y m), ((j : ℝ) + 1 / 2) = (1 / 2 : ℝ) * (Y m : ℝ) ^ 2 := by
      induction (Y m) with
      | zero => simp
      | succ k ihk =>
        rw [Finset.sum_range_succ, ihk]; push_cast; ring
    rw [hsum_half]; ring
  have hP_row : (P.card : ℝ) = ∑ j : Fin Y_max,
      ((w : ℝ) - ((Finset.univ.filter fun n : Fin w => isBlocked j n).card : ℝ)) := by
    change (goodCells.card : ℝ) = _
    have hprod : goodCells.card = ∑ j : Fin Y_max, (Finset.univ.filter fun n : Fin w => ¬ isBlocked j n).card := by
      have h1 : goodCells = (Finset.univ.sigma (fun j : Fin Y_max =>
          Finset.univ.filter fun n : Fin w => ¬ isBlocked j n)).map
          ⟨fun p => (p.1, p.2), fun a b h => by cases a; cases b; simp_all⟩ := by
        ext ⟨j, n⟩
        simp only [goodCells, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_map,
          Finset.mem_sigma]
        exact ⟨fun h => ⟨⟨j, n⟩, h, rfl⟩, fun ⟨⟨a, b⟩, h, heq⟩ => by cases heq; exact h⟩
      rw [h1, Finset.card_map, Finset.card_sigma]
    rw [hprod, Nat.cast_sum]
    refine Finset.sum_congr rfl fun j _ => ?_
    have hcompl : (Finset.univ.filter fun n : Fin w => ¬ isBlocked j n).card +
        (Finset.univ.filter fun n : Fin w => isBlocked j n).card = w := by
      have := Finset.card_filter_add_card_filter_not (s := (Finset.univ : Finset (Fin w)))
        (p := fun n => isBlocked j n)
      simp only [Finset.card_univ, Fintype.card_fin] at this
      omega
    have hR : ((Finset.univ.filter fun n : Fin w => ¬ isBlocked j n).card : ℝ) +
        ((Finset.univ.filter fun n : Fin w => isBlocked j n).card : ℝ) = (w : ℝ) := by
      exact_mod_cast hcompl
    linarith
  let Y_max_val : ℕ := Finset.univ.sup' (Finset.univ_nonempty_iff.mpr ⟨⟨0, hM⟩⟩) Y
  have hrow_diff : ∀ j : Fin Y_max,
      (∑ m : Fin M, if j.val < Y m then aMid j.val m.succ - aMid j.val m.castSucc else 0) -
        ((w : ℝ) - ((Finset.univ.filter fun n : Fin w => isBlocked j n).card : ℝ)) ≤
      if Y_min ≤ j.val ∧ j.val < Y_max_val then
        4 * (1 + ((Finset.univ.filter fun k : Fin (M - 1) =>
          decide (Y ⟨k.val, by omega⟩ ≤ j.val) ≠ decide (Y ⟨k.val + 1, by omega⟩ ≤ j.val)).card : ℝ))
      else 0 := fun j => by
    have ha0 : aMid j.val 0 = 0 := by dsimp only [aMid]; rw [hB0, hS0]; ring
    have haw : aMid j.val (Fin.last M) = (w : ℝ) := by dsimp only [aMid]; rw [hBM, hSM]; ring
    have hj_mid_le : (j.val : ℝ) + 1 / 2 ≤ (Y_max : ℝ) := by
      have : (j.val : ℝ) + 1 ≤ (Y_max : ℝ) := by exact_mod_cast j.isLt
      linarith
    have hmono : ∀ m : Fin M, aMid j.val m.castSucc ≤ aMid j.val m.succ := fun m =>
      hOrd m ((j.val : ℝ) + 1 / 2) (by positivity) hj_mid_le
    have htele : ∑ m : Fin M, (aMid j.val m.succ - aMid j.val m.castSucc) = (w : ℝ) := by
      have hgen : ∀ (n : ℕ) (f : Fin (n + 1) → ℝ), ∑ m : Fin n, (f m.succ - f m.castSucc) = f (Fin.last n) - f 0 := by
        intro n
        induction n with
        | zero => intro f; simp
        | succ n ihn =>
          intro f
          rw [Fin.sum_univ_castSucc]
          have hsh : ∑ i : Fin n, (f i.castSucc.succ - f i.castSucc.castSucc) =
              ∑ i : Fin n, (f i.succ.castSucc - f i.castSucc.castSucc) :=
            Finset.sum_congr rfl fun i _ => by rw [Fin.succ_castSucc]
          rw [hsh, ihn (fun i => f i.castSucc)]
          simp only [Fin.succ_last, Fin.castSucc_zero]
          ring
      rw [hgen M (aMid j.val), haw, ha0, sub_zero]
    by_cases hlo : j.val < Y_min
    · have hnot_in : ¬ (Y_min ≤ j.val ∧ j.val < Y_max_val) := by omega
      simp only [hnot_in, ↓reduceIte]
      have hall_lt : ∀ m : Fin M, j.val < Y m := fun m =>
        lt_of_lt_of_le hlo (Finset.inf'_le Y (Finset.mem_univ m))
      have hnob : ∀ n : Fin w, ¬ isBlocked j n := fun n ⟨m, hm, _⟩ => by
        have := hall_lt m; omega
      have hfilt0 : (Finset.univ.filter fun n : Fin w => isBlocked j n) = ∅ := by ext n; simp [hnob n]
      rw [hfilt0, Finset.card_empty, Nat.cast_zero, sub_zero]
      have hsum_w : (∑ m : Fin M, if j.val < Y m then aMid j.val m.succ - aMid j.val m.castSucc else 0) = (w : ℝ) := by
        simpa [hall_lt] using htele
      rw [hsum_w, sub_self]
    · by_cases hhi : Y_max_val ≤ j.val
      · have hnot_in : ¬ (Y_min ≤ j.val ∧ j.val < Y_max_val) := by omega
        simp only [hnot_in, ↓reduceIte]
        have hall_ge : ∀ m : Fin M, Y m ≤ j.val := fun m =>
          le_trans (Finset.le_sup' Y (Finset.mem_univ m)) hhi
        have hsum0 : (∑ m : Fin M, if j.val < Y m then aMid j.val m.succ - aMid j.val m.castSucc else 0) = 0 :=
          Finset.sum_eq_zero fun m _ => by simp [show ¬ j.val < Y m by have := hall_ge m; omega]
        rw [hsum0]
        have hle_w : ((Finset.univ.filter fun n : Fin w => isBlocked j n).card : ℝ) ≤ (w : ℝ) := by
          exact_mod_cast (Finset.card_filter_le _ _).trans (by simp)
        linarith
      · have hin : Y_min ≤ j.val ∧ j.val < Y_max_val := by omega
        simp only [hin, and_self, ↓reduceIte]
        let flag : Fin M → Bool := fun m => decide (Y m ≤ j.val)
        have hfl := flagged_cells_card_le M w (aMid j.val) flag ha0 haw hmono
        have hflag_eq : (Finset.univ.filter fun n : Fin w => isBlocked j n) =
            (Finset.univ.filter fun n : Fin w =>
              ∃ m : Fin M, flag m = true ∧
                (n.val : ℝ) < aMid j.val m.succ + 1 / 2 ∧ aMid j.val m.castSucc - 1 / 2 < (n.val : ℝ) + 1) := by
          ext n; simp [isBlocked, flag]
        rw [hflag_eq]
        have hcomp : (∑ m : Fin M, if j.val < Y m then aMid j.val m.succ - aMid j.val m.castSucc else 0) +
            (∑ m : Fin M, if flag m = true then aMid j.val m.succ - aMid j.val m.castSucc else 0) = (w : ℝ) := by
          rw [← Finset.sum_add_distrib, ← htele]
          refine Finset.sum_congr rfl fun m _ => ?_
          dsimp only [flag]; by_cases h : Y m ≤ j.val
          · simp [h, show ¬ j.val < Y m by omega]
          · simp [h, show j.val < Y m by omega]
        linarith
  rw [hL_row, hP_row, ← Finset.sum_sub_distrib]
  have hsum_le : (∑ j : Fin Y_max,
      ((∑ m : Fin M, if j.val < Y m then aMid j.val m.succ - aMid j.val m.castSucc else 0) -
        ((w : ℝ) - ((Finset.univ.filter fun n : Fin w => isBlocked j n).card : ℝ)))) ≤
      ∑ j : Fin Y_max, if Y_min ≤ j.val ∧ j.val < Y_max_val then
        4 * (1 + ((Finset.univ.filter fun k : Fin (M - 1) =>
          decide (Y ⟨k.val, by omega⟩ ≤ j.val) ≠ decide (Y ⟨k.val + 1, by omega⟩ ≤ j.val)).card : ℝ))
      else 0 := Finset.sum_le_sum fun j _ => hrow_diff j
  have hYmin_le_Ymax : Y_min ≤ Y_max_val := by
    rcases Finset.exists_mem_eq_inf' (Finset.univ_nonempty_iff.mpr ⟨⟨0, hM⟩⟩) Y with ⟨m0, _, hm0⟩
    dsimp only [Y_min, Y_max_val]
    rw [hm0]; exact Finset.le_sup' Y (Finset.mem_univ m0)
  have hdiff_le_TV : ∀ m1 m2 : Fin M, |(Y m1 : ℝ) - (Y m2 : ℝ)| ≤ TV := by
    have hstep : ∀ (a b : ℕ) (ha : a < M) (hb : b < M), a ≤ b →
        |(Y ⟨b, hb⟩ : ℝ) - (Y ⟨a, ha⟩ : ℝ)| ≤
          ∑ k ∈ Finset.univ.filter (fun k : Fin (M - 1) => a ≤ k.val ∧ k.val < b),
            |(Y ⟨k.val + 1, by omega⟩ : ℝ) - (Y ⟨k.val, by omega⟩ : ℝ)| := by
      intro a b
      induction b with
      | zero =>
        intro ha hb hab
        have ha0 : a = 0 := by omega
        subst ha0; simp
      | succ b ihb =>
        intro ha hb hab
        by_cases heq : a = b + 1
        · subst heq; simp; exact Finset.sum_nonneg fun _ _ => abs_nonneg _
        · have hab' : a ≤ b := by omega
          have hprev := ihb ha (by omega) hab'
          have htri : |(Y ⟨b + 1, hb⟩ : ℝ) - (Y ⟨a, ha⟩ : ℝ)| ≤
              |(Y ⟨b, by omega⟩ : ℝ) - (Y ⟨a, ha⟩ : ℝ)| +
              |(Y ⟨b + 1, hb⟩ : ℝ) - (Y ⟨b, by omega⟩ : ℝ)| := by
            have := abs_add_le ((Y ⟨b, by omega⟩ : ℝ) - (Y ⟨a, ha⟩ : ℝ))
              ((Y ⟨b + 1, hb⟩ : ℝ) - (Y ⟨b, by omega⟩ : ℝ))
            simpa only [sub_add_sub_cancel'] using this
          let kb : Fin (M - 1) := ⟨b, by omega⟩
          have hfilt_eq : Finset.univ.filter (fun k : Fin (M - 1) => a ≤ k.val ∧ k.val < b + 1) =
              insert kb (Finset.univ.filter (fun k : Fin (M - 1) => a ≤ k.val ∧ k.val < b)) := by
            ext k; simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_insert, Fin.ext_iff, kb]
            omega
          have hnotmem : kb ∉ Finset.univ.filter (fun k : Fin (M - 1) => a ≤ k.val ∧ k.val < b) := by
            simp [kb]
          rw [hfilt_eq, Finset.sum_insert hnotmem]
          dsimp only [kb]
          linarith
    have hstepTV : ∀ (a b : ℕ) (ha : a < M) (hb : b < M), a ≤ b →
        |(Y ⟨b, hb⟩ : ℝ) - (Y ⟨a, ha⟩ : ℝ)| ≤ TV := fun a b ha hb hab =>
      (hstep a b ha hb hab).trans
        (Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _) fun _ _ _ => abs_nonneg _)
    intro m1 m2
    rcases le_total m1.val m2.val with h | h
    · rw [abs_sub_comm]; exact hstepTV m1.val m2.val m1.isLt m2.isLt h
    · exact hstepTV m2.val m1.val m2.isLt m1.isLt h
  have hspan_le_TV : ((Y_max_val - Y_min : ℕ) : ℝ) ≤ TV := by
    rcases Finset.exists_mem_eq_inf' (Finset.univ_nonempty_iff.mpr ⟨⟨0, hM⟩⟩) Y with ⟨m_lo, _, hlo⟩
    rcases Finset.exists_mem_eq_sup' (Finset.univ_nonempty_iff.mpr ⟨⟨0, hM⟩⟩) Y with ⟨m_hi, _, hhi⟩
    rw [Nat.cast_sub hYmin_le_Ymax]
    dsimp only [Y_max_val, Y_min]
    rw [hhi, hlo]
    have hle : (Y m_lo : ℝ) ≤ (Y m_hi : ℝ) := by
      have : Y m_lo ≤ Y m_hi := by rw [← hlo, ← hhi]; exact hYmin_le_Ymax
      exact_mod_cast this
    rw [← abs_of_nonneg (sub_nonneg.mpr hle)]
    exact hdiff_le_TV m_hi m_lo
  have hsum_one : (∑ j : Fin Y_max, if Y_min ≤ j.val ∧ j.val < Y_max_val then (1 : ℝ) else 0) ≤ TV := by
    rw [Finset.sum_boole]
    have hcard : (Finset.univ.filter fun j : Fin Y_max => Y_min ≤ j.val ∧ j.val < Y_max_val).card ≤ Y_max_val - Y_min := by
      have himg : (Finset.univ.filter fun j : Fin Y_max => Y_min ≤ j.val ∧ j.val < Y_max_val).image Fin.val ⊆
          Finset.Ico Y_min Y_max_val := fun v hv => by
        rcases Finset.mem_image.mp hv with ⟨j, hj, rfl⟩
        exact Finset.mem_Ico.mpr (Finset.mem_filter.mp hj).2
      rw [← Finset.card_image_of_injective _ Fin.val_injective]
      exact (Finset.card_le_card himg).trans (by rw [Nat.card_Ico])
    have hR : ((Finset.univ.filter fun j : Fin Y_max => Y_min ≤ j.val ∧ j.val < Y_max_val).card : ℝ) ≤
        ((Y_max_val - Y_min : ℕ) : ℝ) := by exact_mod_cast hcard
    linarith
  have hsum_trans : (∑ j : Fin Y_max, if Y_min ≤ j.val ∧ j.val < Y_max_val then
      ((Finset.univ.filter fun k : Fin (M - 1) =>
        decide (Y ⟨k.val, by omega⟩ ≤ j.val) ≠ decide (Y ⟨k.val + 1, by omega⟩ ≤ j.val)).card : ℝ) else 0) ≤ TV := by
    have hle1 : (∑ j : Fin Y_max, if Y_min ≤ j.val ∧ j.val < Y_max_val then
        ((Finset.univ.filter fun k : Fin (M - 1) =>
          decide (Y ⟨k.val, by omega⟩ ≤ j.val) ≠ decide (Y ⟨k.val + 1, by omega⟩ ≤ j.val)).card : ℝ) else 0) ≤
        ∑ j : Fin Y_max, ∑ k : Fin (M - 1),
          if decide (Y ⟨k.val, by omega⟩ ≤ j.val) ≠ decide (Y ⟨k.val + 1, by omega⟩ ≤ j.val) then (1 : ℝ) else 0 := by
      refine Finset.sum_le_sum fun j _ => ?_
      rw [Finset.sum_boole]
      split_ifs
      · exact le_rfl
      · positivity
    refine hle1.trans ?_
    rw [Finset.sum_comm]
    refine Finset.sum_le_sum fun k _ => ?_
    rw [Finset.sum_boole]
    let a := Y ⟨k.val, by omega⟩
    let b := Y ⟨k.val + 1, by omega⟩
    have himg : (Finset.univ.filter fun j : Fin Y_max => decide (a ≤ j.val) ≠ decide (b ≤ j.val)).image Fin.val ⊆
        Finset.Ico (min a b) (max a b) := fun v hv => by
      rcases Finset.mem_image.mp hv with ⟨j, hj, rfl⟩
      have hne := (Finset.mem_filter.mp hj).2
      rw [Finset.mem_Ico]
      by_cases hab : a ≤ b
      · rw [min_eq_left hab, max_eq_right hab]
        by_cases ha : a ≤ j.val <;> by_cases hb : b ≤ j.val <;> simp_all; omega
      · rw [min_eq_right (le_of_not_ge hab), max_eq_left (le_of_not_ge hab)]
        by_cases ha : a ≤ j.val <;> by_cases hb : b ≤ j.val <;> simp_all; omega
    have hcard : (Finset.univ.filter fun j : Fin Y_max => decide (a ≤ j.val) ≠ decide (b ≤ j.val)).card ≤
        max a b - min a b := by
      rw [← Finset.card_image_of_injective _ Fin.val_injective]
      exact (Finset.card_le_card himg).trans (by rw [Nat.card_Ico])
    have hR : ((Finset.univ.filter fun j : Fin Y_max => decide (a ≤ j.val) ≠ decide (b ≤ j.val)).card : ℝ) ≤
        ((max a b - min a b : ℕ) : ℝ) := by exact_mod_cast hcard
    have habs : ((max a b - min a b : ℕ) : ℝ) = |(b : ℝ) - (a : ℝ)| := by
      rw [Nat.cast_sub (min_le_max), Nat.cast_max, Nat.cast_min]
      rcases le_total (a : ℝ) (b : ℝ) with h | h
      · rw [max_eq_right h, min_eq_left h, abs_of_nonneg (by linarith)]
      · rw [max_eq_left h, min_eq_right h, abs_of_nonpos (by linarith)]; ring
    linarith
  have hRHS_split : (∑ j : Fin Y_max, if Y_min ≤ j.val ∧ j.val < Y_max_val then
      4 * (1 + ((Finset.univ.filter fun k : Fin (M - 1) =>
        decide (Y ⟨k.val, by omega⟩ ≤ j.val) ≠ decide (Y ⟨k.val + 1, by omega⟩ ≤ j.val)).card : ℝ)) else 0) =
      4 * (∑ j : Fin Y_max, if Y_min ≤ j.val ∧ j.val < Y_max_val then (1 : ℝ) else 0) +
      4 * (∑ j : Fin Y_max, if Y_min ≤ j.val ∧ j.val < Y_max_val then
        ((Finset.univ.filter fun k : Fin (M - 1) =>
          decide (Y ⟨k.val, by omega⟩ ≤ j.val) ≠ decide (Y ⟨k.val + 1, by omega⟩ ≤ j.val)).card : ℝ) else 0) := by
    rw [← mul_add, ← Finset.sum_add_distrib, Finset.mul_sum]
    refine Finset.sum_congr rfl fun j _ => by split_ifs <;> ring
  linarith

/-! ## Section 3: Wall-Packing Oracle and Rotated Left/Right Wall Packers -/

/-- A wall-packing oracle for right trapezoids `rightTrapezoid χ_w z_w L_w` with `T0 / 2 ≤ z_w ≤ T0`
and base width `χ_w ≥ 20 / T0`, achieving waste `≤ E_wall` whenever `L_w ≤ 25 / T0^2`. -/
def WallOracle (T0 E_wall : ℝ) : Prop :=
  ∀ (χ_w z_w : ℝ) (L_w : ℕ),
    20 / T0 ≤ χ_w → (1 / 2 : ℝ) * T0 ≤ z_w → z_w ≤ T0 → (L_w : ℝ) ≤ 25 / T0 ^ 2 →
    ∃ P : RegionPacking (rightTrapezoid χ_w z_w (L_w : ℝ)),
      rightTrapezoidArea χ_w z_w (L_w : ℝ) - (P.card : ℝ) ≤ E_wall

/-- Pack a left-slanted wall `{0 ≤ x ≤ C - T * y, Y0 ≤ y ≤ H_top}` via proper `-90°` rotation
`(X, Y) ↦ (Y, H_top - X)` of `rightTrapezoid (C - T * H_top) T (H_top - Y0)`. -/
theorem packLeftWall_of_oracle {T0 E_wall C T : ℝ} (hO : WallOracle T0 E_wall)
    (Y0 H_top : ℕ) (hYH : Y0 ≤ H_top)
    (hχw : 20 / T0 ≤ C - T * (H_top : ℝ))
    (hTlo : (1 / 2 : ℝ) * T0 ≤ T) (hThi : T ≤ T0)
    (hLw : ((H_top - Y0 : ℕ) : ℝ) ≤ 25 / T0 ^ 2) :
    ∃ P : RegionPacking
      {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ C - T * x 1 ∧ (Y0 : ℝ) ≤ x 1 ∧ x 1 ≤ (H_top : ℝ)},
      rightTrapezoidArea (C - T * (H_top : ℝ)) T ((H_top - Y0 : ℕ) : ℝ) - (P.card : ℝ) ≤ E_wall := by
  rcases hO (C - T * (H_top : ℝ)) T (H_top - Y0) hχw hTlo hThi hLw with ⟨P0, hP0⟩
  let v : Fin 2 → ℝ := vec2 0 (H_top : ℝ)
  have hMap : ∀ p ∈ rightTrapezoid (C - T * (H_top : ℝ)) T ((H_top - Y0 : ℕ) : ℝ),
      vec2 (v 0 + 0 * p 0 - (-1) * p 1) (v 1 + (-1) * p 0 + 0 * p 1) ∈
        {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ C - T * x 1 ∧ (Y0 : ℝ) ≤ x 1 ∧ x 1 ≤ (H_top : ℝ)} := by
    intro p hp
    have h0 : vec2 (v 0 + 0 * p 0 - (-1) * p 1) (v 1 + (-1) * p 0 + 0 * p 1) 0 = p 1 := by
      simp [v]
    have h1 : vec2 (v 0 + 0 * p 0 - (-1) * p 1) (v 1 + (-1) * p 0 + 0 * p 1) 1 = (H_top : ℝ) - p 0 := by
      simp [v]; ring
    change 0 ≤ _ ∧ _ ∧ _ ∧ _
    rw [h0, h1]
    have hsub : ((H_top - Y0 : ℕ) : ℝ) = (H_top : ℝ) - (Y0 : ℝ) := Nat.cast_sub hYH
    refine ⟨hp.2.2.1, ?_, by linarith [hp.2.1, hsub], by linarith [hp.1]⟩
    linarith [hp.2.2.2]
  exact ⟨P0.rigidMap 0 (-1) (by norm_num) v hMap, by simpa [RegionPacking.rigidMap_card] using hP0⟩

/-- Pack a right-slanted wall `{C - T * y ≤ x ≤ W, Y0 ≤ y ≤ H_top}` via proper `+90°` rotation
`(X, Y) ↦ (W - Y, Y0 + X)` of `rightTrapezoid (W - (C - T * Y0)) T (H_top - Y0)`. -/
theorem packRightWall_of_oracle {T0 E_wall W C T : ℝ} (hO : WallOracle T0 E_wall)
    (Y0 H_top : ℕ) (hYH : Y0 ≤ H_top)
    (hχw : 20 / T0 ≤ W - (C - T * (Y0 : ℝ)))
    (hTlo : (1 / 2 : ℝ) * T0 ≤ T) (hThi : T ≤ T0)
    (hLw : ((H_top - Y0 : ℕ) : ℝ) ≤ 25 / T0 ^ 2) :
    ∃ P : RegionPacking
      {x : Fin 2 → ℝ | C - T * x 1 ≤ x 0 ∧ x 0 ≤ W ∧ (Y0 : ℝ) ≤ x 1 ∧ x 1 ≤ (H_top : ℝ)},
      rightTrapezoidArea (W - (C - T * (Y0 : ℝ))) T ((H_top - Y0 : ℕ) : ℝ) - (P.card : ℝ) ≤ E_wall := by
  rcases hO (W - (C - T * (Y0 : ℝ))) T (H_top - Y0) hχw hTlo hThi hLw with ⟨P0, hP0⟩
  let v : Fin 2 → ℝ := vec2 W (Y0 : ℝ)
  have hMap : ∀ p ∈ rightTrapezoid (W - (C - T * (Y0 : ℝ))) T ((H_top - Y0 : ℕ) : ℝ),
      vec2 (v 0 + 0 * p 0 - 1 * p 1) (v 1 + 1 * p 0 + 0 * p 1) ∈
        {x : Fin 2 → ℝ | C - T * x 1 ≤ x 0 ∧ x 0 ≤ W ∧ (Y0 : ℝ) ≤ x 1 ∧ x 1 ≤ (H_top : ℝ)} := by
    intro p hp
    have h0 : vec2 (v 0 + 0 * p 0 - 1 * p 1) (v 1 + 1 * p 0 + 0 * p 1) 0 = W - p 1 := by
      simp [v]
    have h1 : vec2 (v 0 + 0 * p 0 - 1 * p 1) (v 1 + 1 * p 0 + 0 * p 1) 1 = (Y0 : ℝ) + p 0 := by
      simp [v]
    change _ ≤ _ ∧ _ ∧ _ ∧ _
    rw [h0, h1]
    have hsub : ((H_top - Y0 : ℕ) : ℝ) = (H_top : ℝ) - (Y0 : ℝ) := Nat.cast_sub hYH
    refine ⟨by linarith [hp.2.2.2], by linarith [hp.2.2.1], by linarith [hp.1], by linarith [hp.2.1, hsub]⟩
  exact ⟨P0.rigidMap 0 1 (by norm_num) v hMap, by simpa [RegionPacking.rigidMap_card] using hP0⟩

end SquarePacking.UpperBound
