module

public import SquarePacking.Transport.GridPhase
public import SquarePacking.Geometry.RealExteriorGrid
import Mathlib.Algebra.Order.Round
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds

/-! # The uniform real-side wasted-area target

The boundary phase cost and sharp real-rectangle rigidity imply the uniform
bound in §8. The pinwheel completion supplies the coarse energy estimate
unconditionally, including at zero waste.
-/

@[expose] public section
noncomputable section

namespace SquarePacking

/-- Distance to the nearest integer, denoted by double bars in the draft. -/
def integerDistance (x : ℝ) : ℝ := |x - round x|

theorem integerDistance_le (x : ℝ) (z : ℤ) : integerDistance x ≤ |x - z| := round_le x z

def boundaryPhaseDefect (x : ℝ) : ℝ := ‖gridPhase x - 1‖

private theorem gridPhase_sub_integer (x : ℝ) (n : ℤ) : gridPhase (x - n) = gridPhase x := by
  have hp : Function.Periodic gridPhase 1 := fun y => by
    simpa only [add_sub_cancel_right] using (gridPhase_sub_one (y + 1)).symm
  simpa [sub_eq_add_neg] using hp.int_mul (-n) x

theorem boundaryPhaseDefect_eq (x : ℝ) :
    boundaryPhaseDefect x = 2 * Real.sin (Real.pi * integerDistance x) := by
  let y := x - (round x : ℝ)
  have hy : |Real.pi * y| ≤ Real.pi := by
    rw [abs_mul, abs_of_pos Real.pi_pos]
    exact mul_le_of_le_one_right Real.pi_pos.le ((abs_sub_round x).trans (by norm_num))
  rw [boundaryPhaseDefect, ← gridPhase_sub_integer x (round x), gridPhase, Circle.coe_exp,
    mul_comm _ Complex.I, Complex.norm_exp_I_mul_ofReal_sub_one, Real.norm_eq_abs, abs_mul]
  change |(2 : ℝ)| * |Real.sin (2 * Real.pi * y / 2)| = _
  rw [abs_of_nonneg (by norm_num : 0 ≤ (2 : ℝ)), show 2 * Real.pi * y / 2 = Real.pi * y by ring,
    Real.abs_sin_eq_sin_abs_of_abs_le_pi hy, abs_mul, abs_of_pos Real.pi_pos]
  rfl

theorem boundaryPhaseDefect_bounds (x : ℝ) :
    4 * integerDistance x ≤ boundaryPhaseDefect x ∧ boundaryPhaseDefect x ≤ 2 := by
  rw [boundaryPhaseDefect_eq]
  have h := Real.mul_le_sin (x := Real.pi * integerDistance x)
    (mul_nonneg Real.pi_pos.le (abs_nonneg _)) (by
      rw [div_eq_mul_inv]
      apply mul_le_mul_of_nonneg_left _ Real.pi_pos.le
      simpa only [integerDistance, one_div] using abs_sub_round x)
  rw [show 2 / Real.pi * (Real.pi * integerDistance x) = 2 * integerDistance x by
    field_simp] at h
  constructor <;> linarith [Real.sin_le_one (Real.pi * integerDistance x)]

def rectangleBoundaryDefect (a b : ℝ) : ℝ := max (a * integerDistance b) (b * integerDistance a)

def minimumRectWaste (a b : ℝ) : ℝ := a * b - packingNumber a b

@[simp] theorem minimumRectWaste_self (x : ℝ) : minimumRectWaste x x = minimumWaste x := rfl

/-- Uniform boundary phase costs in both directions, with the fractional part in the
exceptional-label term as in the boundary phase cost lemma. -/
def BoundaryPhaseCost (C C₁ δ : ℝ) : Prop :=
  ∀ {a b : ℝ} {n : ℕ}, 0 < a → 0 < b → ∀ P : Packing (Fin n) a b, ∀ t, 0 < t → t ≤ δ →
    a * boundaryPhaseDefect b ≤ C * (boundaryPhaseDefect b * P.waste / t + P.waste +
      P.smallAngleEnergy (C₁ * t)) ∧
    b * boundaryPhaseDefect a ≤ C * (boundaryPhaseDefect a * P.waste / t + P.waste +
      P.smallAngleEnergy (C₁ * t))

