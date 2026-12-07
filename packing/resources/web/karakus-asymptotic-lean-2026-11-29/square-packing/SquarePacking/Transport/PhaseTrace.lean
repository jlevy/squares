module

public import SquarePacking.Transport.TileCrossing
public import SquarePacking.Transport.GridPhase
import Mathlib.Topology.LocallyFinite

/-! # Phase traces on surviving trajectories

In section coordinates the phase uses the forward intrinsic coordinate on each
small-angle interior and the background phase in gaps. On a surviving path
the two formulas agree on every tile boundary the path can reach.
-/

@[expose] public section
noncomputable section

open Set Filter MeasureTheory
open scoped Topology

namespace SquarePacking

@[simp] theorem norm_gridPhase (x : ℝ) : ‖gridPhase x‖ = 1 := Circle.norm_coe _

@[simp] theorem gridPhase_zero : gridPhase 0 = 1 := by simp [gridPhase]

theorem gridPhase_add (a b : ℝ) : gridPhase (a + b) = gridPhase a * gridPhase b := by
  simp [gridPhase, mul_add, Circle.exp_add]

theorem continuous_gridPhase : Continuous gridPhase := by
  unfold gridPhase
  fun_prop

namespace TransportDirection

/-- The coordinate phase in the section frame (transverse position, forward time).
At points in no tile interior the chosen value is the background phase. -/
def phase {ι : Type*} (d : TransportDirection) (tile : ι → UnitSquare) (p : Point) : ℂ :=
  gridPhase (p.2 - ∑' i, (d.sectionTile (tile i)).openTile.indicator (fun z =>
    if (tile i).inclination ≤ slopeCutoffAngle then ((d.sectionTile (tile i)).coord z).2 + 1 / 2
    else 0) p)

variable {ι : Type*} (d : TransportDirection) (tile : ι → UnitSquare)
  (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)

include hd in
theorem measurable_phase : Measurable (d.phase tile) := by
  let : Countable ι := countable_tiles tile hd
  apply continuous_gridPhase.measurable.comp
  apply measurable_snd.sub
  apply Measurable.tsum
  intro i
  apply Measurable.indicator _ (d.sectionTile (tile i)).isOpen_openTile.measurableSet
  split
  · exact (d.sectionTile (tile i)).continuous_coord.snd.measurable.add measurable_const
  · exact measurable_const

theorem phase_outside {p : Point} (hp : ∀ i, p ∉ (d.sectionTile (tile i)).openTile) :
    d.phase tile p = gridPhase p.2 := by
  simp [phase, indicator_of_notMem, hp]

include hd in
theorem phase_on_interior {i : ι} {p : Point} (hp : p ∈ (d.sectionTile (tile i)).openTile) :
    d.phase tile p = if (tile i).inclination ≤ slopeCutoffAngle
      then (d.sectionTile (tile i)).verticalPhase p else gridPhase p.2 := by
  classical
  unfold phase
  rw [tsum_eq_single i, indicator_of_mem hp]
  · split <;> simp [UnitSquare.verticalPhase, UnitSquare.verticalLift]
  · intro j hj
    apply indicator_of_notMem
    rw [openTile_sectionTile] at hp ⊢
    exact fun h => disjoint_left.mp (hd hj) h hp

include hd in
theorem phase_on_closedTile {i : ι} {p : Point} (hp : p ∈ (d.sectionTile (tile i)).closedTile)
    (hside : p ∉ (d.sectionTile (tile i)).lateralEdges) :
    d.phase tile p = if (tile i).inclination ≤ slopeCutoffAngle
      then (d.sectionTile (tile i)).verticalPhase p else gridPhase p.2 := by
  by_cases hi : p ∈ (d.sectionTile (tile i)).openTile
  · exact d.phase_on_interior tile hd hi
  have hout (j : ι) : p ∉ (d.sectionTile (tile j)).openTile := by
    rcases eq_or_ne j i with rfl | hne
    · exact hi
    · rw [openTile_sectionTile]
      rw [closedTile_sectionTile] at hp
      have h := (hd hne).closure_right (tile j).isOpen_openTile
      rw [(tile i).closure_openTile] at h
      exact fun hj => disjoint_left.mp h hj hp
  rw [d.phase_outside tile hout]
  split
  · symm
    apply UnitSquare.verticalPhase_on_end
    let q := d.sectionTile (tile i)
    change (q.coord p).1 ∈ Icc _ _ ∧ (q.coord p).2 ∈ Icc _ _ at hp
    have hu : |(q.coord p).1| < 1 / 2 :=
      lt_of_le_of_ne (abs_le.mpr hp.1) fun e => hside ((q.mem_lateralEdges_iff p).mpr
        ⟨e, abs_le.mpr hp.2⟩)
    have hv : (q.coord p).2 ∉ Ioo (-(1 / 2)) (1 / 2) := fun h => hi ⟨abs_lt.mp hu, h⟩
    change (q.coord p).2 = -1 / 2 ∨ (q.coord p).2 = 1 / 2
    rcases lt_or_eq_of_le hp.2.1 with h | h
    · exact Or.inr (hp.2.2.eq_of_not_lt fun h' => hv ⟨h, h'⟩)
    · exact Or.inl (by linarith)
  · rfl

