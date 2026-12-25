import SqPack.O1.WholeRectangle22

/-!
# An integer table as a measure, and all its properties but one

`WholeRectangle22` asks for one measure a width with the properties of `StripTable w 22`.  Outside Lean these measures are tables of
whole numbers.  Here such a table is a definition (`Grid`, `Grid.measure`), and everything `StripTable` asks of it except the cover
condition follows from comparisons of whole numbers that the kernel evaluates:

* `Grid.mass_apply` : the mass of a set is the sum of (density) x (length or area inside the set);
* `Grid.onRails` : no mass on slanted lines and on vertical lines off the sixtieths;
* `Grid.period` : equal rows of numbers give `UnitPeriod`;
* `Grid.measure_le` : the mass of a set, bounded by a sum of whole numbers;
* `Grid.strip_of_cover` : if `T.ok D` evaluates to `true`, then `IsRectCover ![w, B] T.measure` alone gives `StripTable w 22 T.measure`;
* `quarter` : a table given by its lower left quarter; the two mirror symmetries hold by definition.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

/-! ### The table -/

/-- Densities on the rectangle `[0, w] × [0, B]`, in units of `10^-7`: `v i j` per unit of length on `x = i/10`,
`j/10 ≤ y < (j+1)/10`; `h i j` per unit of length on `y = j/10`, `i/10 ≤ x < (i+1)/10`; `c i j` per unit of area on the unit cell with
the corner `(i, j)`. -/
structure Grid where
  w : ℕ
  B : ℕ
  v : ℕ → ℕ → ℕ
  h : ℕ → ℕ → ℕ
  c : ℕ → ℕ → ℕ

/-- The tenth piece number `k` of an axis. -/
def tenth (k : ℕ) : Set ℝ := Ico ((k:ℝ)/10) (((k:ℝ)+1)/10)

/-- The unit cell with the corner `(i, j)`. -/
def unitCell (i j : ℕ) : Set Plane := {p | ((i:ℝ) ≤ p 0 ∧ p 0 < (i:ℝ)+1) ∧ ((j:ℝ) ≤ p 1 ∧ p 1 < (j:ℝ)+1)}

def Grid.upright (T : Grid) : Measure Plane :=
  ∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B),
    ((T.v i j : ℕ) : ENNReal) • ((volume : Measure ℝ).restrict (tenth j)).map (fun y : ℝ => (![(i:ℝ)/10, y] : Plane))

def Grid.level (T : Grid) : Measure Plane :=
  ∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1),
    ((T.h i j : ℕ) : ENNReal) • ((volume : Measure ℝ).restrict (tenth i)).map (fun x : ℝ => (![x, (j:ℝ)/10] : Plane))

def Grid.inner (T : Grid) : Measure Plane :=
  ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) • (volume : Measure Plane).restrict (unitCell i j)

/-- The table in units of `10^-7`. -/
def Grid.mass (T : Grid) : Measure Plane := T.upright + T.level + T.inner

/-- The table as a measure on the plane. -/
def Grid.measure (T : Grid) : Measure Plane := ((10000000 : ℕ) : ENNReal)⁻¹ • T.mass

/-! ### The mass of a set -/

/-- What a set cuts from the line `x = i/10`. -/
def colOf (S : Set Plane) (i : ℕ) : Set ℝ := {y : ℝ | (![(i:ℝ)/10, y] : Plane) ∈ S}

/-- What a set cuts from the line `y = j/10`. -/
def rowOf (S : Set Plane) (j : ℕ) : Set ℝ := {x : ℝ | (![x, (j:ℝ)/10] : Plane) ∈ S}

theorem measurable_unitCell (i j : ℕ) : MeasurableSet (unitCell i j) := by
  have m0 : Measurable fun p : Plane => p 0 := measurable_pi_apply 0
  have m1 : Measurable fun p : Plane => p 1 := measurable_pi_apply 1
  exact ((measurableSet_le measurable_const m0).inter (measurableSet_lt m0 measurable_const)).inter
    ((measurableSet_le measurable_const m1).inter (measurableSet_lt m1 measurable_const))

theorem Grid.upright_apply (T : Grid) {S : Set Plane} (meas : MeasurableSet S) : T.upright S =
    ∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf S i ∩ tenth j) := by
  unfold Grid.upright
  rw [fin_sum_apply]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [fin_sum_apply]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Measure.smul_apply, smul_eq_mul, Measure.map_apply (lift_measurable _) meas, Measure.restrict_apply (lift_measurable _ meas)]
  rfl

theorem Grid.level_apply (T : Grid) {S : Set Plane} (meas : MeasurableSet S) : T.level S =
    ∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf S j ∩ tenth i) := by
  have flat (j : ℕ) : Measurable (fun x : ℝ => (![x, (j:ℝ)/10] : Plane)) := (Board49.embedding_row _).measurable
  unfold Grid.level
  rw [fin_sum_apply]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [fin_sum_apply]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Measure.smul_apply, smul_eq_mul, Measure.map_apply (flat j) meas, Measure.restrict_apply (flat j meas)]
  rfl

