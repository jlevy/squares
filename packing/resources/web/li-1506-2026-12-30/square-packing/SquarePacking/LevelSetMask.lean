module

public import SquarePacking.Lower.ConvolutionPoincare

/-!
# Smooth Level-Set Product Mask and Fixed-Phase Harmonic Flux (`SquarePacking.LevelSetMask`)

Constructs the smooth level-set product mask for an unrestricted packing of rotated unit
squares in `[0, L]^2` from a single smoothed sine-tilt field across disjoint open level bands:
1. `sTilde` and `sTilde_props`: regularity, gradient `L¹` bound, quarter-disk lower bound,
   and inner-box exactness of the smoothed sine-tilt field;
2. `levelSetMask_bundle`: explicit `C³` mask `G` and `C¹` target `g0` at any cutoff scale
   `a ∈ (0, 1/8]`, satisfying derivative `L∞`/`L¹` bounds, cutoff and collar estimates,
   weighted approximation and gradient bounds, and far-shell tail control;
3. `fixed_phase_harmonic_flux`: tile weights `b : UnitSquare → ℝ` in `[0, 1]` controlling
   the fixed-phase harmonic kernel `-∫_q H₁₂(δ; x) dx` linearly in `wastedArea P`.
-/

@[expose] public section

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

/-! ## Section 1: Explicit Universal Constants and the Smoothed Sine-Tilt Field -/

/-- Explicit derivative bound constant for the smooth level-set product mask. -/
def C_mask : ℝ := (200 * K1_mol2D ^ 2 + 200 * K2_mol2D + 200 * K1_mol2D + 100) * C_con + K1_mol2D

/-- Explicit weighted approximation, collar, and tail constant for the level-set mask. -/
def C_mask_weighted : ℝ := (3000 + 200 * K1_mol2D) * C_con

/-- Explicit constant for the fixed-phase harmonic flux inequality. -/
def C_flux : ℝ := 1 + 41 * C_mask + 28 * C_mask_weighted

theorem C_mask_pos : 0 < C_mask := by
  unfold C_mask K1_mol2D K2_mol2D; have := C_con_pos; positivity

theorem C_mask_weighted_pos : 0 < C_mask_weighted := by
  unfold C_mask_weighted K1_mol2D; have := C_con_pos; positivity

theorem C_flux_pos : 0 < C_flux := by
  unfold C_flux; have := C_mask_pos; have := C_mask_weighted_pos; positivity

/-- Smoothed sine-tilt field `mol2D (1/20) * tileField P (truncSinWeight 1)`. -/
def sTilde {L : ℝ} (P : Packing L) : (Fin 2 → ℝ) → ℝ :=
  smoothTileField P (truncSinWeight 1)

/-- First axial partial derivative of `sTilde P`. -/
def sTilde_d1 {L : ℝ} (P : Packing L) (a : Fin 2) : (Fin 2 → ℝ) → ℝ :=
  smoothTileField_d1 P (truncSinWeight 1) a

