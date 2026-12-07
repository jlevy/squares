module

public import PhaseIII.Profiles

@[expose] public section

open Complex Set PackingAudit

namespace PackingPhaseIII

/-- Ordinates in coordinates transverse to the measurement corridor. -/
structure Edge where
  offset : ℝ
  slope : ℝ
noncomputable def Edge.atX (e : Edge) (x : ℝ) := e.offset+e.slope*x

private theorem clipped_edges (a b c s : ℝ)
    (hl : loSwitch c s ∉ Ioo a b) (hu : hiSwitch c s ∉ Ioo a b) :
    ∃ l u : Edge, (l.slope=0 ∨ l.slope= -1) ∧ (u.slope=0 ∨ u.slope= -1) ∧
      ∀ x ∈ Icc a b, clipLo c s x = l.atX x ∧ clipHi c s x = u.atX x := by
  obtain ⟨L,U⟩ := affine_clips hl hu
  have le : ∃ l : Edge, (l.slope=0 ∨ l.slope= -1) ∧ ∀ x ∈ Icc a b, clipLo c s x = l.atX x := by
    rcases L with h|h
    · exact ⟨⟨-|s|/2,0⟩,Or.inl rfl,fun x hx => by simpa [Edge.atX] using h x hx⟩
    · exact ⟨⟨-c/2,-1⟩,Or.inr rfl,fun x hx => by simpa [Edge.atX,sub_eq_add_neg] using h x hx⟩
  have ue : ∃ u : Edge, (u.slope=0 ∨ u.slope= -1) ∧ ∀ x ∈ Icc a b, clipHi c s x = u.atX x := by
    rcases U with h|h
    · exact ⟨⟨|s|/2,0⟩,Or.inl rfl,fun x hx => by simpa [Edge.atX] using h x hx⟩
    · exact ⟨⟨c/2,-1⟩,Or.inr rfl,fun x hx => by simpa [Edge.atX,sub_eq_add_neg] using h x hx⟩
  obtain ⟨l,lf,lh⟩ := le
  obtain ⟨u,uf,uh⟩ := ue
  exact ⟨l,u,lf,uf,fun x hx => ⟨lh x hx,uh x hx⟩⟩

/-- Convert a line in the clipped edge coordinate back to an ordinate. -/
private noncomputable def toPhysical (q : Tile) (e : Edge) : Edge :=
  let c := q.direction.re
  let s := q.direction.im
  let m := (s+e.slope/s)/c
  ⟨q.center.im+e.offset/(s*c)-m*q.center.re,m⟩

private theorem physical_identity (q : Tile) (e : Edge) (x y : ℝ)
    (hc : q.direction.re ≠ 0) (hs : q.direction.im ≠ 0) :
    q.direction.im*(q.direction.re*(y-q.center.im)-q.direction.im*(x-q.center.re)) -
      e.atX (x-q.center.re) =
    (q.direction.im*q.direction.re)*(y-(toPhysical q e).atX x) := by
  unfold toPhysical Edge.atX
  field_simp [hc,hs]
  ring

private theorem physical_phase (q : Tile) (e : Edge) (slope : e.slope=0 ∨ e.slope= -1)
    (hc : q.direction.re ≠ 0) (hs : q.direction.im ≠ 0) :
    edgePhase (toPhysical q e).slope = q.direction^4 := by
  have phases := phase_both_edges q hc hs
  rcases slope with H|H
  · simpa [toPhysical,H] using phases.1
  · have unit := Complex.sq_norm q.direction
    rw [q.unit] at unit
    have eq : (toPhysical q e).slope = -q.direction.re/q.direction.im := by
      simp only [toPhysical,H]; field_simp [hc,hs]
      simp only [Complex.normSq_apply] at unit
      nlinarith
    rw [eq]; exact phases.2

