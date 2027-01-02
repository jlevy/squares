import SquarePackingAsymptotic

/-!
Lane r1552 (think-ffk2), issue 1552 at 4dac0f86: this review's own statements, proved from
the source's theorems, to test that the definitions say what the issue says. None of this is
in the source. Every theorem here is closed without `sorry`; the file ends by printing their
axioms.

  lake env lean r1552_instances.lean     (in lean-asymptotic/, after the build)
-/

open SquarePacking SquarePacking.RoomCalculus UnitSquarePacking UnitSquarePacking.Conjectures

namespace R1552

/-- A packing in Evan Daniel's convention, as the source's `Atlas.lean` copies it: closed unit
squares in the closed box `[0, L]²` with pairwise disjoint interiors. -/
def AtlasPacks (n : ℕ) (L : ℝ) : Prop :=
  ∃ (c : Fin n → ℝ × ℝ) (θ : Fin n → ℝ), (∀ i, unitSq (c i) (θ i) ⊆ container L) ∧
    Pairwise fun i j => Disjoint (interior (unitSq (c i) (θ i))) (interior (unitSq (c j) (θ j)))

/-- I1. The open form implies the closed form (the source's `Fits.to_atlas`, restated). -/
theorem atlas_of_fits {n : ℕ} {L : ℝ} (h : Fits n (box 0 0 L L)) : AtlasPacks n L := h.to_atlas

/-- I2. Claim 1 in the closed convention: for every real `x ≥ 0` some `n` unit squares pack
`[0, x]²` with `x² - n ≤ 12.5 x^(3/5)`. -/
theorem waste_closed {x : ℝ} (hx : 0 ≤ x) :
    ∃ n : ℕ, AtlasPacks n x ∧ x ^ 2 - 25 / 2 * x ^ (3 / 5 : ℝ) ≤ n := by
  obtain ⟨n, f, k⟩ := FiniteBridge.twelve_and_a_half hx
  exact ⟨n, f.to_atlas, k⟩

/-- I3. The side bound in the closed convention, for every `n ≥ 1`. -/
theorem side_closed {n : ℕ} (hn : 1 ≤ n) :
    AtlasPacks n (√n + 626 / 100 / (n : ℝ) ^ (1 / 5 : ℝ)) :=
  (FiniteBridge.side_bound hn).to_atlas

/-- I4. The area bound: no packing of the open box of side `x` has more than `x²` squares, so
the waste `x² - n` of claim 1 is never negative and `Fits` is not satisfied by too many
squares. From the source's `volume_bound`. -/
theorem count_le_area {n : ℕ} {x : ℝ} (hx : 0 ≤ x) (h : Fits n (box 0 0 x x)) : (n : ℝ) ≤ x ^ 2 := by
  have v := TowerD.volume_bound h
  have e : box 0 0 x x = Set.Ioo (0 : ℝ) x ×ˢ Set.Ioo (0 : ℝ) x := by
    ext p; simp [box, Set.mem_prod, Set.mem_Ioo, and_assoc]
  rw [e, MeasureTheory.Measure.volume_eq_prod, MeasureTheory.Measure.prod_prod, Real.volume_Ioo,
    sub_zero, ← ENNReal.ofReal_mul hx, ← ENNReal.ofReal_natCast n] at v
  have := (ENNReal.ofReal_le_ofReal_iff (by positivity)).mp v
  nlinarith

/-- I5. `Fits` is not vacuous: two unit squares do not fit in the open unit box. -/
theorem two_do_not_fit_in_one : ¬ Fits 2 (box 0 0 1 1) := by
  intro h
  have := count_le_area (x := 1) zero_le_one h
  norm_num at this

/-- I6. The negation of the Atlas statement, unfolded: there are `m` and `β ∈ (0, 1)` such that
for every `c > 0` some packing with at most `m` angles in side `k + β` has more than
`(k + β)² - c k` squares. Here it is read off at `m = 2`, `β = 1/2`. -/
theorem few_angles_unfolded :
    ∃ m : ℕ, ∃ β : ℝ, 0 < β ∧ β < 1 ∧ ∀ c : ℝ, 0 < c → ∃ k n : ℕ, 1 ≤ k ∧
      PacksWithAngles n (k + β) m ∧ ((k : ℝ) + β) ^ 2 - c * k < n := by
  by_contra h
  apply StripsEnd.few_angles_do_not_waste_linearly
  intro m β b0 b1
  by_contra h'
  apply h
  refine ⟨m, β, b0, b1, fun c c0 => ?_⟩
  by_contra h''
  apply h'
  refine ⟨c, c0, fun k n hk hp => ?_⟩
  by_contra h'''
  exact h'' ⟨k, n, hk, hp, lt_of_not_ge h'''⟩

/-- I7. Claim 3 gives the negation at `m = 2` for every `β ∈ (0, 1)`, not only `β = 1/2`: the
`20 k^(2/3)` bound is below every linear bound `c k` for large `k`. Stated for the source's
bound directly: for each `β ∈ [0, 1]` and `k ≥ 1` some packing with at most two angles has at
least `(k + β)² - 20 k^(2/3)` squares. -/
theorem two_angles_twenty {k : ℕ} (hk : 1 ≤ k) {β : ℝ} (h0 : 0 ≤ β) (h1 : β ≤ 1) :
    ∃ n : ℕ, PacksWithAngles n (k + β) 2 ∧ ((k : ℝ) + β) ^ 2 - 20 * (k : ℝ) ^ (2 / 3 : ℝ) ≤ n := by
  obtain ⟨n, -, p, c⟩ := StripsEnd.rational_two_angle_twenty hk h0 h1
  exact ⟨n, p, c⟩

/-- I8. For `k < 64` the heading of claim 3 is the upright one: the packing is the grid. -/
theorem heading_upright_below_64 {k : ℕ} (hk : k < 64) : StripsEnd.fareyHeading k = (1, 0) := by
  unfold StripsEnd.fareyHeading; simp [hk]

/-- I9. At `k = 64` the heading is the `8, 15, 17` direction, `p = 4`. -/
theorem heading_at_64 : StripsEnd.fareyHeading 64 = (15 / 17, 8 / 17) := by
  have e : ⌊((64 : ℕ) : ℝ) ^ (1 / 3 : ℝ)⌋₊ = 4 := by
    have : ((64 : ℕ) : ℝ) ^ (1 / 3 : ℝ) = 4 := by
      rw [show ((64 : ℕ) : ℝ) = (4 : ℝ) ^ (3 : ℝ) by norm_num, ← Real.rpow_mul (by norm_num)]
      norm_num
    rw [this]; exact Nat.floor_ofNat 4
  unfold StripsEnd.fareyHeading
  simp only [lt_self_iff_false, ↓reduceIte]
  rw [e]
  unfold StripsEnd.fareyCos StripsEnd.fareySin
  norm_num

/-- I10. Claims 4 and 5 in the closed convention, with the sides the issue states. -/
theorem seventy_two_closed : AtlasPacks 72 (8.9995628636 : ℝ) := BelowInteger.seventy_two.1.to_atlas
theorem three_hundred_eight_closed : AtlasPacks 308 (17.9932489569 : ℝ) :=
  BelowInteger.first_board_308.1.to_atlas

/-- I11. Claim 6 at its three thresholds and one step below each: what the theorems give and
what they do not state. `K² - K + j` is natural-number arithmetic; at these `K` it is exact. -/
theorem family_zero_at_nine : BelowInteger.Below 72 9 := BelowInteger.delete_K (K := 9) le_rfl
theorem family_one_at_thirteen : BelowInteger.Below 157 13 := BelowInteger.delete_fewer (K := 13) le_rfl
theorem family_two_at_eighteen : BelowInteger.Below 308 18 := BelowInteger.delete_two_fewer (K := 18) le_rfl
theorem family_two_at_thirty_one : BelowInteger.Below 932 31 := BelowInteger.delete_two_fewer (K := 31) (by norm_num)

/-- I12. `Below n K` is the claim `s(n) < K` in the closed convention. -/
theorem below_closed {n K : ℕ} (h : BelowInteger.Below n K) : ∃ L : ℝ, L < K ∧ AtlasPacks n L := by
  obtain ⟨L, hL, c, θ, a, b⟩ := h.to_atlas
  exact ⟨L, hL, c, θ, a, b⟩

/-- I13. The width obstruction needs a wall slope of at least `1/32`, and a corridor of width
`H ≤ 64` has one: the source's `wall_steep`, at the extreme `H = 64`. -/
theorem slope_at_64 {L c s : ℝ} (unit : c ^ 2 + s ^ 2 = 1) (hc : 0 < c) (hs : 0 < s)
    (cross : L * c + s = 64) (le : (64 : ℝ) ≤ L) : 1 / 32 ≤ s / c := by
  have := FiniteBridge.wall_steep unit hc hs cross le (by norm_num)
  norm_num at this ⊢
  linarith

end R1552

#print axioms R1552.atlas_of_fits
#print axioms R1552.waste_closed
#print axioms R1552.side_closed
#print axioms R1552.count_le_area
#print axioms R1552.two_do_not_fit_in_one
#print axioms R1552.few_angles_unfolded
#print axioms R1552.two_angles_twenty
#print axioms R1552.heading_upright_below_64
#print axioms R1552.heading_at_64
#print axioms R1552.seventy_two_closed
#print axioms R1552.three_hundred_eight_closed
#print axioms R1552.family_zero_at_nine
#print axioms R1552.family_one_at_thirteen
#print axioms R1552.family_two_at_eighteen
#print axioms R1552.family_two_at_thirty_one
#print axioms R1552.below_closed
#print axioms R1552.slope_at_64
