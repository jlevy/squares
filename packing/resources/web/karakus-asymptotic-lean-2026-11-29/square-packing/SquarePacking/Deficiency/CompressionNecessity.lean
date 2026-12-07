module

public import SquarePacking.Deficiency.ChordCounting
public import SquarePacking.Transport.SectionDefect
public import SquarePacking.WastedSpace.UniformWaste

/-! # Small-angle necessity for strict compression

A small-angle tile contributing a noncentral chord in the middle half of
an integer height interval has defective vertical phase throughout its
interior. Summing the lengths of its sections charges its inclination to
the product of the defective width and the row inclination budget.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

variable {ι : Type*} {a b : ℕ}

private theorem chordWeight_defect (P : Packing ι a b) (i : ι)
    (hw : (P.tile i).chordWeight b ≠ 0) {p : Point} (hp : p ∈ (P.tile i).openTile) :
    p.1 ∈ TransportDirection.vertical.defectiveSection P.gridCompletion p.2 (1 / 2) := by
  classical
  let q := P.tile i
  obtain ⟨ht, y, hy, hc, hl⟩ : q.inclination ≤ 1 / 16 ∧
      ∃ y ∈ middleHeights b, y ∉ q.chordBand ∧ 0 < q.chordLength y := by
    by_contra h
    exact hw (ite_eq_right h)
  obtain ⟨n, hn⟩ := q.exists_near_height_of_chord_off_band hc hl
  have hlift := q.abs_verticalLift_sub_center (q.openTile_subset_closedTile hp)
  let z := q.canonical.verticalLift p
  have hz : 1 / 8 ≤ integerDistance z := by
    have hfar := middleHeights_far_integer hy (round z + n)
    have he : y - ((round z + n : ℤ) : ℝ) = (y - n - (q.center.2 - 1 / 2)) +
        ((q.center.2 - 1 / 2) - z) + (z - round z) := by push_cast; ring
    rw [he] at hfar
    have hh : 1 / 4 ≤ (|y - n - (q.center.2 - 1 / 2)| + |(q.center.2 - 1 / 2) - z|) +
        |z - round z| := hfar.trans ((abs_add_le _ _).trans
          (add_le_add_left (abs_add_le _ _) _))
    rw [abs_sub_comm (y - n), abs_sub_comm (q.center.2 - 1 / 2) z] at hh
    change |z - (q.center.2 - 1 / 2)| ≤ q.inclination at hlift
    unfold integerDistance
    linarith
  have hcan :
      p ∈ (TransportDirection.vertical.sectionTile (P.gridCompletion (Sum.inl i))).openTile :=
    q.openTile_canonical.symm ▸ hp
  have hphase := TransportDirection.vertical.phase_on_interior P.gridCompletion
    P.gridCompletion_disjoint hcan
  have hcut : q.inclination ≤ slopeCutoffAngle := by
    unfold slopeCutoffAngle
    linarith [Real.two_le_pi]
  change (1 / 2 : ℝ) ≤ ‖TransportDirection.vertical.phase P.gridCompletion p - 1‖
  rw [hphase, ite_eq_left (show (P.gridCompletion (Sum.inl i)).inclination ≤ slopeCutoffAngle
    from hcut)]
  change 1 / 2 ≤ boundaryPhaseDefect z
  linarith [(boundaryPhaseDefect_bounds z).1]

/-- A uniform bound on defective section lengths controls the total charged inclination. -/
theorem Packing.sum_chordWeight_le [Fintype ι] (P : Packing ι a b) {B : ℝ} (hB : 0 ≤ B)
    (hwidth : ∀ y, volume (TransportDirection.vertical.defectiveSection P.gridCompletion y
      (1 / 2)) ≤ ENNReal.ofReal B) (hrow : Integrable (lineInclination P.gridCompletion Prod.snd)) :
    ∑ i, (P.tile i).chordWeight b ≤ (∫ y, lineInclination P.gridCompletion Prod.snd y) * B := by
  classical
  let β := lineInclination P.gridCompletion Prod.snd
  let w (i : ι) := (P.tile i).chordWeight b
  let F (y : ℝ) := ∑ i, w i * (P.tile i).chordLength y
  have hiF : Integrable F := integrable_finsetSum _ fun i _ =>
    (P.tile i).integrable_chordLength.const_mul _
  have hf : ∫ y, F y = ∑ i, w i := by
    simp only [F, integral_finsetSum _ (fun i _ => (P.tile i).integrable_chordLength.const_mul
      (w i)), integral_const_mul, UnitSquare.integral_chordLength, mul_one]
  have hpt (y : ℝ) : F y ≤ β y * B := by
    let s := Finset.univ.filter (fun i => w i ≠ 0 ∧ ((P.tile i).chordSection y).Nonempty)
    let D := TransportDirection.vertical.defectiveSection P.gridCompletion y (1 / 2)
    have hs {i : ι} (hi : i ∈ s) := (Finset.mem_filter.mp hi).2
    have hfin : volume D ≠ ⊤ := ((hwidth y).trans_lt ENNReal.ofReal_lt_top).ne
    have hlen := P.sum_chordLength_le_measure s y hfin fun i hi x hx =>
      chordWeight_defect P i (hs hi).1 (p := (x, y)) hx
    have hwβ (i : ι) (hi : i ∈ s) : w i ≤ β y := by
      obtain ⟨x, hx⟩ := (hs hi).2
      have h := inclination_le_lineInclination P.gridCompletion Prod.snd (i := Sum.inl i)
        (p := (x, y)) ((P.tile i).openTile_subset_closedTile hx)
      change _ ≤ β y at h
      dsimp only [w, UnitSquare.chordWeight]
      split <;> first | exact h | exact lineInclination_nonneg _ _ _
    have he : F y = ∑ i ∈ s, w i * (P.tile i).chordLength y := by
      apply (Finset.sum_subset (Finset.subset_univ s) _).symm
      intro i _ hi
      by_cases hw : w i = 0
      · rw [hw, zero_mul]
      · have hc : (P.tile i).chordSection y = ∅ := by
          apply not_nonempty_iff_eq_empty.mp
          exact fun hn => hi (Finset.mem_filter.mpr ⟨Finset.mem_univ _, hw, hn⟩)
        simp [UnitSquare.chordLength, hc]
    rw [he]
    calc
      _ ≤ ∑ i ∈ s, β y * (P.tile i).chordLength y := Finset.sum_le_sum fun i hi =>
        mul_le_mul_of_nonneg_right (hwβ i hi) ((P.tile i).chordLength_nonneg y)
      _ = _ := (Finset.mul_sum ..).symm
      _ ≤ β y * B := mul_le_mul_of_nonneg_left (hlen.trans
        ((ENNReal.toReal_mono ENNReal.ofReal_ne_top (hwidth y)).trans_eq
          (ENNReal.toReal_ofReal hB))) (lineInclination_nonneg _ _ _)
  have h := integral_mono hiF (hrow.mul_const B) hpt
  rwa [hf, integral_mul_const] at h

