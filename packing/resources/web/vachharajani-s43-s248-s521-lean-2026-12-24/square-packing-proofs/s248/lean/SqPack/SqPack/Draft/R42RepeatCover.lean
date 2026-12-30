import SqPack.MeasureCover

open MeasureTheory

noncomputable section

/-! Round 42 (Fable): Astra's draft `R41RepeatCover` (round 41) with TWO PROOF REPAIRS and no change of any statement:
`coordinate_close` (its `simp` turned the squared goal into an absolute value that `nlinarith` could not close) and the last
line of `optimal_of_three` (`simpa only [pow_two]` left the two sides in different forms).  Namespace `RepeatCover42`
so that both files can stand in one tree.  Box receipt of the original: `jobs/leandraft42a` (rc=1, two errors). -/

namespace SqPack.RepeatCover42

def centerAt (tile : USq) : Plane := ![tile.x, tile.y]

theorem coordinate_close {tile : USq} {point : Plane} (inside : point ∈ tile.closedSet)
    (axis : Fin 2) : |point axis - centerAt tile axis| < 1 := by
  obtain ⟨horizontal, vertical⟩ := USq.mem_closedSet.mp inside
  have half : |(1 / 2 : ℝ)| = 1 / 2 := by norm_num
  have hu := sq_le_sq.mpr (horizontal.trans_eq half.symm)
  have hv := sq_le_sq.mpr (vertical.trans_eq half.symm)
  have energy : tile.u point ^ 2 + tile.v point ^ 2 =
      (point 0 - tile.x) ^ 2 + (point 1 - tile.y) ^ 2 := by
    unfold USq.u USq.v
    linear_combination ((point 0 - tile.x) ^ 2 + (point 1 - tile.y) ^ 2) * Real.cos_sq_add_sin_sq tile.angle
  have quarter : ((1 : ℝ) / 2) ^ 2 = 1 / 4 := by norm_num
  rw [quarter] at hu hv
  have total : (point 0 - tile.x) ^ 2 + (point 1 - tile.y) ^ 2 ≤ 1 / 2 := by
    rw [← energy]; linarith
  have first : (point 0 - tile.x) ^ 2 < 1 := by linarith [sq_nonneg (point 1 - tile.y)]
  have second : (point 1 - tile.y) ^ 2 < 1 := by linarith [sq_nonneg (point 0 - tile.x)]
  have zero : (point 0 - centerAt tile 0) ^ 2 < (1 : ℝ) ^ 2 := by
    rw [one_pow]; exact first
  have one : (point 1 - centerAt tile 1) ^ 2 < (1 : ℝ) ^ 2 := by
    rw [one_pow]; exact second
  have bound : (point axis - centerAt tile axis) ^ 2 < (1 : ℝ) ^ 2 := by
    fin_cases axis
    · exact zero
    · exact one
  simpa using sq_lt_sq.mp bound

theorem misses_one_closed_band (tile : USq) (axis : Fin 2) (start : ℝ) :
    (∀ point ∈ tile.closedSet, point axis < start + 3) ∨
    (∀ point ∈ tile.closedSet, start + 1 < point axis) := by
  by_cases near : centerAt tile axis ≤ start + 2
  · left; intro point inside
    linarith only [near, (abs_lt.mp (coordinate_close inside axis)).2]
  · right; intro point inside
    linarith only [lt_of_not_ge near, (abs_lt.mp (coordinate_close inside axis)).1]

def deletionShift (tile : USq) (start : ℝ) : Plane :=
  fun axis => if centerAt tile axis ≤ start + 2 then 0 else 1

def translatedBack (tile : USq) (shift : Plane) : USq :=
  ⟨tile.x - shift 0, tile.y - shift 1, tile.angle⟩

theorem translated_mem (tile : USq) (shift point : Plane) :
    point ∈ (translatedBack tile shift).closedSet ↔ (fun axis => point axis + shift axis) ∈ tile.closedSet := by
  have diff (axis : Fin 2) (center : ℝ) : point axis - (center - shift axis) = point axis + shift axis - center := by ring
  simp only [USq.mem_closedSet, USq.u, USq.v, translatedBack, diff]

theorem erased_fits {tile : USq} {start side : ℝ} (nonneg : 0 ≤ start) (last : start + 3 ≤ side)
    (fit : tile.closedSet ⊆ box (side + 1)) :
    (translatedBack tile (deletionShift tile start)).closedSet ⊆ box side := by
  intro point inside axis
  let shift := deletionShift tile start
  have mem := (translated_mem tile shift point).mp inside
  have bounds := fit mem axis
  have close := abs_lt.mp (coordinate_close mem axis)
  change 0 ≤ point axis + shift axis ∧ point axis + shift axis ≤ side + 1 at bounds
  change -(1 : ℝ) < point axis + shift axis - centerAt tile axis ∧
    point axis + shift axis - centerAt tile axis < 1 at close
  by_cases near : centerAt tile axis ≤ start + 2
  · have val : shift axis = 0 := if_pos near
    rw [val] at bounds close
    constructor <;> linarith
  · have val : shift axis = 1 := if_neg near
    rw [val] at bounds close
    constructor <;> linarith

theorem cost_of_initial_slope {initial slope : ℝ} {base extra : ℕ}
    (cheap : initial < (base : ℝ) ^ 2 - 7) (growth : slope ≤ 2 * (base : ℝ)) :
    initial + (extra : ℝ) * slope + (extra : ℝ) ^ 2 < ((base + extra : ℕ) : ℝ) ^ 2 - 7 := by
  push_cast
  nlinarith only [cheap, mul_le_mul_of_nonneg_left growth (Nat.cast_nonneg extra : (0 : ℝ) ≤ extra)]

