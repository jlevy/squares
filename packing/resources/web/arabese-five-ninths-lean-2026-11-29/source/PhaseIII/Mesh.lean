module

public import Audit
public import Mathlib.MeasureTheory.Integral.Average

@[expose] public section

open MeasureTheory Set
open scoped BigOperators

namespace PackingPhaseIII

/-- Each edge appears for exactly the interval of thresholds between its two cell values.
The lower endpoint is excluded; the superlevel convention is value ≥ threshold. -/
noncomputable def crossed (a b c : ℝ) : ℝ → ℝ :=
  (Ioc (min a b) (max a b)).indicator (fun _ => c)

private theorem crossed_int (a b c : ℝ) : Integrable (crossed a b c) := by
  exact (integrableOn_const (hs := measure_Ioc_lt_top.ne)).integrable_indicator measurableSet_Ioc

theorem coarea_edge (a b c : ℝ) : ∫ t, crossed a b c t = c * |a-b| := by
  rw [crossed, integral_indicator measurableSet_Ioc, setIntegral_const,
    Real.volume_real_Ioc_of_le (min_le_max), smul_eq_mul]
  rcases le_total a b with h|h
  · rw [min_eq_left h, max_eq_right h, abs_of_nonpos (sub_nonpos.mpr h)]; ring
  · rw [min_eq_right h, max_eq_left h, abs_of_nonneg (sub_nonneg.mpr h)]; ring

/-- Weighted finite-graph coarea and single-threshold selection. Edge lists may
include exterior neighbors at value zero and repeated edges. -/
theorem threshold {E : Type*} [Fintype E] (a b c : E → ℝ) (hc : ∀ i, 0 ≤ c i)
    {D : ℝ} (hD : 0 < D) :
    ∃ t ∈ Ioc D (2*D), (∑ i, crossed (a i) (b i) (c i) t) ≤
      (∑ i, c i * |a i-b i|)/D := by
  classical
  let F := fun t => ∑ i, crossed (a i) (b i) (c i) t
  have fi : Integrable F := integrable_finset_sum _ (fun i _ => crossed_int _ _ _)
  have fpos (t : ℝ) : 0 ≤ F t :=
    Finset.sum_nonneg (fun i _ => indicator_nonneg (fun _ _ => hc i) _)
  have mass : volume.real (Ioc D (2*D)) = D := by rw [Real.volume_real_Ioc_of_le (by linarith)]; ring
  have ne : volume (Ioc D (2*D)) ≠ 0 := by
    intro h; simp [measureReal_def,h] at mass; linarith
  obtain ⟨t, ht, h⟩ := exists_le_setAverage ne measure_Ioc_lt_top.ne fi.integrableOn
  have sub : (∫ t in Ioc D (2*D), F t) ≤ ∫ t, F t := by
    simpa using setIntegral_mono_set (t := Set.univ) fi.integrableOn
      (Filter.Eventually.of_forall fpos) (Filter.Eventually.of_forall fun (x : ℝ) _ => Set.mem_univ x)
  have total : (∫ t, F t) = ∑ i, c i*|a i-b i| := by
    unfold F
    rw [integral_finset_sum _ (fun _ _ => crossed_int _ _ _)]
    simp_rw [coarea_edge]
  rw [setAverage_eq, mass, smul_eq_mul] at h
  refine ⟨t,ht,h.trans ?_⟩
  rw [← total, div_eq_inv_mul]
  exact mul_le_mul_of_nonneg_left sub (inv_nonneg.mpr hD.le)

/-- Row maxima are bounded by the sum of edge jumps on each row from the
zero exterior. No path in a graph of occupied tiles is needed. -/
theorem row_jumps {J : Type*} [Fintype J] (u : J → ℕ → ℝ) (n : ℕ) (pick : J → ℕ)
    (hstart : ∀ j, u j 0 = 0) (hidx : ∀ j, pick j ≤ n) :
    ∑ j, |u j (pick j)| ≤ ∑ j, ∑ i ∈ Finset.range n, |u j (i+1)-u j i| := by
  apply Finset.sum_le_sum
  intro j _
  have h := dist_le_range_sum_dist (u j) (pick j)
  simp only [Real.dist_eq, hstart, zero_sub, abs_neg] at h
  refine h.trans ?_
  simp_rw [abs_sub_comm (u j _) (u j (_+1))]
  exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.range_mono (hidx j)) (fun _ _ _ => abs_nonneg _)

end PackingPhaseIII
