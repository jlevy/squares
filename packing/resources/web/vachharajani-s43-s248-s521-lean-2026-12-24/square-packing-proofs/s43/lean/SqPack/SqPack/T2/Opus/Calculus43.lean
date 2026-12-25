import SqPack.T2.Opus.Cover43
import SqPack.T2.Opus.Rules43Marks

/-! # The search for n = 43 as a calculus with a soundness theorem

`Refuted V K`: a finite derivation, by the kinds of steps the two programs use (`m43/PROOF43.md`, sections 5 - 7 and 10), that no family of tiles with the
vacant marks `V` has the tile of mark `i` in `K i` for every `i`. `Refuted.sound`: a derivation is a proof, so the branching and the cover of all cases are
no longer open. What is left for a class is ONE derivation from "everything is possible" (`isOptimal_43_of_refuted`), or, for a class that is its own mirror
image, one from "the tile of a mark on the axis has its centre in the left half" (`not_realizes_mirror`). The side conditions of the steps are what
`Rules43` and `Rules43Marks` prove for centres in polygons and turns in bins. -/

set_option linter.style.longLine false
set_option linter.unusedVariables false

noncomputable section

namespace SqPack.T2.Opus.Calculus43

open SqPack.T2.Opus.Rules43 (halfChord no_seven_rows no_seven_columns)
open SqPack.T2.Opus.Rack43 (rack reps nx ny mx idxX idxX_twice coords_x mem_iff_distance isOptimal_43_of_classes)
open SqPack.T2.Review43Marks (Realizes distance)

/-- The tiles of a packing as the search sees them: `T i` for every mark `i` that is not vacant. -/
structure Family (V : Finset (Fin 45)) (T : Fin 45 → USq) : Prop where
  fit : ∀ i, i ∉ V → (T i).closedSet ⊆ box 7
  apart : ∀ i j, i ∉ V → j ∉ V → i ≠ j → Disjoint (T i).closedSet (T j).closedSet
  own : ∀ i, i ∉ V → rack i ∈ (T i).closedSet
  nearest : ∀ i l, i ∉ V → distance (T i) (rack i) ≤ distance (T i) (rack l)

theorem family_of_realizes {V : Finset (Fin 45)} (h : Realizes 7 rack V) : ∃ T, Family V T := by
  classical
  obtain ⟨tiles, assign, fit, apart, rfl, inside, nearest⟩ := h
  have back : ∀ i, i ∉ (Finset.univ.map assign)ᶜ → ∃ k, assign k = i := by
    intro i hi
    have hi' : i ∈ Finset.univ.map assign := by
      by_contra k
      exact hi (Finset.mem_compl.mpr k)
    obtain ⟨k, _, hk⟩ := Finset.mem_map.mp hi'
    exact ⟨k, hk⟩
  obtain ⟨T, val⟩ : ∃ T : Fin 45 → USq, ∀ k, T (assign k) = tiles k :=
    ⟨Function.extend assign tiles (fun _ => ⟨0, 0, 0⟩), fun k => assign.injective.extend_apply tiles _ k⟩
  refine ⟨T, ?_, ?_, ?_, ?_⟩
  · intro i hi
    obtain ⟨k, rfl⟩ := back i hi
    rw [val]; exact fit k
  · intro i j hi hj ne
    obtain ⟨k, rfl⟩ := back i hi
    obtain ⟨l, rfl⟩ := back j hj
    rw [val, val]; exact apart k l fun e => ne (by rw [e])
  · intro i hi
    obtain ⟨k, rfl⟩ := back i hi
    rw [val]; exact inside k
  · intro i l hi
    obtain ⟨k, rfl⟩ := back i hi
    rw [val]; exact nearest k l

