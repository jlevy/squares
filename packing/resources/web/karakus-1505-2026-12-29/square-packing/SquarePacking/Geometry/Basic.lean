module

public import Mathlib.Analysis.Complex.Isometry
public import Mathlib.MeasureTheory.Measure.Lebesgue.Complex
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-! # Unit squares, finite packings, and wasted area

Tiles are closed, may have any real rotation angle, and have disjoint interiors.
Centered intrinsic coordinates use the same convention as Evan Daniel's
`SquarePacking.coord` (evand/square-packing, lean/Sqpack/Basic.lean).
-/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

abbrev Point := ℝ × ℝ

/-- The closed rectangle with opposite corners `(0, 0)` and `(a, b)`. -/
def rect (a b : ℝ) : Set Point := Icc 0 a ×ˢ Icc 0 b

structure UnitSquare where
  center : Point
  angle : ℝ

namespace UnitSquare

/-- Subtract the center and rotate through the negative of the tile's angle. -/
def coord (q : UnitSquare) (p : Point) : Point :=
  ((p.1 - q.center.1) * Real.cos q.angle + (p.2 - q.center.2) * Real.sin q.angle,
   -(p.1 - q.center.1) * Real.sin q.angle + (p.2 - q.center.2) * Real.cos q.angle)

/-- Physical point with centered intrinsic coordinates `(u, t)`.
Fixing `u = ±1/2` parametrizes the two lateral edges at unit speed. -/
def verticalLine (q : UnitSquare) (u t : ℝ) : Point :=
  (q.center.1 + u * Real.cos q.angle - t * Real.sin q.angle,
   q.center.2 + u * Real.sin q.angle + t * Real.cos q.angle)

theorem coord_verticalLine (q : UnitSquare) (u t : ℝ) :
    q.coord (q.verticalLine u t) = (u, t) := by
  ext <;> simp only [coord, verticalLine]
  · linear_combination u * Real.sin_sq_add_cos_sq q.angle
  · linear_combination t * Real.sin_sq_add_cos_sq q.angle

theorem verticalLine_coord (q : UnitSquare) (p : Point) :
    q.verticalLine (q.coord p).1 (q.coord p).2 = p := by
  ext <;> simp only [verticalLine, coord]
  · linear_combination (p.1 - q.center.1) * Real.sin_sq_add_cos_sq q.angle
  · linear_combination (p.2 - q.center.2) * Real.sin_sq_add_cos_sq q.angle

theorem coord_injective (q : UnitSquare) : Function.Injective q.coord :=
  Function.LeftInverse.injective (g := fun z : Point => q.verticalLine z.1 z.2) q.verticalLine_coord

/-- The real lift `y - v` uses the uncentered intrinsic coordinate `v ∈ [0, 1]`. -/
def verticalLift (q : UnitSquare) (p : Point) : ℝ := p.2 - ((q.coord p).2 + 1 / 2)

def closedTile (q : UnitSquare) : Set Point :=
  q.coord ⁻¹' (Icc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Icc (-(1 / 2 : ℝ)) (1 / 2))

def openTile (q : UnitSquare) : Set Point :=
  q.coord ⁻¹' (Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Ioo (-(1 / 2 : ℝ)) (1 / 2))

theorem coord_add_quarter_turn (q : UnitSquare) (p : Point) :
    ({q with angle := q.angle + Real.pi / 2}).coord p = ((q.coord p).2, -(q.coord p).1) := by
  ext <;> simp [coord, Real.cos_add, Real.sin_add] <;> ring

@[simp] theorem closedTile_add_quarter_turn (q : UnitSquare) :
    ({q with angle := q.angle + Real.pi / 2}).closedTile = q.closedTile := by
  ext p
  simp only [closedTile, mem_preimage, mem_prod, coord_add_quarter_turn, mem_Icc]
  constructor <;> rintro ⟨⟨h₁, h₂⟩, ⟨h₃, h₄⟩⟩ <;> constructor <;> constructor <;> linarith

theorem continuous_coord (q : UnitSquare) : Continuous q.coord := by
  unfold coord
  fun_prop

theorem isOpen_openTile (q : UnitSquare) : IsOpen q.openTile :=
  (isOpen_Ioo.prod isOpen_Ioo).preimage q.continuous_coord

theorem isClosed_closedTile (q : UnitSquare) : IsClosed q.closedTile :=
  (isClosed_Icc.prod isClosed_Icc).preimage q.continuous_coord

theorem isCompact_closedTile (q : UnitSquare) : IsCompact q.closedTile := by
  let I := Icc (-(1 / 2 : ℝ)) (1 / 2)
  let F (z : Point) := q.verticalLine z.1 z.2
  have hF : Continuous F := by unfold F verticalLine; fun_prop
  have hc : IsCompact (F '' (I ×ˢ I)) := (isCompact_Icc.prod isCompact_Icc).image hF
  exact hc.of_isClosed_subset q.isClosed_closedTile fun p hp =>
    ⟨q.coord p, hp, q.verticalLine_coord p⟩

