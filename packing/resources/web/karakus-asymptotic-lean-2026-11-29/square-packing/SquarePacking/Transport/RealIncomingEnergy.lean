module

public import SquarePacking.Transport.BoundaryFlow
public import SquarePacking.Transport.SimultaneousPrediction

/-! # Energy of trajectories entering a real rectangle from the other grid -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

/-- Points in the transverse span of a packing whose trajectory lies outside that
span at the comparison section. At the initial time this tests the incoming label. -/
def TransverseFlow.outsideSection {v : Point → ℝ} {s : ℝ} (F : TransverseFlow v s)
    (time width : ℝ) : Set Point :=
  {p | p.1 ∈ Icc 0 width ∧ F.position time (F.label p) ∉ Icc 0 width}

theorem TransverseFlow.measurableSet_outsideSection {v : Point → ℝ} {s : ℝ}
    (F : TransverseFlow v s) (cv : ContDiff ℝ 1 v) (time width : ℝ) :
    MeasurableSet (F.outsideSection time width) := by
  have cl : Continuous F.label := continuous_iff_continuousAt.mpr
    fun p => (F.hasFDerivAt_label cv p).continuousAt
  have cp : Continuous (F.position time) := F.continuous_position.comp
    (continuous_const.prodMk continuous_id)
  exact (measurableSet_Icc.preimage measurable_fst).inter
    ((measurableSet_Icc.preimage (cp.comp cl).measurable).compl)

universe u

/-- On every section the small-angle density is dominated by a function of the
section coordinate alone, with integral bounded by the cutoff times the waste. -/
theorem exists_pinwheel_section_density_bound :
    ∃ A > (0 : ℝ), ∀ (ι : Type u) [Fintype ι] {a b : ℝ} (P : Packing ι a b),
      0 ≤ a → 0 ≤ b → ∀ {t : ℝ}, 0 ≤ t → ∀ d : TransportDirection,
      ∃ Y : ℝ → ℝ≥0∞, Measurable Y ∧ (∫⁻ y, Y y) ≤ ENNReal.ofReal (t * (A * P.waste)) ∧
        ∀ p : Point, ENNReal.ofReal (P.smallAngleDensity t (d.physical p)) ≤ Y p.2 := by
  obtain ⟨A, hA, lines⟩ := exists_lineInclination_budget.{u}
  refine ⟨A, hA, ?_⟩
  intro ι _ a b P ha hb t ht d
  let tile := P.pinwheelCompletion
  let axis (p : Point) := (d.physical.symm p).2
  let β := lineInclination tile axis
  have hd := P.pinwheelCompletion_disjoint ha hb
  have vol := P.volume_pinwheelCompletion_uncovered ha
  have fin := ne_top_of_le_ne_top ENNReal.ofReal_ne_top vol.le
  obtain ⟨ix, iy, ib⟩ := lines _ tile hd _ (isCompact_Icc.prod isCompact_Icc)
    P.pinwheelCompletion_tilted fin
  rw [vol, ENNReal.toReal_ofReal (P.waste_nonneg ha hb)] at ib
  have ib' : Integrable β ∧ (∫ y, β y) ≤ A * P.waste := by
    cases d with
    | vertical => exact ⟨iy, (le_add_of_nonneg_left (integral_nonneg fun _ =>
        lineInclination_nonneg ..)).trans ib⟩
    | horizontal => exact ⟨ix, (le_add_of_nonneg_right (integral_nonneg fun _ =>
        lineInclination_nonneg ..)).trans ib⟩
  have mβ : Measurable β := measurable_lineInclination tile hd
    (ha := continuous_snd.comp d.physical.symm.continuous)
  refine ⟨fun y => ENNReal.ofReal (t * β y), (measurable_const.mul mβ).ennreal_ofReal, ?_, ?_⟩
  · rw [← ofReal_integral_eq_lintegral_ofReal (ib'.1.const_mul t) (ae_of_all _ fun y =>
      mul_nonneg ht (lineInclination_nonneg tile axis y)), integral_const_mul]
    exact ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_left ib'.2 ht)
  · intro p
    apply ENNReal.ofReal_le_ofReal
    have h : P.smallAngleDensity t (d.physical p) ≤
        t * lineInclination tile axis (axis (d.physical p)) :=
      P.smallAngleDensity_le_line_of_completion _ ht axis _
    simpa only [axis, β, d.physical.symm_apply_apply] using h

