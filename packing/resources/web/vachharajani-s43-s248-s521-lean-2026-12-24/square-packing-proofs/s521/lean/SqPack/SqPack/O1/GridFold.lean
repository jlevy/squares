import SqPack.O1.GridSound
import SqPack.Draft.R51RootPlan

/-!
# The cover condition of a table, from turn bands and small turns

A table whose numbers are symmetric under the two mirrors gives a tile and its mirror images the same mass.  So a tile may be taken with
its centre in the left half of the rectangle and with an angle between 0 and 45 degrees (`Grid.fold`).  The angles with
`tan (angle / 2) ≥ 1/32` are the turn bands of the compiled checker (`GridCheck.band_paid`); the smaller ones are left as one explicit
condition, `Grid.Near`.

* `quarter_mirrored` : every table given by its lower left quarter is symmetric;
* `Grid.cover_of_bands` : small turns and accepted bands from `1/32` to `sqrt 2 - 1` give the cover condition.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

/-! ### Mirrors of the plane -/

/-- The numbers of the table are symmetric under the two mirrors of the rectangle. -/
structure Grid.Mirrored (T : Grid) : Prop where
  vx : ∀ i < 10*T.w+1, ∀ j < 10*T.B, T.v (10*T.w-i) j = T.v i j
  vy : ∀ i < 10*T.w+1, ∀ j < 10*T.B, T.v i (10*T.B-1-j) = T.v i j
  hx : ∀ i < 10*T.w, ∀ j < 10*T.B+1, T.h (10*T.w-1-i) j = T.h i j
  hy : ∀ i < 10*T.w, ∀ j < 10*T.B+1, T.h i (10*T.B-j) = T.h i j
  cx : ∀ i < T.w, ∀ j < T.B, T.c (T.w-1-i) j = T.c i j
  cy : ∀ i < T.w, ∀ j < T.B, T.c i (T.B-1-j) = T.c i j

def leftRight (a : ℝ) (p : Plane) : Plane := ![a - p 0, p 1]

def upDown (a : ℝ) (p : Plane) : Plane := ![p 0, a - p 1]

theorem leftRight_preserves (a : ℝ) : MeasurePreserving (leftRight a) (volume : Measure Plane) volume := by
  have parts : ∀ i : Fin 2, MeasurePreserving ((![fun x : ℝ => a - x, fun y : ℝ => y] : Fin 2 → ℝ → ℝ) i) volume volume :=
    Fin.forall_fin_two.mpr ⟨Measure.measurePreserving_sub_left volume a, MeasurePreserving.id volume⟩
  have same : leftRight a = fun (p : Plane) (i : Fin 2) => (![fun x : ℝ => a - x, fun y : ℝ => y] : Fin 2 → ℝ → ℝ) i (p i) := by
    funext p i
    fin_cases i <;> rfl
  rw [same]
  exact volume_preserving_pi parts

theorem upDown_preserves (a : ℝ) : MeasurePreserving (upDown a) (volume : Measure Plane) volume := by
  have parts : ∀ i : Fin 2, MeasurePreserving ((![fun x : ℝ => x, fun y : ℝ => a - y] : Fin 2 → ℝ → ℝ) i) volume volume :=
    Fin.forall_fin_two.mpr ⟨MeasurePreserving.id volume, Measure.measurePreserving_sub_left volume a⟩
  have same : upDown a = fun (p : Plane) (i : Fin 2) => (![fun x : ℝ => x, fun y : ℝ => a - y] : Fin 2 → ℝ → ℝ) i (p i) := by
    funext p i
    fin_cases i <;> rfl
  rw [same]
  exact volume_preserving_pi parts

theorem away (a : ℝ) : ∀ᵐ y : ℝ, y ≠ a := by
  have h : ({a}ᶜ : Set ℝ) ∈ ae (volume : Measure ℝ) := compl_mem_ae_iff.mpr (measure_singleton a)
  exact h

