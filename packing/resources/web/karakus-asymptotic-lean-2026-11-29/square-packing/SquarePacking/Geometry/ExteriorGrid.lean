module

public import SquarePacking.Geometry.AngularEnergy
import Mathlib.Tactic.Linarith

/-! # Completing an integer rectangle to a plane packing

The ordinary unit grid outside the rectangle has zero inclination. It covers
every exterior point and can change the uncovered set on the rectangle
boundary, which has area zero.
-/

@[expose] public section
noncomputable section

open Set Filter MeasureTheory
open scoped ENNReal

namespace SquarePacking

/-- The integer grid square with lower left corner at the given lattice point. -/
def gridSquare (z : ℤ × ℤ) : UnitSquare :=
  ⟨((z.1 : ℝ) + 1 / 2, (z.2 : ℝ) + 1 / 2), 0⟩

theorem gridSquare_open (z : ℤ × ℤ) :
    (gridSquare z).openTile = Ioo (z.1 : ℝ) (z.1 + 1) ×ˢ Ioo (z.2 : ℝ) (z.2 + 1) := by
  ext p
  simp only [gridSquare, UnitSquare.openTile, UnitSquare.coord, mem_preimage, mem_prod, mem_Ioo,
    Real.cos_zero, Real.sin_zero, mul_one, mul_zero, add_zero, zero_add]
  constructor <;> rintro ⟨⟨h₁, h₂⟩, ⟨h₃, h₄⟩⟩ <;> constructor <;> constructor <;> linarith

theorem gridSquare_closed (z : ℤ × ℤ) :
    (gridSquare z).closedTile = Icc (z.1 : ℝ) (z.1 + 1) ×ˢ Icc (z.2 : ℝ) (z.2 + 1) := by
  ext p
  simp only [gridSquare, UnitSquare.closedTile, UnitSquare.coord, mem_preimage, mem_prod, mem_Icc,
    Real.cos_zero, Real.sin_zero, mul_one, mul_zero, add_zero, zero_add]
  constructor <;> rintro ⟨⟨h₁, h₂⟩, ⟨h₃, h₄⟩⟩ <;> constructor <;> constructor <;> linarith

@[simp] theorem gridSquare_inclination (z : ℤ × ℤ) : (gridSquare z).inclination = 0 := by
  simp [gridSquare, UnitSquare.inclination]

theorem gridSquare_disjoint : Pairwise fun z t => Disjoint (gridSquare z).openTile
    (gridSquare t).openTile := by
  have cell_unique {x : ℝ} {m n : ℤ} (hm : x ∈ Ioo (m : ℝ) (m + 1))
      (hn : x ∈ Ioo (n : ℝ) (n + 1)) : m = n := by
    have hf {k : ℤ} (hk : x ∈ Ioo (k : ℝ) (k + 1)) : ⌊x⌋ = k :=
      Int.floor_eq_iff.mpr ⟨hk.1.le, hk.2⟩
    exact (hf hm).symm.trans (hf hn)
  intro z t hne
  rw [gridSquare_open, gridSquare_open]
  exact disjoint_left.mpr fun _ hz ht =>
    hne (Prod.ext (cell_unique hz.1 ht.1) (cell_unique hz.2 ht.2))

