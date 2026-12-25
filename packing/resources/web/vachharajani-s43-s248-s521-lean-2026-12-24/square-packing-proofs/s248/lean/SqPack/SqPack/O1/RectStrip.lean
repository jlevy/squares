import SqPack.O1.RectDeficit

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

/-!
# Width 21, and `a b - 7` unit squares for all `a, b ≥ 21`

`RectDeficit` transfers on both axes and needs both sides at least `2 depth + 2 = 22`.  Here the first side is FIXED and
only the second axis is transferred, so one cover of `[0, width] × [0, 2 depth + 3]` gives a cover of
`[0, width] × [0, height]` for every `height ≥ 2 depth + 2`, whatever the width.

* `strip_cover_of_reference` : that transfer, for the painted board plus a line density `endRail` near the two ends;
* `strip_budget` : for the width `2 depth + 1` the total mass follows from the SAME nine prices of the square reference
  side as before: `total + (ends of the middle column) ≤ (corners and sides)`, no new integral;
* `strip21_deficit` : `21 b - 7` unit squares in `[0, A] × [0, B]`, `b ≥ 22`, force `21 ≤ A` or `b ≤ B`, from one cover
  of `[0, 21] × [0, 23]` (the family's table and the density `3/2000` on `x = 21/2` within 10 of the two ends);
* `rect_deficit_from_21` : the two-parameter theorem for all `a, b ≥ 21`, from the two covers and `IsOptimal 434 21`.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

open SqPack.Painted42 SqPack.RepeatCover42

/-! ### A line density near the two ends -/

/-- The heights within `depth` of one of the two ends of `[0, height]`. -/
def ends (depth : ℕ) (height : ℝ) : Set ℝ := Icc 0 (depth : ℝ) ∪ Icc (height - depth) height

theorem ends_measurable (depth : ℕ) (height : ℝ) : MeasurableSet (ends depth height) :=
  measurableSet_Icc.union measurableSet_Icc

/-- Length with the constant density `rate` on the vertical line `x = pos`, over the heights `ends depth height`. -/
def endRail (pos : ℝ) (rate : ENNReal) (depth : ℕ) (height : ℝ) : Measure Plane :=
  rate • ((volume : Measure ℝ).restrict (ends depth height)).map (fun y => (![pos, y] : Plane))

theorem lift_measurable (pos : ℝ) : Measurable (fun y : ℝ => (![pos, y] : Plane)) :=
  (Board49.embedding_col pos).measurable

theorem endRail_apply (pos : ℝ) (rate : ENNReal) (depth : ℕ) (height : ℝ) {S : Set Plane} (meas : MeasurableSet S) :
    endRail pos rate depth height S =
      rate * volume ((fun y : ℝ => (![pos, y] : Plane)) ⁻¹' S ∩ ends depth height) := by
  rw [endRail, Measure.smul_apply, smul_eq_mul, Measure.map_apply (lift_measurable pos) meas,
    Measure.restrict_apply (lift_measurable pos meas)]

/-- The whole mass of the line density: twice `depth` times the rate. -/
theorem endRail_total (pos : ℝ) (rate : ENNReal) (depth : ℕ) (height : ℝ) {S : Set Plane} (meas : MeasurableSet S) :
    endRail pos rate depth height S ≤ rate * (ENNReal.ofReal depth + ENNReal.ofReal depth) := by
  rw [endRail_apply pos rate depth height meas]
  refine mul_le_mul_of_nonneg_left ?_ bot_le
  calc
    _ ≤ volume (ends depth height) := measure_mono inter_subset_right
    _ ≤ volume (Icc 0 (depth : ℝ)) + volume (Icc (height - depth) height) := measure_union_le _ _
    _ = _ := by rw [Real.volume_Icc, Real.volume_Icc, sub_zero, sub_sub_cancel]

/-- The two end keys of the painted board. -/
def IsEnd : Band → Prop
  | .left _ => True
  | .phase _ => False
  | .right _ => True

theorem mem_ends_iff {depth : ℕ} {height pos : ℝ} (low : 0 ≤ pos) (high : pos ≤ height) :
    pos ∈ ends depth height ↔ IsEnd (marker depth height pos) := by
  unfold marker
  split_ifs with near far
  · exact ⟨fun _ => trivial, fun _ => Or.inl ⟨low, near⟩⟩
  · exact ⟨fun _ => trivial, fun _ => Or.inr ⟨far, high⟩⟩
  · exact ⟨fun mem => mem.elim (fun h => absurd h.2 near) (fun h => absurd h.1 far), fun h => False.elim h⟩

/-- The line density moves with the chart of a tile on the second axis. -/
theorem endRail_move (pos : ℝ) (rate : ENNReal) {depth : ℕ} {height old : ℝ} (tile : USq) (n : ℤ)
    (fits : ∀ point ∈ tile.closedSet, 0 ≤ point 1 ∧ point 1 ≤ height)
    (spec : ∀ point ∈ tile.closedSet, 0 ≤ point 1 - n ∧ point 1 - n ≤ old ∧
      marker depth old (point 1 - n) = marker depth height (point 1)) :
    endRail pos rate depth old (translatedBack tile (displacement ![0, n])).closedSet =
      endRail pos rate depth height tile.closedSet := by
  rw [endRail_apply _ _ _ _ (measurable_tile _), endRail_apply _ _ _ _ (measurable_tile _)]
  have sets : (fun y : ℝ => (![pos, y] : Plane)) ⁻¹' (translatedBack tile (displacement ![0, n])).closedSet ∩ ends depth old =
      (fun y : ℝ => y + (n:ℝ)) ⁻¹' ((fun y : ℝ => (![pos, y] : Plane)) ⁻¹' tile.closedSet ∩ ends depth height) := by
    ext y
    have moved : (![pos, y] : Plane) ∈ (translatedBack tile (displacement ![0, n])).closedSet ↔
        (![pos, y + (n:ℝ)] : Plane) ∈ tile.closedSet := by
      rw [translated_mem]
      have same : (fun axis => (![pos, y] : Plane) axis + displacement ![0, n] axis) = (![pos, y + (n:ℝ)] : Plane) := by
        funext axis
        fin_cases axis <;> simp [displacement]
      rw [same]
    have labels (mem : (![pos, y + (n:ℝ)] : Plane) ∈ tile.closedSet) :
        y ∈ ends depth old ↔ y + (n:ℝ) ∈ ends depth height := by
      have facts : 0 ≤ y + (n:ℝ) - n ∧ y + (n:ℝ) - n ≤ old ∧
          marker depth old (y + (n:ℝ) - n) = marker depth height (y + (n:ℝ)) :=
        spec (![pos, y + (n:ℝ)]) mem
      have bounds : 0 ≤ y + (n:ℝ) ∧ y + (n:ℝ) ≤ height := fits (![pos, y + (n:ℝ)]) mem
      rw [add_sub_cancel_right] at facts
      rw [mem_ends_iff facts.1 facts.2.1, facts.2.2, mem_ends_iff bounds.1 bounds.2]
    constructor
    · rintro ⟨mem, edge⟩
      have source := moved.mp mem
      exact ⟨source, (labels source).mp edge⟩
    · rintro ⟨mem, edge⟩
      exact ⟨moved.mpr mem, (labels mem).mpr edge⟩
  rw [sets, measure_preimage_add_right]

/-! ### The transfer on the second axis -/

/-- **One cover of `[0, width] × [0, 2 depth + 3]` covers every height**, for a fixed width of any size. -/
theorem strip_cover_of_reference {depth width height : ℕ} (high : 2*depth+2 ≤ height) (seed : Measure Plane)
    (paint : Paint) (pos : ℝ) (rate : ENNReal)
    (reference : IsRectCover ![(width:ℝ), 2*(depth:ℝ)+3]
      (rectBoard seed paint depth ![width, 2*depth+3] + endRail pos rate depth (2*(depth:ℝ)+3))) :
    IsRectCover ![(width:ℝ), (height:ℝ)]
      (rectBoard seed paint depth ![width, height] + endRail pos rate depth height) := by
  intro tile fits
  have tall : ∀ point ∈ tile.closedSet, 0 ≤ point 1 ∧ point 1 ≤ (height : ℝ) := fun point mem => fits mem 1
  have flat : ∀ point ∈ tile.closedSet, 0 ≤ point 0 ∧ point 0 ≤ (width : ℝ) := fun point mem => fits mem 0
  obtain ⟨n, spec⟩ := axis_chart high tile 1 tall
  have source {point : Plane} (mem : point ∈ (translatedBack tile (displacement ![0, n])).closedSet) :
      place ![0, n] point ∈ tile.closedSet := (translated_mem tile (displacement ![0, n]) point).mp mem
  have zero (point : Plane) : place ![0, n] point 0 = point 0 := by simp [place, displacement]
  have one (point : Plane) : place ![0, n] point 1 - (n:ℝ) = point 1 := by simp [place, displacement]
  have inside : (translatedBack tile (displacement ![0, n])).closedSet ⊆ rect ![(width:ℝ), 2*(depth:ℝ)+3] := by
    intro point mem
    have first := flat _ (source mem)
    have second := spec _ (source mem)
    rw [zero] at first
    rw [one] at second
    show ∀ axis : Fin 2, 0 ≤ point axis ∧ point axis ≤ (![(width:ℝ), 2*(depth:ℝ)+3] : Fin 2 → ℝ) axis
    exact Fin.forall_fin_two.mpr ⟨first, second.1, second.2.1⟩
  have same : ∀ point ∈ (translatedBack tile (displacement ![0, n])).closedSet,
      rectSignature depth ![width, 2*depth+3] point = rectSignature depth ![width, height] (place ![0, n] point) := by
    intro point mem
    have second := (spec _ (source mem)).2.2
    rw [one] at second
    have cast : ((2*depth+3 : ℕ) : ℝ) = 2*(depth:ℝ)+3 := by push_cast; ring
    funext axis
    fin_cases axis
    · show marker depth width (point 0) = marker depth width (place ![0, n] point 0)
      rw [zero]
    · show marker depth ((2*depth+3 : ℕ) : ℝ) (point 1) = marker depth height (place ![0, n] point 1)
      rw [cast, second]
  have board := rect_region_mass seed paint (measurable_tile (translatedBack tile (displacement ![0, n])))
    (measurable_tile tile) ![0, n] (translated_mem tile (displacement ![0, n])) same
  have rail := endRail_move pos rate (old := 2*(depth:ℝ)+3) tile n tall spec
  have paid := reference _ inside
  rw [Measure.add_apply, board, rail, ← Measure.add_apply] at paid
  exact paid

/-! ### The budget at width `2 depth + 1`, from the nine prices of the square reference side -/

theorem marker_left {depth side pos : ℝ} (h : pos ≤ depth) : marker depth side pos = .left pos := by
  simp [marker, h]

theorem marker_phase {depth side pos : ℝ} (h : depth < pos) (h' : pos < side - depth) :
    marker depth side pos = .phase (Int.fract pos) := by
  simp [marker, not_le_of_gt h, not_le_of_gt h']

theorem marker_right {depth side pos : ℝ} (h : depth < pos) (h' : side - depth ≤ pos) :
    marker depth side pos = .right (side - pos) := by
  simp [marker, not_le_of_gt h, h']

theorem west_label {depth : ℕ} {x : ℝ} (mem : x ∈ Ico (0:ℝ) ((depth:ℝ)+1)) :
    marker depth ((2*depth+3 : ℕ) : ℝ) x = marker depth ((2*depth+1 : ℕ) : ℝ) (x + ((0:ℤ):ℝ)) := by
  rw [Int.cast_zero, add_zero]
  push_cast
  by_cases near : x ≤ (depth:ℝ)
  · rw [marker_left near, marker_left near]
  · have far := lt_of_not_ge near
    rw [marker_phase far (by linarith [mem.2]), marker_phase far (by linarith [mem.2])]

theorem east_label {depth : ℕ} {x : ℝ} (mem : x ∈ Icc ((depth:ℝ)+3) (2*(depth:ℝ)+3)) :
    marker depth ((2*depth+3 : ℕ) : ℝ) x = marker depth ((2*depth+1 : ℕ) : ℝ) (x + ((-2:ℤ):ℝ)) := by
  push_cast
  rw [marker_right (by linarith [mem.1]) (by linarith [mem.1]), marker_right (by linarith [mem.1]) (by linarith [mem.1])]
  congr 1
  ring

theorem mid_label {depth : ℕ} {x : ℝ} (low : (depth:ℝ) < x) (high : x < (depth:ℝ)+2) :
    marker depth ((2*depth+3 : ℕ) : ℝ) x = marker depth ((2*depth+3 : ℕ) : ℝ) (x + ((1:ℤ):ℝ)) := by
  have old := marker_phase (side := ((2*depth+3 : ℕ) : ℝ)) low (by push_cast; linarith)
  have new := marker_phase (depth := (depth:ℝ)) (side := ((2*depth+3 : ℕ) : ℝ)) (pos := x + ((1:ℤ):ℝ))
    (by push_cast; linarith) (by push_cast; linarith)
  rw [old, new, Int.fract_add_intCast]

/-- The points over the x-set `E` in the row `north`. -/
def block (depth : ℕ) {f : ℕ} (E : Set ℝ) (north : Slot f) : Set Plane :=
  {point | point 0 ∈ E ∧ point 1 ∈ band depth north}

theorem block_measurable (depth : ℕ) {f : ℕ} {E : Set ℝ} (meas : MeasurableSet E) (north : Slot f) :
    MeasurableSet (block depth E north) :=
  (meas.preimage (measurable_pi_apply 0)).inter ((band_measurable depth north).preimage (measurable_pi_apply 1))

/-- A block of the board of width `w` has the mass of the shifted block of the reference board of width `old`. -/
theorem block_price (seed : Measure Plane) (paint : Paint) (depth : ℕ) {w old f : ℕ} {E F : Set ℝ}
    (hE : MeasurableSet E) (hF : MeasurableSet F) (s : ℤ) (moves : ∀ x : ℝ, x ∈ E ↔ x + (s:ℝ) ∈ F)
    (same : ∀ x ∈ E, marker depth old x = marker depth w (x + (s:ℝ))) (north : Slot f) :
    rectBoard seed paint depth ![old, 2*depth+3] (block depth E (representative north)) =
      rectBoard seed paint depth ![w, 2*depth+2+f] (block depth F north) := by
  apply rect_region_mass seed paint (block_measurable depth hE _) (block_measurable depth hF _) ![s, offset north]
  · intro point
    exact and_congr (moves _) (band_moves depth north _)
  · intro point mem
    funext axis
    fin_cases axis
    · exact same _ mem.1
    · exact band_label depth north mem.2

theorem pair_const (a : ℕ) : (![a, a] : Fin 2 → ℕ) = fun _ => a := by
  funext axis
  fin_cases axis <;> rfl

theorem representative_idem {f : ℕ} (north : Slot f) :
    representative (representative north) = representative north := by
  rcases north with edge | idx <;> rfl

theorem massTable_block (seed : Measure Plane) (paint : Paint) (depth : ℕ) (east north : Slot 1) :
    massTable seed paint depth east north =
      rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (band depth east) north) := by
  rw [pair_const, rectBoard_square]
  rfl

/-- One row of the strip of width `2 depth + 1`: with the middle cell of the reference side it costs no more than the two
end cells of that side. -/
theorem strip_row (seed : Measure Plane) (paint : Paint) (depth : ℕ) {f : ℕ} (north : Slot f) :
    rectBoard seed paint depth ![2*depth+1, 2*depth+2+f] (block depth (Icc 0 (2*(depth:ℝ)+1)) north) +
        massTable seed paint depth (.inr 0) (representative north) ≤
      massTable seed paint depth (.inl false) (representative north) +
        massTable seed paint depth (.inl true) (representative north) := by
  have hd : (0:ℝ) ≤ depth := Nat.cast_nonneg _
  have west := block_price seed paint depth (w := 2*depth+1) (old := 2*depth+3) (E := Ico (0:ℝ) ((depth:ℝ)+1))
    (F := Ico (0:ℝ) ((depth:ℝ)+1)) measurableSet_Ico measurableSet_Ico 0 (fun x => by simp) (fun x mem => west_label mem) north
  have east := block_price seed paint depth (w := 2*depth+1) (old := 2*depth+3) (E := Icc ((depth:ℝ)+3) (2*(depth:ℝ)+3))
    (F := Icc ((depth:ℝ)+1) (2*(depth:ℝ)+1)) measurableSet_Icc measurableSet_Icc (-2)
    (fun x => by
      simp only [mem_Icc]; push_cast
      constructor <;> rintro ⟨lo, hi⟩ <;> constructor <;> linarith)
    (fun x mem => east_label mem) north
  have open_ := block_price seed paint depth (w := 2*depth+3) (old := 2*depth+3) (f := 1) (E := Ioo ((depth:ℝ)+1) ((depth:ℝ)+2))
    (F := Ioo ((depth:ℝ)+2) ((depth:ℝ)+3)) measurableSet_Ioo measurableSet_Ioo 1
    (fun x => by
      simp only [mem_Ioo]; push_cast
      constructor <;> rintro ⟨lo, hi⟩ <;> constructor <;> linarith)
    (fun x mem => mid_label (by linarith [mem.1]) mem.2) (representative north)
  have line := block_price seed paint depth (w := 2*depth+3) (old := 2*depth+3) (f := 1) (E := {(depth:ℝ)+1})
    (F := {(depth:ℝ)+2}) (measurableSet_singleton _) (measurableSet_singleton _) 1
    (fun x => by
      simp only [mem_singleton_iff]; push_cast
      constructor <;> intro found <;> linarith)
    (fun x mem => by
      have value : x = (depth:ℝ)+1 := mem
      exact mid_label (by linarith) (by linarith)) (representative north)
  rw [representative_idem] at open_ line
  have open' : rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (Ioo ((depth:ℝ)+1) ((depth:ℝ)+2)) (representative north)) =
      rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (Ioo ((depth:ℝ)+2) ((depth:ℝ)+3)) (representative north)) := open_
  have line' : rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth {(depth:ℝ)+1} (representative north)) =
      rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth {(depth:ℝ)+2} (representative north)) := line
  rw [massTable_block, massTable_block, massTable_block]
  have split : rectBoard seed paint depth ![2*depth+1, 2*depth+2+f] (block depth (Icc 0 (2*(depth:ℝ)+1)) north) ≤
      rectBoard seed paint depth ![2*depth+1, 2*depth+2+f] (block depth (Ico (0:ℝ) ((depth:ℝ)+1)) north) +
        rectBoard seed paint depth ![2*depth+1, 2*depth+2+f] (block depth (Icc ((depth:ℝ)+1) (2*(depth:ℝ)+1)) north) := by
    refine (measure_mono ?_).trans (measure_union_le _ _)
    intro point mem
    have inside : (0 ≤ point 0 ∧ point 0 ≤ 2*(depth:ℝ)+1) ∧ point 1 ∈ band depth north := mem
    by_cases left : point 0 < (depth:ℝ)+1
    · exact Or.inl ⟨⟨inside.1.1, left⟩, inside.2⟩
    · exact Or.inr ⟨⟨not_lt.mp left, inside.1.2⟩, inside.2⟩
  have low : rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (Ico (0:ℝ) ((depth:ℝ)+1)) (representative north)) +
        rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth {(depth:ℝ)+1} (representative north)) ≤
      rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (band depth (.inl false : Slot 1)) (representative north)) := by
    rw [← measure_union (Set.disjoint_left.mpr fun point here there => by
      have less : point 0 < (depth:ℝ)+1 := here.1.2
      have value : point 0 = (depth:ℝ)+1 := there.1
      linarith) (block_measurable depth (measurableSet_singleton _) _)]
    refine measure_mono (Set.union_subset ?_ ?_)
    · intro point mem
      have first : 0 ≤ point 0 ∧ point 0 < (depth:ℝ)+1 := mem.1
      exact ⟨(⟨first.1, first.2.le⟩ : point 0 ∈ Icc (0:ℝ) ((depth:ℝ)+1)), mem.2⟩
    · intro point mem
      have value : point 0 = (depth:ℝ)+1 := mem.1
      exact ⟨(⟨by linarith, value.le⟩ : point 0 ∈ Icc (0:ℝ) ((depth:ℝ)+1)), mem.2⟩
  have high : rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (Ioo ((depth:ℝ)+2) ((depth:ℝ)+3)) (representative north)) +
        rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (Icc ((depth:ℝ)+3) (2*(depth:ℝ)+3)) (representative north)) ≤
      rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (band depth (.inl true : Slot 1)) (representative north)) := by
    rw [← measure_union (Set.disjoint_left.mpr fun point here there => by
      have less : point 0 < (depth:ℝ)+3 := here.1.2
      have more : (depth:ℝ)+3 ≤ point 0 := there.1.1
      linarith) (block_measurable depth measurableSet_Icc _)]
    have whole {x : ℝ} (lo : (depth:ℝ)+2 < x) (hi : x ≤ 2*(depth:ℝ)+3) : x ∈ band depth (.inl true : Slot 1) := by
      show x ∈ Ioc ((depth : ℝ) + 1 + ((1:ℕ):ℝ)) (2 * (depth : ℝ) + 2 + ((1:ℕ):ℝ))
      rw [Nat.cast_one]
      constructor <;> linarith
    refine measure_mono (Set.union_subset ?_ ?_)
    · intro point mem
      have first : (depth:ℝ)+2 < point 0 ∧ point 0 < (depth:ℝ)+3 := mem.1
      exact ⟨whole first.1 (by linarith [first.2]), mem.2⟩
    · intro point mem
      have first : (depth:ℝ)+3 ≤ point 0 ∧ point 0 ≤ 2*(depth:ℝ)+3 := mem.1
      exact ⟨whole (by linarith [first.1]) first.2, mem.2⟩
  have mid : rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (band depth (.inr 0 : Slot 1)) (representative north)) ≤
      rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (Ioo ((depth:ℝ)+1) ((depth:ℝ)+2)) (representative north)) +
        rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth {(depth:ℝ)+2} (representative north)) := by
    refine (measure_mono ?_).trans (measure_union_le _ _)
    intro point mem
    have first : (depth:ℝ)+1 < point 0 ∧ point 0 ≤ (depth:ℝ)+2 := by simpa [band] using mem.1
    rcases lt_or_eq_of_le first.2 with less | value
    · exact Or.inl ⟨⟨first.1, less⟩, mem.2⟩
    · exact Or.inr ⟨value, mem.2⟩
  calc
    _ ≤ (rectBoard seed paint depth ![2*depth+1, 2*depth+2+f] (block depth (Ico (0:ℝ) ((depth:ℝ)+1)) north) +
          rectBoard seed paint depth ![2*depth+1, 2*depth+2+f] (block depth (Icc ((depth:ℝ)+1) (2*(depth:ℝ)+1)) north)) +
        (rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (Ioo ((depth:ℝ)+1) ((depth:ℝ)+2)) (representative north)) +
          rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth {(depth:ℝ)+2} (representative north))) :=
      add_le_add split mid
    _ = (rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (Ico (0:ℝ) ((depth:ℝ)+1)) (representative north)) +
          rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth {(depth:ℝ)+1} (representative north))) +
        (rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (Ioo ((depth:ℝ)+2) ((depth:ℝ)+3)) (representative north)) +
          rectBoard seed paint depth ![2*depth+3, 2*depth+3] (block depth (Icc ((depth:ℝ)+3) (2*(depth:ℝ)+3)) (representative north))) := by
      rw [← west, ← east, open', ← line']
      ring
    _ ≤ _ := add_le_add low high

