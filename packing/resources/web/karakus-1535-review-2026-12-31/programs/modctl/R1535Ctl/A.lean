module

public import SquarePacking.SquareCovering.Basic

@[expose] public section

namespace R1535Ctl

-- Control, module form: a false statement closed by `sorry` in a `module` file, as the
-- source's files are. N(1) = 1, not 2.
theorem bad : SquarePacking.SquareCovering.number ⊤ 1 = 2 := sorry

-- One that depends on it, so the axiom is two steps away.
theorem worse : SquarePacking.SquareCovering.number ⊤ 1 + 1 = 3 := by
  rw [bad]

end R1535Ctl
