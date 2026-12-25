import SqPack.Draft.R51MirrorAtoms
import SqPack.Small

open MeasureTheory Set

noncomputable section

namespace SqPack.Flat51

open Funded Funded.Periodic Board49 Ticket51

abbrev board := Painted42.board seed paint 10 23

theorem transpose_tile (tile : USq) (fits : tile.closedSet ⊆ box 23) :
    board (swapTile tile).closedSet = board tile.closedSet := by
  rw [board_flat (swapTile tile).measurableSet_closedSet (swap_fits_any fits),board_flat tile.measurableSet_closedSet fits,
    closedSet_swapTile]
  have pixels : areas (swapP ⁻¹' tile.closedSet) = areas tile.closedSet := by
    unfold areas; simp only [panel_transpose tile.measurableSet_closedSet]; exact Finset.sum_comm
  have rails (axis : Bool) : lines axis (swapP ⁻¹' tile.closedSet) = lines (!axis) tile.closedSet := by
    unfold lines; simp only [rail_transpose tile.measurableSet_closedSet]
  rw [pixels,rails,rails]
  change areas tile.closedSet + lines true tile.closedSet + lines false tile.closedSet = _
  ac_rfl

theorem mirror_tile (tile : USq) (fits : tile.closedSet ⊆ box 23) :
    board (mirrorTile 23 tile).closedSet = board tile.closedSet := by
  rw [board_flat (mirrorTile 23 tile).measurableSet_closedSet (mirror_fits fits),board_flat tile.measurableSet_closedSet fits,
    mirror_closed]
  have pixels : areas (mirrorPoint 23 ⁻¹' tile.closedSet) = areas tile.closedSet := by
    unfold areas; apply Finset.sum_congr rfl; intro east _
    exact (Finset.sum_congr rfl (fun north mem => panel_mirror tile.measurableSet_closedSet east north (Finset.mem_range.mp mem))).trans
      (Finset.sum_range_reflect (panel tile.closedSet east) 23)
  have hor : lines false (mirrorPoint 23 ⁻¹' tile.closedSet) = lines false tile.closedSet := by
    unfold lines
    exact (Finset.sum_congr rfl (fun normal mem => Finset.sum_congr rfl (fun segment _ =>
      rail_mirror_h tile.measurableSet_closedSet normal segment (Finset.mem_range.mp mem)))).trans
      (Finset.sum_range_reflect (fun normal => ∑ segment ∈ Finset.range 230, railTerm tile.closedSet false normal segment) 231)
  have ver : lines true (mirrorPoint 23 ⁻¹' tile.closedSet) = lines true tile.closedSet := by
    unfold lines; apply Finset.sum_congr rfl; intro normal _
    exact (Finset.sum_congr rfl (fun segment mem => rail_mirror_v tile.measurableSet_closedSet normal segment (Finset.mem_range.mp mem))).trans
      (Finset.sum_range_reflect (railTerm tile.closedSet true normal) 230)
  rw [pixels,hor,ver]

private theorem fold_y (tile : USq) (fits : tile.closedSet ⊆ box 23) : ∃ body : USq,
    body.closedSet ⊆ box 23 ∧ board body.closedSet = board tile.closedSet ∧ body.x = tile.x ∧ body.y ≤ 23/2 := by
  by_cases small : tile.y ≤ 23/2
  · exact ⟨tile,fits,rfl,rfl,small⟩
  · exact ⟨mirrorTile 23 tile, mirror_fits fits, mirror_tile tile fits, rfl, show 23-tile.y ≤ 23/2 by linarith⟩

theorem positive_pose (tile : USq) (fits : tile.closedSet ⊆ box 23) : ∃ body : USq,
    body.closedSet ⊆ box 23 ∧ board body.closedSet = board tile.closedSet ∧ body.x ≤ 23/2 ∧ body.y ≤ 23/2 ∧
      0 ≤ Real.sin body.angle ∧ Real.sin body.angle ≤ Real.cos body.angle := by
  obtain ⟨first,f1,m1,_,y1⟩ := fold_y tile fits
  obtain ⟨next,f2,m2,x2,y2⟩ := fold_y (swapTile first) (swap_fits_any f1)
  obtain ⟨body,same,xx,yy,cp,sp⟩ := next.exists_quadrant
  have f3 : body.closedSet ⊆ box 23 := by rwa [same]
  have m3 : board body.closedSet = board tile.closedSet := by rw [same,m2,transpose_tile first f1,m1]
  have x3 : body.x ≤ 23/2 := (xx.trans x2).le.trans y1
  have y3 : body.y ≤ 23/2 := yy.le.trans y2
  by_cases ratio : Real.sin body.angle ≤ Real.cos body.angle
  · exact ⟨body,f3,m3,x3,y3,sp,ratio⟩
  · exact ⟨swapTile body,swap_fits_any f3,(transpose_tile body f3).trans m3,y3,x3,
      (Real.sin_pi_div_two_sub body.angle).symm ▸ cp,
      show Real.sin (Real.pi/2-body.angle) ≤ Real.cos (Real.pi/2-body.angle) by
        rw [Real.sin_pi_div_two_sub,Real.cos_pi_div_two_sub]; exact (not_le.mp ratio).le⟩

structure Pose (tile : USq) (turn : ℝ) : Prop where
  first : 0 ≤ turn
  diagonal : turn ≤ Real.sqrt 2-1
  cosFrame : Real.cos tile.angle*(1+turn^2) = 1-turn^2
  sinFrame : Real.sin tile.angle*(1+turn^2) = 2*turn
  west : (Real.cos tile.angle+Real.sin tile.angle)/2 ≤ tile.x
  east : tile.x ≤ 23/2
  south : (Real.cos tile.angle+Real.sin tile.angle)/2 ≤ tile.y
  north : tile.y ≤ 23/2

theorem fold_all (tile : USq) (fits : tile.closedSet ⊆ box 23) : ∃ (body : USq) (turn : ℝ),
    body.closedSet ⊆ box 23 ∧ board body.closedSet = board tile.closedSet ∧ Pose body turn := by
  obtain ⟨body,fb,mb,east,north,sp,sc⟩ := positive_pose tile fits
  obtain ⟨turn,low,_,cc,ss⟩ := halfAngle_closed (Real.cos_sq_add_sin_sq body.angle) sp sc
  have d : (0 : ℝ)<1+turn^2 := by positivity
  have ch := (eq_div_iff d.ne').mp cc
  have sh := (eq_div_iff d.ne').mp ss
  have order := mul_le_mul_of_nonneg_right sc d.le
  rw [ch,sh] at order
  have upper : turn ≤ Real.sqrt 2-1 := by
    by_contra! bad
    have sq := mul_self_lt_mul_self (Real.sqrt_nonneg 2) (by linarith : Real.sqrt 2 < turn+1)
    nlinarith only [Real.sq_sqrt (by norm_num : (0:ℝ)≤2),sq,order]
  obtain ⟨west,_,south,_⟩ := USq.center_bounds fb
  rw [abs_of_nonneg (sp.trans sc),abs_of_nonneg sp] at west south
  exact ⟨body,turn,fb,mb,low,upper,ch,sh,west,east,south,north⟩

theorem diagonal_enclosure : Real.sqrt 2-1 ≤ (207106781187/500000000000 : ℝ) := by
  by_contra! bad
  have sq := mul_self_lt_mul_self (by norm_num : (0:ℝ) ≤ 1+207106781187/500000000000)
    (by linarith : 1+207106781187/500000000000 < Real.sqrt 2)
  nlinarith only [Real.sq_sqrt (by norm_num : (0:ℝ)≤2),sq]

theorem cover_of_folded (covers : ∀ (tile : USq) (turn : ℝ), tile.closedSet ⊆ box 23 → Pose tile turn → 1 ≤ board tile.closedSet) :
    IsMeasureCover 23 board := by
  intro tile fits
  obtain ⟨body,turn,inside,mass,pose⟩ := fold_all tile fits
  rw [← mass]; exact covers body turn inside pose

#print axioms transpose_tile
#print axioms mirror_tile
#print axioms positive_pose
#print axioms fold_all
#print axioms diagonal_enclosure
#print axioms cover_of_folded

end SqPack.Flat51
