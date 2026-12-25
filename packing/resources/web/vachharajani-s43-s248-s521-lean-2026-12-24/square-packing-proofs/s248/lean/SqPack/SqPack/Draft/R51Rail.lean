import SqPack.Draft.R50Sharp

/-!
Round 51 (Fable).  THE RAIL BILL OF A HYBRID LEAF AS RATIONAL ARITHMETIC, AND ITS SOUNDNESS.

A leaf is a box of centres (physical units) and a chart `[lo, hi]` of half-angle tangents.  A paid
rail carries eight rational bills: the signed lengths at the four corners of the centre box at
the turn `lo` (`first`) and at the turn `hi` (`last`).  `RailOK` is the list of rational tests of
the reviewer's reader `work/r50_astra/pilot_read.py` for one rail (the offsets are short; every
bill is below every upper face minus every lower face, each lowered by its bend fee), written with
rational copies `faceQ` / `feeQ` of `Sharp50.faceAt` / `Sharp50.fee`.  `rail_sound`: if the tests
hold, then for EVERY tile whose centre lies in the box and whose turn lies in the chart the
physical half-open section of the tile on that rail segment is at least the bilinear-in-centre,
linear-in-turn interpolation of the eight bills (`Sharp50.sharp_rail` with multiplier one).
Nothing is assumed.
-/

open MeasureTheory

noncomputable section

namespace SqPack.Ticket51

open Bend50 Leaf50 Sharp50

/-- The centre box of a leaf (physical units) and its chart of half-angle tangents. -/
structure Leaf where
  west : ℚ
  east : ℚ
  south : ℚ
  north : ℚ
  lo : ℚ
  hi : ℚ

/-- A paid rail: horizontal (`vertical = false`) at height `normal / 10` or vertical at abscissa
`normal / 10`, on the tenth `[segment / 10, (segment + 1) / 10)`; `weight` is its lowered density
in ticks; `b0 .. b3` are the bills at the turn `lo`, `b4 .. b7` at the turn `hi`, each at the
corners west-south, east-south, west-north, east-north of the centre box. -/
structure Rail where
  vertical : Bool
  normal : ℕ
  segment : ℕ
  weight : ℕ
  b0 : ℚ
  b1 : ℚ
  b2 : ℚ
  b3 : ℚ
  b4 : ℚ
  b5 : ℚ
  b6 : ℚ
  b7 : ℚ

def Leaf.cornerX (leaf : Leaf) : Fin 4 → ℚ := ![leaf.west, leaf.east, leaf.west, leaf.east]
def Leaf.cornerY (leaf : Leaf) : Fin 4 → ℚ := ![leaf.south, leaf.south, leaf.north, leaf.north]

def Rail.first (rail : Rail) : Fin 4 → ℚ := ![rail.b0, rail.b1, rail.b2, rail.b3]
def Rail.last (rail : Rail) : Fin 4 → ℚ := ![rail.b4, rail.b5, rail.b6, rail.b7]
def Rail.level (rail : Rail) : ℚ := rail.normal / 10
def Rail.start (rail : Rail) : ℚ := rail.segment / 10
def Rail.stop (rail : Rail) : ℚ := (rail.segment + 1) / 10

def centerAt (leaf : Leaf) (vertical : Bool) (site : Fin 4) : ℚ :=
  if vertical then leaf.cornerY site else leaf.cornerX site

def offAt (leaf : Leaf) (vertical : Bool) (level : ℚ) (site : Fin 4) : ℚ :=
  if vertical then leaf.cornerX site - level else level - leaf.cornerY site

def secQ (side off turn : ℚ) : ℚ := -side + (side-off)/(1-turn) + (side+off)/(1+turn)

def cscQ (side off turn : ℚ) : ℚ := (side-off)*turn/2 + (side+off)/(2*turn)

def faceQ (bound side center off turn : ℚ) : Fin 3 → ℚ :=
  ![bound, center + secQ side (10*off) turn / 10, center + cscQ side (10*off) turn / 10]

def feeQ (left right : ℚ) : Fin 3 → ℚ :=
  ![0, 14*((right-left)^2/(4*(1-right)^3) + (right-left)^2/(4*(1+left)^3))/10,
    7*((right-left)^2/(4*left^3))/10]

