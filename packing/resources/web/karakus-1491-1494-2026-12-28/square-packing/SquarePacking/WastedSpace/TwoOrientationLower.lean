module

public import SquarePacking.WastedSpace.BoundedTilt.Energy
public import SquarePacking.WastedSpace.Chords
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # The lower bound for two freely chosen orientations
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking.WastedSpace

/-- For every tile, its inclination times the boundary defect costs waste. -/
theorem two_orientation_tilt :
    ∃ c > (0 : ℝ), ∀ {L : ℝ} {n : ℕ} (P : Packing (Fin n) L L),
      1 ≤ L → P.UsesAtMost 2 →
      ∀ i, c * (L * integerDistance L) * (P.tile i).inclination ≤ P.waste := by
  obtain ⟨c,hc,base⟩ := Chords.two_angle_chord
  refine ⟨c,hc,?_⟩
  intro L n P hl h i
  obtain ⟨k,r,eq,hr,hr',dist⟩ := Chords.offset hl
  have h₁ := dist.trans_le (min_le_left ..)
  have h₂ := dist.trans_le (min_le_right ..)
  apply le_trans _ (base P hl eq hr hr' h i)
  rw [← mul_assoc, mul_assoc (c * L), mul_comm (integerDistance L)]
  apply mul_le_mul_of_nonneg_left _ (mul_nonneg hc.le (zero_le_one.trans hl))
  have hi := (P.tile i).inclination_nonneg
  refine le_min ((mul_le_of_le_one_left (show 0 ≤ integerDistance L from abs_nonneg _)
    (by linarith [(P.tile i).inclination_le,Real.pi_lt_four])).trans h₁)
    (mul_le_mul_of_nonneg_left h₂ hi)

/-- Either the waste is already linear in p, or a tilt cap of order E/p
bounds p by O(E + E³/p). In the latter case p² is at most a constant times E³. -/
theorem BoundedTilt.defect_interpolation {c B δ : ℝ} (hc : 0 < c) (hB : 0 < B) (hd : 0 < δ) :
    ∃ D > (0 : ℝ), ∀ {p E : ℝ}, 0 ≤ p → 0 ≤ E →
      (∀ t : ℝ, 0 < t → t ≤ δ → E ≤ c * p * t → p ≤ B * (E + t * E ^ 2)) →
      min p (p ^ (2 / 3 : ℝ)) ≤ D * E := by
  have u : 0 < 1 / (c * δ) := by positivity
  have v : 0 < 2 * B / c := by positivity
  let D := 1 + 1 / (c * δ) + 2 * B + 2 * B / c
  have D₁ : 1 ≤ D := by dsimp [D]; linarith
  have Dp := zero_lt_one.trans_le D₁
  refine ⟨D,Dp,?_⟩
  intro p E hp he estimate
  by_cases easy : p ≤ D * E
  · exact (min_le_left ..).trans easy
  have ppos : 0 < p := (mul_nonneg Dp.le he).trans_lt (lt_of_not_ge easy)
  have pos : 0 < E := by
    by_contra! h
    have q := estimate δ hd le_rfl (h.trans (by positivity))
    rw [le_antisymm h he] at q
    simp at q
    linarith
  have Dδ : 1 / (c * δ) ≤ D := by dsimp [D]; linarith
  have DB : 2 * B ≤ D := by dsimp [D]; linarith
  have small := (mul_le_mul_of_nonneg_right Dδ he).trans (le_of_not_ge easy)
  have tiny := (mul_le_mul_of_nonneg_right DB he).trans (le_of_not_ge easy)
  have hδ : E / (c * p) ≤ δ := by
    rw [div_mul_eq_mul_div,one_mul] at small
    apply (div_le_iff₀ (by positivity : 0 < c * p)).mpr
    linarith only [(div_le_iff₀ (by positivity : 0 < c * δ)).mp small]
  have q := estimate (E / (c * p)) (by positivity) hδ (by field_simp; exact le_rfl)
  have hp₂ : p ^ 2 ≤ 2 * B / c * E ^ 3 := by
    have q' := mul_le_mul_of_nonneg_right q hp
    rw [show B * (E + E / (c * p) * E ^ 2) * p =
      B * E * p + B / c * E ^ 3 by field_simp] at q'
    rw [show 2 * B / c = 2 * (B / c) by ring]
    linarith only [q',mul_le_mul_of_nonneg_right tiny hp]
  apply (min_le_right ..).trans
  apply le_of_pow_le_pow_left₀ (by decide : (3 : ℕ) ≠ 0) (mul_nonneg Dp.le he)
  rw [← Real.rpow_mul_natCast hp, show (2/3 : ℝ) * (3 : ℕ) = 2 by norm_num,
    Real.rpow_two, mul_pow]
  have h3 : 2 * B / c ≤ D := by dsimp [D]; linarith
  exact hp₂.trans (mul_le_mul_of_nonneg_right
    (h3.trans (le_self_pow₀ D₁ (by decide))) (by positivity))


/-- A uniform lower bound in terms of p = L dist(L, ℤ). -/
theorem two_orientation_lower :
    ∃ c > (0 : ℝ), ∀ {L : ℝ}, 1 ≤ L →
      let p := L * integerDistance L
      c * min p (p ^ (2 / 3 : ℝ)) ≤ orientationWaste 2 L := by
  obtain ⟨c,hc,tilt⟩ := two_orientation_tilt
  obtain ⟨B,hB,δ,hd,defect⟩ := BoundedTilt.exists_defect_bound
  obtain ⟨D,hD,bound⟩ := BoundedTilt.defect_interpolation hc hB hd
  refine ⟨1 / D,by positivity,?_⟩
  intro L hl p
  have lp := zero_le_one.trans hl
  have hp : 0 ≤ p := mul_nonneg lp (abs_nonneg _)
  obtain ⟨P,h⟩ := orientationPackingNumber_attained 2 L
  rw [div_mul_eq_mul_div,one_mul,div_le_iff₀ hD,mul_comm (orientationWaste 2 L)]
  rcases hp.eq_or_lt with hz | hpos
  · apply (min_le_left ..).trans
    rw [← hz]
    simpa [orientationWaste,Packing.waste] using mul_nonneg hD.le (P.waste_nonneg lp lp)
  have q := bound hp (P.waste_nonneg lp lp) (fun t ht hδ small =>
    defect P hl ht hδ (fun i => le_of_mul_le_mul_left ((tilt P hl h i).trans small)
      (mul_pos hc hpos)))
  simpa [orientationWaste,Packing.waste] using q

/-- The sharp two-orientation order away from the integers. The lower
constant is uniform in both freely chosen signed angles. -/
theorem two_orientation_two_thirds :
    ∃ c > (0 : ℝ), ∀ {δ L : ℝ}, 0 < δ → 1 / δ ≤ L → 4000000 ^ 3 ≤ L →
      δ ≤ integerDistance L →
      c * δ ^ (2 / 3 : ℝ) * L ^ (2 / 3 : ℝ) ≤ orientationWaste 2 L ∧
      orientationWaste 2 L ≤ 36 * L ^ (2 / 3 : ℝ) := by
  obtain ⟨c,hc,lower⟩ := two_orientation_lower
  refine ⟨c,hc,?_⟩
  intro δ L hd hδ hl dist
  refine ⟨?_,two_orientation_upper hl⟩
  have lp := (one_div_pos.mpr hd).trans_le hδ
  have h := mul_le_mul_of_nonneg_left dist lp.le
  have h₁ := ((div_le_iff₀ hd).mp hδ).trans h
  have q := lower (show 1 ≤ L by linarith)
  dsimp only at q
  rw [min_eq_right (Real.rpow_le_self_of_one_le h₁ (by norm_num))] at q
  rw [mul_assoc, ← Real.mul_rpow hd.le lp.le, mul_comm δ L]
  exact (mul_le_mul_of_nonneg_left
    (Real.rpow_le_rpow (mul_pos lp hd).le h (by norm_num)) hc.le).trans q

end SquarePacking.WastedSpace
