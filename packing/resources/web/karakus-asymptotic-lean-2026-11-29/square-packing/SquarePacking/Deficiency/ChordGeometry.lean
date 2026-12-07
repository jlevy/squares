module

public import SquarePacking.Transport.SectionGeometry
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds

/-! # Horizontal chords of a unit square

Inside the central band both lateral sides meet the section and the chord has
length exactly the secant of the signed angle. The area outside this band is
at most twice the inclination. These estimates also hold at zero inclination.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking.UnitSquare

def chordSection (q : UnitSquare) (y : ℝ) : Set ℝ := (fun x => (x, y)) ⁻¹' q.openTile

def chordLength (q : UnitSquare) (y : ℝ) : ℝ := volume.real (q.chordSection y)

def chordBand (q : UnitSquare) : Set ℝ :=
  let r := (Real.cos q.signedAngle - |Real.sin q.signedAngle|) / 2
  Ioo (q.center.2 - r) (q.center.2 + r)

theorem measurableSet_chordSection (q : UnitSquare) (y : ℝ) : MeasurableSet (q.chordSection y) :=
  q.isOpen_openTile.measurableSet.preimage (measurable_id.prodMk measurable_const)

theorem measurable_chordLength (q : UnitSquare) : Measurable q.chordLength :=
  (measurable_measure_prodMk_right (μ := volume) q.isOpen_openTile.measurableSet).ennreal_toReal

theorem measurableSet_chordBand (q : UnitSquare) : MeasurableSet q.chordBand := measurableSet_Ioo

theorem chordLength_nonneg (q : UnitSquare) (y : ℝ) : 0 ≤ q.chordLength y := measureReal_nonneg

private theorem cos_pos (q : UnitSquare) : 0 < Real.cos q.signedAngle := by
  apply Real.cos_pos_of_mem_Ioo
  exact abs_lt.mp (lt_of_le_of_lt (show |q.signedAngle| ≤ Real.pi / 4 by
    rw [q.abs_signedAngle]; exact q.inclination_le) (by linarith [Real.pi_pos]))

private def chordStrip (q : UnitSquare) (y : ℝ) : Set ℝ :=
  let c := Real.cos q.signedAngle
  let d := (y - q.center.2) * Real.sin q.signedAngle
  Ioo ((q.center.1 * c - 1 / 2 - d) / c) ((q.center.1 * c + 1 / 2 - d) / c)

private theorem mem_chordStrip (q : UnitSquare) (x y : ℝ) :
    x ∈ q.chordStrip y ↔ |(q.canonical.coord (x, y)).1| < 1 / 2 := by
  unfold chordStrip
  rw [mem_Ioo, div_lt_iff₀ q.cos_pos, lt_div_iff₀ q.cos_pos, abs_lt]
  dsimp [coord, canonical]
  constructor <;> rintro ⟨h₁, h₂⟩ <;> constructor <;> linarith

private theorem volume_chordStrip (q : UnitSquare) (y : ℝ) :
    volume (q.chordStrip y) = ENNReal.ofReal (1 / Real.cos q.signedAngle) := by
  unfold chordStrip
  rw [Real.volume_Ioo]
  congr 1
  ring

private theorem chordSection_subset_strip (q : UnitSquare) (y : ℝ) :
    q.chordSection y ⊆ q.chordStrip y := by
  intro x hx
  have hp : (x, y) ∈ q.canonical.openTile := q.openTile_canonical.symm ▸ hx
  exact (q.mem_chordStrip x y).mpr (abs_lt.mpr hp.1)

theorem volume_chordSection_ne_top (q : UnitSquare) (y : ℝ) :
    volume (q.chordSection y) ≠ ⊤ :=
  ((measure_mono (q.chordSection_subset_strip y)).trans_lt
    (q.volume_chordStrip y ▸ ENNReal.ofReal_lt_top)).ne

theorem chordLength_le_sec (q : UnitSquare) (y : ℝ) :
    q.chordLength y ≤ 1 / Real.cos q.signedAngle := by
  have h := measure_mono (μ := volume) (q.chordSection_subset_strip y)
  rw [q.volume_chordStrip] at h
  exact (ENNReal.toReal_mono ENNReal.ofReal_ne_top h).trans_eq
    (ENNReal.toReal_ofReal (by positivity [q.cos_pos]))

