import SqPack.O1.SelectorRay

/-!
# Shifted rows with two functions, one for each side

In `SelectorRay` the shift function of a row is even in the first coordinate: its values on `(-1, 1)`, `(-m, 1)`, `(-1, m)` are those on `(1, 1)`, `(m, 1)`, `(1, m)`.  Nothing needs that.  Here the
second quadrant has its own values `A₁'`, `A'`, `B'`.  A tile turned to the left is held mainly by `A` and `B'`, a tile turned to the right mainly by `A'` and `B`, so one row can serve both.
The device (directional selectors) is public: Joost de Winter; Hakan Karakus, "Seven deletions from a square grid", 2.1.  The text of the two half-plane proofs is that of `SelectorRay`
(made by `work/opus/r43/mk_two.py` with counted changes).

* `OnRight`, `OnLeft`           : the six tests that each half of the upper half plane needs;
* `bend4`                       : the shift function for every direction, odd;
* `OnBoth.near`                 : the tests are enough for every direction;
* `claims_two`, `claims_two_column` : what a tile claims on such a row, and on its image under a quarter turn;
* `OnRay.both`                  : a row with one function is the case of equal values.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1

/-- The six tests on the first quadrant, for a tile with cosine `C` and sine `S`, `0 ≤ S ≤ C`: `u` = place on the row minus centre, `w` = centre minus height. -/
structure OnRight (C S m A₁ A B u w : ℝ) : Prop where
  side  : |u| ≤ (C+S)/2
  high  : |w| ≤ (C+S)/2
  diag  : |u - w + A₁| ≤ C
  east  : |m*u - w + A| ≤ (m*C+S+|m*S-C|)/2
  north : |u - m*w + B| ≤ ((m+1)*C+(m-1)*S)/2
  flat  : |u*C - w*S + hat m A₁ A B C S| ≤ 1/2

/-- The six tests on the second quadrant. -/
structure OnLeft (C S m A₁ A B u w : ℝ) : Prop where
  side  : |u| ≤ (C+S)/2
  high  : |w| ≤ (C+S)/2
  diag  : |-u - w + A₁| ≤ C
  west  : |-(m*u) - w + A| ≤ ((m+1)*C+(m-1)*S)/2
  south : |-u - m*w + B| ≤ (m*C+S+|m*S-C|)/2
  steep : |-(u*S) - w*C + hat m A₁ A B S C| ≤ 1/2

private theorem cone {α β a b A B c L H : ℝ} (pos : 0 < c) (hα : 0 ≤ α) (hβ : 0 ≤ β) (ha : |a| ≤ A) (hb : |b| ≤ B) (left : c*L = α*a + β*b) (right : α*A + β*B = c*H) : |L| ≤ H := by
  have first := abs_le.mp ha
  have second := abs_le.mp hb
  have one := mul_le_mul_of_nonneg_left first.1 hα
  have two := mul_le_mul_of_nonneg_left first.2 hα
  have three := mul_le_mul_of_nonneg_left second.1 hβ
  have four := mul_le_mul_of_nonneg_left second.2 hβ
  refine abs_le.mpr ⟨le_of_mul_le_mul_left ?_ pos, le_of_mul_le_mul_left ?_ pos⟩
  · rw [left, mul_neg, ← right]; linarith
  · rw [left, ← right]; linarith

