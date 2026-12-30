module

public import SquarePacking.Deficiency.Thresholds.Growth

/-! # Inverting the lower and upper limits

The upper limit of K(d)/d^(8/3) detects the lower limit of cStar(k)/k^(3/8).
The opposite endpoint sees only the tail minimum.
-/

@[expose] public section
noncomputable section

open Filter Topology

namespace SquarePacking.Deficiency.Thresholds

theorem normalized_upper : IsBoundedUnder (· ≤ ·) atTop normalized := by
  obtain ⟨_, b, _, _, h⟩ := normalized_bounds
  exact isBoundedUnder_of_eventually_le (a := b) (h.mono fun _ hd => hd.2)

theorem normalized_lower : IsBoundedUnder (· ≥ ·) atTop normalized :=
  isBoundedUnder_of_eventually_ge (a := (0 : ℝ))
    (Eventually.of_forall fun _ => by unfold normalized; positivity)

theorem tail_upper : IsBoundedUnder (· ≤ ·) atTop tailRatio :=
  isBoundedUnder_of_eventually_le (a := (18000 : ℝ))
    (grid_upper.mono fun _ h => (tail_le_grid _).trans h)

theorem tail_lower : IsBoundedUnder (· ≥ ·) atTop tailRatio :=
  isBoundedUnder_of_eventually_ge (a := (0 : ℝ)) (tail_pos.mono fun _ h => h.le)

theorem grid_bdd : IsBoundedUnder (· ≤ ·) atTop gridRatio :=
  isBoundedUnder_of_eventually_le grid_upper

theorem grid_bdd_below : IsBoundedUnder (· ≥ ·) atTop gridRatio :=
  isBoundedUnder_of_eventually_ge (a := (0 : ℝ))
    (Eventually.of_forall fun _ => by unfold gridRatio; positivity)

theorem grid_liminf_pos : 0 < liminf gridRatio atTop := by
  obtain ⟨a, ha, h⟩ := grid_lower
  exact ha.trans_le (le_liminf_of_le grid_bdd.isCoboundedUnder_ge h)

theorem tail_liminf : liminf tailRatio atTop = liminf gridRatio atTop :=
  le_antisymm (liminf_le_liminf (Eventually.of_forall tail_le_grid) tail_lower
    grid_bdd.isCoboundedUnder_ge)
    (liminf_le_of_le grid_bdd_below fun _ h =>
      le_liminf_of_le tail_upper.isCoboundedUnder_ge (tail_lower_of_grid h))

theorem tail_limsup_pos : 0 < limsup tailRatio atTop :=
  grid_liminf_pos.trans_le (tail_liminf.symm.le.trans (liminf_le_limsup tail_upper tail_lower))

/-- Use d = cStar(k) + 1. The failure at k forces K(d) > k. -/
private theorem at_failure {k : ℕ} (hk : 1 ≤ k) :
    (gridRatio k + 1 / (k : ℝ) ^ (3 / 8 : ℝ)) ^ (-(8 / 3) : ℝ) ≤
      normalized (cStar k + 1) := by
  have h := lt_of_failure hk (packingDeficiency_eq_cStar_add_one hk).le
  unfold gridRatio normalized
  rw [← add_div, ← Nat.cast_add_one, power_swap]
  exact div_le_div_of_nonneg_right (Nat.cast_le.mpr h.le) (by positivity)

