module

public import SquarePacking.StripMeasure.Measure

/-! # The rectangle obstruction by the strip measure

The strip has area `a * (b - 2)`. Its two boundary lines carry total mass
`a`, and its two rows of atoms carry total mass `⌈a⌉₊ - 1`.
Only interiors are charged, so a point on a shared boundary is never counted twice.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory

namespace SquarePacking.StripMeasure

private theorem count_lt_total {n : ℕ} (μ : Measure Point) (U : Fin (n + 1) → Set Point)
    {C : ℝ} (hC : 0 ≤ C) (htotal : μ univ = ENNReal.ofReal C)
    (hdis : Pairwise fun i j => Disjoint (U i) (U j)) (hU : ∀ i, MeasurableSet (U i))
    (hmass : ∀ i, 1 < μ (U i)) : ((n + 1 : ℕ) : ℝ) < C := by
  have finite (S : Set Point) : μ S ≠ ⊤ :=
    ((measure_mono (subset_univ S)).trans_lt (htotal ▸ ENNReal.ofReal_lt_top)).ne
  have mass (i : Fin (n + 1)) : 1 < μ.real (U i) := by
    simpa only [measureReal_def, ENNReal.toReal_one] using
      (ENNReal.toReal_lt_toReal ENNReal.one_ne_top (finite (U i))).mpr (hmass i)
  calc
    ((n + 1 : ℕ) : ℝ) = ∑ _ : Fin (n + 1), (1 : ℝ) := by simp
    _ < ∑ i, μ.real (U i) := Finset.sum_lt_sum_of_nonempty Finset.univ_nonempty (fun i _ => mass i)
    _ = μ.real (⋃ i, U i) := (measureReal_iUnion_fintype hdis hU (fun _ => finite _)).symm
    _ ≤ μ.real univ := measureReal_mono (subset_univ _) (finite _)
    _ = C := by rw [measureReal_def, htotal, ENNReal.toReal_ofReal hC]

private theorem scaled_disjoint {ι : Type*} {a' b' L : ℝ} (P : Packing ι a' b')
    (hL : 1 < L) (hsmall : L ≤ 101 / 100) :
    Pairwise fun i j => Disjoint (Tile.ofSquare (P.tile i) L hL hsmall).interiorSet
      (Tile.ofSquare (P.tile j) L hL hsmall).interiorSet := by
  intro i j hij
  exact Set.disjoint_left.mpr fun p hi hj =>
    Set.disjoint_left.mp (P.disjoint hij) (show (p.1 / L, p.2 / L) ∈ (P.tile i).openTile from hi) hj

