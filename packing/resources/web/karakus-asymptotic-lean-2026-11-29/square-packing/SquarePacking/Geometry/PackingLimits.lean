module

public import SquarePacking.Geometry.LocalWaste
public import Mathlib.Analysis.SpecialFunctions.Trigonometric.Angle
import Mathlib.Topology.Sequences

/-! # Compactness of local packings

On a disk, only a uniformly bounded finite family of tiles matters. For
convergent finite families, vanishing uncovered area implies pointwise
coverage of the open disk by the limiting closed tiles.
-/

@[expose] public section
noncomputable section

open Filter MeasureTheory Set
open scoped ENNReal Topology

namespace SquarePacking

/-- Restricting to these centers keeps every tile that can cover part of the disk. -/
theorem exists_finset_disk_cover {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) (p : Point) (r : ℝ) :
    ∃ s : Finset ι, (s.card : ℝ≥0∞) ≤ diskArea (r + 1 + 1) ∧
      (∀ i, i ∈ s ↔ (tile i).center ∈ disk p (r + 1)) ∧
      disk p r \ (⋃ i ∈ s, (tile i).closedTile) = disk p r \ ⋃ i, (tile i).closedTile := by
  classical
  let S := {i | (tile i).center ∈ disk p (r + 1)}
  have hfin : S.Finite := by
    by_contra hinf
    obtain ⟨n, hn⟩ := exists_nat_gt (diskArea (r + 1 + 1)).toReal
    obtain ⟨t, ht, hcard⟩ := Set.Infinite.exists_subset_card_eq hinf n
    have hb := card_centers_in_disk_le tile hd p (r + 1) t (fun _ hi => ht hi)
    rw [hcard] at hb
    exact hn.not_ge (by simpa using ENNReal.toReal_mono (diskArea_ne_top _) hb)
  have hmem (i : ι) : i ∈ hfin.toFinset ↔ (tile i).center ∈ disk p (r + 1) := hfin.mem_toFinset
  refine ⟨hfin.toFinset, card_centers_in_disk_le tile hd _ _ _ (fun i hi => (hmem i).mp hi),
    hmem, ?_⟩
  ext x
  simp only [Set.mem_sdiff, mem_iUnion, exists_prop]
  refine ⟨fun ⟨hx, hn⟩ => ⟨hx, ?_⟩, fun ⟨hx, hn⟩ =>
    ⟨hx, fun ⟨i, _, hi⟩ => hn ⟨i, hi⟩⟩⟩
  rintro ⟨i, hi⟩
  apply hn
  refine ⟨i, (hmem i).mpr ?_, hi⟩
  exact mem_disk_comm.mp ((tile i).disk_subset_center_disk hi r (mem_disk_comm.mp hx))

namespace UnitSquare

/-- Center and angle modulo a full turn. This makes arbitrary real angle
representatives compatible with compactness. -/
def parameters (q : UnitSquare) : Point × Real.Angle := (q.center, ↑q.angle)

theorem tendsto_coord {α : Type*} {l : Filter α} {q : α → UnitSquare} {Q : UnitSquare}
    {x : α → Point} {p : Point} (hq : Tendsto (fun j => (q j).parameters) l (𝓝 Q.parameters))
    (hx : Tendsto x l (𝓝 p)) : Tendsto (fun j => (q j).coord (x j)) l (𝓝 (Q.coord p)) := by
  have hc := Real.Angle.continuous_cos.continuousAt.tendsto.comp hq.snd_nhds
  have hs := Real.Angle.continuous_sin.continuousAt.tendsto.comp hq.snd_nhds
  have hx₁ := hx.fst_nhds.sub hq.fst_nhds.fst_nhds
  have hx₂ := hx.snd_nhds.sub hq.fst_nhds.snd_nhds
  simpa only [parameters, Function.comp_def, Real.Angle.cos_coe, Real.Angle.sin_coe, coord] using
    ((hx₁.mul hc).add (hx₂.mul hs)).prodMk_nhds ((hx₁.neg.mul hs).add (hx₂.mul hc))

