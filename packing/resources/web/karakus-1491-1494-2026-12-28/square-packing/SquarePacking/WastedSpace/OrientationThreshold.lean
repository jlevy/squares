module

public import SquarePacking.WastedSpace.OrientationThreshold.Cap
public import SquarePacking.WastedSpace.Orientations
public import SquarePacking.WastedSpace.GridThreshold
import Mathlib.Tactic.Linarith

/-! # Adding squares with a prescribed orientation budget

For one or two orientations, the first tile needs a separate lower
bound. For three orientations the unrestricted obstruction is sharp.
The upper bounds produce packings of exactly k²+m tiles.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.WastedSpace

/-- The sharp lower bound for the first k extra tiles with two orientations. -/
theorem two_orientation_extra_lower :
    ∃ c > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      ∀ {L : ℝ} (P : Packing (Fin (k ^ 2 + m)) L L), 0 ≤ L → P.UsesAtMost 2 →
        c * ((k : ℝ) ^ (-(1 / 3) : ℝ) + m / (k : ℝ)) ≤ L - k := by
  obtain ⟨a,ha,first⟩ := two_orientation_first_lower
  let c := min a (1 / 3)
  have hc : 0 < c := lt_min ha (by norm_num)
  refine ⟨c / 2,half_pos hc,?_⟩
  intro k m hk hm hmk L P hL h
  have kp : 0 < (k:ℝ) := by exact_mod_cast hk
  have x := first hk (by omega : k ^ 2 < k ^ 2 + m) P hL h
  have u := (mul_le_mul_of_nonneg_right (show c ≤ a from min_le_left ..)
    (Real.rpow_nonneg kp.le _)).trans x
  have v : (m:ℝ) / k ≤ 3 * (L - k) := by
    rw [div_le_iff₀ kp]
    rcases le_total L (2*k) with small|big
    · have area := P.card_le_area hL hL
      rw [Fintype.card_fin,Nat.cast_add,Nat.cast_pow] at area
      have le : (k:ℝ) ≤ L := by linarith [show 0 ≤ a * (k:ℝ) ^ (-(1/3):ℝ) by positivity]
      linarith only [area,mul_nonneg (sub_nonneg.mpr small) (sub_nonneg.mpr le)]
    have one : (1:ℝ) ≤ k := by exact_mod_cast hk
    linarith only [mul_le_mul_of_nonneg_right big kp.le,
      mul_le_mul_of_nonneg_right one kp.le,show (m:ℝ) ≤ k by exact_mod_cast hmk,kp]
  linarith only [u,v,mul_le_mul_of_nonneg_right (show c ≤ 1/3 from min_le_right ..)
    (show 0 ≤ (m:ℝ) / k by positivity)]

private theorem plateau {j k : ℕ} {r : ℝ} (hj : 1 ≤ j) (hr : 0 ≤ r)
    (obstruction : ∀ {n : ℕ}, k ^ 2 < n →
      ∀ P : Packing (Fin n) (k+r) (k+r), P.UsesAtMost j → False) :
    orientationPackingNumber j (k+r) = k ^ 2 ∧ orientationWaste j (k+r) = 2*k*r + r^2 := by
  have count : orientationPackingNumber j (k+r) = k ^ 2 := by
    refine le_antisymm ?_ (grid_le_orientationPackingNumber hj (le_add_of_nonneg_right hr))
    by_contra! gt
    obtain ⟨P,h⟩ := orientationPackingNumber_attained j (k+r)
    exact obstruction gt P h
  refine ⟨count,?_⟩
  rw [orientationWaste,count,Nat.cast_pow]
  ring

theorem one_orientation_grid_plateau :
    ∃ c > (0 : ℝ), ∀ (k : ℕ) (r : ℝ), 1 ≤ k → 0 ≤ r → r < c →
      orientationPackingNumber 1 (k + r) = k ^ 2 ∧
      orientationWaste 1 (k + r) = 2 * k * r + r ^ 2 := by
  obtain ⟨c,hc,lower⟩ := one_orientation_extra_lower
  refine ⟨c,hc,fun k r hk hr h => plateau le_rfl hr ?_⟩
  intro n hn P uses
  linarith only [h,lower hk hn P (by positivity) uses]

