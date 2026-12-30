module

public import SquarePacking.LevelSetMask
public import Mathlib.MeasureTheory.Function.Jacobian
public import Mathlib.MeasureTheory.Function.JacobianOneDim
public import Mathlib.MeasureTheory.Group.Integral
public import Mathlib.Analysis.Calculus.Deriv.MeanValue

/-!
# Axial Phase Fields, Capped Velocity/Secant Fields, and the 1D Characteristic Flow Engine
(`SquarePacking.Lower.FlowEngine`)

Provides the building blocks for the characteristic-flow analysis of 2D unit-square packings:
1. Smooth capped velocity and secant-deficit fields `vTauField`, `hTauField` (`τ ∈ (0, 1/32]`)
   with uniform `C²` bounds, `L¹` gradient bounds, secant `L¹` bound, and interior-core identities;
2. Exact global axial phase fields `uHoriz`, `uVert` (`‖uHoriz‖ = ‖uVert‖ = 1`) satisfying
   `uHoriz P q.center * uVert P q.center = exp (2πi (q.center 0 + q.center 1))`;
3. Global 1D scalar ODE flow `flow1D` via pointwise Picard iteration, Grönwall uniqueness and
   semigroup identities, variational exponential Jacobian `flow1DJac`, 1D change of variables and
   Liouville measure bound, and the global 2D characteristic diffeomorphism product bound
   (`charPsi_2D_product_bound`).
-/

@[expose] public section

set_option maxHeartbeats 800000

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

/-! ## Section 1: Signed-Tilt Congruence and Capped Velocity/Secant Tilt Weights -/

