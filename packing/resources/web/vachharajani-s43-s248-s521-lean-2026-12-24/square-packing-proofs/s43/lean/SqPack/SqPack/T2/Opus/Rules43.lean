import SqPack.Cover

/-! # The geometric rules of the search for n = 43 (`m43/runs/R7/ck.cc`), as theorems about `USq`

Unit side 1, box side 7 (the code: tile side `SQ`, integers). This module: R1 and the walls. `SqPack.T2.Opus.Rules43Marks`: marks, chords, cut.

| rule | theorem | lines of `ck.cc` | `PROOF43.md` |
|---|---|---|---|
| separating axis, used by R1 | `separating_normal` | - | 5 |
| R1 (a) pair rule, two bins `u ≠ w` | `pair_rule_ne` | `Arcs::start` 286-301, `Arcs::make` 302-315, `Ban` 157-164 | 5 |
| R1 (b) pair rule, one bin `u = w`, twice `mid` | `pair_rule_same` | the same, the branch `C` | 5 |
| R1 (c) support bound | `lam_le` | `geom` 132-137 (`lam`, `mid`) | 5 |
| R1 (d) filter `coarse` | `coarse_rule`, `coarse_conc` | 271-285 | 5 |
| R1 with the grid, the polygon of the source and the bound of the open ban region | `arcs` | 286-315 | 5 |
| R2 walls | `walls` (with `lam_le`, `d = (1, 0)`: `radiusMin`) | `geom` 136, `start` 259-261 | 4 |
| R2 own mark | `own_mark` | `start` 246-248 | 4 |
| R2 foreign mark | `foreign_mark` | `start` 251-253 | 4 |
| R2 nearest mark | `nearest_mark` | `start` 254-257 | 4 |
| R3 chords | `chord_row`, `chord_column`, `no_seven_rows`, `no_seven_columns` | `geom` 127-131 (`h`), `cap` 344-378, full line 588-595 | 6, 7 |
| R4 cut | `cut_plane`, `remove_open` | `removeOpen` 170-225, `crossing` 86-94 | 5 |

Rounding in the code, read there and NOT proved here; each is on the safe side:
* `mid`, `lam`: floors of numbers `≥ 0`, so the ban region of the code is inside the region of `arcs`;
* `radiusMin`: a floor, so the wall of the code is weaker than `walls`;
* `h[k]`: a floor of the least `halfChord` over the bin, so the code claims fewer chords;
* `crossing`: the hull of the integer points around the exact point holds it, so the polygon that is kept is larger;
* the least value `m` over the vertices and the constants of the own mark and of the nearest mark are exact integers.
The ban region is open: a centre on its border survives in the code and in the theorems (strict tests).

NOT covered: the least value of `halfChord` over a bin; an instance of `Grid` for the 90 degree grid of the code; that `coarse` is called
only where `coarse_conc` applies; that the edges of a convex polygon are enough in `remove_open` (it asks for all pairs of vertices); the
shortlist in doubles and the AVX path of `removeOpen`; the order of the branches, the cover of all cases and the census. -/

set_option linter.style.longLine false
set_option linter.unusedVariables false

noncomputable section

namespace SqPack.T2.Opus.Rules43

open Real

/-! ## 0. Vectors, quarter turns, tiles -/

/-- A vector of the plane (`Pt` in the code). -/
abbrev Vec : Type := ℝ × ℝ

def dot (a b : Vec) : ℝ := a.1 * b.1 + a.2 * b.2
def det (a b : Vec) : ℝ := a.1 * b.2 - a.2 * b.1

/-- Quarter turns; the code writes `a = 0, 1, 2, 3` and the direction index `k + a * B`. -/
inductive Quarter | r0 | r1 | r2 | r3

def turn : Quarter → Vec → Vec
  | .r0, d => d
  | .r1, d => (-d.2, d.1)
  | .r2, d => (-d.1, -d.2)
  | .r3, d => (d.2, -d.1)

def comb (α β : ℝ) (a b : Vec) : Vec := (α * a.1 + β * b.1, α * a.2 + β * b.2)

/-- One side normal of the tile. The four side normals are `turn a (dir S)`. -/
def dir (S : USq) : Vec := (cos S.angle, sin S.angle)
def centre (S : USq) : Vec := (S.x, S.y)

/-- Support function of the centred unit square with side normal `c` (a unit vector) in direction `d`. -/
def supp (c d : Vec) : ℝ := (|dot c d| + |det c d|) / 2

def Normal (S : USq) (n : Vec) : Prop := ∃ a, n = turn a (dir S)

/-- "The turn of the tile lies in the closed bin with end normals `n0`, `n1`": one of its side normals is a combination
of `n0`, `n1` with coefficients `≥ 0`. -/
def InBin (S : USq) (n0 n1 : Vec) : Prop :=
  ∃ a : Quarter, ∃ α β : ℝ, 0 ≤ α ∧ 0 ≤ β ∧ turn a (dir S) = comb α β n0 n1

theorem dir_unit (S : USq) : (dir S).1 ^ 2 + (dir S).2 ^ 2 = 1 := by
  simpa [dir] using Real.cos_sq_add_sin_sq S.angle

theorem turn_unit (a : Quarter) (d : Vec) : (turn a d).1 ^ 2 + (turn a d).2 ^ 2 = d.1 ^ 2 + d.2 ^ 2 := by
  cases a <;> simp only [turn] <;> ring

theorem turn_of_turn (a b : Quarter) (d : Vec) : ∃ e : Quarter, turn b d = turn e (turn a d) := by
  obtain ⟨x, y⟩ := d
  cases a <;> cases b <;> first
    | (refine ⟨.r0, ?_⟩; simp [turn]; done)
    | (refine ⟨.r1, ?_⟩; simp [turn]; done)
    | (refine ⟨.r2, ?_⟩; simp [turn]; done)
    | (refine ⟨.r3, ?_⟩; simp [turn]; done)

theorem supp_comm (c d : Vec) : supp c d = supp d c := by
  have e1 : dot c d = dot d c := by unfold dot; ring
  have e2 : det c d = -det d c := by unfold det; ring
  unfold supp
  rw [e1, e2, abs_neg]

theorem supp_turn (a : Quarter) (c d : Vec) : supp c (turn a d) = supp c d := by
  cases a
  · rfl
  · have e1 : dot c (turn .r1 d) = -det c d := by simp only [turn, dot, det]; ring
    have e2 : det c (turn .r1 d) = dot c d := by simp only [turn, dot, det]; ring
    unfold supp
    rw [e1, e2, abs_neg, add_comm]
  · have e1 : dot c (turn .r2 d) = -dot c d := by simp only [turn, dot]; ring
    have e2 : det c (turn .r2 d) = -det c d := by simp only [turn, det]; ring
    unfold supp
    rw [e1, e2, abs_neg, abs_neg]
  · have e1 : dot c (turn .r3 d) = det c d := by simp only [turn, dot, det]; ring
    have e2 : det c (turn .r3 d) = -dot c d := by simp only [turn, dot, det]; ring
    unfold supp
    rw [e1, e2, abs_neg, add_comm]

theorem supp_turn_left (a : Quarter) (c d : Vec) : supp (turn a c) d = supp c d := by
  rw [supp_comm, supp_turn, supp_comm]

theorem dot_turn_comb (a : Quarter) (α β : ℝ) (p q x : Vec) :
    dot (turn a (comb α β p q)) x = α * dot (turn a p) x + β * dot (turn a q) x := by
  cases a <;> simp only [turn, comb, dot] <;> ring

theorem supp_self {c : Vec} (hc : c.1 ^ 2 + c.2 ^ 2 = 1) : supp c c = 1 / 2 := by
  have e1 : dot c c = 1 := by unfold dot; linear_combination hc
  have e2 : det c c = 0 := by unfold det; ring
  unfold supp
  rw [e1, e2, abs_one, abs_zero]; norm_num