theorem eventually_outside_closedTile {α : Type*} {l : Filter α}
    {q : α → UnitSquare} {Q : UnitSquare} {x : α → Point} {p : Point}
    (hq : Tendsto (fun j => (q j).parameters) l (𝓝 Q.parameters)) (hx : Tendsto x l (𝓝 p))
    (hp : p ∉ Q.closedTile) : ∀ᶠ j in l, x j ∉ (q j).closedTile :=
  (tendsto_coord hq hx).eventually
    ((isClosed_Icc.prod isClosed_Icc).isOpen_compl.mem_nhds (show Q.coord p ∈ _ from hp))

theorem eventually_inside_openTile {α : Type*} {l : Filter α}
    {q : α → UnitSquare} {Q : UnitSquare} {p : Point}
    (hq : Tendsto (fun j => (q j).parameters) l (𝓝 Q.parameters))
    (hp : p ∈ Q.openTile) : ∀ᶠ j in l, p ∈ (q j).openTile :=
  (tendsto_coord hq (tendsto_const_nhds (x := p))).eventually
    ((isOpen_Ioo.prod isOpen_Ioo).mem_nhds (show Q.coord p ∈ _ from hp))

end UnitSquare

/-- A common convergent subsequence for all tiles of a fixed finite family
whose centers stay in a bounded disk. -/
theorem exists_subseq_tile_parameters {ι : Type*} [Finite ι] (tile : ℕ → ι → UnitSquare)
    (p : Point) (r : ℝ) (hb : ∀ j i, (tile j i).center ∈ disk p r) :
    ∃ (Q : ι → UnitSquare) (φ : ℕ → ℕ), StrictMono φ ∧
      ∀ i, Tendsto (fun j => (tile (φ j) i).parameters) atTop (𝓝 (Q i).parameters) := by
  let : Fact (0 < 2 * Real.pi) := ⟨by positivity⟩
  let : CompactSpace Real.Angle := inferInstanceAs (CompactSpace (AddCircle (2 * Real.pi)))
  let e := Complex.equivRealProdCLM.symm.toHomeomorph
  let K := e ⁻¹' Metric.closedBall (e p) r
  have hK : IsCompact K := e.isCompact_preimage.mpr (isCompact_closedBall _ _)
  have hc := isCompact_pi_infinite (fun _ : ι => hK.prod (isCompact_univ (X := Real.Angle)))
  let u (j : ℕ) (i : ι) := (tile j i).parameters
  obtain ⟨L, _, φ, hφ, hL⟩ := hc.tendsto_subseq (x := u)
    (fun j i => ⟨Metric.ball_subset_closedBall (hb j i), mem_univ _⟩)
  refine ⟨fun i => ⟨(L i).1, (L i).2.toReal⟩, φ, hφ, fun i => ?_⟩
  simpa only [u, Function.comp_apply, UnitSquare.parameters, Real.Angle.coe_toReal, Prod.mk.eta]
    using (tendsto_pi_nhds.mp hL i)

/-- Interior disjointness persists in a limit of packings. -/
theorem disjoint_openTile_of_tendsto {ι κ : Type*} {l : Filter κ} [l.NeBot]
    {tile : κ → ι → UnitSquare} {Q : ι → UnitSquare}
    (ht : ∀ i, Tendsto (fun j => (tile j i).parameters) l (𝓝 (Q i).parameters))
    (hd : ∀ j, Pairwise fun i i' => Disjoint (tile j i).openTile (tile j i').openTile) :
    Pairwise fun i i' => Disjoint (Q i).openTile (Q i').openTile := by
  intro i i' hne
  apply Set.disjoint_left.mpr
  intro p hi hi'
  obtain ⟨j, hj, hj'⟩ := ((UnitSquare.eventually_inside_openTile (ht i) hi).and
    (UnitSquare.eventually_inside_openTile (ht i') hi')).exists
  exact Set.disjoint_left.mp (hd j hne) hj hj'

