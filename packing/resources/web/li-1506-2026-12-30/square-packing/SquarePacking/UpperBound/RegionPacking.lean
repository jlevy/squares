module

public import SquarePacking.Basic

/-!
# 2D Region Packing Combinators (`SquarePacking.UpperBound.RegionPacking`)

Pure 2D geometric infrastructure for assembling pairwise interior-disjoint packings of rotated
unit squares inside arbitrary planar regions `Ω ⊆ ℝ²`:
- `angleOfUnitVec`: exact real angle realizing any unit vector `(c, s)` with `c^2 + s^2 = 1`;
- `mkSquareCorner`: unit square anchored at bottom-left corner `(x0, y0)` with edge vectors
  `(c, s)` and `(-s, c)`, with exact closed/open membership characterizations;
- `openRegion_strict_halfspace` / `openRegion_strict_halfspace_ge`: strict open-interior
  halfspace separation in `ℝ²`;
- `RegionPacking Ω`: indexed packing of closed squares inside `Ω` with pairwise disjoint open
  interiors, combinators `empty`, `mono`, `append`, `appendHalfspace`, `glueFin`, `translate`,
  `rigidMap`, `axisGrid2D`, and lossless conversion `toPacking` into `SquarePacking.Packing L`.
-/

@[expose] public section

noncomputable section

namespace SquarePacking.UpperBound

open Set BigOperators

/-- 2D vector constructor `![x, y]`. -/
def vec2 (x y : ℝ) : Fin 2 → ℝ := ![x, y]

@[simp] theorem vec2_0 (x y : ℝ) : vec2 x y 0 = x := rfl
@[simp] theorem vec2_1 (x y : ℝ) : vec2 x y 1 = y := rfl

/-- Standard 2D Euclidean inner product. -/
def dot2 (u x : Fin 2 → ℝ) : ℝ :=
  u 0 * x 0 + u 1 * x 1

/-- Standard 2D box `[0, L]²`. -/
def box2D (L : ℝ) : Set (Fin 2 → ℝ) :=
  Set.pi Set.univ fun _ : Fin 2 => Set.Icc (0 : ℝ) L

/-- Exact real angle `θ` with `(cos θ, sin θ) = (c, s)` for any `(c, s)` on the unit circle. -/
def angleOfUnitVec (c s : ℝ) : ℝ :=
  if 0 ≤ s then Real.arccos c else -Real.arccos c

theorem cos_angleOfUnitVec {c s : ℝ} (hcs : c ^ 2 + s ^ 2 = 1) :
    Real.cos (angleOfUnitVec c s) = c := by
  have hc1 : -1 ≤ c := by nlinarith [sq_nonneg (c + 1), sq_nonneg s]
  have hc2 : c ≤ 1 := by nlinarith [sq_nonneg (c - 1), sq_nonneg s]
  unfold angleOfUnitVec
  split_ifs
  · exact Real.cos_arccos hc1 hc2
  · rw [Real.cos_neg]; exact Real.cos_arccos hc1 hc2

theorem sin_angleOfUnitVec {c s : ℝ} (hcs : c ^ 2 + s ^ 2 = 1) :
    Real.sin (angleOfUnitVec c s) = s := by
  have h1c : 1 - c ^ 2 = s ^ 2 := by linarith
  unfold angleOfUnitVec
  split_ifs with hs
  · rw [Real.sin_arccos, h1c, Real.sqrt_sq hs]
  · push Not at hs
    rw [Real.sin_neg, Real.sin_arccos, h1c, Real.sqrt_sq_eq_abs, abs_of_neg hs, neg_neg]

/-- Unit square anchored at bottom-left corner `(x0, y0)` with edge vectors `(c, s)` and `(-s, c)`. -/
def mkSquareCorner (x0 y0 c s : ℝ) : UnitSquare where
  center := vec2 (x0 + (c - s) / 2) (y0 + (s + c) / 2)
  angle := angleOfUnitVec c s

theorem mkSquareCorner_localCoords (x0 y0 c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) (x : Fin 2 → ℝ) :
    let q := mkSquareCorner x0 y0 c s
    Real.cos q.angle * (x 0 - q.center 0) + Real.sin q.angle * (x 1 - q.center 1) =
      c * (x 0 - x0) + s * (x 1 - y0) - 1 / 2 ∧
    -Real.sin q.angle * (x 0 - q.center 0) + Real.cos q.angle * (x 1 - q.center 1) =
      -s * (x 0 - x0) + c * (x 1 - y0) - 1 / 2 := by
  dsimp only [mkSquareCorner, vec2_0, vec2_1]
  rw [cos_angleOfUnitVec hcs, sin_angleOfUnitVec hcs]
  constructor
  · calc c * (x 0 - (x0 + (c - s) / 2)) + s * (x 1 - (y0 + (s + c) / 2))
        = c * (x 0 - x0) + s * (x 1 - y0) - (c ^ 2 + s ^ 2) / 2 := by ring
      _ = c * (x 0 - x0) + s * (x 1 - y0) - 1 / 2 := by rw [hcs]
  · calc -s * (x 0 - (x0 + (c - s) / 2)) + c * (x 1 - (y0 + (s + c) / 2))
        = -s * (x 0 - x0) + c * (x 1 - y0) - (c ^ 2 + s ^ 2) / 2 := by ring
      _ = -s * (x 0 - x0) + c * (x 1 - y0) - 1 / 2 := by rw [hcs]

