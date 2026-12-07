module

public import SquarePacking.Transport.PackingTransport
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus

/-! # Cost-controlled labels for the packing flow

Use total Jacobian-weighted local waste to select the labels. Its integral
over the incoming line is exactly the plane integral of local waste. The
Jacobian equation then controls every time on a retained trajectory. This
avoids introducing a first hitting time for each label.
-/

@[expose] public section
noncomputable section

open Set Function MeasureTheory
open scoped ENNReal ContDiff

namespace SquarePacking

/-- The analytic conclusions for labels retained by the cost threshold. -/
structure CostControlledFlow {ι : Type*} (d : TransportDirection) (tile : ι → UnitSquare)
    (K τ : ℝ) {t₀ : ℝ} (F : TransverseFlow (d.velocity tile (K * τ)) t₀) : Prop where
  exterior_time : t₀ < -10
  exterior_inclination : ∀ s ≤ t₀, ∀ l, averagedInclination tile (d.physical (l, s)) = 0
  jacobian_budget : ∀ t, (∫⁻ l, ENNReal.ofReal |F.jacobian t l - 1|) ≤
    ENNReal.ofReal K * (diskArea 10 * volume (⋃ i, (tile i).closedTile)ᶜ)
  jacobian_bounds : ∀ t l, l ∈ F.lowCostLabels (d.wasteDensity tile) τ →
    1 / 2 ≤ F.jacobian t l ∧ F.jacobian t l ≤ 2
  along_trajectory : ∀ t l, l ∈ F.lowCostLabels (d.wasteDensity tile) τ →
    let p := d.physical (F.position t l, t)
    |averagedInclination tile p| ≤ K * τ ∧
    transportSlope tile (K * τ) p = averagedSlope tile p ∧
    transportSecant tile (K * τ) p = 2 * ((Real.cos (averagedInclination tile p))⁻¹ - 1) ∧
    ∀ i, p ∈ (tile i).closedTile → (tile i).inclination ≤ K * τ

private theorem eNorm_apply_le_cost {C : ℝ} (hC : 0 ≤ C) {W : ℝ≥0∞} (hW : W ≠ ⊤)
    (L : Point →L[ℝ] ℝ) (hL : ‖L‖ ≤ C * W.toReal) {v : Point} (hv : ‖v‖ ≤ 1) :
    ‖L v‖ₑ ≤ ENNReal.ofReal C * W := by
  rw [← ofReal_norm, ← ENNReal.ofReal_toReal (a := W) hW, ← ENNReal.ofReal_mul hC]
  exact ENNReal.ofReal_le_ofReal <| (L.le_opNorm v).trans <|
    (mul_le_of_le_one_right (norm_nonneg _) hv).trans hL

universe u