theorem sum_slots {f : ℕ} (value : Slot 1 → ENNReal) : ∑ north : Slot f, value (representative north) =
    value (.inl true) + value (.inl false) + (f:ENNReal) * value (.inr 0) := by
  first
    | (rw [Fintype.sum_sum_type, Fintype.sum_bool]
       show value (.inl true) + value (.inl false) + ∑ _idx : Fin f, value (.inr 0) = _
       rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul])
    | (simp [Slot, Fintype.sum_sum_type, representative, Fintype.sum_bool, nsmul_eq_mul]; done)

/-- **The whole mass of the strip of width `2 depth + 1`** and height `2 depth + 2 + f`, from the nine prices. -/
theorem strip_budget (seed : Measure Plane) (paint : Paint) (depth f : ℕ) :
    rectBoard seed paint depth ![2*depth+1, 2*depth+2+f] (rect ![((2*depth+1 : ℕ) : ℝ), ((2*depth+2+f : ℕ) : ℝ)]) +
        (endWalls (massTable seed paint depth) + (f:ENNReal) * core (massTable seed paint depth)) ≤
      outside (massTable seed paint depth) + (f:ENNReal) * sideWalls (massTable seed paint depth) := by
  have cover : rect ![((2*depth+1 : ℕ) : ℝ), ((2*depth+2+f : ℕ) : ℝ)] ⊆
      ⋃ north : Slot f, block depth (Icc 0 (2*(depth:ℝ)+1)) north := by
    intro point mem
    have first : 0 ≤ point 0 ∧ point 0 ≤ ((2*depth+1 : ℕ) : ℝ) := mem 0
    have second : 0 ≤ point 1 ∧ point 1 ≤ ((2*depth+2+f : ℕ) : ℝ) := mem 1
    have firstHigh : point 0 ≤ 2*(depth:ℝ)+1 := by
      have bound := first.2
      push_cast at bound
      linarith
    have secondHigh : point 1 ≤ 2*(depth:ℝ)+2+f := by
      have bound := second.2
      push_cast at bound
      linarith
    obtain ⟨north, yy⟩ := band_covers depth f second.1 secondHigh
    exact mem_iUnion.mpr ⟨north, ⟨first.1, firstHigh⟩, yy⟩
  calc
    _ ≤ (∑ north : Slot f, rectBoard seed paint depth ![2*depth+1, 2*depth+2+f] (block depth (Icc 0 (2*(depth:ℝ)+1)) north)) +
          (endWalls (massTable seed paint depth) + (f:ENNReal) * core (massTable seed paint depth)) :=
      add_le_add ((measure_mono cover).trans (measure_iUnion_fintype_le ..)) le_rfl
    _ = (∑ north : Slot f, rectBoard seed paint depth ![2*depth+1, 2*depth+2+f] (block depth (Icc 0 (2*(depth:ℝ)+1)) north)) +
          ∑ north : Slot f, massTable seed paint depth (.inr 0) (representative north) := by
      rw [sum_slots (massTable seed paint depth (.inr 0))]
      simp only [endWalls, core, Fintype.sum_bool]
    _ = ∑ north : Slot f, (rectBoard seed paint depth ![2*depth+1, 2*depth+2+f] (block depth (Icc 0 (2*(depth:ℝ)+1)) north) +
          massTable seed paint depth (.inr 0) (representative north)) := Finset.sum_add_distrib.symm
    _ ≤ ∑ north : Slot f, (massTable seed paint depth (.inl false) (representative north) +
          massTable seed paint depth (.inl true) (representative north)) :=
      Finset.sum_le_sum fun north _ => strip_row seed paint depth north
    _ = _ := by
      rw [sum_slots (fun row => massTable seed paint depth (.inl false) row + massTable seed paint depth (.inl true) row)]
      simp only [outside, sideWalls, Fintype.sum_bool]
      ring

