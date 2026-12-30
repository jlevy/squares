import SqPack.O1.RectDeficit

set_option linter.style.longLine false

/-!
# One side full: the reduction to the next width

`RectDeficit` excludes `w b - 7` unit squares in a rectangle that is smaller than `w × b` on BOTH axes.  Here the height is
full, `[0, A] × [0, b]` with `A < w`.  Closed tiles may then share an edge of positive mass, but only a horizontal one.

* `OnRails` : no mass on vertical lines off the sixtieths, none on lines that are not axis-parallel;
* `column_of_light` : a light cover forces a chain of upright tiles from the floor to the ceiling, each resting on the one
  below along a segment;
* `remove_column` : such a column can be taken out and the part right of it moved one unit to the left;
* `one_side_step` : `w b - 7` tiles in `[0, A] × [0, b]`, `A < w`, give `(w - 1) b - 7` tiles in `[0, A - 1] × [0, b]`;
* `strong_of_boards` : light covers of `[0, w] × [0, b]` for all `2 ≤ w ≤ a` exclude `a b - 7` tiles in every
  `[0, A] × [0, b]` with `A < a`.
-/

open MeasureTheory Set

noncomputable section

namespace SqPack.O1

/-- The measure charges no vertical line off the sixtieths and no line that is not parallel to an axis. -/
structure OnRails (μ : Measure Plane) : Prop where
  vertical : ∀ c : ℝ, (∀ j : ℤ, c ≠ (j:ℝ)/60) → μ {p : Plane | p 0 = c} = 0
  tilted : ∀ n0 n1 c : ℝ, n0 ≠ 0 → n1 ≠ 0 → μ {p : Plane | n0 * p 0 + n1 * p 1 = c} = 0

/-! ### Upright tiles, moved tiles -/

/-- The sides of the tile are parallel to the axes. -/
def Upright (tile : USq) : Prop := Real.sin tile.angle = 0 ∨ Real.cos tile.angle = 0

theorem upright_abs {tile : USq} (up : Upright tile) (point : Plane) :
    (|tile.u point| = |point 0 - tile.x| ∧ |tile.v point| = |point 1 - tile.y|) ∨
    (|tile.u point| = |point 1 - tile.y| ∧ |tile.v point| = |point 0 - tile.x|) := by
  have unit := Real.sin_sq_add_cos_sq tile.angle
  rcases up with flat | flat
  · left
    rw [flat] at unit
    have sq : Real.cos tile.angle * Real.cos tile.angle = 1 := by linear_combination unit
    rcases mul_self_eq_one_iff.mp sq with one | one
    · have hu : tile.u point = point 0 - tile.x := by unfold USq.u; rw [flat, one]; ring
      have hv : tile.v point = point 1 - tile.y := by unfold USq.v; rw [flat, one]; ring
      rw [hu, hv]; exact ⟨rfl, rfl⟩
    · have hu : tile.u point = -(point 0 - tile.x) := by unfold USq.u; rw [flat, one]; ring
      have hv : tile.v point = -(point 1 - tile.y) := by unfold USq.v; rw [flat, one]; ring
      rw [hu, hv, abs_neg, abs_neg]; exact ⟨rfl, rfl⟩
  · right
    rw [flat] at unit
    have sq : Real.sin tile.angle * Real.sin tile.angle = 1 := by linear_combination unit
    rcases mul_self_eq_one_iff.mp sq with one | one
    · have hu : tile.u point = point 1 - tile.y := by unfold USq.u; rw [flat, one]; ring
      have hv : tile.v point = -(point 0 - tile.x) := by unfold USq.v; rw [flat, one]; ring
      rw [hu, hv, abs_neg]; exact ⟨rfl, rfl⟩
    · have hu : tile.u point = -(point 1 - tile.y) := by unfold USq.u; rw [flat, one]; ring
      have hv : tile.v point = point 0 - tile.x := by unfold USq.v; rw [flat, one]; ring
      rw [hu, hv, abs_neg]; exact ⟨rfl, rfl⟩

theorem upright_closed {tile : USq} (up : Upright tile) (point : Plane) :
    point ∈ tile.closedSet ↔ |point 0 - tile.x| ≤ 1/2 ∧ |point 1 - tile.y| ≤ 1/2 := by
  rw [USq.mem_closedSet]
  rcases upright_abs up point with ⟨hu, hv⟩ | ⟨hu, hv⟩
  · rw [hu, hv]
  · rw [hu, hv]; exact and_comm

theorem upright_open {tile : USq} (up : Upright tile) (point : Plane) :
    point ∈ tile.openSet ↔ |point 0 - tile.x| < 1/2 ∧ |point 1 - tile.y| < 1/2 := by
  rw [USq.mem_openSet]
  rcases upright_abs up point with ⟨hu, hv⟩ | ⟨hu, hv⟩
  · rw [hu, hv]
  · rw [hu, hv]; exact and_comm

/-- The tile moved by `(dx, dy)`. -/
def slide (tile : USq) (dx dy : ℝ) : USq := ⟨tile.x + dx, tile.y + dy, tile.angle⟩

theorem slide_u (tile : USq) (dx dy : ℝ) (point : Plane) :
    (slide tile dx dy).u point = tile.u ![point 0 - dx, point 1 - dy] := by
  show (point 0 - (tile.x + dx)) * Real.cos tile.angle + (point 1 - (tile.y + dy)) * Real.sin tile.angle =
    (point 0 - dx - tile.x) * Real.cos tile.angle + (point 1 - dy - tile.y) * Real.sin tile.angle
  ring

theorem slide_v (tile : USq) (dx dy : ℝ) (point : Plane) :
    (slide tile dx dy).v point = tile.v ![point 0 - dx, point 1 - dy] := by
  show -(point 0 - (tile.x + dx)) * Real.sin tile.angle + (point 1 - (tile.y + dy)) * Real.cos tile.angle =
    -(point 0 - dx - tile.x) * Real.sin tile.angle + (point 1 - dy - tile.y) * Real.cos tile.angle
  ring

theorem slide_closed (tile : USq) (dx dy : ℝ) (point : Plane) :
    point ∈ (slide tile dx dy).closedSet ↔ (![point 0 - dx, point 1 - dy] : Plane) ∈ tile.closedSet := by
  rw [USq.mem_closedSet, USq.mem_closedSet, slide_u, slide_v]

theorem slide_open (tile : USq) (dx dy : ℝ) (point : Plane) :
    point ∈ (slide tile dx dy).openSet ↔ (![point 0 - dx, point 1 - dy] : Plane) ∈ tile.openSet := by
  rw [USq.mem_openSet, USq.mem_openSet, slide_u, slide_v]

theorem mem_rect_pair {A B : ℝ} {p : Plane} (h0 : 0 ≤ p 0) (h1 : p 0 ≤ A) (h2 : 0 ≤ p 1) (h3 : p 1 ≤ B) :
    p ∈ rect ![A, B] := by
  show ∀ axis : Fin 2, 0 ≤ p axis ∧ p axis ≤ (![A, B] : Fin 2 → ℝ) axis
  exact Fin.forall_fin_two.mpr ⟨⟨h0, h1⟩, ⟨h2, h3⟩⟩

theorem rect_bounds {A B : ℝ} {p : Plane} (mem : p ∈ rect ![A, B]) :
    (0 ≤ p 0 ∧ p 0 ≤ A) ∧ (0 ≤ p 1 ∧ p 1 ≤ B) := ⟨mem 0, mem 1⟩

/-! ### Convexity, closure, a separating line -/