/-- Vanishing uncovered area forces coverage of every point of the open set
by the limiting closed tiles. A missing point would have a neighborhood of
positive area missed by every sufficiently late packing. -/
theorem covered_of_tendsto_waste_zero {ι κ : Type*} [Finite ι] {l : Filter κ} [l.NeBot]
    {tile : κ → ι → UnitSquare} {Q : ι → UnitSquare} {D : Set Point} (hD : IsOpen D)
    (ht : ∀ i, Tendsto (fun j => (tile j i).parameters) l (𝓝 (Q i).parameters))
    (hw : Tendsto (fun j => volume (D \ ⋃ i, (tile j i).closedTile)) l (𝓝 0)) :
    D ⊆ ⋃ i, (Q i).closedTile := by
  intro p hp
  by_contra hmiss
  have hsep : ∀ᶠ z : κ × Point in l ×ˢ 𝓝 p, ∀ i, z.2 ∉ (tile z.1 i).closedTile := by
    apply eventually_all.mpr
    intro i
    exact UnitSquare.eventually_outside_closedTile ((ht i).comp tendsto_fst) tendsto_snd
      (fun hi => hmiss (mem_iUnion.mpr ⟨i, hi⟩))
  obtain ⟨A, hA, V, hV, hsep'⟩ := eventually_prod_iff.mp hsep
  let B := D ∩ {x | V x}
  have hB : B ∈ 𝓝 p := inter_mem (hD.mem_nhds hp) hV
  have hle : ∀ᶠ j in l, volume B ≤ volume (D \ ⋃ i, (tile j i).closedTile) := by
    filter_upwards [hA] with j hj
    exact measure_mono fun x hx => ⟨hx.1, fun h => by
      obtain ⟨i, hi⟩ := mem_iUnion.mp h
      exact hsep' hj hx.2 i hi⟩
  exact (volume.measure_pos_of_mem_nhds hB).not_ge (ge_of_tendsto hw hle)

/-- The labelled subsequence used in the local orientation argument. Its labels
retain exactly the original centers in the disk enlarged by one. -/
structure DiskPackingLimit {ι : ℕ → Type*} (tile : ∀ j, ι j → UnitSquare) (p : Point) (r : ℝ) where
  count : ℕ
  subseq : ℕ → ℕ
  increasing : StrictMono subseq
  label : ∀ j, Fin count ↪ ι (subseq j)
  label_range : ∀ j i, i ∈ range (label j) ↔ (tile (subseq j) i).center ∈ disk p (r + 1)
  limitTile : Fin count → UnitSquare
  converges : ∀ i, Tendsto (fun j => (tile (subseq j) (label j i)).parameters)
    atTop (𝓝 (limitTile i).parameters)
  disjoint : Pairwise fun i k => Disjoint (limitTile i).openTile (limitTile k).openTile
  covers : disk p r ⊆ ⋃ i, (limitTile i).closedTile

/-- The labelled family contains every original tile that touches the disk. -/
theorem DiskPackingLimit.uncovered_eq {ι : ℕ → Type*} {tile : ∀ j, ι j → UnitSquare}
    {p : Point} {r : ℝ} (L : DiskPackingLimit tile p r) (j : ℕ) :
    (disk p r \ ⋃ a, (tile (L.subseq j) (L.label j a)).closedTile) =
      disk p r ∩ (⋃ i, (tile (L.subseq j) i).closedTile)ᶜ := by
  ext x
  refine ⟨fun ⟨hx, hmiss⟩ => ⟨hx, ?_⟩, fun ⟨hx, hmiss⟩ => ⟨hx, ?_⟩⟩
  · intro hc
    obtain ⟨i, hi⟩ := mem_iUnion.mp hc
    obtain ⟨a, ha⟩ := (L.label_range j i).mpr (mem_disk_comm.mp
      ((tile (L.subseq j) i).disk_subset_center_disk hi r (mem_disk_comm.mp hx)))
    exact hmiss (mem_iUnion.mpr ⟨a, ha ▸ hi⟩)
  · intro hc
    obtain ⟨a, ha⟩ := mem_iUnion.mp hc
    exact hmiss (mem_iUnion.mpr ⟨L.label j a, ha⟩)

