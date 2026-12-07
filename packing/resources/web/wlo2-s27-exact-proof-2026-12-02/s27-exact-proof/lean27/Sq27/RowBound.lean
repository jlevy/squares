import S27Endpoint

/-!
The row bound in a corner frame (a link of the proof that removes `hproj`).

A row of four tiles `T 0, ..., T 3` is given in the frame of a corner of the container: the tile has
centre `(x, y)` and axes `(c, s)`, `(-s, c)`; the wall `u ≥ 0` is the container side that the
row runs towards, the line `v = 0` is the container side that it lies along.  `row_bound` is the
statement of `S27Endpoint.projected_row_support`, with its hypotheses in the form that the leaf test
produces: the three conditions `cosine`, `clear`, `loc` on the tiles relative to the anchor at the
chord height `v`, and the physical facts as walls and disjointness of interiors.
-/

namespace Sq27

open S27Endpoint

/-- A point of the anchor frame, mapped to the corner frame and back (`relative_mem` of
`S27Endpoint`, which is private there). -/
theorem relative_mem' (strict : Bool) (t p : Tile) (hu : p.c^2+p.s^2=1) (u v : ℝ) :
    (if strict then (relative t p).inside u v else (relative t p).closed u v) →
    (if strict then t.inside (p.x+p.c*u-p.s*v) (p.y+p.s*u+p.c*v)
     else t.closed (p.x+p.c*u-p.s*v) (p.y+p.s*u+p.c*v)) := by
  let q := relative t p
  have h1 : q.c*(u-q.x)+q.s*(v-q.y) =
      t.c*(p.x+p.c*u-p.s*v-t.x)+t.s*(p.y+p.s*u+p.c*v-t.y) := by
    dsimp [q,relative]; linear_combination (t.c*(p.x-t.x)+t.s*(p.y-t.y))*hu
  have h2 : -q.s*(u-q.x)+q.c*(v-q.y) =
      -t.s*(p.x+p.c*u-p.s*v-t.x)+t.c*(p.y+p.s*u+p.c*v-t.y) := by
    dsimp [q,relative]; linear_combination (-t.s*(p.x-t.x)+t.c*(p.y-t.y))*hu
  change (if strict then q.inside u v else q.closed u v) → _
  cases strict <;> simp only [Bool.false_eq_true, ite_false, ite_true, Tile.closed, Tile.inside, h1,
    h2] <;> exact id

/-- The anchor in its own frame. -/
theorem relative_self (p : Tile) (hu : p.c^2+p.s^2=1) : relative p p = ⟨0, 0, 1, 0⟩ := by
  simp only [relative, sub_self, mul_zero, add_zero, mul_comm p.s p.c]
  congr 1
  nlinarith [hu]

/-- **Row bound.**  Four tiles in a corner frame, with the anchor `T 0` nearest the middle of the
board.  The tiles are unit squares with axes `(c, s)`; the closed tiles lie in `u ≥ 0` and the
anchor in `v ≥ 0`; the interiors are disjoint.  If, relative to the anchor, the tiles have the
chord data at height `v` that `projected_row_support` asks for, the tip `(px, py)` of the anchor
satisfies `4a + b ≤ a px + b py`. -/
theorem row_bound (T : Fin 4 → Tile) {a b v : ℝ}
    (unit : ∀ i, (T i).c^2 + (T i).s^2 = 1) (cpos : 0 ≤ (T 0).c)
    (apart : ∀ i j, i ≠ j → ∀ x y, (T i).inside x y → ¬ (T j).inside x y)
    (wallU : ∀ i u w, (T i).closed u w → 0 ≤ u)
    (floor : ∀ u w, (T 0).closed u w → 0 ≤ w)
    (hs0 : |(T 0).s| ≤ 7/100)
    (hv : 1/2 - v ∈ Set.Icc (3/20:ℝ) (1/4))
    (hsw : |(T 0).s| ≤ (12/25)*(59/100)*(1/2 - v))
    (cosine : ∀ i, 99/100 ≤ (relative (T i) (T 0)).c)
    (clear : ∀ i, |((relative (T i) (T 0)).y - v)/(relative (T i) (T 0)).c|
      + |(relative (T i) (T 0)).s|/2 < 1/2)
    (loc : ∀ i, |(relative (T i) (T 0)).x
      + ((relative (T i) (T 0)).y - v)*(relative (T i) (T 0)).s/(relative (T i) (T 0)).c
      + (i.val:ℝ)| ≤ 1/4)
    (ha : a ∈ Set.Icc (59/100:ℝ) (81/100)) (hb : b ∈ Set.Icc (59/100:ℝ) (81/100)) :
    4*a+b ≤ a*((T 0).x + ((T 0).c - (T 0).s)/2) + b*((T 0).y + ((T 0).s + (T 0).c)/2) := by
  have hu0 := unit 0
  have hanchor : relative (T 0) (T 0) = ⟨0, 0, 1, 0⟩ := relative_self (T 0) hu0
  -- the anchor frame tiles are unit squares
  have hunit : ∀ i, (relative (T i) (T 0)).c^2 + (relative (T i) (T 0)).s^2 = 1 := by
    intro i
    dsimp [relative]
    linear_combination ((T i).c^2+(T i).s^2)*hu0 + unit i
  -- interiors in the anchor frame are disjoint
  have apart' : ∀ i j, i ≠ j → ∀ x y, (relative (T i) (T 0)).inside x y →
      ¬ (relative (T j) (T 0)).inside x y := by
    intro i j hij x y hi hj
    have hi' := relative_mem' true (T i) (T 0) hu0 x y hi
    have hj' := relative_mem' true (T j) (T 0) hu0 x y hj
    simp only [ite_true] at hi' hj'
    exact apart i j hij _ _ hi' hj'
  -- the far wall, along the chord
  have wall : ∀ u, (relative (T 3) (T 0)).closed u v →
      0 ≤ (T 0).x + (T 0).c*u - (T 0).s*v := by
    intro u hu
    have h := relative_mem' false (T 3) (T 0) hu0 u v hu
    simp only [Bool.false_eq_true, ite_false] at h
    exact wallU 3 _ _ h
  -- the two lower vertices of the anchor
  have anchor_closed : ∀ u w, |u| ≤ 1/2 → |w| ≤ 1/2 →
      (T 0).closed ((T 0).x + (T 0).c*u - (T 0).s*w) ((T 0).y + (T 0).s*u + (T 0).c*w) := by
    intro u w hu hw
    have h : (relative (T 0) (T 0)).closed u w := by
      rw [hanchor]
      simp only [Tile.closed]
      exact ⟨by simpa using hu, by simpa using hw⟩
    have h2 := relative_mem' false (T 0) (T 0) hu0 u w h
    simpa only [Bool.false_eq_true, ite_false] using h2
  have bottom1 : 0 ≤ (T 0).y + ((T 0).s - (T 0).c)/2 := by
    have h := floor _ _ (anchor_closed (1/2) (-(1/2)) (by norm_num) (by norm_num))
    linarith
  have bottom2 : 0 ≤ (T 0).y - ((T 0).s + (T 0).c)/2 := by
    have h := floor _ _ (anchor_closed (-(1/2)) (-(1/2)) (by norm_num) (by norm_num))
    linarith
  have key := projected_row_support (fun i => relative (T i) (T 0)) (X := (T 0).x) (Y := (T 0).y)
    (c := (T 0).c) (s := (T 0).s) (v := v) (a := a) (b := b) hanchor hunit cosine clear loc apart'
    wall bottom1 bottom2 hu0 cpos hs0 hsw hv ha hb
  exact key

end Sq27
