module

public import SquarePacking.Transport.PackingTransport
import SquarePacking.Geometry.EdgeContact

/-! # Tile coordinates along a transport direction

The intrinsic axes use the signed angle modulo a quarter turn. Exchanging
physical coordinates also exchanges intrinsic coordinates and reverses the
sign of this angle. In either section frame the two lateral edges run in
the intrinsic vertical direction.
-/

@[expose] public section
noncomputable section

open Set MeasureTheory

namespace SquarePacking
namespace UnitSquare

/-- Intrinsic frame with signed angle in the principal quarter-turn interval. -/
def canonical (q : UnitSquare) : UnitSquare := {q with angle := q.signedAngle}

private theorem canonical_eq_turn (q : UnitSquare) : ∃ k : ℤ, q.canonical = q.turn k := by
  obtain ⟨k, h⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.mp q.orientation_signedAngle
  change 4 * q.signedAngle - 4 * q.angle = 2 * Real.pi * k at h
  have he : q.signedAngle = q.angle + (k : ℝ) * (Real.pi / 2) := by linarith
  exact ⟨k, by simp only [canonical, turn, he]⟩

@[simp] theorem closedTile_canonical (q : UnitSquare) : q.canonical.closedTile = q.closedTile := by
  obtain ⟨k, hk⟩ := q.canonical_eq_turn
  rw [hk, closedTile_turn]

@[simp] theorem openTile_canonical (q : UnitSquare) : q.canonical.openTile = q.openTile := by
  obtain ⟨k, hk⟩ := q.canonical_eq_turn
  rw [hk, openTile_turn]

def swapAxes (q : UnitSquare) : UnitSquare := ⟨q.center.swap, -q.angle⟩

theorem coord_swapAxes (q : UnitSquare) (p : Point) :
    q.swapAxes.coord p = (q.coord p.swap).swap := by
  ext <;> simp [swapAxes, coord] <;> ring

@[simp] theorem closedTile_swapAxes (q : UnitSquare) :
    q.swapAxes.closedTile = Prod.swap ⁻¹' q.closedTile := by
  ext p
  simp only [closedTile, mem_preimage, mem_prod, coord_swapAxes, Prod.fst_swap, Prod.snd_swap]
  exact and_comm

@[simp] theorem openTile_swapAxes (q : UnitSquare) :
    q.swapAxes.openTile = Prod.swap ⁻¹' q.openTile := by
  ext p
  simp only [openTile, mem_preimage, mem_prod, coord_swapAxes, Prod.fst_swap, Prod.snd_swap]
  exact and_comm

theorem continuous_verticalLine (q : UnitSquare) (u : ℝ) : Continuous (q.verticalLine u) := by
  unfold verticalLine
  fun_prop

/-- The union of the two closed lateral edges, endpoints included. -/
def lateralEdges (q : UnitSquare) : Set Point :=
  q.verticalLine (-(1 / 2)) '' Icc (-(1 / 2)) (1 / 2) ∪
    q.verticalLine (1 / 2) '' Icc (-(1 / 2)) (1 / 2)

theorem mem_lateralEdges_iff (q : UnitSquare) (p : Point) :
    p ∈ q.lateralEdges ↔ |(q.coord p).1| = 1 / 2 ∧ |(q.coord p).2| ≤ 1 / 2 := by
  constructor
  · rintro (⟨t, ht, rfl⟩ | ⟨t, ht, rfl⟩) <;> rw [coord_verticalLine] <;>
      exact ⟨by norm_num, abs_le.mpr ht⟩
  · rintro ⟨hu, hv⟩
    rcases (abs_eq (by norm_num : (0 : ℝ) ≤ 1 / 2)).mp hu with hu | hu
    · exact Or.inr ⟨_, abs_le.mp hv, hu ▸ q.verticalLine_coord p⟩
    · exact Or.inl ⟨_, abs_le.mp hv, hu ▸ q.verticalLine_coord p⟩

theorem vertex_mem_lateralEdges (q : UnitSquare) {p : Point}
    (hu : |(q.coord p).1| = 1 / 2) (hv : |(q.coord p).2| = 1 / 2) : p ∈ q.lateralEdges :=
  (q.mem_lateralEdges_iff p).mpr ⟨hu, hv.le⟩

