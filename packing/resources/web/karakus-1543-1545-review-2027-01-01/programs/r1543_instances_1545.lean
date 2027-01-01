import SquarePacking.Piercing.Planar

/-!
Issue 1545 at da42491: restatements and small instances of the piercing theorems, each of
which must compile against the built library. Nothing here is part of the source.

  lake env lean r1543_instances_1545.lean
-/

open SquarePacking SquarePacking.HypercubePacking SquarePacking.Piercing
open SquarePacking.Piercing.Planar Filter Topology Asymptotics

noncomputable section

-- P1. The interior piercing number, unfolded: at most n marks suffice exactly when some
-- finite set of at most n points of the plane meets the open tile of every unit square
-- whose closed tile lies in [0, L]^2.
example (L : ℝ) (n : ℕ) :
    interiorNumber 2 L ≤ n ↔
      ∃ S : Finset (Fin 2 → ℝ), S.card ≤ n ∧
        ∀ q : UnitCube 2, q.closedTile ⊆ Set.Icc 0 (fun _ => L) → ∃ p ∈ S, p ∈ q.openTile := by
  constructor
  · intro h
    obtain ⟨S, hS, hc⟩ := interiorNumber_attained 2 L
    exact ⟨S, hc.le.trans h, hS⟩
  · rintro ⟨S, hc, hS⟩
    exact (IsInteriorUnavoidable.bound (d := 2) (L := L) hS).trans hc

-- P2. The same for closed hits.
example (L : ℝ) (n : ℕ) :
    closedNumber 2 L ≤ n ↔
      ∃ S : Finset (Fin 2 → ℝ), S.card ≤ n ∧
        ∀ q : UnitCube 2, q.closedTile ⊆ Set.Icc 0 (fun _ => L) → ∃ p ∈ S, p ∈ q.closedTile := by
  constructor
  · intro h
    obtain ⟨S, hS, hc⟩ := closedNumber_attained 2 L
    exact ⟨S, hc.le.trans h, hS⟩
  · rintro ⟨S, hc, hS⟩
    exact (IsUnavoidable.bound (d := 2) (L := L) hS).trans hc

-- P3. A tile, unfolded: membership is two absolute-value inequalities on the coordinates
-- of the point in the tile's own frame, strict for the open tile.
example (q : UnitCube 2) (p : Fin 2 → ℝ) :
    (p ∈ q.closedTile ↔ ∀ j, |q.coord p j| ≤ 1 / 2) ∧ (p ∈ q.openTile ↔ ∀ j, |q.coord p j| < 1 / 2) :=
  ⟨UnitCube.mem_closedTile, UnitCube.mem_openTile⟩

-- P4. The open tile is the interior of the closed tile, so "only interior hits count" is the
-- published convention.
example (q : UnitCube 2) : interior q.closedTile = q.openTile := q.interior_closedTile

-- P4b. "An open unit square that fits inside the square of side L": the open tile lies in the
-- closed box, in the open box, or has its closed tile in the closed box; the three say the
-- same, so the family U_n does not depend on which is meant.
example (q : UnitCube 2) (L : ℝ) :
    (q.openTile ⊆ container 2 L ↔ q.closedTile ⊆ container 2 L) ∧
    (q.openTile ⊆ interior (container 2 L) ↔ q.closedTile ⊆ container 2 L) := by
  have hcl : closure q.openTile = q.closedTile := by
    let e := (Homeomorph.addRight (-q.center)).trans q.frame.toHomeomorph
    have he : q.coord = e := funext fun p => by simp [UnitCube.coord, e, sub_eq_add_neg]
    rw [UnitCube.closedTile, UnitCube.openTile, he, ← e.preimage_closure, closure_pi_set,
      ← Set.pi_univ_Icc]
    simp only [closure_Ioo (show (-(1 / 2 : ℝ)) ≠ 1 / 2 by norm_num)]
  have hopen : IsOpen q.openTile := q.isOpen_openTile
  have hsub : q.openTile ⊆ q.closedTile := by rw [← hcl]; exact subset_closure
  have a : q.openTile ⊆ container 2 L ↔ q.closedTile ⊆ container 2 L :=
    ⟨fun h => by rw [← hcl]; exact closure_minimal h isClosed_Icc, fun h => hsub.trans h⟩
  exact ⟨a, ⟨fun h => a.mp (h.trans interior_subset), fun h => interior_maximal (a.mpr h) hopen⟩⟩

