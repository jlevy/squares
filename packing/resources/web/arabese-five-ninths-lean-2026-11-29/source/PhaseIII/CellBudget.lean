module

public import PhaseIII.Overlap

@[expose] public section

open Set PackingAudit MeasureTheory Complex
open scoped BigOperators Classical

namespace PackingPhaseIII

abbrev Cell (k : ℕ) := Fin k × Fin k

noncomputable def midpoint {k : ℕ} (s : ℝ) (C : Cell k) : ℂ :=
  ⟨(C.1.val+1/2)*s,(C.2.val+1/2)*s⟩

noncomputable def cell {k : ℕ} (s : ℝ) (C : Cell k) := box (midpoint s C) (s/2)

noncomputable def voidSet {L : ℝ} {n : ℕ} (P : Packing L n) := container L \ ⋃ i, (P.tile i).inside

noncomputable def cellBudget {L : ℝ} {n k : ℕ} (P : Packing L n) (s : ℝ) (C : Cell k) : ℝ :=
  volume.real (box (midpoint s C) 8 ∩ voidSet P)

noncomputable def touching {L : ℝ} {n k : ℕ} (P : Packing L n) (s : ℝ) (C : Cell k) : Finset (Fin n) :=
  by classical exact Finset.univ.filter (fun i => ((P.tile i).closed ∩ cell s C).Nonempty)

theorem touches {L : ℝ} {n k : ℕ} (P : Packing L n) (s : ℝ) (C : Cell k) (i : Fin n) :
    i ∈ touching P s C ↔ ∃ z ∈ (P.tile i).closed, z ∈ cell s C := by classical simp [touching,Set.Nonempty]

theorem cell_subset {L s : ℝ} {k : ℕ} (side : (k:ℝ)*s=L) (hs : 0≤s) (C : Cell k) : cell s C ⊆ container L := by
  intro z hz
  change (_≤z.re ∧ z.re≤_) ∧ (_≤z.im ∧ z.im≤_) at hz
  dsimp [midpoint] at hz
  have h₁ : (C.1.val:ℝ)+1≤k := by exact_mod_cast C.1.isLt
  have h₂ : (C.2.val:ℝ)+1≤k := by exact_mod_cast C.2.isLt
  refine ⟨?_,?_,?_,?_⟩ <;> nlinarith [hz.1.1,hz.1.2,hz.2.1,hz.2.2,
    mul_nonneg (Nat.cast_nonneg C.1.val (α:=ℝ)) hs,mul_nonneg (Nat.cast_nonneg C.2.val (α:=ℝ)) hs,
    mul_le_mul_of_nonneg_right h₁ hs,mul_le_mul_of_nonneg_right h₂ hs]

theorem tile_near_cell {L s : ℝ} {n k : ℕ} (P : Packing L n) (C : Cell k) {i : Fin n} (hi : i∈touching P s C) :
    ‖(P.tile i).center-midpoint s C‖≤1+s := by
  obtain ⟨z,hz,zc⟩ := (touches _ _ _ _).mp hi
  have r := box_radius zc
  have t := tile_radius (P.tile i) hz
  rw [norm_sub_rev] at t
  linarith [norm_sub_le_norm_sub_add_norm_sub (P.tile i).center z (midpoint s C)]

private theorem budget_finite {L s : ℝ} {n k : ℕ} (P : Packing L n) (C : Cell k) :
    volume (box (midpoint s C) 8 ∩ voidSet P) ≠ ⊤ := by
  apply ((measure_mono inter_subset_left).trans_lt _).ne
  rw [box_area _ (by norm_num)]; exact ENNReal.ofReal_lt_top

theorem local_to_cell {L s : ℝ} {n k : ℕ} (P : Packing L n) (C : Cell k) {i : Fin n}
    (hi : i ∈ touching P s C) (hs : s≤1/4) :
    volume.real (localVoid P (P.tile i).center) ≤ cellBudget P s C := by
  apply measureReal_mono _ (budget_finite P C)
  intro z hz
  obtain ⟨⟨ctr,zb⟩,zi⟩ := hz
  refine ⟨?_,ctr,zi⟩
  have d := tile_near_cell P C hi
  have a := abs_le.mp ((Complex.abs_re_le_norm _).trans d)
  have b := abs_le.mp ((Complex.abs_im_le_norm _).trans d)
  change (_≤z.re ∧ z.re≤_) ∧ (_≤z.im ∧ z.im≤_) at zb ⊢
  simp only [sub_re,sub_im] at a b
  exact ⟨⟨by linarith [a.1,zb.1.1],by linarith [a.2,zb.1.2]⟩,
         ⟨by linarith [b.1,zb.2.1],by linarith [b.2,zb.2.2]⟩⟩