/-- Compactness for plane packings with vanishing waste on a fixed disk. The
original index types and the numbers of nearby tiles may vary with the packing. -/
theorem exists_diskPackingLimit {ι : ℕ → Type*} (tile : ∀ j, ι j → UnitSquare)
    (hd : ∀ j, Pairwise fun i k => Disjoint (tile j i).openTile (tile j k).openTile)
    (p : Point) (r : ℝ)
    (hw : Tendsto (fun j => localWaste (⋃ i, (tile j i).closedTile)ᶜ r p) atTop (𝓝 0)) :
    Nonempty (DiskPackingLimit tile p r) := by
  classical
  choose s hcard hmem hcover using fun j => exists_finset_disk_cover (tile j) (hd j) p r
  let M := ⌊(diskArea (r + 1 + 1)).toReal⌋₊
  have hb (j : ℕ) : (s j).card ≤ M :=
    Nat.le_floor (by simpa using ENNReal.toReal_mono (diskArea_ne_top _) (hcard j))
  let size (j : ℕ) : Fin (M + 1) := ⟨(s j).card, Nat.lt_succ_of_le (hb j)⟩
  obtain ⟨n, hn⟩ := Finite.exists_infinite_fiber size
  obtain ⟨ψ, hψ, hsize⟩ := Nat.exists_strictMono_subsequence (P := fun j => size j = n) fun k => by
    obtain ⟨j, hj, hkj⟩ := (infinite_coe_iff.mp hn).exists_gt k
    exact ⟨j, hkj, hj⟩
  let enum (j : ℕ) : Fin n.val ≃ s (ψ j) := (Fintype.equivFinOfCardEq
    ((Fintype.card_coe _).trans (congrArg Fin.val (hsize j)))).symm
  let label (j : ℕ) := (enum j).toEmbedding.trans (Function.Embedding.subtype _)
  let patch (j : ℕ) (i : Fin n.val) := tile (ψ j) (label j i)
  have hrange (j : ℕ) (i : ι (ψ j)) : i ∈ range (label j) ↔ i ∈ s (ψ j) := by
    refine ⟨fun ⟨k, hk⟩ => hk ▸ (enum j k).property, fun hi => ?_⟩
    exact ⟨(enum j).symm ⟨i, hi⟩, congrArg Subtype.val ((enum j).apply_symm_apply ⟨i, hi⟩)⟩
  have hu (j : ℕ) : (⋃ i, (patch j i).closedTile) = ⋃ i ∈ s (ψ j), (tile (ψ j) i).closedTile := by
    ext x
    simp only [mem_iUnion, exists_prop]
    refine ⟨fun ⟨i, hi⟩ => ⟨label j i, (enum j i).property, hi⟩, ?_⟩
    rintro ⟨i, hi, hx⟩
    obtain ⟨k, rfl⟩ := (hrange j i).mpr hi
    exact ⟨k, hx⟩
  obtain ⟨Q, φ, hφ, ht⟩ := exists_subseq_tile_parameters patch p (r + 1)
    (fun j i => (hmem _ _).mp (enum j i).property)
  refine ⟨⟨n.val, ψ ∘ φ, hψ.comp hφ, fun j => label (φ j),
    fun j i => (hrange _ i).trans (hmem _ _), Q, ht, ?_, ?_⟩⟩
  · exact disjoint_openTile_of_tendsto ht fun j _ _ hne =>
      hd (ψ (φ j)) ((label (φ j)).injective.ne hne)
  · apply covered_of_tendsto_waste_zero (isOpen_disk p r) ht
    simpa only [hu, hcover, Function.comp_def, localWaste, sdiff_eq] using
      (hw.comp (hψ.comp hφ).tendsto_atTop)

end SquarePacking
