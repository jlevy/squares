module

public import SquarePacking.Geometry.Basic
public import Mathlib.Analysis.SpecialFunctions.Pow.Real
public import Mathlib.Analysis.SpecialFunctions.Trigonometric.Angle
public import Mathlib.MeasureTheory.Integral.Prod
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
import Mathlib.Tactic.GCongr
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Inclination and angular energy

Tile interiors define the energy density pointwise, including at shared edges.
The small-angle rigidity statements use the same energy on integer and real rectangles.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory

namespace SquarePacking

/-- The affine gap between two facing edges bounds their slope difference
linearly (§2, local orientation lemma). Only its endpoint values are needed. -/
theorem affine_gap_area {length intercept slope : ℝ} (hL : 0 ≤ length)
    (h₀ : 0 ≤ intercept) (h₁ : 0 ≤ intercept + slope * length) :
    length ^ 2 * |slope| / 2 ≤ ∫ x in (0 : ℝ)..length, intercept + slope * x := by
  have hlin : IntervalIntegrable (fun x : ℝ => slope * x) volume 0 length :=
    (continuous_const.mul continuous_id).intervalIntegrable ..
  rw [intervalIntegral.integral_add (f := fun _ : ℝ => intercept) intervalIntegrable_const hlin,
    intervalIntegral.integral_const,
    intervalIntegral.integral_const_mul, integral_id]
  simp only [sub_zero, zero_pow (by decide : 2 ≠ 0), smul_eq_mul]
  rcases le_or_gt 0 slope with hs | hs
  · rw [abs_of_nonneg hs]
    nlinarith [mul_nonneg hL h₀]
  · rw [abs_of_neg hs]
    nlinarith [mul_nonneg hL h₁]

/-- Unsigned angle to the nearest grid direction. Multiplying by four converts
the quarter-turn period of a square to the full period of `Real.Angle`. -/
def UnitSquare.inclination (q : UnitSquare) : ℝ :=
  |((4 * q.angle : ℝ) : Real.Angle).toReal| / 4

theorem UnitSquare.inclination_nonneg (q : UnitSquare) : 0 ≤ q.inclination := by
  unfold inclination
  positivity

theorem UnitSquare.inclination_le (q : UnitSquare) : q.inclination ≤ Real.pi / 4 := by
  unfold inclination
  gcongr
  exact Real.Angle.abs_toReal_le_pi _

theorem UnitSquare.inclination_add_quarter_turn (q : UnitSquare) :
    ({q with angle := q.angle + Real.pi / 2}).inclination = q.inclination := by
  simp only [inclination, show 4 * (q.angle + Real.pi / 2) = 4 * q.angle + 2 * Real.pi by ring,
    Real.Angle.coe_add, Real.Angle.coe_two_pi, add_zero]

namespace Packing

variable {ι : Type*} [Fintype ι] {a b : ℝ}

def angularEnergy (P : Packing ι a b) : ℝ := ∑ i, (P.tile i).inclination ^ 2

def smallAngleEnergy (P : Packing ι a b) (t : ℝ) : ℝ :=
  ∑ i, if (P.tile i).inclination ≤ t then (P.tile i).inclination ^ 2 else 0

theorem smallAngleEnergy_nonneg (P : Packing ι a b) (t : ℝ) : 0 ≤ P.smallAngleEnergy t :=
  Finset.sum_nonneg fun _ _ => by split <;> positivity

theorem smallAngleEnergy_le (P : Packing ι a b) (t : ℝ) :
    P.smallAngleEnergy t ≤ P.angularEnergy := by
  apply Finset.sum_le_sum
  intro i _
  split_ifs <;> first | rfl | positivity

theorem monotone_smallAngleEnergy (P : Packing ι a b) : Monotone P.smallAngleEnergy := by
  intro s t h
  apply Finset.sum_le_sum
  intro i _
  split_ifs <;> first | rfl | positivity | grind