/-- Whenever `sinTilt α < 1 / √2`, `signedTilt α` differs from `α` by an integer multiple of `π/2`. -/
theorem signedTilt_eq_sub_int_mul_pi_div_two {α : ℝ} (h : sinTilt α < 1 / Real.sqrt 2) :
    ∃ m : ℤ, signedTilt α = α - (m : ℝ) * (Real.pi / 2) := by
  have hpi := Real.pi_pos
  have hshift : ∀ β : ℝ, Real.sin β = signedSin α → 0 < Real.cos β →
      ∃ k : ℤ, signedTilt α = β - (k : ℝ) * (2 * Real.pi) := fun β hsin hcos => by
    let k : ℤ := Int.floor (β / (2 * Real.pi) + 1 / 2)
    let t : ℝ := β - (k : ℝ) * (2 * Real.pi)
    have h2pi : (0 : ℝ) < 2 * Real.pi := by positivity
    have hk1 : (k : ℝ) ≤ β / (2 * Real.pi) + 1 / 2 := Int.floor_le _
    have hk2 : β / (2 * Real.pi) + 1 / 2 < (k : ℝ) + 1 := Int.lt_floor_add_one _
    have ht_le : |t| ≤ Real.pi := by
      have ha : (k : ℝ) * (2 * Real.pi) ≤ β + Real.pi := by
        have := mul_le_mul_of_nonneg_right hk1 h2pi.le
        rw [add_mul, div_mul_cancel₀ _ h2pi.ne'] at this; linarith only [this]
      have hb : β + Real.pi < ((k : ℝ) + 1) * (2 * Real.pi) := by
        have := mul_lt_mul_of_pos_right hk2 h2pi
        rw [add_mul, div_mul_cancel₀ _ h2pi.ne'] at this; linarith only [this]
      rw [add_mul, one_mul] at hb
      dsimp only [t]; rw [abs_le]; exact ⟨by linarith only [ha], by linarith only [hb]⟩
    have htsin : Real.sin t = signedSin α := by
      dsimp only [t]; rw [Real.sin_sub_int_mul_two_pi, hsin]
    have htcos : 0 < Real.cos t := by
      dsimp only [t]; rwa [Real.cos_sub_int_mul_two_pi]
    have ht_half : |t| ≤ Real.pi / 2 := by
      by_contra hgt; push Not at hgt
      have hnp : Real.cos |t| ≤ 0 := Real.cos_nonpos_of_pi_div_two_le_of_le hgt.le (ht_le.trans (by linarith only [hpi]))
      rw [Real.cos_abs] at hnp; linarith only [htcos, hnp]
    refine ⟨k, ?_⟩
    unfold signedTilt; rw [← htsin]
    exact Real.arcsin_sin (abs_le.mp ht_half).1 (abs_le.mp ht_half).2
  set c := Real.cos α
  set s := Real.sin α
  have hcs : c ^ 2 + s ^ 2 = 1 := Real.cos_sq_add_sin_sq α
  by_cases h1 : |s| < |c|
  · by_cases hc : 0 ≤ c
    · have hcp : 0 < c := lt_of_le_of_ne hc fun h0 => by rw [← h0, abs_zero] at h1; linarith only [h1, abs_nonneg s]
      have hs_eq : signedSin α = s := by
        unfold signedSin; simp only [show Real.sin α = s from rfl, show Real.cos α = c from rfl, h1, hc, ↓reduceIte]
      rcases hshift α hs_eq.symm hcp with ⟨k, hk⟩
      refine ⟨4 * k, ?_⟩; rw [hk]; push_cast; ring
    · push Not at hc
      have hs_eq : signedSin α = -s := by
        unfold signedSin; simp only [show Real.sin α = s from rfl, show Real.cos α = c from rfl, h1, not_le.mpr hc, ↓reduceIte]
      rcases hshift (α - Real.pi) (by rw [Real.sin_sub_pi, hs_eq]) (by rw [Real.cos_sub_pi]; linarith only [hc]) with ⟨k, hk⟩
      refine ⟨4 * k + 2, ?_⟩; rw [hk]; push_cast; ring
  · by_cases h2 : |c| < |s|
    · by_cases hs : 0 ≤ s
      · have hsp : 0 < s := lt_of_le_of_ne hs fun h0 => by rw [← h0, abs_zero] at h2; linarith only [h2, abs_nonneg c]
        have hs_eq : signedSin α = -c := by
          unfold signedSin; simp only [show Real.sin α = s from rfl, show Real.cos α = c from rfl, h1, h2, hs, ↓reduceIte]
        rcases hshift (α - Real.pi / 2) (by rw [Real.sin_sub_pi_div_two, hs_eq]) (by rw [Real.cos_sub_pi_div_two]; exact hsp) with ⟨k, hk⟩
        refine ⟨4 * k + 1, ?_⟩; rw [hk]; push_cast; ring
      · push Not at hs
        have hs_eq : signedSin α = c := by
          unfold signedSin; simp only [show Real.sin α = s from rfl, show Real.cos α = c from rfl, h1, h2, not_le.mpr hs, ↓reduceIte]
        rcases hshift (α + Real.pi / 2) (by rw [Real.sin_add_pi_div_two, hs_eq]) (by rw [Real.cos_add_pi_div_two]; linarith only [hs]) with ⟨k, hk⟩
        refine ⟨4 * k - 1, ?_⟩; rw [hk]; push_cast; ring
    · exfalso
      have heq : |c| = |s| := le_antisymm (le_of_not_gt h1) (le_of_not_gt h2)
      have hsq : |c| ^ 2 = 1 / 2 := by
        have : |c| ^ 2 + |s| ^ 2 = 1 := by rw [sq_abs, sq_abs]; exact hcs
        rw [← heq] at this; linarith only [this]
      have hsin_eq : sinTilt α = |c| := by unfold sinTilt; rw [← heq, min_self]
      have hrt : (1 / Real.sqrt 2) ^ 2 = 1 / 2 := by rw [div_pow, one_pow, Real.sq_sqrt (by norm_num)]
      have hrt_nn : 0 ≤ 1 / Real.sqrt 2 := by positivity
      rw [hsin_eq] at h; nlinarith only [h, hsq, hrt, hrt_nn, abs_nonneg c]

/-- For small tilts (`sinTilt α, sinTilt β ≤ 1/16`), `|signedTilt α - signedTilt β| = angleDistC4 α β`. -/
theorem abs_signedTilt_sub_eq_angleDistC4 {α β : ℝ}
    (hα : sinTilt α ≤ 1 / 16) (hβ : sinTilt β ≤ 1 / 16) :
    |signedTilt α - signedTilt β| = angleDistC4 α β := by
  have hlt_rt : (1 / 16 : ℝ) < 1 / Real.sqrt 2 := by
    rw [one_div_lt_one_div (by norm_num) (Real.sqrt_pos.mpr (by norm_num))]
    calc Real.sqrt 2 < Real.sqrt (16 ^ 2) := Real.sqrt_lt_sqrt (by norm_num) (by norm_num)
      _ = 16 := Real.sqrt_sq (by norm_num)
  rcases signedTilt_eq_sub_int_mul_pi_div_two (hα.trans_lt hlt_rt) with ⟨m1, hm1⟩
  rcases signedTilt_eq_sub_int_mul_pi_div_two (hβ.trans_lt hlt_rt) with ⟨m2, hm2⟩
  have ha_le : |signedTilt α| ≤ Real.pi / 8 := by
    rw [(signedTilt_props α).1]
    have hb := (unsignedTilt_bounds α).2.2.2.2.2
    nlinarith only [hb, hα, Real.pi_pos]
  have hb_le : |signedTilt β| ≤ Real.pi / 8 := by
    rw [(signedTilt_props β).1]
    have hb := (unsignedTilt_bounds β).2.2.2.2.2
    nlinarith only [hb, hβ, Real.pi_pos]
  have hdiff_le : |signedTilt α - signedTilt β| ≤ Real.pi / 4 :=
    (abs_sub _ _).trans (by linarith only [ha_le, hb_le])
  unfold angleDistC4
  have hrew : α - β = (signedTilt α - signedTilt β) + ((m1 - m2 : ℤ) : ℝ) * (Real.pi / 2) := by
    rw [hm1, hm2]; push_cast; ring
  rw [hrew, unsignedTilt_add_int_mul_pi_div_two, unsignedTilt_eq_abs_of_abs_le hdiff_le]

/-- `C₄`-invariant capped signed-tangent tilt weight `f_τ(α)` (`0 < τ ≤ 1/32`).
Equals `signedSin α / cosTilt α` when `sinTilt α ≤ τ` and vanishes when `sinTilt α ≥ 2 τ`. -/
def fTauWeight (τ α : ℝ) : ℝ :=
  (1 - eta9 (sinTilt α / (2 * τ))) * (signedSin α / cosTilt α)

/-- `C₄`-invariant capped secant-deficit tilt weight `h_τ(α) = 2(1/cosTilt α - 1)` (`0 < τ ≤ 1/32`).
Equals `2(1 / cosTilt α - 1)` when `sinTilt α ≤ τ` and vanishes when `sinTilt α ≥ 2 τ`. -/
def hTauWeight (τ α : ℝ) : ℝ :=
  (1 - eta9 (sinTilt α / (2 * τ))) * (2 * (1 / cosTilt α - 1))

private theorem cosTilt_ge_of_sinTilt_le {α : ℝ} (h : sinTilt α ≤ 1 / 16) :
    (15 / 16 : ℝ) ≤ cosTilt α := by
  have hsq := cosTilt_sq_add_sinTilt_sq α
  have hb := sinTilt_bounds α
  have hc_nn : 0 ≤ cosTilt α := le_trans (by positivity) hb.2.2.1
  nlinarith only [hsq, h, hb.1, hc_nn]

/-- `fTauWeight τ` is a `12`-Lipschitz `C₄` tilt weight bounded by `3 τ`. -/
theorem fTauWeight_isC4 {τ : ℝ} (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32) :
    IsC4TiltWeight (fTauWeight τ) 12 ∧
    (∀ α, |fTauWeight τ α| ≤ 3 * τ) ∧
    (∀ α, sinTilt α ≤ τ → fTauWeight τ α = signedSin α / cosTilt α) ∧
    (∀ α, 2 * τ ≤ sinTilt α → fTauWeight τ α = 0) := by
  have hzero : ∀ α, 2 * τ ≤ sinTilt α → fTauWeight τ α = 0 := fun α h => by
    unfold fTauWeight eta9
    have h1 : 1 ≤ sinTilt α / (2 * τ) := (one_le_div (by positivity)).mpr h
    simp only [show ¬ sinTilt α / (2 * τ) ≤ 1 / 2 by linarith only [h1], h1, ↓reduceIte, sub_self, zero_mul]
  have hrat_bd : ∀ α, sinTilt α < 2 * τ → |signedSin α / cosTilt α| ≤ 3 * τ := fun α h => by
    have hc := cosTilt_ge_of_sinTilt_le (α := α) (by linarith only [h, hτ1])
    rw [abs_div, abs_signedSin_eq, abs_of_pos (by linarith only [hc])]
    calc sinTilt α / cosTilt α ≤ (2 * τ) / (15 / 16 : ℝ) := div_le_div₀ (by positivity) h.le (by norm_num) hc
      _ ≤ 3 * τ := by linarith only [hτ0]
  have hbd : ∀ α, |fTauWeight τ α| ≤ 3 * τ := fun α => by
    by_cases h : 2 * τ ≤ sinTilt α
    · rw [hzero α h, abs_zero]; positivity
    · push Not at h
      unfold fTauWeight; rw [abs_mul]
      have h1 : |1 - eta9 (sinTilt α / (2 * τ))| ≤ 1 := by
        have hb := (eta9_bounds (sinTilt α / (2 * τ))).1; rw [abs_of_nonneg (by linarith only [hb.2])]; linarith only [hb.1]
      exact (mul_le_mul h1 (hrat_bd α h) (abs_nonneg _) zero_le_one).trans (by rw [one_mul])
  have hη_lip : ∀ α β, |eta9 (sinTilt α / (2 * τ)) - eta9 (sinTilt β / (2 * τ))| ≤
      (5 / (2 * τ)) * angleDistC4 α β := fun α β => by
    calc |eta9 (sinTilt α / (2 * τ)) - eta9 (sinTilt β / (2 * τ))|
        ≤ 5 * |sinTilt α / (2 * τ) - sinTilt β / (2 * τ)| := abs_eta9_sub_le _ _
      _ = (5 / (2 * τ)) * |sinTilt α - sinTilt β| := by rw [← sub_div, abs_div, abs_of_pos (by positivity : (0 : ℝ) < 2 * τ)]; ring
      _ ≤ (5 / (2 * τ)) * angleDistC4 α β := mul_le_mul_of_nonneg_left (abs_sinTilt_sub_le α β) (by positivity)
  have hη1_of : ∀ α, 2 * τ ≤ sinTilt α → eta9 (sinTilt α / (2 * τ)) = 1 := fun α h => by
    unfold eta9; have h1 : 1 ≤ sinTilt α / (2 * τ) := (one_le_div (by positivity)).mpr h
    simp only [show ¬ sinTilt α / (2 * τ) ≤ 1 / 2 by linarith only [h1], h1, ↓reduceIte]
  have hC4 : IsC4TiltWeight (fTauWeight τ) 12 := by
    refine ⟨by norm_num, ?_, fun α β => ?_⟩
    · unfold fTauWeight signedSin sinTilt; simp
    · by_cases hα : 2 * τ ≤ sinTilt α
      · by_cases hβ : 2 * τ ≤ sinTilt β
        · rw [hzero α hα, hzero β hβ, sub_self, abs_zero]; exact mul_nonneg (by norm_num) (angleDistC4_nonneg _ _)
        · push Not at hβ
          rw [hzero α hα, zero_sub, abs_neg]; unfold fTauWeight; rw [abs_mul, ← hη1_of α hα]
          calc |eta9 (sinTilt α / (2 * τ)) - eta9 (sinTilt β / (2 * τ))| * |signedSin β / cosTilt β|
              ≤ ((5 / (2 * τ)) * angleDistC4 α β) * (3 * τ) :=
                mul_le_mul (hη_lip α β) (hrat_bd β hβ) (abs_nonneg _) (mul_nonneg (by positivity) (angleDistC4_nonneg _ _))
            _ = (15 / 2 : ℝ) * angleDistC4 α β := by field_simp [hτ0.ne']; ring
            _ ≤ 12 * angleDistC4 α β := by linarith only [angleDistC4_nonneg α β]
      · push Not at hα
        by_cases hβ : 2 * τ ≤ sinTilt β
        · rw [hzero β hβ, sub_zero]; unfold fTauWeight; rw [abs_mul, ← hη1_of β hβ, abs_sub_comm]
          calc |eta9 (sinTilt α / (2 * τ)) - eta9 (sinTilt β / (2 * τ))| * |signedSin α / cosTilt α|
              ≤ ((5 / (2 * τ)) * angleDistC4 α β) * (3 * τ) :=
                mul_le_mul (hη_lip α β) (hrat_bd α hα) (abs_nonneg _) (mul_nonneg (by positivity) (angleDistC4_nonneg _ _))
            _ = (15 / 2 : ℝ) * angleDistC4 α β := by field_simp [hτ0.ne']; ring
            _ ≤ 12 * angleDistC4 α β := by linarith only [angleDistC4_nonneg α β]
        · push Not at hβ
          have hcα := cosTilt_ge_of_sinTilt_le (α := α) (by linarith only [hα, hτ1])
          have hcβ := cosTilt_ge_of_sinTilt_le (α := β) (by linarith only [hβ, hτ1])
          have htan_lip : |signedSin α / cosTilt α - signedSin β / cosTilt β| ≤ 2 * angleDistC4 α β := by
            rw [← (signedTilt_props α).2.1, ← (signedTilt_props α).2.2,
                ← (signedTilt_props β).2.1, ← (signedTilt_props β).2.2]
            have hdiff : Real.sin (signedTilt α) / Real.cos (signedTilt α) -
                Real.sin (signedTilt β) / Real.cos (signedTilt β) =
                Real.sin (signedTilt α - signedTilt β) / (Real.cos (signedTilt α) * Real.cos (signedTilt β)) := by
              rw [Real.sin_sub]; field_simp [show Real.cos (signedTilt α) ≠ 0 by rw [(signedTilt_props α).2.2]; linarith only [hcα],
                show Real.cos (signedTilt β) ≠ 0 by rw [(signedTilt_props β).2.2]; linarith only [hcβ]]
            rw [hdiff, abs_div, abs_mul, (signedTilt_props α).2.2, (signedTilt_props β).2.2,
              abs_of_pos (by linarith only [hcα] : 0 < cosTilt α),
              abs_of_pos (by linarith only [hcβ] : 0 < cosTilt β)]
            have hden : (15 / 16 : ℝ) * (15 / 16 : ℝ) ≤ cosTilt α * cosTilt β := mul_le_mul hcα hcβ (by norm_num) (by linarith only [hcα])
            have hnum : |Real.sin (signedTilt α - signedTilt β)| ≤ angleDistC4 α β := by
              rw [← abs_signedTilt_sub_eq_angleDistC4 (by linarith only [hα, hτ1]) (by linarith only [hβ, hτ1])]
              exact Real.abs_sin_le_abs
            calc |Real.sin (signedTilt α - signedTilt β)| / (cosTilt α * cosTilt β)
                ≤ angleDistC4 α β / ((15 / 16 : ℝ) * (15 / 16 : ℝ)) :=
                  div_le_div₀ (angleDistC4_nonneg _ _) hnum (by norm_num) hden
              _ = (256 / 225 : ℝ) * angleDistC4 α β := by ring
              _ ≤ 2 * angleDistC4 α β := by linarith only [angleDistC4_nonneg α β]
          have hsplit : fTauWeight τ α - fTauWeight τ β =
              (eta9 (sinTilt β / (2 * τ)) - eta9 (sinTilt α / (2 * τ))) * (signedSin α / cosTilt α) +
              (1 - eta9 (sinTilt β / (2 * τ))) * (signedSin α / cosTilt α - signedSin β / cosTilt β) := by
            unfold fTauWeight; ring
          rw [hsplit]
          have ht1 : |(eta9 (sinTilt β / (2 * τ)) - eta9 (sinTilt α / (2 * τ))) * (signedSin α / cosTilt α)| ≤
              (15 / 2 : ℝ) * angleDistC4 α β := by
            rw [abs_mul, abs_sub_comm]
            calc _ ≤ ((5 / (2 * τ)) * angleDistC4 α β) * (3 * τ) :=
                  mul_le_mul (hη_lip α β) (hrat_bd α hα) (abs_nonneg _) (mul_nonneg (by positivity) (angleDistC4_nonneg _ _))
              _ = (15 / 2 : ℝ) * angleDistC4 α β := by field_simp [hτ0.ne']; ring
          have ht2 : |(1 - eta9 (sinTilt β / (2 * τ))) * (signedSin α / cosTilt α - signedSin β / cosTilt β)| ≤
              2 * angleDistC4 α β := by
            rw [abs_mul]
            have h1 : |1 - eta9 (sinTilt β / (2 * τ))| ≤ 1 := by
              have hb := (eta9_bounds (sinTilt β / (2 * τ))).1; rw [abs_of_nonneg (by linarith only [hb.2])]; linarith only [hb.1]
            exact (mul_le_mul h1 htan_lip (abs_nonneg _) zero_le_one).trans (by rw [one_mul])
          exact (abs_add_le _ _).trans (by linarith only [ht1, ht2, angleDistC4_nonneg α β])
  refine ⟨hC4, hbd, fun α hsin => ?_, hzero⟩
  unfold fTauWeight eta9
  simp only [(div_le_iff₀ (by positivity)).mpr (by linarith only [hsin] : sinTilt α ≤ (1 / 2 : ℝ) * (2 * τ)),
    ↓reduceIte, sub_zero, one_mul]

/-- `hTauWeight τ` is a `(40 τ)`-Lipschitz `C₄` tilt weight bounded by `min (8 τ^2) (3 sinTilt^2)`. -/
theorem hTauWeight_isC4 {τ : ℝ} (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32) :
    IsC4TiltWeight (hTauWeight τ) (40 * τ) ∧
    (∀ α, 0 ≤ hTauWeight τ α ∧ hTauWeight τ α ≤ 8 * τ ^ 2) ∧
    (∀ α, hTauWeight τ α ≤ 3 * (sinTilt α) ^ 2) ∧
    (∀ α, sinTilt α ≤ τ → hTauWeight τ α = 2 * (1 / cosTilt α - 1)) ∧
    (∀ α, 2 * τ ≤ sinTilt α → hTauWeight τ α = 0) := by
  have hzero : ∀ α, 2 * τ ≤ sinTilt α → hTauWeight τ α = 0 := fun α h => by
    unfold hTauWeight eta9
    have h1 : 1 ≤ sinTilt α / (2 * τ) := (one_le_div (by positivity)).mpr h
    simp only [show ¬ sinTilt α / (2 * τ) ≤ 1 / 2 by linarith only [h1], h1, ↓reduceIte, sub_self, zero_mul]
  have hsec_bd : ∀ α, sinTilt α < 2 * τ →
      0 ≤ 2 * (1 / cosTilt α - 1) ∧ 2 * (1 / cosTilt α - 1) ≤ 8 * τ ^ 2 ∧
      2 * (1 / cosTilt α - 1) ≤ 3 * (sinTilt α) ^ 2 := fun α h => by
    have hc := cosTilt_ge_of_sinTilt_le (α := α) (by linarith only [h, hτ1])
    have hsq := cosTilt_sq_add_sinTilt_sq α
    have hident : 1 / cosTilt α - 1 = (sinTilt α) ^ 2 / (cosTilt α * (1 + cosTilt α)) := by
      field_simp [show cosTilt α ≠ 0 by linarith only [hc], show 1 + cosTilt α ≠ 0 by linarith only [hc]]; nlinarith only [hsq]
    have hden : (3 / 2 : ℝ) ≤ cosTilt α * (1 + cosTilt α) := by nlinarith only [hc]
    rw [hident]
    refine ⟨by positivity, ?_, ?_⟩
    · have hs2 : (sinTilt α) ^ 2 ≤ (2 * τ) ^ 2 := pow_le_pow_left₀ (sinTilt_bounds α).1 h.le 2
      have hdiv := div_le_div₀ (by positivity) hs2 (by norm_num : (0 : ℝ) < 3 / 2) hden
      linarith only [hdiv, show 2 * ((2 * τ) ^ 2 / (3 / 2 : ℝ)) = (16 / 3 : ℝ) * τ ^ 2 by ring, sq_nonneg τ]
    · have hdiv := div_le_div_of_nonneg_left (sq_nonneg (sinTilt α)) (by norm_num : (0 : ℝ) < 3 / 2) hden
      linarith only [hdiv, sq_nonneg (sinTilt α)]
  have hbd : ∀ α, 0 ≤ hTauWeight τ α ∧ hTauWeight τ α ≤ 8 * τ ^ 2 := fun α => by
    by_cases h : 2 * τ ≤ sinTilt α
    · rw [hzero α h]; exact ⟨le_rfl, by positivity⟩
    · push Not at h
      unfold hTauWeight
      have h1η := (eta9_bounds (sinTilt α / (2 * τ))).1
      have hs := hsec_bd α h
      exact ⟨mul_nonneg (by linarith only [h1η.2]) hs.1,
        (mul_le_mul (by linarith only [h1η.1] : 1 - eta9 _ ≤ 1) hs.2.1 hs.1 zero_le_one).trans (by rw [one_mul])⟩
  have hη_lip : ∀ α β, |eta9 (sinTilt α / (2 * τ)) - eta9 (sinTilt β / (2 * τ))| ≤
      (5 / (2 * τ)) * angleDistC4 α β := fun α β => by
    calc |eta9 (sinTilt α / (2 * τ)) - eta9 (sinTilt β / (2 * τ))|
        ≤ 5 * |sinTilt α / (2 * τ) - sinTilt β / (2 * τ)| := abs_eta9_sub_le _ _
      _ = (5 / (2 * τ)) * |sinTilt α - sinTilt β| := by rw [← sub_div, abs_div, abs_of_pos (by positivity : (0 : ℝ) < 2 * τ)]; ring
      _ ≤ (5 / (2 * τ)) * angleDistC4 α β := mul_le_mul_of_nonneg_left (abs_sinTilt_sub_le α β) (by positivity)
  have hη1_of : ∀ α, 2 * τ ≤ sinTilt α → eta9 (sinTilt α / (2 * τ)) = 1 := fun α h => by
    unfold eta9; have h1 : 1 ≤ sinTilt α / (2 * τ) := (one_le_div (by positivity)).mpr h
    simp only [show ¬ sinTilt α / (2 * τ) ≤ 1 / 2 by linarith only [h1], h1, ↓reduceIte]
  have hC4 : IsC4TiltWeight (hTauWeight τ) (40 * τ) := by
    refine ⟨by positivity, ?_, fun α β => ?_⟩
    · unfold hTauWeight cosTilt sinTilt; simp
    · by_cases hα : 2 * τ ≤ sinTilt α
      · by_cases hβ : 2 * τ ≤ sinTilt β
        · rw [hzero α hα, hzero β hβ, sub_self, abs_zero]; exact mul_nonneg (by positivity) (angleDistC4_nonneg _ _)
        · push Not at hβ
          rw [hzero α hα, zero_sub, abs_neg]; unfold hTauWeight
          rw [abs_mul, show (1 : ℝ) - eta9 (sinTilt β / (2 * τ)) = eta9 (sinTilt α / (2 * τ)) - eta9 (sinTilt β / (2 * τ)) by rw [hη1_of α hα],
            abs_of_nonneg (hsec_bd β hβ).1]
          calc |eta9 (sinTilt α / (2 * τ)) - eta9 (sinTilt β / (2 * τ))| * (2 * (1 / cosTilt β - 1))
              ≤ ((5 / (2 * τ)) * angleDistC4 α β) * (8 * τ ^ 2) :=
                mul_le_mul (hη_lip α β) (hsec_bd β hβ).2.1 (hsec_bd β hβ).1 (mul_nonneg (by positivity) (angleDistC4_nonneg _ _))
            _ = 20 * τ * angleDistC4 α β := by field_simp [hτ0.ne']; ring
            _ ≤ 40 * τ * angleDistC4 α β := by nlinarith only [hτ0, angleDistC4_nonneg α β]
      · push Not at hα
        by_cases hβ : 2 * τ ≤ sinTilt β
        · rw [hzero β hβ, sub_zero]; unfold hTauWeight
          rw [abs_mul, show (1 : ℝ) - eta9 (sinTilt α / (2 * τ)) = eta9 (sinTilt β / (2 * τ)) - eta9 (sinTilt α / (2 * τ)) by rw [hη1_of β hβ],
            abs_sub_comm, abs_of_nonneg (hsec_bd α hα).1]
          calc |eta9 (sinTilt α / (2 * τ)) - eta9 (sinTilt β / (2 * τ))| * (2 * (1 / cosTilt α - 1))
              ≤ ((5 / (2 * τ)) * angleDistC4 α β) * (8 * τ ^ 2) :=
                mul_le_mul (hη_lip α β) (hsec_bd α hα).2.1 (hsec_bd α hα).1 (mul_nonneg (by positivity) (angleDistC4_nonneg _ _))
            _ = 20 * τ * angleDistC4 α β := by field_simp [hτ0.ne']; ring
            _ ≤ 40 * τ * angleDistC4 α β := by nlinarith only [hτ0, angleDistC4_nonneg α β]
        · push Not at hβ
          have hcα := cosTilt_ge_of_sinTilt_le (α := α) (by linarith only [hα, hτ1])
          have hcβ := cosTilt_ge_of_sinTilt_le (α := β) (by linarith only [hβ, hτ1])
          have hsqα := cosTilt_sq_add_sinTilt_sq α
          have hsqβ := cosTilt_sq_add_sinTilt_sq β
          have hsec_lip : |2 * (1 / cosTilt α - 1) - 2 * (1 / cosTilt β - 1)| ≤ 10 * τ * angleDistC4 α β := by
            have hdiff : 2 * (1 / cosTilt α - 1) - 2 * (1 / cosTilt β - 1) =
                2 * ((sinTilt α + sinTilt β) * (sinTilt α - sinTilt β)) /
                (cosTilt α * cosTilt β * (cosTilt α + cosTilt β)) := by
              field_simp [show cosTilt α ≠ 0 by linarith only [hcα], show cosTilt β ≠ 0 by linarith only [hcβ],
                show cosTilt α + cosTilt β ≠ 0 by linarith only [hcα, hcβ]]
              nlinarith only [hsqα, hsqβ]
            have hden_pos : 0 < cosTilt α * cosTilt β * (cosTilt α + cosTilt β) :=
              mul_pos (mul_pos (by linarith only [hcα]) (by linarith only [hcβ])) (by linarith only [hcα, hcβ])
            rw [hdiff, abs_div, abs_mul, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2),
              abs_of_nonneg (add_nonneg (sinTilt_bounds α).1 (sinTilt_bounds β).1),
              abs_of_pos hden_pos]
            have hden : (3 / 2 : ℝ) ≤ cosTilt α * cosTilt β * (cosTilt α + cosTilt β) := by
              have hp : (15 / 16 : ℝ) * (15 / 16) ≤ cosTilt α * cosTilt β := by nlinarith only [hcα, hcβ]
              nlinarith only [hp, hcα, hcβ]
            have hnum : 2 * ((sinTilt α + sinTilt β) * |sinTilt α - sinTilt β|) ≤ 8 * τ * angleDistC4 α β := by
              have h1 := mul_le_mul (by linarith only [hα, hβ] : sinTilt α + sinTilt β ≤ 4 * τ)
                (abs_sinTilt_sub_le α β) (abs_nonneg _) (by positivity)
              linarith only [h1]
            calc _ ≤ (8 * τ * angleDistC4 α β) / (3 / 2 : ℝ) :=
                  div_le_div₀ (by have := angleDistC4_nonneg α β; positivity) hnum (by norm_num) hden
              _ = (16 / 3 : ℝ) * τ * angleDistC4 α β := by ring
              _ ≤ 10 * τ * angleDistC4 α β := by nlinarith only [hτ0, angleDistC4_nonneg α β]
          have hsplit : hTauWeight τ α - hTauWeight τ β =
              (eta9 (sinTilt β / (2 * τ)) - eta9 (sinTilt α / (2 * τ))) * (2 * (1 / cosTilt α - 1)) +
              (1 - eta9 (sinTilt β / (2 * τ))) * (2 * (1 / cosTilt α - 1) - 2 * (1 / cosTilt β - 1)) := by
            unfold hTauWeight; ring
          rw [hsplit]
          have ht1 : |(eta9 (sinTilt β / (2 * τ)) - eta9 (sinTilt α / (2 * τ))) * (2 * (1 / cosTilt α - 1))| ≤
              20 * τ * angleDistC4 α β := by
            rw [abs_mul, abs_sub_comm, abs_of_nonneg (hsec_bd α hα).1]
            calc _ ≤ ((5 / (2 * τ)) * angleDistC4 α β) * (8 * τ ^ 2) :=
                  mul_le_mul (hη_lip α β) (hsec_bd α hα).2.1 (hsec_bd α hα).1 (mul_nonneg (by positivity) (angleDistC4_nonneg _ _))
              _ = 20 * τ * angleDistC4 α β := by field_simp [hτ0.ne']; ring
          have ht2 : |(1 - eta9 (sinTilt β / (2 * τ))) * (2 * (1 / cosTilt α - 1) - 2 * (1 / cosTilt β - 1))| ≤
              10 * τ * angleDistC4 α β := by
            rw [abs_mul]
            have h1 : |1 - eta9 (sinTilt β / (2 * τ))| ≤ 1 := by
              have hb := (eta9_bounds (sinTilt β / (2 * τ))).1; rw [abs_of_nonneg (by linarith only [hb.2])]; linarith only [hb.1]
            exact (mul_le_mul h1 hsec_lip (abs_nonneg _) zero_le_one).trans (by rw [one_mul])
          exact (abs_add_le _ _).trans (by nlinarith only [ht1, ht2, hτ0, angleDistC4_nonneg α β])
  refine ⟨hC4, hbd, fun α => ?_, fun α hsin => ?_, hzero⟩
  · by_cases h : 2 * τ ≤ sinTilt α
    · rw [hzero α h]; positivity
    · push Not at h
      unfold hTauWeight
      have h1η := (eta9_bounds (sinTilt α / (2 * τ))).1
      have hs := hsec_bd α h
      exact (mul_le_mul (by linarith only [h1η.1] : 1 - eta9 _ ≤ 1) hs.2.2 hs.1 zero_le_one).trans (by rw [one_mul])
  · unfold hTauWeight eta9
    simp only [(div_le_iff₀ (by positivity)).mpr (by linarith only [hsin] : sinTilt α ≤ (1 / 2 : ℝ) * (2 * τ)),
      ↓reduceIte, sub_zero, one_mul]

/-! ## Section 2: General `C²` Bounds for `smoothTileField` and `vTauField` / `hTauField` -/

/-- Second partial derivative of `smoothTileField P w`. -/
def smoothTileField_d2 {L : ℝ} (P : Packing L) (w : ℝ → ℝ) (a b : Fin 2) (z : Fin 2 → ℝ) : ℝ :=
  ∑ q ∈ P.squares, w q.angle * ∫ y in q.openRegion, mol2D_d2 (1 / 20) a b (z - y)

/-- Smooth capped velocity field `v_τ := smoothTileField P (fTauWeight τ)` and its 1st/2nd derivatives. -/
def vTauField {L : ℝ} (P : Packing L) (τ : ℝ) : (Fin 2 → ℝ) → ℝ :=
  smoothTileField P (fTauWeight τ)

def vTauField_d1 {L : ℝ} (P : Packing L) (τ : ℝ) (a : Fin 2) : (Fin 2 → ℝ) → ℝ :=
  smoothTileField_d1 P (fTauWeight τ) a

def vTauField_d2 {L : ℝ} (P : Packing L) (τ : ℝ) (a b : Fin 2) : (Fin 2 → ℝ) → ℝ :=
  smoothTileField_d2 P (fTauWeight τ) a b

/-- Smooth capped secant-deficit field `h_τ := smoothTileField P (hTauWeight τ)` and its 1st derivative. -/
def hTauField {L : ℝ} (P : Packing L) (τ : ℝ) : (Fin 2 → ℝ) → ℝ :=
  smoothTileField P (hTauWeight τ)

def hTauField_d1 {L : ℝ} (P : Packing L) (τ : ℝ) (a : Fin 2) : (Fin 2 → ℝ) → ℝ :=
  smoothTileField_d1 P (hTauWeight τ) a

/-- Uniform `C²` bounds, compact support, differentiability, and inner-box identity for
`smoothTileField P w` whenever `|w q.angle| ≤ M_w` on all `q ∈ P.squares`. -/
theorem smoothTileField_general_C2 {L M_w : ℝ} (_hL : 0 < L) (hMw : 0 ≤ M_w)
    (P : Packing L) (w : ℝ → ℝ)
    (hw_bd : ∀ q ∈ P.squares, |w q.angle| ≤ M_w) :
    (Continuous (smoothTileField P w) ∧
      (∀ a, Continuous (smoothTileField_d1 P w a)) ∧
      (∀ a b, Continuous (smoothTileField_d2 P w a b))) ∧
    ((∀ x, L + 1 ≤ max |x 0| |x 1| → smoothTileField P w x = 0) ∧
      (∀ a x, L + 1 ≤ max |x 0| |x 1| → smoothTileField_d1 P w a x = 0)) ∧
    ((∀ x, |smoothTileField P w x| ≤ M_w) ∧
      (∀ a x, |smoothTileField_d1 P w a x| ≤ 20 * K1_mol2D * M_w) ∧
      (∀ a b x, |smoothTileField_d2 P w a b x| ≤ 400 * K2_mol2D * M_w)) ∧
    ((∀ a x, HasDerivAt (fun s : ℝ => smoothTileField P w (x + s • stdBasis2 a)) (smoothTileField_d1 P w a x) 0) ∧
      (∀ a b x, HasDerivAt (fun s : ℝ => smoothTileField_d1 P w a (x + s • stdBasis2 b)) (smoothTileField_d2 P w a b x) 0)) ∧
    (∀ q ∈ P.squares, ∀ x ∈ q.innerBox, smoothTileField P w x = w q.angle) := by
  have hreg := smoothTileField_regularity P w
  have hdisj_bound : ∀ (K : (Fin 2 → ℝ) → ℝ), Integrable K volume →
      ∀ x, |∑ q ∈ P.squares, w q.angle * ∫ y in q.openRegion, K (x - y)| ≤ M_w * ∫ z : Fin 2 → ℝ, |K z| := fun K hKi x => by
    have hsub_int : Integrable (fun y : Fin 2 → ℝ => |K (x - y)|) volume := hKi.abs.comp_sub_left x
    calc |∑ q ∈ P.squares, w q.angle * ∫ y in q.openRegion, K (x - y)|
        ≤ ∑ q ∈ P.squares, |w q.angle * ∫ y in q.openRegion, K (x - y)| := Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ q ∈ P.squares, M_w * ∫ y in q.openRegion, |K (x - y)| := by
          refine Finset.sum_le_sum fun q hq => ?_
          rw [abs_mul]; exact mul_le_mul (hw_bd q hq) abs_integral_le_integral_abs (abs_nonneg _) hMw
      _ = M_w * ∫ y in ⋃ q ∈ P.squares, q.openRegion, |K (x - y)| := by
          rw [← Finset.mul_sum, ← integral_biUnion_finset P.squares (fun q _ => q.openRegion_measurableSet)
            P.pairwiseDisjoint (fun q _ => hsub_int.integrableOn)]
      _ ≤ M_w * ∫ y : Fin 2 → ℝ, |K (x - y)| :=
          mul_le_mul_of_nonneg_left (setIntegral_le_integral hsub_int (Eventually.of_forall fun _ => abs_nonneg _)) hMw
      _ = M_w * ∫ z : Fin 2 → ℝ, |K z| := by rw [integral_sub_left_eq_self (fun z => |K z|) volume x]
  have hmol_int : Integrable (mol2D (1 / 20)) volume := by
    refine (mol2D_continuous (1 / 20)).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_univ_pi fun _ => isCompact_Icc (a := -(1 / 20 : ℝ)) (b := 1 / 20)) fun z hz => ?_)
    by_contra hnot; apply hz; rw [Set.mem_univ_pi] at hnot; push Not at hnot; rcases hnot with ⟨i, hi⟩
    rw [Set.mem_Icc, not_and_or, not_le, not_le] at hi
    refine mol2D_zero_of_normSq_ge (by norm_num) ?_
    fin_cases i
    · change z 0 < -(1 / 20 : ℝ) ∨ 1 / 20 < z 0 at hi; rcases hi with h | h <;> nlinarith only [h, sq_nonneg (z 1)]
    · change z 1 < -(1 / 20 : ℝ) ∨ 1 / 20 < z 1 at hi; rcases hi with h | h <;> nlinarith only [h, sq_nonneg (z 0)]
  have hfar : ∀ x : Fin 2 → ℝ, L + 1 ≤ max |x 0| |x 1| → ∀ q ∈ P.squares, ∀ y ∈ q.openRegion,
      (1 / 20 : ℝ) ^ 2 ≤ (x 0 - y 0) ^ 2 + (x 1 - y 1) ^ 2 := fun x hx q hq y hy => by
    rcases P.inBox q hq y hy with ⟨h0l, h0u, h1l, h1u⟩
    rcases le_max_iff.mp hx with hx0 | hx1
    · rcases le_abs.mp hx0 with h | h <;> nlinarith only [h, h0l, h0u, sq_nonneg (x 1 - y 1)]
    · rcases le_abs.mp hx1 with h | h <;> nlinarith only [h, h1l, h1u, sq_nonneg (x 0 - y 0)]
  refine ⟨⟨hreg.1, hreg.2.1, fun a b => by
      unfold smoothTileField_d2
      refine continuous_finset_sum_real _ fun q _ => continuous_const.mul
        (continuous_of_dominated (bound := fun _ => K2_mol2D / (Real.pi * (1 / 20 : ℝ) ^ 4))
          (fun z => ((mol2D_d2_props (by norm_num) a b).1.comp (continuous_const.sub continuous_id)).aestronglyMeasurable)
          (fun z => Eventually.of_forall fun y => by rw [Real.norm_eq_abs]; exact (mol2D_d2_props (by norm_num) a b).2.2.1 _)
          (integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top))
          (Eventually.of_forall fun y => (mol2D_d2_props (by norm_num) a b).1.comp (continuous_id.sub continuous_const)))⟩,
    ⟨fun x hx => by
        rw [smoothTileField_eq_sum]; refine Finset.sum_eq_zero fun q hq => ?_
        rw [setIntegral_eq_zero_of_forall_eq_zero fun y hy => mol2D_zero_of_normSq_ge (by norm_num) (hfar x hx q hq y hy), mul_zero],
      fun a x hx => by
        unfold smoothTileField_d1; refine Finset.sum_eq_zero fun q hq => ?_
        rw [setIntegral_eq_zero_of_forall_eq_zero fun y hy => (mol2D_d1_props (by norm_num) a).2.1 _ (hfar x hx q hq y hy), mul_zero]⟩,
    ⟨fun x => by
        rw [smoothTileField_eq_sum]; have h := hdisj_bound _ hmol_int x
        simp_rw [abs_of_nonneg (mol2D_nonneg (by norm_num : (0 : ℝ) < 1 / 20) _)] at h
        rwa [integral_mol2D (by norm_num : (0 : ℝ) < 1 / 20), mul_one] at h,
      fun a x => by
        unfold smoothTileField_d1
        have h := hdisj_bound _ (mol2D_d1_props (by norm_num : (0 : ℝ) < 1 / 20) a).2.2.2.1 x
        exact h.trans ((mul_le_mul_of_nonneg_left (mol2D_d1_props (by norm_num : (0 : ℝ) < 1 / 20) a).2.2.2.2 hMw).trans_eq (by ring)),
      fun a b x => by
        unfold smoothTileField_d2
        have h := hdisj_bound _ (mol2D_d2_props (by norm_num : (0 : ℝ) < 1 / 20) a b).2.2.2.1 x
        exact h.trans ((mul_le_mul_of_nonneg_left (mol2D_d2_props (by norm_num : (0 : ℝ) < 1 / 20) a b).2.2.2.2 hMw).trans_eq (by ring))⟩,
    ⟨hreg.2.2.1, fun a b x => by
        unfold smoothTileField_d1 smoothTileField_d2
        refine HasDerivAt.fun_sum fun q _ => HasDerivAt.const_mul (w q.angle) ?_
        have hp1 := mol2D_d1_props (by norm_num : (0 : ℝ) < 1 / 20) a
        have hp2 := mol2D_d2_props (by norm_num : (0 : ℝ) < 1 / 20) a b
        have hdom := hasDerivAt_integral_of_dominated_loc_of_deriv_le
          (μ := volume.restrict q.openRegion)
          (F := fun (s : ℝ) (y : Fin 2 → ℝ) => mol2D_d1 (1 / 20) a (x + s • stdBasis2 b - y))
          (F' := fun (s : ℝ) (y : Fin 2 → ℝ) => mol2D_d2 (1 / 20) a b (x + s • stdBasis2 b - y))
          (bound := fun _ => K2_mol2D / (Real.pi * (1 / 20 : ℝ) ^ 4))
          (Metric.ball_mem_nhds (0 : ℝ) one_pos)
          (Eventually.of_forall fun s => (hp1.1.comp (continuous_const.sub continuous_id)).aestronglyMeasurable)
          ((hp1.1.comp (continuous_const.sub continuous_id)).continuousOn.integrableOn_compact q.closedRegion_isCompact
            |>.mono_set q.openRegion_subset_closedRegion)
          (hp2.1.comp (continuous_const.sub continuous_id)).aestronglyMeasurable
          (Eventually.of_forall fun y s _ => by rw [Real.norm_eq_abs]; exact hp2.2.2.1 _)
          (integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top))
          (Eventually.of_forall fun y s _ => by
            have hd : HasDerivAt (fun s_1 : ℝ => mol2D_d1 (1 / 20) a (x + s • stdBasis2 b - y + s_1 • stdBasis2 b))
                (mol2D_d2 (1 / 20) a b (x + s • stdBasis2 b - y)) (s - s) := by
              simpa only [sub_self] using mol2D_d1_hasDerivAt_axis (by norm_num : (0 : ℝ) < 1 / 20) a b (x + s • stdBasis2 b - y)
            have hg : HasDerivAt (fun t : ℝ => t - s) 1 s := by simpa using (hasDerivAt_id' s).sub_const s
            have hcomp := HasDerivAt.comp (h := fun t : ℝ => t - s) s hd hg
            have hfn : (fun t : ℝ => mol2D_d1 (1 / 20) a (x + s • stdBasis2 b - y + (t - s) • stdBasis2 b)) =
                fun t => mol2D_d1 (1 / 20) a (x + t • stdBasis2 b - y) := by
              funext t; congr 1; ext i; simp only [Pi.add_apply, Pi.sub_apply, Pi.smul_apply, smul_eq_mul, stdBasis2]
              by_cases h : i = b <;> simp [h]; ring
            change HasDerivAt (fun t : ℝ => mol2D_d1 (1 / 20) a (x + s • stdBasis2 b - y + (t - s) • stdBasis2 b)) _ s at hcomp
            rw [hfn] at hcomp
            exact hcomp.congr_deriv (mul_one _))
        simpa using hdom.2⟩,
    fun q hq x hx => smoothTileField_eq_on_innerBox P w hq hx⟩

/-- Complete regularity, `L∞`/`L¹` bounds, and inner-box identities for `vTauField P τ` and
`hTauField P τ` at any `τ ∈ (0, 1/32]`. -/
theorem vTau_hTau_props {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) :
    let D := wastedArea P
    ((Continuous (vTauField P τ) ∧ (∀ a, Continuous (vTauField_d1 P τ a)) ∧
        (∀ a b, Continuous (vTauField_d2 P τ a b))) ∧
      (∀ x, L + 1 ≤ max |x 0| |x 1| → vTauField P τ x = 0) ∧
      (∀ a x, L + 1 ≤ max |x 0| |x 1| → vTauField_d1 P τ a x = 0) ∧
      (∀ x, |vTauField P τ x| ≤ 3 * τ) ∧
      (∀ a x, |vTauField_d1 P τ a x| ≤ 60 * K1_mol2D * τ) ∧
      (∀ a b x, |vTauField_d2 P τ a b x| ≤ 1200 * K2_mol2D * τ) ∧
      (∀ a x, HasDerivAt (fun s : ℝ => vTauField P τ (x + s • stdBasis2 a)) (vTauField_d1 P τ a x) 0) ∧
      (∀ a b x, HasDerivAt (fun s : ℝ => vTauField_d1 P τ a (x + s • stdBasis2 b)) (vTauField_d2 P τ a b x) 0) ∧
      (∀ a, Integrable (vTauField_d1 P τ a) volume ∧ ∫ x, |vTauField_d1 P τ a x| ≤ 12 * C_con * D) ∧
      (∀ q ∈ P.squares, sinTilt q.angle ≤ τ → ∀ x ∈ q.innerBox,
        vTauField P τ x = signedSin q.angle / cosTilt q.angle)) ∧
    ((Continuous (hTauField P τ) ∧ (∀ a, Continuous (hTauField_d1 P τ a))) ∧
      (∀ x, L + 1 ≤ max |x 0| |x 1| → hTauField P τ x = 0) ∧
      (∀ a x, L + 1 ≤ max |x 0| |x 1| → hTauField_d1 P τ a x = 0) ∧
      (∀ x, 0 ≤ hTauField P τ x ∧ hTauField P τ x ≤ 8 * τ ^ 2) ∧
      (∀ a x, HasDerivAt (fun s : ℝ => hTauField P τ (x + s • stdBasis2 a)) (hTauField_d1 P τ a x) 0) ∧
      (∀ a, Integrable (hTauField_d1 P τ a) volume ∧ ∫ x, |hTauField_d1 P τ a x| ≤ 40 * C_con * τ * D) ∧
      (Integrable (hTauField P τ) volume ∧
        ∫ x, hTauField P τ x ≤ 3 * ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ 2 * τ),
          (sinTilt q.angle) ^ 2 ∧
        ∫ x, hTauField P τ x ≤ 3 * C_sob * D ^ 2) ∧
      (∀ q ∈ P.squares, sinTilt q.angle ≤ τ → ∀ x ∈ q.innerBox,
        hTauField P τ x = 2 * (1 / cosTilt q.angle - 1))) := by
  intro D
  classical
  have hf := fTauWeight_isC4 hτ0 hτ1
  have hh := hTauWeight_isC4 hτ0 hτ1
  have hv_gen := smoothTileField_general_C2 hL (by positivity : 0 ≤ 3 * τ) P (fTauWeight τ)
    fun q _ => hf.2.1 q.angle
  have hh_gen := smoothTileField_general_C2 hL (by positivity : 0 ≤ 8 * τ ^ 2) P (hTauWeight τ)
    fun q _ => by have hb := hh.2.1 q.angle; rw [abs_of_nonneg hb.1]; exact hb.2
  have hv_cons := fun a => tilt_gradient_bound hL P (fTauWeight τ) hf.1 a
  have hh_cons := fun a => tilt_gradient_bound hL P (hTauWeight τ) hh.1 a
  have hh_nn : ∀ x, 0 ≤ hTauField P τ x := fun x => by
    unfold hTauField; rw [smoothTileField_eq_sum]
    exact Finset.sum_nonneg fun q _ => mul_nonneg (hh.2.1 q.angle).1
      (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => mol2D_nonneg (by norm_num) _)
  have hh_int : Integrable (hTauField P τ) volume := by
    refine hh_gen.1.1.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_univ_pi fun _ => isCompact_Icc (a := -(L + 1)) (b := L + 1)) fun x hx => ?_)
    by_contra hnot; apply hx; apply hh_gen.2.1.1
    rw [Set.mem_univ_pi] at hnot; push Not at hnot; rcases hnot with ⟨i, hi⟩
    rw [Set.mem_Icc, not_and_or, not_le, not_le] at hi
    fin_cases i
    · exact le_trans (by rcases hi with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_left _ _)
    · exact le_trans (by rcases hi with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_right _ _)
  have hh_L1 : ∫ x, hTauField P τ x = ∑ q ∈ P.squares, hTauWeight τ q.angle := by
    have hterm_int : ∀ q ∈ P.squares,
        Integrable (fun z : Fin 2 → ℝ => ∫ y in q.openRegion, mol2D (1 / 20) (z - y)) volume ∧
        ∫ z : Fin 2 → ℝ, ∫ y in q.openRegion, mol2D (1 / 20) (z - y) = 1 := fun q hq => by
      have hprod : Integrable (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => mol2D (1 / 20) (p.1 - p.2))
          (volume.prod (volume.restrict q.openRegion)) := by
        let Sx := Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-(L + 1)) (L + 1)
        have hcont : Continuous (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => mol2D (1 / 20) (p.1 - p.2)) :=
          (mol2D_continuous (1 / 20)).comp (continuous_fst.sub continuous_snd)
        have hcomp := (isCompact_univ_pi fun _ : Fin 2 => isCompact_Icc (a := -(L + 1)) (b := L + 1)).prod q.closedRegion_isCompact
        have hmeas : MeasurableSet (Sx ×ˢ q.openRegion) :=
          (MeasurableSet.univ_pi fun _ : Fin 2 => isClosed_Icc.measurableSet).prod q.openRegion_measurableSet
        have hi_on : IntegrableOn (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => mol2D (1 / 20) (p.1 - p.2))
            (Sx ×ˢ q.openRegion) (volume.prod (volume.restrict q.openRegion)) :=
          (hcont.continuousOn.integrableOn_compact hcomp).mono_set (Set.prod_mono subset_rfl q.openRegion_subset_closedRegion)
        refine (hi_on.integrable_indicator hmeas).congr ?_
        filter_upwards [Measure.quasiMeasurePreserving_snd.ae (ae_restrict_mem q.openRegion_measurableSet)] with p hpy
        by_cases hpx : p.1 ∈ Sx
        · rw [Set.indicator_of_mem (show p ∈ Sx ×ˢ q.openRegion from ⟨hpx, hpy⟩)]
        · rw [Set.indicator_of_notMem (show p ∉ Sx ×ˢ q.openRegion from fun h => hpx h.1)]
          dsimp only [Sx] at hpx; rw [Set.mem_univ_pi] at hpx; push Not at hpx; rcases hpx with ⟨a, ha⟩
          rw [Set.mem_Icc, not_and_or, not_le, not_le] at ha
          rcases P.inBox q hq p.2 hpy with ⟨h0l, h0u, h1l, h1u⟩
          have hge : (1 / 20 : ℝ) ^ 2 ≤ (p.1 0 - p.2 0) ^ 2 + (p.1 1 - p.2 1) ^ 2 := by
            fin_cases a
            · change p.1 0 < -(L + 1) ∨ L + 1 < p.1 0 at ha; rcases ha with h | h <;> nlinarith only [h, h0l, h0u, sq_nonneg (p.1 1 - p.2 1)]
            · change p.1 1 < -(L + 1) ∨ L + 1 < p.1 1 at ha; rcases ha with h | h <;> nlinarith only [h, h1l, h1u, sq_nonneg (p.1 0 - p.2 0)]
          exact (mol2D_zero_of_normSq_ge (by norm_num) hge).symm
      refine ⟨hprod.integral_prod_left, ?_⟩
      rw [integral_integral_swap hprod]
      have hinner : ∀ y : Fin 2 → ℝ, ∫ z : Fin 2 → ℝ, mol2D (1 / 20) (z - y) = 1 := fun y => by
        rw [integral_sub_right_eq_self (mol2D (1 / 20)) y, integral_mol2D (by norm_num)]
      simp_rw [hinner]
      rw [setIntegral_const, Measure.real, q.volume_openRegion, ENNReal.toReal_one, smul_eq_mul, mul_one]
    rw [show hTauField P τ = fun z => ∑ q ∈ P.squares, hTauWeight τ q.angle *
        ∫ y in q.openRegion, mol2D (1 / 20) (z - y) from funext (smoothTileField_eq_sum P (hTauWeight τ)),
      integral_finset_sum_real P.squares (fun q hq => (hterm_int q hq).1.const_mul _)]
    refine Finset.sum_congr rfl fun q hq => by rw [integral_const_mul, (hterm_int q hq).2, mul_one]
  have hh_sum_le : ∑ q ∈ P.squares, hTauWeight τ q.angle ≤
      3 * ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ 2 * τ), (sinTilt q.angle) ^ 2 := by
    rw [Finset.mul_sum, ← Finset.sum_filter_add_sum_filter_not P.squares (fun q => sinTilt q.angle ≤ 2 * τ)]
    have hzero : ∑ q ∈ P.squares.filter (fun q => ¬ sinTilt q.angle ≤ 2 * τ), hTauWeight τ q.angle = 0 :=
      Finset.sum_eq_zero fun q hq => hh.2.2.2.2 q.angle (le_of_lt (lt_of_not_ge (Finset.mem_filter.mp hq).2))
    rw [hzero, add_zero]
    exact Finset.sum_le_sum fun q _ => hh.2.2.1 q.angle
  have hh_sob : 3 * ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ 2 * τ), (sinTilt q.angle) ^ 2 ≤
      3 * C_sob * D ^ 2 := by
    have hsub := Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset (fun q : UnitSquare => sinTilt q.angle ≤ 2 * τ) P.squares)
      fun q _ _ => sq_nonneg (sinTilt q.angle)
    have hser := tilt_energy_bound hL P
    linarith only [hsub, hser]
  refine ⟨⟨hv_gen.1, hv_gen.2.1.1, hv_gen.2.1.2, hv_gen.2.2.1.1,
      fun a x => (hv_gen.2.2.1.2.1 a x).trans_eq (by ring),
      fun a b x => (hv_gen.2.2.1.2.2 a b x).trans_eq (by ring),
      hv_gen.2.2.2.1.1, hv_gen.2.2.2.1.2,
      fun a => ⟨(hv_cons a).2.1, (hv_cons a).2.2.trans_eq (by ring)⟩,
      fun q hq hsin x hx => (hv_gen.2.2.2.2 q hq x hx).trans (hf.2.2.1 _ hsin)⟩,
    ⟨⟨hh_gen.1.1, hh_gen.1.2.1⟩, hh_gen.2.1.1, hh_gen.2.1.2,
      fun x => ⟨hh_nn x, (le_abs_self _).trans (hh_gen.2.2.1.1 x)⟩,
      hh_gen.2.2.2.1.1,
      fun a => ⟨(hh_cons a).2.1, (hh_cons a).2.2.trans_eq (by ring)⟩,
      ⟨hh_int, hh_L1 ▸ hh_sum_le, (hh_L1 ▸ hh_sum_le).trans hh_sob⟩,
      fun q hq hsin x hx => (hh_gen.2.2.2.2 q hq x hx).trans (hh.2.2.2.1 _ hsin)⟩⟩

