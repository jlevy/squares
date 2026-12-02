/-
r1117 bridge: claims A and B of issue 1117 stated with the review lane's own definition
of a packing, which mentions nothing of the source, and derived from the source's two
theorems. If this file compiles and its axioms are the standard three, then the two
claims hold for packings as the record defines them: closed unit squares, any centre and
any angle, inside [0, x]^2, with pairwise disjoint interiors.

Written by the review lane from the frozen statement audit. It uses the source's
theorems and elementary lemmas (`coord_verticalLine`, `verticalLine_coord`,
`interior_closedTile`, `minimumWaste_le`, `minimumSide_mono`, `minimumSide_le_iff`,
`minimumSide_eq_integer_iff`, `packingDeficiency_eq_cStar_add_one`,
`strictPackingNumber_le_sq`); the kernel checks all of them.
-/
import SquarePacking

namespace R1117

open Set

/-- The closed unit square with centre `c` turned through the angle `θ`: the points
`c + u (cos θ, sin θ) + v (-sin θ, cos θ)` with `|u|, |v| ≤ 1/2`. -/
def square (c : ℝ × ℝ) (θ : ℝ) : Set (ℝ × ℝ) :=
  {p | ∃ u v : ℝ, |u| ≤ 1 / 2 ∧ |v| ≤ 1 / 2 ∧
    p = (c.1 + u * Real.cos θ - v * Real.sin θ, c.2 + u * Real.sin θ + v * Real.cos θ)}

/-- `n` unit squares, at any centres and angles, inside `[0, x]²`, with pairwise
disjoint interiors (the topological interior of the closed square). -/
def Packs (n : ℕ) (x : ℝ) : Prop :=
  ∃ (c : Fin n → ℝ × ℝ) (θ : Fin n → ℝ),
    (∀ i, square (c i) (θ i) ⊆ Icc (0 : ℝ) x ×ˢ Icc (0 : ℝ) x) ∧
    ∀ i j, i ≠ j → Disjoint (interior (square (c i) (θ i))) (interior (square (c j) (θ j)))

theorem square_eq (c : ℝ × ℝ) (θ : ℝ) :
    square c θ = (SquarePacking.UnitSquare.mk c θ).closedTile := by
  ext p
  constructor
  · rintro ⟨u, v, hu, hv, rfl⟩
    have h := SquarePacking.UnitSquare.coord_verticalLine ⟨c, θ⟩ u v
    change (SquarePacking.UnitSquare.mk c θ).coord
      ((SquarePacking.UnitSquare.mk c θ).verticalLine u v) ∈
        Icc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Icc (-(1 / 2 : ℝ)) (1 / 2)
    rw [h]
    exact ⟨⟨by linarith [(abs_le.mp hu).1], (abs_le.mp hu).2⟩,
      ⟨by linarith [(abs_le.mp hv).1], (abs_le.mp hv).2⟩⟩
  · intro hp
    have hp' : (SquarePacking.UnitSquare.mk c θ).coord p ∈
        Icc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Icc (-(1 / 2 : ℝ)) (1 / 2) := hp
    obtain ⟨⟨h1, h2⟩, ⟨h3, h4⟩⟩ := hp'
    refine ⟨((SquarePacking.UnitSquare.mk c θ).coord p).1,
      ((SquarePacking.UnitSquare.mk c θ).coord p).2,
      abs_le.mpr ⟨by linarith, h2⟩, abs_le.mpr ⟨by linarith, h4⟩, ?_⟩
    exact ((SquarePacking.UnitSquare.mk c θ).verticalLine_coord p).symm

/-- Every packing of the review's definition is a packing of the source's. -/
theorem packs_to_packing {n : ℕ} {x : ℝ} (h : Packs n x) :
    Nonempty (SquarePacking.Packing (Fin n) x x) := by
  obtain ⟨c, θ, hin, hdis⟩ := h
  refine ⟨⟨fun i => ⟨c i, θ i⟩, fun i => ?_, fun i j hij => ?_⟩⟩
  · have h1 := hin i
    rw [square_eq] at h1
    exact h1
  · have h2 := hdis i j hij
    rw [square_eq, square_eq, SquarePacking.UnitSquare.interior_closedTile,
      SquarePacking.UnitSquare.interior_closedTile] at h2
    exact h2