/-- Derivations. `K i` = the places (centre and turn) still possible for the tile of mark `i`. -/
inductive Refuted (V : Finset (Fin 45)) : (Fin 45 → Set USq) → Prop
  /-- A tile has no place left. -/
  | empty {K : Fin 45 → Set USq} (i : Fin 45) (hi : i ∉ V) (h : K i = ∅) : Refuted V K
  /-- Seven tiles have a certain chord of length 1 on one row. -/
  | rows {K : Fin 45 → Set USq} (v : ℝ) (t : Fin 7 → Fin 45) (inj : Function.Injective t) (ht : ∀ m, t m ∉ V)
      (h : ∀ m, ∀ S ∈ K (t m), |v - S.y| ≤ halfChord S) : Refuted V K
  /-- The same on one column. -/
  | columns {K : Fin 45 → Set USq} (v : ℝ) (t : Fin 7 → Fin 45) (inj : Function.Injective t) (ht : ∀ m, t m ∉ V)
      (h : ∀ m, ∀ S ∈ K (t m), |v - S.x| ≤ halfChord S) : Refuted V K
  /-- Walls and marks: every place that is dropped leaves the box, misses its mark, holds the mark of another tile, or is nearer to some mark. -/
  | marks {K : Fin 45 → Set USq} (i : Fin 45) (hi : i ∉ V) (A : Set USq)
      (h : ∀ S ∈ K i, S ∉ A → ¬S.closedSet ⊆ box 7 ∨ rack i ∉ S.closedSet ∨ (∃ j, j ∉ V ∧ j ≠ i ∧ rack j ∈ S.closedSet) ∨
        ∃ l, distance S (rack l) < distance S (rack i))
      (next : Refuted V (Function.update K i A)) : Refuted V K
  /-- Pair: every place that is dropped for tile `i` meets every possible place of tile `j`. -/
  | pair {K : Fin 45 → Set USq} (i j : Fin 45) (hi : i ∉ V) (hj : j ∉ V) (ne : i ≠ j) (A : Set USq)
      (h : ∀ S ∈ K i, S ∉ A → ∀ Z ∈ K j, ¬Disjoint S.closedSet Z.closedSet)
      (next : Refuted V (Function.update K i A)) : Refuted V K
  /-- Strip, rows: every place that is dropped for tile `t 0` has a certain chord on a row where the six others have one. -/
  | stripRows {K : Fin 45 → Set USq} (t : Fin 7 → Fin 45) (inj : Function.Injective t) (ht : ∀ m, t m ∉ V) (A : Set USq)
      (h : ∀ S ∈ K (t 0), S ∉ A → ∃ v : ℝ, |v - S.y| ≤ halfChord S ∧ ∀ m, m ≠ 0 → ∀ Z ∈ K (t m), |v - Z.y| ≤ halfChord Z)
      (next : Refuted V (Function.update K (t 0) A)) : Refuted V K
  /-- Strip, columns. -/
  | stripColumns {K : Fin 45 → Set USq} (t : Fin 7 → Fin 45) (inj : Function.Injective t) (ht : ∀ m, t m ∉ V) (A : Set USq)
      (h : ∀ S ∈ K (t 0), S ∉ A → ∃ v : ℝ, |v - S.x| ≤ halfChord S ∧ ∀ m, m ≠ 0 → ∀ Z ∈ K (t m), |v - Z.x| ≤ halfChord Z)
      (next : Refuted V (Function.update K (t 0) A)) : Refuted V K
  /-- Split of the places of one tile into two parts. -/
  | split {K : Fin 45 → Set USq} (i : Fin 45) (hi : i ∉ V) (A B : Set USq) (h : K i ⊆ A ∪ B)
      (a : Refuted V (Function.update K i A)) (b : Refuted V (Function.update K i B)) : Refuted V K

theorem update_mem {V : Finset (Fin 45)} {K : Fin 45 → Set USq} {T : Fin 45 → USq} {i : Fin 45} {A : Set USq}
    (mem : ∀ j, j ∉ V → T j ∈ K j) (h : T i ∈ A) : ∀ j, j ∉ V → T j ∈ Function.update K i A j := by
  intro j hj
  by_cases e : j = i
  · subst e
    first
      | (rw [Function.update_self]; exact h)
      | simpa using h
  · first
      | (rw [Function.update_of_ne e]; exact mem j hj)
      | simpa [Function.update, e] using mem j hj

