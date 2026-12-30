module

public import SquarePacking.StripMeasure.Sections
public import SquarePacking.StripMeasure.TileMass

/-! # The area, line, and point measures of the horizontal strip -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking.StripMeasure

def horizontalVolume (a : ℝ) : Measure ℝ := volume.restrict (Ioo 0 a)

def stripArea (a b : ℝ) : Measure Point :=
  (horizontalVolume a).prod (volume.restrict (Ioc 1 (b - 1)))

def lineMeasure (a y : ℝ) : Measure Point :=
  Measure.map (fun x : ℝ => (x, y)) (horizontalVolume a)

def pointMeasure (a y : ℝ) : Measure Point :=
  ∑ j : Fin (⌈a⌉₊ - 1), Measure.dirac (((j.val : ℝ) + 1), y)

/-- The strip measure of Section 5. Lines and atoms have weight one half.
The open or half-open endpoints of the Lebesgue restrictions have zero mass. -/
def stripMeasure (a b : ℝ) : Measure Point :=
  stripArea a b + ENNReal.ofReal (1 / 2) • (lineMeasure a 1 + lineMeasure a (b - 1) +
    pointMeasure a (4 / 5) + pointMeasure a (b - 4 / 5))

private theorem ofReal_score {v l r p q : ℝ} (hv : 0 ≤ v) (hl : 0 ≤ l) (hr : 0 ≤ r)
    (hp : 0 ≤ p) (hq : 0 ≤ q) :
    ENNReal.ofReal (v + (l + r + p + q) / 2) = ENNReal.ofReal v + ENNReal.ofReal (1 / 2) *
      (ENNReal.ofReal l + ENNReal.ofReal r + ENNReal.ofReal p + ENNReal.ofReal q) := by
  rw [show (l + r + p + q) / 2 = 1 / 2 * (l + r + p + q) by ring]
  rw [ENNReal.ofReal_add hv (show 0 ≤ (1 / 2 : ℝ) * (l + r + p + q) by positivity),
    ENNReal.ofReal_mul (by norm_num : (0 : ℝ) ≤ 1 / 2),
    ENNReal.ofReal_add (by positivity : 0 ≤ l + r + p) hq,
    ENNReal.ofReal_add (add_nonneg hl hr) hp, ENNReal.ofReal_add hl hr]

