import SquarePacking.WastedSpace.TwoSided
import SquarePacking.Geometry.Sqpack

/-!
Issue 1543 at da42491: restatements and small instances of the two-sided rectangle waste
theorems, each of which must compile against the built library. Nothing here is part of the
source.

  lake env lean r1543_instances_1543.lean
-/

open SquarePacking SquarePacking.WastedSpace Filter

noncomputable section

-- R1. "Fits a strictly smaller rectangle", unfolded.
example (a b : ℝ) (n : ℕ) :
    FitsStrictRectangle a b n ↔
      ∃ x y : ℝ, 0 ≤ x ∧ x < a ∧ 0 ≤ y ∧ y < b ∧ Nonempty (Packing (Fin n) x y) := Iff.rfl

-- R2. nu(a, b) is the largest such count: n ≤ nu(a, b) exactly when n squares fit.
theorem r1543_le_nu_iff {a b : ℝ} (ha : 0 < a) (hb : 0 < b) (n : ℕ) :
    n ≤ strictRectPackingNumber a b ↔ FitsStrictRectangle a b n := by
  constructor
  · intro h
    obtain ⟨x, y, hx, hxa, hy, hyb, ⟨P⟩⟩ := strictRectPackingNumber_attained ha hb
    exact ⟨x, y, hx, hxa, hy, hyb, ⟨P.firstTiles h⟩⟩
  · rintro ⟨x, y, hx, hxa, hy, hyb, ⟨P⟩⟩
    have h := P.card_le_packingNumber hx hy
    rw [Fintype.card_fin] at h
    exact h.trans (packingNumber_le_strictRect hx hxa hy hyb)

-- R3. A packing in the source's model is one in Evan Daniel's vendored model, whose tile is
-- the rotated image of the closed unit square and whose disjointness is of interiors.
example (n : ℕ) (x y : ℝ) :
    UnitSquarePacking.Conjectures.PacksRect n x y ↔ Nonempty (Packing (Fin n) x y) :=
  packsRect_iff

