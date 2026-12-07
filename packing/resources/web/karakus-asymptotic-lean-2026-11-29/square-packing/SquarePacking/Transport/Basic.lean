module

public import SquarePacking.Geometry.LocalWaste
public import Mathlib.MeasureTheory.Function.JacobianOneDim
import Mathlib.Analysis.Calculus.Deriv.Comp
import Mathlib.Analysis.Calculus.Deriv.Prod
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.GCongr
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Transport across unit squares

These estimates take the differential of the inverse flow label and the bounds
on the transverse Jacobian as hypotheses. They apply on measurable subsets
of surviving labels and edge parameters, including noninjective edge traces.
-/

@[expose] public section
noncomputable section

open MeasureTheory Set
open scoped ENNReal

namespace SquarePacking

/-- Phase drift at a point of a vertical trajectory with slope `X' = -f`. -/
theorem UnitSquare.hasDerivAt_verticalLift (q : UnitSquare) {X : ℝ → ℝ} {f y : ℝ}
    (hX : HasDerivAt X (-f) y) :
    HasDerivAt (fun s => q.verticalLift (X s, s))
      (1 - Real.cos q.angle - f * Real.sin q.angle) y := by
  have hv := (((hX.sub_const q.center.1).neg.mul_const (Real.sin q.angle)).add
    (((hasDerivAt_id y).sub_const q.center.2).mul_const (Real.cos q.angle)))
  convert (hasDerivAt_id y).sub (hv.add_const (1 / 2)) using 1
  · funext s
    rfl
  · simp
    ring

/-- With slope error at most `w`, the phase drift per unit height is at most
`θ² + |θ| w`. In particular exact slope matching costs only quadratic tilt. -/
theorem vertical_drift_le {θ f w : ℝ} (hc : 1 / 2 ≤ Real.cos θ)
    (hw : |f - Real.tan θ| ≤ w) :
    |1 - Real.cos θ - f * Real.sin θ| ≤ θ ^ 2 + |θ| * w := by
  have hpos : 0 < Real.cos θ := lt_of_lt_of_le (by norm_num : (0 : ℝ) < 1 / 2) hc
  have hsplit : 1 - Real.cos θ - f * Real.sin θ =
      (Real.cos θ - 1) / Real.cos θ - (f - Real.tan θ) * Real.sin θ := by
    rw [Real.tan_eq_sin_div_cos]
    field_simp
    nlinarith [Real.sin_sq_add_cos_sq θ]
  have hsec : |(Real.cos θ - 1) / Real.cos θ| ≤ θ ^ 2 := by
    rw [abs_div, abs_of_nonpos (sub_nonpos.mpr (Real.cos_le_one _)), abs_of_pos hpos,
      div_le_iff₀ hpos]
    nlinarith [Real.one_sub_sq_div_two_le_cos (x := θ),
      mul_nonneg (sq_nonneg θ) (sub_nonneg.mpr hc)]
  rw [hsplit, mul_comm |θ| w]
  apply (abs_sub _ _).trans
  rw [abs_mul]
  exact add_le_add hsec (mul_le_mul hw Real.abs_sin_le_abs (abs_nonneg _) ((abs_nonneg _).trans hw))

theorem UnitSquare.hasDerivAt_verticalLine (q : UnitSquare) (u t : ℝ) :
    HasDerivAt (q.verticalLine u) (-Real.sin q.angle, Real.cos q.angle) t := by
  have hx := (hasDerivAt_const t (q.center.1 + u * Real.cos q.angle)).sub
    ((hasDerivAt_id t).mul_const (Real.sin q.angle))
  have hy := (hasDerivAt_const t (q.center.2 + u * Real.sin q.angle)).add
    ((hasDerivAt_id t).mul_const (Real.cos q.angle))
  unfold verticalLine
  simpa using HasDerivAt.prodMk hx hy

/-- The inverse vertical label has partial derivatives `1/J` and `f/J`. -/
def inverseLabelDifferential (f J : ℝ) : Point →L[ℝ] ℝ :=
  J⁻¹ • (ContinuousLinearMap.fst ℝ ℝ ℝ + f • ContinuousLinearMap.snd ℝ ℝ ℝ)

