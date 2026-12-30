module

public import SquarePacking.Lower.Quadrature

/-!
# Convolution Regularity, Homothety, Second-Order Poincaré, and Radial Contraction
(`SquarePacking.Lower.ConvolutionPoincare`)

Provides the convolution calculus and unit-square integral inequalities used to construct
the smooth level-set product mask and estimate tilewise quadrature remainders:
1. Symmetry of `mol2D_d2`, Young's `L¹`/`L∞` convolution bounds (`conv2D_props_compact`),
   axis differentiation under convolution (`conv2D_hasDerivAt_axis`), integration-by-parts
   commutativity (`conv2D_deriv_commute`), and shift-difference `L¹` bound (`conv2D_mol2D_sub_L1_le`);
2. Homothety (`setIntegral_openRegion_homothety_le`) and convex-combination
   (`setIntegral_openRegion_convex_combo_le`) bounds on any rotated unit square;
3. Second-order `L¹` Poincaré inequality on rotated unit squares (`poincare2D_L1_openRegion`)
   and the radial contraction collar bound (`radial_contraction_openRegion_le`).
-/

@[expose] public section

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

/-! ## Section 1: 2D Convolution Regularity, Commutativity, and Shift-Difference Bounds -/

theorem mol2D_d2_symm (r : ℝ) (a b : Fin 2) (x : Fin 2 → ℝ) :
    mol2D_d2 r a b x = mol2D_d2 r b a x := by
  unfold mol2D_d2 mol2D_unit_d2
  by_cases hab : a = b
  · subst hab; rfl
  · have hba : b ≠ a := Ne.symm hab
    simp only [hab, hba, ↓reduceIte]; ring

/-- Change of variables `y = x - z` in `conv2D`: `conv2D K g x = ∫ z, K z * g (x - z)`. -/
theorem conv2D_eq_sub (K g : (Fin 2 → ℝ) → ℝ) (x : Fin 2 → ℝ) :
    conv2D K g x = ∫ z : Fin 2 → ℝ, K z * g (x - z) := by
  unfold conv2D
  simpa [sub_sub_cancel] using (integral_sub_left_eq_self (fun y => K (x - y) * g y) volume x).symm

/-- Continuity, compact support, `L∞` bound, integrability, and Young's `L¹` inequality for `conv2D`. -/
theorem conv2D_props_compact {K g : (Fin 2 → ℝ) → ℝ} {R B M_K M_g : ℝ}
    (hR : 0 < R) (_hB : 0 < B) (_hMK : 0 ≤ M_K) (_hMg : 0 ≤ M_g)
    (hK_c : Continuous K) (hK_supp : ∀ z, R ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2 → K z = 0)
    (_hK_bd : ∀ z, |K z| ≤ M_K) (hK_int : Integrable K volume)
    (hg_c : Continuous g) (hg_supp : ∀ y, B ≤ max |y 0| |y 1| → g y = 0)
    (hg_bd : ∀ y, |g y| ≤ M_g) :
    Continuous (conv2D K g) ∧
    (∀ x, (B + R) ≤ max |x 0| |x 1| → conv2D K g x = 0) ∧
    (∀ x, |conv2D K g x| ≤ M_g * ∫ z : Fin 2 → ℝ, |K z|) ∧
    Integrable (conv2D K g) volume ∧
    ∫ x : Fin 2 → ℝ, |conv2D K g x| ≤ (∫ z : Fin 2 → ℝ, |K z|) * (∫ y : Fin 2 → ℝ, |g y|) := by
  have hcont : Continuous (conv2D K g) := by
    have heq : conv2D K g = fun x => ∫ z : Fin 2 → ℝ, K z * g (x - z) := funext (conv2D_eq_sub K g)
    rw [heq]
    refine continuous_of_dominated (bound := fun z => |K z| * M_g)
      (fun x => (hK_c.mul (hg_c.comp (continuous_const.sub continuous_id))).aestronglyMeasurable)
      (fun x => Eventually.of_forall fun z => by
        rw [Real.norm_eq_abs, abs_mul]; exact mul_le_mul_of_nonneg_left (hg_bd _) (abs_nonneg _))
      (hK_int.abs.mul_const M_g)
      (Eventually.of_forall fun z => continuous_const.mul (hg_c.comp (continuous_id.sub continuous_const)))
  have hsupp : ∀ x, B + R ≤ max |x 0| |x 1| → conv2D K g x = 0 := fun x hx => by
    rw [conv2D_eq_sub]
    refine integral_eq_zero_of_ae (Eventually.of_forall fun z => ?_)
    dsimp only [Pi.zero_apply]
    by_cases hz : R ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2
    · rw [hK_supp z hz, zero_mul]
    · push Not at hz
      have hz0 : |z 0| ≤ R := by
        have hsq : z 0 ^ 2 ≤ R ^ 2 := by nlinarith only [hz, sq_nonneg (z 1)]
        rw [← sq_abs (z 0)] at hsq; nlinarith only [hsq, abs_nonneg (z 0), hR]
      have hz1 : |z 1| ≤ R := by
        have hsq : z 1 ^ 2 ≤ R ^ 2 := by nlinarith only [hz, sq_nonneg (z 0)]
        rw [← sq_abs (z 1)] at hsq; nlinarith only [hsq, abs_nonneg (z 1), hR]
      have hxz : B ≤ max |(x - z) 0| |(x - z) 1| := by
        simp only [Pi.sub_apply]
        rcases le_max_iff.mp hx with h0 | h1
        · exact le_trans (by have := abs_sub_abs_le_abs_sub (x 0) (z 0); linarith only [h0, hz0, this]) (le_max_left _ _)
        · exact le_trans (by have := abs_sub_abs_le_abs_sub (x 1) (z 1); linarith only [h1, hz1, this]) (le_max_right _ _)
      rw [hg_supp (x - z) hxz, mul_zero]
  have hlinf : ∀ x, |conv2D K g x| ≤ M_g * ∫ z : Fin 2 → ℝ, |K z| := fun x => by
    rw [conv2D_eq_sub]
    calc |∫ z : Fin 2 → ℝ, K z * g (x - z)|
        ≤ ∫ z : Fin 2 → ℝ, |K z * g (x - z)| := abs_integral_le_integral_abs
      _ ≤ ∫ z : Fin 2 → ℝ, M_g * |K z| :=
          integral_mono_of_nonneg (Eventually.of_forall fun _ => abs_nonneg _)
            (hK_int.abs.const_mul M_g)
            (Eventually.of_forall fun z => by dsimp only; rw [abs_mul, mul_comm]; exact mul_le_mul_of_nonneg_right (hg_bd _) (abs_nonneg _))
      _ = M_g * ∫ z : Fin 2 → ℝ, |K z| := integral_const_mul _ _
  have hint : Integrable (conv2D K g) volume := by
    refine hcont.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_univ_pi fun _ => isCompact_Icc (a := -(B + R)) (b := B + R)) fun x hx => ?_)
    by_contra hnot; apply hx; apply hsupp
    simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hnot
    rcases hnot with ⟨i, hi⟩
    fin_cases i
    · dsimp only at hi
      exact le_trans (by rcases hi with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_left _ _)
    · dsimp only at hi
      exact le_trans (by rcases hi with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_right _ _)
  have hyoung : ∫ x : Fin 2 → ℝ, |conv2D K g x| ≤ (∫ z : Fin 2 → ℝ, |K z|) * (∫ y : Fin 2 → ℝ, |g y|) := by
    have hpt : ∀ x, |conv2D K g x| ≤ ∫ z : Fin 2 → ℝ, |K z| * |g (x - z)| := fun x => by
      rw [conv2D_eq_sub]
      calc |∫ z : Fin 2 → ℝ, K z * g (x - z)| ≤ ∫ z : Fin 2 → ℝ, |K z * g (x - z)| := abs_integral_le_integral_abs
        _ = ∫ z : Fin 2 → ℝ, |K z| * |g (x - z)| := by congr 1; funext z; exact abs_mul _ _
    have hprod_int : Integrable (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => |K p.2| * |g (p.1 - p.2)|) (volume.prod volume) := by
      have hcont_p : Continuous (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => |K p.2| * |g (p.1 - p.2)|) :=
        (hK_c.abs.comp continuous_snd).mul (hg_c.abs.comp (continuous_fst.sub continuous_snd))
      refine hcont_p.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
        ((isCompact_univ_pi fun _ => isCompact_Icc (a := -(B + R)) (b := B + R)).prod
          (isCompact_univ_pi fun _ => isCompact_Icc (a := -R) (b := R))) fun p hp => ?_)
      by_contra hnot; apply hp; dsimp only
      by_cases hz : R ^ 2 ≤ p.2 0 ^ 2 + p.2 1 ^ 2
      · rw [hK_supp p.2 hz, abs_zero, zero_mul]
      · push Not at hz
        have hz0 : |p.2 0| ≤ R := by
          have hsq : p.2 0 ^ 2 ≤ R ^ 2 := by nlinarith only [hz, sq_nonneg (p.2 1)]
          rw [← sq_abs (p.2 0)] at hsq; nlinarith only [hsq, abs_nonneg (p.2 0), hR]
        have hz1 : |p.2 1| ≤ R := by
          have hsq : p.2 1 ^ 2 ≤ R ^ 2 := by nlinarith only [hz, sq_nonneg (p.2 0)]
          rw [← sq_abs (p.2 1)] at hsq; nlinarith only [hsq, abs_nonneg (p.2 1), hR]
        have hp2_in : p.2 ∈ Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-R) R := fun i _ => by
          fin_cases i; exact abs_le.mp hz0; exact abs_le.mp hz1
        have hp1_not : p.1 ∉ Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-(B + R)) (B + R) := fun h1 => hnot ⟨h1, hp2_in⟩
        simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hp1_not
        rcases hp1_not with ⟨i, hi⟩
        have hmx : B + R ≤ max |p.1 0| |p.1 1| := by
          fin_cases i
          · dsimp only at hi
            exact le_trans (by rcases hi with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_left _ _)
          · dsimp only at hi
            exact le_trans (by rcases hi with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_right _ _)
        have hxz : B ≤ max |(p.1 - p.2) 0| |(p.1 - p.2) 1| := by
          simp only [Pi.sub_apply]
          rcases le_max_iff.mp hmx with h0 | h1
          · exact le_trans (by have := abs_sub_abs_le_abs_sub (p.1 0) (p.2 0); linarith only [h0, hz0, this]) (le_max_left _ _)
          · exact le_trans (by have := abs_sub_abs_le_abs_sub (p.1 1) (p.2 1); linarith only [h1, hz1, this]) (le_max_right _ _)
        rw [hg_supp (p.1 - p.2) hxz, abs_zero, mul_zero]
    have hstep := integral_mono hint.abs hprod_int.integral_prod_left hpt
    rw [integral_integral_swap hprod_int] at hstep
    have htrans : ∀ z : Fin 2 → ℝ, ∫ x : Fin 2 → ℝ, |K z| * |g (x - z)| = |K z| * ∫ y : Fin 2 → ℝ, |g y| := fun z => by
      rw [integral_const_mul, integral_sub_right_eq_self (μ := volume) (fun y => |g y|) z]
    simp_rw [htrans] at hstep
    rw [integral_mul_const] at hstep
    exact hstep
  exact ⟨hcont, hsupp, hlinf, hint, hyoung⟩

