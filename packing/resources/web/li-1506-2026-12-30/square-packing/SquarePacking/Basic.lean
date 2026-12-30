module

public import Mathlib.Analysis.SpecialFunctions.Pow.Real
public import Mathlib.Analysis.SpecialFunctions.Trigonometric.Inverse
public import Mathlib.MeasureTheory.Measure.Lebesgue.EqHaar
public import Mathlib.LinearAlgebra.Matrix.Determinant.Basic

/-!
# Basic Definitions for Unrestricted 2D Unit-Square Packing (`SquarePacking.Basic`)

This file defines the core objects for unrestricted packings of
rotated open unit squares inside `[0, L]²`:
- `UnitSquare` and `UnitSquare.openRegion`: an open unit square in `ℝ²` specified by its center
  and rotation angle;
- `Packing L`: a finite family of pairwise disjoint open unit squares contained in `[0, L]²`;
- `wastedArea`, `minWastedArea`, and `threePhaseEnvelope`;
- Fundamental properties (`wastedArea_nonneg`, `minWastedArea_le`, `minWastedArea_nonneg`),
  empty and axis-aligned grid packings, and a rotated single-square packing example
  (`rotatedUnitSquarePacking`, using the Pythagorean rotation `(12/13, 5/13)`).
-/

@[expose] public section

namespace SquarePacking

/-- A rotated open unit square in ℝ² with center `center` and rotation angle `angle`. -/
structure UnitSquare where
  center : Fin 2 → ℝ
  angle : ℝ

/-- The open unit square centered at `q.center` rotated by `q.angle`. -/
def UnitSquare.openRegion (q : UnitSquare) : Set (Fin 2 → ℝ) :=
  {x | let dx := x 0 - q.center 0
       let dy := x 1 - q.center 1
       let u := Real.cos q.angle * dx + Real.sin q.angle * dy
       let v := -Real.sin q.angle * dx + Real.cos q.angle * dy
       |u| < (1 : ℝ) / 2 ∧ |v| < (1 : ℝ) / 2}

/-- An unrestricted packing of pairwise disjoint open unit squares inside `[0, L]²`. -/
structure Packing (L : ℝ) where
  squares : Finset UnitSquare
  inBox : ∀ q ∈ squares, ∀ x ∈ q.openRegion, 0 ≤ x 0 ∧ x 0 ≤ L ∧ 0 ≤ x 1 ∧ x 1 ≤ L
  pairwiseDisjoint : (squares : Set UnitSquare).PairwiseDisjoint UnitSquare.openRegion

/-- Wasted area of a packing `P` in `[0, L]²`. -/
def wastedArea {L : ℝ} (P : Packing L) : ℝ :=
  L ^ 2 - (P.squares.card : ℝ)

/-- Minimum wasted area `W₂(L)` over all unrestricted packings of `[0, L]²`. -/
noncomputable def minWastedArea (L : ℝ) : ℝ :=
  sInf (Set.range (fun P : Packing L => wastedArea P))

/-- The three-phase scaling envelope `max(k^{3/8}, k^{6/11} δ^{3/11}, k^{3/5} δ^{2/5})`. -/
noncomputable def threePhaseEnvelope (k : ℕ) (δ : ℝ) : ℝ :=
  max ((k : ℝ) ^ ((3 : ℝ) / 8))
    (max ((k : ℝ) ^ ((6 : ℝ) / 11) * δ ^ ((3 : ℝ) / 11))
         ((k : ℝ) ^ ((3 : ℝ) / 5) * δ ^ ((2 : ℝ) / 5)))

/-! ## Basic Geometric Properties -/

/-- The closed unit square centered at `q.center` rotated by `q.angle`. -/
def UnitSquare.closedRegion (q : UnitSquare) : Set (Fin 2 → ℝ) :=
  {x | let dx := x 0 - q.center 0
       let dy := x 1 - q.center 1
       let u := Real.cos q.angle * dx + Real.sin q.angle * dy
       let v := -Real.sin q.angle * dx + Real.cos q.angle * dy
       |u| ≤ (1 : ℝ) / 2 ∧ |v| ≤ (1 : ℝ) / 2}

