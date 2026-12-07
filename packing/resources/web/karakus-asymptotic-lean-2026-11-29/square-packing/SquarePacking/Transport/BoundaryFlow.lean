module

public import SquarePacking.Transport.PackingPhase
public import SquarePacking.Geometry.RealExteriorGrid

/-! # Transport between opposite sides of a real rectangle

The transverse displacement between any two heights is bounded by the
integral of a row or column envelope for the slope. At each boundary point
the phase is the grid phase of its normal coordinate. These two facts allow
phase drift to be measured directly between the opposite sides.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

namespace TransportDirection

/-- The dimension parallel to the section. -/
def width : TransportDirection → ℝ → ℝ → ℝ
  | .vertical, a, _ => a
  | .horizontal, _, b => b

/-- The distance between the incoming and outgoing sides. -/
def height : TransportDirection → ℝ → ℝ → ℝ
  | .vertical, _, b => b
  | .horizontal, a, _ => a

theorem pinwheel_phase_on_boundary {ι : Type*} {a b : ℝ} (d : TransportDirection)
    (P : Packing ι a b) (ha : 0 ≤ a) (hb : 0 ≤ b) {x t : ℝ}
    (hx : x ∈ Icc 0 (d.width a b)) (ht : t = 0 ∨ t = d.height a b) :
    d.phase P.pinwheelCompletion (x, t) = gridPhase t := by
  have hrect : d.physical (x, t) ∈ rect a b := by
    cases d <;> rcases ht with rfl | rfl
    · exact ⟨hx, le_rfl, hb⟩
    · exact ⟨hx, hb, le_rfl⟩
    · exact ⟨⟨le_rfl, ha⟩, hx⟩
    · exact ⟨⟨ha, le_rfl⟩, hx⟩
  apply d.phase_outside
  intro i hi
  rw [d.openTile_sectionTile] at hi
  rcases i with i | ⟨q, z⟩
  · have h := P.openTile_subset i hi
    cases d <;> rcases ht with rfl | rfl
    · exact lt_irrefl _ h.2.1
    · exact lt_irrefl _ h.2.2
    · exact lt_irrefl _ h.1.1
    · exact lt_irrefl _ h.1.2
  · exact disjoint_left.mp (q.openTile_disjoint_rect a b z) hi hrect

end TransportDirection

theorem Packing.lintegral_phaseDriftDensity_pinwheel {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (ha : 0 ≤ a) (hb : 0 ≤ b) (r : ℝ) :
    ∫⁻ p, phaseDriftDensity P.pinwheelCompletion r p =
      ENNReal.ofReal P.waste + ENNReal.ofReal (P.smallAngleEnergy r) := by
  rw [← P.volume_pinwheelCompletion_uncovered ha]
  exact P.lintegral_phaseDriftDensity_of_completion
    (fun z : ExteriorQuadrant × (ℕ × ℕ) => z.1.cell a b z.2)
    (fun z => gridSquare_inclination (z.1.gridIndex z.2)) (P.pinwheelCompletion_disjoint ha hb) r

private theorem TransverseFlow.displacement_le_envelope {v : Point → ℝ} {t₀ : ℝ}
    (F : TransverseFlow v t₀) (hv : Continuous v) {M : ℝ → ℝ} (hi : Integrable M)
    (hM : ∀ p, |v p| ≤ M p.2) (l s t : ℝ) :
    |F.position t l - F.position s l| ≤ ∫ y, M y := by
  let w (u : ℝ) := v (F.position u l, u)
  have hw : Continuous w := hv.comp ((F.continuous_trajectory l).prodMk continuous_id)
  rw [← intervalIntegral.integral_eq_sub_of_hasDerivAt (fun z _ => F.velocity z l)
    (hw.intervalIntegrable s t), ← Real.norm_eq_abs,
    intervalIntegral.norm_integral_eq_norm_integral_uIoc]
  refine (norm_integral_le_integral_norm _).trans ((integral_mono
    (hw.norm.integrableOn_Icc.mono_set Ioc_subset_Icc_self) hi.integrableOn
    (fun z => hM (F.position z l, z))).trans ?_)
  exact setIntegral_le_integral hi (ae_of_all _ fun z => (abs_nonneg (v (0, z))).trans (hM (0, z)))

universe u

/-- A uniform displacement bound for every packing direction, threshold and label. -/
theorem exists_flow_displacement_bound :
    ∃ C > (0 : ℝ), ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      ∀ S : Set Point, IsCompact S → (∀ i, (tile i).inclination ≠ 0 → (tile i).openTile ⊆ S) →
      volume (⋃ i, (tile i).closedTile)ᶜ ≠ ⊤ → ∀ (d : TransportDirection) (r t₀ : ℝ)
      (F : TransverseFlow (d.velocity tile r) t₀) (l s t : ℝ),
      |F.position t l - F.position s l| ≤ C * (volume (⋃ i, (tile i).closedTile)ᶜ).toReal := by
  obtain ⟨C, hC, hc⟩ := exists_integral_orientationGradient_bound.{u}
  refine ⟨C, hC, ?_⟩
  intro ι tile hd S hS ht hf d r t₀ F l s t
  obtain ⟨_, hi, hsum⟩ := hc _ tile hd hf
  let g := averagedSlope tile
  let G (p : Point) := ‖physicalGradient g p‖
  have hiG : Integrable G (volume.prod volume) := hi
  have hcost : (∫ p, G p) ≤ C * (volume (⋃ i, (tile i).closedTile)ᶜ).toReal :=
    (le_add_of_nonneg_left (integral_nonneg fun _ => norm_nonneg _)).trans hsum
  have hproj := abs_le_coordinate_integrals ((contDiff_averagedSlope tile hd).of_le (by simp))
    (hasCompactSupport_orientationFields tile hd hS ht).2
  have hsat (p : Point) : |transportSlope tile r p| ≤ |g p| :=
    abs_smoothSaturation_le_self _ _
  have hv := (d.contDiff_velocity tile hd r).continuous
  cases d with
  | vertical =>
    refine (F.displacement_le_envelope hv (M := fun y => ∫ x, G (x, y))
      hiG.integral_prod_right (fun p => ?_) l s t).trans ((integral_prod_symm G hiG).symm.le.trans
        hcost)
    rw [TransportDirection.vertical_velocity, abs_neg]
    exact (hsat p).trans (hproj p).2
  | horizontal =>
    refine (F.displacement_le_envelope hv (M := fun x => ∫ y, G (x, y))
      hiG.integral_prod_left (fun p => ?_) l s t).trans ((integral_prod G hiG).symm.le.trans hcost)
    rw [TransportDirection.horizontal_velocity]
    exact (hsat p.swap).trans (hproj p.swap).1

end SquarePacking
