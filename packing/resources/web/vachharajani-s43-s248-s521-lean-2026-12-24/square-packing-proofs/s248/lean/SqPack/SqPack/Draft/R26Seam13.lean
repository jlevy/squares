import SqPack.Draft.R25FundedSide

/-!
# Round 26 (Fable, draft; WRITTEN BLIND, NOT BUILT IN ROUND 26): side 13 (n = 163) from the cover of 190 and a seam

The board of side 13 is the board of 190 with the period `[6.5, 7.5)` removed (NOTES round 25, section 8).  Its least
floor `999097463` is BELOW the floor `999219331` that the one tree proves for every tile of the board of 190, and on
each of its four corner zones it is a translate of the board of 190 (NOTES round 26, the seam lemma;
`work/r26_seam13.py`: the table facts exactly, 400 exact masses).  So the theorem of 190 pays for every tile of side 13
that keeps away from one of the two lines `6` and `7` in both coordinates; only the tiles that hold a point at or
below `6` AND a point at or above `7` in one coordinate (the SEAM tiles) need a proof of their own.

This module states that reduction as an implication between covers and proves it; the hypotheses are proved nowhere
here: NO CELL.
* `cover14`: the cover of 190 (what `SqPack.isOptimal_190` is proved from: every fitted tile of `[0, 14]^2` carries
  `999219331` on the funded board);
* `t00 .. t11`: the four transfers (a tile of side 13 in a corner zone has the mass of its translate on the board of
  190): finite table facts about the literal board + one lemma about grid measures, not written;
* `seam`: the floor of 163 on the seam tiles: a new finite family (942 T1 roots, 119 small-angle cells: externally
  closed in rounds 25 and 26);
* `sum`: the total of the side-13 board.
-/

open MeasureTheory

namespace SqPack.Funded.Seam13

/-- The tile `T` moved by `(a, b)`. -/
def moveTile (a b : ℝ) (T : USq) : USq := ⟨T.x + a, T.y + b, T.angle⟩

/-- The point `q` moved back by `(a, b)`. -/
def back (a b : ℝ) (q : Plane) : Plane := ![q 0 - a, q 1 - b]

theorem u_moveTile (a b : ℝ) (T : USq) (q : Plane) : (moveTile a b T).u q = T.u (back a b q) := by
  show (q 0 - (T.x + a)) * Real.cos T.angle + (q 1 - (T.y + b)) * Real.sin T.angle
    = (q 0 - a - T.x) * Real.cos T.angle + (q 1 - b - T.y) * Real.sin T.angle
  ring

theorem v_moveTile (a b : ℝ) (T : USq) (q : Plane) : (moveTile a b T).v q = T.v (back a b q) := by
  show -(q 0 - (T.x + a)) * Real.sin T.angle + (q 1 - (T.y + b)) * Real.cos T.angle
    = -(q 0 - a - T.x) * Real.sin T.angle + (q 1 - b - T.y) * Real.cos T.angle
  ring

/-- A point of the moved tile, moved back, is a point of the tile. -/
theorem back_mem {a b : ℝ} {T : USq} {q : Plane} (h : q ∈ (moveTile a b T).closedSet) :
    back a b q ∈ T.closedSet := by
  have h' : |(moveTile a b T).u q| ≤ 1 / 2 ∧ |(moveTile a b T).v q| ≤ 1 / 2 := h
  rw [u_moveTile, v_moveTile] at h'
  exact h'

/-- A tile of `[0, 13]^2` moved by at most one unit in each coordinate is a tile of `[0, 14]^2`. -/
theorem moveTile_fits {a b : ℝ} {T : USq} (ha : 0 ≤ a) (ha1 : a ≤ 1) (hb : 0 ≤ b) (hb1 : b ≤ 1)
    (fits : T.closedSet ⊆ box 13) : (moveTile a b T).closedSet ⊆ box 14 := by
  intro q hq
  have hp : ∀ i, 0 ≤ back a b q i ∧ back a b q i ≤ 13 := fits (back_mem hq)
  have h0 : 0 ≤ q 0 - a ∧ q 0 - a ≤ 13 := hp 0
  have h1 : 0 ≤ q 1 - b ∧ q 1 - b ≤ 13 := hp 1
  show ∀ i, 0 ≤ q i ∧ q i ≤ 14
  exact Fin.forall_fin_two.mpr
    ⟨⟨by linarith [h0.1], by linarith [h0.2]⟩, ⟨by linarith [h1.1], by linarith [h1.2]⟩⟩

theorem box13_subset_box14 : box 13 ⊆ box 14 := by
  intro p hp
  have hp' : ∀ i, 0 ≤ p i ∧ p i ≤ 13 := hp
  show ∀ i, 0 ≤ p i ∧ p i ≤ 14
  intro i
  exact ⟨(hp' i).1, by linarith [(hp' i).2]⟩

/-- Every point of the tile has its coordinate `i` below `7`. -/
def Low (i : Fin 2) (T : USq) : Prop := ∀ p ∈ T.closedSet, p i < 7

/-- Every point of the tile has its coordinate `i` above `6`. -/
def High (i : Fin 2) (T : USq) : Prop := ∀ p ∈ T.closedSet, 6 < p i

/-- The tile holds a point at or below `6` and a point at or above `7` in the coordinate `i`. -/
def Seam (i : Fin 2) (T : USq) : Prop := (∃ p ∈ T.closedSet, p i ≤ 6) ∧ (∃ p ∈ T.closedSet, 7 ≤ p i)

