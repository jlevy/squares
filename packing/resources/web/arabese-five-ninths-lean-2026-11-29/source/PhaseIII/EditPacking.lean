module

public import PhaseIII.Collar

@[expose] public section

open Set Complex PackingAudit MeasureTheory
open scoped BigOperators Classical ENNReal

namespace PackingPhaseIII

noncomputable def gridTile {k : ℕ} (u : Cell k) : Tile :=
  ⟨⟨(u.1.val:ℝ)+1/2,(u.2.val:ℝ)+1/2⟩,1,by simp⟩

theorem grid_closed {k : ℕ} (u : Cell k) (z : ℂ) :
    z∈(gridTile u).closed ↔ (u.1.val:ℝ)≤z.re ∧ z.re≤u.1.val+1 ∧ (u.2.val:ℝ)≤z.im ∧ z.im≤u.2.val+1 := by
  constructor
  · rintro ⟨x,y,hx,hy,rfl⟩
    simp [gridTile,Tile.point]
    exact ⟨by linarith [(abs_le.mp hx).1],by linarith [(abs_le.mp hx).2],
           by linarith [(abs_le.mp hy).1],by linarith [(abs_le.mp hy).2]⟩
  · rintro ⟨a,b,c,d⟩
    refine ⟨z.re-(u.1.val+1/2),z.im-(u.2.val+1/2),abs_le.mpr ⟨by linarith,by linarith⟩,
      abs_le.mpr ⟨by linarith,by linarith⟩,?_⟩
    apply Complex.ext <;> simp [gridTile,Tile.point]

theorem grid_inside {k : ℕ} (u : Cell k) (z : ℂ) (h : z∈(gridTile u).inside) :
    (u.1.val:ℝ)<z.re ∧ z.re<u.1.val+1 ∧ (u.2.val:ℝ)<z.im ∧ z.im<u.2.val+1 := by
  obtain ⟨x,y,hx,hy,rfl⟩ := h
  simp [gridTile,Tile.point]
  exact ⟨by linarith [(abs_lt.mp hx).1],by linarith [(abs_lt.mp hx).2],
         by linarith [(abs_lt.mp hy).1],by linarith [(abs_lt.mp hy).2]⟩

theorem grid_disjoint {k : ℕ} : Pairwise fun i j : Cell k => Disjoint (gridTile i).inside (gridTile j).inside := by
  intro i j h
  apply Set.disjoint_left.mpr
  intro z hi hj
  obtain ⟨a,b,c,d⟩ := grid_inside _ _ hi
  obtain ⟨a',b',c',d'⟩ := grid_inside _ _ hj
  have eq (i j : Fin k) {x : ℝ} (a : (i.val:ℝ)<x) (b : x < i.val+1) (a' : (j.val:ℝ)<x) (b' : x<j.val+1) : i=j := by
    have fir : i.val<j.val+1 := by exact_mod_cast a.trans b'
    have sec : j.val < i.val+1 := by exact_mod_cast a'.trans b
    exact Fin.ext (by omega)
  exact h (Prod.ext (eq _ _ a b a' b') (eq _ _ c d c' d'))

theorem grid_covers {L : ℝ} {z : ℂ} (hz : z∈container L) :
    ∃ u : Cell (⌈L⌉₊+1), z∈(gridTile u).closed := by
  obtain ⟨a,b,c,d⟩ := hz
  have pick (x : ℝ) (hx : 0≤x) (h : x≤L) : ∃ i : Fin (⌈L⌉₊+1), (i.val:ℝ)≤x ∧ x ≤ i.val+1 := by
    have ub := (Nat.floor_mono h).trans (Nat.floor_le_ceil L)
    exact ⟨⟨⌊x⌋₊,Nat.lt_succ_of_le ub⟩,Nat.floor_le hx,(Nat.lt_floor_add_one x).le⟩
  obtain ⟨i,hi,hi'⟩ := pick _ a b
  obtain ⟨j,hj,hj'⟩ := pick _ c d
  exact ⟨(i,j),(grid_closed _ _).mpr ⟨hi,hi',hj,hj'⟩⟩

theorem true_cell {k : ℕ} {U : Cell k → Bool} {s : ℝ} (hs : 0<s) {z : ℂ} (color : raster s U z=true) :
    ∃ C : Cell k, U C=true ∧ z ∈ cell s C := by
  let i := indexAt s z.re
  let j := indexAt s z.im
  change latticeValue false U i j=true at color
  unfold latticeValue at color
  split at color
  next good =>
    obtain ⟨hi,hj⟩ := good
    refine ⟨(⟨i.toNat,by omega⟩,⟨j.toNat,by omega⟩),color,?_⟩
    have ei : (i.toNat:ℝ)=(i:ℝ) := by exact_mod_cast (Int.toNat_of_nonneg hi.1)
    have ej : (j.toNat:ℝ)=(j:ℝ) := by exact_mod_cast (Int.toNat_of_nonneg hj.1)
    change ((_≤z.re ∧ z.re≤_) ∧ (_≤z.im ∧ z.im≤_))
    dsimp [midpoint]; rw [ei,ej]
    have bx := index_bounds hs z.re; have by' := index_bounds hs z.im
    change (i:ℝ)*s≤_ ∧ _ < ((i:ℝ)+1)*s at bx
    change (j:ℝ)*s≤_ ∧ _ < ((j:ℝ)+1)*s at by'
    refine ⟨⟨?_,?_⟩,⟨?_,?_⟩⟩ <;> linarith [bx.1,bx.2,by'.1,by'.2]
  next => contradiction

