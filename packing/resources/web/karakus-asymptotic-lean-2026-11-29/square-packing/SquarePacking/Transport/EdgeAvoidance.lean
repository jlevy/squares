module

public import SquarePacking.Transport.CostControlledFlow
public import SquarePacking.Transport.SectionGeometry

/-! # Trajectories avoiding lateral edges and vertices

The inverse-label trace of a whole closed edge is compact. Intersecting that
image with the low-cost labels is equivalent to restricting the parameter
interval to low-cost points before applying the area formula. This keeps
tangencies, edge-following paths, and endpoints in the count.
-/

@[expose] public section
noncomputable section

open Set Function MeasureTheory
open scoped ENNReal

namespace SquarePacking
namespace TransverseFlow

variable {b : Point → ℝ} {t₀ : ℝ} (F : TransverseFlow b t₀)

/-- Incoming labels on the edges with fixed intrinsic transverse coordinate $u$. -/
def sideLabels {ι : Type*} (frame : ι → UnitSquare) (u : ℝ) : Set ℝ :=
  ⋃ i, (F.label ∘ (frame i).verticalLine u) '' Icc (-(1 / 2)) (1 / 2)

theorem measurableSet_sideLabels (hb : ContDiff ℝ 1 b) {ι : Type*} [Countable ι]
    (frame : ι → UnitSquare) (u : ℝ) : MeasurableSet (F.sideLabels frame u) := by
  have hc : Continuous F.label := continuous_iff_continuousAt.mpr
    (fun p => (F.hasFDerivAt_label hb p).continuousAt)
  exact MeasurableSet.iUnion fun i =>
    (isCompact_Icc.image (hc.comp ((frame i).continuous_verticalLine u))).isClosed.measurableSet

/-- Low-cost labels which never meet either closed lateral edge of any tile. -/
def survivingLabels {ι : Type*} (d : TransportDirection) (tile : ι → UnitSquare) (τ : ℝ) : Set ℝ :=
  F.lowCostLabels (d.wasteDensity tile) τ \
    (F.sideLabels (d.sectionTile ∘ tile) (-(1 / 2)) ∪ F.sideLabels (d.sectionTile ∘ tile) (1 / 2))

theorem measurableSet_survivingLabels (hb : ContDiff ℝ 1 b) {ι : Type*} [Countable ι]
    (d : TransportDirection) (tile : ι → UnitSquare) (τ : ℝ) :
    MeasurableSet (F.survivingLabels d tile τ) :=
  (F.measurableSet_lowCostLabels hb (d.measurable_wasteDensity tile) τ).diff
    ((F.measurableSet_sideLabels hb _ _).union (F.measurableSet_sideLabels hb _ _))

theorem avoids_lateralEdges {ι : Type*} {d : TransportDirection} {tile : ι → UnitSquare}
    {τ l : ℝ} (hl : l ∈ F.survivingLabels d tile τ) (t : ℝ) (i : ι) :
    (F.position t l, t) ∉ (d.sectionTile (tile i)).lateralEdges := by
  have side (u : ℝ) {s : ℝ} (hs : s ∈ Icc (-(1 / 2)) (1 / 2))
      (he : (d.sectionTile (tile i)).verticalLine u s = (F.position t l, t)) :
      l ∈ F.sideLabels (d.sectionTile ∘ tile) u :=
    mem_iUnion.mpr ⟨i, s, hs, (congrArg F.label he).trans (F.label_position t l)⟩
  rintro (⟨s, hs, he⟩ | ⟨s, hs, he⟩)
  · exact hl.2 (Or.inl (side _ hs he))
  · exact hl.2 (Or.inr (side _ hs he))

end TransverseFlow

namespace CostControlledFlow

variable {ι : Type*} {tile : ι → UnitSquare} {d : TransportDirection} {K τ t₀ : ℝ}
  {F : TransverseFlow (d.velocity tile (K * τ)) t₀} (H : CostControlledFlow d tile K τ F)