theorem UnitSquare.center_mem_openRegion (q : UnitSquare) : q.center ∈ q.openRegion := by
  simp [UnitSquare.openRegion]

theorem UnitSquare.openRegion_nonempty (q : UnitSquare) : q.openRegion.Nonempty :=
  ⟨q.center, q.center_mem_openRegion⟩

theorem UnitSquare.openRegion_subset_closedRegion (q : UnitSquare) :
    q.openRegion ⊆ q.closedRegion := fun _ hx => ⟨hx.1.le, hx.2.le⟩

theorem UnitSquare.isOpen_openRegion (q : UnitSquare) : IsOpen q.openRegion := by
  let u : (Fin 2 → ℝ) → ℝ := fun x =>
    Real.cos q.angle * (x 0 - q.center 0) + Real.sin q.angle * (x 1 - q.center 1)
  let v : (Fin 2 → ℝ) → ℝ := fun x =>
    -Real.sin q.angle * (x 0 - q.center 0) + Real.cos q.angle * (x 1 - q.center 1)
  have hu : Continuous u := by fun_prop
  have hv : Continuous v := by fun_prop
  have hEq : q.openRegion = (u ⁻¹' Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)) ∩
      (v ⁻¹' Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)) := by
    ext x
    simp only [UnitSquare.openRegion, Set.mem_ofPred_eq, Set.mem_inter_iff, Set.mem_preimage,
      Set.mem_Ioo, abs_lt, u, v]
  rw [hEq]
  exact (isOpen_Ioo.preimage hu).inter (isOpen_Ioo.preimage hv)

/-- Planar rotation by `-θ` as a linear equivalence on `ℝ²` (mapping world offsets to local
coordinates of a square rotated by `θ`). -/
private noncomputable def rotInvLinearEquiv (θ : ℝ) : (Fin 2 → ℝ) ≃ₗ[ℝ] (Fin 2 → ℝ) where
  toFun x := ![Real.cos θ * x 0 + Real.sin θ * x 1, -Real.sin θ * x 0 + Real.cos θ * x 1]
  invFun y := ![Real.cos θ * y 0 - Real.sin θ * y 1, Real.sin θ * y 0 + Real.cos θ * y 1]
  map_add' x y := by
    ext i; fin_cases i <;> simp <;> ring
  map_smul' r x := by
    ext i; fin_cases i <;> simp <;> ring
  left_inv x := by
    ext i
    have hcs := Real.cos_sq_add_sin_sq θ
    fin_cases i
    · change Real.cos θ * (Real.cos θ * x 0 + Real.sin θ * x 1) -
        Real.sin θ * (-Real.sin θ * x 0 + Real.cos θ * x 1) = x 0
      calc Real.cos θ * (Real.cos θ * x 0 + Real.sin θ * x 1) -
            Real.sin θ * (-Real.sin θ * x 0 + Real.cos θ * x 1)
          = (Real.cos θ ^ 2 + Real.sin θ ^ 2) * x 0 := by ring
        _ = x 0 := by rw [hcs, one_mul]
    · change Real.sin θ * (Real.cos θ * x 0 + Real.sin θ * x 1) +
        Real.cos θ * (-Real.sin θ * x 0 + Real.cos θ * x 1) = x 1
      calc Real.sin θ * (Real.cos θ * x 0 + Real.sin θ * x 1) +
            Real.cos θ * (-Real.sin θ * x 0 + Real.cos θ * x 1)
          = (Real.cos θ ^ 2 + Real.sin θ ^ 2) * x 1 := by ring
        _ = x 1 := by rw [hcs, one_mul]
  right_inv y := by
    ext i
    have hcs := Real.cos_sq_add_sin_sq θ
    fin_cases i
    · change Real.cos θ * (Real.cos θ * y 0 - Real.sin θ * y 1) +
        Real.sin θ * (Real.sin θ * y 0 + Real.cos θ * y 1) = y 0
      calc Real.cos θ * (Real.cos θ * y 0 - Real.sin θ * y 1) +
            Real.sin θ * (Real.sin θ * y 0 + Real.cos θ * y 1)
          = (Real.cos θ ^ 2 + Real.sin θ ^ 2) * y 0 := by ring
        _ = y 0 := by rw [hcs, one_mul]
    · change -Real.sin θ * (Real.cos θ * y 0 - Real.sin θ * y 1) +
        Real.cos θ * (Real.sin θ * y 0 + Real.cos θ * y 1) = y 1
      calc -Real.sin θ * (Real.cos θ * y 0 - Real.sin θ * y 1) +
            Real.cos θ * (Real.sin θ * y 0 + Real.cos θ * y 1)
          = (Real.cos θ ^ 2 + Real.sin θ ^ 2) * y 1 := by ring
        _ = y 1 := by rw [hcs, one_mul]

private theorem det_rotInvLinearEquiv_symm (θ : ℝ) :
    LinearMap.det ((rotInvLinearEquiv θ).symm : (Fin 2 → ℝ) →ₗ[ℝ] (Fin 2 → ℝ)) = 1 := by
  let b := Pi.basisFun ℝ (Fin 2)
  rw [← LinearMap.det_toMatrix b, Matrix.det_fin_two]
  have h00 : LinearMap.toMatrix b b ((rotInvLinearEquiv θ).symm : (Fin 2 → ℝ) →ₗ[ℝ] (Fin 2 → ℝ)) 0 0 =
      Real.cos θ := by
    simp [b, rotInvLinearEquiv]
  have h01 : LinearMap.toMatrix b b ((rotInvLinearEquiv θ).symm : (Fin 2 → ℝ) →ₗ[ℝ] (Fin 2 → ℝ)) 0 1 =
      -Real.sin θ := by
    simp [b, rotInvLinearEquiv]
  have h10 : LinearMap.toMatrix b b ((rotInvLinearEquiv θ).symm : (Fin 2 → ℝ) →ₗ[ℝ] (Fin 2 → ℝ)) 1 0 =
      Real.sin θ := by
    simp [b, rotInvLinearEquiv]
  have h11 : LinearMap.toMatrix b b ((rotInvLinearEquiv θ).symm : (Fin 2 → ℝ) →ₗ[ℝ] (Fin 2 → ℝ)) 1 1 =
      Real.cos θ := by
    simp [b, rotInvLinearEquiv]
  rw [h00, h01, h10, h11]
  have hcs := Real.cos_sq_add_sin_sq θ
  nlinarith

/-- Every rotated open unit square has 2D Lebesgue measure `1`. -/
theorem UnitSquare.volume_openRegion (q : UnitSquare) :
    MeasureTheory.volume q.openRegion = 1 := by
  let S : Set (Fin 2 → ℝ) := Set.pi Set.univ fun _ : Fin 2 => Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)
  have hpre : q.openRegion =
      (fun x : Fin 2 → ℝ => x + (-q.center)) ⁻¹' ((rotInvLinearEquiv q.angle) ⁻¹' S) := by
    ext x
    simp only [UnitSquare.openRegion, Set.mem_ofPred_eq, Set.mem_preimage, Set.mem_univ_pi,
      Set.mem_Ioo, abs_lt, S, rotInvLinearEquiv, LinearEquiv.coe_mk, LinearMap.coe_mk,
      AddHom.coe_mk, ← sub_eq_add_neg]
    constructor
    · intro h i
      fin_cases i
      · simpa using h.1
      · simpa using h.2
    · intro h
      exact ⟨by simpa using h 0, by simpa using h 1⟩
  rw [hpre, MeasureTheory.measure_preimage_add_right,
    MeasureTheory.Measure.addHaar_preimage_linearEquiv, det_rotInvLinearEquiv_symm]
  simp only [abs_one, ENNReal.ofReal_one, one_mul, S, Real.volume_pi_Ioo]
  norm_num [Fin.prod_univ_two]

