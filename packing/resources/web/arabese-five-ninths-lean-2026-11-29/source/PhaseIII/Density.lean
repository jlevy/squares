module

public import PhaseIII.FieldCells

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators Classical

namespace PackingPhaseIII

/-- A half-open owner with the two floor identities and strict upper sides. -/
theorem owned_patch {L s : ℝ} {k : ℕ} (hs : 0<s) (side : (k:ℝ)*s=L) (z : ℂ)
    (a : 0≤z.re) (b : z.re<L) (c : 0≤z.im) (d : z.im<L) :
    ∃ C : Cell k, z∈patch s C := by
  have pick (x : ℝ) (hx : 0≤x) (hh : x<L) : ∃ i : Fin k, indexAt s x=i.val := by
    have hn : 0 ≤ indexAt s x := Int.floor_nonneg.mpr (div_nonneg hx hs.le)
    have hl : indexAt s x < (k:ℤ) := Int.floor_lt.mpr (by push_cast; exact (div_lt_iff₀ hs).mpr (by linarith))
    exact ⟨⟨(indexAt s x).toNat,by omega⟩,(Int.toNat_of_nonneg hn).symm⟩
  obtain ⟨i,hi⟩ := pick _ a b
  obtain ⟨j,hj⟩ := pick _ c d
  exact ⟨(i,j),(in_patch hs _).mpr ⟨hi,hj⟩⟩

theorem raster_on_patch {k : ℕ} (U : Cell k → Bool) {s : ℝ} (hs : 0<s) {C : Cell k} {z : ℂ}
    (hz : z∈patch s C) : raster s U z=U C := by
  obtain ⟨a,b⟩ := (in_patch hs _).mp hz
  rw [raster,a,b,lattice_fin]

noncomputable def densityCost (L s : ℝ) {k : ℕ} (β : Cell k → ℝ) (q : Tile) :=
  ∫ z in q.inside, |L*tilt q^2-field s β z|

private theorem budget_per_tile {L s : ℝ} {k : ℕ} (hs : 0<s) (β : Cell k→ℝ) (q : Tile)
    (v : Cell k → ℝ) (v0 : ∀ C, 0≤v C) (small : s≤1/4)
    (bound : ∀ᵐ z ∂volume.restrict q.inside,
      |L*tilt q^2-field s β z| ≤ ∑ C, (patch s C).indicator (fun _ => v C) z) :
    densityCost L s β q≤∑ C, v C := by
  let f := fun C : Cell k => (patch s C).indicator (fun _ : ℂ => v C)
  have hi (C) : Integrable (f C) := (integrableOn_const (hs := (show volume (patch s C)≠⊤ by
    rw [patch_area hs.le]; exact ENNReal.ofReal_ne_top))).integrable_indicator (measurable_patch _ _)
  have all := integrable_finset_sum Finset.univ (fun i _ => hi i)
  have fi : IsFiniteMeasure (volume.restrict q.inside) := isFiniteMeasure_restrict.mpr (by rw [interior_area]; simp)
  have term : IntegrableOn (fun z => |L*tilt q^2-field s β z|) q.inside :=
    ((integrable_const _).sub (integrable_field hs β).integrableOn).abs
  have bd := integral_mono_ae term all.integrableOn bound
  have w (z : ℂ) : 0≤ ∑ C, f C z := Finset.sum_nonneg (fun C _ => indicator_nonneg (fun _ _ => v0 C) _)
  have ex := setIntegral_le_integral all (Filter.Eventually.of_forall w) (s:=q.inside)
  apply (bd.trans ex).trans
  rw [integral_finset_sum _ (fun i _ => hi i)]
  apply Finset.sum_le_sum
  intro C _
  rw [show (∫ z, f C z) = volume.real (patch s C)*v C from integral_indicator_const _ (measurable_patch _ _),
    measureReal_def,patch_area hs.le,ENNReal.toReal_ofReal (sq_nonneg _)]
  exact mul_le_of_le_one_left (v0 C) (by nlinarith [mul_nonneg (by linarith : 0≤1-s) (by linarith : 0≤1+s)])

