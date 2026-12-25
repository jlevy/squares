import SqPack.Draft.R50Face
import SqPack.Draft.R50Slabs

open Set MeasureTheory

noncomputable section

namespace SqPack.Common51

open Chord49 Leaf50

variable {count : ℕ}

theorem mix_const (weights : Fin count → ℝ) (unit : ∑ idx, weights idx = 1) (value : ℝ) :
    mix weights (fun _ => value) = value := by
  simp only [mix, ← Finset.sum_mul, unit, one_mul]

theorem mix_sub (weights first last : Fin count → ℝ) :
    mix weights (fun idx => first idx - last idx) = mix weights first - mix weights last := by
  simp only [mix, mul_sub, Finset.sum_sub_distrib]

theorem mix_between (weights values : Fin count → ℝ) (unit : ∑ idx, weights idx = 1)
    (positive : ∀ idx, 0 ≤ weights idx) {low high : ℝ} (bounds : ∀ idx, values idx ∈ Icc low high) :
    mix weights values ∈ Icc low high := by
  constructor
  · rw [← mix_const weights unit low]
    exact Finset.sum_le_sum fun idx _ => mul_le_mul_of_nonneg_left (bounds idx).1 (positive idx)
  · rw [← mix_const weights unit high]
    exact Finset.sum_le_sum fun idx _ => mul_le_mul_of_nonneg_left (bounds idx).2 (positive idx)

def Ready (east north : ℕ) (along across cx cy xx yy : ℝ) : Prop :=
  xx ∈ Icc (east : ℝ) (east+1) ∧ yy ∈ Icc (north : ℝ) (north+1) ∧
    |along*(xx-cx) + across*(yy-cy)| ≤ normSq along across ∧
    |along*(yy-cy) + (-across)*(xx-cx)| ≤ normSq along across

theorem mix_point (tile : USq) (east north : ℕ) (along across : ℝ)
    (normPos : 0 < normSq along across) (supported : support tile along across)
    (weights cx cy xx yy : Fin count → ℝ) (unit : ∑ idx, weights idx = 1)
    (positive : ∀ idx, 0 ≤ weights idx) (mixX : mix weights cx = tile.x) (mixY : mix weights cy = tile.y)
    (valid : ∀ idx, Ready east north along across (cx idx) (cy idx) (xx idx) (yy idx)) :
    mix weights xx ∈ Icc (east : ℝ) (east+1) ∧ mix weights yy ∈ Icc (north : ℝ) (north+1) ∧
      (![mix weights xx,mix weights yy] : Plane) ∈ tile.closedSet := by
  refine ⟨mix_between weights xx unit positive (fun idx => (valid idx).1),
    mix_between weights yy unit positive (fun idx => (valid idx).2.1), ?_⟩
  apply inner_subset tile along across supported
  apply inner_frame tile _ along across normPos
  · have bounds := mix_between weights _ unit positive (fun idx => abs_le.mp (valid idx).2.2.1)
    have affine := mix_line weights (fun idx => xx idx-cx idx) (fun idx => yy idx-cy idx) unit along across 0
    simp only [add_zero, mix_sub, mixX, mixY] at affine
    exact abs_le.mpr (affine ▸ bounds)
  · have bounds := mix_between weights _ unit positive (fun idx => abs_le.mp (valid idx).2.2.2)
    have affine := mix_line weights (fun idx => yy idx-cy idx) (fun idx => xx idx-cx idx) unit along (-across) 0
    simp only [add_zero, mix_sub, mixX, mixY] at affine
    rw [affine] at bounds
    change |along * (mix weights yy - tile.y) - across * (mix weights xx - tile.x)| ≤ _
    simpa only [neg_mul, ← sub_eq_add_neg] using abs_le.mpr bounds

theorem moving_slab (tile : USq) (east north : ℕ) (along across : ℝ)
    (normPos : 0 < normSq along across) (supported : support tile along across)
    (weights cx cy bottom : Fin count → ℝ) (unit : ∑ idx, weights idx = 1)
    (positive : ∀ idx, 0 ≤ weights idx) (mixX : mix weights cx = tile.x) (mixY : mix weights cy = tile.y)
    (height : ℝ) (heightPos : 0 < height) (west0 east0 west1 east1 : Fin count → ℝ)
    (p00 : ∀ idx, Ready east north along across (cx idx) (cy idx) (west0 idx) (bottom idx))
    (p01 : ∀ idx, Ready east north along across (cx idx) (cy idx) (east0 idx) (bottom idx))
    (p10 : ∀ idx, Ready east north along across (cx idx) (cy idx) (west1 idx) (bottom idx + height))
    (p11 : ∀ idx, Ready east north along across (cx idx) (cy idx) (east1 idx) (bottom idx + height))
    (cosPos : 0 < Real.cos tile.angle) (sinPos : 0 < Real.sin tile.angle) :
    ENNReal.ofReal (mix weights (fun idx => height *
      (east0 idx - west0 idx + (east1 idx - west1 idx)) / 2)) ≤
      volume (layer tile east north (mix weights bottom) (mix weights bottom + height)) := by
  have point := mix_point tile east north along across normPos supported weights cx cy
  obtain ⟨start0, low, in00⟩ := point west0 bottom unit positive mixX mixY p00
  obtain ⟨stop0, _, in01⟩ := point east0 bottom unit positive mixX mixY p01
  obtain ⟨start1, _, in10⟩ := point west1 _ unit positive mixX mixY p10
  obtain ⟨stop1, high, in11⟩ := point east1 _ unit positive mixX mixY p11
  have top : mix weights (fun idx => bottom idx + height) = mix weights bottom + height := by
    simp only [mix, mul_add, Finset.sum_add_distrib, ← Finset.sum_mul, unit, one_mul]
  rw [top] at in10 high in11
  have bill := slab_floor tile east north low.1 (lt_add_of_pos_right _ heightPos) high.2
    (⟨mix weights west0, mix weights east0, start0.1, stop0.2, in00, in01⟩ :
      Segment tile east (mix weights bottom))
    (⟨mix weights west1, mix weights east1, start1.1, stop1.2, in10, in11⟩ :
      Segment tile east (mix weights bottom + height)) cosPos sinPos
  have affine := mix_line weights (fun idx => east0 idx - west0 idx) (fun idx => east1 idx - west1 idx)
    unit (height/2) (height/2) 0
  simp only [mix_sub, add_zero] at affine
  convert bill using 2
  calc
    _ = mix weights (fun idx => height/2*(east0 idx-west0 idx) + height/2*(east1 idx-west1 idx)) := by
      congr 1; funext idx; ring
    _ = _ := by rw [affine]; ring

#print axioms mix_point
#print axioms moving_slab

end SqPack.Common51