theorem mem_closedRegion_mkSquareCorner_iff (x0 y0 c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1)
    (x : Fin 2 → ℝ) :
    x ∈ (mkSquareCorner x0 y0 c s).closedRegion ↔
      ∃ t1 t2 : ℝ, (0 ≤ t1 ∧ t1 ≤ 1) ∧ (0 ≤ t2 ∧ t2 ≤ 1) ∧
        x 0 = x0 + t1 * c - t2 * s ∧ x 1 = y0 + t1 * s + t2 * c := by
  have hloc := mkSquareCorner_localCoords x0 y0 c s hcs x
  constructor
  · intro hx
    simp only [UnitSquare.closedRegion, Set.mem_ofPred_eq, abs_le] at hx
    rw [hloc.1, hloc.2] at hx
    refine ⟨c * (x 0 - x0) + s * (x 1 - y0), -s * (x 0 - x0) + c * (x 1 - y0),
      ⟨by linarith [hx.1.1], by linarith [hx.1.2]⟩,
      ⟨by linarith [hx.2.1], by linarith [hx.2.2]⟩, ?_, ?_⟩
    · have h1 : x0 + (c * (x 0 - x0) + s * (x 1 - y0)) * c -
          (-s * (x 0 - x0) + c * (x 1 - y0)) * s =
          x0 + (c ^ 2 + s ^ 2) * (x 0 - x0) := by ring
      rw [h1, hcs]; ring
    · have h2 : y0 + (c * (x 0 - x0) + s * (x 1 - y0)) * s +
          (-s * (x 0 - x0) + c * (x 1 - y0)) * c =
          y0 + (c ^ 2 + s ^ 2) * (x 1 - y0) := by ring
      rw [h2, hcs]; ring
  · rintro ⟨t1, t2, ht1, ht2, hx0, hx1⟩
    simp only [UnitSquare.closedRegion, Set.mem_ofPred_eq, abs_le]
    rw [hloc.1, hloc.2, hx0, hx1]
    have h1 : c * (x0 + t1 * c - t2 * s - x0) + s * (y0 + t1 * s + t2 * c - y0) - 1 / 2 =
        t1 - 1 / 2 := by
      calc c * (x0 + t1 * c - t2 * s - x0) + s * (y0 + t1 * s + t2 * c - y0) - 1 / 2
          = t1 * (c ^ 2 + s ^ 2) - 1 / 2 := by ring
        _ = t1 - 1 / 2 := by rw [hcs, mul_one]
    have h2 : -s * (x0 + t1 * c - t2 * s - x0) + c * (y0 + t1 * s + t2 * c - y0) - 1 / 2 =
        t2 - 1 / 2 := by
      calc -s * (x0 + t1 * c - t2 * s - x0) + c * (y0 + t1 * s + t2 * c - y0) - 1 / 2
          = t2 * (c ^ 2 + s ^ 2) - 1 / 2 := by ring
        _ = t2 - 1 / 2 := by rw [hcs, mul_one]
    rw [h1, h2]
    exact ⟨⟨by linarith [ht1.1], by linarith [ht1.2]⟩, ⟨by linarith [ht2.1], by linarith [ht2.2]⟩⟩

theorem mem_openRegion_mkSquareCorner_iff (x0 y0 c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1)
    (x : Fin 2 → ℝ) :
    x ∈ (mkSquareCorner x0 y0 c s).openRegion ↔
      ∃ t1 t2 : ℝ, (0 < t1 ∧ t1 < 1) ∧ (0 < t2 ∧ t2 < 1) ∧
        x 0 = x0 + t1 * c - t2 * s ∧ x 1 = y0 + t1 * s + t2 * c := by
  have hloc := mkSquareCorner_localCoords x0 y0 c s hcs x
  constructor
  · intro hx
    simp only [UnitSquare.openRegion, Set.mem_ofPred_eq, abs_lt] at hx
    rw [hloc.1, hloc.2] at hx
    refine ⟨c * (x 0 - x0) + s * (x 1 - y0), -s * (x 0 - x0) + c * (x 1 - y0),
      ⟨by linarith [hx.1.1], by linarith [hx.1.2]⟩,
      ⟨by linarith [hx.2.1], by linarith [hx.2.2]⟩, ?_, ?_⟩
    · have h1 : x0 + (c * (x 0 - x0) + s * (x 1 - y0)) * c -
          (-s * (x 0 - x0) + c * (x 1 - y0)) * s =
          x0 + (c ^ 2 + s ^ 2) * (x 0 - x0) := by ring
      rw [h1, hcs]; ring
    · have h2 : y0 + (c * (x 0 - x0) + s * (x 1 - y0)) * s +
          (-s * (x 0 - x0) + c * (x 1 - y0)) * c =
          y0 + (c ^ 2 + s ^ 2) * (x 1 - y0) := by ring
      rw [h2, hcs]; ring
  · rintro ⟨t1, t2, ht1, ht2, hx0, hx1⟩
    simp only [UnitSquare.openRegion, Set.mem_ofPred_eq, abs_lt]
    rw [hloc.1, hloc.2, hx0, hx1]
    have h1 : c * (x0 + t1 * c - t2 * s - x0) + s * (y0 + t1 * s + t2 * c - y0) - 1 / 2 =
        t1 - 1 / 2 := by
      calc c * (x0 + t1 * c - t2 * s - x0) + s * (y0 + t1 * s + t2 * c - y0) - 1 / 2
          = t1 * (c ^ 2 + s ^ 2) - 1 / 2 := by ring
        _ = t1 - 1 / 2 := by rw [hcs, mul_one]
    have h2 : -s * (x0 + t1 * c - t2 * s - x0) + c * (y0 + t1 * s + t2 * c - y0) - 1 / 2 =
        t2 - 1 / 2 := by
      calc -s * (x0 + t1 * c - t2 * s - x0) + c * (y0 + t1 * s + t2 * c - y0) - 1 / 2
          = t2 * (c ^ 2 + s ^ 2) - 1 / 2 := by ring
        _ = t2 - 1 / 2 := by rw [hcs, mul_one]
    rw [h1, h2]
    exact ⟨⟨by linarith [ht1.1], by linarith [ht1.2]⟩, ⟨by linarith [ht2.1], by linarith [ht2.2]⟩⟩

