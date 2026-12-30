module

public import SquarePacking.WastedSpace.FixedOrientations
public import SquarePacking.WastedSpace.OrientationThreshold.Test
public import SquarePacking.WastedSpace.Orientations
import SquarePacking.Deficiency.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # A freely chosen tilt beats any fixed finite list

The signed grid test excludes arbitrarily small positive fractional parts
once the packing beats the grid. The linear waste estimate then holds
uniformly, even when the side approaches the next integer from below.
-/

@[expose] public section
noncomputable section

open Filter

namespace SquarePacking.WastedSpace

/-- Above the grid count, both the fractional part and the waste per unit
of side have positive lower bounds depending only on the angle list. -/
theorem fixed_orientations_above_grid (S : Finset Real.Angle) :
    ∃ δ > (0 : ℝ), ∃ c > (0 : ℝ), ∀ {k n : ℕ} {r : ℝ},
      1 ≤ k → k ^ 2 < n → 0 < r → r < 1 → ∀ P : Packing (Fin n) (k + r) (k + r),
      (∀ i, orientation (P.tile i).angle ∈ S) → δ ≤ r ∧ c * (k + r) ≤ P.waste := by
  obtain ⟨b, hb, gap⟩ := finite_orientation_gap S
  obtain ⟨D, hD, η, hη, hit⟩ := OrientationThreshold.intermediate_tile
  obtain ⟨C, hC, bound⟩ := waste_of_inclination_gap
  let δ := min η (b / D)
  have hδ : 0 < δ := lt_min hη (by positivity)
  refine ⟨δ, hδ, δ * b / (b + C), by positivity, ?_⟩
  intro k n r hk hn hr hr' P angles
  have lo : δ ≤ r := by
    rcases le_total η r with h | h
    · exact (min_le_left ..).trans h
    obtain ⟨i, small, large⟩ := hit hk hn hr h P
    refine (min_le_right ..).trans ((div_le_iff₀ hD).mpr ?_)
    rw [mul_comm]
    apply le_trans _ small
    exact (gap _ (angles i)).resolve_left fun zero => by rw [zero] at large; norm_num at large
  refine ⟨lo, le_trans ?_ (bound hr.le hr' hb P (fun i => gap _ (angles i)))⟩
  rw [div_mul_eq_mul_div]
  exact div_le_div₀ (by positivity) (by gcongr) (by positivity)
    (add_le_add_right (mul_le_of_le_one_right hC.le hr'.le) _)

open Staircase

/-- At every sufficiently large noninteger side, replace a packing from
the fixed list by an upright grid and at most one freely chosen tilt.
If the original beats the grid, the side saving is a fixed positive constant. -/
theorem fixed_orientations_improvement (S : Finset Real.Angle) :
    ∃ c > (0 : ℝ), ∀ᶠ L : ℝ in atTop, (¬∃ k : ℕ, L = k) →
      ∀ {n : ℕ} (P : Packing (Fin n) L L), (∀ i, orientation (P.tile i).angle ∈ S) →
      ∃ T : ℝ, 0 ≤ T ∧ T < L ∧ (⌊L⌋₊ ^ 2 < n → T = L - c) ∧
        ∃ (β : ℝ) (Q : Packing (Fin n) T T), ∀ i, (Q.tile i).angle = 0 ∨ (Q.tile i).angle = β := by
  obtain ⟨_, _, a, ha, bound⟩ := fixed_orientations_above_grid S
  let c := a / 4
  have hc : 0 < c := by unfold c; positivity
  refine ⟨c, hc, ?_⟩
  have grow := tendsto_rpow_atTop (by norm_num : (0 : ℝ) < 1 / 3)
  filter_upwards [eventually_ge_atTop (4000000 ^ 3 + c),
    grow.eventually_ge_atTop (36 / c)] with L hL big
  intro ni n P angles
  let k := ⌊L⌋₊
  have lp : 1 ≤ L := by linarith
  have hl : 0 < L := by linarith
  have left : (k : ℝ) < L :=
    lt_of_le_of_ne (Nat.floor_le hl.le) (fun h => ni ⟨k, h.symm⟩)
  suffices ∃ T : ℝ, 0 ≤ T ∧ T < L ∧ (k ^ 2 < n → T = L - c) ∧
      ∃ β : ℝ, Fits {0, β} (box T T) n by
    obtain ⟨T, pos, lt, save, β, fit⟩ := this
    exact ⟨T, pos, lt, save, β, fit.toPackingExact⟩
  rcases le_or_gt n (k ^ 2) with few | many
  · exact ⟨k, Nat.cast_nonneg _, left, fun h => (h.not_ge few).elim, 0,
      (Fits.grid (by simp) k k).lower (by rw [sq] at few; exact_mod_cast few)⟩
  have hk : 1 ≤ k := Nat.le_floor (by simpa using lp)
  have eq : L = k + (L - k) := by ring
  have r : L - k < 1 := by linarith [show L < k + 1 from Nat.lt_floor_add_one L]
  have cost := (bound hk many (sub_pos.mpr left) r (P.enlarge eq.le eq.le) angles).2
  rw [Packing.waste, Fintype.card_fin, ← eq] at cost
  have size : 4000000 ^ 3 ≤ L - c := by linarith
  have pos : 0 ≤ L - c := by linarith
  obtain ⟨β, fit⟩ := two_orientation_fits size
  refine ⟨L - c, pos, sub_lt_self _ hc, fun _ => rfl, β, fit.lower ?_⟩
  have small : 36 * (L - c) ^ (2 / 3 : ℝ) ≤ c * L := by
    have h := (div_le_iff₀ hc).mp big
    calc
      _ ≤ 36 * L ^ (2 / 3 : ℝ) := by gcongr; linarith
      _ ≤ L ^ (1 / 3 : ℝ) * c * L ^ (2 / 3 : ℝ) := by gcongr
      _ = c * L := by
        rw [mul_comm _ c, mul_assoc, ← Real.rpow_add hl]
        norm_num
  have : a = 4 * c := by unfold c; ring
  rw [this] at cost
  nlinarith only [cost, small, sq_nonneg c, mul_pos hc hl]

end SquarePacking.WastedSpace
