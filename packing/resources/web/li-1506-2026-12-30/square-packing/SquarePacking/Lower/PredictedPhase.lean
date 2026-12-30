module

public import SquarePacking.Lower.FlowEngine

/-!
# Predicted Characteristic Phases and Transverse Lift (`SquarePacking.Lower.PredictedPhase`)

Constructs the horizontal and vertical characteristic phase potentials `phiHoriz`, `phiVert`
along the integral curves of `vTauField P τ`, the predicted diagonal mode
`uPred = exp (2πi (phiHoriz + phiVert))`, and its mollification `psiMode = mol2D (1/τ) * uPred`:
1. `rhoLambda_majorant_props`: truncated tilt field `rhoLambda` and smoothed majorant
   `sTildeAlpha` with integrable 1D slice-supremum majorants bounded by `(1/2) * C_con * D`;
2. `wHV_tau_ode_hyps`: uniform ODE regularity hypotheses for the horizontal and vertical
   characteristic velocities `wH_tau`, `wV_tau`;
3. `phiHoriz_phiVert_derivs`: `C¹` partial derivatives and transport equations
   `∂₀ Φ_horiz + v_τ ∂₁ Φ_horiz = (1/2) h_τ`, `∂₁ Φ_vert - v_τ ∂₀ Φ_vert = (1/2) h_τ`;
4. `transverse_and_product_bounds`: uniform transverse-lift slice bounds, 2D diffeomorphism
   product bound `∬ |∂₀ Φ_vert| |∂₁ Φ_horiz| ≤ (20 C_con τ D)²`, and slice-paired `L¹` bounds
   for `v_τ ∂₁ Φ_horiz`, `v_τ ∂₀ Φ_vert`, and `|∂₀ Φ_vert| h_τ`.
-/

@[expose] public section

set_option maxHeartbeats 1600000

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

/-! ## Section 1: Characteristic Flows, Predicted Phases, and Smoothed Mode Definitions -/

/-- Horizontal characteristic velocity `w_H(t, y) = v_τ(t, y)` and its `y`-derivative. -/
def wH_tau {L : ℝ} (P : Packing L) (τ : ℝ) (t y : ℝ) : ℝ :=
  vTauField P τ (vec2 t y)

def wHy_tau {L : ℝ} (P : Packing L) (τ : ℝ) (t y : ℝ) : ℝ :=
  vTauField_d1 P τ 1 (vec2 t y)

/-- Vertical characteristic velocity `w_V(t, x) = -v_τ(x, t)` and its `x`-derivative. -/
def wV_tau {L : ℝ} (P : Packing L) (τ : ℝ) (t x : ℝ) : ℝ :=
  -vTauField P τ (vec2 x t)

def wVx_tau {L : ℝ} (P : Packing L) (τ : ℝ) (t x : ℝ) : ℝ :=
  -vTauField_d1 P τ 0 (vec2 x t)

/-- Forward horizontal flow `Y(x; y₀)` (`Y(-2; y₀) = y₀`) and its Jacobian `J_H(x; y₀) > 0`. -/
def flowH {L : ℝ} (P : Packing L) (τ : ℝ) (x y₀ : ℝ) : ℝ :=
  flow1D (wH_tau P τ) (-2) x y₀

def jacH {L : ℝ} (P : Packing L) (τ : ℝ) (x y₀ : ℝ) : ℝ :=
  flow1DJac (wH_tau P τ) (wHy_tau P τ) (-2) x y₀

/-- Forward vertical flow `X(y; x₀)` (`X(-2; x₀) = x₀`) and its Jacobian `J_V(y; x₀) > 0`. -/
def flowV {L : ℝ} (P : Packing L) (τ : ℝ) (y x₀ : ℝ) : ℝ :=
  flow1D (wV_tau P τ) (-2) y x₀

def jacV {L : ℝ} (P : Packing L) (τ : ℝ) (y x₀ : ℝ) : ℝ :=
  flow1DJac (wV_tau P τ) (wVx_tau P τ) (-2) y x₀

/-- Backward characteristic initial labels `y₀(x, y)` and `x₀(x, y)`. -/
def y0Tau {L : ℝ} (P : Packing L) (τ : ℝ) (x y : ℝ) : ℝ :=
  flow1D (wH_tau P τ) x (-2) y

def x0Tau {L : ℝ} (P : Packing L) (τ : ℝ) (x y : ℝ) : ℝ :=
  flow1D (wV_tau P τ) y (-2) x

