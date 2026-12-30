module

public import SquarePacking.StripMeasure.Profile
public import SquarePacking.Transport.SectionGeometry

/-! # Open chords in the packing model

After a uniform dilation the two upward edge directions are `(e*c,s)` and
`(-e*s,c)`, where `e = ±1`. The row certificate gives an open interval of
the prescribed profile length inside the original tile in rescaled coordinates.
-/

@[expose] public section
noncomputable section

open Set

namespace SquarePacking.StripMeasure

structure Tile where
  square : UnitSquare
  profile : Profile
  sign : ℝ
  sign_cases : sign = 1 ∨ sign = -1
  cos_eq : Real.cos square.signedAngle = profile.c
  sin_eq : Real.sin square.signedAngle = sign * profile.s

namespace Tile

def ofSquare (q : UnitSquare) (L : ℝ) (hL : 1 < L) (hsmall : L ≤ 101 / 100) : Tile where
  square := q
  profile := {
    side := L, s := |Real.sin q.signedAngle|, c := Real.cos q.signedAngle,
    enlarged := hL, small := hsmall, s_nonneg := abs_nonneg _,
    ordered := by
      have h : |q.signedAngle| ≤ Real.pi / 4 := q.abs_signedAngle ▸ q.inclination_le
      have hp := Real.pi_pos
      rw [Real.abs_sin_eq_sin_abs_of_abs_le_pi (by linarith)]
      calc
        _ ≤ Real.sin (Real.pi / 4) := Real.sin_le_sin_of_le_of_le_pi_div_two
          (by linarith [abs_nonneg q.signedAngle]) (by linarith) h
        _ = Real.cos (Real.pi / 4) := by rw [Real.sin_pi_div_four, Real.cos_pi_div_four]
        _ ≤ Real.cos q.signedAngle := by
          rw [← Real.cos_abs q.signedAngle]
          exact Real.cos_le_cos_of_nonneg_of_le_pi (abs_nonneg _) (by linarith) h
    unit := by rw [sq_abs]; exact Real.sin_sq_add_cos_sq _ }
  sign := if 0 ≤ Real.sin q.signedAngle then 1 else -1
  sign_cases := by split <;> simp
  cos_eq := rfl
  sin_eq := by split <;> rename_i h <;> simp [abs_of_nonneg, abs_of_neg, h, lt_of_not_ge]

variable (T : Tile)

/-- Height of the lowest vertex in the enlarged rectangle. -/
def bottom := T.profile.side * T.square.center.2 - T.profile.height / 2

private def xOrigin := T.profile.side * T.square.center.1 -
  T.sign * T.profile.side * (T.profile.c - T.profile.s) / 2

/-- Test a scaled physical point against the original open tile. -/
def inside (x y : ℝ) : Prop :=
  (x / T.profile.side, y / T.profile.side) ∈ T.square.openTile

private def vertexMap (u v : ℝ) :=
  T.square.canonical.verticalLine (T.sign * (u / T.profile.side - 1 / 2))
    (v / T.profile.side - 1 / 2)

