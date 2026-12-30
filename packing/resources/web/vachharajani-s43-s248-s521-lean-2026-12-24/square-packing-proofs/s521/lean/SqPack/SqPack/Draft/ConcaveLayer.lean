import SqPack.Basic

/-!
# The geometric lemmas of the "concave layer bound" (round 13, target `IsOptimal 190 14`)

A draft file (not imported by the project root; it closes no cell).  It holds the first, purely geometric part of a
pose-box bound that is simple enough to be proved sound in Lean (see `NOTES.md`, round 13, section 2):

* `USq.mem_closedSet_of_hchord` : a point `(ξ, y0)` of a horizontal line lies in the closed unit square with centre
  `(x, y)` and angle `θ` (`cos θ > 0`, `sin θ > 0`) as soon as `ξ - x` lies between the two chord ends
  `max ((-1/2 - d s)/c) ((d c - 1/2)/s)` and `min ((1/2 - d s)/c) ((d c + 1/2)/s)`, `d = y0 - y`;
* `USq.mem_closedSet_of_vchord` : the same for a vertical line `x = x0`;
* `USq.hchord_subset`, `USq.vchord_subset` : the interval forms (what a segment measure will use);
* `USq.closedSet_rot` : turning a square by a quarter turn does not change its closed set (so every square has an
  angle in `[0, π/2)`).
-/

set_option linter.style.longLine false

noncomputable section

namespace SqPack

namespace USq

/-- Horizontal chord: `(ξ, y0)` is in the closed square when `ξ - x` is between the four edge bounds. -/
theorem mem_closedSet_of_hchord {q : USq} {y0 ξ : ℝ}
    (hc : 0 < Real.cos q.angle) (hs : 0 < Real.sin q.angle)
    (h1 : (-1 / 2 - (y0 - q.y) * Real.sin q.angle) / Real.cos q.angle ≤ ξ - q.x)
    (h2 : ((y0 - q.y) * Real.cos q.angle - 1 / 2) / Real.sin q.angle ≤ ξ - q.x)
    (h3 : ξ - q.x ≤ (1 / 2 - (y0 - q.y) * Real.sin q.angle) / Real.cos q.angle)
    (h4 : ξ - q.x ≤ ((y0 - q.y) * Real.cos q.angle + 1 / 2) / Real.sin q.angle) :
    (![ξ, y0] : Plane) ∈ q.closedSet := by
  rw [div_le_iff₀ hc] at h1
  rw [div_le_iff₀ hs] at h2
  rw [le_div_iff₀ hc] at h3
  rw [le_div_iff₀ hs] at h4
  show |(ξ - q.x) * Real.cos q.angle + (y0 - q.y) * Real.sin q.angle| ≤ 1 / 2 ∧
    |-(ξ - q.x) * Real.sin q.angle + (y0 - q.y) * Real.cos q.angle| ≤ 1 / 2
  constructor
  · rw [abs_le]; constructor <;> linarith
  · rw [abs_le]; constructor <;> linarith

/-- Vertical chord: `(x0, η)` is in the closed square when `η - y` is between the four edge bounds. -/
theorem mem_closedSet_of_vchord {q : USq} {x0 η : ℝ}
    (hc : 0 < Real.cos q.angle) (hs : 0 < Real.sin q.angle)
    (h1 : (-1 / 2 - (x0 - q.x) * Real.cos q.angle) / Real.sin q.angle ≤ η - q.y)
    (h2 : ((x0 - q.x) * Real.sin q.angle - 1 / 2) / Real.cos q.angle ≤ η - q.y)
    (h3 : η - q.y ≤ (1 / 2 - (x0 - q.x) * Real.cos q.angle) / Real.sin q.angle)
    (h4 : η - q.y ≤ ((x0 - q.x) * Real.sin q.angle + 1 / 2) / Real.cos q.angle) :
    (![x0, η] : Plane) ∈ q.closedSet := by
  rw [div_le_iff₀ hs] at h1
  rw [div_le_iff₀ hc] at h2
  rw [le_div_iff₀ hs] at h3
  rw [le_div_iff₀ hc] at h4
  show |(x0 - q.x) * Real.cos q.angle + (η - q.y) * Real.sin q.angle| ≤ 1 / 2 ∧
    |-(x0 - q.x) * Real.sin q.angle + (η - q.y) * Real.cos q.angle| ≤ 1 / 2
  constructor
  · rw [abs_le]; constructor <;> linarith
  · rw [abs_le]; constructor <;> linarith

/-- The left end of the chord of `q` on the horizontal line `y = y0`, measured from the centre. -/
def hLeft (q : USq) (y0 : ℝ) : ℝ :=
  max ((-1 / 2 - (y0 - q.y) * Real.sin q.angle) / Real.cos q.angle)
    (((y0 - q.y) * Real.cos q.angle - 1 / 2) / Real.sin q.angle)

/-- The right end of the chord of `q` on the horizontal line `y = y0`, measured from the centre. -/
def hRight (q : USq) (y0 : ℝ) : ℝ :=
  min ((1 / 2 - (y0 - q.y) * Real.sin q.angle) / Real.cos q.angle)
    (((y0 - q.y) * Real.cos q.angle + 1 / 2) / Real.sin q.angle)

