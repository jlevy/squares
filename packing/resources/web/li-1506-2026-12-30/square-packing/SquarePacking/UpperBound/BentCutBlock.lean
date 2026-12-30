module

public import SquarePacking.UpperBound.RegionPacking

/-!
# Tilted Rows and Single Bent-Cut Blocks (`SquarePacking.UpperBound.BentCutBlock`)

Elementary 2D building blocks for the three-phase below-grid upper bound:
1. `rightTrapezoid` and `gridRightTrapezoid_pack`: depth-0 axis-aligned grid packer for
   right trapezoids `{(x, y) : 0 ≤ x ≤ W, 0 ≤ y ≤ χ + z * x}`;
2. `TiltedRowAngle` / `mkTiltedRowAngle`: closed-form algebraic half-angle solution of
   `b * cos θ + sin θ = b - δ` (explicit algebraic formula), with exact zero-gap
   tilted-row stacking `packTiltedBand` and pure tilted-row rectangle packer `packTiltedRect_pure`;
3. `BentCutParams` and `bentCutBlock_pack`: single bent-cut block placing `M * P` pairwise
   disjoint unit squares (`M - J_i` tilted columns + `P - p_j` upper `0°` rows) obeying both
   the full-block bent right cut and the partial-block piecewise right boundary, together with
   exact area-deficit bounds (`bentCutBlock_full_area_deficit_le`,
   `bentCutBlock_partial_area_deficit_le`).
-/

@[expose] public section

noncomputable section

namespace SquarePacking.UpperBound

open Set BigOperators

/-! ## Section 1: Right Trapezoids and Depth-0 Axis-Aligned Grid Packer -/

/-- Standard right trapezoid `{(x, y) : 0 ≤ x ≤ W, 0 ≤ y ≤ χ + z * x}`. -/
def rightTrapezoid (χ z W : ℝ) : Set (Fin 2 → ℝ) :=
  {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ W ∧ 0 ≤ x 1 ∧ x 1 ≤ χ + z * x 0}

/-- Exact area of the right trapezoid `rightTrapezoid χ z W`. -/
def rightTrapezoidArea (χ z W : ℝ) : ℝ :=
  χ * W + (1 / 2 : ℝ) * z * W ^ 2

/-- Depth-0 axis-aligned unit-grid packing of `rightTrapezoid χ z W_int` (integer width `W_int`),
placing `⌊χ + z * n⌋` unit squares in column `n`, with waste `≤ (1 + z / 2) * W_int`. -/
theorem gridRightTrapezoid_pack (χ z : ℝ) (W_int : ℕ) (hχ : 0 ≤ χ) (hz : 0 ≤ z) :
    ∃ P : RegionPacking (rightTrapezoid χ z (W_int : ℝ)),
      rightTrapezoidArea χ z (W_int : ℝ) - (P.card : ℝ) ≤ (1 + z / 2) * (W_int : ℝ) := by
  let colH : Fin W_int → ℕ := fun n => Nat.floor (χ + z * (n.val : ℝ))
  let Ωcol : Fin W_int → Set (Fin 2 → ℝ) := fun n =>
    {x : Fin 2 → ℝ | (n.val : ℝ) ≤ x 0 ∧ x 0 ≤ (n.val : ℝ) + 1 ∧ 0 ≤ x 1 ∧ x 1 ≤ (colH n : ℝ)}
  let Pcol : ∀ n : Fin W_int, RegionPacking (Ωcol n) := fun n =>
    let g := axisGrid2D 1 (colH n)
    (g.1.translate (vec2 (n.val : ℝ) 0)).mono (fun x hx => by
      have h0 := hx 0 (Set.mem_univ 0)
      have h1 := hx 1 (Set.mem_univ 1)
      simp only [Pi.sub_apply, vec2_0, vec2_1, sub_zero, Set.mem_Icc,
        Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one, Nat.cast_one] at h0 h1
      exact ⟨by linarith [h0.1], by linarith [h0.2], h1.1, h1.2⟩)
  have hIn : ∀ n : Fin W_int, Ωcol n ⊆ rightTrapezoid χ z (W_int : ℝ) := fun n x hx => by
    have hn_nn : (0 : ℝ) ≤ (n.val : ℝ) := Nat.cast_nonneg _
    have hn_lt : (n.val : ℝ) + 1 ≤ (W_int : ℝ) := by exact_mod_cast n.isLt
    have hfl : (colH n : ℝ) ≤ χ + z * (n.val : ℝ) := Nat.floor_le (by positivity)
    exact ⟨by linarith [hx.1], by linarith [hx.2.1], hx.2.2.1,
      by nlinarith [hx.1, hx.2.2.2, hfl]⟩
  have hSep : ∀ n₁ n₂ : Fin W_int, n₁ ≠ n₂ → ∀ i j,
      Disjoint ((Pcol n₁).squares i).openRegion ((Pcol n₂).squares j).openRegion :=
    fun n₁ n₂ hne i j => by
    rw [Set.disjoint_left]; intro x hx1 hx2
    have hval : n₁.val ≠ n₂.val := fun h => hne (Fin.ext h)
    let e0 : Fin 2 → ℝ := vec2 1 0
    have he0 : e0 0 ≠ 0 ∨ e0 1 ≠ 0 := Or.inl one_ne_zero
    have hdot : ∀ y : Fin 2 → ℝ, dot2 e0 y = y 0 := fun y => by simp [dot2, e0]
    have h1 : dot2 e0 x < (n₁.val : ℝ) + 1 :=
      openRegion_strict_halfspace ((Pcol n₁).squares i) he0
        (fun y hy => by change dot2 e0 y ≤ _; rw [hdot]; exact ((Pcol n₁).hIn i hy).2.1) hx1
    have h1' : (n₁.val : ℝ) < dot2 e0 x :=
      openRegion_strict_halfspace_ge ((Pcol n₁).squares i) he0
        (fun y hy => by change _ ≤ dot2 e0 y; rw [hdot]; exact ((Pcol n₁).hIn i hy).1) hx1
    have h2 : dot2 e0 x < (n₂.val : ℝ) + 1 :=
      openRegion_strict_halfspace ((Pcol n₂).squares j) he0
        (fun y hy => by change dot2 e0 y ≤ _; rw [hdot]; exact ((Pcol n₂).hIn j hy).2.1) hx2
    have h2' : (n₂.val : ℝ) < dot2 e0 x :=
      openRegion_strict_halfspace_ge ((Pcol n₂).squares j) he0
        (fun y hy => by change _ ≤ dot2 e0 y; rw [hdot]; exact ((Pcol n₂).hIn j hy).1) hx2
    rw [hdot] at h1 h1' h2 h2'
    rcases lt_or_gt_of_ne hval with hlt | hgt
    · have : (n₁.val : ℝ) + 1 ≤ (n₂.val : ℝ) := by exact_mod_cast hlt
      linarith
    · have : (n₂.val : ℝ) + 1 ≤ (n₁.val : ℝ) := by exact_mod_cast hgt
      linarith
  rcases RegionPacking.glueFin Ωcol Pcol hIn hSep with ⟨P, hPcard⟩
  refine ⟨P, ?_⟩
  have hcard_eq : (P.card : ℝ) = ∑ n : Fin W_int, (colH n : ℝ) := by
    rw [hPcard, Nat.cast_sum]
    refine Finset.sum_congr rfl fun n _ => ?_
    dsimp only [Pcol, RegionPacking.mono, RegionPacking.translate]
    rw [(axisGrid2D 1 (colH n)).2]
    simp
  have hsum_ge : ∑ n : Fin W_int, (colH n : ℝ) ≥
      ∑ n : Fin W_int, (χ + z * (n.val : ℝ) - 1) :=
    Finset.sum_le_sum fun n _ => by linarith [Nat.lt_floor_add_one (χ + z * (n.val : ℝ))]
  have hsum_nat : (∑ n : Fin W_int, (n.val : ℝ)) = (W_int : ℝ) * ((W_int : ℝ) - 1) / 2 := by
    have hnat : 2 * ∑ n ∈ Finset.range W_int, n = W_int * (W_int - 1) := by
      have := Finset.sum_range_id_mul_two W_int; linarith
    have hcast : (2 : ℝ) * ∑ n : Fin W_int, (n.val : ℝ) = (W_int : ℝ) * ((W_int : ℝ) - 1) := by
      have heq : ∑ n : Fin W_int, n.val = ∑ n ∈ Finset.range W_int, n := by
        rw [Fin.sum_univ_eq_sum_range (fun k => k) W_int]
      have hcast1 : (2 : ℝ) * ((∑ n : Fin W_int, n.val : ℕ) : ℝ) = ((W_int * (W_int - 1) : ℕ) : ℝ) := by
        rw [heq]; exact_mod_cast hnat
      rw [Nat.cast_sum] at hcast1
      by_cases hW0 : W_int = 0
      · subst hW0; simp
      · rw [Nat.cast_mul, Nat.cast_sub (by omega : 1 ≤ W_int), Nat.cast_one] at hcast1
        exact hcast1
    linarith
  have hlin : ∑ n : Fin W_int, (χ + z * (n.val : ℝ) - 1) =
      rightTrapezoidArea χ z (W_int : ℝ) - (1 + z / 2) * (W_int : ℝ) := by
    rw [Finset.sum_sub_distrib, Finset.sum_add_distrib, ← Finset.mul_sum, hsum_nat]
    simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    unfold rightTrapezoidArea; ring
  rw [hcard_eq]; linarith

/-! ## Section 2: Closed-Form Algebraic Tilted-Row Solver and Vertical Band Packer -/

/-- Closed-form tilted-row parameters solving `b * c + s = b - δ` identically via
half-angle `t = (1 + √(1 + δ(2b - δ))) / (2b - δ)`. -/
structure TiltedRowAngle (b : ℕ) (δ : ℝ) where
  c : ℝ
  s : ℝ
  z : ℝ
  hc_pos : 0 < c
  hc_le1 : c ≤ 1
  hs_pos : 0 < s
  hs_lt1 : s < 1
  hcs : c ^ 2 + s ^ 2 = 1
  hz_eq : z = s / c
  hz_pos : 0 < z
  hwidth : (b : ℝ) * c + s = (b : ℝ) - δ
  hz_le : z ≤ 4 * (1 / (b : ℝ) + Real.sqrt (δ / (b : ℝ)))
  hz_ge : 1 / (b : ℝ) ≤ z

