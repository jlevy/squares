import SqPack.Draft.R26CornerMeasure

noncomputable section

open MeasureTheory Set SqPack.Funded.AtomMeasure

namespace SqPack.Funded.Periodic.Mirrors

def bounded (size along normal : ℕ) (edges : List GridLayer) : Prop :=
  ∀ edge ∈ edges, edge.pos+normal ≤ 10*size ∧ edge.start+along+edge.len ≤ 10*size

def railFrom (size pos : ℕ) (reflect : Bool) := if reflect then 10*size-pos else pos
def partFrom (size part : ℕ) (reverse : Bool) := if reverse then 10*size-(part+1) else part

def live (size along normal rail part : ℕ) (reverse reflect : Bool) :=
  rail ≤ 10*size ∧ part < 10*size ∧ normal ≤ railFrom size rail reflect ∧ along ≤ partFrom size part reverse

instance (size along normal rail part : ℕ) (reverse reflect : Bool) : Decidable (live size along normal rail part reverse reflect) := by
  unfold live; infer_instance

theorem placed_coeff (size along normal : ℕ) (reverse reflect : Bool) (edges : List GridLayer)
    (valid : bounded size along normal edges) (rail part : ℕ) :
    table (edges.map (relocate size along normal reverse reflect)) (rail,part) =
    if live size along normal rail part reverse reflect then
      table edges (railFrom size rail reflect-normal,partFrom size part reverse-along) else 0 := by
  induction edges with
  | nil => simp [table]
  | cons edge rest ih =>
    obtain ⟨posBound,spanBound⟩ := valid edge (by simp)
    have tail : bounded size along normal rest := fun item mem => valid item (List.mem_cons_of_mem _ mem)
    simp only [List.map_cons,table,Finsupp.add_apply,at_edge,ih tail]
    cases reverse <;> cases reflect <;>
      simp only [live,railFrom,partFrom,relocate,Bool.false_eq_true,if_true,if_false] <;>
      split_ifs <;> omega

theorem place_equal {left right : List GridLayer} (same : table left = table right)
    (size along normal : ℕ) (reverse reflect : Bool) (leftFits : bounded size along normal left)
    (rightFits : bounded size along normal right) :
    table (left.map (relocate size along normal reverse reflect)) =
    table (right.map (relocate size along normal reverse reflect)) := by
  apply Finsupp.ext
  rintro ⟨rail,part⟩
  rw [placed_coeff _ _ _ _ _ _ leftFits,placed_coeff _ _ _ _ _ _ rightFits,same]

def westMate := tangent.map (relocate 13 0 0 true false)
def southMate := transverse.map (relocate 13 0 0 false true)

def inWindow (edges : List GridLayer) := edges.all fun edge => decide (edge.pos < 75 ∧ edge.start+edge.len ≤ 75)

def sameWindow (left right : List GridLayer) := (List.range 75).all fun rail =>
  let first := Near.atRail left rail
  let second := Near.atRail right rail
  (List.range 75).all fun part => Near.coefficient first part == Near.coefficient second part

theorem table_of_window {left right : List GridLayer} (lwin : inWindow left = true) (rwin : inWindow right = true)
    (same : sameWindow left right = true) : table left = table right := by
  apply Finsupp.ext
  rintro ⟨rail,part⟩
  by_cases window : rail < 75 ∧ part < 75
  · have row := List.all_eq_true.mp same rail (List.mem_range.mpr window.1)
    rw [Near.table_coefficient,Near.table_coefficient]
    exact beq_iff_eq.mp (List.all_eq_true.mp row part (List.mem_range.mpr window.2))
  · have contained (edges : List GridLayer) (check : inWindow edges = true) :
        ∀ edge ∈ edges, edge.pos < 75 ∧ edge.start+edge.len ≤ 75 :=
      fun edge mem => of_decide_eq_true (List.all_eq_true.mp check edge mem)
    rw [Near.outside _ (contained left lwin) _ _ window,Near.outside _ (contained right rwin) _ _ window]

set_option maxHeartbeats 0 in
set_option maxRecDepth 1000000 in
theorem template_checks : inWindow westMate = true ∧ inWindow tangent = true ∧
    inWindow southMate = true ∧ inWindow transverse = true ∧
    sameWindow westMate tangent = true ∧ sameWindow southMate transverse = true := by decide +kernel

theorem template_tables : table westMate = table tangent ∧ table southMate = table transverse := by
  obtain ⟨west,along,south,normal,first,second⟩ := template_checks
  exact ⟨table_of_window west along first, table_of_window south normal second⟩

theorem matching_pieces {left right : List GridLayer} (same : table left = table right)
    (size along normal : ℕ) (reverse reflect : Bool) (leftFits : bounded size along normal left)
    (rightFits : bounded size along normal right) :
    piece size along normal reverse reflect left = piece size along normal reverse reflect right := by
  have placed := place_equal same size along normal reverse reflect leftFits rightFits
  obtain ⟨horizontal,vertical⟩ := boards_of_coefficients (fun rail part => DFunLike.congr_fun placed (rail,part))
  exact congrArg₂ (· + ·) horizontal vertical

#print axioms placed_coeff
#print axioms template_tables
#print axioms matching_pieces

end SqPack.Funded.Periodic.Mirrors