/-- The uniform boundary estimate before taking the minimum over packings. -/
theorem rectangleBoundaryDefect_of_rigidity {C C₁ δ A : ℝ} (hC : 0 < C) (hC₁ : 0 < C₁)
    (hδ : 0 < δ) (hB : BoundaryPhaseCost C C₁ δ)
    (hR : RealRectangleRigidity A) :
    ∃ B > (0 : ℝ), ∀ {a b : ℝ} {n : ℕ}, 0 < a → 0 < b → ∀ P : Packing (Fin n) a b,
      rectangleBoundaryDefect a b ≤ B * (P.waste + P.waste ^ (5 / 3 : ℝ)) := by
  let m := min δ (1 / C₁)
  have hm : 0 < m := lt_min hδ (by positivity)
  obtain ⟨M, _, hcoarse⟩ := exists_realPacking_angularEnergy_bound.{0}
  let S := max 0 (max M A)
  let B := C * (2 / m + 1 + S)
  have hS : 0 ≤ S := le_max_left ..
  have hM : M ≤ S := (le_max_left M A).trans (le_max_right ..)
  have hA : A ≤ S := (le_max_right M A).trans (le_max_right ..)
  have hpos : 0 < B := by dsimp only [B]; positivity
  refine ⟨B, hpos, fun {a b n} ha hb P => ?_⟩
  let E := P.waste
  have hE : 0 ≤ E := P.waste_nonneg ha.le hb.le
  have hpow := Real.rpow_nonneg hE (5 / 3 : ℝ)
  have hcost (t : ℝ) (ht : 0 < t) (ht' : t ≤ δ) :
      rectangleBoundaryDefect a b ≤ C * (2 * (E / t) + E + P.smallAngleEnergy (C₁ * t)) := by
    obtain ⟨hx, hy⟩ := hB ha hb P t ht ht'
    have axis (s v : ℝ) (hs : 0 ≤ s) (h : s * boundaryPhaseDefect v ≤
        C * (boundaryPhaseDefect v * E / t + E + P.smallAngleEnergy (C₁ * t))) :
        s * integerDistance v ≤ C * (2 * (E / t) + E + P.smallAngleEnergy (C₁ * t)) := by
      obtain ⟨hlo, hhi⟩ := boundaryPhaseDefect_bounds v
      have hdist : 0 ≤ integerDistance v := abs_nonneg _
      refine (mul_le_mul_of_nonneg_left (by linarith : integerDistance v ≤ boundaryPhaseDefect v)
        hs).trans (h.trans ?_)
      rw [mul_div_assoc]
      gcongr
    exact max_le (axis a b ha.le hx) (axis b a hb.le hy)
  by_cases hsmall : E ≤ 1
  · have he : P.smallAngleEnergy (C₁ * m) ≤ S * E := calc
      _ ≤ P.angularEnergy := P.smallAngleEnergy_le _
      _ ≤ M * E ^ 2 := hcoarse (Fin n) P ha.le hb.le
      _ ≤ S * E := mul_le_mul hM (by nlinarith) (sq_nonneg _) hS
    calc
      _ ≤ C * (2 * (E / m) + E + P.smallAngleEnergy (C₁ * m)) := hcost m hm (min_le_left ..)
      _ ≤ C * (2 * (E / m) + E + S * E) := by gcongr
      _ = B * E := by dsimp [B]; ring
      _ ≤ _ := mul_le_mul_of_nonneg_left (le_add_of_nonneg_right hpow) hpos.le
  · have hlarge := le_of_not_ge hsmall
    let u := E ^ (-(2 / 3) : ℝ)
    obtain ⟨ht, ht', hcut⟩ := energy_cutoff_admissible hlarge hC₁ hδ
    have he := (P.monotone_smallAngleEnergy hcut).trans (hR ha hb P hlarge)
    have hlin : E ≤ E ^ (5 / 3 : ℝ) := by
      simpa using Real.rpow_le_rpow_of_exponent_le hlarge (by norm_num : (1 : ℝ) ≤ 5 / 3)
    calc
      _ ≤ C * (2 * (E / (m * u)) + E + P.smallAngleEnergy (C₁ * (m * u))) :=
        hcost (m * u) ht ht'
      _ ≤ C * (2 * ((1 / m) * E ^ (5 / 3 : ℝ)) + E ^ (5 / 3 : ℝ) + S * E ^ (5 / 3 : ℝ)) := by
        rw [div_energy_cutoff (zero_lt_one.trans_le hlarge)]
        gcongr
        exact he.trans (mul_le_mul_of_nonneg_right hA hpow)
      _ = B * E ^ (5 / 3 : ℝ) := by dsimp [B]; ring
      _ ≤ _ := mul_le_mul_of_nonneg_left (le_add_of_nonneg_left hE) hpos.le

/-- Invert a boundary-defect bound at small and large waste and take the optimal packing. -/
theorem uniformWaste_of_defect_bound {B q : ℝ} (hBpos : 0 < B) (hq : 1 ≤ q)
    (h : ∀ {a b : ℝ} {n : ℕ}, 0 < a → 0 < b → ∀ P : Packing (Fin n) a b,
      rectangleBoundaryDefect a b ≤ B * (P.waste + P.waste ^ q)) :
    ∃ c > (0 : ℝ), (∀ a b : ℝ, 0 < a → 0 < b →
      c * min (rectangleBoundaryDefect a b) ((rectangleBoundaryDefect a b) ^ q⁻¹) ≤
        minimumRectWaste a b) ∧
      ∀ x : ℝ, 0 < x → c * min (x * integerDistance x) ((x * integerDistance x) ^ q⁻¹) ≤
        minimumWaste x := by
  have hq₀ : 0 < q := zero_lt_one.trans_le hq
  let D := 2 * B
  have hD : 0 < D := by dsimp [D]; positivity
  let c := min D⁻¹ (D ^ q⁻¹)⁻¹
  have hc : 0 < c := lt_min (by positivity) (by positivity)
  suffices rect : ∀ a b : ℝ, 0 < a → 0 < b →
      c * min (rectangleBoundaryDefect a b) ((rectangleBoundaryDefect a b) ^ q⁻¹) ≤
        minimumRectWaste a b by
    exact ⟨c, hc, rect, fun x hx => by simpa [rectangleBoundaryDefect] using rect x x hx hx⟩
  intro a b ha hb
  obtain ⟨P⟩ := packingNumber_attained a b
  let E := P.waste
  let p := rectangleBoundaryDefect a b
  have hp : 0 ≤ p := (mul_nonneg ha.le (abs_nonneg _)).trans (le_max_left ..)
  have hE := P.waste_nonneg ha.le hb.le
  have he : p ≤ B * (E + E ^ q) := h ha hb P
  change c * min p (p ^ q⁻¹) ≤ a * b - _
  have hopt : a * b - (packingNumber a b : ℝ) = E := by simp [E, Packing.waste]
  rw [hopt]
  by_cases hsmall : E ≤ 1
  · have hpow : E ^ q ≤ E := Real.rpow_le_self_of_le_one hE hsmall hq
    have hlow : p ≤ D * E := he.trans (by
      dsimp [D]; linarith [mul_le_mul_of_nonneg_left hpow hBpos.le])
    calc
      _ ≤ D⁻¹ * p := mul_le_mul (min_le_left ..) (min_le_left ..)
        (le_min hp (Real.rpow_nonneg hp _)) (inv_nonneg.mpr hD.le)
      _ ≤ _ := by rw [inv_mul_eq_div, div_le_iff₀ hD, mul_comm E]; exact hlow
  · have hlarge := le_of_not_ge hsmall
    have hlin : E ≤ E ^ q := by
      simpa using Real.rpow_le_rpow_of_exponent_le hlarge hq
    have hhigh : p ≤ D * E ^ q :=
      he.trans (by dsimp [D]; nlinarith [mul_le_mul_of_nonneg_left hlin hBpos.le])
    have hr := Real.rpow_le_rpow hp hhigh (inv_nonneg.mpr hq₀.le)
    rw [Real.mul_rpow hD.le (Real.rpow_nonneg hE _), ← Real.rpow_mul hE,
      mul_inv_cancel₀ hq₀.ne', Real.rpow_one] at hr
    calc
      _ ≤ (D ^ q⁻¹)⁻¹ * p ^ q⁻¹ := mul_le_mul (min_le_right ..) (min_le_right ..)
        (le_min hp (Real.rpow_nonneg hp _)) (by positivity)
      _ ≤ _ := by rw [inv_mul_eq_div, div_le_iff₀ (Real.rpow_pos_of_pos hD _), mul_comm E]; exact hr

/-- The real-rectangle bound and its square specialization with one absolute constant. -/
theorem uniformWaste_of_boundary_cost_and_rigidity {C C₁ δ A : ℝ}
    (hC : 0 < C) (hC₁ : 0 < C₁) (hδ : 0 < δ)
    (hB : BoundaryPhaseCost C C₁ δ) (hR : RealRectangleRigidity A) :
    ∃ c > (0 : ℝ), (∀ a b : ℝ, 0 < a → 0 < b →
      c * min (rectangleBoundaryDefect a b) ((rectangleBoundaryDefect a b) ^ (3 / 5 : ℝ)) ≤
        minimumRectWaste a b) ∧
      ∀ x : ℝ, 0 < x → c * min (x * integerDistance x) ((x * integerDistance x) ^ (3 / 5 : ℝ)) ≤
        minimumWaste x := by
  obtain ⟨B, hpos, h⟩ := rectangleBoundaryDefect_of_rigidity hC hC₁ hδ hB hR
  simpa only [show (5 / 3 : ℝ)⁻¹ = 3 / 5 by norm_num] using
    uniformWaste_of_defect_bound hpos (by norm_num : (1 : ℝ) ≤ 5 / 3) h

end SquarePacking
