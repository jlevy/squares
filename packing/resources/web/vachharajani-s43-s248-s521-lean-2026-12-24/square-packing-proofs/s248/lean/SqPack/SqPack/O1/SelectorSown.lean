import SqPack.O1.SelectorFold

/-!
# Tables of masses on any families of selectors

`Shifted` (SelectorTable, SelectorFold) puts masses on the ticks of rows whose shift function bends once.  Nothing in the counting uses the kind of row: here column `i` and row `j` are ANY
families `col i z`, `row j z` of functions of the direction, `z` = the place on the row (text made by `work/opus/r41/mk_sown.py` from those two modules, with counted changes).

* `Sown.pays`, `Sown.optimal`      : a table that pays every tile of the `k × k` square and weighs less than `k² - d` gives `s(k² - d) = k`;
* `Sown.Square`, `Sown.fold`       : if a mirror and a quarter turn carry the table into itself, the tiles with the centre in the lower left quarter and an angle from 0 to 45 degrees decide;
* `Sown.optimal_of_corner`         : both together.

Nothing is assumed.
-/

open MeasureTheory Set

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

noncomputable section

namespace SqPack.O1

/-- Masses on the ticks of `m` columns and `n` rows; the element of column `i` at the place `z` is the selector `col i z`; a tick has the length `1/P`; `one` stands for the mass 1. -/
structure Sown where
  P : ℕ
  w : ℕ
  B : ℕ
  one : ℕ
  m : ℕ
  n : ℕ
  col : ℕ → ℝ → Plane → ℝ
  row : ℕ → ℝ → Plane → ℝ
  v : ℕ → ℕ → ℕ
  h : ℕ → ℕ → ℕ

def Sown.read (T : Sown) (ω : Slot) : Plane → ℝ := if ω.1 then T.col ω.2.1 ω.2.2 else T.row ω.2.1 ω.2.2

def Sown.mass (T : Sown) : Measure Slot :=
  (∑ i ∈ Finset.range T.m, ∑ k ∈ Finset.range (T.P*T.B),
    ((T.v i k : ℕ) : ENNReal) • ((volume : Measure ℝ).restrict (tickOf T.P k)).map (fun y : ℝ => ((true, i, y) : Slot))) +
  ∑ j ∈ Finset.range T.n, ∑ k ∈ Finset.range (T.P*T.w),
    ((T.h j k : ℕ) : ENNReal) • ((volume : Measure ℝ).restrict (tickOf T.P k)).map (fun x : ℝ => ((false, j, x) : Slot))

def Sown.measure (T : Sown) : Measure Slot := ENNReal.ofReal ((T.P:ℝ)/T.one) • T.mass

theorem Sown.mass_apply (T : Sown) {S : Set Slot} (meas : MeasurableSet S) : T.mass S =
    (∑ i ∈ Finset.range T.m, ∑ k ∈ Finset.range (T.P*T.B), ((T.v i k : ℕ) : ENNReal) * volume (cutAt S true i ∩ tickOf T.P k)) +
    ∑ j ∈ Finset.range T.n, ∑ k ∈ Finset.range (T.P*T.w), ((T.h j k : ℕ) : ENNReal) * volume (cutAt S false j ∩ tickOf T.P k) := by
  unfold Sown.mass
  rw [Measure.add_apply]
  congr 1
  · rw [slots_apply]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [slots_apply]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [Measure.smul_apply, smul_eq_mul, Measure.map_apply (measurable_slot true i) meas, Measure.restrict_apply (measurable_slot true i meas)]
    rfl
  · rw [slots_apply]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [slots_apply]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [Measure.smul_apply, smul_eq_mul, Measure.map_apply (measurable_slot false j) meas, Measure.restrict_apply (measurable_slot false j meas)]
    rfl

theorem Sown.measure_apply (T : Sown) (S : Set Slot) : T.measure S = ENNReal.ofReal ((T.P:ℝ)/T.one) * T.mass S := by
  unfold Sown.measure
  rw [Measure.smul_apply, smul_eq_mul]

