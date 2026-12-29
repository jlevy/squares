module

public import SquarePacking.Finite.Goebel.Compression
public import SquarePacking.Finite.Goebel.NearIntegers
public import SquarePacking.WastedSpace.Orientations
public import SquarePacking.WastedSpace.Staircase.Short
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Two-orientation upper bounds near the integers

Use a grid or the general two-band bound above an integer. Below an integer
choose the stack height to match the shortfall, even when it is very small.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.WastedSpace

open Staircase

/-- Above k we switch between an upright grid and a pair of tilted bands. -/
theorem two_orientation_above_fits {k : ℕ} {r : ℝ}
    (hk : 1 ≤ k) (hr : 0 ≤ r) (lt : r < 1) :
    ∃ β : ℝ, Fits {0, β} (box (k + r) (k + r))
      (((k : ℝ) + r) ^ 2 - 5 * min (k * r) ((k : ℝ) ^ (2 / 3 : ℝ))) :=
  Goebel.Bands.above_grid_fits hk hr lt

/-- Above k we can switch to the grid when r is small. -/
theorem two_orientation_above_upper {k : ℕ} {r : ℝ}
    (hk : 1 ≤ k) (hr : 0 ≤ r) (lt : r < 1) :
    orientationWaste 2 (k + r) ≤ 5 * min (k * r) ((k : ℝ) ^ (2 / 3 : ℝ)) := by
  classical
  obtain ⟨β,fit⟩ := two_orientation_above_fits hk hr lt
  have kp : 1 ≤ (k : ℝ) := by exact_mod_cast hk
  apply restricted_of_fits (by linarith) {0, β}
  · exact (Finset.card_insert_le ..).trans (by simp)
  · simpa using fit

/-- The same coefficient works for every nonnegative real side. -/
theorem two_orientation_all_sides {L : ℝ} (hL : 0 ≤ L) :
    orientationWaste 2 L ≤ 5 * L ^ (2 / 3 : ℝ) := by
  rcases lt_or_ge L 1 with small | large
  · have h : L ≤ L ^ (2 / 3 : ℝ) := by
      rcases hL.eq_or_lt with zero | pos
      · rw [← zero, Real.zero_rpow (by norm_num : (2 / 3 : ℝ) ≠ 0)]
      simpa using Real.rpow_le_rpow_of_exponent_ge pos small.le
        (by norm_num : (2 / 3 : ℝ) ≤ 1)
    unfold orientationWaste
    nlinarith [Nat.cast_nonneg (α := ℝ) (orientationPackingNumber 2 L)]
  let k := ⌊L⌋₊
  have hk : 1 ≤ k := Nat.le_floor (by simpa using large)
  have left : (k : ℝ) ≤ L := Nat.floor_le hL
  have right : L - k < 1 := by linarith [show L < (k : ℝ) + 1 from Nat.lt_floor_add_one _]
  have h := two_orientation_above_upper hk (sub_nonneg.mpr left) right
  rw [add_sub_cancel] at h
  exact h.trans (mul_le_mul_of_nonneg_left ((min_le_right ..).trans
    (Real.rpow_le_rpow (Nat.cast_nonneg _) left (by norm_num))) (by norm_num))

/-- Below k the short stacks use just one nonzero angle. -/
theorem two_orientation_below_fits {k : ℕ} {r : ℝ}
    (hk : 1 ≤ k) (hr : 0 < r) (half : r ≤ 1 / 2) :
    ∃ β : ℝ, Fits {0, β} (box (k - r) (k - r))
      (((k : ℝ) - r) ^ 2 - 9 * max (Real.sqrt k) (((k : ℝ) ^ 2 * r) ^ (1 / 3 : ℝ))) :=
  Goebel.Bands.below_grid_fits hk hr half

/-- Uniform in the shortfall r, down to arbitrarily small positive r. -/
theorem two_orientation_below_upper {k : ℕ} {r : ℝ}
    (hk : 1 ≤ k) (hr : 0 < r) (half : r ≤ 1 / 2) :
    orientationWaste 2 (k - r) ≤
      9 * max (Real.sqrt k) (((k : ℝ) ^ 2 * r) ^ (1 / 3 : ℝ)) := by
  classical
  obtain ⟨β,fit⟩ := two_orientation_below_fits hk hr half
  have kp : 1 ≤ (k : ℝ) := by exact_mod_cast hk
  apply restricted_of_fits (by linarith) {0, β}
  · exact (Finset.card_insert_le ..).trans (by simp)
  · simpa using fit

