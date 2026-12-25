import SqPack.O1.BothShorter
import SqPack.O1.FullColumn

/-!
# Covers by selectors

A *selector* gives a number to every direction of the plane; a tile *claims* it when in every direction that number lies in the tile's shadow.  A point is the special case
`v ↦ p · v`.  The device is public (Joost de Winter; Hakan Karakus, "Seven deletions from a square grid", 2.1); the page is `work/opus/r39/SELECTORS.md`.

* `Claims.apart`                  : two disjoint closed tiles never claim the same selector (Lemma 1);
* `not_rectPackable_of_selectors` : a measure on selectors that pays every tile at least 1 bounds the number of tiles (Lemma 2);
* `isOptimal_of_selectors`        : with total mass below `k² - d` it gives `s(k² - d) = k`;
* `IsRectCover.selectors`         : an ordinary cover is a cover by selectors;
* `claims_row`, `claims_column`   : what a tile claims on a shifted row and on a shifted column (Lemma 3, the direction that a cover needs).
-/

open MeasureTheory

set_option linter.style.longLine false
set_option linter.style.whitespace false
set_option linter.style.show false

namespace SqPack.O1

/-- What the point `p` shows in the direction `v`. -/
def show_ (p v : Plane) : ℝ := p 0 * v 0 + p 1 * v 1

/-- In every direction the number `q v` lies in the shadow of the tile. -/
def Claims (tile : USq) (q : Plane → ℝ) : Prop :=
  ∀ v : Plane, (∃ p ∈ tile.closedSet, show_ p v ≤ q v) ∧ ∃ p ∈ tile.closedSet, q v ≤ show_ p v

theorem claims_point {tile : USq} {p : Plane} (mem : p ∈ tile.closedSet) : Claims tile (show_ p) :=
  fun _ => ⟨⟨p, mem, le_rfl⟩, ⟨p, mem, le_rfl⟩⟩

theorem compact_tile (tile : USq) : IsCompact tile.closedSet := by
  have image : tile.closedSet = (fun z : ℝ × ℝ => (![tile.x + z.1 * Real.cos tile.angle - z.2 * Real.sin tile.angle, tile.y + z.1 * Real.sin tile.angle + z.2 * Real.cos tile.angle] : Plane)) '' (Set.Icc (-(1/2)) (1/2) ×ˢ Set.Icc (-(1/2)) (1/2)) := by
    ext p
    rw [USq.mem_closedSet_iff_exists]
    constructor
    · rintro ⟨a, b, ha, hb, first, second⟩
      refine ⟨(a, b), ⟨abs_le.mp ha, abs_le.mp hb⟩, ?_⟩
      ext axis
      fin_cases axis
      · exact first.symm
      · exact second.symm
    · rintro ⟨⟨a, b⟩, ⟨ha, hb⟩, rfl⟩
      exact ⟨a, b, abs_le.mpr ha, abs_le.mpr hb, rfl, rfl⟩
  rw [image]
  refine (isCompact_Icc.prod isCompact_Icc).image ?_
  refine continuous_pi fun axis => ?_
  fin_cases axis
  · show Continuous fun z : ℝ × ℝ => tile.x + z.1 * Real.cos tile.angle - z.2 * Real.sin tile.angle
    fun_prop
  · show Continuous fun z : ℝ × ℝ => tile.y + z.1 * Real.sin tile.angle + z.2 * Real.cos tile.angle
    fun_prop

/-- **Lemma 1.**  A separating direction decides. -/
theorem Claims.apart {one two : USq} {q : Plane → ℝ} (first : Claims one q) (second : Claims two q) : ¬ Disjoint one.closedSet two.closedSet := by
  intro apart
  obtain ⟨f, low, high, below, gap, above⟩ := geometric_hahn_banach_compact_closed (convex_closed one) (compact_tile one) (convex_closed two) (compact_tile two).isClosed apart
  have shape (p : Plane) : f p = show_ p ![f ![1, 0], f ![0, 1]] := by
    have split : p = p 0 • (![1, 0] : Plane) + p 1 • (![0, 1] : Plane) := by
      ext i; fin_cases i <;> simp
    have value : f p = f (p 0 • (![1, 0] : Plane) + p 1 • (![0, 1] : Plane)) := congrArg f split
    rw [value, map_add, map_smul, map_smul]
    rfl
  obtain ⟨-, p, inOne, up⟩ := first ![f ![1, 0], f ![0, 1]]
  obtain ⟨⟨r, inTwo, down⟩, -⟩ := second ![f ![1, 0], f ![0, 1]]
  have here := below p inOne
  have there := above r inTwo
  rw [shape] at here there
  linarith

