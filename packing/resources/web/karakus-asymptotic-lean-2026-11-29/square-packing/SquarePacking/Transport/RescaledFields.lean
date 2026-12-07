module

public import SquarePacking.Transport.WeightedPrediction
public import SquarePacking.Geometry.PlaneCompletion
import Mathlib.MeasureTheory.Measure.Haar.NormedSpace
import Mathlib.Analysis.Real.Pi.Bounds

/-! # The macroscopic fields of §4

The dilation by the square of the waste gives different scaling laws for
area and total variation. The estimates below keep the secant cap and its
derivative explicit, including on the transition region of the saturation.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory

namespace SquarePacking

local instance : Measure.IsAddHaarMeasure (volume : Measure Point) :=
  Measure.prod.instIsAddHaarMeasure (volume : Measure ℝ) (volume : Measure ℝ)

def rescaleField (c L : ℝ) (g : Point → ℝ) (p : Point) : ℝ := c * g (L • p)

theorem integral_rescaleField (c : ℝ) {L : ℝ} (hL : 0 < L) (g : Point → ℝ) :
    ∫ p, rescaleField c L g p = c / L ^ 2 * ∫ p, g p := by
  have hdim : Module.finrank ℝ Point = 2 := by simp [Point, Module.finrank_prod]
  unfold rescaleField
  rw [integral_const_mul, Measure.integral_comp_smul_of_nonneg volume g L
    (hR := hL.le), hdim, smul_eq_mul, div_eq_mul_inv, mul_assoc]

theorem physicalGradient_of_smul {g h : Point → ℝ} {p q : Point} {a : ℝ}
    (he : fderiv ℝ h p = a • fderiv ℝ g q) : physicalGradient h p = a • physicalGradient g q := by
  unfold physicalGradient
  rw [he, ← map_smul]
  rfl

theorem physicalGradient_rescaleField (c L : ℝ) {g : Point → ℝ} (hg : Differentiable ℝ g)
    (p : Point) :
    physicalGradient (rescaleField c L g) p = (c * L) • physicalGradient g (L • p) := by
  apply physicalGradient_of_smul
  change fderiv ℝ (fun y : Point => c * g (L • y)) p = _
  have hh := (((hg (L • p)).hasFDerivAt).comp p ((hasFDerivAt_id p).const_smul L)).const_mul c
  simpa only [ContinuousLinearMap.comp_smulₛₗ, RingHom.id_apply, ContinuousLinearMap.comp_id,
    smul_smul, rescaleField, Function.comp_apply] using hh.fderiv

theorem integral_gradient_rescaleField {c L : ℝ} (hc : 0 ≤ c) (hL : 0 < L)
    {g : Point → ℝ} (hg : Differentiable ℝ g) :
    (∫ p, ‖physicalGradient (rescaleField c L g) p‖) = c / L * ∫ p, ‖physicalGradient g p‖ := by
  simp_rw [physicalGradient_rescaleField c L hg, norm_smul,
    Real.norm_of_nonneg (mul_nonneg hc hL.le)]
  rw [← show rescaleField (c * L) L (fun p => ‖physicalGradient g p‖) =
    (fun p => c * L * ‖physicalGradient g (L • p)‖) from rfl, integral_rescaleField _ hL]
  field_simp

private theorem half_le_cos_of_abs_le_one {s : ℝ} (hs : |s| ≤ 1) : 1 / 2 ≤ Real.cos s := by
  have hh : s ^ 2 ≤ 1 := by simpa using pow_le_one₀ (abs_nonneg s) hs (n := 2)
  linarith [Real.one_sub_sq_div_two_le_cos (x := s)]

private theorem secant_excess_le_sq {s : ℝ} (hs : |s| ≤ 1) :
    2 * ((Real.cos s)⁻¹ - 1) ≤ 2 * s ^ 2 := by
  have hc := half_le_cos_of_abs_le_one hs
  have hcp : 0 < Real.cos s := by linarith
  rw [← one_div, div_sub_one hcp.ne', mul_div_assoc', div_le_iff₀ hcp]
  nlinarith [Real.one_sub_sq_div_two_le_cos (x := s), mul_le_mul_of_nonneg_right hc (sq_nonneg s)]

