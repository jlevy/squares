module

public import SquarePacking.Deficiency.StrictRectangle

@[expose] public section

namespace R1543Ctl

-- Control, module form: a false statement closed by `sorry` in a `module` file, as the
-- source's files are. nu(1, 1) = 0, not 1: no unit square fits a rectangle with both sides
-- below one.
theorem bad : SquarePacking.strictRectPackingNumber 1 1 = 1 := sorry

-- One that depends on it, so the axiom is two steps away.
theorem worse : SquarePacking.strictRectPackingNumber 1 1 + 1 = 2 := by
  rw [bad]

end R1543Ctl