/-- After normalization the small-angle energy of the wrong incoming labels is
at most a constant times T/E, uniformly in the dimensions and the comparison
section. Both coordinates use the same constant. -/
theorem exists_pinwheel_outsideSection_energy :
    ∃ C > (0 : ℝ), ∀ (ι : Type u) [Fintype ι] {a b : ℝ} (P : Packing ι a b),
      0 ≤ a → 0 ≤ b → 0 < P.waste → ∀ {T : ℝ}, 0 ≤ T →
      ∀ (d : TransportDirection) (r s : ℝ)
        (F : TransverseFlow (d.velocity P.pinwheelCompletion r) s) (time : ℝ),
      (∫⁻ p in d.scaledSection (P.waste ^ 2) ⁻¹' F.outsideSection time (d.width a b),
        ENNReal.ofReal (P.normalizedDensity T p)) ≤ ENNReal.ofReal (C * (T / P.waste)) := by
  obtain ⟨D, hD, disp⟩ := exists_flow_displacement_bound.{u}
  obtain ⟨A, hA, projection⟩ := exists_pinwheel_section_density_bound.{u}
  refine ⟨2 * D * A, by positivity, ?_⟩
  intro ι _ a b P ha hb hE T hT d r s F time
  let E := P.waste
  let tile := P.pinwheelCompletion
  let t := T / E
  let ρ (p : Point) := ENNReal.ofReal (P.smallAngleDensity t (d.physical p))
  let W := d.width a b
  let G := F.outsideSection time W
  let z := D * E
  have ht : 0 ≤ t := div_nonneg hT hE.le
  have hz : 0 ≤ z := mul_nonneg hD.le hE.le
  have hd := P.pinwheelCompletion_disjoint ha hb
  have vol := P.volume_pinwheelCompletion_uncovered ha
  have fin := ne_top_of_le_ne_top ENNReal.ofReal_ne_top vol.le
  have mG : MeasurableSet G := F.measurableSet_outsideSection
    ((d.contDiff_velocity tile hd r).of_le (by simp)) _ _
  have width (y : ℝ) : volume ((fun x => (x, y)) ⁻¹' G) ≤ ENNReal.ofReal (2 * z) := by
    have incl : (fun x => (x, y)) ⁻¹' G ⊆ Icc 0 z ∪ Icc (W - z) W := by
      intro x hx
      obtain ⟨hx₀, hx₁⟩ := hx.1
      have hf := disp _ tile hd _ (isCompact_Icc.prod isCompact_Icc) P.pinwheelCompletion_tilted
        fin d r s F (F.label (x, y)) time y
      rw [vol, ENNReal.toReal_ofReal hE.le, F.position_label (x, y)] at hf
      obtain ⟨hlo, hhi⟩ := abs_le.mp hf
      by_cases hl : F.position time (F.label (x, y)) < 0
      · exact .inl ⟨hx₀, by dsimp only [z, E]; linarith⟩
      · have hr : W < F.position time (F.label (x, y)) :=
          lt_of_not_ge fun hr => hx.2 ⟨le_of_not_gt hl, hr⟩
        exact .inr ⟨by dsimp only [z, E]; linarith, hx₁⟩
    apply (measure_mono incl).trans ((measure_union_le _ _).trans_eq ?_)
    rw [Real.volume_Icc, Real.volume_Icc, sub_zero, sub_sub_cancel, ← ENNReal.ofReal_add hz hz,
      two_mul]
  obtain ⟨Y, mY, hY, hrow⟩ := projection ι P ha hb ht d
  have mρ : Measurable ρ := ((P.measurable_smallAngleDensity t).comp
    d.physical.continuous.measurable).ennreal_ofReal
  have mass := weighted_sections_le mG mρ (measurable_const (a := (1 : ℝ≥0∞))) mY hrow
    (fun y => by simpa only [lintegral_const, Measure.restrict_apply_univ, one_mul] using width y)
  have scaled := P.lintegral_normalizedDensity_section hE T d mG (fun _ => 1)
  simp only [mul_one] at scaled mass
  rw [scaled]
  apply (mul_le_mul_right (mass.trans (mul_le_mul_left hY _)) _).trans_eq
  rw [← ENNReal.ofReal_mul (by positivity : 0 ≤ t * (A * E)),
    ← ENNReal.ofReal_mul (by positivity : 0 ≤ (P.waste ^ 2)⁻¹)]
  congr 1
  dsimp only [z, t, E]
  field_simp

/-- The same incoming-label bound on the whole plane. The original energy
vanishes outside the transverse span of the rectangle. -/
theorem exists_pinwheel_outside_label_energy :
    ∃ C > (0 : ℝ), ∀ (ι : Type u) [Fintype ι] {a b : ℝ} (P : Packing ι a b),
      0 ≤ a → 0 ≤ b → 0 < P.waste → ∀ {T : ℝ}, 0 ≤ T →
      ∀ (d : TransportDirection) (r s : ℝ)
        (F : TransverseFlow (d.velocity P.pinwheelCompletion r) s),
      let z := d.scaledSection (P.waste ^ 2)
      (∫⁻ p in (z ⁻¹' (F.label ⁻¹' Icc 0 (d.width a b)))ᶜ,
        ENNReal.ofReal (P.normalizedDensity T p)) ≤ ENNReal.ofReal (C * (T / P.waste)) := by
  obtain ⟨C, hC, bound⟩ := exists_pinwheel_outsideSection_energy.{u}
  refine ⟨C, hC, ?_⟩
  intro ι _ a b P ha hb hE T hT d r s F z
  let W := d.width a b
  let L := P.waste ^ 2
  let ρ (p : Point) := ENNReal.ofReal (P.normalizedDensity T p)
  have cv : ContDiff ℝ 1 (d.velocity P.pinwheelCompletion r) :=
    (d.contDiff_velocity _ (P.pinwheelCompletion_disjoint ha hb) r).of_le (by simp)
  have cl : Continuous F.label := continuous_iff_continuousAt.mpr
    fun p => (F.hasFDerivAt_label cv p).continuousAt
  have mz := d.measurable_scaledSection L
  have hz (p : Point) (out : (z p).1 ∉ Icc 0 W) : ρ p = 0 := by
    have ho (i : ι) : L • p ∉ (P.tile i).openTile := by
      intro hi
      have h := P.openTile_subset i hi
      cases d with
      | vertical => exact out (Ioo_subset_Icc_self h.1)
      | horizontal => exact out (Ioo_subset_Icc_self h.2)
    change ENNReal.ofReal (L * P.weightDensity _ (L • p)) = 0
    rw [P.weightDensity_of_outside _ ho, mul_zero, ENNReal.ofReal_zero]
  apply le_trans _ (bound ι P ha hb hE hT d r s F s)
  change (∫⁻ p in (z ⁻¹' (F.label ⁻¹' Icc 0 W))ᶜ, ρ p) ≤
    ∫⁻ p in z ⁻¹' F.outsideSection s W, ρ p
  rw [← lintegral_indicator (((measurableSet_Icc.preimage cl.measurable).preimage mz).compl),
    ← lintegral_indicator ((F.measurableSet_outsideSection cv s W).preimage mz)]
  apply lintegral_mono fun p => ?_
  by_cases h : (z p).1 ∈ Icc 0 W
  · have hp : (d.scaledSection L p).1 ∈ Icc 0 W := h
    simp [indicator, TransverseFlow.outsideSection, F.initial, hp.1, hp.2, L]
  · simp [indicator, hz p h]

