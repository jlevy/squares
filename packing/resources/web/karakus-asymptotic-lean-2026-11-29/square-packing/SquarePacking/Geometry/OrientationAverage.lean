module

public import SquarePacking.Geometry.OrientationStability
public import Mathlib.Analysis.Calculus.BumpFunction.InnerProduct
public import Mathlib.Analysis.Calculus.BumpFunction.Normed
public import Mathlib.Analysis.Calculus.ContDiff.Convolution
import Mathlib.MeasureTheory.Group.Integral
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Averaging orientation on a physical disk

The raw field assigns each tile's weight to its open interior. Shared
boundaries have area zero. A normalized smooth kernel on the Euclidean
plane gives pointwise bounds even when the reference point is on a tile edge.
-/

@[expose] public section
noncomputable section

open Set Filter MeasureTheory
open scoped ENNReal ContDiff Topology

namespace SquarePacking

/-- Extend tile weights by zero off the open interiors. -/
def tileField {ι : Type*} (tile : ι → UnitSquare) (weight : ι → ℝ) (x : Point) : ℝ :=
  ∑' i, (tile i).openTile.indicator (fun _ => weight i) x

theorem Packing.tileField_eq_weightDensity {ι : Type*} [Fintype ι] {a b : ℝ} (P : Packing ι a b)
    (weight : ι → ℝ) (x : Point) : tileField P.tile weight x = P.weightDensity weight x :=
  tsum_fintype _

theorem countable_tiles {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) : Countable ι :=
  hd.countable_of_isOpen_disjoint (fun i => (tile i).isOpen_openTile)
    (fun i => ⟨_, (tile i).center_mem_openTile⟩)

theorem measurable_tileField {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) (weight : ι → ℝ) :
    Measurable (tileField tile weight) := by
  let : Countable ι := countable_tiles tile hd
  exact Measurable.tsum fun i => measurable_const.indicator (tile i).isOpen_openTile.measurableSet

theorem tileField_of_mem {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) (weight : ι → ℝ)
    {x : Point} {i : ι} (hi : x ∈ (tile i).openTile) : tileField tile weight x = weight i := by
  unfold tileField
  exact (tsum_eq_single i fun k hki => indicator_of_notMem
    (fun hk => disjoint_left.mp (hd hki) hk hi) _).trans (indicator_of_mem hi _)

theorem tileField_of_outside {ι : Type*} (tile : ι → UnitSquare) (weight : ι → ℝ)
    {x : Point} (h : ∀ i, x ∉ (tile i).openTile) : tileField tile weight x = 0 := by
  simp [tileField, indicator_of_notMem, h]

theorem abs_tileField_le {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) (weight : ι → ℝ)
    {B : ℝ} (hB : 0 ≤ B) (hweight : ∀ i, |weight i| ≤ B) (x : Point) :
    |tileField tile weight x| ≤ B := by
  by_cases h : ∃ i, x ∈ (tile i).openTile
  · obtain ⟨i, hi⟩ := h
    simpa only [tileField_of_mem tile hd weight hi] using hweight i
  · push Not at h
    simpa [tileField_of_outside tile weight h] using hB

theorem ae_openTile_or_uncovered {ι : Type*} (tile : ι → UnitSquare) [Countable ι] :
    ∀ᵐ x ∂volume, (∃ i, x ∈ (tile i).openTile) ∨ x ∈ (⋃ i, (tile i).closedTile)ᶜ := by
  have hz : volume (⋃ i, ((tile i).closedTile \ (tile i).openTile)) = 0 := by
    apply measure_iUnion_null
    intro i
    rw [measure_sdiff (tile i).openTile_subset_closedTile
      (tile i).isOpen_openTile.measurableSet.nullMeasurableSet (by simp)]
    simp
  apply ae_iff.mpr
  apply measure_mono_null _ hz
  intro x hx
  by_contra hm
  apply hx
  by_cases hc : x ∈ ⋃ i, (tile i).closedTile
  · obtain ⟨i, hi⟩ := mem_iUnion.mp hc
    exact Or.inl ⟨i, by
      by_contra ho
      exact hm (mem_iUnion.mpr ⟨i, hi, ho⟩)⟩
  · exact Or.inr hc

