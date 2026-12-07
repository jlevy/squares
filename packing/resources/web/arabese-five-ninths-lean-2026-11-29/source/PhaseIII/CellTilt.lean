module

public import PhaseIII.CellBudget

@[expose] public section

open Set PackingAudit MeasureTheory Complex
open scoped BigOperators Classical

namespace PackingPhaseIII

noncomputable def cellTilt {L s : ℝ} {n k : ℕ} (P : Packing L n) (C : Cell k) : ℝ :=
  if h : (touching P s C).Nonempty then
    tilt (P.tile (Classical.choose ((touching P s C).exists_max_image (fun i => tilt (P.tile i)) h))) else 0

theorem cellTilt_cases {L s : ℝ} {n k : ℕ} (P : Packing L n) (C : Cell k) :
    (touching P s C=∅ ∧ cellTilt (s:=s) P C=0) ∨
    ∃ i ∈ touching P s C, cellTilt (s:=s) P C = tilt (P.tile i) ∧
      ∀ j ∈ touching P s C, tilt (P.tile j) ≤ tilt (P.tile i) := by
  by_cases h : (touching P s C).Nonempty
  · let e := (touching P s C).exists_max_image (fun i => tilt (P.tile i)) h
    exact Or.inr ⟨e.choose,e.choose_spec.1,by simp [cellTilt,h],e.choose_spec.2⟩
  · exact Or.inl ⟨Finset.not_nonempty_iff_eq_empty.mp h,by simp [cellTilt,h]⟩

theorem cellTilt_bounds {L s : ℝ} {n k : ℕ} (P : Packing L n) (C : Cell k) :
    0≤cellTilt (s:=s) P C ∧ cellTilt (s:=s) P C≤1/2 := by
  rcases cellTilt_cases (s:=s) P C with ⟨_,e⟩|⟨i,_,e,_⟩
  · rw [e]; norm_num
  · rw [e]; exact ⟨tilt_nonneg _,tilt_le_half _⟩

theorem tile_le_cell {L s : ℝ} {n k : ℕ} (P : Packing L n) (C : Cell k) {i : Fin n}
    (hi : i∈touching P s C) : tilt (P.tile i) ≤ cellTilt (s:=s) P C := by
  rcases cellTilt_cases (s:=s) P C with ⟨e,_⟩|⟨j,_,e,h⟩
  · simp [e] at hi
  · rw [e]; exact h i hi

noncomputable def geomConstant : ℝ := max 25 (corridorCost 144/4)

theorem geom_pos : 0 < geomConstant := lt_of_lt_of_le (by norm_num : (0:ℝ)<25) (le_max_left _ _)

private theorem charged_pair {L s : ℝ} {n k : ℕ} (P : Packing L n) {C D : Cell k}
    {i j : Fin n} (hi : i∈touching P s C) (hj : j∈touching P s D) (hs : s≤1/4)
    (adj : ‖midpoint s C-midpoint s D‖ ≤ s) :
    |tilt (P.tile i)-tilt (P.tile j)| ≤ geomConstant*cellBudget P s C := by
  have a := tile_near_cell P C hi
  have b := tile_near_cell P D hj
  have r := norm_sub_le_norm_sub_add_norm_sub (P.tile i).center (midpoint s C) (midpoint s D)
  have t := norm_sub_le_norm_sub_add_norm_sub (P.tile i).center (midpoint s D) (P.tile j).center
  rw [norm_sub_rev (midpoint s D)] at t
  have near : ‖(P.tile j).center-(P.tile i).center‖≤3 := by rw [norm_sub_rev]; linarith
  exact (tilt_pair _ _ _ near).trans (mul_le_mul (le_max_right _ _) (local_to_cell _ _ hi hs)
    measureReal_nonneg geom_pos.le)