/-- The wasted area of any valid packing is nonnegative (for all `L : ℝ`). -/
theorem wastedArea_nonneg {L : ℝ} (P : Packing L) : 0 ≤ wastedArea P := by
  unfold wastedArea
  by_cases hL : L < 0
  · have hemp : P.squares = ∅ := by
      rw [Finset.eq_empty_iff_forall_notMem]
      intro q hq
      have hbox := P.inBox q hq q.center q.center_mem_openRegion
      linarith
    rw [hemp, Finset.card_empty, Nat.cast_zero, sub_zero]
    positivity
  · push Not at hL
    have hsub : (⋃ q ∈ P.squares, q.openRegion) ⊆
        Set.Icc (0 : Fin 2 → ℝ) (fun _ => L) := by
      intro x hx
      simp only [Set.mem_iUnion, exists_prop] at hx
      rcases hx with ⟨q, hq, hxq⟩
      have hbox := P.inBox q hq x hxq
      refine ⟨fun i => ?_, fun i => ?_⟩
      · fin_cases i <;> [exact hbox.1; exact hbox.2.2.1]
      · fin_cases i <;> [exact hbox.2.1; exact hbox.2.2.2]
    have hvol_union : MeasureTheory.volume (⋃ q ∈ P.squares, q.openRegion) =
        (P.squares.card : ENNReal) := by
      rw [MeasureTheory.measure_biUnion_finset P.pairwiseDisjoint
        (fun q _ => q.isOpen_openRegion.measurableSet)]
      simp [UnitSquare.volume_openRegion]
    have hvol_box : MeasureTheory.volume (Set.Icc (0 : Fin 2 → ℝ) (fun _ => L)) =
        ENNReal.ofReal (L ^ 2) := by
      rw [Real.volume_Icc_pi]
      simp only [Pi.zero_apply, sub_zero, Fin.prod_univ_two, ← ENNReal.ofReal_mul hL, sq]
    have hle : (P.squares.card : ENNReal) ≤ ENNReal.ofReal (L ^ 2) := by
      rw [← hvol_union, ← hvol_box]
      exact MeasureTheory.measure_mono hsub
    have hle_real : (P.squares.card : ℝ) ≤ L ^ 2 := by
      have h1 := ENNReal.toReal_mono ENNReal.ofReal_ne_top hle
      simpa [ENNReal.toReal_ofReal (sq_nonneg L)] using h1
    linarith

