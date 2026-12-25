import Mathlib

/-!
# Squares in squares: the formal statement

The competition (see `ref/metric.py`): for a given `n`, a submission is `n` rows `x, y, angle`; row `i` is the
unit square with centre `(x, y)` turned by `angle` radians, whose corners are
`(x, y) ± (1/2) (cos angle, sin angle) ± (1/2) (-sin angle, cos angle)`. No two squares may overlap (touching
is allowed) and the measured side `L` is the side of the smallest axis-parallel square that holds all corners.

Here:
* `USq`           : a unit square as the triple `x, y, angle`;
* `USq.closedSet` : the square as a closed subset of the plane; `USq.openSet` : its interior;
* `box L`         : the container `[0, L]²`;
* `IsPacking L s` : the family `s` of `n` unit squares lies in `box L` and the interiors are pairwise disjoint;
* `Packable n L`  : there is such a family;
* `IsOptimal n L` : `L` is the least side for which `n` unit squares can be packed, that is `s(n) = L`.

In exact real geometry the measured side is invariant under translations. A family with bounding extents
`(ex, ey)` can be moved into `[0, max ex ey]²`, so `IsOptimal n L` is about the least exact bounding side.
It does not assert that the finite-precision scorer accepts exactly these packings or returns this real number.
-/

set_option linter.style.longLine false

noncomputable section

namespace SqPack

/-- The plane `ℝ²`. A point `p` has the coordinates `p 0` (its x) and `p 1` (its y). -/
abbrev Plane : Type := Fin 2 → ℝ

/-- A unit square, given as a row of a submission: the centre `(x, y)` and the rotation `angle` in radians
(any real number). -/
structure USq where
  /-- the x coordinate of the centre -/
  x : ℝ
  /-- the y coordinate of the centre -/
  y : ℝ
  /-- the rotation angle, in radians -/
  angle : ℝ

namespace USq

/-- The coordinate of the point `p` in the frame of the square `s`: along the first side direction
`(cos angle, sin angle)`, measured from the centre. -/
def u (s : USq) (p : Plane) : ℝ :=
  (p 0 - s.x) * Real.cos s.angle + (p 1 - s.y) * Real.sin s.angle

/-- The coordinate of the point `p` along the second side direction `(-sin angle, cos angle)` of `s`,
measured from the centre. -/
def v (s : USq) (p : Plane) : ℝ :=
  -(p 0 - s.x) * Real.sin s.angle + (p 1 - s.y) * Real.cos s.angle

/-- The square as a closed set: both frame coordinates are at most `1/2` in absolute value. -/
def closedSet (s : USq) : Set Plane := {p | |s.u p| ≤ 1 / 2 ∧ |s.v p| ≤ 1 / 2}

/-- The interior of the square: both frame coordinates are less than `1/2` in absolute value. -/
def openSet (s : USq) : Set Plane := {p | |s.u p| < 1 / 2 ∧ |s.v p| < 1 / 2}

theorem mem_closedSet {s : USq} {p : Plane} : p ∈ s.closedSet ↔ |s.u p| ≤ 1 / 2 ∧ |s.v p| ≤ 1 / 2 :=
  Iff.rfl

theorem mem_openSet {s : USq} {p : Plane} : p ∈ s.openSet ↔ |s.u p| < 1 / 2 ∧ |s.v p| < 1 / 2 :=
  Iff.rfl

theorem openSet_subset_closedSet (s : USq) : s.openSet ⊆ s.closedSet := by
  intro p hp
  rw [mem_openSet] at hp
  rw [mem_closedSet]
  exact ⟨le_of_lt hp.1, le_of_lt hp.2⟩

/-- The link to the corner formula of the metric: the closed square is the set of the points
`(x, y) + a (cos angle, sin angle) + b (-sin angle, cos angle)` with `|a| ≤ 1/2` and `|b| ≤ 1/2`
(the four corners are `a, b = ± 1/2`). -/
theorem mem_closedSet_iff_exists (s : USq) (p : Plane) :
    p ∈ s.closedSet ↔ ∃ a b : ℝ, |a| ≤ 1 / 2 ∧ |b| ≤ 1 / 2 ∧
      p 0 = s.x + a * Real.cos s.angle - b * Real.sin s.angle ∧
      p 1 = s.y + a * Real.sin s.angle + b * Real.cos s.angle := by
  constructor
  · intro h
    rw [mem_closedSet] at h
    refine ⟨s.u p, s.v p, h.1, h.2, ?_, ?_⟩
    · unfold u v
      linear_combination (s.x - p 0) * Real.sin_sq_add_cos_sq s.angle
    · unfold u v
      linear_combination (s.y - p 1) * Real.sin_sq_add_cos_sq s.angle
  · rintro ⟨a, b, ha, hb, h0, h1⟩
    have hu : s.u p = a := by
      unfold u
      linear_combination Real.cos s.angle * h0 + Real.sin s.angle * h1
        + a * Real.sin_sq_add_cos_sq s.angle
    have hv : s.v p = b := by
      unfold v
      linear_combination (-Real.sin s.angle) * h0 + Real.cos s.angle * h1
        + b * Real.sin_sq_add_cos_sq s.angle
    rw [mem_closedSet, hu, hv]
    exact ⟨ha, hb⟩

