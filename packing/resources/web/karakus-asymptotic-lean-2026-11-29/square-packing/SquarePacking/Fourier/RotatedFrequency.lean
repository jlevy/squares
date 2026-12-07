module

public import SquarePacking.Fourier.Averaging
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Sinc
import Mathlib.Analysis.Real.Pi.Bounds

/-! # Fourier means of a slightly rotated unit square

For mixed integer modes the two zeroth-order factors vanish at zero
rotation. Their product has a signed quadratic leading term and a cubic
error uniform in the two mode numbers. The ratio of the mode numbers can
be large in either direction.
-/

@[expose] public section
noncomputable section

namespace SquarePacking.Fourier

theorem modeMean_eq_sinc (a : ℝ) : modeMean a = (Real.sinc (Real.pi * a) : ℂ) := by
  by_cases ha : a = 0
  · subst a
    norm_num [modeMean, unitAverage, mode]
  have h (u : ℝ) : mode a u = (Real.cos (2 * Real.pi * (a * u)) : ℂ) +
      (Real.sin (2 * Real.pi * (a * u)) : ℂ) * Complex.I := by
    simp [mode, gridPhase, Circle.coe_exp, Complex.exp_mul_I]
  change (∫ u in -(1 / 2 : ℝ)..1 / 2, mode a u) = _
  rw [integral_mode_eq ha, h, h, show 2 * Real.pi * (a * (1 / 2)) = Real.pi * a by ring,
    show 2 * Real.pi * (a * -(1 / 2)) = -(Real.pi * a) by ring, Real.cos_neg, Real.sin_neg,
    Real.sinc_of_ne_zero (mul_ne_zero Real.pi_ne_zero ha), frequency]
  push_cast
  field_simp
  ring

private theorem mul_sinc (x : ℝ) : x * Real.sinc x = Real.sin x := by
  by_cases hx : x = 0
  · simp [hx]
  rw [Real.sinc_of_ne_zero hx]
  field_simp

private theorem abs_sinc_sub_one {x : ℝ} (hx : |x| < Real.pi / 2) : |Real.sinc x - 1| ≤ |x| := by
  rw [abs_of_nonpos (sub_nonpos.mpr (Real.sinc_le_one _))]
  have h := Real.abs_cos_sub_cos_le 0 x
  simp only [Real.cos_zero, zero_sub, abs_neg] at h
  linarith [Real.cos_le_sinc hx, le_abs_self (1 - Real.cos x)]

private theorem abs_sin_sub_self {x : ℝ} (hx : |x| < Real.pi / 2) :
    |Real.sin x - x| ≤ |x| ^ 2 := by
  rw [← mul_sinc, show x * Real.sinc x - x = x * (Real.sinc x - 1) by ring, abs_mul, sq]
  exact mul_le_mul_of_nonneg_left (abs_sinc_sub_one hx) (abs_nonneg _)

def rotatedFrequency (m n : ℤ) (θ : ℝ) : ℝ := m * Real.cos θ + n * Real.sin θ