/-- Differentiate `conv2D K g` along coordinate axis `a`: `∂_a (K * g) = (∂_a K) * g`. -/
theorem conv2D_hasDerivAt_axis {K dK g : (Fin 2 → ℝ) → ℝ} {R M_dK M_g : ℝ}
    (hR : 0 < R) (hMdK : 0 ≤ M_dK) (_hMg : 0 ≤ M_g) (a : Fin 2)
    (hK_c : Continuous K) (hdK_c : Continuous dK)
    (hK_supp : ∀ z, R ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2 → K z = 0)
    (hdK_supp : ∀ z, R ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2 → dK z = 0)
    (hdK_bd : ∀ z, |dK z| ≤ M_dK)
    (hderiv : ∀ z : Fin 2 → ℝ, HasDerivAt (fun s : ℝ => K (z + s • stdBasis2 a)) (dK z) 0)
    (hg_c : Continuous g) (hg_bd : ∀ y, |g y| ≤ M_g) (x : Fin 2 → ℝ) :
    HasDerivAt (fun s : ℝ => conv2D K g (x + s • stdBasis2 a)) (conv2D dK g x) 0 := by
  let F : ℝ → (Fin 2 → ℝ) → ℝ := fun s y => K ((x + s • stdBasis2 a) - y) * g y
  let F' : ℝ → (Fin 2 → ℝ) → ℝ := fun s y => dK ((x + s • stdBasis2 a) - y) * g y
  let Bball : Set (Fin 2 → ℝ) := Set.pi Set.univ fun i => Set.Icc (x i - (R + 1)) (x i + (R + 1))
  let bound : (Fin 2 → ℝ) → ℝ := Bball.indicator (fun _ => M_dK * M_g)
  have hBball_meas : MeasurableSet Bball := MeasurableSet.univ_pi fun _ => isClosed_Icc.measurableSet
  have hBball_fin : volume Bball ≠ ⊤ := by
    dsimp only [Bball]; rw [volume_pi_pi]
    refine ENNReal.prod_ne_top fun i _ => ?_
    rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top
  have hbound_int : Integrable bound volume := by
    rw [integrable_indicator_iff hBball_meas]
    exact integrableOn_const hBball_fin
  have hF_deriv : ∀ y : Fin 2 → ℝ, ∀ s : ℝ, HasDerivAt (fun t => F t y) (F' s y) s := fun y s => by
    dsimp only [F, F']
    have hshift : ∀ t : ℝ, K ((x + t • stdBasis2 a) - y) =
        K (((x + s • stdBasis2 a) - y) + (t - s) • stdBasis2 a) := fun t => by
      congr 1; ext i; fin_cases a <;> fin_cases i <;> simp [stdBasis2] <;> ring
    simp_rw [hshift]
    have hf0 : HasDerivAt (fun r : ℝ => K ((x + s • stdBasis2 a) - y + r • stdBasis2 a))
        (dK ((x + s • stdBasis2 a) - y)) (s - s) := by rw [sub_self]; exact hderiv ((x + s • stdBasis2 a) - y)
    have hlin : HasDerivAt (fun t : ℝ => t - s) 1 s := by simpa using (hasDerivAt_id' s).sub_const s
    have hd : HasDerivAt (fun t : ℝ => K ((x + s • stdBasis2 a) - y + (t - s) • stdBasis2 a))
        (dK ((x + s • stdBasis2 a) - y)) s :=
      (HasDerivAt.comp (h₂ := fun r : ℝ => K ((x + s • stdBasis2 a) - y + r • stdBasis2 a))
        (h := fun t : ℝ => t - s) s hf0 hlin).congr_deriv (by ring)
    exact hd.mul_const (g y)
  have hF_int : ∀ s ∈ Metric.ball (0 : ℝ) 1, Integrable (F s) volume := fun s hs => by
    have hs1 : |s| < 1 := by simpa [Real.dist_eq] using hs
    have hcont : Continuous (F s) := (hK_c.comp (continuous_const.sub continuous_id)).mul hg_c
    refine hcont.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_univ_pi fun i => isCompact_Icc (a := x i - (R + 1)) (b := x i + (R + 1))) fun y hy => ?_)
    by_contra hnot; apply hy; dsimp only [F]
    rw [Set.mem_univ_pi] at hnot; push Not at hnot
    rcases hnot with ⟨i, hi⟩
    rw [Set.mem_Icc, not_and_or, not_le, not_le] at hi
    have hge : R ^ 2 ≤ ((x + s • stdBasis2 a) - y) 0 ^ 2 + ((x + s • stdBasis2 a) - y) 1 ^ 2 := by
      have hcoord : R ≤ |((x + s • stdBasis2 a) - y) i| := by
        have hstep : |s * stdBasis2 a i| ≤ 1 := by
          unfold stdBasis2; split_ifs <;> simp [hs1.le]
        have hdiff : ((x + s • stdBasis2 a) - y) i = (x i - y i) + s * stdBasis2 a i := by simp; ring
        rw [hdiff]
        rcases hi with h | h
        · exact le_trans (by linarith only [h, (abs_le.mp hstep).1]) (le_abs_self _)
        · exact le_trans (by linarith only [h, (abs_le.mp hstep).2]) (neg_le_abs _)
      have hsq : R ^ 2 ≤ ((x + s • stdBasis2 a) - y) i ^ 2 := by
        rw [← sq_abs (((x + s • stdBasis2 a) - y) i)]; exact pow_le_pow_left₀ hR.le hcoord 2
      fin_cases i
      · change R ^ 2 ≤ ((x + s • stdBasis2 a) - y) 0 ^ 2 at hsq; nlinarith only [hsq, sq_nonneg (((x + s • stdBasis2 a) - y) 1)]
      · change R ^ 2 ≤ ((x + s • stdBasis2 a) - y) 1 ^ 2 at hsq; nlinarith only [hsq, sq_nonneg (((x + s • stdBasis2 a) - y) 0)]
    rw [hK_supp _ hge, zero_mul]
  have hF'_bd : ∀ s ∈ Metric.ball (0 : ℝ) 1, ∀ y : Fin 2 → ℝ, ‖F' s y‖ ≤ bound y := fun s hs y => by
    have hs1 : |s| < 1 := by simpa [Real.dist_eq] using hs
    rw [Real.norm_eq_abs]; dsimp only [F', bound]
    by_cases hy : y ∈ Bball
    · rw [Set.indicator_of_mem hy, abs_mul]
      exact mul_le_mul (hdK_bd _) (hg_bd _) (abs_nonneg _) hMdK
    · rw [Set.indicator_of_notMem hy]
      dsimp only [Bball] at hy; rw [Set.mem_univ_pi] at hy; push Not at hy
      rcases hy with ⟨i, hi⟩
      rw [Set.mem_Icc, not_and_or, not_le, not_le] at hi
      have hge : R ^ 2 ≤ ((x + s • stdBasis2 a) - y) 0 ^ 2 + ((x + s • stdBasis2 a) - y) 1 ^ 2 := by
        have hcoord : R ≤ |((x + s • stdBasis2 a) - y) i| := by
          have hstep : |s * stdBasis2 a i| ≤ 1 := by
            unfold stdBasis2; split_ifs <;> simp [hs1.le]
          have hdiff : ((x + s • stdBasis2 a) - y) i = (x i - y i) + s * stdBasis2 a i := by simp; ring
          rw [hdiff]
          rcases hi with h | h
          · exact le_trans (by linarith only [h, (abs_le.mp hstep).1]) (le_abs_self _)
          · exact le_trans (by linarith only [h, (abs_le.mp hstep).2]) (neg_le_abs _)
        have hsq : R ^ 2 ≤ ((x + s • stdBasis2 a) - y) i ^ 2 := by
          rw [← sq_abs (((x + s • stdBasis2 a) - y) i)]; exact pow_le_pow_left₀ hR.le hcoord 2
        fin_cases i
        · change R ^ 2 ≤ ((x + s • stdBasis2 a) - y) 0 ^ 2 at hsq; nlinarith only [hsq, sq_nonneg (((x + s • stdBasis2 a) - y) 1)]
        · change R ^ 2 ≤ ((x + s • stdBasis2 a) - y) 1 ^ 2 at hsq; nlinarith only [hsq, sq_nonneg (((x + s • stdBasis2 a) - y) 0)]
      rw [hdK_supp _ hge, zero_mul, abs_zero]
  have hres := hasDerivAt_integral_of_dominated_loc_of_deriv_le (F := F) (F' := F') (bound := bound)
    (Metric.ball_mem_nhds (0 : ℝ) zero_lt_one)
    (Eventually.of_forall fun s => ((hK_c.comp (continuous_const.sub continuous_id)).mul hg_c).aestronglyMeasurable)
    (hF_int 0 (Metric.mem_ball_self zero_lt_one))
    (((hdK_c.comp (continuous_const.sub continuous_id)).mul hg_c).aestronglyMeasurable)
    (Eventually.of_forall fun y s hs => hF'_bd s hs y)
    hbound_int
    (Eventually.of_forall fun y s _ => hF_deriv y s)
  simpa [F, F', conv2D] using hres.2

/-- 1D IBP commutativity of 2D convolution: `(∂_a K) * g = K * (∂_a g)` for compactly supported `C¹` `K, g`. -/
theorem conv2D_deriv_commute {K dK g dg : (Fin 2 → ℝ) → ℝ} {R B : ℝ}
    (hR : 0 < R) (hB : 0 < B) (a : Fin 2)
    (hK_c : Continuous K) (hdK_c : Continuous dK)
    (hK_supp : ∀ z, R ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2 → K z = 0)
    (hK_deriv : ∀ z : Fin 2 → ℝ, HasDerivAt (fun s : ℝ => K (z + s • stdBasis2 a)) (dK z) 0)
    (hg_c : Continuous g) (hdg_c : Continuous dg)
    (hg_supp : ∀ y, B ≤ max |y 0| |y 1| → g y = 0)
    (hdg_supp : ∀ y, B ≤ max |y 0| |y 1| → dg y = 0)
    (hg_deriv : ∀ y : Fin 2 → ℝ, HasDerivAt (fun s : ℝ => g (y + s • stdBasis2 a)) (dg y) 0)
    (x : Fin 2 → ℝ) :
    conv2D dK g x = conv2D K dg x := by
  let M : ℝ := max |x 0| |x 1| + R + B + 1
  have hM : 0 < M := by dsimp only [M]; positivity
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
  have hbox_eq : ∀ (H : (Fin 2 → ℝ) → ℝ), Continuous H →
      (∀ y, M ≤ max |y 0| |y 1| → H y = 0) →
      ∫ y : Fin 2 → ℝ, H y = ∫ t0 in (-M)..M, ∫ t1 in (-M)..M, H (vec2 t0 t1) := fun H hHc hHsupp => by
    let hp : ℝ × ℝ → ℝ := fun p => H (vec2 p.1 p.2)
    have h1 : ∫ y : Fin 2 → ℝ, H y = ∫ y : Fin 2 → ℝ, hp (fin2EquivProd y) := by
      congr 1; funext y; dsimp only [hp]; rw [vec2_fin2EquivProd]
    rw [h1, fin2EquivProd_measurePreserving.integral_comp' (g := hp)]
    have hS : Set.Icc (-M) M ×ˢ Set.Icc (-M) M = {p : ℝ × ℝ | max |p.1| |p.2| ≤ M} := by
      ext p; simp only [Set.mem_prod, Set.mem_Icc, Set.mem_ofPred_eq, max_le_iff, abs_le]
    have hhp_c : Continuous hp := hHc.comp hvec_p
    have hrest : ∫ p : ℝ × ℝ, hp p = ∫ p in Set.Icc (-M) M ×ˢ Set.Icc (-M) M, hp p := by
      rw [← integral_indicator (isClosed_Icc.measurableSet.prod isClosed_Icc.measurableSet)]
      refine integral_congr_ae (Eventually.of_forall fun p => ?_)
      by_cases hm : p ∈ Set.Icc (-M) M ×ˢ Set.Icc (-M) M
      · rw [Set.indicator_of_mem hm]
      · rw [Set.indicator_of_notMem hm]
        rw [hS] at hm
        have hmx : M ≤ max |vec2 p.1 p.2 0| |vec2 p.1 p.2 1| := by
          simp only [vec2_zero, vec2_one]; exact le_of_not_ge hm
        exact hHsupp (vec2 p.1 p.2) hmx
    have hhp_int : IntegrableOn hp (Set.Icc (-M) M ×ˢ Set.Icc (-M) M) (volume.prod volume) := by
      rw [← Measure.volume_eq_prod]
      exact hhp_c.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
    rw [hrest, Measure.volume_eq_prod, setIntegral_prod_real hhp_int]
    simp_rw [intervalIntegral.integral_of_le (by linarith only [hM] : -M ≤ M), ← integral_Icc_eq_integral_Ioc]
    rfl
  have hsupp_l : ∀ y, M ≤ max |y 0| |y 1| → dK (x - y) * g y = 0 := fun y hy => by
    rw [hg_supp y (by dsimp only [M] at hy; linarith only [hy, le_max_left |x 0| |x 1|, abs_nonneg (x 0), hR]), mul_zero]
  have hsupp_r : ∀ y, M ≤ max |y 0| |y 1| → K (x - y) * dg y = 0 := fun y hy => by
    rw [hdg_supp y (by dsimp only [M] at hy; linarith only [hy, le_max_left |x 0| |x 1|, abs_nonneg (x 0), hR]), mul_zero]
  have hK_bdry_0 : ∀ t1 : ℝ, K (x - vec2 M t1) = 0 ∧ K (x - vec2 (-M) t1) = 0 := fun t1 => by
    have hx0 : |x 0| ≤ max |x 0| |x 1| := le_max_left _ _
    constructor
    · apply hK_supp
      have hge : R ≤ |(x - vec2 M t1) 0| := by
        simp only [Pi.sub_apply, vec2_zero]
        exact le_trans (by dsimp only [M]; linarith only [(abs_le.mp hx0).2, hB]) (neg_le_abs _)
      have hsq : R ^ 2 ≤ (x - vec2 M t1) 0 ^ 2 := by rw [← sq_abs ((x - vec2 M t1) 0)]; exact pow_le_pow_left₀ hR.le hge 2
      nlinarith only [hsq, sq_nonneg ((x - vec2 M t1) 1)]
    · apply hK_supp
      have hge : R ≤ |(x - vec2 (-M) t1) 0| := by
        simp only [Pi.sub_apply, vec2_zero]
        exact le_trans (by dsimp only [M]; linarith only [(abs_le.mp hx0).1, hB]) (le_abs_self _)
      have hsq : R ^ 2 ≤ (x - vec2 (-M) t1) 0 ^ 2 := by rw [← sq_abs ((x - vec2 (-M) t1) 0)]; exact pow_le_pow_left₀ hR.le hge 2
      nlinarith only [hsq, sq_nonneg ((x - vec2 (-M) t1) 1)]
  have hK_bdry_1 : ∀ t0 : ℝ, K (x - vec2 t0 M) = 0 ∧ K (x - vec2 t0 (-M)) = 0 := fun t0 => by
    have hx1 : |x 1| ≤ max |x 0| |x 1| := le_max_right _ _
    constructor
    · apply hK_supp
      have hge : R ≤ |(x - vec2 t0 M) 1| := by
        simp only [Pi.sub_apply, vec2_one]
        exact le_trans (by dsimp only [M]; linarith only [(abs_le.mp hx1).2, hB]) (neg_le_abs _)
      have hsq : R ^ 2 ≤ (x - vec2 t0 M) 1 ^ 2 := by rw [← sq_abs ((x - vec2 t0 M) 1)]; exact pow_le_pow_left₀ hR.le hge 2
      nlinarith only [hsq, sq_nonneg ((x - vec2 t0 M) 0)]
    · apply hK_supp
      have hge : R ≤ |(x - vec2 t0 (-M)) 1| := by
        simp only [Pi.sub_apply, vec2_one]
        exact le_trans (by dsimp only [M]; linarith only [(abs_le.mp hx1).1, hB]) (le_abs_self _)
      have hsq : R ^ 2 ≤ (x - vec2 t0 (-M)) 1 ^ 2 := by rw [← sq_abs ((x - vec2 t0 (-M)) 1)]; exact pow_le_pow_left₀ hR.le hge 2
      nlinarith only [hsq, sq_nonneg ((x - vec2 t0 (-M)) 0)]
  unfold conv2D
  rw [hbox_eq (fun y => dK (x - y) * g y) ((hdK_c.comp (continuous_const.sub continuous_id)).mul hg_c) hsupp_l,
    hbox_eq (fun y => K (x - y) * dg y) ((hK_c.comp (continuous_const.sub continuous_id)).mul hdg_c) hsupp_r]
  fin_cases a
  · have hswap : ∀ (F : ℝ → ℝ → ℝ), Continuous (fun p : ℝ × ℝ => F p.1 p.2) →
        ∫ t0 in (-M)..M, ∫ t1 in (-M)..M, F t0 t1 = ∫ t1 in (-M)..M, ∫ t0 in (-M)..M, F t0 t1 := fun F hFc => by
      simp_rw [intervalIntegral.integral_of_le (by linarith only [hM] : -M ≤ M), ← integral_Icc_eq_integral_Ioc]
      have hint : IntegrableOn (fun p : ℝ × ℝ => F p.1 p.2) (Set.Icc (-M) M ×ˢ Set.Icc (-M) M) (volume.prod volume) := by
        rw [← Measure.volume_eq_prod]
        exact hFc.continuousOn.integrableOn_compact ((isCompact_Icc (a := -M) (b := M)).prod (isCompact_Icc (a := -M) (b := M)))
      have h1 := setIntegral_prod_real hint
      have h2 := setIntegral_prod_symm_real hint
      linarith only [h1, h2]
    rw [hswap (fun t0 t1 => dK (x - vec2 t0 t1) * g (vec2 t0 t1))
          ((hdK_c.comp (continuous_const.sub hvec_p)).mul (hg_c.comp hvec_p)),
        hswap (fun t0 t1 => K (x - vec2 t0 t1) * dg (vec2 t0 t1))
          ((hK_c.comp (continuous_const.sub hvec_p)).mul (hdg_c.comp hvec_p))]
    refine intervalIntegral.integral_congr fun t1 _ => ?_
    have hibp := ibp_1d_interval (a := -M) (b := M)
      (u := fun t0 => K (x - vec2 t0 t1)) (u' := fun t0 => -dK (x - vec2 t0 t1))
      (v := fun t0 => g (vec2 t0 t1)) (v' := fun t0 => dg (vec2 t0 t1))
      (fun t0 _ => by
        have hfn : (fun s => K (x - vec2 s t1)) = fun s => K ((x - vec2 t0 t1) + (t0 - s) • stdBasis2 0) := by
          funext s; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rw [hfn]
        have hf0 : HasDerivAt (fun r : ℝ => K ((x - vec2 t0 t1) + r • stdBasis2 0)) (dK (x - vec2 t0 t1)) (t0 - t0) := by
          rw [sub_self]; exact hK_deriv (x - vec2 t0 t1)
        have hlin : HasDerivAt (fun s : ℝ => t0 - s) (-1) t0 :=
          ((hasDerivAt_id' t0).const_sub t0).congr_deriv (by ring)
        exact (hf0.comp t0 hlin).congr_deriv (by ring))
      (fun t0 _ => hasDerivAt_shift_zero (by
        have hd : HasDerivAt (fun s : ℝ => g (vec2 t0 t1 + s • stdBasis2 0)) (dg (vec2 t0 t1)) 0 := hg_deriv (vec2 t0 t1)
        have hfn : (fun r => g (vec2 t0 t1 + r • stdBasis2 0)) = fun r => g (vec2 (t0 + r) t1) := by
          funext r; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rwa [hfn] at hd))
      (((hdK_c.comp (continuous_const.sub (hvec_x t1))).neg).intervalIntegrable _ _)
      ((hdg_c.comp (hvec_x t1)).intervalIntegrable _ _)
      (hK_c.comp (continuous_const.sub (hvec_x t1))).continuousOn
      (hg_c.comp (hvec_x t1)).continuousOn
    rw [(hK_bdry_0 t1).1, (hK_bdry_0 t1).2] at hibp
    simp only [zero_mul, sub_zero, zero_sub, neg_mul, intervalIntegral.integral_neg, neg_neg] at hibp
    exact hibp.symm
  · refine intervalIntegral.integral_congr fun t0 _ => ?_
    have hibp := ibp_1d_interval (a := -M) (b := M)
      (u := fun t1 => K (x - vec2 t0 t1)) (u' := fun t1 => -dK (x - vec2 t0 t1))
      (v := fun t1 => g (vec2 t0 t1)) (v' := fun t1 => dg (vec2 t0 t1))
      (fun t1 _ => by
        have hfn : (fun s => K (x - vec2 t0 s)) = fun s => K ((x - vec2 t0 t1) + (t1 - s) • stdBasis2 1) := by
          funext s; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rw [hfn]
        have hf0 : HasDerivAt (fun r : ℝ => K ((x - vec2 t0 t1) + r • stdBasis2 1)) (dK (x - vec2 t0 t1)) (t1 - t1) := by
          rw [sub_self]; exact hK_deriv (x - vec2 t0 t1)
        have hlin : HasDerivAt (fun s : ℝ => t1 - s) (-1) t1 :=
          ((hasDerivAt_id' t1).const_sub t1).congr_deriv (by ring)
        exact (hf0.comp t1 hlin).congr_deriv (by ring))
      (fun t1 _ => hasDerivAt_shift_zero (by
        have hd : HasDerivAt (fun s : ℝ => g (vec2 t0 t1 + s • stdBasis2 1)) (dg (vec2 t0 t1)) 0 := hg_deriv (vec2 t0 t1)
        have hfn : (fun r => g (vec2 t0 t1 + r • stdBasis2 1)) = fun r => g (vec2 t0 (t1 + r)) := by
          funext r; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rwa [hfn] at hd))
      (((hdK_c.comp (continuous_const.sub (hvec_y t0))).neg).intervalIntegrable _ _)
      ((hdg_c.comp (hvec_y t0)).intervalIntegrable _ _)
      (hK_c.comp (continuous_const.sub (hvec_y t0))).continuousOn
      (hg_c.comp (hvec_y t0)).continuousOn
    rw [(hK_bdry_1 t0).1, (hK_bdry_1 t0).2] at hibp
    simp only [zero_mul, sub_zero, zero_sub, neg_mul, intervalIntegral.integral_neg, neg_neg] at hibp
    exact hibp.symm

/-- Convolution shift-difference `L¹` bound: `∫ |mol2D R * g - g| ≤ R * (∫ |∂₀ g| + ∫ |∂₁ g|)`. -/
theorem conv2D_mol2D_sub_L1_le {g d0 d1 : (Fin 2 → ℝ) → ℝ} {R B : ℝ}
    (hR : 0 < R) (hB : 0 < B)
    (hg_c : Continuous g) (hd0_c : Continuous d0) (hd1_c : Continuous d1)
    (hg_supp : ∀ y, B ≤ max |y 0| |y 1| → g y = 0)
    (hd0_supp : ∀ y, B ≤ max |y 0| |y 1| → d0 y = 0)
    (hd1_supp : ∀ y, B ≤ max |y 0| |y 1| → d1 y = 0)
    (hd0 : ∀ y, HasDerivAt (fun s : ℝ => g (y + s • stdBasis2 0)) (d0 y) 0)
    (hd1 : ∀ y, HasDerivAt (fun s : ℝ => g (y + s • stdBasis2 1)) (d1 y) 0) :
    ∫ x : Fin 2 → ℝ, |conv2D (mol2D R) g x - g x| ≤
      R * ((∫ y : Fin 2 → ℝ, |d0 y|) + (∫ y : Fin 2 → ℝ, |d1 y|)) := by
  have hg_int : Integrable g volume := by
    refine hg_c.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_univ_pi fun _ => isCompact_Icc (a := -B) (b := B)) fun y hy => ?_)
    by_contra hnot; apply hy; apply hg_supp
    simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hnot
    rcases hnot with ⟨i, hi⟩
    fin_cases i
    · dsimp only at hi
      exact le_trans (by rcases hi with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_left _ _)
    · dsimp only at hi
      exact le_trans (by rcases hi with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_right _ _)
  have hmol_int : Integrable (mol2D R) volume := by
    refine (mol2D_continuous R).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_univ_pi fun _ => isCompact_Icc (a := -R) (b := R)) fun z hz => ?_)
    by_contra hnot; apply hz
    simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hnot
    rcases hnot with ⟨i, hi⟩
    refine mol2D_zero_of_normSq_ge hR ?_
    fin_cases i
    · change z 0 < -R ∨ R < z 0 at hi; rcases hi with h | h <;> nlinarith only [h, hR, sq_nonneg (z 1)]
    · change z 1 < -R ∨ R < z 1 at hi; rcases hi with h | h <;> nlinarith only [h, hR, sq_nonneg (z 0)]
  have hbd_box : ∀ (f : (Fin 2 → ℝ) → ℝ), Continuous f → (∀ y, B ≤ max |y 0| |y 1| → f y = 0) →
      ∃ M : ℝ, 0 ≤ M ∧ ∀ y, |f y| ≤ M := fun f hfc hfs => by
    rcases (isCompact_univ_pi (fun _ : Fin 2 => isCompact_Icc (a := -B) (b := B))).exists_bound_of_continuousOn hfc.continuousOn with ⟨M, hM⟩
    refine ⟨max M 0, le_max_right _ _, fun y => ?_⟩
    by_cases hy : y ∈ Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-B) B
    · have hMy : |f y| ≤ M := by simpa [Real.norm_eq_abs] using hM y hy
      exact hMy.trans (le_max_left _ _)
    · simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hy
      rcases hy with ⟨i, hi⟩
      have hmx : B ≤ max |y 0| |y 1| := by
        fin_cases i
        · dsimp only at hi
          exact le_trans (by rcases hi with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_left _ _)
        · dsimp only at hi
          exact le_trans (by rcases hi with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_right _ _)
      rw [hfs y hmx, abs_zero]; exact le_max_right _ _
  rcases hbd_box g hg_c hg_supp with ⟨M_g, hMg_nn, hMg⟩
  rcases hbd_box d0 hd0_c hd0_supp with ⟨M0, _, hM0⟩
  rcases hbd_box d1 hd1_c hd1_supp with ⟨M1, _, hM1⟩
  have hmol_bd : ∀ z, |mol2D R z| ≤ 7 / (Real.pi * R ^ 2) := fun z => by
    rw [abs_of_nonneg (mol2D_nonneg hR z)]; exact mol2D_le hR z
  have hconv_int := (conv2D_props_compact hR hB (by positivity) hMg_nn (mol2D_continuous R)
    (fun z hz => mol2D_zero_of_normSq_ge hR hz) hmol_bd hmol_int hg_c hg_supp hMg).2.2.2.1
  have hdiff_pt : ∀ x z : Fin 2 → ℝ, |g (x - z) - g x| ≤
      |z 0| * (∫ t in (0 : ℝ)..1, |d0 (vec2 (x 0 - t * z 0) (x 1))|) +
      |z 1| * (∫ t in (0 : ℝ)..1, |d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))|) := fun x z => by
    have hx_eq : vec2 (x 0) (x 1) = x := by ext i; fin_cases i <;> rfl
    have hxz_eq : vec2 (x 0 - z 0) (x 1 - z 1) = x - z := by ext i; fin_cases i <;> simp [vec2]
    let m : Fin 2 → ℝ := vec2 (x 0 - z 0) (x 1)
    have hftc0 : g m - g x = ∫ t in (0 : ℝ)..1, (-z 0) * d0 (vec2 (x 0 - t * z 0) (x 1)) := by
      have hd : ∀ t ∈ Set.uIcc (0 : ℝ) 1,
          HasDerivAt (fun s => g (vec2 (x 0 - s * z 0) (x 1))) ((-z 0) * d0 (vec2 (x 0 - t * z 0) (x 1))) t := fun t _ => by
        have hfn : (fun s => g (vec2 (x 0 - s * z 0) (x 1))) =
            fun s => g (vec2 (x 0 - t * z 0) (x 1) + (-(s - t) * z 0) • stdBasis2 0) := by
          funext s; congr 1; ext i; fin_cases i
          · simp [vec2, stdBasis2]; ring
          · simp [vec2, stdBasis2]
        rw [hfn]
        have h0 : -(t - t) * z 0 = 0 := by ring
        have hlin : HasDerivAt (fun s : ℝ => -(s - t) * z 0) (-z 0) t :=
          (((hasDerivAt_id' t).sub_const t).neg.mul_const (z 0)).congr_deriv (by ring)
        have hc := (h0.symm ▸ hd0 (vec2 (x 0 - t * z 0) (x 1))).comp t hlin
        exact hc.congr_deriv (by ring)
      have hint0 : IntervalIntegrable (fun t => (-z 0) * d0 (vec2 (x 0 - t * z 0) (x 1))) volume 0 1 :=
        (continuous_const.mul (hd0_c.comp (continuous_pi fun i : Fin 2 => by
          fin_cases i
          · exact continuous_const.sub (continuous_id.mul continuous_const)
          · exact continuous_const))).intervalIntegrable 0 1
      have h := intervalIntegral.integral_eq_sub_of_hasDerivAt hd hint0
      simp only [one_mul, zero_mul, sub_zero, hx_eq] at h
      exact h.symm
    have hftc1 : g (x - z) - g m = ∫ t in (0 : ℝ)..1, (-z 1) * d1 (vec2 (x 0 - z 0) (x 1 - t * z 1)) := by
      have hd : ∀ t ∈ Set.uIcc (0 : ℝ) 1,
          HasDerivAt (fun s => g (vec2 (x 0 - z 0) (x 1 - s * z 1))) ((-z 1) * d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))) t := fun t _ => by
        have hfn : (fun s => g (vec2 (x 0 - z 0) (x 1 - s * z 1))) =
            fun s => g (vec2 (x 0 - z 0) (x 1 - t * z 1) + (-(s - t) * z 1) • stdBasis2 1) := by
          funext s; congr 1; ext i; fin_cases i
          · simp [vec2, stdBasis2]
          · simp [vec2, stdBasis2]; ring
        rw [hfn]
        have h0 : -(t - t) * z 1 = 0 := by ring
        have hlin : HasDerivAt (fun s : ℝ => -(s - t) * z 1) (-z 1) t :=
          (((hasDerivAt_id' t).sub_const t).neg.mul_const (z 1)).congr_deriv (by ring)
        have hc := (h0.symm ▸ hd1 (vec2 (x 0 - z 0) (x 1 - t * z 1))).comp t hlin
        exact hc.congr_deriv (by ring)
      have hint1 : IntervalIntegrable (fun t => (-z 1) * d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))) volume 0 1 :=
        (continuous_const.mul (hd1_c.comp (continuous_pi fun i : Fin 2 => by
          fin_cases i
          · exact continuous_const
          · exact continuous_const.sub (continuous_id.mul continuous_const)))).intervalIntegrable 0 1
      have h := intervalIntegral.integral_eq_sub_of_hasDerivAt hd hint1
      simp only [one_mul, zero_mul, sub_zero, hxz_eq] at h
      exact h.symm
    have hb0 : |g m - g x| ≤ |z 0| * ∫ t in (0 : ℝ)..1, |d0 (vec2 (x 0 - t * z 0) (x 1))| := by
      rw [hftc0, intervalIntegral.integral_const_mul, abs_mul, abs_neg]
      exact mul_le_mul_of_nonneg_left (intervalIntegral.abs_integral_le_integral_abs zero_le_one) (abs_nonneg _)
    have hb1 : |g (x - z) - g m| ≤ |z 1| * ∫ t in (0 : ℝ)..1, |d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))| := by
      rw [hftc1, intervalIntegral.integral_const_mul, abs_mul, abs_neg]
      exact mul_le_mul_of_nonneg_left (intervalIntegral.abs_integral_le_integral_abs zero_le_one) (abs_nonneg _)
    have htri : g (x - z) - g x = (g (x - z) - g m) + (g m - g x) := by ring
    rw [htri]; linarith only [abs_add_le (g (x - z) - g m) (g m - g x), hb0, hb1]
  let Sx : Set (Fin 2 → ℝ) := Set.pi Set.univ fun _ => Set.Icc (-(B + R)) (B + R)
  let Sz : Set (Fin 2 → ℝ) := Set.pi Set.univ fun _ => Set.Icc (-R) R
  have hSx_meas : MeasurableSet Sx := MeasurableSet.univ_pi fun _ => isClosed_Icc.measurableSet
  have hSz_meas : MeasurableSet Sz := MeasurableSet.univ_pi fun _ => isClosed_Icc.measurableSet
  have hcomp_c0 : ∀ x : Fin 2 → ℝ, Continuous (fun z : Fin 2 → ℝ => ∫ t in Set.Icc (0 : ℝ) 1, |d0 (vec2 (x 0 - t * z 0) (x 1))|) := fun x =>
    continuous_of_dominated (bound := fun _ => M0)
      (fun z => (hd0_c.abs.comp (continuous_pi fun i : Fin 2 => by
        fin_cases i; exact continuous_const.sub (continuous_id.mul continuous_const); exact continuous_const)).aestronglyMeasurable)
      (fun z => Eventually.of_forall fun t => by rw [Real.norm_eq_abs, abs_abs]; exact hM0 _)
      (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
      (Eventually.of_forall fun t => hd0_c.abs.comp (continuous_pi fun i : Fin 2 => by
        fin_cases i; exact continuous_const.sub (continuous_const.mul (continuous_apply 0)); exact continuous_const))
  have hcomp_c1 : ∀ x : Fin 2 → ℝ, Continuous (fun z : Fin 2 → ℝ => ∫ t in Set.Icc (0 : ℝ) 1, |d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))|) := fun x =>
    continuous_of_dominated (bound := fun _ => M1)
      (fun z => (hd1_c.abs.comp (continuous_pi fun i : Fin 2 => by
        fin_cases i; exact continuous_const; exact continuous_const.sub (continuous_id.mul continuous_const))).aestronglyMeasurable)
      (fun z => Eventually.of_forall fun t => by rw [Real.norm_eq_abs, abs_abs]; exact hM1 _)
      (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
      (Eventually.of_forall fun t => hd1_c.abs.comp (continuous_pi fun i : Fin 2 => by
        fin_cases i; exact continuous_const.sub (continuous_apply 0); exact continuous_const.sub (continuous_const.mul (continuous_apply 1))))
  have hint_z0 : ∀ x : Fin 2 → ℝ, Integrable (fun z : Fin 2 → ℝ => mol2D R z * ∫ t in Set.Icc (0 : ℝ) 1, |d0 (vec2 (x 0 - t * z 0) (x 1))|) volume := fun x => by
    refine ((mol2D_continuous R).mul (hcomp_c0 x)).integrable_of_hasCompactSupport
      (HasCompactSupport.of_support_subset_isCompact (isCompact_univ_pi fun _ => isCompact_Icc (a := -R) (b := R)) fun z hz => ?_)
    by_contra hnot; apply hz
    simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hnot
    rcases hnot with ⟨i, hi⟩
    have hge : R ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2 := by
      fin_cases i
      · change z 0 < -R ∨ R < z 0 at hi; rcases hi with h | h <;> nlinarith only [h, hR, sq_nonneg (z 1)]
      · change z 1 < -R ∨ R < z 1 at hi; rcases hi with h | h <;> nlinarith only [h, hR, sq_nonneg (z 0)]
    change mol2D R z * _ = 0
    rw [mol2D_zero_of_normSq_ge hR hge, zero_mul]
  have hint_z1 : ∀ x : Fin 2 → ℝ, Integrable (fun z : Fin 2 → ℝ => mol2D R z * ∫ t in Set.Icc (0 : ℝ) 1, |d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))|) volume := fun x => by
    refine ((mol2D_continuous R).mul (hcomp_c1 x)).integrable_of_hasCompactSupport
      (HasCompactSupport.of_support_subset_isCompact (isCompact_univ_pi fun _ => isCompact_Icc (a := -R) (b := R)) fun z hz => ?_)
    by_contra hnot; apply hz
    simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hnot
    rcases hnot with ⟨i, hi⟩
    have hge : R ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2 := by
      fin_cases i
      · change z 0 < -R ∨ R < z 0 at hi; rcases hi with h | h <;> nlinarith only [h, hR, sq_nonneg (z 1)]
      · change z 1 < -R ∨ R < z 1 at hi; rcases hi with h | h <;> nlinarith only [h, hR, sq_nonneg (z 0)]
    change mol2D R z * _ = 0
    rw [mol2D_zero_of_normSq_ge hR hge, zero_mul]
  have hpt_x : ∀ x : Fin 2 → ℝ, |conv2D (mol2D R) g x - g x| ≤
      R * ((∫ z : Fin 2 → ℝ, mol2D R z * ∫ t in Set.Icc (0 : ℝ) 1, |d0 (vec2 (x 0 - t * z 0) (x 1))|) +
           (∫ z : Fin 2 → ℝ, mol2D R z * ∫ t in Set.Icc (0 : ℝ) 1, |d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))|)) := fun x => by
    have hgx_eq : g x = ∫ z : Fin 2 → ℝ, mol2D R z * g x := by rw [integral_mul_const, integral_mol2D hR, one_mul]
    have hi_mg : Integrable (fun z : Fin 2 → ℝ => mol2D R z * g (x - z)) volume :=
      (hmol_int.abs.mul_const M_g).mono'
        ((mol2D_continuous R).mul (hg_c.comp (continuous_const.sub continuous_id))).aestronglyMeasurable
        (Eventually.of_forall fun z => by
          rw [Real.norm_eq_abs, abs_mul]
          exact mul_le_mul_of_nonneg_left (hMg _) (abs_nonneg _))
    have hi_gx : Integrable (fun z : Fin 2 → ℝ => mol2D R z * g x) volume := hmol_int.mul_const (g x)
    rw [conv2D_eq_sub, hgx_eq, ← integral_sub hi_mg hi_gx]
    have hsub_eq : ∀ z, mol2D R z * g (x - z) - mol2D R z * g x = mol2D R z * (g (x - z) - g x) := fun _ => by ring
    simp_rw [hsub_eq]
    rw [← integral_add (hint_z0 x) (hint_z1 x), ← integral_const_mul]
    calc |∫ z : Fin 2 → ℝ, mol2D R z * (g (x - z) - g x)|
        ≤ ∫ z : Fin 2 → ℝ, |mol2D R z * (g (x - z) - g x)| := abs_integral_le_integral_abs
      _ ≤ ∫ z : Fin 2 → ℝ, R * (mol2D R z * (∫ t in Set.Icc (0 : ℝ) 1, |d0 (vec2 (x 0 - t * z 0) (x 1))|) +
            mol2D R z * (∫ t in Set.Icc (0 : ℝ) 1, |d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))|)) := by
          refine integral_mono_of_nonneg (Eventually.of_forall fun _ => abs_nonneg _)
            (((hint_z0 x).add (hint_z1 x)).const_mul R) (Eventually.of_forall fun z => ?_)
          dsimp only
          by_cases hz : R ^ 2 ≤ z 0 ^ 2 + z 1 ^ 2
          · rw [mol2D_zero_of_normSq_ge hR hz, zero_mul, abs_zero, zero_mul, zero_mul, add_zero, mul_zero]
          · push Not at hz
            have hz0 : |z 0| ≤ R := by
              have hsq : z 0 ^ 2 ≤ R ^ 2 := by nlinarith only [hz, sq_nonneg (z 1)]
              rw [← sq_abs (z 0)] at hsq; nlinarith only [hsq, abs_nonneg (z 0), hR]
            have hz1 : |z 1| ≤ R := by
              have hsq : z 1 ^ 2 ≤ R ^ 2 := by nlinarith only [hz, sq_nonneg (z 0)]
              rw [← sq_abs (z 1)] at hsq; nlinarith only [hsq, abs_nonneg (z 1), hR]
            rw [abs_mul, abs_of_nonneg (mol2D_nonneg hR z)]
            have hd := hdiff_pt x z
            simp_rw [intervalIntegral.integral_of_le zero_le_one, ← integral_Icc_eq_integral_Ioc] at hd
            have h0nn : 0 ≤ ∫ t in Set.Icc (0 : ℝ) 1, |d0 (vec2 (x 0 - t * z 0) (x 1))| :=
              setIntegral_nonneg isClosed_Icc.measurableSet fun _ _ => abs_nonneg _
            have h1nn : 0 ≤ ∫ t in Set.Icc (0 : ℝ) 1, |d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))| :=
              setIntegral_nonneg isClosed_Icc.measurableSet fun _ _ => abs_nonneg _
            have hbd : |g (x - z) - g x| ≤ R * ((∫ t in Set.Icc (0 : ℝ) 1, |d0 (vec2 (x 0 - t * z 0) (x 1))|) +
                (∫ t in Set.Icc (0 : ℝ) 1, |d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))|)) := by nlinarith only [hd, hz0, hz1, h0nn, h1nn]
            have := mul_le_mul_of_nonneg_left hbd (mol2D_nonneg hR z)
            linarith only [this]
  have hF0_int : Integrable (fun p : (Fin 2 → ℝ) × ((Fin 2 → ℝ) × ℝ) =>
      mol2D R p.2.1 * |d0 (vec2 (p.1 0 - p.2.2 * p.2.1 0) (p.1 1))|)
      (volume.prod (volume.prod (volume.restrict (Set.Icc (0 : ℝ) 1)))) := by
    have hcont : Continuous (fun p : (Fin 2 → ℝ) × ((Fin 2 → ℝ) × ℝ) =>
        mol2D R p.2.1 * |d0 (vec2 (p.1 0 - p.2.2 * p.2.1 0) (p.1 1))|) :=
      ((mol2D_continuous R).comp (continuous_fst.comp continuous_snd)).mul
        (hd0_c.abs.comp (continuous_pi fun i : Fin 2 => by
          fin_cases i
          · exact (continuous_apply 0 |>.comp continuous_fst).sub
              ((continuous_snd.comp continuous_snd).mul (continuous_apply 0 |>.comp (continuous_fst.comp continuous_snd)))
          · exact continuous_apply 1 |>.comp continuous_fst))
    have hcomp := (isCompact_univ_pi fun _ : Fin 2 => isCompact_Icc (a := -(B + R)) (b := B + R)).prod
      ((isCompact_univ_pi fun _ : Fin 2 => isCompact_Icc (a := -R) (b := R)).prod (isCompact_Icc (a := (0 : ℝ)) (b := 1)))
    refine (hcont.continuousOn.integrableOn_compact hcomp).integrable_indicator (hSx_meas.prod (hSz_meas.prod isClosed_Icc.measurableSet)) |>.congr ?_
    filter_upwards [Measure.quasiMeasurePreserving_snd.ae (Measure.quasiMeasurePreserving_snd.ae (ae_restrict_mem isClosed_Icc.measurableSet))] with p hp_t
    by_cases hmem : p ∈ Sx ×ˢ (Sz ×ˢ Set.Icc (0 : ℝ) 1)
    · rw [Set.indicator_of_mem hmem]
    · rw [Set.indicator_of_notMem hmem]
      by_cases hz : R ^ 2 ≤ p.2.1 0 ^ 2 + p.2.1 1 ^ 2
      · rw [mol2D_zero_of_normSq_ge hR hz, zero_mul]
      · push Not at hz
        have hz0 : |p.2.1 0| ≤ R := by
          have hsq : p.2.1 0 ^ 2 ≤ R ^ 2 := by nlinarith only [hz, sq_nonneg (p.2.1 1)]
          rw [← sq_abs (p.2.1 0)] at hsq; nlinarith only [hsq, abs_nonneg (p.2.1 0), hR]
        have hz1 : |p.2.1 1| ≤ R := by
          have hsq : p.2.1 1 ^ 2 ≤ R ^ 2 := by nlinarith only [hz, sq_nonneg (p.2.1 0)]
          rw [← sq_abs (p.2.1 1)] at hsq; nlinarith only [hsq, abs_nonneg (p.2.1 1), hR]
        have hpz : p.2.1 ∈ Sz := fun i _ => by fin_cases i; exact abs_le.mp hz0; exact abs_le.mp hz1
        have hpx : p.1 ∉ Sx := fun hx => hmem ⟨hx, hpz, hp_t⟩
        dsimp only [Sx] at hpx
        simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hpx
        rcases hpx with ⟨i, hi⟩
        have ht0 : |p.2.2 * p.2.1 0| ≤ R := by rw [abs_mul, abs_of_nonneg hp_t.1]; nlinarith only [hp_t.2, hz0, abs_nonneg (p.2.1 0), hR]
        have hmx : B ≤ max |vec2 (p.1 0 - p.2.2 * p.2.1 0) (p.1 1) 0| |vec2 (p.1 0 - p.2.2 * p.2.1 0) (p.1 1) 1| := by
          simp only [vec2_zero, vec2_one]
          fin_cases i
          · change p.1 0 < -(B + R) ∨ B + R < p.1 0 at hi
            rcases hi with h | h
            · exact le_trans (by linarith only [h, (abs_le.mp ht0).1, neg_le_abs (p.1 0 - p.2.2 * p.2.1 0)]) (le_max_left _ _)
            · exact le_trans (by linarith only [h, (abs_le.mp ht0).2, le_abs_self (p.1 0 - p.2.2 * p.2.1 0)]) (le_max_left _ _)
          · change p.1 1 < -(B + R) ∨ B + R < p.1 1 at hi
            rcases hi with h | h
            · exact le_trans (by linarith only [h, hR, neg_le_abs (p.1 1)]) (le_max_right _ _)
            · exact le_trans (by linarith only [h, hR, le_abs_self (p.1 1)]) (le_max_right _ _)
        rw [hd0_supp _ hmx, abs_zero, mul_zero]
  have hF1_int : Integrable (fun p : (Fin 2 → ℝ) × ((Fin 2 → ℝ) × ℝ) =>
      mol2D R p.2.1 * |d1 (vec2 (p.1 0 - p.2.1 0) (p.1 1 - p.2.2 * p.2.1 1))|)
      (volume.prod (volume.prod (volume.restrict (Set.Icc (0 : ℝ) 1)))) := by
    have hcont : Continuous (fun p : (Fin 2 → ℝ) × ((Fin 2 → ℝ) × ℝ) =>
        mol2D R p.2.1 * |d1 (vec2 (p.1 0 - p.2.1 0) (p.1 1 - p.2.2 * p.2.1 1))|) :=
      ((mol2D_continuous R).comp (continuous_fst.comp continuous_snd)).mul
        (hd1_c.abs.comp (continuous_pi fun i : Fin 2 => by
          fin_cases i
          · exact (continuous_apply 0 |>.comp continuous_fst).sub (continuous_apply 0 |>.comp (continuous_fst.comp continuous_snd))
          · exact (continuous_apply 1 |>.comp continuous_fst).sub
              ((continuous_snd.comp continuous_snd).mul (continuous_apply 1 |>.comp (continuous_fst.comp continuous_snd)))))
    have hcomp := (isCompact_univ_pi fun _ : Fin 2 => isCompact_Icc (a := -(B + R)) (b := B + R)).prod
      ((isCompact_univ_pi fun _ : Fin 2 => isCompact_Icc (a := -R) (b := R)).prod (isCompact_Icc (a := (0 : ℝ)) (b := 1)))
    refine (hcont.continuousOn.integrableOn_compact hcomp).integrable_indicator (hSx_meas.prod (hSz_meas.prod isClosed_Icc.measurableSet)) |>.congr ?_
    filter_upwards [Measure.quasiMeasurePreserving_snd.ae (Measure.quasiMeasurePreserving_snd.ae (ae_restrict_mem isClosed_Icc.measurableSet))] with p hp_t
    by_cases hmem : p ∈ Sx ×ˢ (Sz ×ˢ Set.Icc (0 : ℝ) 1)
    · rw [Set.indicator_of_mem hmem]
    · rw [Set.indicator_of_notMem hmem]
      by_cases hz : R ^ 2 ≤ p.2.1 0 ^ 2 + p.2.1 1 ^ 2
      · rw [mol2D_zero_of_normSq_ge hR hz, zero_mul]
      · push Not at hz
        have hz0 : |p.2.1 0| ≤ R := by
          have hsq : p.2.1 0 ^ 2 ≤ R ^ 2 := by nlinarith only [hz, sq_nonneg (p.2.1 1)]
          rw [← sq_abs (p.2.1 0)] at hsq; nlinarith only [hsq, abs_nonneg (p.2.1 0), hR]
        have hz1 : |p.2.1 1| ≤ R := by
          have hsq : p.2.1 1 ^ 2 ≤ R ^ 2 := by nlinarith only [hz, sq_nonneg (p.2.1 0)]
          rw [← sq_abs (p.2.1 1)] at hsq; nlinarith only [hsq, abs_nonneg (p.2.1 1), hR]
        have hpz : p.2.1 ∈ Sz := fun i _ => by fin_cases i; exact abs_le.mp hz0; exact abs_le.mp hz1
        have hpx : p.1 ∉ Sx := fun hx => hmem ⟨hx, hpz, hp_t⟩
        dsimp only [Sx] at hpx
        simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hpx
        rcases hpx with ⟨i, hi⟩
        have ht1 : |p.2.2 * p.2.1 1| ≤ R := by rw [abs_mul, abs_of_nonneg hp_t.1]; nlinarith only [hp_t.2, hz1, abs_nonneg (p.2.1 1), hR]
        have hmx : B ≤ max |vec2 (p.1 0 - p.2.1 0) (p.1 1 - p.2.2 * p.2.1 1) 0|
            |vec2 (p.1 0 - p.2.1 0) (p.1 1 - p.2.2 * p.2.1 1) 1| := by
          simp only [vec2_zero, vec2_one]
          fin_cases i
          · change p.1 0 < -(B + R) ∨ B + R < p.1 0 at hi
            rcases hi with h | h
            · exact le_trans (by linarith only [h, (abs_le.mp hz0).1, neg_le_abs (p.1 0 - p.2.1 0)]) (le_max_left _ _)
            · exact le_trans (by linarith only [h, (abs_le.mp hz0).2, le_abs_self (p.1 0 - p.2.1 0)]) (le_max_left _ _)
          · change p.1 1 < -(B + R) ∨ B + R < p.1 1 at hi
            rcases hi with h | h
            · exact le_trans (by linarith only [h, (abs_le.mp ht1).1, neg_le_abs (p.1 1 - p.2.2 * p.2.1 1)]) (le_max_right _ _)
            · exact le_trans (by linarith only [h, (abs_le.mp ht1).2, le_abs_self (p.1 1 - p.2.2 * p.2.1 1)]) (le_max_right _ _)
        rw [hd1_supp _ hmx, abs_zero, mul_zero]
  have hq0_eq : ∀ x : Fin 2 → ℝ, (∫ z : Fin 2 → ℝ, mol2D R z * ∫ t in Set.Icc (0 : ℝ) 1, |d0 (vec2 (x 0 - t * z 0) (x 1))|) =
      ∫ q : (Fin 2 → ℝ) × ℝ, mol2D R q.1 * |d0 (vec2 (x 0 - q.2 * q.1 0) (x 1))| ∂(volume.prod (volume.restrict (Set.Icc (0 : ℝ) 1))) := fun x => by
    have hx_int : Integrable (fun q : (Fin 2 → ℝ) × ℝ => mol2D R q.1 * |d0 (vec2 (x 0 - q.2 * q.1 0) (x 1))|)
        (volume.prod (volume.restrict (Set.Icc (0 : ℝ) 1))) := by
      have hcont : Continuous (fun q : (Fin 2 → ℝ) × ℝ => mol2D R q.1 * |d0 (vec2 (x 0 - q.2 * q.1 0) (x 1))|) :=
        ((mol2D_continuous R).comp continuous_fst).mul (hd0_c.abs.comp (continuous_pi fun i : Fin 2 => by
          fin_cases i
          · exact continuous_const.sub (continuous_snd.mul (continuous_apply 0 |>.comp continuous_fst))
          · exact continuous_const))
      refine (hcont.continuousOn.integrableOn_compact ((isCompact_univ_pi fun _ => isCompact_Icc (a := -R) (b := R)).prod (isCompact_Icc (a := (0 : ℝ)) (b := 1)))).integrable_indicator
        (hSz_meas.prod isClosed_Icc.measurableSet) |>.congr ?_
      filter_upwards [Measure.quasiMeasurePreserving_snd.ae (ae_restrict_mem isClosed_Icc.measurableSet)] with q hqt
      by_cases hm : q ∈ Sz ×ˢ Set.Icc (0 : ℝ) 1
      · rw [Set.indicator_of_mem hm]
      · rw [Set.indicator_of_notMem hm]
        have hnz : q.1 ∉ Sz := fun h => hm ⟨h, hqt⟩
        dsimp only [Sz] at hnz
        simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hnz
        rcases hnz with ⟨i, hi⟩
        have hge : R ^ 2 ≤ q.1 0 ^ 2 + q.1 1 ^ 2 := by
          fin_cases i
          · change q.1 0 < -R ∨ R < q.1 0 at hi; rcases hi with h | h <;> nlinarith only [h, hR, sq_nonneg (q.1 1)]
          · change q.1 1 < -R ∨ R < q.1 1 at hi; rcases hi with h | h <;> nlinarith only [h, hR, sq_nonneg (q.1 0)]
        rw [mol2D_zero_of_normSq_ge hR hge, zero_mul]
    rw [integral_prod _ hx_int]; congr 1; funext z; dsimp only; rw [integral_const_mul]
  have hq1_eq : ∀ x : Fin 2 → ℝ, (∫ z : Fin 2 → ℝ, mol2D R z * ∫ t in Set.Icc (0 : ℝ) 1, |d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))|) =
      ∫ q : (Fin 2 → ℝ) × ℝ, mol2D R q.1 * |d1 (vec2 (x 0 - q.1 0) (x 1 - q.2 * q.1 1))| ∂(volume.prod (volume.restrict (Set.Icc (0 : ℝ) 1))) := fun x => by
    have hx_int : Integrable (fun q : (Fin 2 → ℝ) × ℝ => mol2D R q.1 * |d1 (vec2 (x 0 - q.1 0) (x 1 - q.2 * q.1 1))|)
        (volume.prod (volume.restrict (Set.Icc (0 : ℝ) 1))) := by
      have hcont : Continuous (fun q : (Fin 2 → ℝ) × ℝ => mol2D R q.1 * |d1 (vec2 (x 0 - q.1 0) (x 1 - q.2 * q.1 1))|) :=
        ((mol2D_continuous R).comp continuous_fst).mul (hd1_c.abs.comp (continuous_pi fun i : Fin 2 => by
          fin_cases i
          · exact continuous_const.sub (continuous_apply 0 |>.comp continuous_fst)
          · exact continuous_const.sub (continuous_snd.mul (continuous_apply 1 |>.comp continuous_fst))))
      refine (hcont.continuousOn.integrableOn_compact ((isCompact_univ_pi fun _ => isCompact_Icc (a := -R) (b := R)).prod (isCompact_Icc (a := (0 : ℝ)) (b := 1)))).integrable_indicator
        (hSz_meas.prod isClosed_Icc.measurableSet) |>.congr ?_
      filter_upwards [Measure.quasiMeasurePreserving_snd.ae (ae_restrict_mem isClosed_Icc.measurableSet)] with q hqt
      by_cases hm : q ∈ Sz ×ˢ Set.Icc (0 : ℝ) 1
      · rw [Set.indicator_of_mem hm]
      · rw [Set.indicator_of_notMem hm]
        have hnz : q.1 ∉ Sz := fun h => hm ⟨h, hqt⟩
        dsimp only [Sz] at hnz
        simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hnz
        rcases hnz with ⟨i, hi⟩
        have hge : R ^ 2 ≤ q.1 0 ^ 2 + q.1 1 ^ 2 := by
          fin_cases i
          · change q.1 0 < -R ∨ R < q.1 0 at hi; rcases hi with h | h <;> nlinarith only [h, hR, sq_nonneg (q.1 1)]
          · change q.1 1 < -R ∨ R < q.1 1 at hi; rcases hi with h | h <;> nlinarith only [h, hR, sq_nonneg (q.1 0)]
        rw [mol2D_zero_of_normSq_ge hR hge, zero_mul]
    rw [integral_prod _ hx_int]; congr 1; funext z; dsimp only; rw [integral_const_mul]
  have hI0_eval : ∫ x : Fin 2 → ℝ, ∫ z : Fin 2 → ℝ, mol2D R z * ∫ t in Set.Icc (0 : ℝ) 1, |d0 (vec2 (x 0 - t * z 0) (x 1))| =
      ∫ y : Fin 2 → ℝ, |d0 y| := by
    simp_rw [hq0_eq]
    rw [integral_integral_swap hF0_int]
    have hinner : ∀ q : (Fin 2 → ℝ) × ℝ,
        ∫ x : Fin 2 → ℝ, mol2D R q.1 * |d0 (vec2 (x 0 - q.2 * q.1 0) (x 1))| =
        mol2D R q.1 * ∫ y : Fin 2 → ℝ, |d0 y| := fun q => by
      rw [integral_const_mul]
      have hshift : (fun x : Fin 2 → ℝ => |d0 (vec2 (x 0 - q.2 * q.1 0) (x 1))|) =
          fun x => |d0 (x - vec2 (q.2 * q.1 0) 0)| := by
        funext x; congr 2; ext i; fin_cases i <;> simp [vec2]
      rw [hshift, integral_sub_right_eq_self (μ := volume) (fun y => |d0 y|) _]
    simp_rw [hinner]
    rw [integral_prod_mul (f := fun z : Fin 2 → ℝ => mol2D R z) (g := fun _ : ℝ => ∫ y : Fin 2 → ℝ, |d0 y|),
      integral_mol2D hR, one_mul, setIntegral_const, Measure.real, Real.volume_Icc,
      sub_zero, ENNReal.toReal_ofReal zero_le_one, smul_eq_mul, one_mul]
  have hI1_eval : ∫ x : Fin 2 → ℝ, ∫ z : Fin 2 → ℝ, mol2D R z * ∫ t in Set.Icc (0 : ℝ) 1, |d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))| =
      ∫ y : Fin 2 → ℝ, |d1 y| := by
    simp_rw [hq1_eq]
    rw [integral_integral_swap hF1_int]
    have hinner : ∀ q : (Fin 2 → ℝ) × ℝ,
        ∫ x : Fin 2 → ℝ, mol2D R q.1 * |d1 (vec2 (x 0 - q.1 0) (x 1 - q.2 * q.1 1))| =
        mol2D R q.1 * ∫ y : Fin 2 → ℝ, |d1 y| := fun q => by
      rw [integral_const_mul]
      have hshift : (fun x : Fin 2 → ℝ => |d1 (vec2 (x 0 - q.1 0) (x 1 - q.2 * q.1 1))|) =
          fun x => |d1 (x - vec2 (q.1 0) (q.2 * q.1 1))| := by
        funext x; congr 2; ext i; fin_cases i <;> simp [vec2]
      rw [hshift, integral_sub_right_eq_self (μ := volume) (fun y => |d1 y|) _]
    simp_rw [hinner]
    rw [integral_prod_mul (f := fun z : Fin 2 → ℝ => mol2D R z) (g := fun _ : ℝ => ∫ y : Fin 2 → ℝ, |d1 y|),
      integral_mol2D hR, one_mul, setIntegral_const, Measure.real, Real.volume_Icc,
      sub_zero, ENNReal.toReal_ofReal zero_le_one, smul_eq_mul, one_mul]
  have hL0_int : Integrable (fun x : Fin 2 → ℝ => ∫ z : Fin 2 → ℝ, mol2D R z *
      ∫ t in Set.Icc (0 : ℝ) 1, |d0 (vec2 (x 0 - t * z 0) (x 1))|) volume :=
    hF0_int.integral_prod_left.congr (Eventually.of_forall fun x => (hq0_eq x).symm)
  have hL1_int : Integrable (fun x : Fin 2 → ℝ => ∫ z : Fin 2 → ℝ, mol2D R z *
      ∫ t in Set.Icc (0 : ℝ) 1, |d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))|) volume :=
    hF1_int.integral_prod_left.congr (Eventually.of_forall fun x => (hq1_eq x).symm)
  calc ∫ x : Fin 2 → ℝ, |conv2D (mol2D R) g x - g x|
      ≤ ∫ x : Fin 2 → ℝ, R * ((∫ z : Fin 2 → ℝ, mol2D R z * ∫ t in Set.Icc (0 : ℝ) 1, |d0 (vec2 (x 0 - t * z 0) (x 1))|) +
          (∫ z : Fin 2 → ℝ, mol2D R z * ∫ t in Set.Icc (0 : ℝ) 1, |d1 (vec2 (x 0 - z 0) (x 1 - t * z 1))|)) :=
        integral_mono (hconv_int.sub hg_int).abs ((hL0_int.add hL1_int).const_mul R) hpt_x
    _ = R * ((∫ y : Fin 2 → ℝ, |d0 y|) + (∫ y : Fin 2 → ℝ, |d1 y|)) := by
        rw [integral_const_mul, integral_add hL0_int hL1_int, hI0_eval, hI1_eval]