theorem two_orientation_grid_plateau :
    ∃ c > (0 : ℝ), ∀ (k : ℕ) (r : ℝ), 1 ≤ k → 0 ≤ r →
      r < c * (k : ℝ) ^ (-(1 / 3) : ℝ) →
      orientationPackingNumber 2 (k + r) = k ^ 2 ∧
      orientationWaste 2 (k + r) = 2 * k * r + r ^ 2 := by
  obtain ⟨c,hc,lower⟩ := two_orientation_first_lower
  refine ⟨c,hc,fun k r hk hr h => plateau (by decide) hr ?_⟩
  intro n hn P uses
  linarith only [h,lower hk hn P (by positivity) uses]

private theorem extra_side {x₀ B a : ℝ} (hB : 0 ≤ B) (ha : 0 ≤ 1 - a) :
    ∃ C > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      ∃ L ≥ (k : ℝ), L - k ≤ C * ((k : ℝ) ^ (-a) + m / (k : ℝ)) ∧
        (((k+1 : ℕ) : ℝ) ≤ L ∨
          x₀ ≤ L ∧ ((k ^ 2 + m : ℕ) : ℝ) ≤ L ^ 2 - B * L ^ (1 - a)) := by
  let C := max 1 (max x₀ (B * 2 ^ (1 - a)))
  have hC : 1 ≤ C := le_max_left ..
  refine ⟨C,zero_lt_one.trans_le hC,?_⟩
  intro k m hk hm _
  have kp : 0 < (k : ℝ) := by exact_mod_cast hk
  have ml : (1 : ℝ) ≤ m := by exact_mod_cast hm
  let d := C * ((k : ℝ) ^ (-a) + m / (k : ℝ))
  let L := (k : ℝ) + d
  have dp : 0 ≤ d := mul_nonneg (zero_le_one.trans hC) (by positivity)
  have le : (k : ℝ) ≤ L := le_add_of_nonneg_right dp
  refine ⟨L,le,by unfold L d; linarith,?_⟩
  by_cases big : 1 ≤ d
  · left; rw [Nat.cast_succ]; unfold L; linarith
  have pow : (k : ℝ) * (k : ℝ) ^ (-a) = (k : ℝ) ^ (1 - a) := by
    rw [sub_eq_add_neg, Real.rpow_add kp, Real.rpow_one]
  have cost : k * d = C * ((k : ℝ) ^ (1 - a) + m) := by
    unfold d
    rw [mul_left_comm, mul_add, pow, mul_div_cancel₀ _ kp.ne']
  have hCx : C ≤ (k : ℝ) := by
    have pos : 1 ≤ (k : ℝ) ^ (1 - a) + m := by linarith [Real.rpow_nonneg kp.le (1-a)]
    linarith only [cost, mul_le_mul_of_nonneg_left pos (zero_le_one.trans hC),
      mul_le_mul_of_nonneg_left (le_of_not_ge big) kp.le]
  have xl : x₀ ≤ L := ((le_max_left ..).trans (le_max_right ..) : x₀ ≤ C).trans (hCx.trans le)
  have hl : L ≤ 2 * (k : ℝ) := by unfold L; linarith
  have hu := Real.rpow_le_rpow (kp.le.trans le) hl ha
  rw [Real.mul_rpow (by norm_num) kp.le] at hu
  have hw : B * L ^ (1 - a) ≤ C * (k : ℝ) ^ (1 - a) := calc
    _ ≤ B * (2 ^ (1 - a) * (k : ℝ) ^ (1-a)) := mul_le_mul_of_nonneg_left hu hB
    _ ≤ _ := by rw [← mul_assoc]; gcongr; exact (le_max_right ..).trans (le_max_right ..)
  refine Or.inr ⟨xl,?_⟩
  have e : L ^ 2 = (k : ℝ) ^ 2 + 2 * k * d + d ^ 2 := by unfold L; ring
  push_cast
  linarith only [hw, e, cost, sq_nonneg d, mul_nonneg kp.le dp,
    mul_le_mul_of_nonneg_right hC (Nat.cast_nonneg m)]

open Staircase in
/-- A single freely chosen tilt together with the upright grid suffices. -/
theorem two_orientation_extra_upright :
    ∃ C > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      ∃ L ≥ (k : ℝ), L - k ≤ C * ((k : ℝ) ^ (-(1 / 3) : ℝ) + m / (k : ℝ)) ∧
        ∃ (β : ℝ) (P : Packing (Fin (k ^ 2 + m)) L L),
          ∀ i, (P.tile i).angle = 0 ∨ (P.tile i).angle = β := by
  obtain ⟨C,hC,side⟩ := extra_side (x₀ := 4000000 ^ 3) (B := 36) (a := 1 / 3)
    (by norm_num) (by norm_num)
  refine ⟨C,hC,?_⟩
  intro k m hk hm hmk
  obtain ⟨L,le,inc,alt⟩ := side k m hk hm hmk
  refine ⟨L,le,inc,?_⟩
  have fit : ∃ β : ℝ, Fits {0,β} (box L L) ((k ^ 2 + m : ℕ) : ℝ) := by
    rcases alt with size | ⟨big,enough⟩
    · refine ⟨0,(Fits.grid (by simp) (k+1) (k+1)).mono ?_ ?_⟩
      · intro z hz
        exact ⟨hz.1,hz.2.1.trans_le size,hz.2.2.1,hz.2.2.2.trans_le size⟩
      exact_mod_cast (show k ^ 2 + m ≤ (k+1)*(k+1) by nlinarith)
    obtain ⟨β,fit⟩ := two_orientation_fits big
    rw [show (1 : ℝ) - 1 / 3 = 2 / 3 by norm_num] at enough
    exact ⟨β,fit.lower enough⟩
  obtain ⟨β, h⟩ := fit
  exact ⟨β, h.toPackingExact⟩

/-- Uniform upper side increment with the grid and a second orientation. -/
theorem two_orientation_extra_upper :
    ∃ C > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      ∃ L ≥ (k : ℝ), L - k ≤ C * ((k : ℝ) ^ (-(1 / 3) : ℝ) + m / (k : ℝ)) ∧
        ∃ P : Packing (Fin (k ^ 2 + m)) L L, P.UsesAtMost 2 := by
  classical
  obtain ⟨C,hC,pack⟩ := two_orientation_extra_upright
  refine ⟨C,hC,?_⟩
  intro k m hk hm hmk
  obtain ⟨L,le,inc,β,P,ang⟩ := pack k m hk hm hmk
  refine ⟨L,le,inc,P,{orientation 0,orientation β},(Finset.card_insert_le ..).trans
    (by simp),fun i => ?_⟩
  rcases ang i with e|e <;> simp [e]

/-- The sharp unrestricted order is attainable with at most three orientations. -/
theorem three_orientation_extra_upper :
    ∃ C > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      ∃ L ≥ (k : ℝ), L - k ≤ C * ((k : ℝ) ^ (-(2 / 5) : ℝ) + m / (k : ℝ)) ∧
        ∃ P : Packing (Fin (k ^ 2 + m)) L L, P.UsesAtMost 3 := by
  obtain ⟨C,hC,side⟩ := extra_side (x₀ := 2000 ^ 5) (B := 1800) (a := 2 / 5)
    (by norm_num) (by norm_num)
  refine ⟨C,hC,?_⟩
  intro k m hk hm hmk
  obtain ⟨L,le,inc,alt⟩ := side k m hk hm hmk
  refine ⟨L,le,inc,packing_of_le_orientationPackingNumber ?_⟩
  rcases alt with size | ⟨big,enough⟩
  · exact le_trans (by nlinarith : k ^ 2 + m ≤ (k+1) ^ 2)
      (grid_le_orientationPackingNumber (by decide) size)
  rw [show (1 : ℝ) - 2 / 5 = 3 / 5 by norm_num] at enough
  have upper := three_orientation_upper big
  unfold orientationWaste at upper
  exact_mod_cast (show ((k ^ 2 + m : ℕ) : ℝ) ≤ orientationPackingNumber 3 L by
    linarith only [enough,upper])

/-- The matching upper bound with no numerical or construction assumptions. -/
theorem minimumSide_extra_upper :
    ∃ C > (0 : ℝ), ∀ k m : ℕ, 1 ≤ k → 1 ≤ m → m ≤ k →
      minimumSide (k ^ 2 + m) - k ≤ C * ((k : ℝ) ^ (-(2 / 5) : ℝ) + m / (k : ℝ)) :=
  minimumSide_extra_upper_of_waste (x₀ := 2000 ^ 5) (B := 1800) (by norm_num)
    (fun _ h => minimumWaste_three_fifths_upper h)

end SquarePacking.WastedSpace