/-- The length of the set of labels touching a measurable portion of a lateral
edge is at most twice the integrated slope error there. This uses the image
inequality in the area formula, so folds and tangencies are allowed. -/
theorem lateralEdge_label_measure_le (q : UnitSquare) (u : ℝ)
    {S : Set ℝ} (hS : MeasurableSet S) (label f J w : Point → ℝ)
    (hcos : Real.cos q.angle ≠ 0)
    (hd : ∀ t ∈ S, let p := q.verticalLine u t
      HasFDerivAt label (inverseLabelDifferential (f p) (J p)) p)
    (hJ : ∀ t ∈ S, 1 / 2 ≤ J (q.verticalLine u t))
    (hw : ∀ t ∈ S, |f (q.verticalLine u t) - Real.tan q.angle| ≤ w (q.verticalLine u t)) :
    volume ((label ∘ q.verticalLine u) '' S) ≤
      ∫⁻ t in S, ENNReal.ofReal (2 * w (q.verticalLine u t)) := by
  let d (t : ℝ) := (inverseLabelDifferential (f (q.verticalLine u t)) (J (q.verticalLine u t)))
    (-Real.sin q.angle, Real.cos q.angle)
  have hder t (ht : t ∈ S) : HasDerivAt (label ∘ q.verticalLine u) (d t) t :=
    HasFDerivAt.comp_hasDerivAt t (hd t ht) (q.hasDerivAt_verticalLine u t)
  calc
    _ ≤ ∫⁻ t in S, ENNReal.ofReal |d t| := by
      simpa only [ContinuousLinearMap.det_toSpanSingleton] using
        (addHaar_image_le_lintegral_abs_det_fderiv volume hS
          (fun t ht => (hder t ht).hasDerivWithinAt.hasFDerivWithinAt))
    _ ≤ _ := by
      apply setLIntegral_mono' hS
      intro t ht
      apply ENNReal.ofReal_le_ofReal
      let p := q.verticalLine u t
      have hJpos : 0 < J p := lt_of_lt_of_le (by norm_num : (0 : ℝ) < 1 / 2) (hJ t ht)
      have hnum : -Real.sin q.angle + f p * Real.cos q.angle =
          (f p - Real.tan q.angle) * Real.cos q.angle := by
        rw [Real.tan_eq_sin_div_cos]; field_simp; ring
      change |(J p)⁻¹ * (-Real.sin q.angle + f p * Real.cos q.angle)| ≤ 2 * w p
      rw [hnum, abs_mul, abs_of_pos (inv_pos.mpr hJpos), abs_mul]
      have hInv : (J p)⁻¹ ≤ 2 := by
        rw [inv_eq_one_div, div_le_iff₀ hJpos]
        linarith [hJ t ht]
      calc
        _ ≤ (J p)⁻¹ * (|f p - Real.tan q.angle| * 1) := by
          gcongr; exact Real.abs_cos_le_one _
        _ ≤ 2 * w p := by
          rw [mul_one]
          exact mul_le_mul hInv (hw t ht) (abs_nonneg _) (by norm_num)

