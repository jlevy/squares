module

public import SquarePacking.Basic
public import Mathlib.Analysis.Calculus.Deriv.Pow
public import Mathlib.Analysis.SpecialFunctions.PolarCoord
public import Mathlib.Analysis.SpecialFunctions.Trigonometric.InverseDeriv
public import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
public import Mathlib.MeasureTheory.Integral.Prod
public import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus

/-!
# 2D Geometry, Mollifier, and Pinwheel Extension (`SquarePacking.Lower.Geometry`)

Geometric and analytic primitives over `SquarePacking.Basic`:
1. `C_4`-invariant tilt geometry (`cosTilt`, `sinTilt`, `unsignedTilt`, `signedSin`,
   `signedTilt`, canonical rotated coordinates `canonLocal`), measure-preserving rigid motions,
   unit-square area identities, inscribed disk, and corner quarter-square inclusion;
2. Explicit `C^5` radial polynomial mollifier `mol2D`, partial derivatives up to order 3 with
   rational `L^1`/`L^∞` bounds (`K1_mol2D`, `K2_mol2D`, `K3_mol2D`), convolution `conv2D`,
   and the quarter-disk lower bound (`quarter_disk_lemma`);
3. Axis-aligned four-quadrant pinwheel exterior extension (`exteriorCompletion`).
-/

@[expose] public section

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

/-! ## Section 1: Basic 2D Coordinates, `UnitSquare` Geometry, and Measure-Preserving Rigid Motions -/

/-- Construct a 2D vector `(x, y) : Fin 2 → ℝ`. -/
def vec2 (x y : ℝ) : Fin 2 → ℝ := fun i => if i = 0 then x else y

@[simp] theorem vec2_zero (x y : ℝ) : vec2 x y 0 = x := rfl
@[simp] theorem vec2_one (x y : ℝ) : vec2 x y 1 = y := rfl

theorem vec2_eta (v : Fin 2 → ℝ) : vec2 (v 0) (v 1) = v := by
  ext i; fin_cases i <;> rfl

/-- Standard basis vector `e_a` in `ℝ^2`. -/
def stdBasis2 (a : Fin 2) : Fin 2 → ℝ := fun i => if i = a then 1 else 0

@[simp] theorem stdBasis2_self (a : Fin 2) : stdBasis2 a a = 1 := by simp [stdBasis2]
@[simp] theorem stdBasis2_ne {a b : Fin 2} (h : b ≠ a) : stdBasis2 a b = 0 := by simp [stdBasis2, h]

/-- Euclidean inner product on `ℝ^2`. -/
def dot2 (u v : Fin 2 → ℝ) : ℝ := u 0 * v 0 + u 1 * v 1

/-- Squared Euclidean norm on `ℝ^2`. -/
def normSq2 (x : Fin 2 → ℝ) : ℝ := x 0 ^ 2 + x 1 ^ 2

/-- Closed box `[0, L]^2 ⊂ ℝ^2`. -/
def box0L (L : ℝ) : Set (Fin 2 → ℝ) :=
  {x | 0 ≤ x 0 ∧ x 0 ≤ L ∧ 0 ≤ x 1 ∧ x 1 ≤ L}

/-- Symmetric closed box `[-R, R]^2 ⊂ ℝ^2`. -/
def symBox (R : ℝ) : Set (Fin 2 → ℝ) :=
  {x | |x 0| ≤ R ∧ |x 1| ≤ R}

/-- Closed Euclidean ball `{x | ‖x - c‖^2 ≤ r^2}` in `ℝ^2`. -/
def closedBall2 (c : Fin 2 → ℝ) (r : ℝ) : Set (Fin 2 → ℝ) :=
  {x | normSq2 (x - c) ≤ r ^ 2}

/-- Open Euclidean ball `{x | ‖x - c‖^2 < r^2}` in `ℝ^2`. -/
def openBall2 (c : Fin 2 → ℝ) (r : ℝ) : Set (Fin 2 → ℝ) :=
  {x | normSq2 (x - c) < r ^ 2}

/-- Measure-preserving equivalence between `Fin 2 → ℝ` and `ℝ × ℝ`. -/
def fin2EquivProd : (Fin 2 → ℝ) ≃ᵐ ℝ × ℝ :=
  MeasurableEquiv.finTwoArrow

theorem fin2EquivProd_measurePreserving :
    MeasurePreserving fin2EquivProd volume volume :=
  volume_preserving_finTwoArrow ℝ

/-- Canonical `C_4`-invariant cosine `cos θ(α) = max(|cos α|, |sin α|) ∈ [1/√2, 1]`. -/
def cosTilt (α : ℝ) : ℝ := max |Real.cos α| |Real.sin α|

/-- Canonical `C_4`-invariant sine `sin θ(α) = min(|cos α|, |sin α|) ∈ [0, 1/√2]`. -/
def sinTilt (α : ℝ) : ℝ := min |Real.cos α| |Real.sin α|

/-- Canonical `C_4`-invariant unsigned tilt angle `θ(α) = arcsin(sinTilt α) ∈ [0, π/4]`. -/
def unsignedTilt (α : ℝ) : ℝ := Real.arcsin (sinTilt α)

/-- Canonical `C_4`-invariant signed sine `sin θ̃(α) ∈ (-1/√2, 1/√2]`. -/
def signedSin (α : ℝ) : ℝ :=
  let c := Real.cos α
  let s := Real.sin α
  if |s| < |c| then (if 0 ≤ c then s else -s)
  else if |c| < |s| then (if 0 ≤ s then -c else c)
  else 1 / Real.sqrt 2

/-- Canonical `C_4`-invariant signed tilt angle `θ̃(α) = arcsin(signedSin α) ∈ (-π/4, π/4]`. -/
def signedTilt (α : ℝ) : ℝ := Real.arcsin (signedSin α)

theorem cosTilt_sq_add_sinTilt_sq (α : ℝ) : cosTilt α ^ 2 + sinTilt α ^ 2 = 1 := by
  unfold cosTilt sinTilt
  have h := Real.cos_sq_add_sin_sq α
  rcases le_total |Real.cos α| |Real.sin α| with hle | hle
  · rw [max_eq_right hle, min_eq_left hle, sq_abs, sq_abs]; linarith
  · rw [max_eq_left hle, min_eq_right hle, sq_abs, sq_abs]; linarith

theorem sinTilt_bounds (α : ℝ) :
    0 ≤ sinTilt α ∧ sinTilt α ≤ 1 / Real.sqrt 2 ∧
    1 / Real.sqrt 2 ≤ cosTilt α ∧ cosTilt α ≤ 1 := by
  have hsq := cosTilt_sq_add_sinTilt_sq α
  have hle : sinTilt α ≤ cosTilt α := min_le_max
  have hs0 : 0 ≤ sinTilt α := le_min (abs_nonneg _) (abs_nonneg _)
  have hc0 : 0 ≤ cosTilt α := le_trans hs0 hle
  have hrt2 : 0 < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
  have hinv_sq : (1 / Real.sqrt 2) ^ 2 = 1 / 2 := by
    rw [div_pow, one_pow, Real.sq_sqrt (by norm_num)]
  refine ⟨hs0, ?_, ?_, ?_⟩
  · nlinarith [hinv_sq, div_nonneg zero_le_one hrt2.le]
  · nlinarith [hinv_sq, div_nonneg zero_le_one hrt2.le]
  · nlinarith [hs0, hc0, hsq]

theorem abs_signedSin_eq (α : ℝ) : |signedSin α| = sinTilt α := by
  have h := Real.cos_sq_add_sin_sq α
  unfold signedSin sinTilt
  dsimp only
  split_ifs with h1 h2 h3 h4
  · rw [min_eq_right h1.le]
  · rw [abs_neg, min_eq_right h1.le]
  · rw [abs_neg, min_eq_left h3.le]
  · rw [min_eq_left h3.le]
  · have heq : |Real.cos α| = |Real.sin α| := le_antisymm (le_of_not_gt h1) (le_of_not_gt h3)
    rw [min_eq_left heq.le]
    have hsq : |Real.cos α| ^ 2 = 1 / 2 := by
      have : |Real.cos α| ^ 2 + |Real.sin α| ^ 2 = 1 := by rw [sq_abs, sq_abs]; exact h
      rw [← heq] at this; linarith
    have hrt2 : 0 < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
    rw [abs_of_pos (div_pos one_pos hrt2)]
    have hinv_sq : (1 / Real.sqrt 2) ^ 2 = 1 / 2 := by
      rw [div_pow, one_pow, Real.sq_sqrt (by norm_num)]
    nlinarith [abs_nonneg (Real.cos α), div_nonneg zero_le_one hrt2.le]

