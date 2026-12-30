module

public import SquarePacking.Geometry.ExteriorGrid
public import SquarePacking.Geometry.ContactChain
import Mathlib.Topology.Order.LiminfLimsup

/-! # Minimum side length, integer deficiency, and the left limit of waste

The largest count feasible strictly below an integer is already feasible at
some smaller side. The packing count is therefore constant just to the left
of that integer. Compactness of finite packings identifies the minimum side
length with an attained minimum, including for the empty packing.
-/

@[expose] public section
noncomputable section

open Set Filter Function
open scoped Topology

namespace SquarePacking

def Packing.enlarge {ι : Type*} {a b A B : ℝ} (P : Packing ι a b) (ha : a ≤ A) (hb : b ≤ B) :
    Packing ι A B where
  tile := P.tile
  disjoint := P.disjoint
  contained i := (P.contained i).trans (prod_mono (Icc_subset_Icc le_rfl ha)
    (Icc_subset_Icc le_rfl hb))

theorem nonempty_packing_iff {n : ℕ} {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) :
    Nonempty (Packing (Fin n) a b) ↔ n ≤ packingNumber a b := by
  constructor
  · rintro ⟨P⟩
    simpa using P.card_le_packingNumber ha hb
  · intro h
    obtain ⟨P⟩ := packingNumber_attained a b
    exact ⟨P.firstTiles h⟩

theorem packingNumber_mono {a b A B : ℝ} (hA : 0 ≤ A) (hB : 0 ≤ B) (ha : a ≤ A) (hb : b ≤ B) :
    packingNumber a b ≤ packingNumber A B := by
  obtain ⟨P⟩ := packingNumber_attained a b
  exact (nonempty_packing_iff hA hB).mp ⟨P.enlarge ha hb⟩

/-- The full integer grid inside an integer rectangle. -/
def integerGrid (a b : ℕ) : Packing (Fin a × Fin b) a b where
  tile i := gridSquare (i.1.val, i.2.val)
  contained i := by
    rw [gridSquare_closed]
    apply Set.prod_mono <;> apply Icc_subset_Icc
    · positivity
    · change ((i.1.val : ℤ) : ℝ) + 1 ≤ (a : ℝ)
      exact_mod_cast (show i.1.val + 1 ≤ a from i.1.isLt)
    · positivity
    · change ((i.2.val : ℤ) : ℝ) + 1 ≤ (b : ℝ)
      exact_mod_cast (show i.2.val + 1 ≤ b from i.2.isLt)
  disjoint i j h := gridSquare_disjoint (by
    intro he
    apply h
    refine Prod.ext (Fin.ext ?_) (Fin.ext ?_)
    · exact_mod_cast (show (i.1.val : ℤ) = j.1.val from congrArg Prod.fst he)
    · exact_mod_cast (show (i.2.val : ℤ) = j.2.val from congrArg Prod.snd he))

@[simp] theorem packingNumber_integer_rect (a b : ℕ) : packingNumber a b = a * b := by
  obtain ⟨P⟩ := packingNumber_attained a b
  apply le_antisymm
  · exact_mod_cast (by simpa using P.card_le_area (by positivity) (by positivity) :
      (packingNumber a b : ℝ) ≤ (a : ℝ) * b)
  · simpa using (integerGrid a b).card_le_packingNumber (by positivity) (by positivity)

@[simp] theorem minimumWaste_integer (k : ℕ) : minimumWaste k = 0 := by
  simp [minimumWaste]

/-- The side lengths of square containers that can hold `n` unit squares. -/
def feasibleSides (n : ℕ) : Set ℝ := {x | 0 ≤ x ∧ Nonempty (Packing (Fin n) x x)}

/-- The minimum side length of a square containing `n` unit squares. -/
def minimumSide (n : ℕ) : ℝ := sInf (feasibleSides n)

private theorem feasibleSides_nonempty (n : ℕ) : (feasibleSides n).Nonempty := by
  refine ⟨n, Nat.cast_nonneg _, (nonempty_packing_iff (by positivity) (by positivity)).mpr ?_⟩
  simpa using Nat.le_mul_self n

private theorem feasibleSides_bddBelow (n : ℕ) : BddBelow (feasibleSides n) :=
  ⟨0, fun _ hx => hx.1⟩