/-- **What makes a tile paid**, all lengths in ticks: chosen columns `I` and rows `J`, chosen ticks on them, two ends on each such that the tile claims every element between them,
and a sum that reaches `one`. -/
def Sown.Paid (T : Sown) (tile : USq) : Prop :=
  ∃ (I J : Finset ℕ) (K L : ℕ → Finset ℕ) (dn up lf rt : ℕ → ℝ), I ⊆ Finset.range T.m ∧ J ⊆ Finset.range T.n ∧
    (∀ i ∈ I, K i ⊆ Finset.range (T.P*T.B)) ∧ (∀ j ∈ J, L j ⊆ Finset.range (T.P*T.w)) ∧
    (∀ i ∈ I, ∀ z : ℝ, dn i ≤ z → z ≤ up i → Claims tile (T.col i (z/T.P))) ∧
    (∀ j ∈ J, ∀ z : ℝ, lf j ≤ z → z ≤ rt j → Claims tile (T.row j (z/T.P))) ∧
    (T.one:ℝ) ≤ ∑ i ∈ I, ∑ k ∈ K i, (T.v i k : ℝ) * (min ((k:ℝ)+1) (up i) - max (k:ℝ) (dn i)) +
      ∑ j ∈ J, ∑ k ∈ L j, (T.h j k : ℝ) * (min ((k:ℝ)+1) (rt j) - max (k:ℝ) (lf j))

