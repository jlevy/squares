module

public import PhaseIII.Strip

@[expose] public section

open Complex MeasureTheory Set PackingAudit
open scoped BigOperators

namespace PackingPhaseIII

theorem tile_radius (q : Tile) {z : ℂ} (hz : z ∈ q.closed) : ‖z-q.center‖ ≤ 1 := by
  obtain ⟨x,y,hx,hy,rfl⟩ := hz
  simp only [Tile.point,add_sub_cancel_left,norm_mul,q.unit,one_mul]
  calc ‖(x:ℂ)+(y:ℂ)*I‖ ≤ ‖(x:ℂ)‖+‖(y:ℂ)*I‖ := norm_add_le _ _
    _ ≤ 1 := by simp only [Complex.norm_real,Real.norm_eq_abs,norm_mul,norm_I,mul_one]; linarith

theorem inside_closed (q : Tile) : q.inside ⊆ q.closed := by
  rintro z ⟨x,y,hx,hy,rfl⟩
  exact ⟨x,y,hx.le,hy.le,rfl⟩

private theorem interior_image (q : Tile) : q.inside =
    q.chart '' (Ioo (-(1/2:ℝ)) (1/2) ×ˢ Ioo (-(1/2:ℝ)) (1/2)) := by
  ext z
  constructor
  · rintro ⟨x,y,hx,hy,rfl⟩
    exact ⟨(x,y),⟨abs_lt.mp hx,abs_lt.mp hy⟩,q.chart_point _⟩
  · rintro ⟨⟨x,y⟩,⟨hx,hy⟩,rfl⟩
    exact ⟨x,y,abs_lt.mpr hx,abs_lt.mpr hy,q.chart_point _⟩

theorem measurable_interior (q : Tile) : MeasurableSet q.inside := by
  rw [interior_image]
  exact q.chart.measurableEmbedding.measurableSet_image' (measurableSet_Ioo.prod measurableSet_Ioo)

noncomputable def box (a : ℂ) (r : ℝ) : Set ℂ :=
  Complex.measurableEquivRealProd ⁻¹' (Icc (a.re-r) (a.re+r) ×ˢ Icc (a.im-r) (a.im+r))

theorem box_area (a : ℂ) {r : ℝ} (hr : 0 ≤ r) :
    volume (box a r) = ENNReal.ofReal ((2*r)^2) := by
  rw [box, Complex.volume_preserving_equiv_real_prod.measure_preimage
    ((measurableSet_Icc.prod measurableSet_Icc).nullMeasurableSet)]
  change ((volume : Measure ℝ).prod volume) _ = _
  rw [Measure.prod_prod,Real.volume_Icc,Real.volume_Icc,
    show a.re+r-(a.re-r)=2*r by ring, show a.im+r-(a.im-r)=2*r by ring,
    ← ENNReal.ofReal_mul (by positivity)]
  ring_nf

theorem mem_box {z a : ℂ} {r : ℝ} (h : ‖z-a‖ ≤ r) : z ∈ box a r := by
  have hr := abs_le.mp ((abs_re_le_norm (z-a)).trans h)
  have hi := abs_le.mp ((abs_im_le_norm (z-a)).trans h)
  simp only [sub_re,sub_im] at hr hi
  change (_ ≤ z.re ∧ z.re ≤ _) ∧ (_ ≤ z.im ∧ z.im ≤ _)
  refine ⟨⟨?_,?_⟩,⟨?_,?_⟩⟩ <;> linarith

/-- A uniform local density estimate from the original geometric conditions,
including squares which intersect the test region only at a point. -/
theorem family_count {ι : Type*} (T : ι → Tile)
    (disj : Pairwise fun i j => Disjoint (T i).inside (T j).inside) (a : ℂ) {r : ℝ} (hr : 0 ≤ r)
    (S : Finset ι) (hit : ∀ i ∈ S, ∃ z ∈ (T i).closed, ‖z-a‖ ≤ r) :
    (S.card : ℝ) ≤ (2*(r+2))^2 := by
  let B := box a (r+2)
  have subset : (⋃ i ∈ S, (T i).inside) ⊆ B := by
    refine Set.iUnion₂_subset fun i hi y hy => ?_
    obtain ⟨x,hx,ha⟩ := hit i hi
    have h1 := tile_radius _ (inside_closed _ hy)
    have h2 := tile_radius _ hx
    have h3 := norm_sub_le_norm_sub_add_norm_sub y (T i).center x
    have h4 := norm_sub_le_norm_sub_add_norm_sub y x a
    rw [norm_sub_rev (T i).center x] at h3
    apply mem_box
    linarith
  have finiteB : volume B ≠ ⊤ := by dsimp only [B]; rw [box_area a (by linarith)]; exact ENNReal.ofReal_ne_top
  have h := measureReal_mono subset finiteB
  rw [measureReal_biUnion_finset (fun i _ j _ h => disj h)
    (fun i _ => measurable_interior (T i))
    (fun i _ => by rw [PackingAudit.interior_area]; simp)] at h
  simpa [measureReal_def, PackingAudit.interior_area, B, box_area a (show 0 ≤ r+2 by linarith),
    ENNReal.toReal_ofReal (sq_nonneg _)] using h

theorem local_count {L : ℝ} {n : ℕ} (P : Packing L n) (a : ℂ) {r : ℝ} (hr : 0 ≤ r)
    (S : Finset (Fin n)) (hit : ∀ i ∈ S, ∃ z ∈ (P.tile i).closed, ‖z-a‖ ≤ r) :
    (S.card : ℝ) ≤ (2*(r+2))^2 :=
  family_count P.tile (fun _ _ h => P.separate _ _ h) a hr S hit

end PackingPhaseIII
