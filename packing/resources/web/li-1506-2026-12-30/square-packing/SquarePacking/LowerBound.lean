module

public import SquarePacking.CharacteristicFlow

/-!
# Matching Lower Bound Across All Three Regimes (`SquarePacking.LowerBound`)

Establishes the matching three-phase lower bound for unrestricted packings of rotated unit
squares inside `[0, k - δ]^2` (`k ≥ 2`, `δ ∈ (0, 1/2]`) with an explicit positive rational
constant `c_lb`:
1. `phase_I_lower_bound`: `c_phase1 * k^(3/8) ≤ wastedArea P` for all `k ≥ 2` and `δ ∈ (0, 1/2]`;
2. `phase_II_lower_bound`: `c_phase2 * min (k * δ) (k^(6/11) * δ^(3/11)) ≤ wastedArea P`
   for all `k ≥ 2` and `δ ∈ (0, 35/100]`;
3. `phase_III_lower_bound`: `c_phase3 * k^(3/5) * δ^(2/5) ≤ wastedArea P`
   for all `k ≥ 2` and `δ ∈ [k^(-3/7), 1/2]`;
4. `three_phase_lower_bound` and `minWastedArea_three_phase_lb`: uniform synthesis
   `c_lb * threePhaseEnvelope k δ ≤ minWastedArea (k - δ)`, together with the direct
   `k^(3/5) * δ^(2/5)` and `k^(3/8)` corollaries.
-/

@[expose] public section

set_option maxHeartbeats 800000

noncomputable section

namespace SquarePacking

open MeasureTheory Set Filter Topology BigOperators
open scoped ENNReal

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

/-! ## Section 1: Explicit Universal Constants -/

/-- Explicit rational constant for the Phase I (`k^(3/8)`) lower bound. -/
def c_phase1 : ℝ :=
  min (c_floor / 15)
    (min (1 / 64)
      (min (1 / (128 * C_sob + 1))
        (1 / (1600 * C_sob / c_floor + 256 * C_def * C_con + 1))))

/-- Explicit rational constant for the Phase II (`k^(6/11) δ^(3/11)`) lower bound. -/
def c_phase2 : ℝ :=
  min (1 / (256000 * C_AS))
    (min (3 / (16 * (1 + 45 * C_flux)))
      (min 1 (3 / (16 * (1057 * 32768 * C_AS ^ 2 * C_A)))))

/-- Explicit rational threshold for the Phase III lower-range check. -/
def K0_phase3 : ℝ :=
  max 2 (1 / (16 * C_AS * c_phase1))

/-- Explicit rational constant for the Phase III (`k^(3/5) δ^(2/5)`) lower bound. -/
def c_phase3 : ℝ :=
  min (c_phase1 / K0_phase3)
    (min (1 / (160000 * C_AS))
      (min (3 / (16 * (1 + C_rig1)))
        (min 1 (3 / (16 * C_rig2 * (4 * C_AS + 1))))))

/-- Explicit universal lower-bound constant across all three regimes. -/
def c_lb : ℝ :=
  min (c_phase1 / 3) (min c_phase2 c_phase3)

theorem c_phase1_pos : 0 < c_phase1 := by
  unfold c_phase1
  have := c_floor_pos; have := C_sob_pos; have := C_def_pos; have := C_con_pos
  exact lt_min (by positivity) (lt_min (by norm_num) (lt_min (by positivity) (by positivity)))

theorem c_phase2_pos : 0 < c_phase2 := by
  unfold c_phase2
  have := C_AS_pos; have := C_flux_pos; have := C_A_pos
  exact lt_min (by positivity) (lt_min (by positivity) (lt_min (by norm_num) (by positivity)))

theorem K0_phase3_pos : 0 < K0_phase3 :=
  lt_of_lt_of_le (by norm_num : (0 : ℝ) < 2) (le_max_left _ _)

theorem c_phase3_pos : 0 < c_phase3 := by
  unfold c_phase3
  have := c_phase1_pos; have := K0_phase3_pos; have := C_AS_pos; have := C_rig1_pos; have := C_rig2_pos
  exact lt_min (by positivity) (lt_min (by positivity) (lt_min (by positivity) (lt_min (by norm_num) (by positivity))))

theorem c_lb_pos : 0 < c_lb :=
  lt_min (by have := c_phase1_pos; positivity) (lt_min c_phase2_pos c_phase3_pos)

/-! ## Section 2: Phase I Lower Bound (`k^(3/8)`) -/

