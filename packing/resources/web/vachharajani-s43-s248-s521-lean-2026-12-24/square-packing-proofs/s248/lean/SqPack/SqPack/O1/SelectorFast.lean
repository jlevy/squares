import SqPack.O1.SelectorRayCover
import SqPack.O1.SelectorFastCore

/-!
# The program with shared shadows gives the same answers

`SelectorFastCore` computes the shadows of the tile once a box instead of 36 times a row.  Each of its functions equals the one of `SelectorRayCore`:

* `Axis.rowF_eq`, `Axis.metF_eq`, `Shelf2.boundF_eq` : by unfolding;
* `Shelf2.solveF_eq`, `Shelf2.partF_eq`              : by induction on the depth of the search;
* `Shelf2.optimalF`                                  : **so the parts `Shelf2.partF` give `s(k² - d) = k`** (`Shelf2.optimalQ`).

Nothing is assumed.  Device: the directional selectors of Joost de Winter and Hakan Karakus.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1.Tangent

theorem Axis.rowF_eq (A : Axis) (h : ℤ) (t : Turn) (c k : ℤ) (low : Bool) (m m' n side v : ℤ) (x : Bend) :
    A.rowF h t k low (shadeOf h c k low m) m m' n side v x = A.rowZ2 h t c k low m m' n side v x := rfl

theorem Axis.metF_eq (A : Axis) (h c m1 n side m v : ℤ) : A.metF h m1 n side v (sideZ h c m) = A.metZ h c m1 n side m v := by
  obtain ⟨kind, base⟩ := A
  cases kind <;> rfl

theorem Shelf2.useF_eq (T : Shelf2) (t : Turn) (c : ℤ) (A : Axis) (v0 v1 : ℤ) :
    T.useF t A v0 v1 (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1) = T.use t c A v0 v1 := by
  funext i
  unfold Shelf2.useF Shelf2.use Shelf.use
  simp only [Axis.metF_eq]

theorem Shelf2.listF_eq (T : Shelf2) (t : Turn) (c : ℤ) (A : Axis) (v0 v1 : ℤ) :
    T.listF t A v0 v1 (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1) = T.list t c A v0 v1 := by
  unfold Shelf2.listF Shelf2.list
  rw [T.useF_eq]

theorem Shelf2.rowPickF_eq (T : Shelf2) (t : Turn) (c : ℤ) (A : Axis) (v0 v1 z side : ℤ) :
    T.rowPickF t A v0 v1 z side (T.low t) (shadeOf T.S.b.half c T.ray (T.low t) t.m0) (shadeOf T.S.b.half c T.ray (T.low t) t.m1) = T.rowPick t c A v0 v1 z side := by
  funext i
  unfold Shelf2.rowPickF Shelf2.rowPick
  simp only [Axis.rowF_eq] <;> rfl

theorem Shelf2.boundF_eq (T : Shelf2) (t : Turn) (c : ℤ) (A D : Axis) (x0 x1 y0 y1 : ℤ) : T.boundF t c A D x0 x1 y0 y1 = T.bound t c A D x0 x1 y0 y1 := by
  have side0 : (shadeOf T.S.b.half c T.ray (T.low t) t.m0).side = sideZ T.S.b.half c t.m0 := rfl
  have side1 : (shadeOf T.S.b.half c T.ray (T.low t) t.m1).side = sideZ T.S.b.half c t.m1 := rfl
  unfold Shelf2.boundF Shelf2.bound
  simp only [side0, side1, T.listF_eq, T.rowPickF_eq]

theorem Shelf2.solveF_eq (T : Shelf2) (edge : ℤ) (A D : Axis) (fuel : ℕ) : ∀ (m0 m1 : ℤ) (x y : ℤ × ℤ), T.solveF edge A D fuel m0 m1 x y = T.solve edge A D fuel m0 m1 x y := by
  induction fuel with
  | zero => intro m0 m1 x y; rfl
  | succ fuel ih =>
    intro m0 m1 x y
    simp only [Shelf2.solveF, Shelf2.solve, T.boundF_eq, ih] <;> rfl

theorem Shelf2.singleF_eq (T : Shelf2) (p : Plan) (k i j : ℕ) : T.singleF p k i j = T.single p k i j := by
  unfold Shelf2.singleF Shelf2.single
  simp only [T.solveF_eq] <;> rfl

theorem Shelf2.partF_eq (T : Shelf2) (p : Plan) (R r : ℕ) : T.partF p R r = T.partQ p R r := by
  unfold Shelf2.partF Shelf2.partQ
  simp only [T.singleF_eq]

/-- **The tests `Shelf2.ready` and the parts `Shelf2.partF` give `s(k² - d) = k`.** -/
theorem Shelf2.optimalF (T : Shelf2) (p : Plan) {d R : ℕ} (few : d < T.S.b.w*T.S.b.w) (ready : T.ready p d = true) (hR : 0 < R) (runs : ∀ r < R, T.partF p R r = true) :
    IsOptimal (T.S.b.w*T.S.b.w-d) T.S.b.w :=
  T.optimalQ p few ready hR fun r less => by rw [← T.partF_eq]; exact runs r less

#print axioms Shelf2.partF_eq
#print axioms Shelf2.optimalF

end SqPack.O1.Tangent