/-- **Soundness of the search**: a derivation excludes every family of tiles. -/
theorem Refuted.sound {V : Finset (Fin 45)} {K : Fin 45 → Set USq} (h : Refuted V K) :
    ∀ T : Fin 45 → USq, Family V T → (∀ i, i ∉ V → T i ∈ K i) → False := by
  induction h with
  | empty i hi h =>
    intro T f mem
    have k := mem i hi
    rw [h] at k
    exact (Set.mem_empty_iff_false _).mp k
  | rows v t inj ht h =>
    intro T f mem
    exact no_seven_rows (v := v) (fun m => T (t m)) (fun m => f.fit _ (ht m))
      (fun a b ne => f.apart _ _ (ht a) (ht b) fun e => ne (inj e)) (fun m => h m _ (mem _ (ht m)))
  | columns v t inj ht h =>
    intro T f mem
    exact no_seven_columns (v := v) (fun m => T (t m)) (fun m => f.fit _ (ht m))
      (fun a b ne => f.apart _ _ (ht a) (ht b) fun e => ne (inj e)) (fun m => h m _ (mem _ (ht m)))
  | marks i hi A h next ih =>
    intro T f mem
    refine ih T f (update_mem mem ?_)
    by_contra hA
    rcases h _ (mem i hi) hA with k | k | ⟨j, hj, ne, k⟩ | ⟨l, k⟩
    · exact k (f.fit i hi)
    · exact k (f.own i hi)
    · exact Set.disjoint_left.mp (f.apart i j hi hj ne.symm) k (f.own j hj)
    · exact absurd (f.nearest i l hi) (not_le.mpr k)
  | pair i j hi hj ne A h next ih =>
    intro T f mem
    refine ih T f (update_mem mem ?_)
    by_contra hA
    exact h _ (mem i hi) hA _ (mem j hj) (f.apart i j hi hj ne)
  | stripRows t inj ht A h next ih =>
    intro T f mem
    refine ih T f (update_mem mem ?_)
    by_contra hA
    obtain ⟨v, h0, h1⟩ := h _ (mem _ (ht 0)) hA
    refine no_seven_rows (v := v) (fun m => T (t m)) (fun m => f.fit _ (ht m))
      (fun a b ne => f.apart _ _ (ht a) (ht b) fun e => ne (inj e)) (fun m => ?_)
    by_cases e : m = 0
    · subst e; exact h0
    · exact h1 m e _ (mem _ (ht m))
  | stripColumns t inj ht A h next ih =>
    intro T f mem
    refine ih T f (update_mem mem ?_)
    by_contra hA
    obtain ⟨v, h0, h1⟩ := h _ (mem _ (ht 0)) hA
    refine no_seven_columns (v := v) (fun m => T (t m)) (fun m => f.fit _ (ht m))
      (fun a b ne => f.apart _ _ (ht a) (ht b) fun e => ne (inj e)) (fun m => ?_)
    by_cases e : m = 0
    · subst e; exact h0
    · exact h1 m e _ (mem _ (ht m))
  | split i hi A B h a b iha ihb =>
    intro T f mem
    rcases h (mem i hi) with k | k
    · exact iha T f (update_mem mem k)
    · exact ihb T f (update_mem mem k)

/-- One derivation from "everything is possible" excludes the class. -/
theorem not_realizes {V : Finset (Fin 45)} (h : Refuted V fun _ => Set.univ) : ¬Realizes 7 rack V := by
  intro r
  obtain ⟨T, f⟩ := family_of_realizes r
  exact h.sound T f fun _ _ => Set.mem_univ _

/-- **The end**: 269 derivations give `s(43) = 7`. -/
theorem isOptimal_43_of_refuted (h : ∀ p ∈ reps, Refuted {p.1, p.2} fun _ => Set.univ) : IsOptimal 43 7 :=
  isOptimal_43_of_classes fun p hp => not_realizes (h p hp)

/-! ### The mirror cut -/

def flip (S : USq) : USq := ⟨7 - S.x, S.y, -S.angle⟩

def mir (p : Plane) : Plane := ![7 - p 0, p 1]

theorem mir_mir (p : Plane) : mir (mir p) = p := by
  funext k; fin_cases k
  · change (7 : ℝ) - (7 - p 0) = p 0; ring
  · rfl

theorem mir_box {p : Plane} (hp : p ∈ box 7) : mir p ∈ box 7 := by
  intro k
  fin_cases k
  · change (0 : ℝ) ≤ 7 - p 0 ∧ 7 - p 0 ≤ 7
    have h := hp 0
    constructor <;> linarith [h.1, h.2]
  · exact hp 1

