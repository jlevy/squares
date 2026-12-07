module

public import PhaseIII.ControlledField

@[expose] public section

open Set MeasureTheory Complex PackingAudit
open scoped BigOperators Classical ENNReal

namespace PackingPhaseIII

noncomputable def band {k : ℕ} (s : ℝ) (i : Fin k) : Set ℝ :=
  Ico ((i.val:ℝ)*s) (((i.val:ℝ)+1)*s)

noncomputable def patch {k : ℕ} (s : ℝ) (C : Cell k) : Set ℂ :=
  Complex.measurableEquivRealProd ⁻¹' (band s C.1 ×ˢ band s C.2)

theorem measurable_patch {k : ℕ} (s : ℝ) (C : Cell k) : MeasurableSet (patch s C) :=
  (measurableSet_Ico.prod measurableSet_Ico).preimage Complex.measurableEquivRealProd.measurable

theorem patch_area {k : ℕ} {s : ℝ} (hs : 0≤s) (C : Cell k) :
    volume (patch s C)=ENNReal.ofReal (s^2) := by
  rw [patch,Complex.volume_preserving_equiv_real_prod.measure_preimage_equiv]
  change (volume.prod volume) _=_
  rw [Measure.prod_prod]
  simp only [band,Real.volume_Ico,show ∀ i : Fin k, ((i.val:ℝ)+1)*s-i.val*s=s by intro; ring,
    ←ENNReal.ofReal_mul hs,pow_two]

theorem in_band {k : ℕ} {s x : ℝ} (hs : 0<s) (i : Fin k) : x∈band s i ↔ indexAt s x=i.val := by
  rw [indexAt,Int.floor_eq_iff]
  simp only [Int.cast_natCast,band,mem_Ico,le_div_iff₀ hs,div_lt_iff₀ hs]

theorem in_patch {k : ℕ} {s : ℝ} {z : ℂ} (hs : 0<s) (C : Cell k) :
    z∈patch s C ↔ indexAt s z.re=C.1.val ∧ indexAt s z.im=C.2.val := by
  change (_∈band s C.1 ∧ _∈band s C.2) ↔ _
  rw [in_band hs,in_band hs]; rfl

theorem eval_patch {k : ℕ} {s : ℝ} {z : ℂ} (hs : 0<s) (C : Cell k) (hc : z∈patch s C) (v : Cell k→ℝ) :
    field s v z=v C := by
  obtain ⟨a,b⟩ := (in_patch hs C).mp hc
  rw [field,a,b,lattice_fin]

theorem patch_closed {k : ℕ} {s : ℝ} (C : Cell k) : patch s C ⊆ cell s C := by
  intro z hz
  change (_≤z.re ∧ z.re<_) ∧ (_≤z.im ∧ z.im<_) at hz
  change (_≤z.re ∧ z.re≤_) ∧ (_≤z.im ∧ z.im≤_)
  dsimp [midpoint]; refine ⟨⟨?_,?_⟩,⟨?_,?_⟩⟩ <;> linarith [hz.1.1,hz.1.2,hz.2.1,hz.2.2]

theorem field_expansion {k : ℕ} {s : ℝ} (hs : 0<s) (v : Cell k → ℝ) (z : ℂ) :
    field s v z = ∑ C, (patch s C).indicator (fun _ => v C) z := by
  by_cases h : ∃ C : Cell k, z∈patch s C
  · obtain ⟨C,mc⟩ := h
    rw [eval_patch hs C mc,Finset.sum_eq_single C,Set.indicator_of_mem mc]
    · intro D _ different
      apply Set.indicator_of_notMem
      intro md
      obtain ⟨a,b⟩ := (in_patch hs C).mp mc
      obtain ⟨c,d⟩ := (in_patch hs D).mp md
      exact different (Prod.ext (Fin.ext (by exact_mod_cast c.symm.trans a)) (Fin.ext (by exact_mod_cast d.symm.trans b)))
    · simp
  · push_neg at h
    simp only [Set.indicator_of_notMem (h _),Finset.sum_const_zero]
    unfold field latticeValue
    split
    next good =>
      let C : Cell k := (⟨(indexAt s z.re).toNat,by omega⟩,⟨(indexAt s z.im).toNat,by omega⟩)
      exact (h C ((in_patch hs C).mpr ⟨(Int.toNat_of_nonneg good.1.1).symm,(Int.toNat_of_nonneg good.2.1).symm⟩)).elim
    next => rfl

theorem integrable_field {k : ℕ} {s : ℝ} (hs : 0<s) (v : Cell k → ℝ) : Integrable (field s v) := by
  simp_rw [funext (field_expansion hs v)]
  apply integrable_finset_sum
  intro C _
  exact (integrableOn_const (hs := (show volume (patch s C) ≠ ⊤ by rw [patch_area hs.le]; finiteness))).integrable_indicator (measurable_patch _ _)

theorem rowBand_area {k : ℕ} {s : ℝ} (hs : 0≤s) (i : Fin k) : volume (band s i)=ENNReal.ofReal s := by
  rw [band,Real.volume_Ico]; congr 1; ring

/-- Away from the two upper sides (a null set), each contained point
has a genuine half-open owner. -/
theorem ae_owner_eligible (L : ℝ) : ∀ᵐ z : ℂ, z.re ≠ L ∧ z.im ≠ L := by
  have coord (b : Bool) :
      volume (Complex.measurableEquivRealProd ⁻¹' (if b then ({L}:Set ℝ) ×ˢ univ else univ ×ˢ ({L}:Set ℝ)))=0 := by
    rw [Complex.volume_preserving_equiv_real_prod.measure_preimage_equiv]
    cases b <;> change (volume.prod volume) _ = 0 <;> simp [Measure.prod_prod]
  have real : ∀ᵐ z : ℂ, z.re≠L := by
    rw [ae_iff]; convert coord true using 2; ext z; simp [Complex.measurableEquivRealProd_apply]
  have imag : ∀ᵐ z : ℂ, z.im≠L := by
    rw [ae_iff]; convert coord false using 2; ext z; simp [Complex.measurableEquivRealProd_apply]
  exact real.and imag

end PackingPhaseIII
