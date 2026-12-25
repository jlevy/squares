import SqPack.Draft.R27TileMirrors
import SqPack.Draft.R27TemplateMirrors

noncomputable section

open MeasureTheory Set SqPack.Funded.AtomMeasure

namespace SqPack.Funded.Periodic.Mirrors

theorem preserves (side : ℝ) : MeasurePreserving (mirrorPoint side) (volume : Measure Plane) volume := by
  have each : ∀ axis : Fin 2, MeasurePreserving ((![id,fun value : ℝ => side-value] : Fin 2 → ℝ → ℝ) axis)
      (volume : Measure ℝ) volume := by
    intro axis; fin_cases axis
    · exact MeasurePreserving.id volume
    · exact Measure.measurePreserving_sub_left volume side
  have same : mirrorPoint side = fun (point : Plane) (axis : Fin 2) =>
      (![id,fun value : ℝ => side-value] : Fin 2 → ℝ → ℝ) axis (point axis) := by
    funext point axis; fin_cases axis <;> rfl
  rw [same]; exact volume_preserving_pi each

theorem hseg (side rail first last : ℝ) {region : Set Plane} (regular : MeasurableSet region) :
    hSeg rail first last (mirrorPoint side ⁻¹' region) = hSeg (side-rail) first last region := by
  rw [hSeg_apply _ _ _ ((preserves side).measurable regular),hSeg_apply _ _ _ regular]
  rfl

theorem vseg (side rail first last : ℝ) {region : Set Plane} (regular : MeasurableSet region) :
    vSeg rail first last (mirrorPoint side ⁻¹' region) = vSeg rail (side-last) (side-first) region := by
  rw [vSeg_apply _ _ _ ((preserves side).measurable regular),vSeg_apply _ _ _ regular]
  have sets : vPoint rail ⁻¹' (mirrorPoint side ⁻¹' region) ∩ Icc first last =
      (fun value : ℝ => side-value) ⁻¹' (vPoint rail ⁻¹' region ∩ Icc (side-last) (side-first)) := by
    ext value
    have same : mirrorPoint side (vPoint rail value) = vPoint rail (side-value) := by ext axis; fin_cases axis <;> rfl
    change (mirrorPoint side (vPoint rail value) ∈ region ∧ first ≤ value ∧ value ≤ last) ↔
      (vPoint rail (side-value) ∈ region ∧ side-last ≤ side-value ∧ side-value ≤ side-first)
    rw [same]; apply and_congr_right; intro _
    constructor <;> rintro ⟨low,high⟩ <;> constructor <;> linarith
  rw [sets]; exact (Measure.measurePreserving_sub_left volume side).measure_preimage
    (((measurable_vPoint rail) regular).inter measurableSet_Icc).nullMeasurableSet