/-- The upper endpoint needs no monotonicity or joining assumption. -/
theorem normalized_limsup :
    limsup normalized atTop = (liminf gridRatio atTop) ^ (-(8 / 3) : ℝ) := by
  apply le_antisymm
  · obtain ⟨f, hf, ft⟩ := exists_seq_tendsto_limsup
      normalized_lower.isCoboundedUnder_le normalized_upper
    have left : Tendsto id (𝓝[<] (liminf gridRatio atTop)) (𝓝 (liminf gridRatio atTop)) :=
      tendsto_id.mono_left nhdsWithin_le_nhds
    apply ge_of_tendsto (left.rpow_const (p := -(8 / 3 : ℝ)) (Or.inl grid_liminf_pos.ne'))
    filter_upwards [self_mem_nhdsWithin, left.eventually (lt_mem_nhds grid_liminf_pos)]
      with a ha pos
    have lo := eventually_lt_of_lt_liminf (show a < liminf gridRatio atTop from ha) grid_bdd_below
    have err := (reciprocal_power (p := 8 / 3) (by norm_num)).comp ft
    have step : Tendsto (fun n => a ^ (-(8 / 3) : ℝ) + 1 / (f n : ℝ) ^ (8 / 3 : ℝ))
        atTop (𝓝 (a ^ (-(8 / 3) : ℝ))) := by
      simpa using err.const_add (a ^ (-(8 / 3) : ℝ))
    apply le_of_tendsto_of_tendsto hf step
    filter_upwards [ft.eventually (eventually_ge_atTop 1), ft.eventually
      (tendsto_last.eventually lo)] with n hn hn'
    exact (upper_at_last hn (lt_trans pos hn')).trans
      (add_le_add_left (Real.rpow_le_rpow_of_nonpos pos hn'.le (by norm_num)) _)
  · obtain ⟨f, hf, ft⟩ := exists_seq_tendsto_liminf grid_bdd.isCoboundedUnder_ge grid_bdd_below
    have err := (reciprocal_power (p := 3 / 8) (by norm_num)).comp ft
    have lim := (hf.add err).rpow_const (p := -(8 / 3 : ℝ))
      (Or.inl (by simpa using grid_liminf_pos.ne'))
    rw [add_zero] at lim
    apply le_limsup_of_le normalized_upper
    intro b hb
    apply le_of_tendsto lim
    filter_upwards [ft.eventually (eventually_ge_atTop 1),
      ((tendsto_add_atTop_nat 1).comp (tendsto_cStar.comp ft)).eventually hb] with n hn h
    exact (at_failure hn).trans h

/-- The lower endpoint retains the tail minimum, even when cStar has upward excursions. -/
theorem normalized_liminf :
    liminf normalized atTop = (limsup tailRatio atTop) ^ (-(8 / 3) : ℝ) := by
  apply le_antisymm
  · obtain ⟨f, hf, ft⟩ := exists_seq_tendsto_limsup tail_lower.isCoboundedUnder_le tail_upper
    apply liminf_le_of_le normalized_lower
    intro b hb
    apply ge_of_tendsto (hf.rpow_const (p := -(8 / 3 : ℝ)) (Or.inl tail_limsup_pos.ne'))
    filter_upwards [ft.eventually (eventually_ge_atTop 1),
      (tendsto_tail.comp ft).eventually hb] with n hn h
    apply h.trans
    simp only [Function.comp_apply, tailRatio, normalized, power_swap]
    exact div_le_div_of_nonneg_right
      (Nat.cast_le.mpr ((inverse hn).mpr le_rfl)) (by positivity)
  · have right : Tendsto id (𝓝[>] (limsup tailRatio atTop)) (𝓝 (limsup tailRatio atTop)) :=
      tendsto_id.mono_left nhdsWithin_le_nhds
    apply le_of_tendsto (right.rpow_const (p := -(8 / 3 : ℝ)) (Or.inl tail_limsup_pos.ne'))
    filter_upwards [self_mem_nhdsWithin] with a ha
    have up := eventually_lt_of_limsup_lt (show limsup tailRatio atTop < a from ha) tail_upper
    apply le_liminf_of_le normalized_upper.isCoboundedUnder_ge
    filter_upwards [eventually_ge_atTop 1, tendsto_threshold.eventually tail_pos,
      tendsto_threshold.eventually up] with d hd pos lt
    exact (Real.rpow_le_rpow_of_nonpos pos lt.le (by norm_num)).trans (lower_at_start hd)

end SquarePacking.Deficiency.Thresholds