theorem chordLength_le_one_add (q : UnitSquare) (y : ℝ) :
    q.chordLength y ≤ 1 + q.inclination ^ 2 * q.chordLength y := by
  have hc := (le_div_iff₀ q.cos_pos).mp (q.chordLength_le_sec y)
  have ht := Real.one_sub_sq_div_two_le_cos (x := q.signedAngle)
  have he : q.inclination ^ 2 = q.signedAngle ^ 2 := by rw [← q.abs_signedAngle, sq_abs]
  rw [he]
  nlinarith [mul_nonneg (show 0 ≤ Real.cos q.signedAngle - (1 - q.signedAngle ^ 2) by
    nlinarith [sq_nonneg q.signedAngle]) (q.chordLength_nonneg y)]

private theorem height_eq (q : UnitSquare) (p : Point) :
    p.2 - q.center.2 = (q.canonical.coord p).1 * Real.sin q.signedAngle +
      (q.canonical.coord p).2 * Real.cos q.signedAngle := by
  have h := congrArg Prod.snd (q.canonical.verticalLine_coord p)
  change q.center.2 + (q.canonical.coord p).1 * Real.sin q.signedAngle +
    (q.canonical.coord p).2 * Real.cos q.signedAngle = p.2 at h
  linarith

private theorem mem_band_iff (q : UnitSquare) (y : ℝ) :
    y ∈ q.chordBand ↔
      |y - q.center.2| < (Real.cos q.signedAngle - |Real.sin q.signedAngle|) / 2 := by
  rw [chordBand, mem_Ioo, abs_lt]
  constructor <;> rintro ⟨h₁, h₂⟩ <;> constructor <;> linarith

theorem chordLength_on_band (q : UnitSquare) {y : ℝ} (hy : y ∈ q.chordBand) :
    q.chordLength y = 1 / Real.cos q.signedAngle := by
  have he : q.chordSection y = q.chordStrip y := by
    apply Subset.antisymm (q.chordSection_subset_strip y)
    intro x hx
    have hu := (q.mem_chordStrip x y).mp hx
    have hb := (q.mem_band_iff y).mp hy
    have hv := q.height_eq (x, y)
    let u := (q.canonical.coord (x, y)).1
    let v := (q.canonical.coord (x, y)).2
    change y - q.center.2 = u * _ + v * _ at hv
    have he : v * Real.cos q.signedAngle = (y - q.center.2) - u * Real.sin q.signedAngle := by
      linarith
    have h : |v| * Real.cos q.signedAngle < 1 / 2 * Real.cos q.signedAngle := calc
      _ = |v * Real.cos q.signedAngle| := by rw [abs_mul, abs_of_pos q.cos_pos]
      _ ≤ |y - q.center.2| + |u| * |Real.sin q.signedAngle| := by
        rw [he, ← abs_mul]; exact abs_sub _ _
      _ < _ := by nlinarith [mul_le_mul_of_nonneg_right hu.le (abs_nonneg (Real.sin q.signedAngle))]
    change (x, y) ∈ q.openTile
    rw [← q.openTile_canonical]
    exact ⟨abs_lt.mp hu, abs_lt.mp ((mul_lt_mul_iff_left₀ q.cos_pos).mp h)⟩
  rw [chordLength, measureReal_def, he, q.volume_chordStrip, ENNReal.toReal_ofReal]
  positivity [q.cos_pos]

theorem one_le_chordLength_on_band (q : UnitSquare) {y : ℝ} (hy : y ∈ q.chordBand) :
    1 ≤ q.chordLength y := by
  rw [q.chordLength_on_band hy, le_div_iff₀ q.cos_pos, one_mul]
  exact Real.cos_le_one _