/-- A mirrored set on a line. -/
theorem tenth_reflect (n : ℕ) {R : Set ℝ} (meas : MeasurableSet R) {j : ℕ} (inside : j < 10*n) :
    volume ((fun y : ℝ => (n:ℝ) - y) ⁻¹' R ∩ tenth j) = volume (R ∩ tenth (10*n-1-j)) := by
  have index : ((10*n-1-j : ℕ) : ℝ) = 10*(n:ℝ) - 1 - j := by
    rw [Nat.sub_sub, Nat.cast_sub (by omega)]
    push_cast
    ring
  have regular : MeasurableSet (R ∩ tenth (10*n-1-j)) := meas.inter measurableSet_Ico
  rw [← (Measure.measurePreserving_sub_left volume (n:ℝ)).measure_preimage regular.nullMeasurableSet]
  refine measure_congr (Filter.eventuallyEq_set.mpr ?_)
  filter_upwards [away ((j:ℝ)/10), away (((j:ℝ)+1)/10)] with y h0 h1
  constructor
  · rintro ⟨mem, low, high⟩
    have low' : (j:ℝ)/10 ≤ y := low
    have high' : y < ((j:ℝ)+1)/10 := high
    have strict : (j:ℝ)/10 < y := lt_of_le_of_ne low' (Ne.symm h0)
    refine ⟨mem, ?_, ?_⟩
    · show ((10*n-1-j : ℕ) : ℝ)/10 ≤ (n:ℝ) - y
      rw [index]; linarith
    · show (n:ℝ) - y < (((10*n-1-j : ℕ) : ℝ)+1)/10
      rw [index]; linarith
  · rintro ⟨mem, low, high⟩
    have low' : ((10*n-1-j : ℕ) : ℝ)/10 ≤ (n:ℝ) - y := low
    have high' : (n:ℝ) - y < (((10*n-1-j : ℕ) : ℝ)+1)/10 := high
    rw [index] at low' high'
    have up : y ≤ ((j:ℝ)+1)/10 := by linarith
    refine ⟨mem, ?_, lt_of_le_of_ne up h1⟩
    show (j:ℝ)/10 ≤ y
    linarith

theorem cell_left (n : ℕ) {S : Set Plane} (meas : MeasurableSet S) {i : ℕ} (j : ℕ) (inside : i < n) :
    (volume : Measure Plane) (leftRight n ⁻¹' S ∩ unitCell i j) = volume (S ∩ unitCell (n-1-i) j) := by
  have index : ((n-1-i : ℕ) : ℝ) = (n:ℝ) - 1 - i := by
    rw [Nat.sub_sub, Nat.cast_sub (by omega)]
    push_cast
    ring
  have regular : MeasurableSet (S ∩ unitCell (n-1-i) j) := meas.inter (measurable_unitCell _ _)
  rw [← (leftRight_preserves (n:ℝ)).measure_preimage regular.nullMeasurableSet]
  have a0 : ∀ᵐ p : Plane, p 0 ≠ (i:ℝ) := Measure.ae_eval_ne (fun _ : Fin 2 => (volume : Measure ℝ)) _ _
  have a1 : ∀ᵐ p : Plane, p 0 ≠ (i:ℝ)+1 := Measure.ae_eval_ne (fun _ : Fin 2 => (volume : Measure ℝ)) _ _
  refine measure_congr (Filter.eventuallyEq_set.mpr ?_)
  filter_upwards [a0, a1] with p h0 h1
  constructor
  · rintro ⟨mem, ⟨low, high⟩, flat⟩
    have strict : (i:ℝ) < p 0 := lt_of_le_of_ne low (Ne.symm h0)
    refine ⟨mem, ⟨?_, ?_⟩, flat⟩
    · show ((n-1-i : ℕ) : ℝ) ≤ (n:ℝ) - p 0
      rw [index]; linarith
    · show (n:ℝ) - p 0 < ((n-1-i : ℕ) : ℝ) + 1
      rw [index]; linarith
  · rintro ⟨mem, ⟨low, high⟩, flat⟩
    have low' : ((n-1-i : ℕ) : ℝ) ≤ (n:ℝ) - p 0 := low
    have high' : (n:ℝ) - p 0 < ((n-1-i : ℕ) : ℝ) + 1 := high
    rw [index] at low' high'
    have up : p 0 ≤ (i:ℝ)+1 := by linarith
    exact ⟨mem, ⟨by linarith, lt_of_le_of_ne up h1⟩, flat⟩

theorem cell_down (n : ℕ) {S : Set Plane} (meas : MeasurableSet S) (i : ℕ) {j : ℕ} (inside : j < n) :
    (volume : Measure Plane) (upDown n ⁻¹' S ∩ unitCell i j) = volume (S ∩ unitCell i (n-1-j)) := by
  have index : ((n-1-j : ℕ) : ℝ) = (n:ℝ) - 1 - j := by
    rw [Nat.sub_sub, Nat.cast_sub (by omega)]
    push_cast
    ring
  have regular : MeasurableSet (S ∩ unitCell i (n-1-j)) := meas.inter (measurable_unitCell _ _)
  rw [← (upDown_preserves (n:ℝ)).measure_preimage regular.nullMeasurableSet]
  have a0 : ∀ᵐ p : Plane, p 1 ≠ (j:ℝ) := Measure.ae_eval_ne (fun _ : Fin 2 => (volume : Measure ℝ)) _ _
  have a1 : ∀ᵐ p : Plane, p 1 ≠ (j:ℝ)+1 := Measure.ae_eval_ne (fun _ : Fin 2 => (volume : Measure ℝ)) _ _
  refine measure_congr (Filter.eventuallyEq_set.mpr ?_)
  filter_upwards [a0, a1] with p h0 h1
  constructor
  · rintro ⟨mem, flat, low, high⟩
    have strict : (j:ℝ) < p 1 := lt_of_le_of_ne low (Ne.symm h0)
    refine ⟨mem, flat, ?_, ?_⟩
    · show ((n-1-j : ℕ) : ℝ) ≤ (n:ℝ) - p 1
      rw [index]; linarith
    · show (n:ℝ) - p 1 < ((n-1-j : ℕ) : ℝ) + 1
      rw [index]; linarith
  · rintro ⟨mem, flat, low, high⟩
    have low' : ((n-1-j : ℕ) : ℝ) ≤ (n:ℝ) - p 1 := low
    have high' : (n:ℝ) - p 1 < ((n-1-j : ℕ) : ℝ) + 1 := high
    rw [index] at low' high'
    have up : p 1 ≤ (j:ℝ)+1 := by linarith
    exact ⟨mem, flat, by linarith, lt_of_le_of_ne up h1⟩

theorem measurable_colOf {S : Set Plane} (meas : MeasurableSet S) (i : ℕ) : MeasurableSet (colOf S i) := lift_measurable _ meas

theorem measurable_rowOf {S : Set Plane} (meas : MeasurableSet S) (j : ℕ) : MeasurableSet (rowOf S j) :=
  (Board49.embedding_row _).measurable meas

/-- The table weighs a set and its left-right mirror image alike. -/
theorem Grid.mirror_x (T : Grid) (sym : T.Mirrored) {S : Set Plane} (meas : MeasurableSet S) :
    T.measure (leftRight T.w ⁻¹' S) = T.measure S := by
  have shifted : MeasurableSet (leftRight (T.w:ℝ) ⁻¹' S) := (leftRight_preserves _).measurable meas
  have cols : ∀ i < 10*T.w+1, colOf (leftRight T.w ⁻¹' S) i = colOf S (10*T.w-i) := by
    intro i hi
    ext y
    have place : ((10*T.w-i : ℕ) : ℝ)/10 = (T.w:ℝ) - (i:ℝ)/10 := by
      rw [Nat.cast_sub (by omega)]
      push_cast
      ring
    show (![(T.w:ℝ) - (i:ℝ)/10, y] : Plane) ∈ S ↔ (![((10*T.w-i : ℕ) : ℝ)/10, y] : Plane) ∈ S
    rw [place]
  have one : ∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) *
        volume (colOf (leftRight T.w ⁻¹' S) i ∩ tenth j) =
      ∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf S i ∩ tenth j) := by
    rw [← Finset.sum_range_reflect (fun i => ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf S i ∩ tenth j))]
    refine Finset.sum_congr rfl fun i mem => ?_
    have hi := Finset.mem_range.mp mem
    have e : 10*T.w+1-1-i = 10*T.w-i := by omega
    show _ = ∑ j ∈ Finset.range (10*T.B), ((T.v (10*T.w+1-1-i) j : ℕ) : ENNReal) * volume (colOf S (10*T.w+1-1-i) ∩ tenth j)
    rw [e, cols i hi]
    exact Finset.sum_congr rfl fun j hj => by rw [sym.vx i hi j (Finset.mem_range.mp hj)]
  have two : ∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) *
        volume (rowOf (leftRight T.w ⁻¹' S) j ∩ tenth i) =
      ∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf S j ∩ tenth i) := by
    rw [← Finset.sum_range_reflect (fun i => ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf S j ∩ tenth i))]
    refine Finset.sum_congr rfl fun i mem => Finset.sum_congr rfl fun j hj => ?_
    have hi := Finset.mem_range.mp mem
    rw [sym.hx i hi j (Finset.mem_range.mp hj), ← tenth_reflect T.w (measurable_rowOf meas j) hi]
    rfl
  have three : ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) *
        volume (leftRight T.w ⁻¹' S ∩ unitCell i j) =
      ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (S ∩ unitCell i j) := by
    rw [← Finset.sum_range_reflect (fun i => ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (S ∩ unitCell i j))]
    refine Finset.sum_congr rfl fun i mem => Finset.sum_congr rfl fun j hj => ?_
    have hi := Finset.mem_range.mp mem
    rw [sym.cx i hi j (Finset.mem_range.mp hj), cell_left T.w meas j hi]
  rw [T.measure_apply, T.measure_apply, T.mass_apply shifted, T.mass_apply meas, one, two, three]

/-- The table weighs a set and its upside-down mirror image alike. -/
theorem Grid.mirror_y (T : Grid) (sym : T.Mirrored) {S : Set Plane} (meas : MeasurableSet S) :
    T.measure (upDown T.B ⁻¹' S) = T.measure S := by
  have shifted : MeasurableSet (upDown (T.B:ℝ) ⁻¹' S) := (upDown_preserves _).measurable meas
  have rows : ∀ j < 10*T.B+1, rowOf (upDown T.B ⁻¹' S) j = rowOf S (10*T.B-j) := by
    intro j hj
    ext x
    have place : ((10*T.B-j : ℕ) : ℝ)/10 = (T.B:ℝ) - (j:ℝ)/10 := by
      rw [Nat.cast_sub (by omega)]
      push_cast
      ring
    show (![x, (T.B:ℝ) - (j:ℝ)/10] : Plane) ∈ S ↔ (![x, ((10*T.B-j : ℕ) : ℝ)/10] : Plane) ∈ S
    rw [place]
  have one : ∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) *
        volume (colOf (upDown T.B ⁻¹' S) i ∩ tenth j) =
      ∑ i ∈ Finset.range (10*T.w+1), ∑ j ∈ Finset.range (10*T.B), ((T.v i j : ℕ) : ENNReal) * volume (colOf S i ∩ tenth j) := by
    refine Finset.sum_congr rfl fun i mem => ?_
    have hi := Finset.mem_range.mp mem
    rw [← Finset.sum_range_reflect (fun j => ((T.v i j : ℕ) : ENNReal) * volume (colOf S i ∩ tenth j))]
    refine Finset.sum_congr rfl fun j hj => ?_
    have hj := Finset.mem_range.mp hj
    rw [sym.vy i hi j hj, ← tenth_reflect T.B (measurable_colOf meas i) hj]
    rfl
  have two : ∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) *
        volume (rowOf (upDown T.B ⁻¹' S) j ∩ tenth i) =
      ∑ i ∈ Finset.range (10*T.w), ∑ j ∈ Finset.range (10*T.B+1), ((T.h i j : ℕ) : ENNReal) * volume (rowOf S j ∩ tenth i) := by
    refine Finset.sum_congr rfl fun i mem => ?_
    have hi := Finset.mem_range.mp mem
    rw [← Finset.sum_range_reflect (fun j => ((T.h i j : ℕ) : ENNReal) * volume (rowOf S j ∩ tenth i))]
    refine Finset.sum_congr rfl fun j hj => ?_
    have hj := Finset.mem_range.mp hj
    have e : 10*T.B+1-1-j = 10*T.B-j := by omega
    show _ = ((T.h i (10*T.B+1-1-j) : ℕ) : ENNReal) * volume (rowOf S (10*T.B+1-1-j) ∩ tenth i)
    rw [e, rows j hj, sym.hy i hi j hj]
  have three : ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) *
        volume (upDown T.B ⁻¹' S ∩ unitCell i j) =
      ∑ i ∈ Finset.range T.w, ∑ j ∈ Finset.range T.B, ((T.c i j : ℕ) : ENNReal) * volume (S ∩ unitCell i j) := by
    refine Finset.sum_congr rfl fun i mem => ?_
    have hi := Finset.mem_range.mp mem
    rw [← Finset.sum_range_reflect (fun j => ((T.c i j : ℕ) : ENNReal) * volume (S ∩ unitCell i j))]
    refine Finset.sum_congr rfl fun j hj => ?_
    have hj := Finset.mem_range.mp hj
    rw [sym.cy i hi j hj, cell_down T.B meas i hj]
  rw [T.measure_apply, T.measure_apply, T.mass_apply shifted, T.mass_apply meas, one, two, three]

/-! ### Mirrors of a tile -/

/-- The left-right mirror image of a tile, with the angle `90 degrees - angle`. -/
def flipTile (a : ℝ) (tile : USq) : USq := ⟨a - tile.x, tile.y, Real.pi/2 - tile.angle⟩

/-- The tile after half a turn of the rectangle. -/
def halfTile (a b : ℝ) (tile : USq) : USq := ⟨a - tile.x, b - tile.y, tile.angle⟩

theorem flip_closed (a : ℝ) (tile : USq) : (flipTile a tile).closedSet = leftRight a ⁻¹' tile.closedSet := by
  ext p
  have cu : (flipTile a tile).u p = tile.v (leftRight a p) := by
    show (p 0 - (a - tile.x)) * Real.cos (Real.pi/2 - tile.angle) + (p 1 - tile.y) * Real.sin (Real.pi/2 - tile.angle) =
      -((a - p 0) - tile.x) * Real.sin tile.angle + (p 1 - tile.y) * Real.cos tile.angle
    rw [Real.cos_pi_div_two_sub, Real.sin_pi_div_two_sub]
    ring
  have cv : (flipTile a tile).v p = tile.u (leftRight a p) := by
    show -(p 0 - (a - tile.x)) * Real.sin (Real.pi/2 - tile.angle) + (p 1 - tile.y) * Real.cos (Real.pi/2 - tile.angle) =
      ((a - p 0) - tile.x) * Real.cos tile.angle + (p 1 - tile.y) * Real.sin tile.angle
    rw [Real.cos_pi_div_two_sub, Real.sin_pi_div_two_sub]
    ring
  show |(flipTile a tile).u p| ≤ 1/2 ∧ |(flipTile a tile).v p| ≤ 1/2 ↔
    |tile.u (leftRight a p)| ≤ 1/2 ∧ |tile.v (leftRight a p)| ≤ 1/2
  rw [cu, cv]
  exact and_comm

theorem half_closed (a b : ℝ) (tile : USq) :
    (halfTile a b tile).closedSet = leftRight a ⁻¹' (upDown b ⁻¹' tile.closedSet) := by
  ext p
  have cu : (halfTile a b tile).u p = -tile.u (upDown b (leftRight a p)) := by
    show (p 0 - (a - tile.x)) * Real.cos tile.angle + (p 1 - (b - tile.y)) * Real.sin tile.angle =
      -(((a - p 0) - tile.x) * Real.cos tile.angle + ((b - p 1) - tile.y) * Real.sin tile.angle)
    ring
  have cv : (halfTile a b tile).v p = -tile.v (upDown b (leftRight a p)) := by
    show -(p 0 - (a - tile.x)) * Real.sin tile.angle + (p 1 - (b - tile.y)) * Real.cos tile.angle =
      -(-((a - p 0) - tile.x) * Real.sin tile.angle + ((b - p 1) - tile.y) * Real.cos tile.angle)
    ring
  show |(halfTile a b tile).u p| ≤ 1/2 ∧ |(halfTile a b tile).v p| ≤ 1/2 ↔
    |tile.u (upDown b (leftRight a p))| ≤ 1/2 ∧ |tile.v (upDown b (leftRight a p))| ≤ 1/2
  rw [cu, cv, abs_neg, abs_neg]

theorem in_rect {a b : ℝ} {p : Plane} : p ∈ rect ![a, b] ↔ (0 ≤ p 0 ∧ p 0 ≤ a) ∧ (0 ≤ p 1 ∧ p 1 ≤ b) := by
  show (∀ i : Fin 2, 0 ≤ p i ∧ p i ≤ (![a, b] : Fin 2 → ℝ) i) ↔ _
  exact Fin.forall_fin_two

/-- **The fold**: a tile inside the rectangle has the mass of one whose centre is in the left half and whose angle is at most 45 degrees. -/
theorem Grid.fold (T : Grid) (sym : T.Mirrored) (tile : USq) (fits : tile.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)]) :
    ∃ (body : USq) (turn : ℝ), body.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)] ∧ T.measure body.closedSet = T.measure tile.closedSet ∧
      body.x ≤ (T.w:ℝ)/2 ∧ 0 ≤ turn ∧ turn ≤ 207106781187/500000000000 ∧
      Real.cos body.angle * (1 + turn ^ 2) = 1 - turn ^ 2 ∧ Real.sin body.angle * (1 + turn ^ 2) = 2 * turn := by
  obtain ⟨first, e1, -, -, c1, s1⟩ := tile.exists_quadrant
  have acute : ∃ next : USq, next.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)] ∧ T.measure next.closedSet = T.measure tile.closedSet ∧
      0 ≤ Real.sin next.angle ∧ Real.sin next.angle ≤ Real.cos next.angle := by
    rcases le_total (Real.sin first.angle) (Real.cos first.angle) with small | large
    · exact ⟨first, by rw [e1]; exact fits, by rw [e1], s1, small⟩
    · refine ⟨flipTile T.w first, ?_, ?_, ?_, ?_⟩
      · intro p mem
        rw [flip_closed, e1] at mem
        have image : leftRight T.w p ∈ tile.closedSet := mem
        obtain ⟨⟨a, b⟩, c⟩ := in_rect.mp (fits image)
        have a' : 0 ≤ (T.w:ℝ) - p 0 := a
        have b' : (T.w:ℝ) - p 0 ≤ (T.w:ℝ) := b
        exact in_rect.mpr ⟨⟨by linarith, by linarith⟩, c⟩
      · rw [flip_closed, e1]
        exact T.mirror_x sym (measurable_tile tile)
      · show 0 ≤ Real.sin (Real.pi/2 - first.angle)
        rw [Real.sin_pi_div_two_sub]
        exact c1
      · show Real.sin (Real.pi/2 - first.angle) ≤ Real.cos (Real.pi/2 - first.angle)
        rw [Real.sin_pi_div_two_sub, Real.cos_pi_div_two_sub]
        exact large
  obtain ⟨next, f2, m2, s2, o2⟩ := acute
  have folded : ∃ body : USq, body.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)] ∧ T.measure body.closedSet = T.measure tile.closedSet ∧
      body.x ≤ (T.w:ℝ)/2 ∧ 0 ≤ Real.sin body.angle ∧ Real.sin body.angle ≤ Real.cos body.angle := by
    rcases le_total next.x ((T.w:ℝ)/2) with left | right
    · exact ⟨next, f2, m2, left, s2, o2⟩
    · refine ⟨halfTile T.w T.B next, ?_, ?_, ?_, s2, o2⟩
      · intro p mem
        rw [half_closed] at mem
        have image : upDown T.B (leftRight T.w p) ∈ next.closedSet := mem
        obtain ⟨⟨a, b⟩, c, d⟩ := in_rect.mp (f2 image)
        have a' : 0 ≤ (T.w:ℝ) - p 0 := a
        have b' : (T.w:ℝ) - p 0 ≤ (T.w:ℝ) := b
        have c' : 0 ≤ (T.B:ℝ) - p 1 := c
        have d' : (T.B:ℝ) - p 1 ≤ (T.B:ℝ) := d
        exact in_rect.mpr ⟨⟨by linarith, by linarith⟩, by linarith, by linarith⟩
      · rw [half_closed, T.mirror_x sym ((upDown_preserves _).measurable (measurable_tile next)),
          T.mirror_y sym (measurable_tile next), m2]
      · show (T.w:ℝ) - next.x ≤ (T.w:ℝ)/2
        linarith
  obtain ⟨body, fb, mb, left, sp, sc⟩ := folded
  obtain ⟨turn, low, _, cc, ss⟩ := Funded.halfAngle_closed (Real.cos_sq_add_sin_sq body.angle) sp sc
  have d : (0 : ℝ) < 1+turn^2 := by positivity
  have ch := (eq_div_iff d.ne').mp cc
  have sh := (eq_div_iff d.ne').mp ss
  have order := mul_le_mul_of_nonneg_right sc d.le
  rw [ch, sh] at order
  have upper : turn ≤ Real.sqrt 2-1 := by
    by_contra! bad
    have sq := mul_self_lt_mul_self (Real.sqrt_nonneg 2) (by linarith : Real.sqrt 2 < turn+1)
    nlinarith only [Real.sq_sqrt (by norm_num : (0:ℝ)≤2),sq,order]
  exact ⟨body, turn, fb, mb, left, low, upper.trans Flat51.diagonal_enclosure, ch, sh⟩

/-! ### The cover condition -/

/-- The small turns: `tan (angle / 2) ≤ 1/32`, the centre in the left half. -/
def Grid.Near (T : Grid) : Prop := ∀ (tile : USq) (turn : ℝ), tile.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)] → tile.x ≤ (T.w:ℝ)/2 →
  0 ≤ turn → turn ≤ 1/32 → Real.cos tile.angle * (1 + turn ^ 2) = 1 - turn ^ 2 → Real.sin tile.angle * (1 + turn ^ 2) = 2 * turn →
  1 ≤ T.measure tile.closedSet