private theorem vertexMap_eq (u v : ℝ) : T.vertexMap u v =
    ((T.xOrigin + T.sign * (T.profile.c * u - T.profile.s * v)) / T.profile.side,
     (T.bottom + T.profile.s * u + T.profile.c * v) / T.profile.side) := by
  ext <;> simp only [vertexMap, UnitSquare.verticalLine, UnitSquare.canonical,
    xOrigin, bottom, Profile.height, T.cos_eq, T.sin_eq]
  all_goals
    rcases T.sign_cases with h | h <;> rw [h] <;> field_simp [T.profile.side_pos.ne'] <;> ring

private theorem vertexMap_closed {u v : ℝ}
    (hu : u ∈ Icc 0 T.profile.side) (hv : v ∈ Icc 0 T.profile.side) :
    T.vertexMap u v ∈ T.square.closedTile := by
  rw [← T.square.closedTile_canonical]
  change T.square.canonical.coord (T.square.canonical.verticalLine _ _) ∈
    Icc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Icc (-(1 / 2 : ℝ)) (1 / 2)
  rw [UnitSquare.coord_verticalLine]
  have h (t : ℝ) (ht : t ∈ Icc 0 T.profile.side) :
      t / T.profile.side - 1 / 2 ∈ Icc (-(1 / 2 : ℝ)) (1 / 2) := by
    constructor <;> linarith [div_nonneg ht.1 T.profile.side_pos.le,
      (div_le_one T.profile.side_pos).mpr ht.2]
  refine ⟨?_, h _ hv⟩
  rcases T.sign_cases with he | he <;> rw [he] <;>
    constructor <;> linarith [(h _ hu).1, (h _ hu).2]

private theorem vertexMap_open {u v : ℝ}
    (hu : u ∈ Ioo 0 T.profile.side) (hv : v ∈ Ioo 0 T.profile.side) :
    T.vertexMap u v ∈ T.square.openTile := by
  rw [← T.square.openTile_canonical]
  change T.square.canonical.coord (T.square.canonical.verticalLine _ _) ∈
    Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Ioo (-(1 / 2 : ℝ)) (1 / 2)
  rw [UnitSquare.coord_verticalLine]
  have h (t : ℝ) (ht : t ∈ Ioo 0 T.profile.side) :
      t / T.profile.side - 1 / 2 ∈ Ioo (-(1 / 2 : ℝ)) (1 / 2) := by
    constructor <;> linarith [div_pos ht.1 T.profile.side_pos,
      (div_lt_one T.profile.side_pos).mpr ht.2]
  refine ⟨?_, h _ hv⟩
  rcases T.sign_cases with he | he <;> rw [he] <;>
    constructor <;> linarith [(h _ hu).1, (h _ hu).2]

theorem vertical_extent {a b : ℝ} (hc : T.square.closedTile ⊆ rect a b) :
    0 ≤ T.bottom ∧ T.bottom + T.profile.height ≤ T.profile.side * b := by
  have h0 := (hc (T.vertexMap_closed (u := 0) (v := 0)
    ⟨le_rfl, T.profile.side_pos.le⟩ ⟨le_rfl, T.profile.side_pos.le⟩)).2.1
  have h1 := (hc (T.vertexMap_closed (u := T.profile.side) (v := T.profile.side)
    ⟨T.profile.side_pos.le, le_rfl⟩ ⟨T.profile.side_pos.le, le_rfl⟩)).2.2
  rw [T.vertexMap_eq] at h0 h1
  simp only [mul_zero, add_zero] at h0
  refine ⟨by simpa using (le_div_iff₀ T.profile.side_pos).mp h0, ?_⟩
  have hh := (div_le_iff₀ T.profile.side_pos).mp h1
  dsimp [Profile.height]
  linarith

theorem inside_reflect {x y : ℝ} (h : T.inside x y) :
    T.inside (2 * T.profile.side * T.square.center.1 - x)
      (2 * T.profile.side * T.square.center.2 - y) := by
  let q := T.square
  have he : q.coord ((2 * T.profile.side * q.center.1 - x) / T.profile.side,
      (2 * T.profile.side * q.center.2 - y) / T.profile.side) =
      -(q.coord (x / T.profile.side, y / T.profile.side)) := by
    ext <;> dsimp [UnitSquare.coord] <;> field_simp [T.profile.side_pos.ne'] <;> ring
  change q.coord _ ∈ Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Ioo (-(1 / 2 : ℝ)) (1 / 2)
  rw [he]
  exact ⟨⟨by dsimp; linarith [h.1.2], by dsimp; linarith [h.1.1]⟩,
    ⟨by dsimp; linarith [h.2.2], by dsimp; linarith [h.2.1]⟩⟩

private theorem chord_parameter {t : ℝ} (ht : 0 < t) (hm : t ≤ T.profile.height / 2) :
    T.profile.s * (T.profile.c * T.profile.width t) ≤ t := by
  simp only [Profile.width, T.profile.depth_lower hm, ite_eq_right (not_le.mpr ht)]
  split_ifs with h
  · have hp := T.profile.product_pos ht h.le
    rw [← mul_assoc]
    change T.profile.slopeProduct * (t / T.profile.slopeProduct) ≤ t
    exact le_of_eq (by field_simp [hp.ne'])
  · rw [← mul_assoc]
    change T.profile.slopeProduct * T.profile.plateau ≤ t
    rw [mul_comm, T.profile.plateau_mul_product]
    exact le_of_not_gt h

private theorem lower_interval {t : ℝ} (hm : t ≤ T.profile.height / 2) :
    ∃ left : ℝ, ∀ x ∈ Ioo left (left + T.profile.width t), T.inside x (T.bottom + t) := by
  by_cases ht : 0 < t
  swap
  · exact ⟨0, by simp [Profile.width, T.profile.depth_lower hm, le_of_not_gt ht]⟩
  let base := T.xOrigin - T.sign * T.profile.s * t / T.profile.c
  have core (u : ℝ) (hu : 0 < u) (hu' : u < T.profile.c * T.profile.width t) :
      T.inside (base + T.sign * u / T.profile.c) (T.bottom + t) := by
    let Q := T.profile
    have hc : 0 < Q.c := Q.c_pos
    have hU : Q.c * Q.width t ≤ Q.side := by
      calc
        _ ≤ Q.c * Q.plateau := mul_le_mul_of_nonneg_left (Q.width_le t) hc.le
        _ = Q.side := by dsimp [Profile.plateau]; field_simp
    have hst : Q.s * u < t := by
      rcases Q.s_nonneg.eq_or_lt with hs | hs
      · simpa [← hs] using ht
      · exact (mul_lt_mul_of_pos_left hu' hs).trans_le (T.chord_parameter ht hm)
    have htm : t ≤ Q.c * Q.side := by
      change t ≤ Q.height / 2 at hm
      dsimp [Profile.height] at hm
      nlinarith [mul_le_mul_of_nonneg_left Q.ordered Q.side_pos.le]
    have hvt : (t - Q.s * u) / Q.c < Q.side := by
      rw [div_lt_iff₀ hc]
      rcases Q.s_nonneg.eq_or_lt with hs | hs
      · dsimp [Profile.height] at hm
        change t ≤ Q.side * (Q.c + Q.s) / 2 at hm
        rw [← hs, add_zero] at hm
        nlinarith [mul_pos hc Q.side_pos]
      · nlinarith [mul_pos hs hu]
    have hv := T.vertexMap_open (u := u) (v := (t - Q.s * u) / Q.c)
      ⟨hu, hu'.trans_le hU⟩ ⟨div_pos (sub_pos.mpr hst) hc, hvt⟩
    rw [T.vertexMap_eq] at hv
    have hx : T.xOrigin + T.sign * (Q.c * u - Q.s * ((t - Q.s * u) / Q.c)) =
        base + T.sign * u / Q.c := by
      dsimp [base]
      change T.xOrigin + T.sign * (Q.c * u - Q.s * ((t - Q.s * u) / Q.c)) =
        T.xOrigin - T.sign * Q.s * t / Q.c + T.sign * u / Q.c
      field_simp [hc.ne']
      linear_combination T.sign * u * Q.unit
    have hy : T.bottom + Q.s * u + Q.c * ((t - Q.s * u) / Q.c) = T.bottom + t := by
      field_simp [hc.ne']; ring
    rw [hx, hy] at hv
    exact hv
  rcases T.sign_cases with he | he
  · refine ⟨base, fun x hx => ?_⟩
    have h := core ((x - base) * T.profile.c)
      (mul_pos (sub_pos.mpr hx.1) T.profile.c_pos)
      (by nlinarith [mul_lt_mul_of_pos_right hx.2 T.profile.c_pos])
    simpa [he, T.profile.c_pos.ne'] using h
  · refine ⟨base - T.profile.width t, fun x hx => ?_⟩
    have hb : x < base := by linarith [hx.2]
    have h := core ((base - x) * T.profile.c)
      (mul_pos (sub_pos.mpr hb) T.profile.c_pos)
      (by nlinarith [mul_lt_mul_of_pos_right hx.1 T.profile.c_pos])
    rw [he, show base + -1 * ((base - x) * T.profile.c) / T.profile.c = x by
      field_simp [T.profile.c_pos.ne']; ring] at h
    exact h

theorem row_interval (y : ℝ) : ∃ left : ℝ, ∀ x ∈ Ioo left (left + T.profile.width (y - T.bottom)),
    T.inside x y := by
  let t := y - T.bottom
  by_cases h : t ≤ T.profile.height / 2
  · simpa only [show T.bottom + t = y by dsimp [t]; ring] using T.lower_interval h
  obtain ⟨l, hl⟩ := T.lower_interval (t := T.profile.height - t) (by linarith)
  rw [T.profile.width_reflect] at hl
  let X := 2 * T.profile.side * T.square.center.1
  refine ⟨X - (l + T.profile.width t), fun x hx => ?_⟩
  have hh := hx.2
  change x < X - (l + T.profile.width t) + T.profile.width t at hh
  have hp := T.inside_reflect (hl (X - x) ⟨by linarith, by linarith [hx.1]⟩)
  convert hp using 1
  · dsimp [X]; ring
  · dsimp [t, bottom]; ring

end Tile
end SquarePacking.StripMeasure