private theorem lintegral_chordSection (q : UnitSquare) :
    ∫⁻ y, volume (q.chordSection y) = 1 := by
  change (∫⁻ y, volume ((fun x => (x, y)) ⁻¹' q.openTile)) = 1
  rw [← Measure.prod_apply_symm q.isOpen_openTile.measurableSet, ← Measure.volume_eq_prod,
    volume_openTile]

theorem integrable_chordLength (q : UnitSquare) : Integrable q.chordLength :=
  integrable_toReal_of_lintegral_ne_top
    (measurable_measure_prodMk_right q.isOpen_openTile.measurableSet).aemeasurable
    (q.lintegral_chordSection ▸ ENNReal.one_ne_top)

theorem integral_chordLength (q : UnitSquare) : ∫ y, q.chordLength y = 1 := by
  rw [integral_eq_lintegral_of_nonneg_ae (ae_of_all _ q.chordLength_nonneg)
    q.measurable_chordLength.aestronglyMeasurable]
  simp only [chordLength, measureReal_def, ENNReal.ofReal_toReal (q.volume_chordSection_ne_top _),
    q.lintegral_chordSection, ENNReal.toReal_one]

private theorem one_sub_cos_le (q : UnitSquare) : 1 - Real.cos q.signedAngle ≤ q.inclination := by
  have h := Real.abs_cos_sub_cos_le 0 q.signedAngle
  rw [Real.cos_zero, zero_sub, abs_neg, q.abs_signedAngle] at h
  exact (le_abs_self _).trans h

theorem integral_chordLength_off_band (q : UnitSquare) :
    ∫ y in q.chordBandᶜ, q.chordLength y ≤ 2 * q.inclination := by
  have h : (∫ _ in q.chordBand, (1 : ℝ)) ≤ ∫ y in q.chordBand, q.chordLength y := by
    apply setIntegral_mono_on _ q.integrable_chordLength.integrableOn q.measurableSet_chordBand
    · exact fun y hy => q.one_le_chordLength_on_band hy
    · exact integrableOn_const (by simp [chordBand, Real.volume_Ioo])
  rw [setIntegral_const, smul_eq_mul, mul_one, measureReal_def, chordBand, Real.volume_Ioo] at h
  have hlo (z : ℝ) : z ≤ (ENNReal.ofReal z).toReal := by
    rcases le_total 0 z with hz | hz
    · rw [ENNReal.toReal_ofReal hz]
    · simpa [ENNReal.ofReal_of_nonpos hz] using hz
  have hband := (hlo _).trans h
  change _ ≤ ∫ y in q.chordBand, q.chordLength y at hband
  have ht := integral_add_compl q.measurableSet_chordBand q.integrable_chordLength
  rw [q.integral_chordLength] at ht
  have hs : |Real.sin q.signedAngle| ≤ q.inclination :=
    Real.abs_sin_le_abs.trans_eq q.abs_signedAngle
  linarith [q.one_sub_cos_le]

/-- A tile meeting a noncentral section has its bottom phase reference within
one inclination of that height modulo an integer. -/
theorem exists_near_height_of_chord_off_band (q : UnitSquare) {y : ℝ}
    (hy : y ∉ q.chordBand) (hl : 0 < q.chordLength y) :
    ∃ n : ℤ, |(q.center.2 - 1 / 2) - (y - n)| ≤ q.inclination := by
  have hne : (q.chordSection y).Nonempty := by
    by_contra! h
    simp [chordLength, h] at hl
  obtain ⟨x, hx⟩ := hne
  have hp : (x, y) ∈ q.canonical.openTile := q.openTile_canonical.symm ▸ hx
  have hh : |y - q.center.2| ≤ (|Real.sin q.signedAngle| + Real.cos q.signedAngle) / 2 := calc
    _ = |_ + _| := congrArg abs (q.height_eq (x, y))
    _ ≤ _ := by
      apply (abs_add_le _ _).trans
      rw [abs_mul, abs_mul, abs_of_pos q.cos_pos]
      linarith [mul_le_mul_of_nonneg_right (abs_lt.mpr hp.1).le
        (abs_nonneg (Real.sin q.signedAngle)),
        mul_le_mul_of_nonneg_right (abs_lt.mpr hp.2).le q.cos_pos.le]
  have hb := le_of_not_gt (fun h => hy ((q.mem_band_iff y).mpr h))
  have hs : |Real.sin q.signedAngle| ≤ q.inclination :=
    Real.abs_sin_le_abs.trans_eq q.abs_signedAngle
  have hc := q.one_sub_cos_le
  have hc' := Real.cos_le_one q.signedAngle
  by_cases ha : 0 ≤ y - q.center.2
  · rw [abs_of_nonneg ha] at hb hh
    refine ⟨1, abs_le.mpr ?_⟩
    push_cast
    constructor <;> linarith [q.inclination_nonneg]
  · rw [abs_of_neg (lt_of_not_ge ha)] at hb hh
    refine ⟨0, abs_le.mpr ?_⟩
    push_cast
    constructor <;> linarith [q.inclination_nonneg]

theorem abs_verticalLift_sub_center (q : UnitSquare) {p : Point} (hp : p ∈ q.closedTile) :
    |q.canonical.verticalLift p - (q.center.2 - 1 / 2)| ≤ q.inclination := by
  rw [← q.closedTile_canonical] at hp
  simpa only [canonical, q.abs_signedAngle] using
    q.canonical.abs_verticalLift_sub_center_le_angle hp

end SquarePacking.UnitSquare