theorem unsignedTilt_bounds (α : ℝ) :
    0 ≤ unsignedTilt α ∧ unsignedTilt α ≤ Real.pi / 4 ∧
    Real.sin (unsignedTilt α) = sinTilt α ∧
    Real.cos (unsignedTilt α) = cosTilt α ∧
    sinTilt α ≤ unsignedTilt α ∧ unsignedTilt α ≤ (Real.pi / 2) * sinTilt α := by
  have hb := sinTilt_bounds α
  have hle1 : sinTilt α ≤ 1 := hb.2.1.trans (div_le_one_of_le₀
    (by calc (1 : ℝ) = Real.sqrt 1 := by simp
          _ ≤ Real.sqrt 2 := Real.sqrt_le_sqrt (by norm_num)) (Real.sqrt_nonneg _))
  have hsin : Real.sin (unsignedTilt α) = sinTilt α := Real.sin_arcsin (by linarith [hb.1]) hle1
  have hθ0 : 0 ≤ unsignedTilt α := Real.arcsin_nonneg.mpr hb.1
  have hθhi : unsignedTilt α ≤ Real.pi / 4 := by
    have hsin4 : Real.sin (Real.pi / 4) = 1 / Real.sqrt 2 := by
      rw [Real.sin_pi_div_four]
      have hpos : 0 < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
      rw [div_eq_div_iff (by norm_num) hpos.ne', one_mul, Real.mul_self_sqrt (by norm_num)]
    rw [← hsin4] at hb
    unfold unsignedTilt
    calc Real.arcsin (sinTilt α) ≤ Real.arcsin (Real.sin (Real.pi / 4)) := Real.arcsin_le_arcsin hb.2.1
      _ = Real.pi / 4 := Real.arcsin_sin (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  have hcos : Real.cos (unsignedTilt α) = cosTilt α := by
    have hc_nn : 0 ≤ Real.cos (unsignedTilt α) :=
      Real.cos_nonneg_of_mem_Icc ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
    have hsq1 := Real.sin_sq_add_cos_sq (unsignedTilt α)
    have hsq2 := cosTilt_sq_add_sinTilt_sq α
    rw [hsin] at hsq1
    nlinarith [hb.2.2.1, Real.sqrt_pos.mpr (by norm_num : (0 : ℝ) < 2)]
  have hs_le : sinTilt α ≤ unsignedTilt α := by rw [← hsin]; exact Real.sin_le hθ0
  have hθ_le : unsignedTilt α ≤ (Real.pi / 2) * sinTilt α := by
    rw [← hsin]
    have h := Real.mul_le_sin hθ0 (by linarith [Real.pi_pos])
    have hpi : 0 < Real.pi := Real.pi_pos
    nlinarith [show (Real.pi / 2) * (2 / Real.pi * unsignedTilt α) = unsignedTilt α by field_simp [hpi.ne']]
  exact ⟨hθ0, hθhi, hsin, hcos, hs_le, hθ_le⟩

theorem signedTilt_props (α : ℝ) :
    |signedTilt α| = unsignedTilt α ∧
    Real.sin (signedTilt α) = signedSin α ∧
    Real.cos (signedTilt α) = cosTilt α := by
  have habs := abs_signedSin_eq α
  have hb := sinTilt_bounds α
  have hle1 : sinTilt α ≤ 1 := hb.2.1.trans (div_le_one_of_le₀
    (by calc (1 : ℝ) = Real.sqrt 1 := by simp
          _ ≤ Real.sqrt 2 := Real.sqrt_le_sqrt (by norm_num)) (Real.sqrt_nonneg _))
  have hs_bd := abs_le.mp (habs.le.trans hle1)
  have hsin : Real.sin (signedTilt α) = signedSin α := Real.sin_arcsin hs_bd.1 hs_bd.2
  have ha : |signedTilt α| = unsignedTilt α := by
    unfold signedTilt unsignedTilt
    rcases le_total 0 (signedSin α) with h0 | h0
    · rw [abs_of_nonneg (Real.arcsin_nonneg.mpr h0), ← habs, abs_of_nonneg h0]
    · rw [abs_of_nonpos (Real.arcsin_nonpos.mpr h0), ← Real.arcsin_neg, ← habs, abs_of_nonpos h0]
  have hcos : Real.cos (signedTilt α) = cosTilt α := by
    have h := (unsignedTilt_bounds α).2.2.2.1
    rw [← ha] at h
    rcases le_total 0 (signedTilt α) with h0 | h0
    · rwa [abs_of_nonneg h0] at h
    · rw [abs_of_nonpos h0, Real.cos_neg] at h; exact h
  exact ⟨ha, hsin, hcos⟩

/-- Canonical `C_4`-invariant local coordinates on `q : UnitSquare` using `(cosTilt, signedSin)`. -/
def UnitSquare.canonLocal (q : UnitSquare) (x : Fin 2 → ℝ) : Fin 2 → ℝ :=
  let dx := x 0 - q.center 0
  let dy := x 1 - q.center 1
  vec2 (cosTilt q.angle * dx + signedSin q.angle * dy)
       (-signedSin q.angle * dx + cosTilt q.angle * dy)

/-- Exact `C_4` equivalence between raw rotated coordinates and canonical local coordinates. -/
theorem UnitSquare.mem_regions_iff_canonLocal (q : UnitSquare) (x : Fin 2 → ℝ) :
    (x ∈ q.openRegion ↔ |q.canonLocal x 0| < 1 / 2 ∧ |q.canonLocal x 1| < 1 / 2) ∧
    (x ∈ q.closedRegion ↔ |q.canonLocal x 0| ≤ 1 / 2 ∧ |q.canonLocal x 1| ≤ 1 / 2) := by
  set c := Real.cos q.angle
  set s := Real.sin q.angle
  set dx := x 0 - q.center 0
  set dy := x 1 - q.center 1
  have hcs : c ^ 2 + s ^ 2 = 1 := Real.cos_sq_add_sin_sq q.angle
  have hperm : (|q.canonLocal x 0| = |c * dx + s * dy| ∧ |q.canonLocal x 1| = |-s * dx + c * dy|) ∨
      (|q.canonLocal x 0| = |-s * dx + c * dy| ∧ |q.canonLocal x 1| = |c * dx + s * dy|) := by
    unfold UnitSquare.canonLocal cosTilt signedSin
    dsimp only [vec2_zero, vec2_one]
    change (|max |c| |s| * dx + (if |s| < |c| then if 0 ≤ c then s else -s else if |c| < |s| then if 0 ≤ s then -c else c else 1 / Real.sqrt 2) * dy| = |c * dx + s * dy| ∧
        |-(if |s| < |c| then if 0 ≤ c then s else -s else if |c| < |s| then if 0 ≤ s then -c else c else 1 / Real.sqrt 2) * dx + max |c| |s| * dy| = |-s * dx + c * dy|) ∨
      (|max |c| |s| * dx + (if |s| < |c| then if 0 ≤ c then s else -s else if |c| < |s| then if 0 ≤ s then -c else c else 1 / Real.sqrt 2) * dy| = |-s * dx + c * dy| ∧
        |-(if |s| < |c| then if 0 ≤ c then s else -s else if |c| < |s| then if 0 ≤ s then -c else c else 1 / Real.sqrt 2) * dx + max |c| |s| * dy| = |c * dx + s * dy|)
    split_ifs with h1 h2 h3 h4
    · left; rw [max_eq_left h1.le, abs_of_nonneg h2]; exact ⟨rfl, rfl⟩
    · left; rw [max_eq_left h1.le, abs_of_neg (lt_of_not_ge h2)]
      exact ⟨by rw [show -c * dx + -s * dy = -(c * dx + s * dy) by ring, abs_neg],
        by rw [show -(-s) * dx + -c * dy = -(-s * dx + c * dy) by ring, abs_neg]⟩
    · right; rw [max_eq_right h3.le, abs_of_nonneg h4]
      exact ⟨by rw [show s * dx + -c * dy = -(-s * dx + c * dy) by ring, abs_neg],
        by rw [show -(-c) * dx + s * dy = c * dx + s * dy by ring]⟩
    · right; rw [max_eq_right h3.le, abs_of_neg (lt_of_not_ge h4)]
      exact ⟨by rw [show -s * dx + c * dy = -s * dx + c * dy by ring],
        by rw [show -c * dx + -s * dy = -(c * dx + s * dy) by ring, abs_neg]⟩
    · have heq : |c| = |s| := le_antisymm (le_of_not_gt h1) (le_of_not_gt h3)
      have hrt : 1 / Real.sqrt 2 = |c| := by
        have hsq : |c| ^ 2 = 1 / 2 := by
          have : |c| ^ 2 + |s| ^ 2 = 1 := by rw [sq_abs, sq_abs]; exact hcs
          rw [← heq] at this; linarith
        have hrt2 : 0 < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
        have hinv : (1 / Real.sqrt 2) ^ 2 = 1 / 2 := by rw [div_pow, one_pow, Real.sq_sqrt (by norm_num)]
        nlinarith [abs_nonneg c, div_nonneg zero_le_one hrt2.le]
      set t := |c| with ht_def
      have heqt : |s| = t := heq.symm
      rw [← heq, max_self, hrt]
      rcases eq_or_eq_neg_of_abs_eq ht_def.symm with hc | hc <;>
        rcases eq_or_eq_neg_of_abs_eq heqt with hs | hs
      · left; rw [hc, hs]; exact ⟨rfl, rfl⟩
      · right; rw [hc, hs]
        exact ⟨by congr 1; ring, by rw [show -t * dx + t * dy = -(t * dx + -t * dy) by ring, abs_neg]⟩
      · right; rw [hc, hs]
        exact ⟨by rw [show t * dx + t * dy = -(-t * dx + -t * dy) by ring, abs_neg], by congr 1⟩
      · left; rw [hc, hs]
        exact ⟨by rw [← abs_neg (t * dx + t * dy)]; congr 1; ring,
          by rw [← abs_neg (-t * dx + t * dy)]; congr 1; ring⟩
  constructor
  · change (|c * dx + s * dy| < 1 / 2 ∧ |-s * dx + c * dy| < 1 / 2) ↔ _
    rcases hperm with ⟨p0, p1⟩ | ⟨p0, p1⟩
    · rw [p0, p1]
    · rw [p0, p1]; tauto
  · change (|c * dx + s * dy| ≤ 1 / 2 ∧ |-s * dx + c * dy| ≤ 1 / 2) ↔ _
    rcases hperm with ⟨p0, p1⟩ | ⟨p0, p1⟩
    · rw [p0, p1]
    · rw [p0, p1]; tauto

/-- Linear rotation by angle `α` on `Fin 2 → ℝ`. -/
def rotLinearEquiv (α : ℝ) : (Fin 2 → ℝ) ≃ₗ[ℝ] (Fin 2 → ℝ) where
  toFun t := vec2 (Real.cos α * t 0 - Real.sin α * t 1) (Real.sin α * t 0 + Real.cos α * t 1)
  invFun x := vec2 (Real.cos α * x 0 + Real.sin α * x 1) (-Real.sin α * x 0 + Real.cos α * x 1)
  map_add' u v := by ext i; fin_cases i <;> simp [vec2] <;> ring
  map_smul' r u := by ext i; fin_cases i <;> simp [vec2] <;> ring
  left_inv t := by
    have h := Real.cos_sq_add_sin_sq α
    ext i; fin_cases i
    · simp only [Fin.zero_eta, vec2_zero, vec2_one]; linear_combination t 0 * h
    · simp only [Fin.mk_one, vec2_zero, vec2_one]; linear_combination t 1 * h
  right_inv x := by
    have h := Real.cos_sq_add_sin_sq α
    ext i; fin_cases i
    · simp only [Fin.zero_eta, vec2_zero, vec2_one]; linear_combination x 0 * h
    · simp only [Fin.mk_one, vec2_zero, vec2_one]; linear_combination x 1 * h

theorem rotLinearEquiv_det (α : ℝ) : LinearMap.det (rotLinearEquiv α).toLinearMap = 1 := by
  rw [← LinearMap.det_toMatrix (Pi.basisFun ℝ (Fin 2)), Matrix.det_fin_two]
  have h := Real.cos_sq_add_sin_sq α
  simp only [LinearMap.toMatrix_apply, Pi.basisFun_apply, Pi.basisFun_repr, rotLinearEquiv,
    LinearMap.coe_mk, AddHom.coe_mk, vec2_zero, vec2_one,
    Pi.single_apply, Fin.isValue, ↓reduceIte, zero_ne_one, one_ne_zero]
  nlinarith

/-- Rigid motion `t ↦ c + R(α) t` as a measurable equivalence of `Fin 2 → ℝ`. -/
def rigidEquiv (c : Fin 2 → ℝ) (α : ℝ) : (Fin 2 → ℝ) ≃ᵐ (Fin 2 → ℝ) :=
  ((rotLinearEquiv α).toContinuousLinearEquiv.toHomeomorph.toMeasurableEquiv).trans
    (MeasurableEquiv.addLeft c)

@[simp] theorem rigidEquiv_apply (c : Fin 2 → ℝ) (α : ℝ) (t : Fin 2 → ℝ) :
    rigidEquiv c α t = c + vec2 (Real.cos α * t 0 - Real.sin α * t 1) (Real.sin α * t 0 + Real.cos α * t 1) := by
  ext i; fin_cases i <;> simp [rigidEquiv, rotLinearEquiv, vec2, add_comm]

@[simp] theorem rigidEquiv_symm_apply (c : Fin 2 → ℝ) (α : ℝ) (x : Fin 2 → ℝ) :
    (rigidEquiv c α).symm x =
      vec2 (Real.cos α * (x 0 - c 0) + Real.sin α * (x 1 - c 1))
           (-Real.sin α * (x 0 - c 0) + Real.cos α * (x 1 - c 1)) := by
  ext i; fin_cases i <;> simp [rigidEquiv, rotLinearEquiv, vec2, sub_eq_add_neg, add_comm]

theorem rigidEquiv_measurePreserving (c : Fin 2 → ℝ) (α : ℝ) :
    MeasurePreserving (rigidEquiv c α) volume volume := by
  unfold rigidEquiv
  refine (measurePreserving_add_left volume c).comp ?_
  have hmeas : Measurable (rotLinearEquiv α) := (rotLinearEquiv α).toContinuousLinearEquiv.continuous.measurable
  refine ⟨hmeas, Measure.ext fun s hs => ?_⟩
  change Measure.map (rotLinearEquiv α) volume s = volume s
  rw [Measure.map_apply hmeas hs, Measure.addHaar_preimage_linearEquiv]
  have hsymm : (rotLinearEquiv α).symm.toLinearMap = (rotLinearEquiv (-α)).toLinearMap := by
    ext x i; fin_cases i <;> simp [rotLinearEquiv, vec2, Real.cos_neg, Real.sin_neg]
  rw [hsymm, rotLinearEquiv_det (-α)]; simp

theorem rigidEquiv_preserves_normSq (c : Fin 2 → ℝ) (α : ℝ) (u v : Fin 2 → ℝ) :
    normSq2 (rigidEquiv c α u - rigidEquiv c α v) = normSq2 (u - v) := by
  have h := Real.cos_sq_add_sin_sq α
  unfold normSq2
  simp only [Pi.sub_apply, rigidEquiv_apply, Pi.add_apply, vec2_zero, vec2_one]
  nlinarith

/-- Open standard unit square `(-1/2, 1/2)^2`. -/
def stdOpenSquare : Set (Fin 2 → ℝ) :=
  Set.pi Set.univ fun _ : Fin 2 => Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)

/-- Closed standard unit square `[-1/2, 1/2]^2`. -/
def stdClosedSquare : Set (Fin 2 → ℝ) :=
  Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-(1 / 2 : ℝ)) (1 / 2)

theorem UnitSquare.preimage_openRegion (q : UnitSquare) :
    rigidEquiv q.center q.angle ⁻¹' q.openRegion = stdOpenSquare := by
  ext t
  simp only [Set.mem_preimage, UnitSquare.openRegion, Set.mem_ofPred_eq, stdOpenSquare, Set.mem_pi,
    Set.mem_univ, forall_true_left, Set.mem_Ioo, rigidEquiv_apply, Pi.add_apply, vec2_zero, vec2_one]
  have h := Real.cos_sq_add_sin_sq q.angle
  have hu : Real.cos q.angle * (q.center 0 + (Real.cos q.angle * t 0 - Real.sin q.angle * t 1) - q.center 0) +
      Real.sin q.angle * (q.center 1 + (Real.sin q.angle * t 0 + Real.cos q.angle * t 1) - q.center 1) = t 0 := by
    calc _ = (Real.cos q.angle ^ 2 + Real.sin q.angle ^ 2) * t 0 := by ring
      _ = t 0 := by rw [h, one_mul]
  have hv : -Real.sin q.angle * (q.center 0 + (Real.cos q.angle * t 0 - Real.sin q.angle * t 1) - q.center 0) +
      Real.cos q.angle * (q.center 1 + (Real.sin q.angle * t 0 + Real.cos q.angle * t 1) - q.center 1) = t 1 := by
    calc _ = (Real.cos q.angle ^ 2 + Real.sin q.angle ^ 2) * t 1 := by ring
      _ = t 1 := by rw [h, one_mul]
  rw [hu, hv]
  exact ⟨fun ⟨h0, h1⟩ i => by fin_cases i; exact abs_lt.mp h0; exact abs_lt.mp h1,
    fun h => ⟨abs_lt.mpr (h 0), abs_lt.mpr (h 1)⟩⟩

theorem UnitSquare.preimage_closedRegion (q : UnitSquare) :
    rigidEquiv q.center q.angle ⁻¹' q.closedRegion = stdClosedSquare := by
  ext t
  simp only [Set.mem_preimage, UnitSquare.closedRegion, Set.mem_ofPred_eq, stdClosedSquare, Set.mem_pi,
    Set.mem_univ, forall_true_left, Set.mem_Icc, rigidEquiv_apply, Pi.add_apply, vec2_zero, vec2_one]
  have h := Real.cos_sq_add_sin_sq q.angle
  have hu : Real.cos q.angle * (q.center 0 + (Real.cos q.angle * t 0 - Real.sin q.angle * t 1) - q.center 0) +
      Real.sin q.angle * (q.center 1 + (Real.sin q.angle * t 0 + Real.cos q.angle * t 1) - q.center 1) = t 0 := by
    calc _ = (Real.cos q.angle ^ 2 + Real.sin q.angle ^ 2) * t 0 := by ring
      _ = t 0 := by rw [h, one_mul]
  have hv : -Real.sin q.angle * (q.center 0 + (Real.cos q.angle * t 0 - Real.sin q.angle * t 1) - q.center 0) +
      Real.cos q.angle * (q.center 1 + (Real.sin q.angle * t 0 + Real.cos q.angle * t 1) - q.center 1) = t 1 := by
    calc _ = (Real.cos q.angle ^ 2 + Real.sin q.angle ^ 2) * t 1 := by ring
      _ = t 1 := by rw [h, one_mul]
  rw [hu, hv]
  exact ⟨fun ⟨h0, h1⟩ i => by fin_cases i; exact abs_le.mp h0; exact abs_le.mp h1,
    fun h => ⟨abs_le.mpr (h 0), abs_le.mpr (h 1)⟩⟩

theorem UnitSquare.preimage_canon_openRegion (q : UnitSquare) :
    rigidEquiv q.center (signedTilt q.angle) ⁻¹' q.openRegion = stdOpenSquare := by
  ext t
  rw [Set.mem_preimage, (q.mem_regions_iff_canonLocal _).1]
  have hp := signedTilt_props q.angle
  have hsq := cosTilt_sq_add_sinTilt_sq q.angle
  have habs := abs_signedSin_eq q.angle
  have hssq : cosTilt q.angle ^ 2 + signedSin q.angle ^ 2 = 1 := by rw [← habs, sq_abs] at hsq; exact hsq
  have h0 : q.canonLocal (rigidEquiv q.center (signedTilt q.angle) t) 0 = t 0 := by
    unfold UnitSquare.canonLocal
    simp only [vec2_zero, rigidEquiv_apply, Pi.add_apply, vec2_one, hp.2.1, hp.2.2]
    calc _ = (cosTilt q.angle ^ 2 + signedSin q.angle ^ 2) * t 0 := by ring
      _ = t 0 := by rw [hssq, one_mul]
  have h1 : q.canonLocal (rigidEquiv q.center (signedTilt q.angle) t) 1 = t 1 := by
    unfold UnitSquare.canonLocal
    simp only [vec2_one, rigidEquiv_apply, Pi.add_apply, vec2_zero, hp.2.1, hp.2.2]
    calc _ = (cosTilt q.angle ^ 2 + signedSin q.angle ^ 2) * t 1 := by ring
      _ = t 1 := by rw [hssq, one_mul]
  rw [h0, h1]
  simp only [stdOpenSquare, Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Ioo]
  exact ⟨fun ⟨a, b⟩ i => by fin_cases i; exact abs_lt.mp a; exact abs_lt.mp b,
    fun h => ⟨abs_lt.mpr (h 0), abs_lt.mpr (h 1)⟩⟩

theorem UnitSquare.openRegion_measurableSet (q : UnitSquare) : MeasurableSet q.openRegion := by
  have heq : q.openRegion = (rigidEquiv q.center q.angle).symm ⁻¹' stdOpenSquare := by
    rw [← q.preimage_openRegion]; ext x; simp
  rw [heq]
  exact (MeasurableSet.univ_pi fun _ => measurableSet_Ioo).preimage (rigidEquiv _ _).symm.measurable

theorem UnitSquare.closedRegion_isCompact (q : UnitSquare) : IsCompact q.closedRegion := by
  have heq : q.closedRegion = rigidEquiv q.center q.angle '' stdClosedSquare := by
    rw [← q.preimage_closedRegion, Set.image_preimage_eq _ (rigidEquiv _ _).surjective]
  rw [heq]
  have hcont : Continuous (rigidEquiv q.center q.angle) :=
    continuous_const.add ((rotLinearEquiv q.angle).toContinuousLinearEquiv.continuous)
  exact (isCompact_univ_pi fun _ => isCompact_Icc).image hcont

theorem UnitSquare.closedRegion_measurableSet (q : UnitSquare) : MeasurableSet q.closedRegion :=
  q.closedRegion_isCompact.measurableSet

theorem UnitSquare.volume_closedRegion (q : UnitSquare) : volume q.closedRegion = 1 := by
  have hmp := rigidEquiv_measurePreserving q.center q.angle
  have h := hmp.measure_preimage q.closedRegion_measurableSet.nullMeasurableSet
  rw [q.preimage_closedRegion] at h
  rw [← h, stdClosedSquare, MeasureTheory.volume_pi_pi, Fin.prod_univ_two, Real.volume_Icc]
  norm_num

theorem UnitSquare.volume_boundary_zero (q : UnitSquare) :
    volume (q.closedRegion \ q.openRegion) = 0 := by
  rw [measure_sdiff q.openRegion_subset_closedRegion q.openRegion_measurableSet.nullMeasurableSet
    (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top),
    q.volume_closedRegion, q.volume_openRegion, tsub_self]

theorem UnitSquare.inscribedBall_subset_openRegion (q : UnitSquare) {x : Fin 2 → ℝ}
    (hx : normSq2 (x - q.center) < 1 / 4) : x ∈ q.openRegion := by
  have hcs := Real.cos_sq_add_sin_sq q.angle
  set dx := x 0 - q.center 0; set dy := x 1 - q.center 1
  set u := Real.cos q.angle * dx + Real.sin q.angle * dy
  set v := -Real.sin q.angle * dx + Real.cos q.angle * dy
  have hnorm : u ^ 2 + v ^ 2 = dx ^ 2 + dy ^ 2 := by nlinarith
  have hlt : u ^ 2 + v ^ 2 < 1 / 4 := by
    rw [hnorm]; exact hx
  have hu : |u| < 1 / 2 := by
    have : |u| ^ 2 < (1 / 2 : ℝ) ^ 2 := by rw [sq_abs]; nlinarith [sq_nonneg v]
    nlinarith [abs_nonneg u]
  have hv : |v| < 1 / 2 := by
    have : |v| ^ 2 < (1 / 2 : ℝ) ^ 2 := by rw [sq_abs]; nlinarith [sq_nonneg u]
    nlinarith [abs_nonneg v]
  exact ⟨hu, hv⟩

theorem UnitSquare.openRegion_subset_ball (q : UnitSquare) {x : Fin 2 → ℝ}
    (hx : x ∈ q.openRegion) : normSq2 (x - q.center) < 1 / 2 := by
  have hcs := Real.cos_sq_add_sin_sq q.angle
  set dx := x 0 - q.center 0; set dy := x 1 - q.center 1
  set u := Real.cos q.angle * dx + Real.sin q.angle * dy
  set v := -Real.sin q.angle * dx + Real.cos q.angle * dy
  have hnorm : u ^ 2 + v ^ 2 = dx ^ 2 + dy ^ 2 := by nlinarith
  have hu2 : u ^ 2 < 1 / 4 := by rw [← sq_abs]; nlinarith [hx.1, abs_nonneg u]
  have hv2 : v ^ 2 < 1 / 4 := by rw [← sq_abs]; nlinarith [hx.2, abs_nonneg v]
  change dx ^ 2 + dy ^ 2 < 1 / 2; linarith

theorem UnitSquare.closedRegion_subset_ball (q : UnitSquare) {x : Fin 2 → ℝ}
    (hx : x ∈ q.closedRegion) : normSq2 (x - q.center) ≤ 1 / 2 := by
  have hcs := Real.cos_sq_add_sin_sq q.angle
  set dx := x 0 - q.center 0; set dy := x 1 - q.center 1
  set u := Real.cos q.angle * dx + Real.sin q.angle * dy
  set v := -Real.sin q.angle * dx + Real.cos q.angle * dy
  have hnorm : u ^ 2 + v ^ 2 = dx ^ 2 + dy ^ 2 := by nlinarith
  have hu2 : u ^ 2 ≤ 1 / 4 := by rw [← sq_abs]; nlinarith [hx.1, abs_nonneg u]
  have hv2 : v ^ 2 ≤ 1 / 4 := by rw [← sq_abs]; nlinarith [hx.2, abs_nonneg v]
  change dx ^ 2 + dy ^ 2 ≤ 1 / 2; linarith

/-- Every point `z ∈ q.openRegion` is the corner of a `(0, 1/2) × (0, 1/2)` quarter-square
aligned with `q` lying strictly inside `q.openRegion`! -/
theorem UnitSquare.exists_quarterSquare_subset (q : UnitSquare) {z : Fin 2 → ℝ}
    (hz : z ∈ q.openRegion) :
    ∃ u v : Fin 2 → ℝ,
      normSq2 u = 1 ∧ normSq2 v = 1 ∧ dot2 u v = 0 ∧
      ∀ s t : ℝ, 0 ≤ s → s ≤ 1 / 2 → 0 ≤ t → t ≤ 1 / 2 →
        (s < 1 / 2 ∨ t < 1 / 2 → False → True) ∧
        (s < 1 / 2 ∧ t < 1 / 2 → z + s • u + t • v ∈ q.openRegion) := by
  set dz0 := z 0 - q.center 0; set dz1 := z 1 - q.center 1
  set a0 := Real.cos q.angle * dz0 + Real.sin q.angle * dz1
  set b0 := -Real.sin q.angle * dz0 + Real.cos q.angle * dz1
  let σ0 : ℝ := if a0 ≤ 0 then 1 else -1
  let σ1 : ℝ := if b0 ≤ 0 then 1 else -1
  have hσ0 : σ0 ^ 2 = 1 := by dsimp only [σ0]; split_ifs <;> norm_num
  have hσ1 : σ1 ^ 2 = 1 := by dsimp only [σ1]; split_ifs <;> norm_num
  let u : Fin 2 → ℝ := vec2 (σ0 * Real.cos q.angle) (σ0 * Real.sin q.angle)
  let v : Fin 2 → ℝ := vec2 (-σ1 * Real.sin q.angle) (σ1 * Real.cos q.angle)
  have hcs := Real.cos_sq_add_sin_sq q.angle
  refine ⟨u, v, ?_, ?_, ?_, fun s t hs0 _ ht0 _ => ⟨fun _ _ => trivial, fun ⟨hs1, ht1⟩ => ?_⟩⟩
  · unfold normSq2 u; simp only [vec2_zero, vec2_one]; nlinarith
  · unfold normSq2 v; simp only [vec2_zero, vec2_one]; nlinarith
  · unfold dot2 u v; simp only [vec2_zero, vec2_one]; ring
  · have hloc0 : Real.cos q.angle * ((z + s • u + t • v) 0 - q.center 0) +
        Real.sin q.angle * ((z + s • u + t • v) 1 - q.center 1) = a0 + σ0 * s := by
      simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul, u, v, vec2_zero, vec2_one]
      dsimp only [a0, dz0, dz1]
      calc _ = (Real.cos q.angle * (z 0 - q.center 0) + Real.sin q.angle * (z 1 - q.center 1)) +
            σ0 * s * (Real.cos q.angle ^ 2 + Real.sin q.angle ^ 2) := by ring
        _ = (Real.cos q.angle * (z 0 - q.center 0) + Real.sin q.angle * (z 1 - q.center 1)) + σ0 * s := by
            rw [hcs, mul_one]
    have hloc1 : -Real.sin q.angle * ((z + s • u + t • v) 0 - q.center 0) +
        Real.cos q.angle * ((z + s • u + t • v) 1 - q.center 1) = b0 + σ1 * t := by
      simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul, u, v, vec2_zero, vec2_one]
      dsimp only [b0, dz0, dz1]
      calc _ = (-Real.sin q.angle * (z 0 - q.center 0) + Real.cos q.angle * (z 1 - q.center 1)) +
            σ1 * t * (Real.cos q.angle ^ 2 + Real.sin q.angle ^ 2) := by ring
        _ = (-Real.sin q.angle * (z 0 - q.center 0) + Real.cos q.angle * (z 1 - q.center 1)) + σ1 * t := by
            rw [hcs, mul_one]
    refine ⟨?_, ?_⟩
    · change |Real.cos q.angle * _ + Real.sin q.angle * _| < 1 / 2
      rw [hloc0, abs_lt]
      have ha := abs_lt.mp hz.1
      dsimp only [σ0]; split_ifs with h <;> constructor <;> linarith
    · change |-Real.sin q.angle * _ + Real.cos q.angle * _| < 1 / 2
      rw [hloc1, abs_lt]
      have hb := abs_lt.mp hz.2
      dsimp only [σ1]; split_ifs with h <;> constructor <;> linarith

