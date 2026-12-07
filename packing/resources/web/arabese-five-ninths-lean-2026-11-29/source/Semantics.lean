module

public import PhaseIII

@[expose] public section

open Set Complex MeasureTheory
open PackingAudit PackingPhaseIII

namespace IndependentAudit

/-- Explicit Euclidean square with arbitrary angle, translated from the centered
Cartesian unit box. The hypotheses below use topological interiors of these sets. -/
noncomputable def square (c : ℂ) (θ : ℝ) : Set ℂ :=
  (fun t : ℝ × ℝ => c + cexp ((θ : ℂ)*I) * (t.1 + t.2*I)) ''
    (Icc (-(1/2 : ℝ)) (1/2) ×ˢ Icc (-(1/2 : ℝ)) (1/2))

noncomputable def pose (c : ℂ) (θ : ℝ) : Tile :=
  ⟨c, cexp ((θ : ℂ)*I), by simp [Complex.norm_exp]⟩

theorem every_direction (q : Tile) : q = pose q.center q.direction.arg := by
  have h := Complex.norm_mul_exp_arg_mul_I q.direction
  rw [q.unit] at h
  cases q
  congr 1
  simpa [pose] using h.symm

private noncomputable def coords (q : Tile) : (ℝ × ℝ) ≃ₜ ℂ :=
  (Complex.equivRealProdCLM.symm.toHomeomorph.trans q.rotate.toHomeomorph).trans
    (Homeomorph.addLeft q.center)

theorem as_closed (c : ℂ) (θ : ℝ) : (pose c θ).closed = square c θ := by
  rw [tile_closed_image]
  unfold square
  congr 1
  funext t
  exact (pose c θ).chart_point t

theorem actual_interior (q : Tile) : interior q.closed = q.inside := by
  rw [tile_closed_image]
  change interior ((coords q) '' _) = _
  rw [←Homeomorph.image_interior, interior_prod_eq, interior_Icc]
  ext z
  constructor
  · rintro ⟨⟨x,y⟩,⟨hx,hy⟩,rfl⟩
    exact ⟨x,y,abs_lt.mpr hx,abs_lt.mpr hy,q.chart_point _⟩
  · rintro ⟨x,y,hx,hy,rfl⟩
    exact ⟨(x,y),⟨abs_lt.mp hx,abs_lt.mp hy⟩,q.chart_point _⟩

theorem closed_waste {L : ℝ} {n : ℕ} (P : Packing L n) (hL : 0≤L) :
    volume.real (container L \ ⋃ i, (P.tile i).closed) = L^2 - n := by
  have h : (container L \ ⋃ i, (P.tile i).inside) =ᵐ[volume] (container L \ ⋃ i, (P.tile i).closed) := Filter.EventuallyEqSet.diff Filter.EventuallyEq.rfl
    (Filter.EventuallyEqSet.iUnion (fun i => interior_ae_closed (P.tile i)))
  change _ = waste L n
  rw [←packing_area P hL]
  exact congrArg ENNReal.toReal (measure_congr h.symm)

/-- No submitted packing, waste, or orientation type occurs in the statement. -/
theorem area_outside_squares :
    ∀ δ : ℝ, 0<δ → δ≤1/2 → ∃ c > (0:ℝ), ∃ L₀ > (0:ℝ),
      ∀ L : ℝ, L₀≤L → δ≤L-⌊L⌋ → L-⌊L⌋≤1-δ →
      ∀ (n : ℕ) (centers : Fin n → ℂ) (angles : Fin n → ℝ),
        (∀ i, square (centers i) (angles i) ⊆ {z : ℂ | 0≤z.re ∧ z.re≤L ∧ 0≤z.im ∧ z.im≤L}) →
        (Pairwise fun i j => Disjoint (interior (square (centers i) (angles i)))
                                    (interior (square (centers j) (angles j)))) →
        c*L^(5/9:ℝ) ≤ volume.real
          ({z : ℂ | 0≤z.re ∧ z.re≤L ∧ 0≤z.im ∧ z.im≤L} \ ⋃ i, square (centers i) (angles i)) := by
  intro δ hd hh
  obtain ⟨c,hc,T,hT,H⟩ := unrestricted_five_ninths δ hd hh
  refine ⟨c,hc,T,hT,?_⟩
  intro L hL lo hi n centers angles hc' hs
  let P : Packing L n := {
    tile := fun i => pose (centers i) (angles i)
    contained := fun i => (as_closed ..) ▸ hc' i
    separate := fun i j hij => by
      rw [←actual_interior, ←actual_interior, as_closed, as_closed]
      exact hs hij }
  have area := closed_waste P (hT.le.trans hL)
  change volume.real (container L \ ⋃ i, (pose (centers i) (angles i)).closed) = _ at area
  simp only [as_closed] at area
  exact (H L hL lo hi n P).trans_eq area.symm