/-- For a signed test function supported in the inner disk, the covered
part costs the local oscillation and the uncovered part costs its area.
This form also applies to tests with integral zero. -/
theorem tileField_test_error_le {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    (weight : ι → ℝ) {B : ℝ} (hB : 0 ≤ B) (hb : ∀ i, |weight i| ≤ B)
    (p : Point) {κ : Point → ℝ} (hκ : Integrable κ) (hs : Function.support κ ⊆ disk p 3)
    {M : ℝ} (hM : 0 ≤ M) (hm : ∀ x, |κ x| ≤ M) {v e : ℝ} (he : 0 ≤ e)
    (hnear : ∀ i, (disk p 4 ∩ (tile i).closedTile).Nonempty → |weight i - v| ≤ e) :
    |∫ x, κ x * (tileField tile weight x - v)| ≤
      (∫ x, |κ x|) * e + M * |v| * (localWaste (⋃ i, (tile i).closedTile)ᶜ 10 p).toReal := by
  let : Countable ι := countable_tiles tile hd
  let S := disk p 10 ∩ (⋃ i, (tile i).closedTile)ᶜ
  have hS : MeasurableSet S := (measurableSet_disk p 10).inter
    (MeasurableSet.iUnion fun i => (tile i).isClosed_closedTile.measurableSet).compl
  let penalty := S.indicator (fun _ => M * |v|)
  have hpen : Integrable penalty volume := (integrable_indicator_iff hS).mpr
    (integrableOn_const (show volume S ≠ ⊤ from localWaste_ne_top _ _ _))
  have hpen₀ (x : Point) : 0 ≤ penalty x :=
    indicator_nonneg (fun _ _ => mul_nonneg hM (abs_nonneg _)) x
  have hdiff := hκ.mul_bdd (c := B + |v|)
    ((measurable_tileField tile hd weight).sub_const v).aestronglyMeasurable
    (Eventually.of_forall fun x => (abs_sub _ _).trans
      (add_le_add_left (abs_tileField_le tile hd weight hB hb x) _))
  have hmajor : ∀ᵐ x ∂volume, |κ x * (tileField tile weight x - v)| ≤ |κ x| * e + penalty x := by
    filter_upwards [ae_openTile_or_uncovered tile] with x hx
    by_cases hk : κ x = 0
    · simpa [hk] using hpen₀ x
    have hx₃ := hs (show x ∈ Function.support κ from hk)
    rw [abs_mul]
    rcases hx with ⟨i, hi⟩ | hu
    · rw [tileField_of_mem tile hd weight hi]
      have hi' := hnear i ⟨x, disk_mono p (by norm_num) hx₃, (tile i).openTile_subset_closedTile hi⟩
      exact (mul_le_mul_of_nonneg_left hi' (abs_nonneg _)).trans (le_add_of_nonneg_right (hpen₀ x))
    · have hnone (i : ι) : x ∉ (tile i).openTile := fun hi =>
        hu (mem_iUnion.mpr ⟨i, (tile i).openTile_subset_closedTile hi⟩)
      have hxS : x ∈ S := ⟨disk_mono p (by norm_num) hx₃, hu⟩
      rw [tileField_of_outside tile weight hnone, zero_sub, abs_neg, show penalty x = M * |v| from
        indicator_of_mem hxS _]
      exact (mul_le_mul_of_nonneg_right (hm x) (abs_nonneg _)).trans
        (le_add_of_nonneg_left (mul_nonneg (abs_nonneg _) he))
  calc
    _ ≤ ∫ x, |κ x * (tileField tile weight x - v)| := abs_integral_le_integral_abs
    _ ≤ ∫ x, |κ x| * e + penalty x :=
      integral_mono_ae hdiff.abs ((hκ.abs.mul_const e).add hpen) hmajor
    _ = _ := by
      rw [integral_add (hκ.abs.mul_const e) hpen, integral_mul_const,
        show ∫ x, penalty x = volume.real S • (M * |v|) from integral_indicator_const _ hS]
      simp only [measureReal_def, smul_eq_mul, S, localWaste]
      ring

/-- The Euclidean bump is constant on the radius-two disk and vanishes outside radius three. -/
def orientationBump : ContDiffBump (0 : ℂ) := ⟨2, 3, by norm_num, by norm_num⟩

/-- A smooth unit-mass kernel supported in the physical disk of radius three. -/
def orientationKernel (z : Point) : ℝ :=
  orientationBump.normed volume (Complex.measurableEquivRealProd.symm z)

def orientationKernelHeight : ℝ := 1 / ∫ z : ℂ, orientationBump z

theorem orientationKernelHeight_pos : 0 < orientationKernelHeight :=
  one_div_pos.mpr orientationBump.integral_pos

theorem contDiff_orientationKernel : ContDiff ℝ ∞ orientationKernel :=
  orientationBump.contDiff_normed.comp Complex.equivRealProdCLM.symm.contDiff

theorem hasCompactSupport_orientationKernel : HasCompactSupport orientationKernel :=
  (orientationBump.hasCompactSupport_normed (μ := volume)).comp_homeomorph
    Complex.equivRealProdCLM.symm.toHomeomorph

theorem integral_orientationKernel : ∫ z, orientationKernel z = 1 :=
  (Complex.volume_preserving_equiv_real_prod.symm.integral_comp
    Complex.measurableEquivRealProd.symm.measurableEmbedding _).trans
    orientationBump.integral_normed

theorem orientationKernel_nonneg (z : Point) : 0 ≤ orientationKernel z :=
  orientationBump.nonneg_normed _

private theorem kernel_le_height (z : Point) : orientationKernel z ≤ orientationKernelHeight :=
  div_le_div_of_nonneg_right orientationBump.le_one orientationBump.integral_pos.le

private theorem mem_disk_sub {p x : Point} {r : ℝ} : p - x ∈ disk 0 r ↔ x ∈ disk p r := by
  let c := Complex.equivRealProdCLM.symm
  change dist (c (p - x)) (c 0) < r ↔ dist (c x) (c p) < r
  rw [map_sub, map_zero, dist_zero_right, dist_comm (c x), dist_eq_norm]

theorem support_orientationKernel_sub (p : Point) :
    Function.support (fun x => orientationKernel (p - x)) ⊆ disk p 3 := by
  intro x hx
  apply mem_disk_sub.mp
  change Complex.measurableEquivRealProd.symm (p - x) ∈ Metric.ball (0 : ℂ) orientationBump.rOut
  rw [← orientationBump.support_normed_eq (μ := volume)]
  exact hx

private theorem kernel_plateau {p x : Point} (hx : x ∈ disk p 2) :
    orientationKernel (p - x) = orientationKernelHeight := by
  have h : Complex.measurableEquivRealProd.symm (p - x) ∈ Metric.ball (0 : ℂ) orientationBump.rIn :=
    mem_disk_sub.mpr hx
  exact congrArg (fun v : ℝ => v / ∫ z : ℂ, orientationBump z)
    (orientationBump.one_of_mem_closedBall (Metric.ball_subset_closedBall h))

theorem integrable_orientationKernel_sub (p : Point) :
    Integrable (fun x => orientationKernel (p - x)) := by
  rw [Measure.volume_eq_prod]
  exact (contDiff_orientationKernel.continuous.integrable_of_hasCompactSupport
    hasCompactSupport_orientationKernel (μ := (volume : Measure ℝ).prod volume)).comp_sub_left p

theorem integral_orientationKernel_sub (p : Point) : ∫ x, orientationKernel (p - x) = 1 := by
  rw [Measure.volume_eq_prod, integral_sub_left_eq_self]
  exact integral_orientationKernel

theorem locallyIntegrable_tileField {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    (weight : ι → ℝ) {B : ℝ} (hB : 0 ≤ B) (hb : ∀ i, |weight i| ≤ B) :
    LocallyIntegrable (tileField tile weight) volume := by
  apply locallyIntegrable_iff.mpr
  intro K hK
  exact (integrableOn_const (C := B) hK.measure_ne_top).mono'
    (measurable_tileField tile hd weight).aestronglyMeasurable
    (Eventually.of_forall (abs_tileField_le tile hd weight hB hb))

/-- Smooth averaging of a tile weight with the fixed physical kernel. -/
def averagedTileField {ι : Type*} (tile : ι → UnitSquare) (weight : ι → ℝ) : Point → ℝ :=
  convolution (tileField tile weight) orientationKernel (ContinuousLinearMap.mul ℝ ℝ) volume

theorem contDiff_averagedTileField {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    (weight : ι → ℝ) {B : ℝ} (hB : 0 ≤ B) (hb : ∀ i, |weight i| ≤ B) :
    ContDiff ℝ ∞ (averagedTileField tile weight) :=
  hasCompactSupport_orientationKernel.contDiff_convolution_right _
    (locallyIntegrable_tileField tile hd weight hB hb) contDiff_orientationKernel

theorem averagedTileField_eq {ι : Type*} (tile : ι → UnitSquare) (weight : ι → ℝ) (p : Point) :
    averagedTileField tile weight p = ∫ x, orientationKernel (p - x) * tileField tile weight x := by
  apply integral_congr_ae
  exact Eventually.of_forall fun _ => mul_comm _ _

theorem integrable_kernel_mul_tileField {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    (weight : ι → ℝ) {B : ℝ} (hB : 0 ≤ B) (hb : ∀ i, |weight i| ≤ B) (p : Point) :
    Integrable (fun x => orientationKernel (p - x) * tileField tile weight x) :=
  (integrable_orientationKernel_sub p).mul_bdd
    (measurable_tileField tile hd weight).aestronglyMeasurable
    (Eventually.of_forall (abs_tileField_le tile hd weight hB hb))

/-- A constant reference value can be subtracted from the convolution because
the kernel has unit mass. Only uncovered points and local weight differences contribute. -/
theorem averagedTileField_error_le {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    (weight : ι → ℝ) {B : ℝ} (hB : 0 ≤ B) (hb : ∀ i, |weight i| ≤ B)
    (p : Point) {v e : ℝ} (he : 0 ≤ e)
    (hnear : ∀ i, (disk p 4 ∩ (tile i).closedTile).Nonempty → |weight i - v| ≤ e) :
    |averagedTileField tile weight p - v| ≤ e +
      orientationKernelHeight * |v| * (localWaste (⋃ i, (tile i).closedTile)ᶜ 10 p).toReal := by
  let κ (x : Point) := orientationKernel (p - x)
  have hκ := integrable_orientationKernel_sub p
  have herr := tileField_test_error_le tile hd weight hB hb p hκ (support_orientationKernel_sub p)
    orientationKernelHeight_pos.le
    (fun x => by rw [abs_of_nonneg (orientationKernel_nonneg _)]; exact kernel_le_height _) he hnear
  have habs : ∫ x, |κ x| = 1 := by
    simpa only [κ, abs_of_nonneg (orientationKernel_nonneg _)] using
      integral_orientationKernel_sub p
  change |∫ x, κ x * (tileField tile weight x - v)| ≤ (∫ x, |κ x|) * e + _ at herr
  simp_rw [mul_sub] at herr
  rw [integral_sub (integrable_kernel_mul_tileField tile hd weight hB hb p) (hκ.mul_const v),
    integral_mul_const, integral_orientationKernel_sub, one_mul, habs, one_mul] at herr
  exact (averagedTileField_eq tile weight p) ▸ herr

/-- The draft's unsigned regularized field, defined for a packing of the plane. -/
def averagedInclination {ι : Type*} (tile : ι → UnitSquare) : Point → ℝ :=
  averagedTileField tile (fun i => (tile i).inclination)

theorem UnitSquare.abs_inclination_le (q : UnitSquare) : |q.inclination| ≤ Real.pi / 4 := by
  simpa only [abs_of_nonneg q.inclination_nonneg] using q.inclination_le

theorem contDiff_averagedInclination {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) :
    ContDiff ℝ ∞ (averagedInclination tile) :=
  contDiff_averagedTileField tile hd _ (by positivity) (fun i => (tile i).abs_inclination_le)

universe u

/-- Both unsigned approximation inequalities of §2 at every point of a closed
tile. The two constants and the convolution kernel work for all packings. -/
theorem exists_averagedInclination_bounds :
    ∃ c C : ℝ, 0 < c ∧ 0 < C ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) →
      ∀ (i : ι) (p : Point), p ∈ (tile i).closedTile →
        c * (tile i).inclination ≤ averagedInclination tile p ∧
        |averagedInclination tile p - (tile i).inclination| ≤
          C * (localWaste (⋃ k, (tile k).closedTile)ᶜ 10 p).toReal := by
  obtain ⟨C, hC, hgeom⟩ := exists_orientationDist_le_localWaste.{u}
  refine ⟨orientationKernelHeight, C + orientationKernelHeight * (Real.pi / 4),
    orientationKernelHeight_pos,
    add_pos hC (mul_pos orientationKernelHeight_pos (by positivity)), ?_⟩
  intro ι tile hd i p hp
  let κ (x : Point) := orientationKernel (p - x)
  let weight (k : ι) := (tile k).inclination
  let raw := tileField tile weight
  let w := (localWaste (⋃ k, (tile k).closedTile)ᶜ 10 p).toReal
  constructor
  · rw [averagedInclination, averagedTileField_eq]
    change orientationKernelHeight * weight i ≤ ∫ x, κ x * raw x
    let Q := tile i
    have hraw := integrable_kernel_mul_tileField tile hd weight (by positivity)
      (fun k => (tile k).abs_inclination_le) p
    have hI : Integrable (Q.openTile.indicator (fun _ => orientationKernelHeight * weight i))
        volume :=
      (integrable_indicator_iff Q.isOpen_openTile.measurableSet).mpr (integrableOn_const (by simp))
    calc
      _ = ∫ x, Q.openTile.indicator (fun _ => orientationKernelHeight * weight i) x := by
        simp [integral_indicator_const _ Q.isOpen_openTile.measurableSet, measureReal_def]
      _ ≤ _ := by
        apply integral_mono hI hraw
        intro x
        change Q.openTile.indicator (fun _ => orientationKernelHeight * weight i) x ≤ κ x * raw x
        by_cases hx : x ∈ Q.openTile
        · have hx₂ : x ∈ disk p 2 := by
            have hc := Q.closedTile_subset_disk (Q.openTile_subset_closedTile hx)
            exact (dist_triangle _ _ _).trans_lt
              ((add_lt_add hc (mem_disk_comm.mp (Q.closedTile_subset_disk hp))).trans_eq
                (by norm_num))
          rw [indicator_of_mem hx, show raw x = weight i from tileField_of_mem tile hd weight hx,
            show κ x = orientationKernelHeight from kernel_plateau hx₂]
        · rw [indicator_of_notMem hx]
          exact mul_nonneg (orientationKernel_nonneg _) (tsum_nonneg fun k =>
            indicator_nonneg (fun _ _ => (tile k).inclination_nonneg) x)
  · have hpi : (disk p 4 ∩ (tile i).closedTile).Nonempty :=
      ⟨p, Metric.mem_ball_self (by norm_num), hp⟩
    have hnear (k : ι) (hk : (disk p 4 ∩ (tile k).closedTile).Nonempty) :
        |weight k - weight i| ≤ C * w :=
      (abs_inclination_sub_le _ _).trans (hgeom ι tile hd p k i hk hpi)
    have herr := averagedTileField_error_le tile hd weight (by positivity)
      (fun k => (tile k).abs_inclination_le) p (mul_nonneg hC.le ENNReal.toReal_nonneg) hnear
    change |averagedTileField tile weight p - weight i| ≤ (C + orientationKernelHeight *
      (Real.pi / 4)) * w
    rw [add_mul]
    exact herr.trans (add_le_add_right (mul_le_mul_of_nonneg_right
      (mul_le_mul_of_nonneg_left (tile i).abs_inclination_le orientationKernelHeight_pos.le)
      ENNReal.toReal_nonneg) _)

end SquarePacking
