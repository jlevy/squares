module

public import SquarePacking.Geometry.Basic
import Mathlib.Tactic.Ring

/-! # Grid and tile phases -/

@[expose] public section
noncomputable section

namespace SquarePacking

def halfSide (k : ℕ) : ℝ := k + 1 / 2

theorem halfSide_pos (k : ℕ) : 0 < halfSide k := by unfold halfSide; positivity

theorem two_mul_halfSide (k : ℕ) : 2 * halfSide k = ((2 * k + 1 : ℕ) : ℝ) := by
  push_cast
  unfold halfSide
  ring

/-- The circle phase in the vertical coordinate of the background grid. -/
def gridPhase (y : ℝ) : ℂ := Circle.exp (2 * Real.pi * y)

@[simp] theorem gridPhase_halfSide (k : ℕ) : gridPhase (halfSide k) = -1 := by
  unfold gridPhase halfSide
  rw [Circle.coe_exp]
  push_cast
  rw [show (2 * (Real.pi : ℂ) * (k + 1 / 2) * Complex.I) =
    k * (2 * Real.pi * Complex.I) + Real.pi * Complex.I by ring, Complex.exp_add,
    Complex.exp_nat_mul_two_pi_mul_I, Complex.exp_pi_mul_I, one_mul]

theorem gridPhase_sub_one (y : ℝ) : gridPhase (y - 1) = gridPhase y := by
  simp only [gridPhase, Circle.coe_exp, Complex.ofReal_mul, Complex.ofReal_ofNat,
    Complex.ofReal_sub, Complex.ofReal_one]
  rw [show (2 * (Real.pi : ℂ) * (y - 1) * Complex.I) =
    2 * Real.pi * y * Complex.I - 2 * Real.pi * Complex.I by ring,
    Complex.exp_sub, Complex.exp_two_pi_mul_I, div_one]

def UnitSquare.verticalPhase (q : UnitSquare) (p : Point) : ℂ :=
  gridPhase (q.verticalLift p)

/-- On either entry/exit edge the tile's intrinsic vertical phase equals the
background phase, pointwise. Intrinsic coordinates here are centered. -/
theorem UnitSquare.verticalPhase_on_end (q : UnitSquare) (p : Point)
    (h : (q.coord p).2 = -1 / 2 ∨ (q.coord p).2 = 1 / 2) :
    q.verticalPhase p = gridPhase p.2 := by
  unfold verticalPhase verticalLift
  rcases h with h | h <;> rw [h]
  · norm_num
  · norm_num [gridPhase_sub_one]

end SquarePacking
