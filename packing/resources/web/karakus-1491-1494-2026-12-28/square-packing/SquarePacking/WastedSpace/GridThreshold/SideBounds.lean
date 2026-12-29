module

public import SquarePacking.WastedSpace.AboveInteger
import Mathlib.Tactic.GCongr
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # From waste to side increments above a grid

`GridWasteObstruction` is the input for the lower bound and the interval of
grid optimality. Comparing the required waste with the extra area gives the
scale k^(-2/5). Counting tiles also forces an increment of order at least m/k.

For the reverse direction, `minimumSide_extra_upper_of_waste` takes only an
eventual upper bound on waste. The next integer grid covers small sides.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.WastedSpace

/-- The waste estimate, stated for each packing beating its grid. -/
def GridWasteObstruction (η c : ℝ) : Prop :=
  ∀ (k n : ℕ) (ε : ℝ), k ^ 2 < n → 0 < ε → ε < η →
    ∀ P : Packing (Fin n) (k + ε) (k + ε), c ≤ ε ^ (3 / 2 : ℝ) * P.waste

/-- An optimal packing either has the grid count or incurs the waste obstruction. -/
theorem minimumWaste_above_grid_of_obstruction {η c ε : ℝ} (h : GridWasteObstruction η c)
    (k : ℕ) (hε : 0 < ε) (hη : ε < η) :
    min (2 * k * ε + ε ^ 2) (c / ε ^ (3 / 2 : ℝ)) ≤ minimumWaste (k + ε) := by
  let x := (k : ℝ) + ε
  obtain ⟨P⟩ := packingNumber_attained x x
  by_cases hn : k ^ 2 < packingNumber x x
  · apply (min_le_right ..).trans
    apply (div_le_iff₀ (Real.rpow_pos_of_pos hε _)).mpr
    simpa [Packing.waste, minimumWaste, x, mul_comm] using h k _ ε hn hε hη P
  · apply (min_le_left ..).trans
    have hle : (packingNumber x x : ℝ) ≤ (k : ℝ) ^ 2 := by exact_mod_cast le_of_not_gt hn
    change _ ≤ x * x - packingNumber x x
    dsimp [x] at *
    linarith only [hle, show ((k : ℝ) + ε) * (k + ε) = k ^ 2 + 2 * k * ε + ε ^ 2 by ring]

private theorem gridPower_mul (k : ℕ) (hk : 0 < (k : ℝ)) :
    (k : ℝ) * (k : ℝ) ^ (-(2 / 5) : ℝ) = (k : ℝ) ^ (3 / 5 : ℝ) := by
  simpa only [Real.rpow_one, show (1 + -(2 / 5) : ℝ) = 3 / 5 by norm_num] using
    (Real.rpow_add hk 1 (-(2 / 5) : ℝ)).symm

/-- For at least `k^(3/5)` additions the two-fifths lower scale
follows from area and the next integer grid. -/
theorem minimumSide_extra_two_fifths_of_many {k m : ℕ} (hk : 1 ≤ k) (hm : m ≤ k)
    (hmany : (k : ℝ) ^ (3 / 5 : ℝ) ≤ m) :
    ((k : ℝ) ^ (-(2 / 5) : ℝ) + m / (k : ℝ)) / 6 ≤ minimumSide (k ^ 2 + m) - k := by
  have hkpos : 0 < (k : ℝ) := by exact_mod_cast (show 0 < k by omega)
  have hp : (k : ℝ) ^ (-(2 / 5) : ℝ) ≤ m / (k : ℝ) := by
    rw [le_div_iff₀ hkpos, mul_comm, gridPower_mul k hkpos]
    exact hmany
  have ha : (m : ℝ) / k ≤ 3 * (minimumSide (k ^ 2 + m) - k) := by
    rw [div_le_iff₀ hkpos]
    exact (extra_count_le_side_increment hk hm).trans_eq (by ring)
  linarith