theorem empty_cell_cost {L s : ℝ} {n k : ℕ} (P : Packing L n) (C : Cell k)
    (side : (k:ℝ)*s=L) (hs : 0≤s) (hs' : s≤1/4) (empty : touching P s C=∅) :
    s^2≤cellBudget P s C := by
  have sub : cell s C ⊆ box (midpoint s C) 8 ∩ voidSet P := by
    intro z hz
    refine ⟨mem_box ((box_radius hz).trans (by linarith)),cell_subset side hs C hz,?_⟩
    intro hit
    obtain ⟨i,hi⟩ := Set.mem_iUnion.mp hit
    have e := (touches P s C i).mpr ⟨z,inside_closed _ hi,hz⟩
    simp [empty] at e
  have h := measureReal_mono sub (budget_finite _ _)
  simpa only [cell,cellBudget,measureReal_def,box_area _ (show 0≤s/2 by positivity),show 2*(s/2)=s by ring,
    ENNReal.toReal_ofReal (sq_nonneg _)] using h

/-- The overlap of radius-eight cell budgets is at most 10000 even at
boundary points. Congruence of the two cell indices modulo 100 is enough
to identify a cell when the two centers lie in the same width-16 box. -/
theorem grid_overlap {k : ℕ} {s : ℝ} (hs : 1/5≤s) (z : ℂ) :
    (Finset.univ.filter (fun C : Cell k => z ∈ box (midpoint s C) 8)).card ≤ 10000 := by
  classical
  let S := Finset.univ.filter (fun C : Cell k => z ∈ box (midpoint s C) 8)
  let tag := fun i : Fin k => (⟨i.val%100,Nat.mod_lt _ (by decide)⟩ : Fin 100)
  have one {i j : Fin k} {v : ℝ} (hi : ((i.val:ℝ)+1/2)*s-8≤v ∧ v≤((i.val:ℝ)+1/2)*s+8)
      (hj : ((j.val:ℝ)+1/2)*s-8≤v ∧ v≤((j.val:ℝ)+1/2)*s+8) (eq : tag i=tag j) : i=j := by
    have bound (a b : ℕ) (h : ((a:ℝ)+1/2)*s-8 ≤ ((b:ℝ)+1/2)*s+8) : a<b+100 := by
      by_contra! bad
      have hr : (b:ℝ)+100≤a := by exact_mod_cast bad
      nlinarith [mul_nonneg (show 0≤(a:ℝ)-b-100 by linarith) (show 0≤s by linarith)]
    have dij := bound _ _ (hi.1.trans hj.2)
    have dji := bound _ _ (hj.1.trans hi.2)
    have rem : i.val%100=j.val%100 := congrArg Fin.val eq
    apply Fin.ext; omega
  let f := fun C : ↥S => (tag C.val.1,tag C.val.2)
  have inj : Function.Injective f := by
    rintro ⟨A,ha⟩ ⟨B,hb⟩ eq
    have ma := (Finset.mem_filter.mp ha).2
    have mb := (Finset.mem_filter.mp hb).2
    apply Subtype.ext; apply Prod.ext
    · exact one ma.1 mb.1 (congrArg Prod.fst eq)
    · exact one ma.2 mb.2 (congrArg Prod.snd eq)
  have he := Fintype.card_le_of_injective f inj
  rw [Fintype.card_coe] at he
  simpa only [Fintype.card_prod,Fintype.card_fin] using he

theorem total_cell_budget {L s : ℝ} {k n : ℕ} (P : Packing L n) (hL : 0≤L) (hs : 1/5≤s) :
    (∑ C : Cell k, cellBudget P s C) ≤ 10000*waste L n := by
  classical
  let μ := volume.restrict (voidSet P)
  have fin : volume (voidSet P)≠⊤ := (measure_mono (show voidSet P ⊆ container L from Set.diff_subset)).trans_lt
    (by rw [container_area]; finiteness) |>.ne
  letI : IsFiniteMeasure μ := isFiniteMeasure_restrict.mpr fin
  let B := fun C : Cell k => box (midpoint s C) 8
  let f := fun C : Cell k => (B C).indicator (fun _ : ℂ => (1:ℝ))
  have bm (C) : MeasurableSet (B C) := measurable_box _ _
  have integral (C) : (∫ z, f C z ∂μ) = cellBudget P s C := by
    rw [show (∫ z, f C z ∂μ) = μ.real (B C) from integral_indicator_one (bm C)]
    exact measureReal_restrict_apply (bm C)
  have integ (C) : Integrable (f C) μ := (integrable_const (1:ℝ)).indicator (bm C)
  have bd (z : ℂ) : (∑ C, f C z) ≤ 10000 := by
    simp only [f,Set.indicator_apply]
    rw [← Finset.sum_filter]
    simpa [B] using (show ((Finset.univ.filter (fun C : Cell k => z ∈ B C)).card:ℝ)≤10000 by exact_mod_cast grid_overlap hs z (k:=k))
  have ineq := integral_mono (integrable_finset_sum Finset.univ (fun i _ => integ i))
    (integrable_const (10000:ℝ)) bd
  rw [integral_finset_sum _ (fun i _ => integ i),integral_const,smul_eq_mul] at ineq
  simp_rw [integral] at ineq
  have mass : μ.real univ=waste L n := by simpa [μ,voidSet,measureReal_def] using packing_area P hL
  rwa [mass,mul_comm (waste L n)] at ineq

end PackingPhaseIII