/-! ## Empty Packing, `minWastedArea` Bounds, and Axis-Aligned Grid Packings -/

/-- The empty packing inside `[0, L]²`. -/
def Packing.empty (L : ℝ) : Packing L where
  squares := ∅
  inBox _ hq := absurd hq (Finset.notMem_empty _)
  pairwiseDisjoint := by simp

@[simp]
theorem wastedArea_empty (L : ℝ) : wastedArea (Packing.empty L) = L ^ 2 := by
  simp [wastedArea, Packing.empty]

theorem minWastedArea_le {L : ℝ} (P : Packing L) : minWastedArea L ≤ wastedArea P := by
  unfold minWastedArea
  refine csInf_le ?_ ⟨P, rfl⟩
  refine ⟨0, ?_⟩
  rintro _ ⟨Q, rfl⟩
  exact wastedArea_nonneg Q

theorem minWastedArea_nonneg (L : ℝ) : 0 ≤ minWastedArea L := by
  unfold minWastedArea
  refine le_csInf ⟨wastedArea (Packing.empty L), ⟨Packing.empty L, rfl⟩⟩ ?_
  rintro _ ⟨Q, rfl⟩
  exact wastedArea_nonneg Q

/-- Axis-aligned `n × n` grid packing of `[0, L]²` for any `n ≤ L`. -/
noncomputable def axisAlignedGridPacking (n : ℕ) {L : ℝ} (hL : (n : ℝ) ≤ L) : Packing L :=
  let mkSq : Fin n × Fin n → UnitSquare := fun p =>
    { center := ![((p.1.val : ℝ) + 1 / 2), ((p.2.val : ℝ) + 1 / 2)], angle := 0 }
  have hinj : Function.Injective mkSq := fun p₁ p₂ h => by
    have hc := congrArg UnitSquare.center h
    have h0 := congrFun hc 0
    have h1 := congrFun hc 1
    simp only [mkSq, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one] at h0 h1
    have hv1 : p₁.1.val = p₂.1.val := by exact_mod_cast (by linarith : (p₁.1.val : ℝ) = (p₂.1.val : ℝ))
    have hv2 : p₁.2.val = p₂.2.val := by exact_mod_cast (by linarith : (p₁.2.val : ℝ) = (p₂.2.val : ℝ))
    exact Prod.ext (Fin.ext hv1) (Fin.ext hv2)
  { squares := Finset.univ.map ⟨mkSq, hinj⟩
    inBox := fun q hq x hx => by
      rcases Finset.mem_map.mp hq with ⟨p, _, rfl⟩
      simp only [Function.Embedding.coeFn_mk, UnitSquare.openRegion, Set.mem_ofPred_eq,
        Real.cos_zero, Real.sin_zero, one_mul, zero_mul, neg_zero, add_zero, zero_add, abs_lt,
        mkSq, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one] at hx
      have hp1 : (p.1.val : ℝ) + 1 ≤ (n : ℝ) := by exact_mod_cast p.1.isLt
      have hp2 : (p.2.val : ℝ) + 1 ≤ (n : ℝ) := by exact_mod_cast p.2.isLt
      have hnn1 : (0 : ℝ) ≤ (p.1.val : ℝ) := Nat.cast_nonneg _
      have hnn2 : (0 : ℝ) ≤ (p.2.val : ℝ) := Nat.cast_nonneg _
      exact ⟨by linarith [hx.1.1], by linarith [hx.1.2],
        by linarith [hx.2.1], by linarith [hx.2.2]⟩
    pairwiseDisjoint := fun q₁ hq₁ q₂ hq₂ hne => by
      rcases Finset.mem_map.mp (Finset.mem_coe.mp hq₁) with ⟨p₁, _, rfl⟩
      rcases Finset.mem_map.mp (Finset.mem_coe.mp hq₂) with ⟨p₂, _, rfl⟩
      have hpne : p₁ ≠ p₂ := fun h => hne (congrArg (fun p => (⟨mkSq, hinj⟩ : Fin n × Fin n ↪ UnitSquare) p) h)
      rw [Function.onFun, Set.disjoint_left]
      intro x hx₁ hx₂
      simp only [Function.Embedding.coeFn_mk, UnitSquare.openRegion, Set.mem_ofPred_eq,
        Real.cos_zero, Real.sin_zero, one_mul, zero_mul, neg_zero, add_zero, zero_add, abs_lt,
        mkSq, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one] at hx₁ hx₂
      by_cases h1 : p₁.1 = p₂.1
      · have h2 : p₁.2.val ≠ p₂.2.val := fun hv => hpne (Prod.ext h1 (Fin.ext hv))
        rcases lt_or_gt_of_ne h2 with hlt | hgt
        · have : (p₁.2.val : ℝ) + 1 ≤ (p₂.2.val : ℝ) := by exact_mod_cast hlt
          linarith [hx₁.2.2, hx₂.2.1]
        · have : (p₂.2.val : ℝ) + 1 ≤ (p₁.2.val : ℝ) := by exact_mod_cast hgt
          linarith [hx₁.2.1, hx₂.2.2]
      · have h1v : p₁.1.val ≠ p₂.1.val := fun hv => h1 (Fin.ext hv)
        rcases lt_or_gt_of_ne h1v with hlt | hgt
        · have : (p₁.1.val : ℝ) + 1 ≤ (p₂.1.val : ℝ) := by exact_mod_cast hlt
          linarith [hx₁.1.2, hx₂.1.1]
        · have : (p₂.1.val : ℝ) + 1 ≤ (p₁.1.val : ℝ) := by exact_mod_cast hgt
          linarith [hx₁.1.1, hx₂.1.2] }