/-- The small-side obstruction implies the sharp lower scale for all the first
`k` extra tiles, including the first. -/
theorem minimumSide_extra_lower_of_obstruction {η c : ℝ} (hη : 0 < η) (hc : 0 < c)
    (h : GridWasteObstruction η c) :
    ∃ a > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      a * ((k : ℝ) ^ (-(2 / 5) : ℝ) + m / (k : ℝ)) ≤ minimumSide (k ^ 2 + m) - k := by
  let a := min (1 / 3 : ℝ) (min (min η 1) ((c / 2) ^ (2 / 5 : ℝ)))
  have ha : 0 < a := lt_min (by norm_num) (lt_min (lt_min hη zero_lt_one) (by positivity))
  refine ⟨a / 2, half_pos ha, fun k m hk hm hmk => ?_⟩
  let s := minimumSide (k ^ 2 + m)
  let ε := s - k
  have hk₁ : (1 : ℝ) ≤ k := by exact_mod_cast hk
  have hk₀ := zero_lt_one.trans_le hk₁
  have hm₁ : (1 : ℝ) ≤ m := by exact_mod_cast hm
  have hcount : (m : ℝ) ≤ 3 * k * ε := extra_count_le_side_increment hk hmk
  have hε : 0 < ε := by
    by_contra! hnonpos
    linarith [mul_nonpos_of_nonneg_of_nonpos (show 0 ≤ 3 * (k : ℝ) by positivity) hnonpos]
  have hfrac : a * (m / (k : ℝ)) ≤ ε := by
    have ham : a ≤ 1 / 3 := min_le_left ..
    calc
      _ ≤ 1 / 3 * (m / (k : ℝ)) := mul_le_mul_of_nonneg_right ham (by positivity)
      _ ≤ ε := by
        rw [← mul_div_assoc, div_le_iff₀ hk₀]
        linarith only [hcount, mul_comm (k : ℝ) ε, mul_assoc (3 : ℝ) k ε]
  have hpow : a * (k : ℝ) ^ (-(2 / 5) : ℝ) ≤ ε := by
    have hsmall : a ≤ min η 1 := (min_le_right ..).trans (min_le_left ..)
    by_cases he : ε < min η 1
    · have hside : (k : ℝ) + ε = s := by dsimp [ε]; ring
      have hP : Nonempty (Packing (Fin (k ^ 2 + m)) (k + ε) (k + ε)) :=
        hside ▸ (minimumSide_attained (k ^ 2 + m)).2
      obtain ⟨Q⟩ := hP
      have hw := h k _ ε (by omega) hε (he.trans_le (min_le_left ..)) Q
      have hwaste : Q.waste ≤ 2 * k * ε := by
        simp only [Packing.waste, Fintype.card_fin, Nat.cast_add, Nat.cast_pow]
        have he₁ := he.trans_le (min_le_right ..)
        nlinarith [mul_nonneg hε.le (sub_nonneg.mpr he₁.le)]
      have hprod : c / 2 ≤ (k : ℝ) * ε ^ (5 / 2 : ℝ) := by
        rw [show (5 / 2 : ℝ) = 3 / 2 + 1 by norm_num, Real.rpow_add hε, Real.rpow_one]
        nlinarith only [hw, mul_le_mul_of_nonneg_left hwaste (Real.rpow_nonneg hε.le (3 / 2 : ℝ))]
      have hroot := Real.rpow_le_rpow (by positivity) hprod (by norm_num : (0 : ℝ) ≤ 2 / 5)
      rw [Real.mul_rpow hk₀.le (by positivity), ← Real.rpow_mul hε.le,
        show (5 / 2 : ℝ) * (2 / 5) = 1 by norm_num, Real.rpow_one] at hroot
      have ha' : a ≤ (c / 2) ^ (2 / 5 : ℝ) := (min_le_right ..).trans (min_le_right ..)
      rw [Real.rpow_neg hk₀.le, ← div_eq_mul_inv, div_le_iff₀ (Real.rpow_pos_of_pos hk₀ _),
        mul_comm ε]
      exact ha'.trans hroot
    · have hkpow := Real.rpow_le_one_of_one_le_of_nonpos hk₁ (by norm_num : (-(2 / 5) : ℝ) ≤ 0)
      exact (mul_le_of_le_one_right ha.le hkpow).trans (hsmall.trans (le_of_not_gt he))
  change _ ≤ ε
  linarith only [hpow, hfrac]

/-- Below the first-tile threshold the count and the waste agree exactly
with the integer grid, including the left endpoint. -/
theorem grid_plateau_of_obstruction {η c : ℝ} (hη : 0 < η) (hc : 0 < c)
    (h : GridWasteObstruction η c) :
    ∃ a > (0 : ℝ), ∀ (k : ℕ) (t : ℝ), 1 ≤ k → 0 ≤ t → t < a * (k : ℝ) ^ (-(2 / 5) : ℝ) →
      packingNumber (k + t) (k + t) = k ^ 2 ∧ minimumWaste (k + t) = 2 * k * t + t ^ 2 := by
  obtain ⟨a, ha, lower⟩ := minimumSide_extra_lower_of_obstruction hη hc h
  refine ⟨a, ha, fun k t hk ht hsmall => ?_⟩
  let x := (k : ℝ) + t
  have hx : 0 ≤ x := add_nonneg (Nat.cast_nonneg k) ht
  have hkx : (k : ℝ) ≤ x := le_add_of_nonneg_right ht
  have hcount : packingNumber x x = k ^ 2 := by
    apply le_antisymm
    · by_contra! hmore
      have hside : minimumSide (k ^ 2 + 1) ≤ x := minimumSide_le_iff.mpr
        ⟨hx, (nonempty_packing_iff hx hx).mpr hmore⟩
      have hfirst := lower k 1 hk le_rfl hk
      dsimp [x] at hside
      push_cast at hfirst
      nlinarith only [hfirst, hsmall, hside, mul_nonneg ha.le (by positivity : 0 ≤ 1 / (k : ℝ))]
    · simpa [sq] using packingNumber_mono hx hx hkx hkx
  refine ⟨hcount, ?_⟩
  change x * x - packingNumber x x = _
  rw [hcount]
  push_cast
  dsimp only [x]
  ring

