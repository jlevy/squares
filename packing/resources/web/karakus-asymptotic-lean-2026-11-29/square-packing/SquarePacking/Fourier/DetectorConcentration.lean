module

public import SquarePacking.Fourier.DetectorMeasure

/-! # Concentration of the unsmoothed detector

Compare the predicted phases with the two phases at the tile center on the
common good set. The complement costs its normalized energy, independently
of the Fourier cutoff.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

theorem norm_gridPhase_sub_le (x y : ℝ) : ‖gridPhase x - gridPhase y‖ ≤ 2 * Real.pi * |x - y| := by
  have he := gridPhase_add (x - y) y
  rw [sub_add_cancel] at he
  rw [he, ← sub_one_mul, norm_mul, norm_gridPhase, mul_one, gridPhase, Circle.coe_exp,
    mul_comm _ Complex.I]
  exact Real.norm_exp_I_mul_ofReal_sub_one_le.trans_eq (by
    rw [Real.norm_eq_abs, abs_mul, abs_of_nonneg (by positivity : 0 ≤ 2 * Real.pi)])

def TransportDirection.component : TransportDirection → ℂ × ℂ → ℂ
  | .horizontal => Prod.fst
  | .vertical => Prod.snd

theorem TransportDirection.centerPhase_error_of_completion {ι : Type*} [Fintype ι] {a b : ℝ}
    (d : TransportDirection) (P : Packing ι a b) {κ : Type*} (Q : P.PlaneCompletion κ)
    {i : ι} {p : Point}
    (hp : p ∈ (P.tile i).openTile) (hi : (P.tile i).inclination ≤ slopeCutoffAngle) :
    ‖d.component (P.centerPhase p) - d.phase Q.tiles (d.physical.symm p)‖ ≤
      2 * Real.pi * (P.tile i).inclination := by
  let q := d.sectionTile (P.tile i)
  have hz : d.physical.symm p ∈ q.openTile := by
    simpa only [q, d.openTile_sectionTile, mem_preimage, d.physical.apply_symm_apply] using hp
  have he := d.phase_on_interior Q.tiles Q.disjoint (i := Sum.inl i) hz
  change _ = (if (P.tile i).inclination ≤ slopeCutoffAngle then q.verticalPhase (d.physical.symm p)
    else _) at he
  simp only [hi, ↓reduceIte] at he
  have hcenter : d.component (P.centerPhase p) = gridPhase (q.center.2 - 1 / 2) := by
    rw [P.centerPhase_of_mem hp]
    cases d <;> rfl
  rw [he, hcenter]
  apply (norm_gridPhase_sub_le ..).trans
  apply mul_le_mul_of_nonneg_left _ (by positivity)
  rw [abs_sub_comm]
  exact (q.abs_verticalLift_sub_center_le_angle (q.openTile_subset_closedTile hz)).trans_eq
    (d.abs_sectionTile_angle _)

theorem TransportDirection.centerPhase_error {ι : Type*} [Fintype ι] {a b : ℕ}
    (d : TransportDirection) (P : Packing ι a b) {i : ι} {p : Point}
    (hp : p ∈ (P.tile i).openTile) (hi : (P.tile i).inclination ≤ slopeCutoffAngle) :
    ‖d.component (P.centerPhase p) - d.phase P.gridCompletion (d.physical.symm p)‖ ≤
      2 * Real.pi * (P.tile i).inclination :=
  d.centerPhase_error_of_completion P P.integerCompletion hp hi

namespace Packing

variable {ι : Type*} [Fintype ι] {a b : ℝ} (P : Packing ι a b)

private theorem mem_tile_of_density_ne_zero {T : ℝ} {p : Point} (h : P.normalizedDensity T p ≠ 0) :
    ∃ i, P.waste ^ 2 • p ∈ (P.tile i).openTile ∧ (P.tile i).inclination ≤ T / P.waste := by
  let x := P.waste ^ 2 • p
  change P.waste ^ 2 * P.weightDensity _ x ≠ 0 at h
  by_cases hx : ∃ i, x ∈ (P.tile i).openTile
  · obtain ⟨i, hi⟩ := hx
    refine ⟨i, hi, ?_⟩
    by_contra hn
    exact h (by rw [P.weightDensity_of_mem _ hi]; simp [hn])
  · exact (h (by rw [P.weightDensity_of_outside _ (not_exists.mp hx), mul_zero])).elim

