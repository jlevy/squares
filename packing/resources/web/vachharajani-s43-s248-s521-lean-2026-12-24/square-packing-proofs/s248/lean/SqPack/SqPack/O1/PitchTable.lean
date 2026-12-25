import SqPack.O1.GridFold
import SqPack.O1.BothShorter

/-!
# Masses on the lines of a grid of pitch `1/P`

`Grid` (GridTable) is written for tenths.  Here the pitch is a parameter `P`, and there is no area part.  A table `T : Pitch` puts the mass `v i k / one` on the
piece `k/P ≤ y ≤ (k+1)/P` of the line `x = i/P` and the mass `h j k / one` on the piece `k/P ≤ x ≤ (k+1)/P` of the line `y = j/P`, spread evenly.

* `Pitch.pays`  : if the tile contains the points of the chosen lines between two heights each, then the sum of (mass of a tick) × (length inside it) is a lower
  bound of the mass of the tile, for any choice of lines and ticks; a tick that is missed may even count with a negative length;
* `Pitch.fold`  : a table that equals its two mirror images is a cover as soon as it pays the tiles with the centre in the left half and `0 ≤ tan (angle) ≤ 1`;
* `Pitch.light` : the whole mass, from a sum of whole numbers, gives `LightCover` of `BothShorter`;
* `tile_walls`  : the centre of a tile in the rectangle is at least `(cos + sin) / 2` away from the four walls.

Nothing is assumed.
-/

open MeasureTheory Set

set_option linter.style.longLine false

noncomputable section

namespace SqPack.O1

/-! ### The table -/

/-- Masses on the ticks of a grid of pitch `1/P`: `v i k` on the piece `k/P ≤ y ≤ (k+1)/P` of the line `x = i/P`, `h j k` on the piece `k/P ≤ x ≤ (k+1)/P` of the
line `y = j/P`; `one` stands for the mass 1. -/
structure Pitch where
  P : ℕ
  w : ℕ
  B : ℕ
  one : ℕ
  v : ℕ → ℕ → ℕ
  h : ℕ → ℕ → ℕ

/-- The piece number `k` of an axis, of length `1/P`. -/
def tickOf (P k : ℕ) : Set ℝ := Ico ((k:ℝ)/P) (((k:ℝ)+1)/P)

/-- The table with the density `v i k` (`h j k`) per unit of length. -/
def Pitch.mass (T : Pitch) : Measure Plane :=
  (∑ i ∈ Finset.range (T.P*T.w+1), ∑ k ∈ Finset.range (T.P*T.B),
    ((T.v i k : ℕ) : ENNReal) • ((volume : Measure ℝ).restrict (tickOf T.P k)).map (fun y : ℝ => (![(i:ℝ)/T.P, y] : Plane))) +
  ∑ j ∈ Finset.range (T.P*T.B+1), ∑ k ∈ Finset.range (T.P*T.w),
    ((T.h j k : ℕ) : ENNReal) • ((volume : Measure ℝ).restrict (tickOf T.P k)).map (fun x : ℝ => (![x, (j:ℝ)/T.P] : Plane))

/-- The table as a measure on the plane: a whole tick has the mass `v i k / one` (`h j k / one`). -/
def Pitch.measure (T : Pitch) : Measure Plane := ENNReal.ofReal ((T.P:ℝ)/T.one) • T.mass

/-- The table equals its two mirror images. -/
structure Pitch.Mirrored (T : Pitch) : Prop where
  vx : ∀ i ≤ T.P*T.w, ∀ k < T.P*T.B, T.v (T.P*T.w - i) k = T.v i k
  vy : ∀ i ≤ T.P*T.w, ∀ k < T.P*T.B, T.v i (T.P*T.B - 1 - k) = T.v i k
  hx : ∀ j ≤ T.P*T.B, ∀ k < T.P*T.w, T.h j (T.P*T.w - 1 - k) = T.h j k
  hy : ∀ j ≤ T.P*T.B, ∀ k < T.P*T.w, T.h (T.P*T.B - j) k = T.h j k

/-! ### The mass of a set -/

/-- What a set cuts from the line `x = i/P`. -/
def colAt (P : ℕ) (S : Set Plane) (i : ℕ) : Set ℝ := {y : ℝ | (![(i:ℝ)/P, y] : Plane) ∈ S}

/-- What a set cuts from the line `y = j/P`. -/
def rowAt (P : ℕ) (S : Set Plane) (j : ℕ) : Set ℝ := {x : ℝ | (![x, (j:ℝ)/P] : Plane) ∈ S}

