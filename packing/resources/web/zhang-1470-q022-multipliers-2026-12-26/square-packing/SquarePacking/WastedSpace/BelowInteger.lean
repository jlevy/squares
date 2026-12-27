module

public import SquarePacking.Deficiency.CompressionNecessity
public import SquarePacking.Fourier.RealRigidity
public import SquarePacking.Transport.RealSectionDefect

/-! # A uniform waste bound just below an integer

A horizontal central chord has length at least one. At widths in the half-unit
interval below `k`, at most `k - 1` such chords fit on each row. Measuring the
uncovered length in the actual rectangle retains at least half a unit on each
of the tested rows. The phase and inclination estimates bound the contribution
of the ends of the tiles.
-/

@[expose] public section
noncomputable section

open Set Filter MeasureTheory
open scoped ENNReal

namespace SquarePacking.WastedSpace

private theorem near_integer_height_bound :
    ∃ C > (0 : ℝ), ∀ {a b : ℝ} {k m n : ℕ}, 0 < a → 0 < b →
      (k : ℝ) - 1 / 2 ≤ a → a < k → (m : ℝ) ≤ b → ∀ P : Packing (Fin n) a b,
      (m : ℝ) ≤ C * (max 1 P.waste) ^ (8 / 3 : ℝ) := by
  obtain ⟨D, K, δ, hD, hK, hδ, width⟩ := exists_real_phaseDefect_section_bound
  obtain ⟨L, hL, row⟩ := exists_lineInclination_budget.{0}
  obtain ⟨M, hM, coarse⟩ := exists_realPacking_angularEnergy_bound.{0}
  obtain ⟨A, hA, rigid⟩ := exists_realRectangleRigidity
  let c := min δ (1 / K)
  have hc : 0 < c := lt_min hδ (by positivity)
  let S := max A M
  let J := D * (1 / c + S)
  refine ⟨4 * (1 + 257 * M + 2 * L * J), by dsimp [J, S]; positivity, ?_⟩
  intro a b k m n ha hb hak hk hm P
  let E := P.waste
  let B := max 1 E
  have hE : 0 ≤ E := P.waste_nonneg ha.le hb.le
  have hB : 1 ≤ B := le_max_left ..
  have hEB : E ≤ B := le_max_right ..
  have hpos := zero_lt_one.trans_le hB
  let t := c * B ^ (-(2 / 3) : ℝ)
  obtain ⟨ht, htδ, hKt⟩ := energy_cutoff_admissible hB hK hδ
  have hcoarse : P.angularEnergy ≤ M * E ^ 2 := coarse _ P ha.le hb.le
  have henergy : P.smallAngleEnergy (K * t) ≤ S * B ^ (5 / 3 : ℝ) := by
    rcases le_total 1 E with h | h
    · have he := rigid ha hb P h
      change K * t ≤ B ^ (-(2 / 3) : ℝ) at hKt
      rw [show B = E from max_eq_right h] at hKt ⊢
      exact ((P.monotone_smallAngleEnergy hKt).trans he).trans
        (mul_le_mul_of_nonneg_right (le_max_left ..) (by positivity))
    · have he : E ^ 2 ≤ 1 := by nlinarith [mul_nonneg hE (sub_nonneg.mpr h)]
      rw [show B = 1 from max_eq_left h, Real.one_rpow, mul_one]
      exact ((P.smallAngleEnergy_le _).trans hcoarse).trans
        ((mul_le_of_le_one_right hM.le he).trans (le_max_right ..))
  let Z (y : ℝ) := if 0 ≤ y then
    Icc 0 a ∩ TransportDirection.vertical.defectiveSection P.pinwheelCompletion y (1 / 2) else ∅
  have hdiv : E / t ≤ (1 / c) * B ^ (5 / 3 : ℝ) :=
    (div_le_div_of_nonneg_right hEB ht.le).trans_eq (div_energy_cutoff hpos c)
  have hwidth (y : ℝ) : volume (Z y) ≤ ENNReal.ofReal (J * B ^ (5 / 3 : ℝ)) := by
    by_cases hy : 0 ≤ y
    · simp only [Z, ite_eq_left hy]
      apply (width P ha.le hb.le .vertical ht htδ hy).trans (ENNReal.ofReal_le_ofReal ?_)
      calc
        _ ≤ D * ((1 / c) * B ^ (5 / 3 : ℝ) + S * B ^ (5 / 3 : ℝ)) :=
          mul_le_mul_of_nonneg_left (add_le_add hdiv henergy) hD.le
        _ = _ := by dsimp [J]; ring
    · simp [Z, hy]
  have hsub (i : Fin n) (hi : (P.tile i).chordWeight m ≠ 0) {p : Point}
      (hp : p ∈ (P.tile i).openTile) : p.1 ∈ Z p.2 := by
    have hr := P.openTile_subset i hp
    simp only [Z, ite_eq_left hr.2.1.le]
    exact ⟨Ioo_subset_Icc_self hr.1, chordWeight_defect_of_mem P.pinwheelCompletion
      (P.pinwheelCompletion_disjoint ha.le hb.le) (Sum.inl i) hi hp⟩
  have hw := P.volume_pinwheelCompletion_uncovered ha.le
  obtain ⟨_, hi, hrow⟩ := row _ P.pinwheelCompletion (P.pinwheelCompletion_disjoint ha.le hb.le)
    (rect a b) (isCompact_Icc.prod isCompact_Icc) P.pinwheelCompletion_tilted
    (hw ▸ ENNReal.ofReal_ne_top)
  rw [hw, ENNReal.toReal_ofReal hE] at hrow
  have hJ : 0 ≤ J := by dsimp [J, S]; positivity
  have hweights := P.sum_chordWeight_le_of_sections
    (fun z : ExteriorQuadrant × (ℕ × ℕ) => z.1.cell a b z.2) Z
    (mul_nonneg hJ (Real.rpow_nonneg hpos.le _)) hwidth hsub hi
  have hrow' := (le_add_of_nonneg_left (integral_nonneg fun x =>
    lineInclination_nonneg P.pinwheelCompletion Prod.fst x)).trans hrow
  obtain ⟨hpow, hsq⟩ := compression_height_powers hB
  have hwgt : ∑ i, (P.tile i).chordWeight m ≤ L * J * B ^ (8 / 3 : ℝ) := calc
    _ ≤ _ := hweights
    _ ≤ (L * B) * (J * B ^ (5 / 3 : ℝ)) := mul_le_mul_of_nonneg_right
      (hrow'.trans (mul_le_mul_of_nonneg_left hEB hL.le)) (by positivity)
    _ = _ := by rw [← hpow]; ring
  have htwo := (pow_le_pow_left₀ hE hEB 2).trans hsq
  have hone : E ≤ B ^ (8 / 3 : ℝ) := hEB.trans (Real.self_le_rpow_of_one_le hB (by norm_num))
  have hch := P.height_le_chordWeight_of_width ha.le hm
    (fun y => (P.sum_chordLength_le_width ha.le y).trans_lt hk)
  have hhalf : (m : ℝ) / 4 ≤ (m / 2 : ℝ) * (a - (k - 1 : ℝ)) := by
    nlinarith [mul_nonneg (Nat.cast_nonneg (α := ℝ) m) (sub_nonneg.mpr hak)]
  have hang := hcoarse.trans (mul_le_mul_of_nonneg_left htwo hM.le)
  change (m : ℝ) ≤ _ * B ^ (8 / 3 : ℝ)
  linarith [hhalf.trans hch]

/-- In a rectangle with a width within half a unit strictly below an integer,
the waste is at least a constant times the three-eighths power of its height,
uniformly in the width, for all sufficiently large integer heights. -/
theorem minimumRectWaste_below_integer_three_eighths :
    ∃ c > (0 : ℝ), ∀ᶠ m : ℕ in atTop, ∀ {k : ℕ} {a b : ℝ}, 0 < a →
      (k : ℝ) - 1 / 2 ≤ a → a < k → (m : ℝ) ≤ b →
      c * (m : ℝ) ^ (3 / 8 : ℝ) ≤ minimumRectWaste a b := by
  obtain ⟨C, hC, bound⟩ := near_integer_height_bound
  refine ⟨(C ^ (3 / 8 : ℝ))⁻¹, by positivity, ?_⟩
  filter_upwards [tendsto_natCast_atTop_atTop.eventually_gt_atTop C] with m hm
  intro k a b ha hak hk hb
  obtain ⟨P⟩ := packingNumber_attained a b
  have h := bound ha ((hC.trans hm).trans_le hb) hak hk hb P
  have he : 1 ≤ P.waste := by
    by_contra! hs
    rw [max_eq_left hs.le, Real.one_rpow, mul_one] at h
    exact hm.not_ge h
  rw [max_eq_right he] at h
  have hE := three_eighths_of_height_bound hC (zero_le_one.trans he) (Nat.cast_nonneg m) h
  simpa only [Packing.waste, Fintype.card_fin, minimumRectWaste] using hE

/-- The same absolute constant works for every shortfall in `(0, 1/2]`. -/
theorem minimumWaste_below_integer_three_eighths :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ δ : ℝ, 0 < δ → δ ≤ 1 / 2 →
      c * (k : ℝ) ^ (3 / 8 : ℝ) ≤ minimumWaste (k - δ) := by
  obtain ⟨c, hc, h⟩ := minimumRectWaste_below_integer_three_eighths
  obtain ⟨m₀, hm⟩ := eventually_atTop.mp h
  refine ⟨c / 2 ^ (3 / 8 : ℝ), by positivity, ?_⟩
  filter_upwards [eventually_ge_atTop (m₀ + 2)] with k hk
  intro δ hδ hd
  have hsub : (↑(k - 1) : ℝ) = (k : ℝ) - 1 := by rw [Nat.cast_sub (by omega : 1 ≤ k)]; norm_num
  have hk' : (2 : ℝ) ≤ k := by exact_mod_cast (show 2 ≤ k by omega)
  have hs := @hm (k - 1) (by omega) k ((k : ℝ) - δ) ((k : ℝ) - δ)
    (by linarith) (by linarith) (by linarith) (by rw [hsub]; linarith)
  have hpow := Real.rpow_le_rpow (Nat.cast_nonneg k)
    (show (k : ℝ) ≤ 2 * (↑(k - 1 : ℕ) : ℝ) by rw [hsub]; linarith) (by norm_num : (0 : ℝ) ≤ 3 / 8)
  rw [Real.mul_rpow (by norm_num) (Nat.cast_nonneg _)] at hpow
  calc
    _ ≤ c / 2 ^ (3 / 8 : ℝ) * (2 ^ (3 / 8 : ℝ) * (↑(k - 1) : ℝ) ^ (3 / 8 : ℝ)) :=
      mul_le_mul_of_nonneg_left hpow (by positivity)
    _ = c * (↑(k - 1) : ℝ) ^ (3 / 8 : ℝ) := by field_simp
    _ ≤ _ := hs

/-- In a narrow rectangle the loss is also proportional to the aspect ratio.
This applies to every positive integer height, with an absolute constant. -/
theorem minimumRectWaste_below_integer_aspect_ratio :
    ∃ c > (0 : ℝ), ∀ {k b : ℕ} {a : ℝ}, 1 ≤ a → (k : ℝ) - 1 / 2 ≤ a → a < k →
      c * (b : ℝ) / a ≤ minimumRectWaste a b := by
  obtain ⟨A, hA, angles⟩ := exists_smallAngleEnergy_le_short_side.{0}
  obtain ⟨L, hL, row⟩ := exists_lineInclination_budget.{0}
  let C := 1 + 257 * A + 2 * L
  have hC : 0 < C := by dsimp [C]; positivity
  refine ⟨(4 * C)⁻¹, by positivity, ?_⟩
  intro k b a ha hak hk
  obtain ⟨P⟩ := packingNumber_attained a b
  let E := P.waste
  have hE : 0 ≤ E := P.waste_nonneg (zero_le_one.trans ha) (Nat.cast_nonneg _)
  have hinc (i) : (P.tile i).inclination ≤ 1 :=
    (P.tile i).inclination_le.trans (by linarith [Real.pi_le_four])
  have he : P.angularEnergy ≤ A * E * a := by
    have h := angles _ P (zero_le_one.trans ha) (Nat.cast_nonneg b) (zero_le_one : (0 : ℝ) ≤ 1)
    simpa only [Packing.angularEnergy, Packing.smallAngleEnergy, hinc, ite_true, one_mul, E] using
      h.trans (mul_le_mul_of_nonneg_left (min_le_left ..) (by positivity))
  let ext (z : ExteriorQuadrant × (ℕ × ℕ)) := z.1.cell a b z.2
  have hw := P.volume_pinwheelCompletion_uncovered (zero_le_one.trans ha)
  obtain ⟨_, hi, hrow⟩ := row _ P.pinwheelCompletion
    (P.pinwheelCompletion_disjoint (zero_le_one.trans ha) (Nat.cast_nonneg _))
    (rect a b) (isCompact_Icc.prod isCompact_Icc) P.pinwheelCompletion_tilted
    (hw ▸ ENNReal.ofReal_ne_top)
  rw [hw, ENNReal.toReal_ofReal hE] at hrow
  have hr := (le_add_of_nonneg_left (integral_nonneg fun x =>
    lineInclination_nonneg P.pinwheelCompletion Prod.fst x)).trans hrow
  have hweights := P.sum_chordWeight_le_of_sections (m := b) ext (fun _ => Icc 0 a)
    (zero_le_one.trans ha) (fun _ => by simp [Real.volume_Icc])
    (fun i _ _ hp => Ioo_subset_Icc_self (P.openTile_subset i hp).1) hi
  have hweight := hweights.trans (mul_le_mul_of_nonneg_right hr (zero_le_one.trans ha))
  have hch := P.height_le_chordWeight_of_width (zero_le_one.trans ha) (m := b) le_rfl
    (fun y => (P.sum_chordLength_le_width (zero_le_one.trans ha) y).trans_lt hk)
  have hlen : (b : ℝ) / 4 ≤ (b / 2 : ℝ) * (a - (k - 1 : ℝ)) := by
    nlinarith [mul_nonneg (Nat.cast_nonneg (α := ℝ) b) (sub_nonneg.mpr hak)]
  have hm : (b : ℝ) ≤ (4 * C) * (E * a) := by
    dsimp only [C]; linarith [hlen.trans hch, le_mul_of_one_le_right hE ha]
  apply (div_le_iff₀ (zero_lt_one.trans_le ha)).mpr
  have h := (inv_mul_le_iff₀ (by positivity : 0 < 4 * C)).mpr hm
  simpa only [E, Packing.waste, minimumRectWaste, Fintype.card_fin] using h

/-- A prescribed count in the last grid row leaves at least the smaller of the
deletion count and a constant times the three-eighths power of the grid side. -/
theorem minimumSide_area_excess_below_square :
    ∃ c > (0 : ℝ), ∀ᶠ k : ℕ in atTop, ∀ m : ℕ, m ≤ k →
      min (m : ℝ) (c * (k : ℝ) ^ (3 / 8 : ℝ)) ≤
        minimumSide (k ^ 2 - m) ^ 2 - ((k ^ 2 - m : ℕ) : ℝ) := by
  obtain ⟨c, hc, lower⟩ := minimumWaste_below_integer_three_eighths
  have grow : Tendsto (fun k : ℕ => c * (k : ℝ) ^ (3 / 8 : ℝ)) atTop atTop :=
    (tendsto_const_mul_atTop_of_pos hc).mpr
      ((tendsto_rpow_atTop (by norm_num : (0 : ℝ) < 3 / 8)).comp tendsto_natCast_atTop_atTop)
  refine ⟨c, hc, ?_⟩
  filter_upwards [lower, grow.eventually_gt_atTop (1 / 4 : ℝ), eventually_ge_atTop 1]
    with k hlow hg hk
  intro m hm
  have hsq : m ≤ k ^ 2 := hm.trans (Nat.le_pow (by decide : 0 < 2))
  let n := k ^ 2 - m
  let s := minimumSide n
  have hcount : (n : ℝ) = (k : ℝ) ^ 2 - m := by simp [n, Nat.cast_sub hsq]
  have hsk : s ≤ k := (minimumSide_mono (Nat.sub_le (k ^ 2) m)).trans_eq (minimumSide_sq k)
  obtain ⟨hs, ⟨P⟩⟩ := minimumSide_attained n
  have half : (k : ℝ) - 1 / 2 < s := by
    by_contra! h
    let x := (k : ℝ) - 1 / 2
    have hx : 0 ≤ x := hs.trans h
    have hfit := (P.enlarge h h).card_le_packingNumber hx hx
    have hN : (n : ℝ) ≤ packingNumber x x := by
      exact_mod_cast (by simpa only [Fintype.card_fin] using hfit : n ≤ _)
    have hw := hlow (1 / 2) (by norm_num) le_rfl
    change _ ≤ x * x - packingNumber x x at hw
    have hm' : (m : ℝ) ≤ k := by exact_mod_cast hm
    dsimp [x] at hN hw
    nlinarith
  change _ ≤ s ^ 2 - n
  rcases hsk.eq_or_lt with he | he
  · rw [he, hcount]; exact (min_le_left ..).trans_eq (by ring)
  · have h := hlow ((k : ℝ) - s) (by linarith) (by linarith)
    rw [sub_sub_cancel] at h
    have hW := minimumWaste_le (x := s) P hs
    exact (min_le_right ..).trans ((h.trans hW).trans_eq
      (by simp [Packing.waste, s, pow_two]))

end SquarePacking.WastedSpace
