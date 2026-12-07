module

public import PhaseIII.Order

@[expose] public section

open Complex Set PackingAudit

namespace PackingPhaseIII

noncomputable def abscissa (q : Tile) (v : Bool × Bool) : ℝ := q.center.re +
  match v with
  | (false,false) => leftEnd q.direction.re q.direction.im
  | (false,true) => loSwitch q.direction.re q.direction.im
  | (true,false) => hiSwitch q.direction.re q.direction.im
  | (true,true) => rightEnd q.direction.re q.direction.im

/-- A tile lies either entirely off the slab or has a positive interval of
interior on every fiber, with the same two affine edges throughout. -/
structure Active (q : Tile) (a b : ℝ) where
  lower : Edge
  upper : Edge
  phaseL : edgePhase lower.slope = q.direction^4
  phaseU : edgePhase upper.slope = q.direction^4
  wide : ∀ x ∈ Icc a b, lower.atX x < upper.atX x
  closed : ∀ x ∈ Icc a b, ∀ y, (⟨x,y⟩ : ℂ) ∈ q.closed ↔ y ∈ Icc (lower.atX x) (upper.atX x)
  inside : ∀ x ∈ Icc a b, ∀ y, (⟨x,y⟩ : ℂ) ∈ q.inside ↔ y ∈ Ioo (lower.atX x) (upper.atX x)

theorem slab_dichotomy (q : Tile) {a b : ℝ} (hc : |q.direction.im| ≤ q.direction.re)
    (clear : ∀ v, abscissa q v ∉ Icc a b) :
    (∀ x ∈ Icc a b, ∀ y, (⟨x,y⟩ : ℂ) ∉ q.closed) ∨ Nonempty (Active q a b) := by
  let c := q.direction.re
  let s := q.direction.im
  have cs : c^2+s^2=1 := by
    have hh := Complex.sq_norm q.direction
    rw [q.unit] at hh
    simpa [c,s,Complex.normSq_apply,pow_two] using hh.symm
  have cp : 0<c := by
    have hcs := abs_le.mp hc
    change -c ≤ s ∧ s ≤ c at hcs
    by_contra! h
    have e : c=0 := by linarith
    have f : s=0 := by linarith [hcs.1,hcs.2]
    norm_num [e,f] at cs
  have sides (t : ℝ) (ht : q.center.re+t ∉ Icc a b) : t < a-q.center.re ∨ b-q.center.re < t := by
    by_cases h : t < a-q.center.re
    · exact Or.inl h
    · exact Or.inr (lt_of_not_ge fun hb => ht ⟨by linarith,by linarith⟩)
  have left := sides (leftEnd c s) (clear (false,false))
  have right := sides (rightEnd c s) (clear (true,true))
  have proj (x y : ℝ) (h : (⟨x,y⟩ : ℂ) ∈ q.closed) : x-q.center.re ∈ Icc (leftEnd c s) (rightEnd c s) := by
    obtain ⟨u,v,hu,hv,e⟩ := h
    have er := congrArg Complex.re e
    simp [Tile.point] at er
    have h : |x-q.center.re| ≤ (c+|s|)/2 := calc
      |x-q.center.re| = |c*u - s*v| := by dsimp [c,s]; congr 1; linarith
      _ ≤ |c*u|+|s*v| := abs_sub _ _
      _ ≤ _ := by rw [abs_mul,abs_mul,abs_of_pos cp]; nlinarith [mul_le_mul_of_nonneg_left hu cp.le,mul_le_mul_of_nonneg_left hv (abs_nonneg s)]
    obtain ⟨hl,hu⟩ := abs_le.mp h
    constructor <;> dsimp [leftEnd,rightEnd] <;> linarith
  rcases left with left|left
  swap
  · left; intro x hx y hy; linarith [(proj x y hy).1,hx.2]
  rcases right with right|right
  · left; intro x hx y hy; linarith [(proj x y hy).2,hx.1]
  right
  have support (x : ℝ) (hx : x ∈ Icc a b) : x-q.center.re ∈ Ioo (leftEnd c s) (rightEnd c s) :=
    ⟨by linarith [hx.1],by linarith [hx.2]⟩
  by_cases hs : s = 0
  · have ec : c=1 := by nlinarith [cs,cp]
    have ed : q.direction=1 := Complex.ext ec hs
    have phase : edgePhase 0=q.direction^4 := by simp [edgePhase,doubled,ed]
    let l : Edge := ⟨q.center.im-1/2,0⟩
    let u : Edge := ⟨q.center.im+1/2,0⟩
    refine ⟨⟨l,u,phase,phase,by intro x hx; simp [l,u,Edge.atX]; linarith,?_,?_⟩⟩
    · intro x hx y
      have hh := support x hx
      simp only [leftEnd,rightEnd,hs,abs_zero,ec,add_zero] at hh
      rw [vertical_slice q x y cp]
      change (∃ v, |v| ≤ 1/2 ∧ |x-q.center.re+s*v| ≤ c/2 ∧ c*(y-q.center.im)=s*(x-q.center.re)+v) ↔ _
      simp [hs,ec,l,u,Edge.atX,abs_le]; constructor <;> intro H <;> grind
    · intro x hx y
      have hh := support x hx
      simp only [leftEnd,rightEnd,hs,abs_zero,ec,add_zero] at hh
      rw [vertical_interior q x y cp]
      change (∃ v, |v| < 1/2 ∧ |x-q.center.re+s*v| < c/2 ∧ c*(y-q.center.im)=s*(x-q.center.re)+v) ↔ _
      simp [hs,ec,l,u,Edge.atX,abs_lt]; constructor <;> intro H <;> grind
  · have ex (t : ℝ) (ht : q.center.re+t ∉ Icc a b) : t ∉ Ioo (a-q.center.re) (b-q.center.re) := by
      intro h; exact ht ⟨by linarith [h.1],by linarith [h.2]⟩
    obtain ⟨l,u,pl,pu,hlu⟩ := square_edge_graphs q a b cp hs (ex _ (clear (false,true))) (ex _ (clear (true,false)))
    refine ⟨⟨l,u,pl,pu,?_,fun x hx y => (hlu x hx y).1,fun x hx y => (hlu x hx y).2⟩⟩
    intro x hx
    let ξ := x-q.center.re
    let m := (clipLo c s ξ+clipHi c s ξ)/2
    let y := q.center.im+(m/s+s*ξ)/c
    have hm : clipLo c s ξ < clipHi c s ξ := (clip_positive cp hs).mpr (support x hx)
    have eq : s*(c*(y-q.center.im)-s*ξ)=m := by dsimp [y]; field_simp [hs,cp.ne']; ring
    have hy : (⟨x,y⟩ : ℂ) ∈ q.inside := by
      apply (clipped_interior q x y cp hs).mpr
      change s*(c*(y-q.center.im)-s*ξ) ∈ Ioo _ _
      rw [eq]; dsimp [m]; constructor <;> linarith
    have := (hlu x hx y).2.mp hy
    exact this.1.trans this.2

end PackingPhaseIII