theorem axisAlignedGridPacking_card (n : ℕ) {L : ℝ} (hL : (n : ℝ) ≤ L) :
    (axisAlignedGridPacking n hL).squares.card = n ^ 2 := by
  simp [axisAlignedGridPacking, sq]

theorem wastedArea_axisAlignedGridPacking (n : ℕ) {L : ℝ} (hL : (n : ℝ) ≤ L) :
    wastedArea (axisAlignedGridPacking n hL) = L ^ 2 - (n : ℝ) ^ 2 := by
  unfold wastedArea
  rw [axisAlignedGridPacking_card n hL]
  push_cast
  rfl

/-! ## Rotated Packing Example -/

/-- Explicit unit square centered at `(7/8, 7/8)` rotated by the Pythagorean `(12/13, 5/13)` angle. -/
noncomputable def rotatedUnitSquare : UnitSquare where
  center := ![7 / 8, 7 / 8]
  angle := Real.arccos (12 / 13)

theorem rotatedUnitSquare_cos : Real.cos rotatedUnitSquare.angle = 12 / 13 :=
  Real.cos_arccos (by norm_num) (by norm_num)

theorem rotatedUnitSquare_sin : Real.sin rotatedUnitSquare.angle = 5 / 13 := by
  change Real.sin (Real.arccos (12 / 13)) = 5 / 13
  rw [Real.sin_arccos]
  have h : (1 : ℝ) - (12 / 13 : ℝ) ^ 2 = (5 / 13 : ℝ) ^ 2 := by norm_num
  rw [h, Real.sqrt_sq (by norm_num)]