theorem middle_mirror (extra : ℕ) {region : Set Plane} (regular : MeasurableSet region) :
    middle extra (mirrorPoint ((extra:ℝ)+15) ⁻¹' region) = middle extra region := by
  let side : ℝ := (extra:ℝ)+15
  let patch := rectangle (58/10) (side-58/10) (58/10) (side-58/10)
  have sets : mirrorPoint side ⁻¹' region ∩ patch = mirrorPoint side ⁻¹' (region ∩ patch) := by
    ext point
    change (mirrorPoint side point ∈ region ∧ (58/10 ≤ point 0 ∧ point 0 ≤ side-58/10) ∧
      58/10 ≤ point 1 ∧ point 1 ≤ side-58/10) ↔ (mirrorPoint side point ∈ region ∧
      (58/10 ≤ point 0 ∧ point 0 ≤ side-58/10) ∧ 58/10 ≤ side-point 1 ∧ side-point 1 ≤ side-58/10)
    apply and_congr_right; intro _; apply and_congr_right; intro _
    constructor <;> rintro ⟨low,high⟩ <;> constructor <;> linarith
  rw [middle,rectArea_eq_restrict,Measure.restrict_apply ((preserves side).measurable regular),Measure.restrict_apply regular,sets]
  exact (preserves side).measure_preimage (regular.inter (rect_measurable ..)).nullMeasurableSet

def flippedPos (size : ℕ) := relocate size 0 0 false true
def flippedSpan (size : ℕ) := relocate size 0 0 true false

theorem hboard_flip (size : ℕ) (edges : List GridLayer) (valid : bounded size 0 0 edges)
    {region : Set Plane} (regular : MeasurableSet region) :
    hBoard (edges.map GridLayer.real) (mirrorPoint size ⁻¹' region) = hBoard ((edges.map (flippedPos size)).map GridLayer.real) region := by
  induction edges with
  | nil => rfl
  | cons edge rest ih =>
    have rail : edge.pos ≤ 10*size := by simpa using (valid edge (by simp)).1
    have tail : bounded size 0 0 rest := fun item mem => valid item (List.mem_cons_of_mem _ mem)
    have coord : ((flippedPos size edge).real).pos = (size:ℝ)-edge.real.pos := by
      simp only [flippedPos,relocate,GridLayer.real,if_true,if_false,Nat.add_zero,Nat.cast_sub rail]; push_cast; ring
    simp only [List.map_cons,hBoard_cons,hseg _ _ _ _ regular,ih tail,coord]
    rfl

theorem vboard_flip (size : ℕ) (edges : List GridLayer) (valid : bounded size 0 0 edges)
    {region : Set Plane} (regular : MeasurableSet region) :
    vBoard (edges.map GridLayer.real) (mirrorPoint size ⁻¹' region) = vBoard ((edges.map (flippedSpan size)).map GridLayer.real) region := by
  induction edges with
  | nil => rfl
  | cons edge rest ih =>
    have span : edge.start+edge.len ≤ 10*size := by simpa using (valid edge (by simp)).2
    have tail : bounded size 0 0 rest := fun item mem => valid item (List.mem_cons_of_mem _ mem)
    have begin : (flippedSpan size edge).real.lo = (size:ℝ)-edge.real.hi := by
      simp only [flippedSpan,relocate,GridLayer.real,if_true,if_false,Nat.add_zero,Nat.cast_sub span]; push_cast; ring
    have finish : (flippedSpan size edge).real.hi = (size:ℝ)-edge.real.lo := by
      have ended : 10*size-(edge.start+edge.len)+edge.len=10*size-edge.start := by omega
      have room : edge.start ≤ 10*size := by omega
      simp only [flippedSpan,relocate,GridLayer.real,if_true,if_false,Nat.add_zero,ended,Nat.cast_sub room]; push_cast; ring
    simp only [List.map_cons,vBoard_cons,vseg _ _ _ _ regular,ih tail,begin,finish]
    rfl

theorem board_mirror_of_tables (size : ℕ) (edges : List GridLayer) (valid : bounded size 0 0 edges)
    (horizontal : table (edges.map (flippedPos size)) = table edges)
    (vertical : table (edges.map (flippedSpan size)) = table edges)
    {region : Set Plane} (regular : MeasurableSet region) :
    (hBoard (edges.map GridLayer.real) + vBoard (edges.map GridLayer.real)) (mirrorPoint size ⁻¹' region) =
    (hBoard (edges.map GridLayer.real) + vBoard (edges.map GridLayer.real)) region := by
  have hor := (boards_of_coefficients (fun rail part => DFunLike.congr_fun horizontal (rail,part))).1
  have ver := (boards_of_coefficients (fun rail part => DFunLike.congr_fun vertical (rail,part))).2
  simp only [Measure.add_apply,hboard_flip _ _ valid regular,vboard_flip _ _ valid regular,hor,ver]

#print axioms middle_mirror
#print axioms board_mirror_of_tables

end SqPack.Funded.Periodic.Mirrors
