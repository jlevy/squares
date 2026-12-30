module

public import SquarePacking.Lower.Geometry
public import Mathlib.Analysis.Real.Pi.Bounds

/-!
# Orientation Metric, Horizontal Slices, and Edge-Wedge Void (`SquarePacking.Lower.AngleAndWedge`)

Elementary 2D geometry for rotated unit squares:
1. The `C_4`-invariant angle metric `angleDistC4` and `IsC4TiltWeight`;
2. Rigid pullbacks, vertical reflection, convexity, and openness of `UnitSquare.openRegion`;
3. Exact horizontal slice intervals and width lower bounds (`UnitSquare.horizSlice_bounds`);
4. The edge-wedge void estimate (`edge_wedge_void`).
-/

@[expose] public section

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

/-! ## Section 1: `C_4`-Invariant Angle Metric and Rigid Transformations -/

/-- Geodesic distance on `SO(2) / C_4` between angles `α, β : ℝ`, taking values in `[0, π/4]`. -/
def angleDistC4 (α β : ℝ) : ℝ := unsignedTilt (α - β)

theorem sinTilt_add_pi_div_two (α : ℝ) : sinTilt (α + Real.pi / 2) = sinTilt α := by
  unfold sinTilt
  rw [Real.cos_add_pi_div_two, Real.sin_add_pi_div_two, abs_neg, min_comm]

theorem sinTilt_sub_pi_div_two (α : ℝ) : sinTilt (α - Real.pi / 2) = sinTilt α := by
  have h := sinTilt_add_pi_div_two (α - Real.pi / 2)
  rw [sub_add_cancel] at h; exact h.symm

theorem sinTilt_add_int_mul_pi_div_two (α : ℝ) (m : ℤ) :
    sinTilt (α + (m : ℝ) * (Real.pi / 2)) = sinTilt α := by
  induction m using Int.induction_on with
  | zero => simp
  | succ k ih =>
    have h : α + (((k : ℤ) + 1 : ℤ) : ℝ) * (Real.pi / 2) =
        (α + ((k : ℤ) : ℝ) * (Real.pi / 2)) + Real.pi / 2 := by push_cast; ring
    rw [h, sinTilt_add_pi_div_two, ih]
  | pred k ih =>
    have h : α + (((-k : ℤ) - 1 : ℤ) : ℝ) * (Real.pi / 2) =
        (α + ((-k : ℤ) : ℝ) * (Real.pi / 2)) - Real.pi / 2 := by push_cast; ring
    rw [h, sinTilt_sub_pi_div_two, ih]

theorem unsignedTilt_add_int_mul_pi_div_two (α : ℝ) (m : ℤ) :
    unsignedTilt (α + (m : ℝ) * (Real.pi / 2)) = unsignedTilt α := by
  unfold unsignedTilt; rw [sinTilt_add_int_mul_pi_div_two]

theorem unsignedTilt_neg (α : ℝ) : unsignedTilt (-α) = unsignedTilt α := by
  unfold unsignedTilt sinTilt; rw [Real.cos_neg, Real.sin_neg, abs_neg]

theorem unsignedTilt_eq_abs_of_abs_le {t : ℝ} (ht : |t| ≤ Real.pi / 4) :
    unsignedTilt t = |t| := by
  have hpi := Real.pi_pos
  have hst : |Real.sin t| = Real.sin |t| := by
    rcases le_total 0 t with h0 | h0
    · rw [abs_of_nonneg h0, abs_of_nonneg (Real.sin_nonneg_of_nonneg_of_le_pi h0 (by linarith [abs_of_nonneg h0]))]
    · rw [abs_of_nonpos h0, Real.sin_neg, ← abs_neg (Real.sin t),
        abs_of_nonneg (by
          have h := Real.sin_nonneg_of_nonneg_of_le_pi (by linarith : 0 ≤ -t) (by linarith [abs_of_nonpos h0])
          rwa [Real.sin_neg] at h)]
  have hct : |Real.cos t| = Real.cos |t| := by
    rw [Real.cos_abs, abs_of_nonneg (Real.cos_nonneg_of_mem_Icc ⟨by linarith [(abs_le.mp ht).1], by linarith [(abs_le.mp ht).2]⟩)]
  have hle : |Real.sin t| ≤ |Real.cos t| := by
    rw [hst, hct]
    have hsub : Real.cos |t| - Real.sin |t| = Real.sqrt 2 * Real.sin (Real.pi / 4 - |t|) := by
      rw [Real.sin_sub, Real.sin_pi_div_four, Real.cos_pi_div_four]
      have hsq : Real.sqrt 2 ^ 2 = 2 := Real.sq_sqrt (by norm_num)
      linear_combination (-(Real.cos |t| - Real.sin |t|) / 2) * hsq
    have hnn : 0 ≤ Real.sin (Real.pi / 4 - |t|) :=
      Real.sin_nonneg_of_nonneg_of_le_pi (by linarith) (by linarith [abs_nonneg t])
    nlinarith only [hsub, hnn, Real.sqrt_nonneg 2]
  have hsin_eq : sinTilt t = Real.sin |t| := by
    unfold sinTilt; rw [min_eq_right hle, hst]
  unfold unsignedTilt
  rw [hsin_eq, Real.arcsin_sin (by linarith [abs_nonneg t]) (by linarith)]

theorem unsignedTilt_exists_int (α : ℝ) :
    ∃ m : ℤ, unsignedTilt α = |α - (m : ℝ) * (Real.pi / 2)| := by
  have hpi := Real.pi_pos
  let q : ℝ := Real.pi / 2
  have hq : 0 < q := half_pos hpi
  let m : ℤ := Int.floor (α / q + 1 / 2)
  have hm1 : (m : ℝ) ≤ α / q + 1 / 2 := Int.floor_le _
  have hm2 : α / q + 1 / 2 < (m : ℝ) + 1 := Int.lt_floor_add_one _
  have hle : |α - (m : ℝ) * q| ≤ Real.pi / 4 := by
    rw [abs_le]
    have ha : (m : ℝ) * q - q / 2 ≤ α := by
      have := mul_le_mul_of_nonneg_right hm1 hq.le
      rw [add_mul, div_mul_cancel₀ _ hq.ne'] at this; linarith
    have hb : α ≤ (m : ℝ) * q + q / 2 := by
      have := mul_lt_mul_of_pos_right hm2 hq
      rw [add_mul, div_mul_cancel₀ _ hq.ne'] at this; linarith
    dsimp only [q] at ha hb ⊢; exact ⟨by linarith, by linarith⟩
  refine ⟨m, ?_⟩
  have heq : α - (m : ℝ) * (Real.pi / 2) = α + ((-m : ℤ) : ℝ) * (Real.pi / 2) := by push_cast; ring
  rw [← unsignedTilt_add_int_mul_pi_div_two α (-m), ← heq, unsignedTilt_eq_abs_of_abs_le hle]

theorem unsignedTilt_le_abs_sub_int (α : ℝ) (m : ℤ) :
    unsignedTilt α ≤ |α - (m : ℝ) * (Real.pi / 2)| := by
  by_cases hle : |α - (m : ℝ) * (Real.pi / 2)| ≤ Real.pi / 4
  · have heq : α - (m : ℝ) * (Real.pi / 2) = α + ((-m : ℤ) : ℝ) * (Real.pi / 2) := by push_cast; ring
    rw [← unsignedTilt_add_int_mul_pi_div_two α (-m), ← heq, unsignedTilt_eq_abs_of_abs_le hle]
  · exact (unsignedTilt_bounds α).2.1.trans (le_of_not_ge hle)

theorem angleDistC4_nonneg (α β : ℝ) : 0 ≤ angleDistC4 α β :=
  (unsignedTilt_bounds _).1

theorem angleDistC4_le (α β : ℝ) : angleDistC4 α β ≤ Real.pi / 4 :=
  (unsignedTilt_bounds _).2.1

theorem angleDistC4_self (α : ℝ) : angleDistC4 α α = 0 := by
  unfold angleDistC4; rw [sub_self, unsignedTilt_eq_abs_of_abs_le (by simp; positivity), abs_zero]

theorem angleDistC4_symm (α β : ℝ) : angleDistC4 α β = angleDistC4 β α := by
  unfold angleDistC4; rw [← neg_sub β α, unsignedTilt_neg]

theorem angleDistC4_triangle (α β γ : ℝ) :
    angleDistC4 α γ ≤ angleDistC4 α β + angleDistC4 β γ := by
  rcases unsignedTilt_exists_int (α - β) with ⟨m1, hm1⟩
  rcases unsignedTilt_exists_int (β - γ) with ⟨m2, hm2⟩
  unfold angleDistC4 at *
  have h1 := unsignedTilt_le_abs_sub_int (α - γ) (m1 + m2)
  have hsplit : α - γ - ((m1 + m2 : ℤ) : ℝ) * (Real.pi / 2) =
      (α - β - (m1 : ℝ) * (Real.pi / 2)) + (β - γ - (m2 : ℝ) * (Real.pi / 2)) := by
    push_cast; ring
  rw [hsplit] at h1
  exact h1.trans ((abs_add_le _ _).trans (by rw [hm1, hm2]))

theorem abs_unsignedTilt_sub_le (α β : ℝ) :
    |unsignedTilt α - unsignedTilt β| ≤ angleDistC4 α β := by
  have h1 : unsignedTilt α ≤ unsignedTilt β + angleDistC4 α β := by
    have ht := angleDistC4_triangle α β 0
    change unsignedTilt (α - 0) ≤ angleDistC4 α β + unsignedTilt (β - 0) at ht
    simp only [sub_zero] at ht; linarith
  have h2 : unsignedTilt β ≤ unsignedTilt α + angleDistC4 α β := by
    have ht := angleDistC4_triangle β α 0
    change unsignedTilt (β - 0) ≤ angleDistC4 β α + unsignedTilt (α - 0) at ht
    simp only [sub_zero] at ht; rw [angleDistC4_symm] at ht; linarith
  rw [abs_le]; exact ⟨by linarith, by linarith⟩

theorem abs_sinTilt_sub_le (α β : ℝ) :
    |sinTilt α - sinTilt β| ≤ angleDistC4 α β := by
  rw [← (unsignedTilt_bounds α).2.2.1, ← (unsignedTilt_bounds β).2.2.1]
  exact (Real.abs_sin_sub_sin_le _ _).trans (abs_unsignedTilt_sub_le α β)

/-- A `C_4`-invariant weight on square orientations vanishing at `0` with Lipschitz constant `Lw`. -/
structure IsC4TiltWeight (w : ℝ → ℝ) (Lw : ℝ) : Prop where
  hL_nn : 0 ≤ Lw
  hZero : w 0 = 0
  hLip : ∀ α β : ℝ, |w α - w β| ≤ Lw * angleDistC4 α β

theorem IsC4TiltWeight.abs_le {w : ℝ → ℝ} {Lw : ℝ} (hw : IsC4TiltWeight w Lw) (α : ℝ) :
    |w α| ≤ Lw * (Real.pi / 4) := by
  have h := hw.hLip α 0
  rw [hw.hZero, sub_zero] at h
  exact h.trans (mul_le_mul_of_nonneg_left (angleDistC4_le α 0) hw.hL_nn)

/-- Pullback of a unit square under `rigidEquiv c φ`. -/
def UnitSquare.pullbackRigid (c : Fin 2 → ℝ) (φ : ℝ) (q : UnitSquare) : UnitSquare :=
  { center := (rigidEquiv c φ).symm q.center, angle := q.angle - φ }

theorem UnitSquare.mem_pullbackRigid_iff (c : Fin 2 → ℝ) (φ : ℝ) (q : UnitSquare) (x : Fin 2 → ℝ) :
    (x ∈ (q.pullbackRigid c φ).openRegion ↔ rigidEquiv c φ x ∈ q.openRegion) ∧
    (x ∈ (q.pullbackRigid c φ).closedRegion ↔ rigidEquiv c φ x ∈ q.closedRegion) := by
  have hcs := Real.cos_sq_add_sin_sq φ
  have hdx : (rigidEquiv c φ x) 0 - q.center 0 =
      Real.cos φ * (x 0 - (q.pullbackRigid c φ).center 0) -
        Real.sin φ * (x 1 - (q.pullbackRigid c φ).center 1) := by
    simp only [pullbackRigid, rigidEquiv_apply, rigidEquiv_symm_apply, Pi.add_apply, vec2_zero, vec2_one]
    linear_combination (q.center 0 - c 0) * hcs
  have hdy : (rigidEquiv c φ x) 1 - q.center 1 =
      Real.sin φ * (x 0 - (q.pullbackRigid c φ).center 0) +
        Real.cos φ * (x 1 - (q.pullbackRigid c φ).center 1) := by
    simp only [pullbackRigid, rigidEquiv_apply, rigidEquiv_symm_apply, Pi.add_apply, vec2_zero, vec2_one]
    linear_combination (q.center 1 - c 1) * hcs
  have hu : Real.cos (q.angle - φ) * (x 0 - (q.pullbackRigid c φ).center 0) +
      Real.sin (q.angle - φ) * (x 1 - (q.pullbackRigid c φ).center 1) =
      Real.cos q.angle * ((rigidEquiv c φ x) 0 - q.center 0) +
      Real.sin q.angle * ((rigidEquiv c φ x) 1 - q.center 1) := by
    rw [hdx, hdy, Real.cos_sub, Real.sin_sub]; ring
  have hv : -Real.sin (q.angle - φ) * (x 0 - (q.pullbackRigid c φ).center 0) +
      Real.cos (q.angle - φ) * (x 1 - (q.pullbackRigid c φ).center 1) =
      -Real.sin q.angle * ((rigidEquiv c φ x) 0 - q.center 0) +
      Real.cos q.angle * ((rigidEquiv c φ x) 1 - q.center 1) := by
    rw [hdx, hdy, Real.cos_sub, Real.sin_sub]; ring
  constructor
  · change (|Real.cos (q.angle - φ) * _ + Real.sin (q.angle - φ) * _| < 1 / 2 ∧
      |-Real.sin (q.angle - φ) * _ + Real.cos (q.angle - φ) * _| < 1 / 2) ↔ _
    rw [hu, hv]; rfl
  · change (|Real.cos (q.angle - φ) * _ + Real.sin (q.angle - φ) * _| ≤ 1 / 2 ∧
      |-Real.sin (q.angle - φ) * _ + Real.cos (q.angle - φ) * _| ≤ 1 / 2) ↔ _
    rw [hu, hv]; rfl

/-- Vertical reflection `(x₀, x₁) ↦ (x₀, -x₁)` as a measure-preserving measurable equivalence. -/
def reflYEquiv : (Fin 2 → ℝ) ≃ᵐ (Fin 2 → ℝ) where
  toFun x := vec2 (x 0) (-x 1)
  invFun x := vec2 (x 0) (-x 1)
  left_inv x := by ext i; fin_cases i <;> simp [vec2]
  right_inv x := by ext i; fin_cases i <;> simp [vec2]
  measurable_toFun := Measurable.of_eval fun i => by
    fin_cases i
    · exact measurable_pi_apply 0
    · exact (measurable_pi_apply 1).neg
  measurable_invFun := Measurable.of_eval fun i => by
    fin_cases i
    · exact measurable_pi_apply 0
    · exact (measurable_pi_apply 1).neg

theorem reflYEquiv_measurePreserving : MeasurePreserving reflYEquiv volume volume := by
  have hneg : MeasurePreserving (fun t : ℝ => -t) volume volume := by
    refine ⟨measurable_neg, Measure.ext fun s hs => ?_⟩
    rw [Measure.map_apply measurable_neg hs]
    have hpre : (fun t : ℝ => -t) ⁻¹' s = (LinearEquiv.neg ℝ : ℝ ≃ₗ[ℝ] ℝ) ⁻¹' s := rfl
    rw [hpre, Measure.addHaar_preimage_linearEquiv]
    have hdet : LinearMap.det (LinearEquiv.neg ℝ : ℝ ≃ₗ[ℝ] ℝ).symm.toLinearMap = -1 := by
      have h1 : (LinearEquiv.neg ℝ : ℝ ≃ₗ[ℝ] ℝ).symm.toLinearMap = (-1 : ℝ) • LinearMap.id := by
        ext; simp
      rw [h1, LinearMap.det_smul, LinearMap.det_id, Module.finrank_self]; norm_num
    rw [hdet]; simp
  have h1 : ∀ a : Fin 2, MeasurePreserving (fun t : ℝ => if a = 0 then t else -t) volume volume := fun a => by
    fin_cases a
    · exact MeasurePreserving.id volume
    · exact hneg
  have hpi := measurePreserving_pi (fun _ : Fin 2 => (volume : Measure ℝ)) (fun _ : Fin 2 => (volume : Measure ℝ)) h1
  convert hpi using 1
  funext x; ext a; fin_cases a <;> simp [reflYEquiv, vec2]

theorem reflYEquiv_preserves_normSq (u v : Fin 2 → ℝ) :
    normSq2 (reflYEquiv u - reflYEquiv v) = normSq2 (u - v) := by
  unfold normSq2 reflYEquiv; simp only [MeasurableEquiv.coe_mk, Equiv.coe_fn_mk, Pi.sub_apply, vec2_zero, vec2_one]; ring

/-- Vertical reflection of a unit square. -/
def UnitSquare.reflectY (q : UnitSquare) : UnitSquare :=
  { center := reflYEquiv q.center, angle := -q.angle }

theorem UnitSquare.mem_reflectY_iff (q : UnitSquare) (x : Fin 2 → ℝ) :
    (x ∈ q.reflectY.openRegion ↔ reflYEquiv x ∈ q.openRegion) ∧
    (x ∈ q.reflectY.closedRegion ↔ reflYEquiv x ∈ q.closedRegion) := by
  have hu : Real.cos (-q.angle) * (x 0 - q.reflectY.center 0) +
      Real.sin (-q.angle) * (x 1 - q.reflectY.center 1) =
      Real.cos q.angle * ((reflYEquiv x) 0 - q.center 0) +
      Real.sin q.angle * ((reflYEquiv x) 1 - q.center 1) := by
    simp only [UnitSquare.reflectY, reflYEquiv, MeasurableEquiv.coe_mk, Equiv.coe_fn_mk,
      vec2_zero, vec2_one, Real.cos_neg, Real.sin_neg]; ring
  have hv : -Real.sin (-q.angle) * (x 0 - q.reflectY.center 0) +
      Real.cos (-q.angle) * (x 1 - q.reflectY.center 1) =
      -(-Real.sin q.angle * ((reflYEquiv x) 0 - q.center 0) +
      Real.cos q.angle * ((reflYEquiv x) 1 - q.center 1)) := by
    simp only [UnitSquare.reflectY, reflYEquiv, MeasurableEquiv.coe_mk, Equiv.coe_fn_mk,
      vec2_zero, vec2_one, Real.cos_neg, Real.sin_neg]; ring
  constructor
  · change (|Real.cos (-q.angle) * _ + Real.sin (-q.angle) * _| < 1 / 2 ∧
      |-Real.sin (-q.angle) * _ + Real.cos (-q.angle) * _| < 1 / 2) ↔ _
    rw [hu, hv, abs_neg]; rfl
  · change (|Real.cos (-q.angle) * _ + Real.sin (-q.angle) * _| ≤ 1 / 2 ∧
      |-Real.sin (-q.angle) * _ + Real.cos (-q.angle) * _| ≤ 1 / 2) ↔ _
    rw [hu, hv, abs_neg]; rfl

theorem UnitSquare.openRegion_convex (q : UnitSquare) {x y : Fin 2 → ℝ}
    (hx : x ∈ q.openRegion) (hy : y ∈ q.openRegion) {t : ℝ} (ht0 : 0 ≤ t) (ht1 : t ≤ 1) :
    (1 - t) • x + t • y ∈ q.openRegion := by
  have hu : Real.cos q.angle * (((1 - t) • x + t • y) 0 - q.center 0) +
      Real.sin q.angle * (((1 - t) • x + t • y) 1 - q.center 1) =
      (1 - t) * (Real.cos q.angle * (x 0 - q.center 0) + Real.sin q.angle * (x 1 - q.center 1)) +
      t * (Real.cos q.angle * (y 0 - q.center 0) + Real.sin q.angle * (y 1 - q.center 1)) := by
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]; ring
  have hv : -Real.sin q.angle * (((1 - t) • x + t • y) 0 - q.center 0) +
      Real.cos q.angle * (((1 - t) • x + t • y) 1 - q.center 1) =
      (1 - t) * (-Real.sin q.angle * (x 0 - q.center 0) + Real.cos q.angle * (x 1 - q.center 1)) +
      t * (-Real.sin q.angle * (y 0 - q.center 0) + Real.cos q.angle * (y 1 - q.center 1)) := by
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]; ring
  have hconv : ∀ a b : ℝ, |a| < 1 / 2 → |b| < 1 / 2 → |(1 - t) * a + t * b| < 1 / 2 := fun a b ha hb => by
    rw [abs_lt] at ha hb ⊢
    rcases eq_or_lt_of_le ht0 with rfl | ht0'
    · rw [sub_zero, one_mul, zero_mul, add_zero]; exact ha
    · rcases eq_or_lt_of_le ht1 with rfl | ht1'
      · rw [sub_self, zero_mul, one_mul, zero_add]; exact hb
      · exact ⟨by nlinarith only [ha.1, hb.1, ht0', ht1'], by nlinarith only [ha.2, hb.2, ht0', ht1']⟩
  exact ⟨by change |Real.cos q.angle * _ + Real.sin q.angle * _| < 1 / 2; rw [hu]; exact hconv _ _ hx.1 hy.1,
    by change |-Real.sin q.angle * _ + Real.cos q.angle * _| < 1 / 2; rw [hv]; exact hconv _ _ hx.2 hy.2⟩

