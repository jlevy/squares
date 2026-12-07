module

public import SquarePacking.Deficiency.ChordGeometry
public import SquarePacking.Deficiency.Compression

/-! # Counting chords in a strictly compressed integer rectangle

On each horizontal section at most $a-1$ tiles can contribute a central
chord. Integration over the middle halves of the unit height intervals charges
the missing unit either to waste, angular energy, or the inclinations of tiles
meeting one of those sections outside their central band.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

def middleHeights (b : ℕ) : Set ℝ :=
  ⋃ j : Fin b, Icc ((j.val : ℝ) + 1 / 4) ((j.val : ℝ) + 3 / 4)

theorem measurableSet_middleHeights (b : ℕ) : MeasurableSet (middleHeights b) :=
  MeasurableSet.iUnion fun _ => measurableSet_Icc

theorem middleHeights_subset (b : ℕ) : middleHeights b ⊆ Icc 0 (b : ℝ) := by
  intro y hy
  obtain ⟨j, hlo, hhi⟩ := mem_iUnion.mp hy
  have hj : (j.val : ℝ) + 1 ≤ b := by exact_mod_cast j.isLt
  exact ⟨by linarith [Nat.cast_nonneg (α := ℝ) j.val], by linarith⟩

theorem measureReal_middleHeights (b : ℕ) : volume.real (middleHeights b) = b / 2 := by
  let I (j : Fin b) := Icc ((j.val : ℝ) + 1 / 4) ((j.val : ℝ) + 3 / 4)
  have hd {i j : Fin b} (h : i < j) : Disjoint (I i) (I j) := by
    have h' : (i.val : ℝ) + 1 ≤ j.val := by exact_mod_cast h
    exact Set.disjoint_left.mpr fun x hi hj =>
      (show ¬ (j.val : ℝ) + 1 / 4 ≤ (i.val : ℝ) + 3 / 4 by linarith) (hj.1.trans hi.2)
  have hm (j : Fin b) : volume.real (I j) = 1 / 2 := by
    dsimp only [I]
    rw [measureReal_def, Real.volume_Icc, show (j.val : ℝ) + 3 / 4 - (j.val + 1 / 4) =
      1 / 2 by ring, ENNReal.toReal_ofReal (by norm_num)]
  change volume.real (⋃ j, I j) = _
  rw [measureReal_iUnion_fintype (fun i j hij => (lt_or_gt_of_ne hij).elim hd
    (fun h => (hd h).symm)) (fun _ => measurableSet_Icc) (fun _ => measure_Icc_lt_top.ne)]
  simp [hm]
  ring

theorem middleHeights_far_integer {b : ℕ} {y : ℝ} (hy : y ∈ middleHeights b) (n : ℤ) :
    1 / 4 ≤ |y - n| := by
  obtain ⟨j, hlo, hhi⟩ := mem_iUnion.mp hy
  rcases le_or_gt n (j.val : ℤ) with h | h
  · have hn : (n : ℝ) ≤ j.val := by exact_mod_cast h
    linarith [le_abs_self (y - n)]
  · have hn : (j.val : ℝ) + 1 ≤ n := by exact_mod_cast Int.add_one_le_iff.mpr h
    linarith [neg_le_abs (y - n)]

/-- The weight charged to a tile if it gives a noncentral chord on a middle height. -/
def UnitSquare.chordWeight (q : UnitSquare) (b : ℕ) : ℝ := by
  classical
  exact if q.inclination ≤ 1 / 16 ∧
    ∃ y ∈ middleHeights b, y ∉ q.chordBand ∧ 0 < q.chordLength y then q.inclination else 0

private def UnitSquare.endLength (q : UnitSquare) : ℝ → ℝ := q.chordBandᶜ.indicator q.chordLength

private theorem UnitSquare.integrable_endLength (q : UnitSquare) : Integrable q.endLength :=
  q.integrable_chordLength.indicator q.measurableSet_chordBand.compl

private theorem UnitSquare.endLength_nonneg (q : UnitSquare) (y : ℝ) : 0 ≤ q.endLength y :=
  indicator_nonneg (fun t _ => q.chordLength_nonneg t) _

