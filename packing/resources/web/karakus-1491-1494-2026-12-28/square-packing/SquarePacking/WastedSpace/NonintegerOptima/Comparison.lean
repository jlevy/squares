module

public import SquarePacking.WastedSpace.NonintegerOptima.Upper
public import SquarePacking.WastedSpace.TwoOrientationAbove
public import SquarePacking.WastedSpace.TwoOrientationBelow
public import SquarePacking.WastedSpace.OrientationThreshold
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Shorten the side and increase the tile count simultaneously -/

@[expose] public section
noncomputable section

open Filter

namespace SquarePacking.WastedSpace.NonintegerOptima

theorem power {m : ℝ} (hm : 0 ≤ m) :
    (m ^ (2 / 3 : ℝ)) ^ 3 = m ^ 2 := by
  rw [← Real.rpow_mul_natCast hm]
  norm_num

theorem prev {k : ℕ} (hk : 2 ≤ (k : ℝ)) :
    ((k - 1 : ℕ) : ℝ) = k - (1 : ℝ) := by
  rw [Nat.cast_sub (by exact_mod_cast (show (1 : ℝ) ≤ k by linarith)), Nat.cast_one]

theorem U_prev {k r : ℝ} (hk : 2 ≤ k) (hr : 0 ≤ r) (lt : r ≤ 1) :
    U k r ≤ 2 * (k - 1) ^ (2 / 3 : ℝ) := by
  let u := (k - 1) ^ (2 / 3 : ℝ)
  have big : 1 ≤ u := Real.one_le_rpow (by linarith) (by norm_num)
  have eq : u ^ 3 = (k - 1) ^ 2 := power (by linarith)
  apply U_le hr (by change 0 ≤ 2 * u; positivity)
  · apply le_of_pow_le_pow_left₀ (by decide : (2 : ℕ) ≠ 0) (sq_nonneg _)
    change k ^ 2 ≤ ((2 * u) ^ 2) ^ 2
    linarith [pow_le_pow_right₀ big (show 3 ≤ 4 by decide), sq_nonneg (k - 2), hk]
  · change _ ≤ (2 * u) ^ 3
    linarith [mul_le_of_le_one_right (sq_nonneg k) lt, sq_nonneg (k - 2)]

theorem U_small {k r : ℝ} (hk : 1 ≤ k) (hr : 0 ≤ r) (lt : r ≤ 1) : U k r ≤ k :=
  U_le hr (by linarith) (le_self_pow₀ hk (by decide))
    ((mul_le_of_le_one_right (sq_nonneg k) lt).trans (pow_le_pow_right₀ hk (by decide)))

/-- Above the lower grid, its first extra square forces the side offset
to be large enough for the two-orientation waste law to apply at full size. -/
theorem lower :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ {L r : ℝ} {n : ℕ}
      (P : Packing (Fin n) L L), L = k - r → 0 < r → r < 1 →
      (k - 1) ^ 2 < n → P.UsesAtMost 2 → c * U k r ≤ P.waste := by
  obtain ⟨a, ha, low⟩ := two_orientation_below_bounds
  obtain ⟨b, hb, high⟩ := two_orientation_above_bounds
  obtain ⟨d, hd, gain⟩ := two_orientation_first_lower
  let e := min d 1
  have ep : 0 < e := lt_min hd one_pos
  refine ⟨min a (b * e / 2), by positivity, ?_⟩
  filter_upwards [low, tendsto_natCast_atTop_atTop.eventually_ge_atTop
    ((4000000 : ℝ) ^ 3 + 1)] with k below size
  intro L r n P eq hr lt many angles
  have hk : 2 ≤ (k : ℝ) := by linarith
  have hl : 0 ≤ L := by linarith
  have waste := orientationWaste_le hl P angles
  have up := U_pos (by linarith : 0 < (k : ℝ)) r
  rcases le_total r (1 / 2) with half | half
  · have z := (below hr half).1
    rw [← eq] at z
    exact (mul_le_mul_of_nonneg_right (min_le_left ..) up.le).trans
      (z.trans waste)
  let m := k - 1
  have mm : (m : ℝ) = k - (1 : ℝ) := prev hk
  have mp : 1 ≤ (m : ℝ) := by linarith
  have x := gain (k := m) (by exact_mod_cast mp) many P hl angles
  have w : e * (m : ℝ) ^ (2 / 3 : ℝ) ≤ m * (1 - r) := by
    have h : (m : ℝ) * (m : ℝ) ^ (-(1 / 3) : ℝ) = (m : ℝ) ^ (2 / 3 : ℝ) := by
      nth_rw 1 [← Real.rpow_one (m : ℝ)]
      rw [← Real.rpow_add (by linarith : 0 < (m : ℝ))]
      norm_num
    rw [← h, mul_left_comm]
    apply mul_le_mul_of_nonneg_left _ (Nat.cast_nonneg m)
    exact (mul_le_mul_of_nonneg_right (min_le_left ..) (by positivity)).trans (by linarith)
  have g := (high (k := m) (r := 1 - r) (by linarith) (by linarith) (by linarith)).1
  rw [show (m : ℝ) + (1 - r) = L by linarith] at g
  have cmp := le_min w (mul_le_of_le_one_left (by positivity)
    (show e ≤ 1 from min_le_right ..))
  have u := U_prev hk hr.le lt.le
  rw [← mm] at u
  apply (mul_le_mul_of_nonneg_right (min_le_right ..) up.le).trans
  apply le_trans _ ((mul_le_mul_of_nonneg_left cmp hb.le).trans (g.trans waste))
  linarith only [mul_le_mul_of_nonneg_left u (mul_pos hb ep).le]