theorem UnitSquare.openRegion_isOpen (q : UnitSquare) : IsOpen q.openRegion := by
  have hpre := q.preimage_openRegion
  have heq : q.openRegion = (rigidEquiv q.center q.angle).symm ⁻¹' stdOpenSquare := by
    ext x; change x ∈ q.openRegion ↔ (rigidEquiv q.center q.angle).symm x ∈ stdOpenSquare
    rw [← hpre, Set.mem_preimage, (rigidEquiv q.center q.angle).apply_symm_apply]
  rw [heq]
  have hcont : Continuous (rigidEquiv q.center q.angle).symm := by
    have hfun : ((rigidEquiv q.center q.angle).symm : (Fin 2 → ℝ) → (Fin 2 → ℝ)) =
        fun x => (rotLinearEquiv q.angle).symm (x - q.center) := by
      funext x; ext i; fin_cases i <;> simp [rigidEquiv_symm_apply, rotLinearEquiv, vec2]
    rw [hfun]
    exact (rotLinearEquiv q.angle).symm.toContinuousLinearEquiv.continuous.comp (continuous_id.sub continuous_const)
  exact (isOpen_set_pi Set.finite_univ fun _ _ => isOpen_Ioo).preimage hcont

/-! ## Section 2: Horizontal Slice Width Bounds -/

/-- Vertical bounds `(yMin q, yMax q)` of a rotated unit square `q`. -/
def UnitSquare.yMin (q : UnitSquare) : ℝ := q.center 1 - (cosTilt q.angle + sinTilt q.angle) / 2
def UnitSquare.yMax (q : UnitSquare) : ℝ := q.center 1 + (cosTilt q.angle + sinTilt q.angle) / 2

theorem UnitSquare.ySpan_ge_one (q : UnitSquare) : 1 ≤ q.yMax - q.yMin := by
  have heq : q.yMax - q.yMin = cosTilt q.angle + sinTilt q.angle := by
    unfold UnitSquare.yMin UnitSquare.yMax; ring
  rw [heq]
  have hsq := cosTilt_sq_add_sinTilt_sq q.angle
  have hb := sinTilt_bounds q.angle
  have hpos : 0 ≤ cosTilt q.angle + sinTilt q.angle := by
    linarith [hb.1, hb.2.2.1, Real.sqrt_pos.mpr (by norm_num : (0 : ℝ) < 2)]
  have hsq2 : 1 ≤ (cosTilt q.angle + sinTilt q.angle) ^ 2 := by
    have hcs_nn : 0 ≤ cosTilt q.angle * sinTilt q.angle :=
      mul_nonneg (le_trans hb.1 (by linarith only [hb.2.1, hb.2.2.1])) hb.1
    have hexp : (cosTilt q.angle + sinTilt q.angle) ^ 2 =
        cosTilt q.angle ^ 2 + sinTilt q.angle ^ 2 + 2 * (cosTilt q.angle * sinTilt q.angle) := by ring
    linarith only [hsq, hcs_nn, hexp]
  nlinarith only [hsq2, hpos]

