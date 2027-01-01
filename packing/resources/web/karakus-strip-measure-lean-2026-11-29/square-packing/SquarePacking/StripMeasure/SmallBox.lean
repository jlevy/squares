module

public import SquarePacking.Deficiency.Basic

/-! # The small box at the endpoint k = 2

In a box of side less than two, the box center lies in the interior of every
contained unit square. This supplies the case below the strip theorem's height range.
-/

@[expose] public section
noncomputable section

open Set

namespace SquarePacking.StripMeasure

private def extremum (v : ℝ) : ℝ := if 0 ≤ v then 1 / 2 else -1 / 2

private theorem extremum_bounds (v : ℝ) : |extremum v| ≤ 1 / 2 := by
  unfold extremum
  split <;> norm_num

private theorem extremum_mul (v : ℝ) : extremum v * v = |v| / 2 := by
  unfold extremum
  split <;> rename_i h
  · rw [abs_of_nonneg h]; ring
  · rw [abs_of_neg (lt_of_not_ge h)]; ring

private theorem box_center_mem {q : UnitSquare} {x : ℝ} (hx : x < 2)
    (hc : q.closedTile ⊆ rect x x) : (x / 2, x / 2) ∈ q.openTile := by
  let c := Real.cos q.angle
  let s := Real.sin q.angle
  let h := |c| + |s|
  have point (u v : ℝ) (hu : |u| ≤ 1 / 2) (hv : |v| ≤ 1 / 2) :
      q.verticalLine u v ∈ rect x x := by
    apply hc
    change q.coord (q.verticalLine u v) ∈ Icc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Icc (-(1 / 2 : ℝ)) (1 / 2)
    rw [q.coord_verticalLine]
    exact ⟨abs_le.mp hu, abs_le.mp hv⟩
  have bounds (a : ℝ) (hu : a + h / 2 ≤ x) (hl : 0 ≤ a - h / 2) :
      |x / 2 - a| ≤ (x - h) / 2 := abs_le.mpr ⟨by linarith, by linarith⟩
  have ex := extremum_bounds c
  have ey := extremum_bounds s
  have enx : |(-extremum c)| ≤ 1 / 2 := by simpa using ex
  have eny : |(-extremum s)| ≤ 1 / 2 := by simpa using ey
  have bx : |x / 2 - q.center.1| ≤ (x - h) / 2 := by
    apply bounds
    · have t := (point _ _ ex eny).1.2
      change q.center.1 + extremum c * c - (-extremum s) * s ≤ x at t
      dsimp [h]; linarith [extremum_mul c, extremum_mul s]
    · have t := (point _ _ enx ey).1.1
      change 0 ≤ q.center.1 + (-extremum c) * c - extremum s * s at t
      dsimp [h]; linarith [extremum_mul c, extremum_mul s]
  have by' : |x / 2 - q.center.2| ≤ (x - h) / 2 := by
    apply bounds
    · have t := (point _ _ ey ex).2.2
      change q.center.2 + extremum s * s + extremum c * c ≤ x at t
      dsimp [h]; linarith [extremum_mul c, extremum_mul s]
    · have t := (point _ _ eny enx).2.1
      change 0 ≤ q.center.2 + (-extremum s) * s + (-extremum c) * c at t
      dsimp [h]; linarith [extremum_mul c, extremum_mul s]
  have hh : 0 < h := by
    by_contra! he
    have h0 : |c| = 0 := by dsimp [h] at he; linarith [abs_nonneg c, abs_nonneg s]
    have h1 : |s| = 0 := by dsimp [h] at he; linarith [abs_nonneg s, abs_nonneg c]
    have hunit : s ^ 2 + c ^ 2 = 1 := Real.sin_sq_add_cos_sq _
    rw [abs_eq_zero.mp h0, abs_eq_zero.mp h1] at hunit
    norm_num at hunit
  have hsmall : (x - h) / 2 * h < 1 / 2 := by
    nlinarith [mul_pos (sub_pos.mpr hx) hh, sq_nonneg (h - 1)]
  have h₁ := mul_le_mul_of_nonneg_right bx (abs_nonneg c)
  have h₂ := mul_le_mul_of_nonneg_right by' (abs_nonneg s)
  have h₃ := mul_le_mul_of_nonneg_right bx (abs_nonneg s)
  have h₄ := mul_le_mul_of_nonneg_right by' (abs_nonneg c)
  change (x / 2, x / 2) ∈ q.openTile
  constructor <;> apply abs_lt.mp
  · change |(x / 2 - q.center.1) * c + (x / 2 - q.center.2) * s| < 1 / 2
    apply (abs_add_le ..).trans_lt
    rw [abs_mul, abs_mul]
    dsimp only [h] at *
    nlinarith
  · change |-(x / 2 - q.center.1) * s + (x / 2 - q.center.2) * c| < 1 / 2
    apply (abs_add_le ..).trans_lt
    rw [abs_mul, abs_mul, abs_neg]
    dsimp only [h] at *
    nlinarith

theorem minimumSide_three : minimumSide 3 = 2 := by
  apply le_antisymm
  · simpa using (minimumSide_mono (show 3 ≤ 2 ^ 2 by decide)).trans_eq (minimumSide_sq 2)
  · by_contra! h
    obtain ⟨_, ⟨P⟩⟩ := minimumSide_attained 3
    exact Set.disjoint_left.mp (P.disjoint (show (0 : Fin 3) ≠ 1 by decide))
      (box_center_mem h (P.contained 0)) (box_center_mem h (P.contained 1))

end SquarePacking.StripMeasure
