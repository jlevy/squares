import SqPack.Draft.ConcaveLayerBoard

/-!
# The concave layer bound: THE BOX THEOREM (round 13, draft; it closes no cell)

An `Encl` is a layer together with two functions of the OTHER centre coordinate: `up` (a concave lower enclosure of
the right / upper chord end, measured from the centre) and `dn` (a convex upper enclosure of the left / lower chord
end).  Its term `height * (min hi (along + up other) - max lo (along + dn other))` is concave in `along` and in
`other`, so the sum `boxSum hor ver x y` over two lists is concave in `x` and in `y`.

`box_mass_ge` : for a closed unit square `q` (`cos > 0`, `sin > 0`) whose centre lies in the rectangle
`[x1, x2] × [y1, y2]` and whose chord ends obey the enclosures, the mass of `q` in the board of these layers is at
least the least of the four corner values of `boxSum`.  This is the soundness statement of one box of a checker:
what remains for a checker is to compute enclosures that hold for every angle of a slab and to evaluate four sums.
-/

set_option linter.style.longLine false

open MeasureTheory

noncomputable section

namespace SqPack

/-- A layer with enclosures of its chord ends as functions of the other centre coordinate. -/
structure Encl where
  /-- the line of the layer -/
  pos : ℝ
  /-- the lower end of the segment -/
  lo : ℝ
  /-- the upper end of the segment -/
  hi : ℝ
  /-- the mass per unit length -/
  height : ℝ
  /-- a lower enclosure of the right / upper chord end (from the centre), a function of the other coordinate -/
  up : ℝ → ℝ
  /-- an upper enclosure of the left / lower chord end (from the centre), a function of the other coordinate -/
  dn : ℝ → ℝ

/-- The layer of an enclosure. -/
def Encl.layer (e : Encl) : Layer := ⟨e.pos, e.lo, e.hi, e.height⟩

/-- The term of an enclosure at the centre coordinates `along` (along the line) and `other`. -/
def Encl.term (e : Encl) (along other : ℝ) : ℝ :=
  e.height * (min e.hi (along + e.up other) - max e.lo (along + e.dn other))

/-- The sum of the terms of a list of enclosures. -/
def enclSum (es : List Encl) (along other : ℝ) : ℝ := (es.map fun e => e.term along other).sum

/-- An enclosure is good: nonnegative height, `up` concave, `dn` convex. -/
def Encl.Good (e : Encl) : Prop :=
  0 ≤ e.height ∧ ConcaveOn ℝ Set.univ e.up ∧ ConvexOn ℝ Set.univ e.dn