private theorem UnitSquare.integral_middle_endLength (q : UnitSquare) (b : ℕ) :
    ∫ y in middleHeights b, q.endLength y ≤ 256 * q.inclination ^ 2 + 2 * q.chordWeight b := by
  classical
  by_cases ha : q.inclination ≤ 1 / 16
  · by_cases he : ∃ y ∈ middleHeights b, y ∉ q.chordBand ∧ 0 < q.chordLength y
    · simp only [chordWeight, ha, he, and_self, ↓reduceIte]
      have h := setIntegral_le_integral (s := middleHeights b) q.integrable_endLength
        (ae_of_all _ q.endLength_nonneg)
      have heq : (∫ y, q.endLength y) = ∫ y in q.chordBandᶜ, q.chordLength y :=
        integral_indicator q.measurableSet_chordBand.compl
      linarith [q.integral_chordLength_off_band, sq_nonneg q.inclination]
    · have hz (y : ℝ) (hy : y ∈ middleHeights b) : q.endLength y = 0 := by
        by_cases hc : y ∈ q.chordBand
        · exact indicator_of_notMem (notMem_compl_iff.mpr hc) _
        · rw [endLength, indicator_of_mem hc]
          exact le_antisymm (le_of_not_gt (fun hp => he ⟨y, hy, hc, hp⟩)) (q.chordLength_nonneg y)
      rw [setIntegral_congr_fun (measurableSet_middleHeights b) hz, integral_zero]
      simp [chordWeight, he, sq_nonneg]
  · have hle (y : ℝ) : q.endLength y ≤ q.chordLength y := by
      by_cases hc : y ∈ q.chordBandᶜ
      · exact (indicator_of_mem hc _).le
      · exact (indicator_of_notMem hc _).le.trans (q.chordLength_nonneg y)
    have h := (setIntegral_le_integral (s := middleHeights b) q.integrable_endLength
      (ae_of_all _ q.endLength_nonneg)).trans
      (integral_mono q.integrable_endLength q.integrable_chordLength hle)
    rw [q.integral_chordLength] at h
    simp only [chordWeight, ha, false_and, ↓reduceIte, mul_zero, add_zero]
    nlinarith [mul_self_le_mul_self (by norm_num : (0 : ℝ) ≤ 1 / 16) (le_of_not_ge ha)]

namespace Packing

variable {ι : Type*} {a b : ℝ} (P : Packing ι a b)

theorem sum_chordLength_le_measure (s : Finset ι) (y : ℝ) {B : Set ℝ} (hf : volume B ≠ ⊤)
    (hs : ∀ i ∈ s, (P.tile i).chordSection y ⊆ B) :
    ∑ i ∈ s, (P.tile i).chordLength y ≤ volume.real B := by
  have hd : PairwiseDisjoint (↑s) (fun i => (P.tile i).chordSection y) :=
    fun _ _ _ _ hij => (P.disjoint hij).preimage _
  simp only [UnitSquare.chordLength]
  rw [← measureReal_biUnion_finset hd (fun i _ => (P.tile i).measurableSet_chordSection y)
    (fun i _ => (P.tile i).volume_chordSection_ne_top y)]
  exact measureReal_mono (iUnion₂_subset hs) hf

theorem sum_chordLength_le_width [Fintype ι] (ha : 0 ≤ a) (y : ℝ) :
    ∑ i, (P.tile i).chordLength y ≤ a := by
  have h := P.sum_chordLength_le_measure Finset.univ y (B := Icc 0 a) measure_Icc_lt_top.ne
    fun i _ _ hx => ((P.openTile_subset i hx).1).imp le_of_lt le_of_lt
  rwa [measureReal_def, Real.volume_Icc, sub_zero, ENNReal.toReal_ofReal ha] at h

private theorem integral_chordLength_height (i : ι) :
    ∫ y in Icc 0 b, (P.tile i).chordLength y = 1 := by
  rw [setIntegral_eq_integral_of_forall_compl_eq_zero, (P.tile i).integral_chordLength]
  intro y hy
  have he : (P.tile i).chordSection y = ∅ := eq_empty_iff_forall_notMem.mpr
    fun _ hx => hy (((P.openTile_subset i hx).2).imp le_of_lt le_of_lt)
  simp [UnitSquare.chordLength, he]

end Packing

private theorem missing_chord {a b n : ℕ} (P : Packing (Fin n) a b)
    (hc : P.StrictlyCompressed) (y : ℝ) :
    1 ≤ ((a : ℝ) - ∑ i, (P.tile i).chordLength y) +
      (∑ i, (P.tile i).inclination ^ 2 * (P.tile i).chordLength y) +
      ∑ i, (P.tile i).endLength y := by
  classical
  obtain ⟨x, hx, hxa, htiles⟩ := hc
  let Q : Packing (Fin n) x b := ⟨P.tile, htiles, P.disjoint⟩
  let s := Finset.univ.filter (fun i => y ∈ (P.tile i).chordBand)
  have hs : (s.card : ℝ) ≤ ∑ i, (P.tile i).chordLength y := calc
    _ = ∑ i ∈ s, (1 : ℝ) := by simp
    _ ≤ ∑ i ∈ s, (P.tile i).chordLength y := Finset.sum_le_sum fun i hi =>
      (P.tile i).one_le_chordLength_on_band (Finset.mem_filter.mp hi).2
    _ ≤ _ := Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _)
      fun i _ _ => (P.tile i).chordLength_nonneg y
  have hlt : (s.card : ℝ) < a := (hs.trans (Q.sum_chordLength_le_width hx.le y)).trans_lt hxa
  have hcard : (s.card : ℝ) + 1 ≤ a := by
    exact_mod_cast Nat.succ_le_of_lt (show s.card < a by exact_mod_cast hlt)
  have hi (i : Fin n) : (P.tile i).chordLength y ≤
      (if y ∈ (P.tile i).chordBand then (1 : ℝ) else 0) +
      (P.tile i).inclination ^ 2 * (P.tile i).chordLength y + (P.tile i).endLength y := by
    by_cases h : y ∈ (P.tile i).chordBand
    · simpa [UnitSquare.endLength, h] using (P.tile i).chordLength_le_one_add y
    · simp [UnitSquare.endLength, h, mul_nonneg (sq_nonneg _) ((P.tile i).chordLength_nonneg y)]
  have ht := Finset.sum_le_sum (s := Finset.univ) (fun i _ => hi i)
  simp only [Finset.sum_add_distrib, Finset.sum_boole] at ht
  change _ ≤ (s.card : ℝ) + _ + _ at ht
  linarith

