module

public import SquarePacking.Transport.FlowRescaling

/-! # Macroscopic derivative estimates for the two predicted lifts

The section rates come from a single secant field. Its total variation
controls both transverse derivatives, while the separate velocity projections
control the time derivatives. Joint flow coordinates control their product.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal NNReal

namespace SquarePacking

/-- The macroscopic secant rate written in the coordinates of a trajectory. -/
def TransportDirection.sectionRate (d : TransportDirection) (H : Point → ℝ) (p : Point) : ℝ :=
  -(H (d.physical p)) / 2

/-- The velocity seen in transverse-position and time coordinates. -/
def TransportDirection.sectionVelocity (d : TransportDirection) (f : Point → ℝ) (p : Point) : ℝ :=
  match d with
  | .vertical => -f p
  | .horizontal => f p.swap

theorem TransportDirection.sectionSup_properties (d : TransportDirection) {g : Point → ℝ}
    (hg : Continuous g) (hc : HasCompactSupport g) :
    Measurable (d.sectionSup g) ∧ (∀ p : Point, |g (d.physical p)| ≤ d.sectionSup g p.2) ∧
      ∀ y, 0 ≤ d.sectionSup g y := by
  obtain ⟨B, hb⟩ := hc.exists_bound_of_continuous hg
  have hB (y : ℝ) : BddAbove (range fun x : ℝ => |g (d.physical (x, y))|) :=
    ⟨B, forall_mem_range.mpr (fun x => hb _)⟩
  refine ⟨(lowerSemicontinuous_ciSup hB (fun x => (hg.comp (d.physical.continuous.comp
    (continuous_const.prodMk continuous_id))).abs.lowerSemicontinuous)).measurable,
    fun p => le_ciSup (hB p.2) p.1, fun y => (abs_nonneg _).trans (le_ciSup (hB y) (0 : ℝ))⟩

theorem TransportDirection.section_rate_gradient (d : TransportDirection) {H : Point → ℝ}
    (hH : Differentiable ℝ H) (p : Point) :
    |transverseDerivative (fun z => -(H (d.physical z)) / 2) p| ≤
      ‖physicalGradient H (d.physical p)‖ := by
  have hh := ((hH (d.physical p)).hasFDerivAt.comp p
    d.physical.toContinuousLinearEquiv.toContinuousLinearMap.hasFDerivAt).const_mul (-(1 / 2 : ℝ))
  rw [show (fun z => -(H (d.physical z)) / 2) =
    (fun z => -(1 / 2 : ℝ) * (H ∘ d.physical) z) by funext; simp; ring]
  unfold transverseDerivative
  rw [hh.fderiv]
  have hdir : |fderiv ℝ H (d.physical p) (d.physical (1, 0))| ≤
      ‖physicalGradient H (d.physical p)‖ := by
    cases d with
    | vertical => exact Complex.abs_re_le_norm (physicalGradient H p)
    | horizontal => exact Complex.abs_im_le_norm (physicalGradient H p.swap)
  change |-(1 / 2 : ℝ) * fderiv ℝ H (d.physical p) (d.physical (1, 0))| ≤ _
  rw [abs_mul, abs_neg, abs_of_pos (by norm_num : 0 < (1 / 2 : ℝ))]
  linarith [abs_nonneg (fderiv ℝ H (d.physical p) (d.physical (1, 0)))]

theorem TransportDirection.section_rate_integrals (d : TransportDirection) {H : Point → ℝ}
    (cH : ContDiff ℝ 1 H) (kH : HasCompactSupport H) (hn : ∀ p, 0 ≤ H p) :
    let g (p : Point) := -(H (d.physical p)) / 2
    (∫⁻ p, ENNReal.ofReal |g p|) ≤ ENNReal.ofReal (∫ p, H p) ∧
      (∫⁻ p, ENNReal.ofReal |transverseDerivative g p|) ≤
        ENNReal.ofReal (∫ p, ‖physicalGradient H p‖) := by
  intro g
  constructor
  · apply (lintegral_mono (g := fun p => ENNReal.ofReal (H (d.physical p))) fun p => ?_).trans
    · rw [d.lintegral_physical (fun p => ENNReal.ofReal (H p)),
        ← ofReal_integral_eq_lintegral_ofReal (cH.continuous.integrable_of_hasCompactSupport kH)
          (ae_of_all _ hn)]
    · apply ENNReal.ofReal_le_ofReal
      simp only [g, abs_div, abs_neg, abs_of_nonneg (hn _)]
      linarith [hn (d.physical p)]
  · apply (lintegral_mono fun p => ENNReal.ofReal_le_ofReal
      (d.section_rate_gradient cH.differentiable_one p)).trans
    rw [d.lintegral_physical (fun p => ENNReal.ofReal ‖physicalGradient H p‖),
      ← ofReal_integral_eq_lintegral_ofReal (integrable_gradient cH kH)
        (ae_of_all _ fun _ => norm_nonneg _)]

