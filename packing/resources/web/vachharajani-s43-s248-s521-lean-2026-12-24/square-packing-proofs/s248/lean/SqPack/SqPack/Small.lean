import SqPack.Interior

set_option linter.style.longLine false

/-!
# `s(2) = s(3) = 2`

A unit square inside `[0, L]²` with `L < 2` has the centre `(L/2, L/2)` of the container in its interior
(`USq.center_mem_openSet`). Hence two unit squares need `L ≥ 2`, and the `2 × 2` grid packs two or three.
-/

noncomputable section

namespace SqPack

/-- The key inequality. `(p, q)` is a unit vector, `W = (|p| + |q|) / 2` is half the width of a unit square
with a side along `(p, q)`, and the centre `(x, y)` of such a square inside `[0, L]²` satisfies
`W ≤ x ≤ L - W`, `W ≤ y ≤ L - W`. If `L < 2` then the centre of the container is less than `1/2` away from
the centre of the square in the direction `(p, q)`. -/
theorem key_ineq {x y L p q W : ℝ} (hpq : p ^ 2 + q ^ 2 = 1) (hL : L < 2)
    (hW : W = (|p| + |q|) / 2)
    (hx0 : W ≤ x) (hx1 : x ≤ L - W) (hy0 : W ≤ y) (hy1 : y ≤ L - W) :
    (x - L / 2) * p + (y - L / 2) * q < 1 / 2 := by
  have hA0 : 0 ≤ |p| := abs_nonneg p
  have hB0 : 0 ≤ |q| := abs_nonneg q
  have hAB : |p| ^ 2 + |q| ^ 2 = 1 := by
    rw [sq_abs, sq_abs]
    exact hpq
  have hw : 0 < |p| + |q| := by
    by_contra hcon
    have hcon' : |p| + |q| ≤ 0 := not_lt.mp hcon
    have hA : |p| = 0 := by linarith
    have hB : |q| = 0 := by linarith
    rw [hA, hB] at hAB
    norm_num at hAB
  have hX : |x - L / 2| ≤ L / 2 - W := by
    rw [abs_le]
    constructor <;> linarith
  have hY : |y - L / 2| ≤ L / 2 - W := by
    rw [abs_le]
    constructor <;> linarith
  have h1 : (x - L / 2) * p ≤ |x - L / 2| * |p| := by
    rw [← abs_mul]
    exact le_abs_self _
  have h2 : (y - L / 2) * q ≤ |y - L / 2| * |q| := by
    rw [← abs_mul]
    exact le_abs_self _
  have h3 : |x - L / 2| * |p| ≤ (L / 2 - W) * |p| := mul_le_mul_of_nonneg_right hX hA0
  have h4 : |y - L / 2| * |q| ≤ (L / 2 - W) * |q| := mul_le_mul_of_nonneg_right hY hB0
  have h5 : (L / 2 - W) * (|p| + |q|) < (1 - W) * (|p| + |q|) :=
    mul_lt_mul_of_pos_right (by linarith) hw
  have h6 : (1 - W) * (|p| + |q|) ≤ 1 / 2 := by
    rw [hW]
    nlinarith [sq_nonneg (|p| + |q| - 1)]
  nlinarith [h1, h2, h3, h4, h5, h6]

namespace USq

/-- A point of the closed square, in the corner parametrisation, lies in the container. -/
theorem corner_mem_box {s : USq} {L : ℝ} (h : s.closedSet ⊆ box L) {a b : ℝ}
    (ha : |a| ≤ 1 / 2) (hb : |b| ≤ 1 / 2) :
    (0 ≤ s.x + a * Real.cos s.angle - b * Real.sin s.angle ∧
      s.x + a * Real.cos s.angle - b * Real.sin s.angle ≤ L) ∧
    (0 ≤ s.y + a * Real.sin s.angle + b * Real.cos s.angle ∧
      s.y + a * Real.sin s.angle + b * Real.cos s.angle ≤ L) := by
  have hP : (![s.x + a * Real.cos s.angle - b * Real.sin s.angle,
      s.y + a * Real.sin s.angle + b * Real.cos s.angle] : Plane) ∈ s.closedSet :=
    (s.mem_closedSet_iff_exists _).mpr ⟨a, b, ha, hb, rfl, rfl⟩
  have hbox := mem_box.mp (h hP)
  exact ⟨hbox 0, hbox 1⟩