/-- Strict open-interior halfspace separation in `ℝ²`: if `q.closedRegion ⊆ {x | u · x ≤ c}`
with `u ≠ 0`, then `q.openRegion ⊆ {x | u · x < c}`. -/
theorem openRegion_strict_halfspace (q : UnitSquare) {u : Fin 2 → ℝ}
    (hu : u 0 ≠ 0 ∨ u 1 ≠ 0) {c : ℝ}
    (hsub : q.closedRegion ⊆ {x : Fin 2 → ℝ | dot2 u x ≤ c}) :
    q.openRegion ⊆ {x : Fin 2 → ℝ | dot2 u x < c} := by
  intro x hx
  simp only [UnitSquare.openRegion, Set.mem_ofPred_eq, abs_lt] at hx
  set co := Real.cos q.angle
  set si := Real.sin q.angle
  have hcs : co ^ 2 + si ^ 2 = 1 := Real.cos_sq_add_sin_sq q.angle
  set l0 := co * (x 0 - q.center 0) + si * (x 1 - q.center 1)
  set l1 := -si * (x 0 - q.center 0) + co * (x 1 - q.center 1)
  set d0 := u 0 * co + u 1 * si
  set d1 := u 0 * (-si) + u 1 * co
  have hsum : d0 ^ 2 + d1 ^ 2 = u 0 ^ 2 + u 1 ^ 2 := by
    calc d0 ^ 2 + d1 ^ 2 = (u 0 ^ 2 + u 1 ^ 2) * (co ^ 2 + si ^ 2) := by dsimp only [d0, d1]; ring
      _ = u 0 ^ 2 + u 1 ^ 2 := by rw [hcs, mul_one]
  have hpos_norm : 0 < u 0 ^ 2 + u 1 ^ 2 := by
    rcases hu with h0 | h1 <;> positivity
  have hd_ne : d0 ≠ 0 ∨ d1 ≠ 0 := by
    by_contra hall; push Not at hall
    rw [hall.1, hall.2] at hsum; linarith
  rcases hd_ne with hd0 | hd1
  · let ε : ℝ := min (1 / 2 - l0) (l0 + 1 / 2) / 2
    have hε : 0 < ε := div_pos (lt_min (by linarith [hx.1.2]) (by linarith [hx.1.1])) (by norm_num)
    let sgn : ℝ := if 0 < d0 then 1 else -1
    let y : Fin 2 → ℝ := vec2 (x 0 + sgn * ε * co) (x 1 + sgn * ε * si)
    have hy_in : y ∈ q.closedRegion := by
      simp only [UnitSquare.closedRegion, Set.mem_ofPred_eq, abs_le, y, vec2_0, vec2_1]
      have hu_y : co * (x 0 + sgn * ε * co - q.center 0) + si * (x 1 + sgn * ε * si - q.center 1) =
          l0 + sgn * ε := by
        calc co * (x 0 + sgn * ε * co - q.center 0) + si * (x 1 + sgn * ε * si - q.center 1)
            = l0 + sgn * ε * (co ^ 2 + si ^ 2) := by dsimp only [l0]; ring
          _ = l0 + sgn * ε := by rw [hcs, mul_one]
      have hv_y : -si * (x 0 + sgn * ε * co - q.center 0) + co * (x 1 + sgn * ε * si - q.center 1) =
          l1 := by dsimp only [l1]; ring
      change (-(1 / 2 : ℝ) ≤ co * (x 0 + sgn * ε * co - q.center 0) + si * (x 1 + sgn * ε * si - q.center 1) ∧
          co * (x 0 + sgn * ε * co - q.center 0) + si * (x 1 + sgn * ε * si - q.center 1) ≤ 1 / 2) ∧
          (-(1 / 2 : ℝ) ≤ -si * (x 0 + sgn * ε * co - q.center 0) + co * (x 1 + sgn * ε * si - q.center 1) ∧
          -si * (x 0 + sgn * ε * co - q.center 0) + co * (x 1 + sgn * ε * si - q.center 1) ≤ 1 / 2)
      rw [hu_y, hv_y]
      have hε1 : ε ≤ 1 / 2 - l0 := by
        dsimp only [ε]; have := min_le_left (1 / 2 - l0) (l0 + 1 / 2); linarith
      have hε2 : ε ≤ l0 + 1 / 2 := by
        dsimp only [ε]; have := min_le_right (1 / 2 - l0) (l0 + 1 / 2); linarith
      have hsgn : sgn = 1 ∨ sgn = -1 := by dsimp only [sgn]; split_ifs <;> simp
      refine ⟨?_, ⟨hx.2.1.le, hx.2.2.le⟩⟩
      rcases hsgn with hs | hs <;> rw [hs] <;> constructor <;> linarith
    have hyle : dot2 u y ≤ c := hsub hy_in
    have hdot_y : dot2 u y = dot2 u x + sgn * ε * d0 := by
      unfold dot2; simp only [y, vec2_0, vec2_1]; dsimp only [d0]; ring
    have hstep : 0 < sgn * ε * d0 := by
      dsimp only [sgn]; split_ifs with hgt
      · positivity
      · have hlt : d0 < 0 := lt_of_le_of_ne (not_lt.mp hgt) hd0
        nlinarith
    change dot2 u x < c; linarith
  · let ε : ℝ := min (1 / 2 - l1) (l1 + 1 / 2) / 2
    have hε : 0 < ε := div_pos (lt_min (by linarith [hx.2.2]) (by linarith [hx.2.1])) (by norm_num)
    let sgn : ℝ := if 0 < d1 then 1 else -1
    let y : Fin 2 → ℝ := vec2 (x 0 + sgn * ε * (-si)) (x 1 + sgn * ε * co)
    have hy_in : y ∈ q.closedRegion := by
      simp only [UnitSquare.closedRegion, Set.mem_ofPred_eq, abs_le, y, vec2_0, vec2_1]
      have hu_y : co * (x 0 + sgn * ε * (-si) - q.center 0) + si * (x 1 + sgn * ε * co - q.center 1) =
          l0 := by dsimp only [l0]; ring
      have hv_y : -si * (x 0 + sgn * ε * (-si) - q.center 0) + co * (x 1 + sgn * ε * co - q.center 1) =
          l1 + sgn * ε := by
        calc -si * (x 0 + sgn * ε * (-si) - q.center 0) + co * (x 1 + sgn * ε * co - q.center 1)
            = l1 + sgn * ε * (co ^ 2 + si ^ 2) := by dsimp only [l1]; ring
          _ = l1 + sgn * ε := by rw [hcs, mul_one]
      change (-(1 / 2 : ℝ) ≤ co * (x 0 + sgn * ε * (-si) - q.center 0) + si * (x 1 + sgn * ε * co - q.center 1) ∧
          co * (x 0 + sgn * ε * (-si) - q.center 0) + si * (x 1 + sgn * ε * co - q.center 1) ≤ 1 / 2) ∧
          (-(1 / 2 : ℝ) ≤ -si * (x 0 + sgn * ε * (-si) - q.center 0) + co * (x 1 + sgn * ε * co - q.center 1) ∧
          -si * (x 0 + sgn * ε * (-si) - q.center 0) + co * (x 1 + sgn * ε * co - q.center 1) ≤ 1 / 2)
      rw [hu_y, hv_y]
      have hε1 : ε ≤ 1 / 2 - l1 := by
        dsimp only [ε]; have := min_le_left (1 / 2 - l1) (l1 + 1 / 2); linarith
      have hε2 : ε ≤ l1 + 1 / 2 := by
        dsimp only [ε]; have := min_le_right (1 / 2 - l1) (l1 + 1 / 2); linarith
      have hsgn : sgn = 1 ∨ sgn = -1 := by dsimp only [sgn]; split_ifs <;> simp
      refine ⟨⟨hx.1.1.le, hx.1.2.le⟩, ?_⟩
      rcases hsgn with hs | hs <;> rw [hs] <;> constructor <;> linarith
    have hyle : dot2 u y ≤ c := hsub hy_in
    have hdot_y : dot2 u y = dot2 u x + sgn * ε * d1 := by
      unfold dot2; simp only [y, vec2_0, vec2_1]; dsimp only [d1]; ring
    have hstep : 0 < sgn * ε * d1 := by
      dsimp only [sgn]; split_ifs with hgt
      · positivity
      · have hlt : d1 < 0 := lt_of_le_of_ne (not_lt.mp hgt) hd1
        nlinarith
    change dot2 u x < c; linarith

