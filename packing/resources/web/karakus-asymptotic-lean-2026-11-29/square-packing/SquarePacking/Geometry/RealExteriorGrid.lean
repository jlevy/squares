module

public import SquarePacking.Geometry.OrientationEnergy

/-! # Exterior grids for a real rectangle

Four translated integer grids fill the complement of the rectangle. Each grid
occupies a quadrant anchored at one of its corners. The anchors allow arbitrary
real side lengths while keeping the exterior waste and exterior inclination zero.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

inductive ExteriorQuadrant where
  | bottom | right | top | left
  deriving DecidableEq

instance : Fintype ExteriorQuadrant :=
  ⟨{.bottom, .right, .top, .left}, fun q => by cases q <;> decide⟩

namespace ExteriorQuadrant

/-- The two signs point outwards from the grid anchor. -/
def positiveAxes : ExteriorQuadrant → Bool × Bool
  | .bottom => (false, false)
  | .right => (true, false)
  | .top => (true, true)
  | .left => (false, true)

def anchor (q : ExteriorQuadrant) (a b : ℝ) : Point :=
  match q with
  | .bottom => (a, 0)
  | .right => (a, b)
  | .top => (0, b)
  | .left => (0, 0)

/-- Lower endpoint of the $n$th unit interval along an outward ray. -/
def rayIndex : Bool → ℕ → ℤ
  | true, n => n
  | false, n => Int.negSucc n

def gridIndex (q : ExteriorQuadrant) (z : ℕ × ℕ) : ℤ × ℤ :=
  (rayIndex q.positiveAxes.1 z.1, rayIndex q.positiveAxes.2 z.2)

def cell (q : ExteriorQuadrant) (a b : ℝ) (z : ℕ × ℕ) : UnitSquare :=
  (gridSquare (q.gridIndex z)).translate (q.anchor a b)

private def ray (rel : ℝ → ℝ → Prop) (positive : Bool) (x : ℝ) : Prop :=
  if positive then rel 0 x else rel x 0

private def region (q : ExteriorQuadrant) (rel : ℝ → ℝ → Prop) (a b : ℝ) : Set Point :=
  {p | ray rel q.positiveAxes.1 (p.1 - (q.anchor a b).1) ∧
    ray rel q.positiveAxes.2 (p.2 - (q.anchor a b).2)}

private theorem rayIndex_injective (s : Bool) : Function.Injective (rayIndex s) := by
  cases s <;> intro m n h <;> simpa [rayIndex] using h

private theorem open_ray_of_mem {s : Bool} {n : ℕ} {x : ℝ}
    (hx : x ∈ Ioo (rayIndex s n : ℝ) (rayIndex s n + 1)) : ray (· < ·) s x := by
  cases s <;> simp [rayIndex, ray] at hx ⊢ <;> linarith [hx.1, hx.2, Nat.cast_nonneg (α := ℝ) n]

private theorem closed_ray_of_mem {s : Bool} {n : ℕ} {x : ℝ}
    (hx : x ∈ Icc (rayIndex s n : ℝ) (rayIndex s n + 1)) : ray (· ≤ ·) s x := by
  cases s <;> simp [rayIndex, ray] at hx ⊢ <;> linarith [hx.1, hx.2, Nat.cast_nonneg (α := ℝ) n]

private theorem exists_cell_on_ray (s : Bool) (x : ℝ) (hx : ray (· ≤ ·) s x) :
    ∃ n : ℕ, x ∈ Icc (rayIndex s n : ℝ) (rayIndex s n + 1) := by
  cases s with
  | false =>
    have hneg : 0 ≤ -x := neg_nonneg.mpr hx
    refine ⟨⌊-x⌋₊, ?_⟩
    simp only [rayIndex, Int.cast_negSucc, Nat.cast_add, Nat.cast_one, mem_Icc]
    constructor <;> linarith [Nat.floor_le hneg, Nat.lt_floor_add_one (-x)]
  | true =>
    exact ⟨⌊x⌋₊, by simpa [rayIndex] using
      (show x ∈ Icc (⌊x⌋₊ : ℝ) (⌊x⌋₊ + 1) from ⟨Nat.floor_le hx, (Nat.lt_floor_add_one x).le⟩)⟩