theorem low_or_high_or_seam (i : Fin 2) (T : USq) : Low i T ∨ High i T ∨ Seam i T := by
  by_cases hl : Low i T
  · exact Or.inl hl
  · by_cases hh : High i T
    · exact Or.inr (Or.inl hh)
    · refine Or.inr (Or.inr ⟨?_, ?_⟩)
      · by_contra hne
        apply hh
        intro p hp
        by_contra hle
        exact hne ⟨p, hp, not_lt.mp hle⟩
      · by_contra hne
        apply hl
        intro p hp
        by_contra hle
        exact hne ⟨p, hp, not_lt.mp hle⟩

/-- The cover of side 13 at the floor `999097463` from the cover of 190 at `999219331`, the four transfers and the
floor on the seam tiles.  Conditional: no cell. -/
theorem cover13_of_cover14 {raw13 raw14 : Measure Plane}
    (cover14 : ∀ T : USq, T.closedSet ⊆ box 14 → (999219331 : ENNReal) ≤ raw14 T.closedSet)
    (t00 : ∀ T : USq, T.closedSet ⊆ box 13 → Low 0 T → Low 1 T → raw13 T.closedSet = raw14 T.closedSet)
    (t10 : ∀ T : USq, T.closedSet ⊆ box 13 → High 0 T → Low 1 T →
      raw13 T.closedSet = raw14 (moveTile 1 0 T).closedSet)
    (t01 : ∀ T : USq, T.closedSet ⊆ box 13 → Low 0 T → High 1 T →
      raw13 T.closedSet = raw14 (moveTile 0 1 T).closedSet)
    (t11 : ∀ T : USq, T.closedSet ⊆ box 13 → High 0 T → High 1 T →
      raw13 T.closedSet = raw14 (moveTile 1 1 T).closedSet)
    (seam : ∀ T : USq, T.closedSet ⊆ box 13 → Seam 0 T ∨ Seam 1 T →
      (999097463 : ENNReal) ≤ raw13 T.closedSet) :
    ∀ T : USq, T.closedSet ⊆ box 13 → (999097463 : ENNReal) ≤ raw13 T.closedSet := by
  intro T fits
  have floors : (999097463 : ENNReal) ≤ 999219331 := by
    exact_mod_cast (by decide : (999097463 : ℕ) ≤ 999219331)
  rcases low_or_high_or_seam 0 T with hx | hx | hx
  · rcases low_or_high_or_seam 1 T with hy | hy | hy
    · rw [t00 T fits hx hy]
      exact floors.trans (cover14 T (fits.trans box13_subset_box14))
    · rw [t01 T fits hx hy]
      exact floors.trans (cover14 (moveTile 0 1 T)
        (moveTile_fits (a := 0) (b := 1) le_rfl zero_le_one zero_le_one le_rfl fits))
    · exact seam T fits (Or.inr hy)
  · rcases low_or_high_or_seam 1 T with hy | hy | hy
    · rw [t10 T fits hx hy]
      exact floors.trans (cover14 (moveTile 1 0 T)
        (moveTile_fits (a := 1) (b := 0) zero_le_one le_rfl le_rfl zero_le_one fits))
    · rw [t11 T fits hx hy]
      exact floors.trans (cover14 (moveTile 1 1 T)
        (moveTile_fits (a := 1) (b := 1) zero_le_one le_rfl zero_le_one le_rfl fits))
    · exact seam T fits (Or.inr hy)
  · exact seam T fits (Or.inl hx)

/-- `IsOptimal 163 13` from the total of the side-13 board (162852886396 < 163 * 999097463, by 73), the cover of 190,
the four transfers and the floor on the seam tiles.  Conditional: no cell. -/
theorem isOptimal_163_of_seam {raw13 raw14 : Measure Plane} (sum : raw13 Set.univ = 162852886396)
    (cover14 : ∀ T : USq, T.closedSet ⊆ box 14 → (999219331 : ENNReal) ≤ raw14 T.closedSet)
    (t00 : ∀ T : USq, T.closedSet ⊆ box 13 → Low 0 T → Low 1 T → raw13 T.closedSet = raw14 T.closedSet)
    (t10 : ∀ T : USq, T.closedSet ⊆ box 13 → High 0 T → Low 1 T →
      raw13 T.closedSet = raw14 (moveTile 1 0 T).closedSet)
    (t01 : ∀ T : USq, T.closedSet ⊆ box 13 → Low 0 T → High 1 T →
      raw13 T.closedSet = raw14 (moveTile 0 1 T).closedSet)
    (t11 : ∀ T : USq, T.closedSet ⊆ box 13 → High 0 T → High 1 T →
      raw13 T.closedSet = raw14 (moveTile 1 1 T).closedSet)
    (seam : ∀ T : USq, T.closedSet ⊆ box 13 → Seam 0 T ∨ Seam 1 T →
      (999097463 : ENNReal) ≤ raw13 T.closedSet) :
    IsOptimal 163 13 := by
  have cover := cover13_of_cover14 cover14 t00 t10 t01 t11 seam
  have sum' : raw13 Set.univ = ((162852886396 : ℕ) : ENNReal) := by exact_mod_cast sum
  have step := isOptimal_of_funded_cover (count := 163) (size := 13) (w := 999097463) (total := 162852886396)
    (raw := raw13) (by decide) (by decide) (by decide) sum'
    (fun tile fits => by
      have fits' : tile.closedSet ⊆ box 13 := by exact_mod_cast fits
      exact_mod_cast cover tile fits')
  exact_mod_cast step

#print axioms cover13_of_cover14
#print axioms isOptimal_163_of_seam

end SqPack.Funded.Seam13
