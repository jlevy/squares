module

public import SquarePacking.Transport.BoundaryFlow
public import SquarePacking.WastedSpace.UniformWaste

/-! # The integrated boundary phase cost

Trim a displacement-width interval from each end of the outgoing edge.
Surviving trajectories ending there start on the opposite edge of the
rectangle. Integrating their actual drift charges local waste and small-angle
energy, while the discarded width is multiplied by the actual boundary defect.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

/-- Uniform boundary phase cost in both directions, including packings of zero waste. -/
theorem exists_boundaryPhaseCost :
    ∃ C K δ : ℝ, 0 < C ∧ 0 < K ∧ 0 < δ ∧ BoundaryPhaseCost C K δ := by
  obtain ⟨K, τ₀, B, hK, h₀, hB, hv, hangle, hflow⟩ := exists_edgeAvoiding_flow.{0}
  obtain ⟨A, hA, hphase⟩ := exists_trajectory_phase_control.{0}
  obtain ⟨L, hL, hdisp⟩ := exists_flow_displacement_bound.{0}
  let V := (diskArea 10).toReal
  let C := 1 + 2 * L + B.toReal + 4 * (A * K * V) + 8 * Real.pi
  have hV : 0 ≤ V := ENNReal.toReal_nonneg
  refine ⟨C, K, min τ₀ 1, by dsimp [C]; positivity, hK, lt_min h₀ zero_lt_one, ?_⟩
  intro a b n ha hb P τ hτ hτδ
  let tile := P.pinwheelCompletion
  let U := (⋃ i, (tile i).closedTile)ᶜ
  let E := P.waste
  let Q := P.smallAngleEnergy (K * τ)
  have hE : 0 ≤ E := P.waste_nonneg ha.le hb.le
  have hQ : 0 ≤ Q := P.smallAngleEnergy_nonneg _
  have hd := P.pinwheelCompletion_disjoint ha.le hb.le
  have hw : volume U = ENNReal.ofReal E := P.volume_pinwheelCompletion_uncovered ha.le
  have hf : volume U ≠ ⊤ := hw ▸ ENNReal.ofReal_ne_top
  have hτ₀ := hτδ.trans (min_le_left ..)
  have hτ₁ := hτδ.trans (min_le_right ..)
  have hKτ := mul_le_mul_of_nonneg_left hτ₀ hK.le
  have hcut : K * τ ≤ slopeCutoffAngle := (hKτ.trans hangle).trans
    (by unfold slopeCutoffAngle; linarith [Real.pi_pos])
  have hAK : 0 ≤ A * K * τ := by positivity
  let ρ (p : Point) := ENNReal.ofReal (A * K * τ) * localWaste U 10 p +
    ENNReal.ofReal (2 * Real.pi) * phaseDriftDensity tile (K * τ) p
  have hmρ : Measurable ρ := (measurable_const.mul (measurable_localWaste U 10)).add
    (measurable_const.mul (measurable_phaseDriftDensity tile hd _))
  have hmass : (∫⁻ p, ρ p) =
      ENNReal.ofReal (A * K * τ * (V * E) + 2 * Real.pi * (E + Q)) := by
    rw [ENNReal.ofReal_add (by positivity) (by positivity), ENNReal.ofReal_mul hAK,
      ENNReal.ofReal_mul hV, ENNReal.ofReal_toReal (diskArea_ne_top _),
      ENNReal.ofReal_mul (by positivity : 0 ≤ 2 * Real.pi), ENNReal.ofReal_add hE hQ]
    simp only [ρ, lintegral_add_left (f := fun p => ENNReal.ofReal (A * K * τ) *
      localWaste U 10 p) (measurable_const.mul (measurable_localWaste U 10)),
      lintegral_const_mul' _ _ ENNReal.ofReal_ne_top, lintegral_localWaste, hw,
      tile, P.lintegral_phaseDriftDensity_pinwheel ha.le hb.le, E, Q]
  have axis (d : TransportDirection) :
      d.width a b * boundaryPhaseDefect (d.height a b) ≤
        C * (boundaryPhaseDefect (d.height a b) * E / τ + E + Q) := by
    let w := d.width a b
    let y := d.height a b
    let D := boundaryPhaseDefect y
    let I := Icc (L * E) (w - L * E)
    have hy : 0 ≤ y := by cases d <;> first | exact ha.le | exact hb.le
    have hD : 0 ≤ D := norm_nonneg _
    obtain ⟨t₀, F, H, _, hbad⟩ := hflow _ tile hd _ (isCompact_Icc.prod isCompact_Icc)
      P.pinwheelCompletion_tilted d τ hτ hτ₀
    let G := F.position y '' F.survivingLabels d tile τ
    let J (x : ℝ) := ∫⁻ s in Iic y, ρ (d.physical (F.sectionPath (F.label (x, y)) s))
    have hG : MeasurableSet G :=
      (F.sectionEquiv y).toHomeomorph.toMeasurableEquiv.measurableSet_image.mpr
        (F.measurableSet_survivingLabels ((d.contDiff_velocity tile hd _).of_le (by simp)) d tile τ)
    have hbad' : volume Gᶜ ≤ ENNReal.ofReal (B.toReal * E / τ) := by
      rw [ENNReal.ofReal_div_of_pos hτ, ENNReal.ofReal_mul ENNReal.toReal_nonneg,
        ENNReal.ofReal_toReal hB]
      simpa only [G, ← image_compl_eq (F.bijective y), ← hw] using hbad y
    have hJ : (∫⁻ x in G, J x) ≤ 4 * ∫⁻ p, ρ p := (H.occupation_surviving hd y hmρ).trans
      (mul_le_mul_right (d.lintegral_sections_le ρ hmρ y) 4)
    have hpt (x : ℝ) (hx : x ∈ I ∩ G) : ENNReal.ofReal D ≤ J x := by
      obtain ⟨hi, l, hl, rfl⟩ := hx
      have hmove := hdisp _ tile hd _ (isCompact_Icc.prod isCompact_Icc) P.pinwheelCompletion_tilted
        hf d _ _ F l 0 y
      change _ ≤ L * (volume U).toReal at hmove
      rw [hw, ENNReal.toReal_ofReal hE] at hmove
      have hle := abs_le.mp hmove
      obtain ⟨hleft, hright⟩ := hi
      have hpad := mul_nonneg hL.le hE
      have ho : F.position y l ∈ Icc 0 w := ⟨by linarith, by linarith⟩
      have hh : F.position 0 l ∈ Icc 0 w := ⟨by linarith, by linarith⟩
      have hin := d.pinwheel_phase_on_boundary P ha.le hb.le hh (Or.inl rfl)
      have hout := d.pinwheel_phase_on_boundary P ha.le hb.le ho (Or.inr rfl)
      let path := F.sectionPath l
      have h := (hphase H hd hK hτ (by linarith) hcut hl hy).1
      change ‖d.phase tile (F.position y l, y) - d.phase tile (F.position 0 l, 0)‖ₑ ≤ _ at h
      rw [hout, hin, gridPhase_zero, ← ofReal_norm] at h
      have hp := h.trans (add_le_add (min_le_right ..) le_rfl)
      simp only [J, F.label_position]
      apply le_trans hp
      apply le_trans _ (lintegral_mono_set (Ioc_subset_Iic_self : Ioc 0 y ⊆ Iic y))
      change _ ≤ ∫⁻ s in Ioc 0 y, ρ (d.physical (path s))
      dsimp only [ρ]
      rw [lintegral_add_left (f := fun s => ENNReal.ofReal (A * K * τ) *
        localWaste U 10 (d.physical (path s))) (measurable_const.mul
        ((measurable_localWaste U 10).comp (d.physical.continuous.comp
          (F.continuous_sectionPath l)).measurable)),
        lintegral_const_mul' _ _ ENNReal.ofReal_ne_top,
        lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
      rfl
    have hgood : volume (I ∩ G) * ENNReal.ofReal D ≤ 4 * ∫⁻ p, ρ p := calc
      _ = ∫⁻ _x in I ∩ G, ENNReal.ofReal D := by simp [mul_comm]
      _ ≤ ∫⁻ x in I ∩ G, J x := setLIntegral_mono' (measurableSet_Icc.inter hG) hpt
      _ ≤ _ := (lintegral_mono_set inter_subset_right).trans hJ
    let T := B.toReal * E / τ * D + 4 * (A * K * τ * (V * E) + 2 * Real.pi * (E + Q))
    have hT : 0 ≤ T := by dsimp [T]; positivity
    have hpart : volume I * ENNReal.ofReal D ≤ ENNReal.ofReal T := calc
      _ ≤ (volume Gᶜ + volume (I ∩ G)) * ENNReal.ofReal D := by
        apply mul_le_mul_left _ _
        exact (measure_mono (show I ⊆ Gᶜ ∪ (I ∩ G) from fun x hx =>
          (em (x ∈ G)).elim (fun h => Or.inr ⟨hx, h⟩) Or.inl)).trans (measure_union_le ..)
      _ ≤ ENNReal.ofReal (B.toReal * E / τ) * ENNReal.ofReal D + 4 * ∫⁻ p, ρ p := by
        rw [add_mul]
        exact add_le_add (mul_le_mul_left hbad' _) hgood
      _ = _ := by
        rw [hmass, ← ENNReal.ofReal_mul (by positivity : 0 ≤ B.toReal * E / τ),
          ← ENNReal.ofReal_ofNat 4, ← ENNReal.ofReal_mul (by norm_num : 0 ≤ (4 : ℝ)),
          ← ENNReal.ofReal_add (by positivity) (by positivity)]
    have hr := ENNReal.toReal_mono ENNReal.ofReal_ne_top hpart
    rw [ENNReal.toReal_mul, ENNReal.toReal_ofReal hD, ENNReal.toReal_ofReal hT] at hr
    have hlen : w - 2 * (L * E) ≤ (volume I).toReal := by
      rw [show volume I = ENNReal.ofReal (w - L * E - L * E) from Real.volume_Icc]
      by_cases h : 0 ≤ w - L * E - L * E
      · rw [ENNReal.toReal_ofReal h]; linarith
      · linarith [ENNReal.toReal_nonneg (a := ENNReal.ofReal (w - L * E - L * E))]
    let Z := D * E / τ + E + Q
    have hfrac : 0 ≤ D * E / τ := by positivity
    have h₁ : D * E / τ ≤ Z := by dsimp [Z]; linarith
    have h₂ : E ≤ Z := by dsimp [Z]; linarith
    have h₃ : E + Q ≤ Z := by dsimp [Z]; linarith
    have h₄ : E * D ≤ Z := (show E * D ≤ D * E / τ from (le_div_iff₀ hτ).mpr
      (by rw [mul_comm E D]; exact mul_le_of_le_one_right (mul_nonneg hD hE) hτ₁)).trans h₁
    have hτE : τ * E ≤ Z := (mul_le_of_le_one_left hE hτ₁).trans h₂
    change w * D ≤ C * Z
    calc
      _ ≤ 2 * L * (E * D) + T := by linarith [mul_le_mul_of_nonneg_right hlen hD]
      _ = 2 * L * (E * D) + B.toReal * (D * E / τ) +
          4 * (A * K * V) * (τ * E) + 8 * Real.pi * (E + Q) := by dsimp [T]; ring
      _ ≤ 2 * L * Z + B.toReal * Z + 4 * (A * K * V) * Z + 8 * Real.pi * Z := by gcongr
      _ ≤ _ := by dsimp [C]; nlinarith [h₂.trans' hE]
  exact ⟨axis .vertical, axis .horizontal⟩

theorem uniformWaste_of_rigidity {A : ℝ} (hR : RealRectangleRigidity A) :
    ∃ c > (0 : ℝ), (∀ a b : ℝ, 0 < a → 0 < b →
      c * min (rectangleBoundaryDefect a b) ((rectangleBoundaryDefect a b) ^ (3 / 5 : ℝ)) ≤
        minimumRectWaste a b) ∧
      ∀ x : ℝ, 0 < x → c * min (x * integerDistance x) ((x * integerDistance x) ^ (3 / 5 : ℝ)) ≤
        minimumWaste x := by
  obtain ⟨C, K, δ, hC, hK, hδ, hcost⟩ := exists_boundaryPhaseCost
  exact uniformWaste_of_boundary_cost_and_rigidity hC hK hδ hcost hR

/-- The boundary cost at a fixed cutoff gives the square-root exponent without sharp rigidity. -/
theorem uniformWaste_sqrt :
    ∃ c > (0 : ℝ), (∀ a b : ℝ, 0 < a → 0 < b →
      c * min (rectangleBoundaryDefect a b) (Real.sqrt (rectangleBoundaryDefect a b)) ≤
        minimumRectWaste a b) ∧
      ∀ x : ℝ, 0 < x → c * min (x * integerDistance x) (Real.sqrt (x * integerDistance x)) ≤
        minimumWaste x := by
  obtain ⟨C, K, δ, hC, _, hδ, hcost⟩ := exists_boundaryPhaseCost
  obtain ⟨M, hM, hcoarse⟩ := exists_realPacking_angularEnergy_bound.{0}
  let B := C * (2 / δ + 1 + M)
  have hB : 0 < B := by dsimp [B]; positivity
  have hbnd {a b : ℝ} {n : ℕ} (ha : 0 < a) (hb : 0 < b) (P : Packing (Fin n) a b) :
      rectangleBoundaryDefect a b ≤ B * (P.waste + P.waste ^ (2 : ℝ)) := by
    let E := P.waste
    have hE : 0 ≤ E := P.waste_nonneg ha.le hb.le
    have henergy := (P.smallAngleEnergy_le (K * δ)).trans (hcoarse _ P ha.le hb.le)
    obtain ⟨hv, hh⟩ := hcost ha hb P δ hδ le_rfl
    have axis {s t : ℝ} (hs : 0 ≤ s) (h : s * boundaryPhaseDefect t ≤
        C * (boundaryPhaseDefect t * E / δ + E + P.smallAngleEnergy (K * δ))) :
        s * integerDistance t ≤ B * (E + E ^ (2 : ℝ)) := by
      obtain ⟨hlo, hhi⟩ := boundaryPhaseDefect_bounds t
      have hd : integerDistance t ≤ boundaryPhaseDefect t := by
        linarith [show 0 ≤ integerDistance t from abs_nonneg _]
      have hv' : boundaryPhaseDefect t * E ≤ 2 * E := mul_le_mul_of_nonneg_right hhi hE
      calc
        _ ≤ s * boundaryPhaseDefect t := mul_le_mul_of_nonneg_left hd hs
        _ ≤ _ := h
        _ ≤ C * (2 * E / δ + E + M * E ^ 2) := by gcongr
        _ ≤ _ := by
          rw [show (2 : ℝ) = ((2 : ℕ) : ℝ) by norm_num, Real.rpow_natCast]
          dsimp [B]
          ring_nf
          nlinarith only [mul_nonneg (mul_nonneg hC.le hM.le) hE,
            mul_nonneg hC.le (sq_nonneg E), mul_nonneg (mul_nonneg hC.le (sq_nonneg E))
              (inv_nonneg.mpr hδ.le)]
    exact max_le (axis ha.le hv) (axis hb.le hh)
  simpa only [Real.sqrt_eq_rpow, one_div] using
    uniformWaste_of_defect_bound hB (by norm_num : (1 : ℝ) ≤ 2) hbnd

end SquarePacking