theorem convex_closed (tile : USq) : Convex ℝ tile.closedSet := by
  intro p hp q hq a b ha hb hab
  obtain ⟨pu, pv⟩ := USq.mem_closedSet.mp hp
  obtain ⟨qu, qv⟩ := USq.mem_closedSet.mp hq
  have hb' : b = 1 - a := by linarith
  have hu : tile.u (a • p + b • q) = a * tile.u p + b * tile.u q := by
    show ((a * p 0 + b * q 0) - tile.x) * Real.cos tile.angle + ((a * p 1 + b * q 1) - tile.y) * Real.sin tile.angle =
      a * ((p 0 - tile.x) * Real.cos tile.angle + (p 1 - tile.y) * Real.sin tile.angle) +
        b * ((q 0 - tile.x) * Real.cos tile.angle + (q 1 - tile.y) * Real.sin tile.angle)
    rw [hb']; ring
  have hv : tile.v (a • p + b • q) = a * tile.v p + b * tile.v q := by
    show -((a * p 0 + b * q 0) - tile.x) * Real.sin tile.angle + ((a * p 1 + b * q 1) - tile.y) * Real.cos tile.angle =
      a * (-(p 0 - tile.x) * Real.sin tile.angle + (p 1 - tile.y) * Real.cos tile.angle) +
        b * (-(q 0 - tile.x) * Real.sin tile.angle + (q 1 - tile.y) * Real.cos tile.angle)
    rw [hb']; ring
  have mix {s t : ℝ} (hs : |s| ≤ 1/2) (ht : |t| ≤ 1/2) : |a * s + b * t| ≤ 1/2 := by
    rw [abs_le] at hs ht ⊢
    constructor
    · nlinarith [mul_le_mul_of_nonneg_left hs.1 ha, mul_le_mul_of_nonneg_left ht.1 hb]
    · nlinarith [mul_le_mul_of_nonneg_left hs.2 ha, mul_le_mul_of_nonneg_left ht.2 hb]
  exact USq.mem_closedSet.mpr ⟨by rw [hu]; exact mix pu qu, by rw [hv]; exact mix pv qv⟩

theorem convex_open (tile : USq) : Convex ℝ tile.openSet := by
  rw [← USq.interior_closedSet]
  exact (convex_closed tile).interior

theorem center_open (tile : USq) : (![tile.x, tile.y] : Plane) ∈ tile.openSet := by
  have hu : tile.u ![tile.x, tile.y] = 0 := by simp [USq.u]
  have hv : tile.v ![tile.x, tile.y] = 0 := by simp [USq.v]
  rw [USq.mem_openSet, hu, hv]
  norm_num

theorem closed_in_closure (tile : USq) : tile.closedSet ⊆ closure tile.openSet := by
  intro point inside
  let path (ratio : ℝ) := (![tile.x,tile.y] : Plane) + ratio • (point - ![tile.x,tile.y])
  have cont : Continuous path := by unfold path; fun_prop
  have maps : Set.MapsTo path (Set.Ioo 0 1) tile.openSet := by
    intro ratio hr
    dsimp only [path]
    rw [USq.mem_openSet, tile.u_scale, tile.v_scale, abs_mul, abs_mul, abs_of_pos hr.1]
    obtain ⟨hu,hv⟩ := USq.mem_closedSet.mp inside
    constructor <;> nlinarith [mul_le_mul_of_nonneg_left hu hr.1.le,
      mul_le_mul_of_nonneg_left hv hr.1.le, hr.2]
  have edge : (1:ℝ) ∈ closure (Set.Ioo (0:ℝ) 1) := by
    rw [closure_Ioo (by norm_num : (0:ℝ) ≠ 1)]; exact ⟨by norm_num, le_rfl⟩
  have h := maps.closure cont edge
  have finish : path 1 = point := by dsimp only [path]; rw [one_smul]; abel
  rwa [finish] at h

/-- A closed condition that holds on the open tile holds on the closed tile. -/
theorem closed_of_open {tile : USq} {S : Set Plane} (closed : IsClosed S) (sub : tile.openSet ⊆ S) :
    tile.closedSet ⊆ S := (closed_in_closure tile).trans (closure_minimal sub closed)

theorem functional_form (f : StrongDual ℝ Plane) (point : Plane) :
    f point = f ![1, 0] * point 0 + f ![0, 1] * point 1 := by
  have split : point = point 0 • (![1, 0] : Plane) + point 1 • (![0, 1] : Plane) := by
    have both : ∀ axis : Fin 2, point axis = (point 0 • (![1, 0] : Plane) + point 1 • (![0, 1] : Plane)) axis :=
      Fin.forall_fin_two.mpr ⟨by simp, by simp⟩
    exact funext both
  have value : f point = f (point 0 • (![1, 0] : Plane) + point 1 • (![0, 1] : Plane)) := congrArg f split
  rw [value, map_add, map_smul, map_smul, smul_eq_mul, smul_eq_mul]
  ring

/-- Two tiles with disjoint interiors lie on the two sides of a line. -/
theorem exists_line {one two : USq} (apart : Disjoint one.openSet two.openSet) :
    ∃ n0 n1 c : ℝ, (n0 ≠ 0 ∨ n1 ≠ 0) ∧ (∀ p ∈ one.closedSet, n0 * p 0 + n1 * p 1 ≤ c) ∧
      ∀ p ∈ two.closedSet, c ≤ n0 * p 0 + n1 * p 1 := by
  obtain ⟨f, c, below, above⟩ := geometric_hahn_banach_open_open (convex_open one) one.isOpen_openSet
    (convex_open two) two.isOpen_openSet apart
  refine ⟨f ![1, 0], f ![0, 1], c, ?_, fun p mem => ?_, fun p mem => ?_⟩
  · by_contra none
    have z0 : f ![1, 0] = 0 := Classical.byContradiction fun h => none (Or.inl h)
    have z1 : f ![0, 1] = 0 := Classical.byContradiction fun h => none (Or.inr h)
    have zero (p : Plane) : f p = 0 := by rw [functional_form f p, z0, z1]; ring
    have here := below _ (center_open one)
    have there := above _ (center_open two)
    rw [zero] at here there
    linarith
  · rw [← functional_form f p]
    have closed : IsClosed {q : Plane | f q ≤ c} := isClosed_le f.continuous continuous_const
    have all : one.closedSet ⊆ {q : Plane | f q ≤ c} := closed_of_open closed fun q hq => (below q hq).le
    exact all mem
  · rw [← functional_form f p]
    have closed : IsClosed {q : Plane | c ≤ f q} := isClosed_le continuous_const f.continuous
    have all : two.closedSet ⊆ {q : Plane | c ≤ f q} := closed_of_open closed fun q hq => (above q hq).le
    exact all mem

/-- A point of an open set can be moved a little in any direction. -/
theorem open_moves {S : Set Plane} (isOpen : IsOpen S) {p : Plane} (mem : p ∈ S) (d : Plane) :
    ∃ ε : ℝ, 0 < ε ∧ ∀ η : ℝ, |η| < ε → p + η • d ∈ S := by
  have cont : Continuous fun η : ℝ => p + η • d := by fun_prop
  have zero : (0:ℝ) ∈ (fun η : ℝ => p + η • d) ⁻¹' S := by
    show p + (0:ℝ) • d ∈ S
    rw [zero_smul, add_zero]; exact mem
  obtain ⟨ε, pos, ball⟩ := Metric.isOpen_iff.mp (isOpen.preimage cont) 0 zero
  refine ⟨ε, pos, fun η small => ?_⟩
  have near : η ∈ Metric.ball (0:ℝ) ε := by rw [Metric.mem_ball, Real.dist_eq, sub_zero]; exact small
  exact ball near

/-! ### What two closed tiles with disjoint interiors share -/

private theorem both_zero {d e s t : ℝ} (one : d = 0 ∨ e = 0) (hs : s ≠ 0) (ht : t ≠ 0)
    (sum : d * s + e * t = 0) : d = 0 ∧ e = 0 := by
  rcases one with zero | zero
  · rw [zero, zero_mul, zero_add] at sum
    exact ⟨zero, (mul_eq_zero.mp sum).resolve_right ht⟩
  · rw [zero, zero_mul, add_zero] at sum
    exact ⟨(mul_eq_zero.mp sum).resolve_right hs, zero⟩

private theorem mean_inside {a b : ℝ} (ha : |a| ≤ 1/2) (hb : |b| ≤ 1/2) (ne : a ≠ b) : |(a+b)/2| < 1/2 := by
  rw [abs_le] at ha hb
  rw [abs_lt]
  rcases lt_or_gt_of_ne ne with less | less <;> constructor <;> linarith [ha.1, ha.2, hb.1, hb.2]

/-- A tile that is not upright meets an axis-parallel line on its boundary in at most one point. -/
theorem corner_contact {tile : USq} (tilt : ¬ Upright tile) {k : Fin 2} {c : ℝ}
    (side : (∀ p ∈ tile.closedSet, p k ≤ c) ∨ ∀ p ∈ tile.closedSet, c ≤ p k)
    {p q : Plane} (hp : p ∈ tile.closedSet) (hq : q ∈ tile.closedSet) (pk : p k = c) (qk : q k = c) : p = q := by
  have hs : Real.sin tile.angle ≠ 0 := fun h => tilt (Or.inl h)
  have hc : Real.cos tile.angle ≠ 0 := fun h => tilt (Or.inr h)
  by_contra ne
  have pick : ∀ axis : Fin 2, p axis = q axis → p 0 - q 0 = 0 ∨ p 1 - q 1 = 0 :=
    Fin.forall_fin_two.mpr ⟨fun h => Or.inl (sub_eq_zero.mpr h), fun h => Or.inr (sub_eq_zero.mpr h)⟩
  have one : p 0 - q 0 = 0 ∨ p 1 - q 1 = 0 := pick k (pk.trans qk.symm)
  have equal (zero : p 0 - q 0 = 0 ∧ p 1 - q 1 = 0) : p = q := by
    have all : ∀ axis : Fin 2, p axis = q axis :=
      Fin.forall_fin_two.mpr ⟨sub_eq_zero.mp zero.1, sub_eq_zero.mp zero.2⟩
    exact funext all
  have du : tile.u p ≠ tile.u q := fun same => ne (equal (both_zero one hc hs (by
    unfold USq.u at same; linear_combination same)))
  have dv : tile.v p ≠ tile.v q := fun same => ne (equal (both_zero one (neg_ne_zero.mpr hs) hc (by
    unfold USq.v at same; linear_combination same)))
  obtain ⟨mid, midDef⟩ : ∃ mid : Plane, mid = ![(p 0 + q 0)/2, (p 1 + q 1)/2] := ⟨_, rfl⟩
  have mid0 : mid 0 = (p 0 + q 0)/2 := by have h := congrFun midDef 0; exact h
  have mid1 : mid 1 = (p 1 + q 1)/2 := by have h := congrFun midDef 1; exact h
  have midAll : ∀ axis : Fin 2, mid axis = (p axis + q axis)/2 := Fin.forall_fin_two.mpr ⟨mid0, mid1⟩
  have midu : tile.u mid = (tile.u p + tile.u q)/2 := by unfold USq.u; rw [mid0, mid1]; ring
  have midv : tile.v mid = (tile.v p + tile.v q)/2 := by unfold USq.v; rw [mid0, mid1]; ring
  obtain ⟨pu, pv⟩ := USq.mem_closedSet.mp hp
  obtain ⟨qu, qv⟩ := USq.mem_closedSet.mp hq
  have inside : mid ∈ tile.openSet :=
    USq.mem_openSet.mpr ⟨by rw [midu]; exact mean_inside pu qu du, by rw [midv]; exact mean_inside pv qv dv⟩
  have midk : mid k = c := by rw [midAll, pk, qk]; ring
  obtain ⟨ε, pos, move⟩ := open_moves tile.isOpen_openSet inside (Pi.single k 1)
  have value (η : ℝ) : (mid + η • (Pi.single k 1 : Plane)) k = c + η := by
    rw [Pi.add_apply, Pi.smul_apply, Pi.single_eq_same, smul_eq_mul, mul_one, midk]
  rcases side with side | side
  · have out := side _ (tile.openSet_subset_closedSet (move (ε/2) (by rw [abs_of_pos (by linarith)]; linarith)))
    rw [value] at out
    linarith
  · have out := side _ (tile.openSet_subset_closedSet (move (-(ε/2)) (by
      rw [abs_neg, abs_of_pos (by linarith)]; linarith)))
    rw [value] at out
    linarith

theorem OnRails.point {μ : Measure Plane} (rails : OnRails μ) (p : Plane) : μ {p} = 0 := by
  refine measure_mono_null (t := {q : Plane | 1 * q 0 + 1 * q 1 = 1 * p 0 + 1 * p 1}) ?_
    (rails.tilted 1 1 _ one_ne_zero one_ne_zero)
  intro q hq
  have same : q = p := hq
  show 1 * q 0 + 1 * q 1 = 1 * p 0 + 1 * p 1
  rw [same]

theorem null_of_same {μ : Measure Plane} (rails : OnRails μ) {S : Set Plane} (same : ∀ p ∈ S, ∀ q ∈ S, p = q) :
    μ S = 0 := by
  rcases S.eq_empty_or_nonempty with empty | ⟨p, hp⟩
  · rw [empty]; exact measure_empty
  · have sub : S ⊆ {p} := fun q hq => same q hq p hp
    exact measure_mono_null sub (rails.point p)

theorem axis_contact {μ : Measure Plane} (rails : OnRails μ) {one two : USq} (tilt : ¬ Upright one) (k : Fin 2)
    {n c : ℝ} (hn : n ≠ 0) (below : ∀ p ∈ one.closedSet, n * p k ≤ c) (above : ∀ p ∈ two.closedSet, c ≤ n * p k) :
    μ (one.closedSet ∩ two.closedSet) = 0 := by
  have level {p : Plane} (mem : p ∈ one.closedSet ∩ two.closedSet) : p k = c / n := by
    rw [eq_div_iff hn, mul_comm]
    exact le_antisymm (below p mem.1) (above p mem.2)
  have side : (∀ p ∈ one.closedSet, p k ≤ c / n) ∨ ∀ p ∈ one.closedSet, c / n ≤ p k := by
    rcases lt_or_gt_of_ne hn with neg | pos
    · exact Or.inr fun p mem => (div_le_iff_of_neg neg).mpr (by rw [mul_comm]; exact below p mem)
    · exact Or.inl fun p mem => (le_div_iff₀ pos).mpr (by rw [mul_comm]; exact below p mem)
  exact null_of_same rails fun p hp q hq => corner_contact tilt side hp.1 hq.1 (level hp) (level hq)

/-- A tile that is not upright shares no mass with a tile of disjoint interior. -/
theorem tilted_contact {μ : Measure Plane} (rails : OnRails μ) {one two : USq} (tilt : ¬ Upright one)
    (apart : Disjoint one.openSet two.openSet) : μ (one.closedSet ∩ two.closedSet) = 0 := by
  obtain ⟨n0, n1, c, ne, below, above⟩ := exists_line apart
  by_cases h0 : n0 = 0
  · have h1 : n1 ≠ 0 := ne.resolve_left (not_not.mpr h0)
    refine axis_contact rails tilt 1 (c := c) h1 (fun p mem => ?_) (fun p mem => ?_)
    · have bound := below p mem
      rw [h0, zero_mul, zero_add] at bound
      exact bound
    · have bound := above p mem
      rw [h0, zero_mul, zero_add] at bound
      exact bound
  · by_cases h1 : n1 = 0
    · refine axis_contact rails tilt 0 (c := c) h0 (fun p mem => ?_) (fun p mem => ?_)
      · have bound := below p mem
        rw [h1, zero_mul, add_zero] at bound
        exact bound
      · have bound := above p mem
        rw [h1, zero_mul, add_zero] at bound
        exact bound
    · have sub : one.closedSet ∩ two.closedSet ⊆ {p : Plane | n0 * p 0 + n1 * p 1 = c} :=
        fun p mem => le_antisymm (below p mem.1) (above p mem.2)
      exact measure_mono_null sub (rails.tilted n0 n1 c h0 h1)

/-- The two vertical edges of an upright tile lie off the sixtieths. -/
def OffSixtieths (tile : USq) : Prop := ∀ j : ℤ, tile.x - 1/2 ≠ (j:ℝ)/60 ∧ tile.x + 1/2 ≠ (j:ℝ)/60

/-- Two upright tiles share no mass, or one rests on the other along a segment. -/
theorem upright_contact {μ : Measure Plane} (rails : OnRails μ) {one two : USq} (up : Upright one) (up' : Upright two)
    (off : OffSixtieths one) (apart : Disjoint one.openSet two.openSet) :
    μ (one.closedSet ∩ two.closedSet) = 0 ∨
      (|one.x - two.x| < 1 ∧ (two.y = one.y + 1 ∨ one.y = two.y + 1)) := by
  by_cases close : |one.x - two.x| < 1
  · obtain ⟨c1, c2⟩ := abs_lt.mp close
    have tall : 1 ≤ |one.y - two.y| := by
      by_contra less
      obtain ⟨d1, d2⟩ := abs_lt.mp (not_le.mp less)
      have here : (![(one.x + two.x)/2, (one.y + two.y)/2] : Plane) ∈ one.openSet := by
        rw [upright_open up]
        show |(one.x + two.x)/2 - one.x| < 1/2 ∧ |(one.y + two.y)/2 - one.y| < 1/2
        rw [abs_lt, abs_lt]
        exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
      have there : (![(one.x + two.x)/2, (one.y + two.y)/2] : Plane) ∈ two.openSet := by
        rw [upright_open up']
        show |(one.x + two.x)/2 - two.x| < 1/2 ∧ |(one.y + two.y)/2 - two.y| < 1/2
        rw [abs_lt, abs_lt]
        exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
      exact Set.disjoint_left.mp apart here there
    by_cases touch : |one.y - two.y| = 1
    · right
      refine ⟨close, ?_⟩
      rcases eq_or_eq_neg_of_abs_eq touch with h | h
      · exact Or.inr (by linarith)
      · exact Or.inl (by linarith)
    · left
      have empty : one.closedSet ∩ two.closedSet = ∅ := by
        refine Set.eq_empty_of_forall_notMem ?_
        rintro p ⟨h1, h2⟩
        obtain ⟨a1, a2⟩ := abs_le.mp ((upright_closed up p).mp h1).2
        obtain ⟨b1, b2⟩ := abs_le.mp ((upright_closed up' p).mp h2).2
        have most : |one.y - two.y| ≤ 1 := abs_le.mpr ⟨by linarith, by linarith⟩
        exact touch (le_antisymm most tall)
      rw [empty]
      exact measure_empty
  · left
    rcases le_abs.mp (not_lt.mp close) with h | h
    · have sub : one.closedSet ∩ two.closedSet ⊆ {p : Plane | p 0 = one.x - 1/2} := by
        rintro p ⟨h1, h2⟩
        obtain ⟨a1, a2⟩ := abs_le.mp ((upright_closed up p).mp h1).1
        obtain ⟨b1, b2⟩ := abs_le.mp ((upright_closed up' p).mp h2).1
        show p 0 = one.x - 1/2
        linarith
      exact measure_mono_null sub (rails.vertical _ fun j => (off j).1)
    · have sub : one.closedSet ∩ two.closedSet ⊆ {p : Plane | p 0 = one.x + 1/2} := by
        rintro p ⟨h1, h2⟩
        obtain ⟨a1, a2⟩ := abs_le.mp ((upright_closed up p).mp h1).1
        obtain ⟨b1, b2⟩ := abs_le.mp ((upright_closed up' p).mp h2).1
        show p 0 = one.x + 1/2
        linarith
      exact measure_mono_null sub (rails.vertical _ fun j => (off j).2)

/-! ### An upright tile with room above (below) keeps mass one without its bottom (top) edge -/

private theorem abs_of_sign {σ z h : ℝ} (sign : σ * σ = 1) (lo : -h ≤ σ * z) (hi : σ * z ≤ h) : |z| ≤ h := by
  rcases mul_self_eq_one_iff.mp sign with one | one
  · rw [one] at lo hi; rw [abs_le]; constructor <;> linarith
  · rw [one] at lo hi; rw [abs_le]; constructor <;> linarith

private theorem sign_of_abs {σ z h : ℝ} (sign : σ * σ = 1) (bound : |z| ≤ h) : -h ≤ σ * z ∧ σ * z ≤ h := by
  rw [abs_le] at bound
  obtain ⟨lo, hi⟩ := bound
  rcases mul_self_eq_one_iff.mp sign with one | one
  · rw [one]; constructor <;> linarith
  · rw [one]; constructor <;> linarith

theorem paid_without_edge {W : ℝ} {b : ℕ} {μ : Measure Plane} (cover : IsRectCover ![W, (b:ℝ)] μ)
    (finite : μ (rect ![W, (b:ℝ)]) ≠ ⊤) {tile : USq} (up : Upright tile) {σ : ℝ} (sign : σ * σ = 1) {r : ℝ}
    (pos : 0 < r) (room : ∀ e : ℝ, 0 ≤ e → e ≤ r → (slide tile 0 (σ * e)).closedSet ⊆ rect ![W, (b:ℝ)]) :
    1 ≤ μ (tile.closedSet \ {p : Plane | p 1 = tile.y - σ * (1/2)}) := by
  let S : ℕ → Set Plane := fun m => {p | |p 0 - tile.x| ≤ 1/2 ∧ -(1/2) < σ * (p 1 - tile.y) ∧
    σ * (p 1 - tile.y) ≤ 1/2 + r / ((m:ℝ) + 1)}
  have small (m : ℕ) : 0 < r / ((m:ℝ) + 1) ∧ r / ((m:ℝ) + 1) ≤ r := by
    have one : (1:ℝ) ≤ (m:ℝ) + 1 := by
      have nonneg : (0:ℝ) ≤ m := Nat.cast_nonneg m
      linarith
    exact ⟨div_pos pos (by linarith), div_le_self pos.le one⟩
  have shifted (p : Plane) (e : ℝ) : p ∈ (slide tile 0 (σ * e)).closedSet ↔
      |p 0 - tile.x| ≤ 1/2 ∧ |p 1 - σ * e - tile.y| ≤ 1/2 := by
    rw [slide_closed, upright_closed up]
    show |p 0 - 0 - tile.x| ≤ 1/2 ∧ |p 1 - σ * e - tile.y| ≤ 1/2 ↔ _
    rw [sub_zero]
  have inRect (m : ℕ) : S m ⊆ rect ![W, (b:ℝ)] := by
    rintro p ⟨wide, low, high⟩
    by_cases plain : σ * (p 1 - tile.y) ≤ 1/2
    · have e : σ * (p 1 - σ * 0 - tile.y) = σ * (p 1 - tile.y) := by ring
      exact room 0 le_rfl pos.le ((shifted p 0).mpr ⟨wide, abs_of_sign sign (by rw [e]; linarith) (by rw [e]; exact plain)⟩)
    · have more := not_le.mp plain
      have e : σ * (p 1 - σ * (σ * (p 1 - tile.y) - 1/2) - tile.y) = 1/2 := by
        linear_combination (-(σ * (p 1 - tile.y) - 1/2)) * sign
      exact room (σ * (p 1 - tile.y) - 1/2) (by linarith) (by linarith [(small m).2])
        ((shifted p _).mpr ⟨wide, abs_of_sign sign (by rw [e]; norm_num) e.le⟩)
  have has (m : ℕ) : 1 ≤ μ (S m) := by
    refine (cover _ (room (r / ((m:ℝ) + 1)) (small m).1.le (small m).2)).trans (measure_mono ?_)
    intro p mem
    obtain ⟨wide, near⟩ := (shifted p _).mp mem
    obtain ⟨lo, hi⟩ := sign_of_abs sign near
    have e : σ * (p 1 - σ * (r / ((m:ℝ) + 1)) - tile.y) = σ * (p 1 - tile.y) - r / ((m:ℝ) + 1) := by
      linear_combination (-(r / ((m:ℝ) + 1))) * sign
    rw [e] at lo hi
    exact ⟨wide, by linarith [(small m).1], by linarith⟩
  have anti : Antitone S := by
    intro m m' le p mem
    have cast : (m:ℝ) ≤ m' := by exact_mod_cast le
    have nonneg : (0:ℝ) ≤ m := Nat.cast_nonneg m
    have less : r / ((m':ℝ) + 1) ≤ r / ((m:ℝ) + 1) :=
      div_le_div_of_nonneg_left pos.le (by linarith) (by linarith)
    exact ⟨mem.1, mem.2.1, mem.2.2.trans (by linarith)⟩
  have meas (m : ℕ) : MeasurableSet (S m) := by
    have one : IsClosed {p : Plane | |p 0 - tile.x| ≤ 1/2} := isClosed_le (by fun_prop) continuous_const
    have two : IsOpen {p : Plane | -(1/2) < σ * (p 1 - tile.y)} := isOpen_lt continuous_const (by fun_prop)
    have three : IsClosed {p : Plane | σ * (p 1 - tile.y) ≤ 1/2 + r / ((m:ℝ) + 1)} :=
      isClosed_le (by fun_prop) continuous_const
    exact one.measurableSet.inter (two.measurableSet.inter three.measurableSet)
  have inter : ⋂ m, S m ⊆ tile.closedSet \ {p : Plane | p 1 = tile.y - σ * (1/2)} := by
    intro p mem
    have all (m : ℕ) : p ∈ S m := Set.mem_iInter.mp mem m
    obtain ⟨wide, low, _⟩ := all 0
    have high : σ * (p 1 - tile.y) ≤ 1/2 := by
      by_contra more
      have gap : 0 < σ * (p 1 - tile.y) - 1/2 := by linarith [not_le.mp more]
      obtain ⟨m, hm⟩ := exists_nat_one_div_lt (div_pos gap pos)
      have bound : σ * (p 1 - tile.y) ≤ 1/2 + r / ((m:ℝ) + 1) := (all m).2.2
      have less := (lt_div_iff₀ pos).mp hm
      have same : 1 / ((m:ℝ) + 1) * r = r / ((m:ℝ) + 1) := by ring
      rw [same] at less
      linarith
    refine ⟨(upright_closed up p).mpr ⟨wide, abs_of_sign sign (by linarith) high⟩, fun edge => ?_⟩
    have value : p 1 = tile.y - σ * (1/2) := edge
    have bottom : σ * (p 1 - tile.y) = -(1/2) := by rw [value]; linear_combination (-(1/2)) * sign
    linarith
  calc
    1 ≤ ⨅ m, μ (S m) := le_iInf has
    _ = μ (⋂ m, S m) := (anti.measure_iInter (fun m => (meas m).nullMeasurableSet)
      ⟨0, ne_top_of_le_ne_top finite (measure_mono (inRect 0))⟩).symm
    _ ≤ _ := measure_mono inter

/-! ### The count: a light cover forces a full column -/

/-- `Reached t k i` : the tile `i` is upright and stands at the end of a chain of `k + 1` upright tiles that starts on the
floor, each resting on the one before along a segment of positive length. -/
inductive Reached {n : ℕ} (t : Fin n → USq) : ℕ → Fin n → Prop
  | floor {i : Fin n} : Upright (t i) → (t i).y = 1/2 → Reached t 0 i
  | step {k : ℕ} {i j : Fin n} : Reached t k i → Upright (t j) → (t j).y = (t i).y + 1 →
      |(t i).x - (t j).x| < 1 → Reached t (k+1) j

theorem Reached.level {n : ℕ} {t : Fin n → USq} {k : ℕ} {i : Fin n} (reach : Reached t k i) :
    (t i).y = (k:ℝ) + 1/2 := by
  induction reach with
  | floor up level => rw [level]; norm_num
  | step reach up level close ih => rw [level, ih]; push_cast; ring

theorem Reached.chain {n : ℕ} {t : Fin n → USq} {k : ℕ} {i : Fin n} (reach : Reached t k i) :
    ∃ c : ℕ → Fin n, (∀ m ≤ k, Upright (t (c m)) ∧ (t (c m)).y = (m:ℝ) + 1/2) ∧
      (∀ m < k, |(t (c m)).x - (t (c (m+1))).x| < 1) ∧ c k = i := by
  induction reach with
  | @floor i up level =>
    refine ⟨fun _ => i, fun m hm => ?_, fun m hm => absurd hm (Nat.not_lt_zero m), rfl⟩
    have zero : m = 0 := Nat.le_zero.mp hm
    exact ⟨up, by rw [level, zero]; norm_num⟩
  | @step k i j reach up level close ih =>
    obtain ⟨c, tiles, links, last⟩ := ih
    have old {m : ℕ} (low : m ≤ k) : (if m ≤ k then c m else j) = c m := if_pos low
    have new : (if k + 1 ≤ k then c (k+1) else j) = j := if_neg (by omega)
    refine ⟨fun m => if m ≤ k then c m else j, fun m hm => ?_, fun m hm => ?_, new⟩
    · by_cases low : m ≤ k
      · show Upright (t (if m ≤ k then c m else j)) ∧ (t (if m ≤ k then c m else j)).y = (m:ℝ) + 1/2
        rw [old low]
        exact tiles m low
      · have top : m = k + 1 := by omega
        rw [top]
        show Upright (t (if k + 1 ≤ k then c (k+1) else j)) ∧
          (t (if k + 1 ≤ k then c (k+1) else j)).y = ((k + 1 : ℕ):ℝ) + 1/2
        rw [new]
        refine ⟨up, ?_⟩
        rw [level, ← last, (tiles k le_rfl).2]
        push_cast
        ring
    · have low : m ≤ k := by omega
      show |(t (if m ≤ k then c m else j)).x - (t (if m + 1 ≤ k then c (m+1) else j)).x| < 1
      rw [old low]
      by_cases next : m + 1 ≤ k
      · rw [if_pos next]
        exact links m (by omega)
      · have top : m = k := by omega
        rw [if_neg next, top, last]
        exact close

/-- **A light cover forces a full column.** Closed tiles with disjoint interiors in `[0, W] × [0, b]`, no vertical edge of an
upright one on a sixtieth: if the whole mass is below their number, some chain from the floor reaches the ceiling. -/
theorem column_of_light {n b : ℕ} {W : ℝ} {μ : Measure Plane} (rails : OnRails μ)
    (cover : IsRectCover ![W, (b:ℝ)] μ) (light : μ (rect ![W, (b:ℝ)]) < (n : ENNReal)) (t : Fin n → USq)
    (inside : ∀ i, (t i).closedSet ⊆ rect ![W, (b:ℝ)]) (off : ∀ i, Upright (t i) → OffSixtieths (t i))
    (apart : ∀ i j, i ≠ j → Disjoint (t i).openSet (t j).openSet) :
    ∃ k i, Reached t k i ∧ (b:ℝ) ≤ (t i).y + 1/2 := by
  classical
  by_contra none
  have below {k : ℕ} {i : Fin n} (reach : Reached t k i) : (t i).y + 1/2 < (b:ℝ) :=
    not_le.mp fun top => none ⟨k, i, reach, top⟩
  have finite : μ (rect ![W, (b:ℝ)]) ≠ ⊤ := (light.trans_le le_top).ne
  let cut : Fin n → ℝ := fun i => if ∃ k, Reached t k i then (t i).y - 1/2 else (t i).y + 1/2
  let part : Fin n → Set Plane := fun i =>
    if Upright (t i) then (t i).closedSet \ {p : Plane | p 1 = cut i} else (t i).closedSet
  have partUp {i : Fin n} (up : Upright (t i)) : part i = (t i).closedSet \ {p : Plane | p 1 = cut i} := if_pos up
  have partTilt {i : Fin n} (tilt : ¬ Upright (t i)) : part i = (t i).closedSet := if_neg tilt
  have sub (i : Fin n) : part i ⊆ (t i).closedSet := by
    by_cases up : Upright (t i)
    · rw [partUp up]; exact Set.diff_subset
    · intro p mem; rw [partTilt up] at mem; exact mem
  have meas (i : Fin n) : MeasurableSet (part i) := by
    by_cases up : Upright (t i)
    · rw [partUp up]
      have line : IsClosed {p : Plane | p 1 = cut i} := isClosed_eq (by fun_prop) continuous_const
      exact (measurable_tile _).diff line.measurableSet
    · rw [partTilt up]; exact measurable_tile _
  have paid (i : Fin n) : 1 ≤ μ (part i) := by
    by_cases up : Upright (t i)
    · rw [partUp up]
      by_cases rises : ∃ k, Reached t k i
      · have value : cut i = (t i).y - 1 * (1/2) := by
          show (if ∃ k, Reached t k i then (t i).y - 1/2 else (t i).y + 1/2) = _
          rw [if_pos rises, one_mul]
        rw [value]
        obtain ⟨k, reach⟩ := rises
        refine paid_without_edge cover finite up (σ := 1) (by norm_num) (r := (b:ℝ) - ((t i).y + 1/2))
          (by linarith [below reach]) ?_
        intro e e0 e1 p mem
        rw [slide_closed] at mem
        have here : (0 ≤ p 0 - 0 ∧ p 0 - 0 ≤ W) ∧ (0 ≤ p 1 - 1 * e ∧ p 1 - 1 * e ≤ (b:ℝ)) := rect_bounds (inside i mem)
        have close : |p 0 - 0 - (t i).x| ≤ 1/2 ∧ |p 1 - 1 * e - (t i).y| ≤ 1/2 := (upright_closed up _).mp mem
        have high := (abs_le.mp close.2).2
        exact mem_rect_pair (by linarith [here.1.1]) (by linarith [here.1.2]) (by linarith [here.2.1]) (by linarith)
      · have value : cut i = (t i).y - (-1) * (1/2) := by
          show (if ∃ k, Reached t k i then (t i).y - 1/2 else (t i).y + 1/2) = _
          rw [if_neg rises]; ring
        rw [value]
        have bottom : (![(t i).x, (t i).y - 1/2] : Plane) ∈ (t i).closedSet := by
          rw [upright_closed up]
          show |(t i).x - (t i).x| ≤ 1/2 ∧ |(t i).y - 1/2 - (t i).y| ≤ 1/2
          rw [abs_le, abs_le]
          exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
        have floor : 0 ≤ (t i).y - 1/2 := (rect_bounds (inside i bottom)).2.1
        have above : 0 < (t i).y - 1/2 := lt_of_le_of_ne floor fun zero =>
          rises ⟨0, Reached.floor up (by linarith)⟩
        refine paid_without_edge cover finite up (σ := -1) (by norm_num) (r := (t i).y - 1/2) above ?_
        intro e e0 e1 p mem
        rw [slide_closed] at mem
        have here : (0 ≤ p 0 - 0 ∧ p 0 - 0 ≤ W) ∧ (0 ≤ p 1 - (-1) * e ∧ p 1 - (-1) * e ≤ (b:ℝ)) := rect_bounds (inside i mem)
        have close : |p 0 - 0 - (t i).x| ≤ 1/2 ∧ |p 1 - (-1) * e - (t i).y| ≤ 1/2 := (upright_closed up _).mp mem
        have low := (abs_le.mp close.2).1
        exact mem_rect_pair (by linarith [here.1.1]) (by linarith [here.1.2]) (by linarith) (by linarith [here.2.2])
    · rw [partTilt up]; exact cover _ (inside i)
  have resting {i j : Fin n} (up : Upright (t i)) (up' : Upright (t j)) (above : (t j).y = (t i).y + 1)
      (close : |(t i).x - (t j).x| < 1) : part i ∩ part j = ∅ := by
    refine Set.eq_empty_of_forall_notMem ?_
    rintro p ⟨h1, h2⟩
    rw [partUp up] at h1
    rw [partUp up'] at h2
    have high := (abs_le.mp ((upright_closed up p).mp h1.1).2).2
    have low := (abs_le.mp ((upright_closed up' p).mp h2.1).2).1
    by_cases rises : ∃ k, Reached t k i
    · obtain ⟨k, reach⟩ := rises
      have next : ∃ k, Reached t k j := ⟨k+1, Reached.step reach up' above close⟩
      apply h2.2
      show p 1 = (if ∃ k, Reached t k j then (t j).y - 1/2 else (t j).y + 1/2)
      rw [if_pos next]
      linarith
    · apply h1.2
      show p 1 = (if ∃ k, Reached t k i then (t i).y - 1/2 else (t i).y + 1/2)
      rw [if_neg rises]
      linarith
  have null (i j : Fin n) (ne : i ≠ j) : μ (part i ∩ part j) = 0 := by
    have small : part i ∩ part j ⊆ (t i).closedSet ∩ (t j).closedSet := Set.inter_subset_inter (sub i) (sub j)
    by_cases up : Upright (t i)
    · by_cases up' : Upright (t j)
      · rcases upright_contact rails up up' (off i up) (apart i j ne) with zero | ⟨close, above | above⟩
        · exact measure_mono_null small zero
        · rw [resting up up' above close]; exact measure_empty
        · rw [Set.inter_comm, resting up' up above (by rw [abs_sub_comm]; exact close)]; exact measure_empty
      · have zero := tilted_contact rails up' (apart j i ne.symm)
        rw [Set.inter_comm] at zero
        exact measure_mono_null small zero
    · exact measure_mono_null small (tilted_contact rails up (apart i j ne))
  apply absurd light
  apply not_lt.mpr
  calc
    (n : ENNReal) = ∑ _i : Fin n, (1 : ENNReal) := by simp
    _ ≤ ∑ i : Fin n, μ (part i) := Finset.sum_le_sum fun i _ => paid i
    _ = μ (⋃ i ∈ (Finset.univ : Finset (Fin n)), part i) :=
      (measure_biUnion_finset₀ (s := Finset.univ) (f := part) (fun i _ j _ ne => null i j ne)
        (fun i _ => (meas i).nullMeasurableSet)).symm
    _ ≤ μ (rect ![W, (b:ℝ)]) := measure_mono (Set.iUnion_subset fun i => Set.iUnion_subset fun _ => (sub i).trans (inside i))

/-! ### Taking the column out -/

/-- **A full column can be taken out.** The tiles `c 0, …, c (b-1)` are upright, at the heights `m + 1/2`, each within one of
the next: the other tiles, those right of the column moved one unit to the left, lie in `[0, A - 1] × [0, b]`. -/
theorem remove_column {n b : ℕ} (hb : 1 ≤ b) {A : ℝ} (s : Fin n → USq)
    (inside : ∀ i, (s i).closedSet ⊆ rect ![A, (b:ℝ)])
    (apart : ∀ i j, i ≠ j → Disjoint (s i).openSet (s j).openSet) (c : ℕ → Fin n)
    (tiles : ∀ m < b, Upright (s (c m)) ∧ (s (c m)).y = (m:ℝ) + 1/2)
    (links : ∀ m, m + 1 < b → |(s (c m)).x - (s (c (m+1))).x| < 1) :
    RectPackable (n - b) (A - 1) b := by
  classical
  obtain ⟨column, columnDef⟩ : ∃ column : Finset (Fin n), column = (Finset.range b).image c := ⟨_, rfl⟩
  have injective : Set.InjOn c (Finset.range b : Finset ℕ) := by
    intro m hm m' hm' same
    have h1 := (tiles m (Finset.mem_range.mp (Finset.mem_coe.mp hm))).2
    have h2 := (tiles m' (Finset.mem_range.mp (Finset.mem_coe.mp hm'))).2
    rw [same, h2] at h1
    have equal : (m:ℝ) = m' := by linarith
    exact_mod_cast equal
  have size : column.card = b := by rw [columnDef, Finset.card_image_of_injOn injective, Finset.card_range]
  have rest : columnᶜ.card = n - b := by rw [Finset.card_compl, Fintype.card_fin, size]
  -- the walls bound every tile of the column
  have wall {m : ℕ} (hm : m < b) : 0 ≤ (s (c m)).x - 1/2 ∧ (s (c m)).x + 1/2 ≤ A := by
    have west : (![(s (c m)).x - 1/2, (s (c m)).y] : Plane) ∈ (s (c m)).closedSet := by
      rw [upright_closed (tiles m hm).1]
      show |(s (c m)).x - 1/2 - (s (c m)).x| ≤ 1/2 ∧ |(s (c m)).y - (s (c m)).y| ≤ 1/2
      rw [abs_le, abs_le]
      exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
    have east : (![(s (c m)).x + 1/2, (s (c m)).y] : Plane) ∈ (s (c m)).closedSet := by
      rw [upright_closed (tiles m hm).1]
      show |(s (c m)).x + 1/2 - (s (c m)).x| ≤ 1/2 ∧ |(s (c m)).y - (s (c m)).y| ≤ 1/2
      rw [abs_le, abs_le]
      exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
    exact ⟨(rect_bounds (inside _ west)).1.1, (rect_bounds (inside _ east)).1.2⟩
  -- every height of a tile lies in one of the levels
  have level {j : Fin n} {p : Plane} (mem : p ∈ (s j).openSet) : ∃ m < b, (m:ℝ) ≤ p 1 ∧ p 1 ≤ (m:ℝ) + 1 := by
    have bounds := (rect_bounds (inside j ((s j).openSet_subset_closedSet mem))).2
    rcases lt_or_eq_of_le bounds.2 with less | top
    · exact ⟨⌊p 1⌋₊, (Nat.floor_lt bounds.1).mpr less, Nat.floor_le bounds.1, (Nat.lt_floor_add_one _).le⟩
    · have cast : ((b - 1 : ℕ):ℝ) = (b:ℝ) - 1 := by rw [Nat.cast_sub hb, Nat.cast_one]
      exact ⟨b - 1, by omega, by rw [cast, top]; linarith, by rw [cast, top]; linarith⟩
  -- a tile outside the column avoids the open middle of each level
  have beside {j : Fin n} (out : j ∉ column) {m : ℕ} (hm : m < b) {p : Plane} (mem : p ∈ (s j).openSet)
      (lo : (m:ℝ) ≤ p 1) (hi : p 1 ≤ (m:ℝ) + 1) : p 0 ≤ (s (c m)).x - 1/2 ∨ (s (c m)).x + 1/2 ≤ p 0 := by
    by_contra both
    rw [not_or, not_le, not_le] at both
    obtain ⟨ε, pos, move⟩ := open_moves (s j).isOpen_openSet mem ![0, (m:ℝ) + 1/2 - p 1]
    obtain ⟨η, η0, η1, η2⟩ : ∃ η : ℝ, 0 < η ∧ η ≤ 1/2 ∧ η < ε :=
      ⟨min (ε/2) (1/2), lt_min (by linarith) (by norm_num), min_le_right _ _, (min_le_left _ _).trans_lt (by linarith)⟩
    have here := move η (by rw [abs_of_pos η0]; exact η2)
    have there : p + η • (![0, (m:ℝ) + 1/2 - p 1] : Plane) ∈ (s (c m)).openSet := by
      rw [upright_open (tiles m hm).1, (tiles m hm).2]
      have e0 : (p + η • (![0, (m:ℝ) + 1/2 - p 1] : Plane)) 0 = p 0 := by simp
      have e1 : (p + η • (![0, (m:ℝ) + 1/2 - p 1] : Plane)) 1 = p 1 + η * ((m:ℝ) + 1/2 - p 1) := by simp
      rw [e0, e1, abs_lt, abs_lt]
      have one := mul_nonneg (by linarith : 0 ≤ (m:ℝ) + 1 - p 1) (by linarith : 0 ≤ 1 - η)
      have two := mul_nonneg (by linarith : 0 ≤ p 1 - (m:ℝ)) (by linarith : 0 ≤ 1 - η)
      exact ⟨⟨by linarith [both.1], by linarith [both.2]⟩, ⟨by nlinarith, by nlinarith⟩⟩
    have ne : j ≠ c m := fun same => out (by
      rw [same, columnDef]; exact Finset.mem_image_of_mem c (Finset.mem_range.mpr hm))
    exact Set.disjoint_left.mp (apart j (c m) ne) here there
  -- one point is on one side of all the levels that it touches
  have sides {j : Fin n} (out : j ∉ column) {p : Plane} (mem : p ∈ (s j).openSet) :
      (∀ m < b, (m:ℝ) ≤ p 1 → p 1 ≤ (m:ℝ) + 1 → p 0 ≤ (s (c m)).x - 1/2) ∨
      ∀ m < b, (m:ℝ) ≤ p 1 → p 1 ≤ (m:ℝ) + 1 → (s (c m)).x + 1/2 ≤ p 0 := by
    by_contra both
    rw [not_or] at both
    obtain ⟨notLeft, notRight⟩ := both
    push_neg at notLeft notRight
    obtain ⟨m, hm, lo, hi, west⟩ := notLeft
    obtain ⟨m', hm', lo', hi', east⟩ := notRight
    have right := (beside out hm mem lo hi).resolve_left (not_le.mpr west)
    have left := (beside out hm' mem lo' hi').resolve_right (not_le.mpr east)
    have near : m ≤ m' + 1 := by exact_mod_cast lo.trans hi'
    have near' : m' ≤ m + 1 := by exact_mod_cast lo'.trans hi
    rcases (by omega : m = m' ∨ m' = m + 1 ∨ m = m' + 1) with same | same | same
    · rw [same] at right; linarith
    · have link := abs_lt.mp (links m (by omega))
      rw [← same] at link
      linarith [link.1, link.2]
    · have link := abs_lt.mp (links m' (by omega))
      rw [← same] at link
      linarith [link.1, link.2]
  -- the whole tile is on one side
  have whole {j : Fin n} (out : j ∉ column) :
      (∀ p ∈ (s j).openSet, ∀ m < b, (m:ℝ) ≤ p 1 → p 1 ≤ (m:ℝ) + 1 → p 0 ≤ (s (c m)).x - 1/2) ∨
      ∀ p ∈ (s j).openSet, ∀ m < b, (m:ℝ) ≤ p 1 → p 1 ≤ (m:ℝ) + 1 → (s (c m)).x + 1/2 ≤ p 0 := by
    let U : Set Plane := ⋂ m : Fin b, {p | p 1 < (m.val:ℝ) ∨ (m.val:ℝ) + 1 < p 1 ∨ p 0 < (s (c m.val)).x}
    let V : Set Plane := ⋂ m : Fin b, {p | p 1 < (m.val:ℝ) ∨ (m.val:ℝ) + 1 < p 1 ∨ (s (c m.val)).x < p 0}
    have openU : IsOpen U := by
      refine isOpen_iInter_of_finite fun m => ?_
      have one : IsOpen {p : Plane | p 1 < (m.val:ℝ)} := isOpen_lt (by fun_prop) continuous_const
      have two : IsOpen {p : Plane | (m.val:ℝ) + 1 < p 1} := isOpen_lt continuous_const (by fun_prop)
      have three : IsOpen {p : Plane | p 0 < (s (c m.val)).x} := isOpen_lt (by fun_prop) continuous_const
      exact one.union (two.union three)
    have openV : IsOpen V := by
      refine isOpen_iInter_of_finite fun m => ?_
      have one : IsOpen {p : Plane | p 1 < (m.val:ℝ)} := isOpen_lt (by fun_prop) continuous_const
      have two : IsOpen {p : Plane | (m.val:ℝ) + 1 < p 1} := isOpen_lt continuous_const (by fun_prop)
      have three : IsOpen {p : Plane | (s (c m.val)).x < p 0} := isOpen_lt continuous_const (by fun_prop)
      exact one.union (two.union three)
    have inU {p : Plane} (left : ∀ m < b, (m:ℝ) ≤ p 1 → p 1 ≤ (m:ℝ) + 1 → p 0 ≤ (s (c m)).x - 1/2) : p ∈ U := by
      refine Set.mem_iInter.mpr fun m => ?_
      by_cases lo : p 1 < (m.val:ℝ)
      · exact Or.inl lo
      · by_cases hi : (m.val:ℝ) + 1 < p 1
        · exact Or.inr (Or.inl hi)
        · exact Or.inr (Or.inr (by linarith [left m.val m.isLt (not_lt.mp lo) (not_lt.mp hi)]))
    have inV {p : Plane} (right : ∀ m < b, (m:ℝ) ≤ p 1 → p 1 ≤ (m:ℝ) + 1 → (s (c m)).x + 1/2 ≤ p 0) : p ∈ V := by
      refine Set.mem_iInter.mpr fun m => ?_
      by_cases lo : p 1 < (m.val:ℝ)
      · exact Or.inl lo
      · by_cases hi : (m.val:ℝ) + 1 < p 1
        · exact Or.inr (Or.inl hi)
        · exact Or.inr (Or.inr (by linarith [right m.val m.isLt (not_lt.mp lo) (not_lt.mp hi)]))
    by_contra both
    rw [not_or] at both
    obtain ⟨notLeft, notRight⟩ := both
    rw [not_forall] at notLeft notRight
    obtain ⟨p, hp⟩ := notLeft
    obtain ⟨q, hq⟩ := notRight
    rw [Classical.not_imp] at hp hq
    have pRight := (sides out hp.1).resolve_left hp.2
    have qLeft := (sides out hq.1).resolve_right hq.2
    have covered : (s j).openSet ⊆ U ∪ V := fun z hz => (sides out hz).imp inU inV
    obtain ⟨z, hz, zU, zV⟩ := (convex_open (s j)).isPreconnected U V openU openV covered
      ⟨q, hq.1, inU qLeft⟩ ⟨p, hp.1, inV pRight⟩
    obtain ⟨m, hm, lo, hi⟩ := level hz
    rcases Set.mem_iInter.mp zU ⟨m, hm⟩ with bad | bad | west
    · exact absurd lo (not_le.mpr bad)
    · exact absurd hi (not_le.mpr bad)
    · rcases Set.mem_iInter.mp zV ⟨m, hm⟩ with bad | bad | east
      · exact absurd lo (not_le.mpr bad)
      · exact absurd hi (not_le.mpr bad)
      · exact lt_asymm west east
  -- the new places
  let left : Fin n → Prop := fun j =>
    ∀ p ∈ (s j).openSet, ∀ m < b, (m:ℝ) ≤ p 1 → p 1 ≤ (m:ℝ) + 1 → p 0 ≤ (s (c m)).x - 1/2
  let moved : Fin n → USq := fun j => if left j then slide (s j) 0 0 else slide (s j) (-1) 0
  have movedLeft {j : Fin n} (h : left j) : moved j = slide (s j) 0 0 := if_pos h
  have movedRight {j : Fin n} (h : ¬ left j) : moved j = slide (s j) (-1) 0 := if_neg h
  have fits {j : Fin n} (out : j ∉ column) : (moved j).closedSet ⊆ rect ![A - 1, (b:ℝ)] := by
    intro p mem
    by_cases h : left j
    · rw [movedLeft h, slide_closed] at mem
      have bounds : (0 ≤ p 0 - 0 ∧ p 0 - 0 ≤ A) ∧ (0 ≤ p 1 - 0 ∧ p 1 - 0 ≤ (b:ℝ)) := rect_bounds (inside j mem)
      have closed : IsClosed {q : Plane | q 0 ≤ A - 1} := isClosed_le (by fun_prop) continuous_const
      have far : p 0 - 0 ≤ A - 1 := closed_of_open closed (fun q hq => by
        obtain ⟨m, hm, lo, hi⟩ := level hq
        have west := h q hq m hm lo hi
        show q 0 ≤ A - 1
        linarith [(wall hm).2]) mem
      exact mem_rect_pair (by linarith [bounds.1.1]) (by linarith) (by linarith [bounds.2.1]) (by linarith [bounds.2.2])
    · rw [movedRight h, slide_closed] at mem
      have bounds : (0 ≤ p 0 - (-1) ∧ p 0 - (-1) ≤ A) ∧ (0 ≤ p 1 - 0 ∧ p 1 - 0 ≤ (b:ℝ)) := rect_bounds (inside j mem)
      have right := (whole out).resolve_left h
      have closed : IsClosed {q : Plane | 1 ≤ q 0} := isClosed_le continuous_const (by fun_prop)
      have far : 1 ≤ p 0 - (-1) := closed_of_open closed (fun q hq => by
        obtain ⟨m, hm, lo, hi⟩ := level hq
        have east := right q hq m hm lo hi
        show 1 ≤ q 0
        linarith [(wall hm).1]) mem
      exact mem_rect_pair (by linarith) (by linarith [bounds.1.2]) (by linarith [bounds.2.1]) (by linarith [bounds.2.2])
  have cross {i j : Fin n} (hi : left i) (out : j ∉ column) (hj : ¬ left j) :
      Disjoint (slide (s i) 0 0).openSet (slide (s j) (-1) 0).openSet := by
    refine Set.disjoint_left.mpr fun p here there => ?_
    rw [slide_open] at here there
    have right := (whole out).resolve_left hj
    obtain ⟨m, hm, lo, up⟩ := level here
    obtain ⟨ε, pos, move⟩ := open_moves (s i).isOpen_openSet here ![1, 0]
    have shifted := move (ε/2) (by rw [abs_of_pos (by linarith)]; linarith)
    have lo' : (m:ℝ) ≤ p 1 - 0 := lo
    have up' : p 1 - 0 ≤ (m:ℝ) + 1 := up
    have e0 : ((![p 0 - 0, p 1 - 0] : Plane) + (ε/2) • (![1, 0] : Plane)) 0 = p 0 - 0 + ε/2 := by simp
    have e1 : ((![p 0 - 0, p 1 - 0] : Plane) + (ε/2) • (![1, 0] : Plane)) 1 = p 1 - 0 := by simp
    have west := hi _ shifted m hm (by rw [e1]; exact lo') (by rw [e1]; exact up')
    rw [e0] at west
    have east : (s (c m)).x + 1/2 ≤ p 0 - (-1) := right _ there m hm lo' up'
    linarith
  have disjoint {i j : Fin n} (ne : i ≠ j) (outi : i ∉ column) (outj : j ∉ column) :
      Disjoint (moved i).openSet (moved j).openSet := by
    by_cases hi : left i
    · by_cases hj : left j
      · rw [movedLeft hi, movedLeft hj]
        refine Set.disjoint_left.mpr fun p here there => ?_
        rw [slide_open] at here there
        exact Set.disjoint_left.mp (apart i j ne) here there
      · rw [movedLeft hi, movedRight hj]
        exact cross hi outj hj
    · by_cases hj : left j
      · rw [movedRight hi, movedLeft hj]
        exact (cross hj outi hi).symm
      · rw [movedRight hi, movedRight hj]
        refine Set.disjoint_left.mpr fun p here there => ?_
        rw [slide_open] at here there
        exact Set.disjoint_left.mp (apart i j ne) here there
  have outside (k : Fin (n - b)) : columnᶜ.orderEmbOfFin rest k ∉ column :=
    Finset.mem_compl.mp (Finset.orderEmbOfFin_mem _ rest k)
  exact ⟨fun k => moved (columnᶜ.orderEmbOfFin rest k), fun k => fits (outside k), fun k l ne =>
    disjoint (fun same => ne ((columnᶜ.orderEmbOfFin rest).injective same)) (outside k) (outside l)⟩

/-! ### The step from the width `w` to the width `w - 1`, and the theorem from boards for all widths -/

/-- **One side full: the step.** Let `μ` be a light cover of `[0, w] × [0, b]` that charges no vertical line off the sixtieths
and no tilted line. If `w b - 7` unit squares with disjoint interiors lie in `[0, A] × [0, b]` with `A < w`, then
`(w - 1) b - 7` of them fit in `[0, A - 1] × [0, b]`. -/
theorem one_side_step {w b : ℕ} {μ : Measure Plane} (rails : OnRails μ)
    (cover : IsRectCover ![(w:ℝ), (b:ℝ)] μ) (light : μ (rect ![(w:ℝ), (b:ℝ)]) < ((w*b-7 : ℕ) : ENNReal))
    {A : ℝ} (small : A < w) (packed : RectPackable (w*b-7) A b) : RectPackable ((w-1)*b-7) (A-1) b := by
  have hb : 1 ≤ b := by
    rcases Nat.eq_zero_or_pos b with zero | pos
    · have count : w*b-7 = 0 := by simp [zero]
      rw [count, Nat.cast_zero] at light
      exact absurd light (by simp)
    · exact pos
  obtain ⟨s, inside, apart⟩ := packed
  -- a step to the right that puts no vertical edge on a sixtieth
  obtain ⟨bad, badDef⟩ : ∃ bad : Set ℝ, bad = ⋃ i : Fin (w*b-7), ⋃ j : ℤ,
      ({(j:ℝ)/60 - (s i).x + 1/2, (j:ℝ)/60 - (s i).x - 1/2} : Set ℝ) := ⟨_, rfl⟩
  have countable : bad.Countable := by
    rw [badDef]
    exact Set.countable_iUnion fun i => Set.countable_iUnion fun j => ((Set.finite_singleton _).insert _).countable
  obtain ⟨δ, good, range⟩ := (Set.Countable.dense_compl ℝ countable).exists_mem_open isOpen_Ioo
    (Set.nonempty_Ioo.mpr (by linarith : (0:ℝ) < (w:ℝ) - A))
  have δ0 : 0 < δ := range.1
  have δ1 : δ < (w:ℝ) - A := range.2
  have avoid (i : Fin (w*b-7)) (j : ℤ) : δ ≠ (j:ℝ)/60 - (s i).x + 1/2 ∧ δ ≠ (j:ℝ)/60 - (s i).x - 1/2 := by
    constructor
    · intro same
      apply good
      rw [badDef]
      exact Set.mem_iUnion.mpr ⟨i, Set.mem_iUnion.mpr ⟨j, Or.inl same⟩⟩
    · intro same
      apply good
      rw [badDef]
      exact Set.mem_iUnion.mpr ⟨i, Set.mem_iUnion.mpr ⟨j, Or.inr same⟩⟩
  obtain ⟨k, i, reach, top⟩ := column_of_light rails cover light (fun i => slide (s i) δ 0)
    (fun i p mem => by
      have bounds : (0 ≤ p 0 - δ ∧ p 0 - δ ≤ A) ∧ (0 ≤ p 1 - 0 ∧ p 1 - 0 ≤ (b:ℝ)) :=
        rect_bounds (inside i ((slide_closed (s i) δ 0 p).mp mem))
      exact mem_rect_pair (by linarith [bounds.1.1]) (by linarith [bounds.1.2]) (by linarith [bounds.2.1])
        (by linarith [bounds.2.2]))
    (fun i _ j => ⟨fun same => (avoid i j).1 (by
        have value : (s i).x + δ - 1/2 = (j:ℝ)/60 := same
        linarith), fun same => (avoid i j).2 (by
        have value : (s i).x + δ + 1/2 = (j:ℝ)/60 := same
        linarith)⟩)
    (fun i j ne => Set.disjoint_left.mpr fun p here there =>
      Set.disjoint_left.mp (apart i j ne) ((slide_open (s i) δ 0 p).mp here) ((slide_open (s j) δ 0 p).mp there))
  obtain ⟨c, tiles, links, last⟩ := reach.chain
  have tilesOld (m : ℕ) (hm : m ≤ k) : Upright (s (c m)) ∧ (s (c m)).y = (m:ℝ) + 1/2 := by
    obtain ⟨up, height⟩ := tiles m hm
    have value : (s (c m)).y + 0 = (m:ℝ) + 1/2 := height
    exact ⟨up, by linarith⟩
  have linksOld (m : ℕ) (hm : m < k) : |(s (c m)).x - (s (c (m+1))).x| < 1 := by
    have value : |((s (c m)).x + δ) - ((s (c (m+1))).x + δ)| < 1 := links m hm
    rwa [add_sub_add_right_eq_sub] at value
  -- the last tile of the chain stands at the ceiling, so the chain has exactly `b` tiles
  have height : (s i).y + 0 = (k:ℝ) + 1/2 := reach.level
  have reached : (b:ℝ) ≤ (s i).y + 0 + 1/2 := top
  have most : (s i).y + 1/2 ≤ (b:ℝ) := by
    have up : Upright (s i) := by rw [← last]; exact (tilesOld k le_rfl).1
    have roof : (![(s i).x, (s i).y + 1/2] : Plane) ∈ (s i).closedSet := by
      rw [upright_closed up]
      show |(s i).x - (s i).x| ≤ 1/2 ∧ |(s i).y + 1/2 - (s i).y| ≤ 1/2
      rw [abs_le, abs_le]
      exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩
    exact (rect_bounds (inside i roof)).2.2
  have count : k + 1 = b := by
    have real : (k:ℝ) + 1 = b := by linarith
    exact_mod_cast real
  have found := remove_column hb s inside apart c (fun m hm => tilesOld m (by omega)) (fun m hm => linksOld m (by omega))
  have number : w*b - 7 - b = (w-1)*b - 7 := by
    rw [Nat.sub_mul, one_mul]
    omega
  rwa [number] at found

/-- A unit square needs the width one. -/
theorem width_of_tile {tile : USq} {A B : ℝ} (inside : tile.closedSet ⊆ rect ![A, B]) : 1 ≤ A := by
  have corner (a b : ℝ) (ha : |a| ≤ 1/2) (hb : |b| ≤ 1/2) :
      0 ≤ tile.x + a * Real.cos tile.angle - b * Real.sin tile.angle ∧
        tile.x + a * Real.cos tile.angle - b * Real.sin tile.angle ≤ A := by
    have mem : (![tile.x + a * Real.cos tile.angle - b * Real.sin tile.angle,
        tile.y + a * Real.sin tile.angle + b * Real.cos tile.angle] : Plane) ∈ tile.closedSet :=
      (USq.mem_closedSet_iff_exists tile _).mpr ⟨a, b, ha, hb, rfl, rfl⟩
    exact (rect_bounds (inside mem)).1
  have half : |(1/2:ℝ)| ≤ 1/2 := (abs_of_pos (by norm_num)).le
  have half' : |(-(1/2):ℝ)| ≤ 1/2 := by rw [abs_neg]; exact half
  have p1 := corner (1/2) (-(1/2)) half half'
  have p2 := corner (-(1/2)) (1/2) half' half
  have p3 := corner (1/2) (1/2) half half
  have p4 := corner (-(1/2)) (-(1/2)) half' half'
  have unit := Real.sin_sq_add_cos_sq tile.angle
  have h1 : Real.cos tile.angle + Real.sin tile.angle ≤ A := by linarith [p1.2, p2.1]
  have h2 : -A ≤ Real.cos tile.angle + Real.sin tile.angle := by linarith [p2.2, p1.1]
  have h3 : Real.cos tile.angle - Real.sin tile.angle ≤ A := by linarith [p3.2, p4.1]
  have h4 : -A ≤ Real.cos tile.angle - Real.sin tile.angle := by linarith [p4.2, p3.1]
  by_contra less
  have less := not_le.mp less
  have q1 := sq_le_sq' h2 h1
  have q2 := sq_le_sq' h4 h3
  have nonneg : 0 ≤ A := by linarith
  have q3 : A^2 < 1 := by nlinarith
  nlinarith

/-- **The height full, from boards for all widths.** Let `b ≥ 8` and let every `[0, w] × [0, b]`, `2 ≤ w ≤ a`, have a cover
of mass below `w b - 7` that charges no vertical line off the sixtieths and no tilted line. Then `a b - 7` unit squares with
pairwise disjoint interiors, any rotations, lie in `[0, A] × [0, b]` only if `a ≤ A`. -/
theorem strong_of_boards {a b : ℕ} (ha : 1 ≤ a) (hb : 8 ≤ b)
    (boards : ∀ w : ℕ, 2 ≤ w → w ≤ a → ∃ μ : Measure Plane, OnRails μ ∧ IsRectCover ![(w:ℝ), (b:ℝ)] μ ∧
      μ (rect ![(w:ℝ), (b:ℝ)]) < ((w*b-7 : ℕ) : ENNReal))
    {A : ℝ} (packed : RectPackable (a*b-7) A b) : (a:ℝ) ≤ A := by
  induction a, ha using Nat.le_induction generalizing A with
  | base =>
    obtain ⟨s, inside, -⟩ := packed
    have index : 0 < 1*b-7 := by omega
    have width := width_of_tile (inside ⟨0, index⟩)
    rw [Nat.cast_one]
    exact width
  | succ a ha ih =>
    by_contra less
    obtain ⟨μ, rails, cover, light⟩ := boards (a+1) (by omega) le_rfl
    have next := one_side_step rails cover light (not_le.mp less) packed
    rw [Nat.add_sub_cancel] at next
    have bound : (a:ℝ) ≤ A - 1 := by
      apply ih
      · exact fun w low high => boards w low (by omega)
      · exact next
    apply less
    push_cast
    linarith

#print axioms tilted_contact
#print axioms upright_contact
#print axioms paid_without_edge
#print axioms column_of_light
#print axioms remove_column
#print axioms one_side_step
#print axioms strong_of_boards

end SqPack.O1