/-! ### The literal strip of width 21 -/

/-- The corners of the literal board leave room for the line density: `477 - (484 - σ) > 3/100`. -/
theorem outside_tape_mend : outside Board49.tapeTable + ENNReal.ofReal (3/100) < 477 := by
  simp only [outside, Fintype.sum_bool, Board49.tapeTable, Board49.slotIndex, Board49.price_00, Board49.price_02,
    Board49.price_20, Board49.price_22, Board49.normalized_add]
  unfold Board49.normalized
  rw [← ENNReal.ofReal_add (by positivity) (by norm_num), show (477 : ENNReal) = ENNReal.ofReal (477 : ℝ) by norm_num]
  apply (ENNReal.ofReal_lt_ofReal_iff (q := 477) (by norm_num)).2
  norm_num [Board49.unit]

/-- The mended board of `[0, 21] × [0, height]`: the family's table, each axis read with its own side, and the line
density `3/2000` on `x = 21/2` for `y ≤ 10` and `y ≥ height - 10`. -/
def strip21 (height : ℕ) : Measure Plane :=
  rectBoard Board49.seed Board49.paint 10 ![21, height] + endRail (21/2) (ENNReal.ofReal (3/2000)) 10 height

theorem rect_measurable (side : Fin 2 → ℝ) : MeasurableSet (rect side) := by
  have form : rect side = ⋂ axis : Fin 2, (fun point : Plane => point axis) ⁻¹' Icc 0 (side axis) := by
    ext point
    simp only [mem_iInter, mem_preimage, mem_Icc]
    exact Iff.rfl
  rw [form]
  exact MeasurableSet.iInter fun axis => measurableSet_Icc.preimage (measurable_pi_apply axis)