/-- The small-angle height bound holds uniformly over strictly compressed integer rectangles. -/
theorem exists_smallAngleNecessity : ∃ C K δ : ℝ, 0 < C ∧ 0 < K ∧ 0 < δ ∧
    SmallAngleNecessity C K δ := by
  obtain ⟨D, K, δ, hD, hK, hδ, hwidth⟩ := exists_phaseDefect_section_bound.{0}
    (by norm_num : (0 : ℝ) < 1 / 2)
  obtain ⟨L, hL, hrow⟩ := exists_lineInclination_budget.{0}
  obtain ⟨A, hA, hang⟩ := exists_packing_angularEnergy_bound.{0}
  let C := 2 * (1 + 257 * A + 2 * L * D)
  refine ⟨C, K, δ, by dsimp [C]; positivity, zero_lt_one.trans_le hK, hδ, ?_⟩
  intro a b n _ hb P hc t ht htδ
  let E := P.waste
  let S := P.smallAngleEnergy (K * t)
  have hE : 1 ≤ E := P.one_le_waste_of_strictlyCompressed hb hc
  have hE₀ : 0 ≤ E := zero_le_one.trans hE
  have hS : 0 ≤ S := P.smallAngleEnergy_nonneg _
  have hw := P.volume_gridCompletion_uncovered
  have hfin := hw ▸ ENNReal.ofReal_ne_top (r := P.waste)
  obtain ⟨_, hi, hbudget⟩ := hrow _ P.gridCompletion P.gridCompletion_disjoint (rect a b)
    (isCompact_Icc.prod isCompact_Icc) P.gridCompletion_tilted hfin
  rw [hw, ENNReal.toReal_ofReal hE₀] at hbudget
  have hβ : (∫ y, lineInclination P.gridCompletion Prod.snd y) ≤ L * E :=
    (le_add_of_nonneg_left (integral_nonneg fun x => lineInclination_nonneg _ _ x)).trans hbudget
  have hB : 0 ≤ D * (E / t + S) := by positivity
  have hwgt := (P.sum_chordWeight_le hB (hwidth _ P .vertical ht htδ) hi).trans
    (mul_le_mul_of_nonneg_right hβ hB)
  have hheight := P.height_le_chordWeight hc
  have henergy : P.angularEnergy ≤ A * E ^ 2 := hang _ P
  have hlow : E ≤ E ^ 2 := by nlinarith [mul_nonneg hE₀ (sub_nonneg.mpr hE)]
  let Z := E ^ 2 + E ^ 2 / t + E * S
  have h₁ : E ^ 2 ≤ Z := by
    dsimp [Z]
    linarith [div_nonneg (sq_nonneg E) ht.le, mul_nonneg hE₀ hS]
  have h₂ : E * (E / t + S) ≤ Z := by
    dsimp [Z]
    nlinarith only [sq_nonneg E, show E * (E / t + S) = E ^ 2 / t + E * S by ring]
  change (b : ℝ) ≤ C * Z
  calc
    _ ≤ 2 * (E ^ 2 + 257 * (A * E ^ 2) + 2 * (L * E * (D * (E / t + S)))) := by
      linarith
    _ = 2 * (E ^ 2 + 257 * A * E ^ 2 + 2 * L * D * (E * (E / t + S))) := by ring
    _ ≤ 2 * (Z + 257 * A * Z + 2 * L * D * Z) := by gcongr
    _ = _ := by dsimp [C]; ring

end SquarePacking