variable {C S m A₁ A B A₁' A' B' u w : ℝ}

/-- The right part of the upper half plane (the proof of `OnRay.right`, which uses only these six tests). -/
theorem OnRight.near (on : OnRight C S m A₁ A B u w) (hm : 1 < m) (unit : C^2 + S^2 = 1) (zero : 0 ≤ S) (less : S ≤ C) {p r : ℝ} (hp : 0 ≤ p) (up : 0 ≤ r) :
    |u*p - w*r + hat m A₁ A B p r| ≤ (p*C + r*S + |-p*S + r*C|)/2 := by
  have posC : 0 < C := by nlinarith
  have posm : 0 < m-1 := by linarith
  have diag := on.diag
  have east := on.east
  have flat := on.flat
  rcases le_total (m*r) p with far | far
  · -- between (1, 0) and (m, 1)
    rw [hat_low far]
    rcases le_total (r*C) (p*S) with below | above
    · rw [abs_of_nonpos (by linarith : -p*S + r*C ≤ 0)]
      rcases le_total C (m*S) with wide | thin
      · rw [abs_of_nonneg (by linarith : 0 ≤ m*S-C)] at east
        exact cone one_pos (sub_nonneg.mpr far) up on.side east (by ring) (by ring)
      · rw [hat_low thin] at flat
        rcases zero.eq_or_lt with same | strict
        · have eq : r = 0 := by subst same; nlinarith
          subst eq; subst same
          exact cone one_pos hp le_rfl on.side on.high (by ring) (by ring)
        · exact cone strict (sub_nonneg.mpr below) up on.side flat (by ring) (by linear_combination (-(r/2))*unit)
    · rw [abs_of_nonneg (by linarith : 0 ≤ -p*S + r*C)]
      rcases lt_or_ge (m*S) C with thin | wide
      · rw [hat_low thin.le] at flat
        rw [abs_of_nonpos (by linarith : m*S-C ≤ 0)] at east
        exact cone (sub_pos.mpr thin) (sub_nonneg.mpr far) (sub_nonneg.mpr above) flat east (by ring) (by linear_combination (-(p-m*r)/2)*unit)
      · have posS : 0 < S := by nlinarith
        have eq : p = m*r := by
          refine le_antisymm (le_of_mul_le_mul_right ?_ posS) far
          nlinarith [mul_le_mul_of_nonneg_left wide up]
        have flatten : r*(m*S-C) = 0 := le_antisymm (by rw [eq] at above; nlinarith) (mul_nonneg up (by linarith))
        rw [abs_of_nonneg (by linarith : 0 ≤ m*S-C)] at east
        subst eq
        exact cone one_pos up le_rfl east on.high (by ring) (by linear_combination flatten)
  · rcases le_total r p with low | high
    · -- between (m, 1) and (1, 1)
      have value := hat_east (A₁ := A₁) (A := A) (B := B) hm low far
      rcases le_total (m*S) C with thin | wide
      · rw [abs_of_nonneg (by nlinarith [mul_le_mul_of_nonneg_left thin up, mul_le_mul_of_nonneg_right far zero] : 0 ≤ -p*S + r*C)]
        rw [abs_of_nonpos (by linarith : m*S-C ≤ 0)] at east
        exact cone posm (sub_nonneg.mpr low) (sub_nonneg.mpr far) east diag (by linear_combination value) (by ring)
      · have value' := hat_east (A₁ := A₁) (A := A) (B := B) hm less wide
        rcases le_total (r*C) (p*S) with below | above
        · rw [abs_of_nonpos (by linarith : -p*S + r*C ≤ 0)]
          rw [abs_of_nonneg (by linarith : 0 ≤ m*S-C)] at east
          rcases wide.eq_or_lt with same | strict
          · have eq : p = m*r := by
              have posS : 0 < S := by nlinarith
              refine le_antisymm far (le_of_mul_le_mul_right ?_ posS)
              rw [same] at below; linarith
            subst eq
            refine cone one_pos up le_rfl east on.high ?_ (by ring)
            have full : hat m A₁ A B (m*r) r = A*r := hat_low le_rfl
            rw [full]; ring
          · exact cone (mul_pos posm (sub_pos.mpr strict)) (mul_nonneg posm.le (sub_nonneg.mpr below)) (mul_nonneg posm.le (sub_nonneg.mpr far)) east flat
              (by linear_combination (m*S-C)*value - (m*r-p)*value') (by linear_combination (-(m-1)*(m*r-p)/2)*unit)
        · rw [abs_of_nonneg (by linarith : 0 ≤ -p*S + r*C)]
          rcases less.eq_or_lt with same | strict
          · have eq : p = r := by subst same; nlinarith
            subst eq
            have full : hat m A₁ A B p p = A₁*p := by
              refine mul_left_cancel₀ posm.ne' ?_
              rw [value]; ring
            rw [full]
            subst same
            exact cone one_pos up le_rfl diag on.high (by ring) (by ring)
          · exact cone (mul_pos posm (sub_pos.mpr strict)) (mul_nonneg posm.le (sub_nonneg.mpr low)) (mul_nonneg posm.le (sub_nonneg.mpr above)) flat diag
              (by linear_combination (C-S)*value - (p-r)*value') (by linear_combination (-(m-1)*(p-r)/2)*unit)
    · -- above the diagonal
      rw [abs_of_nonneg (by nlinarith [mul_le_mul_of_nonneg_left less hp, mul_le_mul_of_nonneg_right high posC.le] : 0 ≤ -p*S + r*C)]
      rcases le_total r (m*p) with near | steep
      · have value := hat_north (A₁ := A₁) (A := A) (B := B) hm high near up
        exact cone posm (sub_nonneg.mpr near) (sub_nonneg.mpr high) diag on.north (by linear_combination value) (by ring)
      · rw [hat_high hm steep hp]
        have high : |-w| ≤ (C+S)/2 := by rw [abs_neg]; exact on.high
        exact cone one_pos hp (sub_nonneg.mpr steep) on.north high (by ring) (by ring)

/-- The left part of the upper half plane, `p = -q` (the proof of `OnRay.left`). -/
theorem OnLeft.near (on : OnLeft C S m A₁ A B u w) (hm : 1 < m) (unit : C^2 + S^2 = 1) (zero : 0 ≤ S) (less : S ≤ C) {q r : ℝ} (hq : 0 ≤ q) (up : 0 ≤ r) :
    |-(u*q) - w*r + hat m A₁ A B q r| ≤ (|r*S - q*C| + (q*S + r*C))/2 := by
  have posC : 0 < C := by nlinarith
  have posm : 0 < m-1 := by linarith
  have diag := on.diag
  have side : |-u| ≤ (C+S)/2 := by rw [abs_neg]; exact on.side
  have high : |-w| ≤ (C+S)/2 := by rw [abs_neg]; exact on.high
  have south := on.south
  have steep := on.steep
  rcases le_total (m*r) q with far | far
  · -- between (-m, 1) and (-1, 0)
    rw [hat_low far, abs_of_nonpos (by nlinarith [mul_le_mul_of_nonneg_left less up, mul_le_mul_of_nonneg_right far posC.le, mul_nonneg up posC.le] : r*S - q*C ≤ 0)]
    exact cone one_pos up (sub_nonneg.mpr far) on.west side (by ring) (by ring)
  · rcases le_total r q with low | tall
    · have value := hat_east (A₁ := A₁) (A := A) (B := B) hm low far
      rw [abs_of_nonpos (by nlinarith [mul_le_mul_of_nonneg_left less up, mul_le_mul_of_nonneg_right low posC.le] : r*S - q*C ≤ 0)]
      exact cone posm (sub_nonneg.mpr low) (sub_nonneg.mpr far) on.west diag (by linear_combination value) (by ring)
    · rcases le_total r (m*q) with near | top
      · -- between (-1, 1) and (-1, m)
        have value := hat_north (A₁ := A₁) (A := A) (B := B) hm tall near up
        rcases le_total (m*S) C with thin | wide
        · rw [abs_of_nonpos (by nlinarith [mul_le_mul_of_nonneg_left thin hq, mul_le_mul_of_nonneg_right near zero] : r*S - q*C ≤ 0)]
          rw [abs_of_nonpos (by linarith : m*S-C ≤ 0)] at south
          exact cone posm (sub_nonneg.mpr near) (sub_nonneg.mpr tall) diag south (by linear_combination value) (by ring)
        · have value' := hat_north (A₁ := A₁) (A := A) (B := B) hm less wide posC.le
          rcases le_total (r*S) (q*C) with outer | inner
          · rw [abs_of_nonpos (by linarith : r*S - q*C ≤ 0)]
            rcases less.eq_or_lt with same | strict
            · have eq : q = r := by subst same; nlinarith
              subst eq
              have full : hat m A₁ A B q q = A₁*q := by
                refine mul_left_cancel₀ posm.ne' ?_
                rw [value]; ring
              rw [full]
              subst same
              exact cone one_pos up le_rfl diag on.high (by ring) (by ring)
            · exact cone (mul_pos posm (sub_pos.mpr strict)) (mul_nonneg posm.le (sub_nonneg.mpr tall)) (mul_nonneg posm.le (sub_nonneg.mpr outer)) steep diag
                (by linear_combination (C-S)*value - (r-q)*value') (by linear_combination (-(m-1)*(r-q)/2)*unit)
          · rw [abs_of_nonneg (by linarith : 0 ≤ r*S - q*C)]
            rw [abs_of_nonneg (by linarith : 0 ≤ m*S-C)] at south
            rcases wide.eq_or_lt with same | strict
            · have eq : r = m*q := by
                have posS : 0 < S := by nlinarith
                refine le_antisymm near (le_of_mul_le_mul_right ?_ posS)
                rw [same] at inner; linarith
              subst eq
              have full : hat m A₁ A B q (m*q) = B*q := hat_high hm le_rfl hq
              rw [full]
              exact cone one_pos hq le_rfl south on.high (by ring) (by ring)
            · exact cone (mul_pos posm (sub_pos.mpr strict)) (mul_nonneg posm.le (sub_nonneg.mpr near)) (mul_nonneg posm.le (sub_nonneg.mpr inner)) steep south
                (by linear_combination (m*S-C)*value - (m*q-r)*value') (by linear_combination (-(m-1)*(m*q-r)/2)*unit)
      · -- between (-1, m) and (0, 1)
        rw [hat_high hm top hq]
        rcases le_total C (m*S) with wide | thin
        · rw [abs_of_nonneg (by nlinarith [mul_le_mul_of_nonneg_left wide hq, mul_le_mul_of_nonneg_right top zero] : 0 ≤ r*S - q*C)]
          rw [abs_of_nonneg (by linarith : 0 ≤ m*S-C)] at south
          exact cone one_pos hq (sub_nonneg.mpr top) south high (by ring) (by ring)
        · rw [hat_high hm thin zero] at steep
          rcases le_total (r*S) (q*C) with outer | inner
          · rw [abs_of_nonpos (by linarith : r*S - q*C ≤ 0)]
            rw [abs_of_nonpos (by linarith : m*S-C ≤ 0)] at south
            rcases thin.eq_or_lt with same | strict
            · have posS : 0 < S := by nlinarith
              have eq : r = m*q := by
                refine le_antisymm (le_of_mul_le_mul_right ?_ posS) top
                rw [← same] at outer; linarith
              subst eq
              exact cone one_pos hq le_rfl south on.high (by ring) (by ring)
            · exact cone (sub_pos.mpr strict) (sub_nonneg.mpr outer) (sub_nonneg.mpr top) south steep (by ring) (by linear_combination (-(r-m*q)/2)*unit)
          · rw [abs_of_nonneg (by linarith : 0 ≤ r*S - q*C)]
            rcases zero.eq_or_lt with same | strict
            · have eq : q = 0 := by subst same; nlinarith
              subst eq; subst same
              exact cone one_pos up le_rfl high on.side (by ring) (by ring)
            · exact cone strict hq (sub_nonneg.mpr inner) steep high (by ring) (by linear_combination (-q/2)*unit)

/-- The shift function for every direction: `(A₁, A, B)` on the first quadrant, `(A₁', A', B')` on the second, odd. -/
noncomputable def bend4 (m A₁ A B A₁' A' B' a b : ℝ) : ℝ :=
  if 0 ≤ b then (if 0 ≤ a then hat m A₁ A B |a| |b| else hat m A₁' A' B' |a| |b|)
  else -(if a ≤ 0 then hat m A₁ A B |a| |b| else hat m A₁' A' B' |a| |b|)

/-- All tests of a row with two functions. -/
structure OnBoth (C S m A₁ A B A₁' A' B' u w : ℝ) : Prop where
  right : OnRight C S m A₁ A B u w
  left  : OnLeft C S m A₁' A' B' u w

/-- **The tests are enough for every direction.** -/
theorem OnBoth.near (on : OnBoth C S m A₁ A B A₁' A' B' u w) (hm : 1 < m) (unit : C^2 + S^2 = 1) (zero : 0 ≤ S) (less : S ≤ C) (p r : ℝ) :
    |u*p - w*r + bend4 m A₁ A B A₁' A' B' p r| ≤ (|p*C + r*S| + |-p*S + r*C|)/2 := by
  have posC : 0 < C := by nlinarith
  have plus {p r : ℝ} (hp : 0 ≤ p) (up : 0 ≤ r) : |u*p - w*r + hat m A₁ A B |p| r| ≤ (|p*C + r*S| + |-p*S + r*C|)/2 := by
    have one := on.right.near hm unit zero less hp up
    rw [abs_of_nonneg hp, abs_of_nonneg (add_nonneg (mul_nonneg hp posC.le) (mul_nonneg up zero))]
    exact one
  have minus {p r : ℝ} (hp : p ≤ 0) (up : 0 ≤ r) : |u*p - w*r + hat m A₁' A' B' |p| r| ≤ (|p*C + r*S| + |-p*S + r*C|)/2 := by
    have back : 0 ≤ -p := by linarith
    have one := on.left.near hm unit zero less back up
    rw [abs_of_nonpos hp, abs_of_nonneg (by nlinarith [mul_nonneg back zero, mul_nonneg up posC.le] : 0 ≤ -p*S + r*C)]
    rw [show u*p - w*r = -(u*-p) - w*r by ring, show p*C + r*S = r*S - -p*C by ring]
    exact one
  have flip {p r : ℝ} {z : ℝ} (one : |u*-p - w*-r + z| ≤ (|-p*C + -r*S| + |- -p*S + -r*C|)/2) : |u*p - w*r + -z| ≤ (|p*C + r*S| + |-p*S + r*C|)/2 := by
    have left : u*p - w*r + -z = -(u*-p - w*-r + z) := by ring
    have first : p*C + r*S = -(-p*C + -r*S) := by ring
    have second : -p*S + r*C = -(- -p*S + -r*C) := by ring
    rw [left, first, second, abs_neg, abs_neg, abs_neg]
    exact one
  unfold bend4
  split_ifs with up side side
  · rw [abs_of_nonneg up]
    exact plus side up
  · rw [abs_of_nonneg up]
    exact minus (by linarith) up
  · have low : 0 ≤ -r := by linarith
    have one := plus (p := -p) (by linarith) low
    rw [abs_neg] at one
    rw [abs_of_nonpos (by linarith : r ≤ 0)]
    exact flip one
  · have low : 0 ≤ -r := by linarith
    have one := minus (p := -p) (by linarith) low
    rw [abs_neg] at one
    rw [abs_of_nonpos (by linarith : r ≤ 0)]
    exact flip one

/-- The element `X` of the row at the height `h` with the values `(A₁, A, B)` on the first quadrant and `(A₁', A', B')` on the second. -/
noncomputable def two (h m A₁ A B A₁' A' B' X : ℝ) : Plane → ℝ := fun v => X * v 0 + h * v 1 + bend4 m A₁ A B A₁' A' B' (v 0) (v 1)

/-- Its image under the quarter turn: the column at the place `h`, counted from above. -/
noncomputable def twoColumn (h m A₁ A B A₁' A' B' Y : ℝ) : Plane → ℝ := fun v => h * v 0 + Y * v 1 + bend4 m A₁ A B A₁' A' B' (-v 1) (v 0)

/-- **What a tile turned by an angle with `0 ≤ sin ≤ cos` claims on such a row.** -/
theorem claims_two {tile : USq} {h X : ℝ} (hm : 1 < m) (zero : 0 ≤ Real.sin tile.angle) (less : Real.sin tile.angle ≤ Real.cos tile.angle)
    (on : OnBoth (Real.cos tile.angle) (Real.sin tile.angle) m A₁ A B A₁' A' B' (X - tile.x) (tile.y - h)) : Claims tile (two h m A₁ A B A₁' A' B' X) := by
  refine claims_of_half fun v => ?_
  have near := on.near hm (by linear_combination Real.sin_sq_add_cos_sq tile.angle) zero less (v 0) (v 1)
  have same : two h m A₁ A B A₁' A' B' X v - (tile.x * v 0 + tile.y * v 1) = (X - tile.x) * v 0 - (tile.y - h) * v 1 + bend4 m A₁ A B A₁' A' B' (v 0) (v 1) := by unfold two; ring
  rw [same]
  exact near

/-- **The same for the column**: the place on the column counts with the other sign. -/
theorem claims_two_column {tile : USq} {h Y : ℝ} (hm : 1 < m) (zero : 0 ≤ Real.sin tile.angle) (less : Real.sin tile.angle ≤ Real.cos tile.angle)
    (on : OnBoth (Real.cos tile.angle) (Real.sin tile.angle) m A₁ A B A₁' A' B' (tile.y - Y) (tile.x - h)) : Claims tile (twoColumn h m A₁ A B A₁' A' B' Y) := by
  refine claims_of_half fun v => ?_
  have near := on.near hm (by linear_combination Real.sin_sq_add_cos_sq tile.angle) zero less (-v 1) (v 0)
  have same : twoColumn h m A₁ A B A₁' A' B' Y v - (tile.x * v 0 + tile.y * v 1) = (tile.y - Y) * -v 1 - (tile.x - h) * v 0 + bend4 m A₁ A B A₁' A' B' (-v 1) (v 0) := by unfold twoColumn; ring
  have first : -v 1 * Real.cos tile.angle + v 0 * Real.sin tile.angle = -(-v 0 * Real.sin tile.angle + v 1 * Real.cos tile.angle) := by ring
  have second : - -v 1 * Real.sin tile.angle + v 0 * Real.cos tile.angle = v 0 * Real.cos tile.angle + v 1 * Real.sin tile.angle := by ring
  rw [first, second, abs_neg, add_comm |_| |_|] at near
  rw [same]
  exact near

/-- A row with one function is the case of equal values. -/
theorem OnRay.both (on : OnRay C S m A₁ A B u w) : OnBoth C S m A₁ A B A₁ A B u w where
  right := ⟨on.side, on.high, by rw [show u - w + A₁ = u - (w-A₁) by ring]; exact (abs_sub _ _).trans on.diag, on.east, on.north, on.flat⟩
  left := ⟨on.side, on.high, by rw [show -u - w + A₁ = -(u + (w-A₁)) by ring, abs_neg]; exact (abs_add_le _ _).trans on.diag, on.west, on.south, on.steep⟩

#print axioms OnBoth.near
#print axioms claims_two
#print axioms claims_two_column

end SqPack.O1