theorem rotatedUnitSquare_angle_ne_zero : rotatedUnitSquare.angle ≠ 0 := by
  intro h
  have hcos := rotatedUnitSquare_cos
  rw [h, Real.cos_zero] at hcos
  norm_num at hcos

/-- A rotated single-square packing inside `[0, 2 - 1/4]²` with rotation `(12/13, 5/13)`. -/
noncomputable def rotatedUnitSquarePacking : Packing ((2 : ℕ) - (1 / 4 : ℝ)) where
  squares := {rotatedUnitSquare}
  inBox q hq x hx := by
    rw [Finset.mem_singleton.mp hq] at hx
    simp only [UnitSquare.openRegion, Set.mem_ofPred_eq, abs_lt,
      rotatedUnitSquare_cos, rotatedUnitSquare_sin] at hx
    have hc0 : rotatedUnitSquare.center 0 = 7 / 8 := rfl
    have hc1 : rotatedUnitSquare.center 1 = 7 / 8 := rfl
    rw [hc0, hc1] at hx
    set u : ℝ := (12 / 13 : ℝ) * (x 0 - 7 / 8) + (5 / 13 : ℝ) * (x 1 - 7 / 8)
    set v : ℝ := -(5 / 13 : ℝ) * (x 0 - 7 / 8) + (12 / 13 : ℝ) * (x 1 - 7 / 8)
    have hx0 : x 0 = 7 / 8 + (12 / 13 : ℝ) * u - (5 / 13 : ℝ) * v := by
      dsimp only [u, v]; ring
    have hx1 : x 1 = 7 / 8 + (5 / 13 : ℝ) * u + (12 / 13 : ℝ) * v := by
      dsimp only [u, v]; ring
    push_cast
    exact ⟨by linarith [hx.1.1, hx.2.2], by linarith [hx.1.2, hx.2.1],
      by linarith [hx.1.1, hx.2.1], by linarith [hx.1.2, hx.2.2]⟩
  pairwiseDisjoint := by simp

theorem rotatedUnitSquarePacking_props :
    rotatedUnitSquarePacking.squares.card = 1 ∧
    (∀ q ∈ rotatedUnitSquarePacking.squares,
      q.angle ≠ 0 ∧ Real.cos q.angle = 12 / 13 ∧ Real.sin q.angle = 5 / 13) ∧
    wastedArea rotatedUnitSquarePacking = 33 / 16 := by
  refine ⟨by simp [rotatedUnitSquarePacking], fun q hq => ?_, ?_⟩
  · rw [Finset.mem_singleton.mp hq]
    exact ⟨rotatedUnitSquare_angle_ne_zero, rotatedUnitSquare_cos, rotatedUnitSquare_sin⟩
  · unfold wastedArea rotatedUnitSquarePacking
    norm_num

end SquarePacking
