import SqPack.Basic

namespace SqPack.Chord49

def mix {count : ℕ} (weights values : Fin count → ℝ) : ℝ :=
  ∑ site, weights site * values site

def least (values : Fin 3 → ℝ) : ℝ := min (values 0) (min (values 1) (values 2))
def greatest (values : Fin 3 → ℝ) : ℝ := max (values 0) (max (values 1) (values 2))

theorem least_attained (values : Fin 3 → ℝ) : ∃ face, least values = values face := by
  by_cases first : values 0 ≤ min (values 1) (values 2)
  · exact ⟨0, min_eq_left first⟩
  · rw [least, min_eq_right (le_of_not_ge first)]
    rcases le_total (values 1) (values 2) with second | third
    · exact ⟨1, min_eq_left second⟩
    · exact ⟨2, min_eq_right third⟩

theorem greatest_attained (values : Fin 3 → ℝ) : ∃ face, greatest values = values face := by
  by_cases first : max (values 1) (values 2) ≤ values 0
  · exact ⟨0, max_eq_left first⟩
  · rw [greatest, max_eq_right (le_of_not_ge first)]
    rcases le_total (values 2) (values 1) with second | third
    · exact ⟨1, max_eq_left second⟩
    · exact ⟨2, max_eq_right third⟩

theorem signed_chord {count : ℕ} (weights floor : Fin count → ℝ)
    (high low : Fin 3 → Fin count → ℝ) (actualHigh actualLow : Fin 3 → ℝ)
    (positive : ∀ site, 0 ≤ weights site)
    (vertex : ∀ upper lower site, floor site ≤ high upper site - low lower site)
    (upper : ∀ face, mix weights (high face) ≤ actualHigh face)
    (lower : ∀ face, actualLow face ≤ mix weights (low face))
    {multiplier : ℝ} (zero : 0 ≤ multiplier) (one : multiplier ≤ 1) :
    multiplier * mix weights floor ≤ max 0 (least actualHigh - greatest actualLow) := by
  obtain ⟨top, ht⟩ := least_attained actualHigh
  obtain ⟨bottom, hb⟩ := greatest_attained actualLow
  rw [ht, hb]
  have signed : mix weights floor ≤ actualHigh top - actualLow bottom := by
    calc
      _ ≤ ∑ site, weights site * (high top site - low bottom site) :=
        Finset.sum_le_sum fun site _ => mul_le_mul_of_nonneg_left (vertex top bottom site) (positive site)
      _ = mix weights (high top) - mix weights (low bottom) := by simp [mix, mul_sub, Finset.sum_sub_distrib]
      _ ≤ _ := sub_le_sub (upper top) (lower bottom)
  calc
    _ ≤ multiplier * max 0 (actualHigh top - actualLow bottom) :=
      mul_le_mul_of_nonneg_left (signed.trans (le_max_right ..)) zero
    _ ≤ 1 * max 0 (actualHigh top - actualLow bottom) :=
      mul_le_mul_of_nonneg_right one (le_max_left ..)
    _ = _ := one_mul _

theorem vertex_floor {count : ℕ} (weights values : Fin count → ℝ) (target : ℝ)
    (positive : ∀ site, 0 ≤ weights site) (normalized : ∑ site, weights site = 1)
    (funded : ∀ site, target ≤ values site) : target ≤ mix weights values := by
  calc
    target = (∑ site, weights site) * target := by rw [normalized, one_mul]
    _ = ∑ site, weights site * target := Finset.sum_mul ..
    _ ≤ _ := Finset.sum_le_sum fun site _ => mul_le_mul_of_nonneg_left (funded site) (positive site)

theorem eroded_pixel {point motion low high width : Fin 2 → ℝ}
    (inside : ∀ axis, low axis ≤ point axis ∧ point axis ≤ high axis - width axis)
    (shift : ∀ axis, 0 ≤ motion axis ∧ motion axis ≤ width axis) :
    ∀ axis, low axis ≤ point axis + motion axis ∧ point axis + motion axis ≤ high axis := by
  intro axis
  obtain ⟨left, right⟩ := inside axis
  obtain ⟨start, stop⟩ := shift axis
  constructor <;> linarith

theorem rotated_support (along across cosine sine : ℝ) :
    |along * cosine + across * sine| + |across * cosine - along * sine| ≤
      (|along| + |across|) * (|cosine| + |sine|) := by
  calc
    _ ≤ (|along * cosine| + |across * sine|) + (|across * cosine| + |along * sine|) :=
      add_le_add (abs_add_le ..) (by simpa only [sub_eq_add_neg, abs_neg] using
        (abs_add_le (across * cosine) (-(along * sine))))
    _ = _ := by simp only [abs_mul]; ring

def innerSquare (tile : USq) (east north : ℝ) : Set Plane := {point |
  ∃ first second : ℝ, |first| ≤ 1 ∧ |second| ≤ 1 ∧
    point 0 = tile.x + first * east - second * north ∧
    point 1 = tile.y + first * north + second * east}

theorem inner_subset (tile : USq) (east north : ℝ)
    (support : |east * Real.cos tile.angle + north * Real.sin tile.angle| +
      |north * Real.cos tile.angle - east * Real.sin tile.angle| ≤ 1 / 2) :
    innerSquare tile east north ⊆ tile.closedSet := by
  rintro point ⟨first, second, hf, hs, hx, hy⟩
  let along := east * Real.cos tile.angle + north * Real.sin tile.angle
  let across := north * Real.cos tile.angle - east * Real.sin tile.angle
  have limit : |along| + |across| ≤ 1 / 2 := support
  have horizontal : tile.u point = first * along + (-second) * across := by
    simp only [USq.u, hx, hy, along, across]; ring
  have vertical : tile.v point = first * across + second * along := by
    simp only [USq.v, hx, hy, along, across]; ring
  have bound (left right coeff other : ℝ) (one : |left| ≤ 1) (two : |right| ≤ 1) :
      |left * coeff + right * other| ≤ |coeff| + |other| := by
    calc
      _ ≤ |left * coeff| + |right * other| := abs_add_le ..
      _ ≤ 1 * |coeff| + 1 * |other| := by
        simp only [abs_mul]
        exact add_le_add (mul_le_mul_of_nonneg_right one (abs_nonneg _)) (mul_le_mul_of_nonneg_right two (abs_nonneg _))
      _ = _ := by rw [one_mul, one_mul]
  apply USq.mem_closedSet.mpr
  rw [horizontal, vertical]
  exact ⟨(bound first (-second) along across hf (by simpa using hs)).trans limit,
    (bound first second across along hf hs).trans (by simpa [add_comm] using limit)⟩

#print axioms signed_chord
#print axioms vertex_floor
#print axioms eroded_pixel
#print axioms inner_subset

end SqPack.Chord49
