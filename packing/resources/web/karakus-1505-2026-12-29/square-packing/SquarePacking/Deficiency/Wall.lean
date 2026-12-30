module

public import SquarePacking.Deficiency.Wall.Budget
public import SquarePacking.Deficiency.Sampling
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity

/-! # The sharp coefficient of the four-wall budget problem

The normalized mesh estimates and the common area bound imply the
lower coefficient 64 / 18^(3/8). The scalar problem attains this value
at a unique allocation. Deriving its hypotheses from strict compressions
is a separate geometric problem.
-/

@[expose] public section
noncomputable section

open Filter

namespace SquarePacking.Deficiency.Wall

/-- Critical coefficient of the wall inequalities. -/
def critical : ℝ := 64 / (18 : ℝ) ^ (3 / 8 : ℝ)

theorem critical_pos : 0 < critical := by unfold critical; positivity

theorem critical_pow : critical ^ 8 = 2 ^ 45 / 3 ^ 6 := by
  rw [critical, div_pow, ← Real.rpow_mul_natCast (by norm_num : (0 : ℝ) ≤ 18),
    show (3 / 8 : ℝ) * ↑(8 : ℕ) = ↑(3 : ℕ) by norm_num, Real.rpow_natCast]
  norm_num

variable {C : ℝ} {l b h : Fin 4 → ℝ}

private theorem scale (hc : 0 < C) :
    2 ^ 17 * (C ^ (-(8 / 3 : ℝ))) ^ 3 = 2 ^ 17 / C ^ 8 := by
  rw [Real.rpow_neg hc.le, inv_pow, ← Real.rpow_mul_natCast hc.le,
    show (8 / 3 : ℝ) * ↑(3 : ℕ) = ↑(8 : ℕ) by norm_num, Real.rpow_natCast, div_eq_mul_inv]

private theorem scale_iff (hc : 0 < C) :
    2 ^ 17 * (C ^ (-(8 / 3 : ℝ))) ^ 3 ≤ 3 ^ 6 / 2 ^ 28 ↔ critical ≤ C := by
  rw [scale hc, div_le_iff₀ (pow_pos hc _),
    ← pow_le_pow_iff_left₀ critical_pos.le hc.le (by decide : (8 : ℕ) ≠ 0), critical_pow]
  constructor <;> intro h <;> linarith only [h]

theorem Budgets.coefficient (w : Budgets (C ^ (-(8 / 3 : ℝ))) l b h) (hc : 0 < C) :
    critical ≤ C :=
  (scale_iff hc).mp (w.bound (Real.rpow_pos_of_pos hc _))

/-- The mesh estimates may use a new sample and subsequence at every
scale and tolerance. All must share the same four triples of costs. -/
theorem coefficient_of_mesh (hc : 0 < C)
    (nonneg : ∀ s, 0 ≤ l s ∧ 0 ≤ b s ∧ 0 ≤ h s)
    (total : ∑ s, (2 * l s + 2 * b s + h s) ≤ 4)
    (mesh : ∀ s, ∀ A : ℝ, 0 < A → ∀ ξ : ℝ, 0 < ξ → ∀ᶠ m : ℕ in atTop,
      C ^ (-(8 / 3 : ℝ)) * A * (2 * (m / (m + 1 : ℝ)) -
        A * Real.sqrt A * OpenList.coefficient * h s / (8 * Real.sqrt 8)) ≤
          l s * b s / 2 + ξ) :
    critical ≤ C := by
  apply Budgets.coefficient (l := l) (b := b) (h := h) _ hc
  exact ⟨nonneg, total, fun s A ha => Sampling.wall_inequality (mesh s A ha)⟩

/-- Sharpness only for the scalar inequalities. Feasibility at C does
not assert the existence of any packing. -/
theorem feasible_iff (hc : 0 < C) :
    (∃ l b h, Budgets (C ^ (-(8 / 3 : ℝ))) l b h) ↔ critical ≤ C := by
  constructor
  · rintro ⟨l, b, h, w⟩
    exact w.coefficient hc
  · exact fun h => ⟨_, _, _, symmetric (Real.rpow_pos_of_pos hc _) ((scale_iff hc).mpr h)⟩

/-- Every wall must have this allocation at the critical coefficient. -/
theorem critical_allocation (w : Budgets (critical ^ (-(8 / 3 : ℝ))) l b h) (s : Fin 4) :
    l s = 3 / 16 ∧ b s = 3 / 16 ∧ h s = 1 / 4 := by
  refine w.equality (Real.rpow_pos_of_pos critical_pos _) ?_ s
  rw [scale critical_pos, critical_pow]
  norm_num

end SquarePacking.Deficiency.Wall