/-- Horizontal and vertical characteristic phase potentials `Φ_horiz`, `Φ_vert`. -/
def phiHoriz {L : ℝ} (P : Packing L) (τ : ℝ) (p : Fin 2 → ℝ) : ℝ :=
  (1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..(p 0), hTauField P τ (vec2 s (flowH P τ s (y0Tau P τ (p 0) (p 1))))

def phiVert {L : ℝ} (P : Packing L) (τ : ℝ) (p : Fin 2 → ℝ) : ℝ :=
  (1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..(p 1), hTauField P τ (vec2 (flowV P τ s (x0Tau P τ (p 0) (p 1))) s)

/-- Explicit spatial partial derivatives of `phiHoriz` and `phiVert`. -/
def phiHoriz_d1 {L : ℝ} (P : Packing L) (τ : ℝ) (p : Fin 2 → ℝ) : ℝ :=
  ((1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..(p 0),
    hTauField_d1 P τ 1 (vec2 s (flowH P τ s (y0Tau P τ (p 0) (p 1)))) *
      jacH P τ s (y0Tau P τ (p 0) (p 1))) *
    (jacH P τ (p 0) (y0Tau P τ (p 0) (p 1)))⁻¹

def phiHoriz_d0 {L : ℝ} (P : Packing L) (τ : ℝ) (p : Fin 2 → ℝ) : ℝ :=
  (1 / 2 : ℝ) * hTauField P τ p - vTauField P τ p * phiHoriz_d1 P τ p

def phiVert_d0 {L : ℝ} (P : Packing L) (τ : ℝ) (p : Fin 2 → ℝ) : ℝ :=
  ((1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..(p 1),
    hTauField_d1 P τ 0 (vec2 (flowV P τ s (x0Tau P τ (p 0) (p 1))) s) *
      jacV P τ s (x0Tau P τ (p 0) (p 1))) *
    (jacV P τ (p 1) (x0Tau P τ (p 0) (p 1)))⁻¹

def phiVert_d1 {L : ℝ} (P : Packing L) (τ : ℝ) (p : Fin 2 → ℝ) : ℝ :=
  (1 / 2 : ℝ) * hTauField P τ p + vTauField P τ p * phiVert_d0 P τ p

/-- Smooth predicted phases `w_h`, `w_v` and combined predicted diagonal mode `u_pred`. -/
def wHoriz {L : ℝ} (P : Packing L) (τ : ℝ) (p : Fin 2 → ℝ) : ℂ :=
  Complex.exp (-(2 * Real.pi * (phiHoriz P τ p : ℂ) * Complex.I))

def wVert {L : ℝ} (P : Packing L) (τ : ℝ) (p : Fin 2 → ℝ) : ℂ :=
  Complex.exp (-(2 * Real.pi * (phiVert P τ p : ℂ) * Complex.I))

def uPred {L : ℝ} (P : Packing L) (τ : ℝ) (p : Fin 2 → ℝ) : ℂ :=
  Complex.exp (2 * Real.pi * ((phiHoriz P τ p + phiVert P τ p : ℝ) : ℂ) * Complex.I)

/-- Explicit partial derivatives of `uPred`. -/
def uPred_d0 {L : ℝ} (P : Packing L) (τ : ℝ) (p : Fin 2 → ℝ) : ℂ :=
  (2 * Real.pi * ((phiHoriz_d0 P τ p + phiVert_d0 P τ p : ℝ) : ℂ) * Complex.I) * uPred P τ p

def uPred_d1 {L : ℝ} (P : Packing L) (τ : ℝ) (p : Fin 2 → ℝ) : ℂ :=
  (2 * Real.pi * ((phiHoriz_d1 P τ p + phiVert_d1 P τ p : ℝ) : ℂ) * Complex.I) * uPred P τ p

/-- Smoothed predicted mode `ψ := mol2D (1 / τ) * uPred` and its `C²` partial derivatives. -/
def psiMode {L : ℝ} (P : Packing L) (τ : ℝ) (p : Fin 2 → ℝ) : ℂ :=
  ∫ y : Fin 2 → ℝ, (mol2D (1 / τ) (p - y) : ℂ) * uPred P τ y

def psiMode_d1 {L : ℝ} (P : Packing L) (τ : ℝ) (a : Fin 2) (p : Fin 2 → ℝ) : ℂ :=
  ∫ y : Fin 2 → ℝ, (mol2D_d1 (1 / τ) a (p - y) : ℂ) * uPred P τ y

def psiMode_d2 {L : ℝ} (P : Packing L) (τ : ℝ) (a b : Fin 2) (p : Fin 2 → ℝ) : ℂ :=
  ∫ y : Fin 2 → ℝ, (mol2D_d2 (1 / τ) a b (p - y) : ℂ) * uPred P τ y

/-- Tilewise truncated tilt weight `ρ_Λ(x) = min (sinTilt q.angle) (2 Λ)` on `q.openRegion`. -/
def rhoLambda {L : ℝ} (P : Packing L) (Λ : ℝ) (x : Fin 2 → ℝ) : ℝ :=
  tileField P (truncSinWeight (2 * Λ)) x

/-- Smoothed truncated tilt majorant `s̃_α = smoothTileField P (truncSinWeight α)`. -/
def sTildeAlpha {L : ℝ} (P : Packing L) (α : ℝ) (x : Fin 2 → ℝ) : ℝ :=
  smoothTileField P (truncSinWeight α) x

/-- Explicit universal constant for the smoothed predicted mode estimates. -/
def C_mode : ℝ :=
  2000 * (K1_mol2D + 1) * (C_con ^ 2 + C_con + C_sob + 1)

theorem C_mode_pos : 0 < C_mode := by
  unfold C_mode K1_mol2D
  have := C_con_pos; have := C_sob_pos; positivity

/-! ## Section 2: Truncated Tilt Majorant and Characteristic Velocity Regularity -/

/-- Properties of `rhoLambda P Λ` and `sTildeAlpha P (2 * Λ)`: pointwise bounds, quarter-disk
domination `rhoLambda ≤ 4 * sTildeAlpha`, and 1D slice-supremum majorants with `L¹` norm
at most `(1/2) * C_con * wastedArea P`. -/
theorem rhoLambda_majorant_props {L Λ : ℝ} (hL : 0 < L) (hΛ0 : 0 < Λ) (P : Packing L) :
    let D := wastedArea P
    (∀ x, 0 ≤ rhoLambda P Λ x ∧ rhoLambda P Λ x ≤ 2 * Λ) ∧
    (∀ x, rhoLambda P Λ x ≤ 4 * sTildeAlpha P (2 * Λ) x) ∧
    (∀ x, 0 ≤ sTildeAlpha P (2 * Λ) x ∧ sTildeAlpha P (2 * Λ) x ≤ 2 * Λ) ∧
    (Continuous (sTildeAlpha P (2 * Λ)) ∧
      (∀ x, L + 1 ≤ max |x 0| |x 1| → sTildeAlpha P (2 * Λ) x = 0)) ∧
    (∃ (supX supY : ℝ → ℝ),
      (∀ x, 0 ≤ supX x) ∧ (∀ y, 0 ≤ supY y) ∧
      (∀ x y, sTildeAlpha P (2 * Λ) (vec2 x y) ≤ supX x ∧ sTildeAlpha P (2 * Λ) (vec2 x y) ≤ supY y) ∧
      Integrable supX volume ∧ Integrable supY volume ∧
      ∫ x, supX x ≤ (1 / 2 : ℝ) * C_con * D ∧
      ∫ y, supY y ≤ (1 / 2 : ℝ) * C_con * D) := by
  intro D
  have hw := truncSinWeight_isC4 (by positivity : 0 ≤ 2 * Λ)
  have hw_bd : ∀ q : UnitSquare, 0 ≤ truncSinWeight (2 * Λ) q.angle ∧
      truncSinWeight (2 * Λ) q.angle ≤ 2 * Λ := fun q => by
    unfold truncSinWeight; exact ⟨le_min (sinTilt_bounds _).1 (by positivity), min_le_right _ _⟩
  have hgen := smoothTileField_general_C2 hL (by positivity : 0 ≤ 2 * Λ) P (truncSinWeight (2 * Λ))
    fun q _ => by rw [abs_of_nonneg (hw_bd q).1]; exact (hw_bd q).2
  have hcons0 := tilt_gradient_bound hL P (truncSinWeight (2 * Λ)) hw 0
  have hcons1 := tilt_gradient_bound hL P (truncSinWeight (2 * Λ)) hw 1
  have hsT_nn : ∀ x, 0 ≤ sTildeAlpha P (2 * Λ) x := fun x => by
    unfold sTildeAlpha; rw [smoothTileField_eq_sum]
    exact Finset.sum_nonneg fun q _ => mul_nonneg (hw_bd q).1
      (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => mol2D_nonneg (by norm_num) _)
  let supX : ℝ → ℝ := fun x => (1 / 2 : ℝ) * ∫ y : ℝ, |smoothTileField_d1 P (truncSinWeight (2 * Λ)) 1 (vec2 x y)|
  let supY : ℝ → ℝ := fun y => (1 / 2 : ℝ) * ∫ x : ℝ, |smoothTileField_d1 P (truncSinWeight (2 * Λ)) 0 (vec2 x y)|
  have hd0_prod : Integrable (fun p : ℝ × ℝ => |smoothTileField_d1 P (truncSinWeight (2 * Λ)) 0 (vec2 p.1 p.2)|) volume := by
    have h1 := fin2EquivProd_measurePreserving.symm.integrable_comp_of_integrable hcons0.2.1.abs
    refine h1.congr (Eventually.of_forall fun p => ?_)
    have heq : fin2EquivProd.symm p = vec2 p.1 p.2 := by ext i; fin_cases i <;> rfl
    rw [Function.comp_apply, heq]
  have hd1_prod : Integrable (fun p : ℝ × ℝ => |smoothTileField_d1 P (truncSinWeight (2 * Λ)) 1 (vec2 p.1 p.2)|) volume := by
    have h1 := fin2EquivProd_measurePreserving.symm.integrable_comp_of_integrable hcons1.2.1.abs
    refine h1.congr (Eventually.of_forall fun p => ?_)
    have heq : fin2EquivProd.symm p = vec2 p.1 p.2 := by ext i; fin_cases i <;> rfl
    rw [Function.comp_apply, heq]
  have hsupX_int : Integrable supX volume ∧ ∫ x, supX x ≤ (1 / 2 : ℝ) * C_con * D := by
    have hpi := (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hd1_prod).integral_prod_left
    refine ⟨hpi.const_mul (1 / 2 : ℝ), ?_⟩
    rw [integral_const_mul,
      ← integral_prod (f := fun p : ℝ × ℝ => |smoothTileField_d1 P (truncSinWeight (2 * Λ)) 1 (vec2 p.1 p.2)|)
        (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hd1_prod), ← Measure.volume_eq_prod]
    have hback : ∫ p : ℝ × ℝ, |smoothTileField_d1 P (truncSinWeight (2 * Λ)) 1 (vec2 p.1 p.2)| =
        ∫ x : Fin 2 → ℝ, |smoothTileField_d1 P (truncSinWeight (2 * Λ)) 1 x| := by
      rw [← fin2EquivProd_measurePreserving.integral_comp' (g := fun p : ℝ × ℝ => |smoothTileField_d1 P (truncSinWeight (2 * Λ)) 1 (vec2 p.1 p.2)|)]
      refine integral_congr_ae (Eventually.of_forall fun x => ?_); dsimp only; rw [vec2_fin2EquivProd]
    rw [hback]; linarith only [hcons1.2.2]
  have hsupY_int : Integrable supY volume ∧ ∫ y, supY y ≤ (1 / 2 : ℝ) * C_con * D := by
    have hpi := (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hd0_prod).integral_prod_right
    refine ⟨hpi.const_mul (1 / 2 : ℝ), ?_⟩
    rw [integral_const_mul,
      ← integral_prod_symm (f := fun p : ℝ × ℝ => |smoothTileField_d1 P (truncSinWeight (2 * Λ)) 0 (vec2 p.1 p.2)|)
        (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hd0_prod), ← Measure.volume_eq_prod]
    have hback : ∫ p : ℝ × ℝ, |smoothTileField_d1 P (truncSinWeight (2 * Λ)) 0 (vec2 p.1 p.2)| =
        ∫ x : Fin 2 → ℝ, |smoothTileField_d1 P (truncSinWeight (2 * Λ)) 0 x| := by
      rw [← fin2EquivProd_measurePreserving.integral_comp' (g := fun p : ℝ × ℝ => |smoothTileField_d1 P (truncSinWeight (2 * Λ)) 0 (vec2 p.1 p.2)|)]
      refine integral_congr_ae (Eventually.of_forall fun x => ?_); dsimp only; rw [vec2_fin2EquivProd]
    rw [hback]; linarith only [hcons0.2.2]
  refine ⟨fun x => ?_, fun x => ?_, fun x => ⟨hsT_nn x, (le_abs_self _).trans (hgen.2.2.1.1 x)⟩,
    ⟨hgen.1.1, hgen.2.1.1⟩, ⟨supX, supY,
      fun x => mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _),
      fun y => mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _),
      fun x y => ?_, hsupX_int.1, hsupY_int.1, hsupX_int.2, hsupY_int.2⟩⟩
  · unfold rhoLambda tileField
    by_cases hex : ∃ q ∈ P.squares, x ∈ q.openRegion
    · rcases hex with ⟨q, hq, hxq⟩
      rw [Finset.sum_eq_single q
        (fun q' hq' hne => Set.indicator_of_notMem (fun hxq' => Set.disjoint_left.mp (P.pairwiseDisjoint hq' hq hne) hxq' hxq) _)
        (fun h => absurd hq h), Set.indicator_of_mem hxq]
      exact hw_bd q
    · push Not at hex
      rw [Finset.sum_eq_zero fun q hq => Set.indicator_of_notMem (hex q hq) _]
      exact ⟨le_rfl, by positivity⟩
  · by_cases hex : ∃ q ∈ P.squares, x ∈ q.openRegion
    · rcases hex with ⟨q, hq, hxq⟩
      unfold rhoLambda tileField sTildeAlpha
      rw [Finset.sum_eq_single q
        (fun q' hq' hne => Set.indicator_of_notMem (fun hxq' => Set.disjoint_left.mp (P.pairwiseDisjoint hq' hq hne) hxq' hxq) _)
        (fun h => absurd hq h), Set.indicator_of_mem hxq, smoothTileField_eq_sum]
      have hqd := quarter_disk_lemma q (by norm_num : (0 : ℝ) < 1 / 20) (by norm_num) (q.openRegion_subset_closedRegion hxq)
      have hsingle := Finset.single_le_sum
        (f := fun q' : UnitSquare => truncSinWeight (2 * Λ) q'.angle * ∫ y in q'.openRegion, mol2D (1 / 20) (x - y))
        (fun q' _ => mul_nonneg (hw_bd q').1 (setIntegral_nonneg q'.openRegion_measurableSet fun _ _ => mol2D_nonneg (by norm_num) _))
        hq
      have hmul := mul_le_mul_of_nonneg_left hqd (hw_bd q).1
      linarith only [hsingle, hmul]
    · push Not at hex
      unfold rhoLambda tileField
      rw [Finset.sum_eq_zero fun q hq => Set.indicator_of_notMem (hex q hq) _]
      linarith only [hsT_nn x]
  · constructor
    · have hftc := ftc_1d_abs_le_half_L1 (f := fun s => sTildeAlpha P (2 * Λ) (vec2 x s))
        (f' := fun s => smoothTileField_d1 P (truncSinWeight (2 * Λ)) 1 (vec2 x s)) (R := L + 1) (by linarith)
        (fun s => hasDerivAt_shift_zero (by
          have h : HasDerivAt (fun r : ℝ => sTildeAlpha P (2 * Λ) (vec2 x s + r • stdBasis2 1))
              (smoothTileField_d1 P (truncSinWeight (2 * Λ)) 1 (vec2 x s)) (0 : ℝ) := hgen.2.2.2.1.1 1 (vec2 x s)
          have hfn : (fun r : ℝ => sTildeAlpha P (2 * Λ) (vec2 x s + r • stdBasis2 1)) = fun r : ℝ => sTildeAlpha P (2 * Λ) (vec2 x (s + r)) := by
            funext r; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rwa [hfn] at h))
        ((hgen.1.2.1 1).comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
        (fun s hs => hgen.2.1.1 (vec2 x s) (le_trans hs (le_max_right _ _))) y
      exact (le_abs_self _).trans hftc
    · have hftc := ftc_1d_abs_le_half_L1 (f := fun s => sTildeAlpha P (2 * Λ) (vec2 s y))
        (f' := fun s => smoothTileField_d1 P (truncSinWeight (2 * Λ)) 0 (vec2 s y)) (R := L + 1) (by linarith)
        (fun s => hasDerivAt_shift_zero (by
          have h : HasDerivAt (fun r : ℝ => sTildeAlpha P (2 * Λ) (vec2 s y + r • stdBasis2 0))
              (smoothTileField_d1 P (truncSinWeight (2 * Λ)) 0 (vec2 s y)) (0 : ℝ) := hgen.2.2.2.1.1 0 (vec2 s y)
          have hfn : (fun r : ℝ => sTildeAlpha P (2 * Λ) (vec2 s y + r • stdBasis2 0)) = fun r : ℝ => sTildeAlpha P (2 * Λ) (vec2 (s + r) y) := by
            funext r; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rwa [hfn] at h))
        ((hgen.1.2.1 0).comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
        (fun s hs => hgen.2.1.1 (vec2 s y) (le_trans hs (le_max_left _ _))) x
      exact (le_abs_self _).trans hftc

/-- Package all ODE regularity hypotheses of `wH_tau` and `wV_tau` from `vTau_hTau_props`. -/
theorem wHV_tau_ode_hyps {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) :
    let M₀ : ℝ := 3 * τ
    let M₁ : ℝ := 60 * K1_mol2D * τ
    let M₂ : ℝ := 1200 * K2_mol2D * τ
    (0 ≤ M₀ ∧ M₀ ≤ 1 / 10 ∧ 0 ≤ M₁ ∧ 0 ≤ M₂) ∧
    (Continuous (Function.uncurry (wH_tau P τ)) ∧ Continuous (Function.uncurry (wHy_tau P τ)) ∧
      (∀ t y, |wH_tau P τ t y| ≤ M₀) ∧
      (∀ t y, HasDerivAt (wH_tau P τ t) (wHy_tau P τ t y) y) ∧
      (∀ t y, |wHy_tau P τ t y| ≤ M₁) ∧
      (∀ t y₁ y₂, |wHy_tau P τ t y₁ - wHy_tau P τ t y₂| ≤ M₂ * |y₁ - y₂|)) ∧
    (Continuous (Function.uncurry (wV_tau P τ)) ∧ Continuous (Function.uncurry (wVx_tau P τ)) ∧
      (∀ t x, |wV_tau P τ t x| ≤ M₀) ∧
      (∀ t x, HasDerivAt (wV_tau P τ t) (wVx_tau P τ t x) x) ∧
      (∀ t x, |wVx_tau P τ t x| ≤ M₁) ∧
      (∀ t x₁ x₂, |wVx_tau P τ t x₁ - wVx_tau P τ t x₂| ≤ M₂ * |x₁ - x₂|)) := by
  intro M₀ M₁ M₂
  have hv := (vTau_hTau_props hL hτ0 hτ1 P).1
  have hK1 : (0 : ℝ) < K1_mol2D := by unfold K1_mol2D; norm_num
  have hK2 : (0 : ℝ) < K2_mol2D := by unfold K2_mol2D; norm_num
  have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
    continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
  have hvec_sw : Continuous (fun q : ℝ × ℝ => vec2 q.2 q.1) :=
    continuous_pi fun i => by fin_cases i; exact continuous_snd; exact continuous_fst
  refine ⟨⟨by positivity, by dsimp only [M₀]; linarith only [hτ1], by positivity, by positivity⟩,
    ⟨hv.1.1.comp hvec_c, (hv.1.2.1 1).comp hvec_c, fun t y => hv.2.2.2.1 _,
      fun t y => by
        have h0 : HasDerivAt (fun s : ℝ => vTauField P τ (vec2 t y + s • stdBasis2 1)) (vTauField_d1 P τ 1 (vec2 t y)) (y - y) := by
          simpa only [sub_self] using hv.2.2.2.2.2.2.1 1 (vec2 t y)
        have hg : HasDerivAt (fun s : ℝ => s - y) 1 y := by simpa using (hasDerivAt_id' y).sub_const y
        have h := HasDerivAt.comp (h := fun s : ℝ => s - y) y h0 hg
        change HasDerivAt (fun s => vTauField P τ (vec2 t y + (s - y) • stdBasis2 1)) _ y at h
        have hfn : (fun s => vTauField P τ (vec2 t y + (s - y) • stdBasis2 1)) = wH_tau P τ t := funext fun s => by
          dsimp only [wH_tau]; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rw [hfn] at h; exact h.congr_deriv (mul_one _),
      fun t y => hv.2.2.2.2.1 1 _,
      fun t y₁ y₂ => by
        have hd : ∀ y, HasDerivAt (wHy_tau P τ t) (vTauField_d2 P τ 1 1 (vec2 t y)) y := fun y => by
          have h0 : HasDerivAt (fun s : ℝ => vTauField_d1 P τ 1 (vec2 t y + s • stdBasis2 1)) (vTauField_d2 P τ 1 1 (vec2 t y)) (y - y) := by
            simpa only [sub_self] using hv.2.2.2.2.2.2.2.1 1 1 (vec2 t y)
          have hg : HasDerivAt (fun s : ℝ => s - y) 1 y := by simpa using (hasDerivAt_id' y).sub_const y
          have h := HasDerivAt.comp (h := fun s : ℝ => s - y) y h0 hg
          change HasDerivAt (fun s => vTauField_d1 P τ 1 (vec2 t y + (s - y) • stdBasis2 1)) _ y at h
          have hfn : (fun s => vTauField_d1 P τ 1 (vec2 t y + (s - y) • stdBasis2 1)) = wHy_tau P τ t := funext fun s => by
            dsimp only [wHy_tau]; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rw [hfn] at h; exact h.congr_deriv (mul_one _)
        have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun y _ => (hd y).differentiableAt)
          (fun y _ => by rw [(hd y).deriv, Real.norm_eq_abs]; exact hv.2.2.2.2.2.1 1 1 _)
          convex_univ (Set.mem_univ y₂) (Set.mem_univ y₁)
        simpa [Real.norm_eq_abs] using h⟩,
    ⟨(hv.1.1.comp hvec_sw).neg, ((hv.1.2.1 0).comp hvec_sw).neg,
      fun t x => by simp only [wV_tau, abs_neg]; exact hv.2.2.2.1 _,
      fun t x => by
        have h0 : HasDerivAt (fun s : ℝ => vTauField P τ (vec2 x t + s • stdBasis2 0)) (vTauField_d1 P τ 0 (vec2 x t)) (x - x) := by
          simpa only [sub_self] using hv.2.2.2.2.2.2.1 0 (vec2 x t)
        have hg : HasDerivAt (fun s : ℝ => s - x) 1 x := by simpa using (hasDerivAt_id' x).sub_const x
        have h := (HasDerivAt.comp (h := fun s : ℝ => s - x) x h0 hg).neg
        change HasDerivAt (fun s => -vTauField P τ (vec2 x t + (s - x) • stdBasis2 0)) _ x at h
        have hfn : (fun s => -vTauField P τ (vec2 x t + (s - x) • stdBasis2 0)) = wV_tau P τ t := funext fun s => by
          dsimp only [wV_tau]; congr 2; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rw [hfn] at h; exact h.congr_deriv (by unfold wVx_tau; ring),
      fun t x => by simp only [wVx_tau, abs_neg]; exact hv.2.2.2.2.1 0 _,
      fun t x₁ x₂ => by
        have hd : ∀ x, HasDerivAt (wVx_tau P τ t) (-vTauField_d2 P τ 0 0 (vec2 x t)) x := fun x => by
          have h0 : HasDerivAt (fun s : ℝ => vTauField_d1 P τ 0 (vec2 x t + s • stdBasis2 0)) (vTauField_d2 P τ 0 0 (vec2 x t)) (x - x) := by
            simpa only [sub_self] using hv.2.2.2.2.2.2.2.1 0 0 (vec2 x t)
          have hg : HasDerivAt (fun s : ℝ => s - x) 1 x := by simpa using (hasDerivAt_id' x).sub_const x
          have h := (HasDerivAt.comp (h := fun s : ℝ => s - x) x h0 hg).neg
          change HasDerivAt (fun s => -vTauField_d1 P τ 0 (vec2 x t + (s - x) • stdBasis2 0)) _ x at h
          have hfn : (fun s => -vTauField_d1 P τ 0 (vec2 x t + (s - x) • stdBasis2 0)) = wVx_tau P τ t := funext fun s => by
            dsimp only [wVx_tau]; congr 2; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rw [hfn] at h; exact h.congr_deriv (by ring)
        have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun x _ => (hd x).differentiableAt)
          (fun x _ => by rw [(hd x).deriv, Real.norm_eq_abs, abs_neg]; exact hv.2.2.2.2.2.1 0 0 _)
          convex_univ (Set.mem_univ x₂) (Set.mem_univ x₁)
        simpa [Real.norm_eq_abs] using h⟩⟩

/-! ## Section 3: Exact `C¹` Derivatives of `phiHoriz` and `phiVert` -/

/-- Continuity and exact axial partial derivatives of `phiHoriz` and `phiVert`. -/
theorem phiHoriz_phiVert_derivs {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) :
    (Continuous (phiHoriz P τ) ∧ Continuous (phiVert P τ) ∧
      Continuous (phiHoriz_d0 P τ) ∧ Continuous (phiHoriz_d1 P τ) ∧
      Continuous (phiVert_d0 P τ) ∧ Continuous (phiVert_d1 P τ)) ∧
    (∀ p, HasDerivAt (fun s : ℝ => phiHoriz P τ (p + s • stdBasis2 0)) (phiHoriz_d0 P τ p) 0 ∧
          HasDerivAt (fun s : ℝ => phiHoriz P τ (p + s • stdBasis2 1)) (phiHoriz_d1 P τ p) 0 ∧
          HasDerivAt (fun s : ℝ => phiVert P τ (p + s • stdBasis2 0)) (phiVert_d0 P τ p) 0 ∧
          HasDerivAt (fun s : ℝ => phiVert P τ (p + s • stdBasis2 1)) (phiVert_d1 P τ p) 0) := by
  have hvh := vTau_hTau_props hL hτ0 hτ1 P
  have hode := wHV_tau_ode_hyps hL hτ0 hτ1 P
  have hM := hode.1; have hH := hode.2.1; have hV := hode.2.2
  have hwH_lip : ∀ t y₁ y₂, |wH_tau P τ t y₁ - wH_tau P τ t y₂| ≤ (60 * K1_mol2D * τ) * |y₁ - y₂| := fun t y₁ y₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun y _ => (hH.2.2.2.1 t y).differentiableAt)
      (fun y _ => by rw [(hH.2.2.2.1 t y).deriv, Real.norm_eq_abs]; exact hH.2.2.2.2.1 t y)
      convex_univ (Set.mem_univ y₂) (Set.mem_univ y₁)
    simpa [Real.norm_eq_abs] using h
  have hwV_lip : ∀ t x₁ x₂, |wV_tau P τ t x₁ - wV_tau P τ t x₂| ≤ (60 * K1_mol2D * τ) * |x₁ - x₂| := fun t x₁ x₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun x _ => (hV.2.2.2.1 t x).differentiableAt)
      (fun x _ => by rw [(hV.2.2.2.1 t x).deriv, Real.norm_eq_abs]; exact hV.2.2.2.2.1 t x)
      convex_univ (Set.mem_univ x₂) (Set.mem_univ x₁)
    simpa [Real.norm_eq_abs] using h
  have hsgH := flow1D_semigroup_and_lip hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip
  have hsgV := flow1D_semigroup_and_lip hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip
  have hvarH := flow1D_variational_derivs hH.1 hH.2.1 hM.1 hM.2.2.1 hM.2.2.2 hH.2.2.1 hH.2.2.2.1 hH.2.2.2.2.1 hH.2.2.2.2.2
  have hvarV := flow1D_variational_derivs hV.1 hV.2.1 hM.1 hM.2.2.1 hM.2.2.2 hV.2.2.1 hV.2.2.2.1 hV.2.2.2.2.1 hV.2.2.2.2.2
  have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
    continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
  have hvec_sw : Continuous (fun q : ℝ × ℝ => vec2 q.2 q.1) :=
    continuous_pi fun i => by fin_cases i; exact continuous_snd; exact continuous_fst
  have hhd1_bd : ∀ a x, |hTauField_d1 P τ a x| ≤ 160 * K1_mol2D * τ ^ 2 := fun a x => by
    have hh := hTauWeight_isC4 hτ0 hτ1
    have h := (smoothTileField_general_C2 hL (by positivity : 0 ≤ 8 * τ ^ 2) P (hTauWeight τ)
      fun q _ => by have hb := hh.2.1 q.angle; rw [abs_of_nonneg hb.1]; exact hb.2).2.2.1.2.1 a x
    exact h.trans_eq (by ring)
  have hflowH_c : Continuous (fun q : ℝ × ℝ => flowH P τ q.1 q.2) := hsgH.2.2.2.2.1 (-2)
  have hflowV_c : Continuous (fun q : ℝ × ℝ => flowV P τ q.1 q.2) := hsgV.2.2.2.2.1 (-2)
  have hy0_c : Continuous (fun p : Fin 2 → ℝ => y0Tau P τ (p 0) (p 1)) :=
    Continuous.comp (g := fun p : ℝ × ℝ => flow1D (wH_tau P τ) p.1 (-2) p.2)
      (f := fun p : Fin 2 → ℝ => (p 0, p 1))
      (hsgH.2.2.2.2.2 (-2)) ((continuous_apply (0 : Fin 2)).prodMk (continuous_apply (1 : Fin 2)))
  have hx0_c : Continuous (fun p : Fin 2 → ℝ => x0Tau P τ (p 0) (p 1)) :=
    Continuous.comp (g := fun p : ℝ × ℝ => flow1D (wV_tau P τ) p.1 (-2) p.2)
      (f := fun p : Fin 2 → ℝ => (p 1, p 0))
      (hsgV.2.2.2.2.2 (-2)) ((continuous_apply (1 : Fin 2)).prodMk (continuous_apply (0 : Fin 2)))
  have hjacH_c : Continuous (fun q : ℝ × ℝ => jacH P τ q.1 q.2) := by
    have hrew : (fun q : ℝ × ℝ => jacH P τ q.1 q.2) = fun q => (flow1DJac (wH_tau P τ) (wHy_tau P τ) q.1 (-2) (flowH P τ q.1 q.2))⁻¹ :=
      funext fun q => by unfold jacH flowH; rw [hvarH.2.2.2.1, inv_inv]
    rw [hrew]; exact ((hvarH.2.2.2.2.2 (-2)).comp (continuous_fst.prodMk hflowH_c)).inv₀ fun q => (hvarH.1 _ _ _).ne'
  have hjacV_c : Continuous (fun q : ℝ × ℝ => jacV P τ q.1 q.2) := by
    have hrew : (fun q : ℝ × ℝ => jacV P τ q.1 q.2) = fun q => (flow1DJac (wV_tau P τ) (wVx_tau P τ) q.1 (-2) (flowV P τ q.1 q.2))⁻¹ :=
      funext fun q => by unfold jacV flowV; rw [hvarV.2.2.2.1, inv_inv]
    rw [hrew]; exact ((hvarV.2.2.2.2.2 (-2)).comp (continuous_fst.prodMk hflowV_c)).inv₀ fun q => (hvarV.1 _ _ _).ne'
  have hint_joint_cont : ∀ (G : ℝ → ℝ → ℝ), Continuous (Function.uncurry G) →
      Continuous (fun q : ℝ × ℝ => ∫ s in (-2 : ℝ)..q.1, G s q.2) := fun G hGc => by
    rw [continuous_iff_continuousAt]; intro ⟨x, y⟩
    have hK : IsCompact (Set.Icc (min (-2) x - 1) (max (-2) x + 1) ×ˢ Set.Icc (y - 1) (y + 1)) :=
      isCompact_Icc.prod isCompact_Icc
    rcases hK.exists_bound_of_continuousOn hGc.continuousOn with ⟨MG, hMG⟩
    have hMG' : ∀ s ∈ Set.Icc (min (-2) x - 1) (max (-2) x + 1), ∀ y' ∈ Set.Icc (y - 1) (y + 1), |G s y'| ≤ max MG 0 :=
      fun s hs y' hy' => ((by simpa [Real.norm_eq_abs] using hMG (s, y') ⟨hs, hy'⟩ : |G s y'| ≤ MG)).trans (le_max_left _ _)
    have hfix : ContinuousAt (fun y' => ∫ s in (-2 : ℝ)..x, G s y') y := by
      rcases le_total (-2 : ℝ) x with hle | hle
      · simp_rw [intervalIntegral.integral_of_le hle]
        exact MeasureTheory.continuousAt_of_dominated (bound := fun _ => max MG 0)
          (Eventually.of_forall fun y' : ℝ =>
            (hGc.comp (continuous_id.prodMk continuous_const : Continuous (fun s : ℝ => (s, y')))).aestronglyMeasurable)
          (by filter_upwards [Metric.ball_mem_nhds y zero_lt_one] with y' hy'
              filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs
              change |G s y'| ≤ max MG 0; apply hMG'
              · exact ⟨by linarith [hs.1, min_le_left (-2 : ℝ) x], by linarith [hs.2, le_max_right (-2 : ℝ) x]⟩
              · have := abs_lt.mp (by simpa [Metric.mem_ball, Real.dist_eq] using hy' : |y' - y| < 1)
                exact ⟨by linarith, by linarith⟩)
          (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top))
          (Eventually.of_forall fun s : ℝ =>
            (hGc.comp (continuous_const.prodMk continuous_id : Continuous (fun y' : ℝ => (s, y')))).continuousAt)
      · simp_rw [intervalIntegral.integral_of_ge hle]
        exact (MeasureTheory.continuousAt_of_dominated (bound := fun _ => max MG 0)
          (Eventually.of_forall fun y' : ℝ =>
            (hGc.comp (continuous_id.prodMk continuous_const : Continuous (fun s : ℝ => (s, y')))).aestronglyMeasurable)
          (by filter_upwards [Metric.ball_mem_nhds y zero_lt_one] with y' hy'
              filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs
              change |G s y'| ≤ max MG 0; apply hMG'
              · exact ⟨by linarith [hs.1, min_le_right (-2 : ℝ) x], by linarith [hs.2, le_max_left (-2 : ℝ) x]⟩
              · have := abs_lt.mp (by simpa [Metric.mem_ball, Real.dist_eq] using hy' : |y' - y| < 1)
                exact ⟨by linarith, by linarith⟩)
          (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top))
          (Eventually.of_forall fun s : ℝ =>
            (hGc.comp (continuous_const.prodMk continuous_id : Continuous (fun y' : ℝ => (s, y')))).continuousAt)).neg
    rw [Metric.continuousAt_iff]; intro ε hε
    rcases Metric.continuousAt_iff.mp hfix (ε / 2) (half_pos hε) with ⟨δ₁, hδ₁, hb₁⟩
    let M : ℝ := max MG 0 + 1
    have hM_pos : 0 < M := by dsimp only [M]; positivity
    refine ⟨min (min 1 δ₁) (ε / (2 * M)), lt_min (lt_min zero_lt_one hδ₁) (div_pos hε (by positivity)), fun ⟨x', y'⟩ hd => ?_⟩
    have hx' : |x' - x| < min (min 1 δ₁) (ε / (2 * M)) := by
      have hd' := hd; rw [Prod.dist_eq] at hd'
      simpa [Real.dist_eq] using (le_max_left _ _).trans_lt hd'
    have hy' : |y' - y| < min (min 1 δ₁) (ε / (2 * M)) := by
      have hd' := hd; rw [Prod.dist_eq] at hd'
      simpa [Real.dist_eq] using (le_max_right _ _).trans_lt hd'
    have hsplit : (∫ s in (-2 : ℝ)..x', G s y') - (∫ s in (-2 : ℝ)..x, G s y) =
        (∫ s in x..x', G s y') + ((∫ s in (-2 : ℝ)..x, G s y') - (∫ s in (-2 : ℝ)..x, G s y)) := by
      have hc : Continuous (fun s => G s y') := hGc.comp (continuous_id.prodMk continuous_const)
      rw [← intervalIntegral.integral_add_adjacent_intervals (hc.intervalIntegrable (-2) x) (hc.intervalIntegrable x x')]; ring
    rw [Real.dist_eq, hsplit]
    have h1 : |(∫ s in (-2 : ℝ)..x, G s y') - (∫ s in (-2 : ℝ)..x, G s y)| < ε / 2 := by
      simpa [Real.dist_eq] using hb₁ (by simpa [Real.dist_eq] using hy'.trans_le ((min_le_left _ _).trans (min_le_right _ _)))
    have h2 : |∫ s in x..x', G s y'| ≤ max MG 0 * |x' - x| := by
      have hc : Continuous (fun s => G s y') := hGc.comp (continuous_id.prodMk continuous_const)
      have hbd := abs_intervalIntegral_le_of_abs_le (hc.intervalIntegrable x x') (continuous_const.intervalIntegrable x x') fun s hs => by
        apply hMG'
        · have hx1 : |x' - x| < 1 := hx'.trans_le ((min_le_left _ _).trans (min_le_left _ _))
          rcases abs_lt.mp hx1 with ⟨hxl, hxr⟩
          rcases le_total x x' with h | h <;> [rw [Set.uIcc_of_le h] at hs; rw [Set.uIcc_of_ge h] at hs] <;>
            exact ⟨by linarith [hs.1, hxl, min_le_right (-2 : ℝ) x], by linarith [hs.2, hxr, le_max_right (-2 : ℝ) x]⟩
        · have hy1 : |y' - y| < 1 := hy'.trans_le ((min_le_left _ _).trans (min_le_left _ _))
          rcases abs_lt.mp hy1 with ⟨hyl, hyr⟩; exact ⟨by linarith, by linarith⟩
      rw [intervalIntegral.integral_const, smul_eq_mul, abs_mul, abs_of_nonneg (le_max_right MG 0), mul_comm] at hbd; exact hbd
    have h3 : max MG 0 * |x' - x| < ε / 2 := by
      have hdx : |x' - x| < ε / (2 * M) := hx'.trans_le (min_le_right _ _)
      calc max MG 0 * |x' - x| ≤ M * |x' - x| := mul_le_mul_of_nonneg_right (by dsimp only [M]; linarith) (abs_nonneg _)
        _ < M * (ε / (2 * M)) := mul_lt_mul_of_pos_left hdx hM_pos
        _ = ε / 2 := by field_simp [hM_pos.ne']
    linarith [abs_add_le (∫ s in x..x', G s y') ((∫ s in (-2 : ℝ)..x, G s y') - (∫ s in (-2 : ℝ)..x, G s y))]
  have hPhiH_c : Continuous (phiHoriz P τ) := continuous_const.mul
    ((hint_joint_cont (fun s y₀ => hTauField P τ (vec2 s (flowH P τ s y₀)))
      (hvh.2.1.1.comp (hvec_c.comp (continuous_fst.prodMk hflowH_c)))).comp ((continuous_apply 0).prodMk hy0_c))
  have hPhiV_c : Continuous (phiVert P τ) := continuous_const.mul
    ((hint_joint_cont (fun s x₀ => hTauField P τ (vec2 (flowV P τ s x₀) s))
      (hvh.2.1.1.comp (hvec_sw.comp (continuous_fst.prodMk hflowV_c)))).comp ((continuous_apply 1).prodMk hx0_c))
  have hPhiH_d1_c : Continuous (phiHoriz_d1 P τ) :=
    (continuous_const.mul ((hint_joint_cont (fun s y₀ => hTauField_d1 P τ 1 (vec2 s (flowH P τ s y₀)) * jacH P τ s y₀)
      (((hvh.2.1.2 1).comp (hvec_c.comp (continuous_fst.prodMk hflowH_c))).mul hjacH_c)).comp
      ((continuous_apply 0).prodMk hy0_c))).mul
      ((hjacH_c.comp ((continuous_apply 0).prodMk hy0_c)).inv₀ fun p => (hvarH.1 _ _ _).ne')
  have hPhiV_d0_c : Continuous (phiVert_d0 P τ) :=
    (continuous_const.mul ((hint_joint_cont (fun s x₀ => hTauField_d1 P τ 0 (vec2 (flowV P τ s x₀) s) * jacV P τ s x₀)
      (((hvh.2.1.2 0).comp (hvec_sw.comp (continuous_fst.prodMk hflowV_c))).mul hjacV_c)).comp
      ((continuous_apply 1).prodMk hx0_c))).mul
      ((hjacV_c.comp ((continuous_apply 1).prodMk hx0_c)).inv₀ fun p => (hvarV.1 _ _ _).ne')
  have hPhiH_d0_c : Continuous (phiHoriz_d0 P τ) := (continuous_const.mul hvh.2.1.1).sub (hvh.1.1.1.mul hPhiH_d1_c)
  have hPhiV_d1_c : Continuous (phiVert_d1 P τ) := (continuous_const.mul hvh.2.1.1).add (hvh.1.1.1.mul hPhiV_d0_c)
  have hlagH_dy0 : ∀ x y₀, HasDerivAt
      (fun y => (1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..x, hTauField P τ (vec2 s (flowH P τ s y)))
      ((1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..x, hTauField_d1 P τ 1 (vec2 s (flowH P τ s y₀)) * jacH P τ s y₀) y₀ := fun x y₀ => by
    apply HasDerivAt.const_mul
    let B : ℝ := (160 * K1_mol2D * τ ^ 2) * Real.exp ((60 * K1_mol2D * τ) * |x - (-2)|)
    have hJ_bd : ∀ s ∈ Set.uIcc (-2 : ℝ) x, ∀ y : ℝ, jacH P τ s y ≤ Real.exp ((60 * K1_mol2D * τ) * |x - (-2)|) := fun s hs y => by
      unfold jacH flow1DJac; apply Real.exp_le_exp.mpr
      have hYc := (flow1D_ode hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip (-2) y).2.2.2.2.1
      have hc := hH.2.1.comp (continuous_id.prodMk hYc)
      have hbd := abs_intervalIntegral_le_of_abs_le (hc.intervalIntegrable (-2) s)
        (continuous_const.intervalIntegrable (-2) s) fun u _ => hH.2.2.2.2.1 u _
      rw [intervalIntegral.integral_const, smul_eq_mul, abs_mul, abs_of_nonneg hM.2.2.1, mul_comm] at hbd
      have hs_dist : |s - (-2)| ≤ |x - (-2)| := by
        rcases le_total (-2 : ℝ) x with h | h
        · rw [Set.uIcc_of_le h] at hs; rw [abs_of_nonneg (by linarith [hs.1]), abs_of_nonneg (by linarith)]; linarith [hs.2]
        · rw [Set.uIcc_of_ge h] at hs; rw [abs_sub_comm s (-2), abs_sub_comm x (-2), abs_of_nonneg (by linarith [hs.2]), abs_of_nonneg (by linarith)]; linarith [hs.1]
      exact (le_abs_self _).trans (hbd.trans (mul_le_mul_of_nonneg_left hs_dist hM.2.2.1))
    have hpt_deriv : ∀ (s : ℝ) (y : ℝ), HasDerivAt (fun y' : ℝ => hTauField P τ (vec2 s (flowH P τ s y')))
        (hTauField_d1 P τ 1 (vec2 s (flowH P τ s y)) * jacH P τ s y) y := fun s y => by
      have h0 : HasDerivAt (fun r : ℝ => hTauField P τ (vec2 s (flowH P τ s y) + r • stdBasis2 1))
          (hTauField_d1 P τ 1 (vec2 s (flowH P τ s y))) (flowH P τ s y - flowH P τ s y) := by
        simpa only [sub_self] using hvh.2.2.2.2.2.1 1 (vec2 s (flowH P τ s y))
      have hg : HasDerivAt (fun r : ℝ => r - flowH P τ s y) 1 (flowH P τ s y) := by
        simpa using (hasDerivAt_id' (flowH P τ s y)).sub_const (flowH P τ s y)
      have h := HasDerivAt.comp (h := fun r : ℝ => r - flowH P τ s y) (flowH P τ s y) h0 hg
      change HasDerivAt (fun r => hTauField P τ (vec2 s (flowH P τ s y) + (r - flowH P τ s y) • stdBasis2 1)) _ _ at h
      have hfn : (fun r => hTauField P τ (vec2 s (flowH P τ s y) + (r - flowH P τ s y) • stdBasis2 1)) =
          fun r => hTauField P τ (vec2 s r) := funext fun r => by congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
      rw [hfn, mul_one] at h
      exact HasDerivAt.comp (h := fun y' : ℝ => flowH P τ s y') y h (hvarH.2.2.1 (-2) s y)
    rcases le_total (-2 : ℝ) x with hle | hle
    · simp_rw [intervalIntegral.integral_of_le hle]
      exact (hasDerivAt_integral_of_dominated_loc_of_deriv_le
        (F := fun y s => hTauField P τ (vec2 s (flowH P τ s y)))
        (F' := fun y s => hTauField_d1 P τ 1 (vec2 s (flowH P τ s y)) * jacH P τ s y)
        (bound := fun _ => B) (Metric.ball_mem_nhds y₀ zero_lt_one)
        (Eventually.of_forall fun y => (hvh.2.1.1.comp (hvec_c.comp (continuous_id.prodMk
          (flow1D_ode hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip (-2) y).2.2.2.2.1))).aestronglyMeasurable)
        (((hvh.2.1.1.comp (hvec_c.comp (continuous_id.prodMk
          (flow1D_ode hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip (-2) y₀).2.2.2.2.1))).continuousOn.integrableOn_compact isCompact_Icc).mono_set Set.Ioc_subset_Icc_self)
        (((hvh.2.1.2 1).comp (hvec_c.comp (continuous_id.prodMk
          (flow1D_ode hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip (-2) y₀).2.2.2.2.1))).mul
          (hjacH_c.comp (continuous_id.prodMk continuous_const))).aestronglyMeasurable
        (by filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs y _
            have hJpos : 0 < jacH P τ s y := hvarH.1 (-2) s y
            rw [Real.norm_eq_abs, abs_mul, abs_of_pos hJpos]
            exact mul_le_mul (hhd1_bd 1 _) (hJ_bd s (by rw [Set.uIcc_of_le hle]; exact Set.Ioc_subset_Icc_self hs) y) hJpos.le (by unfold K1_mol2D; positivity))
        (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top))
        (Eventually.of_forall fun s y _ => hpt_deriv s y)).2
    · simp_rw [intervalIntegral.integral_of_ge hle]
      exact (hasDerivAt_integral_of_dominated_loc_of_deriv_le
        (F := fun y s => hTauField P τ (vec2 s (flowH P τ s y)))
        (F' := fun y s => hTauField_d1 P τ 1 (vec2 s (flowH P τ s y)) * jacH P τ s y)
        (bound := fun _ => B) (Metric.ball_mem_nhds y₀ zero_lt_one)
        (Eventually.of_forall fun y => (hvh.2.1.1.comp (hvec_c.comp (continuous_id.prodMk
          (flow1D_ode hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip (-2) y).2.2.2.2.1))).aestronglyMeasurable)
        (((hvh.2.1.1.comp (hvec_c.comp (continuous_id.prodMk
          (flow1D_ode hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip (-2) y₀).2.2.2.2.1))).continuousOn.integrableOn_compact isCompact_Icc).mono_set Set.Ioc_subset_Icc_self)
        (((hvh.2.1.2 1).comp (hvec_c.comp (continuous_id.prodMk
          (flow1D_ode hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip (-2) y₀).2.2.2.2.1))).mul
          (hjacH_c.comp (continuous_id.prodMk continuous_const))).aestronglyMeasurable
        (by filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs y _
            have hJpos : 0 < jacH P τ s y := hvarH.1 (-2) s y
            rw [Real.norm_eq_abs, abs_mul, abs_of_pos hJpos]
            exact mul_le_mul (hhd1_bd 1 _) (hJ_bd s (by rw [Set.uIcc_of_ge hle]; exact Set.Ioc_subset_Icc_self hs) y) hJpos.le (by unfold K1_mol2D; positivity))
        (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top))
        (Eventually.of_forall fun s y _ => hpt_deriv s y)).2.neg
  have hlagV_dx0 : ∀ y x₀, HasDerivAt
      (fun x => (1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..y, hTauField P τ (vec2 (flowV P τ s x) s))
      ((1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..y, hTauField_d1 P τ 0 (vec2 (flowV P τ s x₀) s) * jacV P τ s x₀) x₀ := fun y x₀ => by
    apply HasDerivAt.const_mul
    let B : ℝ := (160 * K1_mol2D * τ ^ 2) * Real.exp ((60 * K1_mol2D * τ) * |y - (-2)|)
    have hJ_bd : ∀ s ∈ Set.uIcc (-2 : ℝ) y, ∀ x : ℝ, jacV P τ s x ≤ Real.exp ((60 * K1_mol2D * τ) * |y - (-2)|) := fun s hs x => by
      unfold jacV flow1DJac; apply Real.exp_le_exp.mpr
      have hXc := (flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) x).2.2.2.2.1
      have hc := hV.2.1.comp (continuous_id.prodMk hXc)
      have hbd := abs_intervalIntegral_le_of_abs_le (hc.intervalIntegrable (-2) s)
        (continuous_const.intervalIntegrable (-2) s) fun u _ => hV.2.2.2.2.1 u _
      rw [intervalIntegral.integral_const, smul_eq_mul, abs_mul, abs_of_nonneg hM.2.2.1, mul_comm] at hbd
      have hs_dist : |s - (-2)| ≤ |y - (-2)| := by
        rcases le_total (-2 : ℝ) y with h | h
        · rw [Set.uIcc_of_le h] at hs; rw [abs_of_nonneg (by linarith [hs.1]), abs_of_nonneg (by linarith)]; linarith [hs.2]
        · rw [Set.uIcc_of_ge h] at hs; rw [abs_sub_comm s (-2), abs_sub_comm y (-2), abs_of_nonneg (by linarith [hs.2]), abs_of_nonneg (by linarith)]; linarith [hs.1]
      exact (le_abs_self _).trans (hbd.trans (mul_le_mul_of_nonneg_left hs_dist hM.2.2.1))
    have hpt_deriv : ∀ (s : ℝ) (x : ℝ), HasDerivAt (fun x' : ℝ => hTauField P τ (vec2 (flowV P τ s x') s))
        (hTauField_d1 P τ 0 (vec2 (flowV P τ s x) s) * jacV P τ s x) x := fun s x => by
      have h0 : HasDerivAt (fun r : ℝ => hTauField P τ (vec2 (flowV P τ s x) s + r • stdBasis2 0))
          (hTauField_d1 P τ 0 (vec2 (flowV P τ s x) s)) (flowV P τ s x - flowV P τ s x) := by
        simpa only [sub_self] using hvh.2.2.2.2.2.1 0 (vec2 (flowV P τ s x) s)
      have hg : HasDerivAt (fun r : ℝ => r - flowV P τ s x) 1 (flowV P τ s x) := by
        simpa using (hasDerivAt_id' (flowV P τ s x)).sub_const (flowV P τ s x)
      have h := HasDerivAt.comp (h := fun r : ℝ => r - flowV P τ s x) (flowV P τ s x) h0 hg
      change HasDerivAt (fun r => hTauField P τ (vec2 (flowV P τ s x) s + (r - flowV P τ s x) • stdBasis2 0)) _ _ at h
      have hfn : (fun r => hTauField P τ (vec2 (flowV P τ s x) s + (r - flowV P τ s x) • stdBasis2 0)) =
          fun r => hTauField P τ (vec2 r s) := funext fun r => by congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
      rw [hfn, mul_one] at h
      exact HasDerivAt.comp (h := fun x' : ℝ => flowV P τ s x') x h (hvarV.2.2.1 (-2) s x)
    rcases le_total (-2 : ℝ) y with hle | hle
    · simp_rw [intervalIntegral.integral_of_le hle]
      exact (hasDerivAt_integral_of_dominated_loc_of_deriv_le
        (F := fun x s => hTauField P τ (vec2 (flowV P τ s x) s))
        (F' := fun x s => hTauField_d1 P τ 0 (vec2 (flowV P τ s x) s) * jacV P τ s x)
        (bound := fun _ => B) (Metric.ball_mem_nhds x₀ zero_lt_one)
        (Eventually.of_forall fun x => (hvh.2.1.1.comp (hvec_sw.comp (continuous_id.prodMk
          (flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) x).2.2.2.2.1))).aestronglyMeasurable)
        (((hvh.2.1.1.comp (hvec_sw.comp (continuous_id.prodMk
          (flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) x₀).2.2.2.2.1))).continuousOn.integrableOn_compact isCompact_Icc).mono_set Set.Ioc_subset_Icc_self)
        (((hvh.2.1.2 0).comp (hvec_sw.comp (continuous_id.prodMk
          (flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) x₀).2.2.2.2.1))).mul
          (hjacV_c.comp (continuous_id.prodMk continuous_const))).aestronglyMeasurable
        (by filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs x _
            have hJpos : 0 < jacV P τ s x := hvarV.1 (-2) s x
            rw [Real.norm_eq_abs, abs_mul, abs_of_pos hJpos]
            exact mul_le_mul (hhd1_bd 0 _) (hJ_bd s (by rw [Set.uIcc_of_le hle]; exact Set.Ioc_subset_Icc_self hs) x) hJpos.le (by unfold K1_mol2D; positivity))
        (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top))
        (Eventually.of_forall fun s x _ => hpt_deriv s x)).2
    · simp_rw [intervalIntegral.integral_of_ge hle]
      exact (hasDerivAt_integral_of_dominated_loc_of_deriv_le
        (F := fun x s => hTauField P τ (vec2 (flowV P τ s x) s))
        (F' := fun x s => hTauField_d1 P τ 0 (vec2 (flowV P τ s x) s) * jacV P τ s x)
        (bound := fun _ => B) (Metric.ball_mem_nhds x₀ zero_lt_one)
        (Eventually.of_forall fun x => (hvh.2.1.1.comp (hvec_sw.comp (continuous_id.prodMk
          (flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) x).2.2.2.2.1))).aestronglyMeasurable)
        (((hvh.2.1.1.comp (hvec_sw.comp (continuous_id.prodMk
          (flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) x₀).2.2.2.2.1))).continuousOn.integrableOn_compact isCompact_Icc).mono_set Set.Ioc_subset_Icc_self)
        (((hvh.2.1.2 0).comp (hvec_sw.comp (continuous_id.prodMk
          (flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) x₀).2.2.2.2.1))).mul
          (hjacV_c.comp (continuous_id.prodMk continuous_const))).aestronglyMeasurable
        (by filter_upwards [ae_restrict_mem measurableSet_Ioc] with s hs x _
            have hJpos : 0 < jacV P τ s x := hvarV.1 (-2) s x
            rw [Real.norm_eq_abs, abs_mul, abs_of_pos hJpos]
            exact mul_le_mul (hhd1_bd 0 _) (hJ_bd s (by rw [Set.uIcc_of_ge hle]; exact Set.Ioc_subset_Icc_self hs) x) hJpos.le (by unfold K1_mol2D; positivity))
        (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top))
        (Eventually.of_forall fun s x _ => hpt_deriv s x)).2.neg
  refine ⟨⟨hPhiH_c, hPhiV_c, hPhiH_d0_c, hPhiH_d1_c, hPhiV_d0_c, hPhiV_d1_c⟩, fun p => ?_⟩
  have hp_eq : vec2 (p 0) (p 1) = p := by ext i; fin_cases i <;> rfl
  have hinv_jacH : flow1DJac (wH_tau P τ) (wHy_tau P τ) (p 0) (-2) (p 1) = (jacH P τ (p 0) (y0Tau P τ (p 0) (p 1)))⁻¹ := by
    have h := hvarH.2.2.2.1 (-2) (p 0) (y0Tau P τ (p 0) (p 1))
    unfold jacH y0Tau at h ⊢; rw [hsgH.2.2.2.1 (-2) (p 0) (p 1)] at h; exact h
  have hinv_jacV : flow1DJac (wV_tau P τ) (wVx_tau P τ) (p 1) (-2) (p 0) = (jacV P τ (p 1) (x0Tau P τ (p 0) (p 1)))⁻¹ := by
    have h := hvarV.2.2.2.1 (-2) (p 1) (x0Tau P τ (p 0) (p 1))
    unfold jacV x0Tau at h ⊢; rw [hsgV.2.2.2.1 (-2) (p 1) (p 0)] at h; exact h
  refine ⟨?_, ?_, ?_, ?_⟩
  · -- `∂₀ phiHoriz`
    let A : ℝ → ℝ := fun s => (1 / 2 : ℝ) * ∫ u in (-2 : ℝ)..(p 0), hTauField P τ (vec2 u (flowH P τ u (y0Tau P τ (p 0 + s) (p 1))))
    let B : ℝ → ℝ := fun s => (1 / 2 : ℝ) * ∫ u in (p 0)..(p 0 + s), hTauField P τ (vec2 u (flowH P τ u (y0Tau P τ (p 0 + s) (p 1))))
    have hsplit : (fun s => phiHoriz P τ (p + s • stdBasis2 0)) = fun s => A s + B s := funext fun s => by
      have h0 : (p + s • stdBasis2 0) 0 = p 0 + s := by simp [stdBasis2]
      have h1 : (p + s • stdBasis2 0) 1 = p 1 := by simp [stdBasis2]
      unfold phiHoriz; rw [h0, h1]; dsimp only [A, B]; rw [← mul_add]
      congr 1
      have hc : Continuous (fun u => hTauField P τ (vec2 u (flowH P τ u (y0Tau P τ (p 0 + s) (p 1))))) :=
        hvh.2.1.1.comp (hvec_c.comp (continuous_id.prodMk (flow1D_ode hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip (-2) _).2.2.2.2.1))
      exact (intervalIntegral.integral_add_adjacent_intervals (hc.intervalIntegrable (-2) (p 0)) (hc.intervalIntegrable (p 0) (p 0 + s))).symm
    have hAd : HasDerivAt A (-vTauField P τ p * phiHoriz_d1 P τ p) 0 := by
      have hy_d : HasDerivAt (fun s : ℝ => y0Tau P τ (p 0 + s) (p 1)) (-vTauField P τ p * (jacH P τ (p 0) (y0Tau P τ (p 0) (p 1)))⁻¹) (0 : ℝ) := by
        have h0 : HasDerivAt (fun s : ℝ => flow1D (wH_tau P τ) s (-2) (p 1))
            (-wH_tau P τ (p 0) (p 1) * flow1DJac (wH_tau P τ) (wHy_tau P τ) (p 0) (-2) (p 1)) (p 0 + 0) := by
          simpa only [add_zero] using hvarH.2.2.2.2.1 (-2) (p 0) (p 1)
        have hg : HasDerivAt (fun s : ℝ => p 0 + s) 1 (0 : ℝ) := by simpa using (hasDerivAt_id' (0 : ℝ)).const_add (p 0)
        have h := HasDerivAt.comp (h := fun s : ℝ => p 0 + s) (0 : ℝ) h0 hg
        change HasDerivAt (fun s : ℝ => y0Tau P τ (p 0 + s) (p 1)) _ (0 : ℝ) at h
        exact h.congr_deriv (by rw [hinv_jacH]; unfold wH_tau; rw [hp_eq, mul_one])
      have houter : HasDerivAt (fun y : ℝ => (1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..(p 0), hTauField P τ (vec2 s (flowH P τ s y)))
          ((1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..(p 0), hTauField_d1 P τ 1 (vec2 s (flowH P τ s (y0Tau P τ (p 0) (p 1)))) * jacH P τ s (y0Tau P τ (p 0) (p 1)))
          (y0Tau P τ (p 0 + 0) (p 1)) := by
        simpa only [add_zero] using hlagH_dy0 (p 0) (y0Tau P τ (p 0) (p 1))
      have hc := HasDerivAt.comp (h := fun s : ℝ => y0Tau P τ (p 0 + s) (p 1)) (0 : ℝ) houter hy_d
      change HasDerivAt A _ (0 : ℝ) at hc
      exact hc.congr_deriv (by unfold phiHoriz_d1; ring)
    have hBd : HasDerivAt B ((1 / 2 : ℝ) * hTauField P τ p) 0 := by
      rw [hasDerivAt_iff_tendsto_slope, Metric.tendsto_nhds]; intro ε hε
      have hG_c : Continuous (fun q : ℝ × ℝ => hTauField P τ (vec2 q.1 (flowH P τ q.1 (y0Tau P τ q.2 (p 1))))) :=
        hvh.2.1.1.comp (hvec_c.comp (continuous_fst.prodMk (hflowH_c.comp (continuous_fst.prodMk
          ((hsgH.2.2.2.2.2 (-2)).comp (continuous_snd.prodMk continuous_const))))))
      have hG0 : hTauField P τ (vec2 (p 0) (flowH P τ (p 0) (y0Tau P τ (p 0) (p 1)))) = hTauField P τ p := by
        unfold flowH y0Tau; rw [hsgH.2.2.2.1 (-2) (p 0) (p 1), hp_eq]
      rcases Metric.continuousAt_iff.mp (hG_c.continuousAt (x := (p 0, p 0))) ε hε with ⟨δ, hδ, hb⟩
      filter_upwards [nhdsWithin_le_nhds (Metric.ball_mem_nhds (0 : ℝ) hδ), self_mem_nhdsWithin] with s hs hne
      have hs_lt : |s| < δ := by simpa [Metric.mem_ball, Real.dist_eq] using hs
      have hs_ne : s ≠ 0 := Set.mem_compl_singleton_iff.mp hne
      have hB0 : B 0 = 0 := by dsimp only [B]; rw [add_zero, intervalIntegral.integral_same, mul_zero]
      rw [Real.dist_eq, slope_def_field, hB0, sub_zero, sub_zero]
      have hdiff : B s / s - (1 / 2 : ℝ) * hTauField P τ p =
          ((1 / 2 : ℝ) / s) * ∫ u in (p 0)..(p 0 + s),
            (hTauField P τ (vec2 u (flowH P τ u (y0Tau P τ (p 0 + s) (p 1)))) - hTauField P τ p) := by
        dsimp only [B]
        have hc : Continuous (fun u : ℝ => hTauField P τ (vec2 u (flowH P τ u (y0Tau P τ (p 0 + s) (p 1))))) :=
          hvh.2.1.1.comp (hvec_c.comp (continuous_id.prodMk (flow1D_ode hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip (-2) _).2.2.2.2.1))
        rw [intervalIntegral.integral_sub (hc.intervalIntegrable (p 0) (p 0 + s)) (continuous_const.intervalIntegrable _ _),
          intervalIntegral.integral_const, smul_eq_mul, add_sub_cancel_left]
        field_simp [hs_ne]
      rw [hdiff, abs_mul, abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
      have hsmall : ∀ u ∈ Set.uIcc (p 0) (p 0 + s),
          |hTauField P τ (vec2 u (flowH P τ u (y0Tau P τ (p 0 + s) (p 1)))) - hTauField P τ p| ≤ ε := fun u hu => by
        have hu_d : dist (u, p 0 + s) (p 0, p 0) < δ := by
          rw [Prod.dist_eq, Real.dist_eq, Real.dist_eq, add_sub_cancel_left]
          refine max_lt ?_ hs_lt
          rcases le_total 0 s with h0s | h0s
          · rw [Set.uIcc_of_le (by linarith)] at hu; rw [abs_of_nonneg (by linarith [hu.1])]; linarith [hu.2, abs_of_nonneg h0s]
          · rw [Set.uIcc_of_ge (by linarith)] at hu; rw [abs_sub_comm u (p 0), abs_of_nonneg (by linarith [hu.2])]; linarith [hu.1, abs_of_nonpos h0s]
        have := hb hu_d; rw [Real.dist_eq, hG0] at this; exact this.le
      have hc : Continuous (fun u : ℝ => hTauField P τ (vec2 u (flowH P τ u (y0Tau P τ (p 0 + s) (p 1)))) - hTauField P τ p) :=
        (hvh.2.1.1.comp (hvec_c.comp (continuous_id.prodMk (flow1D_ode hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip (-2) _).2.2.2.2.1))).sub continuous_const
      have hbd := abs_intervalIntegral_le_of_abs_le (hc.intervalIntegrable (p 0) (p 0 + s)) (continuous_const.intervalIntegrable _ _) hsmall
      rw [intervalIntegral.integral_const, smul_eq_mul, add_sub_cancel_left, abs_mul, abs_of_pos hε] at hbd
      calc (1 / 2 : ℝ) / |s| * _ ≤ (1 / 2 : ℝ) / |s| * (|s| * ε) :=
            mul_le_mul_of_nonneg_left hbd (by positivity)
        _ = ε / 2 := by field_simp [abs_ne_zero.mpr hs_ne]
        _ < ε := half_lt_self hε
    rw [hsplit]; exact (hAd.add hBd).congr_deriv (by unfold phiHoriz_d0; ring)
  · -- `∂₁ phiHoriz`
    have hfn : (fun s => phiHoriz P τ (p + s • stdBasis2 1)) =
        fun s => (1 / 2 : ℝ) * ∫ u in (-2 : ℝ)..(p 0), hTauField P τ (vec2 u (flowH P τ u (y0Tau P τ (p 0) (p 1 + s)))) := funext fun s => by
      have h0 : (p + s • stdBasis2 1) 0 = p 0 := by simp [stdBasis2]
      have h1 : (p + s • stdBasis2 1) 1 = p 1 + s := by simp [stdBasis2]
      unfold phiHoriz; rw [h0, h1]
    rw [hfn]
    have hy_d : HasDerivAt (fun s : ℝ => y0Tau P τ (p 0) (p 1 + s)) ((jacH P τ (p 0) (y0Tau P τ (p 0) (p 1)))⁻¹) (0 : ℝ) := by
      have h0 : HasDerivAt (fun y : ℝ => flow1D (wH_tau P τ) (p 0) (-2) y)
          (flow1DJac (wH_tau P τ) (wHy_tau P τ) (p 0) (-2) (p 1)) (p 1 + 0) := by
        simpa only [add_zero] using hvarH.2.2.1 (p 0) (-2) (p 1)
      have hg : HasDerivAt (fun s : ℝ => p 1 + s) 1 (0 : ℝ) := by simpa using (hasDerivAt_id' (0 : ℝ)).const_add (p 1)
      have h := HasDerivAt.comp (h := fun s : ℝ => p 1 + s) (0 : ℝ) h0 hg
      change HasDerivAt (fun s : ℝ => y0Tau P τ (p 0) (p 1 + s)) _ (0 : ℝ) at h
      exact h.congr_deriv (by rw [hinv_jacH, mul_one])
    have houter : HasDerivAt (fun y : ℝ => (1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..(p 0), hTauField P τ (vec2 s (flowH P τ s y)))
        ((1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..(p 0), hTauField_d1 P τ 1 (vec2 s (flowH P τ s (y0Tau P τ (p 0) (p 1)))) * jacH P τ s (y0Tau P τ (p 0) (p 1)))
        (y0Tau P τ (p 0) (p 1 + 0)) := by
      simpa only [add_zero] using hlagH_dy0 (p 0) (y0Tau P τ (p 0) (p 1))
    have hc := HasDerivAt.comp (h := fun s : ℝ => y0Tau P τ (p 0) (p 1 + s)) (0 : ℝ) houter hy_d
    exact hc.congr_deriv rfl
  · -- `∂₀ phiVert`
    have hfn : (fun s => phiVert P τ (p + s • stdBasis2 0)) =
        fun s => (1 / 2 : ℝ) * ∫ u in (-2 : ℝ)..(p 1), hTauField P τ (vec2 (flowV P τ u (x0Tau P τ (p 0 + s) (p 1))) u) := funext fun s => by
      have h0 : (p + s • stdBasis2 0) 0 = p 0 + s := by simp [stdBasis2]
      have h1 : (p + s • stdBasis2 0) 1 = p 1 := by simp [stdBasis2]
      unfold phiVert; rw [h0, h1]
    rw [hfn]
    have hx_d : HasDerivAt (fun s : ℝ => x0Tau P τ (p 0 + s) (p 1)) ((jacV P τ (p 1) (x0Tau P τ (p 0) (p 1)))⁻¹) (0 : ℝ) := by
      have h0 : HasDerivAt (fun x : ℝ => flow1D (wV_tau P τ) (p 1) (-2) x)
          (flow1DJac (wV_tau P τ) (wVx_tau P τ) (p 1) (-2) (p 0)) (p 0 + 0) := by
        simpa only [add_zero] using hvarV.2.2.1 (p 1) (-2) (p 0)
      have hg : HasDerivAt (fun s : ℝ => p 0 + s) 1 (0 : ℝ) := by simpa using (hasDerivAt_id' (0 : ℝ)).const_add (p 0)
      have h := HasDerivAt.comp (h := fun s : ℝ => p 0 + s) (0 : ℝ) h0 hg
      change HasDerivAt (fun s : ℝ => x0Tau P τ (p 0 + s) (p 1)) _ (0 : ℝ) at h
      exact h.congr_deriv (by rw [hinv_jacV, mul_one])
    have houter : HasDerivAt (fun x : ℝ => (1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..(p 1), hTauField P τ (vec2 (flowV P τ s x) s))
        ((1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..(p 1), hTauField_d1 P τ 0 (vec2 (flowV P τ s (x0Tau P τ (p 0) (p 1))) s) * jacV P τ s (x0Tau P τ (p 0) (p 1)))
        (x0Tau P τ (p 0 + 0) (p 1)) := by
      simpa only [add_zero] using hlagV_dx0 (p 1) (x0Tau P τ (p 0) (p 1))
    have hc := HasDerivAt.comp (h := fun s : ℝ => x0Tau P τ (p 0 + s) (p 1)) (0 : ℝ) houter hx_d
    exact hc.congr_deriv rfl
  · -- `∂₁ phiVert`
    let A : ℝ → ℝ := fun s => (1 / 2 : ℝ) * ∫ u in (-2 : ℝ)..(p 1), hTauField P τ (vec2 (flowV P τ u (x0Tau P τ (p 0) (p 1 + s))) u)
    let B : ℝ → ℝ := fun s => (1 / 2 : ℝ) * ∫ u in (p 1)..(p 1 + s), hTauField P τ (vec2 (flowV P τ u (x0Tau P τ (p 0) (p 1 + s))) u)
    have hsplit : (fun s => phiVert P τ (p + s • stdBasis2 1)) = fun s => A s + B s := funext fun s => by
      have h0 : (p + s • stdBasis2 1) 0 = p 0 := by simp [stdBasis2]
      have h1 : (p + s • stdBasis2 1) 1 = p 1 + s := by simp [stdBasis2]
      unfold phiVert; rw [h0, h1]; dsimp only [A, B]; rw [← mul_add]
      congr 1
      have hc : Continuous (fun u => hTauField P τ (vec2 (flowV P τ u (x0Tau P τ (p 0) (p 1 + s))) u)) :=
        hvh.2.1.1.comp (hvec_sw.comp (continuous_id.prodMk (flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) _).2.2.2.2.1))
      exact (intervalIntegral.integral_add_adjacent_intervals (hc.intervalIntegrable (-2) (p 1)) (hc.intervalIntegrable (p 1) (p 1 + s))).symm
    have hAd : HasDerivAt A (vTauField P τ p * phiVert_d0 P τ p) 0 := by
      have hx_d : HasDerivAt (fun s : ℝ => x0Tau P τ (p 0) (p 1 + s)) (vTauField P τ p * (jacV P τ (p 1) (x0Tau P τ (p 0) (p 1)))⁻¹) (0 : ℝ) := by
        have h0 : HasDerivAt (fun s : ℝ => flow1D (wV_tau P τ) s (-2) (p 0))
            (-wV_tau P τ (p 1) (p 0) * flow1DJac (wV_tau P τ) (wVx_tau P τ) (p 1) (-2) (p 0)) (p 1 + 0) := by
          simpa only [add_zero] using hvarV.2.2.2.2.1 (-2) (p 1) (p 0)
        have hg : HasDerivAt (fun s : ℝ => p 1 + s) 1 (0 : ℝ) := by simpa using (hasDerivAt_id' (0 : ℝ)).const_add (p 1)
        have h := HasDerivAt.comp (h := fun s : ℝ => p 1 + s) (0 : ℝ) h0 hg
        change HasDerivAt (fun s : ℝ => x0Tau P τ (p 0) (p 1 + s)) _ (0 : ℝ) at h
        exact h.congr_deriv (by rw [hinv_jacV]; unfold wV_tau; rw [hp_eq, neg_neg, mul_one])
      have houter : HasDerivAt (fun x : ℝ => (1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..(p 1), hTauField P τ (vec2 (flowV P τ s x) s))
          ((1 / 2 : ℝ) * ∫ s in (-2 : ℝ)..(p 1), hTauField_d1 P τ 0 (vec2 (flowV P τ s (x0Tau P τ (p 0) (p 1))) s) * jacV P τ s (x0Tau P τ (p 0) (p 1)))
          (x0Tau P τ (p 0) (p 1 + 0)) := by
        simpa only [add_zero] using hlagV_dx0 (p 1) (x0Tau P τ (p 0) (p 1))
      have hc := HasDerivAt.comp (h := fun s : ℝ => x0Tau P τ (p 0) (p 1 + s)) (0 : ℝ) houter hx_d
      change HasDerivAt A _ (0 : ℝ) at hc
      exact hc.congr_deriv (by unfold phiVert_d0; ring)
    have hBd : HasDerivAt B ((1 / 2 : ℝ) * hTauField P τ p) 0 := by
      rw [hasDerivAt_iff_tendsto_slope, Metric.tendsto_nhds]; intro ε hε
      have hG_c : Continuous (fun q : ℝ × ℝ => hTauField P τ (vec2 (flowV P τ q.1 (x0Tau P τ (p 0) q.2)) q.1)) :=
        hvh.2.1.1.comp (hvec_sw.comp (continuous_fst.prodMk (hflowV_c.comp (continuous_fst.prodMk
          ((hsgV.2.2.2.2.2 (-2)).comp (continuous_snd.prodMk continuous_const))))))
      have hG0 : hTauField P τ (vec2 (flowV P τ (p 1) (x0Tau P τ (p 0) (p 1))) (p 1)) = hTauField P τ p := by
        unfold flowV x0Tau; rw [hsgV.2.2.2.1 (-2) (p 1) (p 0), hp_eq]
      rcases Metric.continuousAt_iff.mp (hG_c.continuousAt (x := (p 1, p 1))) ε hε with ⟨δ, hδ, hb⟩
      filter_upwards [nhdsWithin_le_nhds (Metric.ball_mem_nhds (0 : ℝ) hδ), self_mem_nhdsWithin] with s hs hne
      have hs_lt : |s| < δ := by simpa [Metric.mem_ball, Real.dist_eq] using hs
      have hs_ne : s ≠ 0 := Set.mem_compl_singleton_iff.mp hne
      have hB0 : B 0 = 0 := by dsimp only [B]; rw [add_zero, intervalIntegral.integral_same, mul_zero]
      rw [Real.dist_eq, slope_def_field, hB0, sub_zero, sub_zero]
      have hdiff : B s / s - (1 / 2 : ℝ) * hTauField P τ p =
          ((1 / 2 : ℝ) / s) * ∫ u in (p 1)..(p 1 + s),
            (hTauField P τ (vec2 (flowV P τ u (x0Tau P τ (p 0) (p 1 + s))) u) - hTauField P τ p) := by
        dsimp only [B]
        have hc : Continuous (fun u : ℝ => hTauField P τ (vec2 (flowV P τ u (x0Tau P τ (p 0) (p 1 + s))) u)) :=
          hvh.2.1.1.comp (hvec_sw.comp (continuous_id.prodMk (flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) _).2.2.2.2.1))
        rw [intervalIntegral.integral_sub (hc.intervalIntegrable (p 1) (p 1 + s)) (continuous_const.intervalIntegrable _ _),
          intervalIntegral.integral_const, smul_eq_mul, add_sub_cancel_left]
        field_simp [hs_ne]
      rw [hdiff, abs_mul, abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
      have hsmall : ∀ u ∈ Set.uIcc (p 1) (p 1 + s),
          |hTauField P τ (vec2 (flowV P τ u (x0Tau P τ (p 0) (p 1 + s))) u) - hTauField P τ p| ≤ ε := fun u hu => by
        have hu_d : dist (u, p 1 + s) (p 1, p 1) < δ := by
          rw [Prod.dist_eq, Real.dist_eq, Real.dist_eq, add_sub_cancel_left]
          refine max_lt ?_ hs_lt
          rcases le_total 0 s with h0s | h0s
          · rw [Set.uIcc_of_le (by linarith)] at hu; rw [abs_of_nonneg (by linarith [hu.1])]; linarith [hu.2, abs_of_nonneg h0s]
          · rw [Set.uIcc_of_ge (by linarith)] at hu; rw [abs_sub_comm u (p 1), abs_of_nonneg (by linarith [hu.2])]; linarith [hu.1, abs_of_nonpos h0s]
        have := hb hu_d; rw [Real.dist_eq, hG0] at this; exact this.le
      have hc : Continuous (fun u : ℝ => hTauField P τ (vec2 (flowV P τ u (x0Tau P τ (p 0) (p 1 + s))) u) - hTauField P τ p) :=
        (hvh.2.1.1.comp (hvec_sw.comp (continuous_id.prodMk (flow1D_ode hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip (-2) _).2.2.2.2.1))).sub continuous_const
      have hbd := abs_intervalIntegral_le_of_abs_le (hc.intervalIntegrable (p 1) (p 1 + s)) (continuous_const.intervalIntegrable _ _) hsmall
      rw [intervalIntegral.integral_const, smul_eq_mul, add_sub_cancel_left, abs_mul, abs_of_pos hε] at hbd
      calc (1 / 2 : ℝ) / |s| * _ ≤ (1 / 2 : ℝ) / |s| * (|s| * ε) :=
            mul_le_mul_of_nonneg_left hbd (by positivity)
        _ = ε / 2 := by field_simp [abs_ne_zero.mpr hs_ne]
        _ < ε := half_lt_self hε
    rw [hsplit]; exact (hAd.add hBd).congr_deriv (by unfold phiVert_d1; ring)

/-! ## Section 4: Transverse Lift, Diffeomorphism Product, and Slice-Paired `L¹` Bounds -/

private theorem pair_x_slice_L1 {L τ : ℝ} (_hL : 0 < L) (hτ0 : 0 < τ) (P : Packing L)
    (hH_c : Continuous (phiHoriz_d1 P τ))
    (hslice_H : ∀ x : ℝ, Integrable (fun y => |phiHoriz_d1 P τ (vec2 x y)|) volume ∧
      ∫ y : ℝ, |phiHoriz_d1 P τ (vec2 x y)| ≤ 20 * C_con * τ * wastedArea P)
    (f f' : (Fin 2 → ℝ) → ℝ) (Cf : ℝ) (hfc : Continuous f) (hf'c : Continuous f')
    (hfd : ∀ p, HasDerivAt (fun s : ℝ => f (p + s • stdBasis2 1)) (f' p) 0)
    (hfs : ∀ p, L + 1 ≤ max |p 0| |p 1| → f p = 0)
    (hf'i : Integrable f' volume) (hf'L1 : ∫ p, |f' p| ≤ Cf) (_hCf : 0 ≤ Cf) :
    Integrable (fun p => |f p * phiHoriz_d1 P τ p|) volume ∧
      ∫ p : Fin 2 → ℝ, |f p * phiHoriz_d1 P τ p| ≤ ((1 / 2 : ℝ) * Cf) * (20 * C_con * τ * wastedArea P) := by
  let D := wastedArea P
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
    continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
  have hf'_prod : Integrable (fun q : ℝ × ℝ => |f' (vec2 q.1 q.2)|) volume := by
    have h := fin2EquivProd_measurePreserving.symm.integrable_comp_of_integrable hf'i.abs
    refine h.congr (Eventually.of_forall fun q => ?_)
    have heq : fin2EquivProd.symm q = vec2 q.1 q.2 := by ext i; fin_cases i <;> rfl
    rw [Function.comp_apply, heq]
  have hftc : ∀ x y, |f (vec2 x y)| ≤ (1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 x t)| := fun x y =>
    ftc_1d_abs_le_half_L1 (R := L + 1) (by linarith)
      (fun s => by
        have h0 : HasDerivAt (fun r : ℝ => f (vec2 x s + r • stdBasis2 1)) (f' (vec2 x s)) (s - s) := by
          simpa only [sub_self] using hfd (vec2 x s)
        have hg : HasDerivAt (fun r : ℝ => r - s) 1 s := by simpa using (hasDerivAt_id' s).sub_const s
        have h := HasDerivAt.comp (h := fun r : ℝ => r - s) s h0 hg
        change HasDerivAt (fun r => f (vec2 x s + (r - s) • stdBasis2 1)) _ s at h
        have hfn : (fun r => f (vec2 x s + (r - s) • stdBasis2 1)) = fun r => f (vec2 x r) := funext fun r => by
          congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rw [hfn] at h; exact h.congr_deriv (mul_one _))
      (hf'c.comp (hvec_c.comp (continuous_const.prodMk continuous_id)))
      (fun s hs => hfs (vec2 x s) (le_trans hs (le_max_right _ _))) y
  have h20 : 0 ≤ 20 * C_con * τ * D := by have := C_con_pos; positivity
  have hprod_int : Integrable (fun q : ℝ × ℝ => |f (vec2 q.1 q.2) * phiHoriz_d1 P τ (vec2 q.1 q.2)|) volume := by
    rw [Measure.volume_eq_prod]
    have hcc : Continuous (fun q : ℝ × ℝ => |f (vec2 q.1 q.2) * phiHoriz_d1 P τ (vec2 q.1 q.2)|) :=
      ((hfc.comp hvec_c).mul (hH_c.comp hvec_c)).abs
    refine ⟨hcc.aestronglyMeasurable, ?_⟩
    have hlin : ∫⁻ q : ℝ × ℝ, ENNReal.ofReal |f (vec2 q.1 q.2) * phiHoriz_d1 P τ (vec2 q.1 q.2)| ∂(volume.prod volume) < ⊤ := by
      rw [lintegral_prod (f := fun q : ℝ × ℝ => ENNReal.ofReal |f (vec2 q.1 q.2) * phiHoriz_d1 P τ (vec2 q.1 q.2)|)
        (ENNReal.measurable_ofReal.comp hcc.measurable).aemeasurable]
      have hle_x : ∀ x : ℝ, ∫⁻ y : ℝ, ENNReal.ofReal |f (vec2 x y) * phiHoriz_d1 P τ (vec2 x y)| ≤
          ENNReal.ofReal (((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 x t)|) * (20 * C_con * τ * D)) := fun x => by
        calc _ ≤ ∫⁻ y : ℝ, ENNReal.ofReal (((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 x t)|) * |phiHoriz_d1 P τ (vec2 x y)|) :=
              lintegral_mono fun y => ENNReal.ofReal_le_ofReal (by rw [abs_mul]; exact mul_le_mul_of_nonneg_right (hftc x y) (abs_nonneg _))
          _ = ENNReal.ofReal ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 x t)|) * ∫⁻ y : ℝ, ENNReal.ofReal |phiHoriz_d1 P τ (vec2 x y)| := by
              simp_rw [ENNReal.ofReal_mul (p := (1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 x t)|) (mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _))]
              exact lintegral_const_mul _ (ENNReal.measurable_ofReal.comp ((hH_c.comp (hvec_c.comp (continuous_const.prodMk continuous_id))).abs.measurable))
          _ ≤ ENNReal.ofReal ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 x t)|) * ENNReal.ofReal (20 * C_con * τ * D) := by
              gcongr
              rw [← ofReal_integral_eq_lintegral_ofReal (hslice_H x).1 (Eventually.of_forall fun _ => abs_nonneg _)]
              exact ENNReal.ofReal_le_ofReal (hslice_H x).2
          _ = _ := (ENNReal.ofReal_mul (mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _))).symm
      have htot : (∫⁻ x : ℝ, ∫⁻ y : ℝ, ENNReal.ofReal |f (vec2 x y) * phiHoriz_d1 P τ (vec2 x y)|) ≤
          ENNReal.ofReal (((1 / 2 : ℝ) * Cf) * (20 * C_con * τ * D)) := by
        calc _ ≤ ∫⁻ x : ℝ, ENNReal.ofReal (((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 x t)|) * (20 * C_con * τ * D)) :=
              lintegral_mono hle_x
          _ = ENNReal.ofReal (∫ x : ℝ, ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 x t)|) * (20 * C_con * τ * D)) :=
              (ofReal_integral_eq_lintegral_ofReal
                (((Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf'_prod).integral_prod_left.const_mul (1 / 2 : ℝ)).mul_const _)
                (Eventually.of_forall fun _ => mul_nonneg (mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _)) h20)).symm
          _ ≤ ENNReal.ofReal (((1 / 2 : ℝ) * Cf) * (20 * C_con * τ * D)) := by
              apply ENNReal.ofReal_le_ofReal
              rw [integral_mul_const, integral_const_mul,
                ← integral_prod (f := fun q : ℝ × ℝ => |f' (vec2 q.1 q.2)|) (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf'_prod),
                ← Measure.volume_eq_prod]
              have hback : ∫ q : ℝ × ℝ, |f' (vec2 q.1 q.2)| = ∫ p : Fin 2 → ℝ, |f' p| := by
                rw [← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |f' (vec2 q.1 q.2)|)]
                congr 1; funext p; rw [vec2_fin2EquivProd]
              rw [hback]; exact mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hf'L1 (by norm_num)) h20
      exact lt_of_le_of_lt htot ENNReal.ofReal_lt_top
    simpa [HasFiniteIntegral, Real.eNorm_eq_ofReal_abs, abs_abs] using hlin
  have hint : Integrable (fun p => |f p * phiHoriz_d1 P τ p|) volume := by
    have h := fin2EquivProd_measurePreserving.integrable_comp_of_integrable hprod_int
    refine h.congr (Eventually.of_forall fun p => ?_); rw [Function.comp_apply, vec2_fin2EquivProd]
  refine ⟨hint, ?_⟩
  have hcomp : ∫ p : Fin 2 → ℝ, |f p * phiHoriz_d1 P τ p| =
      ∫ q : ℝ × ℝ, |f (vec2 q.1 q.2) * phiHoriz_d1 P τ (vec2 q.1 q.2)| := by
    rw [← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |f (vec2 q.1 q.2) * phiHoriz_d1 P τ (vec2 q.1 q.2)|)]
    congr 1; funext p; rw [vec2_fin2EquivProd]
  rw [hcomp, Measure.volume_eq_prod, integral_prod _ (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod_int)]
  calc ∫ x : ℝ, ∫ y : ℝ, |f (vec2 x y) * phiHoriz_d1 P τ (vec2 x y)|
      ≤ ∫ x : ℝ, ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 x t)|) * (20 * C_con * τ * D) := by
        refine integral_mono (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod_int).integral_prod_left
          (((Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf'_prod).integral_prod_left.const_mul (1 / 2 : ℝ)).mul_const _) fun x => ?_
        have hslice_prod : Integrable (fun y => |f (vec2 x y) * phiHoriz_d1 P τ (vec2 x y)|) volume :=
          ((hslice_H x).1.const_mul ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 x t)|)).mono'
            (((hfc.comp (hvec_c.comp (continuous_const.prodMk continuous_id))).mul
              (hH_c.comp (hvec_c.comp (continuous_const.prodMk continuous_id)))).abs.aestronglyMeasurable)
            (Eventually.of_forall fun y => by
              rw [Real.norm_eq_abs, abs_abs, abs_mul]; exact mul_le_mul_of_nonneg_right (hftc x y) (abs_nonneg _))
        calc ∫ y : ℝ, |f (vec2 x y) * phiHoriz_d1 P τ (vec2 x y)|
            ≤ ∫ y : ℝ, ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 x t)|) * |phiHoriz_d1 P τ (vec2 x y)| :=
              integral_mono hslice_prod ((hslice_H x).1.const_mul _) fun y => by
                rw [abs_mul]; exact mul_le_mul_of_nonneg_right (hftc x y) (abs_nonneg _)
          _ = ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 x t)|) * ∫ y : ℝ, |phiHoriz_d1 P τ (vec2 x y)| := integral_const_mul _ _
          _ ≤ ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 x t)|) * (20 * C_con * τ * D) :=
              mul_le_mul_of_nonneg_left (hslice_H x).2 (mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _))
    _ = ((1 / 2 : ℝ) * ∫ q : ℝ × ℝ, |f' (vec2 q.1 q.2)|) * (20 * C_con * τ * D) := by
        rw [integral_mul_const, integral_const_mul,
          ← integral_prod (f := fun q : ℝ × ℝ => |f' (vec2 q.1 q.2)|) (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf'_prod),
          ← Measure.volume_eq_prod]
    _ ≤ ((1 / 2 : ℝ) * Cf) * (20 * C_con * τ * D) := by
        have hback : ∫ q : ℝ × ℝ, |f' (vec2 q.1 q.2)| = ∫ p : Fin 2 → ℝ, |f' p| := by
          rw [← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |f' (vec2 q.1 q.2)|)]
          congr 1; funext p; rw [vec2_fin2EquivProd]
        rw [hback]; exact mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hf'L1 (by norm_num)) h20

private theorem pair_y_slice_L1 {L τ : ℝ} (_hL : 0 < L) (hτ0 : 0 < τ) (P : Packing L)
    (hV_c : Continuous (phiVert_d0 P τ))
    (hslice_V : ∀ y : ℝ, Integrable (fun x => |phiVert_d0 P τ (vec2 x y)|) volume ∧
      ∫ x : ℝ, |phiVert_d0 P τ (vec2 x y)| ≤ 20 * C_con * τ * wastedArea P)
    (f f' : (Fin 2 → ℝ) → ℝ) (Cf : ℝ) (hfc : Continuous f) (hf'c : Continuous f')
    (hfd : ∀ p, HasDerivAt (fun s : ℝ => f (p + s • stdBasis2 0)) (f' p) 0)
    (hfs : ∀ p, L + 1 ≤ max |p 0| |p 1| → f p = 0)
    (hf'i : Integrable f' volume) (hf'L1 : ∫ p, |f' p| ≤ Cf) (_hCf : 0 ≤ Cf) :
    Integrable (fun p => |f p * phiVert_d0 P τ p|) volume ∧
      ∫ p : Fin 2 → ℝ, |f p * phiVert_d0 P τ p| ≤ ((1 / 2 : ℝ) * Cf) * (20 * C_con * τ * wastedArea P) := by
  let D := wastedArea P
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
    continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
  have hf'_prod : Integrable (fun q : ℝ × ℝ => |f' (vec2 q.1 q.2)|) volume := by
    have h := fin2EquivProd_measurePreserving.symm.integrable_comp_of_integrable hf'i.abs
    refine h.congr (Eventually.of_forall fun q => ?_)
    have heq : fin2EquivProd.symm q = vec2 q.1 q.2 := by ext i; fin_cases i <;> rfl
    rw [Function.comp_apply, heq]
  have hftc : ∀ x y, |f (vec2 x y)| ≤ (1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 t y)| := fun x y =>
    ftc_1d_abs_le_half_L1 (R := L + 1) (by linarith)
      (fun s => by
        have h0 : HasDerivAt (fun r : ℝ => f (vec2 s y + r • stdBasis2 0)) (f' (vec2 s y)) (s - s) := by
          simpa only [sub_self] using hfd (vec2 s y)
        have hg : HasDerivAt (fun r : ℝ => r - s) 1 s := by simpa using (hasDerivAt_id' s).sub_const s
        have h := HasDerivAt.comp (h := fun r : ℝ => r - s) s h0 hg
        change HasDerivAt (fun r => f (vec2 s y + (r - s) • stdBasis2 0)) _ s at h
        have hfn : (fun r => f (vec2 s y + (r - s) • stdBasis2 0)) = fun r => f (vec2 r y) := funext fun r => by
          congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rw [hfn] at h; exact h.congr_deriv (mul_one _))
      (hf'c.comp (hvec_c.comp (continuous_id.prodMk continuous_const)))
      (fun s hs => hfs (vec2 s y) (le_trans hs (le_max_left _ _))) x
  have h20 : 0 ≤ 20 * C_con * τ * D := by have := C_con_pos; positivity
  have hprod_int : Integrable (fun q : ℝ × ℝ => |f (vec2 q.1 q.2) * phiVert_d0 P τ (vec2 q.1 q.2)|) volume := by
    rw [Measure.volume_eq_prod]
    have hcc : Continuous (fun q : ℝ × ℝ => |f (vec2 q.1 q.2) * phiVert_d0 P τ (vec2 q.1 q.2)|) :=
      ((hfc.comp hvec_c).mul (hV_c.comp hvec_c)).abs
    refine ⟨hcc.aestronglyMeasurable, ?_⟩
    have hlin : ∫⁻ q : ℝ × ℝ, ENNReal.ofReal |f (vec2 q.1 q.2) * phiVert_d0 P τ (vec2 q.1 q.2)| ∂(volume.prod volume) < ⊤ := by
      rw [lintegral_prod_symm (f := fun q : ℝ × ℝ => ENNReal.ofReal |f (vec2 q.1 q.2) * phiVert_d0 P τ (vec2 q.1 q.2)|)
        (ENNReal.measurable_ofReal.comp hcc.measurable).aemeasurable]
      have hle_y : ∀ y : ℝ, ∫⁻ x : ℝ, ENNReal.ofReal |f (vec2 x y) * phiVert_d0 P τ (vec2 x y)| ≤
          ENNReal.ofReal (((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 t y)|) * (20 * C_con * τ * D)) := fun y => by
        calc _ ≤ ∫⁻ x : ℝ, ENNReal.ofReal (((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 t y)|) * |phiVert_d0 P τ (vec2 x y)|) :=
              lintegral_mono fun x => ENNReal.ofReal_le_ofReal (by rw [abs_mul]; exact mul_le_mul_of_nonneg_right (hftc x y) (abs_nonneg _))
          _ = ENNReal.ofReal ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 t y)|) * ∫⁻ x : ℝ, ENNReal.ofReal |phiVert_d0 P τ (vec2 x y)| := by
              simp_rw [ENNReal.ofReal_mul (p := (1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 t y)|) (mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _))]
              exact lintegral_const_mul _ (ENNReal.measurable_ofReal.comp ((hV_c.comp (hvec_c.comp (continuous_id.prodMk continuous_const))).abs.measurable))
          _ ≤ ENNReal.ofReal ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 t y)|) * ENNReal.ofReal (20 * C_con * τ * D) := by
              gcongr
              rw [← ofReal_integral_eq_lintegral_ofReal (hslice_V y).1 (Eventually.of_forall fun _ => abs_nonneg _)]
              exact ENNReal.ofReal_le_ofReal (hslice_V y).2
          _ = _ := (ENNReal.ofReal_mul (mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _))).symm
      have htot : (∫⁻ y : ℝ, ∫⁻ x : ℝ, ENNReal.ofReal |f (vec2 x y) * phiVert_d0 P τ (vec2 x y)|) ≤
          ENNReal.ofReal (((1 / 2 : ℝ) * Cf) * (20 * C_con * τ * D)) := by
        calc _ ≤ ∫⁻ y : ℝ, ENNReal.ofReal (((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 t y)|) * (20 * C_con * τ * D)) :=
              lintegral_mono hle_y
          _ = ENNReal.ofReal (∫ y : ℝ, ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 t y)|) * (20 * C_con * τ * D)) :=
              (ofReal_integral_eq_lintegral_ofReal
                (((Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf'_prod).integral_prod_right.const_mul (1 / 2 : ℝ)).mul_const _)
                (Eventually.of_forall fun _ => mul_nonneg (mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _)) h20)).symm
          _ ≤ ENNReal.ofReal (((1 / 2 : ℝ) * Cf) * (20 * C_con * τ * D)) := by
              apply ENNReal.ofReal_le_ofReal
              rw [integral_mul_const, integral_const_mul,
                ← integral_prod_symm (f := fun q : ℝ × ℝ => |f' (vec2 q.1 q.2)|) (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf'_prod),
                ← Measure.volume_eq_prod]
              have hback : ∫ q : ℝ × ℝ, |f' (vec2 q.1 q.2)| = ∫ p : Fin 2 → ℝ, |f' p| := by
                rw [← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |f' (vec2 q.1 q.2)|)]
                congr 1; funext p; rw [vec2_fin2EquivProd]
              rw [hback]; exact mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hf'L1 (by norm_num)) h20
      exact lt_of_le_of_lt htot ENNReal.ofReal_lt_top
    simpa [HasFiniteIntegral, Real.eNorm_eq_ofReal_abs, abs_abs] using hlin
  have hint : Integrable (fun p => |f p * phiVert_d0 P τ p|) volume := by
    have h := fin2EquivProd_measurePreserving.integrable_comp_of_integrable hprod_int
    refine h.congr (Eventually.of_forall fun p => ?_); rw [Function.comp_apply, vec2_fin2EquivProd]
  refine ⟨hint, ?_⟩
  have hcomp : ∫ p : Fin 2 → ℝ, |f p * phiVert_d0 P τ p| =
      ∫ q : ℝ × ℝ, |f (vec2 q.1 q.2) * phiVert_d0 P τ (vec2 q.1 q.2)| := by
    rw [← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |f (vec2 q.1 q.2) * phiVert_d0 P τ (vec2 q.1 q.2)|)]
    congr 1; funext p; rw [vec2_fin2EquivProd]
  rw [hcomp, Measure.volume_eq_prod, integral_prod_symm _ (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod_int)]
  calc ∫ y : ℝ, ∫ x : ℝ, |f (vec2 x y) * phiVert_d0 P τ (vec2 x y)|
      ≤ ∫ y : ℝ, ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 t y)|) * (20 * C_con * τ * D) := by
        refine integral_mono (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod_int).integral_prod_right
          (((Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf'_prod).integral_prod_right.const_mul (1 / 2 : ℝ)).mul_const _) fun y => ?_
        have hslice_prod : Integrable (fun x => |f (vec2 x y) * phiVert_d0 P τ (vec2 x y)|) volume :=
          ((hslice_V y).1.const_mul ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 t y)|)).mono'
            (((hfc.comp (hvec_c.comp (continuous_id.prodMk continuous_const))).mul
              (hV_c.comp (hvec_c.comp (continuous_id.prodMk continuous_const)))).abs.aestronglyMeasurable)
            (Eventually.of_forall fun x => by
              rw [Real.norm_eq_abs, abs_abs, abs_mul]; exact mul_le_mul_of_nonneg_right (hftc x y) (abs_nonneg _))
        calc ∫ x : ℝ, |f (vec2 x y) * phiVert_d0 P τ (vec2 x y)|
            ≤ ∫ x : ℝ, ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 t y)|) * |phiVert_d0 P τ (vec2 x y)| :=
              integral_mono hslice_prod ((hslice_V y).1.const_mul _) fun x => by
                rw [abs_mul]; exact mul_le_mul_of_nonneg_right (hftc x y) (abs_nonneg _)
          _ = ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 t y)|) * ∫ x : ℝ, |phiVert_d0 P τ (vec2 x y)| := integral_const_mul _ _
          _ ≤ ((1 / 2 : ℝ) * ∫ t : ℝ, |f' (vec2 t y)|) * (20 * C_con * τ * D) :=
              mul_le_mul_of_nonneg_left (hslice_V y).2 (mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _))
    _ = ((1 / 2 : ℝ) * ∫ q : ℝ × ℝ, |f' (vec2 q.1 q.2)|) * (20 * C_con * τ * D) := by
        rw [integral_mul_const, integral_const_mul,
          ← integral_prod_symm (f := fun q : ℝ × ℝ => |f' (vec2 q.1 q.2)|) (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hf'_prod),
          ← Measure.volume_eq_prod]
    _ ≤ ((1 / 2 : ℝ) * Cf) * (20 * C_con * τ * D) := by
        have hback : ∫ q : ℝ × ℝ, |f' (vec2 q.1 q.2)| = ∫ p : Fin 2 → ℝ, |f' p| := by
          rw [← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |f' (vec2 q.1 q.2)|)]
          congr 1; funext p; rw [vec2_fin2EquivProd]
        rw [hback]; exact mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hf'L1 (by norm_num)) h20

private def lagrangianA {L : ℝ} (P : Packing L) (τ : ℝ) (x₀ : ℝ) : ℝ :=
  (1 / 2 : ℝ) * ∫ s in Set.Icc (-(L + 2)) (L + 2), |hTauField_d1 P τ 0 (vec2 (flowV P τ s x₀) s)| * jacV P τ s x₀

private def lagrangianB {L : ℝ} (P : Packing L) (τ : ℝ) (y₀ : ℝ) : ℝ :=
  (1 / 2 : ℝ) * ∫ s in Set.Icc (-(L + 2)) (L + 2), |hTauField_d1 P τ 1 (vec2 s (flowH P τ s y₀))| * jacH P τ s y₀

private theorem lagrangianB_bound {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) :
    Integrable (lagrangianB P τ) volume ∧ ∫ y₀, lagrangianB P τ y₀ ≤ 20 * C_con * τ * wastedArea P := by
  have hvh := vTau_hTau_props hL hτ0 hτ1 P
  have hode := wHV_tau_ode_hyps hL hτ0 hτ1 P
  have hM := hode.1; have hH := hode.2.1
  have hwH_lip : ∀ t y₁ y₂, |wH_tau P τ t y₁ - wH_tau P τ t y₂| ≤ (60 * K1_mol2D * τ) * |y₁ - y₂| := fun t y₁ y₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun y _ => (hH.2.2.2.1 t y).differentiableAt)
      (fun y _ => by rw [(hH.2.2.2.1 t y).deriv, Real.norm_eq_abs]; exact hH.2.2.2.2.1 t y)
      convex_univ (Set.mem_univ y₂) (Set.mem_univ y₁)
    simpa [Real.norm_eq_abs] using h
  have hsgH := flow1D_semigroup_and_lip hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip
  have hvarH := flow1D_variational_derivs hH.1 hH.2.1 hM.1 hM.2.2.1 hM.2.2.2 hH.2.2.1 hH.2.2.2.1 hH.2.2.2.2.1 hH.2.2.2.2.2
  have hcovH := fun x => flow1D_changeOfVariables_and_liouville hH.1 hH.2.1 hM.1 hM.2.2.1 hM.2.2.2 hH.2.2.1 hH.2.2.2.1 hH.2.2.2.2.1 hH.2.2.2.2.2 (-2) x
  have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
    continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
  let R : ℝ := L + 2
  have hflowH_c : Continuous (fun q : ℝ × ℝ => flowH P τ q.1 q.2) := hsgH.2.2.2.2.1 (-2)
  have hjacH_c : Continuous (fun q : ℝ × ℝ => jacH P τ q.1 q.2) := by
    have hrew : (fun q : ℝ × ℝ => jacH P τ q.1 q.2) = fun q => (flow1DJac (wH_tau P τ) (wHy_tau P τ) q.1 (-2) (flowH P τ q.1 q.2))⁻¹ :=
      funext fun q => by unfold jacH flowH; rw [hvarH.2.2.2.1, inv_inv]
    rw [hrew]; exact ((hvarH.2.2.2.2.2 (-2)).comp (continuous_fst.prodMk hflowH_c)).inv₀ fun q => (hvarH.1 _ _ _).ne'
  have hB_prod : Integrable (fun q : ℝ × ℝ => |hTauField_d1 P τ 1 (vec2 q.1 (flowH P τ q.1 q.2))| * jacH P τ q.1 q.2)
      ((volume.restrict (Set.Icc (-R) R)).prod volume) := by
    have hcont : Continuous (fun q : ℝ × ℝ => |hTauField_d1 P τ 1 (vec2 q.1 (flowH P τ q.1 q.2))| * jacH P τ q.1 q.2) :=
      ((hvh.2.1.2 1).comp (hvec_c.comp (continuous_fst.prodMk hflowH_c))).abs.mul hjacH_c
    have hnn : ∀ q : ℝ × ℝ, 0 ≤ |hTauField_d1 P τ 1 (vec2 q.1 (flowH P τ q.1 q.2))| * jacH P τ q.1 q.2 :=
      fun q => mul_nonneg (abs_nonneg _) (hvarH.1 _ _ _).le
    refine ⟨hcont.aestronglyMeasurable, ?_⟩
    have hlin : ∫⁻ q : ℝ × ℝ, ENNReal.ofReal (|hTauField_d1 P τ 1 (vec2 q.1 (flowH P τ q.1 q.2))| * jacH P τ q.1 q.2)
          ∂((volume.restrict (Set.Icc (-R) R)).prod volume) < ⊤ := by
      rw [lintegral_prod (f := fun q : ℝ × ℝ => ENNReal.ofReal (|hTauField_d1 P τ 1 (vec2 q.1 (flowH P τ q.1 q.2))| * jacH P τ q.1 q.2))
        (ENNReal.measurable_ofReal.comp hcont.measurable).aemeasurable]
      have hinner : ∀ s : ℝ, ∫⁻ y₀ : ℝ, ENNReal.ofReal (|hTauField_d1 P τ 1 (vec2 s (flowH P τ s y₀))| * jacH P τ s y₀) =
          ∫⁻ y : ℝ, ENNReal.ofReal |hTauField_d1 P τ 1 (vec2 s y)| := fun s => by
        have h := (hcovH s).2.2.1 Set.univ MeasurableSet.univ (fun y => ENNReal.ofReal |hTauField_d1 P τ 1 (vec2 s y)|)
        have hsurj : Function.Surjective (flow1D (wH_tau P τ) (-2) s) := fun y => ⟨flow1D (wH_tau P τ) s (-2) y, hsgH.2.2.2.1 (-2) s y⟩
        rw [Set.image_univ, Set.range_eq_univ.mpr hsurj, Measure.restrict_univ] at h
        rw [h]; refine lintegral_congr fun y₀ => ?_
        unfold flowH jacH; rw [← ENNReal.ofReal_mul (hvarH.1 (-2) s y₀).le, mul_comm]
      simp_rw [hinner]
      have hfull : (∫⁻ s in Set.Icc (-R) R, ∫⁻ y : ℝ, ENNReal.ofReal |hTauField_d1 P τ 1 (vec2 s y)|) ≤
          ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal |hTauField_d1 P τ 1 p| := by
        calc _ ≤ ∫⁻ s : ℝ, ∫⁻ y : ℝ, ENNReal.ofReal |hTauField_d1 P τ 1 (vec2 s y)| := setLIntegral_le_lintegral _ _
          _ = ∫⁻ q : ℝ × ℝ, ENNReal.ofReal |hTauField_d1 P τ 1 (vec2 q.1 q.2)| := by
              rw [Measure.volume_eq_prod, lintegral_prod (f := fun q : ℝ × ℝ => ENNReal.ofReal |hTauField_d1 P τ 1 (vec2 q.1 q.2)|)
                (ENNReal.measurable_ofReal.comp ((hvh.2.1.2 1).comp hvec_c).abs.measurable).aemeasurable]
          _ = ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal |hTauField_d1 P τ 1 p| := by
              have hm1 : Measurable (fun q : ℝ × ℝ => ENNReal.ofReal |hTauField_d1 P τ 1 (vec2 q.1 q.2)|) :=
                ENNReal.measurable_ofReal.comp ((hvh.2.1.2 1).comp hvec_c).abs.measurable
              rw [← fin2EquivProd_measurePreserving.lintegral_comp hm1]
              refine lintegral_congr fun p => ?_; rw [vec2_fin2EquivProd]
      refine lt_of_le_of_lt hfull ?_
      have hhi := (hvh.2.2.2.2.2.2.1 1).1.hasFiniteIntegral
      simpa [HasFiniteIntegral, Real.eNorm_eq_ofReal_abs, abs_abs] using hhi
    simpa [HasFiniteIntegral, Real.eNorm_eq_ofReal (hnn _)] using hlin
  refine ⟨hB_prod.integral_prod_right.const_mul (1 / 2 : ℝ), ?_⟩
  unfold lagrangianB
  rw [integral_const_mul, ← integral_integral_swap hB_prod]
  have hinner : ∀ s : ℝ, ∫ y₀ : ℝ, |hTauField_d1 P τ 1 (vec2 s (flowH P τ s y₀))| * jacH P τ s y₀ =
      ∫ y : ℝ, |hTauField_d1 P τ 1 (vec2 s y)| := fun s => ((hcovH s).2.1 (fun y => |hTauField_d1 P τ 1 (vec2 s y)|)).symm
  simp_rw [hinner]
  have hprod1 : Integrable (fun q : ℝ × ℝ => |hTauField_d1 P τ 1 (vec2 q.1 q.2)|) volume := by
    have h := fin2EquivProd_measurePreserving.symm.integrable_comp_of_integrable (hvh.2.2.2.2.2.2.1 1).1.abs
    refine h.congr (Eventually.of_forall fun q => ?_)
    have heq : fin2EquivProd.symm q = vec2 q.1 q.2 := by ext i; fin_cases i <;> rfl
    rw [Function.comp_apply, heq]
  have hle : ∫ s in Set.Icc (-R) R, ∫ y : ℝ, |hTauField_d1 P τ 1 (vec2 s y)| ≤ ∫ p : Fin 2 → ℝ, |hTauField_d1 P τ 1 p| := by
    calc _ ≤ ∫ s : ℝ, ∫ y : ℝ, |hTauField_d1 P τ 1 (vec2 s y)| :=
          setIntegral_le_integral (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod1).integral_prod_left
            (Eventually.of_forall fun _ => integral_nonneg fun _ => abs_nonneg _)
      _ = ∫ q : ℝ × ℝ, |hTauField_d1 P τ 1 (vec2 q.1 q.2)| := by
          rw [← integral_prod (f := fun q : ℝ × ℝ => |hTauField_d1 P τ 1 (vec2 q.1 q.2)|)
            (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod1), ← Measure.volume_eq_prod]
      _ = ∫ p : Fin 2 → ℝ, |hTauField_d1 P τ 1 p| := by
          rw [← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |hTauField_d1 P τ 1 (vec2 q.1 q.2)|)]
          refine integral_congr_ae (Eventually.of_forall fun p => ?_); dsimp only; rw [vec2_fin2EquivProd]
  linarith only [hle, (hvh.2.2.2.2.2.2.1 1).2]

private theorem lagrangianA_bound {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) :
    Integrable (lagrangianA P τ) volume ∧ ∫ x₀, lagrangianA P τ x₀ ≤ 20 * C_con * τ * wastedArea P := by
  have hvh := vTau_hTau_props hL hτ0 hτ1 P
  have hode := wHV_tau_ode_hyps hL hτ0 hτ1 P
  have hM := hode.1; have hV := hode.2.2
  have hwV_lip : ∀ t x₁ x₂, |wV_tau P τ t x₁ - wV_tau P τ t x₂| ≤ (60 * K1_mol2D * τ) * |x₁ - x₂| := fun t x₁ x₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun x _ => (hV.2.2.2.1 t x).differentiableAt)
      (fun x _ => by rw [(hV.2.2.2.1 t x).deriv, Real.norm_eq_abs]; exact hV.2.2.2.2.1 t x)
      convex_univ (Set.mem_univ x₂) (Set.mem_univ x₁)
    simpa [Real.norm_eq_abs] using h
  have hsgV := flow1D_semigroup_and_lip hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip
  have hvarV := flow1D_variational_derivs hV.1 hV.2.1 hM.1 hM.2.2.1 hM.2.2.2 hV.2.2.1 hV.2.2.2.1 hV.2.2.2.2.1 hV.2.2.2.2.2
  have hcovV := fun y => flow1D_changeOfVariables_and_liouville hV.1 hV.2.1 hM.1 hM.2.2.1 hM.2.2.2 hV.2.2.1 hV.2.2.2.1 hV.2.2.2.2.1 hV.2.2.2.2.2 (-2) y
  have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
    continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
  have hvec_sw : Continuous (fun q : ℝ × ℝ => vec2 q.2 q.1) :=
    continuous_pi fun i => by fin_cases i; exact continuous_snd; exact continuous_fst
  let R : ℝ := L + 2
  have hflowV_c : Continuous (fun q : ℝ × ℝ => flowV P τ q.1 q.2) := hsgV.2.2.2.2.1 (-2)
  have hjacV_c : Continuous (fun q : ℝ × ℝ => jacV P τ q.1 q.2) := by
    have hrew : (fun q : ℝ × ℝ => jacV P τ q.1 q.2) = fun q => (flow1DJac (wV_tau P τ) (wVx_tau P τ) q.1 (-2) (flowV P τ q.1 q.2))⁻¹ :=
      funext fun q => by unfold jacV flowV; rw [hvarV.2.2.2.1, inv_inv]
    rw [hrew]; exact ((hvarV.2.2.2.2.2 (-2)).comp (continuous_fst.prodMk hflowV_c)).inv₀ fun q => (hvarV.1 _ _ _).ne'
  have hA_prod : Integrable (fun q : ℝ × ℝ => |hTauField_d1 P τ 0 (vec2 (flowV P τ q.1 q.2) q.1)| * jacV P τ q.1 q.2)
      ((volume.restrict (Set.Icc (-R) R)).prod volume) := by
    have hcont : Continuous (fun q : ℝ × ℝ => |hTauField_d1 P τ 0 (vec2 (flowV P τ q.1 q.2) q.1)| * jacV P τ q.1 q.2) :=
      ((hvh.2.1.2 0).comp (hvec_sw.comp (continuous_fst.prodMk hflowV_c))).abs.mul hjacV_c
    have hnn : ∀ q : ℝ × ℝ, 0 ≤ |hTauField_d1 P τ 0 (vec2 (flowV P τ q.1 q.2) q.1)| * jacV P τ q.1 q.2 :=
      fun q => mul_nonneg (abs_nonneg _) (hvarV.1 _ _ _).le
    refine ⟨hcont.aestronglyMeasurable, ?_⟩
    have hlin : ∫⁻ q : ℝ × ℝ, ENNReal.ofReal (|hTauField_d1 P τ 0 (vec2 (flowV P τ q.1 q.2) q.1)| * jacV P τ q.1 q.2)
          ∂((volume.restrict (Set.Icc (-R) R)).prod volume) < ⊤ := by
      rw [lintegral_prod (f := fun q : ℝ × ℝ => ENNReal.ofReal (|hTauField_d1 P τ 0 (vec2 (flowV P τ q.1 q.2) q.1)| * jacV P τ q.1 q.2))
        (ENNReal.measurable_ofReal.comp hcont.measurable).aemeasurable]
      have hinner : ∀ s : ℝ, ∫⁻ x₀ : ℝ, ENNReal.ofReal (|hTauField_d1 P τ 0 (vec2 (flowV P τ s x₀) s)| * jacV P τ s x₀) =
          ∫⁻ x : ℝ, ENNReal.ofReal |hTauField_d1 P τ 0 (vec2 x s)| := fun s => by
        have h := (hcovV s).2.2.1 Set.univ MeasurableSet.univ (fun x => ENNReal.ofReal |hTauField_d1 P τ 0 (vec2 x s)|)
        have hsurj : Function.Surjective (flow1D (wV_tau P τ) (-2) s) := fun x => ⟨flow1D (wV_tau P τ) s (-2) x, hsgV.2.2.2.1 (-2) s x⟩
        rw [Set.image_univ, Set.range_eq_univ.mpr hsurj, Measure.restrict_univ] at h
        rw [h]; refine lintegral_congr fun x₀ => ?_
        unfold flowV jacV; rw [← ENNReal.ofReal_mul (hvarV.1 (-2) s x₀).le, mul_comm]
      simp_rw [hinner]
      have hfull : (∫⁻ s in Set.Icc (-R) R, ∫⁻ x : ℝ, ENNReal.ofReal |hTauField_d1 P τ 0 (vec2 x s)|) ≤
          ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal |hTauField_d1 P τ 0 p| := by
        calc _ ≤ ∫⁻ s : ℝ, ∫⁻ x : ℝ, ENNReal.ofReal |hTauField_d1 P τ 0 (vec2 x s)| := setLIntegral_le_lintegral _ _
          _ = ∫⁻ q : ℝ × ℝ, ENNReal.ofReal |hTauField_d1 P τ 0 (vec2 q.2 q.1)| := by
              rw [Measure.volume_eq_prod, lintegral_prod (f := fun q : ℝ × ℝ => ENNReal.ofReal |hTauField_d1 P τ 0 (vec2 q.2 q.1)|)
                (ENNReal.measurable_ofReal.comp ((hvh.2.1.2 0).comp hvec_sw).abs.measurable).aemeasurable]
          _ = ∫⁻ q : ℝ × ℝ, ENNReal.ofReal |hTauField_d1 P τ 0 (vec2 q.1 q.2)| := by
              have hm0 : Measurable (fun q : ℝ × ℝ => ENNReal.ofReal |hTauField_d1 P τ 0 (vec2 q.1 q.2)|) :=
                ENNReal.measurable_ofReal.comp ((hvh.2.1.2 0).comp hvec_c).abs.measurable
              rw [Measure.volume_eq_prod, ← (Measure.measurePreserving_swap (μ := (volume : Measure ℝ)) (ν := (volume : Measure ℝ))).lintegral_comp hm0]; rfl
          _ = ∫⁻ p : Fin 2 → ℝ, ENNReal.ofReal |hTauField_d1 P τ 0 p| := by
              have hm0 : Measurable (fun q : ℝ × ℝ => ENNReal.ofReal |hTauField_d1 P τ 0 (vec2 q.1 q.2)|) :=
                ENNReal.measurable_ofReal.comp ((hvh.2.1.2 0).comp hvec_c).abs.measurable
              rw [← fin2EquivProd_measurePreserving.lintegral_comp hm0]
              refine lintegral_congr fun p => ?_; rw [vec2_fin2EquivProd]
      refine lt_of_le_of_lt hfull ?_
      have hhi := (hvh.2.2.2.2.2.2.1 0).1.hasFiniteIntegral
      simpa [HasFiniteIntegral, Real.eNorm_eq_ofReal_abs, abs_abs] using hhi
    simpa [HasFiniteIntegral, Real.eNorm_eq_ofReal (hnn _)] using hlin
  refine ⟨hA_prod.integral_prod_right.const_mul (1 / 2 : ℝ), ?_⟩
  unfold lagrangianA
  rw [integral_const_mul, ← integral_integral_swap hA_prod]
  have hinner : ∀ s : ℝ, ∫ x₀ : ℝ, |hTauField_d1 P τ 0 (vec2 (flowV P τ s x₀) s)| * jacV P τ s x₀ =
      ∫ x : ℝ, |hTauField_d1 P τ 0 (vec2 x s)| := fun s => ((hcovV s).2.1 (fun x => |hTauField_d1 P τ 0 (vec2 x s)|)).symm
  simp_rw [hinner]
  have hprod0 : Integrable (fun q : ℝ × ℝ => |hTauField_d1 P τ 0 (vec2 q.1 q.2)|) volume := by
    have h := fin2EquivProd_measurePreserving.symm.integrable_comp_of_integrable (hvh.2.2.2.2.2.2.1 0).1.abs
    refine h.congr (Eventually.of_forall fun q => ?_)
    have heq : fin2EquivProd.symm q = vec2 q.1 q.2 := by ext i; fin_cases i <;> rfl
    rw [Function.comp_apply, heq]
  have hle : ∫ s in Set.Icc (-R) R, ∫ x : ℝ, |hTauField_d1 P τ 0 (vec2 x s)| ≤ ∫ p : Fin 2 → ℝ, |hTauField_d1 P τ 0 p| := by
    calc _ ≤ ∫ s : ℝ, ∫ x : ℝ, |hTauField_d1 P τ 0 (vec2 x s)| :=
          setIntegral_le_integral (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod0).integral_prod_right
            (Eventually.of_forall fun _ => integral_nonneg fun _ => abs_nonneg _)
      _ = ∫ q : ℝ × ℝ, |hTauField_d1 P τ 0 (vec2 q.1 q.2)| := by
          rw [← integral_prod_symm (f := fun q : ℝ × ℝ => |hTauField_d1 P τ 0 (vec2 q.1 q.2)|)
            (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hprod0), ← Measure.volume_eq_prod]
      _ = ∫ p : Fin 2 → ℝ, |hTauField_d1 P τ 0 p| := by
          rw [← fin2EquivProd_measurePreserving.integral_comp' (g := fun q : ℝ × ℝ => |hTauField_d1 P τ 0 (vec2 q.1 q.2)|)]
          refine integral_congr_ae (Eventually.of_forall fun p => ?_); dsimp only; rw [vec2_fin2EquivProd]
  linarith only [hle, (hvh.2.2.2.2.2.2.1 0).2]

private theorem abs_intervalIntegral_le_setIntegral_abs_Icc {f : ℝ → ℝ} {a b R : ℝ}
    (hfc : Continuous f) (hsupp : ∀ s, s ∉ Set.Icc (-R) R → f s = 0) :
    |∫ s in a..b, f s| ≤ ∫ s in Set.Icc (-R) R, |f s| := by
  have habs : |∫ s in a..b, f s| ≤ ∫ s in Set.uIcc a b, |f s| := by
    rcases le_total a b with h | h
    · rw [Set.uIcc_of_le h, integral_Icc_eq_integral_Ioc, ← intervalIntegral.integral_of_le h]
      exact intervalIntegral.abs_integral_le_integral_abs h
    · rw [intervalIntegral.integral_symm, abs_neg, Set.uIcc_of_ge h, integral_Icc_eq_integral_Ioc,
        ← intervalIntegral.integral_of_le h]
      exact intervalIntegral.abs_integral_le_integral_abs h
  have hsub : ∫ s in Set.uIcc a b, |f s| = ∫ s in Set.uIcc a b ∩ Set.Icc (-R) R, |f s| := by
    rw [← integral_indicator measurableSet_uIcc, ← integral_indicator (measurableSet_uIcc.inter measurableSet_Icc)]
    refine integral_congr_ae (Eventually.of_forall fun s => ?_)
    by_cases hm : s ∈ Set.Icc (-R) R
    · by_cases hu : s ∈ Set.uIcc a b
      · have h1 : s ∈ Set.uIcc a b ∩ Set.Icc (-R) R := ⟨hu, hm⟩
        rw [Set.indicator_of_mem hu, Set.indicator_of_mem h1]
      · have h1 : s ∉ Set.uIcc a b ∩ Set.Icc (-R) R := fun h => hu h.1
        rw [Set.indicator_of_notMem hu, Set.indicator_of_notMem h1]
    · have hfz : |f s| = 0 := by rw [hsupp s hm, abs_zero]
      have h1 : s ∉ Set.uIcc a b ∩ Set.Icc (-R) R := fun h => hm h.2
      by_cases hu : s ∈ Set.uIcc a b
      · rw [Set.indicator_of_mem hu, Set.indicator_of_notMem h1, hfz]
      · rw [Set.indicator_of_notMem hu, Set.indicator_of_notMem h1]
  rw [hsub] at habs
  exact habs.trans (setIntegral_mono_set (hfc.abs.continuousOn.integrableOn_compact isCompact_Icc)
    (Eventually.of_forall fun _ => abs_nonneg _) (Eventually.of_forall fun _ h => h.2))

private theorem phiHoriz_d1_pt_bound {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) (p : Fin 2 → ℝ) :
    |phiHoriz_d1 P τ p| ≤ lagrangianB P τ (y0Tau P τ (p 0) (p 1)) * (jacH P τ (p 0) (y0Tau P τ (p 0) (p 1)))⁻¹ := by
  have hvh := vTau_hTau_props hL hτ0 hτ1 P
  have hode := wHV_tau_ode_hyps hL hτ0 hτ1 P
  have hM := hode.1; have hH := hode.2.1
  have hwH_lip : ∀ t y₁ y₂, |wH_tau P τ t y₁ - wH_tau P τ t y₂| ≤ (60 * K1_mol2D * τ) * |y₁ - y₂| := fun t y₁ y₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun y _ => (hH.2.2.2.1 t y).differentiableAt)
      (fun y _ => by rw [(hH.2.2.2.1 t y).deriv, Real.norm_eq_abs]; exact hH.2.2.2.2.1 t y)
      convex_univ (Set.mem_univ y₂) (Set.mem_univ y₁)
    simpa [Real.norm_eq_abs] using h
  have hsgH := flow1D_semigroup_and_lip hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip
  have hvarH := flow1D_variational_derivs hH.1 hH.2.1 hM.1 hM.2.2.1 hM.2.2.2 hH.2.2.1 hH.2.2.2.1 hH.2.2.2.2.1 hH.2.2.2.2.2
  have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
    continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
  have hflowH_c : Continuous (fun q : ℝ × ℝ => flowH P τ q.1 q.2) := hsgH.2.2.2.2.1 (-2)
  have hjacH_c : Continuous (fun q : ℝ × ℝ => jacH P τ q.1 q.2) := by
    have hrew : (fun q : ℝ × ℝ => jacH P τ q.1 q.2) = fun q => (flow1DJac (wH_tau P τ) (wHy_tau P τ) q.1 (-2) (flowH P τ q.1 q.2))⁻¹ :=
      funext fun q => by unfold jacH flowH; rw [hvarH.2.2.2.1, inv_inv]
    rw [hrew]; exact ((hvarH.2.2.2.2.2 (-2)).comp (continuous_fst.prodMk hflowH_c)).inv₀ fun q => (hvarH.1 _ _ _).ne'
  rw [phiHoriz_d1, lagrangianB]
  generalize y0Tau P τ (p 0) (p 1) = y₀
  have hJ : ∀ s, 0 < jacH P τ s y₀ := fun s => hvarH.1 (-2) s y₀
  rw [abs_mul, abs_of_pos (inv_pos.mpr (hJ (p 0)))]
  refine mul_le_mul_of_nonneg_right ?_ (inv_pos.mpr (hJ (p 0))).le
  rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
  refine mul_le_mul_of_nonneg_left ?_ (by norm_num)
  have hfc : Continuous (fun s => hTauField_d1 P τ 1 (vec2 s (flowH P τ s y₀)) * jacH P τ s y₀) := by
    have h1 := hflowH_c.comp (continuous_id.prodMk (continuous_const (y := y₀)))
    have h2 := hjacH_c.comp (continuous_id.prodMk (continuous_const (y := y₀)))
    have h3 := ((hvh.2.1.2 1).comp (hvec_c.comp (continuous_id.prodMk h1))).mul h2
    exact h3
  have hf_supp : ∀ s, s ∉ Set.Icc (-(L + 2)) (L + 2) →
      hTauField_d1 P τ 1 (vec2 s (flowH P τ s y₀)) * jacH P τ s y₀ = 0 := fun s hs => by
    have hge : L + 1 ≤ max |(vec2 s (flowH P τ s y₀)) 0| |(vec2 s (flowH P τ s y₀)) 1| := by
      rw [vec2_zero]
      simp only [Set.mem_Icc, not_and_or, not_le] at hs
      rcases hs with h | h
      · exact le_trans (by linarith only [h, neg_le_abs s]) (le_max_left _ _)
      · exact le_trans (by linarith only [h, le_abs_self s]) (le_max_left _ _)
    rw [hvh.2.2.2.1 1 _ hge, zero_mul]
  refine (abs_intervalIntegral_le_setIntegral_abs_Icc hfc hf_supp).trans_eq (setIntegral_congr_fun measurableSet_Icc fun s _ => ?_)
  rw [abs_mul, abs_of_pos (hJ s)]

private theorem phiHoriz_d1_slice_bound {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) (x : ℝ) :
    Integrable (fun y => |phiHoriz_d1 P τ (vec2 x y)|) volume ∧
      ∫ y : ℝ, |phiHoriz_d1 P τ (vec2 x y)| ≤ 20 * C_con * τ * wastedArea P := by
  have hode := wHV_tau_ode_hyps hL hτ0 hτ1 P
  have hM := hode.1; have hH := hode.2.1
  have hder := phiHoriz_phiVert_derivs hL hτ0 hτ1 P
  have hB_int := lagrangianB_bound hL hτ0 hτ1 P
  have hpt_H : ∀ y, |phiHoriz_d1 P τ (vec2 x y)| ≤ lagrangianB P τ (y0Tau P τ x y) * (jacH P τ x (y0Tau P τ x y))⁻¹ := fun y => by
    have hp := phiHoriz_d1_pt_bound hL hτ0 hτ1 P (vec2 x y); rwa [vec2_zero, vec2_one] at hp
  have hwH_lip : ∀ t y₁ y₂, |wH_tau P τ t y₁ - wH_tau P τ t y₂| ≤ (60 * K1_mol2D * τ) * |y₁ - y₂| := fun t y₁ y₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun y _ => (hH.2.2.2.1 t y).differentiableAt)
      (fun y _ => by rw [(hH.2.2.2.1 t y).deriv, Real.norm_eq_abs]; exact hH.2.2.2.2.1 t y)
      convex_univ (Set.mem_univ y₂) (Set.mem_univ y₁)
    simpa [Real.norm_eq_abs] using h
  have hsgH := flow1D_semigroup_and_lip hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip
  have hvarH := flow1D_variational_derivs hH.1 hH.2.1 hM.1 hM.2.2.1 hM.2.2.2 hH.2.2.1 hH.2.2.2.1 hH.2.2.2.2.1 hH.2.2.2.2.2
  have hcovH := flow1D_changeOfVariables_and_liouville hH.1 hH.2.1 hM.1 hM.2.2.1 hM.2.2.2 hH.2.2.1 hH.2.2.2.1 hH.2.2.2.2.1 hH.2.2.2.2.2 (-2) x
  have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
    continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
  have hcont : Continuous (fun y => |phiHoriz_d1 P τ (vec2 x y)|) :=
    (hder.1.2.2.2.1.comp (hvec_c.comp (continuous_const.prodMk continuous_id))).abs
  have hdom_int : Integrable (fun y => lagrangianB P τ (y0Tau P τ x y) * (jacH P τ x (y0Tau P τ x y))⁻¹) volume := by
    have hsurj : Function.Surjective (flow1D (wH_tau P τ) (-2) x) := fun y => ⟨y0Tau P τ x y, hsgH.2.2.2.1 (-2) x y⟩
    have hinj : Function.Injective (flow1D (wH_tau P τ) (-2) x) := fun y₁ y₂ heq => by
      have := congrArg (flow1D (wH_tau P τ) x (-2)) heq; rwa [hsgH.2.2.1, hsgH.2.2.1] at this
    have hiff := (MeasureTheory.integrableOn_image_iff_integrableOn_abs_deriv_smul MeasurableSet.univ
      (fun y₀ _ => (hvarH.2.2.1 (-2) x y₀).hasDerivWithinAt) hinj.injOn
      (fun y => lagrangianB P τ (y0Tau P τ x y) * (jacH P τ x (y0Tau P τ x y))⁻¹)).mpr
    rw [Set.image_univ, Set.range_eq_univ.mpr hsurj, integrableOn_univ, integrableOn_univ] at hiff
    refine hiff (hB_int.1.congr (Eventually.of_forall fun y₀ => ?_))
    dsimp only
    rw [smul_eq_mul, abs_of_pos (hvarH.1 (-2) x y₀)]
    have hinv : y0Tau P τ x (flow1D (wH_tau P τ) (-2) x y₀) = y₀ := hsgH.2.2.1 (-2) x y₀
    rw [hinv]; unfold jacH
    symm; rw [mul_left_comm, mul_inv_cancel₀ (hvarH.1 (-2) x y₀).ne', mul_one]
  have hint : Integrable (fun y => |phiHoriz_d1 P τ (vec2 x y)|) volume :=
    hdom_int.mono' hcont.aestronglyMeasurable (Eventually.of_forall fun y => by
      rw [Real.norm_eq_abs, abs_abs]; exact hpt_H y)
  refine ⟨hint, ?_⟩
  have hle := integral_mono hint hdom_int hpt_H
  have heq := hcovH.2.1 (fun y => lagrangianB P τ (y0Tau P τ x y) * (jacH P τ x (y0Tau P τ x y))⁻¹)
  have hsimp : ∫ y₀ : ℝ, (lagrangianB P τ (y0Tau P τ x (flow1D (wH_tau P τ) (-2) x y₀)) *
      (jacH P τ x (y0Tau P τ x (flow1D (wH_tau P τ) (-2) x y₀)))⁻¹) *
      flow1DJac (wH_tau P τ) (wHy_tau P τ) (-2) x y₀ = ∫ y₀, lagrangianB P τ y₀ := by
    refine integral_congr_ae (Eventually.of_forall fun y₀ => ?_)
    dsimp only
    have hinv : y0Tau P τ x (flow1D (wH_tau P τ) (-2) x y₀) = y₀ := hsgH.2.2.1 (-2) x y₀
    rw [hinv]; unfold jacH
    rw [mul_assoc, inv_mul_cancel₀ (hvarH.1 (-2) x y₀).ne', mul_one]
  rw [heq, hsimp] at hle; exact hle.trans hB_int.2

private theorem phiVert_d0_pt_bound {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) (p : Fin 2 → ℝ) :
    |phiVert_d0 P τ p| ≤ lagrangianA P τ (x0Tau P τ (p 0) (p 1)) * (jacV P τ (p 1) (x0Tau P τ (p 0) (p 1)))⁻¹ := by
  have hvh := vTau_hTau_props hL hτ0 hτ1 P
  have hode := wHV_tau_ode_hyps hL hτ0 hτ1 P
  have hM := hode.1; have hV := hode.2.2
  have hwV_lip : ∀ t x₁ x₂, |wV_tau P τ t x₁ - wV_tau P τ t x₂| ≤ (60 * K1_mol2D * τ) * |x₁ - x₂| := fun t x₁ x₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun x _ => (hV.2.2.2.1 t x).differentiableAt)
      (fun x _ => by rw [(hV.2.2.2.1 t x).deriv, Real.norm_eq_abs]; exact hV.2.2.2.2.1 t x)
      convex_univ (Set.mem_univ x₂) (Set.mem_univ x₁)
    simpa [Real.norm_eq_abs] using h
  have hsgV := flow1D_semigroup_and_lip hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip
  have hvarV := flow1D_variational_derivs hV.1 hV.2.1 hM.1 hM.2.2.1 hM.2.2.2 hV.2.2.1 hV.2.2.2.1 hV.2.2.2.2.1 hV.2.2.2.2.2
  have hvec_sw : Continuous (fun q : ℝ × ℝ => vec2 q.2 q.1) :=
    continuous_pi fun i => by fin_cases i; exact continuous_snd; exact continuous_fst
  have hflowV_c : Continuous (fun q : ℝ × ℝ => flowV P τ q.1 q.2) := hsgV.2.2.2.2.1 (-2)
  have hjacV_c : Continuous (fun q : ℝ × ℝ => jacV P τ q.1 q.2) := by
    have hrew : (fun q : ℝ × ℝ => jacV P τ q.1 q.2) = fun q => (flow1DJac (wV_tau P τ) (wVx_tau P τ) q.1 (-2) (flowV P τ q.1 q.2))⁻¹ :=
      funext fun q => by unfold jacV flowV; rw [hvarV.2.2.2.1, inv_inv]
    rw [hrew]; exact ((hvarV.2.2.2.2.2 (-2)).comp (continuous_fst.prodMk hflowV_c)).inv₀ fun q => (hvarV.1 _ _ _).ne'
  rw [phiVert_d0, lagrangianA]
  generalize x0Tau P τ (p 0) (p 1) = x₀
  have hJ : ∀ s, 0 < jacV P τ s x₀ := fun s => hvarV.1 (-2) s x₀
  rw [abs_mul, abs_of_pos (inv_pos.mpr (hJ (p 1)))]
  refine mul_le_mul_of_nonneg_right ?_ (inv_pos.mpr (hJ (p 1))).le
  rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
  refine mul_le_mul_of_nonneg_left ?_ (by norm_num)
  have hfc : Continuous (fun s => hTauField_d1 P τ 0 (vec2 (flowV P τ s x₀) s) * jacV P τ s x₀) := by
    have h1 := hflowV_c.comp (continuous_id.prodMk (continuous_const (y := x₀)))
    have h2 := hjacV_c.comp (continuous_id.prodMk (continuous_const (y := x₀)))
    have h3 := ((hvh.2.1.2 0).comp (hvec_sw.comp (continuous_id.prodMk h1))).mul h2
    exact h3
  have hf_supp : ∀ s, s ∉ Set.Icc (-(L + 2)) (L + 2) →
      hTauField_d1 P τ 0 (vec2 (flowV P τ s x₀) s) * jacV P τ s x₀ = 0 := fun s hs => by
    have hge : L + 1 ≤ max |(vec2 (flowV P τ s x₀) s) 0| |(vec2 (flowV P τ s x₀) s) 1| := by
      rw [vec2_one]
      simp only [Set.mem_Icc, not_and_or, not_le] at hs
      rcases hs with h | h
      · exact le_trans (by linarith only [h, neg_le_abs s]) (le_max_right _ _)
      · exact le_trans (by linarith only [h, le_abs_self s]) (le_max_right _ _)
    rw [hvh.2.2.2.1 0 _ hge, zero_mul]
  refine (abs_intervalIntegral_le_setIntegral_abs_Icc hfc hf_supp).trans_eq (setIntegral_congr_fun measurableSet_Icc fun s _ => ?_)
  rw [abs_mul, abs_of_pos (hJ s)]

private theorem phiVert_d0_slice_bound {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) (y : ℝ) :
    Integrable (fun x => |phiVert_d0 P τ (vec2 x y)|) volume ∧
      ∫ x : ℝ, |phiVert_d0 P τ (vec2 x y)| ≤ 20 * C_con * τ * wastedArea P := by
  have hode := wHV_tau_ode_hyps hL hτ0 hτ1 P
  have hM := hode.1; have hV := hode.2.2
  have hder := phiHoriz_phiVert_derivs hL hτ0 hτ1 P
  have hA_int := lagrangianA_bound hL hτ0 hτ1 P
  have hpt_V : ∀ x, |phiVert_d0 P τ (vec2 x y)| ≤ lagrangianA P τ (x0Tau P τ x y) * (jacV P τ y (x0Tau P τ x y))⁻¹ := fun x => by
    have hp := phiVert_d0_pt_bound hL hτ0 hτ1 P (vec2 x y); rwa [vec2_zero, vec2_one] at hp
  have hwV_lip : ∀ t x₁ x₂, |wV_tau P τ t x₁ - wV_tau P τ t x₂| ≤ (60 * K1_mol2D * τ) * |x₁ - x₂| := fun t x₁ x₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun x _ => (hV.2.2.2.1 t x).differentiableAt)
      (fun x _ => by rw [(hV.2.2.2.1 t x).deriv, Real.norm_eq_abs]; exact hV.2.2.2.2.1 t x)
      convex_univ (Set.mem_univ x₂) (Set.mem_univ x₁)
    simpa [Real.norm_eq_abs] using h
  have hsgV := flow1D_semigroup_and_lip hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip
  have hvarV := flow1D_variational_derivs hV.1 hV.2.1 hM.1 hM.2.2.1 hM.2.2.2 hV.2.2.1 hV.2.2.2.1 hV.2.2.2.2.1 hV.2.2.2.2.2
  have hcovV := flow1D_changeOfVariables_and_liouville hV.1 hV.2.1 hM.1 hM.2.2.1 hM.2.2.2 hV.2.2.1 hV.2.2.2.1 hV.2.2.2.2.1 hV.2.2.2.2.2 (-2) y
  have hvec_c : Continuous (fun q : ℝ × ℝ => vec2 q.1 q.2) :=
    continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
  have hcont : Continuous (fun x => |phiVert_d0 P τ (vec2 x y)|) :=
    (hder.1.2.2.2.2.1.comp (hvec_c.comp (continuous_id.prodMk continuous_const))).abs
  have hdom_int : Integrable (fun x => lagrangianA P τ (x0Tau P τ x y) * (jacV P τ y (x0Tau P τ x y))⁻¹) volume := by
    have hsurj : Function.Surjective (flow1D (wV_tau P τ) (-2) y) := fun x => ⟨x0Tau P τ x y, hsgV.2.2.2.1 (-2) y x⟩
    have hinj : Function.Injective (flow1D (wV_tau P τ) (-2) y) := fun x₁ x₂ heq => by
      have := congrArg (flow1D (wV_tau P τ) y (-2)) heq; rwa [hsgV.2.2.1, hsgV.2.2.1] at this
    have hiff := (MeasureTheory.integrableOn_image_iff_integrableOn_abs_deriv_smul MeasurableSet.univ
      (fun x₀ _ => (hvarV.2.2.1 (-2) y x₀).hasDerivWithinAt) hinj.injOn
      (fun x => lagrangianA P τ (x0Tau P τ x y) * (jacV P τ y (x0Tau P τ x y))⁻¹)).mpr
    rw [Set.image_univ, Set.range_eq_univ.mpr hsurj, integrableOn_univ, integrableOn_univ] at hiff
    refine hiff (hA_int.1.congr (Eventually.of_forall fun x₀ => ?_))
    dsimp only
    rw [smul_eq_mul, abs_of_pos (hvarV.1 (-2) y x₀)]
    have hinv : x0Tau P τ (flow1D (wV_tau P τ) (-2) y x₀) y = x₀ := hsgV.2.2.1 (-2) y x₀
    rw [hinv]; unfold jacV
    symm; rw [mul_left_comm, mul_inv_cancel₀ (hvarV.1 (-2) y x₀).ne', mul_one]
  have hint : Integrable (fun x => |phiVert_d0 P τ (vec2 x y)|) volume :=
    hdom_int.mono' hcont.aestronglyMeasurable (Eventually.of_forall fun x => by
      rw [Real.norm_eq_abs, abs_abs]; exact hpt_V x)
  refine ⟨hint, ?_⟩
  have hle := integral_mono hint hdom_int hpt_V
  have heq := hcovV.2.1 (fun x => lagrangianA P τ (x0Tau P τ x y) * (jacV P τ y (x0Tau P τ x y))⁻¹)
  have hsimp : ∫ x₀ : ℝ, (lagrangianA P τ (x0Tau P τ (flow1D (wV_tau P τ) (-2) y x₀) y) *
      (jacV P τ y (x0Tau P τ (flow1D (wV_tau P τ) (-2) y x₀) y))⁻¹) *
      flow1DJac (wV_tau P τ) (wVx_tau P τ) (-2) y x₀ = ∫ x₀, lagrangianA P τ x₀ := by
    refine integral_congr_ae (Eventually.of_forall fun x₀ => ?_)
    dsimp only
    have hinv : x0Tau P τ (flow1D (wV_tau P τ) (-2) y x₀) y = x₀ := hsgV.2.2.1 (-2) y x₀
    rw [hinv]; unfold jacV
    rw [mul_assoc, inv_mul_cancel₀ (hvarV.1 (-2) y x₀).ne', mul_one]
  rw [heq, hsimp] at hle; exact hle.trans hA_int.2

private theorem lagrangian_slice_bounds {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) :
    let D := wastedArea P
    (Integrable (lagrangianB P τ) volume ∧ ∫ y₀, lagrangianB P τ y₀ ≤ 20 * C_con * τ * D) ∧
    (Integrable (lagrangianA P τ) volume ∧ ∫ x₀, lagrangianA P τ x₀ ≤ 20 * C_con * τ * D) ∧
    (∀ p, |phiHoriz_d1 P τ p| ≤ lagrangianB P τ (y0Tau P τ (p 0) (p 1)) * (jacH P τ (p 0) (y0Tau P τ (p 0) (p 1)))⁻¹) ∧
    (∀ p, |phiVert_d0 P τ p| ≤ lagrangianA P τ (x0Tau P τ (p 0) (p 1)) * (jacV P τ (p 1) (x0Tau P τ (p 0) (p 1)))⁻¹) ∧
    (∀ x : ℝ, Integrable (fun y => |phiHoriz_d1 P τ (vec2 x y)|) volume ∧
      ∫ y : ℝ, |phiHoriz_d1 P τ (vec2 x y)| ≤ 20 * C_con * τ * D) ∧
    (∀ y : ℝ, Integrable (fun x => |phiVert_d0 P τ (vec2 x y)|) volume ∧
      ∫ x : ℝ, |phiVert_d0 P τ (vec2 x y)| ≤ 20 * C_con * τ * D) :=
  ⟨lagrangianB_bound hL hτ0 hτ1 P, lagrangianA_bound hL hτ0 hτ1 P,
   phiHoriz_d1_pt_bound hL hτ0 hτ1 P, phiVert_d0_pt_bound hL hτ0 hτ1 P,
   phiHoriz_d1_slice_bound hL hτ0 hτ1 P, phiVert_d0_slice_bound hL hτ0 hτ1 P⟩

/-- Transverse-lift slice bounds, 2D diffeomorphism product bound, and slice-paired `L¹` bounds
for `phiHoriz_d1`, `phiVert_d0`, `vTauField`, and `hTauField`. -/
theorem transverse_and_product_bounds {L τ : ℝ} (hL : 0 < L) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 32)
    (P : Packing L) :
    let D := wastedArea P
    (∀ x : ℝ, Integrable (fun y => |phiHoriz_d1 P τ (vec2 x y)|) volume ∧
      ∫ y : ℝ, |phiHoriz_d1 P τ (vec2 x y)| ≤ 20 * C_con * τ * D) ∧
    (∀ y : ℝ, Integrable (fun x => |phiVert_d0 P τ (vec2 x y)|) volume ∧
      ∫ x : ℝ, |phiVert_d0 P τ (vec2 x y)| ≤ 20 * C_con * τ * D) ∧
    (Integrable (fun p => |phiVert_d0 P τ p| * |phiHoriz_d1 P τ p|) volume ∧
      ∫ p : Fin 2 → ℝ, |phiVert_d0 P τ p| * |phiHoriz_d1 P τ p| ≤ (20 * C_con * τ * D) ^ 2) ∧
    (Integrable (fun p => |vTauField P τ p * phiHoriz_d1 P τ p|) volume ∧
      ∫ p : Fin 2 → ℝ, |vTauField P τ p * phiHoriz_d1 P τ p| ≤ 120 * C_con ^ 2 * τ * D ^ 2) ∧
    (Integrable (fun p => |vTauField P τ p * phiVert_d0 P τ p|) volume ∧
      ∫ p : Fin 2 → ℝ, |vTauField P τ p * phiVert_d0 P τ p| ≤ 120 * C_con ^ 2 * τ * D ^ 2) ∧
    (Integrable (fun p => |phiVert_d0 P τ p| * hTauField P τ p) volume ∧
      ∫ p : Fin 2 → ℝ, |phiVert_d0 P τ p| * hTauField P τ p ≤ 400 * C_con ^ 2 * τ ^ 2 * D ^ 2) := by
  intro D
  have hvh := vTau_hTau_props hL hτ0 hτ1 P
  have hode := wHV_tau_ode_hyps hL hτ0 hτ1 P
  have hM := hode.1; have hH := hode.2.1; have hV := hode.2.2
  have hder := phiHoriz_phiVert_derivs hL hτ0 hτ1 P
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hwH_lip : ∀ t y₁ y₂, |wH_tau P τ t y₁ - wH_tau P τ t y₂| ≤ (60 * K1_mol2D * τ) * |y₁ - y₂| := fun t y₁ y₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun y _ => (hH.2.2.2.1 t y).differentiableAt)
      (fun y _ => by rw [(hH.2.2.2.1 t y).deriv, Real.norm_eq_abs]; exact hH.2.2.2.2.1 t y)
      convex_univ (Set.mem_univ y₂) (Set.mem_univ y₁)
    simpa [Real.norm_eq_abs] using h
  have hwV_lip : ∀ t x₁ x₂, |wV_tau P τ t x₁ - wV_tau P τ t x₂| ≤ (60 * K1_mol2D * τ) * |x₁ - x₂| := fun t x₁ x₂ => by
    have h := Convex.norm_image_sub_le_of_norm_deriv_le (fun x _ => (hV.2.2.2.1 t x).differentiableAt)
      (fun x _ => by rw [(hV.2.2.2.1 t x).deriv, Real.norm_eq_abs]; exact hV.2.2.2.2.1 t x)
      convex_univ (Set.mem_univ x₂) (Set.mem_univ x₁)
    simpa [Real.norm_eq_abs] using h
  have hsgH := flow1D_semigroup_and_lip hH.1 hM.1 hM.2.2.1 hH.2.2.1 hwH_lip
  have hsgV := flow1D_semigroup_and_lip hV.1 hM.1 hM.2.2.1 hV.2.2.1 hwV_lip
  have hvarH := flow1D_variational_derivs hH.1 hH.2.1 hM.1 hM.2.2.1 hM.2.2.2 hH.2.2.1 hH.2.2.2.1 hH.2.2.2.2.1 hH.2.2.2.2.2
  have hvarV := flow1D_variational_derivs hV.1 hV.2.1 hM.1 hM.2.2.1 hM.2.2.2 hV.2.2.1 hV.2.2.2.1 hV.2.2.2.2.1 hV.2.2.2.2.2
  have hA_nn : ∀ x₀, 0 ≤ lagrangianA P τ x₀ := fun x₀ =>
    mul_nonneg (by norm_num) (setIntegral_nonneg measurableSet_Icc fun _ _ => mul_nonneg (abs_nonneg _) (hvarV.1 _ _ _).le)
  have hB_nn : ∀ y₀, 0 ≤ lagrangianB P τ y₀ := fun y₀ =>
    mul_nonneg (by norm_num) (setIntegral_nonneg measurableSet_Icc fun _ _ => mul_nonneg (abs_nonneg _) (hvarH.1 _ _ _).le)
  rcases lagrangian_slice_bounds hL hτ0 hτ1 P with ⟨hB_int, hA_int, hpt_H, hpt_V, hslice_H, hslice_V⟩
  have hprod_29 : Integrable (fun p => |phiVert_d0 P τ p| * |phiHoriz_d1 P τ p|) volume ∧
      ∫ p : Fin 2 → ℝ, |phiVert_d0 P τ p| * |phiHoriz_d1 P τ p| ≤ (20 * C_con * τ * D) ^ 2 := by
    have hcp := charPsi_2D_product_bound hvh.1.1.1 (hvh.1.1.2.1 0) (hvh.1.1.2.1 1)
      hM.2.2.1 hM.2.2.2 (fun p => (hvh.1.2.2.2.1 p).trans hM.2.1)
      (fun p => hvh.1.2.2.2.2.2.2.1 0 p) (fun p => hvh.1.2.2.2.2.2.2.1 1 p)
      (fun p => hvh.1.2.2.2.2.1 0 p) (fun p => hvh.1.2.2.2.2.1 1 p)
      (fun s x₁ x₂ => by
        have h := hV.2.2.2.2.2 s x₁ x₂
        simp only [wVx_tau] at h
        rw [show -vTauField_d1 P τ 0 (vec2 x₁ s) - -vTauField_d1 P τ 0 (vec2 x₂ s) =
          -(vTauField_d1 P τ 0 (vec2 x₁ s) - vTauField_d1 P τ 0 (vec2 x₂ s)) by ring, abs_neg] at h
        exact h)
      (fun s y₁ y₂ => hH.2.2.2.2.2 s y₁ y₂)
      hA_nn hB_nn hA_int.1 hB_int.1
    have hdom : ∀ p, |phiVert_d0 P τ p| * |phiHoriz_d1 P τ p| ≤
        lagrangianA P τ (x0Tau P τ (p 0) (p 1)) * lagrangianB P τ (y0Tau P τ (p 0) (p 1)) *
          flow1DJac (wV_tau P τ) (wVx_tau P τ) (p 1) (-2) (p 0) *
          flow1DJac (wH_tau P τ) (wHy_tau P τ) (p 0) (-2) (p 1) := fun p => by
      have hiV : flow1DJac (wV_tau P τ) (wVx_tau P τ) (p 1) (-2) (p 0) = (jacV P τ (p 1) (x0Tau P τ (p 0) (p 1)))⁻¹ := by
        have h := hvarV.2.2.2.1 (-2) (p 1) (x0Tau P τ (p 0) (p 1)); unfold jacV x0Tau at h ⊢; rw [hsgV.2.2.2.1 (-2) (p 1) (p 0)] at h; exact h
      have hiH : flow1DJac (wH_tau P τ) (wHy_tau P τ) (p 0) (-2) (p 1) = (jacH P τ (p 0) (y0Tau P τ (p 0) (p 1)))⁻¹ := by
        have h := hvarH.2.2.2.1 (-2) (p 0) (y0Tau P τ (p 0) (p 1)); unfold jacH y0Tau at h ⊢; rw [hsgH.2.2.2.1 (-2) (p 0) (p 1)] at h; exact h
      rw [hiV, hiH]
      have hm := mul_le_mul (hpt_V p) (hpt_H p) (abs_nonneg _)
        (mul_nonneg (hA_nn _) (inv_pos.mpr (hvarV.1 (-2) (p 1) (x0Tau P τ (p 0) (p 1)))).le)
      exact hm.trans_eq (by ring)
    have hint : Integrable (fun p => |phiVert_d0 P τ p| * |phiHoriz_d1 P τ p|) volume :=
      hcp.2.1.mono' (hder.1.2.2.2.2.1.abs.mul hder.1.2.2.2.1.abs).aestronglyMeasurable
        (Eventually.of_forall fun p => by rw [Real.norm_eq_abs, abs_of_nonneg (mul_nonneg (abs_nonneg _) (abs_nonneg _))]; exact hdom p)
    refine ⟨hint, (integral_mono hint hcp.2.1 hdom).trans (hcp.2.2.trans ?_)⟩
    have hBn : 0 ≤ ∫ u, lagrangianB P τ u := integral_nonneg hB_nn
    have h20 : 0 ≤ 20 * C_con * τ * D := by have := C_con_pos; positivity
    rw [sq]; exact mul_le_mul hA_int.2 hB_int.2 hBn h20
  have hvH := pair_x_slice_L1 hL hτ0 P hder.1.2.2.2.1 hslice_H (vTauField P τ) (vTauField_d1 P τ 1) (12 * C_con * D)
    hvh.1.1.1 (hvh.1.1.2.1 1) (hvh.1.2.2.2.2.2.2.1 1) hvh.1.2.1 (hvh.1.2.2.2.2.2.2.2.2.1 1).1
    (hvh.1.2.2.2.2.2.2.2.2.1 1).2 (by have := C_con_pos; positivity)
  have hvV := pair_y_slice_L1 hL hτ0 P hder.1.2.2.2.2.1 hslice_V (vTauField P τ) (vTauField_d1 P τ 0) (12 * C_con * D)
    hvh.1.1.1 (hvh.1.1.2.1 0) (hvh.1.2.2.2.2.2.2.1 0) hvh.1.2.1 (hvh.1.2.2.2.2.2.2.2.2.1 0).1
    (hvh.1.2.2.2.2.2.2.2.2.1 0).2 (by have := C_con_pos; positivity)
  have hhV := pair_y_slice_L1 hL hτ0 P hder.1.2.2.2.2.1 hslice_V (hTauField P τ) (hTauField_d1 P τ 0) (40 * C_con * τ * D)
    hvh.2.1.1 (hvh.2.1.2 0) (hvh.2.2.2.2.2.1 0) hvh.2.2.1 (hvh.2.2.2.2.2.2.1 0).1
    (hvh.2.2.2.2.2.2.1 0).2 (by have := C_con_pos; positivity)
  have hhV_eq : (fun p : Fin 2 → ℝ => |hTauField P τ p * phiVert_d0 P τ p|) =
      fun p => |phiVert_d0 P τ p| * hTauField P τ p := funext fun p => by
    rw [abs_mul, abs_of_nonneg (hvh.2.2.2.2.1 p).1, mul_comm]
  refine ⟨hslice_H, hslice_V, hprod_29,
    ⟨hvH.1, hvH.2.trans_eq (by ring)⟩,
    ⟨hvV.1, hvV.2.trans_eq (by ring)⟩,
    ⟨hhV_eq ▸ hhV.1, (hhV_eq ▸ hhV.2).trans_eq (by ring)⟩⟩

end SquarePacking
