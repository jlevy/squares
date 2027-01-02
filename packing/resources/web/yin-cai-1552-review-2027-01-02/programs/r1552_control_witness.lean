import SquarePackingAsymptotic.SubIntegerLayouts1

/-!
Lane r1552 (think-ffk2): controls on the source's kernel-checked witness of 72 squares.
Each `example` is one check. r1552_probe.sh makes one file per block from this one, the lines
down to `open` and the block, and runs `lean` on each. Block P must compile; blocks A to D
must stop at "Tactic `decide` proved that the proposition ... is false".
-/

open SquarePacking.BelowInteger SquarePacking.Records

-- BLOCK P: the source's check, restated: it must pass.
set_option maxRecDepth 100000 in
example : ok 89995628636000 r72 = true := by decide +kernel
-- END

-- BLOCK A: the side lowered by 10^-4 (10^9 units of 10^-13): a wall check must fail.
set_option maxRecDepth 100000 in
example : ok 89994628636000 r72 = true := by decide +kernel
-- END

-- BLOCK B: the second tile replaced by a copy of the first: the pair check must fail.
set_option maxRecDepth 100000 in
example : ok 89995628636000 (⟨5000000000005, 5000000000005, 0⟩ :: ⟨5000000000005, 5000000000005, 0⟩ :: r72.tail.tail) = true := by decide +kernel
-- END

-- BLOCK C: the first tile moved 10^-4 to the left, out of the box: its wall check must fail.
set_option maxRecDepth 100000 in
example : ok 89995628636000 (⟨4999000000005, 5000000000005, 0⟩ :: r72.tail) = true := by decide +kernel
-- END

-- BLOCK D: the list reversed, so not sorted by x: the order check must fail.
set_option maxRecDepth 100000 in
example : ok 89995628636000 r72.reverse = true := by decide +kernel
-- END

-- BLOCK E: the tightest test of the side: the least side, in units of 10^-13, at which the
-- source's own checker still accepts the 72 tiles is found by r1552_probe.sh by bisection
-- with this block, whose side is replaced.
set_option maxRecDepth 100000 in
example : ok SIDE r72 = true := by decide +kernel
-- END