/-- For a convergent sequence of sides, pass to a common subsequence
of all tile parameters. This also lets extra closed constraints on the
tiles pass to the limit. -/
theorem Packing.subseq_limit {n : ℕ} {x : ℕ → ℝ} {s : ℝ}
    (P : ∀ j, Packing (Fin n) (x j) (x j)) (hs : Tendsto x atTop (𝓝 s)) :
    ∃ (Q : Packing (Fin n) s s) (φ : ℕ → ℕ), StrictMono φ ∧
      ∀ i, Tendsto (fun j => ((P (φ j)).tile i).parameters) atTop (𝓝 (Q.tile i).parameters) := by
  obtain ⟨R, hR⟩ := hs.bddAbove_range
  let tile (j : ℕ) := (P j).tile
  have hcent (j : ℕ) (i : Fin n) : (tile j i).center ∈ disk 0 (2 * R + 1) := by
    let z := (tile j i).center
    have hz : z ∈ rect (x j) (x j) := (P j).contained i
      ((tile j i).openTile_subset_closedTile (tile j i).center_mem_openTile)
    change dist (Complex.measurableEquivRealProd.symm z) 0 < 2 * R + 1
    rw [dist_zero_right]
    apply (Complex.norm_le_abs_re_add_abs_im _).trans_lt
    change |z.1| + |z.2| < 2 * R + 1
    rw [abs_of_nonneg hz.1.1, abs_of_nonneg hz.2.1]
    linarith [hz.1.2, hz.2.2, hR (mem_range_self j)]
  obtain ⟨Q, φ, hφ, hQ⟩ := exists_subseq_tile_parameters tile _ _ hcent
  have hlim := hs.comp hφ.tendsto_atTop
  refine ⟨⟨Q, fun i => ?_, disjoint_openTile_of_tendsto hQ (fun j => (P (φ j)).disjoint)⟩,
    φ, hφ, hQ⟩
  rw [← (Q i).closure_openTile]
  apply closure_minimal _ (isClosed_Icc.prod isClosed_Icc)
  intro p hp
  have hrect : ∀ᶠ j in atTop, p ∈ rect (x (φ j)) (x (φ j)) :=
    (UnitSquare.eventually_inside_openTile (hQ i) hp).mono fun j hj =>
      (P (φ j)).contained i ((tile (φ j) i).openTile_subset_closedTile hj)
  obtain ⟨_, h⟩ := hrect.exists
  exact ⟨⟨h.1.1, ge_of_tendsto hlim (hrect.mono fun _ h => h.1.2)⟩,
    ⟨h.2.1, ge_of_tendsto hlim (hrect.mono fun _ h => h.2.2)⟩⟩

theorem isClosed_feasibleSides (n : ℕ) : IsClosed (feasibleSides n) := by
  apply IsSeqClosed.isClosed
  intro x s hx hs
  obtain ⟨Q, _⟩ := Packing.subseq_limit (fun j => Classical.choice (hx j).2) hs
  exact ⟨ge_of_tendsto' hs (fun j => (hx j).1), ⟨Q⟩⟩

theorem minimumSide_attained (n : ℕ) : minimumSide n ∈ feasibleSides n :=
  (isClosed_feasibleSides n).csInf_mem (feasibleSides_nonempty n) (feasibleSides_bddBelow n)

theorem minimumSide_le_iff {n : ℕ} {x : ℝ} : minimumSide n ≤ x ↔ x ∈ feasibleSides n := by
  constructor
  · intro h
    obtain ⟨hs, ⟨P⟩⟩ := minimumSide_attained n
    exact ⟨hs.trans h, ⟨P.enlarge h h⟩⟩
  · exact csInf_le (feasibleSides_bddBelow n)

theorem minimumSide_mono : Monotone minimumSide := by
  intro n m h
  obtain ⟨hs, ⟨P⟩⟩ := minimumSide_attained m
  exact minimumSide_le_iff.mpr ⟨hs, ⟨P.firstTiles h⟩⟩

@[simp] theorem minimumSide_sq (k : ℕ) : minimumSide (k ^ 2) = k := by
  apply le_antisymm
  · apply minimumSide_le_iff.mpr
    exact ⟨Nat.cast_nonneg _, (nonempty_packing_iff (by positivity) (by positivity)).mpr
      (by simp [pow_two])⟩
  · obtain ⟨hs, ⟨P⟩⟩ := minimumSide_attained (k ^ 2)
    apply (sq_le_sq₀ (Nat.cast_nonneg k) hs).mp
    simpa [pow_two] using P.card_le_area hs hs

@[simp] theorem minimumSide_zero : minimumSide 0 = 0 := by simpa using minimumSide_sq 0

/-- Largest count that fits in a square of some side strictly smaller than $k$. -/
def strictPackingNumber (k : ℕ) : ℕ := by
  classical
  exact Nat.findGreatest (fun n => minimumSide n < k) (k ^ 2)

/-- For positive `k`, the fewest tiles to remove from a `k × k` grid so the rest
can fit in a strictly smaller square. -/
def packingDeficiency (k : ℕ) : ℕ := k ^ 2 - strictPackingNumber k

/-- The largest number of tiles that can be removed from a `k × k` grid while
every packing of the remaining tiles still needs side length at least `k`. -/
def cStar (k : ℕ) : ℕ := by
  classical
  exact Nat.findGreatest (fun c => minimumSide (k ^ 2 - c) = k) (k ^ 2)

theorem strictPackingNumber_le_sq (k : ℕ) : strictPackingNumber k ≤ k ^ 2 := Nat.findGreatest_le _

