module

public import SquarePacking.Geometry.OrientationGradient
public import SquarePacking.Geometry.ExteriorGrid
import Mathlib.Analysis.Calculus.Deriv.Prod
import Mathlib.MeasureTheory.Integral.IntegralEqImproper
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Row and column bounds for angular energy

The fundamental theorem of calculus on a vertical or horizontal line bounds
each value of a compactly supported field by the integral of its gradient
along that line. The two bounds together control the square integral.
-/

@[expose] public section
noncomputable section

open MeasureTheory Set Filter
open scoped ContDiff ENNReal

namespace SquarePacking

private theorem compactSupport_slice {h : Point → ℝ} (hc : HasCompactSupport h)
    {s : ℝ → Point} {axis : Point → ℝ} (ha : Continuous axis) (hs : Function.LeftInverse axis s) :
    HasCompactSupport (h ∘ s) := by
  apply exists_compact_iff_hasCompactSupport.mp ⟨axis '' tsupport h, hc.isCompact.image ha, ?_⟩
  intro x hx
  by_contra hn
  exact hx ⟨s x, subset_closure (show s x ∈ Function.support h from hn), hs x⟩

private theorem compactSupport_gradientNorm {h : Point → ℝ} (hc : HasCompactSupport h) :
    HasCompactSupport (fun p => ‖physicalGradient h p‖) := by
  apply HasCompactSupport.norm
  exact (hc.fderiv ℝ).comp_left (g := fun L : Point →L[ℝ] ℝ =>
    Complex.equivRealProdCLM.symm (L (1, 0), L (0, 1))) (by simp)

