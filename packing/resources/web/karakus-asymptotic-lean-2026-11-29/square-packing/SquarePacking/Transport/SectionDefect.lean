module

public import SquarePacking.Transport.PackingPhase

/-! # Phase-defective sections of a packing flow -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

/-- Endpoints at which the phase is a fixed distance from the integer-grid phase. -/
def TransportDirection.defectiveSection {ι : Type*} (d : TransportDirection)
    (tile : ι → UnitSquare) (y η : ℝ) : Set ℝ := {x | η ≤ ‖d.phase tile (x, y) - 1‖}

theorem TransportDirection.measurableSet_defectiveSection {ι : Type*} (d : TransportDirection)
    (tile : ι → UnitSquare) (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    (y η : ℝ) : MeasurableSet (d.defectiveSection tile y η) := measurableSet_le measurable_const
  ((((d.measurable_phase tile hd).comp (measurable_id.prodMk measurable_const)).sub
    measurable_const).norm)

universe u

/-- The phase-defective width estimate of §3. The boundary trace convention gives it on
every section, including a prescribed seam. The constants depend only on the defect threshold. -/
theorem exists_phaseDefect_section_bound {η : ℝ} (hη : 0 < η) :
    ∃ C K δ : ℝ, 0 < C ∧ 1 ≤ K ∧ 0 < δ ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℕ}
      (P : Packing ι a b) (d : TransportDirection) {τ : ℝ}, 0 < τ → τ ≤ δ → ∀ y : ℝ,
      volume (d.defectiveSection P.gridCompletion y η) ≤
        ENNReal.ofReal (C * (P.waste / τ + P.smallAngleEnergy (K * τ))) := by
  obtain ⟨K, τ₀, B, hK, h₀, hB, hv, hangle, hflow⟩ := exists_edgeAvoiding_packingFlow.{u}
  obtain ⟨A, hA, hphase⟩ := exists_packing_phase_control.{u}
  let m := η / 2
  let L := 2 * Real.pi * 4 / m
  let δ := min τ₀ (min 1 (m / (A * K)))
  have hm : 0 < m := half_pos hη
  have hL : 0 < L := by dsimp [L]; positivity
  have hδ : 0 < δ := lt_min h₀ (lt_min zero_lt_one (by positivity))
  refine ⟨B.toReal + L, max K 1, δ, add_pos_of_nonneg_of_pos ENNReal.toReal_nonneg hL,
    le_max_right .., hδ, ?_⟩
  intro ι _ a b P d τ hτ hτδ y
  have hτ₀ := hτδ.trans (min_le_left ..)
  have hτ₁ : τ ≤ 1 := hτδ.trans ((min_le_right ..).trans (min_le_left ..))
  have her : A * K * τ ^ 2 ≤ m := by
    have ht : τ ≤ m / (A * K) := hτδ.trans ((min_le_right ..).trans (min_le_right ..))
    have hb := (le_div_iff₀ (mul_pos hA hK)).mp ht
    exact (mul_le_mul_of_nonneg_left (by nlinarith : τ ^ 2 ≤ τ) (mul_pos hA hK).le).trans
      (by rwa [mul_comm])
  have hKτ := mul_le_mul_of_nonneg_left hτ₀ hK.le
  have hcut : K * τ ≤ slopeCutoffAngle := (hKτ.trans hangle).trans
    (by unfold slopeCutoffAngle; linarith [Real.pi_pos])
  obtain ⟨t₀, F, H, _, himg⟩ := hflow ι a b P d τ hτ hτ₀
  let tile := P.gridCompletion
  let G := F.position y '' F.survivingLabels d tile τ
  let D := d.defectiveSection tile y η
  let ρ := phaseDriftDensity tile (K * τ)
  let I (x : ℝ) := ∫⁻ s in Iic y, ρ (d.physical (F.sectionPath (F.label (x, y)) s))
  let E := P.waste
  let Q := P.smallAngleEnergy (K * τ)
  have hE : 0 ≤ E := P.waste_nonneg (by positivity) (by positivity)
  have hQ : 0 ≤ Q := P.smallAngleEnergy_nonneg _
  have hD := d.measurableSet_defectiveSection tile P.gridCompletion_disjoint y η
  have hG : MeasurableSet G :=
    (F.sectionEquiv y).toHomeomorph.toMeasurableEquiv.measurableSet_image.mpr
      (F.measurableSet_survivingLabels ((d.contDiff_velocity tile P.gridCompletion_disjoint _).of_le
        (by simp)) d tile τ)
  have hρ := measurable_phaseDriftDensity tile P.gridCompletion_disjoint (K * τ)
  have hocc : ∫⁻ x in G, I x ≤ 4 * (ENNReal.ofReal E + ENNReal.ofReal Q) := by
    apply (H.occupation_surviving P.gridCompletion_disjoint y hρ).trans
    exact mul_le_mul_right ((d.lintegral_sections_le ρ hρ y).trans_eq
      (P.lintegral_phaseDriftDensity _)) _
  have hpt (x : ℝ) (hx : x ∈ D ∩ G) : ENNReal.ofReal m ≤ ENNReal.ofReal (2 * Real.pi) * I x := by
    obtain ⟨hxD, l, hl, rfl⟩ := hx
    have h := (hphase P H hK hτ (by linarith) hcut hl y).1
    have hv' : ENNReal.ofReal η ≤ ‖d.phase tile (F.sectionPath l y) - 1‖ₑ := by
      rw [← ofReal_norm]
      exact ENNReal.ofReal_le_ofReal hxD
    have hh := hv'.trans (h.trans (add_le_add (ENNReal.ofReal_le_ofReal her) le_rfl))
    have he : ENNReal.ofReal η = ENNReal.ofReal m + ENNReal.ofReal m := by
      rw [← ENNReal.ofReal_add hm.le hm.le, show m + m = η by dsimp [m]; ring]
    rw [he] at hh
    simpa only [I, F.label_position] using ENNReal.le_of_add_le_add_left ENNReal.ofReal_ne_top hh
  have hmass : volume (D ∩ G) * ENNReal.ofReal m ≤
      ENNReal.ofReal (2 * Real.pi) * (4 * (ENNReal.ofReal E + ENNReal.ofReal Q)) := calc
    _ = ∫⁻ _x in D ∩ G, ENNReal.ofReal m := by simp [mul_comm]
    _ ≤ ∫⁻ x in D ∩ G, ENNReal.ofReal (2 * Real.pi) * I x := setLIntegral_mono' (hD.inter hG) hpt
    _ ≤ ∫⁻ x in G, ENNReal.ofReal (2 * Real.pi) * I x := lintegral_mono_set inter_subset_right
    _ ≤ _ := by rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]; exact mul_le_mul_right hocc _
  have hgood : volume (D ∩ G) ≤ ENNReal.ofReal (L * (E + Q)) := by
    rw [show L * (E + Q) = (2 * Real.pi * (4 * (E + Q))) / m by dsimp [L]; ring,
      ENNReal.ofReal_div_of_pos hm, ENNReal.ofReal_mul (by positivity : 0 ≤ 2 * Real.pi),
      ENNReal.ofReal_mul (by norm_num : 0 ≤ (4 : ℝ)), ENNReal.ofReal_add hE hQ]
    exact (ENNReal.le_div_iff_mul_le (Or.inl (ENNReal.ofReal_pos.mpr hm).ne')
      (Or.inl ENNReal.ofReal_ne_top)).mpr (by simpa using hmass)
  have hexc : volume Gᶜ ≤ B * ENNReal.ofReal E / ENNReal.ofReal τ := by
    simpa only [G, ← image_compl_eq (F.bijective y)] using himg y
  have hEτ : E ≤ E / τ := (le_div_iff₀ hτ).mpr (mul_le_of_le_one_right hE hτ₁)
  have hQ' : Q ≤ P.smallAngleEnergy (max K 1 * τ) :=
    P.monotone_smallAngleEnergy (mul_le_mul_of_nonneg_right (le_max_left ..) hτ.le)
  calc
    volume D ≤ volume (Gᶜ ∪ (D ∩ G)) := by
      apply measure_mono
      intro x hx
      by_cases hg : x ∈ G
      · exact Or.inr ⟨hx, hg⟩
      · exact Or.inl hg
    _ ≤ volume Gᶜ + volume (D ∩ G) := measure_union_le ..
    _ ≤ B * ENNReal.ofReal E / ENNReal.ofReal τ + ENNReal.ofReal (L * (E + Q)) :=
      add_le_add hexc hgood
    _ = ENNReal.ofReal (B.toReal * (E / τ) + L * (E + Q)) := by
      rw [ENNReal.ofReal_add (by positivity) (by positivity),
        ENNReal.ofReal_mul ENNReal.toReal_nonneg, ENNReal.ofReal_toReal hB,
        ENNReal.ofReal_div_of_pos hτ, mul_div_assoc]
    _ ≤ _ := by
      apply ENNReal.ofReal_le_ofReal
      rw [add_mul]
      exact add_le_add (mul_le_mul_of_nonneg_left (le_add_of_nonneg_right (hQ.trans hQ'))
        ENNReal.toReal_nonneg) (mul_le_mul_of_nonneg_left (add_le_add hEτ hQ') hL.le)

end SquarePacking
