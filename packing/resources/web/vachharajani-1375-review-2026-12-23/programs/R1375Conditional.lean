import SqPack.T3.Opus.Engine.Ranges
import SqPack.T3.Opus.Engine.Images
import SqPack.T3.FamilyTable

/-!
# Issue 1375, lane-r1375: the theorem for 38 squares from its evaluations, in the kernel

Written after the checker freeze, against the source's library at the pin.  The source's
`CellBase.lean` cannot be elaborated here: its command `sift` runs the search on 16,107
candidates, and its three theorems `tables`, `fineTables` and `stockWon` are closed by
`native_decide`.  This file takes those three as hypotheses, for any stock, and the
evaluation of every part as a fourth, and derives `IsOptimal 38 (6 + √2/2)` with the
source's own theorems.  The definitions `fine`, `tune`, `chartRule`, `boardRule`, `chart`,
`board`, `tries` and `last`, and the proofs of `chartOk`, `boardOk`, `triesOk` and `lastOk`,
are the lines of `CellBase.lean`, with `fineTables` as a hypothesis.

Nothing is evaluated by compiled code.  The 21 parts with a list of exceptions and the 24
parts that use `RestBase.strong` go another way in the source (`Rest<p>.lean`,
`Late<p>.lean`); `optimal_of_parts` covers them only through its hypothesis.
-/

set_option linter.style.longLine false
set_option maxRecDepth 100000
set_option maxHeartbeats 0

namespace SqPack.T3.Opus.R1375

open Engine

def fine : Cfg := makeCfg 512 (finer (finer gridS))
def tune : Tune := ⟨10000000, 60, 12⟩
def chartRule : Cfg → Hints → List ℕ → Run → Move := pickMove2 3000.0 59.0 2
def boardRule : Cfg → Hints → List ℕ → Run → Move := pickMove2 0.0 0.0 0
def chart (budget : ℕ) (word : UInt64) : Bool := strictBy chartRule fine tune word 61 budget 3
def board (budget : ℕ) (word : UInt64) : Bool := strictBy boardRule fine tune word 61 budget 3
def tries (budget : ℕ) (word : UInt64) : Bool := board budget word || (chart budget word || (others (board budget) word || others (chart budget) word))
def last (word : UInt64) : Bool := tries 21 word || (tries 101 word || board 1001 word)

section
variable (fineTables : CfgOk fine (midOf (finer (finer gridS))))
include fineTables

theorem chartOk (budget : ℕ) : AnyOk (chart budget) := strictBy_any fineTables tune 61 budget 3
theorem boardOk (budget : ℕ) : AnyOk (board budget) := strictBy_any fineTables tune 61 budget 3
theorem triesOk (budget : ℕ) : LastOk (tries budget) := by
  have all := last_or (last_of_any (boardOk fineTables budget)) (last_or (last_of_any (chartOk fineTables budget)) (last_or (others_last (boardOk fineTables budget)) (others_last (chartOk fineTables budget))))
  intro word name hit seven avoids
  intro side below tiles packing owner same model
  exact all word name hit seven avoids below tiles packing owner same model
theorem lastOk : LastOk last := by
  have all := last_or (triesOk fineTables 21) (last_or (triesOk fineTables 101) (last_of_any (boardOk fineTables 1001)))
  intro word name hit seven avoids
  intro side below tiles packing owner same model
  exact all word name hit seven avoids below tiles packing owner same model

end

/-- One part from its evaluation, as `Part<p>.lean` derives `paid_<p>`. -/
theorem part_of_evaluation {stock : Array UInt64} (tables : CfgOk cfg48 mid48)
    (fineTables : CfgOk fine (midOf (finer (finer gridS))))
    (stockWon : settles cfg48 61 302 stock = true) {p : ℕ}
    (won : blocks cfg48 61 302 stock last 12007 p (p + 1) = true) : PartsPaid 12007 p (p + 1) :=
  paid_of_blocks tables (gone_of_settles tables stockWon) (lastOk fineTables) won

/-- The join of all 12,007 parts, as `Join<j>.lean`, `RJoin<j>.lean` and `RCell38.lean` make it. -/
theorem optimal_of_parts (parts : ∀ p, p < 12007 → PartsPaid 12007 p (p + 1)) :
    IsOptimal 38 (6 + Real.sqrt 2 / 2) := by
  have upto : ∀ n, n ≤ 12007 → PartsPaid 12007 0 n := by
    intro n
    induction n with
    | zero =>
      intro _ name _ _ _ under
      exact absurd under (Nat.not_lt_zero _)
    | succ n ih =>
      intro h
      exact (ih (Nat.le_of_succ_le h)).join (parts n h)
  exact optimal_of_paid (by decide) (upto 12007 le_rfl)

/-- The theorem from two tables, one stock and 12,007 evaluations, all as hypotheses. -/
theorem conditional {stock : Array UInt64} (tables : CfgOk cfg48 mid48)
    (fineTables : CfgOk fine (midOf (finer (finer gridS))))
    (stockWon : settles cfg48 61 302 stock = true)
    (won : ∀ p, p < 12007 → blocks cfg48 61 302 stock last 12007 p (p + 1) = true) :
    IsOptimal 38 (6 + Real.sqrt 2 / 2) :=
  optimal_of_parts fun _ hp => part_of_evaluation tables fineTables stockWon (won _ hp)

/-- The upper half alone. -/
theorem upper : Packable 38 (6 + Real.sqrt 2 / 2) := FamilyTable.packable_38

end SqPack.T3.Opus.R1375

#print axioms SqPack.T3.Opus.R1375.lastOk
#print axioms SqPack.T3.Opus.R1375.part_of_evaluation
#print axioms SqPack.T3.Opus.R1375.optimal_of_parts
#print axioms SqPack.T3.Opus.R1375.conditional
#print axioms SqPack.T3.Opus.R1375.upper
#print axioms SqPack.T3.Rack38.rack_property
#print axioms SqPack.T3.DeWinterCensus63.optimal_of_canonical
#print axioms SqPack.T3.Opus.AngleWindow.bound_angle
#print axioms SqPack.T3.Opus.Engine.strictBy_any
#print axioms SqPack.T3.Opus.Engine.paid_of_blocks
#check @SqPack.T3.Rack38.rack_property
#check @SqPack.T3.Opus.AngleWindow.bound_angle
#check @SqPack.T3.Opus.R1375.conditional
