module

public import PhaseIII.Commutator

@[expose] public section

open Set PackingAudit Complex MeasureTheory
open scoped Pointwise BigOperators Classical

namespace PackingPhaseIII

def macroTile (L : ℝ) (q : Tile) : Set ℂ := (fun z : ℂ => L • z) ⁻¹' q.inside

theorem measurable_macro (L : ℝ) (q : Tile) : MeasurableSet (macroTile L q) :=
  (measurable_interior q).preimage (continuous_const_smul L).measurable

theorem macro_restrict {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E] {L : ℝ} (hL : 0<L)
    (S : Set ℂ) (f : ℂ→E) :
    (∫ X in (fun z : ℂ => L • z) ⁻¹' S, f X) = (L^2)⁻¹ • ∫ x in S, f (L⁻¹ • x) := by
  let g := fun x : ℂ => f (L⁻¹ • x)
  let U := (fun z : ℂ => L • z) ⁻¹' S
  have ep (x : ℂ) : g (L • x)=f x := by simp [g,smul_smul,hL.ne']
  have img : L • U=S := by
    ext x
    rw [mem_smul_set_iff_inv_smul_mem₀ hL.ne']
    change L • L⁻¹ • x ∈ S ↔ x∈S
    simp [smul_smul,hL.ne']
  have H := Measure.setIntegral_comp_smul_of_pos (volume : Measure ℂ) g U hL
  simpa only [ep,img,Complex.finrank_real_complex] using H

theorem macro_inside {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 0<L) (i : Fin n) :
    macroTile L (P.tile i) ⊆ container 1 := by
  intro z hz
  have h := P.contained i (inside_closed _ hz)
  change 0≤(L • z).re ∧ (L • z).re≤L ∧ 0≤(L • z).im ∧ (L • z).im≤L at h
  simp only [Complex.smul_re,Complex.smul_im,smul_eq_mul] at h
  change 0≤z.re ∧ z.re≤1 ∧ 0≤z.im ∧ z.im≤1
  exact ⟨nonneg_of_mul_nonneg_right h.1 hL,by nlinarith [h.2.1],nonneg_of_mul_nonneg_right h.2.2.1 hL,by nlinarith [h.2.2.2]⟩

noncomputable def tileSignal {L : ℝ} {n : ℕ} (P : Packing L n) (a : Tile→ℂ) (X : ℂ) :=
  ∑ i, (macroTile L (P.tile i)).indicator (fun _ => a (P.tile i)) X

theorem signal_measurable {L : ℝ} {n : ℕ} (P : Packing L n) (a : Tile→ℂ) : Measurable (tileSignal P a) :=
  Finset.measurable_sum _ (fun i _ => measurable_const.indicator (measurable_macro _ _))

theorem signal_on_tile {L : ℝ} {n : ℕ} (P : Packing L n) (a : Tile→ℂ) {X : ℂ} {i : Fin n}
    (hi : X∈macroTile L (P.tile i)) : tileSignal P a X=a (P.tile i) := by
  rw [tileSignal,Finset.sum_eq_single i,Set.indicator_of_mem hi]
  · intro j _ hj
    have miss : X∉macroTile L (P.tile j) := fun hz => Set.disjoint_left.mp (P.separate j i hj) hz hi
    simp [miss]
  · simp

theorem signal_off {L : ℝ} {n : ℕ} (P : Packing L n) (a : Tile→ℂ) {X : ℂ} (h : ∀ i, X∉macroTile L (P.tile i)) :
    tileSignal P a X=0 := by simp only [tileSignal,Set.indicator_of_notMem (h _),Finset.sum_const_zero]

theorem signal_bound {L : ℝ} {n : ℕ} (P : Packing L n) (a : Tile→ℂ) {C : ℝ} (hp : 0≤C)
    (b : ∀ i, ‖a (P.tile i)‖≤C) (X : ℂ) : ‖tileSignal P a X‖≤C := by
  by_cases h : ∃ i, X∈macroTile L (P.tile i)
  · obtain ⟨i,hi⟩ := h; rw [signal_on_tile P _ hi]; exact b i
  · rw [signal_off P _ (not_exists.mp h),norm_zero]; exact hp

theorem signal_integrable {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 0<L) (a : Tile→ℂ) : Integrable (tileSignal P a) := by
  apply integrable_finset_sum
  intro i _
  have fin : volume (container 1)<⊤ := by rw [container_area]; finiteness
  exact (integrableOn_const (hs:=(lt_of_le_of_lt (measure_mono (macro_inside P hL i)) fin).ne)).integrable_indicator (measurable_macro _ _)

theorem physical_div (x : ℂ) (L : ℝ) : L⁻¹ • x=x/(L:ℂ) := by
  rw [Complex.real_smul,Complex.ofReal_inv,div_eq_inv_mul]

/-- Convolution of actual tile phases is precisely the spread tile formula,
with its physical Jacobian. -/
theorem smooth_signal {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 0<L) (K : ℂ→ℂ) (ik : Integrable K)
    (a : Tile→ℂ) (Z : ℂ) :
    smooth K (tileSignal P a) Z = ((L^2:ℝ):ℂ)⁻¹ * ∑ i, a (P.tile i)*tileAverage L (P.tile i) K Z := by
  let f := fun X : ℂ => K (Z-X)*tileSignal P a X
  have rev (t : ℂ) : K t*tileSignal P a (Z-t)= f (Z-t) := by simp [f]
  simp only [smooth,rev,integral_sub_left_eq_self f volume Z]
  let G := fun i (X : ℂ) => (macroTile L (P.tile i)).indicator (fun x => a (P.tile i)*K (Z-x)) X
  have ie (i) : Integrable (G i) := ((ik.comp_sub_left Z).const_mul _).integrableOn.integrable_indicator (measurable_macro _ _)
  have eq (X) : f X=∑ i, G i X := by
    unfold f tileSignal; rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro i _
    by_cases h : X∈macroTile L (P.tile i) <;> simp [G,h,mul_comm]
  simp_rw [eq,integral_finset_sum _ (fun i _ => ie i)]
  rw [Finset.mul_sum]; apply Finset.sum_congr rfl
  intro i _
  rw [show (∫ x, G i x) = ∫ x in macroTile L (P.tile i), a (P.tile i)*K (Z-x) from integral_indicator (measurable_macro _ _),
      macroTile,macro_restrict hL,integral_const_mul,Complex.real_smul,Complex.ofReal_inv]
  simp only [physical_div,tileAverage]

theorem field_rescale {L : ℝ} (hL : 0<L) {k : ℕ} (s : ℝ) (v : Cell k→ℝ) (x : ℂ) :
    field (s/L) v (L⁻¹ • x)=field s v x := by
  have e (t : ℝ) : indexAt (s/L) (L⁻¹*t)=indexAt s t := by
    unfold indexAt; congr 1; field_simp
  simp only [field,Complex.smul_im,Complex.smul_re,smul_eq_mul,e]

end PackingPhaseIII
