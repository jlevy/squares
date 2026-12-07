module

public import SquarePacking.Transport.GridPhase
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Four copies of a half-integer packing

Translating four copies into the quadrants of a doubled rectangle leaves its
horizontal midline uncrossed. At half-integer sides this is a seam of phase
`-1` in an integer square, as in §8 of draft v0.8.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

theorem halfSide_phase_defect (k : ℕ) : ‖gridPhase (halfSide k) - 1‖ = 2 := by
  rw [gridPhase_halfSide, show (-1 : ℂ) - 1 = -(2 : ℂ) by norm_num]
  simp

/-- Charge a half-integer seam to its exceptional width and the integrated
cost on its good endpoints. A uniform phase error of at most one is allowed. -/
theorem halfInteger_seam_length_le {a : ℝ} (k : ℕ) {G : Set ℝ} (hG : MeasurableSet G)
    (cost : ℝ → ℝ) (hdrift : ∀ x ∈ Icc 0 a, x ∈ G →
      ‖gridPhase (halfSide k) - 1‖ ≤ 1 + cost x) :
    ENNReal.ofReal a ≤ volume (Icc 0 a \ G) + ∫⁻ x in G, ENNReal.ofReal (cost x) := by
  have hgood : volume (Icc 0 a ∩ G) ≤ ∫⁻ x in G, ENNReal.ofReal (cost x) := by
    calc
      _ = ∫⁻ _x in Icc 0 a ∩ G, 1 := by simp
      _ ≤ ∫⁻ x in Icc 0 a ∩ G, ENNReal.ofReal (cost x) := by
        apply setLIntegral_mono' (measurableSet_Icc.inter hG)
        intro x hx
        have h := hdrift x hx.1 hx.2
        rw [halfSide_phase_defect] at h
        simpa using ENNReal.ofReal_le_ofReal (show 1 ≤ cost x by linarith)
      _ ≤ _ := lintegral_mono_set inter_subset_right
  calc
    _ = volume (Icc 0 a : Set ℝ) := by simp
    _ = volume ((Icc 0 a \ G) ∪ (Icc 0 a ∩ G)) := by congr 1; ext; grind
    _ ≤ volume (Icc 0 a \ G) + volume (Icc 0 a ∩ G) := measure_union_le _ _
    _ ≤ _ := by gcongr

namespace Packing

variable {ι : Type*} {a b : ℝ}

/-- No tile interior meets the full horizontal segment at height `y`. A
tile is allowed to share an edge or a vertex with the segment. -/
def HorizontalSeam (P : Packing ι a b) (y : ℝ) : Prop :=
  ∀ x ∈ Icc 0 a, ∀ i, (x, y) ∉ (P.tile i).openTile

/-- Every covered point on the specified seam away from the tile's lateral
edges has the background trace. This holds at the seam height itself. -/
theorem HorizontalSeam.verticalPhase_eq {P : Packing ι a b} {x y : ℝ}
    (hs : P.HorizontalSeam y) (hx : x ∈ Icc 0 a) (i : ι)
    (hp : (x, y) ∈ (P.tile i).closedTile)
    (hu : ((P.tile i).coord (x, y)).1 ∈ Ioo (-(1 / 2)) (1 / 2)) :
    (P.tile i).verticalPhase (x, y) = gridPhase y := by
  apply UnitSquare.verticalPhase_on_end
  have hv := hp.2
  have hnot : ((P.tile i).coord (x, y)).2 ∉ Ioo (-(1 / 2)) (1 / 2) :=
    fun h => hs x hx i ⟨hu, h⟩
  simp only [mem_Ioo, not_and_or, not_lt] at hnot
  rcases hnot with h | h
  · exact Or.inl (by linarith [hv.1])
  · exact Or.inr (le_antisymm hv.2 h)

/-- Coordinate offset of the lower or upper half of a doubled interval. -/
def offset (length : ℝ) (upper : Bool) : ℝ := if upper then length else 0

private theorem in_doubled_interval {p length : ℝ} (side : Bool)
    (h : p - offset length side ∈ Icc 0 length) : p ∈ Icc 0 (2 * length) := by
  cases side <;> simp only [offset, Bool.false_eq_true, ↓reduceIte, sub_zero, mem_Icc] at h ⊢ <;>
    constructor <;> linarith [h.1, h.2]

private theorem same_half {p length : ℝ} {i j : Bool}
    (hi : p - offset length i ∈ Ioo 0 length)
    (hj : p - offset length j ∈ Ioo 0 length) : i = j := by
  cases i <;> cases j <;> first | rfl | simp [offset, mem_Ioo] at hi hj; linarith

