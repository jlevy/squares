module

public import SquarePacking.WastedSpace.BelowInteger.Extra
public import SquarePacking.WastedSpace.BelowInteger.Upper
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Relative waste up to a moving distance from the next integer
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking.WastedSpace.BelowInteger

open Filter SharpWaste SharpWaste.Spans

open FourAngles Asymptotics

/-- The grid term is exact. The relative error applies only to the
competing angular cost. -/
theorem relative_lower {r : ℕ → ℝ} (hr : ∀ᶠ k in atTop, r k ∈ Ico (0 : ℝ) 1)
    (apart : Tendsto (fun k => (1 - r k) * (k : ℝ) ^ (3 / 7 : ℝ)) atTop atTop)
    {ε : ℝ} (pe : 0 < ε) :
    ∀ᶠ k in atTop, min (2 * k * r k + r k ^ 2)
      ((1 - ε) * coefficientAt (r k) * (k : ℝ) ^ (3 / 5 : ℝ)) ≤ minimumWaste (k + r k) := by
  filter_upwards [relative_extra hr apart pe] with k extra
  rcases lt_or_ge (k ^ 2) (packingNumber (k + r k) (k + r k)) with more | grid
  · obtain ⟨P⟩ := packingNumber_attained (k + r k) (k + r k)
    apply (min_le_right ..).trans
    simpa only [Packing.waste,Fintype.card_fin,minimumWaste] using extra more P
  have count : (packingNumber (k + r k) (k + r k) : ℝ) ≤ (k : ℝ) ^ 2 := by exact_mod_cast grid
  apply (min_le_left ..).trans
  unfold minimumWaste
  linarith only [count]

/-- The sharp relative waste law throughout the row up to a shortfall
Δ with Δ k^(3/7) → ∞. The little-o formulation includes exact grids. -/
theorem relative_waste {r : ℕ → ℝ} (hr : ∀ᶠ k in atTop, r k ∈ Ico (0 : ℝ) 1)
    (apart : Tendsto (fun k => (1 - r k) * (k : ℝ) ^ (3 / 7 : ℝ)) atTop atTop) :
    (fun k => minimumWaste (k + r k)) ~[atTop]
      (fun k => min (2 * k * r k + r k ^ 2)
        (coefficientAt (r k) * (k : ℝ) ^ (3 / 5 : ℝ))) := by
  apply Asymptotics.IsLittleO.of_bound
  intro ε pe
  filter_upwards [hr,relative_lower hr apart pe,relative_upper hr apart pe] with k hk lo hi
  let g := 2 * k * r k + r k ^ 2
  let c := coefficientAt (r k) * (k : ℝ) ^ (3 / 5 : ℝ)
  have ng : 0 ≤ g := by have := hk.1; unfold g; positivity
  have nc : 0 ≤ c := by
    unfold c
    rw [Row.coefficient_eq hk.2.le]
    have := sub_nonneg.mpr hk.2.le
    unfold sideCoefficient
    positivity
  rw [mul_assoc (1 - ε)] at lo
  rw [mul_assoc (1 + ε)] at hi
  let m := min g c
  have nm : 0 ≤ m := le_min ng nc
  have mg : m ≤ g := min_le_left ..
  have mc : m ≤ c := min_le_right ..
  have up : minimumWaste (k + r k) ≤ (1 + ε) * m := by
    unfold m
    rw [mul_min_of_nonneg _ _ (by positivity)]
    exact hi.trans (min_le_min (by linarith [mul_nonneg pe.le ng]) le_rfl)
  have down : (1 - ε) * m ≤ minimumWaste (k + r k) := by
    by_cases h : ε ≤ 1
    · apply le_trans _ lo
      exact le_min ((mul_le_of_le_one_left nm (by linarith)).trans mg)
        (mul_le_mul_of_nonneg_left mc (sub_nonneg.mpr h))
    have := hk.1
    exact (mul_nonpos_of_nonpos_of_nonneg (by linarith) nm).trans
      (Row.waste_nonneg (by positivity))
  change ‖minimumWaste (k + r k) - m‖ ≤ ε * ‖m‖
  rw [Real.norm_of_nonneg nm,Real.norm_eq_abs,abs_le]
  constructor <;> linarith only [up,down]

end SquarePacking.WastedSpace.BelowInteger
