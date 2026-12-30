module

public import SquarePacking.Lower.OrientationRigidity
public import Mathlib.Analysis.Calculus.ParametricIntegral
public import Mathlib.MeasureTheory.Group.Integral
public import Mathlib.MeasureTheory.Measure.Lebesgue.EqHaar
public import Mathlib.MeasureTheory.Measure.Haar.NormedSpace
public import Mathlib.MeasureTheory.Function.Floor

/-!
# Foundational 2D Packing Estimates (`SquarePacking.Foundations`)

Core analytical inequalities for unrestricted packings of rotated unit squares in `[0, L]^2`:
1. The tilt-gradient bound (`tilt_gradient_bound`) with explicit constant `C_con`;
2. The 1D FTC supremum bound (`ftc_1d_abs_le_half_L1`), the 2D Loomis-Whitney Sobolev inequality
   (`sobolev_2d_L2_le`), the tilt-energy bound (`tilt_energy_bound`) with explicit constant `C_sob`,
   and the slice-supremum estimate (`slice_sup_bound`);
3. The projection surplus inequality (`projection_surplus_raw`, `projection_surplus_ineq`) and the
   uniform wasted-area floor (`wastedArea_pos_floor`) with explicit constant `c_floor`.
-/

@[expose] public section

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

/-- Finite-sum integrability of real-valued functions. -/
theorem integrable_finset_sum_real {α ι : Type*} [MeasurableSpace α] {μ : Measure α}
    (s : Finset ι) {f : ι → α → ℝ} (hf : ∀ i ∈ s, Integrable (f i) μ) :
    Integrable (fun x => ∑ i ∈ s, f i x) μ := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | insert a s ha ih =>
    simp_rw [Finset.sum_insert ha]
    exact (hf a (Finset.mem_insert_self a s)).add (ih fun i hi => hf i (Finset.mem_insert_of_mem hi))

/-- Finite-sum linearity of Bochner integrals of real-valued functions. -/
theorem integral_finset_sum_real {α ι : Type*} [MeasurableSpace α] {μ : Measure α}
    (s : Finset ι) {f : ι → α → ℝ} (hf : ∀ i ∈ s, Integrable (f i) μ) :
    ∫ x, ∑ i ∈ s, f i x ∂μ = ∑ i ∈ s, ∫ x, f i x ∂μ := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | insert a s ha ih =>
    simp_rw [Finset.sum_insert ha]
    rw [integral_add (hf a (Finset.mem_insert_self a s))
      (integrable_finset_sum_real s fun i hi => hf i (Finset.mem_insert_of_mem hi)),
      ih fun i hi => hf i (Finset.mem_insert_of_mem hi)]

/-- Continuity of finite sums of real-valued functions. -/
theorem continuous_finset_sum_real {α ι : Type*} [TopologicalSpace α]
    (s : Finset ι) {f : ι → α → ℝ} (hf : ∀ i ∈ s, Continuous (f i)) :
    Continuous (fun x => ∑ i ∈ s, f i x) := by
  classical
  induction s using Finset.induction_on with
  | empty => simpa using continuous_const
  | insert a s ha ih =>
    simp_rw [Finset.sum_insert ha]
    exact (hf a (Finset.mem_insert_self a s)).add (ih fun i hi => hf i (Finset.mem_insert_of_mem hi))

/-- Negation invariance of Lebesgue measure on `Fin 2 → ℝ`. -/
instance instIsNegInvariantVolumeFin2 : (volume : Measure (Fin 2 → ℝ)).IsNegInvariant := by
  have h1 : (fun u : Fin 2 → ℝ => -u) = rigidEquiv 0 Real.pi := by
    funext u; ext i; fin_cases i <;> simp [rigidEquiv_apply, vec2, Real.cos_pi, Real.sin_pi]
  refine ⟨?_⟩
  change Measure.map (fun u : Fin 2 → ℝ => -u) volume = volume
  rw [h1]
  exact (rigidEquiv_measurePreserving 0 Real.pi).map_eq

