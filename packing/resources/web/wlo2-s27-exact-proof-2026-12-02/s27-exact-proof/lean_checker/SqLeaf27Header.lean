/-
SqLeaf27Header -- the header of a projection certificate: the rack of 27 squares (no Mathlib).

`rackHeaderOk m c` holds when the certificate `c` has the board `71339/12500`, the core half-side
`9999/20000`, the 32 marks of the rack of `Sq27/Marks.lean` (as fractions), and every assigned mark
lies in the support `m` (a bit mask of marks).  `lean27/Sq27/Proj.lean` proves that this is
`Sq27.HeaderOK27 m c`.
-/
import SqCheck.Core

namespace SqLeaf27

open SqCheck

def fracEq (a b : Frac) : Bool := a.n == b.n && a.d == b.d

/-- The 32 marks of the rack, as fractions, in the order of `marks27L`. -/
def rackMarks : List (Frac × Frac) :=
  [
    (⟨23589, 25000⟩, ⟨9, 10⟩), (⟨5933, 3125⟩, ⟨9, 10⟩),
    (⟨71339, 25000⟩, ⟨9, 10⟩), (⟨47607, 12500⟩, ⟨9, 10⟩),
    (⟨119089, 25000⟩, ⟨9, 10⟩), (⟨23303, 50000⟩, ⟨177, 100⟩),
    (⟨71053, 50000⟩, ⟨177, 100⟩), (⟨118803, 50000⟩, ⟨177, 100⟩),
    (⟨166553, 50000⟩, ⟨177, 100⟩), (⟨214303, 50000⟩, ⟨177, 100⟩),
    (⟨262053, 50000⟩, ⟨177, 100⟩), (⟨23589, 25000⟩, ⟨66, 25⟩),
    (⟨5933, 3125⟩, ⟨66, 25⟩), (⟨71339, 25000⟩, ⟨66, 25⟩),
    (⟨47607, 12500⟩, ⟨66, 25⟩), (⟨119089, 25000⟩, ⟨66, 25⟩),
    (⟨23589, 25000⟩, ⟨38339, 12500⟩), (⟨5933, 3125⟩, ⟨38339, 12500⟩),
    (⟨71339, 25000⟩, ⟨38339, 12500⟩), (⟨47607, 12500⟩, ⟨38339, 12500⟩),
    (⟨119089, 25000⟩, ⟨38339, 12500⟩), (⟨23303, 50000⟩, ⟨24607, 6250⟩),
    (⟨71053, 50000⟩, ⟨24607, 6250⟩), (⟨118803, 50000⟩, ⟨24607, 6250⟩),
    (⟨166553, 50000⟩, ⟨24607, 6250⟩), (⟨214303, 50000⟩, ⟨24607, 6250⟩),
    (⟨262053, 50000⟩, ⟨24607, 6250⟩), (⟨23589, 25000⟩, ⟨60089, 12500⟩),
    (⟨5933, 3125⟩, ⟨60089, 12500⟩), (⟨71339, 25000⟩, ⟨60089, 12500⟩),
    (⟨47607, 12500⟩, ⟨60089, 12500⟩), (⟨119089, 25000⟩, ⟨60089, 12500⟩)
  ]

def marksEq : List (Frac × Frac) → List (Frac × Frac) → Bool
  | [], [] => true
  | a :: as, b :: bs => fracEq a.1 b.1 && fracEq a.2 b.2 && marksEq as bs
  | _, _ => false

/-- The header is the rack, and every assigned mark lies in the support `m`. -/
def rackHeaderOk (m : Nat) (c : Cert) : Bool :=
  fracEq c.L ⟨71339, 12500⟩ && fracEq c.rho ⟨9999, 20000⟩ && marksEq c.marks rackMarks &&
  c.assigned.all fun a => decide (0 ≤ a) && decide (a < 32) && m.testBit a.toNat

end SqLeaf27