/-- The centre of a unit square inside `[0, L]²` keeps the distance `(|cos| + |sin|) / 2` from the walls. -/
theorem center_bounds {s : USq} {L : ℝ} (h : s.closedSet ⊆ box L) :
    (|Real.cos s.angle| + |Real.sin s.angle|) / 2 ≤ s.x ∧
    s.x ≤ L - (|Real.cos s.angle| + |Real.sin s.angle|) / 2 ∧
    (|Real.cos s.angle| + |Real.sin s.angle|) / 2 ≤ s.y ∧
    s.y ≤ L - (|Real.cos s.angle| + |Real.sin s.angle|) / 2 := by
  have h2 : |(1 / 2 : ℝ)| ≤ 1 / 2 := by
    rw [abs_le]
    constructor <;> norm_num
  have h2' : |(-(1 / 2) : ℝ)| ≤ 1 / 2 := by
    rw [abs_le]
    constructor <;> norm_num
  obtain ⟨⟨a1, a2⟩, ⟨a3, a4⟩⟩ := corner_mem_box h h2 h2
  obtain ⟨⟨b1, b2⟩, ⟨b3, b4⟩⟩ := corner_mem_box h h2 h2'
  obtain ⟨⟨c1, c2⟩, ⟨c3, c4⟩⟩ := corner_mem_box h h2' h2
  obtain ⟨⟨d1, d2⟩, ⟨d3, d4⟩⟩ := corner_mem_box h h2' h2'
  rcases le_total 0 (Real.cos s.angle) with hC | hC <;>
    rcases le_total 0 (Real.sin s.angle) with hS | hS
  · rw [abs_of_nonneg hC, abs_of_nonneg hS]
    refine ⟨?_, ?_, ?_, ?_⟩ <;> linarith
  · rw [abs_of_nonneg hC, abs_of_nonpos hS]
    refine ⟨?_, ?_, ?_, ?_⟩ <;> linarith
  · rw [abs_of_nonpos hC, abs_of_nonneg hS]
    refine ⟨?_, ?_, ?_, ?_⟩ <;> linarith
  · rw [abs_of_nonpos hC, abs_of_nonpos hS]
    refine ⟨?_, ?_, ?_, ?_⟩ <;> linarith

/-- **Every unit square inside a square of side under 2 holds the centre in its interior.** -/
theorem center_mem_openSet {s : USq} {L : ℝ} (hL : L < 2) (h : s.closedSet ⊆ box L) :
    (![L / 2, L / 2] : Plane) ∈ s.openSet := by
  obtain ⟨hx0, hx1, hy0, hy1⟩ := center_bounds h
  have k1 := key_ineq (p := Real.cos s.angle) (q := Real.sin s.angle)
    (Real.cos_sq_add_sin_sq s.angle) hL rfl hx0 hx1 hy0 hy1
  have k2 := key_ineq (p := -Real.cos s.angle) (q := -Real.sin s.angle)
    (by rw [neg_sq, neg_sq]; exact Real.cos_sq_add_sin_sq s.angle) hL
    (by rw [abs_neg, abs_neg]) hx0 hx1 hy0 hy1
  have k3 := key_ineq (p := -Real.sin s.angle) (q := Real.cos s.angle)
    (by rw [neg_sq]; exact Real.sin_sq_add_cos_sq s.angle) hL
    (by rw [abs_neg, add_comm]) hx0 hx1 hy0 hy1
  have k4 := key_ineq (p := Real.sin s.angle) (q := -Real.cos s.angle)
    (by rw [neg_sq]; exact Real.sin_sq_add_cos_sq s.angle) hL
    (by rw [abs_neg, add_comm]) hx0 hx1 hy0 hy1
  change |(L / 2 - s.x) * Real.cos s.angle + (L / 2 - s.y) * Real.sin s.angle| < 1 / 2 ∧
    |-(L / 2 - s.x) * Real.sin s.angle + (L / 2 - s.y) * Real.cos s.angle| < 1 / 2
  rw [abs_lt, abs_lt]
  refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩⟩ <;> linarith

end USq

/-- Fewer squares fit as well. -/
theorem Packable.of_le {n m : ℕ} {L : ℝ} (h : Packable n L) (hm : m ≤ n) : Packable m L := by
  obtain ⟨s, hin, hdis⟩ := h
  refine ⟨fun i => s (Fin.castLE hm i), fun i => hin _, fun i j hij => hdis _ _ ?_⟩
  intro h'
  exact hij (Fin.castLE_injective hm h')

/-- Two unit squares do not fit in a square of side under 2. -/
theorem two_le_of_packable_two {L : ℝ} (h : Packable 2 L) : 2 ≤ L := by
  by_contra hlt
  have hL : L < 2 := not_le.mp hlt
  obtain ⟨s, hin, hdis⟩ := h
  have h0 := USq.center_mem_openSet hL (hin 0)
  have h1 := USq.center_mem_openSet hL (hin 1)
  exact Set.disjoint_left.mp (hdis 0 1 (by decide)) h0 h1

/-- `s(2) = 2`. -/
theorem isOptimal_two : IsOptimal 2 2 := by
  refine ⟨?_, fun L' h => two_le_of_packable_two h⟩
  have h := packable_grid (n := 2) (k := 2) (by norm_num)
  exact_mod_cast h

/-- `s(3) = 2`. -/
theorem isOptimal_three : IsOptimal 3 2 := by
  refine ⟨?_, fun L' h => two_le_of_packable_two (h.of_le (by norm_num))⟩
  have h := packable_grid (n := 3) (k := 2) (by norm_num)
  exact_mod_cast h

end SqPack
