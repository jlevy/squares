module

public import SquarePacking.Deficiency.Basic
public import SquarePacking.Geometry.AngularEnergy
import Mathlib.Analysis.SpecialFunctions.Pow.Asymptotics

/-! # Strict compression and the three-eighths exponent

Combining the height estimate for a strictly compressed packing with
small-angle rigidity gives a lower bound on the number of missing tiles.
Compressing a square also compresses its width, so the rectangle bound
applies to the square deletion threshold.
-/

@[expose] public section
noncomputable section

open Set Filter

namespace SquarePacking

/-- All tiles lie in a rectangle of strictly smaller positive width. -/
def Packing.StrictlyCompressed {ι : Type*} {a b : ℝ} (P : Packing ι a b) : Prop :=
  ∃ x : ℝ, 0 < x ∧ x < a ∧ ∀ i, (P.tile i).closedTile ⊆ rect x b

theorem Packing.one_le_waste_of_strictlyCompressed {n a b : ℕ} {P : Packing (Fin n) a b}
    (hb : 0 < b) (h : P.StrictlyCompressed) : 1 ≤ P.waste := by
  obtain ⟨x, hx, hxa, htiles⟩ := h
  let Q : Packing (Fin n) x b := ⟨P.tile, htiles, P.disjoint⟩
  have hn : (n : ℝ) ≤ x * b := by simpa using Q.card_le_area hx.le (Nat.cast_nonneg _)
  have hlt : n < a * b := by
    exact_mod_cast hn.trans_lt (mul_lt_mul_of_pos_right hxa (Nat.cast_pos.mpr hb))
  have hle : (n : ℝ) + 1 ≤ (a : ℝ) * b := by exact_mod_cast Nat.succ_le_of_lt hlt
  simpa only [Packing.waste, Fintype.card_fin] using (by linarith : 1 ≤ (a : ℝ) * b - n)

/-- The largest strictly horizontally compressible tile count. -/
def compressedPackingNumber (a b : ℕ) : ℕ := by
  classical
  exact Nat.findGreatest (fun n => ∃ P : Packing (Fin n) a b, P.StrictlyCompressed) (a * b)

/-- The number of tiles lost when the width of an integer rectangle must decrease. -/
def horizontalDeficiency (a b : ℕ) : ℕ := a * b - compressedPackingNumber a b

theorem compressedPackingNumber_le (a b : ℕ) : compressedPackingNumber a b ≤ a * b := by
  classical
  exact Nat.findGreatest_le _

theorem compressedPackingNumber_attained {a : ℕ} (ha : 0 < a) (b : ℕ) :
    ∃ P : Packing (Fin (compressedPackingNumber a b)) a b, P.StrictlyCompressed := by
  classical
  apply Nat.findGreatest_spec (P := fun n => ∃ P : Packing (Fin n) a b, P.StrictlyCompressed)
    (m := 0) (Nat.zero_le (a * b))
  exact ⟨⟨Fin.elim0, fun i => i.elim0, fun i => i.elim0⟩, a / 2,
    half_pos (Nat.cast_pos.mpr ha), half_lt_self (Nat.cast_pos.mpr ha), fun i => i.elim0⟩

theorem horizontalDeficiency_le_packingDeficiency {k : ℕ} (hk : 0 < k) :
    horizontalDeficiency k k ≤ packingDeficiency k := by
  classical
  let n := strictPackingNumber k
  let s := minimumSide n
  obtain ⟨hs, ⟨P⟩⟩ := minimumSide_attained n
  have hsk : s < k := minimumSide_strictPackingNumber hk
  let Q : Packing (Fin n) k k := P.enlarge hsk.le hsk.le
  have hQ : Q.StrictlyCompressed := by
    refine ⟨(s + k) / 2, by linarith [show (0 : ℝ) ≤ s from hs], by linarith, fun i => ?_⟩
    have hsx : s ≤ (s + k) / 2 := by linarith
    exact (P.contained i).trans (Set.prod_mono (Icc_subset_Icc le_rfl hsx)
      (Icc_subset_Icc le_rfl hsk.le))
  have hn : n ≤ compressedPackingNumber k k := Nat.le_findGreatest
    (P := fun m => ∃ R : Packing (Fin m) k k, R.StrictlyCompressed)
    (by simpa only [pow_two] using strictPackingNumber_le_sq k) ⟨Q, hQ⟩
  simpa only [horizontalDeficiency, packingDeficiency, pow_two] using
    Nat.sub_le_sub_left hn (k * k)

/-- A height bound in terms of waste, the angular cutoff, and the small-angle energy. -/
def SmallAngleNecessity (C C₁ δ : ℝ) : Prop :=
  ∀ {a b n : ℕ}, 0 < a → 0 < b → ∀ P : Packing (Fin n) a b, P.StrictlyCompressed →
    ∀ t, 0 < t → t ≤ δ → (b : ℝ) ≤ C * (P.waste ^ 2 + P.waste ^ 2 / t +
      P.waste * P.smallAngleEnergy (C₁ * t))