private theorem abs_le_slice_integral {h : Point → ℝ} (hh : ContDiff ℝ 1 h)
    (hc : HasCompactSupport h) {s : ℝ → Point} (hs : ContDiff ℝ 1 s) {v : Point}
    (hs' : ∀ t, HasDerivAt s v t) {axis : Point → ℝ} (ha : Continuous axis)
    (hinv : Function.LeftInverse axis s)
    (hv : ∀ z, |fderiv ℝ h z v| ≤ ‖physicalGradient h z‖) (b : ℝ) :
    |h (s b)| ≤ ∫ t, ‖physicalGradient h (s t)‖ := by
  let f := h ∘ s
  let B (t : ℝ) := ‖physicalGradient h (s t)‖
  have hf : ContDiff ℝ 1 f := hh.comp hs
  have hfc : HasCompactSupport f := compactSupport_slice hc ha hinv
  have hB : Integrable B :=
    (((continuous_physicalGradient hh).norm).comp hs.continuous).integrable_of_hasCompactSupport
      (compactSupport_slice (compactSupport_gradientNorm hc) ha hinv)
  have hderiv (t : ℝ) : deriv f t = fderiv ℝ h (s t) v :=
    (((hh.differentiable one_ne_zero (s t)).hasFDerivAt).comp_hasDerivAt t (hs' t)).deriv
  change |f b| ≤ ∫ t, B t
  rw [← hfc.integral_Iic_deriv_eq hf b]
  calc
    _ ≤ ∫ t in Iic b, |deriv f t| := abs_integral_le_integral_abs
    _ ≤ ∫ t in Iic b, B t := integral_mono
      (((hf.continuous_deriv le_rfl).integrable_of_hasCompactSupport hfc.deriv).abs.integrableOn)
      hB.integrableOn (fun t => hderiv t ▸ hv (s t))
    _ ≤ _ := setIntegral_le_integral hB (Eventually.of_forall fun _ => norm_nonneg _)

/-- Each value is bounded by the full gradient integral along either coordinate line. -/
theorem abs_le_coordinate_integrals {h : Point → ℝ} (hh : ContDiff ℝ 1 h)
    (hc : HasCompactSupport h) (p : Point) :
    |h p| ≤ (∫ y, ‖physicalGradient h (p.1, y)‖) ∧
      |h p| ≤ (∫ x, ‖physicalGradient h (x, p.2)‖) := by
  constructor
  · exact abs_le_slice_integral hh hc (contDiff_const.prodMk contDiff_id)
      (fun t => (hasDerivAt_const t p.1).prodMk (hasDerivAt_id' t)) continuous_snd
      (fun _ => rfl) (fun z => Complex.abs_im_le_norm (physicalGradient h z)) p.2
  · exact abs_le_slice_integral hh hc (contDiff_id.prodMk contDiff_const)
      (fun t => (hasDerivAt_id' t).prodMk (hasDerivAt_const t p.2)) continuous_fst
      (fun _ => rfl) (fun z => Complex.abs_re_le_norm (physicalGradient h z)) p.1

theorem integral_sq_le_sq_integral_gradient {h : Point → ℝ} (hh : ContDiff ℝ 1 h)
    (hc : HasCompactSupport h) :
    (∫ p, h p ^ 2) ≤ (∫ p, ‖physicalGradient h p‖) ^ 2 := by
  let G (p : Point) := ‖physicalGradient h p‖
  let X (x : ℝ) := ∫ y, G (x, y)
  let Y (y : ℝ) := ∫ x, G (x, y)
  have hi : Integrable G (volume.prod volume) :=
    (continuous_physicalGradient hh).norm.integrable_of_hasCompactSupport
      (compactSupport_gradientNorm hc)
  have hi₂ : Integrable (fun p => h p ^ 2) :=
    ((continuous_pow 2).comp hh.continuous).integrable_of_hasCompactSupport
      (hc.comp_left (g := fun a : ℝ => a ^ 2) (by norm_num))
  calc
    _ ≤ ∫ p : Point, X p.1 * Y p.2 := by
      apply integral_mono hi₂ (hi.integral_prod_left.mul_prod hi.integral_prod_right)
      intro p
      obtain ⟨hx, hy⟩ := abs_le_coordinate_integrals hh hc p
      change h p ^ 2 ≤ X p.1 * Y p.2
      rw [← sq_abs, sq]
      exact mul_le_mul hx hy (abs_nonneg _) ((abs_nonneg _).trans hx)
    _ = (∫ x, X x) * ∫ y, Y y := integral_prod_mul X Y
    _ = _ := by
      rw [show (∫ x, X x) = ∫ p, G p from (integral_prod G hi).symm,
        show (∫ y, Y y) = ∫ p, G p from (integral_prod_symm G hi).symm, sq]

/-- The maximum inclination on a coordinate line. A projected closed tile
contributes at both endpoints and a line meeting no tiles has value zero. -/
def lineInclination {ι : Type*} (tile : ι → UnitSquare) (axis : Point → ℝ) (t : ℝ) : ℝ :=
  ⨆ i, (axis '' (tile i).closedTile).indicator (fun _ => (tile i).inclination) t

theorem lineInclination_nonneg {ι : Type*} (tile : ι → UnitSquare) (axis : Point → ℝ) (t : ℝ) :
    0 ≤ lineInclination tile axis t :=
  Real.iSup_nonneg fun i => indicator_nonneg (fun _ _ => (tile i).inclination_nonneg) t

theorem measurable_lineInclination {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    {axis : Point → ℝ} (ha : Continuous axis) : Measurable (lineInclination tile axis) := by
  let : Countable ι := countable_tiles tile hd
  exact Measurable.iSup fun i => measurable_const.indicator
    (((tile i).isCompact_closedTile.image ha).isClosed.measurableSet)

theorem inclination_le_lineInclination {ι : Type*} (tile : ι → UnitSquare) (axis : Point → ℝ)
    {i : ι} {p : Point} (hp : p ∈ (tile i).closedTile) :
    (tile i).inclination ≤ lineInclination tile axis (axis p) := by
  apply le_ciSup_of_le (f := fun k => (axis '' (tile k).closedTile).indicator
    (fun _ => (tile k).inclination) (axis p)) ?_ i
  · exact (indicator_of_mem (mem_image_of_mem axis hp) (fun _ => (tile i).inclination)).symm.le
  · exact ⟨Real.pi / 4, forall_mem_range.mpr fun k => by
      by_cases h : axis p ∈ axis '' (tile k).closedTile
      · simpa only [indicator_of_mem h] using (tile k).inclination_le
      · simp only [indicator_of_notMem h]; positivity⟩

private theorem lineInclination_le_of_bound {ι : Type*} (tile : ι → UnitSquare) (axis : Point → ℝ)
    (t : ℝ) {B : ℝ} (hB : 0 ≤ B)
    (h : ∀ i p, p ∈ (tile i).closedTile → axis p = t → (tile i).inclination ≤ B) :
    lineInclination tile axis t ≤ B := by
  refine Real.iSup_le (fun i => ?_) hB
  by_cases hi : t ∈ axis '' (tile i).closedTile
  · rw [indicator_of_mem hi]
    obtain ⟨p, hp, ht⟩ := hi
    exact h i p hp ht
  · simpa only [indicator_of_notMem hi] using hB

universe u

/-- The row and column integrals are controlled by total waste whenever all
tilted tiles are confined to a compact set, as in an exterior grid completion. -/
theorem exists_lineInclination_budget :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) →
      ∀ K : Set Point, IsCompact K → (∀ i, (tile i).inclination ≠ 0 → (tile i).openTile ⊆ K) →
      volume (⋃ i, (tile i).closedTile)ᶜ ≠ ⊤ →
      Integrable (lineInclination tile Prod.fst) ∧ Integrable (lineInclination tile Prod.snd) ∧
      (∫ x, lineInclination tile Prod.fst x) + (∫ y, lineInclination tile Prod.snd y) ≤
        C * (volume (⋃ i, (tile i).closedTile)ᶜ).toReal := by
  obtain ⟨c, _, hc, _, hbase⟩ := exists_averagedInclination_bounds.{u}
  obtain ⟨A, hA, hbudget⟩ := exists_integral_orientationGradient_bound.{u}
  refine ⟨2 * A / c, by positivity, ?_⟩
  intro ι tile hd K hK htilt hfin
  let g := averagedInclination tile
  let G (p : Point) := ‖physicalGradient g p‖
  let X (x : ℝ) := ∫ y, G (x, y)
  let Y (y : ℝ) := ∫ x, G (x, y)
  have hcs := (hasCompactSupport_orientationFields tile hd hK htilt).1
  have hs : ContDiff ℝ 1 g := (contDiff_averagedInclination tile hd).of_le (by simp)
  obtain ⟨hG, _, hcost⟩ := hbudget ι tile hd hfin
  have hprod : Integrable G (volume.prod volume) := hG
  have hget (i : ι) (p : Point) (hp : p ∈ (tile i).closedTile) :
      (tile i).inclination ≤ X p.1 / c ∧ (tile i).inclination ≤ Y p.2 / c := by
    have hlo := (hbase ι tile hd i p hp).1
    obtain ⟨hx, hy⟩ := abs_le_coordinate_integrals hs hcs p
    rw [le_div_iff₀ hc, le_div_iff₀ hc]
    change c * (tile i).inclination ≤ g p at hlo
    constructor <;> linarith [le_abs_self (g p)]
  have hx (t : ℝ) : lineInclination tile Prod.fst t ≤ X t / c :=
    lineInclination_le_of_bound tile _ _ (div_nonneg (integral_nonneg fun _ => norm_nonneg _) hc.le)
      fun i p hp ht => ht ▸ (hget i p hp).1
  have hy (t : ℝ) : lineInclination tile Prod.snd t ≤ Y t / c :=
    lineInclination_le_of_bound tile _ _ (div_nonneg (integral_nonneg fun _ => norm_nonneg _) hc.le)
      fun i p hp ht => ht ▸ (hget i p hp).2
  have hiX := hprod.integral_prod_left.div_const c
  have hiY := hprod.integral_prod_right.div_const c
  have hix := hiX.mono' (measurable_lineInclination tile hd continuous_fst).aestronglyMeasurable
    (Eventually.of_forall fun t => (Real.norm_of_nonneg (lineInclination_nonneg tile _ t)).le.trans
      (hx t))
  have hiy := hiY.mono' (measurable_lineInclination tile hd continuous_snd).aestronglyMeasurable
    (Eventually.of_forall fun t => (Real.norm_of_nonneg (lineInclination_nonneg tile _ t)).le.trans
      (hy t))
  refine ⟨hix, hiy, (add_le_add (integral_mono hix hiX hx) (integral_mono hiy hiY hy)).trans ?_⟩
  change (∫ x, X x / c) + (∫ y, Y y / c) ≤ _
  rw [integral_div, integral_div, show (∫ x, X x) = ∫ p, G p from (integral_prod G hprod).symm,
    show (∫ y, Y y) = ∫ p, G p from (integral_prod_symm G hprod).symm]
  have hGle : (∫ p, G p) ≤ A * (volume (⋃ i, (tile i).closedTile)ᶜ).toReal :=
    (le_add_of_nonneg_right (integral_nonneg fun _ => norm_nonneg _)).trans hcost
  calc
    _ = 2 * (∫ p, G p) / c := by ring
    _ ≤ 2 * (A * (volume (⋃ i, (tile i).closedTile)ᶜ).toReal) / c := by gcongr
    _ = _ := by ring

/-- The square integral of the smoothed inclination has a quadratic waste budget. -/
theorem exists_averagedInclination_sq_budget :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) →
      ∀ K : Set Point, IsCompact K → (∀ i, (tile i).inclination ≠ 0 → (tile i).openTile ⊆ K) →
      volume (⋃ i, (tile i).closedTile)ᶜ ≠ ⊤ →
      (∫ p, averagedInclination tile p ^ 2) ≤
        C * (volume (⋃ i, (tile i).closedTile)ᶜ).toReal ^ 2 := by
  obtain ⟨A, hA, hbudget⟩ := exists_integral_orientationGradient_bound.{u}
  refine ⟨A ^ 2, sq_pos_of_pos hA, ?_⟩
  intro ι tile hd K hK htilt hfin
  obtain ⟨_, _, hsum⟩ := hbudget ι tile hd hfin
  have hg := integral_sq_le_sq_integral_gradient ((contDiff_averagedInclination tile hd).of_le
    (by simp)) (hasCompactSupport_orientationFields tile hd hK htilt).1
  have hle := (le_add_of_nonneg_right (integral_nonneg
    (fun p => norm_nonneg (physicalGradient (averagedSlope tile) p)))).trans hsum
  rw [← mul_pow]
  exact hg.trans (pow_le_pow_left₀ (integral_nonneg fun _ => norm_nonneg _) hle 2)

universe v

/-- An exterior completion with the same waste and all tilted tiles in the rectangle gives
the coarse angular energy bound, uniformly in the side lengths. -/
theorem exists_angularEnergy_bound_of_completion :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℝ} (P : Packing ι a b), 0 ≤ a → 0 ≤ b →
      ∀ (κ : Type v) (ext : κ → UnitSquare), let tile := Sum.elim P.tile ext
      (Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) →
      (∀ i, (tile i).inclination ≠ 0 → (tile i).openTile ⊆ rect a b) →
      volume (⋃ i, (tile i).closedTile)ᶜ = ENNReal.ofReal P.waste →
      P.angularEnergy ≤ C * P.waste ^ 2 := by
  obtain ⟨A, hA, hlines⟩ := exists_lineInclination_budget.{max u v}
  refine ⟨A ^ 2, sq_pos_of_pos hA, ?_⟩
  intro ι _ a b P ha hb κ ext tile hd htilt hw
  let X := lineInclination tile Prod.fst
  let Y := lineInclination tile Prod.snd
  have hE := P.waste_nonneg ha hb
  have hfin : volume (⋃ i, (tile i).closedTile)ᶜ ≠ ⊤ := hw ▸ ENNReal.ofReal_ne_top
  obtain ⟨hiX, hiY, hXY⟩ :=
    hlines _ tile hd (rect a b) (isCompact_Icc.prod isCompact_Icc) htilt hfin
  change (∫ x, X x) + (∫ y, Y y) ≤ A * (volume (⋃ i, (tile i).closedTile)ᶜ).toReal at hXY
  rw [hw, ENNReal.toReal_ofReal hE] at hXY
  have hx (x : ℝ) : 0 ≤ X x := lineInclination_nonneg tile _ x
  have hy (y : ℝ) : 0 ≤ Y y := lineInclination_nonneg tile _ y
  have hX : 0 ≤ ∫ x, X x := integral_nonneg hx
  have hY : 0 ≤ ∫ y, Y y := integral_nonneg hy
  calc
    P.angularEnergy ≤ (∫ x, X x) * ∫ y, Y y := P.angularEnergy_le_projection_product X Y hiX hiY
      hx hy (fun i _ hi => inclination_le_lineInclination tile _ (i := Sum.inl i)
        ((P.tile i).openTile_subset_closedTile hi))
      (fun i _ hi => inclination_le_lineInclination tile _ (i := Sum.inl i)
        ((P.tile i).openTile_subset_closedTile hi))
    _ ≤ ((∫ x, X x) + ∫ y, Y y) ^ 2 := by
      nlinarith [mul_nonneg hX hY, sq_nonneg (∫ x, X x), sq_nonneg (∫ y, Y y)]
    _ ≤ (A * P.waste) ^ 2 := pow_le_pow_left₀ (add_nonneg hX hY) hXY 2
    _ = _ := mul_pow _ _ _

/-- The coarse angular energy estimate for every finite packing of an integer rectangle.
The same positive constant works for all side lengths, including at zero waste. -/
theorem exists_packing_angularEnergy_bound :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℕ} (P : Packing ι a b),
      P.angularEnergy ≤ C * P.waste ^ 2 := by
  obtain ⟨C, hC, h⟩ := exists_angularEnergy_bound_of_completion.{u, 0}
  exact ⟨C, hC, fun ι _ a b P => h ι P (by positivity) (by positivity) (ExteriorIndex a b)
    (fun z => gridSquare z.val) P.gridCompletion_disjoint P.gridCompletion_tilted
    P.volume_gridCompletion_uncovered⟩

/-- Coarse angular energy bound in an integer rectangle (§2). -/
def CoarseEnergyEstimate (K : ℝ) : Prop :=
  ∀ {a b n : ℕ} (P : Packing (Fin n) a b), 1 ≤ P.waste →
    P.angularEnergy ≤ K * P.waste ^ 2

theorem exists_coarseEnergyEstimate : ∃ K > (0 : ℝ), CoarseEnergyEstimate K := by
  obtain ⟨K, hK, h⟩ := exists_packing_angularEnergy_bound.{0}
  exact ⟨K, hK, fun P _ => h _ P⟩

end SquarePacking
