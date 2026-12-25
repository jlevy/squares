import SqPack.Draft.FundedGrid

/-!
# The two generators of the symmetry group of the funded board (round 15, draft; it closes no cell)

`flipY` : the mirror `(x, y) ↦ (x, 14 - y)`; `swapP` : the diagonal mirror `(x, y) ↦ (y, x)`.
Together they generate the eight symmetries of the square `[0, 14]²`.
-/

noncomputable section

namespace SqPack.Funded

/-- The mirror `(x, y) ↦ (x, 14 - y)` of the plane. -/
def flipY (p : Plane) : Plane := ![p 0, 14 - p 1]

/-- The diagonal mirror `(x, y) ↦ (y, x)` of the plane. -/
def swapP (p : Plane) : Plane := ![p 1, p 0]

/-- The mirror image of a unit square under `flipY`. -/
def flipTile (T : USq) : USq := ⟨T.x, 14 - T.y, -T.angle⟩

/-- The mirror image of a unit square under `swapP`. -/
def swapTile (T : USq) : USq := ⟨T.y, T.x, Real.pi / 2 - T.angle⟩

end SqPack.Funded