theorem openRegion_strict_halfspace_ge (q : UnitSquare) {u : Fin 2 → ℝ}
    (hu : u 0 ≠ 0 ∨ u 1 ≠ 0) {c : ℝ}
    (hsub : q.closedRegion ⊆ {x : Fin 2 → ℝ | c ≤ dot2 u x}) :
    q.openRegion ⊆ {x : Fin 2 → ℝ | c < dot2 u x} := by
  have hnu : (-u) 0 ≠ 0 ∨ (-u) 1 ≠ 0 := by
    rcases hu with h0 | h1
    · left; simp [h0]
    · right; simp [h1]
  have hneg : q.closedRegion ⊆ {x : Fin 2 → ℝ | dot2 (-u) x ≤ -c} := fun x hx => by
    have hle : c ≤ dot2 u x := hsub hx
    change dot2 (-u) x ≤ -c
    unfold dot2 at hle ⊢; simp only [Pi.neg_apply]; linarith
  intro x hx
  have hlt : dot2 (-u) x < -c := openRegion_strict_halfspace q hnu hneg hx
  change c < dot2 u x
  unfold dot2 at hlt ⊢; simp only [Pi.neg_apply] at hlt; linarith

/-! ## Indexed 2D Region Packings and Combinators -/

/-- A finite indexed packing of closed unit squares inside `Ω ⊆ ℝ²` with pairwise disjoint
open interiors. -/
structure RegionPacking (Ω : Set (Fin 2 → ℝ)) where
  card : ℕ
  squares : Fin card → UnitSquare
  hIn : ∀ i : Fin card, (squares i).closedRegion ⊆ Ω
  hDisj : ∀ i j : Fin card, i ≠ j → Disjoint (squares i).openRegion (squares j).openRegion