/-- Integer cells whose interiors lie outside $[0,a]\times[0,b]$. -/
def ExteriorIndex (a b : ℕ) := {z : ℤ × ℤ // z.1 < 0 ∨ (a : ℤ) ≤ z.1 ∨ z.2 < 0 ∨ (b : ℤ) ≤ z.2}

instance (a b : ℕ) : Countable (ExteriorIndex a b) := by
  unfold ExteriorIndex
  infer_instance

theorem exterior_separation {a b : ℕ} (z : ExteriorIndex a b) :
    Disjoint (gridSquare z.val).openTile (rect a b) ∧
      Disjoint (gridSquare z.val).closedTile (Ioo 0 (a : ℝ) ×ˢ Ioo 0 (b : ℝ)) := by
  have h (m : ℤ) (hm : m < 0) : (m : ℝ) + 1 ≤ 0 := by
    exact_mod_cast (show m + 1 ≤ 0 by omega)
  rw [gridSquare_open, gridSquare_closed]
  constructor <;> apply disjoint_left.mpr <;> intro x hx hrect <;>
    rcases hx with ⟨⟨h₁, h₂⟩, ⟨h₃, h₄⟩⟩ <;>
    rcases hrect with ⟨⟨r₁, r₂⟩, ⟨r₃, r₄⟩⟩ <;>
    rcases z.property with hl | hr | hd | hu
  all_goals first
    | linarith [h _ hl]
    | linarith [show (a : ℝ) ≤ z.val.1 by exact_mod_cast hr]
    | linarith [h _ hd]
    | linarith [show (b : ℝ) ≤ z.val.2 by exact_mod_cast hu]

/-- Add the exterior grid while retaining every original tile as a left summand. -/
def Packing.gridCompletion {ι : Type*} {a b : ℕ} (P : Packing ι a b) :
    ι ⊕ ExteriorIndex a b → UnitSquare := Sum.elim P.tile (fun z => gridSquare z.val)

theorem Packing.disjoint_with_exterior {ι κ : Type*} {a b : ℝ} (P : Packing ι a b)
    (ext : κ → UnitSquare) (hsep : ∀ z, Disjoint (ext z).openTile (rect a b))
    (hd : Pairwise fun z t => Disjoint (ext z).openTile (ext t).openTile) :
    Pairwise fun i k => Disjoint ((Sum.elim P.tile ext) i).openTile
      ((Sum.elim P.tile ext) k).openTile := by
  rintro (i | z) (k | t) hne
  · exact P.disjoint fun he => hne (congrArg Sum.inl he)
  · exact (hsep t).symm.mono_left
      ((P.tile i).openTile_subset_closedTile.trans (P.contained i))
  · exact (hsep z).mono_right
      ((P.tile k).openTile_subset_closedTile.trans (P.contained k))
  · exact hd fun he => hne (congrArg Sum.inr he)

theorem Packing.gridCompletion_disjoint {ι : Type*} {a b : ℕ} (P : Packing ι a b) :
    Pairwise fun i k => Disjoint (P.gridCompletion i).openTile (P.gridCompletion k).openTile :=
  P.disjoint_with_exterior _ (fun z => (exterior_separation z).1)
    (fun _ _ h => gridSquare_disjoint fun he => h (Subtype.ext he))

theorem Packing.gridCompletion_tilted {ι : Type*} {a b : ℕ} (P : Packing ι a b)
    (i : ι ⊕ ExteriorIndex a b) (hi : (P.gridCompletion i).inclination ≠ 0) :
    (P.gridCompletion i).openTile ⊆ rect a b := by
  cases i with
  | inl i => exact (P.tile i).openTile_subset_closedTile.trans (P.contained i)
  | inr z => exact (hi (gridSquare_inclination z.val)).elim

theorem exists_exterior_cell {a b : ℕ} {p : Point} (hp : p ∉ rect a b) :
    ∃ z : ExteriorIndex a b, p ∈ (gridSquare z.val).closedTile := by
  let z := (⌊p.1⌋, ⌊p.2⌋)
  have hx := Int.floor_le p.1
  have hy := Int.floor_le p.2
  have hX := Int.lt_floor_add_one p.1
  have hY := Int.lt_floor_add_one p.2
  have hz : z.1 < 0 ∨ (a : ℤ) ≤ z.1 ∨ z.2 < 0 ∨ (b : ℤ) ≤ z.2 := by
    by_contra! h
    apply hp
    have h₁ : (0 : ℝ) ≤ ⌊p.1⌋ := by exact_mod_cast h.1
    have h₂ : (⌊p.1⌋ : ℝ) + 1 ≤ a := by exact_mod_cast (show z.1 + 1 ≤ a by omega)
    have h₃ : (0 : ℝ) ≤ ⌊p.2⌋ := by exact_mod_cast h.2.2.1
    have h₄ : (⌊p.2⌋ : ℝ) + 1 ≤ b := by exact_mod_cast (show z.2 + 1 ≤ b by omega)
    exact ⟨⟨h₁.trans hx, hX.le.trans h₂⟩, ⟨h₃.trans hy, hY.le.trans h₄⟩⟩
  refine ⟨⟨z, hz⟩, ?_⟩
  rw [gridSquare_closed]
  exact ⟨⟨hx, hX.le⟩, ⟨hy, hY.le⟩⟩

/-- Filling the exterior preserves waste. Exterior tiles may meet the rectangle boundary. -/
theorem Packing.volume_uncovered_with_exterior {ι κ : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (ha : 0 ≤ a) (ext : κ → UnitSquare)
    (hcover : ∀ p ∉ rect a b, ∃ z, p ∈ (ext z).closedTile)
    (hout : ∀ z, Disjoint (ext z).closedTile (Ioo 0 a ×ˢ Ioo 0 b)) :
    volume (⋃ i, ((Sum.elim P.tile ext) i).closedTile)ᶜ = ENNReal.ofReal P.waste := by
  let R := Ioo 0 a ×ˢ Ioo 0 b
  have hv : volume R = volume (rect a b) := by
    simp only [R, rect, Measure.volume_eq_prod, Measure.prod_prod, Real.volume_Icc, Real.volume_Ioo]
  have hfinR : volume R ≠ ⊤ := by
    rw [hv, Packing.volume_rect ha]
    exact ENNReal.ofReal_ne_top
  have hR : volume (rect a b \ R) = 0 := by
    rw [measure_sdiff (show R ⊆ rect a b from prod_mono Ioo_subset_Icc_self Ioo_subset_Icc_self)
      (measurableSet_Ioo.prod measurableSet_Ioo).nullMeasurableSet hfinR, hv, tsub_self]
  rw [← P.volume_uncovered ha]
  apply measure_congr
  filter_upwards [compl_mem_ae_iff.mpr hR] with p hp
  constructor
  · intro hu
    constructor
    · by_contra he
      obtain ⟨z, hz⟩ := hcover p he
      exact hu (mem_iUnion.mpr ⟨Sum.inr z, hz⟩)
    · intro hi
      obtain ⟨i, hi⟩ := mem_iUnion.mp hi
      exact hu (mem_iUnion.mpr ⟨Sum.inl i, hi⟩)
  · rintro ⟨hr, hu⟩ hcovered
    have hinside : p ∈ R := by by_contra hn; exact hp ⟨hr, hn⟩
    obtain ⟨i | z, hi⟩ := mem_iUnion.mp hcovered
    · exact hu (mem_iUnion.mpr ⟨i, hi⟩)
    · exact disjoint_left.mp (hout z) hi hinside

/-- The completion has exactly the waste of the original finite packing. -/
theorem Packing.volume_gridCompletion_uncovered {ι : Type*} [Fintype ι] {a b : ℕ}
    (P : Packing ι a b) :
    volume (⋃ i, (P.gridCompletion i).closedTile)ᶜ = ENNReal.ofReal P.waste :=
  P.volume_uncovered_with_exterior (by positivity) (fun z : ExteriorIndex a b => gridSquare z.val)
    (fun _ => exists_exterior_cell) (fun z => (exterior_separation z).2)

end SquarePacking
