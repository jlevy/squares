import SqPack.Draft.FundedSymBase
import SqPack.Draft.FundedArcs
import SqPack.Draft.ConcaveLayerTurn

/-!
# The symmetry fold of the pose domain (round 15, draft; it closes no cell)

For a measure `μ` on the plane that is invariant under the two mirrors `flipY` and `swapP` (on measurable sets):

* `closedSet_flipTile`, `closedSet_swapTile` : the mirror image of a closed unit square is a closed unit square;
* `flipTile_box`, `swapTile_box` : it stays inside `[0, 14]²`;
* `fold_pose` : every unit square inside `[0, 14]²` has the same mass as one inside `[0, 14]²` with its centre
  in the quadrant `x ≤ 7`, `y ≤ 7` and an angle with `0 ≤ sin ≤ cos`;
* `halfAngle_closed` : such an angle is `cos = circC t`, `sin = circS t` for one `t ∈ [0, 7/16]`.

Nothing here knows the board: the invariance of the funded board is `FundedSym.lean`.
-/

set_option linter.style.longLine false

open MeasureTheory Set

noncomputable section

namespace SqPack.Funded

theorem closedSet_flipTile (T : USq) : (flipTile T).closedSet = flipY ⁻¹' T.closedSet := by
  ext p
  show |(p 0 - T.x) * Real.cos (-T.angle) + (p 1 - (14 - T.y)) * Real.sin (-T.angle)| ≤ 1 / 2 ∧
      |-(p 0 - T.x) * Real.sin (-T.angle) + (p 1 - (14 - T.y)) * Real.cos (-T.angle)| ≤ 1 / 2 ↔
    |(p 0 - T.x) * Real.cos T.angle + (14 - p 1 - T.y) * Real.sin T.angle| ≤ 1 / 2 ∧
      |-(p 0 - T.x) * Real.sin T.angle + (14 - p 1 - T.y) * Real.cos T.angle| ≤ 1 / 2
  rw [Real.cos_neg, Real.sin_neg]
  have e1 : (p 0 - T.x) * Real.cos T.angle + (p 1 - (14 - T.y)) * -Real.sin T.angle =
      (p 0 - T.x) * Real.cos T.angle + (14 - p 1 - T.y) * Real.sin T.angle := by ring
  have e2 : -(p 0 - T.x) * -Real.sin T.angle + (p 1 - (14 - T.y)) * Real.cos T.angle =
      -(-(p 0 - T.x) * Real.sin T.angle + (14 - p 1 - T.y) * Real.cos T.angle) := by ring
  rw [e1, e2, abs_neg]

theorem closedSet_swapTile (T : USq) : (swapTile T).closedSet = swapP ⁻¹' T.closedSet := by
  ext p
  show |(p 0 - T.y) * Real.cos (Real.pi / 2 - T.angle) + (p 1 - T.x) * Real.sin (Real.pi / 2 - T.angle)| ≤ 1 / 2 ∧
      |-(p 0 - T.y) * Real.sin (Real.pi / 2 - T.angle) + (p 1 - T.x) * Real.cos (Real.pi / 2 - T.angle)| ≤ 1 / 2 ↔
    |(p 1 - T.x) * Real.cos T.angle + (p 0 - T.y) * Real.sin T.angle| ≤ 1 / 2 ∧
      |-(p 1 - T.x) * Real.sin T.angle + (p 0 - T.y) * Real.cos T.angle| ≤ 1 / 2
  rw [Real.cos_pi_div_two_sub, Real.sin_pi_div_two_sub]
  have e1 : (p 0 - T.y) * Real.sin T.angle + (p 1 - T.x) * Real.cos T.angle =
      (p 1 - T.x) * Real.cos T.angle + (p 0 - T.y) * Real.sin T.angle := by ring
  have e2 : -(p 0 - T.y) * Real.cos T.angle + (p 1 - T.x) * Real.sin T.angle =
      -(-(p 1 - T.x) * Real.sin T.angle + (p 0 - T.y) * Real.cos T.angle) := by ring
  rw [e1, e2, abs_neg]

theorem flipTile_box {T : USq} (h : T.closedSet ⊆ box 14) : (flipTile T).closedSet ⊆ box 14 := by
  intro p hp
  rw [closedSet_flipTile] at hp
  have q := mem_box.mp (h (show flipY p ∈ T.closedSet from hp))
  have q0 : 0 ≤ p 0 ∧ p 0 ≤ 14 := q 0
  have q1 : 0 ≤ 14 - p 1 ∧ 14 - p 1 ≤ 14 := q 1
  have r1 : 0 ≤ p 1 ∧ p 1 ≤ 14 := ⟨by linarith [q1.2], by linarith [q1.1]⟩
  rw [mem_box]
  intro i
  fin_cases i
  · exact q0
  · exact r1

theorem swapTile_box {T : USq} (h : T.closedSet ⊆ box 14) : (swapTile T).closedSet ⊆ box 14 := by
  intro p hp
  rw [closedSet_swapTile] at hp
  have q := mem_box.mp (h (show swapP p ∈ T.closedSet from hp))
  have q0 : 0 ≤ p 1 ∧ p 1 ≤ 14 := q 0
  have q1 : 0 ≤ p 0 ∧ p 0 ≤ 14 := q 1
  rw [mem_box]
  intro i
  fin_cases i
  · exact q1
  · exact q0

