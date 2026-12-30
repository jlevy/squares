import SqPack.Draft.R50Price

set_option linter.style.longLine false

/-!
# `a b - 7` unit squares and the rectangle `[0, a] × [0, b]`, for all `a, b ≥ 22`

The one-parameter family (`Painted42.cover_of_reference`, `Painted42.deficit_from_finite_prices`,
`Board49.deficit_of_cover`) reads the painted board of side `k` with the same side on both axes. Nothing in its
argument uses that the two sides are equal: the chart of a tile, the bands of the budget and their labels live on
one axis each. This file states and proves the two-sided forms.

* `rect side`, `RectPackable n A B` : the rectangle `[0, side 0] × [0, side 1]`; `n` unit squares with pairwise
  disjoint interiors, any rotations, fit in `[0, A] × [0, B]`;
* `rectBoard seed paint depth side` : the painted board, each axis read with its own side
  (`rectBoard_square`: with two equal sides it is `Painted42.board`, by `rfl`);
* `rect_cover_of_reference` : ONE cover of the square reference side `2 depth + 3` gives a cover of every rectangle
  with both sides at least `2 depth + 2`;
* `rect_deficit_from_finite_prices` : with the nine prices of the reference side, `a b - gap` unit squares in
  `[0, A] × [0, B]` force `a ≤ A` or `b ≤ B`;
* `rect_deficit_of_cover` : the instance of the literal board of `R50Board`, `gap = 7`, `a, b ≥ 22`, from the same
  single hypothesis as `Board49.deficit_of_cover` (the cover of side 23), and `rect_isLeast_of_cover`: the least `t`
  for which `a b - 7` unit squares fit in `[0, t a] × [0, t b]` is `1`.

What is NOT said: nothing excludes a packing in `[0, A] × [0, b]` with `A < a` and the other side full.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42 SqPack.RepeatCover42

/-! ### Rectangles and packings -/

/-- The axis-parallel rectangle `[0, side 0] × [0, side 1]`. -/
def rect (side : Fin 2 → ℝ) : Set Plane := {p | ∀ i, 0 ≤ p i ∧ p i ≤ side i}

/-- `n` unit squares with pairwise disjoint interiors (any positions, any rotations) fit in `[0, A] × [0, B]`. -/
def RectPackable (n : ℕ) (A B : ℝ) : Prop :=
  ∃ s : Fin n → USq, (∀ i, (s i).closedSet ⊆ rect ![A, B]) ∧
    ∀ i j, i ≠ j → Disjoint (s i).openSet (s j).openSet

theorem rect_square (L : ℝ) : rect ![L, L] = box L := by
  ext p
  constructor
  · intro h
    show ∀ i : Fin 2, 0 ≤ p i ∧ p i ≤ L
    exact Fin.forall_fin_two.mpr ⟨h 0, h 1⟩
  · intro h
    show ∀ i : Fin 2, 0 ≤ p i ∧ p i ≤ (![L, L] : Fin 2 → ℝ) i
    exact Fin.forall_fin_two.mpr ⟨h 0, h 1⟩

/-- On a square container the rectangle form is the statement of `Basic.lean`. -/
theorem rectPackable_square (n : ℕ) (L : ℝ) : RectPackable n L L ↔ Packable n L := by
  first
    | (simp only [RectPackable, Packable, IsPacking, rect_square]; done)
    | (unfold RectPackable Packable IsPacking; rw [rect_square])

