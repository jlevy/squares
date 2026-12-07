module

public import SquarePacking.Transport.PhaseIntegral

/-! # The two stopped-flow phase estimates

The drift from the incoming phase is charged to gaps and squared inclinations.
Subtracting the secant prediction removes the squared-inclination charge. In
both estimates the remaining local-waste error integrates to a multiple of
$Kτ^2$ on each surviving trajectory.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

/-- Unit density on the uncovered part of the plane. -/
def gapIndicator {ι : Type*} (tile : ι → UnitSquare) : Point → ℝ≥0∞ :=
  (⋃ i, (tile i).closedTile)ᶜ.indicator (fun _ => 1)

/-- Density whose integral charges uncovered area and energy below the angular cutoff. -/
def phaseDriftDensity {ι : Type*} (tile : ι → UnitSquare) (r : ℝ) (p : Point) : ℝ≥0∞ :=
  gapIndicator tile p + ENNReal.ofReal (tileField tile (fun i =>
    if (tile i).inclination ≤ r then (tile i).inclination ^ 2 else 0) p)

theorem measurable_gapIndicator {ι : Type*} [Countable ι] (tile : ι → UnitSquare) :
    Measurable (gapIndicator tile) := measurable_const.indicator
  (MeasurableSet.iUnion fun i => (tile i).isClosed_closedTile.measurableSet).compl

theorem measurable_phaseDriftDensity {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) (r : ℝ) :
    Measurable (phaseDriftDensity tile r) := by
  let : Countable ι := countable_tiles tile hd
  exact (measurable_gapIndicator tile).add (measurable_tileField tile hd _).ennreal_ofReal

private theorem half_le_cos {x : ℝ} (hx : |x| ≤ slopeCutoffAngle) : 1 / 2 ≤ Real.cos x := by
  rw [← Real.cos_pi_div_three, ← Real.cos_abs x]
  apply Real.cos_le_cos_of_nonneg_of_le_pi (abs_nonneg _) (by linarith [Real.pi_pos])
  unfold slopeCutoffAngle at hx
  linarith [Real.pi_pos]

private theorem secant_difference {x y r : ℝ} (hx : |x| ≤ r) (hy : |y| ≤ r)
    (hr : r ≤ slopeCutoffAngle) :
    |(Real.cos x)⁻¹ - (Real.cos y)⁻¹| ≤ 4 * r * |x - y| := by
  have hx' := half_le_cos (hx.trans hr)
  have hy' := half_le_cos (hy.trans hr)
  have hd : (1 / 2 : ℝ) * (1 / 2) ≤ Real.cos x * Real.cos y :=
    mul_le_mul hx' hy' (by norm_num) (by linarith)
  have hr₀ := (abs_nonneg x).trans hx
  have hcos : |Real.cos x - Real.cos y| ≤ r * |x - y| := by
    have hsum : |(x + y) / 2| ≤ r := by
      rw [abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 2), div_le_iff₀ (by norm_num : (0 : ℝ) < 2)]
      linarith [abs_add_le x y]
    rw [Real.cos_sub_cos, abs_mul, abs_mul, show |-(2 : ℝ)| = 2 by norm_num]
    calc
      _ ≤ 2 * r * |(x - y) / 2| :=
        mul_le_mul (mul_le_mul_of_nonneg_left (Real.abs_sin_le_abs.trans hsum) (by norm_num))
          Real.abs_sin_le_abs (abs_nonneg _) (by positivity)
      _ = _ := by rw [abs_div]; norm_num; ring
  rw [inv_sub_inv (by linarith) (by linarith), abs_div, abs_sub_comm (Real.cos y),
    abs_of_pos (by linarith : 0 < Real.cos x * Real.cos y), div_le_iff₀ (by linarith)]
  have hm := mul_le_mul_of_nonneg_left hd (show 0 ≤ 4 * r * |x - y| by positivity)
  exact hcos.trans (by linarith only [hm])

