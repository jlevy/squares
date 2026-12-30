module

public import SquarePacking.Finite.Goebel.Upper
public import SquarePacking.WastedSpace.AboveGridWaste
import SquarePacking.WastedSpace.OrientationThreshold
import SquarePacking.WastedSpace.TwoOrientationAbove
import SquarePacking.WastedSpace.TwoOrientationLower
import SquarePacking.WastedSpace.RealSides
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Uniform additive cost of extra squares

Subtract either the area bound or its tangent at k². Both residuals have
the same positive order, uniformly until a fixed fraction of the way
before the next grid. The two orientation regimes use the same argument.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.WastedSpace

open Real Filter NonintegerOptima CompressionAngles

/-- The tangent approximation costs at most one unit of area. -/
private theorem tangent {k m : ℕ} (hk : 1 ≤ k) (hm : (m : ℝ) ≤ 2 * k) :
    let y := (k : ℝ) + m / (2 * (k : ℝ))
    √(↑(k ^ 2 + m : ℕ) : ℝ) ≤ y ∧ y ^ 2 ≤ (↑(k ^ 2 + m : ℕ) : ℝ) + 1 := by
  have kp : 0 < (k : ℝ) := by positivity
  let t := (m : ℝ) / (2 * k)
  have tm : t * (2 * k) = m := div_mul_cancel₀ _ (by positivity)
  have t1 : t ≤ 1 := (div_le_one (by positivity)).mpr hm
  have t0 : 0 ≤ t := by unfold t; positivity
  change √_ ≤ (k : ℝ) + t ∧ ((k : ℝ) + t) ^ 2 ≤ _ + 1
  rw [sqrt_le_iff]
  push_cast
  exact ⟨⟨by positivity, by linarith only [tm, sq_nonneg t]⟩,
    by linarith only [tm, mul_self_le_mul_self t0 t1]⟩

