module

public import SquarePacking.StripMeasure.Profile

/-! # Area of a horizontal cap and the two boundary estimates -/

@[expose] public section
noncomputable section

open Set MeasureTheory

namespace SquarePacking.StripMeasure.Profile

variable (Q : Profile)

private theorem integral_triangle {d : ℝ} (hd : 0 ≤ d) (hl : d ≤ Q.leg) :
    (∫ t in 0..d, Q.width t) = d * (d / Q.slopeProduct) / 2 := by
  calc
    _ = ∫ t in 0..d, t / Q.slopeProduct := by
      apply intervalIntegral.integral_congr_Ioo_of_le hd
      intro t ht
      simp [width, Q.depth_lower (ht.2.le.trans (hl.trans Q.leg_le_half)),
        not_le.mpr ht.1, ht.2.trans_le hl]
    _ = _ := by rw [intervalIntegral.integral_div, integral_id]; ring

theorem integral_cap {d : ℝ} (hd : d ≤ Q.height / 2) :
    (∫ t in 0..d, Q.width t) = Q.cap d := by
  by_cases h0 : d ≤ 0
  · rw [cap, ite_eq_left h0, intervalIntegral.integral_symm]
    have h : (∫ t in d..0, Q.width t) = ∫ _ in d..0, (0 : ℝ) := by
      apply intervalIntegral.integral_congr_Ioo_of_le h0
      intro t ht
      have ht' : t ≤ Q.height / 2 := by linarith [Q.height_gt_one, ht.2]
      simp [width, Q.depth_lower ht', ht.2.le]
    simp [h]
  by_cases hl : d < Q.leg
  · simpa [cap, h0, hl] using Q.integral_triangle (by linarith) hl.le
  have hp : (∫ t in Q.leg..d, Q.width t) = ∫ _ in Q.leg..d, Q.plateau := by
    apply intervalIntegral.integral_congr_Ioo_of_le (le_of_not_gt hl)
    intro t ht
    simp [width, Q.depth_lower (ht.2.le.trans hd), not_le.mpr (Q.leg_nonneg.trans_lt ht.1),
      not_lt.mpr ht.1.le]
  have he : Q.leg * (Q.leg / Q.slopeProduct) = Q.leg * Q.plateau := by
    rcases Q.leg_nonneg.eq_or_lt with h | h
    · simp [← h]
    · rw [(div_eq_iff (Q.product_pos h le_rfl).ne').mpr Q.plateau_mul_product.symm]
  rw [← intervalIntegral.integral_add_adjacent_intervals (Q.intervalIntegrable_width 0 Q.leg)
    (Q.intervalIntegrable_width Q.leg d), Q.integral_triangle Q.leg_nonneg le_rfl, he, hp,
    intervalIntegral.integral_const, cap, ite_eq_right h0, ite_eq_right hl]
  simp only [smul_eq_mul]
  ring

theorem cap_half : Q.cap (Q.height / 2) = Q.side ^ 2 / 2 := by
  rw [cap, ite_eq_right (by linarith [Q.height_gt_one]), ite_eq_right (not_lt.mpr Q.leg_le_half)]
  unfold plateau height leg
  field_simp [Q.c_pos.ne']
  ring

theorem cap_le_half {d : ℝ} (h : d ≤ Q.height / 2) : Q.cap d ≤ Q.side ^ 2 / 2 := by
  rw [← Q.cap_half, ← Q.integral_cap h, ← Q.integral_cap le_rfl]
  have he := intervalIntegral.integral_add_adjacent_intervals (Q.intervalIntegrable_width 0 d)
    (Q.intervalIntegrable_width d (Q.height / 2))
  linarith [intervalIntegral.integral_nonneg (μ := volume) h (fun t _ => Q.width_nonneg t)]

/-- Cumulative area from the bottom, extended by zero below and full area above. -/
def cumulative (t : ℝ) :=
  if t ≤ Q.height / 2 then Q.cap t else Q.side ^ 2 - Q.cap (Q.height - t)

theorem integral_cumulative (t : ℝ) : (∫ y in 0..t, Q.width y) = Q.cumulative t := by
  by_cases ht : t ≤ Q.height / 2
  · simpa [cumulative, ht] using Q.integral_cap ht
  let m := Q.height / 2
  have href : (∫ y in m..t, Q.width y) = ∫ y in Q.height - t..m, Q.width y := by
    have he := intervalIntegral.integral_comp_sub_left (a := m) (b := t) Q.width Q.height
    simpa only [Q.width_reflect, show Q.height - m = m by dsimp [m]; ring] using he
  have h₁ := intervalIntegral.integral_add_adjacent_intervals (Q.intervalIntegrable_width 0 m)
    (Q.intervalIntegrable_width m t)
  have h₂ := intervalIntegral.integral_add_adjacent_intervals
    (Q.intervalIntegrable_width 0 (Q.height - t)) (Q.intervalIntegrable_width (Q.height - t) m)
  rw [href] at h₁
  have hm : (∫ y in 0..m, Q.width y) = Q.side ^ 2 / 2 := (Q.integral_cap le_rfl).trans Q.cap_half
  rw [hm] at h₁ h₂
  rw [Q.integral_cap (by linarith : Q.height - t ≤ Q.height / 2)] at h₂
  simp only [cumulative, ite_eq_right ht]
  linarith

theorem integral_width (a b : ℝ) :
    (∫ t in a..b, Q.width t) = Q.cumulative b - Q.cumulative a := by
  have he := intervalIntegral.integral_add_adjacent_intervals (Q.intervalIntegrable_width 0 a)
    (Q.intervalIntegrable_width a b)
  rw [Q.integral_cumulative, Q.integral_cumulative] at he
  linarith

theorem cumulative_reflect (t : ℝ) : Q.cumulative (Q.height - t) = Q.side ^ 2 - Q.cumulative t := by
  rcases lt_trichotomy t (Q.height / 2) with h | h | h
  · simp [cumulative, h.le, show ¬ Q.height - t ≤ Q.height / 2 by linarith]
  · rw [h, show Q.height - Q.height / 2 = Q.height / 2 by ring]
    simp [cumulative, Q.cap_half]
    ring
  · simp [cumulative, not_le.mpr h, show Q.height - t ≤ Q.height / 2 by linarith]

/-- A boundary cut on the far side of the center loses at most this much
after half its chord length is credited to the tile. -/
theorem center_cut {d : ℝ} (hd : d ≤ Q.height / 2) :
    Q.cap d - Q.width d / 2 ≤ (Q.side ^ 2 - Q.side) / 2 := by
  have hbase : 0 ≤ Q.side ^ 2 - Q.side := by nlinarith [Q.enlarged, sq_nonneg (Q.side - 1)]
  by_cases h0 : d ≤ 0
  · simp [cap, width, Q.depth_lower hd, h0]; linarith
  by_cases hl : d < Q.leg
  · simp [cap, width, Q.depth_lower hd, h0, hl]
    have hw := div_nonneg (le_of_not_ge h0) (Q.product_pos (lt_of_not_ge h0) hl.le).le
    nlinarith [mul_nonneg (show 0 ≤ 1 - d by linarith [Q.leg_lt_one]) hw]
  · have hw : Q.width d = Q.plateau := by simp [width, Q.depth_lower hd, h0, hl]
    rw [hw]
    linarith [Q.cap_le_half hd, Q.plateau_ge]

/-- Area above the cut at height one plus half its chord, when the center is below it. -/
theorem boundary_cut {d : ℝ} (hlo : Q.height - 1 ≤ d) (hd : d ≤ Q.height / 2) :
    Q.side ^ 2 - Q.side / 2 ≤ Q.cap d + Q.width d / 2 := by
  have h0 : 0 < d := by linarith [Q.height_gt_one]
  by_cases hl : d < Q.leg
  · have hp := Q.product_pos h0 hl.le
    have hid : (Q.c + Q.s) ^ 2 = 1 + 2 * Q.slopeProduct := by
      dsimp [slopeProduct]; nlinarith [Q.unit]
    have hh : 0 ≤ Q.side - (Q.c + Q.s) + Q.slopeProduct := by
      nlinarith [sq_nonneg (Q.c + Q.s - 1), Q.enlarged]
    have hcalc : (Q.height - 1) * Q.height -
        (2 * Q.side ^ 2 - Q.side) * Q.slopeProduct =
        Q.side ^ 2 + Q.side * (Q.slopeProduct - (Q.c + Q.s)) := by
      unfold height
      linear_combination Q.side ^ 2 * hid
    have hmono := mul_le_mul hlo (show Q.height ≤ d + 1 by linarith)
      (by linarith [Q.height_gt_one]) h0.le
    simp only [cap, width, Q.depth_lower hd, ite_eq_right (not_le.mpr h0), ite_eq_left hl]
    field_simp [hp.ne']
    nlinarith [mul_nonneg Q.side_pos.le hh]
  · simp only [cap, width, Q.depth_lower hd, ite_eq_right (not_le.mpr h0), ite_eq_right hl]
    have hcs : 1 ≤ Q.side * Q.s + Q.c := by
      nlinarith [Q.h_ge_one, mul_nonneg (sub_nonneg.mpr Q.enlarged.le) Q.s_nonneg]
    have h := mul_le_mul_of_nonneg_left hlo (Q.side_pos.le.trans Q.plateau_ge)
    unfold plateau height leg at *
    field_simp [Q.c_pos] at h ⊢
    nlinarith [mul_nonneg Q.side_pos.le (sub_nonneg.mpr hcs)]

/-- The row of atoms at height 4/5 cuts an open chord longer than one. -/
theorem atom_chord {t : ℝ} (hl : Q.height / 2 - 1 / 5 ≤ t) (hu : t ≤ 4 / 5) :
    1 < Q.width t := by
  let h := Q.c + Q.s
  have he : h ^ 2 = 1 + 2 * Q.slopeProduct := by dsimp [h, slopeProduct]; nlinarith [Q.unit]
  have ha := Q.h_ge_one
  have hb := Q.h_le
  change 1 ≤ h at ha
  change h ≤ 17 / 12 at hb
  have hH : h ≤ Q.height := by
    change h ≤ Q.side * h
    exact le_mul_of_one_le_left (by linarith) Q.enlarged.le
  have h₁ : Q.slopeProduct < h / 2 - 1 / 5 := by
    nlinarith [mul_le_mul_of_nonneg_left (sub_nonneg.mpr hb) (show 0 ≤ h + 5 / 12 by linarith)]
  have h₂ : Q.slopeProduct < h - 4 / 5 := by
    nlinarith [mul_nonneg (sub_nonneg.mpr hb) (show 0 ≤ h - 1 by linarith)]
  have hd : Q.slopeProduct < Q.depth t := lt_min (by linarith) (by linarith)
  have hp : 0 ≤ Q.slopeProduct := mul_nonneg Q.s_nonneg Q.c_pos.le
  have hd0 := hp.trans_lt hd
  unfold width
  dsimp only
  rw [ite_eq_right (not_le.mpr hd0)]
  split_ifs with hleg
  · rw [lt_div_iff₀ (Q.product_pos hd0 hleg.le), one_mul]
    exact hd
  · exact Q.enlarged.trans_le Q.plateau_ge

end SquarePacking.StripMeasure.Profile
