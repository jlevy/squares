import SqPack.O1.SelectorFast
import SqPack.O1.SelectorTwoCover
import SqPack.O1.SelectorTwoFastCore

/-!
# Rows with two shift functions: the program with shared shadows gives the same answers

`SelectorFast` for the rows of a `Shelf3`:

* `Axis.rowF3_eq`, `Shelf3.boundF_eq`   : by unfolding;
* `Shelf3.solveF_eq`, `Shelf3.partF_eq` : by induction on the depth of the search;
* `Shelf3.optimalF`                     : **so the parts `Shelf3.partF` give `s(k² - d) = k`** (`Shelf3.optimalQ`).

Nothing is assumed.  Device: the directional selectors of Joost de Winter and Hakan Karakus.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1.Tangent

theorem Axis.rowF3_eq (A : Axis) (h : ℤ) (t : Turn) (c k : ℤ) (low : Bool) (m m' n side v : ℤ) (x y : Bend) :
    A.rowF3 h t k low (shadeOf h c k low m) m m' n side v x y = A.rowZ3 h t c k low m m' n side v x y := rfl

theorem Shelf3.useF_eq (T : Shelf3) (t : Turn) (c : ℤ) (A : Axis) (v0 v1 : ℤ) :
    T.useF t A v0 v1 (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1) = T.use t c A v0 v1 := by
  funext i
  unfold Shelf3.useF Shelf3.use Shelf.use
  simp only [Axis.metF_eq]

theorem Shelf3.listF_eq (T : Shelf3) (t : Turn) (c : ℤ) (A : Axis) (v0 v1 : ℤ) :
    T.listF t A v0 v1 (sideZ T.S.b.half c t.m0) (sideZ T.S.b.half c t.m1) = T.list t c A v0 v1 := by
  unfold Shelf3.listF Shelf3.list
  rw [T.useF_eq]

theorem Shelf3.rowPickF_eq (T : Shelf3) (t : Turn) (c : ℤ) (A : Axis) (v0 v1 z side : ℤ) (x y : Bend) (i : ℕ) :
    T.rowPickF t A v0 v1 z side (T.low t) (shadeOf T.S.b.half c T.ray (T.low t) t.m0) (shadeOf T.S.b.half c T.ray (T.low t) t.m1) x y i = T.rowPick t c A v0 v1 z side x y i := by
  unfold Shelf3.rowPickF Shelf3.rowPick
  simp only [Axis.rowF3_eq] <;> rfl

theorem Shelf3.colPickF_eq (T : Shelf3) (t : Turn) (c : ℤ) (A : Axis) (v0 v1 z : ℤ) :
    T.colPickF t A v0 v1 z (T.low t) (shadeOf T.S.b.half c T.ray (T.low t) t.m0) (shadeOf T.S.b.half c T.ray (T.low t) t.m1) = T.colPick t c A v0 v1 z := by
  funext i
  exact T.rowPickF_eq t c A v0 v1 z 1 (T.dneb i) (T.bend i) i

theorem Shelf3.linePickF_eq (T : Shelf3) (t : Turn) (c : ℤ) (A : Axis) (v0 v1 z : ℤ) :
    T.linePickF t A v0 v1 z (T.low t) (shadeOf T.S.b.half c T.ray (T.low t) t.m0) (shadeOf T.S.b.half c T.ray (T.low t) t.m1) = T.linePick t c A v0 v1 z := by
  funext i
  exact T.rowPickF_eq t c A v0 v1 z (-1) (T.bend i) (T.dneb i) i

theorem Shelf3.boundF_eq (T : Shelf3) (t : Turn) (c : ℤ) (A D : Axis) (x0 x1 y0 y1 : ℤ) : T.boundF t c A D x0 x1 y0 y1 = T.bound t c A D x0 x1 y0 y1 := by
  have side0 : (shadeOf T.S.b.half c T.ray (T.low t) t.m0).side = sideZ T.S.b.half c t.m0 := rfl
  have side1 : (shadeOf T.S.b.half c T.ray (T.low t) t.m1).side = sideZ T.S.b.half c t.m1 := rfl
  unfold Shelf3.boundF Shelf3.bound
  simp only [side0, side1, T.listF_eq, T.colPickF_eq, T.linePickF_eq]

theorem Shelf3.solveF_eq (T : Shelf3) (edge : ℤ) (A D : Axis) (fuel : ℕ) : ∀ (m0 m1 : ℤ) (x y : ℤ × ℤ), T.solveF edge A D fuel m0 m1 x y = T.solve edge A D fuel m0 m1 x y := by
  induction fuel with
  | zero => intro m0 m1 x y; rfl
  | succ fuel ih =>
    intro m0 m1 x y
    simp only [Shelf3.solveF, Shelf3.solve, T.boundF_eq, ih] <;> rfl

theorem Shelf3.singleF_eq (T : Shelf3) (p : Plan) (k i j : ℕ) : T.singleF p k i j = T.single p k i j := by
  unfold Shelf3.singleF Shelf3.single
  simp only [T.solveF_eq] <;> rfl

theorem Shelf3.partF_eq (T : Shelf3) (p : Plan) (R r : ℕ) : T.partF p R r = T.partQ p R r := by
  unfold Shelf3.partF Shelf3.partQ
  simp only [T.singleF_eq]

/-- **The tests `Shelf3.ready` and the parts `Shelf3.partF` give `s(k² - d) = k`**, for tables whose rows have two shift functions. -/
theorem Shelf3.optimalF (T : Shelf3) (p : Plan) {d R : ℕ} (few : d < T.S.b.w*T.S.b.w) (ready : T.ready p d = true) (hR : 0 < R) (runs : ∀ r < R, T.partF p R r = true) :
    IsOptimal (T.S.b.w*T.S.b.w-d) T.S.b.w :=
  T.optimalQ p few ready hR fun r less => by rw [← T.partF_eq]; exact runs r less

#print axioms Shelf3.partF_eq
#print axioms Shelf3.optimalF

end SqPack.O1.Tangent
