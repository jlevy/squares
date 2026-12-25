import SqPack.Small

set_option linter.style.longLine false

/-!
# The cover principle (round 3): from a weighted point cover to `s(n) = k`

The certificate proofs of 2026 for grid cells all end in the same step. Let `P` be a finite set of points with
weights `w ≥ 0` such that **every closed unit square inside `[0, L₀]²` captures weight at least one**
(`IsCover L₀ P w`). If the total weight is below `n`, then `n` unit squares with disjoint interiors do not fit in
a square of side `L < L₀` (`not_packable_of_cover`): scale the centres by `L₀ / L > 1` and keep the angles; the
`n` closed unit squares so obtained lie in `[0, L₀]²` and are pairwise disjoint (a common point, scaled back,
would lie in two interiors), so they capture `n` units of weight from disjoint sets of points.

With the `k × k` grid this closes a grid cell (`isOptimal_of_cover`): a cover of `[0, k]²` of total weight below
`n ≤ k²` gives `IsOptimal n k`. The only thing a certificate has to supply is the premise `IsCover k P w`.

Control (`isOptimal_two_of_cover`, `isOptimal_three_of_cover`): the one-point cover `{(1, 1)}` of `[0, 2]²`
re-proves `s(2) = s(3) = 2` through this principle.
-/

noncomputable section

namespace SqPack

open Classical in
/-- The points of `P` that lie in the closed square `s`. -/
def USq.captured (s : USq) (P : Finset Plane) : Finset Plane := P.filter (fun p => p ∈ s.closedSet)

theorem USq.mem_captured {s : USq} {P : Finset Plane} {p : Plane} :
    p ∈ s.captured P ↔ p ∈ P ∧ p ∈ s.closedSet := by
  classical
  unfold USq.captured
  exact Finset.mem_filter

/-- The weight that the closed square `s` captures: the sum of `w p` over the points `p` of `P` in `s`. -/
def USq.mass (s : USq) (P : Finset Plane) (w : Plane → ℝ) : ℝ := ∑ p ∈ s.captured P, w p

/-- `(P, w)` is a cover of the box `[0, L₀]²`: the weights are nonnegative and every closed unit square inside
the box, at any position and any angle, captures weight at least one. -/
def IsCover (L₀ : ℝ) (P : Finset Plane) (w : Plane → ℝ) : Prop :=
  (∀ p ∈ P, 0 ≤ w p) ∧ ∀ s : USq, s.closedSet ⊆ box L₀ → 1 ≤ s.mass P w

/-- The unit square with the centre of `s` scaled by `c` and the same angle. -/
def USq.scaleCenter (c : ℝ) (s : USq) : USq := ⟨c * s.x, c * s.y, s.angle⟩

/-- A point of the closed unit square around the scaled centre, scaled back, lies in the interior of `s`
(for a scale factor above one). -/
theorem USq.inv_smul_mem_openSet {c : ℝ} (hc : 1 < c) {s : USq} {p : Plane}
    (hp : p ∈ (s.scaleCenter c).closedSet) : c⁻¹ • p ∈ s.openSet := by
  have hc0 : 0 < c := by linarith
  have hne : c ≠ 0 := ne_of_gt hc0
  have hu : (s.scaleCenter c).u p = c * s.u (c⁻¹ • p) := by
    change (p 0 - c * s.x) * Real.cos s.angle + (p 1 - c * s.y) * Real.sin s.angle =
      c * ((c⁻¹ * p 0 - s.x) * Real.cos s.angle + (c⁻¹ * p 1 - s.y) * Real.sin s.angle)
    linear_combination (-(p 0 * Real.cos s.angle + p 1 * Real.sin s.angle)) * (mul_inv_cancel₀ hne)
  have hv : (s.scaleCenter c).v p = c * s.v (c⁻¹ • p) := by
    change -(p 0 - c * s.x) * Real.sin s.angle + (p 1 - c * s.y) * Real.cos s.angle =
      c * (-(c⁻¹ * p 0 - s.x) * Real.sin s.angle + (c⁻¹ * p 1 - s.y) * Real.cos s.angle)
    linear_combination (p 0 * Real.sin s.angle - p 1 * Real.cos s.angle) * (mul_inv_cancel₀ hne)
  have key : ∀ a : ℝ, c * |a| ≤ 1 / 2 → |a| < 1 / 2 := by
    intro a ha
    by_contra hcon
    have h1 : 1 / 2 ≤ |a| := not_lt.mp hcon
    have h2 : 1 * |a| < c * |a| := mul_lt_mul_of_pos_right hc (by linarith)
    linarith
  rw [USq.mem_closedSet, hu, hv, abs_mul, abs_mul, abs_of_pos hc0] at hp
  rw [USq.mem_openSet]
  exact ⟨key _ hp.1, key _ hp.2⟩