/-- The same for the interior: strict inequalities. -/
theorem mem_openSet_iff_exists (s : USq) (p : Plane) :
    p ∈ s.openSet ↔ ∃ a b : ℝ, |a| < 1 / 2 ∧ |b| < 1 / 2 ∧
      p 0 = s.x + a * Real.cos s.angle - b * Real.sin s.angle ∧
      p 1 = s.y + a * Real.sin s.angle + b * Real.cos s.angle := by
  constructor
  · intro h
    rw [mem_openSet] at h
    refine ⟨s.u p, s.v p, h.1, h.2, ?_, ?_⟩
    · unfold u v
      linear_combination (s.x - p 0) * Real.sin_sq_add_cos_sq s.angle
    · unfold u v
      linear_combination (s.y - p 1) * Real.sin_sq_add_cos_sq s.angle
  · rintro ⟨a, b, ha, hb, h0, h1⟩
    have hu : s.u p = a := by
      unfold u
      linear_combination Real.cos s.angle * h0 + Real.sin s.angle * h1
        + a * Real.sin_sq_add_cos_sq s.angle
    have hv : s.v p = b := by
      unfold v
      linear_combination (-Real.sin s.angle) * h0 + Real.cos s.angle * h1
        + b * Real.sin_sq_add_cos_sq s.angle
    rw [mem_openSet, hu, hv]
    exact ⟨ha, hb⟩

/-- The centre lies in the square. -/
theorem center_mem_closedSet (s : USq) : ![s.x, s.y] ∈ s.closedSet := by
  have hu : s.u ![s.x, s.y] = 0 := by simp [u]
  have hv : s.v ![s.x, s.y] = 0 := by simp [v]
  rw [mem_closedSet, hu, hv]
  norm_num

end USq

/-- The container: the axis-parallel square `[0, L]²`. -/
def box (L : ℝ) : Set Plane := {p | ∀ i, 0 ≤ p i ∧ p i ≤ L}

theorem mem_box {L : ℝ} {p : Plane} : p ∈ box L ↔ ∀ i, 0 ≤ p i ∧ p i ≤ L :=
  Iff.rfl

theorem box_mono {L L' : ℝ} (h : L ≤ L') : box L ⊆ box L' := by
  intro p hp
  rw [mem_box] at hp ⊢
  intro i
  exact ⟨(hp i).1, le_trans (hp i).2 h⟩

/-- `s` is a packing of `n` unit squares in `[0, L]²`: every square lies in the container, and the interiors
of two different squares are disjoint. -/
def IsPacking {n : ℕ} (L : ℝ) (s : Fin n → USq) : Prop :=
  (∀ i, (s i).closedSet ⊆ box L) ∧ ∀ i j, i ≠ j → Disjoint (s i).openSet (s j).openSet

/-- `n` unit squares can be packed in a square of side `L`. -/
def Packable (n : ℕ) (L : ℝ) : Prop :=
  ∃ s : Fin n → USq, IsPacking L s

/-- `L` is the least side of a square in which `n` unit squares can be packed: `s(n) = L`. -/
def IsOptimal (n : ℕ) (L : ℝ) : Prop :=
  Packable n L ∧ ∀ L' : ℝ, Packable n L' → L ≤ L'

theorem isOptimal_iff_isLeast {n : ℕ} {L : ℝ} :
    IsOptimal n L ↔ IsLeast {L' : ℝ | Packable n L'} L :=
  ⟨fun h => ⟨h.1, fun _ ha => h.2 _ ha⟩, fun h => ⟨h.1, fun _ ha => h.2 ha⟩⟩

/-- There is at most one optimal side. -/
theorem IsOptimal.unique {n : ℕ} {L L' : ℝ} (h : IsOptimal n L) (h' : IsOptimal n L') : L = L' :=
  le_antisymm (h.2 L' h'.1) (h'.2 L h.1)

/-- A larger container still holds the packing. -/
theorem Packable.mono {n : ℕ} {L L' : ℝ} (h : Packable n L) (hL : L ≤ L') : Packable n L' := by
  obtain ⟨s, hin, hdis⟩ := h
  refine ⟨s, ?_, hdis⟩
  intro i
  exact (hin i).trans (box_mono hL)

/-- A container that holds at least one unit square has a nonnegative side. -/
theorem Packable.nonneg {n : ℕ} {L : ℝ} (h : Packable n L) (hn : 0 < n) : 0 ≤ L := by
  obtain ⟨s, hin, -⟩ := h
  have hc := mem_box.mp (hin ⟨0, hn⟩ (s ⟨0, hn⟩).center_mem_closedSet)
  exact le_trans (hc 0).1 (hc 0).2

end SqPack
