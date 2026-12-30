import SqPack.Squares

set_option linter.style.longLine false

/-!
# `openSet` is the topological interior of the closed square

`USq.interior_closedSet : interior s.closedSet = s.openSet`, and with it `isPacking_iff_interior`:
`IsPacking` says word for word "every square lies in `[0, L]²` and the interiors are pairwise
disjoint".
-/

noncomputable section

namespace SqPack

namespace USq

/-- Scaling a point about the centre of the square scales its first frame coordinate. -/
theorem u_scale (s : USq) (p : Plane) (t : ℝ) :
    s.u (![s.x, s.y] + t • (p - ![s.x, s.y])) = t * s.u p := by
  simp [u]
  have h0 : Matrix.vecHead p = p 0 := rfl
  have h1 : Matrix.vecHead (Matrix.vecTail p) = p 1 := rfl
  rw [h0, h1]
  ring

/-- Scaling a point about the centre of the square scales its second frame coordinate. -/
theorem v_scale (s : USq) (p : Plane) (t : ℝ) :
    s.v (![s.x, s.y] + t • (p - ![s.x, s.y])) = t * s.v p := by
  simp [v]
  have h0 : Matrix.vecHead p = p 0 := rfl
  have h1 : Matrix.vecHead (Matrix.vecTail p) = p 1 := rfl
  rw [h0, h1]
  ring

/-- The set `openSet` is exactly the topological interior of the closed square. -/
theorem interior_closedSet (s : USq) : interior s.closedSet = s.openSet := by
  refine Set.Subset.antisymm ?_ s.openSet_subset_interior
  intro p hp
  have hcont : Continuous fun t : ℝ => (![s.x, s.y] : Plane) + t • (p - ![s.x, s.y]) := by
    fun_prop
  have h1 : (![s.x, s.y] : Plane) + (1 : ℝ) • (p - ![s.x, s.y]) = p := by
    rw [one_smul]
    abel
  have hnhds : interior s.closedSet ∈ nhds ((![s.x, s.y] : Plane) + (1 : ℝ) • (p - ![s.x, s.y])) := by
    rw [h1]
    exact isOpen_interior.mem_nhds hp
  have hev : ∀ᶠ t : ℝ in nhds (1 : ℝ),
      (![s.x, s.y] : Plane) + t • (p - ![s.x, s.y]) ∈ interior s.closedSet :=
    (hcont.tendsto 1).eventually (Filter.eventually_mem_set.mpr hnhds)
  obtain ⟨ε, hε, hball⟩ := Metric.eventually_nhds_iff.mp hev
  have hdist : dist (1 + ε / 2) (1 : ℝ) < ε := by
    rw [Real.dist_eq, abs_lt]
    constructor <;> linarith
  have hmem : (![s.x, s.y] : Plane) + (1 + ε / 2) • (p - ![s.x, s.y]) ∈ s.closedSet :=
    interior_subset (hball hdist)
  obtain ⟨hu, hv⟩ := mem_closedSet.mp hmem
  have ht : |1 + ε / 2| = 1 + ε / 2 := abs_of_pos (by linarith)
  rw [u_scale, abs_mul, ht] at hu
  rw [v_scale, abs_mul, ht] at hv
  rw [mem_openSet]
  constructor
  · by_contra hcon
    have hge : 1 / 2 ≤ |s.u p| := not_lt.mp hcon
    have : (ε / 2) * (1 / 2) ≤ (ε / 2) * |s.u p| := mul_le_mul_of_nonneg_left hge (by linarith)
    linarith
  · by_contra hcon
    have hge : 1 / 2 ≤ |s.v p| := not_lt.mp hcon
    have : (ε / 2) * (1 / 2) ≤ (ε / 2) * |s.v p| := mul_le_mul_of_nonneg_left hge (by linarith)
    linarith

end USq

/-- `IsPacking`, word for word: every square lies in the container `[0, L]²` and the (topological) interiors
of two different squares are disjoint. -/
theorem isPacking_iff_interior {n : ℕ} {L : ℝ} (s : Fin n → USq) :
    IsPacking L s ↔ (∀ i, (s i).closedSet ⊆ box L) ∧
      ∀ i j, i ≠ j → Disjoint (interior (s i).closedSet) (interior (s j).closedSet) := by
  simp only [IsPacking, USq.interior_closedSet]

end SqPack