theorem edge_charge {L s : ℝ} {n k : ℕ} (P : Packing L n) (C D : Cell k) (side : (k:ℝ)*s=L)
    (hs : 1/5≤s) (hs' : s≤1/4) (adj : ‖midpoint s C-midpoint s D‖≤s) :
    |cellTilt (s:=s) P C-cellTilt (s:=s) P D| ≤ geomConstant*(cellBudget P s C+cellBudget P s D) := by
  have h0 : 0≤s := by linarith
  have bC : 0≤cellBudget P s C := measureReal_nonneg
  have bD : 0≤cellBudget P s D := measureReal_nonneg
  have c := cellTilt_bounds (s:=s) P C
  have d := cellTilt_bounds (s:=s) P D
  have empty (E : Cell k) (e : touching P s E=∅) : 1/2≤geomConstant*cellBudget P s E := by
    have hh := empty_cell_cost P E side h0 hs' e
    have s2 : 1/25≤s^2 := by nlinarith [mul_nonneg (by linarith : 0≤s-1/5) (by linarith : 0≤s+1/5)]
    have h := mul_le_mul (le_max_left (25:ℝ) (corridorCost 144/4)) hh (sq_nonneg s) geom_pos.le
    change 25*s^2 ≤ geomConstant*cellBudget P s E at h
    linarith
  rw [mul_add]
  rcases cellTilt_cases (s:=s) P C with ⟨ec,e⟩|⟨i,hi,e,_⟩
  · rw [e,zero_sub,abs_neg,abs_of_nonneg d.1]; linarith [empty C ec,mul_nonneg geom_pos.le bD]
  rcases cellTilt_cases (s:=s) P D with ⟨ed,e'⟩|⟨j,hj,e',_⟩
  · rw [e',sub_zero,abs_of_nonneg c.1]; linarith [empty D ed,mul_nonneg geom_pos.le bC]
  rw [e,e']; linarith [charged_pair P hi hj hs' adj,mul_nonneg geom_pos.le bD]

theorem wall_charge {L s : ℝ} {n k : ℕ} (P : Packing L n) (C : Cell k) (w : Wall)
    (hs : s≤1/4) (near : w.margin L (midpoint s C)≤s) :
    cellTilt (s:=s) P C≤geomConstant*cellBudget P s C := by
  rcases cellTilt_cases (s:=s) P C with ⟨_,e⟩|⟨i,hi,e,_⟩
  · rw [e]; exact mul_nonneg geom_pos.le measureReal_nonneg
  have dist := tile_near_cell P C hi
  have re := abs_le.mp ((Complex.abs_re_le_norm _).trans dist)
  have im := abs_le.mp ((Complex.abs_im_le_norm _).trans dist)
  simp only [sub_re,sub_im] at re im
  have h : w.margin L (P.tile i).center≤5/2 := by
    cases w <;> dsimp [Wall.margin] at near ⊢ <;> linarith [re.1,re.2,im.1,im.2]
  rw [e]
  exact (tilt_wall P i w h).trans (mul_le_mul (le_max_right _ _) (local_to_cell _ _ hi hs)
    measureReal_nonneg geom_pos.le)

theorem cell_incidence {L s : ℝ} {n k : ℕ} (P : Packing L n) (C : Cell k) (hs : s≤1/4) :
    (touching P s C).card≤36 := by
  have h := local_count P (midpoint s C) (r:=1) (by norm_num) (touching P s C) (by
    intro i hi
    obtain ⟨z,hz,hc⟩ := (touches _ _ _ _).mp hi
    exact ⟨z,hz,(box_radius hc).trans (by linarith)⟩)
  norm_num at h
  exact h

theorem total_incell_error {L s : ℝ} {n k : ℕ} (P : Packing L n) (hL : 0≤L)
    (hs : 1/5≤s) (hs' : s≤1/4) :
    (∑ C : Cell k, ∑ i ∈ touching P s C, |tilt (P.tile i)-cellTilt (s:=s) P C|) ≤
    360000*geomConstant*waste L n := by
  have step (C : Cell k) (i : Fin n) (hi : i∈touching P s C) :
      |tilt (P.tile i)-cellTilt (s:=s) P C| ≤ geomConstant*cellBudget P s C := by
    rcases cellTilt_cases (s:=s) P C with ⟨e,_⟩|⟨j,hj,e,_⟩
    · simp [e] at hi
    · rw [e]; exact charged_pair P hi hj hs' (by simp; linarith)
  have bound (C : Cell k) : (∑ i ∈ touching P s C, |tilt (P.tile i)-cellTilt (s:=s) P C|) ≤
      36*geomConstant*cellBudget P s C := by
    have sum := Finset.sum_le_sum (step C)
    rw [Finset.sum_const,nsmul_eq_mul] at sum
    have card : ((touching P s C).card:ℝ)≤36 := by exact_mod_cast cell_incidence P C hs'
    exact sum.trans ((mul_le_mul_of_nonneg_right card (show 0≤geomConstant*cellBudget P s C from mul_nonneg geom_pos.le measureReal_nonneg)).trans_eq (by ring))
  have H := Finset.sum_le_sum (s:=Finset.univ) (fun C _ => bound C)
  rw [←Finset.mul_sum] at H
  have bd := mul_le_mul_of_nonneg_left (total_cell_budget (k:=k) P hL hs) (show 0≤36*geomConstant by linarith [geom_pos])
  linarith

end PackingPhaseIII
