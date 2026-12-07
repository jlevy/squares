module

public import SquarePacking.Geometry.Basic
public import Mathlib.Analysis.Calculus.FDeriv.Symmetric
import Mathlib.Analysis.SpecialFunctions.ExpDeriv

/-! # The mixed derivative of the Fourier phase

The two transport equations move the derivatives of the transverse fluxes
into a divergence. The identity is stated for complex-valued fields, so it
applies to real lifts through the real embedding. In §5 the common rate is
$-H/2$ and the exponential coefficient is $-2πi$.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.Fourier

def directional (u : Point) (F : Point → ℂ) (p : Point) : ℂ := fderiv ℝ F p u

/-- The term outside the two divergences. Here `U = A_Y`, `V = B_X`,
and `rX`, `rY` are the derivatives of the common rate. -/
def mixedPhaseRemainder (c m n e r f U V rX rY : ℂ) : ℂ :=
  e * (c * (m * rY + n * rX) + c ^ 2 *
    (m * n * r ^ 2 + m ^ 2 * r * U + n ^ 2 * r * V + m * n * (1 + f ^ 2) * U * V))

private theorem d_mul (u : Point) (p : Point) {F G : Point → ℂ}
    (hF : Differentiable ℝ F) (hG : Differentiable ℝ G) :
    directional u (fun z => F z * G z) p = directional u F p * G p + F p * directional u G p := by
  simp [directional, fderiv_fun_mul (hF p) (hG p), mul_comm, add_comm]

private theorem d_scale (u : Point) (p : Point) (c : ℂ) {F : Point → ℂ} (hF : Differentiable ℝ F) :
    directional u (fun z => c * F z) p = c * directional u F p := by
  simp [directional, ((hF p).hasFDerivAt.const_mul c).fderiv]

private theorem d_add (u : Point) (p : Point) {F G : Point → ℂ}
    (hF : Differentiable ℝ F) (hG : Differentiable ℝ G) :
    directional u (fun z => F z + G z) p = directional u F p + directional u G p := by
  simp [directional, fderiv_fun_add (hF p) (hG p)]

private theorem d_sub (u : Point) (p : Point) {F G : Point → ℂ}
    (hF : Differentiable ℝ F) (hG : Differentiable ℝ G) :
    directional u (fun z => F z - G z) p = directional u F p - directional u G p := by
  simp [directional, fderiv_fun_sub (hF p) (hG p)]

private theorem d_smooth (u : Point) {F : Point → ℂ} (hF : ContDiff ℝ 2 F) :
    Differentiable ℝ (directional u F) :=
  ((hF.fderiv_right (m := 1) (by norm_num)).clm_apply contDiff_const).differentiable one_ne_zero

theorem directional_comm (u v : Point) {F : Point → ℂ} (hF : ContDiff ℝ 2 F) (p : Point) :
    directional u (directional v F) p = directional v (directional u F) p := by
  have hd := (hF.fderiv_right (m := 1) (by norm_num)).differentiable one_ne_zero p
  have he (s t : Point) : directional s (directional t F) p =
      fderiv ℝ (fderiv ℝ F) p s t := by
    unfold directional
    rw [fderiv_clm_apply (c := fderiv ℝ F) (u := fun _ => t) hd (differentiableAt_const t)]
    simp
  rw [he, he]
  exact hF.contDiffAt.isSymmSndFDerivAt (x := p) (by simp) u v

/-- Exact divergence decomposition, with the quadratic remainder expanded into four products. -/
theorem mixed_phase_decomposition (u v : Point) (c m n : ℂ) {A B r f : Point → ℂ}
    (hA : ContDiff ℝ 2 A) (hB : ContDiff ℝ 2 B)
    (hr : Differentiable ℝ r) (hf : Differentiable ℝ f)
    (htransportA : ∀ p, directional u A p = r p - f p * directional v A p)
    (htransportB : ∀ p, directional v B p = r p + f p * directional u B p) (p : Point) :
    let D := fun z => m * A z + n * B z
    let e := fun z => Complex.exp (c * D z)
    let X := fun z => f z * directional u B z
    let Y := fun z => f z * directional v A z
    directional v (directional u e) p =
      mixedPhaseRemainder c m n (e p) (r p) (f p) (directional v A p) (directional u B p)
        (directional u r p) (directional v r p) +
      directional u (fun z => (c * n) * (X z * e z)) p +
      directional v (fun z => (-c * m) * (Y z * e z)) p := by
  intro D e X Y
  unfold mixedPhaseRemainder
  have ha := hA.differentiable (by norm_num)
  have hb := hB.differentiable (by norm_num)
  have hD : ContDiff ℝ 2 D := (contDiff_const.mul hA).add (contDiff_const.mul hB)
  have hd := hD.differentiable (by norm_num)
  have he : Differentiable ℝ e := (hd.const_mul c).cexp
  have hX : Differentiable ℝ X := hf.mul (d_smooth u hB)
  have hY : Differentiable ℝ Y := hf.mul (d_smooth v hA)
  have h₁ (w : Point) : directional w D = fun z => m * directional w A z + n * directional w B z :=
    funext fun z => by
      dsimp only [D]
      rw [d_add w z (ha.const_mul m) (hb.const_mul n), d_scale w z m ha, d_scale w z n hb]
  have h₂ (w z : Point) : directional w e z = e z * (c * directional w D z) := by
    have h := (((hd z).hasFDerivAt.const_mul c).cexp).fderiv
    exact congrArg (fun L : Point →L[ℝ] ℂ => L w) h
  have h₃ : directional v (directional u D) p =
      m * (directional v r p - directional v Y p) +
        n * (directional u r p + directional u X p) := by
    rw [h₁ u, d_add v p ((d_smooth u hA).const_mul m) ((d_smooth u hB).const_mul n),
      d_scale v p m (d_smooth u hA), d_scale v p n (d_smooth u hB), directional_comm v u hB,
      funext htransportA, funext htransportB, d_sub v p hr hY, d_add u p hr hX]
  rw [show directional u e = fun z => e z * (c * directional u D z) from funext (h₂ u),
    d_mul v p he ((d_smooth u hD).const_mul c), d_scale v p c (d_smooth u hD), h₃,
    d_scale u p (c * n) (F := fun z => X z * e z) (hX.mul he),
    d_scale v p (-c * m) (F := fun z => Y z * e z) (hY.mul he),
    d_mul u p hX he, d_mul v p hY he, h₂ u p, h₂ v p, h₁ u, h₁ v]
  simp only [htransportA p, htransportB p]
  dsimp only [X, Y]
  ring

end SquarePacking.Fourier
