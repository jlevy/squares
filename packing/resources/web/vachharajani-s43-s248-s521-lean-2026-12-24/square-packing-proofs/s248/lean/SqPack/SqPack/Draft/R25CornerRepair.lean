import SqPack.Draft.FundedAreaVolume
import SqPack.Draft.R25WallTail
import SqPack.Draft.R25WallAxis
import SqPack.MeasureCover

noncomputable section

open MeasureTheory Set

namespace SqPack.Funded.R25Repair

def width : ℝ := 371/50

def start (side : ℝ) (far : Bool) : ℝ := if far then side-width else 0

def tileRect (side : ℝ) (east north : Bool) :=
  rectangle (start side east) (start side east + width) (start side north) (start side north + width)

def pureStrip (side : ℝ) (tile : USq) : Prop :=
  (∀ point ∈ tile.closedSet, point 0 ∈ Ioo 6 (side-6)) ∨
  (∀ point ∈ tile.closedSet, point 1 ∈ Ioo 6 (side-6))

theorem reach {tile : USq} {point : Plane} (inside : point ∈ tile.closedSet) :
    |point 0-tile.x| < 71/100 ∧ |point 1-tile.y| < 71/100 := by
  obtain ⟨first, second⟩ := USq.mem_closedSet.mp inside
  have identity : (point 0-tile.x)^2+(point 1-tile.y)^2 = (tile.u point)^2+(tile.v point)^2 := by
    unfold USq.u USq.v
    linear_combination -((point 0-tile.x)^2+(point 1-tile.y)^2)*Real.sin_sq_add_cos_sq tile.angle
  have cap : (point 0-tile.x)^2+(point 1-tile.y)^2 ≤ 1/2 := by
    rw [identity]
    nlinarith only [mul_self_le_mul_self (abs_nonneg _) first, mul_self_le_mul_self (abs_nonneg _) second,
      sq_abs (tile.u point), sq_abs (tile.v point)]
  have small {delta : ℝ} (bound : delta^2 ≤ 1/2) : |delta| < 71/100 := by
    by_contra! bad
    nlinarith only [mul_self_le_mul_self (by norm_num : (0:ℝ) ≤ 71/100) bad, sq_abs delta, bound]
  exact ⟨small (by linarith [sq_nonneg (point 1-tile.y)]), small (by linarith [sq_nonneg (point 0-tile.x)])⟩

private theorem axis_chart {side center : ℝ} {tile : USq} (axis : Fin 2)
    (fits : tile.closedSet ⊆ box side) (bound : ∀ point ∈ tile.closedSet, |point axis-center| < 71/100) :
    (∀ point ∈ tile.closedSet, point axis ∈ Ioo 6 (side-6)) ∨
    ∃ far, ∀ point ∈ tile.closedSet, point axis ∈ Icc (start side far) (start side far+width) := by
  by_cases left : center ≤ 6+71/100
  · refine Or.inr ⟨false, ?_⟩
    intro point mem
    have near := (abs_lt.mp (bound point mem)).2
    exact ⟨(fits mem axis).1, by simp [start,width]; linarith⟩
  by_cases right : side-6-71/100 ≤ center
  · refine Or.inr ⟨true, ?_⟩
    intro point mem
    have near := (abs_lt.mp (bound point mem)).1
    exact ⟨by simp [start,width]; linarith, by simpa [start] using (fits mem axis).2⟩
  · left
    intro point mem
    obtain ⟨lower,upper⟩ := abs_lt.mp (bound point mem)
    exact ⟨by linarith,by linarith⟩

theorem chart {side : ℝ} {tile : USq} (fits : tile.closedSet ⊆ box side) :
    pureStrip side tile ∨ ∃ east north, tile.closedSet ⊆ tileRect side east north := by
  rcases axis_chart (center := tile.x) 0 fits (fun _ mem => (reach mem).1) with strip | ⟨east,xx⟩
  · exact Or.inl (Or.inl strip)
  rcases axis_chart (center := tile.y) 1 fits (fun _ mem => (reach mem).2) with strip | ⟨north,yy⟩
  · exact Or.inl (Or.inr strip)
  exact Or.inr ⟨east,north,fun point mem => ⟨xx point mem,yy point mem⟩⟩