theorem term_mono {a b x r r' l l' : ℝ} (hr : r ≤ r') (hl : l' ≤ l) :
    min b (x + r) - max a (x + l) ≤ min b (x + r') - max a (x + l') := by
  have h1 : min b (x + r) ≤ min b (x + r') := min_le_min le_rfl (by linarith)
  have h2 : max a (x + l') ≤ max a (x + l) := max_le_max le_rfl (by linarith)
  linarith

theorem Encl.concave_along (e : Encl) (hh : 0 ≤ e.height) (other : ℝ) :
    ConcaveOn ℝ Set.univ fun along : ℝ => e.term along other := by
  have lin1 : ConcaveOn ℝ Set.univ fun along : ℝ => along + e.up other :=
    (concaveOn_id convex_univ).add (concaveOn_const (e.up other) convex_univ)
  have lin2 : ConvexOn ℝ Set.univ fun along : ℝ => along + e.dn other :=
    (convexOn_id convex_univ).add (convexOn_const (e.dn other) convex_univ)
  have top : ConcaveOn ℝ Set.univ fun along : ℝ => min e.hi (along + e.up other) :=
    (concaveOn_const e.hi convex_univ).inf lin1
  have bot : ConvexOn ℝ Set.univ fun along : ℝ => max e.lo (along + e.dn other) :=
    (convexOn_const e.lo convex_univ).sup lin2
  exact (top.sub bot).smul hh

theorem Encl.concave_other (e : Encl) (good : e.Good) (along : ℝ) :
    ConcaveOn ℝ Set.univ fun other : ℝ => e.term along other := by
  obtain ⟨hh, hup, hdn⟩ := good
  have lin1 : ConcaveOn ℝ Set.univ fun other : ℝ => along + e.up other :=
    (concaveOn_const along convex_univ).add hup
  have lin2 : ConvexOn ℝ Set.univ fun other : ℝ => along + e.dn other :=
    (convexOn_const along convex_univ).add hdn
  have top : ConcaveOn ℝ Set.univ fun other : ℝ => min e.hi (along + e.up other) :=
    (concaveOn_const e.hi convex_univ).inf lin1
  have bot : ConvexOn ℝ Set.univ fun other : ℝ => max e.lo (along + e.dn other) :=
    (convexOn_const e.lo convex_univ).sup lin2
  exact (top.sub bot).smul hh

theorem enclSum_concave_along (es : List Encl) (good : ∀ e ∈ es, e.Good) (other : ℝ) :
    ConcaveOn ℝ Set.univ fun along : ℝ => enclSum es along other := by
  induction es with
  | nil =>
    have shape : (fun along : ℝ => enclSum [] along other) = fun _ => (0 : ℝ) := by
      funext a; simp [enclSum]
    rw [shape]; exact concaveOn_const 0 convex_univ
  | cons e es ih =>
    have head := e.concave_along (good e (by simp)).1 other
    have tail := ih fun m hm => good m (by simp [hm])
    have shape : (fun along : ℝ => enclSum (e :: es) along other) =
        (fun along : ℝ => e.term along other) + fun along : ℝ => enclSum es along other := by
      funext a; simp [enclSum]
    rw [shape]; exact head.add tail

theorem enclSum_concave_other (es : List Encl) (good : ∀ e ∈ es, e.Good) (along : ℝ) :
    ConcaveOn ℝ Set.univ fun other : ℝ => enclSum es along other := by
  induction es with
  | nil =>
    have shape : (fun other : ℝ => enclSum [] along other) = fun _ => (0 : ℝ) := by
      funext a; simp [enclSum]
    rw [shape]; exact concaveOn_const 0 convex_univ
  | cons e es ih =>
    have head := e.concave_other (good e (by simp)) along
    have tail := ih fun m hm => good m (by simp [hm])
    have shape : (fun other : ℝ => enclSum (e :: es) along other) =
        (fun other : ℝ => e.term along other) + fun other : ℝ => enclSum es along other := by
      funext a; simp [enclSum]
    rw [shape]; exact head.add tail

/-- The box sum: horizontal enclosures run along `x`, vertical ones along `y`. -/
def boxSum (hor ver : List Encl) (x y : ℝ) : ℝ := enclSum hor x y + enclSum ver y x

theorem boxSum_concave_x (hor ver : List Encl) (hgood : ∀ e ∈ hor, e.Good) (vgood : ∀ e ∈ ver, e.Good) (y : ℝ) :
    ConcaveOn ℝ Set.univ fun x : ℝ => boxSum hor ver x y :=
  (enclSum_concave_along hor hgood y).add (enclSum_concave_other ver vgood y)

theorem boxSum_concave_y (hor ver : List Encl) (hgood : ∀ e ∈ hor, e.Good) (vgood : ∀ e ∈ ver, e.Good) (x : ℝ) :
    ConcaveOn ℝ Set.univ fun y : ℝ => boxSum hor ver x y :=
  (enclSum_concave_other hor hgood x).add (enclSum_concave_along ver vgood x)

/-- The layer sum of a square is at least the enclosure sum, when the enclosures hold at its centre. -/
theorem enclSum_le_hSum (q : USq) (es : List Encl) (good : ∀ e ∈ es, e.Good)
    (encl : ∀ e ∈ es, e.up q.y ≤ q.hRight e.pos ∧ q.hLeft e.pos ≤ e.dn q.y) :
    enclSum es q.x q.y ≤ hSum q (es.map Encl.layer) := by
  induction es with
  | nil => simp [enclSum, hSum]
  | cons e es ih =>
    have rest := ih (fun m hm => good m (by simp [hm])) (fun m hm => encl m (by simp [hm]))
    have one : e.term q.x q.y ≤ hTerm q e.layer :=
      mul_le_mul_of_nonneg_left (term_mono (encl e (by simp)).1 (encl e (by simp)).2) (good e (by simp)).1
    have s1 : enclSum (e :: es) q.x q.y = e.term q.x q.y + enclSum es q.x q.y := by simp [enclSum]
    have s2 : hSum q ((e :: es).map Encl.layer) = hTerm q e.layer + hSum q (es.map Encl.layer) := by simp [hSum]
    rw [s1, s2]; exact add_le_add one rest

theorem enclSum_le_vSum (q : USq) (es : List Encl) (good : ∀ e ∈ es, e.Good)
    (encl : ∀ e ∈ es, e.up q.x ≤ q.vHigh e.pos ∧ q.vLow e.pos ≤ e.dn q.x) :
    enclSum es q.y q.x ≤ vSum q (es.map Encl.layer) := by
  induction es with
  | nil => simp [enclSum, vSum]
  | cons e es ih =>
    have rest := ih (fun m hm => good m (by simp [hm])) (fun m hm => encl m (by simp [hm]))
    have one : e.term q.y q.x ≤ vTerm q e.layer :=
      mul_le_mul_of_nonneg_left (term_mono (encl e (by simp)).1 (encl e (by simp)).2) (good e (by simp)).1
    have s1 : enclSum (e :: es) q.y q.x = e.term q.y q.x + enclSum es q.y q.x := by simp [enclSum]
    have s2 : vSum q ((e :: es).map Encl.layer) = vTerm q e.layer + vSum q (es.map Encl.layer) := by simp [vSum]
    rw [s1, s2]; exact add_le_add one rest

/-- THE BOX THEOREM. -/
theorem box_mass_ge (hor ver : List Encl) (hgood : ∀ e ∈ hor, e.Good) (vgood : ∀ e ∈ ver, e.Good)
    {x1 x2 y1 y2 : ℝ} (q : USq) (hc : 0 < Real.cos q.angle) (hs : 0 < Real.sin q.angle)
    (hx : q.x ∈ Set.Icc x1 x2) (hy : q.y ∈ Set.Icc y1 y2)
    (hencl : ∀ e ∈ hor, e.up q.y ≤ q.hRight e.pos ∧ q.hLeft e.pos ≤ e.dn q.y)
    (vencl : ∀ e ∈ ver, e.up q.x ≤ q.vHigh e.pos ∧ q.vLow e.pos ≤ e.dn q.x) :
    ENNReal.ofReal (min (min (boxSum hor ver x1 y1) (boxSum hor ver x1 y2))
        (min (boxSum hor ver x2 y1) (boxSum hor ver x2 y2))) ≤
      (hBoard (hor.map Encl.layer) + vBoard (ver.map Encl.layer)) q.closedSet := by
  have corner := corner_min_le (G := boxSum hor ver) (boxSum_concave_x hor ver hgood vgood)
    (boxSum_concave_y hor ver hgood vgood) hx hy
  have sums : boxSum hor ver q.x q.y ≤ hSum q (hor.map Encl.layer) + vSum q (ver.map Encl.layer) :=
    add_le_add (enclSum_le_hSum q hor hgood hencl) (enclSum_le_vSum q ver vgood vencl)
  have hnonneg : ∀ l ∈ hor.map Encl.layer, 0 ≤ l.height := by
    intro l hl
    obtain ⟨e, he, rfl⟩ := List.mem_map.mp hl
    exact (hgood e he).1
  have vnonneg : ∀ l ∈ ver.map Encl.layer, 0 ≤ l.height := by
    intro l hl
    obtain ⟨e, he, rfl⟩ := List.mem_map.mp hl
    exact (vgood e he).1
  exact (ENNReal.ofReal_le_ofReal (corner.trans sums)).trans
    (board_closedSet_ge q _ _ hc hs hnonneg vnonneg)

end SqPack