/-- The closed unit square around the scaled centre lies in the scaled box. -/
theorem USq.scaleCenter_subset_box {c : ℝ} (hc : 1 < c) {s : USq} {L : ℝ} (h : s.closedSet ⊆ box L) :
    (s.scaleCenter c).closedSet ⊆ box (c * L) := by
  intro p hp
  have hc0 : 0 < c := by linarith
  have hq := mem_box.mp (h (s.openSet_subset_closedSet (USq.inv_smul_mem_openSet hc hp)))
  rw [mem_box]
  intro i
  have hi : 0 ≤ c⁻¹ * p i ∧ c⁻¹ * p i ≤ L := hq i
  have hpi : p i = c * (c⁻¹ * p i) := by
    rw [← mul_assoc, mul_inv_cancel₀ (ne_of_gt hc0), one_mul]
  constructor
  · rw [hpi]
    exact mul_nonneg hc0.le hi.1
  · rw [hpi]
    exact mul_le_mul_of_nonneg_left hi.2 hc0.le

/-- **The cover principle.** A cover of `[0, L₀]²` of total weight below `n` forbids every packing of `n` unit
squares in a square of side `L < L₀`. -/
theorem not_packable_of_cover {n : ℕ} {L₀ L : ℝ} {P : Finset Plane} {w : Plane → ℝ}
    (hc : IsCover L₀ P w) (hW : ∑ p ∈ P, w p < n) (hL : L < L₀) : ¬ Packable n L := by
  intro hpack
  have hn : 0 < n := by
    rcases Nat.eq_zero_or_pos n with h0 | h0
    · exfalso
      subst h0
      have h1 : (0 : ℝ) ≤ ∑ p ∈ P, w p := Finset.sum_nonneg hc.1
      simp only [Nat.cast_zero] at hW
      linarith
    · exact h0
  have hsq : Real.sqrt n ≤ L := hpack.sqrt_le hn
  have h1n : Real.sqrt 1 ≤ Real.sqrt n := Real.sqrt_le_sqrt (by exact_mod_cast hn)
  rw [Real.sqrt_one] at h1n
  have hL0 : 0 < L := by linarith
  have hc1 : 1 < L₀ / L := by
    rw [lt_div_iff₀ hL0]
    linarith
  have hcL : L₀ / L * L = L₀ := by
    field_simp
  obtain ⟨s, hin, hdis⟩ := hpack
  have hbox : ∀ i, ((s i).scaleCenter (L₀ / L)).closedSet ⊆ box L₀ := by
    intro i
    have h := USq.scaleCenter_subset_box hc1 (hin i)
    rwa [hcL] at h
  have hmass : ∀ i, 1 ≤ ((s i).scaleCenter (L₀ / L)).mass P w := fun i => hc.2 _ (hbox i)
  have hdisj : Set.PairwiseDisjoint (↑(Finset.univ : Finset (Fin n)))
      (fun i => ((s i).scaleCenter (L₀ / L)).captured P) := by
    intro i _ j _ hij
    change Disjoint (((s i).scaleCenter (L₀ / L)).captured P) (((s j).scaleCenter (L₀ / L)).captured P)
    rw [Finset.disjoint_left]
    intro p hp1 hp2
    have h1 := USq.inv_smul_mem_openSet hc1 (USq.mem_captured.mp hp1).2
    have h2 := USq.inv_smul_mem_openSet hc1 (USq.mem_captured.mp hp2).2
    exact Set.disjoint_left.mp (hdis i j hij) h1 h2
  have hsum : ∑ i : Fin n, ((s i).scaleCenter (L₀ / L)).mass P w ≤ ∑ p ∈ P, w p := by
    classical
    change ∑ i : Fin n, ∑ p ∈ ((s i).scaleCenter (L₀ / L)).captured P, w p ≤ ∑ p ∈ P, w p
    rw [← Finset.sum_biUnion hdisj]
    apply Finset.sum_le_sum_of_subset_of_nonneg
    · intro p hp
      obtain ⟨i, -, hpi⟩ := Finset.mem_biUnion.mp hp
      exact (USq.mem_captured.mp hpi).1
    · intro p hp _
      exact hc.1 p hp
  have hcount : (n : ℝ) ≤ ∑ i : Fin n, ((s i).scaleCenter (L₀ / L)).mass P w := by
    calc (n : ℝ) = ∑ _i : Fin n, (1 : ℝ) := by simp
      _ ≤ ∑ i : Fin n, ((s i).scaleCenter (L₀ / L)).mass P w := Finset.sum_le_sum (fun i _ => hmass i)
  linarith

/-- **A cover closes a grid cell.** A cover of `[0, k]²` of total weight below `n ≤ k²` gives `s(n) = k`. -/
theorem isOptimal_of_cover {n k : ℕ} {P : Finset Plane} {w : Plane → ℝ}
    (hc : IsCover (k : ℝ) P w) (hW : ∑ p ∈ P, w p < n) (hn : n ≤ k * k) : IsOptimal n (k : ℝ) := by
  refine ⟨packable_grid hn, fun L' h => ?_⟩
  by_contra hlt
  exact not_packable_of_cover hc hW (not_le.mp hlt) h