/-- The void set of a packing `P : Packing L` inside `[0, L]^2`. -/
def Packing.void {L : ℝ} (P : Packing L) : Set (Fin 2 → ℝ) :=
  box0L L \ ⋃ q ∈ P.squares, q.openRegion

theorem box0L_measurableSet (L : ℝ) : MeasurableSet (box0L L) := by
  have heq : box0L L = Set.pi Set.univ fun _ : Fin 2 => Set.Icc (0 : ℝ) L := by
    ext x; simp only [box0L, Set.mem_ofPred_eq, Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc]
    exact ⟨fun ⟨a, b, c, d⟩ i => by fin_cases i; exact ⟨a, b⟩; exact ⟨c, d⟩,
      fun h => ⟨(h 0).1, (h 0).2, (h 1).1, (h 1).2⟩⟩
  rw [heq]; exact MeasurableSet.univ_pi fun _ => measurableSet_Icc

theorem volume_box0L {L : ℝ} (hL : 0 ≤ L) : volume (box0L L) = ENNReal.ofReal (L ^ 2) := by
  have heq : box0L L = Set.pi Set.univ fun _ : Fin 2 => Set.Icc (0 : ℝ) L := by
    ext x; simp only [box0L, Set.mem_ofPred_eq, Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc]
    exact ⟨fun ⟨a, b, c, d⟩ i => by fin_cases i; exact ⟨a, b⟩; exact ⟨c, d⟩,
      fun h => ⟨(h 0).1, (h 0).2, (h 1).1, (h 1).2⟩⟩
  rw [heq, MeasureTheory.volume_pi_pi, Fin.prod_univ_two, Real.volume_Icc, sub_zero,
    ← ENNReal.ofReal_mul hL, sq]

theorem Packing.void_measurableSet {L : ℝ} (P : Packing L) : MeasurableSet P.void :=
  (box0L_measurableSet L).diff (Finset.measurableSet_biUnion _ fun q _ => q.openRegion_measurableSet)

theorem Packing.volume_void_eq_wastedArea {L : ℝ} (hL : 0 ≤ L) (P : Packing L) :
    0 ≤ wastedArea P ∧ volume P.void = ENNReal.ofReal (wastedArea P) := by
  have hsub : (⋃ q ∈ P.squares, q.openRegion) ⊆ box0L L :=
    Set.iUnion₂_subset fun q hq x hx => P.inBox q hq x hx
  have hvolU : volume (⋃ q ∈ P.squares, q.openRegion) = (P.squares.card : ℝ≥0∞) := by
    rw [measure_biUnion_finset P.pairwiseDisjoint (fun q _ => q.openRegion_measurableSet)]
    simp [UnitSquare.volume_openRegion]
  have hle : (P.squares.card : ℝ≥0∞) ≤ ENNReal.ofReal (L ^ 2) := by
    rw [← hvolU, ← volume_box0L hL]; exact measure_mono hsub
  have hcard_le : (P.squares.card : ℝ) ≤ L ^ 2 := by
    have := hle
    rw [← ENNReal.ofReal_natCast, ENNReal.ofReal_le_ofReal_iff (sq_nonneg L)] at this
    exact this
  have hw_nn : 0 ≤ wastedArea P := by unfold wastedArea; linarith
  refine ⟨hw_nn, ?_⟩
  unfold Packing.void
  rw [measure_sdiff hsub (Finset.measurableSet_biUnion _ fun q _ => q.openRegion_measurableSet).nullMeasurableSet
    (by rw [hvolU]; exact ENNReal.natCast_ne_top _),
    volume_box0L hL, hvolU, ← ENNReal.ofReal_natCast, ← ENNReal.ofReal_sub _ (Nat.cast_nonneg _)]
  rfl

/-! ## Section 2: Explicit `C^5` 2D Radial Polynomial Mollifier `mol2D` & Quarter-Disk Lemma -/

theorem posPart_pow_hasDerivAt {n : ℕ} (hn : 2 ≤ n) (u : ℝ) :
    HasDerivAt (fun s : ℝ => (max s 0) ^ n) ((n : ℝ) * (max u 0) ^ (n - 1)) u := by
  rcases lt_trichotomy u 0 with hneg | rfl | hpos
  · have hev : (fun s : ℝ => (max s 0) ^ n) =ᶠ[𝓝 u] fun _ => (0 : ℝ) := by
      filter_upwards [gt_mem_nhds hneg] with s hs
      rw [max_eq_right hs.le, zero_pow (by omega)]
    rw [max_eq_right hneg.le, zero_pow (by omega), mul_zero]
    exact (hasDerivAt_const u (0 : ℝ)).congr_of_eventuallyEq hev
  · rw [max_self, zero_pow (by omega), mul_zero]
    rw [hasDerivAt_iff_tendsto_slope_zero]
    have hlim : Tendsto (fun t : ℝ => |t| ^ (n - 1)) (𝓝[≠] 0) (𝓝 0) := by
      have hc : Continuous (fun t : ℝ => |t| ^ (n - 1)) := continuous_abs.pow (n - 1)
      have h0 : |(0 : ℝ)| ^ (n - 1) = 0 := by simp [Nat.sub_ne_zero_of_lt (by omega : 1 < n)]
      exact (hc.continuousAt.tendsto.mono_left nhdsWithin_le_nhds).trans (by rw [h0])
    refine squeeze_zero_norm' ?_ hlim
    filter_upwards [self_mem_nhdsWithin] with t ht
    rw [Real.norm_eq_abs]
    simp only [zero_add, max_self, zero_pow (by omega : n ≠ 0), sub_zero, smul_eq_mul]
    by_cases ht0 : 0 ≤ t
    · rw [max_eq_left ht0, abs_mul, abs_inv, abs_of_nonneg (pow_nonneg ht0 n), abs_of_nonneg ht0]
      have hpow : t ^ n = t * t ^ (n - 1) := by
        conv_lhs => rw [← Nat.sub_add_cancel (by omega : 1 ≤ n), pow_succ, mul_comm]
      rw [hpow, ← mul_assoc, inv_mul_cancel₀ ht, one_mul]
    · rw [max_eq_right (le_of_not_ge ht0), zero_pow (by omega : n ≠ 0), mul_zero, abs_zero]
      exact pow_nonneg (abs_nonneg t) _
  · have hev : (fun s : ℝ => (max s 0) ^ n) =ᶠ[𝓝 u] fun s => s ^ n := by
      filter_upwards [lt_mem_nhds hpos] with s hs
      rw [max_eq_left hs.le]
    rw [max_eq_left hpos.le]
    exact (hasDerivAt_pow n u).congr_of_eventuallyEq hev

/-- Unit-radius `C^5` 2D radial polynomial mollifier: `(7 / π) * (max (1 - x₀² - x₁²) 0)^6`. -/
def mol2D_unit (x : Fin 2 → ℝ) : ℝ :=
  (7 / Real.pi) * (max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0) ^ 6

/-- Radius-`r` scaled 2D radial polynomial mollifier. -/
def mol2D (r : ℝ) (x : Fin 2 → ℝ) : ℝ :=
  (1 / r ^ 2) * mol2D_unit (fun a => x a / r)

theorem mol2D_unit_nonneg (x : Fin 2 → ℝ) : 0 ≤ mol2D_unit x := by
  unfold mol2D_unit; positivity

theorem mol2D_unit_le (x : Fin 2 → ℝ) : mol2D_unit x ≤ 7 / Real.pi := by
  unfold mol2D_unit
  have h1 : (max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0) ^ 6 ≤ 1 :=
    (pow_le_pow_left₀ (le_max_right _ _) (max_le (by nlinarith) zero_le_one) 6).trans (by norm_num)
  nlinarith [div_pos (by norm_num : (0 : ℝ) < 7) Real.pi_pos]

theorem mol2D_unit_zero_of_normSq_ge_one {x : Fin 2 → ℝ} (hx : 1 ≤ x 0 ^ 2 + x 1 ^ 2) :
    mol2D_unit x = 0 := by
  unfold mol2D_unit; rw [max_eq_right (by linarith), zero_pow (by norm_num), mul_zero]

theorem mol2D_unit_continuous : Continuous mol2D_unit := by
  unfold mol2D_unit
  exact continuous_const.mul
    (((continuous_const.sub (((continuous_apply 0).pow 2).add ((continuous_apply 1).pow 2))).max
      continuous_const).pow 6)

theorem mol2D_nonneg {r : ℝ} (hr : 0 < r) (x : Fin 2 → ℝ) : 0 ≤ mol2D r x :=
  mul_nonneg (by positivity) (mol2D_unit_nonneg _)

theorem mol2D_le {r : ℝ} (hr : 0 < r) (x : Fin 2 → ℝ) : mol2D r x ≤ 7 / (Real.pi * r ^ 2) := by
  unfold mol2D
  calc (1 / r ^ 2) * mol2D_unit (fun a => x a / r) ≤ (1 / r ^ 2) * (7 / Real.pi) :=
        mul_le_mul_of_nonneg_left (mol2D_unit_le _) (by positivity)
    _ = 7 / (Real.pi * r ^ 2) := by ring

theorem mol2D_zero_of_normSq_ge {r : ℝ} (hr : 0 < r) {x : Fin 2 → ℝ}
    (hx : r ^ 2 ≤ x 0 ^ 2 + x 1 ^ 2) : mol2D r x = 0 := by
  unfold mol2D
  have h1 : 1 ≤ (x 0 / r) ^ 2 + (x 1 / r) ^ 2 := by
    rw [div_pow, div_pow, ← add_div, one_le_div (sq_pos_of_pos hr)]; exact hx
  rw [mol2D_unit_zero_of_normSq_ge_one h1, mul_zero]

theorem mol2D_continuous (r : ℝ) : Continuous (mol2D r) :=
  continuous_const.mul (mol2D_unit_continuous.comp
    (continuous_pi fun a : Fin 2 => (continuous_apply a : Continuous fun x : Fin 2 → ℝ => x a).div_const r))

