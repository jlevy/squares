/-
This lane's own Lean file for the stage 4 review of issue 1293. It imports only modules of
the source outside `ConjectureLab.Pack18.Verified` and `AllClasses`, so it needs none of the
276 traces. It restates the source's top-level proof with the 187 exclusions as a hypothesis,
and asks Lean for the axioms of the parts that were built here.
-/
import ConjectureLab.Pack18.Coordinates
import ConjectureLab.Pack18.Reduction
import ConjectureLab.Pack18.Complete
import ConjectureLab.Pack18.Subsets
import ConjectureLab.Pack18.PartitionData

open ConjectureLab.Pack18

/-- Everything but the exclusions: if all 187 classes are excluded, the exact side follows. -/
theorem r1293_conditional (excluded : ∀ i, Excluded i) (L : ℝ) :
    (∃ x y θ : Fin 18 → ℝ, Admissible L x y θ) ↔ (7 + Real.sqrt 7) / 2 ≤ L := by
  refine (exists_admissible_iff L).trans ?_
  rw [fits_angles_iff]
  constructor
  · rintro ⟨_, hp⟩
    exact lower_real (centered_of_exclusions excluded) hp
  · intro h
    obtain ⟨p, hp⟩ := upper_bound
    exact ⟨p, hp.enlarge h⟩

/-- The upper bound in the coordinates of the public statement, with no hypothesis. -/
theorem r1293_upper (L : ℝ) (h : (7 + Real.sqrt 7) / 2 ≤ L) :
    ∃ x y θ : Fin 18 → ℝ, Admissible L x y θ := by
  refine (exists_admissible_iff L).mpr ?_
  rw [fits_angles_iff]
  obtain ⟨p, hp⟩ := upper_bound
  exact ⟨p, hp.enlarge h⟩

#check @r1293_conditional
#check @r1293_upper
#print axioms r1293_conditional
#print axioms r1293_upper
#print axioms upper_bound
#print axioms Rack.cover
#print axioms canonical
#print axioms terminal_count
#print axioms routes_checked
#print axioms checked_partitions
#print axioms centered_of_exclusions
#print axioms checked_class
#print axioms Clip.exclude_many
#print axioms Block.complete
#print axioms CutTree.sound
#print axioms Clip.scene_to_instance
#print axioms lower_real
#print axioms exists_admissible_iff
