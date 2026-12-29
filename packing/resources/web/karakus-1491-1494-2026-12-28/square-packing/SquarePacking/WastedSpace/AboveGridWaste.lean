module

public import SquarePacking.WastedSpace.Orientations
public import SquarePacking.WastedSpace.TiltScales.AboveGrid
import SquarePacking.Fourier.DiagonalRigidity
import Mathlib.Tactic.Linarith

/-! # A uniform lower bound on wasted area just above a grid

If the waste is smaller than Lr, the grid test forces energy in small
angles. At cutoff k^(-2/5) the diagonal estimate makes this impossible
unless the waste is already of order at least k^(3/5).
-/

@[expose] public section
noncomputable section

namespace SquarePacking.WastedSpace

open Real Filter TiltScales

private theorem energy_cost {x C D E c : ℝ} (hx : 0 < x) (hc : 0 < c) (hc' : c ≤ 1)
    (hC : 0 < C) (hD : 0 < D) (he : 0 ≤ E) (large : 32 * C ≤ x ^ 5)
    (small : (16 * C + D) * c ≤ 1 / 4)
    (energy : x ^ 5 / 2 ≤ 8 * (C * (1 + E / (1 / x) ^ 2 + 1 / x * E ^ 2)) +
      D * E / (1 / x) ^ 2) :
    c * x ^ 3 ≤ E := by
  by_contra! low
  have first : E / (1 / x) ^ 2 < c * x ^ 5 := by
    rw [div_pow, one_pow, one_div, div_inv_eq_mul]
    convert mul_lt_mul_of_pos_right low (sq_pos_of_pos hx) using 1; ring
  have second : 1 / x * E ^ 2 ≤ c * x ^ 5 := by
    rw [one_div, inv_mul_le_iff₀ hx]
    have le : E ≤ x ^ 3 := low.le.trans (mul_le_of_le_one_left (by positivity) hc')
    convert mul_le_mul low.le le he (by positivity) using 1 <;> ring
  rw [mul_div_assoc D] at energy
  linarith only [energy, large, mul_le_mul_of_nonneg_right small (pow_nonneg hx.le 5),
    mul_lt_mul_of_pos_left first hD, mul_lt_mul_of_pos_left first hC,
    mul_le_mul_of_nonneg_left second hC.le]

/-- Uniform down to r = 0, with no restriction on the tile orientations. -/
theorem minimumWaste_above_grid :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ r : ℝ, 0 ≤ r → r ≤ 1 / 2 →
      c * min (k * r) ((k : ℝ) ^ (3 / 5 : ℝ)) ≤ minimumWaste (k + r) := by
  obtain ⟨D, hD, grid⟩ := grid_energy_balance
  obtain ⟨C, hC, δ, hd, diag⟩ := exists_diagonal_energy_bound
  let c := min 1 (1 / 4 / (16 * C + D))
  have hc : 0 < c := by unfold c; positivity
  have small : (16 * C + D) * c ≤ 1 / 4 :=
    (le_div_iff₀' (by positivity)).mp (min_le_right ..)
  refine ⟨c, hc, ?_⟩
  have grow := (tendsto_rpow_atTop (by norm_num : (0 : ℝ) < 1/5)).comp
    tendsto_natCast_atTop_atTop
  filter_upwards [tendsto_natCast_atTop_atTop.eventually_ge_atTop (32 * C),
    grow.eventually_ge_atTop (1 / δ)] with k big ready
  intro r hr half
  let x := (k : ℝ) ^ (1 / 5 : ℝ)
  have kp : 0 < (k : ℝ) := (by positivity : 0 < 32 * C).trans_le big
  have lp : 0 < (k : ℝ) + r := by positivity
  have xp : 0 < x := by unfold x; positivity
  have eq : x ^ 5 = k := by unfold x; rw [← rpow_mul_natCast kp.le]; norm_num
  have tiny : 1 / x ≤ δ := by
    rw [div_le_iff₀ xp, mul_comm]
    exact (div_le_iff₀ hd).mp ready
  obtain ⟨P⟩ := packingNumber_attained (k + r) (k + r)
  have ew : P.waste = minimumWaste (k + r) := by simp [Packing.waste, minimumWaste]
  rw [← ew]
  rcases le_or_gt (k * r) P.waste with high | low
  · apply le_trans _ high
    exact (mul_le_of_le_one_left (by positivity) (min_le_left ..)).trans (min_le_left ..)
  have rp : 0 < r := by
    exact pos_of_mul_pos_right ((P.waste_nonneg lp.le lp.le).trans_lt low) kp.le
  have gain := grid_surplus (Nat.cast_pos.mp kp) rp half P
    (low.le.trans (mul_le_mul_of_nonneg_right (le_add_of_nonneg_right hr) hr))
  have balance := gain.trans (grid hr half (sq_pos_of_pos (by positivity : 0 < 1 / x)) P)
  have energy := diag lp lp P (by positivity) tiny
  apply (mul_le_mul_of_nonneg_left (min_le_right ..) hc.le).trans
  rw [show (k : ℝ) ^ (3 / 5 : ℝ) = x ^ 3 by
    unfold x; rw [← rpow_mul_natCast kp.le]; norm_num]
  apply energy_cost xp hc (min_le_left ..) hC hD (P.waste_nonneg lp.le lp.le)
    (by rw [eq]; exact big) small
  rw [eq]
  apply le_of_mul_le_mul_left _ rp
  rw [mul_div_assoc] at balance
  rw [mul_div_assoc D]
  linarith only [balance, mul_le_mul_of_nonneg_left energy hr, sq_nonneg r]

/-- The transition order above a grid, also attained with just three orientations. -/
theorem above_grid_waste :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ r : ℝ, 0 ≤ r → r ≤ 1 / 2 →
      let w := min (k * r) ((k : ℝ) ^ (3 / 5 : ℝ))
      c * w ≤ minimumWaste (k + r) ∧ minimumWaste (k + r) ≤ orientationWaste 3 (k + r) ∧
        orientationWaste 3 (k + r) ≤ 3600 * w := by
  obtain ⟨c, hc, lower⟩ := minimumWaste_above_grid
  refine ⟨c, hc, ?_⟩
  filter_upwards [lower, tendsto_natCast_atTop_atTop.eventually_ge_atTop ((2000 : ℝ) ^ 5)]
    with k low big
  intro r hr half w
  have k1 : 1 ≤ (k : ℝ) := by linarith
  have kl : (k : ℝ) ≤ k + r := le_add_of_nonneg_right hr
  refine ⟨low r hr half, minimumWaste_le_orientationWaste 3 (by positivity), ?_⟩
  unfold w
  rw [mul_min_of_nonneg _ _ (by norm_num : (0 : ℝ) ≤ 3600)]
  apply le_min
  · have grid : (k : ℝ) ^ 2 ≤ orientationPackingNumber 3 (k + r) := by
      exact_mod_cast grid_le_orientationPackingNumber (by decide : 1 ≤ 3) kl
    unfold orientationWaste
    linarith only [grid, mul_le_mul_of_nonneg_right (half.trans (by linarith : (1:ℝ)/2 ≤ k)) hr,
      show 0 ≤ (k : ℝ) * r by positivity]
  · have bound : ((k : ℝ) + r) ^ (3 / 5 : ℝ) ≤ 2 * (k : ℝ) ^ (3 / 5 : ℝ) := by
      calc
        _ ≤ (2 * (k : ℝ)) ^ (3 / 5 : ℝ) := rpow_le_rpow (by positivity) (by linarith) (by norm_num)
        _ ≤ _ := by
          rw [mul_rpow (by norm_num) (by positivity)]
          exact mul_le_mul_of_nonneg_right
            (rpow_le_self_of_one_le (by norm_num) (by norm_num)) (by positivity)
    linarith only [three_orientation_upper (big.trans kl), bound]

end SquarePacking.WastedSpace