/-- THE FOLD: under a measure that is invariant under the two mirrors, every unit square inside `[0, 14]²` has the
mass of a unit square inside `[0, 14]²` whose centre lies in the quadrant `x ≤ 7`, `y ≤ 7` and whose angle has
`0 ≤ sin ≤ cos`. -/
theorem fold_pose (μ : Measure Plane)
    (hflip : ∀ S : Set Plane, MeasurableSet S → μ (flipY ⁻¹' S) = μ S)
    (hswap : ∀ S : Set Plane, MeasurableSet S → μ (swapP ⁻¹' S) = μ S)
    (T : USq) (hT : T.closedSet ⊆ box 14) :
    ∃ R : USq, R.closedSet ⊆ box 14 ∧ μ R.closedSet = μ T.closedSet ∧ R.x ≤ 7 ∧ R.y ≤ 7 ∧
      0 ≤ Real.sin R.angle ∧ Real.sin R.angle ≤ Real.cos R.angle := by
  have mflip : ∀ Q : USq, μ (flipTile Q).closedSet = μ Q.closedSet := by
    intro Q
    rw [closedSet_flipTile]
    exact hflip _ Q.measurableSet_closedSet
  have mswap : ∀ Q : USq, μ (swapTile Q).closedSet = μ Q.closedSet := by
    intro Q
    rw [closedSet_swapTile]
    exact hswap _ Q.measurableSet_closedSet
  obtain ⟨T1, b1, m1, y1⟩ : ∃ T1 : USq, T1.closedSet ⊆ box 14 ∧ μ T1.closedSet = μ T.closedSet ∧ T1.y ≤ 7 := by
    rcases le_or_gt T.y 7 with h | h
    · exact ⟨T, hT, rfl, h⟩
    · have small : 14 - T.y ≤ 7 := by linarith
      exact ⟨flipTile T, flipTile_box hT, mflip T, small⟩
  obtain ⟨T2, b2, m2, y2, x2⟩ : ∃ T2 : USq, T2.closedSet ⊆ box 14 ∧ μ T2.closedSet = μ T.closedSet ∧
      T2.y ≤ 7 ∧ T2.x ≤ 7 := by
    rcases le_or_gt T1.x 7 with h | h
    · exact ⟨T1, b1, m1, y1, h⟩
    · have small : 14 - T1.x ≤ 7 := by linarith
      have mass : μ (swapTile (flipTile (swapTile T1))).closedSet = μ T.closedSet :=
        (mswap _).trans ((mflip _).trans ((mswap _).trans m1))
      exact ⟨swapTile (flipTile (swapTile T1)), swapTile_box (flipTile_box (swapTile_box b1)), mass, y1, small⟩
  obtain ⟨T3, e3, x3, y3, c3, s3⟩ := T2.exists_quadrant
  have b3 : T3.closedSet ⊆ box 14 := by rw [e3]; exact b2
  have m3 : μ T3.closedSet = μ T.closedSet := by rw [e3]; exact m2
  have x3' : T3.x ≤ 7 := by rw [x3]; exact x2
  have y3' : T3.y ≤ 7 := by rw [y3]; exact y2
  rcases le_or_gt (Real.sin T3.angle) (Real.cos T3.angle) with h | h
  · exact ⟨T3, b3, m3, x3', y3', s3, h⟩
  · have sine : Real.sin (swapTile T3).angle = Real.cos T3.angle := Real.sin_pi_div_two_sub T3.angle
    have cosine : Real.cos (swapTile T3).angle = Real.sin T3.angle := Real.cos_pi_div_two_sub T3.angle
    refine ⟨swapTile T3, swapTile_box b3, (mswap T3).trans m3, y3', x3', ?_, ?_⟩
    · rw [sine]; exact c3
    · rw [sine, cosine]; exact h.le

/-- The half-angle parameter on the closed range: an angle with `0 ≤ sin ≤ cos` is `t = tan (angle / 2) ∈ [0, 7/16]`
(`tan (π/8) = √2 - 1 < 7/16`). -/
theorem halfAngle_closed {c s : ℝ} (unit : c ^ 2 + s ^ 2 = 1) (hs : 0 ≤ s) (hsc : s ≤ c) :
    ∃ t : ℝ, 0 ≤ t ∧ t ≤ 7 / 16 ∧ c = circC t ∧ s = circS t := by
  have hc : 0 ≤ c := hs.trans hsc
  have den : 0 < 1 + c := by linarith
  have s79 : s ≤ 7 / 9 := by
    by_contra hcon
    have big : 7 / 9 < s := not_le.mp hcon
    nlinarith [mul_pos (sub_pos.mpr big) (sub_pos.mpr big), mul_nonneg (sub_nonneg.mpr hsc) (add_nonneg hc hs)]
  have key : s / (1 + c) * (1 + c) = s := div_mul_cancel₀ s den.ne'
  have t2 : (s / (1 + c)) ^ 2 * (1 + c) = 1 - c := by
    apply mul_right_cancel₀ den.ne'
    linear_combination (s / (1 + c) * (1 + c) + s) * key + unit
  have pos : (0 : ℝ) < 1 + (s / (1 + c)) ^ 2 := by positivity
  refine ⟨s / (1 + c), div_nonneg hs den.le, ?_, ?_, ?_⟩
  · rw [div_le_iff₀ den]
    linarith
  · unfold circC
    rw [eq_div_iff pos.ne']
    linear_combination t2
  · unfold circS
    rw [eq_div_iff pos.ne']
    linear_combination (-(1 + (s / (1 + c)) ^ 2)) * key + (s / (1 + c)) * t2

#print axioms fold_pose
#print axioms halfAngle_closed

end SqPack.Funded