/-- The upright grid: any `n ≤ a b` unit squares fit in `[0, a] × [0, b]`. -/
theorem rectPackable_grid {n a b : ℕ} (few : n ≤ a * b) : RectPackable n (a : ℝ) (b : ℝ) := by
  refine ⟨fun i => gridSq b (i : ℕ), ?_, ?_⟩
  · intro i p mem
    have inside : p ∈ (gridSq b (i : ℕ)).closedSet := mem
    have less : (i : ℕ) < a * b := lt_of_lt_of_le i.isLt few
    have hb : 0 < b := Nat.pos_of_ne_zero (by rintro rfl; simp at less)
    have h1 : (i : ℕ) / b + 1 ≤ a := Nat.div_lt_of_lt_mul (by rw [Nat.mul_comm]; exact less)
    have h2 : (i : ℕ) % b + 1 ≤ b := Nat.mod_lt _ hb
    have h1' : (((i : ℕ) / b : ℕ) : ℝ) + 1 ≤ a := by exact_mod_cast h1
    have h2' : (((i : ℕ) % b : ℕ) : ℝ) + 1 ≤ b := by exact_mod_cast h2
    have h3 : (0 : ℝ) ≤ (((i : ℕ) / b : ℕ) : ℝ) := Nat.cast_nonneg _
    have h4 : (0 : ℝ) ≤ (((i : ℕ) % b : ℕ) : ℝ) := Nat.cast_nonneg _
    obtain ⟨hu, hv⟩ := USq.mem_closedSet.mp inside
    rw [gridSq_u, abs_le] at hu
    rw [gridSq_v, abs_le] at hv
    obtain ⟨hu1, hu2⟩ := hu
    obtain ⟨hv1, hv2⟩ := hv
    have west : 0 ≤ p 0 := by linarith
    have east : p 0 ≤ (a : ℝ) := by linarith
    have south : 0 ≤ p 1 := by linarith
    have north : p 1 ≤ (b : ℝ) := by linarith
    show ∀ axis : Fin 2, 0 ≤ p axis ∧ p axis ≤ (![(a : ℝ), (b : ℝ)] : Fin 2 → ℝ) axis
    exact Fin.forall_fin_two.mpr ⟨⟨west, east⟩, ⟨south, north⟩⟩
  · intro i j ne
    exact gridSq_disjoint b i j (fun same => ne (Fin.ext same))

/-! ### The count: a light cover forbids the packing in every rectangle that is smaller on both axes -/

/-- Every closed unit square inside `[0, side 0] × [0, side 1]` has mass at least one. -/
def IsRectCover (side : Fin 2 → ℝ) (mass : Measure Plane) : Prop :=
  ∀ tile : USq, tile.closedSet ⊆ rect side → 1 ≤ mass tile.closedSet

theorem measurable_tile (tile : USq) : MeasurableSet tile.closedSet := by
  have horizontal : Continuous fun pos => tile.u pos := by unfold USq.u; fun_prop
  have vertical : Continuous fun pos => tile.v pos := by unfold USq.v; fun_prop
  exact ((isClosed_le horizontal.abs continuous_const).inter
    (isClosed_le vertical.abs continuous_const)).measurableSet

