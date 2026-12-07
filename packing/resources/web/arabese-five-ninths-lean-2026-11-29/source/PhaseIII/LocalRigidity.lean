module

public import PhaseIII.Frames

@[expose] public section

open Set Complex PackingAudit MeasureTheory

namespace PackingPhaseIII

theorem corridorCost_mono : Monotone corridorCost := by
  intro a b h
  have hab : (a:ℝ) ≤ b := by exact_mod_cast h
  unfold corridorCost
  gcongr

theorem near_frame (F : Tile) {x y : ℝ} (hx : |x|≤1/2) (h0 : 0≤y) (h1 : y≤3) :
    ‖motion F (⟨x,y⟩:ℂ)-F.center‖ ≤ 4 := by
  rw [motion_apply,add_sub_cancel_left,norm_mul,F.unit,one_mul]
  have e : (⟨x,y⟩:ℂ)=(x:ℂ)+(y:ℂ)*I := by apply Complex.ext <;> simp
  rw [e]
  have h := norm_add_le (x:ℂ) ((y:ℂ)*I)
  simp only [norm_mul,Complex.norm_real,Real.norm_eq_abs,Complex.norm_I,mul_one,abs_of_nonneg h0] at h
  linarith

/-- Uniform angular estimate in a moving measurement frame. Only squares
meeting the radius-four neighborhood can obscure the corridor. -/
theorem local_corridor {ι : Type*} [Fintype ι] (T : ι → Tile)
    (disj : Pairwise fun i j => Disjoint (T i).inside (T j).inside)
    (F : Tile) (p q : ι) {H : ℝ} (h0 : 0<H) (h1 : H≤3)
    (caps : ∀ x ∈ Icc (-(1/2:ℝ)) (1/2), motion F (⟨x,0⟩:ℂ) ∈ (T p).closed ∧
          motion F (⟨x,H⟩:ℂ) ∈ (T q).closed)
    (V : Set ℂ) (finite : volume V ≠ ⊤)
    (void : ∀ x ∈ Icc (-(1/2:ℝ)) (1/2), ∀ y ∈ Ioo 0 H,
      (∀ i, motion F (⟨x,y⟩:ℂ) ∉ (T i).closed) → motion F (⟨x,y⟩:ℂ) ∈ V) :
    ‖(T p).direction^4-(T q).direction^4‖ ≤ corridorCost 144*volume.real V := by
  classical
  let S := Finset.univ.filter (fun i => ∃ z ∈ (T i).closed, ‖z-F.center‖ ≤ 4)
  have mem (i : ι) : i ∈ S ↔ ∃ z ∈ (T i).closed, ‖z-F.center‖ ≤ 4 := by simp [S]
  have hc := family_count T disj F.center (r:=4) (by norm_num) S (fun i hi => (mem i).mp hi)
  norm_num at hc
  have Sbound : Fintype.card ↥S ≤ 144 := by simpa using hc
  have z0 : (0:ℝ) ∈ Icc (-(1/2:ℝ)) (1/2) := by constructor <;> norm_num
  have zero : |(0:ℝ)|≤1/2 := abs_le.mpr z0
  let P : ↥S := ⟨p,(mem p).mpr ⟨_,(caps 0 z0).1, near_frame F zero le_rfl (by norm_num)⟩⟩
  let Q : ↥S := ⟨q,(mem q).mpr ⟨_,(caps 0 z0).2, near_frame F zero h0.le h1⟩⟩
  let family := fun i : ↥S => inFrame F (T i)
  have di : Pairwise fun i j => Disjoint (family i).inside (family j).inside := by
    intro i j h
    apply Set.disjoint_left.mpr
    intro z hi hj
    exact Set.disjoint_left.mp (disj (fun he => h (Subtype.ext he))) ((frame_inside _ _ _).mp hi) ((frame_inside _ _ _).mp hj)
  have mes := (motion_volume F).measure_preimage_equiv V
  have fix : -(1/2:ℝ)+1=1/2 := by norm_num
  have est := tile_corridor family di P Q (start:= -(1/2)) h0
    (by intro x hx; rw [fix] at hx; exact (frame_closed _ _ _).mpr (caps x hx).1)
    (by intro x hx; rw [fix] at hx; exact (frame_closed _ _ _).mpr (caps x hx).2)
    (motion F ⁻¹' V) (mes.trans_ne finite) (by
      intro x hx y hy missed
      rw [fix] at hx
      apply void x hx y hy
      intro i hit
      have hi : i ∈ S := (mem i).mpr ⟨_,hit,near_frame F (abs_le.mpr hx) hy.1.le (hy.2.le.trans h1)⟩
      exact missed ⟨i,hi⟩ ((frame_closed _ _ _).mpr hit))
  change ‖(inFrame F (T p)).direction^4-(inFrame F (T q)).direction^4‖ ≤ _ at est
  rw [frame_phase_dist] at est
  simp only [measureReal_def,mes] at est
  exact est.trans (mul_le_mul_of_nonneg_right (corridorCost_mono Sbound) ENNReal.toReal_nonneg)