theorem strip21_light {b : ℕ} (high : 22 ≤ b) : strip21 b (rect ![(21:ℝ), (b:ℝ)]) < ((21*b-7 : ℕ) : ENNReal) := by
  obtain ⟨f, rfl⟩ := Nat.exists_eq_add_of_le high
  have width : ((2*10+1 : ℕ) : ℝ) = 21 := by norm_num
  have table := strip_budget Board49.seed Board49.paint 10 f
  rw [Board49.integrals, endWalls_tape, sideWalls_tape, Board49.core_tape, mul_one, width] at table
  have budget : rectBoard Board49.seed Board49.paint 10 ![21, 22+f] (rect ![(21:ℝ), ((22+f : ℕ) : ℝ)]) + (22 + (f:ENNReal)) ≤
      outside Board49.tapeTable + (f:ENNReal) * 22 := table
  have rail : endRail (21/2) (ENNReal.ofReal (3/2000)) 10 ((22+f : ℕ) : ℝ) (rect ![(21:ℝ), ((22+f : ℕ) : ℝ)]) ≤ ENNReal.ofReal (3/100) := by
    refine (endRail_total _ _ 10 _ (rect_measurable _)).trans_eq ?_
    rw [← ENNReal.ofReal_add (by positivity) (by positivity), ← ENNReal.ofReal_mul (by norm_num)]
    congr 1
    norm_num
  have finite : (f:ENNReal) * 22 ≠ ⊤ := ENNReal.mul_ne_top (ENNReal.natCast_ne_top _) (by norm_num)
  have key : strip21 (22+f) (rect ![(21:ℝ), ((22+f : ℕ) : ℝ)]) + (22 + (f:ENNReal)) <
      ((21*(22+f)-7 : ℕ) : ENNReal) + (22 + (f:ENNReal)) := by
    calc
      _ = (rectBoard Board49.seed Board49.paint 10 ![21, 22+f] (rect ![(21:ℝ), ((22+f : ℕ) : ℝ)]) + (22 + (f:ENNReal))) +
            endRail (21/2) (ENNReal.ofReal (3/2000)) 10 ((22+f : ℕ) : ℝ) (rect ![(21:ℝ), ((22+f : ℕ) : ℝ)]) := by
        rw [strip21, Measure.add_apply]; ring
      _ ≤ (outside Board49.tapeTable + (f:ENNReal) * 22) + ENNReal.ofReal (3/100) := add_le_add budget rail
      _ = (outside Board49.tapeTable + ENNReal.ofReal (3/100)) + (f:ENNReal) * 22 := by ring
      _ < 477 + (f:ENNReal) * 22 := ENNReal.add_lt_add_right finite outside_tape_mend
      _ = _ := by
        have count : 477 + f*22 = 21*(22+f)-7 + (22+f) := by omega
        exact_mod_cast congrArg (Nat.cast : ℕ → ENNReal) count
  exact lt_of_add_lt_add_right key

