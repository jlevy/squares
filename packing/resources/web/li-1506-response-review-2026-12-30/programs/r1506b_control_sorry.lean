import SquarePacking
-- control: the source's guard form (SquarePacking/Axioms.lean) must refuse a theorem that
-- rests on sorryAx. The statement is false: the bound with 10^9 in place of c_phase1.
theorem r1506b_control (k : ℕ) (hk : 2 ≤ k) :
    (10 : ℝ) ^ 9 * (k : ℝ) ^ ((3 : ℝ) / 8) ≤ (SquarePacking.standardDeficiency k : ℝ) + 1 := sorry
/-- info: 'r1506b_control' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms r1506b_control
