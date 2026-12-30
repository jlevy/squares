import SqPack.Draft.R42RepeatCover

open MeasureTheory Set

noncomputable section

namespace SqPack.Painted42

open RepeatCover42

inductive Band where
  | left (distance : ℝ)
  | phase (position : ℝ)
  | right (distance : ℝ)

def marker (depth side coordinate : ℝ) : Band :=
  if coordinate ≤ depth then .left coordinate
  else if side - depth ≤ coordinate then .right (side - coordinate)
  else .phase (Int.fract coordinate)

abbrev Lattice := Fin 2 → ℤ

def displacement (index : Lattice) : Plane := fun axis => (index axis : ℝ)

def place (index : Lattice) (point : Plane) : Plane := point + displacement index

def signature (depth side : ℕ) (point : Plane) : Fin 2 → Band :=
  fun axis => marker depth side (point axis)

theorem coordinate_chart {depth side : ℕ} (wide : 2 * depth + 2 ≤ side)
    (tile : USq) (fits : tile.closedSet ⊆ box side) (axis : Fin 2) :
    ∃ shift : ℤ, ∀ point ∈ tile.closedSet,
      0 ≤ point axis - shift ∧ point axis - shift ≤ (2 * (depth : ℝ) + 3) ∧
      marker depth (2 * (depth : ℝ) + 3) (point axis - shift) = marker depth side (point axis) := by
  have room : 2 * (depth : ℝ) + 2 ≤ side := by exact_mod_cast wide
  have diameter {one two : Plane} (first : one ∈ tile.closedSet) (second : two ∈ tile.closedSet) :
      one axis < two axis + 2 := by
    linarith only [(abs_lt.mp (coordinate_close first axis)).2, (abs_lt.mp (coordinate_close second axis)).1]
  by_cases touches : ∃ point ∈ tile.closedSet, point axis ≤ depth
  · obtain ⟨edge, inside, near⟩ := touches
    refine ⟨0, fun point mem => ?_⟩
    have upper : point axis < (depth : ℝ) + 2 := by linarith only [diameter mem inside, near]
    have outside : ¬ (side : ℝ) - depth ≤ point axis := by linarith
    have outside' : ¬ 2 * (depth : ℝ) + 3 - depth ≤ point axis := by linarith
    simp only [Int.cast_zero, sub_zero]
    exact ⟨(fits mem axis).1, by linarith [Nat.cast_nonneg (α := ℝ) depth], by simp [marker,outside,outside']⟩
  · push_neg at touches
    by_cases far : ∃ point ∈ tile.closedSet, (side : ℝ) - depth ≤ point axis
    · obtain ⟨edge, inside, near⟩ := far
      let shift : ℤ := (side : ℤ) - (2 * (depth : ℤ) + 3)
      have cast : (shift : ℝ) = (side : ℝ) - (2 * (depth : ℝ) + 3) := by simp [shift]
      refine ⟨shift, fun point mem => ?_⟩
      have lower := diameter inside mem
      have old := touches point mem
      have after : (depth : ℝ) < point axis - shift := by rw [cast]; linarith
      have right : (2 * (depth : ℝ) + 3 - depth ≤ point axis - shift) ↔ (side : ℝ) - depth ≤ point axis := by
        rw [cast]; constructor <;> intro found <;> linarith
      refine ⟨(Nat.cast_nonneg depth).trans after.le, by rw [cast]; linarith [(fits mem axis).2], ?_⟩
      simp only [marker,not_le_of_gt after,not_le_of_gt old,if_false,right,Int.fract_sub_intCast]
      rw [cast]; congr 2 <;> ring
    · push_neg at far
      let shift : ℤ := ⌊centerAt tile axis - (depth : ℝ) - 1⌋
      have floorLo : (shift : ℝ) ≤ centerAt tile axis - depth - 1 := Int.floor_le _
      have floorHi : centerAt tile axis - depth - 1 < (shift : ℝ) + 1 := Int.lt_floor_add_one _
      refine ⟨shift, fun point mem => ?_⟩
      obtain ⟨low, high⟩ := abs_lt.mp (coordinate_close mem axis)
      have left : (depth : ℝ) < point axis - shift := by linarith
      have right : point axis - shift < 2 * (depth : ℝ) + 3 - depth := by linarith
      exact ⟨(Nat.cast_nonneg depth).trans left.le, by linarith [Nat.cast_nonneg (α := ℝ) depth], by
        simp [marker,not_le_of_gt left,not_le_of_gt right,not_le_of_gt (touches point mem),
          not_le_of_gt (far point mem),Int.fract_sub_intCast]⟩

theorem one_window {depth side : ℕ} (wide : 2 * depth + 2 ≤ side) (tile : USq)
    (fits : tile.closedSet ⊆ box side) : ∃ shift : Lattice,
    (translatedBack tile (displacement shift)).closedSet ⊆ box (2 * depth + 3 : ℕ) ∧
    ∀ point ∈ (translatedBack tile (displacement shift)).closedSet,
      signature depth (2 * depth + 3) point = signature depth side (place shift point) := by
  choose shift spec using coordinate_chart wide tile fits
  refine ⟨shift, ?_, ?_⟩
  · intro point mem axis
    have source := (translated_mem tile (displacement shift) point).mp mem
    have bounds := spec axis (place shift point) source
    constructor
    · simpa [place,displacement] using bounds.1
    · simpa [place,displacement] using bounds.2.1
  · intro point mem
    funext axis
    have source := (translated_mem tile (displacement shift) point).mp mem
    simpa [signature,place,displacement] using (spec axis (place shift point) source).2.2

abbrev Paint := (Fin 2 → Band) → Plane → ENNReal

def panel (seed : Measure Plane) (paint : Paint) (depth side : ℕ) (index : Lattice) : Measure Plane :=
  (seed.withDensity fun point => paint (signature depth side (place index point)) point).map (place index)

def board (seed : Measure Plane) (paint : Paint) (depth side : ℕ) : Measure Plane :=
  Measure.sum (panel seed paint depth side)

theorem region_mass {depth side refSide : ℕ} (seed : Measure Plane) (paint : Paint)
    {before after : Set Plane} (first : MeasurableSet before) (last : MeasurableSet after)
    (shift : Lattice) (moves : ∀ point, point ∈ before ↔ place shift point ∈ after)
    (same : ∀ point ∈ before, signature depth refSide point = signature depth side (place shift point)) :
    board seed paint depth refSide before = board seed paint depth side after := by
  have meas (index : Lattice) : Measurable (place index) := by unfold place; fun_prop
  have compose (index : Lattice) (point : Plane) : place (index + shift) point = place shift (place index point) := by
    funext axis; simp [place,displacement,add_assoc]
  have component (index : Lattice) : panel seed paint depth refSide index before =
      panel seed paint depth side (index + shift) after := by
    have sets : (place index) ⁻¹' before = (place (index + shift)) ⁻¹' after := by
      ext point
      simp only [Set.mem_preimage, compose]
      exact moves (place index point)
    rw [panel,panel,Measure.map_apply (meas index) first,
      Measure.map_apply (meas _) last,← sets,
      withDensity_apply _ ((meas index) first),withDensity_apply _ ((meas index) first)]
    apply setLIntegral_congr_fun ((meas index) first)
    intro point mem
    change paint (signature depth refSide (place index point)) point =
      paint (signature depth side (place (index + shift) point)) point
    rw [compose, same _ mem]
  rw [board,board,Measure.sum_apply _ first,Measure.sum_apply _ last]
  calc
    _ = ∑' index : Lattice, panel seed paint depth side (index + shift) after := tsum_congr component
    _ = _ := (Equiv.addRight shift).tsum_eq (fun index => panel seed paint depth side index after)

theorem chart_mass {depth side refSide : ℕ} (seed : Measure Plane) (paint : Paint) (tile : USq)
    (shift : Lattice) (same : ∀ point ∈ (translatedBack tile (displacement shift)).closedSet,
      signature depth refSide point = signature depth side (place shift point)) :
    board seed paint depth refSide (translatedBack tile (displacement shift)).closedSet =
      board seed paint depth side tile.closedSet := by
  have measurableTile (body : USq) : MeasurableSet body.closedSet := by
    have hu : Continuous body.u := by unfold USq.u; fun_prop
    have hv : Continuous body.v := by unfold USq.v; fun_prop
    exact ((isClosed_le hu.abs continuous_const).inter (isClosed_le hv.abs continuous_const)).measurableSet
  exact region_mass seed paint (measurableTile _) (measurableTile _) shift
    (translated_mem tile (displacement shift)) same

theorem cover_of_reference {depth side : ℕ} (wide : 2 * depth + 2 ≤ side) (seed : Measure Plane)
    (paint : Paint) (reference : IsMeasureCover (2 * depth + 3 : ℕ) (board seed paint depth (2 * depth + 3))) :
    IsMeasureCover side (board seed paint depth side) := by
  intro tile fits
  obtain ⟨shift, previous, same⟩ := one_window wide tile fits
  exact (reference _ previous).trans_eq (chart_mass seed paint tile shift same)

theorem optimal_of_reference {depth : ℕ} (seed : Measure Plane) (paint : Paint)
    (reference : IsMeasureCover (2 * depth + 3 : ℕ) (board seed paint depth (2 * depth + 3)))
    (paid : ∀ side : ℕ, 2 * depth + 2 ≤ side → board seed paint depth side (box side) < ((side ^ 2 - 7 : ℕ) : ENNReal))
    {side : ℕ} (wide : 2 * depth + 2 ≤ side) : IsOptimal (side ^ 2 - 7) side :=
  isOptimal_of_measure_cover (cover_of_reference wide seed paint reference) (paid side wide)
    ((Nat.sub_le _ _).trans (pow_two side).le)

#print axioms coordinate_chart
#print axioms one_window
#print axioms region_mass
#print axioms chart_mass
#print axioms cover_of_reference
#print axioms optimal_of_reference

end SqPack.Painted42