/-- Spread each tile's weight uniformly on its interior, with zero weight
on shared boundaries and in gaps. -/
def weightDensity (P : Packing ι a b) (weight : ι → ℝ) (p : Point) : ℝ :=
  ∑ i, (P.tile i).openTile.indicator (fun _ => weight i) p

theorem weightDensity_of_mem (P : Packing ι a b) (weight : ι → ℝ) {i : ι} {p : Point}
    (hi : p ∈ (P.tile i).openTile) : P.weightDensity weight p = weight i := by
  classical
  unfold weightDensity
  rw [Finset.sum_eq_single i, indicator_of_mem hi]
  · intro j _ hji
    exact indicator_of_notMem (fun hj => Set.disjoint_left.mp (P.disjoint hji) hj hi) _
  · simp

theorem weightDensity_of_outside (P : Packing ι a b) (weight : ι → ℝ) {p : Point}
    (h : ∀ i, p ∉ (P.tile i).openTile) : P.weightDensity weight p = 0 := by
  simp [weightDensity, indicator_of_notMem, h]

private theorem integrable_tile_weight (q : UnitSquare) (c : ℝ) :
    Integrable (q.openTile.indicator fun _ => c) volume :=
  (integrable_indicator_iff q.isOpen_openTile.measurableSet).mpr (integrableOn_const (by simp))

theorem integrable_weightDensity (P : Packing ι a b) (weight : ι → ℝ) :
    Integrable (P.weightDensity weight) volume :=
  integrable_finsetSum _ fun i _ => integrable_tile_weight (P.tile i) (weight i)

theorem integral_weightDensity (P : Packing ι a b) (weight : ι → ℝ) :
    ∫ p, P.weightDensity weight p = ∑ i, weight i := by
  unfold weightDensity
  rw [integral_finsetSum _ (fun i _ => integrable_tile_weight (P.tile i) (weight i))]
  simp [integral_indicator_const _ (UnitSquare.isOpen_openTile _).measurableSet, measureReal_def]

/-- Physical small-angle energy density, before the rescaling in §4. -/
def smallAngleDensity (P : Packing ι a b) (t : ℝ) : Point → ℝ :=
  P.weightDensity fun i => if (P.tile i).inclination ≤ t then (P.tile i).inclination ^ 2 else 0

theorem integral_smallAngleDensity (P : Packing ι a b) (t : ℝ) :
    ∫ p, P.smallAngleDensity t p = P.smallAngleEnergy t :=
  P.integral_weightDensity _

theorem smallAngleDensity_le (P : Packing ι a b) (t : ℝ) (p : Point) :
    P.smallAngleDensity t p ≤ t ^ 2 := by
  unfold smallAngleDensity
  by_cases h : ∃ i, p ∈ (P.tile i).openTile
  · obtain ⟨i, hi⟩ := h
    rw [P.weightDensity_of_mem _ hi]
    split_ifs <;> first | positivity | gcongr; exact (P.tile i).inclination_nonneg
  · push Not at h
    rw [P.weightDensity_of_outside _ h]
    positivity

/-- The product of the integrated column and row bounds controls the total
angular energy (§2). Neither projection needs bounded support. -/
theorem angularEnergy_le_projection_product (P : Packing ι a b) (column row : ℝ → ℝ)
    (hc : Integrable column) (hr : Integrable row)
    (hc₀ : ∀ x, 0 ≤ column x) (hr₀ : ∀ y, 0 ≤ row y)
    (hcol : ∀ i (p : Point), p ∈ (P.tile i).openTile → (P.tile i).inclination ≤ column p.1)
    (hrow : ∀ i (p : Point), p ∈ (P.tile i).openTile → (P.tile i).inclination ≤ row p.2) :
    P.angularEnergy ≤ (∫ x, column x) * ∫ y, row y := by
  let w (i : ι) := (P.tile i).inclination ^ 2
  calc
    P.angularEnergy = ∫ p, P.weightDensity w p := (P.integral_weightDensity w).symm
    _ ≤ ∫ p : Point, column p.1 * row p.2 := by
      apply integral_mono (P.integrable_weightDensity w) (hc.mul_prod hr)
      intro p
      by_cases h : ∃ i, p ∈ (P.tile i).openTile
      · obtain ⟨i, hi⟩ := h
        rw [P.weightDensity_of_mem _ hi]
        exact (sq _).trans_le (mul_le_mul (hcol i p hi) (hrow i p hi)
          (P.tile i).inclination_nonneg (hc₀ _))
      · push Not at h
        rw [P.weightDensity_of_outside _ h]
        exact mul_nonneg (hc₀ _) (hr₀ _)
    _ = _ := integral_prod_mul column row