/-- Explicit algebraic construction of `TiltedRowAngle b δ` for `b ≥ 32`, `δ ∈ (0, 1/2]`. -/
def mkTiltedRowAngle {b : ℕ} (hb : 32 ≤ b) {δ : ℝ} (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    TiltedRowAngle b δ :=
  let D : ℝ := 2 * (b : ℝ) - δ
  let R : ℝ := Real.sqrt (1 + δ * D)
  let t : ℝ := (1 + R) / D
  let c : ℝ := (1 - t ^ 2) / (1 + t ^ 2)
  let s : ℝ := 2 * t / (1 + t ^ 2)
  let z : ℝ := s / c
  have hbR : (32 : ℝ) ≤ (b : ℝ) := by exact_mod_cast hb
  have hD_ge : (63 : ℝ) ≤ D := by dsimp only [D]; linarith
  have hD_pos : 0 < D := by linarith
  have hdisc_pos : 1 < 1 + δ * D := by nlinarith
  have hR_gt1 : 1 < R := by
    dsimp only [R]; calc (1 : ℝ) = Real.sqrt 1 := by simp
      _ < Real.sqrt (1 + δ * D) := Real.sqrt_lt_sqrt (by norm_num) hdisc_pos
  have hR_sq : R ^ 2 = 1 + δ * D := Real.sq_sqrt (by linarith)
  have hR_le : R ≤ 1 + Real.sqrt (δ * D) := by
    dsimp only [R]
    have hsq : 1 + δ * D ≤ (1 + Real.sqrt (δ * D)) ^ 2 := by
      have hs := Real.sq_sqrt (by positivity : 0 ≤ δ * D)
      have hnn : 0 ≤ Real.sqrt (δ * D) := Real.sqrt_nonneg _
      nlinarith
    calc Real.sqrt (1 + δ * D) ≤ Real.sqrt ((1 + Real.sqrt (δ * D)) ^ 2) := Real.sqrt_le_sqrt hsq
      _ = 1 + Real.sqrt (δ * D) := Real.sqrt_sq (by positivity)
  have hR_le_D : R ≤ 1 + Real.sqrt (b : ℝ) := by
    have h1 : δ * D ≤ (b : ℝ) := by dsimp only [D]; nlinarith
    exact hR_le.trans (by linarith [Real.sqrt_le_sqrt h1])
  have ht_pos : 0 < t := by dsimp only [t]; positivity
  have ht_le_quarter : t ≤ 1 / 4 := by
    dsimp only [t]
    rw [div_le_iff₀ hD_pos]
    have hsqrtb : Real.sqrt (b : ℝ) ≤ (b : ℝ) / 5 := by
      have hsq : (b : ℝ) ≤ ((b : ℝ) / 5) ^ 2 := by nlinarith
      calc Real.sqrt (b : ℝ) ≤ Real.sqrt (((b : ℝ) / 5) ^ 2) := Real.sqrt_le_sqrt hsq
        _ = (b : ℝ) / 5 := Real.sqrt_sq (by positivity)
    linarith
  have h1t2_pos : 0 < 1 + t ^ 2 := by positivity
  have h1mt2_pos : 0 < 1 - t ^ 2 := by nlinarith
  have hc_pos : 0 < c := div_pos h1mt2_pos h1t2_pos
  have hc_le1 : c ≤ 1 := (div_le_one h1t2_pos).mpr (by nlinarith)
  have hs_pos : 0 < s := div_pos (by linarith) h1t2_pos
  have hs_lt1 : s < 1 := (div_lt_one h1t2_pos).mpr (by nlinarith)
  have hcs : c ^ 2 + s ^ 2 = 1 := by
    dsimp only [c, s]; field_simp [h1t2_pos.ne']; ring
  have hquad : D * t ^ 2 - 2 * t - δ = 0 := by
    dsimp only [t]
    have h1 : D * ((1 + R) / D) ^ 2 - 2 * ((1 + R) / D) - δ =
        ((1 + R) ^ 2 - 2 * (1 + R) - δ * D) / D := by field_simp [hD_pos.ne']
    rw [h1]; have hnum : (1 + R) ^ 2 - 2 * (1 + R) - δ * D = 0 := by nlinarith [hR_sq]
    rw [hnum, zero_div]
  have hwidth : (b : ℝ) * c + s = (b : ℝ) - δ := by
    dsimp only [c, s]
    rw [show (b : ℝ) * ((1 - t ^ 2) / (1 + t ^ 2)) + 2 * t / (1 + t ^ 2) =
        ((b : ℝ) * (1 - t ^ 2) + 2 * t) / (1 + t ^ 2) by ring, div_eq_iff h1t2_pos.ne']
    dsimp only [D] at hquad
    linarith
  have hz_eq_t : z = 2 * t / (1 - t ^ 2) := by
    dsimp only [z, s, c]; field_simp [h1t2_pos.ne', h1mt2_pos.ne']
  have hz_le : z ≤ 4 * (1 / (b : ℝ) + Real.sqrt (δ / (b : ℝ))) := by
    rw [hz_eq_t]
    have hden : (15 / 16 : ℝ) ≤ 1 - t ^ 2 := by nlinarith
    have ht_bd : t ≤ (2 + Real.sqrt (2 * δ * (b : ℝ))) / ((3 / 2 : ℝ) * (b : ℝ)) := by
      have hD_ge32 : (3 / 2 : ℝ) * (b : ℝ) ≤ D := by dsimp only [D]; linarith
      have hnum : 1 + R ≤ 2 + Real.sqrt (2 * δ * (b : ℝ)) := by
        have h1 : δ * D ≤ 2 * δ * (b : ℝ) := by dsimp only [D]; nlinarith
        linarith [hR_le, Real.sqrt_le_sqrt h1]
      dsimp only [t]
      calc (1 + R) / D ≤ (2 + Real.sqrt (2 * δ * (b : ℝ))) / D :=
            div_le_div_of_nonneg_right hnum hD_pos.le
        _ ≤ (2 + Real.sqrt (2 * δ * (b : ℝ))) / ((3 / 2 : ℝ) * (b : ℝ)) :=
            div_le_div_of_nonneg_left (by positivity) (by positivity) hD_ge32
    have hrt : Real.sqrt (2 * δ * (b : ℝ)) / (b : ℝ) = Real.sqrt 2 * Real.sqrt (δ / (b : ℝ)) := by
      have hbpos : (0 : ℝ) < (b : ℝ) := by linarith
      rw [Real.sqrt_div hδ0.le,
        Real.sqrt_mul (by positivity : 0 ≤ 2 * δ), Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 2)]
      have hsqb := Real.mul_self_sqrt hbpos.le
      have hsp : 0 < Real.sqrt (b : ℝ) := Real.sqrt_pos.mpr hbpos
      field_simp [hbpos.ne', hsp.ne']; nlinarith
    have ht_bd2 : t ≤ (4 / 3 : ℝ) * (1 / (b : ℝ)) + (2 * Real.sqrt 2 / 3) * Real.sqrt (δ / (b : ℝ)) := by
      have heq : (2 + Real.sqrt (2 * δ * (b : ℝ))) / ((3 / 2 : ℝ) * (b : ℝ)) =
          (4 / 3 : ℝ) * (1 / (b : ℝ)) + (2 / 3 : ℝ) * (Real.sqrt (2 * δ * (b : ℝ)) / (b : ℝ)) := by
        field_simp [show (b : ℝ) ≠ 0 by linarith]; ring
      rw [heq, hrt] at ht_bd; linarith
    have hsq2 : Real.sqrt 2 ≤ 3 / 2 := by
      calc Real.sqrt 2 ≤ Real.sqrt ((3 / 2 : ℝ) ^ 2) := Real.sqrt_le_sqrt (by norm_num)
        _ = 3 / 2 := Real.sqrt_sq (by norm_num)
    have ht_bd3 : t ≤ (4 / 3 : ℝ) * (1 / (b : ℝ) + Real.sqrt (δ / (b : ℝ))) := by
      have hnn : 0 ≤ Real.sqrt (δ / (b : ℝ)) := Real.sqrt_nonneg _
      nlinarith
    calc 2 * t / (1 - t ^ 2) ≤ 2 * t / (15 / 16 : ℝ) :=
          div_le_div_of_nonneg_left (by positivity) (by norm_num) hden
      _ = (32 / 15 : ℝ) * t := by ring
      _ ≤ (32 / 15 : ℝ) * ((4 / 3 : ℝ) * (1 / (b : ℝ) + Real.sqrt (δ / (b : ℝ)))) :=
          mul_le_mul_of_nonneg_left ht_bd3 (by norm_num)
      _ ≤ 4 * (1 / (b : ℝ) + Real.sqrt (δ / (b : ℝ))) := by
          have hnn : 0 ≤ 1 / (b : ℝ) + Real.sqrt (δ / (b : ℝ)) := by positivity
          nlinarith
  have hz_ge : 1 / (b : ℝ) ≤ z := by
    rw [hz_eq_t]
    have ht_ge : 2 / D ≤ t := by
      dsimp only [t]; exact div_le_div_of_nonneg_right (by linarith) hD_pos.le
    have h2D : 1 / (b : ℝ) ≤ 2 / D := by
      rw [div_le_div_iff₀ (by linarith) hD_pos]; dsimp only [D]; linarith
    have hden1 : 1 - t ^ 2 ≤ 1 := by nlinarith
    calc 1 / (b : ℝ) ≤ 2 / D := h2D
      _ ≤ t := ht_ge
      _ ≤ 2 * t := by linarith
      _ ≤ 2 * t / (1 - t ^ 2) := (le_div_iff₀ h1mt2_pos).mpr (by nlinarith)
  { c, s, z, hc_pos, hc_le1, hs_pos, hs_lt1, hcs, hz_eq := rfl,
    hz_pos := div_pos hs_pos hc_pos, hwidth, hz_le, hz_ge }

/-- Lower bound `(1 / 2) * √(δ / b) ≤ A.z` for any `TiltedRowAngle b δ`. -/
theorem TiltedRowAngle.hz_ge_sqrt {b : ℕ} {δ : ℝ} (A : TiltedRowAngle b δ)
    (hb : 1 ≤ b) (_hδ0 : 0 < δ) :
    (1 / 2 : ℝ) * Real.sqrt (δ / (b : ℝ)) ≤ A.z := by
  have hbpos : (0 : ℝ) < (b : ℝ) := by exact_mod_cast hb
  have hc := A.hc_pos
  have hs := A.hs_pos
  have hz := A.hz_pos
  have h1mc : 1 - A.c ≤ A.z ^ 2 := by
    have h1 : (1 - A.c) * (1 + A.c) = A.s ^ 2 := by nlinarith [A.hcs]
    have h2 : 1 - A.c ≤ A.s ^ 2 := by nlinarith [hc]
    have hsz : A.s ≤ A.z := by rw [A.hz_eq]; exact (le_div_iff₀ hc).mpr (by nlinarith [A.hc_le1])
    nlinarith
  have hsz : A.s ≤ A.z := by rw [A.hz_eq]; exact (le_div_iff₀ hc).mpr (by nlinarith [A.hc_le1])
  have hbz : 1 ≤ (b : ℝ) * A.z := by
    have h1 := A.hz_ge
    rwa [div_le_iff₀ hbpos, mul_comm] at h1
  have hz_le_bz2 : A.z ≤ (b : ℝ) * A.z ^ 2 := by nlinarith
  have hδ_le : δ ≤ 2 * (b : ℝ) * A.z ^ 2 := by
    have hδ_eq : δ = (b : ℝ) * (1 - A.c) - A.s := by linarith [A.hwidth]
    nlinarith [A.hs_pos]
  have hdiv : δ / (b : ℝ) ≤ 4 * A.z ^ 2 := by
    rw [div_le_iff₀ hbpos]; nlinarith
  have hsqrt : Real.sqrt (δ / (b : ℝ)) ≤ Real.sqrt ((2 * A.z) ^ 2) :=
    Real.sqrt_le_sqrt (by linarith)
  rw [Real.sqrt_sq (by positivity)] at hsqrt
  linarith

/-- Cosine lower bound `1 / 2 ≤ A.c` for any `TiltedRowAngle b δ` with `32 ≤ b`, `0 < δ ≤ 1/2`. -/
theorem TiltedRowAngle.hc_ge_half {b : ℕ} {δ : ℝ} (A : TiltedRowAngle b δ)
    (hb : 32 ≤ b) (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) :
    (1 / 2 : ℝ) ≤ A.c := by
  have hbR : (32 : ℝ) ≤ (b : ℝ) := by exact_mod_cast hb
  have h1b : 1 / (b : ℝ) ≤ 1 / 32 := by rw [div_le_div_iff₀ (by linarith) (by norm_num)]; linarith
  have hsq : Real.sqrt (δ / (b : ℝ)) ≤ 1 / 8 := by
    have hle : δ / (b : ℝ) ≤ (1 / 8 : ℝ) ^ 2 := by
      rw [div_le_iff₀ (by linarith)]; nlinarith
    calc Real.sqrt (δ / (b : ℝ)) ≤ Real.sqrt ((1 / 8 : ℝ) ^ 2) := Real.sqrt_le_sqrt hle
      _ = 1 / 8 := Real.sqrt_sq (by norm_num)
  have hz_le1 : A.z ≤ 1 := by linarith [A.hz_le]
  have hs_le_c : A.s ≤ A.c := by
    have : A.s / A.c ≤ 1 := by rwa [← A.hz_eq]
    exact (div_le_one A.hc_pos).mp this
  have hc2 : (1 / 2 : ℝ) ≤ A.c ^ 2 := by nlinarith [A.hcs, A.hs_pos, A.hc_pos]
  nlinarith [A.hc_pos]

/-- Single tilted row of `b` unit squares packed edge-to-edge along `(c, s)` starting at corner
`(s, y0 + s^2 / c)`: fits inside `{0 ≤ x ≤ b - δ, y0 + z * x ≤ y ≤ y0 + z * x + 1 / c}`. -/
def packSingleTiltedRow {b : ℕ} {δ : ℝ} (A : TiltedRowAngle b δ) (y0 : ℝ) :
    { P : RegionPacking
        {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ (b : ℝ) - δ ∧
          y0 + A.z * x 0 ≤ x 1 ∧ x 1 ≤ y0 + A.z * x 0 + 1 / A.c} // P.card = b } :=
  ⟨{ card := b
     squares := fun i =>
       mkSquareCorner (A.s + (i.val : ℝ) * A.c) (y0 + A.s ^ 2 / A.c + (i.val : ℝ) * A.s) A.c A.s
     hIn := fun i x hx => by
       rcases (mem_closedRegion_mkSquareCorner_iff _ _ _ _ A.hcs _).mp hx with
         ⟨t1, t2, ht1, ht2, hx0, hx1⟩
       have hi_nn : (0 : ℝ) ≤ (i.val : ℝ) := Nat.cast_nonneg _
       have hi_le : (i.val : ℝ) + 1 ≤ (b : ℝ) := by exact_mod_cast i.isLt
       have hc := A.hc_pos; have hs := A.hs_pos
       have hx0_lo : 0 ≤ x 0 := by rw [hx0]; nlinarith
       have hx0_hi : x 0 ≤ (b : ℝ) - δ := by
         rw [hx0, ← A.hwidth]
         have h1 : ((i.val : ℝ) + t1) * A.c ≤ (b : ℝ) * A.c := by nlinarith
         have h2 : A.s - t2 * A.s ≤ A.s := by nlinarith
         linarith
       have hlin : x 1 - (y0 + A.z * x 0) = t2 / A.c := by
         rw [hx0, hx1, A.hz_eq]; field_simp [hc.ne']
         calc _ = t2 * (A.c ^ 2 + A.s ^ 2) := by ring
           _ = t2 := by rw [A.hcs, mul_one]
       exact ⟨hx0_lo, hx0_hi, by linarith [div_nonneg ht2.1 hc.le],
         by linarith [div_le_div_of_nonneg_right ht2.2 hc.le]⟩
     hDisj := fun i j hij => by
       rw [Set.disjoint_left]; intro x hxi hxj
       rcases (mem_openRegion_mkSquareCorner_iff _ _ _ _ A.hcs _).mp hxi with
         ⟨t1, t2, ht1, _, hx0, hx1⟩
       rcases (mem_openRegion_mkSquareCorner_iff _ _ _ _ A.hcs _).mp hxj with
         ⟨s1, s2, hs1, _, hy0, hy1⟩
       have hproj1 : A.c * (x 0 - A.s) + A.s * (x 1 - (y0 + A.s ^ 2 / A.c)) = (i.val : ℝ) + t1 := by
         rw [hx0, hx1]
         calc A.c * (A.s + (i.val : ℝ) * A.c + t1 * A.c - t2 * A.s - A.s) +
               A.s * (y0 + A.s ^ 2 / A.c + (i.val : ℝ) * A.s + t1 * A.s + t2 * A.c - (y0 + A.s ^ 2 / A.c))
             = ((i.val : ℝ) + t1) * (A.c ^ 2 + A.s ^ 2) := by ring
           _ = (i.val : ℝ) + t1 := by rw [A.hcs, mul_one]
       have hproj2 : A.c * (x 0 - A.s) + A.s * (x 1 - (y0 + A.s ^ 2 / A.c)) = (j.val : ℝ) + s1 := by
         rw [hy0, hy1]
         calc A.c * (A.s + (j.val : ℝ) * A.c + s1 * A.c - s2 * A.s - A.s) +
               A.s * (y0 + A.s ^ 2 / A.c + (j.val : ℝ) * A.s + s1 * A.s + s2 * A.c - (y0 + A.s ^ 2 / A.c))
             = ((j.val : ℝ) + s1) * (A.c ^ 2 + A.s ^ 2) := by ring
           _ = (j.val : ℝ) + s1 := by rw [A.hcs, mul_one]
       have hval : i.val ≠ j.val := fun h => hij (Fin.ext h)
       rcases lt_or_gt_of_ne hval with hlt | hgt
       · have : (i.val : ℝ) + 1 ≤ (j.val : ℝ) := by exact_mod_cast hlt
         linarith
       · have : (j.val : ℝ) + 1 ≤ (i.val : ℝ) := by exact_mod_cast hgt
         linarith }, rfl⟩

/-- Stack `N` consecutive tilted rows vertically shifted by `1 / A.c`, packing `N * b` unit
squares inside `{0 ≤ x ≤ b - δ, y0 + z x ≤ y ≤ y0 + z x + N / c}` with zero gap between rows. -/
def packTiltedBand {b : ℕ} {δ : ℝ} (A : TiltedRowAngle b δ) (y0 : ℝ) (N : ℕ) :
    { P : RegionPacking
        {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ (b : ℝ) - δ ∧
          y0 + A.z * x 0 ≤ x 1 ∧ x 1 ≤ y0 + A.z * x 0 + (N : ℝ) / A.c} // P.card = N * b } :=
  let Ωm : Fin N → Set (Fin 2 → ℝ) := fun m =>
    {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ (b : ℝ) - δ ∧
      (y0 + (m.val : ℝ) / A.c) + A.z * x 0 ≤ x 1 ∧
      x 1 ≤ (y0 + (m.val : ℝ) / A.c) + A.z * x 0 + 1 / A.c}
  let Pm : ∀ m : Fin N, RegionPacking (Ωm m) := fun m =>
    (packSingleTiltedRow A (y0 + (m.val : ℝ) / A.c)).1
  have hIn : ∀ m : Fin N, Ωm m ⊆
      {x : Fin 2 → ℝ | 0 ≤ x 0 ∧ x 0 ≤ (b : ℝ) - δ ∧
        y0 + A.z * x 0 ≤ x 1 ∧ x 1 ≤ y0 + A.z * x 0 + (N : ℝ) / A.c} := fun m x hx => by
    have hm_nn : (0 : ℝ) ≤ (m.val : ℝ) := Nat.cast_nonneg _
    have hm_lt : (m.val : ℝ) + 1 ≤ (N : ℝ) := by exact_mod_cast m.isLt
    have hc := A.hc_pos
    exact ⟨hx.1, hx.2.1,
      by linarith [div_nonneg hm_nn hc.le, hx.2.2.1],
      by
        have hstep : (m.val : ℝ) / A.c + 1 / A.c ≤ (N : ℝ) / A.c := by
          rw [← add_div]; exact div_le_div_of_nonneg_right hm_lt hc.le
        linarith [hx.2.2.2]⟩
  have hSep : ∀ m₁ m₂ : Fin N, m₁ ≠ m₂ → ∀ i j,
      Disjoint ((Pm m₁).squares i).openRegion ((Pm m₂).squares j).openRegion :=
    fun m₁ m₂ hne i j => by
    rw [Set.disjoint_left]; intro x hx1 hx2
    let u : Fin 2 → ℝ := vec2 (-A.z) 1
    have hu : u 0 ≠ 0 ∨ u 1 ≠ 0 := Or.inr one_ne_zero
    have hdot : ∀ y : Fin 2 → ℝ, dot2 u y = y 1 - A.z * y 0 := fun y => by
      simp [dot2, u]; ring
    have h1hi : dot2 u x < (y0 + (m₁.val : ℝ) / A.c) + 1 / A.c :=
      openRegion_strict_halfspace ((Pm m₁).squares i) hu
        (fun y hy => by change dot2 u y ≤ _; rw [hdot]; linarith [((Pm m₁).hIn i hy).2.2.2]) hx1
    have h1lo : y0 + (m₁.val : ℝ) / A.c < dot2 u x :=
      openRegion_strict_halfspace_ge ((Pm m₁).squares i) hu
        (fun y hy => by change _ ≤ dot2 u y; rw [hdot]; linarith [((Pm m₁).hIn i hy).2.2.1]) hx1
    have h2hi : dot2 u x < (y0 + (m₂.val : ℝ) / A.c) + 1 / A.c :=
      openRegion_strict_halfspace ((Pm m₂).squares j) hu
        (fun y hy => by change dot2 u y ≤ _; rw [hdot]; linarith [((Pm m₂).hIn j hy).2.2.2]) hx2
    have h2lo : y0 + (m₂.val : ℝ) / A.c < dot2 u x :=
      openRegion_strict_halfspace_ge ((Pm m₂).squares j) hu
        (fun y hy => by change _ ≤ dot2 u y; rw [hdot]; linarith [((Pm m₂).hIn j hy).2.2.1]) hx2
    have hval : m₁.val ≠ m₂.val := fun h => hne (Fin.ext h)
    have hc := A.hc_pos
    rcases lt_or_gt_of_ne hval with hlt | hgt
    · have hle : ((m₁.val : ℝ) + 1) / A.c ≤ (m₂.val : ℝ) / A.c :=
        div_le_div_of_nonneg_right (by exact_mod_cast hlt) hc.le
      rw [add_div] at hle; linarith
    · have hle : ((m₂.val : ℝ) + 1) / A.c ≤ (m₁.val : ℝ) / A.c :=
        div_le_div_of_nonneg_right (by exact_mod_cast hgt) hc.le
      rw [add_div] at hle; linarith
  let G := RegionPacking.glueFin Ωm Pm hIn hSep
  ⟨G.1, by
    rw [G.2]
    have hterm : ∀ m : Fin N, (Pm m).card = b := fun m => (packSingleTiltedRow A _).2
    simp [hterm]⟩

/-- Pack the vertical rectangle `[0, b - δ] × [0, H]` purely with tilted rows (`packTiltedBand`),
wasting at most `H * z + (b - δ) * (1 / c + z * (b - δ))`. -/
theorem packTiltedRect_pure {b : ℕ} (hb : 32 ≤ b) {δ H : ℝ}
    (hδ0 : 0 < δ) (hδ1 : δ ≤ 1 / 2) (hH : 0 ≤ H) :
    let A := mkTiltedRowAngle hb hδ0 hδ1
    let W := (b : ℝ) - δ
    ∃ P : RegionPacking (Set.pi Set.univ ![Set.Icc 0 W, Set.Icc 0 H]),
      W * H - (P.card : ℝ) ≤
        H * A.z + W * (1 / A.c + A.z * W) := by
  intro A W
  have hc := A.hc_pos; have hz := A.hz_pos
  have hbR : (32 : ℝ) ≤ (b : ℝ) := by exact_mod_cast hb
  have hW_pos : 0 < W := by dsimp only [W]; linarith
  by_cases hsmall : H < A.z * W
  · refine ⟨RegionPacking.empty _, ?_⟩
    simp only [RegionPacking.empty, Nat.cast_zero, sub_zero]
    have h1 : W * H ≤ W * (A.z * W) := mul_le_mul_of_nonneg_left hsmall.le hW_pos.le
    have h2 : 0 ≤ H * A.z := by positivity
    have h3 : 0 ≤ W * (1 / A.c) := by positivity
    linarith
  · push Not at hsmall
    let N : ℕ := Nat.floor ((H - A.z * W) * A.c)
    have hN_le : (N : ℝ) ≤ (H - A.z * W) * A.c := Nat.floor_le (by nlinarith)
    have hN_gt : (H - A.z * W) * A.c - 1 < (N : ℝ) := by
      linarith [Nat.lt_floor_add_one ((H - A.z * W) * A.c)]
    rcases packTiltedBand A 0 N with ⟨P0, hP0card⟩
    refine ⟨P0.mono (fun x hx j _ => ?_), ?_⟩
    · fin_cases j
      · change 0 ≤ x 0 ∧ x 0 ≤ W; exact ⟨hx.1, hx.2.1⟩
      · change 0 ≤ x 1 ∧ x 1 ≤ H
        have h1 : 0 ≤ x 1 := by linarith [hx.2.2.1, mul_nonneg hz.le hx.1]
        have h2 : x 1 ≤ A.z * W + (N : ℝ) / A.c := by
          have hzx : A.z * x 0 ≤ A.z * W := mul_le_mul_of_nonneg_left hx.2.1 hz.le
          linarith [hx.2.2.2]
        have h3 : (N : ℝ) / A.c ≤ H - A.z * W := (div_le_iff₀ hc).mpr hN_le
        exact ⟨h1, by linarith⟩
    · dsimp only [RegionPacking.mono]
      rw [hP0card, Nat.cast_mul]
      have hrow_waste : W - (b : ℝ) * A.c = A.s := by dsimp only [W]; linarith [A.hwidth]
      have hN_mul : (N : ℝ) * (b : ℝ) ≥ ((H - A.z * W) * A.c - 1) * (b : ℝ) :=
        mul_le_mul_of_nonneg_right hN_gt.le (by positivity)
      have hb_le_Wc : (b : ℝ) ≤ W / A.c := by
        rw [le_div_iff₀ hc]; linarith [A.hwidth, A.hs_pos]
      have hexact : W * H - ((H - A.z * W) * A.c - 1) * (b : ℝ) =
          H * (W - (b : ℝ) * A.c) + A.z * W * ((b : ℝ) * A.c) + (b : ℝ) := by ring
      rw [hrow_waste] at hexact
      have hs_le_z : A.s ≤ A.z := by
        rw [A.hz_eq]; exact (le_div_iff₀ hc).mpr (by nlinarith [A.hc_le1, A.hs_pos])
      have hbc_le_W : (b : ℝ) * A.c ≤ W := by linarith [A.hwidth, A.hs_pos]
      have h1 : H * A.s ≤ H * A.z := mul_le_mul_of_nonneg_left hs_le_z hH
      have h2 : A.z * W * ((b : ℝ) * A.c) ≤ A.z * W * W :=
        mul_le_mul_of_nonneg_left hbc_le_W (by positivity)
      have h3 : (b : ℝ) ≤ W * (1 / A.c) := by rw [mul_one_div]; exact hb_le_Wc
      nlinarith

/-! ## Section 3: Single Bent-Cut Block (Full and Partial Terminal Cases) -/

/-- Exact geometric parameter bundle for a single bent-cut block. -/
structure BentCutParams (T z : ℝ) : Type where
  hT0 : 0 < T
  hT1 : T ≤ 1 / 4
  hz0 : 0 < z
  hz1 : z ≤ 1 / 4

def BentCutParams.lam {T z : ℝ} (_ : BentCutParams T z) : ℝ := Real.sqrt (1 + T ^ 2)
def BentCutParams.a {T z : ℝ} (B : BentCutParams T z) : ℝ := 1 / B.lam
def BentCutParams.u {T z : ℝ} (B : BentCutParams T z) : ℝ := T / B.lam
def BentCutParams.q {T z : ℝ} (B : BentCutParams T z) : ℝ := 1 - B.a
def BentCutParams.d {T z : ℝ} (_ : BentCutParams T z) : ℝ := 1 + z * T
def BentCutParams.w {T z : ℝ} (B : BentCutParams T z) : ℝ := max (T / B.lam - z / B.lam) 0
def BentCutParams.Z {T z : ℝ} (B : BentCutParams T z) : ℝ := B.q * B.d / (z * B.lam)
def BentCutParams.κ {T z : ℝ} (B : BentCutParams T z) : ℝ := (B.lam - 1) * B.Z
def BentCutParams.T' {T z : ℝ} (B : BentCutParams T z) : ℝ := T - B.κ
def BentCutParams.d' {T z : ℝ} (B : BentCutParams T z) : ℝ := 1 + z * B.T'
def BentCutParams.c0 {T z : ℝ} (B : BentCutParams T z) : ℝ := T + (B.lam - 1) + B.κ

/-- Canonical constructor of `BentCutParams T z`. -/
def mkBentCutParams {T z : ℝ} (hT0 : 0 < T) (hT1 : T ≤ 1 / 4) (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) :
    BentCutParams T z :=
  { hT0, hT1, hz0, hz1 }

/-- Algebraic identities and bounds for `BentCutParams`. -/
theorem bentCutParams_identities {T z : ℝ} (hT0 : 0 < T) (hT1 : T ≤ 1 / 4)
    (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) :
    let B := mkBentCutParams hT0 hT1 hz0 hz1
    (1 < B.lam ∧ B.lam ≤ 1 + T ^ 2 / 2 ∧ B.lam ^ 2 = 1 + T ^ 2) ∧
    (0 < B.a ∧ B.a < 1 ∧ B.u = T * B.a ∧ B.a ^ 2 + B.u ^ 2 = 1 ∧ B.a * B.lam = 1 ∧ B.a + B.q = 1) ∧
    ((2 / 5 : ℝ) * T ^ 2 ≤ B.q ∧ B.q ≤ (1 / 2 : ℝ) * T ^ 2) ∧
    (1 ≤ B.d ∧ B.d ≤ 17 / 16 ∧ 0 ≤ B.w ∧ B.w ≤ T) ∧
    (0 < B.Z ∧ B.κ = B.q ^ 2 * B.d / z ∧ B.d - B.d' = z * B.κ ∧
      B.q * B.a * B.d = z * B.Z ∧ B.lam - 1 = B.q * B.lam ∧
      z * B.lam ^ 2 / B.d = B.κ / B.Z ^ 2) := by
  intro B
  have hlam_sq : B.lam ^ 2 = 1 + T ^ 2 := Real.sq_sqrt (by positivity)
  have hlam_gt1 : 1 < B.lam := by
    calc (1 : ℝ) = Real.sqrt 1 := by simp
      _ < Real.sqrt (1 + T ^ 2) := Real.sqrt_lt_sqrt (by norm_num) (by nlinarith)
  have hlam_le : B.lam ≤ 1 + T ^ 2 / 2 := by
    have hsq : 1 + T ^ 2 ≤ (1 + T ^ 2 / 2) ^ 2 := by nlinarith
    calc B.lam = Real.sqrt (1 + T ^ 2) := rfl
      _ ≤ Real.sqrt ((1 + T ^ 2 / 2) ^ 2) := Real.sqrt_le_sqrt hsq
      _ = 1 + T ^ 2 / 2 := Real.sqrt_sq (by positivity)
  have hlam_pos : 0 < B.lam := by linarith
  have ha_pos : 0 < B.a := div_pos one_pos hlam_pos
  have ha_lt1 : B.a < 1 := (div_lt_one hlam_pos).mpr hlam_gt1
  have hu_eq : B.u = T * B.a := by change T / B.lam = T * (1 / B.lam); ring
  have hcs : B.a ^ 2 + B.u ^ 2 = 1 := by
    change (1 / B.lam) ^ 2 + (T / B.lam) ^ 2 = 1
    field_simp [hlam_pos.ne']; linarith
  have halam : B.a * B.lam = 1 := one_div_mul_cancel hlam_pos.ne'
  have haq : B.a + B.q = 1 := by change B.a + (1 - B.a) = 1; ring
  have hlam_m1 : B.lam - 1 = B.q * B.lam := by
    change B.lam - 1 = (1 - 1 / B.lam) * B.lam; field_simp [hlam_pos.ne']
  have hq_id : B.q = T ^ 2 / (B.lam * (B.lam + 1)) := by
    have h1 : (B.lam - 1) * (B.lam + 1) = T ^ 2 := by nlinarith
    change 1 - 1 / B.lam = T ^ 2 / (B.lam * (B.lam + 1))
    field_simp [hlam_pos.ne', show B.lam + 1 ≠ 0 by linarith]; nlinarith
  have hq_lo : (2 / 5 : ℝ) * T ^ 2 ≤ B.q := by
    rw [hq_id]
    have hlam_le_104 : B.lam ≤ 33 / 32 := by nlinarith
    have hden : B.lam * (B.lam + 1) ≤ 5 / 2 := by nlinarith
    have hden_pos : 0 < B.lam * (B.lam + 1) := by positivity
    rw [le_div_iff₀ hden_pos]; nlinarith
  have hq_hi : B.q ≤ (1 / 2 : ℝ) * T ^ 2 := by
    rw [hq_id]
    have hden : 2 ≤ B.lam * (B.lam + 1) := by nlinarith
    have hden_pos : 0 < B.lam * (B.lam + 1) := by positivity
    rw [div_le_iff₀ hden_pos]; nlinarith
  have hq_pos : 0 < B.q := by nlinarith
  have hd_ge1 : 1 ≤ B.d := by change 1 ≤ 1 + z * T; nlinarith
  have hd_le : B.d ≤ 17 / 16 := by change 1 + z * T ≤ 17 / 16; nlinarith
  have hw_nn : 0 ≤ B.w := le_max_right _ _
  have hw_le : B.w ≤ T := by
    refine max_le ?_ hT0.le
    change T / B.lam - z / B.lam ≤ T
    have h1 : T / B.lam ≤ T := div_le_self hT0.le hlam_gt1.le
    have h2 : 0 ≤ z / B.lam := by positivity
    linarith
  have hZ_pos : 0 < B.Z := by
    change 0 < B.q * B.d / (z * B.lam); positivity
  have hκ_eq : B.κ = B.q ^ 2 * B.d / z := by
    change (B.lam - 1) * (B.q * B.d / (z * B.lam)) = B.q ^ 2 * B.d / z
    rw [hlam_m1]; field_simp [hlam_pos.ne', hz0.ne']
  have hd_diff : B.d - B.d' = z * B.κ := by
    change (1 + z * T) - (1 + z * (T - B.κ)) = z * B.κ; ring
  have hqad : B.q * B.a * B.d = z * B.Z := by
    change B.q * (1 / B.lam) * B.d = z * (B.q * B.d / (z * B.lam))
    field_simp [hlam_pos.ne', hz0.ne']
  have hquad_id : z * B.lam ^ 2 / B.d = B.κ / B.Z ^ 2 := by
    have hZ_ne : B.Z ≠ 0 := hZ_pos.ne'
    have hd_ne : B.d ≠ 0 := by linarith
    change z * B.lam ^ 2 / B.d = ((B.lam - 1) * B.Z) / B.Z ^ 2
    rw [hlam_m1, show B.q * B.lam * B.Z / B.Z ^ 2 = B.q * B.lam / B.Z by field_simp [hZ_ne]]
    change z * B.lam ^ 2 / B.d = B.q * B.lam / (B.q * B.d / (z * B.lam))
    field_simp [hlam_pos.ne', hz0.ne', hq_pos.ne', hd_ne]
  exact ⟨⟨hlam_gt1, hlam_le, hlam_sq⟩, ⟨ha_pos, ha_lt1, hu_eq, hcs, halam, haq⟩,
    ⟨hq_lo, hq_hi⟩, ⟨hd_ge1, hd_le, hw_nn, hw_le⟩,
    ⟨hZ_pos, hκ_eq, hd_diff, hqad, hlam_m1, hquad_id⟩⟩

/-- **Single Bent-Cut Block Packing**:
Places `M * P` pairwise interior-disjoint unit squares (`M - J_i` tilted columns at `(a, u)`
plus `P - p_j` upper `0°` rows), all contained in:
- `{y ≥ Y0, y ≤ χ + z * x, s ≤ x + T * (y - Y0)}`,
- Bent right cut `x + T' * (y - Y0) ≤ s + P + c0`, and
- Piecewise right cut `x + T * (y - Y0) ≤ s + P * lam` whenever `y - Y0 > J_split`. -/
theorem bentCutBlock_pack {T z χ s : ℝ} (hT0 : 0 < T) (hT1 : T ≤ 1 / 4)
    (hz0 : 0 < z) (hz1 : z ≤ 1 / 4)
    (Y0 M P : ℕ) (_hM1 : 1 ≤ M) (hP1 : 1 ≤ P)
    (hPZ : (P : ℝ) ≤ (M : ℝ) * (mkBentCutParams hT0 hT1 hz0 hz1).Z)
    (hη0 : 0 ≤ (χ - (Y0 : ℝ)) + z * s -
      (M : ℝ) * (mkBentCutParams hT0 hT1 hz0 hz1).a * (mkBentCutParams hT0 hT1 hz0 hz1).d -
      (mkBentCutParams hT0 hT1 hz0 hz1).w) :
    let B := mkBentCutParams hT0 hT1 hz0 hz1
    let J_split : ℕ := Nat.floor (((P : ℝ) - 1) / B.Z)
    ∃ Pack : RegionPacking
      {x : Fin 2 → ℝ | (Y0 : ℝ) ≤ x 1 ∧ x 1 ≤ χ + z * x 0 ∧
        s ≤ x 0 + T * (x 1 - (Y0 : ℝ)) ∧
        x 0 + B.T' * (x 1 - (Y0 : ℝ)) ≤ s + (P : ℝ) + B.c0 ∧
        ((J_split : ℝ) < x 1 - (Y0 : ℝ) → x 0 + T * (x 1 - (Y0 : ℝ)) ≤ s + (P : ℝ) * B.lam)},
      Pack.card = M * P := by
  intro B J_split
  have hid := bentCutParams_identities hT0 hT1 hz0 hz1
  have hlam_gt1 := hid.1.1
  have hlam_sq := hid.1.2.2
  have ha_pos := hid.2.1.1
  have hu_eq := hid.2.1.2.2.1
  have hcs := hid.2.1.2.2.2.1
  have halam := hid.2.1.2.2.2.2.1
  have haq := hid.2.1.2.2.2.2.2
  have hq_pos : 0 < B.q := by nlinarith [hid.2.2.1.1]
  have hw_nn := hid.2.2.2.1.2.2.1
  have hZ_pos := hid.2.2.2.2.1
  have hqad := hid.2.2.2.2.2.2.2.1
  have hlam_pos : 0 < B.lam := by linarith
  have hd_pos : 0 < B.d := by linarith [hid.2.2.2.1.1]
  have hu_pos : 0 < B.u := by rw [hu_eq]; exact mul_pos hT0 ha_pos
  have hκ_pos : 0 < B.κ := by
    have hκe : B.κ = B.q ^ 2 * B.d / z := hid.2.2.2.2.2.1
    rw [hκe]; exact div_pos (mul_pos (pow_pos hq_pos 2) hd_pos) hz0
  have hκ_def : B.κ = (B.lam - 1) * B.Z := rfl
  let J : Fin P → ℕ := fun i => Nat.floor ((i.val : ℝ) / B.Z)
  have hJ_lt_M : ∀ i : Fin P, J i < M := fun i => by
    dsimp only [J]
    have hi_lt : (i.val : ℝ) < (P : ℝ) := by exact_mod_cast i.isLt
    have hdiv : (i.val : ℝ) / B.Z < (M : ℝ) := by
      rw [div_lt_iff₀ hZ_pos]; linarith
    exact (Nat.floor_lt (div_nonneg (Nat.cast_nonneg _) hZ_pos.le)).mpr hdiv
  let pRow : Fin M → ℕ := fun j => min P (Nat.ceil (((j.val : ℝ) + 1) * B.Z))
  have hiff : ∀ (i : Fin P) (j : Fin M), J i ≤ j.val ↔ i.val < pRow j := fun i j => by
    dsimp only [J, pRow]
    rw [lt_min_iff]
    have hiP : i.val < P := i.isLt
    constructor
    · intro hle
      refine ⟨hiP, ?_⟩
      have hfl : (i.val : ℝ) / B.Z < (j.val : ℝ) + 1 := by
        have hlt : Nat.floor ((i.val : ℝ) / B.Z) < j.val + 1 := by omega
        have := (Nat.floor_lt (div_nonneg (Nat.cast_nonneg _) hZ_pos.le)).mp hlt
        push_cast at this; exact this
      have hmul : (i.val : ℝ) < ((j.val : ℝ) + 1) * B.Z := (div_lt_iff₀ hZ_pos).mp hfl
      have hle_ceil : ((j.val : ℝ) + 1) * B.Z ≤ (Nat.ceil (((j.val : ℝ) + 1) * B.Z) : ℝ) :=
        Nat.le_ceil _
      exact_mod_cast (lt_of_lt_of_le hmul hle_ceil)
    · intro ⟨_, hlt_ceil⟩
      have hlt_real : (i.val : ℝ) < ((j.val : ℝ) + 1) * B.Z := by
        by_contra hge; push Not at hge
        have hc : Nat.ceil (((j.val : ℝ) + 1) * B.Z) ≤ i.val := Nat.ceil_le.mpr hge
        omega
      have hdiv : (i.val : ℝ) / B.Z < (j.val : ℝ) + 1 := (div_lt_iff₀ hZ_pos).mpr hlt_real
      have hfl : Nat.floor ((i.val : ℝ) / B.Z) < j.val + 1 :=
        (Nat.floor_lt (div_nonneg (Nat.cast_nonneg _) hZ_pos.le)).mpr (by push_cast; exact hdiv)
      omega
  have hcount : (∑ i : Fin P, (M - J i)) + (∑ j : Fin M, (P - pRow j)) = M * P := by
    have hsum1 : ∑ i : Fin P, J i = ∑ j : Fin M, (P - pRow j) := by
      have hlhs : ∑ i : Fin P, J i = ∑ i : Fin P, ∑ j : Fin M, if j.val < J i then 1 else 0 := by
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [Finset.sum_boole, Nat.cast_id]
        let f : Fin (J i) → Fin M := fun k => ⟨k.val, lt_trans k.isLt (hJ_lt_M i)⟩
        have hinj : Function.Injective f := fun a b h => Fin.ext (by simpa [f] using congrArg Fin.val h)
        have himg : Finset.univ.image f = Finset.univ.filter fun j : Fin M => j.val < J i := by
          ext j; simp only [Finset.mem_image, Finset.mem_univ, true_and, Finset.mem_filter, f]
          exact ⟨fun ⟨k, hk⟩ => hk ▸ k.isLt, fun hj => ⟨⟨j.val, hj⟩, Fin.ext rfl⟩⟩
        rw [← himg, Finset.card_image_of_injective _ hinj, Finset.card_univ, Fintype.card_fin]
      have hrhs : ∑ j : Fin M, (P - pRow j) = ∑ j : Fin M, ∑ i : Fin P, if pRow j ≤ i.val then 1 else 0 := by
        refine Finset.sum_congr rfl fun j _ => ?_
        rw [Finset.sum_boole, Nat.cast_id]
        have hp_le : pRow j ≤ P := min_le_left _ _
        let f : Fin (P - pRow j) → Fin P := fun k => ⟨pRow j + k.val, by omega⟩
        have hinj : Function.Injective f := fun a b h => Fin.ext (by
          have := congrArg Fin.val h; dsimp only [f] at this; omega)
        have himg : Finset.univ.image f = Finset.univ.filter fun i : Fin P => pRow j ≤ i.val := by
          ext i; simp only [Finset.mem_image, Finset.mem_univ, true_and, Finset.mem_filter, f]
          refine ⟨fun ⟨k, hk⟩ => ?_, fun hi => ⟨⟨i.val - pRow j, by omega⟩, Fin.ext (by dsimp; omega)⟩⟩
          have hv : pRow j + k.val = i.val := congrArg Fin.val hk
          omega
        rw [← himg, Finset.card_image_of_injective _ hinj, Finset.card_univ, Fintype.card_fin]
      rw [hlhs, hrhs, Finset.sum_comm]
      refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ => ?_
      have hnot : (j.val < J i) ↔ (pRow j ≤ i.val) := by have h := hiff i j; omega
      by_cases h : j.val < J i
      · simp [h, hnot.mp h]
      · simp [h, show ¬ pRow j ≤ i.val from fun hp => h (hnot.mpr hp)]
    have hsum2 : (∑ i : Fin P, (M - J i)) + ∑ i : Fin P, J i = M * P := by
      rw [← Finset.sum_add_distrib]
      have hpt : ∀ i : Fin P, (M - J i) + J i = M := fun i => Nat.sub_add_cancel (hJ_lt_M i).le
      simp [hpt, mul_comm]
    omega
  let Ω : Set (Fin 2 → ℝ) :=
    {x : Fin 2 → ℝ | (Y0 : ℝ) ≤ x 1 ∧ x 1 ≤ χ + z * x 0 ∧
      s ≤ x 0 + T * (x 1 - (Y0 : ℝ)) ∧
      x 0 + B.T' * (x 1 - (Y0 : ℝ)) ≤ s + (P : ℝ) + B.c0 ∧
      ((J_split : ℝ) < x 1 - (Y0 : ℝ) → x 0 + T * (x 1 - (Y0 : ℝ)) ≤ s + (P : ℝ) * B.lam)}
  -- Tilted columns
  let colSq : (i : Fin P) → Fin (M - J i) → UnitSquare := fun i m2 =>
    mkSquareCorner
      (s + (i.val : ℝ) * B.lam - T * (J i : ℝ) - (m2.val : ℝ) * B.u)
      ((Y0 : ℝ) + (J i : ℝ) + (m2.val : ℝ) * B.a)
      B.a B.u
  have hCol_in : ∀ (i : Fin P) (m2 : Fin (M - J i)), (colSq i m2).closedRegion ⊆ Ω := fun i m2 x hx => by
    rcases (mem_closedRegion_mkSquareCorner_iff _ _ _ _ hcs _).mp hx with ⟨t1, t2, ht1, ht2, hx0, hx1⟩
    let ytil : ℝ := x 1 - (Y0 : ℝ)
    have hytil_eq : ytil = (J i : ℝ) + t1 * B.u + ((m2.val : ℝ) + t2) * B.a := by
      dsimp only [ytil]; rw [hx1]; ring
    have hytil_ge_J : (J i : ℝ) ≤ ytil := by
      have h1 : 0 ≤ t1 * B.u := mul_nonneg ht1.1 hu_pos.le
      have h2 : 0 ≤ ((m2.val : ℝ) + t2) * B.a := mul_nonneg (add_nonneg (Nat.cast_nonneg _) ht2.1) ha_pos.le
      linarith only [hytil_eq, h1, h2]
    have hξ_eq : x 0 + T * ytil = s + ((i.val : ℝ) + t1) * B.lam := by
      have h1 : B.a + T * B.u = B.lam := by
        rw [hu_eq]
        calc B.a + T * (T * B.a) = (1 + T ^ 2) * B.a := by ring
          _ = B.lam ^ 2 * B.a := by rw [← hlam_sq]
          _ = B.lam * (B.a * B.lam) := by ring
          _ = B.lam := by rw [halam, mul_one]
      have h2 : -B.u + T * B.a = 0 := by rw [hu_eq]; ring
      calc x 0 + T * ytil
          = s + (i.val : ℝ) * B.lam + t1 * (B.a + T * B.u) + ((m2.val : ℝ) + t2) * (-B.u + T * B.a) := by
            dsimp only [ytil]; rw [hx0, hx1]; ring
        _ = s + ((i.val : ℝ) + t1) * B.lam := by rw [h1, h2]; ring
    have hξ_ge : s ≤ x 0 + T * ytil := by
      have h1 : 0 ≤ ((i.val : ℝ) + t1) * B.lam := mul_nonneg (add_nonneg (Nat.cast_nonneg _) ht1.1) hlam_pos.le
      linarith only [hξ_eq, h1]
    have hξ_le_Plam : x 0 + T * ytil ≤ s + (P : ℝ) * B.lam := by
      have hi1 : (i.val : ℝ) + 1 ≤ (P : ℝ) := by exact_mod_cast i.isLt
      have h1 : ((i.val : ℝ) + t1) * B.lam ≤ (P : ℝ) * B.lam :=
        mul_le_mul_of_nonneg_right (by linarith only [hi1, ht1.2]) hlam_pos.le
      linarith only [hξ_eq, h1]
    have hroof : x 1 ≤ χ + z * x 0 := by
      have hdu : B.d * B.u - z * B.lam ≤ B.w := by
        have hid_du : B.d * B.u - z * B.lam = T / B.lam - z / B.lam := by
          change (1 + z * T) * (T / B.lam) - z * B.lam = T / B.lam - z / B.lam
          have hlam_ne : B.lam ≠ 0 := hlam_pos.ne'
          calc (1 + z * T) * (T / B.lam) - z * B.lam
              = (T + z * T ^ 2 - z * B.lam ^ 2) / B.lam := by field_simp [hlam_ne]
            _ = (T + z * T ^ 2 - z * (1 + T ^ 2)) / B.lam := by rw [hlam_sq]
            _ = T / B.lam - z / B.lam := by ring
        rw [hid_du]; exact le_max_left _ _
      have hm2_le : (m2.val : ℝ) + t2 ≤ (M : ℝ) - (J i : ℝ) := by
        have hm2_lt : m2.val + 1 ≤ M - J i := m2.isLt
        have hJM : J i ≤ M := (hJ_lt_M i).le
        have hcast : ((m2.val : ℝ) + 1) ≤ (M : ℝ) - (J i : ℝ) := by
          have : m2.val + 1 + J i ≤ M := by omega
          have hR : (m2.val : ℝ) + 1 + (J i : ℝ) ≤ (M : ℝ) := by exact_mod_cast this
          linarith only [hR]
        linarith only [hcast, ht2.2]
      have hJ_le_Z : (J i : ℝ) * B.q * B.d - z * (i.val : ℝ) * B.lam ≤ 0 := by
        have hfl : (J i : ℝ) ≤ (i.val : ℝ) / B.Z := Nat.floor_le (div_nonneg (Nat.cast_nonneg _) hZ_pos.le)
        have hmul : (J i : ℝ) * B.Z ≤ (i.val : ℝ) := (le_div_iff₀ hZ_pos).mp hfl
        have h1 : (J i : ℝ) * (z * B.Z) ≤ z * (i.val : ℝ) := by
          calc (J i : ℝ) * (z * B.Z) = z * ((J i : ℝ) * B.Z) := by ring
            _ ≤ z * (i.val : ℝ) := mul_le_mul_of_nonneg_left hmul hz0.le
        rw [← hqad] at h1
        have h2 : (J i : ℝ) * (B.q * B.a * B.d) * B.lam ≤ z * (i.val : ℝ) * B.lam :=
          mul_le_mul_of_nonneg_right h1 hlam_pos.le
        have h3 : (J i : ℝ) * (B.q * B.a * B.d) * B.lam = (J i : ℝ) * B.q * B.d := by
          calc (J i : ℝ) * (B.q * B.a * B.d) * B.lam = (J i : ℝ) * B.q * B.d * (B.a * B.lam) := by ring
            _ = (J i : ℝ) * B.q * B.d := by rw [halam, mul_one]
        rw [h3] at h2
        exact sub_nonpos.mpr h2
      have hcomb : B.d * ytil - z * (x 0 + T * ytil) ≤ χ - (Y0 : ℝ) := by
        rw [hξ_eq, hytil_eq]
        have hstep1 : B.d * ((J i : ℝ) + t1 * B.u + ((m2.val : ℝ) + t2) * B.a) -
            z * (s + ((i.val : ℝ) + t1) * B.lam) =
            t1 * (B.d * B.u - z * B.lam) + ((m2.val : ℝ) + t2) * (B.a * B.d) +
            (J i : ℝ) * B.d - z * s - z * (i.val : ℝ) * B.lam := by ring
        rw [hstep1]
        have ht1w : t1 * (B.d * B.u - z * B.lam) ≤ B.w :=
          (mul_le_mul_of_nonneg_left hdu ht1.1).trans (mul_le_of_le_one_left hw_nn ht1.2)
        have hm2ad : ((m2.val : ℝ) + t2) * (B.a * B.d) ≤ ((M : ℝ) - (J i : ℝ)) * (B.a * B.d) :=
          mul_le_mul_of_nonneg_right hm2_le (mul_nonneg ha_pos.le hd_pos.le)
        have hJq : ((M : ℝ) - (J i : ℝ)) * (B.a * B.d) + (J i : ℝ) * B.d =
            (M : ℝ) * B.a * B.d + (J i : ℝ) * B.q * B.d := by
          have hq1 : B.q = 1 - B.a := rfl
          rw [hq1]; ring
        have hη0' : (M : ℝ) * B.a * B.d + B.w - z * s ≤ χ - (Y0 : ℝ) := by
          have h := hη0; change 0 ≤ (χ - (Y0 : ℝ)) + z * s - (M : ℝ) * B.a * B.d - B.w at h
          linarith only [h]
        calc t1 * (B.d * B.u - z * B.lam) + ((m2.val : ℝ) + t2) * (B.a * B.d) +
              (J i : ℝ) * B.d - z * s - z * (i.val : ℝ) * B.lam
            ≤ B.w + (((M : ℝ) - (J i : ℝ)) * (B.a * B.d) + (J i : ℝ) * B.d) - z * s - z * (i.val : ℝ) * B.lam := by
              linarith only [ht1w, hm2ad]
          _ = ((M : ℝ) * B.a * B.d + B.w - z * s) + ((J i : ℝ) * B.q * B.d - z * (i.val : ℝ) * B.lam) := by
              rw [hJq]; ring
          _ ≤ (χ - (Y0 : ℝ)) + 0 := add_le_add hη0' hJ_le_Z
          _ = χ - (Y0 : ℝ) := add_zero _
      have hident : B.d * ytil - z * (x 0 + T * ytil) = x 1 - (Y0 : ℝ) - z * x 0 := by
        change (1 + z * T) * (x 1 - (Y0 : ℝ)) - z * (x 0 + T * (x 1 - (Y0 : ℝ))) = x 1 - (Y0 : ℝ) - z * x 0
        ring
      linarith only [hcomb, hident]
    have hbent : x 0 + B.T' * ytil ≤ s + (P : ℝ) + B.c0 := by
      have hi_lt_Z : (i.val : ℝ) < ((J i : ℝ) + 1) * B.Z := by
        have hlt := Nat.lt_floor_add_one ((i.val : ℝ) / B.Z)
        change (i.val : ℝ) / B.Z < (J i : ℝ) + 1 at hlt
        exact (div_lt_iff₀ hZ_pos).mp hlt
      have hilam : (i.val : ℝ) * (B.lam - 1) ≤ ((J i : ℝ) + 1) * B.κ := by
        have h1 : (i.val : ℝ) * (B.lam - 1) ≤ (((J i : ℝ) + 1) * B.Z) * (B.lam - 1) :=
          mul_le_mul_of_nonneg_right hi_lt_Z.le (sub_nonneg.mpr hlam_gt1.le)
        have h2 : (((J i : ℝ) + 1) * B.Z) * (B.lam - 1) = ((J i : ℝ) + 1) * B.κ := by
          rw [hκ_def]; ring
        linarith only [h1, h2]
      have hrew : x 0 + B.T' * ytil = (x 0 + T * ytil) - B.κ * ytil := by
        change x 0 + (T - B.κ) * ytil = (x 0 + T * ytil) - B.κ * ytil; ring
      rw [hrew, hξ_eq]
      have hi1 : (i.val : ℝ) + 1 ≤ (P : ℝ) := by exact_mod_cast i.isLt
      have hsplit : s + ((i.val : ℝ) + t1) * B.lam =
          s + (i.val : ℝ) + t1 + (i.val : ℝ) * (B.lam - 1) + t1 * (B.lam - 1) := by ring
      have hc0_eq : B.c0 = T + (B.lam - 1) + B.κ := rfl
      rw [hsplit, hc0_eq]
      have h1 : t1 * (B.lam - 1) ≤ B.lam - 1 := mul_le_of_le_one_left (by linarith only [hlam_gt1]) ht1.2
      have h2 : (J i : ℝ) * B.κ ≤ B.κ * ytil := by
        rw [mul_comm (J i : ℝ) B.κ]; exact mul_le_mul_of_nonneg_left hytil_ge_J hκ_pos.le
      linarith only [hi1, ht1.2, hT0, hilam, h1, h2]
    exact ⟨by dsimp only [ytil] at hytil_ge_J; linarith [Nat.cast_nonneg (α := ℝ) (J i)],
      hroof, hξ_ge, hbent, fun _ => hξ_le_Plam⟩
  -- Upper `0°` rows
  let rowSq : (j : Fin M) → Fin (P - pRow j) → UnitSquare := fun j k =>
    mkSquareCorner
      (s + (pRow j : ℝ) * B.lam - (j.val : ℝ) * T + (k.val : ℝ))
      ((Y0 : ℝ) + (j.val : ℝ))
      1 0
  have hRow_in : ∀ (j : Fin M) (k : Fin (P - pRow j)), (rowSq j k).closedRegion ⊆ Ω := fun j k x hx => by
    rcases (mem_closedRegion_mkSquareCorner_iff _ _ _ _ (by norm_num) _).mp hx with
      ⟨t1, t2, ht1, ht2, hx0, hx1⟩
    simp only [mul_one, mul_zero, sub_zero, add_zero] at hx0 hx1
    let ytil : ℝ := x 1 - (Y0 : ℝ)
    have hytil_eq : ytil = (j.val : ℝ) + t2 := by dsimp only [ytil]; rw [hx1]; ring
    have hp_lt_P : pRow j < P := by have := k.isLt; omega
    have hp_eq : pRow j = Nat.ceil (((j.val : ℝ) + 1) * B.Z) := by
      dsimp only [pRow] at hp_lt_P ⊢; exact min_eq_right (by omega)
    have hj_lt_Jsplit : j.val < J_split := by
      dsimp only [J_split]
      have hceil_le : Nat.ceil (((j.val : ℝ) + 1) * B.Z) ≤ P - 1 := by omega
      have hle_R : ((j.val : ℝ) + 1) * B.Z ≤ (P : ℝ) - 1 := by
        have h1 : ((j.val : ℝ) + 1) * B.Z ≤ (Nat.ceil (((j.val : ℝ) + 1) * B.Z) : ℝ) := Nat.le_ceil _
        have h2 : (Nat.ceil (((j.val : ℝ) + 1) * B.Z) : ℝ) ≤ (P : ℝ) - 1 := by
          have : (Nat.ceil (((j.val : ℝ) + 1) * B.Z) : ℝ) ≤ ((P - 1 : ℕ) : ℝ) := by exact_mod_cast hceil_le
          rwa [Nat.cast_sub hP1, Nat.cast_one] at this
        linarith
      have hdiv : (j.val : ℝ) + 1 ≤ ((P : ℝ) - 1) / B.Z := (le_div_iff₀ hZ_pos).mpr hle_R
      have hfl : j.val + 1 ≤ Nat.floor (((P : ℝ) - 1) / B.Z) :=
        Nat.le_floor (by push_cast; exact hdiv)
      omega
    have hξ_ge : s ≤ x 0 + T * ytil := by
      rw [hx0, hytil_eq]
      have hnn1 : (0 : ℝ) ≤ (pRow j : ℝ) * B.lam := mul_nonneg (Nat.cast_nonneg _) hlam_pos.le
      have hnn2 : (0 : ℝ) ≤ (k.val : ℝ) := Nat.cast_nonneg _
      have hnn3 : 0 ≤ T * t2 := mul_nonneg hT0.le ht2.1
      linarith [ht1.1]
    have hroof : x 1 ≤ χ + z * x 0 := by
      have hp_ge_Z : ((j.val : ℝ) + 1) * B.Z ≤ (pRow j : ℝ) := by
        rw [hp_eq]; exact Nat.le_ceil _
      have hzp : ((j.val : ℝ) + 1) * (B.q * B.d) ≤ z * (pRow j : ℝ) * B.lam := by
        have h1 : ((j.val : ℝ) + 1) * (z * B.Z) ≤ z * (pRow j : ℝ) := by
          have := mul_le_mul_of_nonneg_left hp_ge_Z hz0.le; linarith
        rw [← hqad] at h1
        have h2 : ((j.val : ℝ) + 1) * (B.q * B.a * B.d) * B.lam ≤ z * (pRow j : ℝ) * B.lam :=
          mul_le_mul_of_nonneg_right h1 hlam_pos.le
        have h3 : ((j.val : ℝ) + 1) * (B.q * B.a * B.d) * B.lam = ((j.val : ℝ) + 1) * (B.q * B.d) := by
          calc ((j.val : ℝ) + 1) * (B.q * B.a * B.d) * B.lam =
              ((j.val : ℝ) + 1) * (B.q * B.d) * (B.a * B.lam) := by ring
            _ = ((j.val : ℝ) + 1) * (B.q * B.d) := by rw [halam, mul_one]
        linarith
      have hj1_le_M : (j.val : ℝ) + 1 ≤ (M : ℝ) := by exact_mod_cast j.isLt
      have hx0_ge : s + (pRow j : ℝ) * B.lam - (j.val : ℝ) * T ≤ x 0 := by
        rw [hx0]; have : (0 : ℝ) ≤ (k.val : ℝ) := Nat.cast_nonneg _; linarith [ht1.1]
      have hzx0 : (χ - (Y0 : ℝ)) + z * (s + (pRow j : ℝ) * B.lam - (j.val : ℝ) * T) ≥ (j.val : ℝ) + 1 := by
        have h1 : (M : ℝ) * B.a * B.d + ((j.val : ℝ) + 1) * (B.q * B.d) ≥ ((j.val : ℝ) + 1) * B.d := by
          have hma : ((j.val : ℝ) + 1) * (B.a * B.d) ≤ (M : ℝ) * (B.a * B.d) :=
            mul_le_mul_of_nonneg_right hj1_le_M (mul_nonneg ha_pos.le hd_pos.le)
          have hsum : ((j.val : ℝ) + 1) * (B.a * B.d) + ((j.val : ℝ) + 1) * (B.q * B.d) = ((j.val : ℝ) + 1) * B.d := by
            have hq1 : B.q = 1 - B.a := by linarith only [haq]
            rw [hq1]; ring
          linarith only [hma, hsum]
        have h2 : ((j.val : ℝ) + 1) * B.d - (j.val : ℝ) * z * T = (j.val : ℝ) + 1 + z * T := by
          change ((j.val : ℝ) + 1) * (1 + z * T) - (j.val : ℝ) * z * T = (j.val : ℝ) + 1 + z * T; ring
        have hzt_nn : 0 ≤ z * T := mul_nonneg hz0.le hT0.le
        have hexp : z * (s + (pRow j : ℝ) * B.lam - (j.val : ℝ) * T) =
            z * s + z * (pRow j : ℝ) * B.lam - (j.val : ℝ) * z * T := by ring
        have hη0' : (M : ℝ) * B.a * B.d + B.w ≤ (χ - (Y0 : ℝ)) + z * s := by
          have h := hη0; change 0 ≤ (χ - (Y0 : ℝ)) + z * s - (M : ℝ) * B.a * B.d - B.w at h
          linarith only [h]
        rw [hexp]; linarith only [h1, h2, hzt_nn, hη0', hw_nn, hzp]
      have hzx_mono : z * (s + (pRow j : ℝ) * B.lam - (j.val : ℝ) * T) ≤ z * x 0 :=
        mul_le_mul_of_nonneg_left hx0_ge hz0.le
      linarith only [hzx0, hzx_mono, hx1, ht2.2]
    have hbent : x 0 + B.T' * ytil ≤ s + (P : ℝ) + B.c0 := by
      have hk1 : (k.val : ℝ) + 1 ≤ (P : ℝ) - (pRow j : ℝ) := by
        have hklt : k.val + 1 ≤ P - pRow j := k.isLt
        have : (k.val : ℝ) + 1 ≤ ((P - pRow j : ℕ) : ℝ) := by exact_mod_cast hklt
        rwa [Nat.cast_sub hp_lt_P.le] at this
      have hp_lt_Z1 : (pRow j : ℝ) < ((j.val : ℝ) + 1) * B.Z + 1 := by
        rw [hp_eq]; exact Nat.ceil_lt_add_one (mul_nonneg (by positivity) hZ_pos.le)
      have hplam : (pRow j : ℝ) * (B.lam - 1) ≤ ((j.val : ℝ) + 1) * B.κ + (B.lam - 1) := by
        have h1 : (pRow j : ℝ) * (B.lam - 1) ≤ (((j.val : ℝ) + 1) * B.Z + 1) * (B.lam - 1) :=
          mul_le_mul_of_nonneg_right hp_lt_Z1.le (by linarith only [hlam_gt1])
        have h2 : (((j.val : ℝ) + 1) * B.Z + 1) * (B.lam - 1) = ((j.val : ℝ) + 1) * B.κ + (B.lam - 1) := by
          rw [hκ_def]; ring
        linarith only [h1, h2]
      have hx0_le : x 0 ≤ s + (P : ℝ) + (pRow j : ℝ) * (B.lam - 1) - (j.val : ℝ) * T := by
        rw [hx0]; linarith only [hk1, ht1.2]
      have hTy : B.T' * ytil - (j.val : ℝ) * T ≤ T - B.κ * (j.val : ℝ) := by
        rw [hytil_eq]; change (T - B.κ) * ((j.val : ℝ) + t2) - (j.val : ℝ) * T ≤ T - B.κ * (j.val : ℝ)
        have h1 : T * t2 ≤ T := mul_le_of_le_one_right hT0.le ht2.2
        have h2 : 0 ≤ B.κ * t2 := mul_nonneg hκ_pos.le ht2.1
        have hexp : (T - B.κ) * ((j.val : ℝ) + t2) - (j.val : ℝ) * T =
            T * t2 - B.κ * (j.val : ℝ) - B.κ * t2 := by ring
        linarith only [h1, h2, hexp]
      have hc0_eq : B.c0 = T + (B.lam - 1) + B.κ := rfl
      rw [hc0_eq]; linarith only [hx0_le, hTy, hplam]
    have hpiece : (J_split : ℝ) < ytil → x 0 + T * ytil ≤ s + (P : ℝ) * B.lam := by
      intro hgt
      have hjeq : (j.val : ℝ) + 1 ≤ (J_split : ℝ) := by exact_mod_cast hj_lt_Jsplit
      linarith only [hgt, hjeq, hytil_eq, ht2.2]
    exact ⟨by linarith only [hx1, ht2.1, Nat.cast_nonneg (α := ℝ) j.val],
      hroof, hξ_ge, hbent, hpiece⟩
  -- Disjointness proofs
  have hDisj_col : ∀ (i1 i2 : Fin P) (m1 : Fin (M - J i1)) (m2 : Fin (M - J i2)),
      (⟨i1, m1⟩ : (i : Fin P) × Fin (M - J i)) ≠ ⟨i2, m2⟩ →
      Disjoint (colSq i1 m1).openRegion (colSq i2 m2).openRegion := fun i1 i2 m1 m2 hne => by
    rw [Set.disjoint_left]; intro x hx1 hx2
    rcases (mem_openRegion_mkSquareCorner_iff _ _ _ _ hcs _).mp hx1 with ⟨t1, t2, ht1, ht2, hx0, hx1'⟩
    rcases (mem_openRegion_mkSquareCorner_iff _ _ _ _ hcs _).mp hx2 with ⟨s1, s2, hs1, hs2, hy0, hy1'⟩
    have hξ1 : x 0 + T * (x 1 - (Y0 : ℝ)) = s + ((i1.val : ℝ) + t1) * B.lam := by
      have h1 : B.a + T * B.u = B.lam := by
        rw [hu_eq]
        calc B.a + T * (T * B.a) = (1 + T ^ 2) * B.a := by ring
          _ = B.lam ^ 2 * B.a := by rw [← hlam_sq]
          _ = B.lam * (B.a * B.lam) := by ring
          _ = B.lam := by rw [halam, mul_one]
      have h2 : -B.u + T * B.a = 0 := by rw [hu_eq]; ring
      calc x 0 + T * (x 1 - (Y0 : ℝ))
          = s + (i1.val : ℝ) * B.lam + t1 * (B.a + T * B.u) + ((m1.val : ℝ) + t2) * (-B.u + T * B.a) := by
            rw [hx0, hx1']; ring
        _ = s + ((i1.val : ℝ) + t1) * B.lam := by rw [h1, h2]; ring
    have hξ2 : x 0 + T * (x 1 - (Y0 : ℝ)) = s + ((i2.val : ℝ) + s1) * B.lam := by
      have h1 : B.a + T * B.u = B.lam := by
        rw [hu_eq]
        calc B.a + T * (T * B.a) = (1 + T ^ 2) * B.a := by ring
          _ = B.lam ^ 2 * B.a := by rw [← hlam_sq]
          _ = B.lam * (B.a * B.lam) := by ring
          _ = B.lam := by rw [halam, mul_one]
      have h2 : -B.u + T * B.a = 0 := by rw [hu_eq]; ring
      calc x 0 + T * (x 1 - (Y0 : ℝ))
          = s + (i2.val : ℝ) * B.lam + s1 * (B.a + T * B.u) + ((m2.val : ℝ) + s2) * (-B.u + T * B.a) := by
            rw [hy0, hy1']; ring
        _ = s + ((i2.val : ℝ) + s1) * B.lam := by rw [h1, h2]; ring
    by_cases hi : i1 = i2
    · subst hi
      have hm_ne : m1.val ≠ m2.val := fun hv => hne (by congr 1; exact Fin.ext hv)
      have hp1 : -B.u * (x 0 - (s + (i1.val : ℝ) * B.lam - T * (J i1 : ℝ))) +
          B.a * (x 1 - ((Y0 : ℝ) + (J i1 : ℝ))) = (m1.val : ℝ) + t2 := by
        rw [hx0, hx1']
        calc -B.u * (s + (i1.val : ℝ) * B.lam - T * (J i1 : ℝ) - (m1.val : ℝ) * B.u + t1 * B.a - t2 * B.u -
                (s + (i1.val : ℝ) * B.lam - T * (J i1 : ℝ))) +
              B.a * ((Y0 : ℝ) + (J i1 : ℝ) + (m1.val : ℝ) * B.a + t1 * B.u + t2 * B.a -
                ((Y0 : ℝ) + (J i1 : ℝ)))
            = ((m1.val : ℝ) + t2) * (B.a ^ 2 + B.u ^ 2) := by ring
          _ = (m1.val : ℝ) + t2 := by rw [hcs, mul_one]
      have hp2 : -B.u * (x 0 - (s + (i1.val : ℝ) * B.lam - T * (J i1 : ℝ))) +
          B.a * (x 1 - ((Y0 : ℝ) + (J i1 : ℝ))) = (m2.val : ℝ) + s2 := by
        rw [hy0, hy1']
        calc -B.u * (s + (i1.val : ℝ) * B.lam - T * (J i1 : ℝ) - (m2.val : ℝ) * B.u + s1 * B.a - s2 * B.u -
                (s + (i1.val : ℝ) * B.lam - T * (J i1 : ℝ))) +
              B.a * ((Y0 : ℝ) + (J i1 : ℝ) + (m2.val : ℝ) * B.a + s1 * B.u + s2 * B.a -
                ((Y0 : ℝ) + (J i1 : ℝ)))
            = ((m2.val : ℝ) + s2) * (B.a ^ 2 + B.u ^ 2) := by ring
          _ = (m2.val : ℝ) + s2 := by rw [hcs, mul_one]
      rcases lt_or_gt_of_ne hm_ne with hlt | hgt
      · have : (m1.val : ℝ) + 1 ≤ (m2.val : ℝ) := by exact_mod_cast hlt
        linarith
      · have : (m2.val : ℝ) + 1 ≤ (m1.val : ℝ) := by exact_mod_cast hgt
        linarith
    · have hval : i1.val ≠ i2.val := fun hv => hi (Fin.ext hv)
      have heq : (i1.val : ℝ) + t1 = (i2.val : ℝ) + s1 := by
        have hmul : ((i1.val : ℝ) + t1) * B.lam = ((i2.val : ℝ) + s1) * B.lam := by linarith
        exact mul_right_cancel₀ hlam_pos.ne' hmul
      rcases lt_or_gt_of_ne hval with hlt | hgt
      · have : (i1.val : ℝ) + 1 ≤ (i2.val : ℝ) := by exact_mod_cast hlt
        linarith
      · have : (i2.val : ℝ) + 1 ≤ (i1.val : ℝ) := by exact_mod_cast hgt
        linarith
  have hDisj_row : ∀ (j1 j2 : Fin M) (k1 : Fin (P - pRow j1)) (k2 : Fin (P - pRow j2)),
      (⟨j1, k1⟩ : (j : Fin M) × Fin (P - pRow j)) ≠ ⟨j2, k2⟩ →
      Disjoint (rowSq j1 k1).openRegion (rowSq j2 k2).openRegion := fun j1 j2 k1 k2 hne => by
    rw [Set.disjoint_left]; intro x hx1 hx2
    rcases (mem_openRegion_mkSquareCorner_iff _ _ _ _ (by norm_num) _).mp hx1 with
      ⟨t1, t2, ht1, ht2, hx0, hx1'⟩
    rcases (mem_openRegion_mkSquareCorner_iff _ _ _ _ (by norm_num) _).mp hx2 with
      ⟨s1, s2, hs1, hs2, hy0, hy1'⟩
    simp only [mul_one, mul_zero, sub_zero, add_zero] at hx0 hx1' hy0 hy1'
    by_cases hj : j1 = j2
    · subst hj
      have hk_ne : k1.val ≠ k2.val := fun hv => hne (by congr 1; exact Fin.ext hv)
      rcases lt_or_gt_of_ne hk_ne with hlt | hgt
      · have : (k1.val : ℝ) + 1 ≤ (k2.val : ℝ) := by exact_mod_cast hlt
        linarith
      · have : (k2.val : ℝ) + 1 ≤ (k1.val : ℝ) := by exact_mod_cast hgt
        linarith
    · have hval : j1.val ≠ j2.val := fun hv => hj (Fin.ext hv)
      rcases lt_or_gt_of_ne hval with hlt | hgt
      · have : (j1.val : ℝ) + 1 ≤ (j2.val : ℝ) := by exact_mod_cast hlt
        linarith
      · have : (j2.val : ℝ) + 1 ≤ (j1.val : ℝ) := by exact_mod_cast hgt
        linarith
  have hDisj_col_row : ∀ (i : Fin P) (m2 : Fin (M - J i)) (j : Fin M) (k : Fin (P - pRow j)),
      Disjoint (colSq i m2).openRegion (rowSq j k).openRegion := fun i m2 j k => by
    rw [Set.disjoint_left]; intro x hx1 hx2
    rcases (mem_openRegion_mkSquareCorner_iff _ _ _ _ hcs _).mp hx1 with
      ⟨t1, t2, ht1, ht2, hx0, hx1'⟩
    rcases (mem_openRegion_mkSquareCorner_iff _ _ _ _ (by norm_num) _).mp hx2 with
      ⟨s1, s2, hs1, hs2, hy0, hy1'⟩
    simp only [mul_one, mul_zero, sub_zero, add_zero] at hy0 hy1'
    by_cases hip : i.val < pRow j
    · have hξ_col : x 0 + T * (x 1 - (Y0 : ℝ)) < s + (pRow j : ℝ) * B.lam := by
        have hξ_eq : x 0 + T * (x 1 - (Y0 : ℝ)) = s + ((i.val : ℝ) + t1) * B.lam := by
          have h1 : B.a + T * B.u = B.lam := by
            rw [hu_eq]
            calc B.a + T * (T * B.a) = (1 + T ^ 2) * B.a := by ring
              _ = B.lam ^ 2 * B.a := by rw [← hlam_sq]
              _ = B.lam * (B.a * B.lam) := by ring
              _ = B.lam := by rw [halam, mul_one]
          have h2 : -B.u + T * B.a = 0 := by rw [hu_eq]; ring
          calc x 0 + T * (x 1 - (Y0 : ℝ))
              = s + (i.val : ℝ) * B.lam + t1 * (B.a + T * B.u) + ((m2.val : ℝ) + t2) * (-B.u + T * B.a) := by
                rw [hx0, hx1']; ring
            _ = s + ((i.val : ℝ) + t1) * B.lam := by rw [h1, h2]; ring
        rw [hξ_eq]
        have hi1 : (i.val : ℝ) + 1 ≤ (pRow j : ℝ) := by exact_mod_cast hip
        have hmul : ((i.val : ℝ) + t1) * B.lam < (pRow j : ℝ) * B.lam :=
          mul_lt_mul_of_pos_right (by linarith only [hi1, ht1.2]) hlam_pos
        linarith only [hmul]
      have hξ_row : s + (pRow j : ℝ) * B.lam < x 0 + T * (x 1 - (Y0 : ℝ)) := by
        rw [hy0, hy1']
        have hk_nn : (0 : ℝ) ≤ (k.val : ℝ) := Nat.cast_nonneg _
        have hTpos : 0 < T * s2 := mul_pos hT0 hs2.1
        linarith only [hk_nn, hs1.1, hTpos]
      linarith only [hξ_col, hξ_row]
    · push Not at hip
      have hj_lt_J : j.val < J i := by
        have := hiff i j; omega
      have hcol_y : (Y0 : ℝ) + (J i : ℝ) < x 1 := by
        rw [hx1']
        have h1 : 0 < t1 * B.u := mul_pos ht1.1 hu_pos
        have h2 : 0 ≤ ((m2.val : ℝ) + t2) * B.a := mul_nonneg (add_nonneg (Nat.cast_nonneg _) ht2.1.le) ha_pos.le
        linarith only [h1, h2]
      have hrow_y : x 1 < (Y0 : ℝ) + (j.val : ℝ) + 1 := by rw [hy1']; linarith [hs2.2]
      have hj1_le_J : (j.val : ℝ) + 1 ≤ (J i : ℝ) := by exact_mod_cast hj_lt_J
      linarith
  -- Assemble the `M * P` squares via `Fintype.equivFinOfCardEq`
  let colCard := ∑ i : Fin P, (M - J i)
  let rowCard := ∑ j : Fin M, (P - pRow j)
  let eCol : Fin colCard ≃ (i : Fin P) × Fin (M - J i) :=
    (Fintype.equivFinOfCardEq (by simp [colCard])).symm
  let eRow : Fin rowCard ≃ (j : Fin M) × Fin (P - pRow j) :=
    (Fintype.equivFinOfCardEq (by simp [rowCard])).symm
  let Pcol : RegionPacking Ω :=
    { card := colCard
      squares := fun idx => colSq (eCol idx).1 (eCol idx).2
      hIn := fun idx => hCol_in _ _
      hDisj := fun a b hab => hDisj_col _ _ _ _ (fun h => hab (eCol.injective h)) }
  let Prow : RegionPacking Ω :=
    { card := rowCard
      squares := fun idx => rowSq (eRow idx).1 (eRow idx).2
      hIn := fun idx => hRow_in _ _
      hDisj := fun a b hab => hDisj_row _ _ _ _ (fun h => hab (eRow.injective h)) }
  let Ptot := Pcol.append Prow (subset_refl Ω) (subset_refl Ω)
    (fun a b => hDisj_col_row (eCol a).1 (eCol a).2 (eRow b).1 (eRow b).2)
  refine ⟨Ptot, ?_⟩
  change colCard + rowCard = M * P
  exact hcount

/-- Full bent-cut block exact area-deficit identity and bound `≤ 80 * (1 / T + T / z)`. -/
theorem bentCutBlock_full_area_deficit_le {T z _s η : ℝ} (hT0 : 0 < T) (hT1 : T ≤ 1 / 4)
    (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) (hzT : z ≤ T)
    (M P : ℕ)
    (hT'_ge : T / 2 ≤ (mkBentCutParams hT0 hT1 hz0 hz1).T')
    (hM_le : (M : ℝ) ≤ 4 / (mkBentCutParams hT0 hT1 hz0 hz1).q)
    (hη0 : 0 ≤ η) (hη_le : η ≤ 2 * (mkBentCutParams hT0 hT1 hz0 hz1).q * (mkBentCutParams hT0 hT1 hz0 hz1).d)
    (hP_abs : |(P : ℝ) - (M : ℝ) * (mkBentCutParams hT0 hT1 hz0 hz1).Z| ≤ 1) :
    let B := mkBentCutParams hT0 hT1 hz0 hz1
    let eR : ℝ := z * ((P : ℝ) - (M : ℝ) * B.Z) + B.w + η + z * B.c0
    let Ω_area : ℝ := (M : ℝ) * ((P : ℝ) + B.c0) + (1 / 2 : ℝ) * B.κ * (M : ℝ) ^ 2 -
        ((M : ℝ) * B.q * B.d - B.w - η) ^ 2 / (2 * z * B.d) + eR ^ 2 / (2 * z * B.d')
    Ω_area - (M : ℝ) * (P : ℝ) =
      (M : ℝ) * B.c0 + ((M : ℝ) * B.q / z) * (B.w + η) - (B.w + η) ^ 2 / (2 * z * B.d) +
        eR ^ 2 / (2 * z * B.d') ∧
    Ω_area - (M : ℝ) * (P : ℝ) ≤ 80 * (1 / T + T / z) := by
  intro B eR Ω_area
  have hid := bentCutParams_identities hT0 hT1 hz0 hz1
  have hlam_le := hid.1.2.1
  have hq_lo := hid.2.2.1.1
  have hq_hi := hid.2.2.1.2
  have hd_ge1 := hid.2.2.2.1.1
  have hd_le := hid.2.2.2.1.2.1
  have hw_nn := hid.2.2.2.1.2.2.1
  have hw_le := hid.2.2.2.1.2.2.2
  have hκ_eq := hid.2.2.2.2.2.1
  have hq_pos : 0 < B.q := by nlinarith
  have hd_pos : 0 < B.d := by linarith
  have hd'_ge1 : 1 ≤ B.d' := by
    change 1 ≤ 1 + z * B.T'; nlinarith
  have hκ_le : B.κ ≤ T / 2 := by
    have : B.T' = T - B.κ := rfl; linarith
  have hid_eq : Ω_area - (M : ℝ) * (P : ℝ) =
      (M : ℝ) * B.c0 + ((M : ℝ) * B.q / z) * (B.w + η) - (B.w + η) ^ 2 / (2 * z * B.d) +
        eR ^ 2 / (2 * z * B.d') := by
    dsimp only [Ω_area]
    rw [hκ_eq]
    field_simp [hz0.ne', hd_pos.ne']
    ring
  refine ⟨hid_eq, ?_⟩
  rw [hid_eq]
  have hc0_le : B.c0 ≤ 2 * T := by
    change T + (B.lam - 1) + B.κ ≤ 2 * T
    nlinarith [hlam_le, hκ_le]
  have hMc0 : (M : ℝ) * B.c0 ≤ 20 / T := by
    have hM_le_T : (M : ℝ) ≤ 10 / T ^ 2 := by
      have h1 : 4 / B.q ≤ 4 / ((2 / 5 : ℝ) * T ^ 2) :=
        div_le_div_of_nonneg_left (by norm_num) (by positivity) hq_lo
      have h2 : 4 / ((2 / 5 : ℝ) * T ^ 2) = 10 / T ^ 2 := by field_simp [hT0.ne']; ring
      linarith
    have h1 : (M : ℝ) * B.c0 ≤ (10 / T ^ 2) * (2 * T) :=
      mul_le_mul hM_le_T hc0_le (by change 0 ≤ T + (B.lam - 1) + B.κ; linarith [hid.1.1, show 0 ≤ B.κ by rw [hκ_eq]; positivity]) (by positivity)
    have h2 : (10 / T ^ 2) * (2 * T) = 20 / T := by field_simp [hT0.ne']; ring
    linarith
  have hMq : (M : ℝ) * B.q ≤ 4 := (le_div_iff₀ hq_pos).mp hM_le
  have hη_le_T : η ≤ T := by nlinarith [hq_hi, hd_le]
  have hwη_le : B.w + η ≤ 2 * T := by linarith
  have hterm2 : ((M : ℝ) * B.q / z) * (B.w + η) ≤ 8 * (T / z) := by
    have h1 : (M : ℝ) * B.q / z ≤ 4 / z := div_le_div_of_nonneg_right hMq hz0.le
    have h2 : ((M : ℝ) * B.q / z) * (B.w + η) ≤ (4 / z) * (2 * T) :=
      mul_le_mul h1 hwη_le (by linarith) (by positivity)
    have h3 : (4 / z) * (2 * T) = 8 * (T / z) := by ring
    linarith
  have hterm3_nn : 0 ≤ (B.w + η) ^ 2 / (2 * z * B.d) := by positivity
  have heR_abs : |eR| ≤ 5 * T := by
    dsimp only [eR]
    have h1 : |z * ((P : ℝ) - (M : ℝ) * B.Z)| ≤ z := by
      rw [abs_mul, abs_of_pos hz0]; nlinarith
    have h2 : |B.w + η + z * B.c0| ≤ 3 * T := by
      have hκ_nn : 0 ≤ B.κ := by rw [hκ_eq]; positivity
      rw [abs_of_nonneg (by change 0 ≤ B.w + η + z * (T + (B.lam - 1) + B.κ); nlinarith [hid.1.1])]
      nlinarith [hc0_le]
    have htri := abs_add_le (z * ((P : ℝ) - (M : ℝ) * B.Z)) (B.w + η + z * B.c0)
    have heq : z * ((P : ℝ) - (M : ℝ) * B.Z) + B.w + η + z * B.c0 =
        z * ((P : ℝ) - (M : ℝ) * B.Z) + (B.w + η + z * B.c0) := by ring
    rw [heq]; linarith
  have hterm4 : eR ^ 2 / (2 * z * B.d') ≤ 13 * (T / z) := by
    have heR2 : eR ^ 2 ≤ 25 * T ^ 2 := by
      rw [← sq_abs]; nlinarith [sq_nonneg (|eR| - 5 * T), abs_nonneg eR]
    have hden : 2 * z ≤ 2 * z * B.d' := by nlinarith
    calc eR ^ 2 / (2 * z * B.d') ≤ (25 * T ^ 2) / (2 * z) :=
          div_le_div₀ (by positivity) heR2 (by positivity) hden
      _ ≤ (25 * T) / (2 * z) := by
          have : T ^ 2 ≤ T := by nlinarith
          exact div_le_div_of_nonneg_right (by nlinarith) (by positivity)
      _ = (25 / 2 : ℝ) * (T / z) := by ring
      _ ≤ 13 * (T / z) := by linarith [show (0 : ℝ) ≤ T / z by positivity]
  have hpos1 : 0 ≤ 1 / T := by positivity
  have hpos2 : 0 ≤ T / z := by positivity
  have h20 : 20 / T = 20 * (1 / T) := by ring
  linarith

/-- Partial terminal bent-cut block area-deficit bound `≤ 80 * (1 / T + T / z)`. -/
theorem bentCutBlock_partial_area_deficit_le {T z η : ℝ} (hT0 : 0 < T) (hT1 : T ≤ 1 / 4)
    (hz0 : 0 < z) (hz1 : z ≤ 1 / 4) (hzT : z ≤ T)
    (M P : ℕ) (hP1 : 1 ≤ P)
    (hT'_ge : T / 2 ≤ (mkBentCutParams hT0 hT1 hz0 hz1).T')
    (hM_le : (M : ℝ) ≤ 4 / (mkBentCutParams hT0 hT1 hz0 hz1).q)
    (hPZ : (P : ℝ) ≤ (M : ℝ) * (mkBentCutParams hT0 hT1 hz0 hz1).Z)
    (hη0 : 0 ≤ η) (hη_le : η ≤ 2 * (mkBentCutParams hT0 hT1 hz0 hz1).q * (mkBentCutParams hT0 hT1 hz0 hz1).d) :
    let B := mkBentCutParams hT0 hT1 hz0 hz1
    let J_split : ℕ := Nat.floor (((P : ℝ) - 1) / B.Z)
    (P : ℝ) * B.lam * (B.w + η) / B.d + (J_split : ℝ) * B.c0 +
      (B.κ / (2 * B.Z ^ 2)) * ((P : ℝ) - B.Z * (J_split : ℝ)) ^ 2 + 4 * (T + B.κ) ≤
      80 * (1 / T + T / z) := by
  intro B J_split
  have hid := bentCutParams_identities hT0 hT1 hz0 hz1
  have hlam_gt1 := hid.1.1
  have hlam_le := hid.1.2.1
  have hq_lo := hid.2.2.1.1
  have hq_hi := hid.2.2.1.2
  have hd_ge1 := hid.2.2.2.1.1
  have hd_le := hid.2.2.2.1.2.1
  have hw_nn := hid.2.2.2.1.2.2.1
  have hw_le := hid.2.2.2.1.2.2.2
  have hZ_pos := hid.2.2.2.2.1
  have hκ_eq := hid.2.2.2.2.2.1
  have hquad_id := hid.2.2.2.2.2.2.2.2.2
  have hq_pos : 0 < B.q := by nlinarith
  have hd_pos : 0 < B.d := by linarith
  have hlam_pos : 0 < B.lam := by linarith
  have hκ_le : B.κ ≤ T / 2 := by have : B.T' = T - B.κ := rfl; linarith
  have hκ_nn : 0 ≤ B.κ := by rw [hκ_eq]; positivity
  have hc0_le : B.c0 ≤ 2 * T := by change T + (B.lam - 1) + B.κ ≤ 2 * T; nlinarith
  have hc0_nn : 0 ≤ B.c0 := by change 0 ≤ T + (B.lam - 1) + B.κ; linarith
  have hM_le_T : (M : ℝ) ≤ 10 / T ^ 2 := by
    have h1 : 4 / B.q ≤ 4 / ((2 / 5 : ℝ) * T ^ 2) :=
      div_le_div_of_nonneg_left (by norm_num) (by positivity) hq_lo
    have h2 : 4 / ((2 / 5 : ℝ) * T ^ 2) = 10 / T ^ 2 := by field_simp [hT0.ne']; ring
    linarith
  have hMq : (M : ℝ) * B.q ≤ 4 := (le_div_iff₀ hq_pos).mp hM_le
  have hη_le_T : η ≤ T := by nlinarith [hq_hi, hd_le]
  have ht1 : (P : ℝ) * B.lam * (B.w + η) / B.d ≤ 8 * (T / z) := by
    have hZlam : B.Z * B.lam / B.d = B.q / z := by
      change (B.q * B.d / (z * B.lam)) * B.lam / B.d = B.q / z
      field_simp [hz0.ne', hlam_pos.ne', hd_pos.ne']
    have hPlam : (P : ℝ) * B.lam / B.d ≤ (M : ℝ) * B.q / z := by
      calc (P : ℝ) * B.lam / B.d ≤ ((M : ℝ) * B.Z) * B.lam / B.d := by gcongr
        _ = (M : ℝ) * (B.Z * B.lam / B.d) := by ring
        _ = (M : ℝ) * B.q / z := by rw [hZlam]; ring
    calc (P : ℝ) * B.lam * (B.w + η) / B.d = ((P : ℝ) * B.lam / B.d) * (B.w + η) := by ring
      _ ≤ ((M : ℝ) * B.q / z) * (2 * T) := mul_le_mul hPlam (by linarith) (by linarith) (by positivity)
      _ ≤ (4 / z) * (2 * T) := mul_le_mul_of_nonneg_right (div_le_div_of_nonneg_right hMq hz0.le) (by positivity)
      _ = 8 * (T / z) := by ring
  have hJs_le_M : (J_split : ℝ) ≤ (M : ℝ) := by
    have hP_ge1 : (1 : ℝ) ≤ (P : ℝ) := by exact_mod_cast hP1
    have hfl : (J_split : ℝ) ≤ ((P : ℝ) - 1) / B.Z := Nat.floor_le (div_nonneg (by linarith) hZ_pos.le)
    have hdiv : ((P : ℝ) - 1) / B.Z ≤ (M : ℝ) := (div_le_iff₀ hZ_pos).mpr (by linarith)
    linarith
  have ht2 : (J_split : ℝ) * B.c0 ≤ 20 / T := by
    have h1 : (J_split : ℝ) * B.c0 ≤ (10 / T ^ 2) * (2 * T) :=
      mul_le_mul (hJs_le_M.trans hM_le_T) hc0_le hc0_nn (by positivity)
    have h2 : (10 / T ^ 2) * (2 * T) = 20 / T := by field_simp [hT0.ne']; ring
    linarith
  have ht3 : (B.κ / (2 * B.Z ^ 2)) * ((P : ℝ) - B.Z * (J_split : ℝ)) ^ 2 ≤ 3 * T := by
    have hP_ge1 : (1 : ℝ) ≤ (P : ℝ) := by exact_mod_cast hP1
    have hfl1 : (J_split : ℝ) ≤ ((P : ℝ) - 1) / B.Z := Nat.floor_le (div_nonneg (by linarith) hZ_pos.le)
    have hfl2 : ((P : ℝ) - 1) / B.Z < (J_split : ℝ) + 1 := Nat.lt_floor_add_one _
    have hdiff_nn : 0 ≤ (P : ℝ) - B.Z * (J_split : ℝ) := by
      have := (le_div_iff₀ hZ_pos).mp hfl1; linarith
    have hdiff_le : (P : ℝ) - B.Z * (J_split : ℝ) ≤ B.Z + 1 := by
      have := (div_lt_iff₀ hZ_pos).mp hfl2; linarith
    have hsq : ((P : ℝ) - B.Z * (J_split : ℝ)) ^ 2 ≤ 2 * (B.Z ^ 2 + 1) := by
      have h1 : ((P : ℝ) - B.Z * (J_split : ℝ)) ^ 2 ≤ (B.Z + 1) ^ 2 :=
        pow_le_pow_left₀ hdiff_nn hdiff_le 2
      nlinarith [sq_nonneg (B.Z - 1)]
    have hsplit : (B.κ / (2 * B.Z ^ 2)) * (2 * (B.Z ^ 2 + 1)) = B.κ + B.κ / B.Z ^ 2 := by
      have hZ2 : B.Z ^ 2 ≠ 0 := pow_ne_zero 2 hZ_pos.ne'
      calc (B.κ / (2 * B.Z ^ 2)) * (2 * (B.Z ^ 2 + 1))
          = B.κ * ((B.Z ^ 2 + 1) / B.Z ^ 2) := by ring
        _ = B.κ * (B.Z ^ 2 / B.Z ^ 2 + 1 / B.Z ^ 2) := by rw [add_div]
        _ = B.κ * (1 + 1 / B.Z ^ 2) := by rw [div_self hZ2]
        _ = B.κ + B.κ / B.Z ^ 2 := by ring
    have hlam2_le : B.lam ^ 2 ≤ 2 := by rw [hid.1.2.2]; nlinarith
    have hκZ2 : B.κ / B.Z ^ 2 ≤ 2 * z := by
      rw [← hquad_id]
      calc z * B.lam ^ 2 / B.d ≤ z * 2 / 1 := div_le_div₀ (by positivity) (by nlinarith) one_pos hd_ge1
        _ = 2 * z := by ring
    calc (B.κ / (2 * B.Z ^ 2)) * ((P : ℝ) - B.Z * (J_split : ℝ)) ^ 2
        ≤ (B.κ / (2 * B.Z ^ 2)) * (2 * (B.Z ^ 2 + 1)) :=
          mul_le_mul_of_nonneg_left hsq (by positivity)
      _ = B.κ + B.κ / B.Z ^ 2 := hsplit
      _ ≤ T / 2 + 2 * z := by linarith
      _ ≤ 3 * T := by linarith
  have hT_le_invT : T ≤ 1 / T := by rw [le_div_iff₀ hT0]; nlinarith
  have hTz_nn : 0 ≤ T / z := by positivity
  have hinvT_nn : 0 ≤ 1 / T := by positivity
  have h20 : 20 / T = 20 * (1 / T) := by ring
  linarith

end SquarePacking.UpperBound