/-- Moving left by at most U/k increases the comparison scale by
at most a factor of two. -/
theorem shifted {k r t : ℝ} (hk : 0 < k) (hr : 0 < r) (ht : 0 < t)
    (le : t * k ≤ U k r) : U k (r + t) ≤ 2 * U k r := by
  have up := U_pos hk r
  have sq := U_sq (r := r) hk.le
  apply U_le (by positivity) (by positivity)
  · linarith [sq_nonneg (U k r)]
  · linarith only [mul_le_mul_of_nonneg_left le hk.le, mul_le_mul_of_nonneg_right sq up.le,
      U_cube (k := k) hr.le, pow_pos up 3]

/-- A uniform strict improvement over every two-orientation packing
beating the lower integer grid. -/
theorem improvement :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ {L r : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      L = k - r → 0 < r → r < 1 → (k - 1) ^ 2 < n → P.UsesAtMost 2 →
      let t := c * U k r / k
      0 ≤ L - t ∧ n + c * U k r ≤ (orientationPackingNumber 3 (L - t) : ℝ) := by
  obtain ⟨a, ha, law⟩ := lower
  let c := min 1 (a / 8)
  have cp : 0 < c := by unfold c; positivity
  have ca : c ≤ a / 8 := min_le_right ..
  have c1 : c ≤ 1 := min_le_left ..
  refine ⟨c, cp, ?_⟩
  filter_upwards [law, negligible cp, tendsto_natCast_atTop_atTop.eventually_ge_atTop (2 : ℝ)]
    with k low upper hk
  intro L r n P eq hr lt many ang t
  have kp : 0 < (k : ℝ) := by linarith
  have up := U_pos kp r
  have tp : 0 < t := div_pos (mul_pos cp up) kp
  have tk : t * k = c * U k r := div_mul_cancel₀ _ kp.ne'
  have le : t * k ≤ U k r := tk.trans_le (mul_le_of_le_one_left up.le c1)
  have t1 : t ≤ 1 := by
    apply le_of_mul_le_mul_right _ kp
    linarith [U_small (by linarith : 1 ≤ (k : ℝ)) hr.le lt.le]
  have comp := (upper (r + t) (by positivity) (by linarith)).trans
    (mul_le_mul_of_nonneg_left (shifted kp hr tp le) cp.le)
  have cost := low P eq hr lt many ang
  rw [Packing.waste, Fintype.card_fin] at cost
  rw [orientationWaste, show (k : ℝ) - (r + t) = L - t by linarith] at comp
  refine ⟨by linarith, ?_⟩
  linarith only [cost, comp, tk, mul_le_mul_of_nonneg_right ca up.le, sq_nonneg t,
    mul_pos cp up, mul_le_mul_of_nonneg_right (by linarith : L ≤ k) tp.le]

end SquarePacking.WastedSpace.NonintegerOptima
