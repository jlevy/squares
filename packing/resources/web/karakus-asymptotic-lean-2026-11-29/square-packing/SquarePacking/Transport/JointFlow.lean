module

public import SquarePacking.Transport.PackingTransport
import Mathlib.MeasureTheory.Function.Jacobian
import Mathlib.MeasureTheory.Group.Prod

/-! # Joint coordinates of the two perpendicular flows

The vertical and horizontal trajectories through a point determine its pair
of incoming labels. Under a strict slope bound these are global coordinates.
The determinant gives the product estimate in §4 by cancelling both section
Jacobians under a single change of variables.
-/

@[expose] public section
noncomputable section

open Set Function MeasureTheory
open scoped ENNReal NNReal

namespace SquarePacking.TransverseFlow

variable {f : Point → ℝ} {tv th : ℝ} (V : TransverseFlow (fun p => -f p) tv)
  (H : TransverseFlow (fun p => f p.swap) th)

def jointLabel (p : Point) : Point := (V.label p, H.label p.swap)

/-- Each pair of labels specifies exactly one intersection of its trajectories. -/
theorem bijective_jointLabel {k : ℝ≥0} (hk : k < 1) (hb : ∀ p, ‖f p‖ ≤ k) :
    Bijective (V.jointLabel H) := by
  have hc (a b : ℝ) : ContractingWith (k * k) ((fun y => V.position y a) ∘
      (fun x => H.position x b)) :=
    ⟨(mul_le_of_le_one_right (show 0 ≤ k from bot_le) hk.le).trans_lt hk,
      (V.lipschitz_trajectory (fun p => by simpa using hb p) a).comp
        (H.lipschitz_trajectory (fun p => hb p.swap) b)⟩
  constructor
  · intro p q he
    have hv : V.label p = V.label q := congrArg Prod.fst he
    have hh : H.label p.swap = H.label q.swap := congrArg Prod.snd he
    have hp := V.position_label p
    have hp' := H.position_label p.swap
    have hq := V.position_label q
    have hq' := H.position_label q.swap
    change H.position p.1 (H.label p.swap) = p.2 at hp'
    change H.position q.1 (H.label q.swap) = q.2 at hq'
    have hx : p.1 = q.1 := (hc (V.label p) (H.label p.swap)).fixedPoint_unique'
      (by change V.position (H.position p.1 _) _ = _; rw [hp', hp])
      (by change V.position (H.position q.1 _) _ = _; rw [hh, hv, hq', hq])
    exact Prod.ext hx (hp'.symm.trans (by rwa [hx, hh]))
  · rintro ⟨a, b⟩
    let x := ContractingWith.fixedPoint _ (hc a b)
    let y := H.position x b
    have hxy : V.position y a = x := (hc a b).fixedPoint_isFixedPt
    refine ⟨(x, y), Prod.ext ?_ ?_⟩
    · change V.label (x, y) = a
      rw [← hxy, V.label_position]
    · exact H.label_position x b

def jointDifferential (v Jv Jh : ℝ) : Point →L[ℝ] Point :=
  (inverseLabelDifferential v Jv).prod ((inverseLabelDifferential (-v) Jh).comp
    (ContinuousLinearEquiv.prodComm ℝ ℝ ℝ).toContinuousLinearMap)

private theorem det_jointDifferential (v Jv Jh : ℝ) :
    (jointDifferential v Jv Jh).det = (1 + v ^ 2) / (Jv * Jh) := by
  change LinearMap.det (jointDifferential v Jv Jh).toLinearMap = _
  rw [← LinearMap.det_toMatrix (Module.Basis.finTwoProd ℝ), Matrix.det_fin_two]
  simp [LinearMap.toMatrix_apply, Module.Basis.coe_finTwoProd_repr, jointDifferential,
    inverseLabelDifferential]
  ring

theorem hasFDerivAt_jointLabel (hf : ContDiff ℝ 1 f) (p : Point) :
    HasFDerivAt (V.jointLabel H)
      (jointDifferential (f p) (V.jacobian p.2 (V.label p))
        (H.jacobian p.1 (H.label p.swap))) p := by
  have hv := V.hasFDerivAt_label hf.neg p
  have hh := H.hasFDerivAt_label (hf.comp (ContinuousLinearEquiv.prodComm ℝ ℝ ℝ).contDiff) p.swap
  change HasFDerivAt (fun x : Point => (V.label x, H.label x.swap)) _ p
  simpa [jointLabel, jointDifferential, Function.comp_def] using hv.prodMk
    (hh.comp p (ContinuousLinearEquiv.prodComm ℝ ℝ ℝ).hasFDerivAt)

def jointJacobian (p : Point) : ℝ :=
  (1 + f p ^ 2) / (V.jacobian p.2 (V.label p) * H.jacobian p.1 (H.label p.swap))

theorem det_fderiv_jointLabel (hf : ContDiff ℝ 1 f) (p : Point) :
    (fderiv ℝ (V.jointLabel H) p).det = V.jointJacobian H p := by
  rw [(V.hasFDerivAt_jointLabel H hf p).fderiv, det_jointDifferential, jointJacobian]

theorem jointJacobian_pos (p : Point) : 0 < V.jointJacobian H p := by
  exact div_pos (by positivity) (mul_pos (V.jacobian_pos ..) (H.jacobian_pos ..))

/-- Change of variables on the whole plane, with no individual upper or lower bound on a
section Jacobian. -/
theorem lintegral_jointLabel (hf : ContDiff ℝ 1 f) {k : ℝ≥0} (hk : k < 1)
    (hb : ∀ p, ‖f p‖ ≤ k) (g : Point → ℝ≥0∞) :
    ∫⁻ p, ENNReal.ofReal (V.jointJacobian H p) * g (V.jointLabel H p) = ∫⁻ z, g z := by
  have hj := V.bijective_jointLabel H hk hb
  let : Measure.IsAddHaarMeasure (volume : Measure Point) :=
    Measure.prod.instIsAddHaarMeasure (volume : Measure ℝ) (volume : Measure ℝ)
  have h := lintegral_image_eq_lintegral_abs_det_fderiv_mul (volume : Measure Point)
    MeasurableSet.univ
    (fun p _ => (V.hasFDerivAt_jointLabel H hf p).hasFDerivWithinAt) hj.1.injOn g
  have hdet (p : Point) : (jointDifferential (f p) (V.jacobian p.2 (V.label p))
      (H.jacobian p.1 (H.label p.swap))).det = V.jointJacobian H p := det_jointDifferential ..
  simpa only [image_univ, hj.2.range_eq, Measure.restrict_univ, hdet,
    abs_of_pos (V.jointJacobian_pos H _)] using h.symm

/-- The product estimate for transverse derivatives after a bound along each labelled path. -/
theorem lintegral_weighted_product_le (hf : ContDiff ℝ 1 f) {k : ℝ≥0} (hk : k < 1)
    (hb : ∀ p, ‖f p‖ ≤ k) {X Y : Point → ℝ≥0∞} {Q P : ℝ → ℝ≥0∞}
    (hQ : Measurable Q) (hP : Measurable P)
    (hx : ∀ p, ENNReal.ofReal (V.jacobian p.2 (V.label p)) * X p ≤ Q (V.label p))
    (hy : ∀ p, ENNReal.ofReal (H.jacobian p.1 (H.label p.swap)) * Y p ≤ P (H.label p.swap)) :
    ∫⁻ p, X p * Y p ≤ (∫⁻ a, Q a) * ∫⁻ b, P b := by
  let g (z : Point) := Q z.1 * P z.2
  have h (p : Point) : X p * Y p ≤ ENNReal.ofReal (V.jointJacobian H p) * g (V.jointLabel H p) := by
    let j := V.jacobian p.2 (V.label p)
    let l := H.jacobian p.1 (H.label p.swap)
    let z := ENNReal.ofReal (1 / (j * l))
    have hj : 0 < j := V.jacobian_pos ..
    have hl : 0 < l := H.jacobian_pos ..
    have he : z * (ENNReal.ofReal j * ENNReal.ofReal l) = 1 := by
      rw [← ENNReal.ofReal_mul hj.le, ← ENNReal.ofReal_mul (by positivity : 0 ≤ 1 / (j * l)),
        one_div_mul_cancel (mul_pos hj hl).ne', ENNReal.ofReal_one]
    calc
      _ = (z * (ENNReal.ofReal j * ENNReal.ofReal l)) * (X p * Y p) := by rw [he, one_mul]
      _ = z * ((ENNReal.ofReal j * X p) * (ENNReal.ofReal l * Y p)) := by ac_rfl
      _ ≤ ENNReal.ofReal (V.jointJacobian H p) * g (V.jointLabel H p) := by
        apply mul_le_mul _ (mul_le_mul (hx p) (hy p) bot_le bot_le) bot_le bot_le
        exact ENNReal.ofReal_le_ofReal (div_le_div_of_nonneg_right
          (le_add_of_nonneg_right (sq_nonneg (f p))) (mul_pos hj hl).le)
  exact (lintegral_mono h).trans_eq ((V.lintegral_jointLabel H hf hk hb g).trans
    (lintegral_prod_mul hQ.aemeasurable hP.aemeasurable))

/-- Real-valued absolute derivative envelopes give the same product bound. -/
theorem lintegral_product_le (hf : ContDiff ℝ 1 f) {k : ℝ≥0} (hk : k < 1)
    (hb : ∀ p, ‖f p‖ ≤ k) {X Y : Point → ℝ} {Q P : ℝ → ℝ}
    (hQ : Measurable Q) (hP : Measurable P)
    (hx : ∀ p, |X p| * V.jacobian p.2 (V.label p) ≤ Q (V.label p))
    (hy : ∀ p, |Y p| * H.jacobian p.1 (H.label p.swap) ≤ P (H.label p.swap)) :
    ∫⁻ p, ENNReal.ofReal |X p * Y p| ≤
      (∫⁻ a, ENNReal.ofReal (Q a)) * ∫⁻ b, ENNReal.ofReal (P b) := by
  simp only [abs_mul, ENNReal.ofReal_mul (abs_nonneg _)]
  apply V.lintegral_weighted_product_le H hf hk hb hQ.ennreal_ofReal hP.ennreal_ofReal
  · intro p
    rw [← ENNReal.ofReal_mul (V.jacobian_pos ..).le, mul_comm]
    exact ENNReal.ofReal_le_ofReal (hx p)
  · intro p
    rw [← ENNReal.ofReal_mul (H.jacobian_pos ..).le, mul_comm]
    exact ENNReal.ofReal_le_ofReal (hy p)

end SquarePacking.TransverseFlow
