module

public import SquarePacking.Fourier.PackingMoments
public import SquarePacking.Transport.BoundaryFlow

/-! # Incoming values of the spatially averaged Fourier test -/

@[expose] public section
noncomputable section

open Set MeasureTheory
open scoped ENNReal

namespace SquarePacking

/-- Both predicted phases are one sufficiently far to the left or below the
packing. The incoming time treats one direction and the displacement bound
keeps the other trajectory outside the support of the inclination. -/
theorem Packing.exists_incoming_unit_phases {ι : Type*} [Fintype ι] {a b : ℝ} (P : Packing ι a b)
    {κ : Type} (Q : P.PlaneCompletion κ) (hE : 0 < P.waste) (r : ℝ)
    (s : TransportDirection → ℝ) (F : (d : TransportDirection) →
      TransverseFlow (d.velocity Q.tiles r) (s d))
    (ext : ∀ d : TransportDirection, d.ExteriorSection Q.tiles (s d)) :
    ∃ c : ℝ, ∀ (d : TransportDirection) (p : Point), p.1 ≤ c ∨ p.2 ≤ c →
      (F d).scaledPackingPhase d Q.tiles r (P.waste ^ 2) ((P.waste ^ 2)⁻¹ • p) = 1 := by
  obtain ⟨D, _, disp⟩ := exists_flow_displacement_bound
  let g := averagedInclination Q.tiles
  have kg := (hasCompactSupport_orientationFields Q.tiles Q.disjoint
    (isCompact_Icc.prod isCompact_Icc) Q.tilted).1
  obtain ⟨x₀, hx⟩ := (kg.isCompact.image continuous_fst).bddBelow
  obtain ⟨y₀, hy⟩ := (kg.isCompact.image continuous_snd).bddBelow
  let c := min x₀ y₀
  have zero (p : Point) (hp : p.1 < c ∨ p.2 < c) : g p = 0 := by
    by_contra h
    have hin : p ∈ tsupport g := subset_closure h
    rcases hp with h | h
    · exact (h.trans_le (min_le_left ..)).not_ge (hx ⟨p, hin, rfl⟩)
    · exact (h.trans_le (min_le_right ..)).not_ge (hy ⟨p, hin, rfl⟩)
  let z := min (min (s .horizontal) (s .vertical)) (c - D * P.waste - 1)
  have before (d : TransportDirection) : z ≤ s d := by
    cases d with
    | vertical => exact (min_le_left ..).trans (min_le_right ..)
    | horizontal => exact (min_le_left ..).trans (min_le_left ..)
  have far : z + D * P.waste < c := by
    have h : z ≤ c - D * P.waste - 1 := min_le_right ..
    linarith
  refine ⟨z, ?_⟩
  intro d p hp
  let q := d.physical.symm p
  let rate := d.secantRate Q.tiles r
  have sides : q.1 ≤ z ∨ q.2 ≤ z := by cases d with
    | vertical => exact hp
    | horizontal => exact hp.symm
  have rate₀ (u : Point) (hu : g (d.physical u) = 0) : rate u = 0 := by
    simpa [rate, TransportDirection.secantRate, transportSecant, g] using
      (show -(2 * ((Real.cos (smoothSaturation r (g (d.physical u))))⁻¹ - 1)) / 2 = 0 by
        simp [hu])
  have hel : ENNReal.ofReal P.waste ≠ ⊤ := ENNReal.ofReal_ne_top
  let l := (F d).label q
  have lift : (F d).predictedLift rate q = 0 := by
    change (∫ t in s d..q.2, rate ((F d).sectionPath l t)) = 0
    rcases sides with ht | ht
    · have hzero (t : ℝ) : rate ((F d).sectionPath l t) = 0 := by
        have h := disp _ Q.tiles Q.disjoint _ (isCompact_Icc.prod isCompact_Icc) Q.tilted
          (Q.uncovered ▸ hel) d r (s d) (F d) l q.2 t
        rw [Q.uncovered, ENNReal.toReal_ofReal hE.le] at h
        change |(F d).position t l - (F d).position q.2 ((F d).label q)| ≤ _ at h
        rw [(F d).position_label q] at h
        have hlt : (F d).position t l < c := by linarith [(abs_le.mp h).2]
        apply rate₀ _ (zero _ ?_)
        cases d with
        | vertical => exact Or.inl hlt
        | horizontal => exact Or.inr hlt
      simp only [hzero, intervalIntegral.integral_zero]
    · have hys := ht.trans (before d)
      rw [intervalIntegral.integral_of_ge hys, neg_eq_zero]
      calc
        _ = ∫ _t in Ioc q.2 (s d), (0 : ℝ) := setIntegral_congr_fun measurableSet_Ioc
          fun t h => rate₀ ((F d).sectionPath l t) ((ext d).2 t h.2 ((F d).position t l))
        _ = _ := by simp
  change gridPhase ((F d).predictedLift rate (d.physical.symm
    (P.waste ^ 2 • ((P.waste ^ 2)⁻¹ • p)))) = 1
  rw [smul_inv_smul₀ (pow_ne_zero _ hE.ne'), show (F d).predictedLift rate (d.physical.symm p) = 0
    from lift]
  simp [gridPhase]

/-- A compactly supported translation preserves a constant incoming half-plane
after moving its threshold by the physical smoothing radius. -/
theorem Fourier.averagedInverseMode_incoming {L h c : ℝ} (hL : 0 < L) (κ : Measure Point)
    [IsProbabilityMeasure κ] (hk : ∀ᵐ e ∂κ, |e.1| ≤ h ∧ |e.2| ≤ h)
    {Z : Point → ℂ × ℂ} (hz : ∀ p : Point, p.1 ≤ c ∨ p.2 ≤ c → Z (L⁻¹ • p) = (1, 1))
    (m n : ℤ) (p : Point) (hp : p.1 ≤ c - L * h ∨ p.2 ≤ c - L * h) :
    averagedInverseMode κ Z m n (L⁻¹ • p) = 1 := by
  unfold averagedInverseMode
  calc
    _ = ∫ _e, (1 : ℂ) ∂κ := by
      apply integral_congr_ae
      filter_upwards [hk] with e he
      have ht : (p + L • e).1 ≤ c ∨ (p + L • e).2 ≤ c := by
        rcases hp with hx | hy
        · left
          change p.1 + L * e.1 ≤ c
          linarith [mul_le_mul_of_nonneg_left ((le_abs_self e.1).trans he.1) hL.le]
        · right
          change p.2 + L * e.2 ≤ c
          linarith [mul_le_mul_of_nonneg_left ((le_abs_self e.2).trans he.2) hL.le]
      have hu := hz (p + L • e) ht
      rw [smul_add, inv_smul_smul₀ hL.ne'] at hu
      simp [hu]
    _ = _ := by simp

end SquarePacking