noncomputable def kept {L : ℝ} {n k : ℕ} (P : Packing L n) (s : ℝ) (U : Cell k → Bool) : Finset (Fin n) :=
  Finset.univ.filter fun i => ∀ z ∈ (P.tile i).closed, raster s U z=false

noncomputable def filled {k : ℕ} (L s : ℝ) (U : Cell k → Bool) : Finset (Cell (⌈L⌉₊+1)) :=
  Finset.univ.filter fun i => ∀ z ∈ (gridTile i).closed, raster s U z=true

abbrev EditIndex {L : ℝ} {n k : ℕ} (P : Packing L n) (s : ℝ) (U : Cell k → Bool) :=
  ↥(kept P s U) ⊕ ↥(filled L s U)

noncomputable def editedTile {L : ℝ} {n k : ℕ} (P : Packing L n) (s : ℝ) (U : Cell k → Bool) :
    EditIndex P s U → Tile := Sum.elim (fun i => P.tile i.val) (fun j => gridTile j.val)

/-- Actual reindexed packing built from retained original tiles and new
aligned grid tiles, using a concrete predicate on every closed square. -/
noncomputable def editPacking {L : ℝ} {n k : ℕ} (P : Packing L n) {s : ℝ}
    (side : (k:ℝ)*s=L) (hs : 0<s) (U : Cell k → Bool) :
    Packing L (Fintype.card (EditIndex P s U)) := by
  let e := (Fintype.equivFin (EditIndex P s U)).symm
  have cont (i : EditIndex P s U) : (editedTile P s U i).closed ⊆ container L := by
    cases i with
    | inl i => exact P.contained _
    | inr j =>
      intro z hz
      obtain ⟨C,_,hh⟩ := true_cell hs ((Finset.mem_filter.mp j.property).2 z hz)
      exact cell_subset side hs.le C hh
  have mixed (i : ↥(kept P s U)) (j : ↥(filled L s U)) : Disjoint (P.tile i).inside (gridTile j.val).inside := by
    apply Set.disjoint_left.mpr
    intro z hi hj
    have a := (Finset.mem_filter.mp i.property).2 z (inside_closed _ hi)
    have b := (Finset.mem_filter.mp j.property).2 z (inside_closed _ hj)
    exact Bool.noConfusion (a.symm.trans b)
  have sep : Pairwise fun i j : EditIndex P s U => Disjoint (editedTile P s U i).inside (editedTile P s U j).inside := by
    intro i j h
    cases i with
    | inl i =>
      cases j with
      | inl j => exact P.separate _ _ (fun he => h (congrArg Sum.inl (Subtype.ext he)))
      | inr j => exact mixed i j
    | inr i =>
      cases j with
      | inl j => exact (mixed j i).symm
      | inr j => exact grid_disjoint (fun he => h (congrArg Sum.inr (Subtype.ext he)))
  exact ⟨fun i => editedTile P s U (e i),fun i => cont (e i),fun _ _ h => sep (e.injective.ne h)⟩

theorem tile_diameter (q : Tile) {z w : ℂ} (hz : z∈q.closed) (hw : w∈q.closed) : ‖z-w‖≤2 := by
  have h := norm_sub_le_norm_sub_add_norm_sub z q.center w
  rw [norm_sub_rev q.center] at h
  linarith [tile_radius _ hz,tile_radius _ hw]

theorem lost_in_collar {L : ℝ} {n m : ℕ} (P : Packing L n) {s : ℝ}
    (side : ((m+1:ℕ):ℝ)*s=L) (hs : 0<s) (hs' : s≤1/4) (U : Cell (m+1) → Bool) :
    (container L \ ⋃ i, ((editPacking P side hs U).tile i).closed) ⊆ voidSet P ∪ collar U s := by
  intro z hz
  by_cases hzv : z∈voidSet P
  · exact Or.inl hzv
  right
  by_contra outside
  have same (w : ℂ) (hw : ‖z-w‖≤2) : raster s U z=raster s U w :=
    by_contra fun bad => outside (changed_in_collar U hs hs' hw bad)
  have excluded (j : EditIndex P s U) : z∉(editedTile P s U j).closed := by
    intro hit
    apply hz.2
    refine Set.mem_iUnion.mpr ⟨Fintype.equivFin _ j,?_⟩
    change z∈(editedTile P s U ((Fintype.equivFin _).symm ((Fintype.equivFin _) j))).closed
    simpa using hit
  cases c : raster s U z with
  | true =>
    obtain ⟨j,hj⟩ := grid_covers hz.1
    have good : j∈filled L s U := by
      refine Finset.mem_filter.mpr ⟨Finset.mem_univ _,fun w hw => ?_⟩
      exact (same w (tile_diameter _ hj hw)).symm.trans c
    exact excluded (.inr ⟨j,good⟩) hj
  | false =>
    have occ : z∈⋃ i, (P.tile i).inside := by by_contra no; exact hzv ⟨hz.1,no⟩
    obtain ⟨i,hi⟩ := Set.mem_iUnion.mp occ
    have h := inside_closed _ hi
    have good : i∈kept P s U := by
      refine Finset.mem_filter.mpr ⟨Finset.mem_univ _,fun w hw => ?_⟩
      exact (same w (tile_diameter _ h hw)).symm.trans c
    exact excluded (.inl ⟨i,good⟩) h

end PackingPhaseIII