/-- The four copies are indexed by column, row, and original tile. -/
def fourCopies (P : Packing ι a b) : Packing ((Bool × Bool) × ι) (2 * a) (2 * b) where
  tile z := (P.tile z.2).translate (offset a z.1.1, offset b z.1.2)
  contained := by
    rintro ⟨⟨c, r⟩, i⟩ p hp
    have h := P.contained i ((UnitSquare.mem_closedTile_translate ..).mp hp)
    exact ⟨in_doubled_interval c h.1, in_doubled_interval r h.2⟩
  disjoint := by
    rintro ⟨⟨c, r⟩, i⟩ ⟨⟨d, s⟩, j⟩ hne
    apply Set.disjoint_left.mpr
    intro p hp hq
    have hi := (UnitSquare.mem_openTile_translate ..).mp hp
    have hj := (UnitSquare.mem_openTile_translate ..).mp hq
    have hpi := P.openTile_subset i hi
    have hpj := P.openTile_subset j hj
    obtain rfl : c = d := same_half hpi.1 hpj.1
    obtain rfl : r = s := same_half hpi.2 hpj.2
    have hij : i ≠ j := fun h => hne (congrArg (fun t => ((c, r), t)) h)
    exact Set.disjoint_left.mp (P.disjoint hij) hi hj

theorem fourCopies_seam (P : Packing ι a b) : P.fourCopies.HorizontalSeam b := by
  rintro x _ ⟨⟨c, r⟩, i⟩ hp
  have hi := (P.openTile_subset i ((UnitSquare.mem_openTile_translate ..).mp hp)).2
  change b - offset b r ∈ Ioo 0 b at hi
  cases r <;> simp [offset] at hi

@[simp] theorem fourCopies_waste [Fintype ι] (P : Packing ι a b) :
    P.fourCopies.waste = 4 * P.waste := by
  simp [waste, Fintype.card_prod]
  ring

/-- The quarter unit comes from the fractional part of the container's area. -/
theorem quarter_le_halfSide_waste [Fintype ι] {k : ℕ}
    (P : Packing ι (halfSide k) (halfSide k)) : 1 / 4 ≤ P.waste := by
  have h := P.card_le_area (halfSide_pos k).le (halfSide_pos k).le
  have hn : Fintype.card ι ≤ k * (k + 1) := by
    by_contra! hlt
    have hnat : k * (k + 1) + 1 ≤ Fintype.card ι := hlt
    have hr : (k : ℝ) * (k + 1) + 1 ≤ Fintype.card ι := by exact_mod_cast hnat
    unfold halfSide at h
    nlinarith
  have hr : (Fintype.card ι : ℝ) ≤ (k : ℝ) * (k + 1) := by exact_mod_cast hn
  unfold waste halfSide
  linarith only [hr, show ((k : ℝ) + 1 / 2) ^ 2 = k * (k + 1) + 1 / 4 by ring]

/-- Geometric and arithmetic input to both half-integer waste exponents. -/
theorem exists_integer_seam_packing [Fintype ι] {k : ℕ}
    (P : Packing ι (halfSide k) (halfSide k)) :
    ∃ Q : Packing (Fin (4 * Fintype.card ι)) (↑(2 * k + 1 : ℕ)) (↑(2 * k + 1 : ℕ)),
      Q.HorizontalSeam (halfSide k) ∧ Q.waste = 4 * P.waste ∧ 1 ≤ Q.waste := by
  classical
  rw [← two_mul_halfSide]
  let e : Fin (4 * Fintype.card ι) ≃ (Bool × Bool) × ι :=
    Fintype.equivOfCardEq (by simp [Fintype.card_prod])
  let Q := P.fourCopies.reindex e
  have hw : Q.waste = 4 * P.waste := (P.fourCopies.reindex_waste e).trans P.fourCopies_waste
  refine ⟨Q, fun x hx i => P.fourCopies_seam x hx (e i), hw, ?_⟩
  linarith [P.quarter_le_halfSide_waste]

end Packing

/-- Unconditional lower bound for the optimum, including the smallest side `1/2`. -/
theorem quarter_le_minimumWaste_halfSide (k : ℕ) : 1 / 4 ≤ minimumWaste (halfSide k) := by
  obtain ⟨P⟩ := packingNumber_attained (halfSide k) (halfSide k)
  simpa [Packing.waste, minimumWaste] using P.quarter_le_halfSide_waste

end SquarePacking