/-- The three flow estimates of §4 for the rate and velocity fields with their
proved macroscopic budgets. The product bound uses no uniform estimate on the
individual flow Jacobians. -/
theorem predictedLift_derivative_bounds {C E R : ℝ} {G f H : Point → ℝ}
    (bounds : RescaledFieldBounds C E R G f H) (hC : 0 ≤ C) (hE : 0 < E) (hR : 0 ≤ R)
    (hsmall : 2 * R / E ≤ 1 / 2) (cf : ContDiff ℝ 1 f) (kf : HasCompactSupport f)
    (cH : ContDiff ℝ 1 H) (kH : HasCompactSupport H) :
    ∀ (s : TransportDirection → ℝ)
      (F : (d : TransportDirection) → TransverseFlow (d.sectionVelocity f) (s d)),
      let u := fun d => (F d).predictedLift (d.sectionRate H)
      (∀ d y, (∫⁻ x, ENNReal.ofReal |transverseDerivative (u d) (x, y)|) ≤
        ENNReal.ofReal (C * R)) ∧
      (∀ d, (∫⁻ p, ENNReal.ofReal |fderiv ℝ (u d) p (0, 1)|) ≤
        ENNReal.ofReal (C + (C / E) * (C * R))) ∧
      (∫⁻ p : Point, ENNReal.ofReal |transverseDerivative (u .vertical) p| *
        ENNReal.ofReal |transverseDerivative (u .horizontal) p.swap|) ≤
          ENNReal.ofReal ((C * R) ^ 2) := by
  intro s F u
  have cg (d : TransportDirection) : ContDiff ℝ 1 (d.sectionRate H) :=
    (cH.comp d.physical.toContinuousLinearEquiv.contDiff).neg.div_const 2
  have cv (d : TransportDirection) : ContDiff ℝ 1 (d.sectionVelocity f) := by
    cases d with
    | vertical => exact cf.neg
    | horizontal => exact cf.comp (ContinuousLinearEquiv.prodComm ℝ ℝ ℝ).contDiff
  have hi (d : TransportDirection) :=
    d.section_rate_integrals cH kH (fun p => (bounds.secant_cap p).1)
  have hgrad (d : TransportDirection) :
      (∫⁻ p, ENNReal.ofReal |transverseDerivative (d.sectionRate H) p|) ≤
      ENNReal.ofReal (C * R) := (hi d).2.trans (ENNReal.ofReal_le_ofReal bounds.secant_variation)
  refine ⟨fun d y => ((F d).lintegral_transverse_predictedLift_le (cv d) (cg d) y).trans (hgrad d),
    ?_, ?_⟩
  · intro d
    let m (y : ℝ) := ENNReal.ofReal (d.sectionSup f y)
    have hm := d.sectionSup_properties cf.continuous kf
    have hvel (p : Point) : ENNReal.ofReal |d.sectionVelocity f p| ≤ m p.2 := by
      apply ENNReal.ofReal_le_ofReal
      cases d with
      | vertical => simpa [TransportDirection.sectionVelocity, TransportDirection.physical]
          using hm.2.1 p
      | horizontal => exact hm.2.1 p
    have hproj := (bounds.projection d).2.2
    have hM : (∫⁻ y, m y) ≤ ENNReal.ofReal (C / E) := by
      rw [← ofReal_integral_eq_lintegral_ofReal hproj.1 (ae_of_all _ hm.2.2)]
      exact ENNReal.ofReal_le_ofReal hproj.2
    have hmass := (hi d).1.trans (ENNReal.ofReal_le_ofReal bounds.secant_mass)
    apply ((F d).lintegral_time_predictedLift_le (cv d) (cg d) hm.1.ennreal_ofReal hvel).trans
    rw [ENNReal.ofReal_add hC (by positivity), ENNReal.ofReal_mul (div_nonneg hC hE.le)]
    exact add_le_add hmass (mul_le_mul hM (hgrad d) bot_le bot_le)
  · have hcap (p : Point) : ‖f p‖ ≤ ((1 / 2 : ℝ≥0) : ℝ) := by
      simpa only [NNReal.coe_div, NNReal.coe_one, NNReal.coe_ofNat, Real.norm_eq_abs] using
        (bounds.velocity_cap p).trans hsmall
    apply ((F .vertical).lintegral_transverse_predictedLift_product (F .horizontal) cf
      (cg .vertical) (cg .horizontal) (by norm_num : (1 / 2 : ℝ≥0) < 1) hcap).trans
    rw [sq, ENNReal.ofReal_mul (mul_nonneg hC hR)]
    exact mul_le_mul (hgrad .vertical) (hgrad .horizontal) bot_le bot_le

end SquarePacking