/-- The support of a unit square is at least one half in every unit direction. -/
theorem half_le_supp {c n : Vec} (hc : c.1 ^ 2 + c.2 ^ 2 = 1) (hn : n.1 ^ 2 + n.2 ^ 2 = 1) : 1 / 2 ≤ supp c n := by
  have h : (dot c n) ^ 2 + (det c n) ^ 2 = 1 := by
    have e : (dot c n) ^ 2 + (det c n) ^ 2 = (c.1 ^ 2 + c.2 ^ 2) * (n.1 ^ 2 + n.2 ^ 2) := by unfold dot det; ring
    rw [e, hc, hn, one_mul]
  unfold supp
  have a1 := abs_nonneg (dot c n)
  have a2 := abs_nonneg (det c n)
  have s1 := sq_abs (dot c n)
  have s2 := sq_abs (det c n)
  by_contra! hlt
  have b1 := mul_nonneg a1 (by linarith : (0 : ℝ) ≤ 1 - |dot c n|)
  have b2 := mul_nonneg a2 (by linarith : (0 : ℝ) ≤ 1 - |det c n|)
  nlinarith [b1, b2]

theorem dot_le_one {c m : Vec} (hc : c.1 ^ 2 + c.2 ^ 2 ≤ 1) (hm : m.1 ^ 2 + m.2 ^ 2 ≤ 1) : dot c m ≤ 1 := by
  unfold dot
  nlinarith [sq_nonneg (c.1 - m.1), sq_nonneg (c.2 - m.2)]

/-- The support is linear on a cone of directions that lies on one side of each side normal of the square. -/
theorem supp_lin {e d0 d1 : Vec} {α β : ℝ} (hα : 0 ≤ α) (hβ : 0 ≤ β) (p0 : 0 ≤ dot e d0) (p1 : 0 ≤ dot e d1)
    (q : (0 ≤ det e d0 ∧ 0 ≤ det e d1) ∨ (det e d0 ≤ 0 ∧ det e d1 ≤ 0)) :
    supp e (comb α β d0 d1) = α * supp e d0 + β * supp e d1 := by
  have e1 : dot e (comb α β d0 d1) = α * dot e d0 + β * dot e d1 := by simp only [dot, comb]; ring
  have e2 : det e (comb α β d0 d1) = α * det e d0 + β * det e d1 := by simp only [det, comb]; ring
  have n1 : 0 ≤ α * dot e d0 + β * dot e d1 := add_nonneg (mul_nonneg hα p0) (mul_nonneg hβ p1)
  unfold supp
  rw [e1, e2, abs_of_nonneg n1, abs_of_nonneg p0, abs_of_nonneg p1]
  rcases q with ⟨q0, q1⟩ | ⟨q0, q1⟩
  · rw [abs_of_nonneg q0, abs_of_nonneg q1, abs_of_nonneg (add_nonneg (mul_nonneg hα q0) (mul_nonneg hβ q1))]; ring
  · have m0 := mul_nonneg hα (neg_nonneg.mpr q0)
    have m1 := mul_nonneg hβ (neg_nonneg.mpr q1)
    rw [abs_of_nonpos q0, abs_of_nonpos q1, abs_of_nonpos (by linarith : α * det e d0 + β * det e d1 ≤ 0)]; ring

/-! ## 1. Two disjoint closed unit squares have a separating side normal -/

theorem exists_sign (A : ℝ) : ∃ σ : ℝ, |σ| ≤ 1 ∧ σ * A = |A| := by
  rcases le_total 0 A with h | h
  · exact ⟨1, by norm_num, by rw [one_mul, abs_of_nonneg h]⟩
  · exact ⟨-1, by norm_num, by rw [abs_of_nonpos h]; ring⟩

/-- A corner of the tile that is extreme in direction `d`. -/
theorem exists_top (S : USq) (d : Vec) :
    ∃ p ∈ S.closedSet, d.1 * p 0 + d.2 * p 1 = dot d (centre S) + supp (dir S) d := by
  obtain ⟨σ, hσ, hσA⟩ := exists_sign (dot (dir S) d)
  obtain ⟨τ, hτ, hτB⟩ := exists_sign (det (dir S) d)
  refine ⟨![S.x + σ / 2 * cos S.angle - τ / 2 * sin S.angle, S.y + σ / 2 * sin S.angle + τ / 2 * cos S.angle], ?_, ?_⟩
  · rw [USq.mem_closedSet_iff_exists]
    refine ⟨σ / 2, τ / 2, ?_, ?_, rfl, rfl⟩
    · rw [abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 2)]; linarith
    · rw [abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 2)]; linarith
  · unfold supp
    rw [← hσA, ← hτB]
    change d.1 * (S.x + σ / 2 * cos S.angle - τ / 2 * sin S.angle)
      + d.2 * (S.y + σ / 2 * sin S.angle + τ / 2 * cos S.angle) = _
    simp only [dot, det, dir, centre]
    ring

theorem exists_bottom (S : USq) (d : Vec) :
    ∃ p ∈ S.closedSet, d.1 * p 0 + d.2 * p 1 = dot d (centre S) - supp (dir S) d := by
  obtain ⟨p, hp, h⟩ := exists_top S (turn .r2 d)
  refine ⟨p, hp, ?_⟩
  rw [supp_turn] at h
  simp only [turn, dot, centre] at h ⊢
  linarith