/-- The stopped flow for a plane packing whose tilted tiles are confined to a compact set. -/
theorem exists_costControlled_flow :
    ∃ K τ₀ : ℝ, 0 < K ∧ 0 < τ₀ ∧ 2 * (K * τ₀) ≤ 1 / 2 ∧ K * τ₀ ≤ Real.pi / 32 ∧
      ∀ (ι : Type u) (tile : ι → UnitSquare),
        (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
        ∀ S : Set Point, IsCompact S → (∀ i, (tile i).inclination ≠ 0 → (tile i).openTile ⊆ S) →
        ∀ (d : TransportDirection) (τ : ℝ), 0 < τ → τ ≤ τ₀ →
        ∃ (t₀ : ℝ) (F : TransverseFlow (d.velocity tile (K * τ)) t₀),
          CostControlledFlow d tile K τ F := by
  obtain ⟨C, hC, hD⟩ := TransportDirection.exists_fderiv_bound.{u}
  obtain ⟨c, _, hc, _, htile⟩ := exists_averagedInclination_bounds.{u}
  let K := max (8 * C) (2 * C / c)
  have hK₁ : 8 * C ≤ K := le_max_left ..
  have hK₂ : 2 * C / c ≤ K := le_max_right ..
  have hK : 0 < K := (by positivity : 0 < 8 * C).trans_le hK₁
  let τ₀ := min (1 / 4) (Real.pi / 32) / K
  have hτ₀ : 0 < τ₀ := div_pos (lt_min (by norm_num) (by positivity)) hK
  have hscale : K * τ₀ = min (1 / 4) (Real.pi / 32) := by dsimp [τ₀]; field_simp
  have hs : K * τ₀ ≤ 1 / 4 := hscale.trans_le (min_le_left ..)
  refine ⟨K, τ₀, hK, hτ₀, by linarith, hscale.trans_le (min_le_right ..), ?_⟩
  intro ι tile hd S hS ht d τ hτ hτsmall
  let r := K * τ
  let g := averagedInclination tile ∘ d.physical
  let w := d.wasteDensity tile
  have hr : 0 < r := mul_pos hK hτ
  have hrsmall : r ≤ 1 / 4 := (mul_le_mul_of_nonneg_left hτsmall hK.le).trans hs
  have hCτ : 8 * C * τ ≤ r := mul_le_mul_of_nonneg_right hK₁ hτ.le
  have hb : ContDiff ℝ 1 (d.velocity tile r) :=
    (d.contDiff_velocity tile hd r).of_le (by simp)
  have hg : ContDiff ℝ 1 g :=
    ((contDiff_averagedInclination tile hd).comp
      d.physical.toContinuousLinearEquiv.contDiff).of_le (by simp)
  obtain ⟨t₀, hext, hinit, ⟨F⟩⟩ := d.exists_flow tile hd
    hS ht r (-10)
  have hdiff (z : Point) : ‖fderiv ℝ g z‖ + ‖fderiv ℝ (d.velocity tile r) z‖ ≤
      C * (w z).toReal := hD _ tile hd d r z
  have hwfin (z : Point) : w z ≠ ⊤ := localWaste_ne_top _ 10 (d.physical z)
  have hder (z : Point) : ENNReal.ofReal |transverseDerivative (d.velocity tile r) z| ≤
      ENNReal.ofReal C * w z := by
    rw [← Real.eNorm_eq_ofReal_abs]
    exact eNorm_apply_le_cost hC.le (hwfin z) _
      ((le_add_of_nonneg_left (norm_nonneg _)).trans (hdiff z)) (by simp)
  have hJ (t l : ℝ) (hl : l ∈ F.lowCostLabels w τ) :=
    F.jacobian_bounds_of_weightedCost hb hC.le (by linarith) hder
      (le_of_lt (show F.weightedCost w l < ENNReal.ofReal τ from hl)) t
  refine ⟨t₀, F, hext, hinit, fun t => ?_, hJ, fun t l hl => ?_⟩
  · calc
      _ ≤ ∫⁻ z, ENNReal.ofReal C * w z := (F.jacobian_budget hb t).trans (lintegral_mono hder)
      _ = ENNReal.ofReal C * (diskArea 10 * volume (⋃ i, (tile i).closedTile)ᶜ) := by
        rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top, d.lintegral_wasteDensity tile]
      _ ≤ _ := mul_le_mul_left (ENNReal.ofReal_le_ofReal (by linarith : C ≤ K)) _
  · let z (s : ℝ) : Point := (F.position s l, s)
    have hcost : F.weightedCost w l ≤ ENNReal.ofReal τ := le_of_lt hl
    have hobs := F.observable_variation_le hg hb.continuous t l
    have hzero : g (l, t₀) = 0 := hinit t₀ le_rfl l
    rw [hzero, sub_zero] at hobs
    have hpath (s : ℝ) : ‖fderiv ℝ g (z s) (d.velocity tile r (z s), 1)‖ₑ ≤
        ENNReal.ofReal C * w (z s) := by
      apply eNorm_apply_le_cost hC.le (hwfin (z s)) _
        ((le_add_of_nonneg_right (norm_nonneg _)).trans (hdiff _))
      rw [Prod.norm_mk]
      exact max_le ((d.norm_velocity_le tile hr _).trans (by linarith)) (by simp)
    have hangle : ENNReal.ofReal |g (z t)| ≤ ENNReal.ofReal (2 * C * τ) := calc
      _ ≤ ∫⁻ s, ENNReal.ofReal C * w (z s) := hobs.trans (lintegral_mono hpath)
      _ = ENNReal.ofReal C * ∫⁻ s, w (z s) := lintegral_const_mul' _ _ ENNReal.ofReal_ne_top
      _ ≤ ENNReal.ofReal C * (2 * ENNReal.ofReal τ) := mul_le_mul_right
        ((F.trajectory_cost_le_two w (fun s => (hJ s l hl).1)).trans (mul_le_mul_right hcost 2)) _
      _ = _ := by simp [ENNReal.ofReal_mul, hC.le, mul_assoc, mul_left_comm]
    let p := d.physical (z t)
    have hsmall : |averagedInclination tile p| ≤ 2 * C * τ :=
      (ENNReal.ofReal_le_ofReal_iff (by positivity)).mp hangle
    have hgcap : |averagedInclination tile p| ≤ r := hsmall.trans (by linarith)
    have hfcap := abs_averagedSlope_le tile hd p
    have hgupper := (le_abs_self _).trans hsmall
    refine ⟨hgcap, smoothSaturation_eq_self hr (by linarith),
      ?_, fun i hi => ?_⟩
    · change transportSecant tile r p = 2 * ((Real.cos (averagedInclination tile p))⁻¹ - 1)
      rw [transportSecant, smoothSaturation_eq_self hr hgcap]
    · have hci := (htile _ tile hd i p hi).1
      have hkc := (div_le_iff₀ hc).mp hK₂
      have hmul := mul_le_mul_of_nonneg_right hkc hτ.le
      change (tile i).inclination ≤ K * τ
      apply le_of_mul_le_mul_left _ hc
      nlinarith

