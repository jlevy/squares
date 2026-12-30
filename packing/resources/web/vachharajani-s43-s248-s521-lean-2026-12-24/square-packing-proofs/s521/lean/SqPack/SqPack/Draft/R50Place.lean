import SqPack.Draft.R50Price

/-!
Round 50 (Fable).  THE LITERAL IN PHYSICAL COORDINATES (`board_physical`): the terms of
`board_literal` without the panel maps.  For a measurable `S ⊆ [0, 23]^2` the painted reference
board gives

* each unit cell `[east, east + 1) × [north, north + 1)` its pixel density times the area of `S`
  in the cell,
* each tenth of each rail its rail entry times the length of `S` on that tenth,

with the lookups `column`, `railRow` of `R50Seed` / `R50Rail`.  This is the form the leaf rules of
the cover (inner squares, eroded pixels, signed chords) bound from below.  Nothing is assumed.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.Board49

/-- The unit cell `[east, east + 1) × [north, north + 1)` of the reference side. -/
def cellAt (east north : ℕ) : Set Plane :=
  {point | point 0 ∈ Ico (east : ℝ) (east + 1) ∧ point 1 ∈ Ico (north : ℝ) (north + 1)}

theorem area_physical (east north : ℕ) (S : Set Plane) :
    (volume : Measure Plane) ((Painted42.place ![(east : ℤ), (north : ℤ)]) ⁻¹' S ∩ cell) =
      volume (S ∩ cellAt east north) := by
  have shift : (Painted42.place ![(east : ℤ), (north : ℤ)]) ⁻¹' S ∩ cell =
      (fun point : Plane => point + Painted42.displacement ![(east : ℤ), (north : ℤ)]) ⁻¹'
        (S ∩ cellAt east north) := by
    ext point
    have ex : (point + Painted42.displacement ![(east : ℤ), (north : ℤ)]) 0 = point 0 + east := by
      simp [Painted42.displacement]
    have ey : (point + Painted42.displacement ![(east : ℤ), (north : ℤ)]) 1 = point 1 + north := by
      simp [Painted42.displacement]
    simp only [mem_inter_iff, mem_preimage, cell, cellAt, mem_setOf_eq, mem_Ico, ex, ey,
      Painted42.place]
    constructor
    · rintro ⟨inS, ⟨a, b⟩, c, d⟩
      exact ⟨inS, ⟨by linarith, by linarith⟩, by linarith, by linarith⟩
    · rintro ⟨inS, ⟨a, b⟩, c, d⟩
      exact ⟨inS, ⟨by linarith, by linarith⟩, by linarith, by linarith⟩
  rw [shift, measure_preimage_add_right]

theorem row_physical (east north : ℕ) (phase q : Fin 10) (S : Set Plane) :
    (volume : Measure ℝ) ((segMap false phase) ⁻¹'
        ((Painted42.place ![(east : ℤ), (north : ℤ)]) ⁻¹' S) ∩
        Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) =
      volume ({x : ℝ | (![x, (north : ℝ) + (phase.val : ℝ) / 10] : Plane) ∈ S} ∩
        Ico ((east : ℝ) + (q.val : ℝ) / 10) ((east : ℝ) + ((q.val : ℝ) + 1) / 10)) := by
  have shift : (segMap false phase) ⁻¹' ((Painted42.place ![(east : ℤ), (north : ℤ)]) ⁻¹' S) ∩
        Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10) =
      (fun pos : ℝ => pos + (east : ℝ)) ⁻¹'
        ({x : ℝ | (![x, (north : ℝ) + (phase.val : ℝ) / 10] : Plane) ∈ S} ∩
          Ico ((east : ℝ) + (q.val : ℝ) / 10) ((east : ℝ) + ((q.val : ℝ) + 1) / 10)) := by
    ext pos
    have point : Painted42.place ![(east : ℤ), (north : ℤ)] (segMap false phase pos) =
        ![pos + (east : ℝ), (north : ℝ) + (phase.val : ℝ) / 10] := by
      funext axis
      fin_cases axis
      · simp [Painted42.place, Painted42.displacement, segMap]
      · simp [Painted42.place, Painted42.displacement, segMap, add_comm]
    simp only [mem_inter_iff, mem_preimage, mem_setOf_eq, mem_Ico, point]
    constructor
    · rintro ⟨inS, a, b⟩
      exact ⟨inS, by linarith, by linarith⟩
    · rintro ⟨inS, a, b⟩
      exact ⟨inS, by linarith, by linarith⟩
  rw [shift, measure_preimage_add_right]