-- P5. Marks outside the open box do nothing: the marks that lie strictly inside [0, L]^2
-- still pierce. Bašić and Slivková choose the points "inside the square"; Lean lets them lie
-- anywhere, and whether "inside" allows the boundary makes no difference.
example (L : ℝ) (S : Finset (Fin 2 → ℝ)) (h : IsInteriorUnavoidable L S) :
    ∃ T : Finset (Fin 2 → ℝ), T ⊆ S ∧ (∀ p ∈ T, p ∈ interior (container 2 L)) ∧
      IsInteriorUnavoidable L T := by
  classical
  refine ⟨S.filter (fun p => p ∈ interior (container 2 L)), Finset.filter_subset _ _, ?_, ?_⟩
  · intro p hp
    exact (Finset.mem_filter.mp hp).2
  · intro q hq
    obtain ⟨p, hp, hit⟩ := h q hq
    have hin : q.openTile ⊆ interior (container 2 L) :=
      interior_maximal (q.openTile_subset_closedTile.trans hq) q.isOpen_openTile
    exact ⟨p, Finset.mem_filter.mpr ⟨hp, hin hit⟩, hit⟩

-- P6. Side one: exactly one mark, in both conventions.
example : closedNumber 2 1 = 1 ∧ interiorNumber 2 1 = 1 := by
  have h := finite_bounds (L := 1) le_rfl
  have one := one_le_closedNumber 2 (L := 1) le_rfl
  have s3 : (1 : ℝ) < √3 := by
    rw [show (1 : ℝ) = √1 by simp]
    exact Real.sqrt_lt_sqrt (by norm_num) (by norm_num)
  have s3' : √3 < 2 := by
    rw [show (2 : ℝ) = √4 by rw [show (4 : ℝ) = 2 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]]
    exact Real.sqrt_lt_sqrt (by norm_num) (by norm_num)
  have fl : ⌊(2 / √3) * (1 : ℝ) ^ 2⌋₊ = 1 := by
    rw [Nat.floor_eq_iff (by positivity)]
    constructor
    · rw [one_pow, mul_one, Nat.cast_one, le_div_iff₀ (by positivity)]; linarith
    · rw [one_pow, mul_one, Nat.cast_one, div_lt_iff₀ (by positivity)]; linarith
  rw [fl] at h
  omega

-- P7. Below side one no unit square fits, and no mark is needed. The theorems assume L ≥ 1.
example {L : ℝ} (hL : L < 1) : interiorNumber 2 L = 0 := by
  have h : IsInteriorUnavoidable L (∅ : Finset (Fin 2 → ℝ)) := by
    intro q hq
    exfalso
    have hv := MeasureTheory.measure_mono (μ := MeasureTheory.volume) hq
    rw [q.volume_closedTile, volume_container] at hv
    rcases le_or_gt L 0 with h0 | h0
    · simp [ENNReal.ofReal_of_nonpos h0] at hv
    · have : ENNReal.ofReal L ^ 2 < 1 := by
        rw [← ENNReal.ofReal_pow h0.le, ENNReal.ofReal_lt_one]
        nlinarith
      exact absurd hv (not_le.mpr this)
  simpa using h.bound

