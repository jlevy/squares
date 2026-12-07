module

public import SquarePacking.Geometry.AngularEnergy
public import SquarePacking.Geometry.LocalWaste
public import Mathlib.MeasureTheory.Measure.Lebesgue.Integral
import Mathlib.Analysis.SpecialFunctions.Trigonometric.ArctanDeriv
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Orientation change across facing edges

The orientation circle has period `π / 2`. A strip of uncovered area between
two affine edges controls their distance on this circle. The intervals in a
chain of such strips can have different lengths and different coordinate frames.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

/-- Four times the physical angle, taken modulo a full turn. -/
def orientation (θ : ℝ) : Real.Angle := ↑(4 * θ)

theorem orientation_eq_four_nsmul (θ : ℝ) : orientation θ = (4 : ℕ) • (θ : Real.Angle) := by
  rw [← Real.Angle.coe_nsmul, nsmul_eq_mul]
  rfl

@[simp] theorem orientation_add (θ φ : ℝ) :
    orientation (θ + φ) = orientation θ + orientation φ := by
  simp [orientation, mul_add, Real.Angle.coe_add]

@[simp] theorem orientation_add_quarter_turn (θ : ℝ) :
    orientation (θ + Real.pi / 2) = orientation θ := by
  rw [orientation_add]
  simp [orientation, show 4 * (Real.pi / 2) = 2 * Real.pi by ring]

/-- Shortest angular distance between two square orientations, in radians. -/
def orientationDist (θ φ : ℝ) : ℝ := dist (orientation θ) (orientation φ) / 4

theorem orientationDist_le_pi_div_four (θ φ : ℝ) : orientationDist θ φ ≤ Real.pi / 4 := by
  have h : ‖orientation θ - orientation φ‖ ≤ |2 * Real.pi| / 2 :=
    AddCircle.norm_le_half_period (2 * Real.pi) (x := orientation θ - orientation φ) (by positivity)
  rw [abs_of_pos (by positivity : 0 < 2 * Real.pi)] at h
  unfold orientationDist
  rw [dist_eq_norm]
  linarith

theorem orientationDist_triangle (θ φ ψ : ℝ) :
    orientationDist θ ψ ≤ orientationDist θ φ + orientationDist φ ψ := by
  unfold orientationDist
  linarith [dist_triangle (orientation θ) (orientation φ) (orientation ψ)]

theorem orientationDist_le_abs_sub (θ φ : ℝ) : orientationDist θ φ ≤ |θ - φ| := by
  have h : ‖((4 * θ - 4 * φ : ℝ) : Real.Angle)‖ ≤ |4 * θ - 4 * φ| :=
    QuotientAddGroup.norm_mk_le_norm
  rw [Real.Angle.coe_sub, ← mul_sub, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 4)] at h
  unfold orientationDist orientation
  rw [dist_eq_norm]
  linarith

theorem UnitSquare.inclination_eq_orientationDist (q : UnitSquare) :
    q.inclination = orientationDist q.angle 0 := by
  have h (a : Real.Angle) : ‖a‖ = |a.toReal| := by
    calc
      ‖a‖ = ‖(a.toReal : Real.Angle)‖ := by rw [Real.Angle.coe_toReal]
      _ = _ := (AddCircle.norm_coe_eq_abs_iff (2 * Real.pi) (by positivity)).2 (by
        rw [abs_of_pos (by positivity : 0 < 2 * Real.pi)]
        linarith [a.abs_toReal_le_pi])
  simp [UnitSquare.inclination, orientationDist, orientation, h]

