module

public import SquarePacking.WastedSpace.NonintegerOptima.Comparison
public import SquarePacking.WastedSpace.NonintegerOptima.Sides
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # When two orientations can attain the unrestricted optimum -/

@[expose] public section
noncomputable section

open Filter

namespace SquarePacking.WastedSpace.NonintegerOptima

open CompressionAngles

theorem large_ceiling {f : ℕ → ℝ} (h : ∀ n, minimumSide n ≤ f n) :
    Tendsto (fun n => ⌈f n⌉₊) atTop atTop := by
  apply tendsto_atTop.2
  intro m
  filter_upwards [large_side m] with n le
  exact (Nat.cast_le (α := ℝ)).mp (le.trans ((h n).trans (Nat.le_ceil _)))

theorem gap_data {L : ℝ} {k n : ℕ} (hk : 2 ≤ (k : ℝ)) (hkL : k = ⌈L⌉₊)
    (hl : 0 ≤ L) (nonint : ¬∃ m : ℕ, L = m)
    (minimal : ∀ m : ℕ, n ≤ m ^ 2 → L ≤ m) :
    0 < k - L ∧ k - L < 1 ∧ (k - 1) ^ 2 < n := by
  have right : L < k := lt_of_le_of_ne (by rw [hkL]; exact Nat.le_ceil L)
    (fun e => nonint ⟨k, e⟩)
  have left : k - (1 : ℝ) < L := by
    have h : (k : ℝ) < L + 1 := by rw [hkL]; exact Nat.ceil_lt_add_one hl
    linarith
  refine ⟨by linarith, by linarith, ?_⟩
  by_contra! few
  exact (not_lt.mpr (minimal (k - 1) few)) (by rw [prev hk]; exact left)

theorem for_minimum {n : ℕ} (hk : 2 ≤ (⌈minimumSide n⌉₊ : ℝ))
    (nonint : ¬∃ m : ℕ, minimumSide n = m) :
    let k := ⌈minimumSide n⌉₊
    0 < k - minimumSide n ∧ k - minimumSide n < 1 ∧ (k - 1) ^ 2 < n := by
  exact gap_data hk rfl (minimumSide_attained n).1 nonint
    (fun m h => (minimumSide_mono h).trans_eq (minimumSide_sq m))

/-- The minimum side can be attained by two orientations precisely at
integer optima, once the number of tiles is large. -/
theorem exact_optimum :
    ∀ᶠ n : ℕ in atTop, side 2 n = minimumSide n ↔ ∃ k : ℕ, minimumSide n = k := by
  obtain ⟨c, hc, gain⟩ := improvement
  have tend := large_ceiling (f := minimumSide) (fun _ => le_rfl)
  filter_upwards [tend.eventually gain, tend.eventually (eventually_ge_atTop 2)] with n law hk
  let k := ⌈minimumSide n⌉₊
  have big : 2 ≤ (k : ℝ) := by exact_mod_cast hk
  constructor
  · intro eq
    by_contra nonint
    obtain ⟨hr, lt, many⟩ := for_minimum big nonint
    have fit := side_attained (b := 2) (by decide) n
    rw [eq] at fit
    obtain ⟨_, P, angles⟩ := fit
    obtain ⟨pos, count⟩ := law P (r := k - minimumSide n) (by ring) hr lt many angles
    let t := c * U k (k - minimumSide n) / k
    have kp : 0 < (k : ℝ) := by linarith
    have tp : 0 < t := div_pos (mul_pos hc (U_pos kp _)) kp
    have sub : n ≤ orientationPackingNumber 3 (minimumSide n - t) := by
      apply (Nat.cast_le (α := ℝ)).mp
      exact (le_add_of_nonneg_right (mul_pos hc (U_pos kp _)).le).trans count
    obtain ⟨Q, _⟩ := packing_of_le_orientationPackingNumber sub
    exact (not_lt.mpr (minimumSide_le_iff.mpr ⟨pos, ⟨Q⟩⟩)) (sub_lt_self _ tp)
  · rintro ⟨m, eq⟩
    have h := minimum_area n
    rw [eq] at h
    refine le_antisymm ?_ (minimum_le (by decide) _)
    rw [eq]
    exact side_le (grid (by decide) (by exact_mod_cast h))

theorem necessary :
    ∀ᶠ n : ℕ in atTop, (¬∃ k : ℕ, minimumSide n = k) →
      ∀ P : Packing (Fin n) (minimumSide n) (minimumSide n), ¬P.UsesAtMost 2 := by
  filter_upwards [exact_optimum] with n law
  intro ni P ang
  exact ni (law.mp (le_antisymm (side_le ⟨(minimumSide_attained n).1, P, ang⟩)
    (minimum_le (by decide) _)))

/-- Transferring a continuous upper bound to the left of a minimum
requires no continuity assumption on the packing number. -/
theorem before {b n : ℕ} {x : ℝ} (hx : 0 ≤ x) (lt : x < side b n) :
    x ^ 2 - n < orientationWaste b x := by
  have sub : orientationPackingNumber b x < n := by
    by_contra! h
    exact (not_lt.mpr (side_le ⟨hx, packing_of_le_orientationPackingNumber h⟩)) lt
  rw [orientationWaste, sq]
  exact sub_lt_sub_left (by exact_mod_cast sub) _

end SquarePacking.WastedSpace.NonintegerOptima
