import SqPack.MeasureCover

/-!
# Round 25 (Fable, draft): the endpoint of a funded board for ANY cell, and its instances for 219 and 250

`FundedTargetR15.lean` proves the budget step for the literal numbers of 190 (`normalized_funded'`).  The next cells
of the deficit-6 family use the same board stretched to the sides 15 and 16 (NOTES round 25, sections 3 - 4), so the
step is stated once, for natural parameters: a measure of total mass `total` that gives every closed unit square
inside `[0, size]^2` at least `w`, with `total < count * w` and `count ≤ size * size`, proves `IsOptimal count size`.

The proof text is that of `normalized_funded'` with the literals replaced by casts.  The hypothesis `cover` is proved
nowhere here: NO CELL.  The instances name the exact totals of the stretched boards (work/r25_stretch_check.py) and the
one floor 999383734 that pays for both cells.
-/

open MeasureTheory

namespace SqPack.Funded

theorem isOptimal_of_funded_cover {count size w total : ℕ} {raw : Measure Plane}
    (pos : 0 < w) (grid : count ≤ size * size) (pays : total < count * w)
    (sum : raw Set.univ = (total : ENNReal))
    (cover : ∀ tile : USq, tile.closedSet ⊆ box (size : ℝ) → (w : ENNReal) ≤ raw tile.closedSet) :
    IsOptimal count size := by
  have nz : (w : ENNReal) ≠ 0 := by exact_mod_cast pos.ne'
  have nt : (w : ENNReal) ≠ ⊤ := ENNReal.natCast_ne_top w
  apply isOptimal_of_measure_cover (count := count) (size := size)
    (mass := (w : ENNReal)⁻¹ • raw) _ _ grid
  · intro tile fits
    change 1 ≤ (w : ENNReal)⁻¹ * raw tile.closedSet
    have step : (w : ENNReal)⁻¹ * (w : ENNReal) ≤ (w : ENNReal)⁻¹ * raw tile.closedSet := by
      gcongr
      exact cover tile fits
    exact (ENNReal.inv_mul_cancel nz nt).ge.trans step
  · change (w : ENNReal)⁻¹ * raw (box (size : ℝ)) < (count : ENNReal)
    rw [mul_comm, ← div_eq_mul_inv, ENNReal.div_lt_iff (Or.inl nz) (Or.inl nt)]
    apply lt_of_le_of_lt (measure_mono (μ := raw) (Set.subset_univ _))
    rw [sum]
    exact_mod_cast pays

/-- The side-15 board (total 218849051052) at the floor 999383734: `IsOptimal 219 15`, if every closed unit square
inside `[0, 15]^2` carries that floor.  Conditional: no cell. -/
theorem isOptimal_219_of_cover {raw : Measure Plane} (sum : raw Set.univ = 218849051052)
    (cover : ∀ tile : USq, tile.closedSet ⊆ box 15 → (999383734 : ENNReal) ≤ raw tile.closedSet) :
    IsOptimal 219 15 := by
  have sum' : raw Set.univ = ((218849051052 : ℕ) : ENNReal) := by exact_mod_cast sum
  have step := isOptimal_of_funded_cover (count := 219) (size := 15) (w := 999383734) (total := 218849051052)
    (raw := raw) (by decide) (by decide) (by decide) sum'
    (fun tile fits => by
      have fits' : tile.closedSet ⊆ box 15 := by exact_mod_cast fits
      exact_mod_cast cover tile fits')
  exact_mod_cast step

/-- The side-16 board (total 249845933380) at the same floor: `IsOptimal 250 16`.  Conditional: no cell. -/
theorem isOptimal_250_of_cover {raw : Measure Plane} (sum : raw Set.univ = 249845933380)
    (cover : ∀ tile : USq, tile.closedSet ⊆ box 16 → (999383734 : ENNReal) ≤ raw tile.closedSet) :
    IsOptimal 250 16 := by
  have sum' : raw Set.univ = ((249845933380 : ℕ) : ENNReal) := by exact_mod_cast sum
  have step := isOptimal_of_funded_cover (count := 250) (size := 16) (w := 999383734) (total := 249845933380)
    (raw := raw) (by decide) (by decide) (by decide) sum'
    (fun tile fits => by
      have fits' : tile.closedSet ⊆ box 16 := by exact_mod_cast fits
      exact_mod_cast cover tile fits')
  exact_mod_cast step

#print axioms isOptimal_of_funded_cover
#print axioms isOptimal_219_of_cover
#print axioms isOptimal_250_of_cover

end SqPack.Funded