/-- **Phase I Lower Bound (`phase_I_lower_bound`)**: for every integer `k ≥ 2`, `δ ∈ (0, 1/2]`,
and packing `P : Packing (k - δ)`, `c_phase1 * k^(3/8) ≤ wastedArea P`. -/
theorem phase_I_lower_bound {k : ℕ} (hk : 2 ≤ k) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (P : Packing ((k : ℝ) - δ)) :
    c_phase1 * (k : ℝ) ^ ((3 : ℝ) / 8) ≤ wastedArea P := by
  classical
  let L : ℝ := (k : ℝ) - δ
  let D : ℝ := wastedArea P
  have hkR : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hk_pos : (0 : ℝ) < (k : ℝ) := by linarith only [hkR]
  have hL : 0 < L := by dsimp only [L]; linarith only [hkR, hδ1]
  have hD_floor : c_floor ≤ D := wastedArea_pos_floor hk hδ0 hδ1 P
  have hD_pos : 0 < D := lt_of_lt_of_le c_floor_pos hD_floor
  have hcf_le1 : c_floor ≤ 1 := (min_le_left _ _).trans (by norm_num)
  -- Case 1: `k ≤ 15`
  by_cases hk15 : k ≤ 15
  · have hk15R : (k : ℝ) ≤ 15 := by exact_mod_cast hk15
    have hpow : (k : ℝ) ^ ((3 : ℝ) / 8) ≤ 15 := by
      calc (k : ℝ) ^ ((3 : ℝ) / 8) ≤ (k : ℝ) ^ (1 : ℝ) :=
            Real.rpow_le_rpow_of_exponent_le (by linarith only [hkR]) (by norm_num)
        _ = (k : ℝ) := Real.rpow_one _
        _ ≤ 15 := hk15R
    have hc1 : c_phase1 ≤ c_floor / 15 := min_le_left _ _
    calc c_phase1 * (k : ℝ) ^ ((3 : ℝ) / 8)
        ≤ (c_floor / 15) * 15 := mul_le_mul hc1 hpow (Real.rpow_nonneg hk_pos.le _) (by have := c_floor_pos; positivity)
      _ = c_floor := by ring
      _ ≤ D := hD_floor
  push Not at hk15
  have hk16R : (16 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk15
  -- Case 2: `2 * (D + 2 * C_sob * D^2) > k / 16`
  by_cases hbigD : (1 / 16 : ℝ) * (k : ℝ) < 2 * (D + 2 * C_sob * D ^ 2)
  · rcases lt_or_ge ((1 / 32 : ℝ) * (k : ℝ)) (2 * D) with hD_lin | hD_lin
    · have hc1 : c_phase1 ≤ 1 / 64 := (min_le_right _ _).trans (min_le_left _ _)
      have hpow : (k : ℝ) ^ ((3 : ℝ) / 8) ≤ (k : ℝ) := by
        calc (k : ℝ) ^ ((3 : ℝ) / 8) ≤ (k : ℝ) ^ (1 : ℝ) :=
              Real.rpow_le_rpow_of_exponent_le (by linarith only [hkR]) (by norm_num)
          _ = (k : ℝ) := Real.rpow_one _
      calc c_phase1 * (k : ℝ) ^ ((3 : ℝ) / 8) ≤ (1 / 64 : ℝ) * (k : ℝ) :=
            mul_le_mul hc1 hpow (Real.rpow_nonneg hk_pos.le _) (by norm_num)
        _ ≤ D := by linarith only [hD_lin]
    · have hD2_gt : (k : ℝ) / (128 * C_sob) < D ^ 2 := by
        rw [div_lt_iff₀ (mul_pos (by norm_num) C_sob_pos)]
        linarith only [hbigD, hD_lin]
      have hc1 : c_phase1 ≤ 1 / (128 * C_sob + 1) :=
        (min_le_right _ _).trans ((min_le_right _ _).trans (min_le_left _ _))
      have hc1_le1 : c_phase1 ≤ 1 := hc1.trans (div_le_one_of_le₀ (by linarith only [C_sob_pos]) (by have := C_sob_pos; positivity))
      have hc1_sq : c_phase1 ^ 2 ≤ 1 / (128 * C_sob) := by
        have h1 : c_phase1 ^ 2 ≤ c_phase1 := by nlinarith only [c_phase1_pos, hc1_le1]
        have h2 : 1 / (128 * C_sob + 1) ≤ 1 / (128 * C_sob) :=
          one_div_le_one_div_of_le (by have := C_sob_pos; positivity) (by linarith)
        exact h1.trans (hc1.trans h2)
      have hk34 : (k : ℝ) ^ ((3 : ℝ) / 4) ≤ (k : ℝ) := by
        calc (k : ℝ) ^ ((3 : ℝ) / 4) ≤ (k : ℝ) ^ (1 : ℝ) :=
              Real.rpow_le_rpow_of_exponent_le (by linarith only [hkR]) (by norm_num)
          _ = (k : ℝ) := Real.rpow_one _
      have hsq_le : (c_phase1 * (k : ℝ) ^ ((3 : ℝ) / 8)) ^ 2 ≤ D ^ 2 := by
        rw [mul_pow, ← Real.rpow_natCast ((k : ℝ) ^ ((3 : ℝ) / 8)) 2, ← Real.rpow_mul hk_pos.le]
        have h38 : (3 : ℝ) / 8 * (2 : ℕ) = 3 / 4 := by norm_num
        rw [h38]
        calc c_phase1 ^ 2 * (k : ℝ) ^ ((3 : ℝ) / 4)
            ≤ (1 / (128 * C_sob)) * (k : ℝ) :=
              mul_le_mul hc1_sq hk34 (Real.rpow_nonneg hk_pos.le _) (by have := C_sob_pos; positivity)
          _ = (k : ℝ) / (128 * C_sob) := by ring
          _ ≤ D ^ 2 := hD2_gt.le
      nlinarith only [hsq_le, hD_pos, c_phase1_pos, Real.rpow_nonneg hk_pos.le ((3 : ℝ) / 8)]
  push Not at hbigD
  -- Case 3: Main horizontal-slice counting and corner-zone phase-defect argument
  let vSlice : ℝ → Set ℝ := fun y => {x ∈ Set.Icc (0 : ℝ) L | vec2 x y ∈ P.void}
  let hitSet : ℝ → Finset UnitSquare := fun y => P.squares.filter fun q => (horizSlice q y).Nonempty
  let badLow : Set ℝ := {y ∈ Set.Icc (0 : ℝ) L | (hitSet y).card ≤ k - 1}
  have hvec_c : Continuous (fun p : ℝ × ℝ => vec2 p.1 p.2) :=
    continuous_pi fun i => by fin_cases i; exact continuous_fst; exact continuous_snd
  have hvoid_m : MeasurableSet P.void :=
    (box0L_measurableSet L).diff (Finset.measurableSet_biUnion P.squares fun q _ => q.openRegion_measurableSet)
  have hvSlice_m : ∀ y, MeasurableSet (vSlice y) := fun y =>
    measurableSet_Icc.inter (hvoid_m.preimage (hvec_c.comp (continuous_id.prodMk continuous_const)).measurable)
  have hhit_meas : ∀ q : UnitSquare, MeasurableSet {y : ℝ | (horizSlice q y).Nonempty} := fun q => by
    have hopen : IsOpen {y : ℝ | (horizSlice q y).Nonempty} := by
      rw [Metric.isOpen_iff]; intro y ⟨x, hx⟩
      rcases Metric.isOpen_iff.mp q.openRegion_isOpen (vec2 x y) hx with ⟨r, hr0, hball⟩
      refine ⟨r, hr0, fun y' hy' => ⟨x, hball ?_⟩⟩
      rw [Metric.mem_ball, dist_pi_lt_iff hr0]
      intro i; fin_cases i
      · simp [vec2, hr0]
      · simpa [vec2, Metric.mem_ball] using hy'
    exact hopen.measurableSet
  -- Measure bound on `badLow` via Fubini on `P.void` + vertical spans of tilted squares
  have hbadLow_meas : MeasurableSet badLow := by
    have hcard_m : Measurable (fun y : ℝ => ((hitSet y).card : ℝ)) := by
      have heq : (fun y : ℝ => ((hitSet y).card : ℝ)) =
          fun y => ∑ q ∈ P.squares, ({y' : ℝ | (horizSlice q y').Nonempty}).indicator (fun _ => (1 : ℝ)) y := funext fun y => by
        simp only [Set.indicator, Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.sum_const, nsmul_eq_mul, mul_one]; rfl
      rw [heq]; exact Finset.measurable_sum P.squares fun q _ => measurable_const.indicator (hhit_meas q)
    have hset_eq : badLow = {y ∈ Set.Icc (0 : ℝ) L | ((hitSet y).card : ℝ) ≤ ((k - 1 : ℕ) : ℝ)} := by
      ext y; simp only [badLow, Set.mem_ofPred_eq, Nat.cast_le]
    rw [hset_eq]; exact measurableSet_Icc.inter (measurableSet_le hcard_m measurable_const)
  have hbadLow_pt : ∀ y ∈ badLow, ENNReal.ofReal (1 / 2) ≤
      volume (vSlice y) + ∑ q ∈ P.squares, ({y' : ℝ | (horizSlice q y').Nonempty}).indicator (fun _ => ENNReal.ofReal ((sinTilt q.angle) ^ 2)) y := fun y hy => by
    have hcov : Set.Icc (0 : ℝ) L ⊆ vSlice y ∪ ⋃ q ∈ hitSet y, horizSlice q y := fun x hx => by
      by_cases hex : ∃ q ∈ P.squares, vec2 x y ∈ q.openRegion
      · rcases hex with ⟨q, hq, hxq⟩
        right; simp only [Set.mem_iUnion, exists_prop]
        exact ⟨q, Finset.mem_filter.mpr ⟨hq, ⟨x, hxq⟩⟩, hxq⟩
      · left; refine ⟨hx, ⟨⟨hx.1, hx.2, hy.1.1, hy.1.2⟩, ?_⟩⟩
        simp only [Set.mem_iUnion, exists_prop, not_exists, not_and]; exact fun q hq => fun h => hex ⟨q, hq, h⟩
    have hL_le : ENNReal.ofReal L ≤ volume (vSlice y) + ∑ q ∈ hitSet y, volume (horizSlice q y) := by
      calc ENNReal.ofReal L = volume (Set.Icc (0 : ℝ) L) := by rw [Real.volume_Icc, sub_zero]
        _ ≤ volume (vSlice y ∪ ⋃ q ∈ hitSet y, horizSlice q y) := measure_mono hcov
        _ ≤ volume (vSlice y) + volume (⋃ q ∈ hitSet y, horizSlice q y) := measure_union_le _ _
        _ ≤ volume (vSlice y) + ∑ q ∈ hitSet y, volume (horizSlice q y) :=
            add_le_add le_rfl (measure_biUnion_finset_le _ _)
    have hq_le : ∑ q ∈ hitSet y, volume (horizSlice q y) ≤
        ENNReal.ofReal ((hitSet y).card : ℝ) +
        ∑ q ∈ P.squares, ({y' : ℝ | (horizSlice q y').Nonempty}).indicator (fun _ => ENNReal.ofReal ((sinTilt q.angle) ^ 2)) y := by
      have h1 : ∀ q ∈ hitSet y, volume (horizSlice q y) ≤ ENNReal.ofReal 1 + ENNReal.ofReal ((sinTilt q.angle) ^ 2) := fun q _ => by
        have hsp := (openRegion_slice_props q).2.2.2.1 y
        rw [← ENNReal.ofReal_add zero_le_one (sq_nonneg _)]
        exact hsp.1.trans (ENNReal.ofReal_le_ofReal hsp.2.1)
      calc ∑ q ∈ hitSet y, volume (horizSlice q y)
          ≤ ∑ q ∈ hitSet y, (ENNReal.ofReal 1 + ENNReal.ofReal ((sinTilt q.angle) ^ 2)) := Finset.sum_le_sum h1
        _ = ENNReal.ofReal ((hitSet y).card : ℝ) + ∑ q ∈ hitSet y, ENNReal.ofReal ((sinTilt q.angle) ^ 2) := by
            rw [Finset.sum_add_distrib, Finset.sum_const, nsmul_eq_mul, ENNReal.ofReal_one, mul_one, ENNReal.ofReal_natCast]
        _ = ENNReal.ofReal ((hitSet y).card : ℝ) +
              ∑ q ∈ P.squares, ({y' : ℝ | (horizSlice q y').Nonempty}).indicator (fun _ => ENNReal.ofReal ((sinTilt q.angle) ^ 2)) y := by
            congr 1; simp only [Set.indicator, Finset.sum_ite, Finset.sum_const_zero, add_zero]; rfl
    have hcard_le : ENNReal.ofReal ((hitSet y).card : ℝ) ≤ ENNReal.ofReal ((k : ℝ) - 1) := by
      refine ENNReal.ofReal_le_ofReal ?_
      have h1 : ((hitSet y).card : ℝ) ≤ ((k - 1 : ℕ) : ℝ) := by exact_mod_cast hy.2
      rw [Nat.cast_sub (by omega : 1 ≤ k), Nat.cast_one] at h1; exact h1
    have hL_split : ENNReal.ofReal ((k : ℝ) - 1) + ENNReal.ofReal (1 / 2) ≤ ENNReal.ofReal L := by
      rw [← ENNReal.ofReal_add (by linarith only [hkR]) (by norm_num)]
      exact ENNReal.ofReal_le_ofReal (by dsimp only [L]; linarith only [hδ1])
    have htot : ENNReal.ofReal ((k : ℝ) - 1) + ENNReal.ofReal (1 / 2) ≤
        ENNReal.ofReal ((k : ℝ) - 1) + (volume (vSlice y) +
          ∑ q ∈ P.squares, ({y' : ℝ | (horizSlice q y').Nonempty}).indicator (fun _ => ENNReal.ofReal ((sinTilt q.angle) ^ 2)) y) := by
      calc _ ≤ ENNReal.ofReal L := hL_split
        _ ≤ volume (vSlice y) + (ENNReal.ofReal ((hitSet y).card : ℝ) + _) := hL_le.trans (add_le_add le_rfl hq_le)
        _ ≤ volume (vSlice y) + (ENNReal.ofReal ((k : ℝ) - 1) + _) := add_le_add le_rfl (add_le_add hcard_le le_rfl)
        _ = ENNReal.ofReal ((k : ℝ) - 1) + (volume (vSlice y) + _) := by ring
    exact (ENNReal.add_le_add_iff_left ENNReal.ofReal_ne_top).mp htot
  have hbadLow_vol : volume badLow ≤ ENNReal.ofReal ((1 / 16 : ℝ) * (k : ℝ)) := by
    have hv_int : ∫⁻ y in Set.Icc (0 : ℝ) L, volume (vSlice y) ≤ ENNReal.ofReal D := by
      have hvoid_vol : volume P.void = ENNReal.ofReal D := (P.volume_void_eq_wastedArea hL.le).2
      have hcongr : ∫⁻ p : ℝ × ℝ, P.void.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 p.1 p.2) = volume P.void := by
        rw [← lintegral_indicator_one hvoid_m]
        have h1 := fin2EquivProd_measurePreserving.lintegral_comp_emb fin2EquivProd.measurableEmbedding
          (fun p : ℝ × ℝ => P.void.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 p.1 p.2))
        rw [← h1]; refine lintegral_congr fun z => ?_; rw [vec2_fin2EquivProd]
      rw [← hvoid_vol, ← hcongr, Measure.volume_eq_prod,
        lintegral_prod_symm (f := fun p : ℝ × ℝ => P.void.indicator (1 : (Fin 2 → ℝ) → ℝ≥0∞) (vec2 p.1 p.2))
          ((measurable_const.indicator hvoid_m).comp hvec_c.measurable).aemeasurable]
      refine (setLIntegral_mono' measurableSet_Icc fun y _ => ?_).trans (setLIntegral_le_lintegral _ _)
      rw [← lintegral_indicator_one (hvSlice_m y)]
      refine lintegral_mono fun x => ?_
      by_cases hx : x ∈ vSlice y
      · rw [Set.indicator_of_mem hx, Set.indicator_of_mem hx.2]; rfl
      · rw [Set.indicator_of_notMem hx]; exact bot_le
    have hs_int : ∀ q ∈ P.squares,
        ∫⁻ y in Set.Icc (0 : ℝ) L, ({y' : ℝ | (horizSlice q y').Nonempty}).indicator (fun _ => ENNReal.ofReal ((sinTilt q.angle) ^ 2)) y ≤
        ENNReal.ofReal (2 * (sinTilt q.angle) ^ 2) := fun q _ => by
      have hsub : {y' : ℝ | (horizSlice q y').Nonempty} ⊆ Set.Icc (q.center 1 - 1) (q.center 1 + 1) := fun y ⟨x, hx⟩ => by
        have hb := q.openRegion_subset_ball hx; unfold normSq2 at hb; simp only [Pi.sub_apply, vec2_zero, vec2_one] at hb
        have hsq : |y - q.center 1| ^ 2 ≤ 1 := by rw [sq_abs]; nlinarith only [hb, sq_nonneg (x - q.center 0)]
        have habs : |y - q.center 1| ≤ 1 := by nlinarith only [hsq, abs_nonneg (y - q.center 1)]
        rcases abs_le.mp habs with ⟨a1, a2⟩; exact ⟨by linarith, by linarith⟩
      calc _ ≤ ∫⁻ y : ℝ, ({y' : ℝ | (horizSlice q y').Nonempty}).indicator (fun _ => ENNReal.ofReal ((sinTilt q.angle) ^ 2)) y :=
            setLIntegral_le_lintegral _ _
        _ = ENNReal.ofReal ((sinTilt q.angle) ^ 2) * volume {y' : ℝ | (horizSlice q y').Nonempty} := by
            rw [lintegral_indicator (hhit_meas q), setLIntegral_const]
        _ ≤ ENNReal.ofReal ((sinTilt q.angle) ^ 2) * volume (Set.Icc (q.center 1 - 1) (q.center 1 + 1)) :=
            mul_le_mul_of_nonneg_left (measure_mono hsub) bot_le
        _ = ENNReal.ofReal (2 * (sinTilt q.angle) ^ 2) := by
            rw [Real.volume_Icc, ← ENNReal.ofReal_mul (sq_nonneg _)]; congr 1; ring
    have hv_m : Measurable (fun y : ℝ => volume (vSlice y)) := by
      let SV2 : Set (ℝ × ℝ) := (Set.Icc (0 : ℝ) L ×ˢ Set.univ) ∩ (fun p : ℝ × ℝ => vec2 p.1 p.2) ⁻¹' P.void
      have heq : (fun y : ℝ => volume (vSlice y)) = fun y => ∫⁻ x : ℝ, SV2.indicator (1 : ℝ × ℝ → ℝ≥0∞) (x, y) := funext fun y => by
        rw [← lintegral_indicator_one (hvSlice_m y)]
        refine lintegral_congr fun x => ?_
        by_cases hm : x ∈ vSlice y
        · rw [Set.indicator_of_mem hm, Set.indicator_of_mem (show (x, y) ∈ SV2 from ⟨⟨hm.1, Set.mem_univ y⟩, hm.2⟩)]; rfl
        · rw [Set.indicator_of_notMem hm, Set.indicator_of_notMem (fun (h : (x, y) ∈ SV2) => hm ⟨h.1.1, h.2⟩)]
      rw [heq]
      exact Measurable.lintegral_prod_left' (measurable_const.indicator
        ((measurableSet_Icc.prod MeasurableSet.univ).inter (hvoid_m.preimage hvec_c.measurable)))
    have hhalf_mul : ENNReal.ofReal (1 / 2) * volume badLow ≤ ENNReal.ofReal (D + 2 * C_sob * D ^ 2) := by
      calc ENNReal.ofReal (1 / 2) * volume badLow
          = ∫⁻ _y in badLow, ENNReal.ofReal (1 / 2) := (setLIntegral_const _ _).symm
        _ ≤ ∫⁻ y in badLow, (volume (vSlice y) + ∑ q ∈ P.squares,
              ({y' : ℝ | (horizSlice q y').Nonempty}).indicator (fun _ => ENNReal.ofReal ((sinTilt q.angle) ^ 2)) y) :=
            setLIntegral_mono' hbadLow_meas hbadLow_pt
        _ ≤ ∫⁻ y in Set.Icc (0 : ℝ) L, (volume (vSlice y) + ∑ q ∈ P.squares,
              ({y' : ℝ | (horizSlice q y').Nonempty}).indicator (fun _ => ENNReal.ofReal ((sinTilt q.angle) ^ 2)) y) :=
            lintegral_mono_set fun y hy => hy.1
        _ = (∫⁻ y in Set.Icc (0 : ℝ) L, volume (vSlice y)) +
              ∑ q ∈ P.squares, ∫⁻ y in Set.Icc (0 : ℝ) L,
                ({y' : ℝ | (horizSlice q y').Nonempty}).indicator (fun _ => ENNReal.ofReal ((sinTilt q.angle) ^ 2)) y := by
            rw [lintegral_add_left hv_m, lintegral_finset_sum_meas P.squares fun q _ => measurable_const.indicator (hhit_meas q)]
        _ ≤ ENNReal.ofReal D + ∑ q ∈ P.squares, ENNReal.ofReal (2 * (sinTilt q.angle) ^ 2) :=
            add_le_add hv_int (Finset.sum_le_sum hs_int)
        _ = ENNReal.ofReal (D + 2 * ∑ q ∈ P.squares, (sinTilt q.angle) ^ 2) := by
            rw [← ENNReal.ofReal_sum_of_nonneg fun _ _ => by positivity, ← Finset.mul_sum,
              ← ENNReal.ofReal_add hD_pos.le (by positivity)]
        _ ≤ ENNReal.ofReal (D + 2 * C_sob * D ^ 2) :=
            ENNReal.ofReal_le_ofReal (by linarith only [tilt_energy_bound hL P])
    have hmul2 := mul_le_mul_of_nonneg_left hhalf_mul (bot_le : (0 : ℝ≥0∞) ≤ ENNReal.ofReal 2)
    rw [← mul_assoc, ← ENNReal.ofReal_mul (by norm_num), show (2 : ℝ) * (1 / 2) = 1 by norm_num,
      ENNReal.ofReal_one, one_mul, ← ENNReal.ofReal_mul (by norm_num)] at hmul2
    exact hmul2.trans (ENNReal.ofReal_le_ofReal (by linarith only [hbigD]))
  -- Define `M_mid = ⋃_{m < k - 1} [m + 3/8, m + 5/8]` and `G_mid = M_mid \ badLow`
  let M_mid : Set ℝ := ⋃ m ∈ Finset.range (k - 1), Set.Icc ((m : ℝ) + 3 / 8) ((m : ℝ) + 5 / 8)
  let G_mid : Set ℝ := M_mid \ badLow
  have hM_sub : M_mid ⊆ Set.Icc (0 : ℝ) L := fun y hy => by
    simp only [M_mid, Set.mem_iUnion, Finset.mem_range, exists_prop] at hy
    rcases hy with ⟨m, hm, hmy⟩
    have hm_le : (m : ℝ) + 1 ≤ (k : ℝ) - 1 := by
      have : m + 1 ≤ k - 1 := hm
      have h1 : ((m + 1 : ℕ) : ℝ) ≤ ((k - 1 : ℕ) : ℝ) := by exact_mod_cast this
      rw [Nat.cast_add, Nat.cast_one, Nat.cast_sub (by omega : 1 ≤ k), Nat.cast_one] at h1; exact h1
    exact ⟨by linarith [hmy.1, Nat.cast_nonneg (α := ℝ) m], by dsimp only [L]; linarith [hmy.2, hm_le, hδ1]⟩
  have hM_disj : (Finset.range (k - 1) : Set ℕ).PairwiseDisjoint fun m => Set.Icc ((m : ℝ) + 3 / 8) ((m : ℝ) + 5 / 8) := by
    intro m1 _ m2 _ hne; change Disjoint _ _; rw [Set.disjoint_left]; intro y h1 h2
    rcases lt_or_gt_of_ne hne with hlt | hgt
    · have : (m1 : ℝ) + 1 ≤ (m2 : ℝ) := by exact_mod_cast hlt
      linarith only [h1.2, h2.1, this]
    · have : (m2 : ℝ) + 1 ≤ (m1 : ℝ) := by exact_mod_cast hgt
      linarith only [h2.2, h1.1, this]
  have hM_vol : volume M_mid = ENNReal.ofReal ((1 / 4 : ℝ) * ((k : ℝ) - 1)) := by
    rw [measure_biUnion_finset hM_disj fun _ _ => measurableSet_Icc]
    have h1 : ∀ m ∈ Finset.range (k - 1), volume (Set.Icc ((m : ℝ) + 3 / 8) ((m : ℝ) + 5 / 8)) = ENNReal.ofReal (1 / 4) := fun m _ => by
      rw [Real.volume_Icc]; congr 1; ring
    rw [Finset.sum_congr rfl h1, Finset.sum_const, Finset.card_range, nsmul_eq_mul,
      ← ENNReal.ofReal_natCast, ← ENNReal.ofReal_mul (Nat.cast_nonneg _),
      Nat.cast_sub (by omega : 1 ≤ k), Nat.cast_one]; congr 1; ring
  have hG_vol_ge : ENNReal.ofReal ((1 / 8 : ℝ) * (k : ℝ)) ≤ volume G_mid := by
    have hsub : M_mid ⊆ G_mid ∪ badLow := fun y hy => by
      by_cases hb : y ∈ badLow; exact Or.inr hb; exact Or.inl ⟨hy, hb⟩
    have hle := (measure_mono (μ := volume) hsub).trans (measure_union_le G_mid badLow)
    rw [hM_vol] at hle
    have hle2 : ENNReal.ofReal ((1 / 8 : ℝ) * (k : ℝ)) + ENNReal.ofReal ((1 / 16 : ℝ) * (k : ℝ)) ≤
        volume G_mid + ENNReal.ofReal ((1 / 16 : ℝ) * (k : ℝ)) := by
      have h1 : ENNReal.ofReal ((1 / 8 : ℝ) * (k : ℝ)) + ENNReal.ofReal ((1 / 16 : ℝ) * (k : ℝ)) ≤
          ENNReal.ofReal ((1 / 4 : ℝ) * ((k : ℝ) - 1)) := by
        rw [← ENNReal.ofReal_add (by positivity) (by positivity)]
        exact ENNReal.ofReal_le_ofReal (by linarith only [hk16R])
      exact (h1.trans hle).trans (add_le_add le_rfl hbadLow_vol)
    exact (ENNReal.add_le_add_iff_right ENNReal.ofReal_ne_top).mp hle2
  -- Corner zone `C_q` covers `G_mid` via `Q_res`
  let cornerZone : UnitSquare → Set ℝ := fun q =>
    {y : ℝ | (cosTilt q.angle - sinTilt q.angle) / 2 ≤ |y - q.center 1| ∧
             |y - q.center 1| < (cosTilt q.angle + sinTilt q.angle) / 2}
  have hC_vol : ∀ q : UnitSquare, volume (cornerZone q) ≤ ENNReal.ofReal (2 * sinTilt q.angle) := fun q => by
    let a := (cosTilt q.angle - sinTilt q.angle) / 2
    let b := (cosTilt q.angle + sinTilt q.angle) / 2
    have hsub : cornerZone q ⊆ Set.Icc (q.center 1 + a) (q.center 1 + b) ∪ Set.Icc (q.center 1 - b) (q.center 1 - a) := fun y hy => by
      simp only [cornerZone, Set.mem_ofPred_eq] at hy
      dsimp only [a, b]
      rcases le_total (q.center 1) y with h | h
      · left; rw [abs_of_nonneg (by linarith)] at hy; exact ⟨by linarith [hy.1], by linarith [hy.2]⟩
      · right; rw [abs_of_nonpos (by linarith)] at hy; exact ⟨by linarith [hy.2], by linarith [hy.1]⟩
    calc volume (cornerZone q)
        ≤ volume (Set.Icc (q.center 1 + a) (q.center 1 + b)) + volume (Set.Icc (q.center 1 - b) (q.center 1 - a)) :=
          (measure_mono hsub).trans (measure_union_le _ _)
      _ = ENNReal.ofReal (sinTilt q.angle) + ENNReal.ofReal (sinTilt q.angle) := by
          rw [Real.volume_Icc, Real.volume_Icc]; dsimp only [a, b]; congr 2 <;> ring
      _ = ENNReal.ofReal (2 * sinTilt q.angle) := by
          rw [← ENNReal.ofReal_add (sinTilt_bounds _).1 (sinTilt_bounds _).1]; congr 1; ring
  let Q_res : Finset UnitSquare := P.squares.filter fun q => (cornerZone q ∩ G_mid).Nonempty
  have hG_covered : G_mid ⊆ ⋃ q ∈ Q_res, cornerZone q := fun y hy => by
    have hyIcc : y ∈ Set.Icc (0 : ℝ) L := hM_sub hy.1
    have hcard_ge : k ≤ (hitSet y).card := by
      have hnot : ¬ (hitSet y).card ≤ k - 1 := fun h => hy.2 ⟨hyIcc, h⟩
      omega
    have hdisj_h : (hitSet y : Set UnitSquare).PairwiseDisjoint fun q => horizSlice q y := fun q1 h1 q2 h2 hne => by
      change Disjoint _ _; rw [Set.disjoint_left]; intro x hx1 hx2
      exact Set.disjoint_left.mp (P.pairwiseDisjoint (Finset.mem_filter.mp h1).1 (Finset.mem_filter.mp h2).1 hne) hx1 hx2
    have hsum_le_L : ∑ q ∈ hitSet y, (volume (horizSlice q y)).toReal ≤ L := by
      have hsub_I : ⋃ q ∈ hitSet y, horizSlice q y ⊆ Set.Icc (0 : ℝ) L := fun x hx => by
        simp only [Set.mem_iUnion, exists_prop] at hx
        rcases hx with ⟨q, hq, hxq⟩
        have hb := P.inBox q (Finset.mem_filter.mp hq).1 (vec2 x y) hxq
        exact ⟨hb.1, hb.2.1⟩
      have hmeas_sum : ∑ q ∈ hitSet y, volume (horizSlice q y) ≤ ENNReal.ofReal L := by
        rw [← measure_biUnion_finset hdisj_h fun q _ => (openRegion_slice_props q).1 y,
          show ENNReal.ofReal L = volume (Set.Icc (0 : ℝ) L) by rw [Real.volume_Icc, sub_zero]]
        exact measure_mono hsub_I
      have hto := ENNReal.toReal_mono ENNReal.ofReal_ne_top hmeas_sum
      rw [ENNReal.toReal_ofReal hL.le, ENNReal.toReal_sum fun q _ => by
        have hv := ((openRegion_slice_props q).2.2.2.1 y).1
        exact (hv.trans_lt ENNReal.ofReal_lt_top).ne] at hto
      exact hto
    have hex_small : ∃ q ∈ hitSet y, (volume (horizSlice q y)).toReal < 1 := by
      by_contra hall; push Not at hall
      have hge : ((hitSet y).card : ℝ) ≤ ∑ q ∈ hitSet y, (volume (horizSlice q y)).toReal := by
        calc ((hitSet y).card : ℝ) = ∑ _q ∈ hitSet y, (1 : ℝ) := by rw [Finset.sum_const, nsmul_eq_mul, mul_one]
          _ ≤ ∑ q ∈ hitSet y, (volume (horizSlice q y)).toReal := Finset.sum_le_sum hall
      have hk_le : (k : ℝ) ≤ ((hitSet y).card : ℝ) := by exact_mod_cast hcard_ge
      dsimp only [L] at hsum_le_L; linarith only [hk_le, hge, hsum_le_L, hδ0]
    rcases hex_small with ⟨q, hq, hq_lt1⟩
    have hqP : q ∈ P.squares := (Finset.mem_filter.mp hq).1
    have hq_ne : (horizSlice q y).Nonempty := (Finset.mem_filter.mp hq).2
    have hq_open : IsOpen (horizSlice q y) :=
      q.openRegion_isOpen.preimage (hvec_c.comp (continuous_id.prodMk continuous_const))
    have hq_vol_pos : 0 < (volume (horizSlice q y)).toReal := by
      have hpos : 0 < volume (horizSlice q y) := hq_open.measure_pos volume hq_ne
      have hfin : volume (horizSlice q y) ≠ ⊤ := (((openRegion_slice_props q).2.2.2.1 y).1.trans_lt ENNReal.ofReal_lt_top).ne
      exact ENNReal.toReal_pos hpos.ne' hfin
    have hcy : y ∈ cornerZone q := ((openRegion_slice_props q).2.2.2.1 y).2.2 hq_vol_pos hq_lt1
    simp only [Set.mem_iUnion, exists_prop]
    exact ⟨q, Finset.mem_filter.mpr ⟨hqP, ⟨y, hcy, hy⟩⟩, hcy⟩
  have hk_le_Qres : (1 / 8 : ℝ) * (k : ℝ) ≤ ∑ q ∈ Q_res, 2 * sinTilt q.angle := by
    have he : ENNReal.ofReal ((1 / 8 : ℝ) * (k : ℝ)) ≤ ENNReal.ofReal (∑ q ∈ Q_res, 2 * sinTilt q.angle) := by
      calc ENNReal.ofReal ((1 / 8 : ℝ) * (k : ℝ))
          ≤ volume G_mid := hG_vol_ge
        _ ≤ volume (⋃ q ∈ Q_res, cornerZone q) := measure_mono hG_covered
        _ ≤ ∑ q ∈ Q_res, volume (cornerZone q) := measure_biUnion_finset_le _ _
        _ ≤ ∑ q ∈ Q_res, ENNReal.ofReal (2 * sinTilt q.angle) := Finset.sum_le_sum fun q _ => hC_vol q
        _ = ENNReal.ofReal (∑ q ∈ Q_res, 2 * sinTilt q.angle) :=
            (ENNReal.ofReal_sum_of_nonneg fun q _ => mul_nonneg (by norm_num) (sinTilt_bounds _).1).symm
    exact (ENNReal.ofReal_le_ofReal_iff (Finset.sum_nonneg fun q _ => mul_nonneg (by norm_num) (sinTilt_bounds _).1)).mp he
  -- Split `Q_res` at `sinTilt q.angle ≤ 1 / 100`
  let Q_big := Q_res.filter fun q => 1 / 100 < sinTilt q.angle
  let Q_small := Q_res.filter fun q => sinTilt q.angle ≤ 1 / 100
  have hQ_split : ∑ q ∈ Q_res, 2 * sinTilt q.angle =
      (∑ q ∈ Q_big, 2 * sinTilt q.angle) + ∑ q ∈ Q_small, 2 * sinTilt q.angle := by
    rw [← Finset.sum_filter_add_sum_filter_not Q_res (fun q => 1 / 100 < sinTilt q.angle)]
    congr 2; ext q; simp only [Q_small, Finset.mem_filter, not_lt]
  have hQbig_le : ∑ q ∈ Q_big, 2 * sinTilt q.angle ≤ (200 * C_sob / c_floor) * D ^ ((8 : ℝ) / 3) := by
    have h1 : ∑ q ∈ Q_big, 2 * sinTilt q.angle ≤ 200 * ∑ q ∈ P.squares, (sinTilt q.angle) ^ 2 := by
      rw [Finset.mul_sum]
      calc ∑ q ∈ Q_big, 2 * sinTilt q.angle
          ≤ ∑ q ∈ Q_big, 200 * (sinTilt q.angle) ^ 2 := Finset.sum_le_sum fun q hq => by
            have hgt := (Finset.mem_filter.mp hq).2; nlinarith only [hgt]
        _ ≤ ∑ q ∈ P.squares, 200 * (sinTilt q.angle) ^ 2 :=
            Finset.sum_le_sum_of_subset_of_nonneg ((Finset.filter_subset _ _).trans (Finset.filter_subset _ _)) fun _ _ _ => by positivity
    have hD2_le : D ^ 2 ≤ (1 / c_floor) * D ^ ((8 : ℝ) / 3) := by
      have h1' : (1 : ℝ) ≤ (D / c_floor) ^ ((2 : ℝ) / 3) :=
        Real.one_le_rpow ((one_le_div c_floor_pos).mpr hD_floor) (by norm_num)
      have hcf23 : c_floor ≤ c_floor ^ ((2 : ℝ) / 3) := by
        conv_lhs => rw [← Real.rpow_one c_floor]
        exact Real.rpow_le_rpow_of_exponent_ge c_floor_pos hcf_le1 (by norm_num)
      have hD83 : D ^ 2 * D ^ ((2 : ℝ) / 3) = D ^ ((8 : ℝ) / 3) := by
        rw [← Real.rpow_natCast D 2, ← Real.rpow_add hD_pos]; norm_num
      calc D ^ 2 ≤ D ^ 2 * (D / c_floor) ^ ((2 : ℝ) / 3) := le_mul_of_one_le_right (sq_nonneg D) h1'
        _ = D ^ ((8 : ℝ) / 3) / c_floor ^ ((2 : ℝ) / 3) := by rw [Real.div_rpow hD_pos.le c_floor_pos.le, mul_div_assoc', hD83]
        _ ≤ D ^ ((8 : ℝ) / 3) / c_floor := div_le_div_of_nonneg_left (Real.rpow_nonneg hD_pos.le _) c_floor_pos hcf23
        _ = (1 / c_floor) * D ^ ((8 : ℝ) / 3) := by ring
    have hsob := tilt_energy_bound hL P
    have h2 : 200 * (C_sob * D ^ 2) ≤ (200 * C_sob / c_floor) * D ^ ((8 : ℝ) / 3) := by
      have hm := mul_le_mul_of_nonneg_left hD2_le (by have := C_sob_pos; positivity : (0 : ℝ) ≤ 200 * C_sob)
      linarith only [hm, show 200 * C_sob * (1 / c_floor * D ^ ((8 : ℝ) / 3)) = 200 * C_sob / c_floor * D ^ ((8 : ℝ) / 3) by ring]
    linarith only [h1, hsob, h2]
  -- Bound `Q_small`: every `q ∈ Q_small` lies inside `{(x, y) ∈ box0L L | x ∈ Z_vert P y (1/8)}`
  have hQsmall_le : ∑ q ∈ Q_small, 2 * sinTilt q.angle ≤ 32 * C_def * C_con * D ^ ((8 : ℝ) / 3) := by
    have hdef := (phase_defect_area_bound hk hδ0 hδ1 P (by norm_num : (0 : ℝ) < 1 / 8)).2
    have hu_props := uHoriz_uVert_props P
    have hsT := sTilde_props hL P
    let supY_s : ℝ → ℝ := fun y => (1 / 2 : ℝ) * ∫ s : ℝ, |sTilde_d1 P 0 (vec2 s y)|
    have hsupY_nn : ∀ y, 0 ≤ supY_s y := fun y => mul_nonneg (by norm_num) (integral_nonneg fun _ => abs_nonneg _)
    have hdsT_prod : Integrable (fun p : ℝ × ℝ => |sTilde_d1 P 0 (vec2 p.1 p.2)|) volume := by
      have h := fin2EquivProd_measurePreserving.symm.integrable_comp_of_integrable (hsT.2.2.2.2.2.2.1 0).1.abs
      refine h.congr (Eventually.of_forall fun p => ?_)
      have heq : fin2EquivProd.symm p = vec2 p.1 p.2 := by ext i; fin_cases i <;> rfl
      rw [Function.comp_apply, heq]
    have hsupY_int : Integrable supY_s volume ∧ ∫ y, supY_s y ≤ (1 / 2 : ℝ) * C_con * D := by
      refine ⟨(Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hdsT_prod).integral_prod_right.const_mul (1 / 2 : ℝ), ?_⟩
      dsimp only [supY_s]
      rw [integral_const_mul, ← integral_prod_symm (f := fun p : ℝ × ℝ => |sTilde_d1 P 0 (vec2 p.1 p.2)|)
        (Measure.volume_eq_prod (α := ℝ) (β := ℝ) ▸ hdsT_prod), ← Measure.volume_eq_prod,
        ← fin2EquivProd_measurePreserving.integral_comp' (g := fun p : ℝ × ℝ => |sTilde_d1 P 0 (vec2 p.1 p.2)|)]
      have heq : ∫ x : Fin 2 → ℝ, |sTilde_d1 P 0 (vec2 (fin2EquivProd x).1 (fin2EquivProd x).2)| = ∫ x, |sTilde_d1 P 0 x| :=
        integral_congr_ae (Eventually.of_forall fun x => by dsimp only; rw [vec2_fin2EquivProd])
      rw [heq]; linarith only [(hsT.2.2.2.2.2.2.1 0).2]
    have hsT_le_supY : ∀ x y : ℝ, sTilde P (vec2 x y) ≤ supY_s y := fun x y => by
      have h1 := ftc_1d_abs_le_half_L1 (f := fun s => sTilde P (vec2 s y)) (f' := fun s => sTilde_d1 P 0 (vec2 s y))
        (R := L + 3) (by linarith)
        (fun s => by
          have h0 : HasDerivAt (fun r : ℝ => sTilde P (vec2 s y + r • stdBasis2 0)) (sTilde_d1 P 0 (vec2 s y)) (s - s) := by
            simpa only [sub_self] using hsT.2.2.2.2.2.1 0 (vec2 s y)
          have hg : HasDerivAt (fun r : ℝ => r - s) 1 s := by simpa using (hasDerivAt_id' s).sub_const s
          have hc := HasDerivAt.comp (h := fun r : ℝ => r - s) s h0 hg
          change HasDerivAt (fun r => sTilde P (vec2 s y + (r - s) • stdBasis2 0)) _ s at hc
          have hfn : (fun r => sTilde P (vec2 s y + (r - s) • stdBasis2 0)) = fun r => sTilde P (vec2 r y) := funext fun r => by
            congr 1; ext i; fin_cases i <;> simp [vec2, stdBasis2]
          rw [hfn] at hc; exact hc.congr_deriv (mul_one _))
        ((hsT.2.1 0).comp (hvec_c.comp (continuous_id.prodMk continuous_const)))
        (fun s hs => hsT.2.2.2.1 (vec2 s y) (le_trans (by rw [vec2_zero]; linarith) (le_max_left _ _))) x
      rw [abs_of_nonneg (hsT.2.2.1 _).1] at h1; exact h1
    have hQsmall_in_Z : ∀ q ∈ Q_small, ∀ p ∈ q.openRegion, p 0 ∈ Z_vert P (p 1) (1 / 8) := fun q hq p hp => by
      have hqR := (Finset.mem_filter.mp hq).1
      have hqP : q ∈ P.squares := (Finset.mem_filter.mp hqR).1
      have hqs : sinTilt q.angle ≤ 1 / 100 := (Finset.mem_filter.mp hq).2
      rcases (Finset.mem_filter.mp hqR).2 with ⟨y_star, hy_c, hy_g⟩
      have hbox := P.inBox q hqP p hp
      refine ⟨⟨hbox.1, hbox.2.1⟩, ?_⟩
      have hM : y_star ∈ M_mid := hy_g.1
      simp only [M_mid, Set.mem_iUnion, Finset.mem_range, exists_prop] at hM
      rcases hM with ⟨m, _, hmy⟩
      have hcs := cosTilt_sq_add_sinTilt_sq q.angle
      have hb := sinTilt_bounds q.angle
      have h1mc : 0 ≤ 1 - cosTilt q.angle ∧ 1 - cosTilt q.angle ≤ sinTilt q.angle := by
        have hnn : 0 ≤ cosTilt q.angle := le_trans (by positivity) hb.2.2.1
        exact ⟨by linarith only [hb.2.2.2], by nlinarith only [hcs, hnn, hb.1, hqs]⟩
      have hdy_mid : 49 / 100 ≤ |y_star - q.center 1| ∧ |y_star - q.center 1| ≤ 51 / 100 := by
        constructor <;> linarith only [hy_c.1, hy_c.2, h1mc.1, h1mc.2, hqs, hb.1]
      have hc1_near_int : ∃ n0 : ℤ, |q.center 1 - (n0 : ℝ)| ≤ 27 / 200 := by
        rcases le_total (q.center 1) y_star with hle | hle
        · rw [abs_of_nonneg (by linarith)] at hdy_mid
          refine ⟨(m : ℤ), abs_le.mpr ⟨by push_cast; linarith [hmy.1, hdy_mid.2], by push_cast; linarith [hmy.2, hdy_mid.1]⟩⟩
        · rw [abs_of_nonpos (by linarith)] at hdy_mid
          refine ⟨(m : ℤ) + 1, abs_le.mpr ⟨by push_cast; linarith [hmy.1, hdy_mid.1], by push_cast; linarith [hmy.2, hdy_mid.2]⟩⟩
      rcases hc1_near_int with ⟨n0, hn0⟩
      have hdrift : |(p 1 - q.canonLocal p 1) - q.center 1| ≤ 1 / 50 := by
        have hball := q.openRegion_subset_ball hp; unfold normSq2 at hball; simp only [Pi.sub_apply] at hball
        have hp0 : |p 0 - q.center 0| ≤ 1 := by
          have hsq : |p 0 - q.center 0| ^ 2 ≤ 1 := by rw [sq_abs]; nlinarith only [hball, sq_nonneg (p 1 - q.center 1)]
          nlinarith only [hsq, abs_nonneg (p 0 - q.center 0)]
        have hp1 : |p 1 - q.center 1| ≤ 1 := by
          have hsq : |p 1 - q.center 1| ^ 2 ≤ 1 := by rw [sq_abs]; nlinarith only [hball, sq_nonneg (p 0 - q.center 0)]
          nlinarith only [hsq, abs_nonneg (p 1 - q.center 1)]
        have hform : (p 1 - q.canonLocal p 1) - q.center 1 =
            signedSin q.angle * (p 0 - q.center 0) + (1 - cosTilt q.angle) * (p 1 - q.center 1) := by
          unfold UnitSquare.canonLocal; simp [vec2]; ring
        rw [hform]
        have htri := abs_add_le (signedSin q.angle * (p 0 - q.center 0)) ((1 - cosTilt q.angle) * (p 1 - q.center 1))
        rw [abs_mul, abs_mul, abs_signedSin_eq, abs_of_nonneg h1mc.1] at htri
        have ha := mul_le_mul (le_rfl : sinTilt q.angle ≤ sinTilt q.angle) hp0 (abs_nonneg _) hb.1
        have hb' := mul_le_mul h1mc.2 hp1 (abs_nonneg _) hb.1
        linarith only [htri, ha, hb', hqs]
      have hsep : ∀ n : ℤ, (1 / 4 : ℝ) ≤ |(p 1 - q.canonLocal p 1 - 1 / 2) - (n : ℝ)| := fun n => by
        have hint : (1 / 2 : ℝ) ≤ |(n0 : ℝ) - ((n : ℝ) + 1 / 2)| := by
          rcases le_or_gt n0 n with hle | hgt
          · have hR : (n0 : ℝ) ≤ (n : ℝ) := by exact_mod_cast hle
            rw [abs_of_nonpos (by linarith)]; linarith
          · have hR : (n : ℝ) + 1 ≤ (n0 : ℝ) := by exact_mod_cast hgt
            rw [abs_of_nonneg (by linarith)]; linarith
        have htri1 := abs_add_le ((n0 : ℝ) - q.center 1) (q.center 1 - (p 1 - q.canonLocal p 1))
        have htri2 := abs_add_le ((n0 : ℝ) - (p 1 - q.canonLocal p 1)) ((p 1 - q.canonLocal p 1 - 1 / 2) - (n : ℝ))
        have heq1 : ((n0 : ℝ) - q.center 1) + (q.center 1 - (p 1 - q.canonLocal p 1)) = (n0 : ℝ) - (p 1 - q.canonLocal p 1) := by ring
        have heq2 : ((n0 : ℝ) - (p 1 - q.canonLocal p 1)) + ((p 1 - q.canonLocal p 1 - 1 / 2) - (n : ℝ)) = (n0 : ℝ) - ((n : ℝ) + 1 / 2) := by ring
        rw [heq1, abs_sub_comm (n0 : ℝ) (q.center 1), abs_sub_comm (q.center 1) (p 1 - q.canonLocal p 1)] at htri1
        rw [heq2] at htri2
        linarith only [hint, htri1, htri2, hn0, hdrift]
      have hp_eq : vec2 (p 0) (p 1) = p := by ext i; fin_cases i <;> rfl
      rw [hp_eq, (hu_props.2.2.2.1 q hqP p hp).2]
      have hlb := norm_cexp_twoPi_sub_one_ge (d := 1 / 4) (by norm_num) (by norm_num) hsep
      have hnum : (1 / 8 : ℝ) ≤ 2 * (3 * (1 / 4 : ℝ) - (3 * (1 / 4 : ℝ)) ^ 3 / 6) := by norm_num
      simpa only [Complex.ofReal_sub, Complex.ofReal_div, Complex.ofReal_one, Complex.ofReal_ofNat] using hnum.trans hlb
    -- Integrate `8 * supY_s (p 1)` over `⋃ q ∈ Q_small, q.openRegion` via Tonelli
    let U : Set (Fin 2 → ℝ) := ⋃ q ∈ Q_small, q.openRegion
    have hU_m : MeasurableSet U := Finset.measurableSet_biUnion Q_small fun q _ => q.openRegion_measurableSet
    have hQsmall_disj : (Q_small : Set UnitSquare).PairwiseDisjoint UnitSquare.openRegion :=
      P.pairwiseDisjoint.subset ((Finset.filter_subset _ _).trans (Finset.filter_subset _ _))
    have hsum_e : ENNReal.ofReal (∑ q ∈ Q_small, 2 * sinTilt q.angle) ≤
        ENNReal.ofReal (32 * C_def * C_con * D ^ ((8 : ℝ) / 3)) := by
      have h1 : ENNReal.ofReal (∑ q ∈ Q_small, 2 * sinTilt q.angle) ≤ ∫⁻ p in U, ENNReal.ofReal (8 * supY_s (p 1)) := by
        rw [ENNReal.ofReal_sum_of_nonneg fun q _ => mul_nonneg (by norm_num) (sinTilt_bounds _).1,
          lintegral_biUnion_finset hQsmall_disj fun q _ => UnitSquare.openRegion_measurableSet q]
        refine Finset.sum_le_sum fun q hq => ?_
        have hqP : q ∈ P.squares := (Finset.mem_filter.mp (Finset.mem_filter.mp hq).1).1
        calc ENNReal.ofReal (2 * sinTilt q.angle)
            = ∫⁻ _p in q.openRegion, ENNReal.ofReal (2 * sinTilt q.angle) := by
              rw [setLIntegral_const, q.volume_openRegion, mul_one]
          _ ≤ ∫⁻ p in q.openRegion, ENNReal.ofReal (8 * supY_s (p 1)) :=
              setLIntegral_mono' q.openRegion_measurableSet fun p hp => ENNReal.ofReal_le_ofReal (by
                have hqd := hsT.2.2.2.2.2.2.2.1 q hqP p hp
                have hsup := hsT_le_supY (p 0) (p 1)
                have hpeq : vec2 (p 0) (p 1) = p := by ext i; fin_cases i <;> rfl
                rw [hpeq] at hsup; linarith only [hqd, hsup])
      refine h1.trans ?_
      have hsupY_m : Measurable (fun p : Fin 2 → ℝ => U.indicator (fun z => ENNReal.ofReal (8 * supY_s (z 1))) p) := by
        have hm1 : Measurable supY_s :=
          measurable_const.mul (StronglyMeasurable.integral_prod_right
            (f := fun y s => |sTilde_d1 P 0 (vec2 s y)|)
            ((hsT.2.1 0).comp (hvec_c.comp continuous_swap)).abs.stronglyMeasurable).measurable
        exact (ENNReal.measurable_ofReal.comp (measurable_const.mul (hm1.comp (measurable_pi_apply 1)))).indicator hU_m
      rw [← lintegral_indicator hU_m]
      have hcongr : ∫⁻ p : ℝ × ℝ, U.indicator (fun z => ENNReal.ofReal (8 * supY_s (z 1))) (vec2 p.1 p.2) =
          ∫⁻ p : Fin 2 → ℝ, U.indicator (fun z => ENNReal.ofReal (8 * supY_s (z 1))) p := by
        have hc := fin2EquivProd_measurePreserving.lintegral_comp_emb fin2EquivProd.measurableEmbedding
          (fun p : ℝ × ℝ => U.indicator (fun z => ENNReal.ofReal (8 * supY_s (z 1))) (vec2 p.1 p.2))
        rw [← hc]; refine lintegral_congr fun p => ?_; rw [vec2_fin2EquivProd]
      rw [← hcongr, Measure.volume_eq_prod,
        lintegral_prod_symm (f := fun p : ℝ × ℝ => U.indicator (fun z => ENNReal.ofReal (8 * supY_s (z 1))) (vec2 p.1 p.2))
          (hsupY_m.comp hvec_c.measurable).aemeasurable]
      have hslice_y : ∀ y : ℝ, ∫⁻ x : ℝ, U.indicator (fun z => ENNReal.ofReal (8 * supY_s (z 1))) (vec2 x y) ≤
          ENNReal.ofReal (64 * C_def * D ^ ((5 : ℝ) / 3)) * ENNReal.ofReal (supY_s y) := fun y => by
        by_cases hy : y ∈ Set.Icc (0 : ℝ) L
        · have hpt_x : ∀ x : ℝ, U.indicator (fun z => ENNReal.ofReal (8 * supY_s (z 1))) (vec2 x y) ≤
              (Z_vert P y (1 / 8)).indicator (fun _ => ENNReal.ofReal (8 * supY_s y)) x := fun x => by
            by_cases hm : vec2 x y ∈ U
            · simp only [U, Set.mem_iUnion, exists_prop] at hm
              rcases hm with ⟨q, hq, hxq⟩
              have hz : x ∈ Z_vert P y (1 / 8) := by
                have h := hQsmall_in_Z q hq (vec2 x y) hxq; simpa only [vec2_zero, vec2_one] using h
              rw [Set.indicator_of_mem (Set.mem_iUnion₂.mpr ⟨q, hq, hxq⟩), Set.indicator_of_mem hz, vec2_one]
            · rw [Set.indicator_of_notMem hm]; exact bot_le
          calc ∫⁻ x : ℝ, U.indicator (fun z => ENNReal.ofReal (8 * supY_s (z 1))) (vec2 x y)
              ≤ ∫⁻ x : ℝ, (Z_vert P y (1 / 8)).indicator (fun _ => ENNReal.ofReal (8 * supY_s y)) x := lintegral_mono hpt_x
            _ = ENNReal.ofReal (8 * supY_s y) * volume (Z_vert P y (1 / 8)) := by
                rw [lintegral_indicator (hdef y hy).1, setLIntegral_const]
            _ ≤ ENNReal.ofReal (8 * supY_s y) * ENNReal.ofReal ((C_def / (1 / 8 : ℝ)) * D ^ ((5 : ℝ) / 3)) :=
                mul_le_mul_of_nonneg_left (hdef y hy).2 bot_le
            _ = ENNReal.ofReal (64 * C_def * D ^ ((5 : ℝ) / 3)) * ENNReal.ofReal (supY_s y) := by
                rw [ENNReal.ofReal_mul (by norm_num), mul_comm (ENNReal.ofReal 8), mul_assoc,
                  ← ENNReal.ofReal_mul (by norm_num), mul_comm (ENNReal.ofReal (supY_s y))]
                congr 2; ring
        · have hzero : ∀ x : ℝ, U.indicator (fun z => ENNReal.ofReal (8 * supY_s (z 1))) (vec2 x y) = 0 := fun x =>
            Set.indicator_of_notMem (fun hm => by
              simp only [U, Set.mem_iUnion, exists_prop] at hm
              rcases hm with ⟨q, hq, hxq⟩
              have hqP : q ∈ P.squares := (Finset.mem_filter.mp (Finset.mem_filter.mp hq).1).1
              have hb := P.inBox q hqP (vec2 x y) hxq
              exact hy ⟨hb.2.2.1, hb.2.2.2⟩) _
          simp_rw [hzero]; simp
      calc _ ≤ ∫⁻ y : ℝ, ENNReal.ofReal (64 * C_def * D ^ ((5 : ℝ) / 3)) * ENNReal.ofReal (supY_s y) := lintegral_mono hslice_y
        _ = ENNReal.ofReal (64 * C_def * D ^ ((5 : ℝ) / 3)) * ∫⁻ y : ℝ, ENNReal.ofReal (supY_s y) :=
            lintegral_const_mul' _ _ ENNReal.ofReal_ne_top
        _ ≤ ENNReal.ofReal (64 * C_def * D ^ ((5 : ℝ) / 3)) * ENNReal.ofReal ((1 / 2 : ℝ) * C_con * D) := by
            rw [← ofReal_integral_eq_lintegral_ofReal hsupY_int.1 (Eventually.of_forall hsupY_nn)]
            exact mul_le_mul_of_nonneg_left (ENNReal.ofReal_le_ofReal hsupY_int.2) bot_le
        _ = ENNReal.ofReal (32 * C_def * C_con * D ^ ((8 : ℝ) / 3)) := by
            rw [← ENNReal.ofReal_mul (by have := C_def_pos; positivity)]
            congr 1
            have hD83 : D ^ ((5 : ℝ) / 3) * D = D ^ ((8 : ℝ) / 3) := by
              conv_lhs => arg 2; rw [← Real.rpow_one D]
              rw [← Real.rpow_add hD_pos]; norm_num
            linear_combination (32 * C_def * C_con) * hD83
    exact (ENNReal.ofReal_le_ofReal_iff (by have := C_def_pos; have := C_con_pos; positivity)).mp hsum_e
  -- Rearrange `(1 / 8) * k ≤ (200 * C_sob / c_floor + 32 * C_def * C_con) * D^(8/3)`
  have hM_pos : 0 < 1600 * C_sob / c_floor + 256 * C_def * C_con + 1 := by
    have := C_sob_pos; have := c_floor_pos; have := C_def_pos; have := C_con_pos; positivity
  have hD83_ge : (k : ℝ) / (1600 * C_sob / c_floor + 256 * C_def * C_con + 1) ≤ D ^ ((8 : ℝ) / 3) := by
    rw [div_le_iff₀ hM_pos]
    have hnn : 0 ≤ D ^ ((8 : ℝ) / 3) := Real.rpow_nonneg hD_pos.le _
    have hmul_eq : D ^ ((8 : ℝ) / 3) * (1600 * C_sob / c_floor + 256 * C_def * C_con + 1) =
        8 * ((200 * C_sob / c_floor) * D ^ ((8 : ℝ) / 3) + 32 * C_def * C_con * D ^ ((8 : ℝ) / 3)) +
        D ^ ((8 : ℝ) / 3) := by ring
    linarith only [hk_le_Qres, hQ_split, hQbig_le, hQsmall_le, hnn, hmul_eq]
  have hc1 : c_phase1 ≤ 1 / (1600 * C_sob / c_floor + 256 * C_def * C_con + 1) :=
    (min_le_right _ _).trans ((min_le_right _ _).trans (min_le_right _ _))
  have hc1_le1 : c_phase1 ≤ 1 := hc1.trans (div_le_one_of_le₀ (by
    have := C_sob_pos; have := c_floor_pos; have := C_def_pos; have := C_con_pos; linarith [div_nonneg (mul_nonneg (by norm_num : (0 : ℝ) ≤ 1600) C_sob_pos.le) c_floor_pos.le, mul_nonneg (mul_nonneg (by norm_num : (0 : ℝ) ≤ 256) C_def_pos.le) C_con_pos.le]) hM_pos.le)
  have hc1_pow : c_phase1 ^ ((8 : ℝ) / 3) ≤ 1 / (1600 * C_sob / c_floor + 256 * C_def * C_con + 1) := by
    calc c_phase1 ^ ((8 : ℝ) / 3) ≤ c_phase1 ^ (1 : ℝ) := Real.rpow_le_rpow_of_exponent_ge c_phase1_pos hc1_le1 (by norm_num)
      _ = c_phase1 := Real.rpow_one _
      _ ≤ 1 / (1600 * C_sob / c_floor + 256 * C_def * C_con + 1) := hc1
  have hpow_le : (c_phase1 * (k : ℝ) ^ ((3 : ℝ) / 8)) ^ ((8 : ℝ) / 3) ≤ D ^ ((8 : ℝ) / 3) := by
    rw [Real.mul_rpow c_phase1_pos.le (Real.rpow_nonneg hk_pos.le _), ← Real.rpow_mul hk_pos.le,
      show (3 : ℝ) / 8 * (8 / 3) = 1 by norm_num, Real.rpow_one]
    calc c_phase1 ^ ((8 : ℝ) / 3) * (k : ℝ)
        ≤ (1 / (1600 * C_sob / c_floor + 256 * C_def * C_con + 1)) * (k : ℝ) := mul_le_mul_of_nonneg_right hc1_pow hk_pos.le
      _ = (k : ℝ) / (1600 * C_sob / c_floor + 256 * C_def * C_con + 1) := by ring
      _ ≤ D ^ ((8 : ℝ) / 3) := hD83_ge
  exact (Real.rpow_le_rpow_iff (mul_nonneg c_phase1_pos.le (Real.rpow_nonneg hk_pos.le _)) hD_pos.le (by norm_num : (0 : ℝ) < 8 / 3)).mp hpow_le

/-! ## Section 3: Phase II Lower Bound (`min(k δ, k^(6/11) δ^(3/11))`) -/

/-- **Phase II Lower Bound (`phase_II_lower_bound`)**: for every integer `k ≥ 2`, `δ ∈ (0, 35/100]`,
and packing `P : Packing (k - δ)`, `c_phase2 * min (k * δ) (k^(6/11) * δ^(3/11)) ≤ wastedArea P`. -/
theorem phase_II_lower_bound {k : ℕ} (hk : 2 ≤ k) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 35 / 100)
    (P : Packing ((k : ℝ) - δ)) :
    c_phase2 * min ((k : ℝ) * δ) ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) ≤ wastedArea P := by
  classical
  let L : ℝ := (k : ℝ) - δ
  let D : ℝ := wastedArea P
  have hkR : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hk_pos : (0 : ℝ) < (k : ℝ) := by linarith only [hkR]
  have hδhalf : δ ≤ 1 / 2 := hδ1.trans (by norm_num)
  have hL_ge : (1 / 2 : ℝ) * (k : ℝ) ≤ L := by dsimp only [L]; linarith only [hkR, hδhalf]
  have hL : 0 < L := by linarith only [hL_ge, hk_pos]
  have hD_floor : c_floor ≤ D := wastedArea_pos_floor hk hδ0 hδhalf P
  have hD_pos : 0 < D := lt_of_lt_of_le c_floor_pos hD_floor
  let τ : ℝ := 4 * C_AS * D / L
  let a : ℝ := 32 * τ
  have hτ0 : 0 < τ := by dsimp only [τ]; have := C_AS_pos; positivity
  have ha0 : 0 < a := by dsimp only [a]; positivity
  -- Case 1: `a > 1 / 1000`
  by_cases habig : (1 / 1000 : ℝ) < a
  · have hD_big : (k : ℝ) / (256000 * C_AS) ≤ D := by
      have h1 : (1 / 1000 : ℝ) * L < 128 * C_AS * D := by
        have h' : (1 / 1000 : ℝ) < 128 * C_AS * D / L := by
          dsimp only [a, τ] at habig; linarith only [habig, show 32 * (4 * C_AS * D / L) = 128 * C_AS * D / L by ring]
        exact (lt_div_iff₀ hL).mp h'
      rw [div_le_iff₀ (mul_pos (by norm_num) C_AS_pos)]
      nlinarith only [h1, hL_ge]
    have hc2 : c_phase2 ≤ 1 / (256000 * C_AS) := min_le_left _ _
    have hmin_le : min ((k : ℝ) * δ) ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) ≤ (k : ℝ) :=
      (min_le_left _ _).trans (by nlinarith only [hk_pos, hδhalf])
    have hmin_nn : 0 ≤ min ((k : ℝ) * δ) ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) :=
      le_min (mul_nonneg hk_pos.le hδ0.le) (mul_nonneg (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _))
    calc c_phase2 * min ((k : ℝ) * δ) ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11))
        ≤ (1 / (256000 * C_AS)) * (k : ℝ) := mul_le_mul hc2 hmin_le hmin_nn (by have := C_AS_pos; positivity)
      _ = (k : ℝ) / (256000 * C_AS) := by ring
      _ ≤ D := hD_big
  -- Case 2: `a ≤ 1 / 1000`
  push Not at habig
  have hτ_small : τ ≤ 1 / 20 := by dsimp only [a] at habig; linarith only [habig]
  have ha1 : a ≤ 1 / 8 := habig.trans (by norm_num)
  have hps := projection_surplus_ineq hk hδ0 hδhalf P hD_pos hτ_small
  rcases fixed_phase_harmonic_flux hk hδ0 hδhalf ha0 ha1 P with ⟨b, hb_r, hb_z, hb_col, hb_flux⟩
  have hA_card := A_003_card_bound hk hδ0 hδhalf P
  -- Bound `∑_{q ∉ A_003, unsignedTilt ≤ 2 τ} (unsignedTilt q.angle)^2` via `hb_flux` + `hb_col`
  let S_good := P.squares.filter fun q => q ∉ A_003 P ∧ unsignedTilt q.angle ≤ 2 * τ
  let S_bad := P.squares.filter fun q => q ∈ A_003 P ∧ unsignedTilt q.angle ≤ 2 * τ
  have hgood_flux : (23 / 1000 : ℝ) * ∑ q ∈ S_good, b q * (unsignedTilt q.angle) ^ 2 ≤
      C_flux * D + 24 * a ^ 2 * ((A_003 P).card : ℝ) := by
    have htile : ∀ q ∈ P.squares,
        (if q ∈ S_good then (23 / 1000 : ℝ) * b q * (unsignedTilt q.angle) ^ 2 else 0) ≤
        b q * (-(∫ x in q.openRegion, H12_kernel δ x)) +
        (if q ∈ A_003 P then 24 * a ^ 2 else 0) := fun q hq => by
      by_cases hqa : a ≤ sinTilt q.angle
      · have hbz : b q = 0 := hb_z q hq hqa
        rw [hbz]; simp only [mul_zero, zero_mul, ite_self, zero_add]
        split_ifs; positivity; rfl
      · push Not at hqa
        have hθ := unsignedTilt_bounds q.angle
        have hpi : Real.pi < 4 := lt_trans Real.pi_lt_d4 (by norm_num)
        have hθ2s : unsignedTilt q.angle ≤ 2 * sinTilt q.angle := by nlinarith only [hθ.2.2.2.2.2, hpi, (sinTilt_bounds q.angle).1]
        have hθ_small : unsignedTilt q.angle ≤ 1 / 100 := by linarith only [hθ2s, hqa, habig]
        by_cases hA : q ∈ A_003 P
        · have hnotg : q ∉ S_good := fun h => (Finset.mem_filter.mp h).2.1 hA
          simp only [hnotg, hA, ↓reduceIte]
          have habs := H12_square_abs_le δ q
          have hsq : (unsignedTilt q.angle) ^ 2 ≤ 4 * a ^ 2 := by nlinarith only [hθ.1, hθ2s, hqa, (sinTilt_bounds q.angle).1]
          have hneg : -(∫ x in q.openRegion, H12_kernel δ x) ≥ -(24 * a ^ 2) := by
            have := (abs_le.mp habs).2; linarith only [this, hsq]
          have hb1 := hb_r q hq
          nlinarith only [hb1.1, hb1.2, hneg, sq_nonneg a]
        · have hnear : nearHalfInt (q.center 0) ∧ nearHalfInt (q.center 1) := by
            by_contra hnot; exact hA (mem_A_003.mpr ⟨hq, hnot⟩)
          have hpos := H12_square_pos hδ0 hδ1 q hθ_small hnear.1 hnear.2
          have hb1 := hb_r q hq
          simp only [hA, ↓reduceIte, add_zero]
          split_ifs
          · have hm := mul_le_mul_of_nonneg_left hpos hb1.1; linarith only [hm]
          · exact mul_nonneg hb1.1 (le_trans (by positivity) hpos)
    have hsum := Finset.sum_le_sum htile
    rw [Finset.sum_add_distrib] at hsum
    have hL_eq : ∑ q ∈ P.squares, (if q ∈ S_good then (23 / 1000 : ℝ) * b q * (unsignedTilt q.angle) ^ 2 else 0) =
        (23 / 1000 : ℝ) * ∑ q ∈ S_good, b q * (unsignedTilt q.angle) ^ 2 := by
      rw [Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.mul_sum]
      have hfilt : P.squares.filter (fun q => q ∈ S_good) = S_good := by
        ext q; simp only [S_good, Finset.mem_filter]; tauto
      rw [hfilt]; exact Finset.sum_congr rfl fun _ _ => by ring
    have hR_eq : ∑ q ∈ P.squares, (if q ∈ A_003 P then 24 * a ^ 2 else 0) = 24 * a ^ 2 * ((A_003 P).card : ℝ) := by
      rw [Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.sum_const, nsmul_eq_mul]
      have hfilt : P.squares.filter (fun q => q ∈ A_003 P) = A_003 P := by
        ext q; simp only [mem_A_003, Finset.mem_filter]; tauto
      rw [hfilt, mul_comm]
    rw [hL_eq, hR_eq] at hsum; linarith only [hsum, hb_flux]
  have hgood_tot : ∑ q ∈ S_good, (unsignedTilt q.angle) ^ 2 ≤
      45 * C_flux * D + 1056 * a ^ 2 * ((A_003 P).card : ℝ) := by
    have hsub_col : S_good ⊆ P.squares.filter (fun q => sinTilt q.angle ≤ a / 16) := fun q hq => by
      rcases Finset.mem_filter.mp hq with ⟨hqP, _, hθ2τ⟩
      refine Finset.mem_filter.mpr ⟨hqP, ?_⟩
      have hs := (unsignedTilt_bounds q.angle).2.2.2.2.1
      dsimp only [a]; linarith only [hs, hθ2τ]
    have hcol_g : ∑ q ∈ S_good, (1 - b q) * (unsignedTilt q.angle) ^ 2 ≤ C_flux * D :=
      (Finset.sum_le_sum_of_subset_of_nonneg hsub_col fun q hq _ =>
        mul_nonneg (by linarith only [(hb_r q (Finset.mem_filter.mp hq).1).2]) (sq_nonneg _)).trans hb_col
    have hsplit : ∑ q ∈ S_good, (unsignedTilt q.angle) ^ 2 =
        (∑ q ∈ S_good, b q * (unsignedTilt q.angle) ^ 2) + ∑ q ∈ S_good, (1 - b q) * (unsignedTilt q.angle) ^ 2 := by
      rw [← Finset.sum_add_distrib]; exact Finset.sum_congr rfl fun _ _ => by ring
    have hnn_b : 0 ≤ ∑ q ∈ S_good, b q * (unsignedTilt q.angle) ^ 2 :=
      Finset.sum_nonneg fun q hq => mul_nonneg (hb_r q (Finset.mem_filter.mp hq).1).1 (sq_nonneg _)
    linarith only [hsplit, hgood_flux, hcol_g, hnn_b]
  have hbad_tot : ∑ q ∈ S_bad, (unsignedTilt q.angle) ^ 2 ≤ a ^ 2 * ((A_003 P).card : ℝ) := by
    calc ∑ q ∈ S_bad, (unsignedTilt q.angle) ^ 2
        ≤ ∑ _q ∈ S_bad, a ^ 2 := Finset.sum_le_sum fun q hq => by
          have hθ := (Finset.mem_filter.mp hq).2.2
          have h1 : unsignedTilt q.angle ≤ a := by dsimp only [a]; linarith only [hθ, hτ0]
          exact pow_le_pow_left₀ (unsignedTilt_bounds _).1 h1 2
      _ = (S_bad.card : ℝ) * a ^ 2 := by rw [Finset.sum_const, nsmul_eq_mul]
      _ ≤ ((A_003 P).card : ℝ) * a ^ 2 := by
          have hsub : S_bad ⊆ A_003 P := fun q hq => (Finset.mem_filter.mp hq).2.1
          exact mul_le_mul_of_nonneg_right (by exact_mod_cast Finset.card_le_card hsub) (sq_nonneg a)
      _ = a ^ 2 * ((A_003 P).card : ℝ) := by ring
  have hall_tot : ∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ), (unsignedTilt q.angle) ^ 2 ≤
      45 * C_flux * D + 1057 * a ^ 2 * ((A_003 P).card : ℝ) := by
    have hpart : P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ) = S_good ∪ S_bad := by
      ext q; simp only [S_good, S_bad, Finset.mem_union, Finset.mem_filter]; tauto
    have hdisj : Disjoint S_good S_bad := Finset.disjoint_filter.mpr fun _ _ h1 h2 => h1.1 h2.1
    rw [hpart, Finset.sum_union hdisj]; linarith only [hgood_tot, hbad_tot]
  have ha2A : a ^ 2 * ((A_003 P).card : ℝ) ≤ 32768 * C_AS ^ 2 * C_A * D ^ ((11 : ℝ) / 3) / (k : ℝ) := by
    have h1 : a ^ 2 * ((A_003 P).card : ℝ) ≤ (128 * C_AS * D / L) ^ 2 * (C_A * L * D ^ ((5 : ℝ) / 3)) := by
      have ha_eq : a = 128 * C_AS * D / L := by dsimp only [a, τ]; ring
      rw [ha_eq]; exact mul_le_mul_of_nonneg_left hA_card (sq_nonneg _)
    have hD113 : D ^ 2 * D ^ ((5 : ℝ) / 3) = D ^ ((11 : ℝ) / 3) := by
      rw [← Real.rpow_natCast D 2, ← Real.rpow_add hD_pos]; norm_num
    have hsimp : (128 * C_AS * D / L) ^ 2 * (C_A * L * D ^ ((5 : ℝ) / 3)) =
        16384 * C_AS ^ 2 * C_A * D ^ ((11 : ℝ) / 3) / L := by
      rw [div_pow, mul_pow, mul_pow]
      have hcalc : (128 ^ 2 * C_AS ^ 2 * D ^ 2 / L ^ 2) * (C_A * L * D ^ ((5 : ℝ) / 3)) =
          16384 * C_AS ^ 2 * C_A * (D ^ 2 * D ^ ((5 : ℝ) / 3)) / L := by field_simp [hL.ne']; ring
      rw [hcalc, hD113]
    rw [hsimp] at h1
    have hL_inv : 1 / L ≤ 2 / (k : ℝ) := by
      rw [div_le_div_iff₀ hL hk_pos]; linarith only [hL_ge]
    have h2 : 16384 * C_AS ^ 2 * C_A * D ^ ((11 : ℝ) / 3) / L ≤ 32768 * C_AS ^ 2 * C_A * D ^ ((11 : ℝ) / 3) / (k : ℝ) := by
      have hnn : 0 ≤ 16384 * C_AS ^ 2 * C_A * D ^ ((11 : ℝ) / 3) := by have := C_AS_pos; have := C_A_pos; positivity
      have hm := mul_le_mul_of_nonneg_left hL_inv hnn
      linarith only [hm,
        show 16384 * C_AS ^ 2 * C_A * D ^ ((11 : ℝ) / 3) * (1 / L) = 16384 * C_AS ^ 2 * C_A * D ^ ((11 : ℝ) / 3) / L by ring,
        show 16384 * C_AS ^ 2 * C_A * D ^ ((11 : ℝ) / 3) * (2 / (k : ℝ)) = 32768 * C_AS ^ 2 * C_A * D ^ ((11 : ℝ) / 3) / (k : ℝ) by ring]
    exact h1.trans h2
  have hmain : (3 / 8 : ℝ) * (k : ℝ) * δ ≤ (1 + 45 * C_flux) * D +
      (1057 * 32768 * C_AS ^ 2 * C_A) * D ^ ((11 : ℝ) / 3) / (k : ℝ) := by
    have h38 : (3 / 8 : ℝ) * (k : ℝ) * δ ≤ (3 / 4 : ℝ) * L * δ := by nlinarith only [hL_ge, hδ0]
    have ha2' : 1057 * a ^ 2 * ((A_003 P).card : ℝ) ≤ (1057 * 32768 * C_AS ^ 2 * C_A) * D ^ ((11 : ℝ) / 3) / (k : ℝ) := by
      have hm := mul_le_mul_of_nonneg_left ha2A (by norm_num : (0 : ℝ) ≤ 1057)
      linarith only [hm,
        show 1057 * (a ^ 2 * (A_003 P).card) = 1057 * a ^ 2 * (A_003 P).card by ring,
        show 1057 * (32768 * C_AS ^ 2 * C_A * D ^ ((11 : ℝ) / 3) / (k : ℝ)) =
          1057 * 32768 * C_AS ^ 2 * C_A * D ^ ((11 : ℝ) / 3) / (k : ℝ) by ring]
    linarith only [h38, hps, hall_tot, ha2']
  -- Split `hmain` into linear vs `D^(11/3) / k` branch
  rcases le_or_gt ((3 / 16 : ℝ) * (k : ℝ) * δ) ((1 + 45 * C_flux) * D) with hlin | hlin
  · have hc2 : c_phase2 ≤ 3 / (16 * (1 + 45 * C_flux)) := (min_le_right _ _).trans (min_le_left _ _)
    have hD_lin : (3 / (16 * (1 + 45 * C_flux))) * ((k : ℝ) * δ) ≤ D := by
      have hpos : 0 < 1 + 45 * C_flux := by have := C_flux_pos; positivity
      rw [div_mul_eq_mul_div, div_le_iff₀ (mul_pos (by norm_num) hpos)]; linarith only [hlin]
    calc c_phase2 * min ((k : ℝ) * δ) ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11))
        ≤ c_phase2 * ((k : ℝ) * δ) := mul_le_mul_of_nonneg_left (min_le_left _ _) c_phase2_pos.le
      _ ≤ (3 / (16 * (1 + 45 * C_flux))) * ((k : ℝ) * δ) := mul_le_mul_of_nonneg_right hc2 (mul_nonneg hk_pos.le hδ0.le)
      _ ≤ D := hD_lin
  · have hB2_pos : 0 < 1057 * 32768 * C_AS ^ 2 * C_A := by have := C_AS_pos; have := C_A_pos; positivity
    have hD113_ge : (3 / (16 * (1057 * 32768 * C_AS ^ 2 * C_A))) * ((k : ℝ) ^ 2 * δ) ≤ D ^ ((11 : ℝ) / 3) := by
      have h1 : (3 / 16 : ℝ) * (k : ℝ) * δ ≤ (1057 * 32768 * C_AS ^ 2 * C_A) * D ^ ((11 : ℝ) / 3) / (k : ℝ) := by
        linarith only [hmain, hlin]
      have h2 := (le_div_iff₀ hk_pos).mp h1
      rw [div_mul_eq_mul_div, div_le_iff₀ (mul_pos (by norm_num) hB2_pos)]; linarith only [h2]
    have hc2_le1 : c_phase2 ≤ 1 := (min_le_right _ _).trans ((min_le_right _ _).trans (min_le_left _ _))
    have hc2_B2 : c_phase2 ≤ 3 / (16 * (1057 * 32768 * C_AS ^ 2 * C_A)) :=
      (min_le_right _ _).trans ((min_le_right _ _).trans (min_le_right _ _))
    have hc2_pow : c_phase2 ^ ((11 : ℝ) / 3) ≤ 3 / (16 * (1057 * 32768 * C_AS ^ 2 * C_A)) := by
      calc c_phase2 ^ ((11 : ℝ) / 3) ≤ c_phase2 ^ (1 : ℝ) := Real.rpow_le_rpow_of_exponent_ge c_phase2_pos hc2_le1 (by norm_num)
        _ = c_phase2 := Real.rpow_one _
        _ ≤ 3 / (16 * (1057 * 32768 * C_AS ^ 2 * C_A)) := hc2_B2
    have hpow_le : (c_phase2 * ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11))) ^ ((11 : ℝ) / 3) ≤ D ^ ((11 : ℝ) / 3) := by
      rw [Real.mul_rpow c_phase2_pos.le (mul_nonneg (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _)),
        Real.mul_rpow (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _),
        ← Real.rpow_mul hk_pos.le, ← Real.rpow_mul hδ0.le,
        show (6 : ℝ) / 11 * (11 / 3) = (2 : ℕ) by norm_num, Real.rpow_natCast,
        show (3 : ℝ) / 11 * (11 / 3) = 1 by norm_num, Real.rpow_one]
      exact (mul_le_mul_of_nonneg_right hc2_pow (by positivity)).trans hD113_ge
    have hD_pow := (Real.rpow_le_rpow_iff
      (mul_nonneg c_phase2_pos.le (mul_nonneg (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _)))
      hD_pos.le (by norm_num : (0 : ℝ) < 11 / 3)).mp hpow_le
    exact (mul_le_mul_of_nonneg_left (min_le_right _ _) c_phase2_pos.le).trans hD_pow

