import SqPack.Draft.R50Physical

/-!
Round 50 (Fable).  The first half of the identification of the painted measure of `R49Physical`
(`Painted42.board seed paint 10 23`) with the literal's pixels and rails: hypothesis `integrals` of
`deficit_of_cover_and_prices`, and the lower bounds that the cover hypothesis needs.

* `seed_setLIntegral`: an integral against the seed is one plane integral over the unit cell and
  twenty line integrals over the seed's segments (the area / horizontal / vertical split).
* `panel_split`: the mass that one panel gives to a measurable set, in that form.
* `floor_reference`, `paint_area`: off the rails the paint of the panel `(east, north)` of the
  reference side is the constant `100 * pixel 23 (column north) (column east) / unit`.

Nothing here is assumed.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.Board49

/-- The half-open unit cell that carries the area part of the seed. -/
def cell : Set Plane := {point | point 0 ∈ Ico (0:ℝ) 1 ∧ point 1 ∈ Ico (0:ℝ) 1}

theorem cell_measurable : MeasurableSet cell :=
  (measurableSet_Ico.preimage (measurable_pi_apply 0)).inter
    (measurableSet_Ico.preimage (measurable_pi_apply 1))

/-- The parametrisation of a seed segment. -/
def segMap (vertical : Bool) (phase : Fin 10) (pos : ℝ) : Plane :=
  if vertical then ![(phase.val : ℝ) / 10, pos] else ![pos, (phase.val : ℝ) / 10]

theorem seedSegment_eq (vertical : Bool) (phase : Fin 10) :
    seedSegment vertical phase =
      ((volume : Measure ℝ).restrict (Ico 0 1)).map (segMap vertical phase) := rfl

theorem segMap_false (phase : Fin 10) :
    segMap false phase = fun pos : ℝ => (![pos, (phase.val : ℝ) / 10] : Plane) := by
  funext pos
  simp [segMap]

theorem segMap_true (phase : Fin 10) :
    segMap true phase = fun pos : ℝ => (![(phase.val : ℝ) / 10, pos] : Plane) := by
  funext pos
  simp [segMap]

theorem embedding_row (height : ℝ) :
    MeasurableEmbedding (fun pos : ℝ => (![pos, height] : Plane)) := by
  refine ⟨fun a b h => ?_, ?_, fun s hs => ?_⟩
  · have first := congrFun h 0
    simpa using first
  · refine measurable_pi_iff.mpr fun axis => ?_
    fin_cases axis
    · show Measurable fun pos : ℝ => pos
      exact measurable_id'
    · show Measurable fun _ : ℝ => height
      exact measurable_const
  · have image : (fun pos : ℝ => (![pos, height] : Plane)) '' s =
        {point : Plane | point 0 ∈ s ∧ point 1 = height} := by
      ext point
      constructor
      · rintro ⟨pos, mem, rfl⟩
        exact ⟨by simpa using mem, by simp⟩
      · rintro ⟨first, second⟩
        refine ⟨point 0, first, ?_⟩
        funext axis
        fin_cases axis
        · simp
        · simp [second]
    rw [image]
    exact (hs.preimage (measurable_pi_apply 0)).inter
      ((measurableSet_singleton height).preimage (measurable_pi_apply 1))

theorem embedding_col (abscissa : ℝ) :
    MeasurableEmbedding (fun pos : ℝ => (![abscissa, pos] : Plane)) := by
  refine ⟨fun a b h => ?_, ?_, fun s hs => ?_⟩
  · have second := congrFun h 1
    simpa using second
  · refine measurable_pi_iff.mpr fun axis => ?_
    fin_cases axis
    · show Measurable fun _ : ℝ => abscissa
      exact measurable_const
    · show Measurable fun pos : ℝ => pos
      exact measurable_id'
  · have image : (fun pos : ℝ => (![abscissa, pos] : Plane)) '' s =
        {point : Plane | point 0 = abscissa ∧ point 1 ∈ s} := by
      ext point
      constructor
      · rintro ⟨pos, mem, rfl⟩
        exact ⟨by simp, by simpa using mem⟩
      · rintro ⟨first, second⟩
        refine ⟨point 1, second, ?_⟩
        funext axis
        fin_cases axis
        · simp [first]
        · simp
    rw [image]
    exact ((measurableSet_singleton abscissa).preimage (measurable_pi_apply 0)).inter
      (hs.preimage (measurable_pi_apply 1))

theorem segMap_embedding (vertical : Bool) (phase : Fin 10) :
    MeasurableEmbedding (segMap vertical phase) := by
  cases vertical
  · rw [segMap_false]
    exact embedding_row _
  · rw [segMap_true]
    exact embedding_col _

