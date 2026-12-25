import SqPack.Draft.R52Lines

/-!
Round 52 (Fable).  LINE PROVENANCE IN NATURAL NUMBERS.  The reviewer's `Fast51.Matched` asks, for every line and
every corner of the centre box, two rational equalities (the sample's centre and offset against `centerAt` /
`offAt`).  With the samples in their standard form (`stdSites`: the corner coordinates in grid ticks, the offset
`corner + 9 grid - normal grid` or `normal grid + 9 grid - corner`) those equalities hold for EVERY line once the
eight corner coordinates are matched (`Corners`: eight rational equalities a LEAF), and a line needs only that its
offsets are not truncated and are at most `18 grid` (`LineFit`: natural-number comparisons).

`matched_std` proves her `Matched` from the two, `CheapStd.ok` gives her `Kit.OK` (through `CheapLines.ok`).
Nothing is assumed.
-/

open MeasureTheory

noncomputable section

namespace SqPack.Hoist52

open Ticket51 Fast51

/-- The standard samples of a leaf: `cx`, `cy` = the corner coordinates in grid ticks (tenths times `grid`). -/
def stdSites (grid : ℕ) (cx cy : Fin 4 → ℕ) : Sites := fun axis normal site =>
  if axis then ⟨cy site, cx site + 9*grid - normal*grid⟩ else ⟨cx site, normal*grid + 9*grid - cy site⟩

/-- The eight corner coordinates of the leaf are the tick values. -/
def Corners (leaf : Leaf) (grid : ℕ) (cx cy : Fin 4 → ℕ) : Prop :=
  ∀ site : Fin 4, leaf.cornerX site = (cx site : ℚ)/(10*grid) ∧ leaf.cornerY site = (cy site : ℚ)/(10*grid)

instance (leaf : Leaf) (grid : ℕ) (cx cy : Fin 4 → ℕ) : Decidable (Corners leaf grid cx cy) := by
  unfold Corners; infer_instance

/-- The line is within nine tenths of every corner (no truncated offset, none over `18 grid`). -/
def LineFit (grid : ℕ) (cx cy : Fin 4 → ℕ) (axis : Bool) (normal : ℕ) : Prop :=
  ∀ site : Fin 4, if axis then normal*grid ≤ cx site + 9*grid ∧ cx site + 9*grid ≤ normal*grid + 18*grid
    else cy site ≤ normal*grid + 9*grid ∧ normal*grid + 9*grid ≤ cy site + 18*grid

instance (grid : ℕ) (cx cy : Fin 4 → ℕ) (axis : Bool) (normal : ℕ) : Decidable (LineFit grid cx cy axis normal) := by
  unfold LineFit; infer_instance

/-- The reviewer's `Matched` for the standard samples, from the corners and the natural-number line test. -/
theorem matched_std (leaf : Leaf) (grid : ℕ) (positive : 0 < grid) (cx cy : Fin 4 → ℕ)
    (corners : Corners leaf grid cx cy) (axis : Bool) (normal : ℕ) (fit : LineFit grid cx cy axis normal) :
    Matched leaf axis normal grid (stdSites grid cx cy axis normal) := by
  intro site
  obtain ⟨hx, hy⟩ := corners site
  have gpos : (0 : ℚ) < (grid : ℚ) := by exact_mod_cast positive
  have gne : (grid : ℚ) ≠ 0 := ne_of_gt gpos
  have line := fit site
  cases axis
  · obtain ⟨low, high⟩ : cy site ≤ normal*grid + 9*grid ∧ normal*grid + 9*grid ≤ cy site + 18*grid := line
    refine ⟨?_, ?_, ?_⟩
    · show normal*grid + 9*grid - cy site ≤ 18*grid
      omega
    · show ((cx site : ℕ) : ℚ)/(10*(grid : ℚ)) = leaf.cornerX site
      exact hx.symm
    · show (((normal*grid + 9*grid - cy site : ℕ) : ℚ)/(grid : ℚ) - 9)/10 = (normal : ℚ)/10 - leaf.cornerY site
      rw [hy, Nat.cast_sub low]
      push_cast
      field_simp <;> ring
  · obtain ⟨low, high⟩ : normal*grid ≤ cx site + 9*grid ∧ cx site + 9*grid ≤ normal*grid + 18*grid := line
    refine ⟨?_, ?_, ?_⟩
    · show cx site + 9*grid - normal*grid ≤ 18*grid
      omega
    · show ((cy site : ℕ) : ℚ)/(10*(grid : ℚ)) = leaf.cornerY site
      exact hy.symm
    · show (((cx site + 9*grid - normal*grid : ℕ) : ℚ)/(grid : ℚ) - 9)/10 = leaf.cornerX site - (normal : ℚ)/10
      rw [hx, Nat.cast_sub low]
      push_cast
      field_simp <;> ring