private theorem prediction_rate_le {θ f g r w S G : ℝ} (hθ : |θ| ≤ r) (hg : |g| ≤ r)
    (hr : r ≤ slopeCutoffAngle) (hw : 0 ≤ w) (hS : 0 ≤ S)
    (hf : |f - Real.tan θ| ≤ S * w) (happrox : |g - abs θ| ≤ G * w) :
    |1 - Real.cos θ - f * Real.sin θ + ((Real.cos g)⁻¹ - 1)| ≤ (S + 4 * G) * r * w := by
  have hc := half_le_cos (hθ.trans hr)
  have he : 1 - Real.cos θ - f * Real.sin θ =
      1 - (Real.cos θ)⁻¹ - (f - Real.tan θ) * Real.sin θ := by
    rw [Real.tan_eq_sin_div_cos]
    field_simp [show Real.cos θ ≠ 0 by linarith]
    nlinarith [Real.sin_sq_add_cos_sq θ]
  have hs := secant_difference hg (by simpa using hθ : |abs θ| ≤ r) hr
  rw [Real.cos_abs] at hs
  rw [he, show 1 - (Real.cos θ)⁻¹ - (f - Real.tan θ) * Real.sin θ + ((Real.cos g)⁻¹ - 1) =
    ((Real.cos g)⁻¹ - (Real.cos θ)⁻¹) - (f - Real.tan θ) * Real.sin θ by ring]
  apply (abs_sub _ _).trans
  rw [abs_mul]
  have hr₀ := (abs_nonneg θ).trans hθ
  calc
    _ ≤ 4 * r * (G * w) + (S * w) * r := add_le_add
      (hs.trans (mul_le_mul_of_nonneg_left happrox (by positivity)))
      (mul_le_mul hf (Real.abs_sin_le_abs.trans hθ) (abs_nonneg _) (mul_nonneg hS hw))
    _ = _ := by ring

namespace CostControlledFlow

variable {ι : Type*} {tile : ι → UnitSquare} {d : TransportDirection} {K τ t₀ : ℝ}
  {F : TransverseFlow (d.velocity tile (K * τ)) t₀} (H : CostControlledFlow d tile K τ F)
  (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)

