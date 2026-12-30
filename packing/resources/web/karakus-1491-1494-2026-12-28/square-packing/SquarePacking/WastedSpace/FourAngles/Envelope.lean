module

public import SquarePacking.WastedSpace.FourAngles.CappedScale
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # The four-orientation bound right up to the next integer -/

@[expose] public section
noncomputable section

open Set

namespace SquarePacking.WastedSpace.FourAngles

open Real

/-- We may round the reciprocal slope up even on a board in [X, X+1].
The width constraint and height rounding cost at most 650 x^8 in total. -/
theorem capped_board (k : ℕ) {L x Δ R : ℝ} (big : 512 ≤ x) (dp : 0 < Δ)
    (dr : Δ ≤ R) (ru : R ≤ 1) (split : L = (k : ℝ) + 1 - Δ)
    (room : 32 * x ^ 16 ≤ L) (cap : L ≤ scaleFactor R * x ^ 20 + 33 * x ^ 16) :
    orientationWaste 4 L ≤ 10 / 3 * scaleFactor R * x ^ 12 +
      29000 * R * x ^ 11 + 650 * x ^ 8 := by
  obtain ⟨f,h,size⟩ := scale_frame big
  have xm : 1 ≤ x := by linarith
  have xp : 0 < x := by linarith
  have rp := dp.trans_le dr
  have ap := factor_pos rp
  have m : (f.m : ℝ) ≤ 2 * x ^ 8 := by linarith only [size.2,one_le_pow₀ (n := 8) xm]
  have fits : 8 * (f.m : ℝ) ^ 2 ≤ L := by
    linarith only [room,pow_le_pow_left₀ (Nat.cast_nonneg (α := ℝ) f.m) m 2]
  have step := (scales h xm size.1).1
  have cost : L * f.t ≤ scaleFactor R * x ^ 12 + 33 * x ^ 8 := by
    linarith only [mul_le_mul_of_nonneg_right cap f.ht.le,
      mul_le_mul_of_nonneg_left step
        (show 0 ≤ scaleFactor R * x ^ 12 + 33 * x ^ 8 by positivity)]
  have upper : scaleFactor R ≤ 24 := by
    unfold scaleFactor
    linarith only [ru, mul_le_mul_of_nonneg_right factor_bounds_root.2 rp.le]
  have round : L * f.t ^ 2 ≤ 57 * x ^ 8 := by
    linarith only [mul_le_mul_of_nonneg_right cost f.ht.le, step,
      mul_le_mul_of_nonneg_left step (show 0 ≤ scaleFactor R * x ^ 4 by positivity),
      mul_le_mul_of_nonneg_right upper (pow_nonneg xp.le 4),pow_le_pow_right₀ xm
        (show 4 ≤ 8 by decide),one_le_pow₀ (n := 8) xm]
  have e := board h k dp (dr.trans ru) split fits
  have b := band_cost_split h xm size dp (dr.trans ru)
  have fwd := mul_le_mul_of_nonneg_left dr
    (show 0 ≤ 4 * √2 * x ^ 12 + 7250 * x ^ 11 by positivity)
  unfold scaleFactor at cost ⊢
  linarith only [e,b,fwd,cost,round,m,pow_nonneg xp.le 8]

/-- A bound at every trial side from X up to X+1. R may be any upper
bound for the distance Δ to the next integer, up to one. -/
theorem trial_waste (k : ℕ) {X L Δ R : ℝ} (big : 32 * 512 ^ 20 ≤ X)
    (lo : X ≤ L) (hi : L ≤ X + 1) (split : L = (k : ℝ) + 1 - Δ)
    (dp : 0 < Δ) (dr : Δ ≤ R) (ru : R ≤ 1) :
    orientationWaste 4 L ≤ 10 / 3 * scaleFactor R ^ (2 / 5 : ℝ) * X ^ (3 / 5 : ℝ) +
      29000 * R ^ (9 / 20 : ℝ) * X ^ (11 / 20 : ℝ) + 130 * √X := by
  obtain ⟨x,hx,opt,room,cap⟩ := capped_scale big (dp.trans_le dr) ru
  have b := capped_board k hx dp dr ru split (room.trans lo)
    (by linarith only [hi,cap,one_le_pow₀ (n := 16) (show 1 ≤ x by linarith)])
  obtain ⟨lead,err,h⟩ := weighted_costs (dp.trans_le dr) (by linarith : 0 ≤ x) opt room
  linarith only [b,lead,err,h]

/-- The estimate is uniform over the whole closed interval, including r = 1. -/
theorem envelope (k : ℕ) {r L : ℝ} (hr : 0 ≤ r) (hu : r ≤ 1)
    (split : L = (k : ℝ) + r) (big : 32 * 512 ^ 20 ≤ L) :
    orientationWaste 4 L ≤ coefficientAt r * L ^ (3 / 5 : ℝ) +
      29000 * (1 - r) ^ (9 / 20 : ℝ) * L ^ (11 / 20 : ℝ) + 130 * √L := by
  rcases hu.eq_or_lt with eq | lt
  · have e : ((k+1 : ℕ) : ℝ) = L := by push_cast; linarith
    have grid := grid_le_orientationPackingNumber (j := 4) (by decide) e.le
    have sq : L ^ 2 ≤ (orientationPackingNumber 4 L : ℝ) := by
      rw [← e] at grid ⊢
      exact_mod_cast grid
    have p : 0 ≤ L := by linarith
    have a : 0 ≤ coefficientAt r := by
      unfold coefficientAt scaleFactor
      have h : 0 ≤ 1-r := by linarith
      positivity
    apply le_trans (b := (0 : ℝ))
    · unfold orientationWaste
      linarith only [sq]
    · have h : 0 ≤ 1-r := by linarith
      positivity
  · exact trial_waste k big le_rfl (by linarith) (by linarith : L = (k : ℝ) + 1 - (1-r))
      (sub_pos.mpr lt) le_rfl (by linarith)

end SquarePacking.WastedSpace.FourAngles
