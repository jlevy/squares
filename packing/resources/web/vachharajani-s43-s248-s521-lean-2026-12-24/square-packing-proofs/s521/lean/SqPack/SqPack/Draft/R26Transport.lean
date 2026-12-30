import SqPack.Draft.FundedGrid
import SqPack.Draft.R26Seam13

noncomputable section

open MeasureTheory Set

namespace SqPack.Funded.Seam13

def displacement (along normal : ℝ) : Plane := ![along,normal]

theorem mem_move_iff (along normal : ℝ) (tile : USq) (point : Plane) :
    point + displacement along normal ∈ (moveTile along normal tile).closedSet ↔ point ∈ tile.closedSet := by
  have undo : back along normal (point + displacement along normal) = point := by
    ext axis; fin_cases axis <;> simp [back,displacement,Pi.add_apply]
  simp only [USq.mem_closedSet, u_moveTile, v_moveTile, undo]

theorem trace_length_move (along normal offset left right : ℝ) (tile : USq) (source target : ℝ → Plane)
    (commutes : ∀ value, target (value+offset) = source value + displacement along normal) :
    volume (source ⁻¹' tile.closedSet ∩ Icc left right) =
      volume (target ⁻¹' (moveTile along normal tile).closedSet ∩ Icc (left+offset) (right+offset)) := by
  have sets : source ⁻¹' tile.closedSet ∩ Icc left right = (fun value : ℝ => value+offset) ⁻¹'
      (target ⁻¹' (moveTile along normal tile).closedSet ∩ Icc (left+offset) (right+offset)) := by
    ext value
    change (source value ∈ tile.closedSet ∧ left ≤ value ∧ value ≤ right) ↔
      (target (value+offset) ∈ (moveTile along normal tile).closedSet ∧ left+offset ≤ value+offset ∧ value+offset ≤ right+offset)
    rw [commutes, mem_move_iff]
    simp only [add_le_add_iff_right]
  rw [sets, measure_preimage_add_right]

theorem hSeg_move (along normal rail left right : ℝ) (tile : USq) :
    hSeg rail left right tile.closedSet = hSeg (rail+normal) (left+along) (right+along) (moveTile along normal tile).closedSet := by
  rw [hSeg_apply _ _ _ tile.measurableSet_closedSet, hSeg_apply _ _ _ (moveTile along normal tile).measurableSet_closedSet]
  apply trace_length_move
  intro value
  ext axis; fin_cases axis <;> rfl

theorem vSeg_move (along normal rail left right : ℝ) (tile : USq) :
    vSeg rail left right tile.closedSet = vSeg (rail+along) (left+normal) (right+normal) (moveTile along normal tile).closedSet := by
  rw [vSeg_apply _ _ _ tile.measurableSet_closedSet, vSeg_apply _ _ _ (moveTile along normal tile).measurableSet_closedSet]
  apply trace_length_move
  intro value
  ext axis; fin_cases axis <;> rfl

def tracePiece (line : ℝ → Plane) (first last : ℕ) : Measure Plane :=
  (volume.restrict (Icc ((first:ℝ)/10) ((last:ℝ)/10))).map line

theorem trace_split (line : ℝ → Plane) (meas : Measurable line) {first mid last : ℕ}
    (lower : first ≤ mid) (upper : mid ≤ last) :
    tracePiece line first last = tracePiece line first mid + tracePiece line mid last := by
  have west : (first:ℝ)/10 ≤ (mid:ℝ)/10 := by gcongr
  have east : (mid:ℝ)/10 ≤ (last:ℝ)/10 := by gcongr
  simp only [tracePiece, ← restrict_Ioc_eq_restrict_Icc]
  rw [← Ioc_union_Ioc_eq_Ioc west east, Measure.restrict_union (Ioc_disjoint_Ioc_of_le le_rfl) measurableSet_Ioc,
    Measure.map_add _ _ meas]

theorem trace_atoms (line : ℝ → Plane) (meas : Measurable line) (first count : ℕ) :
    tracePiece line first (first+count) = ∑ idx ∈ Finset.range count, tracePiece line (first+idx) (first+idx+1) := by
  induction count with
  | zero => simp [tracePiece, ← restrict_Ioc_eq_restrict_Icc]
  | succ count ih =>
    rw [Finset.sum_range_succ, ← ih]
    exact trace_split _ meas (by omega) (by omega)

theorem hSeg_atoms (edge : GridLayer) : hSeg edge.real.pos edge.real.lo edge.real.hi =
    ∑ idx ∈ Finset.range edge.len, tracePiece (hPoint edge.real.pos) (edge.start+idx) (edge.start+idx+1) :=
  trace_atoms _ (measurable_hPoint _) _ _

theorem vSeg_atoms (edge : GridLayer) : vSeg edge.real.pos edge.real.lo edge.real.hi =
    ∑ idx ∈ Finset.range edge.len, tracePiece (vPoint edge.real.pos) (edge.start+idx) (edge.start+idx+1) :=
  trace_atoms _ (measurable_vPoint _) _ _

theorem patch_move (along normal : ℝ) (tile : USq) (west east south north west' east' south' north' : ℝ)
    (chart : ∀ point ∈ tile.closedSet, point ∈ rectangle west east south north ↔
      point + displacement along normal ∈ rectangle west' east' south' north') :
    rectArea west east south north tile.closedSet = rectArea west' east' south' north' (moveTile along normal tile).closedSet := by
  rw [rectArea_eq_restrict, rectArea_eq_restrict, Measure.restrict_apply tile.measurableSet_closedSet,
    Measure.restrict_apply (moveTile along normal tile).measurableSet_closedSet]
  have sets : tile.closedSet ∩ rectangle west east south north =
      (fun point : Plane => point + displacement along normal) ⁻¹'
      ((moveTile along normal tile).closedSet ∩ rectangle west' east' south' north') := by
    ext point
    change (_ ∧ _) ↔ (point + displacement along normal ∈ (moveTile along normal tile).closedSet ∧ _)
    rw [mem_move_iff]
    exact and_congr_right (chart point)
  rw [sets, measure_preimage_add_right]

def offset (far : Bool) : ℝ := if far then 1 else 0

theorem patch_axis (far : Bool) (axis : Fin 2) (tile : USq) (zone : if far then High axis tile else Low axis tile)
    {point : Plane} (mem : point ∈ tile.closedSet) : (point axis ∈ Icc (58/10 : ℝ) (72/10)) ↔
    point axis + offset far ∈ Icc (58/10 : ℝ) (82/10) := by
  cases far
  · have low : point axis < 7 := zone point mem
    change (58/10 ≤ point axis ∧ point axis ≤ 72/10) ↔ (58/10 ≤ point axis+0 ∧ point axis+0 ≤ 82/10)
    constructor <;> rintro ⟨lower,upper⟩ <;> constructor <;> linarith
  · have high : 6 < point axis := zone point mem
    change (58/10 ≤ point axis ∧ point axis ≤ 72/10) ↔ (58/10 ≤ point axis+1 ∧ point axis+1 ≤ 82/10)
    constructor <;> rintro ⟨lower,upper⟩ <;> constructor <;> linarith

theorem seam13_patch (east north : Bool) (tile : USq)
    (xzone : if east then High 0 tile else Low 0 tile) (yzone : if north then High 1 tile else Low 1 tile) :
    rectArea (58/10) (72/10) (58/10) (72/10) tile.closedSet =
      rectArea (58/10) (82/10) (58/10) (82/10) (moveTile (offset east) (offset north) tile).closedSet := by
  apply patch_move
  intro point mem
  exact and_congr (patch_axis east 0 tile xzone mem) (patch_axis north 1 tile yzone mem)

#print axioms mem_move_iff
#print axioms hSeg_move
#print axioms vSeg_move
#print axioms hSeg_atoms
#print axioms vSeg_atoms
#print axioms patch_move
#print axioms seam13_patch

end SqPack.Funded.Seam13