/-- The deficiency as a difference of real areas. -/
theorem packingDeficiency_real (k : ℕ) :
    (packingDeficiency k : ℝ) = (k : ℝ) ^ 2 - strictPackingNumber k := by
  rw [packingDeficiency, Nat.cast_sub (strictPackingNumber_le_sq k), Nat.cast_pow]

theorem minimumSide_strictPackingNumber {k : ℕ} (hk : 0 < k) :
    minimumSide (strictPackingNumber k) < k :=
  Nat.findGreatest_spec (P := fun n => minimumSide n < k) (Nat.zero_le _) (by simpa using hk)

theorem minimumSide_eq_integer_iff {k n : ℕ} (hk : 0 < k) (hn : n ≤ k ^ 2) :
    minimumSide n = k ↔ strictPackingNumber k < n := by
  have hle := (minimumSide_mono hn).trans_eq (minimumSide_sq k)
  constructor
  · intro he
    by_contra! h
    exact ((minimumSide_mono h).trans_lt (minimumSide_strictPackingNumber hk)).ne he
  · intro h
    apply le_antisymm hle
    by_contra! hlt
    exact h.not_ge (Nat.le_findGreatest (P := fun n => minimumSide n < k) hn hlt)

theorem packingDeficiency_eq_cStar_add_one {k : ℕ} (hk : 0 < k) :
    packingDeficiency k = cStar k + 1 := by
  have hstrict := (minimumSide_eq_integer_iff hk (n := k ^ 2) le_rfl).mp (minimumSide_sq k)
  have hc : minimumSide (k ^ 2 - cStar k) = k := Nat.findGreatest_spec
    (P := fun c => minimumSide (k ^ 2 - c) = k) (Nat.zero_le _) (by simp)
  have h₁ := (minimumSide_eq_integer_iff hk (Nat.sub_le ..)).mp hc
  have h₂ : k ^ 2 - (strictPackingNumber k + 1) ≤ cStar k := by
    apply Nat.le_findGreatest (P := fun c => minimumSide (k ^ 2 - c) = k) (Nat.sub_le ..)
    exact (minimumSide_eq_integer_iff hk (Nat.sub_le ..)).mpr (by omega)
  unfold packingDeficiency
  omega

/-- The first deletion count that permits compression is one above the threshold. -/
theorem sq_sub_strictPackingNumber {k : ℕ} (hk : 0 < k) :
    (k : ℝ) ^ 2 - strictPackingNumber k = (cStar k : ℝ) + 1 := by
  rw [← packingDeficiency_real, packingDeficiency_eq_cStar_add_one hk, Nat.cast_add, Nat.cast_one]

private theorem packingNumber_le_strict {k : ℕ} {x : ℝ} (hx : 0 ≤ x) (hxk : x < k) :
    packingNumber x x ≤ strictPackingNumber k := by
  have hsize := packingNumber_mono (Nat.cast_nonneg k) (Nat.cast_nonneg k) hxk.le hxk.le
  rw [packingNumber_integer_rect, ← pow_two] at hsize
  exact Nat.le_findGreatest (P := fun n => minimumSide n < k) hsize
    ((minimumSide_le_iff.mpr ⟨hx, packingNumber_attained x x⟩).trans_lt hxk)

/-- A packing in a square of side strictly below an integer is counted by the strict maximum. -/
theorem Packing.card_le_strictPackingNumber {ι : Type*} [Fintype ι] {k : ℕ} {x : ℝ}
    (P : Packing ι x x) (hx : 0 ≤ x) (hxk : x < k) :
    Fintype.card ι ≤ strictPackingNumber k :=
  (P.card_le_packingNumber hx hx).trans (packingNumber_le_strict hx hxk)

theorem packingNumber_left_plateau {k : ℕ} {x : ℝ}
    (hl : minimumSide (strictPackingNumber k) ≤ x) (hu : x < k) :
    packingNumber x x = strictPackingNumber k := by
  obtain ⟨hx, hP⟩ := minimumSide_le_iff.mp hl
  exact le_antisymm (packingNumber_le_strict hx hu) ((nonempty_packing_iff hx hx).mp hP)

/-- The left limit of the optimal waste at an integer equals its strict-compression deficiency. -/
theorem tendsto_minimumWaste_left {k : ℕ} (hk : 0 < k) :
    Tendsto minimumWaste (𝓝[<] (k : ℝ)) (𝓝 (packingDeficiency k : ℝ)) := by
  rw [packingDeficiency_real, pow_two]
  have hc : Continuous (fun x : ℝ => x * x - (strictPackingNumber k : ℝ)) := by fun_prop
  have h := hc.continuousWithinAt (s := Iio (k : ℝ)) (x := (k : ℝ))
  apply h.tendsto.congr'
  filter_upwards [Ioo_mem_nhdsLT (minimumSide_strictPackingNumber hk)] with x hx
  simp only [minimumWaste, packingNumber_left_plateau hx.1.le hx.2]

end SquarePacking