private theorem scaled_mass {ι : Type*} {a b a' b' L : ℝ}
    (P : Packing ι a' b') (i : ι) (hb : 3 ≤ b) (hL : 1 < L) (hsmall : L ≤ 101 / 100)
    (ha' : L * a' ≤ a) (hb' : L * b' ≤ b) :
    1 < stripMeasure a b (Tile.ofSquare (P.tile i) L hL hsmall).interiorSet := by
  let T := Tile.ofSquare (P.tile i) L hL hsmall
  have positive : 0 < L := by linarith
  have extent := T.vertical_extent (P.contained i)
  apply T.one_lt_measure hb _ extent.1 (extent.2.trans hb')
  intro x y h
  have hx := (P.openTile_subset i h).1
  change 0 < x / L ∧ x / L < a' at hx
  exact ⟨by simpa using (lt_div_iff₀ positive).mp hx.1,
    ((div_lt_iff₀ positive).mp hx.2).trans_le (mul_comm a' L ▸ ha')⟩

private theorem scaled_budget {n : ℕ} {a b a' b' L : ℝ}
    (P : Packing (Fin (n + 1)) a' b') (ha : 2 ≤ a) (hb : 3 ≤ b)
    (hL : 1 < L) (hsmall : L ≤ 101 / 100) (ha' : L * a' ≤ a) (hb' : L * b' ≤ b) :
    ((n + 1 : ℕ) : ℝ) < a * (b - 1) + (⌈a⌉₊ - 1 : ℕ) :=
  count_lt_total (stripMeasure a b) (fun i => (Tile.ofSquare (P.tile i) L hL hsmall).interiorSet)
    (add_nonneg (mul_nonneg (by linarith) (by linarith)) (Nat.cast_nonneg _))
    (stripMeasure_univ ha hb) (scaled_disjoint P hL hsmall)
    (fun i => (Tile.ofSquare (P.tile i) L hL hsmall).measurable_interiorSet)
    (fun i => scaled_mass P i hb hL hsmall ha' hb')

/-- The one-direction strip bound (Theorem 1.1). Both sides of the original
container are strictly smaller than the target sides. -/
theorem rectangle_bound {n : ℕ} {a b a' b' : ℝ} (P : Packing (Fin n) a' b')
    (ha : 2 ≤ a) (hb : 3 ≤ b) (ha' : a' < a) (hb' : b' < b) :
    (n : ℝ) < a * (b - 1) + (⌈a⌉₊ - 1 : ℕ) := by
  cases n with
  | zero =>
    have h := Nat.cast_nonneg (α := ℝ) (⌈a⌉₊ - 1)
    simpa using (show 0 < a * (b - 1) + (⌈a⌉₊ - 1 : ℕ) by
      nlinarith [mul_nonneg (show 0 ≤ a - 2 by linarith) (show 0 ≤ b - 3 by linarith)])
  | succ n =>
    have hc := P.openTile_subset 0 (P.tile 0).center_mem_openTile
    have hx : 0 < a' := hc.1.1.trans hc.1.2
    have hy : 0 < b' := hc.2.1.trans hc.2.2
    let L := min (101 / 100 : ℝ) (min (a / a') (b / b'))
    have hL : 1 < L := lt_min (by norm_num) (lt_min ((one_lt_div hx).mpr ha')
      ((one_lt_div hy).mpr hb'))
    exact scaled_budget P ha hb hL (min_le_left ..)
      ((le_div_iff₀ hx).mp ((min_le_right ..).trans (min_le_left ..)))
      ((le_div_iff₀ hy).mp ((min_le_right ..).trans (min_le_right ..)))

/-- The symmetric form of Theorem 1.1 when both target sides are at least three.
Here `Δ(x) = x + 1 - ⌈x⌉`. -/
theorem rectangle_bound_symmetric {n : ℕ} {a b a' b' : ℝ} (P : Packing (Fin n) a' b')
    (ha : 3 ≤ a) (hb : 3 ≤ b) (ha' : a' < a) (hb' : b' < b) :
    (n : ℝ) < a * b - max (a + 1 - ⌈a⌉₊) (b + 1 - ⌈b⌉₊) := by
  let swapped : Packing (Fin n) b' a' := {
    tile := fun i => (P.tile i).swapAxes
    contained := fun i p hp => by
      rw [UnitSquare.closedTile_swapAxes] at hp
      exact ⟨(P.contained i hp).2, (P.contained i hp).1⟩
    disjoint := fun i j hij => by
      simp only [UnitSquare.openTile_swapAxes]
      exact Set.disjoint_left.mpr fun _ hi hj => Set.disjoint_left.mp (P.disjoint hij) hi hj }
  have h₁ := rectangle_bound P (by linarith : 2 ≤ a) hb ha' hb'
  have h₂ := rectangle_bound swapped (by linarith : 2 ≤ b) ha hb' ha'
  rw [Nat.cast_sub (Nat.one_le_ceil_iff.mpr (by linarith : 0 < a)), Nat.cast_one] at h₁
  rw [Nat.cast_sub (Nat.one_le_ceil_iff.mpr (by linarith : 0 < b)), Nat.cast_one] at h₂
  rcases le_total (a + 1 - (⌈a⌉₊ : ℝ)) (b + 1 - (⌈b⌉₊ : ℝ)) with h | h
  · rw [max_eq_right h]; nlinarith
  · rw [max_eq_left h]; nlinarith

end SquarePacking.StripMeasure