theorem integral_mol2D_unit : ∫ x : Fin 2 → ℝ, mol2D_unit x = 1 := by
  let g : ℝ × ℝ → ℝ := fun p => (7 / Real.pi) * (max (1 - (p.1 ^ 2 + p.2 ^ 2)) 0) ^ 6
  have hcomp : ∫ x : Fin 2 → ℝ, mol2D_unit x = ∫ x : Fin 2 → ℝ, g (fin2EquivProd x) := rfl
  rw [hcomp, fin2EquivProd_measurePreserving.integral_comp' (g := g), ← integral_comp_polarCoord_symm g]
  have hrad : ∀ p : ℝ × ℝ, p ∈ polarCoord.target →
      p.1 • g (polarCoord.symm p) = (7 / Real.pi) * (p.1 * (max (1 - p.1 ^ 2) 0) ^ 6) := by
    intro p _
    simp only [g, polarCoord_symm_apply, smul_eq_mul]
    have htrig : (p.1 * Real.cos p.2) ^ 2 + (p.1 * Real.sin p.2) ^ 2 = p.1 ^ 2 := by
      calc (p.1 * Real.cos p.2) ^ 2 + (p.1 * Real.sin p.2) ^ 2
          = p.1 ^ 2 * (Real.cos p.2 ^ 2 + Real.sin p.2 ^ 2) := by ring
        _ = p.1 ^ 2 := by rw [Real.cos_sq_add_sin_sq, mul_one]
    rw [htrig]; ring
  rw [setIntegral_congr_fun polarCoord.open_target.measurableSet hrad]
  have htarget : polarCoord.target = Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi := rfl
  rw [htarget]
  have hθ : ∫ _θ in Set.Ioo (-Real.pi) Real.pi, (1 : ℝ) = 2 * Real.pi := by
    rw [setIntegral_const, Measure.real, Real.volume_Ioo,
      ENNReal.toReal_ofReal (by linarith [Real.pi_pos]), smul_eq_mul, mul_one]; ring
  have hmul_form : ∫ p in Set.Ioi (0 : ℝ) ×ˢ Set.Ioo (-Real.pi) Real.pi,
      (7 / Real.pi) * (p.1 * (max (1 - p.1 ^ 2) 0) ^ 6) =
      (∫ r in Set.Ioi (0 : ℝ), (7 / Real.pi) * (r * (max (1 - r ^ 2) 0) ^ 6)) *
        (∫ _θ in Set.Ioo (-Real.pi) Real.pi, (1 : ℝ)) := by
    rw [Measure.volume_eq_prod]
    have hpm := setIntegral_prod_mul (μ := (volume : Measure ℝ)) (ν := (volume : Measure ℝ))
      (f := fun r : ℝ => (7 / Real.pi) * (r * (max (1 - r ^ 2) 0) ^ 6))
      (g := fun _ : ℝ => (1 : ℝ)) (Set.Ioi (0 : ℝ)) (Set.Ioo (-Real.pi) Real.pi)
    simpa only [mul_one] using hpm
  have hIoi : ∫ r in Set.Ioi (0 : ℝ), (7 / Real.pi) * (r * (max (1 - r ^ 2) 0) ^ 6) =
      (7 / Real.pi) * (1 / 14 : ℝ) := by
    rw [integral_const_mul]; congr 1
    have hsplit : ∫ r in Set.Ioi (0 : ℝ), r * (max (1 - r ^ 2) 0) ^ 6 =
        ∫ r in Set.Ioc (0 : ℝ) 1, r * (max (1 - r ^ 2) 0) ^ 6 := by
      rw [← integral_indicator measurableSet_Ioi, ← integral_indicator measurableSet_Ioc]
      congr 1; funext r
      by_cases h1 : r ∈ Set.Ioc (0 : ℝ) 1
      · rw [Set.indicator_of_mem h1.1, Set.indicator_of_mem h1]
      · rw [Set.indicator_of_notMem h1]
        by_cases h0 : r ∈ Set.Ioi (0 : ℝ)
        · rw [Set.indicator_of_mem h0]
          have hgt1 : 1 < r := by
            simp only [Set.mem_Ioc, not_and_or, not_le] at h1
            rcases h1 with h | h
            · linarith [Set.mem_Ioi.mp h0]
            · exact h
          rw [max_eq_right (by nlinarith), zero_pow (by norm_num), mul_zero]
        · rw [Set.indicator_of_notMem h0]
    rw [hsplit, ← intervalIntegral.integral_of_le zero_le_one]
    have hcongr : ∫ r in (0 : ℝ)..1, r * (max (1 - r ^ 2) 0) ^ 6 =
        ∫ r in (0 : ℝ)..1, r * (1 - r ^ 2) ^ 6 :=
      intervalIntegral.integral_congr fun r hr => by
        rw [Set.uIcc_of_le zero_le_one] at hr; rw [max_eq_left (by nlinarith [hr.1, hr.2])]
    rw [hcongr]
    let F : ℝ → ℝ := fun r => -(1 / 14 : ℝ) * (1 - r ^ 2) ^ 7
    have hF : ∀ r ∈ Set.uIcc (0 : ℝ) 1, HasDerivAt F (r * (1 - r ^ 2) ^ 6) r := fun r _ => by
      have h1 : HasDerivAt (fun s : ℝ => 1 - s ^ 2) (-2 * r) r := by
        have := (hasDerivAt_const r (1 : ℝ)).sub (hasDerivAt_pow 2 r); convert this using 1; ring
      have h2 := ((hasDerivAt_pow 7 (1 - r ^ 2)).comp r h1).const_mul (-(1 / 14 : ℝ))
      refine h2.congr_deriv ?_; norm_num; ring
    rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hF
      ((continuous_id.mul ((continuous_const.sub (continuous_pow 2)).pow 6)).intervalIntegrable _ _)]
    dsimp only [F]; norm_num
  rw [hmul_form, hIoi, hθ]
  calc (7 / Real.pi) * (1 / 14 : ℝ) * (2 * Real.pi) = (7 * 2 / 14 : ℝ) * (Real.pi / Real.pi) := by ring
    _ = 1 := by rw [div_self Real.pi_pos.ne']; norm_num

private theorem integral_comp_div_pos {r : ℝ} (hr : 0 < r) (f : ℝ → ℝ) :
    ∫ x : ℝ, f (x / r) = r * ∫ u : ℝ, f u := by
  let e : ℝ ≃ₗ[ℝ] ℝ := LinearEquiv.smulOfNeZero ℝ ℝ (r⁻¹) (inv_ne_zero hr.ne')
  let em : ℝ ≃ᵐ ℝ := e.toContinuousLinearEquiv.toHomeomorph.toMeasurableEquiv
  have hmap : Measure.map em volume = ENNReal.ofReal r • volume := by
    refine Measure.ext fun s hs => ?_
    have hmeas : Measurable e := e.toContinuousLinearEquiv.continuous.measurable
    change Measure.map e volume s = ENNReal.ofReal r * volume s
    rw [Measure.map_apply hmeas hs, Measure.addHaar_preimage_linearEquiv]
    have hsymm : e.symm.toLinearMap = r • LinearMap.id := by
      ext; change (r⁻¹)⁻¹ * (1 : ℝ) = r * 1; rw [inv_inv]
    rw [hsymm, LinearMap.det_smul, LinearMap.det_id, Module.finrank_self, pow_one, mul_one,
      abs_of_pos hr]
  have hcomp : ∫ x : ℝ, f (x / r) = ∫ x : ℝ, f (em x) := by
    congr 1; funext x; change f (x / r) = f (r⁻¹ * x); rw [div_eq_inv_mul]
  rw [hcomp, ← em.measurableEmbedding.integral_map, hmap, integral_smul_measure,
    ENNReal.toReal_ofReal hr.le, smul_eq_mul]

theorem integral_mol2D {r : ℝ} (hr : 0 < r) : ∫ x : Fin 2 → ℝ, mol2D r x = 1 := by
  unfold mol2D; rw [integral_const_mul]
  let g : ℝ × ℝ → ℝ := fun p => mol2D_unit (vec2 p.1 p.2)
  have h1 : ∫ x : Fin 2 → ℝ, mol2D_unit (fun a => x a / r) =
      ∫ x : Fin 2 → ℝ, g ((fin2EquivProd x).1 / r, (fin2EquivProd x).2 / r) := by
    refine integral_congr_ae (Eventually.of_forall fun x => ?_)
    dsimp only [g, fin2EquivProd, MeasurableEquiv.finTwoArrow]
    congr 1; ext a; fin_cases a <;> rfl
  rw [h1, fin2EquivProd_measurePreserving.integral_comp' (g := fun p : ℝ × ℝ => g (p.1 / r, p.2 / r))]
  have hint_g : Integrable (fun p : ℝ × ℝ => g (p.1 / r, p.2 / r)) volume := by
    have hcont : Continuous (fun p : ℝ × ℝ => g (p.1 / r, p.2 / r)) :=
      mol2D_unit_continuous.comp (continuous_pi fun a => by
        fin_cases a; exact continuous_fst.div_const r; exact continuous_snd.div_const r)
    refine hcont.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      ((isCompact_Icc (a := -r) (b := r)).prod (isCompact_Icc (a := -r) (b := r))) fun p hp => ?_)
    by_contra hnot; apply hp
    have hge : 1 ≤ (p.1 / r) ^ 2 + (p.2 / r) ^ 2 := by
      simp only [Set.mem_prod, Set.mem_Icc, not_and_or, not_le] at hnot
      rw [div_pow, div_pow, ← add_div, one_le_div (sq_pos_of_pos hr)]
      rcases hnot with (h | h) | (h | h) <;> nlinarith
    exact mol2D_unit_zero_of_normSq_ge_one hge
  rw [Measure.volume_eq_prod, integral_prod _ hint_g]
  have hinner : ∀ x : ℝ, ∫ y : ℝ, g (x / r, y / r) = r * ∫ v : ℝ, g (x / r, v) := fun x =>
    integral_comp_div_pos hr (fun v => g (x / r, v))
  simp_rw [hinner, integral_const_mul]
  have houter : ∫ x : ℝ, ∫ v : ℝ, g (x / r, v) = r * ∫ u : ℝ, ∫ v : ℝ, g (u, v) :=
    integral_comp_div_pos hr (fun u => ∫ v : ℝ, g (u, v))
  rw [houter]
  have hint_g1 : Integrable g volume := by
    have hcont : Continuous g := mol2D_unit_continuous.comp (continuous_pi fun a => by
      fin_cases a; exact continuous_fst; exact continuous_snd)
    refine hcont.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      ((isCompact_Icc (a := -(1 : ℝ)) (b := 1)).prod (isCompact_Icc (a := -(1 : ℝ)) (b := 1))) fun p hp => ?_)
    by_contra hnot; apply hp
    have hge : 1 ≤ p.1 ^ 2 + p.2 ^ 2 := by
      simp only [Set.mem_prod, Set.mem_Icc, not_and_or, not_le] at hnot
      rcases hnot with (h | h) | (h | h) <;> nlinarith
    exact mol2D_unit_zero_of_normSq_ge_one hge
  rw [← integral_prod g hint_g1, ← Measure.volume_eq_prod]
  have hback : ∫ p : ℝ × ℝ, g p = ∫ x : Fin 2 → ℝ, mol2D_unit x := by
    rw [← fin2EquivProd_measurePreserving.integral_comp']
    refine integral_congr_ae (Eventually.of_forall fun x => ?_)
    dsimp only [g, Function.comp_apply, fin2EquivProd, MeasurableEquiv.finTwoArrow]
    congr 1; ext a; fin_cases a <;> rfl
  rw [hback, integral_mol2D_unit]
  calc (1 / r ^ 2) * (r * (r * 1)) = r ^ 2 / r ^ 2 := by ring
    _ = 1 := div_self (sq_pos_of_pos hr).ne'

/-- Partial derivatives of `mol2D_unit` up to order 3. -/
def mol2D_unit_d1 (a : Fin 2) (x : Fin 2 → ℝ) : ℝ :=
  -(84 / Real.pi) * x a * (max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0) ^ 5

def mol2D_unit_d2 (a b : Fin 2) (x : Fin 2 → ℝ) : ℝ :=
  let u := max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0
  (840 / Real.pi) * x a * x b * u ^ 4 - if a = b then (84 / Real.pi) * u ^ 5 else 0

def mol2D_unit_d3 (a b c : Fin 2) (x : Fin 2 → ℝ) : ℝ :=
  let u := max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0;
  -(6720 / Real.pi) * x a * x b * x c * u ^ 3 +
    (if a = c then (840 / Real.pi) * x b * u ^ 4 else 0) +
    (if b = c then (840 / Real.pi) * x a * u ^ 4 else 0) +
    (if a = b then (840 / Real.pi) * x c * u ^ 4 else 0)

/-- Scaled partial derivatives of `mol2D r` up to order 3. -/
def mol2D_d1 (r : ℝ) (a : Fin 2) (x : Fin 2 → ℝ) : ℝ :=
  (1 / r ^ 3) * mol2D_unit_d1 a (fun i => x i / r)

def mol2D_d2 (r : ℝ) (a b : Fin 2) (x : Fin 2 → ℝ) : ℝ :=
  (1 / r ^ 4) * mol2D_unit_d2 a b (fun i => x i / r)

def mol2D_d3 (r : ℝ) (a b c : Fin 2) (x : Fin 2 → ℝ) : ℝ :=
  (1 / r ^ 5) * mol2D_unit_d3 a b c (fun i => x i / r)

/-- Explicit rational `L^1` derivative constants for `mol2D_unit`. -/
def K1_mol2D : ℝ := 84
def K2_mol2D : ℝ := 924
def K3_mol2D : ℝ := 9240

private theorem oneSubNormSq_hasDerivAt (a : Fin 2) (x : Fin 2 → ℝ) :
    HasDerivAt (fun s : ℝ => 1 - ((x + s • stdBasis2 a) 0 ^ 2 + (x + s • stdBasis2 a) 1 ^ 2))
      (-2 * x a) 0 := by
  have hcoord : ∀ b : Fin 2, HasDerivAt (fun s : ℝ => (x + s • stdBasis2 a) b)
      (if b = a then 1 else 0) 0 := fun b => by
    have hfun : (fun s : ℝ => (x + s • stdBasis2 a) b) = fun s => x b + s * (if b = a then 1 else 0) := by
      funext s; simp [stdBasis2]
    rw [hfun]
    have hd : HasDerivAt (fun s : ℝ => x b + s * (if b = a then (1 : ℝ) else 0)) (1 * (if b = a then 1 else 0)) 0 :=
      ((hasDerivAt_id (0 : ℝ)).mul_const _).const_add (x b)
    exact hd.congr_deriv (one_mul _)
  have hsum := ((hcoord 0).pow 2 |>.add ((hcoord 1).pow 2)).const_sub (1 : ℝ)
  refine hsum.congr_deriv ?_
  fin_cases a <;> simp

theorem mol2D_unit_hasDerivAt_axis (a : Fin 2) (x : Fin 2 → ℝ) :
    HasDerivAt (fun s : ℝ => mol2D_unit (x + s • stdBasis2 a)) (mol2D_unit_d1 a x) 0 := by
  have hu := oneSubNormSq_hasDerivAt a x
  have h0eq : (x + (0 : ℝ) • stdBasis2 a) 0 ^ 2 + (x + (0 : ℝ) • stdBasis2 a) 1 ^ 2 = x 0 ^ 2 + x 1 ^ 2 := by simp
  have hmul := ((posPart_pow_hasDerivAt (by norm_num : 2 ≤ 6) _).comp (0 : ℝ) hu).const_mul (7 / Real.pi)
  rw [h0eq] at hmul
  refine hmul.congr_deriv ?_
  unfold mol2D_unit_d1; norm_num; ring

theorem mol2D_unit_d1_hasDerivAt_axis (a b : Fin 2) (x : Fin 2 → ℝ) :
    HasDerivAt (fun s : ℝ => mol2D_unit_d1 a (x + s • stdBasis2 b)) (mol2D_unit_d2 a b x) 0 := by
  have hu := oneSubNormSq_hasDerivAt b x
  have h0eq : (x + (0 : ℝ) • stdBasis2 b) 0 ^ 2 + (x + (0 : ℝ) • stdBasis2 b) 1 ^ 2 = x 0 ^ 2 + x 1 ^ 2 := by simp
  have hpow := (posPart_pow_hasDerivAt (by norm_num : 2 ≤ 5) _).comp (0 : ℝ) hu
  rw [h0eq] at hpow
  have hxa : HasDerivAt (fun s : ℝ => (x + s • stdBasis2 b) a) (if a = b then 1 else 0) 0 := by
    have hfun : (fun s : ℝ => (x + s • stdBasis2 b) a) = fun s => x a + s * (if a = b then 1 else 0) := by
      funext s; simp [stdBasis2]
    rw [hfun]
    have hd : HasDerivAt (fun s : ℝ => x a + s * (if a = b then (1 : ℝ) else 0)) (1 * (if a = b then 1 else 0)) 0 :=
      ((hasDerivAt_id (0 : ℝ)).mul_const _).const_add (x a)
    exact hd.congr_deriv (one_mul _)
  have hprod := (hxa.const_mul (-(84 / Real.pi))).mul hpow
  refine hprod.congr_deriv ?_
  unfold mol2D_unit_d2
  simp only [Function.comp_apply, zero_smul, add_zero, Nat.cast_ofNat]
  by_cases hab : a = b <;> simp [hab] <;> ring

theorem mol2D_unit_d2_hasDerivAt_axis (a b c : Fin 2) (x : Fin 2 → ℝ) :
    HasDerivAt (fun s : ℝ => mol2D_unit_d2 a b (x + s • stdBasis2 c)) (mol2D_unit_d3 a b c x) 0 := by
  have hu := oneSubNormSq_hasDerivAt c x
  have h0eq : (x + (0 : ℝ) • stdBasis2 c) 0 ^ 2 + (x + (0 : ℝ) • stdBasis2 c) 1 ^ 2 = x 0 ^ 2 + x 1 ^ 2 := by simp
  have hpow4 := (posPart_pow_hasDerivAt (by norm_num : 2 ≤ 4) _).comp (0 : ℝ) hu
  have hpow5 := (posPart_pow_hasDerivAt (by norm_num : 2 ≤ 5) _).comp (0 : ℝ) hu
  rw [h0eq] at hpow4 hpow5
  have hxc : ∀ i : Fin 2, HasDerivAt (fun s : ℝ => (x + s • stdBasis2 c) i) (if i = c then 1 else 0) 0 := fun i => by
    have hfun : (fun s : ℝ => (x + s • stdBasis2 c) i) = fun s => x i + s * (if i = c then 1 else 0) := by
      funext s; simp [stdBasis2]
    rw [hfun]
    have hd : HasDerivAt (fun s : ℝ => x i + s * (if i = c then (1 : ℝ) else 0)) (1 * (if i = c then 1 else 0)) 0 :=
      ((hasDerivAt_id (0 : ℝ)).mul_const _).const_add (x i)
    exact hd.congr_deriv (one_mul _)
  have ht1 := (((hxc a).const_mul (840 / Real.pi)).mul (hxc b)).mul hpow4
  have ht2 : HasDerivAt (fun s : ℝ => if a = b then (84 / Real.pi) *
      (max (1 - ((x + s • stdBasis2 c) 0 ^ 2 + (x + s • stdBasis2 c) 1 ^ 2)) 0) ^ 5 else 0)
      (if a = b then (84 / Real.pi) * (((5 : ℕ) : ℝ) * (max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0) ^ (5 - 1) * (-2 * x c)) else 0) 0 := by
    by_cases hab : a = b
    · simp only [hab, ↓reduceIte]; exact hpow5.const_mul (84 / Real.pi)
    · simp only [hab, ↓reduceIte]; exact hasDerivAt_const 0 0
  have hsub := ht1.sub ht2
  refine hsub.congr_deriv ?_
  unfold mol2D_unit_d3
  simp only [Pi.mul_apply, Function.comp_apply, zero_smul, add_zero, Nat.cast_ofNat]
  fin_cases a <;> fin_cases b <;> fin_cases c <;> simp <;> ring

theorem volume_closedBall2_one : volume (closedBall2 0 1) = ENNReal.ofReal Real.pi := by
  let s : Set (ℝ × ℝ) := {p | p.1 ^ 2 + p.2 ^ 2 ≤ 1}
  have hs_meas : MeasurableSet s :=
    (isClosed_le ((continuous_fst.pow 2).add (continuous_snd.pow 2)) continuous_const).measurableSet
  have hpre : fin2EquivProd ⁻¹' s = closedBall2 0 1 := by
    ext x; simp [s, closedBall2, normSq2, fin2EquivProd]
  rw [← hpre, fin2EquivProd_measurePreserving.measure_preimage hs_meas.nullMeasurableSet]
  have hind : volume s = ∫⁻ p : ℝ × ℝ, s.indicator (fun _ => (1 : ℝ≥0∞)) p := by
    rw [lintegral_indicator hs_meas, lintegral_one, Measure.restrict_apply_univ]
  rw [hind, ← lintegral_comp_polarCoord_symm (s.indicator (fun _ => (1 : ℝ≥0∞)))]
  have hpt_ioc : ∀ p : ℝ × ℝ, p ∈ polarCoord.target →
      ENNReal.ofReal p.1 • s.indicator (fun _ => (1 : ℝ≥0∞)) (polarCoord.symm p) =
        (Set.Ioc (0 : ℝ) 1 ×ˢ Set.Ioo (-Real.pi) Real.pi).indicator (fun q => ENNReal.ofReal q.1) p := by
    intro p hp
    have hp1 : 0 < p.1 := hp.1
    have hp2 : p.2 ∈ Set.Ioo (-Real.pi) Real.pi := hp.2
    have hsq : (p.1 * Real.cos p.2) ^ 2 + (p.1 * Real.sin p.2) ^ 2 = p.1 ^ 2 := by
      have hsc := Real.cos_sq_add_sin_sq p.2; nlinarith
    by_cases hr : p.1 ≤ 1
    · have hm1 : polarCoord.symm p ∈ s := by
        simp only [s, Set.mem_ofPred_eq, polarCoord_symm_apply, hsq]; nlinarith
      have hm2 : p ∈ Set.Ioc (0 : ℝ) 1 ×ˢ Set.Ioo (-Real.pi) Real.pi := ⟨⟨hp1, hr⟩, hp2⟩
      rw [Set.indicator_of_mem hm1, Set.indicator_of_mem hm2]; simp
    · have hm1 : polarCoord.symm p ∉ s := by
        simp only [s, Set.mem_ofPred_eq, polarCoord_symm_apply, hsq, not_le]; nlinarith
      have hm2 : p ∉ Set.Ioc (0 : ℝ) 1 ×ˢ Set.Ioo (-Real.pi) Real.pi := fun h => hr h.1.2
      rw [Set.indicator_of_notMem hm1, Set.indicator_of_notMem hm2]; simp
  rw [setLIntegral_congr_fun polarCoord.open_target.measurableSet hpt_ioc,
    lintegral_indicator (measurableSet_Ioc.prod measurableSet_Ioo),
    Measure.restrict_restrict (measurableSet_Ioc.prod measurableSet_Ioo),
    Set.inter_eq_left.mpr (show Set.Ioc (0 : ℝ) 1 ×ˢ Set.Ioo (-Real.pi) Real.pi ⊆ polarCoord.target from fun p hp => ⟨hp.1.1, hp.2⟩),
    Measure.volume_eq_prod]
  have hprod_eq : (∫⁻ p in Set.Ioc (0 : ℝ) 1 ×ˢ Set.Ioo (-Real.pi) Real.pi, ENNReal.ofReal p.1 ∂(volume.prod volume)) =
      (∫⁻ r in Set.Ioc (0 : ℝ) 1, ENNReal.ofReal r) * (∫⁻ _θ in Set.Ioo (-Real.pi) Real.pi, (1 : ℝ≥0∞)) := by
    rw [← Measure.prod_restrict]
    simpa [mul_one] using lintegral_prod_mul (μ := volume.restrict (Set.Ioc (0 : ℝ) 1))
      (ν := volume.restrict (Set.Ioo (-Real.pi) Real.pi))
      (f := fun r : ℝ => ENNReal.ofReal r) (g := fun _ : ℝ => (1 : ℝ≥0∞))
      ENNReal.measurable_ofReal.aemeasurable aemeasurable_const
  have h1 : ∫⁻ _θ in Set.Ioo (-Real.pi) Real.pi, (1 : ℝ≥0∞) = ENNReal.ofReal (2 * Real.pi) := by
    rw [setLIntegral_one, Real.volume_Ioo]; congr 1; ring
  have h2 : ∫⁻ r in Set.Ioc (0 : ℝ) 1, ENNReal.ofReal r = ENNReal.ofReal (1 / 2 : ℝ) := by
    have hint_r : IntegrableOn (fun r : ℝ => r) (Set.Ioc (0 : ℝ) 1) volume :=
      (continuous_id.intervalIntegrable 0 1).1
    have hnn : 0 ≤ᵐ[volume.restrict (Set.Ioc (0 : ℝ) 1)] (fun r : ℝ => r) :=
      (ae_restrict_iff' measurableSet_Ioc).mpr (Eventually.of_forall fun r hr => hr.1.le)
    rw [← ofReal_integral_eq_lintegral_ofReal hint_r hnn,
      ← intervalIntegral.integral_of_le zero_le_one]
    have hF : ∀ r ∈ Set.uIcc (0 : ℝ) 1, HasDerivAt (fun t : ℝ => t ^ 2 / 2) r r := fun r _ => by
      have := (hasDerivAt_pow 2 r).div_const 2; convert this using 1; ring
    rw [intervalIntegral.integral_eq_sub_of_hasDerivAt hF (continuous_id.intervalIntegrable 0 1)]; norm_num
  rw [hprod_eq, h1, h2, ← ENNReal.ofReal_mul (by norm_num : (0 : ℝ) ≤ 1 / 2),
    show (1 / 2 : ℝ) * (2 * Real.pi) = Real.pi by ring]

theorem integral_abs_le_of_ball1_bound {f : (Fin 2 → ℝ) → ℝ} (hf_cont : Continuous f) {M : ℝ} (_hM : 0 ≤ M)
    (hsupp : ∀ x : Fin 2 → ℝ, 1 ≤ x 0 ^ 2 + x 1 ^ 2 → f x = 0)
    (hbd : ∀ x : Fin 2 → ℝ, |f x| ≤ M / Real.pi) :
    Integrable f volume ∧ ∫ x : Fin 2 → ℝ, |f x| ≤ M := by
  have hball_meas : MeasurableSet (closedBall2 0 1) :=
    (isClosed_le (((continuous_apply 0).sub continuous_const).pow 2 |>.add
      (((continuous_apply 1).sub continuous_const).pow 2)) continuous_const).measurableSet
  have hf_int : Integrable f volume := by
    refine hf_cont.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_univ_pi fun _ => isCompact_Icc (a := -(1 : ℝ)) (b := 1)) fun x hx => ?_)
    by_contra hnot; apply hx
    simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hnot
    rcases hnot with ⟨a, h1 | h2⟩ <;> fin_cases a
    · exact hsupp x (by change x 0 < -1 at h1; nlinarith)
    · exact hsupp x (by change x 1 < -1 at h1; nlinarith)
    · exact hsupp x (by change 1 < x 0 at h2; nlinarith)
    · exact hsupp x (by change 1 < x 1 at h2; nlinarith)
  refine ⟨hf_int, ?_⟩
  have heq : ∫ x : Fin 2 → ℝ, |f x| = ∫ x in closedBall2 0 1, |f x| := by
    rw [← integral_indicator hball_meas]
    refine integral_congr_ae (Eventually.of_forall fun x => ?_)
    by_cases hx : x ∈ closedBall2 0 1
    · rw [Set.indicator_of_mem hx]
    · rw [Set.indicator_of_notMem hx]
      have hgt : 1 < x 0 ^ 2 + x 1 ^ 2 := by
        simp only [closedBall2, normSq2, Set.mem_ofPred_eq, Pi.sub_apply, Pi.zero_apply, sub_zero,
          one_pow, not_le] at hx; exact hx
      dsimp only; rw [hsupp x hgt.le, abs_zero]
  rw [heq]
  have hmono : ∫ x in closedBall2 0 1, |f x| ≤ ∫ _x in closedBall2 0 1, (M / Real.pi) :=
    setIntegral_mono_on hf_int.abs.integrableOn
      (integrableOn_const (by rw [volume_closedBall2_one]; exact ENNReal.ofReal_ne_top))
      hball_meas fun x _ => hbd x
  rw [setIntegral_const, Measure.real, volume_closedBall2_one, ENNReal.toReal_ofReal Real.pi_pos.le,
    smul_eq_mul] at hmono
  calc ∫ x in closedBall2 0 1, |f x| ≤ Real.pi * (M / Real.pi) := hmono
    _ = M := mul_div_cancel₀ M Real.pi_pos.ne'

theorem mol2D_unit_d1_bounds (a : Fin 2) :
    Continuous (mol2D_unit_d1 a) ∧
    (∀ x, |mol2D_unit_d1 a x| ≤ K1_mol2D / Real.pi) ∧
    Integrable (mol2D_unit_d1 a) volume ∧
    ∫ x : Fin 2 → ℝ, |mol2D_unit_d1 a x| ≤ K1_mol2D := by
  have hbd : ∀ x : Fin 2 → ℝ, |mol2D_unit_d1 a x| ≤ K1_mol2D / Real.pi := fun x => by
    unfold mol2D_unit_d1 K1_mol2D
    by_cases hx : x 0 ^ 2 + x 1 ^ 2 ≤ 1
    · have hxa : |x a| ≤ 1 := by
        have hsq : (x a) ^ 2 ≤ 1 := by fin_cases a; (change x 0 ^ 2 ≤ 1; nlinarith); (change x 1 ^ 2 ≤ 1; nlinarith)
        rw [← sq_abs] at hsq; nlinarith [abs_nonneg (x a)]
      have hu0 : 0 ≤ max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0 := le_max_right _ _
      have hu5 : (max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0) ^ 5 ≤ 1 :=
        (pow_le_pow_left₀ hu0 (max_le (by nlinarith) zero_le_one) 5).trans (by norm_num)
      rw [abs_mul, abs_mul, abs_neg, abs_of_pos (div_pos (by norm_num) Real.pi_pos),
        abs_of_nonneg (pow_nonneg hu0 5)]
      nlinarith [mul_le_mul hxa hu5 (pow_nonneg hu0 5) zero_le_one, div_pos (by norm_num : (0 : ℝ) < 84) Real.pi_pos]
    · push Not at hx
      rw [max_eq_right (by linarith), zero_pow (by norm_num), mul_zero, abs_zero]
      exact div_nonneg (by norm_num) Real.pi_pos.le
  have hcont : Continuous (mol2D_unit_d1 a) := by
    unfold mol2D_unit_d1
    exact (continuous_const.mul (continuous_apply a)).mul
      (((continuous_const.sub (((continuous_apply 0).pow 2).add ((continuous_apply 1).pow 2))).max
        continuous_const).pow 5)
  have hsupp : ∀ x : Fin 2 → ℝ, 1 ≤ x 0 ^ 2 + x 1 ^ 2 → mol2D_unit_d1 a x = 0 := fun x hx => by
    unfold mol2D_unit_d1; rw [max_eq_right (by linarith), zero_pow (by norm_num), mul_zero]
  rcases integral_abs_le_of_ball1_bound hcont (by unfold K1_mol2D; norm_num) hsupp hbd with ⟨hi, hl1⟩
  exact ⟨hcont, hbd, hi, hl1⟩

theorem mol2D_unit_d2_bounds (a b : Fin 2) :
    Continuous (mol2D_unit_d2 a b) ∧
    (∀ x, |mol2D_unit_d2 a b x| ≤ K2_mol2D / Real.pi) ∧
    Integrable (mol2D_unit_d2 a b) volume ∧
    ∫ x : Fin 2 → ℝ, |mol2D_unit_d2 a b x| ≤ K2_mol2D := by
  have hbd : ∀ x : Fin 2 → ℝ, |mol2D_unit_d2 a b x| ≤ K2_mol2D / Real.pi := fun x => by
    unfold mol2D_unit_d2 K2_mol2D
    by_cases hx : x 0 ^ 2 + x 1 ^ 2 ≤ 1
    · have hxi : ∀ i : Fin 2, |x i| ≤ 1 := fun i => by
        have hsq : (x i) ^ 2 ≤ 1 := by fin_cases i; (change x 0 ^ 2 ≤ 1; nlinarith); (change x 1 ^ 2 ≤ 1; nlinarith)
        rw [← sq_abs] at hsq; nlinarith [abs_nonneg (x i)]
      set u := max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0
      have hu0 : 0 ≤ u := le_max_right _ _
      have hu4 : u ^ 4 ≤ 1 := (pow_le_pow_left₀ hu0 (max_le (by nlinarith) zero_le_one) 4).trans (by norm_num)
      have hu5 : u ^ 5 ≤ 1 := (pow_le_pow_left₀ hu0 (max_le (by nlinarith) zero_le_one) 5).trans (by norm_num)
      have hpi := Real.pi_pos
      have ht1 : |(840 / Real.pi) * x a * x b * u ^ 4| ≤ 840 / Real.pi := by
        rw [abs_mul, abs_mul, abs_mul, abs_of_pos (div_pos (by norm_num) hpi), abs_of_nonneg (pow_nonneg hu0 4)]
        have hp1 : |x a| * |x b| ≤ 1 := by nlinarith [hxi a, hxi b, abs_nonneg (x a), abs_nonneg (x b)]
        have hp2 : |x a| * |x b| * u ^ 4 ≤ 1 := by nlinarith [pow_nonneg hu0 4]
        nlinarith [div_pos (by norm_num : (0 : ℝ) < 840) hpi]
      have ht2 : |if a = b then (84 / Real.pi) * u ^ 5 else 0| ≤ 84 / Real.pi := by
        split_ifs
        · rw [abs_mul, abs_of_pos (div_pos (by norm_num) hpi), abs_of_nonneg (pow_nonneg hu0 5)]
          nlinarith [div_pos (by norm_num : (0 : ℝ) < 84) hpi]
        · rw [abs_zero]; exact div_nonneg (by norm_num) hpi.le
      calc |(840 / Real.pi) * x a * x b * u ^ 4 - if a = b then (84 / Real.pi) * u ^ 5 else 0|
          ≤ |(840 / Real.pi) * x a * x b * u ^ 4| + |if a = b then (84 / Real.pi) * u ^ 5 else 0| := abs_sub _ _
        _ ≤ 840 / Real.pi + 84 / Real.pi := add_le_add ht1 ht2
        _ = 924 / Real.pi := by ring
    · push Not at hx
      have hu0 : max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0 = 0 := max_eq_right (by linarith)
      simp only [hu0, zero_pow (by norm_num : 4 ≠ 0), zero_pow (by norm_num : 5 ≠ 0), mul_zero,
        ite_self, sub_self, abs_zero]
      exact div_nonneg (by norm_num) Real.pi_pos.le
  have hcont : Continuous (mol2D_unit_d2 a b) := by
    unfold mol2D_unit_d2
    have hu : Continuous (fun x : Fin 2 → ℝ => max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0) :=
      (continuous_const.sub (((continuous_apply 0).pow 2).add ((continuous_apply 1).pow 2))).max continuous_const
    exact (((continuous_const.mul (continuous_apply a)).mul (continuous_apply b)).mul (hu.pow 4)).sub
      (by by_cases hab : a = b <;> simp [hab]; exact continuous_const.mul (hu.pow 5); exact continuous_const)
  have hsupp : ∀ x : Fin 2 → ℝ, 1 ≤ x 0 ^ 2 + x 1 ^ 2 → mol2D_unit_d2 a b x = 0 := fun x hx => by
    unfold mol2D_unit_d2; simp [max_eq_right (by linarith : 1 - (x 0 ^ 2 + x 1 ^ 2) ≤ 0)]
  rcases integral_abs_le_of_ball1_bound hcont (by unfold K2_mol2D; norm_num) hsupp hbd with ⟨hi, hl1⟩
  exact ⟨hcont, hbd, hi, hl1⟩

theorem mol2D_unit_d3_bounds (a b c : Fin 2) :
    Continuous (mol2D_unit_d3 a b c) ∧
    (∀ x, |mol2D_unit_d3 a b c x| ≤ K3_mol2D / Real.pi) ∧
    Integrable (mol2D_unit_d3 a b c) volume ∧
    ∫ x : Fin 2 → ℝ, |mol2D_unit_d3 a b c x| ≤ K3_mol2D := by
  have hbd : ∀ x : Fin 2 → ℝ, |mol2D_unit_d3 a b c x| ≤ K3_mol2D / Real.pi := fun x => by
    unfold mol2D_unit_d3 K3_mol2D
    by_cases hx : x 0 ^ 2 + x 1 ^ 2 ≤ 1
    · have hxi : ∀ i : Fin 2, |x i| ≤ 1 := fun i => by
        have hsq : (x i) ^ 2 ≤ 1 := by fin_cases i; (change x 0 ^ 2 ≤ 1; nlinarith); (change x 1 ^ 2 ≤ 1; nlinarith)
        rw [← sq_abs] at hsq; nlinarith [abs_nonneg (x i)]
      set u := max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0
      have hu0 : 0 ≤ u := le_max_right _ _
      have hu3 : u ^ 3 ≤ 1 := (pow_le_pow_left₀ hu0 (max_le (by nlinarith) zero_le_one) 3).trans (by norm_num)
      have hu4 : u ^ 4 ≤ 1 := (pow_le_pow_left₀ hu0 (max_le (by nlinarith) zero_le_one) 4).trans (by norm_num)
      have hpi := Real.pi_pos
      have ht0 : |-(6720 / Real.pi) * x a * x b * x c * u ^ 3| ≤ 6720 / Real.pi := by
        rw [abs_mul, abs_mul, abs_mul, abs_mul, abs_neg, abs_of_pos (div_pos (by norm_num) hpi),
          abs_of_nonneg (pow_nonneg hu0 3)]
        have hp1 : |x a| * |x b| ≤ 1 := by nlinarith [hxi a, hxi b, abs_nonneg (x a), abs_nonneg (x b)]
        have hp2 : |x a| * |x b| * |x c| ≤ 1 := by nlinarith [hxi c, abs_nonneg (x c)]
        have hp3 : |x a| * |x b| * |x c| * u ^ 3 ≤ 1 := by nlinarith [pow_nonneg hu0 3]
        nlinarith [div_pos (by norm_num : (0 : ℝ) < 6720) hpi]
      have hts : ∀ (P : Prop) [Decidable P] (i : Fin 2),
          |if P then (840 / Real.pi) * x i * u ^ 4 else 0| ≤ 840 / Real.pi := fun P _ i => by
        split_ifs
        · rw [abs_mul, abs_mul, abs_of_pos (div_pos (by norm_num) hpi), abs_of_nonneg (pow_nonneg hu0 4)]
          have hp : |x i| * u ^ 4 ≤ 1 := by nlinarith [hxi i, abs_nonneg (x i), pow_nonneg hu0 4]
          nlinarith [div_pos (by norm_num : (0 : ℝ) < 840) hpi]
        · rw [abs_zero]; exact div_nonneg (by norm_num) hpi.le
      have h1 := abs_add_le (-(6720 / Real.pi) * x a * x b * x c * u ^ 3 +
          (if a = c then (840 / Real.pi) * x b * u ^ 4 else 0) +
          (if b = c then (840 / Real.pi) * x a * u ^ 4 else 0))
          (if a = b then (840 / Real.pi) * x c * u ^ 4 else 0)
      have h2 := abs_add_le (-(6720 / Real.pi) * x a * x b * x c * u ^ 3 +
          (if a = c then (840 / Real.pi) * x b * u ^ 4 else 0))
          (if b = c then (840 / Real.pi) * x a * u ^ 4 else 0)
      have h3 := abs_add_le (-(6720 / Real.pi) * x a * x b * x c * u ^ 3)
          (if a = c then (840 / Real.pi) * x b * u ^ 4 else 0)
      have hsum : 6720 / Real.pi + 840 / Real.pi + 840 / Real.pi + 840 / Real.pi = 9240 / Real.pi := by ring
      linarith [hts (a = c) b, hts (b = c) a, hts (a = b) c]
    · push Not at hx
      have hu0 : max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0 = 0 := max_eq_right (by linarith)
      simp only [hu0, zero_pow (by norm_num : 3 ≠ 0), zero_pow (by norm_num : 4 ≠ 0), mul_zero,
        ite_self, add_zero, abs_zero]
      exact div_nonneg (by norm_num) Real.pi_pos.le
  have hcont : Continuous (mol2D_unit_d3 a b c) := by
    unfold mol2D_unit_d3
    have hu : Continuous (fun x : Fin 2 → ℝ => max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0) :=
      (continuous_const.sub (((continuous_apply 0).pow 2).add ((continuous_apply 1).pow 2))).max continuous_const
    have hc_if : ∀ (P : Prop) [Decidable P] (i : Fin 2),
        Continuous (fun x : Fin 2 → ℝ => if P then (840 / Real.pi) * x i * (max (1 - (x 0 ^ 2 + x 1 ^ 2)) 0) ^ 4 else 0) := by
      intro P _ i; by_cases hP : P <;> simp [hP]
      · exact (continuous_const.mul (continuous_apply i)).mul (hu.pow 4)
      · exact continuous_const
    exact ((((((continuous_const.mul (continuous_apply a)).mul (continuous_apply b)).mul (continuous_apply c)).mul
      (hu.pow 3)).add (hc_if (a = c) b)).add (hc_if (b = c) a)).add (hc_if (a = b) c)
  have hsupp : ∀ x : Fin 2 → ℝ, 1 ≤ x 0 ^ 2 + x 1 ^ 2 → mol2D_unit_d3 a b c x = 0 := fun x hx => by
    unfold mol2D_unit_d3; simp [max_eq_right (by linarith : 1 - (x 0 ^ 2 + x 1 ^ 2) ≤ 0)]
  rcases integral_abs_le_of_ball1_bound hcont (by unfold K3_mol2D; norm_num) hsupp hbd with ⟨hi, hl1⟩
  exact ⟨hcont, hbd, hi, hl1⟩

theorem integral_abs_scale2D {h : (Fin 2 → ℝ) → ℝ} (hh_cont : Continuous h)
    (hsupp : ∀ x : Fin 2 → ℝ, 1 ≤ x 0 ^ 2 + x 1 ^ 2 → h x = 0) {r : ℝ} (hr : 0 < r) :
    Integrable (fun x : Fin 2 → ℝ => h (fun i => x i / r)) volume ∧
    ∫ x : Fin 2 → ℝ, |h (fun i => x i / r)| = r ^ 2 * ∫ u : Fin 2 → ℝ, |h u| := by
  let g : ℝ × ℝ → ℝ := fun p => |h (vec2 p.1 p.2)|
  have hint_g : Integrable (fun p : ℝ × ℝ => g (p.1 / r, p.2 / r)) volume := by
    have hcont : Continuous (fun p : ℝ × ℝ => g (p.1 / r, p.2 / r)) :=
      hh_cont.abs.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst.div_const r; exact continuous_snd.div_const r)
    refine hcont.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      ((isCompact_Icc (a := -r) (b := r)).prod (isCompact_Icc (a := -r) (b := r))) fun p hp => ?_)
    by_contra hnot; apply hp
    have hge : 1 ≤ (p.1 / r) ^ 2 + (p.2 / r) ^ 2 := by
      simp only [Set.mem_prod, Set.mem_Icc, not_and_or, not_le] at hnot
      rw [div_pow, div_pow, ← add_div, one_le_div (sq_pos_of_pos hr)]
      rcases hnot with (h1 | h1) | (h1 | h1) <;> nlinarith
    dsimp only [g]; rw [hsupp _ hge, abs_zero]
  have hint_g1 : Integrable g volume := by
    have hcont : Continuous g := hh_cont.abs.comp (continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd)
    refine hcont.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      ((isCompact_Icc (a := -(1 : ℝ)) (b := 1)).prod (isCompact_Icc (a := -(1 : ℝ)) (b := 1))) fun p hp => ?_)
    by_contra hnot; apply hp
    have hge : 1 ≤ p.1 ^ 2 + p.2 ^ 2 := by
      simp only [Set.mem_prod, Set.mem_Icc, not_and_or, not_le] at hnot
      rcases hnot with (h1 | h1) | (h1 | h1) <;> nlinarith
    dsimp only [g]; rw [hsupp _ hge, abs_zero]
  have hint_x : Integrable (fun x : Fin 2 → ℝ => h (fun i => x i / r)) volume := by
    have hcont : Continuous (fun x : Fin 2 → ℝ => h (fun i => x i / r)) :=
      hh_cont.comp (continuous_pi fun i : Fin 2 => (continuous_apply i : Continuous fun x : Fin 2 → ℝ => x i).div_const r)
    refine hcont.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_univ_pi fun _ => isCompact_Icc (a := -r) (b := r)) fun x hx => ?_)
    by_contra hnot; apply hx
    simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hnot
    have hge : 1 ≤ (x 0 / r) ^ 2 + (x 1 / r) ^ 2 := by
      rw [div_pow, div_pow, ← add_div, one_le_div (sq_pos_of_pos hr)]
      rcases hnot with ⟨i, h1 | h1⟩ <;> fin_cases i
      · change x 0 < -r at h1; nlinarith
      · change x 1 < -r at h1; nlinarith
      · change r < x 0 at h1; nlinarith
      · change r < x 1 at h1; nlinarith
    exact hsupp _ hge
  refine ⟨hint_x, ?_⟩
  have h1 : ∫ x : Fin 2 → ℝ, |h (fun i => x i / r)| =
      ∫ x : Fin 2 → ℝ, g ((fin2EquivProd x).1 / r, (fin2EquivProd x).2 / r) := by
    refine integral_congr_ae (Eventually.of_forall fun x => ?_)
    dsimp only [g, fin2EquivProd, MeasurableEquiv.finTwoArrow]
    congr 2; ext i; fin_cases i <;> rfl
  rw [h1, fin2EquivProd_measurePreserving.integral_comp' (g := fun p : ℝ × ℝ => g (p.1 / r, p.2 / r)),
    Measure.volume_eq_prod, integral_prod _ hint_g]
  have hinner : ∀ x : ℝ, ∫ y : ℝ, g (x / r, y / r) = r * ∫ v : ℝ, g (x / r, v) := fun x =>
    integral_comp_div_pos hr (fun v => g (x / r, v))
  simp_rw [hinner, integral_const_mul]
  have houter : ∫ x : ℝ, ∫ v : ℝ, g (x / r, v) = r * ∫ u : ℝ, ∫ v : ℝ, g (u, v) :=
    integral_comp_div_pos hr (fun u => ∫ v : ℝ, g (u, v))
  rw [houter, ← mul_assoc, ← sq, ← integral_prod g hint_g1, ← Measure.volume_eq_prod]
  congr 1; rw [← fin2EquivProd_measurePreserving.integral_comp' (g := g)]
  refine integral_congr_ae (Eventually.of_forall fun x => ?_)
  dsimp only [g, fin2EquivProd, MeasurableEquiv.finTwoArrow]
  congr 2; ext i; fin_cases i <;> rfl

theorem mol2D_hasDerivAt_axis {r : ℝ} (_hr : 0 < r) (a : Fin 2) (x : Fin 2 → ℝ) :
    HasDerivAt (fun s : ℝ => mol2D r (x + s • stdBasis2 a)) (mol2D_d1 r a x) 0 := by
  have hfn : (fun s : ℝ => mol2D r (x + s • stdBasis2 a)) =
      fun s => (1 / r ^ 2) * mol2D_unit ((fun i => x i / r) + (s / r) • stdBasis2 a) := by
    funext s; unfold mol2D; congr 2; ext i
    by_cases hi : i = a <;> simp [stdBasis2, hi, add_div]
  rw [hfn]
  have hlin : HasDerivAt (fun s : ℝ => s / r) (1 / r) (0 : ℝ) := (hasDerivAt_id (0 : ℝ)).div_const r
  have hd0 : HasDerivAt (fun s : ℝ => mol2D_unit ((fun i => x i / r) + s • stdBasis2 a))
      (mol2D_unit_d1 a (fun i => x i / r)) ((0 : ℝ) / r) := by
    rw [zero_div]; exact mol2D_unit_hasDerivAt_axis a (fun i => x i / r)
  have hcomp := hd0.comp (0 : ℝ) hlin
  have hc := hcomp.const_mul (1 / r ^ 2)
  refine hc.congr_deriv ?_; unfold mol2D_d1; ring

theorem mol2D_d1_hasDerivAt_axis {r : ℝ} (_hr : 0 < r) (a b : Fin 2) (x : Fin 2 → ℝ) :
    HasDerivAt (fun s : ℝ => mol2D_d1 r a (x + s • stdBasis2 b)) (mol2D_d2 r a b x) 0 := by
  have hfn : (fun s : ℝ => mol2D_d1 r a (x + s • stdBasis2 b)) =
      fun s => (1 / r ^ 3) * mol2D_unit_d1 a ((fun i => x i / r) + (s / r) • stdBasis2 b) := by
    funext s; unfold mol2D_d1; congr 2; ext i
    by_cases hi : i = b <;> simp [stdBasis2, hi, add_div]
  rw [hfn]
  have hlin : HasDerivAt (fun s : ℝ => s / r) (1 / r) (0 : ℝ) := (hasDerivAt_id (0 : ℝ)).div_const r
  have hd0 : HasDerivAt (fun s : ℝ => mol2D_unit_d1 a ((fun i => x i / r) + s • stdBasis2 b))
      (mol2D_unit_d2 a b (fun i => x i / r)) ((0 : ℝ) / r) := by
    rw [zero_div]; exact mol2D_unit_d1_hasDerivAt_axis a b (fun i => x i / r)
  have hcomp := hd0.comp (0 : ℝ) hlin
  have hc := hcomp.const_mul (1 / r ^ 3)
  refine hc.congr_deriv ?_; unfold mol2D_d2; ring

theorem mol2D_d2_hasDerivAt_axis {r : ℝ} (_hr : 0 < r) (a b c : Fin 2) (x : Fin 2 → ℝ) :
    HasDerivAt (fun s : ℝ => mol2D_d2 r a b (x + s • stdBasis2 c)) (mol2D_d3 r a b c x) 0 := by
  have hfn : (fun s : ℝ => mol2D_d2 r a b (x + s • stdBasis2 c)) =
      fun s => (1 / r ^ 4) * mol2D_unit_d2 a b ((fun i => x i / r) + (s / r) • stdBasis2 c) := by
    funext s; unfold mol2D_d2; congr 2; ext i
    by_cases hi : i = c <;> simp [stdBasis2, hi, add_div]
  rw [hfn]
  have hlin : HasDerivAt (fun s : ℝ => s / r) (1 / r) (0 : ℝ) := (hasDerivAt_id (0 : ℝ)).div_const r
  have hd0 : HasDerivAt (fun s : ℝ => mol2D_unit_d2 a b ((fun i => x i / r) + s • stdBasis2 c))
      (mol2D_unit_d3 a b c (fun i => x i / r)) ((0 : ℝ) / r) := by
    rw [zero_div]; exact mol2D_unit_d2_hasDerivAt_axis a b c (fun i => x i / r)
  have hcomp := hd0.comp (0 : ℝ) hlin
  have hc := hcomp.const_mul (1 / r ^ 4)
  refine hc.congr_deriv ?_; unfold mol2D_d3; ring

theorem mol2D_d1_props {r : ℝ} (hr : 0 < r) (a : Fin 2) :
    Continuous (mol2D_d1 r a) ∧
    (∀ x, r ^ 2 ≤ x 0 ^ 2 + x 1 ^ 2 → mol2D_d1 r a x = 0) ∧
    (∀ x, |mol2D_d1 r a x| ≤ K1_mol2D / (Real.pi * r ^ 3)) ∧
    Integrable (mol2D_d1 r a) volume ∧
    ∫ x : Fin 2 → ℝ, |mol2D_d1 r a x| ≤ K1_mol2D / r := by
  have hb := mol2D_unit_d1_bounds a
  have hsupp1 : ∀ x : Fin 2 → ℝ, 1 ≤ x 0 ^ 2 + x 1 ^ 2 → mol2D_unit_d1 a x = 0 := fun x hx => by
    unfold mol2D_unit_d1; rw [max_eq_right (by linarith), zero_pow (by norm_num), mul_zero]
  have hsc := integral_abs_scale2D hb.1 hsupp1 hr
  refine ⟨continuous_const.mul (hb.1.comp (continuous_pi fun i : Fin 2 => (continuous_apply i : Continuous fun x : Fin 2 → ℝ => x i).div_const r)),
    fun x hx => by
      unfold mol2D_d1
      have h1 : 1 ≤ (x 0 / r) ^ 2 + (x 1 / r) ^ 2 := by rw [div_pow, div_pow, ← add_div, one_le_div (sq_pos_of_pos hr)]; exact hx
      rw [hsupp1 _ h1, mul_zero],
    fun x => by
      unfold mol2D_d1; rw [abs_mul, abs_of_pos (by positivity : 0 < 1 / r ^ 3)]
      calc (1 / r ^ 3) * |mol2D_unit_d1 a (fun i => x i / r)| ≤ (1 / r ^ 3) * (K1_mol2D / Real.pi) :=
            mul_le_mul_of_nonneg_left (hb.2.1 _) (by positivity)
        _ = K1_mol2D / (Real.pi * r ^ 3) := by ring,
    hsc.1.const_mul _, ?_⟩
  have hpt : ∀ x : Fin 2 → ℝ, |mol2D_d1 r a x| = (1 / r ^ 3) * |mol2D_unit_d1 a (fun i => x i / r)| := fun x => by
    unfold mol2D_d1; rw [abs_mul, abs_of_pos (by positivity)]
  simp_rw [hpt, integral_const_mul, hsc.2]
  calc (1 / r ^ 3) * (r ^ 2 * ∫ u, |mol2D_unit_d1 a u|)
      ≤ (1 / r ^ 3) * (r ^ 2 * K1_mol2D) := mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hb.2.2.2 (by positivity)) (by positivity)
    _ = K1_mol2D / r := by field_simp [hr.ne']

theorem mol2D_d2_props {r : ℝ} (hr : 0 < r) (a b : Fin 2) :
    Continuous (mol2D_d2 r a b) ∧
    (∀ x, r ^ 2 ≤ x 0 ^ 2 + x 1 ^ 2 → mol2D_d2 r a b x = 0) ∧
    (∀ x, |mol2D_d2 r a b x| ≤ K2_mol2D / (Real.pi * r ^ 4)) ∧
    Integrable (mol2D_d2 r a b) volume ∧
    ∫ x : Fin 2 → ℝ, |mol2D_d2 r a b x| ≤ K2_mol2D / r ^ 2 := by
  have hb := mol2D_unit_d2_bounds a b
  have hsupp1 : ∀ x : Fin 2 → ℝ, 1 ≤ x 0 ^ 2 + x 1 ^ 2 → mol2D_unit_d2 a b x = 0 := fun x hx => by
    unfold mol2D_unit_d2; simp [max_eq_right (by linarith : 1 - (x 0 ^ 2 + x 1 ^ 2) ≤ 0)]
  have hsc := integral_abs_scale2D hb.1 hsupp1 hr
  refine ⟨continuous_const.mul (hb.1.comp (continuous_pi fun i : Fin 2 => (continuous_apply i : Continuous fun x : Fin 2 → ℝ => x i).div_const r)),
    fun x hx => by
      unfold mol2D_d2
      have h1 : 1 ≤ (x 0 / r) ^ 2 + (x 1 / r) ^ 2 := by rw [div_pow, div_pow, ← add_div, one_le_div (sq_pos_of_pos hr)]; exact hx
      rw [hsupp1 _ h1, mul_zero],
    fun x => by
      unfold mol2D_d2; rw [abs_mul, abs_of_pos (by positivity : 0 < 1 / r ^ 4)]
      calc (1 / r ^ 4) * |mol2D_unit_d2 a b (fun i => x i / r)| ≤ (1 / r ^ 4) * (K2_mol2D / Real.pi) :=
            mul_le_mul_of_nonneg_left (hb.2.1 _) (by positivity)
        _ = K2_mol2D / (Real.pi * r ^ 4) := by ring,
    hsc.1.const_mul _, ?_⟩
  have hpt : ∀ x : Fin 2 → ℝ, |mol2D_d2 r a b x| = (1 / r ^ 4) * |mol2D_unit_d2 a b (fun i => x i / r)| := fun x => by
    unfold mol2D_d2; rw [abs_mul, abs_of_pos (by positivity)]
  simp_rw [hpt, integral_const_mul, hsc.2]
  calc (1 / r ^ 4) * (r ^ 2 * ∫ u, |mol2D_unit_d2 a b u|)
      ≤ (1 / r ^ 4) * (r ^ 2 * K2_mol2D) := mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hb.2.2.2 (by positivity)) (by positivity)
    _ = K2_mol2D / r ^ 2 := by field_simp [hr.ne']

theorem mol2D_d3_props {r : ℝ} (hr : 0 < r) (a b c : Fin 2) :
    Continuous (mol2D_d3 r a b c) ∧
    (∀ x, r ^ 2 ≤ x 0 ^ 2 + x 1 ^ 2 → mol2D_d3 r a b c x = 0) ∧
    (∀ x, |mol2D_d3 r a b c x| ≤ K3_mol2D / (Real.pi * r ^ 5)) ∧
    Integrable (mol2D_d3 r a b c) volume ∧
    ∫ x : Fin 2 → ℝ, |mol2D_d3 r a b c x| ≤ K3_mol2D / r ^ 3 := by
  have hb := mol2D_unit_d3_bounds a b c
  have hsupp1 : ∀ x : Fin 2 → ℝ, 1 ≤ x 0 ^ 2 + x 1 ^ 2 → mol2D_unit_d3 a b c x = 0 := fun x hx => by
    unfold mol2D_unit_d3; simp [max_eq_right (by linarith : 1 - (x 0 ^ 2 + x 1 ^ 2) ≤ 0)]
  have hsc := integral_abs_scale2D hb.1 hsupp1 hr
  refine ⟨continuous_const.mul (hb.1.comp (continuous_pi fun i : Fin 2 => (continuous_apply i : Continuous fun x : Fin 2 → ℝ => x i).div_const r)),
    fun x hx => by
      unfold mol2D_d3
      have h1 : 1 ≤ (x 0 / r) ^ 2 + (x 1 / r) ^ 2 := by rw [div_pow, div_pow, ← add_div, one_le_div (sq_pos_of_pos hr)]; exact hx
      rw [hsupp1 _ h1, mul_zero],
    fun x => by
      unfold mol2D_d3; rw [abs_mul, abs_of_pos (by positivity : 0 < 1 / r ^ 5)]
      calc (1 / r ^ 5) * |mol2D_unit_d3 a b c (fun i => x i / r)| ≤ (1 / r ^ 5) * (K3_mol2D / Real.pi) :=
            mul_le_mul_of_nonneg_left (hb.2.1 _) (by positivity)
        _ = K3_mol2D / (Real.pi * r ^ 5) := by ring,
    hsc.1.const_mul _, ?_⟩
  have hpt : ∀ x : Fin 2 → ℝ, |mol2D_d3 r a b c x| = (1 / r ^ 5) * |mol2D_unit_d3 a b c (fun i => x i / r)| := fun x => by
    unfold mol2D_d3; rw [abs_mul, abs_of_pos (by positivity)]
  simp_rw [hpt, integral_const_mul, hsc.2]
  calc (1 / r ^ 5) * (r ^ 2 * ∫ u, |mol2D_unit_d3 a b c u|)
      ≤ (1 / r ^ 5) * (r ^ 2 * K3_mol2D) := mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hb.2.2.2 (by positivity)) (by positivity)
    _ = K3_mol2D / r ^ 3 := by field_simp [hr.ne']

/-- 2D convolution `(K * f)(x) = ∫ y : Fin 2 → ℝ, K (x - y) * f y`. -/
def conv2D (K f : (Fin 2 → ℝ) → ℝ) (x : Fin 2 → ℝ) : ℝ :=
  ∫ y : Fin 2 → ℝ, K (x - y) * f y

/-- **Quarter-Disk Lemma**: For every rotated unit square `q`, every `0 < r ≤ 1/2`, and every
`p ∈ q.closedRegion`, `(mol2D r * 1_{q.openRegion})(p) ≥ 1 / 4`. -/
theorem quarter_disk_lemma (q : UnitSquare) {r : ℝ} (hr0 : 0 < r) (hr1 : r ≤ 1 / 2)
    {p : Fin 2 → ℝ} (hp : p ∈ q.closedRegion) :
    (1 / 4 : ℝ) ≤ ∫ y in q.openRegion, mol2D r (p - y) := by
  let e := rigidEquiv q.center q.angle
  have he_mp := rigidEquiv_measurePreserving q.center q.angle
  have hchg : ∫ y in q.openRegion, mol2D r (p - y) = ∫ t in stdOpenSquare, mol2D r (p - e t) := by
    have h := he_mp.setIntegral_preimage_emb e.measurableEmbedding (fun y => mol2D r (p - y)) q.openRegion
    rw [q.preimage_openRegion] at h; exact h.symm
  rw [hchg]
  let tp : Fin 2 → ℝ := e.symm p
  have htp_mem : tp ∈ stdClosedSquare := by
    rw [← q.preimage_closedRegion]; change e tp ∈ q.closedRegion; rwa [e.apply_symm_apply]
  have hrad : ∀ t : Fin 2 → ℝ, mol2D r (p - e t) = mol2D r (tp - t) := fun t => by
    have h1 : p - e t = e tp - e t := by simp [tp]
    have hsq := rigidEquiv_preserves_normSq q.center q.angle tp t
    rw [h1]; unfold mol2D mol2D_unit
    have hdiv : ((e tp - e t) 0 / r) ^ 2 + ((e tp - e t) 1 / r) ^ 2 = ((tp - t) 0 / r) ^ 2 + ((tp - t) 1 / r) ^ 2 := by
      rw [div_pow, div_pow, div_pow, div_pow, ← add_div, ← add_div]
      congr 1
    rw [hdiv]
  simp_rw [hrad]
  let σ : Fin 2 → ℝ := fun a => if tp a ≤ 0 then -1 else 1
  have hσ_sq : ∀ a, σ a ^ 2 = 1 := fun a => by dsimp only [σ]; split_ifs <;> norm_num
  let Φ : (Fin 2 → ℝ) ≃ᵐ (Fin 2 → ℝ) :=
    { toFun := fun u a => tp a - σ a * u a
      invFun := fun t a => σ a * (tp a - t a)
      left_inv := fun u => funext fun a => by
        have h := hσ_sq a; calc σ a * (tp a - (tp a - σ a * u a)) = σ a ^ 2 * u a := by ring
          _ = u a := by rw [h, one_mul]
      right_inv := fun t => funext fun a => by
        have h := hσ_sq a; calc tp a - σ a * (σ a * (tp a - t a)) = tp a - σ a ^ 2 * (tp a - t a) := by ring
          _ = t a := by rw [h, one_mul]; ring
      measurable_toFun := Measurable.of_eval fun a => measurable_const.sub (measurable_const.mul (measurable_pi_apply a))
      measurable_invFun := Measurable.of_eval fun a => measurable_const.mul (measurable_const.sub (measurable_pi_apply a)) }
  have hneg_mp : MeasurePreserving (fun t : ℝ => -t) volume volume := by
    refine ⟨measurable_neg, Measure.ext fun s hs => ?_⟩
    rw [Measure.map_apply measurable_neg hs]
    have hpre : (fun t : ℝ => -t) ⁻¹' s = (LinearEquiv.neg ℝ : ℝ ≃ₗ[ℝ] ℝ) ⁻¹' s := rfl
    rw [hpre, Measure.addHaar_preimage_linearEquiv]
    have hdet : LinearMap.det (LinearEquiv.neg ℝ : ℝ ≃ₗ[ℝ] ℝ).symm.toLinearMap = -1 := by
      have h1 : (LinearEquiv.neg ℝ : ℝ ≃ₗ[ℝ] ℝ).symm.toLinearMap = (-1 : ℝ) • LinearMap.id := by
        ext; simp
      rw [h1, LinearMap.det_smul, LinearMap.det_id, Module.finrank_self]; norm_num
    rw [hdet]; simp
  have hΦ_mp : MeasurePreserving Φ volume volume := by
    have h1 : ∀ a : Fin 2, MeasurePreserving (fun s : ℝ => tp a - σ a * s) volume volume := fun a => by
      dsimp only [σ]
      by_cases h : tp a ≤ 0
      · simp only [h, ↓reduceIte, neg_one_mul, sub_neg_eq_add]
        exact measurePreserving_add_left (volume : Measure ℝ) (tp a)
      · simp only [h, ↓reduceIte, one_mul]
        have heq : (fun s : ℝ => tp a - s) = (fun s : ℝ => tp a + s) ∘ (fun s : ℝ => -s) := by
          funext s; simp [sub_eq_add_neg]
        rw [heq]
        exact (measurePreserving_add_left (volume : Measure ℝ) (tp a)).comp hneg_mp
    exact measurePreserving_pi (fun _ : Fin 2 => (volume : Measure ℝ)) (fun _ : Fin 2 => (volume : Measure ℝ)) h1
  let Qpp : Set (Fin 2 → ℝ) := Set.pi Set.univ fun _ : Fin 2 => Set.Ioo (0 : ℝ) r
  have hQpp_meas : MeasurableSet Qpp := MeasurableSet.univ_pi fun _ => measurableSet_Ioo
  have hsub : Φ '' Qpp ⊆ stdOpenSquare := by
    rintro _ ⟨u, hu, rfl⟩ a _
    have hta := htp_mem a (Set.mem_univ a)
    have hua := hu a (Set.mem_univ a)
    change tp a - σ a * u a ∈ Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)
    dsimp only [σ]; simp only [Set.mem_Icc] at hta; simp only [Set.mem_Ioo] at hua ⊢
    by_cases h : tp a ≤ 0 <;> simp only [h, ↓reduceIte] <;> constructor <;> linarith
  have hint_std : IntegrableOn (fun t : Fin 2 → ℝ => mol2D r (tp - t)) stdOpenSquare volume :=
    ((mol2D_continuous r).comp (continuous_const.sub continuous_id)).continuousOn.integrableOn_compact
      (isCompact_univ_pi fun _ => isCompact_Icc) |>.mono_set fun t ht a _ => Set.Ioo_subset_Icc_self (ht a (Set.mem_univ a))
  have hmono : ∫ t in Φ '' Qpp, mol2D r (tp - t) ≤ ∫ t in stdOpenSquare, mol2D r (tp - t) :=
    setIntegral_mono_set hint_std (Eventually.of_forall fun _ => mol2D_nonneg hr0 _) (Eventually.of_forall hsub)
  have hchg2 : ∫ t in Φ '' Qpp, mol2D r (tp - t) = ∫ u in Qpp, mol2D r u := by
    have h := hΦ_mp.setIntegral_preimage_emb Φ.measurableEmbedding (fun t => mol2D r (tp - t)) (Φ '' Qpp)
    rw [Φ.injective.preimage_image Qpp] at h; rw [← h]
    refine setIntegral_congr_fun hQpp_meas fun u _ => ?_
    unfold mol2D mol2D_unit
    have hsq : ∀ a : Fin 2, (tp a - Φ u a) ^ 2 = u a ^ 2 := fun a => by
      change (tp a - (tp a - σ a * u a)) ^ 2 = u a ^ 2
      rw [show (tp a - (tp a - σ a * u a)) ^ 2 = σ a ^ 2 * u a ^ 2 by ring, hσ_sq a, one_mul]
    simp only [Pi.sub_apply, div_pow, hsq 0, hsq 1]
  have hQpp_val : ∫ u in Qpp, mol2D r u = 1 / 4 := by
    let Qsgn : (Fin 2 → Bool) → Set (Fin 2 → ℝ) := fun s =>
      Set.pi Set.univ fun a => if s a then Set.Ioo (0 : ℝ) r else Set.Ioo (-r) 0
    have hQ_meas : ∀ s, MeasurableSet (Qsgn s) := fun s =>
      MeasurableSet.univ_pi fun a => by split_ifs <;> exact measurableSet_Ioo
    have hQ_eq : ∀ s : Fin 2 → Bool, ∫ u in Qsgn s, mol2D r u = ∫ u in Qpp, mol2D r u := fun s => by
      let ψ : (Fin 2 → ℝ) ≃ᵐ (Fin 2 → ℝ) :=
        { toFun := fun u a => if s a then u a else -u a
          invFun := fun u a => if s a then u a else -u a
          left_inv := fun u => funext fun a => by cases hs : s a <;> simp [hs]
          right_inv := fun u => funext fun a => by cases hs : s a <;> simp [hs]
          measurable_toFun := Measurable.of_eval fun a => by
            change Measurable fun u : Fin 2 → ℝ => if s a = true then u a else -u a
            cases s a
            · simp only [Bool.false_eq_true, ↓reduceIte]; exact (measurable_pi_apply a).neg
            · simp only [↓reduceIte]; exact measurable_pi_apply a
          measurable_invFun := Measurable.of_eval fun a => by
            change Measurable fun u : Fin 2 → ℝ => if s a = true then u a else -u a
            cases s a
            · simp only [Bool.false_eq_true, ↓reduceIte]; exact (measurable_pi_apply a).neg
            · simp only [↓reduceIte]; exact measurable_pi_apply a }
      have hψ_mp : MeasurePreserving ψ volume volume := by
        have h1 : ∀ a : Fin 2, MeasurePreserving (fun t : ℝ => if s a then t else -t) volume volume := fun a => by
          cases hs : s a
          · simp only [Bool.false_eq_true, ↓reduceIte]; exact hneg_mp
          · simp only [↓reduceIte]; exact MeasurePreserving.id (volume : Measure ℝ)
        exact measurePreserving_pi (fun _ : Fin 2 => (volume : Measure ℝ)) (fun _ : Fin 2 => (volume : Measure ℝ)) h1
      have hpre : ψ ⁻¹' Qsgn s = Qpp := by
        ext u; simp only [Set.mem_preimage, Qsgn, Qpp, Set.mem_pi, Set.mem_univ, forall_true_left]
        refine forall_congr' fun a => ?_
        change (if s a then u a else -u a) ∈ (if s a then Set.Ioo (0 : ℝ) r else Set.Ioo (-r) 0) ↔ u a ∈ Set.Ioo (0 : ℝ) r
        cases s a
        · simp only [Bool.false_eq_true, ↓reduceIte, Set.mem_Ioo]
          exact ⟨fun h => ⟨by linarith [h.2], by linarith [h.1]⟩, fun h => ⟨by linarith [h.2], by linarith [h.1]⟩⟩
        · simp only [↓reduceIte]
      have h := hψ_mp.setIntegral_preimage_emb ψ.measurableEmbedding (mol2D r) (Qsgn s)
      rw [hpre] at h; rw [← h]
      refine setIntegral_congr_fun hQpp_meas fun u _ => ?_
      unfold mol2D mol2D_unit
      have hsq : ∀ a : Fin 2, (ψ u a / r) ^ 2 = (u a / r) ^ 2 := fun a => by
        change ((if s a then u a else -u a) / r) ^ 2 = (u a / r) ^ 2
        cases s a
        · simp; ring
        · simp
      rw [hsq 0, hsq 1]
    have hdisj : Pairwise fun s1 s2 : Fin 2 → Bool => Disjoint (Qsgn s1) (Qsgn s2) := by
      intro s1 s2 hne; rw [Set.disjoint_left]; intro u hu1 hu2
      have hex : ∃ a : Fin 2, s1 a ≠ s2 a := by by_contra hall; push Not at hall; exact hne (funext hall)
      rcases hex with ⟨a, ha⟩
      have h1 := hu1 a (Set.mem_univ a); have h2 := hu2 a (Set.mem_univ a)
      cases hs1 : s1 a <;> cases hs2 : s2 a <;> simp_all [Set.mem_Ioo] <;> linarith
    have hint_mol : Integrable (mol2D r) volume := by
      refine (mol2D_continuous r).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
        (isCompact_univ_pi fun _ => isCompact_Icc (a := -r) (b := r)) fun x hx => ?_)
      by_contra hnot; apply hx
      simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hnot
      rcases hnot with ⟨a, h1 | h2⟩ <;> fin_cases a
      · exact mol2D_zero_of_normSq_ge hr0 (by change x 0 < -r at h1; nlinarith)
      · exact mol2D_zero_of_normSq_ge hr0 (by change x 1 < -r at h1; nlinarith)
      · exact mol2D_zero_of_normSq_ge hr0 (by change r < x 0 at h2; nlinarith)
      · exact mol2D_zero_of_normSq_ge hr0 (by change r < x 1 at h2; nlinarith)
    have hsum_eq : ∑ s : Fin 2 → Bool, ∫ u in Qsgn s, mol2D r u = ∫ u in ⋃ s, Qsgn s, mol2D r u := by
      rw [← integral_biUnion_finset Finset.univ (fun s _ => hQ_meas s)
        (fun s1 _ s2 _ h => hdisj h) (fun s _ => hint_mol.integrableOn)]
      congr 1; ext u; simp
    have hfull : ∫ u in ⋃ s, Qsgn s, mol2D r u = ∫ u : Fin 2 → ℝ, mol2D r u := by
      rw [← integral_indicator (MeasurableSet.iUnion hQ_meas)]
      have hnull0 : volume {u : Fin 2 → ℝ | u 0 = 0 ∨ u 1 = 0} = 0 := by
        have h0 : volume {u : Fin 2 → ℝ | u 0 = 0} = 0 := by
          have heq : {u : Fin 2 → ℝ | u 0 = 0} = fin2EquivProd ⁻¹' ({(0 : ℝ)} ×ˢ Set.univ) := by ext u; simp [fin2EquivProd]
          rw [heq, fin2EquivProd_measurePreserving.measure_preimage
            ((measurableSet_singleton 0).prod MeasurableSet.univ).nullMeasurableSet,
            Measure.volume_eq_prod, Measure.prod_prod, Real.volume_singleton, zero_mul]
        have h1 : volume {u : Fin 2 → ℝ | u 1 = 0} = 0 := by
          have heq : {u : Fin 2 → ℝ | u 1 = 0} = fin2EquivProd ⁻¹' (Set.univ ×ˢ {(0 : ℝ)}) := by ext u; simp [fin2EquivProd]
          rw [heq, fin2EquivProd_measurePreserving.measure_preimage
            (MeasurableSet.univ.prod (measurableSet_singleton 0)).nullMeasurableSet,
            Measure.volume_eq_prod, Measure.prod_prod, Real.volume_singleton, mul_zero]
        exact measure_mono_null (fun u hu => hu) (measure_union_null h0 h1)
      refine integral_congr_ae ?_
      have hae : ∀ᵐ (u : Fin 2 → ℝ) ∂volume, u 0 ≠ 0 ∧ u 1 ≠ 0 := by
        rw [ae_iff]
        have hset : {u : Fin 2 → ℝ | ¬ (u 0 ≠ 0 ∧ u 1 ≠ 0)} = {u : Fin 2 → ℝ | u 0 = 0 ∨ u 1 = 0} := by
          ext u; simp only [Set.mem_ofPred_eq]; tauto
        rwa [hset]
      filter_upwards [hae] with u hu
      by_cases hnorm : r ^ 2 ≤ u 0 ^ 2 + u 1 ^ 2
      · have hz := mol2D_zero_of_normSq_ge hr0 hnorm
        by_cases hm : u ∈ ⋃ s, Qsgn s <;> simp [hm, hz]
      · push Not at hnorm
        have hmem : u ∈ ⋃ s, Qsgn s := by
          refine Set.mem_iUnion.mpr ⟨fun a => decide (0 < u a), fun a _ => ?_⟩
          have habs : |u a| < r := by
            have hsq : (u a) ^ 2 < r ^ 2 := by fin_cases a; (change u 0 ^ 2 < r ^ 2; nlinarith); (change u 1 ^ 2 < r ^ 2; nlinarith)
            rw [← sq_abs] at hsq; nlinarith [abs_nonneg (u a)]
          have hne : u a ≠ 0 := by fin_cases a; exact hu.1; exact hu.2
          by_cases hpos : 0 < u a
          · simp only [decide_eq_true hpos, ↓reduceIte, Set.mem_Ioo]; exact ⟨hpos, (abs_lt.mp habs).2⟩
          · have hneg : u a < 0 := lt_of_le_of_ne (le_of_not_gt hpos) hne
            simp only [decide_eq_false hpos, Bool.false_eq_true, ↓reduceIte, Set.mem_Ioo]; exact ⟨(abs_lt.mp habs).1, hneg⟩
        rw [Set.indicator_of_mem hmem]
    have h4 : ∑ s : Fin 2 → Bool, ∫ u in Qsgn s, mol2D r u = 4 * ∫ u in Qpp, mol2D r u := by
      simp_rw [hQ_eq]
      rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
      norm_num [Fintype.card_fun, Fintype.card_bool, Fintype.card_fin]
    rw [hsum_eq, hfull, integral_mol2D hr0] at h4; linarith
  linarith [hmono, hchg2, hQpp_val]