/-- The integrated chord count before charging small angles to the defective phase. -/
theorem Packing.height_le_chordWeight {a b n : ℕ} (P : Packing (Fin n) a b)
    (hc : P.StrictlyCompressed) :
    (b : ℝ) / 2 ≤ P.waste + 257 * P.angularEnergy + 2 * ∑ i, (P.tile i).chordWeight b := by
  let H := middleHeights b
  let J := Icc (0 : ℝ) b
  let gap (y : ℝ) := (a : ℝ) - ∑ i, (P.tile i).chordLength y
  let excess (y : ℝ) := ∑ i, (P.tile i).inclination ^ 2 * (P.tile i).chordLength y
  let ends (y : ℝ) := ∑ i, (P.tile i).endLength y
  have hj : volume J ≠ ⊤ := measure_Icc_lt_top.ne
  have hsub : H ⊆ J := middleHeights_subset b
  have hi := integrable_finsetSum Finset.univ (fun i _ => (P.tile i).integrable_chordLength)
  have hig : IntegrableOn gap J := (integrableOn_const hj).sub hi.integrableOn
  have hie : Integrable excess := integrable_finsetSum Finset.univ fun i _ =>
    (P.tile i).integrable_chordLength.const_mul _
  have hiz : Integrable ends := integrable_finsetSum Finset.univ fun i _ =>
    (P.tile i).integrable_endLength
  have hg : (∫ y in H, gap y) ≤ P.waste := calc
    _ ≤ ∫ y in J, gap y := setIntegral_mono_set hig (ae_of_all _ fun y =>
      sub_nonneg.mpr (P.sum_chordLength_le_width (by positivity) y)) (ae_of_all _ hsub)
    _ = _ := by
      dsimp only [gap, J]
      rw [integral_sub (integrableOn_const hj) hi.integrableOn, integral_finsetSum _ (fun i _ =>
        (P.tile i).integrable_chordLength.integrableOn), setIntegral_const]
      simp [J, P.integral_chordLength_height, measureReal_def, Real.volume_Icc, Packing.waste,
        mul_comm]
  have he : (∫ y in H, excess y) ≤ P.angularEnergy := calc
    _ ≤ ∫ y, excess y := setIntegral_le_integral hie (ae_of_all _ fun y => Finset.sum_nonneg
      fun i _ => mul_nonneg (sq_nonneg _) ((P.tile i).chordLength_nonneg y))
    _ = _ := by
      simp only [excess, integral_finsetSum _ (fun i _ =>
        (P.tile i).integrable_chordLength.const_mul ((P.tile i).inclination ^ 2)),
        integral_const_mul, UnitSquare.integral_chordLength, mul_one, angularEnergy]
  have hz : (∫ y in H, ends y) ≤ 256 * P.angularEnergy + 2 * ∑ i, (P.tile i).chordWeight b := by
    rw [show (∫ y in H, ends y) = ∑ i, ∫ y in H, (P.tile i).endLength y from
      integral_finsetSum _ (fun i _ => (P.tile i).integrable_endLength.integrableOn)]
    simpa only [Finset.sum_add_distrib, ← Finset.mul_sum, angularEnergy] using
      Finset.sum_le_sum (s := Finset.univ) (fun i _ => (P.tile i).integral_middle_endLength b)
  have h := setIntegral_mono_on (f := fun _ : ℝ => (1 : ℝ))
    (g := fun y => gap y + excess y + ends y) (integrableOn_const ((measure_mono hsub).trans_lt
      hj.lt_top).ne) (((hig.mono_set hsub).add hie.integrableOn).add hiz.integrableOn)
    (measurableSet_middleHeights b) (fun y _ => missing_chord P hc y)
  rw [setIntegral_const, smul_eq_mul, mul_one, measureReal_middleHeights] at h
  change _ ≤ ∫ x in H, (gap + excess) x + ends x at h
  rw [integral_add ((hig.mono_set hsub).add hie.integrableOn) hiz.integrableOn] at h
  simp only [Pi.add_apply] at h
  rw [integral_add (hig.mono_set hsub) hie.integrableOn] at h
  change _ ≤ (∫ y in H, gap y) + (∫ y in H, excess y) + ∫ y in H, ends y at h
  linarith

end SquarePacking