/-- Absolute constants work for all finite packings of integer rectangles, both directions,
and all thresholds up to $τ₀$. The cap radius for both transport fields is $Kτ$. -/
theorem exists_costControlled_packingFlow :
    ∃ K τ₀ : ℝ, 0 < K ∧ 0 < τ₀ ∧ 2 * (K * τ₀) ≤ 1 / 2 ∧ K * τ₀ ≤ Real.pi / 32 ∧
      ∀ (ι : Type u) [Fintype ι] (a b : ℕ) (P : Packing ι a b) (d : TransportDirection)
        (τ : ℝ), 0 < τ → τ ≤ τ₀ →
        ∃ (t₀ : ℝ) (F : TransverseFlow (d.velocity P.gridCompletion (K * τ)) t₀),
          CostControlledFlow d P.gridCompletion K τ F := by
  obtain ⟨K, τ₀, hK, hτ₀, hv, ha, hf⟩ := exists_costControlled_flow.{u}
  exact ⟨K, τ₀, hK, hτ₀, hv, ha, fun _ _ _ _ P => hf _ P.gridCompletion
    P.gridCompletion_disjoint _ (isCompact_Icc.prod isCompact_Icc) P.gridCompletion_tilted⟩

namespace CostControlledFlow

variable {ι : Type*} {tile : ι → UnitSquare} {d : TransportDirection} {K τ t₀ : ℝ}
  {F : TransverseFlow (d.velocity tile (K * τ)) t₀} (H : CostControlledFlow d tile K τ F)
  (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)

/-- The real-valued Jacobian budget in terms of the waste of the original rectangle packing. -/
theorem packing_jacobian_budget [Fintype ι] {a b : ℕ} {P : Packing ι a b}
    {X : TransverseFlow (d.velocity P.gridCompletion (K * τ)) t₀}
    (hX : CostControlledFlow d P.gridCompletion K τ X) (hK : 0 ≤ K) (t : ℝ) :
    Integrable (fun l => |X.jacobian t l - 1|) ∧
      ∫ l, |X.jacobian t l - 1| ≤ K * (diskArea 10).toReal * P.waste := by
  have hb : ContDiff ℝ 1 (d.velocity P.gridCompletion (K * τ)) :=
    (d.contDiff_velocity _ P.gridCompletion_disjoint _).of_le (by simp)
  have hbound := hX.jacobian_budget t
  rw [P.volume_gridCompletion_uncovered] at hbound
  have hfin : ENNReal.ofReal K * (diskArea 10 * ENNReal.ofReal P.waste) ≠ ⊤ :=
    ENNReal.mul_ne_top ENNReal.ofReal_ne_top (ENNReal.mul_ne_top (diskArea_ne_top _)
      ENNReal.ofReal_ne_top)
  have hn : 0 ≤ᵐ[volume] fun l => |X.jacobian t l - 1| := .of_forall fun _ => abs_nonneg _
  have hi : Integrable (fun l => |X.jacobian t l - 1|) :=
    ⟨(((X.continuous_jacobian hb).comp (continuous_const.prodMk continuous_id)).sub
      continuous_const).abs.aestronglyMeasurable,
      (hasFiniteIntegral_iff_ofReal hn).mpr (hbound.trans_lt hfin.lt_top)⟩
  rw [← ofReal_integral_eq_lintegral_ofReal hi hn] at hbound
  refine ⟨hi, ?_⟩
  have hE := P.waste_nonneg (by positivity) (by positivity)
  simpa only [ENNReal.toReal_ofReal (integral_nonneg_of_ae hn), ENNReal.toReal_mul,
    ENNReal.toReal_ofReal hK, ENNReal.toReal_ofReal hE, mul_assoc] using
      ENNReal.toReal_mono hfin hbound