/-! ## Section 3: Exact Axial Phase Fields `uHoriz` and `uVert` -/

/-- Complex phase jump of a single square `q` relative to the horizontal carrier `e^{2πi x₀}`
(vanishing on both vertical edges `canonLocal 0 = ±1/2`). -/
def sqHorizJump (q : UnitSquare) (x : Fin 2 → ℝ) : ℂ :=
  q.openRegion.indicator (fun z =>
    Complex.exp (2 * Real.pi * (z 0 - q.canonLocal z 0 - 1 / 2) * Complex.I) -
    Complex.exp (2 * Real.pi * z 0 * Complex.I)) x

/-- Complex phase jump of a single square `q` relative to the vertical carrier `e^{2πi x₁}`
(vanishing on both horizontal edges `canonLocal 1 = ±1/2`). -/
def sqVertJump (q : UnitSquare) (x : Fin 2 → ℝ) : ℂ :=
  q.openRegion.indicator (fun z =>
    Complex.exp (2 * Real.pi * (z 1 - q.canonLocal z 1 - 1 / 2) * Complex.I) -
    Complex.exp (2 * Real.pi * z 1 * Complex.I)) x

/-- Global horizontal axial phase field `uHoriz P` (`‖uHoriz P x‖ = 1` everywhere). -/
def uHoriz {L : ℝ} (P : Packing L) (x : Fin 2 → ℝ) : ℂ :=
  1 + ({z : Fin 2 → ℝ | 0 ≤ z 0 ∧ 0 ≤ z 1 ∧ z 1 ≤ L}).indicator
        (fun z => Complex.exp (2 * Real.pi * z 0 * Complex.I) - 1) x +
      ∑ q ∈ P.squares, sqHorizJump q x

/-- Global vertical axial phase field `uVert P` (`‖uVert P x‖ = 1` everywhere). -/
def uVert {L : ℝ} (P : Packing L) (x : Fin 2 → ℝ) : ℂ :=
  1 + ({z : Fin 2 → ℝ | 0 ≤ z 1 ∧ 0 ≤ z 0 ∧ z 0 ≤ L}).indicator
        (fun z => Complex.exp (2 * Real.pi * z 1 * Complex.I) - 1) x +
      ∑ q ∈ P.squares, sqVertJump q x

