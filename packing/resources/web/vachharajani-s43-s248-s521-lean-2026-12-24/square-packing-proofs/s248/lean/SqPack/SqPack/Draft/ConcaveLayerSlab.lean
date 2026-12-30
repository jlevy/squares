import SqPack.Draft.ConcaveLayerArc

/-!
# The concave layer bound: THE SLAB BOX THEOREM (round 13, draft; it closes no cell)

An `Arc` is an arc of the unit circle inside the open first quadrant, from `A = (cA, sA)` to `B = (cB, sB)`, with a
number `K ≥ 1`, `K² (1 + A·B) ≥ 2`; `kappa = (K - 1)/(2K)`.  `upGen` / `dnGen` are the enclosures of the chord ends
that hold for every square whose `(cos, sin)` lies on the arc (`up_le_hRight`, `hLeft_le_dn`, `up_le_vHigh`,
`vLow_le_dn`, all from `arc_linear_nonneg`); they are minima / maxima of four functions affine in the centre
coordinate, hence concave / convex.

`slab_box_mass_ge` : for lists of layers with heights `≥ 0`, an arc, a rectangle `[x1, x2] × [y1, y2]`: EVERY closed
unit square with centre in the rectangle and `(cos, sin)` on the arc has board mass at least the least of the four
corner values of an explicit sum (`boxSum` of the arc's enclosures).  A checker has to evaluate these four numbers.
-/

set_option linter.style.longLine false

open MeasureTheory

noncomputable section

namespace SqPack

/-- `(a + b (p - y)) / c`: affine in `y`. -/
def aff (a b c p y : ℝ) : ℝ := (a + b * (p - y)) / c

theorem concaveOn_aff (a b c p : ℝ) : ConcaveOn ℝ Set.univ (aff a b c p) := by
  refine ⟨convex_univ, fun x _ y _ t u _ _ htu => le_of_eq ?_⟩
  have hu : u = 1 - t := by linarith
  subst hu
  simp only [aff, smul_eq_mul]
  ring

theorem convexOn_aff (a b c p : ℝ) : ConvexOn ℝ Set.univ (aff a b c p) := by
  refine ⟨convex_univ, fun x _ y _ t u _ _ htu => le_of_eq ?_⟩
  have hu : u = 1 - t := by linarith
  subst hu
  simp only [aff, smul_eq_mul]
  ring

/-- Lower enclosure of a right / upper chord end over an arc with ends `(c1, s1)`, `(c2, s2)`. -/
def upGen (k c1 s1 c2 s2 p y : ℝ) : ℝ :=
  min (min (aff (1 / 2 - k) (-s1) c1 p y) (aff (1 / 2 - k) (-s2) c2 p y))
    (min (aff (1 / 2 - k) c1 s1 p y) (aff (1 / 2 - k) c2 s2 p y))

/-- Upper enclosure of a left / lower chord end over an arc with ends `(c1, s1)`, `(c2, s2)`. -/
def dnGen (k c1 s1 c2 s2 p y : ℝ) : ℝ :=
  max (max (aff (k - 1 / 2) (-s1) c1 p y) (aff (k - 1 / 2) (-s2) c2 p y))
    (max (aff (k - 1 / 2) c1 s1 p y) (aff (k - 1 / 2) c2 s2 p y))

theorem concaveOn_upGen (k c1 s1 c2 s2 p : ℝ) : ConcaveOn ℝ Set.univ (upGen k c1 s1 c2 s2 p) :=
  ((concaveOn_aff (1 / 2 - k) (-s1) c1 p).inf (concaveOn_aff (1 / 2 - k) (-s2) c2 p)).inf
    ((concaveOn_aff (1 / 2 - k) c1 s1 p).inf (concaveOn_aff (1 / 2 - k) c2 s2 p))

theorem convexOn_dnGen (k c1 s1 c2 s2 p : ℝ) : ConvexOn ℝ Set.univ (dnGen k c1 s1 c2 s2 p) :=
  ((convexOn_aff (k - 1 / 2) (-s1) c1 p).sup (convexOn_aff (k - 1 / 2) (-s2) c2 p)).sup
    ((convexOn_aff (k - 1 / 2) c1 s1 p).sup (convexOn_aff (k - 1 / 2) c2 s2 p))

/-- An arc of the unit circle inside the open first quadrant, from `A` to `B`, with its number `K`. -/
structure Arc where
  /-- cosine of the first end -/
  cA : ℝ
  /-- sine of the first end -/
  sA : ℝ
  /-- cosine of the second end -/
  cB : ℝ
  /-- sine of the second end -/
  sB : ℝ
  /-- the bound of `lam + mu` -/
  K : ℝ
  unitA : cA ^ 2 + sA ^ 2 = 1
  unitB : cB ^ 2 + sB ^ 2 = 1
  cA_pos : 0 < cA
  sA_pos : 0 < sA
  cB_pos : 0 < cB
  sB_pos : 0 < sB
  cross : 0 < cA * sB - sA * cB
  one_le_K : 1 ≤ K
  K_sq : 2 ≤ K ^ 2 * (1 + (cA * cB + sA * sB))

/-- The loss of the arc. -/
def Arc.kappa (a : Arc) : ℝ := (a.K - 1) / (2 * a.K)

/-- The angle of the square `q` lies on the arc (and in the open first quadrant). -/
def Arc.Holds (a : Arc) (q : USq) : Prop :=
  0 < Real.cos q.angle ∧ 0 < Real.sin q.angle ∧
    0 ≤ a.cA * Real.sin q.angle - a.sA * Real.cos q.angle ∧
    0 ≤ Real.cos q.angle * a.sB - Real.sin q.angle * a.cB

/-- The arc lemma at the square `q`. -/
theorem Arc.nonneg (a : Arc) {q : USq} (on : a.Holds q) {p r : ℝ}
    (fA : a.kappa ≤ p * a.cA + r * a.sA + 1 / 2) (fB : a.kappa ≤ p * a.cB + r * a.sB + 1 / 2) :
    0 ≤ p * Real.cos q.angle + r * Real.sin q.angle + 1 / 2 :=
  arc_linear_nonneg a.unitA a.unitB (Real.cos_sq_add_sin_sq q.angle) a.cross on.2.2.1 on.2.2.2
    a.one_le_K a.K_sq fA fB

theorem Arc.up_le_hRight (a : Arc) {q : USq} (on : a.Holds q) (y0 : ℝ) :
    upGen a.kappa a.cA a.sA a.cB a.sB y0 q.y ≤ q.hRight y0 := by
  have hc := on.1
  have hs := on.2.1
  set m := upGen a.kappa a.cA a.sA a.cB a.sB y0 q.y with hm
  have m1 : m ≤ aff (1 / 2 - a.kappa) (-a.sA) a.cA y0 q.y := (min_le_left _ _).trans (min_le_left _ _)
  have m2 : m ≤ aff (1 / 2 - a.kappa) (-a.sB) a.cB y0 q.y := (min_le_left _ _).trans (min_le_right _ _)
  have m3 : m ≤ aff (1 / 2 - a.kappa) a.cA a.sA y0 q.y := (min_le_right _ _).trans (min_le_left _ _)
  have m4 : m ≤ aff (1 / 2 - a.kappa) a.cB a.sB y0 q.y := (min_le_right _ _).trans (min_le_right _ _)
  unfold aff at m1 m2 m3 m4
  rw [le_div_iff₀ a.cA_pos] at m1
  rw [le_div_iff₀ a.cB_pos] at m2
  rw [le_div_iff₀ a.sA_pos] at m3
  rw [le_div_iff₀ a.sB_pos] at m4
  unfold USq.hRight
  apply le_min
  · rw [le_div_iff₀ hc]
    have key := a.nonneg on (p := -m) (r := -(y0 - q.y)) (by linarith) (by linarith)
    linarith
  · rw [le_div_iff₀ hs]
    have key := a.nonneg on (p := y0 - q.y) (r := -m) (by linarith) (by linarith)
    linarith

theorem Arc.hLeft_le_dn (a : Arc) {q : USq} (on : a.Holds q) (y0 : ℝ) :
    q.hLeft y0 ≤ dnGen a.kappa a.cA a.sA a.cB a.sB y0 q.y := by
  have hc := on.1
  have hs := on.2.1
  set m := dnGen a.kappa a.cA a.sA a.cB a.sB y0 q.y with hm
  have m1 : aff (a.kappa - 1 / 2) (-a.sA) a.cA y0 q.y ≤ m := (le_max_left _ _).trans (le_max_left _ _)
  have m2 : aff (a.kappa - 1 / 2) (-a.sB) a.cB y0 q.y ≤ m := (le_max_right _ _).trans (le_max_left _ _)
  have m3 : aff (a.kappa - 1 / 2) a.cA a.sA y0 q.y ≤ m := (le_max_left _ _).trans (le_max_right _ _)
  have m4 : aff (a.kappa - 1 / 2) a.cB a.sB y0 q.y ≤ m := (le_max_right _ _).trans (le_max_right _ _)
  unfold aff at m1 m2 m3 m4
  rw [div_le_iff₀ a.cA_pos] at m1
  rw [div_le_iff₀ a.cB_pos] at m2
  rw [div_le_iff₀ a.sA_pos] at m3
  rw [div_le_iff₀ a.sB_pos] at m4
  unfold USq.hLeft
  apply max_le
  · rw [div_le_iff₀ hc]
    have key := a.nonneg on (p := m) (r := y0 - q.y) (by linarith) (by linarith)
    linarith
  · rw [div_le_iff₀ hs]
    have key := a.nonneg on (p := -(y0 - q.y)) (r := m) (by linarith) (by linarith)
    linarith

theorem Arc.up_le_vHigh (a : Arc) {q : USq} (on : a.Holds q) (x0 : ℝ) :
    upGen a.kappa a.sA a.cA a.sB a.cB x0 q.x ≤ q.vHigh x0 := by
  have hc := on.1
  have hs := on.2.1
  set m := upGen a.kappa a.sA a.cA a.sB a.cB x0 q.x with hm
  have m1 : m ≤ aff (1 / 2 - a.kappa) (-a.cA) a.sA x0 q.x := (min_le_left _ _).trans (min_le_left _ _)
  have m2 : m ≤ aff (1 / 2 - a.kappa) (-a.cB) a.sB x0 q.x := (min_le_left _ _).trans (min_le_right _ _)
  have m3 : m ≤ aff (1 / 2 - a.kappa) a.sA a.cA x0 q.x := (min_le_right _ _).trans (min_le_left _ _)
  have m4 : m ≤ aff (1 / 2 - a.kappa) a.sB a.cB x0 q.x := (min_le_right _ _).trans (min_le_right _ _)
  unfold aff at m1 m2 m3 m4
  rw [le_div_iff₀ a.sA_pos] at m1
  rw [le_div_iff₀ a.sB_pos] at m2
  rw [le_div_iff₀ a.cA_pos] at m3
  rw [le_div_iff₀ a.cB_pos] at m4
  unfold USq.vHigh
  apply le_min
  · rw [le_div_iff₀ hs]
    have key := a.nonneg on (p := -(x0 - q.x)) (r := -m) (by linarith) (by linarith)
    linarith
  · rw [le_div_iff₀ hc]
    have key := a.nonneg on (p := -m) (r := x0 - q.x) (by linarith) (by linarith)
    linarith

theorem Arc.vLow_le_dn (a : Arc) {q : USq} (on : a.Holds q) (x0 : ℝ) :
    q.vLow x0 ≤ dnGen a.kappa a.sA a.cA a.sB a.cB x0 q.x := by
  have hc := on.1
  have hs := on.2.1
  set m := dnGen a.kappa a.sA a.cA a.sB a.cB x0 q.x with hm
  have m1 : aff (a.kappa - 1 / 2) (-a.cA) a.sA x0 q.x ≤ m := (le_max_left _ _).trans (le_max_left _ _)
  have m2 : aff (a.kappa - 1 / 2) (-a.cB) a.sB x0 q.x ≤ m := (le_max_right _ _).trans (le_max_left _ _)
  have m3 : aff (a.kappa - 1 / 2) a.sA a.cA x0 q.x ≤ m := (le_max_left _ _).trans (le_max_right _ _)
  have m4 : aff (a.kappa - 1 / 2) a.sB a.cB x0 q.x ≤ m := (le_max_right _ _).trans (le_max_right _ _)
  unfold aff at m1 m2 m3 m4
  rw [div_le_iff₀ a.sA_pos] at m1
  rw [div_le_iff₀ a.sB_pos] at m2
  rw [div_le_iff₀ a.cA_pos] at m3
  rw [div_le_iff₀ a.cB_pos] at m4
  unfold USq.vLow
  apply max_le
  · rw [div_le_iff₀ hs]
    have key := a.nonneg on (p := x0 - q.x) (r := m) (by linarith) (by linarith)
    linarith
  · rw [div_le_iff₀ hc]
    have key := a.nonneg on (p := m) (r := -(x0 - q.x)) (by linarith) (by linarith)
    linarith

/-- The enclosure of a horizontal layer over the arc. -/
def Arc.enclH (a : Arc) (l : Layer) : Encl :=
  ⟨l.pos, l.lo, l.hi, l.height, upGen a.kappa a.cA a.sA a.cB a.sB l.pos, dnGen a.kappa a.cA a.sA a.cB a.sB l.pos⟩

/-- The enclosure of a vertical layer over the arc. -/
def Arc.enclV (a : Arc) (l : Layer) : Encl :=
  ⟨l.pos, l.lo, l.hi, l.height, upGen a.kappa a.sA a.cA a.sB a.cB l.pos, dnGen a.kappa a.sA a.cA a.sB a.cB l.pos⟩

/-- THE SLAB BOX THEOREM. -/
theorem slab_box_mass_ge (a : Arc) (hor ver : List Layer) (hh : ∀ l ∈ hor, 0 ≤ l.height)
    (vh : ∀ l ∈ ver, 0 ≤ l.height) {x1 x2 y1 y2 : ℝ} (q : USq) (on : a.Holds q)
    (hx : q.x ∈ Set.Icc x1 x2) (hy : q.y ∈ Set.Icc y1 y2) :
    ENNReal.ofReal (min (min (boxSum (hor.map a.enclH) (ver.map a.enclV) x1 y1)
          (boxSum (hor.map a.enclH) (ver.map a.enclV) x1 y2))
        (min (boxSum (hor.map a.enclH) (ver.map a.enclV) x2 y1)
          (boxSum (hor.map a.enclH) (ver.map a.enclV) x2 y2))) ≤
      (hBoard hor + vBoard ver) q.closedSet := by
  have backH : (hor.map a.enclH).map Encl.layer = hor := by
    rw [List.map_map]
    exact List.map_id'' (fun l => rfl) hor
  have backV : (ver.map a.enclV).map Encl.layer = ver := by
    rw [List.map_map]
    exact List.map_id'' (fun l => rfl) ver
  have hgood : ∀ e ∈ hor.map a.enclH, e.Good := by
    intro e he
    obtain ⟨l, hl, rfl⟩ := List.mem_map.mp he
    exact And.intro (hh l hl) (And.intro (concaveOn_upGen _ _ _ _ _ _) (convexOn_dnGen _ _ _ _ _ _))
  have vgood : ∀ e ∈ ver.map a.enclV, e.Good := by
    intro e he
    obtain ⟨l, hl, rfl⟩ := List.mem_map.mp he
    exact And.intro (vh l hl) (And.intro (concaveOn_upGen _ _ _ _ _ _) (convexOn_dnGen _ _ _ _ _ _))
  have hencl : ∀ e ∈ hor.map a.enclH, e.up q.y ≤ q.hRight e.pos ∧ q.hLeft e.pos ≤ e.dn q.y := by
    intro e he
    obtain ⟨l, -, rfl⟩ := List.mem_map.mp he
    exact ⟨a.up_le_hRight on l.pos, a.hLeft_le_dn on l.pos⟩
  have vencl : ∀ e ∈ ver.map a.enclV, e.up q.x ≤ q.vHigh e.pos ∧ q.vLow e.pos ≤ e.dn q.x := by
    intro e he
    obtain ⟨l, -, rfl⟩ := List.mem_map.mp he
    exact ⟨a.up_le_vHigh on l.pos, a.vLow_le_dn on l.pos⟩
  have main := box_mass_ge (hor.map a.enclH) (ver.map a.enclV) hgood vgood q on.1 on.2.1 hx hy hencl vencl
  rw [backH, backV] at main
  exact main

end SqPack