/-! ## Section 2: Homothety, Second-Order `L¹` Poincaré, and Radial Contraction on Unit Squares -/

/-- Directional derivative along a segment `(1 - s) • a + s • b` for a `C¹` function on `ℝ²`. -/
theorem hasDerivAt_segment_2D {f f0 f1 : (Fin 2 → ℝ) → ℝ}
    (_hf0c : Continuous f0) (hf1c : Continuous f1)
    (hf0 : ∀ z, HasDerivAt (fun s : ℝ => f (z + s • stdBasis2 0)) (f0 z) 0)
    (hf1 : ∀ z, HasDerivAt (fun s : ℝ => f (z + s • stdBasis2 1)) (f1 z) 0)
    (a b : Fin 2 → ℝ) (t : ℝ) :
    HasDerivAt (fun s : ℝ => f ((1 - s) • a + s • b))
      ((b 0 - a 0) * f0 ((1 - t) • a + t • b) + (b 1 - a 1) * f1 ((1 - t) • a + t • b)) t := by
  let p : Fin 2 → ℝ := (1 - t) • a + t • b
  let v : Fin 2 → ℝ := b - a
  have hfn : (fun s : ℝ => f ((1 - s) • a + s • b)) = fun s => f (p + (s - t) • v) := by
    funext s; congr 1; ext i; simp [p, v]; ring
  rw [hfn]
  have hder0 : HasDerivAt (fun h : ℝ => f (p + (h * v 0) • stdBasis2 0)) (v 0 * f0 p) 0 := by
    have hf0_0 : HasDerivAt (fun r : ℝ => f (p + r • stdBasis2 0)) (f0 p) ((0 : ℝ) * v 0) := by
      rw [zero_mul]; exact hf0 p
    have hlin : HasDerivAt (fun h : ℝ => h * v 0) (v 0) 0 := by simpa using (hasDerivAt_id' (0 : ℝ)).mul_const (v 0)
    have hc : HasDerivAt (fun h : ℝ => f (p + (h * v 0) • stdBasis2 0)) (f0 p * v 0) 0 :=
      HasDerivAt.comp (h₂ := fun r : ℝ => f (p + r • stdBasis2 0)) (h := fun h : ℝ => h * v 0) 0 hf0_0 hlin
    exact hc.congr_deriv (by ring)
  have hder_tot : HasDerivAt (fun h : ℝ => f (p + h • v)) (v 0 * f0 p + v 1 * f1 p) 0 := by
    rw [hasDerivAt_iff_tendsto_slope_zero]
    have hsplit : ∀ h : ℝ, h ≠ 0 →
        h⁻¹ • (f (p + h • v) - f p) =
          (h⁻¹ • (f (p + (h * v 0) • stdBasis2 0) - f p)) +
          (∫ u in (0 : ℝ)..1, v 1 * f1 (p + (h * v 0) • stdBasis2 0 + (u * h * v 1) • stdBasis2 1)) := fun h hh => by
      have hftc : f (p + h • v) - f (p + (h * v 0) • stdBasis2 0) =
          ∫ u in (0 : ℝ)..1, (h * v 1) * f1 (p + (h * v 0) • stdBasis2 0 + (u * h * v 1) • stdBasis2 1) := by
        have hd : ∀ u ∈ Set.uIcc (0 : ℝ) 1,
            HasDerivAt (fun s : ℝ => f (p + (h * v 0) • stdBasis2 0 + (s * h * v 1) • stdBasis2 1))
              ((h * v 1) * f1 (p + (h * v 0) • stdBasis2 0 + (u * h * v 1) • stdBasis2 1)) u := fun u _ => by
          have h1 : (fun s : ℝ => f (p + (h * v 0) • stdBasis2 0 + (s * h * v 1) • stdBasis2 1)) =
              fun s => f ((p + (h * v 0) • stdBasis2 0 + (u * h * v 1) • stdBasis2 1) + ((s - u) * (h * v 1)) • stdBasis2 1) := by
            funext s; congr 1; ext i; fin_cases i
            · simp [stdBasis2]
            · simp [stdBasis2]; ring
          rw [h1]
          have hf1_0 : HasDerivAt (fun r : ℝ => f ((p + (h * v 0) • stdBasis2 0 + (u * h * v 1) • stdBasis2 1) + r • stdBasis2 1))
              (f1 (p + (h * v 0) • stdBasis2 0 + (u * h * v 1) • stdBasis2 1)) ((u - u) * (h * v 1)) := by
            rw [sub_self, zero_mul]; exact hf1 _
          have hlin : HasDerivAt (fun s : ℝ => (s - u) * (h * v 1)) (h * v 1) u := by
            simpa using ((hasDerivAt_id' u).sub_const u).mul_const (h * v 1)
          have hc : HasDerivAt
              (fun s : ℝ => f ((p + (h * v 0) • stdBasis2 0 + (u * h * v 1) • stdBasis2 1) + ((s - u) * (h * v 1)) • stdBasis2 1))
              (f1 (p + (h * v 0) • stdBasis2 0 + (u * h * v 1) • stdBasis2 1) * (h * v 1)) u :=
            HasDerivAt.comp
              (h₂ := fun r : ℝ => f ((p + (h * v 0) • stdBasis2 0 + (u * h * v 1) • stdBasis2 1) + r • stdBasis2 1))
              (h := fun s : ℝ => (s - u) * (h * v 1)) u hf1_0 hlin
          exact hc.congr_deriv (by ring)
        have hint : IntervalIntegrable (fun u => (h * v 1) * f1 (p + (h * v 0) • stdBasis2 0 + (u * h * v 1) • stdBasis2 1)) volume 0 1 :=
          (continuous_const.mul (hf1c.comp (continuous_const.add
            (((continuous_id.mul continuous_const).mul continuous_const).smul continuous_const)))).intervalIntegrable 0 1
        have hI := intervalIntegral.integral_eq_sub_of_hasDerivAt hd hint
        have heq1 : p + (h * v 0) • stdBasis2 0 + (1 * h * v 1) • stdBasis2 1 = p + h • v := by
          ext i; fin_cases i <;> simp [stdBasis2]
        have heq0 : p + (h * v 0) • stdBasis2 0 + (0 * h * v 1) • stdBasis2 1 = p + (h * v 0) • stdBasis2 0 := by
          ext i; fin_cases i <;> simp [stdBasis2]
        rw [heq1, heq0] at hI; exact hI.symm
      rw [smul_eq_mul, smul_eq_mul,
        show f (p + h • v) - f p = (f (p + (h * v 0) • stdBasis2 0) - f p) +
          (f (p + h • v) - f (p + (h * v 0) • stdBasis2 0)) by ring,
        mul_add, hftc, intervalIntegral.integral_const_mul, ← mul_assoc,
        show h⁻¹ * (h * v 1) = v 1 by field_simp [hh],
        ← intervalIntegral.integral_const_mul]
    have hlim1 : Tendsto (fun h : ℝ => h⁻¹ • (f (p + (h * v 0) • stdBasis2 0) - f p)) (𝓝[≠] 0) (𝓝 (v 0 * f0 p)) := by
      simpa [zero_add] using hasDerivAt_iff_tendsto_slope_zero.mp hder0
    have hlim2 : Tendsto (fun h : ℝ => ∫ u in (0 : ℝ)..1, v 1 * f1 (p + (h * v 0) • stdBasis2 0 + (u * h * v 1) • stdBasis2 1))
        (𝓝[≠] 0) (𝓝 (v 1 * f1 p)) := by
      have hcont_map : Continuous (fun q : ℝ × ℝ => p + (q.1 * v 0) • stdBasis2 0 + (q.2 * q.1 * v 1) • stdBasis2 1) :=
        (continuous_const.add ((continuous_fst.mul continuous_const).smul continuous_const)).add
          (((continuous_snd.mul continuous_fst).mul continuous_const).smul continuous_const)
      rcases ((isCompact_Icc (a := (-1 : ℝ)) (b := 1)).prod (isCompact_Icc (a := (0 : ℝ)) (b := 1))).exists_bound_of_continuousOn
        (continuous_const.mul (hf1c.comp hcont_map)).continuousOn with ⟨M, hM⟩
      have hca : ContinuousAt (fun h : ℝ => ∫ u in Set.Icc (0 : ℝ) 1,
          v 1 * f1 (p + (h * v 0) • stdBasis2 0 + (u * h * v 1) • stdBasis2 1)) 0 :=
        continuousAt_of_dominated (bound := fun _ => max M 0)
          (Eventually.of_forall fun h => (continuous_const.mul (hf1c.comp (continuous_const.add
            (((continuous_id.mul continuous_const).mul continuous_const).smul continuous_const)))).aestronglyMeasurable)
          (by
            filter_upwards [Metric.ball_mem_nhds (0 : ℝ) zero_lt_one] with h hh
            filter_upwards [ae_restrict_mem isClosed_Icc.measurableSet] with u hu
            have hh' : h ∈ Set.Icc (-1 : ℝ) 1 := abs_le.mp (le_of_lt (by simpa [Real.dist_eq] using hh : |h| < 1))
            exact (hM (h, u) ⟨hh', hu⟩).trans (le_max_left _ _))
          (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
          (Eventually.of_forall fun u => (continuous_const.mul (hf1c.comp ((continuous_const.add
            ((continuous_id.mul continuous_const).smul continuous_const)).add
            (((continuous_const.mul continuous_id).mul continuous_const).smul continuous_const)))).continuousAt)
      have hval0 : (∫ u in Set.Icc (0 : ℝ) 1, v 1 * f1 (p + ((0 : ℝ) * v 0) • stdBasis2 0 + (u * 0 * v 1) • stdBasis2 1)) =
          v 1 * f1 p := by
        simp only [zero_mul, mul_zero, zero_smul, add_zero, setIntegral_const, Measure.real,
          Real.volume_Icc, sub_zero, ENNReal.toReal_ofReal zero_le_one, smul_eq_mul, one_mul]
      have ht := hca.tendsto
      rw [hval0] at ht
      refine (ht.mono_left nhdsWithin_le_nhds).congr fun h => ?_
      rw [intervalIntegral.integral_of_le zero_le_one, ← integral_Icc_eq_integral_Ioc]
    refine (hlim1.add hlim2).congr' ?_
    filter_upwards [self_mem_nhdsWithin] with h hh
    simpa only [zero_add, zero_smul, add_zero] using (hsplit h hh).symm
  have hdt : HasDerivAt (fun r : ℝ => f (p + r • v)) (v 0 * f0 p + v 1 * f1 p) (t - t) := by
    rw [sub_self]; exact hder_tot
  have hlin : HasDerivAt (fun s : ℝ => s - t) 1 t := by simpa using (hasDerivAt_id' t).sub_const t
  have hcomp : HasDerivAt (fun s : ℝ => f (p + (s - t) • v)) ((v 0 * f0 p + v 1 * f1 p) * 1) t :=
    HasDerivAt.comp (h₂ := fun r : ℝ => f (p + r • v)) (h := fun s : ℝ => s - t) t hdt hlin
  exact hcomp.congr_deriv (by simp only [v, p, Pi.sub_apply]; ring)

/-- Homothety integral bound on a rotated unit square `q`. -/
theorem setIntegral_openRegion_homothety_le (q : UnitSquare) {t : ℝ} (ht0 : 0 < t) (ht1 : t ≤ 1)
    {y : Fin 2 → ℝ} (hy : y ∈ q.openRegion) {F : (Fin 2 → ℝ) → ℝ} (hFc : Continuous F) (hFnn : ∀ z, 0 ≤ F z) :
    ∫ x in q.openRegion, F ((1 - t) • y + t • x) ≤ (1 / t ^ 2) * ∫ z in q.openRegion, F z := by
  let e := rigidEquiv q.center q.angle
  have he_mp := rigidEquiv_measurePreserving q.center q.angle
  have hpre : e ⁻¹' q.openRegion = stdOpenSquare := q.preimage_openRegion
  have hconv_pt : ∀ u : Fin 2 → ℝ,
      (1 - t) • y + t • e u = e ((1 - t) • e.symm y + t • u) := fun u => by
    have he_y : e (e.symm y) = y := e.apply_symm_apply y
    conv_lhs => rw [← he_y]
    ext i; fin_cases i <;> simp [e, rigidEquiv_apply, vec2] <;> ring
  have hL : ∫ x in q.openRegion, F ((1 - t) • y + t • x) =
      ∫ u in stdOpenSquare, F (e ((1 - t) • e.symm y + t • u)) := by
    have h := he_mp.setIntegral_preimage_emb e.measurableEmbedding (fun x => F ((1 - t) • y + t • x)) q.openRegion
    rw [hpre] at h; rw [← h]
    exact setIntegral_congr_fun (MeasurableSet.univ_pi fun _ => measurableSet_Ioo) fun u _ => by rw [hconv_pt u]
  have hR : ∫ z in q.openRegion, F z = ∫ v in stdOpenSquare, F (e v) := by
    have h := he_mp.setIntegral_preimage_emb e.measurableEmbedding F q.openRegion
    rw [hpre] at h; exact h.symm
  rw [hL, hR]
  let G : ℝ × ℝ → ℝ := fun p => F (e (vec2 p.1 p.2))
  have he_c : Continuous (fun p : ℝ × ℝ => e (vec2 p.1 p.2)) := by
    have hfn : (fun p : ℝ × ℝ => e (vec2 p.1 p.2)) = fun p => q.center +
        vec2 (Real.cos q.angle * p.1 - Real.sin q.angle * p.2) (Real.sin q.angle * p.1 + Real.cos q.angle * p.2) := by
      funext p; simp [e, rigidEquiv_apply]
    rw [hfn]
    exact continuous_const.add (continuous_pi fun i => by
      fin_cases i
      · exact (continuous_const.mul continuous_fst).sub (continuous_const.mul continuous_snd)
      · exact (continuous_const.mul continuous_fst).add (continuous_const.mul continuous_snd))
  have hGc : Continuous G := hFc.comp he_c
  have hGnn : ∀ p, 0 ≤ G p := fun p => hFnn _
  let u0 : Fin 2 → ℝ := e.symm y
  have hu0 : u0 ∈ stdOpenSquare := by rw [← hpre, Set.mem_preimage, e.apply_symm_apply]; exact hy
  have hu0_0 : -(1 / 2 : ℝ) < u0 0 ∧ u0 0 < 1 / 2 := hu0 0 (Set.mem_univ 0)
  have hu0_1 : -(1 / 2 : ℝ) < u0 1 ∧ u0 1 < 1 / 2 := hu0 1 (Set.mem_univ 1)
  let I : Set ℝ := Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)
  have hpre_std : fin2EquivProd ⁻¹' (I ×ˢ I) = stdOpenSquare := by
    ext u; simp only [Set.mem_preimage, Set.mem_prod, I, stdOpenSquare, Set.mem_pi, Set.mem_univ, forall_true_left]
    constructor
    · rintro ⟨h0, h1⟩ a; fin_cases a; exact h0; exact h1
    · intro h; exact ⟨h 0, h 1⟩
  have hL2 : ∫ u in stdOpenSquare, F (e ((1 - t) • u0 + t • u)) =
      ∫ p in I ×ˢ I, G ((1 - t) * u0 0 + t * p.1, (1 - t) * u0 1 + t * p.2) := by
    have h := fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
      (fun p : ℝ × ℝ => G ((1 - t) * u0 0 + t * p.1, (1 - t) * u0 1 + t * p.2)) (I ×ˢ I)
    rw [hpre_std] at h; rw [← h]
    refine setIntegral_congr_fun (MeasurableSet.univ_pi fun _ => measurableSet_Ioo) fun u _ => ?_
    dsimp only [G, fin2EquivProd, MeasurableEquiv.finTwoArrow]
    congr 2; ext a; fin_cases a <;> simp [vec2]
  have hR2 : ∫ v in stdOpenSquare, F (e v) = ∫ p in I ×ˢ I, G p := by
    have h := fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding G (I ×ˢ I)
    rw [hpre_std] at h; rw [← h]
    exact setIntegral_congr_fun (MeasurableSet.univ_pi fun _ => measurableSet_Ioo) fun v _ => by
      dsimp only [G]; rw [vec2_fin2EquivProd]
  rw [hL2, hR2]
  have hint_L : IntegrableOn (fun p : ℝ × ℝ => G ((1 - t) * u0 0 + t * p.1, (1 - t) * u0 1 + t * p.2)) (I ×ˢ I) (volume.prod volume) := by
    rw [← Measure.volume_eq_prod]
    exact ((hGc.comp ((continuous_const.add (continuous_const.mul continuous_fst)).prodMk
      (continuous_const.add (continuous_const.mul continuous_snd)))).continuousOn.integrableOn_compact
      (isCompact_Icc.prod isCompact_Icc)).mono_set (Set.prod_mono Set.Ioo_subset_Icc_self Set.Ioo_subset_Icc_self)
  have hint_R : IntegrableOn G (I ×ˢ I) (volume.prod volume) := by
    rw [← Measure.volume_eq_prod]
    exact (hGc.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)).mono_set
      (Set.prod_mono Set.Ioo_subset_Icc_self Set.Ioo_subset_Icc_self)
  rw [Measure.volume_eq_prod, setIntegral_prod_real hint_L, setIntegral_prod_real hint_R]
  rw [IntegrableOn, ← Measure.prod_restrict] at hint_L hint_R
  have h1D : ∀ (c : ℝ), -(1 / 2 : ℝ) < c → c < 1 / 2 →
      ∀ (f : ℝ → ℝ), Continuous f → (∀ w, 0 ≤ f w) →
      ∫ s in I, f ((1 - t) * c + t * s) ≤ (1 / t) * ∫ w in I, f w := fun c hc1 hc2 f hfc hfnn => by
    let a0 := (1 - t) * c + t * (-(1 / 2 : ℝ))
    let b0 := (1 - t) * c + t * (1 / 2 : ℝ)
    have hab : a0 ≤ b0 := by dsimp only [a0, b0]; nlinarith only [ht0]
    have ha_gt : -(1 / 2 : ℝ) ≤ a0 := by dsimp only [a0]; nlinarith only [hc1, ht0, ht1]
    have hb_lt : b0 ≤ 1 / 2 := by dsimp only [b0]; nlinarith only [hc2, ht0, ht1]
    have hch : ∫ s in I, f ((1 - t) * c + t * s) = (1 / t) * ∫ w in Set.Ioo a0 b0, f w := by
      rw [show I = Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) from rfl,
        Measure.restrict_congr_set Ioo_ae_eq_Ioc, Measure.restrict_congr_set Ioo_ae_eq_Ioc,
        ← intervalIntegral.integral_of_le (by norm_num : -(1 / 2 : ℝ) ≤ 1 / 2),
        ← intervalIntegral.integral_of_le hab]
      have hsc := intervalIntegral.integral_comp_mul_add (f := f) (a := -(1 / 2 : ℝ)) (b := 1 / 2)
        (c := t) (d := (1 - t) * c) ht0.ne'
      have hA : t * -(1 / 2 : ℝ) + (1 - t) * c = a0 := by dsimp only [a0]; ring
      have hB : t * (1 / 2 : ℝ) + (1 - t) * c = b0 := by dsimp only [b0]; ring
      rw [hA, hB] at hsc
      have hrew : (fun s : ℝ => f ((1 - t) * c + t * s)) = fun s => f (t * s + (1 - t) * c) := by
        funext s; congr 1; ring
      rw [hrew, hsc, smul_eq_mul, one_div t]
    rw [hch]
    refine mul_le_mul_of_nonneg_left (setIntegral_mono_set
      ((hfc.continuousOn.integrableOn_compact isCompact_Icc).mono_set Set.Ioo_subset_Icc_self)
      (Eventually.of_forall hfnn) (Eventually.of_forall fun w hw => ⟨lt_of_le_of_lt ha_gt hw.1, lt_of_lt_of_le hw.2 hb_lt⟩))
      (by positivity)
  have hstep1 : ∀ p1 ∈ I, ∫ p2 in I, G ((1 - t) * u0 0 + t * p1, (1 - t) * u0 1 + t * p2) ≤
      (1 / t) * ∫ v2 in I, G ((1 - t) * u0 0 + t * p1, v2) := fun p1 _ =>
    h1D (u0 1) hu0_1.1 hu0_1.2 (fun v2 => G ((1 - t) * u0 0 + t * p1, v2))
      (hGc.comp (continuous_const.prodMk continuous_id)) fun _ => hGnn _
  have hstep1_int : IntegrableOn (fun p1 => (1 / t) * ∫ v2 in I, G ((1 - t) * u0 0 + t * p1, v2)) I volume := by
    have hcont_H : ContinuousOn (fun v1 : ℝ => ∫ v2 in I, G (v1, v2)) (Set.Icc (-1) 1) := by
      rcases ((isCompact_Icc (a := (-1 : ℝ)) (b := 1)).prod (isCompact_Icc (a := -(1 / 2 : ℝ)) (b := 1 / 2))).exists_bound_of_continuousOn hGc.continuousOn with ⟨M, hM⟩
      refine continuousOn_of_dominated (bound := fun _ => max M 0)
        (fun v1 _ => (hGc.comp (continuous_const.prodMk continuous_id)).aestronglyMeasurable)
        (fun v1 hv1 => by
          filter_upwards [ae_restrict_mem measurableSet_Ioo] with v2 hv2
          exact (hM (v1, v2) ⟨hv1, Set.Ioo_subset_Icc_self hv2⟩).trans (le_max_left _ _))
        (integrableOn_const (by rw [Real.volume_Ioo]; exact ENNReal.ofReal_ne_top))
        (Eventually.of_forall fun v2 => (hGc.comp (continuous_id.prodMk continuous_const)).continuousOn)
    have hcomp_c : ContinuousOn (fun p1 : ℝ => (1 / t) * ∫ v2 in I, G ((1 - t) * u0 0 + t * p1, v2)) (Set.Icc (-(1 / 2 : ℝ)) (1 / 2)) :=
      continuousOn_const.mul (hcont_H.comp (continuous_const.add (continuous_const.mul continuous_id)).continuousOn
        fun p1 hp1 => ⟨by nlinarith only [hp1.1, hu0_0.1, ht0, ht1], by nlinarith only [hp1.2, hu0_0.2, ht0, ht1]⟩)
    exact (hcomp_c.integrableOn_compact isCompact_Icc).mono_set Set.Ioo_subset_Icc_self
  have h1 := setIntegral_mono_on hint_L.integral_prod_left hstep1_int measurableSet_Ioo hstep1
  rw [integral_const_mul] at h1
  let a0 := (1 - t) * u0 0 + t * (-(1 / 2 : ℝ))
  let b0 := (1 - t) * u0 0 + t * (1 / 2 : ℝ)
  have hab : a0 ≤ b0 := by dsimp only [a0, b0]; nlinarith only [ht0]
  have ha_gt : -(1 / 2 : ℝ) ≤ a0 := by dsimp only [a0]; nlinarith only [hu0_0.1, ht0, ht1]
  have hb_lt : b0 ≤ 1 / 2 := by dsimp only [b0]; nlinarith only [hu0_0.2, ht0, ht1]
  have hch1 : ∫ p1 in I, ∫ v2 in I, G ((1 - t) * u0 0 + t * p1, v2) =
      (1 / t) * ∫ v1 in Set.Ioo a0 b0, ∫ v2 in I, G (v1, v2) := by
    rw [show I = Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) from rfl,
      Measure.restrict_congr_set Ioo_ae_eq_Ioc, Measure.restrict_congr_set Ioo_ae_eq_Ioc,
      ← intervalIntegral.integral_of_le (by norm_num : -(1 / 2 : ℝ) ≤ 1 / 2),
      ← intervalIntegral.integral_of_le hab]
    have hsc := intervalIntegral.integral_comp_mul_add
      (f := fun v1 => ∫ v2 in Set.Ioc (-(1 / 2 : ℝ)) (1 / 2), G (v1, v2))
      (a := -(1 / 2 : ℝ)) (b := 1 / 2) (c := t) (d := (1 - t) * u0 0) ht0.ne'
    have hA : t * -(1 / 2 : ℝ) + (1 - t) * u0 0 = a0 := by dsimp only [a0]; ring
    have hB : t * (1 / 2 : ℝ) + (1 - t) * u0 0 = b0 := by dsimp only [b0]; ring
    rw [hA, hB] at hsc
    have hrew : (fun p1 : ℝ => ∫ v2 in Set.Ioc (-(1 / 2 : ℝ)) (1 / 2), G ((1 - t) * u0 0 + t * p1, v2)) =
        fun p1 => ∫ v2 in Set.Ioc (-(1 / 2 : ℝ)) (1 / 2), G (t * p1 + (1 - t) * u0 0, v2) := by
      funext p1; congr 1; funext v2; congr 1; ext <;> [ring; rfl]
    rw [hrew, hsc, smul_eq_mul, one_div t]
  have hmono2 : ∫ v1 in Set.Ioo a0 b0, ∫ v2 in I, G (v1, v2) ≤ ∫ v1 in I, ∫ v2 in I, G (v1, v2) :=
    setIntegral_mono_set hint_R.integral_prod_left
      (Eventually.of_forall fun v1 => setIntegral_nonneg measurableSet_Ioo fun v2 _ => hGnn (v1, v2))
      (Eventually.of_forall fun v1 hv1 => ⟨lt_of_le_of_lt ha_gt hv1.1, lt_of_lt_of_le hv1.2 hb_lt⟩)
  calc ∫ p1 in I, ∫ p2 in I, G ((1 - t) * u0 0 + t * p1, (1 - t) * u0 1 + t * p2)
      ≤ (1 / t) * ∫ p1 in I, ∫ v2 in I, G ((1 - t) * u0 0 + t * p1, v2) := h1
    _ = (1 / t) * ((1 / t) * ∫ v1 in Set.Ioo a0 b0, ∫ v2 in I, G (v1, v2)) := by rw [hch1]
    _ ≤ (1 / t) * ((1 / t) * ∫ v1 in I, ∫ v2 in I, G (v1, v2)) :=
        mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hmono2 (by positivity)) (by positivity)
    _ = (1 / t ^ 2) * ∫ v1 in I, ∫ v2 in I, G (v1, v2) := by ring

/-- Double-integral convex-combination bound on `q.openRegion` for `t ∈ [0, 1]`. -/
theorem setIntegral_openRegion_convex_combo_le (q : UnitSquare) {t : ℝ} (ht0 : 0 ≤ t) (ht1 : t ≤ 1)
    {F : (Fin 2 → ℝ) → ℝ} (hFc : Continuous F) (hFnn : ∀ z, 0 ≤ F z) :
    ∫ x in q.openRegion, ∫ y in q.openRegion, F ((1 - t) • y + t • x) ≤ 4 * ∫ z in q.openRegion, F z := by
  have hQ_meas := q.openRegion_measurableSet
  have hQ_vol : (volume q.openRegion).toReal = 1 := by rw [q.volume_openRegion, ENNReal.toReal_one]
  have hprod_int : Integrable (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => F ((1 - t) • p.2 + t • p.1))
      ((volume.restrict q.openRegion).prod (volume.restrict q.openRegion)) := by
    have hcont : Continuous (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => F ((1 - t) • p.2 + t • p.1)) :=
      hFc.comp ((continuous_snd.const_smul (1 - t)).add (continuous_fst.const_smul t))
    rw [Measure.prod_restrict]
    exact (hcont.continuousOn.integrableOn_compact (q.closedRegion_isCompact.prod q.closedRegion_isCompact)).mono_set
      (Set.prod_mono q.openRegion_subset_closedRegion q.openRegion_subset_closedRegion)
  have hF_nn : 0 ≤ ∫ z in q.openRegion, F z := setIntegral_nonneg hQ_meas fun z _ => hFnn z
  by_cases hhalf : (1 / 2 : ℝ) ≤ t
  · rw [integral_integral_swap hprod_int]
    have hinner : ∀ y ∈ q.openRegion, ∫ x in q.openRegion, F ((1 - t) • y + t • x) ≤ 4 * ∫ z in q.openRegion, F z := fun y hy => by
      have h := setIntegral_openRegion_homothety_le q (by linarith only [hhalf]) ht1 hy hFc hFnn
      have hinv : 1 / t ^ 2 ≤ 4 := by rw [div_le_iff₀ (by positivity)]; nlinarith only [hhalf]
      exact h.trans (mul_le_mul_of_nonneg_right hinv hF_nn)
    have hmono := setIntegral_mono_on hprod_int.integral_prod_right
      (integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top)) hQ_meas hinner
    simpa [setIntegral_const, Measure.real, hQ_vol] using hmono
  · push Not at hhalf
    have h1t : (1 / 2 : ℝ) < 1 - t := by linarith only [hhalf]
    have hinner : ∀ x ∈ q.openRegion, ∫ y in q.openRegion, F ((1 - t) • y + t • x) ≤ 4 * ∫ z in q.openRegion, F z := fun x hx => by
      have hrew : (fun y : Fin 2 → ℝ => F ((1 - t) • y + t • x)) =
          fun y => F ((1 - (1 - t)) • x + (1 - t) • y) := by
        funext y; congr 1; ext a; simp; ring
      rw [hrew]
      have h := setIntegral_openRegion_homothety_le q (t := 1 - t) (by linarith only [h1t]) (by linarith only [ht0]) hx hFc hFnn
      have hinv : 1 / (1 - t) ^ 2 ≤ 4 := by rw [div_le_iff₀ (by positivity)]; nlinarith only [h1t]
      exact h.trans (mul_le_mul_of_nonneg_right hinv hF_nn)
    have hmono := setIntegral_mono_on hprod_int.integral_prod_left
      (integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top)) hQ_meas hinner
    simpa [setIntegral_const, Measure.real, hQ_vol] using hmono