private theorem rotated_factor {m n : ℤ} (hm : m ≠ 0) (hn : n ≠ 0) {M θ : ℝ}
    (hmM : |(m : ℝ)| ≤ M) (hnM : |(n : ℝ)| ≤ M) (hsmall : M * |θ| ≤ 1 / 8) :
    let a := rotatedFrequency m n θ
    |(m : ℝ)| / 2 ≤ |a| ∧ |a| ≤ 2 * |(m : ℝ)| ∧
      ∃ w : ℝ, Real.sinc (Real.pi * a) = (-1 : ℝ) ^ m * (n / (m : ℝ)) * w ∧
        |w| ≤ 4 * |θ| ∧ |w - θ| ≤ 26 * M * |θ| ^ 2 := by
  intro a
  let t := |θ|
  let v := Real.sin θ + (m / (n : ℝ)) * (Real.cos θ - 1)
  let Δ := a - m
  have hm₁ : 1 ≤ |(m : ℝ)| := by exact_mod_cast Int.one_le_abs hm
  have hn₁ : 1 ≤ |(n : ℝ)| := by exact_mod_cast Int.one_le_abs hn
  have hm₀ : (m : ℝ) ≠ 0 := by exact_mod_cast hm
  have hn₀ : (n : ℝ) ≠ 0 := by exact_mod_cast hn
  have hM : 1 ≤ M := hm₁.trans hmM
  have ht : 0 ≤ t := abs_nonneg θ
  have htM : M * t ≤ 1 / 8 := hsmall
  have ht₁ : t ≤ 1 / 8 := (le_mul_of_one_le_left ht hM).trans htM
  have hθ : |θ| < Real.pi / 2 := by change t < _; linarith [Real.pi_gt_three]
  have hmn : |m / (n : ℝ)| ≤ M := by
    rw [abs_div, div_le_iff₀ (abs_pos.mpr hn₀)]
    exact hmM.trans (le_mul_of_one_le_right (by linarith) hn₁)
  have hc : |Real.cos θ - 1| ≤ t ^ 2 := by
    rw [abs_of_nonpos (sub_nonpos.mpr (Real.cos_le_one _))]
    change _ ≤ |θ| ^ 2
    rw [sq_abs]
    linarith [Real.one_sub_sq_div_two_le_cos (x := θ), sq_nonneg θ]
  have hcorr : |m / (n : ℝ) * (Real.cos θ - 1)| ≤ M * t ^ 2 := by
    rw [abs_mul]
    exact mul_le_mul hmn hc (abs_nonneg _) (by linarith)
  have hv : |v| ≤ 2 * t := by
    have hi : M * t ^ 2 ≤ t := by nlinarith only [ht, mul_le_mul_of_nonneg_right htM ht]
    exact (abs_add_le ..).trans (by linarith only [Real.abs_sin_le_abs (x := θ), hcorr, hi])
  have hvθ : |v - θ| ≤ 2 * M * t ^ 2 := by
    rw [show v - θ = (Real.sin θ - θ) + m / (n : ℝ) * (Real.cos θ - 1) by dsimp [v]; ring]
    apply (abs_add_le ..).trans
    nlinarith only [abs_sin_sub_self hθ, hcorr, le_mul_of_one_le_left (sq_nonneg t) hM]
  have hd : Δ = n * v := by dsimp [Δ, a, rotatedFrequency, v]; field_simp; ring
  have hΔ : |Δ| ≤ 2 * M * t := by
    rw [hd, abs_mul]
    exact (mul_le_mul hnM hv (abs_nonneg _) (by linarith)).trans_eq (by ring)
  have hΔ₀ : |Δ| ≤ 1 / 4 := by linarith
  have hab := abs_abs_sub_abs_le_abs_sub a (m : ℝ)
  have ha₁ : |(m : ℝ)| / 2 ≤ |a| := by linarith [abs_le.mp (hab.trans hΔ₀)]
  have ha₂ : |a| ≤ 2 * |(m : ℝ)| := by linarith [abs_le.mp (hab.trans hΔ₀)]
  have hap : 0 < |a| := by linarith
  have ha := abs_pos.mp hap
  let D := m / a
  let S := Real.sinc (Real.pi * Δ)
  have hD : |D| ≤ 2 := by
    rw [abs_div, div_le_iff₀ hap]; linarith
  have hD' : |D - 1| ≤ 4 * M * t := by
    change |m / a - 1| ≤ _
    rw [div_sub_one ha, abs_div, abs_sub_comm, div_le_iff₀ hap]
    have hh : 1 / 2 ≤ |a| := by linarith
    nlinarith only [hΔ, mul_le_mul_of_nonneg_right hh (show 0 ≤ M * t by positivity)]
  have hS : |S| ≤ 1 := Real.abs_sinc_le_one _
  have hS' : |S - 1| ≤ 8 * M * t := by
    have hh : |Real.pi * Δ| ≤ Real.pi * (1 / 4) := by rw [abs_mul, abs_of_pos Real.pi_pos]; gcongr
    apply (abs_sinc_sub_one (by linarith [Real.pi_pos] : |Real.pi * Δ| < Real.pi / 2)).trans
    rw [abs_mul, abs_of_pos Real.pi_pos]
    exact (mul_le_mul Real.pi_lt_four.le hΔ (abs_nonneg _) (by norm_num)).trans_eq (by ring)
  let w := D * S * v
  refine ⟨ha₁, ha₂, w, ?_, ?_, ?_⟩
  · have hsin : Real.sin (Real.pi * a) = (-1 : ℝ) ^ m * (Real.pi * Δ * S) := by
      rw [mul_sinc, ← Real.sin_add_int_mul_pi]
      congr 1; dsimp [Δ]; ring
    rw [Real.sinc_of_ne_zero (mul_ne_zero Real.pi_ne_zero ha), hsin, hd]
    dsimp only [w, D]
    field_simp
  · change |D * S * v| ≤ _
    rw [abs_mul, abs_mul]
    exact (mul_le_mul (mul_le_mul hD hS (abs_nonneg _) (by norm_num)) hv (abs_nonneg _)
      (by norm_num)).trans_eq (by ring)
  · have h₁ : |(D - 1) * S * v| ≤ (4 * M * t) * (2 * t) := by
      rw [abs_mul, abs_mul]
      exact mul_le_mul ((mul_le_of_le_one_right (abs_nonneg _) hS).trans hD') hv
        (abs_nonneg _) (by positivity)
    have h₂ : |(S - 1) * v| ≤ (8 * M * t) * (2 * t) := by
      rw [abs_mul]
      exact mul_le_mul hS' hv (abs_nonneg _) (by positivity)
    rw [show w - θ = (D - 1) * S * v + (S - 1) * v + (v - θ) by dsimp [w]; ring]
    apply (abs_add_le ..).trans
    nlinarith only [abs_add_le ((D - 1) * S * v) ((S - 1) * v), h₁, h₂, hvθ]

/-- The signed leading coefficient of §6, with an explicit uniform cubic remainder.
The second frequency is `n cos θ - m sin θ`. -/
theorem rotated_modeMean_product {m n : ℤ} (hm : m ≠ 0) (hn : n ≠ 0) {M θ : ℝ}
    (hmM : |(m : ℝ)| ≤ M) (hnM : |(n : ℝ)| ≤ M) (hsmall : M * |θ| ≤ 1 / 8) :
    let a := rotatedFrequency m n θ
    let b := rotatedFrequency n m (-θ)
    |(m : ℝ)| / 2 ≤ |a| ∧ |(n : ℝ)| / 2 ≤ |b| ∧
      ‖modeMean a‖ ≤ 4 * (|(n : ℝ)| / |(m : ℝ)|) * |θ| ∧
      ‖modeMean b‖ ≤ 4 * (|(m : ℝ)| / |(n : ℝ)|) * |θ| ∧
      ‖modeMean a * modeMean b + (-1 : ℂ) ^ (m + n) * θ ^ 2‖ ≤ 130 * M * |θ| ^ 3 := by
  intro a b
  obtain ⟨ha, _, u, hu, hu₁, hu₂⟩ := rotated_factor hm hn hmM hnM hsmall
  obtain ⟨hb, _, v, hv, hv₁, hv₂⟩ := rotated_factor hn hm hnM hmM (θ := -θ)
    (by simpa only [abs_neg] using hsmall)
  simp only [abs_neg, sub_neg_eq_add] at hv₁ hv₂
  have sgn (k : ℤ) : |(-1 : ℝ) ^ k| = 1 := by simp [abs_zpow]
  have factor {k j : ℤ} {z w : ℝ}
      (he : Real.sinc (Real.pi * z) = (-1 : ℝ) ^ k * (j / (k : ℝ)) * w) (hw : |w| ≤ 4 * |θ|) :
      ‖modeMean z‖ ≤ 4 * (|(j : ℝ)| / |(k : ℝ)|) * |θ| := by
    rw [modeMean_eq_sinc, Complex.norm_real, Real.norm_eq_abs, he, abs_mul, abs_mul, sgn,
      one_mul, abs_div]
    exact (mul_le_mul_of_nonneg_left hw (by positivity)).trans_eq (by ring)
  refine ⟨ha, hb, factor hu hu₁, factor hv hv₁, ?_⟩
  have hm₀ : (m : ℝ) ≠ 0 := by exact_mod_cast hm
  have hn₀ : (n : ℝ) ≠ 0 := by exact_mod_cast hn
  have hprod : Real.sinc (Real.pi * a) * Real.sinc (Real.pi * b) =
      (-1 : ℝ) ^ (m + n) * (u * v) := by
    rw [hu, hv, zpow_add₀ (by norm_num : (-1 : ℝ) ≠ 0)]
    field_simp
  have he : modeMean a * modeMean b + (-1 : ℂ) ^ (m + n) * θ ^ 2 =
      ((-1 : ℝ) ^ (m + n) * (u * v + θ ^ 2) : ℝ) := by
    rw [modeMean_eq_sinc, modeMean_eq_sinc, ← Complex.ofReal_mul, hprod]
    push_cast
    ring
  rw [he, Complex.norm_real, Real.norm_eq_abs, abs_mul, sgn, one_mul,
    show u * v + θ ^ 2 = u * (v + θ) - θ * (u - θ) by ring]
  apply (abs_sub ..).trans
  rw [abs_mul, abs_mul]
  have hM := (abs_nonneg (m : ℝ)).trans hmM
  nlinarith only [mul_le_mul hu₁ hv₂ (abs_nonneg _) (by positivity : 0 ≤ 4 * |θ|),
    mul_le_mul_of_nonneg_left hu₂ (abs_nonneg θ)]

end SquarePacking.Fourier
