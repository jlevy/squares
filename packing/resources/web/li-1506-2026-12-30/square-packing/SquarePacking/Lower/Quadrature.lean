module

public import SquarePacking.Foundations
public import Mathlib.Analysis.SpecialFunctions.Complex.Circle
public import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds

/-!
# Smooth Ramp, 2D FTC Overlap Caps, Box Integration by Parts, and Square Quadrature
(`SquarePacking.Lower.Quadrature`)

Provides the analytic quadrature building blocks used for the level-set mask, harmonic flux,
and characteristic-flow estimates:
1. Explicit degree-9 `C^4` Hermite ramp `eta9` on `[1/2, 1]` with derivatives `eta9_d1..d4`
   and uniform derivative bounds;
2. 2D fundamental theorem of calculus sup-to-`L^1` bound (`ftc2D_sup_le_L1`) and geometric
   box-overlap caps (`overlap_cap_11`, `overlap_cap_7`);
3. Exact `[0, L]^2` 4-corner and 4-edge integration by parts for the harmonic kernel
   `H12_kernel` (`ibp_H12_box_lower`);
4. Exact rotated unit-square moments for `exp(2πi (s₁ x₀ + s₂ x₁))` and `H12_kernel`,
   including quadratic bounds, linear moment bounds, and positivity on near-lattice squares.
-/

@[expose] public section

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

/-! ## Section 1: Explicit `C^4` Degree-9 Hermite Ramp `eta9` -/

/-- Base degree-9 Hermite polynomial on `[0, 1]`. -/
def hermite9Poly (u : ℝ) : ℝ :=
  126 * u ^ 5 - 420 * u ^ 6 + 540 * u ^ 7 - 315 * u ^ 8 + 70 * u ^ 9

def hermite9Poly_d1 (u : ℝ) : ℝ := 630 * u ^ 4 * (1 - u) ^ 4
def hermite9Poly_d2 (u : ℝ) : ℝ := 2520 * u ^ 3 * (1 - u) ^ 3 * (1 - 2 * u)
def hermite9Poly_d3 (u : ℝ) : ℝ := 2520 * u ^ 2 * (1 - u) ^ 2 * (3 - 14 * u + 14 * u ^ 2)
def hermite9Poly_d4 (u : ℝ) : ℝ := 15120 * u * (1 - u) * (1 - 2 * u) * (1 - 7 * u + 7 * u ^ 2)

/-- Smooth `C^4` ramp `eta9 : ℝ → [0, 1]` vanishing on `(-∞, 1/2]` and equal to `1` on `[1, ∞)`. -/
def eta9 (s : ℝ) : ℝ :=
  if s ≤ 1 / 2 then 0 else if 1 ≤ s then 1 else hermite9Poly (2 * s - 1)

def eta9_d1 (s : ℝ) : ℝ :=
  if 1 / 2 < s ∧ s < 1 then 2 * hermite9Poly_d1 (2 * s - 1) else 0

def eta9_d2 (s : ℝ) : ℝ :=
  if 1 / 2 < s ∧ s < 1 then 4 * hermite9Poly_d2 (2 * s - 1) else 0

def eta9_d3 (s : ℝ) : ℝ :=
  if 1 / 2 < s ∧ s < 1 then 8 * hermite9Poly_d3 (2 * s - 1) else 0

def eta9_d4 (s : ℝ) : ℝ :=
  if 1 / 2 < s ∧ s < 1 then 16 * hermite9Poly_d4 (2 * s - 1) else 0