theorem openTile_subset_closedTile (q : UnitSquare) : q.openTile ⊆ q.closedTile :=
  preimage_mono (Set.prod_mono Ioo_subset_Icc_self Ioo_subset_Icc_self)

def translate (q : UnitSquare) (v : Point) : UnitSquare := ⟨q.center + v, q.angle⟩

theorem coord_translate (q : UnitSquare) (v p : Point) :
    (q.translate v).coord p = q.coord (p - v) := by
  ext <;> simp [coord, translate] <;> ring

@[simp] theorem mem_closedTile_translate (q : UnitSquare) (v p : Point) :
    p ∈ (q.translate v).closedTile ↔ p - v ∈ q.closedTile := by
  simp only [closedTile, mem_preimage, coord_translate]

@[simp] theorem mem_openTile_translate (q : UnitSquare) (v p : Point) :
    p ∈ (q.translate v).openTile ↔ p - v ∈ q.openTile := by
  simp only [openTile, mem_preimage, coord_translate]

private theorem coord_eq_rotation (q : UnitSquare) (p : Point) :
    q.coord p = Complex.measurableEquivRealProd (rotation (Circle.exp (-q.angle))
      (Complex.measurableEquivRealProd.symm (p + -q.center))) := by
  rcases p with ⟨x, y⟩
  rw [rotation_apply]
  ext <;> simp only [coord, Complex.measurableEquivRealProd_apply,
    Complex.measurableEquivRealProd_symm_apply, Circle.coe_exp, Complex.mul_re, Complex.mul_im,
    Complex.exp_ofReal_mul_I_re, Complex.exp_ofReal_mul_I_im, Real.cos_neg, Real.sin_neg,
    Prod.fst_add, Prod.snd_add, Prod.fst_neg, Prod.snd_neg] <;> ring

@[simp] theorem interior_closedTile (q : UnitSquare) : interior q.closedTile = q.openTile := by
  let e := (Homeomorph.addRight (-q.center)).trans (Complex.equivRealProdCLM.symm.toHomeomorph.trans
    ((rotation (Circle.exp (-q.angle))).toHomeomorph.trans Complex.equivRealProdCLM.toHomeomorph))
  have he : q.coord = e := funext (coord_eq_rotation q)
  rw [closedTile, openTile, he, ← e.preimage_interior, interior_prod_eq, interior_Icc]

/-- Intrinsic coordinates preserve planar Lebesgue measure. -/
theorem measurePreserving_coord (q : UnitSquare) :
    MeasurePreserving q.coord volume volume := by
  have h := Complex.volume_preserving_equiv_real_prod.comp
    ((rotation (Circle.exp (-q.angle))).measurePreserving.comp
      (Complex.volume_preserving_equiv_real_prod.symm.comp
        (measurePreserving_add_right ((volume : Measure ℝ).prod volume) (-q.center))))
  convert h using 1
  exact funext (coord_eq_rotation q)

@[simp] theorem volume_openTile (q : UnitSquare) : volume q.openTile = 1 := by
  rw [openTile, q.measurePreserving_coord.measure_preimage
    (measurableSet_Ioo.prod measurableSet_Ioo).nullMeasurableSet]
  norm_num [Measure.volume_eq_prod, Measure.prod_prod, Real.volume_Ioo]

@[simp] theorem volume_closedTile (q : UnitSquare) : volume q.closedTile = 1 := by
  rw [closedTile, q.measurePreserving_coord.measure_preimage
    (measurableSet_Icc.prod measurableSet_Icc).nullMeasurableSet]
  rw [Measure.volume_eq_prod, Measure.prod_prod, Real.volume_Icc]
  norm_num

/-- The boundary of a unit tile has zero area. -/
theorem closedTile_ae_eq_openTile (q : UnitSquare) : q.closedTile =ᵐ[volume] q.openTile := by
  apply ae_eq_set.mpr
  rw [measure_sdiff q.openTile_subset_closedTile q.isOpen_openTile.measurableSet.nullMeasurableSet
    (by simp), q.volume_closedTile, q.volume_openTile, tsub_self,
    sdiff_eq_empty.mpr q.openTile_subset_closedTile]
  simp

end UnitSquare

/-- The index type distinguishes the tiles. Shared boundaries are allowed. -/
structure Packing (ι : Type*) (a b : ℝ) where
  tile : ι → UnitSquare
  contained : ∀ i, (tile i).closedTile ⊆ rect a b
  disjoint : Pairwise fun i j => Disjoint (tile i).openTile (tile j).openTile

namespace Packing

variable {ι : Type*} {a b : ℝ}

theorem openTile_subset (P : Packing ι a b) (i : ι) :
    (P.tile i).openTile ⊆ Ioo 0 a ×ˢ Ioo 0 b := by
  rw [← interior_Icc, ← interior_Icc, ← interior_prod_eq]
  exact interior_maximal ((P.tile i).openTile_subset_closedTile.trans (P.contained i))
    (P.tile i).isOpen_openTile

