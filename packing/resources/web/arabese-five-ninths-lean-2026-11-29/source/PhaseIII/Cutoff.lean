module

public import PhaseIII.EditPacking

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators Classical ENNReal

namespace PackingPhaseIII

theorem tile_closed_image (q : Tile) :
    q.closed=q.chart '' (Icc (-(1/2:ℝ)) (1/2) ×ˢ Icc (-(1/2:ℝ)) (1/2)) := by
  ext z
  constructor
  · rintro ⟨u,v,hu,hv,rfl⟩
    exact ⟨(u,v),⟨abs_le.mp hu,abs_le.mp hv⟩,q.chart_point _⟩
  · rintro ⟨⟨u,v⟩,⟨hu,hv⟩,rfl⟩
    exact ⟨u,v,abs_le.mpr hu,abs_le.mpr hv,q.chart_point _⟩

theorem measurable_closed (q : Tile) : MeasurableSet q.closed := by
  rw [tile_closed_image]
  exact q.chart.measurableEmbedding.measurableSet_image' (measurableSet_Icc.prod measurableSet_Icc)

theorem closed_area (q : Tile) : volume q.closed=1 := by
  rw [tile_closed_image,←q.preserves.measure_preimage_equiv,Set.preimage_image_eq _ q.chart.injective]
  change (volume.prod volume) _=_
  rw [Measure.prod_prod,Real.volume_Icc]; norm_num

theorem interior_ae_closed (q : Tile) : q.inside =ᵐ[volume] q.closed :=
  ae_eq_of_subset_of_measure_ge (inside_closed q) (by simp [closed_area,interior_area])
    (measurable_interior q).nullMeasurableSet (by simp [closed_area])

