module

public import SquarePacking.WastedSpace.Staircase
public import SquarePacking.WastedSpace.RealSides
import SquarePacking.Deficiency.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Waste with a limited number of orientations

The side is real, and all orientations can be chosen anew for each side.
The restriction is on the number of signed orientations modulo a quarter
turn. The upper bounds use actual packings, with no assumptions on the
existence of the staircase or on external computations.
-/

@[expose] public section
noncomputable section

namespace SquarePacking

/-- A packing uses at most j orientations, counted modulo π/2. -/
def Packing.UsesAtMost {ι : Type*} {a b : ℝ} (P : Packing ι a b) (j : ℕ) : Prop :=
  ∃ S : Finset Real.Angle, S.card ≤ j ∧ ∀ i, orientation (P.tile i).angle ∈ S

/-- The same orientation set works with a larger budget. -/
theorem Packing.UsesAtMost.mono {ι : Type*} {a b : ℝ} {P : Packing ι a b} {i j : ℕ}
    (angles : P.UsesAtMost i) (h : i ≤ j) : P.UsesAtMost j := by
  obtain ⟨S, size, cover⟩ := angles
  exact ⟨S, size.trans h, cover⟩

/-- Keeping only the first `m` tiles preserves the orientation bound. -/
theorem Packing.UsesAtMost.firstTiles {m n j : ℕ} {a b : ℝ} {P : Packing (Fin n) a b}
    (angles : P.UsesAtMost j) (h : m ≤ n) : (P.firstTiles h).UsesAtMost j := by
  obtain ⟨S, size, cover⟩ := angles
  exact ⟨S, size, fun i => cover (Fin.castLE h i)⟩

namespace WastedSpace

/-- Maximum number of unit squares with at most j freely chosen orientations. -/
def orientationPackingNumber (j : ℕ) (L : ℝ) : ℕ := by
  classical
  exact Nat.findGreatest (fun n => ∃ P : Packing (Fin n) L L, P.UsesAtMost j) ⌊L * L⌋₊

/-- The quantity W_j(L) of *Three orientations suffice for optimal-order square packing*. -/
def orientationWaste (j : ℕ) (L : ℝ) : ℝ := L * L - orientationPackingNumber j L

theorem orientationPackingNumber_attained (j : ℕ) (L : ℝ) :
    ∃ P : Packing (Fin (orientationPackingNumber j L)) L L, P.UsesAtMost j := by
  classical
  unfold orientationPackingNumber
  apply Nat.findGreatest_spec (P := fun n => ∃ P : Packing (Fin n) L L, P.UsesAtMost j)
    (Nat.zero_le _)
  exact ⟨⟨Fin.elim0, fun i => i.elim0, fun i => i.elim0⟩, ∅, Nat.zero_le _, fun i => i.elim0⟩

theorem orientationWaste_le {n j : ℕ} {L : ℝ} (hL : 0 ≤ L)
    (P : Packing (Fin n) L L) (h : P.UsesAtMost j) : orientationWaste j L ≤ P.waste := by
  classical
  have area : (n : ℝ) ≤ L * L := by simpa using P.card_le_area hL hL
  have count : n ≤ orientationPackingNumber j L :=
    Nat.le_findGreatest (Nat.le_floor area) ⟨P, h⟩
  unfold orientationWaste Packing.waste
  rw [Fintype.card_fin]
  exact sub_le_sub_left (by exact_mod_cast count) _

theorem packing_of_le_orientationPackingNumber {j n : ℕ} {L : ℝ}
    (h : n ≤ orientationPackingNumber j L) :
    ∃ P : Packing (Fin n) L L, P.UsesAtMost j := by
  obtain ⟨P, angles⟩ := orientationPackingNumber_attained j L
  exact ⟨P.firstTiles h, angles.firstTiles h⟩

theorem grid_le_orientationPackingNumber {j k : ℕ} {L : ℝ} (hj : 1 ≤ j) (h : (k : ℝ) ≤ L) :
    k ^ 2 ≤ orientationPackingNumber j L := by
  let Q := (integerGrid k k).enlarge h h
  let P := Q.reindex (Fintype.equivFin _).symm
  have hL : 0 ≤ L := (Nat.cast_nonneg k).trans h
  have ha : P.UsesAtMost j := by
    classical
    exact ⟨{orientation 0}, by simpa using hj, fun i => Finset.mem_singleton_self _⟩
  have cmp := orientationWaste_le hL P ha
  simp only [orientationWaste, Packing.waste, Fintype.card_fin, Fintype.card_prod,
    sub_le_sub_iff_left] at cmp
  rw [sq]
  exact_mod_cast cmp

theorem minimumWaste_le_orientationWaste (j : ℕ) {L : ℝ} (hL : 0 ≤ L) :
    minimumWaste L ≤ orientationWaste j L := by
  obtain ⟨P, _⟩ := orientationPackingNumber_attained j L
  simpa [Packing.waste, orientationWaste] using minimumWaste_le P hL

theorem orientationWaste_antitone {L : ℝ} (hL : 0 ≤ L) :
    Antitone fun j => orientationWaste j L := by
  intro i j hij
  obtain ⟨P, angles⟩ := orientationPackingNumber_attained i L
  simpa [Packing.waste, orientationWaste] using orientationWaste_le hL P (angles.mono hij)

