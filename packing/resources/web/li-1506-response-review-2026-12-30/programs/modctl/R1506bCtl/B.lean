module

public import R1506bCtl.A

-- control, module form: the guard of SquarePacking/Axioms.lean, word for word, in a `module`
-- file that reaches the theorem only through `public import`. It must fail.
/-- info: 'R1506bCtl.worse' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms R1506bCtl.worse