-- P8. The issue's display pi(U_n) = (2/sqrt 3) n^2 + O(n) is not a Lean statement of the
-- source. It follows from `finite_bounds`, with an explicit constant, at every real side:
-- for L ≥ 1, (2/√3) L^2 - (4√2/√3) L ≤ τ(L) ≤ τ°(L) ≤ (2/√3) L^2.
theorem r1545_linear_error {L : ℝ} (hL : 1 ≤ L) :
    2 / √3 * L ^ 2 - 4 * √2 / √3 * L ≤ closedNumber 2 L ∧
    (closedNumber 2 L : ℝ) ≤ interiorNumber 2 L ∧
    (interiorNumber 2 L : ℝ) ≤ 2 / √3 * L ^ 2 := by
  obtain ⟨lo, mid, hi⟩ := finite_bounds hL
  have s3 : (0 : ℝ) < √3 := by positivity
  have s2 : (0 : ℝ) ≤ √2 := Real.sqrt_nonneg 2
  have s2sq : √2 * √2 = 2 := Real.mul_self_sqrt (by norm_num)
  have s2lt : √2 < 2 := by nlinarith
  refine ⟨?_, by exact_mod_cast mid, ?_⟩
  · refine le_trans ?_ lo
    have key : L ^ 2 - 2 * √2 * L ≤ (max (L - √2) 0) ^ 2 := by
      rcases le_total (L - √2) 0 with h | h
      · rw [max_eq_right h]; nlinarith
      · rw [max_eq_left h]; nlinarith
    have c : (0 : ℝ) ≤ 2 / √3 := by positivity
    calc 2 / √3 * L ^ 2 - 4 * √2 / √3 * L = 2 / √3 * (L ^ 2 - 2 * √2 * L) := by ring
      _ ≤ 2 / √3 * (max (L - √2) 0) ^ 2 := mul_le_mul_of_nonneg_left key c
  · have h : (interiorNumber 2 L : ℝ) ≤ ((⌊(2 / √3) * L ^ 2⌋₊ : ℕ) : ℝ) := by exact_mod_cast hi
    exact h.trans (Nat.floor_le (by positivity))

-- P9. The display, as an O statement over integer sides.
theorem r1545_bigO :
    (fun n : ℕ => (interiorNumber 2 n : ℝ) - 2 / √3 * (n : ℝ) ^ 2) =O[atTop]
      (fun n : ℕ => (n : ℝ)) := by
  refine IsBigO.of_bound (4 * √2 / √3) ?_
  filter_upwards [eventually_ge_atTop 1] with n hn
  have hL : (1 : ℝ) ≤ n := by exact_mod_cast hn
  obtain ⟨lo, mid, hi⟩ := r1545_linear_error hL
  have c : (0 : ℝ) ≤ 4 * √2 / √3 := by positivity
  rw [Real.norm_eq_abs, Real.norm_of_nonneg (by positivity), abs_le]
  constructor
  · linarith
  · have : (0 : ℝ) ≤ 4 * √2 / √3 * n := by positivity
    linarith

-- P10. The conjecture as published, pi(U_n) ~ (2/sqrt 3) n^2, as an asymptotic equivalence.
theorem r1545_equivalent :
    (fun n : ℕ => (interiorNumber 2 n : ℝ)) ~[atTop] (fun n : ℕ => 2 / √3 * (n : ℝ) ^ 2) := by
  have c : (2 : ℝ) / √3 ≠ 0 := by positivity
  refine (isEquivalent_iff_tendsto_one ?_).mpr ?_
  · filter_upwards [eventually_ge_atTop 1] with n hn
    have : (0 : ℝ) < n := by exact_mod_cast hn
    positivity
  · have h := (tendsto_interior.div_const (2 / √3))
    rw [div_self c] at h
    refine h.congr fun n => ?_
    simp only [Pi.div_apply]
    rw [div_div, mul_comm ((n : ℝ) ^ 2)]

#print axioms r1545_linear_error
#print axioms r1545_bigO
#print axioms r1545_equivalent