/-- The energy estimates give $D_x(a,b) ≥ c b^{3/8}$ for positive integer rectangles. -/
theorem horizontalDeficiency_lower_of_energy {C C₁ δ A : ℝ} (hC : 0 < C) (hC₁ : 0 < C₁)
    (hδ : 0 < δ) (hA : 0 < A) (hN : SmallAngleNecessity C C₁ δ) (hR : SmallAngleRigidity A) :
    ∃ c > (0 : ℝ), ∀ a b : ℕ, 0 < a → 0 < b → c * (b : ℝ) ^ (3 / 8 : ℝ) ≤
      (horizontalDeficiency a b : ℝ) := by
  let m := min δ (1 / C₁)
  have hm : 0 < m := lt_min hδ (by positivity)
  let D := C * (1 + 1 / m + A)
  have hD : 0 < D := by dsimp [D]; positivity
  refine ⟨(D ^ (3 / 8 : ℝ))⁻¹, by positivity, fun a b ha hb => ?_⟩
  obtain ⟨P, hP⟩ := compressedPackingNumber_attained ha b
  let E := P.waste
  have hE : 1 ≤ E := P.one_le_waste_of_strictlyCompressed hb hP
  have hpos : 0 < E := zero_lt_one.trans_le hE
  let u := E ^ (-(2 / 3) : ℝ)
  obtain ⟨htpos, hδ', hcut⟩ := energy_cutoff_admissible hE hC₁ hδ
  have hang := (P.monotone_smallAngleEnergy hcut).trans (hR P hE)
  have hnec := hN ha hb P hP (m * u) htpos hδ'
  have ht : E * E ^ (5 / 3 : ℝ) = E ^ (8 / 3 : ℝ) := by
    rw [show (8 / 3 : ℝ) = 1 + 5 / 3 by norm_num, Real.rpow_add hpos, Real.rpow_one]
  have hs : E ^ 2 ≤ E ^ (8 / 3 : ℝ) := by
    simpa using Real.rpow_le_rpow_of_exponent_le hE (by norm_num : (2 : ℝ) ≤ 8 / 3)
  have hdiv : E ^ 2 / (m * u) = (1 / m) * E ^ (8 / 3 : ℝ) := by
    calc
      _ = E * (E / (m * u)) := by ring
      _ = _ := by rw [div_energy_cutoff hpos, ← ht]; ring
  have hheight : (b : ℝ) ≤ D * E ^ (8 / 3 : ℝ) := calc
    _ ≤ C * (E ^ 2 + E ^ 2 / (m * u) + E * P.smallAngleEnergy (C₁ * (m * u))) := hnec
    _ ≤ C * (E ^ (8 / 3 : ℝ) + E ^ 2 / (m * u) + E * (A * E ^ (5 / 3 : ℝ))) := by gcongr
    _ = _ := by rw [hdiv]; dsimp [D]; linear_combination C * A * ht
  have hh := Real.rpow_le_rpow (Nat.cast_nonneg b) hheight (by norm_num : (0 : ℝ) ≤ 3 / 8)
  rw [Real.mul_rpow hD.le (Real.rpow_nonneg hpos.le _), ← Real.rpow_mul hpos.le,
    show (8 / 3 : ℝ) * (3 / 8) = 1 by norm_num, Real.rpow_one] at hh
  have hEeq : (horizontalDeficiency a b : ℝ) = E := by
    rw [horizontalDeficiency, Nat.cast_sub (compressedPackingNumber_le a b)]
    simp only [E, Packing.waste, Nat.cast_mul, Fintype.card_fin]
  rw [hEeq, inv_mul_eq_div, div_le_iff₀ (Real.rpow_pos_of_pos hD _), mul_comm E]
  exact hh

/-- Transfer a positive-power deficiency bound to the deletion threshold. -/
theorem cStar_lower_of_horizontalDeficiency {p c : ℝ} (hp : 0 < p) (hc : 0 < c)
    (h : ∀ a b : ℕ, 0 < a → 0 < b → c * (b : ℝ) ^ p ≤ (horizontalDeficiency a b : ℝ)) :
    ∃ c' > (0 : ℝ), ∀ᶠ k : ℕ in atTop, c' * (k : ℝ) ^ p ≤ cStar k := by
  have hlim : Tendsto (fun k : ℕ => c * (k : ℝ) ^ p) atTop atTop :=
    (tendsto_const_mul_atTop_of_pos hc).mpr
      ((tendsto_rpow_atTop hp).comp tendsto_natCast_atTop_atTop)
  refine ⟨c / 2, by positivity, ?_⟩
  filter_upwards [eventually_ge_atTop 1, hlim.eventually_ge_atTop 2] with k hk hlarge
  have hle : (horizontalDeficiency k k : ℝ) ≤ (packingDeficiency k : ℝ) := by
    exact_mod_cast horizontalDeficiency_le_packingDeficiency hk
  rw [packingDeficiency_eq_cStar_add_one hk, Nat.cast_add, Nat.cast_one] at hle
  linarith [h k k hk hk]

end SquarePacking
