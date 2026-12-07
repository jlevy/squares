module

public import SquarePacking.Fourier.Averaging

/-! # The normalized Fejér detector

The kernel is defined on complex phases. Its coefficients count ordered
pairs of indices with a prescribed difference. This gives the exact pure-mode
mass of the product detector, and a Lipschitz estimate in chordal distance.
-/

@[expose] public section
noncomputable section

open scoped ComplexConjugate

namespace SquarePacking.Fourier

def fejer (M : ℕ) (z : ℂ) : ℝ := ‖∑ i : Fin M, z ^ i.val‖ ^ 2 / (M : ℝ) ^ 2

def fejerCoeff (M : ℕ) (j : ℤ) : ℝ := ((M - j.natAbs : ℕ) : ℝ) / (M : ℝ) ^ 2

def frequencies (M : ℕ) := Finset.Ioo (-(M : ℤ)) (M : ℤ)

private def difference {M : ℕ} (p : Fin M × Fin M) : ℤ := (p.1.val : ℤ) - p.2.val

private def fiberEquiv (M : ℕ) (n : ℤ) :
    {p : Fin M × Fin M // difference p = n} ≃ Fin (M - n.natAbs) := by
  cases n with
  | ofNat d =>
    refine ⟨fun ⟨⟨i, j⟩, h⟩ => ⟨j.val, ?_⟩, fun k => ⟨(⟨k.val + d, ?_⟩, ⟨k.val, ?_⟩), ?_⟩, ?_, ?_⟩
    · change (i.val : ℤ) - j.val = d at h
      change j.val < M - d
      omega
    · have h : k.val < M - d := k.isLt
      omega
    · have h : k.val < M - d := k.isLt
      omega
    · dsimp [difference]; omega
    · rintro ⟨⟨i, j⟩, h⟩
      change (i.val : ℤ) - j.val = d at h
      apply Subtype.ext
      exact Prod.ext (Fin.ext (by dsimp; omega)) rfl
    · intro k; rfl
  | negSucc d =>
    refine ⟨fun ⟨⟨i, j⟩, h⟩ => ⟨i.val, ?_⟩, fun k => ⟨(⟨k.val, ?_⟩, ⟨k.val + (d + 1), ?_⟩), ?_⟩,
      ?_, ?_⟩
    · change (i.val : ℤ) - j.val = Int.negSucc d at h
      change i.val < M - (d + 1)
      omega
    · have h : k.val < M - (d + 1) := k.isLt
      omega
    · have h : k.val < M - (d + 1) := k.isLt
      omega
    · dsimp [difference]; omega
    · rintro ⟨⟨i, j⟩, h⟩
      change (i.val : ℤ) - j.val = Int.negSucc d at h
      apply Subtype.ext
      exact Prod.ext rfl (Fin.ext (by dsimp; omega))
    · intro k; rfl

private theorem fiber_card (M : ℕ) (j : ℤ) :
    (Finset.univ.filter (fun p : Fin M × Fin M => difference p = j)).card = M - j.natAbs := by
  rw [← Fintype.card_subtype]
  simpa only [Fintype.card_fin] using Fintype.card_congr (fiberEquiv M j)

theorem fejer_expansion (M : ℕ) {z : ℂ} (hz : ‖z‖ = 1) :
    (fejer M z : ℂ) = ∑ j ∈ frequencies M, (fejerCoeff M j : ℂ) * z ^ j := by
  have hmap (p : Fin M × Fin M) (_ : p ∈ Finset.univ) : difference p ∈ frequencies M := by
    change difference p ∈ Finset.Ioo _ _
    rw [Finset.mem_Ioo]
    dsimp [difference]
    omega
  have hn : z ≠ 0 := norm_ne_zero_iff.mp (hz ▸ one_ne_zero)
  have hmode (p : Fin M × Fin M) : z ^ difference p = z ^ p.1.val * conj (z ^ p.2.val) := by
    rw [difference, zpow_sub₀ hn, zpow_natCast, zpow_natCast, div_eq_mul_inv, Complex.inv_eq_conj]
    simp [norm_pow, hz]
  have hgroup : (∑ j ∈ frequencies M, ((M - j.natAbs : ℕ) : ℂ) * z ^ j) =
      ∑ p : Fin M × Fin M, z ^ difference p := by
    rw [← Finset.sum_fiberwise_of_maps_to hmap]
    apply Finset.sum_congr rfl
    intro j _
    rw [← fiber_card, ← nsmul_eq_mul, ← Finset.sum_const]
    exact Finset.sum_congr rfl fun i hi => by rw [(Finset.mem_filter.mp hi).2]
  simp only [fejer, fejerCoeff, Complex.ofReal_div, Complex.ofReal_pow, Complex.ofReal_natCast]
  simp_rw [div_mul_eq_mul_div, ← Finset.sum_div, hgroup, hmode, Fintype.sum_prod_type,
    ← Finset.mul_sum, ← Finset.sum_mul, ← map_sum]
  rw [Complex.mul_conj']

@[simp] theorem fejer_one {M : ℕ} (hM : 0 < M) : fejer M 1 = 1 := by
  simp [fejer, (Nat.cast_pos.mpr hM : 0 < (M : ℝ)).ne']

theorem sum_fejerCoeff {M : ℕ} (hM : 0 < M) : ∑ j ∈ frequencies M, fejerCoeff M j = 1 := by
  have h := fejer_expansion M (z := 1) (by simp)
  simpa [fejer_one hM, ← Complex.ofReal_sum] using h.symm

theorem fejerCoeff_zero {M : ℕ} (hM : 0 < M) : fejerCoeff M 0 = 1 / M := by
  simp [fejerCoeff]
  field_simp [(Nat.cast_pos.mpr hM : 0 < (M : ℝ)).ne']

theorem fejer_bounds (M : ℕ) {z : ℂ} (hz : ‖z‖ ≤ 1) : 0 ≤ fejer M z ∧ fejer M z ≤ 1 := by
  have h (z : ℂ) (hz : ‖z‖ ≤ 1) : ‖∑ i : Fin M, z ^ i.val‖ ≤ M := calc
    _ ≤ ∑ i : Fin M, ‖z ^ i.val‖ := norm_sum_le ..
    _ ≤ ∑ _ : Fin M, (1 : ℝ) := Finset.sum_le_sum fun i _ => by
      rw [norm_pow]; exact pow_le_one₀ (norm_nonneg _) hz
    _ = _ := by simp
  refine ⟨by unfold fejer; positivity, ?_⟩
  by_cases he : M = 0
  · simp [he, fejer]
  · rw [fejer, div_le_one (sq_pos_of_pos (Nat.cast_pos.mpr (Nat.pos_of_ne_zero he)))]
    exact pow_le_pow_left₀ (norm_nonneg _) (h z hz) _

/-- The diagonal in either coordinate of the two-dimensional detector has mass $2/M-1/M^2$. -/
theorem fejer_pure_mode_mass {M : ℕ} (hM : 0 < M) :
    ∑ m ∈ frequencies M, ∑ n ∈ frequencies M,
      (if m = 0 ∨ n = 0 then fejerCoeff M m * fejerCoeff M n else 0) = 2 / M - 1 / (M : ℝ) ^ 2 := by
  have hz : (0 : ℤ) ∈ frequencies M := Finset.mem_Ioo.mpr
    ⟨neg_lt_zero.mpr (Int.natCast_pos.mpr hM), Int.natCast_pos.mpr hM⟩
  have hrow (m : ℤ) : (∑ n ∈ frequencies M,
      (if m = 0 ∨ n = 0 then fejerCoeff M m * fejerCoeff M n else 0)) =
      fejerCoeff M m * fejerCoeff M 0 +
        (if m = 0 then fejerCoeff M 0 * (1 - fejerCoeff M 0) else 0) := by
    by_cases hm : m = 0
    · subst m; simp [← Finset.mul_sum, sum_fejerCoeff hM]; ring
    · simp [hm, hz]
  simp_rw [hrow, Finset.sum_add_distrib, ← Finset.sum_mul, sum_fejerCoeff hM]
  simp [hz, fejerCoeff_zero hM]
  ring

private theorem norm_pow_sub_le {z w : ℂ} (hz : ‖z‖ ≤ 1) (hw : ‖w‖ ≤ 1) (n : ℕ) :
    ‖z ^ n - w ^ n‖ ≤ n * ‖z - w‖ := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [show z ^ (n + 1) - w ^ (n + 1) = z ^ n * (z - w) + (z ^ n - w ^ n) * w by ring]
    refine (norm_add_le ..).trans ?_
    rw [norm_mul, norm_mul, norm_pow, Nat.cast_succ]
    linarith [mul_le_of_le_one_left (norm_nonneg (z - w)) (pow_le_one₀ (n := n) (norm_nonneg _) hz),
      mul_le_of_le_one_right (norm_nonneg (z ^ n - w ^ n)) hw]

theorem fejer_lipschitz {M : ℕ} (hM : 0 < M) {z w : ℂ} (hz : ‖z‖ ≤ 1) (hw : ‖w‖ ≤ 1) :
    |fejer M z - fejer M w| ≤ 2 * M * ‖z - w‖ := by
  let S (z : ℂ) := ∑ i : Fin M, z ^ i.val
  have hm : (0 : ℝ) < M := Nat.cast_pos.mpr hM
  have hS {u : ℂ} (hu : ‖u‖ ≤ 1) : ‖S u‖ ≤ M := by
    have h := (div_le_one (sq_pos_of_pos hm)).mp (fejer_bounds M hu).2
    nlinarith [norm_nonneg (S u), show ‖S u‖^2 ≤ (M : ℝ) ^ 2 from h]
  have hd : ‖S z - S w‖ ≤ M ^ 2 * ‖z - w‖ := calc
    _ = ‖∑ i : Fin M, (z ^ i.val - w ^ i.val)‖ := by rw [Finset.sum_sub_distrib]
    _ ≤ ∑ i : Fin M, ‖z ^ i.val - w ^ i.val‖ := norm_sum_le ..
    _ ≤ ∑ _ : Fin M, (M : ℝ) * ‖z - w‖ := Finset.sum_le_sum fun i _ =>
      (norm_pow_sub_le hz hw i.val).trans (mul_le_mul_of_nonneg_right
        (by exact_mod_cast i.isLt.le) (norm_nonneg _))
    _ = _ := by simp; ring
  change |‖S z‖^2 / _ - ‖S w‖^2 / _| ≤ _
  rw [← sub_div, show ‖S z‖^2 - ‖S w‖^2 = (‖S z‖ - ‖S w‖) * (‖S z‖ + ‖S w‖) by ring,
    abs_div, abs_mul, abs_of_nonneg (add_nonneg (norm_nonneg _)
    (norm_nonneg _)), abs_of_nonneg (sq_nonneg (M : ℝ)), div_le_iff₀ (sq_pos_of_pos hm)]
  apply (mul_le_mul ((abs_norm_sub_norm_le ..).trans hd) (add_le_add (hS hz) (hS hw))
    (add_nonneg (norm_nonneg _) (norm_nonneg _)) (by positivity)).trans_eq
  ring

end SquarePacking.Fourier
