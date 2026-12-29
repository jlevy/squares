module

public import SquarePacking.WastedSpace.NonintegerOptima.Above
public import SquarePacking.WastedSpace.NonintegerOptima.Height
public import SquarePacking.WastedSpace.Orientations
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Exceptions to every pair of inclinations -/

@[expose] public section
noncomputable section

open Filter

namespace SquarePacking.WastedSpace.NonintegerOptima
open CompressionAngles

private theorem below :
    ∃ a > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ {L r : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      L = k - r → 0 < r → r ≤ 1 / 2 → ∀ S : Finset ℝ, S.card ≤ 2 →
      a * U k r ≤ P.waste + outside P S := by
  obtain ⟨c, hc, bound⟩ := two_inclinations
  refine ⟨c, hc, ?_⟩
  filter_upwards [bound] with k low
  intro L r n P eq hr half S size
  obtain ⟨_, Q, inside, total⟩ := retain P S
  have cost : c * U k r ≤ Q.waste := low Q eq hr half S size inside
  rw [Packing.waste, Fintype.card_fin] at cost ⊢
  linarith only [cost, total]

private theorem efficient {c : ℝ} (hc : 0 < c) :
    ∀ᶠ k : ℕ in atTop, ∀ {L r : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      L = minimumSide n → L = k - r → 0 < r → r < 1 →
      P.waste ≤ c * U k r ∧ P.waste ≤ 1802 * (L ^ (1 / 5 : ℝ)) ^ 3 := by
  filter_upwards [negligible (show 0 < c / 4 by positivity),
    tendsto_natCast_atTop_atTop.eventually_ge_atTop ((2000 : ℝ) ^ 5 + 2)] with k small size
  intro L r n P opt eq hr lt
  have hk : 1 ≤ (k : ℝ) := by linarith
  have kp := zero_lt_one.trans_le hk
  have up := U_pos kp r
  let t := min (c * U k r / 4) 1 / k
  have tp : 0 < t := by unfold t; positivity
  have tk : t * k = min (c * U k r / 4) 1 := div_mul_cancel₀ _ kp.ne'
  have cost : t * k ≤ c * U k r / 4 := tk.trans_le (min_le_left ..)
  have one : t * k ≤ 1 := tk.trans_le (min_le_right ..)
  have tle := (le_mul_of_one_le_right tp.le hk).trans one
  have le : t * k ≤ U k r := one.trans (le_max_of_le_left (Real.one_le_sqrt.mpr hk))
  have hl : 1 ≤ L := by linarith
  have hx : 0 ≤ L - t := by linarith
  have bound := before (b := 3) (n := n) hx (by linarith [minimum_le (b := 3) (by decide) n])
  have diff : P.waste ≤ orientationWaste 3 (L - t) + 2 * (t * k) := by
    rw [Packing.waste, Fintype.card_fin]
    linarith only [bound, mul_le_mul_of_nonneg_right (show L ≤ k by linarith) tp.le, sq_nonneg t]
  constructor
  · have z := (small (r + t) (by positivity) (by linarith)).trans
      (mul_le_mul_of_nonneg_left (shifted kp hr tp le) (show 0 ≤ c / 4 by positivity))
    rw [show (k : ℝ) - (r + t) = L - t by linarith] at z
    linarith only [diff, z, cost]
  · have z := three_orientation_upper (L := L - t) (by linarith)
    have a := Real.rpow_le_rpow hx (by linarith : L - t ≤ L) (by norm_num : (0 : ℝ) ≤ 3 / 5)
    have b := Real.one_le_rpow hl (by norm_num : (0 : ℝ) ≤ 3 / 5)
    rw [← Real.rpow_mul_natCast (by linarith : 0 ≤ L),
      show (1 / 5 : ℝ) * (↑(3 : ℕ) : ℝ) = 3 / 5 by norm_num]
    linarith only [diff, z, one, a, b]

/-- At every sufficiently large nonintegral optimum, deleting the tiles
outside a pair of absolute inclinations costs at least a constant times U. -/
theorem exceptions :
    ∃ c > (0 : ℝ), ∀ᶠ n : ℕ in atTop, (¬∃ m : ℕ, minimumSide n = m) →
      ∀ P : Packing (Fin n) (minimumSide n) (minimumSide n), ∀ S : Finset ℝ, S.card ≤ 2 →
      let k := ⌈minimumSide n⌉₊
      c * U k (k - minimumSide n) ≤ (outside P S : ℝ) := by
  obtain ⟨a, ha, low⟩ := below
  obtain ⟨d, hd, high⟩ := above (C := 1802) (by norm_num)
  let c := min (a / 2) (d / 2)
  have grow := large_ceiling (f := minimumSide) (fun _ => le_rfl)
  have lim : Tendsto minimumSide atTop atTop := tendsto_atTop.2 large_side
  refine ⟨c, by unfold c; positivity, ?_⟩
  filter_upwards [grow.eventually low, grow.eventually (efficient (half_pos ha)),
    lim.eventually high, grow.eventually (eventually_ge_atTop 2), large_side 1]
    with n g e h size hl
  intro ni P S sizeS k
  let L := minimumSide n
  let r : ℝ := k - L
  have big : 2 ≤ (k : ℝ) := by exact_mod_cast size
  obtain ⟨hr, lt, many⟩ := for_minimum big ni
  change 0 < r at hr
  change r < 1 at lt
  change 1 ≤ L at hl
  have eq : L = k - r := by unfold r; ring
  obtain ⟨small, bounded⟩ := e P rfl eq hr lt
  have up := U_pos (by linarith : 0 < (k : ℝ)) r
  rcases le_total r (1 / 2) with half | half
  · apply (mul_le_mul_of_nonneg_right (show c ≤ a / 2 from min_le_left ..) up.le).trans
    linarith only [g P eq hr half S sizeS, small]
  have z := h (m := k - 1) (u := 1 - r) P (by rw [prev big]; change L = _; linarith)
    (by change 2 ≤ k at size; omega) many (by linarith) (by linarith) bounded S sizeS
  have highpow : L ≤ (L ^ (1 / 5 : ℝ)) ^ 6 := by
    rw [← Real.rpow_mul_natCast (zero_le_one.trans hl)]
    apply Real.self_le_rpow_of_one_le hl
    norm_num
  have u := U_small (by linarith : 1 ≤ (k : ℝ)) hr.le lt.le
  apply (mul_le_mul_of_nonneg_right (show c ≤ d / 2 from min_le_right ..) up.le).trans
  apply le_trans _ z
  linarith only [mul_le_mul_of_nonneg_left (show U k r ≤ 2 * (L ^ (1 / 5 : ℝ)) ^ 6 by
    linarith only [u, highpow, hl, eq, lt]) hd.le]

theorem distinct :
    ∀ᶠ n : ℕ in atTop, (¬∃ m : ℕ, minimumSide n = m) →
      ∀ P : Packing (Fin n) (minimumSide n) (minimumSide n),
        3 ≤ (Finset.univ.image fun i => (P.tile i).inclination).card := by
  obtain ⟨c, hc, bound⟩ := exceptions
  filter_upwards [bound, large_side 1] with n law hl
  intro ni P
  let S := Finset.univ.image fun i => (P.tile i).inclination
  change 3 ≤ S.card
  by_contra! small
  have t := law ni P S (by omega)
  have all : outside P S = 0 := by
    have cover (i) : (P.tile i).inclination ∈ S :=
      Finset.mem_image_of_mem _ (Finset.mem_univ i)
    simp [outside, cover]
  rw [all, Nat.cast_zero] at t
  exact (not_lt.mpr t) (mul_pos hc (U_pos ((zero_lt_one.trans_le hl).trans_le
    (Nat.le_ceil (minimumSide n))) _))

end SquarePacking.WastedSpace.NonintegerOptima