/-- Oscillation of a coordinate lift relative to its value at the center. -/
theorem abs_verticalLift_sub_center_le_angle (q : UnitSquare) {p : Point} (hp : p ∈ q.closedTile) :
    |q.verticalLift p - (q.center.2 - 1 / 2)| ≤ |q.angle| := by
  change (q.coord p).1 ∈ Icc _ _ ∧ (q.coord p).2 ∈ Icc _ _ at hp
  have ht := congrArg Prod.snd (q.verticalLine_coord p)
  change q.center.2 + (q.coord p).1 * Real.sin q.angle +
    (q.coord p).2 * Real.cos q.angle = p.2 at ht
  have he : q.verticalLift p - (q.center.2 - 1 / 2) = (q.coord p).1 * Real.sin q.angle +
      (q.coord p).2 * (Real.cos q.angle - 1) := by unfold verticalLift; linarith
  rw [he]
  apply (abs_add_le ..).trans
  rw [abs_mul, abs_mul]
  have hc : |Real.cos q.angle - 1| ≤ |q.angle| := by
    simpa only [Real.cos_zero, sub_zero] using Real.abs_cos_sub_cos_le q.angle 0
  linarith only [mul_le_mul (abs_le.mpr hp.1) (Real.abs_sin_le_abs (x := q.angle))
    (abs_nonneg _) (by norm_num : (0 : ℝ) ≤ 1 / 2),
    mul_le_mul (abs_le.mpr hp.2) hc (abs_nonneg _) (by norm_num : (0 : ℝ) ≤ 1 / 2)]

end UnitSquare

namespace TransportDirection

/-- Tile in (transverse position, time) coordinates, with canonical intrinsic axes. -/
def sectionTile (d : TransportDirection) (q : UnitSquare) : UnitSquare :=
  match d with
  | .vertical => q.canonical
  | .horizontal => q.canonical.swapAxes

theorem closedTile_sectionTile (d : TransportDirection) (q : UnitSquare) :
    (d.sectionTile q).closedTile = d.physical ⁻¹' q.closedTile := by
  cases d <;> simp [sectionTile, physical]
  rfl

theorem openTile_sectionTile (d : TransportDirection) (q : UnitSquare) :
    (d.sectionTile q).openTile = d.physical ⁻¹' q.openTile := by
  cases d <;> simp [sectionTile, physical]
  rfl

@[simp] theorem abs_sectionTile_angle (d : TransportDirection) (q : UnitSquare) :
    |(d.sectionTile q).angle| = q.inclination := by
  cases d <;> simp [sectionTile, UnitSquare.swapAxes, UnitSquare.canonical]

theorem abs_velocity_tan_error (d : TransportDirection) {ι : Type*} (tile : ι → UnitSquare)
    (r : ℝ) (q : UnitSquare) (p : Point) :
    |-(d.velocity tile r p) - Real.tan (d.sectionTile q).angle| =
      |transportSlope tile r (d.physical p) - Real.tan q.signedAngle| := by
  cases d with
  | vertical => simp [sectionTile, physical, UnitSquare.canonical]
  | horizontal =>
    rw [horizontal_velocity]
    change |-_ - Real.tan (-q.signedAngle)| = |_ - Real.tan q.signedAngle|
    rw [Real.tan_neg, sub_neg_eq_add, add_comm, ← sub_eq_add_neg, abs_sub_comm]
    rfl

theorem volume_preimage_physical (d : TransportDirection) (U : Set Point) :
    volume (d.physical ⁻¹' U) = volume U := by
  cases d with
  | vertical => rfl
  | horizontal =>
    rw [Measure.volume_eq_prod]
    exact Measure.measurePreserving_swap.measure_preimage_emb
      MeasurableEquiv.prodComm.measurableEmbedding U

theorem localWaste_preimage_physical (d : TransportDirection) (U : Set Point) (r : ℝ) (p : Point) :
    localWaste (d.physical ⁻¹' U) r p = localWaste U r (d.physical p) := by
  have hball : disk p r = d.physical ⁻¹' disk (d.physical p) r := by
    cases d with
    | vertical => rfl
    | horizontal =>
      ext z
      let e := Complex.measurableEquivRealProd.symm
      change dist (e z) (e p) < r ↔ dist (e z.swap) (e p.swap) < r
      rw [dist_eq_norm, dist_eq_norm, Complex.norm_def, Complex.norm_def]
      let a := (z.1 - p.1) * (z.1 - p.1)
      let b := (z.2 - p.2) * (z.2 - p.2)
      change √(a + b) < r ↔ √(b + a) < r
      rw [add_comm a b]
  rw [localWaste, hball, ← preimage_inter, volume_preimage_physical]
  rfl

end TransportDirection
end SquarePacking
