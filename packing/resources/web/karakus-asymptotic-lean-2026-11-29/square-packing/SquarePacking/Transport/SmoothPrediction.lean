module

public import SquarePacking.Transport.PredictedLift
import Mathlib.Analysis.Calculus.ParametricIntervalIntegral
import Mathlib.Analysis.Calculus.FDeriv.Partial

/-! # Smoothness of the two-parameter flow and its predicted phase lift -/

@[expose] public section
noncomputable section

open MeasureTheory Function
open scoped ContDiff

namespace SquarePacking.TransverseFlow

/-- Integrating to a variable upper endpoint preserves smoothness in time and
label. Reparametrization to the unit interval also handles times before the
initial section. -/
private theorem contDiff_time_primitive {n : ℕ∞} {a : Point → ℝ} (ha : ContDiff ℝ n a) (t₀ : ℝ) :
    ContDiff ℝ n (fun p : Point => ∫ t in t₀..p.1, a (t, p.2)) := by
  let b (q : Point × ℝ) := a ((q.1.1 - t₀) * q.2 + t₀, q.1.2)
  have hc : ContDiff ℝ n (fun q : Point × ℝ => ((q.1.1 - t₀) * q.2 + t₀, q.1.2)) := by
    fun_prop
  have hb : ContDiff ℝ n b := ha.comp hc
  have hi := hb.parametric_intervalIntegral (μ := volume) (a := 0) (b := 1)
  have eqn (p : Point) : (∫ t in t₀..p.1, a (t, p.2)) =
      (p.1 - t₀) * ∫ x in (0 : ℝ)..1, b (p, x) := by
    simpa only [b, smul_eq_mul, mul_zero, zero_add, mul_one, sub_add_cancel] using
      (intervalIntegral.smul_integral_comp_mul_add (fun t => a (t, p.2)) (a := 0) (b := 1)
        (p.1 - t₀) t₀).symm
  simp_rw [eqn]
  exact (contDiff_fst.sub contDiff_const).mul hi

variable {v : Point → ℝ} {t₀ : ℝ} (F : TransverseFlow v t₀)

private theorem position_differential (hv : ContDiff ℝ 1 v) (p : Point) :
    HasFDerivAt (uncurry F.position)
      (v (F.position p.1 p.2, p.1) • ContinuousLinearMap.fst ℝ ℝ ℝ +
        F.jacobian p.1 p.2 • ContinuousLinearMap.snd ℝ ℝ ℝ) p := by
  let a (q : Point) := v (F.position q.1 q.2, q.1)
  have ha : Continuous a := hv.continuous.comp (F.continuous_position.prodMk continuous_fst)
  have hd := hasStrictFDerivAt_uncurry_coprod (u := p) (f := F.position)
    (f₁ := fun t l => ContinuousLinearMap.toSpanSingleton ℝ (a (t, l)))
    (f₂ := fun t l => ContinuousLinearMap.toSpanSingleton ℝ (F.jacobian t l))
    (.of_forall fun q => (F.velocity q.1 q.2).hasFDerivAt)
    (.of_forall fun q => (F.hasDerivAt_position hv q.1 q.2).hasFDerivAt)
    ((ContinuousLinearMap.toSpanSingletonCLE.continuous.comp ha).continuousAt)
    ((ContinuousLinearMap.toSpanSingletonCLE.continuous.comp
      (F.continuous_jacobian hv)).continuousAt)
  convert hd.hasFDerivAt using 1
  · rfl
  · apply ContinuousLinearMap.ext
    intro q
    change _ * q.1 + _ * q.2 = q.1 * a p + q.2 * _
    dsimp only [a]
    ring

/-- Smooth velocity gives smooth global position and inverse label maps. The
induction uses the Jacobian integral and its strict positivity. -/
theorem contDiff_position_label (hv : ContDiff ℝ ∞ v) :
    ContDiff ℝ ∞ (uncurry F.position) ∧ ContDiff ℝ ∞ F.label := by
  have hv₁ := hv.of_le (by simp : (1 : WithTop ℕ∞) ≤ ∞)
  have ci : Continuous F.label :=
    continuous_iff_continuousAt.mpr fun p => (F.hasFDerivAt_label hv₁ p).continuousAt
  suffices h : ∀ n : ℕ, ContDiff ℝ n (uncurry F.position) ∧ ContDiff ℝ n F.label from
    ⟨contDiff_infty.mpr fun n => (h n).1, contDiff_infty.mpr fun n => (h n).2⟩
  intro n
  induction n with
  | zero => exact ⟨contDiff_zero.mpr F.continuous_position, contDiff_zero.mpr ci⟩
  | succ n ih =>
    obtain ⟨hp, hl⟩ := ih
    have hvn : ContDiff ℝ n v := hv.of_le (by simp)
    have hdv : ContDiff ℝ n (transverseDerivative v) :=
      (hv.fderiv_right (m := n) (by simp)).clm_apply contDiff_const
    have hJ : ContDiff ℝ n (uncurry F.jacobian) :=
      Real.contDiff_exp.comp (contDiff_time_primitive (hdv.comp (hp.prodMk contDiff_fst)) t₀)
    constructor
    · exact contDiff_succ_iff_hasFDerivAt.mpr ⟨_, ((hvn.comp
        (hp.prodMk contDiff_fst)).smul contDiff_const).add (hJ.smul contDiff_const),
          F.position_differential hv₁⟩
    · have hinv := (hJ.comp (contDiff_snd.prodMk hl)).inv
        (fun p => (F.jacobian_pos p.2 (F.label p)).ne')
      exact contDiff_succ_iff_hasFDerivAt.mpr ⟨_, hinv.smul
        (contDiff_const.add (hvn.neg.smul contDiff_const)), F.hasFDerivAt_label hv₁⟩

/-- The phase obtained by integrating the smooth rate along the actual flow is
smooth on the entire plane. -/
theorem contDiff_predictedLift {g : Point → ℝ} (hv : ContDiff ℝ ∞ v) (hg : ContDiff ℝ ∞ g) :
    ContDiff ℝ ∞ (F.predictedLift g) := by
  obtain ⟨hp, hl⟩ := F.contDiff_position_label hv
  exact (contDiff_time_primitive (hg.comp (hp.prodMk contDiff_fst)) t₀).comp
    (contDiff_snd.prodMk hl)

end SquarePacking.TransverseFlow