theorem RegionPacking.squares_injective {Ω : Set (Fin 2 → ℝ)} (P : RegionPacking Ω) :
    Function.Injective P.squares := fun i j hij => by
  by_contra hne
  have hdisj := P.hDisj i j hne
  have hmem := (P.squares i).center_mem_openRegion
  rw [Set.disjoint_left] at hdisj
  exact hdisj hmem (hij ▸ hmem)

/-- Lossless conversion from `RegionPacking (box2D L)` to the public `Packing L`. -/
def RegionPacking.toPacking {L : ℝ} (P : RegionPacking (box2D L)) : Packing L where
  squares := Finset.univ.map ⟨P.squares, P.squares_injective⟩
  inBox q hq x hx := by
    rcases Finset.mem_map.mp hq with ⟨i, _, rfl⟩
    have hmem := P.hIn i ((P.squares i).openRegion_subset_closedRegion hx)
    have h0 := hmem 0 (Set.mem_univ 0)
    have h1 := hmem 1 (Set.mem_univ 1)
    exact ⟨h0.1, h0.2, h1.1, h1.2⟩
  pairwiseDisjoint q₁ hq₁ q₂ hq₂ hne := by
    rcases Finset.mem_map.mp (Finset.mem_coe.mp hq₁) with ⟨i, _, rfl⟩
    rcases Finset.mem_map.mp (Finset.mem_coe.mp hq₂) with ⟨j, _, rfl⟩
    exact P.hDisj i j (fun hij => hne (by simp [hij]))

theorem RegionPacking.toPacking_card {L : ℝ} (P : RegionPacking (box2D L)) :
    P.toPacking.squares.card = P.card := by
  simp [RegionPacking.toPacking]

/-- Empty region packing. -/
def RegionPacking.empty (Ω : Set (Fin 2 → ℝ)) : RegionPacking Ω where
  card := 0
  squares := Fin.elim0
  hIn i := Fin.elim0 i
  hDisj i := Fin.elim0 i

/-- Monotonicity of a region packing under `Ω₁ ⊆ Ω₂`. -/
def RegionPacking.mono {Ω₁ Ω₂ : Set (Fin 2 → ℝ)}
    (P : RegionPacking Ω₁) (hsub : Ω₁ ⊆ Ω₂) : RegionPacking Ω₂ where
  card := P.card
  squares := P.squares
  hIn i := (P.hIn i).trans hsub
  hDisj := P.hDisj

/-- Append two packings whose open square interiors are mutually disjoint. -/
def RegionPacking.append {Ω₁ Ω₂ Ω : Set (Fin 2 → ℝ)}
    (P₁ : RegionPacking Ω₁) (P₂ : RegionPacking Ω₂)
    (h1 : Ω₁ ⊆ Ω) (h2 : Ω₂ ⊆ Ω)
    (hSep : ∀ i : Fin P₁.card, ∀ j : Fin P₂.card,
      Disjoint (P₁.squares i).openRegion (P₂.squares j).openRegion) :
    RegionPacking Ω where
  card := P₁.card + P₂.card
  squares k :=
    if h : k.val < P₁.card then P₁.squares ⟨k.val, h⟩
    else P₂.squares ⟨k.val - P₁.card, by omega⟩
  hIn k := by
    split_ifs with h
    · exact (P₁.hIn _).trans h1
    · exact (P₂.hIn _).trans h2
  hDisj i j hij := by
    split_ifs with hi hj hj
    · exact P₁.hDisj _ _ (fun h => hij (Fin.ext (by simpa using congrArg Fin.val h)))
    · exact hSep _ _
    · exact (hSep _ _).symm
    · exact P₂.hDisj _ _ (fun h => hij (Fin.ext (by
        have hv : i.val - P₁.card = j.val - P₁.card := congrArg Fin.val h; omega)))