/-- Claim A: one `a > 0` such that every packing of `n` squares in the square of side
`k + 1/2` has `n ≤ (k + 1/2)² - a k^(3/5)`, for every natural `k`. -/
theorem claim_A :
    ∃ a : ℝ, 0 < a ∧ ∀ k n : ℕ, Packs n ((k : ℝ) + 1 / 2) →
      (n : ℝ) ≤ ((k : ℝ) + 1 / 2) ^ 2 - a * Real.rpow (k : ℝ) ((3 : ℝ) / (5 : ℝ)) := by
  obtain ⟨a, ha, h⟩ := SquarePacking.WastedSpace.halfInteger_three_fifths
  refine ⟨a, ha, fun k n hp => ?_⟩
  obtain ⟨P⟩ := packs_to_packing hp
  have hx : (0 : ℝ) ≤ (k : ℝ) + 1 / 2 := by positivity
  have h1 := SquarePacking.minimumWaste_le P hx
  have h2 : a * Real.rpow (k : ℝ) ((3 : ℝ) / (5 : ℝ)) ≤
      SquarePacking.minimumWaste ((k : ℝ) + 1 / 2) := h k
  have h3 : P.waste = ((k : ℝ) + 1 / 2) * ((k : ℝ) + 1 / 2) - (n : ℝ) := by
    simp [SquarePacking.Packing.waste]
  rw [h3] at h1
  rw [pow_two]
  linarith

/-- Claim B: one `a > 0` and one `K` such that for every `k ≥ K` and every natural
`c ≤ a k^(3/8)`, no square of side `x` with `0 ≤ x < k` holds `k² - c` unit squares. -/
theorem claim_B :
    ∃ a : ℝ, 0 < a ∧ ∃ K : ℕ, ∀ k : ℕ, K ≤ k → ∀ c : ℕ,
      (c : ℝ) ≤ a * Real.rpow (k : ℝ) ((3 : ℝ) / (8 : ℝ)) →
      ∀ x : ℝ, 0 ≤ x → x < (k : ℝ) → ¬ Packs (k ^ 2 - c) x := by
  obtain ⟨a, ha, h⟩ := SquarePacking.Deficiency.cStar_three_eighths
  obtain ⟨K, hK⟩ := Filter.eventually_atTop.mp h
  refine ⟨a, ha, max K 1, fun k hk c hc x hx0 hxk hp => ?_⟩
  have hkK : K ≤ k := le_trans (le_max_left K 1) hk
  have hkpos : 0 < k := lt_of_lt_of_le Nat.zero_lt_one (le_trans (le_max_right K 1) hk)
  have hstar : a * Real.rpow (k : ℝ) ((3 : ℝ) / (8 : ℝ)) ≤ (SquarePacking.cStar k : ℝ) :=
    hK k hkK
  have hcs : c ≤ SquarePacking.cStar k := by exact_mod_cast hc.trans hstar
  have e1 := SquarePacking.packingDeficiency_eq_cStar_add_one hkpos
  have e2 := SquarePacking.strictPackingNumber_le_sq k
  unfold SquarePacking.packingDeficiency at e1
  have hside : SquarePacking.minimumSide (k ^ 2 - c) = (k : ℝ) :=
    (SquarePacking.minimumSide_eq_integer_iff hkpos (Nat.sub_le _ _)).mpr (by omega)
  have hfeas : x ∈ SquarePacking.feasibleSides (k ^ 2 - c) := ⟨hx0, packs_to_packing hp⟩
  have hle := SquarePacking.minimumSide_le_iff.mpr hfeas
  rw [hside] at hle
  linarith

end R1117

#check @R1117.claim_A
#check @R1117.claim_B
#print axioms R1117.claim_A
#print axioms R1117.claim_B
