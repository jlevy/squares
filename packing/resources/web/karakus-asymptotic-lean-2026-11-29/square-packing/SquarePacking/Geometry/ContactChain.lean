module

public import SquarePacking.Geometry.PackingLimits
public import SquarePacking.Geometry.LocalOrientation
public import Mathlib.Analysis.Normed.Module.Connected
import Mathlib.Analysis.Normed.Module.Ball.Homeomorph
import Mathlib.Tactic.LinearCombination

/-! # Contact chains in a limiting tiling

After deleting all singleton pairwise contacts, the open disk is still
connected. The remaining contacts of a finite convex cover contain segments
of positive length, even when tile corners terminate in the middle of an edge.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory

namespace SquarePacking

theorem convex_disk (p : Point) (r : ℝ) : Convex ℝ (disk p r) :=
  (convex_ball _ _).linear_preimage Complex.equivRealProdCLM.symm.toLinearMap

theorem UnitSquare.coord_combination (q : UnitSquare) (x y : Point)
    {a b : ℝ} (hab : a + b = 1) : q.coord (a • x + b • y) = a • q.coord x + b • q.coord y := by
  ext <;> simp only [coord, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul]
  · linear_combination (q.center.1 * Real.cos q.angle + q.center.2 * Real.sin q.angle) * hab
  · linear_combination (-q.center.1 * Real.sin q.angle + q.center.2 * Real.cos q.angle) * hab

theorem UnitSquare.convex_closedTile (q : UnitSquare) : Convex ℝ q.closedTile := by
  intro x hx y hy a b ha hb hab
  change q.coord (a • x + b • y) ∈ Icc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Icc (-(1 / 2 : ℝ)) (1 / 2)
  rw [q.coord_combination x y hab]
  exact ((convex_Icc _ _).prod (convex_Icc _ _)) hx hy ha hb hab

theorem UnitSquare.center_mem_openTile (q : UnitSquare) : q.center ∈ q.openTile := by
  norm_num [openTile, coord]

@[simp] theorem UnitSquare.closure_openTile (q : UnitSquare) :
    closure q.openTile = q.closedTile := by
  rw [← q.interior_closedTile, q.convex_closedTile.closure_interior_eq_closure_of_nonempty_interior,
    q.isClosed_closedTile.closure_eq]
  exact q.interior_closedTile ▸ ⟨q.center, q.center_mem_openTile⟩

private theorem isPreconnected_disk_sdiff_finite (p : Point) {r : ℝ}
    (hr : 0 < r) {s : Set Point} (hs : s.Finite) : IsPreconnected (disk p r \ s) := by
  let c := Complex.equivRealProdCLM
  let e := OpenPartialHomeomorph.univBall (c.symm p) r
  let f : ℂ → Point := c ∘ e
  have hsrc : e.source = univ := OpenPartialHomeomorph.univBall_source _ _
  have htgt : e.target = Metric.ball (c.symm p) r := OpenPartialHomeomorph.univBall_target _ hr
  have hf : Function.Injective f :=
    c.injective.comp (injOn_univ.mp (hsrc ▸ e.injOn))
  have himg : range f = disk p r := by
    ext x
    constructor
    · rintro ⟨z, rfl⟩
      change c.symm (c (e z)) ∈ Metric.ball (c.symm p) r
      rw [c.symm_apply_apply, ← htgt]
      exact e.map_source (hsrc ▸ mem_univ z)
    · intro hx
      have he : c.symm x ∈ e.target := htgt ▸ hx
      exact ⟨e.symm (c.symm x), (congrArg c (e.right_inv he)).trans (c.apply_symm_apply x)⟩
  have hc := ((hs.preimage hf.injOn).countable.isPathConnected_compl_of_one_lt_rank
    (by simp [Complex.rank_real_complex])).isConnected.isPreconnected
  have hcont : Continuous f := c.continuous.comp (OpenPartialHomeomorph.continuous_univBall _ _)
  rw [← himg, ← image_univ, ← image_sdiff_preimage, ← compl_eq_univ_sdiff]
  exact hc.image f hcont.continuousOn

