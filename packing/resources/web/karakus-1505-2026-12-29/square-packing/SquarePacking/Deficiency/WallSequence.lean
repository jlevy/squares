module

public import SquarePacking.Deficiency.WallSequence.Passage
public import SquarePacking.Deficiency.Asymptotics
import Mathlib.Analysis.SpecialFunctions.Pow.Asymptotics
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # The sharp asymptotic lower bound for grid deficiency -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal Topology

namespace SquarePacking.Deficiency.WallSequence

open Filter WallAllocation Coefficients

/-- A counterexample to the liminf bound would have to fail at
one fixed positive cap, tolerance and mesh size, on actual strict packings.
This conclusion uses no sample convergence or local price hypothesis. -/
theorem obstruction (bad : liminf normalized atTop < Wall.critical) :
    ∃ c : ℝ, 0 < c ∧ c < Wall.critical ∧
    ∃ (p : ℕ → Board c) (i : Fin 4) (l b : ℝ≥0∞) (h : ℕ → ℝ≥0∞),
      Limits p i l b h ∧
      ∃ A : ℝ, 0 < A ∧ ∃ ξ : ℝ, 0 < ξ ∧ ∃ m : ℕ, 0 < m ∧
        l.toReal * b.toReal / 2 + ξ <
          c ^ (-(8 / 3 : ℝ)) * A * (2 * (m / (m + 1 : ℝ)) -
            A * Real.sqrt A * OpenList.coefficient * (liminf h atTop).toReal /
              (8 * Real.sqrt 8)) := by
  obtain ⟨c, lo, hi⟩ := exists_between (max_lt Wall.critical_pos bad)
  obtain ⟨pc, above⟩ := max_lt_iff.mp lo
  have upper := isBoundedUnder_of_eventually_le normalized_eventually_le
  have small := frequently_lt_of_liminf_lt upper.isCoboundedUnder_ge above
  have stages (r : ℕ) : ∃ p : Board c, p.r = r := by
    obtain ⟨k, tiny, ready⟩ := (small.and_eventually (choose pc r)).exists
    obtain ⟨p, hp, _⟩ := ready tiny.le
    exact ⟨p, hp⟩
  choose q hq using stages
  have area (j : ℕ) (ε : ℝ) (pe : 0 < ε) :
      ∀ᶠ n in atTop, ∑ i, (2 * (q n).lowCost i + 2 * (q n).midCost i +
        (q n).highCost j i) ≤ ENNReal.ofReal (4 + ε) := by
    filter_upwards [eventually_ge_atTop j, step_limit.eventually (ge_mem_nhds pe)] with n hn small
    exact ((q n).total (hj := by rw [hq]; exact hn)).trans
      (ENNReal.ofReal_le_ofReal (by rw [hq]; exact add_le_add_right small 4))
  refine ⟨c, pc, hi, ?_⟩
  by_contra fail
  apply hi.not_ge
  apply WallPrice.coefficient pc (fun n => (q n).lowCost) (fun n => (q n).midCost)
    (fun j n => (q n).highCost j) area
  intro pick l b h inc low mid high bound i fl fb fh A pa ξ px
  filter_upwards [eventually_gt_atTop 0] with m pm
  by_contra! breach
  have diverge : Tendsto (fun n => (q (pick n)).r) atTop atTop := by
    simp only [hq]
    exact inc.tendsto_atTop
  exact fail ⟨q ∘ pick, i, l i, b i, (fun j => h j i),
    ⟨diverge, low i, mid i, fun j => high j i, fun j => bound j i, fl, fb, fh⟩,
    A, pa, ξ, px, m, pm, breach⟩

/-- The lower limit of D(k)/k^(3/8) is at least 64/18^(3/8).
The strict packings and all four wall budgets come from the same
counterexample sequence. The local comparison rules out its mesh violation. -/
theorem critical_le_liminf : Wall.critical ≤ liminf normalized atTop := by
  by_contra! low
  obtain ⟨c, pc, _, p, i, l, b, h, f, A, pa, ξ, px, m, _, fail⟩ := obstruction low
  obtain ⟨K, pk, t, n, u, v, k, later, ⟨s⟩⟩ := f.stable pc pa px m
  obtain ⟨j, grow, w, fit⟩ := s.profiles pk
  have sub := (f.subseq later).subseq grow
  obtain ⟨control⟩ := variation ((p ∘ k) ∘ j) i
  have test := fit.local_price sub pc pk control
  apply fail.not_ge
  apply fit.mesh pc pa sub test
  rw [mul_div_cancel₀ _ (Real.rpow_pos_of_pos pc _).ne']

end SquarePacking.Deficiency.WallSequence