/-- Shift a `HasDerivAt` at `0` to any basepoint `s : ℝ`. -/
theorem hasDerivAt_shift_zero {f : ℝ → ℝ} {f' s : ℝ}
    (h : HasDerivAt (fun h : ℝ => f (s + h)) f' (0 : ℝ)) :
    HasDerivAt f f' s := by
  rw [hasDerivAt_iff_tendsto_slope_zero] at h ⊢
  simpa [zero_add] using h

/-- Recombining coordinates from `fin2EquivProd` recovers the original vector. -/
@[simp] theorem vec2_fin2EquivProd (x : Fin 2 → ℝ) :
    vec2 (fin2EquivProd x).1 (fin2EquivProd x).2 = x := by
  ext i; fin_cases i <;> rfl

/-- Measurability of the open Euclidean ball `openBall2 x r`. -/
theorem openBall2_measurableSet (x : Fin 2 → ℝ) (r : ℝ) : MeasurableSet (openBall2 x r) := by
  have hopen : IsOpen (openBall2 x r) :=
    isOpen_lt ((((continuous_apply (0 : Fin 2)).sub continuous_const).pow 2).add
      (((continuous_apply (1 : Fin 2)).sub continuous_const).pow 2)) continuous_const
  exact hopen.measurableSet

/-- Product set-integral Fubini (`∫ p in s ×ˢ t, f p = ∫ x in s, ∫ y in t, f (x, y)`). -/
theorem setIntegral_prod_real {α β : Type*} [MeasurableSpace α] [MeasurableSpace β]
    {μ : Measure α} {ν : Measure β} [SFinite μ] [SFinite ν]
    {s : Set α} {t : Set β} {f : α × β → ℝ}
    (hf : IntegrableOn f (s ×ˢ t) (μ.prod ν)) :
    ∫ p in s ×ˢ t, f p ∂(μ.prod ν) = ∫ x in s, ∫ y in t, f (x, y) ∂ν ∂μ := by
  rw [IntegrableOn, ← Measure.prod_restrict] at hf
  rw [← Measure.prod_restrict]
  exact integral_prod f hf

/-- Symmetric product set-integral Fubini (`∫ p in s ×ˢ t, f p = ∫ y in t, ∫ x in s, f (x, y)`). -/
theorem setIntegral_prod_symm_real {α β : Type*} [MeasurableSpace α] [MeasurableSpace β]
    {μ : Measure α} {ν : Measure β} [SFinite μ] [SFinite ν]
    {s : Set α} {t : Set β} {f : α × β → ℝ}
    (hf : IntegrableOn f (s ×ˢ t) (μ.prod ν)) :
    ∫ p in s ×ˢ t, f p ∂(μ.prod ν) = ∫ y in t, ∫ x in s, f (x, y) ∂μ ∂ν := by
  rw [IntegrableOn, ← Measure.prod_restrict] at hf
  rw [← Measure.prod_restrict]
  exact integral_prod_symm f hf

/-! ## Section 1: Tile Fields, Smoothed Fields, and the Tilt-Gradient Bound -/

/-- Piecewise-constant tile field assigning `w q.angle` on `q.openRegion` (`0` on the void). -/
def tileField {L : ℝ} (P : Packing L) (w : ℝ → ℝ) (x : Fin 2 → ℝ) : ℝ :=
  ∑ q ∈ P.squares, q.openRegion.indicator (fun _ => w q.angle) x

/-- Smoothed tile field `mol2D (1/20) * tileField P w`. -/
def smoothTileField {L : ℝ} (P : Packing L) (w : ℝ → ℝ) : (Fin 2 → ℝ) → ℝ :=
  conv2D (mol2D (1 / 20)) (tileField P w)

/-- First partial derivative of `smoothTileField P w` along axis `a : Fin 2`. -/
def smoothTileField_d1 {L : ℝ} (P : Packing L) (w : ℝ → ℝ) (a : Fin 2) (x : Fin 2 → ℝ) : ℝ :=
  ∑ q ∈ P.squares, w q.angle * ∫ y in q.openRegion, mol2D_d1 (1 / 20) a (x - y)

/-- Explicit inner core `c_q + R(q.angle)[-2/5, 2/5]^2 ⊂ q.openRegion` at distance `≥ 1/10 > 1/20`
from `∂q`. -/
def UnitSquare.innerBox (q : UnitSquare) : Set (Fin 2 → ℝ) :=
  (rigidEquiv q.center q.angle).symm ⁻¹' Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-(2 / 5 : ℝ)) (2 / 5)

theorem UnitSquare.innerBox_props (q : UnitSquare) :
    MeasurableSet q.innerBox ∧
    q.innerBox ⊆ q.openRegion ∧
    volume q.innerBox = ENNReal.ofReal (16 / 25 : ℝ) ∧
    (∀ x ∈ q.innerBox, ∀ y : Fin 2 → ℝ, normSq2 (x - y) < (1 / 20 : ℝ) ^ 2 → y ∈ q.openRegion) := by
  let e := rigidEquiv q.center q.angle
  have he_mp := rigidEquiv_measurePreserving q.center q.angle
  have hbox_meas : MeasurableSet (Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-(2 / 5 : ℝ)) (2 / 5)) :=
    MeasurableSet.univ_pi fun _ => measurableSet_Icc
  refine ⟨hbox_meas.preimage e.symm.measurable, ?_, ?_, ?_⟩
  · intro x hx
    have hpre := q.preimage_openRegion
    have hx' : e.symm x ∈ stdOpenSquare := fun a _ => by
      have ha := hx a (Set.mem_univ a); exact ⟨by linarith [ha.1], by linarith [ha.2]⟩
    rw [← hpre, Set.mem_preimage, e.apply_symm_apply] at hx'; exact hx'
  · unfold UnitSquare.innerBox
    rw [he_mp.symm.measure_preimage hbox_meas.nullMeasurableSet,
      MeasureTheory.volume_pi_pi, Fin.prod_univ_two, Real.volume_Icc,
      ← ENNReal.ofReal_mul (by norm_num)]
    congr 1; norm_num
  · intro x hx y hy
    have hdist : normSq2 (e.symm y - e.symm x) < (1 / 20 : ℝ) ^ 2 := by
      have h := rigidEquiv_preserves_normSq q.center q.angle (e.symm y) (e.symm x)
      rw [e.apply_symm_apply, e.apply_symm_apply] at h
      have hsym : normSq2 (y - x) = normSq2 (x - y) := by unfold normSq2; simp only [Pi.sub_apply]; ring
      linarith only [h, hsym, hy]
    have hmem : e.symm y ∈ stdOpenSquare := fun a _ => by
      unfold normSq2 at hdist; simp only [Pi.sub_apply] at hdist
      fin_cases a
      · have ha : -(2 / 5 : ℝ) ≤ e.symm x 0 ∧ e.symm x 0 ≤ 2 / 5 := hx 0 (Set.mem_univ 0)
        have hsq : (e.symm y 0 - e.symm x 0) ^ 2 < (1 / 20 : ℝ) ^ 2 := by
          nlinarith only [hdist, sq_nonneg (e.symm y 1 - e.symm x 1)]
        rw [← sq_abs] at hsq
        have habs : |e.symm y 0 - e.symm x 0| < 1 / 20 := by nlinarith only [hsq, abs_nonneg (e.symm y 0 - e.symm x 0)]
        rcases abs_lt.mp habs with ⟨d1, d2⟩
        change -(1 / 2 : ℝ) < e.symm y 0 ∧ e.symm y 0 < 1 / 2
        exact ⟨by linarith only [ha.1, d1], by linarith only [ha.2, d2]⟩
      · have ha : -(2 / 5 : ℝ) ≤ e.symm x 1 ∧ e.symm x 1 ≤ 2 / 5 := hx 1 (Set.mem_univ 1)
        have hsq : (e.symm y 1 - e.symm x 1) ^ 2 < (1 / 20 : ℝ) ^ 2 := by
          nlinarith only [hdist, sq_nonneg (e.symm y 0 - e.symm x 0)]
        rw [← sq_abs] at hsq
        have habs : |e.symm y 1 - e.symm x 1| < 1 / 20 := by nlinarith only [hsq, abs_nonneg (e.symm y 1 - e.symm x 1)]
        rcases abs_lt.mp habs with ⟨d1, d2⟩
        change -(1 / 2 : ℝ) < e.symm y 1 ∧ e.symm y 1 < 1 / 2
        exact ⟨by linarith only [ha.1, d1], by linarith only [ha.2, d2]⟩
    have hpre := q.preimage_openRegion
    rw [← hpre, Set.mem_preimage, e.apply_symm_apply] at hmem; exact hmem

/-- Helper: `smoothTileField P w` written as a finite sum over `P.squares`. -/
theorem smoothTileField_eq_sum {L : ℝ} (P : Packing L) (w : ℝ → ℝ) (x : Fin 2 → ℝ) :
    smoothTileField P w x =
      ∑ q ∈ P.squares, w q.angle * ∫ y in q.openRegion, mol2D (1 / 20) (x - y) := by
  unfold smoothTileField conv2D tileField
  simp_rw [Finset.mul_sum]
  have hint : ∀ q ∈ P.squares, Integrable
      (fun y => mol2D (1 / 20) (x - y) * q.openRegion.indicator (fun _ => w q.angle) y) volume := fun q _ => by
    have hrew : (fun y => mol2D (1 / 20) (x - y) * q.openRegion.indicator (fun _ => w q.angle) y) =
        q.openRegion.indicator (fun y => w q.angle * mol2D (1 / 20) (x - y)) := by
      funext y; by_cases hy : y ∈ q.openRegion <;> simp [hy, mul_comm]
    rw [hrew, integrable_indicator_iff q.openRegion_measurableSet]
    exact ((continuous_const.mul ((mol2D_continuous (1 / 20)).comp (continuous_const.sub continuous_id))).continuousOn.integrableOn_compact
      q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
  rw [integral_finset_sum_real P.squares hint]
  refine Finset.sum_congr rfl fun q _ => ?_
  have hrew : (fun y => mol2D (1 / 20) (x - y) * q.openRegion.indicator (fun _ => w q.angle) y) =
      q.openRegion.indicator (fun y => w q.angle * mol2D (1 / 20) (x - y)) := by
    funext y; by_cases hy : y ∈ q.openRegion <;> simp [hy, mul_comm]
  rw [hrew, integral_indicator q.openRegion_measurableSet, integral_const_mul]

/-- Helper: `smoothTileField_d1 P w a` equals `conv2D (mol2D_d1 (1/20) a) (tileField P w)`. -/
theorem smoothTileField_d1_eq_conv {L : ℝ} (P : Packing L) (w : ℝ → ℝ) (a : Fin 2) (x : Fin 2 → ℝ) :
    smoothTileField_d1 P w a x = conv2D (mol2D_d1 (1 / 20) a) (tileField P w) x := by
  unfold smoothTileField_d1 conv2D tileField
  simp_rw [Finset.mul_sum]
  have hp := mol2D_d1_props (by norm_num : (0 : ℝ) < 1 / 20) a
  have hint : ∀ q ∈ P.squares, Integrable
      (fun y => mol2D_d1 (1 / 20) a (x - y) * q.openRegion.indicator (fun _ => w q.angle) y) volume := fun q _ => by
    have hrew : (fun y => mol2D_d1 (1 / 20) a (x - y) * q.openRegion.indicator (fun _ => w q.angle) y) =
        q.openRegion.indicator (fun y => w q.angle * mol2D_d1 (1 / 20) a (x - y)) := by
      funext y; by_cases hy : y ∈ q.openRegion <;> simp [hy, mul_comm]
    rw [hrew, integrable_indicator_iff q.openRegion_measurableSet]
    exact ((continuous_const.mul (hp.1.comp (continuous_const.sub continuous_id))).continuousOn.integrableOn_compact
      q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
  rw [integral_finset_sum_real P.squares hint]
  refine Finset.sum_congr rfl fun q _ => ?_
  have hrew : (fun y => mol2D_d1 (1 / 20) a (x - y) * q.openRegion.indicator (fun _ => w q.angle) y) =
      q.openRegion.indicator (fun y => w q.angle * mol2D_d1 (1 / 20) a (x - y)) := by
    funext y; by_cases hy : y ∈ q.openRegion <;> simp [hy, mul_comm]
  rw [hrew, integral_indicator q.openRegion_measurableSet, integral_const_mul]

/-- Oddness gives `∫ u, mol2D_d1 r a u = 0`. -/
theorem integral_mol2D_d1_zero {r : ℝ} (_hr : 0 < r) (a : Fin 2) :
    ∫ u : Fin 2 → ℝ, mol2D_d1 r a u = 0 := by
  have hodd : ∀ u : Fin 2 → ℝ, mol2D_d1 r a (-u) = -mol2D_d1 r a u := fun u => by
    unfold mol2D_d1 mol2D_unit_d1
    have h0 : (-u 0 / r) ^ 2 = (u 0 / r) ^ 2 := by ring
    have h1 : (-u 1 / r) ^ 2 = (u 1 / r) ^ 2 := by ring
    simp only [Pi.neg_apply, h0, h1]; ring
  have hneg : ∫ u : Fin 2 → ℝ, mol2D_d1 r a (-u) = ∫ u : Fin 2 → ℝ, mol2D_d1 r a u :=
    integral_neg_eq_self (mol2D_d1 r a) volume
  simp_rw [hodd, integral_neg] at hneg
  linarith only [hneg]

/-- Regularity and axial differentiability of `smoothTileField P w`. -/
theorem smoothTileField_regularity {L : ℝ} (P : Packing L) (w : ℝ → ℝ) :
    Continuous (smoothTileField P w) ∧
    (∀ a, Continuous (smoothTileField_d1 P w a)) ∧
    (∀ a x, HasDerivAt (fun s : ℝ => smoothTileField P w (x + s • stdBasis2 a)) (smoothTileField_d1 P w a x) (0 : ℝ)) ∧
    (∀ x, x ∉ symBox (L + 1) → smoothTileField P w x = 0) ∧
    (∀ a x, x ∉ symBox (L + 1) → smoothTileField_d1 P w a x = 0) := by
  have hfar : ∀ x, x ∉ symBox (L + 1) → ∀ q ∈ P.squares, ∀ y ∈ q.openRegion,
      (1 / 20 : ℝ) ^ 2 ≤ (x 0 - y 0) ^ 2 + (x 1 - y 1) ^ 2 := by
    intro x hx q hq y hy
    rcases P.inBox q hq y hy with ⟨h0l, h0u, h1l, h1u⟩
    unfold symBox at hx; simp only [Set.mem_ofPred_eq, not_and_or, not_le] at hx
    rcases hx with h0 | h1
    · rcases lt_abs.mp h0 with h | h <;> nlinarith only [h, h0l, h0u, sq_nonneg (x 1 - y 1)]
    · rcases lt_abs.mp h1 with h | h <;> nlinarith only [h, h1l, h1u, sq_nonneg (x 0 - y 0)]
  have hp1 := fun a => mol2D_d1_props (by norm_num : (0 : ℝ) < 1 / 20) a
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · rw [show smoothTileField P w = fun x => ∑ q ∈ P.squares, w q.angle * ∫ y in q.openRegion, mol2D (1 / 20) (x - y) from
      funext (smoothTileField_eq_sum P w)]
    refine continuous_finset_sum_real _ fun q _ => continuous_const.mul ?_
    refine continuous_of_dominated (bound := fun _ => 7 / (Real.pi * (1 / 20 : ℝ) ^ 2))
      (fun z => ((mol2D_continuous (1 / 20)).comp (continuous_const.sub continuous_id)).aestronglyMeasurable)
      (fun z => Eventually.of_forall fun y => by
        rw [Real.norm_eq_abs, abs_of_nonneg (mol2D_nonneg (by norm_num) _)]; exact mol2D_le (by norm_num) _)
      (integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top))
      (Eventually.of_forall fun y => (mol2D_continuous (1 / 20)).comp (continuous_id.sub continuous_const))
  · intro a
    unfold smoothTileField_d1
    refine continuous_finset_sum_real _ fun q _ => continuous_const.mul ?_
    refine continuous_of_dominated (bound := fun _ => K1_mol2D / (Real.pi * (1 / 20 : ℝ) ^ 3))
      (fun z => ((hp1 a).1.comp (continuous_const.sub continuous_id)).aestronglyMeasurable)
      (fun z => Eventually.of_forall fun y => by rw [Real.norm_eq_abs]; exact (hp1 a).2.2.1 _)
      (integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top))
      (Eventually.of_forall fun y => (hp1 a).1.comp (continuous_id.sub continuous_const))
  · intro a x
    have hfun : (fun s : ℝ => smoothTileField P w (x + s • stdBasis2 a)) =
        fun s : ℝ => ∑ q ∈ P.squares, w q.angle * ∫ y in q.openRegion, mol2D (1 / 20) (x + s • stdBasis2 a - y) :=
      funext fun s => smoothTileField_eq_sum P w _
    rw [hfun]; unfold smoothTileField_d1
    refine HasDerivAt.fun_sum fun q _ => HasDerivAt.const_mul (w q.angle) ?_
    have hdom := hasDerivAt_integral_of_dominated_loc_of_deriv_le
      (μ := volume.restrict q.openRegion)
      (F := fun (s : ℝ) (y : Fin 2 → ℝ) => mol2D (1 / 20) (x + s • stdBasis2 a - y))
      (F' := fun (s : ℝ) (y : Fin 2 → ℝ) => mol2D_d1 (1 / 20) a (x + s • stdBasis2 a - y))
      (bound := fun _ => K1_mol2D / (Real.pi * (1 / 20 : ℝ) ^ 3))
      (Metric.ball_mem_nhds (0 : ℝ) one_pos)
      (Eventually.of_forall fun s => ((mol2D_continuous (1 / 20)).comp (continuous_const.sub continuous_id)).aestronglyMeasurable)
      (((mol2D_continuous (1 / 20)).comp (continuous_const.sub continuous_id)).continuousOn.integrableOn_compact q.closedRegion_isCompact
        |>.mono_set q.openRegion_subset_closedRegion)
      (((hp1 a).1.comp (continuous_const.sub continuous_id)).aestronglyMeasurable)
      (Eventually.of_forall fun y s _ => by rw [Real.norm_eq_abs]; exact (hp1 a).2.2.1 _)
      (integrableOn_const (by rw [q.volume_openRegion]; exact ENNReal.one_ne_top))
      (Eventually.of_forall fun y s _ => by
        refine hasDerivAt_shift_zero ?_
        have hd := mol2D_hasDerivAt_axis (by norm_num : (0 : ℝ) < 1 / 20) a (x + s • stdBasis2 a - y)
        have hfn : (fun h : ℝ => mol2D (1 / 20) (x + (s + h) • stdBasis2 a - y)) =
            fun h : ℝ => mol2D (1 / 20) (x + s • stdBasis2 a - y + h • stdBasis2 a) := by
          funext h; congr 1; ext i; simp only [Pi.sub_apply, Pi.add_apply, Pi.smul_apply, smul_eq_mul, stdBasis2]; split_ifs <;> ring
        rwa [hfn])
    simpa using hdom.2
  · intro x hx; rw [smoothTileField_eq_sum]
    refine Finset.sum_eq_zero fun q hq => ?_
    rw [setIntegral_eq_zero_of_forall_eq_zero fun y hy => mol2D_zero_of_normSq_ge (by norm_num) (hfar x hx q hq y hy), mul_zero]
  · intro a x hx; unfold smoothTileField_d1
    refine Finset.sum_eq_zero fun q hq => ?_
    rw [setIntegral_eq_zero_of_forall_eq_zero fun y hy => (hp1 a).2.1 _ (hfar x hx q hq y hy), mul_zero]

/-- **2D Tilt-Gradient Bound (`tilt_gradient_bound`)**: for every `L > 0`, every packing
`P : Packing L`, every `C_4`-invariant Lipschitz weight `w` with `w 0 = 0`, and every axis `a`,
`∫ x, |smoothTileField_d1 P w a x| ≤ C_con * Lw * wastedArea P`. -/
theorem tilt_gradient_bound {L : ℝ} (hL : 0 < L) (P : Packing L) (w : ℝ → ℝ) {Lw : ℝ}
    (hw : IsC4TiltWeight w Lw) (a : Fin 2) :
    (∀ x, HasDerivAt (fun s : ℝ => smoothTileField P w (x + s • stdBasis2 a)) (smoothTileField_d1 P w a x) (0 : ℝ)) ∧
    Integrable (smoothTileField_d1 P w a) volume ∧
    ∫ x : Fin 2 → ℝ, |smoothTileField_d1 P w a x| ≤ C_con * Lw * wastedArea P := by
  classical
  have hreg := smoothTileField_regularity P w
  have hp1 := mol2D_d1_props (by norm_num : (0 : ℝ) < 1 / 20) a
  have hK := isCompact_univ_pi fun _ : Fin 2 => isCompact_Icc (a := -(L + 1)) (b := L + 1)
  have hd_int : Integrable (smoothTileField_d1 P w a) volume :=
    (hreg.2.1 a).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact hK fun x hx => by
      by_contra hnot; apply hx; apply hreg.2.2.2.2 a x
      intro hm; apply hnot; intro i _; exact abs_le.mp (by fin_cases i; exact hm.1; exact hm.2))
  refine ⟨hreg.2.2.1 a, hd_int, ?_⟩
  -- Pinwheel exterior completion covering `symBox (L + 10)`
  rcases exteriorCompletion hL (by linarith : 0 ≤ L + 10) with ⟨E, hE_ang, hE_disjB, hE_disj, hE_cov⟩
  -- Pointwise averaging bound on `x ∈ symBox (L + 1)`
  let B0 : Set (Fin 2 → ℝ) := openBall2 0 (1 / 20)
  have hB0_meas : MeasurableSet B0 :=
    (isOpen_lt ((((continuous_apply 0).sub continuous_const).pow 2).add
      (((continuous_apply 1).sub continuous_const).pow 2)) continuous_const).measurableSet
  have hB0_vol_pos : 0 < (volume B0).toReal := by
    have hsub : Set.pi Set.univ (fun _ : Fin 2 => Set.Ioo (-(1 / 40 : ℝ)) (1 / 40)) ⊆ B0 := by
      intro u hu; change (u 0 - 0) ^ 2 + (u 1 - 0) ^ 2 < (1 / 20 : ℝ) ^ 2
      have h0 := hu 0 (Set.mem_univ 0); have h1 := hu 1 (Set.mem_univ 1)
      simp only [Set.mem_Ioo] at h0 h1; nlinarith only [h0.1, h0.2, h1.1, h1.2]
    have h1 : ENNReal.ofReal ((1 / 20 : ℝ) ^ 2) ≤ volume B0 := by
      calc ENNReal.ofReal ((1 / 20 : ℝ) ^ 2)
          = volume (Set.pi Set.univ fun _ : Fin 2 => Set.Ioo (-(1 / 40 : ℝ)) (1 / 40)) := by
            rw [MeasureTheory.volume_pi_pi, Fin.prod_univ_two, Real.volume_Ioo, ← ENNReal.ofReal_mul (by norm_num)]
            congr 1; norm_num
        _ ≤ volume B0 := measure_mono hsub
    have hfin : volume B0 ≠ ⊤ := ne_top_of_le_ne_top ENNReal.ofReal_ne_top (volume_openBall2_le 0 (by norm_num))
    have hle := ENNReal.toReal_mono hfin h1
    rw [ENNReal.toReal_ofReal (by norm_num)] at hle; linarith only [hle]
  have hB0_fin : volume B0 ≠ ⊤ := ne_top_of_le_ne_top ENNReal.ofReal_ne_top (volume_openBall2_le 0 (by norm_num))
  let vB0 : ℝ := (volume B0).toReal
  let K : (Fin 2 → ℝ) → ℝ := fun u => |mol2D_d1 (1 / 20) a u|
  have hK_int : Integrable K volume := hp1.2.2.2.1.abs
  have hK_L1 : ∫ u, K u ≤ 20 * K1_mol2D := by
    have h := hp1.2.2.2.2; dsimp only [K]
    linarith only [h, show K1_mol2D / (1 / 20 : ℝ) = 20 * K1_mol2D by ring]
  have hK_L1_nn : 0 ≤ ∫ u, K u := integral_nonneg fun _ => abs_nonneg _
  -- Null boundary set `N := ⋃ q ∈ P.squares ∪ E, q.closedRegion \ q.openRegion`
  let N : Set (Fin 2 → ℝ) := ⋃ q ∈ P.squares ∪ E, q.closedRegion \ q.openRegion
  have hN_null : volume N = 0 := by
    refine le_antisymm ?_ bot_le
    calc volume N ≤ ∑ q ∈ P.squares ∪ E, volume (q.closedRegion \ q.openRegion) := measure_biUnion_finset_le _ _
      _ = ∑ _q ∈ P.squares ∪ E, (0 : ℝ≥0∞) := Finset.sum_congr rfl fun q _ => q.volume_boundary_zero
      _ = 0 := by simp
  -- Pairwise bound for `x ∈ symBox (L + 1)` and `y, z ∈ openBall2 x (1/20) \ N`
  have hdiff_bd : ∀ x ∈ symBox (L + 1), ∀ y ∈ openBall2 x (1 / 20), ∀ z ∈ openBall2 x (1 / 20),
      y ∉ N → z ∉ N →
      |tileField P w y - tileField P w z| ≤
        Lw * (Real.pi / 4) * (P.void.indicator (fun _ => (1 : ℝ)) y + P.void.indicator (fun _ => (1 : ℝ)) z) +
        Lw * C_loc * (volume (P.void ∩ openBall2 x 2)).toReal := by
    intro x hx y hy z hz hyN hzN
    have htf_abs : ∀ u, |tileField P w u| ≤ Lw * (Real.pi / 4) := fun u => by
      by_cases hex : ∃ q ∈ P.squares, u ∈ q.openRegion
      · rcases hex with ⟨q, hqP, huq⟩
        have hval : tileField P w u = w q.angle := by
          unfold tileField
          rw [Finset.sum_eq_single q
            (fun q' hq' hne => Set.indicator_of_notMem (fun h => Set.disjoint_left.mp (P.pairwiseDisjoint hq' hqP hne) h huq) _)
            (fun h => absurd hqP h), Set.indicator_of_mem huq]
        rw [hval]; exact hw.abs_le q.angle
      · push Not at hex
        have hval : tileField P w u = 0 := Finset.sum_eq_zero fun q hq => Set.indicator_of_notMem (hex q hq) _
        rw [hval, abs_zero]; exact mul_nonneg hw.hL_nn (by positivity)
    have hC_nn : 0 ≤ Lw * C_loc * (volume (P.void ∩ openBall2 x 2)).toReal :=
      mul_nonneg (mul_nonneg hw.hL_nn C_loc_pos.le) ENNReal.toReal_nonneg
    by_cases hyV : y ∈ P.void
    · have htf_y : tileField P w y = 0 := Finset.sum_eq_zero fun q hq =>
        Set.indicator_of_notMem (fun h => hyV.2 (Set.mem_biUnion hq h)) _
      rw [htf_y, zero_sub, abs_neg, Set.indicator_of_mem hyV]
      have hz_nn : 0 ≤ P.void.indicator (fun _ => (1 : ℝ)) z := Set.indicator_nonneg (fun _ _ => zero_le_one) z
      have hterm : 0 ≤ Lw * (Real.pi / 4) * P.void.indicator (fun _ => (1 : ℝ)) z :=
        mul_nonneg (mul_nonneg hw.hL_nn (by positivity)) hz_nn
      have h1 := htf_abs z
      linarith only [h1, hterm, hC_nn]
    · by_cases hzV : z ∈ P.void
      · have htf_z : tileField P w z = 0 := Finset.sum_eq_zero fun q hq =>
          Set.indicator_of_notMem (fun h => hzV.2 (Set.mem_biUnion hq h)) _
        rw [htf_z, sub_zero, Set.indicator_of_mem hzV]
        have hy_nn : 0 ≤ P.void.indicator (fun _ => (1 : ℝ)) y := Set.indicator_nonneg (fun _ _ => zero_le_one) y
        have hterm : 0 ≤ Lw * (Real.pi / 4) * P.void.indicator (fun _ => (1 : ℝ)) y :=
          mul_nonneg (mul_nonneg hw.hL_nn (by positivity)) hy_nn
        have h1 := htf_abs y
        linarith only [h1, hterm, hC_nn]
      · -- Both `y, z ∉ P.void` and `y, z ∉ N` ⇒ each lies in `q.openRegion` for some `q ∈ P.squares ∪ E`!
        have hfind : ∀ u ∈ openBall2 x (1 / 20), u ∉ P.void → u ∉ N →
            ∃ q, (q ∈ P.squares ∨ q ∈ E) ∧ u ∈ q.openRegion ∧ tileField P w u = w q.angle := by
          intro u hu huV huN
          by_cases hbox : u ∈ box0L L
          · have hex : ∃ q ∈ P.squares, u ∈ q.openRegion := by
              by_contra hno; push Not at hno
              exact huV ⟨hbox, fun hU => by rcases Set.mem_iUnion₂.mp hU with ⟨q, hq, huq⟩; exact hno q hq huq⟩
            rcases hex with ⟨q, hq, huq⟩
            refine ⟨q, Or.inl hq, huq, ?_⟩
            unfold tileField
            rw [Finset.sum_eq_single q
              (fun q' hq' hne => Set.indicator_of_notMem (fun h => Set.disjoint_left.mp (P.pairwiseDisjoint hq' hq hne) h huq) _)
              (fun h => absurd hq h), Set.indicator_of_mem huq]
          · have husym : u ∈ symBox (L + 10) := by
              have hsq : normSq2 (u - x) < (1 / 20 : ℝ) ^ 2 := hu
              unfold normSq2 at hsq; simp only [Pi.sub_apply] at hsq
              have h0 : |u 0 - x 0| < 1 / 20 := by
                have : (u 0 - x 0) ^ 2 < (1 / 20 : ℝ) ^ 2 := by nlinarith only [hsq, sq_nonneg (u 1 - x 1)]
                rw [← sq_abs] at this; nlinarith only [this, abs_nonneg (u 0 - x 0)]
              have h1 : |u 1 - x 1| < 1 / 20 := by
                have : (u 1 - x 1) ^ 2 < (1 / 20 : ℝ) ^ 2 := by nlinarith only [hsq, sq_nonneg (u 0 - x 0)]
                rw [← sq_abs] at this; nlinarith only [this, abs_nonneg (u 1 - x 1)]
              have ht0 : |u 0| ≤ |u 0 - x 0| + |x 0| := by simpa using abs_add_le (u 0 - x 0) (x 0)
              have ht1 : |u 1| ≤ |u 1 - x 1| + |x 1| := by simpa using abs_add_le (u 1 - x 1) (x 1)
              exact ⟨by linarith only [ht0, h0, hx.1], by linarith only [ht1, h1, hx.2]⟩
            rcases hE_cov u husym hbox with ⟨q, hqE, hucl⟩
            have huq : u ∈ q.openRegion := by
              by_contra hnot; exact huN (Set.mem_biUnion (Finset.mem_union_right P.squares hqE) ⟨hucl, hnot⟩)
            refine ⟨q, Or.inr hqE, huq, ?_⟩
            rw [hE_ang q hqE, hw.hZero]
            exact Finset.sum_eq_zero fun q' hq' => Set.indicator_of_notMem
              (fun h => Set.disjoint_left.mp (hE_disjB q hqE) huq (P.inBox q' hq' u h)) _
        rcases hfind y hy hyV hyN with ⟨q1, hq1, hy1, hval1⟩
        rcases hfind z hz hzV hzN with ⟨q2, hq2, hz2, hval2⟩
        rw [hval1, hval2, Set.indicator_of_notMem hyV, Set.indicator_of_notMem hzV, add_zero, mul_zero, zero_add]
        have hxB : max |x 0| |x 1| + 2 ≤ L + 10 := by linarith only [max_le hx.1 hx.2]
        have hloc := local_orientation_jump_le_void hL P E hE_disjB hE_disj hE_cov hxB hq1 hq2 ⟨y, hy1, hy⟩ ⟨z, hz2, hz⟩
        exact ((hw.hLip q1.angle q2.angle).trans (mul_le_mul_of_nonneg_left hloc hw.hL_nn)).trans_eq (by ring)
  -- Pointwise integral upper bound for all `x : Fin 2 → ℝ`
  let f1 : (Fin 2 → ℝ) → ℝ := fun x => Lw * (Real.pi / 4) * ∫ y, K (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y
  let f2 : (Fin 2 → ℝ) → ℝ := fun x =>
    Lw * (Real.pi / 4) * (20 * K1_mol2D / vB0) * ∫ z in openBall2 x (1 / 20), P.void.indicator (fun _ => (1 : ℝ)) z
  let f3 : (Fin 2 → ℝ) → ℝ := fun x =>
    Lw * C_loc * (20 * K1_mol2D) * ∫ y in openBall2 x 2, P.void.indicator (fun _ => (1 : ℝ)) y
  have hpt_bd : ∀ x : Fin 2 → ℝ, |smoothTileField_d1 P w a x| ≤ f1 x + f2 x + f3 x := by
    intro x
    by_cases hx : x ∈ symBox (L + 1)
    · have hzero_int : ∀ z : Fin 2 → ℝ,
          smoothTileField_d1 P w a x =
            ∫ y in openBall2 x (1 / 20), mol2D_d1 (1 / 20) a (x - y) * (tileField P w y - tileField P w z) := by
        intro z
        rw [smoothTileField_d1_eq_conv]; unfold conv2D
        have h1 : ∫ y, mol2D_d1 (1 / 20) a (x - y) * tileField P w z = 0 := by
          rw [integral_mul_const, integral_sub_left_eq_self (mol2D_d1 (1 / 20) a) volume x,
            integral_mol2D_d1_zero (by norm_num), zero_mul]
        have hint_tf : Integrable (fun y => mol2D_d1 (1 / 20) a (x - y) * tileField P w y) volume := by
          have hcomp : (fun y => mol2D_d1 (1 / 20) a (x - y) * tileField P w y) =
              fun y => ∑ q ∈ P.squares, q.openRegion.indicator (fun u => w q.angle * mol2D_d1 (1 / 20) a (x - u)) y := by
            funext y; unfold tileField; rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun q _ => ?_
            by_cases hy : y ∈ q.openRegion <;> simp [hy, mul_comm]
          rw [hcomp]; refine integrable_finset_sum_real P.squares fun q _ => ?_
          rw [integrable_indicator_iff q.openRegion_measurableSet]
          exact ((continuous_const.mul (hp1.1.comp (continuous_const.sub continuous_id))).continuousOn.integrableOn_compact
            q.closedRegion_isCompact).mono_set q.openRegion_subset_closedRegion
        have hint_c : Integrable (fun y => mol2D_d1 (1 / 20) a (x - y) * tileField P w z) volume :=
          (hp1.2.2.2.1.comp_sub_left x).mul_const _
        have hsub : ∫ y, mol2D_d1 (1 / 20) a (x - y) * (tileField P w y - tileField P w z) =
            ∫ y, mol2D_d1 (1 / 20) a (x - y) * tileField P w y := by
          simp_rw [mul_sub]; rw [integral_sub hint_tf hint_c, h1, sub_zero]
        rw [← hsub, ← integral_indicator (openBall2_measurableSet x (1 / 20))]
        refine integral_congr_ae (Eventually.of_forall fun y => ?_)
        by_cases hy : y ∈ openBall2 x (1 / 20)
        · rw [Set.indicator_of_mem hy]
        · rw [Set.indicator_of_notMem hy]
          have hge : (1 / 20 : ℝ) ^ 2 ≤ (x - y) 0 ^ 2 + (x - y) 1 ^ 2 := by
            unfold openBall2 normSq2 at hy; simp only [Set.mem_ofPred_eq, not_lt, Pi.sub_apply] at hy
            simp only [Pi.sub_apply]
            linarith only [hy, show (y 0 - x 0) ^ 2 + (y 1 - x 1) ^ 2 = (x 0 - y 0) ^ 2 + (x 1 - y 1) ^ 2 by ring]
          dsimp only; rw [hp1.2.1 (x - y) hge, zero_mul]
      have hBx_vol : (volume (openBall2 x (1 / 20))).toReal = vB0 := by
        have heq : openBall2 x (1 / 20) = (fun u => -x + u) ⁻¹' B0 := by
          ext u; change normSq2 (u - x) < (1 / 20 : ℝ) ^ 2 ↔ normSq2 (-x + u - 0) < (1 / 20 : ℝ) ^ 2
          rw [sub_zero, neg_add_eq_sub]
        rw [heq, measure_preimage_add volume (-x)]
      have hBx_meas : MeasurableSet (openBall2 x (1 / 20)) := openBall2_measurableSet x (1 / 20)
      have hBx_fin : volume (openBall2 x (1 / 20)) ≠ ⊤ :=
        ne_top_of_le_ne_top ENNReal.ofReal_ne_top (volume_openBall2_le x (by norm_num))
      -- Bound for a.e. `z ∈ openBall2 x (1/20)` (i.e. `z ∉ N`), then average over `z`!
      have h_for_z : ∀ z ∈ openBall2 x (1 / 20), z ∉ N →
          |smoothTileField_d1 P w a x| ≤
            f1 x + Lw * (Real.pi / 4) * (20 * K1_mol2D) * P.void.indicator (fun _ => (1 : ℝ)) z + f3 x := by
        intro z hz hzN
        rw [hzero_int z]
        have h1 : |∫ y in openBall2 x (1 / 20), mol2D_d1 (1 / 20) a (x - y) * (tileField P w y - tileField P w z)| ≤
            ∫ y in openBall2 x (1 / 20), K (x - y) * |tileField P w y - tileField P w z| := by
          calc |∫ y in openBall2 x (1 / 20), mol2D_d1 (1 / 20) a (x - y) * (tileField P w y - tileField P w z)|
              ≤ ∫ y in openBall2 x (1 / 20), |mol2D_d1 (1 / 20) a (x - y) * (tileField P w y - tileField P w z)| :=
                abs_integral_le_integral_abs
            _ = _ := by simp_rw [abs_mul]; rfl
        have h_ae : ∀ᵐ y ∂(volume.restrict (openBall2 x (1 / 20))), y ∈ openBall2 x (1 / 20) ∧ y ∉ N := by
          refine (ae_restrict_mem hBx_meas).and ?_
          rw [ae_restrict_iff' hBx_meas]
          have h0 : ∀ᵐ y ∂volume, y ∉ N := by rw [ae_iff]; simpa using hN_null
          filter_upwards [h0] with y hy _; exact hy
        have hint_lhs : IntegrableOn (fun y => K (x - y) * |tileField P w y - tileField P w z|) (openBall2 x (1 / 20)) volume := by
          have hM : ∀ y, |tileField P w y - tileField P w z| ≤ 2 * (Lw * (Real.pi / 4)) := fun y => by
            have htf_a : ∀ u, |tileField P w u| ≤ Lw * (Real.pi / 4) := fun u => by
              by_cases hex : ∃ q ∈ P.squares, u ∈ q.openRegion
              · rcases hex with ⟨q, hq, huq⟩
                have : tileField P w u = w q.angle := by
                  unfold tileField; rw [Finset.sum_eq_single q (fun q' hq' hne => Set.indicator_of_notMem
                    (fun h => Set.disjoint_left.mp (P.pairwiseDisjoint hq' hq hne) h huq) _) (fun h => absurd hq h),
                    Set.indicator_of_mem huq]
                rw [this]; exact hw.abs_le q.angle
              · push Not at hex
                rw [show tileField P w u = 0 from Finset.sum_eq_zero fun q hq => Set.indicator_of_notMem (hex q hq) _, abs_zero]
                exact mul_nonneg hw.hL_nn (by positivity)
            exact (abs_sub _ _).trans (by linarith only [htf_a y, htf_a z])
          have hmeas : AEStronglyMeasurable (fun y => K (x - y) * |tileField P w y - tileField P w z|) (volume.restrict (openBall2 x (1 / 20))) := by
            have hm1 : Measurable (fun y => K (x - y)) := (hp1.1.abs.comp (continuous_const.sub continuous_id)).measurable
            have hm2 : Measurable (tileField P w) := Finset.measurable_sum P.squares fun q _ => measurable_const.indicator q.openRegion_measurableSet
            exact (hm1.mul (continuous_abs.measurable.comp (hm2.sub measurable_const))).aestronglyMeasurable
          refine (hK_int.comp_sub_left x |>.const_mul (2 * (Lw * (Real.pi / 4)))).integrableOn.mono' hmeas (Eventually.of_forall fun y => ?_)
          rw [Real.norm_eq_abs, abs_mul, abs_of_nonneg (abs_nonneg _), abs_of_nonneg (abs_nonneg _)]
          calc K (x - y) * |tileField P w y - tileField P w z| ≤ K (x - y) * (2 * (Lw * (Real.pi / 4))) :=
                mul_le_mul_of_nonneg_left (hM y) (abs_nonneg _)
            _ = _ := mul_comm _ _
        have hvol_ind : (volume (P.void ∩ openBall2 x 2)).toReal = ∫ y in openBall2 x 2, P.void.indicator (fun _ => (1 : ℝ)) y := by
          rw [setIntegral_indicator P.void_measurableSet, setIntegral_const, smul_eq_mul, mul_one,
            Measure.real, Set.inter_comm]
        have hint_V : Integrable (fun y => K (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y) volume := by
          refine (hK_int.comp_sub_left x).mono'
            (((hp1.1.abs.comp (continuous_const.sub continuous_id)).measurable.mul
              (measurable_const.indicator P.void_measurableSet)).aestronglyMeasurable)
            (Eventually.of_forall fun y => ?_)
          rw [Real.norm_eq_abs, abs_mul, abs_of_nonneg (abs_nonneg _)]
          by_cases hyV : y ∈ P.void <;> simp [hyV, K]
        have h2 : ∫ y in openBall2 x (1 / 20), K (x - y) * |tileField P w y - tileField P w z| ≤
            f1 x + Lw * (Real.pi / 4) * (20 * K1_mol2D) * P.void.indicator (fun _ => (1 : ℝ)) z + f3 x := by
          let Rhs : (Fin 2 → ℝ) → ℝ := fun y =>
            Lw * (Real.pi / 4) * (K (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y) +
            (Lw * (Real.pi / 4) * P.void.indicator (fun _ => (1 : ℝ)) z +
              Lw * C_loc * (volume (P.void ∩ openBall2 x 2)).toReal) * K (x - y)
          have hRhs_int : IntegrableOn Rhs (openBall2 x (1 / 20)) volume :=
            (hint_V.const_mul _).integrableOn.add ((hK_int.comp_sub_left x).const_mul _).integrableOn
          have hmono : ∫ y in openBall2 x (1 / 20), K (x - y) * |tileField P w y - tileField P w z| ≤
              ∫ y in openBall2 x (1 / 20), Rhs y := by
            refine integral_mono_ae hint_lhs hRhs_int ?_
            filter_upwards [h_ae] with y ⟨hyB, hyN⟩
            have hdb := hdiff_bd x hx y hyB z hz hyN hzN
            have hmul := mul_le_mul_of_nonneg_left hdb (show 0 ≤ K (x - y) from abs_nonneg _)
            exact hmul.trans_eq (by dsimp only [Rhs]; ring)
          refine hmono.trans ?_
          rw [integral_add (hint_V.const_mul _).integrableOn ((hK_int.comp_sub_left x).const_mul _).integrableOn,
            integral_const_mul, integral_const_mul]
          have hI1 : ∫ y in openBall2 x (1 / 20), K (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y ≤
              ∫ y, K (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y :=
            setIntegral_le_integral hint_V (Eventually.of_forall fun y =>
              mul_nonneg (abs_nonneg _) (Set.indicator_nonneg (fun _ _ => zero_le_one) y))
          have hI2 : ∫ y in openBall2 x (1 / 20), K (x - y) ≤ 20 * K1_mol2D :=
            (setIntegral_le_integral (hK_int.comp_sub_left x) (Eventually.of_forall fun _ => abs_nonneg _)).trans
              (by rw [integral_sub_left_eq_self K volume x]; exact hK_L1)
          have hcoef_nn : 0 ≤ Lw * (Real.pi / 4) * P.void.indicator (fun _ => (1 : ℝ)) z +
              Lw * C_loc * (volume (P.void ∩ openBall2 x 2)).toReal :=
            add_nonneg (mul_nonneg (mul_nonneg hw.hL_nn (by positivity)) (Set.indicator_nonneg (fun _ _ => zero_le_one) z))
              (mul_nonneg (mul_nonneg hw.hL_nn C_loc_pos.le) ENNReal.toReal_nonneg)
          dsimp only [f1, f3]; rw [← hvol_ind]
          have hm1 := mul_le_mul_of_nonneg_left hI1 (mul_nonneg hw.hL_nn (by positivity) : 0 ≤ Lw * (Real.pi / 4))
          have hm2 := mul_le_mul_of_nonneg_left hI2 hcoef_nn
          linarith only [hm1, hm2]
        exact h1.trans h2
      -- Average `h_for_z` over `z ∈ openBall2 x (1/20)`
      have hint_z : IntegrableOn (fun z => P.void.indicator (fun _ => (1 : ℝ)) z) (openBall2 x (1 / 20)) volume :=
        (integrableOn_const (by exact hBx_fin)).indicator P.void_measurableSet
      have h_ae_z : ∀ᵐ z ∂(volume.restrict (openBall2 x (1 / 20))),
          |smoothTileField_d1 P w a x| ≤
            f1 x + Lw * (Real.pi / 4) * (20 * K1_mol2D) * P.void.indicator (fun _ => (1 : ℝ)) z + f3 x := by
        have h0 : ∀ᵐ z ∂volume, z ∉ N := by rw [ae_iff]; simpa using hN_null
        filter_upwards [ae_restrict_mem hBx_meas, (ae_restrict_iff' hBx_meas).mpr (h0.mono fun z hz _ => hz)] with z hzB hzN
        exact h_for_z z hzB hzN
      have havg := integral_mono_ae (integrableOn_const hBx_fin)
        (((integrableOn_const hBx_fin).add (hint_z.const_mul _)).add (integrableOn_const hBx_fin)) h_ae_z
      simp only [Pi.add_apply] at havg
      rw [setIntegral_const, smul_eq_mul, Measure.real, hBx_vol,
        integral_add (show IntegrableOn (fun z => f1 x + Lw * (Real.pi / 4) * (20 * K1_mol2D) * P.void.indicator (fun _ => (1 : ℝ)) z) (openBall2 x (1 / 20)) volume from (integrableOn_const hBx_fin).add (hint_z.const_mul _)) (integrableOn_const hBx_fin),
        integral_add (integrableOn_const hBx_fin) (hint_z.const_mul _),
        setIntegral_const, setIntegral_const, smul_eq_mul, smul_eq_mul, Measure.real, hBx_vol,
        integral_const_mul] at havg
      have hdiv := div_le_div_of_nonneg_right havg hB0_vol_pos.le
      rw [mul_div_cancel_left₀ _ hB0_vol_pos.ne'] at hdiv
      refine hdiv.trans_eq ?_; dsimp only [f2, f3, vB0]; field_simp [hB0_vol_pos.ne']
    · rw [hreg.2.2.2.2 a x hx, abs_zero]
      have h1 : 0 ≤ f1 x := mul_nonneg (mul_nonneg hw.hL_nn (by positivity))
        (integral_nonneg fun y => mul_nonneg (abs_nonneg _) (Set.indicator_nonneg (fun _ _ => zero_le_one) y))
      have h2 : 0 ≤ f2 x := mul_nonneg (mul_nonneg (mul_nonneg hw.hL_nn (by positivity)) (by unfold K1_mol2D; positivity))
        (setIntegral_nonneg (openBall2_measurableSet x (1 / 20))
          fun y _ => Set.indicator_nonneg (fun _ _ => zero_le_one) y)
      have h3 : 0 ≤ f3 x := mul_nonneg (mul_nonneg (mul_nonneg hw.hL_nn C_loc_pos.le) (by unfold K1_mol2D; positivity))
        (setIntegral_nonneg (openBall2_measurableSet x 2)
          fun y _ => Set.indicator_nonneg (fun _ _ => zero_le_one) y)
      linarith only [h1, h2, h3]
  -- Fubini integration of `f1`, `f2`, `f3` over `x : Fin 2 → ℝ`
  have hV_int : Integrable (P.void.indicator (fun _ => (1 : ℝ))) volume := by
    rw [integrable_indicator_iff P.void_measurableSet]
    exact integrableOn_const (by rw [(P.volume_void_eq_wastedArea hL.le).2]; exact ENNReal.ofReal_ne_top)
  have hV_val : ∫ y : Fin 2 → ℝ, P.void.indicator (fun _ => (1 : ℝ)) y = wastedArea P := by
    rw [integral_indicator P.void_measurableSet, setIntegral_const, smul_eq_mul, mul_one,
      Measure.real, (P.volume_void_eq_wastedArea hL.le).2, ENNReal.toReal_ofReal (wastedArea_nonneg P)]
  have hconv_fubini : ∀ (φ : (Fin 2 → ℝ) → ℝ), Integrable φ volume → (∀ u, 0 ≤ φ u) →
      Integrable (fun x : Fin 2 → ℝ => ∫ y, φ (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y) volume ∧
      ∫ x, (∫ y, φ (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y) = (∫ u, φ u) * wastedArea P := by
    intro φ hφ_int hφ_nn
    have hprod_int : Integrable (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) =>
        φ (p.1 - p.2) * P.void.indicator (fun _ => (1 : ℝ)) p.2) (volume.prod volume) := by
      let eS : (Fin 2 → ℝ) × (Fin 2 → ℝ) ≃ᵐ (Fin 2 → ℝ) × (Fin 2 → ℝ) :=
        { toFun := fun p => (p.1 - p.2, p.2)
          invFun := fun q => (q.1 + q.2, q.2)
          left_inv := fun ⟨a, b⟩ => by simp
          right_inv := fun ⟨a, b⟩ => by simp
          measurable_toFun := (measurable_fst.sub measurable_snd).prodMk measurable_snd
          measurable_invFun := (measurable_fst.add measurable_snd).prodMk measurable_snd }
      have heS_mp : MeasurePreserving eS (volume.prod volume) (volume.prod volume) := by
        refine ⟨eS.measurable, ?_⟩
        symm
        refine Measure.prod_eq fun s t hs ht => ?_
        symm
        rw [Measure.map_apply eS.measurable (hs.prod ht)]
        have hpre : eS ⁻¹' (s ×ˢ t) = {p : (Fin 2 → ℝ) × (Fin 2 → ℝ) | p.1 - p.2 ∈ s ∧ p.2 ∈ t} := rfl
        rw [Measure.prod_apply_symm ((hs.prod ht).preimage eS.measurable), hpre]
        have hslice : ∀ y : Fin 2 → ℝ, volume ((fun x => (x, y)) ⁻¹' {p | p.1 - p.2 ∈ s ∧ p.2 ∈ t}) =
            t.indicator (fun _ => volume s) y := fun y => by
          by_cases hy : y ∈ t
          · rw [Set.indicator_of_mem hy]
            have hset : (fun x => (x, y)) ⁻¹' {p | p.1 - p.2 ∈ s ∧ p.2 ∈ t} = (fun x => x + (-y)) ⁻¹' s := by
              ext x; simp [hy, sub_eq_add_neg]
            rw [hset]; exact measure_preimage_add_right volume (-y) s
          · rw [Set.indicator_of_notMem hy]
            have hset : (fun x => (x, y)) ⁻¹' {p | p.1 - p.2 ∈ s ∧ p.2 ∈ t} = ∅ := by
              ext x; simp [hy]
            rw [hset, measure_empty]
        simp_rw [hslice]; rw [lintegral_indicator ht, lintegral_const, Measure.restrict_apply_univ, mul_comm]
      have hcomp : (fun p : (Fin 2 → ℝ) × (Fin 2 → ℝ) => φ (p.1 - p.2) * P.void.indicator (fun _ => (1 : ℝ)) p.2) =
          (fun q : (Fin 2 → ℝ) × (Fin 2 → ℝ) => φ q.1 * P.void.indicator (fun _ => (1 : ℝ)) q.2) ∘ eS := rfl
      rw [hcomp]
      exact (heS_mp.integrable_comp_emb eS.measurableEmbedding).mpr (hφ_int.mul_prod hV_int)
    refine ⟨hprod_int.integral_prod_left, ?_⟩
    rw [← integral_prod _ hprod_int, integral_prod_symm _ hprod_int]
    have hinner : ∀ y : Fin 2 → ℝ, ∫ x, φ (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y =
        (∫ u, φ u) * P.void.indicator (fun _ => (1 : ℝ)) y := fun y => by
      rw [integral_mul_const, integral_sub_right_eq_self φ y]
    simp_rw [hinner, integral_const_mul, hV_val]
  have hf1_res := hconv_fubini K hK_int fun _ => abs_nonneg _
  have hf2_ball : ∀ x, ∫ z in openBall2 x (1 / 20), P.void.indicator (fun _ => (1 : ℝ)) z =
      ∫ y, B0.indicator (fun _ => (1 : ℝ)) (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y := fun x => by
    rw [← integral_indicator (openBall2_measurableSet x (1 / 20))]
    refine integral_congr_ae (Eventually.of_forall fun y => ?_)
    have hiff : y ∈ openBall2 x (1 / 20) ↔ x - y ∈ B0 := by
      change normSq2 (y - x) < (1 / 20 : ℝ) ^ 2 ↔ normSq2 (x - y - 0) < (1 / 20 : ℝ) ^ 2
      rw [sub_zero]; unfold normSq2; simp only [Pi.sub_apply]
      rw [show (y 0 - x 0) ^ 2 + (y 1 - x 1) ^ 2 = (x 0 - y 0) ^ 2 + (x 1 - y 1) ^ 2 by ring]
    by_cases hy : y ∈ openBall2 x (1 / 20)
    · rw [Set.indicator_of_mem hy]; dsimp only; rw [Set.indicator_of_mem (hiff.mp hy), one_mul]
    · rw [Set.indicator_of_notMem hy]; dsimp only; rw [Set.indicator_of_notMem (mt hiff.mpr hy), zero_mul]
  let B2 : Set (Fin 2 → ℝ) := openBall2 0 2
  have hB2_meas : MeasurableSet B2 := openBall2_measurableSet 0 2
  have hB2_fin : volume B2 ≠ ⊤ := ne_top_of_le_ne_top ENNReal.ofReal_ne_top (volume_openBall2_le 0 (by norm_num))
  have hf3_ball : ∀ x, ∫ y in openBall2 x 2, P.void.indicator (fun _ => (1 : ℝ)) y =
      ∫ y, B2.indicator (fun _ => (1 : ℝ)) (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y := fun x => by
    rw [← integral_indicator (openBall2_measurableSet x 2)]
    refine integral_congr_ae (Eventually.of_forall fun y => ?_)
    have hiff : y ∈ openBall2 x 2 ↔ x - y ∈ B2 := by
      change normSq2 (y - x) < 2 ^ 2 ↔ normSq2 (x - y - 0) < 2 ^ 2
      rw [sub_zero]; unfold normSq2; simp only [Pi.sub_apply]
      rw [show (y 0 - x 0) ^ 2 + (y 1 - x 1) ^ 2 = (x 0 - y 0) ^ 2 + (x 1 - y 1) ^ 2 by ring]
    by_cases hy : y ∈ openBall2 x 2
    · rw [Set.indicator_of_mem hy]; dsimp only; rw [Set.indicator_of_mem (hiff.mp hy), one_mul]
    · rw [Set.indicator_of_notMem hy]; dsimp only; rw [Set.indicator_of_notMem (mt hiff.mpr hy), zero_mul]
  have hf2_res := hconv_fubini (B0.indicator (fun _ => (1 : ℝ)))
    ((integrable_indicator_iff hB0_meas).mpr (integrableOn_const hB0_fin))
    (fun u => Set.indicator_nonneg (fun _ _ => zero_le_one) u)
  have hf3_res := hconv_fubini (B2.indicator (fun _ => (1 : ℝ)))
    ((integrable_indicator_iff hB2_meas).mpr (integrableOn_const hB2_fin))
    (fun u => Set.indicator_nonneg (fun _ _ => zero_le_one) u)
  have hf1_int : Integrable f1 volume := hf1_res.1.const_mul _
  have hf2_int : Integrable f2 volume := by
    have heq : f2 = fun x => Lw * (Real.pi / 4) * (20 * K1_mol2D / vB0) *
        ∫ y, B0.indicator (fun _ => (1 : ℝ)) (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y :=
      funext fun x => by dsimp only [f2]; rw [hf2_ball x]
    rw [heq]; exact hf2_res.1.const_mul _
  have hf3_int : Integrable f3 volume := by
    have heq : f3 = fun x => Lw * C_loc * (20 * K1_mol2D) *
        ∫ y, B2.indicator (fun _ => (1 : ℝ)) (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y :=
      funext fun x => by dsimp only [f3]; rw [hf3_ball x]
    rw [heq]; exact hf3_res.1.const_mul _
  have hmono := integral_mono hd_int.abs ((hf1_int.add hf2_int).add hf3_int) hpt_bd
  simp only [Pi.add_apply] at hmono
  rw [integral_add (show Integrable (fun x => f1 x + f2 x) volume from hf1_int.add hf2_int) hf3_int,
    integral_add hf1_int hf2_int] at hmono
  have hI1 : ∫ x, f1 x ≤ Lw * (Real.pi / 4) * (20 * K1_mol2D) * wastedArea P := by
    dsimp only [f1]; rw [integral_const_mul, hf1_res.2]
    have hD := wastedArea_nonneg P
    have h1 := mul_le_mul_of_nonneg_right hK_L1 hD
    have h2 := mul_le_mul_of_nonneg_left h1 (mul_nonneg hw.hL_nn (by positivity) : 0 ≤ Lw * (Real.pi / 4))
    linarith only [h2]
  have hI2 : ∫ x, f2 x = Lw * (Real.pi / 4) * (20 * K1_mol2D) * wastedArea P := by
    have heq : f2 = fun x => Lw * (Real.pi / 4) * (20 * K1_mol2D / vB0) *
        ∫ y, B0.indicator (fun _ => (1 : ℝ)) (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y :=
      funext fun x => by dsimp only [f2]; rw [hf2_ball x]
    rw [heq, integral_const_mul, hf2_res.2, integral_indicator hB0_meas, setIntegral_const, smul_eq_mul, mul_one,
      Measure.real]
    change Lw * (Real.pi / 4) * (20 * K1_mol2D / vB0) * (vB0 * wastedArea P) = _
    have hv_ne : vB0 ≠ 0 := hB0_vol_pos.ne'
    field_simp [hv_ne]
  have hI3 : ∫ x, f3 x ≤ Lw * C_loc * (20 * K1_mol2D) * (16 * wastedArea P) := by
    have heq : f3 = fun x => Lw * C_loc * (20 * K1_mol2D) *
        ∫ y, B2.indicator (fun _ => (1 : ℝ)) (x - y) * P.void.indicator (fun _ => (1 : ℝ)) y :=
      funext fun x => by dsimp only [f3]; rw [hf3_ball x]
    rw [heq, integral_const_mul, hf3_res.2, integral_indicator hB2_meas, setIntegral_const, smul_eq_mul, mul_one,
      Measure.real]
    have hB2_le : (volume B2).toReal ≤ 16 := by
      have h1 := ENNReal.toReal_mono ENNReal.ofReal_ne_top (volume_openBall2_le (0 : Fin 2 → ℝ) (by norm_num : (0 : ℝ) < 2))
      rw [ENNReal.toReal_ofReal (by positivity)] at h1
      have hpi : Real.pi < 4 := lt_trans Real.pi_lt_d4 (by norm_num)
      linarith only [h1, hpi]
    have hD := wastedArea_nonneg P
    have hK1_nn : (0 : ℝ) ≤ 20 * K1_mol2D := by unfold K1_mol2D; positivity
    have hmul := mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_right hB2_le hD)
      (mul_nonneg (mul_nonneg hw.hL_nn C_loc_pos.le) hK1_nn)
    exact hmul
  have hpi4 : Real.pi / 4 + Real.pi / 4 ≤ 2 := by
    have hpi : Real.pi < 4 := lt_trans Real.pi_lt_d4 (by norm_num); linarith only [hpi]
  have hD := wastedArea_nonneg P
  have hK1 : 0 ≤ (20 * K1_mol2D : ℝ) := by unfold K1_mol2D; norm_num
  have hsum_le : Lw * (Real.pi / 4) * (20 * K1_mol2D) * wastedArea P +
      Lw * (Real.pi / 4) * (20 * K1_mol2D) * wastedArea P +
      Lw * C_loc * (20 * K1_mol2D) * (16 * wastedArea P) ≤ C_con * Lw * wastedArea P := by
    unfold C_con
    have hfac : 0 ≤ 20 * K1_mol2D * Lw * wastedArea P := mul_nonneg (mul_nonneg hK1 hw.hL_nn) hD
    nlinarith only [hpi4, hfac]
  linarith only [hmono, hI1, hI2, hI3, hsum_le]

/-! ## Section 2: 2D Loomis-Whitney Sobolev Inequality, Tilt-Energy Bound, and Slice-Supremum Bound -/

/-- 1D FTC supremum bound for compactly supported `C^1` functions on `ℝ`. -/
theorem ftc_1d_abs_le_half_L1 {f f' : ℝ → ℝ} {R : ℝ} (hR : 0 < R)
    (hderiv : ∀ t : ℝ, HasDerivAt f (f' t) t) (hcont' : Continuous f')
    (hsupp : ∀ t : ℝ, R ≤ |t| → f t = 0) (t : ℝ) :
    |f t| ≤ (1 / 2 : ℝ) * ∫ s : ℝ, |f' s| := by
  have hint' : Integrable f' volume :=
    hcont'.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_Icc (a := -R) (b := R)) fun s hs => by
        by_contra hnot; apply hs
        have hgt : R < |s| := by
          simp only [Set.mem_Icc, not_and_or, not_le] at hnot
          rcases hnot with h | h
          · rw [abs_of_neg (by linarith only [h, hR])]; linarith only [h]
          · rw [abs_of_pos (by linarith only [h, hR])]; linarith only [h]
        have hev : f =ᶠ[𝓝 s] fun _ => (0 : ℝ) := by
          filter_upwards [(isOpen_lt continuous_const continuous_abs).mem_nhds hgt] with u hu
          exact hsupp u hu.le
        exact (hderiv s).unique ((hasDerivAt_const s (0 : ℝ)).congr_of_eventuallyEq hev))
  by_cases ht : R ≤ |t|
  · rw [hsupp t ht, abs_zero]
    exact mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _)
  · push Not at ht
    have hlo : -R ≤ t := (abs_lt.mp ht).1.le
    have hhi : t ≤ R := (abs_lt.mp ht).2.le
    have h1 : f t = ∫ s in (-R)..t, f' s := by
      have h := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun s _ => hderiv s) (hcont'.intervalIntegrable (-R) t)
      rw [hsupp (-R) (by rw [abs_neg, abs_of_pos hR]), sub_zero] at h; exact h.symm
    have h2 : -f t = ∫ s in t..R, f' s := by
      have h := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun s _ => hderiv s) (hcont'.intervalIntegrable t R)
      rw [hsupp R (by rw [abs_of_pos hR]), zero_sub] at h; exact h.symm
    have hb1 : |f t| ≤ ∫ s in Set.Ioc (-R) t, |f' s| := by
      rw [h1, intervalIntegral.integral_of_le hlo]; exact abs_integral_le_integral_abs
    have hb2 : |f t| ≤ ∫ s in Set.Ioc t R, |f' s| := by
      rw [← abs_neg, h2, intervalIntegral.integral_of_le hhi]; exact abs_integral_le_integral_abs
    have hsum : (∫ s in Set.Ioc (-R) t, |f' s|) + (∫ s in Set.Ioc t R, |f' s|) =
        ∫ s in Set.Ioc (-R) R, |f' s| := by
      rw [← setIntegral_union (Set.Ioc_disjoint_Ioc_of_le le_rfl) measurableSet_Ioc
        hint'.abs.integrableOn hint'.abs.integrableOn, Set.Ioc_union_Ioc_eq_Ioc hlo hhi]
    have hle_all : ∫ s in Set.Ioc (-R) R, |f' s| ≤ ∫ s : ℝ, |f' s| :=
      setIntegral_le_integral hint'.abs (Eventually.of_forall fun _ => abs_nonneg _)
    linarith only [hb1, hb2, hsum, hle_all]

/-- 2D Loomis-Whitney Sobolev inequality: for any compactly supported `C^1` function `u` on `ℝ^2`,
`∫ x, (u x)^2 ≤ (1/4) * (∫ |∂₀ u|) * (∫ |∂₁ u|)`. -/
theorem sobolev_2d_L2_le {u d0 d1 : (Fin 2 → ℝ) → ℝ} {R : ℝ} (hR : 0 < R)
    (hu_c : Continuous u) (hd0_c : Continuous d0) (hd1_c : Continuous d1)
    (hd0 : ∀ x, HasDerivAt (fun s : ℝ => u (x + s • stdBasis2 0)) (d0 x) (0 : ℝ))
    (hd1 : ∀ x, HasDerivAt (fun s : ℝ => u (x + s • stdBasis2 1)) (d1 x) (0 : ℝ))
    (hsupp : ∀ x : Fin 2 → ℝ, x ∉ symBox R → u x = 0) :
    ∫ x : Fin 2 → ℝ, (u x) ^ 2 ≤ (1 / 4 : ℝ) * (∫ x : Fin 2 → ℝ, |d0 x|) * (∫ x : Fin 2 → ℝ, |d1 x|) := by
  have hd_supp : ∀ (a : Fin 2) (da : (Fin 2 → ℝ) → ℝ),
      (∀ x, HasDerivAt (fun s : ℝ => u (x + s • stdBasis2 a)) (da x) (0 : ℝ)) →
      ∀ x, x ∉ symBox (R + 1) → da x = 0 := fun a da hda x hx => by
    have hopen : IsOpen (symBox R)ᶜ :=
      ((isClosed_le (continuous_abs.comp (continuous_apply 0)) continuous_const).inter
        (isClosed_le (continuous_abs.comp (continuous_apply 1)) continuous_const)).isOpen_compl
    have hxnot : x ∉ symBox R := fun hm => hx ⟨by linarith only [hm.1], by linarith only [hm.2]⟩
    have hev : (fun s => u (x + s • stdBasis2 a)) =ᶠ[𝓝 (0 : ℝ)] fun _ => (0 : ℝ) := by
      have hc : Continuous (fun s : ℝ => x + s • stdBasis2 a) := continuous_const.add (continuous_id.smul continuous_const)
      filter_upwards [hc.continuousAt.preimage_mem_nhds (hopen.mem_nhds (by simpa using hxnot))] with s hs
      exact hsupp _ hs
    exact (hda x).unique ((hasDerivAt_const (0 : ℝ) (0 : ℝ)).congr_of_eventuallyEq hev)
  have hK := isCompact_univ_pi fun _ : Fin 2 => isCompact_Icc (a := -(R + 1)) (b := R + 1)
  have hsubK : ∀ (g : (Fin 2 → ℝ) → ℝ), (∀ x, x ∉ symBox (R + 1) → g x = 0) →
      Function.support g ⊆ Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-(R + 1)) (R + 1) := fun g hg x hx => by
    by_contra hnot; apply hx; apply hg; intro hm; apply hnot
    intro i _; exact abs_le.mp (by fin_cases i; exact hm.1; exact hm.2)
  have hu2_int : Integrable (fun x : Fin 2 → ℝ => (u x) ^ 2) volume :=
    (hu_c.pow 2).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact hK
      (hsubK _ fun x hx => by change (u x) ^ 2 = 0; rw [hsupp x fun hm => hx ⟨by linarith only [hm.1], by linarith only [hm.2]⟩, zero_pow (by norm_num)]))
  have hd0_int : Integrable (fun x : Fin 2 → ℝ => |d0 x|) volume :=
    hd0_c.abs.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact hK
      (hsubK _ fun x hx => by rw [hd_supp 0 d0 hd0 x hx, abs_zero]))
  have hd1_int : Integrable (fun x : Fin 2 → ℝ => |d1 x|) volume :=
    hd1_c.abs.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact hK
      (hsubK _ fun x hx => by rw [hd_supp 1 d1 hd1 x hx, abs_zero]))
  let A : ℝ → ℝ := fun y => ∫ s : ℝ, |d0 (vec2 s y)|
  let B : ℝ → ℝ := fun x => ∫ t : ℝ, |d1 (vec2 x t)|
  have hpt : ∀ x : Fin 2 → ℝ, (u x) ^ 2 ≤ (1 / 4 : ℝ) * B (x 0) * A (x 1) := fun x => by
    have h1 : |u x| ≤ (1 / 2 : ℝ) * A (x 1) := by
      have h' := ftc_1d_abs_le_half_L1 (f := fun s => u (vec2 s (x 1))) (f' := fun s => d0 (vec2 s (x 1))) (by linarith : 0 < R + 1)
        (fun s => by
          refine hasDerivAt_shift_zero ?_
          have hfn : (fun h : ℝ => u (vec2 (s + h) (x 1))) = fun h : ℝ => u (vec2 s (x 1) + h • stdBasis2 0) := by
            funext h; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rw [hfn]; exact hd0 (vec2 s (x 1)))
        (hd0_c.comp (continuous_pi fun a => by fin_cases a; exact continuous_id; exact continuous_const))
        (fun s hs => hsupp _ fun hm => by have hm1 : |s| ≤ R := hm.1; linarith only [hs, hm1]) (x 0)
      rwa [vec2_eta] at h'
    have h2 : |u x| ≤ (1 / 2 : ℝ) * B (x 0) := by
      have h' := ftc_1d_abs_le_half_L1 (f := fun t => u (vec2 (x 0) t)) (f' := fun t => d1 (vec2 (x 0) t)) (by linarith : 0 < R + 1)
        (fun t => by
          refine hasDerivAt_shift_zero ?_
          have hfn : (fun h : ℝ => u (vec2 (x 0) (t + h))) = fun h : ℝ => u (vec2 (x 0) t + h • stdBasis2 1) := by
            funext h; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rw [hfn]; exact hd1 (vec2 (x 0) t))
        (hd1_c.comp (continuous_pi fun a => by fin_cases a; exact continuous_const; exact continuous_id))
        (fun t ht => hsupp _ fun hm => by have hm2 : |t| ≤ R := hm.2; linarith only [ht, hm2]) (x 1)
      rwa [vec2_eta] at h'
    rw [← sq_abs, sq]
    calc |u x| * |u x| ≤ ((1 / 2 : ℝ) * B (x 0)) * ((1 / 2 : ℝ) * A (x 1)) :=
          mul_le_mul h2 h1 (abs_nonneg _) (mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _))
      _ = (1 / 4 : ℝ) * B (x 0) * A (x 1) := by ring
  have hd0_prod : Integrable (fun p : ℝ × ℝ => |d0 (vec2 p.1 p.2)|) (volume.prod volume) := by
    have hcomp : (fun x : Fin 2 → ℝ => |d0 x|) = (fun p : ℝ × ℝ => |d0 (vec2 p.1 p.2)|) ∘ fin2EquivProd := by
      funext x; simp only [Function.comp_apply, vec2_fin2EquivProd]
    rw [hcomp] at hd0_int
    exact (fin2EquivProd_measurePreserving.integrable_comp_emb fin2EquivProd.measurableEmbedding).mp hd0_int
  have hd1_prod : Integrable (fun p : ℝ × ℝ => |d1 (vec2 p.1 p.2)|) (volume.prod volume) := by
    have hcomp : (fun x : Fin 2 → ℝ => |d1 x|) = (fun p : ℝ × ℝ => |d1 (vec2 p.1 p.2)|) ∘ fin2EquivProd := by
      funext x; simp only [Function.comp_apply, vec2_fin2EquivProd]
    rw [hcomp] at hd1_int
    exact (fin2EquivProd_measurePreserving.integrable_comp_emb fin2EquivProd.measurableEmbedding).mp hd1_int
  have hBA_prod : Integrable (fun p : ℝ × ℝ => (1 / 4 : ℝ) * B p.1 * A p.2) (volume.prod volume) := by
    simpa [mul_assoc] using (hd1_prod.integral_prod_left.const_mul (1 / 4 : ℝ)).mul_prod hd0_prod.integral_prod_right
  have hBA_int : Integrable (fun x : Fin 2 → ℝ => (1 / 4 : ℝ) * B (x 0) * A (x 1)) volume :=
    (fin2EquivProd_measurePreserving.integrable_comp_emb fin2EquivProd.measurableEmbedding).mpr hBA_prod
  have hmono := integral_mono hu2_int hBA_int hpt
  have hBA_eval : ∫ x : Fin 2 → ℝ, (1 / 4 : ℝ) * B (x 0) * A (x 1) =
      (1 / 4 : ℝ) * (∫ x : Fin 2 → ℝ, |d0 x|) * (∫ x : Fin 2 → ℝ, |d1 x|) := by
    have hcomp : ∫ x : Fin 2 → ℝ, (1 / 4 : ℝ) * B (x 0) * A (x 1) =
        ∫ p : ℝ × ℝ, ((1 / 4 : ℝ) * B p.1) * A p.2 :=
      fin2EquivProd_measurePreserving.integral_comp' (g := fun p : ℝ × ℝ => ((1 / 4 : ℝ) * B p.1) * A p.2)
    rw [hcomp, Measure.volume_eq_prod, integral_prod_mul (f := fun u => (1 / 4 : ℝ) * B u) (g := A), integral_const_mul]
    have hA_val : ∫ y : ℝ, A y = ∫ x : Fin 2 → ℝ, |d0 x| := by
      dsimp only [A]; rw [← integral_prod_symm _ hd0_prod, ← Measure.volume_eq_prod,
        ← fin2EquivProd_measurePreserving.integral_comp']
      congr 1; funext x; simp only [vec2_fin2EquivProd]
    have hB_val : ∫ x : ℝ, B x = ∫ x : Fin 2 → ℝ, |d1 x| := by
      dsimp only [B]; rw [← integral_prod _ hd1_prod, ← Measure.volume_eq_prod,
        ← fin2EquivProd_measurePreserving.integral_comp']
      congr 1; funext x; simp only [vec2_fin2EquivProd]
    rw [hA_val, hB_val]; ring
  linarith only [hmono, hBA_eval]

/-- Explicit universal tilt-energy constant `C_sob := (25 / 64) * C_con ^ 2`. -/
def C_sob : ℝ := (25 / 64 : ℝ) * C_con ^ 2

theorem C_sob_pos : 0 < C_sob := by unfold C_sob; have := C_con_pos; positivity

/-- Truncated sine-tilt weight `s_α(θ) = min (sinTilt θ) α`, `1`-Lipschitz in `angleDistC4`. -/
def truncSinWeight (α : ℝ) (θ : ℝ) : ℝ := min (sinTilt θ) α

theorem truncSinWeight_isC4 {α : ℝ} (hα : 0 ≤ α) : IsC4TiltWeight (truncSinWeight α) 1 where
  hL_nn := zero_le_one
  hZero := by unfold truncSinWeight sinTilt; simp [hα]
  hLip θ1 θ2 := by
    unfold truncSinWeight; rw [one_mul]
    have hmin : |min (sinTilt θ1) α - min (sinTilt θ2) α| ≤ |sinTilt θ1 - sinTilt θ2| := by
      rcases le_total (sinTilt θ1) α with h1 | h1 <;> rcases le_total (sinTilt θ2) α with h2 | h2
      · rw [min_eq_left h1, min_eq_left h2]
      · rw [min_eq_left h1, min_eq_right h2, abs_le]
        exact ⟨by linarith [neg_le_abs (sinTilt θ1 - sinTilt θ2)], by linarith [le_abs_self (sinTilt θ1 - sinTilt θ2), abs_nonneg (sinTilt θ1 - sinTilt θ2)]⟩
      · rw [min_eq_right h1, min_eq_left h2, abs_le]
        exact ⟨by linarith [neg_le_abs (sinTilt θ1 - sinTilt θ2), abs_nonneg (sinTilt θ1 - sinTilt θ2)], by linarith [le_abs_self (sinTilt θ1 - sinTilt θ2)]⟩
      · rw [min_eq_right h1, min_eq_right h2, sub_self, abs_zero]; exact abs_nonneg _
    exact hmin.trans (abs_sinTilt_sub_le θ1 θ2)

/-- `smoothTileField P w` equals `w q.angle` identically on `q.innerBox`. -/
theorem smoothTileField_eq_on_innerBox {L : ℝ} (P : Packing L) (w : ℝ → ℝ)
    {q : UnitSquare} (hq : q ∈ P.squares) {x : Fin 2 → ℝ} (hx : x ∈ q.innerBox) :
    smoothTileField P w x = w q.angle := by
  rw [smoothTileField_eq_sum]
  have hball := (q.innerBox_props).2.2.2 x hx
  have hother : ∀ q' ∈ P.squares, q' ≠ q → ∫ y in q'.openRegion, mol2D (1 / 20) (x - y) = 0 := fun q' hq' hne =>
    setIntegral_eq_zero_of_forall_eq_zero fun y hy => by
      by_contra hnz
      have hlt : normSq2 (x - y) < (1 / 20 : ℝ) ^ 2 := by
        by_contra hge; push Not at hge; exact hnz (mol2D_zero_of_normSq_ge (by norm_num) hge)
      exact Set.disjoint_left.mp (P.pairwiseDisjoint hq' hq hne) hy (hball y hlt)
  have hself : ∫ y in q.openRegion, mol2D (1 / 20) (x - y) = 1 := by
    have h1 : ∫ y in q.openRegion, mol2D (1 / 20) (x - y) = ∫ y : Fin 2 → ℝ, mol2D (1 / 20) (x - y) := by
      rw [← integral_indicator q.openRegion_measurableSet]
      refine integral_congr_ae (Eventually.of_forall fun y => ?_)
      by_cases hy : y ∈ q.openRegion
      · rw [Set.indicator_of_mem hy]
      · rw [Set.indicator_of_notMem hy]
        by_contra hnz
        have hlt : normSq2 (x - y) < (1 / 20 : ℝ) ^ 2 := by
          by_contra hge; push Not at hge; exact hnz (mol2D_zero_of_normSq_ge (by norm_num) hge).symm
        exact hy (hball y hlt)
    rw [h1, integral_sub_left_eq_self (mol2D (1 / 20)) volume x, integral_mol2D (by norm_num)]
  rw [Finset.sum_eq_single q (fun q' hq' hne => by rw [hother q' hq' hne, mul_zero]) (fun h => absurd hq h),
    hself, mul_one]

/-- **2D Tilt-Energy Bound (`tilt_energy_bound`)**: for every `L > 0` and every packing `P : Packing L`,
`∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 ≤ C_sob * (wastedArea P) ^ 2`. -/
theorem tilt_energy_bound {L : ℝ} (hL : 0 < L) (P : Packing L) :
    ∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 ≤ C_sob * (wastedArea P) ^ 2 := by
  let w := truncSinWeight 1
  have hw := truncSinWeight_isC4 zero_le_one
  have hreg := smoothTileField_regularity P w
  have hg0 := tilt_gradient_bound hL P w hw 0
  have hg1 := tilt_gradient_bound hL P w hw 1
  have hsob := sobolev_2d_L2_le (by linarith : 0 < L + 1) hreg.1 (hreg.2.1 0) (hreg.2.1 1)
    hg0.1 hg1.1 hreg.2.2.2.1
  have hw_eq : ∀ q : UnitSquare, w q.angle = sinTilt q.angle := fun q => by
    unfold w truncSinWeight
    have hb := (sinTilt_bounds q.angle).2.1
    exact min_eq_left (hb.trans (div_le_one_of_le₀
      (by rw [← Real.sqrt_one]; exact Real.sqrt_le_sqrt (by norm_num)) (Real.sqrt_nonneg _)))
  have hu2_int : Integrable (fun x : Fin 2 → ℝ => (smoothTileField P w x) ^ 2) volume :=
    (hreg.1.pow 2).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
      (isCompact_univ_pi fun _ : Fin 2 => isCompact_Icc (a := -(L + 1)) (b := L + 1)) fun x hx => by
        by_contra hnot; apply hx
        change (smoothTileField P w x) ^ 2 = 0
        rw [hreg.2.2.2.1 x (fun hm => hnot fun i _ => abs_le.mp (by fin_cases i; exact hm.1; exact hm.2)), zero_pow (by norm_num)])
  have hsum_le : (16 / 25 : ℝ) * ∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 ≤
      ∫ x : Fin 2 → ℝ, (smoothTileField P w x) ^ 2 := by
    have hdisj : (P.squares : Set UnitSquare).PairwiseDisjoint UnitSquare.innerBox := fun q1 hq1 q2 hq2 hne =>
      (P.pairwiseDisjoint hq1 hq2 hne).mono (q1.innerBox_props).2.1 (q2.innerBox_props).2.1
    have hlhs : (16 / 25 : ℝ) * ∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 =
        ∫ x in ⋃ q ∈ P.squares, q.innerBox, (smoothTileField P w x) ^ 2 := by
      rw [Finset.mul_sum, integral_biUnion_finset P.squares (fun q _ => (q.innerBox_props).1) hdisj
        (fun q _ => hu2_int.integrableOn)]
      refine Finset.sum_congr rfl fun q hq => ?_
      rw [setIntegral_congr_fun (q.innerBox_props).1 fun x hx => by
        rw [smoothTileField_eq_on_innerBox P w hq hx, hw_eq q],
        setIntegral_const, Measure.real, (q.innerBox_props).2.2.1, ENNReal.toReal_ofReal (by norm_num), smul_eq_mul]
    rw [hlhs]
    exact setIntegral_le_integral hu2_int (Eventually.of_forall fun _ => sq_nonneg _)
  have hD := wastedArea_nonneg P
  have h0 : ∫ x, |smoothTileField_d1 P w 0 x| ≤ C_con * wastedArea P := by simpa [one_mul] using hg0.2.2
  have h1 : ∫ x, |smoothTileField_d1 P w 1 x| ≤ C_con * wastedArea P := by simpa [one_mul] using hg1.2.2
  have hprod : (∫ x, |smoothTileField_d1 P w 0 x|) * (∫ x, |smoothTileField_d1 P w 1 x|) ≤ (C_con * wastedArea P) ^ 2 := by
    have hnn0 : 0 ≤ ∫ x, |smoothTileField_d1 P w 0 x| := integral_nonneg fun _ => abs_nonneg _
    have hnn1 : 0 ≤ ∫ x, |smoothTileField_d1 P w 1 x| := integral_nonneg fun _ => abs_nonneg _
    nlinarith only [mul_le_mul h0 h1 hnn1 (mul_nonneg C_con_pos.le hD)]
  unfold C_sob
  linarith only [hsum_le, hsob, hprod]

/-- **Slice-supremum bound (`slice_sup_bound`)**: for any `L > 0`, `α ≥ 0`, and `P : Packing L`,
the 1D marginal majorants `M₀(x₁) = 2 * ∫ s, |∂₀(smoothTileField P (truncSinWeight α))(s, x₁)|` and
`M₁(x₀) = 2 * ∫ t, |∂₁(smoothTileField P (truncSinWeight α))(x₀, t)|` dominate `tileField P (truncSinWeight α)`
pointwise and have `L^1(ℝ)` norm at most `2 * C_con * wastedArea P`. -/
theorem slice_sup_bound {L α : ℝ} (hL : 0 < L) (hα : 0 ≤ α) (P : Packing L) :
    ∃ (M0 M1 : ℝ → ℝ),
      Integrable M0 volume ∧ Integrable M1 volume ∧
      (∀ x : Fin 2 → ℝ, 0 ≤ M0 (x 1) ∧ 0 ≤ M1 (x 0) ∧
        tileField P (truncSinWeight α) x ≤ M0 (x 1) ∧
        tileField P (truncSinWeight α) x ≤ M1 (x 0)) ∧
      ∫ y : ℝ, M0 y ≤ 2 * C_con * wastedArea P ∧
      ∫ x : ℝ, M1 x ≤ 2 * C_con * wastedArea P := by
  let w := truncSinWeight α
  have hw := truncSinWeight_isC4 hα
  have hreg := smoothTileField_regularity P w
  have hg0 := tilt_gradient_bound hL P w hw 0
  have hg1 := tilt_gradient_bound hL P w hw 1
  let M0 : ℝ → ℝ := fun y => 2 * ∫ s : ℝ, |smoothTileField_d1 P w 0 (vec2 s y)|
  let M1 : ℝ → ℝ := fun x => 2 * ∫ t : ℝ, |smoothTileField_d1 P w 1 (vec2 x t)|
  have hd0_prod : Integrable (fun p : ℝ × ℝ => |smoothTileField_d1 P w 0 (vec2 p.1 p.2)|) (volume.prod volume) := by
    have hcomp : (fun x : Fin 2 → ℝ => |smoothTileField_d1 P w 0 x|) =
        (fun p : ℝ × ℝ => |smoothTileField_d1 P w 0 (vec2 p.1 p.2)|) ∘ fin2EquivProd := by
      funext x; simp only [Function.comp_apply, vec2_fin2EquivProd]
    exact (fin2EquivProd_measurePreserving.integrable_comp_emb fin2EquivProd.measurableEmbedding).mp (hcomp ▸ hg0.2.1.abs)
  have hd1_prod : Integrable (fun p : ℝ × ℝ => |smoothTileField_d1 P w 1 (vec2 p.1 p.2)|) (volume.prod volume) := by
    have hcomp : (fun x : Fin 2 → ℝ => |smoothTileField_d1 P w 1 x|) =
        (fun p : ℝ × ℝ => |smoothTileField_d1 P w 1 (vec2 p.1 p.2)|) ∘ fin2EquivProd := by
      funext x; simp only [Function.comp_apply, vec2_fin2EquivProd]
    exact (fin2EquivProd_measurePreserving.integrable_comp_emb fin2EquivProd.measurableEmbedding).mp (hcomp ▸ hg1.2.1.abs)
  have hqd_le : ∀ x : Fin 2 → ℝ, tileField P w x ≤ 4 * smoothTileField P w x := fun x => by
    rw [smoothTileField_eq_sum]
    by_cases hex : ∃ q ∈ P.squares, x ∈ q.openRegion
    · rcases hex with ⟨q, hq, hxq⟩
      have htf : tileField P w x = w q.angle := by
        unfold tileField
        rw [Finset.sum_eq_single q (fun q' hq' hne => Set.indicator_of_notMem
          (fun h => Set.disjoint_left.mp (P.pairwiseDisjoint hq' hq hne) h hxq) _) (fun h => absurd hq h),
          Set.indicator_of_mem hxq]
      rw [htf]
      have hw_nn : ∀ q' : UnitSquare, 0 ≤ w q'.angle := fun q' => le_min (sinTilt_bounds q'.angle).1 hα
      have hsingle : w q.angle * ∫ y in q.openRegion, mol2D (1 / 20) (x - y) ≤
          ∑ q' ∈ P.squares, w q'.angle * ∫ y in q'.openRegion, mol2D (1 / 20) (x - y) :=
        Finset.single_le_sum (f := fun q' : UnitSquare => w q'.angle * ∫ y in q'.openRegion, mol2D (1 / 20) (x - y))
          (fun q' _ => mul_nonneg (hw_nn q')
            (setIntegral_nonneg q'.openRegion_measurableSet fun _ _ => mol2D_nonneg (by norm_num) _)) hq
      have hqd := quarter_disk_lemma q (by norm_num : (0 : ℝ) < 1 / 20) (by norm_num) (q.openRegion_subset_closedRegion hxq)
      nlinarith only [hsingle, hqd, hw_nn q]
    · push Not at hex
      have htf : tileField P w x = 0 := Finset.sum_eq_zero fun q hq => Set.indicator_of_notMem (hex q hq) _
      rw [htf]
      exact mul_nonneg (by norm_num) (Finset.sum_nonneg fun q _ => mul_nonneg (le_min (sinTilt_bounds q.angle).1 hα)
        (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => mol2D_nonneg (by norm_num) _))
  refine ⟨M0, M1, hd0_prod.integral_prod_right.const_mul 2, hd1_prod.integral_prod_left.const_mul 2, ?_, ?_, ?_⟩
  · intro x
    have h0_nn : 0 ≤ M0 (x 1) := mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _)
    have h1_nn : 0 ≤ M1 (x 0) := mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _)
    have hftc0 : |smoothTileField P w x| ≤ (1 / 2 : ℝ) * ∫ s, |smoothTileField_d1 P w 0 (vec2 s (x 1))| := by
      have h := ftc_1d_abs_le_half_L1 (f := fun s => smoothTileField P w (vec2 s (x 1)))
        (f' := fun s => smoothTileField_d1 P w 0 (vec2 s (x 1))) (by linarith : 0 < L + 2)
        (fun s => by
          refine hasDerivAt_shift_zero ?_
          have hfn : (fun h : ℝ => smoothTileField P w (vec2 (s + h) (x 1))) =
              fun h : ℝ => smoothTileField P w (vec2 s (x 1) + h • stdBasis2 0) := by
            funext h; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rw [hfn]; exact hg0.1 (vec2 s (x 1)))
        ((hreg.2.1 0).comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const))
        (fun s hs => hreg.2.2.2.1 _ fun hm => by have hm1 : |s| ≤ L + 1 := hm.1; linarith only [hs, hm1]) (x 0)
      rwa [vec2_eta] at h
    have hftc1 : |smoothTileField P w x| ≤ (1 / 2 : ℝ) * ∫ t, |smoothTileField_d1 P w 1 (vec2 (x 0) t)| := by
      have h := ftc_1d_abs_le_half_L1 (f := fun t => smoothTileField P w (vec2 (x 0) t))
        (f' := fun t => smoothTileField_d1 P w 1 (vec2 (x 0) t)) (by linarith : 0 < L + 2)
        (fun t => by
          refine hasDerivAt_shift_zero ?_
          have hfn : (fun h : ℝ => smoothTileField P w (vec2 (x 0) (t + h))) =
              fun h : ℝ => smoothTileField P w (vec2 (x 0) t + h • stdBasis2 1) := by
            funext h; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rw [hfn]; exact hg1.1 (vec2 (x 0) t))
        ((hreg.2.1 1).comp (continuous_pi fun i => by fin_cases i; exact continuous_const; exact continuous_id))
        (fun t ht => hreg.2.2.2.1 _ fun hm => by have hm2 : |t| ≤ L + 1 := hm.2; linarith only [ht, hm2]) (x 1)
      rwa [vec2_eta] at h
    exact ⟨h0_nn, h1_nn, by dsimp only [M0]; linarith only [hqd_le x, le_abs_self (smoothTileField P w x), hftc0],
      by dsimp only [M1]; linarith only [hqd_le x, le_abs_self (smoothTileField P w x), hftc1]⟩
  · dsimp only [M0]; rw [integral_const_mul, ← integral_prod_symm _ hd0_prod, ← Measure.volume_eq_prod,
      ← fin2EquivProd_measurePreserving.integral_comp' (g := fun p : ℝ × ℝ => |smoothTileField_d1 P w 0 (vec2 p.1 p.2)|)]
    have heq : (∫ x : Fin 2 → ℝ, |smoothTileField_d1 P w 0 (vec2 (fin2EquivProd x).1 (fin2EquivProd x).2)|) =
        ∫ x : Fin 2 → ℝ, |smoothTileField_d1 P w 0 x| :=
      integral_congr_ae (Eventually.of_forall fun x => by dsimp only; rw [vec2_fin2EquivProd])
    rw [heq]
    have h0 : ∫ x, |smoothTileField_d1 P w 0 x| ≤ C_con * wastedArea P := by simpa [one_mul] using hg0.2.2
    linarith only [h0]
  · dsimp only [M1]; rw [integral_const_mul, ← integral_prod _ hd1_prod, ← Measure.volume_eq_prod,
      ← fin2EquivProd_measurePreserving.integral_comp' (g := fun p : ℝ × ℝ => |smoothTileField_d1 P w 1 (vec2 p.1 p.2)|)]
    have heq : (∫ x : Fin 2 → ℝ, |smoothTileField_d1 P w 1 (vec2 (fin2EquivProd x).1 (fin2EquivProd x).2)|) =
        ∫ x : Fin 2 → ℝ, |smoothTileField_d1 P w 1 x| :=
      integral_congr_ae (Eventually.of_forall fun x => by dsimp only; rw [vec2_fin2EquivProd])
    rw [heq]
    have h1 : ∫ x, |smoothTileField_d1 P w 1 x| ≤ C_con * wastedArea P := by simpa [one_mul] using hg1.2.2
    linarith only [h1]

/-! ## Section 3: Projection Surplus Inequality and Uniform Waste Floor -/

/-- 1-periodic piecewise-linear sawtooth potential `H(δ, t) ∈ [0, 1 - δ]`. -/
def sawtoothH (δ t : ℝ) : ℝ :=
  let f := Int.fract t
  if f ≤ 1 - δ then f else ((1 - δ) / δ) * (1 - f)

/-- Piecewise-constant derivative `h(δ, t) ∈ {1, -(1-δ)/δ}` of `sawtoothH δ`. -/
def sawtoothh (δ t : ℝ) : ℝ :=
  if Int.fract t < 1 - δ then 1 else -((1 - δ) / δ)

private theorem sawtoothH_props {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    (∀ t, 0 ≤ sawtoothH δ t ∧ sawtoothH δ t ≤ 1 - δ) ∧
    (∀ t, sawtoothH δ (t + 1) = sawtoothH δ t) ∧
    sawtoothH δ 0 = 0 ∧
    (∀ k : ℕ, sawtoothH δ ((k : ℝ) - δ) = 1 - δ) ∧
    (∀ t, -((1 - δ) / δ) ≤ sawtoothh δ t ∧ sawtoothh δ t ≤ 1) ∧
    Measurable (sawtoothh δ) ∧
    Continuous (sawtoothH δ) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro t; unfold sawtoothH; dsimp only
    have hf0 := Int.fract_nonneg t; have hf1 := Int.fract_lt_one t
    split_ifs with h
    · exact ⟨hf0, h⟩
    · refine ⟨mul_nonneg (div_nonneg (by linarith only [hδ1]) hδ0.le) (by linarith only [hf1]), ?_⟩
      have : 1 - Int.fract t ≤ δ := by linarith only [not_le.mp h]
      calc ((1 - δ) / δ) * (1 - Int.fract t) ≤ ((1 - δ) / δ) * δ :=
            mul_le_mul_of_nonneg_left this (div_nonneg (by linarith only [hδ1]) hδ0.le)
        _ = 1 - δ := div_mul_cancel₀ _ hδ0.ne'
  · intro t; unfold sawtoothH; rw [Int.fract_add_one]
  · unfold sawtoothH; simp [show (0 : ℝ) ≤ 1 - δ by linarith only [hδ1]]
  · intro k; unfold sawtoothH
    have hf : Int.fract ((k : ℝ) - δ) = 1 - δ := by
      have h1 : (k : ℝ) - δ = (1 - δ) + (((k : ℤ) - 1 : ℤ) : ℝ) := by push_cast; ring
      rw [h1, Int.fract_add_intCast, Int.fract_eq_self.mpr ⟨by linarith only [hδ1], by linarith only [hδ0]⟩]
    simp [hf]
  · intro t; unfold sawtoothh; split_ifs
    · exact ⟨by have : 0 ≤ (1 - δ) / δ := div_nonneg (by linarith only [hδ1]) hδ0.le; linarith only [this], le_rfl⟩
    · exact ⟨le_rfl, by have : 0 ≤ (1 - δ) / δ := div_nonneg (by linarith only [hδ1]) hδ0.le; linarith only [this]⟩
  · unfold sawtoothh
    exact measurable_const.ite (measurableSet_lt measurable_fract measurable_const) measurable_const
  · -- Continuity of `sawtoothH δ` via checking each interval `(n - δ, n + 1 + (1 - δ))`
    rw [continuous_iff_continuousAt]; intro t₀
    let n : ℤ := Int.floor t₀
    have hlocal : ∀ t : ℝ, (n : ℝ) - δ < t → t < (n : ℝ) + 1 + (1 - δ) →
        sawtoothH δ t =
          if t ≤ (n : ℝ) then ((1 - δ) / δ) * ((n : ℝ) - t)
          else if t ≤ (n : ℝ) + 1 then min (t - (n : ℝ)) (((1 - δ) / δ) * ((n : ℝ) + 1 - t))
          else t - ((n : ℝ) + 1) := by
      intro t ht1 ht2
      have hmin_eq : ∀ f : ℝ, (if f ≤ 1 - δ then f else ((1 - δ) / δ) * (1 - f)) =
          min f (((1 - δ) / δ) * (1 - f)) := fun f => by
        by_cases hf : f ≤ 1 - δ
        · simp only [hf, ↓reduceIte]; symm; rw [min_eq_left_iff, div_mul_eq_mul_div, le_div_iff₀ hδ0]
          nlinarith only [hf, hδ0]
        · push Not at hf; have hnot : ¬ (f ≤ 1 - δ) := not_le.mpr hf
          simp only [hnot, ↓reduceIte]; symm; rw [min_eq_right_iff, div_mul_eq_mul_div, div_le_iff₀ hδ0]
          nlinarith only [hf, hδ0]
      unfold sawtoothH; dsimp only
      by_cases h1 : t < (n : ℝ)
      · have hfl : Int.floor t = n - 1 := Int.floor_eq_iff.mpr ⟨by push_cast; linarith only [ht1, hδ1], by push_cast; linarith only [h1]⟩
        have hfr : Int.fract t = t - ((n : ℝ) - 1) := by unfold Int.fract; rw [hfl]; push_cast; ring
        have hgt : ¬ (Int.fract t ≤ 1 - δ) := by rw [hfr]; linarith only [ht1]
        have h1le : t ≤ (n : ℝ) := h1.le
        simp only [hgt, h1le, ↓reduceIte]; rw [hfr]; ring
      · push Not at h1
        by_cases h1eq : t = (n : ℝ)
        · subst h1eq
          have hfr : Int.fract (n : ℝ) = 0 := Int.fract_intCast n
          have h0le : (0 : ℝ) ≤ 1 - δ := by linarith only [hδ1]
          simp only [hfr, h0le, le_rfl, ↓reduceIte]; ring
        · have h1gt : (n : ℝ) < t := lt_of_le_of_ne h1 (Ne.symm h1eq)
          have h1nle : ¬ (t ≤ (n : ℝ)) := not_le.mpr h1gt
          by_cases h2 : t < (n : ℝ) + 1
          · have hfl : Int.floor t = n := Int.floor_eq_iff.mpr ⟨h1, h2⟩
            have hfr : Int.fract t = t - (n : ℝ) := by unfold Int.fract; rw [hfl]
            have h2le : t ≤ (n : ℝ) + 1 := h2.le
            rw [hmin_eq]; simp only [h1nle, h2le, ↓reduceIte, hfr]
            congr 2; ring
          · push Not at h2
            have hfl : Int.floor t = n + 1 := Int.floor_eq_iff.mpr ⟨by push_cast; linarith only [h2], by push_cast; linarith only [ht2, hδ0]⟩
            have hfr : Int.fract t = t - ((n : ℝ) + 1) := by unfold Int.fract; rw [hfl]; push_cast; ring
            have hle : Int.fract t ≤ 1 - δ := by rw [hfr]; linarith only [ht2]
            simp only [hle, h1nle, ↓reduceIte]
            by_cases h2eq : t = (n : ℝ) + 1
            · subst h2eq; simp only [le_rfl, ↓reduceIte, hfr]; simp
            · have h2nle : ¬ (t ≤ (n : ℝ) + 1) := not_le.mpr (lt_of_le_of_ne h2 (Ne.symm h2eq))
              simp only [h2nle, ↓reduceIte, hfr]
    have hpiece_cont : Continuous (fun t : ℝ =>
        if t ≤ (n : ℝ) then ((1 - δ) / δ) * ((n : ℝ) - t)
        else if t ≤ (n : ℝ) + 1 then min (t - (n : ℝ)) (((1 - δ) / δ) * ((n : ℝ) + 1 - t))
        else t - ((n : ℝ) + 1)) := by
      have hc_mid : Continuous (fun t : ℝ => min (t - (n : ℝ)) (((1 - δ) / δ) * ((n : ℝ) + 1 - t))) :=
        (continuous_id.sub continuous_const).min (continuous_const.mul (continuous_const.sub continuous_id))
      have hc2 : Continuous (fun t : ℝ =>
          if t ≤ (n : ℝ) + 1 then min (t - (n : ℝ)) (((1 - δ) / δ) * ((n : ℝ) + 1 - t))
          else t - ((n : ℝ) + 1)) :=
        Continuous.if_le hc_mid (continuous_id.sub continuous_const) continuous_id continuous_const
          (fun t ht => by rw [ht]; simp)
      exact Continuous.if_le (continuous_const.mul (continuous_const.sub continuous_id)) hc2
        continuous_id continuous_const (fun t ht => by
          rw [ht]; simp only [sub_self, mul_zero, le_add_iff_nonneg_right, zero_le_one, ↓reduceIte]
          symm; exact min_eq_left (mul_nonneg (div_nonneg (by linarith only [hδ1]) hδ0.le) (by norm_num)))
    have hnhds : Set.Ioo ((n : ℝ) - δ) ((n : ℝ) + 1 + (1 - δ)) ∈ 𝓝 t₀ :=
      isOpen_Ioo.mem_nhds ⟨by linarith [Int.floor_le t₀, hδ0], by linarith [Int.lt_floor_add_one t₀, hδ1]⟩
    exact hpiece_cont.continuousAt.congr (Filter.eventuallyEq_of_mem hnhds fun t ht => (hlocal t ht.1 ht.2).symm)

/-- 1D piecewise integration by parts against the sawtooth derivative `sawtoothh δ`. -/
private theorem sawtooth_ibp_1d {δ a b : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) (hab : a ≤ b)
    {g g' : ℝ → ℝ} (hderiv : ∀ t, HasDerivAt g (g' t) t) (hg' : Continuous g') :
    ∫ t in a..b, g t * sawtoothh δ t =
      g b * sawtoothH δ b - g a * sawtoothH δ a - ∫ t in a..b, g' t * sawtoothH δ t := by
  have hsp := sawtoothH_props hδ0 hδ1
  have hg_c : Continuous g := continuous_iff_continuousAt.mpr fun t => (hderiv t).continuousAt
  have h_int_h : ∀ u v : ℝ, IntervalIntegrable (fun t => g t * sawtoothh δ t) volume u v := fun u v => by
    have hbd : ∀ t ∈ Set.uIcc u v, ‖g t * sawtoothh δ t‖ ≤
        (sSup (Set.image (fun s => |g s|) (Set.uIcc u v))) * ((1 - δ) / δ + 1) := fun t ht => by
      rw [Real.norm_eq_abs, abs_mul]
      have h1 : |g t| ≤ sSup (Set.image (fun s => |g s|) (Set.uIcc u v)) :=
        le_csSup (isCompact_uIcc.image hg_c.abs).bddAbove ⟨t, ht, rfl⟩
      have h2 : |sawtoothh δ t| ≤ (1 - δ) / δ + 1 := by
        rcases hsp.2.2.2.2.1 t with ⟨hl, hu⟩; rw [abs_le]
        have hp : 0 ≤ (1 - δ) / δ := div_nonneg (by linarith only [hδ1]) hδ0.le
        exact ⟨by linarith only [hl], by linarith only [hu, hp]⟩
      exact mul_le_mul h1 h2 (abs_nonneg _) ((abs_nonneg (g t)).trans h1)
    exact intervalIntegrable_iff.mpr (IntegrableOn.of_bound
      (by rw [Real.volume_uIoc]; exact ENNReal.ofReal_lt_top)
      (hg_c.measurable.mul hsp.2.2.2.2.2.1).aestronglyMeasurable
      ((sSup (Set.image (fun s => |g s|) (Set.uIcc u v))) * ((1 - δ) / δ + 1))
      ((ae_restrict_iff' measurableSet_uIoc).mpr (Eventually.of_forall fun t ht => hbd t (Set.uIoc_subset_uIcc ht))))
  -- Case of a single unit interval `[n, n+1]`
  have hunit : ∀ (n : ℤ) (u v : ℝ), (n : ℝ) ≤ u → u ≤ v → v ≤ (n : ℝ) + 1 →
      ∫ t in u..v, g t * sawtoothh δ t =
        g v * sawtoothH δ v - g u * sawtoothH δ u - ∫ t in u..v, g' t * sawtoothH δ t := by
    intro n u v hnu huv hvn
    have hleft : ∀ p q : ℝ, (n : ℝ) ≤ p → p ≤ q → q ≤ (n : ℝ) + (1 - δ) →
        ∫ t in p..q, g t * sawtoothh δ t =
          g q * sawtoothH δ q - g p * sawtoothH δ p - ∫ t in p..q, g' t * sawtoothH δ t := by
      intro p q hnp hpq hq
      have hH_eq : ∀ t ∈ Set.Icc p q, sawtoothH δ t = t - (n : ℝ) := fun t ht => by
        have hfl : Int.floor t = n := Int.floor_eq_iff.mpr ⟨by linarith only [hnp, ht.1], by linarith only [hq, ht.2, hδ0]⟩
        unfold sawtoothH Int.fract; dsimp only; rw [hfl]
        have hle : t - (n : ℝ) ≤ 1 - δ := by linarith only [hq, ht.2]
        simp only [hle, ↓reduceIte]
      have hh_ae : ∀ t ∈ Set.Ioo p q, sawtoothh δ t = 1 := fun t ht => by
        have hfl : Int.floor t = n := Int.floor_eq_iff.mpr ⟨by linarith only [hnp, ht.1], by linarith only [hq, ht.2, hδ0]⟩
        unfold sawtoothh Int.fract; rw [hfl]
        have hlt : t - (n : ℝ) < 1 - δ := by linarith only [hq, ht.2]
        simp only [hlt, ↓reduceIte]
      have hI1 : ∫ t in p..q, g t * sawtoothh δ t = ∫ t in p..q, g t := by
        have hioo : volume.restrict (Set.Ioc p q) = volume.restrict (Set.Ioo p q) :=
          Measure.restrict_congr_set (Ioo_ae_eq_Ioc (μ := (volume : Measure ℝ))).symm
        rw [intervalIntegral.integral_of_le hpq, intervalIntegral.integral_of_le hpq, hioo]
        exact setIntegral_congr_fun measurableSet_Ioo fun t ht => by rw [hh_ae t ht, mul_one]
      have hI2 : ∫ t in p..q, g' t * sawtoothH δ t = ∫ t in p..q, g' t * (t - (n : ℝ)) :=
        intervalIntegral.integral_congr fun t ht => by rw [Set.uIcc_of_le hpq] at ht; rw [hH_eq t ht]
      have hF : ∀ t ∈ Set.uIcc p q, HasDerivAt (fun s => g s * (s - (n : ℝ))) (g' t * (t - (n : ℝ)) + g t) t := fun t _ => by
        have h := (hderiv t).mul ((hasDerivAt_id' t).sub_const (n : ℝ))
        exact h.congr_deriv (by ring)
      have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hF
        (((hg'.mul (continuous_id.sub continuous_const)).add hg_c).intervalIntegrable (μ := volume) p q)
      have hadd := intervalIntegral.integral_add
        (f := fun y => g' y * (y - (n : ℝ))) (g := g)
        ((hg'.mul (continuous_id.sub continuous_const)).intervalIntegrable (μ := volume) p q)
        (hg_c.intervalIntegrable (μ := volume) p q)
      rw [hadd] at hftc
      rw [hI1, hI2, hH_eq q ⟨hpq, le_rfl⟩, hH_eq p ⟨le_rfl, hpq⟩]; linarith only [hftc]
    have hright : ∀ p q : ℝ, (n : ℝ) + (1 - δ) ≤ p → p ≤ q → q ≤ (n : ℝ) + 1 →
        ∫ t in p..q, g t * sawtoothh δ t =
          g q * sawtoothH δ q - g p * sawtoothH δ p - ∫ t in p..q, g' t * sawtoothH δ t := by
      intro p q hnp hpq hq
      have hH_eq : ∀ t ∈ Set.Icc p q, sawtoothH δ t = ((1 - δ) / δ) * ((n : ℝ) + 1 - t) := fun t ht => by
        by_cases ht1 : t = (n : ℝ) + 1
        · subst ht1; unfold sawtoothH
          have hf : Int.fract ((n : ℝ) + 1) = 0 := by rw [Int.fract_add_one, Int.fract_intCast]
          simp [hf, show (0 : ℝ) ≤ 1 - δ by linarith only [hδ1]]
        · have hlt : t < (n : ℝ) + 1 := lt_of_le_of_ne (ht.2.trans hq) ht1
          have hfl : Int.floor t = n := Int.floor_eq_iff.mpr ⟨by linarith only [hnp, ht.1, hδ1], hlt⟩
          unfold sawtoothH Int.fract; dsimp only; rw [hfl]
          by_cases hbd : t - (n : ℝ) ≤ 1 - δ
          · simp only [hbd, ↓reduceIte]
            have heq : t - (n : ℝ) = 1 - δ := le_antisymm hbd (by linarith only [hnp, ht.1])
            have h1 : (n : ℝ) + 1 - t = δ := by linarith only [heq]
            rw [heq, h1, div_mul_cancel₀ _ hδ0.ne']
          · simp only [hbd, ↓reduceIte]; ring
      have hh_ae : ∀ t ∈ Set.Ioo p q, sawtoothh δ t = -((1 - δ) / δ) := fun t ht => by
        have hfl : Int.floor t = n := Int.floor_eq_iff.mpr ⟨by linarith only [hnp, ht.1, hδ1], by linarith only [hq, ht.2]⟩
        unfold sawtoothh Int.fract; rw [hfl]
        have hnot : ¬ (t - (n : ℝ) < 1 - δ) := by linarith only [hnp, ht.1]
        simp only [hnot, ↓reduceIte]
      have hI1 : ∫ t in p..q, g t * sawtoothh δ t = ∫ t in p..q, g t * (-((1 - δ) / δ)) := by
        have hioo : volume.restrict (Set.Ioc p q) = volume.restrict (Set.Ioo p q) :=
          Measure.restrict_congr_set (Ioo_ae_eq_Ioc (μ := (volume : Measure ℝ))).symm
        rw [intervalIntegral.integral_of_le hpq, intervalIntegral.integral_of_le hpq, hioo]
        exact setIntegral_congr_fun measurableSet_Ioo fun t ht => by rw [hh_ae t ht]
      have hI2 : ∫ t in p..q, g' t * sawtoothH δ t = ∫ t in p..q, g' t * (((1 - δ) / δ) * ((n : ℝ) + 1 - t)) :=
        intervalIntegral.integral_congr fun t ht => by rw [Set.uIcc_of_le hpq] at ht; rw [hH_eq t ht]
      have hF : ∀ t ∈ Set.uIcc p q,
          HasDerivAt (fun s => g s * (((1 - δ) / δ) * ((n : ℝ) + 1 - s)))
            (g' t * (((1 - δ) / δ) * ((n : ℝ) + 1 - t)) + g t * (-((1 - δ) / δ))) t := fun t _ => by
        have hd2 : HasDerivAt (fun s => ((1 - δ) / δ) * ((n : ℝ) + 1 - s)) (-((1 - δ) / δ)) t := by
          have h := ((hasDerivAt_const t ((n : ℝ) + 1)).sub (hasDerivAt_id' t)).const_mul ((1 - δ) / δ)
          exact h.congr_deriv (by ring)
        exact (hderiv t).mul hd2
      have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt hF
        (((hg'.mul (continuous_const.mul (continuous_const.sub continuous_id))).add
          (hg_c.mul continuous_const)).intervalIntegrable p q)
      have hadd := intervalIntegral.integral_add
        (f := fun y => g' y * (((1 - δ) / δ) * ((n : ℝ) + 1 - y)))
        (g := fun y => g y * (-((1 - δ) / δ)))
        ((hg'.mul (continuous_const.mul (continuous_const.sub continuous_id))).intervalIntegrable (μ := volume) p q)
        ((hg_c.mul continuous_const).intervalIntegrable (μ := volume) p q)
      rw [hadd] at hftc
      rw [hI1, hI2, hH_eq q ⟨hpq, le_rfl⟩, hH_eq p ⟨le_rfl, hpq⟩]; linarith only [hftc]
    let m : ℝ := (n : ℝ) + (1 - δ)
    by_cases h1 : v ≤ m
    · exact hleft u v hnu huv h1
    · by_cases h2 : m ≤ u
      · exact hright u v h2 huv hvn
      · push Not at h1 h2
        have ha1 := intervalIntegral.integral_add_adjacent_intervals (h_int_h u m) (h_int_h m v)
        have ha2 := intervalIntegral.integral_add_adjacent_intervals
          ((hg'.mul hsp.2.2.2.2.2.2).intervalIntegrable (μ := volume) u m)
          ((hg'.mul hsp.2.2.2.2.2.2).intervalIntegrable (μ := volume) m v)
        simp only [Pi.mul_apply] at ha2
        have hL := hleft u m hnu h2.le le_rfl
        have hR := hright m v le_rfl h1.le hvn
        linarith only [ha1, ha2, hL, hR]
  -- Induction on the number of integer steps `N = (Int.ceil b - Int.floor a).toNat`
  have hind : ∀ (N : ℕ) (n0 : ℤ) (u v : ℝ), (n0 : ℝ) ≤ u → u ≤ v → v ≤ (n0 : ℝ) + (N : ℝ) →
      ∫ t in u..v, g t * sawtoothh δ t =
        g v * sawtoothH δ v - g u * sawtoothH δ u - ∫ t in u..v, g' t * sawtoothH δ t := by
    intro N; induction N with
    | zero =>
      intro n0 u v h1 h2 h3
      have heq : u = v := by simp only [Nat.cast_zero, add_zero] at h3; linarith only [h1, h2, h3]
      subst heq; simp
    | succ N ih =>
      intro n0 u v h1 h2 h3
      by_cases hv : v ≤ (n0 : ℝ) + 1
      · exact hunit n0 u v h1 h2 hv
      · push Not at hv
        by_cases hu : (n0 : ℝ) + 1 ≤ u
        · exact ih (n0 + 1) u v (by push_cast; linarith only [hu]) h2 (by push_cast at h3 ⊢; linarith only [h3])
        · push Not at hu
          have ha1 := intervalIntegral.integral_add_adjacent_intervals (h_int_h u ((n0 : ℝ) + 1)) (h_int_h ((n0 : ℝ) + 1) v)
          have ha2 := intervalIntegral.integral_add_adjacent_intervals
            ((hg'.mul hsp.2.2.2.2.2.2).intervalIntegrable (μ := volume) u ((n0 : ℝ) + 1))
            ((hg'.mul hsp.2.2.2.2.2.2).intervalIntegrable (μ := volume) ((n0 : ℝ) + 1) v)
          simp only [Pi.mul_apply] at ha2
          have hL := hunit n0 u ((n0 : ℝ) + 1) h1 hu.le le_rfl
          have hR := ih (n0 + 1) ((n0 : ℝ) + 1) v (by push_cast; rfl) hv.le (by push_cast at h3 ⊢; linarith only [h3])
          linarith only [ha1, ha2, hL, hR]
  let n0 : ℤ := Int.floor a
  let N : ℕ := (Int.ceil b - n0).toNat
  have hN_ge : b ≤ (n0 : ℝ) + (N : ℝ) := by
    have h1 : (n0 : ℝ) ≤ (Int.ceil b : ℝ) := by
      have : (n0 : ℝ) ≤ a := Int.floor_le a
      have : b ≤ (Int.ceil b : ℝ) := Int.le_ceil b
      linarith only [hab, ‹(n0 : ℝ) ≤ a›, ‹b ≤ (Int.ceil b : ℝ)›]
    have h2 : 0 ≤ Int.ceil b - n0 := by
      have : n0 ≤ Int.ceil b := by exact_mod_cast h1
      omega
    have hN_int : (N : ℤ) = Int.ceil b - n0 := Int.toNat_of_nonneg h2
    have h3 : (N : ℝ) = (Int.ceil b : ℝ) - (n0 : ℝ) := by exact_mod_cast hN_int
    linarith only [h3, Int.le_ceil b]
  exact hind N n0 a b (Int.floor_le a) hab hN_ge

/-- Linear ramp `etaLin t = min (max (t - 1) 0) 1`. -/
def etaLin (t : ℝ) : ℝ := min (max (t - 1) 0) 1

theorem etaLin_props (t : ℝ) :
    0 ≤ etaLin t ∧ etaLin t ≤ 1 ∧ (t ≤ 1 → etaLin t = 0) ∧ (2 ≤ t → etaLin t = 1) := by
  unfold etaLin
  refine ⟨le_min (le_max_right _ _) zero_le_one, min_le_right _ _, fun h => ?_, fun h => ?_⟩
  · rw [max_eq_right (by linarith only [h]), min_eq_left zero_le_one]
  · rw [max_eq_left (by linarith only [h]), min_eq_right (by linarith only [h])]

theorem abs_etaLin_sub_le (x y : ℝ) : |etaLin x - etaLin y| ≤ |x - y| := by
  unfold etaLin
  have h1 : |min (max (x - 1) 0) 1 - min (max (y - 1) 0) 1| ≤ |max (x - 1) 0 - max (y - 1) 0| := by
    set a := max (x - 1) 0; set b := max (y - 1) 0
    rcases le_total a 1 with ha | ha <;> rcases le_total b 1 with hb | hb
    · rw [min_eq_left ha, min_eq_left hb]
    · rw [min_eq_left ha, min_eq_right hb, abs_le]
      exact ⟨by linarith [neg_le_abs (a - b)], by linarith [le_abs_self (a - b), abs_nonneg (a - b)]⟩
    · rw [min_eq_right ha, min_eq_left hb, abs_le]
      exact ⟨by linarith [neg_le_abs (a - b), abs_nonneg (a - b)], by linarith [le_abs_self (a - b)]⟩
    · rw [min_eq_right ha, min_eq_right hb, sub_self, abs_zero]; exact abs_nonneg _
  have h2 : |max (x - 1) 0 - max (y - 1) 0| ≤ |(x - 1) - (y - 1)| := by
    rcases le_total (x - 1) 0 with hx | hx <;> rcases le_total (y - 1) 0 with hy | hy
    · rw [max_eq_right hx, max_eq_right hy, sub_self, abs_zero]; exact abs_nonneg _
    · rw [max_eq_right hx, max_eq_left hy, abs_le]
      exact ⟨by linarith [neg_le_abs ((x - 1) - (y - 1))], by linarith [le_abs_self ((x - 1) - (y - 1)), abs_nonneg ((x - 1) - (y - 1))]⟩
    · rw [max_eq_left hx, max_eq_right hy, abs_le]
      exact ⟨by linarith [neg_le_abs ((x - 1) - (y - 1)), abs_nonneg ((x - 1) - (y - 1))], by linarith [le_abs_self ((x - 1) - (y - 1))]⟩
    · rw [max_eq_left hx, max_eq_left hy]
  calc |min (max (x - 1) 0) 1 - min (max (y - 1) 0) 1|
      ≤ |max (x - 1) 0 - max (y - 1) 0| := h1
    _ ≤ |(x - 1) - (y - 1)| := h2
    _ = |x - y| := by ring_nf

/-- Explicit projection-surplus constant `C_AS := 60 * C_con`. -/
def C_AS : ℝ := 60 * C_con

theorem C_AS_pos : 0 < C_AS := by unfold C_AS; have := C_con_pos; positivity

/-- **Raw 2D Projection Surplus Inequality (`projection_surplus_raw`)**: for every `k ≥ 2`,
`δ ∈ (0, 1/2]`, `τ ∈ (0, 1/20]`, and packing `P : Packing (k - δ)` with `L = k - δ`, `D = wastedArea P`:
`L ≤ 2 * D + C_AS * (D / τ) + (1 / δ) * ∑_{q ∈ P, unsignedTilt q.angle ≤ 2 τ} (unsignedTilt q.angle)^2`. -/
theorem projection_surplus_raw {k : ℕ} (hk : 2 ≤ k) {δ τ : ℝ}
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) (hτ0 : 0 < τ) (hτ1 : τ ≤ 1 / 20)
    (P : Packing ((k : ℝ) - δ)) :
    let L := (k : ℝ) - δ
    let D := wastedArea P
    L ≤ 2 * D + C_AS * (D / τ) +
      (1 / δ) * ∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ),
        (unsignedTilt q.angle) ^ 2 := by
  intro L D
  have hkR : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hL_pos : 0 < L := by dsimp only [L]; linarith only [hkR, hδ1]
  have hsp := sawtoothH_props hδ0 hδ1
  let w : ℝ → ℝ := fun α => etaLin (unsignedTilt α / τ)
  have hw : IsC4TiltWeight w (1 / τ) :=
    { hL_nn := div_nonneg zero_le_one hτ0.le
      hZero := by
        dsimp only [w]; rw [show unsignedTilt 0 = 0 by unfold unsignedTilt sinTilt; simp, zero_div]
        exact (etaLin_props 0).2.2.1 zero_le_one
      hLip := fun α β => by
        dsimp only [w]
        calc |etaLin (unsignedTilt α / τ) - etaLin (unsignedTilt β / τ)|
            ≤ |unsignedTilt α / τ - unsignedTilt β / τ| := abs_etaLin_sub_le _ _
          _ = (1 / τ) * |unsignedTilt α - unsignedTilt β| := by
              rw [← sub_div, abs_div, abs_of_pos hτ0]; ring
          _ ≤ (1 / τ) * angleDistC4 α β := mul_le_mul_of_nonneg_left (abs_unsignedTilt_sub_le α β) (by positivity) }
  have hreg := smoothTileField_regularity P w
  have hg0 := tilt_gradient_bound hL_pos P w hw 0
  have hg1 := tilt_gradient_bound hL_pos P w hw 1
  let G : (Fin 2 → ℝ) → ℝ := fun x => 1 - smoothTileField P w x
  let d0G : (Fin 2 → ℝ) → ℝ := fun x => -smoothTileField_d1 P w 0 x
  let d1G : (Fin 2 → ℝ) → ℝ := fun x => -smoothTileField_d1 P w 1 x
  have hG_range : ∀ x, 0 ≤ G x ∧ G x ≤ 1 := fun x => by
    have hs_nn : 0 ≤ smoothTileField P w x := by
      rw [smoothTileField_eq_sum]
      exact Finset.sum_nonneg fun q _ => mul_nonneg (etaLin_props _).1
        (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => mol2D_nonneg (by norm_num) _)
    have hs_le1 : smoothTileField P w x ≤ 1 := by
      rw [smoothTileField_eq_sum]
      have hmol_int : Integrable (fun y : Fin 2 → ℝ => mol2D (1 / 20) (x - y)) volume := by
        have h1 : Integrable (mol2D (1 / 20)) volume :=
          (mol2D_continuous (1 / 20)).integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
            (isCompact_univ_pi fun _ => isCompact_Icc (a := -(1 / 20 : ℝ)) (b := 1 / 20)) fun u hu => by
              by_contra hnot; apply hu
              simp only [Set.mem_pi, Set.mem_univ, forall_true_left, Set.mem_Icc, not_forall, not_and_or, not_le] at hnot
              rcases hnot with ⟨i, h | h⟩
              · fin_cases i
                · have h0 : u 0 < -(1 / 20 : ℝ) := h
                  exact mol2D_zero_of_normSq_ge (by norm_num) (by nlinarith only [h0, sq_nonneg (u 1)])
                · have h1 : u 1 < -(1 / 20 : ℝ) := h
                  exact mol2D_zero_of_normSq_ge (by norm_num) (by nlinarith only [h1, sq_nonneg (u 0)])
              · fin_cases i
                · have h0 : (1 / 20 : ℝ) < u 0 := h
                  exact mol2D_zero_of_normSq_ge (by norm_num) (by nlinarith only [h0, sq_nonneg (u 1)])
                · have h1 : (1 / 20 : ℝ) < u 1 := h
                  exact mol2D_zero_of_normSq_ge (by norm_num) (by nlinarith only [h1, sq_nonneg (u 0)]))
        exact h1.comp_sub_left x
      calc ∑ q ∈ P.squares, w q.angle * ∫ y in q.openRegion, mol2D (1 / 20) (x - y)
          ≤ ∑ q ∈ P.squares, 1 * ∫ y in q.openRegion, mol2D (1 / 20) (x - y) :=
            Finset.sum_le_sum fun q _ => mul_le_mul_of_nonneg_right (etaLin_props _).2.1
              (setIntegral_nonneg q.openRegion_measurableSet fun _ _ => mol2D_nonneg (by norm_num) _)
        _ = ∫ y in ⋃ q ∈ P.squares, q.openRegion, mol2D (1 / 20) (x - y) := by
            simp_rw [one_mul]; rw [← integral_biUnion_finset P.squares (fun q _ => q.openRegion_measurableSet)
              P.pairwiseDisjoint (fun q _ => hmol_int.integrableOn)]
        _ ≤ ∫ y, mol2D (1 / 20) (x - y) := setIntegral_le_integral hmol_int (Eventually.of_forall fun _ => mol2D_nonneg (by norm_num) _)
        _ = 1 := by rw [integral_sub_left_eq_self (mol2D (1 / 20)) volume x, integral_mol2D (by norm_num)]
    dsimp only [G]; exact ⟨by linarith only [hs_le1], by linarith only [hs_nn]⟩
  have hG_c : Continuous G := continuous_const.sub hreg.1
  have hd0G_c : Continuous d0G := (hreg.2.1 0).neg
  have hd1G_c : Continuous d1G := (hreg.2.1 1).neg
  have hG_d0 : ∀ x, HasDerivAt (fun s : ℝ => G (x + s • stdBasis2 0)) (d0G x) (0 : ℝ) := fun x =>
    (hg0.1 x).const_sub 1
  have hG_d1 : ∀ x, HasDerivAt (fun s : ℝ => G (x + s • stdBasis2 1)) (d1G x) (0 : ℝ) := fun x =>
    (hg1.1 x).const_sub 1
  -- Evaluates `I := ∫ x in box0L L, G x * sawtoothh δ (x 0)` in two ways
  let I : ℝ := ∫ x in box0L L, G x * sawtoothh δ (x 0)
  have hI_int : IntegrableOn (fun x : Fin 2 → ℝ => G x * sawtoothh δ (x 0)) (box0L L) volume := by
    refine IntegrableOn.of_bound (by rw [volume_box0L hL_pos.le]; exact ENNReal.ofReal_lt_top)
      (hG_c.measurable.mul (hsp.2.2.2.2.2.1.comp (measurable_pi_apply 0))).aestronglyMeasurable
      ((1 - δ) / δ + 1) (Eventually.of_forall fun x => ?_)
    rw [Real.norm_eq_abs, abs_mul, abs_of_nonneg (hG_range x).1]
    have h2 : |sawtoothh δ (x 0)| ≤ (1 - δ) / δ + 1 := by
      rcases hsp.2.2.2.2.1 (x 0) with ⟨hl, hu⟩; rw [abs_le]
      have hp : 0 ≤ (1 - δ) / δ := div_nonneg (by linarith only [hδ1]) hδ0.le
      exact ⟨by linarith only [hl], by linarith only [hu, hp]⟩
    exact (mul_le_mul (hG_range x).2 h2 (abs_nonneg _) zero_le_one).trans_eq (one_mul _)
  -- 1. Lower bound via 1D sawtooth IBP in `x 0`
  have hI_low : (1 - δ) * L - 2 * (1 - δ) * ∫ x, |d0G x| ≤ I := by
    have hbox_eq : I = ∫ y in Set.Icc (0 : ℝ) L, ∫ x0 in (0 : ℝ)..L, G (vec2 x0 y) * sawtoothh δ x0 := by
      have hpre : fin2EquivProd ⁻¹' (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) = box0L L := by
        ext x; change (0 ≤ x 0 ∧ x 0 ≤ L) ∧ (0 ≤ x 1 ∧ x 1 ≤ L) ↔ 0 ≤ x 0 ∧ x 0 ≤ L ∧ 0 ≤ x 1 ∧ x 1 ≤ L; tauto
      have hcomp : (fun x : Fin 2 → ℝ => G x * sawtoothh δ (x 0)) =
          (fun p : ℝ × ℝ => G (vec2 p.1 p.2) * sawtoothh δ p.1) ∘ fin2EquivProd := by
        funext x; simp only [Function.comp_apply, vec2_fin2EquivProd]; rfl
      have hint_p : IntegrableOn (fun p : ℝ × ℝ => G (vec2 p.1 p.2) * sawtoothh δ p.1)
          (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) (volume.prod volume) := by
        rw [← Measure.volume_eq_prod]
        have h1 := (fin2EquivProd_measurePreserving.integrableOn_comp_preimage fin2EquivProd.measurableEmbedding
          (s := Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) (f := fun p : ℝ × ℝ => G (vec2 p.1 p.2) * sawtoothh δ p.1)).mp
        rw [hpre] at h1; exact h1 (hcomp ▸ hI_int)
      have hch : I = ∫ p in Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L, G (vec2 p.1 p.2) * sawtoothh δ p.1 := by
        dsimp only [I]
        rw [← hpre, ← fin2EquivProd_measurePreserving.setIntegral_preimage_emb
          fin2EquivProd.measurableEmbedding (fun p : ℝ × ℝ => G (vec2 p.1 p.2) * sawtoothh δ p.1)
          (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L)]
        refine setIntegral_congr_fun (fin2EquivProd.measurable (measurableSet_Icc.prod measurableSet_Icc)) fun x _ => ?_
        rw [vec2_fin2EquivProd]; rfl
      rw [hch, Measure.volume_eq_prod, setIntegral_prod_symm_real hint_p]
      refine setIntegral_congr_fun measurableSet_Icc fun y _ => ?_
      have hioc : volume.restrict (Set.Icc (0 : ℝ) L) = volume.restrict (Set.Ioc (0 : ℝ) L) :=
        Measure.restrict_congr_set (Ioc_ae_eq_Icc (μ := (volume : Measure ℝ))).symm
      rw [hioc, ← intervalIntegral.integral_of_le hL_pos.le]
    have hd0_prod : Integrable (fun p : ℝ × ℝ => |d0G (vec2 p.1 p.2)|) (volume.prod volume) := by
      have hcomp : (fun x : Fin 2 → ℝ => |d0G x|) = (fun p : ℝ × ℝ => |d0G (vec2 p.1 p.2)|) ∘ fin2EquivProd := by
        funext x; simp only [Function.comp_apply, vec2_fin2EquivProd]
      exact (fin2EquivProd_measurePreserving.integrable_comp_emb fin2EquivProd.measurableEmbedding).mp (hcomp ▸ hg0.2.1.neg.abs)
    have hslice : ∀ y ∈ Set.Icc (0 : ℝ) L,
        (1 - δ) - 2 * (1 - δ) * ∫ s : ℝ, |d0G (vec2 s y)| ≤
          ∫ x0 in (0 : ℝ)..L, G (vec2 x0 y) * sawtoothh δ x0 := by
      intro y _
      have hd_line : ∀ s, HasDerivAt (fun t => G (vec2 t y)) (d0G (vec2 s y)) s := fun s => by
        refine hasDerivAt_shift_zero ?_
        have hfn : (fun h : ℝ => G (vec2 (s + h) y)) = fun h : ℝ => G (vec2 s y + h • stdBasis2 0) := by
          funext h; congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
        rw [hfn]; exact hG_d0 (vec2 s y)
      have hc_line : Continuous (fun s => d0G (vec2 s y)) :=
        hd0G_c.comp (continuous_pi fun i => by fin_cases i; exact continuous_id; exact continuous_const)
      have hibp := sawtooth_ibp_1d hδ0 hδ1 hL_pos.le hd_line hc_line
      rw [hibp, hsp.2.2.1, hsp.2.2.2.1 k, mul_zero, sub_zero]
      -- `1 - G(L, y) = ∫_{L}^{L+2} d0G(s, y) ds` (since `G(L+2, y) = 1`)
      have hbd1 : 1 - G (vec2 L y) ≤ ∫ s : ℝ, |d0G (vec2 s y)| := by
        have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt (fun s _ => hd_line s) (hc_line.intervalIntegrable L (L + 2))
        have hG1 : G (vec2 (L + 2) y) = 1 := by
          dsimp only [G]; rw [hreg.2.2.2.1 _ fun hm => by
            have hm1 : |L + 2| ≤ L + 1 := hm.1
            have := abs_le.mp hm1; linarith only [this.2, hL_pos], sub_zero]
        rw [hG1] at hftc
        have hint_l : Integrable (fun s => |d0G (vec2 s y)|) volume :=
          hc_line.abs.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
            (isCompact_Icc (a := -(L + 1)) (b := L + 1)) fun s hs => by
              by_contra hnot; apply hs
              have : d0G (vec2 s y) = 0 := by
                dsimp only [d0G]; rw [hreg.2.2.2.2 0 _ fun hm => hnot (abs_le.mp hm.1), neg_zero]
              dsimp only; rw [this, abs_zero])
        calc 1 - G (vec2 L y) = ∫ s in L..(L + 2), d0G (vec2 s y) := hftc.symm
          _ ≤ |∫ s in Set.Ioc L (L + 2), d0G (vec2 s y)| := by rw [intervalIntegral.integral_of_le (by linarith)]; exact le_abs_self _
          _ ≤ ∫ s in Set.Ioc L (L + 2), |d0G (vec2 s y)| := abs_integral_le_integral_abs
          _ ≤ ∫ s : ℝ, |d0G (vec2 s y)| := setIntegral_le_integral hint_l (Eventually.of_forall fun _ => abs_nonneg _)
      have hbd2 : ∫ s in (0 : ℝ)..L, d0G (vec2 s y) * sawtoothH δ s ≤ (1 - δ) * ∫ s : ℝ, |d0G (vec2 s y)| := by
        have hint_l : Integrable (fun s => |d0G (vec2 s y)|) volume :=
          hc_line.abs.integrable_of_hasCompactSupport (HasCompactSupport.of_support_subset_isCompact
            (isCompact_Icc (a := -(L + 1)) (b := L + 1)) fun s hs => by
              by_contra hnot; apply hs
              have : d0G (vec2 s y) = 0 := by
                dsimp only [d0G]; rw [hreg.2.2.2.2 0 _ fun hm => hnot (abs_le.mp hm.1), neg_zero]
              dsimp only; rw [this, abs_zero])
        rw [intervalIntegral.integral_of_le hL_pos.le]
        calc ∫ s in Set.Ioc (0 : ℝ) L, d0G (vec2 s y) * sawtoothH δ s
            ≤ ∫ s in Set.Ioc (0 : ℝ) L, (1 - δ) * |d0G (vec2 s y)| :=
              setIntegral_mono_on ((hc_line.mul hsp.2.2.2.2.2.2).continuousOn.integrableOn_compact isCompact_Icc
                |>.mono_set Set.Ioc_subset_Icc_self) (hint_l.const_mul _).integrableOn measurableSet_Ioc fun s _ => by
                have hH := hsp.1 s
                calc d0G (vec2 s y) * sawtoothH δ s ≤ |d0G (vec2 s y)| * (1 - δ) :=
                      mul_le_mul (le_abs_self _) hH.2 hH.1 (abs_nonneg _)
                  _ = (1 - δ) * |d0G (vec2 s y)| := mul_comm _ _
          _ = (1 - δ) * ∫ s in Set.Ioc (0 : ℝ) L, |d0G (vec2 s y)| := integral_const_mul _ _
          _ ≤ (1 - δ) * ∫ s : ℝ, |d0G (vec2 s y)| :=
              mul_le_mul_of_nonneg_left (setIntegral_le_integral hint_l (Eventually.of_forall fun _ => abs_nonneg _))
                (by linarith only [hδ1])
      nlinarith only [hbd1, hbd2, hδ1]
    rw [hbox_eq]
    have hint_rhs : IntegrableOn (fun y => ∫ x0 in (0 : ℝ)..L, G (vec2 x0 y) * sawtoothh δ x0) (Set.Icc (0 : ℝ) L) volume := by
      have hpre : fin2EquivProd ⁻¹' (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) = box0L L := by
        ext x; change (0 ≤ x 0 ∧ x 0 ≤ L) ∧ (0 ≤ x 1 ∧ x 1 ≤ L) ↔ 0 ≤ x 0 ∧ x 0 ≤ L ∧ 0 ≤ x 1 ∧ x 1 ≤ L; tauto
      have hcomp : (fun x : Fin 2 → ℝ => G x * sawtoothh δ (x 0)) =
          (fun p : ℝ × ℝ => G (vec2 p.1 p.2) * sawtoothh δ p.1) ∘ fin2EquivProd := by
        funext x; simp only [Function.comp_apply, vec2_fin2EquivProd]; rfl
      have hint_p : IntegrableOn (fun p : ℝ × ℝ => G (vec2 p.1 p.2) * sawtoothh δ p.1)
          (Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) (volume.prod volume) := by
        rw [← Measure.volume_eq_prod]
        have h1 := (fin2EquivProd_measurePreserving.integrableOn_comp_preimage fin2EquivProd.measurableEmbedding
          (s := Set.Icc (0 : ℝ) L ×ˢ Set.Icc (0 : ℝ) L) (f := fun p : ℝ × ℝ => G (vec2 p.1 p.2) * sawtoothh δ p.1)).mp
        rw [hpre] at h1; exact h1 (hcomp ▸ hI_int)
      rw [IntegrableOn, ← Measure.prod_restrict] at hint_p
      have h1 : IntegrableOn (fun y => ∫ x0 in Set.Icc (0 : ℝ) L, G (vec2 x0 y) * sawtoothh δ x0) (Set.Icc (0 : ℝ) L) volume :=
        hint_p.integral_prod_right
      refine h1.congr_fun (fun y _ => ?_) measurableSet_Icc
      have hioc : volume.restrict (Set.Icc (0 : ℝ) L) = volume.restrict (Set.Ioc (0 : ℝ) L) :=
        Measure.restrict_congr_set (Ioc_ae_eq_Icc (μ := (volume : Measure ℝ))).symm
      dsimp only; rw [hioc, ← intervalIntegral.integral_of_le hL_pos.le]
    have hint_lhs : IntegrableOn (fun y => (1 - δ) - 2 * (1 - δ) * ∫ s : ℝ, |d0G (vec2 s y)|) (Set.Icc (0 : ℝ) L) volume :=
      (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top)).sub
        (hd0_prod.integral_prod_right.const_mul _).integrableOn
    have hmon := setIntegral_mono_on hint_lhs hint_rhs measurableSet_Icc hslice
    rw [integral_sub (integrableOn_const (by rw [Real.volume_Icc]; exact ENNReal.ofReal_ne_top))
      (hd0_prod.integral_prod_right.const_mul _).integrableOn,
      setIntegral_const, smul_eq_mul, Measure.real, Real.volume_Icc, sub_zero, ENNReal.toReal_ofReal hL_pos.le,
      integral_const_mul] at hmon
    have htot : ∫ y in Set.Icc (0 : ℝ) L, (∫ s : ℝ, |d0G (vec2 s y)|) ≤ ∫ x : Fin 2 → ℝ, |d0G x| := by
      calc ∫ y in Set.Icc (0 : ℝ) L, (∫ s : ℝ, |d0G (vec2 s y)|)
          ≤ ∫ y : ℝ, (∫ s : ℝ, |d0G (vec2 s y)|) :=
            setIntegral_le_integral hd0_prod.integral_prod_right (Eventually.of_forall fun _ => integral_nonneg fun _ => abs_nonneg _)
        _ = ∫ x : Fin 2 → ℝ, |d0G x| := by
            rw [← integral_prod_symm _ hd0_prod, ← Measure.volume_eq_prod]
            have h := fin2EquivProd_measurePreserving.integral_comp' (g := fun p : ℝ × ℝ => |d0G (vec2 p.1 p.2)|)
            rw [← h]; exact integral_congr_ae (Eventually.of_forall fun x => by dsimp only; rw [vec2_fin2EquivProd])
    nlinarith only [hmon, htot, hδ1]
  -- 2. Upper bound via tile decomposition `box0L L = P.void ⊔ ⋃ q ∈ P.squares, q.openRegion`
  have hI_split : I = (∫ x in P.void, G x * sawtoothh δ (x 0)) +
      ∑ q ∈ P.squares, ∫ x in q.openRegion, G x * sawtoothh δ (x 0) := by
    have hsub : (⋃ q ∈ P.squares, q.openRegion) ⊆ box0L L := Set.iUnion₂_subset fun q hq x hx => P.inBox q hq x hx
    have hU_meas : MeasurableSet (⋃ q ∈ P.squares, q.openRegion) :=
      Finset.measurableSet_biUnion _ fun q _ => q.openRegion_measurableSet
    have hdisj : Disjoint P.void (⋃ q ∈ P.squares, q.openRegion) := Set.disjoint_sdiff_left
    have hV_sub : P.void ⊆ box0L L := Set.sdiff_subset
    have hunion : P.void ∪ (⋃ q ∈ P.squares, q.openRegion) = box0L L := Set.sdiff_union_of_subset hsub
    dsimp only [I]
    rw [← hunion, setIntegral_union hdisj hU_meas
      (hI_int.mono_set hV_sub) (hI_int.mono_set hsub),
      integral_biUnion_finset P.squares (fun q _ => q.openRegion_measurableSet) P.pairwiseDisjoint
        (fun q hq => hI_int.mono_set fun x hx => P.inBox q hq x hx)]
  have hV_bd : ∫ x in P.void, G x * sawtoothh δ (x 0) ≤ D := by
    have hV_sub : P.void ⊆ box0L L := Set.sdiff_subset
    have hpt : ∀ x ∈ P.void, G x * sawtoothh δ (x 0) ≤ 1 := fun x _ => by
      have hG := hG_range x; have hh := (hsp.2.2.2.2.1 (x 0)).2
      nlinarith only [hG.1, hG.2, hh]
    have h2 := setIntegral_mono_on (hI_int.mono_set hV_sub)
      (integrableOn_const (by rw [(P.volume_void_eq_wastedArea hL_pos.le).2]; exact ENNReal.ofReal_ne_top))
      P.void_measurableSet hpt
    rw [setIntegral_const, smul_eq_mul, mul_one, Measure.real, (P.volume_void_eq_wastedArea hL_pos.le).2,
      ENNReal.toReal_ofReal (wastedArea_nonneg P)] at h2
    exact h2
  -- Per-square upper bound: constant part + collar part
  have hsq_bd : ∀ q ∈ P.squares,
      ∫ x in q.openRegion, G x * sawtoothh δ (x 0) ≤
        ((1 - δ) / δ) * (if unsignedTilt q.angle ≤ 2 * τ then (unsignedTilt q.angle) ^ 2 else 0) +
        14 * (1 - δ) * ∫ x in q.openRegion, (|d0G x| + |d1G x|) := by
    intro q hq
    let gq : ℝ := 1 - w q.angle
    let fq : (Fin 2 → ℝ) → ℝ := fun x => G x - gq
    have hfq_zero : ∀ x ∈ q.innerBox, fq x = 0 := fun x hx => by
      dsimp only [fq, G, gq]; rw [smoothTileField_eq_on_innerBox P w hq hx]; ring
    have hint_h : IntegrableOn (fun x : Fin 2 → ℝ => sawtoothh δ (x 0)) q.openRegion volume :=
      IntegrableOn.of_bound (by rw [q.volume_openRegion]; exact ENNReal.one_lt_top)
        (hsp.2.2.2.2.2.1.comp (measurable_pi_apply 0)).aestronglyMeasurable ((1 - δ) / δ + 1)
        (Eventually.of_forall fun x => by
          rw [Real.norm_eq_abs]; rcases hsp.2.2.2.2.1 (x 0) with ⟨hl, hu⟩
          have hp : 0 ≤ (1 - δ) / δ := div_nonneg (by linarith only [hδ1]) hδ0.le
          rw [abs_le]; exact ⟨by linarith only [hl], by linarith only [hu, hp]⟩)
    have hint_fq : IntegrableOn (fun x : Fin 2 → ℝ => fq x * sawtoothh δ (x 0)) q.openRegion volume :=
      ((hI_int.mono_set fun x hx => P.inBox q hq x hx).sub (hint_h.const_mul gq)).congr_fun
        (fun x _ => by simp only [Pi.sub_apply]; dsimp only [fq]; ring) q.openRegion_measurableSet
    have hsplit_q : ∫ x in q.openRegion, G x * sawtoothh δ (x 0) =
        gq * (∫ x in q.openRegion, sawtoothh δ (x 0)) + ∫ x in q.openRegion, fq x * sawtoothh δ (x 0) := by
      have hpt : ∀ x, G x * sawtoothh δ (x 0) = gq * sawtoothh δ (x 0) + fq x * sawtoothh δ (x 0) := fun x => by
        dsimp only [fq]; ring
      simp_rw [hpt]; rw [integral_add (hint_h.const_mul gq) hint_fq, integral_const_mul]
    -- Use canonical rigid coordinates `e := rigidEquiv q.center (signedTilt q.angle)`!
    let φ := signedTilt q.angle
    let c := cosTilt q.angle
    let s := signedSin q.angle
    have hφp := signedTilt_props q.angle
    have hc_pos : 0 < c := lt_of_lt_of_le (div_pos one_pos (Real.sqrt_pos.mpr (by norm_num))) (sinTilt_bounds q.angle).2.2.1
    have hc_ge : (1 / 2 : ℝ) < c := by
      have hrt_pos : 0 < 1 / Real.sqrt 2 := div_pos one_pos (Real.sqrt_pos.mpr (by norm_num))
      have hsq : (1 / 2 : ℝ) ^ 2 < (1 / Real.sqrt 2) ^ 2 := by
        calc (1 / 2 : ℝ) ^ 2 = 1 / 4 := by norm_num
          _ < 1 / 2 := by norm_num
          _ = (1 / Real.sqrt 2) ^ 2 := by rw [div_pow, one_pow, Real.sq_sqrt (by norm_num)]
      nlinarith only [hsq, (sinTilt_bounds q.angle).2.2.1, hrt_pos]
    let e := rigidEquiv q.center φ
    have he_mp := rigidEquiv_measurePreserving q.center φ
    have hpre_q : e ⁻¹' q.openRegion = stdOpenSquare := q.preimage_canon_openRegion
    have he_vec : ∀ u v : ℝ, e (vec2 u v) = vec2 (q.center 0 + c * u - s * v) (q.center 1 + s * u + c * v) := fun u v => by
      change rigidEquiv q.center φ (vec2 u v) = _
      rw [rigidEquiv_apply]; ext i; fin_cases i <;> simp [φ, c, s, vec2, hφp.2.1, hφp.2.2] <;> ring
    have he_x0 : ∀ u v : ℝ, (e (vec2 u v)) 0 = q.center 0 + c * u - s * v := fun u v => by
      rw [he_vec u v, vec2_zero]
    have he_cont : Continuous (fun p : ℝ × ℝ => e (vec2 p.1 p.2)) := by
      have hfn : (fun p : ℝ × ℝ => e (vec2 p.1 p.2)) =
          fun p => vec2 (q.center 0 + c * p.1 - s * p.2) (q.center 1 + s * p.1 + c * p.2) :=
        funext fun p => he_vec p.1 p.2
      rw [hfn]
      refine continuous_pi fun i => ?_
      fin_cases i
      · change Continuous (fun p : ℝ × ℝ => q.center 0 + c * p.1 - s * p.2)
        exact (continuous_const.add (continuous_const.mul continuous_fst)).sub (continuous_const.mul continuous_snd)
      · change Continuous (fun p : ℝ × ℝ => q.center 1 + s * p.1 + c * p.2)
        exact (continuous_const.add (continuous_const.mul continuous_fst)).add (continuous_const.mul continuous_snd)
    -- Constant part bound
    have hconst_bd : gq * (∫ x in q.openRegion, sawtoothh δ (x 0)) ≤
        ((1 - δ) / δ) * (if unsignedTilt q.angle ≤ 2 * τ then (unsignedTilt q.angle) ^ 2 else 0) := by
      by_cases hθ : unsignedTilt q.angle ≤ 2 * τ
      · simp only [hθ, ↓reduceIte]
        have hgq_bd : 0 ≤ gq ∧ gq ≤ 1 := by
          dsimp only [gq]; rcases etaLin_props (unsignedTilt q.angle / τ) with ⟨a, b, _, _⟩
          exact ⟨by linarith only [b], by linarith only [a]⟩
        have hch := he_mp.setIntegral_preimage_emb e.measurableEmbedding (fun x => sawtoothh δ (x 0)) q.openRegion
        rw [hpre_q] at hch; rw [← hch]
        let I0 : Set ℝ := Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)
        have hpre2 : fin2EquivProd ⁻¹' (I0 ×ˢ I0) = stdOpenSquare := by
          ext u; simp only [Set.mem_preimage, Set.mem_prod, I0, stdOpenSquare, Set.mem_pi, Set.mem_univ,
            forall_true_left, fin2EquivProd, MeasurableEquiv.finTwoArrow_apply]
          exact ⟨fun ⟨a, b⟩ i => by fin_cases i; exact a; exact b, fun h => ⟨h 0, h 1⟩⟩
        have hcomp2 : (fun t : Fin 2 → ℝ => sawtoothh δ ((e t) 0)) =
            (fun p : ℝ × ℝ => sawtoothh δ (q.center 0 + c * p.1 - s * p.2)) ∘ fin2EquivProd := by
          funext t; simp only [Function.comp_apply, ← he_x0, vec2_fin2EquivProd]
        have hint2 : IntegrableOn (fun p : ℝ × ℝ => sawtoothh δ (q.center 0 + c * p.1 - s * p.2)) (I0 ×ˢ I0) (volume.prod volume) := by
          rw [← Measure.volume_eq_prod]
          refine IntegrableOn.of_bound (by rw [Measure.volume_eq_prod, Measure.prod_prod, Real.volume_Ioo]; exact ENNReal.mul_lt_top ENNReal.ofReal_lt_top ENNReal.ofReal_lt_top)
            (hsp.2.2.2.2.2.1.comp (continuous_const.add (continuous_const.mul continuous_fst) |>.sub (continuous_const.mul continuous_snd)).measurable).aestronglyMeasurable
            ((1 - δ) / δ + 1) (Eventually.of_forall fun p => by
              rw [Real.norm_eq_abs]; rcases hsp.2.2.2.2.1 _ with ⟨hl, hu⟩
              have hp : 0 ≤ (1 - δ) / δ := div_nonneg (by linarith only [hδ1]) hδ0.le
              rw [abs_le]; exact ⟨by linarith only [hl], by linarith only [hu, hp]⟩)
        have hch2 : ∫ t in stdOpenSquare, sawtoothh δ ((e t) 0) =
            ∫ p in I0 ×ˢ I0, sawtoothh δ (q.center 0 + c * p.1 - s * p.2) := by
          rw [← hpre2, ← fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
            (fun p : ℝ × ℝ => sawtoothh δ (q.center 0 + c * p.1 - s * p.2)) (I0 ×ˢ I0)]
          refine setIntegral_congr_fun (fin2EquivProd.measurable (measurableSet_Ioo.prod measurableSet_Ioo)) fun t _ => ?_
          rw [← he_x0, vec2_fin2EquivProd]
        rw [hch2, Measure.volume_eq_prod, setIntegral_prod_symm_real hint2]
        have hslice_u : ∀ v ∈ I0, ∫ u in I0, sawtoothh δ (q.center 0 + c * u - s * v) ≤
            ((1 - δ) / δ) * (unsignedTilt q.angle) ^ 2 := by
          intro v _
          let sv : ℝ := q.center 0 - s * v
          have hlin : ∀ u, q.center 0 + c * u - s * v = c * u + sv := fun u => by dsimp only [sv]; ring
          simp_rw [hlin]
          rw [Measure.restrict_congr_set Ioo_ae_eq_Ioc, ← intervalIntegral.integral_of_le (by norm_num : -(1 / 2 : ℝ) ≤ 1 / 2)]
          have hchg_u : ∫ u in (-(1 / 2 : ℝ))..(1 / 2), sawtoothh δ (c * u + sv) =
              c⁻¹ * ∫ t in (sv - c / 2)..(sv + c / 2), sawtoothh δ t := by
            have h := intervalIntegral.integral_comp_mul_add (f := sawtoothh δ) (a := -(1 / 2 : ℝ)) (b := 1 / 2) hc_pos.ne' sv
            rw [show c * (-(1 / 2 : ℝ)) + sv = sv - c / 2 by ring,
              show c * (1 / 2 : ℝ) + sv = sv + c / 2 by ring] at h
            simpa [smul_eq_mul] using h
          rw [hchg_u]
          have hibp := sawtooth_ibp_1d hδ0 hδ1 (by linarith only [hc_pos] : sv - c / 2 ≤ sv + c / 2)
            (g := fun _ => (1 : ℝ)) (g' := fun _ => 0) (fun t => hasDerivAt_const t 1) continuous_const
          simp only [one_mul, zero_mul, intervalIntegral.integral_zero, sub_zero] at hibp
          rw [hibp]
          have hper : sawtoothH δ (sv + c / 2) = sawtoothH δ (sv + c / 2 - 1) := by
            have := hsp.2.1 (sv + c / 2 - 1); rwa [sub_add_cancel] at this
          rw [hper]
          have hc_le1 : c ≤ 1 := (sinTilt_bounds q.angle).2.2.2
          have hibp2 := sawtooth_ibp_1d hδ0 hδ1 (by linarith only [hc_le1] : sv + c / 2 - 1 ≤ sv - c / 2)
            (g := fun _ => (1 : ℝ)) (g' := fun _ => 0) (fun t => hasDerivAt_const t 1) continuous_const
          simp only [one_mul, zero_mul, intervalIntegral.integral_zero, sub_zero] at hibp2
          have hdiff_eq : sawtoothH δ (sv + c / 2 - 1) - sawtoothH δ (sv - c / 2) =
              -(∫ t in (sv + c / 2 - 1)..(sv - c / 2), sawtoothh δ t) := by linarith only [hibp2]
          rw [hdiff_eq]
          have hneg_bd : -(∫ t in (sv + c / 2 - 1)..(sv - c / 2), sawtoothh δ t) ≤ ((1 - δ) / δ) * (1 - c) := by
            have hle_i : ∫ t in (sv + c / 2 - 1)..(sv - c / 2), (-((1 - δ) / δ)) ≤
                ∫ t in (sv + c / 2 - 1)..(sv - c / 2), sawtoothh δ t := by
              refine intervalIntegral.integral_mono_on (by linarith only [hc_le1])
                (continuous_const.intervalIntegrable _ _) ?_ fun t _ => (hsp.2.2.2.2.1 t).1
              exact intervalIntegrable_iff.mpr (IntegrableOn.of_bound
                (by rw [Real.volume_uIoc]; exact ENNReal.ofReal_lt_top)
                hsp.2.2.2.2.2.1.aestronglyMeasurable ((1 - δ) / δ + 1) (Eventually.of_forall fun t => by
                  rw [Real.norm_eq_abs]; rcases hsp.2.2.2.2.1 t with ⟨hl, hu⟩
                  have hp : 0 ≤ (1 - δ) / δ := div_nonneg (by linarith only [hδ1]) hδ0.le
                  rw [abs_le]; exact ⟨by linarith only [hl], by linarith only [hu, hp]⟩))
            rw [intervalIntegral.integral_const, smul_eq_mul] at hle_i
            have hlen : (sv - c / 2) - (sv + c / 2 - 1) = 1 - c := by ring
            rw [hlen] at hle_i; linarith only [hle_i]
          have h1c : (1 - c) / c ≤ (unsignedTilt q.angle) ^ 2 := by
            have hcos : 1 - (unsignedTilt q.angle) ^ 2 / 2 ≤ c := by
              dsimp only [c]; rw [← (unsignedTilt_bounds q.angle).2.2.2.1]; exact Real.one_sub_sq_div_two_le_cos
            rw [div_le_iff₀ hc_pos]; nlinarith only [hcos, hc_ge, sq_nonneg (unsignedTilt q.angle)]
          calc c⁻¹ * -(∫ t in (sv + c / 2 - 1)..(sv - c / 2), sawtoothh δ t)
              ≤ c⁻¹ * (((1 - δ) / δ) * (1 - c)) := mul_le_mul_of_nonneg_left hneg_bd (inv_nonneg.mpr hc_pos.le)
            _ = ((1 - δ) / δ) * ((1 - c) / c) := by ring
            _ ≤ ((1 - δ) / δ) * (unsignedTilt q.angle) ^ 2 :=
                mul_le_mul_of_nonneg_left h1c (div_nonneg (by linarith only [hδ1]) hδ0.le)
        have htot_q : ∫ v in I0, ∫ u in I0, sawtoothh δ (q.center 0 + c * u - s * v) ≤
            ((1 - δ) / δ) * (unsignedTilt q.angle) ^ 2 := by
          rw [IntegrableOn, ← Measure.prod_restrict] at hint2
          calc ∫ v in I0, ∫ u in I0, sawtoothh δ (q.center 0 + c * u - s * v)
              ≤ ∫ _v in I0, ((1 - δ) / δ) * (unsignedTilt q.angle) ^ 2 :=
                setIntegral_mono_on hint2.integral_prod_right
                  (integrableOn_const (by rw [Real.volume_Ioo]; exact ENNReal.ofReal_ne_top)) measurableSet_Ioo hslice_u
            _ = ((1 - δ) / δ) * (unsignedTilt q.angle) ^ 2 := by
                rw [setIntegral_const, smul_eq_mul, Measure.real, Real.volume_Ioo,
                  show (1 / 2 : ℝ) - -(1 / 2) = 1 by norm_num, ENNReal.toReal_ofReal zero_le_one, one_mul]
        have hrhs_nn : 0 ≤ ((1 - δ) / δ) * (unsignedTilt q.angle) ^ 2 :=
          mul_nonneg (div_nonneg (by linarith only [hδ1]) hδ0.le) (sq_nonneg _)
        nlinarith only [hgq_bd.1, hgq_bd.2, htot_q, hrhs_nn]
      · push Not at hθ
        have hw1 : w q.angle = 1 := (etaLin_props _).2.2.2 ((le_div_iff₀ hτ0).mpr (by linarith only [hθ]))
        have hgq0 : gq = 0 := by dsimp only [gq]; rw [hw1, sub_self]
        have hnot : ¬ (unsignedTilt q.angle ≤ 2 * τ) := not_le_of_gt hθ
        simp only [hgq0, zero_mul, hnot, ↓reduceIte, mul_zero]; exact le_rfl
    -- Collar part bound via 1D sawtooth IBP in canonical `(u, v)` + two 1D linear scalings!
    have hcollar_bd : ∫ x in q.openRegion, fq x * sawtoothh δ (x 0) ≤
        14 * (1 - δ) * ∫ x in q.openRegion, (|d0G x| + |d1G x|) := by
      let F : ℝ × ℝ → ℝ := fun p => fq (e (vec2 p.1 p.2))
      let Fu : ℝ × ℝ → ℝ := fun p => c * d0G (e (vec2 p.1 p.2)) + s * d1G (e (vec2 p.1 p.2))
      let Fv : ℝ × ℝ → ℝ := fun p => -s * d0G (e (vec2 p.1 p.2)) + c * d1G (e (vec2 p.1 p.2))
      let Grad : ℝ × ℝ → ℝ := fun p => |d0G (e (vec2 p.1 p.2))| + |d1G (e (vec2 p.1 p.2))|
      have hFu_le : ∀ p, |Fu p| ≤ Grad p := fun p => by
        have hc1 : |c| ≤ 1 := by rw [abs_of_pos hc_pos]; exact (sinTilt_bounds q.angle).2.2.2
        have hs1 : |s| ≤ 1 := by
          rw [abs_signedSin_eq]; exact (sinTilt_bounds q.angle).2.1.trans (div_le_one_of_le₀
            (by rw [← Real.sqrt_one]; exact Real.sqrt_le_sqrt (by norm_num)) (Real.sqrt_nonneg _))
        dsimp only [Fu, Grad]
        calc |c * d0G (e (vec2 p.1 p.2)) + s * d1G (e (vec2 p.1 p.2))|
            ≤ |c| * |d0G (e (vec2 p.1 p.2))| + |s| * |d1G (e (vec2 p.1 p.2))| := by
              simpa [abs_mul] using abs_add_le (c * d0G (e (vec2 p.1 p.2))) (s * d1G (e (vec2 p.1 p.2)))
          _ ≤ 1 * |d0G (e (vec2 p.1 p.2))| + 1 * |d1G (e (vec2 p.1 p.2))| :=
              add_le_add (mul_le_mul_of_nonneg_right hc1 (abs_nonneg _)) (mul_le_mul_of_nonneg_right hs1 (abs_nonneg _))
          _ = _ := by ring
      have hFv_le : ∀ p, |Fv p| ≤ Grad p := fun p => by
        have hc1 : |c| ≤ 1 := by rw [abs_of_pos hc_pos]; exact (sinTilt_bounds q.angle).2.2.2
        have hs1 : |s| ≤ 1 := by
          rw [abs_signedSin_eq]; exact (sinTilt_bounds q.angle).2.1.trans (div_le_one_of_le₀
            (by rw [← Real.sqrt_one]; exact Real.sqrt_le_sqrt (by norm_num)) (Real.sqrt_nonneg _))
        dsimp only [Fv, Grad]
        calc |-s * d0G (e (vec2 p.1 p.2)) + c * d1G (e (vec2 p.1 p.2))|
            ≤ |-s| * |d0G (e (vec2 p.1 p.2))| + |c| * |d1G (e (vec2 p.1 p.2))| := by
              simpa [abs_mul] using abs_add_le (-s * d0G (e (vec2 p.1 p.2))) (c * d1G (e (vec2 p.1 p.2)))
          _ ≤ 1 * |d0G (e (vec2 p.1 p.2))| + 1 * |d1G (e (vec2 p.1 p.2))| := by
              rw [abs_neg]; exact add_le_add (mul_le_mul_of_nonneg_right hs1 (abs_nonneg _)) (mul_le_mul_of_nonneg_right hc1 (abs_nonneg _))
          _ = _ := by ring
      -- Directional derivative of `G` along any line `t ↦ x0 + t • dir` via total differentiability of `C^1` functions
      have hline_deriv : ∀ (x0 dir : Fin 2 → ℝ) (t : ℝ),
          HasDerivAt (fun τ => fq (x0 + τ • dir)) (dir 0 * d0G (x0 + t • dir) + dir 1 * d1G (x0 + t • dir)) t := by
        intro x0 dir t
        let p := x0 + t • dir
        have hfn : (fun τ => fq (x0 + τ • dir)) = fun τ => fq (p + (τ - t) • dir) := by
          funext τ; congr 1; ext i; simp [p]; ring
        rw [hfn]
        have h0 : HasDerivAt (fun h : ℝ => fq (p + h • dir)) (dir 0 * d0G p + dir 1 * d1G p) 0 := by
          rw [hasDerivAt_iff_tendsto_slope_zero]
          have hder0 : HasDerivAt (fun h : ℝ => fq (p + (h * dir 0) • stdBasis2 0)) (dir 0 * d0G p) 0 := by
            have hd : HasDerivAt (fun s : ℝ => fq (p + s • stdBasis2 0)) (d0G p) (0 : ℝ) := (hG_d0 p).sub_const gq
            have hc := (show HasDerivAt (fun s : ℝ => fq (p + s • stdBasis2 0)) (d0G p) ((0 : ℝ) * dir 0) by
              simpa using hd).comp (0 : ℝ) ((hasDerivAt_id' (0 : ℝ)).mul_const (dir 0))
            simpa [Function.comp_def, mul_comm] using hc
          have hsplit : ∀ h : ℝ, h ≠ 0 →
              h⁻¹ • (fq (p + h • dir) - fq p) =
                (h⁻¹ • (fq (p + (h * dir 0) • stdBasis2 0) - fq p)) +
                (∫ u in (0 : ℝ)..1, dir 1 * d1G (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1)) := by
            intro h hh
            have hftc : fq (p + h • dir) - fq (p + (h * dir 0) • stdBasis2 0) =
                ∫ u in (0 : ℝ)..1, (h * dir 1) * d1G (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1) := by
              have hdu : ∀ u ∈ Set.uIcc (0 : ℝ) 1,
                  HasDerivAt (fun s : ℝ => fq (p + (h * dir 0) • stdBasis2 0 + (s * h * dir 1) • stdBasis2 1))
                    ((h * dir 1) * d1G (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1)) u := fun u _ => by
                refine hasDerivAt_shift_zero ?_
                have hd : HasDerivAt (fun s : ℝ => fq (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1 + s • stdBasis2 1))
                    (d1G (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1)) (0 : ℝ) := (hG_d1 _).sub_const gq
                have hc := (show HasDerivAt (fun s : ℝ => fq (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1 + s • stdBasis2 1))
                    (d1G (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1)) ((0 : ℝ) * (h * dir 1)) by
                  simpa using hd).comp (0 : ℝ) ((hasDerivAt_id' (0 : ℝ)).mul_const (h * dir 1))
                have hfn2 : (fun r : ℝ => fq (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1 + (r * (h * dir 1)) • stdBasis2 1)) =
                    fun r : ℝ => fq (p + (h * dir 0) • stdBasis2 0 + ((u + r) * h * dir 1) • stdBasis2 1) := by
                  funext r; congr 1; ext i; fin_cases i
                  · simp [stdBasis2]
                  · simp [stdBasis2]; ring
                have hc' : HasDerivAt (fun r : ℝ => fq (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1 + (r * (h * dir 1)) • stdBasis2 1))
                    ((h * dir 1) * d1G (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1)) (0 : ℝ) :=
                  hc.congr_deriv (by ring)
                rwa [hfn2] at hc'
              have hc_i : Continuous (fun u : ℝ => (h * dir 1) * d1G (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1)) :=
                continuous_const.mul (hd1G_c.comp (continuous_const.add (((continuous_id.mul continuous_const).mul continuous_const).smul continuous_const)))
              have hi := intervalIntegral.integral_eq_sub_of_hasDerivAt hdu (hc_i.intervalIntegrable 0 1)
              have he1 : p + (h * dir 0) • stdBasis2 0 + (1 * h * dir 1) • stdBasis2 1 = p + h • dir := by
                ext i; fin_cases i <;> simp [stdBasis2]
              have he0 : p + (h * dir 0) • stdBasis2 0 + (0 * h * dir 1) • stdBasis2 1 = p + (h * dir 0) • stdBasis2 0 := by
                ext i; fin_cases i <;> simp [stdBasis2]
              rw [he1, he0] at hi; exact hi.symm
            have hsc : h⁻¹ * (fq (p + h • dir) - fq (p + (h * dir 0) • stdBasis2 0)) =
                ∫ u in (0 : ℝ)..1, dir 1 * d1G (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1) := by
              rw [hftc, ← intervalIntegral.integral_const_mul]
              congr 1; funext u; field_simp [hh]
            simp only [smul_eq_mul]; linarith only [hsc, show h⁻¹ * (fq (p + h • dir) - fq p) =
              h⁻¹ * (fq (p + (h * dir 0) • stdBasis2 0) - fq p) + h⁻¹ * (fq (p + h • dir) - fq (p + (h * dir 0) • stdBasis2 0)) by ring]
          have hlim1 := hasDerivAt_iff_tendsto_slope_zero.mp hder0
          have hlim2 : Tendsto (fun h : ℝ => ∫ u in (0 : ℝ)..1, dir 1 * d1G (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1))
              (𝓝[≠] 0) (𝓝 (dir 1 * d1G p)) := by
            have hcont2 : Continuous (fun h : ℝ => ∫ u in (0 : ℝ)..1, dir 1 * d1G (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1)) := by
              obtain ⟨M, hM⟩ : ∃ M : ℝ, ∀ z, |d1G z| ≤ M := by
                have hK1 := isCompact_univ_pi fun _ : Fin 2 => isCompact_Icc (a := -(L + 1)) (b := L + 1)
                rcases (hK1.image hd1G_c.abs).bddAbove with ⟨M, hM⟩
                refine ⟨max M 0, fun z => ?_⟩
                by_cases hz : z ∈ symBox (L + 1)
                · exact (hM ⟨z, fun i _ => abs_le.mp (by fin_cases i; exact hz.1; exact hz.2), rfl⟩).trans (le_max_left _ _)
                · dsimp only [d1G]; rw [hreg.2.2.2.2 1 z hz, neg_zero, abs_zero]; exact le_max_right _ _
              have hdom2 := MeasureTheory.continuous_of_dominated (μ := volume.restrict (Set.Ioc (0 : ℝ) 1))
                (F := fun (h u : ℝ) => dir 1 * d1G (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1))
                (bound := fun _ => |dir 1| * M)
                (fun h => (continuous_const.mul (hd1G_c.comp (continuous_const.add (((continuous_id.mul continuous_const).mul continuous_const).smul continuous_const)))).aestronglyMeasurable)
                (fun h => Eventually.of_forall fun u => by rw [Real.norm_eq_abs, abs_mul]; exact mul_le_mul_of_nonneg_left (hM _) (abs_nonneg _))
                (integrableOn_const (by rw [Real.volume_Ioc]; exact ENNReal.ofReal_ne_top))
                (Eventually.of_forall fun u => continuous_const.mul (hd1G_c.comp
                  ((continuous_const.add ((continuous_id.mul continuous_const).smul continuous_const)).add
                    (((continuous_const.mul continuous_id).mul continuous_const).smul continuous_const))))
              have heq_i : (fun h : ℝ => ∫ u in (0 : ℝ)..1, dir 1 * d1G (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1)) =
                  fun h => ∫ u in Set.Ioc (0 : ℝ) 1, dir 1 * d1G (p + (h * dir 0) • stdBasis2 0 + (u * h * dir 1) • stdBasis2 1) :=
                funext fun h => intervalIntegral.integral_of_le zero_le_one
              rw [heq_i]; exact hdom2
            have hval0 : (∫ u in (0 : ℝ)..1, dir 1 * d1G (p + ((0 : ℝ) * dir 0) • stdBasis2 0 + (u * 0 * dir 1) • stdBasis2 1)) = dir 1 * d1G p := by
              simp
            exact (hcont2.continuousAt.tendsto.mono_left nhdsWithin_le_nhds).trans (by rw [hval0])
          refine (hlim1.add hlim2).congr' ?_
          filter_upwards [self_mem_nhdsWithin] with h hh
          simp only [zero_add, zero_mul, zero_smul, add_zero]
          exact (hsplit h hh).symm
        refine hasDerivAt_shift_zero ?_
        have hfn2 : (fun h : ℝ => fq (p + (t + h - t) • dir)) = fun h : ℝ => fq (p + h • dir) := by
          funext h; congr 1; ext i; simp [add_sub_cancel_left]
        rw [hfn2]; exact h0
      have hFu_deriv : ∀ v u, HasDerivAt (fun t => F (t, v)) (Fu (u, v)) u := fun v u => by
        have h := hline_deriv (q.center + vec2 (-s * v) (c * v)) (vec2 c s) u
        have hfn : (fun t => fq (q.center + vec2 (-s * v) (c * v) + t • vec2 c s)) = fun t => F (t, v) := by
          funext t; dsimp only [F]; rw [he_vec t v]; congr 1; ext i; fin_cases i <;> simp [vec2] <;> ring
        have hpt : q.center + vec2 (-s * v) (c * v) + u • vec2 c s = e (vec2 u v) := by
          rw [he_vec u v]; ext i; fin_cases i <;> simp [vec2] <;> ring
        rw [hfn, hpt] at h
        simpa [vec2, Fu] using h
      -- Pull back integral to `I0 × I0`
      let I0 : Set ℝ := Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)
      have hpre2 : fin2EquivProd ⁻¹' (I0 ×ˢ I0) = stdOpenSquare := by
        ext u; simp only [Set.mem_preimage, Set.mem_prod, I0, stdOpenSquare, Set.mem_pi, Set.mem_univ,
          forall_true_left, fin2EquivProd, MeasurableEquiv.finTwoArrow_apply]
        exact ⟨fun ⟨a, b⟩ i => by fin_cases i; exact a; exact b, fun h => ⟨h 0, h 1⟩⟩
      have hL_eq : ∫ x in q.openRegion, fq x * sawtoothh δ (x 0) =
          ∫ v in I0, ∫ u in (-(1 / 2 : ℝ))..(1 / 2), F (u, v) * sawtoothh δ (q.center 0 + c * u - s * v) := by
        have hch := he_mp.setIntegral_preimage_emb e.measurableEmbedding (fun x => fq x * sawtoothh δ (x 0)) q.openRegion
        rw [hpre_q] at hch; rw [← hch]
        have hcomp : (fun t : Fin 2 → ℝ => fq (e t) * sawtoothh δ ((e t) 0)) =
            (fun p : ℝ × ℝ => F p * sawtoothh δ (q.center 0 + c * p.1 - s * p.2)) ∘ fin2EquivProd := by
          funext t; simp only [Function.comp_apply, F, ← he_x0, vec2_fin2EquivProd]
        have hint2 : IntegrableOn (fun p : ℝ × ℝ => F p * sawtoothh δ (q.center 0 + c * p.1 - s * p.2)) (I0 ×ˢ I0) (volume.prod volume) := by
          rw [← Measure.volume_eq_prod]
          have h2 := (he_mp.integrableOn_comp_preimage e.measurableEmbedding (s := q.openRegion)).mpr hint_fq
          rw [hpre_q, ← hpre2] at h2
          exact (fin2EquivProd_measurePreserving.integrableOn_comp_preimage fin2EquivProd.measurableEmbedding
            (s := I0 ×ˢ I0)).mp (hcomp ▸ h2)
        have hch2 : ∫ t in stdOpenSquare, fq (e t) * sawtoothh δ ((e t) 0) =
            ∫ p in I0 ×ˢ I0, F p * sawtoothh δ (q.center 0 + c * p.1 - s * p.2) := by
          rw [← hpre2, ← fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
            (fun p : ℝ × ℝ => F p * sawtoothh δ (q.center 0 + c * p.1 - s * p.2)) (I0 ×ˢ I0)]
          refine setIntegral_congr_fun (fin2EquivProd.measurable (measurableSet_Ioo.prod measurableSet_Ioo)) fun t _ => ?_
          dsimp only [F]; rw [← he_x0, vec2_fin2EquivProd]
        rw [hch2, Measure.volume_eq_prod, setIntegral_prod_symm_real hint2]
        refine setIntegral_congr_fun measurableSet_Ioo fun v _ => ?_
        have hioo : volume.restrict I0 = volume.restrict (Set.Ioc (-(1 / 2 : ℝ)) (1 / 2)) :=
          Measure.restrict_congr_set Ioo_ae_eq_Ioc
        rw [hioo, ← intervalIntegral.integral_of_le (by norm_num : -(1 / 2 : ℝ) ≤ 1 / 2)]
      have hGrad_c : Continuous Grad := ((hd0G_c.abs).add (hd1G_c.abs)).comp he_cont
      have hGrad_eq : ∫ x in q.openRegion, (|d0G x| + |d1G x|) = ∫ v in I0, ∫ u in I0, Grad (u, v) := by
        have hch := he_mp.setIntegral_preimage_emb e.measurableEmbedding (fun x => |d0G x| + |d1G x|) q.openRegion
        rw [hpre_q] at hch; rw [← hch]
        have hch2 : ∫ t in stdOpenSquare, (|d0G (e t)| + |d1G (e t)|) = ∫ p in I0 ×ˢ I0, Grad p := by
          rw [← hpre2, ← fin2EquivProd_measurePreserving.setIntegral_preimage_emb fin2EquivProd.measurableEmbedding
            Grad (I0 ×ˢ I0)]
          refine setIntegral_congr_fun (fin2EquivProd.measurable (measurableSet_Ioo.prod measurableSet_Ioo)) fun t _ => ?_
          dsimp only [Grad]; rw [vec2_fin2EquivProd]
        rw [hch2, Measure.volume_eq_prod, setIntegral_prod_symm_real ((hGrad_c.continuousOn.integrableOn_compact
            (isCompact_Icc.prod isCompact_Icc)).mono_set (Set.prod_mono Set.Ioo_subset_Icc_self Set.Ioo_subset_Icc_self))]
      -- Per-slice 1D IBP bound for each `v ∈ I0`
      have hslice_ibp : ∀ v ∈ I0,
          ∫ u in (-(1 / 2 : ℝ))..(1 / 2), F (u, v) * sawtoothh δ (q.center 0 + c * u - s * v) ≤
            2 * (1 - δ) * (|F (1 / 2, v)| + |F (-(1 / 2), v)| + ∫ u in I0, Grad (u, v)) := by
        intro v _
        let sv : ℝ := q.center 0 - s * v
        have hlin : ∀ u, q.center 0 + c * u - s * v = c * u + sv := fun u => by dsimp only [sv]; ring
        simp_rw [hlin]
        let gv : ℝ → ℝ := fun t => F ((t - sv) / c, v)
        let gv' : ℝ → ℝ := fun t => c⁻¹ * Fu ((t - sv) / c, v)
        have hgv_d : ∀ t, HasDerivAt gv (gv' t) t := fun t => by
          have hd := (hFu_deriv v ((t - sv) / c)).comp t (((hasDerivAt_id' t).sub_const sv).div_const c)
          exact hd.congr_deriv (by dsimp only [gv']; ring)
        have hFu_c : Continuous (fun u => Fu (u, v)) :=
          (continuous_const.mul (hd0G_c.comp (he_cont.comp (continuous_id.prodMk continuous_const)))).add
            (continuous_const.mul (hd1G_c.comp (he_cont.comp (continuous_id.prodMk continuous_const))))
        have hgv'_c : Continuous gv' :=
          continuous_const.mul (hFu_c.comp ((continuous_id.sub continuous_const).div_const c))
        have hchg : ∫ u in (-(1 / 2 : ℝ))..(1 / 2), F (u, v) * sawtoothh δ (c * u + sv) =
            c⁻¹ * ∫ t in (sv - c / 2)..(sv + c / 2), gv t * sawtoothh δ t := by
          have h1 := intervalIntegral.integral_comp_mul_add (f := fun t => gv t * sawtoothh δ t)
            (a := -(1 / 2 : ℝ)) (b := 1 / 2) hc_pos.ne' sv
          have hsimp : ∀ u : ℝ, gv (c * u + sv) = F (u, v) := fun u => by
            dsimp only [gv]; congr 1; exact Prod.ext (by field_simp [hc_pos.ne']; ring) rfl
          simp_rw [hsimp] at h1
          rw [show c * (-(1 / 2 : ℝ)) + sv = sv - c / 2 by ring,
            show c * (1 / 2 : ℝ) + sv = sv + c / 2 by ring] at h1
          simpa [smul_eq_mul] using h1
        rw [hchg, sawtooth_ibp_1d hδ0 hδ1 (by linarith only [hc_pos]) hgv_d hgv'_c]
        have hgv_hi : gv (sv + c / 2) = F (1 / 2, v) := by
          dsimp only [gv]; congr 1; exact Prod.ext (by field_simp [hc_pos.ne']; ring) rfl
        have hgv_lo : gv (sv - c / 2) = F (-(1 / 2), v) := by
          dsimp only [gv]; congr 1; exact Prod.ext (by field_simp [hc_pos.ne']; ring) rfl
        rw [hgv_hi, hgv_lo]
        have h_term1 : F (1 / 2, v) * sawtoothH δ (sv + c / 2) ≤ (1 - δ) * |F (1 / 2, v)| := by
          have hH := hsp.1 (sv + c / 2)
          calc F (1 / 2, v) * sawtoothH δ (sv + c / 2) ≤ |F (1 / 2, v)| * (1 - δ) :=
                mul_le_mul (le_abs_self _) hH.2 hH.1 (abs_nonneg _)
            _ = (1 - δ) * |F (1 / 2, v)| := mul_comm _ _
        have h_term2 : -(F (-(1 / 2), v) * sawtoothH δ (sv - c / 2)) ≤ (1 - δ) * |F (-(1 / 2), v)| := by
          have hH := hsp.1 (sv - c / 2)
          calc -(F (-(1 / 2), v) * sawtoothH δ (sv - c / 2)) = (-F (-(1 / 2), v)) * sawtoothH δ (sv - c / 2) := by ring
            _ ≤ |F (-(1 / 2), v)| * (1 - δ) := mul_le_mul (neg_le_abs _) hH.2 hH.1 (abs_nonneg _)
            _ = (1 - δ) * |F (-(1 / 2), v)| := mul_comm _ _
        have h_term3 : -(∫ t in (sv - c / 2)..(sv + c / 2), gv' t * sawtoothH δ t) ≤ (1 - δ) * ∫ u in I0, Grad (u, v) := by
          have h3_1 : -(∫ t in (sv - c / 2)..(sv + c / 2), gv' t * sawtoothH δ t) ≤
              ∫ t in (sv - c / 2)..(sv + c / 2), (1 - δ) * |gv' t| := by
            rw [← intervalIntegral.integral_neg]
            refine intervalIntegral.integral_mono_on (by linarith only [hc_pos])
              ((hgv'_c.mul hsp.2.2.2.2.2.2).neg.intervalIntegrable _ _)
              ((continuous_const.mul hgv'_c.abs).intervalIntegrable _ _) fun t _ => ?_
            have hH := hsp.1 t
            calc -(gv' t * sawtoothH δ t) = (-gv' t) * sawtoothH δ t := by ring
              _ ≤ |gv' t| * (1 - δ) := mul_le_mul (neg_le_abs _) hH.2 hH.1 (abs_nonneg _)
              _ = (1 - δ) * |gv' t| := mul_comm _ _
          have h3_2 : ∫ t in (sv - c / 2)..(sv + c / 2), |gv' t| = ∫ u in (-(1 / 2 : ℝ))..(1 / 2), |Fu (u, v)| := by
            have hch2 := intervalIntegral.integral_comp_mul_add (f := fun t => |gv' t|)
              (a := -(1 / 2 : ℝ)) (b := 1 / 2) hc_pos.ne' sv
            have hsimp : ∀ u : ℝ, |gv' (c * u + sv)| = c⁻¹ * |Fu (u, v)| := fun u => by
              dsimp only [gv']; rw [abs_mul, abs_of_pos (inv_pos.mpr hc_pos)]
              have hu : (c * u + sv - sv) / c = u := by field_simp [hc_pos.ne']; ring
              rw [hu]
            simp_rw [hsimp, intervalIntegral.integral_const_mul] at hch2
            rw [show c * (-(1 / 2 : ℝ)) + sv = sv - c / 2 by ring,
              show c * (1 / 2 : ℝ) + sv = sv + c / 2 by ring, smul_eq_mul] at hch2
            have hne : c⁻¹ ≠ 0 := (inv_pos.mpr hc_pos).ne'
            exact mul_left_cancel₀ hne hch2.symm
          rw [intervalIntegral.integral_const_mul] at h3_1
          refine h3_1.trans (mul_le_mul_of_nonneg_left ?_ (by linarith only [hδ1]))
          have hioo : volume.restrict (Set.Ioc (-(1 / 2 : ℝ)) (1 / 2)) = volume.restrict I0 :=
            Measure.restrict_congr_set Ioo_ae_eq_Ioc.symm
          rw [h3_2, intervalIntegral.integral_of_le (by norm_num : -(1 / 2 : ℝ) ≤ 1 / 2), hioo]
          refine setIntegral_mono_on ((hFu_c.abs.continuousOn.integrableOn_compact isCompact_Icc).mono_set Set.Ioo_subset_Icc_self)
            ((hGrad_c.comp (continuous_id.prodMk continuous_const)).continuousOn.integrableOn_compact
              isCompact_Icc |>.mono_set Set.Ioo_subset_Icc_self) measurableSet_Ioo fun u _ => hFu_le (u, v)
        have hcinv : c⁻¹ ≤ 2 := by rw [inv_le_comm₀ hc_pos (by norm_num)]; linarith only [hc_ge]
        have hsum_nn : 0 ≤ (1 - δ) * (|F (1 / 2, v)| + |F (-(1 / 2), v)| + ∫ u in I0, Grad (u, v)) :=
          mul_nonneg (by linarith only [hδ1]) (add_nonneg (add_nonneg (abs_nonneg _) (abs_nonneg _))
            (setIntegral_nonneg measurableSet_Ioo fun _ _ => add_nonneg (abs_nonneg _) (abs_nonneg _)))
        have hbound_in : F (1 / 2, v) * sawtoothH δ (sv + c / 2) - F (-(1 / 2), v) * sawtoothH δ (sv - c / 2) -
            ∫ t in (sv - c / 2)..(sv + c / 2), gv' t * sawtoothH δ t ≤
            (1 - δ) * (|F (1 / 2, v)| + |F (-(1 / 2), v)| + ∫ u in I0, Grad (u, v)) := by
          linarith only [h_term1, h_term2, h_term3]
        calc c⁻¹ * _ ≤ c⁻¹ * ((1 - δ) * (|F (1 / 2, v)| + |F (-(1 / 2), v)| + ∫ u in I0, Grad (u, v))) :=
              mul_le_mul_of_nonneg_left hbound_in (inv_nonneg.mpr hc_pos.le)
          _ ≤ 2 * ((1 - δ) * (|F (1 / 2, v)| + |F (-(1 / 2), v)| + ∫ u in I0, Grad (u, v))) :=
              mul_le_mul_of_nonneg_right hcinv hsum_nn
          _ = _ := by ring
      -- Radial FTC + two 1D linear scalings bound `∫ v in I0, |F (±1/2, v)| ≤ 3 * ∫ v in I0, ∫ u in I0, Grad (u, v)`!
      have hbdry_side : ∀ (sgn : ℝ), |sgn| = 1 →
          ∫ v in I0, |F (sgn / 2, v)| ≤ 3 * ∫ v in I0, ∫ u in I0, Grad (u, v) := by
        intro sgn hsgn
        have hpt_rad : ∀ v ∈ I0, |F (sgn / 2, v)| ≤
            (1 / 5 : ℝ) * ∫ t in Set.Ioo (0 : ℝ) 1, Grad ((4 / 5 + t / 5) * (sgn / 2), (4 / 5 + t / 5) * v) := by
          intro v hv
          let x0 := e (vec2 ((4 / 5 : ℝ) * (sgn / 2)) ((4 / 5 : ℝ) * v))
          let dir := e (vec2 (sgn / 2) v) - x0
          have hseg : ∀ t : ℝ, x0 + t • dir = e (vec2 ((4 / 5 + t / 5) * (sgn / 2)) ((4 / 5 + t / 5) * v)) := fun t => by
            ext i; fin_cases i <;> simp [x0, dir, e, rigidEquiv_apply, vec2] <;> ring
          have hbase_in : x0 ∈ q.innerBox := by
            have hsymm_eq : (rigidEquiv q.center q.angle).symm x0 ∈
                Set.pi Set.univ fun _ : Fin 2 => Set.Icc (-(2 / 5 : ℝ)) (2 / 5) := by
              -- Use `canonLocal` symmetry: `|4/5 * sgn/2| = 2/5` and `|4/5 * v| < 2/5`!
              have hcl : x0 ∈ q.closedRegion := by
                have he0 : e (vec2 ((4 / 5 : ℝ) * (sgn / 2)) ((4 / 5 : ℝ) * v)) ∈ q.openRegion := by
                  rw [← Set.mem_preimage (f := e), hpre_q]
                  intro i _; fin_cases i
                  · change -(1 / 2 : ℝ) < 4 / 5 * (sgn / 2) ∧ 4 / 5 * (sgn / 2) < 1 / 2
                    rcases eq_or_eq_neg_of_abs_eq hsgn with rfl | rfl <;> norm_num
                  · change -(1 / 2 : ℝ) < 4 / 5 * v ∧ 4 / 5 * v < 1 / 2
                    exact ⟨by linarith only [hv.1], by linarith only [hv.2]⟩
                exact q.openRegion_subset_closedRegion he0
              -- Actually `q.innerBox` is defined with `q.angle` whereas `e` uses `signedTilt q.angle`!
              -- Since `C_4` permutes the two axes up to sign, `|u| ≤ 2/5 ∧ |v| ≤ 2/5` is invariant under `C_4`!
              have hperm := q.mem_regions_iff_canonLocal x0
              -- Even simpler: scale `x0 - q.center` by `5/4`, apply `mem_regions_iff_canonLocal` to `q.center + (5/4) • (x0 - q.center)`!
              let y0 : Fin 2 → ℝ := q.center + (5 / 4 : ℝ) • (x0 - q.center)
              have hy0_cl : y0 ∈ q.closedRegion := by
                rw [(q.mem_regions_iff_canonLocal y0).2]
                have hy0_eq : y0 = e (vec2 (sgn / 2) v) := by
                  dsimp only [y0, x0]; rw [he_vec, he_vec]; ext i; fin_cases i <;> simp [vec2] <;> ring
                rw [hy0_eq]
                have hcan0 : q.canonLocal (e (vec2 (sgn / 2) v)) 0 = sgn / 2 := by
                  unfold UnitSquare.canonLocal; rw [he_vec]; simp only [vec2_zero, vec2_one]
                  have hcs := cosTilt_sq_add_sinTilt_sq q.angle
                  have habs := abs_signedSin_eq q.angle
                  have hσ2 : signedSin q.angle ^ 2 = sinTilt q.angle ^ 2 := by rw [← sq_abs, habs]
                  dsimp only [c, s]
                  linear_combination (sgn / 2) * (by linarith only [hcs, hσ2] : cosTilt q.angle ^ 2 + signedSin q.angle ^ 2 - 1 = 0)
                have hcan1 : q.canonLocal (e (vec2 (sgn / 2) v)) 1 = v := by
                  unfold UnitSquare.canonLocal; rw [he_vec]; simp only [vec2_zero, vec2_one]
                  have hcs := cosTilt_sq_add_sinTilt_sq q.angle
                  have habs := abs_signedSin_eq q.angle
                  have hσ2 : signedSin q.angle ^ 2 = sinTilt q.angle ^ 2 := by rw [← sq_abs, habs]
                  dsimp only [c, s]
                  linear_combination v * (by linarith only [hcs, hσ2] : cosTilt q.angle ^ 2 + signedSin q.angle ^ 2 - 1 = 0)
                rw [hcan0, hcan1, abs_div, hsgn, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
                exact ⟨le_rfl, abs_le.mpr ⟨hv.1.le, hv.2.le⟩⟩
              have hpre_cl := q.preimage_closedRegion
              have hy0_std : (rigidEquiv q.center q.angle).symm y0 ∈ stdClosedSquare := by
                rw [← hpre_cl, Set.mem_preimage, (rigidEquiv q.center q.angle).apply_symm_apply]; exact hy0_cl
              intro i _
              have hlin_s : (rigidEquiv q.center q.angle).symm x0 i = (4 / 5 : ℝ) * (rigidEquiv q.center q.angle).symm y0 i := by
                rw [rigidEquiv_symm_apply, rigidEquiv_symm_apply]
                fin_cases i <;> simp only [y0, Pi.add_apply, Pi.smul_apply, Pi.sub_apply,
                  smul_eq_mul, add_sub_cancel_left, vec2, Fin.isValue] <;> split_ifs <;> ring
              rw [hlin_s]
              have hi := hy0_std i (Set.mem_univ i); exact ⟨by linarith only [hi.1], by linarith only [hi.2]⟩
            exact hsymm_eq
          have hdir_bd : ∀ i : Fin 2, |dir i| ≤ 1 / 5 := fun i => by
            have hnorm : normSq2 dir = (1 / 5 : ℝ) ^ 2 * ((sgn / 2) ^ 2 + v ^ 2) := by
              have h1 : dir = e (vec2 (sgn / 2) v) - e (vec2 ((4 / 5 : ℝ) * (sgn / 2)) ((4 / 5 : ℝ) * v)) := rfl
              rw [h1, rigidEquiv_preserves_normSq]; unfold normSq2; simp only [Pi.sub_apply, vec2_zero, vec2_one]; ring
            have hsq : dir i ^ 2 ≤ (1 / 5 : ℝ) ^ 2 := by
              have hsgn2 : sgn ^ 2 = 1 := by rw [← sq_abs, hsgn]; norm_num
              have hv2 : v ^ 2 < 1 / 4 := by
                have := abs_lt.mpr hv; rw [← sq_abs]; nlinarith only [this, abs_nonneg v]
              have htot : normSq2 dir ≤ (1 / 5 : ℝ) ^ 2 := by rw [hnorm]; nlinarith only [hsgn2, hv2]
              unfold normSq2 at htot; fin_cases i
              · change dir 0 ^ 2 ≤ (1 / 5 : ℝ) ^ 2; nlinarith only [htot, sq_nonneg (dir 1)]
              · change dir 1 ^ 2 ≤ (1 / 5 : ℝ) ^ 2; nlinarith only [htot, sq_nonneg (dir 0)]
            rw [← sq_abs] at hsq; nlinarith only [hsq, abs_nonneg (dir i)]
          have hftc := intervalIntegral.integral_eq_sub_of_hasDerivAt
            (fun t _ => hline_deriv x0 dir t)
            (((continuous_const.mul (hd0G_c.comp (continuous_const.add (continuous_id.smul continuous_const)))).add
              (continuous_const.mul (hd1G_c.comp (continuous_const.add (continuous_id.smul continuous_const))))).intervalIntegrable 0 1)
          have h0_eq : fq (x0 + (0 : ℝ) • dir) = 0 := by simp [hfq_zero x0 hbase_in]
          have h1_eq : fq (x0 + (1 : ℝ) • dir) = F (sgn / 2, v) := by
            rw [hseg 1]; dsimp only [F]; norm_num
          rw [h0_eq, h1_eq, sub_zero] at hftc
          rw [← hftc, intervalIntegral.integral_of_le zero_le_one, ← Measure.restrict_congr_set Ioo_ae_eq_Ioc]
          calc |∫ t in Set.Ioo (0 : ℝ) 1, (dir 0 * d0G (x0 + t • dir) + dir 1 * d1G (x0 + t • dir))|
              ≤ ∫ t in Set.Ioo (0 : ℝ) 1, |dir 0 * d0G (x0 + t • dir) + dir 1 * d1G (x0 + t • dir)| :=
                abs_integral_le_integral_abs
            _ ≤ ∫ t in Set.Ioo (0 : ℝ) 1, (1 / 5 : ℝ) * Grad ((4 / 5 + t / 5) * (sgn / 2), (4 / 5 + t / 5) * v) := by
                refine setIntegral_mono_on
                  ((((continuous_const.mul (hd0G_c.comp (continuous_const.add (continuous_id.smul continuous_const)))).add
                    (continuous_const.mul (hd1G_c.comp (continuous_const.add (continuous_id.smul continuous_const))))).abs).continuousOn.integrableOn_compact
                    isCompact_Icc |>.mono_set Set.Ioo_subset_Icc_self)
                  ((continuous_const.mul (hGrad_c.comp
                    (((continuous_const.add (continuous_id.div_const 5)).mul continuous_const).prodMk
                      ((continuous_const.add (continuous_id.div_const 5)).mul continuous_const)))).continuousOn.integrableOn_compact
                    isCompact_Icc |>.mono_set Set.Ioo_subset_Icc_self)
                  measurableSet_Ioo fun t _ => ?_
                rw [hseg t]; dsimp only [Grad]
                calc |dir 0 * d0G _ + dir 1 * d1G _|
                    ≤ |dir 0| * |d0G _| + |dir 1| * |d1G _| := by simpa [abs_mul] using abs_add_le (dir 0 * d0G _) (dir 1 * d1G _)
                  _ ≤ (1 / 5) * |d0G _| + (1 / 5) * |d1G _| :=
                      add_le_add (mul_le_mul_of_nonneg_right (hdir_bd 0) (abs_nonneg _))
                        (mul_le_mul_of_nonneg_right (hdir_bd 1) (abs_nonneg _))
                  _ = _ := by ring
            _ = _ := integral_const_mul _ _
        have hcomp_c : Continuous (fun p : ℝ × ℝ => Grad ((4 / 5 + p.1 / 5) * (sgn / 2), (4 / 5 + p.1 / 5) * p.2)) :=
          hGrad_c.comp (((continuous_const.add (continuous_fst.div_const 5)).mul continuous_const).prodMk
            ((continuous_const.add (continuous_fst.div_const 5)).mul continuous_snd))
        have hint_p : IntegrableOn (fun p : ℝ × ℝ => Grad ((4 / 5 + p.1 / 5) * (sgn / 2), (4 / 5 + p.1 / 5) * p.2))
            (Set.Ioo (0 : ℝ) 1 ×ˢ I0) (volume.prod volume) := by
          rw [← Measure.volume_eq_prod]
          exact (hcomp_c.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)).mono_set
            (Set.prod_mono Set.Ioo_subset_Icc_self Set.Ioo_subset_Icc_self)
        have hF_c : Continuous (fun v : ℝ => |F (sgn / 2, v)|) :=
          ((hG_c.sub continuous_const).comp (he_cont.comp (continuous_const.prodMk continuous_id))).abs
        have hint_p' : Integrable (fun p : ℝ × ℝ => Grad ((4 / 5 + p.1 / 5) * (sgn / 2), (4 / 5 + p.1 / 5) * p.2))
            ((volume.restrict (Set.Ioo (0 : ℝ) 1)).prod (volume.restrict I0)) := by
          rw [Measure.prod_restrict]; exact hint_p
        have h1 : ∫ v in I0, |F (sgn / 2, v)| ≤
            (1 / 5 : ℝ) * ∫ t in Set.Ioo (0 : ℝ) 1, ∫ v in I0, Grad ((4 / 5 + t / 5) * (sgn / 2), (4 / 5 + t / 5) * v) := by
          calc ∫ v in I0, |F (sgn / 2, v)|
              ≤ ∫ v in I0, (1 / 5 : ℝ) * ∫ t in Set.Ioo (0 : ℝ) 1, Grad ((4 / 5 + t / 5) * (sgn / 2), (4 / 5 + t / 5) * v) :=
                setIntegral_mono_on ((hF_c.continuousOn.integrableOn_compact isCompact_Icc).mono_set Set.Ioo_subset_Icc_self)
                  (hint_p'.integral_prod_right.const_mul _) measurableSet_Ioo hpt_rad
            _ = (1 / 5 : ℝ) * ∫ v in I0, ∫ t in Set.Ioo (0 : ℝ) 1, Grad ((4 / 5 + t / 5) * (sgn / 2), (4 / 5 + t / 5) * v) :=
                integral_const_mul _ _
            _ = (1 / 5 : ℝ) * ∫ t in Set.Ioo (0 : ℝ) 1, ∫ v in I0, Grad ((4 / 5 + t / 5) * (sgn / 2), (4 / 5 + t / 5) * v) := by
                congr 1; rw [← setIntegral_prod_symm_real hint_p, setIntegral_prod_real hint_p]
        -- 1D scaling in `v` for each `t ∈ (0, 1)`, then 1D scaling in `t`!
        have hscale_v : ∀ t ∈ Set.Ioo (0 : ℝ) 1,
            ∫ v in I0, Grad ((4 / 5 + t / 5) * (sgn / 2), (4 / 5 + t / 5) * v) ≤
              (5 / 4 : ℝ) * ∫ w in I0, Grad ((4 / 5 + t / 5) * (sgn / 2), w) := by
          intro t ht
          let lam : ℝ := 4 / 5 + t / 5
          have hlam_lo : 4 / 5 ≤ lam := by dsimp only [lam]; linarith only [ht.1]
          have hlam_hi : lam ≤ 1 := by dsimp only [lam]; linarith only [ht.2]
          have hlam_pos : 0 < lam := by linarith only [hlam_lo]
          have hioo : volume.restrict I0 = volume.restrict (Set.Ioc (-(1 / 2 : ℝ)) (1 / 2)) :=
            Measure.restrict_congr_set Ioo_ae_eq_Ioc
          rw [hioo, ← intervalIntegral.integral_of_le (by norm_num : -(1 / 2 : ℝ) ≤ 1 / 2)]
          have hch := intervalIntegral.integral_comp_mul_left (f := fun w => Grad (lam * (sgn / 2), w))
            (a := -(1 / 2 : ℝ)) (b := 1 / 2) hlam_pos.ne'
          simp only [smul_eq_mul] at hch
          rw [hch, intervalIntegral.integral_of_le (by nlinarith only [hlam_pos])]
          have hsub : Set.Ioc (lam * (-(1 / 2 : ℝ))) (lam * (1 / 2)) ⊆ Set.Ioc (-(1 / 2 : ℝ)) (1 / 2) := fun w hw =>
            ⟨by nlinarith only [hw.1, hlam_hi], by nlinarith only [hw.2, hlam_hi]⟩
          have hmono := setIntegral_mono_set (f := fun w => Grad (lam * (sgn / 2), w))
            ((hGrad_c.comp ((continuous_const (y := lam * (sgn / 2))).prodMk continuous_id)).continuousOn.integrableOn_compact (μ := volume) isCompact_Icc
              |>.mono_set Set.Ioc_subset_Icc_self)
            (Eventually.of_forall fun _ => add_nonneg (abs_nonneg _) (abs_nonneg _)) (Eventually.of_forall hsub)
          rw [← hioo] at hmono
          have hinv_le : lam⁻¹ ≤ 5 / 4 := by rw [inv_le_comm₀ hlam_pos (by norm_num)]; linarith only [hlam_lo]
          have hnn : 0 ≤ ∫ w in I0, Grad (lam * (sgn / 2), w) :=
            setIntegral_nonneg measurableSet_Ioo fun _ _ => add_nonneg (abs_nonneg _) (abs_nonneg _)
          calc lam⁻¹ * ∫ w in Set.Ioc (lam * (-(1 / 2 : ℝ))) (lam * (1 / 2)), Grad (lam * (sgn / 2), w)
              ≤ lam⁻¹ * ∫ w in I0, Grad (lam * (sgn / 2), w) := mul_le_mul_of_nonneg_left hmono (inv_nonneg.mpr hlam_pos.le)
            _ ≤ (5 / 4 : ℝ) * ∫ w in I0, Grad (lam * (sgn / 2), w) := mul_le_mul_of_nonneg_right hinv_le hnn
            _ = (5 / 4 : ℝ) * ∫ w in Set.Ioc (-(1 / 2 : ℝ)) (1 / 2), Grad ((4 / 5 + t / 5) * (sgn / 2), w) := by rw [hioo]
        have hGrad_int2 : IntegrableOn Grad (I0 ×ˢ I0) (volume.prod volume) := by
          rw [← Measure.volume_eq_prod]
          exact (hGrad_c.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)).mono_set
            (Set.prod_mono Set.Ioo_subset_Icc_self Set.Ioo_subset_Icc_self)
        have h2 : ∫ t in Set.Ioo (0 : ℝ) 1, ∫ v in I0, Grad ((4 / 5 + t / 5) * (sgn / 2), (4 / 5 + t / 5) * v) ≤
            (5 / 4 : ℝ) * (10 * ∫ u in I0, ∫ w in I0, Grad (u, w)) := by
          have hint_mw : IntegrableOn (fun t : ℝ => ∫ w in I0, Grad ((4 / 5 + t / 5) * (sgn / 2), w)) (Set.Ioo (0 : ℝ) 1) volume := by
            have hcomp_mw : IntegrableOn (fun p : ℝ × ℝ => Grad ((4 / 5 + p.1 / 5) * (sgn / 2), p.2))
                (Set.Ioo (0 : ℝ) 1 ×ˢ I0) (volume.prod volume) := by
              rw [← Measure.volume_eq_prod]
              exact ((hGrad_c.comp (((continuous_const.add (continuous_fst.div_const 5)).mul continuous_const).prodMk continuous_snd)).continuousOn.integrableOn_compact
                (isCompact_Icc.prod isCompact_Icc)).mono_set (Set.prod_mono Set.Ioo_subset_Icc_self Set.Ioo_subset_Icc_self)
            rw [IntegrableOn, ← Measure.prod_restrict] at hcomp_mw
            exact hcomp_mw.integral_prod_left
          have hstep1 : ∫ t in Set.Ioo (0 : ℝ) 1, ∫ v in I0, Grad ((4 / 5 + t / 5) * (sgn / 2), (4 / 5 + t / 5) * v) ≤
              (5 / 4 : ℝ) * ∫ t in Set.Ioo (0 : ℝ) 1, ∫ w in I0, Grad ((4 / 5 + t / 5) * (sgn / 2), w) := by
            rw [← integral_const_mul]
            exact setIntegral_mono_on hint_p'.integral_prod_left (hint_mw.const_mul _) measurableSet_Ioo hscale_v
          refine hstep1.trans (mul_le_mul_of_nonneg_left ?_ (by norm_num))
          -- Change variables `u = (sgn / 10) * t + (2 * sgn / 5)` (slope `±1/10`, interval inside `I0 = (-1/2, 1/2)`)
          have hsgn_ne : sgn / 10 ≠ 0 := by
            rcases eq_or_eq_neg_of_abs_eq hsgn with rfl | rfl <;> norm_num
          have hlin_u : ∀ t : ℝ, (4 / 5 + t / 5) * (sgn / 2) = (sgn / 10) * t + (2 * sgn / 5) := fun t => by ring
          simp_rw [hlin_u]
          have hioo01 : volume.restrict (Set.Ioo (0 : ℝ) 1) = volume.restrict (Set.Ioc (0 : ℝ) 1) :=
            Measure.restrict_congr_set Ioo_ae_eq_Ioc
          rw [hioo01, ← intervalIntegral.integral_of_le zero_le_one]
          have hch_t := intervalIntegral.integral_comp_mul_add (f := fun u => ∫ w in I0, Grad (u, w))
            (a := (0 : ℝ)) (b := 1) hsgn_ne (2 * sgn / 5)
          simp only [smul_eq_mul] at hch_t
          rw [hch_t]
          have hGrad_ioc : IntegrableOn (fun u => ∫ w in I0, Grad (u, w)) (Set.Ioc (-(1 / 2 : ℝ)) (1 / 2)) volume := by
            have h1 : IntegrableOn Grad (Set.Ioc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ I0) (volume.prod volume) := by
              rw [← Measure.volume_eq_prod]
              exact (hGrad_c.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)).mono_set
                (Set.prod_mono Set.Ioc_subset_Icc_self Set.Ioo_subset_Icc_self)
            rw [IntegrableOn, ← Measure.prod_restrict] at h1
            exact h1.integral_prod_left
          have hioo_half : volume.restrict (Set.Ioc (-(1 / 2 : ℝ)) (1 / 2)) = volume.restrict I0 :=
            Measure.restrict_congr_set Ioo_ae_eq_Ioc.symm
          rcases eq_or_eq_neg_of_abs_eq hsgn with rfl | rfl
          · norm_num
            rw [intervalIntegral.integral_of_le (by norm_num : (2 / 5 : ℝ) ≤ 1 / 2)]
            have hsub : Set.Ioc (2 / 5 : ℝ) (1 / 2) ⊆ Set.Ioc (-(1 / 2 : ℝ)) (1 / 2) := fun u hu => ⟨by linarith only [hu.1], hu.2⟩
            have hmono := setIntegral_mono_set hGrad_ioc
              (Eventually.of_forall fun _ => setIntegral_nonneg measurableSet_Ioo fun _ _ => add_nonneg (abs_nonneg _) (abs_nonneg _))
              (Eventually.of_forall hsub)
            rw [hioo_half] at hmono
            linarith only [hmono]
          · norm_num
            rw [intervalIntegral.integral_symm, mul_neg, neg_neg, intervalIntegral.integral_of_le (by norm_num : -(1 / 2 : ℝ) ≤ -(2 / 5))]
            have hsub : Set.Ioc (-(1 / 2 : ℝ)) (-(2 / 5)) ⊆ Set.Ioc (-(1 / 2 : ℝ)) (1 / 2) := fun u hu => ⟨hu.1, by linarith only [hu.2]⟩
            have hmono := setIntegral_mono_set hGrad_ioc
              (Eventually.of_forall fun _ => setIntegral_nonneg measurableSet_Ioo fun _ _ => add_nonneg (abs_nonneg _) (abs_nonneg _))
              (Eventually.of_forall hsub)
            rw [hioo_half] at hmono
            linarith only [hmono]
        have hswap : ∫ u in I0, ∫ w in I0, Grad (u, w) = ∫ v in I0, ∫ u in I0, Grad (u, v) := by
          rw [← setIntegral_prod_real hGrad_int2, setIntegral_prod_symm_real hGrad_int2]
        have hnn : 0 ≤ ∫ v in I0, ∫ u in I0, Grad (u, v) :=
          setIntegral_nonneg measurableSet_Ioo fun _ _ => setIntegral_nonneg measurableSet_Ioo fun _ _ => add_nonneg (abs_nonneg _) (abs_nonneg _)
        rw [hswap] at h2; nlinarith only [h1, h2, hnn]
      rw [hL_eq, hGrad_eq]
      have hF_c1 : Continuous (fun v : ℝ => |F (1 / 2, v)|) :=
        ((hG_c.sub continuous_const).comp (he_cont.comp (continuous_const.prodMk continuous_id))).abs
      have hF_c2 : Continuous (fun v : ℝ => |F (-(1 / 2), v)|) :=
        ((hG_c.sub continuous_const).comp (he_cont.comp (continuous_const.prodMk continuous_id))).abs
      have hint_L : IntegrableOn (fun v => ∫ u in (-(1 / 2 : ℝ))..(1 / 2), F (u, v) * sawtoothh δ (q.center 0 + c * u - s * v)) I0 volume := by
        have hcomp : (fun t : Fin 2 → ℝ => fq (e t) * sawtoothh δ ((e t) 0)) =
            (fun p : ℝ × ℝ => F p * sawtoothh δ (q.center 0 + c * p.1 - s * p.2)) ∘ fin2EquivProd := by
          funext t; simp only [Function.comp_apply, F, ← he_x0, vec2_fin2EquivProd]
        have h2 := (he_mp.integrableOn_comp_preimage e.measurableEmbedding (s := q.openRegion)).mpr hint_fq
        rw [hpre_q, ← hpre2] at h2
        have h3 : IntegrableOn (fun p : ℝ × ℝ => F p * sawtoothh δ (q.center 0 + c * p.1 - s * p.2)) (I0 ×ˢ I0) (volume.prod volume) := by
          rw [← Measure.volume_eq_prod]
          exact (fin2EquivProd_measurePreserving.integrableOn_comp_preimage fin2EquivProd.measurableEmbedding (s := I0 ×ˢ I0)).mp (hcomp ▸ h2)
        rw [IntegrableOn, ← Measure.prod_restrict] at h3
        have h3' : IntegrableOn (fun v => ∫ u in I0, F (u, v) * sawtoothh δ (q.center 0 + c * u - s * v)) I0 volume :=
          h3.integral_prod_right
        refine h3'.congr_fun (fun v _ => ?_) measurableSet_Ioo
        have hioo : volume.restrict I0 = volume.restrict (Set.Ioc (-(1 / 2 : ℝ)) (1 / 2)) :=
          Measure.restrict_congr_set (Ioo_ae_eq_Ioc (μ := (volume : Measure ℝ)))
        dsimp only; rw [hioo, ← intervalIntegral.integral_of_le (by norm_num : -(1 / 2 : ℝ) ≤ 1 / 2)]
      have hGrad_int2 : IntegrableOn Grad (I0 ×ˢ I0) (volume.prod volume) := by
        rw [← Measure.volume_eq_prod]
        exact (hGrad_c.continuousOn.integrableOn_compact (isCompact_Icc.prod isCompact_Icc)).mono_set
          (Set.prod_mono Set.Ioo_subset_Icc_self Set.Ioo_subset_Icc_self)
      have hint_R1 : IntegrableOn (fun v => |F (1 / 2, v)|) I0 volume :=
        (hF_c1.continuousOn.integrableOn_compact isCompact_Icc).mono_set Set.Ioo_subset_Icc_self
      have hint_R2 : IntegrableOn (fun v => |F (-(1 / 2), v)|) I0 volume :=
        (hF_c2.continuousOn.integrableOn_compact isCompact_Icc).mono_set Set.Ioo_subset_Icc_self
      have hint_R3 : IntegrableOn (fun v => ∫ u in I0, Grad (u, v)) I0 volume := by
        rw [IntegrableOn, ← Measure.prod_restrict] at hGrad_int2
        exact hGrad_int2.integral_prod_right
      have hmon := setIntegral_mono_on hint_L (((hint_R1.add hint_R2).add hint_R3).const_mul _) measurableSet_Ioo hslice_ibp
      simp only [Pi.add_apply] at hmon
      rw [integral_const_mul,
        integral_add (show IntegrableOn (fun v => |F (1 / 2, v)| + |F (-(1 / 2), v)|) I0 volume from hint_R1.add hint_R2) hint_R3,
        integral_add hint_R1 hint_R2] at hmon
      have hb1 := hbdry_side 1 (by norm_num)
      have hb2 := hbdry_side (-1) (by norm_num)
      norm_num at hb1 hb2
      nlinarith only [hmon, hb1, hb2, hδ1]
    rw [hsplit_q]; linarith only [hconst_bd, hcollar_bd]
  -- Sum over all `q ∈ P.squares` and compare `hI_low` with `hI_split`
  have hsum_bd : ∑ q ∈ P.squares, ∫ x in q.openRegion, G x * sawtoothh δ (x 0) ≤
      ((1 - δ) / δ) * (∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ), (unsignedTilt q.angle) ^ 2) +
      14 * (1 - δ) * ((∫ x, |d0G x|) + (∫ x, |d1G x|)) := by
    have h1 := Finset.sum_le_sum hsq_bd
    rw [Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum, ← Finset.sum_filter] at h1
    have hsum_grad : ∑ q ∈ P.squares, ∫ x in q.openRegion, (|d0G x| + |d1G x|) ≤ (∫ x, |d0G x|) + (∫ x, |d1G x|) := by
      have hi0 : Integrable (fun x => |d0G x|) volume := hg0.2.1.neg.abs
      have hi1 : Integrable (fun x => |d1G x|) volume := hg1.2.1.neg.abs
      have hint_sum : Integrable (fun x => |d0G x| + |d1G x|) volume := hi0.add hi1
      rw [← integral_biUnion_finset P.squares (fun q _ => q.openRegion_measurableSet) P.pairwiseDisjoint
        (fun q _ => hint_sum.integrableOn)]
      exact (setIntegral_le_integral hint_sum (Eventually.of_forall fun _ => add_nonneg (abs_nonneg _) (abs_nonneg _))).trans_eq
        (integral_add hi0 hi1)
    nlinarith only [h1, hsum_grad, hδ1]
  have hd0_le : ∫ x, |d0G x| ≤ C_con * (D / τ) := by
    have h := hg0.2.2
    have heq : (fun x => |d0G x|) = fun x => |smoothTileField_d1 P w 0 x| := funext fun x => abs_neg _
    rw [heq]; calc ∫ x, |smoothTileField_d1 P w 0 x| ≤ C_con * (1 / τ) * D := h
      _ = C_con * (D / τ) := by ring
  have hd1_le : ∫ x, |d1G x| ≤ C_con * (D / τ) := by
    have h := hg1.2.2
    have heq : (fun x => |d1G x|) = fun x => |smoothTileField_d1 P w 1 x| := funext fun x => abs_neg _
    rw [heq]; calc ∫ x, |smoothTileField_d1 P w 1 x| ≤ C_con * (1 / τ) * D := h
      _ = C_con * (D / τ) := by ring
  have hcomb : (1 - δ) * L ≤ D + 30 * (1 - δ) * C_con * (D / τ) +
      ((1 - δ) / δ) * ∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ), (unsignedTilt q.angle) ^ 2 := by
    nlinarith only [hI_low, hI_split, hV_bd, hsum_bd, hd0_le, hd1_le, hδ1]
  have h1d : 1 / 2 ≤ 1 - δ := by linarith only [hδ1]
  have h1d_pos : 0 < 1 - δ := by linarith only [h1d]
  have hdiv := div_le_div_of_nonneg_right hcomb h1d_pos.le
  rw [mul_div_cancel_left₀ _ h1d_pos.ne'] at hdiv
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  have hD2 : D / (1 - δ) ≤ 2 * D := by rw [div_le_iff₀ h1d_pos]; nlinarith only [hD_nn, h1d]
  have hterm2 : 30 * (1 - δ) * C_con * (D / τ) / (1 - δ) ≤ C_AS * (D / τ) := by
    rw [show 30 * (1 - δ) * C_con * (D / τ) / (1 - δ) = 30 * C_con * (D / τ) by field_simp [h1d_pos.ne']]
    unfold C_AS; nlinarith only [C_con_pos, div_nonneg hD_nn hτ0.le]
  have hterm3 : ((1 - δ) / δ) * (∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ), (unsignedTilt q.angle) ^ 2) / (1 - δ) =
      (1 / δ) * ∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ), (unsignedTilt q.angle) ^ 2 := by
    field_simp [h1d_pos.ne', hδ0.ne']
  rw [add_div, add_div, hterm3] at hdiv
  linarith only [hdiv, hD2, hterm2]

/-- **Projection Surplus Inequality (`projection_surplus_ineq`)**: setting `τ := 4 * C_AS * D / L`,
whenever `τ ≤ 1 / 20`, we have `(3 / 4) * L * δ ≤ D + ∑_{unsignedTilt ≤ 2 τ} (unsignedTilt)^2`. -/
theorem projection_surplus_ineq {k : ℕ} (hk : 2 ≤ k) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (P : Packing ((k : ℝ) - δ))
    (hD_pos : 0 < wastedArea P)
    (hτ1 : 4 * C_AS * wastedArea P / ((k : ℝ) - δ) ≤ 1 / 20) :
    let L := (k : ℝ) - δ
    let D := wastedArea P
    let τ := 4 * C_AS * D / L
    (3 / 4 : ℝ) * L * δ ≤ D +
      ∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ),
        (unsignedTilt q.angle) ^ 2 := by
  intro L D τ
  have hkR : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hL_pos : 0 < L := by dsimp only [L]; linarith only [hkR, hδ1]
  have hτ0 : 0 < τ := div_pos (mul_pos (mul_pos (by norm_num) C_AS_pos) hD_pos) hL_pos
  have hraw := projection_surplus_raw hk hδ0 hδ1 hτ0 hτ1 P
  dsimp only at hraw
  have hD_ne : D ≠ 0 := hD_pos.ne'
  have hcancel : C_AS * (D / τ) = L / 4 := by
    dsimp only [τ]; field_simp [C_AS_pos.ne', hD_ne, hL_pos.ne']
  change L ≤ 2 * D + C_AS * (D / τ) + _ at hraw
  rw [hcancel] at hraw
  have hmul := mul_le_mul_of_nonneg_left hraw hδ0.le
  have hsum_c : δ * (1 / δ * ∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ), (unsignedTilt q.angle) ^ 2) =
      ∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ), (unsignedTilt q.angle) ^ 2 := by
    rw [← mul_assoc, mul_one_div_cancel hδ0.ne', one_mul]
  rw [mul_add, mul_add, hsum_c] at hmul
  have h2d : δ * (2 * D) ≤ D := by nlinarith only [hδ1, hD_pos]
  linarith only [hmul, h2d]

/-- Explicit uniform waste floor constant `c_floor`. -/
def c_floor : ℝ := min (1 / 2) (min (3 / (160 * C_AS)) (min (1 / 16) (1 / (32 * C_sob + 1))))

theorem c_floor_pos : 0 < c_floor := by
  unfold c_floor
  have h1 := C_AS_pos; have h2 := C_sob_pos
  exact lt_min (by norm_num) (lt_min (by positivity) (lt_min (by norm_num) (by positivity)))

/-- **Uniform Wasted-Area Floor (`wastedArea_pos_floor`)**: for every `k ≥ 2`, `δ ∈ (0, 1/2]`,
and packing `P : Packing (k - δ)`, `c_floor ≤ wastedArea P`. -/
theorem wastedArea_pos_floor {k : ℕ} (hk : 2 ≤ k) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (P : Packing ((k : ℝ) - δ)) : c_floor ≤ wastedArea P := by
  let L : ℝ := (k : ℝ) - δ
  let D : ℝ := wastedArea P
  have hkR : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hL_ge : (3 / 2 : ℝ) ≤ L := by dsimp only [L]; linarith only [hkR, hδ1]
  have hL_pos : 0 < L := by linarith only [hL_ge]
  have hD_nn : 0 ≤ D := wastedArea_nonneg P
  -- Case 1: `δ ≤ 1 / (4 * k)` — integer cardinality forces `|P.squares| ≤ k^2 - 1`
  by_cases htiny : δ ≤ 1 / (4 * (k : ℝ))
  · have hL2_lt : L ^ 2 < (k : ℝ) ^ 2 := by dsimp only [L]; nlinarith only [hkR, hδ0, hδ1]
    have hcard_lt : (P.squares.card : ℝ) < (k : ℝ) ^ 2 := by
      have : (P.squares.card : ℝ) ≤ L ^ 2 := by unfold D wastedArea at hD_nn; linarith only [hD_nn]
      linarith only [this, hL2_lt]
    have hcard_nat : P.squares.card < k ^ 2 := by exact_mod_cast hcard_lt
    have hcard_le : (P.squares.card : ℝ) ≤ (k : ℝ) ^ 2 - 1 := by
      have h1 : P.squares.card + 1 ≤ k ^ 2 := hcard_nat
      have h2 : (P.squares.card : ℝ) + 1 ≤ (k : ℝ) ^ 2 := by exact_mod_cast h1
      linarith only [h2]
    have hL2_gt : (k : ℝ) ^ 2 - 1 / 2 ≤ L ^ 2 := by
      have hkδ : 2 * (k : ℝ) * δ ≤ 1 / 2 := by
        have := mul_le_mul_of_nonneg_left htiny (by positivity : (0 : ℝ) ≤ 2 * (k : ℝ))
        have hcalc : 2 * (k : ℝ) * (1 / (4 * (k : ℝ))) = 1 / 2 := by field_simp [(by linarith only [hkR] : (k : ℝ) ≠ 0)]; ring
        linarith only [this, hcalc]
      dsimp only [L]; nlinarith only [hkδ, sq_nonneg δ]
    have hD_half : 1 / 2 ≤ D := by unfold D wastedArea; linarith only [hcard_le, hL2_gt]
    exact (min_le_left _ _).trans hD_half
  -- Case 2: `δ > 1 / (4 * k)`
  push Not at htiny
  have hD_pos : 0 < D := by
    by_contra h0; push Not at h0
    have hD0 : D = 0 := le_antisymm h0 hD_nn
    -- If `D = 0`, then `L^2 = P.squares.card ∈ ℕ`, but `(k - 1)^2 < L^2 < k^2` fails only if `L^2 = m` — wait, use `projection_surplus_raw` with `τ = 1/20`!
    have hraw := projection_surplus_raw hk hδ0 hδ1 (by norm_num : (0 : ℝ) < 1 / 20) le_rfl P
    have hsob := tilt_energy_bound hL_pos P
    rw [show wastedArea P = 0 from hD0] at hraw hsob
    have hsin0 : ∀ q ∈ P.squares, sinTilt q.angle = 0 := fun q hq => by
      have h1 : (sinTilt q.angle) ^ 2 ≤ ∑ q' ∈ P.squares, (sinTilt q'.angle) ^ 2 :=
        Finset.single_le_sum (f := fun q' : UnitSquare => (sinTilt q'.angle) ^ 2) (fun _ _ => sq_nonneg _) hq
      have h2 : (sinTilt q.angle) ^ 2 ≤ 0 := by linarith only [h1, hsob]
      nlinarith only [h2, sq_nonneg (sinTilt q.angle)]
    have hθ0 : ∀ q ∈ P.squares, unsignedTilt q.angle = 0 := fun q hq => by
      have hb := unsignedTilt_bounds q.angle
      have h1 := hb.2.2.2.2.2; rw [hsin0 q hq, mul_zero] at h1
      linarith only [hb.1, h1]
    have hsum0 : ∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * (1 / 20 : ℝ)), (unsignedTilt q.angle) ^ 2 = 0 :=
      Finset.sum_eq_zero fun q hq => by rw [hθ0 q (Finset.mem_filter.mp hq).1, zero_pow (by norm_num)]
    rw [hsum0] at hraw; norm_num at hraw; linarith only [hraw, hL_pos]
  let τ := 4 * C_AS * D / L
  by_cases hτ_big : (1 / 20 : ℝ) < τ
  · have hD_big : 3 / (160 * C_AS) ≤ D := by
      have h1 : (1 / 20 : ℝ) * L < 4 * C_AS * D := (lt_div_iff₀ hL_pos).mp hτ_big
      rw [div_le_iff₀ (mul_pos (by norm_num) C_AS_pos)]
      nlinarith only [h1, hL_ge, C_AS_pos]
    exact ((min_le_right _ _).trans (min_le_left _ _)).trans hD_big
  · push Not at hτ_big
    have hps := projection_surplus_ineq hk hδ0 hδ1 P hD_pos hτ_big
    have hsob := tilt_energy_bound hL_pos P
    have hθ_sin : ∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ), (unsignedTilt q.angle) ^ 2 ≤
        4 * ∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 := by
      calc ∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ), (unsignedTilt q.angle) ^ 2
          ≤ ∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ), 4 * (sinTilt q.angle) ^ 2 :=
            Finset.sum_le_sum fun q _ => by
              have hb := unsignedTilt_bounds q.angle
              have hpi : Real.pi < 4 := lt_trans Real.pi_lt_d4 (by norm_num)
              have hle : unsignedTilt q.angle ≤ 2 * sinTilt q.angle := by nlinarith only [hb.2.2.2.2.2, hpi, (sinTilt_bounds q.angle).1]
              nlinarith only [hb.1, hle]
        _ = 4 * ∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ), (sinTilt q.angle) ^ 2 := by rw [Finset.mul_sum]
        _ ≤ 4 * ∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 :=
            mul_le_mul_of_nonneg_left (Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _) fun _ _ _ => sq_nonneg _) (by norm_num)
    have hLδ_ge : (9 / 64 : ℝ) ≤ (3 / 4 : ℝ) * L * δ := by
      have hL_k : (3 / 4 : ℝ) * (k : ℝ) ≤ L := by dsimp only [L]; linarith only [hkR, hδ1]
      have hk_pos : (0 : ℝ) < (k : ℝ) := by linarith only [hkR]
      have h1 : (1 / 4 : ℝ) < (k : ℝ) * δ := by
        have := mul_lt_mul_of_pos_left htiny hk_pos
        rwa [show (k : ℝ) * (1 / (4 * (k : ℝ))) = 1 / 4 by field_simp [hk_pos.ne']] at this
      nlinarith only [hL_k, h1, hδ0]
    have hquad : (9 / 64 : ℝ) ≤ D + 4 * C_sob * D ^ 2 := by linarith only [hLδ_ge, hps, hθ_sin, hsob]
    by_contra hlt; push Not at hlt
    have hD1 : D < 1 / 16 := hlt.trans_le ((min_le_right _ _).trans ((min_le_right _ _).trans (min_le_left _ _)))
    have hD2 : D < 1 / (32 * C_sob + 1) := hlt.trans_le ((min_le_right _ _).trans ((min_le_right _ _).trans (min_le_right _ _)))
    have hprod : 4 * C_sob * D ^ 2 ≤ (1 / 16 : ℝ) := by
      have h1 : D * (32 * C_sob + 1) < 1 := (lt_div_iff₀ (by have := C_sob_pos; positivity)).mp hD2
      nlinarith only [h1, hD1, hD_nn, C_sob_pos]
    linarith only [hquad, hD1, hprod]

end SquarePacking
