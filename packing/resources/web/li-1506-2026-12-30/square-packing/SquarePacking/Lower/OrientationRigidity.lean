module

public import SquarePacking.Lower.AngleAndWedge

/-!
# Local Orientation-Void Rigidity (`SquarePacking.Lower.OrientationRigidity`)

Proves `local_orientation_jump_le_void`: any two unit squares in the pinwheel-extended packing
that intersect `openBall2 x (1/20)` have `C_4`-invariant angle difference bounded by
`C_loc * (volume (P.void ∩ openBall2 x 2)).toReal`, using a pigeonhole circle chain and
`edge_wedge_void`.
-/

@[expose] public section

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

/-- Explicit local orientation-to-void constant `C_loc := 5 * 10^7`. -/
def C_loc : ℝ := 50000000

/-- Explicit universal tilt-gradient constant `C_con`. -/
def C_con : ℝ := 20 * K1_mol2D * (2 + 16 * C_loc)

theorem C_loc_pos : 0 < C_loc := by unfold C_loc; norm_num
theorem C_con_pos : 0 < C_con := by unfold C_con K1_mol2D C_loc; norm_num

/-- Euclidean triangle inequality for `Real.sqrt ∘ normSq2`. -/
theorem sqrt_normSq2_add_le (a b : Fin 2 → ℝ) :
    Real.sqrt (normSq2 (a + b)) ≤ Real.sqrt (normSq2 a) + Real.sqrt (normSq2 b) := by
  refine Real.sqrt_le_iff.mpr ⟨by positivity, ?_⟩
  have hcs : (a 0 * b 0 + a 1 * b 1) ^ 2 ≤ normSq2 a * normSq2 b := by
    unfold normSq2; nlinarith only [sq_nonneg (a 0 * b 1 - a 1 * b 0)]
  have hdot : a 0 * b 0 + a 1 * b 1 ≤ Real.sqrt (normSq2 a) * Real.sqrt (normSq2 b) := by
    rw [← Real.sqrt_mul (by unfold normSq2; positivity)]
    exact Real.le_sqrt_of_sq_le hcs
  have hexp : normSq2 (a + b) = normSq2 a + normSq2 b + 2 * (a 0 * b 0 + a 1 * b 1) := by
    unfold normSq2; simp only [Pi.add_apply]; ring
  rw [add_sq, Real.sq_sqrt (by unfold normSq2; positivity), Real.sq_sqrt (by unfold normSq2; positivity)]
  linarith only [hexp, hdot]

/-- Exact area of the closed 2D ball `closedBall2 x R` for `R > 0`. -/
theorem volume_closedBall2 (x : Fin 2 → ℝ) {R : ℝ} (hR : 0 < R) :
    volume (closedBall2 x R) = ENNReal.ofReal (Real.pi * R ^ 2) := by
  let eInv : (Fin 2 → ℝ) ≃ₗ[ℝ] (Fin 2 → ℝ) := LinearEquiv.smulOfNeZero ℝ (Fin 2 → ℝ) R⁻¹ (inv_ne_zero hR.ne')
  have himg : closedBall2 x R = (fun y => -x + y) ⁻¹' (eInv ⁻¹' closedBall2 0 1) := by
    ext y
    change normSq2 (y - x) ≤ R ^ 2 ↔ normSq2 (R⁻¹ • (-x + y) - 0) ≤ 1 ^ 2
    rw [sub_zero, neg_add_eq_sub]
    unfold normSq2; simp only [Pi.smul_apply, smul_eq_mul, mul_pow, ← mul_add, one_pow, inv_pow,
      inv_mul_le_iff₀ (sq_pos_of_pos hR), mul_one]
  rw [himg, measure_preimage_add volume (-x), Measure.addHaar_preimage_linearEquiv]
  have hsymm : eInv.symm.toLinearMap = R • LinearMap.id := by
    apply LinearMap.ext; intro u; ext i; change (R⁻¹)⁻¹ * u i = R * u i; rw [inv_inv]
  rw [hsymm, LinearMap.det_smul, LinearMap.det_id, Module.finrank_fin_fun, mul_one,
    abs_of_pos (sq_pos_of_pos hR), volume_closedBall2_one,
    ← ENNReal.ofReal_mul (sq_nonneg R), mul_comm]

theorem volume_openBall2_le (x : Fin 2 → ℝ) {R : ℝ} (hR : 0 < R) :
    volume (openBall2 x R) ≤ ENNReal.ofReal (Real.pi * R ^ 2) :=
  (measure_mono fun y (hy : y ∈ openBall2 x R) => show normSq2 (y - x) ≤ R ^ 2 from le_of_lt hy).trans
    (volume_closedBall2 x hR).le