theorem lintegral_smallPhaseMeasure (T : ℝ) {D : Point × (ℂ × ℂ) → ℝ≥0∞} (hD : Measurable D) :
    ∫⁻ q, D q ∂P.smallPhaseMeasure T =
      ∫⁻ p, ENNReal.ofReal (P.normalizedDensity T p) * D (P.phasePoint p) :=
  P.lintegral_phaseEnergyMeasure _ hD

theorem lintegral_normalizedDensity (T : ℝ) (hE : 0 < P.waste) :
    ∫⁻ p, ENNReal.ofReal (P.normalizedDensity T p) =
      ENNReal.ofReal (P.smallAngleEnergy (T / P.waste) / P.waste ^ 2) := by
  simpa only [lintegral_one, mul_one] using
    (P.lintegral_smallPhaseMeasure T (measurable_const (a := (1 : ℝ≥0∞)))).symm.trans
      (by simpa using P.mass_smallPhaseMeasure T hE)

/-- The unsmoothed lower estimate using common exceptional mass `B`, each
direction's good-set phase error `A`, and total normalized energy at most `N`. -/
theorem unsmoothed_detector_lower_of_completion {κ : Type*} (Q : P.PlaneCompletion κ)
    {T : ℝ} {M : ℕ} (hM : 0 < M) (hE : 0 < P.waste)
    (hT : 0 ≤ T) (hcut : T / P.waste ≤ slopeCutoffAngle)
    {Z : Point → ℂ × ℂ} (hmZ : Measurable Z)
    (hZ : ∀ p (d : TransportDirection), ‖d.component (Z p)‖ = 1)
    {G : Set Point} (hG : MeasurableSet G) {A B N : ℝ≥0∞}
    (hbad : (∫⁻ p in Gᶜ, ENNReal.ofReal (P.normalizedDensity T p)) ≤ B)
    (hmass : (∫⁻ p, ENNReal.ofReal (P.normalizedDensity T p)) ≤ N)
    (hgood : ∀ d : TransportDirection,
      (∫⁻ p in G, ENNReal.ofReal (P.normalizedDensity T p) *
        ‖d.phase Q.tiles (d.scaledSection (P.waste ^ 2) p) - d.component (Z p)‖ₑ) ≤ A) :
    ENNReal.ofReal (P.smallAngleEnergy (T / P.waste) / P.waste ^ 2) ≤
      (∫⁻ q, ENNReal.ofReal (Fourier.phaseDetector M Z q) ∂P.smallPhaseMeasure T) +
      ENNReal.ofReal (2 * M) * (A + A + ENNReal.ofReal (4 * Real.pi * (T / P.waste)) * N) + B := by
  let t := T / P.waste
  let c := 4 * Real.pi * t
  let k : ℝ := 2 * M
  let ρ (p : Point) := ENNReal.ofReal (P.normalizedDensity T p)
  let D (p : Point) := Fourier.phaseDetector M Z (P.phasePoint p)
  let e (d : TransportDirection) (p : Point) :=
    ‖d.phase Q.tiles (d.scaledSection (P.waste ^ 2) p) - d.component (Z p)‖
  have ht : 0 ≤ t := div_nonneg hT hE.le
  have hc : 0 ≤ c := by dsimp [c]; positivity
  have hk : 0 ≤ k := by dsimp [k]; positivity
  have hmρ : Measurable ρ := (P.measurable_spreadDensity _).ennreal_ofReal
  have hmD : Measurable D := (Fourier.measurable_phaseDetector M hmZ).comp P.measurable_phasePoint
  have hme (d : TransportDirection) : Measurable (e d) := by
    have hcomp : Measurable (fun p => d.component (Z p)) := by
      cases d with
      | horizontal => exact hmZ.fst
      | vertical => exact hmZ.snd
    exact (((d.measurable_phase Q.tiles Q.disjoint).comp
      (d.measurable_scaledSection _)).sub hcomp).norm
  have hdpos (p : Point) : 0 ≤ D p := (Fourier.phaseDetector_bounds M (norm_gridPhase _)
    (norm_gridPhase _) (hZ p .horizontal) (hZ p .vertical)).1
  have hpt (p : Point) : ρ p ≤ ρ p * ENNReal.ofReal (D p) + ENNReal.ofReal k *
      (ρ p * ENNReal.ofReal (e .horizontal p) + ρ p * ENNReal.ofReal (e .vertical p) +
        ENNReal.ofReal c * ρ p) := by
    by_cases hz : P.normalizedDensity T p = 0
    · simp [ρ, hz]
    obtain ⟨i, hi, hiθ⟩ := P.mem_tile_of_density_ne_zero hz
    have hphase (d : TransportDirection) :
        ‖d.component (P.phasePoint p).2 - d.component (Z p)‖ ≤ 2 * Real.pi * t + e d p := by
      let z := d.phase Q.tiles (d.scaledSection (P.waste ^ 2) p)
      exact (norm_sub_le_norm_sub_add_norm_sub _ z _).trans (add_le_add
        ((d.centerPhase_error_of_completion P Q hi (hiθ.trans hcut)).trans
          (mul_le_mul_of_nonneg_left hiθ (by positivity))) le_rfl)
    have hdef := Fourier.phaseDetector_defect hM (Z := Z) (p := p)
      (z := (P.phasePoint p).2.1) (w := (P.phasePoint p).2.2) (norm_gridPhase _) (norm_gridPhase _)
      (hZ p .horizontal) (hZ p .vertical)
    have hsum := add_le_add (hphase .horizontal) (hphase .vertical)
    have hsum' : ‖(P.phasePoint p).2.1 - (Z p).1‖ + ‖(P.phasePoint p).2.2 - (Z p).2‖ ≤
        e .horizontal p + e .vertical p + c := by
      dsimp only [TransportDirection.component] at hsum
      dsimp [c]; linarith
    have hreal : 1 ≤ D p + k * (e .horizontal p + e .vertical p + c) := by
      change 1 - D p ≤ k * _ at hdef
      linarith [hdef.trans (mul_le_mul_of_nonneg_left hsum' hk)]
    have hen := ENNReal.ofReal_le_ofReal hreal
    rw [ENNReal.ofReal_one, ENNReal.ofReal_add (hdpos p) (by positivity),
      ENNReal.ofReal_mul hk, ENNReal.ofReal_add (by positivity) hc,
      ENNReal.ofReal_add (norm_nonneg _) (norm_nonneg _)] at hen
    calc
      _ = ρ p * 1 := (mul_one _).symm
      _ ≤ _ := (mul_le_mul_right hen _).trans_eq (by ring)
  have hD : (∫⁻ p in G, ρ p * ENNReal.ofReal (D p)) ≤
      ∫⁻ q, ENNReal.ofReal (Fourier.phaseDetector M Z q) ∂P.smallPhaseMeasure T :=
    (setLIntegral_le_lintegral ..).trans
      (P.lintegral_smallPhaseMeasure T
        (Fourier.measurable_phaseDetector M hmZ).ennreal_ofReal).symm.le
  rw [← P.lintegral_normalizedDensity T hE, ← lintegral_add_compl ρ hG]
  apply add_le_add _ hbad
  apply (lintegral_mono hpt).trans
  rw [lintegral_add_left (f := fun p => ρ p * ENNReal.ofReal (D p)) (hmρ.mul hmD.ennreal_ofReal),
    lintegral_const_mul' _ _ ENNReal.ofReal_ne_top,
    lintegral_add_right (g := fun p => ENNReal.ofReal c * ρ p) _ (measurable_const.mul hmρ),
    lintegral_add_left (f := fun p => ρ p * ENNReal.ofReal (e .horizontal p))
      (hmρ.mul (hme .horizontal).ennreal_ofReal),
    lintegral_const_mul' _ _ ENNReal.ofReal_ne_top]
  have hbound (d : TransportDirection) : (∫⁻ p in G, ρ p * ENNReal.ofReal (e d p)) ≤ A := by
    simpa only [e, ofReal_norm] using hgood d
  exact add_le_add hD (mul_le_mul_right (add_le_add (add_le_add (hbound _) (hbound _))
    (mul_le_mul_right ((setLIntegral_le_lintegral ..).trans hmass) _)) _)

theorem unsmoothed_detector_lower {a b : ℕ} (P : Packing ι a b)
    {T : ℝ} {M : ℕ} (hM : 0 < M) (hE : 0 < P.waste)
    (hT : 0 ≤ T) (hcut : T / P.waste ≤ slopeCutoffAngle)
    {Z : Point → ℂ × ℂ} (hmZ : Measurable Z)
    (hZ : ∀ p (d : TransportDirection), ‖d.component (Z p)‖ = 1)
    {G : Set Point} (hG : MeasurableSet G) {A B N : ℝ≥0∞}
    (hbad : (∫⁻ p in Gᶜ, ENNReal.ofReal (P.normalizedDensity T p)) ≤ B)
    (hmass : (∫⁻ p, ENNReal.ofReal (P.normalizedDensity T p)) ≤ N)
    (hgood : ∀ d : TransportDirection,
      (∫⁻ p in G, ENNReal.ofReal (P.normalizedDensity T p) *
        ‖d.phase P.gridCompletion (d.scaledSection (P.waste ^ 2) p) - d.component (Z p)‖ₑ) ≤ A) :
    ENNReal.ofReal (P.smallAngleEnergy (T / P.waste) / P.waste ^ 2) ≤
      (∫⁻ q, ENNReal.ofReal (Fourier.phaseDetector M Z q) ∂P.smallPhaseMeasure T) +
      ENNReal.ofReal (2 * M) * (A + A + ENNReal.ofReal (4 * Real.pi * (T / P.waste)) * N) + B :=
  P.unsmoothed_detector_lower_of_completion P.integerCompletion hM hE hT hcut hmZ hZ hG hbad
    hmass hgood

end Packing

universe u

/-- Both predicted phases and their error bounds on a common good set. -/
def Packing.SimultaneousPhasePrediction {ι κ : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (tile : κ → UnitSquare) (C K T R : ℝ) : Prop :=
  let E := P.waste
  let r := K * (R / E)
  ∃ (s : TransportDirection → ℝ)
    (F : (d : TransportDirection) → TransverseFlow (d.velocity tile r) (s d)) (G : Set Point),
    (∀ d : TransportDirection, d.ExteriorSection tile (s d)) ∧ MeasurableSet G ∧
    (∫⁻ p in Gᶜ, ENNReal.ofReal (P.normalizedDensity T p)) ≤ ENNReal.ofReal (C * (T / R)) ∧
    ∀ d : TransportDirection,
      (∫⁻ p in G, ENNReal.ofReal (P.normalizedDensity T p) *
        ‖d.phase tile (d.scaledSection (E ^ 2) p) -
          (F d).scaledPackingPhase d tile r (E ^ 2) p‖ₑ) ≤
            ENNReal.ofReal (C * (R ^ 2 / E ^ 2 + T / E))

/-- The Fejér detector tested against the unsmoothed phase predictions. -/
def Packing.UnsmoothedDetectorLower {ι κ : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (tile : κ → UnitSquare) (C K T R : ℝ) : Prop :=
  let E := P.waste
  let r := K * (R / E)
  ∃ (s : TransportDirection → ℝ)
    (F : (d : TransportDirection) → TransverseFlow (d.velocity tile r) (s d)),
    (∀ d : TransportDirection, d.ExteriorSection tile (s d)) ∧
    let Z := fun p => ((F .horizontal).scaledPackingPhase .horizontal tile r (E ^ 2) p,
      (F .vertical).scaledPackingPhase .vertical tile r (E ^ 2) p)
    ∀ (M : ℕ), 0 < M →
      ENNReal.ofReal (P.smallAngleEnergy (T / E) / E ^ 2) ≤
        (∫⁻ q, ENNReal.ofReal (Fourier.phaseDetector M Z q) ∂P.smallPhaseMeasure T) +
        ENNReal.ofReal (C * (T / R + M * (R ^ 2 / E ^ 2 + T / E)))

theorem Packing.unsmoothedDetectorLower_of_prediction {ι κ : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (Q : P.PlaneCompletion κ) {U K N T R : ℝ} (hU : 0 < U) (hK : 0 < K)
    (hN : 0 < N) (hE : 0 < P.waste) (hT : 0 ≤ T) (hR : 0 < R)
    (hsmall : 2 * (K * (R / P.waste)) < Real.pi / 2) (hcut : T / P.waste ≤ slopeCutoffAngle)
    (hcoarse : P.angularEnergy ≤ N * P.waste ^ 2)
    (prediction : P.SimultaneousPhasePrediction Q.tiles U K T R) :
    P.UnsmoothedDetectorLower Q.tiles (5 * U + 8 * Real.pi * N) K T R := by
  let E := P.waste
  let tile := Q.tiles
  let r := K * (R / E)
  let C := 5 * U + 8 * Real.pi * N
  let t := T / E
  let ε := R ^ 2 / E ^ 2 + t
  have ht : 0 ≤ t := div_nonneg hT hE.le
  have hε : 0 ≤ ε := by dsimp [ε]; positivity
  have htε : t ≤ ε := le_add_of_nonneg_left (by positivity)
  obtain ⟨s, F, G, hext, hG, hbad, hgood⟩ := prediction
  refine ⟨s, F, hext, ?_⟩
  intro Z M hM
  have hr : 0 < r := mul_pos hK (div_pos hR hE)
  have hd := Q.disjoint
  have hm (d : TransportDirection) :=
    (F d).measurable_scaledPackingPhase d tile hd hr hsmall (E ^ 2)
  have hmZ : Measurable Z := (hm .horizontal).prodMk (hm .vertical)
  have hZ (p : Point) (d : TransportDirection) : ‖d.component (Z p)‖ = 1 := by
    cases d <;> exact norm_gridPhase _
  have hmass : (∫⁻ p, ENNReal.ofReal (P.normalizedDensity T p)) ≤ ENNReal.ofReal N := by
    rw [P.lintegral_normalizedDensity T hE]
    exact ENNReal.ofReal_le_ofReal ((div_le_iff₀ (sq_pos_of_pos hE)).mpr
      ((P.smallAngleEnergy_le _).trans hcoarse))
  have hbound := P.unsmoothed_detector_lower_of_completion Q hM hE hT hcut hmZ hZ hG hbad hmass
    (A := ENNReal.ofReal (U * ε)) (fun d => by cases d <;> exact hgood _)
  apply hbound.trans
  rw [add_assoc]
  apply add_le_add_right
  rw [← ENNReal.ofReal_mul (by positivity : 0 ≤ 4 * Real.pi * t),
    ← ENNReal.ofReal_add (by positivity : 0 ≤ U * ε) (by positivity),
    ← ENNReal.ofReal_add (by positivity) (by positivity), ← ENNReal.ofReal_mul (by positivity),
    ← ENNReal.ofReal_add (by positivity) (by positivity)]
  apply ENNReal.ofReal_le_ofReal
  have h₁ : U ≤ C := by dsimp [C]; nlinarith [mul_nonneg Real.pi_pos.le hN.le]
  have h₂ : 4 * U + 8 * Real.pi * N ≤ C := by dsimp [C]; linarith
  calc
    _ ≤ (4 * U + 8 * Real.pi * N) * (M * ε) + U * (T / R) := by
      nlinarith only [mul_le_mul_of_nonneg_right htε
        (show 0 ≤ 8 * Real.pi * N * M by positivity)]
    _ ≤ C * (M * ε) + C * (T / R) := by gcongr
    _ = _ := by dsimp only [ε, t]; ring

/-- The lower estimate of §7 before spatial smoothing, for the actual pair of
predicted phases on the small-angle population. The cutoff measure dominates this population. -/
theorem exists_unsmoothed_detector_lower :
    ∃ C K δ : ℝ, 0 < C ∧ 0 < K ∧ 0 < δ ∧ ∀ (ι : Type u) [Fintype ι] {a b : ℕ}
      (P : Packing ι a b) (T R : ℝ), 0 < P.waste → 0 ≤ T → 0 < R → R / P.waste ≤ δ →
      T / P.waste ≤ slopeCutoffAngle →
      let E := P.waste
      let tile := P.gridCompletion
      let r := K * (R / E)
      ∃ (s : TransportDirection → ℝ)
        (F : (d : TransportDirection) → TransverseFlow (d.velocity tile r) (s d)),
        (∀ d : TransportDirection, d.ExteriorSection tile (s d)) ∧
        let Z := fun p => ((F .horizontal).scaledPackingPhase .horizontal tile r (E ^ 2) p,
          (F .vertical).scaledPackingPhase .vertical tile r (E ^ 2) p)
        ∀ (M : ℕ), 0 < M →
          ENNReal.ofReal (P.smallAngleEnergy (T / E) / E ^ 2) ≤
            (∫⁻ q, ENNReal.ofReal (Fourier.phaseDetector M Z q) ∂P.smallPhaseMeasure T) +
            ENNReal.ofReal (C * (T / R + M * (R ^ 2 / E ^ 2 + T / E))) := by
  obtain ⟨U, K, δ, hU, hK, hδ, hp⟩ := exists_simultaneous_prediction.{u}
  obtain ⟨N, hN, hcoarse⟩ := exists_packing_angularEnergy_bound.{u}
  let C := 5 * U + 8 * Real.pi * N
  refine ⟨C, K, min δ (1 / (4 * K)), by dsimp [C]; positivity, hK, lt_min hδ (by positivity), ?_⟩
  intro ι _ a b P T R hE hT hR hrange hcut
  have h := (le_div_iff₀ (show 0 < 4 * K by positivity)).mp (hrange.trans (min_le_right ..))
  exact P.unsmoothedDetectorLower_of_prediction P.integerCompletion hU hK hN hE hT hR
    (by nlinarith [Real.two_le_pi]) hcut (hcoarse _ P)
    (hp ι P T R hE hT hR (hrange.trans (min_le_left ..)))

end SquarePacking
