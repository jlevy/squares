module

public import SquarePacking.Finite.Simple
import Mathlib.Tactic.Linarith

/-! # Comparison with Hosono's T-180

H is the total deduction 4S*. Upper bounds by a constant and by a line
pass to the supremum separately. No continuity across pieces is required.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.Finite.Simple

/-- These inequalities follow from the two endpoints of each affine piece. -/
structure Envelope (H : ℝ → ℝ) : Prop where
  pieces : ∀ r : ℝ, 0 < r → r ≤ 1 → 0 ≤ H r ∧ H r ≤ 3.412 ∧ H r ≤ 6.918 * r
  last : 3 < H 1

def offsets (H : ℝ → ℝ) (k m : ℕ) : Set ℝ :=
  {r | 0 < r ∧ r ≤ 1 ∧ ((k : ℝ) + r) ^ 2 - H r < (k : ℝ) ^ 2 + m}

def hosono (H : ℝ → ℝ) (k m : ℕ) : ℝ := k + sSup (offsets H k m)

/-- The three counts immediately below the next square are the only
ties. This is a comparison of formulas, independent of the packing proof. -/
theorem comparison {H : ℝ → ℝ} (h : Envelope H) {k m : ℕ}
    (hk : 6 ≤ k) (hm : 1 ≤ m) :
    (k ^ 2 + m + 3 < (k + 1) ^ 2 → hosono H k m < bound k m) ∧
    ((k + 1) ^ 2 ≤ k ^ 2 + m + 3 →
      hosono H k m = (k : ℝ) + 1 ∧ bound k m = (k : ℝ) + 1) := by
  have hk' : 6 ≤ (k : ℝ) := by exact_mod_cast hk
  have hm' : 1 ≤ (m : ℝ) := by exact_mod_cast hm
  have pos : 0 < 2 * (k : ℝ) + 1 := by linarith
  let x := 1 / (2 * (k : ℝ) + 1)
  have hx : 0 < x := one_div_pos.mpr pos
  have hx' : x < 1 := (div_lt_iff₀ pos).mpr (by linarith)
  have member : x ∈ offsets H k m := by
    refine ⟨hx, hx'.le, ?_⟩
    have eq : x * (2 * (k : ℝ) + 1) = 1 := div_mul_cancel₀ _ pos.ne'
    linarith only [eq, mul_lt_mul_of_pos_left hx' hx, hm', (h.pieces x hx hx'.le).1]
  have ne : (offsets H k m).Nonempty := ⟨x, member⟩
  have cap : ∀ r ∈ offsets H k m, r ≤ 1 := fun _ hr => hr.2.1
  have bounded : BddAbove (offsets H k m) := ⟨1, cap⟩
  let s := sSup (offsets H k m)
  have hs : 0 < s := hx.trans_le (le_csSup bounded member)
  have top : s ≤ 1 := csSup_le ne cap
  have area : (k : ℝ) + s ≤ Real.sqrt ((k : ℝ) ^ 2 + m + 3.412) := by
    apply le_sub_iff_add_le'.mp
    apply csSup_le ne
    intro r hr
    apply le_sub_iff_add_le'.mpr
    apply Real.le_sqrt_of_sq_le
    linarith only [hr.2.2, (h.pieces r hr.1 hr.2.1).2.1]
  have slope : (k : ℝ) - 3.459 + s ≤ Real.sqrt (((k : ℝ) - 3.459) ^ 2 + m) := by
    apply le_sub_iff_add_le'.mp
    apply csSup_le ne
    intro r hr
    apply le_sub_iff_add_le'.mpr
    apply Real.le_sqrt_of_sq_le
    linarith only [hr.2.2, (h.pieces r hr.1 hr.2.1).2.2]
  have a := (Real.le_sqrt (by positivity) (by positivity)).mp area
  have b := (Real.le_sqrt (by linarith : 0 ≤ (k : ℝ) - 3.459 + s) (by positivity)).mp slope
  have strict : (k : ℝ) + s < min (Real.sqrt ((k : ℝ) ^ 2 + m + 5))
      (4 + Real.sqrt (((k : ℝ) - 4) ^ 2 + m)) := by
    apply lt_min
    · exact Real.lt_sqrt_of_sq_lt (by linarith only [a])
    · apply sub_lt_iff_lt_add'.mp
      exact Real.lt_sqrt_of_sq_lt (by linarith only [b, hs])
  constructor
  · intro gap
    have four : (k : ℝ) ^ 2 + m + 4 ≤ ((k : ℝ) + 1) ^ 2 := by
      exact_mod_cast (show k ^ 2 + m + 4 ≤ (k + 1) ^ 2 by omega)
    apply lt_min _ strict
    by_contra! ge
    linarith only [a, four, pow_le_pow_left₀ (by positivity : 0 ≤ (k : ℝ) + 1) ge 2]
  · intro near
    have last : ((k : ℝ) + 1) ^ 2 ≤ (k : ℝ) ^ 2 + m + 3 := by exact_mod_cast near
    have one : (1 : ℝ) ∈ offsets H k m :=
      ⟨zero_lt_one, le_rfl, by linarith only [last, h.last]⟩
    have eq : s = 1 := le_antisymm top (le_csSup bounded one)
    rw [eq] at strict
    exact ⟨congrArg ((k : ℝ) + ·) eq, min_eq_left strict.le⟩

end SquarePacking.Finite.Simple