theorem representative_window {side center : ℝ} (large : 15 ≤ side) (half : center ≤ side/2) :
    (∀ value : ℝ, |value-center| < 71/100 → value < 9) ∨
    ∃ shift : ℤ, 0 ≤ shift ∧ ∀ value : ℝ, |value-center| < 71/100 →
      value ∈ Ioo 6 (side-6) ∧ value-(shift:ℝ) ∈ Ioo 6 9 := by
  by_cases low : center ≤ 15/2
  · exact Or.inl (fun value near => by linarith [(abs_lt.mp near).2])
  · let shift := ⌊center-671/100⌋
    have left : (shift:ℝ) ≤ center-671/100 := Int.floor_le _
    have right : center-671/100 < (shift:ℝ)+1 := Int.lt_floor_add_one _
    refine Or.inr ⟨shift, Int.floor_nonneg.mpr (by linarith), ?_⟩
    intro value near
    obtain ⟨west,east⟩ := abs_lt.mp near
    exact ⟨⟨by linarith,by linarith⟩,⟨by linarith,by linarith⟩⟩

def patch (side : ℝ) (east north : Bool) : Measure Plane :=
  rectArea (start side east) (start side east+width) (start side north) (start side north+width)

def pads (side : ℝ) : Measure Plane :=
  (patch side false false + patch side false true) + (patch side true false + patch side true true)

theorem pads_total (side : ℝ) : pads side univ = 4 * (ENNReal.ofReal width)^2 := by
  simp only [pads, Measure.add_apply, patch, rectArea_total, add_sub_cancel_left]
  ring

theorem covers_corner {side : ℝ} {tile : USq} {east north : Bool}
    (inside : tile.closedSet ⊆ tileRect side east north) : 1 ≤ pads side tile.closedSet := by
  have first : 1 ≤ patch side east north tile.closedSet := rectArea_of_inside tile inside
  apply first.trans
  simp only [pads, Measure.add_apply]
  cases east <;> cases north
  · exact le_self_add.trans le_self_add
  · exact le_add_self.trans le_self_add
  · exact le_self_add.trans le_add_self
  · exact le_add_self.trans le_add_self

theorem optimal_of_repaired_wall {count size : ℕ} {raw : Measure Plane} {floor density : ENNReal}
    (grid : count ≤ size*size) (enough : 1 ≤ floor+density)
    (light : raw univ + density*(4*(ENNReal.ofReal width)^2) < count)
    (wall : ∀ tile : USq, tile.closedSet ⊆ box size → pureStrip size tile → 1 ≤ raw tile.closedSet)
    (corner : ∀ tile : USq, tile.closedSet ⊆ box size → ¬pureStrip size tile → floor ≤ raw tile.closedSet) :
    IsOptimal count size := by
  apply isOptimal_of_measure_cover (mass := raw + density • pads size) _ _ grid
  · intro tile fits
    simp only [Measure.add_apply, Measure.smul_apply, smul_eq_mul]
    by_cases pure : pureStrip size tile
    · exact (wall tile fits pure).trans le_self_add
    · obtain ⟨east,north,inside⟩ := (chart fits).resolve_left pure
      apply enough.trans (add_le_add (corner tile fits pure) ?_)
      simpa only [mul_one] using mul_le_mul_of_nonneg_left (covers_corner inside) (show 0 ≤ density from zero_le)
  · apply lt_of_le_of_lt (measure_mono (subset_univ _))
    simpa only [Measure.add_apply, Measure.smul_apply, smul_eq_mul, pads_total] using light

theorem funded_repair_budget (side : ℚ) :
    (184093672724 + (side-14)*23200002328)/(29000002910/29) + (side-58/5)^2 +
      4*(371/50)^2*(1-999383514/(29000002910/29)) < side^2-6 := by
  linarith only

#print axioms chart
#print axioms representative_window
#print axioms optimal_of_repaired_wall
#print axioms funded_repair_budget

end SqPack.Funded.R25Repair