-- R3b. A packing, unfolded to Mathlib alone: n centres and n angles; every point within
-- half a unit of a centre in both of the tile's own coordinates lies in [0,x] x [0,y]; and
-- no point is strictly within half a unit of two centres in both coordinates of each.
theorem r1543_packing_elementary (n : ℕ) (x y : ℝ) :
    Nonempty (Packing (Fin n) x y) ↔
      ∃ (c : Fin n → ℝ × ℝ) (θ : Fin n → ℝ),
        (∀ i, ∀ u v : ℝ,
          |(u - (c i).1) * Real.cos (θ i) + (v - (c i).2) * Real.sin (θ i)| ≤ 1 / 2 →
          |-(u - (c i).1) * Real.sin (θ i) + (v - (c i).2) * Real.cos (θ i)| ≤ 1 / 2 →
          0 ≤ u ∧ u ≤ x ∧ 0 ≤ v ∧ v ≤ y) ∧
        ∀ i j, i ≠ j → ∀ u v : ℝ,
          ¬ (|(u - (c i).1) * Real.cos (θ i) + (v - (c i).2) * Real.sin (θ i)| < 1 / 2 ∧
             |-(u - (c i).1) * Real.sin (θ i) + (v - (c i).2) * Real.cos (θ i)| < 1 / 2 ∧
             |(u - (c j).1) * Real.cos (θ j) + (v - (c j).2) * Real.sin (θ j)| < 1 / 2 ∧
             |-(u - (c j).1) * Real.sin (θ j) + (v - (c j).2) * Real.cos (θ j)| < 1 / 2) := by
  have hc (q : UnitSquare) (u v : ℝ) : (u, v) ∈ q.closedTile ↔
      |(u - q.center.1) * Real.cos q.angle + (v - q.center.2) * Real.sin q.angle| ≤ 1 / 2 ∧
      |-(u - q.center.1) * Real.sin q.angle + (v - q.center.2) * Real.cos q.angle| ≤ 1 / 2 := by
    simp only [UnitSquare.closedTile, UnitSquare.coord, Set.mem_preimage, Set.mem_prod,
      Set.mem_Icc, abs_le]
  have ho (q : UnitSquare) (u v : ℝ) : (u, v) ∈ q.openTile ↔
      |(u - q.center.1) * Real.cos q.angle + (v - q.center.2) * Real.sin q.angle| < 1 / 2 ∧
      |-(u - q.center.1) * Real.sin q.angle + (v - q.center.2) * Real.cos q.angle| < 1 / 2 := by
    simp only [UnitSquare.openTile, UnitSquare.coord, Set.mem_preimage, Set.mem_prod,
      Set.mem_Ioo, abs_lt]
  constructor
  · rintro ⟨P⟩
    refine ⟨fun i => (P.tile i).center, fun i => (P.tile i).angle, ?_, ?_⟩
    · intro i u v h1 h2
      have h := P.contained i ((hc (P.tile i) u v).mpr ⟨h1, h2⟩)
      exact ⟨h.1.1, h.1.2, h.2.1, h.2.2⟩
    · rintro i j hij u v ⟨h1, h2, h3, h4⟩
      exact Set.disjoint_left.mp (P.disjoint hij) ((ho (P.tile i) u v).mpr ⟨h1, h2⟩)
        ((ho (P.tile j) u v).mpr ⟨h3, h4⟩)
  · rintro ⟨c, θ, hin, hdis⟩
    refine ⟨⟨fun i => ⟨c i, θ i⟩, ?_, ?_⟩⟩
    · rintro i ⟨u, v⟩ hp
      obtain ⟨h1, h2⟩ := (hc ⟨c i, θ i⟩ u v).mp hp
      obtain ⟨a1, a2, a3, a4⟩ := hin i u v h1 h2
      exact ⟨⟨a1, a2⟩, ⟨a3, a4⟩⟩
    · intro i j hij
      refine Set.disjoint_left.mpr ?_
      rintro ⟨u, v⟩ hi hj
      exact hdis i j hij u v ⟨((ho _ u v).mp hi).1, ((ho _ u v).mp hi).2,
        ((ho _ u v).mp hj).1, ((ho _ u v).mp hj).2⟩

-- R4. Delta(t) = t + 1 - ceil t, with the natural-number ceiling cast to the reals.
example (a : ℝ) : leftFract a = a + 1 - (⌈a⌉₊ : ℝ) := rfl
-- For a ≥ 0 that is the integer ceiling of the issue.
example {a : ℝ} (ha : 0 ≤ a) : leftFract a = a + 1 - (⌈a⌉ : ℝ) := by
  unfold leftFract
  rw [← Int.natCast_ceil_eq_ceil ha]
  simp
example : leftFract (5 / 2) = 1 / 2 := by
  have h : ⌈(5 / 2 : ℝ)⌉₊ = 3 := by
    rw [Nat.ceil_eq_iff (by norm_num)]; constructor <;> norm_num
  unfold leftFract; rw [h]; norm_num
example (k : ℕ) : leftFract k = 1 := leftFract_natCast k
example : leftFract (1 / 2) = 1 / 2 := by
  have h : ⌈(1 / 2 : ℝ)⌉₊ = 1 := by
    rw [Nat.ceil_eq_iff (by norm_num)]; constructor <;> norm_num
  unfold leftFract; rw [h]; norm_num
-- Outside the theorems' range the two ceilings part: Delta(-3) = -2 here.
example : leftFract (-3) = -2 := by
  have h : ⌈(-3 : ℝ)⌉₊ = 0 := Nat.ceil_eq_zero.mpr (by norm_num)
  unfold leftFract; rw [h]; norm_num

-- R5. Degenerate sides. With a ≤ 0 no smaller rectangle exists and nu is 0.
example {a : ℝ} (ha : a ≤ 0) (b : ℝ) : strictRectPackingNumber a b = 0 := by
  classical
  unfold strictRectPackingNumber
  refine Nat.findGreatest_eq_zero_iff.mpr ?_
  rintro n - - ⟨x, y, hx, hxa, -⟩
  linarith