include H hd in
private theorem phase_increment_of_cost {l L : ℝ} (hl : l ∈ F.survivingLabels d tile τ)
    (hK : 0 < K) (hτ : 0 < τ) (hv : 2 * (K * τ) ≤ 1 / 2)
    (hcut : K * τ ≤ slopeCutoffAngle) (hL : 0 ≤ L) {v : ℝ → ℝ} (hpred : Continuous v)
    {D : ℝ → ℝ≥0∞}
    (hgap : ∀ s, (∀ i, d.physical (F.sectionPath l s) ∉ (tile i).closedTile) →
      ENNReal.ofReal |1 - v s| ≤ D s)
    (htile : ∀ s i, d.physical (F.sectionPath l s) ∈ (tile i).openTile →
      let θ := (d.sectionTile (tile i)).angle
      let p := F.sectionPath l s
      ENNReal.ofReal |1 - Real.cos θ - (-(d.velocity tile (K * τ) p)) * Real.sin θ - v s| ≤
        ENNReal.ofReal (L * (K * τ)) * d.wasteDensity tile p + D s)
    {a c : ℝ} (hac : a ≤ c) :
    ‖d.phase tile (F.sectionPath l c) -
      d.phase tile (F.sectionPath l a) * gridPhase (∫ t in a..c, v t)‖ₑ ≤
      min (ENNReal.ofReal (4 * Real.pi * L * K * τ ^ 2))
        (ENNReal.ofReal (4 * Real.pi * L * K * τ) *
          ∫⁻ s in Ioc a c, d.wasteDensity tile (F.sectionPath l s)) +
        ENNReal.ofReal (2 * Real.pi) * ∫⁻ t in Ioc a c, D t := by
  let w (s : ℝ) := d.wasteDensity tile (F.sectionPath l s)
  have h := F.phase_increment_le hd hl
    (fun p => (d.norm_velocity_le tile (mul_pos hK hτ) p).trans hv)
    (fun s i hi => ((H.along_trajectory s l hl.1).2.2.2 i ((tile i).openTile_subset_closedTile
      (by rwa [d.openTile_sectionTile] at hi))).trans hcut) hpred
    (W := fun s => ENNReal.ofReal (L * (K * τ)) * w s + D s)
    (fun s hs => (hgap s fun i hi => hs i (by rwa [d.closedTile_sectionTile])).trans
      le_add_self)
    (fun s i hi => htile s i (by rwa [d.openTile_sectionTile] at hi)) hac
  have hw : Measurable w :=
    (d.measurable_wasteDensity tile).comp (F.continuous_sectionPath l).measurable
  have hcost : ∫⁻ s in Ioc a c, w s ≤ 2 * ENNReal.ofReal τ :=
    (setLIntegral_le_lintegral _ _).trans ((F.trajectory_cost_le_two _ fun s =>
      (H.jacobian_bounds s l hl.1).1).trans (mul_le_mul_right (le_of_lt hl.1) 2))
  have hm : Measurable (fun s => ENNReal.ofReal (L * (K * τ)) * w s) := measurable_const.mul hw
  rw [lintegral_add_left hm D, lintegral_const_mul' _ _ ENNReal.ofReal_ne_top,
    mul_add] at h
  apply h.trans
  refine add_le_add ?_ le_rfl
  apply le_min
  · calc
      _ ≤ ENNReal.ofReal (2 * Real.pi) * (ENNReal.ofReal (L * (K * τ)) *
          (2 * ENNReal.ofReal τ)) := by gcongr
      _ = _ := by
        rw [show 4 * Real.pi * L * K * τ ^ 2 = 2 * Real.pi * (L * (K * τ) * (2 * τ)) by ring,
          ENNReal.ofReal_mul (by positivity : 0 ≤ 2 * Real.pi),
          ENNReal.ofReal_mul (by positivity : 0 ≤ L * (K * τ)),
          ENNReal.ofReal_mul (by norm_num : 0 ≤ (2 : ℝ))]
        norm_num
  · rw [← mul_assoc, ← ENNReal.ofReal_mul (by positivity : 0 ≤ 2 * Real.pi)]
    have hreal : 2 * Real.pi * (L * (K * τ)) ≤ 4 * Real.pi * L * K * τ := by
      nlinarith only [mul_nonneg (mul_nonneg (mul_nonneg Real.pi_pos.le hL) hK.le) hτ.le]
    exact mul_le_mul_left (ENNReal.ofReal_le_ofReal hreal) _

end CostControlledFlow

/-- The predicted derivative of the real phase lift in section coordinates. -/
def TransportDirection.secantRate {ι : Type*} (d : TransportDirection) (tile : ι → UnitSquare)
    (r : ℝ) (p : Point) : ℝ := -(transportSecant tile r (d.physical p)) / 2

universe u