theorem edited_waste {L : ℝ} {n m : ℕ} (P : Packing L n) (hL : 0≤L) {s : ℝ}
    (side : ((m+1:ℕ):ℝ)*s=L) (hs : 0<s) (hs' : s≤1/4) (U : Cell (m+1) → Bool) :
    waste L (Fintype.card (EditIndex P s U)) ≤ waste L n + 64*perimeterCount U := by
  let Q := editPacking P side hs U
  have ae : voidSet Q =ᵐ[volume] (container L \ ⋃ i, (Q.tile i).closed) :=
    Filter.EventuallyEqSet.diff Filter.EventuallyEq.rfl (Filter.EventuallyEqSet.iUnion (fun i => interior_ae_closed (Q.tile i)))
  have oldFin : volume (voidSet P) ≠ ⊤ := (measure_mono (show voidSet P ⊆ container L from Set.diff_subset)).trans_lt
    (by rw [container_area]; finiteness) |>.ne
  have bd : volume (voidSet Q) ≤ volume (voidSet P)+(perimeterCount U:ℝ≥0∞)*64 := calc
    volume (voidSet Q) = _ := measure_congr ae
    _ ≤ _ := measure_mono (lost_in_collar P side hs hs' U)
    _ ≤ _ := measure_union_le _ _
    _ ≤ _ := add_le_add le_rfl (collar_area U s)
  have finite : volume (voidSet P)+(perimeterCount U:ℝ≥0∞)*64 ≠ ⊤ := by finiteness
  have realbd := ENNReal.toReal_mono finite bd
  rw [ENNReal.toReal_add oldFin (by finiteness),ENNReal.toReal_mul] at realbd
  change waste L (Fintype.card (EditIndex P s U)) ≤ _
  rw [←packing_area Q hL,←packing_area P hL]
  simpa [voidSet,Q,measureReal_def,mul_comm] using realbd

theorem grid_tilt {k : ℕ} (C : Cell k) : tilt (gridTile C)=0 := by simp [tilt,gridTile]

theorem edited_energy {L : ℝ} {n k : ℕ} (P : Packing L n) {s : ℝ}
    (side : (k:ℝ)*s=L) (hs : 0<s) (U : Cell k → Bool) :
    (∑ i, tilt ((editPacking P side hs U).tile i)^2) ≤ ∑ i, tilt (P.tile i)^2 := by
  let f := fun i : EditIndex P s U => tilt (editedTile P s U i)^2
  change (∑ i, f ((Fintype.equivFin _).symm i)) ≤ _
  rw [(Fintype.equivFin _).symm.sum_comp f,Fintype.sum_sum_type]
  simp only [f,editedTile,Sum.elim_inl,Sum.elim_inr,grid_tilt,ne_eq,OfNat.ofNat_ne_zero,not_false_eq_true,
    zero_pow,Finset.sum_const_zero,add_zero]
  rw [Finset.sum_coe_sort (kept P s U) (fun i => tilt (P.tile i)^2)]
  exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _) (fun i _ _ => sq_nonneg _)

theorem center_clear_wall {L : ℝ} {n : ℕ} (P : Packing L n) (i : Fin n) :
    (P.tile i).center.re<L ∧ (P.tile i).center.im<L := by
  let q := P.tile i
  have h (u : ℂ) (hu : ‖u‖≤1/2) := P.contained i (incircle q (q.center+u) (by simpa using hu))
  have r := (h (1/2:ℂ) (by norm_num)).2.1
  have v := (h ((1/2:ℂ)*I) (by norm_num)).2.2.2
  norm_num [add_re,add_im] at r v
  change q.center.re<L ∧ q.center.im<L
  exact ⟨by linarith,by linarith⟩

theorem sample_cell {L s : ℝ} {k : ℕ} (hs : 0<s) (side : (k:ℝ)*s=L) (z : ℂ)
    (a : 0≤z.re) (b : z.re<L) (c : 0≤z.im) (d : z.im<L) :
    ∃ C : Cell k, z∈cell s C ∧ ∀ (U : Cell k → Bool), raster s U z=U C := by
  have idx (x : ℝ) (xl : 0≤x) (xh : x<L) : ∃ i : Fin k, (i.val:ℤ)=indexAt s x := by
    have hn : 0 ≤ indexAt s x := Int.floor_nonneg.mpr (div_nonneg xl hs.le)
    have hh : indexAt s x < (k:ℤ) := Int.floor_lt.mpr (by push_cast; exact (div_lt_iff₀ hs).mpr (by linarith))
    exact ⟨⟨(indexAt s x).toNat,by omega⟩,Int.toNat_of_nonneg hn⟩
  obtain ⟨i,hi⟩ := idx z.re a b
  obtain ⟨j,hj⟩ := idx z.im c d
  refine ⟨(i,j),?_,?_⟩
  · have h₁ := index_bounds hs z.re; have h₂ := index_bounds hs z.im
    rw [←hi] at h₁; rw [←hj] at h₂
    push_cast at h₁ h₂
    change ((_≤z.re ∧ z.re≤_) ∧ (_≤z.im ∧ z.im≤_))
    dsimp [midpoint]; refine ⟨⟨?_,?_⟩,⟨?_,?_⟩⟩ <;> linarith [h₁.1,h₁.2,h₂.1,h₂.2]
  · intro U; rw [raster,←hi,←hj,lattice_fin]

theorem edited_tilt {L : ℝ} {n k : ℕ} (P : Packing L n) {s t : ℝ}
    (side : (k:ℝ)*s=L) (hs : 0<s) (ht : 0≤t) :
    let U := fun C : Cell k => decide (t≤cellTilt (s:=s) P C)
    ∀ i, tilt ((editPacking P side hs U).tile i)≤t := by
  intro U i
  change tilt (editedTile P s U ((Fintype.equivFin _).symm i))≤t
  generalize (Fintype.equivFin _).symm i=idx
  cases idx with
  | inr j => exact (grid_tilt _).le.trans ht
  | inl j =>
    have z := inside_closed (P.tile j) (center_inside _)
    have h := P.contained j z
    have w := center_clear_wall P j
    obtain ⟨C,hc,eval⟩ := sample_cell hs side _ h.1 w.1 h.2.2.1 w.2
    have col := (Finset.mem_filter.mp j.property).2 _ z
    rw [eval U] at col
    have nothi : cellTilt (s:=s) P C<t := by simpa [U] using col
    exact (tile_le_cell P C ((touches _ _ _ _).mpr ⟨_,z,hc⟩)).trans nothi.le

/-- For every unrestricted packing there really exists another unrestricted
packing with small rotations, controlled waste and no energy increase. -/
theorem angular_cutoff_packing {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 1≤L) {t : ℝ} (ht : 0<t) :
    ∃ (n' : ℕ) (Q : Packing L n'), waste L n' ≤ waste L n+5120000*geomConstant*waste L n/t ∧
      (∀ i, tilt (Q.tile i)≤2*t) ∧ (∑ i, tilt (Q.tile i)^2) ≤ ∑ i, tilt (P.tile i)^2 := by
  obtain ⟨m,s,side,hs,hs'⟩ := physical_mesh hL
  have h0 : 0≤L := by linarith
  have sp : 0<s := by linarith
  obtain ⟨lam,range,per⟩ := mesh_cutoff_threshold P h0 side hs hs' ht
  let U := fun C : Cell (m+1) => decide (lam≤cellTilt (s:=s) P C)
  refine ⟨_,editPacking P side sp U,?_,fun i => (edited_tilt P side sp (le_of_lt (ht.trans range.1)) i).trans range.2,
    edited_energy P side sp U⟩
  have actual := edited_waste P h0 side sp hs' U
  change (perimeterCount U:ℝ) ≤ _ at per
  apply actual.trans (add_le_add le_rfl _)
  exact (mul_le_mul_of_nonneg_left per (by norm_num : (0:ℝ)≤64)).trans_eq (by ring)

end PackingPhaseIII
