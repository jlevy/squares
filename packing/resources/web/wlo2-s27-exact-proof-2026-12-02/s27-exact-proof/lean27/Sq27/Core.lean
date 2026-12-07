import Sq26Lean.Framework.Classes
import Sq26Lean.Framework.Concentric

/-!
The reduction from a packing of `n` unit squares to the classes of a marked board, for the
threshold `H = 5 + √2/2` of the 27-square problem.

This is the argument of `Sq26.side_ge_of_sideGE_assigned` of packing-26-unit-squares
(`lean/Sq26Lean/Class/SideGE.lean`, MIT licence, Michael Lingzhi Li) with the constant
`U = (7 + 3√2)/2` replaced by `H`.  It uses their general framework (`ClassFamily`, `CP`,
`IsMarkSym`, `IsPacking.exists_classFamily`, board symmetries, `Packs`) unchanged.
-/

noncomputable section

namespace Sq27

open Sq26

variable {ι : Type*}

/-- The side of Göbel's packing of 27 unit squares: `H = 5 + √2/2`. -/
def H : ℝ := 5 + Real.sqrt 2 / 2

/-- Every family of unit squares with the class conditions on the board `L0`, for the assigned
set `A`, has side at least `H` in every axis-parallel container. -/
def SideGEH (L0 : ℝ) (mk : ι → Pt) (ρ : ℝ) (A : Finset ι) : Prop :=
  ∀ (c : ι → Pt) (θ : ι → ℝ), ClassFamily L0 mk ρ A c θ →
    ∀ (s : ℝ) (t : Pt), (∀ i ∈ A, unitSquare (c i) (θ i) ⊆ boardAt t s) → H ≤ s

theorem SideGEH.of_classExcluded {L0 ρ : ℝ} {mk : ι → Pt} {A : Finset ι}
    (h : ClassExcluded L0 mk ρ A) : SideGEH L0 mk ρ A := by
  intro c θ hF
  exact absurd hF (h c θ)

/-- Deleting squares keeps the class conditions. -/
theorem classFamily_mono {L0 ρ : ℝ} {mk : ι → Pt} {S A : Finset ι} {c : ι → Pt} {θ : ι → ℝ}
    (hSA : S ⊆ A) (hF : ClassFamily L0 mk ρ A c θ) : ClassFamily L0 mk ρ S c θ where
  wall i hi := hF.wall i (hSA hi)
  core i hi := hF.core i (hSA hi)
  nearest i hi j := hF.nearest i (hSA hi) j
  noAssigned i hi j hj hji := hF.noAssigned i (hSA hi) j (hSA hj) hji
  disjoint i hi j hj hij := hF.disjoint i (hSA hi) j (hSA hj) hij

/-- A class that contains an excluded class is excluded: if no family satisfies the conditions
for `S`, none does for a larger assigned set `A`. -/
theorem ClassExcluded.mono {L0 ρ : ℝ} {mk : ι → Pt} {S A : Finset ι} (hSA : S ⊆ A)
    (h : ClassExcluded L0 mk ρ S) : ClassExcluded L0 mk ρ A :=
  fun c θ hF => h c θ (classFamily_mono hSA hF)

/-- The class theorem for a board, with threshold `H`: if every set of `n` marks is, after a
symmetry of the marked board, the assigned set of a class with `SideGEH`, every packing of `n`
unit squares in a square of side `s ≤ L0` has `H ≤ s`. -/
theorem side_ge_of_sideGEH [Finite ι] {n : ℕ} {L0 ρ : ℝ} {mk : ι → Pt}
    (hρ : ρ < 1 / 2) (hCP : CP L0 mk ρ)
    (hcl : ∀ A : Finset ι, A.card = n → ∃ σ : Equiv.Perm ι, IsMarkSym L0 mk σ ∧
      SideGEH L0 mk ρ (A.map σ.toEmbedding))
    {s : ℝ} (hs : s ≤ L0) (hpack : Packs n s) : H ≤ s := by
  classical
  obtain ⟨c, θ, hP⟩ := hpack
  obtain ⟨a, c', θ', hinj, -, hc, hθ, hF⟩ := (hP.mono hs).exists_classFamily hρ hCP
  have hcard : (Finset.univ.image a).card = n := by
    rw [Finset.card_image_of_injective _ hinj, Finset.card_univ, Fintype.card_fin]
  obtain ⟨σ, ⟨h, hh⟩, hsg⟩ := hcl _ hcard
  have hF' := hF.markSym h hh
  refine hsg _ _ hF' s (h.pt (L0 - s) (0, 0)) ?_
  intro j hj
  have hj' : σ.symm j ∈ Finset.univ.image a := Finset.mem_map_equiv.1 hj
  obtain ⟨k, -, hk⟩ := Finset.mem_image.1 hj'
  refine (h.motion L0).unitSquare_subset (fun p hp => h.pt_mem_boardAt L0 hp) ?_
  rw [← hk, hc, hθ, ← board_eq_boardAt]
  exact hP.inside k

end Sq27