/-- Polar Fubini pigeonhole: if `volume (V ∩ B(x, 2)) < 1 / 300000` and `Igood ⊆ [3/20, 9/20]` has
measure `≥ 1/10`, then some `r ∈ Igood` has void angle measure `< (1/5000) / (2 * r)`. -/
private theorem exists_good_circle_radius (x : Fin 2 → ℝ) {V : Set (Fin 2 → ℝ)}
    (hV_meas : MeasurableSet V) {ε : ℝ} (hε_nn : 0 ≤ ε) (hε_lt : ε < 1 / 300000)
    (hV_vol : volume (V ∩ openBall2 x 2) = ENNReal.ofReal ε)
    {Igood : Set ℝ} (hIg_meas : MeasurableSet Igood) (hIg_sub : Igood ⊆ Set.Icc (3 / 20) (9 / 20))
    (hIg_vol : ENNReal.ofReal (1 / 10 : ℝ) ≤ volume Igood) :
    ∃ r ∈ Igood,
      volume {φ ∈ Set.Ioo (-Real.pi) Real.pi | x + vec2 (r * Real.cos φ) (r * Real.sin φ) ∈ V} <
        ENNReal.ofReal ((1 / 5000 : ℝ) / (2 * r)) := by
  by_contra hall; push Not at hall
  have hopen2 : IsOpen (openBall2 x 2) :=
    isOpen_lt ((((continuous_apply 0).sub continuous_const).pow 2).add
      (((continuous_apply 1).sub continuous_const).pow 2)) continuous_const
  let Vball : Set (Fin 2 → ℝ) := V ∩ openBall2 x 2
  have hVb_meas : MeasurableSet Vball := hV_meas.inter hopen2.measurableSet
  let S0 : Set (ℝ × ℝ) := fin2EquivProd '' ((fun y : Fin 2 → ℝ => y + x) ⁻¹' Vball)
  have hS0_meas : MeasurableSet S0 :=
    fin2EquivProd.measurableEmbedding.measurableSet_image.mpr (hVb_meas.preimage (measurable_id.add measurable_const))
  have hS0_vol : volume S0 = ENNReal.ofReal ε := by
    have hpre : fin2EquivProd ⁻¹' S0 = (fun y => y + x) ⁻¹' Vball := fin2EquivProd.injective.preimage_image _
    have htr : volume ((fun y : Fin 2 → ℝ => y + x) ⁻¹' Vball) = volume Vball :=
      measure_preimage_add_right volume x Vball
    calc volume S0 = volume (fin2EquivProd ⁻¹' S0) :=
          (fin2EquivProd_measurePreserving.measure_preimage hS0_meas.nullMeasurableSet).symm
      _ = volume ((fun y : Fin 2 → ℝ => y + x) ⁻¹' Vball) := by rw [hpre]
      _ = volume Vball := htr
      _ = ENNReal.ofReal ε := hV_vol
  have hlhs : ∫⁻ p in polarCoord.target, ENNReal.ofReal p.1 • S0.indicator (fun _ => (1 : ℝ≥0∞)) (polarCoord.symm p) =
      ENNReal.ofReal ε := by
    rw [lintegral_comp_polarCoord_symm (S0.indicator (fun _ => (1 : ℝ≥0∞))),
      lintegral_indicator hS0_meas, lintegral_one, Measure.restrict_apply_univ, hS0_vol]
  have hsub_t : Igood ×ˢ Set.Ioo (-Real.pi) Real.pi ⊆ polarCoord.target := fun p hp =>
    ⟨by change (0 : ℝ) < p.1; linarith only [(hIg_sub hp.1).1], hp.2⟩
  have hle_t : ∫⁻ p in Igood ×ˢ Set.Ioo (-Real.pi) Real.pi,
        ENNReal.ofReal (3 / 20 : ℝ) * S0.indicator (fun _ => (1 : ℝ≥0∞)) (polarCoord.symm p) ≤
      ENNReal.ofReal ε := by
    rw [← hlhs]
    calc ∫⁻ p in Igood ×ˢ Set.Ioo (-Real.pi) Real.pi,
          ENNReal.ofReal (3 / 20 : ℝ) * S0.indicator (fun _ => (1 : ℝ≥0∞)) (polarCoord.symm p)
        ≤ ∫⁻ p in Igood ×ˢ Set.Ioo (-Real.pi) Real.pi,
          ENNReal.ofReal p.1 • S0.indicator (fun _ => (1 : ℝ≥0∞)) (polarCoord.symm p) := by
          refine setLIntegral_mono' (hIg_meas.prod measurableSet_Ioo) fun p hp => ?_
          simp only [smul_eq_mul]
          exact mul_le_mul_of_nonneg_right (ENNReal.ofReal_le_ofReal (hIg_sub hp.1).1) bot_le
      _ ≤ ∫⁻ p in polarCoord.target,
          ENNReal.ofReal p.1 • S0.indicator (fun _ => (1 : ℝ≥0∞)) (polarCoord.symm p) :=
          lintegral_mono_set hsub_t
  have hpol_c : Continuous (polarCoord.symm : ℝ × ℝ → ℝ × ℝ) := by
    have heq : (polarCoord.symm : ℝ × ℝ → ℝ × ℝ) = fun p => (p.1 * Real.cos p.2, p.1 * Real.sin p.2) :=
      funext fun p => polarCoord_symm_apply p
    rw [heq]; exact (continuous_fst.mul (Real.continuous_cos.comp continuous_snd)).prodMk
      (continuous_fst.mul (Real.continuous_sin.comp continuous_snd))
  have hmeas_ind : Measurable (fun p : ℝ × ℝ => S0.indicator (fun _ => (1 : ℝ≥0∞)) (polarCoord.symm p)) :=
    (measurable_const.indicator hS0_meas).comp hpol_c.measurable
  rw [lintegral_const_mul _ hmeas_ind, Measure.volume_eq_prod, ← Measure.prod_restrict,
    lintegral_prod _ hmeas_ind.aemeasurable] at hle_t
  have hinner : ∀ r ∈ Igood, ENNReal.ofReal ((1 / 5000 : ℝ) / (9 / 10)) ≤
      ∫⁻ φ in Set.Ioo (-Real.pi) Real.pi, S0.indicator (fun _ => (1 : ℝ≥0∞)) (polarCoord.symm (r, φ)) := by
    intro r hr
    have hr1 : (3 / 20 : ℝ) ≤ r := (hIg_sub hr).1
    have hr2 : r ≤ 9 / 20 := (hIg_sub hr).2
    have hle1 : ENNReal.ofReal ((1 / 5000 : ℝ) / (9 / 10)) ≤ ENNReal.ofReal ((1 / 5000 : ℝ) / (2 * r)) :=
      ENNReal.ofReal_le_ofReal (div_le_div_of_nonneg_left (by norm_num) (by linarith only [hr1]) (by linarith only [hr2]))
    refine hle1.trans ((hall r hr).trans ?_)
    have hset_eq : {φ ∈ Set.Ioo (-Real.pi) Real.pi | x + vec2 (r * Real.cos φ) (r * Real.sin φ) ∈ V} =
        Set.Ioo (-Real.pi) Real.pi ∩ {φ : ℝ | polarCoord.symm (r, φ) ∈ S0} := by
      ext φ; simp only [Set.mem_ofPred_eq, Set.mem_inter_iff, S0, Set.mem_image, Set.mem_preimage]
      constructor
      · rintro ⟨hφ, hV⟩
        refine ⟨hφ, vec2 (r * Real.cos φ) (r * Real.sin φ), ⟨by rwa [add_comm], ?_⟩, by ext <;> simp [fin2EquivProd]⟩
        change normSq2 (vec2 (r * Real.cos φ) (r * Real.sin φ) + x - x) < 2 ^ 2
        rw [add_sub_cancel_right]; unfold normSq2; simp only [vec2_zero, vec2_one]
        rw [mul_pow, mul_pow, ← mul_add, Real.cos_sq_add_sin_sq, mul_one]; nlinarith only [hr1, hr2]
      · rintro ⟨hφ, y, ⟨hyV, _⟩, hyimg⟩
        have hyeq : y = vec2 (r * Real.cos φ) (r * Real.sin φ) := by
          have h0 := congr_arg Prod.fst hyimg; have h1 := congr_arg Prod.snd hyimg
          ext i; fin_cases i
          · simpa [fin2EquivProd] using h0
          · simpa [fin2EquivProd] using h1
        rw [hyeq, add_comm] at hyV; exact ⟨hφ, hyV⟩
    rw [hset_eq]
    have hmeas_φ : MeasurableSet {φ : ℝ | polarCoord.symm (r, φ) ∈ S0} :=
      hS0_meas.preimage (hpol_c.comp (continuous_const.prodMk continuous_id)).measurable
    rw [Set.inter_comm, ← Measure.restrict_apply hmeas_φ, ← lintegral_indicator_one hmeas_φ]
    refine setLIntegral_mono' measurableSet_Ioo fun φ _ => ?_
    by_cases h : polarCoord.symm (r, φ) ∈ S0
    · rw [Set.indicator_of_mem (show φ ∈ {φ | polarCoord.symm (r, φ) ∈ S0} from h), Set.indicator_of_mem h]; rfl
    · rw [Set.indicator_of_notMem (show φ ∉ {φ | polarCoord.symm (r, φ) ∈ S0} from h), Set.indicator_of_notMem h]
  have houter : ENNReal.ofReal (1 / 10 : ℝ) * ENNReal.ofReal ((1 / 5000 : ℝ) / (9 / 10)) ≤
      ∫⁻ r in Igood, ∫⁻ φ in Set.Ioo (-Real.pi) Real.pi,
        S0.indicator (fun _ => (1 : ℝ≥0∞)) (polarCoord.symm (r, φ)) := by
    calc ENNReal.ofReal (1 / 10 : ℝ) * ENNReal.ofReal ((1 / 5000 : ℝ) / (9 / 10))
        ≤ volume Igood * ENNReal.ofReal ((1 / 5000 : ℝ) / (9 / 10)) := mul_le_mul_of_nonneg_right hIg_vol bot_le
      _ = ∫⁻ _r in Igood, ENNReal.ofReal ((1 / 5000 : ℝ) / (9 / 10)) := by rw [setLIntegral_const, mul_comm]
      _ ≤ _ := setLIntegral_mono' hIg_meas hinner
  have hcomb : ENNReal.ofReal (3 / 20 : ℝ) * (ENNReal.ofReal (1 / 10 : ℝ) * ENNReal.ofReal ((1 / 5000 : ℝ) / (9 / 10))) ≤
      ENNReal.ofReal ε := (mul_le_mul_of_nonneg_left houter bot_le).trans hle_t
  rw [← mul_assoc, ← ENNReal.ofReal_mul (by norm_num), ← ENNReal.ofReal_mul (by norm_num),
    ENNReal.ofReal_le_ofReal_iff hε_nn] at hcomb
  linarith only [hcomb, hε_lt]

/-- Any unit square intersecting `openBall2 x (1/20)` must intersect the circle `∂B(x, r)` for
`r ∈ [3/20, 9/20]` at some angle `φ ∈ (-π, π)`. -/
private theorem unitSquare_meets_circle (x : Fin 2 → ℝ) {r : ℝ} (hr1 : 3 / 20 ≤ r) (hr2 : r ≤ 9 / 20)
    (q : UnitSquare) (hmeet : (q.openRegion ∩ openBall2 x (1 / 20)).Nonempty) :
    ∃ φ ∈ Set.Ioo (-Real.pi) Real.pi, x + vec2 (r * Real.cos φ) (r * Real.sin φ) ∈ q.openRegion := by
  rcases hmeet with ⟨zIn, hzQ, hzB⟩
  have hr_pos : 0 < r := by linarith only [hr1]
  have hex_out : ∃ zOut ∈ q.openRegion, r ^ 2 < normSq2 (zOut - x) := by
    by_contra hnone; push Not at hnone
    have h1 : (1 : ℝ≥0∞) ≤ volume (closedBall2 x r) := by
      rw [← q.volume_openRegion]; exact measure_mono hnone
    rw [volume_closedBall2 x hr_pos, ← ENNReal.ofReal_one, ENNReal.ofReal_le_ofReal_iff (by positivity)] at h1
    have hpi : Real.pi < 4 := lt_trans Real.pi_lt_d4 (by norm_num)
    nlinarith only [h1, hpi, hr1, hr2]
  rcases hex_out with ⟨zOut, hzOutQ, hzOut_far⟩
  let f : ℝ → ℝ := fun t => normSq2 (((1 - t) • zIn + t • zOut) - x)
  have hf_cont : Continuous f := by
    have hseg : Continuous (fun t : ℝ => (1 - t) • zIn + t • zOut - x) :=
      (((continuous_const.sub continuous_id).smul continuous_const).add (continuous_id.smul continuous_const)).sub continuous_const
    exact ((continuous_apply 0).comp hseg |>.pow 2).add ((continuous_apply 1).comp hseg |>.pow 2)
  have hf0 : f 0 < r ^ 2 := by
    dsimp only [f]; simp only [sub_zero, one_smul, zero_smul, add_zero]
    have : normSq2 (zIn - x) < (1 / 20 : ℝ) ^ 2 := hzB; nlinarith only [this, hr1]
  have hf1 : r ^ 2 < f 1 := by
    dsimp only [f]; simp only [sub_self, zero_smul, one_smul, zero_add]; exact hzOut_far
  rcases intermediate_value_Icc (zero_le_one : (0 : ℝ) ≤ 1) hf_cont.continuousOn ⟨hf0.le, hf1.le⟩ with ⟨t, ht, hft⟩
  let zMid := (1 - t) • zIn + t • zOut
  have hzMidQ : zMid ∈ q.openRegion := q.openRegion_convex hzQ hzOutQ ht.1 ht.2
  have hnormMid : (zMid 0 - x 0) ^ 2 + (zMid 1 - x 1) ^ 2 = r ^ 2 := hft
  let w : ℂ := ⟨zMid 0 - x 0, zMid 1 - x 1⟩
  have hw_norm : ‖w‖ = r := by
    rw [Complex.norm_def, Complex.normSq_mk, ← sq, ← sq, hnormMid, Real.sqrt_sq hr_pos.le]
  let φ0 := Complex.arg w
  have hγ_φ0 : x + vec2 (r * Real.cos φ0) (r * Real.sin φ0) = zMid := by
    ext i; fin_cases i
    · change x 0 + r * Real.cos (Complex.arg w) = zMid 0
      rw [← hw_norm, Complex.norm_mul_cos_arg]; simp [w]
    · change x 1 + r * Real.sin (Complex.arg w) = zMid 1
      rw [← hw_norm, Complex.norm_mul_sin_arg]; simp [w]
  have hφ0_range := Complex.arg_mem_Ioc w
  by_cases hpi_eq : φ0 = Real.pi
  · let γ : ℝ → Fin 2 → ℝ := fun φ => x + vec2 (r * Real.cos φ) (r * Real.sin φ)
    have hγ_c : Continuous γ := continuous_const.add (continuous_pi fun i => by
      fin_cases i; exact continuous_const.mul Real.continuous_cos; exact continuous_const.mul Real.continuous_sin)
    rcases Metric.isOpen_iff.mp (q.openRegion_isOpen.preimage hγ_c) φ0
      (show γ φ0 ∈ q.openRegion by rwa [show γ φ0 = zMid from hγ_φ0]) with ⟨δ, hδ, hball⟩
    let φ' := Real.pi - min (δ / 2) (Real.pi / 2)
    refine ⟨φ', ⟨by linarith only [min_le_right (δ / 2) (Real.pi / 2), Real.pi_pos],
      by linarith only [lt_min (half_pos hδ) (half_pos Real.pi_pos)]⟩, ?_⟩
    apply hball
    rw [Metric.mem_ball, Real.dist_eq, hpi_eq, show φ' - Real.pi = -min (δ / 2) (Real.pi / 2) by dsimp only [φ']; ring,
      abs_neg, abs_of_pos (lt_min (half_pos hδ) (half_pos Real.pi_pos))]
    linarith only [min_le_left (δ / 2) (Real.pi / 2), hδ]
  · exact ⟨φ0, ⟨hφ0_range.1, lt_of_le_of_ne hφ0_range.2 hpi_eq⟩, by rwa [hγ_φ0]⟩

/-- Pull a point in `q.closedRegion` slightly toward `q.center` into `q.openRegion`. -/
private theorem pull_closed_to_open (q : UnitSquare) {z : Fin 2 → ℝ} (hz : z ∈ q.closedRegion)
    {α : ℝ} (hα0 : 0 < α) (hα1 : α < 1) :
    (1 - α) • z + α • q.center ∈ q.openRegion ∧
    normSq2 (((1 - α) • z + α • q.center) - z) ≤ α ^ 2 := by
  let p := (1 - α) • z + α • q.center
  have hz1 : |Real.cos q.angle * (z 0 - q.center 0) + Real.sin q.angle * (z 1 - q.center 1)| ≤ 1 / 2 := hz.1
  have hz2 : |-Real.sin q.angle * (z 0 - q.center 0) + Real.cos q.angle * (z 1 - q.center 1)| ≤ 1 / 2 := hz.2
  have hc1 : Real.cos q.angle * (p 0 - q.center 0) + Real.sin q.angle * (p 1 - q.center 1) =
      (1 - α) * (Real.cos q.angle * (z 0 - q.center 0) + Real.sin q.angle * (z 1 - q.center 1)) := by
    dsimp only [p]; simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]; ring
  have hc2 : -Real.sin q.angle * (p 0 - q.center 0) + Real.cos q.angle * (p 1 - q.center 1) =
      (1 - α) * (-Real.sin q.angle * (z 0 - q.center 0) + Real.cos q.angle * (z 1 - q.center 1)) := by
    dsimp only [p]; simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]; ring
  refine ⟨⟨?_, ?_⟩, ?_⟩
  · change |Real.cos q.angle * _ + Real.sin q.angle * _| < 1 / 2
    rw [hc1, abs_mul, abs_of_pos (by linarith only [hα1])]
    calc (1 - α) * |Real.cos q.angle * (z 0 - q.center 0) + Real.sin q.angle * (z 1 - q.center 1)|
        ≤ (1 - α) * (1 / 2) := mul_le_mul_of_nonneg_left hz1 (by linarith only [hα1])
      _ < 1 / 2 := by linarith only [hα0]
  · change |-Real.sin q.angle * _ + Real.cos q.angle * _| < 1 / 2
    rw [hc2, abs_mul, abs_of_pos (by linarith only [hα1])]
    calc (1 - α) * |-Real.sin q.angle * (z 0 - q.center 0) + Real.cos q.angle * (z 1 - q.center 1)|
        ≤ (1 - α) * (1 / 2) := mul_le_mul_of_nonneg_left hz2 (by linarith only [hα1])
      _ < 1 / 2 := by linarith only [hα0]
  · have h1 := q.closedRegion_subset_ball hz
    have hdiff : p - z = α • (q.center - z) := by ext i; simp [p]; ring
    rw [hdiff]; unfold normSq2 at h1 ⊢; simp only [Pi.smul_apply, Pi.sub_apply, smul_eq_mul, mul_pow, ← mul_add] at h1 ⊢
    have hsym : (q.center 0 - z 0) ^ 2 + (q.center 1 - z 1) ^ 2 = (z 0 - q.center 0) ^ 2 + (z 1 - q.center 1) ^ 2 := by ring
    rw [hsym]; nlinarith only [h1, sq_nonneg α]

/-- **Local orientation-void rigidity**: if two squares `q₁, q₂` in the extended packing both meet
`openBall2 x (1/20)`, then `angleDistC4 q₁.angle q₂.angle ≤ C_loc * (volume (P.void ∩ openBall2 x 2)).toReal`. -/
theorem local_orientation_jump_le_void {L B : ℝ} (hL : 0 < L)
    (P : Packing L) (E : Finset UnitSquare)
    (hE_disjB : ∀ q ∈ E, Disjoint q.openRegion (box0L L))
    (hE_disj : (E : Set UnitSquare).PairwiseDisjoint UnitSquare.openRegion)
    (hE_cov : ∀ z ∈ symBox B, z ∉ box0L L → ∃ q ∈ E, z ∈ q.closedRegion)
    {x : Fin 2 → ℝ} (hxB : max |x 0| |x 1| + 2 ≤ B)
    {q1 q2 : UnitSquare} (hq1 : q1 ∈ P.squares ∨ q1 ∈ E) (hq2 : q2 ∈ P.squares ∨ q2 ∈ E)
    (hmeet1 : (q1.openRegion ∩ openBall2 x (1 / 20)).Nonempty)
    (hmeet2 : (q2.openRegion ∩ openBall2 x (1 / 20)).Nonempty) :
    angleDistC4 q1.angle q2.angle ≤ C_loc * (volume (P.void ∩ openBall2 x 2)).toReal := by
  classical
  let All : Finset UnitSquare := P.squares ∪ E
  have hAll_disj : (All : Set UnitSquare).PairwiseDisjoint UnitSquare.openRegion := by
    intro a ha b hb hab
    simp only [All, Finset.coe_union, Set.mem_union, Finset.mem_coe] at ha hb
    rcases ha with ha | ha <;> rcases hb with hb | hb
    · exact P.pairwiseDisjoint ha hb hab
    · exact (hE_disjB b hb).symm.mono_left (fun z hz => P.inBox a ha z hz)
    · exact (hE_disjB a ha).mono_right (fun z hz => P.inBox b hb z hz)
    · exact hE_disj ha hb hab
  let Vball : Set (Fin 2 → ℝ) := P.void ∩ openBall2 x 2
  have hVball_fin : volume Vball ≠ ⊤ := by
    refine ne_top_of_le_ne_top ?_ (measure_mono (Set.inter_subset_left : Vball ⊆ P.void))
    rw [(P.volume_void_eq_wastedArea hL.le).2]; exact ENNReal.ofReal_ne_top
  let ε : ℝ := (volume Vball).toReal
  have hε_nn : 0 ≤ ε := ENNReal.toReal_nonneg
  have hε_eq : volume Vball = ENNReal.ofReal ε := (ENNReal.ofReal_toReal hVball_fin).symm
  by_cases hbig : (1 / 300000 : ℝ) ≤ ε
  · have hpi : Real.pi < 4 := lt_trans Real.pi_lt_d4 (by norm_num)
    have := angleDistC4_le q1.angle q2.angle
    unfold C_loc; linarith only [hpi, this, hbig]
  push Not at hbig
  let F : Finset UnitSquare := All.filter fun q => (q.openRegion ∩ openBall2 x (46 / 100)).Nonempty
  have hF_sub_ball : ∀ q ∈ F, q.openRegion ⊆ openBall2 x (46 / 100 + Real.sqrt 2) := by
    intro q hq y hy
    rcases (Finset.mem_filter.mp hq).2 with ⟨z, hzQ, hzB⟩
    have h1 := q.openRegion_subset_ball hy; have h2 := q.openRegion_subset_ball hzQ
    have h3 : normSq2 (y - z) < 2 := by
      unfold normSq2 at h1 h2 ⊢; simp only [Pi.sub_apply] at h1 h2 ⊢
      nlinarith only [h1, h2, sq_nonneg ((y 0 - q.center 0) + (z 0 - q.center 0)),
        sq_nonneg ((y 1 - q.center 1) + (z 1 - q.center 1))]
    have hd1 : Real.sqrt (normSq2 (y - z)) < Real.sqrt 2 := Real.sqrt_lt_sqrt (by unfold normSq2; positivity) h3
    have hd2 : Real.sqrt (normSq2 (z - x)) < 46 / 100 := by
      calc Real.sqrt (normSq2 (z - x)) < Real.sqrt ((46 / 100 : ℝ) ^ 2) :=
            Real.sqrt_lt_sqrt (by unfold normSq2; positivity) hzB
        _ = 46 / 100 := Real.sqrt_sq (by norm_num)
    have htri := sqrt_normSq2_add_le (y - z) (z - x)
    rw [sub_add_sub_cancel] at htri
    have hlt : Real.sqrt (normSq2 (y - x)) < 46 / 100 + Real.sqrt 2 := by linarith only [hd1, hd2, htri]
    change normSq2 (y - x) < (46 / 100 + Real.sqrt 2) ^ 2
    rw [← Real.sq_sqrt (show 0 ≤ normSq2 (y - x) by unfold normSq2; positivity)]
    exact sq_lt_sq' (by linarith only [Real.sqrt_nonneg (normSq2 (y - x)), Real.sqrt_nonneg 2, hlt]) hlt
  have hF_card : F.card ≤ 11 := by
    have hvolU : volume (⋃ q ∈ F, q.openRegion) = (F.card : ℝ≥0∞) := by
      rw [measure_biUnion_finset (hAll_disj.subset fun q hq => (Finset.mem_filter.mp hq).1)
        (fun q _ => q.openRegion_measurableSet)]
      simp only [UnitSquare.volume_openRegion, Finset.sum_const, nsmul_eq_mul, mul_one]; rfl
    have hcard_le : (F.card : ℝ) ≤ Real.pi * (46 / 100 + Real.sqrt 2) ^ 2 := by
      have h1 : (F.card : ℝ≥0∞) ≤ ENNReal.ofReal (Real.pi * (46 / 100 + Real.sqrt 2) ^ 2) := by
        rw [← hvolU]
        exact (measure_mono (Set.iUnion₂_subset hF_sub_ball)).trans
          (volume_openBall2_le x (add_pos_of_pos_of_nonneg (by norm_num) (Real.sqrt_nonneg 2)))
      rwa [← ENNReal.ofReal_natCast, ENNReal.ofReal_le_ofReal_iff (by positivity)] at h1
    have hlt12 : Real.pi * (46 / 100 + Real.sqrt 2) ^ 2 < 12 := by
      have hpi : Real.pi < 3.1416 := Real.pi_lt_d4
      have hrt : Real.sqrt 2 < 1.415 := by rw [Real.sqrt_lt' (by norm_num)]; norm_num
      nlinarith only [hpi, hrt, Real.sqrt_nonneg 2]
    have hnat : F.card < 12 := by exact_mod_cast (hcard_le.trans_lt hlt12)
    omega
  let vertPts : Finset (Fin 2 → ℝ) :=
    F.biUnion fun q => ({vec2 (1 / 2) (1 / 2), vec2 (1 / 2) (-(1 / 2)), vec2 (-(1 / 2)) (1 / 2), vec2 (-(1 / 2)) (-(1 / 2))} : Finset (Fin 2 → ℝ)).image
      (fun v => rigidEquiv q.center q.angle v)
  have hvert_card : vertPts.card ≤ 44 := by
    calc vertPts.card ≤ ∑ q ∈ F, (({vec2 (1 / 2) (1 / 2), vec2 (1 / 2) (-(1 / 2)), vec2 (-(1 / 2)) (1 / 2), vec2 (-(1 / 2)) (-(1 / 2))} : Finset (Fin 2 → ℝ)).image
          (fun v => rigidEquiv q.center q.angle v)).card := Finset.card_biUnion_le
      _ ≤ ∑ _q ∈ F, 4 := Finset.sum_le_sum fun q _ => (Finset.card_image_le).trans (by
          refine le_trans (Finset.card_insert_le _ _) ?_; refine Nat.succ_le_succ ?_
          refine le_trans (Finset.card_insert_le _ _) ?_; refine Nat.succ_le_succ ?_
          refine le_trans (Finset.card_insert_le _ _) ?_; simp)
      _ = 4 * F.card := by simp [mul_comm]
      _ ≤ 44 := by omega
  let ρ : ℝ := 1 / 500
  let Ibad : Set ℝ := ⋃ v ∈ vertPts, Set.Ioo (Real.sqrt (normSq2 (v - x)) - ρ) (Real.sqrt (normSq2 (v - x)) + ρ)
  let Igood : Set ℝ := Set.Icc (3 / 20 : ℝ) (9 / 20) \ Ibad
  have hIbad_meas : MeasurableSet Ibad := Finset.measurableSet_biUnion _ fun _ _ => measurableSet_Ioo
  have hIgood_meas : MeasurableSet Igood := measurableSet_Icc.diff hIbad_meas
  have hIgood_vol : ENNReal.ofReal (1 / 10 : ℝ) ≤ volume Igood := by
    have hbad_le : volume Ibad ≤ ENNReal.ofReal (44 * (2 * ρ)) := by
      calc volume Ibad ≤ ∑ v ∈ vertPts, volume (Set.Ioo (Real.sqrt (normSq2 (v - x)) - ρ) (Real.sqrt (normSq2 (v - x)) + ρ)) :=
            measure_biUnion_finset_le _ _
        _ = ∑ _v ∈ vertPts, ENNReal.ofReal (2 * ρ) := Finset.sum_congr rfl fun v _ => by
            rw [Real.volume_Ioo]; congr 1; ring
        _ = (vertPts.card : ℝ≥0∞) * ENNReal.ofReal (2 * ρ) := by simp
        _ ≤ (44 : ℝ≥0∞) * ENNReal.ofReal (2 * ρ) := mul_le_mul_of_nonneg_right (by exact_mod_cast hvert_card) bot_le
        _ = ENNReal.ofReal (44 * (2 * ρ)) := by
            rw [show (44 : ℝ≥0∞) = ENNReal.ofReal 44 by norm_num, ← ENNReal.ofReal_mul (by norm_num)]
    have hdiff : volume (Set.Icc (3 / 20 : ℝ) (9 / 20)) ≤ volume Igood + volume Ibad :=
      (measure_mono (Set.subset_sdiff_union _ _)).trans (measure_union_le _ _)
    have hIcc : volume (Set.Icc (3 / 20 : ℝ) (9 / 20)) = ENNReal.ofReal (3 / 10 : ℝ) := by
      rw [Real.volume_Icc]; congr 1; norm_num
    have hsum : ENNReal.ofReal (1 / 10 : ℝ) + ENNReal.ofReal (44 * (2 * ρ)) ≤ ENNReal.ofReal (3 / 10 : ℝ) := by
      rw [← ENNReal.ofReal_add (by norm_num) (by dsimp only [ρ]; norm_num)]
      exact ENNReal.ofReal_le_ofReal (by dsimp only [ρ]; norm_num)
    have hlt_top : volume Ibad ≠ ⊤ := ne_top_of_le_ne_top ENNReal.ofReal_ne_top hbad_le
    have h1 : ENNReal.ofReal (1 / 10 : ℝ) + volume Ibad ≤ volume Igood + volume Ibad :=
      (add_le_add le_rfl hbad_le).trans (hsum.trans (hIcc ▸ hdiff))
    exact (ENNReal.add_le_add_iff_right hlt_top).mp h1
  rcases exists_good_circle_radius x P.void_measurableSet hε_nn hbig hε_eq hIgood_meas Set.sdiff_subset hIgood_vol with
    ⟨r, hr_good, hr_void⟩
  have hr_lo : (3 / 20 : ℝ) ≤ r := hr_good.1.1
  have hr_hi : r ≤ 9 / 20 := hr_good.1.2
  have hr_pos : 0 < r := by linarith only [hr_lo]
  let g0 : ℝ := 1 / 5000
  let γ : ℝ → (Fin 2 → ℝ) := fun φ => x + vec2 (r * Real.cos φ) (r * Real.sin φ)
  have hγ_cont : Continuous γ :=
    continuous_const.add (continuous_pi fun i => by
      fin_cases i; exact continuous_const.mul Real.continuous_cos; exact continuous_const.mul Real.continuous_sin)
  have hγ_norm : ∀ φ, normSq2 (γ φ - x) = r ^ 2 := fun φ => by
    unfold γ normSq2; simp only [Pi.add_apply, Pi.sub_apply, add_sub_cancel_left, vec2_zero, vec2_one]
    have hsc := Real.cos_sq_add_sin_sq φ; nlinarith only [hsc]
  have hγ_chord : ∀ φ1 φ2 : ℝ, normSq2 (γ φ1 - γ φ2) ≤ (r * |φ1 - φ2|) ^ 2 := fun φ1 φ2 => by
    have hdiff : normSq2 (γ φ1 - γ φ2) = 4 * r ^ 2 * Real.sin ((φ1 - φ2) / 2) ^ 2 := by
      unfold γ normSq2; simp only [Pi.add_apply, Pi.sub_apply, add_sub_add_left_eq_sub, vec2_zero, vec2_one]
      have h1 := Real.cos_sub_cos φ1 φ2
      have h2 := Real.sin_sub_sin φ1 φ2
      have hsc := Real.sin_sq_add_cos_sq ((φ1 + φ2) / 2)
      rw [show r * Real.cos φ1 - r * Real.cos φ2 = r * (Real.cos φ1 - Real.cos φ2) by ring,
        show r * Real.sin φ1 - r * Real.sin φ2 = r * (Real.sin φ1 - Real.sin φ2) by ring, h1, h2]
      linear_combination 4 * r ^ 2 * Real.sin ((φ1 - φ2) / 2) ^ 2 * hsc
    rw [hdiff]
    have hsin : |Real.sin ((φ1 - φ2) / 2)| ≤ |(φ1 - φ2) / 2| := Real.abs_sin_le_abs
    have hsq : Real.sin ((φ1 - φ2) / 2) ^ 2 ≤ ((φ1 - φ2) / 2) ^ 2 := by
      rw [← sq_abs (Real.sin _), ← sq_abs ((φ1 - φ2) / 2)]
      exact pow_le_pow_left₀ (abs_nonneg _) hsin 2
    nlinarith only [hsq, sq_nonneg r, sq_abs (φ1 - φ2)]
  rcases unitSquare_meets_circle x hr_lo hr_hi q1 hmeet1 with ⟨φ1, hφ1_I, hφ1_Q⟩
  rcases unitSquare_meets_circle x hr_lo hr_hi q2 hmeet2 with ⟨φ2, hφ2_I, hφ2_Q⟩
  have hchain : ∀ (qa qb : UnitSquare) (ψa ψb : ℝ),
      qa ∈ F → qb ∈ F → ψa ∈ Set.Ioo (-Real.pi) Real.pi → ψb ∈ Set.Ioo (-Real.pi) Real.pi →
      ψa ≤ ψb → γ ψa ∈ qa.openRegion → γ ψb ∈ qb.openRegion →
      angleDistC4 qa.angle qb.angle ≤ C_loc * ε := by
    intro qa qb ψa ψb hqaF hqbF hψaI hψbI hψle hψaQ hψbQ
    let stepBound : ℝ := (250000000 / 56 : ℝ) * ε
    let adj : UnitSquare → UnitSquare → Prop := fun S S' =>
      S ∈ F ∧ S' ∈ F ∧ angleDistC4 S.angle S'.angle ≤ stepBound
    let reach : ℕ → UnitSquare → Prop :=
      Nat.rec (motive := fun _ => UnitSquare → Prop)
        (fun S => S = qa) (fun _ ih S => ih S ∨ ∃ T, ih T ∧ adj T S)
    have hreach_dist : ∀ n S, reach n S → angleDistC4 qa.angle S.angle ≤ (n : ℝ) * stepBound := by
      intro n; induction n with
      | zero => intro S h; dsimp only [reach] at h; rw [h, angleDistC4_self]; simp
      | succ n ih =>
        intro S h; dsimp only [reach] at h
        rcases h with h1 | ⟨T, hT, hEdge⟩
        · exact (ih S h1).trans (by
            push_cast; nlinarith only [show 0 ≤ stepBound by dsimp only [stepBound]; positivity])
        · calc angleDistC4 qa.angle S.angle ≤ angleDistC4 qa.angle T.angle + angleDistC4 T.angle S.angle :=
                angleDistC4_triangle _ _ _
            _ ≤ (n : ℝ) * stepBound + stepBound := add_le_add (ih T hT) hEdge.2.2
            _ = ((n + 1 : ℕ) : ℝ) * stepBound := by push_cast; ring
    have hreach_inF : ∀ n S, reach n S → S ∈ F := by
      intro n; induction n with
      | zero => intro S h; dsimp only [reach] at h; rwa [h]
      | succ n ih =>
        intro S h; dsimp only [reach] at h
        rcases h with h1 | ⟨T, _, hEdge⟩; exact ih S h1; exact hEdge.2.1
    let Rset : ℕ → Finset UnitSquare := fun n => F.filter (fun S => reach n S)
    let Rfin : Finset UnitSquare := Rset F.card
    have hR_closed : ∀ S ∈ Rfin, ∀ T ∈ F, adj S T → T ∈ Rfin := by
      have hmono : ∀ n, Rset n ⊆ Rset (n + 1) := fun n S hS => by
        dsimp only [Rset] at hS ⊢; simp only [Finset.mem_filter] at hS ⊢; exact ⟨hS.1, Or.inl hS.2⟩
      have hstab : ∃ n < F.card, Rset n = Rset (n + 1) := by
        by_contra hno
        push Not at hno
        have h1_all : ∀ n, n ≤ F.card → n + 1 ≤ (Rset n).card := by
          intro n; induction n with
          | zero => intro _; exact Finset.card_pos.mpr ⟨qa, Finset.mem_filter.mpr ⟨hqaF, rfl⟩⟩
          | succ n ih =>
            intro hle
            have hlt : (Rset n).card < (Rset (n + 1)).card :=
              Finset.card_lt_card (Finset.ssubset_iff_subset_ne.mpr ⟨hmono n, hno n (by omega)⟩)
            have hprev := ih (by omega)
            omega
        have h1 : F.card + 1 ≤ (Rset F.card).card := h1_all F.card le_rfl
        have h2 : (Rset F.card).card ≤ F.card := Finset.card_filter_le _ _
        omega
      have hR_mem : ∀ n S, S ∈ Rset n ↔ S ∈ F ∧ reach n S := fun n S => Finset.mem_filter
      rcases hstab with ⟨n0, hn0, heq⟩
      have hfix : ∀ k, Rset (n0 + k) = Rset n0 := by
        intro k
        induction k with
        | zero => rfl
        | succ k ih =>
          ext S; rw [hR_mem, hR_mem]
          constructor
          · rintro ⟨hSF, hS⟩
            refine ⟨hSF, ?_⟩
            have hprev : ∀ U, reach (n0 + k) U → reach n0 U := fun U hU => by
              have hm : U ∈ Rset (n0 + k) := (hR_mem _ _).mpr ⟨hreach_inF _ _ hU, hU⟩
              rw [ih] at hm; exact ((hR_mem _ _).mp hm).2
            rcases hS with h1 | ⟨T, hT, hEdge⟩
            · exact hprev S h1
            · have hm : S ∈ Rset (n0 + 1) :=
                (hR_mem (n0 + 1) S).mpr ⟨hSF, Or.inr ⟨T, hprev T hT, hEdge⟩⟩
              rw [← heq] at hm; exact ((hR_mem _ _).mp hm).2
          · rintro ⟨hSF, hS⟩
            refine ⟨hSF, Or.inl ?_⟩
            have hm : S ∈ Rset n0 := (hR_mem _ _).mpr ⟨hSF, hS⟩
            rw [← ih] at hm; exact ((hR_mem _ _).mp hm).2
      intro S hS T hTF hEdge
      have h1 := hfix (F.card - n0); rw [Nat.add_sub_cancel' hn0.le] at h1
      dsimp only [Rfin] at hS ⊢
      have hS0 : reach n0 S := by rw [h1] at hS; exact ((hR_mem _ _).mp hS).2
      have hT1 : T ∈ Rset (n0 + 1) := (hR_mem (n0 + 1) T).mpr ⟨hTF, Or.inr ⟨S, hS0, hEdge⟩⟩
      rw [← heq] at hT1; rwa [h1]
    have hstep_adj : ∀ S ∈ F, ∀ T ∈ F, ∀ ψ : ℝ, γ ψ ∈ S.closedRegion → γ ψ ∉ S.openRegion →
        ∀ q' ∈ T.openRegion, normSq2 (q' - γ ψ) < g0 ^ 2 → adj S T := by
      intro S hSF T hTF ψ hcl hnot q' hq'T hd
      refine ⟨hSF, hTF, ?_⟩
      by_cases hST : S = T
      · rw [hST, angleDistC4_self]; dsimp only [stepBound]; positivity
      have hDisjST : Disjoint S.openRegion T.openRegion :=
        hAll_disj (Finset.mem_filter.mp hSF).1 (Finset.mem_filter.mp hTF).1 hST
      have hp_vert : ∀ s0 s1 : ℝ, |s0| = 1 / 2 → |s1| = 1 / 2 →
          (1 / 500 : ℝ) ^ 2 ≤ normSq2 (γ ψ - rigidEquiv S.center S.angle (vec2 s0 s1)) := by
        intro s0 s1 hs0 hs1
        let v := rigidEquiv S.center S.angle (vec2 s0 s1)
        have hv_mem : v ∈ vertPts := by
          refine Finset.mem_biUnion.mpr ⟨S, hSF, Finset.mem_image.mpr ⟨vec2 s0 s1, ?_, rfl⟩⟩
          rcases eq_or_eq_neg_of_abs_eq hs0 with rfl | rfl <;>
            rcases eq_or_eq_neg_of_abs_eq hs1 with rfl | rfl <;> simp
        have hr_not : r ∉ Set.Ioo (Real.sqrt (normSq2 (v - x)) - ρ) (Real.sqrt (normSq2 (v - x)) + ρ) :=
          fun hm => hr_good.2 (Set.mem_biUnion hv_mem hm)
        have hr_gap : ρ ≤ |r - Real.sqrt (normSq2 (v - x))| := by
          simp only [Set.mem_Ioo, not_and_or, not_lt] at hr_not
          have hρ0 : (0 : ℝ) ≤ ρ := by dsimp only [ρ]; norm_num
          rcases hr_not with h | h
          · rw [abs_of_nonpos (by linarith only [h, hρ0])]; linarith only [h]
          · rw [abs_of_nonneg (by linarith only [h, hρ0])]; linarith only [h]
        have htri : |r - Real.sqrt (normSq2 (v - x))| ≤ Real.sqrt (normSq2 (γ ψ - v)) := by
          have h1 := sqrt_normSq2_add_le (γ ψ - v) (v - x)
          rw [sub_add_sub_cancel, hγ_norm, Real.sqrt_sq hr_pos.le] at h1
          have h2 := sqrt_normSq2_add_le (v - γ ψ) (γ ψ - x)
          rw [sub_add_sub_cancel, hγ_norm, Real.sqrt_sq hr_pos.le] at h2
          have hsym : normSq2 (v - γ ψ) = normSq2 (γ ψ - v) := by unfold normSq2; simp only [Pi.sub_apply]; ring
          rw [hsym] at h2
          rw [abs_le]; exact ⟨by linarith only [h2], by linarith only [h1]⟩
        have hge : (1 / 500 : ℝ) ≤ Real.sqrt (normSq2 (γ ψ - v)) := hr_gap.trans htri
        calc (1 / 500 : ℝ) ^ 2 ≤ (Real.sqrt (normSq2 (γ ψ - v))) ^ 2 := pow_le_pow_left₀ (by norm_num) hge 2
          _ = normSq2 (γ ψ - v) := Real.sq_sqrt (by unfold normSq2; positivity)
      rcases edge_wedge_void S T hDisjST hcl hnot hp_vert hq'T hd with ⟨W, _, hWb, hWS, hWT, hWQ, hWvol⟩
      let Bdy : Set (Fin 2 → ℝ) := ⋃ Q ∈ E, Q.closedRegion \ Q.openRegion
      have hBdy_null : volume Bdy = 0 := by
        refine le_antisymm ?_ bot_le
        calc volume Bdy ≤ ∑ Q ∈ E, volume (Q.closedRegion \ Q.openRegion) := measure_biUnion_finset_le _ _
          _ = ∑ _Q ∈ E, (0 : ℝ≥0∞) := Finset.sum_congr rfl fun Q _ => Q.volume_boundary_zero
          _ = 0 := by simp
      have hW_in_V : W \ Bdy ⊆ Vball := by
        intro z ⟨hz, hz_notBdy⟩
        have hz_ball2 : z ∈ openBall2 x 2 := by
          have htri := sqrt_normSq2_add_le (z - γ ψ) (γ ψ - x)
          rw [sub_add_sub_cancel, hγ_norm, Real.sqrt_sq hr_pos.le] at htri
          have h1 : Real.sqrt (normSq2 (z - γ ψ)) < 101 / 100 := by
            calc Real.sqrt (normSq2 (z - γ ψ)) < Real.sqrt ((101 / 100 : ℝ) ^ 2) :=
                  Real.sqrt_lt_sqrt (by unfold normSq2; positivity) (hWb hz)
              _ = 101 / 100 := Real.sqrt_sq (by norm_num)
          have hlt : Real.sqrt (normSq2 (z - x)) < 2 := by linarith only [htri, h1, hr_hi]
          change normSq2 (z - x) < 2 ^ 2
          rw [← Real.sq_sqrt (show 0 ≤ normSq2 (z - x) by unfold normSq2; positivity)]
          exact sq_lt_sq' (by linarith only [Real.sqrt_nonneg (normSq2 (z - x)), hlt]) hlt
        have hz_not_All : ∀ Q ∈ All, z ∉ Q.openRegion := fun Q hQ hzQ => by
          by_cases hQS : Q = S
          · subst hQS; exact Set.disjoint_left.mp hWS hz hzQ
          · by_cases hQT : Q = T
            · subst hQT; exact Set.disjoint_left.mp hWT hz hzQ
            · exact Set.disjoint_left.mp (hWQ Q
                (hAll_disj hQ (Finset.mem_filter.mp hSF).1 hQS)
                (hAll_disj hQ (Finset.mem_filter.mp hTF).1 hQT)) hz hzQ
        have hz_box : z ∈ box0L L := by
          by_contra hnotBox
          have hz_sym : z ∈ symBox B := by
            have hsq : normSq2 (z - x) < 4 := by have : normSq2 (z - x) < 2 ^ 2 := hz_ball2; linarith only [this]
            have h0 : |z 0 - x 0| < 2 := by
              have : (z 0 - x 0) ^ 2 < 4 := by
                unfold normSq2 at hsq; simp only [Pi.sub_apply] at hsq; nlinarith only [hsq, sq_nonneg (z 1 - x 1)]
              rw [← sq_abs] at this; nlinarith only [this, abs_nonneg (z 0 - x 0)]
            have h1 : |z 1 - x 1| < 2 := by
              have : (z 1 - x 1) ^ 2 < 4 := by
                unfold normSq2 at hsq; simp only [Pi.sub_apply] at hsq; nlinarith only [hsq, sq_nonneg (z 0 - x 0)]
              rw [← sq_abs] at this; nlinarith only [this, abs_nonneg (z 1 - x 1)]
            refine ⟨?_, ?_⟩
            · calc |z 0| ≤ |z 0 - x 0| + |x 0| := by simpa using abs_add_le (z 0 - x 0) (x 0)
                _ ≤ 2 + max |x 0| |x 1| := add_le_add h0.le (le_max_left _ _)
                _ ≤ B := by linarith only [hxB]
            · calc |z 1| ≤ |z 1 - x 1| + |x 1| := by simpa using abs_add_le (z 1 - x 1) (x 1)
                _ ≤ 2 + max |x 0| |x 1| := add_le_add h1.le (le_max_right _ _)
                _ ≤ B := by linarith only [hxB]
          rcases hE_cov z hz_sym hnotBox with ⟨Q, hQE, hzQcl⟩
          exact hz_notBdy (Set.mem_biUnion hQE ⟨hzQcl, hz_not_All Q (Finset.mem_union_right P.squares hQE)⟩)
        exact ⟨⟨hz_box, fun hmem => by
          rcases Set.mem_iUnion₂.mp hmem with ⟨Q, hQP, hzQ⟩
          exact hz_not_All Q (Finset.mem_union_left E hQP) hzQ⟩, hz_ball2⟩
      have hvol_le : volume W ≤ volume Vball := by
        rw [← measure_sdiff_null hBdy_null]; exact measure_mono hW_in_V
      have hbound : ENNReal.ofReal ((56 / 250000000 : ℝ) * angleDistC4 S.angle T.angle) ≤ ENNReal.ofReal ε :=
        hWvol.trans (hvol_le.trans hε_eq.le)
      rw [ENNReal.ofReal_le_ofReal_iff hε_nn] at hbound
      dsimp only [stepBound]; linarith only [hbound]
    have hqb_R : qb ∈ Rfin := by
      by_contra hnotR
      let K : Set ℝ := ⋃ S ∈ Rfin, {ψ ∈ Set.Icc ψa ψb | γ ψ ∈ S.closedRegion}
      have hK_cl : IsClosed K := isClosed_biUnion_finset fun S _ =>
        isClosed_Icc.inter (S.closedRegion_isCompact.isClosed.preimage hγ_cont)
      have hK_cpct : IsCompact K :=
        Metric.isCompact_of_isClosed_isBounded hK_cl
          ((Metric.isBounded_Icc ψa ψb).subset (Set.iUnion₂_subset fun _ _ _ h => h.1))
      have hqa_R : qa ∈ Rfin := Finset.mem_filter.mpr ⟨hqaF, by
        have hstep_inc : ∀ n, reach n qa := fun n => by
          induction n with
          | zero => rfl
          | succ n ih => exact Or.inl ih
        exact hstep_inc F.card⟩
      have hK_ne : K.Nonempty := ⟨ψa, Set.mem_biUnion hqa_R ⟨⟨le_rfl, hψle⟩, qa.openRegion_subset_closedRegion hψaQ⟩⟩
      let ψstar := sSup K
      rcases Set.mem_iUnion₂.mp (hK_cpct.sSup_mem hK_ne) with ⟨S, hSR, hψstar_Icc, hψstar_cl⟩
      have hSF : S ∈ F := (Finset.mem_filter.mp hSR).1
      have hψstar_lt : ψstar < ψb := by
        refine lt_of_le_of_ne hψstar_Icc.2 fun heq => ?_
        have hψb_cl : γ ψb ∈ S.closedRegion := by rwa [show sSup K = ψb from heq] at hψstar_cl
        rcases Metric.isOpen_iff.mp qb.openRegion_isOpen (γ ψb) hψbQ with ⟨δ, hδ, hball⟩
        let α : ℝ := min (1 / 2) (δ / 2)
        have hα0 : 0 < α := lt_min (by norm_num) (half_pos hδ)
        have hα1 : α < 1 := (min_le_left _ _).trans_lt (by norm_num)
        rcases pull_closed_to_open S hψb_cl hα0 hα1 with ⟨hzS, hz_dist⟩
        have hz_qb : (1 - α) • γ ψb + α • S.center ∈ qb.openRegion := by
          apply hball; rw [Metric.mem_ball, dist_pi_lt_iff hδ]; intro i
          rw [Real.dist_eq]
          have hsq : (((1 - α) • γ ψb + α • S.center) i - γ ψb i) ^ 2 ≤ α ^ 2 := by
            unfold normSq2 at hz_dist; simp only [Pi.sub_apply] at hz_dist; fin_cases i
            · change (((1 - α) • γ ψb + α • S.center) 0 - γ ψb 0) ^ 2 ≤ α ^ 2
              nlinarith only [hz_dist, sq_nonneg (((1 - α) • γ ψb + α • S.center) 1 - γ ψb 1)]
            · change (((1 - α) • γ ψb + α • S.center) 1 - γ ψb 1) ^ 2 ≤ α ^ 2
              nlinarith only [hz_dist, sq_nonneg (((1 - α) • γ ψb + α • S.center) 0 - γ ψb 0)]
          rw [← sq_abs] at hsq
          have hle : |((1 - α) • γ ψb + α • S.center) i - γ ψb i| ≤ α := by
            nlinarith only [hsq, abs_nonneg (((1 - α) • γ ψb + α • S.center) i - γ ψb i), hα0]
          exact hle.trans_lt ((min_le_right (1 / 2) (δ / 2)).trans_lt (half_lt_self hδ))
        have hSeq : S = qb := by
          by_contra hne
          exact Set.disjoint_left.mp (hAll_disj (Finset.mem_filter.mp hSF).1 (Finset.mem_filter.mp hqbF).1 hne) hzS hz_qb
        exact hnotR (hSeq ▸ hSR)
      have hψstar_not_open : γ ψstar ∉ S.openRegion := by
        intro hopen
        rcases Metric.isOpen_iff.mp (S.openRegion_isOpen.preimage hγ_cont) ψstar hopen with ⟨δ, hδ, hball⟩
        let ψ' := ψstar + min (δ / 2) ((ψb - ψstar) / 2)
        have hψ'_gt : ψstar < ψ' := by dsimp only [ψ']; linarith only [lt_min (half_pos hδ) (half_pos (sub_pos.mpr hψstar_lt))]
        have hψ'_mem : ψ' ∈ K := by
          refine Set.mem_biUnion hSR ⟨⟨by linarith only [hψstar_Icc.1, hψ'_gt],
            by dsimp only [ψ']; linarith only [min_le_right (δ / 2) ((ψb - ψstar) / 2), hψstar_lt]⟩,
            S.openRegion_subset_closedRegion (hball ?_)⟩
          rw [Metric.mem_ball, Real.dist_eq, abs_of_pos (by linarith only [hψ'_gt])]
          dsimp only [ψ']; linarith only [min_le_left (δ / 2) ((ψb - ψstar) / 2), hδ]
        exact absurd (le_csSup hK_cpct.bddAbove hψ'_mem) (not_le_of_gt hψ'_gt)
      by_cases hclose : ψb - ψstar < g0 / (2 * r)
      · have hd : normSq2 (γ ψb - γ ψstar) < g0 ^ 2 := by
          have h1 := hγ_chord ψb ψstar
          rw [abs_of_pos (sub_pos.mpr hψstar_lt)] at h1
          have h2 : r * (ψb - ψstar) < g0 / 2 := by
            have := mul_lt_mul_of_pos_left hclose hr_pos
            rwa [show r * (g0 / (2 * r)) = g0 / 2 by field_simp [hr_pos.ne']] at this
          dsimp only [g0] at h2 ⊢
          nlinarith only [h1, h2, mul_pos hr_pos (sub_pos.mpr hψstar_lt)]
        exact hnotR (hR_closed S hSR qb hqbF (hstep_adj S hSF qb hqbF ψstar hψstar_cl hψstar_not_open (γ ψb) hψbQ hd))
      · push Not at hclose
        let J : Set ℝ := Set.Ioo ψstar (ψstar + g0 / (2 * r))
        have hJ_sub : J ⊆ Set.Ioo (-Real.pi) Real.pi := fun ψ hψ =>
          ⟨by linarith only [hψaI.1, hψstar_Icc.1, hψ.1], by linarith only [hψbI.2, hclose, hψ.2]⟩
        have hJ_vol : volume J = ENNReal.ofReal (g0 / (2 * r)) := by
          rw [Real.volume_Ioo]; congr 1; ring
        have hex_nonvoid : ∃ ψ' ∈ J, γ ψ' ∉ P.void := by
          by_contra hallV; push Not at hallV
          have hle := measure_mono (μ := volume) (show J ⊆ {φ ∈ Set.Ioo (-Real.pi) Real.pi | γ φ ∈ P.void} from
            fun ψ hψ => ⟨hJ_sub hψ, hallV ψ hψ⟩)
          rw [hJ_vol] at hle; exact not_lt_of_ge hle hr_void
        rcases hex_nonvoid with ⟨ψ', hψ'J, hψ'notV⟩
        have hex_T : ∃ T ∈ All, γ ψ' ∈ T.closedRegion := by
          by_cases hbox : γ ψ' ∈ box0L L
          · by_contra hno; push Not at hno
            apply hψ'notV; refine ⟨hbox, fun hU => ?_⟩
            rcases Set.mem_iUnion₂.mp hU with ⟨T, hTP, hT⟩
            exact hno T (Finset.mem_union_left E hTP) (T.openRegion_subset_closedRegion hT)
          · have hsym : γ ψ' ∈ symBox B := by
              have hn := hγ_norm ψ'
              unfold normSq2 at hn; simp only [Pi.sub_apply] at hn
              have h0 : |γ ψ' 0 - x 0| ≤ 1 := by
                have : (γ ψ' 0 - x 0) ^ 2 ≤ 1 := by nlinarith only [hn, hr_lo, hr_hi, sq_nonneg (γ ψ' 1 - x 1)]
                rw [← sq_abs] at this; nlinarith only [this, abs_nonneg (γ ψ' 0 - x 0)]
              have h1 : |γ ψ' 1 - x 1| ≤ 1 := by
                have : (γ ψ' 1 - x 1) ^ 2 ≤ 1 := by nlinarith only [hn, hr_lo, hr_hi, sq_nonneg (γ ψ' 0 - x 0)]
                rw [← sq_abs] at this; nlinarith only [this, abs_nonneg (γ ψ' 1 - x 1)]
              refine ⟨?_, ?_⟩
              · calc |γ ψ' 0| ≤ |γ ψ' 0 - x 0| + |x 0| := by simpa using abs_add_le (γ ψ' 0 - x 0) (x 0)
                  _ ≤ 1 + max |x 0| |x 1| := add_le_add h0 (le_max_left _ _)
                  _ ≤ B := by linarith only [hxB]
              · calc |γ ψ' 1| ≤ |γ ψ' 1 - x 1| + |x 1| := by simpa using abs_add_le (γ ψ' 1 - x 1) (x 1)
                  _ ≤ 1 + max |x 0| |x 1| := add_le_add h1 (le_max_right _ _)
                  _ ≤ B := by linarith only [hxB]
            rcases hE_cov (γ ψ') hsym hbox with ⟨T, hTE, hTcl⟩
            exact ⟨T, Finset.mem_union_right P.squares hTE, hTcl⟩
        rcases hex_T with ⟨T, hTAll, hTcl⟩
        let α : ℝ := g0 / 4
        have hα0 : 0 < α := by dsimp only [α, g0]; norm_num
        have hα1 : α < 1 := by dsimp only [α, g0]; norm_num
        let q' : Fin 2 → ℝ := (1 - α) • γ ψ' + α • T.center
        rcases pull_closed_to_open T hTcl hα0 hα1 with ⟨hq'T, hq'_dist1⟩
        have hTF : T ∈ F := by
          refine Finset.mem_filter.mpr ⟨hTAll, ⟨q', hq'T, ?_⟩⟩
          have htri := sqrt_normSq2_add_le (q' - γ ψ') (γ ψ' - x)
          rw [sub_add_sub_cancel, hγ_norm ψ', Real.sqrt_sq hr_pos.le] at htri
          have hd1 : Real.sqrt (normSq2 (q' - γ ψ')) ≤ α := by
            calc Real.sqrt (normSq2 (q' - γ ψ')) ≤ Real.sqrt (α ^ 2) := Real.sqrt_le_sqrt hq'_dist1
              _ = α := Real.sqrt_sq hα0.le
          have hlt : Real.sqrt (normSq2 (q' - x)) < 46 / 100 := by dsimp only [α, g0] at hd1; linarith only [htri, hd1, hr_hi]
          change normSq2 (q' - x) < (46 / 100 : ℝ) ^ 2
          rw [← Real.sq_sqrt (show 0 ≤ normSq2 (q' - x) by unfold normSq2; positivity)]
          exact sq_lt_sq' (by linarith only [Real.sqrt_nonneg (normSq2 (q' - x)), hlt]) hlt
        have hq'_dist2 : normSq2 (q' - γ ψstar) < g0 ^ 2 := by
          have htri := sqrt_normSq2_add_le (q' - γ ψ') (γ ψ' - γ ψstar)
          rw [sub_add_sub_cancel] at htri
          have hd1 : Real.sqrt (normSq2 (q' - γ ψ')) ≤ α := by
            calc Real.sqrt (normSq2 (q' - γ ψ')) ≤ Real.sqrt (α ^ 2) := Real.sqrt_le_sqrt hq'_dist1
              _ = α := Real.sqrt_sq hα0.le
          have hch := hγ_chord ψ' ψstar
          rw [abs_of_pos (sub_pos.mpr hψ'J.1)] at hch
          have hd2 : Real.sqrt (normSq2 (γ ψ' - γ ψstar)) < g0 / 2 := by
            have h1 : r * (ψ' - ψstar) < g0 / 2 := by
              have hlt := mul_lt_mul_of_pos_left (sub_lt_iff_lt_add'.mpr hψ'J.2) hr_pos
              rwa [show r * (g0 / (2 * r)) = g0 / 2 by field_simp [hr_pos.ne']] at hlt
            have hnn : 0 ≤ r * (ψ' - ψstar) := mul_nonneg hr_pos.le (sub_nonneg.mpr hψ'J.1.le)
            calc Real.sqrt (normSq2 (γ ψ' - γ ψstar)) ≤ Real.sqrt ((r * (ψ' - ψstar)) ^ 2) := Real.sqrt_le_sqrt hch
              _ = r * (ψ' - ψstar) := Real.sqrt_sq hnn
              _ < g0 / 2 := h1
          have hlt : Real.sqrt (normSq2 (q' - γ ψstar)) < g0 := by dsimp only [α, g0] at hd1 hd2 ⊢; linarith only [htri, hd1, hd2]
          rw [← Real.sq_sqrt (show 0 ≤ normSq2 (q' - γ ψstar) by unfold normSq2; positivity)]
          exact sq_lt_sq' (by dsimp only [g0] at hlt ⊢; linarith only [Real.sqrt_nonneg (normSq2 (q' - γ ψstar)), hlt]) hlt
        have hTR : T ∈ Rfin := hR_closed S hSR T hTF (hstep_adj S hSF T hTF ψstar hψstar_cl hψstar_not_open q' hq'T hq'_dist2)
        have hψ'_K : ψ' ∈ K := Set.mem_biUnion hTR ⟨⟨by linarith only [hψstar_Icc.1, hψ'J.1], by linarith only [hclose, hψ'J.2]⟩, hTcl⟩
        exact absurd (le_csSup hK_cpct.bddAbove hψ'_K) (not_le_of_gt hψ'J.1)
    have hdist_final := hreach_dist F.card qb (Finset.mem_filter.mp hqb_R).2
    have hFc : (F.card : ℝ) ≤ 11 := by exact_mod_cast hF_card
    calc angleDistC4 qa.angle qb.angle ≤ (F.card : ℝ) * stepBound := hdist_final
      _ ≤ 11 * stepBound := mul_le_mul_of_nonneg_right hFc (by dsimp only [stepBound]; positivity)
      _ ≤ C_loc * ε := by dsimp only [stepBound, C_loc]; linarith only [hε_nn]
  have hq1F : q1 ∈ F := Finset.mem_filter.mpr ⟨by simpa [All] using hq1, by
    rcases hmeet1 with ⟨z, hz1, hz2⟩
    exact ⟨z, hz1, lt_trans (show normSq2 (z - x) < (1 / 20 : ℝ) ^ 2 from hz2) (by norm_num)⟩⟩
  have hq2F : q2 ∈ F := Finset.mem_filter.mpr ⟨by simpa [All] using hq2, by
    rcases hmeet2 with ⟨z, hz1, hz2⟩
    exact ⟨z, hz1, lt_trans (show normSq2 (z - x) < (1 / 20 : ℝ) ^ 2 from hz2) (by norm_num)⟩⟩
  rcases le_total φ1 φ2 with hle | hle
  · exact hchain q1 q2 φ1 φ2 hq1F hq2F hφ1_I hφ2_I hle hφ1_Q hφ2_Q
  · rw [angleDistC4_symm]; exact hchain q2 q1 φ2 φ1 hq2F hq1F hφ2_I hφ1_I hle hφ2_Q hφ1_Q

end SquarePacking
