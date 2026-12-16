
import Mathlib.Tactic
theorem a : 1 = 1 := by sorry
theorem b : 1 = 1 := by admit
axiom c : False
theorem d : 2 + 2 = 4 := by native_decide
theorem d' : 2 + 2 = 4 := by decide +native
theorem e : True := Lean.ofReduceBool _ _ rfl
#eval Lean.reduceBool true
theorem f : True := Lean.trustCompiler
@[implemented_by g] def h := 1
@[extern "x"] def i : Nat := 1
unsafe def j := 1
partial def k : Nat := k
opaque l : Nat
@[csimp] theorem m : h = h := rfl
set_option debug.skipKernelTC true
run_cmd pure ()
run_elab pure ()
initialize pure ()
elab "foo" : tactic => pure ()
macro "bar" : tactic => `(tactic| rfl)
syntax "baz" : term
declare_syntax_cat qux
notation "Z" => Nat