/-- Summed flux for one selected lateral edge per tile, or any parallel unit
slice. A pointwise slope error bounded by `C` times local waste charges at
most `2 C` times the tile-supremum budget, even on partial edges. -/
theorem tsum_lateralEdge_label_measure_le {ι : Type*} (tile : ι → UnitSquare)
    (hpack : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    (U : Set Point) (r : ℝ) {C : ℝ} (hC : 0 ≤ C) (label f J : Point → ℝ)
    (u : ι → ℝ) (hu : ∀ i, u i ∈ Icc (-(1 / 2 : ℝ)) (1 / 2))
    (S : ι → Set ℝ) (hS : ∀ i, MeasurableSet (S i))
    (hparam : ∀ i, S i ⊆ Icc (-(1 / 2 : ℝ)) (1 / 2))
    (hcos : ∀ i, (S i).Nonempty → Real.cos (tile i).angle ≠ 0)
    (hd : ∀ i t, t ∈ S i → let p := (tile i).verticalLine (u i) t
      HasFDerivAt label (inverseLabelDifferential (f p) (J p)) p)
    (hJ : ∀ i t, t ∈ S i → 1 / 2 ≤ J ((tile i).verticalLine (u i) t))
    (hw : ∀ i t, t ∈ S i → let p := (tile i).verticalLine (u i) t
      |f p - Real.tan (tile i).angle| ≤ C * (localWaste U r p).toReal) :
    ∑' i, volume ((label ∘ (tile i).verticalLine (u i)) '' S i) ≤
      ENNReal.ofReal (2 * C) * (diskArea (r + 1 + 1) * volume U) := by
  let M (i : ι) := ⨆ p ∈ (tile i).closedTile, localWaste U r p
  have hedge (i : ι) : volume ((label ∘ (tile i).verticalLine (u i)) '' S i) ≤
      ENNReal.ofReal (2 * C) * M i := by
    rcases (S i).eq_empty_or_nonempty with hempty | hne
    · simp [hempty]
    apply (lateralEdge_label_measure_le (tile i) (u i) (hS i) label f J
      (fun p => C * (localWaste U r p).toReal) (hcos i hne) (hd i) (hJ i) (hw i)).trans
    calc
      _ ≤ ∫⁻ _ in S i, ENNReal.ofReal (2 * C) * M i := by
        apply setLIntegral_mono' (hS i)
        intro t ht
        rw [← mul_assoc, ENNReal.ofReal_mul (by positivity), ENNReal.ofReal_toReal
          (localWaste_ne_top _ _ _)]
        apply mul_le_mul_right
        have hp : (tile i).verticalLine (u i) t ∈ (tile i).closedTile := by
          rw [UnitSquare.closedTile, mem_preimage, UnitSquare.coord_verticalLine]
          exact ⟨hu i, hparam i ht⟩
        exact le_iSup₂_of_le _ hp le_rfl
      _ ≤ _ := by
        have hvol := measure_mono (μ := volume) (hparam i)
        norm_num [Real.volume_Icc] at hvol
        simpa using mul_le_mul_right hvol (ENNReal.ofReal (2 * C) * M i)
  calc
    _ ≤ ∑' i, ENNReal.ofReal (2 * C) * M i := tsum_le_tsum hedge
    _ = _ := ENNReal.tsum_mul_left
    _ ≤ _ := mul_le_mul_right (tsum_tile_sup_localWaste_le tile hpack U r) _

/-- Change variables on one section where the Jacobian is at least one half. -/
private theorem pullback_lintegral_le_two {G : Set ℝ} (hG : MeasurableSet G)
    {X J : ℝ → ℝ} (hinj : InjOn X G)
    (hd : ∀ l ∈ G, HasDerivWithinAt X (J l) G l) (hJ : ∀ l ∈ G, 1 / 2 ≤ J l)
    (F : ℝ → ℝ≥0∞) :
    ∫⁻ l in G, F (X l) ≤ 2 * ∫⁻ x, F x := by
  calc
    _ ≤ ∫⁻ l in G, 2 * (ENNReal.ofReal |J l| * F (X l)) := by
      apply setLIntegral_mono' hG
      intro l hl
      rw [← mul_assoc, abs_of_nonneg (le_trans (by norm_num) (hJ l hl))]
      have hlow : 1 ≤ (2 : ℝ≥0∞) * ENNReal.ofReal (J l) := by
        rw [← ENNReal.ofReal_ofNat (n := 2), ← ENNReal.ofReal_mul (by norm_num)]
        exact_mod_cast ENNReal.ofReal_le_ofReal
          (show (1 : ℝ) ≤ 2 * J l by linarith [hJ l hl])
      calc
        _ = 1 * F (X l) := (one_mul _).symm
        _ ≤ _ := by gcongr
    _ = 2 * ∫⁻ x in X '' G, F x := by
      rw [lintegral_const_mul' _ _ (by norm_num),
        lintegral_image_eq_lintegral_abs_deriv_mul hG hd hinj]
    _ ≤ _ := by gcongr; exact Measure.restrict_le_self

/-- If every discarded label has already paid cost `τ` during its active
times, the total measure of those labels costs at most twice the space-time
integral of the density. Jacobian control is used only before stopping. -/
theorem stopped_labels_cost_le {active : Set (ℝ × ℝ)} (ha : MeasurableSet active)
    {B : Set ℝ} (hB : MeasurableSet B) (τ : ℝ≥0∞)
    (X J : ℝ → ℝ → ℝ) (hX : Measurable (Function.uncurry X))
    (hinj : ∀ s, InjOn (X s) ((fun l => (s, l)) ⁻¹' active))
    (hd : ∀ s l, (s, l) ∈ active →
      HasDerivWithinAt (X s) (J s l) ((fun z => (s, z)) ⁻¹' active) l)
    (hJ : ∀ s l, (s, l) ∈ active → 1 / 2 ≤ J s l)
    (w : ℝ × ℝ → ℝ≥0∞) (hw : Measurable w)
    (hcost : ∀ l ∈ B, τ ≤ ∫⁻ s,
      active.indicator (fun z => w (z.1, X z.1 z.2)) (s, l)) :
    τ * volume B ≤ 2 * ∫⁻ s, ∫⁻ x, w (s, x) := by
  classical
  let W := active.indicator (fun z => w (z.1, X z.1 z.2))
  have hm : Measurable W := (hw.comp (measurable_fst.prodMk hX)).indicator ha
  calc
    _ = ∫⁻ _l in B, τ := by simp
    _ ≤ ∫⁻ l in B, ∫⁻ s, W (s, l) := setLIntegral_mono' hB hcost
    _ ≤ ∫⁻ l, ∫⁻ s, W (s, l) := setLIntegral_le_lintegral _ _
    _ = ∫⁻ s, ∫⁻ l, W (s, l) := lintegral_lintegral_swap (hm.comp measurable_swap).aemeasurable
    _ ≤ ∫⁻ s, 2 * ∫⁻ x, w (s, x) := by
      apply lintegral_mono
      intro s
      let G := (fun l => (s, l)) ⁻¹' active
      have hG : MeasurableSet G := ha.preimage (measurable_const.prodMk measurable_id)
      have hsection : (fun l => W (s, l)) = G.indicator (fun l => w (s, X s l)) := by
        funext l
        by_cases hl : (s, l) ∈ active <;> simp [W, G, Set.indicator, hl]
      change (∫⁻ l, W (s, l)) ≤ 2 * ∫⁻ x, w (s, x)
      rw [hsection, lintegral_indicator hG]
      exact pullback_lintegral_le_two hG (hinj s) (hd s) (hJ s) (fun x => w (s, x))
    _ = _ := lintegral_const_mul' _ _ (by norm_num)

/-- A budget on the global Jacobian error controls the image of a bad set on
later sections, even after the pointwise Jacobian bound stops holding. -/
theorem section_image_le_measure_add_jacobian_error {B : Set ℝ} (hB : MeasurableSet B)
    {X J : ℝ → ℝ} (hd : ∀ l ∈ B, HasDerivWithinAt X (J l) B l) :
    volume (X '' B) ≤ volume B + ∫⁻ l, ENNReal.ofReal |J l - 1| := by
  calc
    _ ≤ ∫⁻ l in B, ENNReal.ofReal |J l| := by
      simpa only [ContinuousLinearMap.det_toSpanSingleton] using
        (addHaar_image_le_lintegral_abs_det_fderiv volume hB
          (fun l hl => (hd l hl).hasFDerivWithinAt))
    _ ≤ ∫⁻ l in B, 1 + ENNReal.ofReal |J l - 1| := by
      apply lintegral_mono
      intro l
      have h : |J l| ≤ 1 + |J l - 1| := by simpa using abs_add_le (1 : ℝ) (J l - 1)
      simpa [ENNReal.ofReal_add zero_le_one (abs_nonneg _)] using ENNReal.ofReal_le_ofReal h
    _ = volume B + ∫⁻ l in B, ENNReal.ofReal |J l - 1| := by
      rw [lintegral_add_left measurable_const]; simp
    _ ≤ _ := by gcongr; exact Measure.restrict_le_self

/-- Occupation up to height `y`, in time-space coordinates `(s, x)`.
The Jacobian bounds on good labels are needed at both the final and the
intermediate sections. The cost may be any nonnegative measurable function. -/
theorem occupation_le_four {G : Set ℝ} (hG : MeasurableSet G)
    (X J : ℝ → ℝ → ℝ) (hX : Measurable (Function.uncurry X))
    (hinj : ∀ s, InjOn (X s) G)
    (hd : ∀ s l, l ∈ G → HasDerivWithinAt (X s) (J s l) G l)
    (hJ : ∀ s l, l ∈ G → 1 / 2 ≤ J s l ∧ J s l ≤ 2)
    (y : ℝ) (label : ℝ → ℝ) (hlabel : ∀ l ∈ G, label (X y l) = l)
    (F : ℝ × ℝ → ℝ≥0∞) (hF : Measurable F) :
    ∫⁻ x in X y '' G, ∫⁻ s in Iic y, F (s, X s (label x)) ≤
      4 * ∫⁻ s in Iic y, ∫⁻ x, F (s, x) := by
  have hp s l (hl : l ∈ G) : 0 ≤ J s l := le_trans (by norm_num) (hJ s l hl).1
  have htwo : (2 : ℝ≥0∞) ≠ ∞ := by norm_num
  rw [lintegral_image_eq_lintegral_abs_deriv_mul hG (hd y) (hinj y)]
  calc
    _ ≤ ∫⁻ l in G, 2 * ∫⁻ s in Iic y, F (s, X s l) := by
      apply setLIntegral_mono' hG
      intro l hl
      rw [hlabel l hl, abs_of_nonneg (hp y l hl)]
      gcongr
      exact_mod_cast ENNReal.ofReal_le_ofReal (hJ y l hl).2
    _ = 2 * ∫⁻ s in Iic y, ∫⁻ l in G, F (s, X s l) := by
      rw [lintegral_const_mul' _ _ htwo, lintegral_lintegral_swap]
      exact (hF.comp (measurable_snd.prodMk (hX.comp measurable_swap))).aemeasurable
    _ ≤ 2 * ∫⁻ s in Iic y, 2 * ∫⁻ x, F (s, x) := by
      gcongr with s
      exact pullback_lintegral_le_two hG (hinj s) (hd s) (fun l hl => (hJ s l hl).1)
        (fun x => F (s, x))
    _ = _ := by rw [lintegral_const_mul' _ _ htwo, ← mul_assoc]; norm_num

end SquarePacking