noncomputable def localVoid {L : ℝ} {n : ℕ} (P : Packing L n) (c : ℂ) :=
  (container L ∩ box c 4) \ ⋃ i, (P.tile i).inside

theorem localVoid_finite {L : ℝ} {n : ℕ} (P : Packing L n) (c : ℂ) : volume (localVoid P c) ≠ ⊤ := by
  apply ne_of_lt
  calc volume (localVoid P c) ≤ volume (box c 4) := measure_mono (fun _ hz => hz.1.2)
       _ < ⊤ := by rw [box_area _ (by norm_num)]; exact ENNReal.ofReal_lt_top

private theorem affine_in_bounds {u v H y L : ℝ} (bot : u ∈ Icc 0 L)
    (top : u+v*H ∈ Icc 0 L) (hy : y ∈ Icc 0 H) : u+v*y ∈ Icc 0 L := by
  rcases le_total 0 v with hv|hv
  · constructor <;> linarith [bot.1,top.2,mul_nonneg hv hy.1,mul_le_mul_of_nonneg_left hy.2 hv]
  · constructor <;> linarith [bot.2,top.1,mul_nonpos_of_nonpos_of_nonneg hv hy.1,mul_le_mul_of_nonpos_left hy.2 hv]

theorem between_caps {L x y H : ℝ} (F : Tile) (bot : motion F (⟨x,0⟩:ℂ) ∈ container L)
    (top : motion F (⟨x,H⟩:ℂ) ∈ container L) (hy : y ∈ Icc 0 H) :
    motion F (⟨x,y⟩:ℂ) ∈ container L := by
  let X := F.center.re+F.direction.re*x
  let Y := F.center.im+F.direction.im*x
  have re (t : ℝ) : (motion F (⟨x,t⟩:ℂ)).re=X+(-F.direction.im)*t := by simp [motion_apply,X]; ring
  have im (t : ℝ) : (motion F (⟨x,t⟩:ℂ)).im=Y+F.direction.re*t := by simp [motion_apply,Y]; ring
  simp only [container,Set.mem_setOf_eq,re,im,mul_zero,add_zero] at bot top ⊢
  obtain ⟨a,b,c,d⟩ := bot
  obtain ⟨a',b',c',d'⟩ := top
  obtain ⟨e,f⟩ := affine_in_bounds ⟨a,b⟩ ⟨a',b'⟩ hy
  obtain ⟨g,h⟩ := affine_in_bounds ⟨c,d⟩ ⟨c',d'⟩ hy
  exact ⟨e,f,g,h⟩

/-- The tile–tile Roth–Vaughan local estimate with a fixed square
neighborhood. Its hypotheses are only the geometric packing and a distance
bound between the reference centers. -/
theorem paired_local_rigidity {L : ℝ} {n : ℕ} (P : Packing L n) (p q : Fin n)
    (near : ‖(P.tile q).center-(P.tile p).center‖ ≤ 3) :
    ‖(P.tile p).direction^4-(P.tile q).direction^4‖ ≤
      corridorCost 144*volume.real (localVoid P (P.tile p).center) := by
  by_cases pq : p=q
  · subst q; simp only [sub_self,norm_zero]; dsimp [corridorCost]; positivity
  have ne : (P.tile q).center-(P.tile p).center ≠ 0 := by
    intro bad
    have eq := sub_eq_zero.mp bad
    exact Set.disjoint_left.mp (P.separate p q pq) (center_inside _) (eq ▸ center_inside (P.tile q))
  let F := centerFrame (P.tile p).center (P.tile q).center ne
  have cap := motion_caps (P.tile p) (P.tile q) ne
  apply local_corridor P.tile (fun _ _ h => P.separate _ _ h) F p q (norm_pos_iff.mpr ne)
    near cap _ (localVoid_finite _ _)
  intro x hx y hy outside
  refine ⟨⟨between_caps F (P.contained p (cap x hx).1) (P.contained q (cap x hx).2) ⟨hy.1.le,hy.2.le⟩,
    mem_box (near_frame F (abs_le.mpr hx) hy.1.le (hy.2.le.trans near))⟩,?_⟩
  intro z
  obtain ⟨i,hi⟩ := Set.mem_iUnion.mp z
  exact outside i (inside_closed _ hi)

end PackingPhaseIII