/-- Strict compression with the upright direction and a single additional tilt. -/
theorem two_orientation_compression_witness {k : ℕ} (hk : 1 ≤ k) :
    ∃ (L β : ℝ) (n : ℕ) (P : Packing (Fin n) L L), 0 ≤ L ∧ L < k ∧
      (k : ℝ) ^ 2 - n ≤ 4 * Real.sqrt (2 * k) + 2 ∧ ∀ i, (P.tile i).angle ∈ ({0, β} : Set ℝ) :=
  Goebel.Bands.compression_witness hk

/-- The bound for the maximum number of tiles in the smaller square. -/
theorem two_orientation_compression {k : ℕ} (hk : 1 ≤ k) :
    ∃ L : ℝ, 0 ≤ L ∧ L < k ∧
      (k : ℝ) ^ 2 - orientationPackingNumber 2 L ≤ 4 * Real.sqrt (2 * k) + 2 := by
  classical
  obtain ⟨L,β,n,P,hl,lt,loss,angle⟩ := two_orientation_compression_witness hk
  have hp : P.UsesAtMost 2 := by
    refine ⟨{orientation 0,orientation β},(Finset.card_insert_le ..).trans (by simp),?_⟩
    intro i
    rcases (show (P.tile i).angle = 0 ∨ (P.tile i).angle = β by simpa using angle i) with h|h
      <;> simp [h]
  have z := orientationWaste_le hl P hp
  rw [orientationWaste,Packing.waste,Fintype.card_fin] at z
  exact ⟨L,hl,lt,by linarith⟩

/-- For a prescribed number of deletions the grid handles small m. For
larger m choose the side so that its area covers the count and the band cost. -/
theorem two_orientation_deletions_upper {k m : ℕ}
    (hk : 1 ≤ k) (hm : m ≤ k) :
    ∃ L : ℝ, 0 ≤ L ∧ L ≤ k ∧
      L ^ 2 - ((k ^ 2 - m : ℕ) : ℝ) ≤
        min (m : ℝ) (9 * max (Real.sqrt k) (((k : ℝ) * m) ^ (1 / 3 : ℝ))) ∧
      ∃ P : Packing (Fin (k ^ 2 - m)) L L, P.UsesAtMost 2 := by
  have kp : 1 ≤ (k : ℝ) := by exact_mod_cast hk
  have mk : (m : ℝ) ≤ k := by exact_mod_cast hm
  have count : m ≤ k ^ 2 := hm.trans (Nat.le_pow (by decide : 0 < 2))
  have cast : ((k ^ 2 - m : ℕ) : ℝ) = (k : ℝ) ^ 2 - m := by
    rw [Nat.cast_sub count, Nat.cast_pow]
  let u := max (Real.sqrt k) (((k : ℝ) * m) ^ (1 / 3 : ℝ))
  by_cases small : (m : ℝ) ≤ 9 * u
  · refine ⟨k, by positivity, le_rfl, ?_, packing_of_le_orientationPackingNumber
      ((Nat.sub_le _ _).trans (grid_le_orientationPackingNumber (by decide) le_rfl))⟩
    rw [cast, min_eq_left small]
    linarith
  have one : 1 ≤ u := le_trans (by simpa using Real.sqrt_le_sqrt kp) (le_max_left ..)
  let L := Real.sqrt ((k : ℝ) ^ 2 - m + 9 * u)
  have lp : 0 ≤ L := Real.sqrt_nonneg _
  have area : L ^ 2 = (k : ℝ) ^ 2 - m + 9 * u := Real.sq_sqrt (by nlinarith)
  have lt : L < k := by nlinarith
  have half : (k : ℝ) - L ≤ 1 / 2 := by nlinarith
  have bound : (k : ℝ) ^ 2 * (k - L) ≤ k * m := by
    have h : (k : ℝ) * (k - L) ≤ m := by nlinarith [mul_le_mul_of_nonneg_right lt.le lp]
    linarith only [mul_le_mul_of_nonneg_left h (Nat.cast_nonneg k)]
  have le : max (Real.sqrt k) (((k : ℝ) ^ 2 * (k - L)) ^ (1 / 3 : ℝ)) ≤ u :=
    max_le_max le_rfl (Real.rpow_le_rpow (mul_nonneg (sq_nonneg _) (sub_nonneg.mpr lt.le))
      bound (by norm_num))
  have loss := (two_orientation_below_upper hk (sub_pos.mpr lt) half).trans
    (mul_le_mul_of_nonneg_left le (by norm_num))
  rw [sub_sub_cancel, orientationWaste] at loss
  refine ⟨L, lp, lt.le, ?_, packing_of_le_orientationPackingNumber ?_⟩
  · rw [cast, min_eq_right (le_of_not_ge small)]
    linarith
  · apply (Nat.cast_le (α := ℝ)).mp
    rw [cast]
    linarith

end SquarePacking.WastedSpace
