import SqPack.Draft.ConcaveLayer

/-!
# The concave layer bound: every square has an angle of the closed first quadrant (round 13, draft)

`USq.exists_quadrant` : for every unit square there is one with the same centre and the same closed set whose angle
has `cos ≥ 0` and `sin ≥ 0` (zero to three quarter turns, `USq.closedSet_rot`).  So a checker has to treat the arcs
of the open first quadrant (`slab_box_mass_ge`) and the axis-parallel squares (`cos = 0` or `sin = 0`) only.
-/

set_option linter.style.longLine false

noncomputable section

namespace SqPack

namespace USq

theorem exists_quadrant (q : USq) :
    ∃ r : USq, r.closedSet = q.closedSet ∧ r.x = q.x ∧ r.y = q.y ∧
      0 ≤ Real.cos r.angle ∧ 0 ≤ Real.sin r.angle := by
  have e1 := closedSet_rot q
  have e2 := closedSet_rot (USq.mk q.x q.y (q.angle + Real.pi / 2))
  have e3 := closedSet_rot (USq.mk q.x q.y (q.angle + Real.pi / 2 + Real.pi / 2))
  have c1 : Real.cos (q.angle + Real.pi / 2) = -Real.sin q.angle := Real.cos_add_pi_div_two _
  have s1 : Real.sin (q.angle + Real.pi / 2) = Real.cos q.angle := Real.sin_add_pi_div_two _
  have c2 : Real.cos (q.angle + Real.pi / 2 + Real.pi / 2) = -Real.cos q.angle := by
    rw [Real.cos_add_pi_div_two, s1]
  have s2 : Real.sin (q.angle + Real.pi / 2 + Real.pi / 2) = -Real.sin q.angle := by
    rw [Real.sin_add_pi_div_two, c1]
  have c3 : Real.cos (q.angle + Real.pi / 2 + Real.pi / 2 + Real.pi / 2) = Real.sin q.angle := by
    rw [Real.cos_add_pi_div_two, s2, neg_neg]
  have s3 : Real.sin (q.angle + Real.pi / 2 + Real.pi / 2 + Real.pi / 2) = -Real.cos q.angle := by
    rw [Real.sin_add_pi_div_two, c2]
  rcases le_or_gt 0 (Real.cos q.angle) with hc | hc <;> rcases le_or_gt 0 (Real.sin q.angle) with hs | hs
  · exact ⟨q, rfl, rfl, rfl, hc, hs⟩
  · refine ⟨USq.mk q.x q.y (q.angle + Real.pi / 2), e1, rfl, rfl, ?_, ?_⟩
    · show 0 ≤ Real.cos (q.angle + Real.pi / 2)
      rw [c1]; linarith
    · show 0 ≤ Real.sin (q.angle + Real.pi / 2)
      rw [s1]; exact hc
  · refine ⟨USq.mk q.x q.y (q.angle + Real.pi / 2 + Real.pi / 2 + Real.pi / 2), (e3.trans e2).trans e1, rfl, rfl, ?_, ?_⟩
    · show 0 ≤ Real.cos (q.angle + Real.pi / 2 + Real.pi / 2 + Real.pi / 2)
      rw [c3]; exact hs
    · show 0 ≤ Real.sin (q.angle + Real.pi / 2 + Real.pi / 2 + Real.pi / 2)
      rw [s3]; linarith
  · refine ⟨USq.mk q.x q.y (q.angle + Real.pi / 2 + Real.pi / 2), e2.trans e1, rfl, rfl, ?_, ?_⟩
    · show 0 ≤ Real.cos (q.angle + Real.pi / 2 + Real.pi / 2)
      rw [c2]; linarith
    · show 0 ≤ Real.sin (q.angle + Real.pi / 2 + Real.pi / 2)
      rw [s2]; linarith

end USq

end SqPack