/-- One cover of `[0, 21] × [0, 23]` covers `[0, 21] × [0, b]` for every `b ≥ 22`. -/
theorem strip21_cover (cover : IsRectCover ![21, 23] (strip21 23)) {b : ℕ} (high : 22 ≤ b) :
    IsRectCover ![21, (b:ℝ)] (strip21 b) := by
  have width : ((21:ℕ):ℝ) = 21 := by norm_num
  have tall : 2*((10:ℕ):ℝ)+3 = 23 := by norm_num
  have top : ((23:ℕ):ℝ) = 23 := by norm_num
  have start := strip_cover_of_reference (depth := 10) (width := 21) (height := b) high Board49.seed Board49.paint
    (21/2) (ENNReal.ofReal (3/2000))
  rw [width, tall] at start
  unfold strip21 at cover ⊢
  rw [top] at cover
  exact start cover

/-- **Width 21.** Let `b ≥ 22`. If `21 b - 7` unit squares with pairwise disjoint interiors, any rotations, lie in
`[0, A] × [0, B]`, then `21 ≤ A` or `b ≤ B`. -/
theorem strip21_deficit (cover : IsRectCover ![21, 23] (strip21 23)) {b : ℕ} (high : 22 ≤ b) {A B : ℝ}
    (packed : RectPackable (21*b-7) A B) : (21:ℝ) ≤ A ∨ (b:ℝ) ≤ B := by
  by_contra small
  have smallA : A < 21 := not_le.mp fun h => small (Or.inl h)
  have smallB : B < (b:ℝ) := not_le.mp fun h => small (Or.inr h)
  exact not_rectPackable_of_cover (strip21_cover cover high) (strip21_light high) smallA smallB packed

