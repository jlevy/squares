module

public import PhaseIII.Sections

@[expose] public section

open Complex Set PackingAudit

namespace PackingPhaseIII

/-- Four possible abscissae of tile vertices. The center has been subtracted;
c is the positive horizontal component and s is the signed transverse component. -/
noncomputable def leftEnd (c s : ℝ) := -(c+|s|)/2
noncomputable def loSwitch (c s : ℝ) := (|s|-c)/2
noncomputable def hiSwitch (c s : ℝ) := (c-|s|)/2
noncomputable def rightEnd (c s : ℝ) := (c+|s|)/2

noncomputable def clipLo (c s x : ℝ) := max (-|s|/2) (-c/2-x)
noncomputable def clipHi (c s x : ℝ) := min (|s|/2) (c/2-x)

theorem clip_nonempty {c s x : ℝ} (hc : 0 ≤ c) :
    clipLo c s x ≤ clipHi c s x ↔ x ∈ Icc (leftEnd c s) (rightEnd c s) := by
  simp only [clipLo,clipHi,max_le_iff,le_min_iff,mem_Icc,leftEnd,rightEnd]
  constructor
  · rintro ⟨⟨_,h₁⟩,⟨h₂,_⟩⟩; constructor <;> linarith
  · rintro ⟨h₁,h₂⟩; refine ⟨⟨?_,?_⟩,⟨?_,?_⟩⟩ <;> linarith [abs_nonneg s]

/-- A square meets each vertical line in a single interval. For nonzero s,
the displayed affine expression in y has nonzero slope. -/
theorem clipped_slice (q : Tile) (x y : ℝ) (hc : 0 < q.direction.re) (hs : q.direction.im ≠ 0) :
    (⟨x,y⟩ : ℂ) ∈ q.closed ↔
      let ξ := x-q.center.re
      let v := q.direction.re*(y-q.center.im)-q.direction.im*ξ
      q.direction.im*v ∈ Icc (clipLo q.direction.re q.direction.im ξ)
                              (clipHi q.direction.re q.direction.im ξ) := by
  rw [vertical_slice q x y hc]
  dsimp only
  let v := q.direction.re*(y-q.center.im)-q.direction.im*(x-q.center.re)
  have iff1 : |q.direction.im*v| ≤ |q.direction.im|/2 ↔ |v| ≤ 1/2 := by
    rw [abs_mul]
    constructor <;> intro h
    · by_contra! H
      nlinarith [mul_lt_mul_of_pos_left H (abs_pos.mpr hs)]
    · nlinarith [mul_le_mul_of_nonneg_left h (abs_nonneg q.direction.im)]
  change _ ↔ q.direction.im*v ∈ _
  simp only [mem_Icc,clipLo,clipHi,max_le_iff,le_min_iff]
  constructor
  · rintro ⟨v',hv,hu,h⟩
    have eq : v' = v := by dsimp [v]; linarith
    subst v'
    have x1 := abs_le.mp (iff1.mpr hv)
    have x2 := abs_le.mp hu
    refine ⟨⟨?_,?_⟩,⟨?_,?_⟩⟩ <;> linarith
  · rintro ⟨⟨hl,hl'⟩,hu,hu'⟩
    exact ⟨v,iff1.mp (abs_le.mpr ⟨by linarith,hu⟩),abs_le.mpr ⟨by linarith,by linarith⟩,
      by dsimp [v]; ring⟩

private theorem side_of_clear {a b t : ℝ} (h : t ∉ Ioo a b) : t ≤ a ∨ b ≤ t := by
  by_cases ha : t ≤ a
  · exact Or.inl ha
  · exact Or.inr (le_of_not_gt fun hb => h ⟨lt_of_not_ge ha,hb⟩)

/-- On a strip with no vertex projections, both clipping functions select a
single affine edge over its whole closed width. The branch flags fix their
slopes to either 0 or -1 in the auxiliary edge coordinate. -/
theorem affine_clips {a b c s : ℝ}
    (hl : loSwitch c s ∉ Ioo a b) (hu : hiSwitch c s ∉ Ioo a b) :
    ( (∀ x ∈ Icc a b, clipLo c s x = -|s|/2) ∨
      (∀ x ∈ Icc a b, clipLo c s x = -c/2-x) ) ∧
    ( (∀ x ∈ Icc a b, clipHi c s x = |s|/2) ∨
      (∀ x ∈ Icc a b, clipHi c s x = c/2-x) ) := by
  constructor
  · rcases side_of_clear hl with h|h
    · left; intro x hx; apply max_eq_left; unfold loSwitch at h; linarith [hx.1]
    · right; intro x hx; apply max_eq_right; unfold loSwitch at h; linarith [hx.2]
  · rcases side_of_clear hu with h|h
    · right; intro x hx; apply min_eq_right; unfold hiSwitch at h; linarith [hx.1]
    · left; intro x hx; apply min_eq_left; unfold hiSwitch at h; linarith [hx.2]

