module

public import SquarePacking.Transport.PhaseTrace
import Mathlib.MeasureTheory.Integral.DivergenceTheorem
import Mathlib.Analysis.Complex.RealDeriv

/-! # Integrating phase along a trajectory

On a surviving path the forward coordinate of each square is strictly
increasing, so its two end levels contribute at most two exceptional times.
The fundamental theorem of calculus then integrates the local phase errors,
with any continuous predicted rate, across tiles and gaps.
-/

@[expose] public section
noncomputable section

open Set Filter MeasureTheory
open scoped Topology ENNReal

namespace SquarePacking

private theorem hasDerivAt_gridPhase {f : ℝ → ℝ} {s v : ℝ} (hf : HasDerivAt f v s) :
    HasDerivAt (fun u => gridPhase (f u))
      (gridPhase (f s) * ((2 * Real.pi * v : ℝ) * Complex.I)) s := by
  simpa only [gridPhase, Circle.coe_exp] using
    ((((hf.const_mul (2 * Real.pi)).ofReal_comp).mul_const Complex.I).cexp)

private theorem phase_rate {z : ℝ → ℂ} {f : ℝ → ℝ} {s v : ℝ} (hf : HasDerivAt f v s)
    (he : z =ᶠ[𝓝 s] fun t => gridPhase (f t)) :
    DifferentiableAt ℝ z s ∧ ‖deriv z s‖ₑ = ENNReal.ofReal (2 * Real.pi) * ENNReal.ofReal |v| := by
  have hz := (hasDerivAt_gridPhase hf).congr_of_eventuallyEq he
  refine ⟨hz.differentiableAt, ?_⟩
  rw [hz.deriv, ← ofReal_norm]
  simp only [norm_mul, norm_gridPhase, Complex.norm_real, Real.norm_eq_abs, Complex.norm_I,
    mul_one, one_mul, abs_of_nonneg (by positivity : 0 ≤ (2 : ℝ)),
    abs_of_pos Real.pi_pos, ENNReal.ofReal_mul (by positivity : 0 ≤ 2 * Real.pi)]

private theorem increment_le_of_countable {z : ℝ → ℂ} (hc : Continuous z) {B : Set ℝ}
    (hB : B.Countable) {W : ℝ → ℝ≥0∞}
    (h : ∀ s ∉ B, DifferentiableAt ℝ z s ∧ ‖deriv z s‖ₑ ≤ W s)
    {a c : ℝ} (hac : a ≤ c) : ‖z c - z a‖ₑ ≤ ∫⁻ s in Ioc a c, W s := by
  by_cases ht : (∫⁻ s in Ioc a c, W s) = ⊤
  · simp [ht]
  have hae : ∀ᵐ s ∂volume, s ∉ B := compl_mem_ae_iff.mpr (hB.measure_zero volume)
  have hle : (∫⁻ s in Ioc a c, ‖deriv z s‖ₑ) ≤ ∫⁻ s in Ioc a c, W s :=
    lintegral_mono_ae (ae_restrict_of_ae (hae.mono fun s hs => (h s hs).2))
  have hi : IntervalIntegrable (deriv z) volume a c :=
    (intervalIntegrable_iff_integrableOn_Ioc_of_le hac).mpr
      ⟨aestronglyMeasurable_deriv _ _, hle.trans_lt (lt_top_iff_ne_top.mpr ht)⟩
  rw [← integral_eq_of_hasDerivAt_off_countable_of_le z (deriv z) hac hB hc.continuousOn
    (fun s hs => (h s hs.2).1.hasDerivAt) hi, intervalIntegral.integral_of_le hac]
  exact (eNorm_integral_le_lintegral_eNorm _).trans hle

namespace TransverseFlow

variable {b : Point → ℝ} {t₀ : ℝ} (F : TransverseFlow b t₀)