/-- The cheap tests of one leaf by lines with the standard samples. -/
structure CheapStd (kit : Kit) (lines : List Line) (cx cy : Fin 4 → ℕ) (e0 e1 n0 n1 : ℕ) : Prop where
  proper : kit.leaf.Proper
  gridPos : 0 < kit.grid
  denPos : 0 < kit.den
  railPos : 0 < kit.rden
  radiusPos : 0 ≤ kit.radius
  radiusOK : chartQ (2*kit.radius+1) 1 (2*kit.radius-1) kit.leaf.lo kit.leaf.hi
  lo : Calibrated kit.low kit.leaf.lo (feeQ kit.leaf.lo kit.leaf.hi)
  hi : Calibrated kit.high kit.leaf.hi (feeQ kit.leaf.lo kit.leaf.hi)
  order : ascending ((expand lines).map slotCode) = true
  bounds : ∀ slot ∈ expand lines, slot.normal < 230 ∧ slot.segment < 230 ∧
    Board49.unit * slot.weight ≤ kit.rden * (10 * Rate52.fastRate slot.normal slot.segment)
  corners : Corners kit.leaf kit.grid cx cy
  fits : ∀ line ∈ lines, LineFit kit.grid cx cy line.axis line.normal
  westOK : (e0 : ℚ) ≤ kit.leaf.west - kit.radius
  eastOK : kit.leaf.east + kit.radius < (e1 : ℚ)
  southOK : (n0 : ℚ) ≤ kit.leaf.south - kit.radius
  northOK : kit.leaf.north + kit.radius < (n1 : ℚ)
  pixels : ∀ east, east < e1 → ∀ north, north < n1 → (e0 ≤ east ∧ n0 ≤ north ∧ east < 23 ∧ north < 23) →
    Board49.unit * (kit.base + kit.extra east north) ≤
      kit.den * (100*Board49.pixel 23 (Board49.column north) (Board49.column east))
  totals : ∀ site, 1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + netLines kit.low kit.grid kit.rden kit.sites lines site ∧
    1 ≤ (kit.base : ℚ)/kit.den + kit.credits site + netLines kit.high kit.grid kit.rden kit.sites lines site

/-- THE HOIST WITH NATURAL LINE PROVENANCE: the cheap tests give the reviewer's `Kit.OK`. -/
theorem CheapStd.ok {kit : Kit} {lines : List Line} {cx cy : Fin 4 → ℕ} {e0 e1 n0 n1 : ℕ}
    (shape : kit.slots = expand lines) (samples : kit.sites = stdSites kit.grid cx cy)
    (cheap : CheapStd kit lines cx cy e0 e1 n0 n1) : kit.OK := by
  apply CheapLines.ok shape (e0 := e0) (e1 := e1) (n0 := n0) (n1 := n1)
  refine ⟨cheap.proper, cheap.gridPos, cheap.denPos, cheap.railPos, cheap.radiusPos, cheap.radiusOK,
    cheap.lo, cheap.hi, cheap.order, cheap.bounds, ?_, cheap.westOK, cheap.eastOK, cheap.southOK, cheap.northOK,
    cheap.pixels, cheap.totals⟩
  intro line listed
  rw [samples]
  exact matched_std kit.leaf kit.grid cheap.gridPos cx cy cheap.corners line.axis line.normal (cheap.fits line listed)

#print axioms matched_std
#print axioms CheapStd.ok

end SqPack.Hoist52
