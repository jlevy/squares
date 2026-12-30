import SqPack.Draft.R26Periodic

namespace SqPack.Funded.Periodic.Near

def localLayers : List GridLayer := corner ++ tangent ++ transverse ++
  tangent.map (relocate 15 10 0 false false) ++ transverse.map (relocate 15 0 10 false false) ++ integerWall

def original : List GridLayer := select 0 74 0 75

def atRail (edges : List GridLayer) (pos : ℕ) := edges.filter (fun edge => edge.pos == pos)

def coefficient (row : List GridLayer) (part : ℕ) := (row.map fun edge =>
  if edge.start ≤ part ∧ part < edge.start+edge.len then edge.units else 0).sum

def atInteger (pos : ℕ) (weights : ℕ → ℕ) (part : ℕ) := if pos = 70 then weights part else 0

def rowPass (pos : ℕ) : Bool :=
  let result := atRail localLayers pos
  let source := atRail original pos
  (List.range 75).all fun part =>
    coefficient result part + atInteger pos debit part == coefficient source part + atInteger pos credit part

set_option maxRecDepth 1000000 in
set_option maxHeartbeats 0 in
theorem checked : (List.range 75).all rowPass = true := by decide +kernel

theorem atom_identity (pos part : Fin 75) :
    coefficient (atRail localLayers pos) part + atInteger pos debit part =
      coefficient (atRail original pos) part + atInteger pos credit part := by
  have ok := List.all_eq_true.mp checked pos.val (List.mem_range.mpr pos.isLt)
  unfold rowPass at ok
  exact beq_iff_eq.mp (List.all_eq_true.mp ok part.val (List.mem_range.mpr part.isLt))

theorem loss_per_orientation : ((List.range 75).map debit).sum = 1592 := by decide +kernel

theorem comparison_budget : 2500*(29*999383734-2*1592) = 2500*29*999383514+7990000 := by decide +kernel

#print axioms atom_identity
#print axioms loss_per_orientation
#print axioms comparison_budget

end SqPack.Funded.Periodic.Near
