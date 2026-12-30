import SqPack.O1.Selector

/-!
# Shifted rows with a second ray

`Selector` proves what a tile claims on a row whose shift function bends once, at the diagonal.  Here the shift function of a row bends at three rays: `(m, 1)`, `(1, 1)` and `(1, m)` with a
number `m > 1`; its values there are `A`, `A₁` and `B`, on the axes it is 0, between neighbouring rays it is linear.  The device is public (Joost de Winter; Hakan Karakus, "Seven deletions
from a square grid", 2.1, with the rays 1, 2 and 1, 2, 8); the proof is written for this file.

* `OnRay`                       : the nine tests of a tile with `0 ≤ sin ≤ cos` (axes, diagonals, the four directions of the ray `m`, the two edge normals);
* `OnRay.near`                  : they are enough for every direction;
* `claims_ray`, `claims_ray_column` : what a tile claims on such a row and on such a column;
* `OnRow.onRay`                 : a row with one bend is the case `A₁ = A = B`.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1

/-- The shift function in the quarter `0 ≤ p`, `0 ≤ r`: linear between `(1,0)`, `(m,1)`, `(1,1)`, `(1,m)`, `(0,1)` with the values `0, A, A₁, B, 0`. -/
noncomputable def hat (m A₁ A B p r : ℝ) : ℝ :=
  if m*r ≤ p then A*r
  else if r ≤ p then (A*(p-r) + A₁*(m*r-p))/(m-1)
  else if r ≤ m*p then (B*(r-p) + A₁*(m*p-r))/(m-1)
  else B*p

/-- The nine tests for a tile with cosine `C` and sine `S`, `0 ≤ S ≤ C`: `u` = place on the row minus centre, `w` = centre minus height. -/
structure OnRay (C S m A₁ A B u w : ℝ) : Prop where
  side  : |u| ≤ (C+S)/2
  high  : |w| ≤ (C+S)/2
  diag  : |u| + |w-A₁| ≤ C
  east  : |m*u - w + A| ≤ (m*C+S+|m*S-C|)/2
  west  : |-(m*u) - w + A| ≤ ((m+1)*C+(m-1)*S)/2
  north : |u - m*w + B| ≤ ((m+1)*C+(m-1)*S)/2
  south : |-u - m*w + B| ≤ (m*C+S+|m*S-C|)/2
  flat  : |u*C - w*S + hat m A₁ A B C S| ≤ 1/2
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

section quarter

variable {m A₁ A B p r : ℝ}

theorem hat_low (h : m*r ≤ p) : hat m A₁ A B p r = A*r := by unfold hat; split_ifs <;> first | rfl | contradiction

theorem hat_east (hm : 1 < m) (low : r ≤ p) (high : p ≤ m*r) : (m-1) * hat m A₁ A B p r = A*(p-r) + A₁*(m*r-p) := by
  have ne : m-1 ≠ 0 := by linarith
  unfold hat
  split_ifs with one
  · have same : p = m*r := le_antisymm high one
    rw [same]; ring
  · field_simp

theorem hat_north (hm : 1 < m) (low : p ≤ r) (high : r ≤ m*p) (zero : 0 ≤ r) : (m-1) * hat m A₁ A B p r = B*(r-p) + A₁*(m*p-r) := by
  have ne : m-1 ≠ 0 := by linarith
  unfold hat
  split_ifs with one two
  · have small : (m-1)*r ≤ 0 := by linarith
    have none : r = 0 := by nlinarith
    have none' : p = 0 := by nlinarith
    rw [none, none']; ring
  · have same : p = r := le_antisymm low two
    rw [same]; field_simp; ring
  · field_simp

theorem hat_high (hm : 1 < m) (h : m*p ≤ r) (zero : 0 ≤ p) : hat m A₁ A B p r = B*p := by
  have ne : m-1 ≠ 0 := by linarith
  have wide : p ≤ m*p := by nlinarith
  unfold hat
  split_ifs with one two three
  · have small : r ≤ p := by nlinarith
    have none : p = 0 := by nlinarith
    have none' : r = 0 := by nlinarith
    rw [none, none']; ring
  · have none : p = 0 := by nlinarith
    have none' : r = 0 := by nlinarith
    rw [none, none']; simp
  · have same : r = m*p := le_antisymm three h
    rw [same]; field_simp; ring
  · rfl

end quarter

variable {C S m A₁ A B u w : ℝ}

/-- The right part of the upper half plane. -/
theorem OnRay.right (on : OnRay C S m A₁ A B u w) (hm : 1 < m) (unit : C^2 + S^2 = 1) (zero : 0 ≤ S) (less : S ≤ C) {p r : ℝ} (hp : 0 ≤ p) (up : 0 ≤ r) :
    |u*p - w*r + hat m A₁ A B p r| ≤ (p*C + r*S + |-p*S + r*C|)/2 := by
  have posC : 0 < C := by nlinarith
  have posm : 0 < m-1 := by linarith
  have diag : |u - w + A₁| ≤ C := by
    rw [show u - w + A₁ = u - (w-A₁) by ring]
    exact (abs_sub _ _).trans on.diag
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

/-- The left part of the upper half plane, `p = -q`. -/
theorem OnRay.left (on : OnRay C S m A₁ A B u w) (hm : 1 < m) (unit : C^2 + S^2 = 1) (zero : 0 ≤ S) (less : S ≤ C) {q r : ℝ} (hq : 0 ≤ q) (up : 0 ≤ r) :
    |-(u*q) - w*r + hat m A₁ A B q r| ≤ (|r*S - q*C| + (q*S + r*C))/2 := by
  have posC : 0 < C := by nlinarith
  have posm : 0 < m-1 := by linarith
  have diag : |-u - w + A₁| ≤ C := by
    rw [show -u - w + A₁ = -(u + (w-A₁)) by ring, abs_neg]
    exact (abs_add_le _ _).trans on.diag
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

/-- The shift function for every direction: even in the first coordinate, odd in the second. -/
noncomputable def bend2 (m A₁ A B a b : ℝ) : ℝ := if 0 ≤ b then hat m A₁ A B |a| |b| else -hat m A₁ A B |a| |b|

/-- **The nine tests are enough for every direction.** -/
theorem OnRay.near (on : OnRay C S m A₁ A B u w) (hm : 1 < m) (unit : C^2 + S^2 = 1) (zero : 0 ≤ S) (less : S ≤ C) (p r : ℝ) :
    |u*p - w*r + bend2 m A₁ A B p r| ≤ (|p*C + r*S| + |-p*S + r*C|)/2 := by
  have posC : 0 < C := by nlinarith
  have half {p r : ℝ} (up : 0 ≤ r) : |u*p - w*r + hat m A₁ A B |p| r| ≤ (|p*C + r*S| + |-p*S + r*C|)/2 := by
    rcases le_total 0 p with plus | minus
    · have one := on.right hm unit zero less plus up
      rw [abs_of_nonneg plus, abs_of_nonneg (add_nonneg (mul_nonneg plus posC.le) (mul_nonneg up zero))]
      exact one
    · have back : 0 ≤ -p := by linarith
      have one := on.left hm unit zero less back up
      rw [abs_of_nonpos minus, abs_of_nonneg (by nlinarith [mul_nonneg back zero, mul_nonneg up posC.le] : 0 ≤ -p*S + r*C)]
      rw [show u*p - w*r = -(u*-p) - w*r by ring, show p*C + r*S = r*S - -p*C by ring]
      exact one
  unfold bend2
  split_ifs with up
  · rw [abs_of_nonneg up]
    exact half up
  · have low : 0 ≤ -r := by linarith
    have one := half (p := -p) low
    have size : |r| = -r := abs_of_nonpos (by linarith)
    rw [abs_neg] at one
    have left : u*p - w*r + -hat m A₁ A B |p| (-r) = -(u*-p - w*-r + hat m A₁ A B |p| (-r)) := by ring
    have first : p*C + r*S = -(-p*C + -r*S) := by ring
    have second : -p*S + r*C = -(- -p*S + -r*C) := by ring
    rw [size, left, first, second, abs_neg, abs_neg, abs_neg]
    exact one

/-- The element `X` of the row at the height `h` whose shift function has the values `A`, `A₁`, `B` at `(m, 1)`, `(1, 1)`, `(1, m)`. -/
noncomputable def ray (h m A₁ A B X : ℝ) : Plane → ℝ := fun v => X * v 0 + h * v 1 + bend2 m A₁ A B (v 0) (v 1)

/-- The element `Y` of the column at the place `h` with this shift function. -/
noncomputable def rayColumn (h m A₁ A B Y : ℝ) : Plane → ℝ := fun v => h * v 0 + Y * v 1 + bend2 m A₁ A B (v 1) (v 0)

/-- **What a tile turned by an angle with `0 ≤ sin ≤ cos` claims on such a row.** -/
theorem claims_ray {tile : USq} {h X : ℝ} (hm : 1 < m) (zero : 0 ≤ Real.sin tile.angle) (less : Real.sin tile.angle ≤ Real.cos tile.angle)
    (on : OnRay (Real.cos tile.angle) (Real.sin tile.angle) m A₁ A B (X - tile.x) (tile.y - h)) : Claims tile (ray h m A₁ A B X) := by
  refine claims_of_half fun v => ?_
  have near := on.near hm (by linear_combination Real.sin_sq_add_cos_sq tile.angle) zero less (v 0) (v 1)
  have same : ray h m A₁ A B X v - (tile.x * v 0 + tile.y * v 1) = (X - tile.x) * v 0 - (tile.y - h) * v 1 + bend2 m A₁ A B (v 0) (v 1) := by unfold ray; ring
  rw [same]
  exact near

/-- **The same for a column**: the place on the column counts with the other sign. -/
theorem claims_ray_column {tile : USq} {h Y : ℝ} (hm : 1 < m) (zero : 0 ≤ Real.sin tile.angle) (less : Real.sin tile.angle ≤ Real.cos tile.angle)
    (on : OnRay (Real.cos tile.angle) (Real.sin tile.angle) m A₁ A B (tile.y - Y) (tile.x - h)) : Claims tile (rayColumn h m A₁ A B Y) := by
  refine claims_of_half fun v => ?_
  have near := on.near hm (by linear_combination Real.sin_sq_add_cos_sq tile.angle) zero less (-v 1) (v 0)
  have same : rayColumn h m A₁ A B Y v - (tile.x * v 0 + tile.y * v 1) = (tile.y - Y) * -v 1 - (tile.x - h) * v 0 + bend2 m A₁ A B (-v 1) (v 0) := by
    unfold rayColumn bend2; rw [abs_neg]; ring
  have first : -v 1 * Real.cos tile.angle + v 0 * Real.sin tile.angle = -(-v 0 * Real.sin tile.angle + v 1 * Real.cos tile.angle) := by ring
  have second : - -v 1 * Real.sin tile.angle + v 0 * Real.cos tile.angle = v 0 * Real.cos tile.angle + v 1 * Real.sin tile.angle := by ring
  rw [first, second, abs_neg, add_comm |_| |_|] at near
  rw [same]
  exact near

#print axioms OnRay.near
#print axioms claims_ray
#print axioms claims_ray_column

end SqPack.O1
