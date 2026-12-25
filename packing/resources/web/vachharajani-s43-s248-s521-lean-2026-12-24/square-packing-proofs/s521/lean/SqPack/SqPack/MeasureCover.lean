import SqPack.Cover

open MeasureTheory

noncomputable section

namespace SqPack

def IsMeasureCover (side : ℝ) (mass : Measure Plane) : Prop :=
  ∀ tile : USq, tile.closedSet ⊆ box side → 1 ≤ mass tile.closedSet

private theorem measurable_closed_tile (tile : USq) : MeasurableSet tile.closedSet := by
  have horizontal : Continuous fun pos => tile.u pos := by unfold USq.u; fun_prop
  have vertical : Continuous fun pos => tile.v pos := by unfold USq.v; fun_prop
  exact ((isClosed_le horizontal.abs continuous_const).inter (isClosed_le vertical.abs continuous_const)).measurableSet

theorem not_packable_of_measure_cover {count : ℕ} {side target : ℝ} {mass : Measure Plane}
    (cover : IsMeasureCover target mass) (light : mass (box target) < count) (below : side < target) :
    ¬ Packable count side := by
  intro packing
  have positive : 0 < count := by
    by_contra! zero
    have eq := Nat.eq_zero_of_le_zero zero
    simp [eq] at light
  have pos : 0 < side := (Real.sqrt_pos.mpr (by exact_mod_cast positive)).trans_le (packing.sqrt_le positive)
  obtain ⟨tiles,fit,apart⟩ := packing
  let factor := target/side
  have grow : 1 < factor := (lt_div_iff₀ pos).mpr (by simpa using below)
  let grown := fun idx => (tiles idx).scaleCenter factor
  have fits (idx : Fin count) : (grown idx).closedSet ⊆ box target := by
    simpa [grown,factor,pos.ne'] using USq.scaleCenter_subset_box grow (fit idx)
  have disjoint (first second : Fin count) (ne : first ≠ second) :
      Disjoint (grown first).closedSet (grown second).closedSet := by
    exact Set.disjoint_left.mpr fun _ one two => Set.disjoint_left.mp (apart first second ne)
      (USq.inv_smul_mem_openSet grow one) (USq.inv_smul_mem_openSet grow two)
  apply light.not_ge
  calc
    (count : ENNReal) = ∑ _idx : Fin count, (1 : ENNReal) := by simp
    _ ≤ ∑ idx : Fin count, mass (grown idx).closedSet := Finset.sum_le_sum fun idx _ => cover _ (fits idx)
    _ = mass (⋃ idx ∈ (Finset.univ : Finset (Fin count)), (grown idx).closedSet) := by
      rw [measure_biUnion_finset (s := Finset.univ) (f := fun idx => (grown idx).closedSet)
        (fun first _ second _ ne => disjoint first second ne) (fun idx _ => measurable_closed_tile _)]
    _ ≤ mass (box target) := measure_mono (Set.iUnion₂_subset fun idx _ => fits idx)

theorem isOptimal_of_measure_cover {count size : ℕ} {mass : Measure Plane} (cover : IsMeasureCover size mass)
    (light : mass (box size) < count) (grid : count ≤ size*size) : IsOptimal count size := by
  refine ⟨packable_grid grid,fun side packing => ?_⟩
  by_contra! below
  exact not_packable_of_measure_cover cover light below packing

def centerDiscHit (tile : USq) (point : Plane) : Prop :=
  (point 0 - tile.x) ^ 2 + (point 1 - tile.y) ^ 2 ≤ 1 / 4

theorem closed_tile_of_center_disc {tile : USq} {point : Plane} (hit : centerDiscHit tile point) :
    point ∈ tile.closedSet := by
  have length : tile.u point ^ 2 + tile.v point ^ 2 = (point 0 - tile.x) ^ 2 + (point 1 - tile.y) ^ 2 := by
    unfold USq.u USq.v
    linear_combination ((point 0 - tile.x) ^ 2 + (point 1 - tile.y) ^ 2) * Real.cos_sq_add_sin_sq tile.angle
  change _ ≤ _ at hit
  have small : tile.u point ^ 2 + tile.v point ^ 2 ≤ (1 / 2 : ℝ) ^ 2 := by
    rw [length]; norm_num; exact hit
  apply USq.mem_closedSet.mpr
  constructor
  · simpa using sq_le_sq.mp (show tile.u point ^ 2 ≤ (1 / 2 : ℝ) ^ 2 by linarith [sq_nonneg (tile.v point)])
  · simpa using sq_le_sq.mp (show tile.v point ^ 2 ≤ (1 / 2 : ℝ) ^ 2 by linarith [sq_nonneg (tile.u point)])

open Classical in
def centerDiscCredit {count : ℕ} (tile : USq) (marks : Fin count → Plane) (weight : Fin count → ENNReal) :=
  ∑ idx, if centerDiscHit tile (marks idx) then weight idx else 0

theorem isOptimal_of_center_disc_cover {count size pieces : ℕ} {mass : Measure Plane}
    (marks : Fin pieces → Plane) (weight : Fin pieces → ENNReal)
    (cover : ∀ tile : USq, tile.closedSet ⊆ box size → 1 ≤ mass tile.closedSet + centerDiscCredit tile marks weight)
    (light : mass (box size) + ∑ idx, weight idx < count) (grid : count ≤ size * size) : IsOptimal count size := by
  classical
  let atoms := ∑ idx, weight idx • Measure.dirac (marks idx)
  have evaluate (region : Set Plane) : atoms region = ∑ idx, weight idx * Measure.dirac (marks idx) region := by
    simp [atoms, FunLike.coe_sum, Finset.sum_apply, FunLike.coe_smul, Pi.smul_apply, smul_eq_mul]
  apply isOptimal_of_measure_cover (mass := mass + atoms) _ _ grid
  · intro tile fits
    apply (cover tile fits).trans
    change _ ≤ mass tile.closedSet + atoms tile.closedSet
    rw [evaluate]; refine add_le_add le_rfl ?_; unfold centerDiscCredit
    apply Finset.sum_le_sum; intro idx _
    by_cases hit : centerDiscHit tile (marks idx)
    · simp [hit, Measure.dirac_apply_of_mem (closed_tile_of_center_disc hit)]
    · simp [hit]
  · change mass (box size) + atoms (box size) < _
    apply lt_of_le_of_lt _ light; refine add_le_add le_rfl ?_; rw [evaluate]
    apply Finset.sum_le_sum; intro idx _
    by_cases inside : marks idx ∈ box size <;> simp [Measure.dirac_apply, Set.indicator, inside]

end SqPack
