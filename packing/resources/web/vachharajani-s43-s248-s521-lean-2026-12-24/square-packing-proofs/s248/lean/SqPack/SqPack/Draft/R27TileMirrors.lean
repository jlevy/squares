import SqPack.Draft.R26PeriodicChart
import SqPack.Draft.FundedSym
import SqPack.Draft.FundedFold

noncomputable section

open MeasureTheory Set

namespace SqPack.Funded.Periodic

def mirrorPoint (side : ℝ) (point : Plane) : Plane := ![point 0,side-point 1]
def mirrorTile (side : ℝ) (tile : USq) : USq := ⟨tile.x,side-tile.y,-tile.angle⟩

theorem mirror_twice (side : ℝ) (point : Plane) : mirrorPoint side (mirrorPoint side point) = point := by
  ext axis; fin_cases axis <;> simp [mirrorPoint]

theorem mirror_mem (side : ℝ) (tile : USq) (point : Plane) :
    mirrorPoint side point ∈ (mirrorTile side tile).closedSet ↔ point ∈ tile.closedSet := by
  have along : (mirrorTile side tile).u (mirrorPoint side point) = tile.u point := by
    simp [mirrorTile,mirrorPoint,USq.u] <;> ring
  have across : (mirrorTile side tile).v (mirrorPoint side point) = -tile.v point := by
    simp [mirrorTile,mirrorPoint,USq.v] <;> ring
  simp only [USq.mem_closedSet,along,across,abs_neg]

theorem mirror_closed (side : ℝ) (tile : USq) : (mirrorTile side tile).closedSet = mirrorPoint side ⁻¹' tile.closedSet := by
  ext point
  simpa only [mirror_twice,mem_preimage] using mirror_mem side tile (mirrorPoint side point)

theorem mirror_fits {side : ℝ} {tile : USq} (fits : tile.closedSet ⊆ box side) : (mirrorTile side tile).closedSet ⊆ box side := by
  intro point mem
  rw [mirror_closed] at mem
  have inside := fits mem
  have first := inside 0
  have second := inside 1
  change 0 ≤ point 0 ∧ point 0 ≤ side at first
  change 0 ≤ side-point 1 ∧ side-point 1 ≤ side at second
  have vertical : 0 ≤ point 1 ∧ point 1 ≤ side := ⟨by linarith [second.2],by linarith [second.1]⟩
  exact Fin.forall_fin_two.mpr ⟨first,vertical⟩

theorem mirror_pure {side : ℝ} {tile : USq} : R25Repair.pureStrip side (mirrorTile side tile) ↔ R25Repair.pureStrip side tile := by
  have carry (body : USq) (pure : R25Repair.pureStrip side body) : R25Repair.pureStrip side (mirrorTile side body) := by
    rcases pure with hor | ver
    · left; intro point mem; rw [mirror_closed] at mem; exact hor (mirrorPoint side point) mem
    · right; intro point mem; rw [mirror_closed] at mem
      obtain ⟨low,high⟩ := ver (mirrorPoint side point) mem
      change 6 < side-point 1 at low
      change side-point 1 < side-6 at high
      exact ⟨by linarith,by linarith⟩
  constructor
  · intro pure; have back := carry _ pure
    have same : mirrorTile side (mirrorTile side tile) = tile := by cases tile; simp [mirrorTile]
    rwa [same] at back
  · exact carry tile

theorem swap_fits_any {side : ℝ} {tile : USq} (fits : tile.closedSet ⊆ box side) : (swapTile tile).closedSet ⊆ box side := by
  intro point mem axis
  rw [closedSet_swapTile] at mem
  fin_cases axis
  · exact fits mem 1
  · exact fits mem 0

theorem swap_pure {side : ℝ} {tile : USq} : R25Repair.pureStrip side (swapTile tile) ↔ R25Repair.pureStrip side tile := by
  have twice (point : Plane) : swapP (swapP point) = point := by ext axis; fin_cases axis <;> rfl
  constructor
  · intro pure
    rcases pure with hor | ver
    · right; intro point mem; apply hor (swapP point); simpa only [closedSet_swapTile,mem_preimage,twice] using mem
    · left; intro point mem; apply ver (swapP point); simpa only [closedSet_swapTile,mem_preimage,twice] using mem
  · intro pure
    rcases pure with hor | ver
    · right; intro point mem; rw [closedSet_swapTile] at mem; exact hor (swapP point) mem
    · left; intro point mem; rw [closedSet_swapTile] at mem; exact ver (swapP point) mem