theorem hermite9Poly_derivs (u : ℝ) :
    HasDerivAt hermite9Poly (hermite9Poly_d1 u) u ∧
    HasDerivAt hermite9Poly_d1 (hermite9Poly_d2 u) u ∧
    HasDerivAt hermite9Poly_d2 (hermite9Poly_d3 u) u ∧
    HasDerivAt hermite9Poly_d3 (hermite9Poly_d4 u) u := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · unfold hermite9Poly hermite9Poly_d1
    have h := ((((((hasDerivAt_id' u).pow 5).const_mul 126).sub (((hasDerivAt_id' u).pow 6).const_mul 420)).add
      (((hasDerivAt_id' u).pow 7).const_mul 540)).sub (((hasDerivAt_id' u).pow 8).const_mul 315)).add
      (((hasDerivAt_id' u).pow 9).const_mul 70)
    exact h.congr_deriv (by ring)
  · unfold hermite9Poly_d1 hermite9Poly_d2
    have h1 : HasDerivAt (fun t : ℝ => (1 - t) ^ 4) (-4 * (1 - u) ^ 3) u :=
      (((hasDerivAt_const u (1 : ℝ)).sub (hasDerivAt_id' u)).pow 4).congr_deriv
        (by simp only [Pi.sub_apply]; ring)
    have h := (((hasDerivAt_id' u).pow 4).const_mul 630).mul h1
    exact h.congr_deriv (by simp only [Pi.pow_apply]; ring)
  · unfold hermite9Poly_d2 hermite9Poly_d3
    have h1 : HasDerivAt (fun t : ℝ => (1 - t) ^ 3) (-3 * (1 - u) ^ 2) u :=
      (((hasDerivAt_const u (1 : ℝ)).sub (hasDerivAt_id' u)).pow 3).congr_deriv
        (by simp only [Pi.sub_apply]; ring)
    have h2 : HasDerivAt (fun t : ℝ => 1 - 2 * t) (-2) u :=
      ((hasDerivAt_const u (1 : ℝ)).sub ((hasDerivAt_id' u).const_mul 2)).congr_deriv (by ring)
    have h := ((((hasDerivAt_id' u).pow 3).const_mul 2520).mul h1).mul h2
    exact h.congr_deriv (by simp only [Pi.mul_apply, Pi.pow_apply]; ring)
  · unfold hermite9Poly_d3 hermite9Poly_d4
    have h1 : HasDerivAt (fun t : ℝ => (1 - t) ^ 2) (-2 * (1 - u)) u :=
      (((hasDerivAt_const u (1 : ℝ)).sub (hasDerivAt_id' u)).pow 2).congr_deriv
        (by simp only [Pi.sub_apply]; ring)
    have h2 : HasDerivAt (fun t : ℝ => 3 - 14 * t + 14 * t ^ 2) (-14 + 28 * u) u :=
      (((hasDerivAt_const u (3 : ℝ)).sub ((hasDerivAt_id' u).const_mul 14)).add
        (((hasDerivAt_id' u).pow 2).const_mul 14)).congr_deriv (by ring)
    have h := ((((hasDerivAt_id' u).pow 2).const_mul 2520).mul h1).mul h2
    exact h.congr_deriv (by simp only [Pi.mul_apply, Pi.pow_apply]; ring)

private theorem glue_interval_hasDerivAt {f f' g g' : ℝ → ℝ} {cL cR : ℝ}
    (hf_le : ∀ s ≤ 1 / 2, f s = cL) (hf_ge : ∀ s, 1 ≤ s → f s = cR)
    (hf_mid : ∀ s, 1 / 2 < s → s < 1 → f s = g s)
    (hf'_eq : ∀ s, f' s = if 1 / 2 < s ∧ s < 1 then g' s else 0)
    (hg_deriv : ∀ s, HasDerivAt g (g' s) s)
    (hgL : g (1 / 2) = cL) (hgR : g 1 = cR) (hg'L : g' (1 / 2) = 0) (hg'R : g' 1 = 0) (s : ℝ) :
    HasDerivAt f (f' s) s := by
  rw [hf'_eq]
  rcases lt_trichotomy s (1 / 2) with hlt | rfl | hgt
  · simp only [show ¬ (1 / 2 < s ∧ s < 1) by intro h; linarith only [h.1, hlt], ↓reduceIte]
    refine (hasDerivAt_const s cL).congr_of_eventuallyEq ?_
    filter_upwards [Iio_mem_nhds hlt] with t ht; exact hf_le t ht.le
  · simp only [show ¬ ((1 / 2 : ℝ) < 1 / 2 ∧ (1 / 2 : ℝ) < 1) by intro h; linarith only [h.1], ↓reduceIte]
    have hL : HasDerivWithinAt f 0 (Set.Iic (1 / 2 : ℝ)) (1 / 2) := by
      refine (hasDerivAt_const (1 / 2 : ℝ) cL).hasDerivWithinAt.congr_of_eventuallyEq_of_mem ?_ (Set.mem_Iic.mpr le_rfl)
      filter_upwards [self_mem_nhdsWithin] with t ht; exact hf_le t ht
    have hR : HasDerivWithinAt f 0 (Set.Ici (1 / 2 : ℝ)) (1 / 2) := by
      have hbase : HasDerivAt g 0 (1 / 2) := hg'L ▸ hg_deriv (1 / 2)
      refine hbase.hasDerivWithinAt.congr_of_eventuallyEq_of_mem ?_ (Set.mem_Ici.mpr le_rfl)
      filter_upwards [nhdsWithin_le_nhds (Iio_mem_nhds (by norm_num : (1 / 2 : ℝ) < 1)), self_mem_nhdsWithin] with t ht1 ht2
      rcases lt_or_eq_of_le ht2 with hlt' | rfl
      · exact hf_mid t hlt' ht1
      · rw [hf_le _ le_rfl, hgL]
    rw [hasDerivAt_iff_tendsto_slope]
    have h1 : Tendsto (slope f (1 / 2)) (𝓝[<] (1 / 2)) (𝓝 0) :=
      (hasDerivWithinAt_iff_tendsto_slope.mp hL).mono_left (nhdsWithin_mono _ fun t ht => ⟨ht.le, ht.ne⟩)
    have h2 : Tendsto (slope f (1 / 2)) (𝓝[>] (1 / 2)) (𝓝 0) :=
      (hasDerivWithinAt_iff_tendsto_slope.mp hR).mono_left (nhdsWithin_mono _ fun t ht => ⟨ht.le, ht.ne'⟩)
    have hu := h1.sup h2
    rwa [← nhdsWithin_union, Set.Iio_union_Ioi] at hu
  · rcases lt_trichotomy s 1 with hlt1 | rfl | hgt1
    · simp only [hgt, hlt1, and_self, ↓reduceIte]
      refine (hg_deriv s).congr_of_eventuallyEq ?_
      filter_upwards [Ioo_mem_nhds hgt hlt1] with t ht; exact hf_mid t ht.1 ht.2
    · simp only [show ¬ ((1 / 2 : ℝ) < 1 ∧ (1 : ℝ) < 1) by intro h; linarith only [h.2], ↓reduceIte]
      have hL : HasDerivWithinAt f 0 (Set.Iic (1 : ℝ)) 1 := by
        have hbase : HasDerivAt g 0 1 := hg'R ▸ hg_deriv 1
        refine hbase.hasDerivWithinAt.congr_of_eventuallyEq_of_mem ?_ (Set.mem_Iic.mpr le_rfl)
        filter_upwards [nhdsWithin_le_nhds (Ioi_mem_nhds (by norm_num : (1 / 2 : ℝ) < 1)), self_mem_nhdsWithin] with t ht1 ht2
        rcases lt_or_eq_of_le ht2 with hlt' | rfl
        · exact hf_mid t ht1 hlt'
        · rw [hf_ge _ le_rfl, hgR]
      have hR : HasDerivWithinAt f 0 (Set.Ici (1 : ℝ)) 1 := by
        refine (hasDerivAt_const (1 : ℝ) cR).hasDerivWithinAt.congr_of_eventuallyEq_of_mem ?_ (Set.mem_Ici.mpr le_rfl)
        filter_upwards [self_mem_nhdsWithin] with t ht; exact hf_ge t ht
      rw [hasDerivAt_iff_tendsto_slope]
      have h1 : Tendsto (slope f 1) (𝓝[<] (1 : ℝ)) (𝓝 0) :=
        (hasDerivWithinAt_iff_tendsto_slope.mp hL).mono_left (nhdsWithin_mono _ fun t ht => ⟨ht.le, ht.ne⟩)
      have h2 : Tendsto (slope f 1) (𝓝[>] (1 : ℝ)) (𝓝 0) :=
        (hasDerivWithinAt_iff_tendsto_slope.mp hR).mono_left (nhdsWithin_mono _ fun t ht => ⟨ht.le, ht.ne'⟩)
      have hu := h1.sup h2
      rwa [← nhdsWithin_union, Set.Iio_union_Ioi] at hu
    · simp only [show ¬ (1 / 2 < s ∧ s < 1) by intro h; linarith only [h.2, hgt1], ↓reduceIte]
      refine (hasDerivAt_const s cR).congr_of_eventuallyEq ?_
      filter_upwards [Ioi_mem_nhds hgt1] with t ht; exact hf_ge t ht.le

theorem eta9_hasDerivAt_all (s : ℝ) :
    HasDerivAt eta9 (eta9_d1 s) s ∧
    HasDerivAt eta9_d1 (eta9_d2 s) s ∧
    HasDerivAt eta9_d2 (eta9_d3 s) s ∧
    HasDerivAt eta9_d3 (eta9_d4 s) s := by
  have hlin : ∀ t : ℝ, HasDerivAt (fun x : ℝ => 2 * x - 1) 2 t := fun t =>
    (((hasDerivAt_id' t).const_mul 2).sub_const 1).congr_deriv (by ring)
  refine ⟨?_, ?_, ?_, ?_⟩
  · exact glue_interval_hasDerivAt (f := eta9) (f' := eta9_d1)
      (g := fun t => hermite9Poly (2 * t - 1)) (g' := fun t => 2 * hermite9Poly_d1 (2 * t - 1))
      (cL := 0) (cR := 1)
      (fun t ht => by unfold eta9; simp only [ht, ↓reduceIte])
      (fun t ht => by unfold eta9; simp only [show ¬ t ≤ 1 / 2 by linarith only [ht], ht, ↓reduceIte])
      (fun t ht1 ht2 => by unfold eta9; simp only [not_le.mpr ht1, not_le.mpr ht2, ↓reduceIte])
      (fun _ => rfl)
      (fun t => by
        have h := (hermite9Poly_derivs (2 * t - 1)).1.comp t (hlin t)
        exact h.congr_deriv (by ring))
      (by unfold hermite9Poly; norm_num) (by unfold hermite9Poly; norm_num)
      (by unfold hermite9Poly_d1; norm_num) (by unfold hermite9Poly_d1; norm_num) s
  · exact glue_interval_hasDerivAt (f := eta9_d1) (f' := eta9_d2)
      (g := fun t => 2 * hermite9Poly_d1 (2 * t - 1)) (g' := fun t => 4 * hermite9Poly_d2 (2 * t - 1))
      (cL := 0) (cR := 0)
      (fun t ht => by unfold eta9_d1; simp only [show ¬ (1 / 2 < t ∧ t < 1) by intro h; linarith only [h.1, ht], ↓reduceIte])
      (fun t ht => by unfold eta9_d1; simp only [show ¬ (1 / 2 < t ∧ t < 1) by intro h; linarith only [h.2, ht], ↓reduceIte])
      (fun t ht1 ht2 => by unfold eta9_d1; simp only [ht1, ht2, and_self, ↓reduceIte])
      (fun _ => rfl)
      (fun t => by
        have h := ((hermite9Poly_derivs (2 * t - 1)).2.1.comp t (hlin t)).const_mul 2
        exact h.congr_deriv (by ring))
      (by unfold hermite9Poly_d1; norm_num) (by unfold hermite9Poly_d1; norm_num)
      (by unfold hermite9Poly_d2; norm_num) (by unfold hermite9Poly_d2; norm_num) s
  · exact glue_interval_hasDerivAt (f := eta9_d2) (f' := eta9_d3)
      (g := fun t => 4 * hermite9Poly_d2 (2 * t - 1)) (g' := fun t => 8 * hermite9Poly_d3 (2 * t - 1))
      (cL := 0) (cR := 0)
      (fun t ht => by unfold eta9_d2; simp only [show ¬ (1 / 2 < t ∧ t < 1) by intro h; linarith only [h.1, ht], ↓reduceIte])
      (fun t ht => by unfold eta9_d2; simp only [show ¬ (1 / 2 < t ∧ t < 1) by intro h; linarith only [h.2, ht], ↓reduceIte])
      (fun t ht1 ht2 => by unfold eta9_d2; simp only [ht1, ht2, and_self, ↓reduceIte])
      (fun _ => rfl)
      (fun t => by
        have h := ((hermite9Poly_derivs (2 * t - 1)).2.2.1.comp t (hlin t)).const_mul 4
        exact h.congr_deriv (by ring))
      (by unfold hermite9Poly_d2; norm_num) (by unfold hermite9Poly_d2; norm_num)
      (by unfold hermite9Poly_d3; norm_num) (by unfold hermite9Poly_d3; norm_num) s
  · exact glue_interval_hasDerivAt (f := eta9_d3) (f' := eta9_d4)
      (g := fun t => 8 * hermite9Poly_d3 (2 * t - 1)) (g' := fun t => 16 * hermite9Poly_d4 (2 * t - 1))
      (cL := 0) (cR := 0)
      (fun t ht => by unfold eta9_d3; simp only [show ¬ (1 / 2 < t ∧ t < 1) by intro h; linarith only [h.1, ht], ↓reduceIte])
      (fun t ht => by unfold eta9_d3; simp only [show ¬ (1 / 2 < t ∧ t < 1) by intro h; linarith only [h.2, ht], ↓reduceIte])
      (fun t ht1 ht2 => by unfold eta9_d3; simp only [ht1, ht2, and_self, ↓reduceIte])
      (fun _ => rfl)
      (fun t => by
        have h := ((hermite9Poly_derivs (2 * t - 1)).2.2.2.comp t (hlin t)).const_mul 8
        exact h.congr_deriv (by ring))
      (by unfold hermite9Poly_d3; norm_num) (by unfold hermite9Poly_d3; norm_num)
      (by unfold hermite9Poly_d4; norm_num) (by unfold hermite9Poly_d4; norm_num) s

theorem eta9_bounds (s : ℝ) :
    (0 ≤ eta9 s ∧ eta9 s ≤ 1) ∧
    (0 ≤ eta9_d1 s ∧ eta9_d1 s ≤ 5) ∧
    |eta9_d2 s| ≤ 38 ∧
    |eta9_d3 s| ≤ 631 ∧
    |eta9_d4 s| ≤ 10080 := by
  have hd1 : 0 ≤ eta9_d1 s ∧ eta9_d1 s ≤ 5 := by
    unfold eta9_d1 hermite9Poly_d1
    split_ifs with h
    · set u := 2 * s - 1
      have hu0 : 0 ≤ u := by linarith only [h.1]
      have hu1 : u ≤ 1 := by linarith only [h.2]
      have hprod : u * (1 - u) ≤ 1 / 4 := by nlinarith only [sq_nonneg (u - 1 / 2)]
      have hprod_nn : 0 ≤ u * (1 - u) := mul_nonneg hu0 (by linarith only [hu1])
      have hp4 : (u * (1 - u)) ^ 4 ≤ (1 / 4 : ℝ) ^ 4 := pow_le_pow_left₀ hprod_nn hprod 4
      have heq : 2 * (630 * u ^ 4 * (1 - u) ^ 4) = 1260 * (u * (1 - u)) ^ 4 := by ring
      rw [heq]; constructor
      · positivity
      · norm_num at hp4; linarith only [hp4]
    · exact ⟨le_rfl, by norm_num⟩
  have hval : 0 ≤ eta9 s ∧ eta9 s ≤ 1 := by
    have hd1_c : Continuous eta9_d1 := continuous_iff_continuousAt.mpr fun t => (eta9_hasDerivAt_all t).2.1.continuousAt
    have hmono : Monotone eta9 := fun a b hab => by
      have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := a) (b := b)
        (fun t _ => (eta9_hasDerivAt_all t).1) (hd1_c.intervalIntegrable a b)
      have hnn : 0 ≤ ∫ t in a..b, eta9_d1 t := by
        rw [intervalIntegral.integral_of_le hab]
        refine setIntegral_nonneg measurableSet_Ioc fun t _ => ?_
        unfold eta9_d1 hermite9Poly_d1; split_ifs with h
        · have : 0 ≤ 2 * t - 1 := by linarith only [h.1]
          have : 0 ≤ 1 - (2 * t - 1) := by linarith only [h.2]
          positivity
        · exact le_rfl
      linarith only [hftc, hnn]
    unfold eta9
    split_ifs with h1 h2
    · exact ⟨le_rfl, zero_le_one⟩
    · exact ⟨zero_le_one, le_rfl⟩
    · push Not at h1 h2
      have hlo : eta9 (1 / 2) ≤ eta9 s := hmono h1.le
      have hhi : eta9 s ≤ eta9 1 := hmono h2.le
      unfold eta9 at hlo hhi
      simp only [le_rfl, ↓reduceIte, not_le.mpr h1, not_le.mpr h2,
        show ¬ (1 : ℝ) ≤ 1 / 2 by norm_num] at hlo hhi
      exact ⟨hlo, hhi⟩
  have hd2 : |eta9_d2 s| ≤ 38 := by
    unfold eta9_d2 hermite9Poly_d2
    split_ifs with h
    · set u := 2 * s - 1
      have hu0 : 0 ≤ u := by linarith only [h.1]
      have hu1 : u ≤ 1 := by linarith only [h.2]
      set t := 2 * u - 1
      have ht : |t| ≤ 1 := abs_le.mpr ⟨by linarith only [hu0], by linarith only [hu1]⟩
      have ht2 : t ^ 2 ≤ 1 := by rw [← sq_abs]; nlinarith only [ht, abs_nonneg t]
      have ham : (1 - t ^ 2) ^ 6 * t ^ 2 ≤ (6 / 7 : ℝ) ^ 6 * (1 / 7) := by
        let b : ℝ := (7 / 6 : ℝ) * (1 - t ^ 2)
        have hb_nn : 0 ≤ b := by dsimp only [b]; nlinarith only [ht2]
        have hpol : 1 - (7 - 6 * b) * b ^ 6 = (1 - b) ^ 2 * (6 * b ^ 5 + 5 * b ^ 4 + 4 * b ^ 3 + 3 * b ^ 2 + 2 * b + 1) := by ring
        have hge0 : 0 ≤ (1 - b) ^ 2 * (6 * b ^ 5 + 5 * b ^ 4 + 4 * b ^ 3 + 3 * b ^ 2 + 2 * b + 1) := by positivity
        have hle1 : (7 - 6 * b) * b ^ 6 ≤ 1 := by linarith only [hpol, hge0]
        have hrew : (7 - 6 * b) * b ^ 6 = ((7 : ℝ) ^ 7 / (6 : ℝ) ^ 6) * ((1 - t ^ 2) ^ 6 * t ^ 2) := by
          dsimp only [b]; ring
        rw [hrew] at hle1
        have hpos : (0 : ℝ) < (7 : ℝ) ^ 7 / (6 : ℝ) ^ 6 := by positivity
        have hdiv := (le_div_iff₀' hpos).mpr hle1
        exact hdiv.trans_eq (by norm_num)
      have heq : 4 * (2520 * u ^ 3 * (1 - u) ^ 3 * (1 - 2 * u)) = -(10080 / 64 : ℝ) * (1 - t ^ 2) ^ 3 * t := by
        dsimp only [t]; ring
      rw [heq, abs_mul, abs_mul, abs_neg, abs_of_pos (by norm_num : (0 : ℝ) < 10080 / 64),
        abs_of_nonneg (pow_nonneg (by linarith only [ht2] : 0 ≤ 1 - t ^ 2) 3)]
      have hsq : ((10080 / 64 : ℝ) * (1 - t ^ 2) ^ 3 * |t|) ^ 2 ≤ 38 ^ 2 := by
        have h1 : ((10080 / 64 : ℝ) * (1 - t ^ 2) ^ 3 * |t|) ^ 2 =
            (10080 / 64 : ℝ) ^ 2 * ((1 - t ^ 2) ^ 6 * t ^ 2) := by rw [mul_pow, mul_pow, sq_abs]; ring
        rw [h1]
        have h2 := mul_le_mul_of_nonneg_left ham (by norm_num : (0 : ℝ) ≤ (10080 / 64 : ℝ) ^ 2)
        norm_num at h2 ⊢; linarith only [h2]
      nlinarith only [hsq, show 0 ≤ (10080 / 64 : ℝ) * (1 - t ^ 2) ^ 3 * |t| by positivity]
    · rw [abs_zero]; norm_num
  have hd3 : |eta9_d3 s| ≤ 631 := by
    unfold eta9_d3 hermite9Poly_d3
    split_ifs with h
    · set u := 2 * s - 1
      have hu0 : 0 ≤ u := by linarith only [h.1]
      have hu1 : u ≤ 1 := by linarith only [h.2]
      set q := u * (1 - u)
      have hq0 : 0 ≤ q := mul_nonneg hu0 (by linarith only [hu1])
      have hq1 : q ≤ 1 / 4 := by dsimp only [q]; nlinarith only [sq_nonneg (u - 1 / 2)]
      have heq : 8 * (2520 * u ^ 2 * (1 - u) ^ 2 * (3 - 14 * u + 14 * u ^ 2)) = 20160 * (q ^ 2 * (3 - 14 * q)) := by
        dsimp only [q]; ring
      rw [heq, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 20160)]
      have hhi : q ^ 2 * (3 - 14 * q) ≤ 1 / 49 := by
        have hpol : 1 / 49 - q ^ 2 * (3 - 14 * q) = (1 - 7 * q) ^ 2 * (14 * q + 1) / 49 := by ring
        have : 0 ≤ (1 - 7 * q) ^ 2 * (14 * q + 1) / 49 := by positivity
        linarith only [hpol, this]
      have hlo : -(1 / 32 : ℝ) ≤ q ^ 2 * (3 - 14 * q) := by
        have hpol : q ^ 2 * (3 - 14 * q) + 1 / 32 = (1 / 4 - q) * (14 * q ^ 2 + q / 2 + 1 / 8) := by ring
        have : 0 ≤ (1 / 4 - q) * (14 * q ^ 2 + q / 2 + 1 / 8) := by nlinarith only [hq0, hq1, sq_nonneg q]
        linarith only [hpol, this]
      have habs : |q ^ 2 * (3 - 14 * q)| ≤ 1 / 32 := abs_le.mpr ⟨hlo, by linarith only [hhi]⟩
      linarith only [habs]
    · rw [abs_zero]; norm_num
  have hd4 : |eta9_d4 s| ≤ 10080 := by
    unfold eta9_d4 hermite9Poly_d4
    split_ifs with h
    · set u := 2 * s - 1
      have hu0 : 0 ≤ u := by linarith only [h.1]
      have hu1 : u ≤ 1 := by linarith only [h.2]
      set t := 2 * u - 1
      have ht : |t| ≤ 1 := abs_le.mpr ⟨by linarith only [hu0], by linarith only [hu1]⟩
      have ht2 : t ^ 2 ≤ 1 := by rw [← sq_abs]; nlinarith only [ht, abs_nonneg t]
      have heq : 16 * (15120 * u * (1 - u) * (1 - 2 * u) * (1 - 7 * u + 7 * u ^ 2)) =
          -15120 * t * ((1 - t ^ 2) * (7 * t ^ 2 - 3)) := by dsimp only [t]; ring
      rw [heq]
      set w := t ^ 2
      have hw0 : 0 ≤ w := sq_nonneg t
      have hw1 : w ≤ 1 := ht2
      have hbd_w : w * ((1 - w) * (7 * w - 3)) ^ 2 ≤ 4 / 9 := by
        by_cases h1 : w ≤ 1 / 7
        · have hh0 : 0 ≤ (1 - w) * (3 - 7 * w) := mul_nonneg (by linarith only [hw1]) (by linarith only [h1])
          have hh1 : (1 - w) * (3 - 7 * w) ≤ 3 - 9 * w := by nlinarith only [hw0, h1]
          have hsq1 : ((1 - w) * (7 * w - 3)) ^ 2 ≤ (3 - 9 * w) ^ 2 := by
            have : ((1 - w) * (7 * w - 3)) ^ 2 = ((1 - w) * (3 - 7 * w)) ^ 2 := by ring
            rw [this]; exact pow_le_pow_left₀ hh0 hh1 2
          have hpol : 4 / 9 - w * (3 - 9 * w) ^ 2 = (9 * w - 1) ^ 2 * (4 - 9 * w) / 9 := by ring
          have hnn : 0 ≤ (9 * w - 1) ^ 2 * (4 - 9 * w) / 9 := by nlinarith only [h1, sq_nonneg (9 * w - 1)]
          nlinarith only [hw0, hsq1, hpol, hnn]
        · push Not at h1
          by_cases h2 : w ≤ 3 / 7
          · have hh0 : 0 ≤ (1 - w) * (3 - 7 * w) := mul_nonneg (by linarith only [hw1]) (by linarith only [h2])
            have hh1 : (1 - w) * (3 - 7 * w) ≤ 18 / 7 - 6 * w := by
              have hdiff : (18 / 7 - 6 * w) - (1 - w) * (3 - 7 * w) = (3 - 7 * w) * (w - 1 / 7) := by ring
              have : 0 ≤ (3 - 7 * w) * (w - 1 / 7) := mul_nonneg (by linarith only [h2]) (by linarith only [h1])
              linarith only [hdiff, this]
            have hsq1 : ((1 - w) * (7 * w - 3)) ^ 2 ≤ (18 / 7 - 6 * w) ^ 2 := by
              have : ((1 - w) * (7 * w - 3)) ^ 2 = ((1 - w) * (3 - 7 * w)) ^ 2 := by ring
              rw [this]; exact pow_le_pow_left₀ hh0 hh1 2
            have hpol : 144 / 343 - w * (18 / 7 - 6 * w) ^ 2 = (6 * w - 6 / 7) ^ 2 * (24 / 7 - 6 * w) / 6 := by ring
            have hnn : 0 ≤ (6 * w - 6 / 7) ^ 2 * (24 / 7 - 6 * w) / 6 := by nlinarith only [h2, sq_nonneg (6 * w - 6 / 7)]
            nlinarith only [hw0, hsq1, hpol, hnn]
          · push Not at h2
            have hh0 : 0 ≤ (1 - w) * (7 * w - 3) := mul_nonneg (by linarith only [hw1]) (by linarith only [h2])
            have hh1 : (1 - w) * (7 * w - 3) ≤ 4 / 7 := by nlinarith only [sq_nonneg (7 * w - 5)]
            have hsq1 : ((1 - w) * (7 * w - 3)) ^ 2 ≤ (4 / 7) ^ 2 := pow_le_pow_left₀ hh0 hh1 2
            nlinarith only [hw0, hw1, hsq1]
      have hsq : (-15120 * t * ((1 - t ^ 2) * (7 * t ^ 2 - 3))) ^ 2 ≤ 10080 ^ 2 := by
        have h1 : (-15120 * t * ((1 - t ^ 2) * (7 * t ^ 2 - 3))) ^ 2 =
            15120 ^ 2 * (w * ((1 - w) * (7 * w - 3)) ^ 2) := by dsimp only [w]; ring
        rw [h1]; nlinarith only [hbd_w]
      rw [← sq_abs] at hsq
      nlinarith only [hsq, abs_nonneg (-15120 * t * ((1 - t ^ 2) * (7 * t ^ 2 - 3)))]
    · rw [abs_zero]; norm_num
  exact ⟨hval, hd1, hd2, hd3, hd4⟩

theorem abs_eta9_sub_le (x y : ℝ) : |eta9 x - eta9 y| ≤ 5 * |x - y| := by
  have hd_c : Continuous eta9_d1 := continuous_iff_continuousAt.mpr fun t => (eta9_hasDerivAt_all t).2.1.continuousAt
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := y) (b := x)
    (fun t _ => (eta9_hasDerivAt_all t).1) (hd_c.intervalIntegrable y x)
  rw [← hftc]
  rcases le_total y x with hle | hle
  · rw [intervalIntegral.integral_of_le hle, abs_of_nonneg (sub_nonneg.mpr hle)]
    calc |∫ t in Set.Ioc y x, eta9_d1 t|
        ≤ ∫ t in Set.Ioc y x, |eta9_d1 t| := abs_integral_le_integral_abs
      _ ≤ ∫ _t in Set.Ioc y x, (5 : ℝ) := setIntegral_mono_on hd_c.abs.integrableOn_Ioc
            (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top))
            measurableSet_Ioc fun t _ => by rw [abs_of_nonneg (eta9_bounds t).2.1.1]; exact (eta9_bounds t).2.1.2
      _ = 5 * (x - y) := by rw [setIntegral_const, smul_eq_mul, Measure.real, Real.volume_Ioc,
            ENNReal.toReal_ofReal (sub_nonneg.mpr hle), mul_comm]
  · rw [intervalIntegral.integral_symm, abs_neg, intervalIntegral.integral_of_le hle,
      abs_of_nonpos (sub_nonpos.mpr hle), neg_sub]
    calc |∫ t in Set.Ioc x y, eta9_d1 t|
        ≤ ∫ t in Set.Ioc x y, |eta9_d1 t| := abs_integral_le_integral_abs
      _ ≤ ∫ _t in Set.Ioc x y, (5 : ℝ) := setIntegral_mono_on hd_c.abs.integrableOn_Ioc
            (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top))
            measurableSet_Ioc fun t _ => by rw [abs_of_nonneg (eta9_bounds t).2.1.1]; exact (eta9_bounds t).2.1.2
      _ = 5 * (y - x) := by rw [setIntegral_const, smul_eq_mul, Measure.real, Real.volume_Ioc,
            ENNReal.toReal_ofReal (sub_nonneg.mpr hle), mul_comm]

/-! ## Section 2: 2D FTC Sup-to-`L^1` Bound and Geometric Overlap Caps -/

/-- 2D fundamental theorem of calculus sup-to-`L^1` bound on `[c₀ - a, c₀ + a] × [c₁ - b, c₁ + b]`. -/
theorem ftc2D_sup_le_L1 {u d0 d1 d01 : (Fin 2 → ℝ) → ℝ} (c : Fin 2 → ℝ) {a b : ℝ} (ha : 0 < a) (hb : 0 < b)
    (hu_c : Continuous u) (hd0_c : Continuous d0) (hd1_c : Continuous d1) (hd01_c : Continuous d01)
    (hd0 : ∀ x, HasDerivAt (fun s : ℝ => u (x + s • stdBasis2 0)) (d0 x) 0)
    (hd1 : ∀ x, HasDerivAt (fun s : ℝ => u (x + s • stdBasis2 1)) (d1 x) 0)
    (hd01 : ∀ x, HasDerivAt (fun s : ℝ => d0 (x + s • stdBasis2 1)) (d01 x) 0)
    {y : Fin 2 → ℝ} (hy0 : c 0 - a ≤ y 0 ∧ y 0 ≤ c 0 + a) (hy1 : c 1 - b ≤ y 1 ∧ y 1 ≤ c 1 + b) :
    let S : Set (Fin 2 → ℝ) := Set.pi Set.univ ![Set.Icc (c 0 - a) (c 0 + a), Set.Icc (c 1 - b) (c 1 + b)]
    |u y| ≤ (1 / (4 * a * b)) * (∫ z in S, |u z|) +
      (1 / (2 * b)) * (∫ z in S, |d0 z|) +
      (1 / (2 * a)) * (∫ z in S, |d1 z|) +
      (∫ z in S, |d01 z|) := by
  intro S
  let I0 := Set.Icc (c 0 - a) (c 0 + a)
  let I1 := Set.Icc (c 1 - b) (c 1 + b)
  have hS_pre : fin2EquivProd ⁻¹' (I0 ×ˢ I1) = S := by
    ext z; simp only [Set.mem_preimage, Set.mem_prod, S, I0, I1, Set.mem_pi, Set.mem_univ,
      forall_true_left, fin2EquivProd, MeasurableEquiv.finTwoArrow]
    constructor
    · rintro ⟨h0, h1⟩ i; fin_cases i; exact h0; exact h1
    · intro h; exact ⟨h 0, h 1⟩
  have hvec_x : ∀ y1 : ℝ, Continuous (fun t : ℝ => vec2 t y1) := fun y1 =>
    continuous_pi fun i : Fin 2 => by
      fin_cases i
      · exact continuous_id
      · exact continuous_const
  have hvec_y : ∀ x0 : ℝ, Continuous (fun s : ℝ => vec2 x0 s) := fun x0 =>
    continuous_pi fun i : Fin 2 => by
      fin_cases i
      · exact continuous_const
      · exact continuous_id
  have hvec_p : Continuous (fun p : ℝ × ℝ => vec2 p.1 p.2) :=
    continuous_pi fun i : Fin 2 => by
      fin_cases i
      · exact continuous_fst
      · exact continuous_snd
  have hS_int : ∀ (f : (Fin 2 → ℝ) → ℝ), Continuous f →
      ∫ z in S, |f z| = ∫ x0 in I0, ∫ x1 in I1, |f (vec2 x0 x1)| := fun f hf => by
    rw [← hS_pre]
    have hchg := fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
      (fun p : ℝ × ℝ => |f (vec2 p.1 p.2)|) (I0 ×ˢ I1)
    have hcongr : ∫ z in fin2EquivProd ⁻¹' (I0 ×ˢ I1), |f z| =
        ∫ z in fin2EquivProd ⁻¹' (I0 ×ˢ I1), |f (vec2 (fin2EquivProd z).1 (fin2EquivProd z).2)| :=
      setIntegral_congr_fun (fin2EquivProd.measurable (measurableSet_Icc.prod measurableSet_Icc)) fun z _ => by
        rw [vec2_fin2EquivProd]
    rw [hcongr, hchg, Measure.volume_eq_prod]
    have hint : IntegrableOn (fun p : ℝ × ℝ => |f (vec2 p.1 p.2)|) (I0 ×ˢ I1) (volume.prod volume) := by
      rw [← Measure.volume_eq_prod]
      exact (hf.abs.comp hvec_p).continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
    exact setIntegral_prod_real hint
  have hprod_int : ∀ (f : (Fin 2 → ℝ) → ℝ), Continuous f →
      Integrable (fun p : ℝ × ℝ => |f (vec2 p.1 p.2)|) ((volume.restrict I0).prod (volume.restrict I1)) := fun f hf => by
    have h : IntegrableOn (fun p : ℝ × ℝ => |f (vec2 p.1 p.2)|) (I0 ×ˢ I1) (volume.prod volume) := by
      rw [← Measure.volume_eq_prod]
      exact (hf.abs.comp hvec_p).continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
    rwa [IntegrableOn, ← Measure.prod_restrict] at h
  have hpt_z : ∀ z0 ∈ I0, ∀ z1 ∈ I1,
      |u y| ≤ |u (vec2 z0 z1)| +
        (∫ t in I0, |d0 (vec2 t z1)|) +
        (∫ s in I1, |d1 (vec2 z0 s)|) +
        (∫ t in I0, ∫ s in I1, |d01 (vec2 t s)|) := by
    intro z0 hz0 z1 hz1
    have h1d_x : ∀ (y1_fix : ℝ), u (vec2 (y 0) y1_fix) - u (vec2 z0 y1_fix) =
        ∫ t in z0..(y 0), d0 (vec2 t y1_fix) := fun y1_fix => by
      refine (intervalIntegral.integral_eq_sub_of_hasDerivAt
        (f := fun t => u (vec2 t y1_fix)) (f' := fun t => d0 (vec2 t y1_fix)) (fun t _ => ?_)
        (show IntervalIntegrable (fun t => d0 (vec2 t y1_fix)) volume z0 (y 0) from
          (hd0_c.comp (hvec_x y1_fix)).intervalIntegrable _ _)).symm
      have h := hd0 (vec2 t y1_fix)
      have hfn : (fun τ => u (vec2 t y1_fix + τ • stdBasis2 0)) = fun τ => u (vec2 (t + τ) y1_fix) := by
        funext τ; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
      rw [hfn] at h
      exact hasDerivAt_shift_zero h
    have h1d_y : u (vec2 z0 (y 1)) - u (vec2 z0 z1) = ∫ s in z1..(y 1), d1 (vec2 z0 s) := by
      refine (intervalIntegral.integral_eq_sub_of_hasDerivAt
        (f := fun s => u (vec2 z0 s)) (f' := fun s => d1 (vec2 z0 s)) (fun s _ => ?_)
        (show IntervalIntegrable (fun s => d1 (vec2 z0 s)) volume z1 (y 1) from
          (hd1_c.comp (hvec_y z0)).intervalIntegrable _ _)).symm
      have h := hd1 (vec2 z0 s)
      have hfn : (fun τ => u (vec2 z0 s + τ • stdBasis2 1)) = fun τ => u (vec2 z0 (s + τ)) := by
        funext τ; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
      rw [hfn] at h
      exact hasDerivAt_shift_zero h
    have h1d_d0 : ∀ t : ℝ, d0 (vec2 t (y 1)) - d0 (vec2 t z1) = ∫ s in z1..(y 1), d01 (vec2 t s) := fun t => by
      refine (intervalIntegral.integral_eq_sub_of_hasDerivAt
        (f := fun s => d0 (vec2 t s)) (f' := fun s => d01 (vec2 t s)) (fun s _ => ?_)
        (show IntervalIntegrable (fun s => d01 (vec2 t s)) volume z1 (y 1) from
          (hd01_c.comp (hvec_y t)).intervalIntegrable _ _)).symm
      have h := hd01 (vec2 t s)
      have hfn : (fun τ => d0 (vec2 t s + τ • stdBasis2 1)) = fun τ => d0 (vec2 t (s + τ)) := by
        funext τ; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
      rw [hfn] at h
      exact hasDerivAt_shift_zero h
    have hy_vec : vec2 (y 0) (y 1) = y := by ext i; fin_cases i <;> rfl
    have hdecomp : u y = u (vec2 z0 z1) + (∫ s in z1..(y 1), d1 (vec2 z0 s)) +
        (∫ t in z0..(y 0), d0 (vec2 t z1)) + (∫ t in z0..(y 0), ∫ s in z1..(y 1), d01 (vec2 t s)) := by
      have hsub1 := h1d_x (y 1)
      rw [hy_vec] at hsub1
      have hsplit_d0 : ∫ t in z0..(y 0), d0 (vec2 t (y 1)) =
          (∫ t in z0..(y 0), d0 (vec2 t z1)) + (∫ t in z0..(y 0), ∫ s in z1..(y 1), d01 (vec2 t s)) := by
        have hpt : ∀ t : ℝ, d0 (vec2 t (y 1)) = d0 (vec2 t z1) + ∫ s in z1..(y 1), d01 (vec2 t s) := fun t => by
          linarith only [h1d_d0 t]
        simp_rw [hpt]
        have hi1 : IntervalIntegrable (fun t => d0 (vec2 t z1)) volume z0 (y 0) :=
          (hd0_c.comp (hvec_x z1)).intervalIntegrable z0 (y 0)
        have hi2 : IntervalIntegrable (fun t => ∫ s in z1..(y 1), d01 (vec2 t s)) volume z0 (y 0) := by
          have hsub_fn : (fun t => ∫ s in z1..(y 1), d01 (vec2 t s)) = fun t => d0 (vec2 t (y 1)) - d0 (vec2 t z1) :=
            funext fun t => (h1d_d0 t).symm
          rw [hsub_fn]
          exact ((hd0_c.comp (hvec_x (y 1))).intervalIntegrable _ _).sub hi1
        exact intervalIntegral.integral_add hi1 hi2
      linarith only [hsub1, h1d_y, hsplit_d0]
    have hbd_int : ∀ {p q L R : ℝ} {g : ℝ → ℝ}, Continuous g →
        p ∈ Set.Icc L R → q ∈ Set.Icc L R → |∫ t in p..q, g t| ≤ ∫ t in Set.Icc L R, |g t| := by
      intro p q L R g hg hp hq
      have h1 : |∫ t in p..q, g t| ≤ abs (∫ t in p..q, |g t|) := by
        rcases le_total p q with hle | hle
        · rw [intervalIntegral.integral_of_le hle, intervalIntegral.integral_of_le hle,
            abs_of_nonneg (setIntegral_nonneg measurableSet_Ioc fun _ _ => abs_nonneg _)]
          exact abs_integral_le_integral_abs
        · rw [intervalIntegral.integral_symm q p, intervalIntegral.integral_symm q p, abs_neg, abs_neg,
            intervalIntegral.integral_of_le hle, intervalIntegral.integral_of_le hle,
            abs_of_nonneg (setIntegral_nonneg measurableSet_Ioc fun _ _ => abs_nonneg _)]
          exact abs_integral_le_integral_abs
      have h2 : abs (∫ t in p..q, |g t|) ≤ ∫ t in Set.Icc L R, |g t| := by
        rcases le_total p q with hle | hle
        · rw [intervalIntegral.integral_of_le hle, abs_of_nonneg (setIntegral_nonneg measurableSet_Ioc fun _ _ => abs_nonneg _)]
          exact setIntegral_mono_set hg.abs.integrableOn_Icc (Eventually.of_forall fun _ => abs_nonneg _)
            (Eventually.of_forall fun t ht => ⟨le_trans hp.1 ht.1.le, le_trans ht.2 hq.2⟩)
        · rw [intervalIntegral.integral_symm q p, abs_neg, intervalIntegral.integral_of_le hle,
            abs_of_nonneg (setIntegral_nonneg measurableSet_Ioc fun _ _ => abs_nonneg _)]
          exact setIntegral_mono_set hg.abs.integrableOn_Icc (Eventually.of_forall fun _ => abs_nonneg _)
            (Eventually.of_forall fun t ht => ⟨le_trans hq.1 ht.1.le, le_trans ht.2 hp.2⟩)
      exact h1.trans h2
    have hA : |∫ s in z1..(y 1), d1 (vec2 z0 s)| ≤ ∫ s in I1, |d1 (vec2 z0 s)| :=
      hbd_int (hd1_c.comp (hvec_y z0)) hz1 hy1
    have hB : |∫ t in z0..(y 0), d0 (vec2 t z1)| ≤ ∫ t in I0, |d0 (vec2 t z1)| :=
      hbd_int (hd0_c.comp (hvec_x z1)) hz0 hy0
    have hC : |∫ t in z0..(y 0), ∫ s in z1..(y 1), d01 (vec2 t s)| ≤ ∫ t in I0, ∫ s in I1, |d01 (vec2 t s)| := by
      have hsub_c : Continuous (fun t : ℝ => ∫ s in z1..(y 1), d01 (vec2 t s)) := by
        have hfn : (fun t : ℝ => ∫ s in z1..(y 1), d01 (vec2 t s)) = fun t => d0 (vec2 t (y 1)) - d0 (vec2 t z1) :=
          funext fun t => (h1d_d0 t).symm
        rw [hfn]
        exact (hd0_c.comp (hvec_x (y 1))).sub (hd0_c.comp (hvec_x z1))
      have h1 := hbd_int hsub_c hz0 hy0
      refine h1.trans ?_
      refine setIntegral_mono_on hsub_c.abs.integrableOn_Icc (hprod_int d01 hd01_c).integral_prod_left
        isClosed_Icc.measurableSet fun t _ => hbd_int (hd01_c.comp (hvec_y t)) hz1 hy1
    rw [hdecomp]
    have t1 := abs_add_le (u (vec2 z0 z1) + (∫ s in z1..(y 1), d1 (vec2 z0 s)) + (∫ t in z0..(y 0), d0 (vec2 t z1)))
      (∫ t in z0..(y 0), ∫ s in z1..(y 1), d01 (vec2 t s))
    have t2 := abs_add_le (u (vec2 z0 z1) + (∫ s in z1..(y 1), d1 (vec2 z0 s))) (∫ t in z0..(y 0), d0 (vec2 t z1))
    have t3 := abs_add_le (u (vec2 z0 z1)) (∫ s in z1..(y 1), d1 (vec2 z0 s))
    linarith only [t1, t2, t3, hA, hB, hC]
  have hI0_vol : (volume I0).toReal = 2 * a := by
    dsimp only [I0]; rw [Real.volume_Icc, ENNReal.toReal_ofReal (by linarith only [ha])]; ring
  have hI1_vol : (volume I1).toReal = 2 * b := by
    dsimp only [I1]; rw [Real.volume_Icc, ENNReal.toReal_ofReal (by linarith only [hb])]; ring
  have hstep1 : ∀ z0 ∈ I0, (2 * b) * |u y| ≤
      (∫ z1 in I1, |u (vec2 z0 z1)|) +
      (∫ z1 in I1, ∫ t in I0, |d0 (vec2 t z1)|) +
      (2 * b) * (∫ s in I1, |d1 (vec2 z0 s)|) +
      (2 * b) * (∫ t in I0, ∫ s in I1, |d01 (vec2 t s)|) := fun z0 hz0 => by
    have hi_u : IntegrableOn (fun z1 => |u (vec2 z0 z1)|) I1 volume :=
      (hu_c.abs.comp (hvec_y z0)).integrableOn_Icc
    have hi_d0 : IntegrableOn (fun z1 => ∫ t in I0, |d0 (vec2 t z1)|) I1 volume :=
      (hprod_int d0 hd0_c).integral_prod_right
    have hi_c1 : IntegrableOn (fun _ : ℝ => ∫ s in I1, |d1 (vec2 z0 s)|) I1 volume :=
      integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)
    have hi_c2 : IntegrableOn (fun _ : ℝ => ∫ t in I0, ∫ s in I1, |d01 (vec2 t s)|) I1 volume :=
      integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)
    have hi_12 : IntegrableOn (fun z1 => |u (vec2 z0 z1)| + ∫ t in I0, |d0 (vec2 t z1)|) I1 volume :=
      hi_u.add hi_d0
    have hi_123 : IntegrableOn (fun z1 => (|u (vec2 z0 z1)| + ∫ t in I0, |d0 (vec2 t z1)|) +
        ∫ s in I1, |d1 (vec2 z0 s)|) I1 volume := hi_12.add hi_c1
    have hmono := setIntegral_mono_on (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
      (hi_123.add hi_c2) isClosed_Icc.measurableSet fun z1 hz1 => hpt_z z0 hz0 z1 hz1
    simp only [Pi.add_apply] at hmono
    rw [setIntegral_const, Measure.real, hI1_vol, smul_eq_mul,
      integral_add hi_123 hi_c2, integral_add hi_12 hi_c1, integral_add hi_u hi_d0,
      setIntegral_const, setIntegral_const, Measure.real, hI1_vol, smul_eq_mul, smul_eq_mul] at hmono
    exact hmono
  have hi_U : IntegrableOn (fun z0 => ∫ z1 in I1, |u (vec2 z0 z1)|) I0 volume :=
    (hprod_int u hu_c).integral_prod_left
  have hi_D1 : IntegrableOn (fun z0 => (2 * b) * ∫ s in I1, |d1 (vec2 z0 s)|) I0 volume :=
    (hprod_int d1 hd1_c).integral_prod_left.const_mul (2 * b)
  have hi_C0 : IntegrableOn (fun _ : ℝ => ∫ z1 in I1, ∫ t in I0, |d0 (vec2 t z1)|) I0 volume :=
    integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)
  have hi_C1 : IntegrableOn (fun _ : ℝ => (2 * b) * ∫ t in I0, ∫ s in I1, |d01 (vec2 t s)|) I0 volume :=
    integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)
  have hi_U2 : IntegrableOn (fun z0 => (∫ z1 in I1, |u (vec2 z0 z1)|) +
      ∫ z1 in I1, ∫ t in I0, |d0 (vec2 t z1)|) I0 volume := hi_U.add hi_C0
  have hi_U23 : IntegrableOn (fun z0 => ((∫ z1 in I1, |u (vec2 z0 z1)|) +
      ∫ z1 in I1, ∫ t in I0, |d0 (vec2 t z1)|) + (2 * b) * ∫ s in I1, |d1 (vec2 z0 s)|) I0 volume :=
    hi_U2.add hi_D1
  have hmono2 := setIntegral_mono_on (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
    (hi_U23.add hi_C1) isClosed_Icc.measurableSet hstep1
  simp only [Pi.add_apply] at hmono2
  rw [setIntegral_const, Measure.real, hI0_vol, smul_eq_mul,
    integral_add hi_U23 hi_C1, integral_add hi_U2 hi_D1, integral_add hi_U hi_C0,
    setIntegral_const, setIntegral_const, Measure.real, hI0_vol, smul_eq_mul, smul_eq_mul,
    integral_const_mul] at hmono2
  have hswap_d0 : ∫ z1 in I1, ∫ t in I0, |d0 (vec2 t z1)| = ∫ t in I0, ∫ z1 in I1, |d0 (vec2 t z1)| := by
    have hi : IntegrableOn (fun p : ℝ × ℝ => |d0 (vec2 p.1 p.2)|) (I0 ×ˢ I1) (volume.prod volume) := by
      rw [← Measure.volume_eq_prod]
      exact (hd0_c.abs.comp hvec_p).continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
    have h1 := setIntegral_prod_real hi
    have h2 := setIntegral_prod_symm_real hi
    linarith only [h1, h2]
  rw [hswap_d0, ← hS_int u hu_c, ← hS_int d0 hd0_c, ← hS_int d1 hd1_c, ← hS_int d01 hd01_c] at hmono2
  have h4ab : 0 < 4 * a * b := by positivity
  have hdiv := (le_div_iff₀' h4ab).mpr (by linarith only [hmono2] : (4 * a * b) * |u y| ≤
    (∫ z in S, |u z|) + (2 * a) * (∫ z in S, |d0 z|) + (2 * b) * (∫ z in S, |d1 z|) + (4 * a * b) * (∫ z in S, |d01 z|))
  exact hdiv.trans_eq (by field_simp [ha.ne', hb.ne']; ring)

/-- Geometric box-overlap cap for disjoint unit squares. -/
theorem overlap_cap_rect {L : ℝ} (P : Packing L) {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b)
    (z : Fin 2 → ℝ) :
    ((P.squares.filter fun q => |q.center 0 - z 0| ≤ a ∧ |q.center 1 - z 1| ≤ b).card : ℝ) ≤
      (2 * a + Real.sqrt 2) * (2 * b + Real.sqrt 2) := by
  classical
  let S := P.squares.filter fun q => |q.center 0 - z 0| ≤ a ∧ |q.center 1 - z 1| ≤ b
  let B : Set (Fin 2 → ℝ) := Set.pi Set.univ
    ![Set.Icc (z 0 - (a + 1 / Real.sqrt 2)) (z 0 + (a + 1 / Real.sqrt 2)),
      Set.Icc (z 1 - (b + 1 / Real.sqrt 2)) (z 1 + (b + 1 / Real.sqrt 2))]
  have hsub : ∀ q ∈ S, q.openRegion ⊆ B := fun q hq x hx => by
    have hci := (Finset.mem_filter.mp hq).2
    have hdist : (x 0 - q.center 0) ^ 2 + (x 1 - q.center 1) ^ 2 < 1 / 2 := by
      have h := q.openRegion_subset_ball hx; unfold normSq2 at h; simpa [Pi.sub_apply] using h
    have hinv : (1 / Real.sqrt 2) ^ 2 = 1 / 2 := by rw [div_pow, one_pow, Real.sq_sqrt (by norm_num)]
    have hrt_pos : 0 < 1 / Real.sqrt 2 := div_pos one_pos (Real.sqrt_pos.mpr (by norm_num))
    have hd0 : |x 0 - q.center 0| ≤ 1 / Real.sqrt 2 := by
      have hsq : |x 0 - q.center 0| ^ 2 ≤ (1 / Real.sqrt 2) ^ 2 := by rw [sq_abs, hinv]; nlinarith only [hdist, sq_nonneg (x 1 - q.center 1)]
      nlinarith only [hsq, abs_nonneg (x 0 - q.center 0), hrt_pos]
    have hd1 : |x 1 - q.center 1| ≤ 1 / Real.sqrt 2 := by
      have hsq : |x 1 - q.center 1| ^ 2 ≤ (1 / Real.sqrt 2) ^ 2 := by rw [sq_abs, hinv]; nlinarith only [hdist, sq_nonneg (x 0 - q.center 0)]
      nlinarith only [hsq, abs_nonneg (x 1 - q.center 1), hrt_pos]
    intro c _; fin_cases c
    · change z 0 - (a + 1 / Real.sqrt 2) ≤ x 0 ∧ x 0 ≤ z 0 + (a + 1 / Real.sqrt 2)
      have ht := abs_add_le (x 0 - q.center 0) (q.center 0 - z 0)
      rw [sub_add_sub_cancel] at ht; have := abs_le.mp (ht.trans (add_le_add hd0 hci.1))
      exact ⟨by linarith only [this.1], by linarith only [this.2]⟩
    · change z 1 - (b + 1 / Real.sqrt 2) ≤ x 1 ∧ x 1 ≤ z 1 + (b + 1 / Real.sqrt 2)
      have ht := abs_add_le (x 1 - q.center 1) (q.center 1 - z 1)
      rw [sub_add_sub_cancel] at ht; have := abs_le.mp (ht.trans (add_le_add hd1 hci.2))
      exact ⟨by linarith only [this.1], by linarith only [this.2]⟩
  have hvol_U : volume (⋃ q ∈ S, q.openRegion) = (S.card : ℝ≥0∞) := by
    rw [measure_biUnion_finset (P.pairwiseDisjoint.subset fun q hq => (Finset.mem_filter.mp hq).1)
      (fun q _ => q.openRegion_measurableSet)]
    simp only [UnitSquare.volume_openRegion, Finset.sum_const, nsmul_eq_mul, mul_one]; rfl
  have hvol_B : volume B = ENNReal.ofReal ((2 * a + Real.sqrt 2) * (2 * b + Real.sqrt 2)) := by
    unfold B; rw [MeasureTheory.volume_pi_pi, Fin.prod_univ_two]
    simp only [Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one]
    rw [Real.volume_Icc, Real.volume_Icc]
    have hrt : 2 * (1 / Real.sqrt 2) = Real.sqrt 2 := by
      have hpos := Real.sqrt_pos.mpr (by norm_num : (0 : ℝ) < 2)
      field_simp [hpos.ne']; exact (Real.sq_sqrt (by norm_num)).symm
    have h0 : z 0 + (a + 1 / Real.sqrt 2) - (z 0 - (a + 1 / Real.sqrt 2)) = 2 * a + Real.sqrt 2 := by linarith only [hrt]
    have h1 : z 1 + (b + 1 / Real.sqrt 2) - (z 1 - (b + 1 / Real.sqrt 2)) = 2 * b + Real.sqrt 2 := by linarith only [hrt]
    rw [h0, h1, ← ENNReal.ofReal_mul (by positivity)]
  have hmono : volume (⋃ q ∈ S, q.openRegion) ≤ volume B :=
    measure_mono (Set.iUnion₂_subset hsub)
  rw [hvol_U, hvol_B] at hmono
  have hcard_eq : (S.card : ℝ≥0∞) = ENNReal.ofReal (S.card : ℝ) := (ENNReal.ofReal_natCast S.card).symm
  rw [hcard_eq, ENNReal.ofReal_le_ofReal_iff (by positivity)] at hmono
  exact hmono

theorem overlap_cap_11 {L : ℝ} (P : Packing L) (z : Fin 2 → ℝ) :
    (P.squares.filter fun q => |q.center 0 - z 0| ≤ 1 ∧ |q.center 1 - z 1| ≤ 1).card ≤ 11 := by
  classical
  have h := overlap_cap_rect P zero_le_one zero_le_one z
  have hrt : Real.sqrt 2 < 1.415 := by rw [Real.sqrt_lt' (by norm_num)]; norm_num
  have hlt : ((P.squares.filter fun q => |q.center 0 - z 0| ≤ 1 ∧ |q.center 1 - z 1| ≤ 1).card : ℝ) < 12 := by
    have : (2 * (1 : ℝ) + Real.sqrt 2) * (2 * (1 : ℝ) + Real.sqrt 2) < 12 := by nlinarith only [hrt, Real.sqrt_nonneg 2]
    linarith only [h, this]
  have hnat : (P.squares.filter fun q => |q.center 0 - z 0| ≤ 1 ∧ |q.center 1 - z 1| ≤ 1).card < 12 := by exact_mod_cast hlt
  omega

theorem overlap_cap_7 {L : ℝ} (P : Packing L) (z : Fin 2 → ℝ) :
    (P.squares.filter fun q => |q.center 0 - z 0| ≤ 1 ∧ |q.center 1 - z 1| ≤ 1 / 5).card ≤ 7 := by
  classical
  have h := overlap_cap_rect P zero_le_one (by norm_num : (0 : ℝ) ≤ 1 / 5) z
  have hrt : Real.sqrt 2 < 1.415 := by rw [Real.sqrt_lt' (by norm_num)]; norm_num
  have hlt : ((P.squares.filter fun q => |q.center 0 - z 0| ≤ 1 ∧ |q.center 1 - z 1| ≤ 1 / 5).card : ℝ) < 8 := by
    have : (2 * (1 : ℝ) + Real.sqrt 2) * (2 * (1 / 5 : ℝ) + Real.sqrt 2) < 8 := by nlinarith only [hrt, Real.sqrt_nonneg 2]
    linarith only [h, this]
  have hnat : (P.squares.filter fun q => |q.center 0 - z 0| ≤ 1 ∧ |q.center 1 - z 1| ≤ 1 / 5).card < 8 := by exact_mod_cast hlt
  omega

/-! ## Section 3: Exact `[0, L]^2` 4-Corner Integration by Parts for `H12_kernel` -/

/-- Harmonic kernel `H12_kernel δ x = cos(2π(x₀ + δ/2)) * cos(2π(x₁ + δ/2))`. -/
def H12_kernel (δ : ℝ) (x : Fin 2 → ℝ) : ℝ :=
  Real.cos (2 * Real.pi * (x 0 + δ / 2)) * Real.cos (2 * Real.pi * (x 1 + δ / 2))

/-- Elementary 1D interval integration by parts for `C¹` real functions. -/
theorem ibp_1d_interval {a b : ℝ} {u u' v v' : ℝ → ℝ}
    (hu : ∀ t ∈ Set.uIcc a b, HasDerivAt u (u' t) t)
    (hv : ∀ t ∈ Set.uIcc a b, HasDerivAt v (v' t) t)
    (hu' : IntervalIntegrable u' volume a b) (hv' : IntervalIntegrable v' volume a b)
    (hu_c : ContinuousOn u (Set.uIcc a b)) (hv_c : ContinuousOn v (Set.uIcc a b)) :
    ∫ t in a..b, u t * v' t = u b * v b - u a * v a - ∫ t in a..b, u' t * v t := by
  have hmul : ∀ t ∈ Set.uIcc a b, HasDerivAt (fun s => u s * v s) (u' t * v t + u t * v' t) t :=
    fun t ht => (hu t ht).mul (hv t ht)
  have hi1 : IntervalIntegrable (fun t => u' t * v t) volume a b :=
    hu'.mul_continuousOn hv_c
  have hi2 : IntervalIntegrable (fun t => u t * v' t) volume a b := by
    have h := hv'.mul_continuousOn hu_c
    exact ⟨h.1.congr_fun (fun t _ => mul_comm _ _) measurableSet_Ioc,
      h.2.congr_fun (fun t _ => mul_comm _ _) measurableSet_Ioc⟩
  have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hmul (hi1.add hi2)
  rw [intervalIntegral.integral_add hi1 hi2] at hftc
  linarith only [hftc]

/-- Exact `[0, L]^2` 4-corner and 4-edge integration by parts lower bound for `H12_kernel`. -/
theorem ibp_H12_box_lower {k : ℕ} {δ R : ℝ} (hL : 0 < (k : ℝ) - δ) (hR : (k : ℝ) - δ < R)
    {G d0 d1 d01 : (Fin 2 → ℝ) → ℝ}
    (hG_c : Continuous G) (hd0_c : Continuous d0) (hd1_c : Continuous d1) (hd01_c : Continuous d01)
    (hG_range : ∀ x, 0 ≤ G x ∧ G x ≤ 1)
    (hG_one_out : ∀ x, x ∉ symBox R → G x = 1)
    (hd0 : ∀ x, HasDerivAt (fun s : ℝ => G (x + s • stdBasis2 0)) (d0 x) 0)
    (hd1 : ∀ x, HasDerivAt (fun s : ℝ => G (x + s • stdBasis2 1)) (d1 x) 0)
    (hd01_0 : ∀ x, HasDerivAt (fun s : ℝ => d0 (x + s • stdBasis2 1)) (d01 x) 0)
    (hd01_1 : ∀ x, HasDerivAt (fun s : ℝ => d1 (x + s • stdBasis2 0)) (d01 x) 0) :
    let L := (k : ℝ) - δ;
    -(3 / (4 * Real.pi ^ 2)) * (∫ x : Fin 2 → ℝ, |d01 x|) ≤
      ∫ x in box0L L, G x * H12_kernel δ x := by
  intro L
  have hL' : 0 < L := hL
  have hpi : 0 < Real.pi := Real.pi_pos
  let c1 : ℝ → ℝ := fun t => Real.cos (2 * Real.pi * (t + δ / 2))
  let p1 : ℝ → ℝ := fun t => Real.sin (2 * Real.pi * (t + δ / 2)) / (2 * Real.pi)
  have hp1_deriv : ∀ t, HasDerivAt p1 (c1 t) t := fun t => by
    have hlin : HasDerivAt (fun s : ℝ => 2 * Real.pi * (s + δ / 2)) (2 * Real.pi) t :=
      (((hasDerivAt_id' t).add_const (δ / 2)).const_mul (2 * Real.pi)).congr_deriv (by ring)
    exact (hlin.sin.div_const (2 * Real.pi)).congr_deriv (by dsimp only [c1]; field_simp [hpi.ne'])
  have hp1_0 : p1 0 = Real.sin (Real.pi * δ) / (2 * Real.pi) := by
    dsimp only [p1]; congr 1; congr 1; ring
  have hp1_L : p1 L = -Real.sin (Real.pi * δ) / (2 * Real.pi) := by
    dsimp only [p1, L]
    have harg : 2 * Real.pi * ((k : ℝ) - δ + δ / 2) = -(Real.pi * δ) + (k : ℤ) * (2 * Real.pi) := by
      push_cast; ring
    rw [harg, Real.sin_add_int_mul_two_pi, Real.sin_neg, neg_div]
  have hp1_abs : ∀ t, |p1 t| ≤ 1 / (2 * Real.pi) := fun t => by
    dsimp only [p1]; rw [abs_div, abs_of_pos (by positivity : 0 < 2 * Real.pi)]
    exact div_le_div_of_nonneg_right (Real.abs_sin_le_one _) (by positivity)
  have hvec_x : ∀ y1 : ℝ, Continuous (fun t : ℝ => vec2 t y1) := fun y1 =>
    continuous_pi fun i : Fin 2 => by
      fin_cases i
      · exact continuous_id
      · exact continuous_const
  have hvec_y : ∀ x0 : ℝ, Continuous (fun s : ℝ => vec2 x0 s) := fun x0 =>
    continuous_pi fun i : Fin 2 => by
      fin_cases i
      · exact continuous_const
      · exact continuous_id
  have hvec_p : Continuous (fun p : ℝ × ℝ => vec2 p.1 p.2) :=
    continuous_pi fun i : Fin 2 => by
      fin_cases i
      · exact continuous_fst
      · exact continuous_snd
  have hc1_c0 : Continuous c1 := Real.continuous_cos.comp (continuous_const.mul (continuous_id.add continuous_const))
  have hp1_c0 : Continuous p1 := (Real.continuous_sin.comp (continuous_const.mul (continuous_id.add continuous_const))).div_const _
  have hbox_eq : ∫ x in box0L L, G x * H12_kernel δ x =
      ∫ x0 in (0 : ℝ)..L, ∫ x1 in (0 : ℝ)..L, G (vec2 x0 x1) * c1 x0 * c1 x1 := by
    have hpre : fin2EquivProd ⁻¹' (Set.Icc 0 L ×ˢ Set.Icc 0 L) = box0L L := by
      ext x
      change (0 ≤ x 0 ∧ x 0 ≤ L) ∧ (0 ≤ x 1 ∧ x 1 ≤ L) ↔ 0 ≤ x 0 ∧ x 0 ≤ L ∧ 0 ≤ x 1 ∧ x 1 ≤ L
      tauto
    rw [← hpre]
    have hchg := fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
      (fun p : ℝ × ℝ => G (vec2 p.1 p.2) * c1 p.1 * c1 p.2) (Set.Icc 0 L ×ˢ Set.Icc 0 L)
    have hcongr : ∫ x in fin2EquivProd ⁻¹' (Set.Icc 0 L ×ˢ Set.Icc 0 L), G x * H12_kernel δ x =
        ∫ x in fin2EquivProd ⁻¹' (Set.Icc 0 L ×ˢ Set.Icc 0 L),
          G (vec2 (fin2EquivProd x).1 (fin2EquivProd x).2) * c1 (fin2EquivProd x).1 * c1 (fin2EquivProd x).2 :=
      setIntegral_congr_fun (fin2EquivProd.measurable (measurableSet_Icc.prod measurableSet_Icc)) fun x _ => by
        rw [vec2_fin2EquivProd]
        change G x * (c1 (x 0) * c1 (x 1)) = G x * c1 (x 0) * c1 (x 1)
        ring
    rw [hcongr, hchg, Measure.volume_eq_prod]
    have hc_int : IntegrableOn (fun p : ℝ × ℝ => G (vec2 p.1 p.2) * c1 p.1 * c1 p.2)
        (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) (volume.prod volume) := by
      rw [← Measure.volume_eq_prod]
      exact (((hG_c.comp hvec_p).mul (hc1_c0.comp continuous_fst)).mul (hc1_c0.comp continuous_snd)).continuousOn.integrableOn_compact
        (isCompact_Icc.prod isCompact_Icc)
    rw [setIntegral_prod_real hc_int]
    simp_rw [integral_Icc_eq_integral_Ioc, ← intervalIntegral.integral_of_le hL'.le]
  have hibp_x1 : ∀ x0 : ℝ, ∫ x1 in (0 : ℝ)..L, G (vec2 x0 x1) * c1 x1 =
      G (vec2 x0 L) * p1 L - G (vec2 x0 0) * p1 0 - ∫ x1 in (0 : ℝ)..L, d1 (vec2 x0 x1) * p1 x1 := fun x0 =>
    ibp_1d_interval (a := (0 : ℝ)) (b := L)
      (u := fun x1 => G (vec2 x0 x1)) (u' := fun x1 => d1 (vec2 x0 x1)) (v := p1) (v' := c1)
      (fun t _ => hasDerivAt_shift_zero (by
        have hd := hd1 (vec2 x0 t)
        have hfn : (fun τ => G (vec2 x0 t + τ • stdBasis2 1)) = fun τ => G (vec2 x0 (t + τ)) := by
          funext τ; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rwa [hfn] at hd))
      (fun t _ => hp1_deriv t)
      ((hd1_c.comp (hvec_y x0)).intervalIntegrable _ _) (hc1_c0.intervalIntegrable _ _)
      (hG_c.comp (hvec_y x0)).continuousOn hp1_c0.continuousOn
  have hibp_x0_G : ∀ y : ℝ, ∫ x0 in (0 : ℝ)..L, G (vec2 x0 y) * c1 x0 =
      G (vec2 L y) * p1 L - G (vec2 0 y) * p1 0 - ∫ x0 in (0 : ℝ)..L, d0 (vec2 x0 y) * p1 x0 := fun y =>
    ibp_1d_interval (a := (0 : ℝ)) (b := L)
      (u := fun x0 => G (vec2 x0 y)) (u' := fun x0 => d0 (vec2 x0 y)) (v := p1) (v' := c1)
      (fun t _ => hasDerivAt_shift_zero (by
        have hd := hd0 (vec2 t y)
        have hfn : (fun τ => G (vec2 t y + τ • stdBasis2 0)) = fun τ => G (vec2 (t + τ) y) := by
          funext τ; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rwa [hfn] at hd))
      (fun t _ => hp1_deriv t)
      ((hd0_c.comp (hvec_x y)).intervalIntegrable _ _) (hc1_c0.intervalIntegrable _ _)
      (hG_c.comp (hvec_x y)).continuousOn hp1_c0.continuousOn
  have hibp_x0_d1 : ∀ x1 : ℝ, ∫ x0 in (0 : ℝ)..L, d1 (vec2 x0 x1) * c1 x0 =
      d1 (vec2 L x1) * p1 L - d1 (vec2 0 x1) * p1 0 - ∫ x0 in (0 : ℝ)..L, d01 (vec2 x0 x1) * p1 x0 := fun x1 =>
    ibp_1d_interval (a := (0 : ℝ)) (b := L)
      (u := fun x0 => d1 (vec2 x0 x1)) (u' := fun x0 => d01 (vec2 x0 x1)) (v := p1) (v' := c1)
      (fun t _ => hasDerivAt_shift_zero (by
        have hd := hd01_1 (vec2 t x1)
        have hfn : (fun τ => d1 (vec2 t x1 + τ • stdBasis2 0)) = fun τ => d1 (vec2 (t + τ) x1) := by
          funext τ; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rwa [hfn] at hd))
      (fun t _ => hp1_deriv t)
      ((hd01_c.comp (hvec_x x1)).intervalIntegrable _ _) (hc1_c0.intervalIntegrable _ _)
      (hd1_c.comp (hvec_x x1)).continuousOn hp1_c0.continuousOn
  have hIBP_exact :
      ∫ x in box0L L, G x * H12_kernel δ x =
        (Real.sin (Real.pi * δ) ^ 2 / (4 * Real.pi ^ 2)) *
          (G (vec2 L L) + G (vec2 0 L) + G (vec2 L 0) + G (vec2 0 0)) +
        (∫ x0 in (0 : ℝ)..L, ∫ x1 in (0 : ℝ)..L, d01 (vec2 x0 x1) * p1 x0 * p1 x1) -
        (∫ x0 in (0 : ℝ)..L, (d0 (vec2 x0 L) * p1 L - d0 (vec2 x0 0) * p1 0) * p1 x0) -
        (∫ x1 in (0 : ℝ)..L, (d1 (vec2 L x1) * p1 L - d1 (vec2 0 x1) * p1 0) * p1 x1) := by
    rw [hbox_eq]
    have hinner : ∀ x0 : ℝ, (∫ x1 in (0 : ℝ)..L, G (vec2 x0 x1) * c1 x0 * c1 x1) =
        c1 x0 * (G (vec2 x0 L) * p1 L - G (vec2 x0 0) * p1 0) -
        c1 x0 * (∫ x1 in (0 : ℝ)..L, d1 (vec2 x0 x1) * p1 x1) := fun x0 => by
      have h1 : (fun x1 => G (vec2 x0 x1) * c1 x0 * c1 x1) = fun x1 => c1 x0 * (G (vec2 x0 x1) * c1 x1) := by
        funext x1; ring
      rw [h1, intervalIntegral.integral_const_mul, hibp_x1 x0]; ring
    simp_rw [hinner]
    have hc1_c : Continuous c1 := Real.continuous_cos.comp (continuous_const.mul (continuous_id.add continuous_const))
    have hp1_c : Continuous p1 := (Real.continuous_sin.comp (continuous_const.mul (continuous_id.add continuous_const))).div_const _
    have hi_a : IntervalIntegrable (fun x0 => c1 x0 * (G (vec2 x0 L) * p1 L - G (vec2 x0 0) * p1 0)) volume 0 L :=
      (hc1_c.mul (((hG_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const)).mul continuous_const).sub
        ((hG_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const)).mul continuous_const))).intervalIntegrable _ _
    have hFub_d1 : ∫ x0 in (0 : ℝ)..L, c1 x0 * (∫ x1 in (0 : ℝ)..L, d1 (vec2 x0 x1) * p1 x1) =
        ∫ x1 in (0 : ℝ)..L, p1 x1 * (∫ x0 in (0 : ℝ)..L, d1 (vec2 x0 x1) * c1 x0) := by
      simp_rw [← intervalIntegral.integral_const_mul, intervalIntegral.integral_of_le hL'.le]
      rw [← integral_Icc_eq_integral_Ioc, ← integral_Icc_eq_integral_Ioc]
      simp_rw [← integral_Icc_eq_integral_Ioc]
      have hJ_c : Continuous (fun p : ℝ × ℝ => c1 p.1 * (d1 (vec2 p.1 p.2) * p1 p.2)) :=
        (hc1_c.comp continuous_fst).mul ((hd1_c.comp hvec_p).mul (hp1_c.comp continuous_snd))
      have hJ_int : IntegrableOn (fun p : ℝ × ℝ => c1 p.1 * (d1 (vec2 p.1 p.2) * p1 p.2))
          (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) (volume.prod volume) := by
        rw [← Measure.volume_eq_prod]
        exact hJ_c.continuousOn.integrableOn_compact (isCompact_Icc (a := 0) (b := L) |>.prod isCompact_Icc)
      have h1 := setIntegral_prod_real hJ_int
      have h2 := setIntegral_prod_symm_real hJ_int
      have heq_f : ∀ x1, ∫ x0 in Set.Icc (0 : ℝ) L, c1 x0 * (d1 (vec2 x0 x1) * p1 x1) =
          ∫ x0 in Set.Icc (0 : ℝ) L, p1 x1 * (d1 (vec2 x0 x1) * c1 x0) := fun x1 => by
        congr 1; funext x0; ring
      simp_rw [← heq_f]; linarith only [h1, h2]
    have hi_b' : IntervalIntegrable (fun x0 => c1 x0 * ∫ x1 in (0 : ℝ)..L, d1 (vec2 x0 x1) * p1 x1) volume 0 L := by
      rw [intervalIntegrable_iff_integrableOn_Ioc_of_le hL'.le]
      have hJ_c : Continuous (fun p : ℝ × ℝ => c1 p.1 * (d1 (vec2 p.1 p.2) * p1 p.2)) :=
        (hc1_c.comp continuous_fst).mul ((hd1_c.comp hvec_p).mul (hp1_c.comp continuous_snd))
      have hJ_int : IntegrableOn (fun p : ℝ × ℝ => c1 p.1 * (d1 (vec2 p.1 p.2) * p1 p.2))
          (Set.Ioc (0 : ℝ) L ×ˢ Set.Ioc (0 : ℝ) L) (volume.prod volume) := by
        rw [← Measure.volume_eq_prod]
        exact (hJ_c.continuousOn.integrableOn_compact (isCompact_Icc (a := 0) (b := L) |>.prod isCompact_Icc)).mono_set
          (Set.prod_mono Set.Ioc_subset_Icc_self Set.Ioc_subset_Icc_self)
      rw [IntegrableOn, ← Measure.prod_restrict] at hJ_int
      refine hJ_int.integral_prod_left.congr (Eventually.of_forall fun x0 => ?_)
      dsimp only; rw [intervalIntegral.integral_of_le hL'.le, ← integral_const_mul]
    rw [intervalIntegral.integral_sub hi_a hi_b', hFub_d1]
    have hsplit_a : ∫ x0 in (0 : ℝ)..L, c1 x0 * (G (vec2 x0 L) * p1 L - G (vec2 x0 0) * p1 0) =
        p1 L * (∫ x0 in (0 : ℝ)..L, G (vec2 x0 L) * c1 x0) - p1 0 * (∫ x0 in (0 : ℝ)..L, G (vec2 x0 0) * c1 x0) := by
      have hpt : ∀ x0, c1 x0 * (G (vec2 x0 L) * p1 L - G (vec2 x0 0) * p1 0) =
          p1 L * (G (vec2 x0 L) * c1 x0) - p1 0 * (G (vec2 x0 0) * c1 x0) := fun _ => by ring
      simp_rw [hpt]
      have ha1 : IntervalIntegrable (fun x0 => p1 L * (G (vec2 x0 L) * c1 x0)) volume 0 L :=
        (continuous_const.mul ((hG_c.comp (hvec_x L)).mul hc1_c)).intervalIntegrable _ _
      have ha2 : IntervalIntegrable (fun x0 => p1 0 * (G (vec2 x0 0) * c1 x0)) volume 0 L :=
        (continuous_const.mul ((hG_c.comp (hvec_x 0)).mul hc1_c)).intervalIntegrable _ _
      rw [intervalIntegral.integral_sub ha1 ha2, intervalIntegral.integral_const_mul, intervalIntegral.integral_const_mul]
    rw [hsplit_a, hibp_x0_G L, hibp_x0_G 0]
    simp_rw [hibp_x0_d1]
    have hsplit_d1 : ∫ x1 in (0 : ℝ)..L, p1 x1 * (d1 (vec2 L x1) * p1 L - d1 (vec2 0 x1) * p1 0 - ∫ x0 in (0 : ℝ)..L, d01 (vec2 x0 x1) * p1 x0) =
        (∫ x1 in (0 : ℝ)..L, (d1 (vec2 L x1) * p1 L - d1 (vec2 0 x1) * p1 0) * p1 x1) -
        (∫ x0 in (0 : ℝ)..L, ∫ x1 in (0 : ℝ)..L, d01 (vec2 x0 x1) * p1 x0 * p1 x1) := by
      have hpt : ∀ x1, p1 x1 * (d1 (vec2 L x1) * p1 L - d1 (vec2 0 x1) * p1 0 - ∫ x0 in (0 : ℝ)..L, d01 (vec2 x0 x1) * p1 x0) =
          (d1 (vec2 L x1) * p1 L - d1 (vec2 0 x1) * p1 0) * p1 x1 - p1 x1 * (∫ x0 in (0 : ℝ)..L, d01 (vec2 x0 x1) * p1 x0) := fun _ => by ring
      simp_rw [hpt]
      have hi1 : IntervalIntegrable (fun x1 => (d1 (vec2 L x1) * p1 L - d1 (vec2 0 x1) * p1 0) * p1 x1) volume 0 L :=
        ((((hd1_c.comp (hvec_y L)).mul continuous_const).sub ((hd1_c.comp (hvec_y 0)).mul continuous_const)).mul hp1_c).intervalIntegrable _ _
      have hi2 : IntervalIntegrable (fun x1 => p1 x1 * ∫ x0 in (0 : ℝ)..L, d01 (vec2 x0 x1) * p1 x0) volume 0 L := by
        rw [intervalIntegrable_iff_integrableOn_Ioc_of_le hL'.le]
        have hK_c : Continuous (fun p : ℝ × ℝ => d01 (vec2 p.1 p.2) * p1 p.1 * p1 p.2) :=
          ((hd01_c.comp hvec_p).mul (hp1_c.comp continuous_fst)).mul (hp1_c.comp continuous_snd)
        have hK_int : IntegrableOn (fun p : ℝ × ℝ => d01 (vec2 p.1 p.2) * p1 p.1 * p1 p.2)
            (Set.Ioc (0 : ℝ) L ×ˢ Set.Ioc (0 : ℝ) L) (volume.prod volume) := by
          rw [← Measure.volume_eq_prod]
          exact (hK_c.continuousOn.integrableOn_compact (isCompact_Icc (a := 0) (b := L) |>.prod isCompact_Icc)).mono_set
            (Set.prod_mono Set.Ioc_subset_Icc_self Set.Ioc_subset_Icc_self)
        rw [IntegrableOn, ← Measure.prod_restrict] at hK_int
        refine hK_int.integral_prod_right.congr (Eventually.of_forall fun x1 => ?_)
        dsimp only; rw [intervalIntegral.integral_of_le hL'.le, ← integral_const_mul]
        congr 1; funext x0; ring
      rw [intervalIntegral.integral_sub hi1 hi2]
      congr 1
      simp_rw [← intervalIntegral.integral_const_mul, intervalIntegral.integral_of_le hL'.le]
      rw [← integral_Icc_eq_integral_Ioc, ← integral_Icc_eq_integral_Ioc]
      simp_rw [← integral_Icc_eq_integral_Ioc]
      have hK_c : Continuous (fun p : ℝ × ℝ => d01 (vec2 p.1 p.2) * p1 p.1 * p1 p.2) :=
        ((hd01_c.comp hvec_p).mul (hp1_c.comp continuous_fst)).mul (hp1_c.comp continuous_snd)
      have hK_int : IntegrableOn (fun p : ℝ × ℝ => d01 (vec2 p.1 p.2) * p1 p.1 * p1 p.2)
          (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) (volume.prod volume) := by
        rw [← Measure.volume_eq_prod]
        exact hK_c.continuousOn.integrableOn_compact (isCompact_Icc (a := 0) (b := L) |>.prod isCompact_Icc)
      have h1 := setIntegral_prod_real hK_int
      have h2 := setIntegral_prod_symm_real hK_int
      have hcomm : ∀ x1, ∫ x0 in Set.Icc (0 : ℝ) L, p1 x1 * (d01 (vec2 x0 x1) * p1 x0) =
          ∫ x0 in Set.Icc (0 : ℝ) L, d01 (vec2 x0 x1) * p1 x0 * p1 x1 := fun x1 => by congr 1; funext x0; ring
      simp_rw [hcomm]; linarith only [h1, h2]
    rw [hsplit_d1]
    have hmerge0 : p1 L * (∫ x0 in (0 : ℝ)..L, d0 (vec2 x0 L) * p1 x0) - p1 0 * (∫ x0 in (0 : ℝ)..L, d0 (vec2 x0 0) * p1 x0) =
        ∫ x0 in (0 : ℝ)..L, (d0 (vec2 x0 L) * p1 L - d0 (vec2 x0 0) * p1 0) * p1 x0 := by
      have hm1 : IntervalIntegrable (fun x0 => p1 L * (d0 (vec2 x0 L) * p1 x0)) volume 0 L :=
        (continuous_const.mul ((hd0_c.comp (hvec_x L)).mul hp1_c)).intervalIntegrable _ _
      have hm2 : IntervalIntegrable (fun x0 => p1 0 * (d0 (vec2 x0 0) * p1 x0)) volume 0 L :=
        (continuous_const.mul ((hd0_c.comp (hvec_x 0)).mul hp1_c)).intervalIntegrable _ _
      rw [← intervalIntegral.integral_const_mul, ← intervalIntegral.integral_const_mul,
        ← intervalIntegral.integral_sub hm1 hm2]
      congr 1; funext x0; ring
    have hcorn : p1 L * (G (vec2 L L) * p1 L - G (vec2 0 L) * p1 0) - p1 0 * (G (vec2 L 0) * p1 L - G (vec2 0 0) * p1 0) =
        (Real.sin (Real.pi * δ) ^ 2 / (4 * Real.pi ^ 2)) *
          (G (vec2 L L) + G (vec2 0 L) + G (vec2 L 0) + G (vec2 0 0)) := by
      rw [hp1_0, hp1_L]; ring
    linarith only [hmerge0, hcorn]
  have hopenR : IsOpen (symBox R)ᶜ :=
    ((isClosed_le (continuous_abs.comp (continuous_apply 0)) continuous_const).inter
      (isClosed_le (continuous_abs.comp (continuous_apply 1)) continuous_const)).isOpen_compl
  have hopenR1 : IsOpen (symBox (R + 1))ᶜ :=
    ((isClosed_le (continuous_abs.comp (continuous_apply 0)) continuous_const).inter
      (isClosed_le (continuous_abs.comp (continuous_apply 1)) continuous_const)).isOpen_compl
  have hd01_supp : ∀ x : Fin 2 → ℝ, x ∉ symBox (R + 2) → d01 x = 0 := fun x hx => by
    have hxnot : x ∉ symBox (R + 1) := fun hm => hx ⟨by linarith only [hm.1], by linarith only [hm.2]⟩
    have hd0_zero : ∀ y : Fin 2 → ℝ, y ∉ symBox (R + 1) → d0 y = 0 := fun y hy => by
      have hynot : y ∉ symBox R := fun hm => hy ⟨by linarith only [hm.1], by linarith only [hm.2]⟩
      have hcont : Continuous (fun s : ℝ => y + s • stdBasis2 0) := continuous_const.add (continuous_id.smul continuous_const)
      have hev : (fun s => G (y + s • stdBasis2 0)) =ᶠ[𝓝 (0 : ℝ)] fun _ => (1 : ℝ) := by
        filter_upwards [hcont.continuousAt.preimage_mem_nhds (hopenR.mem_nhds (by simpa using hynot))] with s hs
        exact hG_one_out _ hs
      exact (hd0 y).unique ((hasDerivAt_const (0 : ℝ) (1 : ℝ)).congr_of_eventuallyEq hev)
    have hcont : Continuous (fun s : ℝ => x + s • stdBasis2 1) := continuous_const.add (continuous_id.smul continuous_const)
    have hev : (fun s => d0 (x + s • stdBasis2 1)) =ᶠ[𝓝 (0 : ℝ)] fun _ => (0 : ℝ) := by
      filter_upwards [hcont.continuousAt.preimage_mem_nhds (hopenR1.mem_nhds (by simpa using hxnot))] with s hs
      exact hd0_zero _ hs
    exact (hd01_0 x).unique ((hasDerivAt_const (0 : ℝ) (0 : ℝ)).congr_of_eventuallyEq hev)
  have hd01_int : Integrable (fun x : Fin 2 → ℝ => |d01 x|) volume :=
    hd01_c.abs.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_univ_pi fun _ : Fin 2 => isCompact_Icc (a := -(R + 2)) (b := R + 2)) fun x hx => by
        by_contra hnot; apply hx
        have hnotS : x ∉ symBox (R + 2) := fun hm => hnot fun i _ => abs_le.mp (by fin_cases i; exact hm.1; exact hm.2)
        dsimp only; rw [hd01_supp x hnotS, abs_zero])
  have hd01_prod : Integrable (fun p : ℝ × ℝ => |d01 (vec2 p.1 p.2)|) (volume.prod volume) := by
    have hcomp : (fun x : Fin 2 → ℝ => |d01 x|) = (fun p : ℝ × ℝ => |d01 (vec2 p.1 p.2)|) ∘ fin2EquivProd := by
      funext x; dsimp only [Function.comp_apply]; rw [vec2_fin2EquivProd]
    rw [hcomp] at hd01_int
    exact (fin2EquivProd_measurePreserving.integrable_comp_emb fin2EquivProd.measurableEmbedding).mp hd01_int
  have hd01_fub : ∫ x0 : ℝ, ∫ x1 : ℝ, |d01 (vec2 x0 x1)| = ∫ x : Fin 2 → ℝ, |d01 x| := by
    rw [← integral_prod _ hd01_prod, ← Measure.volume_eq_prod,
      ← fin2EquivProd_measurePreserving.integral_comp' (g := fun p : ℝ × ℝ => |d01 (vec2 p.1 p.2)|)]
    exact integral_congr_ae (Eventually.of_forall fun x => by dsimp only; rw [vec2_fin2EquivProd])
  have hd01_fub_symm : ∫ x1 : ℝ, ∫ x0 : ℝ, |d01 (vec2 x0 x1)| = ∫ x : Fin 2 → ℝ, |d01 x| := by
    rw [← integral_prod_symm _ hd01_prod, ← Measure.volume_eq_prod,
      ← fin2EquivProd_measurePreserving.integral_comp' (g := fun p : ℝ × ℝ => |d01 (vec2 p.1 p.2)|)]
    exact integral_congr_ae (Eventually.of_forall fun x => by dsimp only; rw [vec2_fin2EquivProd])
  have ht1 : |∫ x0 in (0 : ℝ)..L, ∫ x1 in (0 : ℝ)..L, d01 (vec2 x0 x1) * p1 x0 * p1 x1| ≤
      (1 / (4 * Real.pi ^ 2)) * ∫ x : Fin 2 → ℝ, |d01 x| := by
    simp_rw [intervalIntegral.integral_of_le hL'.le]
    have hp1_c : Continuous p1 := hp1_c0
    calc |∫ x0 in Set.Ioc 0 L, ∫ x1 in Set.Ioc 0 L, d01 (vec2 x0 x1) * p1 x0 * p1 x1|
        ≤ ∫ x0 in Set.Ioc 0 L, |∫ x1 in Set.Ioc 0 L, d01 (vec2 x0 x1) * p1 x0 * p1 x1| := abs_integral_le_integral_abs
      _ ≤ ∫ x0 in Set.Ioc 0 L, ∫ x1 in Set.Ioc 0 L, (1 / (4 * Real.pi ^ 2)) * |d01 (vec2 x0 x1)| := by
          refine setIntegral_mono_on ?_ ?_ measurableSet_Ioc fun x0 _ => ?_
          · have hK_c : Continuous (fun p : ℝ × ℝ => d01 (vec2 p.1 p.2) * p1 p.1 * p1 p.2) :=
              ((hd01_c.comp hvec_p).mul (hp1_c.comp continuous_fst)).mul (hp1_c.comp continuous_snd)
            have hKi : IntegrableOn (fun p : ℝ × ℝ => d01 (vec2 p.1 p.2) * p1 p.1 * p1 p.2)
                (Set.Ioc 0 L ×ˢ Set.Ioc 0 L) (volume.prod volume) := by
              rw [← Measure.volume_eq_prod]
              exact (hK_c.continuousOn.integrableOn_compact (isCompact_Icc (a := 0) (b := L) |>.prod isCompact_Icc)).mono_set
                (Set.prod_mono Set.Ioc_subset_Icc_self Set.Ioc_subset_Icc_self)
            rw [IntegrableOn, ← Measure.prod_restrict] at hKi
            exact hKi.integral_prod_left.abs
          · have hDi : IntegrableOn (fun p : ℝ × ℝ => (1 / (4 * Real.pi ^ 2)) * |d01 (vec2 p.1 p.2)|)
                (Set.Ioc 0 L ×ˢ Set.Ioc 0 L) (volume.prod volume) :=
              (hd01_prod.const_mul (1 / (4 * Real.pi ^ 2))).integrableOn
            rw [IntegrableOn, ← Measure.prod_restrict] at hDi
            exact hDi.integral_prod_left
          · refine abs_integral_le_integral_abs.trans (setIntegral_mono_on ?_ ?_ measurableSet_Ioc fun x1 _ => ?_)
            · exact (((hd01_c.comp (hvec_y x0)).mul continuous_const).mul hp1_c).abs.integrableOn_Ioc
            · exact ((hd01_c.abs.comp (hvec_y x0)).const_mul _).integrableOn_Ioc
            · rw [abs_mul, abs_mul]
              have hprod : |p1 x0| * |p1 x1| ≤ 1 / (4 * Real.pi ^ 2) :=
                (mul_le_mul (hp1_abs x0) (hp1_abs x1) (abs_nonneg _) (by positivity)).trans_eq (by ring)
              calc |d01 (vec2 x0 x1)| * |p1 x0| * |p1 x1| = |d01 (vec2 x0 x1)| * (|p1 x0| * |p1 x1|) := by ring
                _ ≤ |d01 (vec2 x0 x1)| * (1 / (4 * Real.pi ^ 2)) := mul_le_mul_of_nonneg_left hprod (abs_nonneg _)
                _ = (1 / (4 * Real.pi ^ 2)) * |d01 (vec2 x0 x1)| := by ring
      _ ≤ ∫ x0 : ℝ, ∫ x1 : ℝ, (1 / (4 * Real.pi ^ 2)) * |d01 (vec2 x0 x1)| := by
          have hinner_le : ∀ x0 : ℝ, ∫ x1 in Set.Ioc 0 L, (1 / (4 * Real.pi ^ 2)) * |d01 (vec2 x0 x1)| ≤
              ∫ x1 : ℝ, (1 / (4 * Real.pi ^ 2)) * |d01 (vec2 x0 x1)| := fun x0 => by
            refine setIntegral_le_integral ?_ (Eventually.of_forall fun _ => by positivity)
            exact ((hd01_c.abs.comp (hvec_y x0)).const_mul _).integrable_of_hasCompactSupport
              (HasCompactSupport.of_support_subset_isCompact (isCompact_Icc (a := -(R + 2)) (b := R + 2)) fun x1 hx1 => by
                by_contra hnot; apply hx1
                have h0 := hd01_supp (vec2 x0 x1) (fun hm => hnot (abs_le.mp hm.2))
                dsimp only [Function.comp_apply]; rw [h0, abs_zero, mul_zero])
          have hDi : IntegrableOn (fun p : ℝ × ℝ => (1 / (4 * Real.pi ^ 2)) * |d01 (vec2 p.1 p.2)|)
              (Set.Ioc 0 L ×ˢ Set.Ioc 0 L) (volume.prod volume) :=
            (hd01_prod.const_mul (1 / (4 * Real.pi ^ 2))).integrableOn
          rw [IntegrableOn, ← Measure.prod_restrict] at hDi
          refine (setIntegral_mono_on hDi.integral_prod_left
            ((hd01_prod.const_mul _).integral_prod_left.integrableOn) measurableSet_Ioc fun x0 _ => hinner_le x0).trans ?_
          exact setIntegral_le_integral ((hd01_prod.const_mul _).integral_prod_left)
            (Eventually.of_forall fun _ => integral_nonneg fun _ => by positivity)
      _ = (1 / (4 * Real.pi ^ 2)) * ∫ x : Fin 2 → ℝ, |d01 x| := by
          simp_rw [integral_const_mul]; rw [hd01_fub]
  have hd0_edge : ∀ x0 : ℝ, |d0 (vec2 x0 L)| + |d0 (vec2 x0 0)| ≤ ∫ x1 : ℝ, |d01 (vec2 x0 x1)| := fun x0 => by
    have hd0_zero_out : ∀ y1 : ℝ, R + 1 ≤ |y1| → d0 (vec2 x0 y1) = 0 := fun y1 hy1 => by
      have hynot : vec2 x0 y1 ∉ symBox R := fun hm => by have : |y1| ≤ R := hm.2; linarith only [hy1, this]
      have hcont : Continuous (fun s : ℝ => vec2 x0 y1 + s • stdBasis2 0) := continuous_const.add (continuous_id.smul continuous_const)
      have hev : (fun s => G (vec2 x0 y1 + s • stdBasis2 0)) =ᶠ[𝓝 (0 : ℝ)] fun _ => (1 : ℝ) := by
        filter_upwards [hcont.continuousAt.preimage_mem_nhds (hopenR.mem_nhds (by simpa using hynot))] with s hs
        exact hG_one_out _ hs
      exact (hd0 (vec2 x0 y1)).unique ((hasDerivAt_const (0 : ℝ) (1 : ℝ)).congr_of_eventuallyEq hev)
    have hhi : |d0 (vec2 x0 L)| ≤ ∫ s in Set.Ioc L (R + 2), |d01 (vec2 x0 s)| := by
      have h := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := L) (b := R + 2)
        (f := fun s => d0 (vec2 x0 s)) (f' := fun s => d01 (vec2 x0 s))
        (fun s _ => by
          have hd := hd01_0 (vec2 x0 s)
          have hfn : (fun τ => d0 (vec2 x0 s + τ • stdBasis2 1)) = fun τ => d0 (vec2 x0 (s + τ)) := by
            funext τ; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rw [hfn] at hd; exact hasDerivAt_iff_tendsto_slope_zero.mpr (by simpa using hasDerivAt_iff_tendsto_slope_zero.mp hd))
        ((hd01_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id)).intervalIntegrable _ _)
      rw [hd0_zero_out (R + 2) (by rw [abs_of_pos (by linarith only [hL, hR])]; linarith only [hL, hR]), zero_sub] at h
      rw [← abs_neg, ← h, intervalIntegral.integral_of_le (by linarith only [hR])]; exact abs_integral_le_integral_abs
    have hlo : |d0 (vec2 x0 0)| ≤ ∫ s in Set.Ioc (-(R + 2)) 0, |d01 (vec2 x0 s)| := by
      have h := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := -(R + 2)) (b := 0)
        (f := fun s => d0 (vec2 x0 s)) (f' := fun s => d01 (vec2 x0 s))
        (fun s _ => by
          have hd := hd01_0 (vec2 x0 s)
          have hfn : (fun τ => d0 (vec2 x0 s + τ • stdBasis2 1)) = fun τ => d0 (vec2 x0 (s + τ)) := by
            funext τ; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rw [hfn] at hd; exact hasDerivAt_iff_tendsto_slope_zero.mpr (by simpa using hasDerivAt_iff_tendsto_slope_zero.mp hd))
        ((hd01_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id)).intervalIntegrable _ _)
      rw [hd0_zero_out (-(R + 2)) (by rw [abs_neg, abs_of_pos (by linarith only [hL, hR])]; linarith only [hL, hR]), sub_zero] at h
      rw [← h, intervalIntegral.integral_of_le (by linarith only [hL, hR])]; exact abs_integral_le_integral_abs
    have hi_x0 : Integrable (fun s => |d01 (vec2 x0 s)|) volume :=
      (hd01_c.abs.comp (hvec_y x0)).integrable_of_hasCompactSupport
        (HasCompactSupport.of_support_subset_isCompact (isCompact_Icc (a := -(R + 2)) (b := R + 2)) fun s hs => by
          by_contra hnot; apply hs; dsimp only [Function.comp_apply]
          rw [hd01_supp (vec2 x0 s) (fun hm => hnot (abs_le.mp hm.2)), abs_zero])
    have hdisj : Disjoint (Set.Ioc L (R + 2)) (Set.Ioc (-(R + 2)) 0) :=
      (Set.Ioc_disjoint_Ioc_of_le hL.le).symm
    calc |d0 (vec2 x0 L)| + |d0 (vec2 x0 0)|
        ≤ (∫ s in Set.Ioc L (R + 2), |d01 (vec2 x0 s)|) + (∫ s in Set.Ioc (-(R + 2)) 0, |d01 (vec2 x0 s)|) := add_le_add hhi hlo
      _ = ∫ s in Set.Ioc L (R + 2) ∪ Set.Ioc (-(R + 2)) 0, |d01 (vec2 x0 s)| :=
          (setIntegral_union hdisj measurableSet_Ioc hi_x0.integrableOn hi_x0.integrableOn).symm
      _ ≤ ∫ s : ℝ, |d01 (vec2 x0 s)| := setIntegral_le_integral hi_x0 (Eventually.of_forall fun _ => abs_nonneg _)
  have ht2 : |∫ x0 in (0 : ℝ)..L, (d0 (vec2 x0 L) * p1 L - d0 (vec2 x0 0) * p1 0) * p1 x0| ≤
      (1 / (4 * Real.pi ^ 2)) * ∫ x : Fin 2 → ℝ, |d01 x| := by
    rw [intervalIntegral.integral_of_le hL.le]
    have hp1_c : Continuous p1 := (Real.continuous_sin.comp (continuous_const.mul (continuous_id.add continuous_const))).div_const _
    calc |∫ x0 in Set.Ioc 0 L, (d0 (vec2 x0 L) * p1 L - d0 (vec2 x0 0) * p1 0) * p1 x0|
        ≤ ∫ x0 in Set.Ioc 0 L, |(d0 (vec2 x0 L) * p1 L - d0 (vec2 x0 0) * p1 0) * p1 x0| := abs_integral_le_integral_abs
      _ ≤ ∫ x0 in Set.Ioc 0 L, (1 / (4 * Real.pi ^ 2)) * (∫ x1 : ℝ, |d01 (vec2 x0 x1)|) := by
          refine setIntegral_mono_on ?_ ((hd01_prod.integral_prod_left.const_mul _).integrableOn) measurableSet_Ioc fun x0 _ => ?_
          · exact ((((hd0_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const)).mul continuous_const).sub
              ((hd0_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const)).mul continuous_const)).mul hp1_c).abs.integrableOn_Ioc
          · rw [abs_mul]
            have h1 : |d0 (vec2 x0 L) * p1 L - d0 (vec2 x0 0) * p1 0| ≤
                (1 / (2 * Real.pi)) * (|d0 (vec2 x0 L)| + |d0 (vec2 x0 0)|) := by
              calc |d0 (vec2 x0 L) * p1 L - d0 (vec2 x0 0) * p1 0|
                  ≤ |d0 (vec2 x0 L) * p1 L| + |d0 (vec2 x0 0) * p1 0| := abs_sub _ _
                _ = |d0 (vec2 x0 L)| * |p1 L| + |d0 (vec2 x0 0)| * |p1 0| := by rw [abs_mul, abs_mul]
                _ ≤ |d0 (vec2 x0 L)| * (1 / (2 * Real.pi)) + |d0 (vec2 x0 0)| * (1 / (2 * Real.pi)) :=
                    add_le_add (mul_le_mul_of_nonneg_left (hp1_abs L) (abs_nonneg _))
                      (mul_le_mul_of_nonneg_left (hp1_abs 0) (abs_nonneg _))
                _ = (1 / (2 * Real.pi)) * (|d0 (vec2 x0 L)| + |d0 (vec2 x0 0)|) := by ring
            have h2 := mul_le_mul h1 (hp1_abs x0) (abs_nonneg _) (by positivity)
            have h3 := mul_le_mul_of_nonneg_left (hd0_edge x0) (by positivity : 0 ≤ 1 / (4 * Real.pi ^ 2))
            linarith only [h2, h3, show (1 / (2 * Real.pi)) * (|d0 (vec2 x0 L)| + |d0 (vec2 x0 0)|) * (1 / (2 * Real.pi)) =
              (1 / (4 * Real.pi ^ 2)) * (|d0 (vec2 x0 L)| + |d0 (vec2 x0 0)|) by ring]
      _ ≤ ∫ x0 : ℝ, (1 / (4 * Real.pi ^ 2)) * (∫ x1 : ℝ, |d01 (vec2 x0 x1)|) :=
          setIntegral_le_integral (hd01_prod.integral_prod_left.const_mul _)
            (Eventually.of_forall fun _ => mul_nonneg (by positivity) (integral_nonneg fun _ => abs_nonneg _))
      _ = (1 / (4 * Real.pi ^ 2)) * ∫ x : Fin 2 → ℝ, |d01 x| := by rw [integral_const_mul, hd01_fub]
  have hd1_edge : ∀ x1 : ℝ, |d1 (vec2 L x1)| + |d1 (vec2 0 x1)| ≤ ∫ x0 : ℝ, |d01 (vec2 x0 x1)| := fun x1 => by
    have hd1_zero_out : ∀ y0 : ℝ, R + 1 ≤ |y0| → d1 (vec2 y0 x1) = 0 := fun y0 hy0 => by
      have hynot : vec2 y0 x1 ∉ symBox R := fun hm => by have : |y0| ≤ R := hm.1; linarith only [hy0, this]
      have hcont : Continuous (fun s : ℝ => vec2 y0 x1 + s • stdBasis2 1) := continuous_const.add (continuous_id.smul continuous_const)
      have hev : (fun s => G (vec2 y0 x1 + s • stdBasis2 1)) =ᶠ[𝓝 (0 : ℝ)] fun _ => (1 : ℝ) := by
        filter_upwards [hcont.continuousAt.preimage_mem_nhds (hopenR.mem_nhds (by simpa using hynot))] with s hs
        exact hG_one_out _ hs
      exact (hd1 (vec2 y0 x1)).unique ((hasDerivAt_const (0 : ℝ) (1 : ℝ)).congr_of_eventuallyEq hev)
    have hhi : |d1 (vec2 L x1)| ≤ ∫ s in Set.Ioc L (R + 2), |d01 (vec2 s x1)| := by
      have h := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := L) (b := R + 2)
        (f := fun s => d1 (vec2 s x1)) (f' := fun s => d01 (vec2 s x1))
        (fun s _ => by
          have hd := hd01_1 (vec2 s x1)
          have hfn : (fun τ => d1 (vec2 s x1 + τ • stdBasis2 0)) = fun τ => d1 (vec2 (s + τ) x1) := by
            funext τ; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rw [hfn] at hd; exact hasDerivAt_iff_tendsto_slope_zero.mpr (by simpa using hasDerivAt_iff_tendsto_slope_zero.mp hd))
        ((hd01_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const)).intervalIntegrable _ _)
      rw [hd1_zero_out (R + 2) (by rw [abs_of_pos (by linarith only [hL, hR])]; linarith only [hL, hR]), zero_sub] at h
      rw [← abs_neg, ← h, intervalIntegral.integral_of_le (by linarith only [hR])]; exact abs_integral_le_integral_abs
    have hlo : |d1 (vec2 0 x1)| ≤ ∫ s in Set.Ioc (-(R + 2)) 0, |d01 (vec2 s x1)| := by
      have h := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := -(R + 2)) (b := 0)
        (f := fun s => d1 (vec2 s x1)) (f' := fun s => d01 (vec2 s x1))
        (fun s _ => by
          have hd := hd01_1 (vec2 s x1)
          have hfn : (fun τ => d1 (vec2 s x1 + τ • stdBasis2 0)) = fun τ => d1 (vec2 (s + τ) x1) := by
            funext τ; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rw [hfn] at hd; exact hasDerivAt_iff_tendsto_slope_zero.mpr (by simpa using hasDerivAt_iff_tendsto_slope_zero.mp hd))
        ((hd01_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const)).intervalIntegrable _ _)
      rw [hd1_zero_out (-(R + 2)) (by rw [abs_neg, abs_of_pos (by linarith only [hL, hR])]; linarith only [hL, hR]), sub_zero] at h
      rw [← h, intervalIntegral.integral_of_le (by linarith only [hL, hR])]; exact abs_integral_le_integral_abs
    have hi_x1 : Integrable (fun s => |d01 (vec2 s x1)|) volume :=
      (hd01_c.abs.comp (hvec_x x1)).integrable_of_hasCompactSupport
        (HasCompactSupport.of_support_subset_isCompact (isCompact_Icc (a := -(R + 2)) (b := R + 2)) fun s hs => by
          by_contra hnot; apply hs; dsimp only [Function.comp_apply]
          rw [hd01_supp (vec2 s x1) (fun hm => hnot (abs_le.mp hm.1)), abs_zero])
    have hdisj : Disjoint (Set.Ioc L (R + 2)) (Set.Ioc (-(R + 2)) 0) := (Set.Ioc_disjoint_Ioc_of_le hL.le).symm
    calc |d1 (vec2 L x1)| + |d1 (vec2 0 x1)|
        ≤ (∫ s in Set.Ioc L (R + 2), |d01 (vec2 s x1)|) + (∫ s in Set.Ioc (-(R + 2)) 0, |d01 (vec2 s x1)|) := add_le_add hhi hlo
      _ = ∫ s in Set.Ioc L (R + 2) ∪ Set.Ioc (-(R + 2)) 0, |d01 (vec2 s x1)| :=
          (setIntegral_union hdisj measurableSet_Ioc hi_x1.integrableOn hi_x1.integrableOn).symm
      _ ≤ ∫ s : ℝ, |d01 (vec2 s x1)| := setIntegral_le_integral hi_x1 (Eventually.of_forall fun _ => abs_nonneg _)
  have ht3 : |∫ x1 in (0 : ℝ)..L, (d1 (vec2 L x1) * p1 L - d1 (vec2 0 x1) * p1 0) * p1 x1| ≤
      (1 / (4 * Real.pi ^ 2)) * ∫ x : Fin 2 → ℝ, |d01 x| := by
    rw [intervalIntegral.integral_of_le hL.le]
    have hp1_c : Continuous p1 := (Real.continuous_sin.comp (continuous_const.mul (continuous_id.add continuous_const))).div_const _
    calc |∫ x1 in Set.Ioc 0 L, (d1 (vec2 L x1) * p1 L - d1 (vec2 0 x1) * p1 0) * p1 x1|
        ≤ ∫ x1 in Set.Ioc 0 L, |(d1 (vec2 L x1) * p1 L - d1 (vec2 0 x1) * p1 0) * p1 x1| := abs_integral_le_integral_abs
      _ ≤ ∫ x1 in Set.Ioc 0 L, (1 / (4 * Real.pi ^ 2)) * (∫ x0 : ℝ, |d01 (vec2 x0 x1)|) := by
          refine setIntegral_mono_on ?_ ((hd01_prod.integral_prod_right.const_mul _).integrableOn) measurableSet_Ioc fun x1 _ => ?_
          · exact ((((hd1_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id)).mul continuous_const).sub
              ((hd1_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id)).mul continuous_const)).mul hp1_c).abs.integrableOn_Ioc
          · rw [abs_mul]
            have h1 : |d1 (vec2 L x1) * p1 L - d1 (vec2 0 x1) * p1 0| ≤
                (1 / (2 * Real.pi)) * (|d1 (vec2 L x1)| + |d1 (vec2 0 x1)|) := by
              calc |d1 (vec2 L x1) * p1 L - d1 (vec2 0 x1) * p1 0|
                  ≤ |d1 (vec2 L x1) * p1 L| + |d1 (vec2 0 x1) * p1 0| := abs_sub _ _
                _ = |d1 (vec2 L x1)| * |p1 L| + |d1 (vec2 0 x1)| * |p1 0| := by rw [abs_mul, abs_mul]
                _ ≤ |d1 (vec2 L x1)| * (1 / (2 * Real.pi)) + |d1 (vec2 0 x1)| * (1 / (2 * Real.pi)) :=
                    add_le_add (mul_le_mul_of_nonneg_left (hp1_abs L) (abs_nonneg _))
                      (mul_le_mul_of_nonneg_left (hp1_abs 0) (abs_nonneg _))
                _ = (1 / (2 * Real.pi)) * (|d1 (vec2 L x1)| + |d1 (vec2 0 x1)|) := by ring
            have h2 := mul_le_mul h1 (hp1_abs x1) (abs_nonneg _) (by positivity)
            have h3 := mul_le_mul_of_nonneg_left (hd1_edge x1) (by positivity : 0 ≤ 1 / (4 * Real.pi ^ 2))
            linarith only [h2, h3, show (1 / (2 * Real.pi)) * (|d1 (vec2 L x1)| + |d1 (vec2 0 x1)|) * (1 / (2 * Real.pi)) =
              (1 / (4 * Real.pi ^ 2)) * (|d1 (vec2 L x1)| + |d1 (vec2 0 x1)|) by ring]
      _ ≤ ∫ x1 : ℝ, (1 / (4 * Real.pi ^ 2)) * (∫ x0 : ℝ, |d01 (vec2 x0 x1)|) :=
          setIntegral_le_integral (hd01_prod.integral_prod_right.const_mul _)
            (Eventually.of_forall fun _ => mul_nonneg (by positivity) (integral_nonneg fun _ => abs_nonneg _))
      _ = (1 / (4 * Real.pi ^ 2)) * ∫ x : Fin 2 → ℝ, |d01 x| := by rw [integral_const_mul, hd01_fub_symm]
  have hcorn_nn : 0 ≤ (Real.sin (Real.pi * δ) ^ 2 / (4 * Real.pi ^ 2)) *
      (G (vec2 L L) + G (vec2 0 L) + G (vec2 L 0) + G (vec2 0 0)) := by
    have h1 := (hG_range (vec2 L L)).1; have h2 := (hG_range (vec2 0 L)).1
    have h3 := (hG_range (vec2 L 0)).1; have h4 := (hG_range (vec2 0 0)).1
    positivity
  rw [hIBP_exact]
  have h3pi : (3 / (4 * Real.pi ^ 2)) * ∫ x : Fin 2 → ℝ, |d01 x| =
      3 * ((1 / (4 * Real.pi ^ 2)) * ∫ x : Fin 2 → ℝ, |d01 x|) := by ring
  linarith only [hcorn_nn, (abs_le.mp ht1).1, (abs_le.mp ht2).2, (abs_le.mp ht3).2, h3pi]

/-! ## Section 4: Normalized Sinc and Exact Rotated Unit-Square Moments -/

/-- Normalized sinc function `sincPi t = sin(π t) / (π t)` with `sincPi 0 = 1`. -/
def sincPi (t : ℝ) : ℝ :=
  if t = 0 then 1 else Real.sin (Real.pi * t) / (Real.pi * t)

theorem sincPi_even (t : ℝ) : sincPi (-t) = sincPi t := by
  unfold sincPi; by_cases ht : t = 0
  · subst ht; simp
  · simp [ht, Real.sin_neg, mul_neg, neg_div_neg_eq]

theorem abs_sincPi_le_one (t : ℝ) : |sincPi t| ≤ 1 := by
  unfold sincPi; split_ifs with ht
  · norm_num
  · rw [abs_div]
    exact (div_le_one (abs_pos.mpr (mul_ne_zero Real.pi_pos.ne' ht))).mpr Real.abs_sin_le_abs

theorem abs_sincPi_le_dist_one {t : ℝ} (ht : 0 < t) : |sincPi t| ≤ |1 - t| / t := by
  unfold sincPi; simp only [ht.ne', ↓reduceIte]; rw [abs_div, abs_of_pos (mul_pos Real.pi_pos ht)]
  have hsin : |Real.sin (Real.pi * t)| = |Real.sin (Real.pi * (1 - t))| := by
    have h1 : Real.pi * (1 - t) = Real.pi - Real.pi * t := by ring
    rw [h1, Real.sin_pi_sub]
  rw [hsin]
  have hle : |Real.sin (Real.pi * (1 - t))| ≤ Real.pi * |1 - t| := by
    calc |Real.sin (Real.pi * (1 - t))| ≤ |Real.pi * (1 - t)| := Real.abs_sin_le_abs
      _ = Real.pi * |1 - t| := by rw [abs_mul, abs_of_pos Real.pi_pos]
  calc |Real.sin (Real.pi * (1 - t))| / (Real.pi * t)
      ≤ (Real.pi * |1 - t|) / (Real.pi * t) := div_le_div_of_nonneg_right hle (by positivity)
    _ = |1 - t| / t := by field_simp [Real.pi_pos.ne']

theorem integral_cos_twoPi_half (α : ℝ) :
    ∫ t in (-(1 / 2 : ℝ))..(1 / 2), Real.cos (2 * Real.pi * α * t) = sincPi α := by
  unfold sincPi; by_cases hα : α = 0
  · subst hα; simp; norm_num
  · simp only [hα, ↓reduceIte]
    have hF : ∀ t ∈ Set.uIcc (-(1 / 2 : ℝ)) (1 / 2),
        HasDerivAt (fun s : ℝ => Real.sin (2 * Real.pi * α * s) / (2 * Real.pi * α))
          (Real.cos (2 * Real.pi * α * t)) t := fun t _ => by
      have hlin : HasDerivAt (fun s : ℝ => 2 * Real.pi * α * s) (2 * Real.pi * α) t :=
        ((hasDerivAt_id' t).const_mul (2 * Real.pi * α)).congr_deriv (by ring)
      exact (hlin.sin.div_const (2 * Real.pi * α)).congr_deriv (by field_simp [Real.pi_pos.ne', hα])
    rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hF
      ((Real.continuous_cos.comp (continuous_const.mul continuous_id)).intervalIntegrable _ _)]
    have h1 : 2 * Real.pi * α * (1 / 2 : ℝ) = Real.pi * α := by ring
    have h2 : 2 * Real.pi * α * -(1 / 2 : ℝ) = -(Real.pi * α) := by ring
    rw [h1, h2, Real.sin_neg]; ring

theorem integral_sin_twoPi_half (α : ℝ) :
    ∫ t in (-(1 / 2 : ℝ))..(1 / 2), Real.sin (2 * Real.pi * α * t) = 0 := by
  by_cases hα : α = 0
  · subst hα; simp
  · have hF : ∀ t ∈ Set.uIcc (-(1 / 2 : ℝ)) (1 / 2),
        HasDerivAt (fun s : ℝ => -Real.cos (2 * Real.pi * α * s) / (2 * Real.pi * α))
          (Real.sin (2 * Real.pi * α * t)) t := fun t _ => by
      have hlin : HasDerivAt (fun s : ℝ => 2 * Real.pi * α * s) (2 * Real.pi * α) t :=
        ((hasDerivAt_id' t).const_mul (2 * Real.pi * α)).congr_deriv (by ring)
      exact ((hlin.cos.neg).div_const (2 * Real.pi * α)).congr_deriv (by field_simp [Real.pi_pos.ne', hα])
    rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hF
      ((Real.continuous_sin.comp (continuous_const.mul continuous_id)).intervalIntegrable _ _)]
    have h1 : 2 * Real.pi * α * (1 / 2 : ℝ) = Real.pi * α := by ring
    have h2 : 2 * Real.pi * α * -(1 / 2 : ℝ) = -(Real.pi * α) := by ring
    rw [h1, h2, Real.cos_neg, sub_self]

theorem integral_cexp_twoPi_half (α : ℝ) :
    ∫ t in (-(1 / 2 : ℝ))..(1 / 2), Complex.exp (2 * Real.pi * α * t * Complex.I) = (sincPi α : ℂ) := by
  have hpt : ∀ t : ℝ, Complex.exp (2 * Real.pi * α * t * Complex.I) =
      (Real.cos (2 * Real.pi * α * t) : ℂ) + (Real.sin (2 * Real.pi * α * t) : ℂ) * Complex.I := fun t => by
    have heq : (2 * Real.pi * α * t * Complex.I : ℂ) = ((2 * Real.pi * α * t : ℝ) : ℂ) * Complex.I := by push_cast; ring
    rw [heq, Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin]
  simp_rw [hpt]
  have hc : IntervalIntegrable (fun t : ℝ => (Real.cos (2 * Real.pi * α * t) : ℂ)) volume (-(1 / 2)) (1 / 2) :=
    (Complex.continuous_ofReal.comp (Real.continuous_cos.comp (continuous_const.mul continuous_id))).intervalIntegrable _ _
  have hs : IntervalIntegrable (fun t : ℝ => (Real.sin (2 * Real.pi * α * t) : ℂ) * Complex.I) volume (-(1 / 2)) (1 / 2) :=
    ((Complex.continuous_ofReal.comp (Real.continuous_sin.comp (continuous_const.mul continuous_id))).mul continuous_const).intervalIntegrable _ _
  rw [intervalIntegral.integral_add hc hs, intervalIntegral.integral_mul_const,
    intervalIntegral.integral_ofReal, intervalIntegral.integral_ofReal,
    integral_cos_twoPi_half α, integral_sin_twoPi_half α]
  simp

/-- Canonical rigid preimage of `q.openRegion` under `rigidEquiv q.center (signedTilt q.angle)`. -/
theorem UnitSquare.preimage_openRegion_signedTilt (q : UnitSquare) :
    rigidEquiv q.center (signedTilt q.angle) ⁻¹' q.openRegion = stdOpenSquare := by
  have hsp := signedTilt_props q.angle
  have hcs := cosTilt_sq_add_sinTilt_sq q.angle
  have hσ2 : signedSin q.angle ^ 2 = sinTilt q.angle ^ 2 := by rw [← sq_abs, abs_signedSin_eq]
  ext t
  rw [Set.mem_preimage, (q.mem_regions_iff_canonLocal _).1]
  unfold UnitSquare.canonLocal stdOpenSquare
  simp only [rigidEquiv_apply, Pi.add_apply, add_sub_cancel_left, vec2_zero, vec2_one, hsp.2.1, hsp.2.2,
    Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Ioo, abs_lt]
  have h0 : cosTilt q.angle * (cosTilt q.angle * t 0 - signedSin q.angle * t 1) +
      signedSin q.angle * (signedSin q.angle * t 0 + cosTilt q.angle * t 1) = t 0 := by
    linear_combination t 0 * (by linarith only [hcs, hσ2] : cosTilt q.angle ^ 2 + signedSin q.angle ^ 2 - 1 = 0)
  have h1 : -signedSin q.angle * (cosTilt q.angle * t 0 - signedSin q.angle * t 1) +
      cosTilt q.angle * (signedSin q.angle * t 0 + cosTilt q.angle * t 1) = t 1 := by
    linear_combination t 1 * (by linarith only [hcs, hσ2] : cosTilt q.angle ^ 2 + signedSin q.angle ^ 2 - 1 = 0)
  rw [h0, h1]
  exact ⟨fun ⟨a, b⟩ i => by fin_cases i; exact a; exact b, fun h => ⟨h 0, h 1⟩⟩

/-- Exact rotated unit-square integral of `exp(2πi (s₁ x₀ + s₂ x₁))`. -/
theorem integral_cexp_openRegion_exact (q : UnitSquare) (s1 s2 : ℝ) :
    ∫ x in q.openRegion, Complex.exp (2 * Real.pi * (s1 * x 0 + s2 * x 1) * Complex.I) =
      Complex.exp (2 * Real.pi * (s1 * q.center 0 + s2 * q.center 1) * Complex.I) *
        ((sincPi (s1 * cosTilt q.angle + s2 * signedSin q.angle) *
          sincPi (-s1 * signedSin q.angle + s2 * cosTilt q.angle) : ℝ) : ℂ) := by
  let e := rigidEquiv q.center (signedTilt q.angle)
  have he_mp := rigidEquiv_measurePreserving q.center (signedTilt q.angle)
  have hsp := signedTilt_props q.angle
  have hchg := he_mp.setIntegral_preimage_emb e.measurableEmbedding
    (fun x => Complex.exp (2 * Real.pi * (s1 * x 0 + s2 * x 1) * Complex.I)) q.openRegion
  rw [q.preimage_openRegion_signedTilt] at hchg; rw [← hchg]
  let α := s1 * cosTilt q.angle + s2 * signedSin q.angle
  let β := -s1 * signedSin q.angle + s2 * cosTilt q.angle
  have hpt : ∀ t : Fin 2 → ℝ,
      Complex.exp (2 * Real.pi * (s1 * (e t) 0 + s2 * (e t) 1) * Complex.I) =
        Complex.exp (2 * Real.pi * (s1 * q.center 0 + s2 * q.center 1) * Complex.I) *
          (Complex.exp (2 * Real.pi * α * t 0 * Complex.I) * Complex.exp (2 * Real.pi * β * t 1 * Complex.I)) := fun t => by
    have he0 : (e t) 0 = q.center 0 + cosTilt q.angle * t 0 - signedSin q.angle * t 1 := by
      simp [e, rigidEquiv_apply, hsp.2.1, hsp.2.2]; ring
    have he1 : (e t) 1 = q.center 1 + signedSin q.angle * t 0 + cosTilt q.angle * t 1 := by
      simp [e, rigidEquiv_apply, hsp.2.1, hsp.2.2]; ring
    rw [← Complex.exp_add, ← Complex.exp_add]
    congr 1; rw [he0, he1]; dsimp only [α, β]; push_cast; ring
  dsimp only [e] at hpt
  simp_rw [hpt, integral_const_mul]
  congr 1
  have hpre2 : fin2EquivProd ⁻¹' (Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)) = stdOpenSquare := by
    ext t; simp only [Set.mem_preimage, Set.mem_prod, stdOpenSquare, Set.mem_pi, Set.mem_univ, forall_true_left,
      fin2EquivProd, MeasurableEquiv.finTwoArrow]
    exact ⟨fun ⟨h0, h1⟩ i => by fin_cases i; exact h0; exact h1, fun h => ⟨h 0, h 1⟩⟩
  rw [← hpre2]
  have hchg2 := fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
    (fun p : ℝ × ℝ => Complex.exp (2 * Real.pi * α * p.1 * Complex.I) * Complex.exp (2 * Real.pi * β * p.2 * Complex.I))
    (Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Set.Ioo (-(1 / 2 : ℝ)) (1 / 2))
  have hcongr2 : ∫ a in fin2EquivProd ⁻¹' (Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)),
      Complex.exp (2 * Real.pi * α * a 0 * Complex.I) * Complex.exp (2 * Real.pi * β * a 1 * Complex.I) =
      ∫ a in fin2EquivProd ⁻¹' (Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)),
        Complex.exp (2 * Real.pi * α * (fin2EquivProd a).1 * Complex.I) *
          Complex.exp (2 * Real.pi * β * (fin2EquivProd a).2 * Complex.I) := rfl
  rw [hcongr2, hchg2,
    Measure.volume_eq_prod,
    setIntegral_prod_mul (f := fun u : ℝ => Complex.exp (2 * Real.pi * α * u * Complex.I))
      (g := fun v : ℝ => Complex.exp (2 * Real.pi * β * v * Complex.I)),
    Measure.restrict_congr_set Ioo_ae_eq_Ioc,
    ← intervalIntegral.integral_of_le (by norm_num : (-(1 / 2 : ℝ)) ≤ 1 / 2),
    ← intervalIntegral.integral_of_le (by norm_num : (-(1 / 2 : ℝ)) ≤ 1 / 2),
    integral_cexp_twoPi_half α, integral_cexp_twoPi_half β, Complex.ofReal_mul]

/-- Diagonal mode factor `mDiag α = sincPi(cosTilt α + sinTilt α) * sincPi(cosTilt α - sinTilt α)`. -/
def mDiag (α : ℝ) : ℝ :=
  sincPi (cosTilt α + sinTilt α) * sincPi (cosTilt α - sinTilt α)

theorem mDiag_eq_signed (α : ℝ) :
    sincPi (cosTilt α + signedSin α) * sincPi (-signedSin α + cosTilt α) = mDiag α := by
  unfold mDiag
  rcases le_total 0 (signedSin α) with h | h
  · have heq : signedSin α = sinTilt α := by rw [← abs_signedSin_eq α, abs_of_nonneg h]
    rw [heq]; ring_nf
  · have heq : signedSin α = -sinTilt α := by rw [← abs_signedSin_eq α, abs_of_nonpos h]; ring
    rw [heq]; ring_nf

/-- Sharp bounds on `mDiag α`: quadratic upper bound globally and negative main signal for small tilt. -/
theorem mDiag_bounds (α : ℝ) :
    |mDiag α| ≤ 6 * (unsignedTilt α) ^ 2 ∧
    (unsignedTilt α ≤ 1 / 100 → mDiag α ≤ -(1 / 2 : ℝ) * (unsignedTilt α) ^ 2) := by
  have hb := sinTilt_bounds α
  have hθ := unsignedTilt_bounds α
  set c := cosTilt α
  set s := sinTilt α
  set θ := unsignedTilt α
  have hcs_sq : c ^ 2 + s ^ 2 = 1 := cosTilt_sq_add_sinTilt_sq α
  have hc_ge : (7 / 10 : ℝ) ≤ c := by
    have hrt : Real.sqrt 2 ≤ 10 / 7 := by
      calc Real.sqrt 2 ≤ Real.sqrt ((10 / 7 : ℝ) ^ 2) := Real.sqrt_le_sqrt (by norm_num)
        _ = 10 / 7 := Real.sqrt_sq (by norm_num)
    have h1 : (7 / 10 : ℝ) ≤ 1 / Real.sqrt 2 := by rw [le_div_iff₀ (Real.sqrt_pos.mpr (by norm_num))]; linarith only [hrt]
    linarith only [h1, hb.2.2.1]
  have h1mc : 0 ≤ 1 - c ∧ 1 - c ≤ s ^ 2 := by
    refine ⟨by linarith only [hb.2.2.2], ?_⟩
    have : (1 - c) * (1 + c) = s ^ 2 := by nlinarith only [hcs_sq]
    nlinarith only [this, hc_ge]
  have hα_ge1 : 1 ≤ c + s := by
    have : (c + s) ^ 2 = 1 + 2 * c * s := by nlinarith only [hcs_sq]
    have : 0 ≤ c * s := mul_nonneg (by linarith only [hc_ge]) hb.1
    nlinarith only [this, ‹(c + s) ^ 2 = 1 + 2 * c * s›, hc_ge, hb.1]
  have hsinc_α : |sincPi (c + s)| ≤ s := by
    have h1 := abs_sincPi_le_dist_one (by linarith only [hα_ge1] : 0 < c + s)
    have h2 : |1 - (c + s)| = c + s - 1 := by rw [abs_of_nonpos (by linarith only [hα_ge1])]; ring
    rw [h2] at h1
    have h3 : (c + s - 1) / (c + s) ≤ c + s - 1 := div_le_self (by linarith only [hα_ge1]) hα_ge1
    linarith only [h1, h3, hb.2.2.2]
  have hsinc_β : |sincPi (c - s)| ≤ 6 * s := by
    by_cases hs : s ≤ 1 / 2
    · have hc_ge2 : (4 / 5 : ℝ) ≤ c := by nlinarith only [hcs_sq, hs, hc_ge, hb.1]
      have hβ_ge : (3 / 10 : ℝ) ≤ c - s := by linarith only [hc_ge2, hs]
      have h1 := abs_sincPi_le_dist_one (by linarith only [hβ_ge] : 0 < c - s)
      have h2 : |1 - (c - s)| = 1 - c + s := by rw [abs_of_nonneg (by linarith only [hb.2.2.2, hb.1])]; ring
      rw [h2] at h1
      have h3 : 1 - c + s ≤ (3 / 2 : ℝ) * s := by nlinarith only [h1mc.2, hs, hb.1]
      calc |sincPi (c - s)| ≤ (1 - c + s) / (c - s) := h1
        _ ≤ ((3 / 2 : ℝ) * s) / (3 / 10 : ℝ) := div_le_div₀ (mul_nonneg (by norm_num) hb.1) h3 (by norm_num) hβ_ge
        _ = 5 * s := by ring
        _ ≤ 6 * s := by linarith only [hb.1]
    · push Not at hs
      calc |sincPi (c - s)| ≤ 1 := abs_sincPi_le_one _
        _ ≤ 6 * s := by linarith only [hs]
  constructor
  · unfold mDiag; rw [abs_mul]
    have h1 := mul_le_mul hsinc_α hsinc_β (abs_nonneg _) hb.1
    have hs2 : s ^ 2 ≤ θ ^ 2 := pow_le_pow_left₀ hb.1 hθ.2.2.2.2.1 2
    linarith only [h1, hs2]
  · intro hθ_small
    by_cases hs0 : s = 0
    · have hθ0 : θ = 0 := by dsimp only [θ, unsignedTilt]; rw [show sinTilt α = 0 from hs0, Real.arcsin_zero]
      rw [hθ0, zero_pow (by norm_num), mul_zero]
      unfold mDiag
      have hc1 : cosTilt α = 1 := by nlinarith only [hcs_sq, hc_ge, hs0]
      rw [hc1, show sinTilt α = 0 from hs0]; norm_num [sincPi, Real.sin_pi]
    · have hs_pos : 0 < s := lt_of_le_of_ne hb.1 (Ne.symm hs0)
      have hs_small : s ≤ 1 / 100 := le_trans hθ.2.2.2.2.1 hθ_small
      have h1mc_le : 1 - c ≤ (1 / 100 : ℝ) * s := by nlinarith only [h1mc.2, hs_small, hb.1]
      have hα_gt : 1 < c + s := by linarith only [h1mc_le, hs_pos]
      have hβ_ge : 1 / 2 ≤ c - s := by linarith only [hc_ge, hs_small]
      set u := c + s - 1
      set v := 1 - (c - s)
      have hu_lo : (99 / 100 : ℝ) * s ≤ u := by dsimp only [u]; linarith only [h1mc_le]
      have hu_hi : u ≤ s := by dsimp only [u]; linarith only [hb.2.2.2]
      have hv_lo : s ≤ v := by dsimp only [v]; linarith only [hb.2.2.2]
      have hv_hi : v ≤ (101 / 100 : ℝ) * s := by dsimp only [v]; linarith only [h1mc_le]
      have hpi : 3 < Real.pi ∧ Real.pi < 3.15 := ⟨Real.pi_gt_three, lt_trans Real.pi_lt_d4 (by norm_num)⟩
      have hsin_lb : ∀ t : ℝ, 0 ≤ t → t ≤ 1 / 10 → (9 / 10 : ℝ) * t ≤ Real.sin t := fun t ht0 ht1 => by
        rcases eq_or_lt_of_le ht0 with rfl | htpos
        · simp
        · have := Real.sin_gt_sub_cube htpos; nlinarith only [this, htpos, ht1, sq_nonneg t]
      have hu_nn : 0 ≤ u := by linarith only [hu_lo, hs_pos]
      have hv_nn : 0 ≤ v := by linarith only [hv_lo, hs_pos]
      have hsin_u : (9 / 10 : ℝ) * (Real.pi * u) ≤ Real.sin (Real.pi * u) :=
        hsin_lb (Real.pi * u) (mul_nonneg Real.pi_pos.le hu_nn) (by nlinarith only [hpi.2, hu_hi, hs_small, hb.1, Real.pi_pos])
      have hsin_v : (9 / 10 : ℝ) * (Real.pi * v) ≤ Real.sin (Real.pi * v) :=
        hsin_lb (Real.pi * v) (mul_nonneg Real.pi_pos.le hv_nn) (by nlinarith only [hpi.2, hv_hi, hs_small, hb.1, Real.pi_pos])
      have hsinc_u_eq : sincPi (c + s) = -Real.sin (Real.pi * u) / (Real.pi * (c + s)) := by
        unfold sincPi; simp only [show c + s ≠ 0 by linarith only [hα_gt], ↓reduceIte]
        have harg : Real.pi * (c + s) = Real.pi * u + Real.pi := by dsimp only [u]; ring
        rw [harg, Real.sin_add_pi, neg_div]
      have hsinc_v_eq : sincPi (c - s) = Real.sin (Real.pi * v) / (Real.pi * (c - s)) := by
        unfold sincPi; simp only [show c - s ≠ 0 by linarith only [hβ_ge], ↓reduceIte]
        have harg : Real.pi * (c - s) = Real.pi - Real.pi * v := by dsimp only [v]; ring
        rw [harg, Real.sin_pi_sub]
      have hα_hi : c + s ≤ 11 / 10 := by linarith only [hb.2.2.2, hs_small]
      have hβ_hi : c - s ≤ 1 := by linarith only [hb.2.2.2, hb.1]
      have hval_u : (8 / 10 : ℝ) * s ≤ Real.sin (Real.pi * u) / (Real.pi * (c + s)) := by
        rw [le_div_iff₀ (mul_pos Real.pi_pos (by linarith only [hα_gt]))]
        have h0 : (8 / 10 : ℝ) * s * (c + s) ≤ (9 / 10 : ℝ) * u := by nlinarith only [hα_hi, hu_lo, hs_pos]
        have h1 : (8 / 10 : ℝ) * s * (Real.pi * (c + s)) ≤ (9 / 10 : ℝ) * (Real.pi * u) := by
          have := mul_le_mul_of_nonneg_left h0 Real.pi_pos.le; linarith only [this]
        linarith only [h1, hsin_u]
      have hval_v : (9 / 10 : ℝ) * s ≤ Real.sin (Real.pi * v) / (Real.pi * (c - s)) := by
        rw [le_div_iff₀ (mul_pos Real.pi_pos (by linarith only [hβ_ge]))]
        have h0 : (9 / 10 : ℝ) * s * (c - s) ≤ (9 / 10 : ℝ) * v := by nlinarith only [hβ_hi, hv_lo, hs_pos]
        have h1 : (9 / 10 : ℝ) * s * (Real.pi * (c - s)) ≤ (9 / 10 : ℝ) * (Real.pi * v) := by
          have := mul_le_mul_of_nonneg_left h0 Real.pi_pos.le; linarith only [this]
        linarith only [h1, hsin_v]
      have hprod : (72 / 100 : ℝ) * s ^ 2 ≤
          (Real.sin (Real.pi * u) / (Real.pi * (c + s))) * (Real.sin (Real.pi * v) / (Real.pi * (c - s))) := by
        have hnn_v : 0 ≤ Real.sin (Real.pi * v) / (Real.pi * (c - s)) := le_trans (by positivity) hval_v
        have := mul_le_mul hval_u hval_v (by positivity) (le_trans (by positivity) hval_u)
        linarith only [this, show ((8 / 10 : ℝ) * s) * ((9 / 10 : ℝ) * s) = (72 / 100 : ℝ) * s ^ 2 by ring]
      have hs_ge_θ : (9 / 10 : ℝ) * θ ≤ s := by
        rw [← hθ.2.2.1]; exact hsin_lb θ hθ.1 (by linarith only [hθ_small])
      have hs2_ge : (81 / 100 : ℝ) * θ ^ 2 ≤ s ^ 2 := by
        have := pow_le_pow_left₀ (mul_nonneg (by norm_num) hθ.1) hs_ge_θ 2
        linarith only [this, show ((9 / 10 : ℝ) * θ) ^ 2 = (81 / 100 : ℝ) * θ ^ 2 by ring]
      unfold mDiag; rw [hsinc_u_eq, hsinc_v_eq, neg_div, neg_mul]
      nlinarith only [hprod, hs2_ge, sq_nonneg θ]

/-- Exact unit-square integral of `H12_kernel`. -/
theorem integral_H12_openRegion_exact (δ : ℝ) (q : UnitSquare) :
    ∫ x in q.openRegion, H12_kernel δ x =
      (1 / 2 : ℝ) * (Real.cos (2 * Real.pi * (q.center 0 - q.center 1)) +
        Real.cos (2 * Real.pi * (q.center 0 + q.center 1 + δ))) * mDiag q.angle := by
  have hpt : ∀ x : Fin 2 → ℝ, H12_kernel δ x =
      (1 / 2 : ℝ) * (Complex.re (Complex.exp (2 * Real.pi * (1 * x 0 + (-1) * x 1) * Complex.I)) +
        Complex.re (Complex.exp (2 * Real.pi * δ * Complex.I) *
          Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I))) := fun x => by
    unfold H12_kernel
    rw [← Complex.exp_add]
    have h1 : Complex.re (Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)) =
        Real.cos (2 * Real.pi * (x 0 - x 1)) := by
      have heq : (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I : ℂ) =
          ((2 * Real.pi * (x 0 - x 1) : ℝ) : ℂ) * Complex.I := by push_cast; ring
      rw [heq, Complex.exp_ofReal_mul_I_re]
    have h2 : Complex.re (Complex.exp (2 * Real.pi * δ * Complex.I + 2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)) =
        Real.cos (2 * Real.pi * (x 0 + x 1 + δ)) := by
      have heq : (2 * Real.pi * δ * Complex.I + 2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I : ℂ) =
          ((2 * Real.pi * (x 0 + x 1 + δ) : ℝ) : ℂ) * Complex.I := by push_cast; ring
      rw [heq, Complex.exp_ofReal_mul_I_re]
    rw [h1, h2]
    have hc1 := Real.cos_add (2 * Real.pi * (x 0 + δ / 2)) (2 * Real.pi * (x 1 + δ / 2))
    have hc2 := Real.cos_sub (2 * Real.pi * (x 0 + δ / 2)) (2 * Real.pi * (x 1 + δ / 2))
    have ha1 : 2 * Real.pi * (x 0 + δ / 2) - 2 * Real.pi * (x 1 + δ / 2) = 2 * Real.pi * (x 0 - x 1) := by ring
    have ha2 : 2 * Real.pi * (x 0 + δ / 2) + 2 * Real.pi * (x 1 + δ / 2) = 2 * Real.pi * (x 0 + x 1 + δ) := by ring
    rw [ha2] at hc1; rw [ha1] at hc2; linarith only [hc1, hc2]
  have hi_ex : ∀ s1 s2 : ℝ, IntegrableOn (fun x : Fin 2 → ℝ =>
      Complex.exp (2 * Real.pi * (s1 * x 0 + s2 * x 1) * Complex.I)) q.openRegion volume := fun s1 s2 => by
    refine IntegrableOn.of_bound (by rw [q.volume_openRegion]; exact ENNReal.one_lt_top) ?_ 1 (Eventually.of_forall fun x => ?_)
    · exact (Complex.continuous_exp.comp (((continuous_const.mul ((continuous_const.mul (Complex.continuous_ofReal.comp (continuous_apply (0 : Fin 2)))).add
        (continuous_const.mul (Complex.continuous_ofReal.comp (continuous_apply (1 : Fin 2)))))).mul continuous_const))).aestronglyMeasurable
    · have heq : (2 * Real.pi * (s1 * x 0 + s2 * x 1) * Complex.I : ℂ) =
          ((2 * Real.pi * (s1 * x 0 + s2 * x 1) : ℝ) : ℂ) * Complex.I := by push_cast; ring
      rw [heq, Complex.norm_exp_ofReal_mul_I]
  have hi_m1 : IntegrableOn (fun x : Fin 2 → ℝ =>
      Complex.exp (2 * Real.pi * (1 * x 0 + (-1) * x 1) * Complex.I)) q.openRegion volume := by
    simpa only [Complex.ofReal_one, Complex.ofReal_neg] using hi_ex 1 (-1)
  have hi_p1 : IntegrableOn (fun x : Fin 2 → ℝ =>
      Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)) q.openRegion volume := by
    simpa only [Complex.ofReal_one] using hi_ex 1 1
  have hre_add : ∫ x in q.openRegion,
      ((Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)).re +
       (Complex.exp (2 * Real.pi * δ * Complex.I) * Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)).re) =
      (∫ x in q.openRegion, (Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)).re) +
      (∫ x in q.openRegion, (Complex.exp (2 * Real.pi * δ * Complex.I) * Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)).re) :=
    integral_add (Complex.reCLM.integrable_comp hi_m1) (Complex.reCLM.integrable_comp (hi_p1.const_mul _))
  rw [setIntegral_congr_fun q.openRegion_measurableSet fun x _ => hpt x, integral_const_mul, hre_add,
    show (∫ x in q.openRegion, (Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)).re) =
        (∫ x in q.openRegion, Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)).re from
      Complex.reCLM.integral_comp_comm hi_m1,
    show (∫ x in q.openRegion, (Complex.exp (2 * Real.pi * δ * Complex.I) *
        Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)).re) =
        (Complex.exp (2 * Real.pi * δ * Complex.I) *
          ∫ x in q.openRegion, Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)).re from by
      rw [← integral_const_mul]; exact Complex.reCLM.integral_comp_comm (hi_p1.const_mul _),
    show ∫ x in q.openRegion, Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I) =
        ∫ x in q.openRegion, Complex.exp (2 * Real.pi * ((1 : ℝ) * x 0 + ((-1 : ℝ) : ℂ) * x 1) * Complex.I) by simp,
    show ∫ x in q.openRegion, Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I) =
        ∫ x in q.openRegion, Complex.exp (2 * Real.pi * ((1 : ℝ) * x 0 + ((1 : ℝ) : ℂ) * x 1) * Complex.I) by simp,
    integral_cexp_openRegion_exact q 1 (-1), integral_cexp_openRegion_exact q 1 1]
  have hm1 : sincPi (1 * cosTilt q.angle + -1 * signedSin q.angle) *
      sincPi (-1 * signedSin q.angle + -1 * cosTilt q.angle) = mDiag q.angle := by
    have h1 : -1 * signedSin q.angle + -1 * cosTilt q.angle = -(cosTilt q.angle + signedSin q.angle) := by ring
    have h2 : 1 * cosTilt q.angle + -1 * signedSin q.angle = -signedSin q.angle + cosTilt q.angle := by ring
    rw [h1, h2, sincPi_even, mul_comm]; exact mDiag_eq_signed q.angle
  have hm2 : sincPi (1 * cosTilt q.angle + 1 * signedSin q.angle) *
      sincPi (-1 * signedSin q.angle + 1 * cosTilt q.angle) = mDiag q.angle := by
    simpa only [one_mul, neg_mul] using mDiag_eq_signed q.angle
  rw [hm1, hm2, ← mul_assoc, ← Complex.exp_add]
  have hre1 : (Complex.exp (2 * Real.pi * (((1 : ℝ) : ℂ) * q.center 0 + ((-1 : ℝ) : ℂ) * q.center 1) * Complex.I) * (mDiag q.angle : ℂ)).re =
      Real.cos (2 * Real.pi * (q.center 0 - q.center 1)) * mDiag q.angle := by
    have heq : (2 * Real.pi * (((1 : ℝ) : ℂ) * q.center 0 + ((-1 : ℝ) : ℂ) * q.center 1) * Complex.I : ℂ) =
        ((2 * Real.pi * (q.center 0 - q.center 1) : ℝ) : ℂ) * Complex.I := by push_cast; ring
    rw [heq, mul_comm, Complex.re_ofReal_mul, Complex.exp_ofReal_mul_I_re, mul_comm]
  have hre2 : (Complex.exp (2 * Real.pi * δ * Complex.I + 2 * Real.pi * (((1 : ℝ) : ℂ) * q.center 0 + ((1 : ℝ) : ℂ) * q.center 1) * Complex.I) *
      (mDiag q.angle : ℂ)).re = Real.cos (2 * Real.pi * (q.center 0 + q.center 1 + δ)) * mDiag q.angle := by
    have heq : (2 * Real.pi * δ * Complex.I + 2 * Real.pi * (((1 : ℝ) : ℂ) * q.center 0 + ((1 : ℝ) : ℂ) * q.center 1) * Complex.I : ℂ) =
        ((2 * Real.pi * (q.center 0 + q.center 1 + δ) : ℝ) : ℂ) * Complex.I := by push_cast; ring
    rw [heq, mul_comm, Complex.re_ofReal_mul, Complex.exp_ofReal_mul_I_re, mul_comm]
  rw [hre1, hre2]; ring

/-- Quadratic upper bound on `|∫_q H12_kernel δ|`. -/
theorem H12_square_abs_le (δ : ℝ) (q : UnitSquare) :
    |∫ x in q.openRegion, H12_kernel δ x| ≤ 6 * (unsignedTilt q.angle) ^ 2 := by
  rw [integral_H12_openRegion_exact δ q, abs_mul, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
  have hcos : |Real.cos (2 * Real.pi * (q.center 0 - q.center 1)) +
      Real.cos (2 * Real.pi * (q.center 0 + q.center 1 + δ))| ≤ 2 := by
    calc |Real.cos _ + Real.cos _| ≤ |Real.cos _| + |Real.cos _| := abs_add_le _ _
      _ ≤ 1 + 1 := add_le_add (Real.abs_cos_le_one _) (Real.abs_cos_le_one _)
      _ = 2 := by norm_num
  have hm := (mDiag_bounds q.angle).1
  nlinarith only [hcos, hm, abs_nonneg (mDiag q.angle)]

/-- Near-lattice positivity of `-∫_q H12_kernel δ` for `δ ∈ (0, 35/100]` and `unsignedTilt q.angle ≤ 1/100`. -/
theorem H12_square_pos {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 35 / 100) (q : UnitSquare)
    (hθ : unsignedTilt q.angle ≤ 1 / 100)
    (hc0 : ∃ m0 : ℤ, |q.center 0 - ((m0 : ℝ) + 1 / 2)| ≤ 3 / 100)
    (hc1 : ∃ m1 : ℤ, |q.center 1 - ((m1 : ℝ) + 1 / 2)| ≤ 3 / 100) :
    (23 / 1000 : ℝ) * (unsignedTilt q.angle) ^ 2 ≤ -(∫ x in q.openRegion, H12_kernel δ x) := by
  rw [integral_H12_openRegion_exact δ q]
  have htrig : (1 / 2 : ℝ) * (Real.cos (2 * Real.pi * (q.center 0 - q.center 1)) +
      Real.cos (2 * Real.pi * (q.center 0 + q.center 1 + δ))) =
      Real.cos (2 * Real.pi * (q.center 0 + δ / 2)) * Real.cos (2 * Real.pi * (q.center 1 + δ / 2)) := by
    have hc1 := Real.cos_add (2 * Real.pi * (q.center 0 + δ / 2)) (2 * Real.pi * (q.center 1 + δ / 2))
    have hc2 := Real.cos_sub (2 * Real.pi * (q.center 0 + δ / 2)) (2 * Real.pi * (q.center 1 + δ / 2))
    have h1 : 2 * Real.pi * (q.center 0 + δ / 2) - 2 * Real.pi * (q.center 1 + δ / 2) =
        2 * Real.pi * (q.center 0 - q.center 1) := by ring
    have h2 : 2 * Real.pi * (q.center 0 + δ / 2) + 2 * Real.pi * (q.center 1 + δ / 2) =
        2 * Real.pi * (q.center 0 + q.center 1 + δ) := by ring
    rw [h2] at hc1; rw [h1] at hc2; linarith only [hc1, hc2]
  rw [htrig]
  have hcos_neg : ∀ (c : ℝ), (∃ m : ℤ, |c - ((m : ℝ) + 1 / 2)| ≤ 3 / 100) →
      Real.cos (2 * Real.pi * (c + δ / 2)) ≤ -(22 / 100 : ℝ) := by
    rintro c ⟨m, hm⟩
    let t := c - ((m : ℝ) + 1 / 2) + δ / 2
    have ht_abs : |t| ≤ 21 / 100 := by
      have h1 := abs_add_le (c - ((m : ℝ) + 1 / 2)) (δ / 2)
      rw [abs_of_pos (by linarith only [hδ0] : 0 < δ / 2)] at h1; dsimp only [t]; linarith only [h1, hm, hδ1]
    have harg : 2 * Real.pi * (c + δ / 2) = 2 * Real.pi * t + Real.pi + m * (2 * Real.pi) := by
      dsimp only [t]; ring
    rw [harg, Real.cos_add_int_mul_two_pi, Real.cos_add_pi]
    have hpi_lo : 3.1415 < Real.pi := Real.pi_gt_d4
    have hpi_hi : Real.pi < 3.1416 := Real.pi_lt_d4
    set x := |2 * Real.pi * t|
    have hx_le : x ≤ 132 / 100 := by
      dsimp only [x]; rw [abs_mul, abs_of_pos (by positivity : 0 < 2 * Real.pi)]; nlinarith only [hpi_hi, ht_abs, abs_nonneg t]
    have hcos_eq : Real.cos (2 * Real.pi * t) = Real.sin (Real.pi / 2 - x) := by
      rw [Real.sin_pi_div_two_sub]; dsimp only [x]
      rcases le_total 0 (2 * Real.pi * t) with h | h
      · rw [abs_of_nonneg h]
      · rw [abs_of_nonpos h, Real.cos_neg]
    set y := Real.pi / 2 - x
    have hy_lo : (25 / 100 : ℝ) ≤ y := by dsimp only [y]; linarith only [hpi_lo, hx_le]
    have hsin_y : (22 / 100 : ℝ) ≤ Real.sin y := by
      by_cases hy1 : y ≤ 1
      · have hgt := Real.sin_gt_sub_cube (by linarith only [hy_lo] : 0 < y)
        nlinarith only [hgt, hy_lo, hy1, sq_nonneg y]
      · push Not at hy1
        have h1 : Real.sin 1 ≤ Real.sin y := Real.sin_le_sin_of_le_of_le_pi_div_two
          (by linarith only [hpi_lo]) (by dsimp only [y]; have : 0 ≤ x := abs_nonneg _; linarith only [this]) hy1.le
        have h2 := Real.sin_gt_sub_cube zero_lt_one
        linarith only [h1, h2]
    rw [hcos_eq]; linarith only [hsin_y]
  have h0 := hcos_neg (q.center 0) hc0
  have h1 := hcos_neg (q.center 1) hc1
  have hprod : (484 / 10000 : ℝ) ≤
      Real.cos (2 * Real.pi * (q.center 0 + δ / 2)) * Real.cos (2 * Real.pi * (q.center 1 + δ / 2)) := by
    nlinarith only [h0, h1]
  have hm := (mDiag_bounds q.angle).2 hθ
  have hm_neg : (1 / 2 : ℝ) * (unsignedTilt q.angle) ^ 2 ≤ -mDiag q.angle := by linarith only [hm]
  have hmul : (484 / 10000 : ℝ) * ((1 / 2 : ℝ) * (unsignedTilt q.angle) ^ 2) ≤
      (Real.cos (2 * Real.pi * (q.center 0 + δ / 2)) * Real.cos (2 * Real.pi * (q.center 1 + δ / 2))) * (-mDiag q.angle) :=
    mul_le_mul hprod hm_neg (by positivity) (by linarith only [hprod])
  nlinarith only [hmul, sq_nonneg (unsignedTilt q.angle)]

/-- Linear moment bound for complex exponential modes on a rotated unit square. -/
theorem openRegion_lin_moment_cexp_le (q : UnitSquare) (s1 s2 : ℝ) (hs1 : |s1| = 1) (hs2 : |s2| = 1) (a : Fin 2) :
    ‖∫ x in q.openRegion, ((x a - q.center a : ℝ) : ℂ) *
      Complex.exp (2 * Real.pi * (s1 * x 0 + s2 * x 1) * Complex.I)‖ ≤
      (7 / 4 : ℝ) * sinTilt q.angle := by
  let e := rigidEquiv q.center (signedTilt q.angle)
  have he_mp := rigidEquiv_measurePreserving q.center (signedTilt q.angle)
  have hsp := signedTilt_props q.angle
  have hchg := he_mp.setIntegral_preimage_emb e.measurableEmbedding
    (fun x => ((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (s1 * x 0 + s2 * x 1) * Complex.I)) q.openRegion
  rw [q.preimage_openRegion_signedTilt] at hchg; rw [← hchg]
  let α := s1 * cosTilt q.angle + s2 * signedSin q.angle
  let β := -s1 * signedSin q.angle + s2 * cosTilt q.angle
  let w0 : ℝ := if a = 0 then cosTilt q.angle else signedSin q.angle
  let w1 : ℝ := if a = 0 then -signedSin q.angle else cosTilt q.angle
  have hxa : ∀ t : Fin 2 → ℝ, (e t) a - q.center a = w0 * t 0 + w1 * t 1 := fun t => by
    fin_cases a
    · simp [e, w0, w1, rigidEquiv_apply, hsp.2.1, hsp.2.2]; ring
    · simp [e, w0, w1, rigidEquiv_apply, hsp.2.1, hsp.2.2]
  have hpt : ∀ t : Fin 2 → ℝ,
      (((e t) a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (s1 * (e t) 0 + s2 * (e t) 1) * Complex.I) =
      Complex.exp (2 * Real.pi * (s1 * q.center 0 + s2 * q.center 1) * Complex.I) *
        (((w0 : ℂ) * ((t 0 : ℂ) * Complex.exp (2 * Real.pi * α * t 0 * Complex.I) * Complex.exp (2 * Real.pi * β * t 1 * Complex.I))) +
         ((w1 : ℂ) * (Complex.exp (2 * Real.pi * α * t 0 * Complex.I) * ((t 1 : ℂ) * Complex.exp (2 * Real.pi * β * t 1 * Complex.I))))) := fun t => by
    have he0 : (e t) 0 = q.center 0 + cosTilt q.angle * t 0 - signedSin q.angle * t 1 := by
      simp [e, rigidEquiv_apply, hsp.2.1, hsp.2.2]; ring
    have he1 : (e t) 1 = q.center 1 + signedSin q.angle * t 0 + cosTilt q.angle * t 1 := by
      simp [e, rigidEquiv_apply, hsp.2.1, hsp.2.2]; ring
    rw [hxa t]
    have hexp : Complex.exp (2 * Real.pi * (s1 * (e t) 0 + s2 * (e t) 1) * Complex.I) =
        Complex.exp (2 * Real.pi * (s1 * q.center 0 + s2 * q.center 1) * Complex.I) *
          (Complex.exp (2 * Real.pi * α * t 0 * Complex.I) * Complex.exp (2 * Real.pi * β * t 1 * Complex.I)) := by
      rw [← Complex.exp_add, ← Complex.exp_add]; congr 1; rw [he0, he1]; dsimp only [α, β]; push_cast; ring
    rw [hexp]; push_cast; ring
  dsimp only [e] at hpt
  simp_rw [hpt, integral_const_mul, norm_mul]
  have hunit_norm : ‖Complex.exp (2 * Real.pi * (s1 * q.center 0 + s2 * q.center 1) * Complex.I)‖ = 1 := by
    have heq : (2 * Real.pi * (s1 * q.center 0 + s2 * q.center 1) * Complex.I : ℂ) =
        ((2 * Real.pi * (s1 * q.center 0 + s2 * q.center 1) : ℝ) : ℂ) * Complex.I := by push_cast; ring
    rw [heq, Complex.norm_exp_ofReal_mul_I]
  rw [hunit_norm, one_mul]
  have hpre2 : fin2EquivProd ⁻¹' (Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)) = stdOpenSquare := by
    ext t; simp only [Set.mem_preimage, Set.mem_prod, stdOpenSquare, Set.mem_pi, Set.mem_univ, forall_true_left,
      fin2EquivProd, MeasurableEquiv.finTwoArrow]
    exact ⟨fun ⟨h0, h1⟩ i => by fin_cases i; exact h0; exact h1, fun h => ⟨h 0, h 1⟩⟩
  have hI1d_bd : ∀ γ : ℝ, ‖∫ t in (-(1 / 2 : ℝ))..(1 / 2), (t : ℂ) * Complex.exp (2 * Real.pi * γ * t * Complex.I)‖ ≤ 1 / 4 := fun γ => by
    rw [intervalIntegral.integral_of_le (by norm_num : (-(1 / 2 : ℝ)) ≤ 1 / 2)]
    calc ‖∫ t in Set.Ioc (-(1 / 2 : ℝ)) (1 / 2), (t : ℂ) * Complex.exp (2 * Real.pi * γ * t * Complex.I)‖
        ≤ ∫ t in Set.Ioc (-(1 / 2 : ℝ)) (1 / 2), ‖(t : ℂ) * Complex.exp (2 * Real.pi * γ * t * Complex.I)‖ :=
          norm_integral_le_integral_norm _
      _ = ∫ t in Set.Ioc (-(1 / 2 : ℝ)) (1 / 2), |t| := by
          refine setIntegral_congr_fun measurableSet_Ioc fun t _ => ?_
          rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
          have heq : (2 * Real.pi * γ * t * Complex.I : ℂ) = ((2 * Real.pi * γ * t : ℝ) : ℂ) * Complex.I := by push_cast; ring
          rw [heq, Complex.norm_exp_ofReal_mul_I, mul_one]
      _ = 1 / 4 := by
          rw [← intervalIntegral.integral_of_le (by norm_num : (-(1 / 2 : ℝ)) ≤ 1 / 2),
            ← intervalIntegral.integral_add_adjacent_intervals
              (continuous_abs.intervalIntegrable (-(1 / 2)) 0) (continuous_abs.intervalIntegrable 0 (1 / 2))]
          have hL : ∫ t in (-(1 / 2 : ℝ))..0, |t| = ∫ t in (-(1 / 2 : ℝ))..0, (-t) :=
            intervalIntegral.integral_congr fun t ht => by
              rw [Set.uIcc_of_le (by norm_num)] at ht; exact abs_of_nonpos ht.2
          have hR : ∫ t in (0 : ℝ)..(1 / 2), |t| = ∫ t in (0 : ℝ)..(1 / 2), t :=
            intervalIntegral.integral_congr fun t ht => by
              rw [Set.uIcc_of_le (by norm_num)] at ht; exact abs_of_nonneg ht.1
          rw [hL, hR]
          have h1 : ∫ t in (-(1 / 2 : ℝ))..0, (-t) = 1 / 8 := by
            have := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := -(1 / 2 : ℝ)) (b := 0)
              (f := fun t : ℝ => -t ^ 2 / 2) (f' := fun t : ℝ => -t)
              (fun t _ => (((hasDerivAt_id' t).pow 2).neg.div_const 2).congr_deriv (by ring))
              (continuous_neg.intervalIntegrable _ _); rw [this]; norm_num
          have h2 : ∫ t in (0 : ℝ)..(1 / 2), t = 1 / 8 := by
            have := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := (0 : ℝ)) (b := 1 / 2)
              (f := fun t : ℝ => t ^ 2 / 2) (f' := fun t : ℝ => t)
              (fun t _ => (((hasDerivAt_id' t).pow 2).div_const 2).congr_deriv (by ring))
              (continuous_id.intervalIntegrable _ _); rw [this]; norm_num
          linarith only [h1, h2]
  have hi_t0 : IntegrableOn (fun t : Fin 2 → ℝ =>
      (w0 : ℂ) * ((t 0 : ℂ) * Complex.exp (2 * Real.pi * α * t 0 * Complex.I) * Complex.exp (2 * Real.pi * β * t 1 * Complex.I)))
      stdOpenSquare volume :=
    (continuous_const.mul ((((Complex.continuous_ofReal.comp (continuous_apply (0 : Fin 2))).mul
      (Complex.continuous_exp.comp ((continuous_const.mul (Complex.continuous_ofReal.comp (continuous_apply (0 : Fin 2)))).mul continuous_const))).mul
      (Complex.continuous_exp.comp ((continuous_const.mul (Complex.continuous_ofReal.comp (continuous_apply (1 : Fin 2)))).mul continuous_const))))).continuousOn.integrableOn_compact
      (isCompact_univ_pi fun _ => isCompact_Icc) |>.mono_set fun t ht i _ => Set.Ioo_subset_Icc_self (ht i (Set.mem_univ i))
  have hi_t1 : IntegrableOn (fun t : Fin 2 → ℝ =>
      (w1 : ℂ) * (Complex.exp (2 * Real.pi * α * t 0 * Complex.I) * ((t 1 : ℂ) * Complex.exp (2 * Real.pi * β * t 1 * Complex.I))))
      stdOpenSquare volume :=
    (continuous_const.mul ((Complex.continuous_exp.comp ((continuous_const.mul (Complex.continuous_ofReal.comp (continuous_apply (0 : Fin 2)))).mul continuous_const)).mul
      ((Complex.continuous_ofReal.comp (continuous_apply (1 : Fin 2))).mul
        (Complex.continuous_exp.comp ((continuous_const.mul (Complex.continuous_ofReal.comp (continuous_apply (1 : Fin 2)))).mul continuous_const))))).continuousOn.integrableOn_compact
      (isCompact_univ_pi fun _ => isCompact_Icc) |>.mono_set fun t ht i _ => Set.Ioo_subset_Icc_self (ht i (Set.mem_univ i))
  rw [integral_add hi_t0 hi_t1]
  have hev0 : ∫ t in stdOpenSquare,
      (w0 : ℂ) * ((t 0 : ℂ) * Complex.exp (2 * Real.pi * α * t 0 * Complex.I) * Complex.exp (2 * Real.pi * β * t 1 * Complex.I)) =
      (w0 : ℂ) * ((∫ u in (-(1 / 2 : ℝ))..(1 / 2), (u : ℂ) * Complex.exp (2 * Real.pi * α * u * Complex.I)) * (sincPi β : ℂ)) := by
    rw [integral_const_mul, ← hpre2]
    have hchg0 := fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
      (fun p : ℝ × ℝ => ((p.1 : ℂ) * Complex.exp (2 * Real.pi * α * p.1 * Complex.I)) * Complex.exp (2 * Real.pi * β * p.2 * Complex.I))
      (Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Set.Ioo (-(1 / 2 : ℝ)) (1 / 2))
    have hcongr0 : ∫ a in fin2EquivProd ⁻¹' (Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)),
        (a 0 : ℂ) * Complex.exp (2 * Real.pi * α * a 0 * Complex.I) * Complex.exp (2 * Real.pi * β * a 1 * Complex.I) =
        ∫ a in fin2EquivProd ⁻¹' (Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)),
          (((fin2EquivProd a).1 : ℂ) * Complex.exp (2 * Real.pi * α * (fin2EquivProd a).1 * Complex.I)) *
            Complex.exp (2 * Real.pi * β * (fin2EquivProd a).2 * Complex.I) := rfl
    rw [hcongr0, hchg0, Measure.volume_eq_prod,
      setIntegral_prod_mul (f := fun u : ℝ => (u : ℂ) * Complex.exp (2 * Real.pi * α * u * Complex.I))
        (g := fun v : ℝ => Complex.exp (2 * Real.pi * β * v * Complex.I)),
      Measure.restrict_congr_set Ioo_ae_eq_Ioc,
      ← intervalIntegral.integral_of_le (by norm_num : (-(1 / 2 : ℝ)) ≤ 1 / 2),
      ← intervalIntegral.integral_of_le (by norm_num : (-(1 / 2 : ℝ)) ≤ 1 / 2), integral_cexp_twoPi_half β]
  have hev1 : ∫ t in stdOpenSquare,
      (w1 : ℂ) * (Complex.exp (2 * Real.pi * α * t 0 * Complex.I) * ((t 1 : ℂ) * Complex.exp (2 * Real.pi * β * t 1 * Complex.I))) =
      (w1 : ℂ) * ((sincPi α : ℂ) * (∫ v in (-(1 / 2 : ℝ))..(1 / 2), (v : ℂ) * Complex.exp (2 * Real.pi * β * v * Complex.I))) := by
    rw [integral_const_mul, ← hpre2]
    have hchg1 := fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
      (fun p : ℝ × ℝ => Complex.exp (2 * Real.pi * α * p.1 * Complex.I) * ((p.2 : ℂ) * Complex.exp (2 * Real.pi * β * p.2 * Complex.I)))
      (Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Set.Ioo (-(1 / 2 : ℝ)) (1 / 2))
    have hcongr1 : ∫ a in fin2EquivProd ⁻¹' (Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)),
        Complex.exp (2 * Real.pi * α * a 0 * Complex.I) * ((a 1 : ℂ) * Complex.exp (2 * Real.pi * β * a 1 * Complex.I)) =
        ∫ a in fin2EquivProd ⁻¹' (Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)),
          Complex.exp (2 * Real.pi * α * (fin2EquivProd a).1 * Complex.I) *
            (((fin2EquivProd a).2 : ℂ) * Complex.exp (2 * Real.pi * β * (fin2EquivProd a).2 * Complex.I)) := rfl
    rw [hcongr1, hchg1, Measure.volume_eq_prod,
      setIntegral_prod_mul (f := fun u : ℝ => Complex.exp (2 * Real.pi * α * u * Complex.I))
        (g := fun v : ℝ => (v : ℂ) * Complex.exp (2 * Real.pi * β * v * Complex.I)),
      Measure.restrict_congr_set Ioo_ae_eq_Ioc,
      ← intervalIntegral.integral_of_le (by norm_num : (-(1 / 2 : ℝ)) ≤ 1 / 2),
      ← intervalIntegral.integral_of_le (by norm_num : (-(1 / 2 : ℝ)) ≤ 1 / 2), integral_cexp_twoPi_half α]
  rw [hev0, hev1]
  have hw_le : |w0| ≤ 1 ∧ |w1| ≤ 1 := by
    have hb := sinTilt_bounds q.angle; have habs := abs_signedSin_eq q.angle
    have hrt1 : (1 : ℝ) ≤ Real.sqrt 2 := by
      calc (1 : ℝ) = Real.sqrt 1 := by simp
        _ ≤ Real.sqrt 2 := Real.sqrt_le_sqrt (by norm_num)
    have hs1' : sinTilt q.angle ≤ 1 := hb.2.1.trans (div_le_one_of_le₀ hrt1 (Real.sqrt_nonneg _))
    have hc_nn : 0 ≤ cosTilt q.angle := le_trans (div_nonneg zero_le_one (Real.sqrt_nonneg _)) hb.2.2.1
    fin_cases a
    · change |cosTilt q.angle| ≤ 1 ∧ |-signedSin q.angle| ≤ 1
      rw [abs_of_nonneg hc_nn, abs_neg, habs]; exact ⟨hb.2.2.2, hs1'⟩
    · change |signedSin q.angle| ≤ 1 ∧ |cosTilt q.angle| ≤ 1
      rw [habs, abs_of_nonneg hc_nn]; exact ⟨hs1', hb.2.2.2⟩
  have hsinc_sum : |sincPi α| + |sincPi β| ≤ 7 * sinTilt q.angle := by
    have hcs_sq := cosTilt_sq_add_sinTilt_sq q.angle
    have hb := sinTilt_bounds q.angle
    have habs_s := abs_signedSin_eq q.angle
    have hc_ge : (7 / 10 : ℝ) ≤ cosTilt q.angle := by
      have hrt : Real.sqrt 2 ≤ 10 / 7 := by
        calc Real.sqrt 2 ≤ Real.sqrt ((10 / 7 : ℝ) ^ 2) := Real.sqrt_le_sqrt (by norm_num)
          _ = 10 / 7 := Real.sqrt_sq (by norm_num)
      have h1 : (7 / 10 : ℝ) ≤ 1 / Real.sqrt 2 := by rw [le_div_iff₀ (Real.sqrt_pos.mpr (by norm_num))]; linarith only [hrt]
      linarith only [h1, hb.2.2.1]
    have hbound_pm : |sincPi (cosTilt q.angle + sinTilt q.angle)| + |sincPi (cosTilt q.angle - sinTilt q.angle)| ≤
        7 * sinTilt q.angle := by
      set c := cosTilt q.angle; set s := sinTilt q.angle
      have h1mc : 0 ≤ 1 - c ∧ 1 - c ≤ s ^ 2 := ⟨by linarith only [hb.2.2.2], by nlinarith only [hcs_sq, hc_ge]⟩
      have hα_ge1 : 1 ≤ c + s := by nlinarith only [hcs_sq, mul_nonneg (by linarith only [hc_ge] : 0 ≤ c) hb.1, hc_ge, hb.1]
      have h1 : |sincPi (c + s)| ≤ s := by
        have h := abs_sincPi_le_dist_one (by linarith only [hα_ge1] : 0 < c + s)
        rw [abs_of_nonpos (by linarith only [hα_ge1] : 1 - (c + s) ≤ 0)] at h
        have hdiv : (-(1 - (c + s))) / (c + s) ≤ -(1 - (c + s)) := div_le_self (by linarith only [hα_ge1]) hα_ge1
        linarith only [h, hdiv, hb.2.2.2]
      have h2 : |sincPi (c - s)| ≤ 6 * s := by
        by_cases hs : s ≤ 1 / 2
        · have hc_ge2 : (4 / 5 : ℝ) ≤ c := by nlinarith only [hcs_sq, hs, hc_ge, hb.1]
          have hβ_ge : (3 / 10 : ℝ) ≤ c - s := by linarith only [hc_ge2, hs]
          have h := abs_sincPi_le_dist_one (by linarith only [hβ_ge] : 0 < c - s)
          rw [abs_of_nonneg (by linarith only [hb.2.2.2, hb.1] : 0 ≤ 1 - (c - s))] at h
          have hnum : 1 - (c - s) ≤ (3 / 2 : ℝ) * s := by nlinarith only [h1mc.2, hs, hb.1]
          calc |sincPi (c - s)| ≤ (1 - (c - s)) / (c - s) := h
            _ ≤ ((3 / 2 : ℝ) * s) / (3 / 10 : ℝ) := div_le_div₀ (mul_nonneg (by norm_num) hb.1) hnum (by norm_num) hβ_ge
            _ = 5 * s := by ring
            _ ≤ 6 * s := by linarith only [hb.1]
        · push Not at hs; exact (abs_sincPi_le_one _).trans (by linarith only [hs])
      linarith only [h1, h2]
    rcases eq_or_eq_neg_of_abs_eq hs1 with rfl | rfl <;> rcases eq_or_eq_neg_of_abs_eq hs2 with rfl | rfl <;>
      rcases le_total 0 (signedSin q.angle) with hs | hs
    · have hse : signedSin q.angle = sinTilt q.angle := by rw [← habs_s, abs_of_nonneg hs]
      dsimp only [α, β]; rw [hse]; ring_nf; linarith only [hbound_pm]
    · have hse : signedSin q.angle = -sinTilt q.angle := by rw [← habs_s, abs_of_nonpos hs]; ring
      dsimp only [α, β]; rw [hse]; ring_nf; linarith only [hbound_pm]
    · have hse : signedSin q.angle = sinTilt q.angle := by rw [← habs_s, abs_of_nonneg hs]
      dsimp only [α, β]; rw [hse]
      have h1 : -1 * sinTilt q.angle + -1 * cosTilt q.angle = -(cosTilt q.angle + sinTilt q.angle) := by ring
      have h2 : 1 * cosTilt q.angle + -1 * sinTilt q.angle = cosTilt q.angle - sinTilt q.angle := by ring
      rw [h1, h2, sincPi_even]; linarith only [hbound_pm]
    · have hse : signedSin q.angle = -sinTilt q.angle := by rw [← habs_s, abs_of_nonpos hs]; ring
      dsimp only [α, β]; rw [hse]
      have h1 : -1 * -sinTilt q.angle + -1 * cosTilt q.angle = -(cosTilt q.angle - sinTilt q.angle) := by ring
      have h2 : 1 * cosTilt q.angle + -1 * -sinTilt q.angle = cosTilt q.angle + sinTilt q.angle := by ring
      rw [h1, h2, sincPi_even]; linarith only [hbound_pm]
    · have hse : signedSin q.angle = sinTilt q.angle := by rw [← habs_s, abs_of_nonneg hs]
      dsimp only [α, β]; rw [hse]
      have h1 : -1 * cosTilt q.angle + 1 * sinTilt q.angle = -(cosTilt q.angle - sinTilt q.angle) := by ring
      have h2 : - -1 * sinTilt q.angle + 1 * cosTilt q.angle = cosTilt q.angle + sinTilt q.angle := by ring
      rw [h1, h2, sincPi_even]; linarith only [hbound_pm]
    · have hse : signedSin q.angle = -sinTilt q.angle := by rw [← habs_s, abs_of_nonpos hs]; ring
      dsimp only [α, β]; rw [hse]
      have h1 : -1 * cosTilt q.angle + 1 * -sinTilt q.angle = -(cosTilt q.angle + sinTilt q.angle) := by ring
      have h2 : - -1 * -sinTilt q.angle + 1 * cosTilt q.angle = cosTilt q.angle - sinTilt q.angle := by ring
      rw [h1, h2, sincPi_even]; linarith only [hbound_pm]
    · have hse : signedSin q.angle = sinTilt q.angle := by rw [← habs_s, abs_of_nonneg hs]
      dsimp only [α, β]; rw [hse]
      have h1 : -1 * cosTilt q.angle + -1 * sinTilt q.angle = -(cosTilt q.angle + sinTilt q.angle) := by ring
      have h2 : - -1 * sinTilt q.angle + -1 * cosTilt q.angle = -(cosTilt q.angle - sinTilt q.angle) := by ring
      rw [h1, h2, sincPi_even, sincPi_even]; linarith only [hbound_pm]
    · have hse : signedSin q.angle = -sinTilt q.angle := by rw [← habs_s, abs_of_nonpos hs]; ring
      dsimp only [α, β]; rw [hse]
      have h1 : -1 * cosTilt q.angle + -1 * -sinTilt q.angle = -(cosTilt q.angle - sinTilt q.angle) := by ring
      have h2 : - -1 * -sinTilt q.angle + -1 * cosTilt q.angle = -(cosTilt q.angle + sinTilt q.angle) := by ring
      rw [h1, h2, sincPi_even, sincPi_even]; linarith only [hbound_pm]
  calc ‖(w0 : ℂ) * ((∫ u in (-(1 / 2 : ℝ))..(1 / 2), (u : ℂ) * Complex.exp (2 * Real.pi * α * u * Complex.I)) * (sincPi β : ℂ)) +
          (w1 : ℂ) * ((sincPi α : ℂ) * (∫ v in (-(1 / 2 : ℝ))..(1 / 2), (v : ℂ) * Complex.exp (2 * Real.pi * β * v * Complex.I)))‖
      ≤ ‖(w0 : ℂ) * ((∫ u in (-(1 / 2 : ℝ))..(1 / 2), (u : ℂ) * Complex.exp (2 * Real.pi * α * u * Complex.I)) * (sincPi β : ℂ))‖ +
        ‖(w1 : ℂ) * ((sincPi α : ℂ) * (∫ v in (-(1 / 2 : ℝ))..(1 / 2), (v : ℂ) * Complex.exp (2 * Real.pi * β * v * Complex.I)))‖ :=
        norm_add_le _ _
    _ = |w0| * (‖∫ u in (-(1 / 2 : ℝ))..(1 / 2), (u : ℂ) * Complex.exp (2 * Real.pi * α * u * Complex.I)‖ * |sincPi β|) +
        |w1| * (|sincPi α| * ‖∫ v in (-(1 / 2 : ℝ))..(1 / 2), (v : ℂ) * Complex.exp (2 * Real.pi * β * v * Complex.I)‖) := by
        simp only [norm_mul, Complex.norm_real, Real.norm_eq_abs]
    _ ≤ 1 * ((1 / 4 : ℝ) * |sincPi β|) + 1 * (|sincPi α| * (1 / 4 : ℝ)) :=
        add_le_add
          (mul_le_mul hw_le.1 (mul_le_mul_of_nonneg_right (hI1d_bd α) (abs_nonneg _)) (by positivity) zero_le_one)
          (mul_le_mul hw_le.2 (mul_le_mul_of_nonneg_left (hI1d_bd β) (abs_nonneg _)) (by positivity) zero_le_one)
    _ = (1 / 4 : ℝ) * (|sincPi α| + |sincPi β|) := by ring
    _ ≤ (7 / 4 : ℝ) * sinTilt q.angle := by linarith only [hsinc_sum]

/-- Linear moment bound for `H12_kernel` on a rotated unit square. -/
theorem H12_square_lin_moment_le (δ : ℝ) (q : UnitSquare) (a : Fin 2) :
    |∫ x in q.openRegion, (x a - q.center a) * H12_kernel δ x| ≤ (7 / 4 : ℝ) * sinTilt q.angle := by
  have hpt : ∀ x : Fin 2 → ℝ, (x a - q.center a) * H12_kernel δ x =
      (1 / 2 : ℝ) * (Complex.re (((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + (-1) * x 1) * Complex.I)) +
        Complex.re (Complex.exp (2 * Real.pi * δ * Complex.I) *
          (((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)))) := fun x => by
    unfold H12_kernel
    have hmul : Complex.exp (2 * Real.pi * δ * Complex.I) *
        (((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)) =
        ((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * δ * Complex.I + 2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I) := by
      rw [Complex.exp_add]; ring
    rw [hmul]
    have h1 : (((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)).re =
        (x a - q.center a) * Real.cos (2 * Real.pi * (x 0 - x 1)) := by
      have heq : (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I : ℂ) = ((2 * Real.pi * (x 0 - x 1) : ℝ) : ℂ) * Complex.I := by push_cast; ring
      rw [heq, Complex.re_ofReal_mul, Complex.exp_ofReal_mul_I_re]
    have h2 : (((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * δ * Complex.I + 2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)).re =
        (x a - q.center a) * Real.cos (2 * Real.pi * (x 0 + x 1 + δ)) := by
      have heq : (2 * Real.pi * δ * Complex.I + 2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I : ℂ) =
          ((2 * Real.pi * (x 0 + x 1 + δ) : ℝ) : ℂ) * Complex.I := by push_cast; ring
      rw [heq, Complex.re_ofReal_mul, Complex.exp_ofReal_mul_I_re]
    rw [h1, h2]
    have hc1 := Real.cos_add (2 * Real.pi * (x 0 + δ / 2)) (2 * Real.pi * (x 1 + δ / 2))
    have hc2 := Real.cos_sub (2 * Real.pi * (x 0 + δ / 2)) (2 * Real.pi * (x 1 + δ / 2))
    have ha1 : 2 * Real.pi * (x 0 + δ / 2) - 2 * Real.pi * (x 1 + δ / 2) = 2 * Real.pi * (x 0 - x 1) := by ring
    have ha2 : 2 * Real.pi * (x 0 + δ / 2) + 2 * Real.pi * (x 1 + δ / 2) = 2 * Real.pi * (x 0 + x 1 + δ) := by ring
    rw [ha2] at hc1; rw [ha1] at hc2
    have hcos : Real.cos (2 * Real.pi * (x 0 + δ / 2)) * Real.cos (2 * Real.pi * (x 1 + δ / 2)) =
        (1 / 2 : ℝ) * (Real.cos (2 * Real.pi * (x 0 - x 1)) + Real.cos (2 * Real.pi * (x 0 + x 1 + δ))) := by
      linarith only [hc1, hc2]
    rw [hcos]; ring
  have hi : ∀ s1 s2 : ℝ, IntegrableOn (fun x : Fin 2 → ℝ =>
      ((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (s1 * x 0 + s2 * x 1) * Complex.I)) q.openRegion volume := fun s1 s2 =>
    ((Complex.continuous_ofReal.comp ((continuous_apply a).sub continuous_const)).mul
      (Complex.continuous_exp.comp (((continuous_const.mul ((continuous_const.mul (Complex.continuous_ofReal.comp (continuous_apply (0 : Fin 2)))).add
        (continuous_const.mul (Complex.continuous_ofReal.comp (continuous_apply (1 : Fin 2)))))).mul continuous_const)))).continuousOn.integrableOn_compact
      q.closedRegion_isCompact |>.mono_set q.openRegion_subset_closedRegion
  have hi_m1 : IntegrableOn (fun x : Fin 2 → ℝ =>
      ((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)) q.openRegion volume := by
    simpa only [Complex.ofReal_one, Complex.ofReal_neg] using hi 1 (-1)
  have hi_p1 : IntegrableOn (fun x : Fin 2 → ℝ =>
      ((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)) q.openRegion volume := by
    simpa only [Complex.ofReal_one] using hi 1 1
  have hre_add : ∫ x in q.openRegion,
      ((((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)).re +
       (Complex.exp (2 * Real.pi * δ * Complex.I) *
        (((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I))).re) =
      (∫ x in q.openRegion, (((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)).re) +
      (∫ x in q.openRegion, (Complex.exp (2 * Real.pi * δ * Complex.I) *
        (((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I))).re) :=
    integral_add (Complex.reCLM.integrable_comp hi_m1) (Complex.reCLM.integrable_comp (hi_p1.const_mul _))
  rw [setIntegral_congr_fun q.openRegion_measurableSet fun x _ => hpt x, integral_const_mul, hre_add,
    show (∫ x in q.openRegion, (((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)).re) =
        (∫ x in q.openRegion, ((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)).re from
      Complex.reCLM.integral_comp_comm hi_m1,
    show (∫ x in q.openRegion, (Complex.exp (2 * Real.pi * δ * Complex.I) *
        (((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I))).re) =
        (Complex.exp (2 * Real.pi * δ * Complex.I) *
          ∫ x in q.openRegion, ((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)).re from by
      rw [← integral_const_mul]; exact Complex.reCLM.integral_comp_comm (hi_p1.const_mul _)]
  have hb1 : ‖∫ x in q.openRegion, ((x a - q.center a : ℝ) : ℂ) *
      Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)‖ ≤ (7 / 4 : ℝ) * sinTilt q.angle := by
    simpa only [Complex.ofReal_one, Complex.ofReal_neg] using openRegion_lin_moment_cexp_le q 1 (-1) (by norm_num) (by norm_num) a
  have hb2 : ‖∫ x in q.openRegion, ((x a - q.center a : ℝ) : ℂ) *
      Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)‖ ≤ (7 / 4 : ℝ) * sinTilt q.angle := by
    simpa only [Complex.ofReal_one] using openRegion_lin_moment_cexp_le q 1 1 (by norm_num) (by norm_num) a
  have hre1 : |(∫ x in q.openRegion, ((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)).re| ≤
      (7 / 4 : ℝ) * sinTilt q.angle := (Complex.abs_re_le_norm _).trans hb1
  have hre2 : |(Complex.exp (2 * Real.pi * δ * Complex.I) *
      ∫ x in q.openRegion, ((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)).re| ≤
      (7 / 4 : ℝ) * sinTilt q.angle := by
    refine (Complex.abs_re_le_norm _).trans ?_
    rw [norm_mul]
    have h1 : ‖Complex.exp (2 * Real.pi * δ * Complex.I)‖ = 1 := by
      have heq : (2 * Real.pi * δ * Complex.I : ℂ) = ((2 * Real.pi * δ : ℝ) : ℂ) * Complex.I := by push_cast; ring
      rw [heq, Complex.norm_exp_ofReal_mul_I]
    rw [h1, one_mul]; exact hb2
  rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
  have htri := abs_add_le
    (∫ x in q.openRegion, ((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + -1 * x 1) * Complex.I)).re
    (Complex.exp (2 * Real.pi * δ * Complex.I) *
      ∫ x in q.openRegion, ((x a - q.center a : ℝ) : ℂ) * Complex.exp (2 * Real.pi * (1 * x 0 + 1 * x 1) * Complex.I)).re
  linarith only [htri, hre1, hre2]

end SquarePacking