private theorem openTile_subset_region (q : ExteriorQuadrant) (a b : ℝ) (z : ℕ × ℕ) :
    (q.cell a b z).openTile ⊆ q.region (· < ·) a b := by
  intro p hp
  rw [cell, UnitSquare.mem_openTile_translate, gridSquare_open] at hp
  exact ⟨open_ray_of_mem hp.1, open_ray_of_mem hp.2⟩

private theorem closedTile_subset_region (q : ExteriorQuadrant) (a b : ℝ) (z : ℕ × ℕ) :
    (q.cell a b z).closedTile ⊆ q.region (· ≤ ·) a b := by
  intro p hp
  rw [cell, UnitSquare.mem_closedTile_translate, gridSquare_closed] at hp
  exact ⟨closed_ray_of_mem hp.1, closed_ray_of_mem hp.2⟩

private theorem exists_cell_of_mem_region (q : ExteriorQuadrant) {a b : ℝ} {p : Point}
    (hp : p ∈ q.region (· ≤ ·) a b) : ∃ z, p ∈ (q.cell a b z).closedTile := by
  obtain ⟨i, hi⟩ := exists_cell_on_ray _ _ hp.1
  obtain ⟨j, hj⟩ := exists_cell_on_ray _ _ hp.2
  refine ⟨(i, j), ?_⟩
  rw [cell, UnitSquare.mem_closedTile_translate, gridSquare_closed]
  exact ⟨hi, hj⟩

private theorem disjoint_regions {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b)
    {q r : ExteriorQuadrant} (hne : q ≠ r) :
    Disjoint (q.region (· < ·) a b) (r.region (· < ·) a b) := by
  apply disjoint_left.mpr
  rintro p ⟨h₁, h₂⟩ ⟨h₃, h₄⟩
  cases q <;> cases r <;> first
    | exact hne rfl
    | simp [positiveAxes, anchor, ray] at h₁ h₂ h₃ h₄; linarith

private theorem regions_outside (q : ExteriorQuadrant) (a b : ℝ) :
    Disjoint (q.region (· < ·) a b) (rect a b) ∧
      Disjoint (q.region (· ≤ ·) a b) (Ioo 0 a ×ˢ Ioo 0 b) := by
  constructor <;> apply disjoint_left.mpr <;> rintro p ⟨hx, hy⟩ ⟨⟨hx₀, hx₁⟩, ⟨hy₀, hy₁⟩⟩ <;>
    cases q <;> simp [ray, anchor, positiveAxes] at hx hy <;> linarith

private theorem region_covers_complement {a b : ℝ} (ha : 0 ≤ a)
    {p : Point} (hp : p ∉ rect a b) : ∃ q : ExteriorQuadrant, p ∈ q.region (· ≤ ·) a b := by
  by_contra! h
  have h₁ := h bottom
  have h₂ := h right
  have h₃ := h top
  have h₄ := h left
  simp [region, ray, positiveAxes, anchor] at h₁ h₂ h₃ h₄
  apply hp
  change (0 ≤ p.1 ∧ p.1 ≤ a) ∧ (0 ≤ p.2 ∧ p.2 ≤ b)
  grind

theorem openTile_disjoint_rect (q : ExteriorQuadrant) (a b : ℝ) (z : ℕ × ℕ) :
    Disjoint (q.cell a b z).openTile (rect a b) :=
  (q.regions_outside a b).1.mono_left (q.openTile_subset_region a b z)

theorem exists_bottom_cell (a b : ℝ) {p : Point} (hx : p.1 ≤ a) (hy : p.2 ≤ 0) :
    ∃ z, p ∈ (bottom.cell a b z).closedTile := by
  apply bottom.exists_cell_of_mem_region
  simpa [region, ray, positiveAxes, anchor, sub_nonpos] using And.intro hx hy

theorem exists_left_cell (a b : ℝ) {p : Point} (hx : p.1 ≤ 0) (hy : 0 ≤ p.2) :
    ∃ z, p ∈ (left.cell a b z).closedTile := by
  apply left.exists_cell_of_mem_region
  simpa [region, ray, positiveAxes, anchor] using And.intro hx hy

