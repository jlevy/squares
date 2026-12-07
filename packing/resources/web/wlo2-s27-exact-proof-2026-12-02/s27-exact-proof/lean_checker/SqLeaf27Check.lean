/-
SqLeaf27Check -- `projRun27`, the check of a projection certificate of the s(27) lower bound (no Mathlib).

A projection certificate is a statement tree of packing-26-unit-squares (`SqCheck.TreeCheck`, commit
62c2534d67872d16757482f12a92a4a87c42ed75): a header (the rack of 27 squares, `rackHeaderOk`), no `RHALF`
and no `RBINS` lines, and a proof of cuts, splits and leaves `E` (`TStep.leaf`) and `G` (`TStep.hleaf`).
`projRun27 m c steps` walks it with the cached walk `treeRunFastG` of upstream and the leaf test
`leafOk27` (`SqLeaf27State.lean`, the corner test of `s27_opposite.py`).  It is the function that the
executable `sqproj` runs.  `lean27/Sq27/Proj.lean` proves that `projRun27 m c steps = .ok ()` gives
`SideGEH` for the class of the support `m`.
-/
import SqCheck.TreeFast
import SqLeaf27State
import SqLeaf27Header

namespace SqLeaf27

open SqCheck Sq26.Tree

/-- **The check of a projection certificate for the support `m`.** -/
def projRun27 (m : Nat) (c : Cert) (steps : List TStep) : Except (Nat × String) Unit :=
  if rackHeaderOk m c then treeRunFastG leafOk27 ⟨c, [], [], steps⟩
  else .error (steps.length + 1, "header is not the rack for the support")

end SqLeaf27