theorem measurable_colAt (P : ℕ) {S : Set Plane} (meas : MeasurableSet S) (i : ℕ) : MeasurableSet (colAt P S i) := lift_measurable _ meas

theorem measurable_rowAt (P : ℕ) {S : Set Plane} (meas : MeasurableSet S) (j : ℕ) : MeasurableSet (rowAt P S j) :=
  (Board49.embedding_row _).measurable meas

/-- **The price formula.** -/
theorem Pitch.mass_apply (T : Pitch) {S : Set Plane} (meas : MeasurableSet S) : T.mass S =
    (∑ i ∈ Finset.range (T.P*T.w+1), ∑ k ∈ Finset.range (T.P*T.B), ((T.v i k : ℕ) : ENNReal) * volume (colAt T.P S i ∩ tickOf T.P k)) +
    ∑ j ∈ Finset.range (T.P*T.B+1), ∑ k ∈ Finset.range (T.P*T.w), ((T.h j k : ℕ) : ENNReal) * volume (rowAt T.P S j ∩ tickOf T.P k) := by
  have flat (j : ℕ) : Measurable (fun x : ℝ => (![x, (j:ℝ)/T.P] : Plane)) := (Board49.embedding_row _).measurable
  unfold Pitch.mass
  rw [Measure.add_apply]
  congr 1
  · rw [fin_sum_apply]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [fin_sum_apply]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [Measure.smul_apply, smul_eq_mul, Measure.map_apply (lift_measurable _) meas, Measure.restrict_apply (lift_measurable _ meas)]
    rfl
  · rw [fin_sum_apply]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [fin_sum_apply]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [Measure.smul_apply, smul_eq_mul, Measure.map_apply (flat j) meas, Measure.restrict_apply (flat j meas)]
    rfl

theorem Pitch.measure_apply (T : Pitch) (S : Set Plane) : T.measure S = ENNReal.ofReal ((T.P:ℝ)/T.one) * T.mass S := by
  unfold Pitch.measure
  rw [Measure.smul_apply, smul_eq_mul]

/-! ### What chosen lines and ticks pay -/