/-- The lower end of the chord of `q` on the vertical line `x = x0`, measured from the centre. -/
def vLow (q : USq) (x0 : ℝ) : ℝ :=
  max ((-1 / 2 - (x0 - q.x) * Real.cos q.angle) / Real.sin q.angle)
    (((x0 - q.x) * Real.sin q.angle - 1 / 2) / Real.cos q.angle)

/-- The upper end of the chord of `q` on the vertical line `x = x0`, measured from the centre. -/
def vHigh (q : USq) (x0 : ℝ) : ℝ :=
  min ((1 / 2 - (x0 - q.x) * Real.cos q.angle) / Real.sin q.angle)
    (((x0 - q.x) * Real.sin q.angle + 1 / 2) / Real.cos q.angle)

/-- Every point of the horizontal line `y = y0` between the two chord ends is in the closed square. -/
theorem hchord_subset (q : USq) (y0 : ℝ) (hc : 0 < Real.cos q.angle) (hs : 0 < Real.sin q.angle) :
    Set.Icc (q.x + q.hLeft y0) (q.x + q.hRight y0) ⊆ {ξ : ℝ | (![ξ, y0] : Plane) ∈ q.closedSet} := by
  intro ξ hξ
  obtain ⟨lower, upper⟩ := hξ
  have a1 := le_max_left ((-1 / 2 - (y0 - q.y) * Real.sin q.angle) / Real.cos q.angle)
    (((y0 - q.y) * Real.cos q.angle - 1 / 2) / Real.sin q.angle)
  have a2 := le_max_right ((-1 / 2 - (y0 - q.y) * Real.sin q.angle) / Real.cos q.angle)
    (((y0 - q.y) * Real.cos q.angle - 1 / 2) / Real.sin q.angle)
  have a3 := min_le_left ((1 / 2 - (y0 - q.y) * Real.sin q.angle) / Real.cos q.angle)
    (((y0 - q.y) * Real.cos q.angle + 1 / 2) / Real.sin q.angle)
  have a4 := min_le_right ((1 / 2 - (y0 - q.y) * Real.sin q.angle) / Real.cos q.angle)
    (((y0 - q.y) * Real.cos q.angle + 1 / 2) / Real.sin q.angle)
  unfold hLeft at lower
  unfold hRight at upper
  exact mem_closedSet_of_hchord hc hs (by linarith) (by linarith) (by linarith) (by linarith)

/-- Every point of the vertical line `x = x0` between the two chord ends is in the closed square. -/
theorem vchord_subset (q : USq) (x0 : ℝ) (hc : 0 < Real.cos q.angle) (hs : 0 < Real.sin q.angle) :
    Set.Icc (q.y + q.vLow x0) (q.y + q.vHigh x0) ⊆ {η : ℝ | (![x0, η] : Plane) ∈ q.closedSet} := by
  intro η hη
  obtain ⟨lower, upper⟩ := hη
  have a1 := le_max_left ((-1 / 2 - (x0 - q.x) * Real.cos q.angle) / Real.sin q.angle)
    (((x0 - q.x) * Real.sin q.angle - 1 / 2) / Real.cos q.angle)
  have a2 := le_max_right ((-1 / 2 - (x0 - q.x) * Real.cos q.angle) / Real.sin q.angle)
    (((x0 - q.x) * Real.sin q.angle - 1 / 2) / Real.cos q.angle)
  have a3 := min_le_left ((1 / 2 - (x0 - q.x) * Real.cos q.angle) / Real.sin q.angle)
    (((x0 - q.x) * Real.sin q.angle + 1 / 2) / Real.cos q.angle)
  have a4 := min_le_right ((1 / 2 - (x0 - q.x) * Real.cos q.angle) / Real.sin q.angle)
    (((x0 - q.x) * Real.sin q.angle + 1 / 2) / Real.cos q.angle)
  unfold vLow at lower
  unfold vHigh at upper
  exact mem_closedSet_of_vchord hc hs (by linarith) (by linarith) (by linarith) (by linarith)

/-- A quarter turn does not change the closed square. -/
theorem closedSet_rot (q : USq) : (USq.mk q.x q.y (q.angle + Real.pi / 2)).closedSet = q.closedSet := by
  ext p
  show |(p 0 - q.x) * Real.cos (q.angle + Real.pi / 2) + (p 1 - q.y) * Real.sin (q.angle + Real.pi / 2)| ≤ 1 / 2 ∧
      |-(p 0 - q.x) * Real.sin (q.angle + Real.pi / 2) + (p 1 - q.y) * Real.cos (q.angle + Real.pi / 2)| ≤ 1 / 2 ↔
    |(p 0 - q.x) * Real.cos q.angle + (p 1 - q.y) * Real.sin q.angle| ≤ 1 / 2 ∧
      |-(p 0 - q.x) * Real.sin q.angle + (p 1 - q.y) * Real.cos q.angle| ≤ 1 / 2
  rw [Real.cos_add_pi_div_two, Real.sin_add_pi_div_two]
  constructor
  · rintro ⟨first, second⟩
    rw [abs_le] at first second
    constructor
    · rw [abs_le]; constructor <;> linarith [second.1, second.2]
    · rw [abs_le]; constructor <;> linarith [first.1, first.2]
  · rintro ⟨first, second⟩
    rw [abs_le] at first second
    constructor
    · rw [abs_le]; constructor <;> linarith [second.1, second.2]
    · rw [abs_le]; constructor <;> linarith [first.1, first.2]

end USq

end SqPack