/-- Helper for horizontal slice width when `s > 0` and `|c * dx + σ * dy| < 1/2, |-σ * dx + c * dy| < 1/2`. -/
private theorem horizSlice_signed_aux {c s dy c0 : ℝ}
    (hcs : c ^ 2 + s ^ 2 = 1) (hc0 : 0 < c) (hc1 : c ≤ 1) (hs0 : 0 < s) (hs1 : s ≤ 1)
    (hdy : |dy| < (c + s) / 2) :
    let ylo := (c + s) / 2 + dy
    let yhi := (c + s) / 2 - dy
    let a := c0 + max ((-(1 / 2) - s * dy) / c) ((-(1 / 2) + c * dy) / s)
    let b := c0 + min ((1 / 2 - s * dy) / c) ((1 / 2 + c * dy) / s)
    a < b ∧
    (∀ u : ℝ, (|c * (u - c0) + s * dy| < 1 / 2 ∧ |-s * (u - c0) + c * dy| < 1 / 2) ↔ a < u ∧ u < b) ∧
    min (2 * min ylo yhi) 1 ≤ b - a := by
  intro ylo yhi a b
  have h2cs : 2 * c * s ≤ 1 := by nlinarith only [hcs, sq_nonneg (c - s)]
  have hylo_pos : 0 < ylo := by dsimp only [ylo]; linarith [(abs_lt.mp hdy).1]
  have hyhi_pos : 0 < yhi := by dsimp only [yhi]; linarith [(abs_lt.mp hdy).2]
  have hd1 : 1 ≤ (1 / 2 - s * dy) / c - (-(1 / 2) - s * dy) / c := by
    rw [← sub_div, show (1 / 2 - s * dy) - (-(1 / 2) - s * dy) = 1 by ring, one_le_div hc0]; exact hc1
  have hd2 : 1 ≤ (1 / 2 + c * dy) / s - (-(1 / 2) + c * dy) / s := by
    rw [← sub_div, show (1 / 2 + c * dy) - (-(1 / 2) + c * dy) = 1 by ring, one_le_div hs0]; exact hs1
  have hd3 : 2 * yhi ≤ (1 / 2 - s * dy) / c - (-(1 / 2) + c * dy) / s := by
    have hnum : (1 / 2 - s * dy) / c - (-(1 / 2) + c * dy) / s = yhi / (c * s) := by
      dsimp only [yhi]; field_simp [hc0.ne', hs0.ne']; linear_combination -2 * dy * hcs
    rw [hnum, le_div_iff₀ (mul_pos hc0 hs0)]; nlinarith only [h2cs, hyhi_pos]
  have hd4 : 2 * ylo ≤ (1 / 2 + c * dy) / s - (-(1 / 2) - s * dy) / c := by
    have hnum : (1 / 2 + c * dy) / s - (-(1 / 2) - s * dy) / c = ylo / (c * s) := by
      dsimp only [ylo]; field_simp [hc0.ne', hs0.ne']; linear_combination 2 * dy * hcs
    rw [hnum, le_div_iff₀ (mul_pos hc0 hs0)]; nlinarith only [h2cs, hylo_pos]
  have hgap : min (2 * min ylo yhi) 1 ≤ b - a := by
    set m := min (2 * min ylo yhi) 1
    have hm1 : m ≤ 1 := min_le_right _ _
    have hm2 : m ≤ 2 * ylo := (min_le_left _ _).trans (mul_le_mul_of_nonneg_left (min_le_left _ _) (by norm_num))
    have hm3 : m ≤ 2 * yhi := (min_le_left _ _).trans (mul_le_mul_of_nonneg_left (min_le_right _ _) (by norm_num))
    dsimp only [a, b]
    rcases le_total ((-(1 / 2) - s * dy) / c) ((-(1 / 2) + c * dy) / s) with hL | hL <;>
      rcases le_total ((1 / 2 - s * dy) / c) ((1 / 2 + c * dy) / s) with hR | hR
    · rw [max_eq_right hL, min_eq_left hR]; linarith only [hm3, hd3]
    · rw [max_eq_right hL, min_eq_right hR]; linarith only [hm1, hd2]
    · rw [max_eq_left hL, min_eq_left hR]; linarith only [hm1, hd1]
    · rw [max_eq_left hL, min_eq_right hR]; linarith only [hm2, hd4]
  have hab : a < b := by
    have hpos : 0 < min (2 * min ylo yhi) 1 := lt_min (mul_pos (by norm_num) (lt_min hylo_pos hyhi_pos)) one_pos
    linarith only [hpos, hgap]
  refine ⟨hab, fun u => ?_, hgap⟩
  rw [abs_lt, abs_lt]; dsimp only [a, b]
  constructor
  · rintro ⟨⟨h1, h2⟩, ⟨h3, h4⟩⟩
    have hl1 : (-(1 / 2) - s * dy) / c < u - c0 := (div_lt_iff₀ hc0).mpr (by linarith only [h1])
    have hl2 : (-(1 / 2) + c * dy) / s < u - c0 := (div_lt_iff₀ hs0).mpr (by linarith only [h4])
    have hu1 : u - c0 < (1 / 2 - s * dy) / c := (lt_div_iff₀ hc0).mpr (by linarith only [h2])
    have hu2 : u - c0 < (1 / 2 + c * dy) / s := (lt_div_iff₀ hs0).mpr (by linarith only [h3])
    exact ⟨by linarith only [max_lt hl1 hl2], by linarith only [lt_min hu1 hu2]⟩
  · rintro ⟨hl, hu⟩
    have hl1 : (-(1 / 2) - s * dy) / c < u - c0 := by linarith only [le_max_left ((-(1 / 2) - s * dy) / c) ((-(1 / 2) + c * dy) / s), hl]
    have hl2 : (-(1 / 2) + c * dy) / s < u - c0 := by linarith only [le_max_right ((-(1 / 2) - s * dy) / c) ((-(1 / 2) + c * dy) / s), hl]
    have hu1 : u - c0 < (1 / 2 - s * dy) / c := by linarith only [min_le_left ((1 / 2 - s * dy) / c) ((1 / 2 + c * dy) / s), hu]
    have hu2 : u - c0 < (1 / 2 + c * dy) / s := by linarith only [min_le_right ((1 / 2 - s * dy) / c) ((1 / 2 + c * dy) / s), hu]
    have l1 := (div_lt_iff₀ hc0).mp hl1
    have l2 := (div_lt_iff₀ hs0).mp hl2
    have u1 := (lt_div_iff₀ hc0).mp hu1
    have u2 := (lt_div_iff₀ hs0).mp hu2
    exact ⟨⟨by linarith only [l1], by linarith only [u1]⟩, ⟨by linarith only [u2], by linarith only [l2]⟩⟩

/-- Exact horizontal slice characterization and width lower bound for any rotated unit square `q`. -/
theorem UnitSquare.horizSlice_bounds (q : UnitSquare) :
    (∀ x ∈ q.openRegion, q.yMin < x 1 ∧ x 1 < q.yMax) ∧
    (∀ y : ℝ, q.yMin < y → y < q.yMax →
      ∃ a b : ℝ, a < b ∧
        (∀ u : ℝ, vec2 u y ∈ q.openRegion ↔ a < u ∧ u < b) ∧
        min (2 * min (y - q.yMin) (q.yMax - y)) 1 ≤ b - a) := by
  let c := cosTilt q.angle
  let s := sinTilt q.angle
  let σ := signedSin q.angle
  have hcs : c ^ 2 + s ^ 2 = 1 := cosTilt_sq_add_sinTilt_sq q.angle
  have hb := sinTilt_bounds q.angle
  have habs : |σ| = s := abs_signedSin_eq q.angle
  have hrt2 : 0 < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
  have hc_pos : 0 < c := lt_of_lt_of_le (div_pos one_pos hrt2) hb.2.2.1
  have hc_le1 : c ≤ 1 := hb.2.2.2
  have hs_le1 : s ≤ 1 := hb.2.1.trans (div_le_one_of_le₀
    (by rw [← Real.sqrt_one]; exact Real.sqrt_le_sqrt (by norm_num)) hrt2.le)
  constructor
  · intro x hx
    rcases (q.mem_regions_iff_canonLocal x).1.mp hx with ⟨h0, h1⟩
    have hdy : x 1 - q.center 1 = σ * q.canonLocal x 0 + c * q.canonLocal x 1 := by
      unfold UnitSquare.canonLocal; simp only [vec2_zero, vec2_one]
      have hσ2 : σ ^ 2 = s ^ 2 := by rw [← sq_abs, habs]
      linear_combination -(x 1 - q.center 1) * (by linarith only [hcs, hσ2] : c ^ 2 + σ ^ 2 - 1 = 0)
    have habs_dy : |x 1 - q.center 1| < (c + s) / 2 := by
      rw [hdy]
      calc |σ * q.canonLocal x 0 + c * q.canonLocal x 1|
          ≤ |σ * q.canonLocal x 0| + |c * q.canonLocal x 1| := abs_add_le _ _
        _ = s * |q.canonLocal x 0| + c * |q.canonLocal x 1| := by
            rw [abs_mul, abs_mul, habs, abs_of_pos hc_pos]
        _ < s * (1 / 2) + c * (1 / 2) := by
            nlinarith only [h0, h1, hb.1, hc_pos, abs_nonneg (q.canonLocal x 0), abs_nonneg (q.canonLocal x 1)]
        _ = (c + s) / 2 := by ring
    unfold UnitSquare.yMin UnitSquare.yMax
    rcases abs_lt.mp habs_dy with ⟨hl, hu⟩; exact ⟨by linarith only [hl], by linarith only [hu]⟩
  · intro y hy1 hy2
    have hdy_abs : |y - q.center 1| < (c + s) / 2 := by
      simp only [UnitSquare.yMin, UnitSquare.yMax] at hy1 hy2
      rw [abs_lt]; exact ⟨by linarith only [hy1], by linarith only [hy2]⟩
    by_cases hs0 : s = 0
    · have hσ0 : σ = 0 := abs_eq_zero.mp (habs.trans hs0)
      have hc1 : c = 1 := by nlinarith only [hcs, hs0, hc_pos]
      refine ⟨q.center 0 - 1 / 2, q.center 0 + 1 / 2, by linarith, fun u => ?_, ?_⟩
      · rw [(q.mem_regions_iff_canonLocal (vec2 u y)).1]
        have h1 : q.canonLocal (vec2 u y) 0 = u - q.center 0 := by
          unfold UnitSquare.canonLocal; change c * (u - q.center 0) + σ * (y - q.center 1) = _; rw [hc1, hσ0]; ring
        have h2 : q.canonLocal (vec2 u y) 1 = y - q.center 1 := by
          unfold UnitSquare.canonLocal; change -σ * (u - q.center 0) + c * (y - q.center 1) = _; rw [hc1, hσ0]; ring
        rw [h1, h2, abs_lt]
        have hdy' : |y - q.center 1| < 1 / 2 := by
          have : (c + s) / 2 = 1 / 2 := by rw [hc1, hs0]; norm_num
          rwa [this] at hdy_abs
        exact ⟨fun h => ⟨by linarith only [h.1.1], by linarith only [h.1.2]⟩,
          fun ⟨ha, hbu⟩ => ⟨⟨by linarith only [ha], by linarith only [hbu]⟩, hdy'⟩⟩
      · exact (min_le_right _ _).trans (by linarith)
    · have hs_pos : 0 < s := lt_of_le_of_ne hb.1 (Ne.symm hs0)
      rcases eq_or_eq_neg_of_abs_eq habs with hσp | hσn
      · rcases horizSlice_signed_aux hcs hc_pos hc_le1 hs_pos hs_le1 hdy_abs (c0 := q.center 0) with ⟨hab, hiff, hgap⟩
        refine ⟨_, _, hab, fun u => ?_, ?_⟩
        · rw [(q.mem_regions_iff_canonLocal (vec2 u y)).1]
          have h1 : q.canonLocal (vec2 u y) 0 = c * (u - q.center 0) + s * (y - q.center 1) := by
            unfold UnitSquare.canonLocal; change c * (u - q.center 0) + σ * (y - q.center 1) = _; rw [hσp]
          have h2 : q.canonLocal (vec2 u y) 1 = -s * (u - q.center 0) + c * (y - q.center 1) := by
            unfold UnitSquare.canonLocal; change -σ * (u - q.center 0) + c * (y - q.center 1) = _; rw [hσp]
          rw [h1, h2]; exact hiff u
        · have heq1 : (c + s) / 2 + (y - q.center 1) = y - q.yMin := by unfold UnitSquare.yMin; ring
          have heq2 : (c + s) / 2 - (y - q.center 1) = q.yMax - y := by unfold UnitSquare.yMax; ring
          rwa [heq1, heq2] at hgap
      · have hndy : |-(y - q.center 1)| < (c + s) / 2 := by rwa [abs_neg]
        rcases horizSlice_signed_aux hcs hc_pos hc_le1 hs_pos hs_le1 hndy (c0 := q.center 0) with ⟨hab, hiff, hgap⟩
        refine ⟨_, _, hab, fun u => ?_, ?_⟩
        · rw [(q.mem_regions_iff_canonLocal (vec2 u y)).1]
          have h1 : q.canonLocal (vec2 u y) 0 = c * (u - q.center 0) + s * (-(y - q.center 1)) := by
            unfold UnitSquare.canonLocal; change c * (u - q.center 0) + σ * (y - q.center 1) = _; rw [hσn]; ring
          have h2 : q.canonLocal (vec2 u y) 1 = -(-s * (u - q.center 0) + c * (-(y - q.center 1))) := by
            unfold UnitSquare.canonLocal; change -σ * (u - q.center 0) + c * (y - q.center 1) = _; rw [hσn]; ring
          rw [h1, h2, abs_neg]; exact hiff u
        · have heq1 : (c + s) / 2 + -(y - q.center 1) = q.yMax - y := by unfold UnitSquare.yMax; ring
          have heq2 : (c + s) / 2 - -(y - q.center 1) = y - q.yMin := by unfold UnitSquare.yMin; ring
          rw [heq1, heq2, min_comm (q.yMax - y) (y - q.yMin)] at hgap; exact hgap

/-! ## Section 3: Edge-Wedge Void Estimate -/