theorem disjoint_cells {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) :
    Pairwise fun i j : ExteriorQuadrant × (ℕ × ℕ) =>
      Disjoint (i.1.cell a b i.2).openTile (j.1.cell a b j.2).openTile := by
  rintro ⟨q, z⟩ ⟨r, w⟩ hne
  by_cases h : q = r
  · subst r
    have hidx : q.gridIndex z ≠ q.gridIndex w := by
      intro e
      apply hne
      exact congrArg (Prod.mk q) (Prod.ext (rayIndex_injective _ (congrArg Prod.fst e))
        (rayIndex_injective _ (congrArg Prod.snd e)))
    exact disjoint_left.mpr fun _ hp hp' => disjoint_left.mp (gridSquare_disjoint hidx)
      ((UnitSquare.mem_openTile_translate ..).mp hp) ((UnitSquare.mem_openTile_translate ..).mp hp')
  · exact (disjoint_regions ha hb h).mono (q.openTile_subset_region a b z)
      (r.openTile_subset_region a b w)

end ExteriorQuadrant

/-- The pinwheel completion of an arbitrary real rectangle. -/
def Packing.pinwheelCompletion {ι : Type*} {a b : ℝ} (P : Packing ι a b) :
    ι ⊕ (ExteriorQuadrant × (ℕ × ℕ)) → UnitSquare := Sum.elim P.tile (fun z => z.1.cell a b z.2)

theorem Packing.pinwheelCompletion_disjoint {ι : Type*} {a b : ℝ} (P : Packing ι a b)
    (ha : 0 ≤ a) (hb : 0 ≤ b) :
    Pairwise fun i j =>
      Disjoint (P.pinwheelCompletion i).openTile (P.pinwheelCompletion j).openTile :=
  P.disjoint_with_exterior _ (fun z =>
    z.1.openTile_disjoint_rect a b z.2)
    (ExteriorQuadrant.disjoint_cells ha hb)

theorem Packing.pinwheelCompletion_tilted {ι : Type*} {a b : ℝ} (P : Packing ι a b)
    (i : ι ⊕ (ExteriorQuadrant × (ℕ × ℕ))) (hi : (P.pinwheelCompletion i).inclination ≠ 0) :
    (P.pinwheelCompletion i).openTile ⊆ rect a b := by
  cases i with
  | inl i => exact (P.tile i).openTile_subset_closedTile.trans (P.contained i)
  | inr z => exact (hi (gridSquare_inclination (z.1.gridIndex z.2))).elim

theorem Packing.volume_pinwheelCompletion_uncovered {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (ha : 0 ≤ a) :
    volume (⋃ i, (P.pinwheelCompletion i).closedTile)ᶜ = ENNReal.ofReal P.waste := by
  apply P.volume_uncovered_with_exterior ha (fun z : ExteriorQuadrant × (ℕ × ℕ) => z.1.cell a b z.2)
  · intro p hp
    obtain ⟨q, hq⟩ := ExteriorQuadrant.region_covers_complement ha hp
    obtain ⟨z, hz⟩ := q.exists_cell_of_mem_region hq
    exact ⟨(q, z), hz⟩
  · exact fun z => (z.1.regions_outside a b).2.mono_left (z.1.closedTile_subset_region a b z.2)

universe u

/-- The coarse bound $\sum_Q\vartheta_Q^2 ≤ C E^2$ for arbitrary nonnegative real sides. -/
theorem exists_realPacking_angularEnergy_bound :
    ∃ C > (0 : ℝ), ∀ (ι : Type u) [Fintype ι] {a b : ℝ} (P : Packing ι a b), 0 ≤ a → 0 ≤ b →
      P.angularEnergy ≤ C * P.waste ^ 2 := by
  obtain ⟨C, hC, h⟩ := exists_angularEnergy_bound_of_completion.{u, 0}
  exact ⟨C, hC, fun ι _ a b P ha hb => h ι P ha hb (ExteriorQuadrant × (ℕ × ℕ))
    (fun z => z.1.cell a b z.2) (P.pinwheelCompletion_disjoint ha hb) P.pinwheelCompletion_tilted
    (P.volume_pinwheelCompletion_uncovered ha)⟩

end SquarePacking
