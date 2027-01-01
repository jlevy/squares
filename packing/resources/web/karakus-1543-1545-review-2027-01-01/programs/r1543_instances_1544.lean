import SquarePacking.HypercubePacking
import SquarePacking.Deficiency.Rectangle
import SquarePacking.Deficiency.Rectangle.Daniel
import Mathlib.Analysis.Normed.Affine.MazurUlam

/-!
Issue 1544 at da42491: restatements and small instances of the hypercube and rectangle
theorems, each of which must compile against the built library, and one derivation the
source does not contain: Evan Daniel's `CubesGridOptimal`, word for word as his vendored
file states it, from the source's `minimumSide_pow_sub_eventually` at d = 3. Nothing here
is part of the source.

  lake env lean r1543_instances_1544.lean
-/

open SquarePacking SquarePacking.HypercubePacking Filter Set
open UnitSquarePacking.Conjectures

noncomputable section

-- C1. The fixed-deletion theorem without the infimum: for d ≥ 2 and c, beyond some K the
-- grid of side k less c cubes packs in side k and in no nonnegative side below k.
theorem r1544_fixed_deletion_elementary {d : ℕ} (hd : 2 ≤ d) (c : ℕ) :
    ∃ K : ℕ, ∀ k ≥ K,
      Nonempty (HypercubePacking.Packing d (Fin (k ^ d - c)) k) ∧
      ∀ x : ℝ, 0 ≤ x → Nonempty (HypercubePacking.Packing d (Fin (k ^ d - c)) x) →
        (k : ℝ) ≤ x := by
  have : NeZero d := ⟨by omega⟩
  obtain ⟨K, hK⟩ := eventually_atTop.mp (minimumSide_pow_sub_eventually hd c)
  refine ⟨K, fun k hk => ⟨?_, ?_⟩⟩
  · exact (integer_mem_feasibleSides (Nat.sub_le _ _)).2
  · intro x hx hP
    by_contra! hlt
    have : HypercubePacking.minimumSide d (k ^ d - c) < k :=
      minimumSide_lt_iff.mpr ⟨x, ⟨hx, hP⟩, hlt⟩
    exact this.ne (hK k hk)

-- C2. The deletion threshold, unfolded: c ≤ c_d*(k) exactly when k^d - c cubes still need
-- side k.
example {d : ℕ} [NeZero d] {k c : ℕ} (hk : 0 < k) (hc : c ≤ k ^ d) :
    c ≤ HypercubePacking.cStar d k ↔ HypercubePacking.minimumSide d (k ^ d - c) = k :=
  le_cStar_iff hk hc

-- C3. Dimension two is the planar model of the earlier reviews.
example (n : ℕ) : HypercubePacking.minimumSide 2 n = SquarePacking.minimumSide n :=
  minimumSide_two n
example {k : ℕ} (hk : 0 < k) : HypercubePacking.cStar 2 k = SquarePacking.cStar k := cStar_two hk
example {ι : Type*} {x : ℝ} :
    Nonempty (HypercubePacking.Packing 2 ι x) ↔ Nonempty (SquarePacking.Packing ι x x) :=
  nonempty_packing_two_iff
example (j : ℕ) : ∀ᶠ k : ℕ in atTop, SquarePacking.minimumSide (k ^ 2 - j) = k := by
  filter_upwards [minimumSide_pow_sub_eventually (d := 2) le_rfl j] with k hk
  rwa [minimumSide_two] at hk

-- C4. Where the hypotheses are needed. With k = 1 one deletion leaves no cube, and the
-- minimum side is 0, so "every integer side at least two" cannot start at one.
example : HypercubePacking.minimumSide 3 (1 ^ 3 - 1) = 0 := by
  have h : (1 ^ 3 - 1 : ℕ) = 0 := by norm_num
  rw [h, HypercubePacking.minimumSide_zero]