/-- Second-order `L¹` Poincaré inequality on any rotated unit square `q`. -/
theorem poincare2D_L1_openRegion (q : UnitSquare)
    {g d0 d1 d00 d01 d10 d11 : (Fin 2 → ℝ) → ℝ}
    (hg_c : Continuous g) (hd0_c : Continuous d0) (hd1_c : Continuous d1)
    (hd00_c : Continuous d00) (hd01_c : Continuous d01) (hd10_c : Continuous d10) (hd11_c : Continuous d11)
    (hd0 : ∀ x, HasDerivAt (fun s : ℝ => g (x + s • stdBasis2 0)) (d0 x) 0)
    (hd1 : ∀ x, HasDerivAt (fun s : ℝ => g (x + s • stdBasis2 1)) (d1 x) 0)
    (hd00 : ∀ x, HasDerivAt (fun s : ℝ => d0 (x + s • stdBasis2 0)) (d00 x) 0)
    (hd01 : ∀ x, HasDerivAt (fun s : ℝ => d0 (x + s • stdBasis2 1)) (d01 x) 0)
    (hd10 : ∀ x, HasDerivAt (fun s : ℝ => d1 (x + s • stdBasis2 0)) (d10 x) 0)
    (hd11 : ∀ x, HasDerivAt (fun s : ℝ => d1 (x + s • stdBasis2 1)) (d11 x) 0) :
    let g_avg := ∫ y in q.openRegion, g y
    let d0_avg := ∫ y in q.openRegion, d0 y
    let d1_avg := ∫ y in q.openRegion, d1 y
    ∫ x in q.openRegion, |g x - (g_avg + d0_avg * (x 0 - q.center 0) + d1_avg * (x 1 - q.center 1))| ≤
      10 * ∫ z in q.openRegion, (|d00 z| + |d01 z| + |d10 z| + |d11 z|) := by
  intro g_avg d0_avg d1_avg
  have hQ_meas := q.openRegion_measurableSet
  have hQ_vol : (volume q.openRegion).toReal = 1 := by rw [q.volume_openRegion, ENNReal.toReal_one]
  have hzero_mean : ∀ a : Fin 2, ∫ y in q.openRegion, (y a - q.center a) = 0 := fun a => by
    let e := rigidEquiv q.center q.angle
    have he_mp := rigidEquiv_measurePreserving q.center q.angle
    have h := he_mp.setIntegral_preimage_emb e.measurableEmbedding (fun y => y a - q.center a) q.openRegion
    rw [q.preimage_openRegion] at h; rw [← h]
    let negE : (Fin 2 → ℝ) ≃ᵐ (Fin 2 → ℝ) :=
      { toFun := fun u => -u, invFun := fun u => -u, left_inv := neg_neg, right_inv := neg_neg
        measurable_toFun := measurable_neg, measurable_invFun := measurable_neg }
    have hneg_mp : MeasurePreserving negE volume volume :=
      Measure.measurePreserving_neg (volume : Measure (Fin 2 → ℝ))
    have hpre_neg : negE ⁻¹' stdOpenSquare = stdOpenSquare := by
      ext u; simp only [Set.mem_preimage, stdOpenSquare, Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Ioo, negE]
      refine forall_congr' fun b => ?_
      change (-(1 / 2 : ℝ) < -u b ∧ -u b < 1 / 2) ↔ (-(1 / 2 : ℝ) < u b ∧ u b < 1 / 2)
      constructor <;> intro hb <;> exact ⟨by linarith only [hb.2], by linarith only [hb.1]⟩
    have hsym := hneg_mp.setIntegral_preimage_emb negE.measurableEmbedding (fun u => e u a - q.center a) stdOpenSquare
    rw [hpre_neg] at hsym
    have hflip : ∀ u : Fin 2 → ℝ, e (negE u) a - q.center a = -(e u a - q.center a) := fun u => by
      fin_cases a <;> simp [e, negE, rigidEquiv_apply, vec2] <;> ring
    have heq : ∫ u in stdOpenSquare, (e (negE u) a - q.center a) = -(∫ u in stdOpenSquare, (e u a - q.center a)) := by
      simp_rw [hflip, integral_neg]
    linarith only [hsym, heq]
  have hdist_Q : ∀ x ∈ q.openRegion, ∀ a : Fin 2, |x a - q.center a| ≤ 1 / Real.sqrt 2 := fun x hx a => by
    have hnorm : (x 0 - q.center 0) ^ 2 + (x 1 - q.center 1) ^ 2 < 1 / 2 := by
      have h := q.openRegion_subset_ball hx; unfold normSq2 at h; simpa [Pi.sub_apply] using h
    have hsq : (x a - q.center a) ^ 2 ≤ 1 / 2 := by
      fin_cases a
      · change (x 0 - q.center 0) ^ 2 ≤ 1 / 2; nlinarith only [hnorm, sq_nonneg (x 1 - q.center 1)]
      · change (x 1 - q.center 1) ^ 2 ≤ 1 / 2; nlinarith only [hnorm, sq_nonneg (x 0 - q.center 0)]
    have hrt2 : 0 < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
    have hinv : (1 / Real.sqrt 2) ^ 2 = 1 / 2 := by rw [div_pow, one_pow, Real.sq_sqrt (by norm_num)]
    rw [← sq_abs (x a - q.center a)] at hsq; nlinarith only [hsq, hinv, abs_nonneg (x a - q.center a), div_nonneg zero_le_one hrt2.le]
  have hdiam_Q : ∀ x ∈ q.openRegion, ∀ y ∈ q.openRegion, ∀ a : Fin 2, |x a - y a| ≤ Real.sqrt 2 := fun x hx y hy a => by
    have h1 := hdist_Q x hx a; have h2 := hdist_Q y hy a
    have hrt : 2 * (1 / Real.sqrt 2) = Real.sqrt 2 := by
      have hp : 0 < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
      field_simp [hp.ne']; exact (Real.sq_sqrt (by norm_num)).symm
    have htri : |x a - y a| ≤ |x a - q.center a| + |y a - q.center a| := by
      have := abs_sub (x a - q.center a) (y a - q.center a); simpa [sub_sub_sub_cancel_right] using this
    linarith only [htri, h1, h2, hrt]
  let H : (Fin 2 → ℝ) → ℝ := fun z => |d00 z| + |d01 z| + |d10 z| + |d11 z|
  have hHc : Continuous H := ((hd00_c.abs.add hd01_c.abs).add hd10_c.abs).add hd11_c.abs
  have hHnn : ∀ z, 0 ≤ H z := fun z => by dsimp only [H]; positivity
  have htaylor : ∀ x ∈ q.openRegion, ∀ y ∈ q.openRegion,
      |g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1)| ≤
        2 * ∫ u in Set.Icc (0 : ℝ) 1, (1 - u) * H ((1 - u) • y + u • x) := fun x hx y hy => by
    have hseg_c : Continuous (fun u : ℝ => (1 - u) • y + u • x) :=
      ((continuous_const.sub continuous_id).smul continuous_const).add (continuous_id.smul continuous_const)
    have hftc_g : g x - g y = ∫ t in (0 : ℝ)..1,
        ((x 0 - y 0) * d0 ((1 - t) • y + t • x) + (x 1 - y 1) * d1 ((1 - t) • y + t • x)) := by
      have hint : IntervalIntegrable (fun t => (x 0 - y 0) * d0 ((1 - t) • y + t • x) + (x 1 - y 1) * d1 ((1 - t) • y + t • x)) volume 0 1 :=
        ((continuous_const.mul (hd0_c.comp hseg_c)).add (continuous_const.mul (hd1_c.comp hseg_c))).intervalIntegrable 0 1
      have h := intervalIntegral.integral_eq_sub_of_hasDerivAt
        (fun t _ => hasDerivAt_segment_2D hd0_c hd1_c hd0 hd1 y x t) hint
      simp only [sub_self, zero_smul, one_smul, zero_add, sub_zero, add_zero] at h
      exact h.symm
    have hsub_eq : g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1) =
        ∫ t in (0 : ℝ)..1, ((x 0 - y 0) * (d0 ((1 - t) • y + t • x) - d0 y) +
          (x 1 - y 1) * (d1 ((1 - t) • y + t • x) - d1 y)) := by
      have hconst_i : d0 y * (x 0 - y 0) + d1 y * (x 1 - y 1) =
          ∫ _t in (0 : ℝ)..1, (d0 y * (x 0 - y 0) + d1 y * (x 1 - y 1)) := by
        rw [intervalIntegral.integral_const]; norm_num
      have hi_seg : IntervalIntegrable (fun t => (x 0 - y 0) * d0 ((1 - t) • y + t • x) + (x 1 - y 1) * d1 ((1 - t) • y + t • x)) volume 0 1 :=
        ((continuous_const.mul (hd0_c.comp hseg_c)).add (continuous_const.mul (hd1_c.comp hseg_c))).intervalIntegrable 0 1
      rw [sub_sub, hftc_g, hconst_i, ← intervalIntegral.integral_sub hi_seg intervalIntegrable_const]
      refine intervalIntegral.integral_congr fun t _ => by ring
    have hd_diff : ∀ t ∈ Set.Icc (0 : ℝ) 1,
        |(x 0 - y 0) * (d0 ((1 - t) • y + t • x) - d0 y) +
          (x 1 - y 1) * (d1 ((1 - t) • y + t • x) - d1 y)| ≤
        2 * ∫ u in (0 : ℝ)..t, H ((1 - u) • y + u • x) := fun t ht => by
      have h0 : d0 ((1 - t) • y + t • x) - d0 y =
          ∫ u in (0 : ℝ)..t, ((x 0 - y 0) * d00 ((1 - u) • y + u • x) + (x 1 - y 1) * d01 ((1 - u) • y + u • x)) := by
        have hint : IntervalIntegrable (fun u => (x 0 - y 0) * d00 ((1 - u) • y + u • x) + (x 1 - y 1) * d01 ((1 - u) • y + u • x)) volume 0 t :=
          ((continuous_const.mul (hd00_c.comp hseg_c)).add (continuous_const.mul (hd01_c.comp hseg_c))).intervalIntegrable 0 t
        have h := intervalIntegral.integral_eq_sub_of_hasDerivAt
          (fun u _ => hasDerivAt_segment_2D hd00_c hd01_c hd00 hd01 y x u) hint
        simp only [sub_zero, one_smul, zero_smul, add_zero] at h; exact h.symm
      have h1 : d1 ((1 - t) • y + t • x) - d1 y =
          ∫ u in (0 : ℝ)..t, ((x 0 - y 0) * d10 ((1 - u) • y + u • x) + (x 1 - y 1) * d11 ((1 - u) • y + u • x)) := by
        have hint : IntervalIntegrable (fun u => (x 0 - y 0) * d10 ((1 - u) • y + u • x) + (x 1 - y 1) * d11 ((1 - u) • y + u • x)) volume 0 t :=
          ((continuous_const.mul (hd10_c.comp hseg_c)).add (continuous_const.mul (hd11_c.comp hseg_c))).intervalIntegrable 0 t
        have h := intervalIntegral.integral_eq_sub_of_hasDerivAt
          (fun u _ => hasDerivAt_segment_2D hd10_c hd11_c hd10 hd11 y x u) hint
        simp only [sub_zero, one_smul, zero_smul, add_zero] at h; exact h.symm
      have hrt2 := hdiam_Q x hx y hy
      have hrt2_sq : Real.sqrt 2 * Real.sqrt 2 = 2 := Real.mul_self_sqrt (by norm_num)
      have h0b : |(x 0 - y 0) * (d0 ((1 - t) • y + t • x) - d0 y)| ≤
          2 * ∫ u in (0 : ℝ)..t, (|d00 ((1 - u) • y + u • x)| + |d01 ((1 - u) • y + u • x)|) := by
        rw [h0, abs_mul]
        have hi : |∫ u in (0 : ℝ)..t, ((x 0 - y 0) * d00 ((1 - u) • y + u • x) + (x 1 - y 1) * d01 ((1 - u) • y + u • x))| ≤
            Real.sqrt 2 * ∫ u in (0 : ℝ)..t, (|d00 ((1 - u) • y + u • x)| + |d01 ((1 - u) • y + u • x)|) := by
          rw [← intervalIntegral.integral_const_mul]
          refine (intervalIntegral.abs_integral_le_integral_abs ht.1).trans
            (intervalIntegral.integral_mono_on ht.1
              (((continuous_const.mul (hd00_c.comp hseg_c)).add (continuous_const.mul (hd01_c.comp hseg_c))).abs.intervalIntegrable 0 t)
              ((continuous_const.mul ((hd00_c.abs.comp hseg_c).add (hd01_c.abs.comp hseg_c))).intervalIntegrable 0 t) fun u _ => ?_)
          have htri := abs_add_le ((x 0 - y 0) * d00 ((1 - u) • y + u • x)) ((x 1 - y 1) * d01 ((1 - u) • y + u • x))
          rw [abs_mul, abs_mul] at htri
          have ha := mul_le_mul_of_nonneg_right (hrt2 0) (abs_nonneg (d00 ((1 - u) • y + u • x)))
          have hb := mul_le_mul_of_nonneg_right (hrt2 1) (abs_nonneg (d01 ((1 - u) • y + u • x)))
          linarith only [htri, ha, hb]
        calc |x 0 - y 0| * _ ≤ Real.sqrt 2 * (Real.sqrt 2 * ∫ u in (0 : ℝ)..t, (|d00 _| + |d01 _|)) :=
              mul_le_mul (hrt2 0) hi (abs_nonneg _) (Real.sqrt_nonneg _)
          _ = 2 * ∫ u in (0 : ℝ)..t, (|d00 _| + |d01 _|) := by rw [← mul_assoc, hrt2_sq]
      have h1b : |(x 1 - y 1) * (d1 ((1 - t) • y + t • x) - d1 y)| ≤
          2 * ∫ u in (0 : ℝ)..t, (|d10 ((1 - u) • y + u • x)| + |d11 ((1 - u) • y + u • x)|) := by
        rw [h1, abs_mul]
        have hi : |∫ u in (0 : ℝ)..t, ((x 0 - y 0) * d10 ((1 - u) • y + u • x) + (x 1 - y 1) * d11 ((1 - u) • y + u • x))| ≤
            Real.sqrt 2 * ∫ u in (0 : ℝ)..t, (|d10 ((1 - u) • y + u • x)| + |d11 ((1 - u) • y + u • x)|) := by
          rw [← intervalIntegral.integral_const_mul]
          refine (intervalIntegral.abs_integral_le_integral_abs ht.1).trans
            (intervalIntegral.integral_mono_on ht.1
              (((continuous_const.mul (hd10_c.comp hseg_c)).add (continuous_const.mul (hd11_c.comp hseg_c))).abs.intervalIntegrable 0 t)
              ((continuous_const.mul ((hd10_c.abs.comp hseg_c).add (hd11_c.abs.comp hseg_c))).intervalIntegrable 0 t) fun u _ => ?_)
          have htri := abs_add_le ((x 0 - y 0) * d10 ((1 - u) • y + u • x)) ((x 1 - y 1) * d11 ((1 - u) • y + u • x))
          rw [abs_mul, abs_mul] at htri
          have ha := mul_le_mul_of_nonneg_right (hrt2 0) (abs_nonneg (d10 ((1 - u) • y + u • x)))
          have hb := mul_le_mul_of_nonneg_right (hrt2 1) (abs_nonneg (d11 ((1 - u) • y + u • x)))
          linarith only [htri, ha, hb]
        calc |x 1 - y 1| * _ ≤ Real.sqrt 2 * (Real.sqrt 2 * ∫ u in (0 : ℝ)..t, (|d10 _| + |d11 _|)) :=
              mul_le_mul (hrt2 1) hi (abs_nonneg _) (Real.sqrt_nonneg _)
          _ = 2 * ∫ u in (0 : ℝ)..t, (|d10 _| + |d11 _|) := by rw [← mul_assoc, hrt2_sq]
      have hi_H0 : IntervalIntegrable (fun u => |d00 ((1 - u) • y + u • x)| + |d01 ((1 - u) • y + u • x)|) volume 0 t :=
        ((hd00_c.abs.comp hseg_c).add (hd01_c.abs.comp hseg_c)).intervalIntegrable 0 t
      have hi_H1 : IntervalIntegrable (fun u => |d10 ((1 - u) • y + u • x)| + |d11 ((1 - u) • y + u • x)|) volume 0 t :=
        ((hd10_c.abs.comp hseg_c).add (hd11_c.abs.comp hseg_c)).intervalIntegrable 0 t
      have hadd : ∫ u in (0 : ℝ)..t, H ((1 - u) • y + u • x) =
          (∫ u in (0 : ℝ)..t, |d00 ((1 - u) • y + u • x)| + |d01 ((1 - u) • y + u • x)|) +
          (∫ u in (0 : ℝ)..t, |d10 ((1 - u) • y + u • x)| + |d11 ((1 - u) • y + u • x)|) := by
        rw [← intervalIntegral.integral_add hi_H0 hi_H1]; congr 1; funext u; dsimp only [H]; ring
      have htri := abs_add_le ((x 0 - y 0) * (d0 ((1 - t) • y + t • x) - d0 y)) ((x 1 - y 1) * (d1 ((1 - t) • y + t • x) - d1 y))
      linarith only [htri, h0b, h1b, hadd]
    have hibp_1u : ∫ t in (0 : ℝ)..1, (∫ u in (0 : ℝ)..t, H ((1 - u) • y + u • x)) =
        ∫ u in (0 : ℝ)..1, (1 - u) * H ((1 - u) • y + u • x) := by
      let fH : ℝ → ℝ := fun u => H ((1 - u) • y + u • x)
      have hfH_c : Continuous fH := hHc.comp hseg_c
      have hI := ibp_1d_interval (a := (0 : ℝ)) (b := 1)
        (u := fun t => -(1 - t)) (u' := fun _ => 1)
        (v := fun t => ∫ u in (0 : ℝ)..t, fH u) (v' := fH)
        (fun t _ => ((hasDerivAt_const t (1 : ℝ)).sub (hasDerivAt_id' t)).neg.congr_deriv (by ring))
        (fun t _ => intervalIntegral.integral_hasDerivAt_right (hfH_c.intervalIntegrable 0 t)
          (hfH_c.stronglyMeasurableAtFilter _ _) hfH_c.continuousAt)
        intervalIntegrable_const (hfH_c.intervalIntegrable 0 1)
        (continuous_const.sub continuous_id).neg.continuousOn
        (intervalIntegral.continuous_primitive (fun a b => hfH_c.intervalIntegrable a b) 0).continuousOn
      simp only [sub_self, neg_zero, zero_mul, intervalIntegral.integral_same, mul_zero, sub_zero,
        one_mul, neg_mul, intervalIntegral.integral_neg] at hI
      linarith only [hI]
    rw [hsub_eq]
    have hcont_L : Continuous (fun t : ℝ => |(x 0 - y 0) * (d0 ((1 - t) • y + t • x) - d0 y) +
        (x 1 - y 1) * (d1 ((1 - t) • y + t • x) - d1 y)|) :=
      ((continuous_const.mul ((hd0_c.comp hseg_c).sub continuous_const)).add
        (continuous_const.mul ((hd1_c.comp hseg_c).sub continuous_const))).abs
    have hcont_R : Continuous (fun t : ℝ => 2 * ∫ u in (0 : ℝ)..t, H ((1 - u) • y + u • x)) :=
      continuous_const.mul (intervalIntegral.continuous_primitive
        (fun a b => (hHc.comp hseg_c).intervalIntegrable a b) 0)
    calc |∫ t in (0 : ℝ)..1, _|
        ≤ ∫ t in (0 : ℝ)..1, |(x 0 - y 0) * (d0 ((1 - t) • y + t • x) - d0 y) +
            (x 1 - y 1) * (d1 ((1 - t) • y + t • x) - d1 y)| := intervalIntegral.abs_integral_le_integral_abs zero_le_one
      _ ≤ ∫ t in (0 : ℝ)..1, (2 * ∫ u in (0 : ℝ)..t, H ((1 - u) • y + u • x)) :=
          intervalIntegral.integral_mono_on zero_le_one (hcont_L.intervalIntegrable 0 1) (hcont_R.intervalIntegrable 0 1)
            fun t ht => hd_diff t ht
      _ = 2 * ∫ u in (0 : ℝ)..1, (1 - u) * H ((1 - u) • y + u • x) := by
          rw [intervalIntegral.integral_const_mul, hibp_1u]
      _ = 2 * ∫ u in Set.Icc (0 : ℝ) 1, (1 - u) * H ((1 - u) • y + u • x) := by
          rw [intervalIntegral.integral_of_le zero_le_one, ← integral_Icc_eq_integral_Ioc]
  have hident : ∀ x : Fin 2 → ℝ,
      g x - (g_avg + d0_avg * (x 0 - q.center 0) + d1_avg * (x 1 - q.center 1)) =
      (∫ y in q.openRegion, (g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1))) -
      (∫ y in q.openRegion, ((d0 y - d0_avg) * (y 0 - q.center 0) + (d1 y - d1_avg) * (y 1 - q.center 1))) := fun x => by
    have hi_c : ∀ (f : (Fin 2 → ℝ) → ℝ), Continuous f → IntegrableOn f q.openRegion volume := fun f hfc =>
      (hfc.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
    have hsplit_y : ∀ y : Fin 2 → ℝ,
        (g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1)) -
        ((d0 y - d0_avg) * (y 0 - q.center 0) + (d1 y - d1_avg) * (y 1 - q.center 1)) =
        (g x - g y) - (x 0 - q.center 0) * d0 y - (x 1 - q.center 1) * d1 y +
        d0_avg * (y 0 - q.center 0) + d1_avg * (y 1 - q.center 1) := fun y => by ring
    have hiA : IntegrableOn (fun y => g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1)) q.openRegion volume :=
      hi_c _ (((continuous_const.sub hg_c).sub (hd0_c.mul (continuous_const.sub (continuous_apply 0)))).sub
        (hd1_c.mul (continuous_const.sub (continuous_apply 1))))
    have hiB : IntegrableOn (fun y => (d0 y - d0_avg) * (y 0 - q.center 0) + (d1 y - d1_avg) * (y 1 - q.center 1)) q.openRegion volume :=
      hi_c _ (((hd0_c.sub continuous_const).mul ((continuous_apply 0).sub continuous_const)).add
        ((hd1_c.sub continuous_const).mul ((continuous_apply 1).sub continuous_const)))
    rw [← integral_sub hiA hiB]
    simp_rw [hsplit_y]
    rw [integral_add (hi_c (fun y => (g x - g y) - (x 0 - q.center 0) * d0 y - (x 1 - q.center 1) * d1 y + d0_avg * (y 0 - q.center 0))
          ((((continuous_const.sub hg_c).sub (continuous_const.mul hd0_c)).sub (continuous_const.mul hd1_c)).add
            (continuous_const.mul ((continuous_apply 0).sub continuous_const))))
          (hi_c (fun y => d1_avg * (y 1 - q.center 1)) (continuous_const.mul ((continuous_apply 1).sub continuous_const))),
      integral_add (hi_c (fun y => (g x - g y) - (x 0 - q.center 0) * d0 y - (x 1 - q.center 1) * d1 y)
          (((continuous_const.sub hg_c).sub (continuous_const.mul hd0_c)).sub (continuous_const.mul hd1_c)))
          (hi_c (fun y => d0_avg * (y 0 - q.center 0)) (continuous_const.mul ((continuous_apply 0).sub continuous_const))),
      integral_sub (hi_c (fun y => (g x - g y) - (x 0 - q.center 0) * d0 y) ((continuous_const.sub hg_c).sub (continuous_const.mul hd0_c)))
          (hi_c (fun y => (x 1 - q.center 1) * d1 y) (continuous_const.mul hd1_c)),
      integral_sub (hi_c (fun y => g x - g y) (continuous_const.sub hg_c))
          (hi_c (fun y => (x 0 - q.center 0) * d0 y) (continuous_const.mul hd0_c)),
      integral_sub (hi_c (fun _ => g x) continuous_const) (hi_c g hg_c)]
    simp only [setIntegral_const, Measure.real, hQ_vol, smul_eq_mul, one_mul,
      integral_const_mul, hzero_mean 0, hzero_mean 1, mul_zero, add_zero]
    dsimp only [g_avg, d0_avg, d1_avg]; ring
  have hT1 : ∫ x in q.openRegion, |∫ y in q.openRegion, (g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1))| ≤
      4 * ∫ z in q.openRegion, H z := by
    have hpt1 : ∀ x ∈ q.openRegion,
        |∫ y in q.openRegion, (g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1))| ≤
        2 * ∫ y in q.openRegion, ∫ u in Set.Icc (0 : ℝ) 1, (1 - u) * H ((1 - u) • y + u • x) := fun x hx => by
      rw [← integral_const_mul]
      have hi_abs_y : IntegrableOn (fun y => |g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1)|) q.openRegion volume :=
        (((((continuous_const.sub hg_c).sub (hd0_c.mul (continuous_const.sub (continuous_apply 0)))).sub
          (hd1_c.mul (continuous_const.sub (continuous_apply 1)))).abs).continuousOn.integrableOn_compact
          q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
      refine abs_integral_le_integral_abs.trans (setIntegral_mono_on hi_abs_y ?_ hQ_meas fun y hy => htaylor x hx y hy)
      have hprod_yu : Integrable (fun p : (Fin 2 → ℝ) × ℝ => 2 * ((1 - p.2) * H ((1 - p.2) • p.1 + p.2 • x)))
          ((volume.restrict q.openRegion).prod (volume.restrict (Set.Icc (0 : ℝ) 1))) := by
        rw [Measure.prod_restrict]
        have hcont : Continuous (fun p : (Fin 2 → ℝ) × ℝ => 2 * ((1 - p.2) * H ((1 - p.2) • p.1 + p.2 • x))) :=
          continuous_const.mul ((continuous_const.sub continuous_snd).mul
            (hHc.comp (((continuous_const.sub continuous_snd).smul continuous_fst).add (continuous_snd.smul continuous_const))))
        exact (hcont.continuousOn.integrableOn_compact (q.closedRegion_isCompact.prod isCompact_Icc)).mono_set
          (Set.prod_mono q.openRegion_subset_closedRegion subset_rfl)
      exact hprod_yu.integral_prod_left.congr (Eventually.of_forall fun y => by dsimp only; rw [integral_const_mul])
    have hprod_xyu : Integrable (fun p : ((Fin 2 → ℝ) × (Fin 2 → ℝ)) × ℝ =>
        (1 - p.2) * H ((1 - p.2) • p.1.2 + p.2 • p.1.1))
        (((volume.restrict q.openRegion).prod (volume.restrict q.openRegion)).prod (volume.restrict (Set.Icc (0 : ℝ) 1))) := by
      rw [Measure.prod_restrict, Measure.prod_restrict]
      have hcont : Continuous (fun p : ((Fin 2 → ℝ) × (Fin 2 → ℝ)) × ℝ =>
          (1 - p.2) * H ((1 - p.2) • p.1.2 + p.2 • p.1.1)) :=
        (continuous_const.sub continuous_snd).mul (hHc.comp (((continuous_const.sub continuous_snd).smul (continuous_snd.comp continuous_fst)).add
          (continuous_snd.smul (continuous_fst.comp continuous_fst))))
      exact (hcont.continuousOn.integrableOn_compact ((q.closedRegion_isCompact.prod q.closedRegion_isCompact).prod isCompact_Icc)).mono_set
        (Set.prod_mono (Set.prod_mono q.openRegion_subset_closedRegion q.openRegion_subset_closedRegion) subset_rfl)
    have hcont_L1 : Continuous (fun x : Fin 2 → ℝ => |∫ y in q.openRegion, (g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1))|) := by
      have heq : ∀ x : Fin 2 → ℝ, (∫ y in q.openRegion, (g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1))) =
          (g x - (g_avg + d0_avg * (x 0 - q.center 0) + d1_avg * (x 1 - q.center 1))) +
            (∫ y in q.openRegion, ((d0 y - d0_avg) * (y 0 - q.center 0) + (d1 y - d1_avg) * (y 1 - q.center 1))) := fun x => by
        linarith only [hident x]
      simp_rw [heq]
      exact ((hg_c.sub ((continuous_const.add (continuous_const.mul ((continuous_apply 0).sub continuous_const))).add
        (continuous_const.mul ((continuous_apply 1).sub continuous_const)))).add continuous_const).abs
    have hR1_int : IntegrableOn (fun x => 2 * ∫ y in q.openRegion, ∫ u in Set.Icc (0 : ℝ) 1, (1 - u) * H ((1 - u) • y + u • x)) q.openRegion volume := by
      have h := hprod_xyu.integral_prod_left.integral_prod_left.const_mul 2
      exact h.congr (Eventually.of_forall fun _ => rfl)
    calc ∫ x in q.openRegion, |∫ y in q.openRegion, (g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1))|
        ≤ ∫ x in q.openRegion, 2 * ∫ y in q.openRegion, ∫ u in Set.Icc (0 : ℝ) 1, (1 - u) * H ((1 - u) • y + u • x) :=
          setIntegral_mono_on ((hcont_L1.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
            hR1_int hQ_meas hpt1
      _ = 2 * ∫ u in Set.Icc (0 : ℝ) 1, ∫ x in q.openRegion, ∫ y in q.openRegion, (1 - u) * H ((1 - u) • y + u • x) := by
          rw [integral_const_mul]; congr 1
          rw [← integral_prod _ hprod_xyu.integral_prod_left, integral_integral_swap hprod_xyu]
          congr 1; funext u
          have hu_int : Integrable (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => (1 - u) * H ((1 - u) • p.2 + u • p.1))
              ((volume.restrict q.openRegion).prod (volume.restrict q.openRegion)) := by
            rw [Measure.prod_restrict]
            exact ((continuous_const.mul (hHc.comp ((continuous_snd.const_smul (1 - u)).add (continuous_fst.const_smul u)))).continuousOn.integrableOn_compact
              (q.closedRegion_isCompact.prod q.closedRegion_isCompact)).mono_set (Set.prod_mono q.openRegion_subset_closedRegion q.openRegion_subset_closedRegion)
          exact integral_prod _ hu_int
      _ ≤ 2 * ∫ u in Set.Icc (0 : ℝ) 1, (1 - u) * (4 * ∫ z in q.openRegion, H z) := by
          refine mul_le_mul_of_nonneg_left (setIntegral_mono_on (hprod_xyu.integral_prod_right.congr
            (Eventually.of_forall fun u => by
              have hu_int : Integrable (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => (1 - u) * H ((1 - u) • p.2 + u • p.1))
                  ((volume.restrict q.openRegion).prod (volume.restrict q.openRegion)) := by
                rw [Measure.prod_restrict]
                exact ((continuous_const.mul (hHc.comp ((continuous_snd.const_smul (1 - u)).add (continuous_fst.const_smul u)))).continuousOn.integrableOn_compact
                  (q.closedRegion_isCompact.prod q.closedRegion_isCompact)).mono_set (Set.prod_mono q.openRegion_subset_closedRegion q.openRegion_subset_closedRegion)
              exact integral_prod _ hu_int))
            (((continuous_const.sub continuous_id).mul continuous_const).continuousOn.integrableOn_compact isCompact_Icc)
            isClosed_Icc.measurableSet fun u hu => ?_) (by norm_num)
          simp_rw [integral_const_mul]
          exact mul_le_mul_of_nonneg_left (setIntegral_openRegion_convex_combo_le q hu.1 hu.2 hHc hHnn) (by linarith only [hu.2])
      _ = 4 * ∫ z in q.openRegion, H z := by
          rw [integral_mul_const, integral_Icc_eq_integral_Ioc, ← intervalIntegral.integral_of_le zero_le_one]
          have hI : ∫ u in (0 : ℝ)..1, (1 - u) = 1 / 2 := by
            have hF : ∀ u ∈ Set.uIcc (0 : ℝ) 1, HasDerivAt (fun s : ℝ => s - s ^ 2 / 2) (1 - u) u := fun u _ =>
              ((hasDerivAt_id' u).sub (((hasDerivAt_id' u).pow 2).div_const 2)).congr_deriv (by ring)
            rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hF ((continuous_const.sub continuous_id).intervalIntegrable 0 1)]
            norm_num
          rw [hI]; ring
  have hT2 : |∫ y in q.openRegion, ((d0 y - d0_avg) * (y 0 - q.center 0) + (d1 y - d1_avg) * (y 1 - q.center 1))| ≤
      4 * ∫ z in q.openRegion, H z := by
    have hgrad_dev : ∀ (f f0 f1 : (Fin 2 → ℝ) → ℝ), Continuous f → Continuous f0 → Continuous f1 →
        (∀ z, HasDerivAt (fun s : ℝ => f (z + s • stdBasis2 0)) (f0 z) 0) →
        (∀ z, HasDerivAt (fun s : ℝ => f (z + s • stdBasis2 1)) (f1 z) 0) →
        ∫ y in q.openRegion, |f y - ∫ w in q.openRegion, f w| ≤
          4 * Real.sqrt 2 * ∫ z in q.openRegion, (|f0 z| + |f1 z|) := by
      intro f f0 f1 hfc hf0c hf1c hf0 hf1
      let Ff : (Fin 2 → ℝ) → ℝ := fun z => |f0 z| + |f1 z|
      have hFfc : Continuous Ff := hf0c.abs.add hf1c.abs
      have hFfnn : ∀ z, 0 ≤ Ff z := fun z => by dsimp only [Ff]; positivity
      have hpt : ∀ y ∈ q.openRegion, |f y - ∫ w in q.openRegion, f w| ≤
          Real.sqrt 2 * ∫ w in q.openRegion, ∫ u in Set.Icc (0 : ℝ) 1, Ff ((1 - u) • w + u • y) := fun y hy => by
        have hrew : f y - ∫ w in q.openRegion, f w = ∫ w in q.openRegion, (f y - f w) := by
          rw [integral_sub (integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top))
            ((hfc.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion),
            setIntegral_const, Measure.real, hQ_vol, smul_eq_mul, one_mul]
        rw [hrew, ← integral_const_mul]
        have hprod_wu : Integrable (fun p : (Fin 2 → ℝ) × ℝ => Real.sqrt 2 * Ff ((1 - p.2) • p.1 + p.2 • y))
            ((volume.restrict q.openRegion).prod (volume.restrict (Set.Icc (0 : ℝ) 1))) := by
          rw [Measure.prod_restrict]
          exact ((continuous_const.mul (hFfc.comp (((continuous_const.sub continuous_snd).smul continuous_fst).add (continuous_snd.smul continuous_const)))).continuousOn.integrableOn_compact
            (q.closedRegion_isCompact.prod isCompact_Icc)).mono_set (Set.prod_mono q.openRegion_subset_closedRegion subset_rfl)
        refine abs_integral_le_integral_abs.trans (setIntegral_mono_on
          (((continuous_const.sub hfc).abs.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
          (hprod_wu.integral_prod_left.congr (Eventually.of_forall fun w => by dsimp only; rw [integral_const_mul]))
          hQ_meas fun w hw => ?_)
        have hseg_wy : Continuous (fun u : ℝ => (1 - u) • w + u • y) :=
          ((continuous_const.sub continuous_id).smul continuous_const).add (continuous_id.smul continuous_const)
        have hftc : f y - f w = ∫ u in (0 : ℝ)..1,
            ((y 0 - w 0) * f0 ((1 - u) • w + u • y) + (y 1 - w 1) * f1 ((1 - u) • w + u • y)) := by
          have hint : IntervalIntegrable (fun u => (y 0 - w 0) * f0 ((1 - u) • w + u • y) + (y 1 - w 1) * f1 ((1 - u) • w + u • y)) volume 0 1 :=
            ((continuous_const.mul (hf0c.comp hseg_wy)).add (continuous_const.mul (hf1c.comp hseg_wy))).intervalIntegrable 0 1
          have h := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun u _ => hasDerivAt_segment_2D hf0c hf1c hf0 hf1 w y u) hint
          simp only [sub_self, zero_smul, one_smul, zero_add, sub_zero, add_zero] at h; exact h.symm
        rw [hftc, integral_Icc_eq_integral_Ioc, ← intervalIntegral.integral_of_le zero_le_one, ← intervalIntegral.integral_const_mul]
        refine (intervalIntegral.abs_integral_le_integral_abs zero_le_one).trans
          (intervalIntegral.integral_mono_on zero_le_one
            (((continuous_const.mul (hf0c.comp hseg_wy)).add (continuous_const.mul (hf1c.comp hseg_wy))).abs.intervalIntegrable 0 1)
            ((continuous_const.mul (hFfc.comp hseg_wy)).intervalIntegrable 0 1) fun u _ => ?_)
        have htri := abs_add_le ((y 0 - w 0) * f0 ((1 - u) • w + u • y)) ((y 1 - w 1) * f1 ((1 - u) • w + u • y))
        rw [abs_mul, abs_mul] at htri
        have ha := mul_le_mul_of_nonneg_right (hdiam_Q y hy w hw 0) (abs_nonneg (f0 ((1 - u) • w + u • y)))
        have hb := mul_le_mul_of_nonneg_right (hdiam_Q y hy w hw 1) (abs_nonneg (f1 ((1 - u) • w + u • y)))
        dsimp only [Ff]; linarith only [htri, ha, hb]
      have hprod_ywu : Integrable (fun p : ((Fin 2 → ℝ) × (Fin 2 → ℝ)) × ℝ => Ff ((1 - p.2) • p.1.2 + p.2 • p.1.1))
          (((volume.restrict q.openRegion).prod (volume.restrict q.openRegion)).prod (volume.restrict (Set.Icc (0 : ℝ) 1))) := by
        rw [Measure.prod_restrict, Measure.prod_restrict]
        exact ((hFfc.comp (((continuous_const.sub continuous_snd).smul (continuous_snd.comp continuous_fst)).add
          (continuous_snd.smul (continuous_fst.comp continuous_fst)))).continuousOn.integrableOn_compact
          ((q.closedRegion_isCompact.prod q.closedRegion_isCompact).prod isCompact_Icc)).mono_set
          (Set.prod_mono (Set.prod_mono q.openRegion_subset_closedRegion q.openRegion_subset_closedRegion) subset_rfl)
      calc ∫ y in q.openRegion, |f y - ∫ w in q.openRegion, f w|
          ≤ ∫ y in q.openRegion, Real.sqrt 2 * ∫ w in q.openRegion, ∫ u in Set.Icc (0 : ℝ) 1, Ff ((1 - u) • w + u • y) :=
            setIntegral_mono_on (((hfc.sub continuous_const).abs.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
              (hprod_ywu.integral_prod_left.integral_prod_left.const_mul (Real.sqrt 2)) hQ_meas hpt
        _ = Real.sqrt 2 * ∫ u in Set.Icc (0 : ℝ) 1, ∫ y in q.openRegion, ∫ w in q.openRegion, Ff ((1 - u) • w + u • y) := by
            rw [integral_const_mul]; congr 1
            rw [← integral_prod _ hprod_ywu.integral_prod_left, integral_integral_swap hprod_ywu]
            congr 1; funext u
            have hu_int : Integrable (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => Ff ((1 - u) • p.2 + u • p.1))
                ((volume.restrict q.openRegion).prod (volume.restrict q.openRegion)) := by
              rw [Measure.prod_restrict]
              exact ((hFfc.comp ((continuous_snd.const_smul (1 - u)).add (continuous_fst.const_smul u))).continuousOn.integrableOn_compact
                (q.closedRegion_isCompact.prod q.closedRegion_isCompact)).mono_set (Set.prod_mono q.openRegion_subset_closedRegion q.openRegion_subset_closedRegion)
            exact integral_prod _ hu_int
        _ ≤ Real.sqrt 2 * ∫ _u in Set.Icc (0 : ℝ) 1, (4 * ∫ z in q.openRegion, Ff z) := by
            refine mul_le_mul_of_nonneg_left (setIntegral_mono_on
              (hprod_ywu.integral_prod_right.congr (Eventually.of_forall fun u => by
                have hu_int : Integrable (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => Ff ((1 - u) • p.2 + u • p.1))
                    ((volume.restrict q.openRegion).prod (volume.restrict q.openRegion)) := by
                  rw [Measure.prod_restrict]
                  exact ((hFfc.comp ((continuous_snd.const_smul (1 - u)).add (continuous_fst.const_smul u))).continuousOn.integrableOn_compact
                    (q.closedRegion_isCompact.prod q.closedRegion_isCompact)).mono_set (Set.prod_mono q.openRegion_subset_closedRegion q.openRegion_subset_closedRegion)
                exact integral_prod _ hu_int))
              (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
              isClosed_Icc.measurableSet fun u hu => setIntegral_openRegion_convex_combo_le q hu.1 hu.2 hFfc hFfnn)
              (Real.sqrt_nonneg _)
        _ = 4 * Real.sqrt 2 * ∫ z in q.openRegion, (|f0 z| + |f1 z|) := by
            rw [setIntegral_const, Measure.real, Real.volume_Icc, sub_zero, ENNReal.toReal_ofReal zero_le_one, smul_eq_mul, one_mul]; ring
    have hd0_dev := hgrad_dev d0 d00 d01 hd0_c hd00_c hd01_c hd00 hd01
    have hd1_dev := hgrad_dev d1 d10 d11 hd1_c hd10_c hd11_c hd10 hd11
    have hpt2 : ∀ y ∈ q.openRegion,
        |(d0 y - d0_avg) * (y 0 - q.center 0) + (d1 y - d1_avg) * (y 1 - q.center 1)| ≤
        (1 / Real.sqrt 2) * (|d0 y - d0_avg| + |d1 y - d1_avg|) := fun y hy => by
      have htri := abs_add_le ((d0 y - d0_avg) * (y 0 - q.center 0)) ((d1 y - d1_avg) * (y 1 - q.center 1))
      rw [abs_mul, abs_mul] at htri
      have ha := mul_le_mul_of_nonneg_left (hdist_Q y hy 0) (abs_nonneg (d0 y - d0_avg))
      have hb := mul_le_mul_of_nonneg_left (hdist_Q y hy 1) (abs_nonneg (d1 y - d1_avg))
      linarith only [htri, ha, hb]
    have hi_abs : IntegrableOn (fun y => |(d0 y - d0_avg) * (y 0 - q.center 0) + (d1 y - d1_avg) * (y 1 - q.center 1)|) q.openRegion volume :=
      ((((hd0_c.sub continuous_const).mul ((continuous_apply 0).sub continuous_const)).add
        ((hd1_c.sub continuous_const).mul ((continuous_apply 1).sub continuous_const))).abs.continuousOn.integrableOn_compact
        q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
    have hi_d0 : IntegrableOn (fun y => |d0 y - d0_avg|) q.openRegion volume :=
      ((hd0_c.sub continuous_const).abs.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
    have hi_d1 : IntegrableOn (fun y => |d1 y - d1_avg|) q.openRegion volume :=
      ((hd1_c.sub continuous_const).abs.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
    have hrt_pos : 0 < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
    have hH_split : ∫ z in q.openRegion, H z =
        (∫ z in q.openRegion, (|d00 z| + |d01 z|)) + (∫ z in q.openRegion, (|d10 z| + |d11 z|)) := by
      have hi01 : IntegrableOn (fun z => |d00 z| + |d01 z|) q.openRegion volume :=
        ((hd00_c.abs.add hd01_c.abs).continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
      have hi10 : IntegrableOn (fun z => |d10 z| + |d11 z|) q.openRegion volume :=
        ((hd10_c.abs.add hd11_c.abs).continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
      rw [← integral_add hi01 hi10]
      refine setIntegral_congr_fun hQ_meas fun z _ => by dsimp only [H]; ring
    calc |∫ y in q.openRegion, ((d0 y - d0_avg) * (y 0 - q.center 0) + (d1 y - d1_avg) * (y 1 - q.center 1))|
        ≤ ∫ y in q.openRegion, |(d0 y - d0_avg) * (y 0 - q.center 0) + (d1 y - d1_avg) * (y 1 - q.center 1)| :=
          abs_integral_le_integral_abs
      _ ≤ ∫ y in q.openRegion, (1 / Real.sqrt 2) * (|d0 y - d0_avg| + |d1 y - d1_avg|) :=
          setIntegral_mono_on hi_abs ((hi_d0.add hi_d1).const_mul _) hQ_meas hpt2
      _ = (1 / Real.sqrt 2) * ((∫ y in q.openRegion, |d0 y - d0_avg|) + (∫ y in q.openRegion, |d1 y - d1_avg|)) := by
          rw [integral_const_mul, integral_add hi_d0 hi_d1]
      _ ≤ (1 / Real.sqrt 2) * (4 * Real.sqrt 2 * (∫ z in q.openRegion, (|d00 z| + |d01 z|)) +
            4 * Real.sqrt 2 * (∫ z in q.openRegion, (|d10 z| + |d11 z|))) :=
          mul_le_mul_of_nonneg_left (add_le_add hd0_dev hd1_dev) (by positivity)
      _ = 4 * ∫ z in q.openRegion, H z := by
          rw [hH_split]; field_simp [hrt_pos.ne']
  let C2 := |∫ y in q.openRegion, ((d0 y - d0_avg) * (y 0 - q.center 0) + (d1 y - d1_avg) * (y 1 - q.center 1))|
  have hpt_tot : ∀ x ∈ q.openRegion,
      |g x - (g_avg + d0_avg * (x 0 - q.center 0) + d1_avg * (x 1 - q.center 1))| ≤
      |∫ y in q.openRegion, (g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1))| + C2 := fun x _ => by
    rw [hident x]; exact abs_sub _ _
  have hi_L : IntegrableOn (fun x => |g x - (g_avg + d0_avg * (x 0 - q.center 0) + d1_avg * (x 1 - q.center 1))|) q.openRegion volume :=
    (((hg_c.sub ((continuous_const.add (continuous_const.mul ((continuous_apply 0).sub continuous_const))).add
      (continuous_const.mul ((continuous_apply 1).sub continuous_const)))).abs).continuousOn.integrableOn_compact
      q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
  have hi_T1 : IntegrableOn (fun x => |∫ y in q.openRegion, (g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1))|) q.openRegion volume := by
    have heq : (fun x : Fin 2 → ℝ => |∫ y in q.openRegion, (g x - g y - d0 y * (x 0 - y 0) - d1 y * (x 1 - y 1))|) =
        fun x => |(g x - (g_avg + d0_avg * (x 0 - q.center 0) + d1_avg * (x 1 - q.center 1))) +
          (∫ y in q.openRegion, ((d0 y - d0_avg) * (y 0 - q.center 0) + (d1 y - d1_avg) * (y 1 - q.center 1)))| := by
      funext x; congr 1; linarith only [hident x]
    rw [heq]
    exact ((((hg_c.sub ((continuous_const.add (continuous_const.mul ((continuous_apply 0).sub continuous_const))).add
      (continuous_const.mul ((continuous_apply 1).sub continuous_const)))).add continuous_const).abs).continuousOn.integrableOn_compact
      q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
  have hi_C2 : IntegrableOn (fun _ : Fin 2 → ℝ => C2) q.openRegion volume :=
    integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top)
  have hcomb := setIntegral_mono_on hi_L (hi_T1.add hi_C2) hQ_meas hpt_tot
  simp only [Pi.add_apply] at hcomb
  rw [integral_add hi_T1 hi_C2,
    setIntegral_const, Measure.real, hQ_vol, smul_eq_mul, one_mul] at hcomb
  have hH_nn : 0 ≤ ∫ z in q.openRegion, H z := setIntegral_nonneg hQ_meas fun z _ => hHnn z
  linarith only [hcomb, hT1, hT2, hH_nn]

/-- Radial contraction collar bound on a rotated unit square `q`:
if `f ∈ C¹(ℝ²)` vanishes on `q.innerBox`, then `∫_q |f| ≤ ∫_q (|∂₀ f| + |∂₁ f|)`. -/
theorem radial_contraction_openRegion_le (q : UnitSquare) {f d0 d1 : (Fin 2 → ℝ) → ℝ}
    (hf_c : Continuous f) (hd0_c : Continuous d0) (hd1_c : Continuous d1)
    (hd0 : ∀ x, HasDerivAt (fun s : ℝ => f (x + s • stdBasis2 0)) (d0 x) 0)
    (hd1 : ∀ x, HasDerivAt (fun s : ℝ => f (x + s • stdBasis2 1)) (d1 x) 0)
    (hzero : ∀ x ∈ q.innerBox, f x = 0) :
    ∫ x in q.openRegion, |f x| ≤ ∫ z in q.openRegion, (|d0 z| + |d1 z|) := by
  have hQ_meas := q.openRegion_measurableSet
  have hcenter_in : q.center ∈ q.openRegion := by
    change |Real.cos q.angle * (q.center 0 - q.center 0) + Real.sin q.angle * (q.center 1 - q.center 1)| < 1 / 2 ∧
      |-Real.sin q.angle * (q.center 0 - q.center 0) + Real.cos q.angle * (q.center 1 - q.center 1)| < 1 / 2
    simp
  have hdist_Q : ∀ x ∈ q.openRegion, ∀ a : Fin 2, |x a - q.center a| ≤ 1 := fun x hx a => by
    have hnorm : (x 0 - q.center 0) ^ 2 + (x 1 - q.center 1) ^ 2 < 1 / 2 := by
      have h := q.openRegion_subset_ball hx; unfold normSq2 at h; simpa [Pi.sub_apply] using h
    have hsq : (x a - q.center a) ^ 2 ≤ 1 := by
      fin_cases a
      · change (x 0 - q.center 0) ^ 2 ≤ 1; nlinarith only [hnorm, sq_nonneg (x 1 - q.center 1)]
      · change (x 1 - q.center 1) ^ 2 ≤ 1; nlinarith only [hnorm, sq_nonneg (x 0 - q.center 0)]
    rw [← sq_abs (x a - q.center a)] at hsq; nlinarith only [hsq, abs_nonneg (x a - q.center a)]
  have hp_in : ∀ x ∈ q.openRegion, (1 - (4 / 5 : ℝ)) • q.center + (4 / 5 : ℝ) • x ∈ q.innerBox := fun x hx => by
    have hstd : (rigidEquiv q.center q.angle).symm x ∈ stdOpenSquare := by
      rw [← q.preimage_openRegion, Set.mem_preimage, (rigidEquiv q.center q.angle).apply_symm_apply]; exact hx
    intro a _
    have hlin : (rigidEquiv q.center q.angle).symm ((1 - (4 / 5 : ℝ)) • q.center + (4 / 5 : ℝ) • x) a =
        (4 / 5 : ℝ) * (rigidEquiv q.center q.angle).symm x a := by
      fin_cases a <;> simp [rigidEquiv_symm_apply, vec2] <;> ring
    rw [hlin]
    have ha := hstd a (Set.mem_univ a); exact ⟨by linarith only [ha.1], by linarith only [ha.2]⟩
  have hpt : ∀ x ∈ q.openRegion, |f x| ≤ ∫ t in Set.Icc (4 / 5 : ℝ) 1, (|d0 ((1 - t) • q.center + t • x)| + |d1 ((1 - t) • q.center + t • x)|) := fun x hx => by
    let v : Fin 2 → ℝ := x - q.center
    have hseg_cx : Continuous (fun t : ℝ => (1 - t) • q.center + t • x) :=
      ((continuous_const.sub continuous_id).smul continuous_const).add (continuous_id.smul continuous_const)
    have hftc : f x = ∫ t in (4 / 5 : ℝ)..1, (v 0 * d0 ((1 - t) • q.center + t • x) + v 1 * d1 ((1 - t) • q.center + t • x)) := by
      have hint : IntervalIntegrable (fun t => (x 0 - q.center 0) * d0 ((1 - t) • q.center + t • x) + (x 1 - q.center 1) * d1 ((1 - t) • q.center + t • x)) volume (4 / 5) 1 :=
        ((continuous_const.mul (hd0_c.comp hseg_cx)).add (continuous_const.mul (hd1_c.comp hseg_cx))).intervalIntegrable (4 / 5) 1
      have h := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun t _ => hasDerivAt_segment_2D hd0_c hd1_c hd0 hd1 q.center x t) hint
      rw [hzero _ (hp_in x hx), sub_zero] at h
      dsimp only [v]
      simpa only [Pi.sub_apply, sub_self, zero_smul, one_smul, zero_add] using h.symm
    rw [hftc, integral_Icc_eq_integral_Ioc, ← intervalIntegral.integral_of_le (by norm_num : (4 / 5 : ℝ) ≤ 1)]
    refine (intervalIntegral.abs_integral_le_integral_abs (by norm_num)).trans
      (intervalIntegral.integral_mono_on (by norm_num)
        (((continuous_const.mul (hd0_c.comp hseg_cx)).add (continuous_const.mul (hd1_c.comp hseg_cx))).abs.intervalIntegrable _ _)
        (((hd0_c.abs.comp hseg_cx).add (hd1_c.abs.comp hseg_cx)).intervalIntegrable _ _) fun t _ => ?_)
    have htri := abs_add_le (v 0 * d0 ((1 - t) • q.center + t • x)) (v 1 * d1 ((1 - t) • q.center + t • x))
    rw [abs_mul, abs_mul] at htri
    have h0 := mul_le_mul_of_nonneg_right (hdist_Q x hx 0) (abs_nonneg (d0 ((1 - t) • q.center + t • x)))
    have h1 := mul_le_mul_of_nonneg_right (hdist_Q x hx 1) (abs_nonneg (d1 ((1 - t) • q.center + t • x)))
    change |x 0 - q.center 0| * _ + |x 1 - q.center 1| * _ ≥ _ at htri
    linarith only [htri, h0, h1]
  let G : (Fin 2 → ℝ) → ℝ := fun z => |d0 z| + |d1 z|
  have hGc : Continuous G := hd0_c.abs.add hd1_c.abs
  have hGnn : ∀ z, 0 ≤ G z := fun z => by dsimp only [G]; positivity
  have hprod : Integrable (fun p : (Fin 2 → ℝ) × ℝ => G ((1 - p.2) • q.center + p.2 • p.1))
      ((volume.restrict q.openRegion).prod (volume.restrict (Set.Icc (4 / 5 : ℝ) 1))) := by
    rw [Measure.prod_restrict]
    have hcont : Continuous (fun p : (Fin 2 → ℝ) × ℝ => G ((1 - p.2) • q.center + p.2 • p.1)) :=
      hGc.comp (((continuous_const.sub continuous_snd).smul continuous_const).add (continuous_snd.smul continuous_fst))
    exact (hcont.continuousOn.integrableOn_compact (q.closedRegion_isCompact.prod isCompact_Icc)).mono_set
      (Set.prod_mono q.openRegion_subset_closedRegion subset_rfl)
  calc ∫ x in q.openRegion, |f x|
      ≤ ∫ x in q.openRegion, ∫ t in Set.Icc (4 / 5 : ℝ) 1, G ((1 - t) • q.center + t • x) :=
        setIntegral_mono_on ((hf_c.abs.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
          hprod.integral_prod_left hQ_meas hpt
    _ = ∫ t in Set.Icc (4 / 5 : ℝ) 1, ∫ x in q.openRegion, G ((1 - t) • q.center + t • x) :=
        integral_integral_swap hprod
    _ ≤ ∫ _t in Set.Icc (4 / 5 : ℝ) 1, ((25 / 16 : ℝ) * ∫ z in q.openRegion, G z) := by
        refine setIntegral_mono_on hprod.integral_prod_right
          (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
          isClosed_Icc.measurableSet fun t ht => ?_
        have ht_pos : 0 < t := by linarith only [ht.1]
        have h := setIntegral_openRegion_homothety_le q ht_pos ht.2 hcenter_in hGc hGnn
        have hinv : 1 / t ^ 2 ≤ 25 / 16 := by rw [div_le_iff₀ (pow_pos ht_pos 2)]; nlinarith only [ht.1]
        exact h.trans (mul_le_mul_of_nonneg_right hinv (setIntegral_nonneg hQ_meas fun z _ => hGnn z))
    _ ≤ ∫ z in q.openRegion, G z := by
        rw [setIntegral_const, Measure.real, Real.volume_Icc, ENNReal.toReal_ofReal (by norm_num), smul_eq_mul]
        have hnn : 0 ≤ ∫ z in q.openRegion, G z := setIntegral_nonneg hQ_meas fun z _ => hGnn z
        nlinarith only [hnn]

end SquarePacking