theorem col_physical (east north : ℕ) (phase q : Fin 10) (S : Set Plane) :
    (volume : Measure ℝ) ((segMap true phase) ⁻¹'
        ((Painted42.place ![(east : ℤ), (north : ℤ)]) ⁻¹' S) ∩
        Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10)) =
      volume ({y : ℝ | (![(east : ℝ) + (phase.val : ℝ) / 10, y] : Plane) ∈ S} ∩
        Ico ((north : ℝ) + (q.val : ℝ) / 10) ((north : ℝ) + ((q.val : ℝ) + 1) / 10)) := by
  have shift : (segMap true phase) ⁻¹' ((Painted42.place ![(east : ℤ), (north : ℤ)]) ⁻¹' S) ∩
        Ico ((q.val : ℝ) / 10) (((q.val : ℝ) + 1) / 10) =
      (fun pos : ℝ => pos + (north : ℝ)) ⁻¹'
        ({y : ℝ | (![(east : ℝ) + (phase.val : ℝ) / 10, y] : Plane) ∈ S} ∩
          Ico ((north : ℝ) + (q.val : ℝ) / 10) ((north : ℝ) + ((q.val : ℝ) + 1) / 10)) := by
    ext pos
    have point : Painted42.place ![(east : ℤ), (north : ℤ)] (segMap true phase pos) =
        ![(east : ℝ) + (phase.val : ℝ) / 10, pos + (north : ℝ)] := by
      funext axis
      fin_cases axis
      · simp [Painted42.place, Painted42.displacement, segMap, add_comm]
      · simp [Painted42.place, Painted42.displacement, segMap]
    simp only [mem_inter_iff, mem_preimage, mem_setOf_eq, mem_Ico, point]
    constructor
    · rintro ⟨inS, a, b⟩
      exact ⟨inS, by linarith, by linarith⟩
    · rintro ⟨inS, a, b⟩
      exact ⟨inS, by linarith, by linarith⟩
  rw [shift, measure_preimage_add_right]

/-- The mass of the unit cell `(east, north)` on a set, in physical coordinates. -/
def cellPhysical (east north : ℕ) (S : Set Plane) : ENNReal :=
  normalized (100 * pixel 23 (column north) (column east)) * volume (S ∩ cellAt east north) +
  (∑ phase : Fin 10, ∑ q : Fin 10,
    normalized (10 * rail 23 (railRow north phase.val) (10 * column east + q.val)) *
      volume ({x : ℝ | (![x, (north : ℝ) + (phase.val : ℝ) / 10] : Plane) ∈ S} ∩
        Ico ((east : ℝ) + (q.val : ℝ) / 10) ((east : ℝ) + ((q.val : ℝ) + 1) / 10))) +
  ∑ phase : Fin 10, ∑ q : Fin 10,
    normalized (10 * rail 23 (railRow east phase.val) (10 * column north + q.val)) *
      volume ({y : ℝ | (![(east : ℝ) + (phase.val : ℝ) / 10, y] : Plane) ∈ S} ∩
        Ico ((north : ℝ) + (q.val : ℝ) / 10) ((north : ℝ) + ((q.val : ℝ) + 1) / 10))

/-- The mass of the top rail (height 23) over the unit column `east`, in physical coordinates. -/
def topPhysical (east : ℕ) (S : Set Plane) : ENNReal :=
  ∑ q : Fin 10, normalized (10 * rail 23 230 (10 * column east + q.val)) *
    volume ({x : ℝ | (![x, ((23 : ℕ) : ℝ) + (((0 : Fin 10).val : ℕ) : ℝ) / 10] : Plane) ∈ S} ∩
      Ico ((east : ℝ) + (q.val : ℝ) / 10) ((east : ℝ) + ((q.val : ℝ) + 1) / 10))

/-- The mass of the right rail (abscissa 23) along the unit row `north`, in physical coordinates. -/
def rightPhysical (north : ℕ) (S : Set Plane) : ENNReal :=
  ∑ q : Fin 10, normalized (10 * rail 23 230 (10 * column north + q.val)) *
    volume ({y : ℝ | (![((23 : ℕ) : ℝ) + (((0 : Fin 10).val : ℕ) : ℝ) / 10, y] : Plane) ∈ S} ∩
      Ico ((north : ℝ) + (q.val : ℝ) / 10) ((north : ℝ) + ((q.val : ℝ) + 1) / 10))

theorem interiorMass_physical (east north : ℕ) (S : Set Plane) :
    interiorMass east north S = cellPhysical east north S := by
  unfold interiorMass cellPhysical
  simp only [area_physical, row_physical, col_physical]

theorem topMass_physical (east : ℕ) (S : Set Plane) : topMass east S = topPhysical east S := by
  unfold topMass topPhysical
  simp only [row_physical]

theorem rightMass_physical (north : ℕ) (S : Set Plane) :
    rightMass north S = rightPhysical north S := by
  unfold rightMass rightPhysical
  simp only [col_physical]

/-- THE LITERAL IN PHYSICAL COORDINATES. -/
theorem board_physical {S : Set Plane} (hS : MeasurableSet S) (inBox : S ⊆ box 23) :
    Painted42.board seed paint 10 23 S =
      (∑ east ∈ Finset.range 23, ∑ north ∈ Finset.range 23, cellPhysical east north S) +
        (∑ east ∈ Finset.range 23, topPhysical east S) +
        ∑ north ∈ Finset.range 23, rightPhysical north S := by
  rw [board_literal hS inBox]
  simp only [interiorMass_physical, topMass_physical, rightMass_physical]

#print axioms board_physical

end SqPack.Board49
