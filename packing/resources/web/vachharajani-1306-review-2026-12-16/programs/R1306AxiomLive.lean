/-
Control K5 of the stage 4 review of issue 1306: the axiom report of this lane's setup
shows a `sorry` and a declared axiom when there is one.
-/
import SqPack.Basic

namespace R1306

theorem k5_via_sorry : SqPack.Packable 3 1 := by sorry

axiom k5_declared : SqPack.Packable 3 1

theorem k5_via_axiom : SqPack.Packable 3 1 := k5_declared

#print axioms k5_via_sorry
#print axioms k5_via_axiom

end R1306