/-- The waste of this packing, measured in its specified container. -/
def waste [Fintype ι] (_P : Packing ι a b) : ℝ := a * b - Fintype.card ι

def uncovered (P : Packing ι a b) : Set Point :=
  rect a b \ ⋃ i, (P.tile i).closedTile

theorem volume_covered [Fintype ι] (P : Packing ι a b) :
    volume (⋃ i, (P.tile i).closedTile) = Fintype.card ι := by
  refine le_antisymm ?_ ?_
  · apply (measure_iUnion_le _).trans
    simp [tsum_fintype]
  · have hopen : volume (⋃ i, (P.tile i).openTile) = Fintype.card ι := by
      rw [measure_iUnion P.disjoint (fun i => (P.tile i).isOpen_openTile.measurableSet)]
      simp [tsum_fintype]
    exact hopen ▸ measure_mono (iUnion_mono fun i => (P.tile i).openTile_subset_closedTile)

theorem volume_rect (ha : 0 ≤ a) :
    volume (rect a b) = ENNReal.ofReal (a * b) := by
  rw [rect, Measure.volume_eq_prod, Measure.prod_prod, Real.volume_Icc, Real.volume_Icc,
    ENNReal.ofReal_mul ha]
  simp

theorem card_le_area [Fintype ι] (P : Packing ι a b) (ha : 0 ≤ a) (hb : 0 ≤ b) :
    (Fintype.card ι : ℝ) ≤ a * b := by
  have h := measure_mono (μ := volume) (iUnion_subset P.contained)
  rw [P.volume_covered, volume_rect ha] at h
  simpa [ENNReal.toReal_ofReal (mul_nonneg ha hb)] using
    (ENNReal.toReal_mono ENNReal.ofReal_ne_top h)

theorem waste_nonneg [Fintype ι] (P : Packing ι a b) (ha : 0 ≤ a) (hb : 0 ≤ b) :
    0 ≤ P.waste := sub_nonneg.mpr (P.card_le_area ha hb)

theorem volume_uncovered [Fintype ι] (P : Packing ι a b) (ha : 0 ≤ a) :
    volume P.uncovered = ENNReal.ofReal P.waste := by
  rw [uncovered, measure_sdiff (iUnion_subset P.contained)
    (MeasurableSet.iUnion fun i => (P.tile i).isClosed_closedTile.measurableSet).nullMeasurableSet
    (by simp [P.volume_covered]), P.volume_covered, volume_rect ha]
  simp [waste, ENNReal.ofReal_sub]

/-- Change the tile index without changing its geometry. -/
def reindex {κ : Type*} (P : Packing ι a b) (e : κ ≃ ι) : Packing κ a b where
  tile j := P.tile (e j)
  contained j := P.contained (e j)
  disjoint _ _ h := P.disjoint (e.injective.ne h)

@[simp] theorem reindex_waste {κ : Type*} [Fintype ι] [Fintype κ]
    (P : Packing ι a b) (e : κ ≃ ι) : (P.reindex e).waste = P.waste := by
  simp [waste, Fintype.card_congr e]

/-- Keep the first `m` tiles in the same rectangle, with their positions and angles unchanged. -/
def firstTiles {m n : ℕ} (P : Packing (Fin n) a b) (h : m ≤ n) : Packing (Fin m) a b where
  tile i := P.tile (Fin.castLE h i)
  contained i := P.contained (Fin.castLE h i)
  disjoint _ _ hij := P.disjoint ((Fin.castLE_injective h).ne hij)

end Packing

/-- Largest feasible number of squares. The area gives the finite search bound. -/
def packingNumber (a b : ℝ) : ℕ := by
  classical
  exact Nat.findGreatest (fun n => Nonempty (Packing (Fin n) a b)) ⌊a * b⌋₊

theorem packingNumber_attained (a b : ℝ) :
    Nonempty (Packing (Fin (packingNumber a b)) a b) := by
  classical
  unfold packingNumber
  apply Nat.findGreatest_spec (P := fun n => Nonempty (Packing (Fin n) a b)) (Nat.zero_le _)
  exact ⟨⟨Fin.elim0, fun i => i.elim0, fun i => i.elim0⟩⟩

theorem Packing.card_le_packingNumber {ι : Type*} [Fintype ι] {a b : ℝ}
    (P : Packing ι a b) (ha : 0 ≤ a) (hb : 0 ≤ b) :
    Fintype.card ι ≤ packingNumber a b := by
  classical
  exact Nat.le_findGreatest (Nat.le_floor (P.card_le_area ha hb))
    ⟨P.reindex (Fintype.equivFin ι).symm⟩

/-- The least wasted area in a square of side `x`. -/
def minimumWaste (x : ℝ) : ℝ := x * x - packingNumber x x

theorem minimumWaste_le {ι : Type*} [Fintype ι] {x : ℝ}
    (P : Packing ι x x) (hx : 0 ≤ x) : minimumWaste x ≤ P.waste := by
  apply sub_le_sub_left
  exact_mod_cast P.card_le_packingNumber hx hx

end SquarePacking
