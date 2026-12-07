module

public import SquarePacking.Geometry.OrientationEnergy
public import SquarePacking.Transport.PackingPhase
public import SquarePacking.Transport.PredictedLift
import Mathlib.MeasureTheory.Integral.Prod

/-! # Energy-weighted packing phase prediction

The small-angle density is bounded by its cutoff times the maximum
inclination on the current section. This permits both the exceptional
width and the integrated gap occupation to be charged with one power of
the cutoff. We work in physical coordinates and keep the normalization by
the square of the waste explicit.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

theorem weighted_sections_le {G : Set Point} (hG : MeasurableSet G)
    {ρ e : Point → ℝ≥0∞} {β : ℝ → ℝ≥0∞} {B : ℝ≥0∞}
    (hρ : Measurable ρ) (he : Measurable e) (hβ : Measurable β)
    (hrow : ∀ p, ρ p ≤ β p.2)
    (hsec : ∀ y, ∫⁻ x in (fun x => (x, y)) ⁻¹' G, e (x, y) ≤ B) :
    ∫⁻ p in G, ρ p * e p ≤ (∫⁻ y, β y) * B := by
  rw [← lintegral_indicator hG, Measure.volume_eq_prod,
    lintegral_prod_symm (G.indicator fun p => ρ p * e p) ((hρ.mul he).indicator hG).aemeasurable,
    ← lintegral_mul_const _ hβ]
  apply lintegral_mono fun y => ?_
  let S := (fun x => (x, y)) ⁻¹' G
  have hS : MeasurableSet S := hG.preimage (measurable_id.prodMk measurable_const)
  calc
    _ = ∫⁻ x in S, ρ (x, y) * e (x, y) := by
      rw [← lintegral_indicator hS]
      exact lintegral_congr fun x => by by_cases h : (x, y) ∈ G <;> simp [S, indicator, h]
    _ ≤ ∫⁻ x in S, β y * e (x, y) := lintegral_mono fun x => mul_le_mul_left (hrow (x, y)) _
    _ = _ := lintegral_const_mul _ (f := fun x => e (x, y)) (he.comp
      (measurable_id.prodMk measurable_const))
    _ ≤ _ := mul_le_mul_right (hsec y) _

theorem Packing.measurable_smallAngleDensity {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (t : ℝ) : Measurable (P.smallAngleDensity t) :=
  Finset.measurable_sum _ fun i _ =>
    measurable_const.indicator (P.tile i).isOpen_openTile.measurableSet

theorem Packing.smallAngleDensity_nonneg {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (t : ℝ) (p : Point) : 0 ≤ P.smallAngleDensity t p :=
  Finset.sum_nonneg fun _ _ => indicator_nonneg (fun _ _ => by dsimp only; split <;> positivity) _

theorem Packing.smallAngleDensity_le_line_of_completion {ι κ : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (extTile : κ → UnitSquare) {t : ℝ} (ht : 0 ≤ t)
    (axis : Point → ℝ) (p : Point) :
    P.smallAngleDensity t p ≤ t * lineInclination (Sum.elim P.tile extTile) axis (axis p) := by
  unfold smallAngleDensity
  by_cases h : ∃ i, p ∈ (P.tile i).openTile
  · obtain ⟨i, hi⟩ := h
    rw [P.weightDensity_of_mem _ hi]
    split
    · rename_i ht'
      rw [sq]
      exact mul_le_mul ht' (inclination_le_lineInclination (Sum.elim P.tile extTile) axis
        (i := Sum.inl i) ((P.tile i).openTile_subset_closedTile hi))
        (P.tile i).inclination_nonneg ht
    · exact mul_nonneg ht (lineInclination_nonneg ..)
  · rw [P.weightDensity_of_outside _ (not_exists.mp h)]
    exact mul_nonneg ht (lineInclination_nonneg ..)

theorem Packing.smallAngleDensity_le_line {ι : Type*} [Fintype ι] {a b : ℕ}
    (P : Packing ι a b) {t : ℝ} (ht : 0 ≤ t) (axis : Point → ℝ) (p : Point) :
    P.smallAngleDensity t p ≤ t * lineInclination P.gridCompletion axis (axis p) :=
  P.smallAngleDensity_le_line_of_completion _ ht axis p

theorem TransportDirection.lintegral_physical (d : TransportDirection) (v : Point → ℝ≥0∞) :
    ∫⁻ z, v (d.physical z) = ∫⁻ p, v p := by
  cases d with
  | vertical => rfl
  | horizontal => exact lintegral_prod_swap v

theorem TransverseFlow.preimage_labels_section {v : Point → ℝ} {s : ℝ}
    (F : TransverseFlow v s) (S : Set ℝ) (y : ℝ) :
    (fun x => (x, y)) ⁻¹' (F.label ⁻¹' S) = F.position y '' S := by
  ext x
  constructor
  · exact fun hx => ⟨F.label (x, y), hx, F.position_label (x, y)⟩
  · rintro ⟨l, hl, rfl⟩
    change F.label (F.position y l, y) ∈ S
    rwa [F.label_position]

/-- Integrate a pointwise prediction on any measurable subset of the surviving
labels. The gap occupation costs at most four times the total uncovered area. -/
theorem CostControlledFlow.weighted_prediction_on_labels {ι : Type*} {d : TransportDirection}
    {tile : ι → UnitSquare} (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    {K τ s : ℝ} {F : TransverseFlow (d.velocity tile (K * τ)) s}
    (H : CostControlledFlow d tile K τ F)
    {S : Set ℝ} (hS : MeasurableSet S) (hsub : S ⊆ F.survivingLabels d tile τ)
    {ρ e : Point → ℝ≥0∞} {Y : ℝ → ℝ≥0∞} (mρ : Measurable ρ) (me : Measurable e)
    (mY : Measurable Y) (row : ∀ p, ρ p ≤ Y p.2) {err : ℝ≥0∞}
    (pointwise : ∀ l ∈ S, ∀ y, e (F.position y l, y) ≤ err + ENNReal.ofReal (4 * Real.pi) *
      ∫⁻ t in Iic y, gapIndicator tile (d.physical (F.sectionPath l t))) :
    (∫⁻ p in F.label ⁻¹' S, ρ p * e p) ≤ (∫⁻ p, ρ p) * err +
      (∫⁻ y, Y y) * (ENNReal.ofReal (4 * Real.pi) * (4 * ∫⁻ p, gapIndicator tile p)) := by
  let G := F.label ⁻¹' S
  let : Countable ι := countable_tiles tile hd
  have cv : ContDiff ℝ 1 (d.velocity tile (K * τ)) :=
    (d.contDiff_velocity tile hd _).of_le (by simp)
  have cl : Continuous F.label := continuous_iff_continuousAt.mpr
    fun p => (F.hasFDerivAt_label cv p).continuousAt
  have mG : MeasurableSet G := hS.preimage cl.measurable
  have sec (y : ℝ) : ∫⁻ x in (fun x => (x, y)) ⁻¹' G, (e (x, y) - err) ≤
      ENNReal.ofReal (4 * Real.pi) * (4 * ∫⁻ p, gapIndicator tile p) := by
    let J (x : ℝ) := ∫⁻ t in Iic y,
      gapIndicator tile (d.physical (F.sectionPath (F.label (x, y)) t))
    have occ : (∫⁻ x in F.position y '' S, J x) ≤ 4 * ∫⁻ p, gapIndicator tile p :=
      (lintegral_mono_set (image_mono hsub)).trans ((H.occupation_surviving hd y
        (measurable_gapIndicator tile)).trans (mul_le_mul_right
          (d.lintegral_sections_le _ (measurable_gapIndicator tile) y) _))
    have ms : MeasurableSet ((fun x => (x, y)) ⁻¹' G) :=
      mG.preimage (measurable_id.prodMk measurable_const)
    rw [show (fun x => (x, y)) ⁻¹' G = _ from F.preimage_labels_section S y] at ms ⊢
    apply (setLIntegral_mono' ms (g := fun x => ENNReal.ofReal (4 * Real.pi) * J x) ?_).trans
    · rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
      exact mul_le_mul_right occ _
    · rintro x ⟨l, hl, rfl⟩
      apply tsub_le_iff_left.mpr
      simpa only [J, F.label_position] using pointwise l hl y
  have res := weighted_sections_le mG mρ (me.sub measurable_const) mY row sec
  calc
    _ ≤ ∫⁻ p in G, ρ p * err + ρ p * (e p - err) := lintegral_mono fun p => by
      rw [← mul_add]; exact mul_le_mul_right (le_add_tsub ..) _
    _ ≤ _ := by
      rw [lintegral_add_left (f := fun p => ρ p * err) (mρ.mul measurable_const),
        lintegral_mul_const _ mρ]
      exact add_le_add (mul_le_mul_left (setLIntegral_le_lintegral ..) _) res

private theorem TransverseFlow.predictedLift_eq_Iic {v : Point → ℝ} {t₀ : ℝ}
    (F : TransverseFlow v t₀) (g : Point → ℝ) (hz : ∀ p : Point, p.2 ≤ t₀ → g p = 0)
    (y l : ℝ) : F.predictedLift g (F.position y l, y) = ∫ s in Iic y, g (F.sectionPath l s) := by
  simp only [predictedLift, rateIntegral, F.label_position]
  have hzero (s : ℝ) (hs : s ≤ t₀) : g (F.sectionPath l s) = 0 := hz _ hs
  change (∫ s in t₀..y, g (F.sectionPath l s)) = _
  rcases le_total t₀ y with h | h
  · rw [intervalIntegral.integral_of_le h, ← integral_indicator measurableSet_Ioc,
      ← integral_indicator measurableSet_Iic]
    apply integral_congr_ae
    filter_upwards with s
    by_cases hs : s ≤ t₀ <;> simp [indicator, hzero, hs, mem_Ioc, mem_Iic, not_le.mp]
  · rw [intervalIntegral.integral_of_ge h]
    rw [setIntegral_congr_fun measurableSet_Ioc (fun s (hs : s ∈ Ioc y t₀) => hzero s hs.2),
      setIntegral_congr_fun measurableSet_Iic (fun s (hs : s ∈ Iic y) => hzero s (hs.trans h))]
    simp

/-- The incoming time lies in the exterior grid with vanishing inclination throughout
the preceding half-plane. -/
def TransportDirection.ExteriorSection {ι : Type*} (d : TransportDirection)
    (tile : ι → UnitSquare) (t₀ : ℝ) : Prop :=
  t₀ < -10 ∧ ∀ y ≤ t₀, ∀ x, averagedInclination tile (d.physical (x, y)) = 0

universe u

/-- In either direction the exceptional energy is at most $C(t/τ)E²$ and the
weighted prediction error on the remaining set is at most $C(τ²+t)E²$. With
$t=T/E$ and $τ=R/E$ these are the normalized estimates of §4. -/
theorem exists_weighted_packing_prediction :
    ∃ C K δ : ℝ, 0 < C ∧ 0 < K ∧ 0 < δ ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℕ}
      (P : Packing ι a b) (d : TransportDirection) {τ t : ℝ}, 0 < τ → τ ≤ δ → 0 ≤ t →
      ∃ (t₀ : ℝ) (F : TransverseFlow (d.velocity P.gridCompletion (K * τ)) t₀),
        let tile := P.gridCompletion
        let G := F.label ⁻¹' F.survivingLabels d tile τ
        let ρ := fun p => ENNReal.ofReal (P.smallAngleDensity t (d.physical p))
        let Z := fun p => gridPhase (F.predictedLift (d.secantRate tile (K * τ)) p)
        d.ExteriorSection tile t₀ ∧ MeasurableSet G ∧
        (∫⁻ p in Gᶜ, ρ p) ≤ ENNReal.ofReal (C * (t / τ) * P.waste ^ 2) ∧
        (∫⁻ p in G, ρ p * ‖d.phase tile p - Z p‖ₑ) ≤
          ENNReal.ofReal (C * (τ ^ 2 + t) * P.waste ^ 2) := by
  obtain ⟨K, δ, B, hK, hδ, hB, hv, ha, hflow⟩ := exists_edgeAvoiding_packingFlow.{u}
  obtain ⟨A, hA, hphase⟩ := exists_packing_phase_control.{u}
  obtain ⟨L, hL, hlines⟩ := exists_lineInclination_budget.{u}
  obtain ⟨N, hN, hcoarse⟩ := exists_packing_angularEnergy_bound.{u}
  let C := 1 + L * B.toReal + N * A * K + L * (16 * Real.pi)
  have hC : 0 < C := by dsimp [C]; positivity
  refine ⟨C, K, δ, hC, hK, hδ, ?_⟩
  intro ι _ a b P d τ t hτ hτδ ht
  let E := P.waste
  let tile := P.gridCompletion
  let axis (p : Point) := (d.physical.symm p).2
  let β := lineInclination tile axis
  let ρ (p : Point) := ENNReal.ofReal (P.smallAngleDensity t (d.physical p))
  have hd := P.gridCompletion_disjoint
  have hE : 0 ≤ E := P.waste_nonneg (by positivity) (by positivity)
  have hw := P.volume_gridCompletion_uncovered
  have hf := hw ▸ ENNReal.ofReal_ne_top (r := E)
  obtain ⟨hx, hy, hb⟩ := hlines _ tile hd _ (isCompact_Icc.prod isCompact_Icc)
    P.gridCompletion_tilted hf
  change _ ≤ L * (volume (⋃ i, (P.gridCompletion i).closedTile)ᶜ).toReal at hb
  rw [hw, ENNReal.toReal_ofReal hE] at hb
  have hβ : Integrable β ∧ (∫ s, β s) ≤ L * E := by
    cases d with
    | vertical => exact ⟨hy, (le_add_of_nonneg_left (integral_nonneg fun _ =>
        lineInclination_nonneg ..)).trans hb⟩
    | horizontal => exact ⟨hx, (le_add_of_nonneg_right (integral_nonneg fun _ =>
        lineInclination_nonneg ..)).trans hb⟩
  have hmβ := (measurable_lineInclination tile hd (ha := continuous_snd.comp
    d.physical.symm.continuous) : Measurable β)
  let Y (s : ℝ) := ENNReal.ofReal (t * β s)
  have hmY : Measurable Y := (measurable_const.mul hmβ).ennreal_ofReal
  have hY : (∫⁻ s, Y s) ≤ ENNReal.ofReal (t * L * E) := by
    rw [← ofReal_integral_eq_lintegral_ofReal (hβ.1.const_mul t)
      (ae_of_all _ (fun s => mul_nonneg ht (lineInclination_nonneg tile axis s))),
      integral_const_mul]
    exact ENNReal.ofReal_le_ofReal (by rw [mul_assoc]; exact mul_le_mul_of_nonneg_left hβ.2 ht)
  have hmρ : Measurable ρ := ((P.measurable_smallAngleDensity t).comp
    d.physical.continuous.measurable).ennreal_ofReal
  have hrow (p : Point) : ρ p ≤ Y p.2 := ENNReal.ofReal_le_ofReal (by
    simpa only [axis, d.physical.symm_apply_apply] using P.smallAngleDensity_le_line ht axis
      (d.physical p))
  have hmass : (∫⁻ p, ρ p) ≤ ENNReal.ofReal (N * E ^ 2) := by
    have hi : Integrable (P.smallAngleDensity t) := P.integrable_weightDensity _
    rw [show (∫⁻ p, ρ p) = _ from d.lintegral_physical (fun p => ENNReal.ofReal
      (P.smallAngleDensity t p)), ← ofReal_integral_eq_lintegral_ofReal hi
      (ae_of_all _ (P.smallAngleDensity_nonneg t)), P.integral_smallAngleDensity]
    exact ENNReal.ofReal_le_ofReal ((P.smallAngleEnergy_le _).trans (hcoarse _ P))
  obtain ⟨t₀, F, H, _, hbad⟩ := hflow _ a b P d τ hτ hτδ
  refine ⟨t₀, F, ?_⟩
  let G := F.label ⁻¹' F.survivingLabels d tile τ
  let rate := d.secantRate tile (K * τ)
  let Z (p : Point) := gridPhase (F.predictedLift rate p)
  let err := ENNReal.ofReal (A * K * τ ^ 2)
  let e (p : Point) := ‖d.phase tile p - Z p‖ₑ
  let Gs (y : ℝ) := F.position y '' F.survivingLabels d tile τ
  have hvel : ContDiff ℝ 1 (d.velocity tile (K * τ)) :=
    (d.contDiff_velocity tile hd _).of_le (by simp)
  have cl : Continuous F.label := continuous_iff_continuousAt.mpr
    fun p => (F.hasFDerivAt_label hvel p).continuousAt
  have hG := (F.measurableSet_survivingLabels hvel d tile τ).preimage cl.measurable
  have hsec (y : ℝ) : (fun x => (x, y)) ⁻¹' G = Gs y := F.preimage_labels_section _ y
  have hKτ := mul_le_mul_of_nonneg_left hτδ hK.le
  have hcut : K * τ ≤ slopeCutoffAngle := (hKτ.trans ha).trans
    (by unfold slopeCutoffAngle; linarith [Real.pi_pos])
  have hrate : ContDiff ℝ 1 rate := by
    apply ContDiff.div_const
    apply ContDiff.neg
    exact ((contDiff_transportSecant tile hd (mul_pos hK hτ) (by linarith [Real.two_le_pi])).comp
      d.physical.toContinuousLinearEquiv.contDiff).of_le (by simp)
  have hmZ : Measurable Z := continuous_gridPhase.measurable.comp
    (continuous_iff_continuousAt.mpr fun p =>
      (F.hasFDerivAt_predictedLift hvel hrate p).continuousAt).measurable
  have hme : Measurable e := ((d.measurable_phase tile hd).sub hmZ).eNorm
  have hbadSec (y : ℝ) : volume ((fun x => (x, y)) ⁻¹' Gᶜ) ≤ ENNReal.ofReal (B.toReal * E / τ) := by
    rw [preimage_compl, hsec, ENNReal.ofReal_div_of_pos hτ,
      ENNReal.ofReal_mul ENNReal.toReal_nonneg,
      ENNReal.ofReal_toReal hB]
    simpa only [Gs, ← image_compl_eq (F.bijective y)] using hbad y
  have hbadMass := weighted_sections_le hG.compl hmρ (measurable_const (a := (1 : ℝ≥0∞))) hmY
    hrow (fun y => by simpa using hbadSec y)
  have hgapMass : (∫⁻ p, gapIndicator tile p) = ENNReal.ofReal E := by
    rw [gapIndicator, lintegral_indicator
      (MeasurableSet.iUnion fun i => (tile i).isClosed_closedTile.measurableSet).compl]
    simpa [tile] using hw
  have hpt (l : ℝ) (hl : l ∈ F.survivingLabels d tile τ) (y : ℝ) :
      e (F.position y l, y) ≤ err + ENNReal.ofReal (4 * Real.pi) *
        ∫⁻ s in Iic y, gapIndicator tile (d.physical (F.sectionPath l s)) := by
    have hz (p : Point) (hp : p.2 ≤ t₀) : rate p = 0 := by
      obtain ⟨x, s⟩ := p
      have h : averagedInclination tile (d.physical (x, s)) = 0 := H.exterior_inclination s hp x
      simp [rate, TransportDirection.secantRate, transportSecant, h]
    have hp := (hphase P H hK hτ (by linarith) hcut hl y).2
    change ‖d.phase tile (F.position y l, y) - gridPhase (F.predictedLift rate _)‖ₑ ≤ _
    rw [F.predictedLift_eq_Iic rate hz]
    exact hp
  have hint := H.weighted_prediction_on_labels hd (F.measurableSet_survivingLabels hvel d tile τ)
    (Subset.rfl) hmρ hme hmY hrow hpt
  rw [hgapMass, ← ENNReal.ofReal_ofNat (n := 4),
    ← ENNReal.ofReal_mul (by norm_num : (0 : ℝ) ≤ 4),
    ← ENNReal.ofReal_mul (show 0 ≤ 4 * Real.pi by positivity),
    show (4 * Real.pi) * (4 * E) = 16 * Real.pi * E by ring] at hint
  have hrest : 0 ≤ L * B.toReal := mul_nonneg hL.le ENNReal.toReal_nonneg
  have hen : 0 ≤ N * A * K := by positivity
  have hcost : 0 ≤ L * (16 * Real.pi) := by positivity
  have hc₁ : L * B.toReal ≤ C := by dsimp [C]; linarith
  have hc₂ : N * A * K ≤ C := by dsimp [C]; linarith
  have hc₃ : L * (16 * Real.pi) ≤ C := by dsimp [C]; linarith
  refine ⟨⟨H.exterior_time, H.exterior_inclination⟩, hG, ?_, ?_⟩
  · simpa only [mul_one] using hbadMass.trans ((mul_le_mul_left hY _).trans (by
      rw [← ENNReal.ofReal_mul (by positivity : 0 ≤ t * L * E)]
      apply ENNReal.ofReal_le_ofReal
      calc
        _ = (L * B.toReal) * (t / τ) * E ^ 2 := by ring
        _ ≤ C * (t / τ) * E ^ 2 := by gcongr))
  · change (∫⁻ p in G, ρ p * e p) ≤ _
    calc
      _ ≤ (∫⁻ p, ρ p) * err + (∫⁻ y, Y y) * ENNReal.ofReal (16 * Real.pi * E) := hint
      _ ≤ ENNReal.ofReal (N * E ^ 2) * err +
          ENNReal.ofReal (t * L * E) * ENNReal.ofReal (16 * Real.pi * E) :=
        add_le_add (mul_le_mul_left hmass _) (mul_le_mul_left hY _)
      _ ≤ _ := by
        dsimp only [err]
        rw [← ENNReal.ofReal_mul (by positivity : 0 ≤ N * E ^ 2), ← ENNReal.ofReal_mul
          (by positivity : 0 ≤ t * L * E), ← ENNReal.ofReal_add (by positivity) (by positivity)]
        apply ENNReal.ofReal_le_ofReal
        calc
          _ = ((N * A * K) * τ ^ 2 + (L * (16 * Real.pi)) * t) * E ^ 2 := by ring
          _ ≤ (C * τ ^ 2 + C * t) * E ^ 2 := by gcongr
          _ = _ := by ring

end SquarePacking