theorem Grid.inner_apply (T : Grid) {S : Set Plane} (meas : MeasurableSet S) : T.inner S =
    ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (S ∩ unitCell i j) := by
  unfold Grid.inner
  rw [fin_sum_apply]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [fin_sum_apply]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [Measure.smul_apply, smul_eq_mul, Measure.restrict_apply meas]

/-- **The price formula**: the mass of a set in units of `10^-7`. -/
theorem Grid.mass_apply (T : Grid) {S : Set Plane} (meas : MeasurableSet S) : T.mass S =
    (∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf S i ∩ tenth j)) +
    (∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf S j ∩ tenth i)) +
    ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (S ∩ unitCell i j) := by
  unfold Grid.mass
  rw [Measure.add_apply, Measure.add_apply, T.upright_apply meas, T.level_apply meas, T.inner_apply meas]

theorem Grid.measure_apply (T : Grid) (S : Set Plane) : T.measure S = ((10000000 : ℕ) : ENNReal)⁻¹ * T.mass S := by
  unfold Grid.measure
  rw [Measure.smul_apply, smul_eq_mul]

/-! ### Rails -/

theorem Grid.measure_slant (T : Grid) {S : Set Plane} (slant : Slant S) : T.measure S = 0 := by
  have col (i j : ℕ) : volume (colOf S i ∩ tenth j) = 0 := by
    have line := slant.col (6*(i:ℤ))
    have place : (((6*(i:ℤ) : ℤ)) : ℝ)/60 = (i:ℝ)/10 := by push_cast; ring
    rw [place] at line
    exact measure_mono_null inter_subset_left line
  have row (i j : ℕ) : volume (rowOf S j ∩ tenth i) = 0 := measure_mono_null inter_subset_left (slant.row _)
  have area (i j : ℕ) : volume (S ∩ unitCell i j) = 0 := measure_mono_null inter_subset_left slant.area
  rw [T.measure_apply, T.mass_apply slant.measurable]
  have one : ∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf S i ∩ tenth j) = 0 :=
    Finset.sum_eq_zero fun i _ => Finset.sum_eq_zero fun j _ => by rw [col, mul_zero]
  have two : ∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf S j ∩ tenth i) = 0 :=
    Finset.sum_eq_zero fun i _ => Finset.sum_eq_zero fun j _ => by rw [row, mul_zero]
  have three : ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (S ∩ unitCell i j) = 0 :=
    Finset.sum_eq_zero fun i _ => Finset.sum_eq_zero fun j _ => by rw [area, mul_zero]
  rw [one, two, three, add_zero, add_zero, mul_zero]

theorem Grid.onRails (T : Grid) : OnRails T.measure := onRails_of_slant fun _ slant => T.measure_slant slant

/-! ### Period one -/