private theorem line_apply (a y : ℝ) {S : Set Point} (hS : MeasurableSet S) :
    lineMeasure a y S = horizontalVolume a ((fun x => (x, y)) ⁻¹' S) :=
  Measure.map_apply (measurable_id.prodMk measurable_const) hS

private theorem points_univ (a y : ℝ) :
    pointMeasure a y univ = (⌈a⌉₊ - 1 : ℕ) := by
  simp [pointMeasure, sum_apply]

/-- Total strip mass, equal to `ab - (a + 1 - ⌈a⌉)` in the paper. -/
theorem stripMeasure_univ {a b : ℝ} (ha : 2 ≤ a) (hb : 3 ≤ b) :
    stripMeasure a b univ = ENNReal.ofReal (a * (b - 1) + (⌈a⌉₊ - 1 : ℕ)) := by
  let m : ℝ := (⌈a⌉₊ - 1 : ℕ)
  have hm : 0 ≤ m := Nat.cast_nonneg _
  have he : a * (b - 1) + m = a * (b - 2) + (a + a + m + m) / 2 := by ring
  have area : stripArea a b univ = ENNReal.ofReal (a * (b - 2)) := by
    unfold stripArea horizontalVolume
    rw [← univ_prod_univ, Measure.prod_prod]
    simp [Real.volume_Ioo, Real.volume_Ioc, ENNReal.ofReal_mul (show 0 ≤ a by linarith),
      show b - 1 - 1 = b - 2 by ring]
  have line (y : ℝ) : lineMeasure a y univ = ENNReal.ofReal a := by
    simp [line_apply _ _ MeasurableSet.univ, horizontalVolume, Real.volume_Ioo]
  change _ = ENNReal.ofReal (a * (b - 1) + m)
  rw [he, ofReal_score (mul_nonneg (by linarith) (by linarith)) (by linarith) (by linarith) hm hm]
  simp only [stripMeasure, add_apply, smul_apply, smul_eq_mul, area, line, points_univ, m]
  norm_num

/-- The open interior viewed in the coordinates of the enlarged container. -/
def Tile.interiorSet (T : Tile) : Set Point := {p | T.inside p.1 p.2}

theorem Tile.measurable_interiorSet (T : Tile) : MeasurableSet T.interiorSet := by
  exact T.square.isOpen_openTile.measurableSet.preimage (f := fun p : Point =>
    (p.1 / T.profile.side, p.2 / T.profile.side)) (by fun_prop)

/-- Every enlarged open tile fitting inside the target rectangle has strip mass greater than one. -/
theorem Tile.one_lt_measure (T : Tile) {a b : ℝ} (hb : 3 ≤ b)
    (hx : ∀ x y, T.inside x y → x ∈ Ioo 0 a)
    (hz : 0 ≤ T.bottom) (hZ : T.bottom + T.profile.height ≤ b) :
    1 < stripMeasure a b T.interiorSet := by
  let Q := T.profile
  let z := T.bottom
  let w (y : ℝ) := Q.width (y - z)
  let A (y : ℝ) := Q.atom (y - z)
  have hs := T.measurable_interiorSet
  have hpre (y : ℝ) : MeasurableSet ((fun x : ℝ => (x, y)) ⁻¹' T.interiorSet) :=
    hs.preimage (measurable_id.prodMk measurable_const)
  have section_bound (y : ℝ) :
      ENNReal.ofReal (w y) ≤ horizontalVolume a ((fun x => (x, y)) ⁻¹' T.interiorSet) := by
    obtain ⟨l, hl⟩ := T.row_interval y
    rw [horizontalVolume, Measure.restrict_apply (hpre y)]
    have hh : Ioo l (l + w y) ⊆ ((fun x => (x, y)) ⁻¹' T.interiorSet) ∩ Ioo 0 a :=
      fun x hi => ⟨hl x hi, hx x y (hl x hi)⟩
    simpa [Real.volume_Ioo] using (measure_mono (μ := volume) hh)
  have line (y : ℝ) : ENNReal.ofReal (w y) ≤ lineMeasure a y T.interiorSet := by
    rw [line_apply _ _ hs]
    exact section_bound y
  have atom (y : ℝ) : ENNReal.ofReal (A y) ≤ pointMeasure a y T.interiorSet := by
    by_cases hw : 1 < w y
    swap
    · change ENNReal.ofReal (if 1 < w y then 1 else 0) ≤ _
      simp [hw]
    obtain ⟨l, hl⟩ := T.row_interval y
    have sub : Ioo l (l + w y) ⊆ Ioo 0 a := fun x hi => hx x y (hl x hi)
    have bounds := (Ioo_subset_Ioo_iff (show l < l + w y by linarith)).mp sub
    have hi : (⌊l⌋₊ : ℝ) + 1 ∈ Ioo l (l + w y) :=
      ⟨Nat.lt_floor_add_one _, by linarith [Nat.floor_le bounds.1]⟩
    have hj : ⌊l⌋₊ + 1 < ⌈a⌉₊ := Nat.lt_ceil.mpr (by simpa using (sub hi).2)
    let j : Fin (⌈a⌉₊ - 1) := ⟨⌊l⌋₊, by omega⟩
    have hp : ((j.val : ℝ) + 1, y) ∈ T.interiorSet := hl _ hi
    have h := Finset.single_le_sum (f := fun i : Fin (⌈a⌉₊ - 1) =>
      Measure.dirac (((i.val : ℝ) + 1), y) T.interiorSet) (fun _ _ => bot_le) (Finset.mem_univ j)
    rw [Measure.dirac_apply_of_mem hp] at h
    change ENNReal.ofReal (if 1 < w y then 1 else 0) ≤ _
    simpa [hw, pointMeasure, sum_apply] using h
  have hab : 1 ≤ b - 1 := by linarith
  have hi : IntervalIntegrable w volume 1 (b - 1) := by
    simpa [w] using (Q.intervalIntegrable_width (1 - z) (b - 1 - z)).comp_sub_right z
  have harea : ENNReal.ofReal (∫ y in 1..b - 1, w y) ≤ stripArea a b T.interiorSet := by
    rw [intervalIntegral.integral_of_le hab, ofReal_integral_eq_lintegral_ofReal hi.1
      (ae_of_all _ fun _ => Q.width_nonneg _)]
    change _ ≤ ((horizontalVolume a).prod (volume.restrict (Ioc 1 (b - 1)))) T.interiorSet
    let : SigmaFinite (horizontalVolume a) := by unfold horizontalVolume; infer_instance
    rw [Measure.prod_apply_symm hs]
    exact lintegral_mono section_bound
  have hmass : 1 < (∫ y in 1..b - 1, w y) +
      (w 1 + w (b - 1) + A (4 / 5) + A (b - 4 / 5)) / 2 := Q.one_lt_strip_mass hb hz hZ
  have hstrict := (ENNReal.ofReal_lt_ofReal_iff (zero_lt_one.trans hmass)).mpr hmass
  have hv := intervalIntegral.integral_nonneg (μ := volume) hab (fun y _ => Q.width_nonneg (y - z))
  rw [ENNReal.ofReal_one, ofReal_score hv (Q.width_nonneg _) (Q.width_nonneg _)
    (Q.atom_nonneg _) (Q.atom_nonneg _)] at hstrict
  apply hstrict.trans_le
  simp only [stripMeasure, add_apply, smul_apply, smul_eq_mul]
  apply add_le_add harea
  gcongr <;> first | exact line _ | exact atom _

end SquarePacking.StripMeasure
