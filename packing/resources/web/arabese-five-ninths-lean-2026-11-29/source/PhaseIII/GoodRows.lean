module

public import PhaseIII.FieldCells

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators Classical ENNReal

namespace PackingPhaseIII

/-- Positive-measure selection of actual macroscopic rows. The good set is
chosen from the original packing, uniformly for *all* cutoff values. -/
theorem good_rows {L s : ℝ} {n m : ℕ} (P : Packing L n) (hL : 1≤L)
    (side : ((m+1:ℕ):ℝ)*s=L) (hs : 1/5≤s) (hs' : s≤1/4) :
    ∃ G : Set ℝ, MeasurableSet G ∧ G ⊆ Icc (1/4) (3/4) ∧ 1/4≤volume.real G ∧
      ∀ {t : ℝ}, 0<t → ∀ z : ℂ, z.im∈G →
        field (s/L) (coefficient (k:=m+1) (s:=s) P t) z ≤
          L*(4*(1+40000*geomConstant*waste L n)/((m+1:ℕ):ℝ))^2 := by
  let k := m+1
  have kp : 0<(k:ℝ) := by dsimp [k]; positivity
  have lp : 0<L := by linarith
  let V := fun r : Fin k => lineVar (fun i => cellTilt (s:=s) P (lineCell true r i))
  have H := mesh_variation P true lp.le side hs hs'
  let A := 1+40000*geomConstant*waste L n
  have sumV : (∑ r, V r)<A := by dsimp [V,A]; linarith
  have V0 (r : Fin k) : 0≤V r := by
    dsimp [V,lineVar]
    positivity
  have a0 : 0<A := (Finset.sum_nonneg (fun r _ => V0 r)).trans_lt sumV
  let cap := 4*A/(k:ℝ)
  have cp : 0<cap := by dsimp [cap]; positivity
  let bad := Finset.univ.filter fun i : Fin k => cap<V i
  have small : (bad.card:ℝ)*cap ≤ A := calc
    (bad.card:ℝ)*cap = ∑ _i ∈ bad, cap := by simp [nsmul_eq_mul]
    _ ≤ ∑ i ∈ bad, V i := Finset.sum_le_sum (fun i hi => (Finset.mem_filter.mp hi).2.le)
    _ ≤ ∑ i, V i := Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _) (fun i _ _ => V0 i)
    _ ≤ A := sumV.le
  have small' : (bad.card:ℝ)*(s/L) ≤ 1/4 := by
    have scale : s/L=1/(k:ℝ) := (div_eq_div_iff lp.ne' kp.ne').mpr (by dsimp [k]; linarith)
    rw [scale]; dsimp [cap] at small
    rw [←mul_div_assoc,div_le_iff₀ kp] at small
    rw [←div_eq_mul_one_div,div_le_iff₀ kp]
    by_contra! bigger
    nlinarith [mul_pos (show 0<(bad.card:ℝ)*4-(k:ℝ) by linarith) a0]
  let B := ⋃ i ∈ bad, band (s/L) i
  let J : Set ℝ := Icc (1/4) (3/4)
  have Bm : MeasurableSet B := bad.measurableSet_biUnion (fun _ _ => measurableSet_Ico)
  have ss : 0<s/L := div_pos (by linarith) lp
  have bound : volume B ≤ (bad.card:ℝ≥0∞)*ENNReal.ofReal (s/L) := calc
    volume B ≤ ∑ i ∈ bad, volume (band (s/L) i) := measure_biUnion_finset_le _ _
    _ = _ := by simp [rowBand_area ss.le,nsmul_eq_mul]
  have bfin : volume B≠⊤ := (bound.trans_lt (by finiteness)).ne
  have bmass : volume.real B≤1/4 := by
    have hh := ENNReal.toReal_mono (by finiteness) bound
    simp only [ENNReal.toReal_mul,ENNReal.toReal_natCast,ENNReal.toReal_ofReal ss.le] at hh
    exact hh.trans small'
  have mJ : volume.real J=1/2 := by norm_num [J,measureReal_def,Real.volume_Icc]
  let G := J \ B
  have inc : J ⊆ G∪B := by intro x hx; by_cases h : x∈B; exact Or.inr h; exact Or.inl ⟨hx,h⟩
  have finiteG : volume G≠⊤ := ((measure_mono (show G⊆J from Set.diff_subset)).trans_lt (by dsimp [J]; rw [Real.volume_Icc]; exact ENNReal.ofReal_lt_top)).ne
  have mono := measureReal_mono inc ((measure_union_le G B).trans_lt (ENNReal.add_lt_top.mpr ⟨finiteG.lt_top,bfin.lt_top⟩)).ne
  refine ⟨G,measurableSet_Icc.diff Bm,Set.diff_subset,by linarith [measureReal_union_le (μ:=volume) G B],?_⟩
  intro t ht z hz
  change field (s/L) _ z ≤ L*cap^2
  unfold field latticeValue
  split
  next valid =>
    let i : Fin k := ⟨(indexAt (s/L) z.re).toNat,by omega⟩
    let j : Fin k := ⟨(indexAt (s/L) z.im).toNat,by omega⟩
    have yj : z.im∈band (s/L) j := (in_band ss _).mpr (Int.toNat_of_nonneg valid.2.1).symm
    have row : V j≤cap := le_of_not_gt fun badj => hz.2 (Set.mem_iUnion₂.mpr ⟨j,Finset.mem_filter.mpr ⟨Finset.mem_univ _,badj⟩,yj⟩)
    have val := variation_controls (fun a => cellTilt (s:=s) P (lineCell true j a)) i
    change |cellTilt (s:=s) P (i,j)|≤V j at val
    rw [abs_of_nonneg (cellTilt_bounds _ _).1] at val
    exact (coeff_bounds P lp.le ht (i,j)).2.2.trans (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (cellTilt_bounds _ _).1 (val.trans row) 2) lp.le)
  next => positivity

end PackingPhaseIII
