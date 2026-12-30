import SqPack.O1.SelectorReach
import SqPack.O1.SelectorRay
import SqPack.O1.SelectorSown

/-!
# The reach of a row with a second ray: eight sides

A row whose shift function bends once has four sides (`Reach` of `SelectorReach`).  With the rays `(m, 1)`, `(1, 1)`, `(1, m)` (`OnRay` of `SelectorRay`) there are eight.  All lengths are in
ticks (`P` ticks a side, `2 h = P`), `σ = tan (angle)` with `0 ≤ σ ≤ 1`, `κ = √(1 + σ²)`, `o` = how far the centre stands above the row, `A`, `A₁`, `B` = the values of the shift function at
`(m, 1)`, `(1, 1)`, `(1, m)`.

* `Reach2`, `reach_ray`, `reach_ray_column` : between two reaches the tile claims every element of the row (of the column);
* `zone_low`, `zone_high`                   : on `m σ ≤ 1` and on `1 ≤ m σ` the shift function along the two edge normals is affine in `σ`;
* `reach2_of`                               : lower bounds of the eight sides that whole numbers can carry;
* `chord_shade`                             : each new bound lies above its chord, so that the corners of a box are enough;
* `Sown.ofRays`, `Sown.ofRays_square`       : the table of such rows, unchanged by a mirror and a quarter turn.

Nothing is assumed.
-/

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1

/-! ### The shift function: sign, scale, mirror -/

theorem hat_neg (m A₁ A B p r : ℝ) : hat m (-A₁) (-A) (-B) p r = -hat m A₁ A B p r := by
  unfold hat; split_ifs <;> ring

theorem hat_div (m A₁ A B p r P : ℝ) : hat m (A₁/P) (A/P) (B/P) p r = hat m A₁ A B p r / P := by
  unfold hat; split_ifs <;> ring

theorem hat_scale {c : ℝ} (hc : 0 < c) (m A₁ A B p r : ℝ) : hat m A₁ A B (c*p) (c*r) = c * hat m A₁ A B p r := by
  have move {x y : ℝ} : c*x ≤ c*y ↔ x ≤ y := ⟨fun le => le_of_mul_le_mul_left le hc, fun le => mul_le_mul_of_nonneg_left le hc.le⟩
  have one : m*(c*r) ≤ c*p ↔ m*r ≤ p := by rw [show m*(c*r) = c*(m*r) by ring]; exact move
  have two : c*r ≤ c*p ↔ r ≤ p := move
  have three : c*r ≤ m*(c*p) ↔ r ≤ m*p := by rw [show m*(c*p) = c*(m*p) by ring]; exact move
  unfold hat
  simp only [one, two, three]
  split_ifs <;> ring

theorem bend2_left (m A₁ A B a b : ℝ) : bend2 m A₁ A B (-a) b = bend2 m A₁ A B a b := by unfold bend2; rw [abs_neg]

theorem bend2_mirror (m A₁ A B a b : ℝ) : bend2 m (-A₁) (-A) (-B) a (-b) = bend2 m A₁ A B a b := by
  unfold bend2
  rw [abs_neg, hat_neg]
  rcases lt_trichotomy b 0 with neg | zero | pos
  · rw [if_pos (by linarith), if_neg (by linarith)]
  · subst zero
    have none : hat m A₁ A B |a| |0| = 0 := by rw [abs_zero, hat_low (by rw [mul_zero]; exact abs_nonneg a), mul_zero]
    simp only [neg_zero, le_refl, if_true, none]
  · rw [if_neg (by linarith), if_pos pos.le, neg_neg]

/-! ### Tables of such rows -/

/-- The table whose row `j` is `ray (at j) m (A₁ j) (A j) (B j)` and whose column `i` is the same row turned. -/
noncomputable def Sown.ofRays (P k one n : ℕ) (m : ℝ) (at_ A₁ A B : ℕ → ℝ) (h : ℕ → ℕ → ℕ) : Sown where
  P := P
  w := k
  B := k
  one := one
  m := n
  n := n
  col := fun i => rayColumn (at_ i) m (A₁ i) (A i) (B i)
  row := fun i => ray (at_ i) m (A₁ i) (A i) (B i)
  v := h
  h := h