theorem light_of_quadratic {initial slope : ℝ} {base extra : ℕ} {mass : Measure Plane}
    (start : 3 ≤ base) (cheap : initial < (base : ℝ) ^ 2 - 7) (growth : slope ≤ 2 * (base : ℝ))
    (paid : mass (box (base + extra : ℕ)) ≤
      ENNReal.ofReal (initial + (extra : ℝ) * slope + (extra : ℝ) ^ 2)) :
    mass (box (base + extra : ℕ)) < (((base + extra) ^ 2 - 7 : ℕ) : ENNReal) := by
  have nine : 9 ≤ (base + extra) ^ 2 := Nat.pow_le_pow_left (by omega : 3 ≤ base + extra) 2
  have positive : 0 < (base + extra) ^ 2 - 7 := by omega
  rw [← ENNReal.ofReal_natCast]
  apply paid.trans_lt ((ENNReal.ofReal_lt_ofReal_iff (Nat.cast_pos.mpr positive)).mpr ?_)
  rw [Nat.cast_sub (by omega : 7 ≤ (base + extra) ^ 2), Nat.cast_pow, Nat.cast_ofNat]
  exact cost_of_initial_slope cheap growth

theorem covers_of_three {base : ℕ} {mass : ℕ → Measure Plane}
    (first : ∀ extra < 3, IsMeasureCover (base + extra : ℕ) (mass extra))
    (erase : ∀ extra, 2 ≤ extra → ∀ tile : USq, tile.closedSet ⊆ box (base + (extra + 1) : ℕ) →
      ∃ previous : USq, previous.closedSet ⊆ box (base + extra : ℕ) ∧
        mass extra previous.closedSet ≤ mass (extra + 1) tile.closedSet)
    (extra : ℕ) : IsMeasureCover (base + extra : ℕ) (mass extra) := by
  induction extra with
  | zero => exact first 0 (by decide)
  | succ prior ih =>
    by_cases small : prior < 2
    · exact first _ (by omega)
    · intro tile fits
      obtain ⟨previous, inside, credit⟩ := erase prior (by omega) tile fits
      exact (ih previous inside).trans credit

theorem optimal_of_three {base : ℕ} {mass : ℕ → Measure Plane} {initial slope : ℝ}
    (start : 3 ≤ base) (cheap : initial < (base : ℝ) ^ 2 - 7) (growth : slope ≤ 2 * (base : ℝ))
    (first : ∀ extra < 3, IsMeasureCover (base + extra : ℕ) (mass extra))
    (erase : ∀ extra, 2 ≤ extra → ∀ tile : USq, tile.closedSet ⊆ box (base + (extra + 1) : ℕ) →
      ∃ previous : USq, previous.closedSet ⊆ box (base + extra : ℕ) ∧
        mass extra previous.closedSet ≤ mass (extra + 1) tile.closedSet)
    (paid : ∀ extra, mass extra (box (base + extra : ℕ)) ≤
      ENNReal.ofReal (initial + (extra : ℝ) * slope + (extra : ℝ) ^ 2))
    (extra : ℕ) : IsOptimal ((base + extra) ^ 2 - 7) (base + extra : ℕ) := by
  apply isOptimal_of_measure_cover (covers_of_three first erase extra) (light_of_quadratic start cheap growth (paid extra))
  exact (Nat.sub_le ((base + extra) ^ 2) 7).trans (pow_two (base + extra)).le

theorem repair_cost {count : ℕ} {side : ℝ} {fixed added : Measure Plane}
    (tiles : Fin count → USq) (fits : ∀ idx, (tiles idx).closedSet ⊆ box side)
    (apart : ∀ first second, first ≠ second → Disjoint (tiles first).closedSet (tiles second).closedSet)
    (cover : IsMeasureCover side (fixed + added)) :
    ∑ idx, (1 - fixed (tiles idx).closedSet) ≤ added (box side) := by
  have measurable (tile : USq) : MeasurableSet tile.closedSet := by
    have hor : Continuous fun point => tile.u point := by unfold USq.u; fun_prop
    have ver : Continuous fun point => tile.v point := by unfold USq.v; fun_prop
    exact ((isClosed_le hor.abs continuous_const).inter (isClosed_le ver.abs continuous_const)).measurableSet
  calc
    _ ≤ ∑ idx, added (tiles idx).closedSet := by
      apply Finset.sum_le_sum
      intro idx _
      apply tsub_le_iff_right.mpr
      simpa only [Measure.add_apply, add_comm] using cover (tiles idx) (fits idx)
    _ = added (⋃ idx ∈ (Finset.univ : Finset (Fin count)), (tiles idx).closedSet) := by
      rw [measure_biUnion_finset (s := Finset.univ) (f := fun idx => (tiles idx).closedSet)
        (fun first _ second _ ne => apart first second ne) (fun idx _ => measurable _)]
    _ ≤ added (box side) := measure_mono (Set.iUnion₂_subset fun idx _ => fits idx)

#print axioms coordinate_close
#print axioms misses_one_closed_band
#print axioms erased_fits
#print axioms cost_of_initial_slope
#print axioms light_of_quadratic
#print axioms covers_of_three
#print axioms optimal_of_three
#print axioms repair_cost

end SqPack.RepeatCover42