/-! ## Section 3: Four-Quadrant Pinwheel Exterior Extension (`exteriorCompletion`) -/

private def pinwheelSquare (L : ℝ) (q : Fin 4) (m n : ℕ) : UnitSquare :=
  if q = 0 then { center := vec2 (-(m : ℝ) - 1 / 2) (L - (n : ℝ) - 1 / 2), angle := 0 }
  else if q = 1 then { center := vec2 (L - (m : ℝ) - 1 / 2) (L + (n : ℝ) + 1 / 2), angle := 0 }
  else if q = 2 then { center := vec2 (L + (m : ℝ) + 1 / 2) ((n : ℝ) + 1 / 2), angle := 0 }
  else { center := vec2 ((m : ℝ) + 1 / 2) (-(n : ℝ) - 1 / 2), angle := 0 }

private theorem pinwheelSquare_angle (L : ℝ) (q : Fin 4) (m n : ℕ) :
    (pinwheelSquare L q m n).angle = 0 := by fin_cases q <;> rfl

private theorem mem_pinwheelSquare_open (L : ℝ) (q : Fin 4) (m n : ℕ) (x : Fin 2 → ℝ) :
    x ∈ (pinwheelSquare L q m n).openRegion ↔
      (pinwheelSquare L q m n).center 0 - 1 / 2 < x 0 ∧ x 0 < (pinwheelSquare L q m n).center 0 + 1 / 2 ∧
      (pinwheelSquare L q m n).center 1 - 1 / 2 < x 1 ∧ x 1 < (pinwheelSquare L q m n).center 1 + 1 / 2 := by
  simp only [UnitSquare.openRegion, Set.mem_ofPred_eq, pinwheelSquare_angle, Real.cos_zero, Real.sin_zero,
    one_mul, zero_mul, neg_zero, add_zero, zero_add, abs_lt]
  constructor
  · rintro ⟨⟨a, b⟩, ⟨c, d⟩⟩; exact ⟨by linarith, by linarith, by linarith, by linarith⟩
  · rintro ⟨a, b, c, d⟩; exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩

private theorem mem_pinwheelSquare_closed (L : ℝ) (q : Fin 4) (m n : ℕ) (x : Fin 2 → ℝ) :
    x ∈ (pinwheelSquare L q m n).closedRegion ↔
      (pinwheelSquare L q m n).center 0 - 1 / 2 ≤ x 0 ∧ x 0 ≤ (pinwheelSquare L q m n).center 0 + 1 / 2 ∧
      (pinwheelSquare L q m n).center 1 - 1 / 2 ≤ x 1 ∧ x 1 ≤ (pinwheelSquare L q m n).center 1 + 1 / 2 := by
  simp only [UnitSquare.closedRegion, Set.mem_ofPred_eq, pinwheelSquare_angle, Real.cos_zero, Real.sin_zero,
    one_mul, zero_mul, neg_zero, add_zero, zero_add, abs_le]
  constructor
  · rintro ⟨⟨a, b⟩, ⟨c, d⟩⟩; exact ⟨by linarith, by linarith, by linarith, by linarith⟩
  · rintro ⟨a, b, c, d⟩; exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩

private theorem pinwheelSquare_disjoint {L : ℝ} (hL : 0 < L)
    (q1 q2 : Fin 4) (m1 n1 m2 n2 : ℕ) (hne : (q1, m1, n1) ≠ (q2, m2, n2)) :
    Disjoint (pinwheelSquare L q1 m1 n1).openRegion (pinwheelSquare L q2 m2 n2).openRegion := by
  rw [Set.disjoint_left]; intro x hx1 hx2
  rcases (mem_pinwheelSquare_open L q1 m1 n1 x).mp hx1 with ⟨a0l, a0u, a1l, a1u⟩
  rcases (mem_pinwheelSquare_open L q2 m2 n2 x).mp hx2 with ⟨b0l, b0u, b1l, b1u⟩
  have hm1 : (0 : ℝ) ≤ (m1 : ℝ) := Nat.cast_nonneg _
  have hn1 : (0 : ℝ) ≤ (n1 : ℝ) := Nat.cast_nonneg _
  have hm2 : (0 : ℝ) ≤ (m2 : ℝ) := Nat.cast_nonneg _
  have hn2 : (0 : ℝ) ≤ (n2 : ℝ) := Nat.cast_nonneg _
  have hsep : ∀ u v : ℕ, u ≠ v → ∀ z : ℝ, ¬ ((u : ℝ) < z ∧ z < (u : ℝ) + 1 ∧ (v : ℝ) < z ∧ z < (v : ℝ) + 1) := by
    intro u v huv z ⟨hu1, hu2, hv1, hv2⟩
    rcases lt_or_gt_of_ne huv with hlt | hgt
    · have : (u : ℝ) + 1 ≤ (v : ℝ) := by exact_mod_cast hlt
      linarith
    · have : (v : ℝ) + 1 ≤ (u : ℝ) := by exact_mod_cast hgt
      linarith
  by_cases hq : q1 = q2
  · subst hq
    have hmn : m1 ≠ m2 ∨ n1 ≠ n2 := by
      by_contra hb; push Not at hb; exact hne (by simp [hb.1, hb.2])
    match q1, a0l, a0u, a1l, a1u, b0l, b0u, b1l, b1u with
    | 0, a0l, a0u, a1l, a1u, b0l, b0u, b1l, b1u =>
      simp only [pinwheelSquare, ↓reduceIte, vec2_zero, vec2_one] at a0l a0u a1l a1u b0l b0u b1l b1u
      rcases hmn with hm | hn
      · exact hsep m1 m2 hm (-x 0) ⟨by linarith, by linarith, by linarith, by linarith⟩
      · exact hsep n1 n2 hn (L - x 1) ⟨by linarith, by linarith, by linarith, by linarith⟩
    | 1, a0l, a0u, a1l, a1u, b0l, b0u, b1l, b1u =>
      simp only [pinwheelSquare, show (1 : Fin 4) ≠ 0 by decide, ↓reduceIte, vec2_zero, vec2_one] at a0l a0u a1l a1u b0l b0u b1l b1u
      rcases hmn with hm | hn
      · exact hsep m1 m2 hm (L - x 0) ⟨by linarith, by linarith, by linarith, by linarith⟩
      · exact hsep n1 n2 hn (x 1 - L) ⟨by linarith, by linarith, by linarith, by linarith⟩
    | 2, a0l, a0u, a1l, a1u, b0l, b0u, b1l, b1u =>
      simp only [pinwheelSquare, show (2 : Fin 4) ≠ 0 by decide, show (2 : Fin 4) ≠ 1 by decide, ↓reduceIte, vec2_zero, vec2_one] at a0l a0u a1l a1u b0l b0u b1l b1u
      rcases hmn with hm | hn
      · exact hsep m1 m2 hm (x 0 - L) ⟨by linarith, by linarith, by linarith, by linarith⟩
      · exact hsep n1 n2 hn (x 1) ⟨by linarith, by linarith, by linarith, by linarith⟩
    | 3, a0l, a0u, a1l, a1u, b0l, b0u, b1l, b1u =>
      simp only [pinwheelSquare, show (3 : Fin 4) ≠ 0 by decide, show (3 : Fin 4) ≠ 1 by decide, show (3 : Fin 4) ≠ 2 by decide, ↓reduceIte, vec2_zero, vec2_one] at a0l a0u a1l a1u b0l b0u b1l b1u
      rcases hmn with hm | hn
      · exact hsep m1 m2 hm (x 0) ⟨by linarith, by linarith, by linarith, by linarith⟩
      · exact hsep n1 n2 hn (-x 1) ⟨by linarith, by linarith, by linarith, by linarith⟩
  · have hquad : ∀ q m n, x ∈ (pinwheelSquare L q m n).openRegion →
        (q = 0 → x 0 < 0 ∧ x 1 < L) ∧
        (q = 1 → x 0 < L ∧ L < x 1) ∧
        (q = 2 → L < x 0 ∧ 0 < x 1) ∧
        (q = 3 → 0 < x 0 ∧ x 1 < 0) := by
      intro q m n hx
      rcases (mem_pinwheelSquare_open L q m n x).mp hx with ⟨u0l, u0u, u1l, u1u⟩
      have hm : (0 : ℝ) ≤ (m : ℝ) := Nat.cast_nonneg _
      have hn : (0 : ℝ) ≤ (n : ℝ) := Nat.cast_nonneg _
      refine ⟨fun h => by subst h; simp [pinwheelSquare] at u0l u0u u1l u1u; exact ⟨by linarith, by linarith⟩,
        fun h => by subst h; simp [pinwheelSquare] at u0l u0u u1l u1u; exact ⟨by linarith, by linarith⟩,
        fun h => by subst h; simp [pinwheelSquare] at u0l u0u u1l u1u; exact ⟨by linarith, by linarith⟩,
        fun h => by subst h; simp [pinwheelSquare] at u0l u0u u1l u1u; exact ⟨by linarith, by linarith⟩⟩
    have h1 := hquad q1 m1 n1 hx1
    have h2 := hquad q2 m2 n2 hx2
    match q1, q2, hq, h1, h2 with
    | 0, 0, hq, _, _ | 1, 1, hq, _, _ | 2, 2, hq, _, _ | 3, 3, hq, _, _ => exact (hq rfl).elim
    | 0, 1, _, h1, h2 => linarith [h1.1 rfl, h2.2.1 rfl]
    | 0, 2, _, h1, h2 => linarith [h1.1 rfl, h2.2.2.1 rfl]
    | 0, 3, _, h1, h2 => linarith [h1.1 rfl, h2.2.2.2 rfl]
    | 1, 0, _, h1, h2 => linarith [h1.2.1 rfl, h2.1 rfl]
    | 1, 2, _, h1, h2 => linarith [h1.2.1 rfl, h2.2.2.1 rfl]
    | 1, 3, _, h1, h2 => linarith [h1.2.1 rfl, h2.2.2.2 rfl]
    | 2, 0, _, h1, h2 => linarith [h1.2.2.1 rfl, h2.1 rfl]
    | 2, 1, _, h1, h2 => linarith [h1.2.2.1 rfl, h2.2.1 rfl]
    | 2, 3, _, h1, h2 => linarith [h1.2.2.1 rfl, h2.2.2.2 rfl]
    | 3, 0, _, h1, h2 => linarith [h1.2.2.2 rfl, h2.1 rfl]
    | 3, 1, _, h1, h2 => linarith [h1.2.2.2 rfl, h2.2.1 rfl]
    | 3, 2, _, h1, h2 => linarith [h1.2.2.2 rfl, h2.2.2.1 rfl]