/-- **A table of rows with a second ray is a square table** as soon as the row `ρ i` stands at `k - at i` with the opposite shifts and the masses are symmetric. -/
theorem Sown.ofRays_square {P k one n : ℕ} {m : ℝ} {at_ A₁ A B : ℕ → ℝ} {h : ℕ → ℕ → ℕ} {ρ : ℕ → ℕ} (back : ∀ i < n, ρ i < n ∧ ρ (ρ i) = i)
    (far : ∀ i < n, at_ (ρ i) = k - at_ i ∧ A₁ (ρ i) = -A₁ i ∧ A (ρ i) = -A i ∧ B (ρ i) = -B i)
    (twin : ∀ i < n, ∀ t < P*k, h (ρ i) t = h i t) (even : ∀ i < n, ∀ t < P*k, h i (P*k-1-t) = h i t) : (Sown.ofRays P k one n m at_ A₁ A B h).Square k ρ where
  w := rfl
  B := rfl
  lines := rfl
  flipCol := by
    intro i less z v
    obtain ⟨e0, e1, e2, e3⟩ := far i less
    show at_ i * v 0 + z * v 1 + bend2 m (A₁ i) (A i) (B i) (v 1) (v 0) = at_ (ρ i) * -v 0 + z * v 1 + bend2 m (A₁ (ρ i)) (A (ρ i)) (B (ρ i)) (v 1) (-v 0) + k * v 0
    rw [e0, e1, e2, e3, bend2_mirror]; ring
  flipRow := by
    intro i _ z v
    show z * v 0 + at_ i * v 1 + bend2 m (A₁ i) (A i) (B i) (v 0) (v 1) = (k - z) * -v 0 + at_ i * v 1 + bend2 m (A₁ i) (A i) (B i) (-v 0) (v 1) + k * v 0
    rw [bend2_left]; ring
  turnCol := by
    intro i _ z v
    show at_ i * v 0 + z * v 1 + bend2 m (A₁ i) (A i) (B i) (v 1) (v 0) = (k - z) * -v 1 + at_ i * v 0 + bend2 m (A₁ i) (A i) (B i) (-v 1) (v 0) + k * v 1
    rw [bend2_left]; ring
  turnRow := by
    intro i less z v
    obtain ⟨e0, e1, e2, e3⟩ := far i less
    show z * v 0 + at_ i * v 1 + bend2 m (A₁ i) (A i) (B i) (v 0) (v 1) = at_ (ρ i) * -v 1 + z * v 0 + bend2 m (A₁ (ρ i)) (A (ρ i)) (B (ρ i)) (v 0) (-v 1) + k * v 1
    rw [e0, e1, e2, e3, bend2_mirror]; ring
  both := fun _ _ _ _ => rfl
  back := back
  twin := twin
  even := even

end SqPack.O1

namespace SqPack.O1.Tangent

/-! ### What a tile claims -/

/-- `r` ticks from the foot of the centre the tile still claims the row: the two edge normals, the axis, the diagonal, the four directions of the ray `m`. -/
structure Reach2 (h κ σ m o A₁ A B r : ℝ) : Prop where
  flat : r ≤ h*κ + o*σ - hat m A₁ A B 1 σ
  steep : r*σ ≤ h*κ - o + hat m A₁ A B σ 1
  side : r*κ ≤ h*(1+σ)
  diag : (r+|o-A₁|)*κ ≤ 2*h
  east : (m*r-(o-A))*κ ≤ h*(m+σ+|m*σ-1|)
  west : (m*r+(o-A))*κ ≤ h*(m+1+(m-1)*σ)
  north : (r-m*o+B)*κ ≤ h*(m+1+(m-1)*σ)
  south : (r+m*o-B)*κ ≤ h*(m+σ+|m*σ-1|)