/-- Strict counterpart of the vertical-slice formula, for disjoint open interiors. -/
theorem vertical_interior (q : Tile) (x y : ℝ) (hc : 0 < q.direction.re) :
    (⟨x,y⟩ : ℂ) ∈ q.inside ↔ ∃ v : ℝ,
      |v| < 1/2 ∧ |x-q.center.re+q.direction.im*v| < q.direction.re/2 ∧
      q.direction.re*(y-q.center.im) = q.direction.im*(x-q.center.re)+v := by
  have unit : q.direction.re^2+q.direction.im^2=1 := by
    have h := Complex.sq_norm q.direction
    rw [q.unit] at h
    simpa [Complex.normSq_apply,pow_two] using h.symm
  constructor
  · rintro ⟨u,v,hu,hv,e⟩
    have er := congrArg Complex.re e
    have ei := congrArg Complex.im e
    simp [Tile.point] at er ei
    refine ⟨v,hv,?_,?_⟩
    · have he : x-q.center.re+q.direction.im*v = q.direction.re*u := by linarith
      rw [he,abs_mul,abs_of_pos hc]
      nlinarith [mul_lt_mul_of_pos_left hu hc]
    · linear_combination (norm := ring_nf) q.direction.re*ei - q.direction.im*er + v*unit
  · rintro ⟨v,hv,ha,he⟩
    let u := (x-q.center.re+q.direction.im*v)/q.direction.re
    have eu : q.direction.re*u = x-q.center.re+q.direction.im*v := by dsimp [u]; field_simp
    refine ⟨u,v,?_,hv,?_⟩
    · rw [← eu,abs_mul,abs_of_pos hc] at ha
      exact (lt_of_not_ge fun hn => by nlinarith [mul_le_mul_of_nonneg_left hn hc.le])
    · apply Complex.ext
      · simp [Tile.point]; linarith
      · simp [Tile.point]
        apply (mul_left_cancel₀ hc.ne' (b := y) (c := q.center.im + (q.direction.re*v+q.direction.im*u)))
        linear_combination (norm := ring_nf) he - q.direction.im*eu - v*unit

theorem clipped_interior (q : Tile) (x y : ℝ) (hc : 0 < q.direction.re) (hs : q.direction.im ≠ 0) :
    (⟨x,y⟩ : ℂ) ∈ q.inside ↔
      let ξ := x-q.center.re
      let v := q.direction.re*(y-q.center.im)-q.direction.im*ξ
      q.direction.im*v ∈ Ioo (clipLo q.direction.re q.direction.im ξ)
                              (clipHi q.direction.re q.direction.im ξ) := by
  rw [vertical_interior q x y hc]
  dsimp only
  let v := q.direction.re*(y-q.center.im)-q.direction.im*(x-q.center.re)
  have iff1 : |q.direction.im*v| < |q.direction.im|/2 ↔ |v| < 1/2 := by
    rw [abs_mul]
    constructor <;> intro h
    · by_contra! H
      nlinarith [mul_le_mul_of_nonneg_left H (abs_nonneg q.direction.im)]
    · nlinarith [mul_lt_mul_of_pos_left h (abs_pos.mpr hs)]
  change _ ↔ q.direction.im*v ∈ _
  simp only [mem_Ioo,clipLo,clipHi,max_lt_iff,lt_min_iff]
  constructor
  · rintro ⟨v',hv,hu,h⟩
    have eq : v' = v := by dsimp [v]; linarith
    subst v'
    have x1 := abs_lt.mp (iff1.mpr hv)
    have x2 := abs_lt.mp hu
    refine ⟨⟨?_,?_⟩,⟨?_,?_⟩⟩ <;> linarith
  · rintro ⟨⟨hl,hl'⟩,hu,hu'⟩
    exact ⟨v,iff1.mp (abs_lt.mpr ⟨by linarith,hu⟩),abs_lt.mpr ⟨by linarith,by linarith⟩,
      by dsimp [v]; ring⟩

theorem clip_positive {c s x : ℝ} (hc : 0 < c) (hs : s ≠ 0) :
    clipLo c s x < clipHi c s x ↔ x ∈ Ioo (leftEnd c s) (rightEnd c s) := by
  simp only [clipLo,clipHi,max_lt_iff,lt_min_iff,mem_Ioo,leftEnd,rightEnd]
  constructor
  · rintro ⟨⟨_,h₁⟩,⟨h₂,_⟩⟩; constructor <;> linarith
  · rintro ⟨h₁,h₂⟩; refine ⟨⟨?_,?_⟩,⟨?_,?_⟩⟩ <;> linarith [abs_pos.mpr hs]

/-- The two candidate slopes are perpendicular tile-edge directions and have
exactly the same fourth harmonic. -/
theorem phase_both_edges (q : Tile) (hc : q.direction.re ≠ 0) (hs : q.direction.im ≠ 0) :
    edgePhase (q.direction.im/q.direction.re) = q.direction^4 ∧
    edgePhase (-q.direction.re/q.direction.im) = q.direction^4 := by
  refine ⟨phase_of_slope q.direction q.unit hc,?_⟩
  have h := phase_of_slope (q.direction*I) (by simp [q.unit]) (by simpa using hs)
  simpa [div_neg,neg_div,mul_pow,show I^4 = 1 by rw [show (4:ℕ)=2*2 by decide,pow_mul,I_sq]; norm_num] using h

end PackingPhaseIII
