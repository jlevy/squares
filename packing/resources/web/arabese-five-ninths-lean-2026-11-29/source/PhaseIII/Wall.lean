module

public import PhaseIII.LocalRigidity

@[expose] public section

open Set Complex PackingAudit MeasureTheory

namespace PackingPhaseIII

inductive Wall where | left | right | bottom | top

noncomputable def Wall.margin (w : Wall) (L : ℝ) (z : ℂ) : ℝ :=
  match w with
  | .left => z.re | .right => L-z.re | .bottom => z.im | .top => L-z.im

noncomputable def Wall.frame (w : Wall) (z : ℂ) : Tile :=
  match w with
  | .left => ⟨z,I,by simp⟩ | .right => ⟨z,-I,by simp⟩
  | .bottom => ⟨z,-1,by simp⟩ | .top => ⟨z,1,by simp⟩

theorem Wall.frame_center (w : Wall) (c : ℂ) : (w.frame c).center=c := by cases w <;> rfl

theorem Wall.frame_phase (w : Wall) (c : ℂ) : (w.frame c).direction^4=1 := by
  have h : I^4=1 := by rw [show (4:ℕ)=2*2 by decide,pow_mul,I_sq]; norm_num
  cases w <;> norm_num [Wall.frame,neg_pow,h]

theorem Wall.margin_motion (w : Wall) (L : ℝ) (c : ℂ) (x y : ℝ) :
    w.margin L (motion (w.frame c) (⟨x,y⟩:ℂ))=w.margin L c-y := by
  cases w <;> simp [Wall.margin,Wall.frame,motion_apply] <;> ring

theorem Wall.margin_nonneg (w : Wall) {L : ℝ} {z : ℂ} (hz : z ∈ container L) : 0≤w.margin L z := by
  obtain ⟨a,b,c,d⟩ := hz
  cases w <;> simp only [Wall.margin] <;> linarith

theorem Wall.before_wall (w : Wall) {L : ℝ} (c : ℂ) (x y : ℝ)
    (initial : motion (w.frame c) (⟨x,0⟩:ℂ) ∈ container L)
    (h0 : 0≤y) (h1 : y≤w.margin L c) : motion (w.frame c) (⟨x,y⟩:ℂ) ∈ container L := by
  cases w <;>
    simp [motion_apply,Wall.frame,Wall.margin,container,sub_eq_add_neg] at initial h1 ⊢ <;>
    obtain ⟨a,b,c,d⟩ := initial <;> refine ⟨?_,?_,?_,?_⟩ <;> linarith

noncomputable def guardTile (F : Tile) (d : ℝ) : Tile :=
  ⟨motion F (⟨0,d+1/2⟩:ℂ),F.direction,F.unit⟩

theorem guard_point (F : Tile) (d x v : ℝ) :
    (guardTile F d).point x v=motion F (⟨x,d+1/2+v⟩:ℂ) := by
  have h : (⟨x,d+1/2+v⟩:ℂ)=(⟨0,d+1/2⟩:ℂ)+((x:ℂ)+v*I) := by apply Complex.ext <;> simp
  simp only [guardTile,Tile.point,motion_apply,h]; ring

theorem guard_closed (F : Tile) {d x y : ℝ} (hx : |x|≤1/2) (hy : y ∈ Icc d (d+1)) :
    motion F (⟨x,y⟩:ℂ) ∈ (guardTile F d).closed := by
  refine ⟨x,y-(d+1/2),hx,abs_le.mpr ⟨by linarith [hy.1],by linarith [hy.2]⟩,?_⟩
  rw [guard_point,add_sub_cancel]

/-- Every one of the four walls has a local angle charge for each tile near
it, measured in the void of the original geometric packing. -/
theorem wall_local_rigidity {L : ℝ} {n : ℕ} (P : Packing L n) (p : Fin n) (w : Wall)
    (near : w.margin L (P.tile p).center ≤ 5/2) :
    ‖(P.tile p).direction^4-1‖ ≤ corridorCost 144*volume.real (localVoid P (P.tile p).center) := by
  let c := (P.tile p).center
  let F := w.frame c
  let d := w.margin L c
  have d0 : 0≤d := w.margin_nonneg (P.contained p (inside_closed _ (center_inside _)))
  have Fc : F.center=c := w.frame_center _
  have Hpos : 0<d+1/2 := by linarith
  have Hbound : d+1/2≤3 := by change d≤5/2 at near; linarith
  let T : Option (Fin n) → Tile := fun i => i.elim (guardTile F d) P.tile
  have dis (i : Fin n) : Disjoint (T none).inside (T (some i)).inside := by
    apply Set.disjoint_left.mpr
    rintro z ⟨x,v,_,hv,he⟩ hi
    have hm := w.margin_nonneg (P.contained i (inside_closed _ hi))
    change z=(guardTile F d).point x v at he
    rw [he,guard_point,w.margin_motion] at hm
    change 0≤d-(d+1/2+v) at hm
    linarith [(abs_lt.mp hv).1]
  have di : Pairwise fun i j => Disjoint (T i).inside (T j).inside := by
    intro i j h
    cases i with
    | none => cases j with
              | none => exact (h rfl).elim
              | some j => exact dis j
    | some i => cases j with
                | none => exact (dis i).symm
                | some j => exact P.separate i j (fun e => h (congrArg some e))
  have bot (x : ℝ) (hx : x ∈ Icc (-(1/2:ℝ)) (1/2)) : motion F (⟨x,0⟩:ℂ) ∈ (P.tile p).closed := by
    apply incircle
    rw [motion_apply,Fc,add_sub_cancel_left,norm_mul,F.unit,one_mul]
    have eq : (⟨x,0⟩:ℂ)=(x:ℂ) := rfl
    rw [eq,Complex.norm_real,Real.norm_eq_abs]
    exact abs_le.mpr hx
  have est := local_corridor T di F (some p) none Hpos Hbound
    (fun x hx => ⟨bot x hx,guard_closed F (abs_le.mpr hx) ⟨by linarith,by linarith⟩⟩)
    (localVoid P c) (localVoid_finite _ _) (by
      intro x hx y hy free
      have before : y≤d := by
        by_contra! hy'
        exact free none (guard_closed F (abs_le.mpr hx) ⟨hy'.le,by linarith [hy.2]⟩)
      refine ⟨⟨w.before_wall c x y (P.contained p (bot x hx)) hy.1.le before,?_⟩,?_⟩
      · exact mem_box (Fc ▸ near_frame F (abs_le.mpr hx) hy.1.le (hy.2.le.trans Hbound))
      · intro hit
        obtain ⟨i,hi⟩ := Set.mem_iUnion.mp hit
        exact free (some i) (inside_closed _ hi))
  change ‖(P.tile p).direction^4-(w.frame c).direction^4‖ ≤ _ at est
  simpa only [w.frame_phase] using est

end PackingPhaseIII
