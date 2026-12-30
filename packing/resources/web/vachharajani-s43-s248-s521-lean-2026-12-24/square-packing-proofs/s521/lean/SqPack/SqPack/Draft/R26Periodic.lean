import SqPack.Draft.FundedData
import SqPack.Draft.R25CornerRepair
import SqPack.Draft.R25FundedSide

open MeasureTheory Set

namespace SqPack.Funded.Periodic

def select (minRail maxRail first last : ℕ) : List GridLayer :=
  (gridEdges Data.seeds).filterMap fun edge =>
    let left := max first edge.start
    let right := min last (edge.start + edge.len)
    if minRail ≤ edge.pos ∧ edge.pos ≤ maxRail ∧ left < right then
      some ⟨edge.pos, left, right-left, 29*edge.units⟩
    else none

def corner := select 0 60 0 60
def tangent := select 0 60 60 70
def transverse := select 61 69 0 60
def oldInteger := select 70 70 0 60

def debit : ℕ → ℕ
  | 0 => 424 | 10 => 405 | 20 => 386 | 30 => 135 | 50 => 242 | _ => 0

def credit : ℕ → ℕ
  | 9 => 405 | 19 => 386 | 29 => 135 | 49 => 242 | 57 => 424 | _ => 0

def integerUnits (idx : ℕ) := (oldInteger.map fun edge =>
  if edge.start ≤ idx ∧ idx < edge.start + edge.len then edge.units else 0).sum

def integerWall : List GridLayer := (List.range 60).map fun idx =>
  ⟨70, idx, 1, integerUnits idx + credit idx - debit idx⟩

def cost (edges : List GridLayer) := (edges.map GridLayer.weight).sum

set_option maxRecDepth 1000000 in
set_option maxHeartbeats 0 in
theorem template_costs : cost corner = 522355471995 ∧ cost tangent = 61816620864 ∧
    cost transverse = 59951545517 ∧ cost integerWall = 46431850497 := by decide +kernel

set_option maxRecDepth 1000000 in
set_option maxHeartbeats 0 in
theorem debits_funded : ∀ idx : Fin 60, debit idx ≤ integerUnits idx + credit idx := by decide +kernel

def relocate (size along normal : ℕ) (reverse reflect : Bool) (edge : GridLayer) : GridLayer :=
  {edge with pos := if reflect then 10*size-(edge.pos+normal) else edge.pos+normal,
             start := if reverse then 10*size-(edge.start+along+edge.len) else edge.start+along}

noncomputable def piece (size along normal : ℕ) (reverse reflect : Bool) (edges : List GridLayer) : Measure Plane :=
  let placed := (edges.map (relocate size along normal reverse reflect)).map GridLayer.real
  hBoard placed + vBoard placed

theorem piece_total (size along normal : ℕ) (reverse reflect : Bool) (edges : List GridLayer) :
    piece size along normal reverse reflect edges univ = 2*(cost edges : ENNReal) := by
  have same : ((edges.map (relocate size along normal reverse reflect)).map GridLayer.weight).sum = cost edges := by
    rw [List.map_map] <;> rfl
  simp only [piece, Measure.add_apply, hBoard_univ, vBoard_univ, layerList_weight, same, two_mul]

noncomputable def copies (family : ℕ → Measure Plane) : ℕ → Measure Plane
  | 0 => 0
  | count+1 => copies family count + family count

theorem copies_total {family : ℕ → Measure Plane} {mass : ENNReal} (same : ∀ idx, family idx univ = mass)
    (count : ℕ) : copies family count univ = (count : ENNReal)*mass := by
  induction count with
  | zero => simp [copies]
  | succ count ih => simp [copies, Measure.add_apply, ih, same, Nat.cast_succ, add_mul]

noncomputable def corners (size : ℕ) :=
  (piece size 0 0 false false corner + piece size 0 0 false true corner) +
  (piece size 0 0 true false corner + piece size 0 0 true true corner)

noncomputable def period (size idx : ℕ) :=
  (piece size (10*idx) 0 false false tangent + piece size (10*idx) 0 false true tangent) +
  (piece size 0 (10*idx) false false transverse + piece size 0 (10*idx) true false transverse)

noncomputable def rail (size idx : ℕ) :=
  piece size 0 (10*idx) false false integerWall + piece size 0 (10*idx) true false integerWall

noncomputable def lines (extra : ℕ) := corners (extra+15) + copies (period (extra+15)) (extra+3) +
  copies (rail (extra+15)) (extra+2)

def lineCost (extra : ℕ) := 29*(184093672724 + (extra+1)*23200002328)

theorem lines_total (extra : ℕ) : lines extra univ = (lineCost extra : ENNReal) := by
  obtain ⟨cornerCost, tangentCost, transverseCost, railCost⟩ := template_costs
  have periodTotal (idx : ℕ) : period (extra+15) idx univ = 4*(61816620864+59951545517 : ENNReal) := by
    simp only [period, Measure.add_apply, piece_total, tangentCost, transverseCost, Nat.cast_ofNat] <;> ring
  have railTotal (idx : ℕ) : rail (extra+15) idx univ = 4*(46431850497 : ENNReal) := by
    simp only [rail, Measure.add_apply, piece_total, railCost, Nat.cast_ofNat] <;> ring
  simp only [lines, Measure.add_apply, copies_total periodTotal, copies_total railTotal,
    corners, piece_total, cornerCost, Nat.cast_ofNat, lineCost, Nat.cast_mul, Nat.cast_add]
  ring