/-- Integrate a bound on the discrepancy from the predicted rate, including partial
first and last tile crossings. The resulting phase comparison holds at every endpoint. -/
theorem phase_increment_le {ι : Type*} {tile : ι → UnitSquare}
    (hd : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile)
    {d : TransportDirection} {τ l : ℝ} (hl : l ∈ F.survivingLabels d tile τ)
    (hv : ∀ p, ‖b p‖ ≤ 1 / 2)
    (hsmall : ∀ s i, F.sectionPath l s ∈ (d.sectionTile (tile i)).openTile →
      (tile i).inclination ≤ slopeCutoffAngle)
    {v : ℝ → ℝ} (hpred : Continuous v) {W : ℝ → ℝ≥0∞}
    (hgap : ∀ s, (∀ i, F.sectionPath l s ∉ (d.sectionTile (tile i)).closedTile) →
      ENNReal.ofReal |1 - v s| ≤ W s)
    (htile : ∀ s i, F.sectionPath l s ∈ (d.sectionTile (tile i)).openTile →
      let θ := (d.sectionTile (tile i)).angle
      ENNReal.ofReal |1 - Real.cos θ - (-b (F.sectionPath l s)) * Real.sin θ - v s| ≤ W s)
    {a c : ℝ} (hac : a ≤ c) :
    ‖d.phase tile (F.sectionPath l c) -
      d.phase tile (F.sectionPath l a) * gridPhase (∫ t in a..c, v t)‖ₑ ≤
        ENNReal.ofReal (2 * Real.pi) * ∫⁻ t in Ioc a c, W t := by
  classical
  let : Countable ι := countable_tiles tile hd
  let path := F.sectionPath l
  let q := d.sectionTile ∘ tile
  let V (s : ℝ) := ∫ u in a..s, v u
  have hV (s : ℝ) : HasDerivAt V (v s) s := (hpred.integral_hasStrictDerivAt a s).hasDerivAt
  let z (s : ℝ) := d.phase tile (path s) * gridPhase (-V s)
  have hz : Continuous z := (F.continuous_phase hd hl).mul (continuous_gridPhase.comp
    (continuous_iff_continuousAt.mpr fun s => (hV s).neg.continuousAt))
  let B := ⋃ i, (fun s => ((q i).coord (path s)).2) ⁻¹' ({-(1 / 2), 1 / 2} : Set ℝ)
  have hB : B.Countable := countable_iUnion fun i => (countable_insert.mpr
    (countable_singleton _)).preimage (F.strictMono_forwardCoord hv (q i)
      ((d.abs_sectionTile_angle _).trans_le (tile i).inclination_le) l).injective
  let U := (⋃ i, path ⁻¹' (q i).closedTile)ᶜ
  have hU : IsOpen U := ((F.locallyFinite_tileTimes tile hd d l).isClosed_iUnion
    fun i => (q i).isClosed_closedTile.preimage (F.continuous_sectionPath l)).isOpen_compl
  have hr (s : ℝ) (hs : s ∉ B) :
      DifferentiableAt ℝ z s ∧ ‖deriv z s‖ₑ ≤ ENNReal.ofReal (2 * Real.pi) * W s := by
    by_cases h : ∃ i, path s ∈ (q i).closedTile
    · obtain ⟨i, hi⟩ := h
      have he : ((q i).coord (path s)).2 ∉ ({-(1 / 2), 1 / 2} : Set ℝ) :=
        fun he => hs (mem_iUnion.mpr ⟨i, he⟩)
      have hu : |((q i).coord (path s)).1| < 1 / 2 := lt_of_le_of_ne (abs_le.mpr hi.1)
        fun e => F.avoids_lateralEdges hl s i (((q i).mem_lateralEdges_iff _).mpr
          ⟨e, abs_le.mpr hi.2⟩)
      have ho : path s ∈ (q i).openTile := ⟨abs_lt.mp hu,
        lt_of_le_of_ne hi.2.1 (fun e => he (Or.inl e.symm)),
        lt_of_le_of_ne hi.2.2 (fun e => he (Or.inr e))⟩
      have hθ := hsmall s i ho
      have hder := (q i).hasDerivAt_verticalLift (f := -b (path s))
        (by simpa only [neg_neg, path, sectionPath] using F.velocity s l)
      obtain ⟨hdif, hnorm⟩ := phase_rate (hder.sub (hV s)) (z := z) (by
        filter_upwards [((q i).isOpen_openTile.preimage (F.continuous_sectionPath l)).mem_nhds ho]
          with t ht
        change d.phase tile (path t) * gridPhase (-V t) =
          gridPhase ((q i).verticalLift (path t) - V t)
        rw [sub_eq_add_neg, gridPhase_add]
        congr 1
        simpa only [hθ, ↓reduceIte, q, Function.comp_apply, UnitSquare.verticalPhase] using
          d.phase_on_interior tile hd (i := i) (p := path t) ht)
      exact ⟨hdif, hnorm.le.trans (mul_le_mul_right (htile s i ho) _)⟩
    · have hU' : s ∈ U := by
        intro he
        obtain ⟨i, hi⟩ := mem_iUnion.mp he
        exact h ⟨i, hi⟩
      obtain ⟨hdif, hnorm⟩ := phase_rate ((hasDerivAt_id' s).sub (hV s)) (z := z) (by
        filter_upwards [hU.mem_nhds hU'] with t ht
        change d.phase tile (path t) * gridPhase (-V t) = gridPhase (t - V t)
        rw [d.phase_outside tile (fun i hi => ht (mem_iUnion.mpr
          ⟨i, (q i).openTile_subset_closedTile hi⟩)), sub_eq_add_neg, gridPhase_add]
        rfl)
      exact ⟨hdif, hnorm.le.trans (mul_le_mul_right (hgap s fun i hi => h ⟨i, hi⟩) _)⟩
  have h := increment_le_of_countable hz hB hr hac
  rw [lintegral_const_mul' _ _ ENNReal.ofReal_ne_top] at h
  have he : (z c - z a) * gridPhase (V c) =
      d.phase tile (path c) - d.phase tile (path a) * gridPhase (V c) := by
    simp [z, V, sub_mul, mul_assoc, ← gridPhase_add]
  change ‖d.phase tile (path c) - d.phase tile (path a) * gridPhase (V c)‖ₑ ≤ _
  rwa [← he, ← ofReal_norm, norm_mul, norm_gridPhase, mul_one, ofReal_norm]

end TransverseFlow
end SquarePacking