/-! ### The two axes exchanged, and the theorem for all `a, b ≥ 21` -/

/-- The tile reflected in the diagonal. -/
def mirror (tile : USq) : USq := ⟨tile.y, tile.x, -tile.angle⟩

/-- The point reflected in the diagonal. -/
def exchange (point : Plane) : Plane := ![point 1, point 0]

theorem mirror_u (tile : USq) (point : Plane) : (mirror tile).u point = tile.v (exchange point) := by
  show (point 0 - tile.y) * Real.cos (-tile.angle) + (point 1 - tile.x) * Real.sin (-tile.angle) =
    -(point 1 - tile.x) * Real.sin tile.angle + (point 0 - tile.y) * Real.cos tile.angle
  rw [Real.cos_neg, Real.sin_neg]
  ring

theorem mirror_v (tile : USq) (point : Plane) : (mirror tile).v point = tile.u (exchange point) := by
  show -(point 0 - tile.y) * Real.sin (-tile.angle) + (point 1 - tile.x) * Real.cos (-tile.angle) =
    (point 1 - tile.x) * Real.cos tile.angle + (point 0 - tile.y) * Real.sin tile.angle
  rw [Real.cos_neg, Real.sin_neg]
  ring

theorem RectPackable.swap {n : ℕ} {A B : ℝ} (packed : RectPackable n A B) : RectPackable n B A := by
  obtain ⟨tiles, inside, apart⟩ := packed
  refine ⟨fun idx => mirror (tiles idx), fun idx point mem => ?_, fun one two ne => ?_⟩
  · have source : exchange point ∈ (tiles idx).closedSet := by
      rw [USq.mem_closedSet, mirror_u, mirror_v] at mem
      exact USq.mem_closedSet.mpr ⟨mem.2, mem.1⟩
    have first : 0 ≤ point 1 ∧ point 1 ≤ A := inside idx source 0
    have second : 0 ≤ point 0 ∧ point 0 ≤ B := inside idx source 1
    show ∀ axis : Fin 2, 0 ≤ point axis ∧ point axis ≤ (![B, A] : Fin 2 → ℝ) axis
    exact Fin.forall_fin_two.mpr ⟨second, first⟩
  · refine Set.disjoint_left.mpr fun point here there => ?_
    rw [USq.mem_openSet, mirror_u, mirror_v] at here there
    exact Set.disjoint_left.mp (apart one two ne) (USq.mem_openSet.mpr ⟨here.2, here.1⟩ : exchange point ∈ _)
      (USq.mem_openSet.mpr ⟨there.2, there.1⟩)

