import SqPack.Draft.R26Transport
import Mathlib.Algebra.BigOperators.Finsupp.Basic

noncomputable section

open MeasureTheory

namespace SqPack.Funded.AtomMeasure

abbrev Key := ℕ × ℕ
abbrev Table := Key →₀ ℕ

def edgeTable (edge : GridLayer) : Table := ∑ offset ∈ Finset.range edge.len,
  Finsupp.single (edge.pos, edge.start+offset) edge.units

def table : List GridLayer → Table
  | [] => 0
  | edge :: rest => edgeTable edge + table rest

def atom (chart : ℝ → ℝ → Plane) (key : Key) :=
  Seam13.tracePiece (chart ((key.1:ℝ)/10)) key.2 (key.2+1)

def charge (chart : ℝ → ℝ → Plane) (key : Key) : ℕ →+ Measure Plane where
  toFun weight := ((10*weight : ℕ) : ENNReal) • atom chart key
  map_zero' := by simp
  map_add' left right := by simp only [Nat.mul_add, Nat.cast_add, add_smul]

def realize (chart : ℝ → ℝ → Plane) : Table →+ Measure Plane := Finsupp.liftAddHom (charge chart)

theorem at_edge (edge : GridLayer) (rail part : ℕ) : edgeTable edge (rail,part) =
    if edge.pos = rail ∧ edge.start ≤ part ∧ part < edge.start+edge.len then edge.units else 0 := by
  classical
  rw [edgeTable, Finsupp.finsetSum_apply]
  split_ifs with hit
  · obtain ⟨row,lower,upper⟩ := hit
    have located : edge.start+(part-edge.start) = part := by omega
    rw [Finset.sum_eq_single_of_mem (part-edge.start) (Finset.mem_range.mpr (by omega))]
    · simp [row,located]
    · intro offset mem other
      apply Finsupp.single_eq_of_ne'
      intro same
      have eq := congrArg Prod.snd same
      dsimp only at eq
      omega
  · apply Finset.sum_eq_zero
    intro offset mem
    apply Finsupp.single_eq_of_ne'
    intro same
    have row := congrArg Prod.fst same
    have loc := congrArg Prod.snd same
    have bound := Finset.mem_range.mp mem
    dsimp only at row loc
    exact hit ⟨row, by omega, by omega⟩

theorem at_key (edges : List GridLayer) (rail part : ℕ) : table edges (rail,part) = (edges.map fun edge =>
    if edge.pos = rail ∧ edge.start ≤ part ∧ part < edge.start+edge.len then edge.units else 0).sum := by
  induction edges with
  | nil => simp [table]
  | cons edge rest ih => simp [table,at_edge,ih]

theorem one_edge (chart : ℝ → ℝ → Plane) (meas : ∀ pos, Measurable (chart pos)) (edge : GridLayer) :
    realize chart (edgeTable edge) = ENNReal.ofReal edge.real.height •
      Seam13.tracePiece (chart edge.real.pos) edge.start (edge.start+edge.len) := by
  have height : ENNReal.ofReal edge.real.height = ((10*edge.units : ℕ) : ENNReal) := by
    have value : edge.real.height = ((10*edge.units : ℕ) : ℝ) := by simp [GridLayer.real]
    simp [value]
  rw [edgeTable, map_sum, Seam13.trace_atoms _ (meas _) _ _, height, Finset.smul_sum]
  apply Finset.sum_congr rfl
  intro offset mem
  exact Finsupp.liftAddHom_apply_single (charge chart) _ _

theorem horizontal (edges : List GridLayer) : realize hPoint (table edges) = hBoard (edges.map GridLayer.real) := by
  induction edges with
  | nil => simp [table,hBoard]
  | cons edge rest ih =>
    rw [table,map_add,one_edge _ measurable_hPoint,ih]
    simp only [hBoard,List.map_cons,List.sum_cons] <;> rfl

theorem vertical (edges : List GridLayer) : realize vPoint (table edges) = vBoard (edges.map GridLayer.real) := by
  induction edges with
  | nil => simp [table,vBoard]
  | cons edge rest ih =>
    rw [table,map_add,one_edge _ measurable_vPoint,ih]
    simp only [vBoard,List.map_cons,List.sum_cons] <;> rfl

theorem boards_of_coefficients {left right : List GridLayer} (same : ∀ rail part,
    table left (rail,part) = table right (rail,part)) :
    hBoard (left.map GridLayer.real) = hBoard (right.map GridLayer.real) ∧
    vBoard (left.map GridLayer.real) = vBoard (right.map GridLayer.real) := by
  have equal : table left = table right := Finsupp.ext fun key => same key.1 key.2
  exact ⟨(horizontal left).symm.trans ((congrArg (realize hPoint) equal).trans (horizontal right)),
    (vertical left).symm.trans ((congrArg (realize vPoint) equal).trans (vertical right))⟩

theorem filter_region (chart : ℝ → ℝ → Plane) (region : Set Plane) (keep : Key → Prop) [DecidablePred keep]
    (absent : ∀ key, ¬keep key → atom chart key region = 0) (profile : Table) :
    realize chart (profile.filter keep) region = realize chart profile region := by
  induction profile using Finsupp.induction with
  | zero => rw [Finsupp.filter_zero]
  | single_add key weight rest _ _ ih =>
    simp only [Finsupp.filter_add,map_add,Measure.add_apply,ih]
    by_cases kept : keep key
    · rw [Finsupp.filter_single_of_pos keep kept]
    · have vanished : realize chart (Finsupp.single key weight) region = 0 := by
        rw [realize,Finsupp.liftAddHom_apply_single]
        change (((10*weight : ℕ) : ENNReal) • atom chart key) region = 0
        rw [Measure.smul_apply,smul_eq_mul,absent key kept,mul_zero]
      rw [Finsupp.filter_single_of_neg keep kept,map_zero,FunLike.coe_zero,Pi.zero_apply,vanished]

theorem trace_off (line : ℝ → Plane) (meas : Measurable line) (first last : ℕ) {region : Set Plane}
    (regular : MeasurableSet region) (absent : ∀ value ∈ Set.Icc ((first:ℝ)/10) ((last:ℝ)/10), line value ∉ region) :
    Seam13.tracePiece line first last region = 0 := by
  rw [Seam13.tracePiece,Measure.map_apply meas regular,Measure.restrict_apply (meas regular)]
  have empty : line ⁻¹' region ∩ Set.Icc ((first:ℝ)/10) ((last:ℝ)/10) = ∅ :=
    Set.eq_empty_iff_forall_notMem.mpr fun value mem => absent value mem.2 mem.1
  rw [empty,measure_empty]

#print axioms at_key
#print axioms horizontal
#print axioms vertical
#print axioms boards_of_coefficients
#print axioms filter_region
#print axioms trace_off

end SqPack.Funded.AtomMeasure