/-- **What the chosen columns, rows and ticks pay.** -/
theorem Sown.pays (T : Sown) (hP : 0 < T.P) (hone : 0 < T.one) {tile : USq} (paid : T.Paid tile) :
    ∃ part : Set Slot, MeasurableSet part ∧ (∀ ω ∈ part, Claims tile (T.read ω)) ∧ 1 ≤ T.measure part := by
  obtain ⟨I, J, K, L, dn, up, lf, rt, hI, hJ, hK, hL, col, line, enough⟩ := paid
  have one : (0:ℝ) < T.one := by exact_mod_cast hone
  have pos : (0:ℝ) < T.P := by exact_mod_cast hP
  have place : Measurable fun ω : Slot => ω.2.2 * (T.P:ℝ) := (measurable_snd.comp measurable_snd).mul_const _
  have index (f : ℕ → ℝ) : Measurable fun ω : Slot => f ω.2.1 := measurable_from_top.comp (measurable_fst.comp measurable_snd)
  have kindset (kind : Bool) : MeasurableSet {ω : Slot | ω.1 = kind} := measurable_fst (measurableSet_singleton kind)
  have chosen (X : Finset ℕ) : MeasurableSet {ω : Slot | ω.2.1 ∈ X} := (measurable_fst.comp measurable_snd) (X.measurableSet)
  let part : Set Slot := ({ω | ω.1 = true} ∩ ({ω | ω.2.1 ∈ I} ∩ ({ω | dn ω.2.1 ≤ ω.2.2*T.P} ∩ {ω | ω.2.2*T.P ≤ up ω.2.1}))) ∪
    ({ω | ω.1 = false} ∩ ({ω | ω.2.1 ∈ J} ∩ ({ω | lf ω.2.1 ≤ ω.2.2*T.P} ∩ {ω | ω.2.2*T.P ≤ rt ω.2.1})))
  have meas : MeasurableSet part :=
    ((kindset true).inter ((chosen I).inter ((measurableSet_le (index dn) place).inter (measurableSet_le place (index up))))).union
      ((kindset false).inter ((chosen J).inter ((measurableSet_le (index lf) place).inter (measurableSet_le place (index rt)))))
  refine ⟨part, meas, ?_, ?_⟩
  · rintro ⟨kind, i, y⟩ (⟨sort, mem, low, high⟩ | ⟨sort, mem, low, high⟩)
    · have here := col i mem (y*T.P) low high
      rw [mul_div_cancel_right₀ y pos.ne'] at here
      have sort' : kind = true := sort
      subst sort'
      exact here
    · have here := line i mem (y*T.P) low high
      rw [mul_div_cancel_right₀ y pos.ne'] at here
      have sort' : kind = false := sort
      subst sort'
      exact here
  · have first := lines_pay hP T.m (T.P*T.B) T.v (cutAt part true) I K dn up hI hK (fun i mem z low high =>
      Or.inl ⟨rfl, mem, by show dn i ≤ z/T.P*T.P; rwa [div_mul_cancel₀ z pos.ne'], by show z/T.P*T.P ≤ up i; rwa [div_mul_cancel₀ z pos.ne']⟩)
    have second := lines_pay hP T.n (T.P*T.w) T.h (cutAt part false) J L lf rt hJ hL (fun j mem z low high =>
      Or.inr ⟨rfl, mem, by show lf j ≤ z/T.P*T.P; rwa [div_mul_cancel₀ z pos.ne'], by show z/T.P*T.P ≤ rt j; rwa [div_mul_cancel₀ z pos.ne']⟩)
    rw [T.measure_apply, T.mass_apply meas]
    exact scaled_one pos one enough first second

/-- The whole mass of a table, from a sum of whole numbers. -/
theorem Sown.weight (T : Sown) (hP : 0 < T.P) (hone : 0 < T.one) {N : ℕ}
    (less : ∑ i ∈ Finset.range T.m, ∑ k ∈ Finset.range (T.P*T.B), T.v i k + ∑ j ∈ Finset.range T.n, ∑ k ∈ Finset.range (T.P*T.w), T.h j k < N * T.one) :
    T.measure univ < (N : ENNReal) := by
  have one : (0:ℝ) < T.one := by exact_mod_cast hone
  have pos : (0:ℝ) < T.P := by exact_mod_cast hP
  have first := lines_weigh T.P T.m (T.P*T.B) T.v (cutAt univ true)
  have second := lines_weigh T.P T.n (T.P*T.w) T.h (cutAt univ false)
  generalize ∑ i ∈ Finset.range T.m, ∑ k ∈ Finset.range (T.P*T.B), T.v i k = V at first less
  generalize ∑ j ∈ Finset.range T.n, ∑ k ∈ Finset.range (T.P*T.w), T.h j k = H at second less
  have room : 0 < N := by
    refine Nat.pos_of_ne_zero fun zero => ?_
    rw [zero, Nat.zero_mul] at less
    exact absurd less (Nat.not_lt_zero _)
  have roomR : (0:ℝ) < (N : ℝ) := by exact_mod_cast room
  have value : (T.P:ℝ)/T.one * (((V+H : ℕ) : ℝ) * (1/T.P)) = ((V+H : ℕ) : ℝ)/T.one := by
    rw [mul_one_div, div_mul_div_comm, mul_comm (T.one:ℝ) (T.P:ℝ), mul_div_mul_left _ _ pos.ne']
  have whole : T.measure univ ≤ ENNReal.ofReal (((V+H : ℕ) : ℝ)/T.one) := by
    calc T.measure univ = ENNReal.ofReal ((T.P:ℝ)/T.one) * T.mass univ := T.measure_apply _
      _ ≤ ENNReal.ofReal ((T.P:ℝ)/T.one) * (((V+H : ℕ) : ENNReal) * ENNReal.ofReal (1/T.P)) := by
          rw [T.mass_apply MeasurableSet.univ, Nat.cast_add, add_mul]
          exact mul_le_mul le_rfl (add_le_add first second) zero_le zero_le
      _ = ENNReal.ofReal (((V+H : ℕ) : ℝ)/T.one) := by
          rw [← ENNReal.ofReal_natCast (V+H), ← ENNReal.ofReal_mul (Nat.cast_nonneg _), ← ENNReal.ofReal_mul (div_pos pos one).le, value]
  have cast : ((V+H : ℕ) : ℝ) < (N : ℝ) * T.one := by exact_mod_cast less
  refine whole.trans_lt ?_
  rw [← ENNReal.ofReal_natCast N]
  exact (ENNReal.ofReal_lt_ofReal_iff roomR).mpr ((div_lt_iff₀ one).mpr cast)

/-- **A table with shifted rows that pays every tile of the `k × k` square and weighs less than `k² - d` gives `s(k² - d) = k`.** -/
theorem Sown.optimal (T : Sown) (hP : 0 < T.P) (hone : 0 < T.one) {k d : ℕ} (few : d < k*k)
    (cover : ∀ tile : USq, tile.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] → T.Paid tile)
    (less : ∑ i ∈ Finset.range T.m, ∑ t ∈ Finset.range (T.P*T.B), T.v i t + ∑ j ∈ Finset.range T.n, ∑ t ∈ Finset.range (T.P*T.w), T.h j t < (k*k-d) * T.one) :
    IsOptimal (k*k-d) k :=
  isOptimal_of_selectors few (fun tile fit => T.pays hP hone (cover tile fit)) (T.weight hP hone less)


variable {k : ℕ} {ρ : ℕ → ℕ}

theorem place_away {T : Sown} (hP : 0 < T.P) (z : ℝ) : (((T.P*k : ℕ) : ℝ) - z)/T.P = k - z/T.P := by
  have pos : (T.P:ℝ) ≠ 0 := by exact_mod_cast hP.ne'
  rw [Nat.cast_mul, sub_div, mul_div_cancel_left₀ _ pos]

/-! ### Symmetric tables -/

/-- The table belongs to the `k × k` square and is unchanged by its eight symmetries: columns and rows carry the same numbers; the row `ρ i` is the row `i` seen from above; every row is its
own mirror image; the four identities say what a mirror (left and right exchanged) and a quarter turn make of a column and of a row. -/
structure Sown.Square (T : Sown) (k : ℕ) (ρ : ℕ → ℕ) : Prop where
  w : T.w = k
  B : T.B = k
  lines : T.m = T.n
  both : ∀ i < T.n, ∀ t < T.P*k, T.v i t = T.h i t
  back : ∀ i < T.n, ρ i < T.n ∧ ρ (ρ i) = i
  flipCol : ∀ i < T.n, ∀ (z : ℝ) (v : Plane), T.col i z v = T.col (ρ i) z ![-v 0, v 1] + k * v 0
  flipRow : ∀ i < T.n, ∀ (z : ℝ) (v : Plane), T.row i z v = T.row i (k-z) ![-v 0, v 1] + k * v 0
  turnCol : ∀ i < T.n, ∀ (z : ℝ) (v : Plane), T.col i z v = T.row i (k-z) ![-v 1, v 0] + k * v 1
  turnRow : ∀ i < T.n, ∀ (z : ℝ) (v : Plane), T.row i z v = T.col (ρ i) z ![-v 1, v 0] + k * v 1
  twin : ∀ i < T.n, ∀ t < T.P*k, T.h (ρ i) t = T.h i t
  even : ∀ i < T.n, ∀ t < T.P*k, T.h i (T.P*k-1-t) = T.h i t

variable {T : Sown}

theorem Sown.paid_same {t t' : USq} (same : t.closedSet = t'.closedSet) (paid : T.Paid t) : T.Paid t' := by
  obtain ⟨I, J, K, L, dn, up, lf, rt, hI, hJ, hK, hL, col, line, enough⟩ := paid
  exact ⟨I, J, K, L, dn, up, lf, rt, hI, hJ, hK, hL, fun i mem z low high => claims_same same (col i mem z low high),
    fun j mem z low high => claims_same same (line j mem z low high), enough⟩

/-- Left and right exchanged. -/
theorem Sown.paid_flip (sym : T.Square k ρ) (hP : 0 < T.P) {tile : USq} (paid : T.Paid (flipTile k tile)) : T.Paid tile := by
  obtain ⟨I, J, K, L, dn, up, lf, rt, hI, hJ, hK, hL, col, line, enough⟩ := paid
  rw [sym.lines] at hI
  rw [sym.B] at hK
  rw [sym.w] at hL
  refine ⟨(Finset.range T.n).filter fun i => ρ i ∈ I, J, fun i => K (ρ i), fun j => (Finset.range (T.P*k)).filter fun t => T.P*k-1-t ∈ L j, fun i => dn (ρ i), fun i => up (ρ i),
    fun j => ((T.P*k : ℕ):ℝ) - rt j, fun j => ((T.P*k : ℕ):ℝ) - lf j, ?_, hJ, ?_, ?_, ?_, ?_, ?_⟩
  · rw [sym.lines]
    exact Finset.filter_subset _ _
  · intro i mem
    rw [sym.B]
    exact hK _ (Finset.mem_filter.mp mem).2
  · intro j _
    rw [sym.w]
    exact Finset.filter_subset _ _
  · intro i mem z low high
    obtain ⟨small, chosen⟩ := Finset.mem_filter.mp mem
    have less := Finset.mem_range.mp small
    exact claims_flip (fun v => sym.flipCol i less _ v) (col _ chosen z low high)
  · intro j mem z low high
    refine claims_flip (fun v => ?_) (line j mem (((T.P*k : ℕ):ℝ) - z) (by linarith) (by linarith))
    rw [place_away hP]
    exact sym.flipRow j (Finset.mem_range.mp (hJ mem)) _ v
  · have one := part_swap (f := T.v) (g := T.v) sym.back
      (fun i less t short => by rw [sym.both _ (sym.back i less).1 t short, sym.twin i less t short, sym.both i less t short]) hI hK dn up
    have two := part_back (f := T.h) (g := T.h) sym.even hJ hL lf rt
    unfold part at one two
    exact enough.trans (le_of_eq (congrArg₂ (· + ·) one.symm two.symm))

/-- A quarter turn. -/
theorem Sown.paid_quarter (sym : T.Square k ρ) (hP : 0 < T.P) {tile : USq} (paid : T.Paid (quarterTile k tile)) : T.Paid tile := by
  obtain ⟨I, J, K, L, dn, up, lf, rt, hI, hJ, hK, hL, col, line, enough⟩ := paid
  rw [sym.lines] at hI
  rw [sym.B] at hK
  rw [sym.w] at hL
  refine ⟨J, (Finset.range T.n).filter fun i => ρ i ∈ I, fun j => (Finset.range (T.P*k)).filter fun t => T.P*k-1-t ∈ L j, fun i => K (ρ i),
    fun j => ((T.P*k : ℕ):ℝ) - rt j, fun j => ((T.P*k : ℕ):ℝ) - lf j, fun i => dn (ρ i), fun i => up (ρ i), ?_, Finset.filter_subset _ _, ?_, ?_, ?_, ?_, ?_⟩
  · rw [sym.lines]
    exact hJ
  · intro j _
    rw [sym.B]
    exact Finset.filter_subset _ _
  · intro i mem
    rw [sym.w]
    exact hK _ (Finset.mem_filter.mp mem).2
  · intro j mem z low high
    have less := Finset.mem_range.mp (hJ mem)
    refine claims_quarter (fun v => ?_) (line j mem (((T.P*k : ℕ):ℝ) - z) (by linarith) (by linarith))
    rw [place_away hP]
    exact sym.turnCol j less _ v
  · intro i mem z low high
    obtain ⟨small, chosen⟩ := Finset.mem_filter.mp mem
    have less := Finset.mem_range.mp small
    exact claims_quarter (fun v => sym.turnRow i less _ v) (col _ chosen z low high)
  · have one := part_back (f := T.h) (g := T.v) (n := T.n) (N := T.P*k)
      (fun i less t short => by rw [sym.both i less _ (by omega), sym.even i less t short]) hJ hL lf rt
    have two := part_swap (f := T.v) (g := T.h) (N := T.P*k) sym.back (fun i less t short => by rw [sym.twin i less t short, sym.both i less t short]) hI hK dn up
    unfold part at one two
    rw [add_comm] at enough
    exact enough.trans (le_of_eq (congrArg₂ (· + ·) one.symm two.symm))

/-! ### The fold -/

/-- The tiles that decide: inside the square, the centre in the lower left quarter, the angle from 0 to 45 degrees. -/
def Sown.Corner (T : Sown) (k : ℕ) : Prop := ∀ tile : USq, tile.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] → tile.x ≤ (k:ℝ)/2 → tile.y ≤ (k:ℝ)/2 →
  0 ≤ Real.sin tile.angle → Real.sin tile.angle ≤ Real.cos tile.angle → T.Paid tile

theorem Sown.fold (sym : T.Square k ρ) (hP : 0 < T.P) (corner : T.Corner k) (tile : USq) (fits : tile.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)]) : T.Paid tile := by
  have west : ∀ t : USq, t.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] → 0 ≤ Real.sin t.angle → Real.sin t.angle ≤ Real.cos t.angle → t.x ≤ (k:ℝ)/2 → T.Paid t := by
    intro t inside zero less left
    rcases le_total t.y ((k:ℝ)/2) with low | high
    · exact corner t inside left low zero less
    · refine T.paid_quarter sym hP (corner (quarterTile k t) (quarter_inside inside) ?_ left zero less)
      show (k:ℝ) - t.y ≤ (k:ℝ)/2
      linarith
  have north : ∀ t : USq, t.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] → 0 ≤ Real.sin t.angle → Real.sin t.angle ≤ Real.cos t.angle → (k:ℝ)/2 ≤ t.y → T.Paid t := by
    intro t inside zero less high
    refine T.paid_quarter sym hP (west (quarterTile k t) (quarter_inside inside) zero less ?_)
    show (k:ℝ) - t.y ≤ (k:ℝ)/2
    linarith
  have half : ∀ t : USq, t.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] → 0 ≤ Real.sin t.angle → Real.sin t.angle ≤ Real.cos t.angle → T.Paid t := by
    intro t inside zero less
    rcases le_total t.x ((k:ℝ)/2) with left | right
    · exact west t inside zero less left
    · exact T.paid_quarter sym hP (north (quarterTile k t) (quarter_inside inside) zero less right)
  obtain ⟨first, e1, -, -, c1, s1⟩ := tile.exists_quadrant
  refine T.paid_same e1 ?_
  have inside : first.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] := by rw [e1]; exact fits
  rcases le_total (Real.sin first.angle) (Real.cos first.angle) with small | large
  · exact half first inside s1 small
  · refine T.paid_flip sym hP (half (flipTile k first) ?_ ?_ ?_)
    · intro p mem
      rw [flip_closed] at mem
      have image : leftRight k p ∈ first.closedSet := mem
      obtain ⟨⟨a, b⟩, c⟩ := in_rect.mp (inside image)
      have a' : 0 ≤ (k:ℝ) - p 0 := a
      have b' : (k:ℝ) - p 0 ≤ (k:ℝ) := b
      exact in_rect.mpr ⟨⟨by linarith, by linarith⟩, c⟩
    · show 0 ≤ Real.sin (Real.pi/2 - first.angle)
      rw [Real.sin_pi_div_two_sub]
      exact c1
    · show Real.sin (Real.pi/2 - first.angle) ≤ Real.cos (Real.pi/2 - first.angle)
      rw [Real.sin_pi_div_two_sub, Real.cos_pi_div_two_sub]
      exact large

/-- **A symmetric table that pays the tiles of one quarter with angles from 0 to 45 degrees and weighs less than `k² - d` gives `s(k² - d) = k`.** -/
theorem Sown.optimal_of_corner (T : Sown) (hP : 0 < T.P) (hone : 0 < T.one) {k d : ℕ} {ρ : ℕ → ℕ} (few : d < k*k) (sym : T.Square k ρ) (corner : T.Corner k)
    (less : ∑ i ∈ Finset.range T.m, ∑ t ∈ Finset.range (T.P*T.B), T.v i t + ∑ j ∈ Finset.range T.n, ∑ t ∈ Finset.range (T.P*T.w), T.h j t < (k*k-d) * T.one) :
    IsOptimal (k*k-d) k :=
  T.optimal hP hone few (Sown.fold sym hP corner) less

#print axioms Sown.pays
#print axioms Sown.fold
#print axioms Sown.optimal_of_corner

end SqPack.O1