theorem faceQ_cast (bound side center off turn : ℚ) (face : Fin 3) :
    ((faceQ bound side center off turn face : ℚ) : ℝ) =
      faceAt (bound : ℝ) (side : ℝ) (center : ℝ) (off : ℝ) (turn : ℝ) face := by
  fin_cases face
  · change ((bound : ℚ) : ℝ) = (bound : ℝ)
    rfl
  · change ((center + secQ side (10*off) turn / 10 : ℚ) : ℝ) =
      (center : ℝ) + secFace (side : ℝ) (10*(off : ℝ)) (turn : ℝ) / 10
    unfold secQ secFace
    first | (push_cast; ring) | push_cast
  · change ((center + cscQ side (10*off) turn / 10 : ℚ) : ℝ) =
      (center : ℝ) + cscFace (side : ℝ) (10*(off : ℝ)) (turn : ℝ) / 10
    unfold cscQ cscFace
    first | (push_cast; ring) | push_cast

theorem feeQ_cast (left right : ℚ) (face : Fin 3) :
    ((feeQ left right face : ℚ) : ℝ) = fee (left : ℝ) (right : ℝ) face := by
  fin_cases face
  · change (((0 : ℚ)) : ℝ) = (0 : ℝ)
    exact Rat.cast_zero
  · change ((14*((right-left)^2/(4*(1-right)^3) + (right-left)^2/(4*(1+left)^3))/10 : ℚ) : ℝ) =
      14*(((right : ℝ)-(left : ℝ))^2/(4*(1-(right : ℝ))^3) +
        ((right : ℝ)-(left : ℝ))^2/(4*(1+(left : ℝ))^3))/10
    first | (push_cast; ring) | push_cast
  · change ((7*((right-left)^2/(4*left^3))/10 : ℚ) : ℝ) =
      7*(((right : ℝ)-(left : ℝ))^2/(4*(left : ℝ)^3))/10
    first | (push_cast; ring) | push_cast