theorem dist_flip (S : USq) (p : Plane) : distance (flip S) (mir p) = distance S p := by
  have hu : USq.u (flip S) (mir p) = -(S.u p) := by
    change (7 - p 0 - (7 - S.x)) * Real.cos (-S.angle) + (p 1 - S.y) * Real.sin (-S.angle) =
      -((p 0 - S.x) * Real.cos S.angle + (p 1 - S.y) * Real.sin S.angle)
    rw [Real.cos_neg, Real.sin_neg]; ring
  have hv : USq.v (flip S) (mir p) = S.v p := by
    change -(7 - p 0 - (7 - S.x)) * Real.sin (-S.angle) + (p 1 - S.y) * Real.cos (-S.angle) =
      -(p 0 - S.x) * Real.sin S.angle + (p 1 - S.y) * Real.cos S.angle
    rw [Real.cos_neg, Real.sin_neg]; ring
  change max |USq.u (flip S) (mir p)| |USq.v (flip S) (mir p)| = max |S.u p| |S.v p|
  rw [hu, hv, abs_neg]

theorem rack_mir (i : Fin 45) : rack (idxX i) = mir (rack i) := by
  funext k; fin_cases k
  · change ((nx (mx i.val) : ℤ) : ℝ) / 1000000 = 7 - ((nx i.val : ℤ) : ℝ) / 1000000
    rw [(coords_x i).1]; push_cast; ring
  · change ((ny (mx i.val) : ℤ) : ℝ) / 1000000 = ((ny i.val : ℤ) : ℝ) / 1000000
    rw [(coords_x i).2]

theorem mem_flip (S : USq) (p : Plane) : mir p ∈ (flip S).closedSet ↔ p ∈ S.closedSet := by
  rw [mem_iff_distance, mem_iff_distance, dist_flip]

theorem mem_flip' {S : USq} {p : Plane} (h : p ∈ (flip S).closedSet) : mir p ∈ S.closedSet :=
  (mem_flip S (mir p)).mp (by rw [mir_mir]; exact h)

theorem Family.mirror {V : Finset (Fin 45)} {T : Fin 45 → USq} (f : Family V T) (sym : ∀ i, i ∉ V → idxX i ∉ V) :
    Family V (fun i => flip (T (idxX i))) := by
  have marks : ∀ i, rack i = mir (rack (idxX i)) := fun i => by rw [← rack_mir, idxX_twice]
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro i hi p hp
    have h := mir_box (f.fit _ (sym i hi) (mem_flip' hp))
    rwa [mir_mir] at h
  · intro i j hi hj ne
    have ne' : idxX i ≠ idxX j := fun e => ne (by rw [← idxX_twice i, ← idxX_twice j, e])
    exact Set.disjoint_left.mpr fun p h1 h2 => Set.disjoint_left.mp (f.apart _ _ (sym i hi) (sym j hj) ne') (mem_flip' h1) (mem_flip' h2)
  · intro i hi
    change rack i ∈ (flip (T (idxX i))).closedSet
    rw [marks i]
    exact (mem_flip _ _).mpr (f.own _ (sym i hi))
  · intro i l hi
    change distance (flip (T (idxX i))) (rack i) ≤ distance (flip (T (idxX i))) (rack l)
    rw [marks i, marks l, dist_flip, dist_flip]
    exact f.nearest _ _ (sym i hi)

/-- **The mirror cut**: if the vacant pair is its own mirror image, the tile of a mark on the axis may be taken with its centre in the left half. -/
theorem not_realizes_mirror {V : Finset (Fin 45)} (sym : ∀ i, i ∉ V → idxX i ∉ V) (o : Fin 45) (axis : idxX o = o)
    (h : Refuted V (Function.update (fun _ => Set.univ) o {S : USq | S.x ≤ 7 / 2})) : ¬Realizes 7 rack V := by
  intro r
  obtain ⟨T, f⟩ := family_of_realizes r
  rcases le_total (T o).x (7 / 2) with k | k
  · exact h.sound T f (update_mem (fun _ _ => Set.mem_univ _) k)
  · refine h.sound _ (f.mirror sym) (update_mem (fun _ _ => Set.mem_univ _) ?_)
    change 7 - (T (idxX o)).x ≤ 7 / 2
    rw [axis]; linarith

end SqPack.T2.Opus.Calculus43

#print axioms SqPack.T2.Opus.Calculus43.Refuted.sound
#print axioms SqPack.T2.Opus.Calculus43.not_realizes
#print axioms SqPack.T2.Opus.Calculus43.isOptimal_43_of_refuted
#print axioms SqPack.T2.Opus.Calculus43.not_realizes_mirror
