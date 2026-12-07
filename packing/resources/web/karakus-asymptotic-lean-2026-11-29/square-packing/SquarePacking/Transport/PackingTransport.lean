module

public import SquarePacking.Transport.FlowTransport
public import SquarePacking.Transport.TransportFields
public import SquarePacking.Geometry.ExteriorGrid

/-! # Vertical and horizontal transport for a packing

Section coordinates are always (transverse position, time). The vertical
flow uses the negative saturated slope and the horizontal flow the positive
slope evaluated with coordinates exchanged.
-/

@[expose] public section
noncomputable section

open Set Function MeasureTheory
open scoped ENNReal ContDiff

namespace SquarePacking

inductive TransportDirection where
  | vertical
  | horizontal

namespace TransportDirection

/-- Convert section coordinates to physical coordinates. -/
def physical : TransportDirection → Point ≃ₗᵢ[ℝ] Point
  | .vertical => LinearIsometryEquiv.refl ℝ Point
  | .horizontal => LinearIsometryEquiv.prodComm ℝ ℝ ℝ

def sign : TransportDirection → ℝ
  | .vertical => -1
  | .horizontal => 1

private theorem norm_sign (d : TransportDirection) : ‖d.sign‖ = 1 := by cases d <;> simp [sign]

variable (d : TransportDirection) {ι : Type*} (tile : ι → UnitSquare)

def velocity (r : ℝ) : Point → ℝ := d.sign • (transportSlope tile r ∘ d.physical)

@[simp] theorem vertical_velocity (r : ℝ) (p : Point) :
    vertical.velocity tile r p = -transportSlope tile r p := by simp [velocity, sign, physical]

@[simp] theorem horizontal_velocity (r : ℝ) (p : Point) :
    horizontal.velocity tile r p = transportSlope tile r p.swap := by
  simp [velocity, sign, physical]

def wasteDensity : Point → ℝ≥0∞ := localWaste (⋃ i, (tile i).closedTile)ᶜ 10 ∘ d.physical

theorem measurable_wasteDensity : Measurable (d.wasteDensity tile) :=
  (measurable_localWaste _ _).comp d.physical.continuous.measurable

theorem lintegral_wasteDensity :
    ∫⁻ p, d.wasteDensity tile p = diskArea 10 * volume (⋃ i, (tile i).closedTile)ᶜ := by
  rw [← lintegral_localWaste]
  cases d with
  | vertical => rfl
  | horizontal => rw [Measure.volume_eq_prod]; exact lintegral_prod_swap _

theorem norm_velocity_le {r : ℝ} (hr : 0 < r) (p : Point) : ‖d.velocity tile r p‖ ≤ 2 * r := by
  change ‖d.sign • transportSlope tile r (d.physical p)‖ ≤ _
  rw [norm_smul, norm_sign, one_mul, Real.norm_eq_abs]
  exact abs_smoothSaturation_le hr _

variable (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)

include hd in
theorem contDiff_velocity (r : ℝ) : ContDiff ℝ ∞ (d.velocity tile r) :=
  ((contDiff_transportSlope tile hd r).comp d.physical.toContinuousLinearEquiv.contDiff
    ).const_smul d.sign

private theorem norm_fderiv_physical {h : Point → ℝ} (hh : Differentiable ℝ h) (p : Point) :
    ‖fderiv ℝ (h ∘ d.physical) p‖ = ‖fderiv ℝ h (d.physical p)‖ := by
  change ‖fderiv ℝ (h ∘ d.physical.toContinuousLinearEquiv) p‖ = _
  rw [fderiv_comp p (hh _) d.physical.toContinuousLinearEquiv.differentiableAt,
    d.physical.toContinuousLinearEquiv.fderiv]
  exact ContinuousLinearMap.opNorm_comp_linearIsometryEquiv ..

include hd in
theorem norm_fderiv_velocity_le (r : ℝ) (p : Point) :
    ‖fderiv ℝ (d.velocity tile r) p‖ ≤ ‖fderiv ℝ (averagedSlope tile) (d.physical p)‖ := by
  have hs := (contDiff_transportSlope tile hd r).differentiable (by simp)
  have hc : Differentiable ℝ (transportSlope tile r ∘ d.physical) :=
    hs.comp d.physical.toContinuousLinearEquiv.differentiable
  rw [velocity, fderiv_const_smul (hc p),
    norm_smul, norm_sign, one_mul, d.norm_fderiv_physical hs]
  exact norm_fderiv_transportSlope_le tile hd r _

include hd in
/-- Start below any prescribed time, with vanishing inclination on the preceding half-plane. -/
theorem exists_flow {K : Set Point} (hK : IsCompact K)
    (htilt : ∀ i, (tile i).inclination ≠ 0 → (tile i).openTile ⊆ K) (r T : ℝ) :
    ∃ t₀ : ℝ, t₀ < T ∧ (∀ s ≤ t₀, ∀ l, averagedInclination tile (d.physical (l, s)) = 0) ∧
      Nonempty (TransverseFlow (d.velocity tile r) t₀) := by
  obtain ⟨hg, hf⟩ := hasCompactSupport_orientationFields tile hd hK htilt
  have hg' := hg.comp_homeomorph d.physical.toHomeomorph
  obtain ⟨m, hm⟩ := (hg'.isCompact.image continuous_snd).bddBelow
  refine ⟨min m T - 1, by linarith [min_le_right m T], fun s hs l => ?_,
    TransverseFlow.exists_of_compactSupport
    ((d.contDiff_velocity tile hd r).of_le (by simp)) ?_ _⟩
  · by_contra hn
    have hmem : (l, s) ∈ tsupport (averagedInclination tile ∘ d.physical) :=
      subset_tsupport _ hn
    have hle : m ≤ s := hm ⟨(l, s), hmem, rfl⟩
    linarith [min_le_left m T]
  · have hs : HasCompactSupport (transportSlope tile r) := hf.comp_left (smoothSaturation_zero r)
    exact (hs.comp_homeomorph d.physical.toHomeomorph).comp_left (smul_zero d.sign)

universe u

/-- A single constant controls both differentials in either direction, at every saturation scale. -/
theorem exists_fderiv_bound :
    ∃ C : ℝ, 0 < C ∧ ∀ (ι : Type u) (tile : ι → UnitSquare),
      (Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile) →
      ∀ (d : TransportDirection) (r : ℝ) (p : Point),
        ‖fderiv ℝ (averagedInclination tile ∘ d.physical) p‖ + ‖fderiv ℝ (d.velocity tile r) p‖ ≤
          C * (d.wasteDensity tile p).toReal := by
  obtain ⟨C, hC, h⟩ := exists_orientation_fderiv_bound.{u}
  refine ⟨C, hC, fun ι tile hd d r p => ?_⟩
  rw [d.norm_fderiv_physical ((contDiff_averagedInclination tile hd).differentiable (by simp))]
  exact (add_le_add le_rfl (d.norm_fderiv_velocity_le tile hd r p)).trans (h ι tile hd _)

end TransportDirection
end SquarePacking