theorem abs_inclination_sub_le (q q' : UnitSquare) :
    |q.inclination - q'.inclination| ≤ orientationDist q.angle q'.angle := by
  rw [q.inclination_eq_orientationDist, q'.inclination_eq_orientationDist]
  simp only [orientationDist, ← sub_div, abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 4)]
  gcongr
  exact abs_dist_sub_le _ _ _

/-- The derivative of `arctan` is bounded by one on the whole real line. -/
private theorem abs_arctan_sub_le (a b : ℝ) : |Real.arctan a - Real.arctan b| ≤ |a - b| := by
  apply (one_mul |a - b|).le.trans' ?_
  apply (convex_univ : Convex ℝ (univ : Set ℝ)).norm_image_sub_le_of_norm_deriv_le
    (fun x _ => Real.differentiableAt_arctan x) _ (mem_univ b) (mem_univ a)
  intro x _
  rw [Real.deriv_arctan, Real.norm_eq_abs, abs_of_pos (by positivity), div_le_one (by positivity)]
  linarith [sq_nonneg x]

/-- An edge in coordinates aligned with the limiting contact segment. -/
structure AffineEdge where
  intercept : ℝ
  slope : ℝ

def AffineEdge.height (e : AffineEdge) (x : ℝ) : ℝ := e.intercept + e.slope * x

theorem AffineEdge.continuous_height (e : AffineEdge) : Continuous e.height :=
  continuous_const.add (continuous_const.mul continuous_id)

/-- Planar area of the open gap between two ordered affine graphs bounds
their slope difference. The two end fibers have area zero. -/
theorem area_between_edges_ge (f g : AffineEdge) {ℓ : ℝ} (hℓ : 0 ≤ ℓ)
    (h₀ : f.height 0 ≤ g.height 0) (h₁ : f.height ℓ ≤ g.height ℓ) :
    ENNReal.ofReal (ℓ ^ 2 * |g.slope - f.slope| / 2) ≤
      volume (regionBetween f.height g.height (Icc 0 ℓ)) := by
  have hdiff : g.height - f.height =
      fun x => (g.intercept - f.intercept) + (g.slope - f.slope) * x := by
    funext x
    simp only [Pi.sub_apply, AffineEdge.height]
    ring
  have hleft : 0 ≤ g.intercept - f.intercept := by simpa [AffineEdge.height] using sub_nonneg.mpr h₀
  have hright : 0 ≤ g.intercept - f.intercept + (g.slope - f.slope) * ℓ := by
    unfold AffineEdge.height at h₁
    linarith
  have horder (x : ℝ) (hx : x ∈ Icc 0 ℓ) : f.height x ≤ g.height x := by
    apply sub_nonneg.mp
    change 0 ≤ (g.height - f.height) x
    rw [hdiff]
    rcases le_total f.slope g.slope with hs | hs
    · exact add_nonneg hleft (mul_nonneg (sub_nonneg.mpr hs) hx.1)
    · nlinarith [mul_nonneg (sub_nonneg.mpr hs) (sub_nonneg.mpr hx.2)]
  rw [Measure.volume_eq_prod, volume_regionBetween_eq_integral
    f.continuous_height.continuousOn.integrableOn_Icc
    g.continuous_height.continuousOn.integrableOn_Icc measurableSet_Icc horder,
    integral_Icc_eq_integral_Ioc, ← intervalIntegral.integral_of_le hℓ, hdiff]
  exact ENNReal.ofReal_le_ofReal (affine_gap_area hℓ hleft hright)

/-- Data from one common-edge interval in the compactness argument. `frame.coord`
translates and rotates the physical plane. The strict strip between the two
edge graphs must lie in the specified uncovered set `W`. -/
structure FacingGap (q q' : UnitSquare) (W : Set Point) where
  frame : UnitSquare
  lower : AffineEdge
  upper : AffineEdge
  length : ℝ
  length_pos : 0 < length
  left_le : lower.height 0 ≤ upper.height 0
  right_le : lower.height length ≤ upper.height length
  lower_dir : orientation q.angle = orientation (frame.angle + Real.arctan lower.slope)
  upper_dir : orientation q'.angle = orientation (frame.angle + Real.arctan upper.slope)
  uncovered : frame.coord ⁻¹' regionBetween lower.height upper.height (Icc 0 length) ⊆ W

/-- One contact of length `ℓ` costs at most `2 |W| / ℓ²` radians. -/
theorem FacingGap.orientationDist_le {q q' : UnitSquare} {W : Set Point} (G : FacingGap q q' W)
    (hW : volume W ≠ ∞) :
    orientationDist q.angle q'.angle ≤ (2 / G.length ^ 2) * (volume W).toReal := by
  have hangle : orientationDist q.angle q'.angle ≤ |G.upper.slope - G.lower.slope| := by
    unfold orientationDist
    rw [G.lower_dir, G.upper_dir, orientation_add, orientation_add, dist_add_left]
    exact (orientationDist_le_abs_sub _ _).trans
      ((abs_arctan_sub_le _ _).trans_eq (abs_sub_comm _ _))
  have harea := area_between_edges_ge G.lower G.upper G.length_pos.le G.left_le G.right_le
  have hm := measure_mono (μ := volume) G.uncovered
  rw [G.frame.measurePreserving_coord.measure_preimage
    (measurableSet_regionBetween G.lower.continuous_height.measurable
      G.upper.continuous_height.measurable measurableSet_Icc).nullMeasurableSet] at hm
  have h := (ENNReal.ofReal_le_iff_le_toReal hW).mp (harea.trans hm)
  apply hangle.trans
  rw [div_mul_eq_mul_div, le_div_iff₀ (sq_pos_of_pos G.length_pos)]
  linarith only [h]

private theorem orientationDist_le_chain {n : ℕ} (θ : Fin (n + 1) → ℝ) :
    orientationDist (θ 0) (θ (Fin.last n)) ≤
      ∑ i : Fin n, orientationDist (θ i.castSucc) (θ i.succ) := by
  induction n with
  | zero => simp [orientationDist]
  | succ n ih =>
    rw [Fin.sum_univ_succ]
    exact (orientationDist_triangle _ (θ (0 : Fin (n + 1)).succ) _).trans
      (add_le_add_right (ih (fun i => θ i.succ)) _)

/-- The finite-chain inequality in §2. The coefficient only uses the lengths
of the intervals, so the same lengths work through a perturbation of the edges. -/
theorem orientationDist_le_of_gap_chain {n : ℕ} (tile : Fin (n + 1) → UnitSquare)
    {U : Set Point} {p : Point} {r : ℝ}
    (gap : ∀ i : Fin n, FacingGap (tile i.castSucc) (tile i.succ) (disk p r ∩ U)) :
    orientationDist (tile 0).angle (tile (Fin.last n)).angle ≤
      (∑ i, 2 / (gap i).length ^ 2) * (localWaste U r p).toReal := by
  rw [Finset.sum_mul]
  exact (orientationDist_le_chain fun i => (tile i).angle).trans
    (Finset.sum_le_sum fun i _ => (gap i).orientationDist_le (localWaste_ne_top U r p))

end SquarePacking