/-! ## Section 4: Phase III Lower Bound (`k^(3/5) δ^(2/5)`) -/

/-- **Phase III Lower Bound (`phase_III_lower_bound`)**: for every integer `k ≥ 2`,
`δ ∈ [k^(-3/7), 1/2]`, and packing `P : Packing (k - δ)`,
`c_phase3 * k^(3/5) * δ^(2/5) ≤ wastedArea P`. -/
theorem phase_III_lower_bound {k : ℕ} (hk : 2 ≤ k) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (hδ_lo : (k : ℝ) ^ (-(3 : ℝ) / 7) ≤ δ) (P : Packing ((k : ℝ) - δ)) :
    c_phase3 * ((k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)) ≤ wastedArea P := by
  classical
  let L : ℝ := (k : ℝ) - δ
  let D : ℝ := wastedArea P
  have hkR : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hk_pos : (0 : ℝ) < (k : ℝ) := by linarith only [hkR]
  have hL_ge : (1 / 2 : ℝ) * (k : ℝ) ≤ L := by dsimp only [L]; linarith only [hkR, hδ1]
  have hL : 0 < L := by linarith only [hL_ge, hk_pos]
  have hD_p1 : c_phase1 * (k : ℝ) ^ ((3 : ℝ) / 8) ≤ D := phase_I_lower_bound hk hδ0 hδ1 P
  have hD_pos : 0 < D := lt_of_lt_of_le (mul_pos c_phase1_pos (Real.rpow_pos_of_pos hk_pos _)) hD_p1
  -- Case 1: `k < K0_phase3`
  by_cases hk_small : (k : ℝ) < K0_phase3
  · have hc3 : c_phase3 ≤ c_phase1 / K0_phase3 := min_le_left _ _
    have hδ_pow : δ ^ ((2 : ℝ) / 5) ≤ 1 := Real.rpow_le_one hδ0.le (hδ1.trans (by norm_num)) (by norm_num)
    have hk_pow : (k : ℝ) ^ ((3 : ℝ) / 5) ≤ K0_phase3 * (k : ℝ) ^ ((3 : ℝ) / 8) := by
      have h1 : (k : ℝ) ^ ((3 : ℝ) / 5) = (k : ℝ) ^ ((9 : ℝ) / 40) * (k : ℝ) ^ ((3 : ℝ) / 8) := by
        rw [← Real.rpow_add hk_pos]; norm_num
      have h2 : (k : ℝ) ^ ((9 : ℝ) / 40) ≤ K0_phase3 := by
        calc (k : ℝ) ^ ((9 : ℝ) / 40) ≤ (k : ℝ) ^ (1 : ℝ) :=
              Real.rpow_le_rpow_of_exponent_le (by linarith only [hkR]) (by norm_num)
          _ = (k : ℝ) := Real.rpow_one _
          _ ≤ K0_phase3 := hk_small.le
      rw [h1]; exact mul_le_mul_of_nonneg_right h2 (Real.rpow_nonneg hk_pos.le _)
    calc c_phase3 * ((k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5))
        ≤ (c_phase1 / K0_phase3) * (K0_phase3 * (k : ℝ) ^ ((3 : ℝ) / 8) * 1) :=
          mul_le_mul hc3 (mul_le_mul hk_pow hδ_pow (Real.rpow_nonneg hδ0.le _) (mul_nonneg K0_phase3_pos.le (Real.rpow_nonneg hk_pos.le _)))
            (mul_nonneg (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _)) (by have := c_phase1_pos; have := K0_phase3_pos; positivity)
      _ = c_phase1 * (k : ℝ) ^ ((3 : ℝ) / 8) := by field_simp [K0_phase3_pos.ne']
      _ ≤ D := hD_p1
  push Not at hk_small
  let τ : ℝ := 4 * C_AS * D / L
  let Λ : ℝ := 2 * τ
  -- Case 2: `Λ > 1 / 10000`
  by_cases hΛbig : (1 / 10000 : ℝ) < Λ
  · have hD_big : (k : ℝ) / (160000 * C_AS) ≤ D := by
      have h1 : (1 / 10000 : ℝ) * L < 8 * C_AS * D := by
        have h' : (1 / 10000 : ℝ) < 8 * C_AS * D / L := by
          dsimp only [Λ, τ] at hΛbig; linarith only [hΛbig, show 2 * (4 * C_AS * D / L) = 8 * C_AS * D / L by ring]
        exact (lt_div_iff₀ hL).mp h'
      rw [div_le_iff₀ (mul_pos (by norm_num) C_AS_pos)]
      nlinarith only [h1, hL_ge]
    have hc3 : c_phase3 ≤ 1 / (160000 * C_AS) := (min_le_right _ _).trans (min_le_left _ _)
    have hpow_le : (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5) ≤ (k : ℝ) := by
      have h1 : (k : ℝ) ^ ((3 : ℝ) / 5) ≤ (k : ℝ) := by
        calc (k : ℝ) ^ ((3 : ℝ) / 5) ≤ (k : ℝ) ^ (1 : ℝ) :=
              Real.rpow_le_rpow_of_exponent_le (by linarith only [hkR]) (by norm_num)
          _ = (k : ℝ) := Real.rpow_one _
      have h2 : δ ^ ((2 : ℝ) / 5) ≤ 1 := Real.rpow_le_one hδ0.le (hδ1.trans (by norm_num)) (by norm_num)
      exact (mul_le_mul h1 h2 (Real.rpow_nonneg hδ0.le _) hk_pos.le).trans_eq (mul_one _)
    calc c_phase3 * ((k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5))
        ≤ (1 / (160000 * C_AS)) * (k : ℝ) :=
          mul_le_mul hc3 hpow_le (mul_nonneg (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _)) (by have := C_AS_pos; positivity)
      _ = (k : ℝ) / (160000 * C_AS) := by ring
      _ ≤ D := hD_big
  -- Case 3: `δ^2 / L^2 ≤ Λ ≤ 1 / 10000` — apply `diagonal_rigidity` + `projection_surplus_ineq`
  push Not at hΛbig
  have hτ_small : τ ≤ 1 / 20 := by dsimp only [Λ] at hΛbig; linarith only [hΛbig]
  have hΛ_lo : δ ^ 2 / L ^ 2 ≤ Λ := by
    have h1 : 1 / (16 * C_AS * c_phase1) ≤ (k : ℝ) := (le_max_right _ _).trans hk_small
    have h2 : (1 : ℝ) / 4 ≤ 4 * C_AS * c_phase1 * (k : ℝ) := by
      have hm := mul_le_mul_of_nonneg_left h1 (by have := C_AS_pos; have := c_phase1_pos; positivity : (0 : ℝ) ≤ 4 * C_AS * c_phase1)
      have hcalc : 4 * C_AS * c_phase1 * (1 / (16 * C_AS * c_phase1)) = 1 / 4 := by
        field_simp [C_AS_pos.ne', c_phase1_pos.ne']; ring
      linarith only [hm, hcalc]
    have hk38_ge1 : (1 : ℝ) ≤ (k : ℝ) ^ ((3 : ℝ) / 8) := Real.one_le_rpow (by linarith only [hkR]) (by norm_num)
    have hD_ge_c1 : c_phase1 ≤ D := (le_mul_of_one_le_right c_phase1_pos.le hk38_ge1).trans hD_p1
    have hprod : δ ^ 2 ≤ 8 * C_AS * L * D := by
      have hδ2 : δ ^ 2 ≤ 1 / 4 := by nlinarith only [hδ0, hδ1]
      have hLD : (1 / 2 : ℝ) * (k : ℝ) * c_phase1 ≤ L * D :=
        mul_le_mul hL_ge hD_ge_c1 c_phase1_pos.le hL.le
      nlinarith only [hδ2, h2, hLD, C_AS_pos]
    rw [div_le_iff₀ (sq_pos_of_pos hL)]
    have hΛL2 : Λ * L ^ 2 = 8 * C_AS * L * D := by dsimp only [Λ, τ]; field_simp [hL.ne']; ring
    rw [hΛL2]; exact hprod
  have hps := projection_surplus_ineq hk hδ0 hδ1 P hD_pos hτ_small
  have hrig := diagonal_rigidity hk hδ0 hδ1 P hΛ_lo hΛbig
  have hfilt_sub : P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ) ⊆
      P.squares.filter (fun q => sinTilt q.angle ≤ Λ) := fun q hq => by
    rcases Finset.mem_filter.mp hq with ⟨hqP, hθ⟩
    exact Finset.mem_filter.mpr ⟨hqP, (unsignedTilt_bounds q.angle).2.2.2.2.1.trans hθ⟩
  have hsum_le : ∑ q ∈ P.squares.filter (fun q => unsignedTilt q.angle ≤ 2 * τ), (unsignedTilt q.angle) ^ 2 ≤
      C_rig1 * D + C_rig2 * Real.sqrt Λ * D ^ 2 :=
    (Finset.sum_le_sum_of_subset_of_nonneg hfilt_sub fun _ _ _ => sq_nonneg _).trans hrig
  have hsqrtΛ_le : Real.sqrt Λ ≤ (4 * C_AS + 1) * D ^ ((1 : ℝ) / 2) / (k : ℝ) ^ ((1 : ℝ) / 2) := by
    have hΛ_le : Λ ≤ (4 * C_AS + 1) ^ 2 * (D / (k : ℝ)) := by
      have h1 : Λ ≤ 16 * C_AS * D / (k : ℝ) := by
        dsimp only [Λ, τ]
        have hinv : 1 / L ≤ 2 / (k : ℝ) := by rw [div_le_div_iff₀ hL hk_pos]; linarith only [hL_ge]
        have hm := mul_le_mul_of_nonneg_left hinv (by have := C_AS_pos; positivity : (0 : ℝ) ≤ 8 * C_AS * D)
        linarith only [hm, show 2 * (4 * C_AS * D / L) = 8 * C_AS * D * (1 / L) by ring,
          show 8 * C_AS * D * (2 / (k : ℝ)) = 16 * C_AS * D / (k : ℝ) by ring]
      have hsq : 16 * C_AS ≤ (4 * C_AS + 1) ^ 2 := by nlinarith only [sq_nonneg (4 * C_AS - 1)]
      have hm := mul_le_mul_of_nonneg_right hsq (div_nonneg hD_pos.le hk_pos.le)
      linarith only [h1, hm, show 16 * C_AS * (D / (k : ℝ)) = 16 * C_AS * D / (k : ℝ) by ring]
    calc Real.sqrt Λ
        ≤ Real.sqrt ((4 * C_AS + 1) ^ 2 * (D / (k : ℝ))) := Real.sqrt_le_sqrt hΛ_le
      _ = (4 * C_AS + 1) * Real.sqrt (D / (k : ℝ)) := by
          rw [Real.sqrt_mul (sq_nonneg _), Real.sqrt_sq (by have := C_AS_pos; positivity)]
      _ = (4 * C_AS + 1) * D ^ ((1 : ℝ) / 2) / (k : ℝ) ^ ((1 : ℝ) / 2) := by
          rw [Real.sqrt_eq_rpow, Real.div_rpow hD_pos.le hk_pos.le, mul_div_assoc]
  have hmain : (3 / 8 : ℝ) * (k : ℝ) * δ ≤ (1 + C_rig1) * D +
      (C_rig2 * (4 * C_AS + 1)) * D ^ ((5 : ℝ) / 2) / (k : ℝ) ^ ((1 : ℝ) / 2) := by
    have h38 : (3 / 8 : ℝ) * (k : ℝ) * δ ≤ (3 / 4 : ℝ) * L * δ := by nlinarith only [hL_ge, hδ0]
    have hD52 : D ^ ((1 : ℝ) / 2) * D ^ 2 = D ^ ((5 : ℝ) / 2) := by
      rw [← Real.rpow_natCast D 2, ← Real.rpow_add hD_pos]; norm_num
    have hquad : C_rig2 * Real.sqrt Λ * D ^ 2 ≤
        (C_rig2 * (4 * C_AS + 1)) * D ^ ((5 : ℝ) / 2) / (k : ℝ) ^ ((1 : ℝ) / 2) := by
      have hm := mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left hsqrtΛ_le C_rig2_pos.le) (sq_nonneg D)
      refine hm.trans_eq ?_
      rw [← hD52]; ring
    linarith only [h38, hps, hsum_le, hquad]
  rcases le_or_gt ((3 / 16 : ℝ) * (k : ℝ) * δ) ((1 + C_rig1) * D) with hlin | hlin
  · have hc3 : c_phase3 ≤ 3 / (16 * (1 + C_rig1)) :=
      (min_le_right _ _).trans ((min_le_right _ _).trans (min_le_left _ _))
    have hD_lin : (3 / (16 * (1 + C_rig1))) * ((k : ℝ) * δ) ≤ D := by
      have hpos : 0 < 1 + C_rig1 := by have := C_rig1_pos; positivity
      rw [div_mul_eq_mul_div, div_le_iff₀ (mul_pos (by norm_num) hpos)]; linarith only [hlin]
    have hpow_le_kδ : (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5) ≤ (k : ℝ) * δ := by
      have hδ_ge_k23 : (k : ℝ) ^ (-(2 : ℝ) / 3) ≤ δ :=
        (Real.rpow_le_rpow_of_exponent_le (by linarith only [hkR]) (by norm_num)).trans hδ_lo
      have h1 : (1 : ℝ) ≤ (k : ℝ) ^ ((2 : ℝ) / 5) * δ ^ ((3 : ℝ) / 5) := by
        calc (1 : ℝ) = (k : ℝ) ^ ((2 : ℝ) / 5) * ((k : ℝ) ^ (-(2 : ℝ) / 3)) ^ ((3 : ℝ) / 5) := by
              rw [← Real.rpow_mul hk_pos.le, ← Real.rpow_add hk_pos]; norm_num
          _ ≤ (k : ℝ) ^ ((2 : ℝ) / 5) * δ ^ ((3 : ℝ) / 5) :=
              mul_le_mul_of_nonneg_left (Real.rpow_le_rpow (Real.rpow_nonneg hk_pos.le _) hδ_ge_k23 (by norm_num))
                (Real.rpow_nonneg hk_pos.le _)
      calc (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)
          ≤ ((k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)) * ((k : ℝ) ^ ((2 : ℝ) / 5) * δ ^ ((3 : ℝ) / 5)) :=
            le_mul_of_one_le_right (mul_nonneg (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _)) h1
        _ = ((k : ℝ) ^ ((3 : ℝ) / 5) * (k : ℝ) ^ ((2 : ℝ) / 5)) * (δ ^ ((2 : ℝ) / 5) * δ ^ ((3 : ℝ) / 5)) := by ring
        _ = (k : ℝ) * δ := by rw [← Real.rpow_add hk_pos, ← Real.rpow_add hδ0]; norm_num
    calc c_phase3 * ((k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5))
        ≤ (3 / (16 * (1 + C_rig1))) * ((k : ℝ) * δ) :=
          mul_le_mul hc3 hpow_le_kδ (mul_nonneg (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _))
            (by have := C_rig1_pos; positivity)
      _ ≤ D := hD_lin
  · have hB_pos : 0 < C_rig2 * (4 * C_AS + 1) := by have := C_rig2_pos; have := C_AS_pos; positivity
    have hD52_ge : (3 / (16 * C_rig2 * (4 * C_AS + 1))) * ((k : ℝ) ^ ((3 : ℝ) / 2) * δ) ≤ D ^ ((5 : ℝ) / 2) := by
      have h1 : (3 / 16 : ℝ) * (k : ℝ) * δ ≤
          (C_rig2 * (4 * C_AS + 1)) * D ^ ((5 : ℝ) / 2) / (k : ℝ) ^ ((1 : ℝ) / 2) := by
        linarith only [hmain, hlin]
      have h2 := (le_div_iff₀ (Real.rpow_pos_of_pos hk_pos _)).mp h1
      have hk32 : (k : ℝ) * (k : ℝ) ^ ((1 : ℝ) / 2) = (k : ℝ) ^ ((3 : ℝ) / 2) := by
        conv_lhs => arg 1; rw [← Real.rpow_one (k : ℝ)]
        rw [← Real.rpow_add hk_pos]; norm_num
      rw [div_mul_eq_mul_div, div_le_iff₀ (by have := C_rig2_pos; have := C_AS_pos; positivity : 0 < 16 * C_rig2 * (4 * C_AS + 1))]
      have h2' : (3 / 16 : ℝ) * ((k : ℝ) ^ ((3 : ℝ) / 2) * δ) ≤ (C_rig2 * (4 * C_AS + 1)) * D ^ ((5 : ℝ) / 2) := by
        rw [← hk32]
        linarith only [h2, show (3 / 16 : ℝ) * (k : ℝ) * δ * (k : ℝ) ^ ((1 : ℝ) / 2) =
          (3 / 16 : ℝ) * ((k : ℝ) * (k : ℝ) ^ ((1 : ℝ) / 2) * δ) by ring]
      linarith only [h2']
    have hc3_le1 : c_phase3 ≤ 1 :=
      (min_le_right _ _).trans ((min_le_right _ _).trans ((min_le_right _ _).trans (min_le_left _ _)))
    have hc3_B : c_phase3 ≤ 3 / (16 * C_rig2 * (4 * C_AS + 1)) :=
      (min_le_right _ _).trans ((min_le_right _ _).trans ((min_le_right _ _).trans (min_le_right _ _)))
    have hc3_pow : c_phase3 ^ ((5 : ℝ) / 2) ≤ 3 / (16 * C_rig2 * (4 * C_AS + 1)) := by
      calc c_phase3 ^ ((5 : ℝ) / 2) ≤ c_phase3 ^ (1 : ℝ) := Real.rpow_le_rpow_of_exponent_ge c_phase3_pos hc3_le1 (by norm_num)
        _ = c_phase3 := Real.rpow_one _
        _ ≤ 3 / (16 * C_rig2 * (4 * C_AS + 1)) := hc3_B
    have hpow_le : (c_phase3 * ((k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5))) ^ ((5 : ℝ) / 2) ≤ D ^ ((5 : ℝ) / 2) := by
      rw [Real.mul_rpow c_phase3_pos.le (mul_nonneg (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _)),
        Real.mul_rpow (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _),
        ← Real.rpow_mul hk_pos.le, ← Real.rpow_mul hδ0.le,
        show (3 : ℝ) / 5 * (5 / 2) = 3 / 2 by norm_num,
        show (2 : ℝ) / 5 * (5 / 2) = 1 by norm_num, Real.rpow_one]
      exact (mul_le_mul_of_nonneg_right hc3_pow (by positivity)).trans hD52_ge
    exact (Real.rpow_le_rpow_iff
      (mul_nonneg c_phase3_pos.le (mul_nonneg (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _)))
      hD_pos.le (by norm_num : (0 : ℝ) < 5 / 2)).mp hpow_le

/-! ## Section 5: Uniform Three-Phase Lower Bound and Corollaries -/

/-- **Matching Three-Phase Lower Bound (`three_phase_lower_bound`)**: for every integer `k ≥ 2`,
every `δ ∈ (0, 1/2]`, and every unrestricted packing `P` of `[0, k - δ]^2`,
`c_lb * threePhaseEnvelope k δ ≤ wastedArea P`. -/
theorem three_phase_lower_bound {k : ℕ} (hk : 2 ≤ k) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (P : Packing ((k : ℝ) - δ)) :
    c_lb * threePhaseEnvelope k δ ≤ wastedArea P := by
  have hkR : (2 : ℝ) ≤ (k : ℝ) := by exact_mod_cast hk
  have hk_pos : (0 : ℝ) < (k : ℝ) := by linarith only [hkR]
  have hc_p1 : c_lb ≤ c_phase1 / 3 := min_le_left _ _
  have hc_p2 : c_lb ≤ c_phase2 := (min_le_right _ _).trans (min_le_left _ _)
  have hc_p3 : c_lb ≤ c_phase3 := (min_le_right _ _).trans (min_le_right _ _)
  -- Branch A: `δ ≤ k^(-5/8)` — Phase I dominates
  by_cases h1 : δ ≤ (k : ℝ) ^ (-(5 : ℝ) / 8)
  · have h2_le_1 : (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11) ≤ (k : ℝ) ^ ((3 : ℝ) / 8) := by
      calc (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)
          ≤ (k : ℝ) ^ ((6 : ℝ) / 11) * ((k : ℝ) ^ (-(5 : ℝ) / 8)) ^ ((3 : ℝ) / 11) :=
            mul_le_mul_of_nonneg_left (Real.rpow_le_rpow hδ0.le h1 (by norm_num)) (Real.rpow_nonneg hk_pos.le _)
        _ = (k : ℝ) ^ ((3 : ℝ) / 8) := by rw [← Real.rpow_mul hk_pos.le, ← Real.rpow_add hk_pos]; norm_num
    have h3_le_1 : (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5) ≤ (k : ℝ) ^ ((3 : ℝ) / 8) := by
      have h1' : δ ≤ (k : ℝ) ^ (-(9 : ℝ) / 16) :=
        h1.trans (Real.rpow_le_rpow_of_exponent_le (by linarith only [hkR]) (by norm_num))
      calc (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)
          ≤ (k : ℝ) ^ ((3 : ℝ) / 5) * ((k : ℝ) ^ (-(9 : ℝ) / 16)) ^ ((2 : ℝ) / 5) :=
            mul_le_mul_of_nonneg_left (Real.rpow_le_rpow hδ0.le h1' (by norm_num)) (Real.rpow_nonneg hk_pos.le _)
        _ = (k : ℝ) ^ ((3 : ℝ) / 8) := by rw [← Real.rpow_mul hk_pos.le, ← Real.rpow_add hk_pos]; norm_num
    have henv : threePhaseEnvelope k δ ≤ (k : ℝ) ^ ((3 : ℝ) / 8) :=
      max_le le_rfl (max_le h2_le_1 h3_le_1)
    have hc1_le : c_lb ≤ c_phase1 := hc_p1.trans (by linarith only [c_phase1_pos])
    calc c_lb * threePhaseEnvelope k δ ≤ c_phase1 * (k : ℝ) ^ ((3 : ℝ) / 8) :=
          mul_le_mul hc1_le henv (le_trans (Real.rpow_nonneg hk_pos.le _) (le_max_left _ _)) c_phase1_pos.le
      _ ≤ wastedArea P := phase_I_lower_bound hk hδ0 hδ1 P
  push Not at h1
  -- Branch B: `k^(-3/7) ≤ δ` — Phase III dominates
  by_cases h3 : (k : ℝ) ^ (-(3 : ℝ) / 7) ≤ δ
  · have h1_le_3 : (k : ℝ) ^ ((3 : ℝ) / 8) ≤ (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5) := by
      have h3' : (k : ℝ) ^ (-(9 : ℝ) / 16) ≤ δ :=
        (Real.rpow_le_rpow_of_exponent_le (by linarith only [hkR]) (by norm_num)).trans h3
      calc (k : ℝ) ^ ((3 : ℝ) / 8)
          = (k : ℝ) ^ ((3 : ℝ) / 5) * ((k : ℝ) ^ (-(9 : ℝ) / 16)) ^ ((2 : ℝ) / 5) := by
            rw [← Real.rpow_mul hk_pos.le, ← Real.rpow_add hk_pos]; norm_num
        _ ≤ (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5) :=
            mul_le_mul_of_nonneg_left (Real.rpow_le_rpow (Real.rpow_nonneg hk_pos.le _) h3' (by norm_num))
              (Real.rpow_nonneg hk_pos.le _)
    have h2_le_3 : (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11) ≤ (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5) := by
      have hpow : (1 : ℝ) ≤ (k : ℝ) ^ ((3 : ℝ) / 55) * δ ^ ((7 : ℝ) / 55) := by
        calc (1 : ℝ) = (k : ℝ) ^ ((3 : ℝ) / 55) * ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ ((7 : ℝ) / 55) := by
              rw [← Real.rpow_mul hk_pos.le, ← Real.rpow_add hk_pos]; norm_num
          _ ≤ (k : ℝ) ^ ((3 : ℝ) / 55) * δ ^ ((7 : ℝ) / 55) :=
              mul_le_mul_of_nonneg_left (Real.rpow_le_rpow (Real.rpow_nonneg hk_pos.le _) h3 (by norm_num))
                (Real.rpow_nonneg hk_pos.le _)
      calc (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)
          ≤ ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) * ((k : ℝ) ^ ((3 : ℝ) / 55) * δ ^ ((7 : ℝ) / 55)) :=
            le_mul_of_one_le_right (mul_nonneg (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _)) hpow
        _ = ((k : ℝ) ^ ((6 : ℝ) / 11) * (k : ℝ) ^ ((3 : ℝ) / 55)) * (δ ^ ((3 : ℝ) / 11) * δ ^ ((7 : ℝ) / 55)) := by ring
        _ = (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5) := by
            rw [← Real.rpow_add hk_pos, ← Real.rpow_add hδ0]; norm_num
    have henv : threePhaseEnvelope k δ ≤ (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5) :=
      max_le h1_le_3 (max_le h2_le_3 le_rfl)
    calc c_lb * threePhaseEnvelope k δ ≤ c_phase3 * ((k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)) :=
          mul_le_mul hc_p3 henv (le_trans (Real.rpow_nonneg hk_pos.le _) (le_max_left _ _)) c_phase3_pos.le
      _ ≤ wastedArea P := phase_III_lower_bound hk hδ0 hδ1 h3 P
  push Not at h3
  -- Branch C: `δ ≤ 35 / 100` — Phase II dominates (`k^(-5/8) < δ < k^(-3/7)`)
  by_cases h2 : δ ≤ 35 / 100
  · have h1_le_2 : (k : ℝ) ^ ((3 : ℝ) / 8) ≤ (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11) := by
      calc (k : ℝ) ^ ((3 : ℝ) / 8)
          = (k : ℝ) ^ ((6 : ℝ) / 11) * ((k : ℝ) ^ (-(5 : ℝ) / 8)) ^ ((3 : ℝ) / 11) := by
            rw [← Real.rpow_mul hk_pos.le, ← Real.rpow_add hk_pos]; norm_num
        _ ≤ (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11) :=
            mul_le_mul_of_nonneg_left (Real.rpow_le_rpow (Real.rpow_nonneg hk_pos.le _) h1.le (by norm_num))
              (Real.rpow_nonneg hk_pos.le _)
    have h3_le_2 : (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5) ≤ (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11) := by
      have hpow : (k : ℝ) ^ ((3 : ℝ) / 55) * δ ^ ((7 : ℝ) / 55) ≤ 1 := by
        calc (k : ℝ) ^ ((3 : ℝ) / 55) * δ ^ ((7 : ℝ) / 55)
            ≤ (k : ℝ) ^ ((3 : ℝ) / 55) * ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ ((7 : ℝ) / 55) :=
              mul_le_mul_of_nonneg_left (Real.rpow_le_rpow hδ0.le h3.le (by norm_num)) (Real.rpow_nonneg hk_pos.le _)
          _ = 1 := by rw [← Real.rpow_mul hk_pos.le, ← Real.rpow_add hk_pos]; norm_num
      calc (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)
          = ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) * ((k : ℝ) ^ ((3 : ℝ) / 55) * δ ^ ((7 : ℝ) / 55)) := by
            have h1' : (k : ℝ) ^ ((6 : ℝ) / 11) * (k : ℝ) ^ ((3 : ℝ) / 55) = (k : ℝ) ^ ((3 : ℝ) / 5) := by
              rw [← Real.rpow_add hk_pos]; norm_num
            have h2' : δ ^ ((3 : ℝ) / 11) * δ ^ ((7 : ℝ) / 55) = δ ^ ((2 : ℝ) / 5) := by
              rw [← Real.rpow_add hδ0]; norm_num
            calc _ = ((k : ℝ) ^ ((6 : ℝ) / 11) * (k : ℝ) ^ ((3 : ℝ) / 55)) * (δ ^ ((3 : ℝ) / 11) * δ ^ ((7 : ℝ) / 55)) := by rw [h1', h2']
              _ = _ := by ring
        _ ≤ ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) * 1 :=
            mul_le_mul_of_nonneg_left hpow (mul_nonneg (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _))
        _ = (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11) := mul_one _
    have h2_le_kδ : (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11) ≤ (k : ℝ) * δ := by
      have hpow : (1 : ℝ) ≤ (k : ℝ) ^ ((5 : ℝ) / 11) * δ ^ ((8 : ℝ) / 11) := by
        calc (1 : ℝ) = (k : ℝ) ^ ((5 : ℝ) / 11) * ((k : ℝ) ^ (-(5 : ℝ) / 8)) ^ ((8 : ℝ) / 11) := by
              rw [← Real.rpow_mul hk_pos.le, ← Real.rpow_add hk_pos]; norm_num
          _ ≤ (k : ℝ) ^ ((5 : ℝ) / 11) * δ ^ ((8 : ℝ) / 11) :=
              mul_le_mul_of_nonneg_left (Real.rpow_le_rpow (Real.rpow_nonneg hk_pos.le _) h1.le (by norm_num))
                (Real.rpow_nonneg hk_pos.le _)
      calc (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)
          ≤ ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) * ((k : ℝ) ^ ((5 : ℝ) / 11) * δ ^ ((8 : ℝ) / 11)) :=
            le_mul_of_one_le_right (mul_nonneg (Real.rpow_nonneg hk_pos.le _) (Real.rpow_nonneg hδ0.le _)) hpow
        _ = ((k : ℝ) ^ ((6 : ℝ) / 11) * (k : ℝ) ^ ((5 : ℝ) / 11)) * (δ ^ ((3 : ℝ) / 11) * δ ^ ((8 : ℝ) / 11)) := by ring
        _ = (k : ℝ) * δ := by rw [← Real.rpow_add hk_pos, ← Real.rpow_add hδ0]; norm_num
    have henv : threePhaseEnvelope k δ ≤ min ((k : ℝ) * δ) ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) := by
      rw [min_eq_right h2_le_kδ]; exact max_le h1_le_2 (max_le le_rfl h3_le_2)
    calc c_lb * threePhaseEnvelope k δ
        ≤ c_phase2 * min ((k : ℝ) * δ) ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)) :=
          mul_le_mul hc_p2 henv (le_trans (Real.rpow_nonneg hk_pos.le _) (le_max_left _ _)) c_phase2_pos.le
      _ ≤ wastedArea P := phase_II_lower_bound hk hδ0 h2 P
  -- Branch D: `35 / 100 < δ < k^(-3/7)` — forces `k ≤ 16`, covered by `c_phase1 / 3`
  push Not at h2
  have hk_le16 : (k : ℝ) ≤ 16 := by
    have hlt : (35 / 100 : ℝ) < (k : ℝ) ^ (-(3 : ℝ) / 7) := h2.trans h3
    have hpow : (35 / 100 : ℝ) ^ (7 : ℕ) < ((k : ℝ) ^ (-(3 : ℝ) / 7)) ^ (7 : ℕ) :=
      pow_lt_pow_left₀ hlt (by norm_num) (by norm_num)
    rw [← Real.rpow_natCast ((k : ℝ) ^ (-(3 : ℝ) / 7)) 7, ← Real.rpow_mul hk_pos.le,
      show -(3 : ℝ) / 7 * (7 : ℕ) = -((3 : ℕ) : ℝ) by norm_num, Real.rpow_neg hk_pos.le, Real.rpow_natCast,
      ← one_div, lt_div_iff₀ (pow_pos hk_pos 3)] at hpow
    have h16_3 : (1 : ℝ) < (35 / 100 : ℝ) ^ 7 * (16 : ℝ) ^ 3 := by norm_num
    by_contra hgt; push Not at hgt
    have : (16 : ℝ) ^ 3 < (k : ℝ) ^ 3 := pow_lt_pow_left₀ hgt (by norm_num) (by norm_num)
    nlinarith only [hpow, h16_3, this]
  have henv_le3 : threePhaseEnvelope k δ ≤ 3 * (k : ℝ) ^ ((3 : ℝ) / 8) := by
    have hδ_le1 : δ ≤ 1 := hδ1.trans (by norm_num)
    have h16_pow : ∀ e : ℝ, 0 ≤ e → e ≤ 1 / 4 → (k : ℝ) ^ e ≤ 3 := fun e he0 he1 => by
      calc (k : ℝ) ^ e ≤ (16 : ℝ) ^ e := Real.rpow_le_rpow hk_pos.le hk_le16 he0
        _ ≤ (16 : ℝ) ^ ((1 : ℝ) / 4) := Real.rpow_le_rpow_of_exponent_le (by norm_num) he1
        _ = 2 := by
            rw [show (16 : ℝ) = (2 : ℝ) ^ (4 : ℕ) by norm_num, ← Real.rpow_natCast (2 : ℝ) 4,
              ← Real.rpow_mul (by norm_num)]; norm_num
        _ ≤ 3 := by norm_num
    refine max_le (by linarith only [Real.rpow_nonneg hk_pos.le ((3 : ℝ) / 8)]) (max_le ?_ ?_)
    · have h1' : (k : ℝ) ^ ((6 : ℝ) / 11) = (k : ℝ) ^ ((15 : ℝ) / 88) * (k : ℝ) ^ ((3 : ℝ) / 8) := by
        rw [← Real.rpow_add hk_pos]; norm_num
      have h2' : δ ^ ((3 : ℝ) / 11) ≤ 1 := Real.rpow_le_one hδ0.le hδ_le1 (by norm_num)
      calc (k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11)
          ≤ (k : ℝ) ^ ((6 : ℝ) / 11) * 1 := mul_le_mul_of_nonneg_left h2' (Real.rpow_nonneg hk_pos.le _)
        _ = (k : ℝ) ^ ((15 : ℝ) / 88) * (k : ℝ) ^ ((3 : ℝ) / 8) := by rw [mul_one, h1']
        _ ≤ 3 * (k : ℝ) ^ ((3 : ℝ) / 8) := mul_le_mul_of_nonneg_right (h16_pow _ (by norm_num) (by norm_num)) (Real.rpow_nonneg hk_pos.le _)
    · have h1' : (k : ℝ) ^ ((3 : ℝ) / 5) = (k : ℝ) ^ ((9 : ℝ) / 40) * (k : ℝ) ^ ((3 : ℝ) / 8) := by
        rw [← Real.rpow_add hk_pos]; norm_num
      have h2' : δ ^ ((2 : ℝ) / 5) ≤ 1 := Real.rpow_le_one hδ0.le hδ_le1 (by norm_num)
      calc (k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)
          ≤ (k : ℝ) ^ ((3 : ℝ) / 5) * 1 := mul_le_mul_of_nonneg_left h2' (Real.rpow_nonneg hk_pos.le _)
        _ = (k : ℝ) ^ ((9 : ℝ) / 40) * (k : ℝ) ^ ((3 : ℝ) / 8) := by rw [mul_one, h1']
        _ ≤ 3 * (k : ℝ) ^ ((3 : ℝ) / 8) := mul_le_mul_of_nonneg_right (h16_pow _ (by norm_num) (by norm_num)) (Real.rpow_nonneg hk_pos.le _)
  calc c_lb * threePhaseEnvelope k δ
      ≤ (c_phase1 / 3) * (3 * (k : ℝ) ^ ((3 : ℝ) / 8)) :=
        mul_le_mul hc_p1 henv_le3 (le_trans (Real.rpow_nonneg hk_pos.le _) (le_max_left _ _)) (by have := c_phase1_pos; positivity)
    _ = c_phase1 * (k : ℝ) ^ ((3 : ℝ) / 8) := by ring
    _ ≤ wastedArea P := phase_I_lower_bound hk hδ0 hδ1 P

/-- **Infimal Three-Phase Lower Bound (`minWastedArea_three_phase_lb`)**: for every integer `k ≥ 2`
and every `δ ∈ (0, 1/2]`, `c_lb * threePhaseEnvelope k δ ≤ minWastedArea (k - δ)`. -/
theorem minWastedArea_three_phase_lb {k : ℕ} (hk : 2 ≤ k) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    c_lb * threePhaseEnvelope k δ ≤ minWastedArea ((k : ℝ) - δ) := by
  unfold minWastedArea
  refine le_csInf ?_ ?_
  · let P0 : Packing ((k : ℝ) - δ) :=
      { squares := ∅
        inBox := fun _ h => absurd h (Finset.notMem_empty _)
        pairwiseDisjoint := fun _ h => absurd h (by simp) }
    exact ⟨wastedArea P0, P0, rfl⟩
  · rintro _ ⟨P, rfl⟩
    exact three_phase_lower_bound hk hδ0 hδ1 P

/-- **Explicit `k^(3/5) δ^(2/5)` Lower Bound (`explicit_three_fifths_lb`)**: for every `k ≥ 2`,
`δ ∈ (0, 1/2]`, and packing `P : Packing (k - δ)`, `c_lb * (k^(3/5) * δ^(2/5)) ≤ wastedArea P`. -/
theorem explicit_three_fifths_lb {k : ℕ} (hk : 2 ≤ k) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (P : Packing ((k : ℝ) - δ)) :
    c_lb * ((k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)) ≤ wastedArea P :=
  (mul_le_mul_of_nonneg_left ((le_max_right _ _).trans (le_max_right _ _)) c_lb_pos.le).trans
    (three_phase_lower_bound hk hδ0 hδ1 P)

/-- Infimal `k^(3/5) δ^(2/5)` lower bound for `minWastedArea (k - δ)`. -/
theorem minWastedArea_three_fifths_lb {k : ℕ} (hk : 2 ≤ k) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    c_lb * ((k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)) ≤ minWastedArea ((k : ℝ) - δ) :=
  (mul_le_mul_of_nonneg_left ((le_max_right _ _).trans (le_max_right _ _)) c_lb_pos.le).trans
    (minWastedArea_three_phase_lb hk hδ0 hδ1)

/-- **Explicit `k^(3/8)` Lower Bound (`explicit_three_eighths_lb`)**: for every `k ≥ 2`,
`δ ∈ (0, 1/2]`, and packing `P : Packing (k - δ)`, `c_lb * k^(3/8) ≤ wastedArea P`. -/
theorem explicit_three_eighths_lb {k : ℕ} (hk : 2 ≤ k) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2)
    (P : Packing ((k : ℝ) - δ)) :
    c_lb * (k : ℝ) ^ ((3 : ℝ) / 8) ≤ wastedArea P :=
  (mul_le_mul_of_nonneg_left (le_max_left _ _) c_lb_pos.le).trans
    (three_phase_lower_bound hk hδ0 hδ1 P)

/-- Infimal `k^(3/8)` lower bound for `minWastedArea (k - δ)`. -/
theorem minWastedArea_three_eighths_lb {k : ℕ} (hk : 2 ≤ k) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    c_lb * (k : ℝ) ^ ((3 : ℝ) / 8) ≤ minWastedArea ((k : ℝ) - δ) :=
  (mul_le_mul_of_nonneg_left (le_max_left _ _) c_lb_pos.le).trans
    (minWastedArea_three_phase_lb hk hδ0 hδ1)

end SquarePacking
