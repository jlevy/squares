import R1543Ctl.A

-- Control: the guard of the source's verification/Axioms.lean, in a plain file that reaches
-- the theorem only through an import of a compiled `module`, as that file does. In this
-- toolchain `#print axioms` reads an imported theorem's axioms from what the compiler
-- recorded in the .olean, so this is the path every guard of the source takes. It must fail.
/-- info: 'R1543Ctl.worse' depends on axioms:
    [propext, Classical.choice, Quot.sound] -/
#guard_msgs (whitespace := lax) in
#print axioms R1543Ctl.worse