theorem piece_swap (size along normal : ℕ) (reverse reflect : Bool) (edges : List GridLayer)
    {region : Set Plane} (regular : MeasurableSet region) :
    piece size along normal reverse reflect edges (swapP ⁻¹' region) = piece size along normal reverse reflect edges region := by
  simp only [piece,Measure.add_apply,hBoard_swap _ regular,vBoard_swap _ regular,add_comm]

theorem copies_swap (family : ℕ → Measure Plane) {region : Set Plane}
    (same : ∀ index, family index (swapP ⁻¹' region) = family index region) (count : ℕ) :
    copies family count (swapP ⁻¹' region) = copies family count region := by
  induction count with
  | zero => rfl
  | succ count ih => simp only [copies,Measure.add_apply,ih,same]

theorem raw_swap (extra : ℕ) (tile : USq) : raw extra (swapTile tile).closedSet = raw extra tile.closedSet := by
  rw [closedSet_swapTile]
  have regular := tile.measurableSet_closedSet
  have periods (index : ℕ) : period (extra+15) index (swapP ⁻¹' tile.closedSet) = period (extra+15) index tile.closedSet := by
    simp only [period,Measure.add_apply,piece_swap _ _ _ _ _ _ regular]
  have rails (index : ℕ) : rail (extra+15) index (swapP ⁻¹' tile.closedSet) = rail (extra+15) index tile.closedSet := by
    simp only [rail,Measure.add_apply,piece_swap _ _ _ _ _ _ regular]
  simp only [raw,lines,corners,middle,Measure.add_apply,Measure.smul_apply,smul_eq_mul,
    piece_swap _ _ _ _ _ _ regular,copies_swap _ periods,copies_swap _ rails,rectArea_swap _ _ regular]

def MirrorFloor (extra : ℕ) := ∀ tile : USq, raw extra (mirrorTile ((extra:ℝ)+15) tile).closedSet = raw extra tile.closedSet

set_option maxHeartbeats 2000000 in
set_option maxRecDepth 100000 in
theorem fold_half (extra : ℕ) (symmetry : MirrorFloor extra) (tile : USq) (fits : tile.closedSet ⊆ box ((extra:ℝ)+15)) :
    ∃ body : USq, body.closedSet ⊆ box ((extra:ℝ)+15) ∧ body.x = tile.x ∧ body.y ≤ ((extra:ℝ)+15)/2 ∧
      raw extra body.closedSet = raw extra tile.closedSet ∧
      (R25Repair.pureStrip ((extra:ℝ)+15) body ↔ R25Repair.pureStrip ((extra:ℝ)+15) tile) := by
  by_cases low : tile.y ≤ ((extra:ℝ)+15)/2
  · exact ⟨tile,fits,rfl,low,rfl,Iff.rfl⟩
  · let side : ℝ := (extra:ℝ)+15
    have bound : (mirrorTile side tile).y ≤ side/2 := by change side-tile.y ≤ side/2; dsimp [side]; linarith
    unfold MirrorFloor at symmetry
    have equal := symmetry tile
    exact ⟨mirrorTile side tile,mirror_fits (tile := tile) (side := side) fits,rfl,bound,equal,
      mirror_pure (side := side) (tile := tile)⟩

theorem fold_raw (extra : ℕ) (symmetry : MirrorFloor extra) (tile : USq) (fits : tile.closedSet ⊆ box ((extra:ℝ)+15)) :
    ∃ body : USq, body.closedSet ⊆ box ((extra:ℝ)+15) ∧ body.x ≤ ((extra:ℝ)+15)/2 ∧ body.y ≤ ((extra:ℝ)+15)/2 ∧
      raw extra body.closedSet = raw extra tile.closedSet ∧
      (R25Repair.pureStrip ((extra:ℝ)+15) body ↔ R25Repair.pureStrip ((extra:ℝ)+15) tile) := by
  obtain ⟨first,inside,_,low,mass,pure⟩ := fold_half extra symmetry tile fits
  obtain ⟨last,fitsLast,west,south,measure,chart⟩ := fold_half extra symmetry (swapTile first) (swap_fits_any inside)
  exact ⟨last,fitsLast,west.le.trans low,south,measure.trans ((raw_swap extra first).trans mass),chart.trans (swap_pure.trans pure)⟩

#print axioms mirror_closed
#print axioms raw_swap
#print axioms fold_raw

end SqPack.Funded.Periodic