/-- A measure on selectors that pays every closed unit square inside the rectangle at least 1. -/
def IsSelectorCover {Ω : Type*} [MeasurableSpace Ω] (side : Fin 2 → ℝ) (read : Ω → Plane → ℝ) (mass : Measure Ω) : Prop :=
  ∀ tile : USq, tile.closedSet ⊆ rect side → ∃ part : Set Ω, MeasurableSet part ∧ (∀ ω ∈ part, Claims tile (read ω)) ∧ 1 ≤ mass part

theorem IsRectCover.selectors {side : Fin 2 → ℝ} {mass : Measure Plane} (cover : IsRectCover side mass) : IsSelectorCover side show_ mass :=
  fun tile fit => ⟨tile.closedSet, measurable_tile tile, fun _ mem => claims_point mem, cover tile fit⟩

/-- **Lemma 2.** -/
theorem not_rectPackable_of_selectors {Ω : Type*} [MeasurableSpace Ω] {count : ℕ} {side : Fin 2 → ℝ} {A B : ℝ} {read : Ω → Plane → ℝ} {mass : Measure Ω}
    (cover : IsSelectorCover side read mass) (light : mass Set.univ < count) (first : A < side 0) (second : B < side 1) : ¬ RectPackable count A B := by
  rintro ⟨tiles, fit, apart⟩
  obtain ⟨factor, grow, stretchA, stretchB⟩ := exists_dilation first second
  have pos : 0 < factor := by linarith
  let grown := fun idx => (tiles idx).scaleCenter factor
  have fits (idx : Fin count) : (grown idx).closedSet ⊆ rect side := by
    intro point mem
    have back := fit idx ((tiles idx).openSet_subset_closedSet (USq.inv_smul_mem_openSet grow mem))
    have recover (axis : Fin 2) : point axis = factor * (factor⁻¹ * point axis) := by
      rw [← mul_assoc, mul_inv_cancel₀ pos.ne', one_mul]
    have east : 0 ≤ factor⁻¹ * point 0 ∧ factor⁻¹ * point 0 ≤ A := back 0
    have north : 0 ≤ factor⁻¹ * point 1 ∧ factor⁻¹ * point 1 ≤ B := back 1
    have eastLow : 0 ≤ point 0 := by rw [recover 0]; exact mul_nonneg pos.le east.1
    have eastHigh : point 0 ≤ side 0 := by
      rw [recover 0]; exact (mul_le_mul_of_nonneg_left east.2 pos.le).trans stretchA
    have northLow : 0 ≤ point 1 := by rw [recover 1]; exact mul_nonneg pos.le north.1
    have northHigh : point 1 ≤ side 1 := by
      rw [recover 1]; exact (mul_le_mul_of_nonneg_left north.2 pos.le).trans stretchB
    show ∀ axis : Fin 2, 0 ≤ point axis ∧ point axis ≤ side axis
    exact Fin.forall_fin_two.mpr ⟨⟨eastLow, eastHigh⟩, ⟨northLow, northHigh⟩⟩
  have disjoint (one two : Fin count) (ne : one ≠ two) : Disjoint (grown one).closedSet (grown two).closedSet :=
    Set.disjoint_left.mpr fun _ here there => Set.disjoint_left.mp (apart one two ne)
      (USq.inv_smul_mem_openSet grow here) (USq.inv_smul_mem_openSet grow there)
  choose part measurable claims pays using fun idx => cover _ (fits idx)
  apply light.not_ge
  calc
    (count : ENNReal) = ∑ _idx : Fin count, (1 : ENNReal) := by simp
    _ ≤ ∑ idx : Fin count, mass (part idx) := Finset.sum_le_sum fun idx _ => pays idx
    _ = mass (⋃ idx ∈ (Finset.univ : Finset (Fin count)), part idx) := by
      rw [measure_biUnion_finset (s := Finset.univ) (f := part)
        (fun one _ two _ ne => Set.disjoint_left.mpr fun ω here there => (claims one ω here).apart (claims two ω there) (disjoint one two ne)) (fun idx _ => measurable idx)]
    _ ≤ mass Set.univ := measure_mono (Set.subset_univ _)

theorem bothShorter_of_selectors {Ω : Type*} [MeasurableSpace Ω] {a b d : ℕ} {read : Ω → Plane → ℝ} {mass : Measure Ω} (few : d < a*b)
    (cover : IsSelectorCover ![(a:ℝ), (b:ℝ)] read mass) (light : mass Set.univ < ((a*b-d : ℕ) : ENNReal)) : BothShorter a b d := by
  intro n A B narrow low packed
  by_contra many
  have more : a*b-d ≤ n := by omega
  exact not_rectPackable_of_selectors (side := ![(a:ℝ), (b:ℝ)]) cover light narrow low (RectPackable.of_le more packed)

/-- **A light cover of the `k × k` square by selectors gives `s(k² - d) = k`.** -/
theorem isOptimal_of_selectors {Ω : Type*} [MeasurableSpace Ω] {k d : ℕ} {read : Ω → Plane → ℝ} {mass : Measure Ω} (few : d < k*k)
    (cover : IsSelectorCover ![(k:ℝ), (k:ℝ)] read mass) (light : mass Set.univ < ((k*k-d : ℕ) : ENNReal)) : IsOptimal (k*k-d) k :=
  (bothShorter_square_iff few).mp (bothShorter_of_selectors few cover light)

/-! ### What a tile claims on a shifted row -/

/-- The half shadow of the tile in the direction `v` is `(|v · e₁| + |v · e₂|)/2`. -/
theorem claims_of_half {tile : USq} {q : Plane → ℝ}
    (near : ∀ v : Plane, |q v - (tile.x * v 0 + tile.y * v 1)| ≤ (|v 0 * Real.cos tile.angle + v 1 * Real.sin tile.angle| + |-v 0 * Real.sin tile.angle + v 1 * Real.cos tile.angle|)/2) :
    Claims tile q := by
  intro v
  have pick (z : ℝ) : ∃ a : ℝ, |a| ≤ 1/2 ∧ a*z = |z|/2 := by
    rcases le_total 0 z with pos | neg
    · exact ⟨1/2, by rw [abs_of_pos (by norm_num)], by rw [abs_of_nonneg pos]; ring⟩
    · exact ⟨-(1/2), by rw [abs_neg, abs_of_pos (by norm_num)], by rw [abs_of_nonpos neg]; ring⟩
  obtain ⟨a, smallA, first⟩ := pick (v 0 * Real.cos tile.angle + v 1 * Real.sin tile.angle)
  obtain ⟨b, smallB, second⟩ := pick (-v 0 * Real.sin tile.angle + v 1 * Real.cos tile.angle)
  have bound := abs_le.mp (near v)
  have corner (a b : ℝ) (ha : |a| ≤ 1/2) (hb : |b| ≤ 1/2) : (![tile.x + a * Real.cos tile.angle - b * Real.sin tile.angle, tile.y + a * Real.sin tile.angle + b * Real.cos tile.angle] : Plane) ∈ tile.closedSet :=
    (tile.mem_closedSet_iff_exists _).mpr ⟨a, b, ha, hb, rfl, rfl⟩
  constructor
  · refine ⟨_, corner (-a) (-b) (by rwa [abs_neg]) (by rwa [abs_neg]), ?_⟩
    show (tile.x + -a * Real.cos tile.angle - -b * Real.sin tile.angle) * v 0 + (tile.y + -a * Real.sin tile.angle + -b * Real.cos tile.angle) * v 1 ≤ q v
    nlinarith [bound.1]
  · refine ⟨_, corner a b smallA smallB, ?_⟩
    show q v ≤ (tile.x + a * Real.cos tile.angle - b * Real.sin tile.angle) * v 0 + (tile.y + a * Real.sin tile.angle + b * Real.cos tile.angle) * v 1
    nlinarith [bound.2]

private theorem flip {a A : ℝ} (h : |a| ≤ A) : |-a| ≤ A := by rwa [abs_neg]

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

/-- The five conditions for a tile with cosine `C` and sine `S`, `0 ≤ S ≤ C`, on the row with shift `s`: `u` = place on the row minus centre, `w` = centre minus height. -/
structure OnRow (C S s u w : ℝ) : Prop where
  side  : |u| ≤ (C+S)/2
  high  : |w| ≤ (C+S)/2
  diag  : |u| + |w-s| ≤ C
  flat  : |u*C - (w-s)*S| ≤ 1/2
  steep : |(u-s)*S + w*C| ≤ 1/2

/-- The six cones of the upper half plane: on each of them both sides are linear, so the two edges decide. -/
theorem OnRow.upper {C S s u w : ℝ} (on : OnRow C S s u w) (unit : C^2 + S^2 = 1) (zero : 0 ≤ S) (less : S ≤ C) {p r : ℝ} (up : 0 ≤ r) :
    |u*p - w*r + s*min |p| r| ≤ (|p*C + r*S| + |-p*S + r*C|)/2 := by
  have posC : 0 < C := by nlinarith
  have north : |u - (w-s)| ≤ C := (abs_sub _ _).trans on.diag
  have west : |u + (w-s)| ≤ C := (abs_add_le _ _).trans on.diag
  rcases le_total 0 p with right | left
  · rw [abs_of_nonneg right, abs_of_nonneg (by positivity : 0 ≤ p*C + r*S)]
    rcases le_total p r with steep | flat
    · -- between (1, 1) and (0, 1)
      rw [min_eq_left steep, abs_of_nonneg (by nlinarith : 0 ≤ -p*S + r*C)]
      exact cone one_pos right (sub_nonneg.mpr steep) north (flip on.high) (by ring) (by ring)
    · rw [min_eq_right flat]
      rcases le_total (p*S) (r*C) with more | fewer
      · -- between e₁ and (1, 1)
        rw [abs_of_nonneg (by linarith : 0 ≤ -p*S + r*C)]
        rcases less.eq_or_lt with same | strict
        · have eq : p = r := by subst same; nlinarith
          subst eq; subst same
          exact cone one_pos right le_rfl north on.high (by ring) (by ring)
        · exact cone (sub_pos.mpr strict) (sub_nonneg.mpr flat) (sub_nonneg.mpr more) on.flat north (by ring) (by linear_combination (-(p-r)/2)*unit)
      · -- between (1, 0) and e₁
        rw [abs_of_nonpos (by linarith : -p*S + r*C ≤ 0)]
        rcases zero.eq_or_lt with same | strict
        · have eq : r = 0 := by subst same; nlinarith
          subst eq; subst same
          exact cone one_pos right le_rfl on.side on.high (by ring) (by ring)
        · exact cone strict up (sub_nonneg.mpr fewer) on.flat on.side (by ring) (by linear_combination (-r/2)*unit)
  · have back : 0 ≤ -p := by linarith
    rw [abs_of_nonpos left, abs_of_nonneg (by nlinarith : 0 ≤ -p*S + r*C)]
    rcases le_total (-p) r with steep | flat
    · rw [min_eq_left steep]
      rcases le_total (-p*C) (r*S) with more | fewer
      · -- between (0, 1) and e₂
        rw [abs_of_nonneg (by linarith : 0 ≤ p*C + r*S)]
        rcases zero.eq_or_lt with same | strict
        · have eq : p = 0 := by subst same; nlinarith
          subst eq; subst same
          exact cone one_pos up le_rfl (flip on.high) on.side (by ring) (by ring)
        · exact cone strict back (sub_nonneg.mpr more) (flip on.steep) (flip on.high) (by ring) (by linear_combination (p/2)*unit)
      · -- between e₂ and (-1, 1)
        rw [abs_of_nonpos (by linarith : p*C + r*S ≤ 0)]
        rcases less.eq_or_lt with same | strict
        · have eq : r = -p := by subst same; nlinarith
          subst eq; subst same
          exact cone one_pos back le_rfl (flip west) on.high (by ring) (by ring)
        · exact cone (sub_pos.mpr strict) (sub_nonneg.mpr steep) (sub_nonneg.mpr fewer) (flip on.steep) (flip west) (by ring) (by linear_combination (-(r+p)/2)*unit)
    · -- between (-1, 1) and (-1, 0)
      rw [min_eq_right flat, abs_of_nonpos (by nlinarith : p*C + r*S ≤ 0)]
      exact cone one_pos up (sub_nonneg.mpr flat) (flip west) (flip on.side) (by ring) (by ring)

/-- `sgn(v₂) · min(|v₁|, |v₂|)`: linear between the axes and the diagonals, zero on the axes. -/
noncomputable def bend (a b : ℝ) : ℝ := if 0 ≤ b then min |a| |b| else -min |a| |b|

/-- The same bound for every direction. -/
theorem OnRow.near {C S s u w : ℝ} (on : OnRow C S s u w) (unit : C^2 + S^2 = 1) (zero : 0 ≤ S) (less : S ≤ C) (p r : ℝ) :
    |u*p - w*r + s*bend p r| ≤ (|p*C + r*S| + |-p*S + r*C|)/2 := by
  unfold bend
  split_ifs with up
  · have half := on.upper unit zero less (p := p) up
    rwa [abs_of_nonneg up]
  · have low : 0 ≤ -r := by linarith
    have half := on.upper unit zero less (p := -p) low
    have size : |r| = -r := abs_of_nonpos (by linarith)
    rw [abs_neg] at half
    have left : u*p - w*r + s*-min |p| (-r) = -(u*-p - w*-r + s*min |p| (-r)) := by ring
    have first : p*C + r*S = -(-p*C + -r*S) := by ring
    have second : -p*S + r*C = -(- -p*S + -r*C) := by ring
    rw [size, left, first, second, abs_neg, abs_neg, abs_neg]
    exact half

/-- The element `X` of the shifted row at the height `h` with the shift `s`; `s = 0` is the point `(X, h)`. -/
noncomputable def row (h s X : ℝ) : Plane → ℝ := fun v => X * v 0 + h * v 1 + s * bend (v 0) (v 1)

/-- The element `Y` of the shifted column at the place `h` with the shift `s`; `s = 0` is the point `(h, Y)`. -/
noncomputable def column (h s Y : ℝ) : Plane → ℝ := fun v => h * v 0 + Y * v 1 + s * bend (v 1) (v 0)

theorem row_zero (h X : ℝ) : row h 0 X = show_ ![X, h] := by
  funext v; simp [row, show_]

theorem column_zero (h Y : ℝ) : column h 0 Y = show_ ![h, Y] := by
  funext v; simp [column, show_]

/-- **Lemma 3, rows.**  A tile turned by an angle with `0 ≤ sin ≤ cos` claims the element `X` of the row when the five conditions hold. -/
theorem claims_row {tile : USq} {h s X : ℝ} (zero : 0 ≤ Real.sin tile.angle) (less : Real.sin tile.angle ≤ Real.cos tile.angle)
    (on : OnRow (Real.cos tile.angle) (Real.sin tile.angle) s (X - tile.x) (tile.y - h)) : Claims tile (row h s X) := by
  refine claims_of_half fun v => ?_
  have near := on.near (by linear_combination Real.sin_sq_add_cos_sq tile.angle) zero less (v 0) (v 1)
  have same : row h s X v - (tile.x * v 0 + tile.y * v 1) = (X - tile.x) * v 0 - (tile.y - h) * v 1 + s * bend (v 0) (v 1) := by unfold row; ring
  rw [same]
  exact near

/-- **Lemma 3, columns.**  The exchange of the coordinates turns the angle round: the place on the column counts with the other sign. -/
theorem claims_column {tile : USq} {h s Y : ℝ} (zero : 0 ≤ Real.sin tile.angle) (less : Real.sin tile.angle ≤ Real.cos tile.angle)
    (on : OnRow (Real.cos tile.angle) (Real.sin tile.angle) s (tile.y - Y) (tile.x - h)) : Claims tile (column h s Y) := by
  refine claims_of_half fun v => ?_
  have near := on.near (by linear_combination Real.sin_sq_add_cos_sq tile.angle) zero less (-v 1) (v 0)
  have same : column h s Y v - (tile.x * v 0 + tile.y * v 1) = (tile.y - Y) * -v 1 - (tile.x - h) * v 0 + s * bend (-v 1) (v 0) := by
    unfold column bend; rw [abs_neg]; ring
  have first : -v 1 * Real.cos tile.angle + v 0 * Real.sin tile.angle = -(-v 0 * Real.sin tile.angle + v 1 * Real.cos tile.angle) := by ring
  have second : - -v 1 * Real.sin tile.angle + v 0 * Real.cos tile.angle = v 0 * Real.cos tile.angle + v 1 * Real.sin tile.angle := by ring
  rw [first, second, abs_neg, add_comm |_| |_|] at near
  rw [same]
  exact near

#print axioms isOptimal_of_selectors
#print axioms claims_row
#print axioms claims_column

end SqPack.O1