theorem convex_closedSet (S : USq) : Convex ℝ S.closedSet := by
  intro p hp q hq a b ha hb hab
  rw [USq.mem_closedSet] at hp hq ⊢
  have hu : S.u (a • p + b • q) = a * S.u p + b * S.u q := by
    simp only [USq.u, Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    linear_combination (S.x * cos S.angle + S.y * sin S.angle) * hab
  have hv : S.v (a • p + b • q) = a * S.v p + b * S.v q := by
    simp only [USq.v, Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    linear_combination (S.y * cos S.angle - S.x * sin S.angle) * hab
  have key : ∀ y z : ℝ, |y| ≤ 1 / 2 → |z| ≤ 1 / 2 → |a * y + b * z| ≤ 1 / 2 := by
    intro y z hy hz
    rw [abs_le] at hy hz ⊢
    have k1 := mul_le_mul_of_nonneg_left hy.1 ha
    have k2 := mul_le_mul_of_nonneg_left hy.2 ha
    have k3 := mul_le_mul_of_nonneg_left hz.1 hb
    have k4 := mul_le_mul_of_nonneg_left hz.2 hb
    constructor <;> nlinarith [k1, k2, k3, k4]
  rw [hu, hv]
  exact ⟨key _ _ hp.1 hq.1, key _ _ hp.2 hq.2⟩

theorem isCompact_closedSet (S : USq) : IsCompact S.closedSet := by
  have h : S.closedSet = (fun q : ℝ × ℝ => (![S.x + q.1 * cos S.angle - q.2 * sin S.angle,
      S.y + q.1 * sin S.angle + q.2 * cos S.angle] : Plane)) ''
      (Set.Icc (-(1 / 2) : ℝ) (1 / 2) ×ˢ Set.Icc (-(1 / 2) : ℝ) (1 / 2)) := by
    ext p
    rw [USq.mem_closedSet_iff_exists]
    constructor
    · rintro ⟨a, b, ha, hb, h0, h1⟩
      refine ⟨(a, b), ⟨abs_le.mp ha, abs_le.mp hb⟩, ?_⟩
      funext i
      fin_cases i
      · exact h0.symm
      · exact h1.symm
    · rintro ⟨⟨a, b⟩, ⟨ha, hb⟩, rfl⟩
      exact ⟨a, b, abs_le.mpr ha, abs_le.mpr hb, rfl, rfl⟩
  rw [h]
  refine (isCompact_Icc.prod isCompact_Icc).image ?_
  refine continuous_pi fun i => ?_
  fin_cases i
  · change Continuous fun q : ℝ × ℝ => S.x + q.1 * cos S.angle - q.2 * sin S.angle
    fun_prop
  · change Continuous fun q : ℝ × ℝ => S.y + q.1 * sin S.angle + q.2 * cos S.angle
    fun_prop

/-- Some direction separates two disjoint tiles strictly (Hahn - Banach). -/
theorem exists_direction {S T : USq} (h : Disjoint S.closedSet T.closedSet) :
    ∃ d : Vec, supp (dir S) d + supp (dir T) d < dot d (centre S) - dot d (centre T) := by
  obtain ⟨f, u, v, hS, huv, hT⟩ := geometric_hahn_banach_compact_closed (convex_closedSet S)
    (isCompact_closedSet S) (convex_closedSet T) (isCompact_closedSet T).isClosed h
  have hf : ∀ p : Plane, f p = f (Pi.single 0 1) * p 0 + f (Pi.single 1 1) * p 1 := by
    intro p
    have hp : p = p 0 • (Pi.single 0 1 : Fin 2 → ℝ) + p 1 • (Pi.single 1 1 : Fin 2 → ℝ) := by
      funext i
      fin_cases i <;> simp [Pi.single_apply]
    calc f p = f (p 0 • (Pi.single 0 1 : Fin 2 → ℝ) + p 1 • (Pi.single 1 1 : Fin 2 → ℝ)) := congrArg f hp
      _ = _ := by rw [map_add, map_smul, map_smul, smul_eq_mul, smul_eq_mul]; ring
  obtain ⟨p, hpS, hp⟩ := exists_bottom S (-f (Pi.single 0 1), -f (Pi.single 1 1))
  obtain ⟨q, hqT, hq⟩ := exists_top T (-f (Pi.single 0 1), -f (Pi.single 1 1))
  refine ⟨(-f (Pi.single 0 1), -f (Pi.single 1 1)), ?_⟩
  have h1 := hS p hpS
  have h2 := hT q hqT
  rw [hf] at h1 h2
  simp only at hp hq
  linarith

/-- One quadrant: a direction `(A, B)` between two side normals `(1, 0)`, `(0, 1)` of the first tile, one side normal `(C, D)` of
the second tile in the same quadrant. If none of these three normals separates, `(A, B)` does not. -/
theorem quadrant {A B C D X Y : ℝ} (hA : 0 ≤ A) (hB : 0 ≤ B) (hC : 0 ≤ C) (hD : 0 ≤ D) (hu : C ^ 2 + D ^ 2 = 1)
    (h1 : X ≤ (1 + C + D) / 2) (h2 : Y ≤ (1 + C + D) / 2) (h3 : X * C + Y * D ≤ (1 + C + D) / 2) :
    A * X + B * Y ≤ (A + B) / 2 + (A * C + B * D + |A * D - B * C|) / 2 := by
  rcases le_total (B * C) (A * D) with h | h
  · rw [abs_of_nonneg (by linarith : 0 ≤ A * D - B * C)]
    rcases eq_or_lt_of_le hD with h0 | h0
    · obtain rfl : D = 0 := h0.symm
      have hC1 : C = 1 := by
        have h5 : (C - 1) * (C + 1) = 0 := by linear_combination hu
        rcases mul_eq_zero.mp h5 with h6 | h6 <;> linarith
      obtain rfl : C = 1 := hC1
      obtain rfl : B = 0 := by linarith
      have k := mul_le_mul_of_nonneg_left h1 hA
      linarith
    · have k1 := mul_le_mul_of_nonneg_left h1 (by linarith : 0 ≤ A * D - B * C)
      have k3 := mul_le_mul_of_nonneg_left h3 hB
      have e : B * C ^ 2 = B * (1 - D ^ 2) := by rw [← hu]; ring
      have key : D * (A * X + B * Y) ≤ D * ((A + B) / 2 + (A * C + B * D + (A * D - B * C)) / 2) := by
        nlinarith [k1, k3, e]
      exact le_of_mul_le_mul_left key h0
  · rw [abs_of_nonpos (by linarith : A * D - B * C ≤ 0)]
    rcases eq_or_lt_of_le hC with h0 | h0
    · obtain rfl : C = 0 := h0.symm
      have hD1 : D = 1 := by
        have h5 : (D - 1) * (D + 1) = 0 := by linear_combination hu
        rcases mul_eq_zero.mp h5 with h6 | h6 <;> linarith
      obtain rfl : D = 1 := hD1
      obtain rfl : A = 0 := by linarith
      have k := mul_le_mul_of_nonneg_left h2 hB
      linarith
    · have k1 := mul_le_mul_of_nonneg_left h2 (by linarith : 0 ≤ B * C - A * D)
      have k3 := mul_le_mul_of_nonneg_left h3 hA
      have e : A * C ^ 2 = A * (1 - D ^ 2) := by rw [← hu]; ring
      have key : C * (A * X + B * Y) ≤ C * ((A + B) / 2 + (A * C + B * D + -(A * D - B * C)) / 2) := by
        nlinarith [k1, k3, e]
      exact le_of_mul_le_mul_left key h0

theorem octagon_pos {A B C D X Y : ℝ} (hA : 0 ≤ A) (hB : 0 ≤ B) (hu : C ^ 2 + D ^ 2 = 1)
    (h1 : X ≤ (1 + |C| + |D|) / 2) (h2 : Y ≤ (1 + |C| + |D|) / 2) (h3 : |X * C + Y * D| ≤ (1 + |C| + |D|) / 2)
    (h4 : |-(X * D) + Y * C| ≤ (1 + |C| + |D|) / 2) :
    A * X + B * Y ≤ (A + B) / 2 + (|A * C + B * D| + |-(A * D) + B * C|) / 2 := by
  obtain ⟨h3a, h3b⟩ := abs_le.mp h3
  obtain ⟨h4a, h4b⟩ := abs_le.mp h4
  rcases le_total 0 C with hC | hC <;> rcases le_total 0 D with hD | hD
  · rw [abs_of_nonneg hC, abs_of_nonneg hD] at h1 h2 h3b
    have k := quadrant hA hB hC hD hu h1 h2 h3b
    have e1 : |A * C + B * D| = A * C + B * D := abs_of_nonneg (add_nonneg (mul_nonneg hA hC) (mul_nonneg hB hD))
    have e2 : |-(A * D) + B * C| = |A * D - B * C| := abs_eq_abs.mpr (Or.inr (by ring))
    rw [e1, e2]; exact k
  · rw [abs_of_nonneg hC, abs_of_nonpos hD] at h1 h2 h4b
    have hD' : 0 ≤ -D := neg_nonneg.mpr hD
    have k := quadrant (X := X) (Y := Y) hA hB hD' hC (by linear_combination hu) (by linarith) (by linarith) (by linarith)
    have e1 : |A * C + B * D| = |A * C - B * -D| := abs_eq_abs.mpr (Or.inl (by ring))
    have m1 := mul_nonneg hA hD'
    have m2 := mul_nonneg hB hC
    have e2 : |-(A * D) + B * C| = A * -D + B * C := by
      rw [abs_of_nonneg (by linarith : 0 ≤ -(A * D) + B * C)]; ring
    rw [e1, e2]; linarith
  · rw [abs_of_nonpos hC, abs_of_nonneg hD] at h1 h2 h4a
    have hC' : 0 ≤ -C := neg_nonneg.mpr hC
    have k := quadrant (X := X) (Y := Y) hA hB hD hC' (by linear_combination hu) (by linarith) (by linarith) (by linarith)
    have e1 : |A * C + B * D| = |A * -C - B * D| := abs_eq_abs.mpr (Or.inr (by ring))
    have m1 := mul_nonneg hA hD
    have m2 := mul_nonneg hB hC'
    have e2 : |-(A * D) + B * C| = A * D + B * -C := by
      rw [abs_of_nonpos (by linarith : -(A * D) + B * C ≤ 0)]; ring
    rw [e1, e2]; linarith
  · rw [abs_of_nonpos hC, abs_of_nonpos hD] at h1 h2 h3a
    have hC' : 0 ≤ -C := neg_nonneg.mpr hC
    have hD' : 0 ≤ -D := neg_nonneg.mpr hD
    have k := quadrant (X := X) (Y := Y) hA hB hC' hD' (by linear_combination hu) (by linarith) (by linarith) (by linarith)
    have m1 := mul_nonneg hA hC'
    have m2 := mul_nonneg hB hD'
    have e1 : |A * C + B * D| = A * -C + B * -D := by
      rw [abs_of_nonpos (by linarith : A * C + B * D ≤ 0)]; ring
    have e2 : |-(A * D) + B * C| = |A * -D - B * -C| := abs_eq_abs.mpr (Or.inl (by ring))
    rw [e1, e2]; exact k

/-- All directions `(A, B)`. -/
theorem octagon {A B C D X Y : ℝ} (hu : C ^ 2 + D ^ 2 = 1)
    (h1 : |X| ≤ (1 + |C| + |D|) / 2) (h2 : |Y| ≤ (1 + |C| + |D|) / 2) (h3 : |X * C + Y * D| ≤ (1 + |C| + |D|) / 2)
    (h4 : |-(X * D) + Y * C| ≤ (1 + |C| + |D|) / 2) :
    A * X + B * Y ≤ (|A| + |B|) / 2 + (|A * C + B * D| + |-(A * D) + B * C|) / 2 := by
  obtain ⟨h1a, h1b⟩ := abs_le.mp h1
  obtain ⟨h2a, h2b⟩ := abs_le.mp h2
  rcases le_total 0 A with hA | hA <;> rcases le_total 0 B with hB | hB
  · rw [abs_of_nonneg hA, abs_of_nonneg hB]
    exact octagon_pos hA hB hu h1b h2b h3 h4
  · rw [abs_of_nonneg hA, abs_of_nonpos hB]
    have k := octagon_pos (A := A) (B := -B) (C := C) (D := -D) (X := X) (Y := -Y) hA (neg_nonneg.mpr hB)
      (by linear_combination hu) (by rw [abs_neg]; exact h1b) (by rw [abs_neg]; linarith)
      (by rw [abs_neg, show X * C + -Y * -D = X * C + Y * D by ring]; exact h3)
      (by rw [abs_neg D, show -(X * -D) + -Y * C = -(-(X * D) + Y * C) by ring, abs_neg]; exact h4)
    rw [show A * C + -B * -D = A * C + B * D by ring, show -(A * -D) + -B * C = -(-(A * D) + B * C) by ring,
      abs_neg (-(A * D) + B * C)] at k
    linarith
  · rw [abs_of_nonpos hA, abs_of_nonneg hB]
    have k := octagon_pos (A := -A) (B := B) (C := -C) (D := D) (X := -X) (Y := Y) (neg_nonneg.mpr hA) hB
      (by linear_combination hu) (by rw [abs_neg]; linarith) (by rw [abs_neg]; exact h2b)
      (by rw [abs_neg C, show -X * -C + Y * D = X * C + Y * D by ring]; exact h3)
      (by rw [abs_neg C, show -(-X * D) + Y * -C = -(-(X * D) + Y * C) by ring, abs_neg]; exact h4)
    rw [show -A * -C + B * D = A * C + B * D by ring, show -(-A * D) + B * -C = -(-(A * D) + B * C) by ring,
      abs_neg (-(A * D) + B * C)] at k
    linarith
  · rw [abs_of_nonpos hA, abs_of_nonpos hB]
    have k := octagon_pos (A := -A) (B := -B) (C := -C) (D := -D) (X := -X) (Y := -Y) (neg_nonneg.mpr hA)
      (neg_nonneg.mpr hB) (by linear_combination hu) (by rw [abs_neg, abs_neg]; linarith)
      (by rw [abs_neg, abs_neg]; linarith)
      (by rw [abs_neg C, abs_neg D, show -X * -C + -Y * -D = X * C + Y * D by ring]; exact h3)
      (by rw [abs_neg C, abs_neg D, show -(-X * -D) + -Y * -C = -(X * D) + Y * C by ring]; exact h4)
    rw [show -A * -C + -B * -D = A * C + B * D by ring,
      show -(-A * -D) + -B * -C = -(A * D) + B * C by ring] at k
    linarith

/-- **Separating axis.** Two disjoint closed tiles have a side normal `n` of one of them with
`n . (x_S - x_T) >` the sum of the two supports in direction `n` (the support of the owner of `n` is `1/2`). -/
theorem separating_normal {S T : USq} (h : Disjoint S.closedSet T.closedSet) :
    ∃ n : Vec, (Normal S n ∨ Normal T n) ∧
      supp (dir S) n + supp (dir T) n < dot n (centre S) - dot n (centre T) := by
  obtain ⟨d, hd⟩ := exists_direction h
  by_contra! hcon
  have hS := dir_unit S
  have hT := dir_unit T
  have crossed : supp (dir S) (dir T) = (|dot (dir S) (dir T)| + |det (dir S) (dir T)|) / 2 := rfl
  have kS : ∀ a : Quarter, dot (turn a (dir S)) (centre S) - dot (turn a (dir S)) (centre T)
      ≤ (1 + |dot (dir S) (dir T)| + |det (dir S) (dir T)|) / 2 := by
    intro a
    have k := hcon _ (Or.inl ⟨a, rfl⟩)
    rw [supp_turn, supp_turn, supp_self hS, supp_comm (dir T) (dir S), crossed] at k
    linarith
  have kT : ∀ a : Quarter, dot (turn a (dir T)) (centre S) - dot (turn a (dir T)) (centre T)
      ≤ (1 + |dot (dir S) (dir T)| + |det (dir S) (dir T)|) / 2 := by
    intro a
    have k := hcon _ (Or.inr ⟨a, rfl⟩)
    rw [supp_turn, supp_turn, supp_self hT, crossed] at k
    linarith
  generalize hc : dir S = c at *
  generalize he : dir T = e at *
  generalize hx : centre S = x at *
  generalize hz : centre T = z at *
  have key := octagon (A := dot c d) (B := det c d) (C := dot c e) (D := det c e)
    (X := dot c x - dot c z) (Y := det c x - det c z)
    (by
      have i : (dot c e) ^ 2 + (det c e) ^ 2 = (c.1 ^ 2 + c.2 ^ 2) * (e.1 ^ 2 + e.2 ^ 2) := by unfold dot det; ring
      rw [i, hS, hT, one_mul])
    (abs_le.mpr ⟨by have k := kS .r2; simp only [turn, dot] at k ⊢; linarith, by have k := kS .r0; simpa only [turn] using k⟩)
    (abs_le.mpr ⟨by have k := kS .r3; simp only [turn, dot, det] at k ⊢; linarith,
      by have k := kS .r1; simp only [turn, dot, det] at k ⊢; linarith⟩)
    (by
      have i : (dot c x - dot c z) * dot c e + (det c x - det c z) * det c e = dot e x - dot e z := by
        unfold dot det; linear_combination (e.1 * (x.1 - z.1) + e.2 * (x.2 - z.2)) * hS
      rw [i]
      exact abs_le.mpr ⟨by have k := kT .r2; simp only [turn, dot] at k ⊢; linarith, by have k := kT .r0; simpa only [turn] using k⟩)
    (by
      have i : -((dot c x - dot c z) * det c e) + (det c x - det c z) * dot c e = det e x - det e z := by
        unfold dot det; linear_combination (e.1 * (x.2 - z.2) - e.2 * (x.1 - z.1)) * hS
      rw [i]
      exact abs_le.mpr ⟨by have k := kT .r3; simp only [turn, dot, det] at k ⊢; linarith,
        by have k := kT .r1; simp only [turn, dot, det] at k ⊢; linarith⟩)
  have i1 : dot c d * (dot c x - dot c z) + det c d * (det c x - det c z) = dot d x - dot d z := by
    unfold dot det; linear_combination (d.1 * (x.1 - z.1) + d.2 * (x.2 - z.2)) * hS
  have i2 : dot c d * dot c e + det c d * det c e = dot e d := by
    unfold dot det; linear_combination (d.1 * e.1 + d.2 * e.2) * hS
  have i3 : -(dot c d * det c e) + det c d * dot c e = det e d := by
    unfold dot det; linear_combination (e.1 * d.2 - e.2 * d.1) * hS
  rw [i1, i2, i3] at key
  unfold supp at hd
  linarith

/-! ## 2. R1, the pair rule (function `Arcs`) -/

theorem dot_comb_left (γ δ : ℝ) (p q r : Vec) : dot (comb γ δ p q) r = γ * dot p r + δ * dot q r := by
  simp only [dot, comb]; ring

theorem det_comb_left (γ δ : ℝ) (p q r : Vec) : det (comb γ δ p q) r = γ * det p r + δ * det q r := by
  simp only [det, comb]; ring

/-- No side normal in the wedge `turn j (d0, d1)` separates, two different bins: `e` is a side normal of the OTHER tile. -/
theorem axis_ne {e d0 d1 mu x z : Vec} {α β : ℝ} (hα : 0 ≤ α) (hβ : 0 ≤ β)
    (hc : (comb α β d0 d1).1 ^ 2 + (comb α β d0 d1).2 ^ 2 = 1) (hmu : mu.1 ^ 2 + mu.2 ^ 2 ≤ 1) (j : Quarter)
    (lin : supp e (comb α β d0 d1) = α * supp e d0 + β * supp e d1)
    (h0 : dot (turn j d0) x < dot (turn j d0) z + dot d0 mu / 2 + supp e (turn j d0))
    (h1 : dot (turn j d1) x < dot (turn j d1) z + dot d1 mu / 2 + supp e (turn j d1)) :
    dot (turn j (comb α β d0 d1)) x - dot (turn j (comb α β d0 d1)) z ≤ 1 / 2 + supp e (turn j (comb α β d0 d1)) := by
  rw [supp_turn] at h0 h1
  have k0 := mul_le_mul_of_nonneg_left h0.le hα
  have k1 := mul_le_mul_of_nonneg_left h1.le hβ
  have hm := dot_le_one hc.le hmu
  rw [dot_comb_left] at hm
  rw [dot_turn_comb, dot_turn_comb, supp_turn, lin]
  linarith

/-- The same when both turns lie in one bin: the test with twice `mu / 2`; nothing is asked of the supports. -/
theorem axis_same {e d0 d1 mu x z : Vec} {α β : ℝ} (hα : 0 ≤ α) (hβ : 0 ≤ β) (he : e.1 ^ 2 + e.2 ^ 2 = 1)
    (hc : (comb α β d0 d1).1 ^ 2 + (comb α β d0 d1).2 ^ 2 = 1) (hmu : mu.1 ^ 2 + mu.2 ^ 2 ≤ 1) (j : Quarter)
    (h0 : dot (turn j d0) x < dot (turn j d0) z + 2 * (dot d0 mu / 2))
    (h1 : dot (turn j d1) x < dot (turn j d1) z + 2 * (dot d1 mu / 2)) :
    dot (turn j (comb α β d0 d1)) x - dot (turn j (comb α β d0 d1)) z ≤ 1 / 2 + supp e (turn j (comb α β d0 d1)) := by
  have k0 := mul_le_mul_of_nonneg_left h0.le hα
  have k1 := mul_le_mul_of_nonneg_left h1.le hβ
  have hm := dot_le_one hc.le hmu
  have hs := half_le_supp he hc
  rw [dot_comb_left] at hm
  rw [dot_turn_comb, dot_turn_comb, supp_turn]
  linarith

/-- **R1 (a).** Target `X`, turn in the bin `(u0, u1)`; source `Z`, turn in the bin `(w0, w1)`; the bins have disjoint interiors
(`order`: all of `w` is on one side of all of `u`) and lie in one quadrant (`quad`). If the centre of `X` passes the strict test for
the end normals of the four wedges of `w` (`T0`, `T1`) and of the four wedges of `u` (`A0`, `A1`), the two closed tiles meet. -/
theorem pair_rule_ne {X Z : USq} {u0 u1 w0 w1 mu nu : Vec} (hX : InBin X u0 u1) (hZ : InBin Z w0 w1)
    (hmu : mu.1 ^ 2 + mu.2 ^ 2 ≤ 1) (hnu : nu.1 ^ 2 + nu.2 ^ 2 ≤ 1)
    (quad : (0 ≤ dot u0 w0 ∧ 0 ≤ dot u0 w1) ∧ (0 ≤ dot u1 w0 ∧ 0 ≤ dot u1 w1))
    (order : ((0 ≤ det u0 w0 ∧ 0 ≤ det u0 w1) ∧ (0 ≤ det u1 w0 ∧ 0 ≤ det u1 w1)) ∨
      ((det u0 w0 ≤ 0 ∧ det u0 w1 ≤ 0) ∧ (det u1 w0 ≤ 0 ∧ det u1 w1 ≤ 0)))
    (T0 : ∀ a, dot (turn a w0) (centre X) < dot (turn a w0) (centre Z) + dot w0 nu / 2 + supp (dir X) (turn a w0))
    (T1 : ∀ a, dot (turn a w1) (centre X) < dot (turn a w1) (centre Z) + dot w1 nu / 2 + supp (dir X) (turn a w1))
    (A0 : ∀ a, dot (turn a u0) (centre X) < dot (turn a u0) (centre Z) + dot u0 mu / 2 + supp (dir Z) (turn a u0))
    (A1 : ∀ a, dot (turn a u1) (centre X) < dot (turn a u1) (centre Z) + dot u1 mu / 2 + supp (dir Z) (turn a u1)) :
    ¬ Disjoint X.closedSet Z.closedSet := by
  intro hdis
  obtain ⟨n, hn, hlt⟩ := separating_normal hdis
  obtain ⟨a, α, β, hα, hβ, hc⟩ := hX
  obtain ⟨b, γ, δ, hγ, hδ, he⟩ := hZ
  have uc : (comb α β u0 u1).1 ^ 2 + (comb α β u0 u1).2 ^ 2 = 1 := by rw [← hc, turn_unit]; exact dir_unit X
  have ue : (comb γ δ w0 w1).1 ^ 2 + (comb γ δ w0 w1).2 ^ 2 = 1 := by rw [← he, turn_unit]; exact dir_unit Z
  have sX : ∀ d, supp (dir X) d = supp (comb α β u0 u1) d := fun d => by rw [← hc, supp_turn_left]
  have sZ : ∀ d, supp (dir Z) d = supp (comb γ δ w0 w1) d := fun d => by rw [← he, supp_turn_left]
  obtain ⟨⟨q00, q01⟩, ⟨q10, q11⟩⟩ := quad
  rcases hn with ⟨i, rfl⟩ | ⟨i, rfl⟩
  · obtain ⟨j, hj⟩ := turn_of_turn a i (dir X)
    rw [hj, hc, sX (turn j (comb α β u0 u1)), supp_turn, supp_self uc] at hlt
    have lin : supp (dir Z) (comb α β u0 u1) = α * supp (dir Z) u0 + β * supp (dir Z) u1 := by
      rw [sZ, sZ, sZ]
      refine supp_lin hα hβ ?_ ?_ ?_
      · rw [dot_comb_left]
        have r0 : dot w0 u0 = dot u0 w0 := by unfold dot; ring
        have r1 : dot w1 u0 = dot u0 w1 := by unfold dot; ring
        rw [r0, r1]; exact add_nonneg (mul_nonneg hγ q00) (mul_nonneg hδ q01)
      · rw [dot_comb_left]
        have r0 : dot w0 u1 = dot u1 w0 := by unfold dot; ring
        have r1 : dot w1 u1 = dot u1 w1 := by unfold dot; ring
        rw [r0, r1]; exact add_nonneg (mul_nonneg hγ q10) (mul_nonneg hδ q11)
      · have r00 : det w0 u0 = -det u0 w0 := by unfold det; ring
        have r10 : det w1 u0 = -det u0 w1 := by unfold det; ring
        have r01 : det w0 u1 = -det u1 w0 := by unfold det; ring
        have r11 : det w1 u1 = -det u1 w1 := by unfold det; ring
        rw [det_comb_left, det_comb_left, r00, r10, r01, r11]
        rcases order with ⟨⟨o1, o2⟩, ⟨o3, o4⟩⟩ | ⟨⟨o1, o2⟩, ⟨o3, o4⟩⟩
        · right
          have m1 := mul_nonneg hγ o1; have m2 := mul_nonneg hδ o2
          have m3 := mul_nonneg hγ o3; have m4 := mul_nonneg hδ o4
          constructor <;> linarith
        · left
          have m1 := mul_nonneg hγ (neg_nonneg.mpr o1); have m2 := mul_nonneg hδ (neg_nonneg.mpr o2)
          have m3 := mul_nonneg hγ (neg_nonneg.mpr o3); have m4 := mul_nonneg hδ (neg_nonneg.mpr o4)
          constructor <;> linarith
    have k := axis_ne hα hβ uc hmu j lin (A0 j) (A1 j)
    linarith
  · obtain ⟨j, hj⟩ := turn_of_turn b i (dir Z)
    rw [hj, he, sZ (turn j (comb γ δ w0 w1)), supp_turn (c := comb γ δ w0 w1), supp_self ue] at hlt
    have lin : supp (dir X) (comb γ δ w0 w1) = γ * supp (dir X) w0 + δ * supp (dir X) w1 := by
      rw [sX, sX, sX]
      refine supp_lin hγ hδ ?_ ?_ ?_
      · rw [dot_comb_left]; exact add_nonneg (mul_nonneg hα q00) (mul_nonneg hβ q10)
      · rw [dot_comb_left]; exact add_nonneg (mul_nonneg hα q01) (mul_nonneg hβ q11)
      · rw [det_comb_left, det_comb_left]
        rcases order with ⟨⟨o1, o2⟩, ⟨o3, o4⟩⟩ | ⟨⟨o1, o2⟩, ⟨o3, o4⟩⟩
        · left
          exact ⟨add_nonneg (mul_nonneg hα o1) (mul_nonneg hβ o3), add_nonneg (mul_nonneg hα o2) (mul_nonneg hβ o4)⟩
        · right
          have m1 := mul_nonneg hα (neg_nonneg.mpr o1); have m2 := mul_nonneg hα (neg_nonneg.mpr o2)
          have m3 := mul_nonneg hβ (neg_nonneg.mpr o3); have m4 := mul_nonneg hβ (neg_nonneg.mpr o4)
          constructor <;> linarith
    have k := axis_ne hγ hδ ue hnu j lin (T0 j) (T1 j)
    linarith

/-- **R1 (b).** Both turns in the same closed bin `(u0, u1)`: the test of the four wedges of that bin with twice the half-width
(`C` in the code) is enough. -/
theorem pair_rule_same {X Z : USq} {u0 u1 mu : Vec} (hX : InBin X u0 u1) (hZ : InBin Z u0 u1)
    (hmu : mu.1 ^ 2 + mu.2 ^ 2 ≤ 1)
    (C0 : ∀ a, dot (turn a u0) (centre X) < dot (turn a u0) (centre Z) + 2 * (dot u0 mu / 2))
    (C1 : ∀ a, dot (turn a u1) (centre X) < dot (turn a u1) (centre Z) + 2 * (dot u1 mu / 2)) :
    ¬ Disjoint X.closedSet Z.closedSet := by
  intro hdis
  obtain ⟨n, hn, hlt⟩ := separating_normal hdis
  obtain ⟨a, α, β, hα, hβ, hc⟩ := hX
  obtain ⟨b, γ, δ, hγ, hδ, he⟩ := hZ
  have uc : (comb α β u0 u1).1 ^ 2 + (comb α β u0 u1).2 ^ 2 = 1 := by rw [← hc, turn_unit]; exact dir_unit X
  have ue : (comb γ δ u0 u1).1 ^ 2 + (comb γ δ u0 u1).2 ^ 2 = 1 := by rw [← he, turn_unit]; exact dir_unit Z
  rcases hn with ⟨i, rfl⟩ | ⟨i, rfl⟩
  · obtain ⟨j, hj⟩ := turn_of_turn a i (dir X)
    have own : supp (dir X) (turn i (dir X)) = 1 / 2 := by rw [supp_turn, supp_self (dir_unit X)]
    have k := axis_same hα hβ (dir_unit Z) uc hmu j (C0 j) (C1 j)
    rw [own, hj, hc] at hlt
    linarith
  · obtain ⟨j, hj⟩ := turn_of_turn b i (dir Z)
    have own : supp (dir Z) (turn i (dir Z)) = 1 / 2 := by rw [supp_turn, supp_self (dir_unit Z)]
    have k := axis_same hγ hδ (dir_unit X) ue hmu j (C0 j) (C1 j)
    rw [own, hj, he] at hlt
    linarith

/-! ## 4. R1 (c), the support bound `lam`, and the walls -/

theorem dot_comm' (a b : Vec) : dot a b = dot b a := by unfold dot; ring
theorem det_anti (a b : Vec) : det a b = -det b a := by unfold det; ring

/-- `support(a)` of `geom` for the frame `a` with vector `v = a.v` and length `len = a.den`, in units of the tile side. -/
def suppAt (v : Vec) (len : ℝ) (d : Vec) : ℝ := (|dot v d| + |det v d|) / (2 * len)

theorem one_le_coeff {n0 n1 : Vec} {l0 l1 α β : ℝ} (hα : 0 ≤ α) (hβ : 0 ≤ β) (p0 : 0 < l0) (p1 : 0 < l1)
    (e0 : n0.1 ^ 2 + n0.2 ^ 2 = l0 ^ 2) (e1 : n1.1 ^ 2 + n1.2 ^ 2 = l1 ^ 2)
    (hc : (comb α β n0 n1).1 ^ 2 + (comb α β n0 n1).2 ^ 2 = 1) : 1 ≤ α * l0 + β * l1 := by
  have cs : dot n0 n1 ≤ l0 * l1 := by
    by_contra! hh
    have k := mul_self_lt_mul_self (mul_pos p0 p1).le hh
    have i : dot n0 n1 * dot n0 n1 + det n0 n1 * det n0 n1 = (n0.1 ^ 2 + n0.2 ^ 2) * (n1.1 ^ 2 + n1.2 ^ 2) := by
      unfold dot det; ring
    rw [e0, e1] at i
    nlinarith [mul_self_nonneg (det n0 n1)]
  have e : α ^ 2 * l0 ^ 2 + β ^ 2 * l1 ^ 2 + 2 * (α * β) * dot n0 n1 = 1 := by
    simp only [comb, dot] at hc ⊢
    linear_combination hc - α ^ 2 * e0 - β ^ 2 * e1
  have t0 : 0 ≤ α * l0 + β * l1 := add_nonneg (mul_nonneg hα p0.le) (mul_nonneg hβ p1.le)
  have m := mul_le_mul_of_nonneg_left cs (mul_nonneg hα hβ)
  by_contra! hh
  have k := mul_self_lt_mul_self t0 hh
  nlinarith [k, m, e]

/-- **R1 (c).** For every tile with its turn in the bin and every direction `d` outside the open wedges of the bin, the support in
direction `turn a d` is at least the smaller of its two values at the ends of the bin. -/
theorem lam_le {S : USq} {n0 n1 d : Vec} {l0 l1 : ℝ} (h : InBin S n0 n1) (p0 : 0 < l0) (p1 : 0 < l1)
    (e0 : n0.1 ^ 2 + n0.2 ^ 2 = l0 ^ 2) (e1 : n1.1 ^ 2 + n1.2 ^ 2 = l1 ^ 2) (q0 : 0 ≤ dot n0 d) (q1 : 0 ≤ dot n1 d)
    (side : (0 ≤ det n0 d ∧ 0 ≤ det n1 d) ∨ (det n0 d ≤ 0 ∧ det n1 d ≤ 0)) (a : Quarter) :
    min (suppAt n0 l0 d) (suppAt n1 l1 d) ≤ supp (dir S) (turn a d) := by
  obtain ⟨b, α, β, hα, hβ, hc⟩ := h
  have uc : (comb α β n0 n1).1 ^ 2 + (comb α β n0 n1).2 ^ 2 = 1 := by rw [← hc, turn_unit]; exact dir_unit S
  have big := one_le_coeff hα hβ p0 p1 e0 e1 uc
  have nz0 : l0 ≠ 0 := p0.ne'
  have nz1 : l1 ≠ 0 := p1.ne'
  have r0 : supp d n0 = l0 * suppAt n0 l0 d := by
    rw [supp_comm]; unfold supp suppAt
    first | (field_simp; ring) | field_simp
  have r1 : supp d n1 = l1 * suppAt n1 l1 d := by
    rw [supp_comm]; unfold supp suppAt
    first | (field_simp; ring) | field_simp
  have lin : supp d (comb α β n0 n1) = α * supp d n0 + β * supp d n1 := by
    refine supp_lin hα hβ (by rw [dot_comm']; exact q0) (by rw [dot_comm']; exact q1) ?_
    rw [det_anti d n0, det_anti d n1]
    rcases side with ⟨s0, s1⟩ | ⟨s0, s1⟩
    · right; constructor <;> linarith
    · left; constructor <;> linarith
  have value : supp (dir S) (turn a d) = α * (l0 * suppAt n0 l0 d) + β * (l1 * suppAt n1 l1 d) := by
    rw [supp_turn, ← supp_turn_left b (dir S) d, hc, supp_comm, lin, r0, r1]
  rw [value]
  have m0 := min_le_left (suppAt n0 l0 d) (suppAt n1 l1 d)
  have m1 := min_le_right (suppAt n0 l0 d) (suppAt n1 l1 d)
  have s0 : 0 ≤ suppAt n0 l0 d :=
    div_nonneg (add_nonneg (abs_nonneg _) (abs_nonneg _)) (mul_nonneg (by norm_num) p0.le)
  have s1 : 0 ≤ suppAt n1 l1 d :=
    div_nonneg (add_nonneg (abs_nonneg _) (abs_nonneg _)) (mul_nonneg (by norm_num) p1.le)
  have mn := le_min s0 s1
  have k0 := mul_le_mul_of_nonneg_left m0 (mul_nonneg hα p0.le)
  have k1 := mul_le_mul_of_nonneg_left m1 (mul_nonneg hβ p1.le)
  have k2 := mul_le_mul_of_nonneg_right big mn
  nlinarith [k0, k1, k2]

/-- **R2, walls.** The centre keeps its half-extent from the walls (with `lam_le` for `d = (1, 0)`: `radiusMin`). -/
theorem walls {S : USq} {L : ℝ} (fit : S.closedSet ⊆ box L) :
    (supp (dir S) (1, 0) ≤ S.x ∧ S.x ≤ L - supp (dir S) (1, 0)) ∧
      (supp (dir S) (1, 0) ≤ S.y ∧ S.y ≤ L - supp (dir S) (1, 0)) := by
  have e : supp (dir S) (0, 1) = supp (dir S) (1, 0) := by
    have k := supp_turn .r1 (dir S) (1, 0)
    simpa [turn] using k
  obtain ⟨p, hp, h1⟩ := exists_bottom S (1, 0)
  obtain ⟨q, hq, h2⟩ := exists_top S (1, 0)
  obtain ⟨r, hr, h3⟩ := exists_bottom S (0, 1)
  obtain ⟨s, hs, h4⟩ := exists_top S (0, 1)
  have b1 := (mem_box.mp (fit hp) 0).1
  have b2 := (mem_box.mp (fit hq) 0).2
  have b3 := (mem_box.mp (fit hr) 1).1
  have b4 := (mem_box.mp (fit hs) 1).2
  rw [e] at h3 h4
  simp only [dot, centre] at h1 h2 h3 h4
  exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩

/-! ## 6b. R1 (d), the filter `coarse`: a half-plane that two others imply may be left out of the ban region -/

/-- Directions `a, b, c` in this order; `T` = the integers of the source, `la, lb, lc` = the integers `lam` of the target bin. If the
test of the code (`drop`) holds and `lam` is concave up to one unit (`conc`, from `coarse_conc`), the half-plane of `b` is implied. -/
theorem coarse_rule {a b c x : Vec} {Ta Tb Tc la lb lc : ℝ} (hac : 0 < det a c) (hab : 0 ≤ det a b) (hbc : 0 ≤ det b c)
    (drop : det a b * Tc + det b c * Ta ≤ det a c * (Tb - 1))
    (conc : det b c * la + det a b * lc < det a c * (lb + 1))
    (ha : dot a x < Ta + la) (hc : dot c x < Tc + lc) : dot b x < Tb + lb := by
  have i : det a c * dot b x = det b c * dot a x + det a b * dot c x := by unfold dot det; ring
  have k0 := mul_le_mul_of_nonneg_left ha.le hbc
  have k1 := mul_le_mul_of_nonneg_left hc.le hab
  refine lt_of_mul_lt_mul_left (?_ : det a c * dot b x < det a c * (Tb + lb)) hac.le
  linarith

/-- `lam` at `b` against `a`, `c`: `f` = one end frame of the target bin, none of whose side normals lies strictly between `a` and `c`
(`qd`, `qc`), `k (|f . d| + |f x d|)` = its support before rounding down. `la`, `lc` are at most these supports, `lb` is one of them
rounded down. -/
theorem coarse_conc {f a b c : Vec} {k la lb lc : ℝ} (hk : 0 ≤ k) (hac : 0 < det a c) (hab : 0 ≤ det a b)
    (hbc : 0 ≤ det b c) (qd : (0 ≤ dot f a ∧ 0 ≤ dot f c) ∨ (dot f a ≤ 0 ∧ dot f c ≤ 0))
    (qc : (0 ≤ det f a ∧ 0 ≤ det f c) ∨ (det f a ≤ 0 ∧ det f c ≤ 0))
    (ha : la ≤ k * (|dot f a| + |det f a|)) (hc : lc ≤ k * (|dot f c| + |det f c|))
    (hb : k * (|dot f b| + |det f b|) < lb + 1) : det b c * la + det a b * lc < det a c * (lb + 1) := by
  have same : ∀ p q : ℝ, ((0 ≤ p ∧ 0 ≤ q) ∨ (p ≤ 0 ∧ q ≤ 0)) →
      |det b c * p + det a b * q| = det b c * |p| + det a b * |q| := by
    intro p q h
    rcases h with ⟨h1, h2⟩ | ⟨h1, h2⟩
    · rw [abs_of_nonneg h1, abs_of_nonneg h2, abs_of_nonneg (add_nonneg (mul_nonneg hbc h1) (mul_nonneg hab h2))]
    · have m1 := mul_nonneg hbc (neg_nonneg.mpr h1)
      have m2 := mul_nonneg hab (neg_nonneg.mpr h2)
      rw [abs_of_nonpos h1, abs_of_nonpos h2, abs_of_nonpos (by linarith : det b c * p + det a b * q ≤ 0)]; ring
  have i1 : det a c * |dot f b| = det b c * |dot f a| + det a b * |dot f c| := by
    have i : det a c * dot f b = det b c * dot f a + det a b * dot f c := by unfold dot det; ring
    rw [← same _ _ qd, ← i, abs_mul, abs_of_pos hac]
  have i2 : det a c * |det f b| = det b c * |det f a| + det a b * |det f c| := by
    have i : det a c * det f b = det b c * det f a + det a b * det f c := by unfold det; ring
    rw [← same _ _ qc, ← i, abs_mul, abs_of_pos hac]
  have k0 := mul_le_mul_of_nonneg_left ha hbc
  have k1 := mul_le_mul_of_nonneg_left hc hab
  have k2 := mul_lt_mul_of_pos_left hb hac
  have e : det a c * (k * (|dot f b| + |det f b|)) = det b c * (k * (|dot f a| + |det f a|))
      + det a b * (k * (|dot f c| + |det f c|)) := by linear_combination k * i1 + k * i2
  linarith

/-! ## 7. R1 as `Arcs::start` and `Arcs::make` apply it: a grid of turns, one source bin at a time -/

/-- End normals `n 0 .. n B` in the closed first quadrant in increasing order, their lengths, and one vector of length `≤ 1` a bin. -/
structure Grid (B : ℕ) where
  n : ℕ → Vec
  len : ℕ → ℝ
  mu : ℕ → Vec
  quad : ∀ k ≤ B, 0 ≤ (n k).1 ∧ 0 ≤ (n k).2
  incr : ∀ i j, i ≤ j → j ≤ B → 0 ≤ det (n i) (n j)
  len_pos : ∀ k ≤ B, 0 < len k
  len_sq : ∀ k ≤ B, (n k).1 ^ 2 + (n k).2 ^ 2 = len k ^ 2
  mu_le : ∀ k < B, (mu k).1 ^ 2 + (mu k).2 ^ 2 ≤ 1

/-- `lam[k][j]` before rounding, unit side 1. -/
def Grid.lam {B : ℕ} (G : Grid B) (k j : ℕ) : ℝ :=
  min (suppAt (G.n k) (G.len k) (G.n j)) (suppAt (G.n (k + 1)) (G.len (k + 1)) (G.n j))

/-- `mid[k][.]` before rounding, unit side 1. -/
def Grid.mid {B : ℕ} (G : Grid B) (k j : ℕ) : ℝ := dot (G.n j) (G.mu k) / 2

theorem Grid.dot_nonneg {B : ℕ} (G : Grid B) {i j : ℕ} (hi : i ≤ B) (hj : j ≤ B) : 0 ≤ dot (G.n i) (G.n j) :=
  add_nonneg (mul_nonneg (G.quad i hi).1 (G.quad j hj).1) (mul_nonneg (G.quad i hi).2 (G.quad j hj).2)

theorem Grid.det_nonpos {B : ℕ} (G : Grid B) {i j : ℕ} (h : j ≤ i) (hi : i ≤ B) : det (G.n i) (G.n j) ≤ 0 := by
  rw [det_anti]; exact neg_nonpos.mpr (G.incr j i h hi)

theorem Grid.lam_le_supp {B : ℕ} (G : Grid B) {S : USq} {k j : ℕ} (hk : k < B) (hj : j ≤ B)
    (h : InBin S (G.n k) (G.n (k + 1))) (a : Quarter) : G.lam k j ≤ supp (dir S) (turn a (G.n j)) := by
  refine lam_le h (G.len_pos k hk.le) (G.len_pos (k + 1) hk) (G.len_sq k hk.le) (G.len_sq (k + 1) hk)
    (G.dot_nonneg hk.le hj) (G.dot_nonneg hk hj) ?_ a
  rcases Nat.lt_or_ge k j with h1 | h1
  · exact Or.inl ⟨G.incr k j h1.le hj, G.incr (k + 1) j h1 hj⟩
  · exact Or.inr ⟨G.det_nonpos h1 hk.le, G.det_nonpos (Nat.le_succ_of_le h1) hk⟩

theorem convex_ge (n : Vec) (c : ℝ) : Convex ℝ {v : Vec | c ≤ dot n v} := by
  intro p hp q hq s t hs ht hst
  simp only [Set.mem_setOf_eq] at hp hq ⊢
  have e : dot n (s • p + t • q) = s * dot n p + t * dot n q := by
    simp only [dot, Prod.fst_add, Prod.snd_add, Prod.smul_fst, Prod.smul_snd, smul_eq_mul]; ring
  have one : s * c + t * c = c := by rw [← add_mul, hst, one_mul]
  rw [e]
  linarith [mul_le_mul_of_nonneg_left hp hs, mul_le_mul_of_nonneg_left hq ht]

theorem hull_ge {P : Set Vec} {n x : Vec} {c : ℝ} (hx : x ∈ convexHull ℝ P) (h : ∀ p ∈ P, c ≤ dot n p) : c ≤ dot n x :=
  convexHull_min (t := {v | c ≤ dot n v}) h (convex_ge n c) hx

/-- **R1.** Target `X` with its turn in the bin `u`, source `Z` with its turn in the bin `w` and its centre in the polygon with the
vertices `P`; `m a j` = least value over `P` of the normal `turn a (n j)` (index `j + a * B` in the code); `lim` = the bound of the ban
region: at most `T + lam` at the ends of `w`, at most `A + mid` at the ends of `u` (`w ≠ u`), at most `C` at the ends of `u` if `w = u`.
If the centre of `X` is in the open ban region, the closed tiles meet. -/
theorem arcs {B : ℕ} (G : Grid B) {X Z : USq} {u w : ℕ} (hu : u < B) (hw : w < B)
    (hX : InBin X (G.n u) (G.n (u + 1))) (hZ : InBin Z (G.n w) (G.n (w + 1)))
    {P : Set Vec} (hz : centre Z ∈ convexHull ℝ P)
    (m : Quarter → ℕ → ℝ) (hm : ∀ a j, ∀ p ∈ P, m a j ≤ dot (turn a (G.n j)) p) (lim : Quarter → ℕ → ℝ)
    (limT : w ≠ u → ∀ a j, (j = w ∨ j = w + 1) → lim a j ≤ m a j + G.mid w j + G.lam u j)
    (limA : w ≠ u → ∀ a j, (j = u ∨ j = u + 1) → lim a j ≤ m a j + G.lam w j + G.mid u j)
    (limC : w = u → ∀ a j, (j = u ∨ j = u + 1) → lim a j ≤ m a j + 2 * G.mid u j)
    (ban : ∀ a j, (j = w ∨ j = w + 1 ∨ j = u ∨ j = u + 1) → dot (turn a (G.n j)) (centre X) < lim a j) :
    ¬ Disjoint X.closedSet Z.closedSet := by
  have low : ∀ a j, m a j ≤ dot (turn a (G.n j)) (centre Z) := fun a j => hull_ge hz (hm a j)
  by_cases e : w = u
  · subst e
    refine pair_rule_same hX hZ (G.mu_le w hw) (fun a => ?_) (fun a => ?_)
    · have k1 := ban a w (Or.inl rfl)
      have k2 := limC rfl a w (Or.inl rfl)
      have k3 := low a w
      unfold Grid.mid at k2
      linarith
    · have k1 := ban a (w + 1) (Or.inr (Or.inl rfl))
      have k2 := limC rfl a (w + 1) (Or.inr rfl)
      have k3 := low a (w + 1)
      unfold Grid.mid at k2
      linarith
  · have order : ((0 ≤ det (G.n u) (G.n w) ∧ 0 ≤ det (G.n u) (G.n (w + 1))) ∧
        (0 ≤ det (G.n (u + 1)) (G.n w) ∧ 0 ≤ det (G.n (u + 1)) (G.n (w + 1)))) ∨
        ((det (G.n u) (G.n w) ≤ 0 ∧ det (G.n u) (G.n (w + 1)) ≤ 0) ∧
        (det (G.n (u + 1)) (G.n w) ≤ 0 ∧ det (G.n (u + 1)) (G.n (w + 1)) ≤ 0)) := by
      rcases Nat.lt_or_gt_of_ne e with h | h
      · exact Or.inr ⟨⟨G.det_nonpos h.le hu.le, G.det_nonpos h hu.le⟩,
          ⟨G.det_nonpos (h.le.trans (Nat.le_succ u)) hu, G.det_nonpos (Nat.succ_le_succ h.le) hu⟩⟩
      · exact Or.inl ⟨⟨G.incr u w h.le hw.le, G.incr u (w + 1) (h.le.trans (Nat.le_succ w)) hw⟩,
          ⟨G.incr (u + 1) w h hw.le, G.incr (u + 1) (w + 1) (Nat.succ_le_succ h.le) hw⟩⟩
    refine pair_rule_ne hX hZ (G.mu_le u hu) (G.mu_le w hw)
      ⟨⟨G.dot_nonneg hu.le hw.le, G.dot_nonneg hu.le hw⟩, ⟨G.dot_nonneg hu hw.le, G.dot_nonneg hu hw⟩⟩ order
      (fun a => ?_) (fun a => ?_) (fun a => ?_) (fun a => ?_)
    · have k1 := ban a w (Or.inl rfl)
      have k2 := limT e a w (Or.inl rfl)
      have k3 := low a w
      have k4 := G.lam_le_supp hu hw.le hX a
      unfold Grid.mid at k2
      linarith
    · have k1 := ban a (w + 1) (Or.inr (Or.inl rfl))
      have k2 := limT e a (w + 1) (Or.inr rfl)
      have k3 := low a (w + 1)
      have k4 := G.lam_le_supp hu hw hX a
      unfold Grid.mid at k2
      linarith
    · have k1 := ban a u (Or.inr (Or.inr (Or.inl rfl)))
      have k2 := limA e a u (Or.inl rfl)
      have k3 := low a u
      have k4 := G.lam_le_supp hw hu.le hZ a
      unfold Grid.mid at k2
      linarith
    · have k1 := ban a (u + 1) (Or.inr (Or.inr (Or.inr rfl)))
      have k2 := limA e a (u + 1) (Or.inr rfl)
      have k3 := low a (u + 1)
      have k4 := G.lam_le_supp hw hu hZ a
      unfold Grid.mid at k2
      linarith


end SqPack.T2.Opus.Rules43

#print axioms SqPack.T2.Opus.Rules43.separating_normal
#print axioms SqPack.T2.Opus.Rules43.pair_rule_ne
#print axioms SqPack.T2.Opus.Rules43.pair_rule_same
#print axioms SqPack.T2.Opus.Rules43.lam_le
#print axioms SqPack.T2.Opus.Rules43.walls
#print axioms SqPack.T2.Opus.Rules43.coarse_rule
#print axioms SqPack.T2.Opus.Rules43.coarse_conc
#print axioms SqPack.T2.Opus.Rules43.arcs