/-- The rational tests of one paid rail of a leaf (the reader's lines for `signed`). -/
def RailOK (leaf : Leaf) (fees : Fin 3 → ℚ) (rail : Rail) : Prop :=
  (∀ site : Fin 4, -9 ≤ 10 * offAt leaf rail.vertical rail.level site ∧
    10 * offAt leaf rail.vertical rail.level site ≤ 9) ∧
  (∀ top bottom : Fin 3, ∀ site : Fin 4,
    rail.first site ≤
      faceQ rail.stop 5 (centerAt leaf rail.vertical site)
          (offAt leaf rail.vertical rail.level site) leaf.lo top - fees top -
        (faceQ rail.start (-5) (centerAt leaf rail.vertical site)
          (offAt leaf rail.vertical rail.level site) leaf.lo bottom + fees bottom)) ∧
  (∀ top bottom : Fin 3, ∀ site : Fin 4,
    rail.last site ≤
      faceQ rail.stop 5 (centerAt leaf rail.vertical site)
          (offAt leaf rail.vertical rail.level site) leaf.hi top - fees top -
        (faceQ rail.start (-5) (centerAt leaf rail.vertical site)
          (offAt leaf rail.vertical rail.level site) leaf.hi bottom + fees bottom))

instance (leaf : Leaf) (fees : Fin 3 → ℚ) (rail : Rail) : Decidable (RailOK leaf fees rail) := by
  unfold RailOK
  infer_instance

/-- The leaf is a box with interior and a chart inside `(0, 1)`. -/
def Leaf.Proper (leaf : Leaf) : Prop :=
  leaf.west < leaf.east ∧ leaf.south < leaf.north ∧ 0 < leaf.lo ∧ leaf.lo < leaf.hi ∧ leaf.hi < 1

instance (leaf : Leaf) : Decidable leaf.Proper := by
  unfold Leaf.Proper
  infer_instance

/-- A tile of the leaf: its centre in the box, its half-angle tangent `turn` on the chart. -/
structure Inside (leaf : Leaf) (tile : USq) (turn : ℝ) : Prop where
  west : (leaf.west : ℝ) ≤ tile.x
  east : tile.x ≤ (leaf.east : ℝ)
  south : (leaf.south : ℝ) ≤ tile.y
  north : tile.y ≤ (leaf.north : ℝ)
  lo : (leaf.lo : ℝ) ≤ turn
  hi : turn ≤ (leaf.hi : ℝ)
  cosFrame : Real.cos tile.angle * (1 + turn ^ 2) = 1 - turn ^ 2
  sinFrame : Real.sin tile.angle * (1 + turn ^ 2) = 2 * turn

/-- The bilinear weights of the four corners of the centre box. -/
def bilinear (a b : ℝ) : Fin 4 → ℝ := ![(1-a)*(1-b), a*(1-b), (1-a)*b, a*b]

def alpha (leaf : Leaf) (tile : USq) : ℝ := (tile.x - leaf.west) / (leaf.east - leaf.west)
def beta (leaf : Leaf) (tile : USq) : ℝ := (tile.y - leaf.south) / (leaf.north - leaf.south)
def rho (leaf : Leaf) (turn : ℝ) : ℝ := (turn - leaf.lo) / (leaf.hi - leaf.lo)

theorem bilinear_nonneg {a b : ℝ} (a0 : 0 ≤ a) (a1 : a ≤ 1) (b0 : 0 ≤ b) (b1 : b ≤ 1)
    (site : Fin 4) : 0 ≤ bilinear a b site := by
  have ha : 0 ≤ 1 - a := by linarith
  have hb : 0 ≤ 1 - b := by linarith
  fin_cases site
  · change 0 ≤ (1-a)*(1-b)
    exact mul_nonneg ha hb
  · change 0 ≤ a*(1-b)
    exact mul_nonneg a0 hb
  · change 0 ≤ (1-a)*b
    exact mul_nonneg ha b0
  · change 0 ≤ a*b
    exact mul_nonneg a0 b0

theorem bilinear_sum (a b : ℝ) : ∑ site, bilinear a b site = 1 := by
  rw [Fin.sum_univ_four]
  change (1-a)*(1-b) + a*(1-b) + (1-a)*b + a*b = 1
  ring

theorem mix_bilinear (a b : ℝ) (f : Fin 4 → ℝ) :
    Chord49.mix (bilinear a b) f =
      (1-a)*(1-b)*f 0 + a*(1-b)*f 1 + (1-a)*b*f 2 + a*b*f 3 := by
  unfold Chord49.mix
  rw [Fin.sum_univ_four]
  rfl

theorem mix_cornerX (leaf : Leaf) (a b : ℝ) :
    Chord49.mix (bilinear a b) (fun site => ((leaf.cornerX site : ℚ) : ℝ)) =
      (1-a)*(leaf.west : ℝ) + a*(leaf.east : ℝ) := by
  rw [mix_bilinear]
  change (1-a)*(1-b)*(leaf.west : ℝ) + a*(1-b)*(leaf.east : ℝ) + (1-a)*b*(leaf.west : ℝ) +
    a*b*(leaf.east : ℝ) = _
  ring

theorem mix_cornerY (leaf : Leaf) (a b : ℝ) :
    Chord49.mix (bilinear a b) (fun site => ((leaf.cornerY site : ℚ) : ℝ)) =
      (1-b)*(leaf.south : ℝ) + b*(leaf.north : ℝ) := by
  rw [mix_bilinear]
  change (1-a)*(1-b)*(leaf.south : ℝ) + a*(1-b)*(leaf.south : ℝ) + (1-a)*b*(leaf.north : ℝ) +
    a*b*(leaf.north : ℝ) = _
  ring

theorem center_mix (leaf : Leaf) (vertical : Bool) (tile : USq) (a b : ℝ)
    (hx : (1-a)*(leaf.west : ℝ) + a*(leaf.east : ℝ) = tile.x)
    (hy : (1-b)*(leaf.south : ℝ) + b*(leaf.north : ℝ) = tile.y) :
    Chord49.mix (bilinear a b) (fun site => ((centerAt leaf vertical site : ℚ) : ℝ)) =
      tangent vertical tile := by
  cases vertical
  · change Chord49.mix (bilinear a b) (fun site => ((leaf.cornerX site : ℚ) : ℝ)) = tile.x
    rw [mix_cornerX]
    exact hx
  · change Chord49.mix (bilinear a b) (fun site => ((leaf.cornerY site : ℚ) : ℝ)) = tile.y
    rw [mix_cornerY]
    exact hy

theorem off_mix (leaf : Leaf) (vertical : Bool) (level : ℚ) (tile : USq) (a b : ℝ)
    (hx : (1-a)*(leaf.west : ℝ) + a*(leaf.east : ℝ) = tile.x)
    (hy : (1-b)*(leaf.south : ℝ) + b*(leaf.north : ℝ) = tile.y) :
    Chord49.mix (bilinear a b) (fun site => ((offAt leaf vertical level site : ℚ) : ℝ)) =
      offset vertical tile (level : ℝ) := by
  cases vertical
  · change Chord49.mix (bilinear a b) (fun site => ((level - leaf.cornerY site : ℚ) : ℝ)) =
      (level : ℝ) - tile.y
    rw [mix_bilinear]
    change (1-a)*(1-b)*((level - leaf.south : ℚ) : ℝ) + a*(1-b)*((level - leaf.south : ℚ) : ℝ) +
      (1-a)*b*((level - leaf.north : ℚ) : ℝ) + a*b*((level - leaf.north : ℚ) : ℝ) = _
    push_cast
    linear_combination (-1 : ℝ) * hy
  · change Chord49.mix (bilinear a b) (fun site => ((leaf.cornerX site - level : ℚ) : ℝ)) =
      tile.x - (level : ℝ)
    rw [mix_bilinear]
    change (1-a)*(1-b)*((leaf.west - level : ℚ) : ℝ) + a*(1-b)*((leaf.east - level : ℚ) : ℝ) +
      (1-a)*b*((leaf.west - level : ℚ) : ℝ) + a*b*((leaf.east - level : ℚ) : ℝ) = _
    push_cast
    linear_combination hx

/-- The position of a tile of the leaf in the box and on the chart. -/
theorem position (leaf : Leaf) (proper : leaf.Proper) (tile : USq) (turn : ℝ)
    (inside : Inside leaf tile turn) :
    (0 ≤ alpha leaf tile ∧ alpha leaf tile ≤ 1) ∧ (0 ≤ beta leaf tile ∧ beta leaf tile ≤ 1) ∧
    (0 ≤ rho leaf turn ∧ rho leaf turn ≤ 1) ∧
    (1 - alpha leaf tile)*(leaf.west : ℝ) + alpha leaf tile*(leaf.east : ℝ) = tile.x ∧
    (1 - beta leaf tile)*(leaf.south : ℝ) + beta leaf tile*(leaf.north : ℝ) = tile.y ∧
    blend (rho leaf turn) (leaf.lo : ℝ) (leaf.hi : ℝ) = turn := by
  obtain ⟨wide, tall, _, order, _⟩ := proper
  have wideR : (leaf.west : ℝ) < (leaf.east : ℝ) := by exact_mod_cast wide
  have tallR : (leaf.south : ℝ) < (leaf.north : ℝ) := by exact_mod_cast tall
  have orderR : (leaf.lo : ℝ) < (leaf.hi : ℝ) := by exact_mod_cast order
  have dx : (0 : ℝ) < (leaf.east : ℝ) - (leaf.west : ℝ) := by linarith
  have dy : (0 : ℝ) < (leaf.north : ℝ) - (leaf.south : ℝ) := by linarith
  have dt : (0 : ℝ) < (leaf.hi : ℝ) - (leaf.lo : ℝ) := by linarith
  have ax : alpha leaf tile * ((leaf.east : ℝ) - (leaf.west : ℝ)) = tile.x - (leaf.west : ℝ) :=
    div_mul_cancel₀ _ (ne_of_gt dx)
  have by' : beta leaf tile * ((leaf.north : ℝ) - (leaf.south : ℝ)) = tile.y - (leaf.south : ℝ) :=
    div_mul_cancel₀ _ (ne_of_gt dy)
  have rt : rho leaf turn * ((leaf.hi : ℝ) - (leaf.lo : ℝ)) = turn - (leaf.lo : ℝ) :=
    div_mul_cancel₀ _ (ne_of_gt dt)
  refine ⟨⟨div_nonneg (by linarith [inside.west]) dx.le,
      (div_le_one dx).mpr (by linarith [inside.east])⟩,
    ⟨div_nonneg (by linarith [inside.south]) dy.le,
      (div_le_one dy).mpr (by linarith [inside.north])⟩,
    ⟨div_nonneg (by linarith [inside.lo]) dt.le,
      (div_le_one dt).mpr (by linarith [inside.hi])⟩, ?_, ?_, ?_⟩
  · linear_combination ax
  · linear_combination by'
  · unfold blend
    linear_combination rt

/-- THE RAIL BILL IS SOUND: for every tile of the leaf, the physical half-open section of the
tile on the rail segment is at least the interpolation of the eight bills. -/
theorem rail_sound (leaf : Leaf) (proper : leaf.Proper) (rail : Rail)
    (ok : RailOK leaf (feeQ leaf.lo leaf.hi) rail)
    (tile : USq) (turn : ℝ) (inside : Inside leaf tile turn) :
    ENNReal.ofReal (Chord49.mix (bilinear (alpha leaf tile) (beta leaf tile))
        (fun site => blend (rho leaf turn) ((rail.first site : ℚ) : ℝ)
          ((rail.last site : ℚ) : ℝ))) ≤
      volume (sectionSet rail.vertical tile (rail.level : ℝ) (rail.start : ℝ) (rail.stop : ℝ)) := by
  obtain ⟨⟨a0, a1⟩, ⟨b0, b1⟩, ⟨r0, r1⟩, hx, hy, hblend⟩ := position leaf proper tile turn inside
  obtain ⟨shortQ, firstQ, lastQ⟩ := ok
  obtain ⟨_, _, pos, order, small⟩ := proper
  have posR : (0 : ℝ) < (leaf.lo : ℝ) := by exact_mod_cast pos
  have orderR : (leaf.lo : ℝ) ≤ (leaf.hi : ℝ) := by exact_mod_cast order.le
  have smallR : (leaf.hi : ℝ) < 1 := by exact_mod_cast small
  have tpos : 0 < turn := lt_of_lt_of_le posR inside.lo
  have tsmall : turn < 1 := lt_of_le_of_lt inside.hi smallR
  have plus : 0 < 1 + turn ^ 2 := by positivity
  have minus : 0 < 1 - turn ^ 2 := by
    nlinarith only [mul_pos (show 0 < 1 - turn by linarith) (show 0 < 1 + turn by linarith)]
  have cosPos : 0 < Real.cos tile.angle := by
    rw [(eq_div_iff (ne_of_gt plus)).mpr inside.cosFrame]
    exact div_pos minus plus
  have sinPos : 0 < Real.sin tile.angle := by
    rw [(eq_div_iff (ne_of_gt plus)).mpr inside.sinFrame]
    exact div_pos (by linarith) plus
  have cosF : Real.cos tile.angle * (1 + (blend (rho leaf turn) (leaf.lo : ℝ) (leaf.hi : ℝ)) ^ 2) =
      1 - (blend (rho leaf turn) (leaf.lo : ℝ) (leaf.hi : ℝ)) ^ 2 := by
    rw [hblend]
    exact inside.cosFrame
  have sinF : Real.sin tile.angle * (1 + (blend (rho leaf turn) (leaf.lo : ℝ) (leaf.hi : ℝ)) ^ 2) =
      2 * blend (rho leaf turn) (leaf.lo : ℝ) (leaf.hi : ℝ) := by
    rw [hblend]
    exact inside.sinFrame
  have short : ∀ site, |10 * ((offAt leaf rail.vertical rail.level site : ℚ) : ℝ)| ≤ 9 := by
    intro site
    obtain ⟨low, high⟩ := shortQ site
    have low' : ((-9 : ℚ) : ℝ) ≤ ((10 * offAt leaf rail.vertical rail.level site : ℚ) : ℝ) :=
      Rat.cast_le.mpr low
    have high' : ((10 * offAt leaf rail.vertical rail.level site : ℚ) : ℝ) ≤ ((9 : ℚ) : ℝ) :=
      Rat.cast_le.mpr high
    push_cast at low' high'
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  have firstBill : ∀ top bottom site, ((rail.first site : ℚ) : ℝ) ≤
      faceAt (rail.stop : ℝ) 5 ((centerAt leaf rail.vertical site : ℚ) : ℝ)
          ((offAt leaf rail.vertical rail.level site : ℚ) : ℝ) (leaf.lo : ℝ) top -
        fee (leaf.lo : ℝ) (leaf.hi : ℝ) top -
      (faceAt (rail.start : ℝ) (-5) ((centerAt leaf rail.vertical site : ℚ) : ℝ)
          ((offAt leaf rail.vertical rail.level site : ℚ) : ℝ) (leaf.lo : ℝ) bottom +
        fee (leaf.lo : ℝ) (leaf.hi : ℝ) bottom) := by
    intro top bottom site
    have billQ := firstQ top bottom site
    have bill : ((_ : ℚ) : ℝ) ≤ ((_ : ℚ) : ℝ) := Rat.cast_le.mpr billQ
    push_cast at bill
    rw [faceQ_cast, faceQ_cast, feeQ_cast, feeQ_cast] at bill
    push_cast at bill
    exact bill
  have lastBill : ∀ top bottom site, ((rail.last site : ℚ) : ℝ) ≤
      faceAt (rail.stop : ℝ) 5 ((centerAt leaf rail.vertical site : ℚ) : ℝ)
          ((offAt leaf rail.vertical rail.level site : ℚ) : ℝ) (leaf.hi : ℝ) top -
        fee (leaf.lo : ℝ) (leaf.hi : ℝ) top -
      (faceAt (rail.start : ℝ) (-5) ((centerAt leaf rail.vertical site : ℚ) : ℝ)
          ((offAt leaf rail.vertical rail.level site : ℚ) : ℝ) (leaf.hi : ℝ) bottom +
        fee (leaf.lo : ℝ) (leaf.hi : ℝ) bottom) := by
    intro top bottom site
    have billQ := lastQ top bottom site
    have bill : ((_ : ℚ) : ℝ) ≤ ((_ : ℚ) : ℝ) := Rat.cast_le.mpr billQ
    push_cast at bill
    rw [faceQ_cast, faceQ_cast, feeQ_cast, feeQ_cast] at bill
    push_cast at bill
    exact bill
  have main := sharp_rail rail.vertical tile (rail.level : ℝ) (rail.start : ℝ) (rail.stop : ℝ)
    (leaf.lo : ℝ) (leaf.hi : ℝ) (rho leaf turn) r0 r1 orderR posR smallR cosPos sinPos cosF sinF
    (bilinear (alpha leaf tile) (beta leaf tile))
    (fun site => ((rail.first site : ℚ) : ℝ)) (fun site => ((rail.last site : ℚ) : ℝ))
    (fun site => ((centerAt leaf rail.vertical site : ℚ) : ℝ))
    (fun site => ((offAt leaf rail.vertical rail.level site : ℚ) : ℝ))
    (bilinear_nonneg a0 a1 b0 b1) (bilinear_sum _ _)
    (center_mix leaf rail.vertical tile _ _ hx hy)
    (off_mix leaf rail.vertical rail.level tile _ _ hx hy)
    short firstBill lastBill 1 zero_le_one le_rfl
  rw [one_mul] at main
  exact main

/-- The eight bills of a rail: the corners at the turn `lo`, then the corners at the turn `hi`. -/
def Rail.bill (rail : Rail) : Fin 8 → ℚ :=
  ![rail.b0, rail.b1, rail.b2, rail.b3, rail.b4, rail.b5, rail.b6, rail.b7]

/-- The weighted sum of one rational number a rail (`weight / den` is the lowered density). -/
def ratSum (den : ℕ) (rails : List Rail) (pick : Rail → ℚ) : ℚ :=
  (rails.map fun rail => (rail.weight : ℚ) / den * pick rail).sum

/-- The total of one of the eight vertices of a leaf: base level + pixel credit + weighted bills. -/
def vertexTotal (base credit : ℚ) (den : ℕ) (rails : List Rail) (vertex : Fin 8) : ℚ :=
  base + credit + ratSum den rails (fun rail => rail.bill vertex)

#print axioms faceQ_cast
#print axioms feeQ_cast
#print axioms position
#print axioms rail_sound

end SqPack.Ticket51