/-- Regularity, support, gradient `L¹` bound, quarter-disk lower bound, and inner-box identity
for `sTilde P`. -/
theorem sTilde_props {L : ℝ} (hL : 0 < L) (P : Packing L) :
    Continuous (sTilde P) ∧
    (∀ a, Continuous (sTilde_d1 P a)) ∧
    (∀ x, 0 ≤ sTilde P x ∧ sTilde P x ≤ 1) ∧
    (∀ x, L + 2 ≤ max |x 0| |x 1| → sTilde P x = 0) ∧
    (∀ a x, L + 2 ≤ max |x 0| |x 1| → sTilde_d1 P a x = 0) ∧
    (∀ a x, HasDerivAt (fun s : ℝ => sTilde P (x + s • stdBasis2 a)) (sTilde_d1 P a x) 0) ∧
    (∀ a, Integrable (sTilde_d1 P a) volume ∧ ∫ x, |sTilde_d1 P a x| ≤ C_con * wastedArea P) ∧
    (∀ q ∈ P.squares, ∀ x ∈ q.openRegion, sinTilt q.angle ≤ 4 * sTilde P x) ∧
    (∀ q ∈ P.squares, ∀ x ∈ q.innerBox, sTilde P x = sinTilt q.angle) := by
  let w := truncSinWeight 1
  have hw := truncSinWeight_isC4 zero_le_one
  have hreg := smoothTileField_regularity P w
  have hg0 := tilt_gradient_bound hL P w hw 0
  have hg1 := tilt_gradient_bound hL P w hw 1
  have hw_eq : ∀ α : ℝ, truncSinWeight 1 α = sinTilt α := fun α => by
    unfold truncSinWeight
    have hb := (sinTilt_bounds α).2.1
    exact min_eq_left (hb.trans (div_le_one_of_le₀
      (by rw [← Real.sqrt_one]; exact Real.sqrt_le_sqrt (by norm_num)) (Real.sqrt_nonneg _)))
  have hnot_sym : ∀ x : Fin 2 → ℝ, L + 2 ≤ max |x 0| |x 1| → x ∉ symBox (L + 1) := fun x hx hm => by
    rcases le_max_iff.mp hx with h0 | h1
    · linarith only [h0, hm.1]
    · linarith only [h1, hm.2]
  have hmol_int : Integrable (mol2D (1 / 20)) volume := by
    refine (mol2D_continuous (1 / 20)).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_univ_pi fun _ => isCompact_Icc (a := -(1 / 20 : ℝ)) (b := 1 / 20)) fun z hz => ?_)
    by_contra hnot; apply hz; rw [Set.mem_univ_pi] at hnot; push Not at hnot; rcases hnot with ⟨i, hi⟩
    rw [Set.mem_Icc, not_and_or, not_le, not_le] at hi
    refine mol2D_zero_of_normSq_ge (by norm_num) ?_
    fin_cases i
    · change z 0 < -(1 / 20 : ℝ) ∨ 1 / 20 < z 0 at hi
      rcases hi with h | h <;> nlinarith only [h, sq_nonneg (z 1)]
    · change z 1 < -(1 / 20 : ℝ) ∨ 1 / 20 < z 1 at hi
      rcases hi with h | h <;> nlinarith only [h, sq_nonneg (z 0)]
  refine ⟨hreg.1, hreg.2.1, ?_, fun x hx => hreg.2.2.2.1 x (hnot_sym x hx),
    fun a x hx => hreg.2.2.2.2 a x (hnot_sym x hx), hreg.2.2.1, ?_, ?_, ?_⟩
  · intro x; unfold sTilde; rw [smoothTileField_eq_sum]
    constructor
    · exact Finset.sum_nonneg fun q _ => mul_nonneg (by rw [hw_eq]; exact (sinTilt_bounds _).1)
        (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => mol2D_nonneg (by norm_num) _)
    · have hsub_int : Integrable (fun y : Fin 2 → ℝ => mol2D (1 / 20) (x - y)) volume := hmol_int.comp_sub_left x
      calc ∑ q ∈ P.squares, truncSinWeight 1 q.angle * ∫ y in q.openRegion, mol2D (1 / 20) (x - y)
          ≤ ∑ q ∈ P.squares, 1 * ∫ y in q.openRegion, mol2D (1 / 20) (x - y) := by
            refine Finset.sum_le_sum fun q _ => mul_le_mul_of_nonneg_right ?_
              (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => mol2D_nonneg (by norm_num) _)
            rw [hw_eq]
            exact (sinTilt_bounds _).2.1.trans (div_le_one_of_le₀
              (by rw [← Real.sqrt_one]; exact Real.sqrt_le_sqrt (by norm_num)) (Real.sqrt_nonneg _))
        _ = ∫ y in ⋃ q ∈ P.squares, q.openRegion, mol2D (1 / 20) (x - y) := by
            simp_rw [one_mul]
            rw [← integral_biUnion_finset P.squares (fun q _ => q.openRegion_measurableSet)
              P.pairwiseDisjoint (fun q _ => hsub_int.integrableOn)]
        _ ≤ ∫ y : Fin 2 → ℝ, mol2D (1 / 20) (x - y) :=
            setIntegral_le_integral hsub_int (Eventually.of_forall fun _ => mol2D_nonneg (by norm_num) _)
        _ = 1 := by rw [integral_sub_left_eq_self (mol2D (1 / 20)) volume x, integral_mol2D (by norm_num)]
  · intro a; fin_cases a
    · change Integrable (smoothTileField_d1 P (truncSinWeight 1) 0) volume ∧
        ∫ x, |smoothTileField_d1 P (truncSinWeight 1) 0 x| ≤ C_con * wastedArea P
      exact ⟨hg0.2.1, by simpa only [mul_one] using hg0.2.2⟩
    · change Integrable (smoothTileField_d1 P (truncSinWeight 1) 1) volume ∧
        ∫ x, |smoothTileField_d1 P (truncSinWeight 1) 1 x| ≤ C_con * wastedArea P
      exact ⟨hg1.2.1, by simpa only [mul_one] using hg1.2.2⟩
  · intro q hq x hx; unfold sTilde; rw [smoothTileField_eq_sum]
    have hqd := quarter_disk_lemma q (by norm_num : (0 : ℝ) < 1 / 20) (by norm_num) (q.openRegion_subset_closedRegion hx)
    have hsingle : truncSinWeight 1 q.angle * ∫ y in q.openRegion, mol2D (1 / 20) (x - y) ≤
        ∑ q' ∈ P.squares, truncSinWeight 1 q'.angle * ∫ y in q'.openRegion, mol2D (1 / 20) (x - y) :=
      Finset.single_le_sum
        (f := fun q' : UnitSquare => truncSinWeight 1 q'.angle * ∫ y in q'.openRegion, mol2D (1 / 20) (x - y))
        (fun q' _ => mul_nonneg (by rw [hw_eq]; exact (sinTilt_bounds _).1)
          (setIntegral_nonneg q'.openRegion_measurableSet fun _ _ => mol2D_nonneg (by norm_num) _)) hq
    rw [hw_eq] at hsingle
    have hmul := mul_le_mul_of_nonneg_left hqd (sinTilt_bounds q.angle).1
    calc sinTilt q.angle = 4 * (sinTilt q.angle * (1 / 4 : ℝ)) := by ring
      _ ≤ 4 * (sinTilt q.angle * ∫ y in q.openRegion, mol2D (1 / 20) (x - y)) :=
          mul_le_mul_of_nonneg_left hmul (by norm_num)
      _ ≤ 4 * ∑ q' ∈ P.squares, truncSinWeight 1 q'.angle * ∫ y in q'.openRegion, mol2D (1 / 20) (x - y) :=
          mul_le_mul_of_nonneg_left hsingle (by norm_num)
  · intro q hq x hx
    unfold sTilde; rw [smoothTileField_eq_on_innerBox P (truncSinWeight 1) hq hx, hw_eq]

/-! ## Section 2: Smooth Level-Set Product Mask Bundle -/

/-- Smooth level-set product mask bundle at cutoff scale `a ∈ (0, 1/8]`.
Constructs a `C³` mask `G : (Fin 2 → ℝ) → ℝ` (`0 ≤ G ≤ 1`, `G = 1` outside `symBox (L + 3 + 1/a)`),
its partial derivatives `d1, d2, d3` (with `d2 i j = d2 j i`), and a `C¹` target `g0` (`0 ≤ g0 ≤ 1`),
satisfying derivative `L∞`/`L¹` bounds, cutoff and collar estimates, weighted approximation and
gradient bounds, and far-shell tail control. -/
theorem levelSetMask_bundle {L a : ℝ} (hL : 0 < L) (ha0 : 0 < a) (ha1 : a ≤ 1 / 8)
    (P : Packing L) :
    let D := wastedArea P
    let R_supp := L + 3 + 1 / a
    ∃ (G g0 : (Fin 2 → ℝ) → ℝ)
      (d1 : Fin 2 → (Fin 2 → ℝ) → ℝ)
      (d2 : Fin 2 → Fin 2 → (Fin 2 → ℝ) → ℝ)
      (d3 : Fin 2 → Fin 2 → Fin 2 → (Fin 2 → ℝ) → ℝ),
      (Continuous G ∧ Continuous g0 ∧ (∀ i, Continuous (d1 i)) ∧
        (∀ i j, Continuous (d2 i j)) ∧ (∀ i j l, Continuous (d3 i j l))) ∧
      ((∀ x, 0 ≤ G x ∧ G x ≤ 1) ∧ (∀ x, 0 ≤ g0 x ∧ g0 x ≤ 1) ∧
        (∀ x, x ∉ symBox R_supp → G x = 1) ∧
        (∀ i j x, d2 i j x = d2 j i x)) ∧
      ((∀ i x, HasDerivAt (fun s : ℝ => G (x + s • stdBasis2 i)) (d1 i x) 0) ∧
        (∀ i j x, HasDerivAt (fun s : ℝ => d1 i (x + s • stdBasis2 j)) (d2 i j x) 0) ∧
        (∀ i j l x, HasDerivAt (fun s : ℝ => d2 i j (x + s • stdBasis2 l)) (d3 i j l x) 0)) ∧
      ((∀ i x, |d1 i x| ≤ C_mask) ∧
        (∀ i, Integrable (d1 i) volume ∧ ∫ x, |d1 i x| ≤ (C_mask / a) * D) ∧
        (∀ i j, Integrable (d2 i j) volume ∧ ∫ x, |d2 i j x| ≤ C_mask * D) ∧
        (∀ i j l, Integrable (d3 i j l) volume ∧ ∫ x, |d3 i j l x| ≤ C_mask * D)) ∧
      ((∀ q ∈ P.squares, a ≤ sinTilt q.angle → ∀ x ∈ q.openRegion, g0 x = 0) ∧
        (∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ a / 16),
          (1 - ∫ x in q.openRegion, g0 x) * (sinTilt q.angle) ^ 2 ≤ C_mask_weighted * D)) ∧
      ((∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x| ≤ C_mask_weighted * D) ∧
        (∀ i, ∑ q ∈ P.squares, sinTilt q.angle * ∫ x in q.openRegion, |d1 i x| ≤ C_mask_weighted * D)) ∧
      (∑ q ∈ P.squares.filter (fun q => 8 * a < sinTilt q.angle),
        sinTilt q.angle * ∫ x in q.openRegion, G x ≤ (C_mask_weighted / a) * D) := by
  intro D R_supp
  classical
  -- Step 1: Geometric scale ladder `μ j = 4^j * a` (`j < M`, `M ≥ 2`, `μ (M - 1) ∈ (1/8, 1/2]`)
  have hex_top : ∃ n : ℕ, (1 / 8 : ℝ) < (4 : ℝ) ^ n * a := by
    obtain ⟨N, hN⟩ := exists_nat_gt (1 / (8 * a))
    refine ⟨N, ?_⟩
    have h4_all : ∀ n : ℕ, (n : ℝ) ≤ (4 : ℝ) ^ n := fun n => by
      induction n with
      | zero => norm_num
      | succ n ihn =>
        have h1 : (1 : ℝ) ≤ (4 : ℝ) ^ n := one_le_pow₀ (by norm_num)
        calc ((n + 1 : ℕ) : ℝ) = (n : ℝ) + 1 := by push_cast; ring
          _ ≤ (4 : ℝ) ^ n + (4 : ℝ) ^ n := add_le_add ihn h1
          _ ≤ (4 : ℝ) ^ (n + 1) := by rw [pow_succ]; linarith only [h1]
    have h4 : (N : ℝ) ≤ (4 : ℝ) ^ N := h4_all N
    have h1 : 1 / 8 < (N : ℝ) * a := by
      have h' : 1 < (N : ℝ) * (8 * a) := (div_lt_iff₀ (by positivity : (0 : ℝ) < 8 * a)).mp hN
      linarith only [h']
    linarith only [h1, mul_le_mul_of_nonneg_right h4 ha0.le]
  let m_top : ℕ := Nat.find hex_top
  have hm_top_gt : (1 / 8 : ℝ) < (4 : ℝ) ^ m_top * a := Nat.find_spec hex_top
  have hm_top_pos : 1 ≤ m_top := by
    by_contra h0; push Not at h0
    have hm0 : m_top = 0 := by omega
    rw [hm0, pow_zero, one_mul] at hm_top_gt; linarith only [hm_top_gt, ha1]
  have hm_top_le : (4 : ℝ) ^ m_top * a ≤ 1 / 2 := by
    have hprev : ¬ ((1 / 8 : ℝ) < (4 : ℝ) ^ (m_top - 1) * a) := Nat.find_min hex_top (by omega)
    push Not at hprev
    have hpow : (4 : ℝ) ^ m_top = 4 * (4 : ℝ) ^ (m_top - 1) := by
      conv_lhs => rw [show m_top = (m_top - 1) + 1 by omega, pow_succ, mul_comm]
    rw [hpow]; linarith only [hprev]
  let M : ℕ := m_top + 1
  have hM2 : 2 ≤ M := by omega
  let μ : ℕ → ℝ := fun j => (4 : ℝ) ^ j * a
  let Rj : ℕ → ℝ := fun j => 1 / μ j
  have hμ_pos : ∀ j, 0 < μ j := fun j => by dsimp only [μ]; positivity
  have hμ_ge_a : ∀ j, a ≤ μ j := fun j => by
    dsimp only [μ]; have h1 : (1 : ℝ) ≤ (4 : ℝ) ^ j := one_le_pow₀ (by norm_num); nlinarith only [h1, ha0]
  have hμ_le_half : ∀ j < M, μ j ≤ 1 / 2 := fun j hj => by
    dsimp only [μ]
    have hpow : (4 : ℝ) ^ j ≤ (4 : ℝ) ^ m_top := pow_le_pow_right₀ (by norm_num) (by omega)
    exact (mul_le_mul_of_nonneg_right hpow ha0.le).trans hm_top_le
  have hμ_top_gt : (1 / 8 : ℝ) < μ (M - 1) := by
    dsimp only [μ, M]; simpa using hm_top_gt
  have hRj_pos : ∀ j, 0 < Rj j := fun j => by dsimp only [Rj]; exact one_div_pos.mpr (hμ_pos j)
  have hRj_le : ∀ j, Rj j ≤ 1 / a := fun j => by
    dsimp only [Rj]; exact one_div_le_one_div_of_le ha0 (hμ_ge_a j)
  -- Step 2: Single smoothed tilt field `sT` and pairwise disjoint open level bands `Ω j`
  let sT := sTilde P
  let dsT := sTilde_d1 P
  have hsT := sTilde_props hL P
  let Ω : ℕ → Set (Fin 2 → ℝ) := fun j => {x | (1 / 16 : ℝ) * μ j < sT x ∧ sT x < (1 / 4 : ℝ) * μ j}
  have hΩ_meas : ∀ j, MeasurableSet (Ω j) := fun j =>
    (isOpen_lt continuous_const hsT.1).measurableSet.inter (isOpen_lt hsT.1 continuous_const).measurableSet
  have hΩ_disj : Pairwise fun j1 j2 : ℕ => Disjoint (Ω j1) (Ω j2) := by
    intro j1 j2 hne
    rw [Set.disjoint_left]; intro x h1 h2
    rcases lt_or_gt_of_ne hne with hlt | hgt
    · have h4 : 4 * μ j1 ≤ μ j2 := by
        dsimp only [μ]
        have hp : (4 : ℝ) ^ (j1 + 1) ≤ (4 : ℝ) ^ j2 := pow_le_pow_right₀ (by norm_num) hlt
        rw [pow_succ'] at hp; nlinarith only [hp, ha0]
      linarith only [h1.2, h2.1, h4]
    · have h4 : 4 * μ j2 ≤ μ j1 := by
        dsimp only [μ]
        have hp : (4 : ℝ) ^ (j2 + 1) ≤ (4 : ℝ) ^ j1 := pow_le_pow_right₀ (by norm_num) hgt
        rw [pow_succ'] at hp; nlinarith only [hp, ha0]
      linarith only [h2.2, h1.1, h4]
  let B : ℕ → ℝ := fun j => ∫ x in Ω j, (|dsT 0 x| + |dsT 1 x|)
  have hB_nn : ∀ j, 0 ≤ B j := fun j => setIntegral_nonneg (hΩ_meas j) fun _ _ => by positivity
  have hdsT_sum_int : Integrable (fun x => |dsT 0 x| + |dsT 1 x|) volume :=
    (hsT.2.2.2.2.2.2.1 0).1.abs.add (hsT.2.2.2.2.2.2.1 1).1.abs
  have hB_sum_le : ∑ j ∈ Finset.range M, B j ≤ 2 * C_con * D := by
    have hbi := integral_biUnion_finset (Finset.range M) (fun j _ => hΩ_meas j)
      (fun j1 _ j2 _ hne => hΩ_disj hne) (fun j _ => hdsT_sum_int.integrableOn)
    rw [← hbi]
    calc ∫ x in ⋃ j ∈ Finset.range M, Ω j, (|dsT 0 x| + |dsT 1 x|)
        ≤ ∫ x : Fin 2 → ℝ, (|dsT 0 x| + |dsT 1 x|) :=
          setIntegral_le_integral hdsT_sum_int (Eventually.of_forall fun _ => by positivity)
      _ = (∫ x, |dsT 0 x|) + (∫ x, |dsT 1 x|) :=
          integral_add (hsT.2.2.2.2.2.2.1 0).1.abs (hsT.2.2.2.2.2.2.1 1).1.abs
      _ ≤ C_con * D + C_con * D := add_le_add (hsT.2.2.2.2.2.2.1 0).2 (hsT.2.2.2.2.2.2.1 1).2
      _ = 2 * C_con * D := by ring
  -- Step 3: `C¹_c` pre-shells `F0 j x := eta9 (4 * sT x / μ j)` and mollified shells `F j`
  let F0 : ℕ → (Fin 2 → ℝ) → ℝ := fun j x => eta9 (4 * sT x / μ j)
  let F0_d1 : ℕ → Fin 2 → (Fin 2 → ℝ) → ℝ := fun j i x => (4 / μ j) * eta9_d1 (4 * sT x / μ j) * dsT i x
  let F : ℕ → (Fin 2 → ℝ) → ℝ := fun j => conv2D (mol2D (Rj j)) (F0 j)
  let F_d1 : ℕ → Fin 2 → (Fin 2 → ℝ) → ℝ := fun j i => conv2D (mol2D_d1 (Rj j) i) (F0 j)
  let F_d2 : ℕ → Fin 2 → Fin 2 → (Fin 2 → ℝ) → ℝ := fun j i1 i2 => conv2D (mol2D_d2 (Rj j) i1 i2) (F0 j)
  let F_d3 : ℕ → Fin 2 → Fin 2 → Fin 2 → (Fin 2 → ℝ) → ℝ := fun j i1 i2 i3 => conv2D (mol2D_d2 (Rj j) i2 i3) (F0_d1 j i1)
  have hη_c : Continuous eta9 := continuous_iff_continuousAt.mpr fun t => (eta9_hasDerivAt_all t).1.continuousAt
  have hη1_c : Continuous eta9_d1 := continuous_iff_continuousAt.mpr fun t => (eta9_hasDerivAt_all t).2.1.continuousAt
  have hF0_props : ∀ j : ℕ,
      Continuous (F0 j) ∧ (∀ i, Continuous (F0_d1 j i)) ∧
      (∀ x, 0 ≤ F0 j x ∧ F0 j x ≤ 1) ∧
      (∀ x, L + 2 ≤ max |x 0| |x 1| → F0 j x = 0) ∧
      (∀ i x, L + 2 ≤ max |x 0| |x 1| → F0_d1 j i x = 0) ∧
      (∀ i x, HasDerivAt (fun s : ℝ => F0 j (x + s • stdBasis2 i)) (F0_d1 j i x) 0) ∧
      (∀ i, Integrable (F0_d1 j i) volume ∧ ∫ x, |F0_d1 j i x| ≤ (20 / μ j) * B j) ∧
      ((∫ x, |F0_d1 j 0 x|) + (∫ x, |F0_d1 j 1 x|) ≤ (20 / μ j) * B j) := fun j => by
    have hμj := hμ_pos j
    have hF0c : Continuous (F0 j) := hη_c.comp ((continuous_const.mul hsT.1).div_const (μ j))
    have hF0d1c : ∀ i, Continuous (F0_d1 j i) := fun i =>
      (continuous_const.mul (hη1_c.comp ((continuous_const.mul hsT.1).div_const (μ j)))).mul (hsT.2.1 i)
    have hF0bd : ∀ x, 0 ≤ F0 j x ∧ F0 j x ≤ 1 := fun x => (eta9_bounds _).1
    have hF0supp : ∀ x, L + 2 ≤ max |x 0| |x 1| → F0 j x = 0 := fun x hx => by
      dsimp only [F0, sT]; rw [hsT.2.2.2.1 x hx, mul_zero, zero_div]; unfold eta9; norm_num
    have hF0d1supp : ∀ i x, L + 2 ≤ max |x 0| |x 1| → F0_d1 j i x = 0 := fun i x hx => by
      dsimp only [F0_d1, dsT]; rw [hsT.2.2.2.2.1 i x hx, mul_zero]
    have hF0der : ∀ i x, HasDerivAt (fun s : ℝ => F0 j (x + s • stdBasis2 i)) (F0_d1 j i x) 0 := fun i x => by
      have hlin := ((hsT.2.2.2.2.2.1 i x).const_mul 4).div_const (μ j)
      have heta := (eta9_hasDerivAt_all (4 * sTilde P (x + (0 : ℝ) • stdBasis2 i) / μ j)).1
      have hc := heta.comp 0 hlin
      have hder : eta9_d1 (4 * sTilde P (x + (0 : ℝ) • stdBasis2 i) / μ j) * (4 * sTilde_d1 P i x / μ j) = F0_d1 j i x := by
        dsimp only [F0_d1, sT, dsT]; simp only [zero_smul, add_zero]; ring
      exact hc.congr_deriv hder
    have hpt_band : ∀ i x, |F0_d1 j i x| ≤ (Ω j).indicator (fun z => (20 / μ j) * |dsT i z|) x := fun i x => by
      dsimp only [F0_d1]
      by_cases hmem : x ∈ Ω j
      · rw [Set.indicator_of_mem hmem, abs_mul, abs_mul, abs_of_pos (by positivity : 0 < 4 / μ j),
          abs_of_nonneg (eta9_bounds _).2.1.1]
        have hle5 := (eta9_bounds (4 * sT x / μ j)).2.1.2
        have h1 : (4 / μ j) * eta9_d1 (4 * sT x / μ j) ≤ 20 / μ j := by
          calc (4 / μ j) * eta9_d1 (4 * sT x / μ j) ≤ (4 / μ j) * 5 := mul_le_mul_of_nonneg_left hle5 (by positivity)
            _ = 20 / μ j := by ring
        exact mul_le_mul_of_nonneg_right h1 (abs_nonneg _)
      · rw [Set.indicator_of_notMem hmem]
        have hzero : eta9_d1 (4 * sT x / μ j) = 0 := by
          unfold eta9_d1
          have hnot : ¬ (1 / 2 < 4 * sT x / μ j ∧ 4 * sT x / μ j < 1) := by
            intro h; apply hmem
            have h1 : (1 / 8 : ℝ) * μ j < sT x := by have := (lt_div_iff₀ hμj).mp h.1; linarith only [this]
            have h2 : sT x < (1 / 4 : ℝ) * μ j := by have := (div_lt_iff₀ hμj).mp h.2; linarith only [this]
            exact ⟨by linarith only [h1, hμj], h2⟩
          simp only [hnot, ↓reduceIte]
        rw [hzero, mul_zero, zero_mul, abs_zero]
    have hF0d1_int : ∀ i, Integrable (F0_d1 j i) volume := fun i => by
      refine (hF0d1c i).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
        (isCompact_univ_pi fun _ => isCompact_Icc (a := -(L + 2)) (b := L + 2)) fun x hx => ?_)
      by_contra hnot; apply hx; apply hF0d1supp
      rw [Set.mem_univ_pi] at hnot; push Not at hnot; rcases hnot with ⟨b, hb⟩
      rw [Set.mem_Icc, not_and_or, not_le, not_le] at hb
      fin_cases b
      · exact le_trans (by rcases hb with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_left _ _)
      · exact le_trans (by rcases hb with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_right _ _)
    have hsum_L1 : (∫ x, |F0_d1 j 0 x|) + (∫ x, |F0_d1 j 1 x|) ≤ (20 / μ j) * B j := by
      rw [← integral_add (hF0d1_int 0).abs (hF0d1_int 1).abs]
      have hdom : Integrable ((Ω j).indicator (fun z => (20 / μ j) * (|dsT 0 z| + |dsT 1 z|))) volume :=
        (hdsT_sum_int.const_mul (20 / μ j)).indicator (hΩ_meas j)
      calc ∫ x, (|F0_d1 j 0 x| + |F0_d1 j 1 x|)
          ≤ ∫ x, (Ω j).indicator (fun z => (20 / μ j) * (|dsT 0 z| + |dsT 1 z|)) x := by
            refine integral_mono ((hF0d1_int 0).abs.add (hF0d1_int 1).abs) hdom fun x => ?_
            have h0 := hpt_band 0 x; have h1 := hpt_band 1 x
            by_cases hm : x ∈ Ω j
            · simp only [Set.indicator_of_mem hm] at h0 h1 ⊢; linarith only [h0, h1]
            · simp only [Set.indicator_of_notMem hm] at h0 h1 ⊢; linarith only [h0, h1]
        _ = (20 / μ j) * B j := by rw [integral_indicator (hΩ_meas j), integral_const_mul]
    have heach_L1 : ∀ i, ∫ x, |F0_d1 j i x| ≤ (20 / μ j) * B j := fun i => by
      have h0nn : 0 ≤ ∫ x, |F0_d1 j 0 x| := integral_nonneg fun _ => abs_nonneg _
      have h1nn : 0 ≤ ∫ x, |F0_d1 j 1 x| := integral_nonneg fun _ => abs_nonneg _
      fin_cases i
      · change ∫ x, |F0_d1 j 0 x| ≤ _; linarith only [hsum_L1, h1nn]
      · change ∫ x, |F0_d1 j 1 x| ≤ _; linarith only [hsum_L1, h0nn]
    exact ⟨hF0c, hF0d1c, hF0bd, hF0supp, hF0d1supp, hF0der, fun i => ⟨hF0d1_int i, heach_L1 i⟩, hsum_L1⟩
  have hK1_pos : (0 : ℝ) < K1_mol2D := by unfold K1_mol2D; norm_num
  have hK2_pos : (0 : ℝ) < K2_mol2D := by unfold K2_mol2D; norm_num
  -- Step 4: Mollified shell `F j` `C³_c` bounds
  have hF_props : ∀ j : ℕ,
      (Continuous (F j) ∧ (∀ i, Continuous (F_d1 j i)) ∧
        (∀ i1 i2, Continuous (F_d2 j i1 i2)) ∧ (∀ i1 i2 i3, Continuous (F_d3 j i1 i2 i3))) ∧
      ((∀ x, 0 ≤ F j x ∧ F j x ≤ 1) ∧
        (∀ x, L + 2 + Rj j ≤ max |x 0| |x 1| → F j x = 0) ∧
        (∀ i x, L + 2 + Rj j ≤ max |x 0| |x 1| → F_d1 j i x = 0) ∧
        (∀ i1 i2 x, L + 2 + Rj j ≤ max |x 0| |x 1| → F_d2 j i1 i2 x = 0) ∧
        (∀ i1 i2 i3 x, L + 2 + Rj j ≤ max |x 0| |x 1| → F_d3 j i1 i2 i3 x = 0) ∧
        (∀ i1 i2 x, F_d2 j i1 i2 x = F_d2 j i2 i1 x)) ∧
      ((∀ i x, HasDerivAt (fun s : ℝ => F j (x + s • stdBasis2 i)) (F_d1 j i x) 0) ∧
        (∀ i1 i2 x, HasDerivAt (fun s : ℝ => F_d1 j i1 (x + s • stdBasis2 i2)) (F_d2 j i1 i2 x) 0) ∧
        (∀ i1 i2 i3 x, HasDerivAt (fun s : ℝ => F_d2 j i1 i2 (x + s • stdBasis2 i3)) (F_d3 j i1 i2 i3 x) 0)) ∧
      ((∀ i x, |F_d1 j i x| ≤ K1_mol2D * μ j) ∧
        (∀ i1 i2 x, |F_d2 j i1 i2 x| ≤ K2_mol2D * (μ j) ^ 2) ∧
        (∀ i, Integrable (F_d1 j i) volume ∧ ∫ x, |F_d1 j i x| ≤ (20 / μ j) * B j) ∧
        (∀ i1 i2, Integrable (F_d2 j i1 i2) volume ∧ ∫ x, |F_d2 j i1 i2 x| ≤ 20 * K1_mol2D * B j) ∧
        (∀ i1 i2 i3, Integrable (F_d3 j i1 i2 i3) volume ∧ ∫ x, |F_d3 j i1 i2 i3 x| ≤ 20 * K2_mol2D * μ j * B j) ∧
        (Integrable (fun x => F j x - F0 j x) volume ∧ ∫ x, |F j x - F0 j x| ≤ (20 / (μ j) ^ 2) * B j)) := fun j => by
    have hμj := hμ_pos j
    have hRj := hRj_pos j
    have hp0 := hF0_props j
    have hmol_int : Integrable (mol2D (Rj j)) volume := by
      refine (mol2D_continuous (Rj j)).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
        (isCompact_univ_pi fun _ => isCompact_Icc (a := -Rj j) (b := Rj j)) fun z hz => ?_)
      by_contra hnot; apply hz; rw [Set.mem_univ_pi] at hnot; push Not at hnot; rcases hnot with ⟨i, hi⟩
      rw [Set.mem_Icc, not_and_or, not_le, not_le] at hi
      refine mol2D_zero_of_normSq_ge hRj ?_
      fin_cases i
      · change z 0 < -Rj j ∨ Rj j < z 0 at hi
        rcases hi with h | h <;> nlinarith only [h, hRj, sq_nonneg (z 1)]
      · change z 1 < -Rj j ∨ Rj j < z 1 at hi
        rcases hi with h | h <;> nlinarith only [h, hRj, sq_nonneg (z 0)]
    have hmol_bd : ∀ z, |mol2D (Rj j) z| ≤ 7 / (Real.pi * Rj j ^ 2) := fun z => by
      rw [abs_of_nonneg (mol2D_nonneg hRj z)]; exact mol2D_le hRj z
    have hF0_abs : ∀ y, |F0 j y| ≤ 1 := fun y => by rw [abs_of_nonneg (hp0.2.2.1 y).1]; exact (hp0.2.2.1 y).2
    have hF0d1_bd : ∀ i, ∃ M1 : ℝ, 0 ≤ M1 ∧ ∀ y, |F0_d1 j i y| ≤ M1 := fun i => by
      rcases (isCompact_univ_pi fun _ : Fin 2 => isCompact_Icc (a := -(L + 2)) (b := L + 2)).exists_bound_of_continuousOn
        (hp0.2.1 i).continuousOn with ⟨M1, hM1⟩
      refine ⟨max M1 0, le_max_right _ _, fun y => ?_⟩
      by_cases hy : y ∈ Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-(L + 2)) (L + 2)
      · have hMy : |F0_d1 j i y| ≤ M1 := by simpa [Real.norm_eq_abs] using hM1 y hy
        exact hMy.trans (le_max_left _ _)
      · rw [Set.mem_univ_pi] at hy; push Not at hy; rcases hy with ⟨b, hb⟩
        rw [Set.mem_Icc, not_and_or, not_le, not_le] at hb
        have hmx : L + 2 ≤ max |y 0| |y 1| := by
          fin_cases b
          · exact le_trans (by rcases hb with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_left _ _)
          · exact le_trans (by rcases hb with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_right _ _)
        rw [hp0.2.2.2.2.1 i y hmx, abs_zero]; exact le_max_right _ _
    have hcpF := conv2D_props_compact hRj (by linarith only [hL]) (by positivity) zero_le_one
      (mol2D_continuous (Rj j)) (fun z hz => mol2D_zero_of_normSq_ge hRj hz) hmol_bd hmol_int
      hp0.1 hp0.2.2.2.1 hF0_abs
    have hFd1_comm : ∀ i x, F_d1 j i x = conv2D (mol2D (Rj j)) (F0_d1 j i) x := fun i x =>
      conv2D_deriv_commute hRj (by linarith only [hL]) i (mol2D_continuous (Rj j)) (mol2D_d1_props hRj i).1
        (fun z hz => mol2D_zero_of_normSq_ge hRj hz) (mol2D_hasDerivAt_axis hRj i)
        hp0.1 (hp0.2.1 i) hp0.2.2.2.1 (hp0.2.2.2.2.1 i) (hp0.2.2.2.2.2.1 i) x
    have hFd2_comm : ∀ i1 i2 x, F_d2 j i1 i2 x = conv2D (mol2D_d1 (Rj j) i2) (F0_d1 j i1) x := fun i1 i2 x => by
      dsimp only [F_d2]; rw [show mol2D_d2 (Rj j) i1 i2 = mol2D_d2 (Rj j) i2 i1 from funext (mol2D_d2_symm (Rj j) i1 i2)]
      exact conv2D_deriv_commute hRj (by linarith only [hL]) i1 (mol2D_d1_props hRj i2).1 (mol2D_d2_props hRj i2 i1).1
        (mol2D_d1_props hRj i2).2.1 (mol2D_d1_hasDerivAt_axis hRj i2 i1)
        hp0.1 (hp0.2.1 i1) hp0.2.2.2.1 (hp0.2.2.2.2.1 i1) (hp0.2.2.2.2.2.1 i1) x
    have hcp1 := fun i => conv2D_props_compact hRj (by linarith only [hL]) (by positivity) zero_le_one
      (mol2D_d1_props hRj i).1 (mol2D_d1_props hRj i).2.1 (mol2D_d1_props hRj i).2.2.1
      (mol2D_d1_props hRj i).2.2.2.1 hp0.1 hp0.2.2.2.1 hF0_abs
    have hcp2 := fun i1 i2 => conv2D_props_compact hRj (by linarith only [hL]) (by positivity) zero_le_one
      (mol2D_d2_props hRj i1 i2).1 (mol2D_d2_props hRj i1 i2).2.1 (mol2D_d2_props hRj i1 i2).2.2.1
      (mol2D_d2_props hRj i1 i2).2.2.2.1 hp0.1 hp0.2.2.2.1 hF0_abs
    have hcp3 : ∀ i1 i2 i3, Continuous (F_d3 j i1 i2 i3) ∧
        (∀ x, L + 2 + Rj j ≤ max |x 0| |x 1| → F_d3 j i1 i2 i3 x = 0) ∧
        Integrable (F_d3 j i1 i2 i3) volume ∧
        ∫ x, |F_d3 j i1 i2 i3 x| ≤ 20 * K2_mol2D * μ j * B j := fun i1 i2 i3 => by
      rcases hF0d1_bd i1 with ⟨M1, hM1nn, hM1⟩
      have hc := conv2D_props_compact hRj (by linarith only [hL]) (by positivity) hM1nn
        (mol2D_d2_props hRj i2 i3).1 (mol2D_d2_props hRj i2 i3).2.1 (mol2D_d2_props hRj i2 i3).2.2.1
        (mol2D_d2_props hRj i2 i3).2.2.2.1 (hp0.2.1 i1) (hp0.2.2.2.2.1 i1) hM1
      refine ⟨hc.1, hc.2.1, hc.2.2.2.1, ?_⟩
      have hK := (mol2D_d2_props hRj i2 i3).2.2.2.2
      have hK_eq : K2_mol2D / Rj j ^ 2 = K2_mol2D * (μ j) ^ 2 := by dsimp only [Rj]; field_simp [hμj.ne']
      rw [hK_eq] at hK
      have hI := (hp0.2.2.2.2.2.2.1 i1).2
      calc ∫ x, |F_d3 j i1 i2 i3 x|
          ≤ (∫ z, |mol2D_d2 (Rj j) i2 i3 z|) * (∫ y, |F0_d1 j i1 y|) := hc.2.2.2.2
        _ ≤ (K2_mol2D * (μ j) ^ 2) * ((20 / μ j) * B j) :=
            mul_le_mul hK hI (integral_nonneg fun _ => abs_nonneg _) (by positivity)
        _ = 20 * K2_mol2D * μ j * B j := by field_simp [hμj.ne']
    have hF_range : ∀ x, 0 ≤ F j x ∧ F j x ≤ 1 := fun x => by
      dsimp only [F]; rw [conv2D_eq_sub]
      constructor
      · exact integral_nonneg fun z => mul_nonneg (mol2D_nonneg hRj z) (hp0.2.2.1 _).1
      · calc ∫ z, mol2D (Rj j) z * F0 j (x - z)
            ≤ ∫ z, mol2D (Rj j) z * 1 :=
              integral_mono_of_nonneg (Eventually.of_forall fun z => mul_nonneg (mol2D_nonneg hRj z) (hp0.2.2.1 _).1)
                (hmol_int.mul_const 1) (Eventually.of_forall fun z => mul_le_mul_of_nonneg_left (hp0.2.2.1 _).2 (mol2D_nonneg hRj z))
          _ = 1 := by simp [integral_mol2D hRj]
    have hF_sub : Integrable (fun x => F j x - F0 j x) volume ∧ ∫ x, |F j x - F0 j x| ≤ (20 / (μ j) ^ 2) * B j := by
      have hF0_int : Integrable (F0 j) volume := hp0.1.integrable_of_hasCompactSupport
        (HasCompactSupport.of_support_subset_isCompact (isCompact_univ_pi fun _ => isCompact_Icc (a := -(L + 2)) (b := L + 2))
          fun x hx => by
            by_contra hnot; apply hx; apply hp0.2.2.2.1
            rw [Set.mem_univ_pi] at hnot; push Not at hnot; rcases hnot with ⟨b, hb⟩
            rw [Set.mem_Icc, not_and_or, not_le, not_le] at hb
            fin_cases b
            · exact le_trans (by rcases hb with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_left _ _)
            · exact le_trans (by rcases hb with h | h; exact (le_neg.mp h.le).trans (neg_le_abs _); exact h.le.trans (le_abs_self _)) (le_max_right _ _))
      have hsub := conv2D_mol2D_sub_L1_le hRj (by linarith only [hL]) hp0.1 (hp0.2.1 0) (hp0.2.1 1)
        hp0.2.2.2.1 (hp0.2.2.2.2.1 0) (hp0.2.2.2.2.1 1) (hp0.2.2.2.2.2.1 0) (hp0.2.2.2.2.2.1 1)
      refine ⟨hcpF.2.2.2.1.sub hF0_int, ?_⟩
      calc ∫ x, |F j x - F0 j x|
          ≤ Rj j * ((∫ y, |F0_d1 j 0 y|) + (∫ y, |F0_d1 j 1 y|)) := hsub
        _ ≤ (1 / μ j) * ((20 / μ j) * B j) := mul_le_mul_of_nonneg_left hp0.2.2.2.2.2.2.2 (by positivity)
        _ = (20 / (μ j) ^ 2) * B j := by ring
    refine ⟨⟨hcpF.1, fun i => (hcp1 i).1, fun i1 i2 => (hcp2 i1 i2).1, fun i1 i2 i3 => (hcp3 i1 i2 i3).1⟩,
      ⟨hF_range, hcpF.2.1, fun i => (hcp1 i).2.1, fun i1 i2 => (hcp2 i1 i2).2.1,
        fun i1 i2 i3 => (hcp3 i1 i2 i3).2.1, fun i1 i2 x => by
          dsimp only [F_d2, conv2D]; congr 1; funext y; rw [mol2D_d2_symm]⟩,
      ⟨fun i x => conv2D_hasDerivAt_axis hRj (by positivity) zero_le_one i
          (mol2D_continuous (Rj j)) (mol2D_d1_props hRj i).1 (fun z hz => mol2D_zero_of_normSq_ge hRj hz)
          (mol2D_d1_props hRj i).2.1 (mol2D_d1_props hRj i).2.2.1 (mol2D_hasDerivAt_axis hRj i)
          hp0.1 hF0_abs x,
        fun i1 i2 x => conv2D_hasDerivAt_axis hRj (by positivity) zero_le_one i2
          (mol2D_d1_props hRj i1).1 (mol2D_d2_props hRj i1 i2).1 (mol2D_d1_props hRj i1).2.1
          (mol2D_d2_props hRj i1 i2).2.1 (mol2D_d2_props hRj i1 i2).2.2.1 (mol2D_d1_hasDerivAt_axis hRj i1 i2)
          hp0.1 hF0_abs x,
        fun i1 i2 i3 x => by
          have hfn : (fun s : ℝ => F_d2 j i1 i2 (x + s • stdBasis2 i3)) =
              fun s : ℝ => conv2D (mol2D_d1 (Rj j) i2) (F0_d1 j i1) (x + s • stdBasis2 i3) :=
            funext fun s => hFd2_comm i1 i2 _
          rw [hfn]
          rcases hF0d1_bd i1 with ⟨M1, hM1nn, hM1⟩
          exact conv2D_hasDerivAt_axis hRj (by positivity) hM1nn i3
            (mol2D_d1_props hRj i2).1 (mol2D_d2_props hRj i2 i3).1 (mol2D_d1_props hRj i2).2.1
            (mol2D_d2_props hRj i2 i3).2.1 (mol2D_d2_props hRj i2 i3).2.2.1 (mol2D_d1_hasDerivAt_axis hRj i2 i3)
            (hp0.2.1 i1) hM1 x⟩,
      ⟨fun i x => ((hcp1 i).2.2.1 x).trans (by
          rw [one_mul]; exact (mol2D_d1_props hRj i).2.2.2.2.trans_eq (by dsimp only [Rj]; field_simp [hμj.ne'])),
        fun i1 i2 x => ((hcp2 i1 i2).2.2.1 x).trans (by
          rw [one_mul]; exact (mol2D_d2_props hRj i1 i2).2.2.2.2.trans_eq (by dsimp only [Rj]; field_simp [hμj.ne'])),
        fun i => by
          refine ⟨(hcp1 i).2.2.2.1, ?_⟩
          rcases hF0d1_bd i with ⟨M1, hM1nn, hM1⟩
          have hc := conv2D_props_compact hRj (by linarith only [hL]) (by positivity) hM1nn
            (mol2D_continuous (Rj j)) (fun z hz => mol2D_zero_of_normSq_ge hRj hz) hmol_bd hmol_int
            (hp0.2.1 i) (hp0.2.2.2.2.1 i) hM1
          rw [show F_d1 j i = conv2D (mol2D (Rj j)) (F0_d1 j i) from funext (hFd1_comm i)]
          have h1 : ∫ z, |mol2D (Rj j) z| = 1 := by
            simp_rw [abs_of_nonneg (mol2D_nonneg hRj _)]; exact integral_mol2D hRj
          exact hc.2.2.2.2.trans (by rw [h1, one_mul]; exact (hp0.2.2.2.2.2.2.1 i).2),
        fun i1 i2 => by
          refine ⟨(hcp2 i1 i2).2.2.2.1, ?_⟩
          rcases hF0d1_bd i1 with ⟨M1, hM1nn, hM1⟩
          have hc := conv2D_props_compact hRj (by linarith only [hL]) (by positivity) hM1nn
            (mol2D_d1_props hRj i2).1 (mol2D_d1_props hRj i2).2.1 (mol2D_d1_props hRj i2).2.2.1
            (mol2D_d1_props hRj i2).2.2.2.1 (hp0.2.1 i1) (hp0.2.2.2.2.1 i1) hM1
          rw [show F_d2 j i1 i2 = conv2D (mol2D_d1 (Rj j) i2) (F0_d1 j i1) from funext (hFd2_comm i1 i2)]
          have hK := (mol2D_d1_props hRj i2).2.2.2.2
          have hK_eq : K1_mol2D / Rj j = K1_mol2D * μ j := by dsimp only [Rj]; field_simp [hμj.ne']
          rw [hK_eq] at hK
          calc ∫ x, |conv2D (mol2D_d1 (Rj j) i2) (F0_d1 j i1) x|
              ≤ (∫ z, |mol2D_d1 (Rj j) i2 z|) * (∫ y, |F0_d1 j i1 y|) := hc.2.2.2.2
            _ ≤ (K1_mol2D * μ j) * ((20 / μ j) * B j) :=
                mul_le_mul hK (hp0.2.2.2.2.2.2.1 i1).2 (integral_nonneg fun _ => abs_nonneg _) (by positivity)
            _ = 20 * K1_mol2D * B j := by field_simp [hμj.ne'],
        fun i1 i2 i3 => ⟨(hcp3 i1 i2 i3).2.2.1, (hcp3 i1 i2 i3).2.2.2⟩,
        hF_sub⟩⟩
  -- Step 5: Product mask `Gseq n = ∏_{j < n} (1 - F j)` and derivative bounds by induction
  let Gseq : ℕ → (Fin 2 → ℝ) → ℝ := fun n x => ∏ j ∈ Finset.range n, (1 - F j x)
  let G1seq : ℕ → Fin 2 → (Fin 2 → ℝ) → ℝ := Nat.rec
    (motive := fun _ => Fin 2 → (Fin 2 → ℝ) → ℝ)
    (fun _ _ => 0)
    (fun n prev i x => (1 - F n x) * prev i x - Gseq n x * F_d1 n i x)
  let G2seq : ℕ → Fin 2 → Fin 2 → (Fin 2 → ℝ) → ℝ := Nat.rec
    (motive := fun _ => Fin 2 → Fin 2 → (Fin 2 → ℝ) → ℝ)
    (fun _ _ _ => 0)
    (fun n prev i1 i2 x =>
      (1 - F n x) * prev i1 i2 x - F_d1 n i2 x * G1seq n i1 x -
      F_d1 n i1 x * G1seq n i2 x - Gseq n x * F_d2 n i1 i2 x)
  let G3seq : ℕ → Fin 2 → Fin 2 → Fin 2 → (Fin 2 → ℝ) → ℝ := Nat.rec
    (motive := fun _ => Fin 2 → Fin 2 → Fin 2 → (Fin 2 → ℝ) → ℝ)
    (fun _ _ _ _ => 0)
    (fun n prev i1 i2 i3 x =>
      (1 - F n x) * prev i1 i2 i3 x -
      (F_d1 n i3 x * G2seq n i1 i2 x + F_d1 n i2 x * G2seq n i1 i3 x + F_d1 n i1 x * G2seq n i2 i3 x) -
      (F_d2 n i2 i3 x * G1seq n i1 x + F_d2 n i1 i3 x * G1seq n i2 x + F_d2 n i1 i2 x * G1seq n i3 x) -
      Gseq n x * F_d3 n i1 i2 i3 x)
  have hind : ∀ n : ℕ, n ≤ M →
      (Continuous (Gseq n) ∧ (∀ i, Continuous (G1seq n i)) ∧
        (∀ i1 i2, Continuous (G2seq n i1 i2)) ∧ (∀ i1 i2 i3, Continuous (G3seq n i1 i2 i3))) ∧
      ((∀ x, 0 ≤ Gseq n x ∧ Gseq n x ≤ 1) ∧
        (∀ x, x ∉ symBox R_supp → Gseq n x = 1) ∧
        (∀ i1 i2 x, G2seq n i1 i2 x = G2seq n i2 i1 x)) ∧
      ((∀ i x, HasDerivAt (fun s : ℝ => Gseq n (x + s • stdBasis2 i)) (G1seq n i x) 0) ∧
        (∀ i1 i2 x, HasDerivAt (fun s : ℝ => G1seq n i1 (x + s • stdBasis2 i2)) (G2seq n i1 i2 x) 0) ∧
        (∀ i1 i2 i3 x, HasDerivAt (fun s : ℝ => G2seq n i1 i2 (x + s • stdBasis2 i3)) (G3seq n i1 i2 i3 x) 0)) ∧
      ((∀ i x, |G1seq n i x| ≤ (1 / 3 : ℝ) * K1_mol2D * μ n) ∧
        (∀ i1 i2 x, |G2seq n i1 i2 x| ≤ (((2 / 3 : ℝ) * K1_mol2D ^ 2 + K2_mol2D) / 15) * (μ n) ^ 2) ∧
        (∀ i, Integrable (G1seq n i) volume ∧ ∫ x, |G1seq n i x| ≤ (20 / a) * ∑ j ∈ Finset.range n, B j) ∧
        (∀ i1 i2, Integrable (G2seq n i1 i2) volume ∧ ∫ x, |G2seq n i1 i2 x| ≤ (100 / 3 : ℝ) * K1_mol2D * ∑ j ∈ Finset.range n, B j) ∧
        (∀ i1 i2 i3, Integrable (G3seq n i1 i2 i3) volume ∧
          ∫ x, |G3seq n i1 i2 i3 x| ≤ (12 * K1_mol2D ^ 2 + 12 * K2_mol2D) * ∑ j ∈ Finset.range n, B j)) := by
    intro n
    induction n with
    | zero =>
      intro _
      refine ⟨⟨continuous_const, fun _ => continuous_const, fun _ _ => continuous_const, fun _ _ _ => continuous_const⟩,
        ⟨fun _ => ⟨by simp [Gseq], by simp [Gseq]⟩, fun _ _ => by simp [Gseq], fun _ _ _ => rfl⟩,
        ⟨fun _ _ => by simp [Gseq, G1seq]; exact hasDerivAt_const 0 1,
          fun _ _ _ => by simp [G1seq, G2seq]; exact hasDerivAt_const 0 0,
          fun _ _ _ _ => by simp [G2seq, G3seq]; exact hasDerivAt_const 0 0⟩,
        ⟨fun _ _ => by simp [G1seq]; have := hμ_pos 0; positivity,
          fun _ _ _ => by simp [G2seq]; have := hμ_pos 0; positivity,
          fun _ => ⟨integrable_zero _ _ _, by simp [G1seq]⟩,
          fun _ _ => ⟨integrable_zero _ _ _, by simp [G2seq]⟩,
          fun _ _ _ => ⟨integrable_zero _ _ _, by simp [G3seq]⟩⟩⟩
    | succ n ihn =>
      intro hnM
      have ih := ihn (by omega)
      have hFn := hF_props n
      have hμn := hμ_pos n
      have hμn_half : μ n ≤ 1 / 2 := hμ_le_half n (by omega)
      have hμ_step : μ (n + 1) = 4 * μ n := by dsimp only [μ]; rw [pow_succ']; ring
      have hG_step : ∀ x, Gseq (n + 1) x = (1 - F n x) * Gseq n x := fun x => by
        dsimp only [Gseq]; rw [Finset.prod_range_succ, mul_comm]
      have h1F_bd : ∀ x, 0 ≤ 1 - F n x ∧ 1 - F n x ≤ 1 := fun x =>
        ⟨by linarith only [(hFn.2.1.1 x).2], by linarith only [(hFn.2.1.1 x).1]⟩
      have hG_abs : ∀ x, |Gseq n x| ≤ 1 := fun x => by
        rw [abs_of_nonneg (ih.2.1.1 x).1]; exact (ih.2.1.1 x).2
      have h1F_abs : ∀ x, |1 - F n x| ≤ 1 := fun x => by
        rw [abs_of_nonneg (h1F_bd x).1]; exact (h1F_bd x).2
      have hb_mul : ∀ (u v : (Fin 2 → ℝ) → ℝ) (Mu : ℝ), Continuous u → (∀ x, |u x| ≤ Mu) →
          Integrable v volume → Integrable (fun x => u x * v x) volume := fun u v Mu huc hub hvi =>
        (hvi.abs.const_mul (max Mu 0)).mono' (huc.aestronglyMeasurable.mul hvi.aestronglyMeasurable)
          (Eventually.of_forall fun x => by
            rw [Real.norm_eq_abs, abs_mul]
            exact mul_le_mul_of_nonneg_right ((hub x).trans (le_max_left _ _)) (abs_nonneg _))
      have hL1_mul : ∀ (u v : (Fin 2 → ℝ) → ℝ) (Mu : ℝ), 0 ≤ Mu → Continuous u → (∀ x, |u x| ≤ Mu) →
          Integrable v volume → ∫ x, |u x * v x| ≤ Mu * ∫ x, |v x| := fun u v Mu hMunn huc hub hvi => by
        rw [← integral_const_mul]
        exact integral_mono (hb_mul u v Mu huc hub hvi).abs (hvi.abs.const_mul Mu) fun x => by
          rw [abs_mul]; exact mul_le_mul_of_nonneg_right (hub x) (abs_nonneg _)
      have hG1_int : ∀ i, Integrable (G1seq (n + 1) i) volume := fun i =>
        (hb_mul (fun x => 1 - F n x) (G1seq n i) 1 (continuous_const.sub hFn.1.1) h1F_abs (ih.2.2.2.2.2.1 i).1).sub
          (hb_mul (Gseq n) (F_d1 n i) 1 ih.1.1 hG_abs (hFn.2.2.2.2.2.1 i).1)
      have hG2_int : ∀ i1 i2, Integrable (G2seq (n + 1) i1 i2) volume := fun i1 i2 =>
        (((hb_mul (fun x => 1 - F n x) (G2seq n i1 i2) 1 (continuous_const.sub hFn.1.1) h1F_abs (ih.2.2.2.2.2.2.1 i1 i2).1).sub
          (hb_mul (G1seq n i1) (F_d1 n i2) _ (ih.1.2.1 i1) (ih.2.2.2.1 i1) (hFn.2.2.2.2.2.1 i2).1 |>.congr (Eventually.of_forall fun _ => mul_comm _ _))).sub
          (hb_mul (G1seq n i2) (F_d1 n i1) _ (ih.1.2.1 i2) (ih.2.2.2.1 i2) (hFn.2.2.2.2.2.1 i1).1 |>.congr (Eventually.of_forall fun _ => mul_comm _ _))).sub
          (hb_mul (Gseq n) (F_d2 n i1 i2) 1 ih.1.1 hG_abs (hFn.2.2.2.2.2.2.1 i1 i2).1)
      have hG3_int : ∀ i1 i2 i3, Integrable (G3seq (n + 1) i1 i2 i3) volume := fun i1 i2 i3 =>
        (((hb_mul (fun x => 1 - F n x) (G3seq n i1 i2 i3) 1 (continuous_const.sub hFn.1.1) h1F_abs (ih.2.2.2.2.2.2.2 i1 i2 i3).1).sub
          (((hb_mul (G2seq n i1 i2) (F_d1 n i3) _ (ih.1.2.2.1 i1 i2) (ih.2.2.2.2.1 i1 i2) (hFn.2.2.2.2.2.1 i3).1 |>.congr (Eventually.of_forall fun _ => mul_comm _ _)).add
            (hb_mul (G2seq n i1 i3) (F_d1 n i2) _ (ih.1.2.2.1 i1 i3) (ih.2.2.2.2.1 i1 i3) (hFn.2.2.2.2.2.1 i2).1 |>.congr (Eventually.of_forall fun _ => mul_comm _ _))).add
            (hb_mul (G2seq n i2 i3) (F_d1 n i1) _ (ih.1.2.2.1 i2 i3) (ih.2.2.2.2.1 i2 i3) (hFn.2.2.2.2.2.1 i1).1 |>.congr (Eventually.of_forall fun _ => mul_comm _ _)))).sub
          (((hb_mul (G1seq n i1) (F_d2 n i2 i3) _ (ih.1.2.1 i1) (ih.2.2.2.1 i1) (hFn.2.2.2.2.2.2.1 i2 i3).1 |>.congr (Eventually.of_forall fun _ => mul_comm _ _)).add
            (hb_mul (G1seq n i2) (F_d2 n i1 i3) _ (ih.1.2.1 i2) (ih.2.2.2.1 i2) (hFn.2.2.2.2.2.2.1 i1 i3).1 |>.congr (Eventually.of_forall fun _ => mul_comm _ _))).add
            (hb_mul (G1seq n i3) (F_d2 n i1 i2) _ (ih.1.2.1 i3) (ih.2.2.2.1 i3) (hFn.2.2.2.2.2.2.1 i1 i2).1 |>.congr (Eventually.of_forall fun _ => mul_comm _ _)))).sub
          (hb_mul (Gseq n) (F_d3 n i1 i2 i3) 1 ih.1.1 hG_abs (hFn.2.2.2.2.2.2.2.1 i1 i2 i3).1)
      refine ⟨⟨by rw [show Gseq (n + 1) = _ from funext hG_step]; exact (continuous_const.sub hFn.1.1).mul ih.1.1,
          fun i => ((continuous_const.sub hFn.1.1).mul (ih.1.2.1 i)).sub (ih.1.1.mul (hFn.1.2.1 i)),
          fun i1 i2 => ((((continuous_const.sub hFn.1.1).mul (ih.1.2.2.1 i1 i2)).sub ((hFn.1.2.1 i2).mul (ih.1.2.1 i1))).sub
            ((hFn.1.2.1 i1).mul (ih.1.2.1 i2))).sub (ih.1.1.mul (hFn.1.2.2.1 i1 i2)),
          fun i1 i2 i3 => ((((continuous_const.sub hFn.1.1).mul (ih.1.2.2.2 i1 i2 i3)).sub
            ((((hFn.1.2.1 i3).mul (ih.1.2.2.1 i1 i2)).add ((hFn.1.2.1 i2).mul (ih.1.2.2.1 i1 i3))).add
              ((hFn.1.2.1 i1).mul (ih.1.2.2.1 i2 i3)))).sub
            ((((hFn.1.2.2.1 i2 i3).mul (ih.1.2.1 i1)).add ((hFn.1.2.2.1 i1 i3).mul (ih.1.2.1 i2))).add
              ((hFn.1.2.2.1 i1 i2).mul (ih.1.2.1 i3)))).sub (ih.1.1.mul (hFn.1.2.2.2 i1 i2 i3))⟩,
        ⟨fun x => by rw [hG_step x]; exact ⟨mul_nonneg (h1F_bd x).1 (ih.2.1.1 x).1, (mul_le_mul (h1F_bd x).2 (ih.2.1.1 x).2 (ih.2.1.1 x).1 zero_le_one).trans (by norm_num)⟩,
          fun x hx => by
            rw [hG_step x, ih.2.1.2.1 x hx, mul_one]
            have hmx : L + 2 + Rj n ≤ max |x 0| |x 1| := by
              unfold symBox at hx; simp only [Set.mem_ofPred_eq, not_and_or, not_le] at hx
              have hle := hRj_le n
              rcases hx with h0 | h1
              · exact le_trans (by dsimp only [R_supp] at h0; linarith only [h0, hle]) (le_max_left _ _)
              · exact le_trans (by dsimp only [R_supp] at h1; linarith only [h1, hle]) (le_max_right _ _)
            rw [hFn.2.1.2.1 x hmx, sub_zero],
          fun i1 i2 x => by
            show (1 - F n x) * G2seq n i1 i2 x - F_d1 n i2 x * G1seq n i1 x -
                F_d1 n i1 x * G1seq n i2 x - Gseq n x * F_d2 n i1 i2 x =
              (1 - F n x) * G2seq n i2 i1 x - F_d1 n i1 x * G1seq n i2 x -
                F_d1 n i2 x * G1seq n i1 x - Gseq n x * F_d2 n i2 i1 x
            rw [ih.2.1.2.2 i1 i2 x, hFn.2.1.2.2.2.2.2 i1 i2 x]; ring⟩,
        ⟨fun i x => by
            simp_rw [hG_step]
            have h := ((hFn.2.2.1.1 i x).const_sub (1 : ℝ)).mul (ih.2.2.1.1 i x)
            have hder : -F_d1 n i x * Gseq n (x + (0 : ℝ) • stdBasis2 i) +
                (1 - F n (x + (0 : ℝ) • stdBasis2 i)) * G1seq n i x = G1seq (n + 1) i x := by
              change _ = (1 - F n x) * G1seq n i x - Gseq n x * F_d1 n i x
              simp only [zero_smul, add_zero]; ring
            exact h.congr_deriv hder,
          fun i1 i2 x => by
            have h1 := ((hFn.2.2.1.1 i2 x).const_sub (1 : ℝ)).mul (ih.2.2.1.2.1 i1 i2 x)
            have h2 := (ih.2.2.1.1 i2 x).mul (hFn.2.2.1.2.1 i1 i2 x)
            refine (h1.sub h2).congr_deriv ?_
            change _ = (1 - F n x) * G2seq n i1 i2 x - F_d1 n i2 x * G1seq n i1 x -
              F_d1 n i1 x * G1seq n i2 x - Gseq n x * F_d2 n i1 i2 x
            simp only [zero_smul, add_zero]; ring,
          fun i1 i2 i3 x => by
            have h1 := ((hFn.2.2.1.1 i3 x).const_sub (1 : ℝ)).mul (ih.2.2.1.2.2 i1 i2 i3 x)
            have h2 := (hFn.2.2.1.2.1 i2 i3 x).mul (ih.2.2.1.2.1 i1 i3 x)
            have h3 := (hFn.2.2.1.2.1 i1 i3 x).mul (ih.2.2.1.2.1 i2 i3 x)
            have h4 := (ih.2.2.1.1 i3 x).mul (hFn.2.2.1.2.2 i1 i2 i3 x)
            refine (((h1.sub h2).sub h3).sub h4).congr_deriv ?_
            change _ = (1 - F n x) * G3seq n i1 i2 i3 x -
              (F_d1 n i3 x * G2seq n i1 i2 x + F_d1 n i2 x * G2seq n i1 i3 x + F_d1 n i1 x * G2seq n i2 i3 x) -
              (F_d2 n i2 i3 x * G1seq n i1 x + F_d2 n i1 i3 x * G1seq n i2 x + F_d2 n i1 i2 x * G1seq n i3 x) -
              Gseq n x * F_d3 n i1 i2 i3 x
            simp only [zero_smul, add_zero]
            rw [hFn.2.1.2.2.2.2.2 i2 i3 x, hFn.2.1.2.2.2.2.2 i1 i3 x]; ring⟩,
        ⟨fun i x => by
            dsimp only [G1seq]
            have ht := abs_sub ((1 - F n x) * G1seq n i x) (Gseq n x * F_d1 n i x)
            rw [abs_mul, abs_mul] at ht
            have h1 := mul_le_mul (h1F_abs x) (ih.2.2.2.1 i x) (abs_nonneg _) zero_le_one
            have h2 := mul_le_mul (hG_abs x) (hFn.2.2.2.1 i x) (abs_nonneg _) zero_le_one
            rw [hμ_step]; linarith only [ht, h1, h2],
          fun i1 i2 x => by
            dsimp only [G2seq]
            have htri1 := abs_sub ((1 - F n x) * G2seq n i1 i2 x - F_d1 n i2 x * G1seq n i1 x - F_d1 n i1 x * G1seq n i2 x) (Gseq n x * F_d2 n i1 i2 x)
            have htri2 := abs_sub ((1 - F n x) * G2seq n i1 i2 x - F_d1 n i2 x * G1seq n i1 x) (F_d1 n i1 x * G1seq n i2 x)
            have htri3 := abs_sub ((1 - F n x) * G2seq n i1 i2 x) (F_d1 n i2 x * G1seq n i1 x)
            simp only [abs_mul] at htri1 htri2 htri3
            have hb1 := mul_le_mul (h1F_abs x) (ih.2.2.2.2.1 i1 i2 x) (abs_nonneg _) zero_le_one
            have hb2 := mul_le_mul (hFn.2.2.2.1 i2 x) (ih.2.2.2.1 i1 x) (abs_nonneg _) (by positivity)
            have hb3 := mul_le_mul (hFn.2.2.2.1 i1 x) (ih.2.2.2.1 i2 x) (abs_nonneg _) (by positivity)
            have hb4 := mul_le_mul (hG_abs x) (hFn.2.2.2.2.1 i1 i2 x) (abs_nonneg _) zero_le_one
            rw [hμ_step]; linarith only [htri1, htri2, htri3, hb1, hb2, hb3, hb4],
          fun i => ⟨hG1_int i, by
            rw [Finset.sum_range_succ, mul_add]
            have h1 := hL1_mul (fun x => 1 - F n x) (G1seq n i) 1 zero_le_one (continuous_const.sub hFn.1.1) h1F_abs (ih.2.2.2.2.2.1 i).1
            have h2 := hL1_mul (Gseq n) (F_d1 n i) 1 zero_le_one ih.1.1 hG_abs (hFn.2.2.2.2.2.1 i).1
            have hstep : ∫ x, |G1seq (n + 1) i x| ≤ (∫ x, |(1 - F n x) * G1seq n i x|) + (∫ x, |Gseq n x * F_d1 n i x|) := by
              have ha1 : Integrable (fun x => |(1 - F n x) * G1seq n i x|) volume :=
                (hb_mul _ _ 1 (continuous_const.sub hFn.1.1) h1F_abs (ih.2.2.2.2.2.1 i).1).abs
              have ha2 : Integrable (fun x => |Gseq n x * F_d1 n i x|) volume :=
                (hb_mul _ _ 1 ih.1.1 hG_abs (hFn.2.2.2.2.2.1 i).1).abs
              rw [← integral_add ha1 ha2]
              exact integral_mono (hG1_int i).abs (ha1.add ha2) fun x => abs_sub _ _
            have hBn : (20 / μ n) * B n ≤ (20 / a) * B n :=
              mul_le_mul_of_nonneg_right (div_le_div_of_nonneg_left (by norm_num) ha0 (hμ_ge_a n)) (hB_nn n)
            linarith only [hstep, h1, h2, hBn, (ih.2.2.2.2.2.1 i).2, (hFn.2.2.2.2.2.1 i).2]⟩,
          fun i1 i2 => ⟨hG2_int i1 i2, by
            rw [Finset.sum_range_succ, mul_add]
            have h1 := hL1_mul (fun x => 1 - F n x) (G2seq n i1 i2) 1 zero_le_one (continuous_const.sub hFn.1.1) h1F_abs (ih.2.2.2.2.2.2.1 i1 i2).1
            have h2 := hL1_mul (G1seq n i1) (F_d1 n i2) ((1 / 3 : ℝ) * K1_mol2D * μ n) (by positivity) (ih.1.2.1 i1) (ih.2.2.2.1 i1) (hFn.2.2.2.2.2.1 i2).1
            have h3 := hL1_mul (G1seq n i2) (F_d1 n i1) ((1 / 3 : ℝ) * K1_mol2D * μ n) (by positivity) (ih.1.2.1 i2) (ih.2.2.2.1 i2) (hFn.2.2.2.2.2.1 i1).1
            have h4 := hL1_mul (Gseq n) (F_d2 n i1 i2) 1 zero_le_one ih.1.1 hG_abs (hFn.2.2.2.2.2.2.1 i1 i2).1
            have hi1 : Integrable (fun x => |(1 - F n x) * G2seq n i1 i2 x|) volume :=
              (hb_mul _ _ 1 (continuous_const.sub hFn.1.1) h1F_abs (ih.2.2.2.2.2.2.1 i1 i2).1).abs
            have hi2 : Integrable (fun x => |G1seq n i1 x * F_d1 n i2 x|) volume :=
              (hb_mul _ _ _ (ih.1.2.1 i1) (ih.2.2.2.1 i1) (hFn.2.2.2.2.2.1 i2).1).abs
            have hi3 : Integrable (fun x => |G1seq n i2 x * F_d1 n i1 x|) volume :=
              (hb_mul _ _ _ (ih.1.2.1 i2) (ih.2.2.2.1 i2) (hFn.2.2.2.2.2.1 i1).1).abs
            have hi4 : Integrable (fun x => |Gseq n x * F_d2 n i1 i2 x|) volume :=
              (hb_mul _ _ 1 ih.1.1 hG_abs (hFn.2.2.2.2.2.2.1 i1 i2).1).abs
            have hi12 : Integrable (fun x => |(1 - F n x) * G2seq n i1 i2 x| + |G1seq n i1 x * F_d1 n i2 x|) volume := hi1.add hi2
            have hi123 : Integrable (fun x => |(1 - F n x) * G2seq n i1 i2 x| + |G1seq n i1 x * F_d1 n i2 x| + |G1seq n i2 x * F_d1 n i1 x|) volume := hi12.add hi3
            have hstep : ∫ x, |G2seq (n + 1) i1 i2 x| ≤
                (∫ x, |(1 - F n x) * G2seq n i1 i2 x|) + (∫ x, |G1seq n i1 x * F_d1 n i2 x|) +
                (∫ x, |G1seq n i2 x * F_d1 n i1 x|) + (∫ x, |Gseq n x * F_d2 n i1 i2 x|) := by
              rw [← integral_add hi1 hi2, ← integral_add hi12 hi3, ← integral_add hi123 hi4]
              refine integral_mono (hG2_int i1 i2).abs (hi123.add hi4) fun x => ?_
              change |(1 - F n x) * G2seq n i1 i2 x - F_d1 n i2 x * G1seq n i1 x -
                F_d1 n i1 x * G1seq n i2 x - Gseq n x * F_d2 n i1 i2 x| ≤ _
              rw [mul_comm (F_d1 n i2 x), mul_comm (F_d1 n i1 x)]
              have ha := abs_sub ((1 - F n x) * G2seq n i1 i2 x - G1seq n i1 x * F_d1 n i2 x - G1seq n i2 x * F_d1 n i1 x) (Gseq n x * F_d2 n i1 i2 x)
              have hb := abs_sub ((1 - F n x) * G2seq n i1 i2 x - G1seq n i1 x * F_d1 n i2 x) (G1seq n i2 x * F_d1 n i1 x)
              have hc := abs_sub ((1 - F n x) * G2seq n i1 i2 x) (G1seq n i1 x * F_d1 n i2 x)
              linarith only [ha, hb, hc]
            have hc2 : ((1 / 3 : ℝ) * K1_mol2D * μ n) * ((20 / μ n) * B n) = (20 / 3 : ℝ) * K1_mol2D * B n := by
              field_simp [hμn.ne']
            have h2b := h2.trans ((mul_le_mul_of_nonneg_left (hFn.2.2.2.2.2.1 i2).2 (by positivity)).trans_eq hc2)
            have h3b := h3.trans ((mul_le_mul_of_nonneg_left (hFn.2.2.2.2.2.1 i1).2 (by positivity)).trans_eq hc2)
            linarith only [hstep, h1, h2b, h3b, h4, (ih.2.2.2.2.2.2.1 i1 i2).2, (hFn.2.2.2.2.2.2.1 i1 i2).2]⟩,
          fun i1 i2 i3 => ⟨hG3_int i1 i2 i3, by
            rw [Finset.sum_range_succ, mul_add]
            let C2inf := ((2 / 3 : ℝ) * K1_mol2D ^ 2 + K2_mol2D) / 15
            have hC2_nn : 0 ≤ C2inf := by dsimp only [C2inf]; positivity
            have h1 := hL1_mul (fun x => 1 - F n x) (G3seq n i1 i2 i3) 1 zero_le_one (continuous_const.sub hFn.1.1) h1F_abs (ih.2.2.2.2.2.2.2 i1 i2 i3).1
            have hA := fun a b c => (hL1_mul (G2seq n a b) (F_d1 n c) (C2inf * (μ n) ^ 2) (by positivity)
              (ih.1.2.2.1 a b) (ih.2.2.2.2.1 a b) (hFn.2.2.2.2.2.1 c).1).trans
              ((mul_le_mul_of_nonneg_left (hFn.2.2.2.2.2.1 c).2 (by positivity)).trans_eq
                (by field_simp [hμn.ne'] : (C2inf * (μ n) ^ 2) * ((20 / μ n) * B n) = 20 * C2inf * μ n * B n))
            have hB := fun a b c => (hL1_mul (G1seq n a) (F_d2 n b c) ((1 / 3 : ℝ) * K1_mol2D * μ n) (by positivity)
              (ih.1.2.1 a) (ih.2.2.2.1 a) (hFn.2.2.2.2.2.2.1 b c).1).trans
              ((mul_le_mul_of_nonneg_left (hFn.2.2.2.2.2.2.1 b c).2 (by positivity)).trans_eq
                (by ring : ((1 / 3 : ℝ) * K1_mol2D * μ n) * (20 * K1_mol2D * B n) = (20 / 3 : ℝ) * K1_mol2D ^ 2 * μ n * B n))
            have h4 : ∫ x, |Gseq n x * F_d3 n i1 i2 i3 x| ≤ 20 * K2_mol2D * μ n * B n :=
              (hL1_mul (Gseq n) (F_d3 n i1 i2 i3) 1 zero_le_one ih.1.1 hG_abs (hFn.2.2.2.2.2.2.2.1 i1 i2 i3).1).trans
                (by rw [one_mul]; exact (hFn.2.2.2.2.2.2.2.1 i1 i2 i3).2)
            have hi0 : Integrable (fun x => |(1 - F n x) * G3seq n i1 i2 i3 x|) volume :=
              (hb_mul _ _ 1 (continuous_const.sub hFn.1.1) h1F_abs (ih.2.2.2.2.2.2.2 i1 i2 i3).1).abs
            have hiA1 : Integrable (fun x => |G2seq n i1 i2 x * F_d1 n i3 x|) volume :=
              (hb_mul _ _ _ (ih.1.2.2.1 i1 i2) (ih.2.2.2.2.1 i1 i2) (hFn.2.2.2.2.2.1 i3).1).abs
            have hiA2 : Integrable (fun x => |G2seq n i1 i3 x * F_d1 n i2 x|) volume :=
              (hb_mul _ _ _ (ih.1.2.2.1 i1 i3) (ih.2.2.2.2.1 i1 i3) (hFn.2.2.2.2.2.1 i2).1).abs
            have hiA3 : Integrable (fun x => |G2seq n i2 i3 x * F_d1 n i1 x|) volume :=
              (hb_mul _ _ _ (ih.1.2.2.1 i2 i3) (ih.2.2.2.2.1 i2 i3) (hFn.2.2.2.2.2.1 i1).1).abs
            have hiB1 : Integrable (fun x => |G1seq n i1 x * F_d2 n i2 i3 x|) volume :=
              (hb_mul _ _ _ (ih.1.2.1 i1) (ih.2.2.2.1 i1) (hFn.2.2.2.2.2.2.1 i2 i3).1).abs
            have hiB2 : Integrable (fun x => |G1seq n i2 x * F_d2 n i1 i3 x|) volume :=
              (hb_mul _ _ _ (ih.1.2.1 i2) (ih.2.2.2.1 i2) (hFn.2.2.2.2.2.2.1 i1 i3).1).abs
            have hiB3 : Integrable (fun x => |G1seq n i3 x * F_d2 n i1 i2 x|) volume :=
              (hb_mul _ _ _ (ih.1.2.1 i3) (ih.2.2.2.1 i3) (hFn.2.2.2.2.2.2.1 i1 i2).1).abs
            have hi4 : Integrable (fun x => |Gseq n x * F_d3 n i1 i2 i3 x|) volume :=
              (hb_mul _ _ 1 ih.1.1 hG_abs (hFn.2.2.2.2.2.2.2.1 i1 i2 i3).1).abs
            have hs1 : Integrable (fun x => |(1 - F n x) * G3seq n i1 i2 i3 x| + |G2seq n i1 i2 x * F_d1 n i3 x|) volume := hi0.add hiA1
            have hs2 : Integrable (fun x => |(1 - F n x) * G3seq n i1 i2 i3 x| + |G2seq n i1 i2 x * F_d1 n i3 x| + |G2seq n i1 i3 x * F_d1 n i2 x|) volume := hs1.add hiA2
            have hs3 : Integrable (fun x => |(1 - F n x) * G3seq n i1 i2 i3 x| + |G2seq n i1 i2 x * F_d1 n i3 x| + |G2seq n i1 i3 x * F_d1 n i2 x| + |G2seq n i2 i3 x * F_d1 n i1 x|) volume := hs2.add hiA3
            have hs4 : Integrable (fun x => |(1 - F n x) * G3seq n i1 i2 i3 x| + |G2seq n i1 i2 x * F_d1 n i3 x| + |G2seq n i1 i3 x * F_d1 n i2 x| + |G2seq n i2 i3 x * F_d1 n i1 x| + |G1seq n i1 x * F_d2 n i2 i3 x|) volume := hs3.add hiB1
            have hs5 : Integrable (fun x => |(1 - F n x) * G3seq n i1 i2 i3 x| + |G2seq n i1 i2 x * F_d1 n i3 x| + |G2seq n i1 i3 x * F_d1 n i2 x| + |G2seq n i2 i3 x * F_d1 n i1 x| + |G1seq n i1 x * F_d2 n i2 i3 x| + |G1seq n i2 x * F_d2 n i1 i3 x|) volume := hs4.add hiB2
            have hs6 : Integrable (fun x => |(1 - F n x) * G3seq n i1 i2 i3 x| + |G2seq n i1 i2 x * F_d1 n i3 x| + |G2seq n i1 i3 x * F_d1 n i2 x| + |G2seq n i2 i3 x * F_d1 n i1 x| + |G1seq n i1 x * F_d2 n i2 i3 x| + |G1seq n i2 x * F_d2 n i1 i3 x| + |G1seq n i3 x * F_d2 n i1 i2 x|) volume := hs5.add hiB3
            have hstep : ∫ x, |G3seq (n + 1) i1 i2 i3 x| ≤
                (∫ x, |(1 - F n x) * G3seq n i1 i2 i3 x|) +
                (∫ x, |G2seq n i1 i2 x * F_d1 n i3 x|) + (∫ x, |G2seq n i1 i3 x * F_d1 n i2 x|) +
                (∫ x, |G2seq n i2 i3 x * F_d1 n i1 x|) +
                (∫ x, |G1seq n i1 x * F_d2 n i2 i3 x|) + (∫ x, |G1seq n i2 x * F_d2 n i1 i3 x|) +
                (∫ x, |G1seq n i3 x * F_d2 n i1 i2 x|) + (∫ x, |Gseq n x * F_d3 n i1 i2 i3 x|) := by
              rw [← integral_add hi0 hiA1, ← integral_add hs1 hiA2, ← integral_add hs2 hiA3,
                ← integral_add hs3 hiB1, ← integral_add hs4 hiB2, ← integral_add hs5 hiB3, ← integral_add hs6 hi4]
              refine integral_mono (hG3_int i1 i2 i3).abs (hs6.add hi4) fun x => ?_
              change |(1 - F n x) * G3seq n i1 i2 i3 x -
                (F_d1 n i3 x * G2seq n i1 i2 x + F_d1 n i2 x * G2seq n i1 i3 x + F_d1 n i1 x * G2seq n i2 i3 x) -
                (F_d2 n i2 i3 x * G1seq n i1 x + F_d2 n i1 i3 x * G1seq n i2 x + F_d2 n i1 i2 x * G1seq n i3 x) -
                Gseq n x * F_d3 n i1 i2 i3 x| ≤ _
              rw [mul_comm (F_d1 n i3 x), mul_comm (F_d1 n i2 x), mul_comm (F_d1 n i1 x),
                mul_comm (F_d2 n i2 i3 x), mul_comm (F_d2 n i1 i3 x), mul_comm (F_d2 n i1 i2 x)]
              have t1 := abs_sub ((1 - F n x) * G3seq n i1 i2 i3 x -
                (G2seq n i1 i2 x * F_d1 n i3 x + G2seq n i1 i3 x * F_d1 n i2 x + G2seq n i2 i3 x * F_d1 n i1 x) -
                (G1seq n i1 x * F_d2 n i2 i3 x + G1seq n i2 x * F_d2 n i1 i3 x + G1seq n i3 x * F_d2 n i1 i2 x)) (Gseq n x * F_d3 n i1 i2 i3 x)
              have t2 := abs_sub ((1 - F n x) * G3seq n i1 i2 i3 x -
                (G2seq n i1 i2 x * F_d1 n i3 x + G2seq n i1 i3 x * F_d1 n i2 x + G2seq n i2 i3 x * F_d1 n i1 x))
                (G1seq n i1 x * F_d2 n i2 i3 x + G1seq n i2 x * F_d2 n i1 i3 x + G1seq n i3 x * F_d2 n i1 i2 x)
              have t3 := abs_sub ((1 - F n x) * G3seq n i1 i2 i3 x)
                (G2seq n i1 i2 x * F_d1 n i3 x + G2seq n i1 i3 x * F_d1 n i2 x + G2seq n i2 i3 x * F_d1 n i1 x)
              have tA1 := abs_add_le (G2seq n i1 i2 x * F_d1 n i3 x + G2seq n i1 i3 x * F_d1 n i2 x) (G2seq n i2 i3 x * F_d1 n i1 x)
              have tA2 := abs_add_le (G2seq n i1 i2 x * F_d1 n i3 x) (G2seq n i1 i3 x * F_d1 n i2 x)
              have tB1 := abs_add_le (G1seq n i1 x * F_d2 n i2 i3 x + G1seq n i2 x * F_d2 n i1 i3 x) (G1seq n i3 x * F_d2 n i1 i2 x)
              have tB2 := abs_add_le (G1seq n i1 x * F_d2 n i2 i3 x) (G1seq n i2 x * F_d2 n i1 i3 x)
              linarith only [t1, t2, t3, tA1, tA2, tB1, tB2]
            have hcoef : (60 * C2inf + 20 * K1_mol2D ^ 2 + 20 * K2_mol2D) * μ n * B n ≤
                (12 * K1_mol2D ^ 2 + 12 * K2_mol2D) * B n := by
              have h1' : (60 * C2inf + 20 * K1_mol2D ^ 2 + 20 * K2_mol2D) * μ n ≤
                  (60 * C2inf + 20 * K1_mol2D ^ 2 + 20 * K2_mol2D) * (1 / 2) :=
                mul_le_mul_of_nonneg_left hμn_half (by positivity)
              have h2' : (60 * C2inf + 20 * K1_mol2D ^ 2 + 20 * K2_mol2D) * (1 / 2) ≤
                  12 * K1_mol2D ^ 2 + 12 * K2_mol2D := by dsimp only [C2inf]; linarith only [sq_nonneg K1_mol2D, hK2_pos]
              exact mul_le_mul_of_nonneg_right (h1'.trans h2') (hB_nn n)
            have hdist : 20 * C2inf * μ n * B n + 20 * C2inf * μ n * B n + 20 * C2inf * μ n * B n +
                (20 / 3 : ℝ) * K1_mol2D ^ 2 * μ n * B n + (20 / 3 : ℝ) * K1_mol2D ^ 2 * μ n * B n +
                (20 / 3 : ℝ) * K1_mol2D ^ 2 * μ n * B n + 20 * K2_mol2D * μ n * B n =
                (60 * C2inf + 20 * K1_mol2D ^ 2 + 20 * K2_mol2D) * μ n * B n := by ring
            have hA1 := hA i1 i2 i3; have hA2 := hA i1 i3 i2; have hA3 := hA i2 i3 i1
            have hB1 := hB i1 i2 i3; have hB2 := hB i2 i1 i3; have hB3 := hB i3 i1 i2
            linarith only [hstep, h1, hA1, hA2, hA3, hB1, hB2, hB3, h4, hcoef, hdist, (ih.2.2.2.2.2.2.2 i1 i2 i3).2]⟩⟩⟩
  -- Step 6: Extract `G := Gseq M`, `g0 := 1 - F0 0`, and establish weighted and tail estimates
  have hM_ind := hind M le_rfl
  let G := Gseq M
  let g0 : (Fin 2 → ℝ) → ℝ := fun x => 1 - F0 0 x
  let d1 := G1seq M
  let d2 := G2seq M
  let d3 := G3seq M
  have hprod_le_one : ∀ (s : Finset ℕ) (f : ℕ → ℝ), (∀ i ∈ s, 0 ≤ f i ∧ f i ≤ 1) → ∏ i ∈ s, f i ≤ 1 := by
    intro s f hf
    induction s using Finset.induction_on with
    | empty => simp
    | insert a s ha ih =>
      rw [Finset.prod_insert ha]
      have hfa := hf a (Finset.mem_insert_self _ _)
      have hih := ih fun i hi => hf i (Finset.mem_insert_of_mem hi)
      have hnn : 0 ≤ ∏ i ∈ s, f i := Finset.prod_nonneg fun i hi => (hf i (Finset.mem_insert_of_mem hi)).1
      nlinarith only [hfa.1, hfa.2, hih, hnn]
  have hprod_F0 : ∀ x, (∏ j ∈ Finset.range M, (1 - F0 j x)) = g0 x := fun x => by
    have hstep : ∀ n ≥ 1, (∏ j ∈ Finset.range n, (1 - F0 j x)) = 1 - F0 0 x := by
      intro n hn
      induction n with
      | zero => omega
      | succ k ihk =>
        by_cases hk0 : k = 0
        · subst hk0; simp
        · rw [Finset.prod_range_succ, ihk (by omega)]
          by_cases hbig : (1 / 4 : ℝ) * μ 0 ≤ sT x
          · have hF0_1 : F0 0 x = 1 := by
              dsimp only [F0]; unfold eta9
              have h1 : 1 ≤ 4 * sT x / μ 0 := (one_le_div (hμ_pos 0)).mpr (by linarith only [hbig])
              simp only [show ¬ 4 * sT x / μ 0 ≤ 1 / 2 by linarith only [h1], h1, ↓reduceIte]
            rw [hF0_1]; ring
          · push Not at hbig
            have hFk_0 : F0 k x = 0 := by
              dsimp only [F0]; unfold eta9
              have h4 : 4 * μ 0 ≤ μ k := by
                dsimp only [μ]
                have hp : (4 : ℝ) ^ 1 ≤ (4 : ℝ) ^ k := pow_le_pow_right₀ (by norm_num) (by omega)
                rw [pow_one] at hp; nlinarith only [hp, ha0]
              have hle : 4 * sT x / μ k ≤ 1 / 2 := (div_le_iff₀ (hμ_pos k)).mpr (by linarith only [hbig, h4, hμ_pos k])
              simp only [hle, ↓reduceIte]
            rw [hFk_0]; ring
    exact hstep M (by omega)
  have hsin_lt_top : ∀ α : ℝ, sinTilt α < 8 * μ (M - 1) := fun α => by
    have hb := (sinTilt_bounds α).2.1
    have hlt1 : 1 / Real.sqrt 2 < 1 := by
      rw [div_lt_one (Real.sqrt_pos.mpr (by norm_num))]
      rw [← Real.sqrt_one]; exact Real.sqrt_lt_sqrt (by norm_num) (by norm_num)
    linarith only [hb, hlt1, hμ_top_gt]
  have htele_pt : ∀ q ∈ P.squares, ∀ x ∈ q.openRegion,
      (sinTilt q.angle) ^ 2 * |G x - g0 x| ≤
        64 * ∑ j ∈ Finset.range M, (μ j) ^ 2 * |F j x - F0 j x| := fun q hq x hx => by
    have htele : G x - g0 x = ∑ j ∈ Finset.range M,
        (F0 j x - F j x) * (∏ r ∈ Finset.range j, (1 - F r x)) *
          (∏ r ∈ Finset.Ico (j + 1) M, (1 - F0 r x)) := by
      rw [← hprod_F0 x]
      have hgen : ∀ n : ℕ, (∏ j ∈ Finset.range n, (1 - F j x)) - (∏ j ∈ Finset.range n, (1 - F0 j x)) =
          ∑ j ∈ Finset.range n, (F0 j x - F j x) * (∏ r ∈ Finset.range j, (1 - F r x)) *
            (∏ r ∈ Finset.Ico (j + 1) n, (1 - F0 r x)) := by
        intro n
        induction n with
        | zero => simp
        | succ k ihk =>
          rw [Finset.prod_range_succ, Finset.prod_range_succ, Finset.sum_range_succ,
            show (∏ j ∈ Finset.range k, (1 - F j x)) * (1 - F k x) - (∏ j ∈ Finset.range k, (1 - F0 j x)) * (1 - F0 k x) =
              ((∏ j ∈ Finset.range k, (1 - F j x)) - (∏ j ∈ Finset.range k, (1 - F0 j x))) * (1 - F0 k x) +
              (F0 k x - F k x) * (∏ j ∈ Finset.range k, (1 - F j x)) by ring,
            ihk, Finset.sum_mul, Finset.Ico_self, Finset.prod_empty, mul_one]
          congr 1; refine Finset.sum_congr rfl fun j hj => ?_
          have hjk : j + 1 ≤ k := by have := Finset.mem_range.mp hj; omega
          rw [Finset.prod_Ico_succ_top hjk]; ring
      exact hgen M
    rw [htele, Finset.mul_sum]
    have htri := Finset.abs_sum_le_sum_abs (fun j => (F0 j x - F j x) *
      (∏ r ∈ Finset.range j, (1 - F r x)) * (∏ r ∈ Finset.Ico (j + 1) M, (1 - F0 r x))) (Finset.range M)
    refine (mul_le_mul_of_nonneg_left htri (sq_nonneg _)).trans ?_
    rw [Finset.mul_sum]
    refine Finset.sum_le_sum fun j hj => ?_
    have hjM : j < M := Finset.mem_range.mp hj
    have hp1 : |∏ r ∈ Finset.range j, (1 - F r x)| ≤ 1 := by
      rw [Finset.abs_prod]
      exact hprod_le_one _ _ fun r _ => ⟨abs_nonneg _, by
        rw [abs_of_nonneg (by linarith only [((hF_props r).2.1.1 x).2])]; linarith only [((hF_props r).2.1.1 x).1]⟩
    have hp2 : |∏ r ∈ Finset.Ico (j + 1) M, (1 - F0 r x)| ≤ 1 := by
      rw [Finset.abs_prod]
      exact hprod_le_one _ _ fun r _ => ⟨abs_nonneg _, by
        rw [abs_of_nonneg (by linarith only [((hF0_props r).2.2.1 x).2])]; linarith only [((hF0_props r).2.2.1 x).1]⟩
    by_cases hzero : (∏ r ∈ Finset.Ico (j + 1) M, (1 - F0 r x)) = 0
    · rw [hzero, mul_zero, abs_zero, mul_zero]; positivity
    · have hsin_le : sinTilt q.angle ≤ 8 * μ j := by
        by_cases htop : j = M - 1
        · rw [htop]; exact (hsin_lt_top _).le
        · have hj1 : j + 1 ∈ Finset.Ico (j + 1) M := Finset.mem_Ico.mpr ⟨le_rfl, by omega⟩
          have hne : 1 - F0 (j + 1) x ≠ 0 := fun h => hzero (Finset.prod_eq_zero hj1 h)
          have hlt1 : F0 (j + 1) x < 1 := lt_of_le_of_ne ((hF0_props (j + 1)).2.2.1 x).2 (by intro h; apply hne; linarith only [h])
          have hs_lt : sTilde P x < (1 / 4 : ℝ) * μ (j + 1) := by
            by_contra hge; push Not at hge
            have h1 : F0 (j + 1) x = 1 := by
              dsimp only [F0, sT]; unfold eta9
              have hc : 1 ≤ 4 * sTilde P x / μ (j + 1) := (one_le_div (hμ_pos (j + 1))).mpr (by linarith only [hge])
              simp only [show ¬ 4 * sTilde P x / μ (j + 1) ≤ 1 / 2 by linarith only [hc], hc, ↓reduceIte]
            linarith only [h1, hlt1]
          have h4 : (1 / 4 : ℝ) * μ (j + 1) = μ j := by dsimp only [μ]; rw [pow_succ']; ring
          have hqd := hsT.2.2.2.2.2.2.2.1 q hq x hx
          linarith only [hs_lt, h4, hqd, hμ_pos j]
      have hsq_le : (sinTilt q.angle) ^ 2 ≤ 64 * (μ j) ^ 2 := by
        have h := pow_le_pow_left₀ (sinTilt_bounds _).1 hsin_le 2; linarith only [h, show (8 * μ j) ^ 2 = 64 * (μ j) ^ 2 by ring]
      rw [abs_mul, abs_mul, abs_sub_comm (F0 j x) (F j x)]
      have hprod_le : |F j x - F0 j x| * |∏ r ∈ Finset.range j, (1 - F r x)| *
          |∏ r ∈ Finset.Ico (j + 1) M, (1 - F0 r x)| ≤ |F j x - F0 j x| := by
        calc _ ≤ |F j x - F0 j x| * 1 * 1 :=
              mul_le_mul (mul_le_mul_of_nonneg_left hp1 (abs_nonneg _)) hp2 (abs_nonneg _) (by positivity)
          _ = |F j x - F0 j x| := by ring
      calc (sinTilt q.angle) ^ 2 * (|F j x - F0 j x| * |∏ r ∈ Finset.range j, (1 - F r x)| *
            |∏ r ∈ Finset.Ico (j + 1) M, (1 - F0 r x)|)
          ≤ (64 * (μ j) ^ 2) * |F j x - F0 j x| :=
            mul_le_mul hsq_le hprod_le (by positivity) (by positivity)
        _ = 64 * ((μ j) ^ 2 * |F j x - F0 j x|) := by ring
  have hG1_prod_le : ∀ n ≤ M, ∀ i x, |G1seq n i x| ≤
      ∑ j ∈ Finset.range n, |F_d1 j i x| * ∏ l ∈ (Finset.range n).erase j, (1 - F l x) := by
    intro n
    induction n with
    | zero => intro _ _ _; simp [G1seq]
    | succ k ihk =>
      intro hkM i x
      dsimp only [G1seq]
      have h1F := (hF_props k).2.1.1 x
      have h1F_nn : 0 ≤ 1 - F k x := by linarith only [h1F.2]
      have hGk_nn : 0 ≤ Gseq k x := (hind k (by omega)).2.1.1 x |>.1
      have htri := abs_sub ((1 - F k x) * G1seq k i x) (Gseq k x * F_d1 k i x)
      rw [abs_mul, abs_mul, abs_of_nonneg h1F_nn, abs_of_nonneg hGk_nn] at htri
      have hstep1 := mul_le_mul_of_nonneg_left (ihk (by omega) i x) h1F_nn
      rw [Finset.mul_sum] at hstep1
      rw [Finset.sum_range_succ]
      have hlast : Gseq k x * |F_d1 k i x| = |F_d1 k i x| * ∏ l ∈ (Finset.range (k + 1)).erase k, (1 - F l x) := by
        have her : (Finset.range (k + 1)).erase k = Finset.range k := by
          ext l; simp only [Finset.mem_erase, Finset.mem_range]; omega
        rw [her, mul_comm]
      have hprev : ∑ j ∈ Finset.range k, (1 - F k x) * (|F_d1 j i x| * ∏ l ∈ (Finset.range k).erase j, (1 - F l x)) =
          ∑ j ∈ Finset.range k, |F_d1 j i x| * ∏ l ∈ (Finset.range (k + 1)).erase j, (1 - F l x) := by
        refine Finset.sum_congr rfl fun j hj => ?_
        have hjk : j < k := Finset.mem_range.mp hj
        have her : (Finset.range (k + 1)).erase j = insert k ((Finset.range k).erase j) := by
          ext l; simp only [Finset.mem_erase, Finset.mem_range, Finset.mem_insert]; omega
        have hnot : k ∉ (Finset.range k).erase j := fun h => by have := (Finset.mem_erase.mp h).2; simp at this
        rw [her, Finset.prod_insert hnot]; ring
      linarith only [htri, hstep1, hlast, hprev]
  have hgrad_pt : ∀ q ∈ P.squares, ∀ (i : Fin 2) (x : Fin 2 → ℝ), x ∈ q.openRegion →
      sinTilt q.angle * |d1 i x| ≤
        8 * (∑ j ∈ Finset.range M, μ j * |F_d1 j i x|) +
        (8 / 3 : ℝ) * K1_mol2D * (∑ r ∈ Finset.range M, (μ r) ^ 2 * |F r x - F0 r x|) := by
    intro q hq i x hx
    have h1 := mul_le_mul_of_nonneg_left (hG1_prod_le M le_rfl i x) (sinTilt_bounds q.angle).1
    rw [Finset.mul_sum] at h1
    rw [← Finset.sum_filter_add_sum_filter_not (Finset.range M) (fun j => sinTilt q.angle ≤ 8 * μ j)] at h1
    have hloc : ∑ j ∈ (Finset.range M).filter (fun j => sinTilt q.angle ≤ 8 * μ j),
        sinTilt q.angle * (|F_d1 j i x| * ∏ l ∈ (Finset.range M).erase j, (1 - F l x)) ≤
        8 * ∑ j ∈ Finset.range M, μ j * |F_d1 j i x| := by
      rw [Finset.mul_sum]
      refine (Finset.sum_le_sum fun j hj => ?_).trans
        (Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _) fun j _ _ => by have := hμ_pos j; positivity)
      have hle := (Finset.mem_filter.mp hj).2
      have hp : ∏ l ∈ (Finset.range M).erase j, (1 - F l x) ≤ 1 :=
        hprod_le_one _ _ fun l _ => ⟨by linarith only [((hF_props l).2.1.1 x).2], by linarith only [((hF_props l).2.1.1 x).1]⟩
      have hp_nn : 0 ≤ ∏ l ∈ (Finset.range M).erase j, (1 - F l x) :=
        Finset.prod_nonneg fun l _ => by linarith only [((hF_props l).2.1.1 x).2]
      calc sinTilt q.angle * (|F_d1 j i x| * ∏ l ∈ (Finset.range M).erase j, (1 - F l x))
          ≤ (8 * μ j) * (|F_d1 j i x| * 1) := mul_le_mul hle (mul_le_mul_of_nonneg_left hp (abs_nonneg _)) (by positivity) (by have := hμ_pos j; positivity)
        _ = 8 * (μ j * |F_d1 j i x|) := by ring
    have hfar : ∑ j ∈ (Finset.range M).filter (fun j => ¬ sinTilt q.angle ≤ 8 * μ j),
        sinTilt q.angle * (|F_d1 j i x| * ∏ l ∈ (Finset.range M).erase j, (1 - F l x)) ≤
        (8 / 3 : ℝ) * K1_mol2D * ∑ r ∈ Finset.range M, (μ r) ^ 2 * |F r x - F0 r x| := by
      let Sfar := (Finset.range M).filter (fun j => ¬ sinTilt q.angle ≤ 8 * μ j)
      by_cases hS : Sfar.Nonempty
      · rcases hS with ⟨j0, hj0⟩
        have hj0M : j0 < M := Finset.mem_range.mp (Finset.mem_filter.mp hj0).1
        have hj0_gt : 8 * μ j0 < sinTilt q.angle := lt_of_not_ge (Finset.mem_filter.mp hj0).2
        have hj0_lt : j0 + 1 < M := by
          by_contra hge; push Not at hge
          have heq : j0 = M - 1 := by omega
          rw [heq] at hj0_gt; linarith only [hj0_gt, hsin_lt_top q.angle]
        have hF0_act : F0 (j0 + 1) x = 1 := by
          dsimp only [F0, sT]; unfold eta9
          have hqd := hsT.2.2.2.2.2.2.2.1 q hq x hx
          have h4 : μ (j0 + 1) = 4 * μ j0 := by dsimp only [μ]; rw [pow_succ']; ring
          have h1' : 1 ≤ 4 * sTilde P x / μ (j0 + 1) := (one_le_div (hμ_pos (j0 + 1))).mpr (by linarith only [hj0_gt, hqd, h4, hμ_pos j0])
          simp only [show ¬ 4 * sTilde P x / μ (j0 + 1) ≤ 1 / 2 by linarith only [h1'], h1', ↓reduceIte]
        let Sact := (Finset.range M).filter (fun r => F0 r x = 1)
        have hSact_ne : Sact.Nonempty := ⟨j0 + 1, Finset.mem_filter.mpr ⟨Finset.mem_range.mpr hj0_lt, hF0_act⟩⟩
        let rStar := Sact.max' hSact_ne
        have hrStar_mem : rStar ∈ Sact := Finset.max'_mem Sact hSact_ne
        have hrStar_M : rStar < M := Finset.mem_range.mp (Finset.mem_filter.mp hrStar_mem).1
        have hrStar_1 : F0 rStar x = 1 := (Finset.mem_filter.mp hrStar_mem).2
        have hsin_le_r : sinTilt q.angle ≤ 8 * μ rStar := by
          by_cases htop : rStar = M - 1
          · rw [htop]; exact (hsin_lt_top _).le
          · have hnot1 : F0 (rStar + 1) x ≠ 1 := fun h1' => by
              have hmem : rStar + 1 ∈ Sact := Finset.mem_filter.mpr ⟨Finset.mem_range.mpr (by omega), h1'⟩
              have hle := Finset.le_max' Sact (rStar + 1) hmem
              dsimp only [rStar] at hle; omega
            have hlt1 : F0 (rStar + 1) x < 1 := lt_of_le_of_ne ((hF0_props (rStar + 1)).2.2.1 x).2 hnot1
            have hs_lt : sTilde P x < (1 / 4 : ℝ) * μ (rStar + 1) := by
              by_contra hge; push Not at hge
              have h1' : F0 (rStar + 1) x = 1 := by
                dsimp only [F0, sT]; unfold eta9
                have hc : 1 ≤ 4 * sTilde P x / μ (rStar + 1) := (one_le_div (hμ_pos (rStar + 1))).mpr (by linarith only [hge])
                simp only [show ¬ 4 * sTilde P x / μ (rStar + 1) ≤ 1 / 2 by linarith only [hc], hc, ↓reduceIte]
              linarith only [h1', hlt1]
            have h4 : (1 / 4 : ℝ) * μ (rStar + 1) = μ rStar := by dsimp only [μ]; rw [pow_succ']; ring
            linarith only [hs_lt, h4, hsT.2.2.2.2.2.2.2.1 q hq x hx, hμ_pos rStar]
        have hj_lt_r : ∀ j ∈ Sfar, j < rStar := fun j hj => by
          have hj_gt : 8 * μ j < sinTilt q.angle := lt_of_not_ge (Finset.mem_filter.mp hj).2
          have hμ_lt : μ j < μ rStar := by linarith only [hj_gt, hsin_le_r]
          by_contra hge; push Not at hge
          have hpow : (4 : ℝ) ^ rStar ≤ (4 : ℝ) ^ j := pow_le_pow_right₀ (by norm_num) hge
          have : μ rStar ≤ μ j := mul_le_mul_of_nonneg_right hpow ha0.le
          linarith only [hμ_lt, this]
        have h1F_eq : 1 - F rStar x = |F rStar x - F0 rStar x| := by
          rw [hrStar_1, abs_sub_comm, abs_of_nonneg (by linarith only [((hF_props rStar).2.1.1 x).2])]
        have hsum_far_le : ∑ j ∈ Sfar, sinTilt q.angle * (|F_d1 j i x| * ∏ l ∈ (Finset.range M).erase j, (1 - F l x)) ≤
            (8 * μ rStar) * |F rStar x - F0 rStar x| * (K1_mol2D * ∑ j ∈ Finset.range rStar, μ j) := by
          rw [Finset.mul_sum, Finset.mul_sum]
          refine (Finset.sum_le_sum fun j hj => ?_).trans
            (Finset.sum_le_sum_of_subset_of_nonneg (fun j hj => Finset.mem_range.mpr (hj_lt_r j hj))
              fun j _ _ => by have := hμ_pos j; positivity)
          have hjr : j ≠ rStar := (hj_lt_r j hj).ne
          have hr_in : rStar ∈ (Finset.range M).erase j := Finset.mem_erase.mpr ⟨hjr.symm, Finset.mem_range.mpr hrStar_M⟩
          have hp_le : ∏ l ∈ (Finset.range M).erase j, (1 - F l x) ≤ 1 - F rStar x := by
            rw [← Finset.mul_prod_erase _ _ hr_in]
            have hrem : ∏ l ∈ ((Finset.range M).erase j).erase rStar, (1 - F l x) ≤ 1 :=
              hprod_le_one _ _ fun l _ => ⟨by linarith only [((hF_props l).2.1.1 x).2], by linarith only [((hF_props l).2.1.1 x).1]⟩
            exact (mul_le_mul_of_nonneg_left hrem (by linarith only [((hF_props rStar).2.1.1 x).2])).trans (by rw [mul_one])
          have hp_nn : 0 ≤ ∏ l ∈ (Finset.range M).erase j, (1 - F l x) :=
            Finset.prod_nonneg fun l _ => by linarith only [((hF_props l).2.1.1 x).2]
          have hFd := (hF_props j).2.2.2.1 i x
          calc sinTilt q.angle * (|F_d1 j i x| * ∏ l ∈ (Finset.range M).erase j, (1 - F l x))
              ≤ (8 * μ rStar) * ((K1_mol2D * μ j) * (1 - F rStar x)) :=
                mul_le_mul hsin_le_r (mul_le_mul hFd hp_le hp_nn (by have := hμ_pos j; positivity))
                  (by positivity) (by have := hμ_pos rStar; positivity)
            _ = 8 * μ rStar * |F rStar x - F0 rStar x| * (K1_mol2D * μ j) := by rw [h1F_eq]; ring
        have hgeom : ∑ j ∈ Finset.range rStar, μ j ≤ (1 / 3 : ℝ) * μ rStar := by
          have hgen : ∀ n : ℕ, ∑ j ∈ Finset.range n, μ j = ((4 : ℝ) ^ n - 1) / 3 * a := by
            intro n; induction n with
            | zero => simp
            | succ k ihk => rw [Finset.sum_range_succ, ihk]; dsimp only [μ]; rw [pow_succ']; ring
          rw [hgen rStar]; dsimp only [μ]; linarith only [ha0]
        have hsingle : (μ rStar) ^ 2 * |F rStar x - F0 rStar x| ≤
            ∑ r ∈ Finset.range M, (μ r) ^ 2 * |F r x - F0 r x| :=
          Finset.single_le_sum (f := fun r => (μ r) ^ 2 * |F r x - F0 r x|) (fun r _ => by positivity) (Finset.mem_range.mpr hrStar_M)
        calc _ ≤ (8 * μ rStar) * |F rStar x - F0 rStar x| * (K1_mol2D * ((1 / 3 : ℝ) * μ rStar)) :=
              hsum_far_le.trans (mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hgeom hK1_pos.le)
                (by have := hμ_pos rStar; positivity))
          _ = (8 / 3 : ℝ) * K1_mol2D * ((μ rStar) ^ 2 * |F rStar x - F0 rStar x|) := by ring
          _ ≤ (8 / 3 : ℝ) * K1_mol2D * ∑ r ∈ Finset.range M, (μ r) ^ 2 * |F r x - F0 r x| :=
              mul_le_mul_of_nonneg_left hsingle (by positivity)
      · change ∑ j ∈ Sfar, _ ≤ _
        rw [Finset.not_nonempty_iff_eq_empty.mp hS, Finset.sum_empty]
        exact mul_nonneg (by positivity) (Finset.sum_nonneg fun _ _ => by positivity)
    change sinTilt q.angle * |G1seq M i x| ≤ _
    linarith only [h1, hloc, hfar]
  have hfar_pt : ∀ q ∈ P.squares, 8 * a < sinTilt q.angle →
      ∀ x ∈ q.openRegion, sinTilt q.angle * G x ≤
        8 * ∑ r ∈ Finset.range M, μ r * |F r x - F0 r x| := fun q hq hqgt x hx => by
    have hF0_1 : F0 1 x = 1 := by
      dsimp only [F0, sT]; unfold eta9
      have hqd := hsT.2.2.2.2.2.2.2.1 q hq x hx
      have h4 : μ 1 = 4 * a := by dsimp only [μ]; ring
      have h1 : 1 ≤ 4 * sTilde P x / μ 1 := (one_le_div (hμ_pos 1)).mpr (by linarith only [hqgt, hqd, h4, ha0])
      simp only [show ¬ 4 * sTilde P x / μ 1 ≤ 1 / 2 by linarith only [h1], h1, ↓reduceIte]
    let Sact := (Finset.range M).filter (fun r => F0 r x = 1)
    have hSact_ne : Sact.Nonempty := ⟨1, Finset.mem_filter.mpr ⟨Finset.mem_range.mpr (by omega), hF0_1⟩⟩
    let rStar := Sact.max' hSact_ne
    have hrStar_mem : rStar ∈ Sact := Finset.max'_mem Sact hSact_ne
    have hrStar_M : rStar < M := Finset.mem_range.mp (Finset.mem_filter.mp hrStar_mem).1
    have hrStar_1 : F0 rStar x = 1 := (Finset.mem_filter.mp hrStar_mem).2
    have hsin_le_r : sinTilt q.angle ≤ 8 * μ rStar := by
      by_cases htop : rStar = M - 1
      · rw [htop]; exact (hsin_lt_top _).le
      · have hnot1 : F0 (rStar + 1) x ≠ 1 := fun h1 => by
          have hmem : rStar + 1 ∈ Sact := Finset.mem_filter.mpr ⟨Finset.mem_range.mpr (by omega), h1⟩
          have hle := Finset.le_max' Sact (rStar + 1) hmem; dsimp only [rStar] at hle; omega
        have hlt1 : F0 (rStar + 1) x < 1 := lt_of_le_of_ne ((hF0_props (rStar + 1)).2.2.1 x).2 hnot1
        have hs_lt : sTilde P x < (1 / 4 : ℝ) * μ (rStar + 1) := by
          by_contra hge; push Not at hge
          have h1 : F0 (rStar + 1) x = 1 := by
            dsimp only [F0, sT]; unfold eta9
            have hc : 1 ≤ 4 * sTilde P x / μ (rStar + 1) := (one_le_div (hμ_pos (rStar + 1))).mpr (by linarith only [hge])
            simp only [show ¬ 4 * sTilde P x / μ (rStar + 1) ≤ 1 / 2 by linarith only [hc], hc, ↓reduceIte]
          linarith only [h1, hlt1]
        have h4 : (1 / 4 : ℝ) * μ (rStar + 1) = μ rStar := by dsimp only [μ]; rw [pow_succ']; ring
        linarith only [hs_lt, h4, hsT.2.2.2.2.2.2.2.1 q hq x hx, hμ_pos rStar]
    have hG_le : G x ≤ 1 - F rStar x := by
      dsimp only [G, Gseq]
      rw [← Finset.mul_prod_erase _ _ (Finset.mem_range.mpr hrStar_M)]
      have hrem : ∏ l ∈ (Finset.range M).erase rStar, (1 - F l x) ≤ 1 :=
        hprod_le_one _ _ fun l _ => ⟨by linarith only [((hF_props l).2.1.1 x).2], by linarith only [((hF_props l).2.1.1 x).1]⟩
      exact (mul_le_mul_of_nonneg_left hrem (by linarith only [((hF_props rStar).2.1.1 x).2])).trans (by rw [mul_one])
    have h1F_eq : 1 - F rStar x = |F rStar x - F0 rStar x| := by
      rw [hrStar_1, abs_sub_comm, abs_of_nonneg (by linarith only [((hF_props rStar).2.1.1 x).2])]
    have hsingle : μ rStar * |F rStar x - F0 rStar x| ≤ ∑ r ∈ Finset.range M, μ r * |F r x - F0 r x| :=
      Finset.single_le_sum (f := fun r => μ r * |F r x - F0 r x|) (fun r _ => by have := hμ_pos r; positivity) (Finset.mem_range.mpr hrStar_M)
    calc sinTilt q.angle * G x
        ≤ (8 * μ rStar) * |F rStar x - F0 rStar x| :=
          mul_le_mul hsin_le_r (hG_le.trans_eq h1F_eq) (hM_ind.2.1.1 x).1 (by have := hμ_pos rStar; positivity)
      _ = 8 * (μ rStar * |F rStar x - F0 rStar x|) := by ring
      _ ≤ 8 * ∑ r ∈ Finset.range M, μ r * |F r x - F0 r x| := mul_le_mul_of_nonneg_left hsingle (by norm_num)
  have hsum_disj_le : ∀ (f : (Fin 2 → ℝ) → ℝ), Integrable f volume → (∀ x, 0 ≤ f x) →
      ∑ q ∈ P.squares, ∫ x in q.openRegion, f x ≤ ∫ x : Fin 2 → ℝ, f x := fun f hfi hfnn => by
    rw [← integral_biUnion_finset P.squares (fun q _ => q.openRegion_measurableSet)
      P.pairwiseDisjoint (fun _ _ => hfi.integrableOn)]
    exact setIntegral_le_integral hfi (Eventually.of_forall hfnn)
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hC2_nn : 0 ≤ C_con := C_con_pos.le
  -- Radial contraction collar bound on `sinTilt q.angle ≤ a / 16`
  have hcollar : ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ a / 16),
      (1 - ∫ x in q.openRegion, g0 x) * (sinTilt q.angle) ^ 2 ≤ C_mask_weighted * D := by
    let Flo : (Fin 2 → ℝ) → ℝ := fun x => eta9 (8 * sT x / a)
    let Flo_d : Fin 2 → (Fin 2 → ℝ) → ℝ := fun i x => (8 / a) * eta9_d1 (8 * sT x / a) * dsT i x
    have hFloc : Continuous Flo := hη_c.comp ((continuous_const.mul hsT.1).div_const a)
    have hFlodc : ∀ i, Continuous (Flo_d i) := fun i =>
      (continuous_const.mul (hη1_c.comp ((continuous_const.mul hsT.1).div_const a))).mul (hsT.2.1 i)
    have hFloder : ∀ i x, HasDerivAt (fun s : ℝ => Flo (x + s • stdBasis2 i)) (Flo_d i x) 0 := fun i x => by
      have hlin := ((hsT.2.2.2.2.2.1 i x).const_mul 8).div_const a
      have heta := (eta9_hasDerivAt_all (8 * sTilde P (x + (0 : ℝ) • stdBasis2 i) / a)).1
      have hc := heta.comp 0 hlin
      have hder : eta9_d1 (8 * sTilde P (x + (0 : ℝ) • stdBasis2 i) / a) * (8 * sTilde_d1 P i x / a) = Flo_d i x := by
        dsimp only [Flo_d, sT, dsT]; simp only [zero_smul, add_zero]; ring
      exact hc.congr_deriv hder
    have hF0_le_Flo : ∀ x, F0 0 x ≤ Flo x := fun x => by
      dsimp only [F0, Flo, μ]; rw [pow_zero, one_mul]
      have hle : 4 * sT x / a ≤ 8 * sT x / a := div_le_div_of_nonneg_right (by linarith only [(hsT.2.2.1 x).1]) ha0.le
      have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt
        (fun t _ => (eta9_hasDerivAt_all t).1) (hη1_c.intervalIntegrable (4 * sT x / a) (8 * sT x / a))
      have hnn : 0 ≤ ∫ t in (4 * sT x / a)..(8 * sT x / a), eta9_d1 t :=
        intervalIntegral.integral_nonneg hle fun t _ => (eta9_bounds t).2.1.1
      linarith only [hftc, hnn]
    have hFlod_bd : ∀ i x, |Flo_d i x| ≤ (40 / a) * |dsT i x| := fun i x => by
      dsimp only [Flo_d]; rw [abs_mul, abs_mul, abs_of_pos (by positivity : 0 < 8 / a),
        abs_of_nonneg (eta9_bounds _).2.1.1]
      have h1 : (8 / a) * eta9_d1 (8 * sT x / a) ≤ 40 / a := by
        calc (8 / a) * eta9_d1 (8 * sT x / a) ≤ (8 / a) * 5 := mul_le_mul_of_nonneg_left (eta9_bounds _).2.1.2 (by positivity)
          _ = 40 / a := by ring
      exact mul_le_mul_of_nonneg_right h1 (abs_nonneg _)
    have hterm : ∀ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ a / 16),
        (1 - ∫ x in q.openRegion, g0 x) * (sinTilt q.angle) ^ 2 ≤
        (a / 6) * ∫ z in q.openRegion, (|dsT 0 z| + |dsT 1 z|) := fun q hq => by
      have hqP : q ∈ P.squares := (Finset.mem_filter.mp hq).1
      have hsin_le := (Finset.mem_filter.mp hq).2
      have h1sub : 1 - ∫ x in q.openRegion, g0 x = ∫ x in q.openRegion, F0 0 x := by
        dsimp only [g0]
        rw [integral_sub (integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top))
          (((hF0_props 0).1.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion),
          setIntegral_const, Measure.real, q.volume_openRegion, ENNReal.toReal_one, smul_eq_mul, one_mul]; ring
      rw [h1sub]
      have hFlo_zero : ∀ x ∈ q.innerBox, Flo x = 0 := fun x hx => by
        dsimp only [Flo, sT]; rw [hsT.2.2.2.2.2.2.2.2 q hqP x hx]; unfold eta9
        have hle : 8 * sinTilt q.angle / a ≤ 1 / 2 := (div_le_iff₀ ha0).mpr (by linarith only [hsin_le])
        simp only [hle, ↓reduceIte]
      have hrc := radial_contraction_openRegion_le q hFloc (hFlodc 0) (hFlodc 1) (hFloder 0) (hFloder 1) hFlo_zero
      have hle_Flo : ∫ x in q.openRegion, F0 0 x ≤ ∫ x in q.openRegion, |Flo x| :=
        setIntegral_mono_on (((hF0_props 0).1.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
          ((hFloc.abs.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
          q.openRegion_measurableSet fun x _ => (hF0_le_Flo x).trans (le_abs_self _)
      have hbd_grad : ∫ z in q.openRegion, (|Flo_d 0 z| + |Flo_d 1 z|) ≤
          (40 / a) * ∫ z in q.openRegion, (|dsT 0 z| + |dsT 1 z|) := by
        rw [← integral_const_mul]
        refine setIntegral_mono_on
          ((((hFlodc 0).abs.add (hFlodc 1).abs).continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
          (((continuous_const.mul ((hsT.2.1 0).abs.add (hsT.2.1 1).abs)).continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
          q.openRegion_measurableSet fun z _ => by have := hFlod_bd 0 z; have := hFlod_bd 1 z; linarith only [this, hFlod_bd 0 z]
      have hsq : (sinTilt q.angle) ^ 2 ≤ (a / 16) ^ 2 :=
        pow_le_pow_left₀ (sinTilt_bounds _).1 hsin_le 2
      have hgrad_nn : 0 ≤ ∫ z in q.openRegion, (|dsT 0 z| + |dsT 1 z|) :=
        setIntegral_nonneg q.openRegion_measurableSet fun _ _ => by positivity
      calc (∫ x in q.openRegion, F0 0 x) * (sinTilt q.angle) ^ 2
          ≤ ((40 / a) * ∫ z in q.openRegion, (|dsT 0 z| + |dsT 1 z|)) * (a / 16) ^ 2 :=
            mul_le_mul (hle_Flo.trans (hrc.trans hbd_grad)) hsq (sq_nonneg _) (by positivity)
        _ = (5 / 32 : ℝ) * a * ∫ z in q.openRegion, (|dsT 0 z| + |dsT 1 z|) := by field_simp [ha0.ne']; ring
        _ ≤ (a / 6) * ∫ z in q.openRegion, (|dsT 0 z| + |dsT 1 z|) :=
            mul_le_mul_of_nonneg_right (by linarith only [ha0]) hgrad_nn
    calc ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ a / 16),
          (1 - ∫ x in q.openRegion, g0 x) * (sinTilt q.angle) ^ 2
        ≤ ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ a / 16),
            (a / 6) * ∫ z in q.openRegion, (|dsT 0 z| + |dsT 1 z|) := Finset.sum_le_sum hterm
      _ ≤ (a / 6) * ∑ q ∈ P.squares, ∫ z in q.openRegion, (|dsT 0 z| + |dsT 1 z|) := by
            rw [← Finset.mul_sum]
            exact mul_le_mul_of_nonneg_left (Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _)
              fun q _ _ => setIntegral_nonneg q.openRegion_measurableSet fun _ _ => by positivity) (by positivity)
      _ ≤ (a / 6) * ∫ z : Fin 2 → ℝ, (|dsT 0 z| + |dsT 1 z|) :=
            mul_le_mul_of_nonneg_left (hsum_disj_le _ hdsT_sum_int fun _ => by positivity) (by positivity)
      _ ≤ (a / 6) * (2 * C_con * D) := by
            rw [integral_add (hsT.2.2.2.2.2.2.1 0).1.abs (hsT.2.2.2.2.2.2.1 1).1.abs]
            exact mul_le_mul_of_nonneg_left (by linarith only [(hsT.2.2.2.2.2.2.1 0).2, (hsT.2.2.2.2.2.2.1 1).2]) (by positivity)
      _ ≤ C_mask_weighted * D := by
            have hCD : 0 ≤ C_con * D := mul_nonneg hC2_nn hD_nn
            unfold C_mask_weighted K1_mol2D; nlinarith only [ha0, ha1, hCD, hD_nn]
  -- Assemble all 7 fields of the bundle
  refine ⟨G, g0, d1, d2, d3,
    ⟨hM_ind.1.1, continuous_const.sub (hF0_props 0).1, hM_ind.1.2.1, hM_ind.1.2.2.1, hM_ind.1.2.2.2⟩,
    ⟨hM_ind.2.1.1, fun x => ⟨by linarith only [((hF0_props 0).2.2.1 x).2], by linarith only [((hF0_props 0).2.2.1 x).1]⟩,
      hM_ind.2.1.2.1, hM_ind.2.1.2.2⟩,
    hM_ind.2.2.1,
    ⟨fun i x => (hM_ind.2.2.2.1 i x).trans (by
        have hμM : μ M ≤ 2 := by
          have h1 : μ M = 4 * μ (M - 1) := by dsimp only [μ]; (conv_lhs => rw [show M = (M - 1) + 1 by omega]); rw [pow_succ']; ring
          rw [h1]; linarith only [hμ_le_half (M - 1) (by omega)]
        unfold C_mask K1_mol2D K2_mol2D; nlinarith only [hμM, C_con_pos]),
      fun i => ⟨(hM_ind.2.2.2.2.2.1 i).1, (hM_ind.2.2.2.2.2.1 i).2.trans (by
        have h1 := mul_le_mul_of_nonneg_left hB_sum_le (by positivity : 0 ≤ 20 / a)
        have h2 : (20 / a) * (2 * C_con * D) = ((40 * C_con) / a) * D := by ring
        have h3 : 40 * C_con ≤ C_mask := by unfold C_mask K1_mol2D K2_mol2D; linarith only [C_con_pos]
        calc (20 / a) * ∑ j ∈ Finset.range M, B j ≤ (20 / a) * (2 * C_con * D) := h1
          _ = ((40 * C_con) / a) * D := h2
          _ ≤ (C_mask / a) * D := mul_le_mul_of_nonneg_right (div_le_div_of_nonneg_right h3 ha0.le) hD_nn)⟩,
      fun i1 i2 => ⟨(hM_ind.2.2.2.2.2.2.1 i1 i2).1, (hM_ind.2.2.2.2.2.2.1 i1 i2).2.trans (by
        have h1 := mul_le_mul_of_nonneg_left hB_sum_le (by positivity : 0 ≤ (100 / 3 : ℝ) * K1_mol2D)
        have h2 : (100 / 3 : ℝ) * K1_mol2D * (2 * C_con * D) ≤ C_mask * D := by
          unfold C_mask K1_mol2D K2_mol2D; nlinarith only [hC2_nn, hD_nn]
        exact h1.trans h2)⟩,
      fun i1 i2 i3 => ⟨(hM_ind.2.2.2.2.2.2.2 i1 i2 i3).1, (hM_ind.2.2.2.2.2.2.2 i1 i2 i3).2.trans (by
        have h1 := mul_le_mul_of_nonneg_left hB_sum_le (by positivity : 0 ≤ 12 * K1_mol2D ^ 2 + 12 * K2_mol2D)
        have h2 : (12 * K1_mol2D ^ 2 + 12 * K2_mol2D) * (2 * C_con * D) ≤ C_mask * D := by
          unfold C_mask K1_mol2D K2_mol2D; nlinarith only [hC2_nn, hD_nn]
        exact h1.trans h2)⟩⟩,
    ⟨fun q hq hqge x hx => by
        dsimp only [g0, F0, sT, μ]; rw [pow_zero, one_mul]; unfold eta9
        have hqd := hsT.2.2.2.2.2.2.2.1 q hq x hx
        have h1 : 1 ≤ 4 * sTilde P x / a := (one_le_div ha0).mpr (by linarith only [hqge, hqd])
        simp only [show ¬ 4 * sTilde P x / a ≤ 1 / 2 by linarith only [h1], h1, ↓reduceIte, sub_self],
      hcollar⟩,
    ⟨by
        have htot_int : Integrable (fun x => 64 * ∑ j ∈ Finset.range M, (μ j) ^ 2 * |F j x - F0 j x|) volume :=
          (integrable_finset_sum_real _ fun j _ => ((hF_props j).2.2.2.2.2.2.2.2.1.abs).const_mul _).const_mul 64
        have hq_le : ∀ q ∈ P.squares, (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x| ≤
            ∫ x in q.openRegion, 64 * ∑ j ∈ Finset.range M, (μ j) ^ 2 * |F j x - F0 j x| := fun q hq => by
          rw [← integral_const_mul]
          exact setIntegral_mono_on
            (((continuous_const.mul ((hM_ind.1.1.sub (continuous_const.sub (hF0_props 0).1)).abs)).continuousOn.integrableOn_compact
              q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
            htot_int.integrableOn q.openRegion_measurableSet fun x hx => htele_pt q hq x hx
        calc ∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x|
            ≤ ∑ q ∈ P.squares, ∫ x in q.openRegion, 64 * ∑ j ∈ Finset.range M, (μ j) ^ 2 * |F j x - F0 j x| :=
              Finset.sum_le_sum hq_le
          _ ≤ ∫ x : Fin 2 → ℝ, 64 * ∑ j ∈ Finset.range M, (μ j) ^ 2 * |F j x - F0 j x| :=
              hsum_disj_le _ htot_int fun x => mul_nonneg (by norm_num) (Finset.sum_nonneg fun _ _ => by positivity)
          _ = 64 * ∑ j ∈ Finset.range M, (μ j) ^ 2 * ∫ x, |F j x - F0 j x| := by
              rw [integral_const_mul, integral_finset_sum_real _ fun j _ => ((hF_props j).2.2.2.2.2.2.2.2.1.abs).const_mul _]
              congr 1; refine Finset.sum_congr rfl fun j _ => integral_const_mul _ _
          _ ≤ 64 * ∑ j ∈ Finset.range M, 20 * B j := by
              refine mul_le_mul_of_nonneg_left (Finset.sum_le_sum fun j _ => ?_) (by norm_num)
              have h := mul_le_mul_of_nonneg_left (hF_props j).2.2.2.2.2.2.2.2.2 (sq_nonneg (μ j))
              exact h.trans_eq (by have := hμ_pos j; field_simp [this.ne'])
          _ ≤ C_mask_weighted * D := by
              rw [← Finset.mul_sum]; unfold C_mask_weighted K1_mol2D; nlinarith only [hB_sum_le, hC2_nn, hD_nn],
      fun i => by
        let H1 : (Fin 2 → ℝ) → ℝ := fun x => 8 * ∑ j ∈ Finset.range M, μ j * |F_d1 j i x|
        let H2 : (Fin 2 → ℝ) → ℝ := fun x => (8 / 3 : ℝ) * K1_mol2D * ∑ r ∈ Finset.range M, (μ r) ^ 2 * |F r x - F0 r x|
        have hH1_int : Integrable H1 volume :=
          (integrable_finset_sum_real _ fun j _ => ((hF_props j).2.2.2.2.2.1 i).1.abs.const_mul _).const_mul 8
        have hH2_int : Integrable H2 volume :=
          (integrable_finset_sum_real _ fun r _ => (hF_props r).2.2.2.2.2.2.2.2.1.abs.const_mul _).const_mul _
        have hH12_int : Integrable (fun x => H1 x + H2 x) volume := hH1_int.add hH2_int
        have hq_le : ∀ q ∈ P.squares, sinTilt q.angle * ∫ x in q.openRegion, |d1 i x| ≤
            ∫ x in q.openRegion, (H1 x + H2 x) := fun q hq => by
          rw [← integral_const_mul]
          exact setIntegral_mono_on
            (((continuous_const.mul (hM_ind.1.2.1 i).abs).continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
            hH12_int.integrableOn q.openRegion_measurableSet fun x hx => hgrad_pt q hq i x hx
        have hI1 : ∫ x, H1 x ≤ 160 * ∑ j ∈ Finset.range M, B j := by
          dsimp only [H1]
          rw [integral_const_mul, integral_finset_sum_real _ fun j _ => ((hF_props j).2.2.2.2.2.1 i).1.abs.const_mul _]
          calc 8 * ∑ j ∈ Finset.range M, ∫ x, μ j * |F_d1 j i x|
              = 8 * ∑ j ∈ Finset.range M, μ j * ∫ x, |F_d1 j i x| := by
                congr 1; refine Finset.sum_congr rfl fun j _ => integral_const_mul _ _
            _ ≤ 8 * ∑ j ∈ Finset.range M, 20 * B j := by
                refine mul_le_mul_of_nonneg_left (Finset.sum_le_sum fun j _ => ?_) (by norm_num)
                have h := mul_le_mul_of_nonneg_left ((hF_props j).2.2.2.2.2.1 i).2 (hμ_pos j).le
                exact h.trans_eq (by have := hμ_pos j; field_simp [this.ne'])
            _ = 160 * ∑ j ∈ Finset.range M, B j := by rw [← Finset.mul_sum]; ring
        have hI2 : ∫ x, H2 x ≤ (160 / 3 : ℝ) * K1_mol2D * ∑ r ∈ Finset.range M, B r := by
          dsimp only [H2]
          rw [integral_const_mul, integral_finset_sum_real _ fun r _ => (hF_props r).2.2.2.2.2.2.2.2.1.abs.const_mul _]
          calc (8 / 3 : ℝ) * K1_mol2D * ∑ r ∈ Finset.range M, ∫ x, (μ r) ^ 2 * |F r x - F0 r x|
              = (8 / 3 : ℝ) * K1_mol2D * ∑ r ∈ Finset.range M, (μ r) ^ 2 * ∫ x, |F r x - F0 r x| := by
                congr 1; refine Finset.sum_congr rfl fun r _ => integral_const_mul _ _
            _ ≤ (8 / 3 : ℝ) * K1_mol2D * ∑ r ∈ Finset.range M, 20 * B r := by
                refine mul_le_mul_of_nonneg_left (Finset.sum_le_sum fun r _ => ?_) (by positivity)
                have h := mul_le_mul_of_nonneg_left (hF_props r).2.2.2.2.2.2.2.2.2 (sq_nonneg (μ r))
                exact h.trans_eq (by have := hμ_pos r; field_simp [this.ne'])
            _ = (160 / 3 : ℝ) * K1_mol2D * ∑ r ∈ Finset.range M, B r := by rw [← Finset.mul_sum]; ring
        calc ∑ q ∈ P.squares, sinTilt q.angle * ∫ x in q.openRegion, |d1 i x|
            ≤ ∑ q ∈ P.squares, ∫ x in q.openRegion, (H1 x + H2 x) := Finset.sum_le_sum hq_le
          _ ≤ ∫ x, (H1 x + H2 x) := hsum_disj_le _ hH12_int fun x =>
              add_nonneg (mul_nonneg (by norm_num) (Finset.sum_nonneg fun j _ => by have := hμ_pos j; positivity))
                (mul_nonneg (by positivity) (Finset.sum_nonneg fun _ _ => by positivity))
          _ = (∫ x, H1 x) + (∫ x, H2 x) := integral_add hH1_int hH2_int
          _ ≤ C_mask_weighted * D := by
              unfold K1_mol2D at hI2; unfold C_mask_weighted K1_mol2D
              nlinarith only [hI1, hI2, hB_sum_le, hC2_nn, hD_nn]⟩,
    by
      let Hfar : (Fin 2 → ℝ) → ℝ := fun x => 8 * ∑ r ∈ Finset.range M, μ r * |F r x - F0 r x|
      have hHfar_int : Integrable Hfar volume :=
        (integrable_finset_sum_real _ fun r _ => (hF_props r).2.2.2.2.2.2.2.2.1.abs.const_mul _).const_mul 8
      have hq_le : ∀ q ∈ P.squares.filter (fun q => 8 * a < sinTilt q.angle),
          sinTilt q.angle * ∫ x in q.openRegion, G x ≤ ∫ x in q.openRegion, Hfar x := fun q hq => by
        have hqP : q ∈ P.squares := (Finset.mem_filter.mp hq).1
        rw [← integral_const_mul]
        exact setIntegral_mono_on
          (((continuous_const.mul hM_ind.1.1).continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
          hHfar_int.integrableOn q.openRegion_measurableSet fun x hx => hfar_pt q hqP (Finset.mem_filter.mp hq).2 x hx
      calc ∑ q ∈ P.squares.filter (fun q => 8 * a < sinTilt q.angle),
            sinTilt q.angle * ∫ x in q.openRegion, G x
          ≤ ∑ q ∈ P.squares.filter (fun q => 8 * a < sinTilt q.angle),
              ∫ x in q.openRegion, Hfar x := Finset.sum_le_sum hq_le
        _ ≤ ∑ q ∈ P.squares, ∫ x in q.openRegion, Hfar x :=
            Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _) fun q _ _ =>
              setIntegral_nonneg q.openRegion_measurableSet fun _ _ =>
                mul_nonneg (by norm_num) (Finset.sum_nonneg fun r _ => by have := hμ_pos r; positivity)
        _ ≤ ∫ x, Hfar x := hsum_disj_le _ hHfar_int fun _ =>
            mul_nonneg (by norm_num) (Finset.sum_nonneg fun r _ => by have := hμ_pos r; positivity)
        _ = 8 * ∑ r ∈ Finset.range M, μ r * ∫ x, |F r x - F0 r x| := by
            dsimp only [Hfar]
            rw [integral_const_mul, integral_finset_sum_real _ fun r _ => (hF_props r).2.2.2.2.2.2.2.2.1.abs.const_mul _]
            congr 1; refine Finset.sum_congr rfl fun r _ => integral_const_mul _ _
        _ ≤ 8 * ∑ r ∈ Finset.range M, (20 / a) * B r := by
            refine mul_le_mul_of_nonneg_left (Finset.sum_le_sum fun r _ => ?_) (by norm_num)
            have hμr := hμ_pos r
            have h1 := (mul_le_mul_of_nonneg_left (hF_props r).2.2.2.2.2.2.2.2.2 hμr.le).trans_eq
              (by field_simp [hμr.ne'] : μ r * (20 / (μ r) ^ 2 * B r) = (20 / μ r) * B r)
            exact h1.trans (mul_le_mul_of_nonneg_right (div_le_div_of_nonneg_left (by norm_num) ha0 (hμ_ge_a r)) (hB_nn r))
        _ ≤ (C_mask_weighted / a) * D := by
            rw [← Finset.mul_sum]
            have h1 := mul_le_mul_of_nonneg_left hB_sum_le (by positivity : 0 ≤ 8 * (20 / a))
            have h2 : 8 * (20 / a) * (2 * C_con * D) = ((320 * C_con) / a) * D := by ring
            have h3 : 320 * C_con ≤ C_mask_weighted := by unfold C_mask_weighted K1_mol2D; linarith only [C_con_pos]
            exact (by linarith only [h1, h2] : 8 * ((20 / a) * ∑ r ∈ Finset.range M, B r) ≤ ((320 * C_con) / a) * D).trans
              (mul_le_mul_of_nonneg_right (div_le_div_of_nonneg_right h3 ha0.le) hD_nn)⟩

/-! ## Section 3: Fixed-Phase Harmonic Flux Estimate -/

/-- Smooth-cutoff fixed-phase harmonic flux inequality: for every integer `k ≥ 2`, `δ ∈ (0, 1/2]`,
cutoff `a ∈ (0, 1/8]`, and packing `P : Packing (k - δ)`, there exist tile weights `b : UnitSquare → ℝ`
in `[0, 1]` vanishing on `sinTilt q.angle ≥ a`, obeying the collar bound on `sinTilt q.angle ≤ a / 16`
and the linear harmonic flux bound `∑ q ∈ P.squares, b q * (-∫_q H₁₂(δ; x) dx) ≤ C_flux * wastedArea P`. -/
theorem fixed_phase_harmonic_flux {k : ℕ} {δ a : ℝ} (hk : 2 ≤ k) (_hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (ha0 : 0 < a) (ha1 : a ≤ 1 / 8) (P : Packing ((k : ℝ) - δ)) :
    let D := wastedArea P
    ∃ b : UnitSquare → ℝ,
      (∀ q ∈ P.squares, 0 ≤ b q ∧ b q ≤ 1) ∧
      (∀ q ∈ P.squares, a ≤ sinTilt q.angle → b q = 0) ∧
      (∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ a / 16),
        (1 - b q) * (unsignedTilt q.angle) ^ 2 ≤ C_flux * D) ∧
      (∑ q ∈ P.squares, b q * (-(∫ x in q.openRegion, H12_kernel δ x)) ≤ C_flux * D) := by
  intro D
  classical
  have hL : 0 < (k : ℝ) - δ := by
    have hkR : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
    linarith only [hkR, hδ1]
  rcases levelSetMask_bundle hL ha0 ha1 P with
    ⟨G, g0, d1, d2, _d3, hCont, hRange, hDeriv, hI1, hI2, hI3, _hI4⟩
  let b : UnitSquare → ℝ := fun q => ∫ x in q.openRegion, g0 x
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hb_range : ∀ q ∈ P.squares, 0 ≤ b q ∧ b q ≤ 1 := fun q _ => by
    dsimp only [b]
    refine ⟨setIntegral_nonneg q.openRegion_measurableSet fun x _ => (hRange.2.1 x).1, ?_⟩
    calc ∫ x in q.openRegion, g0 x
        ≤ ∫ _x in q.openRegion, (1 : ℝ) :=
          setIntegral_mono_on ((hCont.2.1.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
            (integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top)) q.openRegion_measurableSet fun x _ => (hRange.2.1 x).2
      _ = 1 := by rw [setIntegral_const, Measure.real, q.volume_openRegion, ENNReal.toReal_one, smul_eq_mul, mul_one]
  have hb_zero : ∀ q ∈ P.squares, a ≤ sinTilt q.angle → b q = 0 := fun q hq hqa => by
    dsimp only [b]; exact setIntegral_eq_zero_of_forall_eq_zero fun x hx => hI2.1 q hq hqa x hx
  have hθ_le_2sin : ∀ α : ℝ, unsignedTilt α ≤ 2 * sinTilt α := fun α => by
    have hb := unsignedTilt_bounds α
    have hpi : Real.pi / 2 ≤ 2 := by linarith only [Real.pi_lt_four]
    exact hb.2.2.2.2.2.trans (mul_le_mul_of_nonneg_right hpi (sinTilt_bounds α).1)
  have hcollar_θ : ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ a / 16),
      (1 - b q) * (unsignedTilt q.angle) ^ 2 ≤ C_flux * D := by
    have h4 : ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ a / 16),
        (1 - b q) * (unsignedTilt q.angle) ^ 2 ≤
        4 * ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ a / 16),
          (1 - b q) * (sinTilt q.angle) ^ 2 := by
      rw [Finset.mul_sum]; refine Finset.sum_le_sum fun q hq => ?_
      have hsq : (unsignedTilt q.angle) ^ 2 ≤ 4 * (sinTilt q.angle) ^ 2 := by
        have h := pow_le_pow_left₀ (unsignedTilt_bounds _).1 (hθ_le_2sin q.angle) 2
        linarith only [h, show (2 * sinTilt q.angle) ^ 2 = 4 * (sinTilt q.angle) ^ 2 by ring]
      have h1b : 0 ≤ 1 - b q := by linarith only [(hb_range q (Finset.mem_filter.mp hq).1).2]
      calc (1 - b q) * (unsignedTilt q.angle) ^ 2 ≤ (1 - b q) * (4 * (sinTilt q.angle) ^ 2) :=
            mul_le_mul_of_nonneg_left hsq h1b
        _ = 4 * ((1 - b q) * (sinTilt q.angle) ^ 2) := by ring
    calc _ ≤ 4 * (C_mask_weighted * D) := h4.trans (mul_le_mul_of_nonneg_left hI2.2 (by norm_num))
      _ ≤ C_flux * D := by unfold C_flux; nlinarith only [C_mask_pos, C_mask_weighted_pos, hD_nn]
  let L : ℝ := (k : ℝ) - δ
  have hH12_c : Continuous (H12_kernel δ) :=
    (Real.continuous_cos.comp (continuous_const.mul ((continuous_apply 0).add continuous_const))).mul
      (Real.continuous_cos.comp (continuous_const.mul ((continuous_apply 1).add continuous_const)))
  have hH12_bd : ∀ x, |H12_kernel δ x| ≤ 1 := fun x => by
    unfold H12_kernel; rw [abs_mul]
    exact (mul_le_mul (Real.abs_cos_le_one _) (Real.abs_cos_le_one _) (abs_nonneg _) zero_le_one).trans (by norm_num)
  have hbox_eq : box0L L = Set.pi Set.univ fun _ : Fin 2 => Set.Icc (0 : ℝ) L := by
    ext x; simp only [box0L, Set.mem_ofPred_eq, Set.mem_pi, Set.mem_univ, Set.mem_Icc, forall_true_left]
    constructor
    · rintro ⟨a0, b0, a1, b1⟩ i; fin_cases i; exact ⟨a0, b0⟩; exact ⟨a1, b1⟩
    · intro h; exact ⟨(h 0).1, (h 0).2, (h 1).1, (h 1).2⟩
  have hGH_int : IntegrableOn (fun x => G x * H12_kernel δ x) (box0L L) volume := by
    rw [hbox_eq]
    exact (hCont.1.mul hH12_c).continuousOn.integrableOn_compact (isCompact_univ_pi fun _ => isCompact_Icc)
  have hUnion_sub : (⋃ q ∈ P.squares, q.openRegion) ⊆ box0L L := by
    rintro x hx; rcases Set.mem_iUnion₂.mp hx with ⟨q, hq, hx⟩; exact P.inBox q hq x hx
  have hUnion_meas : MeasurableSet (⋃ q ∈ P.squares, q.openRegion) :=
    MeasurableSet.biUnion P.squares.countable_toSet fun q _ => q.openRegion_measurableSet
  have hbox_split : ∫ x in box0L L, G x * H12_kernel δ x =
      (∫ x in P.void, G x * H12_kernel δ x) +
      ∑ q ∈ P.squares, ∫ x in q.openRegion, G x * H12_kernel δ x := by
    rw [show P.void = box0L L \ ⋃ q ∈ P.squares, q.openRegion from rfl,
      ← integral_biUnion_finset P.squares (fun q _ => q.openRegion_measurableSet)
        P.pairwiseDisjoint (fun q hq => hGH_int.mono_set (fun x hx => P.inBox q hq x hx))]
    have hun : (box0L L \ ⋃ q ∈ P.squares, q.openRegion) ∪ (⋃ q ∈ P.squares, q.openRegion) = box0L L :=
      Set.sdiff_union_of_subset hUnion_sub
    rw [← setIntegral_union Set.disjoint_sdiff_left hUnion_meas
      (hGH_int.mono_set Set.sdiff_subset) (hGH_int.mono_set hUnion_sub), hun]
  have hPiece1 : -(∫ x in box0L L, G x * H12_kernel δ x) ≤ (3 / (4 * Real.pi ^ 2)) * ∫ x, |d2 0 1 x| := by
    have hibp := ibp_H12_box_lower (k := k) (δ := δ) (R := L + 3 + 1 / a) hL (by dsimp only [L]; linarith only [one_div_pos.mpr ha0])
      hCont.1 (hCont.2.2.1 0) (hCont.2.2.1 1) (hCont.2.2.2.1 0 1) hRange.1 hRange.2.2.1
      (hDeriv.1 0) (hDeriv.1 1) (hDeriv.2.1 0 1) (fun x => by rw [hRange.2.2.2 0 1 x]; exact hDeriv.2.1 1 0 x)
    linarith only [hibp]
  have hPiece2 : ∫ x in P.void, G x * H12_kernel δ x ≤ D := by
    have hV_vol := (P.volume_void_eq_wastedArea hL.le).2
    have hV_fin : volume P.void ≠ ⊤ := by rw [hV_vol]; exact ENNReal.ofReal_ne_top
    calc ∫ x in P.void, G x * H12_kernel δ x
        ≤ ∫ _x in P.void, (1 : ℝ) :=
          setIntegral_mono_on (hGH_int.mono_set Set.sdiff_subset)
            (integrableOn_const hV_fin) P.void_measurableSet fun x _ => by
            have h1 := le_abs_self (G x * H12_kernel δ x)
            rw [abs_mul, abs_of_nonneg (hRange.1 x).1] at h1
            exact h1.trans ((mul_le_mul (hRange.1 x).2 (hH12_bd x) (abs_nonneg _) zero_le_one).trans (by norm_num))
      _ = D := by rw [setIntegral_const, Measure.real, hV_vol, ENNReal.toReal_ofReal hD_nn, smul_eq_mul, mul_one]
  have hPiece3 : ∀ q ∈ P.squares,
      ∫ x in q.openRegion, (G x - b q) * H12_kernel δ x ≤
        (24 * (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x|) +
        ((7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 0 x|) +
        ((7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 1 x|) +
        (10 * ∫ z in q.openRegion, (|d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|)) := fun q _ => by
    let G_avg := ∫ y in q.openRegion, G y
    let d0_avg := ∫ y in q.openRegion, d1 0 y
    let d1_avg := ∫ y in q.openRegion, d1 1 y
    let A_Q : (Fin 2 → ℝ) → ℝ := fun x => G_avg + d0_avg * (x 0 - q.center 0) + d1_avg * (x 1 - q.center 1)
    have hi_c : ∀ f : (Fin 2 → ℝ) → ℝ, Continuous f → IntegrableOn f q.openRegion volume := fun f hfc =>
      (hfc.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
    have hsplit : ∀ x, (G x - b q) * H12_kernel δ x =
        (G_avg - b q) * H12_kernel δ x + d0_avg * ((x 0 - q.center 0) * H12_kernel δ x) +
        d1_avg * ((x 1 - q.center 1) * H12_kernel δ x) + (G x - A_Q x) * H12_kernel δ x := fun x => by
      dsimp only [A_Q]; ring
    simp_rw [hsplit]
    have hA_c : Continuous A_Q :=
      (continuous_const.add (continuous_const.mul ((continuous_apply 0).sub continuous_const))).add
        (continuous_const.mul ((continuous_apply 1).sub continuous_const))
    have ht1 : IntegrableOn (fun x => (G_avg - b q) * H12_kernel δ x) q.openRegion volume := hi_c _ (continuous_const.mul hH12_c)
    have ht2 : IntegrableOn (fun x => d0_avg * ((x 0 - q.center 0) * H12_kernel δ x)) q.openRegion volume :=
      hi_c _ (continuous_const.mul (((continuous_apply 0).sub continuous_const).mul hH12_c))
    have ht3 : IntegrableOn (fun x => d1_avg * ((x 1 - q.center 1) * H12_kernel δ x)) q.openRegion volume :=
      hi_c _ (continuous_const.mul (((continuous_apply 1).sub continuous_const).mul hH12_c))
    have ht4 : IntegrableOn (fun x => (G x - A_Q x) * H12_kernel δ x) q.openRegion volume :=
      hi_c _ ((hCont.1.sub hA_c).mul hH12_c)
    have ht12 : IntegrableOn (fun x => (G_avg - b q) * H12_kernel δ x + d0_avg * ((x 0 - q.center 0) * H12_kernel δ x)) q.openRegion volume := ht1.add ht2
    have ht123 : IntegrableOn (fun x => (G_avg - b q) * H12_kernel δ x + d0_avg * ((x 0 - q.center 0) * H12_kernel δ x) + d1_avg * ((x 1 - q.center 1) * H12_kernel δ x)) q.openRegion volume := ht12.add ht3
    rw [integral_add ht123 ht4, integral_add ht12 ht3, integral_add ht1 ht2,
      integral_const_mul, integral_const_mul, integral_const_mul]
    have hs1 : (G_avg - b q) * ∫ x in q.openRegion, H12_kernel δ x ≤
        24 * (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x| := by
      have hdiff : |G_avg - b q| ≤ ∫ x in q.openRegion, |G x - g0 x| := by
        dsimp only [G_avg, b]
        rw [← integral_sub (hi_c G hCont.1) (hi_c g0 hCont.2.1)]
        exact abs_integral_le_integral_abs
      have hH_le : |∫ x in q.openRegion, H12_kernel δ x| ≤ 24 * (sinTilt q.angle) ^ 2 := by
        have h1 := H12_square_abs_le δ q
        have hsq : (unsignedTilt q.angle) ^ 2 ≤ 4 * (sinTilt q.angle) ^ 2 := by
          have := pow_le_pow_left₀ (unsignedTilt_bounds _).1 (hθ_le_2sin q.angle) 2
          linarith only [this, show (2 * sinTilt q.angle) ^ 2 = 4 * (sinTilt q.angle) ^ 2 by ring]
        linarith only [h1, hsq]
      calc (G_avg - b q) * ∫ x in q.openRegion, H12_kernel δ x
          ≤ |(G_avg - b q) * ∫ x in q.openRegion, H12_kernel δ x| := le_abs_self _
        _ = |G_avg - b q| * |∫ x in q.openRegion, H12_kernel δ x| := abs_mul _ _
        _ ≤ (∫ x in q.openRegion, |G x - g0 x|) * (24 * (sinTilt q.angle) ^ 2) :=
            mul_le_mul hdiff hH_le (abs_nonneg _) (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => abs_nonneg _)
        _ = 24 * (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x| := by ring
    have hs2 : d0_avg * ∫ x in q.openRegion, (x 0 - q.center 0) * H12_kernel δ x ≤
        (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 0 x| := by
      calc _ ≤ |d0_avg * ∫ x in q.openRegion, (x 0 - q.center 0) * H12_kernel δ x| := le_abs_self _
        _ = |d0_avg| * |∫ x in q.openRegion, (x 0 - q.center 0) * H12_kernel δ x| := abs_mul _ _
        _ ≤ (∫ x in q.openRegion, |d1 0 x|) * ((7 / 4 : ℝ) * sinTilt q.angle) :=
            mul_le_mul abs_integral_le_integral_abs (H12_square_lin_moment_le δ q 0) (abs_nonneg _)
              (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => abs_nonneg _)
        _ = (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 0 x| := by ring
    have hs3 : d1_avg * ∫ x in q.openRegion, (x 1 - q.center 1) * H12_kernel δ x ≤
        (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 1 x| := by
      calc _ ≤ |d1_avg * ∫ x in q.openRegion, (x 1 - q.center 1) * H12_kernel δ x| := le_abs_self _
        _ = |d1_avg| * |∫ x in q.openRegion, (x 1 - q.center 1) * H12_kernel δ x| := abs_mul _ _
        _ ≤ (∫ x in q.openRegion, |d1 1 x|) * ((7 / 4 : ℝ) * sinTilt q.angle) :=
            mul_le_mul abs_integral_le_integral_abs (H12_square_lin_moment_le δ q 1) (abs_nonneg _)
              (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => abs_nonneg _)
        _ = (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 1 x| := by ring
    have hs4 : ∫ x in q.openRegion, (G x - A_Q x) * H12_kernel δ x ≤
        10 * ∫ z in q.openRegion, (|d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|) := by
      have hpoinc := poincare2D_L1_openRegion q hCont.1 (hCont.2.2.1 0) (hCont.2.2.1 1)
        (hCont.2.2.2.1 0 0) (hCont.2.2.2.1 0 1) (hCont.2.2.2.1 1 0) (hCont.2.2.2.1 1 1)
        (hDeriv.1 0) (hDeriv.1 1) (hDeriv.2.1 0 0) (hDeriv.2.1 0 1) (hDeriv.2.1 1 0) (hDeriv.2.1 1 1)
      calc ∫ x in q.openRegion, (G x - A_Q x) * H12_kernel δ x
          ≤ ∫ x in q.openRegion, |G x - A_Q x| :=
            setIntegral_mono_on (hi_c _ ((hCont.1.sub hA_c).mul hH12_c)) (hi_c _ (hCont.1.sub hA_c).abs)
              q.openRegion_measurableSet fun x _ => by
              have h1 := le_abs_self ((G x - A_Q x) * H12_kernel δ x)
              rw [abs_mul] at h1
              exact h1.trans ((mul_le_mul_of_nonneg_left (hH12_bd x) (abs_nonneg _)).trans_eq (mul_one _))
        _ ≤ 10 * ∫ z in q.openRegion, (|d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|) := hpoinc
    linarith only [hs1, hs2, hs3, hs4]
  have hident_flux : ∑ q ∈ P.squares, b q * (-(∫ x in q.openRegion, H12_kernel δ x)) =
      -(∫ x in box0L L, G x * H12_kernel δ x) +
      (∫ x in P.void, G x * H12_kernel δ x) +
      ∑ q ∈ P.squares, ∫ x in q.openRegion, (G x - b q) * H12_kernel δ x := by
    rw [hbox_split]
    have hq_eq : ∀ q ∈ P.squares,
        ∫ x in q.openRegion, (G x - b q) * H12_kernel δ x =
        (∫ x in q.openRegion, G x * H12_kernel δ x) - b q * ∫ x in q.openRegion, H12_kernel δ x := fun q _ => by
      simp_rw [sub_mul]
      have h1 : IntegrableOn (fun x => G x * H12_kernel δ x) q.openRegion volume :=
        ((hCont.1.mul hH12_c).continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
      have h2 : IntegrableOn (fun x => b q * H12_kernel δ x) q.openRegion volume :=
        ((continuous_const.mul hH12_c).continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
      rw [integral_sub h1 h2, integral_const_mul]
    rw [Finset.sum_congr rfl hq_eq, Finset.sum_sub_distrib]
    simp_rw [mul_neg, Finset.sum_neg_distrib]; ring
  have hsum_d2 : ∑ q ∈ P.squares, ∫ z in q.openRegion, (|d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|) ≤
      4 * C_mask * D := by
    have hi00 : Integrable (fun z => |d2 0 0 z|) volume := (hI1.2.2.1 0 0).1.abs
    have hi01 : Integrable (fun z => |d2 0 1 z|) volume := (hI1.2.2.1 0 1).1.abs
    have hi10 : Integrable (fun z => |d2 1 0 z|) volume := (hI1.2.2.1 1 0).1.abs
    have hi11 : Integrable (fun z => |d2 1 1 z|) volume := (hI1.2.2.1 1 1).1.abs
    have hi001 : Integrable (fun z => |d2 0 0 z| + |d2 0 1 z|) volume := hi00.add hi01
    have hi0010 : Integrable (fun z => |d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z|) volume := hi001.add hi10
    have hH_int : Integrable (fun z => |d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|) volume := hi0010.add hi11
    rw [← integral_biUnion_finset P.squares (fun q _ => q.openRegion_measurableSet)
      P.pairwiseDisjoint (fun _ _ => hH_int.integrableOn)]
    calc ∫ z in ⋃ q ∈ P.squares, q.openRegion, (|d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|)
        ≤ ∫ z, (|d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|) :=
          setIntegral_le_integral hH_int (Eventually.of_forall fun _ => by positivity)
      _ = (∫ z, |d2 0 0 z|) + (∫ z, |d2 0 1 z|) + (∫ z, |d2 1 0 z|) + (∫ z, |d2 1 1 z|) := by
          rw [integral_add hi0010 hi11, integral_add hi001 hi10, integral_add hi00 hi01]
      _ ≤ 4 * C_mask * D := by linarith only [(hI1.2.2.1 0 0).2, (hI1.2.2.1 0 1).2, (hI1.2.2.1 1 0).2, (hI1.2.2.1 1 1).2]
  have hPiece3_sum : ∑ q ∈ P.squares, ∫ x in q.openRegion, (G x - b q) * H12_kernel δ x ≤
      (24 + 7 / 2 : ℝ) * C_mask_weighted * D + 40 * C_mask * D := by
    have h1 := Finset.sum_le_sum hPiece3
    simp only [Finset.sum_add_distrib, ← Finset.mul_sum] at h1
    have hA : ∑ q ∈ P.squares, 24 * (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x| ≤
        24 * C_mask_weighted * D := by
      have heq : (∑ q ∈ P.squares, 24 * (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x|) =
          24 * ∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x| := by
        rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun _ _ => by ring
      rw [heq]; linarith only [hI3.1]
    have hB0 : ∑ q ∈ P.squares, (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 0 x| ≤
        (7 / 4 : ℝ) * C_mask_weighted * D := by
      have heq : (∑ q ∈ P.squares, (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 0 x|) =
          (7 / 4 : ℝ) * ∑ q ∈ P.squares, sinTilt q.angle * ∫ x in q.openRegion, |d1 0 x| := by
        rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun _ _ => by ring
      rw [heq]; linarith only [hI3.2 0]
    have hB1 : ∑ q ∈ P.squares, (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 1 x| ≤
        (7 / 4 : ℝ) * C_mask_weighted * D := by
      have heq : (∑ q ∈ P.squares, (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 1 x|) =
          (7 / 4 : ℝ) * ∑ q ∈ P.squares, sinTilt q.angle * ∫ x in q.openRegion, |d1 1 x| := by
        rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun _ _ => by ring
      rw [heq]; linarith only [hI3.2 1]
    linarith only [h1, hA, hB0, hB1, hsum_d2]
  have hpi_bd : 3 / (4 * Real.pi ^ 2) ≤ 1 := by
    rw [div_le_one (by positivity)]; nlinarith only [Real.pi_gt_three]
  have hP1_le : -(∫ x in box0L L, G x * H12_kernel δ x) ≤ C_mask * D := by
    have hnn : 0 ≤ ∫ x, |d2 0 1 x| := integral_nonneg fun _ => abs_nonneg _
    exact hPiece1.trans ((mul_le_mul_of_nonneg_right hpi_bd hnn).trans (by rw [one_mul]; exact (hI1.2.2.1 0 1).2))
  refine ⟨b, hb_range, hb_zero, hcollar_θ, ?_⟩
  rw [hident_flux]
  have hfinal : C_mask * D + D + ((24 + 7 / 2 : ℝ) * C_mask_weighted * D + 40 * C_mask * D) ≤ C_flux * D := by
    have hcoef : 1 + 41 * C_mask + (24 + 7 / 2 : ℝ) * C_mask_weighted ≤ C_flux := by
      unfold C_flux; linarith only [C_mask_weighted_pos]
    nlinarith only [hcoef, hD_nn]
  linarith only [hP1_le, hPiece2, hPiece3_sum, hfinal]

end SquarePacking