def unit : ℕ := 2500*29000002910
def subsidy : ℕ := 2500*(29000002910-29*999383514)
def patchCost (extra : ℕ) := 100*29000002910*(5*extra+17)^2
def padCost : ℕ := 4*(29000002910-29*999383514)*371^2

noncomputable def middle (extra : ℕ) :=
  rectArea (58/10) ((extra:ℝ)+15-58/10) (58/10) ((extra:ℝ)+15-58/10)

theorem middle_total (extra : ℕ) : (unit : ENNReal)*middle extra univ = (patchCost extra : ENNReal) := by
  let width : ℝ := (5*(extra:ℝ)+17)/5
  have span : (extra:ℝ)+15-58/10-58/10 = width := by dsimp [width]; ring
  have hw : 0 ≤ width := by dsimp [width]; positivity
  have value : (unit : ℝ)*(width*width) = (patchCost extra : ℝ) := by
    dsimp only [unit, patchCost, width]; push_cast; ring
  rw [middle, rectArea_total, span]
  calc
    _ = ENNReal.ofReal ((unit : ℝ)*(width*width)) := by
      simp [ENNReal.ofReal_mul (Nat.cast_nonneg unit), ENNReal.ofReal_mul hw]
    _ = _ := by simp [value]

theorem pads_total (size : ℝ) : (subsidy : ENNReal)*R25Repair.pads size univ = (padCost : ENNReal) := by
  have hw : 0 ≤ R25Repair.width := by norm_num [R25Repair.width]
  have value : (subsidy : ℝ)*(4*R25Repair.width^2) = (padCost : ℝ) := by norm_num [subsidy,padCost,R25Repair.width]
  rw [R25Repair.pads_total]
  calc
    _ = ENNReal.ofReal ((subsidy : ℝ)*(4*R25Repair.width^2)) := by
      simp [ENNReal.ofReal_mul (Nat.cast_nonneg subsidy), ENNReal.ofReal_pow hw,
        ENNReal.ofReal_mul (show (0:ℝ) ≤ 4 by norm_num)]
    _ = _ := by simp [value]

noncomputable def raw (extra : ℕ) : Measure Plane :=
  (2500 : ENNReal) • lines extra + (unit : ENNReal) • middle extra

noncomputable def paid (extra : ℕ) : Measure Plane :=
  raw extra + (subsidy : ENNReal) • R25Repair.pads ((extra:ℝ)+15)

def total (extra : ℕ) := 2500*lineCost extra + patchCost extra + padCost

theorem paid_total (extra : ℕ) : paid extra univ = (total extra : ENNReal) := by
  simp only [paid, raw, Measure.add_apply, Measure.smul_apply, smul_eq_mul, lines_total, middle_total,
    pads_total, total, Nat.cast_mul, Nat.cast_ofNat, Nat.cast_add]

theorem budget_exact (extra : ℕ) : total extra + 765430769744 = ((extra+15)^2-6)*unit := by
  have count : (extra+15)^2 = extra^2+30*extra+219+6 := by ring
  rw [count, Nat.add_sub_cancel]
  norm_num [total,lineCost,patchCost,padCost,unit] <;> ring

theorem budget (extra : ℕ) : total extra < ((extra+15)^2-6)*unit := by
  rw [← budget_exact]
  omega

theorem optimal_of_paid_floor (extra : ℕ)
    (cover : ∀ tile : USq, tile.closedSet ⊆ box ((extra+15:ℕ):ℝ) → (unit : ENNReal) ≤ paid extra tile.closedSet) :
    IsOptimal ((extra+15)^2-6) ((extra+15:ℕ):ℝ) :=
  isOptimal_of_funded_cover (size := extra+15) (by decide : 0 < unit)
    (by simpa [pow_two] using Nat.sub_le ((extra+15)^2) 6) (budget extra) (paid_total extra) cover

theorem optimal_of_wall_corner (extra : ℕ)
    (wall : ∀ tile : USq, tile.closedSet ⊆ box ((extra+15:ℕ):ℝ) → R25Repair.pureStrip ((extra:ℝ)+15) tile →
      (unit : ENNReal) ≤ raw extra tile.closedSet)
    (cornerFloor : ∀ tile : USq, tile.closedSet ⊆ box ((extra+15:ℕ):ℝ) → ¬ R25Repair.pureStrip ((extra:ℝ)+15) tile →
      ((2500*29*999383514:ℕ):ENNReal) ≤ raw extra tile.closedSet) : IsOptimal ((extra+15)^2-6) ((extra+15:ℕ):ℝ) := by
  apply optimal_of_paid_floor
  intro tile fits
  simp only [paid, Measure.add_apply, Measure.smul_apply, smul_eq_mul]
  by_cases pure : R25Repair.pureStrip ((extra:ℝ)+15) tile
  · exact (wall tile fits pure).trans le_self_add
  · have fits' : tile.closedSet ⊆ box ((extra:ℝ)+15) := by simpa using fits
    obtain ⟨east,north,inside⟩ := (R25Repair.chart fits').resolve_left pure
    have pad := R25Repair.covers_corner inside
    calc
      (unit : ENNReal) = ((2500*29*999383514:ℕ):ENNReal) + (subsidy : ENNReal)*1 := by norm_num [unit,subsidy]
      _ ≤ _ := add_le_add (cornerFloor tile fits pure) (mul_le_mul_of_nonneg_left pad zero_le)

#print axioms template_costs
#print axioms debits_funded
#print axioms lines_total
#print axioms paid_total
#print axioms budget_exact
#print axioms budget
#print axioms optimal_of_paid_floor
#print axioms optimal_of_wall_corner

end SqPack.Funded.Periodic
