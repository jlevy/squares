module

public import SquarePacking.Basic

@[expose] public section

namespace R1506bCtl

-- control, module form: a false statement closed by sorry in a `module` file, as the
-- source's files are.
theorem bad : (1 : ℝ) = 2 := sorry

-- and one that depends on it, so the axiom is two steps away.
theorem worse : (2 : ℝ) = 4 := by
  have h := bad
  linarith

end R1506bCtl