-- With c ≥ k^d the natural subtraction is 0 and the statement fails; the threshold K(d, c)
-- lies beyond that.
example : HypercubePacking.minimumSide 3 (2 ^ 3 - 9) ≠ 2 := by
  have h : (2 ^ 3 - 9 : ℕ) = 0 := by norm_num
  rw [h, HypercubePacking.minimumSide_zero]; norm_num
-- In dimension one a deletion shortens the row.
example : HypercubePacking.minimumSide 1 (2 ^ 1 - 1) = 1 := by
  simpa using (minimumSide_pow (d := 1) 1)

-- C5. One deletion in dimensions 2, 3 and 4 at side 2.
example : HypercubePacking.minimumSide 2 3 = 2 := by
  simpa using minimumSide_pow_sub_one (d := 2) (k := 2) le_rfl le_rfl
example : HypercubePacking.minimumSide 3 7 = 2 := by
  simpa using minimumSide_pow_sub_one (d := 3) (k := 2) (by norm_num) le_rfl
example : HypercubePacking.minimumSide 4 15 = 2 := by
  simpa using minimumSide_pow_sub_one (d := 4) (k := 2) (by norm_num) le_rfl

-- C6. Daniel's rectangle convention is the source's threshold, and his monotonicity
-- conjecture, which the issue leaves open, reads c*(a, b) ≤ c*(a + 1, b).
example {a b c : ℕ} (ha : 0 < a) (hb : 0 < b) : GridOptimalRect a b c ↔ c ≤ cStarRect a b :=
  gridOptimalRect_iff ha hb
theorem r1544_rectMonotone_iff :
    RectMonotone ↔ ∀ a b : ℕ, 1 ≤ a → 1 ≤ b → cStarRect a b ≤ cStarRect (a + 1) b := by
  constructor
  · intro h a b ha hb
    exact (gridOptimalRect_iff (Nat.succ_pos a) hb).mp
      (h a b _ ha hb ((gridOptimalRect_iff ha hb).mpr le_rfl))
  · intro h a b c ha hb hopt
    exact (gridOptimalRect_iff (Nat.succ_pos a) hb).mpr
      (((gridOptimalRect_iff ha hb).mp hopt).trans (h a b ha hb))
-- What the issue claims for rectangles: for fixed b the threshold is eventually constant.
example {b : ℕ} (hb : 0 < b) : ∃ c : ℕ, ∀ᶠ a : ℕ in atTop, cStarRect a b = c :=
  Deficiency.cStarRect_stabilizes hb

/-! ## Daniel's cube question -/

-- The closure of an open tile is the closed tile (the source proves the interior form).
theorem r1544_closure_openTile {d : ℕ} (q : UnitCube d) : closure q.openTile = q.closedTile := by
  let e := (Homeomorph.addRight (-q.center)).trans q.frame.toHomeomorph
  have he : q.coord = e := funext fun p => by simp [UnitCube.coord, e, sub_eq_add_neg]
  rw [UnitCube.closedTile, UnitCube.openTile, he, ← e.preimage_closure, closure_pi_set,
    ← pi_univ_Icc]
  simp only [closure_Ioo (show (-(1 / 2 : ℝ)) ≠ 1 / 2 by norm_num)]