end TransportDirection

namespace TransverseFlow

variable {b : Point → ℝ} {t₀ : ℝ} (F : TransverseFlow b t₀)

/-- The trajectory in (transverse position, forward time) coordinates. -/
def sectionPath (l s : ℝ) : Point := (F.position s l, s)

theorem continuous_sectionPath (l : ℝ) : Continuous (F.sectionPath l) :=
  (F.continuous_trajectory l).prodMk continuous_id

theorem locallyFinite_tileTimes {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    (d : TransportDirection) (l : ℝ) :
    LocallyFinite fun i => F.sectionPath l ⁻¹' (d.sectionTile (tile i)).closedTile := by
  intro t
  refine ⟨Ioo (t - 1) (t + 1), Ioo_mem_nhds (by linarith) (by linarith),
    (F.finite_tiles_on_interval tile hd d (t - 1) (t + 1) l).subset ?_⟩
  rintro i ⟨s, hs, ht⟩
  rw [mem_preimage, d.closedTile_sectionTile] at hs
  exact ⟨s, ⟨ht.1.le, ht.2.le⟩, hs⟩

/-- The section phase is continuous along the entire surviving trajectory, including
entry and exit times and contacts shared by consecutive tiles. -/
theorem continuous_phase {ι : Type*} {tile : ι → UnitSquare}
    (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    {d : TransportDirection} {τ l : ℝ} (hl : l ∈ F.survivingLabels d tile τ) :
    Continuous (d.phase tile ∘ F.sectionPath l) := by
  let path := F.sectionPath l
  let T (i : ι) := path ⁻¹' (d.sectionTile (tile i)).closedTile
  let G := (⋃ i, path ⁻¹' (d.sectionTile (tile i)).openTile)ᶜ
  have hp := F.continuous_sectionPath l
  have hT (i : ι) : IsClosed (T i) := (d.sectionTile (tile i)).isClosed_closedTile.preimage hp
  have hG : IsClosed G := (isOpen_iUnion fun i =>
    (d.sectionTile (tile i)).isOpen_openTile.preimage hp).isClosed_compl
  have hf := F.locallyFinite_tileTimes tile hd d l
  apply (hf.option_elim' (s := G)).continuous
  · apply eq_univ_of_forall
    intro s
    by_cases h : ∃ i, path s ∈ (d.sectionTile (tile i)).openTile
    · obtain ⟨i, hi⟩ := h
      exact mem_iUnion.mpr ⟨some i, (d.sectionTile (tile i)).openTile_subset_closedTile hi⟩
    · refine mem_iUnion.mpr ⟨none, fun hs => ?_⟩
      obtain ⟨i, hi⟩ := mem_iUnion.mp hs
      exact h ⟨i, hi⟩
  · rintro (_ | i)
    · exact hG
    · exact hT i
  · rintro (_ | i)
    · exact continuous_gridPhase.continuousOn.congr fun s hs =>
        d.phase_outside tile fun i hi => hs (mem_iUnion.mpr ⟨i, hi⟩)
    · let q := d.sectionTile (tile i)
      have he (s : ℝ) (hs : s ∈ T i) := d.phase_on_closedTile tile hd hs
        (F.avoids_lateralEdges hl s i)
      by_cases hi : (tile i).inclination ≤ slopeCutoffAngle
      · have hc : Continuous (fun s => q.verticalPhase (path s)) := continuous_gridPhase.comp
          ((continuous_snd.comp hp).sub (((q.continuous_coord.comp hp).snd).add continuous_const))
        exact hc.continuousOn.congr fun s hs => by simpa [hi] using he s hs
      · exact continuous_gridPhase.continuousOn.congr fun s hs => by
          simpa [hi, path, sectionPath] using he s hs

end TransverseFlow
end SquarePacking