theorem RectPackable.mono {n : ℕ} {A B A' B' : ℝ} (packed : RectPackable n A B) (first : A ≤ A') (second : B ≤ B') :
    RectPackable n A' B' := by
  obtain ⟨tiles, inside, apart⟩ := packed
  refine ⟨tiles, fun idx point mem => ?_, apart⟩
  have one : 0 ≤ point 0 ∧ point 0 ≤ A := inside idx mem 0
  have two : 0 ≤ point 1 ∧ point 1 ≤ B := inside idx mem 1
  show ∀ axis : Fin 2, 0 ≤ point axis ∧ point axis ≤ (![A', B'] : Fin 2 → ℝ) axis
  exact Fin.forall_fin_two.mpr ⟨⟨one.1, one.2.trans first⟩, ⟨two.1, two.2.trans second⟩⟩

/-- **The two-parameter theorem for all `a, b ≥ 21`**, from the cover of side 23, the cover of `[0, 21] × [0, 23]` and
the cell `s(434) = 21`: if `a b - 7` unit squares with pairwise disjoint interiors, any rotations, lie in
`[0, A] × [0, B]`, then `a ≤ A` or `b ≤ B`. -/
theorem rect_deficit_from_21 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23)) (cell : IsOptimal 434 21)
    {a b : ℕ} (wide : 21 ≤ a) (high : 21 ≤ b) {A B : ℝ} (packed : RectPackable (a*b-7) A B) :
    (a : ℝ) ≤ A ∨ (b : ℝ) ≤ B := by
  rcases Nat.eq_or_lt_of_le wide with rfl | wider
  · rcases Nat.eq_or_lt_of_le high with rfl | higher
    · by_contra small
      have smallA : A < ((21:ℕ):ℝ) := not_le.mp fun h => small (Or.inl h)
      have smallB : B < ((21:ℕ):ℝ) := not_le.mp fun h => small (Or.inr h)
      have square : Packable 434 (max A B) :=
        (rectPackable_square _ _).mp (RectPackable.mono packed (le_max_left A B) (le_max_right A B))
      have least := cell.2 _ square
      have less : max A B < 21 := by
        have bound := max_lt smallA smallB
        push_cast at bound
        exact bound
      exact absurd least (not_le.mpr less)
    · have found := strip21_deficit strip higher packed
      exact_mod_cast found
  · rcases Nat.eq_or_lt_of_le high with rfl | higher
    · have turned : RectPackable (21*a-7) B A := by
        rw [Nat.mul_comm 21 a]
        exact packed.swap
      have found := (strip21_deficit strip wider turned).symm
      exact_mod_cast found
    · exact rect_deficit_of_cover cover wider higher packed