/-- Inverting the Bui–McClenagan upper estimate. An eventual bound suffices
because the next integer grid handles every small side. -/
theorem minimumSide_extra_upper_of_waste {x₀ B : ℝ} (hB : 0 ≤ B)
    (upper : ∀ x : ℝ, x₀ ≤ x → minimumWaste x ≤ B * x ^ (3 / 5 : ℝ)) :
    ∃ C > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      minimumSide (k ^ 2 + m) - k ≤ C * ((k : ℝ) ^ (-(2 / 5) : ℝ) + m / (k : ℝ)) := by
  let C := max 1 (max x₀ (B * (2 : ℝ) ^ (3 / 5 : ℝ)))
  have hC : 1 ≤ C := le_max_left ..
  refine ⟨C, zero_lt_one.trans_le hC, fun k m hk hm hmk => ?_⟩
  have hk₁ : (1 : ℝ) ≤ k := by exact_mod_cast hk
  have hk₀ := zero_lt_one.trans_le hk₁
  have hm₁ : (1 : ℝ) ≤ m := by exact_mod_cast hm
  let δ := C * ((k : ℝ) ^ (-(2 / 5) : ℝ) + m / (k : ℝ))
  let x := (k : ℝ) + δ
  have hδ : 0 ≤ δ := mul_nonneg (zero_le_one.trans hC) (by positivity)
  by_cases hlarge : 1 ≤ δ
  · linarith only [minimumSide_extra_le_one hmk, hlarge]
  have hδsmall : δ < 1 := lt_of_not_ge hlarge
  have hscaled : (k : ℝ) * δ = C * ((k : ℝ) ^ (3 / 5 : ℝ) + m) := by
    dsimp [δ]
    rw [mul_left_comm, mul_add, gridPower_mul k hk₀, mul_div_cancel₀ _ hk₀.ne']
  have hCx : C ≤ (k : ℝ) := by
    have h₁ : 1 ≤ (k : ℝ) ^ (3 / 5 : ℝ) + m := by linarith [Real.rpow_nonneg hk₀.le (3 / 5 : ℝ)]
    have := mul_le_mul_of_nonneg_left h₁ (zero_le_one.trans hC)
    nlinarith only [this, hscaled, mul_le_mul_of_nonneg_left hδsmall.le hk₀.le]
  have hx₀ : x₀ ≤ x := ((le_max_left ..).trans (le_max_right ..) : x₀ ≤ C) |>.trans
    (hCx.trans (le_add_of_nonneg_right hδ))
  have hxpos : 0 ≤ x := add_nonneg hk₀.le hδ
  have hxdouble : x ≤ 2 * k := by dsimp [x]; linarith
  have hp := Real.rpow_le_rpow hxpos hxdouble (by norm_num : (0 : ℝ) ≤ 3 / 5)
  rw [Real.mul_rpow (by norm_num) hk₀.le] at hp
  have hcost : minimumWaste x ≤ C * (k : ℝ) ^ (3 / 5 : ℝ) := calc
    _ ≤ B * x ^ (3 / 5 : ℝ) := upper x hx₀
    _ ≤ B * ((2 : ℝ) ^ (3 / 5 : ℝ) * (k : ℝ) ^ (3 / 5 : ℝ)) := mul_le_mul_of_nonneg_left hp hB
    _ ≤ _ := by rw [← mul_assoc]; gcongr; exact (le_max_right ..).trans (le_max_right ..)
  have hnum : k ^ 2 + m ≤ packingNumber x x := by
    have hmC := mul_le_mul_of_nonneg_right hC (show 0 ≤ (m : ℝ) by positivity)
    change x * x - packingNumber x x ≤ _ at hcost
    dsimp only [x] at hcost
    have hxcount : (k : ℝ) ^ 2 + m ≤ (packingNumber x x : ℝ) := by
      nlinarith only [hcost, hscaled, hmC, sq_nonneg δ, mul_nonneg hk₀.le hδ]
    exact_mod_cast hxcount
  have hside := minimumSide_le_iff.mpr ⟨hxpos, (nonempty_packing_iff hxpos hxpos).mpr hnum⟩
  change _ ≤ δ
  linarith only [hside, show x = (k : ℝ) + δ from rfl]

end SquarePacking.WastedSpace
