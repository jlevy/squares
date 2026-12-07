module

public import SquarePacking.Geometry.Basic
public import Mathlib.MeasureTheory.Measure.Lebesgue.VolumeOfBalls
import Mathlib.Tactic.GCongr
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-! # Fixed-radius waste in the physical plane

The coordinate type carries the product metric. Pulling back complex disks
gives the Euclidean disks used in §2 of the draft.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

/-- The Euclidean disk centered at `p` in physical coordinates. -/
def disk (p : Point) (r : ℝ) : Set Point :=
  Complex.measurableEquivRealProd.symm ⁻¹' Metric.ball (Complex.measurableEquivRealProd.symm p) r

theorem isOpen_disk (p : Point) (r : ℝ) : IsOpen (disk p r) :=
  Metric.isOpen_ball.preimage Complex.equivRealProdCLM.symm.continuous

theorem measurableSet_disk (p : Point) (r : ℝ) : MeasurableSet (disk p r) :=
  (isOpen_disk p r).measurableSet

theorem mem_disk_comm {x p : Point} {r : ℝ} : x ∈ disk p r ↔ p ∈ disk x r :=
  Metric.mem_ball_comm

theorem disk_mono (p : Point) {r R : ℝ} (h : r ≤ R) : disk p r ⊆ disk p R :=
  preimage_mono (Metric.ball_subset_ball h)

theorem mem_disk_add (p v x : Point) (r : ℝ) : x + v ∈ disk (p + v) r ↔ x ∈ disk p r := by
  let c := Complex.equivRealProdCLM.symm
  change dist (c (x + v)) (c (p + v)) < r ↔ dist (c x) (c p) < r
  rw [map_add, map_add, dist_add_right]

def diskArea (r : ℝ) : ℝ≥0∞ := ENNReal.ofReal r ^ 2 * NNReal.pi

@[simp] theorem diskArea_ne_top (r : ℝ) : diskArea r ≠ ∞ :=
  ENNReal.mul_ne_top (ENNReal.pow_ne_top ENNReal.ofReal_ne_top) ENNReal.coe_ne_top

@[simp] theorem volume_disk (p : Point) (r : ℝ) : volume (disk p r) = diskArea r := by
  rw [disk, Complex.volume_preserving_equiv_real_prod.symm.measure_preimage
    Metric.isOpen_ball.measurableSet.nullMeasurableSet, Complex.volume_ball, diskArea]

/-- The uncovered area in one disk. For the draft take `r = 10`. -/
def localWaste (U : Set Point) (r : ℝ) (p : Point) : ℝ≥0∞ := volume (disk p r ∩ U)

theorem localWaste_translate_tiles {ι : Type*} (tile : ι → UnitSquare) (r : ℝ) (p v : Point) :
    localWaste (⋃ i, ((tile i).translate v).closedTile)ᶜ r (p + v) =
      localWaste (⋃ i, (tile i).closedTile)ᶜ r p := by
  unfold localWaste
  rw [Measure.volume_eq_prod, ← measure_preimage_add_right ((volume : Measure ℝ).prod volume)
    v (disk (p + v) r ∩ _)]
  congr 1
  ext x
  simp only [mem_preimage, mem_inter_iff, mem_disk_add, mem_compl_iff, mem_iUnion,
    UnitSquare.mem_closedTile_translate, add_sub_cancel_right]

theorem localWaste_le_diskArea (U : Set Point) (r : ℝ) (p : Point) :
    localWaste U r p ≤ diskArea r :=
  (measure_mono inter_subset_left).trans_eq (volume_disk p r)

theorem localWaste_ne_top (U : Set Point) (r : ℝ) (p : Point) : localWaste U r p ≠ ∞ :=
  ne_top_of_le_ne_top (diskArea_ne_top r) (localWaste_le_diskArea U r p)

private theorem localWaste_eq_lintegral (U : Set Point) (r : ℝ) (p : Point) :
    localWaste U r p = ∫⁻ x in U, (disk p r).indicator (fun _ => (1 : ℝ≥0∞)) x := by
  rw [lintegral_indicator (measurableSet_disk p r)]
  simp [localWaste, Measure.restrict_apply, measurableSet_disk]

private theorem measurable_disk_indicator (r : ℝ) :
    Measurable (Function.uncurry fun p x : Point =>
      (disk p r).indicator (fun _ => (1 : ℝ≥0∞)) x) := by
  let e := Complex.equivRealProdCLM.symm
  have hm : MeasurableSet {z : Point × Point | dist (e z.2) (e z.1) < r} :=
    (isOpen_lt ((e.continuous.comp continuous_snd).dist (e.continuous.comp continuous_fst))
      continuous_const).measurableSet
  classical
  exact Measurable.ite hm measurable_const measurable_const

