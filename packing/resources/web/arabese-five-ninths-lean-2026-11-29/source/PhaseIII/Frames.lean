module

public import PhaseIII.TileCorridor

@[expose] public section

open Set Complex PackingAudit MeasureTheory

namespace PackingPhaseIII

noncomputable def motion (F : Tile) : ℂ ≃ᵐ ℂ :=
  F.rotate.toHomeomorph.toMeasurableEquiv.trans (MeasurableEquiv.addLeft F.center)

theorem motion_apply (F : Tile) (z : ℂ) : motion F z = F.center+F.direction*z := rfl

theorem motion_volume (F : Tile) : MeasurePreserving (motion F) volume volume :=
  (measurePreserving_add_left volume F.center).comp F.rotate.measurePreserving

theorem rotation_inv (F : Tile) : F.direction * starRingEnd ℂ F.direction=1 := by
  rw [Complex.mul_conj',F.unit]; norm_num

/-- Pull a physical tile back from an oriented Euclidean frame. -/
noncomputable def inFrame (F q : Tile) : Tile :=
  ⟨starRingEnd ℂ F.direction*(q.center-F.center),starRingEnd ℂ F.direction*q.direction,
   by simp [q.unit,F.unit]⟩

theorem motion_point (F q : Tile) (x y : ℝ) :
    motion F ((inFrame F q).point x y)=q.point x y := by
  unfold Tile.point
  rw [motion_apply]
  dsimp [inFrame]
  linear_combination (norm := ring_nf) (q.center-F.center+q.direction*(x+y*I))*(rotation_inv F)

theorem frame_closed (F q : Tile) (z : ℂ) : z ∈ (inFrame F q).closed ↔ motion F z ∈ q.closed := by
  constructor
  · rintro ⟨x,y,hx,hy,rfl⟩
    exact ⟨x,y,hx,hy,motion_point F q x y⟩
  · rintro ⟨x,y,hx,hy,he⟩
    exact ⟨x,y,hx,hy,(motion F).injective (he.trans (motion_point F q x y).symm)⟩

theorem frame_inside (F q : Tile) (z : ℂ) : z ∈ (inFrame F q).inside ↔ motion F z ∈ q.inside := by
  constructor
  · rintro ⟨x,y,hx,hy,rfl⟩
    exact ⟨x,y,hx,hy,motion_point F q x y⟩
  · rintro ⟨x,y,hx,hy,he⟩
    exact ⟨x,y,hx,hy,(motion F).injective (he.trans (motion_point F q x y).symm)⟩

theorem incircle (q : Tile) (z : ℂ) (hz : ‖z-q.center‖ ≤ 1/2) : z ∈ q.closed := by
  let w := starRingEnd ℂ q.direction*(z-q.center)
  have hw : ‖w‖ ≤ 1/2 := by simpa [w,q.unit] using hz
  refine ⟨w.re,w.im,(abs_re_le_norm w).trans hw,(abs_im_le_norm w).trans hw,?_⟩
  rw [Tile.point,Complex.re_add_im,show q.direction*w=z-q.center by
    dsimp [w]; rw [← mul_assoc,rotation_inv,one_mul]]
  abel

theorem center_inside (q : Tile) : q.center ∈ q.inside := by
  exact ⟨0,0,by norm_num,by norm_num,by simp [Tile.point]⟩

/-- If the centers are distinct, this frame sends the positive imaginary
axis from the first center through the second one. -/
noncomputable def centerFrame (z w : ℂ) (hne : w-z ≠ 0) : Tile :=
  ⟨z, (w-z)/(‖w-z‖:ℂ)*(-I), by simp [hne]⟩

theorem center_frame_cap (z w : ℂ) (hne : w-z ≠ 0) :
    motion (centerFrame z w hne) (⟨0,‖w-z‖⟩:ℂ) = w := by
  have nz : (‖w-z‖:ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (norm_ne_zero_iff.mpr hne)
  have pt : (⟨0,‖w-z‖⟩:ℂ)=(‖w-z‖:ℂ)*I := by apply Complex.ext <;> simp
  rw [pt,motion_apply]
  dsimp [centerFrame]
  field_simp [nz]
  linear_combination (norm := ring_nf) (z-w)*Complex.I_sq

theorem motion_offset (F : Tile) (x y : ℝ) :
    motion F (⟨x,y⟩:ℂ) = motion F (⟨0,y⟩:ℂ)+F.direction*x := by
  rw [motion_apply,motion_apply]
  have h : (⟨x,y⟩:ℂ)=(⟨0,y⟩:ℂ)+(x:ℂ) := by apply Complex.ext <;> simp
  rw [h]; ring

theorem motion_caps (p q : Tile) (ne : q.center-p.center ≠ 0) :
    let F := centerFrame p.center q.center ne
    let H := ‖q.center-p.center‖
    ∀ x ∈ Icc (-(1/2:ℝ)) (1/2), motion F (⟨x,0⟩:ℂ) ∈ p.closed ∧
                                  motion F (⟨x,H⟩:ℂ) ∈ q.closed := by
  intro F H x hx
  have bot : motion F (⟨0,0⟩:ℂ)=p.center := by change motion F 0=p.center; simp [motion_apply,F,centerFrame]
  have top : motion F (⟨0,H⟩:ℂ)=q.center := center_frame_cap _ _ _
  constructor <;> apply incircle <;> rw [motion_offset] <;>
    simp only [bot,top,add_sub_cancel_left,norm_mul,F.unit,one_mul,Complex.norm_real,Real.norm_eq_abs] <;>
    exact abs_le.mpr hx

theorem frame_phase_dist (F p q : Tile) :
    ‖(inFrame F p).direction^4-(inFrame F q).direction^4‖=‖p.direction^4-q.direction^4‖ := by
  simp only [inFrame,mul_pow,←mul_sub,norm_mul,norm_pow,Complex.norm_conj,F.unit,one_pow,one_mul]

end PackingPhaseIII