/-- A segment of a line that lies in the set pays its length inside the tick. -/
theorem tick_pays {P : ℕ} (hP : 0 < P) (k : ℕ) {R : Set ℝ} {dn up : ℝ} (inside : ∀ z : ℝ, dn ≤ z → z ≤ up → z/P ∈ R) :
    ENNReal.ofReal ((min ((k:ℝ)+1) up - max (k:ℝ) dn)/P) ≤ volume (R ∩ tickOf P k) := by
  have pos : (0:ℝ) < P := by exact_mod_cast hP
  have length : ENNReal.ofReal ((min ((k:ℝ)+1) up - max (k:ℝ) dn)/P) = volume (Ico (max (k:ℝ) dn / P) (min ((k:ℝ)+1) up / P)) := by
    rw [Real.volume_Ico, sub_div]
  rw [length]
  refine measure_mono fun y mem => ?_
  obtain ⟨low, high⟩ := mem
  have low' : max (k:ℝ) dn ≤ y * P := (div_le_iff₀ pos).mp low
  have high' : y * P < min ((k:ℝ)+1) up := (lt_div_iff₀ pos).mp high
  have back : y * P / P = y := mul_div_cancel_right₀ y pos.ne'
  refine ⟨?_, ?_, ?_⟩
  · have here := inside (y*P) ((le_max_right _ _).trans low') (high'.le.trans (min_le_right _ _))
    rwa [back] at here
  · exact (div_le_iff₀ pos).mpr ((le_max_left _ _).trans low')
  · exact (lt_div_iff₀ pos).mpr (high'.trans_le (min_le_left _ _))

theorem ofReal_double (I : Finset ℕ) (K : ℕ → Finset ℕ) (f : ℕ → ℕ → ℝ) :
    ENNReal.ofReal (∑ i ∈ I, ∑ k ∈ K i, f i k) ≤ ∑ i ∈ I, ∑ k ∈ K i, ENNReal.ofReal (f i k) := by
  refine (Finset.le_sum_of_subadditive ENNReal.ofReal ENNReal.ofReal_zero.le (fun _ _ => ENNReal.ofReal_add_le) I _).trans ?_
  exact Finset.sum_le_sum fun i _ =>
    Finset.le_sum_of_subadditive ENNReal.ofReal ENNReal.ofReal_zero.le (fun _ _ => ENNReal.ofReal_add_le) (K i) _

/-- Chosen lines and ticks of one direction pay at most what the set has on all lines of this direction. -/
theorem lines_pay {P : ℕ} (hP : 0 < P) (N M : ℕ) (d : ℕ → ℕ → ℕ) (R : ℕ → Set ℝ) (I : Finset ℕ) (K : ℕ → Finset ℕ) (dn up : ℕ → ℝ)
    (hI : I ⊆ Finset.range N) (hK : ∀ i ∈ I, K i ⊆ Finset.range M) (inside : ∀ i ∈ I, ∀ z : ℝ, dn i ≤ z → z ≤ up i → z/P ∈ R i) :
    ENNReal.ofReal ((∑ i ∈ I, ∑ k ∈ K i, (d i k : ℝ) * (min ((k:ℝ)+1) (up i) - max (k:ℝ) (dn i)))/P) ≤
      ∑ i ∈ Finset.range N, ∑ k ∈ Finset.range M, ((d i k : ℕ) : ENNReal) * volume (R i ∩ tickOf P k) := by
  have form : (∑ i ∈ I, ∑ k ∈ K i, (d i k : ℝ) * (min ((k:ℝ)+1) (up i) - max (k:ℝ) (dn i)))/P =
      ∑ i ∈ I, ∑ k ∈ K i, (d i k : ℝ) * ((min ((k:ℝ)+1) (up i) - max (k:ℝ) (dn i))/P) := by
    rw [Finset.sum_div]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Finset.sum_div]
    exact Finset.sum_congr rfl fun k _ => mul_div_assoc _ _ _
  rw [form]
  calc ENNReal.ofReal (∑ i ∈ I, ∑ k ∈ K i, (d i k : ℝ) * ((min ((k:ℝ)+1) (up i) - max (k:ℝ) (dn i))/P))
      ≤ ∑ i ∈ I, ∑ k ∈ K i, ENNReal.ofReal ((d i k : ℝ) * ((min ((k:ℝ)+1) (up i) - max (k:ℝ) (dn i))/P)) := ofReal_double I K _
    _ ≤ ∑ i ∈ I, ∑ k ∈ K i, ((d i k : ℕ) : ENNReal) * volume (R i ∩ tickOf P k) := by
        refine Finset.sum_le_sum fun i mem => Finset.sum_le_sum fun k _ => ?_
        rw [ENNReal.ofReal_mul (Nat.cast_nonneg _), ENNReal.ofReal_natCast]
        exact mul_le_mul le_rfl (tick_pays hP k (inside i mem)) zero_le zero_le
    _ ≤ ∑ i ∈ I, ∑ k ∈ Finset.range M, ((d i k : ℕ) : ENNReal) * volume (R i ∩ tickOf P k) :=
        Finset.sum_le_sum fun i mem => Finset.sum_le_sum_of_subset (hK i mem)
    _ ≤ ∑ i ∈ Finset.range N, ∑ k ∈ Finset.range M, ((d i k : ℕ) : ENNReal) * volume (R i ∩ tickOf P k) := Finset.sum_le_sum_of_subset hI

theorem scaled_one {p o X Y : ℝ} (hp : 0 < p) (ho : 0 < o) (enough : o ≤ X + Y) {M N : ENNReal} (first : ENNReal.ofReal (X/p) ≤ M)
    (second : ENNReal.ofReal (Y/p) ≤ N) : 1 ≤ ENNReal.ofReal (p/o) * (M + N) := by
  have value : p/o * (X/p + Y/p) = (X+Y)/o := by
    rw [← add_div, div_mul_div_comm, mul_comm o p, mul_div_mul_left _ _ hp.ne']
  have big : (1:ℝ) ≤ p/o * (X/p + Y/p) := by
    rw [value, le_div_iff₀ ho, one_mul]
    exact enough
  calc (1:ENNReal) = ENNReal.ofReal 1 := ENNReal.ofReal_one.symm
    _ ≤ ENNReal.ofReal (p/o * (X/p + Y/p)) := ENNReal.ofReal_le_ofReal big
    _ = ENNReal.ofReal (p/o) * ENNReal.ofReal (X/p + Y/p) := ENNReal.ofReal_mul (div_pos hp ho).le
    _ ≤ ENNReal.ofReal (p/o) * (ENNReal.ofReal (X/p) + ENNReal.ofReal (Y/p)) := mul_le_mul le_rfl ENNReal.ofReal_add_le zero_le zero_le
    _ ≤ ENNReal.ofReal (p/o) * (M + N) := mul_le_mul le_rfl (add_le_add first second) zero_le zero_le

/-- **What the chosen lines and ticks pay**, all lengths in ticks.  `dn i .. up i` is a part of the line `x = i/P` inside the tile, `lf j .. rt j` one of the line
`y = j/P`; the sum counts the length of this part in each chosen tick (a negative number if it misses the tick) with the mass of the tick. -/
theorem Pitch.pays (T : Pitch) (hP : 0 < T.P) (hone : 0 < T.one) (tile : USq) (I J : Finset ℕ) (K L : ℕ → Finset ℕ) (dn up lf rt : ℕ → ℝ)
    (hI : ∀ i ∈ I, i ≤ T.P*T.w) (hJ : ∀ j ∈ J, j ≤ T.P*T.B) (hK : ∀ i ∈ I, K i ⊆ Finset.range (T.P*T.B)) (hL : ∀ j ∈ J, L j ⊆ Finset.range (T.P*T.w))
    (col : ∀ i ∈ I, ∀ z : ℝ, dn i ≤ z → z ≤ up i → (![(i:ℝ)/T.P, z/T.P] : Plane) ∈ tile.closedSet)
    (row : ∀ j ∈ J, ∀ z : ℝ, lf j ≤ z → z ≤ rt j → (![z/T.P, (j:ℝ)/T.P] : Plane) ∈ tile.closedSet)
    (enough : (T.one:ℝ) ≤ ∑ i ∈ I, ∑ k ∈ K i, (T.v i k : ℝ) * (min ((k:ℝ)+1) (up i) - max (k:ℝ) (dn i)) +
      ∑ j ∈ J, ∑ k ∈ L j, (T.h j k : ℝ) * (min ((k:ℝ)+1) (rt j) - max (k:ℝ) (lf j))) : 1 ≤ T.measure tile.closedSet := by
  have one : (0:ℝ) < T.one := by exact_mod_cast hone
  have pos : (0:ℝ) < T.P := by exact_mod_cast hP
  have first := lines_pay hP (T.P*T.w+1) (T.P*T.B) T.v (colAt T.P tile.closedSet) I K dn up
    (fun i mem => Finset.mem_range.mpr (Nat.lt_succ_of_le (hI i mem))) hK col
  have second := lines_pay hP (T.P*T.B+1) (T.P*T.w) T.h (rowAt T.P tile.closedSet) J L lf rt
    (fun j mem => Finset.mem_range.mpr (Nat.lt_succ_of_le (hJ j mem))) hL row
  rw [T.measure_apply, T.mass_apply (measurable_tile tile)]
  exact scaled_one pos one enough first second

/-! ### Mirror images -/

/-- A mirrored set on a line. -/
theorem tick_reflect {P : ℕ} (hP : 0 < P) (n : ℕ) {R : Set ℝ} (meas : MeasurableSet R) {k : ℕ} (inside : k < P*n) :
    volume ((fun y : ℝ => (n:ℝ) - y) ⁻¹' R ∩ tickOf P k) = volume (R ∩ tickOf P (P*n-1-k)) := by
  have pos : (0:ℝ) < P := by exact_mod_cast hP
  have index : ((P*n-1-k : ℕ) : ℝ) = (P:ℝ)*(n:ℝ) - 1 - k := by
    rw [Nat.sub_sub, Nat.cast_sub (by omega)]
    push_cast
    ring
  have lowEnd : ((P*n-1-k : ℕ) : ℝ)/P = (n:ℝ) - ((k:ℝ)+1)/P := by
    rw [index, eq_sub_iff_add_eq, ← add_div, div_eq_iff pos.ne']
    ring
  have highEnd : (((P*n-1-k : ℕ) : ℝ)+1)/P = (n:ℝ) - (k:ℝ)/P := by
    rw [index, eq_sub_iff_add_eq, ← add_div, div_eq_iff pos.ne']
    ring
  have regular : MeasurableSet (R ∩ tickOf P (P*n-1-k)) := meas.inter measurableSet_Ico
  rw [← (Measure.measurePreserving_sub_left volume (n:ℝ)).measure_preimage regular.nullMeasurableSet]
  refine measure_congr (Filter.eventuallyEq_set.mpr ?_)
  filter_upwards [away ((k:ℝ)/P), away (((k:ℝ)+1)/P)] with y h0 h1
  constructor
  · rintro ⟨mem, low, high⟩
    have low' : (k:ℝ)/P ≤ y := low
    have high' : y < ((k:ℝ)+1)/P := high
    have strict : (k:ℝ)/P < y := lt_of_le_of_ne low' (Ne.symm h0)
    refine ⟨mem, ?_, ?_⟩
    · show ((P*n-1-k : ℕ) : ℝ)/P ≤ (n:ℝ) - y
      rw [lowEnd]; linarith
    · show (n:ℝ) - y < (((P*n-1-k : ℕ) : ℝ)+1)/P
      rw [highEnd]; linarith
  · rintro ⟨mem, low, high⟩
    have low' : ((P*n-1-k : ℕ) : ℝ)/P ≤ (n:ℝ) - y := low
    have high' : (n:ℝ) - y < (((P*n-1-k : ℕ) : ℝ)+1)/P := high
    rw [lowEnd] at low'
    rw [highEnd] at high'
    have up : y ≤ ((k:ℝ)+1)/P := by linarith
    refine ⟨mem, ?_, lt_of_le_of_ne up h1⟩
    show (k:ℝ)/P ≤ y
    linarith

/-- The line number `i` and its mirror image. -/
theorem line_reflect {P n i : ℕ} (hP : 0 < P) (inside : i ≤ P*n) : ((P*n-i : ℕ) : ℝ)/P = (n:ℝ) - (i:ℝ)/P := by
  have pos : (0:ℝ) < P := by exact_mod_cast hP
  rw [Nat.cast_sub inside, eq_sub_iff_add_eq, ← add_div, div_eq_iff pos.ne']
  push_cast
  ring

/-- The table weighs a set and its left-right mirror image alike. -/
theorem Pitch.mirror_x (T : Pitch) (sym : T.Mirrored) (hP : 0 < T.P) {S : Set Plane} (meas : MeasurableSet S) :
    T.measure (leftRight T.w ⁻¹' S) = T.measure S := by
  have shifted : MeasurableSet (leftRight (T.w:ℝ) ⁻¹' S) := (leftRight_preserves _).measurable meas
  have cols : ∀ i ≤ T.P*T.w, colAt T.P (leftRight T.w ⁻¹' S) i = colAt T.P S (T.P*T.w-i) := by
    intro i hi
    ext y
    show (![(T.w:ℝ) - (i:ℝ)/T.P, y] : Plane) ∈ S ↔ (![((T.P*T.w-i : ℕ) : ℝ)/T.P, y] : Plane) ∈ S
    rw [line_reflect hP hi]
  have one : ∑ i ∈ Finset.range (T.P*T.w+1), ∑ k ∈ Finset.range (T.P*T.B), ((T.v i k : ℕ) : ENNReal) *
        volume (colAt T.P (leftRight T.w ⁻¹' S) i ∩ tickOf T.P k) =
      ∑ i ∈ Finset.range (T.P*T.w+1), ∑ k ∈ Finset.range (T.P*T.B), ((T.v i k : ℕ) : ENNReal) * volume (colAt T.P S i ∩ tickOf T.P k) := by
    rw [← Finset.sum_range_reflect (fun i => ∑ k ∈ Finset.range (T.P*T.B), ((T.v i k : ℕ) : ENNReal) * volume (colAt T.P S i ∩ tickOf T.P k))]
    refine Finset.sum_congr rfl fun i mem => ?_
    have hi := Nat.lt_succ_iff.mp (Finset.mem_range.mp mem)
    have e : T.P*T.w+1-1-i = T.P*T.w-i := by omega
    show _ = ∑ k ∈ Finset.range (T.P*T.B), ((T.v (T.P*T.w+1-1-i) k : ℕ) : ENNReal) * volume (colAt T.P S (T.P*T.w+1-1-i) ∩ tickOf T.P k)
    rw [e, cols i hi]
    exact Finset.sum_congr rfl fun k hk => by rw [sym.vx i hi k (Finset.mem_range.mp hk)]
  have two : ∑ j ∈ Finset.range (T.P*T.B+1), ∑ k ∈ Finset.range (T.P*T.w), ((T.h j k : ℕ) : ENNReal) *
        volume (rowAt T.P (leftRight T.w ⁻¹' S) j ∩ tickOf T.P k) =
      ∑ j ∈ Finset.range (T.P*T.B+1), ∑ k ∈ Finset.range (T.P*T.w), ((T.h j k : ℕ) : ENNReal) * volume (rowAt T.P S j ∩ tickOf T.P k) := by
    refine Finset.sum_congr rfl fun j mem => ?_
    have hj := Nat.lt_succ_iff.mp (Finset.mem_range.mp mem)
    rw [← Finset.sum_range_reflect (fun k => ((T.h j k : ℕ) : ENNReal) * volume (rowAt T.P S j ∩ tickOf T.P k))]
    refine Finset.sum_congr rfl fun k mem => ?_
    have hk := Finset.mem_range.mp mem
    rw [sym.hx j hj k hk, ← tick_reflect hP T.w (measurable_rowAt T.P meas j) hk]
    rfl
  rw [T.measure_apply, T.measure_apply, T.mass_apply shifted, T.mass_apply meas, one, two]

/-- The table weighs a set and its upside-down mirror image alike. -/
theorem Pitch.mirror_y (T : Pitch) (sym : T.Mirrored) (hP : 0 < T.P) {S : Set Plane} (meas : MeasurableSet S) :
    T.measure (upDown T.B ⁻¹' S) = T.measure S := by
  have shifted : MeasurableSet (upDown (T.B:ℝ) ⁻¹' S) := (upDown_preserves _).measurable meas
  have rows : ∀ j ≤ T.P*T.B, rowAt T.P (upDown T.B ⁻¹' S) j = rowAt T.P S (T.P*T.B-j) := by
    intro j hj
    ext x
    show (![x, (T.B:ℝ) - (j:ℝ)/T.P] : Plane) ∈ S ↔ (![x, ((T.P*T.B-j : ℕ) : ℝ)/T.P] : Plane) ∈ S
    rw [line_reflect hP hj]
  have one : ∑ i ∈ Finset.range (T.P*T.w+1), ∑ k ∈ Finset.range (T.P*T.B), ((T.v i k : ℕ) : ENNReal) *
        volume (colAt T.P (upDown T.B ⁻¹' S) i ∩ tickOf T.P k) =
      ∑ i ∈ Finset.range (T.P*T.w+1), ∑ k ∈ Finset.range (T.P*T.B), ((T.v i k : ℕ) : ENNReal) * volume (colAt T.P S i ∩ tickOf T.P k) := by
    refine Finset.sum_congr rfl fun i mem => ?_
    have hi := Nat.lt_succ_iff.mp (Finset.mem_range.mp mem)
    rw [← Finset.sum_range_reflect (fun k => ((T.v i k : ℕ) : ENNReal) * volume (colAt T.P S i ∩ tickOf T.P k))]
    refine Finset.sum_congr rfl fun k mem => ?_
    have hk := Finset.mem_range.mp mem
    rw [sym.vy i hi k hk, ← tick_reflect hP T.B (measurable_colAt T.P meas i) hk]
    rfl
  have two : ∑ j ∈ Finset.range (T.P*T.B+1), ∑ k ∈ Finset.range (T.P*T.w), ((T.h j k : ℕ) : ENNReal) *
        volume (rowAt T.P (upDown T.B ⁻¹' S) j ∩ tickOf T.P k) =
      ∑ j ∈ Finset.range (T.P*T.B+1), ∑ k ∈ Finset.range (T.P*T.w), ((T.h j k : ℕ) : ENNReal) * volume (rowAt T.P S j ∩ tickOf T.P k) := by
    rw [← Finset.sum_range_reflect (fun j => ∑ k ∈ Finset.range (T.P*T.w), ((T.h j k : ℕ) : ENNReal) * volume (rowAt T.P S j ∩ tickOf T.P k))]
    refine Finset.sum_congr rfl fun j mem => ?_
    have hj := Nat.lt_succ_iff.mp (Finset.mem_range.mp mem)
    have e : T.P*T.B+1-1-j = T.P*T.B-j := by omega
    show _ = ∑ k ∈ Finset.range (T.P*T.w), ((T.h (T.P*T.B+1-1-j) k : ℕ) : ENNReal) * volume (rowAt T.P S (T.P*T.B+1-1-j) ∩ tickOf T.P k)
    rw [e, rows j hj]
    exact Finset.sum_congr rfl fun k hk => by rw [sym.hy j hj k (Finset.mem_range.mp hk)]
  rw [T.measure_apply, T.measure_apply, T.mass_apply shifted, T.mass_apply meas, one, two]

set_option linter.unusedVariables false in
/-- **The fold**: a table that equals its mirror images is a cover if it pays the tiles with the centre in the left half and the angle from 0 to 45 degrees,
`σ = tan (angle)`. -/
theorem Pitch.fold (T : Pitch) (sym : T.Mirrored) (hP : 0 < T.P) (hw : 0 < T.w) (hB : 0 < T.B)
    (near : ∀ (tile : USq) (σ : ℝ), tile.closedSet ⊆ rect ![(T.w:ℝ), (T.B:ℝ)] → tile.x ≤ (T.w:ℝ)/2 → 0 ≤ σ → σ ≤ 1 → 0 < Real.cos tile.angle →
      Real.sin tile.angle = σ * Real.cos tile.angle → 1 ≤ T.measure tile.closedSet) : IsRectCover ![(T.w:ℝ), (T.B:ℝ)] T.measure := by
  intro tile fits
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
        exact T.mirror_x sym hP (measurable_tile tile)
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
      · rw [half_closed, T.mirror_x sym hP ((upDown_preserves _).measurable (measurable_tile next)),
          T.mirror_y sym hP (measurable_tile next), m2]
      · show (T.w:ℝ) - next.x ≤ (T.w:ℝ)/2
        linarith
  obtain ⟨body, fb, mb, left, sp, sc⟩ := folded
  have circle := Real.cos_sq_add_sin_sq body.angle
  have positive : 0 < Real.cos body.angle := by
    by_contra! bad
    have c0 : Real.cos body.angle = 0 := le_antisymm bad (sp.trans sc)
    have s0 : Real.sin body.angle = 0 := le_antisymm (sc.trans c0.le) sp
    rw [c0, s0] at circle
    norm_num at circle
  rw [← mb]
  exact near body (Real.sin body.angle / Real.cos body.angle) fb left (div_nonneg sp positive.le) ((div_le_one positive).mpr sc) positive
    (div_mul_cancel₀ _ positive.ne').symm

/-! ### The whole mass -/

theorem tick_volume (P k : ℕ) (R : Set ℝ) : volume (R ∩ tickOf P k) ≤ ENNReal.ofReal (1/P) := by
  refine (measure_mono inter_subset_right).trans (le_of_eq ?_)
  unfold tickOf
  rw [Real.volume_Ico]
  congr 1
  ring

theorem lines_weigh (P N M : ℕ) (d : ℕ → ℕ → ℕ) (R : ℕ → Set ℝ) :
    ∑ i ∈ Finset.range N, ∑ k ∈ Finset.range M, ((d i k : ℕ) : ENNReal) * volume (R i ∩ tickOf P k) ≤
      ((∑ i ∈ Finset.range N, ∑ k ∈ Finset.range M, d i k : ℕ) : ENNReal) * ENNReal.ofReal (1/P) := by
  rw [Nat.cast_sum, Finset.sum_mul]
  refine Finset.sum_le_sum fun i _ => ?_
  rw [Nat.cast_sum, Finset.sum_mul]
  exact Finset.sum_le_sum fun k _ => mul_le_mul le_rfl (tick_volume P k (R i)) zero_le zero_le

/-- **The weight**: a cover whose masses sum to less than `(w B - d) one` is a light cover. -/
theorem Pitch.light (T : Pitch) (hP : 0 < T.P) (hone : 0 < T.one) {d : ℕ} (cover : IsRectCover ![(T.w:ℝ), (T.B:ℝ)] T.measure)
    (less : ∑ i ∈ Finset.range (T.P*T.w+1), ∑ k ∈ Finset.range (T.P*T.B), T.v i k + ∑ j ∈ Finset.range (T.P*T.B+1), ∑ k ∈ Finset.range (T.P*T.w), T.h j k
      < (T.w*T.B-d) * T.one) : LightCover T.w T.B d := by
  refine ⟨T.measure, cover, ?_⟩
  have one : (0:ℝ) < T.one := by exact_mod_cast hone
  have pos : (0:ℝ) < T.P := by exact_mod_cast hP
  have first := lines_weigh T.P (T.P*T.w+1) (T.P*T.B) T.v (colAt T.P univ)
  have second := lines_weigh T.P (T.P*T.B+1) (T.P*T.w) T.h (rowAt T.P univ)
  generalize ∑ i ∈ Finset.range (T.P*T.w+1), ∑ k ∈ Finset.range (T.P*T.B), T.v i k = V at first less
  generalize ∑ j ∈ Finset.range (T.P*T.B+1), ∑ k ∈ Finset.range (T.P*T.w), T.h j k = H at second less
  have room : 0 < T.w*T.B-d := by
    refine Nat.pos_of_ne_zero fun zero => ?_
    rw [zero, Nat.zero_mul] at less
    exact absurd less (Nat.not_lt_zero _)
  have roomR : (0:ℝ) < ((T.w*T.B-d : ℕ) : ℝ) := by exact_mod_cast room
  have value : (T.P:ℝ)/T.one * (((V+H : ℕ) : ℝ) * (1/T.P)) = ((V+H : ℕ) : ℝ)/T.one := by
    rw [mul_one_div, div_mul_div_comm, mul_comm (T.one:ℝ) (T.P:ℝ), mul_div_mul_left _ _ pos.ne']
  have whole : T.measure (rect ![(T.w:ℝ), (T.B:ℝ)]) ≤ ENNReal.ofReal (((V+H : ℕ) : ℝ)/T.one) := by
    calc T.measure (rect ![(T.w:ℝ), (T.B:ℝ)]) ≤ T.measure univ := measure_mono (subset_univ _)
      _ = ENNReal.ofReal ((T.P:ℝ)/T.one) * T.mass univ := T.measure_apply _
      _ ≤ ENNReal.ofReal ((T.P:ℝ)/T.one) * (((V+H : ℕ) : ENNReal) * ENNReal.ofReal (1/T.P)) := by
          rw [T.mass_apply MeasurableSet.univ, Nat.cast_add, add_mul]
          exact mul_le_mul le_rfl (add_le_add first second) zero_le zero_le
      _ = ENNReal.ofReal (((V+H : ℕ) : ℝ)/T.one) := by
          rw [← ENNReal.ofReal_natCast (V+H), ← ENNReal.ofReal_mul (Nat.cast_nonneg _), ← ENNReal.ofReal_mul (div_pos pos one).le, value]
  have cast : ((V+H : ℕ) : ℝ) < ((T.w*T.B-d : ℕ) : ℝ) * T.one := by exact_mod_cast less
  refine whole.trans_lt ?_
  rw [← ENNReal.ofReal_natCast (T.w*T.B-d)]
  exact (ENNReal.ofReal_lt_ofReal_iff roomR).mpr ((div_lt_iff₀ one).mpr cast)

/-! ### The walls -/

set_option linter.unusedVariables false in
/-- The centre of a tile inside the rectangle keeps the distance `(cos + sin) / 2` from the four walls. -/
theorem tile_walls {a b : ℝ} (tile : USq) (fits : tile.closedSet ⊆ rect ![a, b]) (c : 0 < Real.cos tile.angle) (s : 0 ≤ Real.sin tile.angle) :
    (Real.cos tile.angle + Real.sin tile.angle)/2 ≤ tile.x ∧ tile.x ≤ a - (Real.cos tile.angle + Real.sin tile.angle)/2 ∧
    (Real.cos tile.angle + Real.sin tile.angle)/2 ≤ tile.y ∧ tile.y ≤ b - (Real.cos tile.angle + Real.sin tile.angle)/2 := by
  have plus : |(1/2 : ℝ)| ≤ 1/2 := by rw [abs_of_pos (by norm_num : (0:ℝ) < 1/2)]
  have minus : |(-(1/2) : ℝ)| ≤ 1/2 := by rw [abs_neg]; exact plus
  have point (e f : ℝ) (he : |e| ≤ 1/2) (hf : |f| ≤ 1/2) :
      (0 ≤ tile.x + e * Real.cos tile.angle - f * Real.sin tile.angle ∧
        tile.x + e * Real.cos tile.angle - f * Real.sin tile.angle ≤ a) ∧
      (0 ≤ tile.y + e * Real.sin tile.angle + f * Real.cos tile.angle ∧
        tile.y + e * Real.sin tile.angle + f * Real.cos tile.angle ≤ b) := by
    have mem : (![tile.x + e * Real.cos tile.angle - f * Real.sin tile.angle,
        tile.y + e * Real.sin tile.angle + f * Real.cos tile.angle] : Plane) ∈ tile.closedSet :=
      (tile.mem_closedSet_iff_exists _).mpr ⟨e, f, he, hf, rfl, rfl⟩
    exact in_rect.mp (fits mem)
  have p1 := point (-(1/2)) (1/2) minus plus
  have p2 := point (1/2) (-(1/2)) plus minus
  have p3 := point (-(1/2)) (-(1/2)) minus minus
  have p4 := point (1/2) (1/2) plus plus
  refine ⟨?_, ?_, ?_, ?_⟩
  · linarith [p1.1.1]
  · linarith [p2.1.2]
  · linarith [p3.2.1]
  · linarith [p4.2.2]

#print axioms Pitch.pays
#print axioms Pitch.fold
#print axioms Pitch.light
#print axioms tile_walls
#print axioms Pitch.mirror_x

end SqPack.O1