private theorem residual {k L y n A B : ℝ} (hk : 1 ≤ k)
    (hl : k ≤ L) (hu : L ≤ k + 1) (hy' : y ≤ k + 1)
    (area : y ^ 2 ≤ n + 1) (cost : A * (k / B) ≤ L ^ 2 - n)
    (large : 2 ≤ A * (k / B)) :
    A / 8 / B ≤ L - y := by
  have le : y ≤ L := by nlinarith only [hk, hl, area, cost, large]
  have sum : L + y ≤ 4 * k := by linarith
  apply le_of_mul_le_mul_right _ (show 0 < 4 * k by linarith)
  rw [show A / 8 / B * (4 * k) = A * (k / B) / 2 by ring]
  linarith only [area, cost, large, mul_le_mul_of_nonneg_left sum (sub_nonneg.mpr le)]

private theorem gap_lower {p η : ℝ} (hp : 0 < p) (small : p < 1)
    (he : 0 < η) (he' : η < 2) (f : ℕ → ℝ) (W : ℝ → ℝ)
    (first : ∃ a > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m →
      a * (k : ℝ) ^ (-p) ≤ f (k ^ 2 + m) - k)
    (area : ∀ n, W (f n) ≤ f n ^ 2 - n)
    (near : ∃ b > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ r : ℝ, 0 ≤ r → r ≤ 1 / 2 →
      b * min (k * r) ((k : ℝ) ^ (1 - p)) ≤ W (k + r))
    (away : ∃ d > (0 : ℝ), ∀ {δ L : ℝ}, 0 < δ → 1 / δ ≤ L → 4000000 ^ 3 ≤ L →
      δ ≤ integerDistance L → d * δ ^ (1 - p) * L ^ (1 - p) ≤ W L) :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ m : ℕ, 1 ≤ m → (m : ℝ) ≤ (2 - η) * k →
      c / (k : ℝ) ^ p ≤ f (k ^ 2 + m) - (k + m / (2 * (k : ℝ))) := by
  obtain ⟨a, ha, tile⟩ := first
  obtain ⟨b, hb, close⟩ := near
  obtain ⟨d, hd, far⟩ := away
  let δ := η / 4
  have dp : 0 < δ := by unfold δ; positivity
  let A := min (b * min a 1) (d * δ ^ (1 - p))
  have ap : 0 < A := by unfold A; positivity
  have grow := (tendsto_rpow_atTop (sub_pos.mpr small)).comp tendsto_natCast_atTop_atTop
  refine ⟨min δ (A / 8), by positivity, ?_⟩
  filter_upwards [eventually_ge_atTop 1, close, grow.eventually_ge_atTop (2 / A),
    tendsto_natCast_atTop_atTop.eventually_ge_atTop (1 / δ),
    tendsto_natCast_atTop_atTop.eventually_ge_atTop ((4000000 : ℝ) ^ 3)]
    with k hk localBound big onset large
  intro m hm upto
  have k1 : 1 ≤ (k : ℝ) := by exact_mod_cast hk
  have kp : 0 < (k : ℝ) := by positivity
  let L := f (k ^ 2 + m)
  let r := L - k
  let y := (k : ℝ) + m / (2 * (k : ℝ))
  have lo : a * (k : ℝ) ^ (-p) ≤ r := tile k m hk hm
  have rp : 0 < r := lt_of_lt_of_le (by positivity) lo
  have kl : (k : ℝ) ≤ L := (sub_pos.mp rp).le
  have upper : y ≤ k + 1 - 2 * δ := by
    have t : (m : ℝ) / (2 * k) ≤ 1 - η / 2 := (div_le_iff₀ (by positivity)).mpr
      (by linarith only [upto])
    unfold y δ
    linarith
  by_cases high : (k : ℝ) + 1 - δ ≤ L
  · apply le_trans (div_le_self (by positivity) (one_le_rpow k1 hp.le))
    exact (min_le_left ..).trans (show δ ≤ L - y by linarith)
  have eq : (k : ℝ) + r = L := add_sub_cancel ..
  have cost : A * (k : ℝ) ^ (1 - p) ≤ W L := by
    rcases le_or_gt r (1 / 2) with half | half
    · rw [← eq]
      apply le_trans _ (localBound r rp.le half)
      apply le_trans (mul_le_mul_of_nonneg_right (min_le_left ..) (by positivity))
      rw [mul_assoc]
      apply mul_le_mul_of_nonneg_left _ hb.le
      refine le_min ?_ (mul_le_of_le_one_left (by positivity) (min_le_right ..))
      rw [show (1 : ℝ) - p = 1 + -p by ring, rpow_add kp, rpow_one, mul_left_comm]
      exact mul_le_mul_of_nonneg_left
        ((mul_le_mul_of_nonneg_right (min_le_left ..) (by positivity)).trans lo) kp.le
    · have dist : δ ≤ integerDistance L := by
        rw [← eq, Chords.integerDistance_add rp.le (by linarith)]
        exact le_min (by unfold δ; linarith) (by linarith)
      apply le_trans _ (far dp (onset.trans kl) (large.trans kl) dist)
      exact mul_le_mul (min_le_right ..) (rpow_le_rpow kp.le kl (by linarith))
        (by positivity) (by positivity)
  have floorCost : 2 ≤ A * (k : ℝ) ^ (1 - p) := (div_le_iff₀' ap).mp big
  rw [rpow_sub kp, rpow_one] at floorCost cost
  apply le_trans (div_le_div_of_nonneg_right (min_le_right ..) (by positivity))
  exact residual k1 kl (by linarith) (by linarith)
    (tangent hk (by nlinarith)).2 (cost.trans (area _)) floorCost

private theorem free_lower {η : ℝ} (he : 0 < η) (he' : η < 2) :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ m : ℕ, 1 ≤ m → (m : ℝ) ≤ (2 - η) * k →
      c / (k : ℝ) ^ (2 / 5 : ℝ) ≤ minimumSide (k ^ 2 + m) - (k + m / (2 * (k : ℝ))) := by
  apply gap_lower (by norm_num) (by norm_num) he he' _ minimumWaste
  · obtain ⟨a, ha, tile⟩ := minimumSide_one_more_two_fifths
    exact ⟨a, ha, fun k m hk hm => (tile k hk).trans
      (sub_le_sub (minimumSide_mono (Nat.add_le_add_left hm (k ^ 2))) le_rfl)⟩
  · intro n
    obtain ⟨hl, ⟨P⟩⟩ := minimumSide_attained n
    simpa [Packing.waste, sq] using minimumWaste_le P hl
  · simpa only [show (1 : ℝ) - 2 / 5 = 3 / 5 by norm_num] using minimumWaste_above_grid
  · obtain ⟨d, hd, far⟩ := minimumWaste_away_from_integers
    rw [show (1 : ℝ) - 2 / 5 = 3 / 5 by norm_num]
    exact ⟨d, hd, fun hp hl _ dist => far hp hl dist⟩

private theorem two_lower {η : ℝ} (he : 0 < η) (he' : η < 2) :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ m : ℕ, 1 ≤ m → (m : ℝ) ≤ (2 - η) * k →
      c / (k : ℝ) ^ (1 / 3 : ℝ) ≤ side 2 (k ^ 2 + m) - (k + m / (2 * (k : ℝ))) := by
  apply gap_lower (by norm_num) (by norm_num) he he' _ (orientationWaste 2)
  · obtain ⟨a, ha, tile⟩ := two_orientation_first_lower
    refine ⟨a, ha, ?_⟩
    intro k m hk hm
    obtain ⟨hl, P, uses⟩ := side_attained (by decide : 1 ≤ 2) (k ^ 2 + m)
    exact tile hk (by omega) P hl uses
  · intro n
    obtain ⟨hl, P, uses⟩ := side_attained (by decide : 1 ≤ 2) n
    simpa [Packing.waste, sq] using orientationWaste_le hl P uses
  · obtain ⟨b, hb, close⟩ := two_orientation_above_bounds
    rw [show (1 : ℝ) - 1 / 3 = 2 / 3 by norm_num]
    refine ⟨b, hb, ?_⟩
    filter_upwards [tendsto_natCast_atTop_atTop.eventually_ge_atTop ((4000000 : ℝ) ^ 3)]
      with k hk
    exact fun _ hr half => (close hk hr half).1
  · obtain ⟨d, hd, far⟩ := two_orientation_two_thirds
    rw [show (1 : ℝ) - 1 / 3 = 2 / 3 by norm_num]
    exact ⟨d, hd, fun hp hl big dist => (far hp hl big dist).1⟩

/-- The same lower constant works throughout the range and for both residuals.
The upper bounds measured from the square root apply also from the tangent y. -/
theorem uniform_gap {η : ℝ} (he : 0 < η) (he' : η < 2) :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ m : ℕ, 1 ≤ m → (m : ℝ) ≤ (2 - η) * k →
      let n := k ^ 2 + m
      let y := (k : ℝ) + m / (2 * (k : ℝ))
      √n ≤ y ∧
      c / (k : ℝ) ^ (2 / 5 : ℝ) ≤ minimumSide n - y ∧ minimumSide n ≤ side 3 n ∧
      side 3 n - √n ≤ 1000 / (k : ℝ) ^ (2 / 5 : ℝ) ∧
      c / (k : ℝ) ^ (1 / 3 : ℝ) ≤ side 2 n - y ∧
      side 2 n - √n ≤ 3 / (k : ℝ) ^ (1 / 3 : ℝ) := by
  obtain ⟨a, ha, free⟩ := free_lower he he'
  obtain ⟨b, hb, two⟩ := two_lower he he'
  refine ⟨min a b, lt_min ha hb, ?_⟩
  filter_upwards [eventually_ge_atTop 1, free, two] with k hk hfree htwo
  intro m hm upto n y
  have kp : 0 < (k : ℝ) := by positivity
  have np : 0 < n := by unfold n; positivity
  have kn : (k : ℝ) ^ 2 ≤ (n : ℝ) := by exact_mod_cast (Nat.le_add_right (k ^ 2) m)
  refine ⟨(tangent hk (by nlinarith)).1, ?_, minimum_le (by decide) n, ?_, ?_, ?_⟩
  · exact (div_le_div_of_nonneg_right (min_le_left ..) (by positivity)).trans (hfree m hm upto)
  · have power : (k : ℝ) ^ (2 / 5 : ℝ) ≤ (n : ℝ) ^ (1 / 5 : ℝ) := by
      apply le_trans _ (rpow_le_rpow (by positivity) kn (by norm_num : (0 : ℝ) ≤ 1 / 5))
      rw [← rpow_natCast_mul kp.le]; norm_num
    apply le_trans _ (div_le_div_of_nonneg_left (by norm_num) (by positivity) power)
    linarith only [Goebel.side_three np]
  · exact (div_le_div_of_nonneg_right (min_le_right ..) (by positivity)).trans (htwo m hm upto)
  · have root : (k : ℝ) ≤ 2 * √n := by
      nlinarith only [kn, sq_sqrt (Nat.cast_nonneg n), sqrt_nonneg (n : ℝ), kp]
    have power := rpow_le_rpow kp.le root (by norm_num : (0 : ℝ) ≤ 1 / 3)
    apply le_trans _ (div_le_div_of_nonneg_left (by norm_num) (by positivity) power)
    linarith only [Goebel.side_two np]

end SquarePacking.WastedSpace
