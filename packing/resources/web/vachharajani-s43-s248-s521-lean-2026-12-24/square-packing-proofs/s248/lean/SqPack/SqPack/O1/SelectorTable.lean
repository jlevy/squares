import SqPack.O1.PitchTable
import SqPack.O1.Selector

/-!
# Tables of lines and shifted rows

`Pitch` (PitchTable) puts masses on the ticks of grid lines.  `Shifted` puts masses on the ticks of columns and rows that may carry a shift: column `i` stands at the place
`vat i` with the shift `vs i`, row `j` at the height `hat j` with the shift `hs j` (`column`, `row` of `Selector`; shift 0 = an ordinary line).

* `Shifted.pays`    : if the tile claims the elements of the chosen columns and rows between two ends each, then the sum of (mass of a tick) × (length between the ends inside
  it) is a lower bound of what the tile claims; a tick that is missed may even count with a negative length;
* `Shifted.optimal` : a table that pays every tile of the `k × k` square and weighs less than `k² - d` gives `s(k² - d) = k`.

Nothing is assumed.
-/

open MeasureTheory Set

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

noncomputable section

namespace SqPack.O1

/-- Masses on the ticks of `m` columns and `n` rows, each with a place and a shift; a tick has the length `1/P`; `one` stands for the mass 1. -/
structure Shifted where
  P : ℕ
  w : ℕ
  B : ℕ
  one : ℕ
  m : ℕ
  n : ℕ
  vat : ℕ → ℝ
  vs : ℕ → ℝ
  hat : ℕ → ℝ
  hs : ℕ → ℝ
  v : ℕ → ℕ → ℕ
  h : ℕ → ℕ → ℕ

/-- An element of a table: column (`true`) or row, its number, the place on it. -/
abbrev Slot : Type := Bool × ℕ × ℝ

def Shifted.read (T : Shifted) (ω : Slot) : Plane → ℝ :=
  if ω.1 then column (T.vat ω.2.1) (T.vs ω.2.1) ω.2.2 else row (T.hat ω.2.1) (T.hs ω.2.1) ω.2.2

def Shifted.mass (T : Shifted) : Measure Slot :=
  (∑ i ∈ Finset.range T.m, ∑ k ∈ Finset.range (T.P*T.B),
    ((T.v i k : ℕ) : ENNReal) • ((volume : Measure ℝ).restrict (tickOf T.P k)).map (fun y : ℝ => ((true, i, y) : Slot))) +
  ∑ j ∈ Finset.range T.n, ∑ k ∈ Finset.range (T.P*T.w),
    ((T.h j k : ℕ) : ENNReal) • ((volume : Measure ℝ).restrict (tickOf T.P k)).map (fun x : ℝ => ((false, j, x) : Slot))

def Shifted.measure (T : Shifted) : Measure Slot := ENNReal.ofReal ((T.P:ℝ)/T.one) • T.mass

theorem measurable_slot (kind : Bool) (i : ℕ) : Measurable (fun y : ℝ => ((kind, i, y) : Slot)) :=
  measurable_const.prodMk (measurable_const.prodMk measurable_id)

/-- What a set of elements cuts from one column or row. -/
def cutAt (S : Set Slot) (kind : Bool) (i : ℕ) : Set ℝ := {y : ℝ | ((kind, i, y) : Slot) ∈ S}

theorem slots_apply {ι : Type*} (I : Finset ι) (f : ι → Measure Slot) (S : Set Slot) : (∑ i ∈ I, f i) S = ∑ i ∈ I, f i S := by
  classical
  induction I using Finset.induction_on with
  | empty => simp
  | insert i I fresh step => rw [Finset.sum_insert fresh, Finset.sum_insert fresh, Measure.add_apply, step]

theorem Shifted.mass_apply (T : Shifted) {S : Set Slot} (meas : MeasurableSet S) : T.mass S =
    (∑ i ∈ Finset.range T.m, ∑ k ∈ Finset.range (T.P*T.B), ((T.v i k : ℕ) : ENNReal) * volume (cutAt S true i ∩ tickOf T.P k)) +
    ∑ j ∈ Finset.range T.n, ∑ k ∈ Finset.range (T.P*T.w), ((T.h j k : ℕ) : ENNReal) * volume (cutAt S false j ∩ tickOf T.P k) := by
  unfold Shifted.mass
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

theorem Shifted.measure_apply (T : Shifted) (S : Set Slot) : T.measure S = ENNReal.ofReal ((T.P:ℝ)/T.one) * T.mass S := by
  unfold Shifted.measure
  rw [Measure.smul_apply, smul_eq_mul]

/-- **What makes a tile paid**, all lengths in ticks: chosen columns `I` and rows `J`, chosen ticks on them, two ends on each such that the tile claims every element between them,
and a sum that reaches `one`. -/
def Shifted.Paid (T : Shifted) (tile : USq) : Prop :=
  ∃ (I J : Finset ℕ) (K L : ℕ → Finset ℕ) (dn up lf rt : ℕ → ℝ), I ⊆ Finset.range T.m ∧ J ⊆ Finset.range T.n ∧
    (∀ i ∈ I, K i ⊆ Finset.range (T.P*T.B)) ∧ (∀ j ∈ J, L j ⊆ Finset.range (T.P*T.w)) ∧
    (∀ i ∈ I, ∀ z : ℝ, dn i ≤ z → z ≤ up i → Claims tile (column (T.vat i) (T.vs i) (z/T.P))) ∧
    (∀ j ∈ J, ∀ z : ℝ, lf j ≤ z → z ≤ rt j → Claims tile (row (T.hat j) (T.hs j) (z/T.P))) ∧
    (T.one:ℝ) ≤ ∑ i ∈ I, ∑ k ∈ K i, (T.v i k : ℝ) * (min ((k:ℝ)+1) (up i) - max (k:ℝ) (dn i)) +
      ∑ j ∈ J, ∑ k ∈ L j, (T.h j k : ℝ) * (min ((k:ℝ)+1) (rt j) - max (k:ℝ) (lf j))

/-- **What the chosen columns, rows and ticks pay.** -/
theorem Shifted.pays (T : Shifted) (hP : 0 < T.P) (hone : 0 < T.one) {tile : USq} (paid : T.Paid tile) :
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
theorem Shifted.weight (T : Shifted) (hP : 0 < T.P) (hone : 0 < T.one) {N : ℕ}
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
theorem Shifted.optimal (T : Shifted) (hP : 0 < T.P) (hone : 0 < T.one) {k d : ℕ} (few : d < k*k)
    (cover : ∀ tile : USq, tile.closedSet ⊆ rect ![(k:ℝ), (k:ℝ)] → T.Paid tile)
    (less : ∑ i ∈ Finset.range T.m, ∑ t ∈ Finset.range (T.P*T.B), T.v i t + ∑ j ∈ Finset.range T.n, ∑ t ∈ Finset.range (T.P*T.w), T.h j t < (k*k-d) * T.one) :
    IsOptimal (k*k-d) k :=
  isOptimal_of_selectors few (fun tile fit => T.pays hP hone (cover tile fit)) (T.weight hP hone less)

#print axioms Shifted.pays
#print axioms Shifted.optimal

end SqPack.O1