theorem onRay_of_reach {C S κ σ h P m o A₁ A B r r' U : ℝ} (hP : 0 < P) (half : 2*h = P) (hm : 0 ≤ m) (hσ : 0 ≤ σ) (pos : 0 < C) (hc : κ*C = 1) (hs : S = σ*C)
    (met : |o| * κ ≤ h*(1+σ)) (right : Reach2 h κ σ m o A₁ A B r) (left : Reach2 h κ σ m (-o) (-A₁) (-A) (-B) r') (low : -r' ≤ U) (high : U ≤ r) :
    OnRay C S m (A₁/P) (A/P) (B/P) (U/P) (o/P) := by
  have pull : ∀ {x y : ℝ}, x*κ ≤ y → x ≤ y*C := by
    intro x y le
    have one := mul_le_mul_of_nonneg_right le pos.le
    rwa [mul_assoc, hc, mul_one] at one
  have push : ∀ {x y : ℝ}, x ≤ y*κ → x*C ≤ y := by
    intro x y le
    have one := mul_le_mul_of_nonneg_right le pos.le
    rwa [mul_assoc, hc, mul_one] at one
  have wide : (C+S)/2*P = h*(1+σ)*C := by rw [hs, ← half]; ring
  have corner : |m*S-C| = |m*σ-1| * C := by rw [hs, show m*(σ*C)-C = (m*σ-1)*C by ring, abs_mul, abs_of_pos pos]
  have outer : (m*C+S+|m*S-C|)/2*P = h*(m+σ+|m*σ-1|)*C := by rw [corner, hs, ← half]; ring
  have inner : ((m+1)*C+(m-1)*S)/2*P = h*(m+1+(m-1)*σ)*C := by rw [hs, ← half]; ring
  have turn : |-o - -A₁| = |o-A₁| := by rw [show -o - -A₁ = -(o-A₁) by ring, abs_neg]
  have more : m*U ≤ m*r := mul_le_mul_of_nonneg_left high hm
  have less : m*(-U) ≤ m*r' := mul_le_mul_of_nonneg_left (by linarith) hm
  have along : hat m (A₁/P) (A/P) (B/P) C S = C * hat m A₁ A B 1 σ / P := by
    rw [hat_div, show hat m A₁ A B C S = hat m A₁ A B (C*1) (C*σ) by rw [mul_one, hs, mul_comm σ C], hat_scale pos]
  have across : hat m (A₁/P) (A/P) (B/P) S C = C * hat m A₁ A B σ 1 / P := by
    rw [hat_div, show hat m A₁ A B S C = hat m A₁ A B (C*σ) (C*1) by rw [mul_one, hs, mul_comm σ C], hat_scale pos]
  have flat' := left.flat
  have steep' := left.steep
  rw [hat_neg] at flat' steep'
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · rw [abs_div, abs_of_pos hP, div_le_iff₀ hP, wide]
    have one := pull right.side
    have two := pull left.side
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  · rw [abs_div, abs_of_pos hP, div_le_iff₀ hP, wide]
    exact pull met
  · rw [← sub_div, abs_div, abs_div, abs_of_pos hP, ← add_div, div_le_iff₀ hP]
    have one := pull right.diag
    have two := pull left.diag
    rw [turn] at two
    have full : C*P = 2*h*C := by rw [half]; ring
    rw [full]
    have three : |U| ≤ 2*h*C - |o-A₁| := abs_le.mpr ⟨by linarith, by linarith⟩
    linarith
  · rw [show m*(U/P) - o/P + A/P = (m*U-(o-A))/P by ring, abs_div, abs_of_pos hP, div_le_iff₀ hP, outer]
    have one := pull right.east
    have two := pull left.east
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  · rw [show -(m*(U/P)) - o/P + A/P = -(m*U+(o-A))/P by ring, abs_div, abs_of_pos hP, div_le_iff₀ hP, inner, abs_neg]
    have one := pull right.west
    have two := pull left.west
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  · rw [show U/P - m*(o/P) + B/P = (U-m*o+B)/P by ring, abs_div, abs_of_pos hP, div_le_iff₀ hP, inner]
    have one := pull right.north
    have two := pull left.north
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  · rw [show -(U/P) - m*(o/P) + B/P = -(U+m*o-B)/P by ring, abs_div, abs_of_pos hP, div_le_iff₀ hP, outer, abs_neg]
    have one := pull right.south
    have two := pull left.south
    exact abs_le.mpr ⟨by linarith, by linarith⟩
  · rw [along, show U/P*C - o/P*S + C * hat m A₁ A B 1 σ / P = (U-o*σ+hat m A₁ A B 1 σ)*C/P by rw [hs]; ring, abs_div, abs_of_pos hP, div_le_iff₀ hP,
      show (1:ℝ)/2*P = h by linarith]
    have one := push (x := U-o*σ+hat m A₁ A B 1 σ) (y := h) (by linarith [right.flat])
    have two := push (x := -(U-o*σ+hat m A₁ A B 1 σ)) (y := h) (by linarith)
    exact abs_le.mpr ⟨by linarith, one⟩
  · rw [across, show -(U/P*S) - o/P*C + C * hat m A₁ A B σ 1 / P = -((U*σ+o-hat m A₁ A B σ 1)*C)/P by rw [hs]; ring, abs_div, abs_of_pos hP, div_le_iff₀ hP,
      show (1:ℝ)/2*P = h by linarith, abs_neg]
    have rise := mul_le_mul_of_nonneg_right high hσ
    have fall := mul_le_mul_of_nonneg_right (show -U ≤ r' by linarith) hσ
    have one := push (x := U*σ+o-hat m A₁ A B σ 1) (y := h) (by linarith [right.steep])
    have two := push (x := -(U*σ+o-hat m A₁ A B σ 1)) (y := h) (by linarith)
    exact abs_le.mpr ⟨by linarith, one⟩

section tiles

variable {tile : USq} {σ κ P h X Y : ℝ}

/-- **The elements of a row with a second ray between two reaches are claimed.** -/
theorem reach_ray (hP : 0 < P) (half : 2*h = P) (hσ : 0 ≤ σ) (hσ1 : σ ≤ 1) (pos : 0 < Real.cos tile.angle) (hc : κ * Real.cos tile.angle = 1)
    (hs : Real.sin tile.angle = σ * Real.cos tile.angle) (hX : X = P*tile.x) (hY : Y = P*tile.y) {m n A₁ A B r r' z : ℝ} (hm : 1 < m)
    (met : |Y-n| * κ ≤ h*(1+σ)) (right : Reach2 h κ σ m (Y-n) A₁ A B r) (left : Reach2 h κ σ m (n-Y) (-A₁) (-A) (-B) r') (low : X - r' ≤ z) (high : z ≤ X + r) :
    Claims tile (ray (n/P) m (A₁/P) (A/P) (B/P) (z/P)) := by
  have zero : 0 ≤ Real.sin tile.angle := by rw [hs]; exact mul_nonneg hσ pos.le
  have less : Real.sin tile.angle ≤ Real.cos tile.angle := by
    rw [hs]
    have one := mul_le_mul_of_nonneg_right hσ1 pos.le
    linarith
  refine claims_ray hm zero less ?_
  have on := onRay_of_reach (U := z-X) hP half (by linarith) hσ pos hc hs met right (by rwa [neg_sub]) (by linarith) (by linarith)
  have first : z/P - tile.x = (z-X)/P := by rw [hX, sub_div, mul_div_cancel_left₀ _ hP.ne']
  have second : tile.y - n/P = (Y-n)/P := by rw [hY, sub_div, mul_div_cancel_left₀ _ hP.ne']
  rw [first, second]
  exact on

/-- **The same for a column**; here the first reach goes down. -/
theorem reach_ray_column (hP : 0 < P) (half : 2*h = P) (hσ : 0 ≤ σ) (hσ1 : σ ≤ 1) (pos : 0 < Real.cos tile.angle) (hc : κ * Real.cos tile.angle = 1)
    (hs : Real.sin tile.angle = σ * Real.cos tile.angle) (hX : X = P*tile.x) (hY : Y = P*tile.y) {m n A₁ A B r r' z : ℝ} (hm : 1 < m)
    (met : |X-n| * κ ≤ h*(1+σ)) (down : Reach2 h κ σ m (X-n) A₁ A B r) (up : Reach2 h κ σ m (n-X) (-A₁) (-A) (-B) r') (low : Y - r ≤ z) (high : z ≤ Y + r') :
    Claims tile (rayColumn (n/P) m (A₁/P) (A/P) (B/P) (z/P)) := by
  have zero : 0 ≤ Real.sin tile.angle := by rw [hs]; exact mul_nonneg hσ pos.le
  have less : Real.sin tile.angle ≤ Real.cos tile.angle := by
    rw [hs]
    have one := mul_le_mul_of_nonneg_right hσ1 pos.le
    linarith
  refine claims_ray_column hm zero less ?_
  have on := onRay_of_reach (U := Y-z) hP half (by linarith) hσ pos hc hs met down (by rwa [neg_sub]) (by linarith) (by linarith)
  have first : tile.y - z/P = (Y-z)/P := by rw [hY, sub_div, mul_div_cancel_left₀ _ hP.ne']
  have second : tile.x - n/P = (X-n)/P := by rw [hX, sub_div, mul_div_cancel_left₀ _ hP.ne']
  rw [first, second]
  exact on

end tiles

/-! ### Lower bounds of the eight sides -/

section bounds

variable {h κ σ c C S m o A₁ A B r F₀ F₁ Q₀ Q₁ a b : ℝ}

/-- Turns with `m σ ≤ 1`. -/
theorem zone_low (hm : 1 < m) (hσ : 0 ≤ σ) (low : m*σ ≤ 1) :
    hat m A₁ A B 1 σ = 0 + A*σ ∧ hat m A₁ A B σ 1 = 0 + B*σ ∧ m+σ+|m*σ-1| = (m+1) + (1-m)*σ := by
  refine ⟨by rw [hat_low low, zero_add], by rw [hat_high hm low hσ, zero_add], ?_⟩
  rw [abs_of_nonpos (by linarith)]; ring

/-- Turns with `1 ≤ m σ`. -/
theorem zone_high (hm : 1 < m) (hσ1 : σ ≤ 1) (high : 1 ≤ m*σ) : hat m A₁ A B 1 σ = (A-A₁)/(m-1) + (m*A₁-A)/(m-1)*σ ∧
    hat m A₁ A B σ 1 = (B-A₁)/(m-1) + (m*A₁-B)/(m-1)*σ ∧ m+σ+|m*σ-1| = (m-1) + (m+1)*σ := by
  have pos : m-1 ≠ 0 := by linarith
  refine ⟨?_, ?_, ?_⟩
  · refine mul_left_cancel₀ pos ?_
    rw [hat_east hm hσ1 high]; field_simp; ring
  · refine mul_left_cancel₀ pos ?_
    rw [hat_north hm hσ1 high zero_le_one]; field_simp; ring
  · rw [abs_of_nonneg (by linarith)]; ring

/-- A shadow `h g` against its lower bound. -/
theorem shade_of (hh : 0 ≤ h) (hκ : 0 ≤ κ) (hc : 0 ≤ c) (sq : κ^2 = 1+σ^2) {g x : ℝ} (hg : 0 ≤ g) (low : x ≤ h*g*(c*(3-c^2*(1+σ^2))/2)) : x*κ ≤ h*g := by
  have one := mul_le_mul_of_nonneg_right low hκ
  have two := mul_le_mul_of_nonneg_left (inv_root_low hκ hc) (mul_nonneg hh hg)
  rw [sq] at two
  linarith [show h*g*(c*(3-c^2*(1+σ^2))/2*κ) = h*g*(c*(3-c^2*(1+σ^2))/2)*κ by ring]

/-- **The eight lower bounds together** (`σ > 0`): on a zone where the shift function along the two edge normals is `F₀ + F₁ σ` and `Q₀ + Q₁ σ`. -/
theorem reach2_of (hh : 0 ≤ h) (hm : 1 ≤ m) (pos : 0 < σ) (hκ : 0 ≤ κ) (hc : 0 ≤ c) (sq : κ^2 = 1+σ^2) (tan : C + S*σ ≤ κ)
    (hF : hat m A₁ A B 1 σ = F₀ + F₁*σ) (hQ : hat m A₁ A B σ 1 = Q₀ + Q₁*σ) (hN : m+σ+|m*σ-1| = a + b*σ)
    (one : r ≤ h*C + (h*S+(o-F₁))*σ - F₀) (two : r ≤ h*S + (h*C-(o-Q₀))/σ + Q₁) (three : r ≤ h*(1+σ)*(c*(3-c^2*(1+σ^2))/2))
    (four : r ≤ h*(c*(3-c^2*(1+σ^2))) - |o-A₁|) (five : m*r ≤ h*(a+b*σ)*(c*(3-c^2*(1+σ^2))/2) + (o-A)) (six : m*r ≤ h*(m+1+(m-1)*σ)*(c*(3-c^2*(1+σ^2))/2) - (o-A))
    (seven : r ≤ h*(m+1+(m-1)*σ)*(c*(3-c^2*(1+σ^2))/2) + m*o - B) (eight : r ≤ h*(a+b*σ)*(c*(3-c^2*(1+σ^2))/2) - m*o + B) : Reach2 h κ σ m o A₁ A B r := by
  have out : 0 ≤ a+b*σ := by rw [← hN]; exact add_nonneg (by linarith) (abs_nonneg _)
  have inn : 0 ≤ m+1+(m-1)*σ := add_nonneg (by linarith) (mul_nonneg (by linarith) pos.le)
  refine ⟨?_, ?_, side_of hh pos.le hκ hc sq three, diag_of hh hκ hc sq four, ?_, shade_of hh hκ hc sq inn (by linarith), shade_of hh hκ hc sq inn (by linarith), ?_⟩
  · rw [hF]
    have big := mul_le_mul_of_nonneg_left tan hh
    linarith
  · rw [hQ]
    have big := steep_of (e := Q₁) (o := o-Q₀) hh pos tan two
    linarith
  · rw [hN]; exact shade_of hh hκ hc sq out (by linarith)
  · rw [hN]; exact shade_of hh hκ hc sq out (by linarith)

/-- The steep side need not be asked where the axis is stricter. -/
theorem steep_free2 (hh : 0 ≤ h) (hσ : 0 ≤ σ) (big : 1 ≤ κ) (side : r*κ ≤ h*(1+σ)) (hQ : hat m A₁ A B σ 1 = Q₀ + Q₁*σ) (room : (h*(1+σ)-Q₁)*σ ≤ h*κ - (o-Q₀)) :
    r*σ ≤ h*κ - o + hat m A₁ A B σ 1 := by
  have one := steep_free (e := Q₁) (o := o-Q₀) hh hσ big side room
  rw [hQ]
  linarith

end bounds

/-! ### The new sides lie above their chords -/

/-- **Every shadow bound lies above its chord** on turns `p .. q` with `0 ≤ a + 3 b s` at both ends: `a = b = 1` the axis, `a = 2, b = 0` the diagonal, `a = m + 1, b = m - 1` and
`a = m + 1, b = 1 - m` (for `m s ≤ 1`), `a = m - 1, b = m + 1` (for `1 ≤ m s`) the ray `m`. -/
theorem chord_shade {h c a b p q : ℝ} (hh : 0 ≤ h) (hc : 0 ≤ c) (hp : 0 ≤ a+3*b*p) (hq : 0 ≤ a+3*b*q) : Chord (fun s => h*(a+b*s)*(c*(3-c^2*(1+s^2))/2)) p q := by
  intro t low high
  have rest : 0 ≤ 1-t := by linarith
  have mean : 0 ≤ (2-t)*(a+3*b*p) + (1+t)*(a+3*b*q) := add_nonneg (mul_nonneg (by linarith) hp) (mul_nonneg (by linarith) hq)
  have big : 0 ≤ h*c^3/6 := by positivity
  have extra : 0 ≤ h*c^3/6 * (t*(1-t)*(p-q)^2*((2-t)*(a+3*b*p) + (1+t)*(a+3*b*q))) := mul_nonneg big (mul_nonneg (by positivity) mean)
  show (1-t) * (h*(a+b*p)*(c*(3-c^2*(1+p^2))/2)) + t * (h*(a+b*q)*(c*(3-c^2*(1+q^2))/2)) ≤ h*(a+b*((1-t)*p+t*q))*(c*(3-c^2*(1+((1-t)*p+t*q)^2))/2)
  linarith [show h*(a+b*((1-t)*p+t*q))*(c*(3-c^2*(1+((1-t)*p+t*q)^2))/2) = (1-t) * (h*(a+b*p)*(c*(3-c^2*(1+p^2))/2)) + t * (h*(a+b*q)*(c*(3-c^2*(1+q^2))/2))
    + h*c^3/6 * (t*(1-t)*(p-q)^2*((2-t)*(a+3*b*p) + (1+t)*(a+3*b*q))) by ring]

/-- The condition of `chord_shade` for the outer directions on turns with `m s ≤ 1`. -/
theorem outer_low {m s : ℝ} (hm : 1 < m) (low : m*s ≤ 1) : 0 ≤ (m+1) + 3*(1-m)*s := by
  have pos : 0 < m := by linarith
  have key : m*((m+1) + 3*(1-m)*s) = m*(m+1) - 3*(m-1)*(m*s) := by ring
  have less := mul_le_mul_of_nonneg_left low (show 0 ≤ 3*(m-1) by linarith)
  have good : 0 ≤ m*((m+1) + 3*(1-m)*s) := by rw [key]; nlinarith [sq_nonneg (m-1)]
  exact nonneg_of_mul_nonneg_right good pos

#print axioms reach_ray
#print axioms reach_ray_column
#print axioms reach2_of
#print axioms zone_high
#print axioms chord_shade
#print axioms SqPack.O1.Sown.ofRays_square

end SqPack.O1.Tangent