/-- The real-rectangle rigidity estimate already holds when the shorter side
is at most the four-thirds power of the waste. -/
theorem exists_realRigidity_of_short_side :
    ∃ A > (0 : ℝ), ∀ (ι : Type u) [Fintype ι] {a b : ℝ} (P : Packing ι a b),
      0 ≤ a → 0 ≤ b → 1 ≤ P.waste → min a b ≤ P.waste ^ (4 / 3 : ℝ) →
      P.smallAngleEnergy (P.waste ^ (-(2 / 3) : ℝ)) ≤ A * P.waste ^ (5 / 3 : ℝ) := by
  obtain ⟨A, hA, projection⟩ := exists_pinwheel_section_density_bound.{u}
  refine ⟨A, hA, ?_⟩
  intro ι _ a b P ha hb hE hshort
  let E := P.waste
  let t := E ^ (-(2 / 3) : ℝ)
  have hp : 0 < E := zero_lt_one.trans_le hE
  have ht : 0 ≤ t := Real.rpow_nonneg hp.le _
  have side (d : TransportDirection) : P.smallAngleEnergy t ≤ t * (A * E) * d.width a b := by
    let W := d.width a b
    have hW : 0 ≤ W := by cases d <;> assumption
    let G : Set Point := Prod.fst ⁻¹' Icc 0 W
    let ρ (p : Point) := ENNReal.ofReal (P.smallAngleDensity t (d.physical p))
    obtain ⟨Y, mY, hY, hrow⟩ := projection ι P ha hb ht d
    have mG : MeasurableSet G := measurableSet_Icc.preimage measurable_fst
    have mρ : Measurable ρ := ((P.measurable_smallAngleDensity t).comp
      d.physical.continuous.measurable).ennreal_ofReal
    have hwidth (y : ℝ) : (∫⁻ _ in (fun x => (x, y)) ⁻¹' G, (1 : ℝ≥0∞)) ≤ ENNReal.ofReal W := by
      change (∫⁻ _ in Icc 0 W, (1 : ℝ≥0∞)) ≤ _
      simp [Real.volume_Icc]
    have hm := weighted_sections_le mG mρ (measurable_const (a := (1 : ℝ≥0∞))) mY hrow hwidth
    have hz (p : Point) (hn : p ∉ G) : ρ p = 0 := by
      have out (i : ι) : d.physical p ∉ (P.tile i).openTile := by
        intro hi
        have hi' := P.openTile_subset i hi
        apply hn
        cases d with
        | vertical => exact Ioo_subset_Icc_self hi'.1
        | horizontal => exact Ioo_subset_Icc_self hi'.2
      simp only [ρ, Packing.smallAngleDensity, P.weightDensity_of_outside _ out,
        ENNReal.ofReal_zero]
    have hind : G.indicator ρ = ρ := by
      funext p
      by_cases h : p ∈ G <;> simp [h, hz]
    have hi : Integrable (P.smallAngleDensity t) := P.integrable_weightDensity _
    simp only [mul_one] at hm
    rw [← lintegral_indicator mG, hind, show (∫⁻ p, ρ p) = _ from
      d.lintegral_physical (fun p => ENNReal.ofReal (P.smallAngleDensity t p)),
      ← ofReal_integral_eq_lintegral_ofReal hi (ae_of_all _ (P.smallAngleDensity_nonneg t)),
      P.integral_smallAngleDensity] at hm
    have h := hm.trans (mul_le_mul_left hY _)
    rw [← ENNReal.ofReal_mul (by positivity : 0 ≤ t * (A * E)),
      ENNReal.ofReal_le_ofReal_iff (by positivity : 0 ≤ t * (A * E) * W)] at h
    exact h
  have hdim : P.smallAngleEnergy t ≤ t * (A * E) * min a b := by
    rcases le_total a b with h | h
    · rw [min_eq_left h]; exact side .vertical
    · rw [min_eq_right h]; exact side .horizontal
  apply (hdim.trans (mul_le_mul_of_nonneg_left hshort (by positivity : 0 ≤ t * (A * E)))).trans_eq
  calc
    _ = A * (E ^ (-(2 / 3) : ℝ) * E ^ (1 : ℝ) * E ^ (4 / 3 : ℝ)) := by
      rw [Real.rpow_one]; dsimp only [t, E]; ring
    _ = _ := by
      rw [← Real.rpow_add hp, ← Real.rpow_add hp]
      norm_num [E]

end SquarePacking
