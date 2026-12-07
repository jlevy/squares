import Sq27.Data
import Sq27.CP
import Sq27.Run
import Sq27.Proj

/-!
# 27 unit squares do not fit in a square of side below `5 + √2/2`

The theorem `s27_lower_bound` assembles the argument.  Its two hypotheses are the two kinds of
finite facts that the computations establish; everything else is proved here or in
packing-26-unit-squares (MIT licence, Michael Lingzhi Li), on the standard axioms `propext`,
`Classical.choice` and `Quot.sound`.

* `hex : ExternalRun27 supports27`.  Each of the 7,479 exclusion supports has a certificate that
  the Lean checker `SqCheck.checkCertFast` of packing-26-unit-squares accepts.  The certificates are
  regenerated from their recipes, compared with their SHA-256 digests, and run through its
  executable `sqcheck` (`s27_lean_replay.py`).  That the header of each certificate is the rack
  (`HeaderOK27`, part of `ExternalRun27`) is checked by the executable `sqhead` on the same file
  (`s27_lean_headers.py`; `Sq27.externalRun27_of_checks`).  `Sq26.checkCertFast_sound` turns each
  acceptance into the statement that no family of unit squares has the class conditions for the
  support (`Sq27.excluded_of_run`).
* `hproj : ExternalProj27 projA27`.  Each of the 92 classes that are not excluded has a projection
  tree certificate (86 trees, and for the six attained classes their stored certificates) that the cached tree
  walk `SqCheck.treeRunFastG` of packing-26-unit-squares accepts with the leaf test `leafOk27`
  (`lean_checker/SqLeaf27*.lean`, the corner test of `s27_opposite.py` in exact rational interval
  arithmetic).  The certificates are regenerated from their recipes and run through the executable
  `sqproj` (`s27_lean_projections.py`).  `Sq27.projected_of_run` turns each acceptance into
  `SideGEH` for the class: the walk is sound by the tree induction of packing-26-unit-squares
  (`tf_runG`, `treeNeeds_tileFam`), and the leaf test is proved sound here (`Sq27.leafOk27_sound`:
  the geometry of `S27Endpoint.lean`, the interval calculus of `Sq27/Leaf*.lean`).

The mark property of the rack (`cp_27`) and the four reflections of the rack (`symPerms_sym`) are
proved here.  The cover of all `C(32,5) = 201376` sets of five vacant marks (`cover27`) is a
finite computation evaluated by the Lean kernel (`decide +kernel`, `Data.lean`); no compiled code
is trusted.
-/

noncomputable section

namespace Sq27

open Sq26

theorem ρ27_lt_half : ρ27 < 1 / 2 := by
  unfold ρ27
  push_cast
  norm_num

theorem H_le_B27 : H ≤ B27 := by
  have h : Real.sqrt 2 ≤ 141424 / 100000 := by
    rw [Real.sqrt_le_iff]
    constructor <;> norm_num
  unfold H B27
  push_cast
  linarith

theorem cp_B27 : CP B27 marks27 ρ27 := cp_27

/-- The argument with the 92 non-excluded classes given as `SideGEH` statements, whatever their
proof. -/
theorem s27_lower_bound_of_sideGEH
    (hex : ExternalRun27 supports27)
    (hproj : ∀ m ∈ projA27, SideGEH B27 marks27 ρ27 (maskSet m)) :
    ∀ s : ℝ, Packs 27 s → H ≤ s := by
  intro s hpack
  by_cases hs : s ≤ B27
  · refine side_ge_of_sideGEH (n := 27) ρ27_lt_half cp_B27 ?_ hs hpack
    intro A hA
    have hU : Aᶜ.card = 5 := by rw [Finset.card_compl, Fintype.card_fin, hA]
    obtain ⟨σ, hσ, m, hm, hsub⟩ := cover27 Aᶜ hU
    refine ⟨σ, symPerms_sym σ hσ, ?_⟩
    have hA' : (Aᶜ.map σ.toEmbedding)ᶜ = A.map σ.toEmbedding := by
      ext x
      simp [Finset.mem_map_equiv]
    rw [← hA']
    rcases List.mem_append.1 hm with hm1 | hm2
    · exact SideGEH.of_classExcluded (ClassExcluded.mono hsub (excluded_of_run hex m hm1))
    · have hcard : ((Aᶜ.map σ.toEmbedding)ᶜ).card ≤ (maskSet m).card := by
        rw [Finset.card_compl, Finset.card_map, hU, projA27_card m hm2, Fintype.card_fin]
      have heq : maskSet m = (Aᶜ.map σ.toEmbedding)ᶜ := Finset.eq_of_subset_of_card_le hsub hcard
      rw [← heq]
      exact hproj m hm2
  · exact le_trans H_le_B27 (le_of_lt (not_le.1 hs))

/-- **No packing of 27 unit squares has side below `H = 5 + √2/2`.**  Conditional on the two
families of finite facts `hex` and `hproj` described above: the certificates of the exclusion
supports and the projection tree certificates of the 92 other classes. -/
theorem s27_lower_bound
    (hex : ExternalRun27 supports27)
    (hproj : ExternalProj27 projA27) :
    ∀ s : ℝ, Packs 27 s → H ≤ s :=
  s27_lower_bound_of_sideGEH hex (projected_of_run hproj)

/-- The same statement for sides below `H`. -/
theorem not_packs_27_below
    (hex : ExternalRun27 supports27)
    (hproj : ExternalProj27 projA27) :
    ∀ s : ℝ, s < H → ¬ Packs 27 s :=
  fun s hs hp => absurd (s27_lower_bound hex hproj s hp) (not_le.2 hs)

end Sq27

#check @Sq27.s27_lower_bound
#print axioms Sq27.s27_lower_bound
#print axioms Sq27.projected_of_run
#print axioms Sq27.leafOk27_sound
#print axioms Sq27.cp_27
#print axioms Sq27.excluded_of_run
#print axioms Sq27.cover_sound
#print axioms Sq27.cover27
