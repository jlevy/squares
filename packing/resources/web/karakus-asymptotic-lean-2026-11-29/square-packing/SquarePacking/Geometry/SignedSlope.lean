module

public import SquarePacking.Geometry.LocalOrientation
import Mathlib.Analysis.SpecialFunctions.Trigonometric.ArctanDeriv
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # A signed slope on the orientation circle

Two truncated distance functions centered at opposite small tilts give a
Lipschitz angle that equals the signed tilt near zero and vanishes near the
cut at a diagonal. Its tangent is the slope used in the transport field.
-/

@[expose] public section
noncomputable section

open Set

namespace SquarePacking

/-- Signed representative in the physical angle convention of the draft. -/
def UnitSquare.signedAngle (q : UnitSquare) : ℝ := (orientation q.angle).toReal / 4

@[simp] theorem UnitSquare.abs_signedAngle (q : UnitSquare) : |q.signedAngle| = q.inclination := by
  simp [UnitSquare.signedAngle, UnitSquare.inclination, orientation, abs_div]

@[simp] theorem UnitSquare.orientation_signedAngle (q : UnitSquare) :
    orientation q.signedAngle = orientation q.angle := by
  change ((4 * ((orientation q.angle).toReal / 4) : ℝ) : Real.Angle) = orientation q.angle
  rw [show 4 * ((orientation q.angle).toReal / 4) = (orientation q.angle).toReal by ring,
    Real.Angle.coe_toReal]

/-- The fixed small-angle threshold for the unmodified tangent. -/
def slopeCutoffAngle : ℝ := Real.pi / 16

theorem slopeCutoffAngle_pos : 0 < slopeCutoffAngle := by
  unfold slopeCutoffAngle
  positivity

namespace SignedSlope

def tent (center : ℝ) (a : Real.Angle) : ℝ :=
  max 0 (2 * slopeCutoffAngle - dist a (orientation center) / 4)

def clippedAngle (a : Real.Angle) : ℝ :=
  (tent slopeCutoffAngle a - tent (-slopeCutoffAngle) a) / 2

end SignedSlope
open SignedSlope

/-- The cutoff acts on the fourfold angle, so a change of tile axes by a
quarter turn gives the same signed slope. -/
def signedSlope (a : Real.Angle) : ℝ := Real.tan (clippedAngle a)

private theorem abs_clippedAngle_le (a : Real.Angle) : |clippedAngle a| ≤ slopeCutoffAngle := by
  have ht (c : ℝ) : 0 ≤ tent c a ∧ tent c a ≤ 2 * slopeCutoffAngle := by
    refine ⟨le_max_left _ _, max_le (by linarith [slopeCutoffAngle_pos]) ?_⟩
    linarith [dist_nonneg (x := a) (y := orientation c)]
  rw [abs_le]
  unfold clippedAngle
  constructor <;> linarith [(ht slopeCutoffAngle).1, (ht slopeCutoffAngle).2,
    (ht (-slopeCutoffAngle)).1, (ht (-slopeCutoffAngle)).2]

private theorem tent_dist (c : ℝ) (a b : Real.Angle) :
    |tent c a - tent c b| ≤ dist a b / 4 := by
  have h := abs_max_sub_max_le_max 0 (2 * slopeCutoffAngle - dist a (orientation c) / 4)
    0 (2 * slopeCutoffAngle - dist b (orientation c) / 4)
  simp only [sub_self, abs_zero, sub_sub_sub_cancel_left,
    ← sub_div, abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 4)] at h
  exact h.trans (max_le (by positivity) (by
    gcongr
    exact (abs_dist_sub_le b a _).trans_eq (dist_comm b a)))

private theorem clippedAngle_dist (a b : Real.Angle) :
    |clippedAngle a - clippedAngle b| ≤ dist a b / 4 := by
  unfold clippedAngle
  rw [← sub_div, abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 2), div_le_iff₀ (by norm_num)]
  rw [show tent slopeCutoffAngle a - tent (-slopeCutoffAngle) a -
      (tent slopeCutoffAngle b - tent (-slopeCutoffAngle) b) =
      (tent slopeCutoffAngle a - tent slopeCutoffAngle b) -
      (tent (-slopeCutoffAngle) a - tent (-slopeCutoffAngle) b) by ring]
  linarith [abs_sub (tent slopeCutoffAngle a - tent slopeCutoffAngle b)
    (tent (-slopeCutoffAngle) a - tent (-slopeCutoffAngle) b),
    tent_dist slopeCutoffAngle a b, tent_dist (-slopeCutoffAngle) a b]

private theorem dist_orientation_of_close {x y : ℝ} (h : |x - y| ≤ Real.pi / 4) :
    dist (orientation x) (orientation y) / 4 = |x - y| := by
  rw [orientation, orientation, dist_eq_norm, ← Real.Angle.coe_sub, ← mul_sub]
  have he : ‖((4 * (x - y) : ℝ) : Real.Angle)‖ = |4 * (x - y)| :=
    (AddCircle.norm_coe_eq_abs_iff (2 * Real.pi) (by positivity)).2 (by
      rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 4),
        abs_of_pos (by positivity : 0 < 2 * Real.pi)]
      linarith)
  rw [he, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 4)]
  ring