theorem edited_density {L s t : ℝ} {n m : ℕ} (P : Packing L n) (hL : 0≤L)
    (side : ((m+1:ℕ):ℝ)*s=L) (hs : 1/5≤s) (hs' : s≤1/4) :
    let U := fun C : Cell (m+1) => decide (t≤cellTilt (s:=s) P C)
    let Q := editPacking P side (show 0<s by linarith) U
    (∑ i, densityCost L s (coefficient (k:=m+1) (s:=s) P t) (Q.tile i)) ≤
      L*(360000*geomConstant*waste L n) := by
  intro U Q
  have sp : 0<s := by linarith
  let β : Cell (m+1)→ℝ := coefficient (s:=s) P t
  let g := fun (i : Fin n) (C : Cell (m+1)) =>
    if i∈touching P s C then L*|tilt (P.tile i)-cellTilt (s:=s) P C| else 0
  have g0 (i C) : 0≤g i C := by dsimp [g]; split_ifs <;> positivity
  have kept_bound (i : ↥(kept P s U)) : densityCost L s β (P.tile i)≤∑ C, g i C := by
    apply budget_per_tile sp β (P.tile i) (g i) (g0 i) hs'
    filter_upwards [ae_restrict_of_ae (ae_owner_eligible L),ae_restrict_mem (measurable_interior (P.tile i))] with z hz hi
    have h := inside_closed _ hi
    have con := P.contained i h
    obtain ⟨C,hc⟩ := owned_patch sp side z con.1 (lt_of_le_of_ne con.2.1 hz.1) con.2.2.1 (lt_of_le_of_ne con.2.2.2 hz.2)
    have idx := (touches _ _ _ _).mpr ⟨z,h,patch_closed C hc⟩
    have low := (Finset.mem_filter.mp i.property).2 z h
    rw [raster_on_patch U sp hc] at low
    have below : ¬t≤cellTilt (s:=s) P C := of_decide_eq_false low
    rw [eval_patch sp C hc,show β C=L*cellTilt (s:=s) P C^2 by simp [β,coefficient,truncateCoeff,below],
      ←mul_sub,sq_sub_sq,abs_mul,abs_mul,abs_of_nonneg hL,abs_of_nonneg (add_nonneg (tilt_nonneg _) (cellTilt_bounds _ _).1)]
    have hj : tilt (P.tile i)+cellTilt (s:=s) P C≤1 := by linarith [(tilt_le_half (P.tile i)),(cellTilt_bounds (s:=s) P C).2]
    have local_bd := mul_le_of_le_one_right (abs_nonneg (tilt (P.tile i)-cellTilt (s:=s) P C)) hj
    have single := Finset.single_le_sum (s:=Finset.univ) (f:=fun D : Cell (m+1) => (patch s D).indicator (fun _ => g i D) z)
          (fun D _ => indicator_nonneg (fun _ _ => g0 _ _) _) (Finset.mem_univ C)
    rw [Set.indicator_of_mem hc,show g i C=L*|tilt (P.tile i)-cellTilt (s:=s) P C| by simp [g,idx]] at single
    simpa only [mul_comm (tilt (P.tile i)+cellTilt (s:=s) P C)] using (mul_le_mul_of_nonneg_left local_bd hL).trans single
  have fresh_bound (i : ↥(filled L s U)) : densityCost L s β (gridTile i.val)≤0 := by
    rw [densityCost,grid_tilt]; norm_num
    have eq : (fun z => |field s β z|) =ᵐ[volume.restrict (gridTile i.val).inside] fun _ => 0 := by
      filter_upwards [ae_restrict_mem (measurable_interior (gridTile i.val))] with z hz
      have col := (Finset.mem_filter.mp i.property).2 z (inside_closed _ hz)
      unfold raster latticeValue at col
      split at col
      next h =>
        let C : Cell (m+1) := (⟨(indexAt s z.re).toNat,by omega⟩,⟨(indexAt s z.im).toNat,by omega⟩)
        have mC : z∈patch s C := (in_patch sp _).mpr ⟨(Int.toNat_of_nonneg h.1.1).symm,(Int.toNat_of_nonneg h.2.1).symm⟩
        have high : t≤cellTilt (s:=s) P C := of_decide_eq_true col
        simp [eval_patch sp C mC,β,coefficient,truncateCoeff,high]
      next => contradiction
    rw [integral_congr_ae eq]; simp
  let cost := fun i => densityCost L s β (editedTile P s U i)
  change (∑ i, cost ((Fintype.equivFin _).symm i))≤_
  rw [(Fintype.equivFin _).symm.sum_comp cost,Fintype.sum_sum_type]
  have old := Finset.sum_le_sum (s:=Finset.univ) (fun i _ => kept_bound i)
  have fresh := Finset.sum_le_sum (s:=Finset.univ) (fun i _ => fresh_bound i)
  change _ ≤ _ at old; simp only [Finset.sum_const_zero] at fresh
  have old_all : (∑ i : ↥(kept P s U), ∑ C, g i C) ≤ ∑ i : Fin n, ∑ C, g i C := by
    rw [Finset.sum_coe_sort (kept P s U) (fun i => ∑ C, g i C)]
    exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _) (fun i _ _ => Finset.sum_nonneg (fun C _ => g0 i C))
  have first := add_le_add (old.trans old_all) fresh
  simp only [add_zero] at first
  apply first.trans
  rw [Finset.sum_comm]
  simp only [g,←Finset.sum_filter,Finset.filter_mem_eq_inter,Finset.univ_inter]
  simp_rw [←Finset.mul_sum]
  exact mul_le_mul_of_nonneg_left (total_incell_error P hL hs hs') hL

end PackingPhaseIII