include H in
/-- Transfer the trajectory estimates to a section point using its inverse label. -/
theorem at_label (z : Point) (hz : F.label z ∈ F.lowCostLabels (d.wasteDensity tile) τ) :
    |averagedInclination tile (d.physical z)| ≤ K * τ ∧
    transportSlope tile (K * τ) (d.physical z) = averagedSlope tile (d.physical z) ∧
    transportSecant tile (K * τ) (d.physical z) =
      2 * ((Real.cos (averagedInclination tile (d.physical z)))⁻¹ - 1) ∧
    ∀ i, d.physical z ∈ (tile i).closedTile → (tile i).inclination ≤ K * τ := by
  simpa only [F.position_label, Prod.mk.eta] using H.along_trajectory z.2 (F.label z) hz

include H in
private theorem side_contact_bound [Countable ι]
    (hpack : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    (hsmall : K * τ ≤ slopeCutoffAngle) {C : ℝ} (hC : 0 ≤ C)
    (hslope : ∀ i p, p ∈ (tile i).closedTile → (tile i).inclination ≤ slopeCutoffAngle →
      |averagedSlope tile p - Real.tan (tile i).signedAngle| ≤
        C * (localWaste (⋃ k, (tile k).closedTile)ᶜ 10 p).toReal)
    (u : ℝ) (hu : u ∈ Icc (-(1 / 2)) (1 / 2)) :
    volume (F.sideLabels (d.sectionTile ∘ tile) u ∩ F.lowCostLabels (d.wasteDensity tile) τ) ≤
      ENNReal.ofReal (2 * C) * (diskArea 12 * volume (⋃ i, (tile i).closedTile)ᶜ) := by
  let frame := d.sectionTile ∘ tile
  let U := (⋃ i, (tile i).closedTile)ᶜ
  let L := F.lowCostLabels (d.wasteDensity tile) τ
  let edge (i : ι) := (frame i).verticalLine u
  let trace (i : ι) := F.label ∘ edge i
  let S (i : ι) := Icc (-(1 / 2)) (1 / 2) ∩ trace i ⁻¹' L
  have hb : ContDiff ℝ 1 (d.velocity tile (K * τ)) :=
    (d.contDiff_velocity tile hpack _).of_le (by simp)
  have hL := F.measurableSet_lowCostLabels hb (d.measurable_wasteDensity tile) τ
  have hc : Continuous F.label := continuous_iff_continuousAt.mpr
    (fun p => (F.hasFDerivAt_label hb p).continuousAt)
  have hS (i : ι) : MeasurableSet (S i) := measurableSet_Icc.inter
    (hL.preimage (hc.comp ((frame i).continuous_verticalLine u)).measurable)
  have hframes : Pairwise fun i k => Disjoint (frame i).openTile (frame k).openTile := by
    intro i k h
    simpa only [frame, comp_apply, TransportDirection.openTile_sectionTile] using
      (hpack h).preimage d.physical
  have hcos (i : ι) : 0 < Real.cos (frame i).angle := by
    apply Real.cos_pos_of_mem_Ioo
    apply abs_lt.mp
    rw [show |(frame i).angle| = _ from d.abs_sectionTile_angle (tile i)]
    linarith [(tile i).inclination_le, Real.pi_pos]
  have hsum := tsum_lateralEdge_label_measure_le frame hframes (d.physical ⁻¹' U) 10 hC F.label
    (fun z => -(d.velocity tile (K * τ) z)) (fun z => F.jacobian z.2 (F.label z))
    (fun _ => u) (fun _ => hu) S hS (fun _ => inter_subset_left) (fun i _ => (hcos i).ne')
    (fun _ _ _ => F.hasFDerivAt_label hb _)
    (fun i s hs => (H.jacobian_bounds (edge i s).2 (trace i s) hs.2).1)
    (fun i s hs => by
      let z := edge i s
      have hz : z ∈ (frame i).closedTile := by
        rw [UnitSquare.closedTile, mem_preimage, UnitSquare.coord_verticalLine]
        exact ⟨hu, hs.1⟩
      have hp : d.physical z ∈ (tile i).closedTile := by
        simpa only [frame, comp_apply, d.closedTile_sectionTile, mem_preimage] using hz
      obtain ⟨_, hcap, _, htilt⟩ := H.at_label z hs.2
      change |-_ - Real.tan (d.sectionTile (tile i)).angle| ≤
        C * (localWaste (d.physical ⁻¹' U) 10 z).toReal
      rw [d.abs_velocity_tan_error, hcap, d.localWaste_preimage_physical]
      exact hslope i _ hp ((htilt i hp).trans hsmall))
  calc
    _ = volume (⋃ i, trace i '' S i) := by
      change volume ((⋃ i, trace i '' Icc (-(1 / 2)) (1 / 2)) ∩ L) = _
      simp only [iUnion_inter, S, image_inter_preimage]
    _ ≤ ∑' i, volume (trace i '' S i) := measure_iUnion_le _
    _ ≤ _ := by simpa only [d.volume_preimage_physical, show (10 : ℝ) + 1 + 1 = 12 by norm_num]
                  using hsum

universe u

/-- The extra labels removed at both lateral edges together have length at most a universal
constant times the uncovered area. The bound is independent of the cost threshold. -/
theorem exists_edgeContact_bound :
    ∃ A : ℝ≥0∞, A ≠ ⊤ ∧ ∀ {ι : Type u} [Countable ι] {tile : ι → UnitSquare}
      {d : TransportDirection} {K τ t₀ : ℝ} {F : TransverseFlow (d.velocity tile (K * τ)) t₀},
      CostControlledFlow d tile K τ F →
      (Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) →
      K * τ ≤ slopeCutoffAngle →
      volume (F.lowCostLabels (d.wasteDensity tile) τ \ F.survivingLabels d tile τ) ≤
        A * volume (⋃ i, (tile i).closedTile)ᶜ := by
  obtain ⟨C, hC, hslope⟩ := exists_averagedSlope_tan_bound.{u}
  let B := ENNReal.ofReal (2 * C) * diskArea 12
  have hB : B ≠ ⊤ := ENNReal.mul_ne_top ENNReal.ofReal_ne_top (diskArea_ne_top _)
  refine ⟨B + B, by simpa using hB, ?_⟩
  intro ι _ tile d K τ t₀ F H hd hsmall
  let L := F.lowCostLabels (d.wasteDensity tile) τ
  let R (u : ℝ) := F.sideLabels (d.sectionTile ∘ tile) u
  have hside (u : ℝ) (hu : u ∈ Icc (-(1 / 2)) (1 / 2)) :
      volume (R u ∩ L) ≤ B * volume (⋃ i, (tile i).closedTile)ᶜ := by
    simpa only [B, mul_assoc] using H.side_contact_bound hd hsmall hC.le (hslope ι tile hd) u hu
  have hset : L \ F.survivingLabels d tile τ ⊆ (R (-(1 / 2)) ∩ L) ∪ (R (1 / 2) ∩ L) := by
    rintro l ⟨hl, hn⟩
    have h : l ∈ R (-(1 / 2)) ∪ R (1 / 2) := by by_contra h; exact hn ⟨hl, h⟩
    exact h.elim (fun h => Or.inl ⟨h, hl⟩) (fun h => Or.inr ⟨h, hl⟩)
  rw [add_mul]
  exact (measure_mono hset).trans ((measure_union_le ..).trans
    (add_le_add (hside _ ⟨le_rfl, by norm_num⟩) (hside _ ⟨by norm_num, le_rfl⟩)))

include H in
/-- Occupation after removing all lateral contacts, evaluated at every final section. -/
theorem occupation_surviving [Countable ι]
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    (y : ℝ) {v : Point → ℝ≥0∞} (hv : Measurable v) :
    ∫⁻ x in F.position y '' F.survivingLabels d tile τ,
        ∫⁻ s in Iic y, v (d.physical (F.position s (F.label (x, y)), s)) ≤
      4 * ∫⁻ s in Iic y, ∫⁻ x, v (d.physical (x, s)) := by
  have hb : ContDiff ℝ 1 (d.velocity tile (K * τ)) :=
    (d.contDiff_velocity tile hd _).of_le (by simp)
  exact F.occupation hb (F.measurableSet_survivingLabels hb d tile τ)
    (fun s l hl => H.jacobian_bounds s l hl.1) y (w := v ∘ d.physical)
    (hv.comp d.physical.continuous.measurable)

end CostControlledFlow

/-- Stopping and discarding lateral contacts for a compactly confined tilted packing.
The exceptional-section budget is proportional to its actual uncovered area. -/
theorem exists_edgeAvoiding_flow :
    ∃ (K τ₀ : ℝ) (B : ℝ≥0∞), 0 < K ∧ 0 < τ₀ ∧ B ≠ ⊤ ∧
      2 * (K * τ₀) ≤ 1 / 2 ∧ K * τ₀ ≤ Real.pi / 32 ∧
      ∀ (ι : Type u) (tile : ι → UnitSquare),
        (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
        ∀ S : Set Point, IsCompact S → (∀ i, (tile i).inclination ≠ 0 → (tile i).openTile ⊆ S) →
        ∀ (d : TransportDirection) (τ : ℝ), 0 < τ → τ ≤ τ₀ →
        ∃ (t₀ : ℝ) (F : TransverseFlow (d.velocity tile (K * τ)) t₀),
          CostControlledFlow d tile K τ F ∧
          let G := F.survivingLabels d tile τ
          let E := volume (⋃ i, (tile i).closedTile)ᶜ
          volume Gᶜ ≤ B * E / ENNReal.ofReal τ ∧
          ∀ t, volume (F.position t '' Gᶜ) ≤ B * E / ENNReal.ofReal τ := by
  obtain ⟨K, δ, hK, hδ, hvel, hangle, hflow⟩ := exists_costControlled_flow.{u}
  obtain ⟨A, hA, hcontact⟩ := CostControlledFlow.exists_edgeContact_bound.{u}
  let D := diskArea 10
  let B := D + A + ENNReal.ofReal K * D
  have hD : D ≠ ⊤ := diskArea_ne_top _
  have hs := mul_le_mul_of_nonneg_left (min_le_left δ 1) hK.le
  refine ⟨K, min δ 1, B, hK, lt_min hδ zero_lt_one,
    ENNReal.add_ne_top.mpr ⟨ENNReal.add_ne_top.mpr ⟨hD, hA⟩,
      ENNReal.mul_ne_top ENNReal.ofReal_ne_top hD⟩, by linarith, hs.trans hangle, ?_⟩
  intro ι tile hd S hS ht d τ hτ hτ₀
  let : Countable ι := countable_tiles tile hd
  obtain ⟨t₀, F, H⟩ := hflow ι tile hd S hS ht d τ hτ (hτ₀.trans (min_le_left ..))
  let L := F.lowCostLabels (d.wasteDensity tile) τ
  let G := F.survivingLabels d tile τ
  let E := volume (⋃ i, (tile i).closedTile)ᶜ
  let T := ENNReal.ofReal τ
  have hb : ContDiff ℝ 1 (d.velocity tile (K * τ)) :=
    (d.contDiff_velocity tile hd _).of_le (by simp)
  have hsmall : K * τ ≤ slopeCutoffAngle := by
    unfold slopeCutoffAngle
    have h := (mul_le_mul_of_nonneg_left hτ₀ hK.le).trans (hs.trans hangle)
    linarith [Real.pi_pos]
  have hcost : volume Lᶜ ≤ D * E / T := by
    simpa only [L, D, E, T, d.lintegral_wasteDensity] using
      F.volume_compl_lowCostLabels_le hb (d.measurable_wasteDensity tile) hτ
  have hedge : volume (L \ G) ≤ A * E := by
    exact hcontact H hd hsmall
  have hex : volume Gᶜ ≤ D * E / T + A * E := by
    have hin : Gᶜ ⊆ Lᶜ ∪ (L \ G) := by
      intro l hl
      by_cases h : l ∈ L
      · exact Or.inr ⟨h, hl⟩
      · exact Or.inl h
    exact (measure_mono hin).trans ((measure_union_le ..).trans (add_le_add hcost hedge))
  have hpad (z : ℝ≥0∞) : z ≤ z / T := by
    apply (ENNReal.le_div_iff_mul_le (Or.inl (ENNReal.ofReal_pos.mpr hτ).ne')
      (Or.inl ENNReal.ofReal_ne_top)).mpr
    have hT : T ≤ 1 := by
      simpa only [ENNReal.ofReal_one] using ENNReal.ofReal_le_ofReal (hτ₀.trans (min_le_right ..))
    simpa only [mul_one] using mul_le_mul_right hT z
  have hsection (t : ℝ) : volume (F.position t '' Gᶜ) ≤ B * E / T := by
    have hJ := H.jacobian_budget t
    calc
      _ ≤ volume Gᶜ + ∫⁻ l, ENNReal.ofReal |F.jacobian t l - 1| :=
        section_image_le_measure_add_jacobian_error
          (F.measurableSet_survivingLabels hb d tile τ).compl
          (fun l _ => (F.hasDerivAt_position hb t l).hasDerivWithinAt)
      _ ≤ (D * E / T + A * E) + (ENNReal.ofReal K * D) * E :=
        add_le_add hex (by simpa only [mul_assoc] using hJ)
      _ ≤ (D * E / T + A * E / T) + ((ENNReal.ofReal K * D) * E) / T :=
        add_le_add (add_le_add le_rfl (hpad _)) (hpad _)
      _ = _ := by simp only [B, ENNReal.div_add_div_same, add_mul]
  refine ⟨t₀, F, H, ?_, hsection⟩
  simpa only [show F.position t₀ = id from funext F.initial, image_id] using hsection t₀

/-- The geometric and occupation part of the stopped-flow lemma. Initial discarded labels
and their images at every time cost at most $B E/τ$ in either packing direction. -/
theorem exists_edgeAvoiding_packingFlow :
    ∃ (K τ₀ : ℝ) (B : ℝ≥0∞), 0 < K ∧ 0 < τ₀ ∧ B ≠ ⊤ ∧
      2 * (K * τ₀) ≤ 1 / 2 ∧ K * τ₀ ≤ Real.pi / 32 ∧
      ∀ (ι : Type u) [Fintype ι] (a b : ℕ) (P : Packing ι a b) (d : TransportDirection)
        (τ : ℝ), 0 < τ → τ ≤ τ₀ →
        ∃ (t₀ : ℝ) (F : TransverseFlow (d.velocity P.gridCompletion (K * τ)) t₀),
          CostControlledFlow d P.gridCompletion K τ F ∧
          let G := F.survivingLabels d P.gridCompletion τ
          volume Gᶜ ≤ B * ENNReal.ofReal P.waste / ENNReal.ofReal τ ∧
          ∀ t, volume (F.position t '' Gᶜ) ≤ B * ENNReal.ofReal P.waste / ENNReal.ofReal τ := by
  obtain ⟨K, τ₀, B, hK, h₀, hB, hv, ha, hf⟩ := exists_edgeAvoiding_flow.{u}
  refine ⟨K, τ₀, B, hK, h₀, hB, hv, ha, ?_⟩
  intro ι _ a b P d τ hτ hτ₀
  simpa only [P.volume_gridCompletion_uncovered] using hf _ P.gridCompletion
    P.gridCompletion_disjoint _ (isCompact_Icc.prod isCompact_Icc) P.gridCompletion_tilted
    d τ hτ hτ₀

end SquarePacking