/-! ### Control: the one-point cover of `[0, 2]²` -/

/-- The closed form of `key_ineq` at `L = 2`: no strictness is needed. -/
theorem key_ineq_le {x y p q W : ℝ} (hW : W = (|p| + |q|) / 2)
    (hx0 : W ≤ x) (hx1 : x ≤ 2 - W) (hy0 : W ≤ y) (hy1 : y ≤ 2 - W) :
    (x - 1) * p + (y - 1) * q ≤ 1 / 2 := by
  have hA0 : 0 ≤ |p| := abs_nonneg p
  have hB0 : 0 ≤ |q| := abs_nonneg q
  have hX : |x - 1| ≤ 1 - W := by
    rw [abs_le]
    constructor <;> linarith
  have hY : |y - 1| ≤ 1 - W := by
    rw [abs_le]
    constructor <;> linarith
  have h1 : (x - 1) * p ≤ |x - 1| * |p| := by
    rw [← abs_mul]
    exact le_abs_self _
  have h2 : (y - 1) * q ≤ |y - 1| * |q| := by
    rw [← abs_mul]
    exact le_abs_self _
  have h3 : |x - 1| * |p| ≤ (1 - W) * |p| := mul_le_mul_of_nonneg_right hX hA0
  have h4 : |y - 1| * |q| ≤ (1 - W) * |q| := mul_le_mul_of_nonneg_right hY hB0
  have h6 : (1 - W) * (|p| + |q|) ≤ 1 / 2 := by
    rw [hW]
    nlinarith [sq_nonneg (|p| + |q| - 1)]
  nlinarith [h1, h2, h3, h4, h6]

/-- Every closed unit square inside `[0, 2]²` contains the centre `(1, 1)` (a zero-margin fact: the four grid
squares have it as a corner). -/
theorem USq.center_mem_closedSet_of_subset_box_two {s : USq} (h : s.closedSet ⊆ box 2) :
    (![1, 1] : Plane) ∈ s.closedSet := by
  obtain ⟨hx0, hx1, hy0, hy1⟩ := center_bounds h
  have k1 := key_ineq_le (p := Real.cos s.angle) (q := Real.sin s.angle) rfl hx0 hx1 hy0 hy1
  have k2 := key_ineq_le (p := -Real.cos s.angle) (q := -Real.sin s.angle)
    (by rw [abs_neg, abs_neg]) hx0 hx1 hy0 hy1
  have k3 := key_ineq_le (p := -Real.sin s.angle) (q := Real.cos s.angle)
    (by rw [abs_neg, add_comm]) hx0 hx1 hy0 hy1
  have k4 := key_ineq_le (p := Real.sin s.angle) (q := -Real.cos s.angle)
    (by rw [abs_neg, add_comm]) hx0 hx1 hy0 hy1
  change |(1 - s.x) * Real.cos s.angle + (1 - s.y) * Real.sin s.angle| ≤ 1 / 2 ∧
    |-(1 - s.x) * Real.sin s.angle + (1 - s.y) * Real.cos s.angle| ≤ 1 / 2
  rw [abs_le, abs_le]
  refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩⟩ <;> linarith

/-- The point `(1, 1)` with weight one is a cover of `[0, 2]²`. -/
theorem isCover_two : IsCover 2 {(![1, 1] : Plane)} (fun _ => 1) := by
  refine ⟨fun _ _ => zero_le_one, fun s h => ?_⟩
  have hmem : (![1, 1] : Plane) ∈ s.captured {(![1, 1] : Plane)} :=
    USq.mem_captured.mpr ⟨Finset.mem_singleton_self _, USq.center_mem_closedSet_of_subset_box_two h⟩
  have hcap : s.captured {(![1, 1] : Plane)} = {(![1, 1] : Plane)} := by
    apply Finset.Subset.antisymm
    · intro p hp
      exact (USq.mem_captured.mp hp).1
    · exact Finset.singleton_subset_iff.mpr hmem
  simp [USq.mass, hcap]

/-- Control: `s(2) = 2` once more, now through the cover principle. -/
theorem isOptimal_two_of_cover : IsOptimal 2 2 := by
  have h := isOptimal_of_cover (n := 2) (k := 2) (P := {(![1, 1] : Plane)}) (w := fun _ => 1)
    (by exact_mod_cast isCover_two) (by simp) (by norm_num)
  exact_mod_cast h

/-- Control: `s(3) = 2` through the cover principle. -/
theorem isOptimal_three_of_cover : IsOptimal 3 2 := by
  have h := isOptimal_of_cover (n := 3) (k := 2) (P := {(![1, 1] : Plane)}) (w := fun _ => 1)
    (by exact_mod_cast isCover_two) (by simp) (by norm_num)
  exact_mod_cast h

end SqPack