theorem uHoriz_uVert_props {L : ℝ} (P : Packing L) :
    (∀ x, ‖uHoriz P x‖ = 1 ∧ ‖uVert P x‖ = 1) ∧
    (∀ x, x 0 < 0 → uHoriz P x = 1) ∧
    (∀ x, x 1 < 0 → uVert P x = 1) ∧
    (∀ q ∈ P.squares, ∀ x ∈ q.openRegion,
      uHoriz P x = Complex.exp (2 * Real.pi * (x 0 - q.canonLocal x 0 - 1 / 2) * Complex.I) ∧
      uVert P x = Complex.exp (2 * Real.pi * (x 1 - q.canonLocal x 1 - 1 / 2) * Complex.I)) ∧
    (∀ q ∈ P.squares,
      uHoriz P q.center = Complex.exp (2 * Real.pi * (q.center 0 - 1 / 2) * Complex.I) ∧
      uVert P q.center = Complex.exp (2 * Real.pi * (q.center 1 - 1 / 2) * Complex.I) ∧
      uHoriz P q.center * uVert P q.center =
        Complex.exp (2 * Real.pi * (q.center 0 + q.center 1) * Complex.I)) := by
  have hnorm_e : ∀ t : ℝ, ‖Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I)‖ = 1 := fun t => by
    have h : (2 * Real.pi * (t : ℂ) * Complex.I : ℂ) = ((2 * Real.pi * t : ℝ) : ℂ) * Complex.I := by push_cast; ring
    rw [h, Complex.norm_exp_ofReal_mul_I]
  have hon_cube : ∀ q ∈ P.squares, ∀ x ∈ q.openRegion,
      uHoriz P x = Complex.exp (2 * Real.pi * (x 0 - q.canonLocal x 0 - 1 / 2) * Complex.I) ∧
      uVert P x = Complex.exp (2 * Real.pi * (x 1 - q.canonLocal x 1 - 1 / 2) * Complex.I) := fun q hq x hx => by
    rcases P.inBox q hq x hx with ⟨h0l, h0u, h1l, h1u⟩
    have hother : ∀ q' ∈ P.squares, q' ≠ q → x ∉ q'.openRegion := fun q' hq' hne hxq' =>
      Set.disjoint_left.mp (P.pairwiseDisjoint hq' hq hne) hxq' hx
    constructor
    · unfold uHoriz
      rw [Set.indicator_of_mem (show x ∈ {z : Fin 2 → ℝ | 0 ≤ z 0 ∧ 0 ≤ z 1 ∧ z 1 ≤ L} from ⟨h0l, h1l, h1u⟩),
        Finset.sum_eq_single q (fun q' hq' hne => by unfold sqHorizJump; exact Set.indicator_of_notMem (hother q' hq' hne) _) (fun h => absurd hq h)]
      unfold sqHorizJump; rw [Set.indicator_of_mem hx]; ring
    · unfold uVert
      rw [Set.indicator_of_mem (show x ∈ {z : Fin 2 → ℝ | 0 ≤ z 1 ∧ 0 ≤ z 0 ∧ z 0 ≤ L} from ⟨h1l, h0l, h0u⟩),
        Finset.sum_eq_single q (fun q' hq' hne => by unfold sqVertJump; exact Set.indicator_of_notMem (hother q' hq' hne) _) (fun h => absurd hq h)]
      unfold sqVertJump; rw [Set.indicator_of_mem hx]; ring
  refine ⟨fun x => ?_, fun x hx => ?_, fun x hx => ?_, hon_cube, fun q hq => ?_⟩
  · by_cases hex : ∃ q ∈ P.squares, x ∈ q.openRegion
    · rcases hex with ⟨q, hq, hx⟩
      rcases hon_cube q hq x hx with ⟨h1, h2⟩
      have h1' : uHoriz P x = Complex.exp (2 * Real.pi * ((x 0 - q.canonLocal x 0 - 1 / 2 : ℝ) : ℂ) * Complex.I) := by
        rw [h1]; push_cast; rfl
      have h2' : uVert P x = Complex.exp (2 * Real.pi * ((x 1 - q.canonLocal x 1 - 1 / 2 : ℝ) : ℂ) * Complex.I) := by
        rw [h2]; push_cast; rfl
      rw [h1', h2']; exact ⟨hnorm_e _, hnorm_e _⟩
    · push Not at hex
      have hzh : ∑ q ∈ P.squares, sqHorizJump q x = 0 :=
        Finset.sum_eq_zero fun q hq => by unfold sqHorizJump; exact Set.indicator_of_notMem (hex q hq) _
      have hzv : ∑ q ∈ P.squares, sqVertJump q x = 0 :=
        Finset.sum_eq_zero fun q hq => by unfold sqVertJump; exact Set.indicator_of_notMem (hex q hq) _
      unfold uHoriz uVert; rw [hzh, hzv, add_zero, add_zero]
      constructor
      · by_cases hm : x ∈ {z : Fin 2 → ℝ | 0 ≤ z 0 ∧ 0 ≤ z 1 ∧ z 1 ≤ L}
        · rw [Set.indicator_of_mem hm, add_sub_cancel]; exact hnorm_e _
        · rw [Set.indicator_of_notMem hm, add_zero, norm_one]
      · by_cases hm : x ∈ {z : Fin 2 → ℝ | 0 ≤ z 1 ∧ 0 ≤ z 0 ∧ z 0 ≤ L}
        · rw [Set.indicator_of_mem hm, add_sub_cancel]; exact hnorm_e _
        · rw [Set.indicator_of_notMem hm, add_zero, norm_one]
  · unfold uHoriz
    have hnot_s : x ∉ {z : Fin 2 → ℝ | 0 ≤ z 0 ∧ 0 ≤ z 1 ∧ z 1 ≤ L} := fun h => not_le.mpr hx h.1
    have hnot_c : ∀ q ∈ P.squares, x ∉ q.openRegion := fun q hq hi => not_le.mpr hx (P.inBox q hq x hi).1
    rw [Set.indicator_of_notMem hnot_s,
      Finset.sum_eq_zero fun q hq => by unfold sqHorizJump; exact Set.indicator_of_notMem (hnot_c q hq) _,
      add_zero, add_zero]
  · unfold uVert
    have hnot_s : x ∉ {z : Fin 2 → ℝ | 0 ≤ z 1 ∧ 0 ≤ z 0 ∧ z 0 ≤ L} := fun h => not_le.mpr hx h.1
    have hnot_c : ∀ q ∈ P.squares, x ∉ q.openRegion := fun q hq hi => not_le.mpr hx (P.inBox q hq x hi).2.2.1
    rw [Set.indicator_of_notMem hnot_s,
      Finset.sum_eq_zero fun q hq => by unfold sqVertJump; exact Set.indicator_of_notMem (hnot_c q hq) _,
      add_zero, add_zero]
  · have hc_in : q.center ∈ q.openRegion := by
      change |Real.cos q.angle * (q.center 0 - q.center 0) + Real.sin q.angle * (q.center 1 - q.center 1)| < 1 / 2 ∧
        |-Real.sin q.angle * (q.center 0 - q.center 0) + Real.cos q.angle * (q.center 1 - q.center 1)| < 1 / 2
      simp
    have hloc0 : q.canonLocal q.center 0 = 0 := by unfold UnitSquare.canonLocal; simp [vec2]
    have hloc1 : q.canonLocal q.center 1 = 0 := by unfold UnitSquare.canonLocal; simp [vec2]
    rcases hon_cube q hq q.center hc_in with ⟨h1, h2⟩
    rw [hloc0, Complex.ofReal_zero, sub_zero] at h1; rw [hloc1, Complex.ofReal_zero, sub_zero] at h2
    refine ⟨h1, h2, ?_⟩
    rw [h1, h2, ← Complex.exp_add]
    have hper : 2 * Real.pi * ((q.center 0 : ℂ) - 1 / 2) * Complex.I +
        2 * Real.pi * ((q.center 1 : ℂ) - 1 / 2) * Complex.I =
        2 * Real.pi * ((q.center 0 : ℂ) + (q.center 1 : ℂ)) * Complex.I + (-2 * Real.pi * Complex.I) := by
      ring
    rw [hper, Complex.exp_add]
    have he1 : Complex.exp (-2 * Real.pi * Complex.I) = 1 := by
      rw [show (-2 * Real.pi * Complex.I : ℂ) = -(2 * Real.pi * Complex.I) by ring, Complex.exp_neg,
        Complex.exp_two_pi_mul_I, inv_one]
    rw [he1, mul_one]

/-! ## Section 4: Global 1D Scalar Characteristic Flow ODE Engine -/

/-- Pointwise Picard iteration sequence for `Y'(t) = w t (Y t)`, `Y(t₀) = y₀`. -/
def picardSeq (w : ℝ → ℝ → ℝ) (t₀ y₀ : ℝ) : ℕ → ℝ → ℝ
  | 0 => fun _ => y₀
  | n + 1 => fun t => y₀ + ∫ s in t₀..t, w s (picardSeq w t₀ y₀ n s)

/-- Global 1D characteristic flow `flow1D w t₀ t y₀`, defined as the pointwise Picard limit. -/
def flow1D (w : ℝ → ℝ → ℝ) (t₀ t y₀ : ℝ) : ℝ :=
  limUnder atTop (fun n => picardSeq w t₀ y₀ n t)

/-- Variational exponential Jacobian `J(t; y₀) = exp(∫_{t₀}^t w_y(s, Y(s; y₀)) ds) > 0`. -/
def flow1DJac (w w_y : ℝ → ℝ → ℝ) (t₀ t y₀ : ℝ) : ℝ :=
  Real.exp (∫ s in t₀..t, w_y s (flow1D w t₀ s y₀))

/-- Helper: exact integral of `|s - t₀|^k` from `t₀` to `t` for both signs of `t - t₀`. -/
private theorem abs_intervalIntegral_abs_sub_pow (t₀ t : ℝ) (k : ℕ) :
    |∫ s in t₀..t, |s - t₀| ^ k| = |t - t₀| ^ (k + 1) / ((k + 1 : ℕ) : ℝ) := by
  have hk_pos : (0 : ℝ) < ((k + 1 : ℕ) : ℝ) := Nat.cast_pos.mpr (Nat.succ_pos k)
  rcases le_total t₀ t with hle | hle
  · have hcongr : ∫ s in t₀..t, |s - t₀| ^ k = ∫ s in t₀..t, (s - t₀) ^ k :=
      intervalIntegral.integral_congr fun s hs => by
        rw [Set.uIcc_of_le hle] at hs; rw [abs_of_nonneg (sub_nonneg.mpr hs.1)]
    rw [hcongr]
    have hF : ∀ s ∈ Set.uIcc t₀ t, HasDerivAt (fun u : ℝ => (u - t₀) ^ (k + 1) / ((k + 1 : ℕ) : ℝ))
        ((s - t₀) ^ k) s := fun s _ => by
      have h1 := ((hasDerivAt_pow (k + 1) (s - t₀)).comp s ((hasDerivAt_id' s).sub_const t₀)).div_const ((k + 1 : ℕ) : ℝ)
      exact h1.congr_deriv (by rw [mul_one, Nat.add_sub_cancel]; field_simp [hk_pos.ne'])
    rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hF (((continuous_id.sub continuous_const).pow k).intervalIntegrable t₀ t),
      sub_self, zero_pow (Nat.succ_ne_zero k), zero_div, sub_zero, abs_of_nonneg (sub_nonneg.mpr hle),
      abs_of_nonneg (div_nonneg (pow_nonneg (sub_nonneg.mpr hle) _) hk_pos.le)]
  · rw [intervalIntegral.integral_symm, abs_neg]
    have hcongr : ∫ s in t..t₀, |s - t₀| ^ k = ∫ s in t..t₀, (t₀ - s) ^ k :=
      intervalIntegral.integral_congr fun s hs => by
        rw [Set.uIcc_of_le hle] at hs; rw [abs_sub_comm, abs_of_nonneg (sub_nonneg.mpr hs.2)]
    rw [hcongr]
    have hF : ∀ s ∈ Set.uIcc t t₀, HasDerivAt (fun u : ℝ => -((t₀ - u) ^ (k + 1) / ((k + 1 : ℕ) : ℝ)))
        ((t₀ - s) ^ k) s := fun s _ => by
      have h1 := (((hasDerivAt_pow (k + 1) (t₀ - s)).comp s ((hasDerivAt_const s t₀).sub (hasDerivAt_id' s))).div_const ((k + 1 : ℕ) : ℝ)).neg
      exact h1.congr_deriv (by rw [zero_sub, Nat.add_sub_cancel]; field_simp [hk_pos.ne'])
    rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hF (((continuous_const.sub continuous_id).pow k).intervalIntegrable t t₀),
      sub_self, zero_pow (Nat.succ_ne_zero k), zero_div, neg_zero, zero_sub, neg_neg,
      abs_sub_comm, abs_of_nonneg (sub_nonneg.mpr hle),
      abs_of_nonneg (div_nonneg (pow_nonneg (sub_nonneg.mpr hle) _) hk_pos.le)]

/-- Helper: `|∫ s in a..b, f s| ≤ |∫ s in a..b, g s|` whenever `|f s| ≤ g s` on `uIcc a b`. -/
theorem abs_intervalIntegral_le_of_abs_le {a b : ℝ} {f g : ℝ → ℝ}
    (hf : IntervalIntegrable f volume a b) (hg : IntervalIntegrable g volume a b)
    (hle : ∀ s ∈ Set.uIcc a b, |f s| ≤ g s) :
    |∫ s in a..b, f s| ≤ |∫ s in a..b, g s| := by
  have hg_nn : ∀ s ∈ Set.uIcc a b, 0 ≤ g s := fun s hs => (abs_nonneg _).trans (hle s hs)
  rcases le_total a b with hab | hab
  · have h1 := intervalIntegral.abs_integral_le_integral_abs (μ := volume) hab (f := f)
    have h2 : ∫ s in a..b, |f s| ≤ ∫ s in a..b, g s :=
      intervalIntegral.integral_mono_on hab hf.abs hg fun s hs => hle s (by rwa [Set.uIcc_of_le hab])
    have h3 : 0 ≤ ∫ s in a..b, g s :=
      intervalIntegral.integral_nonneg hab fun s hs => hg_nn s (by rwa [Set.uIcc_of_le hab])
    rw [abs_of_nonneg h3]; exact h1.trans h2
  · rw [intervalIntegral.integral_symm b a, intervalIntegral.integral_symm b a, abs_neg, abs_neg]
    have h1 := intervalIntegral.abs_integral_le_integral_abs (μ := volume) hab (f := f)
    have h2 : ∫ s in b..a, |f s| ≤ ∫ s in b..a, g s :=
      intervalIntegral.integral_mono_on hab hf.symm.abs hg.symm fun s hs => hle s (by rwa [Set.uIcc_of_ge hab])
    have h3 : 0 ≤ ∫ s in b..a, g s :=
      intervalIntegral.integral_nonneg hab fun s hs => hg_nn s (by rwa [Set.uIcc_of_ge hab])
    rw [abs_of_nonneg h3]; exact h1.trans h2

/-- Inductive Picard continuity and factorial step bound. -/
theorem picardSeq_step_bound {w : ℝ → ℝ → ℝ} {M₀ M₁ : ℝ}
    (hw_cont : Continuous (Function.uncurry w)) (hM₀ : 0 ≤ M₀) (hM₁ : 0 ≤ M₁)
    (hw_bd : ∀ t y, |w t y| ≤ M₀) (hw_lip : ∀ t y₁ y₂, |w t y₁ - w t y₂| ≤ M₁ * |y₁ - y₂|)
    (t₀ y₀ : ℝ) :
    ∀ n : ℕ, Continuous (picardSeq w t₀ y₀ n) ∧
      ∀ t : ℝ, |picardSeq w t₀ y₀ (n + 1) t - picardSeq w t₀ y₀ n t| ≤
        M₀ * M₁ ^ n * |t - t₀| ^ (n + 1) / ((n + 1).factorial : ℝ) := by
  intro n
  induction n with
  | zero =>
    refine ⟨continuous_const, fun t => ?_⟩
    dsimp only [picardSeq]
    rw [add_sub_cancel_left, pow_zero, mul_one, pow_one, Nat.factorial_one, Nat.cast_one, div_one]
    have hcont : Continuous (fun s : ℝ => w s y₀) := hw_cont.comp (continuous_id.prodMk continuous_const)
    have h1 := abs_intervalIntegral_le_of_abs_le (hcont.intervalIntegrable t₀ t)
      (intervalIntegrable_const (c := M₀)) fun s _ => hw_bd s y₀
    rw [intervalIntegral.integral_const, smul_eq_mul, abs_mul, abs_of_nonneg hM₀, mul_comm] at h1
    exact h1
  | succ n ihn =>
    have hcn1 : Continuous (picardSeq w t₀ y₀ (n + 1)) := by
      have hcomp : Continuous (fun s => w s (picardSeq w t₀ y₀ n s)) :=
        hw_cont.comp (continuous_id.prodMk ihn.1)
      exact continuous_const.add (intervalIntegral.continuous_primitive (fun a b => hcomp.intervalIntegrable a b) t₀)
    refine ⟨hcn1, fun t => ?_⟩
    change |(y₀ + ∫ s in t₀..t, w s (picardSeq w t₀ y₀ (n + 1) s)) -
      (y₀ + ∫ s in t₀..t, w s (picardSeq w t₀ y₀ n s))| ≤ _
    have hcA : Continuous (fun s => w s (picardSeq w t₀ y₀ (n + 1) s)) :=
      hw_cont.comp (continuous_id.prodMk hcn1)
    have hcB : Continuous (fun s => w s (picardSeq w t₀ y₀ n s)) :=
      hw_cont.comp (continuous_id.prodMk ihn.1)
    have hsub : (y₀ + ∫ s in t₀..t, w s (picardSeq w t₀ y₀ (n + 1) s)) -
        (y₀ + ∫ s in t₀..t, w s (picardSeq w t₀ y₀ n s)) =
        ∫ s in t₀..t, (w s (picardSeq w t₀ y₀ (n + 1) s) - w s (picardSeq w t₀ y₀ n s)) := by
      rw [add_sub_add_left_eq_sub, ← intervalIntegral.integral_sub (hcA.intervalIntegrable t₀ t) (hcB.intervalIntegrable t₀ t)]
    rw [hsub]
    let C : ℝ := M₀ * M₁ ^ (n + 1) / ((n + 1).factorial : ℝ)
    have hC_nn : 0 ≤ C := by dsimp only [C]; positivity
    have hbound : ∀ s ∈ Set.uIcc t₀ t,
        |w s (picardSeq w t₀ y₀ (n + 1) s) - w s (picardSeq w t₀ y₀ n s)| ≤ C * |s - t₀| ^ (n + 1) := fun s _ => by
      calc |w s (picardSeq w t₀ y₀ (n + 1) s) - w s (picardSeq w t₀ y₀ n s)|
          ≤ M₁ * |picardSeq w t₀ y₀ (n + 1) s - picardSeq w t₀ y₀ n s| := hw_lip s _ _
        _ ≤ M₁ * (M₀ * M₁ ^ n * |s - t₀| ^ (n + 1) / ((n + 1).factorial : ℝ)) :=
            mul_le_mul_of_nonneg_left (ihn.2 s) hM₁
        _ = C * |s - t₀| ^ (n + 1) := by dsimp only [C]; rw [pow_succ]; ring
    have hint_rhs : IntervalIntegrable (fun s : ℝ => C * |s - t₀| ^ (n + 1)) volume t₀ t :=
      (continuous_const.mul ((continuous_id.sub continuous_const).abs.pow (n + 1))).intervalIntegrable t₀ t
    have hle := abs_intervalIntegral_le_of_abs_le ((hcA.sub hcB).intervalIntegrable t₀ t) hint_rhs hbound
    rw [intervalIntegral.integral_const_mul, abs_mul, abs_of_nonneg hC_nn,
      abs_intervalIntegral_abs_sub_pow t₀ t (n + 1)] at hle
    refine hle.trans_eq ?_
    dsimp only [C]
    rw [Nat.factorial_succ (n + 1), Nat.cast_mul]
    have h1 : (((n + 1).factorial : ℕ) : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.factorial_ne_zero _)
    have h2 : (((n + 2 : ℕ) : ℝ)) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.succ_ne_zero _)
    field_simp [h1, h2]

/-- Global existence, integral equation, continuity, and ODE `HasDerivAt` for `flow1D`. -/
theorem flow1D_ode {w : ℝ → ℝ → ℝ} {M₀ M₁ : ℝ}
    (hw_cont : Continuous (Function.uncurry w)) (hM₀ : 0 ≤ M₀) (hM₁ : 0 ≤ M₁)
    (hw_bd : ∀ t y, |w t y| ≤ M₀) (hw_lip : ∀ t y₁ y₂, |w t y₁ - w t y₂| ≤ M₁ * |y₁ - y₂|)
    (t₀ y₀ : ℝ) :
    (∀ t, Tendsto (fun n => picardSeq w t₀ y₀ n t) atTop (𝓝 (flow1D w t₀ t y₀))) ∧
    (∀ t, flow1D w t₀ t y₀ = y₀ + ∫ s in t₀..t, w s (flow1D w t₀ s y₀)) ∧
    flow1D w t₀ t₀ y₀ = y₀ ∧
    (∀ t₁ t₂, |flow1D w t₀ t₁ y₀ - flow1D w t₀ t₂ y₀| ≤ M₀ * |t₁ - t₂|) ∧
    Continuous (fun t => flow1D w t₀ t y₀) ∧
    (∀ t, HasDerivAt (fun s => flow1D w t₀ s y₀) (w t (flow1D w t₀ t y₀)) t) := by
  have hstep := picardSeq_step_bound hw_cont hM₀ hM₁ hw_bd hw_lip t₀ y₀
  have htend : ∀ t, Tendsto (fun n => picardSeq w t₀ y₀ n t) atTop (𝓝 (flow1D w t₀ t y₀)) := fun t => by
    have hsum : Summable (fun n : ℕ => dist (picardSeq w t₀ y₀ n t) (picardSeq w t₀ y₀ (n + 1) t)) := by
      let r : ℝ := M₁ * |t - t₀| + 1
      have hdom : Summable (fun n : ℕ => M₀ * |t - t₀| * (r ^ n / (n.factorial : ℝ))) :=
        (Real.summable_pow_div_factorial r).mul_left (M₀ * |t - t₀|)
      refine Summable.of_nonneg_of_le (fun _ => dist_nonneg) (fun n => ?_) hdom
      rw [Real.dist_eq, abs_sub_comm]
      have h1 := (hstep n).2 t
      have h2 : M₁ ^ n * |t - t₀| ^ (n + 1) ≤ |t - t₀| * r ^ n := by
        have hle : M₁ * |t - t₀| ≤ r := by dsimp only [r]; linarith
        have hp : (M₁ * |t - t₀|) ^ n ≤ r ^ n := pow_le_pow_left₀ (by positivity) hle n
        rw [mul_pow] at hp
        calc M₁ ^ n * |t - t₀| ^ (n + 1) = |t - t₀| * (M₁ ^ n * |t - t₀| ^ n) := by rw [pow_succ]; ring
          _ ≤ |t - t₀| * r ^ n := mul_le_mul_of_nonneg_left hp (abs_nonneg _)
      have h3 : ((n.factorial : ℕ) : ℝ) ≤ (((n + 1).factorial : ℕ) : ℝ) := by
        exact_mod_cast Nat.factorial_le (Nat.le_succ n)
      calc |picardSeq w t₀ y₀ (n + 1) t - picardSeq w t₀ y₀ n t|
          ≤ M₀ * M₁ ^ n * |t - t₀| ^ (n + 1) / ((n + 1).factorial : ℝ) := h1
        _ ≤ (M₀ * |t - t₀| * r ^ n) / (n.factorial : ℝ) := by
            have hnum : M₀ * M₁ ^ n * |t - t₀| ^ (n + 1) ≤ M₀ * |t - t₀| * r ^ n := by
              have := mul_le_mul_of_nonneg_left h2 hM₀; linarith only [this]
            exact div_le_div₀ (by positivity) hnum (Nat.cast_pos.mpr (Nat.factorial_pos n)) h3
        _ = M₀ * |t - t₀| * (r ^ n / (n.factorial : ℝ)) := by ring
    exact tendsto_nhds_limUnder (CompleteSpace.complete (cauchySeq_of_summable_dist hsum))
  have hint_eq : ∀ t, flow1D w t₀ t y₀ = y₀ + ∫ s in t₀..t, w s (flow1D w t₀ s y₀) := fun t => by
    have hlim_int : Tendsto (fun n => ∫ s in t₀..t, w s (picardSeq w t₀ y₀ n s)) atTop
        (𝓝 (∫ s in t₀..t, w s (flow1D w t₀ s y₀))) := by
      rcases le_total t₀ t with hle | hle
      · simp_rw [intervalIntegral.integral_of_le hle]
        exact MeasureTheory.tendsto_integral_of_dominated_convergence (fun _ => M₀)
          (fun n => (hw_cont.comp (continuous_id.prodMk (hstep n).1)).aestronglyMeasurable)
          (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top))
          (fun n => Eventually.of_forall fun s => by rw [Real.norm_eq_abs]; exact hw_bd s _)
          (Eventually.of_forall fun s =>
            (hw_cont.tendsto (s, flow1D w t₀ s y₀)).comp (tendsto_const_nhds.prodMk_nhds (htend s)))
      · simp_rw [intervalIntegral.integral_of_ge hle]
        exact (MeasureTheory.tendsto_integral_of_dominated_convergence (fun _ => M₀)
          (fun n => (hw_cont.comp (continuous_id.prodMk (hstep n).1)).aestronglyMeasurable)
          (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top))
          (fun n => Eventually.of_forall fun s => by rw [Real.norm_eq_abs]; exact hw_bd s _)
          (Eventually.of_forall fun s =>
            (hw_cont.tendsto (s, flow1D w t₀ s y₀)).comp (tendsto_const_nhds.prodMk_nhds (htend s)))).neg
    have hlim_rhs : Tendsto (fun n => picardSeq w t₀ y₀ (n + 1) t) atTop
        (𝓝 (y₀ + ∫ s in t₀..t, w s (flow1D w t₀ s y₀))) :=
      tendsto_const_nhds.add hlim_int
    exact tendsto_nhds_unique ((htend t).comp (tendsto_add_atTop_nat 1)) hlim_rhs
  have hinit : flow1D w t₀ t₀ y₀ = y₀ := by rw [hint_eq t₀, intervalIntegral.integral_same, add_zero]
  have hmeas_Y : Measurable (fun s => flow1D w t₀ s y₀) :=
    measurable_of_tendsto_metrizable (fun n => (hstep n).1.measurable) (tendsto_pi_nhds.mpr htend)
  have hint_w : ∀ a b, IntervalIntegrable (fun s => w s (flow1D w t₀ s y₀)) volume a b := fun a b =>
    (intervalIntegrable_const (c := M₀)).mono_fun'
      (hw_cont.measurable.comp (measurable_id.prodMk hmeas_Y)).aestronglyMeasurable
      (Eventually.of_forall fun s => by dsimp only; rw [Real.norm_eq_abs]; exact hw_bd s _)
  have hlip_t : ∀ t₁ t₂, |flow1D w t₀ t₁ y₀ - flow1D w t₀ t₂ y₀| ≤ M₀ * |t₁ - t₂| := fun t₁ t₂ => by
    have hdiff : flow1D w t₀ t₁ y₀ - flow1D w t₀ t₂ y₀ = ∫ s in t₂..t₁, w s (flow1D w t₀ s y₀) := by
      rw [hint_eq t₁, hint_eq t₂, add_sub_add_left_eq_sub, sub_eq_iff_eq_add',
        intervalIntegral.integral_add_adjacent_intervals (hint_w t₀ t₂) (hint_w t₂ t₁)]
    rw [hdiff]
    have h1 := abs_intervalIntegral_le_of_abs_le (hint_w t₂ t₁)
      (continuous_const.intervalIntegrable t₂ t₁) fun s _ => hw_bd s _
    rw [intervalIntegral.integral_const, smul_eq_mul, abs_mul, abs_of_nonneg hM₀, mul_comm] at h1
    exact h1
  have hcont_Y : Continuous (fun t => flow1D w t₀ t y₀) :=
    continuous_iff_continuousAt.mpr fun t => Metric.continuousAt_iff.mpr fun ε hε =>
      ⟨ε / (M₀ + 1), div_pos hε (by linarith only [hM₀]), fun s hs => by
        rw [Real.dist_eq] at hs ⊢
        calc |flow1D w t₀ s y₀ - flow1D w t₀ t y₀| ≤ M₀ * |s - t| := hlip_t s t
          _ ≤ (M₀ + 1) * |s - t| := mul_le_mul_of_nonneg_right (by linarith) (abs_nonneg _)
          _ < (M₀ + 1) * (ε / (M₀ + 1)) := mul_lt_mul_of_pos_left hs (by linarith only [hM₀])
          _ = ε := mul_div_cancel₀ ε (by linarith only [hM₀])⟩
  have hderiv : ∀ t, HasDerivAt (fun s => flow1D w t₀ s y₀) (w t (flow1D w t₀ t y₀)) t := fun t => by
    have hcomp : Continuous (fun s => w s (flow1D w t₀ s y₀)) := hw_cont.comp (continuous_id.prodMk hcont_Y)
    have h := (intervalIntegral.integral_hasDerivAt_right (hcomp.intervalIntegrable t₀ t)
      (hcomp.stronglyMeasurableAtFilter volume (𝓝 t)) hcomp.continuousAt).const_add y₀
    simpa only [← hint_eq] using h
  exact ⟨htend, hint_eq, hinit, hlip_t, hcont_Y, hderiv⟩

/-- Grönwall stability and uniqueness for `u'(t) = w t (u t)`. -/
theorem ode_gronwall_stability {w : ℝ → ℝ → ℝ} {M₁ : ℝ} (_hM₁ : 0 ≤ M₁)
    (hw_lip : ∀ t y₁ y₂, |w t y₁ - w t y₂| ≤ M₁ * |y₁ - y₂|)
    {u v : ℝ → ℝ} (hu : ∀ t, HasDerivAt u (w t (u t)) t) (hv : ∀ t, HasDerivAt v (w t (v t)) t)
    (t₀ t : ℝ) :
    |u t - v t| ≤ |u t₀ - v t₀| * Real.exp (M₁ * |t - t₀|) := by
  rcases le_total t₀ t with hle | hle
  · rw [abs_of_nonneg (sub_nonneg.mpr hle)]
    let Φ : ℝ → ℝ := fun s => (u s - v s) ^ 2 * Real.exp (-2 * M₁ * (s - t₀))
    have hΦ_d : ∀ s, HasDerivAt Φ ((2 * (u s - v s) * (w s (u s) - w s (v s)) -
        2 * M₁ * (u s - v s) ^ 2) * Real.exp (-2 * M₁ * (s - t₀))) s := fun s => by
      have h1 := ((hu s).sub (hv s)).pow 2
      have hlin : HasDerivAt (fun r => -2 * M₁ * (r - t₀)) (-2 * M₁) s := by
        simpa using (((hasDerivAt_id' s).sub_const t₀).const_mul (-2 * M₁))
      have h2 := (Real.hasDerivAt_exp _).comp s hlin
      exact (h1.mul h2).congr_deriv (by norm_num; ring)
    have hΦ_le : Φ t ≤ Φ t₀ := by
      rcases eq_or_lt_of_le hle with rfl | hlt
      · exact le_rfl
      · rcases exists_hasDerivAt_eq_slope Φ _ hlt
            (fun s _ => (hΦ_d s).continuousAt.continuousWithinAt) (fun s _ => hΦ_d s) with ⟨c, _, hc⟩
        have hnonpos : (2 * (u c - v c) * (w c (u c) - w c (v c)) - 2 * M₁ * (u c - v c) ^ 2) *
            Real.exp (-2 * M₁ * (c - t₀)) ≤ 0 := by
          refine mul_nonpos_of_nonpos_of_nonneg ?_ (Real.exp_pos _).le
          have h1 : (u c - v c) * (w c (u c) - w c (v c)) ≤ |u c - v c| * |w c (u c) - w c (v c)| := by
            rw [← abs_mul]; exact le_abs_self _
          have h2 : |u c - v c| * |w c (u c) - w c (v c)| ≤ M₁ * (u c - v c) ^ 2 := by
            calc |u c - v c| * |w c (u c) - w c (v c)| ≤ |u c - v c| * (M₁ * |u c - v c|) :=
                  mul_le_mul_of_nonneg_left (hw_lip c _ _) (abs_nonneg _)
              _ = M₁ * |u c - v c| ^ 2 := by ring
              _ = M₁ * (u c - v c) ^ 2 := by rw [sq_abs]
          linarith only [h1, h2]
        have hdiv : (Φ t - Φ t₀) / (t - t₀) ≤ 0 := hc ▸ hnonpos
        have := (div_nonpos_iff.mp hdiv).resolve_left (fun h => not_lt.mpr h.2 (sub_pos.mpr hlt))
        linarith only [this.1]
    dsimp only [Φ] at hΦ_le
    rw [sub_self, mul_zero, Real.exp_zero, mul_one] at hΦ_le
    have hsq : (u t - v t) ^ 2 ≤ ((u t₀ - v t₀) * Real.exp (M₁ * (t - t₀))) ^ 2 := by
      have hmul := mul_le_mul_of_nonneg_right hΦ_le (Real.exp_pos (2 * M₁ * (t - t₀))).le
      have hexp1 : Real.exp (-2 * M₁ * (t - t₀)) * Real.exp (2 * M₁ * (t - t₀)) = 1 := by
        rw [← Real.exp_add]; simp
      have hexp2 : Real.exp (2 * M₁ * (t - t₀)) = Real.exp (M₁ * (t - t₀)) ^ 2 := by
        rw [sq, ← Real.exp_add]; congr 1; ring
      rw [mul_assoc, hexp1, mul_one, hexp2] at hmul; linarith only [hmul, mul_pow (u t₀ - v t₀) (Real.exp (M₁ * (t - t₀))) 2]
    rw [← sq_abs (u t - v t), mul_pow, ← sq_abs (u t₀ - v t₀), ← mul_pow] at hsq
    nlinarith only [hsq, abs_nonneg (u t - v t), mul_nonneg (abs_nonneg (u t₀ - v t₀)) (Real.exp_pos (M₁ * (t - t₀))).le]
  · rw [abs_sub_comm t t₀, abs_of_nonneg (sub_nonneg.mpr hle)]
    let Ψ : ℝ → ℝ := fun s => (u s - v s) ^ 2 * Real.exp (2 * M₁ * (s - t₀))
    have hΨ_d : ∀ s, HasDerivAt Ψ ((2 * (u s - v s) * (w s (u s) - w s (v s)) +
        2 * M₁ * (u s - v s) ^ 2) * Real.exp (2 * M₁ * (s - t₀))) s := fun s => by
      have h1 := ((hu s).sub (hv s)).pow 2
      have hlin : HasDerivAt (fun r => 2 * M₁ * (r - t₀)) (2 * M₁) s := by
        simpa using (((hasDerivAt_id' s).sub_const t₀).const_mul (2 * M₁))
      have h2 := (Real.hasDerivAt_exp _).comp s hlin
      exact (h1.mul h2).congr_deriv (by norm_num; ring)
    have hΨ_le : Ψ t ≤ Ψ t₀ := by
      rcases eq_or_lt_of_le hle with rfl | hlt
      · exact le_rfl
      · rcases exists_hasDerivAt_eq_slope Ψ _ hlt
            (fun s _ => (hΨ_d s).continuousAt.continuousWithinAt) (fun s _ => hΨ_d s) with ⟨c, _, hc⟩
        have hnonneg : 0 ≤ (2 * (u c - v c) * (w c (u c) - w c (v c)) + 2 * M₁ * (u c - v c) ^ 2) *
            Real.exp (2 * M₁ * (c - t₀)) := by
          refine mul_nonneg ?_ (Real.exp_pos _).le
          have h1 : -(u c - v c) * (w c (u c) - w c (v c)) ≤ |u c - v c| * |w c (u c) - w c (v c)| := by
            rw [show -(u c - v c) * (w c (u c) - w c (v c)) = -((u c - v c) * (w c (u c) - w c (v c))) by ring, ← abs_mul]
            exact neg_le_abs _
          have h2 : |u c - v c| * |w c (u c) - w c (v c)| ≤ M₁ * (u c - v c) ^ 2 := by
            calc |u c - v c| * |w c (u c) - w c (v c)| ≤ |u c - v c| * (M₁ * |u c - v c|) :=
                  mul_le_mul_of_nonneg_left (hw_lip c _ _) (abs_nonneg _)
              _ = M₁ * |u c - v c| ^ 2 := by ring
              _ = M₁ * (u c - v c) ^ 2 := by rw [sq_abs]
          linarith only [h1, h2]
        have hdiv : 0 ≤ (Ψ t₀ - Ψ t) / (t₀ - t) := hc ▸ hnonneg
        have := (div_nonneg_iff.mp hdiv).resolve_right (fun h => not_lt.mpr h.2 (sub_pos.mpr hlt))
        linarith only [this.1]
    dsimp only [Ψ] at hΨ_le
    rw [sub_self, mul_zero, Real.exp_zero, mul_one] at hΨ_le
    have hsq : (u t - v t) ^ 2 ≤ ((u t₀ - v t₀) * Real.exp (M₁ * (t₀ - t))) ^ 2 := by
      have hmul := mul_le_mul_of_nonneg_right hΨ_le (Real.exp_pos (2 * M₁ * (t₀ - t))).le
      have hexp1 : Real.exp (2 * M₁ * (t - t₀)) * Real.exp (2 * M₁ * (t₀ - t)) = 1 := by
        rw [← Real.exp_add]; have : 2 * M₁ * (t - t₀) + 2 * M₁ * (t₀ - t) = 0 := by ring
        rw [this, Real.exp_zero]
      have hexp2 : Real.exp (2 * M₁ * (t₀ - t)) = Real.exp (M₁ * (t₀ - t)) ^ 2 := by
        rw [sq, ← Real.exp_add]; congr 1; ring
      rw [mul_assoc, hexp1, mul_one, hexp2] at hmul; linarith only [hmul, mul_pow (u t₀ - v t₀) (Real.exp (M₁ * (t₀ - t))) 2]
    rw [← sq_abs (u t - v t), mul_pow, ← sq_abs (u t₀ - v t₀), ← mul_pow] at hsq
    nlinarith only [hsq, abs_nonneg (u t - v t), mul_nonneg (abs_nonneg (u t₀ - v t₀)) (Real.exp_pos (M₁ * (t₀ - t))).le]

/-- Semigroup property, exact inverse, Lipschitz stability in `y₀`, and joint continuity of `flow1D`. -/
theorem flow1D_semigroup_and_lip {w : ℝ → ℝ → ℝ} {M₀ M₁ : ℝ}
    (hw_cont : Continuous (Function.uncurry w)) (hM₀ : 0 ≤ M₀) (hM₁ : 0 ≤ M₁)
    (hw_bd : ∀ t y, |w t y| ≤ M₀) (hw_lip : ∀ t y₁ y₂, |w t y₁ - w t y₂| ≤ M₁ * |y₁ - y₂|) :
    (∀ t₀ t y₁ y₂, |flow1D w t₀ t y₁ - flow1D w t₀ t y₂| ≤ |y₁ - y₂| * Real.exp (M₁ * |t - t₀|)) ∧
    (∀ t₀ t₁ t₂ y₀, flow1D w t₁ t₂ (flow1D w t₀ t₁ y₀) = flow1D w t₀ t₂ y₀) ∧
    (∀ t₀ t y₀, flow1D w t t₀ (flow1D w t₀ t y₀) = y₀) ∧
    (∀ t₀ t y, flow1D w t₀ t (flow1D w t t₀ y) = y) ∧
    (∀ t₀, Continuous (fun p : ℝ × ℝ => flow1D w t₀ p.1 p.2)) ∧
    (∀ t₀, Continuous (fun p : ℝ × ℝ => flow1D w p.1 t₀ p.2)) := by
  have hlip : ∀ t₀ t y₁ y₂, |flow1D w t₀ t y₁ - flow1D w t₀ t y₂| ≤ |y₁ - y₂| * Real.exp (M₁ * |t - t₀|) := fun t₀ t y₁ y₂ => by
    have h1 := flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip t₀ y₁
    have h2 := flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip t₀ y₂
    have hg := ode_gronwall_stability hM₁ hw_lip h1.2.2.2.2.2 h2.2.2.2.2.2 t₀ t
    rwa [h1.2.2.1, h2.2.2.1] at hg
  have hsemi : ∀ t₀ t₁ t₂ y₀, flow1D w t₁ t₂ (flow1D w t₀ t₁ y₀) = flow1D w t₀ t₂ y₀ := fun t₀ t₁ t₂ y₀ => by
    have h1 := flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip t₁ (flow1D w t₀ t₁ y₀)
    have h2 := flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip t₀ y₀
    have hg := ode_gronwall_stability hM₁ hw_lip h1.2.2.2.2.2 h2.2.2.2.2.2 t₁ t₂
    rw [h1.2.2.1, sub_self, abs_zero, zero_mul] at hg
    exact sub_eq_zero.mp (abs_nonpos_iff.mp hg)
  have hinvL : ∀ t₀ t y₀, flow1D w t t₀ (flow1D w t₀ t y₀) = y₀ := fun t₀ t y₀ => by
    rw [hsemi t₀ t t₀ y₀, (flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip t₀ y₀).2.2.1]
  have hinvR : ∀ t₀ t y, flow1D w t₀ t (flow1D w t t₀ y) = y := fun t₀ t y => hinvL t t₀ y
  have hcont_fwd : ∀ t₀, Continuous (fun p : ℝ × ℝ => flow1D w t₀ p.1 p.2) := fun t₀ => by
    rw [continuous_iff_continuousAt]; intro ⟨t, y⟩
    rw [Metric.continuousAt_iff]; intro ε hε
    let K : ℝ := M₀ + Real.exp (M₁ * (|t - t₀| + 1)) + 1
    have hK_pos : 0 < K := by dsimp only [K]; positivity
    refine ⟨min 1 (ε / K), lt_min zero_lt_one (div_pos hε hK_pos), fun ⟨t', y'⟩ hdist => ?_⟩
    have ht' : |t' - t| < min 1 (ε / K) := by
      rw [Prod.dist_eq] at hdist
      simpa [Real.dist_eq] using (le_max_left _ _).trans_lt hdist
    have hy' : |y' - y| < min 1 (ε / K) := by
      rw [Prod.dist_eq] at hdist
      simpa [Real.dist_eq] using (le_max_right _ _).trans_lt hdist
    rw [Real.dist_eq]
    have h1 := (flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip t₀ y').2.2.2.1 t' t
    have h2 := hlip t₀ t y' y
    have htri := abs_add_le (flow1D w t₀ t' y' - flow1D w t₀ t y') (flow1D w t₀ t y' - flow1D w t₀ t y)
    have hsum : (flow1D w t₀ t' y' - flow1D w t₀ t y') + (flow1D w t₀ t y' - flow1D w t₀ t y) =
        flow1D w t₀ t' y' - flow1D w t₀ t y := by ring
    rw [hsum] at htri
    have hexp : Real.exp (M₁ * |t - t₀|) ≤ Real.exp (M₁ * (|t - t₀| + 1)) :=
      Real.exp_le_exp.mpr (by nlinarith only [hM₁])
    have hdt : |t' - t| < ε / K := ht'.trans_le (min_le_right _ _)
    have hdy : |y' - y| < ε / K := hy'.trans_le (min_le_right _ _)
    calc |flow1D w t₀ t' y' - flow1D w t₀ t y|
        ≤ M₀ * |t' - t| + |y' - y| * Real.exp (M₁ * |t - t₀|) := by linarith only [htri, h1, h2]
      _ ≤ M₀ * (ε / K) + (ε / K) * Real.exp (M₁ * (|t - t₀| + 1)) := by gcongr
      _ < K * (ε / K) := by dsimp only [K]; nlinarith only [div_pos hε hK_pos]
      _ = ε := mul_div_cancel₀ ε hK_pos.ne'
  have hcont_bwd : ∀ t₀, Continuous (fun p : ℝ × ℝ => flow1D w p.1 t₀ p.2) := fun t₀ => by
    rw [continuous_iff_continuousAt]; intro ⟨t, y⟩
    rw [Metric.continuousAt_iff]; intro ε hε
    let E : ℝ := Real.exp (M₁ * (|t - t₀| + 1))
    let K : ℝ := E * (M₀ + 1) + 1
    have hE_pos : 0 < E := Real.exp_pos _
    have hK_pos : 0 < K := by dsimp only [K]; positivity
    refine ⟨min 1 (ε / K), lt_min zero_lt_one (div_pos hε hK_pos), fun ⟨t', y'⟩ hdist => ?_⟩
    have ht' : |t' - t| < min 1 (ε / K) := by
      rw [Prod.dist_eq] at hdist
      simpa [Real.dist_eq] using (le_max_left _ _).trans_lt hdist
    have hy' : |y' - y| < min 1 (ε / K) := by
      rw [Prod.dist_eq] at hdist
      simpa [Real.dist_eq] using (le_max_right _ _).trans_lt hdist
    rw [Real.dist_eq]
    have hrew : flow1D w t' t₀ y' = flow1D w t t₀ (flow1D w t' t y') := (hsemi t' t t₀ y').symm
    rw [hrew]
    have h1 := hlip t t₀ (flow1D w t' t y') y
    have h2 : |flow1D w t' t y' - y| ≤ |flow1D w t' t y' - y'| + |y' - y| := by
      have := abs_add_le (flow1D w t' t y' - y') (y' - y); rwa [sub_add_sub_cancel] at this
    have h3 : |flow1D w t' t y' - y'| ≤ M₀ * |t - t'| := by
      have hode := (flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip t' y')
      simpa [hode.2.2.1] using hode.2.2.2.1 t t'
    have hdt : |t' - t| < ε / K := ht'.trans_le (min_le_right _ _)
    have hdy : |y' - y| < ε / K := hy'.trans_le (min_le_right _ _)
    have hexp : Real.exp (M₁ * |t₀ - t|) ≤ E := by
      dsimp only [E]; apply Real.exp_le_exp.mpr; rw [abs_sub_comm]; nlinarith only [hM₁]
    have hmid : |flow1D w t' t y' - y| ≤ (M₀ + 1) * (ε / K) := by
      rw [abs_sub_comm t t'] at h3
      have h3' : M₀ * |t' - t| ≤ M₀ * (ε / K) := mul_le_mul_of_nonneg_left hdt.le hM₀
      have h1' : (M₀ + 1) * (ε / K) = M₀ * (ε / K) + ε / K := by ring
      linarith only [h2, h3, h3', hdy, h1']
    calc |flow1D w t t₀ (flow1D w t' t y') - flow1D w t t₀ y|
        ≤ |flow1D w t' t y' - y| * Real.exp (M₁ * |t₀ - t|) := h1
      _ ≤ ((M₀ + 1) * (ε / K)) * E := mul_le_mul hmid hexp (Real.exp_pos _).le (by positivity)
      _ < K * (ε / K) := by dsimp only [K]; nlinarith only [div_pos hε hK_pos]
      _ = ε := mul_div_cancel₀ ε hK_pos.ne'
  exact ⟨hlip, hsemi, hinvL, hinvR, hcont_fwd, hcont_bwd⟩

/-- Variational exponential Jacobian derivatives w.r.t. `y₀` and `t₀`, inverse identity,
and joint continuity. -/
theorem flow1D_variational_derivs {w w_y : ℝ → ℝ → ℝ} {M₀ M₁ M₂ : ℝ}
    (hw_cont : Continuous (Function.uncurry w)) (hwy_cont : Continuous (Function.uncurry w_y))
    (hM₀ : 0 ≤ M₀) (hM₁ : 0 ≤ M₁) (hM₂ : 0 ≤ M₂)
    (hw_bd : ∀ t y, |w t y| ≤ M₀)
    (hw_deriv : ∀ t y, HasDerivAt (w t) (w_y t y) y)
    (hwy_bd : ∀ t y, |w_y t y| ≤ M₁)
    (hwy_lip : ∀ t y₁ y₂, |w_y t y₁ - w_y t y₂| ≤ M₂ * |y₁ - y₂|) :
    (∀ t₀ t y₀, 0 < flow1DJac w w_y t₀ t y₀) ∧
    (∀ t₀ t y₀, HasDerivAt (fun s => flow1DJac w w_y t₀ s y₀)
      (w_y t (flow1D w t₀ t y₀) * flow1DJac w w_y t₀ t y₀) t) ∧
    (∀ t₀ t y₀, HasDerivAt (fun y => flow1D w t₀ t y) (flow1DJac w w_y t₀ t y₀) y₀) ∧
    (∀ t₀ t y₀, flow1DJac w w_y t t₀ (flow1D w t₀ t y₀) = (flow1DJac w w_y t₀ t y₀)⁻¹) ∧
    (∀ t₀ t y, HasDerivAt (fun s => flow1D w s t₀ y) (-w t y * flow1DJac w w_y t t₀ y) t) ∧
    (∀ t₀, Continuous (fun p : ℝ × ℝ => flow1DJac w w_y p.1 t₀ p.2)) := by
  have hw_lip : ∀ t y₁ y₂, |w t y₁ - w t y₂| ≤ M₁ * |y₁ - y₂| := fun t y₁ y₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun y _ => (hw_deriv t y).differentiableAt)
      (fun y _ => by rw [(hw_deriv t y).deriv, Real.norm_eq_abs]; exact hwy_bd t y)
      convex_univ (Set.mem_univ y₂) (Set.mem_univ y₁)
    simpa [Real.norm_eq_abs] using h
  have hsg := flow1D_semigroup_and_lip hw_cont hM₀ hM₁ hw_bd hw_lip
  have hJ_pos : ∀ t₀ t y₀, 0 < flow1DJac w w_y t₀ t y₀ := fun _ _ _ => Real.exp_pos _
  have hJ_deriv_t : ∀ t₀ t y₀, HasDerivAt (fun s => flow1DJac w w_y t₀ s y₀)
      (w_y t (flow1D w t₀ t y₀) * flow1DJac w w_y t₀ t y₀) t := fun t₀ t y₀ => by
    have hY := (flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip t₀ y₀).2.2.2.2.1
    have hc : Continuous (fun s => w_y s (flow1D w t₀ s y₀)) := hwy_cont.comp (continuous_id.prodMk hY)
    have hint_d := intervalIntegral.integral_hasDerivAt_right (hc.intervalIntegrable t₀ t)
      (hc.stronglyMeasurableAtFilter volume (𝓝 t)) hc.continuousAt
    exact ((Real.hasDerivAt_exp _).comp t hint_d).congr_deriv (by unfold flow1DJac; ring)
  have hderiv_y0 : ∀ t₀ t y₀, HasDerivAt (fun y => flow1D w t₀ t y) (flow1DJac w w_y t₀ t y₀) y₀ := fun t₀ t y₀ => by
    rw [hasDerivAt_iff_tendsto_slope, Metric.tendsto_nhds]
    intro ε hε
    let C : ℝ := |t - t₀| * M₂ * Real.exp (4 * M₁ * |t - t₀|) + 1
    have hC_pos : 0 < C := by dsimp only [C]; positivity
    filter_upwards [nhdsWithin_le_nhds (Metric.ball_mem_nhds y₀ (div_pos hε hC_pos)), self_mem_nhdsWithin] with y hy hne
    have hne' : y - y₀ ≠ 0 := sub_ne_zero.mpr (Set.mem_compl_singleton_iff.mp hne)
    have hy_dist : |y - y₀| < ε / C := by simpa [Metric.mem_ball, Real.dist_eq] using hy
    let h : ℝ := y - y₀
    let J : ℝ → ℝ := fun s => flow1DJac w w_y t₀ s y₀
    let E : ℝ → ℝ := fun s => (flow1D w t₀ s y - flow1D w t₀ s y₀) / h - J s
    let Q : ℝ → ℝ := fun s => E s / J s
    have hode_y := flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip t₀ y
    have hode_0 := flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip t₀ y₀
    have hQ0 : Q t₀ = 0 := by
      dsimp only [Q, E, J, flow1DJac]
      rw [hode_y.2.2.1, hode_0.2.2.1, intervalIntegral.integral_same, Real.exp_zero, div_self hne', sub_self, zero_div]
    have hQ_deriv : ∀ s, HasDerivAt Q
        (((w s (flow1D w t₀ s y) - w s (flow1D w t₀ s y₀)) / h -
          w_y s (flow1D w t₀ s y₀) * ((flow1D w t₀ s y - flow1D w t₀ s y₀) / h)) / J s) s := fun s => by
      have hE_d : HasDerivAt E ((w s (flow1D w t₀ s y) - w s (flow1D w t₀ s y₀)) / h -
          w_y s (flow1D w t₀ s y₀) * J s) s :=
        (((hode_y.2.2.2.2.2 s).sub (hode_0.2.2.2.2.2 s)).div_const h).sub (hJ_deriv_t t₀ s y₀)
      have hQd := hE_d.div (hJ_deriv_t t₀ s y₀) (hJ_pos t₀ s y₀).ne'
      refine hQd.congr_deriv ?_
      dsimp only [Q, E, J]; field_simp [(hJ_pos t₀ s y₀).ne', hne']; ring
    have hQ'_bd : ∀ s ∈ Set.uIcc t₀ t,
        |((w s (flow1D w t₀ s y) - w s (flow1D w t₀ s y₀)) / h -
          w_y s (flow1D w t₀ s y₀) * ((flow1D w t₀ s y - flow1D w t₀ s y₀) / h)) / J s| ≤
        M₂ * Real.exp (3 * M₁ * |t - t₀|) * |h| := fun s hs => by
      have hs_dist : |s - t₀| ≤ |t - t₀| := by
        rcases le_total t₀ t with hle | hle
        · rw [Set.uIcc_of_le hle] at hs; rw [abs_of_nonneg (sub_nonneg.mpr hs.1), abs_of_nonneg (sub_nonneg.mpr hle)]; linarith only [hs.2]
        · rw [Set.uIcc_of_ge hle] at hs; rw [abs_sub_comm s t₀, abs_sub_comm t t₀, abs_of_nonneg (sub_nonneg.mpr hs.2), abs_of_nonneg (sub_nonneg.mpr hle)]; linarith only [hs.1]
      have hdiff_Y : |flow1D w t₀ s y - flow1D w t₀ s y₀| ≤ |h| * Real.exp (M₁ * |t - t₀|) :=
        (hsg.1 t₀ s y y₀).trans (mul_le_mul_of_nonneg_left (Real.exp_le_exp.mpr (mul_le_mul_of_nonneg_left hs_dist hM₁)) (abs_nonneg _))
      have hrem : |w s (flow1D w t₀ s y) - w s (flow1D w t₀ s y₀) -
          w_y s (flow1D w t₀ s y₀) * (flow1D w t₀ s y - flow1D w t₀ s y₀)| ≤
          M₂ * |flow1D w t₀ s y - flow1D w t₀ s y₀| ^ 2 := by
        set a := flow1D w t₀ s y₀; set b := flow1D w t₀ s y
        rcases lt_trichotomy a b with hlt | heq | hgt
        · rcases exists_hasDerivAt_eq_slope (w s) (w_y s) hlt
              (fun z _ => (hw_deriv s z).continuousAt.continuousWithinAt) (fun z _ => hw_deriv s z) with ⟨ξ, hξ, hslope⟩
          have heq_w : w s b - w s a = w_y s ξ * (b - a) := ((eq_div_iff (sub_ne_zero.mpr hlt.ne')).mp hslope).symm
          rw [heq_w, show w_y s ξ * (b - a) - w_y s a * (b - a) = (w_y s ξ - w_y s a) * (b - a) by ring, abs_mul]
          have hξa : |ξ - a| ≤ |b - a| := by rw [abs_of_pos (sub_pos.mpr hξ.1), abs_of_pos (sub_pos.mpr hlt)]; linarith only [hξ.2]
          calc |w_y s ξ - w_y s a| * |b - a| ≤ (M₂ * |ξ - a|) * |b - a| := mul_le_mul_of_nonneg_right (hwy_lip s ξ a) (abs_nonneg _)
            _ ≤ (M₂ * |b - a|) * |b - a| := mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hξa hM₂) (abs_nonneg _)
            _ = M₂ * |b - a| ^ 2 := by ring
        · rw [heq, sub_self, sub_self, mul_zero, sub_self, abs_zero]; positivity
        · rcases exists_hasDerivAt_eq_slope (w s) (w_y s) hgt
              (fun z _ => (hw_deriv s z).continuousAt.continuousWithinAt) (fun z _ => hw_deriv s z) with ⟨ξ, hξ, hslope⟩
          have heq_w : w s a - w s b = w_y s ξ * (a - b) := ((eq_div_iff (sub_ne_zero.mpr hgt.ne')).mp hslope).symm
          have heq_w' : w s b - w s a = w_y s ξ * (b - a) := by linarith only [heq_w]
          rw [heq_w', show w_y s ξ * (b - a) - w_y s a * (b - a) = (w_y s ξ - w_y s a) * (b - a) by ring, abs_mul]
          have hξa : |ξ - a| ≤ |b - a| := by rw [abs_sub_comm ξ a, abs_sub_comm b a, abs_of_pos (sub_pos.mpr hξ.2), abs_of_pos (sub_pos.mpr hgt)]; linarith only [hξ.1]
          calc |w_y s ξ - w_y s a| * |b - a| ≤ (M₂ * |ξ - a|) * |b - a| := mul_le_mul_of_nonneg_right (hwy_lip s ξ a) (abs_nonneg _)
            _ ≤ (M₂ * |b - a|) * |b - a| := mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hξa hM₂) (abs_nonneg _)
            _ = M₂ * |b - a| ^ 2 := by ring
      have hJ_lo : Real.exp (-(M₁ * |t - t₀|)) ≤ J s := by
        dsimp only [J, flow1DJac]; apply Real.exp_le_exp.mpr
        have hcomp : Continuous (fun u => w_y u (flow1D w t₀ u y₀)) := hwy_cont.comp (continuous_id.prodMk hode_0.2.2.2.2.1)
        have hbd := abs_intervalIntegral_le_of_abs_le (hcomp.intervalIntegrable t₀ s)
          (continuous_const.intervalIntegrable t₀ s) fun u _ => hwy_bd u _
        rw [intervalIntegral.integral_const, smul_eq_mul, abs_mul, abs_of_nonneg hM₁, mul_comm] at hbd
        have := (abs_le.mp hbd).1; nlinarith only [this, hs_dist, hM₁]
      rw [← mul_div_assoc, ← sub_div, abs_div, abs_div, abs_of_pos (hJ_pos t₀ s y₀)]
      have hnum : |w s (flow1D w t₀ s y) - w s (flow1D w t₀ s y₀) -
            w_y s (flow1D w t₀ s y₀) * (flow1D w t₀ s y - flow1D w t₀ s y₀)| / |h| ≤
          M₂ * Real.exp (2 * M₁ * |t - t₀|) * |h| := by
        have hsq := pow_le_pow_left₀ (abs_nonneg _) hdiff_Y 2
        rw [mul_pow, ← Real.exp_nat_mul] at hsq
        have h1 : M₂ * |flow1D w t₀ s y - flow1D w t₀ s y₀| ^ 2 / |h| ≤
            M₂ * (|h| ^ 2 * Real.exp (2 * M₁ * |t - t₀|)) / |h| :=
          div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_left (by simpa [mul_assoc] using hsq) hM₂) (abs_nonneg _)
        have h2 : M₂ * (|h| ^ 2 * Real.exp (2 * M₁ * |t - t₀|)) / |h| = M₂ * Real.exp (2 * M₁ * |t - t₀|) * |h| := by
          have habs_ne : |h| ≠ 0 := abs_ne_zero.mpr hne'
          field_simp [habs_ne]
        exact (div_le_div_of_nonneg_right hrem (abs_nonneg _)).trans (h1.trans_eq h2)
      calc _ ≤ (M₂ * Real.exp (2 * M₁ * |t - t₀|) * |h|) / Real.exp (-(M₁ * |t - t₀|)) :=
            div_le_div₀ (by positivity) hnum (Real.exp_pos _) hJ_lo
        _ = M₂ * Real.exp (3 * M₁ * |t - t₀|) * |h| := by
            rw [Real.exp_neg, div_inv_eq_mul]
            calc M₂ * Real.exp (2 * M₁ * |t - t₀|) * |h| * Real.exp (M₁ * |t - t₀|)
                = M₂ * (Real.exp (2 * M₁ * |t - t₀|) * Real.exp (M₁ * |t - t₀|)) * |h| := by ring
              _ = M₂ * Real.exp (3 * M₁ * |t - t₀|) * |h| := by
                  rw [← Real.exp_add, show 2 * M₁ * |t - t₀| + M₁ * |t - t₀| = 3 * M₁ * |t - t₀| by ring]
    have hQt_bd : |Q t| ≤ |t - t₀| * M₂ * Real.exp (3 * M₁ * |t - t₀|) * |h| := by
      rcases lt_trichotomy t₀ t with hlt | heq | hgt
      · rcases exists_hasDerivAt_eq_slope Q _ hlt
            (fun s _ => (hQ_deriv s).continuousAt.continuousWithinAt) (fun s _ => hQ_deriv s) with ⟨c, hcI, hcs⟩
        have hsub : Q t = (t - t₀) * ((Q t - Q t₀) / (t - t₀)) := by rw [hQ0, sub_zero]; field_simp [(sub_pos.mpr hlt).ne']
        rw [hsub, ← hcs, abs_mul, abs_of_pos (sub_pos.mpr hlt)]
        have hc_bd := hQ'_bd c (by rw [Set.uIcc_of_le hlt.le]; exact ⟨hcI.1.le, hcI.2.le⟩)
        rw [abs_of_pos (sub_pos.mpr hlt)] at hc_bd
        calc (t - t₀) * _ ≤ (t - t₀) * (M₂ * Real.exp (3 * M₁ * (t - t₀)) * |h|) :=
              mul_le_mul_of_nonneg_left hc_bd (sub_pos.mpr hlt).le
          _ = (t - t₀) * M₂ * Real.exp (3 * M₁ * (t - t₀)) * |h| := by ring
      · subst heq; rw [hQ0, abs_zero, sub_self, abs_zero]; simp
      · rcases exists_hasDerivAt_eq_slope Q _ hgt
            (fun s _ => (hQ_deriv s).continuousAt.continuousWithinAt) (fun s _ => hQ_deriv s) with ⟨c, hcI, hcs⟩
        have hsub : Q t = -(t₀ - t) * ((Q t₀ - Q t) / (t₀ - t)) := by rw [hQ0, zero_sub]; field_simp [(sub_pos.mpr hgt).ne']
        rw [hsub, ← hcs, abs_mul, abs_neg, abs_of_pos (sub_pos.mpr hgt)]
        have hc_bd := hQ'_bd c (by rw [Set.uIcc_of_ge hgt.le]; exact ⟨hcI.1.le, hcI.2.le⟩)
        rw [abs_sub_comm t t₀, abs_of_pos (sub_pos.mpr hgt)] at hc_bd ⊢
        calc (t₀ - t) * _ ≤ (t₀ - t) * (M₂ * Real.exp (3 * M₁ * (t₀ - t)) * |h|) :=
              mul_le_mul_of_nonneg_left hc_bd (sub_pos.mpr hgt).le
          _ = (t₀ - t) * M₂ * Real.exp (3 * M₁ * (t₀ - t)) * |h| := by ring
    have hJt_hi : J t ≤ Real.exp (M₁ * |t - t₀|) := by
      dsimp only [J, flow1DJac]; apply Real.exp_le_exp.mpr
      have hcomp : Continuous (fun u => w_y u (flow1D w t₀ u y₀)) := hwy_cont.comp (continuous_id.prodMk hode_0.2.2.2.2.1)
      have hbd := abs_intervalIntegral_le_of_abs_le (hcomp.intervalIntegrable t₀ t)
        (continuous_const.intervalIntegrable t₀ t) fun u _ => hwy_bd u _
      rw [intervalIntegral.integral_const, smul_eq_mul, abs_mul, abs_of_nonneg hM₁, mul_comm] at hbd
      exact (le_abs_self _).trans hbd
    have hEt : |E t| ≤ |t - t₀| * M₂ * Real.exp (4 * M₁ * |t - t₀|) * |h| := by
      have h1 : E t = Q t * J t := by dsimp only [Q]; exact (div_mul_cancel₀ _ (hJ_pos t₀ t y₀).ne').symm
      rw [h1, abs_mul, abs_of_pos (hJ_pos t₀ t y₀)]
      calc |Q t| * J t ≤ (|t - t₀| * M₂ * Real.exp (3 * M₁ * |t - t₀|) * |h|) * Real.exp (M₁ * |t - t₀|) :=
            mul_le_mul hQt_bd hJt_hi (hJ_pos t₀ t y₀).le (by positivity)
        _ = |t - t₀| * M₂ * (Real.exp (3 * M₁ * |t - t₀|) * Real.exp (M₁ * |t - t₀|)) * |h| := by ring
        _ = |t - t₀| * M₂ * Real.exp (4 * M₁ * |t - t₀|) * |h| := by rw [← Real.exp_add]; congr 3; ring
    rw [Real.dist_eq, slope_def_field]
    change |E t| < ε
    calc |E t| ≤ |t - t₀| * M₂ * Real.exp (4 * M₁ * |t - t₀|) * |h| := hEt
      _ ≤ C * |h| := mul_le_mul_of_nonneg_right (by dsimp only [C]; linarith) (abs_nonneg _)
      _ < C * (ε / C) := mul_lt_mul_of_pos_left hy_dist hC_pos
      _ = ε := mul_div_cancel₀ ε hC_pos.ne'
  have hJ_inv : ∀ t₀ t y₀, flow1DJac w w_y t t₀ (flow1D w t₀ t y₀) = (flow1DJac w w_y t₀ t y₀)⁻¹ := fun t₀ t y₀ => by
    unfold flow1DJac
    rw [← Real.exp_neg, ← intervalIntegral.integral_symm]
    congr 1; refine intervalIntegral.integral_congr fun s _ => ?_
    rw [hsg.2.1 t₀ t s y₀]
  have hderiv_t0 : ∀ t₀ t y, HasDerivAt (fun s => flow1D w s t₀ y) (-w t y * flow1DJac w w_y t t₀ y) t := fun t₀ t y => by
    have hinner : HasDerivAt (fun s => flow1D w s t y) (-w t y) t := by
      rw [hasDerivAt_iff_tendsto_slope, Metric.tendsto_nhds]
      intro ε hε
      rcases Metric.continuousAt_iff.mp (hw_cont.continuousAt (x := (t, y))) (ε / 2) (half_pos hε) with ⟨δ, hδ, hball⟩
      let δ' : ℝ := δ / (M₀ + 1)
      have hδ' : 0 < δ' := div_pos hδ (by linarith only [hM₀])
      filter_upwards [nhdsWithin_le_nhds (Metric.ball_mem_nhds t hδ'), self_mem_nhdsWithin] with s hs hne
      have hst : |s - t| < δ' := by simpa [Metric.mem_ball, Real.dist_eq] using hs
      have hne' : s - t ≠ 0 := sub_ne_zero.mpr (Set.mem_compl_singleton_iff.mp hne)
      have hode_s := flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip s y
      have hode_t := flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip t y
      have hdiff_eq : flow1D w s t y - flow1D w t t y + (s - t) * w t y =
          -(∫ u in t..s, (w u (flow1D w s u y) - w t y)) := by
        have hcomp : Continuous (fun u => w u (flow1D w s u y)) := hw_cont.comp (continuous_id.prodMk hode_s.2.2.2.2.1)
        rw [hode_t.2.2.1, hode_s.2.1 t, add_sub_cancel_left,
          intervalIntegral.integral_sub (hcomp.intervalIntegrable t s) (continuous_const.intervalIntegrable t s),
          intervalIntegral.integral_const, smul_eq_mul, intervalIntegral.integral_symm t s]; ring
      have hsmall : ∀ u ∈ Set.uIcc t s, |w u (flow1D w s u y) - w t y| ≤ ε / 2 := fun u hu => by
        have hut : |u - t| ≤ |s - t| := by
          rcases le_total t s with hle | hle
          · rw [Set.uIcc_of_le hle] at hu; rw [abs_of_nonneg (sub_nonneg.mpr hu.1), abs_of_nonneg (sub_nonneg.mpr hle)]; linarith only [hu.2]
          · rw [Set.uIcc_of_ge hle] at hu; rw [abs_sub_comm u t, abs_sub_comm s t, abs_of_nonneg (sub_nonneg.mpr hu.2), abs_of_nonneg (sub_nonneg.mpr hle)]; linarith only [hu.1]
        have hus : |u - s| ≤ |s - t| := by
          rcases le_total t s with hle | hle
          · rw [Set.uIcc_of_le hle] at hu; rw [abs_sub_comm u s, abs_of_nonneg (sub_nonneg.mpr hu.2), abs_of_nonneg (sub_nonneg.mpr hle)]; linarith only [hu.1]
          · rw [Set.uIcc_of_ge hle] at hu; rw [abs_of_nonneg (sub_nonneg.mpr hu.1), abs_sub_comm s t, abs_of_nonneg (sub_nonneg.mpr hle)]; linarith only [hu.2]
        have hY_d : |flow1D w s u y - y| ≤ M₀ * |s - t| := by
          have := hode_s.2.2.2.1 u s; rw [hode_s.2.2.1] at this; nlinarith only [this, hus, hM₀]
        have hprod_d : dist (u, flow1D w s u y) (t, y) < δ := by
          rw [Prod.dist_eq, Real.dist_eq, Real.dist_eq]
          refine max_lt ?_ ?_
          · calc |u - t| ≤ |s - t| := hut
              _ < δ / (M₀ + 1) := hst
              _ ≤ δ := div_le_self hδ.le (by linarith only [hM₀])
          · calc |flow1D w s u y - y| ≤ M₀ * |s - t| := hY_d
              _ < (M₀ + 1) * (δ / (M₀ + 1)) := by nlinarith only [hst, hM₀, abs_nonneg (s - t), hδ']
              _ = δ := mul_div_cancel₀ δ (by linarith only [hM₀])
        exact (by simpa [Real.dist_eq] using hball hprod_d : |w u (flow1D w s u y) - w t y| < ε / 2).le
      have hcomp : Continuous (fun u => w u (flow1D w s u y) - w t y) :=
        (hw_cont.comp (continuous_id.prodMk hode_s.2.2.2.2.1)).sub continuous_const
      have hbd := abs_intervalIntegral_le_of_abs_le (hcomp.intervalIntegrable t s)
        (continuous_const.intervalIntegrable t s) hsmall
      rw [intervalIntegral.integral_const, smul_eq_mul, abs_mul, abs_of_nonneg (half_pos hε).le] at hbd
      rw [Real.dist_eq, slope_def_field]
      have heq : (flow1D w s t y - flow1D w t t y) / (s - t) - -w t y =
          (flow1D w s t y - flow1D w t t y + (s - t) * w t y) / (s - t) := by field_simp [hne']; ring
      rw [heq, hdiff_eq, abs_div, abs_neg]
      calc |∫ u in t..s, (w u (flow1D w s u y) - w t y)| / |s - t|
          ≤ (|s - t| * (ε / 2)) / |s - t| := div_le_div_of_nonneg_right hbd (abs_nonneg _)
        _ = ε / 2 := mul_div_cancel_left₀ _ (abs_ne_zero.mpr hne')
        _ < ε := half_lt_self hε
    have h0 : HasDerivAt (fun z => flow1D w t t₀ z) (flow1DJac w w_y t t₀ y) (flow1D w t t y) := by
      rw [(flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip t y).2.2.1]; exact hderiv_y0 t t₀ y
    have hcomp := h0.comp t hinner
    change HasDerivAt (fun s => flow1D w t t₀ (flow1D w s t y)) _ t at hcomp
    have hfn : (fun s => flow1D w t t₀ (flow1D w s t y)) = fun s => flow1D w s t₀ y :=
      funext fun s => hsg.2.1 s t t₀ y
    rw [hfn] at hcomp
    exact hcomp.congr_deriv (by ring)
  have hJ_cont : ∀ t₀, Continuous (fun p : ℝ × ℝ => flow1DJac w w_y p.1 t₀ p.2) := fun t₀ => by
    unfold flow1DJac
    refine Real.continuous_exp.comp ?_
    rw [continuous_iff_continuousAt]; intro ⟨t, y⟩
    have hF_cont : Continuous (fun q : (ℝ × ℝ) × ℝ => w_y q.2 (flow1D w q.1.1 q.2 q.1.2)) := by
      have hY_cont : Continuous (fun q : (ℝ × ℝ) × ℝ => flow1D w q.1.1 q.2 q.1.2) := by
        have hrew : (fun q : (ℝ × ℝ) × ℝ => flow1D w q.1.1 q.2 q.1.2) =
            fun q => flow1D w t₀ q.2 (flow1D w q.1.1 t₀ q.1.2) :=
          funext fun q => (hsg.2.1 q.1.1 t₀ q.2 q.1.2).symm
        rw [hrew]
        exact (hsg.2.2.2.2.1 t₀).comp (continuous_snd.prodMk ((hsg.2.2.2.2.2 t₀).comp continuous_fst))
      exact hwy_cont.comp (continuous_snd.prodMk hY_cont)
    rw [Metric.continuousAt_iff]; intro ε hε
    have hlim_fixed : ContinuousAt (fun p : ℝ × ℝ => ∫ s in t..t₀, w_y s (flow1D w p.1 s p.2)) (t, y) := by
      rcases le_total t t₀ with hle | hle
      · simp_rw [intervalIntegral.integral_of_le hle]
        exact MeasureTheory.continuousAt_of_dominated (bound := fun _ => M₁)
          (Eventually.of_forall fun p : ℝ × ℝ =>
            (hF_cont.comp (continuous_const.prodMk continuous_id : Continuous (fun s : ℝ => (p, s)))).aestronglyMeasurable)
          (Eventually.of_forall fun p => Eventually.of_forall fun s => by rw [Real.norm_eq_abs]; exact hwy_bd s _)
          (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top))
          (Eventually.of_forall fun s : ℝ =>
            (hF_cont.comp (continuous_id.prodMk continuous_const : Continuous (fun p : ℝ × ℝ => (p, s)))).continuousAt)
      · simp_rw [intervalIntegral.integral_of_ge hle]
        exact (MeasureTheory.continuousAt_of_dominated (bound := fun _ => M₁)
          (Eventually.of_forall fun p : ℝ × ℝ =>
            (hF_cont.comp (continuous_const.prodMk continuous_id : Continuous (fun s : ℝ => (p, s)))).aestronglyMeasurable)
          (Eventually.of_forall fun p => Eventually.of_forall fun s => by rw [Real.norm_eq_abs]; exact hwy_bd s _)
          (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top))
          (Eventually.of_forall fun s : ℝ =>
            (hF_cont.comp (continuous_id.prodMk continuous_const : Continuous (fun p : ℝ × ℝ => (p, s)))).continuousAt)).neg
    rcases Metric.continuousAt_iff.mp hlim_fixed (ε / 2) (half_pos hε) with ⟨δ₁, hδ₁, hball₁⟩
    let δ : ℝ := min δ₁ (ε / (2 * (M₁ + 1)))
    refine ⟨δ, lt_min hδ₁ (div_pos hε (by positivity)), fun ⟨t', y'⟩ hdist => ?_⟩
    have ht' : |t' - t| < δ := by
      have hd := hdist
      rw [Prod.dist_eq] at hd
      simpa [Real.dist_eq] using (le_max_left _ _).trans_lt hd
    have h1 : |(∫ s in t..t₀, w_y s (flow1D w t' s y')) - (∫ s in t..t₀, w_y s (flow1D w t s y))| < ε / 2 := by
      simpa [Real.dist_eq] using hball₁ (hdist.trans_le (min_le_left _ _))
    have hc' : Continuous (fun s : ℝ => w_y s (flow1D w t' s y')) :=
      hF_cont.comp (continuous_const.prodMk continuous_id : Continuous (fun s : ℝ => ((t', y'), s)))
    have hsplit : (∫ s in t'..t₀, w_y s (flow1D w t' s y')) - (∫ s in t..t₀, w_y s (flow1D w t s y)) =
        (∫ s in t'..t, w_y s (flow1D w t' s y')) +
        ((∫ s in t..t₀, w_y s (flow1D w t' s y')) - (∫ s in t..t₀, w_y s (flow1D w t s y))) := by
      rw [← intervalIntegral.integral_add_adjacent_intervals (hc'.intervalIntegrable t' t) (hc'.intervalIntegrable t t₀)]; ring
    rw [Real.dist_eq, hsplit]
    have h2 : |∫ s in t'..t, w_y s (flow1D w t' s y')| ≤ M₁ * |t' - t| := by
      have hbd := abs_intervalIntegral_le_of_abs_le (hc'.intervalIntegrable t' t)
        (continuous_const.intervalIntegrable t' t) fun s _ => hwy_bd s _
      rw [intervalIntegral.integral_const, smul_eq_mul, abs_mul, abs_of_nonneg hM₁, abs_sub_comm, mul_comm] at hbd
      exact hbd
    have h3 : M₁ * |t' - t| < ε / 2 := by
      have hdt : |t' - t| < ε / (2 * (M₁ + 1)) := ht'.trans_le (min_le_right _ _)
      calc M₁ * |t' - t| ≤ (M₁ + 1) * |t' - t| := mul_le_mul_of_nonneg_right (by linarith) (abs_nonneg _)
        _ < (M₁ + 1) * (ε / (2 * (M₁ + 1))) := mul_lt_mul_of_pos_left hdt (by linarith only [hM₁])
        _ = ε / 2 := by field_simp [show M₁ + 1 ≠ 0 by linarith only [hM₁]]
    have htri := abs_add_le (∫ s in t'..t, w_y s (flow1D w t' s y'))
      ((∫ s in t..t₀, w_y s (flow1D w t' s y')) - (∫ s in t..t₀, w_y s (flow1D w t s y)))
    linarith only [htri, h1, h2, h3]
  exact ⟨hJ_pos, hJ_deriv_t, hderiv_y0, hJ_inv, hderiv_t0, hJ_cont⟩

/-- 1D change-of-variables formula and Liouville bad-set measure bound. -/
theorem flow1D_changeOfVariables_and_liouville {w w_y : ℝ → ℝ → ℝ} {M₀ M₁ M₂ : ℝ}
    (hw_cont : Continuous (Function.uncurry w)) (hwy_cont : Continuous (Function.uncurry w_y))
    (hM₀ : 0 ≤ M₀) (hM₁ : 0 ≤ M₁) (hM₂ : 0 ≤ M₂)
    (hw_bd : ∀ t y, |w t y| ≤ M₀)
    (hw_deriv : ∀ t y, HasDerivAt (w t) (w_y t y) y)
    (hwy_bd : ∀ t y, |w_y t y| ≤ M₁)
    (hwy_lip : ∀ t y₁ y₂, |w_y t y₁ - w_y t y₂| ≤ M₂ * |y₁ - y₂|)
    (t₀ t : ℝ) :
    (∀ (S : Set ℝ), MeasurableSet S → ∀ g : ℝ → ℝ,
      ∫ y in (flow1D w t₀ t) '' S, g y = ∫ y₀ in S, g (flow1D w t₀ t y₀) * flow1DJac w w_y t₀ t y₀) ∧
    (∀ g : ℝ → ℝ, ∫ y : ℝ, g y = ∫ y₀ : ℝ, g (flow1D w t₀ t y₀) * flow1DJac w w_y t₀ t y₀) ∧
    (∀ (S : Set ℝ), MeasurableSet S → ∀ g : ℝ → ℝ≥0∞,
      ∫⁻ y in (flow1D w t₀ t) '' S, g y = ∫⁻ y₀ in S, ENNReal.ofReal (flow1DJac w w_y t₀ t y₀) * g (flow1D w t₀ t y₀)) ∧
    (t₀ ≤ t → ∀ (S : Set ℝ), MeasurableSet S →
      volume ((flow1D w t₀ t) '' S) ≤ volume S + ∫⁻ s in Set.Icc t₀ t, ∫⁻ y : ℝ, ENNReal.ofReal |w_y s y|) := by
  have hw_lip : ∀ s y₁ y₂, |w s y₁ - w s y₂| ≤ M₁ * |y₁ - y₂| := fun s y₁ y₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun y _ => (hw_deriv s y).differentiableAt)
      (fun y _ => by rw [(hw_deriv s y).deriv, Real.norm_eq_abs]; exact hwy_bd s y)
      convex_univ (Set.mem_univ y₂) (Set.mem_univ y₁)
    simpa [Real.norm_eq_abs] using h
  have hsg := flow1D_semigroup_and_lip hw_cont hM₀ hM₁ hw_bd hw_lip
  have hvar := flow1D_variational_derivs hw_cont hwy_cont hM₀ hM₁ hM₂ hw_bd hw_deriv hwy_bd hwy_lip
  have hinj : ∀ s, Function.Injective (flow1D w t₀ s) := fun s y₁ y₂ heq => by
    have := congrArg (flow1D w s t₀) heq; rwa [hsg.2.2.1, hsg.2.2.1] at this
  have hsurj : ∀ s, Function.Surjective (flow1D w t₀ s) := fun s y => ⟨flow1D w s t₀ y, hsg.2.2.2.1 t₀ s y⟩
  have hcov_set : ∀ (S : Set ℝ), MeasurableSet S → ∀ g : ℝ → ℝ,
      ∫ y in (flow1D w t₀ t) '' S, g y = ∫ y₀ in S, g (flow1D w t₀ t y₀) * flow1DJac w w_y t₀ t y₀ := fun S hS g => by
    have h := MeasureTheory.integral_image_eq_integral_abs_deriv_smul hS
      (fun y₀ _ => (hvar.2.2.1 t₀ t y₀).hasDerivWithinAt) (hinj t).injOn g
    rw [h]; refine setIntegral_congr_fun hS fun y₀ _ => ?_
    rw [smul_eq_mul, abs_of_pos (hvar.1 t₀ t y₀), mul_comm]
  have hcov_univ : ∀ g : ℝ → ℝ, ∫ y : ℝ, g y = ∫ y₀ : ℝ, g (flow1D w t₀ t y₀) * flow1DJac w w_y t₀ t y₀ := fun g => by
    have h := hcov_set Set.univ MeasurableSet.univ g
    rw [Set.image_univ, Set.range_eq_univ.mpr (hsurj t), Measure.restrict_univ] at h
    exact h
  have hcov_lin : ∀ s (S : Set ℝ), MeasurableSet S → ∀ g : ℝ → ℝ≥0∞,
      ∫⁻ y in (flow1D w t₀ s) '' S, g y = ∫⁻ y₀ in S, ENNReal.ofReal (flow1DJac w w_y t₀ s y₀) * g (flow1D w t₀ s y₀) := by
    intro s S hS g
    have h := MeasureTheory.lintegral_image_eq_lintegral_abs_deriv_mul hS
      (fun y₀ _ => (hvar.2.2.1 t₀ s y₀).hasDerivWithinAt) (hinj s).injOn g
    rw [h]; refine setLIntegral_congr_fun hS fun y₀ _ => ?_
    rw [abs_of_pos (hvar.1 t₀ s y₀)]
  refine ⟨hcov_set, hcov_univ, hcov_lin t, fun hle S hS => ?_⟩
  have hvol : volume ((flow1D w t₀ t) '' S) = ∫⁻ y₀ in S, ENNReal.ofReal (flow1DJac w w_y t₀ t y₀) := by
    have h := hcov_lin t S hS (fun _ => 1)
    simpa [setLIntegral_one] using h
  rw [hvol]
  have hJ_le : ∀ y₀ : ℝ, ENNReal.ofReal (flow1DJac w w_y t₀ t y₀) ≤
      1 + ∫⁻ s in Set.Icc t₀ t, ENNReal.ofReal (|w_y s (flow1D w t₀ s y₀)| * flow1DJac w w_y t₀ s y₀) := fun y₀ => by
    have hYc := (flow1D_ode hw_cont hM₀ hM₁ hw_bd hw_lip t₀ y₀).2.2.2.2.1
    have hJc : Continuous (fun s => flow1DJac w w_y t₀ s y₀) :=
      continuous_iff_continuousAt.mpr fun s => (hvar.2.1 t₀ s y₀).continuousAt
    have hprod_c : Continuous (fun s => w_y s (flow1D w t₀ s y₀) * flow1DJac w w_y t₀ s y₀) :=
      (hwy_cont.comp (continuous_id.prodMk hYc)).mul hJc
    have hftc : flow1DJac w w_y t₀ t y₀ - 1 =
        ∫ s in t₀..t, w_y s (flow1D w t₀ s y₀) * flow1DJac w w_y t₀ s y₀ := by
      have h := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun s _ => hvar.2.1 t₀ s y₀) (hprod_c.intervalIntegrable t₀ t)
      have hJ0 : flow1DJac w w_y t₀ t₀ y₀ = 1 := by unfold flow1DJac; rw [intervalIntegral.integral_same, Real.exp_zero]
      rw [h, hJ0]
    have hR_le : flow1DJac w w_y t₀ t y₀ ≤ 1 + ∫ s in t₀..t, |w_y s (flow1D w t₀ s y₀)| * flow1DJac w w_y t₀ s y₀ := by
      have h1 : ∫ s in t₀..t, w_y s (flow1D w t₀ s y₀) * flow1DJac w w_y t₀ s y₀ ≤
          ∫ s in t₀..t, |w_y s (flow1D w t₀ s y₀)| * flow1DJac w w_y t₀ s y₀ :=
        intervalIntegral.integral_mono_on hle (hprod_c.intervalIntegrable t₀ t)
          ((hwy_cont.comp (continuous_id.prodMk hYc)).abs.mul hJc |>.intervalIntegrable t₀ t) fun s _ =>
            mul_le_mul_of_nonneg_right (le_abs_self _) (hvar.1 t₀ s y₀).le
      linarith only [hftc, h1]
    have hof : ENNReal.ofReal (∫ s in t₀..t, |w_y s (flow1D w t₀ s y₀)| * flow1DJac w w_y t₀ s y₀) =
        ∫⁻ s in Set.Icc t₀ t, ENNReal.ofReal (|w_y s (flow1D w t₀ s y₀)| * flow1DJac w w_y t₀ s y₀) := by
      have hint_Icc : IntegrableOn (fun s => |w_y s (flow1D w t₀ s y₀)| * flow1DJac w w_y t₀ s y₀) (Set.Icc t₀ t) volume :=
        ((hwy_cont.comp (continuous_id.prodMk hYc)).abs.mul hJc).integrableOn_Icc
      rw [intervalIntegral.integral_of_le hle, ← integral_Icc_eq_integral_Ioc,
        ofReal_integral_eq_lintegral_ofReal hint_Icc
          (Eventually.of_forall fun s => mul_nonneg (abs_nonneg _) (hvar.1 t₀ s y₀).le)]
    calc ENNReal.ofReal (flow1DJac w w_y t₀ t y₀)
        ≤ ENNReal.ofReal (1 + ∫ s in t₀..t, |w_y s (flow1D w t₀ s y₀)| * flow1DJac w w_y t₀ s y₀) :=
          ENNReal.ofReal_le_ofReal hR_le
      _ = 1 + ∫⁻ s in Set.Icc t₀ t, ENNReal.ofReal (|w_y s (flow1D w t₀ s y₀)| * flow1DJac w w_y t₀ s y₀) := by
          rw [ENNReal.ofReal_add zero_le_one (intervalIntegral.integral_nonneg hle fun _ _ => mul_nonneg (abs_nonneg _) (hvar.1 t₀ _ y₀).le),
            ENNReal.ofReal_one, hof]
  have hF_meas : Measurable (fun p : ℝ × ℝ => ENNReal.ofReal (|w_y p.2 (flow1D w t₀ p.2 p.1)| * flow1DJac w w_y t₀ p.2 p.1)) := by
    have hY_c : Continuous (fun p : ℝ × ℝ => flow1D w t₀ p.2 p.1) := (hsg.2.2.2.2.1 t₀).comp (continuous_snd.prodMk continuous_fst)
    have hJ_c : Continuous (fun p : ℝ × ℝ => flow1DJac w w_y t₀ p.2 p.1) := by
      have hrew : (fun p : ℝ × ℝ => flow1DJac w w_y t₀ p.2 p.1) =
          fun p => (flow1DJac w w_y p.2 t₀ (flow1D w t₀ p.2 p.1))⁻¹ := funext fun p => by rw [hvar.2.2.2.1, inv_inv]
      rw [hrew]; exact ((hvar.2.2.2.2.2 t₀).comp (continuous_snd.prodMk hY_c)).inv₀ fun p => (hvar.1 _ _ _).ne'
    exact ENNReal.measurable_ofReal.comp (((hwy_cont.comp (continuous_snd.prodMk hY_c)).abs.mul hJ_c).measurable)
  calc ∫⁻ y₀ in S, ENNReal.ofReal (flow1DJac w w_y t₀ t y₀)
      ≤ ∫⁻ y₀ in S, (1 + ∫⁻ s in Set.Icc t₀ t, ENNReal.ofReal (|w_y s (flow1D w t₀ s y₀)| * flow1DJac w w_y t₀ s y₀)) :=
        setLIntegral_mono' hS fun y₀ _ => hJ_le y₀
    _ = volume S + ∫⁻ y₀ in S, ∫⁻ s in Set.Icc t₀ t, ENNReal.ofReal (|w_y s (flow1D w t₀ s y₀)| * flow1DJac w w_y t₀ s y₀) := by
        rw [lintegral_add_left measurable_const, setLIntegral_one]
    _ ≤ volume S + ∫⁻ y₀ : ℝ, ∫⁻ s in Set.Icc t₀ t, ENNReal.ofReal (|w_y s (flow1D w t₀ s y₀)| * flow1DJac w w_y t₀ s y₀) :=
        add_le_add le_rfl (setLIntegral_le_lintegral S _)
    _ = volume S + ∫⁻ s in Set.Icc t₀ t, ∫⁻ y₀ : ℝ, ENNReal.ofReal (|w_y s (flow1D w t₀ s y₀)| * flow1DJac w w_y t₀ s y₀) := by
        congr 1; exact lintegral_lintegral_swap hF_meas.aemeasurable
    _ = volume S + ∫⁻ s in Set.Icc t₀ t, ∫⁻ y : ℝ, ENNReal.ofReal |w_y s y| := by
        congr 1; refine setLIntegral_congr_fun measurableSet_Icc fun s _ => ?_
        have h := hcov_lin s Set.univ MeasurableSet.univ (fun y => ENNReal.ofReal |w_y s y|)
        rw [Set.image_univ, Set.range_eq_univ.mpr (hsurj s), Measure.restrict_univ] at h
        rw [h]; refine lintegral_congr fun y₀ => ?_
        rw [← ENNReal.ofReal_mul (hvar.1 t₀ s y₀).le, mul_comm]

/-- Total Fréchet differentiability on `Fin 2 → ℝ` from continuous partial derivatives. -/
theorem hasFDerivAt_fin2_of_partials {f f₀ f₁ : (Fin 2 → ℝ) → ℝ}
    (hf₀_c : Continuous f₀) (hf₁_c : Continuous f₁)
    (hd₀ : ∀ x, HasDerivAt (fun s => f (vec2 s (x 1))) (f₀ x) (x 0))
    (hd₁ : ∀ x, HasDerivAt (fun s => f (vec2 (x 0) s)) (f₁ x) (x 1)) (x : Fin 2 → ℝ) :
    HasFDerivAt f (f₀ x • ContinuousLinearMap.proj (R := ℝ) (0 : Fin 2) +
      f₁ x • ContinuousLinearMap.proj (R := ℝ) (1 : Fin 2)) x := by
  let L : (Fin 2 → ℝ) →L[ℝ] ℝ :=
    f₀ x • ContinuousLinearMap.proj (R := ℝ) (0 : Fin 2) +
    f₁ x • ContinuousLinearMap.proj (R := ℝ) (1 : Fin 2)
  rw [hasFDerivAt_iff_isLittleO_nhds_zero, Asymptotics.isLittleO_iff]
  intro c hc
  rcases Metric.continuousAt_iff.mp (hf₀_c.continuousAt (x := x)) (c / 2) (half_pos hc) with ⟨δ₀, hδ₀, hb₀⟩
  rcases Metric.continuousAt_iff.mp (hf₁_c.continuousAt (x := x)) (c / 2) (half_pos hc) with ⟨δ₁, hδ₁, hb₁⟩
  filter_upwards [Metric.ball_mem_nhds (0 : Fin 2 → ℝ) (lt_min hδ₀ hδ₁)] with h hh
  have hh_lt : ‖h‖ < min δ₀ δ₁ := by simpa [Metric.mem_ball, dist_zero_right] using hh
  have h0_le : |h 0| ≤ ‖h‖ := by simpa [Real.norm_eq_abs] using norm_le_pi_norm h 0
  have h1_le : |h 1| ≤ ‖h‖ := by simpa [Real.norm_eq_abs] using norm_le_pi_norm h 1
  have hL : L h = f₀ x * h 0 + f₁ x * h 1 := by simp [L]
  have hxh : x + h = vec2 (x 0 + h 0) (x 1 + h 1) := by ext i; fin_cases i <;> simp [vec2]
  have hx0 : x = vec2 (x 0) (x 1) := by ext i; fin_cases i <;> simp [vec2]
  have hterm0 : |f (vec2 (x 0 + h 0) (x 1 + h 1)) - f (vec2 (x 0) (x 1 + h 1)) - f₀ x * h 0| ≤ (c / 2) * |h 0| := by
    let g : ℝ → ℝ := fun s => f (vec2 s (x 1 + h 1)) - f₀ x * s
    have hgd : ∀ s, HasDerivAt g (f₀ (vec2 s (x 1 + h 1)) - f₀ x) s := fun s => by
      have h1 : HasDerivAt (fun r => f (vec2 r (x 1 + h 1))) (f₀ (vec2 s (x 1 + h 1))) s := by
        simpa [vec2] using hd₀ (vec2 s (x 1 + h 1))
      exact h1.sub (((hasDerivAt_id' s).const_mul (f₀ x)).congr_deriv (mul_one _))
    have hrew : f (vec2 (x 0 + h 0) (x 1 + h 1)) - f (vec2 (x 0) (x 1 + h 1)) - f₀ x * h 0 = g (x 0 + h 0) - g (x 0) := by
      dsimp only [g]; ring
    rw [hrew]
    rcases lt_trichotomy (x 0) (x 0 + h 0) with hlt | heq | hgt
    · rcases exists_hasDerivAt_eq_slope g _ hlt
          (fun s _ => (hgd s).continuousAt.continuousWithinAt) (fun s _ => hgd s) with ⟨ξ, hξ, hcs⟩
      have hdist : dist (vec2 ξ (x 1 + h 1)) x < δ₀ := by
        rw [dist_pi_lt_iff hδ₀]; intro i; fin_cases i
        · change |ξ - x 0| < δ₀
          rw [abs_of_pos (sub_pos.mpr hξ.1)]
          have h1 : ξ - x 0 < h 0 := by linarith only [hξ.2]
          have h2 : h 0 ≤ |h 0| := le_abs_self _
          linarith only [h1, h2, h0_le, hh_lt, min_le_left δ₀ δ₁]
        · change |(x 1 + h 1) - x 1| < δ₀
          rw [add_sub_cancel_left]
          exact h1_le.trans_lt (hh_lt.trans_le (min_le_left _ _))
      have hval : |f₀ (vec2 ξ (x 1 + h 1)) - f₀ x| < c / 2 := by simpa [Real.dist_eq] using hb₀ hdist
      have hg_eq : g (x 0 + h 0) - g (x 0) = (f₀ (vec2 ξ (x 1 + h 1)) - f₀ x) * h 0 := by
        have := ((eq_div_iff (show x 0 + h 0 - x 0 ≠ 0 by linarith only [hlt])).mp hcs).symm
        simpa [add_sub_cancel_left] using this
      rw [hg_eq, abs_mul]; exact mul_le_mul_of_nonneg_right hval.le (abs_nonneg _)
    · rw [← heq, sub_self, abs_zero]; positivity
    · rcases exists_hasDerivAt_eq_slope g _ hgt
          (fun s _ => (hgd s).continuousAt.continuousWithinAt) (fun s _ => hgd s) with ⟨ξ, hξ, hcs⟩
      have hdist : dist (vec2 ξ (x 1 + h 1)) x < δ₀ := by
        rw [dist_pi_lt_iff hδ₀]; intro i; fin_cases i
        · change |ξ - x 0| < δ₀
          have : |ξ - x 0| ≤ |h 0| := by rw [abs_sub_comm ξ (x 0), abs_of_pos (sub_pos.mpr hξ.2), abs_of_neg (by linarith only [hgt] : h 0 < 0)]; linarith only [hξ.1]
          exact this.trans_lt (h0_le.trans_lt (hh_lt.trans_le (min_le_left _ _)))
        · change |(x 1 + h 1) - x 1| < δ₀
          rw [add_sub_cancel_left]
          exact h1_le.trans_lt (hh_lt.trans_le (min_le_left _ _))
      have hval : |f₀ (vec2 ξ (x 1 + h 1)) - f₀ x| < c / 2 := by simpa [Real.dist_eq] using hb₀ hdist
      have hg_eq : g (x 0 + h 0) - g (x 0) = (f₀ (vec2 ξ (x 1 + h 1)) - f₀ x) * h 0 := by
        have := ((eq_div_iff (show x 0 - (x 0 + h 0) ≠ 0 by linarith only [hgt])).mp hcs).symm
        linarith only [this]
      rw [hg_eq, abs_mul]; exact mul_le_mul_of_nonneg_right hval.le (abs_nonneg _)
  have hterm1 : |f (vec2 (x 0) (x 1 + h 1)) - f (vec2 (x 0) (x 1)) - f₁ x * h 1| ≤ (c / 2) * |h 1| := by
    let g : ℝ → ℝ := fun s => f (vec2 (x 0) s) - f₁ x * s
    have hgd : ∀ s, HasDerivAt g (f₁ (vec2 (x 0) s) - f₁ x) s := fun s => by
      have h1 : HasDerivAt (fun r => f (vec2 (x 0) r)) (f₁ (vec2 (x 0) s)) s := by
        simpa [vec2] using hd₁ (vec2 (x 0) s)
      exact h1.sub (((hasDerivAt_id' s).const_mul (f₁ x)).congr_deriv (mul_one _))
    have hrew : f (vec2 (x 0) (x 1 + h 1)) - f (vec2 (x 0) (x 1)) - f₁ x * h 1 = g (x 1 + h 1) - g (x 1) := by
      dsimp only [g]; ring
    rw [hrew]
    rcases lt_trichotomy (x 1) (x 1 + h 1) with hlt | heq | hgt
    · rcases exists_hasDerivAt_eq_slope g _ hlt
          (fun s _ => (hgd s).continuousAt.continuousWithinAt) (fun s _ => hgd s) with ⟨ξ, hξ, hcs⟩
      have hdist : dist (vec2 (x 0) ξ) x < δ₁ := by
        rw [dist_pi_lt_iff hδ₁]; intro i; fin_cases i
        · change |x 0 - x 0| < δ₁; rw [sub_self, abs_zero]; exact hδ₁
        · change |ξ - x 1| < δ₁
          rw [abs_of_pos (sub_pos.mpr hξ.1)]
          have : ξ - x 1 ≤ |h 1| := by rw [abs_of_pos (by linarith only [hlt] : 0 < h 1)]; linarith only [hξ.2]
          exact this.trans_lt (h1_le.trans_lt (hh_lt.trans_le (min_le_right _ _)))
      have hval : |f₁ (vec2 (x 0) ξ) - f₁ x| < c / 2 := by simpa [Real.dist_eq] using hb₁ hdist
      have hg_eq : g (x 1 + h 1) - g (x 1) = (f₁ (vec2 (x 0) ξ) - f₁ x) * h 1 := by
        have := ((eq_div_iff (show x 1 + h 1 - x 1 ≠ 0 by linarith only [hlt])).mp hcs).symm
        simpa [add_sub_cancel_left] using this
      rw [hg_eq, abs_mul]; exact mul_le_mul_of_nonneg_right hval.le (abs_nonneg _)
    · rw [← heq, sub_self, abs_zero]; positivity
    · rcases exists_hasDerivAt_eq_slope g _ hgt
          (fun s _ => (hgd s).continuousAt.continuousWithinAt) (fun s _ => hgd s) with ⟨ξ, hξ, hcs⟩
      have hdist : dist (vec2 (x 0) ξ) x < δ₁ := by
        rw [dist_pi_lt_iff hδ₁]; intro i; fin_cases i
        · change |x 0 - x 0| < δ₁; rw [sub_self, abs_zero]; exact hδ₁
        · change |ξ - x 1| < δ₁
          have : |ξ - x 1| ≤ |h 1| := by rw [abs_sub_comm ξ (x 1), abs_of_pos (sub_pos.mpr hξ.2), abs_of_neg (by linarith only [hgt] : h 1 < 0)]; linarith only [hξ.1]
          exact this.trans_lt (h1_le.trans_lt (hh_lt.trans_le (min_le_right _ _)))
      have hval : |f₁ (vec2 (x 0) ξ) - f₁ x| < c / 2 := by simpa [Real.dist_eq] using hb₁ hdist
      have hg_eq : g (x 1 + h 1) - g (x 1) = (f₁ (vec2 (x 0) ξ) - f₁ x) * h 1 := by
        have := ((eq_div_iff (show x 1 - (x 1 + h 1) ≠ 0 by linarith only [hgt])).mp hcs).symm
        linarith only [this]
      rw [hg_eq, abs_mul]; exact mul_le_mul_of_nonneg_right hval.le (abs_nonneg _)
  rw [Real.norm_eq_abs, hL, hxh]
  have hsplit : f (vec2 (x 0 + h 0) (x 1 + h 1)) - f x - (f₀ x * h 0 + f₁ x * h 1) =
      (f (vec2 (x 0 + h 0) (x 1 + h 1)) - f (vec2 (x 0) (x 1 + h 1)) - f₀ x * h 0) +
      (f (vec2 (x 0) (x 1 + h 1)) - f (vec2 (x 0) (x 1)) - f₁ x * h 1) := by rw [← hx0]; ring
  rw [hsplit]
  calc _ ≤ (c / 2) * |h 0| + (c / 2) * |h 1| := (abs_add_le _ _).trans (add_le_add hterm0 hterm1)
    _ ≤ (c / 2) * ‖h‖ + (c / 2) * ‖h‖ := add_le_add (mul_le_mul_of_nonneg_left h0_le (half_pos hc).le) (mul_le_mul_of_nonneg_left h1_le (half_pos hc).le)
    _ = c * ‖h‖ := by ring

/-- Global 2D characteristic diffeomorphism product change-of-variables bound:
for any `C²` velocity `v` with `|v| ≤ 1/10`, the backward-label map `Ψ(x, y) = (x₀(x, y), y₀(x, y))`
is globally injective with `|det DΨ| = (1 + v²)(∂₀ x₀)(∂₁ y₀) ≥ (∂₀ x₀)(∂₁ y₀) > 0`, yielding
`∫ p, A(x₀(p)) B(y₀(p)) (∂₀ x₀(p)) (∂₁ y₀(p)) ≤ (∫ A) (∫ B)`. -/
theorem charPsi_2D_product_bound {v v_d0 v_d1 : (Fin 2 → ℝ) → ℝ} {M₁ M₂ : ℝ}
    (hv_c : Continuous v) (hv0_c : Continuous v_d0) (hv1_c : Continuous v_d1)
    (hM₁ : 0 ≤ M₁) (hM₂ : 0 ≤ M₂)
    (hv_bd : ∀ p, |v p| ≤ 1 / 10)
    (hv_d0 : ∀ p, HasDerivAt (fun s : ℝ => v (p + s • stdBasis2 0)) (v_d0 p) 0)
    (hv_d1 : ∀ p, HasDerivAt (fun s : ℝ => v (p + s • stdBasis2 1)) (v_d1 p) 0)
    (hv0_bd : ∀ p, |v_d0 p| ≤ M₁) (hv1_bd : ∀ p, |v_d1 p| ≤ M₁)
    (hv0_lip : ∀ s x₁ x₂, |v_d0 (vec2 x₁ s) - v_d0 (vec2 x₂ s)| ≤ M₂ * |x₁ - x₂|)
    (hv1_lip : ∀ s y₁ y₂, |v_d1 (vec2 s y₁) - v_d1 (vec2 s y₂)| ≤ M₂ * |y₁ - y₂|)
    {A B : ℝ → ℝ} (hA_nn : ∀ x, 0 ≤ A x) (hB_nn : ∀ y, 0 ≤ B y)
    (hA_int : Integrable A volume) (hB_int : Integrable B volume) :
    let wH : ℝ → ℝ → ℝ := fun t y => v (vec2 t y)
    let wHy : ℝ → ℝ → ℝ := fun t y => v_d1 (vec2 t y)
    let wV : ℝ → ℝ → ℝ := fun t x => -v (vec2 x t)
    let wVx : ℝ → ℝ → ℝ := fun t x => -v_d0 (vec2 x t)
    let x0 : (Fin 2 → ℝ) → ℝ := fun p => flow1D wV (p 1) (-2) (p 0)
    let y0 : (Fin 2 → ℝ) → ℝ := fun p => flow1D wH (p 0) (-2) (p 1)
    let dx0 : (Fin 2 → ℝ) → ℝ := fun p => flow1DJac wV wVx (p 1) (-2) (p 0)
    let dy0 : (Fin 2 → ℝ) → ℝ := fun p => flow1DJac wH wHy (p 0) (-2) (p 1)
    (∀ p, 0 < dx0 p ∧ 0 < dy0 p) ∧
    (Integrable (fun p => A (x0 p) * B (y0 p) * dx0 p * dy0 p) volume ∧
      ∫ p : Fin 2 → ℝ, A (x0 p) * B (y0 p) * dx0 p * dy0 p ≤ (∫ u, A u) * (∫ u, B u)) := by
  intro wH wHy wV wVx x0 y0 dx0 dy0
  have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
    continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
  have hwH_c : Continuous (Function.uncurry wH) := hv_c.comp hvec_c
  have hwHy_c : Continuous (Function.uncurry wHy) := hv1_c.comp hvec_c
  have hwV_c : Continuous (Function.uncurry wV) := (hv_c.comp (hvec_c.comp (continuous_snd.prodMk continuous_fst))).neg
  have hwVx_c : Continuous (Function.uncurry wVx) := (hv0_c.comp (hvec_c.comp (continuous_snd.prodMk continuous_fst))).neg
  have hwH_d : ∀ t y, HasDerivAt (wH t) (wHy t y) y := fun t y => by
    have h0 : HasDerivAt (fun s : ℝ => v (vec2 t y + s • stdBasis2 1)) (v_d1 (vec2 t y)) (y - y) := by
      simpa only [sub_self] using hv_d1 (vec2 t y)
    have hg : HasDerivAt (fun s : ℝ => s - y) 1 y := by simpa using (hasDerivAt_id' y).sub_const y
    have h := HasDerivAt.comp (h := fun s : ℝ => s - y) y h0 hg
    change HasDerivAt (fun s => v (vec2 t y + (s - y) • stdBasis2 1)) _ y at h
    have hfn : (fun s => v (vec2 t y + (s - y) • stdBasis2 1)) = wH t := funext fun s => by
      dsimp only [wH]; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
    rw [hfn] at h; exact h.congr_deriv (mul_one _)
  have hwV_d : ∀ t x, HasDerivAt (wV t) (wVx t x) x := fun t x => by
    have h0 : HasDerivAt (fun s : ℝ => v (vec2 x t + s • stdBasis2 0)) (v_d0 (vec2 x t)) (x - x) := by
      simpa only [sub_self] using hv_d0 (vec2 x t)
    have hg : HasDerivAt (fun s : ℝ => s - x) 1 x := by simpa using (hasDerivAt_id' x).sub_const x
    have h := (HasDerivAt.comp (h := fun s : ℝ => s - x) x h0 hg).neg
    change HasDerivAt (fun s => -v (vec2 x t + (s - x) • stdBasis2 0)) _ x at h
    have hfn : (fun s => -v (vec2 x t + (s - x) • stdBasis2 0)) = wV t := funext fun s => by
      dsimp only [wV]; congr 2; ext i; fin_cases i <;> simp [vec2, stdBasis2]
    rw [hfn] at h; exact h.congr_deriv (by unfold wVx; ring)
  have hwH_lip : ∀ t y₁ y₂, |wH t y₁ - wH t y₂| ≤ M₁ * |y₁ - y₂| := fun t y₁ y₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun y _ => (hwH_d t y).differentiableAt)
      (fun y _ => by rw [(hwH_d t y).deriv, Real.norm_eq_abs]; exact hv1_bd _) convex_univ (Set.mem_univ y₂) (Set.mem_univ y₁)
    simpa [Real.norm_eq_abs] using h
  have hwV_lip : ∀ t x₁ x₂, |wV t x₁ - wV t x₂| ≤ M₁ * |x₁ - x₂| := fun t x₁ x₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun x _ => (hwV_d t x).differentiableAt)
      (fun x _ => by rw [(hwV_d t x).deriv, Real.norm_eq_abs]; simp only [wVx, abs_neg]; exact hv0_bd _) convex_univ (Set.mem_univ x₂) (Set.mem_univ x₁)
    simpa [Real.norm_eq_abs] using h
  have hsgH := flow1D_semigroup_and_lip hwH_c (by norm_num : (0 : ℝ) ≤ 1 / 10) hM₁ (fun t y => hv_bd _) hwH_lip
  have hsgV := flow1D_semigroup_and_lip hwV_c (by norm_num : (0 : ℝ) ≤ 1 / 10) hM₁ (fun t x => by simp only [wV, abs_neg]; exact hv_bd _) hwV_lip
  have hvarH := flow1D_variational_derivs hwH_c hwHy_c (by norm_num : (0 : ℝ) ≤ 1 / 10) hM₁ hM₂
    (fun t y => hv_bd _) hwH_d (fun t y => hv1_bd _) hv1_lip
  have hvarV := flow1D_variational_derivs hwV_c hwVx_c (by norm_num : (0 : ℝ) ≤ 1 / 10) hM₁ hM₂
    (fun t x => by simp only [wV, abs_neg]; exact hv_bd _) hwV_d
    (fun t x => by simp only [wVx, abs_neg]; exact hv0_bd _)
    (fun t x₁ x₂ => by simp only [wVx, neg_sub_neg, abs_sub_comm]; exact hv0_lip t x₁ x₂)
  let Ψ : (Fin 2 → ℝ) → (Fin 2 → ℝ) := fun p => vec2 (x0 p) (y0 p)
  have hΨ_inj : Function.Injective Ψ := by
    intro p q heq
    have hx0_eq : x0 p = x0 q := by simpa [Ψ, vec2] using congr_fun heq 0
    have hy0_eq : y0 p = y0 q := by simpa [Ψ, vec2] using congr_fun heq 1
    let a0 := x0 p; let b0 := y0 p
    have hp1 : p 1 = flow1D wH (-2) (p 0) b0 := (hsgH.2.2.2.1 (-2) (p 0) (p 1)).symm
    have hq1 : q 1 = flow1D wH (-2) (q 0) b0 := by dsimp only [b0]; rw [hy0_eq]; exact (hsgH.2.2.2.1 (-2) (q 0) (q 1)).symm
    have hp0 : p 0 = flow1D wV (-2) (flow1D wH (-2) (p 0) b0) a0 := by rw [← hp1]; exact (hsgV.2.2.2.1 (-2) (p 1) (p 0)).symm
    have hq0 : q 0 = flow1D wV (-2) (flow1D wH (-2) (q 0) b0) a0 := by
      dsimp only [a0]; rw [← hq1, hx0_eq]; exact (hsgV.2.2.2.1 (-2) (q 1) (q 0)).symm
    let g : ℝ → ℝ := fun s => flow1D wV (-2) (flow1D wH (-2) s b0) a0
    have hgd : ∀ s, HasDerivAt g (wV (flow1D wH (-2) s b0) (g s) * wH s (flow1D wH (-2) s b0)) s := fun s =>
      ((flow1D_ode hwV_c (by norm_num : (0 : ℝ) ≤ 1 / 10) hM₁ (fun t x => by simp only [wV, abs_neg]; exact hv_bd _) hwV_lip (-2) a0).2.2.2.2.2 _).comp s
        ((flow1D_ode hwH_c (by norm_num : (0 : ℝ) ≤ 1 / 10) hM₁ (fun t y => hv_bd _) hwH_lip (-2) b0).2.2.2.2.2 s)
    have hglip : |g (p 0) - g (q 0)| ≤ (1 / 100 : ℝ) * |p 0 - q 0| := by
      have h := Convex.norm_image_sub_le_of_norm_deriv_le (C := (1 / 100 : ℝ))
        (fun s _ => (hgd s).differentiableAt)
        (fun s _ => by
          rw [(hgd s).deriv, Real.norm_eq_abs, abs_mul]
          have h1 : |wV (flow1D wH (-2) s b0) (g s)| ≤ 1 / 10 := by simp only [wV, abs_neg]; exact hv_bd _
          have h2 : |wH s (flow1D wH (-2) s b0)| ≤ 1 / 10 := hv_bd _
          exact (mul_le_mul h1 h2 (abs_nonneg _) (by norm_num)).trans (by norm_num : (1 / 10 : ℝ) * (1 / 10) ≤ 1 / 100))
        convex_univ (Set.mem_univ (q 0)) (Set.mem_univ (p 0))
      simpa [Real.norm_eq_abs] using h
    dsimp only [g] at hglip
    rw [← hp0, ← hq0] at hglip
    have hpq0 : p 0 = q 0 := sub_eq_zero.mp (abs_nonpos_iff.mp (by linarith only [hglip, abs_nonneg (p 0 - q 0)]))
    have hpq1 : p 1 = q 1 := by rw [hp1, hq1, hpq0]
    ext i; fin_cases i; exact hpq0; exact hpq1
  let Lx0 : (Fin 2 → ℝ) → (Fin 2 → ℝ) →L[ℝ] ℝ := fun p =>
    dx0 p • ContinuousLinearMap.proj (R := ℝ) (0 : Fin 2) +
    (v p * dx0 p) • ContinuousLinearMap.proj (R := ℝ) (1 : Fin 2)
  let Ly0 : (Fin 2 → ℝ) → (Fin 2 → ℝ) →L[ℝ] ℝ := fun p =>
    (-v p * dy0 p) • ContinuousLinearMap.proj (R := ℝ) (0 : Fin 2) +
    dy0 p • ContinuousLinearMap.proj (R := ℝ) (1 : Fin 2)
  let DΨ : (Fin 2 → ℝ) → (Fin 2 → ℝ) →L[ℝ] (Fin 2 → ℝ) := fun p =>
    ContinuousLinearMap.pi fun i : Fin 2 => if i = 0 then Lx0 p else Ly0 p
  have hdx0_c : Continuous dx0 :=
    Continuous.comp (g := fun p : ℝ × ℝ => flow1DJac wV wVx p.1 (-2) p.2)
      (f := fun p : Fin 2 → ℝ => (p 1, p 0))
      (hvarV.2.2.2.2.2 (-2)) ((continuous_apply (1 : Fin 2)).prodMk (continuous_apply (0 : Fin 2)))
  have hdy0_c : Continuous dy0 :=
    Continuous.comp (g := fun p : ℝ × ℝ => flow1DJac wH wHy p.1 (-2) p.2)
      (f := fun p : Fin 2 → ℝ => (p 0, p 1))
      (hvarH.2.2.2.2.2 (-2)) ((continuous_apply (0 : Fin 2)).prodMk (continuous_apply (1 : Fin 2)))
  have hΨ_fderiv : ∀ p, HasFDerivAt Ψ (DΨ p) p := fun p => by
    have hx_fd : HasFDerivAt x0 (Lx0 p) p := hasFDerivAt_fin2_of_partials hdx0_c (hv_c.mul hdx0_c)
      (fun q => by simpa [x0, dx0, vec2] using hvarV.2.2.1 (q 1) (-2) (q 0))
      (fun q => by
        have hq : vec2 (q 0) (q 1) = q := by ext i; fin_cases i <;> rfl
        have h := hvarV.2.2.2.2.1 (-2) (q 1) (q 0)
        simpa [x0, dx0, wV, vec2, hq, neg_neg] using h) p
    have hy_fd : HasFDerivAt y0 (Ly0 p) p := hasFDerivAt_fin2_of_partials ((hv_c.neg).mul hdy0_c) hdy0_c
      (fun q => by
        have hq : vec2 (q 0) (q 1) = q := by ext i; fin_cases i <;> rfl
        have h := hvarH.2.2.2.2.1 (-2) (q 0) (q 1)
        simpa [y0, dy0, wH, vec2, hq] using h)
      (fun q => by simpa [y0, dy0, vec2] using hvarH.2.2.1 (q 0) (-2) (q 1)) p
    have hpi : HasFDerivAt (fun q i => if i = 0 then x0 q else y0 q) (DΨ p) p :=
      hasFDerivAt_pi.mpr fun i => by fin_cases i; simpa using hx_fd; simpa using hy_fd
    have hfn : (fun q i => if i = 0 then x0 q else y0 q) = Ψ := funext fun q => by ext i; fin_cases i <;> rfl
    rwa [hfn] at hpi
  have hdet : ∀ p, |(DΨ p).det| = (1 + (v p) ^ 2) * dx0 p * dy0 p := fun p => by
    have hdet_eq : (DΨ p).det = (1 + (v p) ^ 2) * dx0 p * dy0 p := by
      change LinearMap.det (DΨ p).toLinearMap = _
      rw [← LinearMap.det_toMatrix', Matrix.det_fin_two]
      simp [LinearMap.toMatrix'_apply, DΨ, Lx0, Ly0]
      ring
    rw [hdet_eq, abs_of_pos (mul_pos (mul_pos (by positivity) (hvarV.1 _ _ _)) (hvarH.1 _ _ _))]
  let F : (Fin 2 → ℝ) → ℝ := fun z => A (z 0) * B (z 1)
  have hF_int : Integrable F volume := by
    have hprod : Integrable (fun q : ℝ × ℝ => A q.1 * B q.2) volume := by
      rw [Measure.volume_eq_prod]; exact hA_int.mul_prod hB_int
    have hcomp : F = (fun q : ℝ × ℝ => A q.1 * B q.2) ∘ fin2EquivProd := funext fun z => rfl
    rw [hcomp]; exact fin2EquivProd_measurePreserving.integrable_comp_of_integrable hprod
  have hF_int_val : ∫ z : Fin 2 → ℝ, F z = (∫ u, A u) * (∫ u, B u) := by
    have hcomp : ∫ z : Fin 2 → ℝ, F z = ∫ z : Fin 2 → ℝ, (fun q : ℝ × ℝ => A q.1 * B q.2) (fin2EquivProd z) := rfl
    rw [hcomp, fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => A q.1 * B q.2),
      Measure.volume_eq_prod, integral_prod_mul]
  have hcov := MeasureTheory.integral_image_eq_integral_abs_det_fderiv_smul volume MeasurableSet.univ
    (fun p _ => (hΨ_fderiv p).hasFDerivWithinAt) hΨ_inj.injOn F
  have hint_full : Integrable (fun p => |(DΨ p).det| • F (Ψ p)) volume := by
    have h := (MeasureTheory.integrableOn_image_iff_integrableOn_abs_det_fderiv_smul volume MeasurableSet.univ
      (fun p _ => (hΨ_fderiv p).hasFDerivWithinAt) hΨ_inj.injOn F).mp hF_int.integrableOn
    simpa [integrableOn_univ] using h
  have hdet_nn : ∀ p, 0 ≤ |(DΨ p).det| • F (Ψ p) := fun p => by
    rw [smul_eq_mul, hdet p]; simp only [F, Ψ, vec2_zero, vec2_one]
    exact mul_nonneg (mul_nonneg (mul_nonneg (by positivity) (hvarV.1 _ _ _).le) (hvarH.1 _ _ _).le)
      (mul_nonneg (hA_nn _) (hB_nn _))
  have hdom_int : Integrable (fun p => A (x0 p) * B (y0 p) * dx0 p * dy0 p) volume := by
    have hrew : (fun p => A (x0 p) * B (y0 p) * dx0 p * dy0 p) =
        fun p => (1 / (1 + (v p) ^ 2)) * (|(DΨ p).det| • F (Ψ p)) := funext fun p => by
      rw [smul_eq_mul, hdet p]; simp only [F, Ψ, vec2_zero, vec2_one]
      have hne : 1 + (v p) ^ 2 ≠ 0 := by positivity
      field_simp [hne]
    rw [hrew]
    refine hint_full.mono'
      (((continuous_const.div (continuous_const.add (hv_c.pow 2)) fun p => ne_of_gt (by positivity : 0 < 1 + (v p) ^ 2)).aestronglyMeasurable).mul hint_full.aestronglyMeasurable)
      (Eventually.of_forall fun p => ?_)
    rw [Real.norm_eq_abs, abs_mul, abs_of_pos (by positivity : 0 < 1 / (1 + (v p) ^ 2)), abs_of_nonneg (hdet_nn p)]
    calc (1 / (1 + (v p) ^ 2)) * (|(DΨ p).det| • F (Ψ p))
        ≤ 1 * (|(DΨ p).det| • F (Ψ p)) :=
          mul_le_mul_of_nonneg_right (div_le_one_of_le₀ (by nlinarith only [sq_nonneg (v p)]) (by positivity)) (hdet_nn p)
      _ = |(DΨ p).det| • F (Ψ p) := one_mul _
  refine ⟨fun p => ⟨hvarV.1 _ _ _, hvarH.1 _ _ _⟩, hdom_int, ?_⟩
  have hle1 : ∫ p : Fin 2 → ℝ, A (x0 p) * B (y0 p) * dx0 p * dy0 p ≤ ∫ p : Fin 2 → ℝ, |(DΨ p).det| • F (Ψ p) := by
    refine integral_mono hdom_int hint_full fun p => ?_
    rw [smul_eq_mul, hdet p]; simp only [F, Ψ, vec2_zero, vec2_one]
    have hnn : 0 ≤ A (x0 p) * B (y0 p) * dx0 p * dy0 p :=
      mul_nonneg (mul_nonneg (mul_nonneg (hA_nn _) (hB_nn _)) (hvarV.1 _ _ _).le) (hvarH.1 _ _ _).le
    nlinarith only [hnn, sq_nonneg (v p)]
  rw [Measure.restrict_univ] at hcov
  calc ∫ p : Fin 2 → ℝ, A (x0 p) * B (y0 p) * dx0 p * dy0 p
      ≤ ∫ p : Fin 2 → ℝ, |(DΨ p).det| • F (Ψ p) := hle1
    _ = ∫ z in Ψ '' Set.univ, F z := hcov.symm
    _ ≤ ∫ z : Fin 2 → ℝ, F z := setIntegral_le_integral hF_int (Eventually.of_forall fun z => mul_nonneg (hA_nn _) (hB_nn _))
    _ = (∫ u, A u) * (∫ u, B u) := hF_int_val

end SquarePacking
