module

public import SquarePacking.Lower.RigidityHelpers

/-!
# Characteristic-Flow Diagonal Rigidity and Phase-Defect Bounds (`SquarePacking.CharacteristicFlow`)

Establishes the characteristic-flow rigidity estimate and its phase-defect corollaries
for unrestricted packings of unit squares in `[0, k - δ]^2`:
1. `diagonal_rigidity`: for `k ≥ 2`, `δ ∈ (0, 1/2]`, and `δ^2 / (k - δ)^2 ≤ Λ ≤ 1/10000`,
   the small-tilt squared energy satisfies
   `∑_{sinTilt q.angle ≤ Λ} (unsignedTilt q.angle)^2 ≤ C_rig1 * D + C_rig2 * √Λ * D^2`;
2. `phase_defect_area_bound`: optimizing `Λ` against `D = wastedArea P` yields the uniform
   slice measure bound `volume (Z_horiz P x ε), volume (Z_vert P y ε) ≤ (C_def / ε) * D^(5/3)`;
3. `A_003_card_bound`: the count of tiles whose center lies more than `3/100` from the
   half-integer lattice `(ℤ + 1/2)^2` is bounded by `C_A * L * D^(5/3)`.
-/

@[expose] public section

set_option maxHeartbeats 1600000

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

private theorem ofReal_integral_le_lintegral_ofReal' {α : Type*} [MeasurableSpace α] {μ : Measure α}
    {f : α → ℝ} (hf : ∀ x, 0 ≤ f x) :
    ENNReal.ofReal (∫ x, f x ∂μ) ≤ ∫⁻ x, ENNReal.ofReal (f x) ∂μ := by
  by_cases hi : Integrable f μ
  · exact (ofReal_integral_eq_lintegral_ofReal hi (Eventually.of_forall hf)).le
  · rw [integral_undef hi, ENNReal.ofReal_zero]; exact bot_le

private theorem lintegral_finset_sum_meas {α ι : Type*} [MeasurableSpace α] {μ : Measure α}
    (s : Finset ι) {f : ι → α → ℝ≥0∞} (hf : ∀ i ∈ s, Measurable (f i)) :
    ∫⁻ a, ∑ i ∈ s, f i a ∂μ = ∑ i ∈ s, ∫⁻ a, f i a ∂μ := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | insert i s hi ih =>
    simp_rw [Finset.sum_insert hi]
    rw [lintegral_add_left (hf i (Finset.mem_insert_self i s)),
      ih fun j hj => hf j (Finset.mem_insert_of_mem hj)]

/-! ## Section 1: Explicit Universal Constants and Off-Lattice Tile Set -/

/-- Explicit linear-in-waste constant in `diagonal_rigidity`. -/
def C_rig1 : ℝ :=
  4 + 4 / c_floor + 130000 * C_mask + 900 * C_mask_weighted + 80 * C_mode

/-- Explicit quadratic-in-waste constant in `diagonal_rigidity`. -/
def C_rig2 : ℝ :=
  2300000 * (C_con ^ 2 + C_con) * C_mask + 800 * C_mode + 5000 * C_pred +
    1800000 * C_sob + 3000000 * C_con ^ 2

/-- Explicit constant in `phase_defect_area_bound`. -/
def C_def : ℝ :=
  max (100 / c_floor ^ 3)
    (C_sec * (20000 / c_floor + C_rig1 / c_floor + C_rig2 / 100))

/-- Explicit constant in `A_003_card_bound`. -/
def C_A : ℝ := 10000 * C_sob + 160 * C_def

theorem C_rig1_pos : 0 < C_rig1 := by
  unfold C_rig1
  have := c_floor_pos; have := C_mask_pos; have := C_mask_weighted_pos; have := C_mode_pos
  positivity

theorem C_rig2_pos : 0 < C_rig2 := by
  unfold C_rig2
  have := C_con_pos; have := C_mask_pos; have := C_mode_pos; have := C_pred_pos; have := C_sob_pos
  positivity

theorem C_def_pos : 0 < C_def := by
  unfold C_def
  have := c_floor_pos; have := C_sec_pos; have := C_rig1_pos; have := C_rig2_pos
  exact lt_max_of_lt_left (by positivity)

theorem C_A_pos : 0 < C_A := by
  unfold C_A; have := C_sob_pos; have := C_def_pos; positivity

/-- Predicate asserting that `t` lies within `3/100` of a half-integer `m + 1/2`. -/
def nearHalfInt (t : ℝ) : Prop :=
  ∃ m : ℤ, |t - ((m : ℝ) + 1 / 2)| ≤ 3 / 100

/-- Tiles in `P` whose center does not lie within `3/100` of `(ℤ + 1/2)^2` in both coordinates. -/
def A_003 {L : ℝ} (P : Packing L) : Finset UnitSquare :=
  letI := Classical.decPred (fun q : UnitSquare => ¬ (nearHalfInt (q.center 0) ∧ nearHalfInt (q.center 1)))
  P.squares.filter fun q => ¬ (nearHalfInt (q.center 0) ∧ nearHalfInt (q.center 1))

theorem mem_A_003 {L : ℝ} {P : Packing L} {q : UnitSquare} :
    q ∈ A_003 P ↔ q ∈ P.squares ∧ ¬ (nearHalfInt (q.center 0) ∧ nearHalfInt (q.center 1)) := by
  let _ := Classical.decPred (fun q : UnitSquare => ¬ (nearHalfInt (q.center 0) ∧ nearHalfInt (q.center 1)))
  unfold A_003; exact Finset.mem_filter

theorem A_003_subset {L : ℝ} (P : Packing L) : A_003 P ⊆ P.squares := by
  let _ := Classical.decPred (fun q : UnitSquare => ¬ (nearHalfInt (q.center 0) ∧ nearHalfInt (q.center 1)))
  unfold A_003; exact Finset.filter_subset _ _

/-! ## Section 2: Geometric and Analytic Helpers for Diagonal Rigidity -/

/-- The axis-aligned box `squareBox q.center (1/5)` is contained in `q.innerBox`. -/
private theorem squareBox_oneFifth_subset_innerBox (q : UnitSquare) :
    squareBox q.center (1 / 5) ⊆ q.innerBox := by
  intro y hy
  simp only [UnitSquare.innerBox, Set.mem_preimage, Set.mem_univ_pi, Set.mem_Icc]
  intro i
  rw [rigidEquiv_symm_apply]
  have hc := Real.abs_cos_le_one q.angle
  have hs := Real.abs_sin_le_one q.angle
  fin_cases i
  · have habs : |Real.cos q.angle * (y 0 - q.center 0) + Real.sin q.angle * (y 1 - q.center 1)| ≤ 2 / 5 := by
      have htri := abs_add_le (Real.cos q.angle * (y 0 - q.center 0)) (Real.sin q.angle * (y 1 - q.center 1))
      rw [abs_mul, abs_mul] at htri
      have h1 := mul_le_mul hc hy.1 (abs_nonneg _) zero_le_one
      have h2 := mul_le_mul hs hy.2 (abs_nonneg _) zero_le_one
      linarith only [htri, h1, h2]
    exact abs_le.mp habs
  · have habs : |-Real.sin q.angle * (y 0 - q.center 0) + Real.cos q.angle * (y 1 - q.center 1)| ≤ 2 / 5 := by
      have htri := abs_add_le (-Real.sin q.angle * (y 0 - q.center 0)) (Real.cos q.angle * (y 1 - q.center 1))
      rw [abs_mul, abs_neg, abs_mul] at htri
      have h1 := mul_le_mul hs hy.1 (abs_nonneg _) zero_le_one
      have h2 := mul_le_mul hc hy.2 (abs_nonneg _) zero_le_one
      linarith only [htri, h1, h2]
    exact abs_le.mp habs

private theorem squareBox_eq_univ_pi (c : Fin 2 → ℝ) (r : ℝ) :
    squareBox c r = Set.pi Set.univ fun i : Fin 2 => Set.Icc (c i - r) (c i + r) := by
  ext y; simp only [squareBox, Set.mem_ofPred_eq, Set.mem_univ_pi, Set.mem_Icc]
  constructor
  · rintro ⟨h0, h1⟩ i
    fin_cases i
    · rcases abs_le.mp h0 with ⟨a, b⟩; simp only [Fin.zero_eta, Fin.isValue]; exact ⟨by linarith, by linarith⟩
    · rcases abs_le.mp h1 with ⟨a, b⟩; simp only [Fin.mk_one, Fin.isValue]; exact ⟨by linarith, by linarith⟩
  · intro h
    exact ⟨abs_le.mpr ⟨by linarith [(h 0).1], by linarith [(h 0).2]⟩,
      abs_le.mpr ⟨by linarith [(h 1).1], by linarith [(h 1).2]⟩⟩

private theorem squareBox_isCompact (c : Fin 2 → ℝ) (r : ℝ) : IsCompact (squareBox c r) :=
  squareBox_eq_univ_pi c r ▸ isCompact_univ_pi fun _ => isCompact_Icc

private theorem squareBox_volume (c : Fin 2 → ℝ) {r : ℝ} (hr : 0 ≤ r) :
    volume (squareBox c r) = ENNReal.ofReal (4 * r ^ 2) := by
  rw [squareBox_eq_univ_pi, MeasureTheory.volume_pi_pi, Fin.prod_univ_two, Real.volume_Icc, Real.volume_Icc,
    ← ENNReal.ofReal_mul (by linarith)]
  congr 1; ring

/-- If `f` is constant outside `symBox R` and has axial derivative `df`, then `df = 0` outside
`symBox (R + 1)`. -/
private theorem deriv_zero_outside_symBox {f df : (Fin 2 → ℝ) → ℝ} {C R : ℝ} {a : Fin 2}
    (hconst : ∀ x, x ∉ symBox R → f x = C)
    (hderiv : ∀ x, HasDerivAt (fun s : ℝ => f (x + s • stdBasis2 a)) (df x) 0) :
    ∀ x, x ∉ symBox (R + 1) → df x = 0 := fun x hx => by
  have hev : (fun s : ℝ => f (x + s • stdBasis2 a)) =ᶠ[𝓝 0] (fun _ : ℝ => C) := by
    filter_upwards [Metric.ball_mem_nhds (0 : ℝ) zero_lt_one] with s hs
    have hs1 : |s| < 1 := by simpa [Metric.mem_ball, Real.dist_eq] using hs
    apply hconst; intro hm; apply hx
    simp only [symBox, Set.mem_ofPred_eq] at hm ⊢
    fin_cases a
    · have h0 : |x 0 + s| ≤ R := by simpa [stdBasis2] using hm.1
      have h1 : |x 1| ≤ R := by simpa [stdBasis2] using hm.2
      have hx0 : |x 0| ≤ R + 1 := by
        have htri := abs_add_le (x 0 + s) (-s); rw [add_neg_cancel_right, abs_neg] at htri; linarith only [htri, h0, hs1]
      exact ⟨hx0, by linarith only [h1]⟩
    · have h0 : |x 0| ≤ R := by simpa [stdBasis2] using hm.1
      have h1 : |x 1 + s| ≤ R := by simpa [stdBasis2] using hm.2
      have hx1 : |x 1| ≤ R + 1 := by
        have htri := abs_add_le (x 1 + s) (-s); rw [add_neg_cancel_right, abs_neg] at htri; linarith only [htri, h1, hs1]
      exact ⟨by linarith only [h0], hx1⟩
  exact (hderiv x).unique ((hasDerivAt_const (0 : ℝ) C).congr_of_eventuallyEq hev)

/-- Pointwise diameter bound on a rotated unit square: any `x, y ∈ q.openRegion` satisfy
`|x 0 - y 0| ≤ 2` and `|x 1 - y 1| ≤ 2`. -/
private theorem openRegion_coord_diff_le_two (q : UnitSquare) {x y : Fin 2 → ℝ}
    (hx : x ∈ q.openRegion) (hy : y ∈ q.openRegion) :
    |x 0 - y 0| ≤ 2 ∧ |x 1 - y 1| ≤ 2 := by
  have h1 : ∀ z ∈ q.openRegion, |z 0 - q.center 0| ≤ 1 ∧ |z 1 - q.center 1| ≤ 1 := fun z hz => by
    have hb := q.openRegion_subset_ball hz; unfold normSq2 at hb; simp only [Pi.sub_apply] at hb
    exact ⟨by have hsq : |z 0 - q.center 0| ^ 2 ≤ 1 := by rw [sq_abs]; nlinarith only [hb, sq_nonneg (z 1 - q.center 1)]
              nlinarith only [hsq, abs_nonneg (z 0 - q.center 0)],
           by have hsq : |z 1 - q.center 1| ^ 2 ≤ 1 := by rw [sq_abs]; nlinarith only [hb, sq_nonneg (z 0 - q.center 0)]
              nlinarith only [hsq, abs_nonneg (z 1 - q.center 1)]⟩
  have hxb := h1 x hx; have hyb := h1 y hy
  exact ⟨by have h := abs_add_le (x 0 - q.center 0) (q.center 0 - y 0)
            rw [sub_add_sub_cancel, abs_sub_comm (q.center 0) (y 0)] at h; linarith only [h, hxb.1, hyb.1],
         by have h := abs_add_le (x 1 - q.center 1) (q.center 1 - y 1)
            rw [sub_add_sub_cancel, abs_sub_comm (q.center 1) (y 1)] at h; linarith only [h, hxb.2, hyb.2]⟩

/-- 1D FTC slice-supremum bound for a `C¹` function `f` vanishing outside `symBox R` with axial
derivative `df` along coordinate `a`: `|f (vec2 x y)| ≤ (1/2) * ∫ |df|` along that line,
and `∫_{box0L L} |f| ≤ (1/2) * L * ∫ |df|`. -/
private theorem slice_sup_and_box_L1 {L R : ℝ} (hL : 0 < L) (hR : 0 < R)
    {f df : (Fin 2 → ℝ) → ℝ} (a : Fin 2)
    (hfc : Continuous f) (hdfc : Continuous df)
    (hsupp : ∀ x, x ∉ symBox R → f x = 0)
    (hderiv : ∀ x, HasDerivAt (fun s : ℝ => f (x + s • stdBasis2 a)) (df x) 0)
    (hdf_int : Integrable df volume) :
    let supT : ℝ → ℝ := fun t => (1 / 2 : ℝ) * ∫ s : ℝ, |df (if a = 0 then vec2 s t else vec2 t s)|
    (∀ t, 0 ≤ supT t) ∧ Integrable supT volume ∧
    (∫ t, supT t = (1 / 2 : ℝ) * ∫ z, |df z|) ∧
    (∀ x y, |f (vec2 x y)| ≤ if a = 0 then supT y else supT x) ∧
    (∫ z in box0L L, |f z| ≤ (1 / 2 : ℝ) * L * ∫ z, |df z|) := by
  intro supT
  have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
    continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
  have hdf_prod : Integrable (fun q : ℝ × ℝ => |df (vec2 q.1 q.2)|) volume := by
    have h := fin2EquivProd_measurePreserving.symm.integrable_comp_of_integrable hdf_int.abs
    refine h.congr (Eventually.of_forall fun q => ?_)
    have heq : fin2EquivProd.symm q = vec2 q.1 q.2 := by ext i; fin_cases i <;> rfl
    rw [Function.comp_apply, heq]
  have hsup_nn : ∀ t, 0 ≤ supT t := fun t => mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _)
  have hsup_int_val : Integrable supT volume ∧ ∫ t, supT t = (1 / 2 : ℝ) * ∫ z, |df z| := by
    fin_cases a
    · simp only [supT, Fin.zero_eta, Fin.isValue, ↓reduceIte]
      have hi := (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hdf_prod).integral_prod_right
      refine ⟨hi.const_mul (1 / 2 : ℝ), ?_⟩
      rw [integral_const_mul, ← integral_prod_symm (f := fun q : ℝ × ℝ => |df (vec2 q.1 q.2)|)
        (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hdf_prod), ← Measure.volume_eq_prod,
        ← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |df (vec2 q.1 q.2)|)]
      congr 2; funext z; rw [vec2_fin2EquivProd]
    · simp only [supT, Fin.mk_one, Fin.isValue, one_ne_zero, ↓reduceIte]
      have hi := (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hdf_prod).integral_prod_left
      refine ⟨hi.const_mul (1 / 2 : ℝ), ?_⟩
      rw [integral_const_mul, ← integral_prod (f := fun q : ℝ × ℝ => |df (vec2 q.1 q.2)|)
        (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hdf_prod), ← Measure.volume_eq_prod,
        ← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |df (vec2 q.1 q.2)|)]
      congr 2; funext z; rw [vec2_fin2EquivProd]
  have hpt : ∀ x y, |f (vec2 x y)| ≤ if a = 0 then supT y else supT x := fun x y => by
    fin_cases a
    · simp only [supT, Fin.zero_eta, Fin.isValue, ↓reduceIte]
      exact ftc_1d_abs_le_half_L1 (f := fun s => f (vec2 s y)) (f' := fun s => df (vec2 s y)) (R := R + 1) (by linarith)
        (fun s => by
          have h0 : HasDerivAt (fun r : ℝ => f (vec2 s y + r • stdBasis2 0)) (df (vec2 s y)) (s - s) := by
            simpa only [sub_self, Fin.zero_eta, Fin.isValue] using hderiv (vec2 s y)
          have hg : HasDerivAt (fun r : ℝ => r - s) 1 s := by simpa using (hasDerivAt_id' s).sub_const s
          have hc := HasDerivAt.comp (h := fun r : ℝ => r - s) s h0 hg
          change HasDerivAt (fun r => f (vec2 s y + (r - s) • stdBasis2 0)) _ s at hc
          have hfn : (fun r => f (vec2 s y + (r - s) • stdBasis2 0)) = fun r => f (vec2 r y) := funext fun r => by
            congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rw [hfn] at hc; exact hc.congr_deriv (mul_one _))
        (hdfc.comp (hvec_c.comp (continuous_id.prodMk continuous_const)))
        (fun s hs => hsupp (vec2 s y) fun hm => by simp only [symBox, Set.mem_ofPred_eq, vec2_zero] at hm; linarith only [hs, hm.1]) x
    · simp only [supT, Fin.mk_one, Fin.isValue, one_ne_zero, ↓reduceIte]
      exact ftc_1d_abs_le_half_L1 (f := fun s => f (vec2 x s)) (f' := fun s => df (vec2 x s)) (R := R + 1) (by linarith)
        (fun s => by
          have h0 : HasDerivAt (fun r : ℝ => f (vec2 x s + r • stdBasis2 1)) (df (vec2 x s)) (s - s) := by
            simpa only [sub_self, Fin.mk_one, Fin.isValue] using hderiv (vec2 x s)
          have hg : HasDerivAt (fun r : ℝ => r - s) 1 s := by simpa using (hasDerivAt_id' s).sub_const s
          have hc := HasDerivAt.comp (h := fun r : ℝ => r - s) s h0 hg
          change HasDerivAt (fun r => f (vec2 x s + (r - s) • stdBasis2 1)) _ s at hc
          have hfn : (fun r => f (vec2 x s + (r - s) • stdBasis2 1)) = fun r => f (vec2 x r) := funext fun r => by
            congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rw [hfn] at hc; exact hc.congr_deriv (mul_one _))
        (hdfc.comp (hvec_c.comp (continuous_const.prodMk continuous_id)))
        (fun s hs => hsupp (vec2 x s) fun hm => by simp only [symBox, Set.mem_ofPred_eq, vec2_one] at hm; linarith only [hs, hm.2]) y
  have hbox : ∫ z in box0L L, |f z| ≤ (1 / 2 : ℝ) * L * ∫ z, |df z| := by
    have hpre := preimage_Icc_prod_eq_box0L L
    have h1 : ∫ z in box0L L, |f z| = ∫ q in Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L, |f (vec2 q.1 q.2)| := by
      rw [← hpre, ← fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
        (fun q : ℝ × ℝ => |f (vec2 q.1 q.2)|) (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L)]
      refine setIntegral_congr_fun (hpre ▸ box0L_measurableSet L) fun p _ => by rw [vec2_fin2EquivProd]
    have hi_box : Integrable (fun q : ℝ × ℝ => |f (vec2 q.1 q.2)|)
        ((volume.restrict (Set.Icc (0 : ℝ) L)).prod (volume.restrict (Set.Icc (0 : ℝ) L))) := by
      rw [Measure.prod_restrict]; exact (hfc.comp hvec_c).abs.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
    have hvolL : (volume (Set.Icc (0 : ℝ) L)).toReal = L := by rw [Real.volume_Icc, sub_zero, ENNReal.toReal_ofReal hL.le]
    rw [h1, Measure.volume_eq_prod, ← Measure.prod_restrict]
    fin_cases a
    · rw [integral_prod_symm _ hi_box]
      calc ∫ y in Set.Icc (0 : ℝ) L, ∫ x in Set.Icc (0 : ℝ) L, |f (vec2 x y)|
          ≤ ∫ y in Set.Icc (0 : ℝ) L, L * supT y := by
            refine setIntegral_mono_on hi_box.integral_prod_right (hsup_int_val.1.const_mul L).integrableOn measurableSet_Icc fun y _ => ?_
            have hi_x : IntegrableOn (fun x => |f (vec2 x y)|) (Set.Icc (0 : ℝ) L) volume :=
              (hfc.comp (hvec_c.comp (continuous_id.prodMk continuous_const))).abs.integrableOn_Icc
            calc ∫ x in Set.Icc (0 : ℝ) L, |f (vec2 x y)|
                ≤ ∫ _x in Set.Icc (0 : ℝ) L, supT y :=
                  setIntegral_mono_on hi_x (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
                    measurableSet_Icc fun x _ => by simpa using hpt x y
              _ = L * supT y := by rw [setIntegral_const, Measure.real, hvolL, smul_eq_mul]
        _ = L * ∫ y in Set.Icc (0 : ℝ) L, supT y := integral_const_mul _ _
        _ ≤ L * ∫ y : ℝ, supT y := mul_le_mul_of_nonneg_left (setIntegral_le_integral hsup_int_val.1 (Eventually.of_forall hsup_nn)) hL.le
        _ = (1 / 2 : ℝ) * L * ∫ z, |df z| := by rw [hsup_int_val.2]; ring
    · rw [integral_prod _ hi_box]
      calc ∫ x in Set.Icc (0 : ℝ) L, ∫ y in Set.Icc (0 : ℝ) L, |f (vec2 x y)|
          ≤ ∫ x in Set.Icc (0 : ℝ) L, L * supT x := by
            refine setIntegral_mono_on hi_box.integral_prod_left (hsup_int_val.1.const_mul L).integrableOn measurableSet_Icc fun x _ => ?_
            have hi_y : IntegrableOn (fun y => |f (vec2 x y)|) (Set.Icc (0 : ℝ) L) volume :=
              (hfc.comp (hvec_c.comp (continuous_const.prodMk continuous_id))).abs.integrableOn_Icc
            calc ∫ y in Set.Icc (0 : ℝ) L, |f (vec2 x y)|
                ≤ ∫ _y in Set.Icc (0 : ℝ) L, supT x :=
                  setIntegral_mono_on hi_y (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
                    measurableSet_Icc fun y _ => by simpa using hpt x y
              _ = L * supT x := by rw [setIntegral_const, Measure.real, hvolL, smul_eq_mul]
        _ = L * ∫ x in Set.Icc (0 : ℝ) L, supT x := integral_const_mul _ _
        _ ≤ L * ∫ x : ℝ, supT x := mul_le_mul_of_nonneg_left (setIntegral_le_integral hsup_int_val.1 (Eventually.of_forall hsup_nn)) hL.le
        _ = (1 / 2 : ℝ) * L * ∫ z, |df z| := by rw [hsup_int_val.2]; ring
  exact ⟨hsup_nn, hsup_int_val.1, hsup_int_val.2, hpt, hbox⟩

/-- Step A of `diagonal_rigidity`: upper bound on the box oscillatory integral via double
zero-endpoint integration by parts. -/
private theorem diag_rigidity_ibp_upper {k : ℕ} (hk : 2 ≤ k) {δ Λ : ℝ}
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (P : Packing ((k : ℝ) - δ))
    (hΛ_lo : δ ^ 2 / ((k : ℝ) - δ) ^ 2 ≤ Λ) (hΛ_hi : Λ ≤ 1 / 10000)
    {G : (Fin 2 → ℝ) → ℝ} {d1 : Fin 2 → (Fin 2 → ℝ) → ℝ} {d2 : Fin 2 → Fin 2 → (Fin 2 → ℝ) → ℝ}
    (hGc : Continuous G) (hd1c : ∀ i, Continuous (d1 i)) (hd2c : ∀ i j, Continuous (d2 i j))
    (hGr : ∀ x, 0 ≤ G x ∧ G x ≤ 1)
    (hGsupp : ∀ x, x ∉ symBox ((k : ℝ) - δ + 3 + 1 / (16 * Λ)) → G x = 1)
    (hGd1 : ∀ i x, HasDerivAt (fun s : ℝ => G (x + s • stdBasis2 i)) (d1 i x) 0)
    (hGd2 : ∀ i j x, HasDerivAt (fun s : ℝ => d1 i (x + s • stdBasis2 j)) (d2 i j x) 0)
    (hd1_inf : ∀ i x, |d1 i x| ≤ C_mask)
    (hd1_L1 : ∀ i, Integrable (d1 i) volume ∧ ∫ x, |d1 i x| ≤ (C_mask / (16 * Λ)) * wastedArea P)
    (hd2_L1 : ∀ i j, Integrable (d2 i j) volume ∧ ∫ x, |d2 i j x| ≤ C_mask * wastedArea P) :
    let L := (k : ℝ) - δ
    let D := wastedArea P
    let τ := Real.sqrt Λ
    ‖∫ x in box0L L, (G x : ℂ) * psiMode P τ x * Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)‖ ≤
      (5 * C_mask + 3 * C_mode + 1 / c_floor) * D +
      (1680 * (C_con ^ 2 + C_con) * C_mask + 3 * C_mode) * τ * D ^ 2 := by
  intro L D τ
  have hkR : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hL : 0 < L := by dsimp only [L]; linarith only [hkR, hδ1]
  have hD_floor : c_floor ≤ D := wastedArea_pos_floor hk hδ0 hδ1 P
  have hD_nn : 0 ≤ D := le_trans c_floor_pos.le hD_floor
  have hΛ0 : 0 < Λ := lt_of_lt_of_le (by positivity) hΛ_lo
  have hτ0 : 0 < τ := Real.sqrt_pos.mpr hΛ0
  have hτ_sq : τ ^ 2 = Λ := Real.sq_sqrt hΛ0.le
  have hτ_le100 : τ ≤ 1 / 100 := by
    calc τ = Real.sqrt Λ := rfl
      _ ≤ Real.sqrt ((1 / 100 : ℝ) ^ 2) := Real.sqrt_le_sqrt (by linarith only [hΛ_hi])
      _ = 1 / 100 := Real.sqrt_sq (by norm_num)
  have hτ1 : τ ≤ 1 / 32 := hτ_le100.trans (by norm_num)
  have hδL_le_τ : δ / L ≤ τ := by
    have hsq : (δ / L) ^ 2 ≤ τ ^ 2 := by rw [div_pow, hτ_sq]; exact hΛ_lo
    nlinarith only [hsq, div_nonneg hδ0.le hL.le, hτ0]
  have hΛ'0 : 0 < 8 * Λ := by positivity
  have hΛ'_le_τ : 8 * Λ ≤ τ := by nlinarith only [hτ_sq, hτ_le100, hτ0]
  have hsm := smoothed_mode_bounds hL hτ0 hτ1 hΛ'0 hΛ'_le_τ P
  have hreg := hsm.1
  have hibp := zero_endpoint_ibp_box_2D (k := k) (δ := δ) hk hδ0 hδ1 hGc (hd1c 0) (hd1c 1) (hd2c 0 1)
    hreg.1 (hreg.2.1 0) (hreg.2.1 1) (hreg.2.2.1 0 1)
    (fun x => abs_le.mpr ⟨by linarith only [(hGr x).1], (hGr x).2⟩) hreg.2.2.2.1
    (hGd1 0) (hGd1 1) (hGd2 0 1) (hreg.2.2.2.2.2.1 0) (hreg.2.2.2.2.2.1 1) (hreg.2.2.2.2.2.2 0 1)
  have hR_pos : 0 < L + 3 + 1 / (16 * Λ) + 1 := by positivity
  have hd1_supp : ∀ i x, x ∉ symBox (L + 3 + 1 / (16 * Λ) + 1) → d1 i x = 0 := fun i =>
    deriv_zero_outside_symBox hGsupp (hGd1 i)
  have hs0 := slice_sup_and_box_L1 hL hR_pos 1 (hd1c 0) (hd2c 0 1) (hd1_supp 0) (hGd2 0 1) (hd2_L1 0 1).1
  have hs1 := slice_sup_and_box_L1 hL hR_pos 0 (hd1c 1) (hd2c 1 0) (hd1_supp 1) (hGd2 1 0) (hd2_L1 1 0).1
  -- Pair `|d1 0|` with `‖psiMode_d1 1‖` and `|d1 1|` with `‖psiMode_d1 0‖`
  have hpair01 : ∫ x in box0L L, |d1 0 x| * ‖psiMode_d1 P τ 1 x‖ ≤
      7 * ((1 / 4 : ℝ) * C_mask * D + (120 * C_con ^ 2 + 10 * C_con) * C_mask * τ * D ^ 2) := by
    have hhi := (pair_psiMode_d1_lintegral hL hτ0 hτ1 P 1 (W := fun x => |d1 0 x|)
      (supT := fun t => (1 / 2 : ℝ) * ∫ s : ℝ, |d2 0 1 (vec2 t s)|)
      (B_inf := C_mask) (A_sup := (1 / 2 : ℝ) * C_mask * D)
      (hd1c 0).abs.measurable (fun _ => abs_nonneg _) (hd1_inf 0) C_mask_pos.le
      hs0.1 hs0.2.1 (by
        have h := hs0.2.2.1
        rw [show (∫ t, (1 / 2 : ℝ) * ∫ s, |d2 0 1 (vec2 t s)|) = (1 / 2 : ℝ) * ∫ z, |d2 0 1 z| from h]
        linarith only [(hd2_L1 0 1).2])
      (by have := C_mask_pos; positivity)
      (fun x y => by simpa using hs0.2.2.2.1 x y)).1 ((C_mask / (16 * Λ)) * D) (by have := C_mask_pos; positivity)
      (by rw [← ofReal_integral_eq_lintegral_ofReal (hd1_L1 0).1.abs (Eventually.of_forall fun _ => abs_nonneg _)]
          exact ENNReal.ofReal_le_ofReal (hd1_L1 0).2)
    have hbi : IntegrableOn (fun x => |d1 0 x| * ‖psiMode_d1 P τ 1 x‖) (box0L L) volume :=
      ((hd1c 0).abs.mul (hreg.2.1 1).norm).continuousOn.integrableOn_compact (box0L_isCompact L)
    have hlin : ENNReal.ofReal (∫ x in box0L L, |d1 0 x| * ‖psiMode_d1 P τ 1 x‖) ≤
        ENNReal.ofReal (7 * (4 * τ ^ 2 * ((C_mask / (16 * Λ)) * D) +
          120 * C_con ^ 2 * τ * D ^ 2 * C_mask + 20 * C_con * τ * D * ((1 / 2 : ℝ) * C_mask * D))) := by
      rw [ofReal_integral_eq_lintegral_ofReal hbi (Eventually.of_forall fun _ => mul_nonneg (abs_nonneg _) (norm_nonneg _))]
      exact (setLIntegral_le_lintegral _ _).trans hhi
    have hreal := (ENNReal.ofReal_le_ofReal_iff (by have := C_mask_pos; have := C_con_pos; positivity)).mp hlin
    have hcancel : 4 * τ ^ 2 * ((C_mask / (16 * Λ)) * D) = (1 / 4 : ℝ) * C_mask * D := by
      rw [hτ_sq]; field_simp [hΛ0.ne']; ring
    rw [hcancel] at hreal; linarith only [hreal]
  have hpair10 : ∫ x in box0L L, |d1 1 x| * ‖psiMode_d1 P τ 0 x‖ ≤
      7 * ((1 / 4 : ℝ) * C_mask * D + (120 * C_con ^ 2 + 10 * C_con) * C_mask * τ * D ^ 2) := by
    have hhi := (pair_psiMode_d1_lintegral hL hτ0 hτ1 P 0 (W := fun x => |d1 1 x|)
      (supT := fun t => (1 / 2 : ℝ) * ∫ s : ℝ, |d2 1 0 (vec2 s t)|)
      (B_inf := C_mask) (A_sup := (1 / 2 : ℝ) * C_mask * D)
      (hd1c 1).abs.measurable (fun _ => abs_nonneg _) (hd1_inf 1) C_mask_pos.le
      hs1.1 hs1.2.1 (by
        have h := hs1.2.2.1
        rw [show (∫ t, (1 / 2 : ℝ) * ∫ s, |d2 1 0 (vec2 s t)|) = (1 / 2 : ℝ) * ∫ z, |d2 1 0 z| from h]
        linarith only [(hd2_L1 1 0).2])
      (by have := C_mask_pos; positivity)
      (fun x y => by simpa using hs1.2.2.2.1 x y)).1 ((C_mask / (16 * Λ)) * D) (by have := C_mask_pos; positivity)
      (by rw [← ofReal_integral_eq_lintegral_ofReal (hd1_L1 1).1.abs (Eventually.of_forall fun _ => abs_nonneg _)]
          exact ENNReal.ofReal_le_ofReal (hd1_L1 1).2)
    have hbi : IntegrableOn (fun x => |d1 1 x| * ‖psiMode_d1 P τ 0 x‖) (box0L L) volume :=
      ((hd1c 1).abs.mul (hreg.2.1 0).norm).continuousOn.integrableOn_compact (box0L_isCompact L)
    have hlin : ENNReal.ofReal (∫ x in box0L L, |d1 1 x| * ‖psiMode_d1 P τ 0 x‖) ≤
        ENNReal.ofReal (7 * (4 * τ ^ 2 * ((C_mask / (16 * Λ)) * D) +
          120 * C_con ^ 2 * τ * D ^ 2 * C_mask + 20 * C_con * τ * D * ((1 / 2 : ℝ) * C_mask * D))) := by
      rw [ofReal_integral_eq_lintegral_ofReal hbi (Eventually.of_forall fun _ => mul_nonneg (abs_nonneg _) (norm_nonneg _))]
      exact (setLIntegral_le_lintegral _ _).trans hhi
    have hreal := (ENNReal.ofReal_le_ofReal_iff (by have := C_mask_pos; have := C_con_pos; positivity)).mp hlin
    have hcancel : 4 * τ ^ 2 * ((C_mask / (16 * Λ)) * D) = (1 / 4 : ℝ) * C_mask * D := by
      rw [hτ_sq]; field_simp [hΛ0.ne']; ring
    rw [hcancel] at hreal; linarith only [hreal]
  -- Remaining elementary bounds on each term of `hibp`
  have h1 : ∫ x in box0L L, |d2 0 1 x| ≤ C_mask * D :=
    (setIntegral_le_integral (hd2_L1 0 1).1.abs (Eventually.of_forall fun _ => abs_nonneg _)).trans (hd2_L1 0 1).2
  have h2 : ∫ x in box0L L, ‖psiMode_d2 P τ 0 1 x‖ ≤ C_mode * D + C_mode * τ * D ^ 2 := by
    have hle := (setIntegral_le_integral (s := box0L L) hsm.2.1.1 (Eventually.of_forall fun _ => norm_nonneg _)).trans hsm.2.1.2
    have hCD : 0 ≤ C_mode * D := mul_nonneg C_mode_pos.le hD_nn
    have hτle1 : C_mode * τ * D ≤ C_mode * D := by
      rw [show C_mode * τ * D = τ * (C_mode * D) by ring]; nlinarith only [hτ1, hCD]
    have heq : C_mode * (τ * D + τ * D ^ 2) = C_mode * τ * D + C_mode * τ * D ^ 2 := by ring
    dsimp only [D] at hle heq hτle1 ⊢
    linarith only [hle, heq, hτle1]
  have h3_0 : (δ / L) * ∫ x in box0L L, |d1 0 x| ≤ (1 / 4 : ℝ) * C_mask * D := by
    have hb := hs0.2.2.2.2.trans (mul_le_mul_of_nonneg_left (hd2_L1 0 1).2 (by positivity))
    have hmul := mul_le_mul_of_nonneg_left hb (by positivity : (0 : ℝ) ≤ δ / L)
    have hcalc : δ / L * (1 / 2 * L * (C_mask * D)) = (δ / 2) * (C_mask * D) := by field_simp [hL.ne']
    rw [hcalc] at hmul
    have hCD : 0 ≤ C_mask * D := mul_nonneg C_mask_pos.le hD_nn
    nlinarith only [hmul, hδ1, hCD]
  have h3_1 : (δ / L) * ∫ x in box0L L, |d1 1 x| ≤ (1 / 4 : ℝ) * C_mask * D := by
    have hb := hs1.2.2.2.2.trans (mul_le_mul_of_nonneg_left (hd2_L1 1 0).2 (by positivity))
    have hmul := mul_le_mul_of_nonneg_left hb (by positivity : (0 : ℝ) ≤ δ / L)
    have hcalc : δ / L * (1 / 2 * L * (C_mask * D)) = (δ / 2) * (C_mask * D) := by field_simp [hL.ne']
    rw [hcalc] at hmul
    have hCD : 0 ≤ C_mask * D := mul_nonneg C_mask_pos.le hD_nn
    nlinarith only [hmul, hδ1, hCD]
  have h4 : ∀ i : Fin 2, (δ / L) * ∫ x in box0L L, ‖psiMode_d1 P τ i x‖ ≤
      C_mode * D + C_mode * τ * D ^ 2 := fun i => by
    have hmul := mul_le_mul_of_nonneg_left (hsm.2.2.2.2.2 i).2 (by positivity : (0 : ℝ) ≤ δ / L)
    have hcalc : δ / L * (C_mode * (L * τ * D + D ^ 2)) =
        (δ * τ) * (C_mode * D) + (δ / L) * (C_mode * D ^ 2) := by field_simp [hL.ne']
    rw [hcalc] at hmul
    have hCD : 0 ≤ C_mode * D := mul_nonneg C_mode_pos.le hD_nn
    have hCD2 : 0 ≤ C_mode * D ^ 2 := mul_nonneg C_mode_pos.le (sq_nonneg D)
    have hδτ : δ * τ ≤ 1 := by nlinarith only [hδ0, hδ1, hτ0, hτ1]
    have ha : (δ * τ) * (C_mode * D) ≤ C_mode * D := by nlinarith only [hδτ, hCD]
    have hb : (δ / L) * (C_mode * D ^ 2) ≤ τ * (C_mode * D ^ 2) := by nlinarith only [hδL_le_τ, hCD2]
    linarith only [hmul, ha, hb]
  have h5 : δ ^ 2 ≤ (1 / c_floor) * D := by
    have h1' : δ ^ 2 ≤ 1 := by nlinarith only [hδ0, hδ1]
    have h2' : (1 : ℝ) ≤ (1 / c_floor) * D := by
      rw [one_div_mul_eq_div, one_le_div c_floor_pos]; exact hD_floor
    linarith only [h1', h2']
  have hA1 : ∫ x in box0L L, (|d2 0 1 x| + |d1 0 x| * ‖psiMode_d1 P τ 1 x‖ +
      |d1 1 x| * ‖psiMode_d1 P τ 0 x‖ + ‖psiMode_d2 P τ 0 1 x‖) =
      (∫ x in box0L L, |d2 0 1 x|) + (∫ x in box0L L, |d1 0 x| * ‖psiMode_d1 P τ 1 x‖) +
      (∫ x in box0L L, |d1 1 x| * ‖psiMode_d1 P τ 0 x‖) + (∫ x in box0L L, ‖psiMode_d2 P τ 0 1 x‖) := by
    have i1 : IntegrableOn (fun x => |d2 0 1 x|) (box0L L) volume :=
      (hd2c 0 1).abs.continuousOn.integrableOn_compact (box0L_isCompact L)
    have i2 : IntegrableOn (fun x => |d1 0 x| * ‖psiMode_d1 P τ 1 x‖) (box0L L) volume :=
      ((hd1c 0).abs.mul (hreg.2.1 1).norm).continuousOn.integrableOn_compact (box0L_isCompact L)
    have i3 : IntegrableOn (fun x => |d1 1 x| * ‖psiMode_d1 P τ 0 x‖) (box0L L) volume :=
      ((hd1c 1).abs.mul (hreg.2.1 0).norm).continuousOn.integrableOn_compact (box0L_isCompact L)
    have i4 : IntegrableOn (fun x => ‖psiMode_d2 P τ 0 1 x‖) (box0L L) volume :=
      (hreg.2.2.1 0 1).norm.continuousOn.integrableOn_compact (box0L_isCompact L)
    have i12 : IntegrableOn (fun x => |d2 0 1 x| + |d1 0 x| * ‖psiMode_d1 P τ 1 x‖) (box0L L) volume := i1.add i2
    have i123 : IntegrableOn (fun x => |d2 0 1 x| + |d1 0 x| * ‖psiMode_d1 P τ 1 x‖ +
        |d1 1 x| * ‖psiMode_d1 P τ 0 x‖) (box0L L) volume := i12.add i3
    rw [integral_add i123 i4, integral_add i12 i3, integral_add i1 i2]
  have hA2 : ∫ x in box0L L, (|d1 0 x| + ‖psiMode_d1 P τ 0 x‖ + |d1 1 x| + ‖psiMode_d1 P τ 1 x‖) =
      (∫ x in box0L L, |d1 0 x|) + (∫ x in box0L L, ‖psiMode_d1 P τ 0 x‖) +
      (∫ x in box0L L, |d1 1 x|) + (∫ x in box0L L, ‖psiMode_d1 P τ 1 x‖) := by
    have j1 : IntegrableOn (fun x => |d1 0 x|) (box0L L) volume :=
      (hd1c 0).abs.continuousOn.integrableOn_compact (box0L_isCompact L)
    have j2 : IntegrableOn (fun x => ‖psiMode_d1 P τ 0 x‖) (box0L L) volume :=
      (hreg.2.1 0).norm.continuousOn.integrableOn_compact (box0L_isCompact L)
    have j3 : IntegrableOn (fun x => |d1 1 x|) (box0L L) volume :=
      (hd1c 1).abs.continuousOn.integrableOn_compact (box0L_isCompact L)
    have j4 : IntegrableOn (fun x => ‖psiMode_d1 P τ 1 x‖) (box0L L) volume :=
      (hreg.2.1 1).norm.continuousOn.integrableOn_compact (box0L_isCompact L)
    have j12 : IntegrableOn (fun x => |d1 0 x| + ‖psiMode_d1 P τ 0 x‖) (box0L L) volume := j1.add j2
    have j123 : IntegrableOn (fun x => |d1 0 x| + ‖psiMode_d1 P τ 0 x‖ + |d1 1 x|) (box0L L) volume := j12.add j3
    rw [integral_add j123 j4, integral_add j12 j3, integral_add j1 j2]
  dsimp only [L] at hA1 hA2
  dsimp only at hibp
  rw [hA1, hA2] at hibp
  have hC1 : 0 ≤ C_mask * D := mul_nonneg C_mask_pos.le hD_nn
  have hC2 : 0 ≤ C_con * C_mask * τ * D ^ 2 := by have := C_con_pos; have := C_mask_pos; positivity
  have hC3 : 0 ≤ C_con ^ 2 * C_mask * τ * D ^ 2 := by have := C_con_pos; have := C_mask_pos; positivity
  linarith only [hibp, h1, hpair01, hpair10, h2, h3_0, h3_1, h4 0, h4 1, h5, hC1, hC2, hC3]

private theorem hasDerivAt_vec2_fst {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {f df : (Fin 2 → ℝ) → E}
    (hd : ∀ p, HasDerivAt (fun s : ℝ => f (p + s • stdBasis2 0)) (df p) 0) (p : Fin 2 → ℝ) :
    HasDerivAt (fun s : ℝ => f (vec2 s (p 1))) (df p) (p 0) := by
  have h0 : HasDerivAt (fun s : ℝ => f (p + s • stdBasis2 0)) (df p) (p 0 - p 0) := by
    simpa only [sub_self] using hd p
  have hg : HasDerivAt (fun s : ℝ => s - p 0) 1 (p 0) := by simpa using (hasDerivAt_id' (p 0)).sub_const (p 0)
  have hc := HasDerivAt.scomp (h := fun s : ℝ => s - p 0) (p 0) h0 hg
  change HasDerivAt (fun s : ℝ => f (p + (s - p 0) • stdBasis2 0)) _ (p 0) at hc
  have hfn : (fun s : ℝ => f (p + (s - p 0) • stdBasis2 0)) = fun s => f (vec2 s (p 1)) := funext fun s => by
    congr 1; ext i; fin_cases i <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, vec2, stdBasis2]
  rw [hfn] at hc; exact hc.congr_deriv (one_smul ℝ (df p))

private theorem hasDerivAt_vec2_snd {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {f df : (Fin 2 → ℝ) → E}
    (hd : ∀ p, HasDerivAt (fun s : ℝ => f (p + s • stdBasis2 1)) (df p) 0) (p : Fin 2 → ℝ) :
    HasDerivAt (fun s : ℝ => f (vec2 (p 0) s)) (df p) (p 1) := by
  have h0 : HasDerivAt (fun s : ℝ => f (p + s • stdBasis2 1)) (df p) (p 1 - p 1) := by
    simpa only [sub_self] using hd p
  have hg : HasDerivAt (fun s : ℝ => s - p 1) 1 (p 1) := by simpa using (hasDerivAt_id' (p 1)).sub_const (p 1)
  have hc := HasDerivAt.scomp (h := fun s : ℝ => s - p 1) (p 1) h0 hg
  change HasDerivAt (fun s : ℝ => f (p + (s - p 1) • stdBasis2 1)) _ (p 1) at hc
  have hfn : (fun s : ℝ => f (p + (s - p 1) • stdBasis2 1)) = fun s => f (vec2 (p 0) s) := funext fun s => by
    congr 1; ext i; fin_cases i <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, vec2, stdBasis2]
  rw [hfn] at hc; exact hc.congr_deriv (one_smul ℝ (df p))

/-- Constructs the 2D FTC supremum majorants `W0, W1` for `d1 0, d1 1` and bounds both their
pairings with `‖psiMode_d1 P τ j‖` and Term 4A of `diagonal_rigidity`. -/
private theorem diag_rigidity_W_and_term4A {L τ Λ : ℝ}
    (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32) (hΛ0 : 0 < Λ) (hτ_sq : τ ^ 2 = Λ) (ha1 : 16 * Λ ≤ 1 / 8)
    (P : Packing L)
    {G : (Fin 2 → ℝ) → ℝ} {d1 : Fin 2 → (Fin 2 → ℝ) → ℝ}
    {d2 : Fin 2 → Fin 2 → (Fin 2 → ℝ) → ℝ} {d3 : Fin 2 → Fin 2 → Fin 2 → (Fin 2 → ℝ) → ℝ}
    (_hGc : Continuous G) (hd1c : ∀ i, Continuous (d1 i))
    (hd2c : ∀ i j, Continuous (d2 i j)) (hd3c : ∀ i j l, Continuous (d3 i j l))
    (hGsupp : ∀ x, x ∉ symBox (L + 3 + 1 / (16 * Λ)) → G x = 1)
    (hGd1 : ∀ i x, HasDerivAt (fun s : ℝ => G (x + s • stdBasis2 i)) (d1 i x) 0)
    (hGd2 : ∀ i j x, HasDerivAt (fun s : ℝ => d1 i (x + s • stdBasis2 j)) (d2 i j x) 0)
    (hGd3 : ∀ i j l x, HasDerivAt (fun s : ℝ => d2 i j (x + s • stdBasis2 l)) (d3 i j l x) 0)
    (hd1_inf : ∀ i x, |d1 i x| ≤ C_mask)
    (hd1_L1 : ∀ i, Integrable (d1 i) volume ∧ ∫ x, |d1 i x| ≤ (C_mask / (16 * Λ)) * wastedArea P)
    (hd2_L1 : ∀ i j, Integrable (d2 i j) volume ∧ ∫ x, |d2 i j x| ≤ C_mask * wastedArea P)
    (hd3_L1 : ∀ i j l, Integrable (d3 i j l) volume ∧ ∫ x, |d3 i j l x| ≤ C_mask * wastedArea P) :
    let D := wastedArea P
    ∃ (W0 W1 : (Fin 2 → ℝ) → ℝ),
      Measurable W0 ∧ Measurable W1 ∧ (∀ z, 0 ≤ W0 z) ∧ (∀ z, 0 ≤ W1 z) ∧
      (∀ z, W0 z ≤ C_mask) ∧ (∀ z, W1 z ≤ C_mask) ∧
      (∀ z w, w ∈ squareBox z 2 → |d1 0 w| ≤ W0 z ∧ |d1 1 w| ≤ W1 z) ∧
      (∀ j : Fin 2,
        ∫⁻ z : Fin 2 → ℝ, ENNReal.ofReal ((W0 z + W1 z) * ‖psiMode_d1 P τ j z‖) ≤
          ENNReal.ofReal (90 * C_mask * D + 1680 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2)) ∧
      (∑ q ∈ P.squares, ‖(25 / 4 : ℂ) * ∫ x in q.openRegion,
          (∫ y in squareBox q.center (1 / 5),
            ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) *
          Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)‖ ≤
        18000 * C_mask * D + 336000 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) := by
  intro D
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hΛ'0 : 0 < 8 * Λ := by positivity
  have hΛ'_le_τ : 8 * Λ ≤ τ := by
    have : τ ^ 2 ≤ 1 / 128 := by linarith only [hτ_sq, ha1]
    nlinarith only [hτ_sq, hτ1, hτ0]
  have hreg := (smoothed_mode_bounds hL hτ0 hτ1 hΛ'0 hΛ'_le_τ P).1
  let R1 := L + 3 + 1 / (16 * Λ) + 1
  let R2 := R1 + 1
  have hR2_pos : 0 < R2 := by dsimp only [R2, R1]; positivity
  have hd1_supp : ∀ i x, x ∉ symBox R2 → d1 i x = 0 := fun i x hx =>
    deriv_zero_outside_symBox hGsupp (hGd1 i) x fun hm => hx ⟨by linarith [hm.1], by linarith [hm.2]⟩
  have hd2_supp : ∀ i j x, x ∉ symBox R2 → d2 i j x = 0 := fun i j =>
    deriv_zero_outside_symBox (deriv_zero_outside_symBox hGsupp (hGd1 i)) (hGd2 i j)
  rcases ftc2D_sup_majorant C_mask_pos.le hR2_pos (hd1c 0) (hd2c 0 0) (hd2c 0 1) (hd3c 0 0 1) (hd3c 0 1 0)
      (hd1_inf 0) (hd1_supp 0) (hd2_supp 0 0) (hd2_supp 0 1)
      (hGd2 0 0) (hGd2 0 1) (hGd3 0 0 1) (hGd3 0 1 0)
      (hd1_L1 0).1 (hd2_L1 0 0).1 (hd2_L1 0 1).1 (hd3_L1 0 0 1).1 (hd3_L1 0 1 0).1 with
    ⟨W0, supX0, supY0, hW0m, hW0nn, hW0inf, hW0dom, hW0L1, hsupX0_nn, hsupY0_nn, hsupX0_i, hsupY0_i, hW0sup, hsupX0_L1, hsupY0_L1⟩
  rcases ftc2D_sup_majorant C_mask_pos.le hR2_pos (hd1c 1) (hd2c 1 0) (hd2c 1 1) (hd3c 1 0 1) (hd3c 1 1 0)
      (hd1_inf 1) (hd1_supp 1) (hd2_supp 1 0) (hd2_supp 1 1)
      (hGd2 1 0) (hGd2 1 1) (hGd3 1 0 1) (hGd3 1 1 0)
      (hd1_L1 1).1 (hd2_L1 1 0).1 (hd2_L1 1 1).1 (hd3_L1 1 0 1).1 (hd3_L1 1 1 0).1 with
    ⟨W1, supX1, supY1, hW1m, hW1nn, hW1inf, hW1dom, hW1L1, hsupX1_nn, hsupY1_nn, hsupX1_i, hsupY1_i, hW1sup, hsupX1_L1, hsupY1_L1⟩
  have h1_le_inva : (1 : ℝ) ≤ 1 / (16 * Λ) := (one_le_div (by positivity)).mpr (ha1.trans (by norm_num))
  have hpair_W : ∀ (W : (Fin 2 → ℝ) → ℝ) (supX supY : ℝ → ℝ),
      Measurable W → (∀ z, 0 ≤ W z) → (∀ z, W z ≤ C_mask) →
      (∫⁻ z, ENNReal.ofReal (W z) ≤ ENNReal.ofReal ((25 * C_mask / (16 * Λ)) * D)) →
      (∀ t, 0 ≤ supX t) → (∀ t, 0 ≤ supY t) → Integrable supX volume → Integrable supY volume →
      (∀ x y, W (vec2 x y) ≤ supX x ∧ W (vec2 x y) ≤ supY y) →
      (∫ t, supX t ≤ 5 * C_mask * D) → (∫ t, supY t ≤ 5 * C_mask * D) →
      ∀ j : Fin 2, ∫⁻ z, ENNReal.ofReal (W z * ‖psiMode_d1 P τ j z‖) ≤
        ENNReal.ofReal (45 * C_mask * D + 840 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) := by
    intro W supX supY hWm hWnn hWinf hWL1 hsXn hsYn hsXi hsYi hWsup hsXL hsYL j
    let supT : ℝ → ℝ := if j = 0 then supY else supX
    have hp := (pair_psiMode_d1_lintegral hL hτ0 hτ1 P j (W := W) (supT := supT)
      (B_inf := C_mask) (A_sup := 5 * C_mask * D) hWm hWnn hWinf C_mask_pos.le
      (fun t => by fin_cases j; exact hsYn t; exact hsXn t)
      (by fin_cases j; exact hsYi; exact hsXi)
      (by fin_cases j; exact hsYL; exact hsXL)
      (by have := C_mask_pos; positivity)
      (fun x y => by fin_cases j; exact (hWsup x y).2; exact (hWsup x y).1)).1
      ((25 * C_mask / (16 * Λ)) * D) (by have := C_mask_pos; positivity) hWL1
    refine hp.trans (ENNReal.ofReal_le_ofReal ?_)
    have hcancel : 4 * τ ^ 2 * ((25 * C_mask / (16 * Λ)) * D) = (25 / 4 : ℝ) * C_mask * D := by
      rw [hτ_sq]; field_simp [hΛ0.ne']; ring
    rw [hcancel]
    have h1 : 0 ≤ C_mask * D := mul_nonneg C_mask_pos.le hD_nn
    have h2 : 0 ≤ C_con * C_mask * τ * D ^ 2 := by have := C_con_pos; have := C_mask_pos; positivity
    have h3 : 0 ≤ C_con ^ 2 * C_mask * τ * D ^ 2 := by have := C_con_pos; have := C_mask_pos; positivity
    linarith only [h1, h2, h3]
  have hW0L1' : ∫⁻ z, ENNReal.ofReal (W0 z) ≤ ENNReal.ofReal ((25 * C_mask / (16 * Λ)) * D) :=
    hW0L1.trans (ENNReal.ofReal_le_ofReal (by
      have h0 := (hd1_L1 0).2; have h1 := (hd2_L1 0 0).2; have h2 := (hd2_L1 0 1).2; have h3 := (hd3_L1 0 0 1).2
      have h24 : 24 * C_mask * D ≤ (24 * C_mask / (16 * Λ)) * D := by
        have := mul_le_mul_of_nonneg_left h1_le_inva (by have := C_mask_pos; positivity : 0 ≤ 24 * C_mask * D)
        linarith only [this, show 24 * C_mask * D * (1 / (16 * Λ)) = (24 * C_mask / (16 * Λ)) * D by ring]
      linarith only [h0, h1, h2, h3, h24, show (C_mask / (16 * Λ)) * D + (24 * C_mask / (16 * Λ)) * D = (25 * C_mask / (16 * Λ)) * D by ring]))
  have hW1L1' : ∫⁻ z, ENNReal.ofReal (W1 z) ≤ ENNReal.ofReal ((25 * C_mask / (16 * Λ)) * D) :=
    hW1L1.trans (ENNReal.ofReal_le_ofReal (by
      have h0 := (hd1_L1 1).2; have h1 := (hd2_L1 1 0).2; have h2 := (hd2_L1 1 1).2; have h3 := (hd3_L1 1 0 1).2
      have h24 : 24 * C_mask * D ≤ (24 * C_mask / (16 * Λ)) * D := by
        have := mul_le_mul_of_nonneg_left h1_le_inva (by have := C_mask_pos; positivity : 0 ≤ 24 * C_mask * D)
        linarith only [this, show 24 * C_mask * D * (1 / (16 * Λ)) = (24 * C_mask / (16 * Λ)) * D by ring]
      linarith only [h0, h1, h2, h3, h24, show (C_mask / (16 * Λ)) * D + (24 * C_mask / (16 * Λ)) * D = (25 * C_mask / (16 * Λ)) * D by ring]))
  have hpair_sum : ∀ j : Fin 2,
      ∫⁻ z : Fin 2 → ℝ, ENNReal.ofReal ((W0 z + W1 z) * ‖psiMode_d1 P τ j z‖) ≤
        ENNReal.ofReal (90 * C_mask * D + 1680 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) := fun j => by
    have hp0 := hpair_W W0 supX0 supY0 hW0m hW0nn hW0inf hW0L1' hsupX0_nn hsupY0_nn hsupX0_i hsupY0_i hW0sup
      (hsupX0_L1.trans (by linarith only [(hd2_L1 0 1).2, (hd3_L1 0 0 1).2]))
      (hsupY0_L1.trans (by linarith only [(hd2_L1 0 0).2, (hd3_L1 0 1 0).2])) j
    have hp1 := hpair_W W1 supX1 supY1 hW1m hW1nn hW1inf hW1L1' hsupX1_nn hsupY1_nn hsupX1_i hsupY1_i hW1sup
      (hsupX1_L1.trans (by linarith only [(hd2_L1 1 1).2, (hd3_L1 1 0 1).2]))
      (hsupY1_L1.trans (by linarith only [(hd2_L1 1 0).2, (hd3_L1 1 1 0).2])) j
    have hsplit : ∀ z, ENNReal.ofReal ((W0 z + W1 z) * ‖psiMode_d1 P τ j z‖) =
        ENNReal.ofReal (W0 z * ‖psiMode_d1 P τ j z‖) + ENNReal.ofReal (W1 z * ‖psiMode_d1 P τ j z‖) := fun z => by
      rw [add_mul, ENNReal.ofReal_add (mul_nonneg (hW0nn z) (norm_nonneg _)) (mul_nonneg (hW1nn z) (norm_nonneg _))]
    simp_rw [hsplit]
    have hm0 : Measurable (fun z => ENNReal.ofReal (W0 z * ‖psiMode_d1 P τ j z‖)) :=
      ENNReal.measurable_ofReal.comp (hW0m.mul (hreg.2.1 j).norm.measurable)
    rw [lintegral_add_left hm0]
    calc _ ≤ ENNReal.ofReal (45 * C_mask * D + 840 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) +
            ENNReal.ofReal (45 * C_mask * D + 840 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) := add_le_add hp0 hp1
      _ = ENNReal.ofReal (90 * C_mask * D + 1680 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) := by
          rw [← ENNReal.ofReal_add (by have := C_mask_pos; have := C_con_pos; positivity)
            (by have := C_mask_pos; have := C_con_pos; positivity)]
          congr 1; ring
  -- Segment FTC bounds for `G` and `psiMode` on `x, y ∈ q.openRegion`
  have hseg_G : ∀ (q : UnitSquare) (x y z : Fin 2 → ℝ), x ∈ q.openRegion → y ∈ q.openRegion → z ∈ q.openRegion →
      |G x - G y| ≤ 2 * (W0 z + W1 z) := fun q x y z hx hy hz => by
    have hxy := openRegion_coord_diff_le_two q hx hy
    have hconv_in : ∀ s ∈ Set.Icc (0 : ℝ) 1, (1 - s) • y + s • x ∈ squareBox z 2 := fun s hs => by
      have hx0 := openRegion_coord_diff_le_two q hx hz
      have hy0 := openRegion_coord_diff_le_two q hy hz
      have h1s : |1 - s| = 1 - s := abs_of_nonneg (by linarith [hs.2])
      have hs' : |s| = s := abs_of_nonneg hs.1
      refine ⟨?_, ?_⟩
      · have heq : ((1 - s) • y + s • x) 0 - z 0 = (1 - s) * (y 0 - z 0) + s * (x 0 - z 0) := by simp; ring
        rw [heq]; have htri := abs_add_le ((1 - s) * (y 0 - z 0)) (s * (x 0 - z 0))
        rw [abs_mul, abs_mul, h1s, hs'] at htri
        nlinarith only [htri, hy0.1, hx0.1, hs.1, hs.2]
      · have heq : ((1 - s) • y + s • x) 1 - z 1 = (1 - s) * (y 1 - z 1) + s * (x 1 - z 1) := by simp; ring
        rw [heq]; have htri := abs_add_le ((1 - s) * (y 1 - z 1)) (s * (x 1 - z 1))
        rw [abs_mul, abs_mul, h1s, hs'] at htri
        nlinarith only [htri, hy0.2, hx0.2, hs.1, hs.2]
    have hfd_G := fun p => hasFDerivAt_fin2_of_partials (hd1c 0) (hd1c 1)
      (hasDerivAt_vec2_fst (hGd1 0)) (hasDerivAt_vec2_snd (hGd1 1)) p
    let γ : ℝ → Fin 2 → ℝ := fun s => (1 - s) • y + s • x
    have hγd : ∀ s, HasDerivAt γ (x - y) s := fun s => by
      have h1 : HasDerivAt (fun r : ℝ => (1 - r) • y) ((0 - 1 : ℝ) • y) s :=
        ((hasDerivAt_const s (1 : ℝ)).sub (hasDerivAt_id s)).smul_const y
      have h2 : HasDerivAt (fun r : ℝ => r • x) ((1 : ℝ) • x) s := (hasDerivAt_id s).smul_const x
      exact (h1.add h2).congr_deriv (by ext i; simp; ring)
    have hd_comp : ∀ s, HasDerivAt (fun r => G (γ r)) ((x 0 - y 0) * d1 0 (γ s) + (x 1 - y 1) * d1 1 (γ s)) s := fun s => by
      have h := (hfd_G (γ s)).comp_hasDerivAt s (hγd s)
      exact h.congr_deriv (by simp [add_apply, smul_apply, Pi.sub_apply]; ring)
    have hc_d : Continuous (fun s => (x 0 - y 0) * d1 0 (γ s) + (x 1 - y 1) * d1 1 (γ s)) :=
      (continuous_const.mul ((hd1c 0).comp (((continuous_const.sub continuous_id).smul continuous_const).add (continuous_id.smul continuous_const)))).add
        (continuous_const.mul ((hd1c 1).comp (((continuous_const.sub continuous_id).smul continuous_const).add (continuous_id.smul continuous_const))))
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := (0 : ℝ)) (b := 1) (fun s _ => hd_comp s) (hc_d.intervalIntegrable 0 1)
    have hγ0 : γ 0 = y := by ext i; simp [γ]
    have hγ1 : γ 1 = x := by ext i; simp [γ]
    rw [hγ0, hγ1] at hftc; rw [← hftc]
    have hbd := abs_intervalIntegral_le_of_abs_le (hc_d.intervalIntegrable 0 1)
      ((continuous_const (y := 2 * (W0 z + W1 z))).intervalIntegrable 0 1) fun s hs => by
      rw [Set.uIcc_of_le zero_le_one] at hs
      have hm := hconv_in s hs
      have htri := abs_add_le ((x 0 - y 0) * d1 0 (γ s)) ((x 1 - y 1) * d1 1 (γ s))
      rw [abs_mul, abs_mul] at htri
      have ha := mul_le_mul hxy.1 (hW0dom z (γ s) hm) (abs_nonneg _) (by norm_num)
      have hb := mul_le_mul hxy.2 (hW1dom z (γ s) hm) (abs_nonneg _) (by norm_num)
      linarith only [htri, ha, hb]
    have hnn2 : |2 * (W0 z + W1 z)| = 2 * (W0 z + W1 z) := abs_of_nonneg (by linarith only [hW0nn z, hW1nn z])
    rw [intervalIntegral.integral_const, sub_zero, one_smul, hnn2] at hbd
    exact hbd
  have hseg_psi : ∀ (q : UnitSquare) (x y : Fin 2 → ℝ), x ∈ q.openRegion → y ∈ q.openRegion →
      ‖psiMode P τ x - psiMode P τ y‖ ≤
        2 * ∫ s in Set.Icc (0 : ℝ) 1, (‖psiMode_d1 P τ 0 ((1 - s) • y + s • x)‖ + ‖psiMode_d1 P τ 1 ((1 - s) • y + s • x)‖) := fun q x y hx hy => by
    have hxy := openRegion_coord_diff_le_two q hx hy
    -- Apply 1D FTC to Re and Im parts (or directly via `HasDerivAt` for `ℂ` along segment)
    let γ : ℝ → Fin 2 → ℝ := fun s => (1 - s) • y + s • x
    have hγc : Continuous γ := ((continuous_const.sub continuous_id).smul continuous_const).add (continuous_id.smul continuous_const)
    -- Use `HasFDerivAt` on real and imaginary parts via `hasFDerivAt_fin2_of_partials`
    have hd_re : ∀ s, HasDerivAt (fun r => (psiMode P τ (γ r)).re)
        ((x 0 - y 0) * (psiMode_d1 P τ 0 (γ s)).re + (x 1 - y 1) * (psiMode_d1 P τ 1 (γ s)).re) s := fun s => by
      have hfd := hasFDerivAt_fin2_of_partials (Complex.continuous_re.comp (hreg.2.1 0)) (Complex.continuous_re.comp (hreg.2.1 1))
        (hasDerivAt_vec2_fst (f := Complex.re ∘ psiMode P τ) (df := Complex.re ∘ psiMode_d1 P τ 0)
          fun p => Complex.reCLM.hasFDerivAt.comp_hasDerivAt 0 (hreg.2.2.2.2.2.1 0 p))
        (hasDerivAt_vec2_snd (f := Complex.re ∘ psiMode P τ) (df := Complex.re ∘ psiMode_d1 P τ 1)
          fun p => Complex.reCLM.hasFDerivAt.comp_hasDerivAt 0 (hreg.2.2.2.2.2.1 1 p)) (γ s)
      have hγd : HasDerivAt γ (x - y) s :=
        (((hasDerivAt_const s (1 : ℝ)).sub (hasDerivAt_id s)).smul_const y |>.add ((hasDerivAt_id s).smul_const x)).congr_deriv (by ext i; simp; ring)
      exact (hfd.comp_hasDerivAt s hγd).congr_deriv (by simp [add_apply, smul_apply, Pi.sub_apply]; ring)
    have hd_im : ∀ s, HasDerivAt (fun r => (psiMode P τ (γ r)).im)
        ((x 0 - y 0) * (psiMode_d1 P τ 0 (γ s)).im + (x 1 - y 1) * (psiMode_d1 P τ 1 (γ s)).im) s := fun s => by
      have hfd := hasFDerivAt_fin2_of_partials (Complex.continuous_im.comp (hreg.2.1 0)) (Complex.continuous_im.comp (hreg.2.1 1))
        (hasDerivAt_vec2_fst (f := Complex.im ∘ psiMode P τ) (df := Complex.im ∘ psiMode_d1 P τ 0)
          fun p => Complex.imCLM.hasFDerivAt.comp_hasDerivAt 0 (hreg.2.2.2.2.2.1 0 p))
        (hasDerivAt_vec2_snd (f := Complex.im ∘ psiMode P τ) (df := Complex.im ∘ psiMode_d1 P τ 1)
          fun p => Complex.imCLM.hasFDerivAt.comp_hasDerivAt 0 (hreg.2.2.2.2.2.1 1 p)) (γ s)
      have hγd : HasDerivAt γ (x - y) s :=
        (((hasDerivAt_const s (1 : ℝ)).sub (hasDerivAt_id s)).smul_const y |>.add ((hasDerivAt_id s).smul_const x)).congr_deriv (by ext i; simp; ring)
      exact (hfd.comp_hasDerivAt s hγd).congr_deriv (by simp [add_apply, smul_apply, Pi.sub_apply]; ring)
    let g' : ℝ → ℂ := fun s => ((x 0 - y 0 : ℝ) : ℂ) * psiMode_d1 P τ 0 (γ s) + ((x 1 - y 1 : ℝ) : ℂ) * psiMode_d1 P τ 1 (γ s)
    have hd_C : ∀ s, HasDerivAt (fun r => psiMode P τ (γ r)) (g' s) s := fun s => by
      have h := ((Complex.ofRealCLM.hasFDerivAt.comp_hasDerivAt s (hd_re s)).add
        ((Complex.ofRealCLM.hasFDerivAt.comp_hasDerivAt s (hd_im s)).mul_const Complex.I))
      change HasDerivAt (fun r => ((psiMode P τ (γ r)).re : ℂ) + ((psiMode P τ (γ r)).im : ℂ) * Complex.I) _ s at h
      have hfn : (fun r => ((psiMode P τ (γ r)).re : ℂ) + ((psiMode P τ (γ r)).im : ℂ) * Complex.I) =
          fun r => psiMode P τ (γ r) := funext fun r => Complex.re_add_im _
      rw [hfn] at h
      refine h.congr_deriv (Complex.ext ?_ ?_) <;> simp [g']
    have hgc' : Continuous g' := (continuous_const.mul ((hreg.2.1 0).comp hγc)).add (continuous_const.mul ((hreg.2.1 1).comp hγc))
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := (0 : ℝ)) (b := 1) (fun s _ => hd_C s) (hgc'.intervalIntegrable 0 1)
    have hγ0 : γ 0 = y := by ext i; simp [γ]
    have hγ1 : γ 1 = x := by ext i; simp [γ]
    rw [hγ0, hγ1] at hftc; rw [← hftc, intervalIntegral.integral_of_le zero_le_one, ← integral_Icc_eq_integral_Ioc]
    calc ‖∫ s in Set.Icc (0 : ℝ) 1, g' s‖
        ≤ ∫ s in Set.Icc (0 : ℝ) 1, ‖g' s‖ := norm_integral_le_integral_norm _
      _ ≤ ∫ s in Set.Icc (0 : ℝ) 1, 2 * (‖psiMode_d1 P τ 0 (γ s)‖ + ‖psiMode_d1 P τ 1 (γ s)‖) :=
          setIntegral_mono_on hgc'.norm.integrableOn_Icc
            ((((hreg.2.1 0).comp hγc).norm.add ((hreg.2.1 1).comp hγc).norm).const_mul 2).integrableOn_Icc
            measurableSet_Icc fun s _ => by
            dsimp only [g']
            have htri := norm_add_le (((x 0 - y 0 : ℝ) : ℂ) * psiMode_d1 P τ 0 (γ s)) (((x 1 - y 1 : ℝ) : ℂ) * psiMode_d1 P τ 1 (γ s))
            rw [norm_mul, norm_mul, Complex.norm_real, Complex.norm_real, Real.norm_eq_abs, Real.norm_eq_abs] at htri
            nlinarith only [htri, hxy.1, hxy.2, norm_nonneg (psiMode_d1 P τ 0 (γ s)), norm_nonneg (psiMode_d1 P τ 1 (γ s))]
      _ = 2 * ∫ s in Set.Icc (0 : ℝ) 1, (‖psiMode_d1 P τ 0 (γ s)‖ + ‖psiMode_d1 P τ 1 (γ s)‖) := integral_const_mul _ _
  -- Term 4A bound via `setLIntegral_openRegion_convex_combo_le`
  let F : (Fin 2 → ℝ) → ℝ≥0∞ := fun z =>
    ENNReal.ofReal ((W0 z + W1 z) * (‖psiMode_d1 P τ 0 z‖ + ‖psiMode_d1 P τ 1 z‖))
  have hFm : Measurable F :=
    ENNReal.measurable_ofReal.comp ((hW0m.add hW1m).mul ((hreg.2.1 0).norm.measurable.add (hreg.2.1 1).norm.measurable))
  have hq4A : ∀ q ∈ P.squares,
      ENNReal.ofReal ‖(25 / 4 : ℂ) * ∫ x in q.openRegion,
          (∫ y in squareBox q.center (1 / 5),
            ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) *
          Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)‖ ≤
        ENNReal.ofReal 100 * ∫⁻ z in q.openRegion, F z := fun q _ => by
    have hB_sub : squareBox q.center (1 / 5) ⊆ q.openRegion :=
      (squareBox_oneFifth_subset_innerBox q).trans q.innerBox_props.2.1
    have hQ_conv : ∀ x ∈ q.openRegion, ∀ y ∈ q.openRegion, ∀ s ∈ Set.Icc (0 : ℝ) 1, (1 - s) • y + s • x ∈ q.openRegion := by
      intro x hx y hy s hs
      have hpre : q.openRegion = (rigidEquiv q.center q.angle) '' stdOpenSquare := by
        rw [← q.preimage_openRegion, MeasurableEquiv.image_preimage]
      rw [hpre] at hx hy ⊢
      rcases hx with ⟨u, hu, rfl⟩; rcases hy with ⟨v, hv, rfl⟩
      refine ⟨(1 - s) • v + s • u, fun i _ => ?_, ?_⟩
      · have hui := hu i (Set.mem_univ i); have hvi := hv i (Set.mem_univ i)
        simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul, Set.mem_Ioo]
        rcases eq_or_lt_of_le hs.1 with rfl | hs0
        · simp only [sub_zero, one_mul, zero_mul, add_zero]; exact hvi
        · exact ⟨by nlinarith only [hui.1, hvi.1, hs0, hs.2], by nlinarith only [hui.2, hvi.2, hs0, hs.2]⟩
      · ext i; fin_cases i <;> simp [rigidEquiv_apply, vec2] <;> ring
    have hpt_xy : ∀ x ∈ q.openRegion, ∀ y ∈ squareBox q.center (1 / 5),
        ENNReal.ofReal ‖((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)‖ ≤
          ENNReal.ofReal 4 * ∫⁻ s in Set.Icc (0 : ℝ) 1, F ((1 - s) • y + s • x) := fun x hx y hy => by
      have hyq : y ∈ q.openRegion := hB_sub hy
      have hR : ‖((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)‖ ≤
          4 * ∫ s in Set.Icc (0 : ℝ) 1,
            (W0 ((1 - s) • y + s • x) + W1 ((1 - s) • y + s • x)) *
            (‖psiMode_d1 P τ 0 ((1 - s) • y + s • x)‖ + ‖psiMode_d1 P τ 1 ((1 - s) • y + s • x)‖) := by
        rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
        have h1 := mul_le_mul_of_nonneg_left (hseg_psi q x y hx hyq) (abs_nonneg (G x - G y))
        have h2 : |G x - G y| * (2 * ∫ s in Set.Icc (0 : ℝ) 1,
            (‖psiMode_d1 P τ 0 ((1 - s) • y + s • x)‖ + ‖psiMode_d1 P τ 1 ((1 - s) • y + s • x)‖)) =
            ∫ s in Set.Icc (0 : ℝ) 1, 2 * |G x - G y| *
              (‖psiMode_d1 P τ 0 ((1 - s) • y + s • x)‖ + ‖psiMode_d1 P τ 1 ((1 - s) • y + s • x)‖) := by
          rw [← integral_const_mul, ← integral_const_mul]; congr 1; funext s; ring
        rw [h2] at h1
        have hγc : Continuous (fun s : ℝ => (1 - s) • y + s • x) :=
          ((continuous_const.sub continuous_id).smul continuous_const).add (continuous_id.smul continuous_const)
        have hiL : IntegrableOn (fun s : ℝ => 2 * |G x - G y| *
            (‖psiMode_d1 P τ 0 ((1 - s) • y + s • x)‖ + ‖psiMode_d1 P τ 1 ((1 - s) • y + s • x)‖)) (Set.Icc (0 : ℝ) 1) volume :=
          ((((hreg.2.1 0).comp hγc).norm.add ((hreg.2.1 1).comp hγc).norm).const_mul _).integrableOn_Icc
        have hiR : IntegrableOn (fun s : ℝ => 4 * ((W0 ((1 - s) • y + s • x) + W1 ((1 - s) • y + s • x)) *
            (‖psiMode_d1 P τ 0 ((1 - s) • y + s • x)‖ + ‖psiMode_d1 P τ 1 ((1 - s) • y + s • x)‖))) (Set.Icc (0 : ℝ) 1) volume := by
          have hdom : IntegrableOn (fun s : ℝ => 4 * ((2 * C_mask) *
              (‖psiMode_d1 P τ 0 ((1 - s) • y + s • x)‖ + ‖psiMode_d1 P τ 1 ((1 - s) • y + s • x)‖))) (Set.Icc (0 : ℝ) 1) volume :=
            ((((hreg.2.1 0).comp hγc).norm.add ((hreg.2.1 1).comp hγc).norm).const_mul _).const_mul _ |>.integrableOn_Icc
          refine hdom.mono' ((((hW0m.comp hγc.measurable).add (hW1m.comp hγc.measurable)).mul
            (((hreg.2.1 0).comp hγc).norm.measurable.add ((hreg.2.1 1).comp hγc).norm.measurable)).const_mul 4).aestronglyMeasurable
            (Eventually.of_forall fun s => by
              rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (by norm_num) (mul_nonneg (add_nonneg (hW0nn _) (hW1nn _)) (by positivity)))]
              have hleW : W0 ((1 - s) • y + s • x) + W1 ((1 - s) • y + s • x) ≤ 2 * C_mask := by
                linarith only [hW0inf ((1 - s) • y + s • x), hW1inf ((1 - s) • y + s • x)]
              exact mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_right hleW (by positivity)) (by norm_num))
        refine h1.trans ((setIntegral_mono_on hiL hiR measurableSet_Icc fun s hs => ?_).trans_eq (integral_const_mul _ _))
        have hg := hseg_G q x y ((1 - s) • y + s • x) hx hyq (hQ_conv x hx y hyq s hs)
        have hnn : 0 ≤ ‖psiMode_d1 P τ 0 ((1 - s) • y + s • x)‖ + ‖psiMode_d1 P τ 1 ((1 - s) • y + s • x)‖ := by positivity
        nlinarith only [hg, hnn]
      refine (ENNReal.ofReal_le_ofReal hR).trans ?_
      rw [ENNReal.ofReal_mul (by norm_num : (0 : ℝ) ≤ 4)]
      exact mul_le_mul_of_nonneg_left (ofReal_integral_le_lintegral_ofReal' fun s =>
        mul_nonneg (add_nonneg (hW0nn _) (hW1nn _)) (by positivity)) bot_le
    have hnorm25 : ‖(25 / 4 : ℂ)‖ = 25 / 4 := by norm_num
    have hnorm_e : ∀ x : Fin 2 → ℝ, ‖Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)‖ = 1 := fun x => by
      rw [show (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I : ℂ) = ((2 * Real.pi * (x 0 + x 1) : ℝ) : ℂ) * Complex.I by push_cast; ring,
        Complex.norm_exp_ofReal_mul_I]
    calc ENNReal.ofReal ‖(25 / 4 : ℂ) * ∫ x in q.openRegion,
            (∫ y in squareBox q.center (1 / 5), ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) *
            Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)‖
        = ENNReal.ofReal (25 / 4) * ENNReal.ofReal ‖∫ x in q.openRegion,
            (∫ y in squareBox q.center (1 / 5), ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) *
            Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)‖ := by
          rw [norm_mul, hnorm25, ENNReal.ofReal_mul (by norm_num)]
      _ ≤ ENNReal.ofReal (25 / 4) * ∫⁻ x in q.openRegion,
            ENNReal.ofReal ‖∫ y in squareBox q.center (1 / 5), ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)‖ := by
          gcongr
          refine (ENNReal.ofReal_le_ofReal (norm_integral_le_integral_norm _)).trans
            ((ofReal_integral_le_lintegral_ofReal' fun _ => norm_nonneg _).trans (setLIntegral_mono' q.openRegion_measurableSet fun x _ => ?_))
          rw [norm_mul, hnorm_e, mul_one]
      _ ≤ ENNReal.ofReal (25 / 4) * ∫⁻ x in q.openRegion, ∫⁻ y in squareBox q.center (1 / 5),
            ENNReal.ofReal ‖((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)‖ := by
          refine mul_le_mul_of_nonneg_left (setLIntegral_mono' q.openRegion_measurableSet fun x _ =>
            (ENNReal.ofReal_le_ofReal (norm_integral_le_integral_norm _)).trans
              (ofReal_integral_le_lintegral_ofReal' fun y => norm_nonneg (((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)))) bot_le
      _ ≤ ENNReal.ofReal (25 / 4) * ∫⁻ x in q.openRegion, ∫⁻ y in q.openRegion,
            ENNReal.ofReal 4 * ∫⁻ s in Set.Icc (0 : ℝ) 1, F ((1 - s) • y + s • x) := by
          refine mul_le_mul_of_nonneg_left (setLIntegral_mono' q.openRegion_measurableSet fun x hx =>
            (setLIntegral_mono' (squareBox_measurableSet _ _) (hpt_xy x hx)).trans (lintegral_mono_set hB_sub)) bot_le
      _ = ENNReal.ofReal 25 * ∫⁻ x in q.openRegion, ∫⁻ y in q.openRegion,
            ∫⁻ s in Set.Icc (0 : ℝ) 1, F ((1 - s) • y + s • x) := by
          simp_rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
          rw [← mul_assoc, ← ENNReal.ofReal_mul (by norm_num)]; norm_num
      _ ≤ ENNReal.ofReal 25 * (4 * ∫⁻ z in q.openRegion, F z) :=
          mul_le_mul_of_nonneg_left (setLIntegral_openRegion_convex_combo_le q hFm) bot_le
      _ = ENNReal.ofReal 100 * ∫⁻ z in q.openRegion, F z := by
          rw [← mul_assoc, show ENNReal.ofReal 25 * 4 = ENNReal.ofReal 100 by rw [show (4 : ℝ≥0∞) = ENNReal.ofReal 4 by norm_num, ← ENNReal.ofReal_mul (by norm_num)]; norm_num]
  have hF_tot : ∫⁻ z : Fin 2 → ℝ, F z ≤
      ENNReal.ofReal (180 * C_mask * D + 3360 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) := by
    have hsp : ∀ z, F z = ENNReal.ofReal ((W0 z + W1 z) * ‖psiMode_d1 P τ 0 z‖) +
        ENNReal.ofReal ((W0 z + W1 z) * ‖psiMode_d1 P τ 1 z‖) := fun z => by
      dsimp only [F]; rw [mul_add, ENNReal.ofReal_add (mul_nonneg (add_nonneg (hW0nn z) (hW1nn z)) (norm_nonneg _))
        (mul_nonneg (add_nonneg (hW0nn z) (hW1nn z)) (norm_nonneg _))]
    simp_rw [hsp]
    have hm0 : Measurable (fun z => ENNReal.ofReal ((W0 z + W1 z) * ‖psiMode_d1 P τ 0 z‖)) :=
      ENNReal.measurable_ofReal.comp ((hW0m.add hW1m).mul (hreg.2.1 0).norm.measurable)
    rw [lintegral_add_left hm0]
    calc _ ≤ ENNReal.ofReal (90 * C_mask * D + 1680 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) +
            ENNReal.ofReal (90 * C_mask * D + 1680 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) :=
          add_le_add (hpair_sum 0) (hpair_sum 1)
      _ = ENNReal.ofReal (180 * C_mask * D + 3360 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) := by
          rw [← ENNReal.ofReal_add (by have := C_mask_pos; have := C_con_pos; positivity)
            (by have := C_mask_pos; have := C_con_pos; positivity)]
          congr 1; ring
  refine ⟨W0, W1, hW0m, hW1m, hW0nn, hW1nn, hW0inf, hW1inf, fun z w hw => ⟨hW0dom z w hw, hW1dom z w hw⟩, hpair_sum, ?_⟩
  have hsum_e : ENNReal.ofReal (∑ q ∈ P.squares, ‖(25 / 4 : ℂ) * ∫ x in q.openRegion,
      (∫ y in squareBox q.center (1 / 5), ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) *
      Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)‖) ≤
      ENNReal.ofReal (18000 * C_mask * D + 336000 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) := by
    rw [ENNReal.ofReal_sum_of_nonneg fun _ _ => norm_nonneg _]
    calc ∑ q ∈ P.squares, _
        ≤ ∑ q ∈ P.squares, ENNReal.ofReal 100 * ∫⁻ z in q.openRegion, F z := Finset.sum_le_sum hq4A
      _ = ENNReal.ofReal 100 * ∑ q ∈ P.squares, ∫⁻ z in q.openRegion, F z := (Finset.mul_sum _ _ _).symm
      _ = ENNReal.ofReal 100 * ∫⁻ z in ⋃ q ∈ P.squares, q.openRegion, F z := by
          rw [lintegral_biUnion_finset P.pairwiseDisjoint fun _ _ => UnitSquare.openRegion_measurableSet _]
      _ ≤ ENNReal.ofReal 100 * ∫⁻ z, F z := mul_le_mul_of_nonneg_left (setLIntegral_le_lintegral _ _) bot_le
      _ ≤ ENNReal.ofReal 100 * ENNReal.ofReal (180 * C_mask * D + 3360 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) :=
          mul_le_mul_of_nonneg_left hF_tot bot_le
      _ = ENNReal.ofReal (18000 * C_mask * D + 336000 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) := by
          rw [← ENNReal.ofReal_mul (by norm_num : (0 : ℝ) ≤ 100)]; congr 1; ring
  exact (ENNReal.ofReal_le_ofReal_iff (by have := C_mask_pos; have := C_con_pos; positivity)).mp hsum_e

/-- Term 4B of `diagonal_rigidity`: 2D FTC rectangle decomposition of `psiMode x - psiMode y`,
combining the mixed derivative `psiMode_d2 0 1` via `overlap_cap_squareBox` with the pure axial
slices via `openRegion_osc_slice_le` and `pair_psiMode_d1_lintegral`. -/
private theorem diag_rigidity_term4B {L τ Λ : ℝ}
    (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32) (hΛ0 : 0 < Λ) (hτ_sq : τ ^ 2 = Λ) (_ha1 : 16 * Λ ≤ 1 / 8)
    (P : Packing L)
    {G : (Fin 2 → ℝ) → ℝ} {d1 : Fin 2 → (Fin 2 → ℝ) → ℝ} {W0 W1 : (Fin 2 → ℝ) → ℝ}
    (hGc : Continuous G) (hd1c : ∀ i, Continuous (d1 i))
    (hGr : ∀ x, 0 ≤ G x ∧ G x ≤ 1)
    (hGd1 : ∀ i x, HasDerivAt (fun s : ℝ => G (x + s • stdBasis2 i)) (d1 i x) 0)
    (hI4 : ∑ q ∈ P.squares.filter (fun q => 8 * (16 * Λ) < sinTilt q.angle),
      sinTilt q.angle * ∫ x in q.openRegion, G x ≤ (C_mask_weighted / (16 * Λ)) * wastedArea P)
    (hW0m : Measurable W0) (hW1m : Measurable W1) (hW0nn : ∀ z, 0 ≤ W0 z) (hW1nn : ∀ z, 0 ≤ W1 z)
    (hW0inf : ∀ z, W0 z ≤ C_mask) (hW1inf : ∀ z, W1 z ≤ C_mask)
    (hWdom : ∀ z w, w ∈ squareBox z 2 → |d1 0 w| ≤ W0 z ∧ |d1 1 w| ≤ W1 z)
    (hpair_W : ∀ j : Fin 2,
      ∫⁻ z : Fin 2 → ℝ, ENNReal.ofReal ((W0 z + W1 z) * ‖psiMode_d1 P τ j z‖) ≤
        ENNReal.ofReal (90 * C_mask * wastedArea P + 1680 * (C_con ^ 2 + C_con) * C_mask * τ * (wastedArea P) ^ 2)) :
    let D := wastedArea P
    ∑ q ∈ P.squares, ‖(25 / 4 : ℂ) * ∫ x in q.openRegion,
        (∫ y in squareBox q.center (1 / 5), (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) *
        Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)‖ ≤
      (16 * C_mode + 180 * C_mask_weighted + 12000 * C_mask) * D +
      (16 * C_mode + 440000 * C_sob + 740000 * C_con ^ 2 + 220000 * (C_con ^ 2 + C_con) * C_mask) * τ * D ^ 2 := by
  intro D
  classical
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hΛ'0 : 0 < 8 * Λ := by positivity
  have hΛ'_le_τ : 8 * Λ ≤ τ := by nlinarith only [hτ_sq, hτ1, hτ0]
  have hsm := smoothed_mode_bounds hL hτ0 hτ1 hΛ'0 hΛ'_le_τ P
  have hreg := hsm.1
  have hsT := sTilde_props hL P
  have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
    continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
  -- 1D slice supremum majorants for `sTilde`
  have hsT_supp : ∀ x, x ∉ symBox (L + 2) → sTilde P x = 0 := fun x hx =>
    hsT.2.2.2.1 x (by
      simp only [symBox, Set.mem_ofPred_eq, not_and_or, not_le] at hx
      rcases hx with h | h
      · exact le_trans h.le (le_max_left _ _)
      · exact le_trans h.le (le_max_right _ _))
  have hsT_supY := slice_sup_and_box_L1 hL (by linarith : 0 < L + 2) 0 hsT.1 (hsT.2.1 0) hsT_supp (hsT.2.2.2.2.2.1 0) (hsT.2.2.2.2.2.2.1 0).1
  have hsT_supX := slice_sup_and_box_L1 hL (by linarith : 0 < L + 2) 1 hsT.1 (hsT.2.1 1) hsT_supp (hsT.2.2.2.2.2.1 1) (hsT.2.2.2.2.2.2.1 1).1
  -- Helper: 2D FTC rectangle decomposition of `psiMode x - psiMode y`
  have hshift_c : ∀ (f df : (Fin 2 → ℝ) → ℂ) (a : Fin 2),
      (∀ p, HasDerivAt (fun s : ℝ => f (p + s • stdBasis2 a)) (df p) 0) →
      ∀ (p : Fin 2 → ℝ) (t : ℝ), HasDerivAt (fun s : ℝ => f (if a = 0 then vec2 s (p 1) else vec2 (p 0) s))
        (df (if a = 0 then vec2 t (p 1) else vec2 (p 0) t)) t := fun f df a hd p t => by
    let q0 : Fin 2 → ℝ := if a = 0 then vec2 t (p 1) else vec2 (p 0) t
    have h0 : HasDerivAt (fun s : ℝ => f (q0 + s • stdBasis2 a)) (df q0) (t - t) := by simpa only [sub_self] using hd q0
    have hg : HasDerivAt (fun s : ℝ => s - t) 1 t := by simpa using (hasDerivAt_id' t).sub_const t
    have hc := HasDerivAt.scomp (h := fun s : ℝ => s - t) t h0 hg
    change HasDerivAt (fun s : ℝ => f (q0 + (s - t) • stdBasis2 a)) _ t at hc
    have hfn : (fun s : ℝ => f (q0 + (s - t) • stdBasis2 a)) =
        fun s => f (if a = 0 then vec2 s (p 1) else vec2 (p 0) s) := funext fun s => by
      congr 1; fin_cases a <;> ext i <;> fin_cases i <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, q0, vec2, stdBasis2]
    rw [hfn] at hc; exact hc.congr_deriv (one_smul ℝ (df q0))
  have hrect_psi : ∀ x y : Fin 2 → ℝ,
      psiMode P τ x - psiMode P τ y =
      (psiMode P τ (vec2 (x 0) (y 1)) - psiMode P τ y) +
      (psiMode P τ (vec2 (y 0) (x 1)) - psiMode P τ y) +
      ∫ u in (y 0)..(x 0), ∫ v in (y 1)..(x 1), psiMode_d2 P τ 0 1 (vec2 u v) := fun x y => by
    have hinner : ∀ u : ℝ, ∫ v in (y 1)..(x 1), psiMode_d2 P τ 0 1 (vec2 u v) =
        psiMode_d1 P τ 0 (vec2 u (x 1)) - psiMode_d1 P τ 0 (vec2 u (y 1)) := fun u => by
      have hc_v : Continuous (fun v : ℝ => psiMode_d2 P τ 0 1 (vec2 u v)) :=
        (hreg.2.2.1 0 1).comp (hvec_c.comp (continuous_const.prodMk continuous_id))
      exact intervalIntegral.integral_eq_sub_of_hasDerivAt (a := y 1) (b := x 1)
        (f := fun v => psiMode_d1 P τ 0 (vec2 u v)) (f' := fun v => psiMode_d2 P τ 0 1 (vec2 u v))
        (fun v _ => by simpa using hshift_c (psiMode_d1 P τ 0) (psiMode_d2 P τ 0 1) 1 (hreg.2.2.2.2.2.2 0 1) (vec2 u 0) v)
        (hc_v.intervalIntegrable _ _)
    simp_rw [hinner]
    have hc1 : Continuous (fun u => psiMode_d1 P τ 0 (vec2 u (x 1))) := (hreg.2.1 0).comp (hvec_c.comp (continuous_id.prodMk continuous_const))
    have hc2 : Continuous (fun u => psiMode_d1 P τ 0 (vec2 u (y 1))) := (hreg.2.1 0).comp (hvec_c.comp (continuous_id.prodMk continuous_const))
    rw [intervalIntegral.integral_sub (hc1.intervalIntegrable _ _) (hc2.intervalIntegrable _ _)]
    have hf1 := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := y 0) (b := x 0)
      (f := fun u => psiMode P τ (vec2 u (x 1))) (f' := fun u => psiMode_d1 P τ 0 (vec2 u (x 1)))
      (fun u _ => by simpa using hshift_c (psiMode P τ) (psiMode_d1 P τ 0) 0 (hreg.2.2.2.2.2.1 0) (vec2 0 (x 1)) u)
      (hc1.intervalIntegrable _ _)
    have hf2 := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := y 0) (b := x 0)
      (f := fun u => psiMode P τ (vec2 u (y 1))) (f' := fun u => psiMode_d1 P τ 0 (vec2 u (y 1)))
      (fun u _ => by simpa using hshift_c (psiMode P τ) (psiMode_d1 P τ 0) 0 (hreg.2.2.2.2.2.1 0) (vec2 0 (y 1)) u)
      (hc2.intervalIntegrable _ _)
    have hx_eq : vec2 (x 0) (x 1) = x := by ext i; fin_cases i <;> rfl
    have hy_eq : vec2 (y 0) (y 1) = y := by ext i; fin_cases i <;> rfl
    rw [hf1, hf2, hx_eq, hy_eq]; ring
  -- Helper: bound `|G y - G w| ≤ (2/5) * (W0 z + W1 z)` for `y, w ∈ squareBox q.center (1/5)` and `z ∈ squareBox q.center 1`
  have hG_osc : ∀ (q : UnitSquare) (y w z : Fin 2 → ℝ),
      y ∈ squareBox q.center (1 / 5) → w ∈ squareBox q.center (1 / 5) → z ∈ squareBox q.center 1 →
      |G y - G w| ≤ (2 / 5 : ℝ) * (W0 z + W1 z) := fun q y w z hy hw hz => by
    have hdy0 : |y 0 - w 0| ≤ 2 / 5 := by
      have h := abs_add_le (y 0 - q.center 0) (q.center 0 - w 0)
      rw [sub_add_sub_cancel, abs_sub_comm (q.center 0) (w 0)] at h; linarith only [h, hy.1, hw.1]
    have hdy1 : |y 1 - w 1| ≤ 2 / 5 := by
      have h := abs_add_le (y 1 - q.center 1) (q.center 1 - w 1)
      rw [sub_add_sub_cancel, abs_sub_comm (q.center 1) (w 1)] at h; linarith only [h, hy.2, hw.2]
    let γ : ℝ → Fin 2 → ℝ := fun s => (1 - s) • w + s • y
    have hγin : ∀ s ∈ Set.Icc (0 : ℝ) 1, γ s ∈ squareBox z 2 := fun s hs => by
      have h1s : |1 - s| = 1 - s := abs_of_nonneg (by linarith [hs.2])
      have hs' : |s| = s := abs_of_nonneg hs.1
      have h0 : |γ s 0 - q.center 0| ≤ 1 / 5 := by
        have heq : γ s 0 - q.center 0 = (1 - s) * (w 0 - q.center 0) + s * (y 0 - q.center 0) := by simp [γ]; ring
        rw [heq]; have htri := abs_add_le ((1 - s) * (w 0 - q.center 0)) (s * (y 0 - q.center 0))
        rw [abs_mul, abs_mul, h1s, hs'] at htri
        nlinarith only [htri, hw.1, hy.1, hs.1, hs.2]
      have h1 : |γ s 1 - q.center 1| ≤ 1 / 5 := by
        have heq : γ s 1 - q.center 1 = (1 - s) * (w 1 - q.center 1) + s * (y 1 - q.center 1) := by simp [γ]; ring
        rw [heq]; have htri := abs_add_le ((1 - s) * (w 1 - q.center 1)) (s * (y 1 - q.center 1))
        rw [abs_mul, abs_mul, h1s, hs'] at htri
        nlinarith only [htri, hw.2, hy.2, hs.1, hs.2]
      exact ⟨by have h := abs_add_le (γ s 0 - q.center 0) (q.center 0 - z 0)
                rw [sub_add_sub_cancel, abs_sub_comm (q.center 0) (z 0)] at h; linarith only [h, h0, hz.1],
             by have h := abs_add_le (γ s 1 - q.center 1) (q.center 1 - z 1)
                rw [sub_add_sub_cancel, abs_sub_comm (q.center 1) (z 1)] at h; linarith only [h, h1, hz.2]⟩
    have hfd_G := fun p => hasFDerivAt_fin2_of_partials (hd1c 0) (hd1c 1)
      (hasDerivAt_vec2_fst (hGd1 0)) (hasDerivAt_vec2_snd (hGd1 1)) p
    have hd_comp : ∀ s, HasDerivAt (fun r => G (γ r)) ((y 0 - w 0) * d1 0 (γ s) + (y 1 - w 1) * d1 1 (γ s)) s := fun s => by
      have hγd : HasDerivAt γ (y - w) s :=
        (((hasDerivAt_const s (1 : ℝ)).sub (hasDerivAt_id s)).smul_const w |>.add ((hasDerivAt_id s).smul_const y)).congr_deriv (by ext i; simp; ring)
      exact ((hfd_G (γ s)).comp_hasDerivAt s hγd).congr_deriv (by simp [add_apply, smul_apply, Pi.sub_apply]; ring)
    have hγc : Continuous γ := ((continuous_const.sub continuous_id).smul continuous_const).add (continuous_id.smul continuous_const)
    have hc_d : Continuous (fun s => (y 0 - w 0) * d1 0 (γ s) + (y 1 - w 1) * d1 1 (γ s)) :=
      (continuous_const.mul ((hd1c 0).comp hγc)).add (continuous_const.mul ((hd1c 1).comp hγc))
    have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := (0 : ℝ)) (b := 1) (fun s _ => hd_comp s) (hc_d.intervalIntegrable 0 1)
    have hγ0 : γ 0 = w := by ext i; simp [γ]
    have hγ1 : γ 1 = y := by ext i; simp [γ]
    rw [hγ0, hγ1] at hftc; rw [← hftc]
    have hbd := abs_intervalIntegral_le_of_abs_le (hc_d.intervalIntegrable 0 1)
      ((continuous_const (y := (2 / 5 : ℝ) * (W0 z + W1 z))).intervalIntegrable 0 1) fun s hs => by
      rw [Set.uIcc_of_le zero_le_one] at hs
      have hm := hWdom z (γ s) (hγin s hs)
      have htri := abs_add_le ((y 0 - w 0) * d1 0 (γ s)) ((y 1 - w 1) * d1 1 (γ s))
      rw [abs_mul, abs_mul] at htri
      have ha := mul_le_mul hdy0 hm.1 (abs_nonneg _) (by norm_num)
      have hb := mul_le_mul hdy1 hm.2 (abs_nonneg _) (by norm_num)
      linarith only [htri, ha, hb]
    rw [intervalIntegral.integral_const, sub_zero, one_smul, abs_of_nonneg (mul_nonneg (by norm_num) (add_nonneg (hW0nn z) (hW1nn z)))] at hbd
    exact hbd
  -- Per-tile split into mixed term + pure x0 term + pure x1 term
  let strip0 : UnitSquare → Set (Fin 2 → ℝ) := fun q =>
    {z : Fin 2 → ℝ | |z 0 - q.center 0| ≤ 1 ∧ |z 1 - q.center 1| ≤ 1 / 5}
  let strip1 : UnitSquare → Set (Fin 2 → ℝ) := fun q =>
    {z : Fin 2 → ℝ | |z 0 - q.center 0| ≤ 1 / 5 ∧ |z 1 - q.center 1| ≤ 1}
  have hstrip0_m : ∀ q, MeasurableSet (strip0 q) := fun q =>
    (isClosed_le ((continuous_apply 0).sub continuous_const).abs continuous_const).measurableSet.inter
      (isClosed_le ((continuous_apply 1).sub continuous_const).abs continuous_const).measurableSet
  have hstrip1_m : ∀ q, MeasurableSet (strip1 q) := fun q =>
    (isClosed_le ((continuous_apply 0).sub continuous_const).abs continuous_const).measurableSet.inter
      (isClosed_le ((continuous_apply 1).sub continuous_const).abs continuous_const).measurableSet
  have hstrip0_sub : ∀ q, strip0 q ⊆ squareBox q.center 1 := fun q z hz => ⟨hz.1, hz.2.trans (by norm_num)⟩
  have hstrip1_sub : ∀ q, strip1 q ⊆ squareBox q.center 1 := fun q z hz => ⟨hz.1.trans (by norm_num), hz.2⟩
  have hstrip0_vol : ∀ q, volume (strip0 q) = ENNReal.ofReal (4 / 5) := fun q => by
    have heq : strip0 q = Set.pi Set.univ fun i : Fin 2 =>
        if i = 0 then Set.Icc (q.center 0 - 1) (q.center 0 + 1) else Set.Icc (q.center 1 - 1 / 5) (q.center 1 + 1 / 5) := by
      ext z; simp only [strip0, Set.mem_ofPred_eq, Set.mem_univ_pi]
      constructor
      · rintro ⟨h0, h1⟩ i; fin_cases i
        · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte, Set.mem_Icc]; rcases abs_le.mp h0 with ⟨a, b⟩; exact ⟨by linarith, by linarith⟩
        · simp only [Fin.mk_one, Fin.isValue, one_ne_zero, ↓reduceIte, Set.mem_Icc]; rcases abs_le.mp h1 with ⟨a, b⟩; exact ⟨by linarith, by linarith⟩
      · intro h; have h0 := h 0; have h1 := h 1; simp only [↓reduceIte, Fin.reduceEq, Set.mem_Icc] at h0 h1
        exact ⟨abs_le.mpr ⟨by linarith [h0.1], by linarith [h0.2]⟩, abs_le.mpr ⟨by linarith [h1.1], by linarith [h1.2]⟩⟩
    rw [heq, MeasureTheory.volume_pi_pi, Fin.prod_univ_two]; simp only [↓reduceIte, Fin.reduceEq, Real.volume_Icc]
    rw [← ENNReal.ofReal_mul (by linarith)]; congr 1; ring
  have hstrip1_vol : ∀ q, volume (strip1 q) = ENNReal.ofReal (4 / 5) := fun q => by
    have heq : strip1 q = Set.pi Set.univ fun i : Fin 2 =>
        if i = 0 then Set.Icc (q.center 0 - 1 / 5) (q.center 0 + 1 / 5) else Set.Icc (q.center 1 - 1) (q.center 1 + 1) := by
      ext z; simp only [strip1, Set.mem_ofPred_eq, Set.mem_univ_pi]
      constructor
      · rintro ⟨h0, h1⟩ i; fin_cases i
        · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte, Set.mem_Icc]; rcases abs_le.mp h0 with ⟨a, b⟩; exact ⟨by linarith, by linarith⟩
        · simp only [Fin.mk_one, Fin.isValue, one_ne_zero, ↓reduceIte, Set.mem_Icc]; rcases abs_le.mp h1 with ⟨a, b⟩; exact ⟨by linarith, by linarith⟩
      · intro h; have h0 := h 0; have h1 := h 1; simp only [↓reduceIte, Fin.reduceEq, Set.mem_Icc] at h0 h1
        exact ⟨abs_le.mpr ⟨by linarith [h0.1], by linarith [h0.2]⟩, abs_le.mpr ⟨by linarith [h1.1], by linarith [h1.2]⟩⟩
    rw [heq, MeasureTheory.volume_pi_pi, Fin.prod_univ_two]; simp only [↓reduceIte, Fin.reduceEq, Real.volume_Icc]
    rw [← ENNReal.ofReal_mul (by linarith)]; congr 1; ring
  let G_B : UnitSquare → ℝ := fun q => (25 / 4 : ℝ) * ∫ w in squareBox q.center (1 / 5), G w
  have hGB_bounds : ∀ q, 0 ≤ G_B q ∧ G_B q ≤ 1 ∧ G_B q ≤ (25 / 4 : ℝ) * ∫ w in q.openRegion, G w := fun q => by
    have hB_sub : squareBox q.center (1 / 5) ⊆ q.openRegion := (squareBox_oneFifth_subset_innerBox q).trans q.innerBox_props.2.1
    have hvol : (volume (squareBox q.center (1 / 5))).toReal = 4 / 25 := by
      rw [squareBox_volume q.center (by norm_num), ENNReal.toReal_ofReal (by norm_num)]; norm_num
    refine ⟨mul_nonneg (by norm_num) (setIntegral_nonneg (squareBox_measurableSet _ _) fun _ _ => (hGr _).1), ?_, ?_⟩
    · have h1 : ∫ w in squareBox q.center (1 / 5), G w ≤ 4 / 25 := by
        calc ∫ w in squareBox q.center (1 / 5), G w ≤ ∫ _w in squareBox q.center (1 / 5), (1 : ℝ) :=
              setIntegral_mono_on (hGc.continuousOn.integrableOn_compact (squareBox_isCompact _ _))
                (integrableOn_const (by rw [squareBox_volume _ (by norm_num)]; exact ENNReal.ofReal_ne_top))
                (squareBox_measurableSet _ _) fun w _ => (hGr w).2
          _ = 4 / 25 := by rw [setIntegral_const, Measure.real, hvol, smul_eq_mul, mul_one]
      dsimp only [G_B]; linarith only [h1]
    · dsimp only [G_B]
      refine mul_le_mul_of_nonneg_left (setIntegral_mono_set
        ((hGc.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
        (Eventually.of_forall fun _ => (hGr _).1) (Eventually.of_forall hB_sub)) (by norm_num)
  have hG_le_avg_osc : ∀ (q : UnitSquare) (y z : Fin 2 → ℝ),
      y ∈ squareBox q.center (1 / 5) → z ∈ squareBox q.center 1 →
      G y ≤ G_B q + (2 / 5 : ℝ) * (W0 z + W1 z) := fun q y z hy hz => by
    have hvol : (volume (squareBox q.center (1 / 5))).toReal = 4 / 25 := by
      rw [squareBox_volume q.center (by norm_num), ENNReal.toReal_ofReal (by norm_num)]; norm_num
    have hiG : IntegrableOn G (squareBox q.center (1 / 5)) volume :=
      hGc.continuousOn.integrableOn_compact (squareBox_isCompact _ _)
    have hiC : IntegrableOn (fun _ : Fin 2 → ℝ => (2 / 5 : ℝ) * (W0 z + W1 z)) (squareBox q.center (1 / 5)) volume :=
      integrableOn_const (by rw [squareBox_volume _ (by norm_num)]; exact ENNReal.ofReal_ne_top)
    have hiGC : IntegrableOn (fun w => G w + (2 / 5 : ℝ) * (W0 z + W1 z)) (squareBox q.center (1 / 5)) volume := hiG.add hiC
    have h1 : ∫ w in squareBox q.center (1 / 5), G y ≤
        ∫ w in squareBox q.center (1 / 5), (G w + (2 / 5 : ℝ) * (W0 z + W1 z)) :=
      setIntegral_mono_on (integrableOn_const (by rw [squareBox_volume _ (by norm_num)]; exact ENNReal.ofReal_ne_top))
        hiGC (squareBox_measurableSet _ _) fun w hw => by
        have hosc := hG_osc q y w z hy hw hz
        have := le_abs_self (G y - G w); linarith only [this, hosc]
    rw [integral_add hiG hiC,
      setIntegral_const, setIntegral_const, Measure.real, hvol, smul_eq_mul, smul_eq_mul] at h1
    dsimp only [G_B]; linarith only [h1]
  -- Bound each tile's Term 4B by: mixed + 10 * sinTilt * ∫_{strip0} (G_B + 2/5 (W0+W1)) ‖ψ0‖ + 10 * sinTilt * ∫_{strip1} (G_B + 2/5 (W0+W1)) ‖ψ1‖
  have htile_4B : ∀ q ∈ P.squares,
      ‖(25 / 4 : ℂ) * ∫ x in q.openRegion,
          (∫ y in squareBox q.center (1 / 5), (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) *
          Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)‖ ≤
      (∫ z in squareBox q.center 1, ‖psiMode_d2 P τ 0 1 z‖) +
      (10 * sinTilt q.angle * ∫ z in strip0 q,
        (if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 z + W1 z)) * ‖psiMode_d1 P τ 0 z‖) +
      (10 * sinTilt q.angle * ∫ z in strip1 q,
        (if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 z + W1 z)) * ‖psiMode_d1 P τ 1 z‖) := by
    intro q _
    let B := squareBox q.center (1 / 5)
    have hBm : MeasurableSet B := squareBox_measurableSet _ _
    have hBc : IsCompact B := squareBox_isCompact _ _
    have hvolB : (volume B).toReal = 4 / 25 := by rw [squareBox_volume _ (by norm_num), ENNReal.toReal_ofReal (by norm_num)]; norm_num
    let e : (Fin 2 → ℝ) → ℂ := fun x => Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)
    have hec : Continuous e := Complex.continuous_exp.comp
      ((continuous_const.mul (Complex.continuous_ofReal.comp ((continuous_apply 0).add (continuous_apply 1)))).mul continuous_const)
    have hen : ∀ x, ‖e x‖ = 1 := fun x => by
      dsimp only [e]
      rw [show (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I : ℂ) = ((2 * Real.pi * (x 0 + x 1) : ℝ) : ℂ) * Complex.I by push_cast; ring,
        Complex.norm_exp_ofReal_mul_I]
    -- Fubini swap `∫_{x ∈ Q} (∫_{y ∈ B} G y * (ψ x - ψ y) dy) * e x dx = ∫_{y ∈ B} G y * (∫_{x ∈ Q} (ψ x - ψ y) * e x dx) dy`
    have hprod_xy : Integrable (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => (G p.2 : ℂ) * (psiMode P τ p.1 - psiMode P τ p.2) * e p.1)
        ((volume.restrict q.openRegion).prod (volume.restrict B)) := by
      rw [Measure.prod_restrict]
      have hcont : Continuous (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => (G p.2 : ℂ) * (psiMode P τ p.1 - psiMode P τ p.2) * e p.1) :=
        ((Complex.continuous_ofReal.comp (hGc.comp continuous_snd)).mul
          ((hreg.1.comp continuous_fst).sub (hreg.1.comp continuous_snd))).mul (hec.comp continuous_fst)
      exact (hcont.continuousOn.integrableOn_compact (q.closedRegion_isCompact.prod hBc)).mono_set
        (Set.prod_mono q.openRegion_subset_closedRegion Subset.rfl)
    have hswap : ∫ x in q.openRegion, (∫ y in B, (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x =
        ∫ y in B, (G y : ℂ) * ∫ x in q.openRegion, (psiMode P τ x - psiMode P τ y) * e x := by
      have h1 : (fun x => (∫ y in B, (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x) =
          fun x => ∫ y in B, (G y : ℂ) * (psiMode P τ x - psiMode P τ y) * e x := funext fun x => (integral_mul_const _ _).symm
      rw [h1, integral_integral_swap hprod_xy]
      refine setIntegral_congr_fun hBm fun y _ => ?_
      rw [← integral_const_mul]; refine setIntegral_congr_fun q.openRegion_measurableSet fun x _ => by ring
    rw [hswap, norm_mul, show ‖(25 / 4 : ℂ)‖ = 25 / 4 by norm_num]
    -- Split inner `x`-integral for each `y ∈ B` using `hrect_psi`
    have hinner_bd : ∀ y ∈ B, ‖∫ x in q.openRegion, (psiMode P τ x - psiMode P τ y) * e x‖ ≤
        (∫ z in squareBox q.center 1, ‖psiMode_d2 P τ 0 1 z‖) +
        (4 * sinTilt q.angle * ∫ u in Set.Icc (q.center 0 - 1) (q.center 0 + 1), ‖psiMode_d1 P τ 0 (vec2 u (y 1))‖) +
        (4 * sinTilt q.angle * ∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), ‖psiMode_d1 P τ 1 (vec2 (y 0) v)‖) := fun y hy => by
      let f0 : (Fin 2 → ℝ) → ℂ := fun x => (psiMode P τ (vec2 (x 0) (y 1)) - psiMode P τ y) * e x
      let f1 : (Fin 2 → ℝ) → ℂ := fun x => (psiMode P τ (vec2 (y 0) (x 1)) - psiMode P τ y) * e x
      let fM : (Fin 2 → ℝ) → ℂ := fun x => (∫ u in (y 0)..(x 0), ∫ v in (y 1)..(x 1), psiMode_d2 P τ 0 1 (vec2 u v)) * e x
      have hsp_x : ∀ x, (psiMode P τ x - psiMode P τ y) * e x = f0 x + f1 x + fM x := fun x => by
        dsimp only [f0, f1, fM]; rw [hrect_psi x y]; ring
      have hc0 : Continuous (fun x : Fin 2 → ℝ => psiMode P τ (vec2 (x 0) (y 1))) :=
        hreg.1.comp (continuous_pi fun i => by fin_cases i; exact continuous_apply 0; exact continuous_const)
      have hc1 : Continuous (fun x : Fin 2 → ℝ => psiMode P τ (vec2 (y 0) (x 1))) :=
        hreg.1.comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_apply 1)
      have hf0_i : IntegrableOn f0 q.openRegion volume :=
        (((hc0.sub continuous_const).mul hec).continuousOn.integrableOn_compact
          q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
      have hf1_i : IntegrableOn f1 q.openRegion volume :=
        (((hc1.sub continuous_const).mul hec).continuousOn.integrableOn_compact
          q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
      have htot_i : IntegrableOn (fun x => (psiMode P τ x - psiMode P τ y) * e x) q.openRegion volume :=
        (((hreg.1.sub continuous_const).mul hec).continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
      have hf01_i : IntegrableOn (fun x => f0 x + f1 x) q.openRegion volume := hf0_i.add hf1_i
      have hfM_i : IntegrableOn fM q.openRegion volume := by
        have hrew : fM = fun x => (psiMode P τ x - psiMode P τ y) * e x - (f0 x + f1 x) := funext fun x => by
          have := hsp_x x; linear_combination -this
        rw [hrew]; exact htot_i.sub hf01_i
      rw [setIntegral_congr_fun q.openRegion_measurableSet fun x _ => hsp_x x,
        integral_add hf01_i hfM_i, integral_add hf0_i hf1_i]
      -- Bound `‖∫_Q fM‖`
      have hM_bd : ‖∫ x in q.openRegion, fM x‖ ≤ ∫ z in squareBox q.center 1, ‖psiMode_d2 P τ 0 1 z‖ := by
        have hptM : ∀ x ∈ q.openRegion, ‖fM x‖ ≤ ∫ z in squareBox q.center 1, ‖psiMode_d2 P τ 0 1 z‖ := fun x hx => by
          dsimp only [fM]; rw [norm_mul, hen, mul_one]
          have hxb : |x 0 - q.center 0| ≤ 1 ∧ |x 1 - q.center 1| ≤ 1 := by
            have hb := q.openRegion_subset_ball hx; unfold normSq2 at hb; simp only [Pi.sub_apply] at hb
            exact ⟨by have hsq : |x 0 - q.center 0| ^ 2 ≤ 1 := by rw [sq_abs]; nlinarith only [hb, sq_nonneg (x 1 - q.center 1)]
                      nlinarith only [hsq, abs_nonneg (x 0 - q.center 0)],
                   by have hsq : |x 1 - q.center 1| ^ 2 ≤ 1 := by rw [sq_abs]; nlinarith only [hb, sq_nonneg (x 0 - q.center 0)]
                      nlinarith only [hsq, abs_nonneg (x 1 - q.center 1)]⟩
          have hsub0 : Set.uIcc (y 0) (x 0) ⊆ Set.Icc (q.center 0 - 1) (q.center 0 + 1) := fun u hu => by
            rcases abs_le.mp hy.1 with ⟨a1, a2⟩; rcases abs_le.mp hxb.1 with ⟨b1, b2⟩
            rcases le_total (y 0) (x 0) with h | h <;> [rw [Set.uIcc_of_le h] at hu; rw [Set.uIcc_of_ge h] at hu] <;>
              exact ⟨by linarith [hu.1, a1, b1], by linarith [hu.2, a2, b2]⟩
          have hsub1 : Set.uIcc (y 1) (x 1) ⊆ Set.Icc (q.center 1 - 1) (q.center 1 + 1) := fun v hv => by
            rcases abs_le.mp hy.2 with ⟨a1, a2⟩; rcases abs_le.mp hxb.2 with ⟨b1, b2⟩
            rcases le_total (y 1) (x 1) with h | h <;> [rw [Set.uIcc_of_le h] at hv; rw [Set.uIcc_of_ge h] at hv] <;>
              exact ⟨by linarith [hv.1, a1, b1], by linarith [hv.2, a2, b2]⟩
          have hbd_in : ∀ u : ℝ, ‖∫ v in (y 1)..(x 1), psiMode_d2 P τ 0 1 (vec2 u v)‖ ≤
              ∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), ‖psiMode_d2 P τ 0 1 (vec2 u v)‖ := fun u => by
            have h1 := intervalIntegral.norm_integral_le_integral_norm_uIoc (μ := volume) (f := fun v => psiMode_d2 P τ 0 1 (vec2 u v)) (a := y 1) (b := x 1)
            have hi : IntegrableOn (fun v : ℝ => ‖psiMode_d2 P τ 0 1 (vec2 u v)‖)
                (Set.Icc (q.center 1 - 1) (q.center 1 + 1)) volume :=
              ((hreg.2.2.1 0 1).comp (hvec_c.comp (continuous_const.prodMk continuous_id))).norm.integrableOn_Icc
            exact h1.trans (setIntegral_mono_set hi (Eventually.of_forall fun _ => norm_nonneg _)
              (Eventually.of_forall fun v hv => hsub1 (Set.uIoc_subset_uIcc hv)))
          have h1 := intervalIntegral.norm_integral_le_integral_norm_uIoc (μ := volume) (f := fun u => ∫ v in (y 1)..(x 1), psiMode_d2 P τ 0 1 (vec2 u v)) (a := y 0) (b := x 0)
          have hprod01 : Integrable (fun p : ℝ × ℝ => ‖psiMode_d2 P τ 0 1 (vec2 p.1 p.2)‖)
              ((volume.restrict (Set.Icc (q.center 0 - 1) (q.center 0 + 1))).prod (volume.restrict (Set.Icc (q.center 1 - 1) (q.center 1 + 1)))) := by
            rw [Measure.prod_restrict]; exact ((hreg.2.2.1 0 1).comp hvec_c).norm.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)
          have h2 : ∫ u in Set.uIoc (y 0) (x 0), ‖∫ v in (y 1)..(x 1), psiMode_d2 P τ 0 1 (vec2 u v)‖ ≤
              ∫ u in Set.Icc (q.center 0 - 1) (q.center 0 + 1), ∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), ‖psiMode_d2 P τ 0 1 (vec2 u v)‖ := by
            have hiu : IntegrableOn (fun u => ‖∫ v in (y 1)..(x 1), psiMode_d2 P τ 0 1 (vec2 u v)‖) (Set.uIoc (y 0) (x 0)) volume := by
              have hc_in : Continuous (fun u => psiMode_d1 P τ 0 (vec2 u (x 1)) - psiMode_d1 P τ 0 (vec2 u (y 1))) :=
                ((hreg.2.1 0).comp (hvec_c.comp (continuous_id.prodMk continuous_const))).sub
                  ((hreg.2.1 0).comp (hvec_c.comp (continuous_id.prodMk continuous_const)))
              have heq_in : (fun u => ‖∫ v in (y 1)..(x 1), psiMode_d2 P τ 0 1 (vec2 u v)‖) =
                  fun u => ‖psiMode_d1 P τ 0 (vec2 u (x 1)) - psiMode_d1 P τ 0 (vec2 u (y 1))‖ := funext fun u => by
                have hcv : Continuous (fun v : ℝ => psiMode_d2 P τ 0 1 (vec2 u v)) :=
                  (hreg.2.2.1 0 1).comp (hvec_c.comp (continuous_const.prodMk continuous_id))
                congr 1; exact intervalIntegral.integral_eq_sub_of_hasDerivAt (a := y 1) (b := x 1)
                  (f := fun v => psiMode_d1 P τ 0 (vec2 u v)) (f' := fun v => psiMode_d2 P τ 0 1 (vec2 u v))
                  (fun v _ => by simpa using hshift_c (psiMode_d1 P τ 0) (psiMode_d2 P τ 0 1) 1 (hreg.2.2.2.2.2.2 0 1) (vec2 u 0) v)
                  (hcv.intervalIntegrable _ _)
              rw [heq_in]; exact (hc_in.norm.continuousOn.integrableOn_compact isCompact_uIcc).mono_set Set.uIoc_subset_uIcc
            calc ∫ u in Set.uIoc (y 0) (x 0), ‖∫ v in (y 1)..(x 1), psiMode_d2 P τ 0 1 (vec2 u v)‖
                ≤ ∫ u in Set.uIoc (y 0) (x 0), ∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), ‖psiMode_d2 P τ 0 1 (vec2 u v)‖ :=
                  setIntegral_mono_on hiu (IntegrableOn.mono_set hprod01.integral_prod_left fun u hu => hsub0 (Set.uIoc_subset_uIcc hu)) measurableSet_uIoc fun u _ => hbd_in u
              _ ≤ ∫ u in Set.Icc (q.center 0 - 1) (q.center 0 + 1), ∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), ‖psiMode_d2 P τ 0 1 (vec2 u v)‖ :=
                  setIntegral_mono_set hprod01.integral_prod_left (Eventually.of_forall fun _ => setIntegral_nonneg measurableSet_Icc fun _ _ => norm_nonneg _)
                    (Eventually.of_forall fun u hu => hsub0 (Set.uIoc_subset_uIcc hu))
          have h3 : (∫ u in Set.Icc (q.center 0 - 1) (q.center 0 + 1), ∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), ‖psiMode_d2 P τ 0 1 (vec2 u v)‖) =
              ∫ z in squareBox q.center 1, ‖psiMode_d2 P τ 0 1 z‖ := by
            rw [← integral_prod _ hprod01, Measure.prod_restrict, ← Measure.volume_eq_prod]
            have hpre1 : fin2EquivProd ⁻¹' (Set.Icc (q.center 0 - 1) (q.center 0 + 1) ×ˢ Set.Icc (q.center 1 - 1) (q.center 1 + 1)) = squareBox q.center 1 := by
              ext z; simp only [Set.mem_preimage, Set.mem_prod, squareBox_eq_univ_pi, Set.mem_univ_pi, fin2EquivProd]
              exact ⟨fun ⟨a, b⟩ i => by fin_cases i; exact a; exact b, fun h => ⟨h 0, h 1⟩⟩
            rw [← fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
              (fun p : ℝ × ℝ => ‖psiMode_d2 P τ 0 1 (vec2 p.1 p.2)‖) _, hpre1]
            refine setIntegral_congr_fun (squareBox_measurableSet _ _) fun z _ => by rw [vec2_fin2EquivProd]
          exact h1.trans (h2.trans_eq h3)
        calc ‖∫ x in q.openRegion, fM x‖ ≤ ∫ x in q.openRegion, ‖fM x‖ := norm_integral_le_integral_norm _
          _ ≤ ∫ _x in q.openRegion, ∫ z in squareBox q.center 1, ‖psiMode_d2 P τ 0 1 z‖ :=
              setIntegral_mono_on hfM_i.norm (integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top))
                q.openRegion_measurableSet hptM
          _ = ∫ z in squareBox q.center 1, ‖psiMode_d2 P τ 0 1 z‖ := by
              rw [setIntegral_const, Measure.real, q.volume_openRegion, ENNReal.toReal_one, one_smul]
      -- Bound `‖∫_Q f0‖` via Fubini + `openRegion_osc_slice_le`
      have h0_bd : ‖∫ x in q.openRegion, f0 x‖ ≤
          4 * sinTilt q.angle * ∫ u in Set.Icc (q.center 0 - 1) (q.center 0 + 1), ‖psiMode_d1 P τ 0 (vec2 u (y 1))‖ := by
        have hosc := (openRegion_osc_slice_le q).2
        have hprod0 : Integrable (fun p : ℝ × ℝ => q.openRegion.indicator f0 (vec2 p.1 p.2)) volume := by
          have h := fin2EquivProd_measurePreserving.symm.integrable_comp_of_integrable (hf0_i.integrable_indicator q.openRegion_measurableSet)
          refine h.congr (Eventually.of_forall fun p => ?_)
          have heq : fin2EquivProd.symm p = vec2 p.1 p.2 := by ext i; fin_cases i <;> rfl
          rw [Function.comp_apply, heq]
        have hrew : ∫ x in q.openRegion, f0 x =
            ∫ x0 : ℝ, (psiMode P τ (vec2 x0 (y 1)) - psiMode P τ y) * Complex.exp (2 * Real.pi * (x0 : ℂ) * Complex.I) *
              ∫ x1 in vertSlice q x0, Complex.exp (2 * Real.pi * (x1 : ℂ) * Complex.I) := by
          rw [← integral_indicator q.openRegion_measurableSet]
          have heq1 : ∫ x : Fin 2 → ℝ, q.openRegion.indicator f0 (vec2 (fin2EquivProd x).1 (fin2EquivProd x).2) =
              ∫ x : Fin 2 → ℝ, q.openRegion.indicator f0 x :=
            integral_congr_ae (Eventually.of_forall fun x => by dsimp only; rw [vec2_fin2EquivProd])
          rw [← heq1, fin2EquivProd_measurePreserving.integral_comp' (g := fun p : ℝ × ℝ => q.openRegion.indicator f0 (vec2 p.1 p.2)),
            Measure.volume_eq_prod, integral_prod _ (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod0)]
          refine integral_congr_ae (Eventually.of_forall fun x0 => ?_)
          dsimp only
          rw [← integral_const_mul, ← integral_indicator ((openRegion_slice_props q).2.2.2.2.1 x0)]
          congr 1; funext x1
          by_cases hm : vec2 x0 x1 ∈ q.openRegion
          · rw [Set.indicator_of_mem hm, Set.indicator_of_mem (show x1 ∈ vertSlice q x0 from hm)]
            dsimp only [f0, e]
            rw [vec2_zero, vec2_one, mul_assoc _ (Complex.exp _) (Complex.exp _), ← Complex.exp_add]
            congr 2; push_cast; ring
          · rw [Set.indicator_of_notMem hm, Set.indicator_of_notMem (show x1 ∉ vertSlice q x0 from hm)]
        rw [hrew]
        have hdiff_le : ∀ x0 : ℝ, vertSlice q x0 ≠ ∅ →
            ‖psiMode P τ (vec2 x0 (y 1)) - psiMode P τ y‖ ≤
              ∫ u in Set.Icc (q.center 0 - 1) (q.center 0 + 1), ‖psiMode_d1 P τ 0 (vec2 u (y 1))‖ := fun x0 hne => by
          rcases Set.nonempty_iff_ne_empty.mpr hne with ⟨x1, hx1⟩
          have hb := q.openRegion_subset_ball hx1; unfold normSq2 at hb; simp only [Pi.sub_apply, vec2_zero, vec2_one] at hb
          have hx0 : |x0 - q.center 0| ≤ 1 := by
            have hsq : |x0 - q.center 0| ^ 2 ≤ 1 := by rw [sq_abs]; nlinarith only [hb, sq_nonneg (x1 - q.center 1)]
            nlinarith only [hsq, abs_nonneg (x0 - q.center 0)]
          have hy_eq : vec2 (y 0) (y 1) = y := by ext i; fin_cases i <;> rfl
          have hcu : Continuous (fun u : ℝ => psiMode_d1 P τ 0 (vec2 u (y 1))) :=
            (hreg.2.1 0).comp (hvec_c.comp (continuous_id.prodMk continuous_const))
          have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := y 0) (b := x0)
            (f := fun u => psiMode P τ (vec2 u (y 1))) (f' := fun u => psiMode_d1 P τ 0 (vec2 u (y 1)))
            (fun u _ => by simpa using hshift_c (psiMode P τ) (psiMode_d1 P τ 0) 0 (hreg.2.2.2.2.2.1 0) (vec2 0 (y 1)) u)
            (hcu.intervalIntegrable _ _)
          rw [hy_eq] at hftc; rw [← hftc]
          have h1 := intervalIntegral.norm_integral_le_integral_norm_uIoc (μ := volume) (f := fun u => psiMode_d1 P τ 0 (vec2 u (y 1))) (a := y 0) (b := x0)
          have hsub : Set.uIoc (y 0) x0 ⊆ Set.Icc (q.center 0 - 1) (q.center 0 + 1) := fun u hu => by
            have hu' := Set.uIoc_subset_uIcc hu
            rcases abs_le.mp hy.1 with ⟨a1, a2⟩; rcases abs_le.mp hx0 with ⟨b1, b2⟩
            rcases le_total (y 0) x0 with h | h <;> [rw [Set.uIcc_of_le h] at hu'; rw [Set.uIcc_of_ge h] at hu'] <;>
              exact ⟨by linarith [hu'.1, a1, b1], by linarith [hu'.2, a2, b2]⟩
          exact h1.trans (setIntegral_mono_set
            hcu.norm.integrableOn_Icc
            (Eventually.of_forall fun _ => norm_nonneg _) (Eventually.of_forall hsub))
        have hcexp_n : ∀ t : ℝ, ‖Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I)‖ = 1 := fun t => by
          rw [show (2 * Real.pi * (t : ℂ) * Complex.I : ℂ) = ((2 * Real.pi * t : ℝ) : ℂ) * Complex.I by push_cast; ring,
            Complex.norm_exp_ofReal_mul_I]
        have hi_out : Integrable (fun x0 : ℝ => ‖(psiMode P τ (vec2 x0 (y 1)) - psiMode P τ y) * Complex.exp (2 * Real.pi * (x0 : ℂ) * Complex.I) *
            ∫ x1 in vertSlice q x0, Complex.exp (2 * Real.pi * (x1 : ℂ) * Complex.I)‖) volume := by
          have hi_L := (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod0).integral_prod_left.norm
          refine hi_L.congr (Eventually.of_forall fun x0 => ?_)
          dsimp only; congr 1
          rw [← integral_const_mul, ← integral_indicator ((openRegion_slice_props q).2.2.2.2.1 x0)]
          congr 1; funext x1
          by_cases hm : vec2 x0 x1 ∈ q.openRegion
          · rw [Set.indicator_of_mem hm, Set.indicator_of_mem (show x1 ∈ vertSlice q x0 from hm)]
            dsimp only [f0, e]
            rw [vec2_zero, vec2_one, mul_assoc _ (Complex.exp _) (Complex.exp _), ← Complex.exp_add]
            congr 2; push_cast; ring
          · rw [Set.indicator_of_notMem hm, Set.indicator_of_notMem (show x1 ∉ vertSlice q x0 from hm)]
        calc ‖∫ x0 : ℝ, _‖ ≤ ∫ x0 : ℝ, ‖_‖ := norm_integral_le_integral_norm _
          _ ≤ ∫ x0 : ℝ, (∫ u in Set.Icc (q.center 0 - 1) (q.center 0 + 1), ‖psiMode_d1 P τ 0 (vec2 u (y 1))‖) *
                ‖∫ x1 in vertSlice q x0, Complex.exp (2 * Real.pi * (x1 : ℂ) * Complex.I)‖ := by
              refine integral_mono hi_out (hosc.1.const_mul _) fun x0 => ?_
              by_cases hemp : vertSlice q x0 = ∅
              · rw [hemp, Measure.restrict_empty, integral_zero_measure, mul_zero, norm_zero, mul_zero]
              · rw [norm_mul, norm_mul, hcexp_n, mul_one]
                exact mul_le_mul_of_nonneg_right (hdiff_le x0 hemp) (norm_nonneg _)
          _ = (∫ u in Set.Icc (q.center 0 - 1) (q.center 0 + 1), ‖psiMode_d1 P τ 0 (vec2 u (y 1))‖) *
                ∫ x0 : ℝ, ‖∫ x1 in vertSlice q x0, Complex.exp (2 * Real.pi * (x1 : ℂ) * Complex.I)‖ := integral_const_mul _ _
          _ ≤ 4 * sinTilt q.angle * ∫ u in Set.Icc (q.center 0 - 1) (q.center 0 + 1), ‖psiMode_d1 P τ 0 (vec2 u (y 1))‖ := by
              rw [mul_comm]; exact mul_le_mul_of_nonneg_right hosc.2 (setIntegral_nonneg measurableSet_Icc fun _ _ => norm_nonneg _)
      -- Bound `‖∫_Q f1‖` symmetrically via `horizSlice` + `openRegion_osc_slice_le`
      have h1_bd : ‖∫ x in q.openRegion, f1 x‖ ≤
          4 * sinTilt q.angle * ∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), ‖psiMode_d1 P τ 1 (vec2 (y 0) v)‖ := by
        have hosc := (openRegion_osc_slice_le q).1
        have hprod1 : Integrable (fun p : ℝ × ℝ => q.openRegion.indicator f1 (vec2 p.1 p.2)) volume := by
          have h := fin2EquivProd_measurePreserving.symm.integrable_comp_of_integrable (hf1_i.integrable_indicator q.openRegion_measurableSet)
          refine h.congr (Eventually.of_forall fun p => ?_)
          have heq : fin2EquivProd.symm p = vec2 p.1 p.2 := by ext i; fin_cases i <;> rfl
          rw [Function.comp_apply, heq]
        have hrew : ∫ x in q.openRegion, f1 x =
            ∫ x1 : ℝ, (psiMode P τ (vec2 (y 0) x1) - psiMode P τ y) * Complex.exp (2 * Real.pi * (x1 : ℂ) * Complex.I) *
              ∫ x0 in horizSlice q x1, Complex.exp (2 * Real.pi * (x0 : ℂ) * Complex.I) := by
          rw [← integral_indicator q.openRegion_measurableSet]
          have heq1 : ∫ x : Fin 2 → ℝ, q.openRegion.indicator f1 (vec2 (fin2EquivProd x).1 (fin2EquivProd x).2) =
              ∫ x : Fin 2 → ℝ, q.openRegion.indicator f1 x :=
            integral_congr_ae (Eventually.of_forall fun x => by dsimp only; rw [vec2_fin2EquivProd])
          rw [← heq1, fin2EquivProd_measurePreserving.integral_comp' (g := fun p : ℝ × ℝ => q.openRegion.indicator f1 (vec2 p.1 p.2)),
            Measure.volume_eq_prod, integral_prod_symm _ (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod1)]
          refine integral_congr_ae (Eventually.of_forall fun x1 => ?_)
          dsimp only
          rw [← integral_const_mul, ← integral_indicator ((openRegion_slice_props q).1 x1)]
          congr 1; funext x0
          by_cases hm : vec2 x0 x1 ∈ q.openRegion
          · rw [Set.indicator_of_mem hm, Set.indicator_of_mem (show x0 ∈ horizSlice q x1 from hm)]
            dsimp only [f1, e]
            rw [vec2_zero, vec2_one, mul_assoc _ (Complex.exp _) (Complex.exp _), ← Complex.exp_add]
            congr 2; push_cast; ring
          · rw [Set.indicator_of_notMem hm, Set.indicator_of_notMem (show x0 ∉ horizSlice q x1 from hm)]
        rw [hrew]
        have hdiff_le : ∀ x1 : ℝ, horizSlice q x1 ≠ ∅ →
            ‖psiMode P τ (vec2 (y 0) x1) - psiMode P τ y‖ ≤
              ∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), ‖psiMode_d1 P τ 1 (vec2 (y 0) v)‖ := fun x1 hne => by
          rcases Set.nonempty_iff_ne_empty.mpr hne with ⟨x0, hx0⟩
          have hb := q.openRegion_subset_ball hx0; unfold normSq2 at hb; simp only [Pi.sub_apply, vec2_zero, vec2_one] at hb
          have hx1 : |x1 - q.center 1| ≤ 1 := by
            have hsq : |x1 - q.center 1| ^ 2 ≤ 1 := by rw [sq_abs]; nlinarith only [hb, sq_nonneg (x0 - q.center 0)]
            nlinarith only [hsq, abs_nonneg (x1 - q.center 1)]
          have hy_eq : vec2 (y 0) (y 1) = y := by ext i; fin_cases i <;> rfl
          have hcv : Continuous (fun v : ℝ => psiMode_d1 P τ 1 (vec2 (y 0) v)) :=
            (hreg.2.1 1).comp (hvec_c.comp (continuous_const.prodMk continuous_id))
          have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (a := y 1) (b := x1)
            (f := fun v => psiMode P τ (vec2 (y 0) v)) (f' := fun v => psiMode_d1 P τ 1 (vec2 (y 0) v))
            (fun v _ => by simpa using hshift_c (psiMode P τ) (psiMode_d1 P τ 1) 1 (hreg.2.2.2.2.2.1 1) (vec2 (y 0) 0) v)
            (hcv.intervalIntegrable _ _)
          rw [hy_eq] at hftc; rw [← hftc]
          have h1 := intervalIntegral.norm_integral_le_integral_norm_uIoc (μ := volume) (f := fun v => psiMode_d1 P τ 1 (vec2 (y 0) v)) (a := y 1) (b := x1)
          have hsub : Set.uIoc (y 1) x1 ⊆ Set.Icc (q.center 1 - 1) (q.center 1 + 1) := fun v hv => by
            have hv' := Set.uIoc_subset_uIcc hv
            rcases abs_le.mp hy.2 with ⟨a1, a2⟩; rcases abs_le.mp hx1 with ⟨b1, b2⟩
            rcases le_total (y 1) x1 with h | h <;> [rw [Set.uIcc_of_le h] at hv'; rw [Set.uIcc_of_ge h] at hv'] <;>
              exact ⟨by linarith [hv'.1, a1, b1], by linarith [hv'.2, a2, b2]⟩
          exact h1.trans (setIntegral_mono_set
            hcv.norm.integrableOn_Icc
            (Eventually.of_forall fun _ => norm_nonneg _) (Eventually.of_forall hsub))
        have hcexp_n : ∀ t : ℝ, ‖Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I)‖ = 1 := fun t => by
          rw [show (2 * Real.pi * (t : ℂ) * Complex.I : ℂ) = ((2 * Real.pi * t : ℝ) : ℂ) * Complex.I by push_cast; ring,
            Complex.norm_exp_ofReal_mul_I]
        have hi_out : Integrable (fun x1 : ℝ => ‖(psiMode P τ (vec2 (y 0) x1) - psiMode P τ y) * Complex.exp (2 * Real.pi * (x1 : ℂ) * Complex.I) *
            ∫ x0 in horizSlice q x1, Complex.exp (2 * Real.pi * (x0 : ℂ) * Complex.I)‖) volume := by
          have hi_L := (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod1).integral_prod_right.norm
          refine hi_L.congr (Eventually.of_forall fun x1 => ?_)
          dsimp only; congr 1
          rw [← integral_const_mul, ← integral_indicator ((openRegion_slice_props q).1 x1)]
          congr 1; funext x0
          by_cases hm : vec2 x0 x1 ∈ q.openRegion
          · rw [Set.indicator_of_mem hm, Set.indicator_of_mem (show x0 ∈ horizSlice q x1 from hm)]
            dsimp only [f1, e]
            rw [vec2_zero, vec2_one, mul_assoc _ (Complex.exp _) (Complex.exp _), ← Complex.exp_add]
            congr 2; push_cast; ring
          · rw [Set.indicator_of_notMem hm, Set.indicator_of_notMem (show x0 ∉ horizSlice q x1 from hm)]
        calc ‖∫ x1 : ℝ, _‖ ≤ ∫ x1 : ℝ, ‖_‖ := norm_integral_le_integral_norm _
          _ ≤ ∫ x1 : ℝ, (∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), ‖psiMode_d1 P τ 1 (vec2 (y 0) v)‖) *
                ‖∫ x0 in horizSlice q x1, Complex.exp (2 * Real.pi * (x0 : ℂ) * Complex.I)‖ := by
              refine integral_mono hi_out (hosc.1.const_mul _) fun x1 => ?_
              by_cases hemp : horizSlice q x1 = ∅
              · rw [hemp, Measure.restrict_empty, integral_zero_measure, mul_zero, norm_zero, mul_zero]
              · rw [norm_mul, norm_mul, hcexp_n, mul_one]
                exact mul_le_mul_of_nonneg_right (hdiff_le x1 hemp) (norm_nonneg _)
          _ = (∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), ‖psiMode_d1 P τ 1 (vec2 (y 0) v)‖) *
                ∫ x1 : ℝ, ‖∫ x0 in horizSlice q x1, Complex.exp (2 * Real.pi * (x0 : ℂ) * Complex.I)‖ := integral_const_mul _ _
          _ ≤ 4 * sinTilt q.angle * ∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), ‖psiMode_d1 P τ 1 (vec2 (y 0) v)‖ := by
              rw [mul_comm]; exact mul_le_mul_of_nonneg_right hosc.2 (setIntegral_nonneg measurableSet_Icc fun _ _ => norm_nonneg _)
      have htri1 := norm_add_le ((∫ x in q.openRegion, f0 x) + (∫ x in q.openRegion, f1 x)) (∫ x in q.openRegion, fM x)
      have htri2 := norm_add_le (∫ x in q.openRegion, f0 x) (∫ x in q.openRegion, f1 x)
      linarith only [htri1, htri2, hM_bd, h0_bd, h1_bd]
    -- Integrate `G y * hinner_bd y` over `y ∈ B`
    let gWeight : (Fin 2 → ℝ) → ℝ := fun z =>
      if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 z + W1 z)
    have hG_le_gW : ∀ y ∈ B, ∀ z ∈ squareBox q.center 1, G y ≤ gWeight z := fun y hy z hz => by
      dsimp only [gWeight]; split_ifs
      · exact (hGr y).2
      · exact hG_le_avg_osc q y z hy hz
    have hgW_m : Measurable gWeight := by
      dsimp only [gWeight]; split_ifs; exact measurable_const; exact measurable_const.add (measurable_const.mul (hW0m.add hW1m))
    have hgW_nn : ∀ z, 0 ≤ gWeight z := fun z => by
      dsimp only [gWeight]; split_ifs; exact zero_le_one; exact add_nonneg (hGB_bounds q).1 (mul_nonneg (by norm_num) (add_nonneg (hW0nn z) (hW1nn z)))
    have hgW_bd : ∀ z, gWeight z ≤ 1 + (4 / 5 : ℝ) * C_mask := by
      intro z; dsimp only [gWeight]; split_ifs
      · have := C_mask_pos; linarith
      · linarith only [(hGB_bounds q).2.1, hW0inf z, hW1inf z]
    have hstrip0_i : IntegrableOn (fun z => gWeight z * ‖psiMode_d1 P τ 0 z‖) (strip0 q) volume := by
      have hdom : IntegrableOn (fun z => (1 + (4 / 5 : ℝ) * C_mask) * ‖psiMode_d1 P τ 0 z‖) (strip0 q) volume :=
        (((hreg.2.1 0).norm.const_mul (1 + (4 / 5 : ℝ) * C_mask)).continuousOn.integrableOn_compact
          (squareBox_isCompact q.center 1)).mono_set (hstrip0_sub q)
      refine hdom.mono' (hgW_m.mul (hreg.2.1 0).norm.measurable).aestronglyMeasurable
        (Eventually.of_forall fun z => by
          rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (hgW_nn z) (norm_nonneg _))]
          exact mul_le_mul_of_nonneg_right (hgW_bd z) (norm_nonneg _))
    have hstrip1_i : IntegrableOn (fun z => gWeight z * ‖psiMode_d1 P τ 1 z‖) (strip1 q) volume := by
      have hdom : IntegrableOn (fun z => (1 + (4 / 5 : ℝ) * C_mask) * ‖psiMode_d1 P τ 1 z‖) (strip1 q) volume :=
        (((hreg.2.1 1).norm.const_mul (1 + (4 / 5 : ℝ) * C_mask)).continuousOn.integrableOn_compact
          (squareBox_isCompact q.center 1)).mono_set (hstrip1_sub q)
      refine hdom.mono' (hgW_m.mul (hreg.2.1 1).norm.measurable).aestronglyMeasurable
        (Eventually.of_forall fun z => by
          rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (hgW_nn z) (norm_nonneg _))]
          exact mul_le_mul_of_nonneg_right (hgW_bd z) (norm_nonneg _))
    have hstrip0_prod : Integrable (fun p : ℝ × ℝ => gWeight (vec2 p.1 p.2) * ‖psiMode_d1 P τ 0 (vec2 p.1 p.2)‖)
        ((volume.restrict (Set.Icc (q.center 0 - 1) (q.center 0 + 1))).prod
          (volume.restrict (Set.Icc (q.center 1 - 1 / 5) (q.center 1 + 1 / 5)))) := by
      rw [Measure.prod_restrict]
      have hpre : fin2EquivProd ⁻¹' (Set.Icc (q.center 0 - 1) (q.center 0 + 1) ×ˢ Set.Icc (q.center 1 - 1 / 5) (q.center 1 + 1 / 5)) = strip0 q := by
        ext z
        change (q.center 0 - 1 ≤ z 0 ∧ z 0 ≤ q.center 0 + 1) ∧
          (q.center 1 - 1 / 5 ≤ z 1 ∧ z 1 ≤ q.center 1 + 1 / 5) ↔
          |z 0 - q.center 0| ≤ 1 ∧ |z 1 - q.center 1| ≤ 1 / 5
        constructor
        · rintro ⟨⟨a1, a2⟩, ⟨b1, b2⟩⟩; exact ⟨abs_le.mpr ⟨by linarith, by linarith⟩, abs_le.mpr ⟨by linarith, by linarith⟩⟩
        · rintro ⟨h0, h1⟩; rcases abs_le.mp h0 with ⟨a1, a2⟩; rcases abs_le.mp h1 with ⟨b1, b2⟩
          exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
      rw [← Measure.volume_eq_prod]
      have hmp := (fin2EquivProd_measurePreserving.integrableOn_comp_preimage fin2EquivProd.measurableEmbedding
        (s := Set.Icc (q.center 0 - 1) (q.center 0 + 1) ×ˢ Set.Icc (q.center 1 - 1 / 5) (q.center 1 + 1 / 5))
        (f := fun p : ℝ × ℝ => gWeight (vec2 p.1 p.2) * ‖psiMode_d1 P τ 0 (vec2 p.1 p.2)‖)).mp
      rw [hpre] at hmp
      exact hmp (hstrip0_i.congr_fun (fun z _ => by dsimp only [Function.comp_apply]; rw [vec2_fin2EquivProd]) (hstrip0_m q))
    have hstrip1_prod : Integrable (fun p : ℝ × ℝ => gWeight (vec2 p.1 p.2) * ‖psiMode_d1 P τ 1 (vec2 p.1 p.2)‖)
        ((volume.restrict (Set.Icc (q.center 0 - 1 / 5) (q.center 0 + 1 / 5))).prod
          (volume.restrict (Set.Icc (q.center 1 - 1) (q.center 1 + 1)))) := by
      rw [Measure.prod_restrict]
      have hpre : fin2EquivProd ⁻¹' (Set.Icc (q.center 0 - 1 / 5) (q.center 0 + 1 / 5) ×ˢ Set.Icc (q.center 1 - 1) (q.center 1 + 1)) = strip1 q := by
        ext z
        change (q.center 0 - 1 / 5 ≤ z 0 ∧ z 0 ≤ q.center 0 + 1 / 5) ∧
          (q.center 1 - 1 ≤ z 1 ∧ z 1 ≤ q.center 1 + 1) ↔
          |z 0 - q.center 0| ≤ 1 / 5 ∧ |z 1 - q.center 1| ≤ 1
        constructor
        · rintro ⟨⟨a1, a2⟩, ⟨b1, b2⟩⟩; exact ⟨abs_le.mpr ⟨by linarith, by linarith⟩, abs_le.mpr ⟨by linarith, by linarith⟩⟩
        · rintro ⟨h0, h1⟩; rcases abs_le.mp h0 with ⟨a1, a2⟩; rcases abs_le.mp h1 with ⟨b1, b2⟩
          exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
      rw [← Measure.volume_eq_prod]
      have hmp := (fin2EquivProd_measurePreserving.integrableOn_comp_preimage fin2EquivProd.measurableEmbedding
        (s := Set.Icc (q.center 0 - 1 / 5) (q.center 0 + 1 / 5) ×ˢ Set.Icc (q.center 1 - 1) (q.center 1 + 1))
        (f := fun p : ℝ × ℝ => gWeight (vec2 p.1 p.2) * ‖psiMode_d1 P τ 1 (vec2 p.1 p.2)‖)).mp
      rw [hpre] at hmp
      exact hmp (hstrip1_i.congr_fun (fun z _ => by dsimp only [Function.comp_apply]; rw [vec2_fin2EquivProd]) (hstrip1_m q))
    let F0 : (Fin 2 → ℝ) → ℝ := fun y =>
      4 * sinTilt q.angle * ∫ u in Set.Icc (q.center 0 - 1) (q.center 0 + 1), gWeight (vec2 u (y 1)) * ‖psiMode_d1 P τ 0 (vec2 u (y 1))‖
    let F1 : (Fin 2 → ℝ) → ℝ := fun y =>
      4 * sinTilt q.angle * ∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), gWeight (vec2 (y 0) v) * ‖psiMode_d1 P τ 1 (vec2 (y 0) v)‖
    let M_mix : ℝ := ∫ z in squareBox q.center 1, ‖psiMode_d2 P τ 0 1 z‖
    have hpreB : fin2EquivProd ⁻¹' (Set.Icc (q.center 0 - 1 / 5) (q.center 0 + 1 / 5) ×ˢ Set.Icc (q.center 1 - 1 / 5) (q.center 1 + 1 / 5)) = B := by
      ext y; simp only [B, Set.mem_preimage, Set.mem_prod, squareBox_eq_univ_pi, Set.mem_univ_pi, fin2EquivProd]
      exact ⟨fun ⟨a, b⟩ i => by fin_cases i; exact a; exact b, fun h => ⟨h 0, h 1⟩⟩
    have hvol5 : (volume (Set.Icc (q.center 0 - 1 / 5) (q.center 0 + 1 / 5))).toReal = 2 / 5 ∧
        (volume (Set.Icc (q.center 1 - 1 / 5) (q.center 1 + 1 / 5))).toReal = 2 / 5 :=
      ⟨by rw [Real.volume_Icc, ENNReal.toReal_ofReal (by linarith)]; ring,
       by rw [Real.volume_Icc, ENNReal.toReal_ofReal (by linarith)]; ring⟩
    have hF0_int_val : IntegrableOn F0 B volume ∧
        ∫ y in B, F0 y = (8 / 5 : ℝ) * sinTilt q.angle * ∫ z in strip0 q, gWeight z * ‖psiMode_d1 P τ 0 z‖ := by
      let h0 : ℝ → ℝ := fun y1 => 4 * sinTilt q.angle * ∫ u in Set.Icc (q.center 0 - 1) (q.center 0 + 1), gWeight (vec2 u y1) * ‖psiMode_d1 P τ 0 (vec2 u y1)‖
      have hh0_i : IntegrableOn h0 (Set.Icc (q.center 1 - 1 / 5) (q.center 1 + 1 / 5)) volume :=
        hstrip0_prod.integral_prod_right.const_mul (4 * sinTilt q.angle)
      have hprod_F0 : IntegrableOn (fun p : ℝ × ℝ => h0 p.2)
          (Set.Icc (q.center 0 - 1 / 5) (q.center 0 + 1 / 5) ×ˢ Set.Icc (q.center 1 - 1 / 5) (q.center 1 + 1 / 5)) volume := by
        rw [Measure.volume_eq_prod, IntegrableOn, ← Measure.prod_restrict]
        have h1 : Integrable (fun p : ℝ × ℝ => (1 : ℝ) * h0 p.2)
            ((volume.restrict (Set.Icc (q.center 0 - 1 / 5) (q.center 0 + 1 / 5))).prod
              (volume.restrict (Set.Icc (q.center 1 - 1 / 5) (q.center 1 + 1 / 5)))) :=
          (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).mul_prod hh0_i
        simpa only [one_mul] using h1
      have hF0_i : IntegrableOn F0 B volume := by
        rw [← hpreB]
        exact (fin2EquivProd_measurePreserving.integrableOn_comp_preimage fin2EquivProd.measurableEmbedding).mpr hprod_F0
      refine ⟨hF0_i, ?_⟩
      change ∫ y in B, h0 (fin2EquivProd y).2 = _
      rw [← hpreB, fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding (fun p : ℝ × ℝ => h0 p.2),
        Measure.volume_eq_prod, setIntegral_prod_real (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod_F0)]
      dsimp only
      rw [setIntegral_const, Measure.real, hvol5.1, smul_eq_mul]
      have hstrip0_eq : ∫ y1 in Set.Icc (q.center 1 - 1 / 5) (q.center 1 + 1 / 5),
          ∫ u in Set.Icc (q.center 0 - 1) (q.center 0 + 1), gWeight (vec2 u y1) * ‖psiMode_d1 P τ 0 (vec2 u y1)‖ =
          ∫ z in strip0 q, gWeight z * ‖psiMode_d1 P τ 0 z‖ := by
        rw [← integral_prod_symm _ hstrip0_prod, Measure.prod_restrict, ← Measure.volume_eq_prod]
        have hpre : fin2EquivProd ⁻¹' (Set.Icc (q.center 0 - 1) (q.center 0 + 1) ×ˢ Set.Icc (q.center 1 - 1 / 5) (q.center 1 + 1 / 5)) = strip0 q := by
          ext z
          change (q.center 0 - 1 ≤ z 0 ∧ z 0 ≤ q.center 0 + 1) ∧
            (q.center 1 - 1 / 5 ≤ z 1 ∧ z 1 ≤ q.center 1 + 1 / 5) ↔
            |z 0 - q.center 0| ≤ 1 ∧ |z 1 - q.center 1| ≤ 1 / 5
          constructor
          · rintro ⟨⟨a1, a2⟩, ⟨b1, b2⟩⟩; exact ⟨abs_le.mpr ⟨by linarith, by linarith⟩, abs_le.mpr ⟨by linarith, by linarith⟩⟩
          · rintro ⟨h0', h1'⟩; rcases abs_le.mp h0' with ⟨a1, a2⟩; rcases abs_le.mp h1' with ⟨b1, b2⟩
            exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
        rw [← fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
          (fun p : ℝ × ℝ => gWeight (vec2 p.1 p.2) * ‖psiMode_d1 P τ 0 (vec2 p.1 p.2)‖), hpre]
        refine setIntegral_congr_fun (hstrip0_m q) fun z _ => by rw [vec2_fin2EquivProd]
      dsimp only [h0]; rw [integral_const_mul, hstrip0_eq]; ring
    have hF1_int_val : IntegrableOn F1 B volume ∧
        ∫ y in B, F1 y = (8 / 5 : ℝ) * sinTilt q.angle * ∫ z in strip1 q, gWeight z * ‖psiMode_d1 P τ 1 z‖ := by
      let h1 : ℝ → ℝ := fun y0 => 4 * sinTilt q.angle * ∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), gWeight (vec2 y0 v) * ‖psiMode_d1 P τ 1 (vec2 y0 v)‖
      have hh1_i : IntegrableOn h1 (Set.Icc (q.center 0 - 1 / 5) (q.center 0 + 1 / 5)) volume :=
        hstrip1_prod.integral_prod_left.const_mul (4 * sinTilt q.angle)
      have hprod_F1 : IntegrableOn (fun p : ℝ × ℝ => h1 p.1)
          (Set.Icc (q.center 0 - 1 / 5) (q.center 0 + 1 / 5) ×ˢ Set.Icc (q.center 1 - 1 / 5) (q.center 1 + 1 / 5)) volume := by
        rw [Measure.volume_eq_prod, IntegrableOn, ← Measure.prod_restrict]
        have h1' : Integrable (fun p : ℝ × ℝ => h1 p.1 * (1 : ℝ))
            ((volume.restrict (Set.Icc (q.center 0 - 1 / 5) (q.center 0 + 1 / 5))).prod
              (volume.restrict (Set.Icc (q.center 1 - 1 / 5) (q.center 1 + 1 / 5)))) :=
          hh1_i.mul_prod (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
        simpa only [mul_one] using h1'
      have hF1_i : IntegrableOn F1 B volume := by
        rw [← hpreB]
        exact (fin2EquivProd_measurePreserving.integrableOn_comp_preimage fin2EquivProd.measurableEmbedding).mpr hprod_F1
      refine ⟨hF1_i, ?_⟩
      change ∫ y in B, h1 (fin2EquivProd y).1 = _
      rw [← hpreB, fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding (fun p : ℝ × ℝ => h1 p.1),
        Measure.volume_eq_prod, setIntegral_prod_symm_real (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod_F1)]
      dsimp only
      rw [setIntegral_const, Measure.real, hvol5.2, smul_eq_mul]
      have hstrip1_eq : ∫ y0 in Set.Icc (q.center 0 - 1 / 5) (q.center 0 + 1 / 5),
          ∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), gWeight (vec2 y0 v) * ‖psiMode_d1 P τ 1 (vec2 y0 v)‖ =
          ∫ z in strip1 q, gWeight z * ‖psiMode_d1 P τ 1 z‖ := by
        rw [← integral_prod _ hstrip1_prod, Measure.prod_restrict, ← Measure.volume_eq_prod]
        have hpre : fin2EquivProd ⁻¹' (Set.Icc (q.center 0 - 1 / 5) (q.center 0 + 1 / 5) ×ˢ Set.Icc (q.center 1 - 1) (q.center 1 + 1)) = strip1 q := by
          ext z
          change (q.center 0 - 1 / 5 ≤ z 0 ∧ z 0 ≤ q.center 0 + 1 / 5) ∧
            (q.center 1 - 1 ≤ z 1 ∧ z 1 ≤ q.center 1 + 1) ↔
            |z 0 - q.center 0| ≤ 1 / 5 ∧ |z 1 - q.center 1| ≤ 1
          constructor
          · rintro ⟨⟨a1, a2⟩, ⟨b1, b2⟩⟩; exact ⟨abs_le.mpr ⟨by linarith, by linarith⟩, abs_le.mpr ⟨by linarith, by linarith⟩⟩
          · rintro ⟨h0', h1'⟩; rcases abs_le.mp h0' with ⟨a1, a2⟩; rcases abs_le.mp h1' with ⟨b1, b2⟩
            exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
        rw [← fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
          (fun p : ℝ × ℝ => gWeight (vec2 p.1 p.2) * ‖psiMode_d1 P τ 1 (vec2 p.1 p.2)‖), hpre]
        refine setIntegral_congr_fun (hstrip1_m q) fun z _ => by rw [vec2_fin2EquivProd]
      dsimp only [h1]; rw [integral_const_mul, hstrip1_eq]; ring
    have houter_i : IntegrableOn (fun y => ‖(G y : ℂ) * ∫ x in q.openRegion, (psiMode P τ x - psiMode P τ y) * e x‖) B volume := by
      have hi := hprod_xy.integral_prod_right.norm
      refine hi.congr ((ae_restrict_iff' hBm).mpr (Eventually.of_forall fun y _ => ?_))
      dsimp only
      congr 1; rw [← integral_const_mul]; refine setIntegral_congr_fun q.openRegion_measurableSet fun x _ => by ring
    have hM_i : IntegrableOn (fun _ : Fin 2 → ℝ => M_mix) B volume :=
      integrableOn_const (by rw [squareBox_volume _ (by norm_num)]; exact ENNReal.ofReal_ne_top)
    have hpt_B : ∀ y ∈ B, ‖(G y : ℂ) * ∫ x in q.openRegion, (psiMode P τ x - psiMode P τ y) * e x‖ ≤ M_mix + F0 y + F1 y := fun y hy => by
      rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (hGr y).1]
      have h1 := mul_le_mul_of_nonneg_left (hinner_bd y hy) (hGr y).1
      have hM_le : G y * M_mix ≤ M_mix :=
        (mul_le_mul_of_nonneg_right (hGr y).2 (setIntegral_nonneg (squareBox_measurableSet _ _) fun _ _ => norm_nonneg _)).trans_eq (one_mul _)
      have h0_le : G y * (4 * sinTilt q.angle * ∫ u in Set.Icc (q.center 0 - 1) (q.center 0 + 1), ‖psiMode_d1 P τ 0 (vec2 u (y 1))‖) ≤ F0 y := by
        dsimp only [F0]
        rw [mul_left_comm, ← integral_const_mul]
        have hc0u : Continuous (fun u : ℝ => ‖psiMode_d1 P τ 0 (vec2 u (y 1))‖) :=
          ((hreg.2.1 0).comp (hvec_c.comp (continuous_id.prodMk continuous_const))).norm
        have hdom0 : IntegrableOn (fun u : ℝ => (1 + (4 / 5 : ℝ) * C_mask) * ‖psiMode_d1 P τ 0 (vec2 u (y 1))‖)
            (Set.Icc (q.center 0 - 1) (q.center 0 + 1)) volume :=
          (hc0u.const_mul (1 + (4 / 5 : ℝ) * C_mask)).integrableOn_Icc
        have hm0 : Measurable (fun u : ℝ => gWeight (vec2 u (y 1)) * ‖psiMode_d1 P τ 0 (vec2 u (y 1))‖) :=
          (hgW_m.comp (hvec_c.comp (continuous_id.prodMk continuous_const)).measurable).mul hc0u.measurable
        refine mul_le_mul_of_nonneg_left (setIntegral_mono_on
          (hc0u.const_mul (G y)).integrableOn_Icc
          (hdom0.mono' hm0.aestronglyMeasurable
            (Eventually.of_forall fun u => by
              rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (hgW_nn _) (norm_nonneg _))]
              exact mul_le_mul_of_nonneg_right (hgW_bd _) (norm_nonneg _)))
          measurableSet_Icc fun u hu => ?_) (mul_nonneg (by norm_num) (sinTilt_bounds _).1)
        have hmem : vec2 u (y 1) ∈ squareBox q.center 1 := by
          simp only [squareBox, Set.mem_ofPred_eq, vec2_zero, vec2_one]
          exact ⟨abs_le.mpr ⟨by linarith [hu.1], by linarith [hu.2]⟩, hy.2.trans (by norm_num)⟩
        exact mul_le_mul_of_nonneg_right (hG_le_gW y hy _ hmem) (norm_nonneg _)
      have h1_le : G y * (4 * sinTilt q.angle * ∫ v in Set.Icc (q.center 1 - 1) (q.center 1 + 1), ‖psiMode_d1 P τ 1 (vec2 (y 0) v)‖) ≤ F1 y := by
        dsimp only [F1]
        rw [mul_left_comm, ← integral_const_mul]
        have hc1v : Continuous (fun v : ℝ => ‖psiMode_d1 P τ 1 (vec2 (y 0) v)‖) :=
          ((hreg.2.1 1).comp (hvec_c.comp (continuous_const.prodMk continuous_id))).norm
        have hdom1 : IntegrableOn (fun v : ℝ => (1 + (4 / 5 : ℝ) * C_mask) * ‖psiMode_d1 P τ 1 (vec2 (y 0) v)‖)
            (Set.Icc (q.center 1 - 1) (q.center 1 + 1)) volume :=
          (hc1v.const_mul (1 + (4 / 5 : ℝ) * C_mask)).integrableOn_Icc
        have hm1 : Measurable (fun v : ℝ => gWeight (vec2 (y 0) v) * ‖psiMode_d1 P τ 1 (vec2 (y 0) v)‖) :=
          (hgW_m.comp (hvec_c.comp (continuous_const.prodMk continuous_id)).measurable).mul hc1v.measurable
        refine mul_le_mul_of_nonneg_left (setIntegral_mono_on
          (hc1v.const_mul (G y)).integrableOn_Icc
          (hdom1.mono' hm1.aestronglyMeasurable
            (Eventually.of_forall fun v => by
              rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (hgW_nn _) (norm_nonneg _))]
              exact mul_le_mul_of_nonneg_right (hgW_bd _) (norm_nonneg _)))
          measurableSet_Icc fun v hv => ?_) (mul_nonneg (by norm_num) (sinTilt_bounds _).1)
        have hmem : vec2 (y 0) v ∈ squareBox q.center 1 := by
          simp only [squareBox, Set.mem_ofPred_eq, vec2_zero, vec2_one]
          exact ⟨hy.1.trans (by norm_num), abs_le.mpr ⟨by linarith [hv.1], by linarith [hv.2]⟩⟩
        exact mul_le_mul_of_nonneg_right (hG_le_gW y hy _ hmem) (norm_nonneg _)
      linarith only [h1, hM_le, h0_le, h1_le]
    have hB_le : ‖∫ y in B, (G y : ℂ) * ∫ x in q.openRegion, (psiMode P τ x - psiMode P τ y) * e x‖ ≤
        (4 / 25 : ℝ) * M_mix + (8 / 5 : ℝ) * sinTilt q.angle * (∫ z in strip0 q, gWeight z * ‖psiMode_d1 P τ 0 z‖) +
          (8 / 5 : ℝ) * sinTilt q.angle * (∫ z in strip1 q, gWeight z * ‖psiMode_d1 P τ 1 z‖) := by
      have hMF0_i : IntegrableOn (fun y => M_mix + F0 y) B volume := hM_i.add hF0_int_val.1
      have hMF01_i : IntegrableOn (fun y => M_mix + F0 y + F1 y) B volume := hMF0_i.add hF1_int_val.1
      calc ‖∫ y in B, _‖ ≤ ∫ y in B, ‖_‖ := norm_integral_le_integral_norm _
        _ ≤ ∫ y in B, (M_mix + F0 y + F1 y) := setIntegral_mono_on houter_i hMF01_i hBm hpt_B
        _ = (∫ _y in B, M_mix) + (∫ y in B, F0 y) + (∫ y in B, F1 y) := by
            rw [integral_add hMF0_i hF1_int_val.1, integral_add hM_i hF0_int_val.1]
        _ = (4 / 25 : ℝ) * M_mix + _ + _ := by
            rw [setIntegral_const, Measure.real, hvolB, smul_eq_mul, hF0_int_val.2, hF1_int_val.2]
    have hmul25 := mul_le_mul_of_nonneg_left hB_le (by norm_num : (0 : ℝ) ≤ 25 / 4)
    linarith only [hmul25]
  -- Sum `htile_4B` over `q ∈ P.squares`
  have hmix_sum : ∑ q ∈ P.squares, ∫ z in squareBox q.center 1, ‖psiMode_d2 P τ 0 1 z‖ ≤
      16 * C_mode * D + 16 * C_mode * τ * D ^ 2 := by
    have heq : ∑ q ∈ P.squares, ∫ z in squareBox q.center 1, ‖psiMode_d2 P τ 0 1 z‖ =
        ∫ z : Fin 2 → ℝ, ∑ q ∈ P.squares, (squareBox q.center 1).indicator (fun w => ‖psiMode_d2 P τ 0 1 w‖) z := by
      rw [integral_finset_sum_real P.squares fun q _ =>
        ((hreg.2.2.1 0 1).norm.continuousOn.integrableOn_compact (squareBox_isCompact q.center 1)).integrable_indicator (squareBox_measurableSet _ _)]
      exact Finset.sum_congr rfl fun q _ => (integral_indicator (squareBox_measurableSet _ _)).symm
    rw [heq]
    have hpt : ∀ z : Fin 2 → ℝ, ∑ q ∈ P.squares, (squareBox q.center 1).indicator (fun w => ‖psiMode_d2 P τ 0 1 w‖) z ≤
        16 * ‖psiMode_d2 P τ 0 1 z‖ := fun z => by
      have hcnt : ∑ q ∈ P.squares, (squareBox q.center 1).indicator (fun w => ‖psiMode_d2 P τ 0 1 w‖) z =
          ((P.squares.filter fun q => z ∈ squareBox q.center 1).card : ℝ) * ‖psiMode_d2 P τ 0 1 z‖ := by
        simp only [Set.indicator, Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.sum_const, nsmul_eq_mul]
      rw [hcnt]; exact mul_le_mul_of_nonneg_right (overlap_cap_squareBox P z) (norm_nonneg _)
    have hle1 := integral_mono
      (integrable_finset_sum_real P.squares fun q _ =>
        ((hreg.2.2.1 0 1).norm.continuousOn.integrableOn_compact (squareBox_isCompact q.center 1)).integrable_indicator (squareBox_measurableSet _ _))
      (hsm.2.1.1.const_mul 16) hpt
    rw [integral_const_mul] at hle1
    have hCD : 0 ≤ C_mode * D := mul_nonneg C_mode_pos.le hD_nn
    have hτle1 : C_mode * τ * D ≤ C_mode * D := by
      rw [show C_mode * τ * D = τ * (C_mode * D) by ring]; nlinarith only [hτ1, hCD]
    have heq2 : C_mode * (τ * D + τ * D ^ 2) = C_mode * τ * D + C_mode * τ * D ^ 2 := by ring
    dsimp only [D] at hle1 heq2 hτle1 ⊢
    linarith only [hle1, hsm.2.1.2, heq2, hτle1]
  -- Pure axial strips: bound `j = 0` (`strip0`) and `j = 1` (`strip1`) via `pair_psiMode_d1_lintegral`
  let S_near := P.squares.filter (fun q => sinTilt q.angle ≤ 8 * (16 * Λ))
  let S_far := P.squares.filter (fun q => 8 * (16 * Λ) < sinTilt q.angle)
  let supY_s : ℝ → ℝ := fun t => (1 / 2 : ℝ) * ∫ s : ℝ, |sTilde_d1 P 0 (vec2 s t)|
  let supX_s : ℝ → ℝ := fun t => (1 / 2 : ℝ) * ∫ s : ℝ, |sTilde_d1 P 1 (vec2 t s)|
  have hsin_le_supY : ∀ q ∈ P.squares, ∀ z ∈ strip0 q, sinTilt q.angle ≤ supY_s (z 1) := fun q hq z hz => by
    have hin : vec2 (q.center 0) (z 1) ∈ q.innerBox := squareBox_oneFifth_subset_innerBox q ⟨by simp, by simpa using hz.2⟩
    have heq := hsT.2.2.2.2.2.2.2.2 q hq _ hin
    have hpt := hsT_supY.2.2.2.1 (q.center 0) (z 1)
    simp only [↓reduceIte] at hpt
    rw [← heq, ← abs_of_nonneg (hsT.2.2.1 _).1]; exact hpt
  have hsin_le_supX : ∀ q ∈ P.squares, ∀ z ∈ strip1 q, sinTilt q.angle ≤ supX_s (z 0) := fun q hq z hz => by
    have hin : vec2 (z 0) (q.center 1) ∈ q.innerBox := squareBox_oneFifth_subset_innerBox q ⟨by simpa using hz.1, by simp⟩
    have heq := hsT.2.2.2.2.2.2.2.2 q hq _ hin
    have hpt := hsT_supX.2.2.2.1 (z 0) (q.center 1)
    simp only [Fin.reduceEq, ↓reduceIte] at hpt
    rw [← heq, ← abs_of_nonneg (hsT.2.2.1 _).1]; exact hpt
  have hsin_le1 : ∀ q : UnitSquare, sinTilt q.angle ≤ 1 := fun q =>
    (sinTilt_bounds q.angle).2.1.trans (div_le_one_of_le₀
      (by calc (1 : ℝ) = Real.sqrt 1 := by simp
            _ ≤ Real.sqrt 2 := Real.sqrt_le_sqrt (by norm_num)) (Real.sqrt_nonneg _))
  have hstrip_bound : ∀ (j : Fin 2),
      ∑ q ∈ P.squares, 10 * sinTilt q.angle * ∫ z in (if j = 0 then strip0 q else strip1 q),
        (if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 z + W1 z)) * ‖psiMode_d1 P τ j z‖ ≤
      (90 * C_mask_weighted + 6000 * C_mask) * D +
      (220000 * C_sob + 370000 * C_con ^ 2 + 110000 * (C_con ^ 2 + C_con) * C_mask) * τ * D ^ 2 := fun j => by
    let st : UnitSquare → Set (Fin 2 → ℝ) := fun q => if j = 0 then strip0 q else strip1 q
    have hst_m : ∀ q, MeasurableSet (st q) := fun q => by fin_cases j; exact hstrip0_m q; exact hstrip1_m q
    have hst_sub : ∀ q, st q ⊆ squareBox q.center 1 := fun q => by fin_cases j; exact hstrip0_sub q; exact hstrip1_sub q
    have hst_vol : ∀ q, volume (st q) = ENNReal.ofReal (4 / 5) := fun q => by fin_cases j; exact hstrip0_vol q; exact hstrip1_vol q
    let W_near : (Fin 2 → ℝ) → ℝ := fun z => ∑ q ∈ S_near, (st q).indicator (fun _ => sinTilt q.angle) z
    let W_far : (Fin 2 → ℝ) → ℝ := fun z => ∑ q ∈ S_far, (st q).indicator (fun _ => sinTilt q.angle * G_B q) z
    have hWnear_m : Measurable W_near := Finset.measurable_sum S_near fun q _ => measurable_const.indicator (hst_m q)
    have hWfar_m : Measurable W_far := Finset.measurable_sum S_far fun q _ => measurable_const.indicator (hst_m q)
    have hWnear_nn : ∀ z, 0 ≤ W_near z := fun z => Finset.sum_nonneg fun q _ => Set.indicator_nonneg (fun _ _ => (sinTilt_bounds _).1) z
    have hWfar_nn : ∀ z, 0 ≤ W_far z := fun z => Finset.sum_nonneg fun q _ => Set.indicator_nonneg (fun _ _ => mul_nonneg (sinTilt_bounds _).1 (hGB_bounds q).1) z
    have hcap_sum : ∀ (S : Finset UnitSquare) (c : UnitSquare → ℝ) (M : ℝ), S ⊆ P.squares → 0 ≤ M →
        (∀ q ∈ S, 0 ≤ c q ∧ c q ≤ M) → ∀ z, ∑ q ∈ S, (st q).indicator (fun _ => c q) z ≤ 16 * M := fun S c M hS hM hc z => by
      calc ∑ q ∈ S, (st q).indicator (fun _ => c q) z
          ≤ ∑ q ∈ P.squares, (squareBox q.center 1).indicator (fun _ => M) z := by
            refine (Finset.sum_le_sum fun q hq => ?_).trans
              (Finset.sum_le_sum_of_subset_of_nonneg hS fun q _ _ => Set.indicator_nonneg (fun _ _ => hM) z)
            by_cases hm : z ∈ st q
            · rw [Set.indicator_of_mem hm, Set.indicator_of_mem (hst_sub q hm)]; exact (hc q hq).2
            · rw [Set.indicator_of_notMem hm]; exact Set.indicator_nonneg (fun _ _ => hM) z
        _ = ((P.squares.filter fun q => z ∈ squareBox q.center 1).card : ℝ) * M := by
            simp only [Set.indicator, Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.sum_const, nsmul_eq_mul]
        _ ≤ 16 * M := mul_le_mul_of_nonneg_right (overlap_cap_squareBox P z) hM
    let supT : ℝ → ℝ := fun t => 16 * (if j = 0 then supY_s t else supX_s t)
    have hsupT_nn : ∀ t, 0 ≤ supT t := fun t => mul_nonneg (by norm_num) (by fin_cases j; exact hsT_supY.1 t; exact hsT_supX.1 t)
    have hsupT_i : Integrable supT volume := by
      dsimp only [supT]; fin_cases j
      · exact hsT_supY.2.1.const_mul 16
      · exact hsT_supX.2.1.const_mul 16
    have hsupT_L1 : ∫ t, supT t ≤ 8 * C_con * D := by
      dsimp only [supT]; rw [integral_const_mul]
      fin_cases j
      · simp only [Fin.zero_eta, Fin.isValue, ↓reduceIte]
        rw [show (∫ t, supY_s t) = (1 / 2 : ℝ) * ∫ z, |sTilde_d1 P 0 z| from hsT_supY.2.2.1]
        linarith only [(hsT.2.2.2.2.2.2.1 0).2]
      · simp only [Fin.mk_one, Fin.isValue, one_ne_zero, ↓reduceIte]
        rw [show (∫ t, supX_s t) = (1 / 2 : ℝ) * ∫ z, |sTilde_d1 P 1 z| from hsT_supX.2.2.1]
        linarith only [(hsT.2.2.2.2.2.2.1 1).2]
    have hWnear_sup : ∀ x y, W_near (vec2 x y) ≤ if j = 0 then supT y else supT x := fun x y => by
      have hcap : ∀ q ∈ S_near, (st q).indicator (fun _ => sinTilt q.angle) (vec2 x y) ≤
          (squareBox q.center 1).indicator (fun _ => if j = 0 then supY_s y else supX_s x) (vec2 x y) := fun q hq => by
        by_cases hm : vec2 x y ∈ st q
        · rw [Set.indicator_of_mem hm, Set.indicator_of_mem (hst_sub q hm)]
          fin_cases j
          · simp only [st, Fin.zero_eta, Fin.isValue, ↓reduceIte] at hm ⊢
            simpa only [vec2_one] using hsin_le_supY q (Finset.mem_filter.mp hq).1 (vec2 x y) hm
          · simp only [st, Fin.mk_one, Fin.isValue, one_ne_zero, ↓reduceIte] at hm ⊢
            simpa only [vec2_zero] using hsin_le_supX q (Finset.mem_filter.mp hq).1 (vec2 x y) hm
        · rw [Set.indicator_of_notMem hm]
          exact Set.indicator_nonneg (fun _ _ => by fin_cases j; exact hsT_supY.1 y; exact hsT_supX.1 x) _
      have hMnn : 0 ≤ (if j = 0 then supY_s y else supX_s x) := by fin_cases j; exact hsT_supY.1 y; exact hsT_supX.1 x
      calc W_near (vec2 x y)
          ≤ ∑ q ∈ P.squares, (squareBox q.center 1).indicator (fun _ => if j = 0 then supY_s y else supX_s x) (vec2 x y) :=
            (Finset.sum_le_sum hcap).trans
              (Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _) fun _ _ _ => Set.indicator_nonneg (fun _ _ => hMnn) _)
        _ = ((P.squares.filter fun q => vec2 x y ∈ squareBox q.center 1).card : ℝ) * (if j = 0 then supY_s y else supX_s x) := by
            let val : ℝ := if j = 0 then supY_s y else supX_s x
            change (∑ q ∈ P.squares, (squareBox q.center 1).indicator (fun _ => val) (vec2 x y)) = _ * val
            simp only [Set.indicator, Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.sum_const, nsmul_eq_mul]
        _ ≤ 16 * (if j = 0 then supY_s y else supX_s x) := mul_le_mul_of_nonneg_right (overlap_cap_squareBox P (vec2 x y)) hMnn
        _ = if j = 0 then supT y else supT x := by fin_cases j <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, supT]
    have hWfar_sup : ∀ x y, W_far (vec2 x y) ≤ if j = 0 then supT y else supT x := fun x y => by
      have hcap : ∀ q ∈ S_far, (st q).indicator (fun _ => sinTilt q.angle * G_B q) (vec2 x y) ≤
          (squareBox q.center 1).indicator (fun _ => if j = 0 then supY_s y else supX_s x) (vec2 x y) := fun q hq => by
        by_cases hm : vec2 x y ∈ st q
        · rw [Set.indicator_of_mem hm, Set.indicator_of_mem (hst_sub q hm)]
          have hG1 : sinTilt q.angle * G_B q ≤ sinTilt q.angle :=
            (mul_le_mul_of_nonneg_left (hGB_bounds q).2.1 (sinTilt_bounds _).1).trans_eq (mul_one _)
          refine hG1.trans ?_
          fin_cases j
          · simp only [st, Fin.zero_eta, Fin.isValue, ↓reduceIte] at hm ⊢
            simpa only [vec2_one] using hsin_le_supY q (Finset.mem_filter.mp hq).1 (vec2 x y) hm
          · simp only [st, Fin.mk_one, Fin.isValue, one_ne_zero, ↓reduceIte] at hm ⊢
            simpa only [vec2_zero] using hsin_le_supX q (Finset.mem_filter.mp hq).1 (vec2 x y) hm
        · rw [Set.indicator_of_notMem hm]
          exact Set.indicator_nonneg (fun _ _ => by fin_cases j; exact hsT_supY.1 y; exact hsT_supX.1 x) _
      have hMnn : 0 ≤ (if j = 0 then supY_s y else supX_s x) := by fin_cases j; exact hsT_supY.1 y; exact hsT_supX.1 x
      calc W_far (vec2 x y)
          ≤ ∑ q ∈ P.squares, (squareBox q.center 1).indicator (fun _ => if j = 0 then supY_s y else supX_s x) (vec2 x y) :=
            (Finset.sum_le_sum hcap).trans
              (Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _) fun _ _ _ => Set.indicator_nonneg (fun _ _ => hMnn) _)
        _ = ((P.squares.filter fun q => vec2 x y ∈ squareBox q.center 1).card : ℝ) * (if j = 0 then supY_s y else supX_s x) := by
            let val : ℝ := if j = 0 then supY_s y else supX_s x
            change (∑ q ∈ P.squares, (squareBox q.center 1).indicator (fun _ => val) (vec2 x y)) = _ * val
            simp only [Set.indicator, Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.sum_const, nsmul_eq_mul]
        _ ≤ 16 * (if j = 0 then supY_s y else supX_s x) := mul_le_mul_of_nonneg_right (overlap_cap_squareBox P (vec2 x y)) hMnn
        _ = if j = 0 then supT y else supT x := by fin_cases j <;> simp [Fin.zero_eta, Fin.mk_one, Fin.isValue, supT]
    -- Pair `W_near` via Case B (`B_h := 64 * τ`)
    have hnear_pair : ∫⁻ z, ENNReal.ofReal (W_near z * ‖psiMode_d1 P τ j z‖) ≤
        ENNReal.ofReal ((672 * C_sob + 14560 * C_con ^ 2) * τ * D ^ 2) := by
      have hB_inf : ∀ z, W_near z ≤ 16 := fun z =>
        (hcap_sum S_near (fun q => sinTilt q.angle) 1 (Finset.filter_subset _ _) zero_le_one
          (fun q _ => ⟨(sinTilt_bounds _).1, hsin_le1 q⟩) z).trans_eq (mul_one 16)
      have hB_h : ∀ z, W_near z ≤ 64 * τ := fun z => by
        have h1 := hcap_sum S_near (fun q => sinTilt q.angle) (8 * (16 * Λ)) (Finset.filter_subset _ _) (by positivity)
          (fun q hq => ⟨(sinTilt_bounds _).1, (Finset.mem_filter.mp hq).2⟩) z
        refine h1.trans ?_; nlinarith only [hτ_sq, hτ1, hτ0]
      have hp := (pair_psiMode_d1_lintegral hL hτ0 hτ1 P j (W := W_near) (supT := supT)
        (B_inf := 16) (A_sup := 8 * C_con * D) hWnear_m hWnear_nn hB_inf (by norm_num)
        hsupT_nn hsupT_i hsupT_L1 (by have := C_con_pos; positivity) hWnear_sup).2 (64 * τ) (by positivity) hB_h
      exact hp.trans (ENNReal.ofReal_le_ofReal (by linarith))
    -- Pair `W_far` via Case A (`A_1 := 5 * (C_mask_weighted / (16 * Λ)) * D`)
    have hfar_L1 : ∫⁻ z, ENNReal.ofReal (W_far z) ≤ ENNReal.ofReal (5 * (C_mask_weighted / (16 * Λ)) * D) := by
      have hsum_e : ∀ z, ENNReal.ofReal (W_far z) = ∑ q ∈ S_far, (st q).indicator (fun _ => ENNReal.ofReal (sinTilt q.angle * G_B q)) z := fun z => by
        dsimp only [W_far]; rw [ENNReal.ofReal_sum_of_nonneg fun q _ => Set.indicator_nonneg (fun _ _ => mul_nonneg (sinTilt_bounds _).1 (hGB_bounds q).1) z]
        refine Finset.sum_congr rfl fun q _ => ?_
        by_cases hm : z ∈ st q
        · rw [Set.indicator_of_mem hm, Set.indicator_of_mem hm]
        · rw [Set.indicator_of_notMem hm, Set.indicator_of_notMem hm, ENNReal.ofReal_zero]
      simp_rw [hsum_e]
      rw [lintegral_finset_sum_meas S_far fun q _ => measurable_const.indicator (hst_m q)]
      calc ∑ q ∈ S_far, ∫⁻ z, (st q).indicator (fun _ => ENNReal.ofReal (sinTilt q.angle * G_B q)) z
          = ∑ q ∈ S_far, ENNReal.ofReal (sinTilt q.angle * G_B q * (4 / 5 : ℝ)) := by
            refine Finset.sum_congr rfl fun q _ => ?_
            rw [lintegral_indicator (hst_m q), setLIntegral_const, hst_vol q,
              ← ENNReal.ofReal_mul (mul_nonneg (sinTilt_bounds _).1 (hGB_bounds q).1)]
        _ = ENNReal.ofReal (∑ q ∈ S_far, sinTilt q.angle * G_B q * (4 / 5 : ℝ)) :=
            (ENNReal.ofReal_sum_of_nonneg fun q _ => by have := (sinTilt_bounds q.angle).1; have := (hGB_bounds q).1; positivity).symm
        _ ≤ ENNReal.ofReal (5 * (C_mask_weighted / (16 * Λ)) * D) := by
            refine ENNReal.ofReal_le_ofReal ?_
            have hle : ∑ q ∈ S_far, sinTilt q.angle * G_B q * (4 / 5 : ℝ) ≤
                5 * ∑ q ∈ S_far, sinTilt q.angle * ∫ w in q.openRegion, G w := by
              rw [Finset.mul_sum]; refine Finset.sum_le_sum fun q _ => ?_
              have h1 := mul_le_mul_of_nonneg_left (hGB_bounds q).2.2 (sinTilt_bounds q.angle).1
              linarith only [h1]
            linarith only [hle, hI4]
    have hfar_pair : ∫⁻ z, ENNReal.ofReal (W_far z * ‖psiMode_d1 P τ j z‖) ≤
        ENNReal.ofReal ((35 / 4 : ℝ) * C_mask_weighted * D + 14560 * C_con ^ 2 * τ * D ^ 2) := by
      have hB_inf : ∀ z, W_far z ≤ 16 := fun z =>
        (hcap_sum S_far (fun q => sinTilt q.angle * G_B q) 1 (Finset.filter_subset _ _) zero_le_one
          (fun q _ => ⟨mul_nonneg (sinTilt_bounds _).1 (hGB_bounds q).1,
            (mul_le_mul (hsin_le1 q) (hGB_bounds q).2.1 (hGB_bounds q).1 zero_le_one).trans_eq (mul_one 1)⟩) z).trans_eq (mul_one 16)
      have hp := (pair_psiMode_d1_lintegral hL hτ0 hτ1 P j (W := W_far) (supT := supT)
        (B_inf := 16) (A_sup := 8 * C_con * D) hWfar_m hWfar_nn hB_inf (by norm_num)
        hsupT_nn hsupT_i hsupT_L1 (by have := C_con_pos; positivity) hWfar_sup).1
        (5 * (C_mask_weighted / (16 * Λ)) * D) (by have := C_mask_weighted_pos; positivity) hfar_L1
      refine hp.trans (ENNReal.ofReal_le_ofReal ?_)
      have hcancel : 4 * τ ^ 2 * (5 * (C_mask_weighted / (16 * Λ)) * D) = (5 / 4 : ℝ) * C_mask_weighted * D := by
        rw [hτ_sq]; field_simp [hΛ0.ne']; ring
      rw [hcancel]; linarith
    -- Assemble `∑ q ∈ P.squares` via `ENNReal.ofReal`
    have hsum_e : ENNReal.ofReal (∑ q ∈ P.squares, 10 * sinTilt q.angle * ∫ z in st q,
        (if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 z + W1 z)) * ‖psiMode_d1 P τ j z‖) ≤
        ENNReal.ofReal ((90 * C_mask_weighted + 6000 * C_mask) * D +
          (220000 * C_sob + 370000 * C_con ^ 2 + 110000 * (C_con ^ 2 + C_con) * C_mask) * τ * D ^ 2) := by
      have hq_nn : ∀ q ∈ P.squares, 0 ≤ 10 * sinTilt q.angle * ∫ z in st q,
          (if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 z + W1 z)) * ‖psiMode_d1 P τ j z‖ := fun q _ =>
        mul_nonneg (mul_nonneg (by norm_num) (sinTilt_bounds _).1)
          (setIntegral_nonneg (hst_m q) fun z _ => mul_nonneg (by split_ifs; exact zero_le_one; exact add_nonneg (hGB_bounds q).1 (mul_nonneg (by norm_num) (add_nonneg (hW0nn z) (hW1nn z)))) (norm_nonneg _))
      rw [ENNReal.ofReal_sum_of_nonneg hq_nn]
      have hq_e : ∀ q ∈ P.squares, ENNReal.ofReal (10 * sinTilt q.angle * ∫ z in st q,
            (if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 z + W1 z)) * ‖psiMode_d1 P τ j z‖) ≤
          ∫⁻ z : Fin 2 → ℝ, (st q).indicator (fun w =>
            ENNReal.ofReal (10 * sinTilt q.angle *
              (if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 w + W1 w)) * ‖psiMode_d1 P τ j w‖)) z := fun q _ => by
        rw [ENNReal.ofReal_mul (mul_nonneg (by norm_num) (sinTilt_bounds _).1), lintegral_indicator (hst_m q)]
        refine (mul_le_mul_of_nonneg_left (ofReal_integral_le_lintegral_ofReal' fun w =>
          mul_nonneg (by split_ifs; exact zero_le_one; exact add_nonneg (hGB_bounds q).1 (mul_nonneg (by norm_num) (add_nonneg (hW0nn w) (hW1nn w)))) (norm_nonneg _)) bot_le).trans_eq ?_
        rw [← lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
        refine setLIntegral_congr_fun (hst_m q) fun w _ => ?_
        rw [← ENNReal.ofReal_mul (mul_nonneg (by norm_num) (sinTilt_bounds _).1)]; congr 1; ring
      have hpt_sum : ∀ z : Fin 2 → ℝ, ∑ q ∈ P.squares, (st q).indicator (fun w =>
            ENNReal.ofReal (10 * sinTilt q.angle *
              (if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 w + W1 w)) * ‖psiMode_d1 P τ j w‖)) z ≤
          ENNReal.ofReal 10 * ENNReal.ofReal (W_near z * ‖psiMode_d1 P τ j z‖) +
          ENNReal.ofReal 10 * ENNReal.ofReal (W_far z * ‖psiMode_d1 P τ j z‖) +
          ENNReal.ofReal 64 * ENNReal.ofReal ((W0 z + W1 z) * ‖psiMode_d1 P τ j z‖) := fun z => by
        rw [← Finset.sum_filter_add_sum_filter_not P.squares (fun q => sinTilt q.angle ≤ 8 * (16 * Λ))]
        have hSfar_eq : P.squares.filter (fun q => ¬ sinTilt q.angle ≤ 8 * (16 * Λ)) = S_far := by
          ext q; simp only [S_far, Finset.mem_filter, not_le]
        rw [hSfar_eq]
        have hN : ∑ q ∈ S_near, (st q).indicator (fun w => ENNReal.ofReal (10 * sinTilt q.angle *
              (if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 w + W1 w)) * ‖psiMode_d1 P τ j w‖)) z =
            ENNReal.ofReal 10 * ENNReal.ofReal (W_near z * ‖psiMode_d1 P τ j z‖) := by
          rw [← ENNReal.ofReal_mul (by norm_num), show 10 * (W_near z * ‖psiMode_d1 P τ j z‖) =
              ∑ q ∈ S_near, (st q).indicator (fun _ => 10 * sinTilt q.angle * 1 * ‖psiMode_d1 P τ j z‖) z by
            dsimp only [W_near]; rw [Finset.sum_mul, Finset.mul_sum]
            refine Finset.sum_congr rfl fun q _ => ?_
            by_cases hm : z ∈ st q <;> simp [hm]; ring]
          rw [ENNReal.ofReal_sum_of_nonneg fun q _ => Set.indicator_nonneg (fun _ _ => by have := (sinTilt_bounds q.angle).1; positivity) z]
          refine Finset.sum_congr rfl fun q hq => ?_
          have hle := (Finset.mem_filter.mp hq).2
          by_cases hm : z ∈ st q <;> simp [hm, hle]
        have hF : ∑ q ∈ S_far, (st q).indicator (fun w => ENNReal.ofReal (10 * sinTilt q.angle *
              (if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 w + W1 w)) * ‖psiMode_d1 P τ j w‖)) z ≤
            ENNReal.ofReal 10 * ENNReal.ofReal (W_far z * ‖psiMode_d1 P τ j z‖) +
            ENNReal.ofReal 64 * ENNReal.ofReal ((W0 z + W1 z) * ‖psiMode_d1 P τ j z‖) := by
          have hsp : ∀ q ∈ S_far, (st q).indicator (fun w => ENNReal.ofReal (10 * sinTilt q.angle *
                (if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 w + W1 w)) * ‖psiMode_d1 P τ j w‖)) z =
              (st q).indicator (fun _ => ENNReal.ofReal (10 * (sinTilt q.angle * G_B q) * ‖psiMode_d1 P τ j z‖)) z +
              (st q).indicator (fun _ => ENNReal.ofReal (4 * sinTilt q.angle * (W0 z + W1 z) * ‖psiMode_d1 P τ j z‖)) z := fun q hq => by
            have hgt : ¬ sinTilt q.angle ≤ 8 * (16 * Λ) := not_le.mpr (Finset.mem_filter.mp hq).2
            by_cases hm : z ∈ st q
            · simp only [Set.indicator_of_mem hm, hgt, ↓reduceIte]
              rw [show 10 * sinTilt q.angle * (G_B q + (2 / 5 : ℝ) * (W0 z + W1 z)) * ‖psiMode_d1 P τ j z‖ =
                  10 * (sinTilt q.angle * G_B q) * ‖psiMode_d1 P τ j z‖ + 4 * sinTilt q.angle * (W0 z + W1 z) * ‖psiMode_d1 P τ j z‖ by ring,
                ENNReal.ofReal_add (by have := (sinTilt_bounds q.angle).1; have := (hGB_bounds q).1; positivity)
                  (by have := (sinTilt_bounds q.angle).1; have := hW0nn z; have := hW1nn z; positivity)]
            · simp [hm]
          rw [Finset.sum_congr rfl hsp, Finset.sum_add_distrib]
          refine add_le_add ?_ ?_
          · rw [← ENNReal.ofReal_mul (by norm_num), show 10 * (W_far z * ‖psiMode_d1 P τ j z‖) =
                ∑ q ∈ S_far, (st q).indicator (fun _ => 10 * (sinTilt q.angle * G_B q) * ‖psiMode_d1 P τ j z‖) z by
              dsimp only [W_far]; rw [Finset.sum_mul, Finset.mul_sum]
              refine Finset.sum_congr rfl fun q _ => ?_
              by_cases hm : z ∈ st q <;> simp [hm]; ring]
            rw [ENNReal.ofReal_sum_of_nonneg fun q _ => Set.indicator_nonneg (fun _ _ => by have := (sinTilt_bounds q.angle).1; have := (hGB_bounds q).1; positivity) z]
            refine le_of_eq (Finset.sum_congr rfl fun q _ => ?_)
            by_cases hm : z ∈ st q <;> simp [hm]
          · have hcap_osc : ∑ q ∈ S_far, (st q).indicator (fun _ => 4 * sinTilt q.angle * (W0 z + W1 z) * ‖psiMode_d1 P τ j z‖) z ≤
                64 * ((W0 z + W1 z) * ‖psiMode_d1 P τ j z‖) := by
              have h1 := hcap_sum S_far (fun q => 4 * sinTilt q.angle * (W0 z + W1 z) * ‖psiMode_d1 P τ j z‖)
                (4 * ((W0 z + W1 z) * ‖psiMode_d1 P τ j z‖)) (Finset.filter_subset _ _)
                (by have := hW0nn z; have := hW1nn z; positivity)
                (fun q _ => ⟨by have := (sinTilt_bounds q.angle).1; have := hW0nn z; have := hW1nn z; positivity, by
                  have hnn : 0 ≤ (W0 z + W1 z) * ‖psiMode_d1 P τ j z‖ := mul_nonneg (add_nonneg (hW0nn z) (hW1nn z)) (norm_nonneg _)
                  have := mul_le_mul_of_nonneg_right (hsin_le1 q) hnn; linarith only [this]⟩) z
              linarith only [h1]
            rw [← ENNReal.ofReal_mul (by norm_num)]
            have heq_s : ∑ q ∈ S_far, (st q).indicator (fun _ => ENNReal.ofReal (4 * sinTilt q.angle * (W0 z + W1 z) * ‖psiMode_d1 P τ j z‖)) z =
                ENNReal.ofReal (∑ q ∈ S_far, (st q).indicator (fun _ => 4 * sinTilt q.angle * (W0 z + W1 z) * ‖psiMode_d1 P τ j z‖) z) := by
              rw [ENNReal.ofReal_sum_of_nonneg fun q _ => Set.indicator_nonneg (fun _ _ => by have := (sinTilt_bounds q.angle).1; have := hW0nn z; have := hW1nn z; positivity) z]
              refine Finset.sum_congr rfl fun q _ => ?_
              by_cases hm : z ∈ st q <;> simp [hm]
            rw [heq_s]; exact ENNReal.ofReal_le_ofReal hcap_osc
        rw [hN, add_assoc]; exact add_le_add le_rfl hF
      calc ∑ q ∈ P.squares, _
          ≤ ∑ q ∈ P.squares, ∫⁻ z, (st q).indicator (fun w => ENNReal.ofReal (10 * sinTilt q.angle *
              (if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 w + W1 w)) * ‖psiMode_d1 P τ j w‖)) z :=
            Finset.sum_le_sum hq_e
        _ = ∫⁻ z, ∑ q ∈ P.squares, (st q).indicator (fun w => ENNReal.ofReal (10 * sinTilt q.angle *
              (if sinTilt q.angle ≤ 8 * (16 * Λ) then 1 else G_B q + (2 / 5 : ℝ) * (W0 w + W1 w)) * ‖psiMode_d1 P τ j w‖)) z := by
            rw [lintegral_finset_sum_meas P.squares fun q _ => ?_]
            refine Measurable.indicator (ENNReal.measurable_ofReal.comp ((measurable_const.mul ?_).mul (hreg.2.1 j).norm.measurable)) (hst_m q)
            split_ifs; exact measurable_const; exact measurable_const.add (measurable_const.mul (hW0m.add hW1m))
        _ ≤ ∫⁻ z, (ENNReal.ofReal 10 * ENNReal.ofReal (W_near z * ‖psiMode_d1 P τ j z‖) +
              ENNReal.ofReal 10 * ENNReal.ofReal (W_far z * ‖psiMode_d1 P τ j z‖) +
              ENNReal.ofReal 64 * ENNReal.ofReal ((W0 z + W1 z) * ‖psiMode_d1 P τ j z‖)) := lintegral_mono hpt_sum
        _ = ENNReal.ofReal 10 * (∫⁻ z, ENNReal.ofReal (W_near z * ‖psiMode_d1 P τ j z‖)) +
            ENNReal.ofReal 10 * (∫⁻ z, ENNReal.ofReal (W_far z * ‖psiMode_d1 P τ j z‖)) +
            ENNReal.ofReal 64 * (∫⁻ z, ENNReal.ofReal ((W0 z + W1 z) * ‖psiMode_d1 P τ j z‖)) := by
            have m1 : Measurable (fun z => ENNReal.ofReal 10 * ENNReal.ofReal (W_near z * ‖psiMode_d1 P τ j z‖)) :=
              (ENNReal.measurable_ofReal.comp (hWnear_m.mul (hreg.2.1 j).norm.measurable)).const_mul (ENNReal.ofReal 10)
            have m2 : Measurable (fun z => ENNReal.ofReal 10 * ENNReal.ofReal (W_far z * ‖psiMode_d1 P τ j z‖)) :=
              (ENNReal.measurable_ofReal.comp (hWfar_m.mul (hreg.2.1 j).norm.measurable)).const_mul (ENNReal.ofReal 10)
            have m12 : Measurable (fun z => ENNReal.ofReal 10 * ENNReal.ofReal (W_near z * ‖psiMode_d1 P τ j z‖) +
                ENNReal.ofReal 10 * ENNReal.ofReal (W_far z * ‖psiMode_d1 P τ j z‖)) := m1.add m2
            rw [lintegral_add_left m12, lintegral_add_left m1,
              lintegral_const_mul' _ _ ENNReal.ofReal_ne_top, lintegral_const_mul' _ _ ENNReal.ofReal_ne_top,
              lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
        _ ≤ ENNReal.ofReal 10 * ENNReal.ofReal ((672 * C_sob + 14560 * C_con ^ 2) * τ * D ^ 2) +
            ENNReal.ofReal 10 * ENNReal.ofReal ((35 / 4 : ℝ) * C_mask_weighted * D + 14560 * C_con ^ 2 * τ * D ^ 2) +
            ENNReal.ofReal 64 * ENNReal.ofReal (90 * C_mask * D + 1680 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) :=
            add_le_add (add_le_add (mul_le_mul_of_nonneg_left hnear_pair bot_le) (mul_le_mul_of_nonneg_left hfar_pair bot_le))
              (mul_le_mul_of_nonneg_left (hpair_W j) bot_le)
        _ ≤ ENNReal.ofReal ((90 * C_mask_weighted + 6000 * C_mask) * D +
              (220000 * C_sob + 370000 * C_con ^ 2 + 110000 * (C_con ^ 2 + C_con) * C_mask) * τ * D ^ 2) := by
            rw [← ENNReal.ofReal_mul (by norm_num), ← ENNReal.ofReal_mul (by norm_num), ← ENNReal.ofReal_mul (by norm_num),
              ← ENNReal.ofReal_add (by have := C_sob_pos; have := C_con_pos; positivity)
                (by have := C_mask_weighted_pos; have := C_con_pos; positivity),
              ← ENNReal.ofReal_add (by have := C_sob_pos; have := C_con_pos; have := C_mask_weighted_pos; positivity)
                (by have := C_mask_pos; have := C_con_pos; positivity)]
            refine ENNReal.ofReal_le_ofReal ?_
            have hdiff : ((90 * C_mask_weighted + 6000 * C_mask) * D +
                (220000 * C_sob + 370000 * C_con ^ 2 + 110000 * (C_con ^ 2 + C_con) * C_mask) * τ * D ^ 2) -
                (10 * ((672 * C_sob + 14560 * C_con ^ 2) * τ * D ^ 2) +
                 10 * ((35 / 4 : ℝ) * C_mask_weighted * D + 14560 * C_con ^ 2 * τ * D ^ 2) +
                 64 * (90 * C_mask * D + 1680 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2)) =
                (5 / 2 : ℝ) * C_mask_weighted * D + 240 * C_mask * D +
                213280 * C_sob * τ * D ^ 2 + 78800 * C_con ^ 2 * τ * D ^ 2 +
                2480 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2 := by ring
            have hnn : 0 ≤ (5 / 2 : ℝ) * C_mask_weighted * D + 240 * C_mask * D +
                213280 * C_sob * τ * D ^ 2 + 78800 * C_con ^ 2 * τ * D ^ 2 +
                2480 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2 := by
              have := C_mask_weighted_pos; have := C_mask_pos; have := C_sob_pos; have := C_con_pos; positivity
            linarith only [hdiff, hnn]
    exact (ENNReal.ofReal_le_ofReal_iff (by have := C_mask_weighted_pos; have := C_mask_pos; have := C_sob_pos; have := C_con_pos; positivity)).mp hsum_e
  have hsum_all := Finset.sum_le_sum htile_4B
  simp only [Finset.sum_add_distrib] at hsum_all
  have h0 := hstrip_bound 0; simp only [↓reduceIte] at h0
  have h1 := hstrip_bound 1; simp only [one_ne_zero, ↓reduceIte] at h1
  have heq_rhs : (16 * C_mode * D + 16 * C_mode * τ * D ^ 2) +
      ((90 * C_mask_weighted + 6000 * C_mask) * D +
        (220000 * C_sob + 370000 * C_con ^ 2 + 110000 * (C_con ^ 2 + C_con) * C_mask) * τ * D ^ 2) +
      ((90 * C_mask_weighted + 6000 * C_mask) * D +
        (220000 * C_sob + 370000 * C_con ^ 2 + 110000 * (C_con ^ 2 + C_con) * C_mask) * τ * D ^ 2) =
      (16 * C_mode + 180 * C_mask_weighted + 12000 * C_mask) * D +
      (16 * C_mode + 440000 * C_sob + 740000 * C_con ^ 2 + 220000 * (C_con ^ 2 + C_con) * C_mask) * τ * D ^ 2 := by ring
  linarith only [hsum_all, hmix_sum, h0, h1, heq_rhs]

/-- Term 2 of `diagonal_rigidity`: linear-in-waste bound on
`∑ q ∈ P.squares, ‖ψ_B q * ∫_{q.openRegion} (G x - g0_avg q) * e^{2πi(x₀+x₁)}‖`. -/
private theorem diag_rigidity_term2 {L τ : ℝ} (_hL : 0 < L)
    (P : Packing L)
    {G g0 : (Fin 2 → ℝ) → ℝ} {d1 : Fin 2 → (Fin 2 → ℝ) → ℝ} {d2 : Fin 2 → Fin 2 → (Fin 2 → ℝ) → ℝ}
    (hGc : Continuous G) (hg0c : Continuous g0) (hd1c : ∀ i, Continuous (d1 i)) (hd2c : ∀ i j, Continuous (d2 i j))
    (hGd1 : ∀ i x, HasDerivAt (fun s : ℝ => G (x + s • stdBasis2 i)) (d1 i x) 0)
    (hGd2 : ∀ i j x, HasDerivAt (fun s : ℝ => d1 i (x + s • stdBasis2 j)) (d2 i j x) 0)
    (hd2_L1 : ∀ i j, Integrable (d2 i j) volume ∧ ∫ x, |d2 i j x| ≤ C_mask * wastedArea P)
    (hI3_1 : ∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x| ≤ C_mask_weighted * wastedArea P)
    (hI3_2 : ∀ i, ∑ q ∈ P.squares, sinTilt q.angle * ∫ x in q.openRegion, |d1 i x| ≤ C_mask_weighted * wastedArea P)
    (hpsi_c : Continuous (psiMode P τ)) (hpsi_bd : ∀ x, ‖psiMode P τ x‖ ≤ 1) :
    let D := wastedArea P
    ∑ q ∈ P.squares,
      ‖((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y) *
        ∫ x in q.openRegion, ((G x - ∫ y in q.openRegion, g0 y : ℝ) : ℂ) *
          Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)‖ ≤
      (40 * C_mask + 28 * C_mask_weighted) * D := by
  intro D
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  let e : (Fin 2 → ℝ) → ℂ := fun x => Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)
  have hec : Continuous e := Complex.continuous_exp.comp
    ((continuous_const.mul (Complex.continuous_ofReal.comp ((continuous_apply 0).add (continuous_apply 1)))).mul continuous_const)
  have hen : ∀ x, ‖e x‖ = 1 := fun x => by
    dsimp only [e]
    rw [show (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I : ℂ) = ((2 * Real.pi * (x 0 + x 1) : ℝ) : ℂ) * Complex.I by push_cast; ring,
      Complex.norm_exp_ofReal_mul_I]
  have hψB_le1 : ∀ q : UnitSquare, ‖(25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y‖ ≤ 1 := fun q => by
    rw [norm_mul, show ‖(25 / 4 : ℂ)‖ = 25 / 4 by norm_num]
    have hvol : (volume (squareBox q.center (1 / 5))).toReal = 4 / 25 := by
      rw [squareBox_volume _ (by norm_num), ENNReal.toReal_ofReal (by norm_num)]; norm_num
    have h1 : ‖∫ y in squareBox q.center (1 / 5), psiMode P τ y‖ ≤ 4 / 25 :=
      (norm_integral_le_integral_norm _).trans (by
        calc ∫ y in squareBox q.center (1 / 5), ‖psiMode P τ y‖
            ≤ ∫ _y in squareBox q.center (1 / 5), (1 : ℝ) :=
              setIntegral_mono_on (hpsi_c.norm.continuousOn.integrableOn_compact (squareBox_isCompact _ _))
                (integrableOn_const (by rw [squareBox_volume _ (by norm_num)]; exact ENNReal.ofReal_ne_top))
                (squareBox_measurableSet _ _) fun y _ => hpsi_bd y
          _ = 4 / 25 := by rw [setIntegral_const, Measure.real, hvol, smul_eq_mul, mul_one])
    linarith only [h1]
  have htile : ∀ q ∈ P.squares,
      ‖((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y) *
        ∫ x in q.openRegion, ((G x - ∫ y in q.openRegion, g0 y : ℝ) : ℂ) * e x‖ ≤
      24 * (sinTilt q.angle) ^ 2 * (∫ x in q.openRegion, |G x - g0 x|) +
      (7 / 4 : ℝ) * sinTilt q.angle * (∫ x in q.openRegion, |d1 0 x|) +
      (7 / 4 : ℝ) * sinTilt q.angle * (∫ x in q.openRegion, |d1 1 x|) +
      10 * (∫ z in q.openRegion, (|d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|)) := fun q _ => by
    rw [norm_mul]
    refine ((mul_le_mul_of_nonneg_right (hψB_le1 q) (norm_nonneg _)).trans_eq (one_mul _)).trans ?_
    let G_avg : ℝ := ∫ y in q.openRegion, G y
    let g0_avg : ℝ := ∫ y in q.openRegion, g0 y
    let d0_avg : ℝ := ∫ y in q.openRegion, d1 0 y
    let d1_avg : ℝ := ∫ y in q.openRegion, d1 1 y
    let A_Q : (Fin 2 → ℝ) → ℝ := fun x => G_avg + d0_avg * (x 0 - q.center 0) + d1_avg * (x 1 - q.center 1)
    have hAc : Continuous A_Q :=
      (continuous_const.add (continuous_const.mul ((continuous_apply 0).sub continuous_const))).add
        (continuous_const.mul ((continuous_apply 1).sub continuous_const))
    have hi_c : ∀ f : (Fin 2 → ℝ) → ℂ, Continuous f → IntegrableOn f q.openRegion volume := fun f hf =>
      (hf.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
    have hsp : ∀ x, ((G x - g0_avg : ℝ) : ℂ) * e x =
        ((G_avg - g0_avg : ℝ) : ℂ) * e x + ((d0_avg : ℝ) : ℂ) * (((x 0 - q.center 0 : ℝ) : ℂ) * e x) +
        ((d1_avg : ℝ) : ℂ) * (((x 1 - q.center 1 : ℝ) : ℂ) * e x) + ((G x - A_Q x : ℝ) : ℂ) * e x := fun x => by
      dsimp only [A_Q]; push_cast; ring
    have i1 := hi_c (fun x => ((G_avg - g0_avg : ℝ) : ℂ) * e x) (continuous_const.mul hec)
    have i2 := hi_c (fun x => ((d0_avg : ℝ) : ℂ) * (((x 0 - q.center 0 : ℝ) : ℂ) * e x))
      (continuous_const.mul ((Complex.continuous_ofReal.comp ((continuous_apply 0).sub continuous_const)).mul hec))
    have i3 := hi_c (fun x => ((d1_avg : ℝ) : ℂ) * (((x 1 - q.center 1 : ℝ) : ℂ) * e x))
      (continuous_const.mul ((Complex.continuous_ofReal.comp ((continuous_apply 1).sub continuous_const)).mul hec))
    have i4 := hi_c (fun x => ((G x - A_Q x : ℝ) : ℂ) * e x) ((Complex.continuous_ofReal.comp (hGc.sub hAc)).mul hec)
    have i12 : IntegrableOn (fun x => ((G_avg - g0_avg : ℝ) : ℂ) * e x +
        ((d0_avg : ℝ) : ℂ) * (((x 0 - q.center 0 : ℝ) : ℂ) * e x)) q.openRegion volume := i1.add i2
    have i123 : IntegrableOn (fun x => ((G_avg - g0_avg : ℝ) : ℂ) * e x +
        ((d0_avg : ℝ) : ℂ) * (((x 0 - q.center 0 : ℝ) : ℂ) * e x) +
        ((d1_avg : ℝ) : ℂ) * (((x 1 - q.center 1 : ℝ) : ℂ) * e x)) q.openRegion volume := i12.add i3
    rw [setIntegral_congr_fun q.openRegion_measurableSet fun x _ => hsp x,
      integral_add i123 i4, integral_add i12 i3, integral_add i1 i2,
      integral_const_mul, integral_const_mul, integral_const_mul]
    have hs1 : ‖((G_avg - g0_avg : ℝ) : ℂ) * ∫ x in q.openRegion, e x‖ ≤
        24 * (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x| := by
      rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
      have hdiff : |G_avg - g0_avg| ≤ ∫ x in q.openRegion, |G x - g0 x| := by
        dsimp only [G_avg, g0_avg]
        rw [← integral_sub
          ((hGc.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
          ((hg0c.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)]
        exact abs_integral_le_integral_abs
      have he_eq : ∫ x in q.openRegion, e x =
          Complex.exp (2 * Real.pi * ((q.center 0 + q.center 1 : ℝ) : ℂ) * Complex.I) * (mDiag q.angle : ℂ) := by
        have h := integral_cexp_openRegion_exact q 1 1
        simp only [Complex.ofReal_one, one_mul, neg_mul] at h
        rw [mDiag_eq_signed q.angle] at h
        simpa only [e, Complex.ofReal_add] using h
      have he_norm : ‖∫ x in q.openRegion, e x‖ ≤ 24 * (sinTilt q.angle) ^ 2 := by
        rw [he_eq, norm_mul, show ‖Complex.exp (2 * Real.pi * ((q.center 0 + q.center 1 : ℝ) : ℂ) * Complex.I)‖ = 1 by
          rw [show (2 * Real.pi * ((q.center 0 + q.center 1 : ℝ) : ℂ) * Complex.I : ℂ) = ((2 * Real.pi * (q.center 0 + q.center 1) : ℝ) : ℂ) * Complex.I by push_cast; ring,
            Complex.norm_exp_ofReal_mul_I], one_mul, Complex.norm_real, Real.norm_eq_abs]
        have hm := (mDiag_bounds q.angle).1
        have hθ := unsignedTilt_bounds q.angle
        have hpi : Real.pi < 4 := lt_trans Real.pi_lt_d4 (by norm_num)
        have hθ2s : unsignedTilt q.angle ≤ 2 * sinTilt q.angle := by nlinarith only [hθ.2.2.2.2.2, hpi, (sinTilt_bounds q.angle).1]
        have hsq : (unsignedTilt q.angle) ^ 2 ≤ 4 * (sinTilt q.angle) ^ 2 := by nlinarith only [hθ.1, hθ2s]
        linarith only [hm, hsq]
      calc |G_avg - g0_avg| * ‖∫ x in q.openRegion, e x‖
          ≤ (∫ x in q.openRegion, |G x - g0 x|) * (24 * (sinTilt q.angle) ^ 2) :=
            mul_le_mul hdiff he_norm (norm_nonneg _) (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => abs_nonneg _)
        _ = 24 * (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x| := by ring
    have hs2 : ‖((d0_avg : ℝ) : ℂ) * ∫ x in q.openRegion, ((x 0 - q.center 0 : ℝ) : ℂ) * e x‖ ≤
        (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 0 x| := by
      rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
      have hlin := openRegion_lin_moment_cexp_le q 1 1 (by norm_num) (by norm_num) 0
      simp only [Complex.ofReal_one, one_mul] at hlin
      have hlin' : ‖∫ x in q.openRegion, ((x 0 - q.center 0 : ℝ) : ℂ) * e x‖ ≤ (7 / 4 : ℝ) * sinTilt q.angle := by
        simpa only [e, Complex.ofReal_add] using hlin
      calc |d0_avg| * ‖∫ x in q.openRegion, ((x 0 - q.center 0 : ℝ) : ℂ) * e x‖
          ≤ (∫ x in q.openRegion, |d1 0 x|) * ((7 / 4 : ℝ) * sinTilt q.angle) :=
            mul_le_mul abs_integral_le_integral_abs hlin' (norm_nonneg _) (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => abs_nonneg _)
        _ = (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 0 x| := by ring
    have hs3 : ‖((d1_avg : ℝ) : ℂ) * ∫ x in q.openRegion, ((x 1 - q.center 1 : ℝ) : ℂ) * e x‖ ≤
        (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 1 x| := by
      rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
      have hlin := openRegion_lin_moment_cexp_le q 1 1 (by norm_num) (by norm_num) 1
      simp only [Complex.ofReal_one, one_mul] at hlin
      have hlin' : ‖∫ x in q.openRegion, ((x 1 - q.center 1 : ℝ) : ℂ) * e x‖ ≤ (7 / 4 : ℝ) * sinTilt q.angle := by
        simpa only [e, Complex.ofReal_add] using hlin
      calc |d1_avg| * ‖∫ x in q.openRegion, ((x 1 - q.center 1 : ℝ) : ℂ) * e x‖
          ≤ (∫ x in q.openRegion, |d1 1 x|) * ((7 / 4 : ℝ) * sinTilt q.angle) :=
            mul_le_mul abs_integral_le_integral_abs hlin' (norm_nonneg _) (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => abs_nonneg _)
        _ = (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 1 x| := by ring
    have hs4 : ‖∫ x in q.openRegion, ((G x - A_Q x : ℝ) : ℂ) * e x‖ ≤
        10 * ∫ z in q.openRegion, (|d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|) := by
      have hpoinc := poincare2D_L1_openRegion q hGc (hd1c 0) (hd1c 1)
        (hd2c 0 0) (hd2c 0 1) (hd2c 1 0) (hd2c 1 1)
        (hGd1 0) (hGd1 1) (hGd2 0 0) (hGd2 0 1) (hGd2 1 0) (hGd2 1 1)
      calc ‖∫ x in q.openRegion, ((G x - A_Q x : ℝ) : ℂ) * e x‖
          ≤ ∫ x in q.openRegion, ‖((G x - A_Q x : ℝ) : ℂ) * e x‖ := norm_integral_le_integral_norm _
        _ = ∫ x in q.openRegion, |G x - A_Q x| :=
            setIntegral_congr_fun q.openRegion_measurableSet fun x _ => by
              rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, hen, mul_one]
        _ ≤ 10 * ∫ z in q.openRegion, (|d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|) := hpoinc
    have htri1 := norm_add_le (((G_avg - g0_avg : ℝ) : ℂ) * (∫ x in q.openRegion, e x) +
        ((d0_avg : ℝ) : ℂ) * (∫ x in q.openRegion, ((x 0 - q.center 0 : ℝ) : ℂ) * e x) +
        ((d1_avg : ℝ) : ℂ) * (∫ x in q.openRegion, ((x 1 - q.center 1 : ℝ) : ℂ) * e x))
      (∫ x in q.openRegion, ((G x - A_Q x : ℝ) : ℂ) * e x)
    have htri2 := norm_add_le (((G_avg - g0_avg : ℝ) : ℂ) * (∫ x in q.openRegion, e x) +
        ((d0_avg : ℝ) : ℂ) * (∫ x in q.openRegion, ((x 0 - q.center 0 : ℝ) : ℂ) * e x))
      (((d1_avg : ℝ) : ℂ) * ∫ x in q.openRegion, ((x 1 - q.center 1 : ℝ) : ℂ) * e x)
    have htri3 := norm_add_le (((G_avg - g0_avg : ℝ) : ℂ) * ∫ x in q.openRegion, e x)
      (((d0_avg : ℝ) : ℂ) * ∫ x in q.openRegion, ((x 0 - q.center 0 : ℝ) : ℂ) * e x)
    linarith only [htri1, htri2, htri3, hs1, hs2, hs3, hs4]
  have hsum_d2 : ∑ q ∈ P.squares, ∫ z in q.openRegion, (|d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|) ≤
      4 * C_mask * D := by
    have hi00 : Integrable (fun z => |d2 0 0 z|) volume := (hd2_L1 0 0).1.abs
    have hi01 : Integrable (fun z => |d2 0 1 z|) volume := (hd2_L1 0 1).1.abs
    have hi10 : Integrable (fun z => |d2 1 0 z|) volume := (hd2_L1 1 0).1.abs
    have hi11 : Integrable (fun z => |d2 1 1 z|) volume := (hd2_L1 1 1).1.abs
    have hi00_01 : Integrable (fun z => |d2 0 0 z| + |d2 0 1 z|) volume := hi00.add hi01
    have hi00_10 : Integrable (fun z => |d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z|) volume := hi00_01.add hi10
    have hH_int : Integrable (fun z => |d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|) volume := hi00_10.add hi11
    rw [← integral_biUnion_finset P.squares (fun q _ => q.openRegion_measurableSet) P.pairwiseDisjoint (fun _ _ => hH_int.integrableOn)]
    calc ∫ z in ⋃ q ∈ P.squares, q.openRegion, (|d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|)
        ≤ ∫ z, (|d2 0 0 z| + |d2 0 1 z| + |d2 1 0 z| + |d2 1 1 z|) :=
          setIntegral_le_integral hH_int (Eventually.of_forall fun _ => by positivity)
      _ = (∫ z, |d2 0 0 z|) + (∫ z, |d2 0 1 z|) + (∫ z, |d2 1 0 z|) + (∫ z, |d2 1 1 z|) := by
          rw [integral_add hi00_10 hi11, integral_add hi00_01 hi10, integral_add hi00 hi01]
      _ ≤ 4 * C_mask * D := by linarith only [(hd2_L1 0 0).2, (hd2_L1 0 1).2, (hd2_L1 1 0).2, (hd2_L1 1 1).2]
  have hsum := Finset.sum_le_sum htile
  simp only [Finset.sum_add_distrib, ← Finset.mul_sum] at hsum
  have hA : ∑ q ∈ P.squares, 24 * (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x| ≤ 24 * C_mask_weighted * D := by
    have heq : (∑ q ∈ P.squares, 24 * (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x|) =
        24 * ∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 * ∫ x in q.openRegion, |G x - g0 x| := by
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun _ _ => by ring
    rw [heq]; linarith only [hI3_1]
  have hB0 : ∑ q ∈ P.squares, (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 0 x| ≤ (7 / 4 : ℝ) * C_mask_weighted * D := by
    have heq : (∑ q ∈ P.squares, (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 0 x|) =
        (7 / 4 : ℝ) * ∑ q ∈ P.squares, sinTilt q.angle * ∫ x in q.openRegion, |d1 0 x| := by
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun _ _ => by ring
    rw [heq]; linarith only [hI3_2 0]
  have hB1 : ∑ q ∈ P.squares, (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 1 x| ≤ (7 / 4 : ℝ) * C_mask_weighted * D := by
    have heq : (∑ q ∈ P.squares, (7 / 4 : ℝ) * sinTilt q.angle * ∫ x in q.openRegion, |d1 1 x|) =
        (7 / 4 : ℝ) * ∑ q ∈ P.squares, sinTilt q.angle * ∫ x in q.openRegion, |d1 1 x| := by
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun _ _ => by ring
    rw [heq]; linarith only [hI3_2 1]
  have hnn_w : 0 ≤ C_mask_weighted * D := mul_nonneg C_mask_weighted_pos.le hD_nn
  linarith only [hsum, hA, hB0, hB1, hsum_d2, hnn_w]

/-- Main-term signal extraction for `diagonal_rigidity`: extracts
`(1/4) * ∑_{sinTilt ≤ Λ} (unsignedTilt q.angle)^2` from `-Re (∑ q, g0_avg q * ψ_B q * ∫_q e)`. -/
private theorem diag_rigidity_main_term {L τ Λ : ℝ}
    (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32) (hΛ0 : 0 < Λ) (hΛ_hi : Λ ≤ 1 / 10000) (hτ_sq : τ ^ 2 = Λ)
    (P : Packing L) {g0 : (Fin 2 → ℝ) → ℝ}
    (hg0c : Continuous g0) (hg0r : ∀ x, 0 ≤ g0 x ∧ g0 x ≤ 1)
    (hI2_1 : ∀ q ∈ P.squares, 16 * Λ ≤ sinTilt q.angle → ∀ x ∈ q.openRegion, g0 x = 0)
    (hI2_2 : ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ (16 * Λ) / 16),
      (1 - ∫ x in q.openRegion, g0 x) * (sinTilt q.angle) ^ 2 ≤ C_mask_weighted * wastedArea P) :
    let D := wastedArea P
    (1 / 4 : ℝ) * ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ Λ), (unsignedTilt q.angle) ^ 2 ≤
      -(∑ q ∈ P.squares,
        (((∫ y in q.openRegion, g0 y : ℝ) : ℂ) *
          ((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y)) *
          ∫ x in q.openRegion, Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)).re +
      C_mask_weighted * D + (150 * C_mode + 1200 * C_pred) * τ * D ^ 2 := by
  intro D
  classical
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hΛ'0 : 0 < 8 * Λ := by positivity
  have hΛ'_le_τ : 8 * Λ ≤ τ := by
    have hτ100 : τ ≤ 1 / 100 := by nlinarith only [hτ_sq, hΛ_hi, hτ0]
    nlinarith only [hτ_sq, hτ100, hτ0]
  have hsm := smoothed_mode_bounds hL hτ0 hτ1 hΛ'0 hΛ'_le_τ P
  have hpred := weighted_phase_prediction_error hL hΛ'0 hτ0 hτ1 P
  have hu_props := uHoriz_uVert_props P
  have hpsi_c : Continuous (psiMode P τ) := hsm.1.1
  have huPred_norm : ∀ y, ‖uPred P τ y‖ = 1 := fun y => by
    unfold uPred
    rw [show (2 * Real.pi * ((phiHoriz P τ y + phiVert P τ y : ℝ) : ℂ) * Complex.I : ℂ) =
      ((2 * Real.pi * (phiHoriz P τ y + phiVert P τ y) : ℝ) : ℂ) * Complex.I by push_cast; ring,
      Complex.norm_exp_ofReal_mul_I]
  let e_c : UnitSquare → ℂ := fun q => Complex.exp (2 * Real.pi * ((q.center 0 + q.center 1 : ℝ) : ℂ) * Complex.I)
  have hec_norm : ∀ q, ‖e_c q‖ = 1 := fun q => by
    dsimp only [e_c]
    rw [show (2 * Real.pi * ((q.center 0 + q.center 1 : ℝ) : ℂ) * Complex.I : ℂ) =
      ((2 * Real.pi * (q.center 0 + q.center 1) : ℝ) : ℂ) * Complex.I by push_cast; ring,
      Complex.norm_exp_ofReal_mul_I]
  let g0_avg : UnitSquare → ℝ := fun q => ∫ y in q.openRegion, g0 y
  have hg0_range : ∀ q, 0 ≤ g0_avg q ∧ g0_avg q ≤ 1 := fun q =>
    ⟨setIntegral_nonneg q.openRegion_measurableSet fun _ _ => (hg0r _).1,
     by calc ∫ y in q.openRegion, g0 y ≤ ∫ _y in q.openRegion, (1 : ℝ) :=
              setIntegral_mono_on ((hg0c.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion)
                (integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top))
                q.openRegion_measurableSet fun _ _ => (hg0r _).2
          _ = 1 := by rw [setIntegral_const, Measure.real, q.volume_openRegion, ENNReal.toReal_one, one_smul]⟩
  have hre_tile : ∀ q : UnitSquare,
      -((((g0_avg q : ℝ) : ℂ) * ((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y)) *
        ∫ x in q.openRegion, Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)).re =
      g0_avg q * (-mDiag q.angle) *
        ((25 / 4 : ℝ) * ∫ y in squareBox q.center (1 / 5), (psiMode P τ y * e_c q).re) := fun q => by
    have heq := integral_cexp_openRegion_exact q 1 1
    simp only [Complex.ofReal_one, one_mul, neg_mul] at heq
    rw [mDiag_eq_signed q.angle] at heq
    have heq' : ∫ x in q.openRegion, Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I) =
        e_c q * (mDiag q.angle : ℂ) := by simpa only [e_c, Complex.ofReal_add] using heq
    rw [heq']
    have hmul_assoc : ((g0_avg q : ℝ) : ℂ) * ((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y) * (e_c q * (mDiag q.angle : ℂ)) =
        (((g0_avg q * mDiag q.angle * (25 / 4 : ℝ) : ℝ) : ℂ)) * ∫ y in squareBox q.center (1 / 5), (psiMode P τ y * e_c q) := by
      rw [integral_mul_const]; push_cast; ring
    rw [hmul_assoc, Complex.re_ofReal_mul]
    have hi : IntegrableOn (fun y => psiMode P τ y * e_c q) (squareBox q.center (1 / 5)) volume :=
      (hpsi_c.mul continuous_const).continuousOn.integrableOn_compact (squareBox_isCompact _ _)
    have hre_comm : (∫ y in squareBox q.center (1 / 5), psiMode P τ y * e_c q).re =
        ∫ y in squareBox q.center (1 / 5), (psiMode P τ y * e_c q).re := by
      simpa only [Complex.reCLM_apply] using (Complex.reCLM.integral_comp_comm hi).symm
    rw [hre_comm]; ring
  -- Phase stability on `B_q = squareBox q.center (1 / 5)` for `sinTilt q.angle < 16 * Λ`
  let errF : (Fin 2 → ℝ) → ℝ := fun y =>
    (rhoLambda P (8 * Λ) y) ^ 2 *
      (‖psiMode P τ y - uPred P τ y‖ + ‖uHoriz P y * uVert P y - wHoriz P τ y * wVert P τ y‖)
  have herrF_int : Integrable errF volume ∧ ∫ y, errF y ≤ (C_mode + 8 * C_pred) * τ * D ^ 2 := by
    have hsp : errF = fun y => (rhoLambda P (8 * Λ) y) ^ 2 * ‖psiMode P τ y - uPred P τ y‖ +
        (rhoLambda P (8 * Λ) y) ^ 2 * ‖uHoriz P y * uVert P y - wHoriz P τ y * wVert P τ y‖ := funext fun y => mul_add _ _ _
    rw [hsp]
    refine ⟨hsm.2.2.2.1.1.add hpred.2.1, ?_⟩
    rw [integral_add hsm.2.2.2.1.1 hpred.2.1]
    have h8 : 8 * Λ / τ = 8 * τ := by rw [← hτ_sq]; field_simp [hτ0.ne']
    have h2 := hpred.2.2; rw [h8] at h2
    linarith only [hsm.2.2.2.1.2, h2]
  have htile_lb : ∀ q ∈ P.squares,
      (if sinTilt q.angle ≤ Λ then (1 / 4 : ℝ) * g0_avg q * (unsignedTilt q.angle) ^ 2 else 0) ≤
      g0_avg q * (-mDiag q.angle) *
        ((25 / 4 : ℝ) * ∫ y in squareBox q.center (1 / 5), (psiMode P τ y * e_c q).re) +
      150 * ∫ y in q.openRegion, errF y := fun q hq => by
    by_cases hbig : 16 * Λ ≤ sinTilt q.angle
    · have hg0z : g0_avg q = 0 := by
        dsimp only [g0_avg]
        rw [setIntegral_congr_fun q.openRegion_measurableSet (hI2_1 q hq hbig), integral_zero]
      have hnot : ¬ sinTilt q.angle ≤ Λ := by linarith only [hbig, hΛ0]
      simp only [hnot, ↓reduceIte, hg0z, zero_mul, zero_add]
      exact mul_nonneg (by norm_num) (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => mul_nonneg (sq_nonneg _) (by positivity))
    · push Not at hbig
      have hθ := unsignedTilt_bounds q.angle
      have hpi : Real.pi < 4 := lt_trans Real.pi_lt_d4 (by norm_num)
      have hθ2s : unsignedTilt q.angle ≤ 2 * sinTilt q.angle := by nlinarith only [hθ.2.2.2.2.2, hpi, (sinTilt_bounds q.angle).1]
      have hθ_small : unsignedTilt q.angle ≤ 1 / 100 := by linarith only [hθ2s, hbig, hΛ_hi]
      have hm_neg : (1 / 2 : ℝ) * (unsignedTilt q.angle) ^ 2 ≤ -mDiag q.angle := by linarith only [(mDiag_bounds q.angle).2 hθ_small]
      have hm_nn : 0 ≤ -mDiag q.angle := le_trans (by positivity) hm_neg
      have hm_hi : -mDiag q.angle ≤ 24 * (sinTilt q.angle) ^ 2 := by
        have habs := (mDiag_bounds q.angle).1
        have hsq : (unsignedTilt q.angle) ^ 2 ≤ 4 * (sinTilt q.angle) ^ 2 := by nlinarith only [hθ.1, hθ2s]
        have hneg : -mDiag q.angle ≤ |mDiag q.angle| := neg_le_abs _
        linarith only [hneg, habs, hsq]
      have hB_sub : squareBox q.center (1 / 5) ⊆ q.openRegion :=
        (squareBox_oneFifth_subset_innerBox q).trans q.innerBox_props.2.1
      have hpt_re : ∀ y ∈ squareBox q.center (1 / 5),
          (1 / 2 : ℝ) - (‖psiMode P τ y - uPred P τ y‖ + ‖uHoriz P y * uVert P y - wHoriz P τ y * wVert P τ y‖) ≤
            (psiMode P τ y * e_c q).re := fun y hy => by
        have hyq : y ∈ q.openRegion := hB_sub hy
        have huHV : uHoriz P y * uVert P y =
            Complex.exp (2 * Real.pi * ((y 0 - q.canonLocal y 0 + y 1 - q.canonLocal y 1 : ℝ) : ℂ) * Complex.I) := by
          rw [(hu_props.2.2.2.1 q hq y hyq).1, (hu_props.2.2.2.1 q hq y hyq).2, ← Complex.exp_add]
          have harg : 2 * Real.pi * (y 0 - q.canonLocal y 0 - 1 / 2) * Complex.I +
              2 * Real.pi * (y 1 - q.canonLocal y 1 - 1 / 2) * Complex.I =
              2 * Real.pi * ((y 0 - q.canonLocal y 0 + y 1 - q.canonLocal y 1 : ℝ) : ℂ) * Complex.I +
              ((-1 : ℤ) : ℂ) * (2 * Real.pi * Complex.I) := by push_cast; ring
          rw [harg, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one]
        have hΔ_bd : |(y 0 - q.canonLocal y 0 + y 1 - q.canonLocal y 1) - (q.center 0 + q.center 1)| ≤ (4 / 5 : ℝ) * sinTilt q.angle := by
          have hcs := cosTilt_sq_add_sinTilt_sq q.angle
          have hb := sinTilt_bounds q.angle
          have h1mc : 0 ≤ 1 - cosTilt q.angle ∧ 1 - cosTilt q.angle ≤ sinTilt q.angle := by
            have hnn : 0 ≤ cosTilt q.angle := le_trans (by positivity) hb.2.2.1
            have hle1 : sinTilt q.angle ≤ 1 := hb.2.1.trans (div_le_one_of_le₀
              (by calc (1 : ℝ) = Real.sqrt 1 := by simp
                    _ ≤ Real.sqrt 2 := Real.sqrt_le_sqrt (by norm_num)) (Real.sqrt_nonneg _))
            exact ⟨by linarith only [hb.2.2.2], by nlinarith only [hcs, hnn, hb.1, hle1]⟩
          have hform : (y 0 - q.canonLocal y 0 + y 1 - q.canonLocal y 1) - (q.center 0 + q.center 1) =
              ((1 - cosTilt q.angle) + signedSin q.angle) * (y 0 - q.center 0) +
              ((1 - cosTilt q.angle) - signedSin q.angle) * (y 1 - q.center 1) := by
            unfold UnitSquare.canonLocal; simp [vec2]; ring
          rw [hform]
          have htri := abs_add_le (((1 - cosTilt q.angle) + signedSin q.angle) * (y 0 - q.center 0))
            (((1 - cosTilt q.angle) - signedSin q.angle) * (y 1 - q.center 1))
          rw [abs_mul, abs_mul] at htri
          have ha : |(1 - cosTilt q.angle) + signedSin q.angle| ≤ 2 * sinTilt q.angle := by
            have h1 := abs_add_le (1 - cosTilt q.angle) (signedSin q.angle)
            rw [abs_of_nonneg h1mc.1, abs_signedSin_eq] at h1; linarith only [h1, h1mc.2]
          have hb' : |(1 - cosTilt q.angle) - signedSin q.angle| ≤ 2 * sinTilt q.angle := by
            have h1 := abs_sub (1 - cosTilt q.angle) (signedSin q.angle)
            rw [abs_of_nonneg h1mc.1, abs_signedSin_eq] at h1; linarith only [h1, h1mc.2]
          have hm1 := mul_le_mul ha hy.1 (abs_nonneg _) (mul_nonneg (by norm_num) hb.1)
          have hm2 := mul_le_mul hb' hy.2 (abs_nonneg _) (mul_nonneg (by norm_num) hb.1)
          linarith only [htri, hm1, hm2]
        have he_diff : ‖e_c q - uHoriz P y * uVert P y‖ ≤ 1 / 2 := by
          rw [huHV]; dsimp only [e_c]
          let Δ : ℝ := (y 0 - q.canonLocal y 0 + y 1 - q.canonLocal y 1) - (q.center 0 + q.center 1)
          have hfac : Complex.exp (2 * Real.pi * ((q.center 0 + q.center 1 : ℝ) : ℂ) * Complex.I) -
              Complex.exp (2 * Real.pi * ((y 0 - q.canonLocal y 0 + y 1 - q.canonLocal y 1 : ℝ) : ℂ) * Complex.I) =
              -(Complex.exp (2 * Real.pi * ((q.center 0 + q.center 1 : ℝ) : ℂ) * Complex.I) *
                (Complex.exp (((2 * Real.pi * Δ : ℝ) : ℂ) * Complex.I) - 1)) := by
            rw [mul_sub, mul_one, ← Complex.exp_add]
            have harg : 2 * Real.pi * ((q.center 0 + q.center 1 : ℝ) : ℂ) * Complex.I + ((2 * Real.pi * Δ : ℝ) : ℂ) * Complex.I =
                2 * Real.pi * ((y 0 - q.canonLocal y 0 + y 1 - q.canonLocal y 1 : ℝ) : ℂ) * Complex.I := by
              dsimp only [Δ]; push_cast; ring
            rw [harg]; ring
          rw [hfac, norm_neg, norm_mul, hec_norm q, one_mul]
          have h1 := norm_cexp_I_sub_one_le (2 * Real.pi * Δ)
          rw [abs_mul, abs_of_pos (by positivity : (0 : ℝ) < 2 * Real.pi)] at h1
          have hpi7 : 2 * Real.pi ≤ 7 := by linarith only [Real.pi_lt_d2]
          have hΔ_num : |Δ| ≤ 1 / 500 := by dsimp only [Δ]; linarith only [hΔ_bd, hbig, hΛ_hi]
          nlinarith only [h1, hΔ_num, hpi7, abs_nonneg Δ, Real.pi_pos]
        have hdecomp : psiMode P τ y * e_c q - 1 =
            (psiMode P τ y - uPred P τ y) * e_c q +
            uPred P τ y * (e_c q - uHoriz P y * uVert P y) +
            (uHoriz P y * uVert P y * uPred P τ y - 1) := by ring
        have hdist : ‖psiMode P τ y * e_c q - 1‖ ≤
            ‖psiMode P τ y - uPred P τ y‖ + 1 / 2 + ‖uHoriz P y * uVert P y - wHoriz P τ y * wVert P τ y‖ := by
          rw [hdecomp]
          have h1 := norm_add_le ((psiMode P τ y - uPred P τ y) * e_c q + uPred P τ y * (e_c q - uHoriz P y * uVert P y))
            (uHoriz P y * uVert P y * uPred P τ y - 1)
          have h2 := norm_add_le ((psiMode P τ y - uPred P τ y) * e_c q) (uPred P τ y * (e_c q - uHoriz P y * uVert P y))
          rw [hpred.1 y] at h1
          rw [norm_mul, hec_norm q, mul_one, norm_mul, huPred_norm y, one_mul] at h2
          linarith only [h1, h2, he_diff]
        have hre_ge : 1 - (psiMode P τ y * e_c q).re ≤ ‖psiMode P τ y * e_c q - 1‖ := by
          have h1 : ((1 : ℂ) - psiMode P τ y * e_c q).re ≤ ‖(1 : ℂ) - psiMode P τ y * e_c q‖ := Complex.re_le_norm _
          rw [norm_sub_rev] at h1; simpa using h1
        linarith only [hre_ge, hdist]
      have hvolB : (volume (squareBox q.center (1 / 5))).toReal = 4 / 25 := by
        rw [squareBox_volume _ (by norm_num), ENNReal.toReal_ofReal (by norm_num)]; norm_num
      have hrho_eq : ∀ y ∈ squareBox q.center (1 / 5), rhoLambda P (8 * Λ) y = sinTilt q.angle := fun y hy => by
        have hyq : y ∈ q.openRegion := hB_sub hy
        unfold rhoLambda tileField
        rw [Finset.sum_eq_single q
          (fun q' hq' hne => Set.indicator_of_notMem (fun h => Set.disjoint_left.mp (P.pairwiseDisjoint hq' hq hne) h hyq) _)
          (fun h => absurd hq h), Set.indicator_of_mem hyq]
        unfold truncSinWeight; exact min_eq_left (by linarith only [hbig])
      have havg_re : (1 / 2 : ℝ) * (sinTilt q.angle) ^ 2 ≤
          (sinTilt q.angle) ^ 2 * ((25 / 4 : ℝ) * ∫ y in squareBox q.center (1 / 5), (psiMode P τ y * e_c q).re) +
          (25 / 4 : ℝ) * ∫ y in q.openRegion, errF y := by
        have hpt_s : ∀ y ∈ squareBox q.center (1 / 5),
            (1 / 2 : ℝ) * (sinTilt q.angle) ^ 2 ≤ (sinTilt q.angle) ^ 2 * (psiMode P τ y * e_c q).re + errF y := fun y hy => by
          dsimp only [errF]; rw [hrho_eq y hy]
          have := mul_le_mul_of_nonneg_left (hpt_re y hy) (sq_nonneg (sinTilt q.angle))
          linarith only [this]
        have hiL : IntegrableOn (fun _ : Fin 2 → ℝ => (1 / 2 : ℝ) * (sinTilt q.angle) ^ 2) (squareBox q.center (1 / 5)) volume :=
          integrableOn_const (by rw [squareBox_volume _ (by norm_num)]; exact ENNReal.ofReal_ne_top)
        have hiR1 : IntegrableOn (fun y => (sinTilt q.angle) ^ 2 * (psiMode P τ y * e_c q).re) (squareBox q.center (1 / 5)) volume :=
          (continuous_const.mul (Complex.continuous_re.comp (hpsi_c.mul continuous_const))).continuousOn.integrableOn_compact (squareBox_isCompact _ _)
        have hiR2 : IntegrableOn errF (squareBox q.center (1 / 5)) volume := herrF_int.1.integrableOn
        have hiR : IntegrableOn (fun y => (sinTilt q.angle) ^ 2 * (psiMode P τ y * e_c q).re + errF y)
            (squareBox q.center (1 / 5)) volume := hiR1.add hiR2
        have hint_le := setIntegral_mono_on hiL hiR (squareBox_measurableSet _ _) hpt_s
        rw [setIntegral_const, Measure.real, hvolB, smul_eq_mul, integral_add hiR1 hiR2, integral_const_mul] at hint_le
        have herr_mono : ∫ y in squareBox q.center (1 / 5), errF y ≤ ∫ y in q.openRegion, errF y :=
          setIntegral_mono_set herrF_int.1.integrableOn (Eventually.of_forall fun _ => mul_nonneg (sq_nonneg _) (by positivity))
            (Eventually.of_forall hB_sub)
        linarith only [hint_le, herr_mono]
      have hscaled : (1 / 2 : ℝ) * g0_avg q * (-mDiag q.angle) ≤
          g0_avg q * (-mDiag q.angle) * ((25 / 4 : ℝ) * ∫ y in squareBox q.center (1 / 5), (psiMode P τ y * e_c q).re) +
          150 * ∫ y in q.openRegion, errF y := by
        by_cases hs0 : sinTilt q.angle = 0
        · have hm0 : -mDiag q.angle = 0 := by rw [hs0] at hm_hi; linarith only [hm_nn, hm_hi]
          rw [hm0]; simp only [mul_zero, zero_mul, zero_add]
          exact mul_nonneg (by norm_num) (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => mul_nonneg (sq_nonneg _) (by positivity))
        · have hs2_pos : 0 < (sinTilt q.angle) ^ 2 := sq_pos_of_ne_zero hs0
          have hcoef_nn : 0 ≤ g0_avg q * (-mDiag q.angle) / (sinTilt q.angle) ^ 2 :=
            div_nonneg (mul_nonneg (hg0_range q).1 hm_nn) hs2_pos.le
          have hcoef_le : g0_avg q * (-mDiag q.angle) / (sinTilt q.angle) ^ 2 ≤ 24 := by
            rw [div_le_iff₀ hs2_pos]
            have h1 := mul_le_mul (hg0_range q).2 hm_hi hm_nn zero_le_one
            linarith only [h1]
          have hmul := mul_le_mul_of_nonneg_left havg_re hcoef_nn
          have hL_eq : g0_avg q * (-mDiag q.angle) / (sinTilt q.angle) ^ 2 * ((1 / 2 : ℝ) * (sinTilt q.angle) ^ 2) =
              (1 / 2 : ℝ) * g0_avg q * (-mDiag q.angle) := by field_simp [hs2_pos.ne']
          have hR1_eq : g0_avg q * (-mDiag q.angle) / (sinTilt q.angle) ^ 2 *
              ((sinTilt q.angle) ^ 2 * ((25 / 4 : ℝ) * ∫ y in squareBox q.center (1 / 5), (psiMode P τ y * e_c q).re)) =
              g0_avg q * (-mDiag q.angle) * ((25 / 4 : ℝ) * ∫ y in squareBox q.center (1 / 5), (psiMode P τ y * e_c q).re) := by
            rw [← mul_assoc, div_mul_cancel₀ _ hs2_pos.ne']
          rw [mul_add, hL_eq, hR1_eq] at hmul
          have herr_nn : 0 ≤ (25 / 4 : ℝ) * ∫ y in q.openRegion, errF y :=
            mul_nonneg (by norm_num) (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => mul_nonneg (sq_nonneg _) (by positivity))
          have hR2_le : g0_avg q * (-mDiag q.angle) / (sinTilt q.angle) ^ 2 * ((25 / 4 : ℝ) * ∫ y in q.openRegion, errF y) ≤
              150 * ∫ y in q.openRegion, errF y := by
            have := mul_le_mul_of_nonneg_right hcoef_le herr_nn; linarith only [this]
          linarith only [hmul, hR2_le]
      split_ifs with hle
      · have h1 := mul_le_mul_of_nonneg_left hm_neg (mul_nonneg (by norm_num : (0 : ℝ) ≤ 1 / 2) (hg0_range q).1)
        linarith only [h1, hscaled]
      · have hnn : 0 ≤ (1 / 2 : ℝ) * g0_avg q * (-mDiag q.angle) := mul_nonneg (mul_nonneg (by norm_num) (hg0_range q).1) hm_nn
        linarith only [hnn, hscaled]
  have hsum_lb := Finset.sum_le_sum htile_lb
  simp only [Finset.sum_add_distrib, ← Finset.mul_sum] at hsum_lb
  have hre_sum : -(∑ q ∈ P.squares,
      (((g0_avg q : ℝ) : ℂ) * ((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y)) *
        ∫ x in q.openRegion, Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)).re =
      ∑ q ∈ P.squares, g0_avg q * (-mDiag q.angle) *
        ((25 / 4 : ℝ) * ∫ y in squareBox q.center (1 / 5), (psiMode P τ y * e_c q).re) := by
    rw [Complex.re_sum, ← Finset.sum_neg_distrib]
    exact Finset.sum_congr rfl fun q _ => hre_tile q
  have herr_sum : ∑ q ∈ P.squares, ∫ y in q.openRegion, errF y ≤ (C_mode + 8 * C_pred) * τ * D ^ 2 := by
    rw [← integral_biUnion_finset P.squares (fun q _ => q.openRegion_measurableSet) P.pairwiseDisjoint (fun _ _ => herrF_int.1.integrableOn)]
    exact (setIntegral_le_integral herrF_int.1 (Eventually.of_forall fun _ => mul_nonneg (sq_nonneg _) (by positivity))).trans herrF_int.2
  have hcollar : (1 / 4 : ℝ) * ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ Λ), (unsignedTilt q.angle) ^ 2 -
      ∑ q ∈ P.squares, (if sinTilt q.angle ≤ Λ then (1 / 4 : ℝ) * g0_avg q * (unsignedTilt q.angle) ^ 2 else 0) ≤
      C_mask_weighted * D := by
    rw [Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.mul_sum, ← Finset.sum_sub_distrib]
    have hfilt_eq : P.squares.filter (fun q => sinTilt q.angle ≤ (16 * Λ) / 16) =
        P.squares.filter (fun q => sinTilt q.angle ≤ Λ) := by congr 1; ext q; ring_nf
    rw [hfilt_eq] at hI2_2
    refine (Finset.sum_le_sum fun q _ => ?_).trans hI2_2
    have hθ := unsignedTilt_bounds q.angle
    have hpi : Real.pi < 4 := lt_trans Real.pi_lt_d4 (by norm_num)
    have hθ2s : unsignedTilt q.angle ≤ 2 * sinTilt q.angle := by nlinarith only [hθ.2.2.2.2.2, hpi, (sinTilt_bounds q.angle).1]
    have hsq : (unsignedTilt q.angle) ^ 2 ≤ 4 * (sinTilt q.angle) ^ 2 := by nlinarith only [hθ.1, hθ2s]
    have h1mg : 0 ≤ 1 - g0_avg q := by linarith only [(hg0_range q).2]
    dsimp only [g0_avg] at h1mg ⊢
    nlinarith only [h1mg, hsq]
  rw [hre_sum]; linarith only [hsum_lb, herr_sum, hcollar]

/-! ## Section 3: Main Theorems (`diagonal_rigidity`, `phase_defect_area_bound`, `A_003_card_bound`) -/

/-- **Diagonal Rigidity (`diagonal_rigidity`)**: for every `k ≥ 2`, `δ ∈ (0, 1/2]`,
packing `P : Packing (k - δ)`, and `δ^2 / (k - δ)^2 ≤ Λ ≤ 1 / 10000`,
`∑_{sinTilt q.angle ≤ Λ} (unsignedTilt q.angle)^2 ≤ C_rig1 * D + C_rig2 * √Λ * D^2`. -/
theorem diagonal_rigidity {k : ℕ} (hk : 2 ≤ k) {δ Λ : ℝ}
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (P : Packing ((k : ℝ) - δ))
    (hΛ_lo : δ ^ 2 / ((k : ℝ) - δ) ^ 2 ≤ Λ) (hΛ_hi : Λ ≤ 1 / 10000) :
    let D := wastedArea P
    ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ Λ), (unsignedTilt q.angle) ^ 2 ≤
      C_rig1 * D + C_rig2 * Real.sqrt Λ * D ^ 2 := by
  intro D
  classical
  let L : ℝ := (k : ℝ) - δ
  let τ : ℝ := Real.sqrt Λ
  have hkR : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hL : 0 < L := by dsimp only [L]; linarith only [hkR, hδ1]
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hΛ0 : 0 < Λ := lt_of_lt_of_le (by positivity) hΛ_lo
  have hτ0 : 0 < τ := Real.sqrt_pos.mpr hΛ0
  have hτ_sq : τ ^ 2 = Λ := Real.sq_sqrt hΛ0.le
  have hτ_le100 : τ ≤ 1 / 100 := by
    calc τ = Real.sqrt Λ := rfl
      _ ≤ Real.sqrt ((1 / 100 : ℝ) ^ 2) := Real.sqrt_le_sqrt (by linarith only [hΛ_hi])
      _ = 1 / 100 := Real.sqrt_sq (by norm_num)
  have hτ1 : τ ≤ 1 / 32 := hτ_le100.trans (by norm_num)
  have ha0 : 0 < 16 * Λ := by positivity
  have ha1 : 16 * Λ ≤ 1 / 8 := by linarith only [hΛ_hi]
  have hΛ'0 : 0 < 8 * Λ := by positivity
  have hΛ'_le_τ : 8 * Λ ≤ τ := by nlinarith only [hτ_sq, hτ_le100, hτ0]
  have hreg := (smoothed_mode_bounds hL hτ0 hτ1 hΛ'0 hΛ'_le_τ P).1
  rcases levelSetMask_bundle hL ha0 ha1 P with
    ⟨G, g0, d1, d2, d3, hCont, hProps, hDeriv, hI1, hI2, hI3, hI4⟩
  have hStepA := diag_rigidity_ibp_upper hk hδ0 hδ1 P hΛ_lo hΛ_hi
    hCont.1 hCont.2.2.1 hCont.2.2.2.1 hProps.1 hProps.2.2.1
    hDeriv.1 hDeriv.2.1 hI1.1 hI1.2.1 hI1.2.2.1
  rcases diag_rigidity_W_and_term4A hL hτ0 hτ1 hΛ0 hτ_sq ha1 P
    hCont.1 hCont.2.2.1 hCont.2.2.2.1 hCont.2.2.2.2 hProps.2.2.1
    hDeriv.1 hDeriv.2.1 hDeriv.2.2 hI1.1 hI1.2.1 hI1.2.2.1 hI1.2.2.2 with
    ⟨W0, W1, hW0m, hW1m, hW0nn, hW1nn, hW0inf, hW1inf, hWdom, hpair_W, hTerm4A⟩
  have hTerm4B := diag_rigidity_term4B hL hτ0 hτ1 hΛ0 hτ_sq ha1 P
    hCont.1 hCont.2.2.1 hProps.1 hDeriv.1 hI4 hW0m hW1m hW0nn hW1nn hW0inf hW1inf hWdom hpair_W
  have hTerm2 := diag_rigidity_term2 hL P hCont.1 hCont.2.1 hCont.2.2.1 hCont.2.2.2.1
    hDeriv.1 hDeriv.2.1 hI1.2.2.1 hI3.1 hI3.2 hreg.1 hreg.2.2.2.1
  have hMain := diag_rigidity_main_term hL hτ0 hτ1 hΛ0 hΛ_hi hτ_sq P
    hCont.2.1 hProps.2.1 hI2.1 hI2.2
  -- Exact complex decomposition of `∫_{box0L L} G * ψ * e` into void + Main + Term 2 + Term 4A + Term 4B
  let e : (Fin 2 → ℝ) → ℂ := fun x => Complex.exp (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I)
  have hec : Continuous e := Complex.continuous_exp.comp
    ((continuous_const.mul (Complex.continuous_ofReal.comp ((continuous_apply 0).add (continuous_apply 1)))).mul continuous_const)
  have hen : ∀ x, ‖e x‖ = 1 := fun x => by
    dsimp only [e]
    rw [show (2 * Real.pi * ((x 0 + x 1 : ℝ) : ℂ) * Complex.I : ℂ) = ((2 * Real.pi * (x 0 + x 1) : ℝ) : ℂ) * Complex.I by push_cast; ring,
      Complex.norm_exp_ofReal_mul_I]
  let Fbox : (Fin 2 → ℝ) → ℂ := fun x => (G x : ℂ) * psiMode P τ x * e x
  have hFbox_c : Continuous Fbox := ((Complex.continuous_ofReal.comp hCont.1).mul hreg.1).mul hec
  have hFbox_box : IntegrableOn Fbox (box0L L) volume :=
    hFbox_c.continuousOn.integrableOn_compact (box0L_isCompact L)
  have hFbox_void : IntegrableOn Fbox P.void volume := hFbox_box.mono_set Set.sdiff_subset
  have hFbox_q : ∀ q ∈ P.squares, IntegrableOn Fbox q.openRegion volume := fun q hq =>
    hFbox_box.mono_set (P.inBox q hq)
  have hunion_m : MeasurableSet (⋃ q ∈ P.squares, q.openRegion) :=
    Finset.measurableSet_biUnion P.squares fun q _ => q.openRegion_measurableSet
  have hunion_sub : ⋃ q ∈ P.squares, q.openRegion ⊆ box0L L := Set.iUnion₂_subset P.inBox
  have hbox_eq : box0L L = P.void ∪ ⋃ q ∈ P.squares, q.openRegion := by
    unfold Packing.void; exact (Set.sdiff_union_of_subset hunion_sub).symm
  have hdisj_void : Disjoint P.void (⋃ q ∈ P.squares, q.openRegion) := Set.disjoint_sdiff_left
  have hbox_split : ∫ x in box0L L, Fbox x = (∫ x in P.void, Fbox x) + ∑ q ∈ P.squares, ∫ x in q.openRegion, Fbox x := by
    rw [hbox_eq, setIntegral_union hdisj_void hunion_m hFbox_void (hFbox_box.mono_set hunion_sub),
      integral_biUnion_finset P.squares (fun q _ => q.openRegion_measurableSet) P.pairwiseDisjoint hFbox_q]
  have hvoid_bd : ‖∫ x in P.void, Fbox x‖ ≤ D := by
    have hvoid_m : MeasurableSet P.void := (box0L_measurableSet L).diff hunion_m
    have hvol_void : volume P.void = ENNReal.ofReal D := (P.volume_void_eq_wastedArea hL.le).2
    calc ‖∫ x in P.void, Fbox x‖ ≤ ∫ x in P.void, ‖Fbox x‖ := norm_integral_le_integral_norm _
      _ ≤ ∫ _x in P.void, (1 : ℝ) :=
          setIntegral_mono_on hFbox_void.norm (integrableOn_const (by rw [hvol_void]; exact ENNReal.ofReal_ne_top))
            hvoid_m fun x _ => by
            dsimp only [Fbox]; rw [norm_mul, norm_mul, Complex.norm_real, Real.norm_eq_abs,
              abs_of_nonneg (hProps.1 x).1, hen, mul_one]
            exact (mul_le_mul (hProps.1 x).2 (hreg.2.2.2.1 x) (norm_nonneg _) zero_le_one).trans_eq (mul_one _)
      _ = D := by rw [setIntegral_const, Measure.real, hvol_void, ENNReal.toReal_ofReal hD_nn, smul_eq_mul, mul_one]
  -- Exact per-tile algebraic identity: `Fbox = Main + Term2 + Term4A + Term4B`
  have htile_split : ∀ q ∈ P.squares,
      ∫ x in q.openRegion, Fbox x =
        ((((∫ y in q.openRegion, g0 y : ℝ) : ℂ) * ((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y)) *
          ∫ x in q.openRegion, e x) +
        (((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y) *
          ∫ x in q.openRegion, ((G x - ∫ y in q.openRegion, g0 y : ℝ) : ℂ) * e x) +
        ((25 / 4 : ℂ) * ∫ x in q.openRegion,
          (∫ y in squareBox q.center (1 / 5), ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x) +
        ((25 / 4 : ℂ) * ∫ x in q.openRegion,
          (∫ y in squareBox q.center (1 / 5), (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x) := fun q _ => by
    let B := squareBox q.center (1 / 5)
    let ψ_B : ℂ := (25 / 4 : ℂ) * ∫ y in B, psiMode P τ y
    let g0_avg : ℝ := ∫ y in q.openRegion, g0 y
    have hvolB : (volume B).toReal = 4 / 25 := by rw [squareBox_volume _ (by norm_num), ENNReal.toReal_ofReal (by norm_num)]; norm_num
    have h4_pt : ∀ x : Fin 2 → ℝ,
        (25 / 4 : ℂ) * ((∫ y in B, ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x) +
        (25 / 4 : ℂ) * ((∫ y in B, (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x) =
        (G x : ℂ) * (psiMode P τ x - ψ_B) * e x := fun x => by
      have hi1 : IntegrableOn (fun y => ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) B volume :=
        ((Complex.continuous_ofReal.comp (continuous_const.sub hCont.1)).mul (continuous_const.sub hreg.1)).continuousOn.integrableOn_compact (squareBox_isCompact _ _)
      have hi2 : IntegrableOn (fun y => (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) B volume :=
        ((Complex.continuous_ofReal.comp hCont.1).mul (continuous_const.sub hreg.1)).continuousOn.integrableOn_compact (squareBox_isCompact _ _)
      have hadd : (∫ y in B, ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) +
          (∫ y in B, (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) =
          (G x : ℂ) * ((4 / 25 : ℂ) * psiMode P τ x - ∫ y in B, psiMode P τ y) := by
        rw [← integral_add hi1 hi2]
        have hpt : ∀ y, ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y) + (G y : ℂ) * (psiMode P τ x - psiMode P τ y) =
            (G x : ℂ) * (psiMode P τ x - psiMode P τ y) := fun y => by push_cast; ring
        simp_rw [hpt, integral_const_mul]
        congr 1
        have hi_c1 : IntegrableOn (fun _ : Fin 2 → ℝ => psiMode P τ x) B volume :=
          integrableOn_const (by rw [squareBox_volume _ (by norm_num)]; exact ENNReal.ofReal_ne_top)
        have hi_p : IntegrableOn (psiMode P τ) B volume :=
          hreg.1.continuousOn.integrableOn_compact (squareBox_isCompact _ _)
        rw [integral_sub hi_c1 hi_p, setIntegral_const, Measure.real, hvolB, Complex.real_smul]
        push_cast; ring
      have hstep : (25 / 4 : ℂ) * ((∫ y in B, ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x) +
          (25 / 4 : ℂ) * ((∫ y in B, (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x) =
          (25 / 4 : ℂ) * (((∫ y in B, ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) +
            (∫ y in B, (G y : ℂ) * (psiMode P τ x - psiMode P τ y))) * e x) := by ring
      rw [hstep, hadd]; dsimp only [ψ_B]; ring
    have hi_c : ∀ f : (Fin 2 → ℝ) → ℂ, Continuous f → IntegrableOn f q.openRegion volume := fun f hf =>
      (hf.continuousOn.integrableOn_compact q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
    have hc4A : Continuous (fun x => (∫ y in B, ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x) := by
      have hrew : ∀ x, (∫ y in B, ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) =
          (G x : ℂ) * psiMode P τ x * (4 / 25 : ℂ) - (G x : ℂ) * (∫ y in B, psiMode P τ y) -
            (∫ y in B, (G y : ℂ)) * psiMode P τ x + ∫ y in B, (G y : ℂ) * psiMode P τ y := fun x => by
        have hiB1 : IntegrableOn (fun _ : Fin 2 → ℝ => (G x : ℂ) * psiMode P τ x) B volume :=
          integrableOn_const (by rw [squareBox_volume _ (by norm_num)]; exact ENNReal.ofReal_ne_top)
        have hiB2 : IntegrableOn (fun y => (G x : ℂ) * psiMode P τ y) B volume :=
          (continuous_const.mul hreg.1).continuousOn.integrableOn_compact (squareBox_isCompact _ _)
        have hiB3 : IntegrableOn (fun y => (G y : ℂ) * psiMode P τ x) B volume :=
          ((Complex.continuous_ofReal.comp hCont.1).mul continuous_const).continuousOn.integrableOn_compact (squareBox_isCompact _ _)
        have hiB4 : IntegrableOn (fun y => (G y : ℂ) * psiMode P τ y) B volume :=
          ((Complex.continuous_ofReal.comp hCont.1).mul hreg.1).continuousOn.integrableOn_compact (squareBox_isCompact _ _)
        have hiB12 : IntegrableOn (fun y => (G x : ℂ) * psiMode P τ x - (G x : ℂ) * psiMode P τ y) B volume := hiB1.sub hiB2
        have hiB123 : IntegrableOn (fun y => ((G x : ℂ) * psiMode P τ x - (G x : ℂ) * psiMode P τ y) -
            (G y : ℂ) * psiMode P τ x) B volume := hiB12.sub hiB3
        have hexp : ∀ y, ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y) =
            ((G x : ℂ) * psiMode P τ x - (G x : ℂ) * psiMode P τ y) - (G y : ℂ) * psiMode P τ x + (G y : ℂ) * psiMode P τ y := fun y => by push_cast; ring
        simp_rw [hexp]
        rw [integral_add hiB123 hiB4, integral_sub hiB12 hiB3, integral_sub hiB1 hiB2,
          setIntegral_const, Measure.real, hvolB, Complex.real_smul, integral_const_mul, integral_mul_const]
        push_cast; ring
      simp_rw [hrew]
      exact (((((Complex.continuous_ofReal.comp hCont.1).mul hreg.1).mul continuous_const).sub
        ((Complex.continuous_ofReal.comp hCont.1).mul continuous_const)).sub
        (continuous_const.mul hreg.1)).add continuous_const |>.mul hec
    have hc4B : Continuous (fun x => (∫ y in B, (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x) := by
      have hrew : ∀ x, (∫ y in B, (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) =
          (∫ y in B, (G y : ℂ)) * psiMode P τ x - ∫ y in B, (G y : ℂ) * psiMode P τ y := fun x => by
        have hiB1 : IntegrableOn (fun y => (G y : ℂ) * psiMode P τ x) B volume :=
          ((Complex.continuous_ofReal.comp hCont.1).mul continuous_const).continuousOn.integrableOn_compact (squareBox_isCompact _ _)
        have hiB2 : IntegrableOn (fun y => (G y : ℂ) * psiMode P τ y) B volume :=
          ((Complex.continuous_ofReal.comp hCont.1).mul hreg.1).continuousOn.integrableOn_compact (squareBox_isCompact _ _)
        simp_rw [mul_sub]; rw [integral_sub hiB1 hiB2, integral_mul_const]
      simp_rw [hrew]; exact ((continuous_const.mul hreg.1).sub continuous_const).mul hec
    let f1 : (Fin 2 → ℝ) → ℂ := fun x => ((g0_avg : ℝ) : ℂ) * ψ_B * e x
    let f2 : (Fin 2 → ℝ) → ℂ := fun x => ψ_B * (((G x - g0_avg : ℝ) : ℂ) * e x)
    let f3 : (Fin 2 → ℝ) → ℂ := fun x =>
      (25 / 4 : ℂ) * ((∫ y in B, ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x)
    let f4 : (Fin 2 → ℝ) → ℂ := fun x =>
      (25 / 4 : ℂ) * ((∫ y in B, (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x)
    have hf1 : IntegrableOn f1 q.openRegion volume := hi_c _ (continuous_const.mul hec)
    have hf2 : IntegrableOn f2 q.openRegion volume :=
      hi_c _ (continuous_const.mul ((Complex.continuous_ofReal.comp (hCont.1.sub continuous_const)).mul hec))
    have hf3 : IntegrableOn f3 q.openRegion volume := hi_c _ (continuous_const.mul hc4A)
    have hf4 : IntegrableOn f4 q.openRegion volume := hi_c _ (continuous_const.mul hc4B)
    have hf12 : IntegrableOn (fun x => f1 x + f2 x) q.openRegion volume := hf1.add hf2
    have hf123 : IntegrableOn (fun x => f1 x + f2 x + f3 x) q.openRegion volume := hf12.add hf3
    have hpt_eq : ∀ x, Fbox x = f1 x + f2 x + f3 x + f4 x := fun x => by
      have h4 := h4_pt x
      dsimp only [Fbox, f1, f2, f3, f4, ψ_B, g0_avg] at h4 ⊢
      rw [Complex.ofReal_sub (G x) (∫ y in q.openRegion, g0 y)]
      linear_combination -h4
    rw [setIntegral_congr_fun q.openRegion_measurableSet fun x _ => hpt_eq x,
      integral_add hf123 hf4, integral_add hf12 hf3, integral_add hf1 hf2]
    dsimp only [f1, f2, f3, f4, ψ_B, g0_avg, B]
    rw [integral_const_mul, integral_const_mul, integral_const_mul, integral_const_mul]
  have hsum_ident :
      ∑ q ∈ P.squares,
        ((((∫ y in q.openRegion, g0 y : ℝ) : ℂ) * ((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y)) *
          ∫ x in q.openRegion, e x) =
      (∫ x in box0L L, Fbox x) - (∫ x in P.void, Fbox x) -
      (∑ q ∈ P.squares, ((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y) *
        ∫ x in q.openRegion, ((G x - ∫ y in q.openRegion, g0 y : ℝ) : ℂ) * e x) -
      (∑ q ∈ P.squares, (25 / 4 : ℂ) * ∫ x in q.openRegion,
        (∫ y in squareBox q.center (1 / 5), ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x) -
      (∑ q ∈ P.squares, (25 / 4 : ℂ) * ∫ x in q.openRegion,
        (∫ y in squareBox q.center (1 / 5), (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x) := by
    rw [hbox_split, Finset.sum_congr rfl htile_split]
    simp only [Finset.sum_add_distrib]; ring
  have hneg_re_le :
      -(∑ q ∈ P.squares,
        ((((∫ y in q.openRegion, g0 y : ℝ) : ℂ) * ((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y)) *
          ∫ x in q.openRegion, e x)).re ≤
      ‖∫ x in box0L L, Fbox x‖ + ‖∫ x in P.void, Fbox x‖ +
      (∑ q ∈ P.squares, ‖((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y) *
        ∫ x in q.openRegion, ((G x - ∫ y in q.openRegion, g0 y : ℝ) : ℂ) * e x‖) +
      (∑ q ∈ P.squares, ‖(25 / 4 : ℂ) * ∫ x in q.openRegion,
        (∫ y in squareBox q.center (1 / 5), ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x‖) +
      (∑ q ∈ P.squares, ‖(25 / 4 : ℂ) * ∫ x in q.openRegion,
        (∫ y in squareBox q.center (1 / 5), (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x‖) := by
    rw [hsum_ident]
    refine (neg_le_abs _).trans ((Complex.abs_re_le_norm _).trans ?_)
    have t1 := norm_sub_le ((∫ x in box0L L, Fbox x) - (∫ x in P.void, Fbox x) -
      (∑ q ∈ P.squares, ((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y) *
        ∫ x in q.openRegion, ((G x - ∫ y in q.openRegion, g0 y : ℝ) : ℂ) * e x) -
      (∑ q ∈ P.squares, (25 / 4 : ℂ) * ∫ x in q.openRegion,
        (∫ y in squareBox q.center (1 / 5), ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x))
      (∑ q ∈ P.squares, (25 / 4 : ℂ) * ∫ x in q.openRegion,
        (∫ y in squareBox q.center (1 / 5), (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x)
    have t2 := norm_sub_le ((∫ x in box0L L, Fbox x) - (∫ x in P.void, Fbox x) -
      (∑ q ∈ P.squares, ((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y) *
        ∫ x in q.openRegion, ((G x - ∫ y in q.openRegion, g0 y : ℝ) : ℂ) * e x))
      (∑ q ∈ P.squares, (25 / 4 : ℂ) * ∫ x in q.openRegion,
        (∫ y in squareBox q.center (1 / 5), ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x)
    have t3 := norm_sub_le ((∫ x in box0L L, Fbox x) - (∫ x in P.void, Fbox x))
      (∑ q ∈ P.squares, ((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y) *
        ∫ x in q.openRegion, ((G x - ∫ y in q.openRegion, g0 y : ℝ) : ℂ) * e x)
    have t4 := norm_sub_le (∫ x in box0L L, Fbox x) (∫ x in P.void, Fbox x)
    have s2 := norm_sum_le P.squares fun q => ((25 / 4 : ℂ) * ∫ y in squareBox q.center (1 / 5), psiMode P τ y) *
      ∫ x in q.openRegion, ((G x - ∫ y in q.openRegion, g0 y : ℝ) : ℂ) * e x
    have s4A := norm_sum_le P.squares fun q => (25 / 4 : ℂ) * ∫ x in q.openRegion,
      (∫ y in squareBox q.center (1 / 5), ((G x - G y : ℝ) : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x
    have s4B := norm_sum_le P.squares fun q => (25 / 4 : ℂ) * ∫ x in q.openRegion,
      (∫ y in squareBox q.center (1 / 5), (G y : ℂ) * (psiMode P τ x - psiMode P τ y)) * e x
    linarith only [t1, t2, t3, t4, s2, s4A, s4B]
  have hsum_all : (1 / 4 : ℝ) * ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ Λ), (unsignedTilt q.angle) ^ 2 ≤
      ((5 * C_mask + 3 * C_mode + 1 / c_floor) * D +
        (1680 * (C_con ^ 2 + C_con) * C_mask + 3 * C_mode) * τ * D ^ 2) +
      D +
      (40 * C_mask + 28 * C_mask_weighted) * D +
      (18000 * C_mask * D + 336000 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) +
      ((16 * C_mode + 180 * C_mask_weighted + 12000 * C_mask) * D +
        (16 * C_mode + 440000 * C_sob + 740000 * C_con ^ 2 + 220000 * (C_con ^ 2 + C_con) * C_mask) * τ * D ^ 2) +
      C_mask_weighted * D + (150 * C_mode + 1200 * C_pred) * τ * D ^ 2 := by
    dsimp only [Fbox, e] at hneg_re_le hvoid_bd
    dsimp only [τ, L, D] at hStepA hTerm4A hTerm4B hTerm2 hMain hneg_re_le hvoid_bd ⊢
    linarith only [hMain, hneg_re_le, hStepA, hvoid_bd, hTerm2, hTerm4A, hTerm4B]
  have hdiff : (C_rig1 * D + C_rig2 * τ * D ^ 2) - 4 * (
      ((5 * C_mask + 3 * C_mode + 1 / c_floor) * D +
        (1680 * (C_con ^ 2 + C_con) * C_mask + 3 * C_mode) * τ * D ^ 2) +
      D +
      (40 * C_mask + 28 * C_mask_weighted) * D +
      (18000 * C_mask * D + 336000 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2) +
      ((16 * C_mode + 180 * C_mask_weighted + 12000 * C_mask) * D +
        (16 * C_mode + 440000 * C_sob + 740000 * C_con ^ 2 + 220000 * (C_con ^ 2 + C_con) * C_mask) * τ * D ^ 2) +
      C_mask_weighted * D + (150 * C_mode + 1200 * C_pred) * τ * D ^ 2) =
      9820 * C_mask * D + 64 * C_mask_weighted * D + 4 * C_mode * D +
      69280 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2 + 124 * C_mode * τ * D ^ 2 +
      200 * C_pred * τ * D ^ 2 + 40000 * C_sob * τ * D ^ 2 + 40000 * C_con ^ 2 * τ * D ^ 2 := by
    unfold C_rig1 C_rig2; ring
  have hdiff_nn : 0 ≤ 9820 * C_mask * D + 64 * C_mask_weighted * D + 4 * C_mode * D +
      69280 * (C_con ^ 2 + C_con) * C_mask * τ * D ^ 2 + 124 * C_mode * τ * D ^ 2 +
      200 * C_pred * τ * D ^ 2 + 40000 * C_sob * τ * D ^ 2 + 40000 * C_con ^ 2 * τ * D ^ 2 := by
    have := C_mask_pos; have := C_mask_weighted_pos; have := C_mode_pos
    have := C_con_pos; have := C_pred_pos; have := C_sob_pos; positivity
  dsimp only [τ, D] at hsum_all hdiff hdiff_nn ⊢
  linarith only [hsum_all, hdiff, hdiff_nn]

/-- **Phase-Defect Slice Measure Bound (`phase_defect_area_bound`)**: for every `k ≥ 2`,
`δ ∈ (0, 1/2]`, packing `P : Packing (k - δ)`, and `ε > 0`, every horizontal and vertical
slice `x, y ∈ [0, k - δ]` satisfies
`volume (Z_horiz P x ε), volume (Z_vert P y ε) ≤ ENNReal.ofReal ((C_def / ε) * D^(5/3))`. -/
theorem phase_defect_area_bound {k : ℕ} (hk : 2 ≤ k) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (P : Packing ((k : ℝ) - δ)) {ε : ℝ} (hε : 0 < ε) :
    let L := (k : ℝ) - δ
    let D := wastedArea P
    (∀ x ∈ Set.Icc (0 : ℝ) L, MeasurableSet (Z_horiz P x ε) ∧
      volume (Z_horiz P x ε) ≤ ENNReal.ofReal ((C_def / ε) * D ^ (5 / 3 : ℝ))) ∧
    (∀ y ∈ Set.Icc (0 : ℝ) L, MeasurableSet (Z_vert P y ε) ∧
      volume (Z_vert P y ε) ≤ ENNReal.ofReal ((C_def / ε) * D ^ (5 / 3 : ℝ))) := by
  intro L D
  have hkR : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hL : 0 < L := by dsimp only [L]; linarith only [hkR, hδ1]
  have hD_floor : c_floor ≤ D := wastedArea_pos_floor hk hδ0 hδ1 P
  have hD_pos : 0 < D := lt_of_lt_of_le c_floor_pos hD_floor
  have hcf_le1 : c_floor ≤ 1 := (min_le_left _ _).trans (by norm_num)
  have hhu := uHoriz_uVert_props P
  -- Case 1: `2 < ε` — defect sets are empty
  by_cases hε2 : 2 < ε
  · have hZ0 : ∀ x ∈ Set.Icc (0 : ℝ) L, Z_horiz P x ε = ∅ := fun x _ => Set.eq_empty_iff_forall_notMem.mpr fun y hy => by
      have h1 : ‖uHoriz P (vec2 x y) - 1‖ ≤ 2 := (norm_sub_le _ _).trans (by rw [(hhu.1 _).1, norm_one]; norm_num)
      linarith only [hy.2, h1, hε2]
    have hZ1 : ∀ y ∈ Set.Icc (0 : ℝ) L, Z_vert P y ε = ∅ := fun y _ => Set.eq_empty_iff_forall_notMem.mpr fun x hx => by
      have h1 : ‖uVert P (vec2 x y) - 1‖ ≤ 2 := (norm_sub_le _ _).trans (by rw [(hhu.1 _).2, norm_one]; norm_num)
      linarith only [hx.2, h1, hε2]
    exact ⟨fun x hx => by rw [hZ0 x hx]; exact ⟨MeasurableSet.empty, by simp⟩,
      fun y hy => by rw [hZ1 y hy]; exact ⟨MeasurableSet.empty, by simp⟩⟩
  push Not at hε2
  let Λ : ℝ := (1 / 10000 : ℝ) * (c_floor / D) ^ (2 / 3 : ℝ)
  have hcfD_pos : 0 < c_floor / D := div_pos c_floor_pos hD_pos
  have hcfD_le1 : c_floor / D ≤ 1 := (div_le_one hD_pos).mpr hD_floor
  have hΛ0 : 0 < Λ := by dsimp only [Λ]; positivity
  have hΛ_hi : Λ ≤ 1 / 10000 := by
    dsimp only [Λ]
    have h1 : (c_floor / D) ^ (2 / 3 : ℝ) ≤ 1 := Real.rpow_le_one hcfD_pos.le hcfD_le1 (by norm_num)
    linarith only [h1]
  have hτ_meas := phase_defect_section_bound hL (by norm_num : (0 : ℝ) < 1 / 32) le_rfl P
  -- Case 2: `Λ < δ^2 / L^2` — `L` is bounded by `O(D^{5/3})`
  by_cases hlow : Λ < δ ^ 2 / L ^ 2
  · have hL_le : L ≤ (C_def / ε) * D ^ (5 / 3 : ℝ) := by
      have hL2_lt : L ^ 2 < 2500 * (D / c_floor) ^ (2 / 3 : ℝ) := by
        have h1 : Λ * L ^ 2 < δ ^ 2 := (lt_div_iff₀ (sq_pos_of_pos hL)).mp hlow
        have hδ2 : δ ^ 2 ≤ 1 / 4 := by nlinarith only [hδ0, hδ1]
        have hΛ_inv : 1 / Λ = 10000 * (D / c_floor) ^ (2 / 3 : ℝ) := by
          dsimp only [Λ]
          rw [one_div, mul_inv, ← Real.inv_rpow hcfD_pos.le, inv_div]; norm_num
        have h2 : L ^ 2 < (1 / 4 : ℝ) * (1 / Λ) := by
          rw [mul_one_div, lt_div_iff₀ hΛ0]; linarith only [h1, hδ2]
        rw [hΛ_inv] at h2; linarith only [h2]
      have hL_lt : L ≤ 50 * (D / c_floor) ^ (1 / 3 : ℝ) := by
        have hsq : (50 * (D / c_floor) ^ (1 / 3 : ℝ)) ^ 2 = 2500 * (D / c_floor) ^ (2 / 3 : ℝ) := by
          rw [mul_pow, ← Real.rpow_natCast ((D / c_floor) ^ (1 / 3 : ℝ)) 2,
            ← Real.rpow_mul (div_nonneg hD_pos.le c_floor_pos.le)]
          norm_num
        nlinarith only [hL2_lt, hsq, hL, Real.rpow_nonneg (div_nonneg hD_pos.le c_floor_pos.le) (1 / 3 : ℝ)]
      have hDc_ge1 : 1 ≤ D / c_floor := (one_le_div c_floor_pos).mpr hD_floor
      have hDc_pow : (D / c_floor) ^ (1 / 3 : ℝ) ≤ (D / c_floor) ^ (5 / 3 : ℝ) :=
        Real.rpow_le_rpow_of_exponent_le hDc_ge1 (by norm_num)
      have hcf_pow : c_floor ^ 3 ≤ c_floor ^ (5 / 3 : ℝ) := by
        rw [← Real.rpow_natCast c_floor 3]
        exact Real.rpow_le_rpow_of_exponent_ge c_floor_pos hcf_le1 (by norm_num)
      have hdiv_pow : (D / c_floor) ^ (5 / 3 : ℝ) ≤ D ^ (5 / 3 : ℝ) / c_floor ^ 3 := by
        rw [Real.div_rpow hD_pos.le c_floor_pos.le]
        exact div_le_div_of_nonneg_left (Real.rpow_nonneg hD_pos.le _) (pow_pos c_floor_pos 3) hcf_pow
      have h1_le_2ε : 1 ≤ 2 / ε := (one_le_div hε).mpr hε2
      have h50 : L ≤ (50 / c_floor ^ 3) * D ^ (5 / 3 : ℝ) := by
        calc L ≤ 50 * (D / c_floor) ^ (5 / 3 : ℝ) := hL_lt.trans (mul_le_mul_of_nonneg_left hDc_pow (by norm_num))
          _ ≤ 50 * (D ^ (5 / 3 : ℝ) / c_floor ^ 3) := mul_le_mul_of_nonneg_left hdiv_pow (by norm_num)
          _ = (50 / c_floor ^ 3) * D ^ (5 / 3 : ℝ) := by ring
      have hCdef_ge : 100 / c_floor ^ 3 ≤ C_def := le_max_left _ _
      calc L ≤ (50 / c_floor ^ 3) * D ^ (5 / 3 : ℝ) * (2 / ε) :=
            h50.trans (le_mul_of_one_le_right (by have := c_floor_pos; positivity) h1_le_2ε)
        _ = ((100 / c_floor ^ 3) / ε) * D ^ (5 / 3 : ℝ) := by ring
        _ ≤ (C_def / ε) * D ^ (5 / 3 : ℝ) :=
            mul_le_mul_of_nonneg_right (div_le_div_of_nonneg_right hCdef_ge hε.le) (Real.rpow_nonneg hD_pos.le _)
    refine ⟨fun x hx => ⟨(hτ_meas.1 x hx ε hε).1, ?_⟩, fun y hy => ⟨(hτ_meas.2.1 y hy ε hε).1, ?_⟩⟩
    · calc volume (Z_horiz P x ε) ≤ volume (Set.Icc (0 : ℝ) L) := measure_mono fun y hy => hy.1
        _ = ENNReal.ofReal L := by rw [Real.volume_Icc, sub_zero]
        _ ≤ ENNReal.ofReal ((C_def / ε) * D ^ (5 / 3 : ℝ)) := ENNReal.ofReal_le_ofReal hL_le
    · calc volume (Z_vert P y ε) ≤ volume (Set.Icc (0 : ℝ) L) := measure_mono fun x hx => hx.1
        _ = ENNReal.ofReal L := by rw [Real.volume_Icc, sub_zero]
        _ ≤ ENNReal.ofReal ((C_def / ε) * D ^ (5 / 3 : ℝ)) := ENNReal.ofReal_le_ofReal hL_le
  -- Case 3: `δ^2 / L^2 ≤ Λ ≤ 1/10000` — combine `diagonal_rigidity` and `phase_defect_section_bound`
  push Not at hlow
  let τ : ℝ := Λ / 2
  have hτ0 : 0 < τ := half_pos hΛ0
  have hτ1 : τ ≤ 1 / 32 := by dsimp only [τ]; linarith only [hΛ_hi]
  have hrig := diagonal_rigidity hk hδ0 hδ1 P hlow hΛ_hi
  have hsec := phase_defect_section_bound hL hτ0 hτ1 P
  have hS2_le : ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ 2 * τ), (sinTilt q.angle) ^ 2 ≤
      C_rig1 * D + C_rig2 * Real.sqrt Λ * D ^ 2 := by
    have h2τ : 2 * τ = Λ := by dsimp only [τ]; ring
    rw [h2τ]
    refine (Finset.sum_le_sum fun q _ => ?_).trans hrig
    have hb := unsignedTilt_bounds q.angle
    exact pow_le_pow_left₀ (sinTilt_bounds _).1 hb.2.2.2.2.1 2
  have hsqrtΛ : Real.sqrt Λ = (1 / 100 : ℝ) * (c_floor / D) ^ (1 / 3 : ℝ) := by
    dsimp only [Λ]
    rw [Real.sqrt_mul (by norm_num), show Real.sqrt (1 / 10000 : ℝ) = 1 / 100 by
      rw [show (1 / 10000 : ℝ) = (1 / 100 : ℝ) ^ 2 by norm_num, Real.sqrt_sq (by norm_num)],
      Real.sqrt_eq_rpow, ← Real.rpow_mul hcfD_pos.le]
    norm_num
  have hmain_alg : (C_sec / ε) * (D / τ + ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ 2 * τ), (sinTilt q.angle) ^ 2) ≤
      (C_def / ε) * D ^ (5 / 3 : ℝ) := by
    have hD1 : D / τ ≤ (20000 / c_floor) * D ^ (5 / 3 : ℝ) := by
      have h1 : D / τ = 20000 * (D ^ (5 / 3 : ℝ) / c_floor ^ (2 / 3 : ℝ)) := by
        dsimp only [τ, Λ]
        rw [Real.div_rpow c_floor_pos.le hD_pos.le]
        have hD53 : D * D ^ (2 / 3 : ℝ) = D ^ (5 / 3 : ℝ) := by
          conv_lhs => arg 1; rw [← Real.rpow_one D]
          rw [← Real.rpow_add hD_pos]; norm_num
        field_simp [hD_pos.ne', (Real.rpow_pos_of_pos c_floor_pos _).ne', (Real.rpow_pos_of_pos hD_pos _).ne']
        linarith only [hD53]
      have hcf23 : c_floor ≤ c_floor ^ (2 / 3 : ℝ) := by
        conv_lhs => rw [← Real.rpow_one c_floor]
        exact Real.rpow_le_rpow_of_exponent_ge c_floor_pos hcf_le1 (by norm_num)
      rw [h1]
      have h2 := div_le_div_of_nonneg_left (Real.rpow_nonneg hD_pos.le (5 / 3 : ℝ)) c_floor_pos hcf23
      linarith only [h2, show 20000 * (D ^ (5 / 3 : ℝ) / c_floor) = (20000 / c_floor) * D ^ (5 / 3 : ℝ) by ring]
    have hD2 : C_rig1 * D ≤ (C_rig1 / c_floor) * D ^ (5 / 3 : ℝ) := by
      have h1 : (1 : ℝ) ≤ (D / c_floor) ^ (2 / 3 : ℝ) :=
        Real.one_le_rpow ((one_le_div c_floor_pos).mpr hD_floor) (by norm_num)
      have h2 : D ≤ D ^ (5 / 3 : ℝ) / c_floor ^ (2 / 3 : ℝ) := by
        have hm := mul_le_mul_of_nonneg_left h1 hD_pos.le
        rw [mul_one, Real.div_rpow hD_pos.le c_floor_pos.le, mul_div_assoc'] at hm
        have hD53 : D * D ^ (2 / 3 : ℝ) = D ^ (5 / 3 : ℝ) := by
          conv_lhs => arg 1; rw [← Real.rpow_one D]
          rw [← Real.rpow_add hD_pos]; norm_num
        rwa [hD53] at hm
      have hcf23 : c_floor ≤ c_floor ^ (2 / 3 : ℝ) := by
        conv_lhs => rw [← Real.rpow_one c_floor]
        exact Real.rpow_le_rpow_of_exponent_ge c_floor_pos hcf_le1 (by norm_num)
      have h3 : D ≤ D ^ (5 / 3 : ℝ) / c_floor :=
        h2.trans (div_le_div_of_nonneg_left (Real.rpow_nonneg hD_pos.le (5 / 3 : ℝ)) c_floor_pos hcf23)
      have h4 := mul_le_mul_of_nonneg_left h3 C_rig1_pos.le
      linarith only [h4, show C_rig1 * (D ^ (5 / 3 : ℝ) / c_floor) = (C_rig1 / c_floor) * D ^ (5 / 3 : ℝ) by ring]
    have hD3 : C_rig2 * Real.sqrt Λ * D ^ 2 ≤ (C_rig2 / 100) * D ^ (5 / 3 : ℝ) := by
      rw [hsqrtΛ, Real.div_rpow c_floor_pos.le hD_pos.le]
      have hcf13 : c_floor ^ (1 / 3 : ℝ) ≤ 1 := Real.rpow_le_one c_floor_pos.le hcf_le1 (by norm_num)
      have hD53 : D ^ 2 / D ^ (1 / 3 : ℝ) = D ^ (5 / 3 : ℝ) := by
        rw [← Real.rpow_natCast D 2, ← Real.rpow_sub hD_pos]; norm_num
      have hcalc : C_rig2 * ((1 / 100 : ℝ) * (c_floor ^ (1 / 3 : ℝ) / D ^ (1 / 3 : ℝ))) * D ^ 2 =
          (C_rig2 / 100) * c_floor ^ (1 / 3 : ℝ) * (D ^ 2 / D ^ (1 / 3 : ℝ)) := by ring
      rw [hcalc, hD53]
      have hnn : 0 ≤ (C_rig2 / 100) * D ^ (5 / 3 : ℝ) := by have := C_rig2_pos; positivity
      nlinarith only [hcf13, hnn]
    have hsum3 : D / τ + ∑ q ∈ P.squares.filter (fun q => sinTilt q.angle ≤ 2 * τ), (sinTilt q.angle) ^ 2 ≤
        (20000 / c_floor + C_rig1 / c_floor + C_rig2 / 100) * D ^ (5 / 3 : ℝ) := by
      linarith only [hS2_le, hD1, hD2, hD3]
    have hCdef_ge : C_sec * (20000 / c_floor + C_rig1 / c_floor + C_rig2 / 100) ≤ C_def := le_max_right _ _
    calc (C_sec / ε) * (D / τ + _)
        ≤ (C_sec / ε) * ((20000 / c_floor + C_rig1 / c_floor + C_rig2 / 100) * D ^ (5 / 3 : ℝ)) :=
          mul_le_mul_of_nonneg_left hsum3 (by have := C_sec_pos; positivity)
      _ = ((C_sec * (20000 / c_floor + C_rig1 / c_floor + C_rig2 / 100)) / ε) * D ^ (5 / 3 : ℝ) := by ring
      _ ≤ (C_def / ε) * D ^ (5 / 3 : ℝ) :=
          mul_le_mul_of_nonneg_right (div_le_div_of_nonneg_right hCdef_ge hε.le) (Real.rpow_nonneg hD_pos.le _)
  exact ⟨fun x hx => ⟨(hsec.1 x hx ε hε).1, (hsec.1 x hx ε hε).2.trans (ENNReal.ofReal_le_ofReal hmain_alg)⟩,
    fun y hy => ⟨(hsec.2.1 y hy ε hε).1, (hsec.2.1 y hy ε hε).2.trans (ENNReal.ofReal_le_ofReal hmain_alg)⟩⟩

/-- Quantitative circle lower bound: if `t : ℝ` is at distance `≥ d` (`0 < d ≤ 1 / 3`) from `ℤ`,
then `‖exp(2πi t) - 1‖ ≥ 2 * (3 * d - (3 * d)^3 / 6)`. -/
theorem norm_cexp_twoPi_sub_one_ge {t d : ℝ} (hd0 : 0 < d) (_hd1 : d ≤ 1 / 3)
    (hdist : ∀ m : ℤ, d ≤ |t - (m : ℝ)|) :
    2 * (3 * d - (3 * d) ^ 3 / 6) ≤ ‖Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I) - 1‖ := by
  let m : ℤ := round t
  let r : ℝ := t - (m : ℝ)
  have hr_lo : d ≤ |r| := hdist m
  have hr_hi : |r| ≤ 1 / 2 := abs_sub_round t
  have hexp_eq : Complex.exp (2 * Real.pi * (t : ℂ) * Complex.I) =
      Complex.exp (((2 * Real.pi * r : ℝ) : ℂ) * Complex.I) := by
    have harg : 2 * Real.pi * (t : ℂ) * Complex.I =
        ((2 * Real.pi * r : ℝ) : ℂ) * Complex.I + (m : ℤ) * (2 * Real.pi * Complex.I) := by
      dsimp only [r]; push_cast; ring
    rw [harg, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one]
  rw [hexp_eq]
  have hnorm_sq : ‖Complex.exp (((2 * Real.pi * r : ℝ) : ℂ) * Complex.I) - 1‖ ^ 2 =
      (2 * |Real.sin (Real.pi * r)|) ^ 2 := by
    rw [Complex.sq_norm, Complex.normSq_apply, Complex.sub_re, Complex.sub_im,
      Complex.exp_ofReal_mul_I_re, Complex.exp_ofReal_mul_I_im, Complex.one_re, Complex.one_im, sub_zero]
    have hcs := Real.cos_sq_add_sin_sq (2 * Real.pi * r)
    have h2s : Real.cos (2 * Real.pi * r) = 1 - 2 * Real.sin (Real.pi * r) ^ 2 := by
      have h := Real.cos_two_mul (Real.pi * r)
      have h1 := Real.cos_sq_add_sin_sq (Real.pi * r)
      rw [show 2 * Real.pi * r = 2 * (Real.pi * r) by ring]; linarith only [h, h1]
    rw [mul_pow, sq_abs]; nlinarith only [hcs, h2s]
  have hnorm_eq : ‖Complex.exp (((2 * Real.pi * r : ℝ) : ℂ) * Complex.I) - 1‖ = 2 * |Real.sin (Real.pi * r)| := by
    nlinarith only [hnorm_sq, norm_nonneg (Complex.exp (((2 * Real.pi * r : ℝ) : ℂ) * Complex.I) - 1), abs_nonneg (Real.sin (Real.pi * r))]
  rw [hnorm_eq]
  have hsin_abs : |Real.sin (Real.pi * r)| = Real.sin (Real.pi * |r|) := by
    rcases le_total 0 r with hr | hr
    · rw [abs_of_nonneg hr, abs_of_nonneg (Real.sin_nonneg_of_nonneg_of_le_pi (mul_nonneg Real.pi_pos.le hr)
        (by nlinarith only [hr_hi, abs_of_nonneg hr, Real.pi_pos]))]
    · rw [abs_of_nonpos hr, mul_neg, Real.sin_neg]
      have hnn := Real.sin_nonneg_of_nonneg_of_le_pi (mul_nonneg Real.pi_pos.le (neg_nonneg.mpr hr))
        (by nlinarith only [hr_hi, abs_of_nonpos hr, Real.pi_pos])
      rw [mul_neg, Real.sin_neg] at hnn
      exact abs_of_nonpos (by linarith only [hnn])
  rw [hsin_abs]
  have hpi3 : 3 < Real.pi := Real.pi_gt_three
  have h3d_le : 3 * d ≤ Real.pi * |r| := by nlinarith only [hpi3, hr_lo, hd0]
  have hpr_le : Real.pi * |r| ≤ Real.pi / 2 := by nlinarith only [hr_hi, Real.pi_pos]
  have hsin_mono : Real.sin (3 * d) ≤ Real.sin (Real.pi * |r|) :=
    Real.sin_le_sin_of_le_of_le_pi_div_two (by linarith only [hd0, Real.pi_pos]) hpr_le h3d_le
  have hcube : 3 * d - (3 * d) ^ 3 / 6 < Real.sin (3 * d) :=
    Real.sin_gt_sub_cube (by positivity : (0 : ℝ) < 3 * d)
  linarith only [hsin_mono, hcube]

/-- **Off-Lattice Tile Count Bound (`A_003_card_bound`)**: for every `k ≥ 2`, `δ ∈ (0, 1/2]`,
and packing `P : Packing (k - δ)`, the number of tiles whose center lies more than `3/100`
from `(ℤ + 1/2)^2` satisfies `(A_003 P).card ≤ C_A * (k - δ) * (wastedArea P)^(5/3)`. -/
theorem A_003_card_bound {k : ℕ} (hk : 2 ≤ k) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (P : Packing ((k : ℝ) - δ)) :
    let L := (k : ℝ) - δ
    let D := wastedArea P
    ((A_003 P).card : ℝ) ≤ C_A * L * D ^ (5 / 3 : ℝ) := by
  intro L D
  classical
  have hkR : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hL_ge : (3 / 2 : ℝ) ≤ L := by dsimp only [L]; linarith only [hkR, hδ1]
  have hL : 0 < L := by linarith only [hL_ge]
  have hD_floor : c_floor ≤ D := wastedArea_pos_floor hk hδ0 hδ1 P
  have hD_pos : 0 < D := lt_of_lt_of_le c_floor_pos hD_floor
  let S_big := (A_003 P).filter (fun q => 1 / 100 < sinTilt q.angle)
  let S_small := (A_003 P).filter (fun q => sinTilt q.angle ≤ 1 / 100)
  have hcard_split : ((A_003 P).card : ℝ) = (S_big.card : ℝ) + (S_small.card : ℝ) := by
    have hdisj : Disjoint S_small S_big := Finset.disjoint_filter.mpr fun _ _ h1 h2 => not_lt.mpr h1 h2
    have hun : S_small ∪ S_big = A_003 P := by
      ext q; simp only [S_small, S_big, Finset.mem_union, Finset.mem_filter]; constructor
      · rintro (⟨h, _⟩ | ⟨h, _⟩) <;> exact h
      · intro h; rcases le_or_gt (sinTilt q.angle) (1 / 100) with h1 | h2; exact Or.inl ⟨h, h1⟩; exact Or.inr ⟨h, h2⟩
    have hc : (A_003 P).card = S_small.card + S_big.card := by rw [← hun, Finset.card_union_of_disjoint hdisj]
    have hcR : ((A_003 P).card : ℝ) = (S_small.card : ℝ) + (S_big.card : ℝ) := by exact_mod_cast hc
    linarith only [hcR]
  -- Part 1: `S_big` via `tilt_energy_bound` and `D ≤ L^2 ⇒ D^(1/3) ≤ L`
  have hbig_le : (S_big.card : ℝ) ≤ 10000 * C_sob * L * D ^ (5 / 3 : ℝ) := by
    have hsob := tilt_energy_bound hL P
    have hsub : S_big ⊆ P.squares := (Finset.filter_subset _ _).trans (A_003_subset P)
    have hsum_big : (S_big.card : ℝ) * (1 / 10000 : ℝ) ≤ ∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 := by
      calc (S_big.card : ℝ) * (1 / 10000 : ℝ) = ∑ _q ∈ S_big, (1 / 10000 : ℝ) := by rw [Finset.sum_const, nsmul_eq_mul]
        _ ≤ ∑ q ∈ S_big, (sinTilt q.angle) ^ 2 := Finset.sum_le_sum fun q hq => by
            have hgt := (Finset.mem_filter.mp hq).2; nlinarith only [hgt]
        _ ≤ ∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 :=
            Finset.sum_le_sum_of_subset_of_nonneg hsub fun _ _ _ => sq_nonneg _
    have hD_le_L2 : D ≤ L ^ 2 := by
      unfold D wastedArea; linarith only [Nat.cast_nonneg (α := ℝ) P.squares.card]
    have hD13_le_L : D ^ (1 / 3 : ℝ) ≤ L := by
      calc D ^ (1 / 3 : ℝ) ≤ (L ^ 2) ^ (1 / 3 : ℝ) := Real.rpow_le_rpow hD_pos.le hD_le_L2 (by norm_num)
        _ = L ^ (2 / 3 : ℝ) := by rw [← Real.rpow_natCast L 2, ← Real.rpow_mul hL.le]; norm_num
        _ ≤ L ^ (1 : ℝ) := Real.rpow_le_rpow_of_exponent_le (by linarith only [hL_ge]) (by norm_num)
        _ = L := Real.rpow_one L
    have hD2_eq : D ^ 2 = D ^ (1 / 3 : ℝ) * D ^ (5 / 3 : ℝ) := by
      rw [← Real.rpow_add hD_pos, ← Real.rpow_natCast D 2]; norm_num
    have hcard_D2 : (S_big.card : ℝ) ≤ 10000 * C_sob * D ^ 2 := by linarith only [hsum_big, hsob]
    rw [hD2_eq] at hcard_D2
    have hmul := mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hD13_le_L (by have := C_sob_pos; positivity : (0 : ℝ) ≤ 10000 * C_sob))
      (Real.rpow_nonneg hD_pos.le (5 / 3 : ℝ))
    linarith only [hcard_D2, hmul]
  -- Part 2: `S_small` via `phase_defect_area_bound` at `ε = 2 / 25`
  have hsmall_le : (S_small.card : ℝ) ≤ 160 * C_def * L * D ^ (5 / 3 : ℝ) := by
    let ε : ℝ := 2 / 25
    have hε : 0 < ε := by norm_num
    have hdef := phase_defect_area_bound hk hδ0 hδ1 P hε
    have hu_props := uHoriz_uVert_props P
    let SH : Set (Fin 2 → ℝ) := {z ∈ box0L L | ε ≤ ‖uHoriz P z - 1‖}
    let SV : Set (Fin 2 → ℝ) := {z ∈ box0L L | ε ≤ ‖uVert P z - 1‖}
    have hcexp_m : ∀ f : (Fin 2 → ℝ) → ℝ, Continuous f →
        Measurable (fun p => Complex.exp (2 * Real.pi * (f p : ℂ) * Complex.I)) := fun f hf =>
      (Complex.continuous_exp.comp ((continuous_const.mul (Complex.continuous_ofReal.comp hf)).mul continuous_const)).measurable
    have huH_m : Measurable (uHoriz P) := by
      unfold uHoriz
      have hset : MeasurableSet {z : Fin 2 → ℝ | 0 ≤ z 0 ∧ 0 ≤ z 1 ∧ z 1 ≤ L} :=
        (isClosed_le continuous_const (continuous_apply 0)).measurableSet.inter
          ((isClosed_le continuous_const (continuous_apply 1)).measurableSet.inter
            (isClosed_le (continuous_apply 1) continuous_const).measurableSet)
      refine (measurable_const.add (((hcexp_m (fun z => z 0) (continuous_apply 0)).sub measurable_const).indicator hset)).add ?_
      refine Finset.measurable_sum P.squares fun q _ => ?_
      unfold sqHorizJump
      have hc1 : Continuous (fun z : Fin 2 → ℝ => Complex.exp (2 * Real.pi * ((z 0 : ℂ) - (q.canonLocal z 0 : ℂ) - 1 / 2) * Complex.I)) :=
        Complex.continuous_exp.comp ((continuous_const.mul (((Complex.continuous_ofReal.comp (continuous_apply 0)).sub
          (Complex.continuous_ofReal.comp (q.canonLocal_continuous 0))).sub continuous_const)).mul continuous_const)
      exact (hc1.measurable.sub (hcexp_m (fun z => z 0) (continuous_apply 0))).indicator q.openRegion_measurableSet
    have huV_m : Measurable (uVert P) := by
      unfold uVert
      have hset : MeasurableSet {z : Fin 2 → ℝ | 0 ≤ z 1 ∧ 0 ≤ z 0 ∧ z 0 ≤ L} :=
        (isClosed_le continuous_const (continuous_apply 1)).measurableSet.inter
          ((isClosed_le continuous_const (continuous_apply 0)).measurableSet.inter
            (isClosed_le (continuous_apply 0) continuous_const).measurableSet)
      refine (measurable_const.add (((hcexp_m (fun z => z 1) (continuous_apply 1)).sub measurable_const).indicator hset)).add ?_
      refine Finset.measurable_sum P.squares fun q _ => ?_
      unfold sqVertJump
      have hc1 : Continuous (fun z : Fin 2 → ℝ => Complex.exp (2 * Real.pi * ((z 1 : ℂ) - (q.canonLocal z 1 : ℂ) - 1 / 2) * Complex.I)) :=
        Complex.continuous_exp.comp ((continuous_const.mul (((Complex.continuous_ofReal.comp (continuous_apply 1)).sub
          (Complex.continuous_ofReal.comp (q.canonLocal_continuous 1))).sub continuous_const)).mul continuous_const)
      exact (hc1.measurable.sub (hcexp_m (fun z => z 1) (continuous_apply 1))).indicator q.openRegion_measurableSet
    have hSH_m : MeasurableSet SH := (box0L_measurableSet L).inter (measurableSet_le measurable_const (huH_m.sub measurable_const).norm)
    have hSV_m : MeasurableSet SV := (box0L_measurableSet L).inter (measurableSet_le measurable_const (huV_m.sub measurable_const).norm)
    have hvol_SH : volume SH ≤ ENNReal.ofReal (L * ((C_def / ε) * D ^ (5 / 3 : ℝ))) := by
      have hvec_c : Continuous (fun p : ℝ × ℝ => vec2 p.1 p.2) :=
        continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
      have hSH_eq : volume SH = ∫⁻ z, SH.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) z := (lintegral_indicator_one hSH_m).symm
      rw [hSH_eq]
      have hcongr : ∫⁻ p : ℝ × ℝ, SH.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 p.1 p.2) =
          ∫⁻ z : Fin 2 → ℝ, SH.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) z := by
        have h1 := fin2EquivProd_measurePreserving.lintegral_comp_emb fin2EquivProd.measurableEmbedding
          (fun p : ℝ × ℝ => SH.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 p.1 p.2))
        rw [← h1]
        refine lintegral_congr fun z => ?_; rw [vec2_fin2EquivProd]
      rw [← hcongr, Measure.volume_eq_prod,
        lintegral_prod (f := fun p : ℝ × ℝ => SH.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 p.1 p.2))
          ((measurable_const.indicator hSH_m).comp hvec_c.measurable).aemeasurable]
      have hslice : ∀ x : ℝ, ∫⁻ y : ℝ, SH.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 x y) ≤
          (Set.Icc (0 : ℝ) L).indicator (fun _ => ENNReal.ofReal ((C_def / ε) * D ^ (5 / 3 : ℝ))) x := fun x => by
        by_cases hx : x ∈ Set.Icc (0 : ℝ) L
        · rw [Set.indicator_of_mem hx]
          have hsub : ∀ y, SH.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 x y) = (Z_horiz P x ε).indicator (1 : ℝ → ℝ≥0∞) y := fun y => by
            by_cases hm : y ∈ Z_horiz P x ε
            · rw [Set.indicator_of_mem hm,
                Set.indicator_of_mem (show vec2 x y ∈ SH from ⟨⟨hx.1, hx.2, hm.1.1, hm.1.2⟩, hm.2⟩)]; rfl
            · rw [Set.indicator_of_notMem hm,
                Set.indicator_of_notMem (fun (h : vec2 x y ∈ SH) => hm ⟨⟨h.1.2.2.1, h.1.2.2.2⟩, h.2⟩)]
          simp_rw [hsub]; rw [lintegral_indicator_one (hdef.1 x hx).1]; exact (hdef.1 x hx).2
        · rw [Set.indicator_of_notMem hx]
          have hzero : ∀ y, SH.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 x y) = 0 := fun y =>
            Set.indicator_of_notMem (fun (h : vec2 x y ∈ SH) => hx ⟨h.1.1, h.1.2.1⟩) _
          simp_rw [hzero]; simp
      calc _ ≤ ∫⁻ x : ℝ, (Set.Icc (0 : ℝ) L).indicator (fun _ => ENNReal.ofReal ((C_def / ε) * D ^ (5 / 3 : ℝ))) x := lintegral_mono hslice
        _ = ENNReal.ofReal (L * ((C_def / ε) * D ^ (5 / 3 : ℝ))) := by
            rw [lintegral_indicator measurableSet_Icc, setLIntegral_const, Real.volume_Icc, sub_zero,
              mul_comm, ← ENNReal.ofReal_mul hL.le]
    have hvol_SV : volume SV ≤ ENNReal.ofReal (L * ((C_def / ε) * D ^ (5 / 3 : ℝ))) := by
      have hvec_c : Continuous (fun p : ℝ × ℝ => vec2 p.1 p.2) :=
        continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
      have hSV_eq : volume SV = ∫⁻ z, SV.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) z := (lintegral_indicator_one hSV_m).symm
      rw [hSV_eq]
      have hcongr : ∫⁻ p : ℝ × ℝ, SV.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 p.1 p.2) =
          ∫⁻ z : Fin 2 → ℝ, SV.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) z := by
        have h1 := fin2EquivProd_measurePreserving.lintegral_comp_emb fin2EquivProd.measurableEmbedding
          (fun p : ℝ × ℝ => SV.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 p.1 p.2))
        rw [← h1]
        refine lintegral_congr fun z => ?_; rw [vec2_fin2EquivProd]
      rw [← hcongr, Measure.volume_eq_prod,
        lintegral_prod_symm (f := fun p : ℝ × ℝ => SV.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 p.1 p.2))
          ((measurable_const.indicator hSV_m).comp hvec_c.measurable).aemeasurable]
      have hslice : ∀ y : ℝ, ∫⁻ x : ℝ, SV.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 x y) ≤
          (Set.Icc (0 : ℝ) L).indicator (fun _ => ENNReal.ofReal ((C_def / ε) * D ^ (5 / 3 : ℝ))) y := fun y => by
        by_cases hy : y ∈ Set.Icc (0 : ℝ) L
        · rw [Set.indicator_of_mem hy]
          have hsub : ∀ x, SV.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 x y) = (Z_vert P y ε).indicator (1 : ℝ → ℝ≥0∞) x := fun x => by
            by_cases hm : x ∈ Z_vert P y ε
            · rw [Set.indicator_of_mem hm,
                Set.indicator_of_mem (show vec2 x y ∈ SV from ⟨⟨hm.1.1, hm.1.2, hy.1, hy.2⟩, hm.2⟩)]; rfl
            · rw [Set.indicator_of_notMem hm,
                Set.indicator_of_notMem (fun (h : vec2 x y ∈ SV) => hm ⟨⟨h.1.1, h.1.2.1⟩, h.2⟩)]
          simp_rw [hsub]; rw [lintegral_indicator_one (hdef.2 y hy).1]; exact (hdef.2 y hy).2
        · rw [Set.indicator_of_notMem hy]
          have hzero : ∀ x, SV.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 x y) = 0 := fun x =>
            Set.indicator_of_notMem (fun (h : vec2 x y ∈ SV) => hy ⟨h.1.2.2.1, h.1.2.2.2⟩) _
          simp_rw [hzero]; simp
      calc _ ≤ ∫⁻ y : ℝ, (Set.Icc (0 : ℝ) L).indicator (fun _ => ENNReal.ofReal ((C_def / ε) * D ^ (5 / 3 : ℝ))) y := lintegral_mono hslice
        _ = ENNReal.ofReal (L * ((C_def / ε) * D ^ (5 / 3 : ℝ))) := by
            rw [lintegral_indicator measurableSet_Icc, setLIntegral_const, Real.volume_Icc, sub_zero,
              mul_comm, ← ENNReal.ofReal_mul hL.le]
    -- Every `q ∈ S_small` has `squareBox q.center (1 / 5) ⊆ SH ∪ SV`
    have hbox_sub : ⋃ q ∈ S_small, squareBox q.center (1 / 5) ⊆ SH ∪ SV := by
      intro z hz; simp only [Set.mem_iUnion, exists_prop] at hz
      rcases hz with ⟨q, hq, hzB⟩
      have hqA := (Finset.mem_filter.mp hq).1
      have hqP : q ∈ P.squares := (mem_A_003.mp hqA).1
      have hqnot : ¬ (nearHalfInt (q.center 0) ∧ nearHalfInt (q.center 1)) := (mem_A_003.mp hqA).2
      have hqs : sinTilt q.angle ≤ 1 / 100 := (Finset.mem_filter.mp hq).2
      have hzq : z ∈ q.openRegion := (squareBox_oneFifth_subset_innerBox q |>.trans q.innerBox_props.2.1) hzB
      have hzbox : z ∈ box0L L := P.inBox q hqP z hzq
      have h1mc : 0 ≤ 1 - cosTilt q.angle ∧ 1 - cosTilt q.angle ≤ sinTilt q.angle := by
        have hcs := cosTilt_sq_add_sinTilt_sq q.angle
        have hb := sinTilt_bounds q.angle
        have hnn : 0 ≤ cosTilt q.angle := le_trans (by positivity) hb.2.2.1
        exact ⟨by linarith only [hb.2.2.2], by nlinarith only [hcs, hnn, hb.1, hqs]⟩
      have hdrift : ∀ i : Fin 2, |(z i - q.canonLocal z i) - q.center i| ≤ 1 / 100 := fun i => by
        fin_cases i
        · simp only [Fin.zero_eta, Fin.isValue]
          have hform : (z 0 - q.canonLocal z 0) - q.center 0 =
              (1 - cosTilt q.angle) * (z 0 - q.center 0) - signedSin q.angle * (z 1 - q.center 1) := by
            unfold UnitSquare.canonLocal; simp [vec2]; ring
          rw [hform]
          have htri := abs_sub ((1 - cosTilt q.angle) * (z 0 - q.center 0)) (signedSin q.angle * (z 1 - q.center 1))
          rw [abs_mul, abs_mul, abs_of_nonneg h1mc.1, abs_signedSin_eq] at htri
          have ha := mul_le_mul h1mc.2 hzB.1 (abs_nonneg _) (sinTilt_bounds q.angle).1
          have hb := mul_le_mul (le_rfl : sinTilt q.angle ≤ sinTilt q.angle) hzB.2 (abs_nonneg _) (sinTilt_bounds q.angle).1
          linarith only [htri, ha, hb, hqs]
        · simp only [Fin.mk_one, Fin.isValue]
          have hform : (z 1 - q.canonLocal z 1) - q.center 1 =
              signedSin q.angle * (z 0 - q.center 0) + (1 - cosTilt q.angle) * (z 1 - q.center 1) := by
            unfold UnitSquare.canonLocal; simp [vec2]; ring
          rw [hform]
          have htri := abs_add_le (signedSin q.angle * (z 0 - q.center 0)) ((1 - cosTilt q.angle) * (z 1 - q.center 1))
          rw [abs_mul, abs_mul, abs_of_nonneg h1mc.1, abs_signedSin_eq] at htri
          have ha := mul_le_mul (le_rfl : sinTilt q.angle ≤ sinTilt q.angle) hzB.1 (abs_nonneg _) (sinTilt_bounds q.angle).1
          have hb := mul_le_mul h1mc.2 hzB.2 (abs_nonneg _) (sinTilt_bounds q.angle).1
          linarith only [htri, ha, hb, hqs]
      have hdist_imp : ∀ i : Fin 2, ¬ nearHalfInt (q.center i) →
          ε ≤ ‖Complex.exp (2 * Real.pi * ((z i - q.canonLocal z i - 1 / 2 : ℝ) : ℂ) * Complex.I) - 1‖ := fun i hnot => by
        have hsep : ∀ m : ℤ, (1 / 50 : ℝ) ≤ |(z i - q.canonLocal z i - 1 / 2) - (m : ℝ)| := fun m => by
          have hc_gt : 3 / 100 < |q.center i - ((m : ℝ) + 1 / 2)| := by
            by_contra hle; push Not at hle; exact hnot ⟨m, hle⟩
          have htri := abs_add_le (q.center i - (z i - q.canonLocal z i)) ((z i - q.canonLocal z i - 1 / 2) - (m : ℝ))
          have heq : (q.center i - (z i - q.canonLocal z i)) + ((z i - q.canonLocal z i - 1 / 2) - (m : ℝ)) =
              q.center i - ((m : ℝ) + 1 / 2) := by ring
          rw [heq, abs_sub_comm (q.center i) (z i - q.canonLocal z i)] at htri
          linarith only [htri, hc_gt, hdrift i]
        have hlb := norm_cexp_twoPi_sub_one_ge (d := 1 / 50) (by norm_num) (by norm_num) hsep
        have hnum : ε ≤ 2 * (3 * (1 / 50 : ℝ) - (3 * (1 / 50 : ℝ)) ^ 3 / 6) := by dsimp only [ε]; norm_num
        exact hnum.trans hlb
      by_cases h0 : nearHalfInt (q.center 0)
      · have h1 : ¬ nearHalfInt (q.center 1) := fun h => hqnot ⟨h0, h⟩
        right; refine ⟨hzbox, ?_⟩
        rw [(hu_props.2.2.2.1 q hqP z hzq).2]
        simpa only [Complex.ofReal_sub, Complex.ofReal_div, Complex.ofReal_one, Complex.ofReal_ofNat] using hdist_imp 1 h1
      · left; refine ⟨hzbox, ?_⟩
        rw [(hu_props.2.2.2.1 q hqP z hzq).1]
        simpa only [Complex.ofReal_sub, Complex.ofReal_div, Complex.ofReal_one, Complex.ofReal_ofNat] using hdist_imp 0 h0
    have hdisj_B : (S_small : Set UnitSquare).PairwiseDisjoint (fun q => squareBox q.center (1 / 5)) := fun q1 h1 q2 h2 hne => by
      have h1P : q1 ∈ P.squares := (mem_A_003.mp (Finset.mem_filter.mp h1).1).1
      have h2P : q2 ∈ P.squares := (mem_A_003.mp (Finset.mem_filter.mp h2).1).1
      exact (P.pairwiseDisjoint h1P h2P hne).mono
        ((squareBox_oneFifth_subset_innerBox q1).trans q1.innerBox_props.2.1)
        ((squareBox_oneFifth_subset_innerBox q2).trans q2.innerBox_props.2.1)
    have hmeas_union : volume (⋃ q ∈ S_small, squareBox q.center (1 / 5)) =
        ENNReal.ofReal ((4 / 25 : ℝ) * (S_small.card : ℝ)) := by
      rw [measure_biUnion_finset hdisj_B fun q _ => squareBox_measurableSet _ _]
      have hvol : ∀ q ∈ S_small, volume (squareBox q.center (1 / 5)) = ENNReal.ofReal (4 / 25) := fun q _ => by
        rw [squareBox_volume _ (by norm_num)]; norm_num
      rw [Finset.sum_congr rfl hvol, Finset.sum_const, nsmul_eq_mul, mul_comm,
        ← ENNReal.ofReal_natCast, ← ENNReal.ofReal_mul (by norm_num)]
    have hmeas_le : ENNReal.ofReal ((4 / 25 : ℝ) * (S_small.card : ℝ)) ≤
        ENNReal.ofReal (2 * (L * ((C_def / ε) * D ^ (5 / 3 : ℝ)))) := by
      rw [← hmeas_union]
      calc volume (⋃ q ∈ S_small, squareBox q.center (1 / 5))
          ≤ volume (SH ∪ SV) := measure_mono hbox_sub
        _ ≤ volume SH + volume SV := measure_union_le _ _
        _ ≤ ENNReal.ofReal (L * ((C_def / ε) * D ^ (5 / 3 : ℝ))) + ENNReal.ofReal (L * ((C_def / ε) * D ^ (5 / 3 : ℝ))) :=
            add_le_add hvol_SH hvol_SV
        _ = ENNReal.ofReal (2 * (L * ((C_def / ε) * D ^ (5 / 3 : ℝ)))) := by
            rw [← ENNReal.ofReal_add (by have := C_def_pos; positivity) (by have := C_def_pos; positivity)]
            congr 1; ring
    have hreal := (ENNReal.ofReal_le_ofReal_iff (by have := C_def_pos; positivity)).mp hmeas_le
    have hnn : 0 ≤ C_def * L * D ^ (5 / 3 : ℝ) := by have := C_def_pos; positivity
    dsimp only [ε] at hreal
    linarith only [hreal, hnn]
  unfold C_A; linarith only [hcard_split, hbig_le, hsmall_le]

end SquarePacking