theorem measurable_localWaste (U : Set Point) (r : ℝ) : Measurable (localWaste U r) := by
  rw [funext (localWaste_eq_lintegral U r)]
  exact (measurable_disk_indicator r).lintegral_prod_right

/-- Fubini gives the exact first waste budget, for every radius. -/
theorem lintegral_localWaste (U : Set Point) (r : ℝ) :
    ∫⁻ p, localWaste U r p = diskArea r * volume U := by
  simp_rw [localWaste_eq_lintegral]
  rw [lintegral_lintegral_swap (measurable_disk_indicator r).aemeasurable]
  have h (x : Point) : (∫⁻ p, (disk p r).indicator (fun _ => (1 : ℝ≥0∞)) x) = diskArea r := by
    calc
      _ = ∫⁻ p, (disk x r).indicator (fun _ => (1 : ℝ≥0∞)) p := by
        apply lintegral_congr
        intro p
        by_cases hx : x ∈ disk p r
        · rw [indicator_of_mem hx, indicator_of_mem (mem_disk_comm.mp hx)]
        · rw [indicator_of_notMem hx, indicator_of_notMem (mem_disk_comm.not.mp hx)]
      _ = _ := by rw [lintegral_indicator (measurableSet_disk x r)]; simp
  simp_rw [h]
  simp

