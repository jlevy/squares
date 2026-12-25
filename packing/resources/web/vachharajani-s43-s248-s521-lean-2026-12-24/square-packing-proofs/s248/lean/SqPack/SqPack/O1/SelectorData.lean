import SqPack.O1.SelectorCore

/-!
# Boards with shifted rows from a table, and the search split by single roots

No Mathlib, and nothing is proved here.

* `Shelf.ofRaw` reads a table that is given as one number.  The reader needs no proof: the tests of `Shelf.ready` ask the board that comes out.
* `Shelf.partQ` lists the roots of `Shelf.part` one by one: a part takes every `R`-th root, not every `R`-th column, because the tight places of a board stand in a few columns
  of the first bands.  `SelectorRoots` proves that the parts still contain every root.
-/

namespace SqPack.O1.Tangent

/-- A board that equals its mirror images.  The number `raw` holds 32 bits an entry: first the quarter of the lines (lines `0 ≤ i ≤ P w/2`, ticks `0 ≤ k < P w/2`), then the first half of
the shifted rows.  These stand at the heights `P, 2 P, .., (w-1) P`, at each height one row for every entry of `steps` (shifts in `2^-30` ticks, from the least to the largest). -/
def Shelf.ofRaw (P w one : Nat) (M : Int) (steps : Array Int) (raw : Nat) : Shelf :=
  let L := Lines.ofRaw raw 0 (P*w+1) (P*w)
  let J := steps.size
  let n := J*(w-1)
  ⟨⟨P, w, w, one, L, L⟩, Lines.ofRaw raw ((P*w+2)/2*((P*w+1)/2)) n (P*w), J, M,
    ((List.range n).map fun i => (((i/J+1)*P : Nat) : Int)).toArray, ((List.range n).map fun i => steps.getD (i%J) 0).toArray⟩

/-- The plan with the least width of the near strips that `Shelf.fits` allows for `scaled` bands and shifts up to `M`. -/
def Shelf.planOf (P : Nat) (M : Int) (scaled fuel : Nat) : Plan := ⟨-((-(((P/2*(256+scaled)*4194304 : Nat) : Int) + M))/16384), scaled, fuel⟩

/-- The root of the band `k` whose axes have the numbers `i` and `j`; `true` if there is no such pair of axes. -/
def Shelf.single (S : Shelf) (p : Plan) (k i j : Nat) : Bool :=
  match (S.halfAxes p k)[i]? with
  | none => true
  | some A => match (S.halfAxes p k)[j]? with
    | none => true
    | some D => S.solve p.edge A D p.fuel ((k*1048576 : Nat) : Int) (((k+1)*1048576 : Nat) : Int) (A.start p.edge) (D.start p.edge)

/-- The part `r` of `R` parts of the roots, numbered band by band and column by column. -/
def Shelf.partQ (S : Shelf) (p : Plan) (R r : Nat) : Bool := (List.range (256*((S.b.P*S.b.w+1)*(S.b.P*S.b.w+1))/R+1)).all fun q =>
  decide (256 ≤ (q*R+r)/(S.b.P*S.b.w+1)/(S.b.P*S.b.w+1)) ||
    S.single p ((q*R+r)/(S.b.P*S.b.w+1)/(S.b.P*S.b.w+1)) ((q*R+r)/(S.b.P*S.b.w+1)%(S.b.P*S.b.w+1)) ((q*R+r)%(S.b.P*S.b.w+1))

end SqPack.O1.Tangent