/-- Two tiles share a nondegenerate straight segment inside the specified region. -/
def SharesSegment (D : Set Point) (q q' : UnitSquare) : Prop :=
  ∃ x y : Point, x ≠ y ∧ segment ℝ x y ⊆ D ∩ (q.closedTile ∩ q'.closedTile)

/-- In a finite tiling of an open disk, any two tiles whose interiors meet
the disk can be joined through nondegenerate shared segments inside it. -/
theorem contact_chain_of_disk_cover {ι : Type*} [Finite ι] (tile : ι → UnitSquare)
    (p : Point) {r : ℝ} (hr : 0 < r) (hcover : disk p r ⊆ ⋃ i, (tile i).closedTile)
    {a b : ι} (ha : (disk p r ∩ (tile a).openTile).Nonempty)
    (hb : (disk p r ∩ (tile b).openTile).Nonempty) :
    Relation.ReflTransGen (fun i k => SharesSegment (disk p r) (tile i) (tile k)) a b := by
  classical
  let contact (i k : ι) := disk p r ∩ ((tile i).closedTile ∩ (tile k).closedTile)
  let points (i k : ι) := if (contact i k).Subsingleton then contact i k else ∅
  let bad := ⋃ i, ⋃ k, points i k
  have hbad : bad.Finite := by
    refine finite_iUnion fun i => finite_iUnion fun k => ?_
    dsimp only [points]
    split_ifs with h
    · exact h.finite
    · exact finite_empty
  let D := disk p r \ bad
  have hD : IsPreconnected D := isPreconnected_disk_sdiff_finite p hr hbad
  have hrem {i : ι} (hi : (disk p r ∩ (tile i).openTile).Nonempty) :
      (D ∩ (tile i).closedTile).Nonempty := by
    obtain ⟨x, hx, hxD, hxi⟩ := (hbad.countable.dense_compl ℝ).exists_mem_open
      ((isOpen_disk p r).inter (tile i).isOpen_openTile) hi
    exact ⟨x, ⟨hxD, hx⟩, (tile i).openTile_subset_closedTile hxi⟩
  let reach := Relation.ReflTransGen (fun i k => SharesSegment (disk p r) (tile i) (tile k)) a
  let A := ⋃ i : {k // reach k}, (tile i).closedTile
  let B := ⋃ i : {k // ¬ reach k}, (tile i).closedTile
  have hA : IsClosed A := isClosed_iUnion_of_finite fun i => (tile i).isClosed_closedTile
  have hB : IsClosed B := isClosed_iUnion_of_finite fun i => (tile i).isClosed_closedTile
  have hAB : D ⊆ A ∪ B := by
    intro x hx
    obtain ⟨i, hi⟩ := mem_iUnion.mp (hcover hx.1)
    by_cases h : reach i
    · exact Or.inl (mem_iUnion.mpr ⟨⟨i, h⟩, hi⟩)
    · exact Or.inr (mem_iUnion.mpr ⟨⟨i, h⟩, hi⟩)
  by_contra hn
  obtain ⟨x, hx, hxa⟩ := hrem ha
  obtain ⟨y, hy, hyb⟩ := hrem hb
  obtain ⟨z, hz, hzA, hzB⟩ := isPreconnected_closed_iff.mp hD A B hA hB hAB
    ⟨x, hx, mem_iUnion.mpr ⟨⟨a, Relation.ReflTransGen.refl⟩, hxa⟩⟩
    ⟨y, hy, mem_iUnion.mpr ⟨⟨b, hn⟩, hyb⟩⟩
  obtain ⟨i, hi⟩ := mem_iUnion.mp hzA
  obtain ⟨k, hk⟩ := mem_iUnion.mp hzB
  have hcontact : ¬ (contact i k).Subsingleton := by
    intro h
    apply hz.2
    refine mem_iUnion.mpr ⟨i.val, mem_iUnion.mpr ⟨k.val, ?_⟩⟩
    simpa only [points, ite_eq_left h] using (show z ∈ contact i k from ⟨hz.1, hi, hk⟩)
  obtain ⟨u, hu, v, hv, huv⟩ := not_subsingleton_iff.mp hcontact
  have hconv : Convex ℝ (contact i k) :=
    (convex_disk p r).inter ((tile i).convex_closedTile.inter (tile k).convex_closedTile)
  exact k.property (i.property.tail ⟨u, v, huv, convex_iff_segment_subset.mp hconv hu hv⟩)

private theorem fixed_coord_of_boundary_segment (q : UnitSquare) {x y : Point}
    (hx : x ∈ q.closedTile) (hy : y ∈ q.closedTile)
    (hm : (1 / 2 : ℝ) • x + (1 / 2 : ℝ) • y ∉ q.openTile) :
    (q.coord x).1 = (q.coord y).1 ∨ (q.coord x).2 = (q.coord y).2 := by
  have havg {u v : ℝ} (hu : u ∈ Icc (-(1 / 2 : ℝ)) (1 / 2))
      (hv : v ∈ Icc (-(1 / 2 : ℝ)) (1 / 2)) (hne : u ≠ v) :
      (1 / 2 : ℝ) * u + (1 / 2 : ℝ) * v ∈ Ioo (-(1 / 2 : ℝ)) (1 / 2) := by
    rcases lt_or_gt_of_ne hne with h | h <;> constructor <;> linarith [hu.1, hu.2, hv.1, hv.2]
  by_contra! he
  apply hm
  rw [UnitSquare.openTile, mem_preimage, q.coord_combination x y (by norm_num)]
  exact ⟨havg hx.1 hy.1 he.1, havg hx.2 hy.2 he.2⟩

private theorem det_eq_zero_of_common_kernel {a b c d u v : ℝ} (hne : u ≠ 0 ∨ v ≠ 0)
    (h₁ : u * a + v * b = 0) (h₂ : u * c + v * d = 0) : a * d - b * c = 0 := by
  rcases hne with hu | hv
  · apply (mul_eq_zero.mp (show u * (a * d - b * c) = 0 by linear_combination d * h₁ - b * h₂))
      |>.resolve_left hu
  · apply (mul_eq_zero.mp (show v * (a * d - b * c) = 0 by linear_combination a * h₂ - c * h₁))
      |>.resolve_left hv

/-- Disjoint interiors and a common nondegenerate segment force the two edge
directions, and hence the two orientations, to agree modulo a quarter turn. -/
theorem SharesSegment.orientation_eq {D : Set Point} {q q' : UnitSquare}
    (h : SharesSegment D q q') (hd : Disjoint q.openTile q'.openTile) :
    orientation q.angle = orientation q'.angle := by
  obtain ⟨x, y, hxy, hseg⟩ := h
  have hx := (hseg (left_mem_segment ℝ x y)).2
  have hy := (hseg (right_mem_segment ℝ x y)).2
  let m := (1 / 2 : ℝ) • x + (1 / 2 : ℝ) • y
  have hm : m ∈ segment ℝ x y := ⟨1 / 2, 1 / 2, by norm_num, by norm_num, by norm_num, rfl⟩
  have first : Disjoint q.openTile q'.closedTile := by
    simpa using hd.closure_right q.isOpen_openTile
  have second : Disjoint q'.openTile q.closedTile := by
    simpa using hd.symm.closure_right q'.isOpen_openTile
  have axes (Q : UnitSquare) (hxQ : x ∈ Q.closedTile) (hyQ : y ∈ Q.closedTile)
      (hmQ : m ∉ Q.openTile) :
      (x.1 - y.1) * Real.cos Q.angle + (x.2 - y.2) * Real.sin Q.angle = 0 ∨
      (x.1 - y.1) * (-Real.sin Q.angle) + (x.2 - y.2) * Real.cos Q.angle = 0 := by
    rcases fixed_coord_of_boundary_segment Q hxQ hyQ hmQ with h | h
    · left
      unfold UnitSquare.coord at h
      linarith
    · right
      unfold UnitSquare.coord at h
      linarith
  have h₁ := axes q hx.1 hy.1 fun h => disjoint_left.mp first h (hseg hm).2.2
  have h₂ := axes q' hx.2 hy.2 fun h => disjoint_left.mp second h (hseg hm).2.1
  have hne : x.1 - y.1 ≠ 0 ∨ x.2 - y.2 ≠ 0 := by
    simpa only [sub_ne_zero, ← not_and_or, ← Prod.ext_iff] using hxy
  have htrig : Real.sin (q.angle - q'.angle) = 0 ∨ Real.cos (q.angle - q'.angle) = 0 := by
    rw [Real.sin_sub, Real.cos_sub]
    rcases h₁ with h₁ | h₁ <;> rcases h₂ with h₂ | h₂
    · left; linarith [det_eq_zero_of_common_kernel hne h₁ h₂]
    · right; linarith [det_eq_zero_of_common_kernel hne h₁ h₂]
    · right; linarith [det_eq_zero_of_common_kernel hne h₁ h₂]
    · left; linarith [det_eq_zero_of_common_kernel hne h₁ h₂]
  have hz : Real.sin (2 * (q.angle - q'.angle)) = 0 := by
    rcases htrig with hs | hc <;> simp [Real.sin_two_mul, *]
  obtain ⟨k, hk⟩ := Real.sin_eq_zero_iff.mp hz
  exact Real.Angle.angle_eq_iff_two_pi_dvd_sub.mpr ⟨k, by linarith⟩

theorem orientation_eq_of_disk_cover {ι : Type*} [Finite ι] (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    (p : Point) {r : ℝ} (hr : 0 < r) (hcover : disk p r ⊆ ⋃ i, (tile i).closedTile)
    {a b : ι} (ha : (disk p r ∩ (tile a).openTile).Nonempty)
    (hb : (disk p r ∩ (tile b).openTile).Nonempty) :
    orientation (tile a).angle = orientation (tile b).angle := by
  have chain := contact_chain_of_disk_cover tile p hr hcover ha hb
  clear hb
  induction chain with
  | refl => rfl
  | @tail i j _ h ih =>
    rcases eq_or_ne i j with rfl | hne
    · exact ih
    · exact ih.trans (h.orientation_eq (hd hne))

/-- Exact local rigidity, including for an infinite packing. If the uncovered
area of a disk is zero, every tile meeting it has the same orientation. -/
theorem orientation_eq_of_localWaste_zero {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    (p : Point) {r : ℝ} (hr : 0 < r) (hw : localWaste (⋃ i, (tile i).closedTile)ᶜ r p = 0)
    {a b : ι} (ha : (disk p r ∩ (tile a).closedTile).Nonempty)
    (hb : (disk p r ∩ (tile b).closedTile).Nonempty) :
    orientation (tile a).angle = orientation (tile b).angle := by
  classical
  obtain ⟨s, _, hmem, hcover⟩ := exists_finset_disk_cover tile hd p r
  have hpatch : (⋃ i : s, (tile i).closedTile) = ⋃ i ∈ s, (tile i).closedTile := iUnion_subtype _ _
  have hcov : disk p r ⊆ ⋃ i : s, (tile i).closedTile := by
    have hopen := (isOpen_disk p r).sdiff (isClosed_iUnion_of_finite fun i : s =>
      (tile i).isClosed_closedTile)
    intro x hx
    by_contra hn
    have hpos := hopen.measure_pos volume ⟨x, hx, hn⟩
    rw [hpatch, hcover] at hpos
    exact hw.not_gt hpos
  have hm {i : ι} (hi : (disk p r ∩ (tile i).closedTile).Nonempty) : i ∈ s := by
    obtain ⟨x, hx, hxQ⟩ := hi
    exact (hmem i).mpr
      (mem_disk_comm.mp ((tile i).disk_subset_center_disk hxQ r (mem_disk_comm.mp hx)))
  have ho {i : ι} (hi : (disk p r ∩ (tile i).closedTile).Nonempty) :
      (disk p r ∩ (tile i).openTile).Nonempty := by
    obtain ⟨x, hx, hxQ⟩ := hi
    rw [← (tile i).closure_openTile, mem_closure_iff] at hxQ
    exact hxQ _ (isOpen_disk p r) hx
  exact orientation_eq_of_disk_cover (fun i : s => tile i)
    (fun _ _ hne => hd (Subtype.val_injective.ne hne)) p hr hcov
    (a := ⟨a, hm ha⟩) (b := ⟨b, hm hb⟩) (ho ha) (ho hb)

end SquarePacking