include H hd in
/-- The incoming trajectories are stationary and have Jacobian one throughout the exterior
half-plane below the initial section. -/
theorem exterior_section {s : ℝ} (hs : s ≤ t₀) :
    (∀ l, F.position s l = l) ∧ (∀ l, F.jacobian s l = 1) := by
  have hv (t : ℝ) (ht : t ≤ t₀) (x : ℝ) : d.velocity tile (K * τ) (x, t) = 0 := by
    have h := abs_averagedSlope_le tile hd (d.physical (x, t))
    rw [H.exterior_inclination t ht x, mul_zero, abs_nonpos_iff] at h
    simp [TransportDirection.velocity, transportSlope, h]
  have hpos (l : ℝ) : F.position s l = l := by
    have h := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := s) (b := t₀)
      (f := fun u => F.position u l) (f' := fun _ => 0) (fun u hu => by
        rw [Set.uIcc_of_le hs] at hu
        simpa only [hv u hu.2] using F.velocity u l) (intervalIntegrable_const)
    have he : 0 = l - F.position s l := by
      simpa only [intervalIntegral.integral_zero, F.initial] using h
    exact (sub_eq_zero.mp he.symm).symm
  refine ⟨hpos, fun l => ?_⟩
  have hb : ContDiff ℝ 1 (d.velocity tile (K * τ)) :=
    (d.contDiff_velocity tile hd _).of_le (by simp)
  have he : F.position s = id := funext hpos
  simpa only [he, deriv_id] using (F.hasDerivAt_position hb s l).deriv.symm

include H hd in
/-- Every section also controls the image of the cost-exceptional labels. -/
theorem exceptional_section (hτ : 0 < τ) (t : ℝ) :
    let M := diskArea 10 * volume (⋃ i, (tile i).closedTile)ᶜ
    volume (F.position t '' (F.lowCostLabels (d.wasteDensity tile) τ)ᶜ) ≤
      M / ENNReal.ofReal τ + ENNReal.ofReal K * M := by
  have hb : ContDiff ℝ 1 (d.velocity tile (K * τ)) :=
    (d.contDiff_velocity tile hd _).of_le (by simp)
  have hw := d.measurable_wasteDensity tile
  have hB := F.volume_compl_lowCostLabels_le hb hw hτ
  rw [d.lintegral_wasteDensity] at hB
  exact (section_image_le_measure_add_jacobian_error (F.measurableSet_lowCostLabels hb hw τ).compl
    (fun l _ => (F.hasDerivAt_position hb t l).hasDerivWithinAt)).trans
      (add_le_add hB (H.jacobian_budget t))

include H hd in
/-- Factor-four occupation on the retained labels, for any nonnegative measurable density. -/
theorem occupation (y : ℝ) {v : Point → ℝ≥0∞} (hv : Measurable v) :
    ∫⁻ x in F.position y '' F.lowCostLabels (d.wasteDensity tile) τ,
        ∫⁻ s in Iic y, v (d.physical (F.position s (F.label (x, y)), s)) ≤
      4 * ∫⁻ s in Iic y, ∫⁻ x, v (d.physical (x, s)) := by
  have hb : ContDiff ℝ 1 (d.velocity tile (K * τ)) :=
    (d.contDiff_velocity tile hd _).of_le (by simp)
  exact F.occupation hb (F.measurableSet_lowCostLabels hb (d.measurable_wasteDensity tile) τ)
    H.jacobian_bounds y (w := v ∘ d.physical) (hv.comp d.physical.continuous.measurable)

end CostControlledFlow
end SquarePacking