/-- The three bounds for the capped secant use respectively the angular energy,
the cap alone, and a single factor of the inclination field. -/
theorem transportSecant_bounds {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    {r : ℝ} (hr : 0 < r) (hsmall : 2 * r ≤ 1) (p : Point) :
    let g := averagedInclination tile p
    let h := transportSecant tile r p
    0 ≤ h ∧ h ≤ 2 * g ^ 2 ∧ h ≤ 8 * r ^ 2 ∧ h ≤ 4 * r * g := by
  let g := averagedInclination tile p
  let s := smoothSaturation r g
  have hg : 0 ≤ g := by linarith [abs_averagedSlope_le tile hd p, abs_nonneg (averagedSlope tile p)]
  have hs : |s| ≤ 2 * r := abs_smoothSaturation_le hr g
  have hs' : |s| ≤ g := (abs_smoothSaturation_le_self r g).trans_eq (abs_of_nonneg hg)
  have hsq : transportSecant tile r p ≤ 2 * |s| ^ 2 := by
    change 2 * ((Real.cos s)⁻¹ - 1) ≤ 2 * |s| ^ 2
    rw [sq_abs]
    exact secant_excess_le_sq (hs.trans hsmall)
  refine ⟨transportSecant_nonneg tile hr (by linarith [Real.pi_gt_three]) p,
    hsq.trans ?_, hsq.trans ?_, hsq.trans ?_⟩
  · gcongr
  · nlinarith [pow_le_pow_left₀ (abs_nonneg s) hs 2]
  · nlinarith [mul_le_mul hs hs' (abs_nonneg s) (by positivity : 0 ≤ 2 * r)]

theorem norm_gradient_transportSlope_le {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) (r : ℝ) (p : Point) :
    ‖physicalGradient (transportSlope tile r) p‖ ≤ ‖physicalGradient (averagedSlope tile) p‖ := by
  rw [transportSlope, physicalGradient_of_smul (fderiv_smoothSaturation_comp
    ((contDiff_averagedSlope tile hd).differentiable (by simp) p) r),
    norm_smul, Real.norm_of_nonneg saturationBump.nonneg]
  exact mul_le_of_le_one_left (norm_nonneg _) saturationBump.le_one

theorem norm_gradient_transportSecant_le {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    {r : ℝ} (hr : 0 < r) (hsmall : 2 * r ≤ 1) (p : Point) :
    ‖physicalGradient (transportSecant tile r) p‖ ≤
      16 * r * ‖physicalGradient (averagedInclination tile) p‖ := by
  let g := averagedInclination tile
  let s := smoothSaturation r (g p)
  have hs : |s| ≤ 2 * r := abs_smoothSaturation_le hr _
  have hc := half_le_cos_of_abs_le_one (hs.trans hsmall)
  have hcp : Real.cos s ≠ 0 := by linarith
  let a := 2 * (Real.sin s / Real.cos s ^ 2) * saturationBump (g p / r)
  have houter : HasDerivAt (fun x => 2 * ((Real.cos x)⁻¹ - 1))
      (2 * (Real.sin s / Real.cos s ^ 2)) s := by
    simpa only [Pi.inv_apply, sub_zero, neg_neg] using
      ((((Real.hasDerivAt_cos s).inv hcp).sub_const 1).const_mul 2)
  have hder := (houter.comp (g p) (hasDerivAt_smoothSaturation r (g p))).comp_hasFDerivAt p
    (((contDiff_averagedInclination tile hd).differentiable (by simp) p).hasFDerivAt)
  have hf : fderiv ℝ (transportSecant tile r) p = a • fderiv ℝ g p := hder.fderiv
  have hden : 1 / 4 ≤ Real.cos s ^ 2 := by nlinarith [sq_nonneg (Real.cos s - 1/2)]
  have hdiv : |Real.sin s| / Real.cos s ^ 2 ≤ 8 * r := by
    rw [div_le_iff₀ (sq_pos_of_ne_zero hcp)]
    nlinarith [Real.abs_sin_le_abs (x := s), mul_le_mul_of_nonneg_right hden hr.le]
  have ha : |a| ≤ 16 * r := by
    simp only [a, abs_mul, abs_div, abs_of_nonneg saturationBump.nonneg,
      abs_of_nonneg (sq_nonneg (Real.cos s)), abs_of_pos (by norm_num : (0 : ℝ) < 2)]
    apply (mul_le_of_le_one_right (by positivity) saturationBump.le_one).trans
    linarith
  rw [physicalGradient_of_smul hf, norm_smul, Real.norm_eq_abs]
  exact mul_le_mul_of_nonneg_right ha (norm_nonneg _)

def Packing.normalizedDensity {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (T : ℝ) : Point → ℝ :=
  rescaleField (P.waste ^ 2) (P.waste ^ 2) (P.smallAngleDensity (T / P.waste))

theorem Packing.integral_normalizedDensity {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (hE : 0 < P.waste) (T : ℝ) :
    ∫ p, P.normalizedDensity T p = P.smallAngleEnergy (T / P.waste) / P.waste ^ 2 := by
  rw [normalizedDensity, integral_rescaleField _ (sq_pos_of_pos hE), P.integral_smallAngleDensity]
  field_simp

theorem Packing.normalizedDensity_bounds {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (hE : 0 < P.waste) (T : ℝ) (p : Point) :
    0 ≤ P.normalizedDensity T p ∧ P.normalizedDensity T p ≤ T ^ 2 := by
  refine ⟨mul_nonneg (sq_nonneg _) (P.smallAngleDensity_nonneg ..), ?_⟩
  exact (mul_le_mul_of_nonneg_left (P.smallAngleDensity_le ..) (sq_nonneg P.waste)).trans_eq
    (by field_simp)

/-- Maximum magnitude of a field on a transverse section. -/
def TransportDirection.sectionSup (d : TransportDirection) (g : Point → ℝ) (y : ℝ) : ℝ :=
  ⨆ x : ℝ, |g (d.physical (x, y))|

theorem TransportDirection.sectionSup_budget (d : TransportDirection) {g : Point → ℝ}
    (hg : ContDiff ℝ 1 g) (hc : HasCompactSupport g)
    (hi : Integrable (fun p => ‖physicalGradient g p‖)) :
    Integrable (d.sectionSup g) ∧
      ∫ y, d.sectionSup g y ≤ ∫ p, ‖physicalGradient g p‖ := by
  let B (y : ℝ) := ∫ x : ℝ, ‖physicalGradient g (d.physical (x, y))‖
  have hB (x y : ℝ) : |g (d.physical (x, y))| ≤ B y := by
    cases d with
    | vertical => exact (abs_le_coordinate_integrals hg hc (x, y)).2
    | horizontal => exact (abs_le_coordinate_integrals hg hc (y, x)).1
  have hb (y : ℝ) : BddAbove (range fun x : ℝ => |g (d.physical (x, y))|) := by
    exact ⟨B y, forall_mem_range.mpr (fun x => hB x y)⟩
  have hm : Measurable (d.sectionSup g) :=
    (lowerSemicontinuous_ciSup hb (fun x => (hg.continuous.comp (d.physical.continuous.comp
      (continuous_const.prodMk continuous_id))).abs.lowerSemicontinuous)).measurable
  have hle (y : ℝ) : d.sectionSup g y ≤ B y := ciSup_le (fun x => hB x y)
  have hn (y : ℝ) : 0 ≤ d.sectionSup g y := (abs_nonneg _).trans (le_ciSup (hb y) (0 : ℝ))
  have hip : Integrable (fun p => ‖physicalGradient g p‖) (volume.prod volume) := hi
  have hbi : Integrable B ∧ (∫ y, B y) = ∫ p, ‖physicalGradient g p‖ := by
    cases d with
    | vertical => exact ⟨hip.integral_prod_right, (integral_prod_symm _ hip).symm⟩
    | horizontal => exact ⟨hip.integral_prod_left, (integral_prod _ hip).symm⟩
  have hsi := hbi.1.mono' hm.aestronglyMeasurable (ae_of_all _ fun y =>
    (Real.norm_of_nonneg (hn y)).le.trans (hle y))
  exact ⟨hsi, (integral_mono hsi hbi.1 hle).trans_eq hbi.2⟩

theorem contDiff_rescaleField (c L : ℝ) {g : Point → ℝ} (hg : ContDiff ℝ 1 g) :
    ContDiff ℝ 1 (rescaleField c L g) :=
  contDiff_const.mul (hg.comp (contDiff_id.const_smul L))

theorem hasCompactSupport_rescaleField (c : ℝ) {L : ℝ} (hL : 0 < L) {g : Point → ℝ}
    (hg : HasCompactSupport g) : HasCompactSupport (rescaleField c L g) := by
  let e : Point ≃ₜ Point := Homeomorph.smul (Units.mk0 L hL.ne')
  exact (hg.comp_homeomorph e).comp_left (g := fun a : ℝ => c * a) (mul_zero _)

theorem integrable_gradient {g : Point → ℝ} (hg : ContDiff ℝ 1 g)
    (hc : HasCompactSupport g) : Integrable (fun p => ‖physicalGradient g p‖) := by
  apply (continuous_physicalGradient hg).norm.integrable_of_hasCompactSupport
  apply HasCompactSupport.norm
  exact (hc.fderiv ℝ).comp_left (g := fun A : Point →L[ℝ] ℝ =>
    Complex.equivRealProdCLM.symm (A (1, 0), A (0, 1))) (by simp)

/-- Simultaneous budgets for the three macroscopic fields. The two directions of
`projection` give the integrated row and column maxima in the draft. -/
structure RescaledFieldBounds (C E R : ℝ) (G f H : Point → ℝ) : Prop where
  inclination_variation : (∫ p, ‖physicalGradient G p‖) ≤ C
  inclination_energy : (∫ p, G p ^ 2) ≤ C
  velocity_variation : (∫ p, ‖physicalGradient f p‖) ≤ C / E
  projection : ∀ d : TransportDirection,
    Integrable (d.sectionSup G) ∧ (∫ y, d.sectionSup G y) ≤ C ∧
    Integrable (d.sectionSup f) ∧ (∫ y, d.sectionSup f y) ≤ C / E
  velocity_cap : ∀ p, |f p| ≤ 2 * R / E
  secant_mass : (∫ p, H p) ≤ C
  secant_variation : (∫ p, ‖physicalGradient H p‖) ≤ C * R
  secant_cap : ∀ p, 0 ≤ H p ∧ H p ≤ 8 * R ^ 2 ∧ H p ≤ 4 * R * G p

universe u

/-- The normalized density is bounded by one power of the cutoff times either
projection of the macroscopic inclination. -/
theorem exists_density_projection_bound_of_completion :
    ∃ c : ℝ, 0 < c ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℝ} (P : Packing ι a b)
      {κ : Type} (Q : P.PlaneCompletion κ),
      0 < P.waste → ∀ {T : ℝ}, 0 ≤ T →
      let E := P.waste
      let G := rescaleField E (E ^ 2) (averagedInclination Q.tiles)
      ∀ (d : TransportDirection) (p : Point), c * P.normalizedDensity T p ≤
        T * d.sectionSup G (d.physical.symm p).2 := by
  obtain ⟨c, _, hc, _, happ⟩ := exists_averagedInclination_bounds.{u}
  refine ⟨c, hc, ?_⟩
  intro ι _ a b P κ Q hE T hT E G d p
  let L := E ^ 2
  let tile := Q.tiles
  have hd := Q.disjoint
  have kg := (hasCompactSupport_orientationFields tile hd (isCompact_Icc.prod isCompact_Icc)
    Q.tilted).1
  have kG := hasCompactSupport_rescaleField E (sq_pos_of_pos hE) kg
  have cG := contDiff_rescaleField E L ((contDiff_averagedInclination tile hd).of_le (by simp))
  obtain ⟨B, hb⟩ := kG.exists_bound_of_continuous cG.continuous
  have hbdd : BddAbove (range fun x : ℝ => |G (d.physical (x, (d.physical.symm p).2))|) :=
    ⟨B, forall_mem_range.mpr (fun x => hb _)⟩
  have hs : |G p| ≤ d.sectionSup G (d.physical.symm p).2 := by
    unfold TransportDirection.sectionSup
    simpa only [Prod.mk.eta, d.physical.apply_symm_apply] using
      le_ciSup hbdd (d.physical.symm p).1
  have ht : 0 ≤ T * d.sectionSup G (d.physical.symm p).2 :=
    mul_nonneg hT ((abs_nonneg _).trans hs)
  change c * (L * P.weightDensity _ (L • p)) ≤ _
  by_cases hi : ∃ i, L • p ∈ (P.tile i).openTile
  · obtain ⟨i, hi⟩ := hi
    rw [P.weightDensity_of_mem _ hi]
    split
    · rename_i hθ
      have hθE := (le_div_iff₀ hE).mp hθ
      have hg := (happ _ tile hd (Sum.inl i) _ ((P.tile i).openTile_subset_closedTile hi)).1
      change c * (P.tile i).inclination ≤ averagedInclination tile (L • p) at hg
      calc
        _ = ((P.tile i).inclination * E) * (E * (c * (P.tile i).inclination)) := by dsimp [L]; ring
        _ ≤ T * G p := mul_le_mul hθE (mul_le_mul_of_nonneg_left hg hE.le)
          (mul_nonneg hE.le (mul_nonneg hc.le (P.tile i).inclination_nonneg)) hT
        _ ≤ _ := mul_le_mul_of_nonneg_left ((le_abs_self _).trans hs) hT
    · simpa only [mul_zero] using ht
  · simpa only [P.weightDensity_of_outside _ (not_exists.mp hi), mul_zero] using ht

theorem exists_density_projection_bound :
    ∃ c : ℝ, 0 < c ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℕ} (P : Packing ι a b),
      0 < P.waste → ∀ {T : ℝ}, 0 ≤ T →
      let E := P.waste
      let G := rescaleField E (E ^ 2) (averagedInclination P.gridCompletion)
      ∀ (d : TransportDirection) (p : Point), c * P.normalizedDensity T p ≤
        T * d.sectionSup G (d.physical.symm p).2 := by
  obtain ⟨c, hc, h⟩ := exists_density_projection_bound_of_completion.{u}
  exact ⟨c, hc, fun ι _ a b P => h ι P P.integerCompletion⟩

/-- A finite-waste plane completion with all tilted squares in a compact set
satisfies the field estimates for both integer and real containers. -/
theorem exists_rescaledFieldBounds :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) →
      ∀ K : Set Point, IsCompact K → (∀ i, (tile i).inclination ≠ 0 → (tile i).openTile ⊆ K) →
      ∀ E R : ℝ, 0 < E → 0 < R → 2 * (R / E) ≤ 1 →
      volume (⋃ i, (tile i).closedTile)ᶜ = ENNReal.ofReal E →
      RescaledFieldBounds C E R (rescaleField E (E ^ 2) (averagedInclination tile))
        (rescaleField 1 (E ^ 2) (transportSlope tile (R / E)))
        (rescaleField (E ^ 2) (E ^ 2) (transportSecant tile (R / E))) := by
  obtain ⟨A, hA, ha⟩ := exists_integral_orientationGradient_bound.{u}
  obtain ⟨B, hB, hb⟩ := exists_averagedInclination_sq_budget.{u}
  let C := 16 * A + 2 * B
  refine ⟨C, by dsimp [C]; positivity, ?_⟩
  intro ι tile hd K hK htilt E R hE hR hsmall hw
  let r := R / E
  let g := averagedInclination tile
  let v := transportSlope tile r
  let h := transportSecant tile r
  let L := E ^ 2
  let G := rescaleField E L g
  let f := rescaleField 1 L v
  let H := rescaleField L L h
  have hr : 0 < r := div_pos hR hE
  have hL : 0 < L := sq_pos_of_pos hE
  have hfin := hw ▸ ENNReal.ofReal_ne_top (r := E)
  obtain ⟨ig, iv, hcost⟩ := ha ι tile hd hfin
  have hen := hb ι tile hd K hK htilt hfin
  rw [hw, ENNReal.toReal_ofReal hE.le] at hcost hen
  have Ig : (∫ p, ‖physicalGradient g p‖) ≤ A * E :=
    (le_add_of_nonneg_right (integral_nonneg fun _ => norm_nonneg _)).trans hcost
  have Iv : (∫ p, ‖physicalGradient (averagedSlope tile) p‖) ≤ A * E :=
    (le_add_of_nonneg_left (integral_nonneg fun _ => norm_nonneg _)).trans hcost
  have cg : ContDiff ℝ 1 g := (contDiff_averagedInclination tile hd).of_le (by simp)
  have cv : ContDiff ℝ 1 v := (contDiff_transportSlope tile hd _).of_le (by simp)
  have ch : ContDiff ℝ 1 h := (contDiff_transportSecant tile hd hr
    (by dsimp [r]; linarith [Real.pi_gt_three])).of_le (by simp)
  obtain ⟨kg, ks⟩ := hasCompactSupport_orientationFields tile hd hK htilt
  have kv : HasCompactSupport v := ks.comp_left (smoothSaturation_zero r)
  have kh : HasCompactSupport h := kg.comp_left (g := fun x : ℝ =>
    2 * ((Real.cos (smoothSaturation r x))⁻¹ - 1)) (by simp)
  have cG := contDiff_rescaleField E L cg
  have cf := contDiff_rescaleField 1 L cv
  have kG := hasCompactSupport_rescaleField E hL kg
  have kf := hasCompactSupport_rescaleField 1 hL kv
  have hcA : A ≤ C := by dsimp [C]; linarith
  have hcB : 2 * B ≤ C := by dsimp [C]; linarith
  have hcR : 16 * A ≤ C := by dsimp [C]; linarith
  have hG : (∫ p, ‖physicalGradient G p‖) ≤ C := by
    change (∫ p, ‖physicalGradient (rescaleField E L g) p‖) ≤ _
    rw [integral_gradient_rescaleField hE.le hL cg.differentiable_one]
    calc
      _ ≤ E / L * (A * E) := by gcongr
      _ = A := by dsimp [L]; field_simp
      _ ≤ C := hcA
  have hv : (∫ p, ‖physicalGradient f p‖) ≤ C / E := by
    change (∫ p, ‖physicalGradient (rescaleField 1 L v) p‖) ≤ _
    rw [integral_gradient_rescaleField zero_le_one hL cv.differentiable_one]
    have hvle := integral_mono (integrable_gradient cv kv) iv (norm_gradient_transportSlope_le
      tile hd r)
    calc
      _ ≤ 1 / L * (A * E) := by gcongr; exact hvle.trans Iv
      _ = A / E := by dsimp [L]; field_simp
      _ ≤ _ := by gcongr
  have Hcap := transportSecant_bounds tile hd hr hsmall
  refine ⟨hG, ?_, hv, ?_, ?_, ?_, ?_, ?_⟩
  · have hsq : (fun p => G p ^ 2) = rescaleField L L (fun p => g p ^ 2) := by
      funext p; exact mul_pow ..
    rw [hsq, integral_rescaleField _ hL]
    calc
      _ ≤ L / L ^ 2 * (B * E ^ 2) := by gcongr
      _ = B := by dsimp [L]; field_simp
      _ ≤ _ := by linarith
  · intro d
    obtain ⟨h₁, h₂⟩ := d.sectionSup_budget cG kG (integrable_gradient cG kG)
    obtain ⟨h₃, h₄⟩ := d.sectionSup_budget cf kf (integrable_gradient cf kf)
    exact ⟨h₁, h₂.trans hG, h₃, h₄.trans hv⟩
  · intro p
    change |1 * smoothSaturation r _| ≤ _
    simpa only [one_mul, r, mul_div_assoc] using abs_smoothSaturation_le hr (averagedSlope tile
      (L • p))
  · rw [integral_rescaleField _ hL]
    have i₂ : Integrable (fun p => g p ^ 2) :=
      ((continuous_pow 2).comp cg.continuous).integrable_of_hasCompactSupport
        (kg.comp_left (g := fun x : ℝ => x ^ 2) (by norm_num))
    have hm := integral_mono (ch.continuous.integrable_of_hasCompactSupport kh) (i₂.const_mul 2)
      (fun p => (Hcap p).2.1)
    rw [integral_const_mul] at hm
    calc
      _ ≤ L / L ^ 2 * (2 * (B * E ^ 2)) := by gcongr; exact hm.trans (by gcongr)
      _ = 2 * B := by dsimp [L]; field_simp
      _ ≤ _ := hcB
  · rw [integral_gradient_rescaleField hL.le hL ch.differentiable_one, div_self hL.ne', one_mul]
    have hm := integral_mono (integrable_gradient ch kh) (ig.const_mul (16 * r))
      (norm_gradient_transportSecant_le tile hd hr hsmall)
    rw [integral_const_mul] at hm
    calc
      _ ≤ 16 * r * (A * E) := hm.trans (by gcongr)
      _ = (16 * A) * R := by dsimp [r]; field_simp
      _ ≤ C * R := by gcongr
  · intro p
    obtain ⟨hn, _, hmax, hlin⟩ := Hcap (L • p)
    refine ⟨mul_nonneg hL.le hn, (mul_le_mul_of_nonneg_left hmax hL.le).trans_eq ?_,
      (mul_le_mul_of_nonneg_left hlin hL.le).trans_eq ?_⟩
    · dsimp [L, r]; field_simp
    · change L * (4 * r * g (L • p)) = 4 * R * (E * g (L • p))
      dsimp only [L, r]; field_simp

end SquarePacking