-- One of Daniel's open cubes, the image of (0,1)^3 under an isometry of Euclidean 3-space, is
-- the open tile of a unit cube of the source's model.
theorem r1544_daniel_tile (e : EuclideanSpace ℝ (Fin 3) ≃ᵢ EuclideanSpace ℝ (Fin 3)) :
    ∃ q : UnitCube 3, q.openTile =
      {x : Fin 3 → ℝ | WithLp.toLp 2 x ∈ e '' {p | ∀ t, 0 < p t ∧ p t < 1}} := by
  let f := e.toRealAffineIsometryEquiv
  let A := f.linearIsometryEquiv
  let c0 : EuclideanSpace ℝ (Fin 3) := WithLp.toLp 2 (fun _ => (1 / 2 : ℝ))
  refine ⟨⟨WithLp.ofLp (e c0), A⟩, ?_⟩
  ext x
  have key : A.symm (WithLp.toLp 2 x - e c0) = e.symm (WithLp.toLp 2 x) - c0 := by
    rw [LinearIsometryEquiv.symm_apply_eq]
    have h := f.map_vsub (e.symm (WithLp.toLp 2 x)) c0
    simpa [f, A] using h.symm
  rw [UnitCube.mem_openTile]
  have hc : ∀ j, (⟨WithLp.ofLp (e c0), A⟩ : UnitCube 3).coord x j =
      (e.symm (WithLp.toLp 2 x) - c0) j := by
    intro j
    rw [← key]
    simp [UnitCube.coord, UnitCube.frame]
  simp only [hc, mem_ofPred_eq]
  constructor
  · intro h
    refine ⟨e.symm (WithLp.toLp 2 x), fun t => ?_, by simp⟩
    have := abs_lt.mp (h t)
    simp [c0] at this
    constructor <;> linarith
  · rintro ⟨y, hy, hxy⟩ j
    have hy' : e.symm (WithLp.toLp 2 x) = y := by rw [← hxy]; simp
    rw [hy', abs_lt]
    have := hy j
    simp [c0]
    constructor <;> linarith

-- Daniel's `CubePacks`, open cubes in the open box, gives a packing of the source's model.
theorem r1544_cubePacks_packing {n : ℕ} {s : ℝ} (h : CubePacks n s) :
    Nonempty (HypercubePacking.Packing 3 (Fin n) s) := by
  obtain ⟨e, hdis, hin⟩ := h
  choose q hq using fun i => r1544_daniel_tile (e i)
  refine ⟨⟨q, fun i => ?_, fun i j hij => ?_⟩⟩
  · rw [← r1544_closure_openTile]
    refine closure_minimal ?_ isClosed_Icc
    intro x hx
    rw [hq i] at hx
    have := hin i hx
    exact ⟨fun t => (this t).1.le, fun t => (this t).2.le⟩
  · change Disjoint (q i).openTile (q j).openTile
    rw [hq i, hq j]
    exact (hdis hij).preimage (WithLp.toLp 2)

-- Daniel's question, `Sqpack/Conjectures.lean` lines 231 to 233 at the pin, as he states it.
theorem r1544_cubesGridOptimal : CubesGridOptimal := by
  intro c
  obtain ⟨K, hK⟩ := eventually_atTop.mp (minimumSide_pow_sub_eventually (d := 3) (by norm_num) c)
  refine ⟨max K (c + 1), ?_⟩
  intro k hk s hs
  have hk1 : K ≤ k := (le_max_left ..).trans hk
  have hk2 : c + 1 ≤ k := (le_max_right ..).trans hk
  have hpos : 0 < k ^ 3 - c := by
    have : k ≤ k ^ 3 := Nat.le_self_pow (by norm_num) k
    omega
  obtain ⟨P⟩ := r1544_cubePacks_packing hs
  -- A packed cube has positive volume inside the box, so the side is nonnegative.
  have hs0 : 0 ≤ s := by
    by_contra! neg
    have hv := MeasureTheory.measure_mono (μ := MeasureTheory.volume) (P.contained ⟨0, hpos⟩)
    rw [UnitCube.volume_closedTile, volume_container, ENNReal.ofReal_of_nonpos neg.le] at hv
    simp at hv
  by_contra! hlt
  have : HypercubePacking.minimumSide 3 (k ^ 3 - c) < k :=
    minimumSide_lt_iff.mpr ⟨s, ⟨hs0, ⟨P⟩⟩, hlt⟩
  exact this.ne (hK k hk1)

#print axioms r1544_fixed_deletion_elementary
#print axioms r1544_rectMonotone_iff
#print axioms r1544_cubesGridOptimal