/-- On any closed transverse interval avoiding the two switches in its
interior, both sides of the *actual* tile are affine graphs with the intrinsic
edge phase. Empty fibers are represented by reversed bounds. -/
theorem square_edge_graphs (q : Tile) (a b : ℝ)
    (hc : 0 < q.direction.re) (hs : q.direction.im ≠ 0)
    (lo : loSwitch q.direction.re q.direction.im ∉ Ioo (a-q.center.re) (b-q.center.re))
    (hi : hiSwitch q.direction.re q.direction.im ∉ Ioo (a-q.center.re) (b-q.center.re)) :
    ∃ l u : Edge, edgePhase l.slope=q.direction^4 ∧ edgePhase u.slope=q.direction^4 ∧
      ∀ x ∈ Icc a b, ∀ y : ℝ,
        ((⟨x,y⟩ : ℂ) ∈ q.closed ↔ y ∈ Icc (l.atX x) (u.atX x)) ∧
        ((⟨x,y⟩ : ℂ) ∈ q.inside ↔ y ∈ Ioo (l.atX x) (u.atX x)) := by
  obtain ⟨l,u,lf,uf,E⟩ := clipped_edges _ _ _ _ lo hi
  have phl := physical_phase q l lf hc.ne' hs
  have phu := physical_phase q u uf hc.ne' hs
  let c := q.direction.re
  let s := q.direction.im
  let w := fun x y => s*(c*(y-q.center.im)-s*(x-q.center.re))
  have S (x y : ℝ) (hx : x ∈ Icc a b) :
      ((⟨x,y⟩ : ℂ) ∈ q.closed ↔ w x y ∈ Icc (l.atX (x-q.center.re)) (u.atX (x-q.center.re))) ∧
      ((⟨x,y⟩ : ℂ) ∈ q.inside ↔ w x y ∈ Ioo (l.atX (x-q.center.re)) (u.atX (x-q.center.re))) := by
    have ex := E (x-q.center.re) ⟨sub_le_sub_right hx.1 _, sub_le_sub_right hx.2 _⟩
    exact ⟨by simpa only [← ex.1,← ex.2] using clipped_slice q x y hc hs,
           by simpa only [← ex.1,← ex.2] using clipped_interior q x y hc hs⟩
  have iden (e : Edge) (x y : ℝ) : w x y-e.atX (x-q.center.re) =
      (s*c)*(y-(toPhysical q e).atX x) := physical_identity q e x y hc.ne' hs
  rcases lt_or_gt_of_ne hs with hs'|hs'
  · refine ⟨toPhysical q u,toPhysical q l,phu,phl,?_⟩
    intro x hx y
    have hsc : s*c<0 := mul_neg_of_neg_of_pos hs' hc
    have le (e : Edge) : e.atX (x-q.center.re) ≤ w x y ↔ y ≤ (toPhysical q e).atX x := by
      rw [← sub_nonneg, iden]
      simp [mul_nonneg_iff, hsc.not_ge, hsc.le]
    have lt (e : Edge) : e.atX (x-q.center.re) < w x y ↔ y < (toPhysical q e).atX x := by
      rw [← sub_pos, iden]
      simp [mul_pos_iff, hsc.not_gt, hsc]
    have revLe (e : Edge) := not_congr (lt e)
    have revLt (e : Edge) := not_congr (le e)
    simp only [not_lt,not_le] at revLe revLt
    rw [(S x y hx).1,(S x y hx).2]
    simp only [mem_Icc,mem_Ioo,le,lt,revLe,revLt,and_comm,and_self]
  · refine ⟨toPhysical q l,toPhysical q u,phl,phu,?_⟩
    intro x hx y
    have hsc : 0<s*c := mul_pos hs' hc
    have le (e : Edge) : e.atX (x-q.center.re) ≤ w x y ↔ (toPhysical q e).atX x ≤ y := by
      rw [← sub_nonneg, iden,mul_nonneg_iff_of_pos_left hsc,sub_nonneg]
    have lt (e : Edge) : e.atX (x-q.center.re) < w x y ↔ (toPhysical q e).atX x < y := by
      rw [← sub_pos, iden,mul_pos_iff_of_pos_left hsc,sub_pos]
    have revLe (e : Edge) := not_congr (lt e)
    have revLt (e : Edge) := not_congr (le e)
    simp only [not_lt,not_le] at revLe revLt
    rw [(S x y hx).1,(S x y hx).2]
    simp only [mem_Icc,mem_Ioo,le,lt,revLe,revLt,and_self]

end PackingPhaseIII