-- With 0 < a ≤ 1 and 0 < b ≤ 1 nothing fits either.
theorem r1543_nu_small {a b : ℝ} (ha : 0 < a) (hb : 0 < b) (h : a * b ≤ 1) :
    strictRectPackingNumber a b = 0 := by
  have := strictRectPackingNumber_eq_grid (a := a) (b := b) (m := 0) (n := 0)
    (by simpa using ha) (by simpa using hb) (by simpa using h)
  simpa using this

-- R6. The sum inequality of Q-009 is false at a = b = 1, where nu = 0 and ab - 2 = -1. So a
-- threshold is needed; Nagamochi's Theorem 1 asks for a, b ≥ 2.
example : ¬ ((strictRectPackingNumber 1 1 : ℝ) < 1 * 1 - leftFract 1 - leftFract 1) := by
  have h0 : strictRectPackingNumber 1 1 = 0 := r1543_nu_small one_pos one_pos (by norm_num)
  have h1 : leftFract (1 : ℝ) = 1 := by simpa using leftFract_natCast 1
  rw [h0, h1]
  norm_num

-- R7. The threshold of the arbitrary-multiple theorem must depend on K: no single B serves
-- every K, since the right side goes to minus infinity with K.
example : ¬ ∃ B : ℝ, ∀ K : ℝ, 0 < K → ∀ a b : ℝ, B ≤ a → B ≤ b →
    (strictRectPackingNumber a b : ℝ) < a * b - K * (leftFract a + leftFract b) := by
  rintro ⟨B, h⟩
  let a := max B 1
  have ha : 0 < a := lt_of_lt_of_le one_pos (le_max_right ..)
  have hs : 0 < leftFract a + leftFract a := add_pos (leftFract_pos ha) (leftFract_pos ha)
  have hK : 0 < a * a / (leftFract a + leftFract a) := div_pos (mul_pos ha ha) hs
  have := h _ hK a a (le_max_left ..) (le_max_left ..)
  rw [div_mul_cancel₀ _ hs.ne', sub_self] at this
  exact absurd this (not_lt.mpr (Nat.cast_nonneg _))

-- R8. Q-009 without nu: beyond some side B, any n unit squares packed in a rectangle with
-- both sides strictly smaller number fewer than ab - Delta(a) - Delta(b).
theorem r1543_q009_elementary :
    ∃ B : ℝ, ∀ a b : ℝ, B ≤ a → B ≤ b → ∀ (x y : ℝ) (n : ℕ), 0 ≤ x → x < a → 0 ≤ y → y < b →
      Nonempty (Packing (Fin n) x y) →
      (n : ℝ) < a * b - (a + 1 - (⌈a⌉₊ : ℝ)) - (b + 1 - (⌈b⌉₊ : ℝ)) := by
  obtain ⟨B, h⟩ := strict_rectangle_sum
  refine ⟨max B 1, ?_⟩
  intro a b ha hb x y n hx hxa hy hyb hP
  have pa : 0 < a := lt_of_lt_of_le one_pos ((le_max_right ..).trans ha)
  have pb : 0 < b := lt_of_lt_of_le one_pos ((le_max_right ..).trans hb)
  have le : n ≤ strictRectPackingNumber a b :=
    (r1543_le_nu_iff pa pb n).mpr ⟨x, y, hx, hxa, hy, hyb, hP⟩
  have := h ((le_max_left ..).trans ha) ((le_max_left ..).trans hb)
  unfold leftFract at this
  exact lt_of_le_of_lt (by exact_mod_cast le) this

-- R9. The uniform bound with the `let` removed.
example :
    ∃ c > (0 : ℝ), ∀ a b : ℝ, 0 < a → 0 < b →
      c * min (max (b * leftFract a) (a * leftFract b))
        ((max (b * leftFract a) (a * leftFract b)) ^ (3 / 8 : ℝ)) ≤
        a * b - strictRectPackingNumber a b := by
  obtain ⟨c, hc, h⟩ := two_sided_rectangle_waste
  exact ⟨c, hc, fun a b ha hb => h ha hb⟩

-- R10. The issue's chain: for a, b ≥ 1, min{T, T^(3/8)} ≥ (1/2) min(a,b)^(3/8) (Delta a + Delta b),
-- so the uniform bound gives a loss of at least (c/2) min(a,b)^(3/8) (Delta a + Delta b).
theorem r1543_multiple_explicit :
    ∃ c > (0 : ℝ), ∀ a b : ℝ, 1 ≤ a → 1 ≤ b →
      c * (min a b) ^ (3 / 8 : ℝ) * (leftFract a + leftFract b) ≤
        a * b - strictRectPackingNumber a b := by
  obtain ⟨c, hc, h⟩ := two_sided_rectangle_waste
  refine ⟨c / 2, by positivity, ?_⟩
  intro a b ha hb
  have pa : 0 < a := lt_of_lt_of_le one_pos ha
  have pb : 0 < b := lt_of_lt_of_le one_pos hb
  set m := min a b with hm
  set s := max (leftFract a) (leftFract b) with hs
  set T := max (b * leftFract a) (a * leftFract b) with hT
  have m1 : 1 ≤ m := le_min ha hb
  have pm : 0 < m := lt_of_lt_of_le one_pos m1
  have ps : 0 < s := (leftFract_pos pa).trans_le (le_max_left ..)
  have s1 : s ≤ 1 := max_le (leftFract_le_one a) (leftFract_le_one b)
  have prod : m * s ≤ T := by
    rw [hs, mul_max_of_nonneg _ _ pm.le]
    exact max_le_max
      (mul_le_mul_of_nonneg_right (min_le_right ..) (leftFract_pos pa).le)
      (mul_le_mul_of_nonneg_right (min_le_left ..) (leftFract_pos pb).le)
  have scale : m ^ (3 / 8 : ℝ) * s ≤ min T (T ^ (3 / 8 : ℝ)) := by
    refine le_min ((mul_le_mul_of_nonneg_right
      (Real.rpow_le_self_of_one_le m1 (by norm_num)) ps.le).trans prod) ?_
    apply le_trans _ (Real.rpow_le_rpow (mul_pos pm ps).le prod (by norm_num))
    rw [Real.mul_rpow pm.le ps.le]
    exact mul_le_mul_of_nonneg_left (Real.self_le_rpow_of_le_one ps.le s1 (by norm_num))
      (by positivity)
  have sum : leftFract a + leftFract b ≤ 2 * s := by
    have := le_max_left (leftFract a) (leftFract b)
    have := le_max_right (leftFract a) (leftFract b)
    linarith
  have pw : 0 ≤ m ^ (3 / 8 : ℝ) := by positivity
  calc c / 2 * m ^ (3 / 8 : ℝ) * (leftFract a + leftFract b)
      ≤ c / 2 * m ^ (3 / 8 : ℝ) * (2 * s) :=
        mul_le_mul_of_nonneg_left sum (by positivity)
    _ = c * (m ^ (3 / 8 : ℝ) * s) := by ring
    _ ≤ c * min T (T ^ (3 / 8 : ℝ)) := mul_le_mul_of_nonneg_left scale hc.le
    _ ≤ a * b - strictRectPackingNumber a b := h pa pb

-- R11. At integer squares nu(k, k) is the strict packing number of the deficiency library,
-- so a * b - nu = c*(k) + 1 there, the quantity the earlier reviews read.
example {k : ℕ} (hk : 0 < k) : strictRectPackingNumber k k = strictPackingNumber k :=
  strictRectPackingNumber_integer_square hk

#print axioms r1543_le_nu_iff
#print axioms r1543_packing_elementary
#print axioms r1543_q009_elementary
#print axioms r1543_multiple_explicit
