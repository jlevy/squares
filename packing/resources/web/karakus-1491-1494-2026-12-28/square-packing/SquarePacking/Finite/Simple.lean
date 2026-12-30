module

public import SquarePacking.Finite.Simple.Flux
public import SquarePacking.Finite.GridIntervals
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # A three-term lower bound throughout every row from six onward

The two radicals are the area inequalities for waste at least five and
waste at least eight times the side offset. The smaller suffices.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.Finite.Simple

/-- Lower bound for the count k² + m. -/
def bound (k m : ℕ) : ℝ :=
  min ((k : ℝ) + 1) (min (Real.sqrt ((k : ℝ) ^ 2 + m + 5))
    (4 + Real.sqrt (((k : ℝ) - 4) ^ 2 + m)))

/-- The numerical test uses the original cover or one chord of its
tapered interpolation. No search over profiles or iterations is needed. -/
def Trial (k m : ℕ) : Prop :=
  let n := k ^ 2 + m
  ∃ (b : Interpolation.Board) (t : ℝ), Nonempty b.Geometry ∧ b.Wide ∧
    0 < t ∧ t ≤ 0.04 ∧ b.price t < n ∧
    let y := if (n : ℝ) < b.u then b.L - (b.u - n) / (b.u - b.price t) * (b.L - b.side t)
             else b.L
    4 < y ∧ ((k : ℝ) - 4) ^ 2 + m ≤ (y - 4) ^ 2

theorem trial_bound {k m : ℕ} (h : Trial k m) :
    4 + Real.sqrt (((k : ℝ) - 4) ^ 2 + m) ≤ minimumSide (k ^ 2 + m) := by
  obtain ⟨b, t, ⟨g⟩, wide, ht, hi, price, test⟩ := h
  have recover : ∀ y : ℝ, 4 < y ∧ ((k : ℝ) - 4) ^ 2 + m ≤ (y - 4) ^ 2 →
      4 + Real.sqrt (((k : ℝ) - 4) ^ 2 + m) ≤ y := by
    intro y hy
    exact (le_sub_iff_add_le'.mp (Real.sqrt_le_iff.mpr ⟨sub_nonneg.mpr hy.1.le, hy.2⟩))
  dsimp only at test
  split at test
  · exact (recover _ test).trans (Interpolation.Board.linear g wide ht hi price ‹_›).le
  · apply (recover _ test).trans
    rename_i h
    rcases (le_of_not_gt h).eq_or_lt with eq | lt
    · exact Interpolation.Board.endpoint g ht hi price eq
    · exact g.cover.direct lt

/-- Earlier grid results, the five-unit inputs, the small-offset
perimeter inequality and the finite list of interpolation trials. -/
structure Inputs : Prop where
  grid : GridCertificates
  cited : CitedBounds
  earlier : GridIntervals.Earlier
  walls : SixDeletions.Uniform
  boards : SixDeletions.FiniteChecks
  reduction : ∀ k m : ℕ, 21 ≤ k → 1 ≤ m → m ≤ 2 * k → FiveUnits.Range k m →
    FiveUnits.Reduction k m
  checks : FiveUnits.UniformChecks
  finite : ∀ k m : ℕ, 21 ≤ k → k < 610 → 1 ≤ m → m ≤ 2 * k → FiveUnits.Range k m →
    FiveUnits.Certificate k m
  flux : ∀ k m : ℕ, 21 ≤ k → 1 ≤ m → m ≤ 2 * k → ¬FiveUnits.Range k m →
    ∀ L : ℝ, Packing (Fin (k ^ 2 + m)) L L → k < L → L < k + 1 →
      L ^ 2 < (k : ℝ) ^ 2 + m + 5 → Flux L (L ^ 2 - ((k : ℝ) ^ 2 + m)) (L - k)
  trials : ∀ k m : ℕ, Remaining k m → Trial k m

theorem row (h : Inputs) {k m : ℕ} (hk : 6 ≤ k) (hm : 1 ≤ m) (hi : m ≤ 2 * k) :
    bound k m ≤ minimumSide (k ^ 2 + m) := by
  obtain ⟨hl, ⟨p⟩⟩ := minimumSide_attained (k ^ 2 + m)
  let L := minimumSide (k ^ 2 + m)
  have card : (k : ℝ) ^ 2 + m ≤ L ^ 2 := by
    simpa only [L, sq, Fintype.card_fin, Nat.cast_add, Nat.cast_mul] using p.card_le_area hl hl
  have lo : (k : ℝ) < L := by
    by_contra! a
    linarith only [card, show 1 ≤ (m : ℝ) by exact_mod_cast hm, pow_le_pow_left₀ hl a 2]
  have hk' : 6 ≤ (k : ℝ) := by exact_mod_cast hk
  by_contra! bad
  obtain ⟨hu, area, shift⟩ := (lt_min_iff.mp bad).imp_right lt_min_iff.mp
  change L < (k : ℝ) + 1 at hu
  have waste : L ^ 2 < (k : ℝ) ^ 2 + m + 5 := (Real.lt_sqrt hl).mp area
  rcases le_or_gt k 20 with early | large
  · have test := GridIntervals.five_lt h.grid h.cited h.earlier h.walls h.boards
      hk early lo.le hu (show k ^ 2 < k ^ 2 + m by omega) le_rfl
    push_cast at test
    linarith only [test, waste]
  by_cases range : FiveUnits.Range k m
  · have test := FiveUnits.correction large hm hi range
      (h.reduction k m large hm hi range) h.checks h.finite
    exact (lt_min (pow_lt_pow_left₀ hu hl (by decide : 2 ≠ 0)) waste).not_ge test
  have radical : (L - 4) ^ 2 < ((k : ℝ) - 4) ^ 2 + m :=
    (Real.lt_sqrt (by linarith : 0 ≤ L - 4)).mp (sub_lt_iff_lt_add'.mpr shift)
  have f := h.flux k m large hm hi range L p lo hu waste
  have rem := remaining large hm range (sub_pos.mpr lo) (sub_nonneg.mpr card)
    (by linarith only [radical]) (by linarith only [radical, sq_nonneg (L - k)])
    (by rw [add_sub_cancel]; exact f)
  exact shift.not_ge (trial_bound (h.trials k m rem))

/-- The square-root index and offset are computed from the tile count. -/
theorem lower (h : Inputs) {n : ℕ} (hn : 36 ≤ n) :
    bound n.sqrt (n - n.sqrt ^ 2) ≤ minimumSide n := by
  let k := n.sqrt
  have a : k ^ 2 ≤ n := by simpa only [sq] using Nat.sqrt_le n
  have b : n < (k + 1) ^ 2 := by simpa only [sq] using Nat.lt_succ_sqrt n
  have hk : 6 ≤ k := by
    by_contra! small
    have := Nat.pow_le_pow_left (show k + 1 ≤ 6 by omega) 2
    omega
  rcases a.eq_or_lt with eq | lt
  · change bound k (n - k ^ 2) ≤ minimumSide n
    rw [← eq, Nat.sub_self]
    apply min_le_of_right_le
    apply min_le_of_right_le
    have hk' : 6 ≤ (k : ℝ) := by exact_mod_cast hk
    rw [Nat.cast_zero, add_zero, Real.sqrt_sq (by linarith : 0 ≤ (k : ℝ) - 4),
      add_sub_cancel, minimumSide_sq]
  · rw [show (k + 1) ^ 2 = k ^ 2 + 2 * k + 1 by ring] at b
    have test := row h hk (m := n - k ^ 2) (by omega) (by omega)
    rwa [Nat.add_sub_of_le a] at test

end SquarePacking.Finite.Simple
