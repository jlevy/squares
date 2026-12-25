import SqPack.Draft.R26CornerAtoms
import SqPack.Draft.R26AtomMeasure

noncomputable section

open MeasureTheory Set
open SqPack.Funded.AtomMeasure

namespace SqPack.Funded.Periodic.Near

def cut (profile : Table) := profile.filter (fun key => key.1 < 75 ∧ key.2 < 75)

def debits : List GridLayer := [⟨70,0,1,424⟩, ⟨70,10,1,405⟩, ⟨70,20,1,386⟩, ⟨70,30,1,135⟩, ⟨70,50,1,242⟩]

def credits : List GridLayer := [⟨70,9,1,405⟩, ⟨70,19,1,386⟩, ⟨70,29,1,135⟩, ⟨70,49,1,242⟩, ⟨70,57,1,424⟩]

theorem table_coefficient (edges : List GridLayer) (pos part : ℕ) :
    table edges (pos,part) = coefficient (atRail edges pos) part := by
  induction edges with
  | nil => simp [table,coefficient,atRail]
  | cons edge rest ih =>
    rw [table,Finsupp.add_apply,at_edge,ih]
    by_cases row : edge.pos = pos <;> simp [atRail,coefficient,row]

set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
theorem corrections : ∀ pos part : Fin 75,
    coefficient (atRail debits pos) part = atInteger pos debit part ∧
    coefficient (atRail credits pos) part = atInteger pos credit part := by decide +kernel

theorem outside (edges : List GridLayer) (shape : ∀ edge ∈ edges, edge.pos < 75 ∧ edge.start+edge.len ≤ 75)
    (pos part : ℕ) (away : ¬(pos < 75 ∧ part < 75)) : table edges (pos,part) = 0 := by
  induction edges with
  | nil => simp [table]
  | cons edge rest ih =>
    have ends := shape edge (by simp)
    have absent : ¬(edge.pos = pos ∧ edge.start ≤ part ∧ part < edge.start+edge.len) := by omega
    have tail := ih fun other mem => shape other (List.mem_cons_of_mem _ mem)
    simp [table,at_edge,absent,tail]

theorem balanced_tables : cut (table localLayers) + table debits = cut (table original) + table credits := by
  apply Finsupp.ext
  rintro ⟨pos,part⟩
  by_cases window : pos < 75 ∧ part < 75
  · let row : Fin 75 := ⟨pos,window.1⟩
    let idx : Fin 75 := ⟨part,window.2⟩
    obtain ⟨loss,gain⟩ := corrections row idx
    simpa only [Finsupp.add_apply,cut,Finsupp.filter_apply,if_pos window,table_coefficient,
      ← loss, ← gain] using (atom_identity row idx)
  · have removed := outside debits (by decide) pos part window
    have added := outside credits (by decide) pos part window
    simp [cut,Finsupp.filter_apply,window,removed,added]

def both (profile : Table) := realize hPoint profile + realize vPoint profile

theorem both_add (left right : Table) : both (left+right) = both left + both right := by
  simp only [both,map_add]; ac_rfl

theorem debit_total : both (table debits) univ = 3184 := by
  simp only [both,Measure.add_apply,horizontal,vertical,hBoard_univ,vBoard_univ,layerList_weight]
  norm_num [debits,GridLayer.weight]

theorem clipped_corner_loss (region : Set Plane) :
    both (cut (table original)) region ≤ both (cut (table localLayers)) region + 3184 := by
  have equal := congrArg both balanced_tables
  rw [both_add,both_add] at equal
  calc
    _ ≤ (both (cut (table original)) + both (table credits)) region := by
      rw [Measure.add_apply]; exact le_self_add
    _ = (both (cut (table localLayers)) + both (table debits)) region := congrArg (fun mass : Measure Plane => mass region) equal.symm
    _ ≤ _ := by
      rw [Measure.add_apply, ← debit_total]
      exact add_le_add le_rfl (measure_mono (μ := both (table debits)) (subset_univ region))

theorem off_window (chart : ℝ → ℝ → Plane) (meas : ∀ pos, Measurable (chart pos)) (normal along : Fin 2)
    (coords : ∀ pos value, chart pos value normal = pos ∧ chart pos value along = value)
    {region : Set Plane} (regular : MeasurableSet region)
    (near : ∀ point ∈ region, ∀ axis, point axis ≤ 371/50) (key : Key) (away : ¬(key.1 < 75 ∧ key.2 < 75)) :
    atom chart key region = 0 := by
  apply trace_off _ (meas _) _ _ regular
  intro value span mem
  have across := near _ mem normal
  have inline := near _ mem along
  rw [(coords _ _).1] at across
  rw [(coords _ _).2] at inline
  have alternatives : 75 ≤ key.1 ∨ 75 ≤ key.2 := by omega
  rcases alternatives with rail | part
  · have bound : (75:ℝ) ≤ (key.1:ℝ) := by exact_mod_cast rail
    linarith
  · have bound : (75:ℝ) ≤ (key.2:ℝ) := by exact_mod_cast part
    linarith only [inline,span.1,bound]

theorem cut_near (profile : Table) {region : Set Plane} (regular : MeasurableSet region)
    (near : ∀ point ∈ region, ∀ axis, point axis ≤ 371/50) : both (cut profile) region = both profile region := by
  unfold both cut
  rw [Measure.add_apply, Measure.add_apply]
  exact congrArg₂ (· + ·) (filter_region _ _ _ (off_window hPoint measurable_hPoint 1 0 (by intros; exact ⟨rfl,rfl⟩) regular near) _)
    (filter_region _ _ _ (off_window vPoint measurable_vPoint 0 1 (by intros; exact ⟨rfl,rfl⟩) regular near) _)

theorem physical_corner_loss {region : Set Plane} (regular : MeasurableSet region)
    (near : ∀ point ∈ region, ∀ axis, point axis ≤ 371/50) :
    (hBoard (original.map GridLayer.real) + vBoard (original.map GridLayer.real)) region ≤
      (hBoard (localLayers.map GridLayer.real) + vBoard (localLayers.map GridLayer.real)) region + 3184 := by
  have step := clipped_corner_loss region
  rw [cut_near _ regular near,cut_near _ regular near] at step
  simpa only [both,horizontal,vertical] using step

#print axioms balanced_tables
#print axioms debit_total
#print axioms clipped_corner_loss
#print axioms physical_corner_loss

end SqPack.Funded.Periodic.Near