/-- The same as a count: for `a, b ≥ 21` a rectangle of width strictly below `a` and height strictly below `b` holds at
most `a b - 8` unit squares. -/
theorem rect_count_from_21 (cover : IsMeasureCover 23 (Painted42.board Board49.seed Board49.paint 10 23))
    (strip : IsRectCover ![21, 23] (strip21 23)) (cell : IsOptimal 434 21)
    {a b : ℕ} (wide : 21 ≤ a) (high : 21 ≤ b) {A B : ℝ} (narrow : A < a) (low : B < b) {n : ℕ}
    (packed : RectPackable n A B) : n + 8 ≤ a*b := by
  by_contra many
  have enough : a*b-7 ≤ n := by omega
  rcases rect_deficit_from_21 cover strip cell wide high (RectPackable.of_le enough packed) with full | full
  · exact absurd narrow (not_lt.mpr full)
  · exact absurd low (not_lt.mpr full)

#print axioms endRail_move
#print axioms strip_cover_of_reference
#print axioms strip_row
#print axioms strip_budget
#print axioms outside_tape_mend
#print axioms strip21_light
#print axioms strip21_cover
#print axioms strip21_deficit
#print axioms RectPackable.swap
#print axioms rect_deficit_from_21
#print axioms rect_count_from_21

end SqPack.O1
