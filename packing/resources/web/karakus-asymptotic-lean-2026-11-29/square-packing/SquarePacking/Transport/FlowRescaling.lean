module

public import SquarePacking.Transport.SimultaneousPrediction

/-! # Dilation of trajectories and phase lifts

Rescaling time and the transverse coordinate by the same factor preserves
the slope. The accumulated rate gains one factor of the spatial scale.
This identifies the predicted phase in the macroscopic estimate with the
integral along the macroscopic flow.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.TransverseFlow

variable {v : Point → ℝ} {s : ℝ} (F : TransverseFlow v s)

private theorem mul_div_same (x : ℝ) {L : ℝ} (hL : L ≠ 0) : L * (x / L) = x := by
  field_simp

def rescaled {L : ℝ} (hL : 0 < L) : TransverseFlow (fun p => v (L • p)) (s / L) where
  position t l := F.position (L * t) (L * l) / L
  initial l := by rw [mul_div_same s hL.ne', F.initial, mul_div_cancel_left₀ _ hL.ne']
  velocity t l := by
    have hd := ((F.velocity (L * t) (L * l)).comp t ((hasDerivAt_id' t).const_mul L)).div_const L
    convert hd using 1
    · rfl
    · simp [Prod.smul_mk, smul_eq_mul, mul_div_same _ hL.ne', hL.ne']
  bijective t := by
    constructor
    · intro a b he
      exact mul_left_cancel₀ hL.ne' ((F.bijective _).injective ((div_left_inj₀ hL.ne').mp he))
    · intro x
      obtain ⟨l, hl⟩ := (F.bijective (L * t)).surjective (x * L)
      refine ⟨l / L, ?_⟩
      change F.position (L * t) (L * (l / L)) / L = x
      rw [mul_div_same l hL.ne', hl, mul_div_cancel_right₀ _ hL.ne']

theorem label_rescaled {L : ℝ} (hL : 0 < L) (p : Point) :
    (F.rescaled hL).label p = F.label (L • p) / L := by
  apply ((F.rescaled hL).bijective p.2).injective
  rw [(F.rescaled hL).position_label]
  change p.1 = F.position (L * p.2) (L * (F.label (L • p) / L)) / L
  rw [mul_div_same _ hL.ne', eq_div_iff hL.ne']
  simpa only [Prod.smul_fst, Prod.smul_snd, smul_eq_mul, mul_comm p.1 L] using
    (F.position_label (L • p)).symm

theorem predictedLift_rescaled {L : ℝ} (hL : 0 < L) (g : Point → ℝ) (p : Point) :
    (F.rescaled hL).predictedLift (rescaleField L L g) p = F.predictedLift g (L • p) := by
  rw [predictedLift, rateIntegral, F.label_rescaled hL]
  let l := F.label (L • p)
  let u (t : ℝ) := g (F.position t l, t)
  have he (t : ℝ) : rescaleField L L g ((F.rescaled hL).position t (l / L), t) = L * u (L * t) := by
    simp only [rescaleField, rescaled, u, Prod.smul_mk, smul_eq_mul, mul_div_same _ hL.ne']
  change (∫ t in s / L..p.2, rescaleField L L g ((F.rescaled hL).position t (l / L), t)) =
    ∫ t in s..L * p.2, u t
  simp_rw [he]
  rw [intervalIntegral.integral_const_mul]
  exact (intervalIntegral.smul_integral_comp_mul_left u L).trans (by rw [mul_div_same _ hL.ne'])

end SquarePacking.TransverseFlow