/-- **The cover condition from the small turns and from turn bands that the compiled checker accepts.** -/
theorem Grid.cover_of_bands (T : Grid) (sym : T.Mirrored) (pos : 0 < T.w ∧ 0 < T.B) (small : 10*T.w ≤ 230 ∧ 10*T.B ≤ 230)
    (near : T.Near) (cuts depth : ℕ → ℕ) (count : ℕ) (many : 0 < count) (first : cuts 0 = 32768) (last : 434335 ≤ cuts count)
    (fine : ∀ k < count, (GridCheck.treeG (depth k) (cuts k) (cuts (k+1))).fine = true)
    (ok : ∀ k < count, ∀ e < 5 * T.w, GridCheck.rowsG T.board (depth k) (cuts k) (cuts (k+1)) e 1 = true) :
    IsRectCover ![(T.w:ℝ), (T.B:ℝ)] T.measure := by
  intro tile fits
  obtain ⟨body, turn, inside, mass, half, zero, high, cf, sf⟩ := T.fold sym tile fits
  rw [← mass]
  by_cases little : turn ≤ 1/32
  · exact near body turn inside half zero little cf sf
  · have low : ((cuts 0 : ℕ) : ℝ)/1048576 ≤ turn := by
      rw [first]
      push_cast
      linarith [not_le.mp little]
    have top : turn ≤ ((cuts count : ℕ) : ℝ)/1048576 := by
      have h : (434335 : ℝ) ≤ ((cuts count : ℕ) : ℝ) := by exact_mod_cast last
      linarith
    obtain ⟨k, within, left, right⟩ := Atlas51.span_index (fun k => ((cuts k : ℕ) : ℝ)/1048576) turn low many top
    exact GridCheck.band_paid T T.board (GridCheck.board_holds T small) pos (depth k) (cuts k) (cuts (k+1)) (fine k within) (ok k within)
      body turn inside half left right cf sf