/-- An integral against one seed segment is an integral over a subset of `[0, 1)`. -/
theorem seedSegment_setLIntegral (vertical : Bool) (phase : Fin 10) (f : Plane → ENNReal)
    (T : Set Plane) :
    ∫⁻ point in T, f point ∂(seedSegment vertical phase) =
      ∫⁻ pos in (segMap vertical phase) ⁻¹' T ∩ Ico (0:ℝ) 1, f (segMap vertical phase pos) := by
  rw [seedSegment_eq, (segMap_embedding vertical phase).restrict_map,
    (segMap_embedding vertical phase).lintegral_map, Measure.restrict_restrict' measurableSet_Ico]

theorem restrict_fin_sum {ι : Type*} (s : Finset ι) (μ : ι → Measure Plane) (T : Set Plane) :
    (∑ i ∈ s, μ i).restrict T = ∑ i ∈ s, (μ i).restrict T := by
  classical
  refine Finset.induction_on s ?_ ?_
  · simp
  · intro a s ha ih
    rw [Finset.sum_insert ha, Finset.sum_insert ha, Measure.restrict_add, ih]

theorem lintegral_fin_sum {ι : Type*} (s : Finset ι) (f : Plane → ENNReal)
    (μ : ι → Measure Plane) :
    ∫⁻ a, f a ∂(∑ i ∈ s, μ i) = ∑ i ∈ s, ∫⁻ a, f a ∂(μ i) := by
  classical
  refine Finset.induction_on s ?_ ?_
  · simp
  · intro a s ha ih
    rw [Finset.sum_insert ha, Finset.sum_insert ha, lintegral_add_measure, ih]

/-- THE SPLIT OF THE SEED: area, horizontal segments, vertical segments. -/
theorem seed_setLIntegral (f : Plane → ENNReal) (T : Set Plane) :
    ∫⁻ point in T, f point ∂seed =
      ∫⁻ point in T ∩ cell, f point ∂(volume : Measure Plane) +
      (∑ phase : Fin 10,
        ∫⁻ pos in (segMap false phase) ⁻¹' T ∩ Ico (0:ℝ) 1, f (segMap false phase pos)) +
      ∑ phase : Fin 10,
        ∫⁻ pos in (segMap true phase) ⁻¹' T ∩ Ico (0:ℝ) 1, f (segMap true phase pos) := by
  have area : ((volume : Measure Plane).restrict
      {point : Plane | point 0 ∈ Ico (0:ℝ) 1 ∧ point 1 ∈ Ico (0:ℝ) 1}).restrict T =
      (volume : Measure Plane).restrict (T ∩ cell) :=
    Measure.restrict_restrict' cell_measurable
  unfold seed
  rw [Measure.restrict_add, Measure.restrict_add, lintegral_add_measure, lintegral_add_measure,
    restrict_fin_sum, restrict_fin_sum, lintegral_fin_sum, lintegral_fin_sum, area]
  simp only [seedSegment_setLIntegral]

/-- The mass that the panel `idx` of the reference board gives to a measurable set. -/
theorem panel_split (idx : Painted42.Lattice) {S : Set Plane} (hS : MeasurableSet S) :
    Painted42.panel seed paint 10 23 idx S =
      ∫⁻ point in (Painted42.place idx) ⁻¹' S ∩ cell,
          paint (Painted42.signature 10 23 (Painted42.place idx point)) point
            ∂(volume : Measure Plane) +
      (∑ phase : Fin 10,
        ∫⁻ pos in (segMap false phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩ Ico (0:ℝ) 1,
          paint (Painted42.signature 10 23 (Painted42.place idx (segMap false phase pos)))
            (segMap false phase pos)) +
      ∑ phase : Fin 10,
        ∫⁻ pos in (segMap true phase) ⁻¹' ((Painted42.place idx) ⁻¹' S) ∩ Ico (0:ℝ) 1,
          paint (Painted42.signature 10 23 (Painted42.place idx (segMap true phase pos)))
            (segMap true phase pos) := by
  have meas : Measurable (Painted42.place idx) := by unfold Painted42.place; fun_prop
  rw [Painted42.panel, Measure.map_apply meas hS, withDensity_apply _ (meas hS), seed_setLIntegral]

/-- The coordinate of the reference side that the paint reads at a board coordinate. -/
def reference (coordinate : ℝ) : ℝ := representativeCoordinate (Painted42.marker 10 23 coordinate)

theorem reference_low {coordinate : ℝ} (h : coordinate ≤ 10) : reference coordinate = coordinate := by
  unfold reference Painted42.marker
  rw [if_pos h]
  rfl

theorem reference_high {coordinate : ℝ} (h : 13 ≤ coordinate) :
    reference coordinate = coordinate := by
  have notLow : ¬ coordinate ≤ 10 := by linarith
  have far : (23:ℝ) - 10 ≤ coordinate := by linarith
  unfold reference Painted42.marker
  rw [if_neg notLow, if_pos far]
  show (23:ℝ) - (23 - coordinate) = coordinate
  ring

theorem reference_wall {coordinate : ℝ} (lo : 10 < coordinate) (hi : coordinate < 13) :
    reference coordinate = 11 + Int.fract coordinate := by
  have notLow : ¬ coordinate ≤ 10 := not_le.mpr lo
  have notFar : ¬ (23:ℝ) - 10 ≤ coordinate := by linarith
  unfold reference Painted42.marker
  rw [if_neg notLow, if_neg notFar]
  rfl

/-- The pixel column (or row) of the reference side that the unit cell `n` is painted from. -/
def column (n : ℕ) : ℕ := if 10 ≤ n ∧ n ≤ 12 then 11 else n

theorem floor_reference {n : ℕ} (fit : n ≤ 22) {x : ℝ} (lo : 0 < x) (hi : x < 1) :
    ⌊reference (x + n)⌋₊ = column n := by
  have nonneg : (0:ℝ) ≤ n := Nat.cast_nonneg n
  by_cases low : n ≤ 9
  · have bound : (n : ℝ) ≤ 9 := by exact_mod_cast low
    rw [reference_low (coordinate := x + n) (by linarith), column, if_neg (by omega)]
    exact (Nat.floor_eq_iff (by linarith)).mpr ⟨by linarith, by linarith⟩
  · by_cases high : 13 ≤ n
    · have bound : (13 : ℝ) ≤ n := by exact_mod_cast high
      rw [reference_high (coordinate := x + n) (by linarith), column, if_neg (by omega)]
      exact (Nat.floor_eq_iff (by linarith)).mpr ⟨by linarith, by linarith⟩
    · have atLeast : (10 : ℝ) ≤ n := by exact_mod_cast (by omega : 10 ≤ n)
      have atMost : (n : ℝ) ≤ 12 := by exact_mod_cast (by omega : n ≤ 12)
      have fract : Int.fract (x + (n : ℝ)) = x := by
        rw [show x + (n : ℝ) = x + ((n : ℤ) : ℝ) by simp, Int.fract_add_intCast]
        exact Int.fract_eq_self.mpr ⟨lo.le, hi⟩
      rw [reference_wall (coordinate := x + n) (by linarith) (by linarith), fract, column,
        if_pos (by omega)]
      exact (Nat.floor_eq_iff (by linarith)).mpr ⟨by push_cast; linarith, by push_cast; linarith⟩

/-- OFF THE RAILS the paint of the panel `(east, north)` is one pixel density of the literal. -/
theorem paint_area (idx : Painted42.Lattice) {east north : ℕ} (he : idx 0 = east)
    (hn : idx 1 = north) (eastFit : east ≤ 22) (northFit : north ≤ 22) {point : Plane}
    (x0 : 0 < point 0) (x1 : point 0 < 1) (y0 : 0 < point 1) (y1 : point 1 < 1)
    (offX : ¬ onRail (point 0)) (offY : ¬ onRail (point 1)) :
    paint (Painted42.signature 10 23 (Painted42.place idx point)) point =
      normalized (100 * pixel 23 (column north) (column east)) := by
  have ex : Painted42.place idx point 0 = point 0 + east := by
    simp [Painted42.place, Painted42.displacement, he]
  have ey : Painted42.place idx point 1 = point 1 + north := by
    simp [Painted42.place, Painted42.displacement, hn]
  have read (c : ℝ) :
      representativeCoordinate (Painted42.marker ((10:ℕ):ℝ) ((23:ℕ):ℝ) c) = reference c := by
    simp [reference]
  have value : paint (Painted42.signature 10 23 (Painted42.place idx point)) point =
      normalized (100 * pixel 23 ⌊reference (point 1 + north)⌋₊ ⌊reference (point 0 + east)⌋₊) := by
    unfold paint
    simp only [Painted42.signature, if_neg offY, if_neg offX, ex, ey, read]
  rw [value, floor_reference northFit y0 y1, floor_reference eastFit x0 x1]

#print axioms seed_setLIntegral
#print axioms panel_split
#print axioms floor_reference
#print axioms paint_area

end SqPack.Board49
