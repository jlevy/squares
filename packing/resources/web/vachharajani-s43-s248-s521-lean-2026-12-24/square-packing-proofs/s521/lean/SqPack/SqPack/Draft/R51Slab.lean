import SqPack.Draft.R51Rail
import SqPack.Draft.R50Slabs
import SqPack.Draft.R50Chart

/-!
Round 51 (Fable).  ONE SLAB OF AN ERODED PIXEL, FOR EVERY TILE OF A LEAF.

A leaf carries one inner half-frame `(along, across)` (rational, physical units) for its whole
chart: `FrameOK` = the two quadratic tests of `Chart50.chart_support` on `[lo, hi]` (`chartQ` is a
rational copy of `Chart50.chartTest`), so the inner square of that frame lies in every tile of the
leaf (`frame_support`).  A slab of the unit cell `(east, north)` has two heights and two chords,
in physical units from the cell's lower-left corner; `PointOK` = one endpoint lies in the inner
square of the leaf's lower-left centre and in the pixel eroded by the widths of the centre box
(the tests of the reviewer's `slab_witness.py:verify`).  `slab_sound`: for EVERY tile of the leaf
the trapezoid of the slab, moved by the tile's displacement from that corner, is paid by the area
of the tile in the cell between the two moved heights (`Leaf50.slab_floor`).  Nothing is assumed.
-/

open MeasureTheory

noncomputable section

namespace SqPack.Ticket51

open Leaf50

/-- The inner half-frame of a leaf: columns `(along, across)` and `(-across, along)`. -/
structure Frame where
  along : ℚ
  across : ℚ

/-- A rational copy of `Chart50.chartTest`. -/
def chartQ (leading linear constant left right : ℚ) : Prop :=
  (linear ≤ leading * left ∧ 0 ≤ leading * left ^ 2 - 2 * linear * left + constant) ∨
  (leading * right ≤ linear ∧ 0 ≤ leading * right ^ 2 - 2 * linear * right + constant) ∨
  linear ^ 2 ≤ leading * constant

instance (leading linear constant left right : ℚ) :
    Decidable (chartQ leading linear constant left right) := by
  unfold chartQ
  infer_instance

theorem chartQ_cast {leading linear constant left right : ℚ}
    (test : chartQ leading linear constant left right) :
    Chart50.chartTest (leading : ℝ) (linear : ℝ) (constant : ℝ) (left : ℝ) (right : ℝ) := by
  unfold Chart50.chartTest Chart50.quad
  rcases test with ⟨slope, bound⟩ | ⟨slope, bound⟩ | minimum
  · left
    have s : ((linear : ℚ) : ℝ) ≤ ((leading * left : ℚ) : ℝ) := Rat.cast_le.mpr slope
    have b : ((0 : ℚ) : ℝ) ≤ ((leading * left ^ 2 - 2 * linear * left + constant : ℚ) : ℝ) :=
      Rat.cast_le.mpr bound
    push_cast at s b
    exact ⟨s, b⟩
  · right
    left
    have s : ((leading * right : ℚ) : ℝ) ≤ ((linear : ℚ) : ℝ) := Rat.cast_le.mpr slope
    have b : ((0 : ℚ) : ℝ) ≤ ((leading * right ^ 2 - 2 * linear * right + constant : ℚ) : ℝ) :=
      Rat.cast_le.mpr bound
    push_cast at s b
    exact ⟨s, b⟩
  · right
    right
    have m : ((linear ^ 2 : ℚ) : ℝ) ≤ ((leading * constant : ℚ) : ℝ) := Rat.cast_le.mpr minimum
    push_cast at m
    exact m

/-- The frame is positive and passes the two chart tests of the leaf. -/
def FrameOK (leaf : Leaf) (frame : Frame) : Prop :=
  0 < frame.along ∧ 0 < frame.across ∧ 0 < 1/2 + (frame.along - frame.across) ∧
  chartQ (1/2 + (frame.along + frame.across)) (frame.across - frame.along)
    (1/2 - (frame.along + frame.across)) leaf.lo leaf.hi ∧
  chartQ (1/2 + (frame.along - frame.across)) (frame.across + frame.along)
    (1/2 - (frame.along - frame.across)) leaf.lo leaf.hi

instance (leaf : Leaf) (frame : Frame) : Decidable (FrameOK leaf frame) := by
  unfold FrameOK
  infer_instance

theorem angle_pos (leaf : Leaf) (proper : leaf.Proper) (tile : USq) (turn : ℝ)
    (inside : Inside leaf tile turn) :
    0 < Real.cos tile.angle ∧ 0 < Real.sin tile.angle := by
  obtain ⟨_, _, pos, _, small⟩ := proper
  have posR : (0 : ℝ) < (leaf.lo : ℝ) := by exact_mod_cast pos
  have smallR : (leaf.hi : ℝ) < 1 := by exact_mod_cast small
  have tpos : 0 < turn := lt_of_lt_of_le posR inside.lo
  have tsmall : turn < 1 := lt_of_le_of_lt inside.hi smallR
  have plus : 0 < 1 + turn ^ 2 := by positivity
  have minus : 0 < 1 - turn ^ 2 := by
    nlinarith only [mul_pos (show 0 < 1 - turn by linarith) (show 0 < 1 + turn by linarith)]
  constructor
  · rw [(eq_div_iff (ne_of_gt plus)).mpr inside.cosFrame]
    exact div_pos minus plus
  · rw [(eq_div_iff (ne_of_gt plus)).mpr inside.sinFrame]
    exact div_pos (by linarith) plus

/-- The inner square of the frame lies in every tile of the leaf. -/
theorem frame_support (leaf : Leaf) (proper : leaf.Proper) (frame : Frame)
    (ok : FrameOK leaf frame) (tile : USq) (turn : ℝ) (inside : Inside leaf tile turn) :
    Leaf50.support tile (frame.along : ℝ) (frame.across : ℝ) := by
  obtain ⟨cosPos, sinPos⟩ := angle_pos leaf proper tile turn inside
  obtain ⟨alongPos, acrossPos, leading, plus, minus⟩ := ok
  have alongR : (0 : ℝ) < (frame.along : ℝ) := by exact_mod_cast alongPos
  have acrossR : (0 : ℝ) < (frame.across : ℝ) := by exact_mod_cast acrossPos
  have leadQ : ((0 : ℚ) : ℝ) < ((1/2 + (frame.along - frame.across) : ℚ) : ℝ) :=
    Rat.cast_lt.mpr leading
  have p := chartQ_cast plus
  have m := chartQ_cast minus
  push_cast at leadQ p m
  exact Chart50.chart_support tile alongR acrossR leadQ cosPos.le sinPos.le inside.cosFrame
    inside.sinFrame inside.lo inside.hi p m

/-- One endpoint `(cursor, height)` of a slab of the unit cell `(east, north)`, in physical units
from the cell's lower-left corner: inside the pixel eroded by the widths of the centre box and
inside the inner square of the leaf's lower-left centre. -/
def PointOK (leaf : Leaf) (frame : Frame) (east north : ℕ) (cursor height : ℚ) : Prop :=
  0 ≤ cursor ∧ cursor ≤ 1 - (leaf.east - leaf.west) ∧
  0 ≤ height ∧ height ≤ 1 - (leaf.north - leaf.south) ∧
  -(frame.along ^ 2 + frame.across ^ 2) ≤
    frame.along * ((east : ℚ) + cursor - leaf.west) +
      frame.across * ((north : ℚ) + height - leaf.south) ∧
  frame.along * ((east : ℚ) + cursor - leaf.west) +
      frame.across * ((north : ℚ) + height - leaf.south) ≤
    frame.along ^ 2 + frame.across ^ 2 ∧
  -(frame.along ^ 2 + frame.across ^ 2) ≤
    frame.along * ((north : ℚ) + height - leaf.south) -
      frame.across * ((east : ℚ) + cursor - leaf.west) ∧
  frame.along * ((north : ℚ) + height - leaf.south) -
      frame.across * ((east : ℚ) + cursor - leaf.west) ≤
    frame.along ^ 2 + frame.across ^ 2

instance (leaf : Leaf) (frame : Frame) (east north : ℕ) (cursor height : ℚ) :
    Decidable (PointOK leaf frame east north cursor height) := by
  unfold PointOK
  infer_instance

/-- The endpoint, moved by the displacement of the tile from the lower-left centre of the leaf,
lies in the tile and in the closed unit cell. -/
theorem point_in (leaf : Leaf) (frame : Frame) (east north : ℕ) (cursor height : ℚ)
    (ok : PointOK leaf frame east north cursor height) (alongPos : 0 < frame.along)
    (tile : USq) (inner : Leaf50.support tile (frame.along : ℝ) (frame.across : ℝ))
    (hw : (leaf.west : ℝ) ≤ tile.x) (he : tile.x ≤ (leaf.east : ℝ))
    (hs : (leaf.south : ℝ) ≤ tile.y) (hn : tile.y ≤ (leaf.north : ℝ)) :
    ((![(east : ℝ) + (cursor : ℝ) + (tile.x - (leaf.west : ℝ)),
        (north : ℝ) + (height : ℝ) + (tile.y - (leaf.south : ℝ))] : Plane) ∈ tile.closedSet) ∧
    (east : ℝ) ≤ (east : ℝ) + (cursor : ℝ) + (tile.x - (leaf.west : ℝ)) ∧
    (east : ℝ) + (cursor : ℝ) + (tile.x - (leaf.west : ℝ)) ≤ (east : ℝ) + 1 ∧
    (north : ℝ) ≤ (north : ℝ) + (height : ℝ) + (tile.y - (leaf.south : ℝ)) ∧
    (north : ℝ) + (height : ℝ) + (tile.y - (leaf.south : ℝ)) ≤ (north : ℝ) + 1 := by
  obtain ⟨c0, c1, h0, h1, f1, f2, s1, s2⟩ := ok
  have c0R : ((0 : ℚ) : ℝ) ≤ ((cursor : ℚ) : ℝ) := Rat.cast_le.mpr c0
  have c1R : ((cursor : ℚ) : ℝ) ≤ ((1 - (leaf.east - leaf.west) : ℚ) : ℝ) := Rat.cast_le.mpr c1
  have h0R : ((0 : ℚ) : ℝ) ≤ ((height : ℚ) : ℝ) := Rat.cast_le.mpr h0
  have h1R : ((height : ℚ) : ℝ) ≤ ((1 - (leaf.north - leaf.south) : ℚ) : ℝ) := Rat.cast_le.mpr h1
  have f1R : ((_ : ℚ) : ℝ) ≤ ((_ : ℚ) : ℝ) := Rat.cast_le.mpr f1
  have f2R : ((_ : ℚ) : ℝ) ≤ ((_ : ℚ) : ℝ) := Rat.cast_le.mpr f2
  have s1R : ((_ : ℚ) : ℝ) ≤ ((_ : ℚ) : ℝ) := Rat.cast_le.mpr s1
  have s2R : ((_ : ℚ) : ℝ) ≤ ((_ : ℚ) : ℝ) := Rat.cast_le.mpr s2
  push_cast at c0R c1R h0R h1R f1R f2R s1R s2R
  have alongR : (0 : ℝ) < (frame.along : ℝ) := by exact_mod_cast alongPos
  have norm : 0 < normSq (frame.along : ℝ) (frame.across : ℝ) := by
    unfold normSq
    positivity
  refine ⟨?_, by linarith, by linarith, by linarith, by linarith⟩
  apply Chord49.inner_subset tile (frame.along : ℝ) (frame.across : ℝ) inner
  apply inner_frame tile _ (frame.along : ℝ) (frame.across : ℝ) norm
  · change |(frame.along : ℝ) * ((east : ℝ) + (cursor : ℝ) + (tile.x - (leaf.west : ℝ)) - tile.x) +
      (frame.across : ℝ) * ((north : ℝ) + (height : ℝ) + (tile.y - (leaf.south : ℝ)) - tile.y)| ≤
      (frame.along : ℝ) ^ 2 + (frame.across : ℝ) ^ 2
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  · change |(frame.along : ℝ) * ((north : ℝ) + (height : ℝ) + (tile.y - (leaf.south : ℝ)) - tile.y) -
      (frame.across : ℝ) * ((east : ℝ) + (cursor : ℝ) + (tile.x - (leaf.west : ℝ)) - tile.x)| ≤
      (frame.along : ℝ) ^ 2 + (frame.across : ℝ) ^ 2
    exact abs_le.mpr ⟨by linarith, by linarith⟩

/-- A slab of an eroded pixel: two heights and the chords at them, in physical units from the
lower-left corner of the unit cell. -/
structure Slab where
  low : ℚ
  high : ℚ
  left0 : ℚ
  right0 : ℚ
  left1 : ℚ
  right1 : ℚ

def Slab.area (slab : Slab) : ℚ :=
  (slab.high - slab.low) * (slab.right0 - slab.left0 + (slab.right1 - slab.left1)) / 2

/-- The tests of one slab (the reader's `verify`): the heights in order, the four endpoints. -/
def SlabOK (leaf : Leaf) (frame : Frame) (east north : ℕ) (slab : Slab) : Prop :=
  slab.low < slab.high ∧
  PointOK leaf frame east north slab.left0 slab.low ∧
  PointOK leaf frame east north slab.right0 slab.low ∧
  PointOK leaf frame east north slab.left1 slab.high ∧
  PointOK leaf frame east north slab.right1 slab.high

instance (leaf : Leaf) (frame : Frame) (east north : ℕ) (slab : Slab) :
    Decidable (SlabOK leaf frame east north slab) := by
  unfold SlabOK
  infer_instance

/-- ONE SLAB IS SOUND: for every tile of the leaf the trapezoid is paid by the area of the tile in
the cell between the two heights, moved by the tile's displacement. -/
theorem slab_sound (leaf : Leaf) (proper : leaf.Proper) (frame : Frame) (frameOK : FrameOK leaf frame)
    (east north : ℕ) (slab : Slab) (ok : SlabOK leaf frame east north slab)
    (tile : USq) (turn : ℝ) (inside : Inside leaf tile turn) :
    ENNReal.ofReal ((slab.area : ℚ) : ℝ) ≤
      volume (layer tile east north
        ((north : ℝ) + (slab.low : ℝ) + (tile.y - (leaf.south : ℝ)))
        ((north : ℝ) + (slab.high : ℝ) + (tile.y - (leaf.south : ℝ)))) := by
  have inner := frame_support leaf proper frame frameOK tile turn inside
  obtain ⟨cosPos, sinPos⟩ := angle_pos leaf proper tile turn inside
  obtain ⟨order, p00, p01, p10, p11⟩ := ok
  have alongPos : 0 < frame.along := by
    obtain ⟨positive, _⟩ := frameOK
    exact positive
  obtain ⟨m00, a00, _, y00, _⟩ := point_in leaf frame east north slab.left0 slab.low p00 alongPos
    tile inner inside.west inside.east inside.south inside.north
  obtain ⟨m01, _, b01, _, _⟩ := point_in leaf frame east north slab.right0 slab.low p01 alongPos
    tile inner inside.west inside.east inside.south inside.north
  obtain ⟨m10, a10, _, _, _⟩ := point_in leaf frame east north slab.left1 slab.high p10 alongPos
    tile inner inside.west inside.east inside.south inside.north
  obtain ⟨m11, _, b11, _, t11⟩ := point_in leaf frame east north slab.right1 slab.high p11 alongPos
    tile inner inside.west inside.east inside.south inside.north
  have orderR : ((slab.low : ℚ) : ℝ) < ((slab.high : ℚ) : ℝ) := Rat.cast_lt.mpr order
  have paid := slab_floor tile east north y00
    (show (north : ℝ) + (slab.low : ℝ) + (tile.y - (leaf.south : ℝ)) <
      (north : ℝ) + (slab.high : ℝ) + (tile.y - (leaf.south : ℝ)) by linarith) t11
    (⟨(east : ℝ) + (slab.left0 : ℝ) + (tile.x - (leaf.west : ℝ)),
      (east : ℝ) + (slab.right0 : ℝ) + (tile.x - (leaf.west : ℝ)), a00, b01, m00, m01⟩ :
      Segment tile east ((north : ℝ) + (slab.low : ℝ) + (tile.y - (leaf.south : ℝ))))
    (⟨(east : ℝ) + (slab.left1 : ℝ) + (tile.x - (leaf.west : ℝ)),
      (east : ℝ) + (slab.right1 : ℝ) + (tile.x - (leaf.west : ℝ)), a10, b11, m10, m11⟩ :
      Segment tile east ((north : ℝ) + (slab.high : ℝ) + (tile.y - (leaf.south : ℝ))))
    cosPos sinPos
  have same : ((slab.area : ℚ) : ℝ) =
      ((north : ℝ) + (slab.high : ℝ) + (tile.y - (leaf.south : ℝ)) -
        ((north : ℝ) + (slab.low : ℝ) + (tile.y - (leaf.south : ℝ)))) *
      ((east : ℝ) + (slab.right0 : ℝ) + (tile.x - (leaf.west : ℝ)) -
        ((east : ℝ) + (slab.left0 : ℝ) + (tile.x - (leaf.west : ℝ))) +
       ((east : ℝ) + (slab.right1 : ℝ) + (tile.x - (leaf.west : ℝ)) -
        ((east : ℝ) + (slab.left1 : ℝ) + (tile.x - (leaf.west : ℝ))))) / 2 := by
    unfold Slab.area
    push_cast
    ring
  rw [same]
  exact paid

#print axioms chartQ_cast
#print axioms frame_support
#print axioms point_in
#print axioms slab_sound

end SqPack.Ticket51