theorem Packing.lintegral_localWaste_uncovered {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (ha : 0 ≤ a) (r : ℝ) :
    ∫⁻ p, localWaste P.uncovered r p = diskArea r * ENNReal.ofReal P.waste := by
  rw [lintegral_localWaste, P.volume_uncovered ha]

namespace UnitSquare

/-- Every point of a tile is at Euclidean distance strictly less than one
from its center. This also applies to the four corners. -/
theorem closedTile_subset_disk (q : UnitSquare) : q.closedTile ⊆ disk q.center 1 := by
  intro p hp
  obtain ⟨⟨hu₀, hu₁⟩, ⟨hv₀, hv₁⟩⟩ := hp
  have hrot : (q.coord p).1 ^ 2 + (q.coord p).2 ^ 2 =
      (p.1 - q.center.1) ^ 2 + (p.2 - q.center.2) ^ 2 := by
    unfold coord
    linear_combination ((p.1 - q.center.1) ^ 2 + (p.2 - q.center.2) ^ 2) *
      Real.sin_sq_add_cos_sq q.angle
  change dist (Complex.measurableEquivRealProd.symm p)
    (Complex.measurableEquivRealProd.symm q.center) < 1
  rw [dist_eq_norm, ← sq_lt_sq₀ (norm_nonneg _) zero_le_one, Complex.sq_norm]
  change (p.1 - q.center.1) * (p.1 - q.center.1) + (p.2 - q.center.2) * (p.2 - q.center.2) < 1 ^ 2
  nlinarith [mul_nonneg (sub_nonneg.mpr hu₀) (sub_nonneg.mpr hu₁),
    mul_nonneg (sub_nonneg.mpr hv₀) (sub_nonneg.mpr hv₁)]

theorem disk_subset_center_disk (q : UnitSquare) {p : Point} (hp : p ∈ q.closedTile) (r : ℝ) :
    disk p r ⊆ disk q.center (r + 1) := by
  intro x hx
  exact (dist_triangle _ _ _).trans_lt (add_lt_add hx (q.closedTile_subset_disk hp))

theorem localWaste_le_center (q : UnitSquare) {p : Point} (hp : p ∈ q.closedTile)
    (U : Set Point) (r : ℝ) : localWaste U r p ≤ localWaste U (r + 1) q.center :=
  measure_mono (inter_subset_inter_left U (q.disk_subset_center_disk hp r))

end UnitSquare

/-- Uniform multiplicity from disjoint interiors of area one. The index type can
also describe a packing of the whole plane. -/
theorem card_centers_in_disk_le {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    (p : Point) (r : ℝ) (s : Finset ι) (hs : ∀ i ∈ s, (tile i).center ∈ disk p r) :
    (s.card : ℝ≥0∞) ≤ diskArea (r + 1) := by
  classical
  have hsub : (⋃ i ∈ s, (tile i).openTile) ⊆ disk p (r + 1) := by
    refine iUnion₂_subset fun i hi x hx => ?_
    have hc := (tile i).closedTile_subset_disk ((tile i).openTile_subset_closedTile hx)
    exact (dist_triangle _ _ _).trans_lt ((add_lt_add hc (hs i hi)).trans_eq (add_comm 1 r))
  have hm := measure_mono (μ := volume) hsub
  rwa [measure_biUnion_finset (fun i _ j _ hij => hd hij)
    (fun i _ => (tile i).isOpen_openTile.measurableSet), volume_disk,
    Finset.sum_congr rfl (fun i _ => (tile i).volume_openTile), Finset.sum_const,
    nsmul_one] at hm

private theorem sum_center_localWaste_le {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    (U : Set Point) (r : ℝ) (s : Finset ι) :
    ∑ i ∈ s, localWaste U r (tile i).center ≤ diskArea (r + 1) * volume U := by
  classical
  simp_rw [localWaste_eq_lintegral]
  rw [← lintegral_finsetSum _ (fun i _ =>
    measurable_const.indicator (measurableSet_disk (tile i).center r))]
  calc
    _ ≤ ∫⁻ _ in U, diskArea (r + 1) := by
      apply lintegral_mono
      intro x
      simp only [Set.indicator, Finset.sum_boole]
      exact card_centers_in_disk_le tile hd x r _ fun i hi =>
        mem_disk_comm.mp (Finset.mem_filter.mp hi).2
    _ = _ := by simp

/-- Sum of the suprema of local waste over closed tiles. At radius ten the
constant is the area of a disk of radius twelve. -/
theorem tsum_tile_sup_localWaste_le {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    (U : Set Point) (r : ℝ) :
    ∑' i, (⨆ p ∈ (tile i).closedTile, localWaste U r p) ≤ diskArea (r + 1 + 1) * volume U := by
  rw [tsum_eq_iSup_sum]
  refine iSup_le fun s => (Finset.sum_le_sum fun i _ => ?_).trans
    (sum_center_localWaste_le tile hd U (r + 1) s)
  exact iSup_le fun p => iSup_le fun hp => (tile i).localWaste_le_center hp U r

/-- Integral around the tile boundary in its four unit-speed edge parameters. -/
def UnitSquare.boundaryLIntegral (q : UnitSquare) (f : Point → ℝ≥0∞) : ℝ≥0∞ :=
  ∫⁻ t in Icc (-(1 / 2 : ℝ)) (1 / 2),
    f (q.verticalLine (-(1 / 2)) t) + f (q.verticalLine (1 / 2) t) +
    f (q.verticalLine t (-(1 / 2))) + f (q.verticalLine t (1 / 2))

theorem UnitSquare.boundaryLIntegral_le (q : UnitSquare) (f : Point → ℝ≥0∞) :
    q.boundaryLIntegral f ≤ 4 * ⨆ p ∈ q.closedTile, f p := by
  let M := ⨆ p ∈ q.closedTile, f p
  let I := Icc (-(1 / 2 : ℝ)) (1 / 2)
  have hedge {u v : ℝ} (hu : u ∈ I) (hv : v ∈ I) : f (q.verticalLine u v) ≤ M := by
    have hm : q.verticalLine u v ∈ q.closedTile := by
      change q.coord (q.verticalLine u v) ∈ I ×ˢ I
      rw [q.coord_verticalLine]
      exact ⟨hu, hv⟩
    exact le_iSup₂_of_le _ hm le_rfl
  have hlo : -(1 / 2 : ℝ) ∈ I := left_mem_Icc.mpr (by norm_num)
  have hhi : (1 / 2 : ℝ) ∈ I := right_mem_Icc.mpr (by norm_num)
  calc
    q.boundaryLIntegral f ≤ ∫⁻ _ in I, M + M + M + M := by
      refine setLIntegral_mono' measurableSet_Icc fun t ht => ?_
      exact add_le_add (add_le_add (add_le_add (hedge hlo ht) (hedge hhi ht)) (hedge ht hlo))
        (hedge ht hhi)
    _ = 4 * M := by norm_num [I, Real.volume_Icc]; ring

/-- Summed boundary budget from §2, including the lateral edges used for flux. -/
theorem tsum_boundary_localWaste_le {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    (U : Set Point) (r : ℝ) :
    ∑' i, (tile i).boundaryLIntegral (localWaste U r) ≤ 4 * (diskArea (r + 1 + 1) * volume U) := by
  calc
    _ ≤ ∑' i, 4 * ⨆ p ∈ (tile i).closedTile, localWaste U r p :=
      tsum_le_tsum fun i => (tile i).boundaryLIntegral_le _
    _ = _ := ENNReal.tsum_mul_left
    _ ≤ _ := mul_le_mul_right (tsum_tile_sup_localWaste_le tile hd U r) _

end SquarePacking