/-- Elementary trigonometry: `θ ≤ sin θ / cos θ` on `[0, π / 4]`. -/
private theorem le_sin_div_cos {θ : ℝ} (h0 : 0 ≤ θ) (h1 : θ ≤ Real.pi / 4) :
    θ ≤ Real.sin θ / Real.cos θ := by
  have hpi := Real.pi_pos
  have hc : 0 < Real.cos θ := Real.cos_pos_of_mem_Ioo ⟨by linarith, by linarith⟩
  rw [le_div_iff₀ hc]
  have hF : ∀ t ∈ Set.uIcc 0 θ, HasDerivAt (fun s : ℝ => Real.sin s - s * Real.cos s) (t * Real.sin t) t := fun t _ =>
    ((Real.hasDerivAt_sin t).sub ((hasDerivAt_id' t).mul (Real.hasDerivAt_cos t))).congr_deriv (by ring)
  have hint := intervalIntegral.integral_eq_sub_of_hasDerivAt hF
    ((continuous_id.mul Real.continuous_sin).intervalIntegrable 0 θ)
  have hnn : 0 ≤ ∫ t in (0 : ℝ)..θ, t * Real.sin t :=
    intervalIntegral.integral_nonneg h0 fun t ht =>
      mul_nonneg ht.1 (Real.sin_nonneg_of_nonneg_of_le_pi ht.1 (by linarith [ht.2]))
  simp only [Real.sin_zero, zero_mul, sub_zero] at hint
  linarith only [hint, hnn]

/-- Convex crossing into `stdOpenSquare`: if two points of `Q.openRegion` have `y ∈ (-1/2, 1/2)` and
straddle `x = 1/2` (one `< 1/2`, one `≥ 1/2`), then `Q.openRegion` meets `stdOpenSquare`. -/
private theorem convex_cross_right_edge (Q : UnitSquare) {p0 p1 : Fin 2 → ℝ}
    (hp0 : p0 ∈ Q.openRegion) (hp1 : p1 ∈ Q.openRegion)
    (hx0 : p0 0 < 1 / 2) (hx1 : 1 / 2 ≤ p1 0)
    (hy0 : -(1 / 2) < p0 1 ∧ p0 1 < 1 / 2) (hy1 : -(1 / 2) < p1 1 ∧ p1 1 < 1 / 2) :
    ¬ Disjoint Q.openRegion stdOpenSquare := by
  intro hDisj
  let d : ℝ := p1 0 - p0 0
  have hd_pos : 0 < d := by dsimp only [d]; linarith only [hx0, hx1]
  have hd_lt : d < 3 / 2 := by
    have h1 := Q.openRegion_subset_ball hp0
    have h2 := Q.openRegion_subset_ball hp1
    unfold normSq2 at h1 h2; simp only [Pi.sub_apply] at h1 h2
    have hsq : d ^ 2 < 2 := by
      dsimp only [d]
      nlinarith only [h1, h2, sq_nonneg ((p1 0 - Q.center 0) + (p0 0 - Q.center 0)),
        sq_nonneg (p1 1 - Q.center 1), sq_nonneg (p0 1 - Q.center 1)]
    nlinarith only [hsq]
  let δt : ℝ := min (1 / 2) ((1 / 2 - p0 0) / (2 * d))
  have hδt_pos : 0 < δt := lt_min (by norm_num) (div_pos (by linarith only [hx0]) (by linarith only [hd_pos]))
  let t : ℝ := (1 / 2 - p0 0) / d - δt
  have ht0 : 0 ≤ t := by
    have h1 : (1 / 2 - p0 0) / (2 * d) ≤ (1 / 2 - p0 0) / d := by
      rw [div_le_div_iff₀ (by linarith only [hd_pos]) hd_pos]; nlinarith only [hx0, hd_pos]
    have h2 : δt ≤ (1 / 2 - p0 0) / (2 * d) := min_le_right _ _
    dsimp only [t]; linarith only [h1, h2]
  have ht1 : t ≤ 1 := by
    have h1 : (1 / 2 - p0 0) / d ≤ 1 := (div_le_one hd_pos).mpr (by dsimp only [d]; linarith only [hx1])
    dsimp only [t]; linarith only [h1, hδt_pos]
  let z : Fin 2 → ℝ := (1 - t) • p0 + t • p1
  have hzQ : z ∈ Q.openRegion := Q.openRegion_convex hp0 hp1 ht0 ht1
  have hz0 : z 0 = 1 / 2 - δt * d := by
    have hd_ne : p1 0 - p0 0 ≠ 0 := hd_pos.ne'
    dsimp only [z, t, d]; simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    field_simp [hd_ne]; ring
  have hzS : z ∈ stdOpenSquare := by
    intro i _; fin_cases i
    · change -(1 / 2 : ℝ) < z 0 ∧ z 0 < 1 / 2; rw [hz0]
      have hδd : δt * d ≤ (1 / 2 : ℝ) * d := mul_le_mul_of_nonneg_right (min_le_left _ _) hd_pos.le
      exact ⟨by nlinarith only [hδd, hd_lt], by nlinarith only [hδt_pos, hd_pos]⟩
    · change -(1 / 2 : ℝ) < (1 - t) * p0 1 + t * p1 1 ∧ (1 - t) * p0 1 + t * p1 1 < 1 / 2
      rcases eq_or_lt_of_le ht0 with ht0e | ht0'
      · rw [← ht0e, sub_zero, one_mul, zero_mul, add_zero]; exact hy0
      · rcases eq_or_lt_of_le ht1 with ht1e | ht1'
        · rw [ht1e, sub_self, zero_mul, one_mul, zero_add]; exact hy1
        · exact ⟨by nlinarith only [hy0.1, hy1.1, ht0', ht1'], by nlinarith only [hy0.2, hy1.2, ht0', ht1']⟩
  exact Set.disjoint_left.mp hDisj hzQ hzS

/-- Standardized edge-wedge void lemma: `S = (-1/2, 1/2)^2`, `p = (1/2, y3)` with `|y3| ≤ 1/2 - 1/500`. -/
private theorem edge_wedge_void_std (S' : UnitSquare)
    {y3 : ℝ} (hy3 : |y3| ≤ 1 / 2 - (1 / 500 : ℝ))
    (hDisj : Disjoint stdOpenSquare S'.openRegion)
    {q' : Fin 2 → ℝ} (hq' : q' ∈ S'.openRegion)
    (hdist : normSq2 (q' - vec2 (1 / 2) y3) < (1 / 5000 : ℝ) ^ 2)
    (hNegSin : ∀ x : Fin 2 → ℝ, x ∈ S'.openRegion ↔
      |cosTilt S'.angle * (x 0 - S'.center 0) - sinTilt S'.angle * (x 1 - S'.center 1)| < 1 / 2 ∧
      |sinTilt S'.angle * (x 0 - S'.center 0) + cosTilt S'.angle * (x 1 - S'.center 1)| < 1 / 2) :
    ∃ W : Set (Fin 2 → ℝ), MeasurableSet W ∧
      W ⊆ openBall2 (vec2 (1 / 2) y3) (101 / 100) ∧
      Disjoint W stdOpenSquare ∧ Disjoint W S'.openRegion ∧
      (∀ Q : UnitSquare, Disjoint Q.openRegion stdOpenSquare → Disjoint Q.openRegion S'.openRegion →
        Disjoint W Q.openRegion) ∧
      ENNReal.ofReal ((56 / 250000000 : ℝ) * unsignedTilt S'.angle) ≤ volume W := by
  let ρ : ℝ := 1 / 500
  let g0 : ℝ := 1 / 5000
  let c : ℝ := cosTilt S'.angle
  let s : ℝ := sinTilt S'.angle
  let θ : ℝ := unsignedTilt S'.angle
  have hθb := unsignedTilt_bounds S'.angle
  by_cases hs0 : s = 0
  · have hθ0 : θ = 0 := by
      have h1 : θ ≤ (Real.pi / 2) * s := hθb.2.2.2.2.2
      rw [hs0, mul_zero] at h1; linarith only [hθb.1, h1]
    refine ⟨∅, MeasurableSet.empty, Set.empty_subset _, empty_disjoint _,
      empty_disjoint _, fun _ _ _ => empty_disjoint _, ?_⟩
    change ENNReal.ofReal ((56 / 250000000 : ℝ) * θ) ≤ volume (∅ : Set (Fin 2 → ℝ))
    rw [hθ0, mul_zero, ENNReal.ofReal_zero]; exact bot_le
  have hρ_val : ρ = 1 / 500 := rfl
  have hg0_val : g0 = 1 / 5000 := rfl
  have hcs : c ^ 2 + s ^ 2 = 1 := cosTilt_sq_add_sinTilt_sq S'.angle
  have hb := sinTilt_bounds S'.angle
  have hrt2 : 0 < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
  have hc_pos : 0 < c := lt_of_lt_of_le (div_pos one_pos hrt2) hb.2.2.1
  have hs_pos : 0 < s := lt_of_le_of_ne hb.1 (Ne.symm hs0)
  have hs_le_c : s ≤ c := min_le_max
  have hc_gt : (7 / 10 : ℝ) < c := by
    have hsq : (7 / 10 : ℝ) ^ 2 < (1 / Real.sqrt 2) ^ 2 := by
      calc (7 / 10 : ℝ) ^ 2 = 49 / 100 := by norm_num
        _ < 1 / 2 := by norm_num
        _ = (1 / Real.sqrt 2) ^ 2 := by rw [div_pow, one_pow, Real.sq_sqrt (by norm_num)]
    have hinv : 0 < 1 / Real.sqrt 2 := div_pos one_pos hrt2
    have hcb : 1 / Real.sqrt 2 ≤ c := hb.2.2.1
    nlinarith only [hsq, hinv, hcb]
  have htan_le1 : s / c ≤ 1 := (div_le_one hc_pos).mpr hs_le_c
  have htan_ge_θ : θ ≤ s / c := by
    have hsin : Real.sin θ = s := hθb.2.2.1
    have hcos : Real.cos θ = c := hθb.2.2.2.1
    rw [← hsin, ← hcos]; exact le_sin_div_cos hθb.1 hθb.2.1
  have hcot_ge1 : 1 ≤ c / s := (one_le_div hs_pos).mpr hs_le_c
  have hg0_pos : 0 < g0 := by rw [hg0_val]; norm_num
  have hx3_diff : |q' 0 - 1 / 2| < g0 := by
    have hsq : (q' 0 - 1 / 2) ^ 2 < g0 ^ 2 := by
      unfold normSq2 at hdist; simp only [Pi.sub_apply, vec2_zero, vec2_one] at hdist
      rw [hg0_val]; nlinarith only [hdist, sq_nonneg (q' 1 - y3)]
    rw [← sq_abs] at hsq; nlinarith only [hsq, abs_nonneg (q' 0 - 1 / 2), hg0_pos]
  have hy3_diff : |q' 1 - y3| < g0 := by
    have hsq : (q' 1 - y3) ^ 2 < g0 ^ 2 := by
      unfold normSq2 at hdist; simp only [Pi.sub_apply, vec2_zero, vec2_one] at hdist
      rw [hg0_val]; nlinarith only [hdist, sq_nonneg (q' 0 - 1 / 2)]
    rw [← sq_abs] at hsq; nlinarith only [hsq, abs_nonneg (q' 1 - y3), hg0_pos]
  have hy3' : -(1 / 2 : ℝ) + 9 / 10 * ρ < q' 1 ∧ q' 1 < 1 / 2 - 9 / 10 * ρ := by
    rcases abs_le.mp hy3 with ⟨a, b⟩; rcases abs_lt.mp hy3_diff with ⟨d1, d2⟩
    rw [hρ_val]; rw [hg0_val] at d1 d2
    exact ⟨by linarith only [a, d1], by linarith only [b, d2]⟩
  have hx3_ge : (1 / 2 : ℝ) ≤ q' 0 := by
    by_contra hlt; push Not at hlt
    have hmem : q' ∈ stdOpenSquare := by
      intro i _; fin_cases i
      · change -(1 / 2 : ℝ) < q' 0 ∧ q' 0 < 1 / 2
        rcases abs_lt.mp hx3_diff with ⟨d1, _⟩; rw [hg0_val] at d1
        exact ⟨by linarith only [d1], hlt⟩
      · change -(1 / 2 : ℝ) < q' 1 ∧ q' 1 < 1 / 2
        have h1 := hy3'.1; have h2 := hy3'.2; rw [hρ_val] at h1 h2
        exact ⟨by linarith only [h1], by linarith only [h2]⟩
    exact Set.disjoint_left.mp hDisj hmem hq'
  have hx3_lt : q' 0 < 1 / 2 + 1 / 10 * ρ := by
    rcases abs_lt.mp hx3_diff with ⟨_, d2⟩; rw [hρ_val]; rw [hg0_val] at d2; linarith only [d2]
  -- Leftmost vertex `(xL, yL)` and left/right boundary functions of `S'`
  let xL : ℝ := S'.center 0 - (c + s) / 2
  let yL : ℝ := S'.center 1 - (c - s) / 2
  let xSteep : ℝ → ℝ := fun y => xL + (s / c) * (y - yL)
  let xShal : ℝ → ℝ := fun y => xL + (c / s) * (yL - y)
  let xLeft : ℝ → ℝ := fun y => max (xSteep y) (xShal y)
  let xRight : ℝ → ℝ := fun y =>
    S'.center 0 + min ((1 / 2 + s * (y - S'.center 1)) / c) ((1 / 2 - c * (y - S'.center 1)) / s)
  have hSteep_eq : ∀ y, xSteep y = S'.center 0 + (-(1 / 2) + s * (y - S'.center 1)) / c := fun y => by
    dsimp only [xSteep, xL, yL]; field_simp [hc_pos.ne']; linear_combination -hcs
  have hShal_eq : ∀ y, xShal y = S'.center 0 + (-(1 / 2) - c * (y - S'.center 1)) / s := fun y => by
    dsimp only [xShal, xL, yL]; field_simp [hs_pos.ne']; linear_combination -hcs
  have hS'_iff : ∀ u y : ℝ, vec2 u y ∈ S'.openRegion ↔ xLeft y < u ∧ u < xRight y := fun u y => by
    rw [hNegSin (vec2 u y)]; simp only [vec2_zero, vec2_one, abs_lt]
    dsimp only [xLeft, xRight]; rw [hSteep_eq, hShal_eq]
    constructor
    · rintro ⟨⟨h1, h2⟩, ⟨h3, h4⟩⟩
      have hl1 : (-(1 / 2) + s * (y - S'.center 1)) / c < u - S'.center 0 := (div_lt_iff₀ hc_pos).mpr (by linarith only [h1])
      have hl2 : (-(1 / 2) - c * (y - S'.center 1)) / s < u - S'.center 0 := (div_lt_iff₀ hs_pos).mpr (by linarith only [h3])
      have hu1 : u - S'.center 0 < (1 / 2 + s * (y - S'.center 1)) / c := (lt_div_iff₀ hc_pos).mpr (by linarith only [h2])
      have hu2 : u - S'.center 0 < (1 / 2 - c * (y - S'.center 1)) / s := (lt_div_iff₀ hs_pos).mpr (by linarith only [h4])
      exact ⟨max_lt (by linarith only [hl1]) (by linarith only [hl2]), by linarith only [lt_min hu1 hu2]⟩
    · rintro ⟨hl, hu⟩
      have hl1 := (div_lt_iff₀ hc_pos).mp (show (-(1 / 2) + s * (y - S'.center 1)) / c < u - S'.center 0 by
        linarith only [le_max_left (S'.center 0 + (-(1 / 2) + s * (y - S'.center 1)) / c)
          (S'.center 0 + (-(1 / 2) - c * (y - S'.center 1)) / s), hl])
      have hl2 := (div_lt_iff₀ hs_pos).mp (show (-(1 / 2) - c * (y - S'.center 1)) / s < u - S'.center 0 by
        linarith only [le_max_right (S'.center 0 + (-(1 / 2) + s * (y - S'.center 1)) / c)
          (S'.center 0 + (-(1 / 2) - c * (y - S'.center 1)) / s), hl])
      have hu1 := (lt_div_iff₀ hc_pos).mp (show u - S'.center 0 < (1 / 2 + s * (y - S'.center 1)) / c by
        linarith only [min_le_left ((1 / 2 + s * (y - S'.center 1)) / c) ((1 / 2 - c * (y - S'.center 1)) / s), hu])
      have hu2 := (lt_div_iff₀ hs_pos).mp (show u - S'.center 0 < (1 / 2 - c * (y - S'.center 1)) / s by
        linarith only [min_le_right ((1 / 2 + s * (y - S'.center 1)) / c) ((1 / 2 - c * (y - S'.center 1)) / s), hu])
      exact ⟨⟨by linarith only [hl1], by linarith only [hu1]⟩, ⟨by linarith only [hl2], by linarith only [hu2]⟩⟩
  have hS'_nonempty_slice : ∀ y : ℝ, yL - s < y → y < yL + c → xLeft y < xRight y := fun y h1 h2 => by
    have hmin_eq : S'.yMin = yL - s := by unfold UnitSquare.yMin; dsimp only [yL, c, s]; ring
    have hmax_eq : S'.yMax = yL + c := by unfold UnitSquare.yMax; dsimp only [yL, c, s]; ring
    rcases (S'.horizSlice_bounds).2 y (by linarith only [hmin_eq, h1]) (by linarith only [hmax_eq, h2]) with ⟨a, b, hab, hiff, _⟩
    have hm := (hS'_iff ((a + b) / 2) y).mp ((hiff ((a + b) / 2)).mpr ⟨by linarith only [hab], by linarith only [hab]⟩)
    linarith only [hm.1, hm.2]
  have hq'_range : yL - s < q' 1 ∧ q' 1 < yL + c ∧ xLeft (q' 1) < q' 0 := by
    have h1 := (S'.horizSlice_bounds).1 q' hq'
    have hmin_eq : S'.yMin = yL - s := by unfold UnitSquare.yMin; dsimp only [yL, c, s]; ring
    have hmax_eq : S'.yMax = yL + c := by unfold UnitSquare.yMax; dsimp only [yL, c, s]; ring
    have h2 := (hS'_iff (q' 0) (q' 1)).mp (by rwa [vec2_eta])
    exact ⟨by linarith only [h1.1, hmin_eq], by linarith only [h1.2, hmax_eq], h2.1⟩
  have hxLeft_ge_open : ∀ y : ℝ, -(1 / 2) < y → y < 1 / 2 → yL - s < y → y < yL + c → (1 / 2 : ℝ) ≤ xLeft y := by
    intro y hy1 hy2 hys hyc
    by_contra hlt; push Not at hlt
    have hne := hS'_nonempty_slice y hys hyc
    let u0 : ℝ := (xLeft y + min (1 / 2) (xRight y)) / 2
    have hm_gt : xLeft y < min (1 / 2) (xRight y) := lt_min hlt hne
    have hu0_mem : vec2 u0 y ∈ S'.openRegion := (hS'_iff u0 y).mpr
      ⟨by dsimp only [u0]; linarith only [hm_gt],
       by dsimp only [u0]; linarith only [min_le_right (1 / 2 : ℝ) (xRight y), hm_gt]⟩
    have hu0_lt : u0 < 1 / 2 := by dsimp only [u0]; linarith only [min_le_left (1 / 2 : ℝ) (xRight y), hm_gt]
    dsimp only [ρ] at hy3'
    exact convex_cross_right_edge S' hu0_mem hq' hu0_lt hx3_ge ⟨hy1, hy2⟩
      ⟨by linarith only [hy3'.1], by linarith only [hy3'.2]⟩ hDisj.symm
  have hxLeft_ge_closed : ∀ y : ℝ, -(1 / 2) ≤ y → y ≤ 1 / 2 → yL - s ≤ y → y ≤ yL + c → (1 / 2 : ℝ) ≤ xLeft y := by
    intro y hy1 hy2 hys hyc
    have hcont : Continuous xLeft :=
      (continuous_const.add (continuous_const.mul (continuous_id.sub continuous_const))).max
        (continuous_const.add (continuous_const.mul (continuous_const.sub continuous_id)))
    by_contra hlt; push Not at hlt
    rcases Metric.isOpen_iff.mp (isOpen_lt hcont continuous_const) y hlt with ⟨ε, hε, hball⟩
    let α : ℝ := min (1 / 2) (ε / (2 * (|q' 1 - y| + 1)))
    have hα0 : 0 < α := lt_min (by norm_num) (div_pos hε (by positivity))
    have hα1 : α < 1 := (min_le_left _ _).trans_lt (by norm_num)
    let y' : ℝ := (1 - α) * y + α * q' 1
    have hy'_dist : dist y' y < ε := by
      rw [Real.dist_eq, show y' - y = α * (q' 1 - y) by dsimp only [y']; ring, abs_mul, abs_of_pos hα0]
      have h1 : α * |q' 1 - y| ≤ (ε / (2 * (|q' 1 - y| + 1))) * |q' 1 - y| :=
        mul_le_mul_of_nonneg_right (min_le_right _ _) (abs_nonneg _)
      have h2 : (ε / (2 * (|q' 1 - y| + 1))) * |q' 1 - y| < ε := by
        rw [div_mul_eq_mul_div, div_lt_iff₀ (by positivity)]; nlinarith only [hε, abs_nonneg (q' 1 - y)]
      exact h1.trans_lt h2
    have hlt' : xLeft y' < 1 / 2 := hball hy'_dist
    dsimp only [ρ] at hy3'
    have hge' : 1 / 2 ≤ xLeft y' := hxLeft_ge_open y'
      (by dsimp only [y']; nlinarith only [hy1, hy3'.1, hα0, hα1])
      (by dsimp only [y']; nlinarith only [hy2, hy3'.2, hα0, hα1])
      (by dsimp only [y']; nlinarith only [hys, hq'_range.1, hα0, hα1])
      (by dsimp only [y']; nlinarith only [hyc, hq'_range.2.1, hα0, hα1])
    linarith only [hlt', hge']
  have hyL_le : yL ≤ 1 / 2 := by
    by_contra hgt; push Not at hgt
    have h12 : (1 / 2 : ℝ) ≤ xLeft (1 / 2) :=
      hxLeft_ge_closed (1 / 2) (by norm_num) le_rfl (by dsimp only [ρ] at hy3'; linarith only [hq'_range.1, hy3'.2]) (by linarith only [hgt, hc_pos])
    have hxL12 : xLeft (1 / 2) = xShal (1 / 2) := max_eq_right (by
      dsimp only [xSteep, xShal]; nlinarith only [hgt, div_pos hs_pos hc_pos, div_pos hc_pos hs_pos])
    have hxLq' : xLeft (q' 1) = xShal (q' 1) := max_eq_right (by
      dsimp only [xSteep, xShal]; dsimp only [ρ] at hy3'
      nlinarith only [hgt, hy3'.2, div_pos hs_pos hc_pos, div_pos hc_pos hs_pos])
    have hdiff : xShal (q' 1) - xShal (1 / 2) = (c / s) * (1 / 2 - q' 1) := by dsimp only [xShal]; ring
    dsimp only [ρ] at hy3' hx3_lt
    nlinarith only [hq'_range.2.2, h12, hxL12, hxLq', hdiff, hcot_ge1, hy3'.2, hx3_lt]
  have hya_ex : ∃ ya : ℝ, -(1 / 2) ≤ ya ∧ ya + 8 / 10 * ρ ≤ 1 / 2 ∧
      yL ≤ ya ∧ ya + 8 / 10 * ρ ≤ yL + c ∧
      (1 / 2 : ℝ) ≤ xLeft ya ∧ xLeft ya < 1 / 2 + 1 / 10 * ρ := by
    by_cases hcase : q' 1 < yL
    · refine ⟨yL, by dsimp only [ρ] at hy3'; linarith only [hy3'.1, hcase], ?_, le_rfl,
        by dsimp only [ρ]; linarith only [hc_gt], ?_, ?_⟩
      · have h1 : (1 / 2 : ℝ) ≤ xLeft yL :=
          hxLeft_ge_closed yL (by dsimp only [ρ] at hy3'; linarith only [hy3'.1, hcase]) hyL_le
            (by linarith only [hs_pos]) (by linarith only [hc_pos])
        have h2 : xLeft yL = xL := by dsimp only [xLeft, xSteep, xShal]; simp
        have h3 : xLeft (q' 1) = xShal (q' 1) := max_eq_right (by
          dsimp only [xSteep, xShal]; nlinarith only [hcase, div_pos hs_pos hc_pos, div_pos hc_pos hs_pos])
        have hgap : (c / s) * (yL - q' 1) < 1 / 10 * ρ := by
          dsimp only [xShal] at h3; linarith only [hq'_range.2.2, h1, h2, h3, hx3_lt]
        have hdyL : yL - q' 1 < 1 / 10 * ρ := by nlinarith only [hcot_ge1, hcase, hgap]
        dsimp only [ρ] at hy3' ⊢; linarith only [hy3'.2, hdyL]
      · exact hxLeft_ge_closed yL (by dsimp only [ρ] at hy3'; linarith only [hy3'.1, hcase]) hyL_le
          (by linarith only [hs_pos]) (by linarith only [hc_pos])
      · have h2 : xLeft yL = xL := by dsimp only [xLeft, xSteep, xShal]; simp
        have h3 : xL ≤ xLeft (q' 1) := (by dsimp only [xShal]; nlinarith only [hcase, div_pos hc_pos hs_pos] : xL ≤ xShal (q' 1)).trans (le_max_right _ _)
        linarith only [hq'_range.2.2, hx3_lt, h2, h3]
    · push Not at hcase
      let ya : ℝ := max (-(1 / 2)) yL
      have hya_le_q : ya ≤ q' 1 := max_le (by dsimp only [ρ] at hy3'; linarith only [hy3'.1]) hcase
      have hya_top : ya + 8 / 10 * ρ ≤ yL + c := by
        dsimp only [ya, ρ] at hy3' ⊢
        rcases le_total (-(1 / 2 : ℝ)) yL with h | h
        · rw [max_eq_right h]; linarith only [hc_gt]
        · rw [max_eq_left h]; linarith only [hq'_range.2.1, hy3'.1]
      refine ⟨ya, le_max_left _ _, by dsimp only [ρ] at hy3' ⊢; linarith only [hya_le_q, hy3'.2], le_max_right _ _, hya_top,
        hxLeft_ge_closed ya (le_max_left _ _) (by dsimp only [ρ] at hy3'; linarith only [hya_le_q, hy3'.2])
          (by linarith only [le_max_right (-(1 / 2 : ℝ)) yL, hs_pos]) (by dsimp only [ρ] at hya_top; linarith only [hya_top]), ?_⟩
      have hx1 : xLeft ya = xSteep ya := max_eq_left (by
        dsimp only [xSteep, xShal]; nlinarith only [le_max_right (-(1 / 2 : ℝ)) yL, div_pos hs_pos hc_pos, div_pos hc_pos hs_pos])
      have hx2 : xSteep ya ≤ xSteep (q' 1) := by
        dsimp only [xSteep]; nlinarith only [hya_le_q, div_pos hs_pos hc_pos]
      have hx3 : xSteep (q' 1) ≤ xLeft (q' 1) := le_max_left _ _
      linarith only [hq'_range.2.2, hx3_lt, hx1, hx2, hx3]
  rcases hya_ex with ⟨ya, hya_lo, hya_hi, hyL_ya, hya_c, hg_lo, hg_hi⟩
  let g : ℝ := xLeft ya - 1 / 2
  have hg0 : 0 ≤ g := by dsimp only [g]; linarith only [hg_lo]
  have hg1 : g < 1 / 10 * ρ := by dsimp only [g]; linarith only [hg_hi]
  have hxLeft_lin : ∀ y : ℝ, ya ≤ y → xLeft y = 1 / 2 + g + (s / c) * (y - ya) := fun y hy => by
    have h1 : xLeft y = xSteep y := max_eq_left (by
      dsimp only [xSteep, xShal]; nlinarith only [hyL_ya, hy, div_pos hs_pos hc_pos, div_pos hc_pos hs_pos])
    have h2 : xLeft ya = xSteep ya := max_eq_left (by
      dsimp only [xSteep, xShal]; nlinarith only [hyL_ya, div_pos hs_pos hc_pos, div_pos hc_pos hs_pos])
    rw [h1]; dsimp only [g]; rw [h2]; dsimp only [xSteep]; ring
  let W : Set (Fin 2 → ℝ) :=
    {x | ya + 6 / 100 * ρ < x 1 ∧ x 1 < ya + 34 / 100 * ρ ∧ 1 / 2 < x 0 ∧ x 0 < xLeft (x 1)}
  have hW_meas : MeasurableSet W := by
    have hcL : Continuous (fun x : Fin 2 → ℝ => xLeft (x 1)) :=
      ((continuous_const.add (continuous_const.mul (continuous_id.sub continuous_const))).max
        (continuous_const.add (continuous_const.mul (continuous_const.sub continuous_id)))).comp (continuous_apply 1)
    exact ((isOpen_lt continuous_const (continuous_apply 1)).inter
      ((isOpen_lt (continuous_apply 1) continuous_const).inter
      ((isOpen_lt continuous_const (continuous_apply 0)).inter
      (isOpen_lt (continuous_apply 0) hcL)))).measurableSet
  have hW_ball : W ⊆ openBall2 (vec2 (1 / 2) y3) (101 / 100) := fun x hx => by
    have hlin := hxLeft_lin (x 1) (by linarith only [hx.1, hρ_val])
    have hx0_bd : x 0 - 1 / 2 < 1 / 100 := by
      nlinarith only [htan_le1, hx.1, hx.2.1, hx.2.2.2, hlin, hg1, hρ_val]
    have hx0_nn : 0 < x 0 - 1 / 2 := by linarith only [hx.2.2.1]
    have hy_bd : |x 1 - y3| ≤ 1 := by
      rw [abs_le]; rcases abs_le.mp hy3 with ⟨a, b⟩
      exact ⟨by linarith only [hx.1, hya_lo, b, hρ_val], by linarith only [hx.2.1, hya_hi, a, hρ_val]⟩
    unfold openBall2 normSq2; simp only [Set.mem_ofPred_eq, Pi.sub_apply, vec2_zero, vec2_one]
    have hy_sq : (x 1 - y3) ^ 2 ≤ 1 := by rw [← sq_abs]; nlinarith only [hy_bd, abs_nonneg (x 1 - y3)]
    nlinarith only [hx0_bd, hx0_nn, hy_sq]
  have hW_std : Disjoint W stdOpenSquare := by
    rw [Set.disjoint_left]; intro x hxW hxS
    have h0 := (hxS 0 (Set.mem_univ 0)).2; linarith only [hxW.2.2.1, h0]
  have hW_S' : Disjoint W S'.openRegion := by
    rw [Set.disjoint_left]; intro x hxW hxS'
    have h := (hS'_iff (x 0) (x 1)).mp (by rwa [vec2_eta])
    linarith only [hxW.2.2.2, h.1]
  have hW_Q : ∀ Q : UnitSquare, Disjoint Q.openRegion stdOpenSquare → Disjoint Q.openRegion S'.openRegion →
      Disjoint W Q.openRegion := by
    intro Q hQS hQS'
    rw [Set.disjoint_left]; intro x0 hxW hxQ
    let y1 : ℝ := ya + 5 / 1000 * ρ
    let y2 : ℝ := ya + 795 / 1000 * ρ
    have hslice_in : ∀ yi : ℝ, ya < yi → yi < ya + 8 / 10 * ρ → Q.yMin < yi → yi < Q.yMax →
        min (2 * min (yi - Q.yMin) (Q.yMax - yi)) 1 ≤ xLeft yi - 1 / 2 := by
      intro yi hyi1 hyi2 hq1 hq2
      rcases (Q.horizSlice_bounds).2 yi hq1 hq2 with ⟨a, b, hab, hiff, hwidth⟩
      have ha_ge : (1 / 2 : ℝ) ≤ a := by
        by_contra hlt; push Not at hlt
        let u1 : ℝ := (a + min (1 / 2) b) / 2
        have hm : a < min (1 / 2) b := lt_min hlt hab
        have hu1_lt : u1 < 1 / 2 := by dsimp only [u1]; linarith only [min_le_left (1 / 2 : ℝ) b, hm]
        have hu1_Q : vec2 u1 yi ∈ Q.openRegion := (hiff u1).mpr
          ⟨by dsimp only [u1]; linarith only [hm],
           by dsimp only [u1]; linarith only [min_le_right (1 / 2 : ℝ) b, hm]⟩
        have hya_hi' : ya + 8 / 10 * (1 / 500) ≤ 1 / 2 := by rwa [hρ_val] at hya_hi
        have hyi2' : yi < ya + 8 / 10 * (1 / 500) := by rwa [hρ_val] at hyi2
        have hxW1' : ya + 6 / 100 * (1 / 500) < x0 1 := by have := hxW.1; rwa [hρ_val] at this
        have hxW2' : x0 1 < ya + 34 / 100 * (1 / 500) := by have := hxW.2.1; rwa [hρ_val] at this
        exact convex_cross_right_edge Q hu1_Q hxQ hu1_lt hxW.2.2.1.le
          ⟨by rw [vec2_one]; linarith only [hyi1, hya_lo], by rw [vec2_one]; linarith only [hyi2', hya_hi']⟩
          ⟨by linarith only [hxW1', hya_lo], by linarith only [hxW2', hya_hi']⟩ hQS
      have hb_le : b ≤ xLeft yi := by
        by_contra hgt; push Not at hgt
        let u1 : ℝ := (max a (xLeft yi) + b) / 2
        have hm : max a (xLeft yi) < b := max_lt hab hgt
        have hu1_gt : xLeft yi < u1 := by dsimp only [u1]; linarith only [le_max_right a (xLeft yi), hm]
        have hu1_Q : vec2 u1 yi ∈ Q.openRegion := (hiff u1).mpr
          ⟨by dsimp only [u1]; linarith only [le_max_left a (xLeft yi), hm],
           by dsimp only [u1]; linarith only [hm]⟩
        let f0 : ℝ := x0 0 - xLeft (x0 1)
        let f1 : ℝ := u1 - xLeft yi
        have hf0 : f0 < 0 := sub_neg.mpr hxW.2.2.2
        have hf1 : 0 < f1 := sub_pos.mpr hu1_gt
        let tstar : ℝ := -f0 / (f1 - f0)
        have hts0 : 0 < tstar := div_pos (by linarith only [hf0]) (by linarith only [hf0, hf1])
        have hts1 : tstar < 1 := (div_lt_one (by linarith only [hf0, hf1])).mpr (by linarith only [hf1])
        let ystar : ℝ := (1 - tstar) * x0 1 + tstar * yi
        have hystar_lo : ya < ystar := by dsimp only [ystar, ρ] at hxW hyi1 ⊢; nlinarith only [hxW.1, hyi1, hts0, hts1]
        have hystar_hi : ystar < ya + 8 / 10 * ρ := by dsimp only [ystar, ρ] at hxW hyi2 ⊢; nlinarith only [hxW.2.1, hyi2, hts0, hts1]
        have hgap_pos : 0 < xRight ystar - xLeft ystar :=
          sub_pos.mpr (hS'_nonempty_slice ystar (by linarith only [hystar_lo, hyL_ya, hs_pos]) (by linarith only [hystar_hi, hya_c]))
        have hcontR : Continuous (fun t : ℝ => xRight ((1 - t) * x0 1 + t * yi) - ((1 - t) * x0 0 + t * u1)) := by
          have hyc : Continuous (fun t : ℝ => (1 - t) * x0 1 + t * yi) :=
            ((continuous_const.sub continuous_id).mul continuous_const).add (continuous_id.mul continuous_const)
          have hxc : Continuous (fun t : ℝ => (1 - t) * x0 0 + t * u1) :=
            ((continuous_const.sub continuous_id).mul continuous_const).add (continuous_id.mul continuous_const)
          have hRc : Continuous xRight :=
            continuous_const.add (((continuous_const.add (continuous_const.mul (continuous_id.sub continuous_const))).div_const c).min
              ((continuous_const.sub (continuous_const.mul (continuous_id.sub continuous_const))).div_const s))
          exact (hRc.comp hyc).sub hxc
        have hlin_t : ∀ t : ℝ, 0 ≤ t → t ≤ 1 →
            ((1 - t) * x0 0 + t * u1) - xLeft ((1 - t) * x0 1 + t * yi) = (1 - t) * f0 + t * f1 := fun t ht0 ht1 => by
          have hy_ge : ya ≤ (1 - t) * x0 1 + t * yi := by nlinarith only [hxW.1, hyi1, ht0, ht1, hρ_val]
          dsimp only [f0, f1]
          rw [hxLeft_lin _ hy_ge, hxLeft_lin (x0 1) (by linarith only [hxW.1, hρ_val]), hxLeft_lin yi hyi1.le]
          ring
        have hval_ts : 0 < xRight ystar - ((1 - tstar) * x0 0 + tstar * u1) := by
          have hzero : ((1 - tstar) * x0 0 + tstar * u1) - xLeft ystar = 0 := by
            rw [hlin_t tstar hts0.le hts1.le]; dsimp only [tstar]; field_simp [(by linarith only [hf0, hf1] : f1 - f0 ≠ 0)]; ring
          linarith only [hgap_pos, hzero]
        rcases Metric.isOpen_iff.mp (isOpen_lt continuous_const hcontR) tstar hval_ts with ⟨ε, hε, hball⟩
        let t' : ℝ := tstar + min (ε / 2) ((1 - tstar) / 2)
        have ht'_gt : tstar < t' := by dsimp only [t']; linarith only [lt_min (half_pos hε) (half_pos (sub_pos.mpr hts1))]
        have ht'_lt1 : t' < 1 := by dsimp only [t']; linarith only [min_le_right (ε / 2) ((1 - tstar) / 2), hts1]
        have ht'_dist : dist t' tstar < ε := by
          rw [Real.dist_eq, abs_of_pos (by linarith only [ht'_gt])]
          dsimp only [t']; linarith only [min_le_left (ε / 2) ((1 - tstar) / 2), hε]
        have hz_R : ((1 - t') * x0 0 + t' * u1) < xRight ((1 - t') * x0 1 + t' * yi) := by
          have := hball ht'_dist; dsimp only [Set.mem_ofPred_eq] at this; linarith only [this]
        have hz_L : xLeft ((1 - t') * x0 1 + t' * yi) < ((1 - t') * x0 0 + t' * u1) := by
          have h := hlin_t t' (by linarith only [hts0, ht'_gt]) ht'_lt1.le
          have h0 : (1 - tstar) * f0 + tstar * f1 = 0 := by
            dsimp only [tstar]; field_simp [(by linarith only [hf0, hf1] : f1 - f0 ≠ 0)]; ring
          nlinarith only [h, h0, hf0, hf1, ht'_gt]
        let z : Fin 2 → ℝ := (1 - t') • x0 + t' • vec2 u1 yi
        have hz_Q : z ∈ Q.openRegion := Q.openRegion_convex hxQ hu1_Q (by linarith only [hts0, ht'_gt]) ht'_lt1.le
        have hz_S' : z ∈ S'.openRegion := by
          have hzeq : z = vec2 ((1 - t') * x0 0 + t' * u1) ((1 - t') * x0 1 + t' * yi) := by
            ext i; fin_cases i <;> simp [z, vec2]
          rw [hzeq, hS'_iff]; exact ⟨hz_L, hz_R⟩
        exact Set.disjoint_left.mp hQS' hz_Q hz_S'
      linarith only [hwidth, ha_ge, hb_le]
    have hq_range := (Q.horizSlice_bounds).1 x0 hxQ
    have hspan := Q.ySpan_ge_one
    have hcap1 : xLeft y1 - 1 / 2 < 105 / 1000 * ρ := by
      rw [hxLeft_lin y1 (by dsimp only [y1, ρ]; norm_num)]
      dsimp only [y1, ρ] at hg1 ⊢; nlinarith only [htan_le1, hg1]
    have hcap2 : xLeft y2 - 1 / 2 < 895 / 1000 * ρ := by
      rw [hxLeft_lin y2 (by dsimp only [y2, ρ]; norm_num)]
      dsimp only [y2, ρ] at hg1 ⊢; nlinarith only [htan_le1, hg1]
    have hy0_1 : y1 < x0 1 := by dsimp only [y1, ρ] at hxW ⊢; linarith only [hxW.1]
    have hy0_2 : x0 1 < y2 := by dsimp only [y2, ρ] at hxW ⊢; linarith only [hxW.2.1]
    by_cases h1 : Q.yMin < y1
    · by_cases h2 : y2 < Q.yMax
      · have hs1 := hslice_in y1 (by dsimp only [y1, ρ]; norm_num) (by dsimp only [y1, ρ]; norm_num) h1 (by linarith only [hy0_1, hq_range.2])
        have hs2 := hslice_in y2 (by dsimp only [y2, ρ]; norm_num) (by dsimp only [y2, ρ]; norm_num) (by linarith only [hq_range.1, hy0_2]) h2
        have hlt1 : 2 * min (y1 - Q.yMin) (Q.yMax - y1) < 105 / 1000 * ρ := by
          have h105 : 105 / 1000 * ρ < 1 := by dsimp only [ρ]; norm_num
          rcases min_cases (2 * min (y1 - Q.yMin) (Q.yMax - y1)) 1 with ⟨he, _⟩ | ⟨he, _⟩ <;> linarith only [hs1, hcap1, h105, he]
        have hy1_min : y1 - Q.yMin < 53 / 1000 * ρ := by
          rcases min_cases (y1 - Q.yMin) (Q.yMax - y1) with ⟨he, _⟩ | ⟨he, _⟩
          · dsimp only [ρ] at hlt1 ⊢; linarith only [hlt1, he]
          · dsimp only [y1, y2, ρ] at hlt1 h2 he ⊢; linarith only [hlt1, h2, he]
        have hmin2_ge : 79 / 100 * ρ ≤ min (y2 - Q.yMin) (Q.yMax - y2) := by
          rw [le_min_iff]; dsimp only [y1, y2] at hy1_min h1 ⊢
          exact ⟨by linarith only [h1, hρ_val], by linarith only [hy1_min, hspan, hρ_val]⟩
        have hlt2 : 158 / 100 * ρ ≤ min (2 * min (y2 - Q.yMin) (Q.yMax - y2)) 1 := by
          rw [le_min_iff]; dsimp only [ρ] at hmin2_ge ⊢
          exact ⟨by linarith only [hmin2_ge], by norm_num⟩
        dsimp only [ρ] at hs2 hcap2 hlt2; linarith only [hs2, hcap2, hlt2]
      · push Not at h2
        have hs1 := hslice_in y1 (by dsimp only [y1, ρ]; norm_num) (by dsimp only [y1, ρ]; norm_num) h1 (by linarith only [hy0_1, hq_range.2])
        have hlt1 : 2 * min (y1 - Q.yMin) (Q.yMax - y1) < 105 / 1000 * ρ := by
          have h105 : 105 / 1000 * ρ < 1 := by dsimp only [ρ]; norm_num
          rcases min_cases (2 * min (y1 - Q.yMin) (Q.yMax - y1)) 1 with ⟨he, _⟩ | ⟨he, _⟩ <;> linarith only [hs1, hcap1, h105, he]
        have hqmax_lt : Q.yMax - y1 < 53 / 1000 * ρ := by
          rcases min_cases (y1 - Q.yMin) (Q.yMax - y1) with ⟨he, _⟩ | ⟨he, _⟩
          · dsimp only [y1, y2, ρ] at hlt1 h2 hspan he ⊢; linarith only [hlt1, h2, hspan, he]
          · dsimp only [ρ] at hlt1 he ⊢; linarith only [hlt1, he]
        dsimp only [y1, ρ] at hxW hqmax_lt hq_range; linarith only [hxW.1, hqmax_lt, hq_range.2]
    · push Not at h1
      have h2 : y2 < Q.yMax := by dsimp only [y1, y2, ρ] at h1 hspan ⊢; linarith only [h1, hspan]
      have hs2 := hslice_in y2 (by dsimp only [y2, ρ]; norm_num) (by dsimp only [y2, ρ]; norm_num) (by linarith only [hq_range.1, hy0_2]) h2
      have hlt2 : 2 * min (y2 - Q.yMin) (Q.yMax - y2) < 895 / 1000 * ρ := by
        have h895 : 895 / 1000 * ρ < 1 := by dsimp only [ρ]; norm_num
        rcases min_cases (2 * min (y2 - Q.yMin) (Q.yMax - y2)) 1 with ⟨he, _⟩ | ⟨he, _⟩ <;> linarith only [hs2, hcap2, h895, he]
      have hqmin_gt : y2 - Q.yMin < 448 / 1000 * ρ := by
        rcases min_cases (y2 - Q.yMin) (Q.yMax - y2) with ⟨he, _⟩ | ⟨he, _⟩
        · dsimp only [ρ] at hlt2 he ⊢; linarith only [hlt2, he]
        · dsimp only [y1, y2, ρ] at h1 hlt2 hspan he ⊢; linarith only [h1, hlt2, hspan, he]
      dsimp only [y2, ρ] at hxW hqmin_gt hq_range; linarith only [hxW.2.1, hqmin_gt, hq_range.1]
  have hW_vol : ENNReal.ofReal ((56 / 250000000 : ℝ) * θ) ≤ volume W := by
    let Wp : Set (ℝ × ℝ) := fin2EquivProd '' W
    have hpre : fin2EquivProd ⁻¹' Wp = W := fin2EquivProd.injective.preimage_image W
    have hWp_meas : MeasurableSet Wp := fin2EquivProd.measurableEmbedding.measurableSet_image.mpr hW_meas
    rw [← hpre, fin2EquivProd_measurePreserving.measure_preimage hWp_meas.nullMeasurableSet,
      Measure.volume_eq_prod, Measure.prod_apply_symm hWp_meas]
    let Iy : Set ℝ := Set.Ioo (ya + 6 / 100 * ρ) (ya + 34 / 100 * ρ)
    have hsub_y : ∫⁻ y in Iy, volume ((fun u : ℝ => (u, y)) ⁻¹' Wp) ≤ ∫⁻ y : ℝ, volume ((fun u : ℝ => (u, y)) ⁻¹' Wp) :=
      setLIntegral_le_lintegral Iy _
    have hslice_vol : ∀ y ∈ Iy, ENNReal.ofReal ((s / c) * (y - ya)) ≤ volume ((fun u : ℝ => (u, y)) ⁻¹' Wp) := by
      intro y hy
      have hlin := hxLeft_lin y (by dsimp only [Iy] at hy; linarith only [hy.1, hρ_val])
      have hsub : Set.Ioo (1 / 2 : ℝ) (1 / 2 + (s / c) * (y - ya)) ⊆ (fun u : ℝ => (u, y)) ⁻¹' Wp := by
        intro u hu
        refine ⟨vec2 u y, ⟨hy.1, hy.2, hu.1, ?_⟩, ?_⟩
        · rw [vec2_zero, vec2_one, hlin]; linarith only [hu.2, hg0]
        · ext <;> simp [fin2EquivProd]
      calc ENNReal.ofReal ((s / c) * (y - ya))
          = volume (Set.Ioo (1 / 2 : ℝ) (1 / 2 + (s / c) * (y - ya))) := by rw [Real.volume_Ioo]; congr 1; ring
        _ ≤ volume ((fun u : ℝ => (u, y)) ⁻¹' Wp) := measure_mono hsub
    have hge1 : ∫⁻ y in Iy, ENNReal.ofReal ((s / c) * (y - ya)) ≤ ∫⁻ y in Iy, volume ((fun u : ℝ => (u, y)) ⁻¹' Wp) :=
      setLIntegral_mono' measurableSet_Ioo hslice_vol
    have hval : ∫⁻ y in Iy, ENNReal.ofReal ((s / c) * (y - ya)) =
        ENNReal.ofReal ((56 / 1000 : ℝ) * ρ ^ 2 * (s / c)) := by
      have hint : IntegrableOn (fun y : ℝ => (s / c) * (y - ya)) Iy volume :=
        ((continuous_const.mul (continuous_id.sub continuous_const)).continuousOn.integrableOn_compact isCompact_Icc).mono_set
          Set.Ioo_subset_Icc_self
      have hnn : 0 ≤ᵐ[volume.restrict Iy] fun y : ℝ => (s / c) * (y - ya) :=
        (ae_restrict_iff' measurableSet_Ioo).mpr (Eventually.of_forall fun y hy =>
          mul_nonneg (div_nonneg hs_pos.le hc_pos.le) (by have h1 : ya + 6 / 100 * ρ < y := hy.1; rw [hρ_val] at h1; linarith only [h1]))
      rw [← ofReal_integral_eq_lintegral_ofReal hint hnn,
        Measure.restrict_congr_set Ioo_ae_eq_Ioc, ← intervalIntegral.integral_of_le (by rw [hρ_val]; norm_num)]
      have hF : ∀ y ∈ Set.uIcc (ya + 6 / 100 * ρ) (ya + 34 / 100 * ρ),
          HasDerivAt (fun t : ℝ => (s / c) * ((t - ya) ^ 2 / 2)) ((s / c) * (y - ya)) y := fun y _ => by
        have h := (((hasDerivAt_pow 2 (y - ya)).comp y ((hasDerivAt_id y).sub_const ya)).div_const 2).const_mul (s / c)
        exact h.congr_deriv (by ring)
      rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hF
        ((continuous_const.mul (continuous_id.sub continuous_const)).intervalIntegrable _ _)]
      congr 1; ring
    have hnum : (56 / 250000000 : ℝ) * θ ≤ (56 / 1000 : ℝ) * ρ ^ 2 * (s / c) := by
      dsimp only [ρ]; nlinarith only [htan_ge_θ]
    exact (ENNReal.ofReal_le_ofReal hnum).trans (hval ▸ hge1.trans hsub_y)
  exact ⟨W, hW_meas, hW_ball, hW_std, hW_S', hW_Q, hW_vol⟩

/-- General edge-wedge void lemma for any two disjoint unit squares `S, S'`. -/
theorem edge_wedge_void (S S' : UnitSquare) (hDisj : Disjoint S.openRegion S'.openRegion)
    {p q' : Fin 2 → ℝ} (hp_cl : p ∈ S.closedRegion) (hp_not : p ∉ S.openRegion)
    (hp_vert : ∀ s0 s1 : ℝ, |s0| = 1 / 2 → |s1| = 1 / 2 →
      (1 / 500 : ℝ) ^ 2 ≤ normSq2 (p - rigidEquiv S.center S.angle (vec2 s0 s1)))
    (hq' : q' ∈ S'.openRegion) (hdist : normSq2 (q' - p) < (1 / 5000 : ℝ) ^ 2) :
    ∃ W : Set (Fin 2 → ℝ), MeasurableSet W ∧
      W ⊆ openBall2 p (101 / 100) ∧
      Disjoint W S.openRegion ∧ Disjoint W S'.openRegion ∧
      (∀ Q : UnitSquare, Disjoint Q.openRegion S.openRegion → Disjoint Q.openRegion S'.openRegion →
        Disjoint W Q.openRegion) ∧
      ENNReal.ofReal ((56 / 250000000 : ℝ) * angleDistC4 S.angle S'.angle) ≤ volume W := by
  let tp := (rigidEquiv S.center S.angle).symm p
  have htp_cl : tp ∈ stdClosedSquare := by
    rw [← S.preimage_closedRegion]; change rigidEquiv S.center S.angle tp ∈ S.closedRegion
    rwa [(rigidEquiv S.center S.angle).apply_symm_apply]
  have htp_not : tp ∉ stdOpenSquare := by
    intro h; apply hp_not
    have hmem : rigidEquiv S.center S.angle tp ∈ S.openRegion := by
      have hpre := S.preimage_openRegion; rw [← hpre] at h; exact h
    rwa [(rigidEquiv S.center S.angle).apply_symm_apply] at hmem
  have hside : tp 0 = 1 / 2 ∨ tp 0 = -(1 / 2) ∨ tp 1 = 1 / 2 ∨ tp 1 = -(1 / 2) := by
    have h0 := htp_cl 0 (Set.mem_univ 0); have h1 := htp_cl 1 (Set.mem_univ 1)
    simp only [Set.mem_Icc] at h0 h1
    by_contra hnone; push Not at hnone
    apply htp_not; intro i _; fin_cases i
    · exact ⟨lt_of_le_of_ne h0.1 (Ne.symm hnone.2.1), lt_of_le_of_ne h0.2 hnone.1⟩
    · exact ⟨lt_of_le_of_ne h1.1 (Ne.symm hnone.2.2.2), lt_of_le_of_ne h1.2 hnone.2.2.1⟩
  have hrot_ex : ∃ m : ℤ, ∃ y3 : ℝ, |y3| ≤ 1 / 2 - 1 / 500 ∧
      (rigidEquiv S.center (S.angle + (m : ℝ) * (Real.pi / 2))).symm p = vec2 (1 / 2) y3 := by
    have hvert_tp : ∀ s0 s1 : ℝ, |s0| = 1 / 2 → |s1| = 1 / 2 →
        (1 / 500 : ℝ) ^ 2 ≤ normSq2 (tp - vec2 s0 s1) := fun s0 s1 hs0 hs1 => by
      have h := hp_vert s0 s1 hs0 hs1
      have heq : p = rigidEquiv S.center S.angle tp := ((rigidEquiv S.center S.angle).apply_symm_apply p).symm
      rw [heq, rigidEquiv_preserves_normSq] at h; exact h
    have h0 := htp_cl 0 (Set.mem_univ 0); have h1 := htp_cl 1 (Set.mem_univ 1)
    simp only [Set.mem_Icc] at h0 h1
    have htp0_def : tp 0 = Real.cos S.angle * (p 0 - S.center 0) + Real.sin S.angle * (p 1 - S.center 1) := by
      simp [tp]
    have htp1_def : tp 1 = -Real.sin S.angle * (p 0 - S.center 0) + Real.cos S.angle * (p 1 - S.center 1) := by
      simp [tp]
    rcases hside with h | h | h | h
    · refine ⟨0, tp 1, ?_, by ext i; fin_cases i <;> simp [tp, h]⟩
      have hv1 := hvert_tp (1 / 2) (1 / 2) (by norm_num) (by norm_num)
      have hv2 := hvert_tp (1 / 2) (-(1 / 2)) (by norm_num) (by norm_num)
      unfold normSq2 at hv1 hv2; simp only [Pi.sub_apply, vec2_zero, vec2_one, h, sub_self] at hv1 hv2
      rw [abs_le]; constructor <;> nlinarith only [hv1, hv2, h1.1, h1.2]
    · refine ⟨2, -tp 1, ?_, ?_⟩
      · have hv1 := hvert_tp (-(1 / 2)) (1 / 2) (by norm_num) (by norm_num)
        have hv2 := hvert_tp (-(1 / 2)) (-(1 / 2)) (by norm_num) (by norm_num)
        unfold normSq2 at hv1 hv2; simp only [Pi.sub_apply, vec2_zero, vec2_one, h, sub_self] at hv1 hv2
        rw [abs_le]; constructor <;> nlinarith only [hv1, hv2, h1.1, h1.2]
      · ext i; fin_cases i <;> simp only [rigidEquiv_symm_apply, Int.cast_ofNat]
        · change Real.cos (S.angle + 2 * (Real.pi / 2)) * (p 0 - S.center 0) +
              Real.sin (S.angle + 2 * (Real.pi / 2)) * (p 1 - S.center 1) = 1 / 2
          rw [show S.angle + 2 * (Real.pi / 2) = S.angle + Real.pi by ring, Real.cos_add_pi, Real.sin_add_pi]
          linarith only [h, htp0_def]
        · change -Real.sin (S.angle + 2 * (Real.pi / 2)) * (p 0 - S.center 0) +
              Real.cos (S.angle + 2 * (Real.pi / 2)) * (p 1 - S.center 1) = -tp 1
          rw [show S.angle + 2 * (Real.pi / 2) = S.angle + Real.pi by ring, Real.cos_add_pi, Real.sin_add_pi]
          linarith only [htp1_def]
    · refine ⟨1, -tp 0, ?_, ?_⟩
      · have hv1 := hvert_tp (1 / 2) (1 / 2) (by norm_num) (by norm_num)
        have hv2 := hvert_tp (-(1 / 2)) (1 / 2) (by norm_num) (by norm_num)
        unfold normSq2 at hv1 hv2; simp only [Pi.sub_apply, vec2_zero, vec2_one, h, sub_self] at hv1 hv2
        rw [abs_le]; constructor <;> nlinarith only [hv1, hv2, h0.1, h0.2]
      · ext i; fin_cases i <;> simp only [rigidEquiv_symm_apply, Int.cast_one, one_mul]
        · change Real.cos (S.angle + Real.pi / 2) * (p 0 - S.center 0) +
              Real.sin (S.angle + Real.pi / 2) * (p 1 - S.center 1) = 1 / 2
          rw [Real.cos_add_pi_div_two, Real.sin_add_pi_div_two]; linarith only [h, htp1_def]
        · change -Real.sin (S.angle + Real.pi / 2) * (p 0 - S.center 0) +
              Real.cos (S.angle + Real.pi / 2) * (p 1 - S.center 1) = -tp 0
          rw [Real.cos_add_pi_div_two, Real.sin_add_pi_div_two]; linarith only [htp0_def]
    · refine ⟨-1, tp 0, ?_, ?_⟩
      · have hv1 := hvert_tp (1 / 2) (-(1 / 2)) (by norm_num) (by norm_num)
        have hv2 := hvert_tp (-(1 / 2)) (-(1 / 2)) (by norm_num) (by norm_num)
        unfold normSq2 at hv1 hv2; simp only [Pi.sub_apply, vec2_zero, vec2_one, h, sub_self] at hv1 hv2
        rw [abs_le]; constructor <;> nlinarith only [hv1, hv2, h0.1, h0.2]
      · ext i; fin_cases i <;> simp only [rigidEquiv_symm_apply, Int.cast_neg, Int.cast_one, neg_one_mul]
        · change Real.cos (S.angle + -(Real.pi / 2)) * (p 0 - S.center 0) +
              Real.sin (S.angle + -(Real.pi / 2)) * (p 1 - S.center 1) = 1 / 2
          rw [← sub_eq_add_neg, Real.cos_sub_pi_div_two, Real.sin_sub_pi_div_two]; linarith only [h, htp1_def]
        · change -Real.sin (S.angle + -(Real.pi / 2)) * (p 0 - S.center 0) +
              Real.cos (S.angle + -(Real.pi / 2)) * (p 1 - S.center 1) = tp 0
          rw [← sub_eq_add_neg, Real.cos_sub_pi_div_two, Real.sin_sub_pi_div_two]; linarith only [htp0_def]
  rcases hrot_ex with ⟨m, y3, hy3, hp_eq⟩
  let φ : ℝ := S.angle + (m : ℝ) * (Real.pi / 2)
  let e := rigidEquiv S.center φ
  have he_mp := rigidEquiv_measurePreserving S.center φ
  have hS_pre : e ⁻¹' S.openRegion = stdOpenSquare := by
    ext x; rw [Set.mem_preimage, ← (S.mem_pullbackRigid_iff S.center φ x).1]
    have hc0 : (S.pullbackRigid S.center φ).center = 0 := by
      unfold UnitSquare.pullbackRigid; ext i; fin_cases i <;> simp [rigidEquiv_symm_apply]
    have hst : sinTilt (S.pullbackRigid S.center φ).angle = 0 := by
      change sinTilt (S.angle - φ) = 0
      rw [show S.angle - φ = 0 + ((-m : ℤ) : ℝ) * (Real.pi / 2) by dsimp only [φ]; push_cast; ring,
        sinTilt_add_int_mul_pi_div_two]
      unfold sinTilt; simp
    have hct : cosTilt (S.pullbackRigid S.center φ).angle = 1 := by
      have hsq := cosTilt_sq_add_sinTilt_sq (S.pullbackRigid S.center φ).angle
      rw [hst] at hsq
      have hc0' : 0 < cosTilt (S.pullbackRigid S.center φ).angle :=
        lt_of_lt_of_le (div_pos one_pos (Real.sqrt_pos.mpr (by norm_num))) (sinTilt_bounds _).2.2.1
      nlinarith only [hsq, hc0']
    have hss : signedSin (S.pullbackRigid S.center φ).angle = 0 :=
      abs_eq_zero.mp ((abs_signedSin_eq _).trans hst)
    rw [(S.pullbackRigid S.center φ).mem_regions_iff_canonLocal x |>.1]
    unfold UnitSquare.canonLocal stdOpenSquare
    rw [hc0, hct, hss]; simp only [Pi.zero_apply, sub_zero, one_mul, zero_mul, neg_zero, add_zero, zero_add,
      vec2_zero, vec2_one, Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Ioo, abs_lt]
    exact ⟨fun ⟨a, b⟩ i => by fin_cases i; exact a; exact b, fun h => ⟨h 0, h 1⟩⟩
  let S1 := S'.pullbackRigid S.center φ
  have hS1_angle : unsignedTilt S1.angle = angleDistC4 S.angle S'.angle := by
    change unsignedTilt (S'.angle - (S.angle + (m : ℝ) * (Real.pi / 2))) = unsignedTilt (S.angle - S'.angle)
    rw [show S'.angle - (S.angle + (m : ℝ) * (Real.pi / 2)) = (S'.angle - S.angle) + ((-m : ℤ) : ℝ) * (Real.pi / 2) by push_cast; ring,
      unsignedTilt_add_int_mul_pi_div_two, ← neg_sub S.angle S'.angle, unsignedTilt_neg]
  have hfinish : ∀ (useRefl : Bool),
      let Φ : (Fin 2 → ℝ) ≃ᵐ (Fin 2 → ℝ) := if useRefl then reflYEquiv.trans e else e
      let S2 : UnitSquare := if useRefl then S1.reflectY else S1
      (∀ x : Fin 2 → ℝ, x ∈ S2.openRegion ↔
        |cosTilt S2.angle * (x 0 - S2.center 0) - sinTilt S2.angle * (x 1 - S2.center 1)| < 1 / 2 ∧
        |sinTilt S2.angle * (x 0 - S2.center 0) + cosTilt S2.angle * (x 1 - S2.center 1)| < 1 / 2) →
      ∃ W : Set (Fin 2 → ℝ), MeasurableSet W ∧
        W ⊆ openBall2 p (101 / 100) ∧
        Disjoint W S.openRegion ∧ Disjoint W S'.openRegion ∧
        (∀ Q : UnitSquare, Disjoint Q.openRegion S.openRegion → Disjoint Q.openRegion S'.openRegion →
          Disjoint W Q.openRegion) ∧
        ENNReal.ofReal ((56 / 250000000 : ℝ) * angleDistC4 S.angle S'.angle) ≤ volume W := by
    intro useRefl Φ S2 hNeg
    let y3' : ℝ := if useRefl then -y3 else y3
    have hy3' : |y3'| ≤ 1 / 2 - 1 / 500 := by
      dsimp only [y3']; cases useRefl
      · simp only [Bool.false_eq_true, ↓reduceIte]; exact hy3
      · simp only [↓reduceIte]; rwa [abs_neg]
    have hΦ_mp : MeasurePreserving Φ volume volume := by
      dsimp only [Φ]; cases useRefl
      · exact he_mp
      · exact he_mp.comp reflYEquiv_measurePreserving
    have hΦ_dist : ∀ u v, normSq2 (Φ u - Φ v) = normSq2 (u - v) := fun u v => by
      dsimp only [Φ]; cases useRefl
      · exact rigidEquiv_preserves_normSq S.center φ u v
      · exact (rigidEquiv_preserves_normSq S.center φ _ _).trans (reflYEquiv_preserves_normSq u v)
    have hΦ_std : ∀ x, Φ x ∈ S.openRegion ↔ x ∈ stdOpenSquare := fun x => by
      dsimp only [Φ]; cases useRefl
      · change x ∈ e ⁻¹' S.openRegion ↔ x ∈ stdOpenSquare; rw [hS_pre]
      · change reflYEquiv x ∈ e ⁻¹' S.openRegion ↔ x ∈ stdOpenSquare
        rw [hS_pre]
        simp only [stdOpenSquare, Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Ioo, reflYEquiv,
          MeasurableEquiv.coe_mk, Equiv.coe_fn_mk]
        constructor
        · intro h i; fin_cases i
          · exact h 0
          · change -(1 / 2 : ℝ) < x 1 ∧ x 1 < 1 / 2
            have h1 : -(1 / 2 : ℝ) < -x 1 ∧ -x 1 < 1 / 2 := h 1
            exact ⟨by linarith only [h1.2], by linarith only [h1.1]⟩
        · intro h i; fin_cases i
          · exact h 0
          · have h1 := h 1
            change -(1 / 2 : ℝ) < -x 1 ∧ -x 1 < 1 / 2
            exact ⟨by linarith only [h1.2], by linarith only [h1.1]⟩
    have hΦ_S' : ∀ x, Φ x ∈ S'.openRegion ↔ x ∈ S2.openRegion := fun x => by
      dsimp only [Φ, S2]; cases useRefl
      · exact (S'.mem_pullbackRigid_iff S.center φ x).1.symm
      · change e (reflYEquiv x) ∈ S'.openRegion ↔ x ∈ S1.reflectY.openRegion
        rw [(S1.mem_reflectY_iff x).1, (S'.mem_pullbackRigid_iff S.center φ (reflYEquiv x)).1]
    have hΦ_p : Φ (vec2 (1 / 2) y3') = p := by
      dsimp only [Φ, y3']; cases useRefl
      · change e (vec2 (1 / 2) y3) = p; rw [← hp_eq, e.apply_symm_apply]
      · change e (reflYEquiv (vec2 (1 / 2) (-y3))) = p
        have hr : reflYEquiv (vec2 (1 / 2) (-y3)) = vec2 (1 / 2) y3 := by
          ext i; fin_cases i <;> simp [reflYEquiv, vec2]
        rw [hr, ← hp_eq, e.apply_symm_apply]
    have hS2_ang : unsignedTilt S2.angle = angleDistC4 S.angle S'.angle := by
      dsimp only [S2]; cases useRefl
      · exact hS1_angle
      · change unsignedTilt (-S1.angle) = _; rw [unsignedTilt_neg, hS1_angle]
    have hDisj2 : Disjoint stdOpenSquare S2.openRegion := by
      rw [Set.disjoint_left]; intro x hx0 hx2
      exact Set.disjoint_left.mp hDisj ((hΦ_std x).mpr hx0) ((hΦ_S' x).mpr hx2)
    let q2 := Φ.symm q'
    have hq2 : q2 ∈ S2.openRegion := (hΦ_S' q2).mp (by simpa [q2] using hq')
    have hdist2 : normSq2 (q2 - vec2 (1 / 2) y3') < (1 / 5000 : ℝ) ^ 2 := by
      rw [← hΦ_dist q2 (vec2 (1 / 2) y3'), hΦ_p]; simpa [q2] using hdist
    rcases edge_wedge_void_std S2 hy3' hDisj2 hq2 hdist2 hNeg with ⟨W0, hW0_m, hW0_b, hW0_S, hW0_S', hW0_Q, hW0_v⟩
    refine ⟨Φ '' W0, Φ.measurableEmbedding.measurableSet_image.mpr hW0_m, ?_, ?_, ?_, ?_, ?_⟩
    · rintro _ ⟨x, hx, rfl⟩
      change normSq2 (Φ x - p) < (101 / 100 : ℝ) ^ 2
      rw [← hΦ_p, hΦ_dist]; exact hW0_b hx
    · rw [Set.disjoint_left]; rintro _ ⟨x, hx, rfl⟩ hS
      exact Set.disjoint_left.mp hW0_S hx ((hΦ_std x).mp hS)
    · rw [Set.disjoint_left]; rintro _ ⟨x, hx, rfl⟩ hS'
      exact Set.disjoint_left.mp hW0_S' hx ((hΦ_S' x).mp hS')
    · intro Q hQS hQS'
      let Q2 : UnitSquare := if useRefl then (Q.pullbackRigid S.center φ).reflectY else Q.pullbackRigid S.center φ
      have hΦ_Q : ∀ x, Φ x ∈ Q.openRegion ↔ x ∈ Q2.openRegion := fun x => by
        dsimp only [Φ, Q2]; cases useRefl
        · exact (Q.mem_pullbackRigid_iff S.center φ x).1.symm
        · change e (reflYEquiv x) ∈ Q.openRegion ↔ x ∈ (Q.pullbackRigid S.center φ).reflectY.openRegion
          rw [((Q.pullbackRigid S.center φ).mem_reflectY_iff x).1, (Q.mem_pullbackRigid_iff S.center φ (reflYEquiv x)).1]
      have hQ2S : Disjoint Q2.openRegion stdOpenSquare := by
        rw [Set.disjoint_left]; intro x hxQ hxS
        exact Set.disjoint_left.mp hQS ((hΦ_Q x).mpr hxQ) ((hΦ_std x).mpr hxS)
      have hQ2S' : Disjoint Q2.openRegion S2.openRegion := by
        rw [Set.disjoint_left]; intro x hxQ hxS'
        exact Set.disjoint_left.mp hQS' ((hΦ_Q x).mpr hxQ) ((hΦ_S' x).mpr hxS')
      rw [Set.disjoint_left]; rintro _ ⟨x, hx, rfl⟩ hQ
      exact Set.disjoint_left.mp (hW0_Q Q2 hQ2S hQ2S') hx ((hΦ_Q x).mp hQ)
    · have hvol : volume (Φ '' W0) = volume W0 := by
        have hpre : Φ ⁻¹' (Φ '' W0) = W0 := Φ.injective.preimage_image W0
        conv_rhs => rw [← hpre]
        exact (hΦ_mp.measure_preimage (Φ.measurableEmbedding.measurableSet_image.mpr hW0_m).nullMeasurableSet).symm
      rw [hvol, ← hS2_ang]; exact hW0_v
  by_cases hneg : signedSin S1.angle ≤ 0
  · refine hfinish false fun x => ?_
    have hss : signedSin S1.angle = -sinTilt S1.angle := by
      have habs := abs_signedSin_eq S1.angle; rw [abs_of_nonpos hneg] at habs; linarith only [habs]
    simp only [Bool.false_eq_true, ↓reduceIte]
    rw [(S1.mem_regions_iff_canonLocal x).1]
    unfold UnitSquare.canonLocal; simp only [vec2_zero, vec2_one, hss]
    have h1 : cosTilt S1.angle * (x 0 - S1.center 0) + -sinTilt S1.angle * (x 1 - S1.center 1) =
        cosTilt S1.angle * (x 0 - S1.center 0) - sinTilt S1.angle * (x 1 - S1.center 1) := by ring
    have h2 : -(-sinTilt S1.angle) * (x 0 - S1.center 0) + cosTilt S1.angle * (x 1 - S1.center 1) =
        sinTilt S1.angle * (x 0 - S1.center 0) + cosTilt S1.angle * (x 1 - S1.center 1) := by ring
    rw [h1, h2]
  · push Not at hneg
    refine hfinish true fun x => ?_
    have hss : signedSin S1.angle = sinTilt S1.angle := by
      have habs := abs_signedSin_eq S1.angle; rwa [abs_of_pos hneg] at habs
    have hcos_neg : cosTilt (-S1.angle) = cosTilt S1.angle := by
      unfold cosTilt; rw [Real.cos_neg, Real.sin_neg, abs_neg]
    have hsin_neg : sinTilt (-S1.angle) = sinTilt S1.angle := by
      unfold sinTilt; rw [Real.cos_neg, Real.sin_neg, abs_neg]
    simp only [↓reduceIte]
    rw [(S1.mem_reflectY_iff x).1, (S1.mem_regions_iff_canonLocal (reflYEquiv x)).1]
    unfold UnitSquare.canonLocal UnitSquare.reflectY reflYEquiv
    simp only [MeasurableEquiv.coe_mk, Equiv.coe_fn_mk, vec2_zero, vec2_one, hss, hcos_neg, hsin_neg]
    have h1 : cosTilt S1.angle * (x 0 - S1.center 0) + sinTilt S1.angle * (-x 1 - S1.center 1) =
        cosTilt S1.angle * (x 0 - S1.center 0) - sinTilt S1.angle * (x 1 - -S1.center 1) := by ring
    have h2 : -sinTilt S1.angle * (x 0 - S1.center 0) + cosTilt S1.angle * (-x 1 - S1.center 1) =
        -(sinTilt S1.angle * (x 0 - S1.center 0) + cosTilt S1.angle * (x 1 - -S1.center 1)) := by ring
    rw [h1, h2, abs_neg]

end SquarePacking