/-- One common dilation factor above one for two strictly smaller lengths. -/
theorem exists_dilation {S T S' T' : ℝ} (first : S < S') (second : T < T') :
    ∃ factor : ℝ, 1 < factor ∧ factor * S ≤ S' ∧ factor * T ≤ T' := by
  have single (S S' : ℝ) (less : S < S') :
      ∃ room : ℝ, 0 < room ∧ ∀ step : ℝ, 0 ≤ step → step ≤ room → (1 + step) * S ≤ S' := by
    have pos : 0 < |S| + 1 := by positivity
    refine ⟨(S' - S) / (|S| + 1), div_pos (sub_pos.mpr less) pos, fun step low high => ?_⟩
    have spent : step * (|S| + 1) ≤ S' - S := (le_div_iff₀ pos).mp high
    have sign : step * S ≤ step * |S| := mul_le_mul_of_nonneg_left (le_abs_self S) low
    have split : step * (|S| + 1) = step * |S| + step := by ring
    have expand : (1 + step) * S = S + step * S := by ring
    rw [expand]
    linarith
  obtain ⟨one, posOne, useOne⟩ := single S S' first
  obtain ⟨two, posTwo, useTwo⟩ := single T T' second
  have room : 0 < min one two := lt_min posOne posTwo
  exact ⟨1 + min one two, by linarith, useOne _ room.le (min_le_left _ _), useTwo _ room.le (min_le_right _ _)⟩

theorem not_rectPackable_of_cover {count : ℕ} {side : Fin 2 → ℝ} {A B : ℝ} {mass : Measure Plane}
    (cover : IsRectCover side mass) (light : mass (rect side) < count) (first : A < side 0)
    (second : B < side 1) : ¬ RectPackable count A B := by
  rintro ⟨tiles, fit, apart⟩
  obtain ⟨factor, grow, stretchA, stretchB⟩ := exists_dilation first second
  have pos : 0 < factor := by linarith
  let grown := fun idx => (tiles idx).scaleCenter factor
  have fits (idx : Fin count) : (grown idx).closedSet ⊆ rect side := by
    intro point mem
    have back := fit idx ((tiles idx).openSet_subset_closedSet (USq.inv_smul_mem_openSet grow mem))
    have recover (axis : Fin 2) : point axis = factor * (factor⁻¹ * point axis) := by
      rw [← mul_assoc, mul_inv_cancel₀ pos.ne', one_mul]
    have east : 0 ≤ factor⁻¹ * point 0 ∧ factor⁻¹ * point 0 ≤ A := back 0
    have north : 0 ≤ factor⁻¹ * point 1 ∧ factor⁻¹ * point 1 ≤ B := back 1
    have eastLow : 0 ≤ point 0 := by rw [recover 0]; exact mul_nonneg pos.le east.1
    have eastHigh : point 0 ≤ side 0 := by
      rw [recover 0]; exact (mul_le_mul_of_nonneg_left east.2 pos.le).trans stretchA
    have northLow : 0 ≤ point 1 := by rw [recover 1]; exact mul_nonneg pos.le north.1
    have northHigh : point 1 ≤ side 1 := by
      rw [recover 1]; exact (mul_le_mul_of_nonneg_left north.2 pos.le).trans stretchB
    show ∀ axis : Fin 2, 0 ≤ point axis ∧ point axis ≤ side axis
    exact Fin.forall_fin_two.mpr ⟨⟨eastLow, eastHigh⟩, ⟨northLow, northHigh⟩⟩
  have disjoint (one two : Fin count) (ne : one ≠ two) :
      Disjoint (grown one).closedSet (grown two).closedSet := by
    exact Set.disjoint_left.mpr fun _ here there => Set.disjoint_left.mp (apart one two ne)
      (USq.inv_smul_mem_openSet grow here) (USq.inv_smul_mem_openSet grow there)
  apply light.not_ge
  calc
    (count : ENNReal) = ∑ _idx : Fin count, (1 : ENNReal) := by simp
    _ ≤ ∑ idx : Fin count, mass (grown idx).closedSet := Finset.sum_le_sum fun idx _ => cover _ (fits idx)
    _ = mass (⋃ idx ∈ (Finset.univ : Finset (Fin count)), (grown idx).closedSet) := by
      rw [measure_biUnion_finset (s := Finset.univ) (f := fun idx => (grown idx).closedSet)
        (fun one _ two _ ne => disjoint one two ne) (fun idx _ => measurable_tile _)]
    _ ≤ mass (rect side) := measure_mono (Set.iUnion₂_subset fun idx _ => fits idx)

/-! ### The painted board with two sides -/

/-- The signature of a point: each axis is read with its own side. -/
def rectSignature (depth : ℕ) (side : Fin 2 → ℕ) (point : Plane) : Fin 2 → Band :=
  fun axis => marker depth (side axis) (point axis)

def rectPanel (seed : Measure Plane) (paint : Paint) (depth : ℕ) (side : Fin 2 → ℕ) (index : Lattice) :
    Measure Plane :=
  (seed.withDensity fun point => paint (rectSignature depth side (place index point)) point).map (place index)

/-- The painted board of `[0, side 0] × [0, side 1]`. -/
def rectBoard (seed : Measure Plane) (paint : Paint) (depth : ℕ) (side : Fin 2 → ℕ) : Measure Plane :=
  Measure.sum (rectPanel seed paint depth side)

/-- With two equal sides it is the board of the one-parameter family. -/
theorem rectBoard_square (seed : Measure Plane) (paint : Paint) (depth side : ℕ) :
    rectBoard seed paint depth (fun _ => side) = board seed paint depth side := by
  first
    | rfl
    | (unfold rectBoard board rectPanel panel rectSignature signature; rfl)

/-! ### The transfer: the chart of a tile, one axis at a time -/

/-- `Painted42.coordinate_chart` with the containment asked on the one axis that is charted. -/
theorem axis_chart {depth side : ℕ} (wide : 2 * depth + 2 ≤ side) (tile : USq) (axis : Fin 2)
    (fits : ∀ point ∈ tile.closedSet, 0 ≤ point axis ∧ point axis ≤ (side : ℝ)) :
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
    have apart : ¬ (side : ℝ) - depth ≤ point axis := by linarith
    have apart' : ¬ 2 * (depth : ℝ) + 3 - depth ≤ point axis := by linarith
    simp only [Int.cast_zero, sub_zero]
    exact ⟨(fits point mem).1, by linarith [Nat.cast_nonneg (α := ℝ) depth], by simp [marker,apart,apart']⟩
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
      refine ⟨(Nat.cast_nonneg depth).trans after.le, by rw [cast]; linarith [(fits point mem).2], ?_⟩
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

/-- A tile of the rectangle, translated by integers on each axis, is a tile of the square reference side with the
same signature at every point. -/
theorem rect_window {depth : ℕ} {side : Fin 2 → ℕ} (wide : ∀ axis, 2 * depth + 2 ≤ side axis) (tile : USq)
    (fits : tile.closedSet ⊆ rect (fun axis => (side axis : ℝ))) : ∃ shift : Lattice,
    (translatedBack tile (displacement shift)).closedSet ⊆ box (2 * depth + 3 : ℕ) ∧
    ∀ point ∈ (translatedBack tile (displacement shift)).closedSet,
      rectSignature depth (fun _ => 2 * depth + 3) point = rectSignature depth side (place shift point) := by
  have axisFits (axis : Fin 2) : ∀ point ∈ tile.closedSet, 0 ≤ point axis ∧ point axis ≤ (side axis : ℝ) :=
    fun point mem => fits mem axis
  have charts := fun axis : Fin 2 => axis_chart (wide axis) tile axis (axisFits axis)
  choose shift spec using charts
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
    simpa [rectSignature,place,displacement] using (spec axis (place shift point) source).2.2

/-- `Painted42.region_mass` for two boards with two sides each. -/
theorem rect_region_mass {depth : ℕ} {side refSide : Fin 2 → ℕ} (seed : Measure Plane) (paint : Paint)
    {before after : Set Plane} (first : MeasurableSet before) (last : MeasurableSet after)
    (shift : Lattice) (moves : ∀ point, point ∈ before ↔ place shift point ∈ after)
    (same : ∀ point ∈ before, rectSignature depth refSide point = rectSignature depth side (place shift point)) :
    rectBoard seed paint depth refSide before = rectBoard seed paint depth side after := by
  have meas (index : Lattice) : Measurable (place index) := by unfold place; fun_prop
  have compose (index : Lattice) (point : Plane) : place (index + shift) point = place shift (place index point) := by
    funext axis; simp [place,displacement,add_assoc]
  have component (index : Lattice) : rectPanel seed paint depth refSide index before =
      rectPanel seed paint depth side (index + shift) after := by
    have sets : (place index) ⁻¹' before = (place (index + shift)) ⁻¹' after := by
      ext point
      simp only [Set.mem_preimage, compose]
      exact moves (place index point)
    rw [rectPanel,rectPanel,Measure.map_apply (meas index) first,
      Measure.map_apply (meas _) last,← sets,
      withDensity_apply _ ((meas index) first),withDensity_apply _ ((meas index) first)]
    apply setLIntegral_congr_fun ((meas index) first)
    intro point mem
    change paint (rectSignature depth refSide (place index point)) point =
      paint (rectSignature depth side (place (index + shift) point)) point
    rw [compose, same _ mem]
  rw [rectBoard,rectBoard,Measure.sum_apply _ first,Measure.sum_apply _ last]
  calc
    _ = ∑' index : Lattice, rectPanel seed paint depth side (index + shift) after := tsum_congr component
    _ = _ := (Equiv.addRight shift).tsum_eq (fun index => rectPanel seed paint depth side index after)

/-- **The two-sided transfer.** A cover of the ONE square reference side `2 depth + 3` gives a cover of every
rectangle whose sides are both at least `2 depth + 2`. -/
theorem rect_cover_of_reference {depth : ℕ} {side : Fin 2 → ℕ} (wide : ∀ axis, 2 * depth + 2 ≤ side axis)
    (seed : Measure Plane) (paint : Paint)
    (reference : IsMeasureCover (2 * depth + 3 : ℕ) (board seed paint depth (2 * depth + 3))) :
    IsRectCover (fun axis => (side axis : ℝ)) (rectBoard seed paint depth side) := by
  intro tile fits
  obtain ⟨shift, previous, same⟩ := rect_window wide tile fits
  have moved : board seed paint depth (2 * depth + 3) (translatedBack tile (displacement shift)).closedSet =
      rectBoard seed paint depth side tile.closedSet := by
    rw [← rectBoard_square]
    exact rect_region_mass seed paint (measurable_tile _) (measurable_tile _) shift
      (translated_mem tile (displacement shift)) same
  exact (reference _ previous).trans_eq moved

/-! ### The budget: `e` interior unit slots on the first axis, `f` on the second -/

/-- The product of two bands, each axis with its own number of interior slots. -/
def rectCell (depth : ℕ) {e f : ℕ} (east : Slot e) (north : Slot f) : Set Plane :=
  {point | point 0 ∈ band depth east ∧ point 1 ∈ band depth north}

theorem rectCell_measurable (depth : ℕ) {e f : ℕ} (east : Slot e) (north : Slot f) :
    MeasurableSet (rectCell depth east north) :=
  ((band_measurable depth east).preimage (measurable_pi_apply 0)).inter
    ((band_measurable depth north).preimage (measurable_pi_apply 1))

/-- Each cell of the rectangle has the mass of one of the nine cells of the square reference side. -/
theorem rectCell_price (seed : Measure Plane) (paint : Paint) (depth : ℕ) {e f : ℕ} (east : Slot e)
    (north : Slot f) :
    rectBoard seed paint depth ![2*depth+2+e, 2*depth+2+f] (rectCell depth east north) =
      massTable seed paint depth (representative east) (representative north) := by
  let shift : Lattice := ![offset east,offset north]
  symm
  show rectBoard seed paint depth (fun _ => 2*depth+3)
    (rectCell depth (representative east) (representative north)) = _
  apply rect_region_mass seed paint (rectCell_measurable ..) (rectCell_measurable ..) shift
  · intro point
    exact and_congr (band_moves depth east _) (band_moves depth north _)
  · intro point mem
    funext axis
    fin_cases axis
    · first
        | exact band_label depth east mem.1
        | simpa [rectSignature, place, displacement, shift] using band_label depth east mem.1
    · first
        | exact band_label depth north mem.2
        | simpa [rectSignature, place, displacement, shift] using band_label depth north mem.2

/-- The two strips along the walls `x = 0` and `x = a`, one unit of the second axis. -/
def sideWalls (table : Slot 1 → Slot 1 → ENNReal) : ENNReal := ∑ edge : Bool, table (.inl edge) (.inr 0)
/-- The two strips along the walls `y = 0` and `y = b`, one unit of the first axis. -/
def endWalls (table : Slot 1 → Slot 1 → ENNReal) : ENNReal := ∑ edge : Bool, table (.inr 0) (.inl edge)

theorem walls_split (table : Slot 1 → Slot 1 → ENNReal) : walls table = sideWalls table + endWalls table := rfl

theorem count_cells (table : Slot 1 → Slot 1 → ENNReal) (e f : ℕ) :
    ∑ east : Slot e, ∑ north : Slot f, table (representative east) (representative north) =
      outside table + ((f:ENNReal) * sideWalls table + (e:ENNReal) * endWalls table +
        (e:ENNReal) * (f:ENNReal) * core table) := by
  have inner (row : Slot 1) : ∑ north : Slot f, table row (representative north) =
      table row (.inl true) + table row (.inl false) + (f:ENNReal) * table row (.inr 0) := by
    first
      | (rw [Fintype.sum_sum_type, Fintype.sum_bool]
         show table row (.inl true) + table row (.inl false) + ∑ _idx : Fin f, table row (.inr 0) = _
         rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul])
      | (simp [Slot, Fintype.sum_sum_type, representative, Fintype.sum_bool, nsmul_eq_mul]; done)
  have outer (value : Slot 1 → ENNReal) : ∑ east : Slot e, value (representative east) =
      value (.inl true) + value (.inl false) + (e:ENNReal) * value (.inr 0) := by
    first
      | (rw [Fintype.sum_sum_type, Fintype.sum_bool]
         show value (.inl true) + value (.inl false) + ∑ _idx : Fin e, value (.inr 0) = _
         rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul])
      | (simp [Slot, Fintype.sum_sum_type, representative, Fintype.sum_bool, nsmul_eq_mul]; done)
  calc
    _ = ∑ east : Slot e, (fun row : Slot 1 => table row (.inl true) + table row (.inl false) +
          (f:ENNReal) * table row (.inr 0)) (representative east) :=
      Finset.sum_congr rfl fun east _ => inner (representative east)
    _ = (table (.inl true) (.inl true) + table (.inl true) (.inl false) + (f:ENNReal) * table (.inl true) (.inr 0)) +
          (table (.inl false) (.inl true) + table (.inl false) (.inl false) + (f:ENNReal) * table (.inl false) (.inr 0)) +
          (e:ENNReal) * (table (.inr 0) (.inl true) + table (.inr 0) (.inl false) +
            (f:ENNReal) * table (.inr 0) (.inr 0)) :=
      outer (fun row : Slot 1 => table row (.inl true) + table row (.inl false) + (f:ENNReal) * table row (.inr 0))
    _ = _ := by
      simp only [outside, sideWalls, endWalls, core, Fintype.sum_bool]
      ring

/-- The whole mass of the rectangle: the four corner blocks, `f` pairs of side strips, `e` pairs of end strips and
`e f` central unit cells. -/
theorem rect_budget (seed : Measure Plane) (paint : Paint) (depth e f : ℕ) :
    rectBoard seed paint depth ![2*depth+2+e, 2*depth+2+f]
        (rect (fun axis => ((![2*depth+2+e, 2*depth+2+f] axis : ℕ) : ℝ))) ≤
      outside (massTable seed paint depth) + ((f:ENNReal) * sideWalls (massTable seed paint depth) +
        (e:ENNReal) * endWalls (massTable seed paint depth) +
        (e:ENNReal) * (f:ENNReal) * core (massTable seed paint depth)) := by
  have cover : rect (fun axis => ((![2*depth+2+e, 2*depth+2+f] axis : ℕ) : ℝ)) ⊆
      ⋃ east : Slot e, ⋃ north : Slot f, rectCell depth east north := by
    intro point mem
    have first : 0 ≤ point 0 ∧ point 0 ≤ ((2*depth+2+e : ℕ) : ℝ) := mem 0
    have second : 0 ≤ point 1 ∧ point 1 ≤ ((2*depth+2+f : ℕ) : ℝ) := mem 1
    have firstHigh : point 0 ≤ 2*(depth:ℝ)+2+e := by
      have bound := first.2
      push_cast at bound
      linarith
    have secondHigh : point 1 ≤ 2*(depth:ℝ)+2+f := by
      have bound := second.2
      push_cast at bound
      linarith
    obtain ⟨east,xx⟩ := band_covers depth e first.1 firstHigh
    obtain ⟨north,yy⟩ := band_covers depth f second.1 secondHigh
    exact mem_iUnion.mpr ⟨east,mem_iUnion.mpr ⟨north,xx,yy⟩⟩
  calc
    _ ≤ rectBoard seed paint depth ![2*depth+2+e, 2*depth+2+f]
          (⋃ east : Slot e, ⋃ north : Slot f, rectCell depth east north) := measure_mono cover
    _ ≤ ∑ east : Slot e, rectBoard seed paint depth ![2*depth+2+e, 2*depth+2+f]
          (⋃ north : Slot f, rectCell depth east north) := measure_iUnion_fintype_le ..
    _ ≤ ∑ east : Slot e, ∑ north : Slot f, rectBoard seed paint depth ![2*depth+2+e, 2*depth+2+f]
          (rectCell depth east north) := Finset.sum_le_sum fun _ _ => measure_iUnion_fintype_le ..
    _ = ∑ east : Slot e, ∑ north : Slot f,
          massTable seed paint depth (representative east) (representative north) :=
      Finset.sum_congr rfl fun east _ => Finset.sum_congr rfl fun north _ =>
        rectCell_price seed paint depth east north
    _ = _ := count_cells (massTable seed paint depth) e f

theorem side_arithmetic {base gap : ℕ} (e f : ℕ) (large : gap ≤ base^2) :
    base^2-gap + (f*base + e*base + e*f) = (base+e)*(base+f)-gap := by
  have expand : (base+e)*(base+f) = base^2 + (f*base + e*base + e*f) := by ring
  rw [expand]
  first | exact (Nat.sub_add_comm large).symm | omega

/-- **The two-sided form of `Painted42.deficit_from_finite_prices`**, for any gap: from one cover of the square
reference side and four inequalities between its nine prices, `a b - gap` unit squares fit in no rectangle that is
smaller than `a × b` on both axes. -/
theorem rect_deficit_from_finite_prices {depth gap : ℕ} (seed : Measure Plane) (paint : Paint)
    (large : gap ≤ (2*depth+2)^2)
    (reference : IsMeasureCover (2*depth+3 : ℕ) (board seed paint depth (2*depth+3)))
    (cheap : outside (massTable seed paint depth) < (((2*depth+2)^2-gap : ℕ) : ENNReal))
    (sides : sideWalls (massTable seed paint depth) ≤ ((2*depth+2 : ℕ) : ENNReal))
    (ends : endWalls (massTable seed paint depth) ≤ ((2*depth+2 : ℕ) : ENNReal))
    (middle : core (massTable seed paint depth) ≤ 1)
    {a b : ℕ} (wide : 2*depth+2 ≤ a) (high : 2*depth+2 ≤ b) {A B : ℝ}
    (packed : RectPackable (a*b-gap) A B) : (a : ℝ) ≤ A ∨ (b : ℝ) ≤ B := by
  obtain ⟨e,rfl⟩ := Nat.exists_eq_add_of_le wide
  obtain ⟨f,rfl⟩ := Nat.exists_eq_add_of_le high
  by_contra small
  have smallA : A < ((2*depth+2+e : ℕ) : ℝ) := not_le.mp fun h => small (Or.inl h)
  have smallB : B < ((2*depth+2+f : ℕ) : ℝ) := not_le.mp fun h => small (Or.inr h)
  have enough : ∀ axis : Fin 2, 2*depth+2 ≤ (![2*depth+2+e, 2*depth+2+f] : Fin 2 → ℕ) axis := by
    have one : 2*depth+2 ≤ 2*depth+2+e := Nat.le_add_right _ _
    have two : 2*depth+2 ≤ 2*depth+2+f := Nat.le_add_right _ _
    exact Fin.forall_fin_two.mpr ⟨one, two⟩
  have cover := rect_cover_of_reference (side := ![2*depth+2+e, 2*depth+2+f]) enough seed paint reference
  have price : (f:ENNReal) * sideWalls (massTable seed paint depth) +
      (e:ENNReal) * endWalls (massTable seed paint depth) +
      (e:ENNReal) * (f:ENNReal) * core (massTable seed paint depth) ≤
      ((f*(2*depth+2) + e*(2*depth+2) + e*f : ℕ) : ENNReal) := by
    calc
      _ ≤ (f:ENNReal)*((2*depth+2 : ℕ) : ENNReal) + (e:ENNReal)*((2*depth+2 : ℕ) : ENNReal) +
          (e:ENNReal)*(f:ENNReal)*1 :=
        add_le_add (add_le_add (mul_le_mul_of_nonneg_left sides bot_le) (mul_le_mul_of_nonneg_left ends bot_le))
          (mul_le_mul_of_nonneg_left middle bot_le)
      _ = _ := by push_cast; ring
  have light : rectBoard seed paint depth ![2*depth+2+e, 2*depth+2+f]
      (rect (fun axis => ((![2*depth+2+e, 2*depth+2+f] axis : ℕ) : ℝ))) <
      (((2*depth+2+e)*(2*depth+2+f)-gap : ℕ) : ENNReal) := by
    calc
      _ ≤ _ := rect_budget seed paint depth e f
      _ ≤ outside (massTable seed paint depth) + ((f*(2*depth+2) + e*(2*depth+2) + e*f : ℕ) : ENNReal) :=
        add_le_add le_rfl price
      _ < (((2*depth+2)^2-gap : ℕ) : ENNReal) + ((f*(2*depth+2) + e*(2*depth+2) + e*f : ℕ) : ENNReal) :=
        ENNReal.add_lt_add_right (ENNReal.natCast_ne_top _) cheap
      _ = _ := by rw [← Nat.cast_add, side_arithmetic e f large]
  exact not_rectPackable_of_cover cover light smallA smallB packed

/-! ### The literal board of side 23 -/

theorem sideWalls_tape : sideWalls Board49.tapeTable = 22 := by
  simp only [sideWalls, Fintype.sum_bool, Board49.tapeTable, Board49.slotIndex, Board49.price_10,
    Board49.price_12, Board49.normalized_add]
  norm_num [Board49.normalized, Board49.unit]

theorem endWalls_tape : endWalls Board49.tapeTable = 22 := by
  simp only [endWalls, Fintype.sum_bool, Board49.tapeTable, Board49.slotIndex, Board49.price_01,
    Board49.price_21, Board49.normalized_add]
  norm_num [Board49.normalized, Board49.unit]

/-- **The two-parameter family from the reference cover alone.** Let `a, b ≥ 22`. If `a b - 7` unit squares with
pairwise disjoint interiors, any rotations, lie in `[0, A] × [0, B]`, then `a ≤ A` or `b ≤ B`. The hypothesis is the
one of `Board49.deficit_of_cover`. -/
theorem rect_deficit_of_cover (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    {a b : ℕ} (wide : 22 ≤ a) (high : 22 ≤ b) {A B : ℝ} (packed : RectPackable (a*b-7) A B) :
    (a : ℝ) ≤ A ∨ (b : ℝ) ≤ B := by
  apply rect_deficit_from_finite_prices (depth := 10) (gap := 7) Board49.seed Board49.paint (by norm_num) cover
    _ _ _ _ wide high packed
  · rw [Board49.integrals]; exact Board49.outside_tape
  · rw [Board49.integrals]
    first | exact sideWalls_tape.le | (rw [sideWalls_tape]; norm_num)
  · rw [Board49.integrals]
    first | exact endWalls_tape.le | (rw [endWalls_tape]; norm_num)
  · rw [Board49.integrals]; exact Board49.core_tape.le

/-- A rectangle that holds `n` unit squares holds any smaller number. -/
theorem RectPackable.of_le {m n : ℕ} {A B : ℝ} (fewer : m ≤ n) (packed : RectPackable n A B) :
    RectPackable m A B := by
  obtain ⟨s, inside, apart⟩ := packed
  exact ⟨fun i => s (Fin.castLE fewer i), fun i => inside _,
    fun i j ne => apart _ _ fun same => ne (Fin.castLE_injective fewer same)⟩

/-- The same as a count: for `a, b ≥ 22` a rectangle of width strictly below `a` and height strictly below `b`
holds at most `a b - 8` unit squares. -/
theorem rect_count_of_cover (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    {a b : ℕ} (wide : 22 ≤ a) (high : 22 ≤ b) {A B : ℝ} (narrow : A < a) (low : B < b) {n : ℕ}
    (packed : RectPackable n A B) : n + 8 ≤ a*b := by
  by_contra many
  have enough : a*b-7 ≤ n := by omega
  rcases rect_deficit_of_cover cover wide high (RectPackable.of_le enough packed) with full | full
  · exact absurd narrow (not_lt.mpr full)
  · exact absurd low (not_lt.mpr full)

/-- The least `t` for which `a b - 7` unit squares fit in `[0, t a] × [0, t b]` is `1`, for all `a, b ≥ 22`. -/
theorem rect_isLeast_of_cover (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    {a b : ℕ} (wide : 22 ≤ a) (high : 22 ≤ b) :
    IsLeast {t : ℝ | RectPackable (a*b-7) (t*a) (t*b)} 1 := by
  constructor
  · show RectPackable (a*b-7) (1*(a:ℝ)) (1*(b:ℝ))
    rw [one_mul, one_mul]
    exact rectPackable_grid (Nat.sub_le _ _)
  · intro t member
    have packed : RectPackable (a*b-7) (t*(a:ℝ)) (t*(b:ℝ)) := member
    have posA : (0:ℝ) < a := Nat.cast_pos.mpr (by omega)
    have posB : (0:ℝ) < b := Nat.cast_pos.mpr (by omega)
    by_contra less
    have small : t < 1 := not_le.mp less
    have shortA : t*(a:ℝ) < 1*(a:ℝ) := mul_lt_mul_of_pos_right small posA
    have shortB : t*(b:ℝ) < 1*(b:ℝ) := mul_lt_mul_of_pos_right small posB
    rw [one_mul] at shortA shortB
    rcases rect_deficit_of_cover cover wide high packed with enough | enough
    · exact absurd enough (not_le.mpr shortA)
    · exact absurd enough (not_le.mpr shortB)

/-- The diagonal `a = b = k` is the one-parameter family `s(k² - 7) = k`, `k ≥ 22`, from the same hypothesis. -/
theorem square_of_rect (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    {k : ℕ} (wide : 22 ≤ k) : IsOptimal (k^2-7) k := by
  refine ⟨packable_grid ((Nat.sub_le _ _).trans (pow_two k).le), fun L packed => ?_⟩
  have both : RectPackable (k*k-7) L L := (rectPackable_square _ _).mpr (by rw [← pow_two]; exact packed)
  exact (rect_deficit_of_cover cover wide wide both).elim id id

#print axioms rectPackable_square
#print axioms rectPackable_grid
#print axioms not_rectPackable_of_cover
#print axioms rectBoard_square
#print axioms rect_window
#print axioms rect_region_mass
#print axioms rect_cover_of_reference
#print axioms rectCell_price
#print axioms rect_budget
#print axioms rect_deficit_from_finite_prices
#print axioms rect_deficit_of_cover
#print axioms rect_count_of_cover
#print axioms rect_isLeast_of_cover
#print axioms square_of_rect

end SqPack.O1
