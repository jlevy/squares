import SqPack.Draft.ConcaveLayerMeasure

/-!
# The concave layer bound: a board of layers and its mass in a square (round 13, draft; it closes no cell)

* `Layer` : a segment of an axis-parallel line (`pos` = the line, `[lo, hi]` = the segment) with a `height`
  (mass per unit length); `hBoard`, `vBoard` : the measures of a list of horizontal / vertical layers.
* `hSum q layers`, `vSum q layers` : the real LAYER SUM of the square `q` (each term may be negative).
* `hBoard_closedSet_ge`, `vBoard_closedSet_ge`, `board_closedSet_ge` : the mass of the closed square `q`
  (`cos > 0`, `sin > 0`) is at least its layer sum, for ANY list of layers with nonnegative heights.
* `hBoard_univ`, `vBoard_univ` : the total mass of a board is the sum of `height * (hi - lo)` (for `lo ≤ hi`).
-/

set_option linter.style.longLine false

open MeasureTheory

noncomputable section

namespace SqPack

/-- A segment `[lo, hi]` of the axis-parallel line `pos` with mass `height` per unit length. -/
structure Layer where
  /-- the line: `y = pos` for a horizontal layer, `x = pos` for a vertical one -/
  pos : ℝ
  /-- the lower end of the segment -/
  lo : ℝ
  /-- the upper end of the segment -/
  hi : ℝ
  /-- the mass per unit length -/
  height : ℝ

/-- The measure of a list of horizontal layers. -/
def hBoard (layers : List Layer) : Measure Plane :=
  (layers.map fun l => ENNReal.ofReal l.height • hSeg l.pos l.lo l.hi).sum

/-- The measure of a list of vertical layers. -/
def vBoard (layers : List Layer) : Measure Plane :=
  (layers.map fun l => ENNReal.ofReal l.height • vSeg l.pos l.lo l.hi).sum

/-- The term of one horizontal layer in the layer sum of the square `q`. -/
def hTerm (q : USq) (l : Layer) : ℝ :=
  l.height * (min l.hi (q.x + q.hRight l.pos) - max l.lo (q.x + q.hLeft l.pos))

/-- The term of one vertical layer in the layer sum of the square `q`. -/
def vTerm (q : USq) (l : Layer) : ℝ :=
  l.height * (min l.hi (q.y + q.vHigh l.pos) - max l.lo (q.y + q.vLow l.pos))

/-- The layer sum of the horizontal layers. -/
def hSum (q : USq) (layers : List Layer) : ℝ := (layers.map (hTerm q)).sum

/-- The layer sum of the vertical layers. -/
def vSum (q : USq) (layers : List Layer) : ℝ := (layers.map (vTerm q)).sum

theorem hBoard_cons (l : Layer) (ls : List Layer) (region : Set Plane) :
    hBoard (l :: ls) region = ENNReal.ofReal l.height * hSeg l.pos l.lo l.hi region + hBoard ls region := by
  simp [hBoard, Measure.add_apply, Measure.smul_apply]

theorem vBoard_cons (l : Layer) (ls : List Layer) (region : Set Plane) :
    vBoard (l :: ls) region = ENNReal.ofReal l.height * vSeg l.pos l.lo l.hi region + vBoard ls region := by
  simp [vBoard, Measure.add_apply, Measure.smul_apply]

theorem hBoard_closedSet_ge (q : USq) (layers : List Layer) (hc : 0 < Real.cos q.angle)
    (hs : 0 < Real.sin q.angle) (nonneg : ∀ l ∈ layers, 0 ≤ l.height) :
    ENNReal.ofReal (hSum q layers) ≤ hBoard layers q.closedSet := by
  induction layers with
  | nil => simp [hSum]
  | cons l ls ih =>
    have hl : 0 ≤ l.height := nonneg l (by simp)
    have rest := ih fun m hm => nonneg m (by simp [hm])
    have step : ENNReal.ofReal (hTerm q l) ≤ ENNReal.ofReal l.height * hSeg l.pos l.lo l.hi q.closedSet := by
      unfold hTerm
      rw [ENNReal.ofReal_mul hl]
      gcongr
      exact hSeg_closedSet_ge q l.pos l.lo l.hi hc hs
    have split : hSum q (l :: ls) = hTerm q l + hSum q ls := by simp [hSum]
    rw [split, hBoard_cons]
    exact ENNReal.ofReal_add_le.trans (add_le_add step rest)

theorem vBoard_closedSet_ge (q : USq) (layers : List Layer) (hc : 0 < Real.cos q.angle)
    (hs : 0 < Real.sin q.angle) (nonneg : ∀ l ∈ layers, 0 ≤ l.height) :
    ENNReal.ofReal (vSum q layers) ≤ vBoard layers q.closedSet := by
  induction layers with
  | nil => simp [vSum]
  | cons l ls ih =>
    have hl : 0 ≤ l.height := nonneg l (by simp)
    have rest := ih fun m hm => nonneg m (by simp [hm])
    have step : ENNReal.ofReal (vTerm q l) ≤ ENNReal.ofReal l.height * vSeg l.pos l.lo l.hi q.closedSet := by
      unfold vTerm
      rw [ENNReal.ofReal_mul hl]
      gcongr
      exact vSeg_closedSet_ge q l.pos l.lo l.hi hc hs
    have split : vSum q (l :: ls) = vTerm q l + vSum q ls := by simp [vSum]
    rw [split, vBoard_cons]
    exact ENNReal.ofReal_add_le.trans (add_le_add step rest)

/-- THE POSE BOUND: the mass of the closed square in a board of layers is at least its layer sum. -/
theorem board_closedSet_ge (q : USq) (hor ver : List Layer) (hc : 0 < Real.cos q.angle)
    (hs : 0 < Real.sin q.angle) (hnonneg : ∀ l ∈ hor, 0 ≤ l.height) (vnonneg : ∀ l ∈ ver, 0 ≤ l.height) :
    ENNReal.ofReal (hSum q hor + vSum q ver) ≤ (hBoard hor + vBoard ver) q.closedSet := by
  rw [Measure.add_apply]
  exact ENNReal.ofReal_add_le.trans
    (add_le_add (hBoard_closedSet_ge q hor hc hs hnonneg) (vBoard_closedSet_ge q ver hc hs vnonneg))

/-- The total mass of a horizontal board. -/
theorem hBoard_univ (layers : List Layer) :
    hBoard layers Set.univ = (layers.map fun l => ENNReal.ofReal l.height * ENNReal.ofReal (l.hi - l.lo)).sum := by
  induction layers with
  | nil => simp [hBoard]
  | cons l ls ih => rw [hBoard_cons, ih, hSeg_univ]; simp

/-- The total mass of a vertical board. -/
theorem vBoard_univ (layers : List Layer) :
    vBoard layers Set.univ = (layers.map fun l => ENNReal.ofReal l.height * ENNReal.ofReal (l.hi - l.lo)).sum := by
  induction layers with
  | nil => simp [vBoard]
  | cons l ls ih => rw [vBoard_cons, ih, vSeg_univ]; simp

end SqPack
