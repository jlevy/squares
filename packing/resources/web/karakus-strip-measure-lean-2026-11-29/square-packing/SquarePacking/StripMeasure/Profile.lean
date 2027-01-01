module

public import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Horizontal sections of an enlarged square

The two nonnegative direction cosines are ordered so that the lower triangular
part of the section profile has height `side * s`. Heights are measured from the
lowest vertex. The profile uses open sections, including when the tile is horizontal.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory

namespace SquarePacking.StripMeasure

structure Profile where
  side : ℝ
  s : ℝ
  c : ℝ
  enlarged : 1 < side
  small : side ≤ 101 / 100
  s_nonneg : 0 ≤ s
  ordered : s ≤ c
  unit : s ^ 2 + c ^ 2 = 1

namespace Profile

variable (Q : Profile)

def height := Q.side * (Q.c + Q.s)
def leg := Q.side * Q.s
def slopeProduct := Q.s * Q.c
def plateau := Q.side / Q.c

theorem side_pos : 0 < Q.side := by linarith [Q.enlarged]

theorem c_pos : 0 < Q.c := by
  by_contra! h
  have := Q.ordered
  have := Q.s_nonneg
  have hc : Q.c = 0 := by linarith
  have hs : Q.s = 0 := by linarith
  simpa [hc, hs] using Q.unit

theorem c_le_one : Q.c ≤ 1 := by nlinarith [Q.unit, sq_nonneg Q.s, Q.c_pos]
theorem h_ge_one : 1 ≤ Q.c + Q.s := by
  by_contra! h
  nlinarith [Q.unit, mul_nonneg Q.s_nonneg Q.c_pos.le,
    mul_pos (sub_pos.mpr h) (show 0 < 1 + (Q.c + Q.s) by linarith [Q.c_pos, Q.s_nonneg])]

theorem h_le : Q.c + Q.s ≤ 17 / 12 := by
  by_contra! h
  nlinarith [Q.unit, sq_nonneg (Q.c - Q.s),
    mul_pos (sub_pos.mpr h) (show 0 < Q.c + Q.s + 17 / 12 by linarith)]

theorem height_gt_one : 1 < Q.height := by
  unfold height
  exact Q.enlarged.trans_le (le_mul_of_one_le_right Q.side_pos.le Q.h_ge_one)

theorem height_lt_two : Q.height < 2 := by
  unfold height
  have := mul_le_mul Q.small Q.h_le (by linarith [Q.c_pos, Q.s_nonneg]) (by norm_num)
  linarith

theorem leg_nonneg : 0 ≤ Q.leg := mul_nonneg Q.side_pos.le Q.s_nonneg

theorem leg_le_half : Q.leg ≤ Q.height / 2 := by
  dsimp [leg, height]
  nlinarith [mul_le_mul_of_nonneg_left Q.ordered Q.side_pos.le]

theorem leg_lt_one : Q.leg < 1 := by linarith [Q.leg_le_half, Q.height_lt_two]

theorem plateau_ge : Q.side ≤ Q.plateau := by
  rw [plateau, le_div_iff₀ Q.c_pos]
  exact mul_le_of_le_one_right Q.side_pos.le Q.c_le_one

theorem product_pos {d : ℝ} (hd : 0 < d) (hl : d ≤ Q.leg) : 0 < Q.slopeProduct := by
  have hs : 0 < Q.s := by
    by_contra! h
    have := mul_nonpos_of_nonneg_of_nonpos Q.side_pos.le h
    dsimp [leg] at hl
    linarith
  exact mul_pos hs Q.c_pos

theorem plateau_mul_product : Q.plateau * Q.slopeProduct = Q.leg := by
  unfold plateau slopeProduct leg
  field_simp [Q.c_pos.ne']

/-- Distance to the closer of the two extreme heights, signed outside the tile. -/
def depth (t : ℝ) := min t (Q.height - t)

/-- Length of the horizontal open chord. -/
def width (t : ℝ) : ℝ :=
  let d := Q.depth t
  if d ≤ 0 then 0 else if d < Q.leg then d / Q.slopeProduct else Q.plateau

/-- Area below a cut at depth `d ≤ height / 2` from the bottom. -/
def cap (d : ℝ) : ℝ :=
  if d ≤ 0 then 0 else if d < Q.leg then d * (d / Q.slopeProduct) / 2
  else Q.plateau * (d - Q.leg / 2)

@[simp] theorem width_reflect (t : ℝ) : Q.width (Q.height - t) = Q.width t := by
  simp only [width, depth, sub_sub_cancel, min_comm (Q.height - t)]
  rfl

theorem depth_lower {d : ℝ} (h : d ≤ Q.height / 2) : Q.depth d = d :=
  min_eq_left (by linarith)

theorem width_nonneg (t : ℝ) : 0 ≤ Q.width t := by
  unfold width
  dsimp only
  split_ifs with h hl
  · rfl
  · exact div_nonneg (by linarith) (Q.product_pos (by linarith) hl.le).le
  · exact Q.side_pos.le.trans Q.plateau_ge

theorem width_le (t : ℝ) : Q.width t ≤ Q.plateau := by
  unfold width
  dsimp only
  split_ifs with h hl
  · exact Q.side_pos.le.trans Q.plateau_ge
  · rw [div_le_iff₀ (Q.product_pos (by linarith) hl.le), Q.plateau_mul_product]
    exact hl.le
  · rfl

theorem measurable_width : Measurable Q.width := by
  unfold width depth
  dsimp only
  apply Measurable.ite (measurableSet_le (by fun_prop) measurable_const) measurable_const
  exact Measurable.ite (measurableSet_lt (by fun_prop) measurable_const)
    (by fun_prop) measurable_const

theorem intervalIntegrable_width (a b : ℝ) :
    IntervalIntegrable Q.width volume a b := by
  apply (intervalIntegrable_const (a := a) (b := b) (c := Q.plateau)).mono_fun'
    Q.measurable_width.aestronglyMeasurable
  exact Filter.Eventually.of_forall fun t => by
    simpa [Real.norm_eq_abs, abs_of_nonneg (Q.width_nonneg t)] using Q.width_le t

end Profile
end SquarePacking.StripMeasure
