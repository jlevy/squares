import SqPack.Draft.R51Flat
import SqPack.Draft.R27PhysicalMirror

open MeasureTheory Set

noncomputable section

namespace SqPack.Flat51

open Board49 Ticket51 Funded Funded.AtomMeasure Funded.Periodic

def rect (east north : ℕ) := rectangle east (east+1) north (north+1)

private theorem closed_cell (region : Set Plane) (east north : ℕ) :
    volume (region ∩ cellAt east north) = volume (region ∩ rect east north) := by
  apply measure_congr (ae_eq_set_inter .rfl _)
  have xx : ∀ᵐ p : Plane, p 0 ≠ (east : ℝ)+1 := Measure.ae_eval_ne (fun _ : Fin 2 => (volume : Measure ℝ)) _ _
  have yy : ∀ᵐ p : Plane, p 1 ≠ (north : ℝ)+1 := Measure.ae_eval_ne (fun _ : Fin 2 => (volume : Measure ℝ)) _ _
  filter_upwards [xx,yy] with point hx hy
  change (_ ∧ _ < _) ∧ (_ ∧ _ < _) ↔ (_ ∧ _ ≤ _) ∧ (_ ∧ _ ≤ _)
  simp only [le_iff_lt_or_eq, hx, hy, or_false]

theorem panel_mirror {region : Set Plane} (regular : MeasurableSet region) (east north : ℕ) (inside : north < 23) :
    panel (mirrorPoint 23 ⁻¹' region) east north = panel region east (22-north) := by
  rw [panel,panel,pixel_reflect east north inside,closed_cell,closed_cell]
  congr 1
  have inv : ((22-north : ℕ) : ℝ) = 22 - (north : ℝ) := by rw [Nat.cast_sub (by omega)]; norm_num
  have sets : mirrorPoint 23 ⁻¹' region ∩ rect east north = mirrorPoint 23 ⁻¹' (region ∩ rect east (22-north)) := by
    ext point
    change (_ ∧ (_ ∧ (north : ℝ) ≤ point 1 ∧ point 1 ≤ north+1)) ↔
      (_ ∧ (_ ∧ ((22-north : ℕ) : ℝ) ≤ 23-point 1 ∧ 23-point 1 ≤ ((22-north : ℕ) : ℝ)+1))
    rw [inv]
    apply and_congr_right; intro _; apply and_congr_right; intro _
    constructor <;> rintro ⟨lo,hi⟩ <;> constructor <;> linarith
  rw [sets]
  exact (Mirrors.preserves 23).measure_preimage (regular.inter (rect_measurable ..)).nullMeasurableSet

theorem panel_transpose {region : Set Plane} (regular : MeasurableSet region) (east north : ℕ) :
    panel (swapP ⁻¹' region) east north = panel region north east := by
  rw [panel,panel,pixel_swap east north,closed_cell,closed_cell]
  congr 1
  have sets : swapP ⁻¹' region ∩ rect east north = swapP ⁻¹' (region ∩ rect north east) := by
    ext point
    exact and_congr_right fun _ => and_comm
  rw [sets]
  exact swapP_preserves.measure_preimage (regular.inter (rect_measurable ..)).nullMeasurableSet

def cut (idx : ℕ) : ℝ := (idx : ℝ)/10

private theorem cut_index (idx : ℕ) : ((idx/10 : ℕ) : ℝ) + ((idx%10 : ℕ) : ℝ)/10 = cut idx := by
  simpa only [Rat.cast_div,Rat.cast_natCast,Rat.cast_ofNat,cut] using (tenth_split idx).symm

private theorem end_index (idx : ℕ) : ((idx/10 : ℕ) : ℝ) + (((idx%10 : ℕ) : ℝ)+1)/10 = cut (idx+1) := by
  have h := cut_index idx
  unfold cut at h ⊢; push_cast; linarith

def atom (vertical : Bool) (normal segment : ℕ) : Measure Plane :=
  if vertical then vSeg (cut normal) (cut segment) (cut (segment+1))
  else hSeg (cut normal) (cut segment) (cut (segment+1))

theorem closed_rail {region : Set Plane} (regular : MeasurableSet region) (axis : Bool) (normal segment : ℕ) :
    railTerm region axis normal segment = normalized (10*railRate normal segment) * atom axis normal segment region := by
  change _ * volume (boardSection axis normal segment region) = _ * _
  congr 1
  cases axis <;> simp only [boardSection,atom,Bool.false_eq_true,if_false,if_true,hSeg_apply _ _ _ regular,
    vSeg_apply _ _ _ regular,cut_index,end_index] <;> exact measure_congr (ae_eq_set_inter .rfl Ico_ae_eq_Icc)

theorem rail_transpose {region : Set Plane} (regular : MeasurableSet region) (axis : Bool) (normal segment : ℕ) :
    railTerm (swapP ⁻¹' region) axis normal segment = railTerm region (!axis) normal segment := by
  rw [closed_rail (swapP_preserves.measurable regular),closed_rail regular]
  cases axis <;> simp [atom,hSeg_swap _ _ _ regular,vSeg_swap _ _ _ regular]

theorem rail_mirror_h {region : Set Plane} (regular : MeasurableSet region) (normal segment : ℕ) (inside : normal < 231) :
    railTerm (mirrorPoint 23 ⁻¹' region) false normal segment = railTerm region false (230-normal) segment := by
  rw [closed_rail ((Mirrors.preserves 23).measurable regular),closed_rail regular,rail_normal _ _ inside]
  have eqn : cut (230-normal) = 23-cut normal := by unfold cut; rw [Nat.cast_sub (by omega)]; norm_num; ring
  simp [atom,Mirrors.hseg _ _ _ _ regular,eqn]

theorem rail_mirror_v {region : Set Plane} (regular : MeasurableSet region) (normal segment : ℕ) (inside : segment < 230) :
    railTerm (mirrorPoint 23 ⁻¹' region) true normal segment = railTerm region true normal (229-segment) := by
  rw [closed_rail ((Mirrors.preserves 23).measurable regular),closed_rail regular,rail_segment _ _ inside]
  have low : cut (229-segment) = 23-cut (segment+1) := by unfold cut; rw [Nat.cast_sub (by omega)]; push_cast; ring
  have high : cut (229-segment+1) = 23-cut segment := by unfold cut; rw [Nat.cast_add,Nat.cast_sub (by omega)]; push_cast; ring
  simp [atom,Mirrors.vseg _ _ _ _ regular,low,high]

#print axioms panel_mirror
#print axioms panel_transpose
#print axioms closed_rail
#print axioms rail_mirror_h
#print axioms rail_mirror_v
#print axioms rail_transpose

end SqPack.Flat51
