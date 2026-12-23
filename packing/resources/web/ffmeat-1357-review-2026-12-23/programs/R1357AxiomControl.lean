/-
Control K6 of the stage 4 review of issue 1357: the axiom report of this setup is live.
It must name `sorryAx` for the first theorem and a compiler axiom for the second. This
file is elaborated without `-DwarningAsError`, since `sorry` is a warning.
-/
theorem k6_sorry : (2 : Nat) + 2 = 4 := by sorry

theorem k6_native : (List.range 1000).foldl (· + ·) 0 = 499500 := by decide +native

theorem k6_kernel : (List.range 100).foldl (· + ·) 0 = 4950 := by decide +kernel

#print axioms k6_sorry
#print axioms k6_native
#print axioms k6_kernel
