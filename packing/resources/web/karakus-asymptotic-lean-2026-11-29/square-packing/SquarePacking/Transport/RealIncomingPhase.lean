module

public import SquarePacking.Transport.RealIncomingEnergy

/-! # The incoming phase on surviving labels of the corner-grid completion -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

theorem TransportDirection.verticalPhase_translated_gridSquare (d : TransportDirection)
    (z : ℤ × ℤ) (v p : Point) :
    (d.sectionTile ((gridSquare z).translate v)).verticalPhase p =
      gridPhase (d.physical.symm v).2 := by
  let q := (gridSquare z).translate v
  have hθ : q.signedAngle = 0 := abs_eq_zero.mp (by
    rw [q.abs_signedAngle]; exact gridSquare_inclination z)
  have hh : q.canonical = q := by unfold UnitSquare.canonical; rw [hθ]; rfl
  have h (j : ℤ) (x : ℝ) : gridPhase ((j : ℝ) + x) = gridPhase x := by
    rw [gridPhase_add, gridPhase_intCast, one_mul]
  cases d with
  | vertical =>
    change q.canonical.verticalPhase p = gridPhase v.2
    rw [hh, UnitSquare.verticalPhase, ← h z.2 v.2]
    apply congrArg gridPhase
    simp [q, gridSquare, UnitSquare.translate, UnitSquare.verticalLift, UnitSquare.coord]
    ring
  | horizontal =>
    change q.canonical.swapAxes.verticalPhase p = gridPhase v.1
    rw [hh, UnitSquare.verticalPhase, ← h z.1 v.1]
    apply congrArg gridPhase
    simp [q, gridSquare, UnitSquare.translate, UnitSquare.swapAxes, UnitSquare.verticalLift,
      UnitSquare.coord]
    ring

/-- In the incoming half-plane a surviving vertical trajectory over the lower grid,
or a horizontal trajectory over the left grid, has phase one. -/
theorem TransverseFlow.incoming_pinwheel_phase {ι : Type*} {a b : ℝ} (P : Packing ι a b)
    (ha : 0 ≤ a) (hb : 0 ≤ b) {v : Point → ℝ} {t₀ : ℝ} (F : TransverseFlow v t₀)
    (d : TransportDirection) {τ l s : ℝ} (hl : l ∈ F.survivingLabels d P.pinwheelCompletion τ)
    (hs : s ≤ 0) (hx : F.position s l ∈ Icc 0 (d.width a b)) :
    d.phase P.pinwheelCompletion (F.sectionPath l s) = 1 := by
  let p := F.sectionPath l s
  let tile := P.pinwheelCompletion
  have hd := P.pinwheelCompletion_disjoint ha hb
  have cell (q : ExteriorQuadrant) (z : ℕ × ℕ)
      (h : d.physical p ∈ (q.cell a b z).closedTile) :
      d.phase tile p = gridPhase (d.physical.symm (q.anchor a b)).2 := by
    let i : ι ⊕ (ExteriorQuadrant × (ℕ × ℕ)) := Sum.inr (q, z)
    have hm : p ∈ (d.sectionTile (tile i)).closedTile := by rw [d.closedTile_sectionTile]; exact h
    have hp := d.phase_on_closedTile tile hd hm (F.avoids_lateralEdges hl s i)
    change d.phase tile p = (if (q.cell a b z).inclination ≤ slopeCutoffAngle then
      (d.sectionTile (q.cell a b z)).verticalPhase p else gridPhase p.2) at hp
    have hz : (q.cell a b z).inclination = 0 := gridSquare_inclination (q.gridIndex z)
    rw [hz, ite_eq_left slopeCutoffAngle_pos.le] at hp
    exact hp.trans (d.verticalPhase_translated_gridSquare _ _ p)
  cases d with
  | vertical =>
    obtain ⟨z, hz⟩ := ExteriorQuadrant.exists_bottom_cell a b (p := p) hx.2 hs
    exact (cell .bottom z hz).trans (by change gridPhase 0 = 1; simp [gridPhase])
  | horizontal =>
    obtain ⟨z, hz⟩ := ExteriorQuadrant.exists_left_cell a b (p := p.swap) hs hx.1
    exact (cell .left z hz).trans (by change gridPhase 0 = 1; simp [gridPhase])

universe u

/-- The weighted prediction calculation can use the usual reference phase for
every surviving incoming label in the transverse span of a real rectangle. -/
theorem exists_pinwheel_phase_prediction :
    ∃ A > (0 : ℝ), ∀ {ι : Type u} {a b : ℝ} (P : Packing ι a b), 0 ≤ a → 0 ≤ b →
      ∀ {d : TransportDirection} {K τ t₀ : ℝ}
      {F : TransverseFlow (d.velocity P.pinwheelCompletion (K * τ)) t₀},
      CostControlledFlow d P.pinwheelCompletion K τ F →
      0 < K → 0 < τ → 2 * (K * τ) ≤ 1 / 2 → K * τ ≤ slopeCutoffAngle →
      ∀ {l}, l ∈ F.survivingLabels d P.pinwheelCompletion τ → l ∈ Icc 0 (d.width a b) → ∀ y,
      let tile := P.pinwheelCompletion
      let path := F.sectionPath l
      ‖d.phase tile (path y) - gridPhase (F.predictedLift (d.secantRate tile (K * τ)) (path y))‖ₑ ≤
        ENNReal.ofReal (A * K * τ ^ 2) + ENNReal.ofReal (4 * Real.pi) *
          ∫⁻ s in Iic y, gapIndicator tile (d.physical (path s)) := by
  obtain ⟨A, hA, control⟩ := exists_trajectory_phase_control.{u}
  refine ⟨A, hA, ?_⟩
  intro ι a b P ha hb d K τ t₀ F H hK hτ hv hc l hl hx y tile path
  have hd := P.pinwheelCompletion_disjoint ha hb
  let c := min t₀ y
  have hct : c ≤ t₀ := min_le_left ..
  have hcy : c ≤ y := min_le_right ..
  have hp := (control H hd hK hτ hv hc hl hcy).2
  have hx' : F.position c l ∈ Icc 0 (d.width a b) := by
    rw [(H.exterior_section hd hct).1 l]
    exact hx
  rw [F.incoming_pinwheel_phase P ha hb d hl
    (hct.trans (H.exterior_time.le.trans (by norm_num))) hx', one_mul] at hp
  let v (s : ℝ) := d.secantRate tile (K * τ) (path s)
  have zero (s : ℝ) (hs : s ≤ t₀) : v s = 0 := by
    have he := H.exterior_inclination s hs (F.position s l)
    simp [v, TransportDirection.secantRate, transportSecant, path,
      TransverseFlow.sectionPath, tile, he]
  have hi : F.predictedLift (d.secantRate tile (K * τ)) (path y) = ∫ u in c..y, v u := by
    change F.predictedLift _ (F.position y l, y) = _
    rw [TransverseFlow.predictedLift, TransverseFlow.rateIntegral, F.label_position]
    change (∫ u in t₀..y, v u) = ∫ u in c..y, v u
    rcases le_total t₀ y with h | h
    · rw [show c = t₀ from min_eq_left h]
    · rw [show c = y from min_eq_right h, intervalIntegral.integral_same,
        intervalIntegral.integral_of_ge h, setIntegral_congr_fun measurableSet_Ioc
          (fun u (hu : u ∈ Ioc y t₀) => zero u hu.2)]
      simp
  rw [hi]
  exact hp.trans (add_le_add (min_le_left ..)
    (mul_le_mul_right (lintegral_mono_set Ioc_subset_Iic_self) _))

end SquarePacking