theorem signedSlope_eq_tan {x : ℝ} (hx : |x| ≤ slopeCutoffAngle) :
    signedSlope (orientation x) = Real.tan x := by
  obtain ⟨hlo, hhi⟩ := abs_le.mp hx
  have h₁ : |x - slopeCutoffAngle| = slopeCutoffAngle - x := abs_of_nonpos (sub_nonpos.mpr hhi)
    |>.trans (by ring)
  have h₂ : |x - -slopeCutoffAngle| = x + slopeCutoffAngle := by
    rw [sub_neg_eq_add, abs_of_nonneg (by linarith)]
  have hsmall : 2 * slopeCutoffAngle ≤ Real.pi / 4 := by
    unfold slopeCutoffAngle
    linarith [Real.pi_pos]
  unfold signedSlope clippedAngle tent
  rw [dist_orientation_of_close (by rw [h₁]; linarith),
    dist_orientation_of_close (by rw [h₂]; linarith), h₁, h₂,
    max_eq_right (by linarith), max_eq_right (by linarith)]
  congr 1
  ring

theorem signedSlope_eq_zero_of_large (q : UnitSquare) (hq : 3 * slopeCutoffAngle ≤ q.inclination) :
    signedSlope (orientation q.angle) = 0 := by
  have ht (c : ℝ) (hc : |c| = slopeCutoffAngle) : tent c (orientation q.angle) = 0 := by
    have h := orientationDist_triangle q.angle c 0
    have hb := orientationDist_le_abs_sub c 0
    rw [sub_zero, hc] at hb
    rw [← q.inclination_eq_orientationDist] at h
    apply max_eq_left
    change 2 * slopeCutoffAngle - orientationDist q.angle c ≤ 0
    linarith
  simp [signedSlope, clippedAngle, ht _ (abs_of_pos slopeCutoffAngle_pos),
    ht _ ((abs_neg _).trans (abs_of_pos slopeCutoffAngle_pos))]

private theorem tan_dist {x y : ℝ} (hx : |x| ≤ slopeCutoffAngle) (hy : |y| ≤ slopeCutoffAngle) :
    |Real.tan x - Real.tan y| ≤ 4 * |x - y| := by
  let I := Icc (-slopeCutoffAngle) slopeCutoffAngle
  have hcos (z : ℝ) (hz : z ∈ I) : 1 / 2 ≤ Real.cos z := by
    have h := Real.cos_le_cos_of_nonneg_of_le_pi (abs_nonneg z)
      (by linarith [Real.pi_pos] : Real.pi / 3 ≤ Real.pi)
      ((abs_le.mpr hz).trans (by unfold slopeCutoffAngle; linarith [Real.pi_pos]))
    simpa only [Real.cos_pi_div_three, Real.cos_abs] using h
  apply (convex_Icc _ _).norm_image_sub_le_of_norm_deriv_le (s := I)
    (fun z hz => Real.differentiableAt_tan.mpr (by linarith [hcos z hz])) _ (abs_le.mp hy)
    (abs_le.mp hx)
  intro z hz
  rw [Real.deriv_tan, Real.norm_eq_abs, abs_of_nonneg (by positivity),
    div_le_iff₀ (sq_pos_of_pos (by linarith [hcos z hz]))]
  nlinarith [sq_nonneg (Real.cos z - 1 / 2), hcos z hz]

theorem lipschitzWith_signedSlope : LipschitzWith 1 signedSlope := by
  apply LipschitzWith.of_dist_le_mul
  intro a b
  rw [NNReal.coe_one, one_mul, Real.dist_eq]
  have h := tan_dist (abs_clippedAngle_le a) (abs_clippedAngle_le b)
  change |Real.tan (clippedAngle a) - Real.tan (clippedAngle b)| ≤ dist a b
  linarith [clippedAngle_dist a b]

theorem abs_signedSlope_sub_le (θ φ : ℝ) :
    |signedSlope (orientation θ) - signedSlope (orientation φ)| ≤ 4 * orientationDist θ φ := by
  have h := lipschitzWith_signedSlope.dist_le_mul (orientation θ) (orientation φ)
  rw [NNReal.coe_one, one_mul, Real.dist_eq] at h
  unfold orientationDist
  linarith

theorem abs_signedSlope_le_inclination (q : UnitSquare) :
    |signedSlope (orientation q.angle)| ≤ 4 * q.inclination := by
  simpa [q.inclination_eq_orientationDist,
    signedSlope_eq_tan (x := 0) (by simpa using slopeCutoffAngle_pos.le)] using
    abs_signedSlope_sub_le q.angle 0

theorem abs_signedSlope_le_one (a : Real.Angle) : |signedSlope a| ≤ 1 := by
  have h := (abs_le.mp (abs_clippedAngle_le a))
  have ha : slopeCutoffAngle < Real.pi / 4 := by unfold slopeCutoffAngle; linarith [Real.pi_pos]
  have hπ := Real.pi_pos
  have ht := Real.strictMonoOn_tan.monotoneOn
  rw [signedSlope, abs_le, ← Real.tan_pi_div_four, ← Real.tan_neg]
  constructor <;> apply ht <;> first | constructor <;> linarith [h.1, h.2] | linarith [h.1, h.2]

end SquarePacking