theorem shift_sum {n s a m : ℕ} (v x : ℕ → ENNReal) (zero : ∀ k, ¬ (a + s ≤ k ∧ k < a + m + s) → x k = 0)
    (per : ∀ j, a ≤ j → j < a + m → v j = v (j + s)) (room : a + m + s ≤ n) :
    ∑ j ∈ Finset.range n, v j * x (j + s) = ∑ j ∈ Finset.range n, v j * x j := by
  have left : ∑ j ∈ Finset.Ico a (a+m), v j * x (j+s) = ∑ j ∈ Finset.range n, v j * x (j+s) := by
    refine Finset.sum_subset (fun j mem => ?_) (fun j _ out => ?_)
    · rw [Finset.mem_Ico] at mem
      rw [Finset.mem_range]
      omega
    · rw [Finset.mem_Ico] at out
      rw [zero (j+s) (by omega), mul_zero]
  have right : ∑ k ∈ Finset.Ico (a+s) (a+m+s), v k * x k = ∑ k ∈ Finset.range n, v k * x k := by
    refine Finset.sum_subset (fun k mem => ?_) (fun k _ out => ?_)
    · rw [Finset.mem_Ico] at mem
      rw [Finset.mem_range]
      omega
    · rw [Finset.mem_Ico] at out
      rw [zero k out, mul_zero]
  rw [← left, ← right, ← Finset.sum_Ico_add' (fun k => v k * x k) a (a+m) s]
  refine Finset.sum_congr rfl fun j mem => ?_
  rw [Finset.mem_Ico] at mem
  show v j * x (j+s) = v (j+s) * x (j+s)
  rw [per j mem.1 mem.2]

/-- The numbers repeat with period one between the two ends. -/
structure Grid.Repeats (T : Grid) (D : ℕ) : Prop where
  room : D + 3 ≤ T.B
  v : ∀ i < 10*T.w+1, ∀ j < 20, T.v i (10*D+j) = T.v i (10*D+j+10)
  h : ∀ i < 10*T.w, ∀ j < 19, T.h i (10*D+1+j) = T.h i (10*D+1+j+10)
  c : ∀ i < T.w, ∀ j < 2, T.c i (D+j) = T.c i (D+j+1)

theorem up_eq : up = fun p : Plane => p + (![0, 1] : Plane) := by
  funext p
  have both : ∀ i : Fin 2, up p i = (p + (![0, 1] : Plane)) i := by
    refine Fin.forall_fin_two.mpr ⟨?_, ?_⟩
    · show p 0 = p 0 + 0
      rw [add_zero]
    · rfl
  exact funext both

theorem volume_up (S : Set Plane) : (volume : Measure Plane) (up ⁻¹' S) = volume S := by
  rw [up_eq]
  exact measure_preimage_add_right _ _ _

theorem col_up (S : Set Plane) (i j : ℕ) : volume (colOf (up ⁻¹' S) i ∩ tenth j) = volume (colOf S i ∩ tenth (j+10)) := by
  have same : colOf (up ⁻¹' S) i ∩ tenth j = (fun y : ℝ => y + 1) ⁻¹' (colOf S i ∩ tenth (j+10)) := by
    ext y
    constructor
    · rintro ⟨mem, low, high⟩
      have low' : (j:ℝ)/10 ≤ y := low
      have high' : y < ((j:ℝ)+1)/10 := high
      refine ⟨mem, ?_, ?_⟩
      · show ((j+10 : ℕ) : ℝ)/10 ≤ y + 1
        push_cast; linarith
      · show y + 1 < (((j+10 : ℕ) : ℝ)+1)/10
        push_cast; linarith
    · rintro ⟨mem, low, high⟩
      have low' : ((j+10 : ℕ) : ℝ)/10 ≤ y + 1 := low
      have high' : y + 1 < (((j+10 : ℕ) : ℝ)+1)/10 := high
      push_cast at low' high'
      refine ⟨mem, ?_, ?_⟩
      · show (j:ℝ)/10 ≤ y
        linarith
      · show y < ((j:ℝ)+1)/10
        linarith
  rw [same]
  exact measure_preimage_add_right _ _ _

theorem row_up (S : Set Plane) (j : ℕ) : rowOf (up ⁻¹' S) j = rowOf S (j+10) := by
  ext x
  have place : ((j+10 : ℕ) : ℝ)/10 = (j:ℝ)/10 + 1 := by push_cast; ring
  show (![x, (j:ℝ)/10 + 1] : Plane) ∈ S ↔ (![x, ((j+10 : ℕ) : ℝ)/10] : Plane) ∈ S
  rw [place]

theorem cell_up (S : Set Plane) (i j : ℕ) :
    (volume : Measure Plane) (up ⁻¹' S ∩ unitCell i j) = volume (S ∩ unitCell i (j+1)) := by
  have same : up ⁻¹' S ∩ unitCell i j = up ⁻¹' (S ∩ unitCell i (j+1)) := by
    ext p
    constructor
    · rintro ⟨mem, flat, low, high⟩
      refine ⟨mem, flat, ?_, ?_⟩
      · show ((j+1 : ℕ) : ℝ) ≤ p 1 + 1
        push_cast; linarith
      · show p 1 + 1 < ((j+1 : ℕ) : ℝ) + 1
        push_cast; linarith
    · rintro ⟨mem, flat, low, high⟩
      have low' : ((j+1 : ℕ) : ℝ) ≤ p 1 + 1 := low
      have high' : p 1 + 1 < ((j+1 : ℕ) : ℝ) + 1 := high
      push_cast at low' high'
      exact ⟨mem, flat, by linarith, by linarith⟩
  rw [same, volume_up]

/-- Equal rows of numbers make the measure periodic between the ends. -/
theorem Grid.period (T : Grid) {D : ℕ} (rep : T.Repeats D) : UnitPeriod D T.measure := by
  intro S meas range
  have room := rep.room
  have shifted : MeasurableSet (up ⁻¹' S) := measurable_up meas
  have one : ∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf (up ⁻¹' S) i ∩ tenth j) =
      ∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf S i ∩ tenth j) := by
    refine Finset.sum_congr rfl fun i mem => ?_
    have turn : ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf (up ⁻¹' S) i ∩ tenth j) =
        ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf S i ∩ tenth (j+10)) :=
      Finset.sum_congr rfl fun j _ => by rw [col_up]
    rw [turn]
    refine shift_sum (a := 10*D) (m := 20) (fun j => ((T.v i j : ℕ) : ENNReal)) (fun j => volume (colOf S i ∩ tenth j)) ?_ ?_ (by omega)
    · intro k out
      have empty : colOf S i ∩ tenth k = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun y inside => out ?_
        obtain ⟨mem, low, high⟩ := inside
        have bounds : (D:ℝ) + 1 < y ∧ y < (D:ℝ) + 3 := range _ mem
        have low' : (k:ℝ)/10 ≤ y := low
        have high' : y < ((k:ℝ)+1)/10 := high
        have first : (10*D+10 : ℕ) < k + 1 := by
          have real : ((10*D+10 : ℕ) : ℝ) < ((k+1 : ℕ) : ℝ) := by push_cast; linarith [bounds.1]
          exact_mod_cast real
        have last : k < 10*D+30 := by
          have real : (k:ℝ) < ((10*D+30 : ℕ) : ℝ) := by push_cast; linarith [bounds.2]
          exact_mod_cast real
        omega
      show volume (colOf S i ∩ tenth k) = 0
      rw [empty, measure_empty]
    · intro j low high
      obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le low
      exact congrArg (Nat.cast : ℕ → ENNReal) (rep.v i (Finset.mem_range.mp mem) k (by omega))
  have two : ∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf (up ⁻¹' S) j ∩ tenth i) =
      ∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf S j ∩ tenth i) := by
    refine Finset.sum_congr rfl fun i mem => ?_
    have turn : ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf (up ⁻¹' S) j ∩ tenth i) =
        ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf S (j+10) ∩ tenth i) :=
      Finset.sum_congr rfl fun j _ => by rw [row_up]
    rw [turn]
    refine shift_sum (a := 10*D+1) (m := 19) (fun j => ((T.h i j : ℕ) : ENNReal)) (fun j => volume (rowOf S j ∩ tenth i)) ?_ ?_ (by omega)
    · intro k out
      have empty : rowOf S k ∩ tenth i = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun x inside => out ?_
        have bounds : (D:ℝ) + 1 < (k:ℝ)/10 ∧ (k:ℝ)/10 < (D:ℝ) + 3 := range _ inside.1
        have first : (10*D+10 : ℕ) < k := by
          have real : ((10*D+10 : ℕ) : ℝ) < (k:ℝ) := by push_cast; linarith [bounds.1]
          exact_mod_cast real
        have last : k < 10*D+30 := by
          have real : (k:ℝ) < ((10*D+30 : ℕ) : ℝ) := by push_cast; linarith [bounds.2]
          exact_mod_cast real
        omega
      show volume (rowOf S k ∩ tenth i) = 0
      rw [empty, measure_empty]
    · intro j low high
      obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le low
      exact congrArg (Nat.cast : ℕ → ENNReal) (rep.h i (Finset.mem_range.mp mem) k (by omega))
  have three : ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (up ⁻¹' S ∩ unitCell i j) =
      ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (S ∩ unitCell i j) := by
    refine Finset.sum_congr rfl fun i mem => ?_
    have turn : ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (up ⁻¹' S ∩ unitCell i j) =
        ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (S ∩ unitCell i (j+1)) :=
      Finset.sum_congr rfl fun j _ => by rw [cell_up]
    rw [turn]
    refine shift_sum (a := D) (m := 2) (fun j => ((T.c i j : ℕ) : ENNReal)) (fun j => volume (S ∩ unitCell i j)) ?_ ?_ (by omega)
    · intro k out
      have empty : S ∩ unitCell i k = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun p inside => out ?_
        obtain ⟨mem, -, low, high⟩ := inside
        have bounds : (D:ℝ) + 1 < p 1 ∧ p 1 < (D:ℝ) + 3 := range _ mem
        have first : D + 1 < k + 1 := by
          have real : ((D+1 : ℕ) : ℝ) < ((k+1 : ℕ) : ℝ) := by push_cast; linarith [bounds.1]
          exact_mod_cast real
        have last : k < D+3 := by
          have real : (k:ℝ) < ((D+3 : ℕ) : ℝ) := by push_cast; linarith [bounds.2]
          exact_mod_cast real
        omega
      show volume (S ∩ unitCell i k) = 0
      rw [empty, measure_empty]
    · intro j low high
      obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le low
      exact congrArg (Nat.cast : ℕ → ENNReal) (rep.c i (Finset.mem_range.mp mem) k (by omega))
  rw [T.measure_apply, T.measure_apply, T.mass_apply shifted, T.mass_apply meas, one, two, three]

/-! ### Totals -/

/-- The sum of all numbers with a weight for each height. -/
def Grid.count (T : Grid) (Y L A : ℕ → ℕ) : ℕ :=
  (∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), T.v i j * Y j) +
  (∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), T.h i j * L j) +
  ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, T.c i j * A j

theorem weigh {I J : Finset ℕ} (f : ℕ → ℕ → ℕ) (x : ℕ → ℕ → ENNReal) (Z : ℕ → ℕ) (h : ∀ i j, x i j * 20 ≤ ((Z j : ℕ) : ENNReal)) :
    (∑ i ∈ I, ∑ j ∈ J, ((f i j : ℕ) : ENNReal) * x i j) * 20 ≤ ((∑ i ∈ I, ∑ j ∈ J, f i j * Z j : ℕ) : ENNReal) := by
  rw [Finset.sum_mul, Nat.cast_sum]
  refine Finset.sum_le_sum fun i _ => ?_
  rw [Finset.sum_mul, Nat.cast_sum]
  refine Finset.sum_le_sum fun j _ => ?_
  rw [mul_assoc, Nat.cast_mul]
  exact mul_le_mul_of_nonneg_left (h i j) bot_le

/-- The mass of a set that cuts at most `Y j / 20`, `L j / 20`, `A j / 20` from the pieces and cells at the height `j`. -/
theorem Grid.measure_le (T : Grid) {S : Set Plane} (meas : MeasurableSet S) (Y L A : ℕ → ℕ)
    (hv : ∀ i j, volume (colOf S i ∩ tenth j) * 20 ≤ ((Y j : ℕ) : ENNReal))
    (hh : ∀ i j, volume (rowOf S j ∩ tenth i) * 20 ≤ ((L j : ℕ) : ENNReal))
    (hc : ∀ i j, volume (S ∩ unitCell i j) * 20 ≤ ((A j : ℕ) : ENNReal)) :
    T.measure S * ((200000000 : ℕ) : ENNReal) ≤ ((T.count Y L A : ℕ) : ENNReal) := by
  have raw : T.mass S * 20 ≤ ((T.count Y L A : ℕ) : ENNReal) := by
    rw [T.mass_apply meas, add_mul, add_mul]
    unfold Grid.count
    rw [Nat.cast_add, Nat.cast_add]
    exact add_le_add (add_le_add (weigh T.v (fun i j => volume (colOf S i ∩ tenth j)) Y hv)
      (weigh T.h (fun i j => volume (rowOf S j ∩ tenth i)) L hh)) (weigh T.c (fun i j => volume (S ∩ unitCell i j)) A hc)
  have unit : ((10000000 : ℕ) : ENNReal)⁻¹ * ((10000000 : ℕ) : ENNReal) = 1 :=
    ENNReal.inv_mul_cancel (by norm_num) (ENNReal.natCast_ne_top _)
  have scale : ((200000000 : ℕ) : ENNReal) = ((10000000 : ℕ) : ENNReal) * 20 := by
    have nat : (200000000 : ℕ) = 10000000 * 20 := by norm_num
    rw [nat, Nat.cast_mul]
    norm_num
  have order (u m p q : ENNReal) : u * m * (p * q) = u * p * (m * q) := by ring
  rw [T.measure_apply, scale, order, unit, one_mul]
  exact raw

theorem box_le {S : Set Plane} {a b c d : ℝ} (inside : ∀ p ∈ S, (a ≤ p 0 ∧ p 0 ≤ b) ∧ (c ≤ p 1 ∧ p 1 ≤ d)) :
    (volume : Measure Plane) S ≤ ENNReal.ofReal (b-a) * ENNReal.ofReal (d-c) := by
  have sub : S ⊆ Icc (![a, c] : Plane) (![b, d] : Plane) := by
    intro p mem
    have h := inside p mem
    constructor
    · show ∀ i : Fin 2, (![a, c] : Plane) i ≤ p i
      exact Fin.forall_fin_two.mpr ⟨h.1.1, h.2.1⟩
    · show ∀ i : Fin 2, p i ≤ (![b, d] : Plane) i
      exact Fin.forall_fin_two.mpr ⟨h.1.2, h.2.2⟩
  refine (measure_mono sub).trans_eq ?_
  rw [Real.volume_Icc_pi, Fin.prod_univ_two]
  rfl

/-- A length or an area in twentieths. -/
theorem twentieths {x : ℝ} {n : ℕ} (nonneg : 0 ≤ x) (h : x * 20 = (n:ℝ)) : ENNReal.ofReal x * 20 = ((n : ℕ) : ENNReal) := by
  have twenty : (20 : ENNReal) = ENNReal.ofReal (20 : ℝ) := by norm_num
  rw [twenty, ← ENNReal.ofReal_mul nonneg, h, ENNReal.ofReal_natCast]

theorem tenth_volume_le (U : Set ℝ) (k : ℕ) : volume (U ∩ tenth k) * 20 ≤ ((2 : ℕ) : ENNReal) := by
  have piece : volume (tenth k) = ENNReal.ofReal (1/10) := by
    unfold tenth
    rw [Real.volume_Ico]
    congr 1
    ring
  calc
    volume (U ∩ tenth k) * 20 ≤ volume (tenth k) * 20 := mul_le_mul_of_nonneg_right (measure_mono inter_subset_right) bot_le
    _ = ENNReal.ofReal (1/10) * 20 := by rw [piece]
    _ = ((2 : ℕ) : ENNReal) := twentieths (by norm_num) (by norm_num)

theorem cell_volume_le (S : Set Plane) (i j : ℕ) : (volume : Measure Plane) (S ∩ unitCell i j) * 20 ≤ ((20 : ℕ) : ENNReal) := by
  have bound : (volume : Measure Plane) (S ∩ unitCell i j) ≤ ENNReal.ofReal 1 * ENNReal.ofReal 1 := by
    refine (box_le (a := i) (b := (i:ℝ)+1) (c := j) (d := (j:ℝ)+1) fun p mem => ?_).trans_eq ?_
    · exact ⟨⟨mem.2.1.1, mem.2.1.2.le⟩, mem.2.2.1, mem.2.2.2.le⟩
    · rw [add_sub_cancel_left, add_sub_cancel_left]
  calc
    _ ≤ ENNReal.ofReal 1 * ENNReal.ofReal 1 * 20 := mul_le_mul_of_nonneg_right bound bot_le
    _ = ENNReal.ofReal 1 * 20 := by rw [ENNReal.ofReal_one, one_mul]
    _ = ((20 : ℕ) : ENNReal) := twentieths (by norm_num) (by norm_num)

/-- The pieces of the unit row `D + 1/2 ≤ y < D + 3/2`. -/
def band (D j : ℕ) : ℕ := bif Nat.ble (10*D+5) j && Nat.ble (j+1) (10*D+15) then 2 else 0

/-- Its cells: half of two rows. -/
def half (D j : ℕ) : ℕ := bif Nat.beq j D || Nat.beq j (D+1) then 10 else 0

theorem band_in {D j : ℕ} (low : 10*D+5 ≤ j) (high : j < 10*D+15) : band D j = 2 := by
  unfold band
  rw [Nat.ble_eq_true_of_le low, Nat.ble_eq_true_of_le (show j+1 ≤ 10*D+15 from high)]
  rfl

theorem half_in {D j : ℕ} (mem : j = D ∨ j = D+1) : half D j = 10 := by
  unfold half
  rcases mem with rfl | rfl
  · rw [Nat.beq_refl]; rfl
  · rw [Nat.beq_refl, Bool.or_true]; rfl

/-- The mass of one unit row between the ends. -/
theorem Grid.row_le (T : Grid) (w : ℝ) (D : ℕ) :
    T.measure (rowSet w D) * ((200000000 : ℕ) : ENNReal) ≤ ((T.count (band D) (band D) (half D) : ℕ) : ENNReal) := by
  refine T.measure_le (measurable_rowSet w D) _ _ _ (fun i j => ?_) (fun i j => ?_) (fun i j => ?_)
  · by_cases mem : 10*D+5 ≤ j ∧ j < 10*D+15
    · rw [band_in mem.1 mem.2]
      exact tenth_volume_le _ _
    · have empty : colOf (rowSet w D) i ∩ tenth j = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun y inside => mem ?_
        obtain ⟨⟨-, low, high⟩, first, last⟩ := inside
        have low' : (D:ℝ) + 1/2 ≤ y := low
        have high' : y < (D:ℝ) + 3/2 := high
        have first' : (j:ℝ)/10 ≤ y := first
        have last' : y < ((j:ℝ)+1)/10 := last
        have one : 10*D+5 < j+1 := by
          have real : ((10*D+5 : ℕ) : ℝ) < ((j+1 : ℕ) : ℝ) := by push_cast; linarith
          exact_mod_cast real
        have two : j < 10*D+15 := by
          have real : (j:ℝ) < ((10*D+15 : ℕ) : ℝ) := by push_cast; linarith
          exact_mod_cast real
        omega
      rw [empty, measure_empty, zero_mul]
      exact bot_le
  · by_cases mem : 10*D+5 ≤ j ∧ j < 10*D+15
    · rw [band_in mem.1 mem.2]
      exact tenth_volume_le _ _
    · have empty : rowOf (rowSet w D) j ∩ tenth i = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun x inside => mem ?_
        obtain ⟨⟨-, low, high⟩, -⟩ := inside
        have low' : (D:ℝ) + 1/2 ≤ (j:ℝ)/10 := low
        have high' : (j:ℝ)/10 < (D:ℝ) + 3/2 := high
        have one : 10*D+5 ≤ j := by
          have real : ((10*D+5 : ℕ) : ℝ) ≤ (j:ℝ) := by push_cast; linarith
          exact_mod_cast real
        have two : j < 10*D+15 := by
          have real : (j:ℝ) < ((10*D+15 : ℕ) : ℝ) := by push_cast; linarith
          exact_mod_cast real
        exact ⟨one, two⟩
      rw [empty, measure_empty, zero_mul]
      exact bot_le
  · have halves (c d : ℝ) (size : d - c = 1/2) (inside : ∀ p ∈ rowSet w D ∩ unitCell i j, c ≤ p 1 ∧ p 1 ≤ d) :
        (volume : Measure Plane) (rowSet w D ∩ unitCell i j) * 20 ≤ ((10 : ℕ) : ENNReal) := by
      have bound : (volume : Measure Plane) (rowSet w D ∩ unitCell i j) ≤ ENNReal.ofReal 1 * ENNReal.ofReal (1/2) := by
        refine (box_le (a := i) (b := (i:ℝ)+1) (c := c) (d := d) fun p mem => ?_).trans_eq ?_
        · exact ⟨⟨mem.2.1.1, mem.2.1.2.le⟩, inside p mem⟩
        · rw [add_sub_cancel_left, size]
      calc
        _ ≤ ENNReal.ofReal 1 * ENNReal.ofReal (1/2) * 20 := mul_le_mul_of_nonneg_right bound bot_le
        _ = ENNReal.ofReal (1/2) * 20 := by rw [ENNReal.ofReal_one, one_mul]
        _ = ((10 : ℕ) : ENNReal) := twentieths (by norm_num) (by norm_num)
    by_cases mem : j = D ∨ j = D+1
    · rw [half_in mem]
      rcases mem with same | same
      · refine halves ((D:ℝ)+1/2) ((D:ℝ)+1) (by ring) fun p inside => ⟨inside.1.2.1, ?_⟩
        have top : p 1 < (j:ℝ)+1 := inside.2.2.2
        rw [same] at top
        exact top.le
      · refine halves ((D:ℝ)+1) ((D:ℝ)+3/2) (by ring) fun p inside => ⟨?_, inside.1.2.2.le⟩
        have low : (j:ℝ) ≤ p 1 := inside.2.2.1
        rw [same] at low
        push_cast at low
        exact low
    · have empty : rowSet w D ∩ unitCell i j = ∅ := by
        refine Set.eq_empty_of_forall_notMem fun p inside => mem ?_
        obtain ⟨⟨-, low, high⟩, -, first, last⟩ := inside
        have one : D < j+1 := by
          have real : (D:ℝ) < ((j+1 : ℕ) : ℝ) := by push_cast; linarith
          exact_mod_cast real
        have two : j < D+2 := by
          have real : (j:ℝ) < ((D+2 : ℕ) : ℝ) := by push_cast; linarith
          exact_mod_cast real
        omega
      rw [empty, measure_empty, zero_mul]
      exact bot_le

/-- The mass of the whole reference rectangle. -/
theorem Grid.whole_le (T : Grid) (side : Fin 2 → ℝ) :
    T.measure (rect side) * ((200000000 : ℕ) : ENNReal) ≤ ((T.count (fun _ => 2) (fun _ => 2) (fun _ => 20) : ℕ) : ENNReal) :=
  T.measure_le (rect_measurable side) _ _ _ (fun _ _ => tenth_volume_le _ _) (fun _ _ => tenth_volume_le _ _)
    (fun _ _ => cell_volume_le _ _ _)

/-! ### What the kernel evaluates -/

/-- `f 0 + .. + f (n-1)`. -/
def sumTo : ℕ → (ℕ → ℕ) → ℕ
  | 0, _ => 0
  | n+1, f => Nat.add (sumTo n f) (f n)

theorem sumTo_eq (n : ℕ) (f : ℕ → ℕ) : sumTo n f = ∑ k ∈ Finset.range n, f k := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [Finset.sum_range_succ, ← ih]
    rfl

/-- `Grid.count` as a program. -/
def Grid.total (T : Grid) (Y L A : ℕ → ℕ) : ℕ :=
  Nat.add (Nat.add (sumTo (10*T.w+1) fun i => sumTo (10*T.B) fun j => Nat.mul (T.v i j) (Y j))
    (sumTo (10*T.w) fun i => sumTo (10*T.B+1) fun j => Nat.mul (T.h i j) (L j)))
    (sumTo T.w fun i => sumTo T.B fun j => Nat.mul (T.c i j) (A j))

theorem Grid.total_eq (T : Grid) (Y L A : ℕ → ℕ) : T.total Y L A = T.count Y L A := by
  unfold Grid.total Grid.count
  simp only [sumTo_eq]
  rfl

/-- The numbers repeat, as a program. -/
def Grid.repeats (T : Grid) (D : ℕ) : Bool :=
  Nat.ble (D+3) T.B &&
  (upto (10*T.w+1) (fun i => upto 20 fun j => Nat.beq (T.v i (10*D+j)) (T.v i (10*D+j+10))) &&
  (upto (10*T.w) (fun i => upto 19 fun j => Nat.beq (T.h i (10*D+1+j)) (T.h i (10*D+1+j+10))) &&
   upto T.w (fun i => upto 2 fun j => Nat.beq (T.c i (D+j)) (T.c i (D+j+1)))))

theorem Grid.repeats_sound (T : Grid) {D : ℕ} (ok : T.repeats D = true) : T.Repeats D := by
  unfold Grid.repeats at ok
  obtain ⟨room, rest⟩ := and_split ok
  obtain ⟨one, rest⟩ := and_split rest
  obtain ⟨two, three⟩ := and_split rest
  exact ⟨Nat.le_of_ble_eq_true room,
    fun i hi j hj => Nat.eq_of_beq_eq_true (upto_spec (upto_spec one i hi) j hj),
    fun i hi j hj => Nat.eq_of_beq_eq_true (upto_spec (upto_spec two i hi) j hj),
    fun i hi j hj => Nat.eq_of_beq_eq_true (upto_spec (upto_spec three i hi) j hj)⟩

/-- The comparisons of whole numbers: `N` is the mass of the reference, `R` that of one row, both in units of `1/(2 10^8)`; one row
weighs at most `w`, and the table saves more than 7 at the height 22. -/
def light (w B N R : ℕ) : Bool :=
  Nat.ble B 22 && (Nat.ble R (w*200000000) && Nat.ble (N + (22-B)*R + 1) ((w*22-7)*200000000))

/-- **All that is left of `StripTable` is the cover condition.** -/
theorem Grid.strip_of_cover (T : Grid) {D N R : ℕ} (rep : T.repeats D = true)
    (whole : Nat.beq (T.total (fun _ => 2) (fun _ => 2) (fun _ => 20)) N = true)
    (row : Nat.beq (T.total (band D) (band D) (half D)) R = true) (less : light T.w T.B N R = true)
    (cover : IsRectCover ![(T.w:ℝ), (T.B:ℝ)] T.measure) : StripTable T.w 22 T.measure := by
  have repeats := T.repeats_sound rep
  have wholeN : T.count (fun _ => 2) (fun _ => 2) (fun _ => 20) = N := by rw [← T.total_eq]; exact Nat.eq_of_beq_eq_true whole
  have rowR : T.count (band D) (band D) (half D) = R := by rw [← T.total_eq]; exact Nat.eq_of_beq_eq_true row
  unfold light at less
  obtain ⟨below, rest⟩ := and_split less
  obtain ⟨flat, small⟩ := and_split rest
  have below := Nat.le_of_ble_eq_true below
  have flat := Nat.le_of_ble_eq_true flat
  have small := Nat.le_of_ble_eq_true small
  have m0 := T.whole_le ![(T.w:ℝ), (T.B:ℝ)]
  have m1 := T.row_le (T.w:ℝ) D
  rw [wholeN] at m0
  rw [rowR] at m1
  have pos : ((200000000 : ℕ) : ENNReal) ≠ 0 := by norm_num
  have fin : ((200000000 : ℕ) : ENNReal) ≠ ⊤ := ENNReal.natCast_ne_top _
  refine ⟨D, T.B, repeats.room, below, T.onRails, cover, T.period repeats, ?_, ?_⟩
  · have scaled : T.measure (rowSet T.w D) * ((200000000 : ℕ) : ENNReal) ≤ (T.w : ENNReal) * ((200000000 : ℕ) : ENNReal) := by
      refine m1.trans ?_
      rw [← Nat.cast_mul]
      exact Nat.cast_le.mpr flat
    have back := mul_le_mul_of_nonneg_right scaled (bot_le : (0 : ENNReal) ≤ ((200000000 : ℕ) : ENNReal)⁻¹)
    rwa [ENNReal.mul_inv_cancel_right pos fin, ENNReal.mul_inv_cancel_right pos fin] at back
  · by_contra heavy
    have least := not_lt.mp heavy
    have scaled := mul_le_mul_of_nonneg_right least (bot_le : (0 : ENNReal) ≤ ((200000000 : ℕ) : ENNReal))
    have upper : (T.measure (rect ![(T.w:ℝ), (T.B:ℝ)]) + ((22 - T.B : ℕ) : ENNReal) * T.measure (rowSet T.w D)) *
        ((200000000 : ℕ) : ENNReal) ≤ ((N + (22 - T.B) * R : ℕ) : ENNReal) := by
      rw [add_mul, mul_assoc, Nat.cast_add, Nat.cast_mul]
      exact add_le_add m0 (mul_le_mul_of_nonneg_left m1 bot_le)
    have both := scaled.trans upper
    rw [← Nat.cast_mul] at both
    have count : (T.w*22-7)*200000000 ≤ N + (22 - T.B) * R := Nat.cast_le.mp both
    omega

/-- The same with the two sides named. -/
theorem Grid.strip_at (T : Grid) {w B D N R : ℕ} (wide : T.w = w) (tall : T.B = B) (rep : T.repeats D = true)
    (whole : Nat.beq (T.total (fun _ => 2) (fun _ => 2) (fun _ => 20)) N = true)
    (row : Nat.beq (T.total (band D) (band D) (half D)) R = true) (less : light w B N R = true)
    (cover : IsRectCover ![(w:ℝ), (B:ℝ)] T.measure) : StripTable w 22 T.measure := by
  subst wide
  subst tall
  exact T.strip_of_cover rep whole row less cover

/-! ### A table from its lower left quarter -/

/-- The smaller of two whole numbers. -/
def low (a b : ℕ) : ℕ := bif Nat.ble a b then a else b

/-- A symmetric table on `[0, w] × [0, B]`.  `V` has one number for each line `x = i/10`, `0 ≤ i ≤ 5 w`: 28 binary digits a piece, the
pieces `j/10 ≤ y < (j+1)/10`, `0 ≤ j < 5 B`, from the lowest digits up.  `H` has one number for each piece `i/10 ≤ x < (i+1)/10`,
`0 ≤ i < 5 w`: the lines `y = j/10`, `0 ≤ j ≤ 5 B`.  `C` has one number for each column of unit cells of the left half: the cells from
the floor up.  Everything else is the mirror image. -/
def quarter (w B : ℕ) (V H C : List ℕ) : Grid where
  w := w
  B := B
  v := fun i j => digit (V.getD (low i (Nat.sub (10*w) i)) 0) 28 (low j (Nat.sub (10*B-1) j))
  h := fun i j => digit (H.getD (low i (Nat.sub (10*w-1) i)) 0) 28 (low j (Nat.sub (10*B) j))
  c := fun i j => digit (C.getD (low i (Nat.sub (w-1) i)) 0) 28 (low j (Nat.sub (B-1) j))

#print axioms Grid.mass_apply
#print axioms Grid.onRails
#print axioms Grid.period
#print axioms Grid.measure_le
#print axioms Grid.strip_of_cover

end SqPack.O1