/-- Finite axis-aligned four-quadrant pinwheel exterior extension of `[0, L]^2` covering
`[-B, B]^2 \ [0, L]^2` by pairwise disjoint unit squares with `angle = 0`. -/
theorem exteriorCompletion {L B : ℝ} (hL : 0 < L) (_hB : 0 ≤ B) :
    ∃ (E : Finset UnitSquare),
      (∀ q ∈ E, q.angle = 0) ∧
      (∀ q ∈ E, Disjoint q.openRegion (box0L L)) ∧
      (E : Set UnitSquare).PairwiseDisjoint UnitSquare.openRegion ∧
      (∀ x ∈ symBox B, x ∉ box0L L → ∃ q ∈ E, x ∈ q.closedRegion) := by
  classical
  let K : ℕ := Nat.ceil (B + L) + 2
  have hKR : B + L + 1 < (K : ℝ) := by
    dsimp only [K]; push_cast; linarith [Nat.le_ceil (B + L)]
  let qSq : Fin 4 × Fin K × Fin K → UnitSquare := fun p => pinwheelSquare L p.1 p.2.1.val p.2.2.val
  refine ⟨Finset.univ.image qSq, ?_, ?_, ?_, ?_⟩
  · intro q hq; rcases Finset.mem_image.mp hq with ⟨⟨i, m, n⟩, _, rfl⟩; exact pinwheelSquare_angle L i m.val n.val
  · intro q hq; rcases Finset.mem_image.mp hq with ⟨⟨i, m, n⟩, _, rfl⟩
    rw [Set.disjoint_left]; intro x hxI hxB
    rcases (mem_pinwheelSquare_open L i m.val n.val x).mp hxI with ⟨h0l, h0u, h1l, h1u⟩
    have hm : (0 : ℝ) ≤ (m.val : ℝ) := Nat.cast_nonneg _
    have hn : (0 : ℝ) ≤ (n.val : ℝ) := Nat.cast_nonneg _
    fin_cases i <;> simp [pinwheelSquare] at h0l h0u h1l h1u <;>
      linarith [hxB.1, hxB.2.1, hxB.2.2.1, hxB.2.2.2]
  · intro q1 hq1 q2 hq2 hne
    rcases Finset.mem_image.mp hq1 with ⟨⟨i1, m1, n1⟩, _, rfl⟩
    rcases Finset.mem_image.mp hq2 with ⟨⟨i2, m2, n2⟩, _, rfl⟩
    exact pinwheelSquare_disjoint hL i1 i2 m1.val n1.val m2.val n2.val fun h => by
      simp only [Prod.mk.injEq] at h
      exact hne (by congr 1; exact Prod.ext h.1 (Prod.ext (Fin.ext h.2.1) (Fin.ext h.2.2)))
  · intro x hxB hxNotBox
    have h0b := abs_le.mp hxB.1; have h1b := abs_le.mp hxB.2
    have hex_quad : (x 0 ≤ 0 ∧ x 1 ≤ L) ∨ (x 0 ≤ L ∧ L ≤ x 1) ∨ (L ≤ x 0 ∧ 0 ≤ x 1) ∨ (0 ≤ x 0 ∧ x 1 ≤ 0) := by
      by_cases h0l : x 0 ≤ 0
      · by_cases h1u : x 1 ≤ L
        · exact Or.inl ⟨h0l, h1u⟩
        · exact Or.inr (Or.inl ⟨by linarith, by linarith⟩)
      · by_cases h0u : x 0 ≤ L
        · by_cases h1l : x 1 ≤ 0
          · exact Or.inr (Or.inr (Or.inr ⟨by linarith, h1l⟩))
          · by_cases h1u : x 1 ≤ L
            · exact False.elim (hxNotBox ⟨by linarith, h0u, by linarith, h1u⟩)
            · exact Or.inr (Or.inl ⟨h0u, by linarith⟩)
        · by_cases h1l : x 1 ≤ 0
          · exact Or.inr (Or.inr (Or.inr ⟨by linarith, h1l⟩))
          · exact Or.inr (Or.inr (Or.inl ⟨by linarith, by linarith⟩))
    have hfl : ∀ u : ℝ, 0 ≤ u → u ≤ B + L → ∃ m : Fin K, (m.val : ℝ) ≤ u ∧ u ≤ (m.val : ℝ) + 1 := fun u hu0 huB => by
      let mv := Nat.floor u
      have hmv_lt : mv < K := by
        have : (mv : ℝ) < (K : ℝ) := by linarith [Nat.floor_le hu0]
        exact_mod_cast this
      exact ⟨⟨mv, hmv_lt⟩, Nat.floor_le hu0, (Nat.lt_floor_add_one u).le⟩
    rcases hex_quad with ⟨h0, h1⟩ | ⟨h0, h1⟩ | ⟨h0, h1⟩ | ⟨h0, h1⟩
    · rcases hfl (-x 0) (by linarith) (by linarith) with ⟨m, hm1, hm2⟩
      rcases hfl (L - x 1) (by linarith) (by linarith) with ⟨n, hn1, hn2⟩
      refine ⟨qSq (0, m, n), Finset.mem_image_of_mem _ (Finset.mem_univ _), (mem_pinwheelSquare_closed L 0 m.val n.val x).mpr ?_⟩
      simp [pinwheelSquare]; exact ⟨by linarith, by linarith, by linarith, by linarith⟩
    · rcases hfl (L - x 0) (by linarith) (by linarith) with ⟨m, hm1, hm2⟩
      rcases hfl (x 1 - L) (by linarith) (by linarith) with ⟨n, hn1, hn2⟩
      refine ⟨qSq (1, m, n), Finset.mem_image_of_mem _ (Finset.mem_univ _), (mem_pinwheelSquare_closed L 1 m.val n.val x).mpr ?_⟩
      simp [pinwheelSquare]; exact ⟨by linarith, by linarith, by linarith, by linarith⟩
    · rcases hfl (x 0 - L) (by linarith) (by linarith) with ⟨m, hm1, hm2⟩
      rcases hfl (x 1) (by linarith) (by linarith) with ⟨n, hn1, hn2⟩
      refine ⟨qSq (2, m, n), Finset.mem_image_of_mem _ (Finset.mem_univ _), (mem_pinwheelSquare_closed L 2 m.val n.val x).mpr ?_⟩
      simp [pinwheelSquare]; exact ⟨by linarith, by linarith, by linarith, by linarith⟩
    · rcases hfl (x 0) (by linarith) (by linarith) with ⟨m, hm1, hm2⟩
      rcases hfl (-x 1) (by linarith) (by linarith) with ⟨n, hn1, hn2⟩
      refine ⟨qSq (3, m, n), Finset.mem_image_of_mem _ (Finset.mem_univ _), (mem_pinwheelSquare_closed L 3 m.val n.val x).mpr ?_⟩
      simp [pinwheelSquare]; exact ⟨by linarith, by linarith, by linarith, by linarith⟩

end SquarePacking