/-- Append two packings separated by a line `u · x ≤ c` vs `c ≤ u · x`. -/
def RegionPacking.appendHalfspace {Ω₁ Ω₂ Ω : Set (Fin 2 → ℝ)}
    (P₁ : RegionPacking Ω₁) (P₂ : RegionPacking Ω₂)
    (h1 : Ω₁ ⊆ Ω) (h2 : Ω₂ ⊆ Ω)
    {u : Fin 2 → ℝ} (hu : u 0 ≠ 0 ∨ u 1 ≠ 0) (c : ℝ)
    (hLe : Ω₁ ⊆ {x | dot2 u x ≤ c}) (hGe : Ω₂ ⊆ {x | c ≤ dot2 u x}) :
    RegionPacking Ω :=
  P₁.append P₂ h1 h2 fun i j => by
    rw [Set.disjoint_left]
    intro x hx1 hx2
    have hlt : dot2 u x < c :=
      openRegion_strict_halfspace (P₁.squares i) hu ((P₁.hIn i).trans hLe) hx1
    have hgt : c < dot2 u x :=
      openRegion_strict_halfspace_ge (P₂.squares j) hu ((P₂.hIn j).trans hGe) hx2
    linarith

/-- Glue a finite family of region packings indexed by `Fin n`. -/
def RegionPacking.glueFin {Ω : Set (Fin 2 → ℝ)} {n : ℕ}
    (Ωi : Fin n → Set (Fin 2 → ℝ))
    (Pi : ∀ k : Fin n, RegionPacking (Ωi k))
    (hIn : ∀ k : Fin n, Ωi k ⊆ Ω)
    (hSep : ∀ k₁ k₂ : Fin n, k₁ ≠ k₂ → ∀ i j,
      Disjoint ((Pi k₁).squares i).openRegion ((Pi k₂).squares j).openRegion) :
    { P : RegionPacking Ω // P.card = ∑ k : Fin n, (Pi k).card } :=
  let idxEquiv : Fin (∑ k : Fin n, (Pi k).card) ≃ (k : Fin n) × Fin (Pi k).card :=
    (Fintype.equivFinOfCardEq (by simp)).symm
  ⟨{ card := ∑ k : Fin n, (Pi k).card
     squares := fun idx => (Pi (idxEquiv idx).1).squares (idxEquiv idx).2
     hIn := fun idx => ((Pi _).hIn _).trans (hIn _)
     hDisj := fun i j hij => by
       have hp : idxEquiv i ≠ idxEquiv j := fun h => hij (idxEquiv.injective h)
       rcases h1 : idxEquiv i with ⟨k1, a1⟩
       rcases h2 : idxEquiv j with ⟨k2, a2⟩
       rw [h1, h2] at hp
       dsimp only
       by_cases hk : k1 = k2
       · subst hk
         exact (Pi k1).hDisj a1 a2 fun ha => hp (by rw [ha])
       · exact hSep k1 k2 hk a1 a2 }, rfl⟩

/-- Rigid translation of a 2D region packing by `v`. -/
def RegionPacking.translate {Ω : Set (Fin 2 → ℝ)}
    (v : Fin 2 → ℝ) (P : RegionPacking Ω) :
    RegionPacking ((fun x => x - v) ⁻¹' Ω) where
  card := P.card
  squares i := { center := (P.squares i).center + v, angle := (P.squares i).angle }
  hIn i x hx := by
    have hmem : x - v ∈ (P.squares i).closedRegion := by
      simp only [UnitSquare.closedRegion, Set.mem_ofPred_eq, Pi.sub_apply, Pi.add_apply] at hx ⊢
      have h0 : x 0 - v 0 - (P.squares i).center 0 = x 0 - ((P.squares i).center 0 + v 0) := by ring
      have h1 : x 1 - v 1 - (P.squares i).center 1 = x 1 - ((P.squares i).center 1 + v 1) := by ring
      rw [h0, h1]; exact hx
    exact P.hIn i hmem
  hDisj i j hij := by
    rw [Set.disjoint_left]; intro x hx1 hx2
    have hmem : ∀ k : Fin P.card,
        x ∈ ({ center := (P.squares k).center + v, angle := (P.squares k).angle } : UnitSquare).openRegion →
        x - v ∈ (P.squares k).openRegion := fun k hxk => by
      simp only [UnitSquare.openRegion, Set.mem_ofPred_eq, Pi.sub_apply, Pi.add_apply] at hxk ⊢
      have h0 : x 0 - v 0 - (P.squares k).center 0 = x 0 - ((P.squares k).center 0 + v 0) := by ring
      have h1 : x 1 - v 1 - (P.squares k).center 1 = x 1 - ((P.squares k).center 1 + v 1) := by ring
      rw [h0, h1]; exact hxk
    exact Set.disjoint_left.mp (P.hDisj i j hij) (hmem i hx1) (hmem j hx2)

/-- Proper 2D rigid motion `(x, y) ↦ (v 0 + c * x - s * y, v 1 + s * x + c * y)` applied to a
region packing (for any unit vector `(c, s)` with `c^2 + s^2 = 1`). -/
def RegionPacking.rigidMap {Ω₁ Ω₂ : Set (Fin 2 → ℝ)}
    (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) (v : Fin 2 → ℝ)
    (P : RegionPacking Ω₁)
    (hMap : ∀ p ∈ Ω₁, vec2 (v 0 + c * p 0 - s * p 1) (v 1 + s * p 0 + c * p 1) ∈ Ω₂) :
    RegionPacking Ω₂ :=
  let α : ℝ := angleOfUnitVec c s
  let mapPt : (Fin 2 → ℝ) → (Fin 2 → ℝ) := fun p =>
    vec2 (v 0 + c * p 0 - s * p 1) (v 1 + s * p 0 + c * p 1)
  let invPt : (Fin 2 → ℝ) → (Fin 2 → ℝ) := fun x =>
    vec2 (c * (x 0 - v 0) + s * (x 1 - v 1)) (-s * (x 0 - v 0) + c * (x 1 - v 1))
  let mapSq : UnitSquare → UnitSquare := fun q =>
    { center := mapPt q.center, angle := q.angle + α }
  have hαc : Real.cos α = c := cos_angleOfUnitVec hcs
  have hαs : Real.sin α = s := sin_angleOfUnitVec hcs
  have hmap_inv : ∀ x : Fin 2 → ℝ, mapPt (invPt x) = x := fun x => by
    ext i
    fin_cases i
    · change v 0 + c * (c * (x 0 - v 0) + s * (x 1 - v 1)) -
        s * (-s * (x 0 - v 0) + c * (x 1 - v 1)) = x 0
      calc v 0 + c * (c * (x 0 - v 0) + s * (x 1 - v 1)) -
            s * (-s * (x 0 - v 0) + c * (x 1 - v 1))
          = v 0 + (c ^ 2 + s ^ 2) * (x 0 - v 0) := by ring
        _ = x 0 := by rw [hcs]; ring
    · change v 1 + s * (c * (x 0 - v 0) + s * (x 1 - v 1)) +
        c * (-s * (x 0 - v 0) + c * (x 1 - v 1)) = x 1
      calc v 1 + s * (c * (x 0 - v 0) + s * (x 1 - v 1)) +
            c * (-s * (x 0 - v 0) + c * (x 1 - v 1))
          = v 1 + (c ^ 2 + s ^ 2) * (x 1 - v 1) := by ring
        _ = x 1 := by rw [hcs]; ring
  have hcoords : ∀ (q : UnitSquare) (x : Fin 2 → ℝ),
      let y := invPt x
      Real.cos (mapSq q).angle * (x 0 - (mapSq q).center 0) +
          Real.sin (mapSq q).angle * (x 1 - (mapSq q).center 1) =
        Real.cos q.angle * (y 0 - q.center 0) + Real.sin q.angle * (y 1 - q.center 1) ∧
      -Real.sin (mapSq q).angle * (x 0 - (mapSq q).center 0) +
          Real.cos (mapSq q).angle * (x 1 - (mapSq q).center 1) =
        -Real.sin q.angle * (y 0 - q.center 0) + Real.cos q.angle * (y 1 - q.center 1) := fun q x => by
    dsimp only [mapSq, mapPt, invPt, vec2_0, vec2_1]
    rw [Real.cos_add, Real.sin_add, hαc, hαs]
    constructor
    · calc (Real.cos q.angle * c - Real.sin q.angle * s) *
              (x 0 - (v 0 + c * q.center 0 - s * q.center 1)) +
            (Real.sin q.angle * c + Real.cos q.angle * s) *
              (x 1 - (v 1 + s * q.center 0 + c * q.center 1))
          = Real.cos q.angle * (c * (x 0 - v 0) + s * (x 1 - v 1) - (c ^ 2 + s ^ 2) * q.center 0) +
            Real.sin q.angle * (-s * (x 0 - v 0) + c * (x 1 - v 1) - (c ^ 2 + s ^ 2) * q.center 1) := by ring
        _ = Real.cos q.angle * (c * (x 0 - v 0) + s * (x 1 - v 1) - q.center 0) +
            Real.sin q.angle * (-s * (x 0 - v 0) + c * (x 1 - v 1) - q.center 1) := by rw [hcs, one_mul, one_mul]
    · calc -(Real.sin q.angle * c + Real.cos q.angle * s) *
              (x 0 - (v 0 + c * q.center 0 - s * q.center 1)) +
            (Real.cos q.angle * c - Real.sin q.angle * s) *
              (x 1 - (v 1 + s * q.center 0 + c * q.center 1))
          = -Real.sin q.angle * (c * (x 0 - v 0) + s * (x 1 - v 1) - (c ^ 2 + s ^ 2) * q.center 0) +
            Real.cos q.angle * (-s * (x 0 - v 0) + c * (x 1 - v 1) - (c ^ 2 + s ^ 2) * q.center 1) := by ring
        _ = -Real.sin q.angle * (c * (x 0 - v 0) + s * (x 1 - v 1) - q.center 0) +
            Real.cos q.angle * (-s * (x 0 - v 0) + c * (x 1 - v 1) - q.center 1) := by rw [hcs, one_mul, one_mul]
  { card := P.card
    squares := fun i => mapSq (P.squares i)
    hIn := fun i x hx => by
      have hy : invPt x ∈ (P.squares i).closedRegion := by
        have hc := hcoords (P.squares i) x
        simp only [UnitSquare.closedRegion, Set.mem_ofPred_eq] at hx ⊢
        rw [← hc.1, ← hc.2]; exact hx
      rw [← hmap_inv x]
      exact hMap (invPt x) (P.hIn i hy)
    hDisj := fun i j hij => by
      rw [Set.disjoint_left]; intro x hxi hxj
      have hyi : invPt x ∈ (P.squares i).openRegion := by
        have hc := hcoords (P.squares i) x
        simp only [UnitSquare.openRegion, Set.mem_ofPred_eq] at hxi ⊢
        rw [← hc.1, ← hc.2]; exact hxi
      have hyj : invPt x ∈ (P.squares j).openRegion := by
        have hc := hcoords (P.squares j) x
        simp only [UnitSquare.openRegion, Set.mem_ofPred_eq] at hxj ⊢
        rw [← hc.1, ← hc.2]; exact hxj
      exact Set.disjoint_left.mp (P.hDisj i j hij) hyi hyj }

theorem RegionPacking.rigidMap_card {Ω₁ Ω₂ : Set (Fin 2 → ℝ)}
    (c s : ℝ) (hcs : c ^ 2 + s ^ 2 = 1) (v : Fin 2 → ℝ)
    (P : RegionPacking Ω₁)
    (hMap : ∀ p ∈ Ω₁, vec2 (v 0 + c * p 0 - s * p 1) (v 1 + s * p 0 + c * p 1) ∈ Ω₂) :
    (P.rigidMap c s hcs v hMap).card = P.card := rfl

/-- Axis-aligned integer grid packing of `[0, nx] × [0, ny]` with `nx * ny` unit squares. -/
def axisGrid2D (nx ny : ℕ) :
    { P : RegionPacking (Set.pi Set.univ ![Set.Icc (0 : ℝ) (nx : ℝ), Set.Icc (0 : ℝ) (ny : ℝ)]) //
      P.card = nx * ny } :=
  let e : Fin (nx * ny) ≃ Fin nx × Fin ny :=
    (Fintype.equivFinOfCardEq (by simp)).symm
  ⟨{ card := nx * ny
     squares := fun idx =>
       { center := vec2 (((e idx).1.val : ℝ) + 1 / 2) (((e idx).2.val : ℝ) + 1 / 2)
         angle := 0 }
     hIn := fun idx x hx a _ => by
       simp only [UnitSquare.closedRegion, Set.mem_ofPred_eq, Real.cos_zero, Real.sin_zero,
         one_mul, zero_mul, neg_zero, add_zero, zero_add, abs_le, vec2_0, vec2_1] at hx
       fin_cases a
       · change 0 ≤ x 0 ∧ x 0 ≤ (nx : ℝ)
         have hlt : ((e idx).1.val : ℝ) + 1 ≤ (nx : ℝ) := by exact_mod_cast (e idx).1.isLt
         have hnn : (0 : ℝ) ≤ ((e idx).1.val : ℝ) := Nat.cast_nonneg _
         exact ⟨by linarith [hx.1.1], by linarith [hx.1.2]⟩
       · change 0 ≤ x 1 ∧ x 1 ≤ (ny : ℝ)
         have hlt : ((e idx).2.val : ℝ) + 1 ≤ (ny : ℝ) := by exact_mod_cast (e idx).2.isLt
         have hnn : (0 : ℝ) ≤ ((e idx).2.val : ℝ) := Nat.cast_nonneg _
         exact ⟨by linarith [hx.2.1], by linarith [hx.2.2]⟩
     hDisj := fun i j hij => by
       rw [Set.disjoint_left]; intro x hxi hxj
       simp only [UnitSquare.openRegion, Set.mem_ofPred_eq, Real.cos_zero, Real.sin_zero,
         one_mul, zero_mul, neg_zero, add_zero, zero_add, abs_lt, vec2_0, vec2_1] at hxi hxj
       have hne : e i ≠ e j := fun h => hij (e.injective h)
       by_cases h1 : (e i).1 = (e j).1
       · have h2 : (e i).2.val ≠ (e j).2.val := fun hv => hne (Prod.ext h1 (Fin.ext hv))
         rcases lt_or_gt_of_ne h2 with hlt | hgt
         · have : ((e i).2.val : ℝ) + 1 ≤ ((e j).2.val : ℝ) := by exact_mod_cast hlt
           linarith [hxi.2.2, hxj.2.1]
         · have : ((e j).2.val : ℝ) + 1 ≤ ((e i).2.val : ℝ) := by exact_mod_cast hgt
           linarith [hxi.2.1, hxj.2.2]
       · have h1v : (e i).1.val ≠ (e j).1.val := fun hv => h1 (Fin.ext hv)
         rcases lt_or_gt_of_ne h1v with hlt | hgt
         · have : ((e i).1.val : ℝ) + 1 ≤ ((e j).1.val : ℝ) := by exact_mod_cast hlt
           linarith [hxi.1.2, hxj.1.1]
         · have : ((e j).1.val : ℝ) + 1 ≤ ((e i).1.val : ℝ) := by exact_mod_cast hgt
           linarith [hxi.1.1, hxj.1.2] }, rfl⟩

end SquarePacking.UpperBound
