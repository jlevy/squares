import SqPack.Cover

namespace SqPack.T2.Review43Marks

noncomputable def distance (tile : USq) (point : Plane) : ℝ := max |tile.u point| |tile.v point|

def Hits (target : ℝ) (marks : Fin 45 → Plane) : Prop :=
  ∀ tile : USq, tile.closedSet ⊆ box target → ∃ label, marks label ∈ tile.closedSet

def Realizes (target : ℝ) (marks : Fin 45 → Plane) (vacant : Finset (Fin 45)) : Prop :=
  ∃ (tiles : Fin 43 → USq) (assign : Fin 43 ↪ Fin 45),
    (∀ idx, (tiles idx).closedSet ⊆ box target) ∧
    (∀ first second, first ≠ second → Disjoint (tiles first).closedSet (tiles second).closedSet) ∧
    vacant = (Finset.univ.map assign)ᶜ ∧
    (∀ idx, marks (assign idx) ∈ (tiles idx).closedSet) ∧
    ∀ idx label, distance (tiles idx) (marks (assign idx)) ≤ distance (tiles idx) (marks label)

theorem two_vacancies {side target : ℝ} {marks : Fin 45 → Plane} (below : side < target)
    (cover : Hits target marks) (packing : Packable 43 side) :
    ∃ vacant : Finset (Fin 45), vacant.card = 2 ∧ Realizes target marks vacant := by
  classical
  have positive : 0 < side := (by positivity : 0 < Real.sqrt (43 : ℝ)).trans_le
    (packing.sqrt_le (by decide))
  obtain ⟨tiles, fit, apart⟩ := packing
  let factor := target / side
  have grow : 1 < factor := (lt_div_iff₀ positive).mpr (by simpa using below)
  let grown := fun idx => (tiles idx).scaleCenter factor
  have fits (idx : Fin 43) : (grown idx).closedSet ⊆ box target := by
    simpa [grown, factor, positive.ne'] using USq.scaleCenter_subset_box grow (fit idx)
  have disjoint (first second : Fin 43) (different : first ≠ second) :
      Disjoint (grown first).closedSet (grown second).closedSet :=
    Set.disjoint_left.mpr fun _ one two => Set.disjoint_left.mp (apart first second different)
      (USq.inv_smul_mem_openSet grow one) (USq.inv_smul_mem_openSet grow two)
  choose assign nearest using fun idx : Fin 43 =>
    Finite.exists_min (fun label : Fin 45 => distance (grown idx) (marks label))
  have inside (idx : Fin 43) : marks (assign idx) ∈ (grown idx).closedSet := by
    obtain ⟨witness, hit⟩ := cover _ (fits idx)
    exact max_le_iff.mp ((nearest idx witness).trans (max_le (USq.mem_closedSet.mp hit).1 (USq.mem_closedSet.mp hit).2))
  have injective : Function.Injective assign := by
    intro first second equal
    by_contra different
    exact Set.disjoint_left.mp (disjoint first second different) (inside first) (equal ▸ inside second)
  let embedding : Fin 43 ↪ Fin 45 := ⟨assign, injective⟩
  refine ⟨(Finset.univ.map embedding)ᶜ, ?_, grown, embedding, fits, disjoint, rfl, inside, nearest⟩
  simp [Finset.card_compl]

theorem lower_bound {target : ℝ} {marks : Fin 45 → Plane} (cover : Hits target marks)
    (empty : ∀ vacant : Finset (Fin 45), vacant.card = 2 → ¬ Realizes target marks vacant)
    {side : ℝ} (packed : Packable 43 side) : target ≤ side := by
  by_contra! below
  obtain ⟨vacant, count, found⟩ := two_vacancies below cover packed
  exact empty vacant count found

theorem isOptimal_43_of_empty {marks : Fin 45 → Plane} (cover : Hits 7 marks)
    (empty : ∀ vacant : Finset (Fin 45), vacant.card = 2 → ¬ Realizes 7 marks vacant) : IsOptimal 43 7 :=
  ⟨packable_grid (k := 7) (by decide), fun _ packed => lower_bound cover empty packed⟩

#print axioms two_vacancies
#print axioms lower_bound
#print axioms isOptimal_43_of_empty

end SqPack.T2.Review43Marks