/-! ### Tables given by a quarter -/

theorem low_eq (a b : ℕ) : low a b = min a b := by
  unfold low
  cases h : Nat.ble a b
  · have no : ¬ a ≤ b := fun le => by
      rw [Nat.ble_eq_true_of_le le] at h
      exact Bool.noConfusion h
    rw [cond_false]
    omega
  · have yes := Nat.le_of_ble_eq_true h
    rw [cond_true]
    omega

theorem low_swap {n i : ℕ} (le : i ≤ n) : low (n-i) (Nat.sub n (n-i)) = low i (Nat.sub n i) := by
  rw [low_eq, low_eq]
  change min (n-i) (n-(n-i)) = min i (n-i)
  omega

theorem quarter_mirrored (w B : ℕ) (V H C : List ℕ) : (quarter w B V H C).Mirrored where
  vx := by
    intro i hi j _
    have le : i ≤ 10*w := Nat.lt_succ_iff.mp hi
    show digit (V.getD (low (10*w-i) (Nat.sub (10*w) (10*w-i))) 0) 28 _ = digit (V.getD (low i (Nat.sub (10*w) i)) 0) 28 _
    rw [low_swap le]
  vy := by
    intro i _ j hj
    have h : j < 10*B := hj
    show digit _ 28 (low (10*B-1-j) (Nat.sub (10*B-1) (10*B-1-j))) = digit _ 28 (low j (Nat.sub (10*B-1) j))
    rw [low_swap (by omega)]
  hx := by
    intro i hi j _
    have h : i < 10*w := hi
    show digit (H.getD (low (10*w-1-i) (Nat.sub (10*w-1) (10*w-1-i))) 0) 28 _ = digit (H.getD (low i (Nat.sub (10*w-1) i)) 0) 28 _
    rw [low_swap (by omega)]
  hy := by
    intro i _ j hj
    have le : j ≤ 10*B := Nat.lt_succ_iff.mp hj
    show digit _ 28 (low (10*B-j) (Nat.sub (10*B) (10*B-j))) = digit _ 28 (low j (Nat.sub (10*B) j))
    rw [low_swap le]
  cx := by
    intro i hi j _
    have h : i < w := hi
    show digit (C.getD (low (w-1-i) (Nat.sub (w-1) (w-1-i))) 0) 28 _ = digit (C.getD (low i (Nat.sub (w-1) i)) 0) 28 _
    rw [low_swap (by omega)]
  cy := by
    intro i _ j hj
    have h : j < B := hj
    show digit _ 28 (low (B-1-j) (Nat.sub (B-1) (B-1-j))) = digit _ 28 (low j (Nat.sub (B-1) j))
    rw [low_swap (by omega)]

#print axioms Grid.mirror_x
#print axioms Grid.fold
#print axioms Grid.cover_of_bands
#print axioms quarter_mirrored

end SqPack.O1