open Staircase

theorem restricted_of_fits {L E : ℝ} {j : ℕ} (hL : 0 ≤ L) (S : Finset ℝ) (hs : S.card ≤ j)
    (h : Fits (S : Set ℝ) (box L L) (L ^ 2 - E)) : orientationWaste j L ≤ E := by
  classical
  obtain ⟨n,P,hn,ha⟩ := h.toPacking
  have hp : P.UsesAtMost j :=
    ⟨S.image orientation, Finset.card_image_le.trans hs, fun i => Finset.mem_image_of_mem _ (ha i)⟩
  apply (orientationWaste_le hL P hp).trans
  rw [Packing.waste, Fintype.card_fin]
  linarith

/-- A free angle paired with the upright direction, at every large real side. -/
theorem two_orientation_fits {L : ℝ} (hL : 4000000 ^ 3 ≤ L) :
    ∃ β : ℝ, Fits {0, β} (box L L) (L ^ 2 - 36 * L ^ (2 / 3 : ℝ)) := by
  have h0 : 0 ≤ L := by linarith
  let v := L ^ ((3 : ℝ)⁻¹)
  have eq : v ^ 3 = L := Real.rpow_inv_natCast_pow h0 (by norm_num : (3 : ℕ) ≠ 0)
  have large : 4000000 ≤ v := by
    apply le_of_pow_le_pow_left₀ (by decide : (3 : ℕ) ≠ 0) (Real.rpow_nonneg h0 _)
    rwa [eq]
  obtain ⟨β,h⟩ := two_cubic large
  have pow : v ^ 2 = L ^ (2 / 3 : ℝ) := by
    unfold v; rw [← Real.rpow_mul_natCast h0]; norm_num
  rw [eq,pow] at h
  exact ⟨β,h⟩

/-- Two orientations suffice for waste of order L^(2/3) at all large real sides. -/
theorem two_orientation_upper {L : ℝ} (hL : 4000000 ^ 3 ≤ L) :
    orientationWaste 2 L ≤ 36 * L ^ (2 / 3 : ℝ) := by
  classical
  obtain ⟨β,h⟩ := two_orientation_fits hL
  apply restricted_of_fits (by linarith) {0, β}
  · exact (Finset.card_insert_le ..).trans (by simp)
  · simpa using h

/-- Three orientations suffice for optimal-order waste. This is uniform in
the fractional part of the side, including sides very close to integers. -/
theorem three_orientation_upper {L : ℝ} (hL : 2000 ^ 5 ≤ L) :
    orientationWaste 3 L ≤ 1800 * L ^ (3 / 5 : ℝ) := by
  classical
  have h0 : 0 ≤ L := by linarith
  let v := L ^ ((5 : ℝ)⁻¹)
  have eq : v ^ 5 = L := Real.rpow_inv_natCast_pow h0 (by norm_num : (5 : ℕ) ≠ 0)
  have large : 2000 ≤ v := by
    apply le_of_pow_le_pow_left₀ (by decide : (5 : ℕ) ≠ 0) (Real.rpow_nonneg h0 _)
    rwa [eq]
  obtain ⟨β,γ,h⟩ := three_quintic large
  have pow : v ^ 3 = L ^ (3 / 5 : ℝ) := by
    unfold v; rw [← Real.rpow_mul_natCast h0]; norm_num
  rw [eq,pow] at h
  apply restricted_of_fits h0 {0, β, γ}
  · have hpair : ({β, γ} : Finset ℝ).card ≤ 2 := (Finset.card_insert_le ..).trans (by simp)
    exact (Finset.card_insert_le ..).trans (Nat.add_le_add_right hpair 1)
  · simpa using h

/-- The unrestricted upper bound follows by forgetting the three-angle restriction. -/
theorem minimumWaste_three_fifths_upper {L : ℝ} (hL : 2000 ^ 5 ≤ L) :
    minimumWaste L ≤ 1800 * L ^ (3 / 5 : ℝ) :=
  (minimumWaste_le_orientationWaste 3 (by linarith : 0 ≤ L)).trans (three_orientation_upper hL)

/-- Theorem 1 for j ≥ 3, with the unrestricted minimum sandwiched in the same
estimate. The constants are independent of j and the angles may vary with L. -/
theorem orientationWaste_three_fifths :
    ∃ c > (0 : ℝ), ∀ {δ L : ℝ}, 0 < δ → 1 / δ ≤ L → 2000 ^ 5 ≤ L →
      δ ≤ integerDistance L → ∀ j : ℕ, 3 ≤ j →
      c * δ ^ (3 / 5 : ℝ) * L ^ (3 / 5 : ℝ) ≤ minimumWaste L ∧
      minimumWaste L ≤ orientationWaste j L ∧
      orientationWaste j L ≤ 1800 * L ^ (3 / 5 : ℝ) := by
  obtain ⟨c,hc,bound⟩ := minimumWaste_away_from_integers
  refine ⟨c,hc,?_⟩
  intro δ L hd hδ hL dist j hj
  have h0 : 0 ≤ L := by linarith
  exact ⟨bound hd hδ dist, minimumWaste_le_orientationWaste j h0,
    (orientationWaste_antitone h0 hj).trans (three_orientation_upper hL)⟩

end WastedSpace

end SquarePacking