/-- Finiteness follows from area even when the indexing type is arbitrary. -/
theorem finite_family {ι : Type*} {L : ℝ} (hL : 0 ≤ L)
    (c : ι → ℂ) (θ : ι → ℝ)
    (hc : ∀ i, square (c i) (θ i) ⊆ container L)
    (hs : Pairwise fun i j => Disjoint (interior (square (c i) (θ i)))
                                     (interior (square (c j) (θ j)))) : Finite ι := by
  rcases finite_or_infinite ι with hf | hInf
  · exact hf
  · letI := hInf
    obtain ⟨m,hm⟩ := exists_nat_gt (L^2)
    let f : Fin m → ι := fun j => Infinite.natEmbedding ι j.val
    have inj : Function.Injective f := (Infinite.natEmbedding ι).injective.comp Fin.val_injective
    let P : Packing L m := {
      tile := fun j => pose (c (f j)) (θ (f j))
      contained := fun j => (as_closed ..) ▸ hc (f j)
      separate := fun i j hij => by
        rw [←actual_interior,←actual_interior,as_closed,as_closed]
        exact hs (fun eq => hij (inj eq)) }
    exact False.elim (not_lt_of_ge (packing_count P hL) hm)

/-- The literal uncovered-area theorem even permits an unspecified index type. -/
theorem arbitrary_family_area :
    ∀ δ : ℝ, 0<δ → δ≤1/2 → ∃ c > (0:ℝ), ∃ L₀ > (0:ℝ),
      ∀ L : ℝ, L₀≤L → δ≤L-⌊L⌋ → L-⌊L⌋≤1-δ →
      ∀ (ι : Type*) (centers : ι → ℂ) (angles : ι → ℝ),
        (∀ i, square (centers i) (angles i) ⊆ {z : ℂ | 0≤z.re ∧ z.re≤L ∧ 0≤z.im ∧ z.im≤L}) →
        (Pairwise fun i j => Disjoint (interior (square (centers i) (angles i)))
                                    (interior (square (centers j) (angles j)))) →
        c*L^(5/9:ℝ) ≤ volume.real
          ({z : ℂ | 0≤z.re ∧ z.re≤L ∧ 0≤z.im ∧ z.im≤L} \ ⋃ i, square (centers i) (angles i)) := by
  classical
  intro δ hd hh
  obtain ⟨c,hc,T,hT,H⟩ := area_outside_squares δ hd hh
  refine ⟨c,hc,T,hT,?_⟩
  intro L hL lo hi ι centers angles hc' hs
  letI := finite_family (hT.le.trans hL) centers angles hc' hs
  letI := Fintype.ofFinite ι
  let e := (Fintype.equivFin ι).symm
  have bd := H L hL lo hi _ (fun j => centers (e j)) (fun j => angles (e j))
    (fun j => hc' (e j)) (fun i j hij => hs (fun eq => hij (e.injective eq)))
  rwa [e.surjective.iUnion_comp (fun i => square (centers i) (angles i))] at bd

#print axioms finite_family
#print axioms arbitrary_family_area
#print axioms every_direction
#print axioms actual_interior
#print axioms area_outside_squares
end IndependentAudit