/-- Both physical phase estimates on finite segments, in either direction. The minimum
retains the actual local-waste integral needed when integrating drift over a real boundary. -/
theorem exists_trajectory_phase_control :
    ∃ A > (0 : ℝ), ∀ {ι : Type u} {tile : ι → UnitSquare}
      {d : TransportDirection} {K τ t₀ : ℝ} {F : TransverseFlow (d.velocity tile (K * τ)) t₀},
      CostControlledFlow d tile K τ F →
      (Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile) →
      0 < K → 0 < τ → 2 * (K * τ) ≤ 1 / 2 → K * τ ≤ slopeCutoffAngle →
      ∀ {l}, l ∈ F.survivingLabels d tile τ → ∀ {a c : ℝ}, a ≤ c →
      let path := F.sectionPath l
      let err := min (ENNReal.ofReal (A * K * τ ^ 2))
        (ENNReal.ofReal (A * K * τ) * ∫⁻ s in Ioc a c, d.wasteDensity tile (path s))
      (‖d.phase tile (path c) - d.phase tile (path a)‖ₑ ≤ err +
        ENNReal.ofReal (2 * Real.pi) *
          ∫⁻ s in Ioc a c, phaseDriftDensity tile (K * τ) (d.physical (path s))) ∧
      (‖d.phase tile (path c) - d.phase tile (path a) *
        gridPhase (∫ s in a..c, d.secantRate tile (K * τ) (path s))‖ₑ ≤ err +
        ENNReal.ofReal (4 * Real.pi) *
          ∫⁻ s in Ioc a c, gapIndicator tile (d.physical (path s))) := by
  obtain ⟨S, hS, hslope⟩ := exists_averagedSlope_tan_bound.{u}
  obtain ⟨_, G, _, hG, hang⟩ := exists_averagedInclination_bounds.{u}
  let L := S + 4 * G
  have hL : 0 < L := by dsimp [L]; positivity
  refine ⟨4 * Real.pi * L, by positivity, ?_⟩
  intro ι tile d K τ t₀ F H hd hK hτ hv hcut l hl a c hac path err
  let r := K * τ
  let p (s : ℝ) := d.physical (path s)
  let w (s : ℝ) := d.wasteDensity tile (path s)
  have hr : 0 < r := mul_pos hK hτ
  have wf (s : ℝ) : w s ≠ ⊤ := localWaste_ne_top _ _ _
  have atTile (s : ℝ) (i : ι) (hi : p s ∈ (tile i).openTile) :
      (tile i).inclination ≤ r ∧
      |-(d.velocity tile r (path s)) - Real.tan (d.sectionTile (tile i)).angle| ≤
        S * (w s).toReal := by
    have hc := (tile i).openTile_subset_closedTile hi
    have hat := H.along_trajectory s l hl.1
    have hθ := hat.2.2.2 i hc
    refine ⟨hθ, ?_⟩
    have hcap : transportSlope tile r (p s) = averagedSlope tile (p s) := hat.2.1
    rw [d.abs_velocity_tan_error]
    change |transportSlope tile r (p s) - _| ≤ _
    rw [hcap]
    exact hslope ι tile hd i _ hc (hθ.trans hcut)
  have hgap (s : ℝ) (hu : ∀ i, p s ∉ (tile i).closedTile) : gapIndicator tile (p s) = 1 :=
    indicator_of_mem (show p s ∈ (⋃ i, (tile i).closedTile)ᶜ from
      fun h => (mem_iUnion.mp h).elim fun i hi => hu i hi) _
  have hmul (s : ℝ) : ENNReal.ofReal (L * r * (w s).toReal) = ENNReal.ofReal (L * r) * w s := by
    rw [ENNReal.ofReal_mul (mul_nonneg hL.le hr.le), ENNReal.ofReal_toReal (wf s)]
  constructor
  · have h := H.phase_increment_of_cost hd hl hK hτ hv hcut hL.le (v := fun _ => 0)
      continuous_const (D := fun s => phaseDriftDensity tile r (p s)) (fun s hs => by
        simp only [sub_zero, abs_one, ENNReal.ofReal_one, phaseDriftDensity, hgap s hs]
        exact le_self_add) (fun s i hi => ?_) hac
    · simpa only [intervalIntegral.integral_zero, gridPhase_zero, mul_one] using h
    · obtain ⟨hθ, hsl⟩ := atTile s i hi
      let θ := (d.sectionTile (tile i)).angle
      have he : |θ| = (tile i).inclination := d.abs_sectionTile_angle _
      have hder := vertical_drift_le (half_le_cos ((he.trans_le hθ).trans hcut)) hsl
      have hdiff : |1 - Real.cos θ - (-(d.velocity tile r (path s))) * Real.sin θ| ≤
          L * r * (w s).toReal + (tile i).inclination ^ 2 := by
        have hS' : S ≤ L := by dsimp [L]; linarith
        rw [← he, sq_abs]
        calc
          _ ≤ θ ^ 2 + |θ| * (S * (w s).toReal) := hder
          _ ≤ θ ^ 2 + r * (L * (w s).toReal) := add_le_add le_rfl
            (mul_le_mul (he.trans_le hθ) (mul_le_mul_of_nonneg_right hS' ENNReal.toReal_nonneg)
              (mul_nonneg hS.le ENNReal.toReal_nonneg) hr.le)
          _ = _ := by ring
      have hzero : gapIndicator tile (p s) = 0 := by
        apply indicator_of_notMem
        exact fun h => h (mem_iUnion.mpr ⟨i, (tile i).openTile_subset_closedTile hi⟩)
      change ENNReal.ofReal |1 - Real.cos θ - _ * Real.sin θ - 0| ≤
        ENNReal.ofReal (L * r) * w s + phaseDriftDensity tile r (p s)
      rw [sub_zero, phaseDriftDensity, hzero, zero_add, tileField_of_mem tile hd _ hi]
      simpa only [hθ, ↓reduceIte, ENNReal.ofReal_add
        (mul_nonneg (mul_nonneg hL.le hr.le) ENNReal.toReal_nonneg) (sq_nonneg _), hmul] using
          ENNReal.ofReal_le_ofReal hdiff
  · let v (s : ℝ) := d.secantRate tile r (path s)
    have hsec : 2 * r < Real.pi / 2 := by
      change r ≤ Real.pi / 16 at hcut
      linarith [Real.pi_pos]
    have hvcont : Continuous v := ((contDiff_transportSecant tile hd hr hsec).continuous.comp
      (d.physical.continuous.comp (F.continuous_sectionPath l))).neg.div_const 2
    have he (s : ℝ) : v s = 1 - (Real.cos (averagedInclination tile (p s)))⁻¹ := by
      change -(transportSecant tile r (p s)) / 2 = _
      have hcap : transportSecant tile r (p s) = 2 * ((Real.cos (averagedInclination tile (p s)))⁻¹
          - 1) := (H.along_trajectory s l hl.1).2.2.1
      rw [hcap]
      ring
    have h := H.phase_increment_of_cost hd hl hK hτ hv hcut hL.le hvcont
      (D := fun s => 2 * gapIndicator tile (p s)) (fun s hs => by
        have hc : 1 / 2 ≤ Real.cos (averagedInclination tile (p s)) :=
          half_le_cos (((H.along_trajectory s l hl.1).1).trans hcut)
        have hi : (Real.cos (averagedInclination tile (p s)))⁻¹ ≤ 2 := by
          rw [inv_le_comm₀ (by linarith) (by norm_num)]
          simpa only [one_div] using hc
        rw [he, sub_sub_cancel, abs_of_pos (inv_pos.mpr (by linarith)), hgap s hs, mul_one]
        simpa using ENNReal.ofReal_le_ofReal hi) (fun s i hi => ?_) hac
    · rw [lintegral_const_mul' _ _ (by norm_num : (2 : ℝ≥0∞) ≠ ⊤), ← mul_assoc] at h
      have hπ : ENNReal.ofReal (2 * Real.pi) * 2 = ENNReal.ofReal (4 * Real.pi) := by
        simp [ENNReal.ofReal_mul]; ring
      rwa [hπ] at h
    · obtain ⟨hθ, hsl⟩ := atTile s i hi
      let θ := (d.sectionTile (tile i)).angle
      have hθ' : |θ| = (tile i).inclination := d.abs_sectionTile_angle _
      have happrox := (hang ι tile hd i _ ((tile i).openTile_subset_closedTile hi)).2
      rw [← hθ'] at happrox
      have hder := prediction_rate_le (hθ'.trans_le hθ) (H.along_trajectory s l hl.1).1 hcut
        (ENNReal.toReal_nonneg (a := w s)) hS.le hsl happrox
      apply le_trans _ le_self_add
      rw [← hmul]
      apply ENNReal.ofReal_le_ofReal
      change |1 - Real.cos θ - (-(d.velocity tile r (path s))) * Real.sin θ - v s| ≤ _
      rw [he, show ∀ x y : ℝ, x - (1 - y) = x + (y - 1) from fun x y => by ring]
      exact hder

end SquarePacking