end Packing

/-- Small-angle rigidity in an integer rectangle (Proposition 3). -/
def SmallAngleRigidity (K : ℝ) : Prop :=
  ∀ {a b n : ℕ} (P : Packing (Fin n) a b), 1 ≤ P.waste →
    P.smallAngleEnergy (P.waste ^ (-(2 / 3) : ℝ)) ≤ K * P.waste ^ (5 / 3 : ℝ)

/-- The sharp small-angle estimate for a real rectangle with waste at least one. -/
def RealRectangleRigidity (A : ℝ) : Prop :=
  ∀ {a b : ℝ} {n : ℕ}, 0 < a → 0 < b → ∀ P : Packing (Fin n) a b,
    1 ≤ P.waste → P.smallAngleEnergy (P.waste ^ (-(2 / 3) : ℝ)) ≤ A * P.waste ^ (5 / 3 : ℝ)

theorem RealRectangleRigidity.integer {A : ℝ} (h : RealRectangleRigidity A) :
    SmallAngleRigidity A := by
  intro a b n P hE
  have hab : (0 : ℝ) < (a : ℝ) * b := by
    have hw : 1 ≤ (a : ℝ) * b - n := by simpa [Packing.waste] using hE
    linarith [Nat.cast_nonneg (α := ℝ) n]
  obtain ⟨ha, hb⟩ | ⟨ha, _⟩ := mul_pos_iff.mp hab
  · exact h ha hb P hE
  exact (ha.not_ge (Nat.cast_nonneg a)).elim

theorem div_energy_cutoff {E : ℝ} (hE : 0 < E) (c : ℝ) :
    E / (c * E ^ (-(2 / 3) : ℝ)) = (1 / c) * E ^ (5 / 3 : ℝ) := by
  rw [show (5 / 3 : ℝ) = 1 + 2 / 3 by norm_num, Real.rpow_add hE, Real.rpow_one,
    Real.rpow_neg hE.le]
  simp [div_eq_mul_inv, mul_comm, mul_left_comm]

/-- The same cost threshold fits the transport range and the angular rigidity cutoff. -/
theorem energy_cutoff_admissible {E C₁ cutoff : ℝ}
    (hE : 1 ≤ E) (hC₁ : 0 < C₁) (hcutoff : 0 < cutoff) :
    let c := min cutoff (1 / C₁)
    let u := E ^ (-(2 / 3) : ℝ)
    0 < c * u ∧ c * u ≤ cutoff ∧ C₁ * (c * u) ≤ u := by
  let c := min cutoff (1 / C₁)
  let u := E ^ (-(2 / 3) : ℝ)
  have hc : 0 < c := lt_min hcutoff (by positivity)
  have hu : 0 < u := Real.rpow_pos_of_pos (zero_lt_one.trans_le hE) _
  have hu₁ : u ≤ 1 := Real.rpow_le_one_of_one_le_of_nonpos hE (by norm_num)
  have hc₁ : C₁ * c ≤ 1 := by
    calc
      _ ≤ C₁ * (1 / C₁) := by gcongr; exact min_le_right ..
      _ = 1 := by field_simp
  refine ⟨mul_pos hc hu, (mul_le_of_le_one_right hc.le hu₁).trans (min_le_left ..), ?_⟩
  change C₁ * (c * u) ≤ u
  rw [← mul_assoc]
  exact mul_le_of_le_one_left hu.le hc₁

end SquarePacking
