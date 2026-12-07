module

public import SquarePacking.Transport.EdgeAvoidance
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Topology.Order.IntermediateValue

/-! # Crossings of a surviving trajectory

The intrinsic forward coordinate increases even outside the tile. A trajectory
which avoids its two lateral edges therefore spends one interval of time in
the tile. Only finitely many tiles can be visited in a bounded time interval.
-/

@[expose] public section
noncomputable section

open Set Function

namespace SquarePacking.TransverseFlow

variable {b : Point → ℝ} {t₀ : ℝ} (F : TransverseFlow b t₀)

theorem strictMono_forwardCoord (hv : ∀ p, ‖b p‖ ≤ 1 / 2) (q : UnitSquare)
    (hq : |q.angle| ≤ Real.pi / 4) (l : ℝ) :
    StrictMono fun s => (q.coord (F.position s l, s)).2 := by
  have hcos : 1 / 2 < Real.cos q.angle := by
    rw [← Real.cos_pi_div_three, ← Real.cos_abs q.angle]
    exact Real.cos_lt_cos_of_nonneg_of_le_pi (abs_nonneg _) (by linarith [Real.pi_pos])
      (by linarith [Real.pi_pos])
  apply strictMono_of_deriv_pos
  intro s
  let v := b (F.position s l, s)
  have hd : HasDerivAt (fun r => (q.coord (F.position r l, r)).2)
      (-v * Real.sin q.angle + Real.cos q.angle) s := by
    convert (((F.velocity s l).sub_const q.center.1).neg.mul_const
      (Real.sin q.angle)).add (((hasDerivAt_id' s).sub_const q.center.2).mul_const
        (Real.cos q.angle)) using 1
    · funext r; rfl
    · simp [v]
  rw [hd.deriv]
  have herr : |v * Real.sin q.angle| ≤ 1 / 2 := by
    rw [abs_mul]
    exact (mul_le_of_le_one_right (abs_nonneg _) (Real.abs_sin_le_one _)).trans (hv _)
  linarith [le_abs_self (v * Real.sin q.angle)]

/-- Every intermediate point between two visits to a tile belongs to that tile. -/
theorem mem_tile_between {ι : Type*} {tile : ι → UnitSquare} {d : TransportDirection} {τ l : ℝ}
    (hv : ∀ p, ‖b p‖ ≤ 1 / 2) (hl : l ∈ F.survivingLabels d tile τ) (i : ι)
    {a s c : ℝ} (has : a ≤ s) (hsc : s ≤ c)
    (ha : d.physical (F.position a l, a) ∈ (tile i).closedTile)
    (hc : d.physical (F.position c l, c) ∈ (tile i).closedTile) :
    d.physical (F.position s l, s) ∈ (tile i).closedTile := by
  let q := d.sectionTile (tile i)
  let path (t : ℝ) : Point := (F.position t l, t)
  let u (t : ℝ) := |(q.coord (path t)).1|
  let v (t : ℝ) := (q.coord (path t)).2
  have mem (t : ℝ) : d.physical (path t) ∈ (tile i).closedTile ↔
      u t ≤ 1 / 2 ∧ v t ∈ Icc (-(1 / 2)) (1 / 2) := by
    change path t ∈ d.physical ⁻¹' (tile i).closedTile ↔ _
    rw [← d.closedTile_sectionTile]
    exact and_congr_left' abs_le.symm
  obtain ⟨hua, hva⟩ := (mem a).mp ha
  have hvc := ((mem c).mp hc).2
  have hm : Monotone v := (F.strictMono_forwardCoord hv q
    ((d.abs_sectionTile_angle (tile i)).trans_le (tile i).inclination_le) l).monotone
  have hvt {t : ℝ} (hat : a ≤ t) (htc : t ≤ c) : v t ∈ Icc (-(1 / 2)) (1 / 2) :=
    ⟨hva.1.trans (hm hat), (hm htc).trans hvc.2⟩
  refine (mem s).mpr ⟨?_, hvt has hsc⟩
  by_contra! hu
  have hcont : Continuous u :=
    (q.continuous_coord.comp ((F.continuous_trajectory l).prodMk continuous_id)).fst.abs
  obtain ⟨r, hr, he⟩ := intermediate_value_Icc has hcont.continuousOn
    (show 1 / 2 ∈ Icc (u a) (u s) from ⟨hua, hu.le⟩)
  exact F.avoids_lateralEdges hl r i ((q.mem_lateralEdges_iff (path r)).mpr
    ⟨he, abs_le.mpr (hvt hr.1 (hr.2.trans hsc))⟩)

theorem finite_tiles_on_interval {ι : Type*} (tile : ι → UnitSquare)
    (hd : Pairwise fun i k => Disjoint (tile i).openTile (tile k).openTile)
    (d : TransportDirection) (a c l : ℝ) :
    {i | ∃ s ∈ Icc a c, d.physical (F.position s l, s) ∈ (tile i).closedTile}.Finite := by
  let path (s : ℝ) := d.physical (F.position s l, s)
  let ρ (s : ℝ) := ‖Complex.equivRealProdCLM.symm (path s)‖
  have hp : Continuous path := d.physical.continuous.comp
    ((F.continuous_trajectory l).prodMk continuous_id)
  have hρ : Continuous ρ := (Complex.equivRealProdCLM.symm.continuous.comp hp).norm
  obtain ⟨R, hR⟩ := (isCompact_Icc (a := a) (b := c)).image hρ |>.bddAbove
  obtain ⟨T, _, hT, _⟩ := exists_finset_disk_cover tile hd 0 (R + 1)
  apply T.finite_toSet.subset
  rintro i ⟨s, hs, hi⟩
  have hball : path s ∈ disk 0 (R + 1) := by
    change dist (Complex.equivRealProdCLM.symm (path s)) 0 < _
    rw [dist_zero_right]
    exact (hR (mem_image_of_mem ρ hs)).trans_lt (lt_add_one R)
  exact (hT i).mpr (mem_disk_comm.mp
    ((tile i).disk_subset_center_disk hi (R + 1) (mem_disk_comm.mp hball)))

end SquarePacking.TransverseFlow
